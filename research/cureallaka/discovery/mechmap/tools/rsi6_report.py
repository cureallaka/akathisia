"""RSI-6 report (HANDOFF-2026-10-14 §7 T3 step 1): the generated block of runs/RSI-6/REPORT.md, from the build the
orchestrator adopted (0a91acc, D-037) and registry/targets.json as tools/rsi6_yields.py writes it. Reads tracked files
only; offline: runs under tools/rsi5_guard.py installed with no URL, as rsi6_yields.py does (it runs no R3 chain).

    py -B discovery/mechmap/tools/rsi6_report.py [--check]   # writes the block; --check exits 1 when REPORT.md is stale

No wall-clock time and no commit id read from git in the block: it names each input by the sha256 of its LF bytes. The
prose and the API card above the block are hand-written and type no number (COMMON RULES rule 8). The block prints
entity ids, labels and the content words R-SUBTYPE-DROP found; never sentence text, a mention as written or a verdict's
reason.
"""
import collections
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard as G  # noqa: E402

G.install(urls=())
import rsi6_rules as R6  # noqa: E402  (TARGET_OF, FIX_NAMES)

MM = os.path.normpath(os.path.join(HERE, ".."))
REPORT = os.path.join(MM, "runs", "RSI-6", "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/rsi6_report.py) -->", "<!-- END GENERATED -->"
TOOL = "py -B discovery/mechmap/tools/rsi6_report.py --check"
YIELDS = "py -B discovery/mechmap/tools/rsi6_yields.py --check"
INPUTS = ["runs/RSI-6/metrics.json", "runs/RSI-6/new-pairs.json", "runs/RSI-6/new-pairs-verdicts.json",
          "runs/RSI-6/pairs-t1.json", "store/rsi6/manifest.json", "store/rsi6/statements-b.jsonl",
          "store/r1cg/manifest.json", "store/r1cg/statements-b.jsonl", "registry/targets.json"]


def lf(rel):
    with open(os.path.join(MM, rel), "rb") as f:
        return f.read().replace(b"\r\n", b"\n")


def rj(rel):
    return json.loads(lf(rel).decode("utf-8"))


def sha16(rel):
    return hashlib.sha256(lf(rel)).hexdigest()[:16]


def kv(d):
    return ", ".join(f"{k} {v}" for k, v in d.items()) if d else "none"


def cell(v):
    if isinstance(v, dict):
        v = kv(v)
    return "-" if v is None or v == "" else str(v).replace("|", "/")


def block():
    m, np_, tg = rj(INPUTS[0]), rj(INPUTS[1]), rj(INPUTS[8])
    m1, m2, m3, m4, m6 = (m[k] for k in ("M1", "M2", "M3", "M4", "M6"))
    by_fix = dict(m1["rsi6_by_fix"], e=m1["r1cg_new_statements"])
    L = [BEGIN, "",
         "Inputs (sha256 of LF bytes, first 16): " + "; ".join(f"`{p}` {sha16(p)}" for p in INPUTS) + ". "
         f"`{m['check']}` rebuilds both stores, metrics.json and new-pairs.json offline; `{YIELDS}` rebuilds "
         f"targets.json; `{TOOL}` rebuilds this block. Rules {m['rules']}, store tool {m['tool']}.",
         "", "**M1, admission** (new statements; a statement counts once, under its pair-list fix):", "",
         "| Fix | Target | Rule | New statements |", "|---|---|---|---|"]
    for f in sorted(R6.TARGET_OF):
        L.append(f"| {f} | {R6.TARGET_OF[f]} | {cell(R6.FIX_NAMES[f])} | {by_fix.get(f, 0)} |")
    q = m1["quarantined_by_ruling"]
    L += ["", f"- store/rsi6: new {m1['rsi6_new_statements']}, statements in total {m1['statements_total_rsi6']}; "
              f"store/r1cg: new {m1['r1cg_new_statements']}, by family {kv(m1['r1cg_by_family'])}, duplicate lines "
              f"{m1['r1cg_duplicate_lines']}",
          "- held by ruling: " + "; ".join(f"{k} {len(v)}" + (f" ({', '.join(v)})" if v else "")
                                           for k, v in q.items() if k != "r1cg")
          + f"; store/r1cg quarantined: {kv(q['r1cg'])}",
          f"- unexplained new statements {len(m1['unexplained_new_statements'])}; fixed statements not new "
          f"{len(m1['fixed_statements_not_new'])}",
          "", f"**M2, database corroboration** ({m2['rule']}):", "",
          "| New statements | Statements | Grades | Exact share | Exact or family share |", "|---|---|---|---|---|"]
    for k in ("rsi6_new", "r1cg_new"):
        s = m2[k]
        L.append(f"| {k} | {s['statements']} | {kv(s['by_grade'])} | {s['exact_share']} | {s['exact_or_family_share']} |")
    ps = m3["protected_stores"]
    L += ["", f"**M3, regressions** against {m3['against']}: {m3['regressions']}; rows identical {m3['rows_identical']} of "
              f"{m3['before_admitted']}; changed {len(m3['changed'])}, missing {len(m3['missing'])}; candidates kept "
              + "; ".join(f"{k} {v['kept_same_key']}/{v['total']}" for k, v in m3["candidates_kept"].items())
              + f"; protected stores {', '.join(ps['stores'])}: digest unchanged {ps['digest_unchanged']}, git status "
              f"entries {len(ps['git_status_short'])}, r1cg stmt_ids already in r1cov or rsi4 "
              f"{len(ps['r1cg_stmt_ids_in_r1cov_or_rsi4'])}.",
          "", f"**M4, cost**: model calls {m4['model_calls']}, requests {m4['requests']}, spend ${m4['usd']}; points "
              f"{m4['points']}."]
    s = np_["summary"]
    why = collections.Counter(r for p in np_["pairs"] if not p["admitted"] for r in (p["quarantine"] or ["(none recorded)"]))
    L += ["", f"**M5, precision list** (`runs/RSI-6/new-pairs.json`; {np_['unit']}):", "",
          f"- rows {s['pairs']}; admitted {s['admitted']} ({kv(s['admitted_by_fix'])}), statements "
          f"{s['admitted_statements']}; verdicts on admitted {kv(s['verdicts_on_admitted'])}; on judged rows "
          f"{kv(s['verdicts_on_judged'])}",
          f"- the orchestrator's checks: D-034 {kv(s['d034'])}; D-036 {kv(s['d036'])}; disagreements with D-034 "
          f"{len(s['disagreements_with_d034'])} (" + (", ".join(f"{x['row']} {x['mine']}" for x in s["disagreements_with_d034"])
                                                      or "none") + f"), with D-036 {len(s['disagreements_with_d036'])}",
          f"- WRONG left {len(s['wrong_left'])}; unlisted admissions {len(s['unlisted_admissions'])}; verdicts without a row "
          f"{len(s['verdicts_without_a_pair'])}; errors {len(s['errors'])}",
          "- not admitted, by reason: " + kv(dict(sorted(why.items()))),
          "", "| Row | Fix | Statement (ids and labels) | Verdict | D-034 | D-036 |", "|---|---|---|---|---|---|"]
    for p in np_["pairs"]:
        if p["admitted"]:
            L.append(f"| {p['row']} | {p['fix']} | {cell('; '.join(p['ends']))} | {p['verdict']} | {cell(p['d034'])} | "
                     f"{cell(p['d036'])} |")
    v = np_["vs_1554e03"]
    L += ["", f"**Held by R-SUBTYPE-DROP** against {v['base']} (admitted statements {kv(v['admitted_statements'])}; added "
              f"{len(v['added'])}; D-036 WRONG still admitted {len(v['d036_wrong_still_admitted'])}; listed now: "
              f"{', '.join(v['listed_now']) or 'none'}):", "",
          "| Row | Fix | Held | Mention | Content words | Resolved ids | Verdict at base | D-036 |",
          "|---|---|---|---|---|---|---|---|"]
    for x in v["removed"]:
        for d in x.get("subtype_dropped") or [{}]:
            L.append(f"| {x['row']} | {x['fix']} | {','.join(x['quarantine'])} | {d.get('role', '-')} {d.get('mention', '-')} | "
                     f"{', '.join(d.get('content_words', [])) or '-'} | {', '.join(d.get('ids', [])) or '-'} | "
                     f"{cell(x.get('verdict_1554e03'))} | {cell(x.get('d036'))} |")
    L += ["", f"**M6, connectivity** ({m6['rule']}):", "",
          "| Added | Against | New | Both ends known | Share | New entities | Degree 2+ | Components | Largest component | "
          "Merges | New pairs | 2+ PMIDs |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in ("rsi6_only", "r1cg_only", "union"):
        r = m6[k]
        L.append(f"| {k} | {r['against']} | {r['new_statements']} | {r['a_new_statements_both_ends_known']} | {r['a_share']} | "
                 f"{r['b_new_entities']} | {r['b_new_entities_degree_2plus']} | {r['c_components_before']} -> "
                 f"{r['c_components_after']} | {r['c_largest_component_before']} -> {r['c_largest_component_after']} "
                 f"(+{r['c_largest_component_growth']}) | {r['c_merges']} | {r['d_new_pairs']} | {r['d_new_pairs_2plus_pmids']} |")
    ts = tg["targets"]
    measured = [t for t in ts if "yield" in t]
    L += ["", f"**Target yields** (`registry/targets.json`, {len(ts)} targets, {len(measured)} with a yield, sorted by "
              "expected_rows):", "",
          "| Target | Rows | Basis | n | Hits | rows_est | expected_rows | Sha | Blocked on |",
          "|---|---|---|---|---|---|---|---|---|"]
    for t in measured:
        y = t["yield"]
        L.append(f"| {t['target']} | {t['rows']} | {y['basis']} | {cell(y.get('n'))} | {cell(y.get('hits'))} | "
                 f"{cell(y.get('rows_est'))} | {cell(t.get('expected_rows'))} | {cell(y.get('sha'))} | "
                 f"{cell(t.get('blocked_on'))} |")
    L.append("")
    for f in sorted(R6.TARGET_OF):
        t = next(t for t in ts if t["target"] == R6.TARGET_OF[f])
        y, a = t["yield"], t["yield"]["supersedes"]["AUDIT"]
        L.append(f"- {t['target']} (CYCLE, fix {f}): realised {y['hits']} of rows {t['rows']}; pair-list rows "
                 f"{y['pair_list_rows']}; verdicts {kv(y['verdicts_on_admitted'])}; held {kv(y['held_by_ruling'])}"
                 + (f"; quarantined {kv(y['quarantined'])} (accounts for rows {y['accounts_for_rows']})" if "quarantined" in y
                    else "")
                 + f"; the AUDIT it supersedes: rows_est {cell(a.get('rows_est'))}"
                 + (f", conservative {a['rows_est_conservative']}" if "rows_est_conservative" in a else "")
                 + (f", upper {a['rows_est_upper']}" if "rows_est_upper" in a else ""))
    sp = next(t for t in ts if t["target"] == "STORE_SUBTYPE_PAREN")
    L += [f"- STORE_SUBTYPE_PAREN (counted, not corrected): rows {sp['rows']}, expected_rows {cell(sp['expected_rows'])}",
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
    text = render_report(block())
    if "--check" in sys.argv[1:]:
        with open(REPORT, encoding="utf-8") as f:
            ok = f.read().replace("\r\n", "\n") == text
        print("rsi6_report --check: REPORT.md " + ("identical" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi6_report: wrote discovery/mechmap/runs/RSI-6/REPORT.md")


if __name__ == "__main__":
    main()
