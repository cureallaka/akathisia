"""P2 metrics and the generated block of runs/P2/REPORT.md (HANDOFF-2026-10-05 T9). No model call.

    py -B discovery/mechmap/tools/p2_report.py            # write runs/P2/metrics.json and the REPORT.md block
    py -B discovery/mechmap/tools/p2_report.py --check    # exit 1 when either is stale

Inputs: runs/P2/calibration-sc-v1.jsonl and sc-calibration/verdicts.jsonl (TF1, TF2, catch per type,
bars from va-v1.json); runs/P2/va-sample-v1.jsonl and va/verdicts.jsonl (per frame: n, CLEARED,
REJECTED, INSUFFICIENT, abstentions per seat, precision CLEARED/(CLEARED+REJECTED) with its Wilson 95%
interval, the route's floor from thresholds-v1.json and BELOW_FLOOR; strata by scope, species and
source_api; seat problem codes); runs/P2/vb-v1-result.json; store/manifest.json and
store/quarantine-counts.json; work/net-counts.json (live requests per host); runs/P2/ledger.json (spend
per seat). metrics.json carries the producing commit (the last commit touching these inputs) and no
wall-clock time. The REPORT.md prose outside the generated block is written by hand.
"""
import collections
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUNS = os.path.join(MM, "runs", "P2")
REG = os.path.join(MM, "registry")
OUT = os.path.join(RUNS, "metrics.json")
REPORT = os.path.join(RUNS, "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/p2_report.py) -->", "<!-- END GENERATED -->"
INPUTS = ["discovery/mechmap/runs/P2/calibration-sc-v1.jsonl", "discovery/mechmap/runs/P2/sc-calibration",
          "discovery/mechmap/runs/P2/va-sample-v1.jsonl", "discovery/mechmap/runs/P2/va", "discovery/mechmap/runs/P2/vb-v1-result.json",
          "discovery/mechmap/store", "discovery/mechmap/runs/P2/ledger.json"]


def rj(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def rl(p):
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def frac(k, n):
    return round(k / n, 4) if n else None


def seat_abstentions(rows):
    out = {}
    for seat in ("j1", "j2", "arbiter"):
        rs = [r[seat] for r in rows if r.get(seat)]
        out[seat] = {"calls_recorded": len(rs), "cannot_determine": sum(1 for s in rs if s["verdict"] == "CANNOT_DETERMINE"),
                     "filtered": sum(1 for s in rs if s.get("filtered")), "quote_invalid": sum(1 for s in rs if s.get("quote_invalid")),
                     "unparseable": sum(1 for s in rs if s.get("unparseable"))}
    return out


def problems(rows):
    c = collections.Counter()
    for r in rows:
        for seat in ("j1", "j2", "arbiter"):
            if r.get(seat) and r[seat].get("problem"):
                c[f"{seat}:{r[seat]['problem']}"] += 1
    return dict(sorted(c.items()))


def states(rows):
    c = collections.Counter(r["final_state"] for r in rows)
    return {s: c.get(s, 0) for s in ("CLEARED", "REJECTED", "INSUFFICIENT")}


def calibration():
    va = rj(os.path.join(REG, "va-v1.json"))["calibration"]
    items = {r["item_id"]: r for r in rl(os.path.join(RUNS, "calibration-sc-v1.jsonl"))}
    rows = [r for r in rl(os.path.join(RUNS, "sc-calibration", "verdicts.jsonl")) if r["item_id"] in items]
    pos = [r for r in rows if items[r["item_id"]]["label"] == "POS"]
    neg = [r for r in rows if items[r["item_id"]]["label"] == "NEG"]
    tf1 = frac(sum(1 for r in pos if r["final_state"] == "CLEARED"), len(pos))
    tf2 = frac(sum(1 for r in neg if r["final_state"] != "CLEARED"), len(neg))
    per = {}
    for t in va["types"]:
        tr = [r for r in neg if items[r["item_id"]]["type"] == t]
        per[t] = {"n": len(tr), "caught": sum(1 for r in tr if r["final_state"] != "CLEARED"),
                  "fraction": frac(sum(1 for r in tr if r["final_state"] != "CLEARED"), len(tr)), **{"states": states(tr)}}
    bars = va["bars"]
    ok = (tf1 is not None and tf1 >= bars["TF1_pos_cleared_min"] and tf2 is not None and tf2 >= bars["TF2_neg_not_cleared_min"]
          and all(v["n"] == 0 or (v["fraction"] or 0) >= bars["per_type_min_fraction"] for v in per.values()))
    complete = len(rows) == len(items) and len(items) > 0
    n_pos = sum(1 for r in items.values() if r["label"] == "POS")
    n_neg = sum(1 for r in items.values() if r["label"] == "NEG")
    design_met = n_pos == va["pos"] and n_neg == va["neg_per_type"] * len(va["types"])
    verdict = "INCOMPLETE" if not complete else ("UNDERPOWERED" if not design_met else ("PASS" if ok else "FAIL"))
    return {"items": len(items), "judged": len(rows), "pos": len(pos), "neg": len(neg), "TF1": tf1, "TF2": tf2,
            "catch_per_type": per, "pos_states": states(pos), "neg_states": states(neg),
            "site_fallback_items": sum(1 for r in items.values() if r.get("fallback")),
            "design": {"pos": va["pos"], "neg": va["neg_per_type"] * len(va["types"]), "drawn_pos": n_pos, "drawn_neg": n_neg, "met": design_met},
            "bars_met_as_measured": ok if complete else None,
            "bars": bars, "verdict": verdict,
            "abstentions": seat_abstentions(rows), "problem_codes": problems(rows)}


def va_frames():
    va = rj(os.path.join(REG, "va-v1.json"))
    floors = rj(os.path.join(REG, "thresholds-v1.json"))["precision_floors"]
    sample = rl(os.path.join(RUNS, "va-sample-v1.jsonl"))
    verdicts = {r["item_id"]: r for r in rl(os.path.join(RUNS, "va", "verdicts.jsonl"))}
    out = {}
    for fr in va["frames"]:
        items = [s for s in sample if s["frame"] == fr["id"]]
        rows = [verdicts[s["item_id"]] for s in items if s["item_id"] in verdicts]
        st = states(rows)
        k, n = st["CLEARED"], st["CLEARED"] + st["REJECTED"]
        p = frac(k, n)
        floor = floors.get(fr["route"])
        strata = {}
        for key in ("scope", "species", "source_api"):
            g = collections.defaultdict(list)
            for s in items:
                if s["item_id"] in verdicts and s.get(key) is not None:
                    g[s[key]].append(verdicts[s["item_id"]])
            strata[key] = {v: {**states(rs), "precision": frac(states(rs)["CLEARED"], states(rs)["CLEARED"] + states(rs)["REJECTED"])}
                           for v, rs in sorted(g.items())}
        out[fr["id"]] = {"route": fr["route"], "n_planned": fr["n"], "n_drawn": len(items), "judged": len(rows), **st,
                         "precision": p, "wilson95": wilson(k, n), "floor": floor,
                         "below_floor": (p is not None and floor is not None and p < floor),
                         "state": "NOT_JUDGED" if fr["n"] == 0 else ("COMPLETE" if items and len(rows) == len(items) else "INCOMPLETE"),
                         "abstentions": seat_abstentions(rows), "problem_codes": problems(rows), "strata": strata}
    return out


def spend():
    p = os.path.join(RUNS, "ledger.json")
    if not os.path.exists(p):
        return None
    led = rj(p)
    out = {}
    for ph, v in sorted(led.get("phases", {}).items()):
        out[ph] = {"calls": v["calls"], "cost_usd_seat_prices": round(v["costUsd"], 4), "openrouter_reported_usd": round(v.get("openrouter_cost_usd", 0), 4),
                   "void_calls": v.get("void_calls", 0),
                   "by_seat": {s: {"calls": x["calls"], "cost_usd": round(x["costUsd"], 4)} for s, x in sorted(v["by_seat"].items())}}
    return out


def producing_commit():
    r = subprocess.run(["git", "log", "-1", "--format=%H", "--", *INPUTS], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or None


def metrics():
    man = rj(os.path.join(MM, "store", "manifest.json"))
    qc = rj(os.path.join(MM, "store", "quarantine-counts.json"))
    vb = rj(os.path.join(RUNS, "vb-v1-result.json"))
    nc = os.path.join(MM, "work", "net-counts.json")
    req = rj(nc)["requests"] if os.path.exists(nc) else None
    return {
        "schema": "mechmap/p2/metrics/v1", "producing_commit": producing_commit(),
        "calibration": calibration(), "va": va_frames(),
        "vb": {"pass": vb["pass"], "found": vb["found"], "partial": vb["partial"], "missing": vb["missing"],
               "links": [{k: l[k] for k in ("id", "status", "match_level", "matching_by_route_verification", "noise_traversable")} | {"n_matching": len(l["matching_statements"])} for l in vb["links"]]},
        "store": {k: man[k] for k in ("admitted", "quarantined", "c_side", "admitted_by_route", "admitted_by_verification", "admitted_by_scope",
                                      "admitted_by_species", "admitted_by_source")},
        "quarantine_by_route_reason": qc["by_route_reason"], "r2_dropped_database_evidence": qc["r2_dropped_database_evidence"],
        "requests_per_host": dict(sorted(req.items())) if req else None, "spend": spend(),
    }


def block(m):
    L = [BEGIN, "", "| Calibration | Value |", "|---|---|"]
    c = m["calibration"]
    L += [f"| verdict | {c['verdict']} |", f"| TF1 (POS cleared) | {c['TF1']} (bar {c['bars']['TF1_pos_cleared_min']}) |",
          f"| TF2 (NEG not cleared) | {c['TF2']} (bar {c['bars']['TF2_neg_not_cleared_min']}) |"]
    for t, v in c["catch_per_type"].items():
        L.append(f"| catch {t} | {v['caught']}/{v['n']} = {v['fraction']} (bar {c['bars']['per_type_min_fraction']}) |")
    L += ["", "| V-A frame | n | CLEARED | REJECTED | INSUFFICIENT | precision | Wilson 95% | floor | below floor |", "|---|---|---|---|---|---|---|---|---|"]
    for fid, f in m["va"].items():
        L.append(f"| {fid} | {f['n_drawn']} | {f['CLEARED']} | {f['REJECTED']} | {f['INSUFFICIENT']} | {f['precision']} | {f['wilson95']} | {f['floor']} | "
                 f"{'BELOW_FLOOR' if f['below_floor'] else ('NOT_JUDGED' if f['state'] == 'NOT_JUDGED' else 'no')} |")
    L += ["", "| V-B link | status | match | matching (route\\|verification) | noise |", "|---|---|---|---|---|"]
    for l in m["vb"]["links"]:
        mv = ", ".join(f"{k} {v}" for k, v in l["matching_by_route_verification"].items()) or "—"
        L.append(f"| {l['id']} | {l['status']} | {l['match_level'] or '—'} | {mv} | {l['noise_traversable']} |")
    s = m["store"]
    L += ["", f"Store: {s['admitted']} admitted, {s['quarantined']} quarantined, {s['c_side']} C-side. "
          + "By route and verification: " + ", ".join(f"{k} {v}" for k, v in s["admitted_by_verification"].items()) + ". "
          + "By scope: " + ", ".join(f"{k} {v}" for k, v in s["admitted_by_scope"].items()) + ".",
          "", "Quarantine by route and reason: " + ", ".join(f"{k} {v}" for k, v in m["quarantine_by_route_reason"].items()) + ".",
          "", "Requests per host: " + (", ".join(f"{k} {v}" for k, v in m["requests_per_host"].items()) if m["requests_per_host"] else "—") + "."]
    if m["spend"]:
        for ph, v in m["spend"].items():
            L.append("")
            L.append(f"Spend ({ph}, seat prices): ${v['cost_usd_seat_prices']} over {v['calls']} calls; "
                     + ", ".join(f"{k} ${x['cost_usd']} ({x['calls']})" for k, x in v["by_seat"].items()) + ".")
    L += ["", END]
    return "\n".join(L) + "\n"


def render_report(m):
    blk = block(m)
    if os.path.exists(REPORT):
        with open(REPORT, encoding="utf-8") as f:
            cur = f.read()
        if BEGIN in cur and END in cur:
            pre = cur.split(BEGIN)[0]
            post = cur.split(END, 1)[1].lstrip("\n")
            return pre + blk + ("\n" + post if post else "")
        return cur.rstrip("\n") + "\n\n" + blk
    return "# Mechanism Map P2 — report\n\n" + blk


def main():
    m = metrics()
    txt = json.dumps(m, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    rep = render_report(m)
    if sys.argv[1:] == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == txt
        ok = ok and os.path.exists(REPORT) and open(REPORT, encoding="utf-8").read() == rep
        print("p2_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write(rep)
    print("calibration", m["calibration"]["verdict"], "TF1", m["calibration"]["TF1"], "TF2", m["calibration"]["TF2"])
    for fid, f in m["va"].items():
        print(fid, f["state"], f["precision"], f["wilson95"], "floor", f["floor"], "BELOW_FLOOR" if f["below_floor"] else "")


if __name__ == "__main__":
    main()
