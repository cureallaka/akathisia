"""P5r engine v7: the run (HANDOFF-2026-10-08g P1-P5; registry/engine-x-v7.json). EXPLORATORY: no nulls, no time
slice, no gate queries; never reported as V-B, V-C or V-D; nothing is ranked. Offline: no network or model call.

    py -B discovery/mechmap/engine/v7/run.py pass1 --r3 store/r3e   # starts.json and queue.json in runs/P5R/;
                                                                    #   the candidate strata in MM/work/p5r/
    py -B discovery/mechmap/engine/v7/run.py pass2 --r3 store/r3e   # strata-<q>-<state>.jsonl, paths.jsonl, via.jsonl, summary.json,
                                                                    #   gap-register.jsonl and outputs.json
    py -B discovery/mechmap/engine/v7/run.py --check --r3 store/r3e # exit 1 unless every output, tracked or not,
                                                                    #   regenerates byte for byte
Options: --r3 <store dir under MM> (default store/r3e), --run <run id> (default P5R).

Engine v6's run (engine/v6/run.py, loaded as run6 and imported unchanged) with engine v7's graph (graph7: v6's graph
with the P5S verdicts carried and the transmitter-signed PROJECTS_TO statements) and search (search7: v6's search with
the TRANSMITTER_SIGN step). The transmitter classes are read from runs/<run>/transmitter-classes.json (transmitter.py).
Strata rows add `transmitter_sign_paths` (counted paths with a TRANSMITTER_SIGN step). The queue (P4): the statements
P5S queued and did not judge, in P5S's order, then GATED statements no earlier run judged by engine v4's reachability
order (shortest walk, then stmt_id), at most 300. Outputs, storage and --check as engine v6, under runs/P5R/ and
MM/work/p5r/.
"""
import collections
import json
import os
import sys

import v7path  # first: the import path
from graph import LABEL, MM, dumps_doc, gate_open, jsonl_text, read_jsonl, route_name
from graph3 import quarantine_path, verdicts_path
from graph4 import accepted_markers, proxy_review_path
from graph5 import MARKER_RUN
from graph7 import CARRY_RUNS7, TS, Graph7, carried7, load_inputs7
from levels2 import Levels2
from search import path_sort_key
from search7 import Searcher7
from starts3 import load_gtopdb, starts_of3
from states3 import sign_table
import transmitter

run2, run4, run5, run6 = v7path.run2, v7path.run4, v7path.run5, v7path.run6
QUEUE_CAP = run6.QUEUE_CAP
MAX_TRACKED_BYTES = run6.MAX_TRACKED_BYTES
MANIFEST = run6.MANIFEST
SCHEMA = "mechmap/p5r/{}/v1"
REGISTRY = "engine-x-v7.json"
LEFTOVER_RUN = "P5S"  # P4: the run whose queued, unjudged statements come first
CLASSES_FILE = "transmitter-classes.json"
runs_dir, work_dir, ends_of = run2.runs_dir, run2.work_dir, run2.ends_of
start_key, strata_counts, via_rows, all_records, gap_rows6, place = (run6.start_key, run6.strata_counts, run6.via_rows,
                                                                     run6.all_records, run6.gap_rows6, run6.place)
strata_file, write_all, compare, stale_outputs = run6.strata_file, run6.write_all, run6.compare, run6.stale_outputs


# ---------------------------------------------------------------- one pass
def run_pass(inp, pass_no, classes, templates=None, via=True, searcher_kw=None):
    graph = Graph7(inp, pass_no, classes)
    levels = Levels2(inp.vocab, templates)
    ends = ends_of(inp.bridge)
    searcher = Searcher7(graph, levels, ends, **(searcher_kw or {}))
    starts, drugs, adapt = starts_of3(graph, levels, inp)
    runs = []
    for st in starts:
        pg = None if st.node in ends else searcher.product(st)
        rows, recs = searcher.strata(st, pg)
        v, vinfo = searcher.via(st, pg) if via else ([], {"unverified": [], "searched": 0})
        runs.append({"start": st, "strata": rows, "records": recs, "via": v, "via_info": vinfo, "reach": searcher.reach2(st),
                     "product_states": len(pg.states) if pg else 0, "paths": sorted(recs.values(), key=path_sort_key),
                     "capped": False})
    return {"graph": graph, "levels": levels, "ends": ends, "starts": starts, "drugs": drugs, "adapt": adapt, "runs": runs,
            "searcher": searcher}


def strata_rows(res):
    """engine v6's strata rows, each with `transmitter_sign_paths` (search7 ts_paths) and the listed paths with a
    TRANSMITTER_SIGN step (`listed_transmitter_sign`)."""
    out = run6.strata_rows(res)
    rows = [row for r in res["runs"] for row in r["strata"]]
    assert len(rows) == len(out)
    for o, row in zip(out, rows):
        o["transmitter_sign_paths"] = row.get("ts_paths")
        o["listed_transmitter_sign"] = sum(1 for p in row["listed"] if p.get("transmitter_sign_steps"))
    return out


def ts_counts(srows):
    """"<question>|<state>|<sign table>|<lane>" -> strata, counted paths with a TRANSMITTER_SIGN step (exact strata only),
    strata past the bound that list one."""
    c = collections.defaultdict(collections.Counter)
    for r in srows:
        if not (r["transmitter_sign_paths"] or r["listed_transmitter_sign"]):
            continue
        k = f"{r['question']}|{r['state']}|{r['sign_table']}|{r['lane']}"
        c[k]["strata"] += 1
        if r["transmitter_sign_paths"] is not None:
            c[k]["paths_exact"] += r["transmitter_sign_paths"]
        else:
            c[k]["strata_more_than_bound"] += 1
        c[k]["listed"] += r["listed_transmitter_sign"]
    return {k: dict(sorted(v.items())) for k, v in sorted(c.items())}


def summary_doc7(res, via):
    doc = run6.summary_doc6(res, via)
    doc.update({"schema": SCHEMA.format("summary"), "registry": REGISTRY})
    return doc


# ---------------------------------------------------------------- the transmitter classes
def classes_path(run):
    return os.path.join(runs_dir(run), CLASSES_FILE)


def load_classes(run):
    p = classes_path(run)
    return transmitter.load(p) if os.path.exists(p) else None


def projects_to_subjects(inp):
    """CL id -> number of PROJECTS_TO statements in the store (v3 plus r3e) with that subject."""
    c = collections.Counter()
    for rec in inp.records:
        if rec.get("relation") == "PROJECTS_TO" and str((rec.get("subject") or {}).get("id", "")).startswith("CL:"):
            c[rec["subject"]["id"]] += 1
    return dict(sorted(c.items()))


# ---------------------------------------------------------------- pass 1: the starts and the queue
def starts_doc(res, inp):
    doc = run5.starts_doc(res["starts"], res["drugs"], inp, 1)
    doc.update({"schema": SCHEMA.format("starts"), "registry": REGISTRY,
                "carried_verdicts": {"from": list(CARRY_RUNS7),
                                     "by_final_state": dict(sorted(collections.Counter(str(v) for v in inp.carried.values()).items()))}})
    return doc


def leftovers(run=LEFTOVER_RUN, mm=MM):
    """The statements `run` queued and did not judge, in its queue order."""
    q = json.load(open(os.path.join(mm, "runs", run, "queue.json"), encoding="utf-8"))["queue"]
    vp = verdicts_path(run, mm)
    judged = {v.get("stmt_id") for v in read_jsonl(vp)} if os.path.exists(vp) else set()
    return [r["stmt_id"] for r in q if r["stmt_id"] not in judged]


def queue_order(first, walks, cap=QUEUE_CAP):
    """P4: `first` in its order, then the reachable statements (walks: stmt_id -> shortest walk) not in it, by walk
    length then stmt_id; at most `cap`."""
    seen = set(first)
    rest = sorted((s for s in walks if s not in seen), key=lambda s: (walks[s], s))
    return (list(first) + rest)[:cap]


def queue_doc(res, srows, first):
    g = res["graph"]
    walks = run4.walk_lengths(res)
    on_paths = collections.Counter()
    for r in res["runs"]:
        for p in r["paths"]:
            for sid in p["stmt_ids"]:
                if g.admission.get(sid) == "GATED":
                    on_paths[sid] += 1
    order = queue_order(first, walks)
    lead = set(first)
    rows = []
    for sid in order:
        rec = g.usable.get(sid) or {}
        ev = rec.get("evidence") or {}
        rows.append({"stmt_id": sid, "part": "LEFTOVER_" + LEFTOVER_RUN if sid in lead else "REACHABILITY",
                     "admission": g.admission.get(sid), "route": route_name(rec) if rec else None,
                     "relation": rec.get("relation"), "pmid": ev.get("pmid"), "verification": ev.get("verification"),
                     "walk_hops": walks.get(sid), "candidate_paths": on_paths.get(sid, 0)})
    gated = [s for s, a in g.admission.items() if a == "GATED"]
    return {
        "label": LABEL, "schema": SCHEMA.format("queue"), "registry": REGISTRY, "pass": 1, "cap": QUEUE_CAP,
        "rule": "first the statements P5S queued and did not judge, in P5S's queue order; then GATED statements (no earlier "
                "run judged them: the P5Y, P5Z, P5V, P5U and P5S verdicts are carried) through which some start has a "
                "start-to-end walk within the hop cap, over node states, without enumerating paths (engine-x-v4 queue); "
                "at most 300 in all (engine-x-v7 queue)",
        "order": "P5S's leftovers in P5S's order, then the shortest start-to-end walk through the statement (hops), then stmt_id",
        "leftovers": len(first), "leftovers_gated": sum(1 for s in first if g.admission.get(s) == "GATED"),
        "leftovers_reachable": sum(1 for s in first if s in walks),
        "gated_usable": len(gated), "gated_reachable": len(walks), "queued": len(rows),
        "queued_by_part": dict(sorted(collections.Counter(r["part"] for r in rows).items())),
        "gated_reachable_by_route": dict(sorted(collections.Counter(route_name(g.usable[s]) for s in walks).items())),
        "gated_reachable_by_walk_hops": dict(sorted(collections.Counter(str(n) for n in walks.values()).items())),
        "queued_by_route_relation": dict(sorted(collections.Counter(f"{r['route']}|{r['relation']}" for r in rows).items())),
        "queued_by_walk_hops": dict(sorted(collections.Counter(str(r["walk_hops"]) for r in rows).items())),
        "relation_to_candidate_paths": {
            "candidate_paths": "the paths listed in pass 1's strata (at most 25 per stratum)",
            "gated_on_candidate_paths": len(on_paths),
            "reachable_on_candidate_paths": sum(1 for s in walks if s in on_paths),
            "reachable_not_on_candidate_paths": sum(1 for s in walks if s not in on_paths),
            "on_candidate_paths_not_reachable": sum(1 for s in on_paths if s not in walks),
            "queued_on_candidate_paths": sum(1 for r in rows if r["candidate_paths"]),
            "queued_not_on_candidate_paths": sum(1 for r in rows if not r["candidate_paths"])},
        "queue": rows,
        "pass1": {"graph": run5.graph_summary(res), "strata": len(srows), "strata_counts": strata_counts(srows),
                  "transmitter_sign": ts_counts(srows), "transmitter_signed_statements": len(g.ts_sign),
                  "product_states": {start_key(r["start"]): r["product_states"] for r in res["runs"]},
                  "listed_candidate_paths": sum(len(r["paths"]) for r in res["runs"])},
    }


def pass1_outputs(inp, classes, first, templates=None, searcher_kw=None):
    res = run_pass(inp, 1, classes, templates, via=False, searcher_kw=searcher_kw)
    srows = strata_rows(res)
    tracked = {"starts.json": dumps_doc(starts_doc(res, inp)), "queue.json": dumps_doc(queue_doc(res, srows, first))}
    work = {"pass1-strata.jsonl": jsonl_text(srows), "pass1-paths.jsonl": jsonl_text(all_records(res))}
    return tracked, work, res


# ---------------------------------------------------------------- pass 2: the outputs
def outputs_pass2(res, quarantine):
    srows = strata_rows(res)
    via = via_rows(res)
    recs = all_records(res)
    out = {"paths.jsonl": jsonl_text(recs), "via.jsonl": jsonl_text(via), "summary.json": dumps_doc(summary_doc7(res, via)),
           "gap-register.jsonl": jsonl_text(gap_rows6(res, recs, run2.unmapped_readouts(quarantine)))}
    shards = {strata_file(st.question, st.state): [] for st in res["starts"]}
    for r in srows:
        shards[strata_file(r["question"], r["state"])].append(r)
    out.update({name: jsonl_text(rows) for name, rows in shards.items()})
    return out


def manifest_doc(rows, extra):
    return {"label": LABEL, "schema": SCHEMA.format("outputs"), "registry": REGISTRY,
            "rule": "engine-x-v6 outputs.storage, kept by engine-x-v7: no tracked output file over 20 MB (MAX_TRACKED_BYTES = "
                    "20,000,000 bytes); a larger output is in MM/work/p5r/ with its sha256 and row count here; engine/v7/run.py "
                    "--check regenerates every output, tracked or not, byte for byte",
            "max_tracked_bytes": MAX_TRACKED_BYTES, "outputs": rows, **extra}


def pass2_outputs(inp, run, classes, templates=None, quarantine=None, searcher_kw=None):
    res = run_pass(inp, 2, classes, templates, via=True, searcher_kw=searcher_kw)
    files = outputs_pass2(res, quarantine)
    tracked, work, rows = place(files, run)
    unver = {start_key(r["start"]): len(r["via_info"]["unverified"]) for r in res["runs"] if r["via_info"]["unverified"]}
    searched = sum(r["via_info"]["searched"] for r in res["runs"])
    tracked[MANIFEST] = dumps_doc(manifest_doc(rows, {"via_unverified_by_start": unver, "via_exemplar_searches": searched}))
    return tracked, work, res


# ---------------------------------------------------------------- the command line
def print_summary(res, pass_no):
    run6.print_summary(res, pass_no)
    srows = strata_rows(res)
    print("transmitter-signed statements", len(res["graph"].ts_sign), "by class",
          json.dumps(dict(sorted(collections.Counter(res["graph"].ts_class.values()).items())), sort_keys=True))
    print("strata with a TRANSMITTER_SIGN path by question|state|sign|lane", json.dumps(ts_counts(srows), sort_keys=True))


def parse(argv):
    o = run2.parse(argv)
    if o is None:
        return None
    if "--r3" not in argv:
        o["r3"] = "store/r3e"
    if "--run" not in argv:
        o["run"] = "P5R"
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
    classes = load_classes(o["run"])
    if classes is None:
        print(f"BLOCKED: {os.path.relpath(classes_path(o['run']), MM)} is missing (the transmitter classes, P3)")
        return 3
    runs, work, qpath = runs_dir(o["run"]), work_dir(o["run"]), quarantine_path(o["r3"])
    first = leftovers()

    def inputs(with_verdicts):
        return load_inputs7(r3=o["r3"], run=o["run"], with_verdicts=with_verdicts, gtopdb=gt)

    if o["cmd"] == "pass1":
        tracked, wk, res = pass1_outputs(inputs(False), classes, first)
        write_all(wk, work)
        write_all(tracked, runs)
        print_summary(res, 1)
        q = json.loads(tracked["queue.json"])
        print("queue: leftovers", q["leftovers"], "gated", q["leftovers_gated"], "reachable", q["leftovers_reachable"],
              "| gated usable", q["gated_usable"], "reachable", q["gated_reachable"], "queued", q["queued"], "by part",
              q["queued_by_part"], "queued by route|relation", q["queued_by_route_relation"], "by walk hops", q["queued_by_walk_hops"])
        print("relation to candidate paths", json.dumps(q["relation_to_candidate_paths"], sort_keys=True))
        c, _ = carried7()
        print("carried verdicts", json.dumps(dict(sorted(collections.Counter(map(str, c.values())).items())), sort_keys=True))
        print("gtopdb sha256", json.dumps(gt["sha256"], sort_keys=True))
        return 0
    if o["cmd"] == "pass2":
        tracked, wk, res = pass2_outputs(inputs(True), o["run"], classes, quarantine=qpath)
        write_all(wk, work)
        write_all(tracked, runs)
        print_summary(res, 2)
        m = json.loads(tracked[MANIFEST])
        print("outputs", json.dumps({k: [v["where"], v["bytes"], v["rows"]] for k, v in m["outputs"].items()}, sort_keys=True))
        print("quarantine sha256", run2.sha256_file(qpath))
        return 0
    t1, w1, _ = pass1_outputs(inputs(False), classes, first)
    pairs = [(t1, w1)]
    if os.path.exists(os.path.join(runs, MANIFEST)):
        t2, w2, _ = pass2_outputs(inputs(True), o["run"], classes, quarantine=qpath)
        pairs.append((t2, w2))
    stale = stale_outputs(pairs, runs, work)
    if len(pairs) == 1:
        stale.append(MANIFEST)
    print("run --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
    return 0 if not stale else 1


__all__ = ["TS", "leftovers", "queue_order", "run_pass", "strata_rows"]

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
