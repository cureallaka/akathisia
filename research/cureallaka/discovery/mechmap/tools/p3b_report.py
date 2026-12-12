"""P3b metrics and the generated block of runs/P3B/REPORT.md (HANDOFF-2026-10-06d T6). No model call.

    py -B discovery/mechmap/tools/p3b_report.py [--check]

Metrics, every number from a tracked JSON artifact (and the live request counts in work/net-counts-p3b.json): the seat
gate (runs/P3B/seat-gate.json); the table checks (runs/P3B/tables-check.json); resolution v2 by kind, lookup and
unresolved class (the census in store/r3b/quarantine-counts.json); the readout candidates and readout review v2
(runs/P3B/readout-candidates.json, readouts-v2-cleared.json, readout-review/verdicts.jsonl); store r3b (manifest:
admitted by relation, level and state; quarantine by reason); gate outcomes (store/r3b/gate.jsonl: carried over, new
CLEARED and NOT_CLEARED by problem code, NOT_JUDGED, and P3a's 28 under S); CLEARED by level, state and construct, the
constructs with nothing; the Q2 inputs (cleared ADAPTS_UP or ADAPTS_DOWN; cleared statements in EARLY_WITHDRAWAL or
LATE_WITHDRAWAL); the diagnostic (not-cleared fraction per type); requests per host; spend per seat phase
(runs/P3B/ledger.json). Outputs carry no wall-clock time; REPORT.md prose outside the block is hand-written.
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
RUNS = os.path.join(MM, "runs", "P3B")
STORE = os.path.join(MM, "store", "r3b")
OUT = os.path.join(RUNS, "metrics.json")
REPORT = os.path.join(RUNS, "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/p3b_report.py) -->", "<!-- END GENERATED -->"
INPUTS = ["discovery/mechmap/runs/P3B", "discovery/mechmap/store/r3b"]
CONSTRUCTS = ["construct:locomotor-hyperactivity", "construct:drug-induced-parkinsonism", "construct:orofacial-dyskinesia",
              "construct:repetitive-motor-output", "construct:aversive-internal-state", "construct:failed-motor-suppression",
              "construct:anxiety-like-arousal"]
WITHDRAWAL = ("EARLY_WITHDRAWAL", "LATE_WITHDRAWAL")


def rj(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def rl(p):
    return rs.read_jsonl(p) if os.path.exists(p) else []


def cnt(it):
    return dict(sorted(collections.Counter(it).items()))


def seat_gate():
    d = rj(os.path.join(RUNS, "seat-gate.json"))
    if not d:
        return None
    return {"selected": d["selected"], "candidates": {m: {k: v[k] for k in ("passes", "run_status", "judged", "TF1", "TF2",
                                                                            "per_type", "r3_diagnostic_not_cleared",
                                                                            "abstentions", "spend_usd", "checks")}
                                                      for m, v in d["candidates"].items()}}


def tables():
    d = rj(os.path.join(RUNS, "tables-check.json"))
    return {"chembl": d["chembl"], "counts": d["counts"]} if d else None


def readouts():
    c = rj(os.path.join(RUNS, "readout-candidates.json"))
    cl = rj(os.path.join(RUNS, "readouts-v2-cleared.json"))
    v = rl(os.path.join(RUNS, "readout-review", "verdicts.jsonl"))
    if not c:
        return None
    out = {"candidates": c["counts"]}
    if cl:
        out["review"] = cl["counts"]
        out["calls"] = {"j1": sum(1 for x in v if x.get("j1")), "j2": sum(1 for x in v if x.get("j2")),
                        "s": sum(1 for x in v if x.get("s")),
                        "j2_filtered": sum(1 for x in v if (x.get("j2") or {}).get("filtered"))}
    return out


def store():
    man, qc = rj(os.path.join(STORE, "manifest.json")), rj(os.path.join(STORE, "quarantine-counts.json"))
    if not man:
        return None
    keep = ("statements_extracted", "admitted", "quarantined", "dropped", "admitted_by_relation", "admitted_by_level",
            "admitted_by_state", "admitted_by_claim_type", "admitted_by_polarity", "chembl")
    cen = qc["census"]
    return {"manifest": {k: man[k] for k in keep}, "quarantine_reasons": qc["quarantined"],
            "unmapped_readouts_by_cause": qc["unmapped_readouts_by_cause"],
            "resolution_v2": {k: cen[k] for k in ("mentions", "v1_unresolved_looked_up", "newly_resolved_by_kind_and_lookup",
                                                  "newly_ambiguous_by_kind", "still_unresolved_by_kind_and_class")}}


def gate():
    rows = rl(os.path.join(STORE, "gate.jsonl"))
    if not rows:
        return None
    proj = {r["stmt_id"]: r for r in rl(os.path.join(STORE, "statements-b.jsonl"))}
    key = lambda g: g["outcome"] + (":" + g["reason"] if g.get("reason") else "")  # noqa: E731
    out = {"by_source_and_outcome": cnt(f"{g['source']}:{key(g)}" for g in rows)}
    new_nc = [g for g in rows if g["source"] == "P3B" and g["outcome"] == "NOT_CLEARED"]
    out["new_not_cleared_problem_codes"] = cnt(f"{s}:{p}" for g in new_nc for s, p in zip(("j1", "j2_or_s"), g.get("problems") or []))
    s28 = [g for g in rows if g["source"] == "P3B_S"]
    out["p3a_28_under_s"] = {"items": len(s28), "outcomes": cnt(g["outcome"] for g in s28)}
    cl = [proj[g["stmt_id"]] for g in rows if g["outcome"] == "CLEARED" and g["stmt_id"] in proj]
    new_cl = [proj[g["stmt_id"]] for g in rows if g["outcome"] == "CLEARED" and g["source"] != "P3A" and g["stmt_id"] in proj]
    out["cleared_total"] = len(cl)
    out["cleared_new_in_p3b"] = len(new_cl)
    out["cleared_by_level"] = cnt(rs.stmt_level(r) for r in cl)
    out["cleared_by_state"] = cnt(r["system_state"]["state"] for r in cl)
    out["cleared_by_relation"] = cnt(r["relation"] for r in cl)
    by_c = cnt(e for r in cl for e in (r["subject"]["id"], r["object"]["id"]) if e.startswith("construct:"))
    out["cleared_by_construct"] = by_c
    out["constructs_with_nothing_cleared"] = [c for c in CONSTRUCTS if c not in by_c]
    out["q2_inputs"] = {"cleared_adapts": cnt(r["relation"] for r in cl if r["relation"] in ("ADAPTS_UP", "ADAPTS_DOWN")),
                        "cleared_withdrawal_state": cnt(r["system_state"]["state"] for r in cl if r["system_state"]["state"] in WITHDRAWAL),
                        "cleared_adapted_state": sum(1 for r in cl if r["system_state"]["state"] == "ADAPTED")}
    return out


def diagnostic():
    items = rl(os.path.join(RUNS, "r3-diagnostic", "items.jsonl"))
    if not items:
        return None
    v = {x["item_id"]: x for x in rl(os.path.join(RUNS, "r3-diagnostic", "verdicts.jsonl"))}
    per = {}
    for t in ("PLACE", "STATE", "SIGN", "ENT"):
        ts = [x for x in items if x["type"] == t]
        judged = [x for x in ts if x["item_id"] in v]
        nc = sum(1 for x in judged if v[x["item_id"]]["final_state"] != "CLEARED")
        per[t] = {"drawn": len(ts), "judged": len(judged), "not_cleared": nc,
                  "fraction_not_cleared": round(nc / len(judged), 4) if judged else None}
    return {"note": "a diagnostic, never a gate (va-v6.json)", "per_type": per}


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
    nc = rj(os.path.join(MM, "work", "net-counts-p3b.json"))
    return {"schema": "mechmap/p3b/metrics/v1", "producing_commit": producing_commit(), "seat_gate": seat_gate(),
            "tables": tables(), "readouts": readouts(), "store_r3b": store(), "gate": gate(), "diagnostic": diagnostic(),
            "requests_per_host": dict(sorted(nc["requests"].items())) if nc else None, "spend": spend()}


def esc(s):
    return str(s).replace("|", "\\|")


def kv(d):
    return esc(", ".join(f"{k} {json.dumps(v, sort_keys=True)}" for k, v in (d or {}).items())) or "none"


def block(m):
    L = [BEGIN, ""]
    sg = m["seat_gate"]
    if sg:
        L += ["| Seat gate candidate | passes | TF1 | TF2 | abstentions | spend $ | checks |", "|---|---|---|---|---|---|---|"]
        for mdl, v in sg["candidates"].items():
            L.append(f"| {mdl} | {v['passes']} | {v['TF1']} | {v['TF2']} | {v['abstentions']} | {v['spend_usd']} | {kv(v['checks'])} |")
        L += ["", f"Seat S selected: {sg['selected']}."]
        for mdl, v in sg["candidates"].items():
            L += ["", f"{mdl}: calibration catches " + kv({t: f"{x['caught']}/{x['n']}" for t, x in v["per_type"].items()})
                  + "; R3 diagnostic v1 not cleared " + kv({t: f"{x['not_cleared']}/{x['n']}" for t, x in v["r3_diagnostic_not_cleared"].items()}) + "."]
    t = m["tables"]
    if t:
        L += ["", "Table checks (ChEMBL " + esc(t["chembl"].get("chembl_db_version")) + "): "
              + kv({k: {"rows": v["rows"], "OK": v["OK"], "DROPPED": v["DROPPED"]} for k, v in t["counts"].items()}) + "."]
    s = m["store_r3b"]
    if s:
        rv2 = s["resolution_v2"]
        L += ["", f"Resolution v2 census: {rv2['mentions']} distinct mentions, {rv2['v1_unresolved_looked_up']} left UNRESOLVED by v1 and looked up.",
              "", "Newly resolved (kind:lookup): " + kv(rv2["newly_resolved_by_kind_and_lookup"]) + ".",
              "", "Newly AMBIGUOUS (kind): " + kv(rv2["newly_ambiguous_by_kind"]) + ".",
              "", "Still unresolved (kind:class): " + kv(rv2["still_unresolved_by_kind_and_class"]) + "."]
    r = m["readouts"]
    if r:
        L += ["", "Readout candidates: " + kv(r["candidates"]) + "."]
        if r.get("review"):
            L += ["", "Readout review v2: " + kv(r["review"]) + "; calls " + kv(r["calls"]) + "."]
    if s:
        mf = s["manifest"]
        L += ["", f"Store r3b: {mf['statements_extracted']} extracted, dropped " + kv(mf["dropped"]) + f", {mf['quarantined']} quarantined, "
              f"{mf['admitted']} admitted.", "", "Quarantine reasons: " + kv(s["quarantine_reasons"]) + "; unmapped readouts by cause: "
              + kv(s["unmapped_readouts_by_cause"]) + ".",
              "", "Admitted by relation: " + kv(mf["admitted_by_relation"]) + ".",
              "", "Admitted by level: " + kv(mf["admitted_by_level"]) + "; by state: " + kv(mf["admitted_by_state"])
              + "; by claim type: " + kv(mf["admitted_by_claim_type"]) + "; by polarity: " + kv(mf["admitted_by_polarity"]) + "."]
    g = m["gate"]
    if g:
        L += ["", "Gate outcomes (source:outcome): " + kv(g["by_source_and_outcome"]) + ".",
              "", "New NOT_CLEARED problem codes: " + kv(g["new_not_cleared_problem_codes"]) + ".",
              "", f"P3a's J2-abstained items under S: {g['p3a_28_under_s']['items']}, outcomes " + kv(g["p3a_28_under_s"]["outcomes"]) + ".",
              "", f"CLEARED: {g['cleared_total']} (new in P3b {g['cleared_new_in_p3b']}); by level " + kv(g["cleared_by_level"])
              + "; by state " + kv(g["cleared_by_state"]) + "; by relation " + kv(g["cleared_by_relation"]) + ".",
              "", "CLEARED by construct: " + kv(g["cleared_by_construct"]) + "; constructs with nothing cleared: "
              + (", ".join(g["constructs_with_nothing_cleared"]) or "none") + ".",
              "", "Q2 inputs: cleared ADAPTS " + kv(g["q2_inputs"]["cleared_adapts"]) + "; cleared withdrawal-state "
              + kv(g["q2_inputs"]["cleared_withdrawal_state"]) + f"; cleared ADAPTED-state {g['q2_inputs']['cleared_adapted_state']}."]
    d = m["diagnostic"]
    if d:
        L += ["", "| R3b diagnostic type | drawn | judged | not cleared | fraction |", "|---|---|---|---|---|"]
        for t_, v in d["per_type"].items():
            L.append(f"| {t_} | {v['drawn']} | {v['judged']} | {v['not_cleared']} | {v['fraction_not_cleared']} |")
    L += ["", "P3b requests per host: " + (kv(m["requests_per_host"]) if m["requests_per_host"] else "—") + "."]
    sp = m["spend"]
    if sp:
        for ph, v in sp["phases"].items():
            L += ["", f"Spend ({ph}, seat prices): ${v['cost_usd_seat_prices']} over {v['calls']} calls; "
                  + ", ".join(f"{k} ${x['cost_usd']} ({x['calls']})" for k, x in v["by_seat"].items()) + "."]
        L += ["", f"Spend, P3b panels total: ${sp['total_usd']}."]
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
    return "# Mechanism Map P3b — report\n\n" + blk


def jtext(o):
    return json.dumps(o, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main():
    a = sys.argv[1:]
    m = metrics()
    files = [(OUT, jtext(m)), (REPORT, render_report(m))]
    if "--check" in a:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in files)
        print("p3b_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in files:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print("metrics", json.dumps({k: (v is not None) for k, v in m.items() if k not in ("schema", "producing_commit")}))


if __name__ == "__main__":
    main()
