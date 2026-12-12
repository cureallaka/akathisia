"""ChEMBL check (HANDOFF-2026-10-05b P10; va-v2.json chembl_check). Deterministic; no model call; offline.

    py -B discovery/mechmap/tools/chembl_check.py            # -> runs/P2B/chembl-check.json
    py -B discovery/mechmap/tools/chembl_check.py --check    # exit 1 when the file is stale

For every ChEMBL statement in store v2 (extraction.tool chembl_rest), the source record is re-read from the cache
and three things are confirmed:
  relation   a mechanism's action type through mappings-v1.json (INHIBITOR -> INHIBITS_TRANSPORT when the target
             resolves to a protein whose gene symbol starts with SLC); an affinity line gives BINDS;
  target     the mechanism's (or affinity line's) target_chembl_id resolves to the statement's object, and the
             molecule to its subject (resolve.Resolver, the lookups store v2 made, replayed in store v2's order);
  reference  a mechanism with PubMed refs: the statement's PMID is one of them; with none: no PMID and db_record
             chembl_mechanism:<mec_id>; an affinity line: the PMID of its earliest-year document with a PubMed id,
             or no PMID when it has none.
Source of a statement: evidence.db_record chembl_mechanism:<mec_id> -> that mechanism; otherwise (BINDS) the
affinity-v1.jsonl lines of the statement's drug whose target resolves to its object.
Output: counts by kind and result, and every mismatch as {stmt_id, check, expected, found} (ids only).
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cands_v2  # noqa: E402
import net  # noqa: E402
import net_p2b  # noqa: E402
import r1_chembl  # noqa: E402
import r1_signor  # noqa: E402
import store  # noqa: E402
import store_v2  # noqa: E402
from chebi import Chebi  # noqa: E402
from famplex import FamPlex  # noqa: E402
from mmlib import load_registry  # noqa: E402
from resolve import Lookups, Quarantine, Resolver  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "runs", "P2B", "chembl-check.json")


def resolver_as_store_v2():
    """(res, seeds, release): store v2's first phase (candidates, P2 prefetch, P2-type resolution), offline."""
    net_p2b.install()
    net.set_offline(True)
    seeds = store.read_json(os.path.join(MM, "registry", "seeds-v1.json"))
    maps = store.read_json(os.path.join(MM, "registry", "mappings-v2.json"))
    release = store.chembl_release()
    lk = Lookups()
    res = Resolver(lk, FamPlex())
    r1_chembl.fetch(seeds, lk)
    a_chembl = r1_chembl.candidates(seeds, maps, lk, release, store_v2.RUN_ID)
    a_signor = r1_signor.candidates(seeds, maps, store_v2.RUN_ID)
    a_r2, _ = cands_v2.r2_candidates(seeds, maps, store_v2.RUN_ID, {})
    p2c = a_chembl + a_signor + [c for c in a_r2 if c["indra_type"] not in store_v2.V2_TYPES]
    store.prefetch(res, p2c)
    store_v2.resolve_all(res, Chebi(), p2c, collections.Counter(), {})
    return res, seeds, release


def target_id(res, tid):
    try:
        return res.chembl_target(tid)[0]["id"]
    except Quarantine as q:
        return "QUARANTINE:" + q.reason


def drug_id(res, mid):
    try:
        return res.drug_or_chebi(mid, None, (), "CHEMBL_MOLECULE")["id"]
    except Quarantine as q:
        return "QUARANTINE:" + q.reason


def check_statements(stmts, res, seeds, mv1):
    amap = {r["action_type"]: r for r in mv1["chembl_action_types"]}
    drugs = r1_chembl.a_seed_drugs(seeds)
    mech = {}
    for d in drugs:
        for m in r1_chembl.mechanisms(d):
            mech[str(m.get("mec_id"))] = (d, m)
    lines = r1_chembl.affinity_lines(drugs)
    counts = collections.Counter()
    bad = []

    def miss(s, what, exp, got):
        bad.append({"stmt_id": s["stmt_id"], "check": what, "expected": exp, "found": got})

    for s in stmts:
        if s["extraction"]["tool"] != "chembl_rest":
            continue
        ev = s["evidence"]
        dbr = str(ev.get("db_record") or "")
        ok = True
        if dbr.startswith("chembl_mechanism:"):
            kind = "MECHANISM"
            src = mech.get(dbr.split(":", 1)[1])
            if src is None:
                miss(s, "source", dbr, None)
                counts[kind + "|NO_SOURCE"] += 1
                continue
            d, m = src
            tid = m.get("target_chembl_id")
            exp_obj = target_id(res, tid)
            row = amap.get(m.get("action_type") or "") or {}
            rel = row.get("relation", "UNMAPPED")
            te = res.entities.get(exp_obj) or {}
            if row.get("relation_if_target_gene_starts_SLC") and te.get("kind") == "PROTEIN" and str(te.get("label")).upper().startswith("SLC"):
                rel = row["relation_if_target_gene_starts_SLC"]
            refs = sorted({str(r.get("ref_id")).strip() for r in m.get("mechanism_refs") or []
                           if r.get("ref_type") == "PubMed" and str(r.get("ref_id") or "").strip().isdigit()}, key=int)
            if s["relation"] != rel:
                ok = False
                miss(s, "relation", rel, s["relation"])
            if s["object"]["id"] != exp_obj:
                ok = False
                miss(s, "target", exp_obj, s["object"]["id"])
            if s["subject"]["id"] != drug_id(res, d):
                ok = False
                miss(s, "molecule", drug_id(res, d), s["subject"]["id"])
            if refs and ev.get("pmid") not in refs:
                ok = False
                miss(s, "reference", refs, ev.get("pmid"))
            if not refs and ev.get("pmid"):
                ok = False
                miss(s, "reference", None, ev.get("pmid"))
        else:
            kind = "AFFINITY"
            mine = [a for a in lines if drug_id(res, a["chembl"]) == s["subject"]["id"]
                    and target_id(res, a["target_chembl_id"]) == s["object"]["id"]]
            if not mine:
                miss(s, "source", "affinity line for (subject, object)", None)
                counts[kind + "|NO_SOURCE"] += 1
                continue
            exp = set()
            for a in mine:
                docs = sorted(((res.lk.document(x) or {}).get("year") or 9999, int(res.lk.document(x)["pubmed_id"]), x)
                              for x in a.get("document_chembl_ids", []) if (res.lk.document(x) or {}).get("pubmed_id"))
                exp.add(str(docs[0][1]) if docs else None)
            if s["relation"] != "BINDS":
                ok = False
                miss(s, "relation", "BINDS", s["relation"])
            if ev.get("pmid") not in exp:
                ok = False
                miss(s, "reference", sorted(x or "" for x in exp), ev.get("pmid"))
        counts[kind + ("|CONFIRMED" if ok else "|MISMATCH")] += 1
    return counts, bad


def result(store_dir=store_v2.STORE_V2):
    res, seeds, release = resolver_as_store_v2()
    stmts = store.read_projection(store_dir)
    counts, bad = check_statements(stmts, res, seeds, load_registry("mappings-v1.json"))
    n = sum(v for k, v in counts.items())
    return {"schema": "mechmap/p2b/chembl-check/v1", "registry": "va-v2.json chembl_check; mappings-v1.json",
            "chembl_release": release, "statements_checked": n, "by_kind_result": dict(sorted(counts.items())),
            "mismatches": sorted(bad, key=lambda b: (b["stmt_id"], b["check"])), "n_mismatches": len(bad),
            "all_confirmed": n > 0 and not bad and not any(k.endswith("NO_SOURCE") for k in counts)}


def text(obj):
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main():
    r = result()
    if sys.argv[1:] == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text(r)
        print("chembl_check --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text(r))
    print("checked", r["statements_checked"], r["by_kind_result"], "mismatches", r["n_mismatches"])


if __name__ == "__main__":
    main()
