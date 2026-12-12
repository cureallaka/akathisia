"""P5u engine v5: the run (HANDOFF-2026-10-08e P1-P5; registry/engine-x-v5.json). EXPLORATORY: no nulls, no time
slice, no gate queries; never reported as V-B, V-C or V-D; nothing is ranked. Offline: no network or model call.

    py -B discovery/mechmap/engine/v5/run.py pass1 --r3 store/r3e   # starts.json and queue.json in runs/P5U/;
                                                                    #   candidate paths in MM/work/p5u/
    py -B discovery/mechmap/engine/v5/run.py pass2 --r3 store/r3e   # runs/P5U/paths-<class>-<sign>[-<lane>].jsonl,
                                                                    #   convergence.json, ambiguity.json, gap-register.jsonl
    py -B discovery/mechmap/engine/v5/run.py --check --r3 store/r3e # exit 1 unless every tracked output regenerates
                                                                    #   byte for byte
Options: --r3 <store dir under MM> (default store/r3e), --run <run id> (default P5U).

As engine v4's run (engine/v4/run.py, imported unchanged as run4; its functions are reused where v5 changes nothing),
with the v5 graph (graph5.py: bare populations and regions read as their activity in every step, a population's
activity in a region merged into the population's, the population as the step's place, the SUFFICIENCY and NECESSITY
flags, the P5Y+P5Z+P5V carry, P5V's accepted marker genes), v3's starts and the v5 search (search5.py). The queue, the
24 tables, the lanes, convergence, ambiguity and the gap register are v4's. Each path carries its readings, its
populations and regions' activity and its flags (search5.py); pass 1 and pass 2 print their counts per question, state,
class, sign and lane.
"""
import collections
import json
import os
import sys

import v5path  # first: the import path; engine v4's run as run4
from graph import LABEL, MM, dumps_doc, gate_open, jsonl_text, route_name  # noqa: F401
from graph3 import quarantine_path
from graph4 import accepted_markers, proxy_review_path
from graph5 import CARRY_RUNS5, MARKER_RUN, Graph5, carried5, load_inputs5
from levels2 import Levels2
from search import PATH_CAP, path_sort_key
from search5 import Searcher5
from starts3 import load_gtopdb, starts_of3

run2, run3, run4 = v5path.run2, v5path.run3, v5path.run4
QUEUE_CAP = run4.QUEUE_CAP
TABLES, TABLE_FILES, TRACKED_PASS1, TRACKED_PASS2 = run4.TABLES, run4.TABLE_FILES, run4.TRACKED_PASS1, run4.TRACKED_PASS2
runs_dir, work_dir, ends_of, write_all, compare, sha256_file = (run2.runs_dir, run2.work_dir, run2.ends_of, run2.write_all,
                                                                run2.compare, run2.sha256_file)
tkey, table_of, by_class, by_table, by_sign_table, start_row, bridge_use = (run4.tkey, run4.table_of, run4.by_class, run4.by_table,
                                                                            run4.by_sign_table, run4.start_row, run4.bridge_use)
all_tables, gap_rows = run4.all_tables, run4.gap_rows
SCHEMA = "mechmap/p5u/{}/v1"
REGISTRY = "engine-x-v5.json"


# ---------------------------------------------------------------- one pass
def run_pass(inp, pass_no, templates=None, path_cap=PATH_CAP):
    graph = Graph5(inp, pass_no)
    levels = Levels2(inp.vocab, templates)
    ends = ends_of(inp.bridge)
    searcher = Searcher5(graph, levels, ends, path_cap=path_cap)
    starts, drugs, adapt = starts_of3(graph, levels, inp)
    runs = []
    for st in starts:
        paths, capped = searcher.paths(st)
        runs.append({"start": st, "paths": paths, "capped": capped, "reach": searcher.reach2(st)})
    return {"graph": graph, "levels": levels, "ends": ends, "starts": starts, "drugs": drugs, "adapt": adapt, "runs": runs,
            "searcher": searcher}


def graph_summary(res):
    g = res["graph"]
    out = run4.graph_summary(res)
    out.update({"activity_read": dict(sorted(g.read_counts.items())), "population_as_place": len(g.place_set),
                "population_as_place_usable": sum(1 for s in g.place_set if s in g.usable),
                "sn_flags": dict(sorted(g.sn_counts.items())), "markers_from": MARKER_RUN})
    return out


def through_counts(paths):
    """"<question>|<state>|<class>|<sign>|<lane>" -> paths, paths through a cell-population variable, through a
    region's activity, with a SUFFICIENCY or NECESSITY flag, and resting on an engine-x-v5 reading."""
    c = collections.defaultdict(collections.Counter)
    for p in paths:
        k = f"{p['question']}|{p['state']}|{p['class']}|{p['sign_table']}|{p['lane']}"
        c[k]["paths"] += 1
        c[k]["through_population"] += int(p["through_population"])
        c[k]["through_region_activity"] += int(p["through_region_activity"])
        c[k]["sn_flagged"] += int(bool(p["sn_flags"]))
        c[k]["with_reading"] += int(bool(p["activity_readings"]))
    return {k: dict(sorted(v.items())) for k, v in sorted(c.items())}


# ---------------------------------------------------------------- pass 1: the starts and the queue
def queue_doc(res):
    saved, run4.QUEUE_CAP = run4.QUEUE_CAP, QUEUE_CAP  # v4's queue under this module's cap
    try:
        doc = run4.queue_doc(res)
    finally:
        run4.QUEUE_CAP = saved
    doc.update({"schema": SCHEMA.format("queue"), "registry": REGISTRY,
                "rule": "GATED statements through which some start has a start-to-end walk within the hop cap, over node "
                        "states, without enumerating paths (engine-x-v4 queue, kept by engine-x-v5)"})
    cands = [p for r in res["runs"] for p in r["paths"]]
    doc["pass1"] = dict(doc["pass1"], graph=graph_summary(res), candidate_through=through_counts(cands))
    return doc


def starts_doc(starts, drugs, inp, pass_no=1):
    doc = run4.starts_doc(starts, drugs, inp, pass_no)
    doc.update({"schema": SCHEMA.format("starts"), "registry": REGISTRY, "markers_from": MARKER_RUN,
                "carried_verdicts": {"from": list(CARRY_RUNS5),
                                     "by_final_state": dict(sorted(collections.Counter(str(v) for v in inp.carried.values()).items()))}})
    return doc


def pass1_outputs(inp, templates=None, path_cap=PATH_CAP):
    res = run_pass(inp, 1, templates, path_cap)
    cands = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
    tracked = {"starts.json": dumps_doc(starts_doc(res["starts"], res["drugs"], inp, 1)), "queue.json": dumps_doc(queue_doc(res))}
    work = {"pass1-" + TABLE_FILES[k]: jsonl_text(p for p in cands if table_of(p) == k) for k in TABLES}
    return tracked, work, res


# ---------------------------------------------------------------- pass 2: the outputs
def relabel(doc, what):
    doc = dict(doc)
    doc.update({"schema": SCHEMA.format(what), "registry": REGISTRY})
    return doc


def convergence_doc(tables):
    return relabel(run4.convergence_doc(tables), "convergence")


def ambiguity_doc(tables):
    return relabel(run4.ambiguity_doc(tables), "ambiguity")


def pass2_outputs(inp, templates=None, path_cap=PATH_CAP, quarantine=None):
    res = run_pass(inp, 2, templates, path_cap)
    paths = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
    tables = all_tables(paths)
    tracked = {TABLE_FILES[k]: jsonl_text(tables[tkey(*k)]) for k in TABLES}
    tracked["convergence.json"] = dumps_doc(convergence_doc(tables))
    tracked["ambiguity.json"] = dumps_doc(ambiguity_doc(tables))
    tracked["gap-register.jsonl"] = jsonl_text(gap_rows(res, paths, run2.unmapped_readouts(quarantine)))
    return tracked, res


# ---------------------------------------------------------------- files and the command line
def print_summary(res, pass_no):
    run4.print_summary(res, pass_no)
    g = res["graph"]
    paths = [p for r in res["runs"] for p in r["paths"]]
    print("activity read", json.dumps(dict(g.read_counts), sort_keys=True), "population as place", len(g.place_set),
          "sn flags", json.dumps(dict(g.sn_counts), sort_keys=True))
    print("through populations and regions by question|state|class|sign|lane", json.dumps(through_counts(paths), sort_keys=True))


def parse(argv):
    o = run2.parse(argv)
    if o is None:
        return None
    if "--r3" not in argv:
        o["r3"] = "store/r3e"
    if "--run" not in argv:
        o["run"] = "P5U"
    return o


def main(argv):
    o = parse(argv)
    if o is None:
        print(__doc__)
        return 2
    if not (gate_open() and os.path.exists(os.path.join(MM, o["r3"], "gate.jsonl"))):
        print(f"BLOCKED: routes-v4.json gate is not OPEN or {o['r3']}/gate.jsonl is missing")
        return 3
    gt = load_gtopdb()
    if gt is None:
        print("BLOCKED: the GtoPdb bulk files are not in MM/work/cache/gtopdb/")
        return 3
    if accepted_markers(MARKER_RUN) is None:
        print(f"BLOCKED: {os.path.relpath(proxy_review_path(MARKER_RUN), MM)} is missing (P5V's proxy review)")
        return 3
    runs, work, qpath = runs_dir(o["run"]), work_dir(o["run"]), quarantine_path(o["r3"])

    def inputs(with_verdicts):
        return load_inputs5(r3=o["r3"], run=o["run"], with_verdicts=with_verdicts, gtopdb=gt)

    if o["cmd"] == "pass1":
        tracked, wk, res = pass1_outputs(inputs(False))
        write_all(wk, work)
        write_all(tracked, runs)
        print_summary(res, 1)
        q = json.loads(tracked["queue.json"])
        print("queue: gated usable", q["gated_usable"], "reachable", q["gated_reachable"], "queued", q["queued"], "by route",
              q["gated_reachable_by_route"], "queued by route|relation", q["queued_by_route_relation"], "by walk hops", q["queued_by_walk_hops"])
        print("relation to candidate paths", json.dumps(q["relation_to_candidate_paths"], sort_keys=True))
        print("candidate paths", q["pass1"]["candidate_paths"], q["pass1"]["candidate_paths_by_sign_table"], "capped starts", q["pass1"]["capped_starts"])
        c, _ = carried5()
        print("carried verdicts", json.dumps(dict(sorted(collections.Counter(map(str, c.values())).items())), sort_keys=True))
        print("gtopdb sha256", json.dumps(gt["sha256"], sort_keys=True))
        return 0
    if o["cmd"] == "pass2":
        tracked, res = pass2_outputs(inputs(True), quarantine=qpath)
        write_all(tracked, runs)
        print_summary(res, 2)
        print("quarantine sha256", sha256_file(qpath))
        return 0
    stale = compare(pass1_outputs(inputs(False))[0], runs)
    if all(os.path.exists(os.path.join(runs, n)) for n in TRACKED_PASS2):
        stale += compare(pass2_outputs(inputs(True), quarantine=qpath)[0], runs)
    else:
        stale += [n for n in TRACKED_PASS2 if not os.path.exists(os.path.join(runs, n))]
    print("run --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
    return 0 if not stale else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
