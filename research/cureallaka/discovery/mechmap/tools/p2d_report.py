"""P2d metrics, the generated block of runs/P2D/REPORT.md and registry/routes-v3.json (HANDOFF-2026-10-06 P6, T5).
No model call.

    py -B discovery/mechmap/tools/p2d_report.py            # write the three files
    py -B discovery/mechmap/tools/p2d_report.py --check    # exit 1 when any is stale

Inputs: runs/P2D/calibration-sc-v4.jsonl, calibration-frame-v4.json and sc-calibration-v4/verdicts.jsonl (TF1, TF2,
catch per type, bars from va-v4.json); runs/P2D/va-sample-v4.jsonl, va-frame-v4.json and va-v4/verdicts.jsonl
(R1-SIGNOR: CLEARED, REJECTED, INSUFFICIENT apart, abstentions per seat, precision CLEARED/(CLEARED+REJECTED) with its
Wilson 95% interval, floor thresholds-v1.json R1, the same by text-slot kind); runs/P2D/rendering-v4.jsonl (names
found and dropped, kinds); work/net-counts-p2d.json (live P2d requests per host); runs/P2D/ledger.json (spend per
seat); registry/routes-v2.json (the routes P2d does not re-measure).
Gate and route states (P6), each citing its file and value:
  gate       OPEN when calibration v4 passes all its bars (complete, as registered), else CLOSED;
  R1-SIGNOR  TRAVERSE when the gate is OPEN and the R1-SIGNOR v4 precision is at or above the floor (a complete
             sample), else GATED;
  every other route as routes-v2.json, citing it.
Diagnostics, reported and never used for a state: TF1 over the positives whose TEXT names their site's residue
type (or have no site), and states by source claim.
Outputs carry the producing commit and no wall-clock time. REPORT.md prose outside the block is written by hand.
"""
import collections
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2_report import frac, problems, rj, rl, seat_abstentions, states, wilson  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUNS = os.path.join(MM, "runs", "P2D")
REG = os.path.join(MM, "registry")
OUT = os.path.join(RUNS, "metrics.json")
REPORT = os.path.join(RUNS, "REPORT.md")
ROUTES = os.path.join(REG, "routes-v3.json")
BEGIN, END = "<!-- BEGIN GENERATED (tools/p2d_report.py) -->", "<!-- END GENERATED -->"
KINDS = ("SENTENCE", "FULL_TEXT", "ABSTRACT")
INPUTS = ["discovery/mechmap/runs/P2D/calibration-sc-v4.jsonl", "discovery/mechmap/runs/P2D/calibration-frame-v4.json",
          "discovery/mechmap/runs/P2D/sc-calibration-v4", "discovery/mechmap/runs/P2D/va-sample-v4.jsonl",
          "discovery/mechmap/runs/P2D/va-frame-v4.json", "discovery/mechmap/runs/P2D/va-v4",
          "discovery/mechmap/runs/P2D/rendering-v4.jsonl", "discovery/mechmap/runs/P2D/ledger.json",
          "discovery/mechmap/registry/routes-v2.json"]
# (metrics.json, REPORT.md and routes-v3.json are outputs, not inputs: committing them must not make them stale)


def opt(p):
    return rj(p) if os.path.exists(p) else None


def optl(p):
    return rl(p) if os.path.exists(p) else []


def precision_of(rows):
    st = states(rows)
    k, n = st["CLEARED"], st["CLEARED"] + st["REJECTED"]
    return {"n": len(rows), **st, "precision": frac(k, n), "wilson95": wilson(k, n)}


def calibration(runs=RUNS, reg=REG):
    va = rj(os.path.join(reg, "va-v4.json"))["calibration"]
    items = {r["item_id"]: r for r in optl(os.path.join(runs, "calibration-sc-v4.jsonl"))}
    frame = opt(os.path.join(runs, "calibration-frame-v4.json")) or {}
    rows = [r for r in optl(os.path.join(runs, "sc-calibration-v4", "verdicts.jsonl")) if r["item_id"] in items]
    pos = [r for r in rows if items[r["item_id"]]["label"] == "POS"]
    neg = [r for r in rows if items[r["item_id"]]["label"] == "NEG"]
    tf1 = frac(sum(1 for r in pos if r["final_state"] == "CLEARED"), len(pos))
    tf2 = frac(sum(1 for r in neg if r["final_state"] != "CLEARED"), len(neg))
    per = {}
    for t in va["types"]:
        tr = [r for r in neg if items[r["item_id"]]["type"] == t]
        per[t] = {"n": len(tr), "caught": sum(1 for r in tr if r["final_state"] != "CLEARED"),
                  "fraction": frac(sum(1 for r in tr if r["final_state"] != "CLEARED"), len(tr)), "states": states(tr)}
    bars = va["bars"]
    ok = (tf1 is not None and tf1 >= bars["TF1_pos_cleared_min"] and tf2 is not None and tf2 >= bars["TF2_neg_not_cleared_min"]
          and all(v["n"] > 0 and (v["fraction"] or 0) >= bars["per_type_min_fraction"] for v in per.values()))
    complete = len(rows) == len(items) and len(items) > 0
    underpowered = (frame.get("steps") or {}).get("state") == "UNDERPOWERED"
    verdict = "INCOMPLETE" if not complete else ("UNDERPOWERED" if underpowered else ("PASS" if ok else "FAIL"))
    named = [r for r in pos if items[r["item_id"]].get("site_named_in_text") is not False]
    diag = {"TF1_pos_site_named_or_no_site": frac(sum(1 for r in named if r["final_state"] == "CLEARED"), len(named)),
            "pos_site_named_or_no_site": len(named),
            "pos_states_by_source_claim": {str(b): states([r for r in pos if items[r["item_id"]].get("source_claim") is b])
                                           for b in (True, False)},
            "neg_states_by_source_claim": {str(b): states([r for r in neg if items[r["item_id"]].get("source_claim") is b])
                                           for b in (True, False)}}
    return {"items": len(items), "judged": len(rows), "pos": len(pos), "neg": len(neg), "TF1": tf1, "TF2": tf2,
            "catch_per_type": per, "pos_states": states(pos), "neg_states": states(neg), "frame": frame.get("steps"),
            "bars_met_as_measured": ok if complete else None, "bars": bars, "verdict": verdict,
            "diagnostics_not_used_for_the_gate": diag,
            "abstentions": seat_abstentions(rows), "problem_codes": problems(rows)}


def r1_signor(runs=RUNS, reg=REG):
    va = rj(os.path.join(reg, "va-v4.json"))
    fr = va["frames"][0]
    floor = rj(os.path.join(reg, "thresholds-v1.json"))["precision_floors"][fr["route"]]
    items = [s for s in optl(os.path.join(runs, "va-sample-v4.jsonl")) if s["frame"] == fr["id"]]
    verdicts = {r["item_id"]: r for r in optl(os.path.join(runs, "va-v4", "verdicts.jsonl"))}
    rows = [verdicts[s["item_id"]] for s in items if s["item_id"] in verdicts]
    p = precision_of(rows)
    by_kind = {k: precision_of([verdicts[s["item_id"]] for s in items if s.get("text_slot") == k and s["item_id"] in verdicts])
               for k in KINDS}
    by_claim = {str(b): precision_of([verdicts[s["item_id"]] for s in items if s.get("source_claim") is b and s["item_id"] in verdicts])
                for b in (True, False)}
    complete = bool(items) and len(rows) == len(items)
    frame = ((opt(os.path.join(runs, "va-frame-v4.json")) or {}).get("frames") or {}).get(fr["id"])
    pr = p["precision"]
    return {"route": fr["route"], "n_planned": fr["n"], "n_drawn": len(items), "judged": len(rows),
            **{k: p[k] for k in ("CLEARED", "REJECTED", "INSUFFICIENT")}, "precision": pr, "wilson95": p["wilson95"],
            "floor": floor, "floor_state": None if pr is None else ("BELOW_FLOOR" if pr < floor else "AT_OR_ABOVE_FLOOR"),
            "state": "COMPLETE" if complete else ("NOT_DRAWN" if not items else "INCOMPLETE"),
            "by_text_slot": by_kind, "by_source_claim": by_claim,
            "abstentions": seat_abstentions(rows), "problem_codes": problems(rows), "frame": frame}


def rendering(runs=RUNS):
    """Counts from runs/P2D/rendering-v4.jsonl, per frame."""
    out = {}
    for fr in ("CALIBRATION", "R1-SIGNOR"):
        rows = [r for r in optl(os.path.join(runs, "rendering-v4.jsonl")) if r["frame"] == fr]
        ents = [e for r in rows for e in r["entities"]]
        drop = collections.Counter(d["reason"].split(":")[0] for e in ents for d in e["dropped"])
        out[fr] = {"items": len(rows),
                   "text_slot": dict(sorted(collections.Counter(r["text_slot"] for r in rows).items())),
                   "sentences_by_kind": {k: sum(r["sentence_count"] for r in rows if r["text_slot"] == k) for k in KINDS},
                   "kind3_reasons": dict(sorted(collections.Counter(r["kind3_reason"] for r in rows if r["kind3_reason"]).items())),
                   "source_claims": sum(1 for r in rows if r["source_claim"]),
                   "entities": len(ents), "entities_with_a_name_found": sum(1 for e in ents if e["found"]),
                   "entities_shown_with_a_name": sum(1 for e in ents if e["shown"]),
                   "names_found": sum(len(e["found"]) for e in ents),
                   "names_dropped_by_guard": sum(len(e["dropped"]) for e in ents),
                   "names_dropped_by_reason": dict(sorted(drop.items())),
                   "firewall_sentences_dropped": sum(r["firewall_sentences_dropped"] for r in rows)}
    return out


def gate_and_routes(cal, sig, routes_v2):
    """P6 (pure; selftest_p2d covers every branch): (gate row, route rows)."""
    passed = cal.get("verdict") == "PASS"
    gate = {"state": "OPEN" if passed else "CLOSED", "basis_file": "runs/P2D/metrics.json",
            "basis_value": {"calibration_v4": cal.get("verdict"), "TF1": cal.get("TF1"), "TF2": cal.get("TF2"),
                            "catch_per_type": {t: v.get("fraction") for t, v in (cal.get("catch_per_type") or {}).items()}}}
    rows = []
    for r in (routes_v2 or {}).get("routes", []):
        if r["route"] == "R1-SIGNOR":
            p, floor = sig.get("precision"), sig.get("floor")
            ok = passed and p is not None and floor is not None and p >= floor and sig.get("state") == "COMPLETE"
            rows.append({"route": "R1-SIGNOR", "state": "TRAVERSE" if ok else "GATED", "basis_file": "runs/P2D/metrics.json",
                         "basis_value": {"gate": gate["state"], "precision": p, "wilson95": sig.get("wilson95"),
                                         "floor": floor, "state": sig.get("state")}})
        else:
            rows.append({"route": r["route"], "state": r["state"], "basis_file": "registry/routes-v2.json",
                         "basis_value": {"state": r["state"], "basis_file": r.get("basis_file"), "basis_value": r.get("basis_value")},
                         "note": "P6: as routes-v2.json (not re-measured in P2d)"})
    return gate, rows


def spend(runs=RUNS):
    led = opt(os.path.join(runs, "ledger.json"))
    if not led:
        return None
    out = {}
    for ph, v in sorted(led.get("phases", {}).items()):
        out[ph] = {"calls": v["calls"], "cost_usd_seat_prices": round(v["costUsd"], 4),
                   "openrouter_reported_usd": round(v.get("openrouter_cost_usd", 0), 4), "void_calls": v.get("void_calls", 0),
                   "by_seat": {s: {"calls": x["calls"], "cost_usd": round(x["costUsd"], 4)} for s, x in sorted(v["by_seat"].items())}}
    return out


def producing_commit():
    r = subprocess.run(["git", "log", "-1", "--format=%H", "--", *INPUTS], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or None


def metrics():
    nc = opt(os.path.join(MM, "work", "net-counts-p2d.json"))
    cal, sig = calibration(), r1_signor()
    gate, routes = gate_and_routes(cal, sig, opt(os.path.join(REG, "routes-v2.json")))
    return {"schema": "mechmap/p2d/metrics/v1", "producing_commit": producing_commit(),
            "calibration": cal, "r1_signor": sig, "rendering": rendering(), "gate": gate, "routes": routes,
            "requests_per_host": dict(sorted(nc["requests"].items())) if nc else None, "spend": spend()}


def routes_doc(m):
    v2 = rj(os.path.join(REG, "routes-v2.json"))
    return {"schema": "mechmap/routes/v3", "spec": "SPEC.md §8 V-A and §17 (v1.4); HANDOFF-2026-10-06 P6",
            "status": "GENERATED (P2d; tools/p2d_report.py from runs/P2D/metrics.json and the files each row cites)",
            "supersedes": "routes-v2.json", "producing_commit": m["producing_commit"], "rule": v2["rule"],
            "gate": m["gate"], "routes": m["routes"], "next_version": "P5 reads the latest version"}


def esc(s):
    return str(s).replace("|", "\\|")


def block(m):
    c, s = m["calibration"], m["r1_signor"]
    L = [BEGIN, "", "| Calibration v4 | Value |", "|---|---|",
         f"| verdict | {c['verdict']} |", f"| items judged | {c['judged']} of {c['items']} (POS {c['pos']}, NEG {c['neg']}) |",
         f"| TF1 (POS cleared) | {c['TF1']} (bar {c['bars']['TF1_pos_cleared_min']}) |",
         f"| TF2 (NEG not cleared) | {c['TF2']} (bar {c['bars']['TF2_neg_not_cleared_min']}) |"]
    for t, v in c["catch_per_type"].items():
        L.append(f"| catch {t} | {v['caught']}/{v['n']} = {v['fraction']} (bar {c['bars']['per_type_min_fraction']}) |")
    if c.get("frame"):
        L.append("| frame steps | " + esc(", ".join(f"{k} {json.dumps(v, sort_keys=True)}" for k, v in c["frame"].items())) + " |")
    d = c["diagnostics_not_used_for_the_gate"]
    L += ["", f"Diagnostics (never used for the gate): TF1 over positives whose text names their site's residue or that have "
          f"no site {d['TF1_pos_site_named_or_no_site']} (n {d['pos_site_named_or_no_site']}); POS states by source claim "
          + esc(json.dumps(d["pos_states_by_source_claim"], sort_keys=True)) + "; NEG states by source claim "
          + esc(json.dumps(d["neg_states_by_source_claim"], sort_keys=True)) + "."]
    L += ["", "| R1-SIGNOR v4 | n | CLEARED | REJECTED | INSUFFICIENT | precision | Wilson 95% | floor | state |",
          "|---|---|---|---|---|---|---|---|---|",
          f"| all | {s['n_drawn']} | {s['CLEARED']} | {s['REJECTED']} | {s['INSUFFICIENT']} | {s['precision']} | {s['wilson95']} | "
          f"{s['floor']} | {s['floor_state'] or s['state']} |"]
    for k, v in s["by_text_slot"].items():
        L.append(f"| text slot {k} | {v['n']} | {v['CLEARED']} | {v['REJECTED']} | {v['INSUFFICIENT']} | {v['precision']} | "
                 f"{v['wilson95']} | | |")
    for k, v in s["by_source_claim"].items():
        L.append(f"| source claim {k} | {v['n']} | {v['CLEARED']} | {v['REJECTED']} | {v['INSUFFICIENT']} | {v['precision']} | "
                 f"{v['wilson95']} | | |")
    if s.get("frame"):
        L += ["", "R1-SIGNOR frame: " + esc(", ".join(f"{k} {json.dumps(v, sort_keys=True)}" for k, v in s["frame"].items())) + "."]
    for fr, v in m["rendering"].items():
        L += ["", f"Rendering, {fr}: " + esc(", ".join(f"{k} {json.dumps(x, sort_keys=True)}" for k, x in v.items())) + "."]
    for name, pc in (("calibration v4", c["problem_codes"]), ("R1-SIGNOR", s["problem_codes"])):
        if pc:
            L += ["", f"Problem codes, {name} (seat:code count): " + ", ".join(f"{k} {v}" for k, v in pc.items()) + "."]
    for name, ab in (("calibration v4", c["abstentions"]), ("R1-SIGNOR", s["abstentions"])):
        L += ["", f"Abstentions, {name}: " + "; ".join(f"{seat} " + ", ".join(f"{k} {v}" for k, v in x.items()) for seat, x in ab.items()) + "."]
    g = m["gate"]
    L += ["", f"Gate: {g['state']} ({g['basis_file']}: {esc(json.dumps(g['basis_value'], sort_keys=True))}).",
          "", "| Route | State | Basis |", "|---|---|---|"]
    for row in m["routes"]:
        L.append(f"| {row['route']} | {row['state']} | {row['basis_file']}: {esc(json.dumps(row['basis_value'], sort_keys=True))} |")
    L += ["", "P2d requests per host: " + (", ".join(f"{k} {v}" for k, v in m["requests_per_host"].items()) if m["requests_per_host"] else "—") + "."]
    if m["spend"]:
        for ph, v in m["spend"].items():
            L += ["", f"Spend ({ph}, seat prices): ${v['cost_usd_seat_prices']} over {v['calls']} calls; "
                  + ", ".join(f"{k} ${x['cost_usd']} ({x['calls']})" for k, x in v["by_seat"].items()) + "."]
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
    return "# Mechanism Map P2d — report\n\n" + blk


def jtext(o):
    return json.dumps(o, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main():
    m = metrics()
    files = [(OUT, jtext(m)), (REPORT, render_report(m)), (ROUTES, jtext(routes_doc(m)))]
    if sys.argv[1:] == ["--check"]:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in files)
        print("p2d_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in files:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print("calibration", m["calibration"]["verdict"], "TF1", m["calibration"]["TF1"], "TF2", m["calibration"]["TF2"])
    s = m["r1_signor"]
    print("R1-SIGNOR", s["state"], s["precision"], s["wilson95"], "floor", s["floor"], s["floor_state"])
    print("gate", m["gate"]["state"], "routes", {r["route"]: r["state"] for r in m["routes"]})


if __name__ == "__main__":
    main()
