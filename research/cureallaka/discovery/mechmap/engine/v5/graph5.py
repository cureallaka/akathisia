"""P5u engine v5: the graph (HANDOFF-2026-10-08e P2, P3; registry/engine-x-v5.json `changes`, `inputs`). Deterministic
and offline: no network call, no model call. Builds on engine v4's graph4.py (and through it v3's, v2's and v1's),
imported unchanged; only what engine-x-v5 changes is new here.

- BARE_AS_ACTIVITY (changes.bare_as_activity): a bare CL: or UBERON: node, as subject or object of any statement except
  FORMS_COMPLEX and EXPRESSED_IN (association context, engine v3), is read as var:<X>|<X>|activity: L3 for CL, L4 for
  UBERON. This replaces engine v2's list of relations (v2's read_bare then finds nothing left to read).
- POPULATION_IN_REGION (changes.population_in_region): var:<CL>|<UBERON>|activity or |firing_rate is read as
  var:<CL>|<CL>|activity, the population's activity node; the region is kept as the step's context.
- The place rule treats the population as the place (logged interpretation I5-1): in a statement that is not a place-
  change relation (levels.PLACE_CHANGE_RELATIONS, whose place rule v1 already relaxes), whose ends this file reads to
  exactly one population and whose context states no cell population or that same one, the place rule takes it as the
  step's place, and a path placed at the statement's region (its context region, else the variable's region) enters
  the population without a change of place (search5.place_after5). The statement's context is not changed: the region
  stays the step's context place (v1's ctx_place), which v4's AMOUNT_TO_ENTITY binding reads. `place_set` keeps each
  such statement's population and region.
- The store record is never changed; the read copy is what the graph uses. `activity_read` keeps, per stmt_id and side,
  the original end and the rule; ACTIVITY_MEASURES (v4) still flags only a merge of firing_rate into activity at a
  junction, and a v5 reading is no bridge (it never makes a path BRIDGED); paths list their readings (search5.py).
- SUFFICIENCY and NECESSITY (inputs.flags): the readout-relation flag of a statement (r3-slice-v4 readout_relations),
  read from the record's flags wherever the store puts them (sn_flag); every path through one is flagged.
- Carried verdicts (P3): engine v4's carry (P5Y, then P5Z) with P5V's verdicts deciding over both; in pass 2 this run's
  verdicts decide over all three (graph3.merge_verdicts). Marker genes: those P5V's proxy review accepted (engine-x-v5
  keeps engine-x-v4's bridges; there is no new review).
"""
import collections
import copy
import os

import v5path  # noqa: F401  (first: the import path)
from graph import LABEL, MM, read_jsonl, var_parts  # noqa: F401
from graph2 import has_s_answer, load_inputs2
from graph3 import ASSOCIATION, S_VERDICTS3, merge_verdicts, verdicts_path, with_carried
from graph4 import CARRY_RUNS, Graph4, accepted_markers, activity_of, carried4, with_markers
from levels import PLACE_CHANGE_RELATIONS

REG_V5 = "engine-x-v5.json"
BARE = ("CL:", "UBERON:")
POP_PROPERTIES = ("activity", "firing_rate")
READINGS = ("BARE_AS_ACTIVITY", "POPULATION_IN_REGION")
SN_FLAGS = ("NECESSITY", "SUFFICIENCY")
SN_RELATIONS = {"NECESSARY_FOR": "NECESSITY", "SUFFICIENT_FOR": "SUFFICIENCY"}
CARRY_RUNS5 = CARRY_RUNS + ("P5V",)  # P3: P5V's verdicts carried by stmt_id, over engine v4's carry from P5Y and P5Z
MARKER_RUN = "P5V"
# The R3 judging verdicts whose S answers flag CLEARED_J1_S, per R3 store: store r3d's (engine v3), and for store r3e
# also P3e's; files that do not exist are skipped (graph3.s_verdict_files). P3E_S_VERDICTS decide for every statement
# whose gate.jsonl source is P3e's (a new or re-rendered statement): an older S answer never flags it (load_inputs5).
P3E_S_VERDICTS = ("runs/P3E/r3-judging/verdicts.jsonl",)  # P3e brief P6: new and re-rendered statements alike
S_VERDICTS5 = dict(S_VERDICTS3, **{"store/r3e": S_VERDICTS3["store/r3d"]})


def read_end(nid):
    """(id read, rule, region) for one statement end: rule None when the end is not read (module docstring)."""
    if nid.startswith(BARE):
        return activity_of(nid), "BARE_AS_ACTIVITY", None
    vp = var_parts(nid)
    if vp and vp[0].startswith("CL:") and vp[1].startswith("UBERON:") and vp[2] in POP_PROPERTIES:
        return activity_of(vp[0]), "POPULATION_IN_REGION", vp[1]
    return nid, None, None


def read_activity(rec):
    """(record, {side: {"from", "rule", "region"}}, place set or None) under BARE_AS_ACTIVITY and POPULATION_IN_REGION;
    the place set ({"population", "region"}, I5-1) when the population is the step's place. FORMS_COMPLEX and
    EXPRESSED_IN records are returned unchanged; the context is never changed."""
    if rec.get("relation") in ASSOCIATION:
        return rec, {}, None
    read, out = {}, rec
    for side in ("subject", "object"):
        nid = str((rec.get(side) or {}).get("id", ""))
        new, rule, region = read_end(nid)
        if rule is None:
            continue
        if out is rec:
            out = dict(rec)
        out[side] = dict(rec[side], id=new)
        read[side] = {"from": nid, "rule": rule, "region": region}
    if not read or rec.get("relation") in PLACE_CHANGE_RELATIONS:
        return out, read, None
    pops = sorted({var_parts(out[s]["id"])[0] for s in read if out[s]["id"].startswith("var:CL:")})
    ctx = rec.get("context") or {}
    if len(pops) != 1 or ctx.get("cell_population") not in (None, pops[0]):
        return out, read, None
    regions = sorted({r["region"] for r in read.values() if r["region"]})
    region = ctx.get("region") or (regions[0] if len(regions) == 1 else None)
    return out, read, {"population": pops[0], "region": region}


def sn_flag(rec):
    """SUFFICIENCY, NECESSITY or None: the readout-relation flag of a statement, wherever the store records it (a flags
    list at the top level, under labels or under derivation, or the readout relation itself)."""
    found = set()
    for holder in (rec, rec.get("labels") or {}, rec.get("derivation") or {}):
        for key in ("flags", "readout_flags"):
            v = holder.get(key)
            for f in ([v] if isinstance(v, str) else (v or ())):
                if f in SN_FLAGS:
                    found.add(f)
        for key in ("readout_flag", "flag"):
            if holder.get(key) in SN_FLAGS:
                found.add(holder[key])
        for key in ("readout_relation", "behaviour_relation"):
            if holder.get(key) in SN_RELATIONS:
                found.add(SN_RELATIONS[holder[key]])
    return "+".join(sorted(found)) or None


class Graph5(Graph4):
    """v4's Graph4 over the records read under engine-x-v5, plus `activity_read` (stmt_id -> {side: reading}),
    `place_set` (stmt_id -> {"population", "region"}), `read_counts` ("<rule>|<side>|<admission>" over usable and
    counter statements), `sn` (stmt_id -> SUFFICIENCY | NECESSITY for every usable statement carrying one) and
    `sn_counts` ("<flag>|<admission>")."""

    def __init__(self, inp, pass_no):
        view = copy.copy(inp)
        recs, self.activity_read, self.place_set = [], {}, {}
        for rec in inp.records:
            r, read, place = read_activity(rec)
            if read:
                self.activity_read[rec["stmt_id"]] = read
            if place:
                self.place_set[rec["stmt_id"]] = place
            recs.append(r)
        view.records = recs
        super().__init__(view, pass_no)
        self.inp = inp
        self.read_counts = collections.Counter()
        for sid, read in self.activity_read.items():
            adm = self.admission.get(sid) or ("COUNTER" if sid in self.counter_records else None)
            if adm is None:
                continue
            for side, rd in read.items():
                self.read_counts[f"{rd['rule']}|{side}|{adm}"] += 1
        self.sn = {sid: f for sid, rec in self.usable.items() if (f := sn_flag(rec))}
        self.sn_counts = collections.Counter(f"{f}|{self.admission[s]}" for s, f in self.sn.items())


# ---------------------------------------------------------------- loading from disk
def carried5(mm=MM):
    """(stmt_id -> final state, stmt_ids with an S answer): engine v4's carry from P5Y and P5Z, then P5V's verdicts
    deciding over it (as v4 lays P5Z's over P5Y's)."""
    carried, carried_s = carried4(mm)
    vp = verdicts_path(CARRY_RUNS5[-1], mm)
    if os.path.exists(vp):
        p5v = read_jsonl(vp)
        carried, carried_s = merge_verdicts(carried, carried_s, p5v)
        for v in p5v:
            if v.get("stmt_id"):
                carried[v["stmt_id"]] = v.get("final_state")
                if has_s_answer(v):
                    carried_s.add(v["stmt_id"])
    return carried, carried_s


def s_verdict_files5(r3, mm=MM):
    """The S_VERDICTS5 files that exist."""
    return tuple(p for p in S_VERDICTS5.get(r3, ()) if os.path.exists(os.path.join(mm, p)))


def p3e_s_files(r3, mm=MM):
    return tuple(p for p in P3E_S_VERDICTS if r3 == "store/r3e" and os.path.exists(os.path.join(mm, p)))


def is_p3e(source):
    return str(source or "").startswith("P3E")


def load_inputs5(mm=MM, r3="store/r3e", run="P5U", with_verdicts=True, gtopdb=None, markers=None):
    """v4's inputs for this run (its own verdicts in pass 2) with the P5Y+P5Z+P5V carry and P5V's accepted marker
    genes. For store r3e the S answers of a statement P3e judged (gate.jsonl source P3E...) come from P3e's verdicts
    and its gate source only; every other statement's as store r3d's (S_VERDICTS3)."""
    inp = load_inputs2(mm, r3=r3, run=run, with_verdicts=with_verdicts, s_verdicts=s_verdict_files5(r3, mm), gtopdb=gtopdb)
    if r3 == "store/r3e":
        own = set()
        for p in p3e_s_files(r3, mm):
            own |= {v["stmt_id"] for v in read_jsonl(os.path.join(mm, p)) if v.get("stmt_id") and has_s_answer(v)}
        inp.s_answered = {s for s in inp.s_answered if not is_p3e(inp.r3_source.get(s))} | \
                         {s for s in own if is_p3e(inp.r3_source.get(s))}
    carried, carried_s = carried5(mm)
    if with_verdicts and os.path.exists(verdicts_path(run, mm)):
        carried, carried_s = merge_verdicts(carried, carried_s, read_jsonl(verdicts_path(run, mm)))
    base = with_carried(inp, carried, carried_s)
    if markers is None:
        markers = accepted_markers(MARKER_RUN, mm) or frozenset()
    return with_markers(base, markers)


__all__ = ["CARRY_RUNS5", "Graph5", "MARKER_RUN", "P3E_S_VERDICTS", "READINGS", "SN_FLAGS", "S_VERDICTS5", "carried5",
           "load_inputs5", "p3e_s_files", "read_activity", "read_end", "s_verdict_files5", "sn_flag"]
