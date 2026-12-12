"""P5p validation layer: the frozen pool (validation-v1.json `engine`). Engine v8's pass-2 graph on store v3 plus
store/r3e, exactly as engine/v8/run.py builds it for pass 2: TRAVERSE statements plus every statement CLEARED by the
gate or by on-demand judging through P5Q (its verdicts carried); COUNTER statements as context only; GATED statements
never traversed. The context rule is runs/P5Q/expression.json; the transmitter classes are P5R's. Offline: no network
call, no model call. Nothing here computes a result.
"""
import os

import val1path  # noqa: F401  (first: the import path)
from graph import MM
from graph8 import Graph8, load_inputs8
from levels2 import Levels2
from starts3 import load_gtopdb, starts_of3
import expression

run2, run7 = val1path.run2, val1path.run7
R3 = "store/r3e"
RUN = "P5Q"
CLASSES_RUN = "P5R"
PASS = 2


class Pool:
    """inp, graph, levels, ends, rule, classes and engine v8's pass-2 starts (starts_of3 on the pass-2 graph)."""

    def __init__(self, inp, graph, levels, ends, rule, classes, gtopdb):
        self.inp, self.graph, self.levels, self.ends, self.rule = inp, graph, levels, ends, rule
        self.classes, self.gtopdb = classes, gtopdb
        self.starts, self.drugs, self.adapt = starts_of3(graph, levels, inp)


def load_pool(mm=MM, r3=R3, run=RUN):
    gt = load_gtopdb()
    if gt is None:
        raise RuntimeError("BLOCKED: the GtoPdb bulk files are not in MM/work/cache/gtopdb/")
    classes = run7.load_classes(CLASSES_RUN)
    if classes is None:
        raise RuntimeError("BLOCKED: P5R's transmitter classes are missing")
    rule = expression.load_rule(os.path.join(run2.runs_dir(run), "expression.json"))
    if rule is None:
        raise RuntimeError("BLOCKED: runs/P5Q/expression.json is missing")
    inp = load_inputs8(mm, r3=r3, run=run, with_verdicts=True, gtopdb=gt)
    graph = Graph8(inp, PASS, classes)
    levels = Levels2(inp.vocab, None)
    ends = run2.ends_of(inp.bridge)
    return Pool(inp, graph, levels, ends, rule, classes, gt)


def subject_statements(graph, node):
    """stmt_ids of the pool's usable statements with `node` as subject (validation-v1 starts.added)."""
    return sorted(s for s, rec in graph.usable.items() if rec["subject"]["id"] == node)
