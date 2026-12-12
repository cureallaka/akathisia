"""R2 admission (HANDOFF-2026-10-05b P6; registry/r2-admission-v1.json).

    py -B discovery/mechmap/tools/admission.py            # re-derive store/v2/admission.jsonl from store v2
    py -B discovery/mechmap/tools/admission.py --check    # exit 1 when the sidecar differs from a re-derivation

store_v2.py writes the sidecar while it builds (it needs the result for the P7 full-text retry); this tool
re-derives it from the tracked projection, offline, with the same compute(), and compares or writes it.
One line per R2 statement admitted by store v2, sorted by stmt_id: stmt_id, indra_hash, admitted, reason:
  MIN_PMIDS       the statement's INDRA statement (extraction.indra_hash) has reader evidence from fewer than 2
                  distinct PMIDs, counted over the records of that INDRA statement the store admitted (reader
                  evidence kept by the P2 rules, side B: C-side evidence never counts, SPEC §5.2);
  SMALL_MOLECULE  a chebi: endpoint (already ChEBI-normalised by store v2) is neither on the list nor a direct
                  is_a child of a listed id (its OLS4 v2 subClassOf parents, tools/chebi.py);
  ADMITTED        otherwise.
The checks run in that order. "Admitted for V-A, V-B and the engine" = admitted by the store and either route R1
or ADMITTED here (admitted_for_use).
"""
import collections
import gzip
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import net_p2b  # noqa: E402
from chebi import Chebi  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
STORE_V2 = os.path.join(MM, "store", "v2")
NAME = "admission.jsonl"
PLAIN_MAX = 50 * 2 ** 20


def rule():
    return load_registry("r2-admission-v1.json")


def compute(records, ch, rl=None):
    """records: store v2 records (full or projection). Returns the sorted sidecar rows for the R2 ones."""
    rl = rl or rule()
    r2 = [r for r in records if r["extraction"]["route"] == "R2"]
    pm = collections.defaultdict(set)
    for r in r2:
        p = r["evidence"].get("pmid")
        if p:
            pm[r["extraction"]["indra_hash"]].add(p)
    allowed = {row["id"].lower() for row in rl["small_molecule_endpoints"]["list"]}
    need = rl["redundancy"]["min_distinct_pmids"]
    ok_cache = {}

    def sm_ok(eid):
        if eid not in ok_cache:
            ok_cache[eid] = eid in allowed or any(p in allowed for p in ch.direct_parents(eid))
        return ok_cache[eid]

    out = []
    for r in r2:
        h = r["extraction"]["indra_hash"]
        if len(pm[h]) < need:
            reason = "MIN_PMIDS"
        else:
            ends = [r["subject"]["id"], r["object"]["id"]]
            reason = "SMALL_MOLECULE" if any(e.startswith("chebi:") and not sm_ok(e) for e in ends) else "ADMITTED"
        out.append({"stmt_id": r["stmt_id"], "indra_hash": h, "admitted": reason == "ADMITTED", "reason": reason})
    out.sort(key=lambda x: x["stmt_id"])
    return out


def admitted_for_use(record, adm):
    """P6: admitted by the store (the caller passes store records) and R1, or ADMITTED in the sidecar."""
    if record["extraction"]["route"] == "R1":
        return True
    a = adm.get(record["stmt_id"])
    return bool(a and a["admitted"])


def text(rows):
    return "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)


def write(store_dir, rows):
    """admission.jsonl, or a deterministic gzip of the same bytes above PLAIN_MAX (as the projection)."""
    data = text(rows).encode("utf-8")
    plain, gz = os.path.join(store_dir, NAME), os.path.join(store_dir, NAME + ".gz")
    os.makedirs(store_dir, exist_ok=True)
    out, other, blob = (plain, gz, data) if len(data) <= PLAIN_MAX else (gz, plain, gzip.compress(data, compresslevel=9, mtime=0))
    with open(out, "wb") as f:
        f.write(blob)
    if os.path.exists(other):
        os.remove(other)
    return os.path.basename(out)


def read(store_dir=STORE_V2):
    """stmt_id -> sidecar row."""
    gz = os.path.join(store_dir, NAME + ".gz")
    if os.path.exists(gz):
        t = gzip.decompress(open(gz, "rb").read()).decode("utf-8")
    else:
        with open(os.path.join(store_dir, NAME), encoding="utf-8") as f:
            t = f.read()
    return {r["stmt_id"]: r for r in (json.loads(l) for l in t.split("\n") if l.strip())}


def main():
    import store  # read_projection
    net_p2b.install()
    net.set_offline(True)
    rows = compute(store.read_projection(STORE_V2), Chebi())
    if sys.argv[1:] == ["--check"]:
        cur = read()
        ok = [cur.get(r["stmt_id"]) for r in rows] == rows and len(cur) == len(rows)
        print("admission --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    name = write(STORE_V2, rows)
    c = collections.Counter(r["reason"] for r in rows)
    print(name, "R2 statements", len(rows), "by reason", dict(sorted(c.items())))


if __name__ == "__main__":
    main()
