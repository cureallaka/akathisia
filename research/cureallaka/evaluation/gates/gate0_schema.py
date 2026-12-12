#!/usr/bin/env python3
"""
Gate 0 — graph schema integrity.

The executable contract for graph/. Everything in docs/GRAPH_SCHEMA.md and docs/EPISTEMICS.md
that can be mechanically checked is checked here. This gate runs in CI and blocks merge: an agent
that cannot produce schema-valid output does not get to write to the graph.

Usage:
    python evaluation/gates/gate0_schema.py [--graph graph] [--strict] [--json]

Exit codes:
    0  no errors (warnings may be present)
    1  one or more errors
    2  could not run (bad path, missing dependency)

--strict promotes warnings to errors. Use it in CI once the graph is clean.

Requires: pyyaml
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:
    print("gate0: pyyaml is required (pip install pyyaml)", file=sys.stderr)
    sys.exit(2)


# 2 adds `reasoning_grounding` and the SILENT polarity. The rules those introduce are
# CORRECTIONS to rules the docs already stated, so they are enforced on v1 edges too --
# a v1 edge that violates them was always wrong, it was merely not caught.
#
# Ported 2026-09-21 from aka@5e8afbe evaluation/gates/gate0_schema.py (verified: aka's
# pre-v2 gate at a220e78 was byte-identical to this repo's v1, so the port is a clean
# v2 adoption). One deliberate local change on top of 5e8afbe: the UniProt grounding
# pattern is fixed here (see GROUNDING_PATTERNS) -- the aka package's second-arm pass
# (aka@8f0f42e lab/runs-evidence-2026-09-21.md) proved the bug survives the v2 migration.
SCHEMA_VERSIONS = {1, 2, 3}
# v3 (2026-10-02, discovery/schema/HANDOFF-2026-10-02.md T8, wing-8 pilot): adds `readout`
# nodes (the measurable-readout registry) and schema-3 edges of relation MEASURES carrying the
# pilot's registration fields. The new fields and enums below are REQUIRED on schema_version: 3
# edges and on readout nodes, and optional (absent) on v1/v2 files.

NODE_TYPES = {
    "phenotype", "predisposition", "circuit", "celltype", "receptor", "pathway",
    "mechanism", "compound", "combination", "hypothesis", "experiment", "observation",
    "readout",
}

# Directory name -> node type. Directories are plural, the type field is singular.
DIR_TO_TYPE = {
    "phenotypes": "phenotype", "predispositions": "predisposition", "circuits": "circuit",
    "celltypes": "celltype", "receptors": "receptor", "pathways": "pathway",
    "mechanisms": "mechanism", "compounds": "compound", "combinations": "combination",
    "hypotheses": "hypothesis", "experiments": "experiment", "observations": "observation",
    "readouts": "readout",
}

RELATIONS = {
    # pharmacology
    "BINDS", "AGONIZES", "ANTAGONIZES", "INVERSE_AGONIZES",
    "MODULATES_POSITIVELY", "MODULATES_NEGATIVELY", "INHIBITS_TRANSPORT", "METABOLIZED_BY",
    # expression
    "EXPRESSED_IN", "UPREGULATES", "DOWNREGULATES",
    # anatomy
    "PROJECTS_TO", "PART_OF",
    # causal
    "CAUSES", "CONTRIBUTES_TO", "PREVENTS", "EXACERBATES", "NECESSARY_FOR", "SUFFICIENT_FOR",
    # clinical
    "TREATS", "FAILS_TO_TREAT", "INDUCES", "PREDISPOSES_TO", "CO_OCCURS_WITH",
    # epistemic
    "SUPPORTS", "CONTRADICTS", "PREDICTS", "TESTS", "SUPERSEDES",
    # measurement (schema v3 only: MEASURES is only legal on a schema_version-3 edge whose
    # `from` is a readout node -- see check_edge)
    "MEASURES",
}

# Relations where an unquantified assertion is not meaningful.
QUANTITATIVE_REQUIRED = {
    "BINDS", "AGONIZES", "ANTAGONIZES", "INVERSE_AGONIZES",
    "MODULATES_POSITIVELY", "MODULATES_NEGATIVELY",
}

# SILENT: the source resolves, is on-topic, and does NOT measure the endpoint this claim
# concerns. Distinct from NULL_RESULT, which means it was measured and nothing was found.
# Collapsing the two is how "no one has looked" becomes "it was tried and failed" --
# the Skeptic contract calls that distinction "the whole ballgame". SILENT edges are
# excluded from confidence-propagating traversal (see the derivation_path rule below).
POLARITIES = {"SUPPORTS", "CONTRADICTS", "NULL_RESULT", "MIXED", "SILENT"}
EPISTEMIC = {"OBSERVED", "INFERRED", "SPECULATIVE", "PREDICTED"}
TIERS = ["T1", "T2", "T3", "T4", "T5"]  # index 0 strongest

MODEL_SYSTEMS = {
    "HUMAN_RCT", "HUMAN_OBS", "HUMAN_IN_VITRO", "ANIMAL", "CELL", "IN_SILICO", "CORPUS",
}

# docs/EPISTEMICS.md §4. None == ungrounded, not traversable.
SOURCE_CLASS_CEILING = {
    "PRIMARY_PEER_REVIEWED": "T1",
    "SECONDARY_REVIEW": "T3",
    "PREPRINT": "T3",
    "REGISTRY": "T4",
    "CORPUS": "T4",
    "PATENT": "T5",
    "SPONSOR_MATERIAL": "T5",
    "NONE": None,
}

GROUNDING_KEYS = {
    "pmid", "doi", "arxiv", "chembl", "pubchem_cid", "uniprot", "nct", "patent", "url",
    "corpus_ref",
}

# Shape checks. Deliberately permissive — this catches placeholders and typos, not bad science.
GROUNDING_PATTERNS = {
    "pmid": re.compile(r"^\d{6,9}$"),
    "doi": re.compile(r"^10\.\d{4,9}/\S+$"),
    "arxiv": re.compile(r"^\d{4}\.\d{4,5}(v\d+)?$"),
    "chembl": re.compile(r"^CHEMBL\d+$"),
    "pubchem_cid": re.compile(r"^\d+$"),
    # UniProt accession grammar, fixed 2026-09-21 with the official pattern from
    # https://www.uniprot.org/help/entry_name (also the pattern lab/resolve.mjs carried).
    # The previous shape-check `^[A-NR-Z0-9][A-Z0-9]{5,9}$` was wrong in BOTH directions:
    # too strict -- it rejects every O/P/Q accession (P28223 5-HT2A, P14416 D2, P08908
    # 5-HT1A, Q13639 5-HT4), so no receptor edge could ground on UniProt at all; and too
    # loose -- it accepts 6-10 character strings that are not accessions ("Z99999").
    # Branch 1: O/P/Q-prefixed 6-char accessions. Branch 2: [A-NR-Z]-prefixed 6- or
    # 10-char accessions.
    "uniprot": re.compile(r"^[OPQ][0-9][A-Z0-9]{3}[0-9]$|^[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2}$"),
    "nct": re.compile(r"^NCT\d{8}$"),
    "url": re.compile(r"^https?://\S+$"),
}

NODE_REQUIRED = ["id", "type", "schema_version", "title", "status", "created", "last_review"]
EDGE_REQUIRED = [
    "id", "schema_version", "from", "to", "relation", "polarity", "epistemic", "tier",
    "source_class", "asserted_by", "retrieved", "last_review",
]

# ---- schema v3 (wing-8 pilot readout registry, Appendix A of the 2026-10-02 handoff) ----
READOUT_KINDS = {
    "RATING_SCALE", "CLINICAL_INTERVIEW", "ACTIGRAPHY", "ACCELEROMETRY",
    "ELECTROPHYSIOLOGY", "AUTONOMIC", "PET", "SPECT", "MRI", "BLOOD_BIOMARKER", "GENETIC",
    "OTHER",
}
# Base mapping of readout_kind -> construct. PET is decided by the node's own title: a PET
# readout whose READOUT contains "FDG" is PHYSIOLOGICAL (a metabolism measure); every other PET
# and every SPECT is PHARMACOLOGICAL_CAUSE (a tracer-binding measure).
READOUT_CONSTRUCT = {
    "RATING_SCALE": "GLOBAL", "CLINICAL_INTERVIEW": "GLOBAL", "OTHER": "GLOBAL",
    "ACTIGRAPHY": "OBJECTIVE_MOTOR", "ACCELEROMETRY": "OBJECTIVE_MOTOR",
    "ELECTROPHYSIOLOGY": "PHYSIOLOGICAL", "AUTONOMIC": "PHYSIOLOGICAL", "MRI": "PHYSIOLOGICAL",
    "SPECT": "PHARMACOLOGICAL_CAUSE",
    "BLOOD_BIOMARKER": "RISK_MARKER", "GENETIC": "RISK_MARKER",
}
CLINICAL_FORMS = {
    "ACUTE", "TARDIVE", "WITHDRAWAL_EMERGENT", "PERSISTENT_POST_WITHDRAWAL",
    "CHRONIC_UNSPECIFIED", "UNCLASSIFIABLE", "MIXED",
}
CAUSAL_STAGES = {"INDUCTION", "MAINTENANCE", "PERSISTENCE", "NOT_APPLICABLE"}
HUMAN_AKATHISIA_EVIDENCE = {"DIRECT", "EXTRAPOLATED_EPS_GENERAL", "EXTRAPOLATED_OTHER_CONDITION", "NONE"}
PROVENANCES = {"DIRECT_MEASUREMENT", "PHARMACOLOGICAL_INFERENCE", "CROSS_CONDITION_EXTRAPOLATION", "MODEL_DERIVED"}
OBSERVABILITY = {"MEASURABLE_IN_AKATHISIA", "MEASURABLE_IN_RELATED_CONDITION", "NOT_OBSERVABLE_TODAY"}
PERTURBABILITY = {"DRUGGABLE_APPROVED", "DRUGGABLE_EXPERIMENTAL", "PERTURBABLE_NON_PHARM", "NONE", "NOT_APPLICABLE"}
QUOTE_CHECKS = {"EXACT", "COMPACT"}
PANEL_STATES = {"PANEL_CLEARED_HUMAN_UNVERIFIED"}

TYPE_REQUIRED = {
    "compound": ["kinetic_class", "onset_timescale", "taper_context"],
    "predisposition": ["predisposition_kind", "corpus_signal", "literature_support"],
    "hypothesis": ["hypothesis_id", "status"],
    "combination": ["members", "timing"],
    "readout": ["readout_kind", "construct"],
}

KINETIC_CLASS = {"acute", "neuromodulatory", "both", "unknown"}
NODE_STATUS = {"active", "deprecated", "merged"}
HYPOTHESIS_STATUS = {"exploratory", "contested", "supported", "falsified", "superseded"}

FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*(\n|\Z)", re.DOTALL)


@dataclass
class Finding:
    level: str  # "error" | "warn"
    path: str
    message: str

    def __str__(self) -> str:
        tag = "ERROR" if self.level == "error" else "warn "
        return f"{tag}  {self.path}: {self.message}"


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)
    nodes: int = 0
    edges: int = 0
    ungrounded: int = 0

    def error(self, path: Path | str, msg: str) -> None:
        self.findings.append(Finding("error", str(path), msg))

    def warn(self, path: Path | str, msg: str) -> None:
        self.findings.append(Finding("warn", str(path), msg))

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.level == "error"]

    @property
    def warnings(self) -> list[Finding]:
        return [f for f in self.findings if f.level == "warn"]


def tier_index(tier: str) -> int:
    return TIERS.index(tier)


def weaker_of(a: str, b: str) -> str:
    """Return the weaker (higher-numbered) of two tiers."""
    return TIERS[max(tier_index(a), tier_index(b))]


def parse_frontmatter(path: Path, rep: Report) -> dict | None:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        rep.error(path, f"unreadable: {e}")
        return None
    m = FRONTMATTER_RE.match(text)
    if not m:
        rep.error(path, "no YAML frontmatter block at the top of the file")
        return None
    try:
        data = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        rep.error(path, f"invalid YAML frontmatter: {e}")
        return None
    if not isinstance(data, dict):
        rep.error(path, "frontmatter is not a mapping")
        return None
    data["_body"] = text[m.end():]
    return data


def check_common(path: Path, fm: dict, required: list[str], rep: Report) -> bool:
    ok = True
    for key in required:
        if fm.get(key) in (None, ""):
            rep.error(path, f"missing required field: {key}")
            ok = False
    ver = fm.get("schema_version")
    if ver is not None and ver not in SCHEMA_VERSIONS:
        rep.error(path, f"unrecognised schema_version: {ver!r}")
        ok = False
    return ok


def check_node(path: Path, fm: dict, rep: Report) -> None:
    check_common(path, fm, NODE_REQUIRED, rep)

    ntype = fm.get("type")
    if ntype not in NODE_TYPES:
        rep.error(path, f"unknown node type: {ntype!r}")
        return

    expected_type = DIR_TO_TYPE.get(path.parent.name)
    if expected_type and ntype != expected_type:
        rep.error(path, f"type {ntype!r} does not match directory {path.parent.name!r}")

    nid = fm.get("id")
    if nid:
        want = f"{ntype}/{path.stem}"
        if nid != want:
            rep.error(path, f"id {nid!r} does not match type/filename (expected {want!r})")
        if nid != nid.lower() or " " in nid:
            rep.error(path, f"id must be lowercase and space-free: {nid!r}")

    # Hypotheses carry a lifecycle status instead of the generic node status.
    allowed_status = HYPOTHESIS_STATUS if ntype == "hypothesis" else NODE_STATUS
    if fm.get("status") not in allowed_status:
        rep.error(path, f"status must be one of {sorted(allowed_status)}")

    for key in TYPE_REQUIRED.get(ntype, []):
        if fm.get(key) in (None, ""):
            rep.error(path, f"{ntype} node missing required field: {key}")

    if ntype == "compound":
        kc = fm.get("kinetic_class")
        if kc is not None and kc not in KINETIC_CLASS:
            rep.error(path, f"kinetic_class must be one of {sorted(KINETIC_CLASS)}, got {kc!r}")

    if ntype == "hypothesis":
        if fm.get("status") == "falsified" and not fm.get("falsified_by"):
            rep.error(path, "status 'falsified' requires falsified_by pointing at edge ids")
        body = fm.get("_body") or ""
        if "## Kill condition" not in body:
            rep.error(path, "hypothesis node requires a '## Kill condition' section — a hypothesis "
                            "with no stated falsifier cannot be used by the Discriminate pass")

    if ntype == "predisposition":
        sig = fm.get("corpus_signal") or {}
        if isinstance(sig, dict) and sig.get("n_reports"):
            if not sig.get("denominator"):
                rep.error(path, "corpus_signal has n_reports but no denominator "
                                "(CLAUDE.md constraint 2)")

    if ntype == "readout":
        rk = fm.get("readout_kind")
        if rk not in READOUT_KINDS:
            rep.error(path, f"readout node readout_kind {rk!r} not in the controlled vocabulary "
                            f"({sorted(READOUT_KINDS)})")
        else:
            if rk == "PET":
                # FDG measures metabolism (PHYSIOLOGICAL); other tracers measure binding of a
                # ligand (PHARMACOLOGICAL_CAUSE). Decided by the node's own title/READOUT.
                want = "PHYSIOLOGICAL" if "FDG" in str(fm.get("title") or "").upper() \
                    else "PHARMACOLOGICAL_CAUSE"
            else:
                want = READOUT_CONSTRUCT[rk]
            if fm.get("construct") != want:
                rep.error(path, f"readout construct {fm.get('construct')!r} != {want!r} for "
                                f"readout_kind {rk!r}")

    body = fm.get("_body") or ""
    if "## Open questions" not in body:
        rep.warn(path, "node body has no '## Open questions' section")

    # The body is a reading surface, not a data store. Citations there are invisible to traversal.
    for hit in re.findall(r"\b(?:PMID|pmid)[:\s]*(\d{6,9})", body):
        rep.warn(path, f"body cites PMID {hit} — claims must live on edges to be traversable")


def check_experiment_tests(path: Path, fm: dict, node_ids: set, rep: Report) -> None:
    """Experiment nodes may name the hypotheses they discriminate (`tests`, optional).

    Every entry must be an existing hypothesis node id: an experiment that claims to test a
    hypothesis the graph does not hold is the same failure as an edge to a missing node.
    """
    if fm.get("type") != "experiment" or fm.get("tests") is None:
        return
    tests = fm.get("tests")
    if not isinstance(tests, list):
        rep.error(path, "experiment 'tests' must be a list of hypothesis node ids")
        return
    for t in tests:
        if not (isinstance(t, str) and t.startswith("hypothesis/") and t in node_ids):
            rep.error(path, f"experiment tests entry {t!r} is not an existing hypothesis node")


def _check_grounding_list(path: Path, raw, label: str, rep: Report) -> list[str]:
    """Validate a list of {scheme: id} mappings. Returns the schemes that are well-formed.

    Shared by `grounding` and `reasoning_grounding` so the two cannot drift: an identifier
    offered as warrant for a reasoning step is held to exactly the standard as one offered
    as warrant for an observation.
    """
    entries = raw or []
    if not isinstance(entries, list):
        rep.error(path, f"{label} must be a list of {{scheme: id}} mappings")
        return []
    out = []
    for entry in entries:
        if not isinstance(entry, dict) or len(entry) != 1:
            rep.error(path, f"malformed {label} entry: {entry!r}")
            continue
        (scheme, value), = entry.items()
        if scheme not in GROUNDING_KEYS:
            rep.error(path, f"unknown {label} scheme: {scheme!r}")
            continue
        pat = GROUNDING_PATTERNS.get(scheme)
        if pat and not pat.match(str(value)):
            rep.error(path, f"{scheme} value {value!r} is not a well-formed identifier")
            continue
        out.append(scheme)
    return out


def check_edge(path: Path, fm: dict, node_ids: set[str], edge_tiers: dict,
               edge_polarities: dict, rep: Report) -> None:
    check_common(path, fm, EDGE_REQUIRED, rep)

    eid = fm.get("id")
    if eid and eid != path.stem:
        rep.error(path, f"edge id {eid!r} does not match filename {path.stem!r}")

    rel = fm.get("relation")
    if rel not in RELATIONS:
        rep.error(path, f"relation {rel!r} not in controlled vocabulary")

    pol = fm.get("polarity")
    if pol not in POLARITIES:
        rep.error(path, f"polarity must be one of {sorted(POLARITIES)}, got {pol!r}")

    ep = fm.get("epistemic")
    if ep not in EPISTEMIC:
        rep.error(path, f"epistemic must be one of {sorted(EPISTEMIC)}, got {ep!r}")

    tier = fm.get("tier")
    if tier not in TIERS:
        rep.error(path, f"tier must be one of {TIERS}, got {tier!r}")

    ms = fm.get("model_system")
    if ms is not None and ms not in MODEL_SYSTEMS:
        rep.error(path, f"model_system {ms!r} not recognised")

    # endpoints resolve
    for end in ("from", "to"):
        ref = fm.get(end)
        if ref and ref not in node_ids:
            rep.error(path, f"{end} references non-existent node: {ref!r}")

    # asserted_by may not also review
    asserted = fm.get("asserted_by")
    reviewed = fm.get("reviewed_by") or []
    if asserted and asserted in reviewed:
        rep.error(path, f"asserted_by {asserted!r} also appears in reviewed_by "
                        "(a role may not review its own assertion)")

    src = fm.get("source_class")
    if src is not None and src not in SOURCE_CLASS_CEILING:
        rep.error(path, f"source_class {src!r} not recognised")
        src = None

    # --- grounding ---
    resolvable = _check_grounding_list(path, fm.get("grounding"), "grounding", rep)

    if not resolvable:
        rep.ungrounded += 1
        if src != "NONE":
            rep.error(path, "no resolvable grounding identifier — set source_class: NONE to "
                            "mark this edge UNGROUNDED and excluded from traversal")
        else:
            rep.warn(path, "UNGROUNDED — excluded from confidence-propagating traversal")

    # --- tier ceiling ---
    if src and tier in TIERS:
        ceiling = SOURCE_CLASS_CEILING[src]
        if ceiling is None:
            if src == "NONE" and tier != "T5":
                rep.error(path, "UNGROUNDED edges may not claim a tier above T5")
        else:
            if fm.get("sponsor_conflict") is True:
                idx = min(tier_index(ceiling) + 1, len(TIERS) - 1)
                ceiling = TIERS[idx]
            if tier_index(tier) < tier_index(ceiling):
                rep.error(path, f"tier {tier} exceeds ceiling {ceiling} for source_class {src}"
                                + (" with sponsor_conflict" if fm.get("sponsor_conflict") else "")
                                + " (docs/EPISTEMICS.md §4)")

    # --- epistemic / derivation consistency ---
    dpath = fm.get("derivation_path") or []
    if not isinstance(dpath, list):
        rep.error(path, "derivation_path must be a list of edge ids")
        dpath = []

    if ep == "OBSERVED" and dpath:
        rep.error(path, "epistemic OBSERVED requires an empty derivation_path "
                        "(a derived claim is INFERRED, docs/EPISTEMICS.md §3)")
    if ep == "INFERRED":
        if not dpath:
            rep.error(path, "epistemic INFERRED requires a non-empty derivation_path")
        step = fm.get("reasoning_step")
        if not step:
            rep.error(path, "epistemic INFERRED requires a stated reasoning_step")
        elif str(step).strip().lower() in {"null", "none", "n/a", "tbd", "-"}:
            # A model filling an optional field commonly sends the four characters
            # n-u-l-l. Presence alone then satisfies the check above while the field
            # carries no reasoning at all, which is worse than an empty one because it
            # looks answered. Observed on a real run 2026-08-26.
            rep.error(path, f"reasoning_step is the literal string {str(step).strip()!r}, not a reasoning step")

        # ================= THE REASONING STEP IS A LINK =================
        # docs/EPISTEMICS.md §1: "That same T1 RCT plus one reasoning step yields an
        # INFERRED claim -- and the inferred claim is no longer T1."
        #
        # Rule 3's formula is min(tier(e) for e in derivation_path), and the reasoning
        # step is NOT an edge, so it contributes nothing to that minimum. The result was
        # that any unevidenced inference silently inherited its input's tier: a T1 RCT
        # plus "assume receptor R mediates it" computed to T1. That defeats CLAUDE.md
        # constraint 1 -- "mechanism never upgrades an empirical signal's evidence tier" --
        # through a gap in its own enforcement.
        #
        # The fix is not a new rule. It is the weakest-link rule applied to a link that
        # was previously unrepresented. An unevidenced reasoning step is mechanistic
        # plausibility, which the §1 table tiers T5, so it becomes the weakest link and
        # the claim caps at T5. Declaring `reasoning_grounding` -- identifiers that
        # evidence the INFERENCE, as distinct from `grounding`, which evidences the
        # observation -- lifts the cap and restores the ordinary weakest-link
        # computation. That is the difference between "these two facts are connected
        # because it is plausible" and "these two facts are connected, and here is the
        # work showing they are."
        rg = _check_grounding_list(path, fm.get("reasoning_grounding"), "reasoning_grounding", rep)
        if not rg and tier in TIERS and tier != "T5":
            rep.error(path, f"INFERRED edge with no reasoning_grounding is capped at T5, not {tier} "
                            "-- an unevidenced reasoning step is mechanistic plausibility (T5) and "
                            "becomes the weakest link in the derivation (docs/EPISTEMICS.md §1, §3). "
                            "Either declare reasoning_grounding for the inference itself, or set tier: T5.")

    # ================= SILENT =================
    # "This source does not bear on this claim" is a real and common Pass B/C finding --
    # it is most of what a Skeptic legitimately produces -- and before SILENT existed the
    # vocabulary had nowhere to put it. The observed failure was an edge filed
    # CONTRADICTS/NULL_RESULT whose own body said the source never measured the endpoint.
    if pol == "SILENT":
        if not resolvable:
            rep.error(path, "polarity SILENT requires a resolvable grounding identifier -- "
                            "you cannot report that a source is silent without naming the source")
        if not fm.get("scope_note"):
            rep.error(path, "polarity SILENT requires a scope_note naming the endpoint the source "
                            "does not address. Without it SILENT becomes a place to put any "
                            "inconvenient paper.")
        if ep not in (None, "OBSERVED"):
            rep.error(path, f"polarity SILENT requires epistemic OBSERVED, not {ep} -- what a source "
                            "measured is read off the source, never inferred")

    # --- weakest link ---
    if dpath and tier in TIERS:
        weakest = None
        for ref in dpath:
            if edge_polarities.get(ref) == "SILENT":
                rep.error(path, f"derivation_path references a SILENT edge ({ref}) -- a source that "
                                "does not address the endpoint cannot carry an inference. SILENT "
                                "edges are excluded from confidence-propagating traversal.")
            t = edge_tiers.get(ref)
            if t is None:
                rep.error(path, f"derivation_path references unknown edge: {ref!r}")
                continue
            weakest = t if weakest is None else weaker_of(weakest, t)
        if weakest and tier_index(tier) < tier_index(weakest):
            rep.error(path, f"tier {tier} is stronger than the weakest link in its derivation "
                            f"path ({weakest}) — docs/EPISTEMICS.md §3")

    # --- corpus denominator ---
    if src == "CORPUS" or ms == "CORPUS":
        denom = (fm.get("corpus_counts") or {})
        needed = {"positive", "negative", "neutral", "indeterminate", "denominator"}
        missing = needed - set(denom)
        if missing:
            rep.error(path, f"corpus-sourced edge missing counts: {sorted(missing)} "
                            "(CLAUDE.md constraint 2)")

    # --- quantitative claims ---
    if rel in QUANTITATIVE_REQUIRED and fm.get("epistemic") == "OBSERVED":
        q = fm.get("quantitative") or {}
        if not all(k in q for k in ("measure", "value", "unit")):
            rep.error(path, f"relation {rel} requires quantitative.measure/value/unit "
                            "(unquantified affinity claims are how selectivity gets inflated)")

    # --- non-selective confound ---
    if fm.get("non_selective") is True and not fm.get("confound_note"):
        rep.error(path, "non_selective edges require a confound_note naming the confound "
                        "and the selective probe that would resolve it")

    # --- recapitulation check ---
    pub, ret = fm.get("source_published"), fm.get("retrieved")
    if pub and ret and str(pub) > str(ret):
        rep.warn(path, "source_published is later than retrieved — check the dates")

    # ================= schema v3 (readout registry, Appendix A) =================
    # The v3 fields are required and enum-checked ONLY on schema_version: 3 edges; v1/v2 edges
    # may not carry MEASURES, and MEASURES may only leave a readout node.
    if fm.get("schema_version") == 3:
        for key in ("clinical_form", "causal_stage", "human_akathisia_evidence", "provenance",
                    "observability", "perturbability"):
            if fm.get(key) in (None, ""):
                rep.error(path, f"schema-3 edge missing required field: {key}")
        for key, allowed in (("clinical_form", CLINICAL_FORMS), ("causal_stage", CAUSAL_STAGES),
                             ("human_akathisia_evidence", HUMAN_AKATHISIA_EVIDENCE),
                             ("provenance", PROVENANCES), ("observability", OBSERVABILITY),
                             ("perturbability", PERTURBABILITY)):
            val = fm.get(key)
            if val is not None and val not in allowed:
                rep.error(path, f"{key} {val!r} not in {sorted(allowed)}")
        verif = fm.get("verification")
        if not isinstance(verif, dict):
            rep.error(path, "schema-3 edge requires a verification mapping "
                            "{quote_check, panel_state, registration}")
        else:
            if verif.get("quote_check") not in QUOTE_CHECKS:
                rep.error(path, f"verification.quote_check {verif.get('quote_check')!r} "
                                f"not in {sorted(QUOTE_CHECKS)}")
            if verif.get("panel_state") not in PANEL_STATES:
                rep.error(path, f"verification.panel_state {verif.get('panel_state')!r} "
                                f"not in {sorted(PANEL_STATES)}")
            if not str(verif.get("registration") or "").strip():
                rep.error(path, "verification.registration must name the registration that "
                                "produced the edge")
    if rel == "MEASURES":
        if fm.get("schema_version") != 3:
            rep.error(path, "relation MEASURES is only legal on a schema_version-3 edge "
                            "(it is the readout registry's measurement relation)")
        if not str(fm.get("from") or "").startswith("readout/"):
            rep.error(path, "relation MEASURES is only legal on an edge whose `from` is a "
                            "readout node")
    if fm.get("human_akathisia_evidence") == "DIRECT" and \
            not str(fm.get("model_system") or "").startswith("HUMAN_"):
        rep.error(path, "human_akathisia_evidence DIRECT requires a HUMAN_* model_system "
                        "(direct human akathisia evidence comes from human measurement)")


def run(graph_dir: Path) -> Report:
    rep = Report()

    node_files: list[tuple[Path, dict]] = []
    edge_files: list[tuple[Path, dict]] = []

    for path in sorted(graph_dir.rglob("*.md")):
        rel = path.relative_to(graph_dir)
        if rel.parts[0] in ("_templates",) or path.name.upper() == "README.MD":
            continue
        fm = parse_frontmatter(path, rep)
        if fm is None:
            continue
        if rel.parts[0] == "edges":
            edge_files.append((path, fm))
        elif rel.parts[0] in DIR_TO_TYPE:
            node_files.append((path, fm))
        else:
            rep.warn(path, f"file sits outside a recognised graph directory ({rel.parts[0]})")

    node_ids = {fm.get("id") for _, fm in node_files if fm.get("id")}
    edge_tiers = {fm.get("id"): fm.get("tier") for _, fm in edge_files
                  if fm.get("id") and fm.get("tier") in TIERS}
    edge_polarities = {fm.get("id"): fm.get("polarity") for _, fm in edge_files if fm.get("id")}

    seen_nodes: dict[str, Path] = {}
    for path, fm in node_files:
        nid = fm.get("id")
        if nid and nid in seen_nodes:
            rep.error(path, f"duplicate node id {nid!r} (also in {seen_nodes[nid]})")
        elif nid:
            seen_nodes[nid] = path
        check_node(path, fm, rep)
        check_experiment_tests(path, fm, node_ids, rep)
    rep.nodes = len(node_files)

    seen_edges: dict[str, Path] = {}
    for path, fm in edge_files:
        eid = fm.get("id")
        if eid and eid in seen_edges:
            rep.error(path, f"duplicate edge id {eid!r} (also in {seen_edges[eid]})")
        elif eid:
            seen_edges[eid] = path
        check_edge(path, fm, node_ids, edge_tiers, edge_polarities, rep)
    rep.edges = len(edge_files)

    return rep


def main() -> int:
    ap = argparse.ArgumentParser(description="Gate 0 — graph schema integrity")
    ap.add_argument("--graph", default="graph", help="path to the graph vault (default: graph)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--json", action="store_true", help="emit machine-readable output")
    args = ap.parse_args()

    graph_dir = Path(args.graph)
    if not graph_dir.is_dir():
        print(f"gate0: no such directory: {graph_dir}", file=sys.stderr)
        return 2

    rep = run(graph_dir)

    if args.json:
        print(json.dumps({
            "nodes": rep.nodes, "edges": rep.edges, "ungrounded": rep.ungrounded,
            "errors": [f.__dict__ for f in rep.errors],
            "warnings": [f.__dict__ for f in rep.warnings],
        }, indent=2))
    else:
        for f in rep.findings:
            print(f)
        print()
        print(f"gate0: {rep.nodes} nodes, {rep.edges} edges, {rep.ungrounded} ungrounded")
        print(f"gate0: {len(rep.errors)} error(s), {len(rep.warnings)} warning(s)")

    failed = bool(rep.errors) or (args.strict and bool(rep.warnings))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
