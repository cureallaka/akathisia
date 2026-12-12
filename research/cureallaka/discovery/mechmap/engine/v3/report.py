"""P5z engine v3: metrics and the generated block of the report (HANDOFF-2026-10-08b T5). EXPLORATORY; nothing is ranked.

    py -B discovery/mechmap/engine/v3/report.py           # runs/P5Z/metrics.json and the generated block of REPORT.md
    py -B discovery/mechmap/engine/v3/report.py --check   # exit 1 when either is stale
Options: --r3 <store dir under MM> (default store/r3d), --run <run id> (default P5Z).

Reads only generated files (runs/<RUN>: starts.json, queue.json, the six pass-2 path tables, convergence.json,
ambiguity.json, gap-register.jsonl, judging/verdicts.jsonl and items.jsonl, ledger.json; runs/P5Y/judging/ for the
carried verdicts and the earlier rendering's outcomes), the pass-2 graph's counts, and bridge-v1.json (constructs
beside their usable C-terms, for reading only). Per class, v2's metrics over both sign tables; then each class split
into SIGNED and UNSIGNED; MULTI_READOUT and CLEARED_J1_S counts; association context; late withdrawal by start kind;
judging outcomes by route and text kind. No wall-clock timestamp. Prose outside the markers is kept.
"""
import collections
import json
import os
import sys

import v3path  # first: the import path, and engine v2's run and report under their own names
from graph import LABEL, MM, dumps_doc, load_registry, read_jsonl
from graph3 import CARRY_FROM, Graph3, carried_verdicts, load_inputs3, parent_id, quarantine_path, s_verdict_files
from levels2 import CLASSES
from starts3 import ATTRIBUTION, load_gtopdb
from states3 import SIGN_TABLES

report2 = v3path.report2
run2 = v3path.run2
count, qs, sha, load, usable_cterms, table, split_rows = (report2.count, report2.qs, report2.sha, report2.load,
                                                           report2.usable_cterms, report2.table, report2.split_rows)
BEGIN = "<!-- BEGIN GENERATED (engine/v3/report.py) -->"
END = "<!-- END GENERATED -->"
TITLE = "# Mechanism Map P5z: engine v3, one exploratory run on store r3d (EXPLORATORY)\n"
TABLES = tuple((c, t) for c in CLASSES for t in SIGN_TABLES)


def table_file(c, t):
    return f"paths-{c.lower()}-{t.lower()}.jsonl"


def input_files(r3, run, mm=MM):
    return (("store/v3/statements-b.jsonl.gz", "store/v3/entities.jsonl", "store/v2/admission.jsonl", f"{r3}/statements-b.jsonl",
             f"{r3}/entities.jsonl", f"{r3}/gate.jsonl") + s_verdict_files(r3, mm)
            + ("registry/routes-v4.json", "registry/engine-x-v3.json", "registry/engine-x-v2.json", "registry/engine-x-v1.json",
               "registry/templates-v3.json", "registry/vocab-v3.json", "registry/bridge-v1.json", "runs/P0/engagement/drugs.json",
               f"runs/{CARRY_FROM}/judging/verdicts.jsonl", f"runs/{CARRY_FROM}/judging/items.jsonl", f"runs/{run}/judging/verdicts.jsonl"))


def text_kind_outcomes(verdicts, items):
    """"<route>|<text kind>" -> final state -> statements."""
    kind = {r["stmt_id"]: r.get("text_slot") for r in items or []}
    out = collections.defaultdict(collections.Counter)
    for v in verdicts or []:
        out[f"{v.get('route')}|{kind.get(v.get('stmt_id'))}"][str(v.get("final_state"))] += 1
    return {k: dict(sorted(c.items())) for k, c in sorted(out.items())}


def metrics(run="P5Z", r3="store/r3d", mm=MM, inp=None, base=None):
    base = base or run2.runs_dir(run, mm)
    starts, q = load(base, "starts.json"), load(base, "queue.json")
    split = {(c, t): load(base, table_file(c, t), True) for c, t in TABLES}
    conv, amb, gaps = load(base, "convergence.json"), load(base, "ambiguity.json"), load(base, "gap-register.jsonl", True)
    verdicts = load(base, os.path.join("judging", "verdicts.jsonl"), True) or []
    items = load(base, os.path.join("judging", "items.jsonl"), True) or []
    ledger = load(base, "ledger.json")
    inp = inp or load_inputs3(mm, r3=r3, run=run, gtopdb=load_gtopdb())
    g = Graph3(inp, 2)
    m = {"label": LABEL, "schema": "mechmap/p5z/metrics/v1", "registry": "engine-x-v3.json",
         "inputs_sha256": {k: sha(os.path.join(mm, k)) for k in input_files(r3, run, mm)}}
    m["inputs_sha256"][os.path.relpath(quarantine_path(r3, mm), mm).replace("\\", "/") + " (gitignored)"] = sha(quarantine_path(r3, mm))
    if starts:
        m["starts"] = {"attribution": ATTRIBUTION, "gtopdb": starts["gtopdb"], "pass1_by_question_state_basis": starts["counts"],
                       "binds_targets_by_sign": count(starts["starts"], lambda s: [f"{s['question']}|{s['state']}|{v}" for v in s["binds"].values()])}
    if q:
        m["pass1"] = {k: q["pass1"][k] for k in ("candidate_paths", "candidate_paths_by_class", "candidate_paths_by_table",
                                                  "capped_starts", "graph")}
        m["pass1"].update({k: q[k] for k in ("gated_on_candidate_paths", "gated_on_candidate_paths_by_route", "queued",
                                             "queued_by_route_relation")})
    queued = {r["stmt_id"]: r for r in (q or {}).get("queue", [])}
    by_route = collections.defaultdict(collections.Counter)
    for v in verdicts:
        by_route[queued.get(v.get("stmt_id"), {}).get("route")][v.get("final_state")] += 1
    carried, _cs, dropped = carried_verdicts(mm, CARRY_FROM)
    p5y_dir = os.path.join(mm, "runs", CARRY_FROM, "judging")
    p5y_items = read_jsonl(os.path.join(p5y_dir, "items.jsonl")) if os.path.exists(os.path.join(p5y_dir, "items.jsonl")) else []
    p5y_verdicts = read_jsonl(os.path.join(p5y_dir, "verdicts.jsonl")) if os.path.exists(os.path.join(p5y_dir, "verdicts.jsonl")) else []
    m["judging"] = {"queued": len(queued), "judged": len(verdicts),
                    "not_judged": len(set(queued) - {v.get("stmt_id") for v in verdicts}),
                    "not_judged_by_reason": count([r for r in items if r.get("not_judged")], lambda r: [r["not_judged"]]),
                    "by_final_state": dict(sorted(collections.Counter(str(v.get("final_state")) for v in verdicts).items())),
                    "by_route": {str(k): dict(sorted((str(a), b) for a, b in c.items())) for k, c in sorted(by_route.items(), key=lambda kv: str(kv[0]))},
                    "by_route_text_kind": text_kind_outcomes(verdicts, items),
                    "p5y_by_route_text_kind": text_kind_outcomes(p5y_verdicts, p5y_items),
                    "arbiter_calls": sum(1 for v in verdicts if v.get("arbiter_called")),
                    "carried_from_p5y": dict(sorted(collections.Counter(str(v) for v in carried.values()).items())),
                    "p5y_fallback_not_carried": len(dropped),
                    "p5y_fallback_requeued": sum(1 for s in queued if s in dropped),
                    "cleared_with_s_answer": len(inp.ondemand_s), "cleared_used_in_pass2": g.admission_counts.get("CLEARED", 0)}
    ph = ((ledger or {}).get("phases") or {}).get("judging")
    m["spend"] = None if not ph else {"phase": "judging", "calls": ph["calls"], "cost_usd_seat_prices": ph["costUsd"],
                                      "openrouter_reported_usd": ph.get("openrouter_cost_usd"), "void_calls": ph.get("void_calls"),
                                      "by_seat": {k: {"calls": v["calls"], "cost_usd": v["costUsd"]} for k, v in sorted(ph["by_seat"].items())},
                                      "cap_usd": load_registry("engine-x-v3.json", os.path.join(mm, "registry"))["cap_usd"]}
    if any(t is None for t in split.values()) or gaps is None:
        m["pass2"] = None
        return m
    tables = {c: [p for t in SIGN_TABLES for p in split[(c, t)]] for c in CLASSES}
    p2 = {"graph": {"statements_usable": len(g.usable), "by_admission": dict(sorted(g.admission_counts.items())),
                    "excluded_by_reason": dict(g.excluded), "bare_node_reading": dict(sorted(g.bare_read.items())),
                    "usable_by_flag": dict(sorted(collections.Counter(g.flag[s] for s in g.usable).items())),
                    "counter_evidence_by_polarity": dict(sorted(collections.Counter(r.get("polarity") for r in g.counter_records.values()).items())),
                    "association_statements": dict(sorted(g.context_counts.items())),
                    "context_statements_by_relation": dict(sorted(collections.Counter(r["relation"] for r in g.context.values()).items())),
                    "multi_readout_usable": len(g.multi), "multi_readout_parents": len({parent_id(s) for s in g.multi})}}
    per_class = {
        "paths": lambda p: [qs(p)],
        "resting_on_cleared_j1_s": lambda p: [qs(p)] if p["rests_on_cleared_j1_s"] else [],
        "through_multi_readout": lambda p: [qs(p)] if p["multi_readout"] else [],
        "by_start_basis": lambda p: [f"{qs(p)}|{b}" for b in p["start_basis"]],
        "by_start_kind": lambda p: [f"{qs(p)}|{p['start_kind']}"] if p["start_kind"] else [],
        "q3_start_signs": lambda p: [f"{p['start_sign']}"] if p["question"] == "Q3" and p["start_basis"] != ["TARGET"] else [],
        "skipped_levels": lambda p: p["skipped_levels"],
        "skips": lambda p: p["skips"],
        "missing_levels": lambda p: p["missing_levels"],
        "net_signs": lambda p: [f"{qs(p)}|{p['net_sign']}"],
        "through_focus": lambda p: [f"{qs(p)}|{p['through_focus']}"],
        "weakest_link": lambda p: [f"{(p['weakest_link'] or {}).get('verification')}|{(p['weakest_link'] or {}).get('admission')}"],
        "flag_mix": lambda p: sorted(p["flag_mix"]),
        "ends": lambda p: [p["end"]],
        "starts": lambda p: [f"{qs(p)}|{p['start']}"],
    }
    for key, fn in per_class.items():
        p2[key] = {c: count(tables[c], fn) for c in CLASSES}
    p2["by_table"] = {f"{c}|{t}": {
        "paths": count(split[(c, t)], lambda p: [qs(p)]),
        "through_multi_readout": count(split[(c, t)], lambda p: [qs(p)] if p["multi_readout"] else []),
        "resting_on_cleared_j1_s": count(split[(c, t)], lambda p: [qs(p)] if p["rests_on_cleared_j1_s"] else []),
        "late_withdrawal_by_start_kind": count(split[(c, t)], lambda p: [p["start_kind"]] if p["start_kind"] else [])}
        for c, t in TABLES}
    p2["multi_readout"] = {c: {"paths": sum(1 for p in tables[c] if p["multi_readout"]),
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
    tk = [f"{c}|{t}" for c, t in TABLES]
    p2["convergence"] = {k: {"nodes": len(conv[k]), "opposite_signs": sum(1 for r in conv[k] if r["opposite_signs"]),
                             "q1_paths": sum(r["Q1"]["paths"] for r in conv[k]),
                             "q1_paths_parent_once": sum(r["Q1"]["paths_parent_once"] for r in conv[k])} for k in tk}
    p2["ambiguity"] = {k: {"pairs": amb["pairs_" + k], "ambiguous": len(amb[k])} for k in tk}
    m["pass2"] = p2
    lv = [r for r in gaps if r["kind"] == "LEVEL"]
    ur = [r for r in gaps if r["kind"] == "UNMAPPED_READOUT"]
    cc = [r for r in gaps if r["kind"] == "COUNTER_INTO_CONSTRUCT"]
    lw = [r for r in lv if r["state"] == "LATE_WITHDRAWAL"]
    m["gap_register"] = {
        "level_rows": len(lv), "capped_starts": sum(1 for r in lv if r["capped"]),
        "starts_by_question_state_basis": count(lv, lambda r: [f"{qs(r)}|{b}" for b in r["basis"]]),
        "by_missing_transition": count(lv, lambda r: [f"{qs(r)}|{r['missing_transition']}"]),
        "furthest_stepwise": count(lv, lambda r: [f"{qs(r)}|{r['furthest_level_stepwise']}"]),
        "furthest_with_skips": count(lv, lambda r: [f"{qs(r)}|{r['furthest_level_with_skips']}"]),
        "skipped_transitions": {f"{qs(r)}|{r['class']}|{r['transition']}": r["paths"] for r in gaps if r["kind"] == "SKIPPED_TRANSITION"},
        "missing_levels": {f"{qs(r)}|{r['class']}|{r['level']}": r["paths"] for r in gaps if r["kind"] == "MISSING_LEVEL"},
        "no_start": [{k: v for k, v in r.items() if k != "label"} for r in gaps if r["kind"] == "NO_START"],
        "late_withdrawal": {
            "starts_by_kind": count(lw, lambda r: [r["start_kind"]]),
            "missing_transition_by_kind": count(lw, lambda r: [f"{r['start_kind']}|{r['missing_transition']}"]),
            "furthest_with_skips_by_kind": count(lw, lambda r: [f"{r['start_kind']}|{r['furthest_level_with_skips']}"]),
            "paths_by_kind_table": {f"{r_k}|{t}": n for r_k, t, n in sorted(
                (k, t, sum(r["paths_by_table"][t] for r in lw if r["start_kind"] == k))
                for k in sorted({r["start_kind"] for r in lw}) for t in sorted({t for r in lw for t in r["paths_by_table"]})) if n}},
        "adaptation_reversal_unknown": sum(1 for r in gaps if r["kind"] == "ADAPTATION_REVERSAL_UNKNOWN"),
        "counter_into_construct": {"statements": len(cc), "by_polarity": count(cc, lambda r: [r["polarity"]]),
                                   "by_object": count(cc, lambda r: [r["object"]]), "by_flag": count(cc, lambda r: [r["flag"]])},
        "unmapped_readout_phrases": len(ur), "unmapped_readout_records": sum(r["records"] for r in ur),
        "unmapped_readout_by_side": dict(sorted(sum((collections.Counter(r["sides"]) for r in ur), collections.Counter()).items())),
    }
    cts = usable_cterms(inp.bridge)
    m["interpretation"] = [{"construct": c, "paths": {k: p2["ends"][k].get(c, 0) for k in CLASSES}, "usable_c_terms": cts.get(c, [])}
                           for c in run2.ends_of(inp.bridge)]
    return m


# ---------------------------------------------------------------- the generated block
def block(m):
    L = [f"All tables: label {LABEL}. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. "
         "FULL, PARTIAL and SHORTCUT paths, each split into SIGNED (net sign +1 or -1) and UNSIGNED, are separate tables "
         "in the files.", ""]
    st = m.get("starts")
    if st:
        L += ["## Starts by basis (pass 1)", "", f"Start sources: ChEMBL mechanisms in store v3; {st['attribution']}.", ""]
        L += table(["question, state (, start kind)", "basis (or all starts)", "starts"],
                   [[k.replace("|", " "), b if b != "starts" else "all", n] for k, row in st["pass1_by_question_state_basis"].items()
                    for b, n in row.items()]) + [""]
        L += table(["question", "state", "BINDS step sign", "start targets"], split_rows(st["binds_targets_by_sign"], 3)) + [""]
    if m.get("pass1"):
        p = m["pass1"]
        L += ["## Pass 1 (admitted and GATED statements) and the queue", "",
              f"Candidate paths: {p['candidate_paths']} ({json.dumps(p['candidate_paths_by_table'], sort_keys=True)}); capped starts "
              f"{p['capped_starts']}. GATED statements on candidate paths: {p['gated_on_candidate_paths']} (by route: "
              f"{json.dumps(p['gated_on_candidate_paths_by_route'], sort_keys=True)}); queued: {p['queued']}.", ""]
        L += table(["route", "relation", "queued"], split_rows(p["queued_by_route_relation"], 2)) + [""]
    j, s = m["judging"], m["spend"]
    L += ["## On-demand judging", "",
          f"Queued {j['queued']}, judged {j['judged']}, not judged {j['not_judged']} "
          f"({json.dumps(j['not_judged_by_reason'], sort_keys=True)}); arbiter calls {j['arbiter_calls']}; P5Y verdicts carried "
          f"{json.dumps(j['carried_from_p5y'], sort_keys=True)}; P5Y fallback verdicts not carried {j['p5y_fallback_not_carried']}, "
          f"requeued {j['p5y_fallback_requeued']}; cleared with an S answer {j['cleared_with_s_answer']}; CLEARED statements "
          f"used in pass 2 (R3 and on-demand): {j['cleared_used_in_pass2']}.", ""]
    L += table(["run", "route", "text kind", "final state", "statements"],
               [[run, *k.split("|"), f, n] for run, d in (("P5Z", j["by_route_text_kind"]), ("P5Y", j["p5y_by_route_text_kind"]))
                for k, c in d.items() for f, n in c.items()]) + [""]
    if s:
        L += [f"Spend (seat prices): ${s['cost_usd_seat_prices']} of the ${s['cap_usd']} cap; OpenRouter reported "
              f"${s['openrouter_reported_usd']}; calls {s['calls']}, void {s['void_calls']}.", ""]
        L += table(["seat", "calls", "cost USD"], [[k, v["calls"], v["cost_usd"]] for k, v in s["by_seat"].items()]) + [""]
    else:
        L += ["Spend: no judging phase in the seat ledger.", ""]
    p2 = m.get("pass2")
    if not p2:
        return L + ["Pass 2: not run."]
    gr = p2["graph"]
    L += ["## Pass 2 (admitted and CLEARED statements only)", "",
          f"Usable statements: {gr['statements_usable']} (by admission {json.dumps(gr['by_admission'], sort_keys=True)}; by flag "
          f"{json.dumps(gr['usable_by_flag'], sort_keys=True)}). Read with a bare node: {json.dumps(gr['bare_node_reading'], sort_keys=True)}. "
          f"Counter-evidence statements (never edges): {json.dumps(gr['counter_evidence_by_polarity'], sort_keys=True)}. "
          f"Association statements (never steps): {json.dumps(gr['association_statements'], sort_keys=True)}; context statements "
          f"{json.dumps(gr['context_statements_by_relation'], sort_keys=True)}. MULTI_READOUT statements usable "
          f"{gr['multi_readout_usable']} from {gr['multi_readout_parents']} parents.", ""]
    L += table(["excluded because", "statements"], [[k, v] for k, v in gr["excluded_by_reason"].items() if v]) + [""]
    keys = [f"{c}|{t}" for c, t in TABLES]
    qstates = sorted({k for t in keys for k in p2["by_table"][t]["paths"]} | {k.rsplit("|", 1)[0] for k in m["gap_register"]["furthest_stepwise"]})
    L += ["### Paths per question, state, class and sign table", ""]
    L += table(["question", "state"] + [k.replace("|", " ") for k in keys],
               [k.split("|") + [p2["by_table"][t]["paths"].get(k, 0) for t in keys] for k in qstates]) + [""]
    L += table(["question", "state"] + [f"{k.replace('|', ' ')} via MULTI_READOUT / on CLEARED_J1_S" for k in keys],
               [k.split("|") + [f"{p2['by_table'][t]['through_multi_readout'].get(k, 0)} / {p2['by_table'][t]['resting_on_cleared_j1_s'].get(k, 0)}"
                                for t in keys] for k in qstates]) + [""]
    L += table(["class", "skipped level", "paths"], [[c, k, v] for c in CLASSES for k, v in p2["skipped_levels"][c].items()]) + [""]
    L += table(["class", "missing level (PARTIAL)", "paths"], [[c, k, v] for c in CLASSES for k, v in p2["missing_levels"][c].items()]) + [""]
    L += table(["class", "question", "state", "start basis", "paths"], [[c] + r for c in CLASSES for r in split_rows(p2["by_start_basis"][c], 3)]) + [""]
    L += table(["class", "Q3 drug start sign", "paths"], [[c, k, v] for c in CLASSES for k, v in p2["q3_start_signs"][c].items()]) + [""]
    L += table(["class", "question", "state", "net sign", "paths"], [[c] + r for c in CLASSES for r in split_rows(p2["net_signs"][c], 3)]) + [""]
    L += ["### Counter-evidence and association context beside the paths", ""]
    L += table(["class", "paths with counter-evidence", "steps with", "statements", "by polarity (step listings)"],
               [[c, v["paths_with"], v["steps_with"], v["statements"], json.dumps(v["by_polarity"], sort_keys=True)]
                for c, v in p2["counter_evidence"].items()]) + [""]
    L += table(["class", "paths with association context", "statements", "by relation (path listings)"],
               [[c, v["paths_with"], v["statements"], json.dumps(v["by_relation"], sort_keys=True)] for c, v in p2["association_context"].items()]) + [""]
    L += table(["class", "paths via MULTI_READOUT", "MULTI_READOUT statements", "parents"],
               [[c, v["paths"], v["statements"], v["parents"]] for c, v in p2["multi_readout"].items()]) + [""]
    L += ["### Weakest link (lowest verification, then GATED-cleared before TRAVERSE)", ""]
    L += table(["class", "verification", "admission", "paths"], [[c] + r for c in CLASSES for r in split_rows(p2["weakest_link"][c], 2)]) + [""]
    L += ["### Convergence (Q1 and Q3) and ambiguity", ""]
    L += table(["class", "sign table", "shared nodes", "with opposite signs", "Q1 paths at them", "the same, each MULTI_READOUT parent once",
                "start-end pairs", "pairs with opposite net signs"],
               [k.split("|") + [p2["convergence"][k]["nodes"], p2["convergence"][k]["opposite_signs"], p2["convergence"][k]["q1_paths"],
                                p2["convergence"][k]["q1_paths_parent_once"], p2["ambiguity"][k]["pairs"], p2["ambiguity"][k]["ambiguous"]]
                for k in keys]) + [""]
    g = m["gap_register"]
    L += ["## Gap register", "",
          f"Start rows {g['level_rows']} (capped searches: {g['capped_starts']}); adaptations with UNKNOWN reversal: "
          f"{g['adaptation_reversal_unknown']}; cleared statements of other polarities into a construct: "
          f"{g['counter_into_construct']['statements']} ({json.dumps(g['counter_into_construct']['by_polarity'], sort_keys=True)}); "
          f"unmapped readout phrases {g['unmapped_readout_phrases']} from {g['unmapped_readout_records']} quarantined records "
          f"(by side: {json.dumps(g['unmapped_readout_by_side'], sort_keys=True)}).", ""]
    L += table(["question", "state", "missing transition (stepwise)", "starts"], split_rows(g["by_missing_transition"], 3)) + [""]
    L += table(["question", "state", "furthest level with skips", "starts"], split_rows(g["furthest_with_skips"], 3)) + [""]
    L += table(["question", "state", "class", "skipped transition", "paths"], split_rows(g["skipped_transitions"], 4)) + [""]
    L += table(["question", "state", "class", "missing level", "paths"], split_rows(g["missing_levels"], 4)) + [""]
    lw = g["late_withdrawal"]
    L += ["### Late withdrawal by start kind", ""]
    L += table(["start kind", "starts"], [[k, v] for k, v in lw["starts_by_kind"].items()]) + [""]
    L += table(["start kind", "missing transition (stepwise)", "starts"], split_rows(lw["missing_transition_by_kind"], 2)) + [""]
    L += table(["start kind", "furthest level with skips", "starts"], split_rows(lw["furthest_with_skips_by_kind"], 2)) + [""]
    L += table(["start kind", "class", "sign table", "paths"], [k.split("|", 1)[:1] + k.split("|", 1)[1].split("|") + [v]
                                                                for k, v in lw["paths_by_kind_table"].items()]) + [""]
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
    opts = {"r3": "store/r3d", "run": "P5Z"}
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
    print("metrics.json and REPORT.md written;", json.dumps({"judging": m["judging"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
