#!/usr/bin/env python3
"""cureallaka's EXPORT.json (wing-export/v1): the only files other wings may import.

    py -B tools/export_manifest.py           # write EXPORT.json
    py -B tools/export_manifest.py --check   # exit 1 if EXPORT.json is stale

Re-run after any change to a listed artifact and commit both together; a
consumer verifies sha256 against the blob at its pinned commit. Hashes are of
the bytes git stores (CRLF normalised to LF, as core.autocrlf=true does on
add), so a CRLF checkout does not change them. Deterministic: no timestamps.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT = REPO_ROOT / "EXPORT.json"


def _json(path):
    return json.loads((REPO_ROOT / path).read_text(encoding="utf-8"))


def _records(path, kind):
    if kind == "post-withdrawal":
        return len(_json(path)["interventions_stopped_state"]["keys"])
    if kind == "c5":
        return len(_json(path)["rows"])
    if kind == "jsonl":
        return sum(1 for line in (REPO_ROOT / path).read_text(encoding="utf-8").splitlines() if line)
    if kind == "graph-index":
        d = _json(path)
        return d["counts"]["nodes"] + d["counts"]["edges"]
    if kind == "crosswalk":
        return len(_json(path)["entries"])
    if kind == "observatory":
        return len(_json(path)["edges"])
    return None


# id, path, schema, lane, record kind, consumers, description
ARTIFACTS = [
    ("program-output-status-v1", "exports/program-output-status-v1.json", "program-output-status/v1",
     "design", None, ["every wing (supervised output goals and blocked work; counts and hashes only)"],
     "internal design snapshot of final-claim gating and the three project outputs; no scientific validation claim"),
    ("c5-reconciliation-v1", "exports/c5-reconciliation-v1.json", "c5-reconciliation/v1",
     "corpus-counts", "c5", ["akafp (replaces its hand-typed C5 constants)"],
     "each hand-typed C5 post-withdrawal number checked against generated counts (records = typed values)"),
    ("graph-index-v1", "exports/graph-index-v1.json", "graph-index/v1", "literature",
     "graph-index", ["every wing (read the graph without parsing markdown)"],
     "every graph node and edge with tier, epistemic, source_class and grounding (records = nodes + edges)"),
    ("observatory-public", "product/build/public/observatory.json", "observatory-build/v0",
     "literature", "observatory", ["Observatory viewers (internal; not published)"],
     "public-lane Observatory build over graph/ (records = edges shown)"),
    ("oracle-results", "exports/oracle-results.jsonl", "corpus-result/v1", "corpus-counts",
     "jsonl", ["akagen, akapath, akasynth (answers to corpus-query/v1)"],
     "every corpus-result/v1 the oracle produced, one per line (records = results)"),
    ("oracle-schema", "pipeline/oracle/SCHEMA.md", "corpus-query/v1 + corpus-result/v1", "code",
     None, ["any wing authoring a corpus query"],
     "the corpus-query/v1 and corpus-result/v1 contract (Appendix A.2-A.3 verbatim)"),
    ("post-withdrawal-v1", "exports/post-withdrawal-v1.json", "post-withdrawal/v1",
     "corpus-counts", "post-withdrawal", ["akafp (fingerprint inputs)", "akasynth"],
     "four-class counts for interventions tried after the causing drug was stopped (records = keys >= 10 users)"),
    ("tier-crosswalk", "docs/TIER-CROSSWALK.json", "tier-crosswalk/v1", "code", "crosswalk",
     ["every wing that assigns evidence tiers"],
     "DRAFT mapping of every program tier vocabulary onto cureallaka's tier/epistemic axes (records = entries)"),
]


def git_bytes(path):
    data = (REPO_ROOT / path).read_bytes()
    return data.replace(b"\r\n", b"\n")


def build():
    arts = []
    for aid, path, schema, lane, kind, consumers, desc in ARTIFACTS:
        data = git_bytes(path)
        arts.append({"id": aid, "path": path, "schema": schema,
                     "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                     "records": _records(path, kind), "lane": lane,
                     "consumers": consumers, "description": desc})
    return {"schema": "wing-export/v1", "wing": "cureallaka",
            "generator": "tools/export_manifest.py",
            "check": "py -B tools/export_manifest.py --check",
            "artifacts": sorted(arts, key=lambda a: a["id"])}


def dumps(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    text = dumps(build())
    if args.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("EXPORT.json up to date" if ok else "STALE: EXPORT.json")
        return 0 if ok else 1
    OUT.write_bytes(text.encode("utf-8"))
    print(f"wrote EXPORT.json: {len(json.loads(text)['artifacts'])} artifacts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
