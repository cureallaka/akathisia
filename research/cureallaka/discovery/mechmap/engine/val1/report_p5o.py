"""P5o: the registered report (HANDOFF-2026-10-11b T6). Generated from runs/P5O/*.json; no typed number.

    py -B discovery/mechmap/engine/val1/report.py registered           # runs/P5O/metrics.json and REPORT.md's block
    py -B discovery/mechmap/engine/val1/report.py registered --check   # exit 1 unless both regenerate byte for byte

metrics.json: V-A by route and the floors' consequence, V-B, candidates by kind and their null standing in aggregate,
the shortlist (alphabetical) or NO_CANDIDATE, failure reasons by criterion, gates by verdict, calibration and controls,
the stop line, the time slice beside it, the counts used, UNVERIFIED totals and wall times (run-log.json, a
measurement), spend (the seat ledger), every output file's sha256 and bytes (LF-normalised), the large files kept under
MM/work/p5o/, the self-test totals and the disclosures validation-v1.json and validation-amendment-1.json require.
REPORT.md: prose outside the markers is kept as written; the block between them is regenerated. No wall-clock time of
its own and no commit id, so an unchanged rerun is byte-identical.
"""
import collections
import hashlib
import json
import os

import val1path  # noqa: F401  (first: the import path)
from graph import MM, dumps_doc

RUN_DIR = os.path.join(MM, "runs", "P5O")
WORK_DIR = os.path.join(MM, "work", "p5o")
BEGIN, END = "<!-- BEGIN GENERATED (engine/val1/report.py registered) -->", "<!-- END GENERATED -->"
ALPHA = 0.05
DISCLOSURES = [
    ("shared trigger-class drugs", "D2_BLOCKADE and WITHDRAWAL_EMERGENT share their drugs; two classes reached only through "
     "them are weaker breadth than SPEC §13.2 intends (printed beside every G5 verdict)"),
    ("OTHER classes", "an OTHER:<chembl id> class is reported and never counts toward G5 or the two-class criterion "
     "(validation-amendment-1.json other_classes)"),
    ("engagement", "every start-to-target step is ENGAGEMENT_UNKNOWN: no occupancy value, dose class or unbound "
     "concentration exists (engagement-sources-v1.json OPEN); G9 is UNASSESSABLE for every candidate"),
    ("G1", "UNASSESSABLE for every candidate: diphenhydramine, the only anticholinergic control after precedence, reaches "
     "no construct (review-p5p-2026-10-11.json P5P-D1)"),
    ("G2", "UNASSESSABLE for every candidate: the feedback template FB1 stays OPEN (bridge-v1.json fb1_note)"),
    ("G8", "reported as PRESENT, ABSENT or UNASSESSABLE and never FAIL: c-facts-v3 keeps only NEG iron facts"),
    ("re-clearance", "V-A for R1-SIGNOR, R2 and R3 is a re-clearance rate: the same panel cleared those statements "
     "before, so it is an upper bound on precision and not independent of the clearance; the database routes' figure "
     "is a precision estimate from a record re-check"),
    ("E_neg and calibration", "E_neg rests on chlorpromazine and sertindole (iloperidone has no start, xanomeline reaches "
     "no construct); role drugs with no start are NO_START in calibration (P5P-D2)"),
    ("leak channels", "ontology structure is current (a residual leak); templates, the bridge table and the seeds were "
     "designed with post-cutoff knowledge; LLM-extracted statements are kept by their publication date only (SPEC §8 "
     "V-D leak rules). The time slice corroborates and never decides"),
    ("bulk tissue", "the context rule reads bulk-tissue expression (runs/P5Q/expression.json from the HPA file), not "
     "cell-type expression in the striatal populations the paths name"),
    ("UNVERIFIED", "a (node, end, sign) triple past the witness step bound is UNVERIFIED and never counts, on the real "
     "graph and on every null network (I9-20)"),
    ("standing", "presence and counts only: nothing is ranked, scored or combined (constraint 12, SPEC P8); no claim is "
     "written to graph/"),
]


def load(name, d=None):
    p = os.path.join(d or RUN_DIR, name)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def file_facts(d=None):
    d = d or RUN_DIR
    out = {}
    for root, _dirs, files in os.walk(d):
        for n in sorted(files):
            if n in ("metrics.json", "REPORT.md"):
                continue
            p = os.path.join(root, n)
            b = open(p, "rb").read().replace(bytes([13, 10]), bytes([10]))
            out[os.path.relpath(p, d).replace(os.sep, "/")] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    return dict(sorted(out.items()))


def null_standing(cands):
    """per set: candidates, E_cause > 0, p_N1 <= 0.05, p_N2 <= 0.05, both, N3 p <= 0.05, N3 NO_LABEL."""
    out = {}
    for m, rows in (cands or {}).get("per_set", {}).items():
        c = collections.Counter()
        for _v, r in rows.items():
            p = r["null_percentiles"]["E_cause"]
            c["candidates"] += 1
            c["E_cause_gt_0"] += int(r["E_cause"] > 0)
            a = p["N1"] is not None and p["N1"] <= ALPHA
            b = p["N2"] is not None and p["N2"] <= ALPHA
            c["E_cause_p_N1_le_0.05"] += int(a)
            c["E_cause_p_N2_le_0.05"] += int(b)
            c["E_cause_both_nulls"] += int(a and b)
            c["two_counted_classes"] += int(r["E_cause_two_class_breadth"])
            n3 = r.get("N3")
            if n3:
                c["N3_" + n3["status"]] += 1
                if n3["status"] == "OK" and n3["p_upper"] <= ALPHA:
                    c["N3_p_le_0.05"] += 1
        out[m] = dict(sorted(c.items()))
    return out


def gates_by_verdict(g):
    out = collections.defaultdict(collections.Counter)
    for k, n in (g or {}).get("verdict_counts", {}).items():
        m, gate, v = k.split("|")
        out[gate][v] += n
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items(), key=lambda x: int(x[0][1:]))}


def calibration(g):
    out = {}
    for m, rows in (g or {}).get("calibration", {}).items():
        out[m] = dict(sorted(collections.Counter(rows.values()).items()))
    return out


def controls(g):
    out = {}
    for m, rows in (g or {}).get("controls", {}).items():
        out[m] = {"candidates_with_E_neg_gt_0": sum(1 for r in rows.values() if r["E_neg"] > 0),
                  "candidates_with_treat_control_gt_0": sum(1 for r in rows.values() if r["treat_control"] > 0)}
    return out


def build_metrics(d, sub=None):
    base = os.path.join(d, sub) if sub else d
    cands, nulls, sl, stop, g, gaps = (load(n, base) for n in ("candidates.json", "nulls.json", "shortlist.json",
                                                              "stop-line.json", "gates.json", "gaps.json"))
    if cands is None:
        return None
    return {"candidates": cands["candidates"], "by_kind": cands["by_kind"], "null_standing": null_standing(cands),
            "nulls": {k: nulls[k] for k in ("n_N1_registered", "n_N1_used", "n1_status", "n_N2", "unverified_real",
                                            "unverified_total_networks", "n1_cache")} if nulls else None,
            "shortlist": {"answer": sl["answer"], "bridge_stable": sl["bridge_stable"],
                          "bridge_dependent": sl["bridge_dependent"],
                          "failure_reasons_by_criterion": sl["failure_reasons_by_criterion"]} if sl else None,
            "stop_line": {"criteria": stop["criteria"], "decision": stop["decision"]} if stop else None,
            "gates_by_verdict": gates_by_verdict(g), "calibration": calibration(g), "controls": controls(g),
            "gaps": {k: gaps[k] for k in ("unassessable_by_gate", "role_drugs_no_start")} if gaps else None}


def spend(d):
    led = load("ledger.json", d)
    if not led:
        return None
    ph = {k: {"calls": v.get("calls"), "cost_usd": round(v.get("costUsd") or 0, 4)} for k, v in sorted(led["phases"].items())}
    return {"phases": ph, "total_usd": round(sum(v["cost_usd"] for v in ph.values()), 4), "cap_usd": 8}


def metrics(st=None, d=None):
    d = d or RUN_DIR
    va, pool, vb, counts, log = (load(n, d) for n in ("va.json", "pool.json", "vb.json", "counts.json", "run-log.json"))
    run = load("run.json", os.path.join(d, "va-panel"))
    m = {"label": "REGISTERED", "schema": "mechmap/p5o/metrics/v1",
         "registry": "validation-v1.json; validation-amendment-1.json; REGISTRATION-P5O.json",
         "counts_registered": counts,
         "va": {"routes": va["routes"], "panel_any_seat_filtered": va["panel_any_seat_filtered"],
                "panel_rows": va["panel_rows"], "panel_run": run} if va else None,
         "pool": {"dropped_routes": pool["dropped_routes"], "kept_routes": pool["kept_routes"],
                  "frame_statements_dropped": pool["frame_statements_dropped"]} if pool else None,
         "vb": {"found": vb["found"], "links": len(vb["links"]), "missing": vb["missing"], "partial": vb["partial"],
                "pass": vb["pass"], "statements_traversed": vb["statements_traversed"]} if vb else None,
         "full": build_metrics(d), "slices": {}, "spend": spend(d),
         "run_log": {k: {x: y for x, y in v.items() if x != "outputs"} for k, v in (log or {}).get("runs", {}).items()},
         "files": file_facts(d),
         "large_files_in_work": {k: v for r in sorted((log or {}).get("runs", {}).values(), key=lambda x: json.dumps(x, sort_keys=True))
                                 for k, v in sorted((r.get("outputs") or {}).items()) if not v.get("tracked")},
         "disclosures": [{"what": a, "text": b} for a, b in DISCLOSURES]}
    for k in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if k.startswith("slice-") and os.path.isdir(os.path.join(d, k)):
            sm = load("slice-metric.json", os.path.join(d, k))
            m["slices"][k] = {"metric": {x: sm[x] for x in ("cutoff", "primary", "in_share", "reached", "share", "N1", "N2",
                                                            "mixed_units", "mixed_reached_with_plus_sign",
                                                            "held_out_units_without_a_start_drug", "shortlist_used",
                                                            "starts", "role_drugs", "held_out_units")} if sm else None,
                              "build": build_metrics(d, k)}
    m["selftests"] = st
    return m


def cell(x):
    return str(x).replace("|", chr(92) + "|")


def table(rows, head):
    out = ["| " + " | ".join(cell(h) for h in head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(cell(x) for x in r) + " |" for r in rows]
    return out


def fmt(x):
    return "None" if x is None else (f"{x:.4f}" if isinstance(x, float) else str(x))


def block(m):
    L = [BEGIN, "", "Generated from runs/P5O/*.json by engine/val1/report.py registered. REGISTERED (REGISTRATION-P5O.json).", ""]
    va = m.get("va")
    if va:
        rows = [[r["route"], r["n"], r.get("judged", r.get("checked")), r.get("CLEARED", r.get("MATCH")),
                 r.get("REJECTED", r.get("MISMATCH")), r.get("INSUFFICIENT", "-"), r.get("ABSTAINED", "-"),
                 r.get("NOT_JUDGED", r.get("NOT_CHECKED")), fmt(r["precision"]), r["wilson95"], r["label"].split(" ")[0],
                 r["floor"], r["floor_verdict"], r["consequence"]] for r in va["routes"]]
        L += ["### V-A by route and the floors", ""] + table(rows, ["route", "n", "judged or checked", "CLEARED or MATCH",
                                                                    "REJECTED or MISMATCH", "INSUFFICIENT", "ABSTAINED",
                                                                    "not judged or not checked", "precision",
                                                                    "Wilson 95%", "label", "floor", "verdict", "consequence"])
        L += ["", f"panel rows {va['panel_rows']}; rows with a content-filtered seat {va['panel_any_seat_filtered']}; "
              f"panel run status {(va.get('panel_run') or {}).get('status')}", ""]
    p = m.get("pool")
    if p:
        L += [f"Traversed pool: dropped routes {p['dropped_routes'] or 'none'}; kept {', '.join(p['kept_routes'])}; "
              f"frame statements dropped {p['frame_statements_dropped']}", ""]
    vb = m.get("vb")
    if vb:
        L += ["### V-B on the traversed pool", "", f"found {vb['found']} of {vb['links']}; partial {vb['partial']}; missing "
              f"{vb['missing'] or 'none'}; pass {vb['pass']}; statements traversed {vb['statements_traversed']}", ""]
    for name, b in [("full pool", m.get("full"))] + [(k, v["build"]) for k, v in sorted(m["slices"].items())]:
        if not b:
            continue
        L += [f"### Registered run: {name}", ""]
        L += table(sorted(b["by_kind"].items()), ["candidate kind", "candidates"]) + [""]
        n = b["nulls"]
        if n:
            L += [f"N1 networks used {n['n_N1_used']} of {n['n_N1_registered']} ({n['n1_status']}); N2 permutations "
                  f"{n['n_N2']}; UNVERIFIED triples: real graph {n['unverified_real']}, all N1 networks "
                  f"{n['unverified_total_networks']}", ""]
        keys = sorted({k for v in b["null_standing"].values() for k in v})
        L += ["Null standing of E_cause in aggregate (counts of candidates per mapping set):", ""]
        L += table([[ms] + [v.get(k, 0) for k in keys] for ms, v in b["null_standing"].items()], ["mapping set"] + keys) + [""]
        s = b["shortlist"]
        if s:
            ans = s["answer"] if s["answer"] == "NO_CANDIDATE" else ", ".join(s["answer"])
            L += [f"Shortlist (bridge-stable, alphabetical): {ans}", "",
                  f"Bridge-dependent: {', '.join(s['bridge_dependent']) or 'none'}", ""]
            crit = sorted({c for v in s["failure_reasons_by_criterion"].values() for c in v})
            L += ["Failure reasons by criterion (candidates per mapping set):", ""]
            L += table([[ms] + [v.get(c, 0) for c in crit] for ms, v in s["failure_reasons_by_criterion"].items()],
                       ["mapping set"] + crit) + [""]
        gv = b["gates_by_verdict"]
        verdicts = sorted({x for v in gv.values() for x in v})
        L += ["Gates by verdict (candidate x mapping set):", ""]
        L += table([[gname] + [v.get(x, 0) for x in verdicts] for gname, v in gv.items()], ["gate"] + verdicts) + [""]
        cal = b["calibration"]
        cv = sorted({x for v in cal.values() for x in v})
        L += ["Calibration (TREAT drugs per mapping set):", ""]
        L += table([[ms] + [v.get(x, 0) for x in cv] for ms, v in cal.items()], ["mapping set"] + cv) + [""]
        L += ["Controls (candidates per mapping set):", ""]
        L += table([[ms, v["candidates_with_E_neg_gt_0"], v["candidates_with_treat_control_gt_0"]] for ms, v in b["controls"].items()],
                   ["mapping set", "E_neg > 0", "treat_control > 0"]) + [""]
        st = b["stop_line"]
        if st and name == "full pool":
            L += ["### Stop line (SPEC §8 V-F)", ""] + table(sorted(st["criteria"].items()), ["criterion", "evaluation"])
            L += ["", f"Decision: {st['decision']}", ""]
            rows = []
            for k, v in sorted(m["slices"].items()):
                x = v["metric"]
                if x:
                    rows.append([x["cutoff"], "primary" if x["primary"] else "sensitivity", x["reached"], x["in_share"],
                                 fmt(x["share"]), x["N1"]["networks"], fmt(x["N1"]["p_upper"]), x["N2"]["permutations"],
                                 fmt(x["N2"]["p_upper"]),
                                 "NO_CANDIDATE" if x["shortlist_used"] == "NO_CANDIDATE" else len(x["shortlist_used"])])
            if rows:
                L += ["Time slice beside the decision (corroborating only, never its reason):", ""]
                L += table(rows, ["cutoff", "kind", "held-out units reached", "in share", "share", "N1 networks",
                                  "N1 p_upper", "N2 permutations", "N2 p_upper", "slice shortlist"]) + [""]
    rl = m.get("run_log") or {}
    if rl:
        rows = []
        for task, v in sorted(rl.items()):
            if "builds" in v:
                for b, x in sorted(v["builds"].items()):
                    rows.append([task, b, x["n_N1_used"], x["n1_status"], x["n1_wall_s"], x["wall_s"], x["unverified_real"],
                                 x["unverified_total_networks"]])
            else:
                rows.append([task, "full", v["n_N1_used"], v["n1_status"], v["n1_wall_s"], v["wall_s"], v["unverified_real"],
                             v["unverified_total_networks"]])
        L += ["### Counts used, UNVERIFIED totals and wall times (run-log.json, a measurement)", ""]
        L += table(rows, ["run", "build", "N1 used", "N1 status", "N1 wall s", "wall s", "UNVERIFIED real",
                          "UNVERIFIED networks"]) + [""]
    sp = m.get("spend")
    if sp:
        L += ["### Spend (seat prices, runs/P5O/ledger.json)", ""]
        L += table([[k, v["calls"], v["cost_usd"]] for k, v in sp["phases"].items()], ["phase", "calls", "USD"])
        L += ["", f"total {sp['total_usd']} of the {sp['cap_usd']} box", ""]
    st = m.get("selftests")
    if st:
        L += ["### Self-tests", ""] + table([[k, v["status"], v["checks"]] for k, v in sorted(st.items())],
                                            ["self-test", "status", "checks"]) + [""]
    L += ["### Disclosures", ""] + [f"- **{x['what']}**: {x['text']}" for x in m["disclosures"]] + ["", END]
    return "\n".join(L) + "\n"


def report_text(old, blk):
    if old and BEGIN in old and END in old:
        a, b = old.index(BEGIN), old.index(END) + len(END)
        rest = old[b:]
        if rest.startswith("\n"):
            rest = rest[1:]
        return old[:a] + blk + rest
    head = old if old else "# P5o — the registered validation run (REGISTERED)\n\n"
    return head + ("" if head.endswith("\n\n") else "\n") + blk


def main(argv, selftests):
    check = "--check" in argv
    m = metrics(selftests())
    mt = dumps_doc(m)
    rp = os.path.join(RUN_DIR, "REPORT.md")
    mp = os.path.join(RUN_DIR, "metrics.json")
    old = open(rp, encoding="utf-8").read() if os.path.exists(rp) else ""
    rt = report_text(old, block(m))
    if check:
        stale = []
        if not os.path.exists(mp) or open(mp, encoding="utf-8").read() != mt:
            stale.append("metrics.json")
        if old != rt:
            stale.append("REPORT.md")
        print("report registered --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
        return 0 if not stale else 1
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write(mt)
    with open(rp, "w", encoding="utf-8", newline="\n") as f:
        f.write(rt)
    print("report registered: metrics.json and REPORT.md written; selftests", json.dumps(m["selftests"], sort_keys=True))
    return 0


__all__ = ["BEGIN", "END", "block", "main", "metrics", "report_text"]
