"""P5q engine v8: the run (HANDOFF-2026-10-08h P1-P5; registry/engine-x-v8.json). EXPLORATORY: no nulls, no time
slice, no gate queries; never reported as V-B, V-C or V-D; nothing is ranked. Offline: no network or model call.

    py -B discovery/mechmap/engine/v8/run.py pass1 --r3 store/r3e   # starts.json and queue.json in runs/P5Q/;
                                                                    #   the candidate strata in MM/work/p5q/
    py -B discovery/mechmap/engine/v8/run.py pass2 --r3 store/r3e   # strata-<q>-<state>.jsonl, paths.jsonl, via.jsonl,
                                                                    #   summary.json, gap-register.jsonl, context.jsonl
                                                                    #   and outputs.json
    py -B discovery/mechmap/engine/v8/run.py --check --r3 store/r3e # exit 1 unless every output, tracked or not,
                                                                    #   regenerates byte for byte
Options: --r3 <store dir under MM> (default store/r3e), --run <run id> (default P5Q).

Engine v7's run (engine/v7/run.py, loaded as run7 and imported unchanged) with engine v8's graph (graph8: v7's graph
with P5R's verdicts carried) and search (search8: v7's search with the context rule). The rule reads
runs/<run>/expression.json (expression.py); the transmitter classes are P5R's (runs/P5R/transmitter-classes.json,
reused, never re-read from OLS4). Strata rows add `context_unfiltered` and `context_excluded` (engine v7's count of
the stratum and the paths the rule excluded from it; None past the step bound). context.jsonl has one row per stratum
of engine v7's product, the excluded ones included: unfiltered, kept and excluded counts and the (node, tissue) pairs
the excluded paths fail on. The queue (P4): the statements P5R queued and did not judge that lie on a candidate path
the rule keeps (a path listed in pass 1's strata), in P5R's order, then the other GATED statements on such paths by
engine v4's reachability order (shortest walk, then stmt_id), at most 300. Outputs, storage and --check as engine v7,
under runs/P5Q/ and MM/work/p5q/.
"""
import collections
import json
import os
import re
import sys

import v8path  # first: the import path
from graph import LABEL, MM, dumps_doc, gate_open, jsonl_text, read_jsonl, route_name
from graph3 import quarantine_path
from graph4 import accepted_markers, proxy_review_path
from graph5 import MARKER_RUN
from graph8 import CARRY_RUNS8, Graph8, carried8, load_inputs8
from levels2 import Levels2
from search import path_sort_key
from search8 import Searcher8
from starts3 import load_gtopdb, starts_of3
from states3 import sign_table
import expression

run2, run4, run5, run6, run7 = v8path.run2, v8path.run4, v8path.run5, v8path.run6, v8path.run7
QUEUE_CAP = run6.QUEUE_CAP
MANIFEST = run6.MANIFEST
SCHEMA = "mechmap/p5q/{}/v1"
REGISTRY = "engine-x-v8.json"
LEFTOVER_RUN = "P5R"  # P4: the run whose queued, unjudged statements come first
CLASSES_RUN = "P5R"   # the transmitter classes are P5R's, reused
CONTEXT_FILE = "context.jsonl"
TOP_EXCLUDED = 25
runs_dir, work_dir, ends_of = run2.runs_dir, run2.work_dir, run2.ends_of
start_key, strata_counts, via_rows, all_records, gap_rows6, place = (run6.start_key, run6.strata_counts, run6.via_rows,
                                                                     run6.all_records, run6.gap_rows6, run6.place)
strata_file, write_all, stale_outputs = run6.strata_file, run6.write_all, run6.stale_outputs
leftovers, queue_order, ts_counts = run7.leftovers, run7.queue_order, run7.ts_counts
# The chains the report follows (PILOT-SYNTHESIS-2026-10-08.md §4 and the brief's F5): a node sequence or stmt_ids
CHAINS = {
    "F5_aripiprazole_5HT2A_prolactin_D2_dMSN": {"nodes": [
        "chembl:CHEMBL1112", "uniprot:P28223", "uniprot:P01236", "fam:FPLX:DRD", "uniprot:P14416",
        "var:CL:4023026|CL:4023026|activity", "construct:locomotor-hyperactivity"]},
    "S4_1_haloperidol_iMSN_aversive_state": {"stmt_ids": ["S-6d1cc60d30c8f75c", "S-0cec4fdf42bd0e94"]},
    "S4_2_haloperidol_indirect_pathway_parkinsonism": {"stmt_ids": ["S-428322f526913c80", "S-fef782546989d942",
                                                                    "S-7c58568f6b6fc86d", "S-39071d8d76f3914a"]},
    "S4_3_lasting_D2_rise_after_withdrawal": {"stmt_ids": ["S-a42ddcc34408ac70"]},
}


# ---------------------------------------------------------------- one pass
def run_pass(inp, pass_no, classes, rule, templates=None, via=True, searcher_kw=None):
    graph = Graph8(inp, pass_no, classes)
    levels = Levels2(inp.vocab, templates)
    ends = ends_of(inp.bridge)
    searcher = Searcher8(graph, levels, ends, rule=rule, **(searcher_kw or {}))
    starts, drugs, adapt = starts_of3(graph, levels, inp)
    runs = []
    for st in starts:
        ctx = searcher.context_strata(st)
        pg = None if st.node in ends else searcher.product(st)
        rows, recs = searcher.strata(st, pg)
        check_kept(st, ctx, rows)
        v, vinfo = searcher.via(st, pg) if via else ([], {"unverified": [], "searched": 0})
        runs.append({"start": st, "strata": rows, "records": recs, "via": v, "via_info": vinfo, "reach": searcher.reach2(st),
                     "product_states": len(pg.states) if pg else 0, "paths": sorted(recs.values(), key=path_sort_key),
                     "capped": False, "context": ctx, "context_failing_steps": getattr(pg, "context_failing_steps", 0)})
    return {"graph": graph, "levels": levels, "ends": ends, "starts": starts, "drugs": drugs, "adapt": adapt, "runs": runs,
            "searcher": searcher, "rule": rule}


def counted(row):
    """(engine v8's count of a stratum, its status): EXACT, MORE_THAN_BOUND, or NO_STRATUM when there is no row or the
    row only holds records moved in from other strata (I6-2), which counts nothing."""
    if row is None or (not row["finished"] and row["steps"] == 0 and row["certified"] == 0 and row["moved_in"] > 0):
        return 0, "NO_STRATUM"
    return (row["count"], "EXACT") if row["finished"] else (None, "MORE_THAN_BOUND")


def check_kept(st, ctx, rows):
    """The two counts must agree: where engine v7's stratum is counted exactly, engine v8's count of it (the rule in
    the product states) equals the paths the check keeps (the rule on each node sequence). A mismatch is a bug."""
    by = {r["key"]: r for r in rows}
    for key, c in ctx.items():
        if not c["finished"]:
            continue
        got, _status = counted(by.get(key))
        if got != c["kept"]:
            raise AssertionError(f"context rule: {start_key(st)} {key}: engine v8 counts {got}, the check keeps {c['kept']}")


# ---------------------------------------------------------------- rows
def strata_rows(res):
    """engine v7's strata rows, each with `context_unfiltered` and `context_excluded` (None past the step bound)."""
    out = run7.strata_rows(res)
    rows = [(r["context"], row) for r in res["runs"] for row in r["strata"]]
    assert len(rows) == len(out)
    for o, (ctx, row) in zip(out, rows):
        c = ctx.get(row["key"])
        exact = c is not None and c["finished"]
        o["context_unfiltered"] = c["unfiltered"] if exact else (row["count"] if c is None and row["finished"] else None)
        o["context_excluded"] = c["excluded"] if exact else (0 if c is None and row["finished"] else None)
    return out


def context_rows(res):
    """One row per stratum of engine v7's product (module docstring); EXCLUDED_SEEN/KEPT_SEEN past the step bound."""
    out = []
    for r in res["runs"]:
        st = r["start"]
        kept_on = {row["key"]: row for row in r["strata"]}
        for key in sorted(r["context"], key=lambda k: (k[0], k[1], k[2], k[3])):
            c = r["context"][key]
            end, cls, net, lane = key
            on_count, on_status = counted(kept_on.get(key))
            out.append({
                "label": LABEL, "question": st.question, "state": st.state, "start": st.node,
                "origin_stmt_id": st.origin.stmt_id if st.origin else None, "end": end, "class": cls, "net_sign": net,
                "sign_table": sign_table(net), "lane": lane, "lane_flags": run6.lane_flags_of(lane),
                "count_status": "EXACT" if c["finished"] else "MORE_THAN_BOUND",
                "unfiltered": c["unfiltered"] if c["finished"] else None,
                "kept": c["kept"] if c["finished"] else None, "excluded": c["excluded"] if c["finished"] else None,
                "unfiltered_seen": c["unfiltered"], "kept_seen": c["kept"], "excluded_seen": c["excluded"],
                "kept_count_v8": on_count, "kept_count_v8_status": on_status,
                "fails": [[n, t, k] for (n, t), k in sorted(c["fails"].items())]})
    return out


def context_counts(crows):
    """"<question>|<state>|<class>|<sign table>|<lane>" -> strata of engine v7's product, exact ones, their unfiltered,
    kept and excluded paths, exact strata the rule empties, strata past the bound (with the excluded paths seen)."""
    c = collections.defaultdict(collections.Counter)
    for r in crows:
        k = f"{r['question']}|{r['state']}|{r['class']}|{r['sign_table']}|{r['lane']}"
        c[k]["strata"] += 1
        if r["count_status"] == "EXACT":
            c[k]["strata_exact"] += 1
            c[k]["unfiltered_exact"] += r["unfiltered"]
            c[k]["kept_exact"] += r["kept"]
            c[k]["excluded_exact"] += r["excluded"]
            c[k]["strata_emptied"] += 1 if (r["unfiltered"] and not r["kept"]) else 0
        else:
            c[k]["strata_more_than_bound"] += 1
            c[k]["excluded_seen_past_bound"] += r["excluded_seen"]
    return {k: dict(sorted(v.items())) for k, v in sorted(c.items())}


def context_totals(crows):
    t = collections.Counter()
    for r in crows:
        t["strata"] += 1
        if r["count_status"] == "EXACT":
            t["strata_exact"] += 1
            t["unfiltered_exact"] += r["unfiltered"]
            t["kept_exact"] += r["kept"]
            t["excluded_exact"] += r["excluded"]
            t["strata_emptied"] += 1 if (r["unfiltered"] and not r["kept"]) else 0
        else:
            t["strata_more_than_bound"] += 1
            t["excluded_seen_past_bound"] += r["excluded_seen"]
    return dict(sorted(t.items()))


def excluded_nodes(crows, rule, top=TOP_EXCLUDED):
    """The (node, tissue) pairs excluded paths fail on, over exact strata: excluded paths per pair (a path counted once
    per pair it fails on), by lane; the most frequent `top`, then every pair's tissue totals."""
    by = collections.defaultdict(collections.Counter)
    for r in crows:
        if r["count_status"] != "EXACT":
            continue
        for n, t, k in r["fails"]:
            by[(n, t)][r["lane"]] += k
    rows = []
    for (n, t), lanes in by.items():
        info = (rule.doc["nodes"].get(expression.tested_base(n) or n) or {}) if rule is not None else {}
        rows.append({"node": n, "tissue": t, "symbol": info.get("symbol"), "kind": info.get("kind"),
                     "paths": sum(lanes.values()), "by_lane": dict(sorted(lanes.items()))})
    rows.sort(key=lambda x: (-x["paths"], x["node"], x["tissue"]))
    tissues = collections.defaultdict(collections.Counter)
    for x in rows:
        tissues[x["tissue"]]["pairs"] += 1
        tissues[x["tissue"]]["path_failures"] += x["paths"]
    return {"pairs": len(rows), "top": rows[:top], "by_tissue": {t: dict(sorted(v.items())) for t, v in sorted(tissues.items())}}


COPY_SUFFIX = re.compile(r"(:[cp]\d+)+$")  # a MULTI_READOUT copy (:c<n>) or a statement split by place (:p<n>)


def stmt_base(sid):
    return COPY_SUFFIX.sub("", sid)


def carries(p, ch):
    """True when path record p carries chain ch: its node sequence, or every one of its stmt_ids (a MULTI_READOUT copy
    or a place split read as its statement; a Q2 start's adaptation counts)."""
    if "nodes" in ch:
        return p["nodes"] == ch["nodes"]
    sids = {stmt_base(s) for s in p["stmt_ids"]} | ({stmt_base(p["origin_stmt_id"])} if p.get("origin_stmt_id") else set())
    return all(s in sids for s in ch["stmt_ids"])


def chain_fate(res, rule, chains=CHAINS):
    """Per chain: the rule's check on its node sequence (when given), and the listed records (strata and VIA exemplars)
    that carry it, by question|state|end|lane."""
    recs = all_records(res)
    out = {}
    for name, ch in chains.items():
        hits = collections.Counter()
        for p in recs:
            if carries(p, ch):
                hits[f"{p['question']}|{p['state']}|{p['end']}|{p['lane']}"] += 1
        row = {"listed_records": sum(hits.values()), "by_question_state_end_lane": dict(sorted(hits.items()))}
        if "nodes" in ch and rule is not None:
            seen = (set(rule.missing_nodes), set(rule.missing_places))  # a chain's nodes are not the graph's: not counted
            row["check"] = [[n, t] for n, t in rule.check(ch["nodes"])]
            rule.missing_nodes, rule.missing_places = seen
            row["kept_by_rule"] = not row["check"]
        out[name] = row
    return out


def summary_doc8(res, via, crows):
    doc = run6.summary_doc6(res, via)
    doc.update({"schema": SCHEMA.format("summary"), "registry": REGISTRY,
                "context": {"totals": context_totals(crows), "by_question_state_class_sign_lane": context_counts(crows),
                            "excluded_nodes": excluded_nodes(crows, res["rule"]),
                            "rule_missing": {"nodes": sorted(res["rule"].missing_nodes) if res["rule"] else [],
                                             "places": sorted(res["rule"].missing_places) if res["rule"] else []}}})
    return doc


# ---------------------------------------------------------------- pass 1: the starts and the queue
def starts_doc(res, inp):
    doc = run5.starts_doc(res["starts"], res["drugs"], inp, 1)
    doc.update({"schema": SCHEMA.format("starts"), "registry": REGISTRY,
                "carried_verdicts": {"from": list(CARRY_RUNS8),
                                     "by_final_state": dict(sorted(collections.Counter(str(v) for v in inp.carried.values()).items()))}})
    return doc


def queue_doc(res, srows, crows, first):
    g = res["graph"]
    walks = run4.walk_lengths(res)
    on_paths = collections.Counter()
    for r in res["runs"]:
        for p in r["paths"]:
            for sid in p["stmt_ids"]:
                on_paths[sid] += 1
    lead = [s for s in first if on_paths.get(s)]
    rest = {s: walks.get(s, float("inf")) for s in on_paths if g.admission.get(s) == "GATED"}
    order = queue_order(lead, rest)
    lead_set = set(lead)
    rows = []
    for sid in order:
        rec = g.usable.get(sid) or {}
        ev = rec.get("evidence") or {}
        rows.append({"stmt_id": sid, "part": "LEFTOVER_" + LEFTOVER_RUN if sid in lead_set else "REACHABILITY",
                     "admission": g.admission.get(sid), "route": route_name(rec) if rec else None,
                     "relation": rec.get("relation"), "pmid": ev.get("pmid"), "verification": ev.get("verification"),
                     "walk_hops": walks.get(sid), "candidate_paths": on_paths.get(sid, 0)})
    gated = [s for s, a in g.admission.items() if a == "GATED"]
    return {
        "label": LABEL, "schema": SCHEMA.format("queue"), "registry": REGISTRY, "pass": 1, "cap": QUEUE_CAP,
        "rule": "first the statements P5R queued and did not judge that lie on a candidate path the context rule keeps (a "
                "path listed in pass 1's strata), in P5R's queue order; then the other GATED statements (no earlier run "
                "judged them: the P5Y, P5Z, P5V, P5U, P5S and P5R verdicts are carried) on such paths, by the shortest "
                "start-to-end walk through the statement (engine-x-v4 queue, over node states), then stmt_id; at most 300 "
                "in all (engine-x-v8 queue)",
        "order": "P5R's leftovers on kept candidate paths in P5R's order, then the shortest walk (hops), then stmt_id",
        "leftovers": len(first), "leftovers_gated": sum(1 for s in first if g.admission.get(s) == "GATED"),
        "leftovers_reachable": sum(1 for s in first if s in walks),
        "leftovers_on_kept_candidate_paths": len(lead), "leftovers_dropped": len(first) - len(lead),
        "gated_usable": len(gated), "gated_reachable": len(walks),
        "gated_reachable_by_route": dict(sorted(collections.Counter(route_name(g.usable[s]) for s in walks).items())),
        "gated_on_kept_candidate_paths": len(rest), "queued": len(rows),
        "queued_by_part": dict(sorted(collections.Counter(r["part"] for r in rows).items())),
        "queued_by_route_relation": dict(sorted(collections.Counter(f"{r['route']}|{r['relation']}" for r in rows).items())),
        "queued_by_walk_hops": dict(sorted(collections.Counter(str(r["walk_hops"]) for r in rows).items())),
        "queue": rows,
        "pass1": {"graph": run5.graph_summary(res), "strata": len(srows), "strata_counts": strata_counts(srows),
                  "transmitter_sign": ts_counts(srows), "transmitter_signed_statements": len(g.ts_sign),
                  "context": {"totals": context_totals(crows), "by_question_state_class_sign_lane": context_counts(crows),
                              "excluded_nodes": excluded_nodes(crows, res["rule"]),
                              "failing_steps_by_start": {start_key(r["start"]): r["context_failing_steps"] for r in res["runs"]}},
                  "rule_missing": {"nodes": sorted(res["rule"].missing_nodes) if res["rule"] else [],
                                   "places": sorted(res["rule"].missing_places) if res["rule"] else []},
                  "chains": chain_fate(res, res["rule"]),
                  "product_states": {start_key(r["start"]): r["product_states"] for r in res["runs"]},
                  "listed_candidate_paths": sum(len(r["paths"]) for r in res["runs"])},
    }


def pass1_outputs(inp, classes, rule, first, templates=None, searcher_kw=None):
    res = run_pass(inp, 1, classes, rule, templates, via=False, searcher_kw=searcher_kw)
    srows = strata_rows(res)
    crows = context_rows(res)
    tracked = {"starts.json": dumps_doc(starts_doc(res, inp)), "queue.json": dumps_doc(queue_doc(res, srows, crows, first))}
    work = {"pass1-strata.jsonl": jsonl_text(srows), "pass1-paths.jsonl": jsonl_text(all_records(res)),
            "pass1-context.jsonl": jsonl_text(crows)}
    return tracked, work, res


# ---------------------------------------------------------------- pass 2: the outputs
def outputs_pass2(res, quarantine):
    srows = strata_rows(res)
    crows = context_rows(res)
    via = via_rows(res)
    recs = all_records(res)
    out = {"paths.jsonl": jsonl_text(recs), "via.jsonl": jsonl_text(via),
           "summary.json": dumps_doc(summary_doc8(res, via, crows)), CONTEXT_FILE: jsonl_text(crows),
           "gap-register.jsonl": jsonl_text(gap_rows6(res, recs, run2.unmapped_readouts(quarantine)))}
    shards = {strata_file(st.question, st.state): [] for st in res["starts"]}
    for r in srows:
        shards[strata_file(r["question"], r["state"])].append(r)
    out.update({name: jsonl_text(rows) for name, rows in shards.items()})
    return out


def manifest_doc(rows, extra):
    return {"label": LABEL, "schema": SCHEMA.format("outputs"), "registry": REGISTRY,
            "rule": "engine-x-v6 outputs.storage, kept by engine-x-v8: no tracked output file over 20 MB (MAX_TRACKED_BYTES = "
                    "20,000,000 bytes); a larger output is in MM/work/p5q/ with its sha256 and row count here; engine/v8/run.py "
                    "--check regenerates every output, tracked or not, byte for byte",
            "max_tracked_bytes": run6.MAX_TRACKED_BYTES, "outputs": rows, **extra}


def pass2_outputs(inp, run, classes, rule, templates=None, quarantine=None, searcher_kw=None):
    res = run_pass(inp, 2, classes, rule, templates, via=True, searcher_kw=searcher_kw)
    files = outputs_pass2(res, quarantine)
    tracked, work, rows = place(files, run)
    unver = {start_key(r["start"]): len(r["via_info"]["unverified"]) for r in res["runs"] if r["via_info"]["unverified"]}
    searched = sum(r["via_info"]["searched"] for r in res["runs"])
    tracked[MANIFEST] = dumps_doc(manifest_doc(rows, {"via_unverified_by_start": unver, "via_exemplar_searches": searched}))
    return tracked, work, res


# ---------------------------------------------------------------- the command line
def print_summary(res, pass_no):
    run7.print_summary(res, pass_no)
    crows = context_rows(res)
    print("context totals", json.dumps(context_totals(crows), sort_keys=True))
    print("context by question|state|class|sign|lane", json.dumps(context_counts(crows), sort_keys=True))
    ex = excluded_nodes(crows, res["rule"], top=15)
    print("excluded (node, tissue) pairs", ex["pairs"], "by tissue", json.dumps(ex["by_tissue"], sort_keys=True))
    print("most frequent excluded", json.dumps([[x["node"], x["symbol"], x["tissue"], x["paths"]] for x in ex["top"]]))
    print("chains", json.dumps(chain_fate(res, res["rule"]), sort_keys=True))
    r = res["rule"]
    print("rule: nodes missing from expression.json", len(r.missing_nodes), sorted(r.missing_nodes)[:10], "places missing",
          len(r.missing_places), sorted(r.missing_places))


def parse(argv):
    o = run2.parse(argv)
    if o is None:
        return None
    if "--r3" not in argv:
        o["r3"] = "store/r3e"
    if "--run" not in argv:
        o["run"] = "P5Q"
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
    classes = run7.load_classes(CLASSES_RUN)
    if classes is None:
        print(f"BLOCKED: {os.path.relpath(run7.classes_path(CLASSES_RUN), MM)} is missing (P5R's transmitter classes)")
        return 3
    rule = expression.load_rule(os.path.join(runs_dir(o["run"]), "expression.json"))
    if rule is None:
        print(f"BLOCKED: runs/{o['run']}/expression.json is missing (expression.py build)")
        return 3
    runs, work, qpath = runs_dir(o["run"]), work_dir(o["run"]), quarantine_path(o["r3"])
    first = leftovers(LEFTOVER_RUN)

    def inputs(with_verdicts):
        return load_inputs8(r3=o["r3"], run=o["run"], with_verdicts=with_verdicts, gtopdb=gt)

    if o["cmd"] == "pass1":
        tracked, wk, res = pass1_outputs(inputs(False), classes, rule, first)
        write_all(wk, work)
        write_all(tracked, runs)
        print_summary(res, 1)
        q = json.loads(tracked["queue.json"])
        print("queue: leftovers", q["leftovers"], "gated", q["leftovers_gated"], "on kept candidate paths",
              q["leftovers_on_kept_candidate_paths"], "dropped", q["leftovers_dropped"], "| gated usable", q["gated_usable"],
              "reachable", q["gated_reachable"], "on kept candidate paths", q["gated_on_kept_candidate_paths"], "queued",
              q["queued"], "by part", q["queued_by_part"], "by route|relation", q["queued_by_route_relation"],
              "by walk hops", q["queued_by_walk_hops"])
        c, _ = carried8()
        print("carried verdicts", json.dumps(dict(sorted(collections.Counter(map(str, c.values())).items())), sort_keys=True))
        print("gtopdb sha256", json.dumps(gt["sha256"], sort_keys=True))
        return 0
    if o["cmd"] == "pass2":
        tracked, wk, res = pass2_outputs(inputs(True), o["run"], classes, rule, quarantine=qpath)
        write_all(wk, work)
        write_all(tracked, runs)
        print_summary(res, 2)
        m = json.loads(tracked[MANIFEST])
        print("outputs", json.dumps({k: [v["where"], v["bytes"], v["rows"]] for k, v in m["outputs"].items()}, sort_keys=True))
        print("quarantine sha256", run2.sha256_file(qpath))
        return 0
    t1, w1, _ = pass1_outputs(inputs(False), classes, rule, first)
    pairs = [(t1, w1)]
    if os.path.exists(os.path.join(runs, MANIFEST)):
        t2, w2, _ = pass2_outputs(inputs(True), o["run"], classes, rule, quarantine=qpath)
        pairs.append((t2, w2))
    stale = stale_outputs(pairs, runs, work)
    if len(pairs) == 1:
        stale.append(MANIFEST)
    print("run --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
    return 0 if not stale else 1


__all__ = ["CHAINS", "carries", "chain_fate", "context_counts", "context_rows", "excluded_nodes", "queue_doc", "run_pass", "strata_rows"]

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
