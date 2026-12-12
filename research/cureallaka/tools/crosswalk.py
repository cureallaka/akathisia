#!/usr/bin/env python3
"""The program's tier crosswalk: docs/TIER-CROSSWALK.json (tier-crosswalk/v1).

    py -B tools/crosswalk.py --write   # rebuild the JSON
    py -B tools/crosswalk.py --check   # exit 1 if the JSON is stale

    from tools.crosswalk import lookup
    lookup("akapath-evidence-tier", "case_report_human")  -> entry dict or None

Maps every foreign evidence label in the program to cureallaka's two axes
(docs/EPISTEMICS.md): a tier CEILING (source strength), a source_class, a
model_system and the epistemic distance of the akathisia claim. Unmapped
fields are null with a `basis` saying why - never guessed. The design-class
rows are produced by calling swarm/lib/resolve.mjs designClassTierCap through
tools/crosswalk_designclass.mjs, not retyped. Ratified 2026-09-30 (ruling 7.5):
every T1-ceiling entry whose akathisia claim is INFERRED carries `ceiling_condition`,
because that ceiling is reachable only with reasoning_grounding on the edge.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT = REPO_ROOT / "docs" / "TIER-CROSSWALK.json"
NODE_SCRIPT = REPO_ROOT / "tools" / "crosswalk_designclass.mjs"

AKAPATH_SRC = "akapath@a2bf0a41 schema/enums.json evidence_tiers / design_classes"
AKASYNTH_SRC = "akasynth@22054be docs/EPISTEMICS.md §1 tier table"
SWARM_SRC = "swarm/AKATHISIA_MECHANISTIC_MODEL_COMPLETE.md lines 5-13"
PRIMARY = "PRIMARY_PEER_REVIEWED"

# label -> (ceiling, source_class, model_system, epistemic, basis); brief T5 default mapping
AKAPATH = {
    "rct_human_akathisia": ("T1", PRIMARY, "HUMAN_RCT", "OBSERVED",
                            "randomised trial in akathisia patients"),
    "rct_human_adjacent": ("T2", PRIMARY, "HUMAN_RCT", "INFERRED",
                           "adjacent population; the akathisia claim is an inference"),
    "open_label_human_akathisia": ("T3", PRIMARY, "HUMAN_OBS", "OBSERVED",
                                   "uncontrolled open-label (EPISTEMICS §1 T3)"),
    "case_series_human": ("T3", PRIMARY, "HUMAN_OBS", "OBSERVED", "case series (EPISTEMICS §1 T3)"),
    "case_report_human": ("T4", PRIMARY, "HUMAN_OBS", "OBSERVED",
                          "single case report (EPISTEMICS §1 T4)"),
    "animal_akathisia_model": ("T1", PRIMARY, "ANIMAL", "INFERRED",
                               "direct experimental measurement; species distance lives in "
                               "model_system/epistemic, not tier (designClassTierCap ANIMAL_OR_INVITRO)"),
    "animal_adjacent": ("T1", PRIMARY, "ANIMAL", "INFERRED",
                        "as animal_akathisia_model; adjacent phenotype keeps the claim INFERRED"),
    "in_vitro": ("T1", PRIMARY, "CELL", "INFERRED",
                 "direct experimental measurement (binding assay); cell-to-patient distance is INFERRED"),
    "mechanistic_inference": ("T5", None, "IN_SILICO", "SPECULATIVE",
                              "declared inference has no source of its own (EPISTEMICS §1 T5); "
                              "source_class null because a citation it carries sets the class"),
}
AKAPATH_UNRESOLVED = ("T3", None, None, None,
                      "pubtypes say only 'Journal Article': conservative T3 cap (precedent: the "
                      "2026-09-21 populate pass); source_class, model_system and epistemic come "
                      "from reading the record")

AKASYNTH = {
    "T1": ("T3", "SECONDARY_REVIEW", None, None,
           "systematic review / meta-analysis: cureallaka's gate-enforced SECONDARY_REVIEW "
           "ceiling is T3 (EPISTEMICS §4) - the weaker meaning governs"),
    "T2": ("T2", PRIMARY, None, None,
           "RCT alone would be cureallaka T1, but the label also admits controlled challenge "
           "studies, which cureallaka §1 does not name at T1 - weaker applies; a single RCT "
           "re-enters at T1 through design-class RCT"),
    "T3": ("T3", PRIMARY, None, None,
           "mixes controlled cohort/case-control (cureallaka T2) with open trials and case "
           "series (cureallaka T3) - weaker applies"),
    "T4": ("T4", None, None, None,
           "mixes case reports (T4), case series (T3) and animal/in-vitro mechanism (T1 with "
           "ANIMAL/CELL model_system) - weaker applies; source_class and model_system per record"),
    "T5": ("T5", None, None, None,
           "tertiary/editorial, patents, unsourced opinion: T5 in both scales; source_class "
           "differs by record (PATENT, none, editorial gap)"),
}
AKASYNTH_EPISTEMIC_BASIS = "; akasynth carries epistemic as its own label on every claim"

SWARM = {
    "T1": (None, None, None, "OBSERVED",
           "direct akathisia evidence (human or validated animal model): tier is per source - "
           "resolve the cited source's design class"),
    "T2": (None, None, None, "INFERRED",
           "analogy from an adjacent condition (RLS, PD, TD, DIP): tier per source; the "
           "akathisia claim is an inference"),
    "T3": ("T5", None, None, "SPECULATIVE",
           "pure mechanistic inference with no behavioural akathisia endpoint (EPISTEMICS §1 T5)"),
}


REASONING_CONDITION = (
    "T1 is reachable only when the importing edge declares reasoning_grounding: an INFERRED edge "
    "with empty reasoning_grounding caps at T5 (EPISTEMICS §3; enforced by "
    "evaluation/gates/gate0_schema.py). Ruling 7.5 requires this to be stated here.")


def _entry(vocab, label, row, extra_basis=""):
    ceiling, sc, ms, ep, basis = row
    return {"vocabulary": vocab, "label": label, "cureallaka_tier_ceiling": ceiling,
            "source_class": sc, "model_system": ms, "akathisia_claim_epistemic": ep,
            "ceiling_condition": REASONING_CONDITION if (ceiling == "T1" and ep == "INFERRED") else None,
            "basis": basis + extra_basis}


def design_class_table():
    out = subprocess.run(["node", str(NODE_SCRIPT)], capture_output=True, text=True,
                         check=True, cwd=REPO_ROOT).stdout
    return json.loads(out)


def build():
    entries = [_entry("akapath-evidence-tier", k, v, f" [{AKAPATH_SRC}]") for k, v in AKAPATH.items()]
    for cls, cap in design_class_table().items():
        basis = cap.get("rationale", "")
        if cap.get("source_class_gap"):
            basis += " Source-class gap: " + cap["source_class_gap"]
        basis += (" [swarm/lib/resolve.mjs designClassTierCap; model_system and epistemic "
                  "are per record - a pubtype fixes neither species nor whether akathisia was studied]")
        entries.append(_entry("design-class", cls, (cap.get("tier"), cap.get("source_class"),
                                                    None, None, basis)))
    for k, v in AKAPATH.items():
        entries.append(_entry("design-class", k, v, f" [akapath lower-case design class; {AKAPATH_SRC}]"))
    entries.append(_entry("design-class", "unresolved", AKAPATH_UNRESOLVED, f" [{AKAPATH_SRC}]"))
    entries += [_entry("akasynth-tier", k, v, AKASYNTH_EPISTEMIC_BASIS + f" [{AKASYNTH_SRC}]")
                for k, v in AKASYNTH.items()]
    entries += [_entry("swarm-model-doc-tier", k, v, f" [{SWARM_SRC}]") for k, v in SWARM.items()]
    entries.append(_entry("akagen-consensus", "not_a_tier", (None, None, None, None,
                          "run agreement is model consistency, not source strength (akagen "
                          "AGENTS.md rule 5); it never maps to a tier")))
    return {"schema": "tier-crosswalk/v1",
            "status": "RATIFIED 2026-09-30 as the program-wide canonical mapping (ruling 7.5, "
                      "docs/rounds/2026-09-25/MAINTAINER-DECISIONS-2026-09-28.md, with its required "
                      "ceiling_condition edit)",
            "target": "cureallaka docs/EPISTEMICS.md (tier = source strength; epistemic = "
                      "distance from data; never merged)",
            "entries": sorted(entries, key=lambda e: (e["vocabulary"], e["label"]))}


def dumps(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


_CACHE = None


def lookup(vocabulary, label):
    global _CACHE
    if _CACHE is None:
        data = json.loads(OUT.read_text(encoding="utf-8"))
        _CACHE = {(e["vocabulary"], e["label"]): e for e in data["entries"]}
    return _CACHE.get((vocabulary, label))


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    text = dumps(build())
    if args.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("TIER-CROSSWALK.json up to date" if ok else "STALE: docs/TIER-CROSSWALK.json")
        return 0 if ok else 1
    OUT.write_bytes(text.encode("utf-8"))
    print(f"wrote {len(build()['entries'])} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
