"""P5y engine v2: the graph (HANDOFF-2026-10-07 P2; registry/engine-x-v2.json `inputs`, `changes.bare_nodes`,
`changes.null_results`). Deterministic and offline: no network call, no model call. Builds on engine v1's graph.py,
imported unchanged; only what engine-x-v2 changes is new here.

- The R3 store is an argument (store/r3b for P5Y); store v3 is read as in v1.
- A bare CL: or UBERON: node is read as its own activity, var:<id>|<id>|activity (P5X-D2), as the subject of an
  EXCITES, INHIBITS_FIRING or RELEASES statement and at both ends of a PROJECTS_TO statement. Any other statement that
  touches a bare node stays UNLEVELLED_NODE. The store record is never changed; the read copy is what the engine uses.
- A statement whose polarity is not SUPPORTS is never an edge. One that would otherwise be admitted (TRAVERSE, or
  CLEARED) is loaded as counter-evidence, listed beside every path step between the same two nodes; any other is
  excluded as POLARITY (v1's reason order: SIDE_C, CLAIM_TYPE, VERIFICATION and RETIRED_SIGNOR_ACTIVE_FORM come first).
- Every statement carries a clearance flag (engine-x-v2 inputs.clearance_flag): TRAVERSE; CLEARED_J1_S for an R3
  statement cleared with seat S in J2's place (gate.jsonl source ending in _S, such as P3B_S, or an S answer in the
  store's judging verdicts) or an on-demand clearance with an S answer; CLEARED_J1_J2 for any other clearance; GATED in
  pass 1 for a statement not yet judged.
- Pass 2 reads this run's on-demand verdicts (runs/<RUN>/judging/verdicts.jsonl, final_state CLEARED); pass 1 never
  reads them, so --check rebuilds the same queue after T4. (v1's attribute name `p5x_cleared` holds that set.)
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.normpath(os.path.join(HERE, ".."))
for _p in (ENGINE, HERE):  # v2's directory first, then engine v1's modules (imported unchanged); no v2 name clashes
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
from graph import (EXCLUSION_REASONS, LABEL, MM, Graph, Inputs, classify, edges_of, load_registry,  # noqa: E402
                   node_kind, read_jsonl, route_name)

BARE_PREFIXES = ("CL:", "UBERON:")
BARE_SUBJECT_RELATIONS = frozenset({"EXCITES", "INHIBITS_FIRING", "RELEASES"})
PRE_POLARITY = frozenset({"SIDE_C", "CLAIM_TYPE", "VERIFICATION", "RETIRED_SIGNOR_ACTIVE_FORM"})
FLAGS = ("TRAVERSE", "CLEARED_J1_J2", "CLEARED_J1_S", "GATED")
# the store's own judging verdicts whose S answers flag CLEARED_J1_S (engine-x-v2 inputs.clearance_flag)
S_VERDICTS = {"store/r3b": ("runs/P3B/r3-judging/verdicts.jsonl",)}


def activity_var(nid):
    return f"var:{nid}|{nid}|activity"


def read_bare(rec):
    """(record, sides read): the record with its bare CL:/UBERON: ends read as their own activity (P5X-D2)."""
    rel = rec.get("relation")
    sides = (("subject",) if rel in BARE_SUBJECT_RELATIONS else ()) + (("subject", "object") if rel == "PROJECTS_TO" else ())
    read = tuple(s for s in sides if str((rec.get(s) or {}).get("id", "")).startswith(BARE_PREFIXES))
    if not read:
        return rec, ()
    out = dict(rec)
    for s in read:
        out[s] = dict(rec[s], id=activity_var(rec[s]["id"]))
    return out, read


def classify2(rec, inp, pass_no):
    """(admission, reason, base): admission TRAVERSE | CLEARED | GATED | COUNTER for a usable statement, else None with
    the exclusion reason; base is the admission a COUNTER statement would have had (it sets the flag)."""
    if rec.get("polarity") == "SUPPORTS":
        adm, reason = classify(rec, inp, pass_no)
        return adm, reason, adm
    adm, reason = classify(dict(rec, polarity="SUPPORTS"), inp, pass_no)
    if reason in PRE_POLARITY:
        return None, reason, None
    if adm in ("TRAVERSE", "CLEARED"):
        return "COUNTER", None, adm
    return None, "POLARITY", None


def clearance_flag(rec, base, inp):
    if base in ("TRAVERSE", "GATED"):
        return base
    sid = rec["stmt_id"]
    if route_name(rec) == "R3":
        with_s = str(inp.r3_source.get(sid) or "").endswith("_S") or sid in inp.s_answered
    else:
        with_s = sid in inp.ondemand_s
    return "CLEARED_J1_S" if with_s else "CLEARED_J1_J2"


class Inputs2(Inputs):
    """v1's Inputs plus the gate sources, the S answers and the start sources. `p5x_cleared` (v1's name, read by v1's
    classify) holds this run's on-demand CLEARED set."""

    def __init__(self, r3_source=None, s_answered=None, ondemand_s=None, gtopdb=None, r3="store/r3b", **kw):
        super().__init__(**kw)
        self.r3_source = r3_source or {}        # stmt_id -> gate.jsonl source (P3A, P3B, P3B_S ...)
        self.s_answered = set(s_answered or ())  # R3 stmt_ids with an S answer in the store's judging verdicts
        self.ondemand_s = set(ondemand_s or ())  # stmt_ids whose on-demand verdict has an S answer
        self.gtopdb = gtopdb                     # starts.load_gtopdb() result, or None
        self.r3 = r3


def counter_row(rec, flag):
    return {"stmt_id": rec["stmt_id"], "polarity": rec.get("polarity"), "relation": rec["relation"],
            "state": (rec.get("system_state") or {}).get("state"), "flag": flag, "pmid": (rec.get("evidence") or {}).get("pmid")}


class Graph2(Graph):
    """v1's Graph (edges in stmt_id order, family membership) built with the v2 classification; adds `flag`
    (stmt_id -> clearance flag), `counter` ((src, dst) -> counter-evidence rows) and the bare-node reading counts."""

    def __init__(self, inp, pass_no):  # v1's constructor is not called: its loop classifies with v1's rules
        self.pass_no = pass_no
        self.inp = inp
        self.excluded = {r: 0 for r in EXCLUSION_REASONS}
        self.admission_counts = {}
        self.usable, self.admission, self.flag = {}, {}, {}
        self.counter, self.counter_records = {}, {}
        self.bare_read = collections.Counter()  # "<admission>|<sides>" -> statements read with a bare node
        out = {}
        for rec0 in inp.records:
            rec, sides = read_bare(rec0)
            adm, reason, base = classify2(rec, inp, pass_no)
            if adm is None:
                self.excluded[reason] += 1
                continue
            sid = rec["stmt_id"]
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
            for e in edges_of(rec, adm):
                out.setdefault(e.src, []).append(e)
        for lst in out.values():
            lst.sort(key=lambda e: e.key())
        for lst in self.counter.values():
            lst.sort(key=lambda r: r["stmt_id"])
        self.out = out
        members, parents = {}, {}
        for eid, ent in inp.entities.items():
            if node_kind(eid) in ("FAMILY", "COMPLEX") and ent.get("members"):
                members[eid] = sorted(set(ent["members"]))
                for m in members[eid]:
                    parents.setdefault(m, set()).add(eid)
        self.members = members
        self.parents = {k: sorted(v) for k, v in parents.items()}

    def drug_ids(self):
        """chembl: ids at either end of a usable statement."""
        return sorted({end for rec in self.usable.values() for end in (rec["subject"]["id"], rec["object"]["id"])
                       if node_kind(end) == "DRUG"})


# ---------------------------------------------------------------- loading from disk
def has_s_answer(v):
    return isinstance(v.get("s"), dict) and bool(v["s"].get("verdict"))


def verdicts_path(run, mm=MM):
    return os.path.join(mm, "runs", run, "judging", "verdicts.jsonl")


def quarantine_path(r3, mm=MM):
    return os.path.join(mm, "work", "store-" + os.path.basename(r3.rstrip("/")), "quarantine.jsonl")


def load_inputs2(mm=MM, r3="store/r3b", run="P5Y", with_verdicts=True, s_verdicts=None, gtopdb=None):
    reg = os.path.join(mm, "registry")
    routes = load_registry("routes-v4.json", reg)
    gate_rows = read_jsonl(os.path.join(mm, r3, "gate.jsonl"))
    s_answered = set()
    for p in (S_VERDICTS.get(r3, ()) if s_verdicts is None else s_verdicts):
        s_answered |= {v["stmt_id"] for v in read_jsonl(os.path.join(mm, p)) if v.get("stmt_id") and has_s_answer(v)}
    cleared, ondemand_s = set(), set()
    vp = verdicts_path(run, mm)
    if with_verdicts and os.path.exists(vp):
        for v in read_jsonl(vp):
            if v.get("final_state") == "CLEARED" and v.get("stmt_id"):
                cleared.add(v["stmt_id"])
                if has_s_answer(v):
                    ondemand_s.add(v["stmt_id"])
    ents = {}
    for p in (os.path.join(mm, "store", "v3", "entities.jsonl"), os.path.join(mm, r3, "entities.jsonl")):
        for e in read_jsonl(p):
            ents.setdefault(e["id"], e)
    drugs = json.load(open(os.path.join(mm, "runs", "P0", "engagement", "drugs.json"), encoding="utf-8"))["drugs"]
    return Inputs2(
        vocab=load_registry("vocab-v3.json", reg), route_states={r["route"]: r["state"] for r in routes["routes"]},
        r2_admitted={r["stmt_id"] for r in read_jsonl(os.path.join(mm, "store", "v2", "admission.jsonl")) if r.get("admitted")},
        r3_gate={r["stmt_id"]: r["outcome"] for r in gate_rows}, p5x_cleared=cleared,
        records=read_jsonl(os.path.join(mm, "store", "v3", "statements-b.jsonl.gz")) + read_jsonl(os.path.join(mm, r3, "statements-b.jsonl")),
        entities=ents, a_seeds=sorted({"chembl:" + d["chembl"] for d in drugs}), bridge=load_registry("bridge-v1.json", reg),
        r3_source={r["stmt_id"]: r.get("source") for r in gate_rows}, s_answered=s_answered, ondemand_s=ondemand_s,
        gtopdb=gtopdb, r3=r3)


__all__ = ["LABEL", "MM", "FLAGS", "Graph2", "Inputs2", "activity_var", "classify2", "clearance_flag", "load_inputs2",
           "quarantine_path", "read_bare", "verdicts_path"]
