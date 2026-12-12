"""P5s engine v6: the graph's inputs (HANDOFF-2026-10-08f P3; registry/engine-x-v6.json `queue`). Engine v5's graph
(graph5.Graph5) unchanged: engine-x-v6 changes lanes and outputs only, never a path rule. What is new here is the carry:
the verdicts of P5Y, P5Z, P5V and P5U are carried by stmt_id, each later run's deciding over the earlier ones (as v5
lays P5V's over v4's P5Y+P5Z carry), and in pass 2 this run's own verdicts decide over all four (graph3.merge_verdicts).
Deterministic and offline: no network call, no model call.
"""
import os

import v6path  # noqa: F401  (first: the import path)
from graph import MM, read_jsonl
from graph2 import has_s_answer, load_inputs2
from graph3 import merge_verdicts, verdicts_path, with_carried
from graph4 import accepted_markers, with_markers
from graph5 import CARRY_RUNS5, MARKER_RUN, Graph5, carried5, is_p3e, p3e_s_files, s_verdict_files5

REG_V6 = "engine-x-v6.json"
CARRY_RUNS6 = CARRY_RUNS5 + ("P5U",)  # P3: P5U's verdicts carried by stmt_id, over engine v5's carry
Graph6 = Graph5


def carried6(mm=MM):
    """(stmt_id -> final state, stmt_ids with an S answer): engine v5's carry (P5Y, P5Z, P5V), then P5U's verdicts
    deciding over it."""
    carried, carried_s = carried5(mm)
    vp = verdicts_path(CARRY_RUNS6[-1], mm)
    if os.path.exists(vp):
        p5u = read_jsonl(vp)
        carried, carried_s = merge_verdicts(carried, carried_s, p5u)
        for v in p5u:
            if v.get("stmt_id"):
                carried[v["stmt_id"]] = v.get("final_state")
                if has_s_answer(v):
                    carried_s.add(v["stmt_id"])
    return carried, carried_s


def load_inputs6(mm=MM, r3="store/r3e", run="P5S", with_verdicts=True, gtopdb=None, markers=None):
    """engine v5's inputs (load_inputs5) with the P5Y+P5Z+P5V+P5U carry; this run's own verdicts in pass 2."""
    inp = load_inputs2(mm, r3=r3, run=run, with_verdicts=with_verdicts, s_verdicts=s_verdict_files5(r3, mm), gtopdb=gtopdb)
    if r3 == "store/r3e":
        own = set()
        for p in p3e_s_files(r3, mm):
            own |= {v["stmt_id"] for v in read_jsonl(os.path.join(mm, p)) if v.get("stmt_id") and has_s_answer(v)}
        inp.s_answered = {s for s in inp.s_answered if not is_p3e(inp.r3_source.get(s))} | \
                         {s for s in own if is_p3e(inp.r3_source.get(s))}
    carried, carried_s = carried6(mm)
    if with_verdicts and os.path.exists(verdicts_path(run, mm)):
        carried, carried_s = merge_verdicts(carried, carried_s, read_jsonl(verdicts_path(run, mm)))
    base = with_carried(inp, carried, carried_s)
    if markers is None:
        markers = accepted_markers(MARKER_RUN, mm) or frozenset()
    return with_markers(base, markers)


__all__ = ["CARRY_RUNS6", "Graph6", "MARKER_RUN", "REG_V6", "carried6", "load_inputs6"]
