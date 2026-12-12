"""The RSI-6 candidate stores, metrics and precision list (HANDOFF-2026-10-14 §6 P2-P6, §7 T2; D-034 rulings).
No model call, no network: importing tools/rsi6_rules.py installs tools/rsi4_guard.py with no URL, then
tools/rsi4_store.py installs rsi3_guard with no host. rsi5_guard's closed list (P4 included) is added by
rsi6_rules.rsi5_scope around main and every RSI-6 step; rsi6_rules.chain_scope lifts it for the unchanged R3 chain
alone (D-035 ruling 1, interim pending the maintainer, sheet item A3).

    py -B discovery/mechmap/tools/rsi6_store.py build      # store/rsi6, store/r1cg, runs/RSI-6/{metrics,new-pairs}.json
    py -B discovery/mechmap/tools/rsi6_store.py --check    # […]

store/rsi6 (fixes a-d): tools/rsi4_store.py's chain, unchanged (rsi4_resolve.build_rsi3, then rsi4_store.compose into
a scratch shape), with r3e_store.Builder5 and r3f_store.Builder6 wrapped by rsi6_rules.wrap and p3d_places.PlaceRules
by rsi6_rules.RulesExt. store/rsi4's rows are carried as built (M3 compares them); a row store/rsi4 lacks carries
rsi6.label RSI6_CANDIDATE, its pair-list row (run:pmid:index, from the RSI-4 build's quarantine of the same statement)
and the fixes that admitted it. R-SUBTYPE-PAREN (ruling 1) and R-SUBTYPE-DROP (D-036) quarantine inside the
wrapped builder; new-pairs.json's vs_1554e03 lists the rows R-SUBTYPE-DROP took out of 1554e03's build.
store/r1cg (fix e): the PROTEIN COMPLEX GROUP lines of runs/RSI-5/pairs-t2.json, mapped by rsi6_rules.family_for to
the one fam:FPLX entity with an identical member set and built by rsi5_r1cov.record_of (store.py's R1 branch). A line
without a relation is never admitted (ruling 2, UNMAPPED_RELATION); an end that does not resolve blocks the line
(ruling 3). quant (D-035 ruling 2): RSI-5's own affinity line for the same (drug, target chembl id), median pChEMBL
by r1_chembl.quant_for with no member fallback, from rsi5_fetch.load() (Ki/Kd, Homo sapiens, RSI-5's filter); a line
whose relation needs a quant and has no such line stays quarantined NO_QUANT (P1). Both stores are INERT (P3).
Verdicts are hand-written in runs/RSI-6/new-pairs-verdicts.json; new-pairs.json joins them with D-034's.
No wall-clock in any output.
"""
import collections
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi6_rules as R  # noqa: E402  (rsi4_guard, no URL; rsi5_guard's list by scope)
import rsi4_store as r4st  # noqa: E402  (rsi3_guard no host, rsi4_guard no URL)
import rsi4_pairs as rp  # noqa: E402
import r3e_store  # noqa: E402
import r3f_store  # noqa: E402
import p3d_places  # noqa: E402
import rsi5_r1cov as r5r  # noqa: E402  (installs no guard on import)
import resolve  # noqa: E402
import rsi5_fetch  # noqa: E402  (installs no guard; load() reads its cache only)

r4s = r4st.r4s
MM = R.MM
STORE_RSI6 = os.path.join(MM, "store", "rsi6")
STORE_R1CG = os.path.join(MM, "store", "r1cg")
RUNS = os.path.join(MM, "runs", "RSI-6")
PAIRS_T1 = R.OUT
VERDICTS = os.path.join(RUNS, "new-pairs-verdicts.json")
RSI4_BUILD = r4st.BUILD
BRIEF = "discovery/mechmap/HANDOFF-2026-10-14.md"
VERSION = "rsi6-store/v1.1"  # v1.1 (S3d): R-SUBTYPE-DROP held rows, D-036 judgements, vs_1554e03
TOOLS = ("rsi6_store.py", "rsi6_rules.py", "rsi5_r1cov.py", "rsi5_fetch.py", "r1_chembl.py", "store.py") + tuple(
    r4st.TOOLS)
STORE_FILES = ("statements-b.jsonl", "entities.jsonl", "quarantine-counts.json", "manifest.json")
RUN_FILES = ("metrics.json", "new-pairs.json")
MAX_WORDS = 12
TAXON = {"Homo sapiens": 9606, "Rattus norvegicus": 10116, "Mus musculus": 10090}  # organism name -> NCBI taxon, exact
D034_WRONG = {"P3A:21248720:10"}
D034_UNSURE = {"P3C:16758237:7", "P3A:27068462:1", "P3C:40991929:4", "chembl:CHEMBL730|CHEMBL2111348"}
# D-036: the orchestrator's check of the admissions D-034 did not judge (the rest stay unjudged by it)
D036_OK = {"P3A:41120321:0", "P3C:18055458:0", "P3C:18055458:1", "P3C:25818655:0", "P5N:16353915:0"}
D036_WRONG = {"P3E:25843402:0", "P3E:25843402:2", "P3E:38978598:3", "P3E:38978598:4"}
D036_LISTED = {"P5N:16353915:0": "a"}  # judged OK, added to the precision list (S3c point i), with its fix
BASE_COMMIT = "1554e03"
HELD = ("SUBTYPE_PAREN", "SUBTYPE_DROPPED")
SEEN = []
cnt = r4st.cnt


def canon(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def keyed(cls):
    """rsi6_rules.wrap(cls), with each statement a fix touched noted (pmid, statement, stmt_id or SUBTYPE_PAREN)."""
    W = R.wrap(cls)

    @R.scoped
    def records(self, s, pmid, pub, mesh, pclass):
        outs = W.records(self, s, pmid, pub, mesh, pclass)
        for sfx, r, _names in outs:
            if isinstance(r, dict) and r.get("rsi6"):
                SEEN.append({"pmid": str(pmid), "statement": s, "suffix": sfx or None, "stmt_id": r["stmt_id"],
                             "fixes": r["rsi6"]["fixes"]})
            elif isinstance(r, R.rs.Q) and r.reason in HELD:
                SEEN.append({"pmid": str(pmid), "statement": s, "suffix": sfx or None, "stmt_id": None,
                             "fixes": list(getattr(self, "_rsi6_fixes", [])), "reason": r.reason,
                             "dropped": getattr(r, "rsi6_dropped", None)})
        return outs
    return type("K" + W.__name__, (W,), {"records": records})


def quarantine_rows(root):
    return [q for p in r4st.PARTS for q in r4s.read_jsonl(os.path.join(root, p, "work", "quarantine.jsonl"))]


def qkey(q):
    return f"{q['run']}:{q['pmid']}:{q['index']}"


# ---------------------------------------------------------------- store/rsi6
def build_chain(base):
    del SEEN[:]
    out, mid_store, mid_runs, names_root, cap_dir = r4st.paths(base)
    for d in (mid_store, mid_runs):
        os.makedirs(d, exist_ok=True)
    pr_base = p3d_places.PlaceRules
    with r4s.patched(r3e_store, Builder5=keyed(r3e_store.Builder5)), \
            r4s.patched(r3f_store, Builder6=keyed(r3f_store.Builder6)), \
            r4s.patched(p3d_places, PlaceRules=lambda res2: R.RulesExt(pr_base(res2))), R.chain_scope():
        r4st.rv6.build_rsi3(r4st.rv6.Bridge.load(), out, mid_store, mid_runs, names_root, cap_dir)
    shape4 = os.path.join(base, "build-rsi4-shape")
    os.makedirs(shape4, exist_ok=True)
    with R.chain_scope():
        r4st.compose(out, mid_store, shape4)
    return out, shape4


def compose_rsi6(out, shape4, store_out):
    old = r4s.read_jsonl(os.path.join(r4st.STORE_RSI4, "statements-b.jsonl"))
    old_ids = {r["stmt_id"] for r in old}
    ix = collections.defaultdict(set)
    for q in quarantine_rows(RSI4_BUILD):
        ix[(str(q["pmid"]), canon(q["statement"]))].add(qkey(q))
    for x in SEEN:
        ks = sorted(ix.get((x["pmid"], canon(x["statement"])), ()))
        x["row"] = ks[0] if len(ks) == 1 else None
        x["row_candidates"] = ks
    seen = {x["stmt_id"]: x for x in SEEN if x["stmt_id"]}
    rows, new = [], []
    for r in r4s.read_jsonl(os.path.join(shape4, "statements-b.jsonl")):
        if r["stmt_id"] not in old_ids:
            x = seen.get(r["stmt_id"]) or {}
            r = {k: v for k, v in r.items() if k not in ("rsi4", "rsi3", "rsi1", "rsi6")}
            r["rsi6"] = {"label": R.LABEL_R3, "version": R.VERSION, "row": x.get("row"),
                         "fixes": [{k: v for k, v in f.items() if k != "rule"} for f in x.get("fixes", [])]}
            new.append(r)
        rows.append(r)
    r4s.write_jsonl(os.path.join(store_out, "statements-b.jsonl"), rows)
    shutil.copyfile(os.path.join(shape4, "entities.jsonl"), os.path.join(store_out, "entities.jsonl"))
    qc = r4s.read_json(os.path.join(shape4, "quarantine-counts.json"))
    r4s.write_json(os.path.join(store_out, "quarantine-counts.json"), dict(qc, schema="mechmap/rsi6-quarantine-counts/v1"))
    return rows, old, new


# ---------------------------------------------------------------- store/r1cg
def build_r1cg(store_out):
    _lab, ents = R.entities()
    fams = R.fplx_member_sets(ents)
    with open(R.PAIRS_T2, encoding="utf-8") as f:
        doc = json.load(f)
    with open(os.path.join(MM, "store", "r1cov", "statements-b.jsonl"), encoding="utf-8") as f:
        ext = dict(json.loads(f.readline())["extraction"], run_id="RSI6")
    sp = resolve.SPECIES_BY_TAXON
    aff = {(a["chembl"], a["target_chembl_id"]): a for a in rsi5_fetch.load()["affinity"]}
    needs_quant = {k for k, v in r5r.S.VOCAB["relations"].items() if v.get("quant")}
    rows, quar, dup, used = {}, [], 0, set()
    for p in doc["pairs"]:
        t, d = p.get("target") or {}, p["drug"]
        if (p.get("quarantine") or {}).get("reason") != "NON_PROTEIN_TARGET" or t.get("target_type") != (
                "PROTEIN COMPLEX GROUP"):
            continue
        did, key = "chembl:" + d["chembl_id"], f"chembl:{d['chembl_id']}|{t['chembl_id']}"
        drug_ok = any(ents[s].get(did, {}).get("kind") == "DRUG" for s in R.STORES)
        fam = R.family_for(set(t.get("component_accessions") or []), fams)
        tax = TAXON.get(t.get("organism"))
        species = sp.get(tax, sp.get(str(tax))) if tax else None
        for ln in p.get("lines", []):
            q = {"row": key, "line": ln.get("stmt_id"), "ref": ln.get("ref"), "relation": ln.get("relation")}
            quant = (r5r.r1_chembl.quant_for(d["chembl_id"], t["chembl_id"], None, aff, {})
                     if ln.get("relation") in needs_quant else None)
            reason = ("NO_DRUG_ENTITY" if not drug_ok else "NO_FAMILY_WITH_IDENTICAL_MEMBER_SET" if not fam
                      else "UNMAPPED_RELATION" if not ln.get("relation")
                      else "NO_QUANT" if ln["relation"] in needs_quant and not quant else None)
            if reason:
                quar.append(dict(q, reason=reason))
                continue
            c = {"s_id": did, "o_id": fam, "relation": ln["relation"], "quant": quant, "pubmed": None,
                 "pmid": ln.get("pmid"), "db_record": ln.get("ref"), "published": ln.get("published"),
                 "species_fixed": species, "source_class": ln.get("source_class"),
                 "verification": ln.get("verification"), "side": ln.get("side"), "extraction": ext, "reasons": []}
            r, reasons = r5r.record_of(c, {ln["pmid"]: {"tier": ln.get("tier")}} if ln.get("pmid") else {})
            if reasons:
                quar.append(dict(q, reason=reasons[0]))
                continue
            r.pop("rsi5", None)
            r["r1cg"] = {"label": R.LABEL_R1, "version": R.VERSION, "row": key, "family": fam, "target": t["chembl_id"],
                         "target_type": t.get("target_type"), "organism": t.get("organism"), "line": ln.get("stmt_id")}
            if r["stmt_id"] in rows:
                dup += 1
                continue
            rows[r["stmt_id"]] = r
            used.update((did, fam))
    out = [rows[k] for k in sorted(rows)]
    r4s.write_jsonl(os.path.join(store_out, "statements-b.jsonl"), out)
    ent = []
    for i in sorted(used):
        s = next(s for s in R.STORES if i in ents[s])
        ent.append(dict(ents[s][i]))
    r4s.write_jsonl(os.path.join(store_out, "entities.jsonl"), ent)
    r4s.write_json(os.path.join(store_out, "quarantine-counts.json"),
                   {"schema": "mechmap/r1cg-quarantine-counts/v1", "by_reason": cnt(q["reason"] for q in quar),
                    "duplicate_lines": dup, "lines": quar})
    return out, quar, dup


# ---------------------------------------------------------------- metrics and the precision list
def labels(store_out):
    return {e["id"]: e.get("label") or "" for e in r4s.read_jsonl(os.path.join(store_out, "entities.jsonl"))}


def end_text(r, k, lab):
    i = r[k]["id"]
    return f"{i} ({lab.get(r4s.end_entity(i), '')})"


def new_pairs(out, new, cg_rows, cg_quar, lab):
    with open(PAIRS_T1, encoding="utf-8") as f:
        pl = json.load(f)
    V = r4s.read_json(VERDICTS)["verdicts"] if os.path.exists(VERDICTS) else {}
    newq = collections.defaultdict(set)
    for q in quarantine_rows(out):
        newq[qkey(q)].add(q["reason"])
    held = collections.defaultdict(list)
    for x in SEEN:
        if x["stmt_id"] is None:
            held[x["row"]].append(x)
    plist = pl["pairs"] + [{"row": k, "fix": f, "expected": False, "listed_by": "D-036"}
                           for k, f in sorted(D036_LISTED.items())]
    res, errors = [], []
    for p in plist:
        k = p["row"]
        if p["fix"] == "e":
            built = [r for r in cg_rows if r["r1cg"]["row"] == k]
            qs = sorted({q["reason"] for q in cg_quar if q["row"] == k})
            ends = [f"{end_text(r, 'subject', lab)} {r['relation']} {end_text(r, 'object', lab)}" for r in built]
        else:
            built = [r for r in new if r["rsi6"]["row"] == k]
            qs = sorted({h["reason"] for h in held[k]}) if k in held else sorted(newq.get(k, ())) if not built else []
            ends = [f"{end_text(r, 'subject', lab)} {r['relation']} {end_text(r, 'object', lab)}; region "
                    f"{(r.get('context') or {}).get('region')} ({lab.get((r.get('context') or {}).get('region'), '')}); "
                    f"cells {(r.get('context') or {}).get('cell_population')} "
                    f"({lab.get((r.get('context') or {}).get('cell_population'), '')})" for r in built]
        v = V.get(k) or {"verdict": "UNJUDGED", "reason": None}
        d = "WRONG" if k in D034_WRONG else "UNSURE" if k in D034_UNSURE else "OK" if p["expected"] else None
        if built and v["verdict"] == "UNJUDGED":
            errors.append(k + ": admitted, no verdict")
        if v["reason"] and len(v["reason"].split()) > MAX_WORDS:
            errors.append(k + ": reason over %d words" % MAX_WORDS)
        d6 = "WRONG" if k in D036_WRONG else "OK" if k in D036_OK else None
        if built and p.get("listed_by") and sorted({f["fix"] for r in built for f in r["rsi6"]["fixes"]}) != [p["fix"]]:
            errors.append(k + ": listed by D-036 as fix " + p["fix"] + ", built otherwise")
        x = {"row": k, "fix": p["fix"], "expected_t1": p["expected"], "admitted": bool(built),
             "stmt_ids": sorted(r["stmt_id"] for r in built), "ends": ends, "quarantine": qs,
             "fixes": sorted({f["fix"] for r in built for f in (r.get("rsi6") or {}).get("fixes", [])}),
             "verdict": v["verdict"], "reason": v["reason"], "d034": d,
             "agrees_with_d034": None if d is None else v["verdict"] == d, "d036": d6,
             "agrees_with_d036": None if d6 is None else v["verdict"] == d6}
        drops = [y for h in held.get(k, ()) for y in (h.get("dropped") or [])]
        if drops:
            x["subtype_dropped"] = drops
        if p.get("listed_by"):
            x["listed_by"] = p["listed_by"]
        res.append(x)
    listed = {p["row"] for p in plist}
    unlisted = sorted({r["rsi6"]["row"] or r["stmt_id"] for r in new if r["rsi6"]["row"] not in listed}
                      | {r["r1cg"]["row"] for r in cg_rows if r["r1cg"]["row"] not in listed})
    wrong = [x["row"] for x in res if "WRONG" in (x["verdict"], x["d034"], x["d036"]) and x["admitted"]]
    prev = json.loads(subprocess.run(["git", "show", BASE_COMMIT + ":discovery/mechmap/runs/RSI-6/new-pairs.json"],
                                     cwd=MM, capture_output=True, check=True).stdout.decode("utf-8"))
    was = {x["row"]: x for x in prev["pairs"] if x["admitted"]}
    was_unlisted = set(prev["summary"]["unlisted_admissions"])
    now, cur = {x["row"] for x in res if x["admitted"]}, {x["row"]: x for x in res}
    gone = sorted(set(was) - now)
    vs = {"base": BASE_COMMIT, "source": "git show %s:discovery/mechmap/runs/RSI-6/new-pairs.json" % BASE_COMMIT,
          "admitted_statements": {BASE_COMMIT: prev["summary"]["admitted_statements"],
                                  "now": sum(len(x["stmt_ids"]) for x in res)},
          "removed": [{"row": k, "fix": was[k]["fix"], "stmt_ids": was[k]["stmt_ids"], "quarantine": cur[k]["quarantine"],
                       "subtype_dropped": cur[k].get("subtype_dropped", []), "verdict_1554e03": was[k]["verdict"],
                       "d036": cur[k]["d036"]} for k in gone],
          "removed_beyond_d036_wrong": [k for k in gone if k not in D036_WRONG],
          "d036_wrong_still_admitted": sorted(D036_WRONG & now),
          "added": sorted(now - set(was) - was_unlisted),
          "listed_now": sorted(set(D036_LISTED) & was_unlisted),
          "unlisted_removed": sorted(was_unlisted - now - set(D036_LISTED))}
    judged = [x for x in res if x["d034"] is not None or x["d036"] is not None or x["admitted"]]
    doc = {"schema": "mechmap/rsi6-new-pairs/v1", "brief": BRIEF + " §6 P6, §7 T2 step 2", "tool": "tools/rsi6_store.py",
           "check": "py -B discovery/mechmap/tools/rsi6_store.py --check",
           "unit": "runs/RSI-6/pairs-t1.json's rows in its order, with this build's admissions (stmt_ids, ends with "
                   "labels) or its quarantine reasons",
           "rule": {"verdicts": "runs/RSI-6/new-pairs-verdicts.json, hand-written in S3b over the built ends and the "
                                "statement as written: OK, WRONG or UNSURE, a reason of at most %d words" % MAX_WORDS,
                    "d034": "the orchestrator's blind check of pairs-t1.json: OK = the 24 expected rows minus the five "
                            "named; WRONG P3A:21248720:10; UNSURE the other four",
                    "d036": "the orchestrator's check of admissions D-034 did not judge: OK GRP in VTA dopamine "
                            "neurons, CREB -> NAc MSN activity and firing, Rhes in MSNs, P5N:16353915:0 (added to "
                            "this list as listed_by D-036); WRONG the GPe and patch/matrix dMSN subtype rows",
                    "subtype_dropped": "R-SUBTYPE-DROP (rsi6_rules v1.4): a fix b, c or d admission held when a "
                                       "cell or place mention has a content word its resolved id's label lacks",
                    "wrong_left": "an admitted pair judged WRONG here, by D-034 or by D-036"},
           "vs_1554e03": vs,
           "summary": {"pairs": len(res), "admitted": sum(x["admitted"] for x in res),
                       "admitted_statements": sum(len(x["stmt_ids"]) for x in res),
                       "admitted_by_fix": cnt(x["fix"] for x in res if x["admitted"]),
                       "verdicts_on_judged": cnt(x["verdict"] for x in judged),
                       "verdicts_on_admitted": cnt(x["verdict"] for x in res if x["admitted"]),
                       "d034": cnt(x["d034"] for x in res if x["d034"]),
                       "d036": cnt(x["d036"] for x in res if x["d036"]),
                       "disagreements_with_d034": [{"row": x["row"], "d034": x["d034"], "mine": x["verdict"],
                                                    "admitted": x["admitted"], "reason": x["reason"]}
                                                   for x in res if x["agrees_with_d034"] is False],
                       "disagreements_with_d036": [{"row": x["row"], "d036": x["d036"], "mine": x["verdict"],
                                                    "admitted": x["admitted"], "reason": x["reason"]}
                                                   for x in res if x["agrees_with_d036"] is False],
                       "wrong_left": wrong, "unlisted_admissions": unlisted,
                       "verdicts_without_a_pair": sorted(set(V) - {x["row"] for x in res}), "errors": errors},
           "pairs": res}
    return doc, errors + [u + ": admitted, not in the pair list" for u in unlisted] + [w + ": WRONG, admitted" for w in wrong]


def git_status_protected():
    p = subprocess.run(["git", "status", "--short", "--", "store/rsi4", "store/v3", "store/r1cov"], cwd=MM,
                       capture_output=True, text=True)
    return p.stdout.strip().splitlines()


def metrics(rows, old, new, cg_rows, cg_quar, cg_dup, digest_before, np_doc):
    share, _ = r4s.m2()
    unexplained = sorted(r["stmt_id"] for r in new if not r["rsi6"]["row"] or not r["rsi6"]["fixes"])
    new_ids = {r["stmt_id"] for r in new}
    seen_not_new = sorted(x["stmt_id"] for x in SEEN if x["stmt_id"] and x["stmt_id"] not in new_ids)
    m3 = r4st.m3_against(rows, old, "store/rsi4")
    r1cov = r4s.read_jsonl(os.path.join(MM, "store", "r1cov", "statements-b.jsonl"))
    overlap = sorted({r["stmt_id"] for r in cg_rows} & ({r["stmt_id"] for r in r1cov} | {r["stmt_id"] for r in old}))
    digest_after = R.protected_digest()
    gs = git_status_protected()
    m3["protected_stores"] = {"stores": list(R.STORES), "digest_unchanged": digest_before == digest_after,
                              "git_status_short": gs, "r1cg_stmt_ids_in_r1cov_or_rsi4": overlap,
                              "external": "py -B tools/rsi4_store.py --check and py -B tools/rsi5_store.py --check, "
                                          "results in the brief's LOG (T2 s4)"}
    m3["regressions"] += (digest_before != digest_after) + len(gs) + len(overlap)
    earlier = old + r1cov
    return {"schema": "mechmap/rsi6-metrics/v1", "brief": BRIEF + " §6 P5, §7 T2", "rules": R.VERSION, "tool": VERSION,
            "check": "py -B discovery/mechmap/tools/rsi6_store.py --check",
            "M1": {"rsi6_new_statements": len(new), "rsi6_by_fix": cnt("+".join(sorted({f["fix"] for f in r["rsi6"]["fixes"]}))
                                                                       for r in new),
                   "rsi6_rows": cnt(r["rsi6"]["row"] for r in new),
                   "r1cg_new_statements": len(cg_rows), "r1cg_by_family": cnt(r["r1cg"]["family"] for r in cg_rows),
                   "r1cg_rows": cnt(r["r1cg"]["row"] for r in cg_rows), "r1cg_duplicate_lines": cg_dup,
                   "quarantined_by_ruling": dict({h: sorted(x["row"] or "?" for x in SEEN
                                                            if x["stmt_id"] is None and x["reason"] == h) for h in HELD},
                                                 r1cg=cnt(q["reason"] for q in cg_quar)),
                   "unexplained_new_statements": unexplained, "fixed_statements_not_new": seen_not_new,
                   "statements_total_rsi6": len(rows)},
            "M2": {"rule": "tools/rsi1_store.py m2(): (subject, object, sign) against store/v3 R1 records",
                   "rsi6_new": share(new), "r1cg_new": share(cg_rows)},
            "M3": m3,
            "M4": {"model_calls": 0, "usd": 0, "requests": 0, "points": "from the loop ledger, not this file"},
            "M5": {k: np_doc["summary"][k] for k in ("pairs", "admitted", "admitted_statements", "verdicts_on_admitted",
                                                    "wrong_left", "unlisted_admissions")},
            "M6": {"rule": "tools/rsi4_pairs.py connectivity (P7) on the union; reported, not a gate",
                   "union": rp.connectivity(rows + r1cov + cg_rows, earlier, "store/rsi4 + store/r1cov"),
                   "rsi6_only": rp.connectivity(rows, old, "store/rsi4"),
                   "r1cg_only": rp.connectivity(old + r1cov + cg_rows, earlier, "store/rsi4 + store/r1cov")}}


def manifest(kind, rows, extra):
    tools = {}
    for t in TOOLS:
        with open(os.path.join(HERE, t), "rb") as f:
            tools[t] = hashlib.sha256(f.read()).hexdigest()[:16]
    return dict({"schema": f"mechmap/{kind}-store/v1", "brief": BRIEF + " T2", "rules": R.VERSION, "tool": VERSION,
                 "inert": "never loaded by any engine, run or registration (P3)", "statements_total": len(rows),
                 "tool_versions_sha256_16": tools}, **extra)


# ---------------------------------------------------------------- build and check
def build(base, store6, storecg, runs, guard=True):
    g = R.guard_out if guard else (lambda p: p)
    for d in (store6, storecg, runs):
        os.makedirs(g(d), exist_ok=True)
    before = R.protected_digest()
    out, shape4 = build_chain(base)
    rows, old, new = compose_rsi6(out, shape4, store6)
    cg_rows, cg_quar, cg_dup = build_r1cg(storecg)
    lab = labels(store6)
    lab.update(labels(storecg))
    np_doc, errors = new_pairs(out, new, cg_rows, cg_quar, lab)
    m = metrics(rows, old, new, cg_rows, cg_quar, cg_dup, before, np_doc)
    s4 = r4s.read_json(os.path.join(shape4, "manifest.json"))
    r4s.write_json(os.path.join(store6, "manifest.json"), manifest("rsi6", rows, {
        "build": "tools/rsi4_store.py's chain, unchanged, with Builder5/Builder6 wrapped by rsi6_rules.wrap and "
                 "PlaceRules by RulesExt; store/rsi4's rows carried as built",
        "new_candidates": len(new), "rsi4_rows": len(old), "admission": s4["admission"],
        "inputs_sha256": {"store/rsi4/statements-b.jsonl": r4s.sha_lf(os.path.join(r4st.STORE_RSI4, "statements-b.jsonl")),
                          "runs/RSI-6/pairs-t1.json": r4s.sha_lf(PAIRS_T1),
                          **{f"work/rsi4/build/{p}/work/quarantine.jsonl": r4s.sha_lf(
                              os.path.join(RSI4_BUILD, p, "work", "quarantine.jsonl")) for p in r4st.PARTS}},
        "v6_hits_sha256": s4["v6_hits_sha256"]}))
    r4s.write_json(os.path.join(storecg, "manifest.json"), manifest("r1cg", cg_rows, {
        "build": "runs/RSI-5/pairs-t2.json PROTEIN COMPLEX GROUP lines -> rsi6_rules.family_for -> "
                 "rsi5_r1cov.record_of; relation None never admitted; unresolved ends block; quant from RSI-5's "
                 "affinity line for the same (drug, target) (D-035 ruling 2), else NO_QUANT",
        "species": "resolve.SPECIES_BY_TAXON of the target organism's exact NCBI taxon, else NOT_STATED",
        "inputs_sha256": {"runs/RSI-5/pairs-t2.json": r4s.sha_lf(R.PAIRS_T2),
                          **{f"store/{s}/entities.jsonl": r4s.sha_lf(os.path.join(MM, "store", s, "entities.jsonl"))
                             for s in R.STORES}}}))
    r4s.write_json(os.path.join(runs, "metrics.json"), m)
    r4s.write_json(os.path.join(runs, "new-pairs.json"), np_doc)
    stop = errors + [f"M3 regressions {m['M3']['regressions']}"] * bool(m["M3"]["regressions"]) + [
        "unexplained " + i for i in m["M1"]["unexplained_new_statements"]]
    return m, np_doc, stop


def check():
    tmp = tempfile.mkdtemp(prefix="mm-rsi6-check-")
    try:
        s6, cg, r = (os.path.join(tmp, x) for x in ("rsi6", "r1cg", "runs"))
        build(os.path.join(tmp, "chain"), s6, cg, r, guard=False)
        pairs = [(os.path.join(s6, n), os.path.join(STORE_RSI6, n)) for n in STORE_FILES]
        pairs += [(os.path.join(cg, n), os.path.join(STORE_R1CG, n)) for n in STORE_FILES]
        pairs += [(os.path.join(r, n), os.path.join(RUNS, n)) for n in RUN_FILES]
        bad = [r4s.rel(b) for a, b in pairs if not os.path.exists(b) or r4s.sha_lf(a) != r4s.sha_lf(b)]
        print("rsi6_store --check:", "identical" if not bad else "DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    with R.rsi5_scope():
        _main()


def _main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] != ["build"]:
        sys.exit(__doc__)
    tmp = tempfile.mkdtemp(prefix="mm-rsi6-build-")
    try:
        m, np_doc, stop = build(os.path.join(tmp, "chain"), STORE_RSI6, STORE_R1CG, RUNS)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    m1 = m["M1"]
    print("M1", json.dumps({k: v for k, v in m1.items() if k not in ("rsi6_rows", "r1cg_rows")}))
    print("M2", json.dumps(m["M2"]["rsi6_new"]), json.dumps(m["M2"]["r1cg_new"]))
    print("M3 regressions", m["M3"]["regressions"], "rows identical", m["M3"]["rows_identical"], "of",
          m["M3"]["before_admitted"], json.dumps(m["M3"]["protected_stores"]["digest_unchanged"]))
    print("M6 union", json.dumps({k: v for k, v in m["M6"]["union"].items() if k != "against"}))
    for x in np_doc["pairs"]:
        if x["admitted"] or x["d034"] or x["d036"] or x["quarantine"]:
            print("PAIR", x["row"], x["fix"], "T1exp" if x["expected_t1"] else "-", "ADM" if x["admitted"] else "Q",
                  x["quarantine"], "|", " || ".join(x["ends"]), "| v", x["verdict"], "d034", x["d034"], "d036",
                  x["d036"], json.dumps(x.get("subtype_dropped", []), ensure_ascii=False))
    print("summary", json.dumps({k: v for k, v in np_doc["summary"].items() if not k.startswith("disagreements")}))
    print("disagreements", json.dumps(np_doc["summary"]["disagreements_with_d034"]),
          json.dumps(np_doc["summary"]["disagreements_with_d036"]))
    print("vs_1554e03", json.dumps(np_doc["vs_1554e03"], ensure_ascii=False))
    if stop:
        print("rsi6_store: STOP", stop)
        sys.exit(4)


if __name__ == "__main__":
    main()
