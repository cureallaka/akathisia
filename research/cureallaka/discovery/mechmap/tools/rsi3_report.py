"""RSI-3 report (HANDOFF-2026-10-13c T4): the generated block of runs/RSI-3/REPORT.md. Reads tracked JSON only:
runs/RSI-3/metrics.json and runs/RSI-3/new-pairs.json (both written by tools/rsi3_store.py build, compared by its
--check). Runs under tools/rsi3_guard.py with no host (no network, no closed path).

    py -B discovery/mechmap/tools/rsi3_report.py [--check]   # REPORT.md's generated block; --check exits 1 when stale

No wall-clock time: the block names the last commit that touched its inputs (neither this tool nor REPORT.md is an
input, so committing the report leaves --check current). REPORT.md prose and the API card outside the block are
hand-written and type no number (COMMON RULES rule 8). Entity names and ids only, never sentence text.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi3_guard  # noqa: E402

rsi3_guard.install()

MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUN = os.path.join(MM, "runs", "RSI-3")
REPORT = os.path.join(RUN, "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/rsi3_report.py) -->", "<!-- END GENERATED -->"
INPUTS = ["discovery/mechmap/runs/RSI-3/metrics.json", "discovery/mechmap/runs/RSI-3/new-pairs.json"]


def rj(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return json.load(f)


def kv(d):
    return ", ".join(f"{k} {v}" for k, v in d.items()) if d else "none"


def producing_commit():
    r = subprocess.run(["git", "log", "-1", "--format=%H", "--", *INPUTS], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or None


def grade(s):
    return f"{s['statements']} statements, by grade {kv(s['by_grade'])}; exact {s['exact_share']}, exact or family {s['exact_or_family_share']}"


def block(m, np, commit):
    m1, q, vs, m2, m3, m4 = m["M1"], m["quarantine"], m["vs_27968c8"], m["M2"], m["M3"], m["M4"]
    tot = m1["statements_total"]
    L = [BEGIN, "",
         f"Inputs: `runs/RSI-3/metrics.json`, `runs/RSI-3/new-pairs.json` (last commit touching them `{(commit or 'none')[:7]}`), "
         f"resolution `{m['resolution']}`; `py -B discovery/mechmap/tools/rsi3_store.py --check` rebuilds both offline and compares.",
         "", "**M1, admission** (" + m1["unit"] + "):", "",
         f"- new statements (RSI3_CANDIDATE): {m1['new_statements']} (store/rsi1 {tot['store_rsi1']}, store/rsi3 {tot['store_rsi3']}); "
         f"without a v5 end {m1['new_statements_without_a_v5_end']}",
         f"- by run: {kv(m1['new_statements_by_run'])}",
         f"- by kind and source: {kv(m1['new_statements_by_kind_and_source'])}",
         f"- resolved ends by kind: {kv(m1['resolved_ends_by_kind'])}; by source: {kv(m1['resolved_ends_by_source'])}; "
         f"by kind and source: {kv(m1['resolved_ends_by_kind_and_source'])}",
         f"- by relation: {kv(m1['new_statements_by_relation'])}",
         "", f"**v5 outcomes** ({m1['v5_outcomes']['unit']}):", "", "| Kind | Source | State | Class | Outcomes |", "|---|---|---|---|---|"]
    for k, n in m1["v5_outcomes"]["by_kind_source_state"].items():
        p = k.split(":") + [""]
        L.append(f"| {p[0]} | {p[1]} | {p[2]} | {p[3] or '-'} | {n} |")
    L += ["", "**Quarantined by rule** (rows = R3 rows quarantined with a touched mention, both parts):", "",
          "| Rule | Outcomes | Distinct | Rows | Rows by reason |", "|---|---|---|---|---|"]
    sa, nr, dc, am = q["SHORT_ALIAS"], q["RESOLVED_NOT_ROUTED"], q["DRUG_VIA_CHEBI_ONLY"], q["AMBIGUOUS_SMALL_MOLECULE"]
    for name, o, dist, rows in (("SHORT_ALIAS", sa["outcomes"], f"keys {sa['distinct_keys']}, names {sa['distinct_names']}", sa["quarantined_rows"]),
                                ("RESOLVED_NOT_ROUTED", sum(nr["outcomes_by_kind_and_source"].values()), f"ids {nr['distinct_ids']}", nr["quarantined_rows"]),
                                ("DRUG_VIA_CHEBI_ONLY", dc["outcomes"], "-", dc["quarantined_rows"]),
                                ("AMBIGUOUS small molecules", am["outcomes"], "-", am["quarantined_rows"])):
        L.append(f"| {name} | {o} | {dist} | {rows['rows']} | {kv(rows['by_reason'])} |")
    L += ["",
          f"- SHORT_ALIAS: {sa['rule']}; by kind and source {kv(sa['outcomes_by_kind_and_source'])}; "
          f"state without the rule {kv(sa['outcomes_by_state_without_rule'])}.",
          f"- RESOLVED_NOT_ROUTED: {nr['rule']}; outcomes by admission check {kv(nr['outcomes_by_admission_check'])}; "
          f"distinct ids by admission check {kv(nr['distinct_ids_by_admission_check'])}.",
          f"- Admitted by the admission check: {kv(q['ADMITTED_BY_ADMISSION_CHECK'])}. AMBIGUOUS, all kinds: "
          f"{kv(q['AMBIGUOUS_ALL_KINDS']['outcomes_by_kind_and_source'])} outcomes, {q['AMBIGUOUS_ALL_KINDS']['quarantined_rows']['rows']} rows.",
          "", f"**Against S3's build** ({vs['baseline']}): candidates {vs['candidates_before']} -> {vs['candidates_now']}; "
          f"removed {vs['statements_removed']}, added {vs['statements_added']}, removed with a SHORT_ALIAS end "
          f"{vs['removed_with_a_short_alias_end']}. Names removed: "
          + "; ".join(f"{x['name']} -> {x['id_without_rule']} (rows {x['rows']})" for x in vs["names_removed"]) + ".",
          "", f"**M2, database corroboration** ({m2['method']}; R1 triples {m2['r1_triples']}): new RSI3 {grade(m2['newly_admitted_rsi3'])}. "
          f"Baseline store r3e: {grade(m2['baseline_store_r3e_admitted'])}. RSI-1's new candidates (reference): "
          f"{grade(m2['reference_rsi1_newly_admitted'])}.",
          "", f"**M3, regressions** against {m3['against']}: {m3['regressions']} of {m3['before_admitted']} (missing "
          f"{len(m3['missing'])}, changed {len(m3['changed'])}); rows identical {m3['rows_identical']}; RSI1 candidates kept with "
          f"the same key {m3['rsi1_candidates']['kept_same_key']} of {m3['rsi1_candidates']['total']}; against stores r3e/r3f "
          f"{m3['vs_stores_r3e_r3f']['regressions']} (projection rows identical {m3['vs_stores_r3e_r3f']['projection_rows_identical']} "
          f"of {m3['vs_stores_r3e_r3f']['projection_rows_before']}).",
          "", f"**M4, cost**: model calls {m4['model_calls']}, spend ${m4['spend_usd']}; live requests this build "
          f"{m4['live_requests_this_build']['net_stats_live_delta']}; downloaded ({m4['downloaded']['source']}) "
          f"{m4['downloaded']['requests_total']} requests, {m4['downloaded']['bytes_total']:,} bytes (T0 {m4['downloaded']['t0_requests']} "
          f"requests, {m4['downloaded']['t0_bytes']:,} bytes; T2's HGNC licence page {m4['downloaded']['t2_hgnc_licence_bytes']:,} bytes); "
          f"points: {m4['points_source']}."]
    pairs = np["pairs"]
    with_rows = [x for x in pairs if x["rows"]]
    by_src = {}
    for x in pairs:
        s = "+".join(x["sources"])
        by_src[s] = by_src.get(s, 0) + 1
    L += ["", f"**M5, precision list** (`runs/RSI-3/new-pairs.json`; {np['unit']}; verdicts: {np['verdicts']}):", "",
          f"- pairs {np['pairs_total']}, by verdict {kv(np['pairs_by_verdict'])}; statements behind them by verdict "
          f"{kv(np['statements_by_verdict'])}; verdicts without a pair {len(np['verdicts_without_a_pair'])}",
          f"- pairs by source: {kv(dict(sorted(by_src.items())))}; pairs with rows {len(with_rows)}, their rows summed "
          f"{sum(x['rows'] for x in with_rows)} over {len(set().union(*(x['stmt_ids'] for x in with_rows)))} distinct statements "
          f"and {len({x['id'] for x in with_rows})} distinct ids",
          "- not OK: " + ("; ".join(f"{x['name']} -> {x['id']} (label {x['label'] or '-'}, rows {x['rows']}): {x['verdict']}, {x['reason']}"
                                     for x in pairs if x["verdict"] != "OK") or "none"),
          "", "| Name | Id | Label | Source | HGNC columns | Rows | Verdict |", "|---|---|---|---|---|---|---|"]
    for x in with_rows:
        L.append(f"| {x['name']} | {x['id']} | {x['label']} | {'+'.join(x['sources'])} | {', '.join(x['hgnc_columns']) or '-'} | "
                 f"{x['rows']} | {x['verdict']} |")
    return "\n".join(L + ["", END]) + "\n"


def render_report(blk):
    if os.path.exists(REPORT):
        with open(REPORT, encoding="utf-8") as f:
            cur = f.read().replace("\r\n", "\n")
        if BEGIN in cur and END in cur:
            pre = cur.split(BEGIN)[0]
            post = cur.split(END, 1)[1].lstrip("\n")
            return pre + blk + ("\n" + post if post else "")
        return cur.rstrip("\n") + "\n\n" + blk
    return "# Mechanism Map RSI-3 — report\n\n" + blk


def main():
    text = render_report(block(rj(RUN, "metrics.json"), rj(RUN, "new-pairs.json"), producing_commit()))
    if "--check" in sys.argv[1:]:
        ok = os.path.exists(REPORT) and open(REPORT, encoding="utf-8").read().replace("\r\n", "\n") == text
        print("rsi3_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi3_report: wrote", os.path.relpath(REPORT, ROOT))


if __name__ == "__main__":
    main()
