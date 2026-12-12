"""P5z engine v3: the graph (HANDOFF-2026-10-08b P2, P3; registry/engine-x-v3.json `inputs`, `changes`). Deterministic
and offline: no network call, no model call. Builds on engine v2's graph2.py and engine v1's graph.py, imported
unchanged; only what engine-x-v3 changes is new here.

- FORMS_COMPLEX and EXPRESSED_IN statements are never edges (changes.association_steps). Those that are admitted
  (TRAVERSE or CLEARED) are association context: a path lists every one joining two of its nodes. An EXPRESSED_IN
  statement names a bare place (CL:, UBERON:), which v2 excludes as UNLEVELLED_NODE; for context only, its admission is
  decided with that place read as a node, and the place joins a var: node whose place it is.
- BINDS statements stay in the graph (start bases read them, as v2) but the search steps along one only from a start
  drug to a target its basis names (search3.py, changes.binds). Admitted BINDS statements are context too: a path lists
  every one joining two of its nodes that it does not use as a step.
- MULTI_READOUT statements (r3-readouts-v4.json multi_construct): a store copy of one finding read as one of several
  constructs, its stmt_id the parent's with a `:c<n>` suffix. They are used, flagged, and counted once per parent where
  convergence counts (inputs.multi_readout).
- On-demand verdicts (P3): P5Y's are carried over by stmt_id, except R2 statements P5Y judged under the title-and-
  abstract fallback (text slot kind 3), which are judged again only if pass 1 queues them. A carried verdict applies in
  both passes (pass 1 never reads this run's verdicts, so --check rebuilds the same queue after T4): CLEARED is
  CLEARED, any other final state is GATED_NOT_CLEARED. This run's verdicts are read in pass 2 and decide over a carried
  one. The clearance flag reads S answers from both.
- The R3 store's own S answers (CLEARED_J1_S) come from the gate.jsonl source and from the R3 judging verdicts of the
  runs that judged its statements (S_VERDICTS3).
"""
import collections
import os
import re

import v3path  # noqa: F401  (first: the import path, and engine v2's run and report under their own names)
from graph import EXCLUSION_REASONS, LABEL, MM, edges_of, node_kind, node_place, read_jsonl, route_name  # noqa: F401
from graph2 import (Graph2, Inputs2, activity_var, classify2, clearance_flag, counter_row, has_s_answer,  # noqa: F401
                    load_inputs2, quarantine_path, read_bare, verdicts_path)

ASSOCIATION = frozenset({"FORMS_COMPLEX", "EXPRESSED_IN"})
CONTEXT_RELATIONS = ("BINDS", "EXPRESSED_IN", "FORMS_COMPLEX")
CONTEXT_ADMISSIONS = frozenset({"TRAVERSE", "CLEARED"})
PLACE_ENDS = ("CL:", "UBERON:", "pop:")
MULTI_SUFFIX = re.compile(r":c\d+$")
CARRY_FROM = "P5Y"
# The R3 judging verdicts whose S answers flag CLEARED_J1_S, per R3 store (P3: runs/P3B/, runs/P3C/, runs/P3D/).
S_VERDICTS3 = {
    "store/r3b": ("runs/P3B/r3-judging/verdicts.jsonl",),
    "store/r3d": ("runs/P3B/r3-judging/verdicts.jsonl", "runs/P3C/r3-judging/verdicts.jsonl",
                  "runs/P3C/r3-twelve/verdicts.jsonl", "runs/P3D/r3-judging/verdicts.jsonl"),
}


def parent_id(sid):
    """The parent stmt_id of a MULTI_READOUT copy (its `:c<n>` suffix removed); any other id unchanged."""
    return MULTI_SUFFIX.sub("", sid)


def is_multi(rec):
    """A MULTI_READOUT statement: flagged MULTI_READOUT by the store, or a `:c<n>` copy."""
    flags = rec.get("flags") or ()
    labels = rec.get("labels") or {}
    return (bool(MULTI_SUFFIX.search(rec["stmt_id"])) or "MULTI_READOUT" in flags
            or labels.get("multi_readout") is True or "MULTI_READOUT" in (labels.get("flags") or ()))


def place_read(rec):
    """An EXPRESSED_IN record with its bare place ends read as nodes (for its context admission only)."""
    out = dict(rec)
    for s in ("subject", "object"):
        nid = str((rec.get(s) or {}).get("id", ""))
        if nid.startswith(PLACE_ENDS):
            out[s] = dict(rec[s], id=activity_var(nid))
    return out


class Inputs3(Inputs2):
    """v2's Inputs2 plus the carried-over verdicts: `carried` stmt_id -> final state (P5Y's, fallback R2 excluded).
    `p5x_cleared` (v1's name, read by v1's classify in pass 2) holds the carried CLEARED set plus this run's."""

    def __init__(self, carried=None, **kw):
        super().__init__(**kw)
        self.carried = dict(carried or {})


def classify3(rec, inp, pass_no):
    """v2's classify2, with a carried verdict deciding a GATED statement in pass 1."""
    adm, reason, base = classify2(rec, inp, pass_no)
    if pass_no == 1 and adm == "GATED" and rec["stmt_id"] in inp.carried:
        if inp.carried[rec["stmt_id"]] == "CLEARED":
            return "CLEARED", None, "CLEARED"
        return None, "GATED_NOT_CLEARED", None
    return adm, reason, base


def context_row(rec, flag):
    return {"stmt_id": rec["stmt_id"], "relation": rec["relation"], "subject": rec["subject"]["id"],
            "object": rec["object"]["id"], "flag": flag, "pmid": (rec.get("evidence") or {}).get("pmid")}


def node_keys(nid):
    """The statement ends a path node joins: its own id, and for a var: node its place."""
    keys = {nid}
    place = node_place(nid)
    if place and place.startswith(PLACE_ENDS):
        keys.add(place)
    return keys


class Graph3(Graph2):
    """v2's Graph2 built with classify3; association statements are context, never edges; adds `context` (rows by
    stmt_id), `context_counts` ("<relation>|<admission>" for every usable association statement, context or not) and
    `multi` (the MULTI_READOUT stmt_ids among the usable statements)."""

    def __init__(self, inp, pass_no):  # v2's constructor is not called: it classifies with v2's rules
        self.pass_no = pass_no
        self.inp = inp
        self.excluded = {r: 0 for r in EXCLUSION_REASONS}
        self.admission_counts = {}
        self.usable, self.admission, self.flag = {}, {}, {}
        self.counter, self.counter_records = {}, {}
        self.bare_read = collections.Counter()
        self.context, self.context_counts = {}, collections.Counter()
        out = {}
        for rec0 in inp.records:
            rec, sides = read_bare(rec0)
            rel = rec.get("relation")
            if rel == "EXPRESSED_IN":
                adm, reason, base = classify3(place_read(rec), inp, pass_no)
            else:
                adm, reason, base = classify3(rec, inp, pass_no)
            if adm is None:
                self.excluded[reason] += 1
                continue
            sid = rec["stmt_id"]
            if rel in ASSOCIATION and adm != "COUNTER":
                self.context_counts[f"{rel}|{adm}"] += 1
                if adm in CONTEXT_ADMISSIONS:
                    self.flag[sid] = clearance_flag(rec, base, inp)
                    self.context[sid] = context_row(rec, self.flag[sid])
                continue
            self.admission_counts[adm] = self.admission_counts.get(adm, 0) + 1
            if sides:
                self.bare_read[adm + "|" + "+".join(sides)] += 1
            self.flag[sid] = clearance_flag(rec, base, inp)
            if adm == "COUNTER":
                self.counter_records[sid] = rec
                for e in edges_of(rec, base):
                    self.counter.setdefault((e.src, e.dst), []).append(counter_row(rec, self.flag[sid]))
                continue
            self.usable[sid] = rec
            self.admission[sid] = adm
            if rel == "BINDS" and adm in CONTEXT_ADMISSIONS:
                self.context[sid] = context_row(rec, self.flag[sid])
            for e in edges_of(rec, adm):
                out.setdefault(e.src, []).append(e)
        for lst in out.values():
            lst.sort(key=lambda e: e.key())
        for lst in self.counter.values():
            lst.sort(key=lambda r: r["stmt_id"])
        self.out = out
        self.multi = frozenset(s for s, r in self.usable.items() if is_multi(r))
        self.ctx_by_end = {}
        for sid in sorted(self.context):
            row = self.context[sid]
            for end in {row["subject"], row["object"]}:
                self.ctx_by_end.setdefault(end, []).append(row)
        members, parents = {}, {}
        for eid, ent in inp.entities.items():
            if node_kind(eid) in ("FAMILY", "COMPLEX") and ent.get("members"):
                members[eid] = sorted(set(ent["members"]))
                for m in members[eid]:
                    parents.setdefault(m, set()).add(eid)
        self.members = members
        self.parents = {k: sorted(v) for k, v in parents.items()}

    def context_of(self, nodes, step_stmt_ids=()):
        """The context rows joining two distinct nodes of a path (changes.association_steps), minus its own steps."""
        where = collections.defaultdict(set)  # statement end -> indexes of the path nodes it joins
        for i, n in enumerate(nodes):
            for k in node_keys(n):
                where[k].add(i)
        seen, out = set(), []
        for k in sorted(where):
            for row in self.ctx_by_end.get(k, ()):
                sid = row["stmt_id"]
                if sid in seen or sid in step_stmt_ids:
                    continue
                a, b = where.get(row["subject"], set()), where.get(row["object"], set())
                if a and b and any(i != j for i in a for j in b):
                    seen.add(sid)
                    out.append(dict(row))
        return sorted(out, key=lambda r: r["stmt_id"])


# ---------------------------------------------------------------- loading from disk
def carried_verdicts(mm=MM, run=CARRY_FROM):
    """(stmt_id -> final state, stmt_ids with an S answer, stmt_ids not carried) from runs/<run>/judging/: every
    verdict except an R2 statement whose item's text slot was kind 3 (the title-and-abstract fallback)."""
    base = os.path.join(mm, "runs", run, "judging")
    vp, ip = os.path.join(base, "verdicts.jsonl"), os.path.join(base, "items.jsonl")
    if not os.path.exists(vp):
        return {}, set(), set()
    kind = {r["stmt_id"]: (r.get("route"), r.get("text_slot_kind")) for r in read_jsonl(ip)} if os.path.exists(ip) else {}
    carried, s_ans, dropped = {}, set(), set()
    for v in read_jsonl(vp):
        sid = v.get("stmt_id")
        if not sid:
            continue
        route, k = kind.get(sid, (v.get("route"), None))
        if route == "R2" and k == 3:
            dropped.add(sid)
            continue
        carried[sid] = v.get("final_state")
        if has_s_answer(v):
            s_ans.add(sid)
    return carried, s_ans, dropped


def merge_verdicts(carried, carried_s, run_verdicts):
    """(stmt_id -> final state, stmt_ids with an S answer) after this run's verdicts: a stmt_id this run judged is no
    longer carried (its own verdict decides, through `p5x_cleared` and `ondemand_s`)."""
    carried, carried_s = dict(carried), set(carried_s)
    for v in run_verdicts:
        carried.pop(v.get("stmt_id"), None)
        carried_s.discard(v.get("stmt_id"))
    return carried, carried_s


def load_inputs3(mm=MM, r3="store/r3d", run="P5Z", with_verdicts=True, gtopdb=None, carry_from=CARRY_FROM):
    inp = load_inputs2(mm, r3=r3, run=run, with_verdicts=with_verdicts, s_verdicts=s_verdict_files(r3, mm), gtopdb=gtopdb)
    carried, carried_s, _ = carried_verdicts(mm, carry_from)
    if with_verdicts and os.path.exists(verdicts_path(run, mm)):
        carried, carried_s = merge_verdicts(carried, carried_s, read_jsonl(verdicts_path(run, mm)))
    return with_carried(inp, carried, carried_s)


def with_carried(inp, carried, carried_s):
    """An Inputs3 from v2's inputs and the carried verdicts (the self-test builds its worlds through it)."""
    kw = dict(vars(inp))
    kw.pop("carried", None)
    kw["p5x_cleared"] = set(inp.p5x_cleared) | {s for s, f in carried.items() if f == "CLEARED"}
    kw["ondemand_s"] = set(inp.ondemand_s) | {s for s in carried_s if carried.get(s) == "CLEARED"}
    return Inputs3(carried=carried, **kw)


def s_verdict_files(r3, mm=MM):
    """The S_VERDICTS3 files that exist (a later run's file may not yet)."""
    return tuple(p for p in S_VERDICTS3.get(r3, ()) if os.path.exists(os.path.join(mm, p)))


__all__ = ["ASSOCIATION", "CARRY_FROM", "CONTEXT_RELATIONS", "Graph3", "Inputs3", "LABEL", "MM", "S_VERDICTS3",
           "carried_verdicts", "classify3", "is_multi", "load_inputs3", "merge_verdicts", "with_carried", "node_keys", "parent_id", "place_read",
           "quarantine_path", "s_verdict_files", "verdicts_path"]
