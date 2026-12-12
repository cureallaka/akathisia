#!/usr/bin/env python3
"""graph/ -> exports/graph-index-v1.json, so other wings never parse markdown.

    py -B tools/export_graph_index.py           # write
    py -B tools/export_graph_index.py --check   # exit 1 if the export is stale

Frontmatter is read with Gate 0's own parse_frontmatter and the same file walk
(_templates/ and README.md skipped; edges/ = edges; everything else = nodes).
Every node {id, type, status, title} and every edge {id, from, to, relation,
polarity, epistemic, tier, source_class, grounding, asserted_by}, sorted by
id. A corpus_ref grounding value is replaced by "REDACTED" (patient-side ids
never leave the repo). Deterministic: no timestamps.
"""

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "evaluation" / "gates"))

from gate0_schema import Report, parse_frontmatter  # noqa: E402

GRAPH = REPO_ROOT / "graph"
OUT = REPO_ROOT / "exports" / "graph-index-v1.json"
NODE_FIELDS = ("id", "type", "status", "title")
EDGE_FIELDS = ("id", "from", "to", "relation", "polarity", "epistemic", "tier",
               "source_class", "grounding", "asserted_by")


def _grounding(g):
    out = []
    for item in g or []:
        if isinstance(item, dict):
            out.append({k: ("REDACTED" if k == "corpus_ref" else v) for k, v in item.items()})
        else:
            out.append(item)
    return out


def build(graph_dir=GRAPH):
    rep = Report()
    nodes, edges = [], []
    for path in sorted(graph_dir.rglob("*.md")):
        rel = path.relative_to(graph_dir)
        if rel.parts[0] == "_templates" or path.name.upper() == "README.MD":
            continue
        fm = parse_frontmatter(path, rep)
        if fm is None:
            continue
        if rel.parts[0] == "edges":
            e = {f: fm.get(f) for f in EDGE_FIELDS}
            e["grounding"] = _grounding(fm.get("grounding"))
            edges.append(e)
        else:
            nodes.append({f: fm.get(f) for f in NODE_FIELDS})
    if rep.errors:
        raise SystemExit("frontmatter errors: " + "; ".join(f.msg for f in rep.errors))
    key = lambda d: str(d.get("id"))  # noqa: E731
    return {"schema": "graph-index/v1", "source": "cureallaka graph/ (Gate 0 frontmatter)",
            "counts": {"nodes": len(nodes), "edges": len(edges)},
            "nodes": sorted(nodes, key=key), "edges": sorted(edges, key=key)}


def dumps(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2, default=str) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    text = dumps(build())
    if args.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("graph index up to date" if ok else f"STALE: {OUT.relative_to(REPO_ROOT)}")
        return 0 if ok else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(text.encode("utf-8"))
    d = json.loads(text)
    print(f"wrote graph index: {d['counts']['nodes']} nodes, {d['counts']['edges']} edges")
    return 0


if __name__ == "__main__":
    sys.exit(main())
