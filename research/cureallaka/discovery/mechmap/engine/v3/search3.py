"""P5z engine v3: the search (HANDOFF-2026-10-08b P2; engine-x-v3.json `changes`, `outputs_added`). Engine v2's search
(search2.py, and through it v1's search.py: branching order, hop cap, family, place, scope and state-v1.2 rules, the
lower bound, the path cap, the merge, reach()) with v3's rules:
- no FORMS_COMPLEX or EXPRESSED_IN step (graph3.py makes no such edge);
- a BINDS step only from the start drug to a target in the start's `binds`, with that sign (starts3.py); a BINDS
  statement anywhere else is never a step;
- the v3 state rule (LATE_WITHDRAWAL from a drug: the first step is a LATE_WITHDRAWAL statement) and step signs
  (NECESSARY_FOR and PROJECTS_TO: UNKNOWN);
- each path records its sign table (SIGNED for net sign +1 or -1, else UNSIGNED), its association context (graph3's
  context rows joining two of its nodes, its own steps excepted), its MULTI_READOUT statements and their parents, and
  its start kind.
"""
import v3path  # noqa: F401
from graph import node_kind
from levels import place_after
from search import INF, REFUSED
from search2 import Searcher2
from states3 import sign_table, step_allowed, step_sign
from graph3 import parent_id


class Searcher3(Searcher2):
    _start = None

    def paths(self, start):
        self._start = start
        try:
            return super().paths(start)
        finally:
            self._start = None

    def reach2(self, start):
        self._start = start
        try:
            return super().reach2(start)
        finally:
            self._start = None

    def binds_sign(self, u, e):
        """The sign of a BINDS step from u along e, or None when the step is refused (changes.binds)."""
        st = self._start
        if st is None or u != st.node or node_kind(u) != "DRUG":
            return None
        return st.binds.get(e.dst)

    def branches(self, u, level, place, state, hops, last_up, last_phos, visited, use_bound=True):
        """v2's branches (search2.py) with the v3 BINDS rule, state rule and step signs."""
        from_kind = node_kind(u)
        groups, order = {}, []
        for e in self.g.edges_from(u):
            v = e.dst
            if v in visited or not step_allowed(e, state, from_kind):
                continue
            if e.relation == "BINDS":
                sign = self.binds_sign(u, e)
                if sign is None:
                    continue
            else:
                sign = step_sign(e, state, self.tone)
            new_level = self.lv.level_reached(v, e, from_kind)
            tr = self.lv.transition(level, new_level, e, from_kind, v)
            if tr in REFUSED:
                continue
            new_place = place_after(place, e)
            if new_place is False:
                continue
            cost = 0 if (e.relation == "ACTIVE_FORM" and last_phos) else 1
            if hops + cost > self.hop_cap or (use_bound and hops + cost + self.dist.get(v, INF) > self.hop_cap):
                continue
            key = (v, sign, new_level, new_place, tr, cost)
            if key not in groups:
                groups[key] = []
                order.append(key)
            groups[key].append(e)
        for key in order:
            v, s, nl, np_, tr, cost = key
            yield ("STATEMENT", v, s, nl, np_, tr, cost, groups[key])
        for direction, v in self.g.family_steps(u):
            if v in visited or (direction == "DOWN" and last_up):
                continue
            if use_bound and hops + self.dist.get(v, INF) > self.hop_cap:
                continue
            new_level = self.lv.level_reached(v)
            tr = self.lv.transition(level, new_level, None, from_kind, v)
            if tr in REFUSED:
                continue
            yield ("FAMILY", v, "+1", new_level, place, tr, 0, direction)

    def build(self, start, grp):
        rec = super().build(start, grp)
        multi = sorted(s for s in rec["stmt_ids"] if s in self.g.multi)
        rec.update({
            "sign_table": sign_table(rec["net_sign"]),
            "association_context": self.g.context_of(rec["nodes"], set(rec["stmt_ids"])),
            "multi_readout": bool(multi), "multi_readout_stmt_ids": multi,
            "multi_readout_parents": sorted({parent_id(s) for s in multi}),
            "start_kind": getattr(start, "start_kind", None),
        })
        return rec
