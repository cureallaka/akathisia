"""P3e metrics and the generated block of runs/P3E/REPORT.md (HANDOFF-2026-10-08d T6). Reads only tracked counts files
and the work net counts (counts only): runs/P3E (selection.json, extract/status.jsonl and run.json,
extractor-ledger.json, readout-candidates.json, readouts-v5-cleared.json, readout-review/run.json, r3-judging/items.jsonl
and run.json, s-audit.json, r3-diagnostic/summary.json, ledger.json), store/r3e (manifest, quarantine-counts, gate,
projection), store/r3d (gate, for the re-rendered statements' earlier outcomes), work/net-counts-p3e.json.

    py -B discovery/mechmap/tools/p3e_report.py [--check]   # runs/P3E/metrics.json + REPORT.md's generated block

Covers: selection, extraction, resolution and the readout review; store r3e (admitted by relation, level and state;
quarantine by reason; carry-over; the necessity and sufficiency statements); gate outcomes (carried over; new; re-rendered
with their store r3d and store r3e outcomes; by rule; NOT_CLEARED by problem code); cleared statements by level transition,
MULTI_READOUT and SUFFICIENCY/NECESSITY apart, with a population's or region's activity into a construct (a bare population
or region subject, read as its activity, and a population's own activity variable) and signalling into a population; the
Q2 inputs; the S audit (this run's, all audits); the diagnostic; requests; spend. No wall-clock time; REPORT.md prose
outside the block is hand-written.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3c_report as p3c  # noqa: E402
import r3_store as rs  # noqa: E402
import r3e_gate as reg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUNS = os.path.join(MM, "runs", "P3E")
STORE = os.path.join(MM, "store", "r3e")
STORE_R3D = os.path.join(MM, "store", "r3d")
OUT = os.path.join(RUNS, "metrics.json")
REPORT = os.path.join(RUNS, "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/p3e_report.py) -->", "<!-- END GENERATED -->"
INPUTS = ["discovery/mechmap/runs/P3E", "discovery/mechmap/store/r3e"]
LASTING = ("MONTHS_PLUS", "IRREVERSIBLE_REPORTED")
MULTI = "MULTI_READOUT"
NS_FLAGS = ("NECESSITY", "SUFFICIENCY")
POP_TRANSITIONS = ("L1>L3", "L2>L3")
rj, rl, cnt, kv = p3c.rj, p3c.rl, p3c.cnt, p3c.kv


def flags(r):
    return set(r.get("flags") or [])


def is_multi(r):
    return MULTI in flags(r)


def ns_flag(r):
    f = sorted(flags(r) & set(NS_FLAGS))
    return f[0] if f else None


def transition(r):
    return f"{rs.level_of(r['subject']['id'])}>{rs.level_of(r['object']['id'])}"


def activity_subject(r):
    """BARE when the subject is a bare population or region (read as its activity), VAR when it is a population's or
    region's own activity variable, else None."""
    sid = r["subject"]["id"]
    if reg.is_bare(sid):
        return "BARE"
    if sid.startswith("var:"):
        e, _p, m = rs.parse_var(sid)
        if reg.is_bare(e) and m in ("activity", "firing_rate"):
            return "VAR"
    return None


def run_status(sub):
    return (rj(os.path.join(RUNS, sub, "run.json")) or {}).get("status")


def selection():
    s = rj(os.path.join(RUNS, "selection.json"))
    if not s:
        return None
    st = rl(os.path.join(RUNS, "extract", "status.jsonl"))
    led = rj(os.path.join(RUNS, "extractor-ledger.json")) or {}
    keep = ("esearch", "ranks", "window", "ranks_1_to_125_in_p3c_qf", "n_p3a_dropped", "n_p3c_dropped", "kept",
            "routing_counts", "n_selected")
    return {"selection": {k: s[k] for k in keep},
            "extraction": {"status": (rj(os.path.join(RUNS, "extract", "run.json")) or {}).get("status"),
                           "papers_by_status": cnt(r["status"] for r in st),
                           "statements_raw": sum(r.get("statements_raw") or 0 for r in st),
                           "calls": led.get("calls"), "cost_usd_seat_prices": round(led.get("costUsd", 0), 4),
                           "openrouter_reported_usd": round(led.get("openrouter_cost_usd", 0), 4), "void_calls": led.get("void_calls")}}


def readouts():
    c = rj(os.path.join(RUNS, "readout-candidates.json"))
    t = rj(os.path.join(RUNS, "readouts-v5-cleared.json"))
    if not c and not t:
        return None
    out = {"candidates": (c or {}).get("counts"), "review_status": run_status("readout-review")}
    if t:
        out["table_v5"] = t["counts"]
        out["v5_rows"] = [{"phrase": r["phrase"], "construct": r["construct"], "direction": r["direction"]}
                          for r in t["table"] if r["source"] == "v5"]
        out["v5_multi"] = [{"phrase": m["phrase"], "constructs": [x["construct"] for x in m["constructs"]]}
                           for m in t["multi"] if any(x["source"] == "v5" for x in m["constructs"])]
    return out


def store():
    man, qc = rj(os.path.join(STORE, "manifest.json")), rj(os.path.join(STORE, "quarantine-counts.json"))
    if not man:
        return None
    keep = ("papers_selected_by_run", "papers_by_run_and_extraction_status", "statements_extracted", "admitted",
            "admitted_by_run", "quarantined", "dropped", "admitted_by_relation", "admitted_by_level", "admitted_by_state",
            "admitted_by_claim_type", "admitted_by_polarity", "chembl", "carry_over", "derived", "derived_by_place_rule",
            "place_part_copies", "multi_readout_copies", "readout_relation", "extracted_by_run", "dropped_by_run")
    return {"manifest": {k: man[k] for k in keep}, "quarantine_reasons": qc["quarantined"],
            "quarantine_by_run_and_reason": qc["quarantined_by_run_and_reason"], "quarantined_copies": qc["quarantined_copies"],
            "unmapped_readouts_by_cause": qc["unmapped_readouts_by_cause"],
            "unmapped_readouts_by_run_and_cause": qc["unmapped_readouts_by_run_and_cause"],
            "relation_quarantine_by_relation": qc["relation_quarantine_by_relation"],
            "resolution_mentions_by_kind_and_outcome": qc["mentions_by_kind_and_outcome"],
            "place_rules": qc["place_rules"], "split_parent_statements": qc["split_parent_statements"]}


def rule_of(g):
    return "J1_AND_S" if (g.get("verdicts") or [None, None])[1] == "FILTERED" else "J1_AND_J2"


def key(g):
    return g["outcome"] + (":" + g["reason"] if g.get("reason") else "")


def problem_codes(rows):
    return cnt(f"{s}:{p}" for g in rows if g["outcome"] == "NOT_CLEARED" for s, p in zip(("j1", "j2_or_s"), g.get("problems") or []))


def gate():
    rows = rl(os.path.join(STORE, "gate.jsonl"))
    if not rows:
        return None
    proj = {r["stmt_id"]: r for r in rl(os.path.join(STORE, "statements-b.jsonl"))}
    tracked = rl(os.path.join(RUNS, "r3-judging", "items.jsonl"))
    new = [g for g in rows if g["source"] == "P3E"]
    rr = [g for g in rows if g["source"] == "P3E_RERENDER"]
    out = {"judging_status": run_status("r3-judging"),
           "items_by_kind_and_group": cnt(f"{t['kind']}:{t['group']}" for t in tracked),
           "carried_over_by_source_and_outcome": cnt(f"{g['source']}:{key(g)}" for g in rows if g["source"] not in ("P3E", "P3E_RERENDER")),
           "new_by_outcome": cnt(key(g) for g in new),
           "new_cleared_by_rule": cnt(rule_of(g) for g in new if g["outcome"] == "CLEARED"),
           "new_not_cleared_problem_codes": problem_codes(new),
           "new_by_activity_rendering_and_outcome": cnt(f"{reg.shows_activity(proj[g['stmt_id']])}:{key(g)}" for g in new),
           "rerendered": len(rr),
           "rerendered_r3d_to_r3e_outcome": cnt(f"{g['r3d_outcome']}>{key(g)}" for g in rr),
           "rerendered_by_r3d_source": cnt(g["r3d_source"] for g in rr),
           "rerendered_cleared_by_rule": cnt(rule_of(g) for g in rr if g["outcome"] == "CLEARED"),
           "rerendered_not_cleared_problem_codes": problem_codes(rr),
           "rerendered_r3d_problem_codes": cnt(f"{s}:{p}" for g in rr for s, p in zip(("j1", "j2_or_s"), g.get("r3d_problems") or []))}
    cl = [proj[g["stmt_id"]] for g in rows if g["outcome"] == "CLEARED" and g["stmt_id"] in proj]
    newly = {g["stmt_id"] for g in new + rr if g["outcome"] == "CLEARED"}
    new_cl = [r for r in cl if r["stmt_id"] in newly]
    plain = [r for r in cl if not is_multi(r) and not ns_flag(r)]
    out["cleared_total"] = len(cl)
    out["cleared_new_in_p3e"] = len(new_cl)
    out["cleared_new_by_source"] = cnt(g["source"] for g in new + rr if g["outcome"] == "CLEARED")
    out["cleared_by_level"] = cnt(rs.stmt_level(r) for r in cl)
    out["cleared_by_state"] = cnt(r["system_state"]["state"] for r in cl)
    out["cleared_by_relation"] = cnt(r["relation"] for r in cl)
    tr_all = cnt(transition(r) for r in plain)
    tr_new = cnt(transition(r) for r in new_cl if not is_multi(r) and not ns_flag(r))
    out["cleared_by_level_transition"] = {t: tr_all.get(t, 0) for t in p3c.TRANSITIONS + POP_TRANSITIONS}
    out["cleared_new_by_level_transition"] = {t: tr_new.get(t, 0) for t in p3c.TRANSITIONS + POP_TRANSITIONS}
    out["cleared_by_any_transition"] = tr_all
    out["cleared_multi_readout_by_level_transition"] = cnt(transition(r) for r in cl if is_multi(r) and not ns_flag(r))
    out["cleared_ns_by_flag_and_transition"] = cnt(f"{ns_flag(r)}:{transition(r)}" + (":MULTI" if is_multi(r) else "") for r in cl if ns_flag(r))
    act = [r for r in cl if activity_subject(r) and r["object"]["id"].startswith("construct:")]
    out["activity_to_construct"] = {
        "cleared": len(act), "cleared_new_in_p3e": sum(1 for r in act if r["stmt_id"] in newly),
        "by_subject_form": cnt(activity_subject(r) for r in act),
        "by_kind": cnt(("MULTI_READOUT" if is_multi(r) else "") + ("+" if is_multi(r) and ns_flag(r) else "") + (ns_flag(r) or "")
                       or "PLAIN" for r in act),
        "by_subject_level": cnt(rs.level_of(r["subject"]["id"]) for r in act),
        "by_construct": cnt(r["object"]["id"] for r in act),
        "admitted": sum(1 for r in proj.values() if activity_subject(r) and r["object"]["id"].startswith("construct:")),
        "admitted_by_outcome": cnt(key(g) for g in rows if g["stmt_id"] in proj and activity_subject(proj[g["stmt_id"]])
                                   and proj[g["stmt_id"]]["object"]["id"].startswith("construct:"))}
    sig = [r for r in cl if transition(r) in POP_TRANSITIONS]
    out["signalling_to_population"] = {"cleared": len(sig), "by_transition": cnt(transition(r) for r in sig),
                                       "cleared_new_in_p3e": sum(1 for r in sig if r["stmt_id"] in newly)}
    single = [r for r in cl if not is_multi(r)]
    by_c = cnt(e for r in single for e in (r["subject"]["id"], r["object"]["id"]) if e.startswith("construct:"))
    out["cleared_by_construct"] = by_c
    out["cleared_multi_readout_by_construct"] = cnt(r["object"]["id"] for r in cl if is_multi(r))
    out["constructs_with_nothing_cleared"] = [c for c in p3c.CONSTRUCTS if c not in by_c]
    ad = [r for r in cl if r["relation"] in ("ADAPTS_UP", "ADAPTS_DOWN")]
    out["q2_inputs"] = {"cleared_adapts": cnt(r["relation"] for r in ad),
                        "cleared_adapts_by_reversal": cnt(r["timescale"]["reversal"] for r in ad),
                        "cleared_by_reversal": cnt(r["timescale"]["reversal"] for r in cl),
                        "cleared_by_withdrawal_state": cnt(r["system_state"]["state"] for r in cl if r["system_state"]["state"] in p3c.WITHDRAWAL),
                        "cleared_adapted_state": sum(1 for r in cl if r["system_state"]["state"] == "ADAPTED")}
    lasting = [r for r in cl if r["timescale"]["reversal"] in LASTING]
    out["lasting"] = {"cleared": len(lasting), "by_relation_and_level": cnt(f"{r['relation']}:{rs.stmt_level(r)}" for r in lasting),
                      "new_in_p3e": sum(1 for r in lasting if r["stmt_id"] in newly)}
    return out


def spend():
    led = rj(os.path.join(RUNS, "ledger.json"))
    ext = rj(os.path.join(RUNS, "extractor-ledger.json"))
    if not led and not ext:
        return None
    out = {}
    for ph, p in sorted(((led or {}).get("phases") or {}).items()):
        out[ph] = {"calls": p["calls"], "cost_usd_seat_prices": round(p["costUsd"], 4),
                   "openrouter_reported_usd": round(p.get("openrouter_cost_usd", 0), 4), "void_calls": p.get("void_calls", 0),
                   "by_seat": {k: {"calls": x["calls"], "cost_usd": round(x["costUsd"], 4)} for k, x in sorted(p["by_seat"].items())}}
    panels = round(sum(p["costUsd"] for p in ((led or {}).get("phases") or {}).values()), 4)
    extraction = round((ext or {}).get("costUsd", 0), 4)
    return {"phases": out, "panels_total_usd": panels, "extraction_usd": extraction, "total_usd": round(panels + extraction, 4)}


def producing_commit():
    r = subprocess.run(["git", "log", "-1", "--format=%H", "--", *INPUTS], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or None


def metrics():
    nc = rj(os.path.join(MM, "work", "net-counts-p3e.json"))
    return {"schema": "mechmap/p3e/metrics/v1", "producing_commit": producing_commit(), "selection": selection(),
            "readouts": readouts(), "store_r3e": store(), "gate": gate(), "s_audit": rj(os.path.join(RUNS, "s-audit.json")),
            "diagnostic": rj(os.path.join(RUNS, "r3-diagnostic", "summary.json")),
            "requests_per_host": dict(sorted(nc["requests"].items())) if nc else None, "spend": spend()}


def block(m):
    L = [BEGIN, ""]
    s = m["selection"]
    if s:
        x, e = s["selection"], s["extraction"]
        L += [f"Selection: QF_cell_to_circuit esearch " + kv(x["esearch"]) + f"; ranks {x['ranks'][0]}-{x['ranks'][1]} ({x['window']}); "
              f"dropped as read by P3a {x['n_p3a_dropped']}, by P3c {x['n_p3c_dropped']}; kept {x['kept']}, routed " + kv(x["routing_counts"])
              + f"; selected {x['n_selected']}. Today's ranks 1-125 that are P3c's QF PMIDs: {x['ranks_1_to_125_in_p3c_qf']}.",
              "", f"Extraction ({e['status']}): papers " + kv(e["papers_by_status"]) + f"; statements as extracted {e['statements_raw']}; "
              f"{e['calls']} calls, ${e['cost_usd_seat_prices']} at seat prices (box E5 cap $7), void {e['void_calls']}."]
    st = m["store_r3e"]
    if st:
        L += ["", "Resolution (mentions by kind and outcome, all runs): " + kv(st["resolution_mentions_by_kind_and_outcome"]) + "."]
    r = m["readouts"]
    if r:
        L += ["", f"Readout candidates (P3e): " + kv(r["candidates"]) + f". Readout review v5 ({r['review_status']}): "
              + kv({k: (r.get("table_v5") or {}).get(k) for k in ("v5_items", "v5_item_states", "v5_pairs_entered", "v5_rows", "v5_multi_phrases",
                                                                "j2_calls", "s_calls")}) + "."]
        if r.get("v5_rows") or r.get("v5_multi"):
            L += ["", "| Table v5 new phrase | construct(s) | direction |", "|---|---|---|"]
            for x in r.get("v5_rows") or []:
                L.append(f"| {p3c.esc(x['phrase'])} | {x['construct'].split(':', 1)[1]} | {x['direction']} |")
            for x in r.get("v5_multi") or []:
                L.append(f"| {p3c.esc(x['phrase'])} | {', '.join(y.split(':', 1)[1] for y in x['constructs'])} | MULTI_READOUT |")
    if st:
        mf = st["manifest"]
        L += ["", f"Store r3e: {mf['statements_extracted']} extracted (by run " + kv(mf["extracted_by_run"]) + "), dropped " + kv(mf["dropped"])
              + f", {mf['quarantined']} quarantined ({st['quarantined_copies']} of them place parts or construct copies), {mf['admitted']} admitted "
              "(by run " + kv(mf["admitted_by_run"]) + f"); derived {mf['derived']} (place parts {mf['place_part_copies']}, MULTI_READOUT copies "
              f"{mf['multi_readout_copies']}).",
              "", "Carry-over of store r3d: " + kv(mf["carry_over"]) + ".",
              "", "Necessity and sufficiency statements admitted: " + kv(mf["readout_relation"]) + ".",
              "", "Quarantine reasons: " + kv(st["quarantine_reasons"]) + "; unmapped readouts by run and cause: "
              + kv(st["unmapped_readouts_by_run_and_cause"]) + "; relation quarantine by relation: " + kv(st["relation_quarantine_by_relation"]) + ".",
              "", "Admitted by relation: " + kv(mf["admitted_by_relation"]) + ".",
              "", "Admitted by level: " + kv(mf["admitted_by_level"]) + "; by state: " + kv(mf["admitted_by_state"]) + "."]
    g = m["gate"]
    if g:
        a, sg = g["activity_to_construct"], g["signalling_to_population"]
        L += ["", f"Gate ({g['judging_status']}): items by kind and group " + kv(g["items_by_kind_and_group"]) + ". Carried over: "
              + kv(g["carried_over_by_source_and_outcome"]) + ". New: " + kv(g["new_by_outcome"]) + "; CLEARED by rule "
              + kv(g["new_cleared_by_rule"]) + "; NOT_CLEARED problem codes " + kv(g["new_not_cleared_problem_codes"])
              + "; by activity rendering and outcome " + kv(g["new_by_activity_rendering_and_outcome"]) + ".",
              "", f"Re-rendered ({g['rerendered']}): store r3d > store r3e outcome " + kv(g["rerendered_r3d_to_r3e_outcome"]) + "; by store r3d source "
              + kv(g["rerendered_by_r3d_source"]) + "; CLEARED by rule " + kv(g["rerendered_cleared_by_rule"]) + "; NOT_CLEARED problem codes now "
              + kv(g["rerendered_not_cleared_problem_codes"]) + ", in store r3d " + kv(g["rerendered_r3d_problem_codes"]) + ".",
              "", f"CLEARED: {g['cleared_total']} (newly in P3e {g['cleared_new_in_p3e']}, by source " + kv(g["cleared_new_by_source"]) + "); by level "
              + kv(g["cleared_by_level"]) + "; by state " + kv(g["cleared_by_state"]) + "; by relation " + kv(g["cleared_by_relation"]) + ".",
              "", "CLEARED, MULTI_READOUT and SUFFICIENCY/NECESSITY apart, by level transition (all; newly in P3e): "
              + kv(g["cleared_by_level_transition"]) + "; " + kv(g["cleared_new_by_level_transition"]) + ". MULTI_READOUT copies by transition: "
              + kv(g["cleared_multi_readout_by_level_transition"]) + ". SUFFICIENCY/NECESSITY by flag and transition: "
              + kv(g["cleared_ns_by_flag_and_transition"]) + ".",
              "", f"A population's or region's activity into a construct: CLEARED {a['cleared']} (newly in P3e {a['cleared_new_in_p3e']}); by subject "
              "form " + kv(a["by_subject_form"]) + "; by kind " + kv(a["by_kind"]) + "; by construct " + kv(a["by_construct"])
              + f"; admitted {a['admitted']}, by outcome " + kv(a["admitted_by_outcome"]) + ".",
              "", f"Signalling into a population (L1>L3, L2>L3): CLEARED {sg['cleared']} (newly in P3e {sg['cleared_new_in_p3e']}); "
              + kv(sg["by_transition"]) + ".",
              "", "CLEARED by construct, MULTI_READOUT apart: " + kv(g["cleared_by_construct"]) + "; MULTI_READOUT copies by construct "
              + kv(g["cleared_multi_readout_by_construct"]) + "; constructs with nothing cleared: " + (", ".join(g["constructs_with_nothing_cleared"]) or "none") + ".",
              "", "Q2 inputs: cleared ADAPTS " + kv(g["q2_inputs"]["cleared_adapts"]) + ", by reversal " + kv(g["q2_inputs"]["cleared_adapts_by_reversal"])
              + "; all cleared by reversal " + kv(g["q2_inputs"]["cleared_by_reversal"]) + "; by withdrawal state "
              + kv(g["q2_inputs"]["cleared_by_withdrawal_state"]) + f"; ADAPTED-state {g['q2_inputs']['cleared_adapted_state']}. Lasting cleared "
              f"{g['lasting']['cleared']} (newly in P3e {g['lasting']['new_in_p3e']}), by relation and level " + kv(g["lasting"]["by_relation_and_level"]) + "."]
    sa = m["s_audit"]
    if sa:
        al = sa["all_audits"]
        L += ["", "S audit (clears nothing), this run: drawn " + kv(sa["drawn"]) + ", by source " + kv(sa["drawn_by_source"])
              + f"; S answered {sa['s_answered']}, abstained {sa['s_abstained']}; S vs J2 three verdicts " + kv(sa["s_j2_three_verdicts"])
              + "; S vs J1 three verdicts " + kv(sa["s_j1_three_verdicts"]) + f"; of {sa['j2_non_supports_judged_by_s']} J2 non-supports S found "
              f"{sa['j2_non_supports_s_supported']} SUPPORTED.",
              "", f"S audit, all audits ({', '.join(al['runs'])}): S answered {al['s_answered']}; S vs J2 three verdicts " + kv(al["s_j2_three_verdicts"])
              + "; SUPPORTED or not " + kv(al["s_j2_supported_or_not"]) + "; S vs J1 three verdicts " + kv(al["s_j1_three_verdicts"])
              + f"; of {al['j2_non_supports_judged_by_s']} J2 non-supports S found {al['j2_non_supports_s_supported']} SUPPORTED."]
    d = m["diagnostic"]
    if d:
        L += ["", "| R3e diagnostic type | drawn | judged | not cleared | fraction |", "|---|---|---|---|---|"]
        for t_, v in d["per_type"].items():
            L.append(f"| {t_} | {v['drawn']} | {v['judged']} | {v['not_cleared']} | {v['fraction_not_cleared']} |")
    L += ["", "P3e requests per host: " + (kv(m["requests_per_host"]) if m["requests_per_host"] else "none") + "."]
    sp = m["spend"]
    if sp:
        for ph, v in sp["phases"].items():
            L += ["", f"Spend ({ph}, seat prices): ${v['cost_usd_seat_prices']} over {v['calls']} calls; "
                  + ", ".join(f"{k} ${x['cost_usd']} ({x['calls']})" for k, x in v["by_seat"].items()) + "."]
        L += ["", f"Spend, P3e: extraction ${sp['extraction_usd']} (box E5 cap $7); panels ${sp['panels_total_usd']} (box A10 cap $9); "
              f"total ${sp['total_usd']}."]
    L += ["", END]
    return "\n".join(L) + "\n"


def render_report(m):
    blk = block(m)
    if os.path.exists(REPORT):
        with open(REPORT, encoding="utf-8") as f:
            cur = f.read().replace("\r\n", "\n")
        if BEGIN in cur and END in cur:
            pre = cur.split(BEGIN)[0]
            post = cur.split(END, 1)[1].lstrip("\n")
            return pre + blk + ("\n" + post if post else "")
        return cur.rstrip("\n") + "\n\n" + blk
    return "# Mechanism Map P3e — report\n\n" + blk


def main():
    a = sys.argv[1:]
    m = metrics()
    files = [(OUT, p3c.jtext(m)), (REPORT, render_report(m))]
    if "--check" in a:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in files)
        print("p3e_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in files:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print("metrics", json.dumps({k: (v is not None) for k, v in m.items() if k not in ("schema", "producing_commit")}))


if __name__ == "__main__":
    main()
