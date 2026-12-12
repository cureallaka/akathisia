"""R4(c) cause facts (HANDOFF-2026-10-05c P6; registry/r4c-rule-v1.json; SPEC v1.3 §5.1 R4(c), §17).

    py -B discovery/mechmap/tools/derive_r4c.py            # -> registry/c-facts-v3.jsonl and c-facts-v3.meta.json
    py -B discovery/mechmap/tools/derive_r4c.py --check    # offline: regenerate both, compare bytes (exit 1 if stale)

Rule (r4c-rule-v1.json): a drug whose P0 aggregate verdict (runs/P0/newdrugs/aggregates.json) is ELEVATED and
which is not already a SEED_CAUSE fact of c-facts-v2.jsonl becomes a SEED_CAUSE fact: perturbation
chembl:<id> (kind DRUG, the aggregate's label), effect CAUSE, polarity POS; evidence = its CLEARED incidence
papers whose class is HIGHER (runs/P0/incidence/verdicts.jsonl, group = the drug); time slices by derive_c.py's
rules, imported unchanged: dates from PubMed (derive_c.pub_dates, esummary sortpubdate), and, at a cutoff the
earliest paper does not predate, derive_c.prior_comention over derive_c.names_for({label, names_seen}) where
names_seen are the drug's names in registry/drug-universe-v1.json (the names P0 searched); the per-cutoff roles
mirror derive_c.main (IN_SLICE, EXCLUDED_PRIOR_MENTION, UNDATED, HELD_OUT). The fact id is derive_c's
("CF-" + sha256("chembl:<id>|CAUSE|POS")[:10]); relations [] and edge_ids [] (no G0 edge), endpoints
["phenotype/akathisia"], forms ["NOT_LABELLED"] (incidence papers carry no clinical-form label), anchor_pmids [],
status R4C_RULE_V1, and `r4c` (the rule file, the aggregate verdict, papers cleared and HIGHER).
Output: c-facts-v2.jsonl's bytes unchanged, then the additions sorted by derive_c's key. A drug the rule admits
outside expected_additions, or an expected one it does not admit, is reported (meta and stdout), never forced.
Network: derive_c's own cache (work/cache/<sha>.json) is read first; otherwise E-utilities through profile P2C
(cache root work/cache/http-p2c/, >= 2.5 s apart, counted) as a C-side request (net_p2c `cside`).
"""
import collections
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import derive_c  # noqa: E402
import net  # noqa: E402
import net_p2c  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
REG = os.path.join(MM, "registry")
P0 = os.path.join(MM, "runs", "P0")
V2 = os.path.join(REG, "c-facts-v2.jsonl")
OUT = os.path.join(REG, "c-facts-v3.jsonl")
META = os.path.join(REG, "c-facts-v3.meta.json")
RULE = os.path.join(REG, "r4c-rule-v1.json")
AGG = os.path.join(P0, "newdrugs", "aggregates.json")
RETR = os.path.join(P0, "newdrugs", "retrieval.json")
VERD = os.path.join(P0, "incidence", "verdicts.jsonl")
UNIV = os.path.join(REG, "drug-universe-v1.json")
CUTOFFS = os.path.join(REG, "cutoffs-v1.json")


def cached_get(url, offline):
    """derive_c.cached_get's contract under §1.3: derive_c's cache first, else profile P2C (C-side)."""
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    old = os.path.join(derive_c.CACHE, key + ".json")
    if os.path.exists(old):
        with open(old, encoding="utf-8") as f:
            return json.load(f)
    net.set_offline(offline)
    rec = net.get(url, cside=True)
    if rec["status"] != 200:
        raise net.ToolFailure(f"HTTP {rec['status']}: {url[:120]}")
    return json.loads(rec["body"])


def fsha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def admitted(agg, v2_facts):
    """CHEMBL ids the rule admits, sorted."""
    seed_cause = {f["perturbation"]["id"] for f in v2_facts if f["role_full_run"] == "SEED_CAUSE"}
    return sorted(c for c, d in agg["drugs"].items() if d.get("verdict") == "ELEVATED" and "chembl:" + c not in seed_cause)


def fact(chembl, agg, verdicts, univ, cutoffs, offline):
    d = agg["drugs"][chembl]
    papers = [v for v in verdicts if v.get("group") == chembl and v.get("final_state") == "CLEARED"]
    higher = sorted({str(v["pmid"]) for v in papers if v.get("class") == "HIGHER"}, key=int)
    dates = derive_c.pub_dates(higher, offline) if higher else {}
    r4 = {p: dates.get(p) for p in higher}
    dated = sorted(x for x in r4.values() if x)
    first = dated[0] if dated else None
    node = {"label": d["label"], "names_seen": list((univ.get(chembl) or {}).get("names") or [])}
    names = derive_c.names_for(node)
    per_cut = {}
    for c in cutoffs:  # derive_c.main's per-cutoff rule, unchanged
        if first and first < c:
            per_cut[c] = {"role": "IN_SLICE"}
        else:
            n = derive_c.prior_comention(names, c, offline) if names else None
            if n:
                per_cut[c] = {"role": "EXCLUDED_PRIOR_MENTION", "prior_records": n}
            elif first is None:
                per_cut[c] = {"role": "UNDATED"}
            else:
                per_cut[c] = {"role": "HELD_OUT", "prior_records": n}
    pid = "chembl:" + chembl
    key = (pid, "CAUSE", "POS")
    return key, {
        "fact_id": "CF-" + hashlib.sha256(("|".join(key)).encode("utf-8")).hexdigest()[:10],
        "anchor_pmids": [],
        "perturbation": {"id": pid, "kind": derive_c.perturbation_kind(pid, {}), "label": d["label"]},
        "effect": "CAUSE",
        "polarity": "POS",
        "relations": [],
        "endpoints": ["phenotype/akathisia"],
        "forms": ["NOT_LABELLED"],
        "edge_ids": [],
        "r4_pmid_dates": r4,
        "r4_first_published": first,
        "comention_names": names,
        "role_full_run": "SEED_CAUSE",
        "time_slices": per_cut,
        "status": "R4C_RULE_V1",
        "r4c": {"rule": "registry/r4c-rule-v1.json", "aggregate_verdict": d.get("verdict"),
                "papers_cleared": len(papers), "papers_higher": len(higher)},
    }


def build(offline):
    derive_c.cached_get = cached_get  # derive_c's rules call it by name; its bytes are unchanged
    rule = json.load(open(RULE, encoding="utf-8"))
    agg = json.load(open(AGG, encoding="utf-8"))
    verdicts = read_jsonl(VERD)
    univ = {d["chembl"]: d for d in json.load(open(UNIV, encoding="utf-8"))["drugs"]}
    cfg = json.load(open(CUTOFFS, encoding="utf-8"))
    cutoffs = sorted([cfg["primary"]] + cfg["sensitivity"])
    with open(V2, encoding="utf-8") as f:
        v2_text = f.read().replace("\r\n", "\n")
    v2_facts = [json.loads(l) for l in v2_text.split("\n") if l.strip()]
    adds = sorted((fact(c, agg, verdicts, univ, cutoffs, offline) for c in admitted(agg, v2_facts)), key=lambda kf: kf[0])
    text = v2_text + "".join(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n" for _, rec in adds)
    expected = sorted(x.split()[0] for x in rule["expected_additions"])
    got = sorted(rec["perturbation"]["id"].split(":", 1)[1] for _, rec in adds)
    rel = lambda p: os.path.relpath(p, ROOT).replace(os.sep, "/")  # noqa: E731
    meta = {
        "schema": "mechmap/c-facts-meta/v2",
        "rule": rel(RULE),
        "output": "registry/c-facts-v3.jsonl",
        "output_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "facts": len(v2_facts) + len(adds),
        "facts_v2_unchanged": len(v2_facts),
        "inputs": {rel(p): fsha(p) for p in (V2, RULE, AGG, RETR, VERD, UNIV, CUTOFFS)},
        "derive_c_sha256": fsha(os.path.join(HERE, "derive_c.py")),
        "additions": [{"fact_id": rec["fact_id"], "perturbation": rec["perturbation"]["id"], "label": rec["perturbation"]["label"],
                       "evidence_pmids": sorted(rec["r4_pmid_dates"], key=int), "r4_first_published": rec["r4_first_published"],
                       "time_slice_roles": {c: v["role"] for c, v in rec["time_slices"].items()}} for _, rec in adds],
        "expected_additions": {"expected": expected, "added": got,
                               "unexpected": sorted(set(got) - set(expected)), "missing": sorted(set(expected) - set(got))},
    }
    return text, json.dumps(meta, indent=2, sort_keys=True, ensure_ascii=False) + "\n", meta


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit(__doc__)
    net_p2c.install()
    text, meta_text, meta = build(offline=check)
    if check:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t
                 for p, t in ((OUT, text), (META, meta_text)))
        print("derive_r4c --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in ((OUT, text), (META, meta_text)):
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print("facts", meta["facts"], "v2 unchanged", meta["facts_v2_unchanged"], "additions", len(meta["additions"]))
    for a in meta["additions"]:
        print(" ", a["fact_id"], a["perturbation"], a["label"], "evidence", len(a["evidence_pmids"]), "first",
              a["r4_first_published"], "roles", a["time_slice_roles"])
    print("expected", meta["expected_additions"])
    print("requests", net_p2c.counts())


if __name__ == "__main__":
    main()
