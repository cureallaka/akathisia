"""RSI-5 T0 (HANDOFF-2026-10-13e §5, P4): the R1 coverage list -> registry/r1-coverage-v1.json.

Drugs: the `chembl:` entities at the subject or object of store/rsi4/statements-b.jsonl, variables stripped to their
entity (rsi1_store.end_entity). Covered: an end (same stripping) of a store/v3 statement whose extraction.route is R1.
The list is the drugs not covered. P4: the inputs are those two stores only; no evaluation-layer list, drugs.json or
affinity-v1.jsonl is read (rsi5_guard is installed first, with no network).

`py -B discovery/mechmap/tools/rsi5_coverage.py [--check]`; `--check` rebuilds in memory and exits 1 when the file is
stale. The file carries no wall-clock time: inputs are pinned by sha256 (of LF bytes for the .jsonl, raw for the .gz).
"""
import gzip
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard  # noqa: E402

rsi5_guard.install()
import rsi1_store as r4s  # noqa: E402

MM = r4s.MM
RSI4 = os.path.join(MM, "store", "rsi4", "statements-b.jsonl")
V3 = os.path.join(MM, "store", "v3", "statements-b.jsonl.gz")
ENTITIES = os.path.join(MM, "store", "rsi4", "entities.jsonl")
OUT = os.path.join(MM, "registry", "r1-coverage-v1.json")
TOOL = "py -B discovery/mechmap/tools/rsi5_coverage.py"
CHEMBL_ID = re.compile(r"chembl:(CHEMBL\d+)")


def rel(p):
    return os.path.relpath(p, MM).replace(os.sep, "/")


def sha(path, lf):
    with open(path, "rb") as f:
        b = f.read()
    return hashlib.sha256(b.replace(b"\r\n", b"\n") if lf else b).hexdigest()


def build():
    drugs = set()
    for r in r4s.read_jsonl(RSI4):
        drugs.update(e for e in (r4s.end_entity(r["subject"]["id"]), r4s.end_entity(r["object"]["id"]))
                     if e.startswith("chembl:"))
    r1_ends, n_r1 = set(), 0
    with gzip.open(V3, "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if (r.get("extraction") or {}).get("route") == "R1":
                n_r1 += 1
                r1_ends.update((r4s.end_entity(r["subject"]["id"]), r4s.end_entity(r["object"]["id"])))
    cov = sorted(drugs - r1_ends, key=lambda d: (len(d), d))
    bad = [d for d in cov if not CHEMBL_ID.fullmatch(d)]
    # cross-check only (not the rule): store/rsi4's DRUG entities, the reading of rsi4_yields.store_drugs_without_r1
    ent = {e["id"] for e in r4s.read_jsonl(ENTITIES) if e.get("kind") == "DRUG"}
    return {
        "schema": "mechmap-r1-coverage/v1",
        "id": "r1-coverage-v1",
        "layer": "method",
        "handoff": "discovery/mechmap/HANDOFF-2026-10-13e.md T0",
        "rule": "chembl: entities at the subject or object of store/rsi4/statements-b.jsonl (variables stripped to their "
                "entity, rsi1_store.end_entity) that are no end (same stripping) of any store/v3 statement with "
                "extraction.route R1. P4: built from those two stores only; seeds-v1.json is not edited",
        "command": TOOL,
        "check": TOOL + " --check",
        "inputs_sha256": {rel(RSI4) + " (LF bytes)": sha(RSI4, True), rel(V3) + " (raw bytes)": sha(V3, False),
                          rel(ENTITIES) + " (LF bytes; cross-check only)": sha(ENTITIES, True)},
        "counts": {
            "store_rsi4_chembl_drugs": len(drugs),
            "store_v3_r1_statements": n_r1,
            "drugs_with_r1": len(drugs & r1_ends),
            "coverage_drugs": len(cov),
            "coverage_ids_not_chembl_molecule_form": len(bad),
        },
        "cross_check_entities_kind_drug": {
            "n": len(ent),
            "without_r1": len(ent - r1_ends),
            "rule_drugs_not_drug_entities": len(drugs - ent),
            "drug_entities_not_rule_drugs": len(ent - drugs),
        },
        "drugs": [{"entity": d, "molecule_chembl_id": (CHEMBL_ID.fullmatch(d) or [None, None])[1]} for d in cov],
    }


def render(doc):
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


def main():
    text = render(build())
    if "--check" in sys.argv[1:]:
        with open(OUT, encoding="utf-8", newline="") as f:
            old = f.read().replace("\r\n", "\n")
        same = old == text
        print("r1-coverage-v1.json " + ("identical" if same else "STALE"))
        return 0 if same else 1
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(json.dumps(json.loads(text)["counts"]), json.dumps(json.loads(text)["cross_check_entities_kind_drug"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
