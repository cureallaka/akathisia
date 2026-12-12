"""P5p validation layer: gates G1-G11 as queries, calibration, the shortlist, bridge stability and the stop line
(validation-v1.json `gates`, `shortlist`, `stop_line`; SPEC Appendix C, §8 V-F; thresholds-v1.json shortlist).
Presence only, never order; verdicts PASS, FAIL or UNASSESSABLE (G8: PRESENT, ABSENT or UNASSESSABLE). Offline.

Readings (conservative where the file leaves a choice, logged I9-n):
- A "path through the candidate to a construct" is a witness (vstat.py) to a construct of the mapping set's C-terms.
- G1: the CONTROL_TREAT starts in ACUTE of CHEBI:48873 members; FAIL when one has a net -1 witness through the
  candidate to a construct of the set; PASS when one has a SIGNED path to a construct of the set and none fails; else
  UNASSESSABLE (I9-13: "some construct" read as a construct of the mapping set).
- G3: drug present = ACUTE; drug absent = EARLY_WITHDRAWAL or LATE_WITHDRAWAL; support from CAUSE drugs' starts.
- G4: the node sets, constructs and starts excluded, of the CAUSE exemplar paths (one shortest per drug) to the
  subjective and the objective C-term's constructs (I9-14).
- G5: two trigger classes witnessed by two distinct drugs (vstat.two_class_breadth, I9-9; an OTHER class never counts,
  validation-amendment-1 other_classes); FAIL when E_cause > 0 without that; UNASSESSABLE when E_cause = 0.
- G6: per CAUSE drug its shortest ACUTE exemplar; PASS when one has at least one stated onset and every stated onset at
  WEEKS or faster; FAIL when every one has a MONTHS_PLUS onset; else UNASSESSABLE (I9-15).
- G7: listed only (adaptation statements, ADAPTS_UP or ADAPTS_DOWN or a start's adaptation, on the withdrawal-state
  CAUSE exemplars, with reversal MONTHS_PLUS, IRREVERSIBLE_REPORTED or UNKNOWN).
- G8: a walk of at most 4 steps (statement or family steps, no other rule) from an iron node to the candidate or back.
- G10, G11: PASS when some CAUSE start has a SIGNED witness to the endpoint that avoids the candidate (a known witness,
  else engine v8's search with the candidate removed); FAIL when none; UNASSESSABLE when no CAUSE start reaches it.
- Calibration: per TREAT drug and set, REACHED (a net -1 path to a construct of the set), NOT_REACHED or NO_START.
- Shortlist per set: two-class breadth; E_cause p_upper <= 0.05 under N1 and under N2; E_neg <= 0; no FAIL in G1-G6,
  G8-G11. Bridge-stable: shortlisted under ALL_M1 and, for every C-term whose M1 construct it reaches with E_cause
  support, under one of that C-term's alternatives; one set only: BRIDGE_DEPENDENT; else NOT_BRIDGE_STABLE.
- Stop line: (1) V-B fails; (2) no bridge-stable candidate meets breadth, N1 and N2 (gates and E_neg ignored); (3)
  every candidate meeting N1 and N2 in some set fails a gate other than G7 in it (none meeting them: VACUOUS, not held).
"""
import collections

import val1path  # noqa: F401  (first: the import path)
import vstat as V

GATES = ("G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10", "G11")
NO_FAIL = ("G1", "G2", "G3", "G4", "G5", "G6", "G8", "G9", "G10", "G11")
PRESENT_STATES, ABSENT_STATES = ("ACUTE",), ("EARLY_WITHDRAWAL", "LATE_WITHDRAWAL")
FAST_ONSETS = ("SUBSECOND", "SECONDS_MINUTES", "HOURS", "DAYS", "WEEKS")
SLOW_REVERSALS = ("MONTHS_PLUS", "IRREVERSIBLE_REPORTED", "UNKNOWN")
IRON = ("chebi:18248", "local:iron-deficiency", "GO:0006879", "readout/serum-ferritin", "uniprot:P02786",
        "uniprot:P02794", "uniprot:P02792", "uniprot:P81172")
IRON_LABEL_WORDS = ("ferritin", "transferrin receptor", "hepcidin")
OD, URGE = "construct:orofacial-dyskinesia", "construct:urge-to-move-at-rest-circadian"
ANTICHOLINERGIC = "CHEBI:48873"
SUBJ, OBJ = "c:subjective-restlessness", "c:objective-restless-movement"
ALPHA = 0.05
G5_DISCLOSURE = ("D2_BLOCKADE and WITHDRAWAL_EMERGENT share their drugs; two classes reached only through them are "
                 "weaker breadth than SPEC §13.2 intends")


class Ctx:
    """Everything the gates read: the starts' reach, labels, classes, sets, candidates, components, the graph and a
    searcher (for records and the G10/G11 searches)."""

    def __init__(self, reaches, labels, trig, msets, cands, comps, graph, levels, sr, rule, class_members, facts=()):
        self.reaches, self.labels, self.trig, self.msets, self.cands, self.comps = reaches, labels, trig, msets, cands, comps
        self.graph, self.levels, self.sr, self.rule = graph, levels, sr, rule
        self.class_members = class_members
        self.facts = list(facts)
        self.by_drug = collections.defaultdict(list)
        for r in reaches:
            d = V.drug_of(r.start)
            if d is not None:
                self.by_drug[d].append(r)
        self.cache = {}

    def drugs(self, role):
        return sorted(d for d, rs in self.labels.items() if role in rs)

    def best(self, d, v, cons, sign, states=None):
        """(StartReach, witness) of drug d's shortest witness through v to a construct in cons with net class sign."""
        b = None
        for r in self.by_drug.get(d, ()):
            if states is not None and r.start.state not in states:
                continue
            for (end, nc), w in r.nodes.get(v, {}).items():
                if end in cons and nc == sign and (b is None or (w[0], w[1]) < (b[1][0], b[1][1])):
                    b = (r, w)
        return b

    def record(self, rw):
        return V.record_of(self.sr, rw[0].start, rw[1][2], self.cache)

    def has(self, d, v, cons, sign, states=None):
        return self.best(d, v, cons, sign, states) is not None


# ---------------------------------------------------------------- the gates
def g1(c, v, cons):
    members = set(c.class_members.get(ANTICHOLINERGIC, ())) & set(c.drugs("CONTROL_TREAT"))
    reach_any = False
    for d in sorted(members):
        if c.has(d, v, cons, "-1", ("ACUTE",)):
            return "FAIL"
        for r in c.by_drug.get(d, ()):
            if r.start.state == "ACUTE" and any(e in cons and nc != V.UNSIGNED for (e, nc) in r.ends):
                reach_any = True
    return "PASS" if reach_any else "UNASSESSABLE"


def g3(c, v, cons):
    def support(states):
        pos = any(c.has(d, v, cons, "+1", states) for d in c.drugs("CAUSE"))
        neg = any(c.has(d, v, cons, "-1", states) for d in c.drugs("CAUSE"))
        return pos, neg
    pp, pn = support(PRESENT_STATES)
    ap, an = support(ABSENT_STATES)
    if pp and ap:
        return "PASS"
    if (pp and not ap and an) or (ap and not pp and pn):
        return "FAIL"
    return "UNASSESSABLE"


def g4(c, v, ms):
    a, b = ms.get(SUBJ), ms.get(OBJ)
    if a is None or b is None:
        return "UNASSESSABLE"
    sets = []
    for con in (a, b):
        nodes = set()
        for d in c.drugs("CAUSE"):
            rw = c.best(d, v, {con}, "+1")
            if rw is not None:
                rec = c.record(rw)
                if rec is not None:
                    nodes |= set(rec["nodes"][1:-1])
        sets.append(nodes)
    if not sets[0] or not sets[1]:
        return "UNASSESSABLE"
    return "PASS" if sets[0] != sets[1] else "FAIL"


def g5(row):
    if row["E_cause"] == 0:
        return "UNASSESSABLE"
    return "PASS" if row["E_cause_two_class_breadth"] else "FAIL"


def onsets(c, rec):
    return [(c.graph.usable.get(s) or {}).get("timescale", {}).get("onset") or "UNKNOWN" for s in rec["stmt_ids"]]


def g6(c, v, cons):
    recs = []
    for d in c.drugs("CAUSE"):
        rw = c.best(d, v, cons, "+1", ("ACUTE",))
        if rw is not None:
            rec = c.record(rw)
            if rec is not None:
                recs.append(rec)
    if not recs:
        return "UNASSESSABLE"
    fast = slow = 0
    for rec in recs:
        stated = [o for o in onsets(c, rec) if o != "UNKNOWN"]
        if stated and all(o in FAST_ONSETS for o in stated):
            fast += 1
        if "MONTHS_PLUS" in stated:
            slow += 1
    if fast:
        return "PASS"
    if slow == len(recs):
        return "FAIL"
    return "UNASSESSABLE"


def g7(c, v, cons):
    out = set()
    for d in c.drugs("CAUSE"):
        rw = c.best(d, v, cons, "+1", ABSENT_STATES)
        if rw is None:
            continue
        rec = c.record(rw)
        if rec is None:
            continue
        sids = list(rec["stmt_ids"]) + ([rec["origin_stmt_id"]] if rec.get("origin_stmt_id") else [])
        for s in sids:
            u = c.graph.usable.get(s) or {}
            if u.get("relation") in V.ADAPTATION_RELATIONS or s == rec.get("origin_stmt_id"):
                if ((u.get("timescale") or {}).get("reversal") or "UNKNOWN") in SLOW_REVERSALS:
                    out.add(s)
    return sorted(out)


def iron_nodes(graph):
    nodes = set(graph.out)
    for lst in graph.out.values():
        nodes.update(e.dst for e in lst)
    nodes |= set(graph.members) | set(graph.parents)
    hits = {n for n in nodes if n in IRON or "serum-ferritin" in n}
    for n in nodes:
        ent = graph.inp.entities.get(n) or {}
        lab = " ".join([str(ent.get("label") or "")] + [str(x) for x in ent.get("names") or []]).lower()
        if n.startswith(("uniprot:", "fam:", "cx:")) and any(w in lab for w in IRON_LABEL_WORDS):
            hits.add(n)
    return sorted(hits)


def within(graph, src, k=4):
    """Nodes within k steps of src (statement edges and family steps)."""
    seen, frontier = {src}, [src]
    for _ in range(k):
        nxt = []
        for u in frontier:
            targets = [e.dst for e in graph.edges_from(u)] + [t for _d, t in graph.family_steps(u)]
            for t in targets:
                if t not in seen:
                    seen.add(t)
                    nxt.append(t)
        frontier = nxt
    return seen


def g8(c, v, iron, iron_reach):
    if not iron:
        return "UNASSESSABLE"
    if any(v in iron_reach[i] for i in iron):
        return "PRESENT"
    return "PRESENT" if (set(iron) & within(c.graph, v)) else "ABSENT"


def separability(c, v, endpoint, avoid_cache):
    cause = [r for d in c.drugs("CAUSE") for r in c.by_drug.get(d, ())
             if any(e == endpoint and nc != V.UNSIGNED for (e, nc) in r.ends)]
    if not cause:
        return "UNASSESSABLE"
    for r in cause:
        for (e, nc), w in r.ends.items():
            if e == endpoint and nc != V.UNSIGNED and v not in w[2][0]:
                return "PASS"
    key = (v, endpoint)
    if key not in avoid_cache:
        sr = V.Searcher9(c.graph, c.levels, c.sr.ends, rule=c.rule, avoid={v})
        found = False
        for r in cause:
            rr = V.reach_start(sr, r.start, ends_of_interest={endpoint}, nodes=False)
            if any(e == endpoint and nc != V.UNSIGNED for (e, nc) in rr.ends):
                found = True
                break
        avoid_cache[key] = found
    return "PASS" if avoid_cache[key] else "FAIL"


def calibration(c, ms):
    cons = set(ms.values())
    out = {}
    for d in c.drugs("TREAT"):
        rs = c.by_drug.get(d, ())
        if not rs:
            out[d] = "NO_START"
            continue
        hit = any(e in cons and nc == "-1" for r in rs for (e, nc) in r.ends)
        out[d] = "REACHED" if hit else "NOT_REACHED"
    return out


def gate_profiles(c):
    """{(candidate, set): {gate: verdict}, "G7_listed": [...]}, calibration per set, and the STATE_CHANGE facts G3 lists."""
    iron = iron_nodes(c.graph)
    iron_reach = {i: within(c.graph, i) for i in iron}
    avoid_cache, sep = {}, {}
    for v in c.cands:
        sep[v] = {"G10": separability(c, v, OD, avoid_cache), "G11": separability(c, v, URGE, avoid_cache)}
    prof = {}
    for m, ms in c.msets.items():
        cons = set(ms.values())
        for v in c.cands:
            row = c.comps[(v, m)]
            g = {"G1": g1(c, v, cons), "G2": "UNASSESSABLE", "G3": g3(c, v, cons), "G4": g4(c, v, ms), "G5": g5(row),
                 "G6": g6(c, v, cons), "G7": "LISTED", "G8": g8(c, v, iron, iron_reach), "G9": "UNASSESSABLE"}
            g.update(sep[v])
            prof[(v, m)] = {"verdicts": g, "G7_listed": g7(c, v, cons)}
    cal = {m: calibration(c, ms) for m, ms in c.msets.items()}
    state_facts = sorted(f["fact_id"] for f in c.facts if (f.get("perturbation") or {}).get("kind") == "STATE_CHANGE")
    return prof, cal, {"iron_nodes": iron, "G3_state_change_facts": state_facts, "G5_disclosure": G5_DISCLOSURE}


# ---------------------------------------------------------------- the shortlist and bridge stability
def criteria(row, verdicts, p_n1, p_n2, gates=True, e_neg=True):
    fails = []
    if not row["E_cause_two_class_breadth"]:
        fails.append("TRIGGER_CLASSES")
    if p_n1 is None or p_n1 > ALPHA:
        fails.append("N1")
    if p_n2 is None or p_n2 > ALPHA:
        fails.append("N2")
    if e_neg and row["E_neg"] > 0:
        fails.append("E_NEG")
    if gates:
        fails += ["GATE_" + g for g in NO_FAIL if verdicts.get(g) == "FAIL"]
    return fails


def shortlist(cands, msets, comps, prof, p_n1, p_n2, bridge, gates=True, e_neg=True):
    """{"per_set": {set: {cand: [failing criteria]}}, "listing": {...}, "answer"}; p_n1, p_n2: (cand, set) -> p_upper."""
    per = {}
    for m in msets:
        per[m] = {v: criteria(comps[(v, m)], prof[(v, m)]["verdicts"] if prof else {}, p_n1.get((v, m)), p_n2.get((v, m)),
                              gates, e_neg) for v in cands}
    alts = {c["c_term"]: [f"{V.SHORT.get(c['c_term'], c['c_term'])}:{k}" for k in sorted(c["mappings"]) if k != "M1"]
            for c in bridge["c_terms"]}
    status = {}
    for v in sorted(cands):
        sets_ok = [m for m in msets if not per[m][v]]
        if not sets_ok:
            continue
        stable = "ALL_M1" in sets_ok
        if stable:
            for t, n in comps[(v, "ALL_M1")]["E_cause_by_c_term"].items():
                if n > 0 and not any(a in sets_ok for a in alts.get(t, ())):
                    stable = False
        status[v] = "BRIDGE_STABLE" if stable else ("BRIDGE_DEPENDENT" if len(sets_ok) == 1 else "NOT_BRIDGE_STABLE")
    stable = sorted(v for v, s in status.items() if s == "BRIDGE_STABLE")
    return {"per_set": per, "status": dict(sorted(status.items())), "bridge_stable": stable,
            "bridge_dependent": sorted(v for v, s in status.items() if s == "BRIDGE_DEPENDENT"),
            "failing": {m: {v: f for v, f in sorted(per[m].items()) if f} for m in msets},
            "answer": stable if stable else "NO_CANDIDATE"}


def stop_line(cands, msets, comps, prof, p_n1, p_n2, bridge, vb_failed):
    """{criterion: HOLDS | NOT_HELD | VACUOUS}, decision STOP | CONTINUE (module docstring)."""
    c1 = "HOLDS" if vb_failed else "NOT_HELD"
    nb = shortlist(cands, msets, comps, prof, p_n1, p_n2, bridge, gates=False, e_neg=False)
    c2 = "HOLDS" if not nb["bridge_stable"] else "NOT_HELD"
    clearing = [(v, m) for m in msets for v in cands
                if (p_n1.get((v, m)) is not None and p_n1[(v, m)] <= ALPHA and p_n2.get((v, m)) is not None
                    and p_n2[(v, m)] <= ALPHA)]
    if not clearing:
        c3 = "VACUOUS"
    else:
        c3 = "HOLDS" if all(any(prof[k]["verdicts"].get(g) == "FAIL" for g in NO_FAIL) for k in clearing) else "NOT_HELD"
    crit = {"1_vb_fails": c1, "2_no_bridge_stable_null_clearing_two_class_candidate": c2,
            "3_every_null_clearing_candidate_fails_a_gate": c3}
    return {"criteria": crit, "decision": "STOP" if "HOLDS" in crit.values() else "CONTINUE"}


__all__ = ["Ctx", "GATES", "calibration", "criteria", "gate_profiles", "shortlist", "stop_line"]
