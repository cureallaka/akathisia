"""RSI-5 T3: store/r1cov, metrics and the precision list (HANDOFF-2026-10-13e T3; P3, P5, P6; D-026 rulings a-c).

    py -B discovery/mechmap/tools/rsi5_store.py           # write store/r1cov, runs/RSI-5/metrics.json, new-pairs.json
    py -B discovery/mechmap/tools/rsi5_store.py --check   # rebuild in memory, compare the six files
    py -B discovery/mechmap/tools/rsi5_store.py --select  # print the pairs P6 marks for checking (no file written)

Offline: rsi5_guard is installed with no URL and rsi5_r1cov.build() runs from the RSI-5 caches (0 requests).
store/r1cov is that build's statements, written as tools/store.py writes a store: statements-b.jsonl (projection, in
stmt_id order), entities.jsonl (every entity a statement or a quarantined line uses: drugs as store/rsi4 holds them,
targets as resolve built them), quarantine-counts.json and manifest.json. Inert (P3): no engine loads it; every
statement carries rsi5.label R1COV_CANDIDATE and extraction.run_id RSI5. stmt_ids are the current ones (ruling a).
Tier None statements enter as they are (ruling b): M2 and M6 are reported twice, with every r1cov statement
(after_all) and with the tiered ones only (after_tiered). Complex ids are resolve's (ruling c).
Metrics (P5): M1 from the build; M2 by tools/rsi1_store.py m2() unchanged, its R1 triple set widened by r1cov's;
M3 against the pinned sha256 of store/rsi4 and store/v3 at 4b70dc7; M4 from runs/RSI-5/requests.jsonl; M6 by
tools/rsi4_pairs.py connectivity() on the union of store/rsi4, store/v3's R1 statements and store/r1cov, with the
share of RSI-1, RSI-3 and RSI-4 candidate drugs (DRUG ends of their candidate statements in store/rsi4) with >= 1 R1
edge. new-pairs.json (P6) is pairs-t2.json's pairs with their flags and the hand-written verdicts of
runs/RSI-5/new-pairs-verdicts.json. Exit 1 when a marked pair has no verdict or a reason runs over 12 words.
"""
import collections
import gzip
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard as G  # noqa: E402
import rsi5_fetch as F  # noqa: E402
import rsi5_r1cov as R  # noqa: E402
import store as S  # noqa: E402
import rsi1_store as r4s  # noqa: E402  (m2, end_entity, read_jsonl)
import rsi4_pairs as rp  # noqa: E402  (connectivity, ends)

MM = F.MM
STORE = os.path.join(MM, "store", "r1cov")
STORE_RSI4 = os.path.join(MM, "store", "rsi4")
V3_STATEMENTS = os.path.join(MM, "store", "v3", "statements-b.jsonl.gz")
METRICS = os.path.join(F.RUNS, "metrics.json")
NEW_PAIRS = os.path.join(F.RUNS, "new-pairs.json")
VERDICTS = os.path.join(F.RUNS, "new-pairs-verdicts.json")
PAIRS_T2 = os.path.join(F.RUNS, "pairs-t2.json")
BRIEF = "discovery/mechmap/HANDOFF-2026-10-13e.md"
TOOLS = ("rsi5_store.py", "rsi5_r1cov.py", "rsi5_fetch.py", "rsi5_guard.py", "store.py", "resolve.py", "r1_chembl.py")
SEED, SAMPLE, F1_SHARE, MAX_WORDS = 20261013, 30, 0.10, 12
CANDIDATES = (("RSI1_CANDIDATE", "rsi1"), ("RSI3_CANDIDATE", "rsi3"), ("RSI4_CANDIDATE", "rsi4"))
BASELINE = {"commit": "4b70dc7", "sha256_lf_32": {  # store.sha_lf, first 32, measured clean against HEAD in S3b
    "store/rsi4/entities.jsonl": "d1485a5f8cd87c6a46131511e9dd3e27",
    "store/rsi4/manifest.json": "fdd1120f23f60f9c2ce1b7f4c1e80be4",
    "store/rsi4/quarantine-counts.json": "ebf8c04280c25318f942805c2263a148",
    "store/rsi4/statements-b.jsonl": "cbbea852d5268f69aaa4e48de8e8678a",
    "store/v3/admission.jsonl": "492de2455eaa7c4505deeee9b7179caa",
    "store/v3/entities.jsonl": "aacfed3b12351bbc21b5338e59dce1dc",
    "store/v3/manifest.json": "cf04c526d661b6aa8a0c770112b1d426",
    "store/v3/quarantine-counts.json": "b152c4ef673c9d071d7828846a3fff08",
    "store/v3/statements-b.jsonl.gz": "f373784018cdfd711b18471655386426"}}


def cnt(xs):
    return dict(sorted(collections.Counter(xs).items()))


def jl(rows):
    return "".join(S.dumps(r) + "\n" for r in rows)


def rel(p):
    return os.path.relpath(p, MM).replace(os.sep, "/")


def build():
    data = F.load()
    if data is None:
        raise SystemExit("rsi5_fetch.load(): the fetch is not VALID")
    with open(R.PAIRS_T1, encoding="utf-8") as f:
        t1 = json.load(f)
    keep = {}
    stmts, quar, rows, counts, errors = R.build(data, R.R5Lookups(data, True), pairs_t1=t1["pairs"], keep=keep)
    return sorted(stmts, key=lambda r: r["stmt_id"]), quar, rows, counts, errors, keep["res"]


# ---------------------------------------------------------------- store/r1cov
def store_texts(stmts, quar, counts, res):
    rsi4_drugs = {e["id"]: e for e in r4s.read_jsonl(F.STORE_ENTITIES) if e.get("kind") == "DRUG"}
    used = {r[w]["id"] for r in stmts + [q["record"] for q in quar] for w in ("subject", "object") if (r.get(w) or {}).get("id")}
    ents, missing = [], []
    for e in sorted(used):
        x = rsi4_drugs.get(e) or res.entities.get(e)
        (ents.append(x) if x else missing.append(e))
    proj = jl(S.projection(r) for r in stmts)
    if len(proj.encode("utf-8")) > S.PROJECTION_PLAIN_MAX:
        raise SystemExit("store/r1cov projection over store.PROJECTION_PLAIN_MAX")
    qc = {"schema": "mechmap/rsi5-quarantine-counts/v1", "unit": "candidate lines (store.py: every quarantine kept "
          "and counted; each line, with its reasons, is in runs/RSI-5/pairs-t2.json)",
          "by_reason": cnt(q["reason"] for q in quar), "by_source_reason": cnt(f"{q['source']}|{q['reason']}" for q in quar),
          "quarantined_lines": len(quar), "c_side_lines": counts["c_side_lines"]["n"],
          "targetless_mechanism_lines": {k: v for k, v in counts.items() if "targetless" in k.lower()},
          "closed_list": S.REASONS + ["VALIDATION_<Mnn>"] + S.EXTRA_REASONS}
    tools = {t: S.sha_lf(os.path.join(HERE, t))[:16] for t in TOOLS}
    man = {"schema": "mechmap/rsi5-store/v1", "brief": BRIEF + " T3 (P3; D-026 rulings a-c)",
           "label": R.LABEL, "run_id": R.RUN_ID, "release": R.RELEASE,
           "inert": "never loaded by any engine, run or registration (P3); every statement carries rsi5.label "
                    "R1COV_CANDIDATE and extraction.run_id RSI5",
           "build": "tools/rsi5_r1cov.py build() offline from the RSI-5 caches (0 requests), written by "
                    "tools/rsi5_store.py as tools/store.py writes a store",
           "statements_total": len(stmts), "statements_by_tier": cnt(str(r["labels"]["tier"]) for r in stmts),
           "statements_tier_none": sum(1 for r in stmts if r["labels"]["tier"] is None),
           "entities": len(ents), "entities_missing": missing, "quarantined_lines": len(quar),
           "projection_file": "statements-b.jsonl",
           "inputs_sha256_lf": {k: S.sha_lf(os.path.join(MM, k)) for k in R.INPUTS + ("runs/RSI-5/pairs-t2.json",)},
           "tool_versions_sha256_16": tools}
    return {os.path.join(STORE, "statements-b.jsonl"): proj, os.path.join(STORE, "entities.jsonl"): jl(ents),
            os.path.join(STORE, "quarantine-counts.json"): F.text(qc), os.path.join(STORE, "manifest.json"): F.text(man)}


# ---------------------------------------------------------------- metrics
def v3_r1():
    with gzip.open(V3_STATEMENTS, "rt", encoding="utf-8") as f:
        return [r for r in map(json.loads, f) if (r.get("extraction") or {}).get("route") == "R1"]


def triples(rows):
    return {(r4s.end_entity(r["subject"]["id"]), r4s.end_entity(r["object"]["id"]), r["sign"]) for r in rows}


def metrics(stmts, quar, rows, counts):
    tiered = [r for r in stmts if r["labels"]["tier"] is not None]
    line = {x["stmt_id"]: x for p in rows for x in p["lines"] if x["status"] == R.STATEMENT}
    src = lambda r: (line.get(r["stmt_id"]) or {}).get("source", "NO_PAIR_LINE")  # noqa: E731
    s4 = r4s.read_jsonl(os.path.join(STORE_RSI4, "statements-b.jsonl"))
    v3 = v3_r1()
    cand = {lab: [r for r in s4 if k in r] for lab, k in CANDIDATES}
    v3_ids = {r["stmt_id"] for r in v3}
    v3_ends = {e for r in v3 for e in rp.ends(r)}
    drugs = {r["subject"]["id"] for r in stmts}
    m1 = {"unit": "store/r1cov statements (R1COV_CANDIDATE) and candidate lines",
          "statements": len(stmts), "by_source": cnt(src(r) for r in stmts),
          "by_source_relation": cnt(f"{src(r)}|{r['relation']}" for r in stmts),
          "by_source_verification": cnt(f"{src(r)}|{r['evidence'].get('verification')}" for r in stmts),
          "by_source_tier": cnt(f"{src(r)}|{r['labels']['tier']}" for r in stmts),
          "statements_without_a_pair_line": sum(1 for r in stmts if r["stmt_id"] not in line),
          "stmt_ids_also_in_store_v3_r1": len({r["stmt_id"] for r in stmts} & v3_ids),
          "drugs_gaining_a_statement": len(drugs),
          "of_which_already_an_end_of_a_store_v3_r1_statement": len({r4s.end_entity(d) for d in drugs} & v3_ends),
          "quarantined_lines_by_reason": cnt(q["reason"] for q in quar),
          "quarantined_lines_by_source_reason": cnt(f"{q['source']}|{q['reason']}" for q in quar),
          "c_side_lines": counts["c_side_lines"]["n"], "pairs_t2_counts": "runs/RSI-5/pairs-t2.json counts"}
    share, r1 = r4s.m2()
    base = set(r1)

    def m2_at(extra):
        r1.clear()
        r1.update(base | extra)
        return {lab: share(rr) for lab, rr in cand.items()}
    m2 = {"method": "tools/rsi1_store.py m2(), unchanged (EXACT, FAMILY_LEVEL by store v3's family table, NONE); its "
                    "R1 triple set is store v3's R1, then widened by store/r1cov's (subject, object, sign)",
          "candidates": "store/rsi4 statements carrying rsi1, rsi3 or rsi4 (RSI1/RSI3/RSI4_CANDIDATE)",
          "r1_triples_before": len(base), "r1cov_triples_all": len(triples(stmts)),
          "r1cov_triples_new_all": len(triples(stmts) - base), "r1cov_triples_tiered": len(triples(tiered)),
          "r1cov_triples_new_tiered": len(triples(tiered) - base),
          "before": m2_at(set()), "after_all": m2_at(triples(stmts)), "after_tiered": m2_at(triples(tiered))}
    r1.clear()
    r1.update(base)
    cur = {p: S.sha_lf(os.path.join(MM, p))[:32] for p in BASELINE["sha256_lf_32"]}
    changed = sorted(p for p, h in BASELINE["sha256_lf_32"].items() if cur[p] != h)
    m3 = {"against": "store/rsi4 and store/v3 as committed at %s (store.sha_lf, pinned)" % BASELINE["commit"],
          "files": len(cur), "changed": changed, "regressions": len(changed),
          "r1cov_rows_written_elsewhere": 0, "also": "py -B discovery/mechmap/tools/rsi4_store.py --check (logged)"}
    reqs = r4s.read_jsonl(F.REQUESTS)
    rq = [x for x in reqs if x.get("kind") == "request"]
    by = lambda k: {v: {"requests": sum(1 for x in rq if x.get(k) == v), "bytes": sum(x.get("bytes") or 0 for x in rq if x.get(k) == v),  # noqa: E731
                        "status": cnt(str(x.get("status")) for x in rq if x.get(k) == v)} for v in sorted({x.get(k) for x in rq})}
    m4 = {"model_calls": 0, "spend_usd": 0, "points": None,
          "points_source": "the loop ledger; per-session estimates in the brief's §10 LOG",
          "ledger": "runs/RSI-5/requests.jsonl", "ledger_lines_by_kind": cnt(x.get("kind") for x in reqs),
          "requests_total": len(rq), "bytes_total": sum(x.get("bytes") or 0 for x in rq),
          "by_host": by("host"), "by_name": by("name"), "caps": {"by_host": F.CAPS, "by_name": F.NAME_CAPS},
          "this_build": {"requests": 0, "note": "offline: rsi5_guard installed with no URL, R5Lookups offline"}}
    earlier = s4 + v3
    ids = {r["stmt_id"] for r in earlier}
    kinds = {e["id"]: e.get("kind") for e in r4s.read_jsonl(os.path.join(STORE_RSI4, "entities.jsonl"))}
    s4_ents = set(kinds)

    def drug_share(r1_rows):
        have = {e for r in r1_rows for e in rp.ends(r)}
        out = {}
        for lab, rr in cand.items():
            ds = {e for r in rr for e in rp.ends(r) if kinds.get(e) == "DRUG"}
            k = len(ds & have)
            out[lab] = {"drugs": len(ds), "with_r1_edge": k, "share": round(k / len(ds), 4) if ds else None}
        return out

    def graph(add):
        new = [r for r in add if r["stmt_id"] not in ids]
        c = rp.connectivity(earlier + new, earlier, "store/rsi4 + store/v3 R1 statements")
        c["a_new_statements_both_ends_store_rsi4_entities"] = sum(1 for r in new if all(e in s4_ents for e in rp.ends(r)))
        return c
    m6 = {"rule": "P5 M6 on the union graph (store/rsi4 + store/v3's R1 statements + store/r1cov) by tools/rsi4_pairs.py "
                  "connectivity(), unchanged; brief (a) = a_*, (b) = c_* (components merged, largest component growth), "
                  "(c) = candidate_drugs_with_r1_edge (DRUG ends, store/rsi4 entity kind, of each label's candidate "
                  "statements; an R1 edge = an R1 statement with the drug as an end); reported, not a gate",
          "union_before": {"store_rsi4": len(s4), "store_v3_r1": len(v3), "shared_stmt_ids": len({r["stmt_id"] for r in s4} & v3_ids)},
          "after_all": graph(stmts), "after_tiered": graph(tiered),
          "candidate_drugs_with_r1_edge": {"before": drug_share(v3), "after_all": drug_share(v3 + stmts),
                                           "after_tiered": drug_share(v3 + tiered)}}
    return {"schema": "mechmap/rsi5-metrics/v1", "brief": BRIEF + " T3 (P5; D-026 ruling b)",
            "tool": "tools/rsi5_store.py", "check": "py -B discovery/mechmap/tools/rsi5_store.py --check",
            "M1": m1, "M2": m2, "M3": m3, "M4": m4, "M6": m6}


# ---------------------------------------------------------------- precision list (P6)
def marks(pairs):
    n = sum(p["rows"] for p in pairs)
    by_t = collections.Counter()
    for p in pairs:
        by_t[p["target"]["chembl_id"]] += p["rows"]
    f1 = {t for t, k in by_t.items() if n and k / n >= F1_SHARE}
    key = lambda p: f"{p['drug']['chembl_id']} -> {p['target']['chembl_id']}"  # noqa: E731
    m = {key(p): set() for p in pairs}
    for p in pairs:
        if p["target"].get("target_type") != "SINGLE PROTEIN":
            m[key(p)].add("NOT_SINGLE_PROTEIN")
        if p["target"]["chembl_id"] in f1:
            m[key(p)].add("F1")
    pool = [key(p) for p in pairs if not m[key(p)] and p["rows"] >= 1 and p["resolved"]]
    for k in random.Random(SEED).sample(pool, SAMPLE):
        m[k].add("RANDOM")
    return m, key, f1, by_t, n, len(pool)


def new_pairs(rows_built):
    with open(PAIRS_T2, encoding="utf-8") as f:
        pairs = json.load(f)["pairs"]
    m, key, f1, by_t, n, pool = marks(pairs)
    verdicts = r4s.read_json(VERDICTS)["verdicts"] if os.path.exists(VERDICTS) else {}
    out, errors = [], []
    for p in pairs:
        k = key(p)
        v = verdicts.get(k) or {"verdict": "UNJUDGED", "reason": None}
        if m[k] and v["verdict"] == "UNJUDGED":
            errors.append(k + ": marked, no verdict")
        if v["reason"] and len(v["reason"].split()) > MAX_WORDS:
            errors.append(k + ": reason over %d words" % MAX_WORDS)
        rz = p["resolved"] or {}
        out.append({"pair": k, "drug": p["drug"], "target": {x: p["target"].get(x) for x in ("chembl_id", "pref_name", "target_type")},
                    "entity_id": rz.get("entity_id"), "entity_label": rz.get("entity_label"), "entity_kind": rz.get("entity_kind"),
                    "complex_portal": rz.get("complex_portal"), "quarantine": p["quarantine"], "relations": p["relations"],
                    "rows": p["rows"], "stmt_ids": sorted(x["stmt_id"] for x in p["lines"] if x["status"] == R.STATEMENT),
                    "target_statements": by_t[p["target"]["chembl_id"]], "marks": sorted(m[k]), "checked": bool(m[k]),
                    "verdict": v["verdict"], "reason": v["reason"]})
    chk = [x for x in out if x["checked"]]
    doc = {"schema": "mechmap/rsi5-new-pairs/v1", "brief": BRIEF + " T3 (P6; D-026 ruling a: current stmt_ids)",
           "tool": "tools/rsi5_store.py", "check": "py -B discovery/mechmap/tools/rsi5_store.py --check",
           "unit": "pairs-t2.json's drug -> target pairs (ChEMBL ids) in its order, with the resolved store entity",
           "pairs_t2_matches_this_build": rows_built == pairs,
           "rule": {"F1": "a target behind >= %.0f%% of the %d new statements" % (F1_SHARE * 100, n),
                    "marked": "every pair whose target_type is not SINGLE PROTEIN, every F1 pair, and %d pairs by "
                              "random.Random(%d).sample over the unmarked pairs with rows >= 1 and a resolved "
                              "entity, in pairs-t2.json order (pool %d)" % (SAMPLE, SEED, pool),
                    "verdicts": "runs/RSI-5/new-pairs-verdicts.json, hand-written in S3b: the ChEMBL target's "
                                "preferred name and type against the entity id and label; OK, WRONG or UNSURE, "
                                "a reason of at most %d words" % MAX_WORDS},
           "summary": {"pairs": len(out), "with_rows": sum(1 for x in out if x["rows"]), "statements": n,
                       "f1_targets": sorted(f1), "marked_by": cnt(t for x in out for t in x["marks"]), "checked": len(chk),
                       "checked_by_verdict": cnt(x["verdict"] for x in chk),
                       "checked_statements_by_verdict": cnt(x["verdict"] for x in chk for _ in x["stmt_ids"]),
                       "wrong": [x["pair"] for x in out if x["verdict"] == "WRONG"],
                       "verdicts_without_a_pair": sorted(set(verdicts) - {x["pair"] for x in out}),
                       "errors": errors},
           "pairs": out}
    return doc, errors


def documents():
    stmts, quar, rows, counts, errors, res = build()
    if errors:
        raise SystemExit("rsi5_r1cov.build(): %d resolved pairs have an empty entity label" % len(errors))
    texts = store_texts(stmts, quar, counts, res)
    texts[METRICS] = F.text(metrics(stmts, quar, rows, counts))
    doc, perr = new_pairs(rows)
    texts[NEW_PAIRS] = F.text(doc)
    return texts, doc, perr


def select():
    with open(PAIRS_T2, encoding="utf-8") as f:
        pairs = json.load(f)["pairs"]
    m, key, f1, by_t, n, pool = marks(pairs)
    print("statements %d, F1 targets %s, pool %d" % (n, sorted(f1), pool))
    for p in pairs:
        if m[key(p)]:
            rz = p["resolved"] or {}
            print("|".join([key(p), ",".join(sorted(m[key(p)])), p["drug"]["pref_name"], p["target"].get("target_type") or "",
                            p["target"].get("pref_name") or "", rz.get("entity_id") or "Q:" + str((p["quarantine"] or {}).get("reason")),
                            str(rz.get("entity_label")), ",".join(p["relations"]), str(p["rows"])]))


def main():
    a = sys.argv[1:]
    if a not in ([], ["--check"], ["--select"]):
        sys.exit(__doc__)
    G.install(urls=())
    if a == ["--select"]:
        return select()
    texts, doc, perr = documents()
    if a == ["--check"]:
        diff = [rel(p) for p, t in texts.items() if not (os.path.exists(p) and open(p, encoding="utf-8").read() == t)]
        print("identical" if not diff else "DIFFERS: " + ", ".join(diff))
        sys.exit(0 if not diff and not perr else 1)
    os.makedirs(STORE, exist_ok=True)
    for p, t in texts.items():
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(json.dumps(doc["summary"], sort_keys=True))
    for e in perr:
        print(e, file=sys.stderr)
    sys.exit(1 if perr else 0)


if __name__ == "__main__":
    main()
