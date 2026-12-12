"""P5v engine v4: the graph (HANDOFF-2026-10-08c P2, P3; registry/engine-x-v4.json `bridges`). Deterministic and
offline: no network call, no model call. Builds on engine v3's graph3.py (and through it v2's and v1's), imported
unchanged; only what engine-x-v4 changes is new here.

- ACTIVITY_MEASURES (bridges.ACTIVITY_MEASURES): a variable whose entity is its own place, var:X|X|firing_rate with X a
  CL: or UBERON: id, is read as var:X|X|activity, the node a bare X already is (engine v2). The store record is never
  changed; the read copy is what the graph uses, and `measures_read` keeps each renamed end's original id, so a path
  is flagged ACTIVITY_MEASURES only at a junction that needs the merge (search4.py).
- ACTIVITY_MARKER: a bridge step var:<gene>|<P>|expression or |level -> var:<P>|<P>|activity, sign +1, no statement and
  no hop, for the genes the proxy review accepted (`Inputs4.markers`; runs/P5V/proxy-review.json `entered`) and P a
  CL:, UBERON: or pop: place.
- AMOUNT_TO_ENTITY: a bridge step var:<protein>|<P>|m -> <protein>, m in level, density or expression, the protein a
  uniprot: or fam: id that is not one of the six registered marker genes (accepted or not), sign +1, no hop; the step
  after it must be a statement whose context place is P or unstated (search4.py). Never the reverse.
- Bridges are made from every var: node at either end of a usable statement edge; they are not statements, carry no
  stmt_id and are never queued.
- Carried verdicts (P3): engine v3's carry (P5Y's, R2 under the abstract fallback excepted) merged with P5Z's verdicts,
  which decide over P5Y's; in pass 2 this run's verdicts decide over both (graph3.merge_verdicts).
"""
import copy
import json
import os

import v4path  # noqa: F401  (first: the import path)
from graph import LABEL, MM, node_kind, read_jsonl, var_parts  # noqa: F401
from graph2 import has_s_answer, load_inputs2
from graph3 import (Graph3, Inputs3, carried_verdicts, merge_verdicts, s_verdict_files, verdicts_path,  # noqa: F401
                    with_carried)

REG_V4 = "engine-x-v4.json"
OWN_PLACES = ("CL:", "UBERON:")
MERGED_PROPERTIES = ("firing_rate",)  # read as `activity` (bridges.ACTIVITY_MEASURES)
MARKER_PROPERTIES = ("expression", "level")
MARKER_PLACES = ("CL:", "UBERON:", "pop:")
AMOUNT_PROPERTIES = ("level", "density", "expression")
AMOUNT_ENTITIES = ("uniprot:", "fam:")
BRIDGES = ("ACTIVITY_MEASURES", "ACTIVITY_MARKER", "AMOUNT_TO_ENTITY")
CARRY_RUNS = ("P5Y", "P5Z")  # P3: P5Z's verdicts carried by stmt_id, over engine v3's carry from P5Y


def registered_markers(reg=None):
    """gene -> uniprot id (engine-x-v4.json bridges.ACTIVITY_MARKER.genes)."""
    reg = reg or json.load(open(os.path.join(MM, "registry", REG_V4), encoding="utf-8"))
    return dict(reg["bridges"]["ACTIVITY_MARKER"]["genes"])


MARKER_GENES = registered_markers()


def proxy_review_path(run="P5V", mm=MM):
    return os.path.join(mm, "runs", run, "proxy-review.json")


def accepted_markers(run="P5V", mm=MM):
    """The uniprot ids of the genes the proxy review accepted, or None when the review has not run."""
    p = proxy_review_path(run, mm)
    if not os.path.exists(p):
        return None
    doc = json.load(open(p, encoding="utf-8"))
    return frozenset(MARKER_GENES[g] for g in doc["entered"])


def activity_of(place):
    return f"var:{place}|{place}|activity"


def measure_read(nid):
    """The id an end is read as under ACTIVITY_MEASURES (unchanged unless var:X|X|firing_rate, X CL: or UBERON:)."""
    vp = var_parts(nid)
    if vp and vp[0] == vp[1] and vp[0].startswith(OWN_PLACES) and vp[2] in MERGED_PROPERTIES:
        return activity_of(vp[0])
    return nid


def read_measures(rec):
    """(record, {side: original id}) with each merged end read as its place's activity node."""
    renamed = {}
    out = rec
    for side in ("subject", "object"):
        nid = str((rec.get(side) or {}).get("id", ""))
        new = measure_read(nid)
        if new != nid:
            if out is rec:
                out = dict(rec)
            out[side] = dict(rec[side], id=new)
            renamed[side] = nid
    return out, renamed


def bridge_of(nid, markers, marker_ids=None):
    """(target, bridge name, place) for the bridge step out of `nid`, or None (module docstring)."""
    vp = var_parts(nid)
    if not vp:
        return None
    ent, place, prop = vp
    marker_ids = frozenset(MARKER_GENES.values()) if marker_ids is None else marker_ids
    if ent in marker_ids:
        if ent in markers and prop in MARKER_PROPERTIES and place.startswith(MARKER_PLACES):
            return activity_of(place), "ACTIVITY_MARKER", place
        return None
    if prop in AMOUNT_PROPERTIES and ent.startswith(AMOUNT_ENTITIES):
        return ent, "AMOUNT_TO_ENTITY", place
    return None


class Inputs4(Inputs3):
    """v3's Inputs3 plus `markers`: the uniprot ids of the marker genes the proxy review accepted (empty: none)."""

    def __init__(self, markers=None, **kw):
        super().__init__(**kw)
        self.markers = frozenset(markers or ())


def with_markers(inp, markers):
    """An Inputs4 from any Inputs3 (the self-test builds its worlds through it)."""
    kw = dict(vars(inp))
    kw.pop("markers", None)
    return Inputs4(markers=markers, **kw)


def with_carried4(inp, carried, carried_s):
    """graph3.with_carried for an Inputs4: the carried verdicts set, the accepted markers kept."""
    markers = getattr(inp, "markers", frozenset())
    base = copy.copy(inp)
    base.__dict__.pop("markers", None)
    return with_markers(with_carried(base, carried, carried_s), markers)


class Graph4(Graph3):
    """v3's Graph3 over the records read under ACTIVITY_MEASURES, plus the bridge steps: `bridges` (node -> list of
    (target, name, place), in target order), `measures_read` (stmt_id -> {side: original id}) and `bridge_counts`
    (name -> bridge steps made, and how many reach a node with an exit)."""

    def __init__(self, inp, pass_no):
        view = copy.copy(inp)
        recs, self.measures_read = [], {}
        for rec in inp.records:
            r, renamed = read_measures(rec)
            if renamed:
                self.measures_read[rec["stmt_id"]] = renamed
            recs.append(r)
        view.records = recs
        super().__init__(view, pass_no)
        self.inp = inp
        markers = getattr(inp, "markers", frozenset())
        nodes = set(self.out)
        for lst in self.out.values():
            nodes.update(e.dst for e in lst)
        self.bridges = {}
        for nid in sorted(nodes):
            b = bridge_of(nid, markers)
            if b is not None:
                self.bridges[nid] = [b]
        self.bridge_counts = {name: {"steps": 0, "to_node_with_exit": 0} for name in BRIDGES[1:]}
        for lst in self.bridges.values():
            for dst, name, _p in lst:
                self.bridge_counts[name]["steps"] += 1
                self.bridge_counts[name]["to_node_with_exit"] += int(bool(self.out.get(dst)) or bool(self.family_steps(dst)))
        self.measures_counts = {"statements": len(self.measures_read),
                                "usable": sum(1 for s in self.measures_read if s in self.usable)}

    def bridge_steps(self, node):
        return self.bridges.get(node, [])

    def original_end(self, edge, side):
        """The id a statement edge's end had before ACTIVITY_MEASURES ("subject" is its source, "object" its target)."""
        sid = edge.stmt_id
        if edge.reverse:
            side = "object" if side == "subject" else "subject"
        orig = self.measures_read.get(sid, {}).get(side)
        if orig is not None:
            return orig
        return edge.src if (side == "subject") != bool(edge.reverse) else edge.dst


# ---------------------------------------------------------------- loading from disk
def carried4(mm=MM):
    """(stmt_id -> final state, stmt_ids with an S answer): v3's carry from P5Y, then P5Z's verdicts deciding over it."""
    carried, carried_s, _ = carried_verdicts(mm, CARRY_RUNS[0])
    vp = verdicts_path(CARRY_RUNS[1], mm)
    if os.path.exists(vp):
        p5z = read_jsonl(vp)
        carried, carried_s = merge_verdicts(carried, carried_s, p5z)
        for v in p5z:
            if v.get("stmt_id"):
                carried[v["stmt_id"]] = v.get("final_state")
                if has_s_answer(v):
                    carried_s.add(v["stmt_id"])
    return carried, carried_s


def load_inputs4(mm=MM, r3="store/r3d", run="P5V", with_verdicts=True, gtopdb=None, markers=None):
    """v3's inputs for this run (its own verdicts in pass 2), the P5Y+P5Z carry, and the accepted marker genes."""
    inp = load_inputs2(mm, r3=r3, run=run, with_verdicts=with_verdicts, s_verdicts=s_verdict_files(r3, mm), gtopdb=gtopdb)
    carried, carried_s = carried4(mm)
    if with_verdicts and os.path.exists(verdicts_path(run, mm)):
        carried, carried_s = merge_verdicts(carried, carried_s, read_jsonl(verdicts_path(run, mm)))
    base = with_carried(inp, carried, carried_s)  # an Inputs3 (graph3.with_carried)
    if markers is None:
        markers = accepted_markers(run, mm) or frozenset()
    return with_markers(base, markers)


__all__ = ["BRIDGES", "CARRY_RUNS", "Graph4", "Inputs4", "MARKER_GENES", "accepted_markers", "activity_of", "bridge_of",
           "carried4", "load_inputs4", "measure_read", "read_measures", "with_carried4", "with_markers"]
