"""P5n validation layer: the repaired pool (HANDOFF-2026-10-12 P3, P4). P5o's frozen pool (engine/val1/pool.py
load_pool: engine v8's pass-2 graph on store v3 plus store/r3e, P5Q's run, every carried verdict) with two additions
and nothing else:
- T1's CLEARED verdicts (runs/P5N/repair-panel/verdicts.jsonl, final_state CLEARED) join the on-demand CLEARED set
  (`p5x_cleared`, read by v1's classify in pass 2; with an S answer also `ondemand_s`), as a run's own pass-2 verdicts
  do (graph2.load_inputs2);
- store/r3f's statements that store/r3e does not hold join the records, with their store/r3f gate outcome and source
  (`r3_gate`, `r3_source`: classify admits an R3 statement only when its gate outcome is CLEARED; a source ending _S
  flags CLEARED_J1_S) and store/r3f's entity rows for ids the pool lacks.
Every other input (store r3e's records, gate rows, S answers, the carry, the markers, the context rule, the classes,
GtoPdb) is P5o's object, unchanged. With no addition the pool equals P5o's. Offline: no network call, no model call.
"""
import copy
import os

import val2path  # noqa: F401  (first: the import path)
from graph import MM, read_jsonl
from graph2 import has_s_answer
from graph8 import Graph8
import pool as poolmod

REPAIR_VERDICTS = os.path.join(MM, "runs", "P5N", "repair-panel", "verdicts.jsonl")
R3E = os.path.join(MM, "store", "r3e")
R3F = os.path.join(MM, "store", "r3f")


class Additions:
    """What P5n adds to P5o's pool: T1's CLEARED (and S-answered) stmt_ids, store r3f's new records, gate rows and
    entities."""

    def __init__(self, cleared=(), cleared_s=(), records=(), gate=None, entities=()):
        self.cleared, self.cleared_s = set(cleared), set(cleared_s)
        self.records, self.gate, self.entities = list(records), dict(gate or {}), list(entities)

    def empty(self):
        return not (self.cleared or self.records)

    def summary(self):
        return {"t1_cleared": len(self.cleared), "t1_cleared_with_s": len(self.cleared_s), "r3f_new_statements": len(self.records),
                "r3f_new_cleared": sum(1 for r in self.records if (self.gate.get(r["stmt_id"]) or {}).get("outcome") == "CLEARED"),
                "r3f_new_entities": len(self.entities)}


def load_additions(mm=MM, verdicts=REPAIR_VERDICTS, r3e=R3E, r3f=R3F):
    v = read_jsonl(verdicts)
    cleared = {x["stmt_id"] for x in v if x.get("stmt_id") and x.get("final_state") == "CLEARED"}
    cleared_s = {x["stmt_id"] for x in v if x.get("stmt_id") in cleared and has_s_answer(x)}
    held = {r["stmt_id"] for r in read_jsonl(os.path.join(r3e, "statements-b.jsonl"))}
    new = [r for r in read_jsonl(os.path.join(r3f, "statements-b.jsonl")) if r["stmt_id"] not in held]
    ids = {r["stmt_id"] for r in new}
    gate = {g["stmt_id"]: g for g in read_jsonl(os.path.join(r3f, "gate.jsonl")) if g["stmt_id"] in ids}
    if set(gate) != ids:
        raise RuntimeError(f"BLOCKED: {len(ids - set(gate))} store/r3f statements have no gate row")
    ents_e = {e["id"] for e in read_jsonl(os.path.join(r3e, "entities.jsonl"))}
    ents = [e for e in read_jsonl(os.path.join(r3f, "entities.jsonl")) if e["id"] not in ents_e]
    return Additions(cleared, cleared_s, new, gate, ents)


def with_additions(pl, add):
    """P5o's pool `pl` with `add` (module docstring): a new Pool, its graph and starts rebuilt by engine v8's rules."""
    if add.empty():
        return pl
    inp = copy.copy(pl.inp)
    inp.p5x_cleared = set(pl.inp.p5x_cleared) | add.cleared
    inp.ondemand_s = set(pl.inp.ondemand_s) | add.cleared_s
    have = {r["stmt_id"] for r in pl.inp.records}
    clash = [r["stmt_id"] for r in add.records if r["stmt_id"] in have]
    if clash:
        raise RuntimeError(f"BLOCKED: {len(clash)} store/r3f statements are already in P5o's pool (first {clash[0]})")
    inp.records = list(pl.inp.records) + list(add.records)
    inp.r3_gate = dict(pl.inp.r3_gate)
    inp.r3_source = dict(pl.inp.r3_source)
    for sid, g in add.gate.items():
        inp.r3_gate[sid] = g["outcome"]
        inp.r3_source[sid] = g.get("source")
    inp.entities = dict(pl.inp.entities)
    for e in add.entities:
        inp.entities.setdefault(e["id"], e)
    graph = Graph8(inp, poolmod.PASS, pl.classes)
    return poolmod.Pool(inp, graph, pl.levels, pl.ends, pl.rule, pl.classes, pl.gtopdb)


def load_pool2(mm=MM, add=None):
    """The repaired pool: P5o's pool with P5n's additions (load_additions unless given)."""
    return with_additions(poolmod.load_pool(mm), add if add is not None else load_additions(mm))
