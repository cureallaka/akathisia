"""P5r engine v7: the graph (HANDOFF-2026-10-08g P2, P4; registry/engine-x-v7.json). Engine v6's graph (Graph6, which is
v5's) unchanged, plus the TRANSMITTER_SIGN bridge's input: `ts_sign`, the step sign of every PROJECTS_TO statement whose
subject is a cell population with a transmitter class (transmitter.py), and `ts_class`, that class.

- A population subject: a CL id, or a bare CL node read as its own activity (var:CL:x|CL:x|activity, graph2's reading).
- GABAERGIC gives "-1", GLUTAMATERGIC "+1"; BOTH, NEITHER, a CL id with no row in the classes file and every region's
  (UBERON) or other subject's projection get no entry, so the step stays UNKNOWN (states3).
- The carry: engine v6's (P5Y, P5Z, P5V, P5U), then P5S's verdicts deciding over it (as v6 laid P5U's over v5's); in
  pass 2 this run's own verdicts decide over all five (graph3.merge_verdicts).
Deterministic and offline: no network call, no model call.
"""
import os

import v7path  # noqa: F401  (first: the import path)
from graph import MM, read_jsonl, var_parts
from graph2 import has_s_answer, load_inputs2
from graph3 import merge_verdicts, verdicts_path, with_carried
from graph4 import accepted_markers, with_markers
from graph5 import MARKER_RUN, is_p3e, p3e_s_files, s_verdict_files5
from graph6 import CARRY_RUNS6, Graph6, carried6
from transmitter import sign_of

REG_V7 = "engine-x-v7.json"
CARRY_RUNS7 = CARRY_RUNS6 + ("P5S",)  # P4: P5S's verdicts carried by stmt_id, over engine v6's carry
TS = "TRANSMITTER_SIGN"
SIGN_TEXT = {-1: "-1", 1: "+1"}


def population_of(node):
    """The CL id of a population subject (module docstring), else None."""
    if node.startswith("CL:"):
        return node
    vp = var_parts(node)
    if vp and vp[0] == vp[1] and vp[2] == "activity" and vp[0].startswith("CL:"):
        return vp[0]
    return None


class Graph7(Graph6):
    def __init__(self, inp, pass_no, classes=None):
        super().__init__(inp, pass_no)
        self.transmitter = dict(classes or {})
        self.ts_sign, self.ts_class = {}, {}
        for lst in self.out.values():
            for e in lst:
                if e.relation != "PROJECTS_TO":
                    continue
                cid = population_of(e.src)
                cls = self.transmitter.get(cid) if cid else None
                s = sign_of(cls) if cls else None
                if s is not None:
                    self.ts_sign[e.stmt_id] = SIGN_TEXT[s]
                    self.ts_class[e.stmt_id] = cls

    def is_ts(self, e):
        return e.relation == "PROJECTS_TO" and e.stmt_id in self.ts_sign


def carried7(mm=MM):
    """(stmt_id -> final state, stmt_ids with an S answer): engine v6's carry, then P5S's verdicts deciding over it."""
    carried, carried_s = carried6(mm)
    vp = verdicts_path(CARRY_RUNS7[-1], mm)
    if os.path.exists(vp):
        p5s = read_jsonl(vp)
        carried, carried_s = merge_verdicts(carried, carried_s, p5s)
        for v in p5s:
            if v.get("stmt_id"):
                carried[v["stmt_id"]] = v.get("final_state")
                if has_s_answer(v):
                    carried_s.add(v["stmt_id"])
    return carried, carried_s


def load_inputs7(mm=MM, r3="store/r3e", run="P5R", with_verdicts=True, gtopdb=None, markers=None):
    """engine v6's inputs (load_inputs6) with the carry extended by P5S; this run's own verdicts in pass 2."""
    inp = load_inputs2(mm, r3=r3, run=run, with_verdicts=with_verdicts, s_verdicts=s_verdict_files5(r3, mm), gtopdb=gtopdb)
    if r3 == "store/r3e":
        own = set()
        for p in p3e_s_files(r3, mm):
            own |= {v["stmt_id"] for v in read_jsonl(os.path.join(mm, p)) if v.get("stmt_id") and has_s_answer(v)}
        inp.s_answered = {s for s in inp.s_answered if not is_p3e(inp.r3_source.get(s))} | \
                         {s for s in own if is_p3e(inp.r3_source.get(s))}
    carried, carried_s = carried7(mm)
    if with_verdicts and os.path.exists(verdicts_path(run, mm)):
        carried, carried_s = merge_verdicts(carried, carried_s, read_jsonl(verdicts_path(run, mm)))
    base = with_carried(inp, carried, carried_s)
    if markers is None:
        markers = accepted_markers(MARKER_RUN, mm) or frozenset()
    return with_markers(base, markers)


__all__ = ["CARRY_RUNS7", "Graph7", "MARKER_RUN", "REG_V7", "TS", "carried7", "load_inputs7", "population_of"]
