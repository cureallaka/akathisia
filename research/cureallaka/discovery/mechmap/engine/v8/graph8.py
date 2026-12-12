"""P5q engine v8: the graph (HANDOFF-2026-10-08h P2; registry/engine-x-v8.json). Engine v7's graph (Graph7) unchanged:
the context rule filters paths and adds no edge (search8). The one change is the carry: engine v7's (P5Y, P5Z, P5V,
P5U, P5S), then P5R's verdicts deciding over it (as v7 laid P5S's over v6's); in pass 2 this run's own verdicts decide
over all six (graph3.merge_verdicts). Deterministic and offline: no network call, no model call.
"""
import os

import v8path  # noqa: F401  (first: the import path)
from graph import MM, read_jsonl
from graph2 import has_s_answer, load_inputs2
from graph3 import merge_verdicts, verdicts_path, with_carried
from graph4 import accepted_markers, with_markers
from graph5 import MARKER_RUN, is_p3e, p3e_s_files, s_verdict_files5
from graph7 import CARRY_RUNS7, Graph7, carried7

REG_V8 = "engine-x-v8.json"
CARRY_RUNS8 = CARRY_RUNS7 + ("P5R",)  # P5R's verdicts carried by stmt_id, over engine v7's carry
Graph8 = Graph7


def carried8(mm=MM):
    """(stmt_id -> final state, stmt_ids with an S answer): engine v7's carry, then P5R's verdicts deciding over it."""
    carried, carried_s = carried7(mm)
    vp = verdicts_path(CARRY_RUNS8[-1], mm)
    if os.path.exists(vp):
        p5r = read_jsonl(vp)
        carried, carried_s = merge_verdicts(carried, carried_s, p5r)
        for v in p5r:
            if v.get("stmt_id"):
                carried[v["stmt_id"]] = v.get("final_state")
                if has_s_answer(v):
                    carried_s.add(v["stmt_id"])
    return carried, carried_s


def load_inputs8(mm=MM, r3="store/r3e", run="P5Q", with_verdicts=True, gtopdb=None, markers=None):
    """engine v7's inputs (load_inputs7) with the carry extended by P5R; this run's own verdicts in pass 2."""
    inp = load_inputs2(mm, r3=r3, run=run, with_verdicts=with_verdicts, s_verdicts=s_verdict_files5(r3, mm), gtopdb=gtopdb)
    if r3 == "store/r3e":
        own = set()
        for p in p3e_s_files(r3, mm):
            own |= {v["stmt_id"] for v in read_jsonl(os.path.join(mm, p)) if v.get("stmt_id") and has_s_answer(v)}
        inp.s_answered = {s for s in inp.s_answered if not is_p3e(inp.r3_source.get(s))} | \
                         {s for s in own if is_p3e(inp.r3_source.get(s))}
    carried, carried_s = carried8(mm)
    if with_verdicts and os.path.exists(verdicts_path(run, mm)):
        carried, carried_s = merge_verdicts(carried, carried_s, read_jsonl(verdicts_path(run, mm)))
    base = with_carried(inp, carried, carried_s)
    if markers is None:
        markers = accepted_markers(MARKER_RUN, mm) or frozenset()
    return with_markers(base, markers)


__all__ = ["CARRY_RUNS8", "Graph8", "MARKER_RUN", "REG_V8", "carried8", "load_inputs8"]
