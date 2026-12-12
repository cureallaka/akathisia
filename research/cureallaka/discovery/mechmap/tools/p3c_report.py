"""P3c metrics and the generated block of runs/P3C/REPORT.md (HANDOFF-2026-10-07b T6). No model call.

    py -B discovery/mechmap/tools/p3c_report.py [--check]

Metrics, every number from a tracked JSON artifact (and the live request counts in work/net-counts-p3c.json): the
selection (runs/P3C/selection.json); the extraction (runs/P3C/extract/, extractor-ledger.json, and store r3c's counts
by run); resolution by kind, lookup and unresolved class (store/r3c/quarantine-counts.json census, by run), the name
fixes; the readout review v3 (readout-candidates.json, readouts-v3-cleared.json); store r3c (manifest: admitted by
relation, level, state and run; quarantine by reason; carry-over); gate outcomes (store/r3c/gate.jsonl: carried over;
new CLEARED by J1 and J2 or by J1 and S; NOT_CLEARED by problem code; NOT_JUDGED; the twelve); the Q2 inputs (cleared
adaptations by reversal, cleared statements by withdrawal state); cleared statements by level transition and by
construct; the S audit (runs/P3C/s-audit.json); the diagnostic (runs/P3C/r3-diagnostic/summary.json); requests per
host; spend per seat phase (runs/P3C/ledger.json) and for the extractor. No wall-clock time; REPORT.md prose outside the
block is hand-written.
"""
import collections
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r3_store as rs  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUNS = os.path.join(MM, "runs", "P3C")
STORE = os.path.join(MM, "store", "r3c")
OUT = os.path.join(RUNS, "metrics.json")
REPORT = os.path.join(RUNS, "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/p3c_report.py) -->", "<!-- END GENERATED -->"
INPUTS = ["discovery/mechmap/runs/P3C", "discovery/mechmap/store/r3c"]
CONSTRUCTS = ["construct:locomotor-hyperactivity", "construct:drug-induced-parkinsonism", "construct:orofacial-dyskinesia",
              "construct:repetitive-motor-output", "construct:aversive-internal-state", "construct:failed-motor-suppression",
              "construct:anxiety-like-arousal"]
WITHDRAWAL = ("EARLY_WITHDRAWAL", "LATE_WITHDRAWAL")
TRANSITIONS = ("L2>L3", "L3>L3", "L3>L4", "L4>L4", "L3>L6", "L4>L6")


def rj(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def rl(p):
    return rs.read_jsonl(p) if os.path.exists(p) else []


def cnt(it):
    return dict(sorted(collections.Counter(it).items()))


def selection():
    d = rj(os.path.join(RUNS, "selection.json"))
    if not d:
        return None
    return {"queries": {q: {k: v[k] for k in ("cap", "esearch_count", "returned", "n_p3a_dropped", "kept", "routing")}
                        | {"duplicates_dropped": len(v["duplicates_dropped"])} for q, v in d["queries"].items()},
            "p3a_dropped_total": d["p3a_dropped_total"], "duplicates_dropped_total": d["duplicates_dropped_total"],
            "routing_counts": d["routing_counts"], "total_kept": d["total_kept"], "n_selected": d["n_selected"]}


def extraction():
    st = rl(os.path.join(RUNS, "extract", "status.jsonl"))
    if not st:
        return None
    led = rj(os.path.join(RUNS, "extractor-ledger.json")) or {}
    run = rj(os.path.join(RUNS, "extract", "run.json")) or {}
    qc = rj(os.path.join(STORE, "quarantine-counts.json")) or {}
    return {"papers": len(st), "by_status": cnt(r["status"] for r in st), "run_status": run.get("status"),
            "statements_raw": sum(r.get("statements_raw") or 0 for r in st),
            "extracted_by_run": qc.get("extracted_by_run"), "dropped_by_run": qc.get("dropped_by_run"),
            "calls": led.get("calls"), "cost_usd": round(led.get("costUsd", 0), 4),
            "openrouter_reported_usd": round(led.get("openrouter_cost_usd", 0), 4), "void_calls": led.get("void_calls")}


def resolution():
    qc = rj(os.path.join(STORE, "quarantine-counts.json"))
    if not qc:
        return None
    keep = ("mentions", "v1_unresolved_looked_up", "newly_resolved_by_kind_and_lookup", "newly_ambiguous_by_kind",
            "still_unresolved_by_kind_and_class")
    out = {run: {k: c[k] for k in keep} for run, c in (qc.get("census_by_run") or {}).items()}
    out["name_fixes"] = qc.get("name_fixes")
    out["lookup_failed_by_run"] = {run: sum(n for k, n in c["still_unresolved_by_kind_and_class"].items() if k.endswith(":LOOKUP_FAILED"))
                                   for run, c in (qc.get("census_by_run") or {}).items()}
    return out


def readouts():
    c = rj(os.path.join(RUNS, "readout-candidates.json"))
    cl = rj(os.path.join(RUNS, "readouts-v3-cleared.json"))
    v = rl(os.path.join(RUNS, "readout-review", "verdicts.jsonl"))
    if not c:
        return None
    out = {"candidates": c["counts"]}
    if cl:
        out["review"] = cl["counts"]
        out["removed_v2_pairs"] = len(cl.get("removed_v2_pairs") or [])
        out["calls"] = {"j1": sum(1 for x in v if x.get("j1")), "j2": sum(1 for x in v if x.get("j2")),
                        "s": sum(1 for x in v if x.get("s")), "j2_filtered": sum(1 for x in v if (x.get("j2") or {}).get("filtered"))}
        st = rj(os.path.join(RUNS, "readout-review", "run.json")) or {}
        out["run_status"] = st.get("status")
    return out


def store():
    man, qc = rj(os.path.join(STORE, "manifest.json")), rj(os.path.join(STORE, "quarantine-counts.json"))
    if not man:
        return None
    keep = ("papers_selected_by_run", "statements_extracted", "admitted", "admitted_by_run", "quarantined", "dropped",
            "admitted_by_relation", "admitted_by_level", "admitted_by_state", "admitted_by_claim_type", "admitted_by_polarity",
            "chembl", "carry_over")
    return {"manifest": {k: man[k] for k in keep}, "quarantine_reasons": qc["quarantined"],
            "quarantine_by_run_and_reason": qc["quarantined_by_run_and_reason"],
            "unmapped_readouts_by_cause": qc["unmapped_readouts_by_cause"]}


def transition(r):
    a, b = rs.level_of(r["subject"]["id"]), rs.level_of(r["object"]["id"])
    return f"{a}>{b}"


def gate():
    rows = rl(os.path.join(STORE, "gate.jsonl"))
    if not rows:
        return None
    proj = {r["stmt_id"]: r for r in rl(os.path.join(STORE, "statements-b.jsonl"))}
    key = lambda g: g["outcome"] + (":" + g["reason"] if g.get("reason") else "")  # noqa: E731
    out = {"by_source_and_outcome": cnt(f"{g['source']}:{key(g)}" for g in rows)}
    new = [g for g in rows if g["source"] == "P3C"]
    out["new_cleared_by_rule"] = cnt("J1_AND_S" if (g.get("verdicts") or [None, None])[1] == "FILTERED" else "J1_AND_J2"
                                     for g in new if g["outcome"] == "CLEARED")
    out["new_not_cleared_problem_codes"] = cnt(f"{s}:{p}" for g in new if g["outcome"] == "NOT_CLEARED"
                                               for s, p in zip(("j1", "j2_or_s"), g.get("problems") or []))
    tw = [g for g in rows if g["source"] == "P3C_RERENDER"]
    out["twelve"] = {"items": len(tw), "outcomes": cnt(key(g) for g in tw),
                     "p3b_to_p3c": cnt(f"{g['p3b_outcome']}>{key(g)}" for g in tw),
                     "cleared_by_rule": cnt("J1_AND_S" if (g.get("verdicts") or [None, None])[1] == "FILTERED" else "J1_AND_J2"
                                            for g in tw if g["outcome"] == "CLEARED")}
    cl = [proj[g["stmt_id"]] for g in rows if g["outcome"] == "CLEARED" and g["stmt_id"] in proj]
    new_cl = [proj[g["stmt_id"]] for g in new if g["outcome"] == "CLEARED" and g["stmt_id"] in proj]
    out["cleared_total"] = len(cl)
    out["cleared_new_in_p3c"] = len(new_cl)
    out["cleared_by_level"] = cnt(rs.stmt_level(r) for r in cl)
    out["cleared_by_state"] = cnt(r["system_state"]["state"] for r in cl)
    out["cleared_by_relation"] = cnt(r["relation"] for r in cl)
    by_c = cnt(e for r in cl for e in (r["subject"]["id"], r["object"]["id"]) if e.startswith("construct:"))
    out["cleared_by_construct"] = by_c
    out["constructs_with_nothing_cleared"] = [c for c in CONSTRUCTS if c not in by_c]
    tr_all, tr_new = cnt(transition(r) for r in cl), cnt(transition(r) for r in new_cl)
    out["cleared_by_level_transition"] = {t: tr_all.get(t, 0) for t in TRANSITIONS}
    out["cleared_new_by_level_transition"] = {t: tr_new.get(t, 0) for t in TRANSITIONS}
    out["cleared_by_any_transition"] = tr_all
    ad = [r for r in cl if r["relation"] in ("ADAPTS_UP", "ADAPTS_DOWN")]
    out["q2_inputs"] = {"cleared_adapts": cnt(r["relation"] for r in ad),
                        "cleared_adapts_by_reversal": cnt(r["timescale"]["reversal"] for r in ad),
                        "cleared_by_reversal": cnt(r["timescale"]["reversal"] for r in cl),
                        "cleared_withdrawal_state": cnt(r["system_state"]["state"] for r in cl if r["system_state"]["state"] in WITHDRAWAL),
                        "cleared_adapted_state": sum(1 for r in cl if r["system_state"]["state"] == "ADAPTED")}
    return out


def spend():
    led = rj(os.path.join(RUNS, "ledger.json"))
    if not led:
        return None
    out = {}
    for ph, p in sorted(led["phases"].items()):
        out[ph] = {"calls": p["calls"], "cost_usd_seat_prices": round(p["costUsd"], 4),
                   "openrouter_reported_usd": round(p.get("openrouter_cost_usd", 0), 4), "void_calls": p.get("void_calls", 0),
                   "by_seat": {k: {"calls": x["calls"], "cost_usd": round(x["costUsd"], 4)} for k, x in sorted(p["by_seat"].items())}}
    return {"phases": out, "total_usd": round(sum(p["costUsd"] for p in led["phases"].values()), 4)}


def producing_commit():
    r = subprocess.run(["git", "log", "-1", "--format=%H", "--", *INPUTS], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or None


def metrics():
    nc = rj(os.path.join(MM, "work", "net-counts-p3c.json"))
    sa = rj(os.path.join(RUNS, "s-audit.json"))
    dg = rj(os.path.join(RUNS, "r3-diagnostic", "summary.json"))
    return {"schema": "mechmap/p3c/metrics/v1", "producing_commit": producing_commit(), "selection": selection(),
            "extraction": extraction(), "resolution": resolution(), "readouts": readouts(), "store_r3c": store(),
            "gate": gate(), "s_audit": sa, "diagnostic": dg,
            "requests_per_host": dict(sorted(nc["requests"].items())) if nc else None, "spend": spend()}


def esc(s):
    return str(s).replace("|", "\\|")


def kv(d):
    return esc(", ".join(f"{k} {json.dumps(v, sort_keys=True)}" for k, v in (d or {}).items())) or "none"


def block(m):
    L = [BEGIN, ""]
    s = m["selection"]
    if s:
        L += ["| Query | esearch count | returned | read by P3a | duplicate | kept | routing |", "|---|---|---|---|---|---|---|"]
        for q, v in s["queries"].items():
            L.append(f"| {q} | {v['esearch_count']} | {v['returned']} | {v['n_p3a_dropped']} | {v['duplicates_dropped']} | {v['kept']} | {kv(v['routing'])} |")
        L += ["", f"Selected for extraction: {s['n_selected']} of {s['total_kept']} kept; routing " + kv(s["routing_counts"]) + "."]
    e = m["extraction"]
    if e:
        L += ["", f"Extraction: {e['papers']} papers, " + kv(e["by_status"]) + f"; run {e['run_status']}; {e['statements_raw']} statements "
              f"returned; extracted by run " + kv(e["extracted_by_run"]) + "; dropped by run " + kv(e["dropped_by_run"])
              + f"; {e['calls']} calls, ${e['cost_usd']} at seat prices (OpenRouter reported ${e['openrouter_reported_usd']}), "
              f"{e['void_calls']} void."]
    r = m["resolution"]
    if r:
        for run in ("P3A", "P3C"):
            if run in r:
                c = r[run]
                L += ["", f"Resolution, {run} mentions: {c['mentions']} distinct, {c['v1_unresolved_looked_up']} looked up after v1; newly "
                      "resolved " + kv(c["newly_resolved_by_kind_and_lookup"]) + "; newly ambiguous " + kv(c["newly_ambiguous_by_kind"])
                      + "; still unresolved " + kv(c["still_unresolved_by_kind_and_class"]) + "."]
        L += ["", "Name fixes (entities): " + kv(r["name_fixes"]) + "; LOOKUP_FAILED mentions by run " + kv(r["lookup_failed_by_run"]) + "."]
    rd = m["readouts"]
    if rd:
        L += ["", "Readout candidates: " + kv(rd["candidates"]) + "."]
        if rd.get("review"):
            v = rd["review"]
            L += ["", f"Readout review v3 ({rd.get('run_status')}): items " + kv(v["item_states"]) + f"; v3 pairs entered {v['v3_pairs_entered']}, "
                  "by construct and direction " + kv(v["entered_by_construct_and_direction"]) + f"; AMBIGUOUS phrases {v['ambiguous_phrases']} "
                  f"({v['ambiguous_phrases_new_in_v3']} with a v3 entry); v2 pairs removed {rd['removed_v2_pairs']}; calls " + kv(rd["calls"]) + "."]
    st = m["store_r3c"]
    if st:
        mf = st["manifest"]
        L += ["", f"Store r3c: papers by run " + kv(mf["papers_selected_by_run"]) + f"; {mf['statements_extracted']} extracted, dropped "
              + kv(mf["dropped"]) + f", {mf['quarantined']} quarantined, {mf['admitted']} admitted (by run " + kv(mf["admitted_by_run"]) + ").",
              "", "Carry-over of store r3b: " + kv(mf["carry_over"]) + ".",
              "", "Quarantine reasons: " + kv(st["quarantine_reasons"]) + "; unmapped readouts by cause: " + kv(st["unmapped_readouts_by_cause"]) + ".",
              "", "Admitted by relation: " + kv(mf["admitted_by_relation"]) + ".",
              "", "Admitted by level: " + kv(mf["admitted_by_level"]) + "; by state: " + kv(mf["admitted_by_state"])
              + "; by claim type: " + kv(mf["admitted_by_claim_type"]) + "; by polarity: " + kv(mf["admitted_by_polarity"]) + "."]
    g = m["gate"]
    if g:
        L += ["", "Gate outcomes (source:outcome): " + kv(g["by_source_and_outcome"]) + ".",
              "", "New CLEARED by rule: " + kv(g["new_cleared_by_rule"]) + "; new NOT_CLEARED problem codes: " + kv(g["new_not_cleared_problem_codes"]) + ".",
              "", f"The twelve re-rendered items: {g['twelve']['items']}; P3b outcome > P3c outcome " + kv(g["twelve"]["p3b_to_p3c"]) + ".",
              "", f"CLEARED: {g['cleared_total']} (new in P3c {g['cleared_new_in_p3c']}); by level " + kv(g["cleared_by_level"])
              + "; by state " + kv(g["cleared_by_state"]) + "; by relation " + kv(g["cleared_by_relation"]) + ".",
              "", "CLEARED by level transition (all; new in P3c): " + kv(g["cleared_by_level_transition"]) + "; "
              + kv(g["cleared_new_by_level_transition"]) + ".",
              "", "CLEARED by construct: " + kv(g["cleared_by_construct"]) + "; constructs with nothing cleared: "
              + (", ".join(g["constructs_with_nothing_cleared"]) or "none") + ".",
              "", "Q2 inputs: cleared ADAPTS " + kv(g["q2_inputs"]["cleared_adapts"]) + ", by reversal " + kv(g["q2_inputs"]["cleared_adapts_by_reversal"])
              + "; all cleared by reversal " + kv(g["q2_inputs"]["cleared_by_reversal"]) + "; cleared withdrawal-state "
              + kv(g["q2_inputs"]["cleared_withdrawal_state"]) + f"; cleared ADAPTED-state {g['q2_inputs']['cleared_adapted_state']}."]
    sa = m["s_audit"]
    if sa:
        L += ["", "S audit (clears nothing): drawn " + kv(sa["drawn"]) + f"; S answered {sa['s_answered']}, abstained {sa['s_abstained']}; "
              "S vs J2, SUPPORTED or not " + kv(sa["s_j2_supported_or_not"]) + "; three verdicts " + kv(sa["s_j2_three_verdicts"])
              + "; S vs J1, SUPPORTED or not " + kv(sa["s_j1_supported_or_not"]) + f"; of {sa['j2_non_supports_judged_by_s']} J2 non-supports S found "
              f"{sa['j2_non_supports_s_supported']} SUPPORTED, J1 and S both {sa['j2_non_supports_j1_and_s_supported']}."]
    d = m["diagnostic"]
    if d:
        L += ["", "| R3c diagnostic type | drawn | judged | not cleared | fraction |", "|---|---|---|---|---|"]
        for t_, v in d["per_type"].items():
            L.append(f"| {t_} | {v['drawn']} | {v['judged']} | {v['not_cleared']} | {v['fraction_not_cleared']} |")
    L += ["", "P3c requests per host: " + (kv(m["requests_per_host"]) if m["requests_per_host"] else "—") + "."]
    sp = m["spend"]
    if sp:
        for ph, v in sp["phases"].items():
            L += ["", f"Spend ({ph}, seat prices): ${v['cost_usd_seat_prices']} over {v['calls']} calls; "
                  + ", ".join(f"{k} ${x['cost_usd']} ({x['calls']})" for k, x in v["by_seat"].items()) + "."]
        L += ["", f"Spend, P3c panels total: ${sp['total_usd']}."]
    if e:
        L += ["", f"Spend, P3c extractor: ${e['cost_usd']}."]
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
    return "# Mechanism Map P3c — report\n\n" + blk


def jtext(o):
    return json.dumps(o, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main():
    a = sys.argv[1:]
    m = metrics()
    files = [(OUT, jtext(m)), (REPORT, render_report(m))]
    if "--check" in a:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in files)
        print("p3c_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in files:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print("metrics", json.dumps({k: (v is not None) for k, v in m.items() if k not in ("schema", "producing_commit")}))


if __name__ == "__main__":
    main()
