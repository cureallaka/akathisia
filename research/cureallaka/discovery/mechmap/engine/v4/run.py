"""P5v engine v4: the run (HANDOFF-2026-10-08c P1-P5; registry/engine-x-v4.json). EXPLORATORY: no nulls, no time
slice, no gate queries; never reported as V-B, V-C or V-D; nothing is ranked. Offline: no network or model call.

    py -B discovery/mechmap/engine/v4/run.py pass1 --r3 store/r3d   # starts.json and queue.json in runs/P5V/;
                                                                    #   candidate paths in MM/work/p5v/
    py -B discovery/mechmap/engine/v4/run.py pass2 --r3 store/r3d   # runs/P5V/paths-<class>-<sign>[-<lane>].jsonl,
                                                                    #   convergence.json, ambiguity.json, gap-register.jsonl
    py -B discovery/mechmap/engine/v4/run.py --check --r3 store/r3d # exit 1 unless every tracked output regenerates
                                                                    #   byte for byte
Options: --r3 <store dir under MM> (default store/r3d), --run <run id> (default P5V).

As engine v3's run (engine/v3/run.py, imported unchanged; its functions are reused where v4 changes nothing), with the
v4 graph (graph4.py: the bridges, the merged activity measures, the P5Y+P5Z carry), v3's starts and the v4 search
(search4.py). The accepted marker genes come from runs/<RUN>/proxy-review.json (T2); without it nothing runs.
The queue (engine-x-v4 queue): every GATED statement through which some start has a start-to-end walk within the hop
cap, computed over node states without enumerating paths, ordered by that walk's length in hops, then stmt_id, at
most QUEUE_CAP. Candidate paths are still enumerated (capped per start and state) for pass 1's counts and the work
files, and the queue reports its relation to them. Pass 2 over admitted and CLEARED statements only; only pass-2
paths are reported: 24 tables, FULL, PARTIAL and SHORTCUT, each SIGNED or UNSIGNED, each in one lane (HEADLINE: no
bridge, the construct step not resting only on MULTI_READOUT copies; BRIDGED; MULTI_READOUT; BRIDGED_MULTI_READOUT),
never mixed and never ranked. Convergence and ambiguity per table and per class and sign over all lanes, every
MULTI_READOUT parent counted once (paths_parent_once). The gap register is v3's, its LEVEL rows counting paths per
table.
"""
import collections
import json
import os
import sys

import v4path  # first: the import path; engine v3's run as run3
from graph import LABEL, MM, dumps_doc, gate_open, jsonl_text, route_name
from graph3 import quarantine_path
from graph4 import CARRY_RUNS, Graph4, accepted_markers, carried4, load_inputs4, proxy_review_path
from levels import LEVEL_NAMES
from levels2 import CLASSES, Levels2
from search import PATH_CAP, path_sort_key
from search4 import LANES, Searcher4
from starts3 import load_gtopdb, start_counts3, starts_of3
from starts3 import starts_doc as starts_doc3
from states3 import SIGN_TABLES

run2, run3 = v4path.run2, v4path.run3
QUEUE_CAP = 300  # engine-x-v4 queue: at most 300
LANE_SUFFIX = {"HEADLINE": "", "BRIDGED": "-bridged", "MULTI_READOUT": "-multi", "BRIDGED_MULTI_READOUT": "-bridged-multi"}
TABLES = tuple((c, t, ln) for c in CLASSES for t in SIGN_TABLES for ln in LANES)
TABLE_FILES = {(c, t, ln): f"paths-{c.lower()}-{t.lower()}{LANE_SUFFIX[ln]}.jsonl" for c, t, ln in TABLES}
TRACKED_PASS1 = ("starts.json", "queue.json")
TRACKED_PASS2 = tuple(TABLE_FILES[k] for k in TABLES) + ("convergence.json", "ambiguity.json", "gap-register.jsonl")
runs_dir, work_dir, ends_of, write_all, compare, sha256_file = (run2.runs_dir, run2.work_dir, run2.ends_of, run2.write_all,
                                                                run2.compare, run2.sha256_file)


def tkey(c, t, ln=None):
    return f"{c}|{t}" if ln is None else f"{c}|{t}|{ln}"


def table_of(p):
    return (p["class"], p["sign_table"], p["lane"])


# ---------------------------------------------------------------- one pass
def run_pass(inp, pass_no, templates=None, path_cap=PATH_CAP):
    graph = Graph4(inp, pass_no)
    levels = Levels2(inp.vocab, templates)
    ends = ends_of(inp.bridge)
    searcher = Searcher4(graph, levels, ends, path_cap=path_cap)
    starts, drugs, adapt = starts_of3(graph, levels, inp)
    runs = []
    for st in starts:
        paths, capped = searcher.paths(st)
        runs.append({"start": st, "paths": paths, "capped": capped, "reach": searcher.reach2(st)})
    return {"graph": graph, "levels": levels, "ends": ends, "starts": starts, "drugs": drugs, "adapt": adapt, "runs": runs,
            "searcher": searcher}


def by_class(paths):
    return run2.by_class(paths)


def by_table(paths):
    c = collections.Counter(table_of(p) for p in paths)
    return {tkey(*k): c.get(k, 0) for k in TABLES}


def by_sign_table(paths):
    c = collections.Counter((p["class"], p["sign_table"]) for p in paths)
    return {tkey(cl, t): c.get((cl, t), 0) for cl in CLASSES for t in SIGN_TABLES}


def start_row(r):
    st = r["start"]
    row = run2.start_row(r)
    row.update({"start_kind": st.start_kind, "binds": dict(sorted(st.binds.items())), "paths_by_table": by_table(r["paths"])})
    return row


def graph_summary(res):
    g = res["graph"]
    out = run3.graph_summary(res)
    out.update({"bridges": {k: dict(v) for k, v in sorted(g.bridge_counts.items())}, "activity_measures_read": dict(g.measures_counts),
                "markers_accepted": sorted(g.inp.markers)})
    return out


def bridge_use(paths):
    """"<question>|<state>|<class>|<sign>|<bridge>" -> paths using it."""
    return dict(sorted(collections.Counter(f"{p['question']}|{p['state']}|{p['class']}|{p['sign_table']}|{b}" for p in paths
                                           for b in p["bridge_names"]).items()))


# ---------------------------------------------------------------- pass 1: the starts and the queue
def walk_lengths(res):
    """stmt_id -> the shortest start-to-end walk through it over all starts (GATED statements only)."""
    g, s = res["graph"], res["searcher"]
    best = {}
    for st in res["starts"]:
        for sid, n in s.through_lengths(st, lambda x: g.admission.get(x) == "GATED").items():
            if n < best.get(sid, float("inf")):
                best[sid] = n
    return best


def queue_doc(res):
    g = res["graph"]
    walks = walk_lengths(res)
    on_paths = collections.Counter()
    for r in res["runs"]:
        for p in r["paths"]:
            for sid in p["stmt_ids"]:
                if g.admission.get(sid) == "GATED":
                    on_paths[sid] += 1
    order = sorted(walks, key=lambda s: (walks[s], s))
    rows = []
    for sid in order[:QUEUE_CAP]:
        rec = g.usable[sid]
        ev = rec.get("evidence") or {}
        rows.append({"stmt_id": sid, "route": route_name(rec), "relation": rec["relation"], "pmid": ev.get("pmid"),
                     "verification": ev.get("verification"), "walk_hops": walks[sid], "candidate_paths": on_paths.get(sid, 0)})
    cands = [p for r in res["runs"] for p in r["paths"]]
    gated = [s for s, a in g.admission.items() if a == "GATED"]
    return {
        "label": LABEL, "schema": "mechmap/p5v/queue/v1", "registry": "engine-x-v4.json", "pass": 1, "cap": QUEUE_CAP,
        "rule": "GATED statements through which some start has a start-to-end walk within the hop cap, over node states, "
                "without enumerating paths (engine-x-v4 queue)",
        "order": "the shortest start-to-end walk through the statement (hops), then stmt_id",
        "gated_usable": len(gated), "gated_reachable": len(walks), "queued": len(rows),
        "gated_reachable_by_route": dict(sorted(collections.Counter(route_name(g.usable[s]) for s in walks).items())),
        "gated_reachable_by_walk_hops": dict(sorted(collections.Counter(str(n) for n in walks.values()).items())),
        "queued_by_route_relation": dict(sorted(collections.Counter(f"{r['route']}|{r['relation']}" for r in rows).items())),
        "queued_by_walk_hops": dict(sorted(collections.Counter(str(r["walk_hops"]) for r in rows).items())),
        "relation_to_candidate_paths": {
            "gated_on_candidate_paths": len(on_paths),
            "reachable_on_candidate_paths": sum(1 for s in walks if s in on_paths),
            "reachable_not_on_candidate_paths": sum(1 for s in walks if s not in on_paths),
            "on_candidate_paths_not_reachable": sum(1 for s in on_paths if s not in walks),
            "queued_on_candidate_paths": sum(1 for r in rows if r["candidate_paths"]),
            "queued_not_on_candidate_paths": sum(1 for r in rows if not r["candidate_paths"])},
        "queue": rows,
        "pass1": {"graph": graph_summary(res), "by_start": [start_row(r) for r in res["runs"]],
                  "candidate_paths": len(cands), "candidate_paths_by_class": by_class(cands),
                  "candidate_paths_by_sign_table": by_sign_table(cands), "candidate_paths_by_table": by_table(cands),
                  "candidate_bridge_use": bridge_use(cands),
                  "capped_starts": sum(1 for r in res["runs"] if r["capped"]),
                  "capped": [f"{r['start'].question}|{r['start'].state}|{r['start'].node}|{r['start'].origin.stmt_id if r['start'].origin else ''}"
                             for r in res["runs"] if r["capped"]]},
    }


def starts_doc(starts, drugs, inp, pass_no=1):
    doc = starts_doc3(starts, drugs, inp, pass_no)
    doc.update({"schema": "mechmap/p5v/starts/v1", "registry": "engine-x-v4.json",
                "markers_accepted": sorted(inp.markers),
                "carried_verdicts": {"from": list(CARRY_RUNS),
                                     "by_final_state": dict(sorted(collections.Counter(str(v) for v in inp.carried.values()).items()))}})
    return doc


def pass1_outputs(inp, templates=None, path_cap=PATH_CAP):
    res = run_pass(inp, 1, templates, path_cap)
    cands = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
    tracked = {"starts.json": dumps_doc(starts_doc(res["starts"], res["drugs"], inp, 1)), "queue.json": dumps_doc(queue_doc(res))}
    work = {"pass1-" + TABLE_FILES[k]: jsonl_text(p for p in cands if table_of(p) == k) for k in TABLES}
    return tracked, work, res


# ---------------------------------------------------------------- pass 2: the outputs
def all_tables(paths):
    """24 lane tables, then each class and sign over all lanes (key "<class>|<sign>|ALL_LANES")."""
    tables = {tkey(*k): [p for p in paths if table_of(p) == k] for k in TABLES}
    for c in CLASSES:
        for t in SIGN_TABLES:
            tables[tkey(c, t, "ALL_LANES")] = [p for p in paths if (p["class"], p["sign_table"]) == (c, t)]
    return tables


def convergence_doc(tables):
    doc = run3.convergence_doc(tables)
    doc.update({"schema": "mechmap/p5v/convergence/v1", "registry": "engine-x-v4.json",
                "rule": doc["rule"] + "; v4: per class, sign table and lane, and per class and sign table over all lanes (ALL_LANES)"})
    return doc


def ambiguity_doc(tables):
    doc = run3.ambiguity_doc(tables)
    doc.update({"schema": "mechmap/p5v/ambiguity/v1", "registry": "engine-x-v4.json",
                "rule": doc["rule"] + "; v4: per class, sign table and lane, and per class and sign table over all lanes (ALL_LANES)"})
    return doc


def gap_rows(res, reported, readouts):
    """v3's gap register with v4's LEVEL rows (paths per class, sign table and lane)."""
    rest = [r for r in run2.gap_rows(res, reported, readouts) if r["kind"] not in ("LEVEL", "NO_START")]
    return [{"label": LABEL, "kind": "LEVEL", **start_row(r)} for r in res["runs"]] + run3.no_start_rows(res) + rest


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
    run3.print_summary(res, pass_no)
    g = res["graph"]
    print("bridges", json.dumps(g.bridge_counts, sort_keys=True), "activity measures read", json.dumps(g.measures_counts, sort_keys=True),
          "markers accepted", sorted(g.inp.markers))
    per = collections.Counter()
    for r in res["runs"]:
        for p in r["paths"]:
            per[(r["start"].question, r["start"].state, p["class"], p["sign_table"], p["lane"])] += 1
    print("paths by question|state|class|sign|lane", json.dumps({"|".join(k): v for k, v in sorted(per.items())}, sort_keys=True))
    print("bridge use by question|state|class|sign|bridge", json.dumps(bridge_use([p for r in res["runs"] for p in r["paths"]]), sort_keys=True))
    print("capped", [f"{r['start'].question}|{r['start'].state}|{r['start'].node}" for r in res["runs"] if r["capped"]])


def parse(argv):
    o = run2.parse(argv)
    if o is None:
        return None
    if "--r3" not in argv:
        o["r3"] = "store/r3d"
    if "--run" not in argv:
        o["run"] = "P5V"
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
    if accepted_markers(o["run"]) is None:
        print(f"BLOCKED: {os.path.relpath(proxy_review_path(o['run']), MM)} is missing (the proxy review, T2)")
        return 3
    runs, work, qpath = runs_dir(o["run"]), work_dir(o["run"]), quarantine_path(o["r3"])

    def inputs(with_verdicts):
        return load_inputs4(r3=o["r3"], run=o["run"], with_verdicts=with_verdicts, gtopdb=gt)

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
        c, _ = carried4()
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
