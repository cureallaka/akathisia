"""P2c metrics, the generated block of runs/P2C/REPORT.md and registry/routes-v2.json (HANDOFF-2026-10-05c P7, T7).
No model call.

    py -B discovery/mechmap/tools/p2c_report.py            # write the three files
    py -B discovery/mechmap/tools/p2c_report.py --check    # exit 1 when any is stale

Inputs: runs/P2C/calibration-sc-v3.jsonl, calibration-frame-v3.json and sc-calibration-v3/verdicts.jsonl (TF1, TF2,
catch per type, bars from va-v3.json); runs/P2C/va-sample-v3.jsonl, va-frame-v3.json and va-v3/verdicts.jsonl
(R1-SIGNOR: CLEARED, REJECTED, INSUFFICIENT apart, abstentions per seat, precision CLEARED/(CLEARED+REJECTED) with
its Wilson 95% interval, floor thresholds-v1.json R1); runs/P2C/uniprot-ca-check.json; site-equivalents.jsonl;
store/v3/manifest.json and quarantine-counts.json; registry/c-facts-v3.meta.json (R4(c)); work/net-counts-p2c.json
(live P2c requests per host); runs/P2C/ledger.json (spend per seat); runs/P2B/chembl-check.json and
runs/P2B/metrics.json (the routes P2c does not re-measure).
Route states (P7), each citing its file and value:
  R1-ChEMBL      TRAVERSE;
  R1-UniProt-CA  TRAVERSE when the UniProt check reports 0 mismatches over at least one statement, else GATED;
  R1-SIGNOR      TRAVERSE when calibration v3 passes and the R1-SIGNOR precision is at or above the floor, else
                 GATED (an incomplete or underpowered measurement is not a pass);
  R2, R3         GATED.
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
RUNS = os.path.join(MM, "runs", "P2C")
REG = os.path.join(MM, "registry")
STORE_V3 = os.path.join(MM, "store", "v3")
OUT = os.path.join(RUNS, "metrics.json")
REPORT = os.path.join(RUNS, "REPORT.md")
ROUTES = os.path.join(REG, "routes-v2.json")
BEGIN, END = "<!-- BEGIN GENERATED (tools/p2c_report.py) -->", "<!-- END GENERATED -->"
INPUTS = ["discovery/mechmap/runs/P2C/calibration-sc-v3.jsonl", "discovery/mechmap/runs/P2C/calibration-frame-v3.json",
          "discovery/mechmap/runs/P2C/sc-calibration-v3", "discovery/mechmap/runs/P2C/va-sample-v3.jsonl",
          "discovery/mechmap/runs/P2C/va-frame-v3.json", "discovery/mechmap/runs/P2C/va-v3",
          "discovery/mechmap/runs/P2C/uniprot-ca-check.json", "discovery/mechmap/runs/P2C/site-equivalents.jsonl",
          "discovery/mechmap/runs/P2C/ledger.json", "discovery/mechmap/store/v3",
          "discovery/mechmap/registry/c-facts-v3.meta.json"]
# (metrics.json, REPORT.md and routes-v2.json are outputs, not inputs: committing them must not make them stale)


def opt(p):
    return rj(p) if os.path.exists(p) else None


def optl(p):
    return rl(p) if os.path.exists(p) else []


def calibration(runs=RUNS, reg=REG):
    va = rj(os.path.join(reg, "va-v3.json"))["calibration"]
    items = {r["item_id"]: r for r in optl(os.path.join(runs, "calibration-sc-v3.jsonl"))}
    frame = opt(os.path.join(runs, "calibration-frame-v3.json")) or {}
    rows = [r for r in optl(os.path.join(runs, "sc-calibration-v3", "verdicts.jsonl")) if r["item_id"] in items]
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


def r1_signor(runs=RUNS, reg=REG):
    va = rj(os.path.join(reg, "va-v3.json"))
    fr = va["frames"][0]
    floor = rj(os.path.join(reg, "thresholds-v1.json"))["precision_floors"][fr["route"]]
    items = [s for s in optl(os.path.join(runs, "va-sample-v3.jsonl")) if s["frame"] == fr["id"]]
    verdicts = {r["item_id"]: r for r in optl(os.path.join(runs, "va-v3", "verdicts.jsonl"))}
    rows = [verdicts[s["item_id"]] for s in items if s["item_id"] in verdicts]
    st = states(rows)
    k, n = st["CLEARED"], st["CLEARED"] + st["REJECTED"]
    p = frac(k, n)
    kinds = collections.Counter(s.get("text_slot") for s in items)
    fb = [verdicts[s["item_id"]] for s in items if s.get("text_slot") == "ABSTRACT_FALLBACK" and s["item_id"] in verdicts]
    complete = bool(items) and len(rows) == len(items)
    frame = ((opt(os.path.join(runs, "va-frame-v3.json")) or {}).get("frames") or {}).get(fr["id"])
    return {"route": fr["route"], "n_planned": fr["n"], "n_drawn": len(items), "judged": len(rows), **st,
            "precision": p, "wilson95": wilson(k, n), "floor": floor,
            "floor_state": None if p is None else ("BELOW_FLOOR" if p < floor else "AT_OR_ABOVE_FLOOR"),
            "state": "COMPLETE" if complete else ("NOT_DRAWN" if not items else "INCOMPLETE"),
            "text_slot": dict(sorted((str(a), b) for a, b in kinds.items())), "abstract_fallback_states": states(fb),
            "abstentions": seat_abstentions(rows), "problem_codes": problems(rows), "frame": frame}


def route_states(cal, sig, uca, chembl, p2b):
    """P7: the route rows of routes-v2.json from the measurements (pure; selftest_p2c covers every branch)."""
    rows = []
    cc_ok = bool(chembl) and chembl.get("all_confirmed") is True
    rows.append({"route": "R1-ChEMBL", "state": "TRAVERSE", "basis_file": "runs/P2B/chembl-check.json",
                 "basis_value": None if not chembl else {"statements_checked": chembl.get("statements_checked"),
                                                          "all_confirmed": chembl.get("all_confirmed")},
                 "note": "P7: TRAVERSE (the P2b check, all confirmed)" if cc_ok else "P7: TRAVERSE (P2b check file missing or not all confirmed: see basis)"})
    n_uca = None if not uca else uca.get("statements_checked")
    m_uca = None if not uca else uca.get("mismatch_count")
    rows.append({"route": "R1-UniProt-CA", "state": "TRAVERSE" if (uca and m_uca == 0 and (n_uca or 0) > 0) else "GATED",
                 "basis_file": "runs/P2C/uniprot-ca-check.json",
                 "basis_value": {"statements_checked": n_uca, "mismatch_count": m_uca}})
    p, floor = sig.get("precision"), sig.get("floor")
    passed = cal.get("verdict") == "PASS"
    rows.append({"route": "R1-SIGNOR",
                 "state": "TRAVERSE" if (passed and p is not None and floor is not None and p >= floor and sig.get("state") == "COMPLETE") else "GATED",
                 "basis_file": "runs/P2C/metrics.json",
                 "basis_value": {"calibration_v3": cal.get("verdict"), "precision": p, "wilson95": sig.get("wilson95"),
                                 "floor": floor, "state": sig.get("state")}})
    va2 = (p2b or {}).get("va") or {}
    rows.append({"route": "R2", "state": "GATED", "basis_file": "runs/P2B/metrics.json",
                 "basis_value": {k: (va2.get(k) or {}).get("precision") for k in ("R2-V1", "R2-V2")},
                 "note": "P7: GATED (not re-measured in P2c)"})
    rows.append({"route": "R3", "state": "GATED", "basis_file": "registry/routes-v1.json",
                 "basis_value": None, "note": "P7: GATED by design (every R3 statement is judged before use)"})
    return rows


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


def sites_summary():
    rows = optl(os.path.join(RUNS, "site-equivalents.jsonl"))
    c = collections.Counter(f"{r['frame']}|{r['role']}|{r['state']}" for r in rows)
    src = collections.Counter(f"{r['role']}|{r['peptide_source']}" for r in rows)
    sp = collections.Counter(p["species"] for r in rows for p in r["positions"])
    return {"rows": len(rows), "by_frame_role_state": dict(sorted(c.items())), "by_role_peptide_source": dict(sorted(src.items())),
            "positions_by_species": dict(sorted(sp.items()))}


def metrics():
    man = opt(os.path.join(STORE_V3, "manifest.json")) or {}
    qc = opt(os.path.join(STORE_V3, "quarantine-counts.json")) or {}
    uca = opt(os.path.join(RUNS, "uniprot-ca-check.json"))
    r4c = opt(os.path.join(REG, "c-facts-v3.meta.json")) or {}
    nc = opt(os.path.join(MM, "work", "net-counts-p2c.json"))
    chembl = opt(os.path.join(MM, "runs", "P2B", "chembl-check.json"))
    p2b = opt(os.path.join(MM, "runs", "P2B", "metrics.json"))
    cal, sig = calibration(), r1_signor()
    keys = ("admitted", "quarantined", "c_side", "admitted_by_route", "admitted_by_source", "admitted_by_verification",
            "admitted_for_use", "admitted_for_use_by_route", "signor_dataset")
    return {
        "schema": "mechmap/p2c/metrics/v1", "producing_commit": producing_commit(),
        "calibration": cal, "r1_signor": sig,
        "uniprot_ca_check": None if uca is None else {k: uca[k] for k in ("reactions_by_outcome", "statements_checked", "confirmed",
                                                                           "mismatch_count", "expected_without_statement")},
        "site_equivalents": sites_summary(),
        "store_v3": {k: man.get(k) for k in keys},
        "store_v3_new": {k: v for k, v in sorted((man.get("pipeline_new") or {}).items())
                         if k.startswith(("new_", "entities_", "chebi_"))},
        "quarantine_new_by_reason": qc.get("signor_full_new_by_reason"),
        "r4c": {"facts": r4c.get("facts"), "facts_v2_unchanged": r4c.get("facts_v2_unchanged"),
                "additions": r4c.get("additions"), "expected_additions": r4c.get("expected_additions")},
        "routes": route_states(cal, sig, uca, chembl, p2b),
        "requests_per_host": dict(sorted(nc["requests"].items())) if nc else None, "spend": spend(),
    }


def routes_doc(m):
    v1 = rj(os.path.join(REG, "routes-v1.json"))
    return {"schema": "mechmap/routes/v2", "spec": "SPEC.md §8 V-A and §17 (v1.3); HANDOFF-2026-10-05c P7",
            "status": "GENERATED (P2c; tools/p2c_report.py from runs/P2C/metrics.json and the files each row cites)",
            "supersedes": "routes-v1.json", "producing_commit": m["producing_commit"], "rule": v1["rule"],
            "routes": m["routes"], "next_version": "P5 reads the latest version"}


def esc(s):
    return str(s).replace("|", "\\|")


def block(m):
    c, s = m["calibration"], m["r1_signor"]
    L = [BEGIN, "", "| Calibration v3 | Value |", "|---|---|",
         f"| verdict | {c['verdict']} |", f"| items judged | {c['judged']} of {c['items']} (POS {c['pos']}, NEG {c['neg']}) |",
         f"| TF1 (POS cleared) | {c['TF1']} (bar {c['bars']['TF1_pos_cleared_min']}) |",
         f"| TF2 (NEG not cleared) | {c['TF2']} (bar {c['bars']['TF2_neg_not_cleared_min']}) |"]
    for t, v in c["catch_per_type"].items():
        L.append(f"| catch {t} | {v['caught']}/{v['n']} = {v['fraction']} (bar {c['bars']['per_type_min_fraction']}) |")
    if c.get("frame"):
        L.append("| frame steps | " + esc(", ".join(f"{k} {v}" for k, v in c["frame"].items())) + " |")
    L += ["", "| V-A v3 frame | n | CLEARED | REJECTED | INSUFFICIENT | precision | Wilson 95% | floor | state |",
          "|---|---|---|---|---|---|---|---|---|",
          f"| R1-SIGNOR | {s['n_drawn']} | {s['CLEARED']} | {s['REJECTED']} | {s['INSUFFICIENT']} | {s['precision']} | {s['wilson95']} | "
          f"{s['floor']} | {s['floor_state'] or s['state']} |"]
    if s.get("frame"):
        L += ["", "R1-SIGNOR frame: " + esc(", ".join(f"{k} {v}" for k, v in s["frame"].items())) + "."]
    for name, pc in (("calibration v3", c["problem_codes"]), ("R1-SIGNOR", s["problem_codes"])):
        if pc:
            L += ["", f"Problem codes, {name} (seat:code count): " + ", ".join(f"{k} {v}" for k, v in pc.items()) + "."]
    for name, ab in (("calibration v3", c["abstentions"]), ("R1-SIGNOR", s["abstentions"])):
        L += ["", f"Abstentions, {name}: " + "; ".join(f"{seat} " + ", ".join(f"{k} {v}" for k, v in x.items()) for seat, x in ab.items()) + "."]
    u = m["uniprot_ca_check"]
    if u:
        L += ["", f"UniProt catalytic-activity check: reactions " + ", ".join(f"{k} {v}" for k, v in u["reactions_by_outcome"].items())
              + f"; statements {u['statements_checked']}, confirmed {u['confirmed']}, mismatches {u['mismatch_count']}, "
              f"expected without a statement {len(u['expected_without_statement'])}."]
    se = m["site_equivalents"]
    L += ["", f"Site equivalents: {se['rows']} rows; " + ", ".join(f"{esc(k)} {v}" for k, v in se["by_frame_role_state"].items())
          + "; positions by species " + ", ".join(f"{k} {v}" for k, v in se["positions_by_species"].items()) + "."]
    st = m["store_v3"]
    if st.get("admitted") is not None:
        ds = st.get("signor_dataset") or {}
        L += ["", f"Store v3: {st['admitted']} admitted, {st['quarantined']} quarantined, {st['c_side']} C-side; by route "
              + ", ".join(f"{k} {v}" for k, v in (st["admitted_by_route"] or {}).items()) + "; by source "
              + ", ".join(f"{k} {v}" for k, v in (st["admitted_by_source"] or {}).items()) + f". SIGNOR dataset rows {ds.get('rows')}, "
              f"in store v2 {ds.get('rows_in_store_v2')}, new {ds.get('rows_new')}; new rows: "
              + ", ".join(f"{k} {v}" for k, v in m["store_v3_new"].items()) + "."]
        if m["quarantine_new_by_reason"]:
            L += ["", "New rows quarantined by reason: " + ", ".join(f"{k} {v}" for k, v in m["quarantine_new_by_reason"].items()) + "."]
    r = m["r4c"]
    if r.get("facts") is not None:
        L += ["", f"R4(c): c-facts-v3 {r['facts']} facts ({r['facts_v2_unchanged']} from c-facts-v2, unchanged); additions: "
              + "; ".join(f"{a['label']} ({a['perturbation']}, evidence {len(a['evidence_pmids'])}, first {a['r4_first_published']}, "
                          + ", ".join(f"{k} {v}" for k, v in a["time_slice_roles"].items()) + ")" for a in r["additions"])
              + f". Expected additions: unexpected {r['expected_additions']['unexpected']}, missing {r['expected_additions']['missing']}."]
    L += ["", "| Route | State | Basis |", "|---|---|---|"]
    for row in m["routes"]:
        L.append(f"| {row['route']} | {row['state']} | {row['basis_file']}: {esc(json.dumps(row['basis_value'], sort_keys=True))} |")
    L += ["", "P2c requests per host: " + (", ".join(f"{k} {v}" for k, v in m["requests_per_host"].items()) if m["requests_per_host"] else "—") + "."]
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
    return "# Mechanism Map P2c — report\n\n" + blk


def jtext(o):
    return json.dumps(o, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main():
    m = metrics()
    files = [(OUT, jtext(m)), (REPORT, render_report(m)), (ROUTES, jtext(routes_doc(m)))]
    if sys.argv[1:] == ["--check"]:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in files)
        print("p2c_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in files:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print("calibration", m["calibration"]["verdict"], "TF1", m["calibration"]["TF1"], "TF2", m["calibration"]["TF2"])
    s = m["r1_signor"]
    print("R1-SIGNOR", s["state"], s["precision"], s["wilson95"], "floor", s["floor"], s["floor_state"])
    print("routes", {r["route"]: r["state"] for r in m["routes"]})


if __name__ == "__main__":
    main()
