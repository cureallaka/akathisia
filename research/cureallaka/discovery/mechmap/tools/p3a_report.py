"""P3a gate, metrics, the generated block of runs/P3A/REPORT.md and registry/routes-v4.json (HANDOFF-2026-10-06b P2,
T2, T6). No model call.

    py -B discovery/mechmap/tools/p3a_report.py gate [--check]   # T2: runs/P3A/gate.json and registry/routes-v4.json
    py -B discovery/mechmap/tools/p3a_report.py [--check]        # T6: the two above plus metrics.json and REPORT.md

The gate (gate-v2.json opens_when, on calibration v5 only; never on an earlier calibration): OPEN when calibration v5
is complete (every item has a final state), drawn as registered (not UNDERPOWERED), TF2 (NEG not cleared) is at least
0.90, every corruption type is caught at least 0.6667 of the time (n > 0) and TF1 (POS cleared) is at least 0.50;
otherwise CLOSED. TF1 is reported as the gate's expected recall. routes-v4.json is routes-v3.json's routes, copied, plus
this gate with its basis (runs/P3A/gate.json and its inputs' sha256; no commit id, so committing the inputs together
with the outputs never makes them stale).
Metrics (T6): calibration v5 and the gate; the readout review; selection and routing; extraction (papers by status,
statements, quote failures, spend); resolution (mentions by kind and outcome, quarantine reasons); R3 statements by
relation, level and state; gate outcomes (CLEARED, NOT_CLEARED by problem code, NOT_JUDGED by reason; CLEARED by level
and state; the levels with no CLEARED statement); the diagnostic (not-cleared fraction per type); live requests per host
(work/net-counts-p3a.json); spend per seat phase (runs/P3A/ledger.json) and for the extractor
(runs/P3A/extractor-ledger.json). Outputs carry no wall-clock time; REPORT.md prose outside the block is hand-written.
"""
import collections
import hashlib
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2_report import frac, problems, seat_abstentions  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUNS = os.path.join(MM, "runs", "P3A")
REG = os.path.join(MM, "registry")
GATE_OUT = os.path.join(RUNS, "gate.json")
OUT = os.path.join(RUNS, "metrics.json")
REPORT = os.path.join(RUNS, "REPORT.md")
ROUTES = os.path.join(REG, "routes-v4.json")
BEGIN, END = "<!-- BEGIN GENERATED (tools/p3a_report.py) -->", "<!-- END GENERATED -->"
GATE_INPUTS = ["runs/P3A/calibration-sc-v5.jsonl", "runs/P3A/calibration-frame-v5.json",
               "runs/P3A/sc-calibration-v5/verdicts.jsonl", "registry/gate-v2.json", "registry/va-v5.json",
               "registry/routes-v3.json"]
INPUTS = ["discovery/mechmap/runs/P3A/" + p for p in (
    "calibration-sc-v5.jsonl", "calibration-frame-v5.json", "site-equivalents-v5.jsonl", "rendering-v5.jsonl",
    "sc-calibration-v5", "slice-ids-check.json", "readout-review", "readouts-cleared.json", "selection.json", "extract",
    "extractor-ledger.json", "r3-judging", "r3-diagnostic", "ledger.json")] + ["discovery/mechmap/store/r3"]
# (gate.json, metrics.json, REPORT.md and routes-v4.json are outputs, not inputs: committing them must not make them stale)
LEVELS = ["L0", "L1", "L2", "L3", "L4", "L5", "L6"]


def rj(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def rl(p):
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def sha_lf(p):
    if not os.path.exists(p):
        return None
    with open(p, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def three(rows):
    c = collections.Counter(r["final_state"] for r in rows)
    return {s: c.get(s, 0) for s in ("CLEARED", "REJECTED", "INSUFFICIENT")}


# ---------------------------------------------------------------- calibration v5 and the gate
def calibration(runs=RUNS, reg=REG):
    va = rj(os.path.join(reg, "va-v5.json"))["calibration"]
    items = {r["item_id"]: r for r in rl(os.path.join(runs, "calibration-sc-v5.jsonl"))}
    frame = rj(os.path.join(runs, "calibration-frame-v5.json"), {}) or {}
    rows = [r for r in rl(os.path.join(runs, "sc-calibration-v5", "verdicts.jsonl")) if r["item_id"] in items]
    pos = [r for r in rows if items[r["item_id"]]["label"] == "POS"]
    neg = [r for r in rows if items[r["item_id"]]["label"] == "NEG"]
    per = {}
    for t in va["types"]:
        tr = [r for r in neg if items[r["item_id"]]["type"] == t]
        k = sum(1 for r in tr if r["final_state"] != "CLEARED")
        per[t] = {"n": len(tr), "caught": k, "fraction": frac(k, len(tr)), "states": three(tr)}
    complete = bool(items) and len(rows) == len(items)
    return {"items": len(items), "judged": len(rows), "pos": len(pos), "neg": len(neg),
            "TF1": frac(sum(1 for r in pos if r["final_state"] == "CLEARED"), len(pos)),
            "TF2": frac(sum(1 for r in neg if r["final_state"] != "CLEARED"), len(neg)),
            "catch_per_type": per, "pos_states": three(pos), "neg_states": three(neg), "complete": complete,
            "frame_state": (frame.get("steps") or {}).get("state"), "frame": frame.get("steps"),
            "abstentions": seat_abstentions(rows), "problem_codes": problems(rows)}


def gate_state(cal, gate_reg):
    """gate-v2 opens_when on calibration v5 (pure; selftest_p3a covers both branches)."""
    ow = gate_reg["opens_when"]
    tf1, tf2 = cal.get("TF1"), cal.get("TF2")
    checks = {
        "complete": bool(cal.get("complete")),
        "drawn_as_registered": cal.get("frame_state") == "AS_REGISTERED",
        "TF2": tf2 is not None and tf2 >= ow["TF2_neg_not_cleared_min"],
        "per_type": bool(cal.get("catch_per_type")) and all(v["n"] > 0 and (v["fraction"] or 0) >= ow["per_type_min_fraction"]
                                                            for v in cal["catch_per_type"].values()),
        "TF1": tf1 is not None and tf1 >= ow["TF1_pos_cleared_min"],
    }
    return ("OPEN" if all(checks.values()) else "CLOSED"), checks


def gate_doc(runs=RUNS, reg=REG):
    cal = calibration(runs, reg)
    greg = rj(os.path.join(reg, "gate-v2.json"))
    state, checks = gate_state(cal, greg)
    return {"schema": "mechmap/p3a/gate/v1", "rule": "registry/gate-v2.json opens_when", "opens_when": greg["opens_when"],
            "state": state, "checks": checks, "expected_recall_TF1": cal["TF1"], "calibration_v5": cal,
            "inputs_sha256": {p: sha_lf(os.path.join(MM, p)) for p in GATE_INPUTS}}


def routes_doc(g, reg=REG):
    v3 = rj(os.path.join(reg, "routes-v3.json"))
    return {"schema": "mechmap/routes/v4", "spec": "SPEC.md §8 V-A and §17 (v1.5); HANDOFF-2026-10-06b P2",
            "status": "GENERATED (P3a; tools/p3a_report.py from runs/P3A/gate.json)", "supersedes": "routes-v3.json",
            "rule": v3["rule"],
            "gate": {"state": g["state"], "rule": "registry/gate-v2.json", "basis_file": "runs/P3A/gate.json",
                     "basis_value": {"TF1": g["calibration_v5"]["TF1"], "TF2": g["calibration_v5"]["TF2"],
                                     "catch_per_type": {t: v["fraction"] for t, v in g["calibration_v5"]["catch_per_type"].items()},
                                     "checks": g["checks"]},
                     "basis_sha256": g["inputs_sha256"], "previous": v3.get("gate")},
            "routes": v3["routes"], "routes_note": "copied from routes-v3.json (P3a measures no route)",
            "next_version": "P5 reads the latest version"}


# ---------------------------------------------------------------- the rest (T6)
def readout_review(runs=RUNS):
    tracked = rl(os.path.join(runs, "readout-review", "items.jsonl"))
    v = {r["item_id"]: r for r in rl(os.path.join(runs, "readout-review", "verdicts.jsonl"))}
    rows = [v[t["item_id"]] for t in tracked if t["item_id"] in v]
    by_c = {}
    for t in tracked:
        st = (v.get(t["item_id"]) or {}).get("final_state") or "NOT_JUDGED"
        by_c.setdefault(t["construct"], collections.Counter())[st] += 1
    return {"items": len(tracked), "judged": len(rows), "states": three(rows),
            "by_construct": {c: dict(sorted(x.items())) for c, x in sorted(by_c.items())},
            "abstentions": seat_abstentions(rows), "problem_codes": problems(rows),
            "cleared_file": (rj(os.path.join(runs, "readouts-cleared.json"), {}) or {}).get("counts")}


def selection(runs=RUNS):
    s = rj(os.path.join(runs, "selection.json"))
    if not s:
        return None
    return {"queries": {q: {k: s["queries"][q][k] for k in ("cap", "esearch_count", "returned", "kept", "routing",
                                                          "retrieved")} | {"duplicates_dropped": len(s["queries"][q]["duplicates_dropped"])}
                        for q in s["order"]},
            "routing_counts": s["routing_counts"], "total_kept": s["total_kept"], "n_selected": s["n_selected"]}


def extraction(runs=RUNS):
    st = rl(os.path.join(runs, "extract", "status.jsonl"))
    led = rj(os.path.join(runs, "extractor-ledger.json"))
    if not st and not led:
        return None
    return {"papers": len(st), "by_status": dict(sorted(collections.Counter(r["status"] for r in st).items())),
            "statements_raw": sum(r.get("statements_raw") or 0 for r in st),
            "ledger": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in (led or {}).items() if k not in ("schema", "priced_at")},
            "run": rj(os.path.join(runs, "extract", "run.json"))}


def r3(store=os.path.join(MM, "store", "r3")):
    man = rj(os.path.join(store, "manifest.json"))
    if not man:
        return None
    qc = rj(os.path.join(store, "quarantine-counts.json"), {})
    proj = {r["stmt_id"]: r for r in rl(os.path.join(store, "statements-b.jsonl"))}
    gate = rl(os.path.join(store, "gate.jsonl"))
    import r3_store as rs
    outcome = collections.Counter(g["outcome"] + (":" + g["reason"] if g.get("reason") else "") for g in gate)
    pcodes = collections.Counter()
    for g in gate:
        if g["outcome"] == "NOT_CLEARED":
            for seat, code in zip(("j1", "j2"), g.get("problems") or []):
                pcodes[f"{seat}:{code}"] += 1
    cl = [proj[g["stmt_id"]] for g in gate if g["outcome"] == "CLEARED" and g["stmt_id"] in proj]
    cnt = lambda rows, f: dict(sorted(collections.Counter(f(r) for r in rows).items()))  # noqa: E731
    ends = collections.Counter()
    for r in cl:
        for k in ("subject", "object"):
            ends[rs.level_of(r[k]["id"])] += 1
    return {"manifest": {k: man[k] for k in ("papers_selected", "papers_by_extraction_status", "statements_extracted",
                                            "admitted", "quarantined", "dropped", "admitted_by_relation", "admitted_by_level",
                                            "admitted_by_state", "admitted_by_claim_type", "admitted_by_polarity",
                                            "admitted_by_species", "admitted_by_scope")},
            "quarantine_reasons": qc.get("quarantined"), "mentions": qc.get("mentions_by_kind_and_outcome"),
            "unmapped_readouts_by_cause": qc.get("unmapped_readouts_by_cause"),
            "gate_outcomes": dict(sorted(outcome.items())), "not_cleared_problem_codes": dict(sorted(pcodes.items())),
            "cleared": len(cl), "cleared_by_level": cnt(cl, rs.stmt_level), "cleared_by_state": cnt(cl, lambda r: r["system_state"]["state"]),
            "cleared_by_relation": cnt(cl, lambda r: r["relation"]),
            "cleared_endpoints_by_level": dict(sorted(ends.items())),
            "levels_without_a_cleared_endpoint": [lv for lv in LEVELS if not ends.get(lv)]}


def diagnostic(runs=RUNS):
    tracked = rl(os.path.join(runs, "r3-diagnostic", "items.jsonl"))
    if not tracked:
        return None
    v = {r["item_id"]: r for r in rl(os.path.join(runs, "r3-diagnostic", "verdicts.jsonl"))}
    out = {}
    for t in ("PLACE", "STATE", "SIGN", "ENT"):
        tr = [x for x in tracked if x["type"] == t]
        judged = [v[x["item_id"]] for x in tr if x["item_id"] in v]
        k = sum(1 for r in judged if r["final_state"] != "CLEARED")
        out[t] = {"drawn": len(tr), "judged": len(judged), "not_cleared": k, "fraction_not_cleared": frac(k, len(judged))}
    return {"per_type": out, "note": "a diagnostic, never a gate (va-v5.json)"}


def spend(runs=RUNS):
    led = rj(os.path.join(runs, "ledger.json"))
    out = {}
    for ph, v in sorted(((led or {}).get("phases") or {}).items()):
        out[ph] = {"calls": v["calls"], "cost_usd_seat_prices": round(v["costUsd"], 4),
                   "openrouter_reported_usd": round(v.get("openrouter_cost_usd", 0), 4), "void_calls": v.get("void_calls", 0),
                   "by_seat": {s: {"calls": x["calls"], "cost_usd": round(x["costUsd"], 4)} for s, x in sorted(v["by_seat"].items())}}
    ex = rj(os.path.join(runs, "extractor-ledger.json"))
    return {"panels": out, "panels_total_usd": round(sum(v["cost_usd_seat_prices"] for v in out.values()), 4),
            "extractor_usd": round(ex["costUsd"], 4) if ex else None}


def producing_commit():
    r = subprocess.run(["git", "log", "-1", "--format=%H", "--", *INPUTS], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or None


def metrics(g):
    nc = rj(os.path.join(MM, "work", "net-counts-p3a.json"))
    return {"schema": "mechmap/p3a/metrics/v1", "producing_commit": producing_commit(), "gate": {k: g[k] for k in ("state", "checks", "expected_recall_TF1")},
            "calibration_v5": g["calibration_v5"], "readout_review": readout_review(), "selection": selection(),
            "extraction": extraction(), "r3": r3(), "diagnostic": diagnostic(),
            "requests_per_host": dict(sorted(nc["requests"].items())) if nc else None, "spend": spend()}


def esc(s):
    return str(s).replace("|", "\\|")


def kv(d):
    return esc(", ".join(f"{k} {json.dumps(v, sort_keys=True)}" for k, v in (d or {}).items()))


def block(m):
    c = m["calibration_v5"]
    L = [BEGIN, "", "| Calibration v5 | Value |", "|---|---|",
         f"| gate | {m['gate']['state']} (checks {esc(json.dumps(m['gate']['checks'], sort_keys=True))}) |",
         f"| items judged | {c['judged']} of {c['items']} (POS {c['pos']}, NEG {c['neg']}) |",
         f"| TF1 (POS cleared; expected recall) | {c['TF1']} |", f"| TF2 (NEG not cleared) | {c['TF2']} |"]
    for t, v in c["catch_per_type"].items():
        L.append(f"| catch {t} | {v['caught']}/{v['n']} = {v['fraction']} |")
    L += ["", "Calibration v5 frame: " + kv(c.get("frame")) + "."]
    if c["problem_codes"]:
        L += ["", "Calibration v5 problem codes (seat:code count): " + kv(c["problem_codes"]) + "."]
    rr = m["readout_review"]
    L += ["", f"Readout review: {rr['judged']} of {rr['items']} items judged; states " + kv(rr["states"]) + "; by construct "
          + kv(rr["by_construct"]) + "."]
    if m["selection"]:
        s = m["selection"]
        L += ["", "| Query | cap | esearch count | kept | duplicates dropped | routing |", "|---|---|---|---|---|---|"]
        for q, v in s["queries"].items():
            L.append(f"| {q} | {v['cap']} | {v['esearch_count']} | {v['kept']} | {v['duplicates_dropped']} | {kv(v['routing'])} |")
        L += ["", f"Selection: {s['total_kept']} PMIDs kept, routing " + kv(s["routing_counts"]) + f"; {s['n_selected']} papers read."]
    if m["extraction"]:
        e = m["extraction"]
        L += ["", f"Extraction: {e['papers']} papers, by status " + kv(e["by_status"]) + f"; {e['statements_raw']} statements returned; "
              "ledger " + kv(e["ledger"]) + "."]
    if m["r3"]:
        r = m["r3"]
        mf = r["manifest"]
        L += ["", f"R3 store: {mf['statements_extracted']} extracted, dropped " + kv(mf["dropped"]) + f", {mf['quarantined']} quarantined, "
              f"{mf['admitted']} admitted.", "", "Quarantine reasons: " + kv(r["quarantine_reasons"]) + ".",
              "", "Mentions by kind and outcome: " + kv(r["mentions"]) + ".",
              "", "Unmapped readouts by cause: " + kv(r["unmapped_readouts_by_cause"]) + ".",
              "", "Admitted by relation: " + kv(mf["admitted_by_relation"]) + ".",
              "", "Admitted by level: " + kv(mf["admitted_by_level"]) + "; by state: " + kv(mf["admitted_by_state"])
              + "; by claim type: " + kv(mf["admitted_by_claim_type"]) + "; by polarity: " + kv(mf["admitted_by_polarity"]) + ".",
              "", "Gate outcomes: " + kv(r["gate_outcomes"]) + "; NOT_CLEARED problem codes (seat:code): " + kv(r["not_cleared_problem_codes"]) + ".",
              "", f"CLEARED: {r['cleared']}; by level " + kv(r["cleared_by_level"]) + "; by state " + kv(r["cleared_by_state"])
              + "; by relation " + kv(r["cleared_by_relation"]) + "; endpoints by level " + kv(r["cleared_endpoints_by_level"])
              + "; levels with no CLEARED endpoint: " + (", ".join(r["levels_without_a_cleared_endpoint"]) or "none") + "."]
    if m["diagnostic"]:
        L += ["", "| R3 diagnostic type | drawn | judged | not cleared | fraction |", "|---|---|---|---|---|"]
        for t, v in m["diagnostic"]["per_type"].items():
            L.append(f"| {t} | {v['drawn']} | {v['judged']} | {v['not_cleared']} | {v['fraction_not_cleared']} |")
    L += ["", "P3a requests per host: " + (kv(m["requests_per_host"]) if m["requests_per_host"] else "—") + "."]
    sp = m["spend"]
    for ph, v in sp["panels"].items():
        L += ["", f"Spend ({ph}, seat prices): ${v['cost_usd_seat_prices']} over {v['calls']} calls; "
              + ", ".join(f"{k} ${x['cost_usd']} ({x['calls']})" for k, x in v["by_seat"].items()) + "."]
    L += ["", f"Spend, panels total: ${sp['panels_total_usd']}; extractor: ${sp['extractor_usd']}.", "", END]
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
    return "# Mechanism Map P3a — report\n\n" + blk


def jtext(o):
    return json.dumps(o, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main():
    a = sys.argv[1:]
    g = gate_doc()
    files = [(GATE_OUT, jtext(g)), (ROUTES, jtext(routes_doc(g)))]
    if a[:1] != ["gate"]:
        m = metrics(g)
        files += [(OUT, jtext(m)), (REPORT, render_report(m))]
    if "--check" in a:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in files)
        print("p3a_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in files:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    c = g["calibration_v5"]
    print("gate", g["state"], "TF1", c["TF1"], "TF2", c["TF2"], "catch", {t: v["fraction"] for t, v in c["catch_per_type"].items()},
          "checks", g["checks"])


if __name__ == "__main__":
    main()
