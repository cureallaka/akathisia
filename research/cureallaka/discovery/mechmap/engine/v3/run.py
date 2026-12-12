"""P5z engine v3: the run (HANDOFF-2026-10-08b P1-P5; registry/engine-x-v3.json). EXPLORATORY: no nulls, no time
slice, no gate queries; never reported as V-B, V-C or V-D; nothing is ranked. Offline: no network or model call.

    py -B discovery/mechmap/engine/v3/run.py pass1 --r3 store/r3d   # starts.json and queue.json in runs/P5Z/;
                                                                    #   candidate paths in MM/work/p5z/
    py -B discovery/mechmap/engine/v3/run.py pass2 --r3 store/r3d   # runs/P5Z/paths-<class>-<signed|unsigned>.jsonl,
                                                                    #   convergence.json, ambiguity.json, gap-register.jsonl
    py -B discovery/mechmap/engine/v3/run.py --check --r3 store/r3d # exit 1 unless every tracked output regenerates
                                                                    #   byte for byte
Options: --r3 <store dir under MM> (default store/r3d), --run <run id> (default P5Z).

As engine v2's run (engine/v2/run.py, imported unchanged; its functions are reused where v3 changes nothing), with the
v3 graph (graph3.py), starts (starts3.py) and search (search3.py). Inputs: store v3, the R3 store, its gate and S
answers, P5Y's on-demand verdicts carried over (R2 under the abstract fallback excepted) and, in pass 2, this run's.
The queue: every GATED statement on a pass-1 candidate path (carried verdicts are not GATED), by the number of
candidate paths it lies on, then stmt_id, at most QUEUE_CAP. Pass 2 over admitted and CLEARED statements only; only
pass-2 paths are reported: six tables, FULL, PARTIAL and SHORTCUT each split into SIGNED and UNSIGNED, never mixed and
never ranked. Convergence counts paths, and paths with each MULTI_READOUT parent statement counted once; ambiguity per
table. The gap register is v2's, its LEVEL rows carrying the start kind, with a NO_START row for each late-withdrawal
start kind that has no start.
"""
import collections
import json
import os
import sys

import v3path  # first: the import path, and engine v2's run under its own name
from graph import LABEL, MM, dumps_doc, gate_open, jsonl_text, route_name
from graph3 import Graph3, carried_verdicts, load_inputs3, parent_id, quarantine_path
from levels import LEVEL_NAMES
from levels2 import CLASSES, Levels2
from search import PATH_CAP, path_sort_key
from search3 import Searcher3
from starts3 import START_KINDS, load_gtopdb, start_counts3, starts_doc, starts_of3
from states3 import SIGN_TABLES

run2 = v3path.run2
QUEUE_CAP = 300  # engine-x-v1 inputs.on_demand_gating, kept by v2 and v3; P4
TABLES = tuple((c, t) for c in CLASSES for t in SIGN_TABLES)
TABLE_FILES = {(c, t): f"paths-{c.lower()}-{t.lower()}.jsonl" for c, t in TABLES}
TRACKED_PASS1 = ("starts.json", "queue.json")
TRACKED_PASS2 = tuple(TABLE_FILES[k] for k in TABLES) + ("convergence.json", "ambiguity.json", "gap-register.jsonl")
runs_dir, work_dir, ends_of, write_all, compare, sha256_file = (run2.runs_dir, run2.work_dir, run2.ends_of, run2.write_all,
                                                                run2.compare, run2.sha256_file)


def tkey(c, t):
    return f"{c}|{t}"


# ---------------------------------------------------------------- one pass
def run_pass(inp, pass_no, templates=None, path_cap=PATH_CAP):
    graph = Graph3(inp, pass_no)
    levels = Levels2(inp.vocab, templates)
    ends = ends_of(inp.bridge)
    searcher = Searcher3(graph, levels, ends, path_cap=path_cap)
    starts, drugs, adapt = starts_of3(graph, levels, inp)
    runs = []
    for st in starts:
        paths, capped = searcher.paths(st)
        runs.append({"start": st, "paths": paths, "capped": capped, "reach": searcher.reach2(st)})
    return {"graph": graph, "levels": levels, "ends": ends, "starts": starts, "drugs": drugs, "adapt": adapt, "runs": runs}


def by_class(paths):
    return run2.by_class(paths)


def by_table(paths):
    c = collections.Counter((p["class"], p["sign_table"]) for p in paths)
    return {tkey(*k): c.get(k, 0) for k in TABLES}


def start_row(r):
    st = r["start"]
    row = run2.start_row(r)
    row.update({"start_kind": st.start_kind, "binds": dict(sorted(st.binds.items())), "paths_by_table": by_table(r["paths"])})
    return row


def graph_summary(res):
    g = res["graph"]
    out = run2.graph_summary(res)
    out.update({"starts": start_counts3(res["starts"]),
                "association_statements": dict(sorted(g.context_counts.items())),
                "context_statements_by_relation": dict(sorted(collections.Counter(r["relation"] for r in g.context.values()).items())),
                "multi_readout_usable": len(g.multi),
                "multi_readout_parents": len({parent_id(s) for s in g.multi}),
                "carried_verdicts": dict(sorted(collections.Counter(str(v) for v in g.inp.carried.values()).items()))})
    return out


# ---------------------------------------------------------------- pass 1: the starts and the queue
def queue_doc(res):
    g = res["graph"]
    counts = collections.Counter()
    for r in res["runs"]:
        for p in r["paths"]:
            for sid in p["stmt_ids"]:
                if g.admission.get(sid) == "GATED":
                    counts[sid] += 1
    order = sorted(counts, key=lambda s: (-counts[s], s))
    rows = []
    for sid in order[:QUEUE_CAP]:
        rec = g.usable[sid]
        ev = rec.get("evidence") or {}
        rows.append({"stmt_id": sid, "route": route_name(rec), "relation": rec["relation"], "pmid": ev.get("pmid"),
                     "verification": ev.get("verification"), "candidate_paths": counts[sid]})
    cands = [p for r in res["runs"] for p in r["paths"]]
    return {
        "label": LABEL, "schema": "mechmap/p5z/queue/v1", "registry": "engine-x-v3.json", "pass": 1, "cap": QUEUE_CAP,
        "order": "candidate paths the statement lies on (more first), then stmt_id",
        "gated_on_candidate_paths": len(counts), "queued": len(rows),
        "gated_on_candidate_paths_by_route": dict(sorted(collections.Counter(route_name(g.usable[s]) for s in counts).items())),
        "queued_by_route_relation": dict(sorted(collections.Counter(f"{r['route']}|{r['relation']}" for r in rows).items())),
        "queue": rows,
        "pass1": {"graph": graph_summary(res), "by_start": [start_row(r) for r in res["runs"]],
                  "candidate_paths": len(cands), "candidate_paths_by_class": by_class(cands),
                  "candidate_paths_by_table": by_table(cands),
                  "capped_starts": sum(1 for r in res["runs"] if r["capped"])},
    }


def pass1_outputs(inp, templates=None, path_cap=PATH_CAP):
    res = run_pass(inp, 1, templates, path_cap)
    cands = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
    tracked = {"starts.json": dumps_doc(starts_doc(res["starts"], res["drugs"], inp, 1)), "queue.json": dumps_doc(queue_doc(res))}
    work = {"pass1-" + TABLE_FILES[k]: jsonl_text(p for p in cands if (p["class"], p["sign_table"]) == k) for k in TABLES}
    return tracked, work, res


# ---------------------------------------------------------------- pass 2: the outputs
def collapse_key(p, multi):
    """A path with each MULTI_READOUT statement read as its parent; a path whose last step rests only on MULTI_READOUT
    copies is keyed without its construct, so the copies of one finding count once (inputs.multi_readout)."""
    last = p["steps"][-1]["stmt_ids"] if p["steps"] else []
    if last and all(s in multi for s in last):
        return (p["question"], p["state"], p["start"], p["origin_stmt_id"], tuple(p["nodes"][:-1]),
                tuple(s["sign"] for s in p["steps"][:-1]), tuple(sorted({parent_id(s) for s in last})))
    return p["path_id"]


def convergence_doc(tables):
    """v2's convergence per table, each row adding the paths counted with every MULTI_READOUT parent once."""
    doc = run2.convergence_doc(tables)
    doc.update({"schema": "mechmap/p5z/convergence/v1",
                "rule": doc["rule"] + "; per table (class and sign table); paths_parent_once counts the paths that differ only "
                                      "in which MULTI_READOUT copy of one finding they end on once"})
    for table, paths in tables.items():
        multi = {s for p in paths for s in p.get("multi_readout_stmt_ids", ())}
        keys = collections.defaultdict(lambda: {"Q1": set(), "Q3": set()})
        for p in paths:
            if p["question"] not in ("Q1", "Q3"):
                continue
            k = collapse_key(p, multi)
            for node, _sign, _lvl in run2.node_signs(p):
                keys[node][p["question"]].add(k)
        for row in doc[table]:
            for q in ("Q1", "Q3"):
                row[q]["paths_parent_once"] = len(keys[row["node"]][q])
    return doc


def ambiguity_doc(tables):
    doc = run2.ambiguity_doc(tables)
    doc.update({"schema": "mechmap/p5z/ambiguity/v1", "rule": doc["rule"] + "; per table (class and sign table)"})
    return doc


def no_start_rows(res):
    a = res["adapt"]
    have = {r["start"].start_kind for r in res["runs"] if r["start"].state == "LATE_WITHDRAWAL"}
    rows = []
    for kind in START_KINDS:
        if kind not in have:
            rows.append({"label": LABEL, "kind": "NO_START", "question": "Q2", "state": "LATE_WITHDRAWAL", "start_kind": kind,
                         "missing": kind, "adaptations_lasting": a["lasting"], "adaptations_unknown_reversal": a["unknown_reversal"],
                         "adaptations_other_reversal": a["other_reversal"], "q1_drugs": len(res["drugs"]["Q1"])})
    return rows


def gap_rows(res, reported, readouts):
    """v2's gap register with v3's LEVEL rows (start kind, binds, paths per table) and NO_START rows per start kind."""
    rest = [r for r in run2.gap_rows(res, reported, readouts) if r["kind"] not in ("LEVEL", "NO_START")]
    return [{"label": LABEL, "kind": "LEVEL", **start_row(r)} for r in res["runs"]] + no_start_rows(res) + rest


def pass2_outputs(inp, templates=None, path_cap=PATH_CAP, quarantine=None):
    res = run_pass(inp, 2, templates, path_cap)
    paths = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
    tables = {tkey(*k): [p for p in paths if (p["class"], p["sign_table"]) == k] for k in TABLES}
    tracked = {TABLE_FILES[k]: jsonl_text(tables[tkey(*k)]) for k in TABLES}
    tracked["convergence.json"] = dumps_doc(convergence_doc(tables))
    tracked["ambiguity.json"] = dumps_doc(ambiguity_doc(tables))
    tracked["gap-register.jsonl"] = jsonl_text(gap_rows(res, paths, run2.unmapped_readouts(quarantine)))
    return tracked, res


# ---------------------------------------------------------------- files and the command line
def print_summary(res, pass_no):
    g = res["graph"]
    print(f"pass {pass_no}: usable {len(g.usable)} by admission {dict(sorted(g.admission_counts.items()))}")
    print("excluded", json.dumps(g.excluded, sort_keys=True))
    print("association statements", json.dumps(dict(g.context_counts), sort_keys=True), "context by relation",
          json.dumps(dict(collections.Counter(r["relation"] for r in g.context.values())), sort_keys=True))
    print("bare-node reading", json.dumps(dict(g.bare_read), sort_keys=True), "flags",
          json.dumps(dict(collections.Counter(g.flag[s] for s in g.usable)), sort_keys=True),
          "multi_readout usable", len(g.multi), "carried", json.dumps(dict(collections.Counter(map(str, g.inp.carried.values()))), sort_keys=True))
    print("starts", json.dumps(start_counts3(res["starts"]), sort_keys=True))
    print("adaptations of Q1 drugs", {k: v for k, v in res["adapt"].items() if k != "unknown_edges"})
    per = collections.Counter()
    for r in res["runs"]:
        for p in r["paths"]:
            per[(r["start"].question, r["start"].state, p["class"], p["sign_table"])] += 1
    print("paths by question|state|class|sign", json.dumps({"|".join(k): v for k, v in sorted(per.items())}, sort_keys=True))
    print("late withdrawal paths by start kind", json.dumps(dict(sorted(collections.Counter(
        f"{r['start'].start_kind}|{p['class']}|{p['sign_table']}" for r in res["runs"] if r["start"].state == "LATE_WITHDRAWAL"
        for p in r["paths"]).items())), sort_keys=True))
    print("capped starts", sum(1 for r in res["runs"] if r["capped"]))
    print("furthest (stepwise / with skips) by question|state",
          json.dumps(dict(sorted(collections.Counter(f"{r['start'].question}|{r['start'].state}|{r['reach']['furthest_level_stepwise']}"
                                                     f"/{r['reach']['furthest_level_with_skips']}" for r in res["runs"]).items())), sort_keys=True))


def parse(argv):
    o = run2.parse(argv)
    if o is None:
        return None
    if "--r3" not in argv:
        o["r3"] = "store/r3d"
    if "--run" not in argv:
        o["run"] = "P5Z"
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
    runs, work, qpath = runs_dir(o["run"]), work_dir(o["run"]), quarantine_path(o["r3"])

    def inputs(with_verdicts):
        return load_inputs3(r3=o["r3"], run=o["run"], with_verdicts=with_verdicts, gtopdb=gt)

    if o["cmd"] == "pass1":
        tracked, wk, res = pass1_outputs(inputs(False))
        write_all(wk, work)
        write_all(tracked, runs)
        print_summary(res, 1)
        q = json.loads(tracked["queue.json"])
        print("queue: gated on candidate paths", q["gated_on_candidate_paths"], "queued", q["queued"], "by route",
              q["gated_on_candidate_paths_by_route"], "queued by route|relation", q["queued_by_route_relation"])
        print("candidate paths", q["pass1"]["candidate_paths"], q["pass1"]["candidate_paths_by_table"])
        _c, _s, dropped = carried_verdicts()
        print("P5Y verdicts not carried (R2 under the abstract fallback)", len(dropped), "requeued",
              sum(1 for r in q["queue"] if r["stmt_id"] in dropped))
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
