"""P2b metrics and the generated block of runs/P2B/REPORT.md (HANDOFF-2026-10-05b T8). No model call.

    py -B discovery/mechmap/tools/p2b_report.py            # write runs/P2B/metrics.json and the REPORT.md block
    py -B discovery/mechmap/tools/p2b_report.py --check    # exit 1 when either is stale

Inputs: runs/P2B/calibration-sc-v2.jsonl, calibration-frame-v2.json and sc-calibration-v2/verdicts.jsonl (TF1,
TF2, catch per type, bars from va-v2.json); runs/P2B/va-sample-v2.jsonl and va-v2/verdicts.jsonl (per frame: n,
CLEARED, REJECTED, INSUFFICIENT apart, abstentions per seat, precision CLEARED/(CLEARED+REJECTED) with its Wilson
95% interval, the route's floor from thresholds-v1.json, BELOW_FLOOR or AT_OR_ABOVE_FLOOR, problem codes, text-slot
kinds), with the sensitivity (va-sensitivity-v2.json) beside it; vb-v2-result.json; chembl-check.json;
store/v2/manifest.json and quarantine-counts.json (store and admission counts); runs/P2B/retrieval/*.json (INDRA
stop reasons, UniProt catalytic-activity outcomes, full-text results); work/net-counts-p2b.json (live P2b requests
per host); runs/P2B/ledger.json (spend per seat). metrics.json carries the producing commit and no wall-clock time.
The prose of REPORT.md outside the generated block is written by hand.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p2_report import frac, problems, rj, rl, seat_abstentions, states, wilson  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUNS = os.path.join(MM, "runs", "P2B")
REG = os.path.join(MM, "registry")
STORE_V2 = os.path.join(MM, "store", "v2")
OUT = os.path.join(RUNS, "metrics.json")
REPORT = os.path.join(RUNS, "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/p2b_report.py) -->", "<!-- END GENERATED -->"
INPUTS = ["discovery/mechmap/runs/P2B/calibration-sc-v2.jsonl", "discovery/mechmap/runs/P2B/calibration-frame-v2.json",
          "discovery/mechmap/runs/P2B/sc-calibration-v2", "discovery/mechmap/runs/P2B/va-sample-v2.jsonl",
          "discovery/mechmap/runs/P2B/va-v2", "discovery/mechmap/runs/P2B/va-sensitivity-v2.json",
          "discovery/mechmap/runs/P2B/vb-v2-result.json", "discovery/mechmap/runs/P2B/chembl-check.json",
          "discovery/mechmap/runs/P2B/retrieval", "discovery/mechmap/runs/P2B/ledger.json", "discovery/mechmap/store/v2"]
# (metrics.json and REPORT.md are outputs, not inputs: committing them must not make them stale)


def opt(p):
    return rj(p) if os.path.exists(p) else None


def calibration():
    va = rj(os.path.join(REG, "va-v2.json"))["calibration"]
    items = {r["item_id"]: r for r in rl(os.path.join(RUNS, "calibration-sc-v2.jsonl"))}
    frame = opt(os.path.join(RUNS, "calibration-frame-v2.json")) or {}
    rows = [r for r in rl(os.path.join(RUNS, "sc-calibration-v2", "verdicts.jsonl")) if r["item_id"] in items]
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
    return {"items": len(items), "judged": len(rows), "pos": len(pos), "neg": len(neg), "TF1": tf1, "TF2": tf2,
            "catch_per_type": per, "pos_states": states(pos), "neg_states": states(neg), "frame": frame.get("steps"),
            "bars_met_as_measured": ok if complete else None, "bars": bars, "verdict": verdict,
            "abstentions": seat_abstentions(rows), "problem_codes": problems(rows)}


def va_frames():
    va = rj(os.path.join(REG, "va-v2.json"))
    floors = rj(os.path.join(REG, "thresholds-v1.json"))["precision_floors"]
    sample = rl(os.path.join(RUNS, "va-sample-v2.jsonl"))
    verdicts = {r["item_id"]: r for r in rl(os.path.join(RUNS, "va-v2", "verdicts.jsonl"))}
    sens = (opt(os.path.join(RUNS, "va-sensitivity-v2.json")) or {}).get("frames", {})
    out = {}
    for fr in va["frames"]:
        items = [s for s in sample if s["frame"] == fr["id"]]
        rows = [verdicts[s["item_id"]] for s in items if s["item_id"] in verdicts]
        st = states(rows)
        k, n = st["CLEARED"], st["CLEARED"] + st["REJECTED"]
        p = frac(k, n)
        floor = floors.get(fr["route"])
        complete = bool(items) and len(rows) == len(items)
        kinds = {}
        for s in items:
            kinds[s.get("text_slot")] = kinds.get(s.get("text_slot"), 0) + 1
        fb = [verdicts[s["item_id"]] for s in items if s.get("text_slot") == "ABSTRACT_FALLBACK" and s["item_id"] in verdicts]
        out[fr["id"]] = {"route": fr["route"], "n_planned": fr["n"], "n_drawn": len(items), "judged": len(rows), **st,
                         "precision": p, "wilson95": wilson(k, n), "floor": floor,
                         "floor_state": None if p is None else ("BELOW_FLOOR" if p < floor else "AT_OR_ABOVE_FLOOR"),
                         "state": "COMPLETE" if complete else ("NOT_DRAWN" if not items else "INCOMPLETE"),
                         "text_slot": dict(sorted((str(k2), v) for k2, v in kinds.items())),
                         "abstract_fallback_states": states(fb),
                         "abstentions": seat_abstentions(rows), "problem_codes": problems(rows),
                         "sensitivity": sens.get(fr["id"])}
    return out


def spend():
    led = opt(os.path.join(RUNS, "ledger.json"))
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
    man = rj(os.path.join(STORE_V2, "manifest.json"))
    qc = rj(os.path.join(STORE_V2, "quarantine-counts.json"))
    vb = rj(os.path.join(RUNS, "vb-v2-result.json"))
    cc = opt(os.path.join(RUNS, "chembl-check.json"))
    ret = os.path.join(RUNS, "retrieval")
    r2c = opt(os.path.join(ret, "r2-completion.json")) or {}
    uca = opt(os.path.join(ret, "uniprot-ca.json")) or {}
    ftr = opt(os.path.join(ret, "fulltext-retry.json")) or {}
    nc = opt(os.path.join(MM, "work", "net-counts-p2b.json"))
    pipe = man.get("pipeline", {})
    return {
        "schema": "mechmap/p2b/metrics/v1", "producing_commit": producing_commit(),
        "calibration": calibration(), "va": va_frames(),
        "vb": {"pass": vb["pass"], "found": vb["found"], "partial": vb["partial"], "missing": vb["missing"],
               "links": [{k: l.get(k) for k in ("id", "status", "match_level", "matching_by_route_verification", "matching_by_source", "noise_traversable")}
                         | {"n_matching": len(l["matching_statements"])} for l in vb["links"]]},
        "chembl_check": None if cc is None else {k: cc[k] for k in ("statements_checked", "by_kind_result", "n_mismatches", "all_confirmed")},
        "store": {k: man[k] for k in ("admitted", "quarantined", "c_side", "admitted_by_route", "admitted_by_verification", "admitted_by_scope",
                                      "admitted_by_species", "admitted_by_source", "admitted_by_relation", "admission_r2_by_reason",
                                      "admitted_for_use", "admitted_for_use_by_route", "admitted_for_use_by_verification")},
        "store_pipeline_new": {k: v for k, v in sorted(pipe.items()) if k.startswith(("candidates", "p7_", "chebi_", "conversion_", "pmids_cited_new"))},
        "quarantine_by_route_reason": qc["by_route_reason"],
        "indra_completion": {"by_stop": r2c.get("by_stop"), "new_pages": r2c.get("new_pages"), "new_statements": r2c.get("new_statements"),
                             "finished": r2c.get("finished")},
        "uniprot_ca": {"accessions": uca.get("accessions"), "by_outcome": uca.get("by_outcome"), "by_direction": uca.get("by_direction")},
        "fulltext_retry": {"articles": len(ftr.get("pmcids") or []), "pmc_batches": len(ftr.get("pmc_batches") or []),
                           "epmc_asked": len(ftr.get("epmc_asked") or []), "by_outcome": ftr.get("by_outcome"),
                           "fulltexts_with_firewall_term": ftr.get("fulltexts_with_firewall_term")},
        "requests_per_host": dict(sorted(nc["requests"].items())) if nc else None, "spend": spend(),
    }


def esc(s):
    return str(s).replace("|", "\\|")


def block(m):
    L = [BEGIN, "", "| Calibration v2 | Value |", "|---|---|"]
    c = m["calibration"]
    L += [f"| verdict | {c['verdict']} |", f"| items judged | {c['judged']} of {c['items']} (POS {c['pos']}, NEG {c['neg']}) |",
          f"| TF1 (POS cleared) | {c['TF1']} (bar {c['bars']['TF1_pos_cleared_min']}) |",
          f"| TF2 (NEG not cleared) | {c['TF2']} (bar {c['bars']['TF2_neg_not_cleared_min']}) |"]
    for t, v in c["catch_per_type"].items():
        L.append(f"| catch {t} | {v['caught']}/{v['n']} = {v['fraction']} (bar {c['bars']['per_type_min_fraction']}) |")
    if c.get("frame"):
        L.append("| frame steps | " + esc(", ".join(f"{k} {v}" for k, v in c["frame"].items())) + " |")
    L += ["", "| V-A v2 frame | n | CLEARED | REJECTED | INSUFFICIENT | precision | Wilson 95% | floor | state | sensitivity (P2 items admitted) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for fid, f in m["va"].items():
        s = f.get("sensitivity") or {}
        sen = f"{s.get('precision')} over {s.get('judged_admitted')}" if s else "—"
        L.append(f"| {fid} | {f['n_drawn']} | {f['CLEARED']} | {f['REJECTED']} | {f['INSUFFICIENT']} | {f['precision']} | {f['wilson95']} | "
                 f"{f['floor']} | {f['floor_state'] or f['state']} | {sen} |")
    for fid, f in m["va"].items():
        if f["problem_codes"]:
            L += ["", f"Problem codes, {fid} (seat:code count): " + ", ".join(f"{k} {v}" for k, v in f["problem_codes"].items()) + "."]
    if c["problem_codes"]:
        L += ["", "Problem codes, calibration v2 (seat:code count): " + ", ".join(f"{k} {v}" for k, v in c["problem_codes"].items()) + "."]
    L += ["", "| V-B v2 link | status | match | matching (route\\|verification) | noise |", "|---|---|---|---|---|"]
    for l in m["vb"]["links"]:
        mv = ", ".join(f"{esc(k)} {v}" for k, v in (l["matching_by_route_verification"] or {}).items()) or "—"
        L.append(f"| {l['id']} | {l['status']} | {l['match_level'] or '—'} | {mv} | {l['noise_traversable']} |")
    cc = m["chembl_check"]
    if cc:
        L += ["", f"ChEMBL check: {cc['statements_checked']} statements; " + ", ".join(f"{k} {v}" for k, v in cc["by_kind_result"].items())
              + f"; mismatches {cc['n_mismatches']}."]
    s = m["store"]
    L += ["", f"Store v2: {s['admitted']} admitted, {s['quarantined']} quarantined, {s['c_side']} C-side; admitted for use {s['admitted_for_use']} ("
          + ", ".join(f"{k} {v}" for k, v in s["admitted_for_use_by_verification"].items()) + "). R2 admission: "
          + ", ".join(f"{k} {v}" for k, v in s["admission_r2_by_reason"].items()) + ".",
          "", "INDRA completion stop reasons: " + ", ".join(f"{k} {v}" for k, v in (m["indra_completion"]["by_stop"] or {}).items())
          + f"; new pages {m['indra_completion']['new_pages']}.",
          "", "UniProt catalytic activity: " + ", ".join(f"{k} {v}" for k, v in (m["uniprot_ca"]["by_outcome"] or {}).items()) + ".",
          "", "Full-text retry: " + ", ".join(f"{k} {v}" for k, v in (m["fulltext_retry"]["by_outcome"] or {}).items())
          + "; " + ", ".join(f"{k} {v}" for k, v in m["store_pipeline_new"].items() if k.startswith("p7_")) + ".",
          "", "P2b requests per host: " + (", ".join(f"{k} {v}" for k, v in m["requests_per_host"].items()) if m["requests_per_host"] else "—") + "."]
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
            cur = f.read()
        if BEGIN in cur and END in cur:
            pre = cur.split(BEGIN)[0]
            post = cur.split(END, 1)[1].lstrip("\n")
            return pre + blk + ("\n" + post if post else "")
        return cur.rstrip("\n") + "\n\n" + blk
    return "# Mechanism Map P2b — report\n\n" + blk


def main():
    m = metrics()
    txt = json.dumps(m, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    rep = render_report(m)
    if sys.argv[1:] == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == txt
        ok = ok and os.path.exists(REPORT) and open(REPORT, encoding="utf-8").read() == rep
        print("p2b_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    os.makedirs(RUNS, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write(rep)
    print("calibration", m["calibration"]["verdict"], "TF1", m["calibration"]["TF1"], "TF2", m["calibration"]["TF2"])
    for fid, f in m["va"].items():
        print(fid, f["state"], f["precision"], f["wilson95"], "floor", f["floor"], f["floor_state"])


if __name__ == "__main__":
    main()
