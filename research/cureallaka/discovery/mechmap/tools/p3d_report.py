"""P3d metrics and the generated block of runs/P3D/REPORT.md (HANDOFF-2026-10-08 T5). Reads only tracked counts files
and the work net counts (counts only): store/r3d (manifest, quarantine-counts, gate, projection), runs/P3D
(readouts-v4-cleared.json, readout-review/run.json, r3-judging/run.json, s-audit.json, r3-diagnostic/summary.json,
ledger.json), work/net-counts-p3d.json.

    py -B discovery/mechmap/tools/p3d_report.py [--check]   # runs/P3D/metrics.json + REPORT.md's generated block

Covers: the place rules' hits; table v4 (multi-construct phrases and their constructs); store r3d (admitted by relation,
level and state; quarantine by reason; carry-over); gate outcomes (carried over; new CLEARED by J1 and J2 and by J1 and
S; NOT_CLEARED by problem code; NOT_JUDGED); the Q2 inputs and the lasting statements (reversal MONTHS_PLUS or
IRREVERSIBLE_REPORTED) by relation and level; cleared statements by level transition and by construct, MULTI_READOUT
apart; the S audit (this run's, all audits); the diagnostic; requests; spend per seat. No wall-clock time; REPORT.md
prose outside the block is hand-written.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3c_report as p3c  # noqa: E402
import r3_store as rs  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUNS = os.path.join(MM, "runs", "P3D")
STORE = os.path.join(MM, "store", "r3d")
OUT = os.path.join(RUNS, "metrics.json")
REPORT = os.path.join(RUNS, "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/p3d_report.py) -->", "<!-- END GENERATED -->"
INPUTS = ["discovery/mechmap/runs/P3D", "discovery/mechmap/store/r3d"]
LASTING = ("MONTHS_PLUS", "IRREVERSIBLE_REPORTED")
MULTI = "MULTI_READOUT"
rj, rl, cnt, kv, transition = p3c.rj, p3c.rl, p3c.cnt, p3c.kv, p3c.transition


def is_multi(r):
    return MULTI in (r.get("flags") or [])


def run_status(sub):
    return (rj(os.path.join(RUNS, sub, "run.json")) or {}).get("status")


def table_v4():
    d = rj(os.path.join(RUNS, "readouts-v4-cleared.json"))
    if not d:
        return None
    return {"counts": d["counts"], "review_status": run_status("readout-review"),
            "multi_phrases": [{"phrase": m["phrase"], "constructs": [c["construct"] for c in m["constructs"]]} for m in d["multi"]],
            "own_name": [{"phrase": o["phrase"], "construct": o["construct"]} for o in d["own_name"]],
            "own_name_unused": [{"phrase": o["phrase"], "construct": o["construct"]} for o in d["own_name_unused"]]}


def store():
    man, qc = rj(os.path.join(STORE, "manifest.json")), rj(os.path.join(STORE, "quarantine-counts.json"))
    if not man:
        return None
    keep = ("papers_selected_by_run", "statements_extracted", "admitted", "admitted_by_run", "quarantined", "dropped",
            "admitted_by_relation", "admitted_by_level", "admitted_by_state", "admitted_by_claim_type", "admitted_by_polarity",
            "chembl", "carry_over", "derived", "derived_by_place_rule", "place_part_copies", "multi_readout_copies")
    return {"manifest": {k: man[k] for k in keep}, "quarantine_reasons": qc["quarantined"],
            "quarantine_by_run_and_reason": qc["quarantined_by_run_and_reason"], "quarantined_copies": qc["quarantined_copies"],
            "unmapped_readouts_by_cause": qc["unmapped_readouts_by_cause"], "place_rules": qc["place_rules"],
            "split_parent_statements": qc["split_parent_statements"]}


def rule_of(g):
    return "J1_AND_S" if (g.get("verdicts") or [None, None])[1] == "FILTERED" else "J1_AND_J2"


def gate():
    rows = rl(os.path.join(STORE, "gate.jsonl"))
    if not rows:
        return None
    proj = {r["stmt_id"]: r for r in rl(os.path.join(STORE, "statements-b.jsonl"))}
    key = lambda g: g["outcome"] + (":" + g["reason"] if g.get("reason") else "")  # noqa: E731
    new = [g for g in rows if g["source"] == "P3D"]
    out = {"judging_status": run_status("r3-judging"),
           "carried_over_by_source_and_outcome": cnt(f"{g['source']}:{key(g)}" for g in rows if g["source"] != "P3D"),
           "new_by_outcome": cnt(key(g) for g in new),
           "new_cleared_by_rule": cnt(rule_of(g) for g in new if g["outcome"] == "CLEARED"),
           "new_not_cleared_problem_codes": cnt(f"{s}:{p}" for g in new if g["outcome"] == "NOT_CLEARED"
                                                for s, p in zip(("j1", "j2_or_s"), g.get("problems") or [])),
           "new_by_kind_and_outcome": cnt(f"{kind(proj.get(g['stmt_id']))}:{key(g)}" for g in new)}
    cl = [proj[g["stmt_id"]] for g in rows if g["outcome"] == "CLEARED" and g["stmt_id"] in proj]
    new_cl = [proj[g["stmt_id"]] for g in new if g["outcome"] == "CLEARED" and g["stmt_id"] in proj]
    single = [r for r in cl if not is_multi(r)]
    multi = [r for r in cl if is_multi(r)]
    out["cleared_total"] = len(cl)
    out["cleared_new_in_p3d"] = len(new_cl)
    out["cleared_new_by_kind"] = cnt(kind(r) for r in new_cl)
    out["cleared_by_level"] = cnt(rs.stmt_level(r) for r in cl)
    out["cleared_by_state"] = cnt(r["system_state"]["state"] for r in cl)
    out["cleared_by_relation"] = cnt(r["relation"] for r in cl)
    tr_all, tr_new = cnt(transition(r) for r in single), cnt(transition(r) for r in new_cl if not is_multi(r))
    out["cleared_by_level_transition"] = {t: tr_all.get(t, 0) for t in p3c.TRANSITIONS}
    out["cleared_new_by_level_transition"] = {t: tr_new.get(t, 0) for t in p3c.TRANSITIONS}
    out["cleared_by_any_transition"] = tr_all
    out["cleared_multi_readout_by_level_transition"] = cnt(transition(r) for r in multi)
    by_c = cnt(e for r in single for e in (r["subject"]["id"], r["object"]["id"]) if e.startswith("construct:"))
    out["cleared_by_construct"] = by_c
    out["cleared_multi_readout_by_construct"] = cnt(r["object"]["id"] for r in multi)
    out["cleared_multi_readout_parents"] = len({(r.get("derivation") or {}).get("parent") or r["stmt_id"] for r in multi})
    out["constructs_with_nothing_cleared"] = [c for c in p3c.CONSTRUCTS if c not in by_c]
    out["constructs_with_nothing_cleared_counting_multi"] = [c for c in p3c.CONSTRUCTS if c not in by_c
                                                             and c not in out["cleared_multi_readout_by_construct"]]
    ad = [r for r in cl if r["relation"] in ("ADAPTS_UP", "ADAPTS_DOWN")]
    out["q2_inputs"] = {"cleared_adapts": cnt(r["relation"] for r in ad),
                        "cleared_adapts_by_reversal": cnt(r["timescale"]["reversal"] for r in ad),
                        "cleared_by_reversal": cnt(r["timescale"]["reversal"] for r in cl),
                        "cleared_by_withdrawal_state": cnt(r["system_state"]["state"] for r in cl if r["system_state"]["state"] in p3c.WITHDRAWAL),
                        "cleared_adapted_state": sum(1 for r in cl if r["system_state"]["state"] == "ADAPTED")}
    lasting = [r for r in cl if r["timescale"]["reversal"] in LASTING]
    out["lasting"] = {"cleared": len(lasting), "by_relation": cnt(r["relation"] for r in lasting),
                      "by_level": cnt(rs.stmt_level(r) for r in lasting),
                      "by_relation_and_level": cnt(f"{r['relation']}:{rs.stmt_level(r)}" for r in lasting),
                      "by_reversal": cnt(r["timescale"]["reversal"] for r in lasting),
                      "new_in_p3d": sum(1 for r in lasting if r in new_cl),
                      "adapts_by_level": cnt(rs.stmt_level(r) for r in lasting if r["relation"] in ("ADAPTS_UP", "ADAPTS_DOWN"))}
    all_lasting = [r for r in proj.values() if r["timescale"]["reversal"] in LASTING]
    out["lasting_admitted"] = {"admitted": len(all_lasting), "by_relation": cnt(r["relation"] for r in all_lasting),
                               "by_outcome": cnt(key(g) for g in rows if g["stmt_id"] in {r["stmt_id"] for r in all_lasting})}
    return out


def kind(r):
    """A new statement's kind: a place part (:p), a construct copy (:c), both, rule-placed, or plain."""
    if not r:
        return "MISSING"
    d = r.get("derivation") or {}
    sfx = d.get("suffix") or ""
    k = ("PLACE_PART" if ":p" in sfx else "") + ("+" if ":p" in sfx and ":c" in sfx else "") + ("MULTI_READOUT" if ":c" in sfx else "")
    if k:
        return k
    if d.get("place_rules"):
        return "PLACE_RULE"
    return "PLAIN"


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
    nc = rj(os.path.join(MM, "work", "net-counts-p3d.json"))
    return {"schema": "mechmap/p3d/metrics/v1", "producing_commit": producing_commit(), "table_v4": table_v4(),
            "store_r3d": store(), "gate": gate(), "s_audit": rj(os.path.join(RUNS, "s-audit.json")),
            "diagnostic": rj(os.path.join(RUNS, "r3-diagnostic", "summary.json")),
            "requests_per_host": dict(sorted(nc["requests"].items())) if nc else None, "spend": spend()}


def block(m):
    L = [BEGIN, ""]
    st = m["store_r3d"]
    if st:
        pr = st["place_rules"]
        L += [f"Place rules (distinct place mentions; v2 left {pr['v2_unresolved_or_ambiguous']} UNRESOLVED or AMBIGUOUS): hits "
              + kv(pr["hits"]) + "; pattern matched, lookups failed " + kv(pr["pattern_failed"]) + "; list parts " + kv(pr["list_parts"])
              + f"; resolved by the rules {pr['resolved_by_rules']}, left unresolved {pr['left_unresolved']}. Split parent statements "
              f"{st['split_parent_statements']}."]
    t = m["table_v4"]
    if t:
        c = t["counts"]
        L += ["", f"Readout review v4 ({t['review_status']}): items " + kv(c.get("v4_item_states")) + f"; pairs entered {c.get('v4_pairs_entered')}.",
              "", f"Table v4: rows by source " + kv(c["table_rows_by_source"]) + f"; MULTI_READOUT phrases {c['multi_phrases']} "
              f"({c['multi_copies']} construct copies; by construct count " + kv(c["multi_phrases_by_construct_count"]) + "); copies by construct "
              + kv(c["multi_copies_by_construct"]) + f"; own-name phrases used {c['own_name_used']}, unused {c['own_name_unused']}."]
        L += ["", "| MULTI_READOUT phrase | constructs |", "|---|---|"]
        for x in t["multi_phrases"]:
            L.append(f"| {p3c.esc(x['phrase'])} | {', '.join(y.split(':', 1)[1] for y in x['constructs'])} |")
    if st:
        mf = st["manifest"]
        L += ["", f"Store r3d: {mf['statements_extracted']} extracted, dropped " + kv(mf["dropped"]) + f", {mf['quarantined']} quarantined "
              f"({st['quarantined_copies']} of them place parts or construct copies), {mf['admitted']} admitted (by run " + kv(mf["admitted_by_run"])
              + f"); derived {mf['derived']} (place parts {mf['place_part_copies']}, MULTI_READOUT copies {mf['multi_readout_copies']}; by place rule "
              + kv(mf["derived_by_place_rule"]) + ").",
              "", "Carry-over of store r3c: " + kv(mf["carry_over"]) + ".",
              "", "Quarantine reasons: " + kv(st["quarantine_reasons"]) + "; unmapped readouts by cause: " + kv(st["unmapped_readouts_by_cause"]) + ".",
              "", "Admitted by relation: " + kv(mf["admitted_by_relation"]) + ".",
              "", "Admitted by level: " + kv(mf["admitted_by_level"]) + "; by state: " + kv(mf["admitted_by_state"]) + "."]
    g = m["gate"]
    if g:
        L += ["", f"Gate ({g['judging_status']}). Carried over: " + kv(g["carried_over_by_source_and_outcome"]) + ". New: " + kv(g["new_by_outcome"]) + ".",
              "", "New CLEARED by rule: " + kv(g["new_cleared_by_rule"]) + "; new NOT_CLEARED problem codes: " + kv(g["new_not_cleared_problem_codes"])
              + "; new by kind and outcome: " + kv(g["new_by_kind_and_outcome"]) + ".",
              "", f"CLEARED: {g['cleared_total']} (new in P3d {g['cleared_new_in_p3d']}, by kind " + kv(g["cleared_new_by_kind"]) + "); by level "
              + kv(g["cleared_by_level"]) + "; by state " + kv(g["cleared_by_state"]) + "; by relation " + kv(g["cleared_by_relation"]) + ".",
              "", "CLEARED, MULTI_READOUT apart, by level transition (all; new in P3d): " + kv(g["cleared_by_level_transition"]) + "; "
              + kv(g["cleared_new_by_level_transition"]) + ". MULTI_READOUT copies by transition: " + kv(g["cleared_multi_readout_by_level_transition"]) + ".",
              "", "CLEARED by construct, MULTI_READOUT apart: " + kv(g["cleared_by_construct"]) + f"; MULTI_READOUT copies by construct "
              + kv(g["cleared_multi_readout_by_construct"]) + f" (from {g['cleared_multi_readout_parents']} parent statements); constructs with "
              "nothing cleared: " + (", ".join(g["constructs_with_nothing_cleared"]) or "none") + " (counting MULTI_READOUT: "
              + (", ".join(g["constructs_with_nothing_cleared_counting_multi"]) or "none") + ").",
              "", "Q2 inputs: cleared ADAPTS " + kv(g["q2_inputs"]["cleared_adapts"]) + ", by reversal " + kv(g["q2_inputs"]["cleared_adapts_by_reversal"])
              + "; all cleared by reversal " + kv(g["q2_inputs"]["cleared_by_reversal"]) + "; cleared by withdrawal state "
              + kv(g["q2_inputs"]["cleared_by_withdrawal_state"]) + f"; cleared ADAPTED-state {g['q2_inputs']['cleared_adapted_state']}.",
              "", f"Lasting (reversal MONTHS_PLUS or IRREVERSIBLE_REPORTED): cleared {g['lasting']['cleared']} (new in P3d {g['lasting']['new_in_p3d']}); "
              "by relation and level " + kv(g["lasting"]["by_relation_and_level"]) + "; adaptations by level " + kv(g["lasting"]["adapts_by_level"])
              + f". Admitted lasting statements {g['lasting_admitted']['admitted']}, by gate outcome " + kv(g["lasting_admitted"]["by_outcome"]) + "."]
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
        L += ["", "| R3d diagnostic type | drawn | judged | not cleared | fraction |", "|---|---|---|---|---|"]
        for t_, v in d["per_type"].items():
            L.append(f"| {t_} | {v['drawn']} | {v['judged']} | {v['not_cleared']} | {v['fraction_not_cleared']} |")
    L += ["", "P3d requests per host: " + (kv(m["requests_per_host"]) if m["requests_per_host"] else "none") + "."]
    sp = m["spend"]
    if sp:
        for ph, v in sp["phases"].items():
            L += ["", f"Spend ({ph}, seat prices): ${v['cost_usd_seat_prices']} over {v['calls']} calls; "
                  + ", ".join(f"{k} ${x['cost_usd']} ({x['calls']})" for k, x in v["by_seat"].items()) + "."]
        L += ["", f"Spend, P3d panels total: ${sp['total_usd']} (box A7 cap $10)."]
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
    return "# Mechanism Map P3d — report\n\n" + blk


def main():
    a = sys.argv[1:]
    m = metrics()
    files = [(OUT, p3c.jtext(m)), (REPORT, render_report(m))]
    if "--check" in a:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in files)
        print("p3d_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in files:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print("metrics", json.dumps({k: (v is not None) for k, v in m.items() if k not in ("schema", "producing_commit")}))


if __name__ == "__main__":
    main()
