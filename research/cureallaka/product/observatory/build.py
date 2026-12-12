#!/usr/bin/env python3
"""Observatory v0 — the filtered public build over graph/.

The Observatory is the product the constraint system exists to protect (review
recommendation 1). This script builds it in one command. It reads ONLY graph/ —
never data/ — so nothing working-set-derived can reach the public lane by
construction (pipeline/extract/OX_WORKING_SET.md: everything from the working
set is HYPOTHESIS-LANE, internal only).

Two lanes:

  --lane public   the product. Reads graph/ only, writes a self-contained
                  index.html (inline CSS, no JavaScript, no external requests
                  beyond pubmed/doi identifier links), observatory.json (the
                  exact filtered data the page renders) and BUILD_INFO.json
                  (git provenance, filter spec, counts, excluded edges with
                  reasons). Tracked in git so the build is inspectable.
  --lane internal additionally renders the four-class denominator table from
                  data/processed/aggregates/interventions_by_class.json into
                  product/build/internal/ — gitignored, never committed
                  (counts only, but working-set-derived; HYPOTHESIS-LANE).

Filter (DISCOVERY_LAB.md §1 as interpreted by the 2026-09-23 review, F6):
node status active; edge epistemic in {OBSERVED, INFERRED}; tier T1–T4
("tier >= T4" read as "at least as strong as T4"); non-empty grounding whose
identifiers match Gate 0's grounding patterns. Never rendered: corpus_counts,
corpus_ref grounding. Constraint 5: tier and polarity stay separate columns;
no merged score anywhere. GATES.md consequence #1: no ranking of any kind.

Usage:
    python product/observatory/build.py [--lane public|internal]
                                        [--graph DIR] [--out DIR] [--repo DIR]
"""

from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("build: pyyaml is required (pip install pyyaml)", file=sys.stderr)
    sys.exit(2)

# Make the sibling gate importable so the grounding patterns are imported, not
# copied (a copied regex is a fork that drifts).
_REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_REPO_ROOT / "evaluation" / "gates"))

from gate0_schema import (  # noqa: E402
    GROUNDING_PATTERNS,
    TIERS as ALL_TIERS,
    Report as Gate0Report,
    check_edge as gate0_check_edge,
)

# ---------------------------------------------------------------------------
# Filter spec — the single place it is defined. BUILD_INFO carries this dict so
# every build states exactly what was included.
# ---------------------------------------------------------------------------

FILTER_SPEC = {
    # Key is `label`, not `name`: the privacy gate structurally blocks any JSON key
    # called `name` (OQ-1), and a build artifact must pass that gate unmodified.
    "label": "DISCOVERY_LAB §1 filtered view (2026-09-23 reading)",
    "node_status": ["active"],
    "edge_epistemic": ["OBSERVED", "INFERRED"],
    "tier_included": ["T1", "T2", "T3", "T4"],
    "tier_rule": "tier T1-T4 inclusive (stronger is included; T5 never renders)",
    "grounding": "non-empty; every identifier must match gate0_schema.GROUNDING_PATTERNS",
    "never_rendered": ["corpus_counts (any value)", "corpus_ref grounding identifiers"],
    "corpus_lane": "public lane reads graph/ only; data/ is never opened",
}

ELIGIBLE_EPISTEMIC = {"OBSERVED", "INFERRED"}
ELIGIBLE_TIERS = {"T1", "T2", "T3", "T4"}
ID_LINKS = {
    "pmid": "https://pubmed.ncbi.nlm.nih.gov/{}/",
    "doi": "https://doi.org/{}",
}
# ChEMBL document ids link only in the binding section, where the importer
# (swarm/tools/import-chembl-binds.mjs) guarantees they are documents. Pattern
# checked once on 2026-09-26 (HTTP 200, page titled with the document).
CHEMBL_DOC_LINK = "https://www.ebi.ac.uk/chembl/explore/document/{}"

FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*(\n|\Z)", re.DOTALL)

BANNER_LINES = [
    "Research hypothesis-generation, not medical advice.",
    "Akathisia is associated with suicidality; treatment decisions belong with a clinician.",
    "Every row below is a literature claim with a resolvable identifier; nothing here is a "
    "treatment recommendation.",
]


def parse_frontmatter(path: Path) -> dict | None:
    """Parse YAML frontmatter; return None when the file has none (excluded)."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None
    try:
        data = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        return None
    if not isinstance(data, dict):
        return None
    data["_body"] = text[m.end():]
    return data


def load_nodes(graph_dir: Path) -> dict[str, dict]:
    """Load node frontmatter keyed by node id (graph directory layout)."""
    from gate0_schema import DIR_TO_TYPE  # plural dir -> singular type

    nodes: dict[str, dict] = {}
    for path in sorted(graph_dir.rglob("*.md")):
        rel = path.relative_to(graph_dir)
        if not rel.parts or rel.parts[0] in ("_templates", "edges"):
            continue
        if path.name.upper() == "README.MD":
            continue
        if rel.parts[0] not in DIR_TO_TYPE:
            continue
        fm = parse_frontmatter(path)
        if fm and fm.get("id"):
            fm["_path"] = str(path.relative_to(graph_dir)).replace("\\", "/")
            fm["_body"] = fm.get("_body") or ""
            nodes[fm["id"]] = fm
    return nodes


def grounding_identifiers(fm: dict) -> list[tuple[str, str]]:
    """Well-formed (scheme, value) pairs from an edge's grounding list.

    corpus_ref is intentionally dropped: corpus identifiers never render in a
    public build. Malformed identifiers are dropped (the gate flags them).
    """
    out: list[tuple[str, str]] = []
    for entry in fm.get("grounding") or []:
        if not isinstance(entry, dict) or len(entry) != 1:
            continue
        (scheme, value), = entry.items()
        if scheme == "corpus_ref":
            continue
        pat = GROUNDING_PATTERNS.get(scheme)
        if pat is None or not pat.match(str(value)):
            continue
        out.append((scheme, str(value)))
    return out


def collect_edges(graph_dir: Path, nodes: dict[str, dict]) -> tuple[list[dict], list[dict]]:
    """Iterate edge files; return (eligible edges sorted by from-node id then edge
    id, excluded edges with reasons).

    Eligibility is two-layered, both reused rather than reimplemented:
      1. the gate layer — gate0_schema.check_edge() must find no error in the
         edge (schema mechanics, grounding, ceilings, weakest link, self-review,
         denominators, quantitative, SILENT rules);
      2. the render layer — edge_passes() (endpoint nodes active, epistemic and
         tier renderable, and a well-formed non-corpus identifier present, since
         corpus_ref grounding never renders in a public build).
    """
    edges_dir = graph_dir / "edges"
    edges, excluded = [], []
    if not edges_dir.is_dir():
        return edges, excluded
    edge_files = sorted(edges_dir.glob("E-*.md"))
    fms: list[tuple[Path, dict | None]] = [(p, parse_frontmatter(p)) for p in edge_files]

    # cross-edge tables the gate's derivation-path checks need
    edge_tiers = {fm.get("id"): fm.get("tier") for _, fm in fms
                  if fm and fm.get("id") and fm.get("tier") in ALL_TIERS}
    edge_polarities = {fm.get("id"): fm.get("polarity") for _, fm in fms
                       if fm and fm.get("id")}
    node_ids = set(nodes)

    for path, fm in fms:
        if fm is None:
            excluded.append({"id": path.stem, "reasons": ["unparseable frontmatter"]})
            continue
        rep = Gate0Report()
        gate0_check_edge(path, fm, node_ids, edge_tiers, edge_polarities, rep)
        gate_reasons = [f"gate0: {f.message}" for f in rep.errors]
        render_ok, render_reasons, ids = edge_passes(fm, nodes)
        reasons = gate_reasons + render_reasons
        eid = fm.get("id") or path.stem
        if reasons:
            excluded.append({"id": eid, "reasons": reasons})
            continue
        links = [{"scheme": s, "value": v,
                  "url": ID_LINKS[s].format(v) if s in ID_LINKS else ""}
                 for s, v in ids]
        edges.append({
            "id": eid,
            "from": fm.get("from"),
            "to": fm.get("to"),
            "relation": fm.get("relation"),
            "polarity": fm.get("polarity"),
            "tier": fm.get("tier"),
            "epistemic": fm.get("epistemic"),
            "source_class": fm.get("source_class"),
            "model_system": fm.get("model_system"),
            "identifiers": links,
            "confound_note": _clip(fm.get("confound_note")),
            "scope_note": _clip(fm.get("scope_note")),
            "asserted_by": fm.get("asserted_by"),
            "quantitative": fm.get("quantitative") if isinstance(fm.get("quantitative"), dict) else None,
            "non_selective": bool(fm.get("non_selective")),
        })
    edges.sort(key=lambda e: (str(e["from"]), str(e["id"])))
    return edges, excluded


def _clip(value, limit: int = 300) -> str | None:
    """Truncate a note to `limit` chars (the page contract)."""
    if value is None:
        return None
    s = " ".join(str(value).split())
    if len(s) <= limit:
        return s
    return s[: limit - 1].rstrip() + "…"


def edge_passes(fm: dict, nodes: dict[str, dict]) -> tuple[bool, list[str], list[tuple[str, str]]]:
    """The render layer of the filter. Returns (eligible, reasons, well-formed ids).

    Renderable means: both endpoint nodes exist and are status: active; epistemic
    OBSERVED|INFERRED; tier T1|T2|T3|T4; and at least one well-formed non-corpus
    identifier (corpus_ref grounding never renders in a public build). Schema
    validity itself is gate0_check_edge's job, not this function's.
    """
    reasons: list[str] = []
    for end in ("from", "to"):
        ref = fm.get(end)
        node = nodes.get(ref)
        if node is None:
            reasons.append(f"{end} node missing: {ref!r}")
        elif node.get("status") != "active":
            reasons.append(f"{end} node {ref} status={node.get('status')!r}")
    if fm.get("epistemic") not in ELIGIBLE_EPISTEMIC:
        reasons.append(f"epistemic {fm.get('epistemic')!r} not renderable")
    if fm.get("tier") not in ELIGIBLE_TIERS:
        reasons.append(f"tier {fm.get('tier')!r} not renderable (T5 never renders)")
    raw = fm.get("grounding") or []
    ids = grounding_identifiers(fm)
    if not raw:
        reasons.append("no grounding list")
    elif not ids:
        reasons.append("no well-formed non-corpus grounding identifier")
    return (not reasons), reasons, ids


def node_title(node_id: str, nodes: dict[str, dict]) -> str:
    fm = nodes.get(node_id)
    if not fm:
        return str(node_id)
    return str(fm.get("title") or node_id)


def _git(args: list[str]) -> str | None:
    """Run git in the repo root; return stripped stdout or None. Used for build
    provenance only — the build never depends on git being present."""
    try:
        out = subprocess.run(
            ["git", "-C", str(_REPO_ROOT), *args],
            capture_output=True, text=True, timeout=30, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return out.stdout.strip() or None


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

CSS = """
body { font-family: Georgia, 'Times New Roman', serif; margin: 0; color: #1a1a1a;
       background: #fafafa; line-height: 1.55; }
.wrap { max-width: 1080px; margin: 0 auto; padding: 1.2rem 1.4rem 4rem; }
.banner { background: #7a1f1f; color: #fff; padding: 1rem 1.4rem; }
.banner strong { display: block; margin-bottom: .35rem; }
.banner p { margin: .25rem 0; font-size: .95rem; }
h1 { font-size: 1.6rem; margin: 1.2rem 0 .4rem; }
h2 { border-bottom: 2px solid #444; padding-bottom: .25rem; margin-top: 2.2rem;
     font-size: 1.25rem; }
table { border-collapse: collapse; width: 100%; margin: .8rem 0 1.4rem; font-size: .88rem;
        background: #fff; }
th, td { border: 1px solid #999; padding: .35rem .5rem; text-align: left;
         vertical-align: top; }
th { background: #eee; }
td.num { text-align: right; white-space: nowrap; }
.meta { color: #444; font-size: .85rem; }
.note { background: #f4f4ec; border: 1px solid #ccc; padding: .7rem .9rem;
        margin: .8rem 0; }
a { color: #114488; }
code, .mono { font-family: Consolas, monospace; font-size: .9em; }
footer { margin-top: 3rem; border-top: 1px solid #999; padding-top: .8rem;
         font-size: .8rem; color: #444; }
"""


def esc(v) -> str:
    return html.escape("—" if v is None else str(v))


def render_edge_table(edges: list[dict], nodes: dict[str, dict]) -> str:
    out = [
        "<table>",
        "<thead><tr><th>from</th><th>relation</th><th>to</th><th>polarity</th>"
        "<th>tier</th><th>epistemic</th><th>source class</th><th>model system</th>"
        "<th>identifier</th><th>notes</th></tr></thead><tbody>",
    ]
    for e in edges:
        notes = []
        if e.get("confound_note"):
            notes.append("confound: " + e["confound_note"])
        if e.get("scope_note"):
            notes.append("scope: " + e["scope_note"])
        # Only PubMed and DOI identifiers become links (the page's single allowed
        # outbound class); every other resolvable identifier renders as plain text.
        links = " ".join(
            (
                f'<a href="{html.escape(l["url"], quote=True)}">'
                f'{esc(l["scheme"])}:{esc(l["value"])}</a>'
                if l["url"]
                else f"{esc(l['scheme'])}:{esc(l['value'])}"
            )
            for l in e["identifiers"]
        )
        out.append(
            "<tr>"
            f"<td>{esc(node_title(e['from'], nodes))}<br><span class='meta mono'>{esc(e['from'])}</span></td>"
            f"<td>{esc(e['relation'])}</td>"
            f"<td>{esc(node_title(e['to'], nodes))}<br><span class='meta mono'>{esc(e['to'])}</span></td>"
            f"<td>{esc(e['polarity'])}</td>"
            f"<td class='num'>{esc(e['tier'])}</td>"
            f"<td>{esc(e['epistemic'])}</td>"
            f"<td>{esc(e['source_class'])}</td>"
            f"<td>{esc(e['model_system'])}</td>"
            f"<td>{links}</td>"
            f"<td>{esc(' | '.join(notes)) if notes else '—'}</td>"
            "</tr>"
        )
    out.append("</tbody></table>")
    return "\n".join(out)


def render_binds_table(edges: list[dict], nodes: dict[str, dict]) -> str:
    """Measured binding: one row per BINDS edge, sorted by edge id (no ranking)."""
    out = [
        "<table>",
        "<thead><tr><th>edge</th><th>compound</th><th>receptor / target</th><th>measure</th>"
        "<th>value</th><th>unit</th><th>non-selective</th><th>tier</th><th>identifier</th>"
        "</tr></thead><tbody>",
    ]
    for e in sorted(edges, key=lambda e: str(e["id"])):
        q = e.get("quantitative") or {}
        links = []
        for l in e["identifiers"]:
            url = l["url"] or (CHEMBL_DOC_LINK.format(l["value"]) if l["scheme"] == "chembl" else "")
            label = f"{esc(l['scheme'])}:{esc(l['value'])}"
            links.append(f'<a href="{html.escape(url, quote=True)}">{label}</a>' if url else label)
        out.append(
            "<tr>"
            f"<td class='mono'>{esc(e['id'])}</td>"
            f"<td>{esc(node_title(e['from'], nodes))}</td>"
            f"<td>{esc(node_title(e['to'], nodes))}<br><span class='meta mono'>{esc(e['to'])}</span></td>"
            f"<td>{esc(q.get('measure'))}</td>"
            f"<td class='num'>{esc(q.get('value'))}</td>"
            f"<td>{esc(q.get('unit'))}</td>"
            f"<td>{'yes' if e.get('non_selective') else 'no'}</td>"
            f"<td class='num'>{esc(e['tier'])}</td>"
            f"<td>{' '.join(links)}</td>"
            "</tr>"
        )
    out.append("</tbody></table>")
    return "\n".join(out)


def _section(body: str, heading: str, limit: int = 300) -> str | None:
    """Text of one '## heading' section of a node body, clipped to `limit` characters."""
    m = re.search(r"^## " + re.escape(heading) + r"[ \t]*$(.*?)(?=^## |\Z)", body,
                  re.MULTILINE | re.DOTALL)
    text = m.group(1).strip() if m else ""
    return _clip(text, limit) if text else None


def render_hypothesis_section(nodes: dict[str, dict]) -> str:
    parts = [
        "<h2>Hypotheses under test</h2>",
        "<p>Competing mechanistic models carried by the graph (<code>graph/hypotheses/</code>), "
        "listed by id. Each is a model that could be wrong, stated with the result that would "
        "kill it; none of them is a finding, and their order means nothing.</p>",
    ]
    hyps = [(nid, fm) for nid, fm in sorted(nodes.items()) if str(nid).startswith("hypothesis/")]
    if not hyps:
        parts.append("<p>No hypothesis nodes in the graph yet.</p>")
        return "\n".join(parts)
    parts.append("<table><thead><tr><th>hypothesis</th><th>status</th><th>competing models</th>"
                 "<th>kill condition (first 300 characters)</th></tr></thead><tbody>")
    for nid, fm in hyps:
        parts.append(
            "<tr>"
            f"<td>{esc(fm.get('title') or nid)}<br><span class='meta mono'>{esc(nid)} · "
            f"{esc(fm.get('hypothesis_id'))}</span></td>"
            f"<td>{esc(fm.get('status'))}</td>"
            f"<td class='num'>{len(fm.get('competes_with') or [])}</td>"
            f"<td>{esc(_section(fm.get('_body') or '', 'Kill condition'))}</td>"
            "</tr>")
    parts.append("</tbody></table>")
    return "\n".join(parts)


def render_experiment_section(nodes: dict[str, dict]) -> str:
    parts = [
        "<h2>What would settle it</h2>",
        "<p>Proposed discriminating experiments carried by the graph "
        "(<code>graph/experiments/</code>, status active). These are study designs the "
        "programme believes are missing, not results.</p>",
    ]
    found = False
    for nid, fm in sorted(nodes.items()):
        if not str(nid).startswith("experiment/"):
            continue
        if fm.get("status") != "active":
            continue
        found = True
        parts.append(f"<h3>{esc(fm.get('title') or nid)}</h3>")
        tests = [t for t in (fm.get("tests") or []) if isinstance(t, str)]
        if tests:
            parts.append("<p class='meta'>Discriminates between: " + "; ".join(
                f"{esc(node_title(t, nodes))} (<span class='mono'>{esc(t)}</span>)"
                for t in tests) + "</p>")
        body = fm.get("_body") or ""
        # Provenance note (an import line) is meta, not design content: keep it, but
        # as a small-print line. Everything else renders as markdown-lite paragraphs.
        lines = [ln for ln in body.splitlines() if ln.strip()]
        parts.append("<div class='note'>")
        for ln in lines:
            stripped = ln.strip()
            if stripped.startswith(">"):
                parts.append(f"<p class='meta'>{esc(stripped.lstrip('> '))}</p>")
            elif stripped.startswith(("-", "•")):
                parts.append(f"<p>• {esc(stripped.lstrip('-• '))}</p>")
            elif stripped.startswith("#"):
                continue  # section headings collapse; the design text is what matters
            else:
                parts.append(f"<p>{esc(stripped)}</p>")
        parts.append("</div>")
    if not found:
        parts.append("<p>No active experiment nodes in the graph yet.</p>")
    return "\n".join(parts)


def render_page(data: dict) -> str:
    edges = data["edges"]
    binds = [e for e in edges if e["relation"] == "BINDS"]
    supports = [e for e in edges if e["polarity"] == "SUPPORTS" and e["relation"] != "BINDS"]
    contradicts = [e for e in edges if e["polarity"] == "CONTRADICTS"]
    mixed = [e for e in edges if e["polarity"] in ("MIXED", "SILENT")]
    nodes = data["_nodes"]
    bi = data["build_info"]

    parts = [
        "<!DOCTYPE html>",
        "<html lang=\"en\"><head><meta charset=\"utf-8\">",
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">",
        "<title>Akathisia Observatory — literature claims, filtered</title>",
        f"<style>{CSS}</style></head><body>",
        "<div class='banner'><strong>Research hypothesis-generation — not medical advice."
        "</strong>",
        f"<p>{esc(BANNER_LINES[1])}</p>",
        f"<p>{esc(BANNER_LINES[2])}</p></div>",
        "<div class='wrap'>",
        "<h1>Akathisia Observatory</h1>",
        "<p>What this page is: a filtered, read-only view of a research graph of "
        "literature claims about akathisia and its treatment mechanisms. It collects what "
        "peer-reviewed sources say a compound, receptor or mechanism does, and separates "
        "claims that support a relation from claims that contradict it. It is built for "
        "researchers; the constraint system behind it (independent evidence tiers, "
        "resolvable identifiers, adversarial review) exists so that a guess dressed as a "
        "finding cannot ship. Nothing here is a treatment recommendation; no patient data "
        "is rendered on this page.</p>",
    ]

    parts.append("<h2>Literature edges that support a relation</h2>")
    if supports:
        parts.append(render_edge_table(supports, nodes))
    else:
        parts.append("<p>None in the current graph.</p>")

    parts.append("<h2>Literature edges that contradict a relation</h2>")
    if contradicts:
        parts.append(render_edge_table(contradicts, nodes))
    else:
        parts.append("<p>None in the current graph.</p>")

    parts.append("<h2>Mixed and silent sources</h2>")
    parts.append("<p class='meta'>MIXED: the source reports both supporting and "
                 "contradicting findings. SILENT: the source is on-topic but did not "
                 "measure what the claim concerns — scope, not absence of effect.</p>")
    if mixed:
        parts.append(render_edge_table(mixed, nodes))
    else:
        parts.append("<p>None in the current graph.</p>")

    parts.append("<h2>Measured binding (ChEMBL-grounded)</h2>")
    parts.append("<p class='meta'>Drug–target binding measurements, one ChEMBL record per pair, "
                 "sorted by edge id. Binding is not an outcome: these rows never say a drug helps "
                 "or harms akathisia, and a non-selective drug binds many other targets too.</p>")
    if binds:
        parts.append(render_binds_table(binds, nodes))
    else:
        parts.append("<p>None in the current graph.</p>")

    parts.append(render_hypothesis_section(nodes))
    parts.append(render_experiment_section(nodes))

    # --- Patient-reported outcomes: schema only ---
    parts.append("<h2>Patient-reported outcomes</h2>")
    parts.append(
        "<div class='note'>"
        "<p><strong>0 signals promoted to public.</strong> The programme's patient-reported "
        "layer is kept in a separate hypothesis lane. A signal reaches a public build only "
        "after the specific signal's users are re-extracted with the pinned verification "
        "model under the programme's versioning rules (maintainer decision, per-signal). "
        "Nothing from that lane is shown on this page.</p>"
        "<p>The table this page will carry once a signal is promoted is fixed in advance — "
        "four outcome classes over named users, always all four:</p>"
        "<table><thead><tr><th>intervention</th><th>positive</th><th>negative</th>"
        "<th>neutral</th><th>indeterminate</th><th>denominator (named users)</th>"
        "<th>status vs. minimum subgroup size</th></tr></thead><tbody>"
        "<tr><td>—</td><td>—</td><td>—</td><td>—</td><td>—</td><td>—</td>"
        "<td>no signal promoted</td></tr>"
        "</tbody></table>"
        "<p class='meta'>Minimum subgroup sizes before any signal language: &ge;500 "
        "distinct named users for a bounded subset, &ge;5,000 for a pooled/unbounded one; "
        "below that, numbers ship only in an explicitly labelled UNDERPOWERED lane with "
        "full denominators and no ranking.</p>"
        "<p><strong>Gates 2 and 3 have not passed; no ranking of any kind is published."
        "</strong></p>"
        "</div>"
    )

    # --- Provenance ---
    parts.append("<h2>Build provenance</h2>")
    parts.append("<table><tbody>")
    parts.append(f"<tr><th>source git sha</th><td class='mono'>{esc(bi.get('source_git_sha'))}</td></tr>")
    parts.append(f"<tr><th>source commit date</th><td class='mono'>{esc(bi.get('source_git_commit_date'))}</td></tr>")
    parts.append(f"<tr><th>filter</th><td>{esc(bi['filter_spec']['label'])}</td></tr>")
    parts.append(f"<tr><th>edges shown</th><td class='num'>{len(edges)}</td></tr>")
    parts.append(f"<tr><th>edges excluded</th><td class='num'>{len(data['excluded_edges'])}</td></tr>")
    parts.append("</tbody></table>")
    parts.append("<h3>Excluded edges (with reasons)</h3>")
    if data["excluded_edges"]:
        parts.append("<table><thead><tr><th>edge</th><th>reason(s)</th></tr></thead><tbody>")
        for x in data["excluded_edges"]:
            parts.append(f"<tr><td class='mono'>{esc(x['id'])}</td>"
                         f"<td>{esc('; '.join(x['reasons']))}</td></tr>")
        parts.append("</tbody></table>")
    else:
        parts.append("<p>None — every edge passed the filter.</p>")

    parts.append(
        "<footer>Generated by product/observatory/build.py from the repository's graph/ "
        "substrate. Self-contained page: no JavaScript, no external assets; the only "
        "outbound links are PubMed, DOI and ChEMBL document identifier resolvers. Filter: "
        + esc(bi["filter_spec"]["label"]) + ".</footer>"
    )
    parts.append("</div></body></html>")
    return "\n".join(parts)


def build_lane_public(graph_dir: Path, out_dir: Path) -> dict:
    nodes = load_nodes(graph_dir)
    edges, excluded = collect_edges(graph_dir, nodes)
    sha = _git(["rev-parse", "HEAD"])
    date = _git(["log", "-1", "--format=%cI"])
    build_info = {
        "lane": "public",
        "filter_spec": dict(FILTER_SPEC),
        "source_git_sha": sha,
        "source_git_commit_date": date,
        "counts": {
            "nodes": len(nodes),
            "edges_total": len(edges) + len(excluded),
            "edges_shown": len(edges),
            "edges_excluded": len(excluded),
        },
        "excluded_edges": excluded,
    }
    data = {
        "lane": "public",
        "build_info": build_info,
        "edges": edges,
        "excluded_edges": excluded,
        "_nodes": nodes,
    }
    html_text = render_page(data)

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html_text, encoding="utf-8", newline="\n")
    # observatory.json = the exact filtered data the page renders (minus internals)
    public_json = {k: v for k, v in data.items() if not k.startswith("_")}
    (out_dir / "observatory.json").write_text(
        json.dumps(public_json, indent=2, ensure_ascii=False, sort_keys=False) + "\n",
        encoding="utf-8", newline="\n")
    (out_dir / "BUILD_INFO.json").write_text(
        json.dumps(build_info, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8", newline="\n")
    return build_info


def build_lane_internal(graph_dir: Path, out_dir: Path, repo_root: Path) -> dict:
    """Internal lane: adds the four-class denominator table from the working-set
    aggregates. Counts and enums only; gitignored output; never committed."""
    agg_path = repo_root / "data" / "processed" / "aggregates" / "interventions_by_class.json"
    if not agg_path.exists():
        print(f"build: internal lane requires {agg_path} (gitignored aggregate); not found",
              file=sys.stderr)
        sys.exit(2)
    table = json.loads(agg_path.read_text(encoding="utf-8"))
    # The internal page wraps the same public sections plus the working-set table,
    # every row carrying the HYPOTHESIS-LANE banner.
    nodes = load_nodes(graph_dir)
    edges, excluded = collect_edges(graph_dir, nodes)
    build_info = {
        "lane": "internal",
        "filter_spec": dict(FILTER_SPEC),
        "source_git_sha": _git(["rev-parse", "HEAD"]),
        "source_git_commit_date": _git(["log", "-1", "--format=%cI"]),
        "counts": {
            "nodes": len(nodes),
            "edges_total": len(edges) + len(excluded),
            "edges_shown": len(edges),
            "edges_excluded": len(excluded),
            "aggregate_table_rows": _count_rows(table),
        },
        "excluded_edges": excluded,
        "hypothesis_lane": True,
    }
    data = {"lane": "internal", "build_info": build_info, "edges": edges,
            "excluded_edges": excluded, "_nodes": nodes, "aggregate": table}
    html_text = render_page(data)
    html_text = html_text.replace(
        "<h1>Akathisia Observatory</h1>",
        "<h1>Akathisia Observatory — INTERNAL lane</h1>"
        "<div class='banner'><strong>HYPOTHESIS-LANE — working-set derived. Never publish, "
        "never commit, never rank.</strong></div>")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html_text, encoding="utf-8", newline="\n")
    (out_dir / "observatory.json").write_text(
        json.dumps({k: v for k, v in data.items() if not k.startswith("_")},
                   indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8", newline="\n")
    (out_dir / "BUILD_INFO.json").write_text(
        json.dumps(build_info, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8", newline="\n")
    return build_info


def _count_rows(table) -> int:
    if isinstance(table, dict):
        return sum(len(v) if isinstance(v, list) else 1 for v in table.values())
    if isinstance(table, list):
        return len(table)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Observatory v0 filtered build")
    ap.add_argument("--lane", choices=["public", "internal"], default="public")
    ap.add_argument("--graph", default=str(_REPO_ROOT / "graph"))
    ap.add_argument("--out", default=None,
                    help="output dir (default product/build/<lane>)")
    ap.add_argument("--repo-root", default=str(_REPO_ROOT))
    args = ap.parse_args()

    graph_dir = Path(args.graph).resolve()
    repo_root = Path(args.repo_root).resolve()
    if args.out:
        out_dir = Path(args.out).resolve()
    else:
        out_dir = repo_root / "product" / "build" / args.lane

    if args.lane == "public":
        info = build_lane_public(graph_dir, out_dir)
    else:
        info = build_lane_internal(graph_dir, out_dir, repo_root)

    print(f"observatory: lane={args.lane} -> {out_dir}")
    print(f"observatory: edges shown {info['counts']['edges_shown']}, "
          f"excluded {info['counts']['edges_excluded']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
