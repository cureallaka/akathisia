"""RSI-4 report (HANDOFF-2026-10-13d §7 T4 step 1): the generated block of runs/RSI-4/REPORT.md. Reads tracked JSON only:
runs/RSI-4/metrics.json and runs/RSI-4/new-pairs.json (tools/rsi4_store.py build, compared by its --check) and
registry/targets.json (tools/rsi4_yields.py, compared by its --check). Runs under tools/rsi3_guard.py with no host.

    py -B discovery/mechmap/tools/rsi4_report.py [--check]   # REPORT.md's generated block; --check exits 1 when stale

No wall-clock time and no commit id: the block names each input by the sha256 of its LF bytes, so committing the
report (or targets.json beside it) leaves --check current. REPORT.md prose and the API card outside the block are
hand-written and type no number (COMMON RULES rule 8). Entity names and ids only, never sentence text.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi3_guard  # noqa: E402

rsi3_guard.install()

MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUN = os.path.join(MM, "runs", "RSI-4")
REPORT = os.path.join(RUN, "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/rsi4_report.py) -->", "<!-- END GENERATED -->"
INPUTS = ["runs/RSI-4/metrics.json", "runs/RSI-4/new-pairs.json", "registry/targets.json"]


def rj(rel):
    with open(os.path.join(MM, rel), encoding="utf-8") as f:
        return json.load(f)


def sha16(rel):
    with open(os.path.join(MM, rel), "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()[:16]


def kv(d):
    return ", ".join(f"{k} {v}" for k, v in d.items()) if d else "none"


def grade(s):
    return f"{s['statements']} statements, by grade {kv(s['by_grade'])}; exact {s['exact_share']}, exact or family {s['exact_or_family_share']}"


def nz(v):
    return "null" if v is None else v


def block(m, np, tg):
    m1, q, vs, m2, m3, m4, m6 = m["M1"], m["quarantine"], m["vs_cd65451"], m["M2"], m["M3"], m["M4"], m["M6"]
    tot, bo = m1["statements_total"], m1["bridged_outcomes_by_diagnosis_cause"]
    L = [BEGIN, "",
         "Inputs (sha256 of LF bytes, first 16): " + "; ".join(f"`{p}` {sha16(p)}" for p in INPUTS) + f". Resolution "
         f"`{m['resolution']}`; `py -B discovery/mechmap/tools/rsi4_store.py --check` rebuilds the first two offline and "
         "`py -B discovery/mechmap/tools/rsi4_yields.py --check` the third.",
         "", "**M1, admission** (" + m1["unit"] + "):", "",
         f"- new statements (RSI4_CANDIDATE): {m1['new_statements']} (store/rsi3 {tot['store_rsi3']}, store/rsi4 {tot['store_rsi4']}); "
         f"by cause {kv(m1['new_statements_by_cause'])}",
         f"- by run: {kv(m1['new_statements_by_run'])}",
         f"- by kind and source: {kv(m1['new_statements_by_kind_and_source'])}; resolved ends by kind and source: "
         f"{kv(m1['resolved_ends_by_kind_and_source'])}; bridged ends by kind and role: {kv(m1['bridged_ends_by_kind_and_role'])}",
         f"- by relation: {kv(m1['new_statements_by_relation'])}",
         f"- bridged outcomes {bo['outcomes']} ({bo['distinct_ids']} distinct ids), by RSI-1 diagnosis cause {kv(bo['by_cause'])}; "
         f"bridged rows by cause {kv(m1['bridged_rows_by_diagnosis_cause']['by_cause'])}",
         "", "**v6 outcomes of DRUG_VIA_CHEBI_ONLY names, by bridge class:**", "",
         "| Bridge class | v6 state | Class | Outcomes |", "|---|---|---|---|"]
    for k, n in m1["v6_outcomes"]["by_bridge_class_and_v6_outcome"].items():
        p = k.split(":") + ["", ""]
        L.append(f"| {p[0]} | {p[1]} | {p[2] if p[2] not in ('', '-') else '-'} | {n} |")
    ss, sh = m1["short_synonym"]["all_short_key_outcomes"], m1["stereo_shadow"]
    L += ["", f"- SHORT_SYNONYM: {ss['outcomes']} short-key outcomes over {ss['distinct_keys']} keys; by class without the rule "
              f"{kv(ss['by_class_without_rule'])}",
          f"- STEREO_SHADOW (R-STEREO-SHADOW): {sh['outcomes']} outcomes over {sh['distinct_keys']} keys; state without the rule "
          f"{kv(sh['by_kind_and_state_without_rule'])}; rows {sh['quarantined_rows']['rows']}",
          "", "**Quarantined by rule** (rows = R3 rows quarantined with a touched mention, both parts):", "",
          "| Rule | Outcomes | Rows | Rows by reason |", "|---|---|---|---|"]
    for name in ("DRUG_VIA_CHEBI_ONLY", "SHORT_SYNONYM", "STEREO_SHADOW", "AMBIGUOUS_VIA_BRIDGE"):
        r = q[name]
        L.append(f"| {name} | {r['outcomes']} | {r['quarantined_rows']['rows']} | {kv(r['quarantined_rows']['by_reason'])} |")
    rest = {k: v["quarantined_rows"]["rows"] for k, v in q["rsi3_sections_over_v6_hits"].items()
            if isinstance(v, dict) and isinstance(v.get("quarantined_rows"), dict)}
    st = vs["statements"]
    L += ["", f"- RSI-3's quarantine sections over the v6 hits, rows: {kv(rest)}",
          "", f"**Against T3b's build** ({vs['baseline']}): statements {st['before']} -> {st['after']}; removed {st['removed']} "
          f"(by the changed end's kind, state and class {kv(st['removed_by_kind_state_class_of_the_changed_end'])}), added "
          f"{st['added']}, changed {st['changed']}.",
          "", f"**M2, database corroboration** ({m2['method']}; R1 triples {m2['r1_triples']}): new RSI4 {grade(m2['newly_admitted_rsi4'])}. "
          f"With a bridged end: {grade(m2['newly_admitted_rsi4_with_a_bridged_end'])}. RSI-3's new candidates (reference): "
          f"{grade(m2['reference_rsi3_newly_admitted'])}. Baseline store r3e: {grade(m2['reference_baseline_store_r3e_admitted'])}.",
          "", f"**M3, regressions** against {m3['against']}: {m3['regressions']} of {m3['before_admitted']} (missing "
          f"{len(m3['missing'])}, changed {len(m3['changed'])}); rows identical {m3['rows_identical']}; candidates kept with the "
          "same key: " + "; ".join(f"{k} {v['kept_same_key']} of {v['total']}" for k, v in m3["candidates_kept"].items())
          + f"; against store/rsi1 {m3['vs_store_rsi1']['regressions']} of {m3['vs_store_rsi1']['before_admitted']}; against stores "
          f"r3e/r3f {m3['vs_stores_r3e_r3f']['regressions']} (projection rows identical {m3['vs_stores_r3e_r3f']['projection_rows_identical']} "
          f"of {m3['vs_stores_r3e_r3f']['projection_rows_before']}).",
          "", f"**M4, cost**: model calls {m4['model_calls']}, spend ${m4['spend_usd']}; live requests this build "
          f"{m4['live_requests_this_build']['net_stats_live_delta']}; downloaded {m4['downloaded']['requests_total']} requests, "
          f"{m4['downloaded']['bytes_total']:,} bytes (ChEMBL molecules {m4['downloaded']['chembl_molecules']['requests']} requests, "
          f"{m4['downloaded']['chembl_molecules']['bytes']:,} bytes; sources.json {m4['downloaded']['sources_json']['requests']} requests, "
          f"{m4['downloaded']['sources_json']['bytes']:,} bytes); points: {m4['points_source']}."]
    pairs = np["pairs"]
    with_rows = [x for x in pairs if x["rows"]]
    L += ["", f"**M5, precision list** (`runs/RSI-4/new-pairs.json`; {np['unit']}; verdicts: {np['verdicts']}):", "",
          f"- pairs {np['pairs_total']}, by verdict {kv(np['pairs_by_verdict'])}; statements behind them {np['statements_behind_pairs']}, "
          f"by verdict {kv(np['statements_by_verdict'])}; flags set {kv(np['flags_set'])}",
          f"- pairs with rows {np['pairs_with_rows']}; verdicts without a pair: {'; '.join(np['verdicts_without_a_pair']) or 'none'}",
          "- not OK: " + ("; ".join(f"{x['name']} -> {x['id']}: {x['verdict']}, {x['reason']}" for x in pairs if x["verdict"] != "OK") or "none"),
          "", "| Name | Id | ChEMBL label | ChEBI | Rows | Flags | Verdict |", "|---|---|---|---|---|---|---|"]
    for x in with_rows:
        fl = ",".join(k for k, v in sorted(x["flags"].items()) if v.get("set")) or "-"
        L.append(f"| {x['name']} | {x['id']} | {x['chembl_label'] or '-'} | {', '.join(x['chebi'])} | {x['rows']} | {fl} | {x['verdict']} |")
    L += ["", f"**M6, connectivity** ({m6['rule']}):", "",
          "| Cycle | Against | New, both ends known | Share | New entities | Degree 2+ | Largest component | New pairs | 2+ PMIDs |",
          "|---|---|---|---|---|---|---|---|---|"]
    for c in ("RSI-1", "RSI-3", "RSI-4"):
        r = m6[c]
        L.append(f"| {c} | {r['against']} | {r['a_new_statements_both_ends_known']} | {r['a_share']} | {r['b_new_entities']} | "
                 f"{r['b_new_entities_degree_2plus']} | {r['c_largest_component_before']} -> {r['c_largest_component_after']} | "
                 f"{r['d_new_pairs']} | {r['d_new_pairs_2plus_pmids']} |")
    ts = tg["targets"]
    measured = [t for t in ts if "yield" in t]
    L += ["", f"**Target yields** (`registry/targets.json`, {len(ts)} targets, {len(measured)} with a yield, sorted by expected_rows; "
              f"{tg['fields']['expected_rows']}):", "",
          "| Target | Rows | Basis | n | Hits | rows_est | Open share | expected_rows | Sha | Blocked on |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for t in measured:
        v = t["yield"]
        L.append(f"| {t['target']} | {t['rows']} | {v['basis']} | {v['n']} | {v['hits']} | {v['rows_est']} | "
                 f"{nz(v['other_end_open_share'])} | {t['expected_rows']} | {v['sha']} | {t.get('blocked_on') or '-'} |")
    rc = next(t for t in ts if t["target"] == "R1_COVERAGE_DRUGS")
    v = rc["yield"]
    L += ["", f"- R1_COVERAGE_DRUGS: frame {rc['frame_at_audit']} drugs at the audit, {rc['rows']} now (left the store: "
              f"{', '.join(rc['frame_ids_left_store']) or 'none'}; sampled drugs that left {rc['sample_ids_left_store']}); rows_est "
              f"{v['rows_est']} at frame {v['rows_est_frame']}, 95% {v['rows_est_95']} (bootstrap {v['rows_est_95_bootstrap']}); "
              f"drugs with edges in the sample {v['drugs_with_edges_in_sample']} of {v['n']}, estimated {v['drugs_with_edges_est']} "
              f"(95% {v['drugs_with_edges_95']}); store drugs {rc['store_drugs']}, without R1 {rc['store_drugs_without_r1']}",
          f"- entries without a yield: {len(ts) - len(measured)} (unmeasured, not zero; rank order)"]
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
    return "# Mechanism Map RSI-4 — report\n\n" + blk


def main():
    text = render_report(block(rj(INPUTS[0]), rj(INPUTS[1]), rj(INPUTS[2])))
    if "--check" in sys.argv[1:]:
        ok = os.path.exists(REPORT) and open(REPORT, encoding="utf-8").read().replace("\r\n", "\n") == text
        print("rsi4_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi4_report: wrote", os.path.relpath(REPORT, ROOT))


if __name__ == "__main__":
    main()
