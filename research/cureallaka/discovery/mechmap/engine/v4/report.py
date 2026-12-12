"""P5v engine v4: metrics and the generated block of the report (HANDOFF-2026-10-08c T5). EXPLORATORY; nothing is ranked.

    py -B discovery/mechmap/engine/v4/report.py           # runs/P5V/metrics.json and the generated block of REPORT.md
    py -B discovery/mechmap/engine/v4/report.py --check   # exit 1 when either is stale
Options: --r3 <store dir under MM> (default store/r3d), --run <run id> (default P5V).

Reads only generated files (runs/<RUN>: marker-ids.json, proxy-review.json, starts.json, queue.json, the 24 pass-2 path
tables, convergence.json, ambiguity.json, gap-register.jsonl, judging/verdicts.jsonl and items.jsonl, ledger.json), the
pass-2 graph's counts, and bridge-v1.json (constructs beside their usable C-terms, for reading only). Paths per
question, state, class and sign, apart with and without bridges and with MULTI_READOUT construct steps apart (each
parent finding once); each bridge's use; signed paths through cell-population (L3) and circuit (L4) variables; the
lasting adaptations' paths; v3's other metrics per class. No wall-clock timestamp. Prose outside the markers is kept.
"""
import collections
import json
import os
import sys

import v4path  # first: the import path; engine v2's report as report2, v3's as report3
from graph import LABEL, MM, dumps_doc, load_registry
from graph3 import parent_id, quarantine_path, s_verdict_files
from graph4 import CARRY_RUNS, Graph4, carried4, load_inputs4
from levels2 import CLASSES
from search4 import LANES
from starts3 import ATTRIBUTION, load_gtopdb
from states3 import SIGN_TABLES

report2, run2, run3 = v4path.report2, v4path.run2, v4path.run3
count, qs, sha, load, usable_cterms, table, split_rows = (report2.count, report2.qs, report2.sha, report2.load,
                                                           report2.usable_cterms, report2.table, report2.split_rows)
BEGIN = "<!-- BEGIN GENERATED (engine/v4/report.py) -->"
END = "<!-- END GENERATED -->"
TITLE = "# Mechanism Map P5v: engine v4 (bridges from markers and amounts to activity), one exploratory run on store r3d (EXPLORATORY)\n"
SUFFIX = {"HEADLINE": "", "BRIDGED": "-bridged", "MULTI_READOUT": "-multi", "BRIDGED_MULTI_READOUT": "-bridged-multi"}
TABLES = tuple((c, t, ln) for c in CLASSES for t in SIGN_TABLES for ln in LANES)
MULTI_LANES = ("MULTI_READOUT", "BRIDGED_MULTI_READOUT")
BRIDGED_LANES = ("BRIDGED", "BRIDGED_MULTI_READOUT")


def table_file(c, t, ln):
    return f"paths-{c.lower()}-{t.lower()}{SUFFIX[ln]}.jsonl"


def input_files(r3, run, mm=MM):
    return (("store/v3/statements-b.jsonl.gz", "store/v3/entities.jsonl", "store/v2/admission.jsonl", f"{r3}/statements-b.jsonl",
             f"{r3}/entities.jsonl", f"{r3}/gate.jsonl") + s_verdict_files(r3, mm)
            + ("registry/routes-v4.json", "registry/engine-x-v4.json", "registry/engine-x-v3.json", "registry/engine-x-v2.json",
               "registry/engine-x-v1.json", "registry/templates-v3.json", "registry/vocab-v3.json", "registry/bridge-v1.json",
               "runs/P0/engagement/drugs.json", "runs/P5Y/judging/verdicts.jsonl", "runs/P5Y/judging/items.jsonl",
               "runs/P5Z/judging/verdicts.jsonl", f"runs/{run}/marker-ids.json", f"runs/{run}/proxy-review.json",
               f"runs/{run}/judging/verdicts.jsonl"))


def collapse_key(p):
    """A path counted once per MULTI_READOUT parent finding (engine v3's collapse over its construct step)."""
    multi = set(p.get("multi_readout_stmt_ids", ()))
    return run3.collapse_key(p, multi)


def parent_once(paths, fn):
    """fn(path) -> keys; each key counts the distinct paths with every MULTI_READOUT parent once."""
    out = collections.defaultdict(set)
    for p in paths:
        for k in fn(p):
            out[k].add(collapse_key(p) if p["lane"] in MULTI_LANES else p["path_id"])
    return {k: len(v) for k, v in sorted(out.items())}


def inner_levels(p):
    return set(p["levels"][1:-1])


def spend_of(ledger, cap):
    phases = (ledger or {}).get("phases") or {}
    out = {}
    for name in ("proxy-review", "judging"):
        ph = phases.get(name)
        out[name] = None if not ph else {"calls": ph["calls"], "cost_usd_seat_prices": ph["costUsd"],
                                         "openrouter_reported_usd": ph.get("openrouter_cost_usd"), "void_calls": ph.get("void_calls"),
                                         "by_seat": {k: {"calls": v["calls"], "cost_usd": v["costUsd"]} for k, v in sorted(ph["by_seat"].items())}}
    total = sum(v["cost_usd_seat_prices"] for v in out.values() if v)
    return {"phases": out, "cost_usd_seat_prices": round(total, 6), "cap_usd": cap}


def metrics(run="P5V", r3="store/r3d", mm=MM, inp=None, base=None):
    base = base or run2.runs_dir(run, mm)
    reg = load_registry("engine-x-v4.json")
    starts, q = load(base, "starts.json"), load(base, "queue.json")
    mids, prx = load(base, "marker-ids.json"), load(base, "proxy-review.json")
    split = {k: load(base, table_file(*k), True) for k in TABLES}
    conv, amb, gaps = load(base, "convergence.json"), load(base, "ambiguity.json"), load(base, "gap-register.jsonl", True)
    verdicts = load(base, os.path.join("judging", "verdicts.jsonl"), True) or []
    items = load(base, os.path.join("judging", "items.jsonl"), True) or []
    ledger = load(base, "ledger.json")
    inp = inp or load_inputs4(mm, r3=r3, run=run, gtopdb=load_gtopdb())
    g = Graph4(inp, 2)
    m = {"label": LABEL, "schema": "mechmap/p5v/metrics/v1", "registry": "engine-x-v4.json",
         "inputs_sha256": {k: sha(os.path.join(mm, k)) for k in input_files(r3, run, mm)}}
    m["inputs_sha256"][os.path.relpath(quarantine_path(r3, mm), mm).replace("\\", "/") + " (gitignored)"] = sha(quarantine_path(r3, mm))
    m["proxy_review"] = None if not prx else {
        "uniprot_check": {r["gene"]: r["outcome"] for r in (mids or {}).get("genes", [])},
        "items": prx["items"], "judged": prx["judged"], "entered": prx["entered"], "not_entered": prx["not_entered"],
        "genes": [{k: r[k] for k in ("gene", "j1", "j2", "s", "j2_filtered", "final_state", "direction", "entered")} for r in prx["genes"]]}
    if starts:
        m["starts"] = {"attribution": ATTRIBUTION, "gtopdb": starts["gtopdb"], "pass1_by_question_state_basis": starts["counts"],
                       "binds_targets_by_sign": count(starts["starts"], lambda s: [f"{s['question']}|{s['state']}|{v}" for v in s["binds"].values()]),
                       "markers_accepted": starts["markers_accepted"], "carried_verdicts": starts["carried_verdicts"]}
    if q:
        m["pass1"] = {k: q["pass1"][k] for k in ("candidate_paths", "candidate_paths_by_class", "candidate_paths_by_sign_table",
                                                  "candidate_paths_by_table", "candidate_bridge_use", "capped_starts", "capped", "graph")}
        m["queue"] = {k: q[k] for k in ("gated_usable", "gated_reachable", "queued", "gated_reachable_by_route", "gated_reachable_by_walk_hops",
                                        "queued_by_route_relation", "queued_by_walk_hops", "relation_to_candidate_paths")}
    queued = {r["stmt_id"]: r for r in (q or {}).get("queue", [])}
    by_route = collections.defaultdict(collections.Counter)
    for v in verdicts:
        by_route[queued.get(v.get("stmt_id"), {}).get("route")][v.get("final_state")] += 1
    carried, _cs = carried4(mm)
    m["judging"] = {"queued": len(queued), "judged": len(verdicts),
                    "not_judged": len(set(queued) - {v.get("stmt_id") for v in verdicts}),
                    "not_judged_by_reason": count([r for r in items if r.get("not_judged")], lambda r: [r["not_judged"]]),
                    "by_final_state": dict(sorted(collections.Counter(str(v.get("final_state")) for v in verdicts).items())),
                    "by_route": {str(k): dict(sorted((str(a), b) for a, b in c.items())) for k, c in sorted(by_route.items(), key=lambda kv: str(kv[0]))},
                    "by_route_text_kind": v4path.report3.text_kind_outcomes(verdicts, items),
                    "arbiter_calls": sum(1 for v in verdicts if v.get("arbiter_called")),
                    "carried_from": list(CARRY_RUNS),
                    "carried": dict(sorted(collections.Counter(str(v) for v in carried.values()).items())),
                    "cleared_with_s_answer": len(inp.ondemand_s), "cleared_used_in_pass2": g.admission_counts.get("CLEARED", 0)}
    m["spend"] = spend_of(ledger, reg["cap_usd"])
    if any(t is None for t in split.values()) or gaps is None:
        m["pass2"] = None
        return m
    allp = [p for k in TABLES for p in split[k]]
    tables = {c: [p for p in allp if p["class"] == c] for c in CLASSES}
    p2 = {"graph": {"statements_usable": len(g.usable), "by_admission": dict(sorted(g.admission_counts.items())),
                    "excluded_by_reason": dict(g.excluded), "bare_node_reading": dict(sorted(g.bare_read.items())),
                    "usable_by_flag": dict(sorted(collections.Counter(g.flag[s] for s in g.usable).items())),
                    "counter_evidence_by_polarity": dict(sorted(collections.Counter(r.get("polarity") for r in g.counter_records.values()).items())),
                    "association_statements": dict(sorted(g.context_counts.items())),
                    "context_statements_by_relation": dict(sorted(collections.Counter(r["relation"] for r in g.context.values()).items())),
                    "multi_readout_usable": len(g.multi), "multi_readout_parents": len({parent_id(s) for s in g.multi}),
                    "bridges": {k: dict(v) for k, v in sorted(g.bridge_counts.items())}, "activity_measures_read": dict(g.measures_counts),
                    "markers_accepted": sorted(inp.markers)}}
    # paths per question, state, class and sign: without and with bridges, MULTI_READOUT construct steps apart
    p2["by_lane"] = {f"{c}|{t}|{ln}": count(split[(c, t, ln)], lambda p: [qs(p)]) for c, t, ln in TABLES}
    p2["by_lane_parent_once"] = {f"{c}|{t}|{ln}": parent_once(split[(c, t, ln)], lambda p: [qs(p)]) for c, t, ln in TABLES if ln in MULTI_LANES}
    p2["bridge_use"] = count(allp, lambda p: [f"{qs(p)}|{p['class']}|{p['sign_table']}|{b}" for b in p["bridge_names"]])
    p2["bridge_steps_used"] = {b: len({(s["from"], s["to"]) for p in allp for s in p["bridges"] if s["bridge"] == b})
                               for b in ("ACTIVITY_MEASURES", "ACTIVITY_MARKER", "AMOUNT_TO_ENTITY")}
    p2["bridge_combinations"] = count(allp, lambda p: ["+".join(p["bridge_names"]) or "none"])
    p2["through_l3_l4"] = {f"{c}|{t}|{ln}": {
        "paths": len(split[(c, t, ln)]),
        "through_L3": sum(1 for p in split[(c, t, ln)] if "L3" in inner_levels(p)),
        "through_L4": sum(1 for p in split[(c, t, ln)] if "L4" in inner_levels(p)),
        "through_L3_and_L4": sum(1 for p in split[(c, t, ln)] if {"L3", "L4"} <= inner_levels(p)),
        "through_L3_or_L4_by_bridges": count([p for p in split[(c, t, ln)] if inner_levels(p) & {"L3", "L4"}],
                                             lambda p: ["+".join(p["bridge_names"]) or "none"])}
        for c, t, ln in TABLES if split[(c, t, ln)]}
    p2["l3_l4_nodes_on_signed_paths"] = count([p for p in allp if p["sign_table"] == "SIGNED"],
                                              lambda p: sorted({f"{lv}|{n}" for n, lv in zip(p["nodes"][1:-1], p["levels"][1:-1]) if lv in ("L3", "L4")}))
    per_class = {
        "paths": lambda p: [qs(p)],
        "by_start_basis": lambda p: [f"{qs(p)}|{b}" for b in p["start_basis"]],
        "by_start_kind": lambda p: [f"{qs(p)}|{p['start_kind']}"] if p["start_kind"] else [],
        "skipped_levels": lambda p: p["skipped_levels"],
        "skips": lambda p: p["skips"],
        "missing_levels": lambda p: p["missing_levels"],
        "net_signs": lambda p: [f"{qs(p)}|{p['net_sign']}"],
        "weakest_link": lambda p: [f"{(p['weakest_link'] or {}).get('verification')}|{(p['weakest_link'] or {}).get('admission')}"],
        "flag_mix": lambda p: sorted(p["flag_mix"]),
        "ends": lambda p: [p["end"]],
        "resting_on_cleared_j1_s": lambda p: [qs(p)] if p["rests_on_cleared_j1_s"] else [],
    }
    for key, fn in per_class.items():
        p2[key] = {c: count(tables[c], fn) for c in CLASSES}
    p2["multi_readout"] = {c: {"paths": sum(1 for p in tables[c] if p["lane"] in MULTI_LANES),
                               "paths_parent_once": len({collapse_key(p) for p in tables[c] if p["lane"] in MULTI_LANES}),
                               "statements": len({s for p in tables[c] for s in p["multi_readout_stmt_ids"]}),
                               "parents": len({s for p in tables[c] for s in p["multi_readout_parents"]})} for c in CLASSES}
    p2["counter_evidence"] = {c: {
        "paths_with": sum(1 for p in tables[c] if p["counter_evidence_stmt_ids"]),
        "steps_with": sum(1 for p in tables[c] for s in p["steps"] if s["counter_evidence"]),
        "statements": len({sid for p in tables[c] for sid in p["counter_evidence_stmt_ids"]}),
        "by_polarity": count([ce for p in tables[c] for s in p["steps"] for ce in s["counter_evidence"]], lambda ce: [ce["polarity"]])}
        for c in CLASSES}
    p2["association_context"] = {c: {
        "paths_with": sum(1 for p in tables[c] if p["association_context"]),
        "statements": len({r["stmt_id"] for p in tables[c] for r in p["association_context"]}),
        "by_relation": count([r for p in tables[c] for r in p["association_context"]], lambda r: [r["relation"]])} for c in CLASSES}
    ckeys = [f"{c}|{t}|{ln}" for c in CLASSES for t in SIGN_TABLES for ln in LANES + ("ALL_LANES",)]
    p2["convergence"] = {k: {"nodes": len(conv[k]), "opposite_signs": sum(1 for r in conv[k] if r["opposite_signs"]),
                             "q1_paths": sum(r["Q1"]["paths"] for r in conv[k]),
                             "q1_paths_parent_once": sum(r["Q1"]["paths_parent_once"] for r in conv[k])} for k in ckeys if conv[k]}
    p2["ambiguity"] = {k: {"pairs": amb["pairs_" + k], "ambiguous": len(amb[k])} for k in ckeys if amb["pairs_" + k]}
    lwp = [p for p in allp if p["state"] == "LATE_WITHDRAWAL"]
    p2["late_withdrawal"] = {
        "paths_by_start_kind_table": count(lwp, lambda p: [f"{p['start_kind']}|{p['class']}|{p['sign_table']}|{p['lane']}"]),
        "ends_by_start_kind": count(lwp, lambda p: [f"{p['start_kind']}|{p['end']}"]),
        "starts_with_paths": count(lwp, lambda p: [f"{p['start_kind']}|{p['start']}"]),
        "lasting_adaptation_paths_by_bridges": count([p for p in lwp if p["start_kind"] == "LASTING_ADAPTATION"],
                                                     lambda p: ["+".join(p["bridge_names"]) or "none"])}
    m["pass2"] = p2
    lv = [r for r in gaps if r["kind"] == "LEVEL"]
    ur = [r for r in gaps if r["kind"] == "UNMAPPED_READOUT"]
    cc = [r for r in gaps if r["kind"] == "COUNTER_INTO_CONSTRUCT"]
    lw = [r for r in lv if r["state"] == "LATE_WITHDRAWAL"]
    m["gap_register"] = {
        "level_rows": len(lv), "capped_starts": sum(1 for r in lv if r["capped"]),
        "capped": [f"{qs(r)}|{r['start']}|{r['origin_stmt_id'] or ''}" for r in lv if r["capped"]],
        "by_missing_transition": count(lv, lambda r: [f"{qs(r)}|{r['missing_transition']}"]),
        "furthest_stepwise": count(lv, lambda r: [f"{qs(r)}|{r['furthest_level_stepwise']}"]),
        "furthest_with_skips": count(lv, lambda r: [f"{qs(r)}|{r['furthest_level_with_skips']}"]),
        "skipped_transitions": {f"{qs(r)}|{r['class']}|{r['transition']}": r["paths"] for r in gaps if r["kind"] == "SKIPPED_TRANSITION"},
        "missing_levels": {f"{qs(r)}|{r['class']}|{r['level']}": r["paths"] for r in gaps if r["kind"] == "MISSING_LEVEL"},
        "no_start": [{k: v for k, v in r.items() if k != "label"} for r in gaps if r["kind"] == "NO_START"],
        "late_withdrawal": {
            "starts_by_kind": count(lw, lambda r: [r["start_kind"]]),
            "missing_transition_by_kind": count(lw, lambda r: [f"{r['start_kind']}|{r['missing_transition']}"]),
            "furthest_stepwise_by_kind": count(lw, lambda r: [f"{r['start_kind']}|{r['furthest_level_stepwise']}"]),
            "furthest_with_skips_by_kind": count(lw, lambda r: [f"{r['start_kind']}|{r['furthest_level_with_skips']}"])},
        "adaptation_reversal_unknown": sum(1 for r in gaps if r["kind"] == "ADAPTATION_REVERSAL_UNKNOWN"),
        "counter_into_construct": {"statements": len(cc), "by_polarity": count(cc, lambda r: [r["polarity"]]),
                                   "by_object": count(cc, lambda r: [r["object"]]), "by_flag": count(cc, lambda r: [r["flag"]])},
        "unmapped_readout_phrases": len(ur), "unmapped_readout_records": sum(r["records"] for r in ur),
    }
    cts = usable_cterms(inp.bridge)
    m["interpretation"] = [{"construct": c, "paths": {k: p2["ends"][k].get(c, 0) for k in CLASSES}, "usable_c_terms": cts.get(c, [])}
                           for c in run2.ends_of(inp.bridge)]
    return m


# ---------------------------------------------------------------- the generated block
def jd(x):
    return json.dumps(x, sort_keys=True)


def block(m):
    L = [f"All tables: label {LABEL}. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. "
         "Paths are filed by class (FULL, PARTIAL, SHORTCUT), sign (SIGNED: net sign +1 or -1; UNSIGNED) and lane (HEADLINE: no "
         "bridge and a construct step resting on a statement read as one construct; BRIDGED; MULTI_READOUT; BRIDGED_MULTI_READOUT), "
         "24 tables, never mixed. A bridge is an assumption, not a statement.", ""]
    pr = m.get("proxy_review")
    if pr:
        L += ["## Proxy review of the activity-marker genes", "",
              f"Items {pr['items']}, judged {pr['judged']}; entered: {', '.join(pr['entered']) or 'none'}; not entered: "
              f"{', '.join(pr['not_entered']) or 'none'}. UniProt check: {jd(pr['uniprot_check'])}.", ""]
        L += table(["gene", "J1", "J2", "S", "J2 filtered", "final state", "direction", "entered"],
                   [[g["gene"], g["j1"], g["j2"], g["s"], g["j2_filtered"], g["final_state"], g["direction"], g["entered"]] for g in pr["genes"]]) + [""]
    st = m.get("starts")
    if st:
        L += ["## Starts by basis (pass 1)", "", f"Start sources: ChEMBL mechanisms in store v3; {st['attribution']}. Carried verdicts "
              f"({' and '.join(st['carried_verdicts']['from'])}): {jd(st['carried_verdicts']['by_final_state'])}.", ""]
        L += table(["question, state (, start kind)", "basis (or all starts)", "starts"],
                   [[k.replace("|", " "), b if b != "starts" else "all", n] for k, row in st["pass1_by_question_state_basis"].items()
                    for b, n in row.items()]) + [""]
    if m.get("pass1"):
        p, qd = m["pass1"], m["queue"]
        r = qd["relation_to_candidate_paths"]
        L += ["## Pass 1 (admitted and GATED statements) and the reachability queue", "",
              f"Candidate paths (enumerated, capped per start and state): {p['candidate_paths']} ({jd(p['candidate_paths_by_sign_table'])}); "
              f"capped starts {p['capped_starts']}. GATED statements usable: {qd['gated_usable']}; with a start-to-end walk within the hop cap: "
              f"{qd['gated_reachable']} (by route {jd(qd['gated_reachable_by_route'])}); queued: {qd['queued']}. Of the reachable, on "
              f"candidate paths {r['reachable_on_candidate_paths']}, not on them {r['reachable_not_on_candidate_paths']}; on candidate paths "
              f"but not reachable {r['on_candidate_paths_not_reachable']}; queued and not on a candidate path {r['queued_not_on_candidate_paths']}.", ""]
        L += table(["walk hops", "reachable GATED statements", "queued"],
                   [[h, n, qd["queued_by_walk_hops"].get(h, 0)] for h, n in sorted(qd["gated_reachable_by_walk_hops"].items(), key=lambda kv: int(kv[0]))]) + [""]
        L += table(["route", "relation", "queued"], split_rows(qd["queued_by_route_relation"], 2)) + [""]
    j, s = m["judging"], m["spend"]
    L += ["## On-demand judging", "",
          f"Queued {j['queued']}, judged {j['judged']}, not judged {j['not_judged']} ({jd(j['not_judged_by_reason'])}); arbiter calls "
          f"{j['arbiter_calls']}; verdicts carried from {' and '.join(j['carried_from'])}: {jd(j['carried'])}; cleared with an S answer "
          f"{j['cleared_with_s_answer']}; CLEARED statements used in pass 2 (R3 and on-demand): {j['cleared_used_in_pass2']}.", ""]
    L += table(["route", "text kind", "final state", "statements"],
               [[*k.split("|"), f, n] for k, c in j["by_route_text_kind"].items() for f, n in c.items()]) + [""]
    L += [f"Spend (seat prices): ${s['cost_usd_seat_prices']} of the ${s['cap_usd']} cap (box A9).", ""]
    L += table(["phase", "calls", "cost USD (seat prices)", "OpenRouter reported USD", "void calls"],
               [[k, v["calls"], v["cost_usd_seat_prices"], v["openrouter_reported_usd"], v["void_calls"]] if v else [k, 0, 0, 0, 0]
                for k, v in s["phases"].items()]) + [""]
    p2 = m.get("pass2")
    if not p2:
        return L + ["Pass 2: not run."]
    gr = p2["graph"]
    L += ["## Pass 2 (admitted and CLEARED statements only)", "",
          f"Usable statements: {gr['statements_usable']} (by admission {jd(gr['by_admission'])}; by flag {jd(gr['usable_by_flag'])}). "
          f"Bridge steps made: {jd(gr['bridges'])}; statements read under ACTIVITY_MEASURES: {jd(gr['activity_measures_read'])}; "
          f"marker genes accepted: {', '.join(gr['markers_accepted']) or 'none'}. Counter-evidence statements (never edges): "
          f"{jd(gr['counter_evidence_by_polarity'])}. Association statements (never steps): {jd(gr['association_statements'])}. "
          f"MULTI_READOUT statements usable {gr['multi_readout_usable']} from {gr['multi_readout_parents']} parents.", ""]
    L += table(["excluded because", "statements"], [[k, v] for k, v in gr["excluded_by_reason"].items() if v]) + [""]
    qstates = sorted({k for d in p2["by_lane"].values() for k in d} | {k.rsplit("|", 1)[0] for k in m["gap_register"]["furthest_stepwise"]})
    L += ["### Paths per question, state, class and sign: without bridges / with bridges (construct step read as one construct)", ""]
    cs = [(c, t) for c in CLASSES for t in SIGN_TABLES]
    L += table(["question", "state"] + [f"{c} {t}" for c, t in cs],
               [k.split("|") + [f"{p2['by_lane'][f'{c}|{t}|HEADLINE'].get(k, 0)} / {p2['by_lane'][f'{c}|{t}|BRIDGED'].get(k, 0)}" for c, t in cs]
                for k in qstates]) + [""]
    L += ["### MULTI_READOUT tables (one finding read as several constructs): without / with bridges, paths (each parent finding once)", ""]
    L += table(["question", "state"] + [f"{c} {t}" for c, t in cs],
               [k.split("|") + [f"{p2['by_lane'][f'{c}|{t}|MULTI_READOUT'].get(k, 0)} ({p2['by_lane_parent_once'][f'{c}|{t}|MULTI_READOUT'].get(k, 0)}) / "
                                f"{p2['by_lane'][f'{c}|{t}|BRIDGED_MULTI_READOUT'].get(k, 0)} ({p2['by_lane_parent_once'][f'{c}|{t}|BRIDGED_MULTI_READOUT'].get(k, 0)})"
                                for c, t in cs] for k in qstates]) + [""]
    L += ["### Bridge use", ""]
    L += table(["question", "state", "class", "sign", "bridge", "paths"], split_rows(p2["bridge_use"], 5)) + [""]
    L += table(["bridges on a path", "paths"], [[k, v] for k, v in p2["bridge_combinations"].items()]) + [""]
    L += table(["bridge", "distinct bridge steps on reported paths"], [[k, v] for k, v in p2["bridge_steps_used"].items()]) + [""]
    L += ["### Paths through cell-population (L3) and circuit (L4) variables", ""]
    L += table(["class", "sign", "lane", "paths", "through L3", "through L4", "through both", "through L3 or L4, by bridges"],
               [k.split("|") + [v["paths"], v["through_L3"], v["through_L4"], v["through_L3_and_L4"], jd(v["through_L3_or_L4_by_bridges"])]
                for k, v in p2["through_l3_l4"].items()]) + [""]
    L += table(["level", "node on SIGNED paths", "paths"], split_rows(p2["l3_l4_nodes_on_signed_paths"], 2)) + [""]
    L += table(["class", "skipped level", "paths"], [[c, k, v] for c in CLASSES for k, v in p2["skipped_levels"][c].items()]) + [""]
    L += table(["class", "missing level (PARTIAL)", "paths"], [[c, k, v] for c in CLASSES for k, v in p2["missing_levels"][c].items()]) + [""]
    L += table(["class", "question", "state", "start basis", "paths"], [[c] + r for c in CLASSES for r in split_rows(p2["by_start_basis"][c], 3)]) + [""]
    L += table(["class", "question", "state", "net sign", "paths"], [[c] + r for c in CLASSES for r in split_rows(p2["net_signs"][c], 3)]) + [""]
    L += ["### Counter-evidence, association context and MULTI_READOUT counts", ""]
    L += table(["class", "paths with counter-evidence", "steps with", "statements", "by polarity (step listings)"],
               [[c, v["paths_with"], v["steps_with"], v["statements"], jd(v["by_polarity"])] for c, v in p2["counter_evidence"].items()]) + [""]
    L += table(["class", "paths with association context", "statements", "by relation (path listings)"],
               [[c, v["paths_with"], v["statements"], jd(v["by_relation"])] for c, v in p2["association_context"].items()]) + [""]
    L += table(["class", "MULTI_READOUT paths", "the same, each parent once", "MULTI_READOUT statements", "parents"],
               [[c, v["paths"], v["paths_parent_once"], v["statements"], v["parents"]] for c, v in p2["multi_readout"].items()]) + [""]
    L += ["### Weakest link (lowest verification, then GATED-cleared before TRAVERSE)", ""]
    L += table(["class", "verification", "admission", "paths"], [[c] + r for c in CLASSES for r in split_rows(p2["weakest_link"][c], 2)]) + [""]
    L += ["### Convergence (Q1 and Q3) and ambiguity (tables with paths)", ""]
    keys = sorted(set(p2["convergence"]) | set(p2["ambiguity"]))
    L += table(["class", "sign", "lane", "shared nodes", "with opposite signs", "Q1 paths at them", "the same, each MULTI_READOUT parent once",
                "start-end pairs", "pairs with opposite net signs"],
               [k.split("|") + [p2["convergence"].get(k, {}).get("nodes", 0), p2["convergence"].get(k, {}).get("opposite_signs", 0),
                                p2["convergence"].get(k, {}).get("q1_paths", 0), p2["convergence"].get(k, {}).get("q1_paths_parent_once", 0),
                                p2["ambiguity"].get(k, {}).get("pairs", 0), p2["ambiguity"].get(k, {}).get("ambiguous", 0)] for k in keys]) + [""]
    lwp = p2["late_withdrawal"]
    L += ["### Late withdrawal by start kind", ""]
    L += table(["start kind", "class", "sign", "lane", "paths"], split_rows(lwp["paths_by_start_kind_table"], 4)) + [""]
    L += table(["start kind", "end", "paths"], split_rows(lwp["ends_by_start_kind"], 2)) + [""]
    L += table(["lasting-adaptation paths: bridges", "paths"], [[k, v] for k, v in lwp["lasting_adaptation_paths_by_bridges"].items()]) + [""]
    g = m["gap_register"]
    L += ["## Gap register", "",
          f"Start rows {g['level_rows']} (capped searches: {g['capped_starts']}); adaptations with UNKNOWN reversal: "
          f"{g['adaptation_reversal_unknown']}; cleared statements of other polarities into a construct: "
          f"{g['counter_into_construct']['statements']} ({jd(g['counter_into_construct']['by_polarity'])}); unmapped readout phrases "
          f"{g['unmapped_readout_phrases']} from {g['unmapped_readout_records']} quarantined records.", ""]
    L += table(["question", "state", "missing transition (stepwise)", "starts"], split_rows(g["by_missing_transition"], 3)) + [""]
    L += table(["question", "state", "furthest level with skips", "starts"], split_rows(g["furthest_with_skips"], 3)) + [""]
    L += table(["question", "state", "class", "skipped transition", "paths"], split_rows(g["skipped_transitions"], 4)) + [""]
    L += table(["question", "state", "class", "missing level", "paths"], split_rows(g["missing_levels"], 4)) + [""]
    lw = g["late_withdrawal"]
    L += table(["late-withdrawal start kind", "missing transition (stepwise)", "starts"], split_rows(lw["missing_transition_by_kind"], 2)) + [""]
    L += table(["late-withdrawal start kind", "furthest level with skips", "starts"], split_rows(lw["furthest_with_skips_by_kind"], 2)) + [""]
    for r in g["no_start"]:
        L += [f"No start: {r['question']} {r['state']} {r['start_kind']} (lasting adaptations {r['adaptations_lasting']}, "
              f"unknown reversal {r['adaptations_unknown_reversal']}, other {r['adaptations_other_reversal']}; Q1 drugs {r['q1_drugs']}).", ""]
    L += ["## Interpretation: constructs beside their usable bridge C-terms (for reading only)", ""]
    L += table(["construct"] + [f"{c} paths" for c in CLASSES] + ["usable C-terms"],
               [[r["construct"]] + [r["paths"][c] for c in CLASSES] + ["; ".join(r["usable_c_terms"]) or "none"] for r in m["interpretation"]])
    return L


def render(m, current=None):
    gen = BEGIN + "\n" + "\n".join(block(m)) + "\n" + END
    if current and BEGIN in current and END in current:
        a, rest = current.split(BEGIN, 1)
        return a + gen + rest.split(END, 1)[1]
    return TITLE + "\n" + gen + "\n"


def main(argv):
    opts = {"r3": "store/r3d", "run": "P5V"}
    check = "--check" in argv
    rest = [a for a in argv if a != "--check"]
    while rest:
        if rest[0] in ("--r3", "--run") and len(rest) > 1:
            opts[rest[0][2:]] = rest[1].replace("\\", "/").rstrip("/")
            rest = rest[2:]
        else:
            print(__doc__)
            return 2
    base = run2.runs_dir(opts["run"])
    m = metrics(run=opts["run"], r3=opts["r3"])
    mtext = dumps_doc(m)
    rp, mp = os.path.join(base, "REPORT.md"), os.path.join(base, "metrics.json")
    cur = open(rp, encoding="utf-8").read() if os.path.exists(rp) else None
    rtext = render(m, cur)
    if check:
        mcur = open(mp, encoding="utf-8").read() if os.path.exists(mp) else None
        stale = [n for n, a, b in (("metrics.json", mcur, mtext), ("REPORT.md", cur, rtext)) if a != b]
        print("report --check: " + ("OK" if not stale else "STALE " + ", ".join(stale)))
        return 0 if not stale else 1
    os.makedirs(base, exist_ok=True)
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write(mtext)
    with open(rp, "w", encoding="utf-8", newline="\n") as f:
        f.write(rtext)
    print("metrics.json and REPORT.md written;", json.dumps({"judging": m["judging"], "spend": m["spend"]["cost_usd_seat_prices"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
