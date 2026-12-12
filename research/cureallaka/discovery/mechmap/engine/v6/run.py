"""P5s engine v6: the run (HANDOFF-2026-10-08f P1-P5; registry/engine-x-v6.json). EXPLORATORY: no nulls, no time
slice, no gate queries; never reported as V-B, V-C or V-D; nothing is ranked. Offline: no network or model call.

    py -B discovery/mechmap/engine/v6/run.py pass1 --r3 store/r3e   # starts.json and queue.json in runs/P5S/;
                                                                    #   the candidate strata in MM/work/p5s/
    py -B discovery/mechmap/engine/v6/run.py pass2 --r3 store/r3e   # strata-<q>-<state>.jsonl, paths.jsonl, via.jsonl, summary.json,
                                                                    #   gap-register.jsonl and outputs.json
    py -B discovery/mechmap/engine/v6/run.py --check --r3 store/r3e # exit 1 unless every output, tracked or not,
                                                                    #   regenerates byte for byte
Options: --r3 <store dir under MM> (default store/r3e), --run <run id> (default P5S).

Engine v5's graph, starts, path rules and records (graph6.py: v5's graph with the P5Y+P5Z+P5V+P5U carry; search6.py:
v5's search, its outputs filed by stratum and the VIA table). The queue is engine v4's (reachability over node states,
GATED statements only, at most 300, shortest walk then stmt_id). Storage (engine-x-v6 outputs.storage): an output over
MAX_TRACKED_BYTES (20 MB) is written to MM/work/p5s/ instead of runs/P5S/; outputs.json lists every output, where it
is, its bytes, rows and sha256, and --check regenerates and compares all of them.
"""
import collections
import hashlib
import json
import os
import sys

import v6path  # first: the import path
from graph import LABEL, MM, dumps_doc, gate_open, jsonl_text, node_kind, node_place, route_name, var_parts
from graph3 import quarantine_path
from graph4 import accepted_markers, proxy_review_path
from graph6 import CARRY_RUNS6, MARKER_RUN, Graph6, carried6, load_inputs6
from levels import LEVEL_NAMES
from levels2 import Levels2
from search import path_sort_key
from search6 import LIST_CAP, STEP_BOUND, Searcher6, key_order, lane_flags_of
from starts3 import load_gtopdb, starts_of3
from states3 import sign_table

run2, run4, run5 = v6path.run2, v6path.run4, v6path.run5
QUEUE_CAP = run4.QUEUE_CAP
MAX_TRACKED_BYTES = 20 * 1000 * 1000  # engine-x-v6 outputs.storage: no tracked output file over 20 MB
TRACKED_PASS1 = ("starts.json", "queue.json")
OUTPUTS_PASS2 = ("paths.jsonl", "via.jsonl", "summary.json", "gap-register.jsonl")  # plus one strata-<question>-<state>.jsonl each
MANIFEST = "outputs.json"
SCHEMA = "mechmap/p5s/{}/v1"
REGISTRY = "engine-x-v6.json"
runs_dir, work_dir, ends_of = run2.runs_dir, run2.work_dir, run2.ends_of


# ---------------------------------------------------------------- one pass
def run_pass(inp, pass_no, templates=None, via=True, searcher_kw=None):
    graph = Graph6(inp, pass_no)
    levels = Levels2(inp.vocab, templates)
    ends = ends_of(inp.bridge)
    searcher = Searcher6(graph, levels, ends, **(searcher_kw or {}))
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


def start_key(st):
    return f"{st.question}|{st.state}|{st.node}|{st.origin.stmt_id if st.origin else ''}"


def node_type(n):
    vp = var_parts(n)
    if vp and vp[0] == vp[1] and vp[2] == "activity":
        if vp[0].startswith("CL:"):
            return "POPULATION_ACTIVITY"
        if vp[0].startswith("UBERON:"):
            return "REGION_ACTIVITY"
    return node_kind(n)


# ---------------------------------------------------------------- rows
def compact(rec):
    return {"path_id": rec["path_id"], "hops": rec["hops"], "nodes": rec["nodes"], "levels": rec["levels"],
            "step_stmt_ids": [s["stmt_ids"] for s in rec["steps"]], "step_signs": [s["sign"] for s in rec["steps"]],
            "bridge_names": rec["bridge_names"], "sn_flags": rec["sn_flags"], "populations": rec["populations"],
            "region_activity": rec["region_activity"]}


def strata_rows(res):
    out = []
    for r in res["runs"]:
        st = r["start"]
        for row in r["strata"]:
            end, cls, net, lane = row["key"]
            listed = row["listed"]
            out.append({
                "label": LABEL, "question": st.question, "state": st.state, "start": st.node,
                "origin_stmt_id": st.origin.stmt_id if st.origin else None, "end": end, "class": cls, "net_sign": net,
                "sign_table": sign_table(net), "lane": lane, "lane_flags": lane_flags_of(lane),
                "count": row["count"], "count_status": "EXACT" if row["finished"] else "MORE_THAN_BOUND",
                "step_bound": STEP_BOUND, "steps": row["steps"], "listing_steps": row["listing_steps"],
                "certified": row["certified"], "listed_n": len(listed),
                "listing_complete": bool(row["finished"] or row["certified"] >= LIST_CAP) and row["moved_in"] == 0,
                "moved_in": row["moved_in"], "moved_out": row["moved_out"],
                "through_population": sum(1 for p in listed if p["through_population"]),
                "through_region_activity": sum(1 for p in listed if p["through_region_activity"]),
                "listed": [compact(p) for p in listed]})
    return out


def via_rows(res):
    out = []
    for r in res["runs"]:
        st = r["start"]
        for v in r["via"]:
            ex = v["exemplar"]
            out.append({"label": LABEL, "question": st.question, "state": st.state, "start": st.node,
                        "origin_stmt_id": st.origin.stmt_id if st.origin else None, "end": v["end"], "node": v["node"],
                        "node_type": node_type(v["node"]), "level": v["level"], "place": v["place"], "lane": v["lane"],
                        "lane_flags": v["lane_flags"], "sign_at_node": v["sign_at_node"], "net_sign": v["net_sign"],
                        "exemplar_path_id": ex["path_id"], "exemplar_hops": ex["hops"], "exemplar_class": ex["class"]})
    return out


def all_records(res):
    recs = {}
    for r in res["runs"]:
        recs.update(r["records"])
        for v in r["via"]:
            recs[v["exemplar"]["path_id"]] = v["exemplar"]
    return sorted(recs.values(), key=path_sort_key)


def summary_doc6(res, via):
    """summary_doc over via rows (levels from the rows)."""
    by = collections.defaultdict(lambda: collections.defaultdict(dict))
    for v in via:
        cell = by[v["end"]][v["lane"]].setdefault(v["node"], {"level": v["level"], "sign_at_node": set(), "net_sign": set(),
                                                              "sign_pairs": set(), "starts": set(), "drugs": set()})
        cell["sign_at_node"].add(v["sign_at_node"])
        cell["net_sign"].add(v["net_sign"])
        cell["sign_pairs"].add(f"{v['sign_at_node']}/{v['net_sign']}")
        cell["starts"].add(f"{v['question']}|{v['state']}|{v['start']}|{v['origin_stmt_id'] or ''}")
        cell["drugs"].add(v["start"])
    constructs = {}
    for end in sorted(by):
        lanes = {}
        for ln in sorted(by[end], key=lambda x: (x != "HEADLINE", x)):
            nodes = by[end][ln]
            lanes[ln] = {
                "lane_flags": lane_flags_of(ln),
                "populations": sorted({node_place(n) for n, c in nodes.items() if c["level"] == "L3"}),
                "regions": sorted({node_place(n) for n, c in nodes.items() if c["level"] == "L4"}),
                "nodes": {n: {"level": c["level"], "node_type": node_type(n), "place": node_place(n),
                              "sign_at_node": sorted(c["sign_at_node"]), "net_sign": sorted(c["net_sign"]),
                              "sign_pairs": sorted(c["sign_pairs"]), "starts": len(c["starts"]), "drugs": sorted(c["drugs"])}
                          for n, c in sorted(nodes.items())}}
        constructs[end] = {"lanes": lanes, "lane_order": list(lanes)}
    return {"label": LABEL, "schema": SCHEMA.format("summary"), "registry": REGISTRY,
            "rule": "per construct: every L3 (cell population) and L4 (circuit) node on a SIGNED path (the VIA table), the "
                    "HEADLINE lane first, then each other lane; signs are the sign at the node (start to node) and the net "
                    "sign (start to construct); nothing is ranked",
            "constructs": constructs}


def strata_counts(rows):
    """"<question>|<state>|<class>|<sign table>|<lane>" -> strata, strata counted exactly, paths in those, strata past
    the bound, paths listed."""
    c = collections.defaultdict(collections.Counter)
    for r in rows:
        k = f"{r['question']}|{r['state']}|{r['class']}|{r['sign_table']}|{r['lane']}"
        c[k]["strata"] += 1
        if r["count_status"] == "EXACT":
            c[k]["strata_exact"] += 1
            c[k]["paths_exact"] += r["count"]
        else:
            c[k]["strata_more_than_bound"] += 1
        c[k]["listed"] += r["listed_n"]
    return {k: dict(sorted(v.items())) for k, v in sorted(c.items())}


# ---------------------------------------------------------------- pass 1: the starts and the queue
def starts_doc(res, inp):
    doc = run5.starts_doc(res["starts"], res["drugs"], inp, 1)
    doc.update({"schema": SCHEMA.format("starts"), "registry": REGISTRY,
                "carried_verdicts": {"from": list(CARRY_RUNS6),
                                     "by_final_state": dict(sorted(collections.Counter(str(v) for v in inp.carried.values()).items()))}})
    return doc


def queue_doc(res, srows):
    g = res["graph"]
    walks = run4.walk_lengths(res)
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
    gated = [s for s, a in g.admission.items() if a == "GATED"]
    return {
        "label": LABEL, "schema": SCHEMA.format("queue"), "registry": REGISTRY, "pass": 1, "cap": QUEUE_CAP,
        "rule": "GATED statements (no earlier run judged them: the P5Y, P5Z, P5V and P5U verdicts are carried) through which "
                "some start has a start-to-end walk within the hop cap, over node states, without enumerating paths "
                "(engine-x-v4 queue, kept by engine-x-v6)",
        "order": "the shortest start-to-end walk through the statement (hops), then stmt_id",
        "gated_usable": len(gated), "gated_reachable": len(walks), "queued": len(rows),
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
                  "product_states": {start_key(r["start"]): r["product_states"] for r in res["runs"]},
                  "listed_candidate_paths": sum(len(r["paths"]) for r in res["runs"])},
    }


def pass1_outputs(inp, templates=None, searcher_kw=None):
    res = run_pass(inp, 1, templates, via=False, searcher_kw=searcher_kw)
    srows = strata_rows(res)
    tracked = {"starts.json": dumps_doc(starts_doc(res, inp)), "queue.json": dumps_doc(queue_doc(res, srows))}
    work = {"pass1-strata.jsonl": jsonl_text(srows), "pass1-paths.jsonl": jsonl_text(all_records(res))}
    return tracked, work, res


# ---------------------------------------------------------------- pass 2: the outputs
def gap_rows6(res, reported, readouts):
    """engine v4's gap register over the listed paths; LEVEL rows carry the strata of the start instead of v4's
    per-class path counts (there is no per-start path cap in engine v6)."""
    rows = []
    for row in run4.gap_rows(res, reported, readouts):
        if row["kind"] == "LEVEL":
            row = {k: v for k, v in row.items() if k not in ("paths", "paths_by_table", "capped")}
            r = next(x for x in res["runs"] if start_key(x["start"]) == "|".join([row["question"], row["state"], row["start"], row["origin_stmt_id"] or ""]))
            c = collections.Counter(f"{k[1]}|{sign_table(k[2])}|{k[3]}" for k in (s["key"] for s in r["strata"]))
            row["strata_by_class_sign_lane"] = dict(sorted(c.items()))
        rows.append(row)
    return rows


def outputs_pass2(res, quarantine):
    srows = strata_rows(res)
    via = via_rows(res)
    recs = all_records(res)
    out = {"paths.jsonl": jsonl_text(recs), "via.jsonl": jsonl_text(via), "summary.json": dumps_doc(summary_doc6(res, via)),
           "gap-register.jsonl": jsonl_text(gap_rows6(res, recs, run2.unmapped_readouts(quarantine)))}
    shards = {strata_file(st.question, st.state): [] for st in res["starts"]}  # every question and state with a start
    for r in srows:
        shards[strata_file(r["question"], r["state"])].append(r)
    out.update({name: jsonl_text(rows) for name, rows in shards.items()})
    return out


def strata_file(question, state):
    """The strata of one question and state (one file each keeps every file under the storage limit)."""
    return f"strata-{question.lower()}-{state.lower().replace('_', '-')}.jsonl"


def place(files, run):
    """(tracked, work, manifest rows): the storage rule (module docstring)."""
    tracked, work, rows = {}, {}, {}
    for name in sorted(files):
        text = files[name]
        data = text.encode("utf-8")
        big = len(data) > MAX_TRACKED_BYTES
        (work if big else tracked)[name] = text
        rows[name] = {"where": ("work/" + run.lower() if big else "runs/" + run) + "/" + name, "tracked": not big,
                      "bytes": len(data), "rows": text.count("\n") if name.endswith(".jsonl") else None,
                      "sha256": hashlib.sha256(data).hexdigest()}
    return tracked, work, rows


def manifest_doc(rows, extra):
    return {"label": LABEL, "schema": SCHEMA.format("outputs"), "registry": REGISTRY,
            "rule": "engine-x-v6 outputs.storage: no tracked output file over 20 MB (MAX_TRACKED_BYTES = 20,000,000 bytes); "
                    "a larger output is in MM/work/p5s/ with its sha256 and row count here; run.py --check regenerates every "
                    "output, tracked or not, byte for byte",
            "max_tracked_bytes": MAX_TRACKED_BYTES, "outputs": rows, **extra}


def pass2_outputs(inp, run, templates=None, quarantine=None, searcher_kw=None):
    res = run_pass(inp, 2, templates, via=True, searcher_kw=searcher_kw)
    files = outputs_pass2(res, quarantine)
    tracked, work, rows = place(files, run)
    unver = {start_key(r["start"]): len(r["via_info"]["unverified"]) for r in res["runs"] if r["via_info"]["unverified"]}
    searched = sum(r["via_info"]["searched"] for r in res["runs"])
    tracked[MANIFEST] = dumps_doc(manifest_doc(rows, {"via_unverified_by_start": unver, "via_exemplar_searches": searched}))
    return tracked, work, res


# ---------------------------------------------------------------- files and the command line
def write_all(files, base):
    run2.write_all(files, base)


def compare(files, base):
    return run2.compare(files, base)


def stale_outputs(pairs, runs, work):
    """Names of the outputs, tracked (runs/) or not (work/), that differ from a regeneration: pairs of (tracked, work)."""
    stale = []
    for tracked, wk in pairs:
        stale += compare(tracked, runs) + ["work/" + n for n in compare(wk, work)]
    return stale


def print_summary(res, pass_no):
    g = res["graph"]
    print(f"pass {pass_no}: usable {len(g.usable)} by admission {dict(sorted(g.admission_counts.items()))}")
    srows = strata_rows(res)
    print("strata", len(srows), "by question|state|class|sign|lane", json.dumps(strata_counts(srows), sort_keys=True))
    print("count status", json.dumps(dict(collections.Counter(r["count_status"] for r in srows)), sort_keys=True),
          "listing incomplete", sum(1 for r in srows if not r["listing_complete"]),
          "moved in", sum(r["moved_in"] for r in srows))
    via = via_rows(res)
    if via:
        print("via rows", len(via), "by lane|level", json.dumps(dict(sorted(collections.Counter(f"{v['lane']}|{v['level']}" for v in via).items())), sort_keys=True))


def parse(argv):
    o = run2.parse(argv)
    if o is None:
        return None
    if "--r3" not in argv:
        o["r3"] = "store/r3e"
    if "--run" not in argv:
        o["run"] = "P5S"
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
        return load_inputs6(r3=o["r3"], run=o["run"], with_verdicts=with_verdicts, gtopdb=gt)

    if o["cmd"] == "pass1":
        tracked, wk, res = pass1_outputs(inputs(False))
        write_all(wk, work)
        write_all(tracked, runs)
        print_summary(res, 1)
        q = json.loads(tracked["queue.json"])
        print("queue: gated usable", q["gated_usable"], "reachable", q["gated_reachable"], "queued", q["queued"], "by route",
              q["gated_reachable_by_route"], "queued by route|relation", q["queued_by_route_relation"], "by walk hops", q["queued_by_walk_hops"])
        print("relation to candidate paths", json.dumps(q["relation_to_candidate_paths"], sort_keys=True))
        c, _ = carried6()
        print("carried verdicts", json.dumps(dict(sorted(collections.Counter(map(str, c.values())).items())), sort_keys=True))
        print("gtopdb sha256", json.dumps(gt["sha256"], sort_keys=True))
        return 0
    if o["cmd"] == "pass2":
        tracked, wk, res = pass2_outputs(inputs(True), o["run"], quarantine=qpath)
        write_all(wk, work)
        write_all(tracked, runs)
        print_summary(res, 2)
        m = json.loads(tracked[MANIFEST])
        print("outputs", json.dumps({k: [v["where"], v["bytes"], v["rows"]] for k, v in m["outputs"].items()}, sort_keys=True))
        print("quarantine sha256", run2.sha256_file(qpath))
        return 0
    t1, w1, _ = pass1_outputs(inputs(False))
    pairs = [(t1, w1)]
    if os.path.exists(os.path.join(runs, MANIFEST)):
        t2, w2, _ = pass2_outputs(inputs(True), o["run"], quarantine=qpath)
        pairs.append((t2, w2))
    stale = stale_outputs(pairs, runs, work)
    if len(pairs) == 1:
        stale.append(MANIFEST)
    print("run --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
    return 0 if not stale else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
