"""RSI-5 report and yields (HANDOFF-2026-10-13e §7 T4 steps 1-2, with the orchestrator's T3 review rulings): RSI-5's
two entries of registry/targets.json and the generated block of runs/RSI-5/REPORT.md. Reads tracked files, plus the
r1-coverage audit for R1_COVERAGE_DRUGS's frame (pinned by sha256, read as tools/rsi4_yields.py reads it). Offline:
runs under tools/rsi5_guard.py with no URL.

    py -B discovery/mechmap/tools/rsi5_report.py [--check]   # writes both; --check exits 1 when either is stale

targets.json's base is the file as committed at f8e5fe0 (git show, sha256 pinned), so --check is stable after the
write. R1_COVERAGE_DRUGS's yield (basis CYCLE) and expected_rows change, R1_COMPLEX_GROUP_TARGETS is new, and the
list is re-sorted by expected_rows as rsi4_yields.build() sorts it; no other field changes, so rsi4_yields --check
(which rebuilds RSI-4's version) reports DIFFERENT from here on. No wall-clock time and no commit id in the block: it
names each input by the sha256 of its LF bytes. REPORT.md prose and the API card outside the block are hand-written
and type no number (COMMON RULES rule 8). Entity names and ids only, never sentence text.
"""
import collections
import gzip
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard as G  # noqa: E402

G.install(urls=())
import rsi1_store as r4s  # noqa: E402  (end_entity, read_jsonl)

MM = r4s.MM
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUN = os.path.join(MM, "runs", "RSI-5")
REPORT = os.path.join(RUN, "REPORT.md")
TARGETS = os.path.join(MM, "registry", "targets.json")
BEGIN, END = "<!-- BEGIN GENERATED (tools/rsi5_report.py) -->", "<!-- END GENERATED -->"
BASE = {"commit": "f8e5fe0", "path": "discovery/mechmap/registry/targets.json",
        "sha256": "dee0f2d7c0d8ce5890faf606dd566020e73291739b124c2e5c591b633b935da2"}
AUDIT = ("<work>/audits/r1-coverage/audit.json",
         "cf7acd89a21a88e5f056b58235825b2e773cc16398e2aa8884ca6b2653544378")
SHA = "f8e5fe0"  # the commit store/r1cov, metrics.json and new-pairs.json were built at
DATE = "2026-10-13"
TOOL = "py -B discovery/mechmap/tools/rsi5_report.py --check"
INPUTS = ["runs/RSI-5/metrics.json", "runs/RSI-5/new-pairs.json", "runs/RSI-5/pairs-t2.json",
          "store/r1cov/statements-b.jsonl", "store/r1cov/manifest.json", "registry/r1-coverage-v1.json",
          "store/rsi4/statements-b.jsonl", "store/rsi4/entities.jsonl"]


def rj(rel):
    with open(os.path.join(MM, rel), encoding="utf-8") as f:
        return json.load(f)


def sha16(rel):
    with open(os.path.join(MM, rel), "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()[:16]


def kv(d):
    return ", ".join(f"{k} {v}" for k, v in d.items()) if d else "none"


def nz(v):
    return "null" if v is None else v


def base_targets():
    raw = subprocess.run(["git", "show", f"{BASE['commit']}:{BASE['path']}"], cwd=ROOT, capture_output=True,
                         check=True).stdout
    if hashlib.sha256(raw).hexdigest() != BASE["sha256"]:
        sys.exit("rsi5_report: base targets.json does not match its pinned sha256")
    return json.loads(raw.decode("utf-8"))


def expected(rows, y):
    return round(rows * y["hits"] / y["n"] * (1 - (y["other_end_open_share"] or 0)), 2) if y["n"] else None


# ---------------------------------------------------------------- measurements
def frame(st4):
    """rsi4_yields.r1_frame's ids: the audit's none_anywhere_ids still a subject or object of store/rsi4."""
    p, pin = AUDIT
    with open(p, "rb") as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != pin:
        sys.exit(f"rsi5_report: {p} is not the pinned audit")
    drugs = {e for r in st4 for e in (r["subject"]["id"], r["object"]["id"]) if e.startswith("chembl:")}
    return set(json.loads(raw.decode("utf-8"))["1_without_r1"]["none_anywhere_ids"]) & drugs


def edges():
    """Distinct (drug, target entity) pairs of store/r1cov; a pair reached by a mechanism and an affinity line counts
    once. Existing = a store/rsi4 entity (the audit's hit rule) or, wider, a store/v3 R1 end; new = not already joined
    by a store/rsi4 statement in either direction (store/v3 R1 has none of these drugs: metrics.json M1)."""
    st4 = r4s.read_jsonl(os.path.join(MM, "store", "rsi4", "statements-b.jsonl"))
    ents4 = {e["id"] for e in r4s.read_jsonl(os.path.join(MM, "store", "rsi4", "entities.jsonl"))}
    joined = {frozenset((r4s.end_entity(r["subject"]["id"]), r4s.end_entity(r["object"]["id"]))) for r in st4}
    v3 = set()
    with gzip.open(os.path.join(MM, "store", "v3", "statements-b.jsonl.gz"), "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if (r.get("extraction") or {}).get("route") == "R1":
                v3.update((r4s.end_entity(r["subject"]["id"]), r4s.end_entity(r["object"]["id"])))
    fr = frame(st4)
    cov = {x["entity"] for x in rj("registry/r1-coverage-v1.json")["drugs"]}
    pairs = collections.defaultdict(set)
    for r in r4s.read_jsonl(os.path.join(MM, "store", "r1cov", "statements-b.jsonl")):
        d, t = r4s.end_entity(r["subject"]["id"]), r4s.end_entity(r["object"]["id"])
        pairs[(d, t)].add("binds" if r["relation"] == "BINDS" else "mechanism")

    def count(keep):
        ps = {k: v for k, v in pairs.items() if keep(k)}
        to4 = {k: v for k, v in ps.items() if k[1] in ents4}
        new4 = {k: v for k, v in to4.items() if frozenset(k) not in joined}
        src = collections.Counter("both" if len(v) > 1 else next(iter(v)) for v in new4.values())
        return {"pairs": len(ps), "to_store_rsi4_entities": len(to4), "already_joined_in_store_rsi4": len(to4) - len(new4),
                "new_to_store_rsi4_entities": len(new4), "new_by_source": dict(sorted(src.items())),
                "to_union_entities": sum(1 for k in ps if k[1] in ents4 or k[1] in v3),
                "drugs_with_a_pair": len({k[0] for k in ps}), "drugs_with_a_new_store_rsi4_edge": len({k[0] for k in new4})}
    return {"frame": count(lambda k: k[0] in fr), "coverage_list": count(lambda k: True)}, len(fr), len(fr & cov), len(cov)


def complex_groups(p2):
    q = [x for x in p2["pairs"] if x.get("quarantine") and x["target"]["target_type"] == "PROTEIN COMPLEX GROUP"]
    lines = collections.Counter(l["source"] for x in q for l in x["lines"])
    return q, lines


def yields(m, p2):
    d = base_targets()
    e, nfr, fr_cov, ncov = edges()
    q, lines = complex_groups(p2)
    m1 = m["M1"]
    targets = []
    for t in d["targets"]:
        if t["target"] == "R1_COVERAGE_DRUGS":
            old, h = t["yield"], e["frame"]["new_to_store_rsi4_entities"]
            v = {"basis": "CYCLE", "n": t["rows"], "hits": h, "rows_est": h, "other_end_open_share": 0.0,
                 "command": TOOL + "; py -B discovery/mechmap/tools/rsi5_store.py --check", "sha": SHA, "date": DATE,
                 "unit": "n in frame drugs (the entry's rows), hits in new (drug, store/rsi4 entity) edges over them, so "
                         "expected_rows = hits (realised)",
                 "hits_basis": "distinct (drug, target entity) pairs of store/r1cov statements whose drug is in the frame and "
                               "whose target is a store/rsi4 entity, not already joined by a store/rsi4 statement in either "
                               "direction; a pair reached by a mechanism and an affinity line counts once (the audit's rule)",
                 "statements": m1["statements"], "statements_by_source": m1["by_source"],
                 "statements_by_tier": rj("store/r1cov/manifest.json")["statements_by_tier"],
                 "drugs_gaining_a_statement": m1["drugs_gaining_a_statement"],
                 "edges": e, "frame_drugs": nfr, "frame_drugs_in_coverage_list": fr_cov, "coverage_list_drugs": ncov,
                 "other_end_open_share_basis": "0: a hit already requires a store/rsi4 entity at the target end, and the drug "
                                               "end is a store/rsi4 DRUG entity",
                 "note": "realised by RSI-5: inert store/r1cov (R1COV_CANDIDATE, unjudged), adopted by the orchestrator's "
                         "T3 review; edges to PROTEIN COMPLEX GROUP targets are R1_COMPLEX_GROUP_TARGETS'",
                 "supersedes": {"SAMPLE": {k: old[k] for k in ("n", "hits", "rows_est", "rows_est_95", "sha", "source_sha256")}}}
            t = dict(t, **{"yield": v, "expected_rows": expected(t["rows"], v)})
        targets.append(t)
    v = {"basis": "CYCLE", "n": len(q), "hits": 0, "rows_est": 0, "other_end_open_share": 0.0, "command": TOOL, "sha": SHA,
         "date": DATE, "unit": "pairs",
         "hits_basis": "pairs RSI-5 admitted: none, every pair is quarantined NON_PROTEIN_TARGET by resolve's registered rule",
         "other_end_open_share_basis": "0: the drug end of every pair is a store/rsi4 DRUG entity"}
    targets.append({"rank": None, "target": "R1_COMPLEX_GROUP_TARGETS", "family": "R1_COVERAGE",
                    "diagnosis_scope": "STORE_COVERAGE", "rows": len(q),
                    "rows_unit": "pairs: (coverage drug, ChEMBL PROTEIN COMPLEX GROUP target); expected_rows is in pairs",
                    "rows_basis": "runs/RSI-5/pairs-t2.json pairs quarantined NON_PROTEIN_TARGET whose target_type is PROTEIN "
                                  "COMPLEX GROUP (resolve.Resolver.chembl_target's registered rule); " + TOOL,
                    "candidate_lines": sum(lines.values()), "candidate_lines_by_source": dict(sorted(lines.items())),
                    "drugs": len({x["drug"]["chembl_id"] for x in q}), "targets": len({x["target"]["chembl_id"] for x in q}),
                    "pairs": [f"{x['drug']['chembl_id']} {x['drug']['pref_name']} -> {x['target']['chembl_id']} "
                              f"{x['target']['pref_name']}" for x in q],
                    "cost_class": "$0 offline", "registry_change": True,
                    "blocked_on": "[…] (resolve.py's "
                                  "registered rule quarantines them; HANDOFF-2026-10-13e §8 keeps it)",
                    "fix": "a reviewed resolve rule for ChEMBL PROTEIN COMPLEX GROUP targets (orchestrator, T3 review ruling 2)",
                    "yield": v, "expected_rows": expected(len(q), v)})
    measured = sorted((t for t in targets if t.get("expected_rows") is not None), key=lambda t: -t["expected_rows"])
    rest = [t for t in targets if t.get("expected_rows") is None]
    out = dict(d, targets=measured + rest)
    return json.dumps(out, indent=1, ensure_ascii=True) + "\n", out


# ---------------------------------------------------------------- report block
def grades(s):
    return f"{s['statements']} ({kv(s['by_grade'])}; exact {s['exact_share']}, exact or family {s['exact_or_family_share']})"


def block(m, np, tg_text, tg):
    m1, m2, m3, m4, m6 = m["M1"], m["M2"], m["M3"], m["M4"], m["M6"]
    L = [BEGIN, "",
         "Inputs (sha256 of LF bytes, first 16): " + "; ".join(f"`{p}` {sha16(p)}" for p in INPUTS)
         + f"; `registry/targets.json` {hashlib.sha256(tg_text.encode('utf-8')).hexdigest()[:16]}. "
         "`py -B discovery/mechmap/tools/rsi5_store.py --check` rebuilds the store, metrics and pair list offline; "
         f"`{TOOL}` rebuilds targets.json's RSI-5 entries and this block.",
         "", f"**M1, admission** ({m1['unit']}):", "",
         f"- statements {m1['statements']}: by source {kv(m1['by_source'])}; drugs gaining a statement "
         f"{m1['drugs_gaining_a_statement']}, of them already an end of a store/v3 R1 statement "
         f"{m1['of_which_already_an_end_of_a_store_v3_r1_statement']}; stmt_ids also in store/v3 R1 {m1['stmt_ids_also_in_store_v3_r1']}",
         f"- by source and relation: {kv(m1['by_source_relation'])}",
         f"- by source and tier: {kv(m1['by_source_tier'])}",
         f"- by source and verification: {kv(m1['by_source_verification'])}",
         f"- quarantined lines by source and reason: {kv(m1['quarantined_lines_by_source_reason'])}; C side {m1['c_side_lines']}",
         "", f"**M2, database corroboration** ({m2['method'].split(';')[0]}; R1 triples before {m2['r1_triples_before']}, "
             f"r1cov triples new {m2['r1cov_triples_new_all']}, tiered {m2['r1cov_triples_new_tiered']}):", "",
         "| Candidates | Before | After, all r1cov | After, tiered r1cov |", "|---|---|---|---|"]
    for c in m2["before"]:
        L.append(f"| {c} | {grades(m2['before'][c])} | {grades(m2['after_all'][c])} | {grades(m2['after_tiered'][c])} |")
    L += ["", f"**M3, regressions** against {m3['against']}: {m3['regressions']} over {m3['files']} files (changed "
              f"{len(m3['changed'])}); r1cov rows written elsewhere {m3['r1cov_rows_written_elsewhere']}; also {m3['also']}.",
          "", f"**M4, cost**: model calls {m4['model_calls']}, spend ${m4['spend_usd']}; requests this build "
              f"{m4['this_build']['requests']}; cycle ledger (`{m4['ledger']}`) {m4['requests_total']} requests, "
              f"{m4['bytes_total']:,} bytes; points: {m4['points_source']}.", "",
          "| Host | Requests | Cap | Bytes | Status |", "|---|---|---|---|---|"]
    for h, r in m4["by_host"].items():
        L.append(f"| {h} | {r['requests']} | {m4['caps']['by_host'].get(h, '-')} | {r['bytes']:,} | {kv(r['status'])} |")
    s = np["summary"]
    chk = [x for x in np["pairs"] if x.get("checked")]
    L += ["", f"**M5, precision list** (`runs/RSI-5/new-pairs.json`; {np['unit']}; marked: {np['rule']['marked']}):", "",
          f"- pairs {s['pairs']}, with rows {s['with_rows']}, statements {s['statements']}; F1 targets {len(s['f1_targets'])}; "
          f"marked by {kv(s['marked_by'])}",
          f"- checked {s['checked']}, by verdict {kv(s['checked_by_verdict'])}; statements behind them by verdict "
          f"{kv(s['checked_statements_by_verdict'])}; WRONG {len(s['wrong'])}; errors {len(s['errors'])}",
          "- not OK: " + ("; ".join(f"{x['pair']} ({x['drug']['pref_name']} -> {x['target']['pref_name']}): {x['verdict']}"
                                    for x in chk if x["verdict"] != "OK") or "none"),
          "", "| Pair | Drug | Target | Type | Entity | Rows | Marks | Verdict |", "|---|---|---|---|---|---|---|---|"]
    for x in chk:
        L.append(f"| {x['pair']} | {x['drug']['pref_name']} | {x['target']['pref_name']} | {x['target']['target_type']} | "
                 f"{x['entity_id'] or '-'} | {x['rows']} | {','.join(x['marks'])} | {x['verdict']} |")
    L += ["", f"**M6, connectivity** ({m6['rule'].split(';')[0]}; union before: store/rsi4 {m6['union_before']['store_rsi4']}, "
              f"store/v3 R1 {m6['union_before']['store_v3_r1']}, shared ids {m6['union_before']['shared_stmt_ids']}):", "",
          "| r1cov | New | Both ends known | Share | Both ends store/rsi4 | New entities | Degree 2+ | Components | "
          "Largest component | New pairs | 2+ PMIDs |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in ("after_all", "after_tiered"):
        r = m6[k]
        L.append(f"| {k} | {r['new_statements']} | {r['a_new_statements_both_ends_known']} | {r['a_share']} | "
                 f"{r['a_new_statements_both_ends_store_rsi4_entities']} | {r['b_new_entities']} | {r['b_new_entities_degree_2plus']} | "
                 f"{r['c_components_before']} -> {r['c_components_after']} | {r['c_largest_component_before']} -> "
                 f"{r['c_largest_component_after']} (+{r['c_largest_component_growth']}) | {r['d_new_pairs']} | {r['d_new_pairs_2plus_pmids']} |")
    cd = m6["candidate_drugs_with_r1_edge"]
    L += ["", "Candidate drugs with an R1 edge: " + "; ".join(
        f"{c} " + ", ".join(f"{k} {cd[k][c]['with_r1_edge']}/{cd[k][c]['drugs']}" for k in ("before", "after_all", "after_tiered"))
        for c in cd["before"]) + "."]
    ts = tg["targets"]
    measured = [t for t in ts if "yield" in t]
    L += ["", f"**Target yields** (`registry/targets.json`, {len(ts)} targets, {len(measured)} with a yield, sorted by "
              "expected_rows; fields.expected_rows):", "",
          "| Target | Rows | Basis | n | Hits | rows_est | Open share | expected_rows | Sha | Blocked on |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for t in measured:
        v = t["yield"]
        L.append(f"| {t['target']} | {t['rows']} | {v['basis']} | {v['n']} | {v['hits']} | {v['rows_est']} | "
                 f"{nz(v['other_end_open_share'])} | {t['expected_rows']} | {v['sha']} | {t.get('blocked_on') or '-'} |")
    rc = next(t for t in ts if t["target"] == "R1_COVERAGE_DRUGS")
    v, cg = rc["yield"], next(t for t in ts if t["target"] == "R1_COMPLEX_GROUP_TARGETS")
    sp = v["supersedes"]["SAMPLE"]
    L += ["", f"- R1_COVERAGE_DRUGS (CYCLE): frame drugs {v['frame_drugs']} (in the coverage list {v['frame_drugs_in_coverage_list']} "
              f"of {v['coverage_list_drugs']}); statements {v['statements']}, drugs gaining a statement {v['drugs_gaining_a_statement']}; "
              "edges: " + "; ".join(f"{k}: {kv(e)}" for k, e in v["edges"].items())
              + f"; the SAMPLE it supersedes: n {sp['n']}, hits {sp['hits']}, rows_est {sp['rows_est']} (95% {sp['rows_est_95']})",
          f"- R1_COMPLEX_GROUP_TARGETS (CYCLE, unit pairs): {cg['rows']} pairs, {cg['drugs']} drugs, {cg['targets']} targets, "
          f"candidate lines {cg['candidate_lines']} ({kv(cg['candidate_lines_by_source'])}); realised {cg['yield']['hits']}; blocked on {cg['blocked_on']}",
          f"- entries without a yield: {len(ts) - len(measured)} (unmeasured, not zero; rank order)"]
    return "\n".join(L + ["", END]) + "\n"


def render_report(blk):
    with open(REPORT, encoding="utf-8") as f:
        cur = f.read().replace("\r\n", "\n")
    if BEGIN in cur and END in cur:
        post = cur.split(END, 1)[1].lstrip("\n")
        return cur.split(BEGIN)[0] + blk + ("\n" + post if post else "")
    return cur.rstrip("\n") + "\n\n" + blk


def main():
    m, np, p2 = rj(INPUTS[0]), rj(INPUTS[1]), rj(INPUTS[2])
    tg_text, tg = yields(m, p2)
    text = render_report(block(m, np, tg_text, tg))
    for t in tg["targets"]:
        if t["target"] in ("R1_COVERAGE_DRUGS", "R1_COMPLEX_GROUP_TARGETS"):
            y = t["yield"]
            print(f"{t['target']}: rows {t['rows']} basis {y['basis']} n {y['n']} hits {y['hits']} expected_rows {t['expected_rows']}")
    if "--check" in sys.argv[1:]:
        cur = {p: open(p, encoding="utf-8").read().replace("\r\n", "\n") for p in (TARGETS, REPORT)}
        ok = {"targets.json": cur[TARGETS] == tg_text, "REPORT.md": cur[REPORT] == text}
        print("rsi5_report --check: " + ", ".join(f"{k} {'identical' if v else 'STALE'}" for k, v in ok.items()))
        sys.exit(0 if all(ok.values()) else 1)
    for p, t in ((TARGETS, tg_text), (REPORT, text)):
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
        print("rsi5_report: wrote", r4s.rel(p))


if __name__ == "__main__":
    main()
