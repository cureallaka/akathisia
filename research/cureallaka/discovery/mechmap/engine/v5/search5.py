"""P5u engine v5: the search (HANDOFF-2026-10-08e P2; engine-x-v5.json `changes`, `inputs.flags`). Engine v4's search
(search4.py, and through it v3's, v2's and v1's) with v5's additions; every other v4 rule holds:

- The place rule (levels.place_after) with the population as the place (graph5.py I5-1): for a statement in
  graph5's `place_set`, the step's place is its population, and a path placed at its region enters the population
  without a change of place (place_after5). Every other statement goes through v1's rule unchanged. v3's statement
  branching (search3.Searcher3.branches) and v4's bridge branching and AMOUNT_TO_ENTITY binding (search4) are
  repeated here with that one call changed; the binding still reads each statement's context place, which v5 never
  changes.
- Each path records its engine-x-v5 readings (`activity_readings`: step, stmt_id, side, original end, rule, and whether
  every statement of that step is read; `reading_rules`), the places of its cell-population variables (`populations`:
  every var: node at L3, a CL: or pop: place), the regions whose activity it passes through (`region_activity`:
  var:U|U|activity, U an UBERON: id), `through_population`, `through_region_activity`, and its SUFFICIENCY and
  NECESSITY flags (`sn_flags`; `sn_steps`: step, flag, stmt_ids, whether every statement of that step carries it). A
  reading is not a bridge: it never changes a path's lane, class or path_id.
"""
import v5path  # noqa: F401
from graph import Edge, node_kind, node_place, var_parts
from levels import place_after
from search import INF, REFUSED
from search4 import Searcher4
from states3 import step_allowed, step_sign

POPULATION_PLACES = ("CL:", "pop:")


def place_after5(cur_place, edge, place_set):
    """v1's place_after, with the population as the place for a statement in `place_set` (module docstring)."""
    ps = place_set.get(edge.stmt_id)
    if ps is None:
        return place_after(cur_place, edge)
    view = Edge(**{k: getattr(edge, k) for k in Edge.__slots__})
    view.ctx_place = ps["population"]
    if cur_place is not None and cur_place == ps["region"]:
        cur_place = ps["population"]
    return place_after(cur_place, view)


def populations_of(nodes):
    """The places of a path's cell-population variables (var: nodes at L3), sorted."""
    return sorted({node_place(n) for n in nodes if node_kind(n) == "VAR" and str(node_place(n)).startswith(POPULATION_PLACES)})


def region_activity_of(nodes):
    """The regions whose activity node a path passes through, sorted."""
    out = set()
    for n in nodes:
        vp = var_parts(n)
        if vp and vp[0] == vp[1] and vp[0].startswith("UBERON:") and vp[2] == "activity":
            out.add(vp[0])
    return sorted(out)


class Searcher5(Searcher4):
    # ------------------------------------------------------------ branching
    def statement_branches(self, u, level, place, state, hops, last_up, last_phos, visited, use_bound=True):
        """search3.Searcher3.branches with place_after5 in place of v1's place_after (nothing else changed)."""
        place_set = getattr(self.g, "place_set", {})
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
            new_place = place_after5(place, e, place_set)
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

    def branches(self, u, level, place, state, hops, last_up, last_phos, visited, use_bound=True, bound=None):
        """search4.Searcher4.branches over statement_branches (nothing else changed)."""
        for br in self.statement_branches(u, level, place, state, hops, last_up, last_phos, visited, use_bound):
            if bound is not None:
                if br[0] != "STATEMENT":
                    continue
                edges = [e for e in br[7] if e.ctx_place in (None, bound)]
                if not edges:
                    continue
                br = br[:7] + (edges,)
            yield br
        if bound is not None:
            return
        from_kind = node_kind(u)
        for v, name, p in self.g.bridge_steps(u) if hasattr(self.g, "bridge_steps") else ():
            if v in visited:
                continue
            if use_bound and hops + self.dist.get(v, INF) > self.hop_cap:
                continue
            nl = self.lv.level_reached(v)
            if name == "AMOUNT_TO_ENTITY":
                tr = "BRIDGE"
            else:
                tr = self.lv.transition(level, nl, None, from_kind, v)
                if tr in REFUSED:
                    continue
            yield ("BRIDGE", v, "+1", nl, p, tr, 0, name)

    # ------------------------------------------------------------ one path record: v4's, plus the v5 fields
    def build(self, start, grp):
        rec = super().build(start, grp)
        read = getattr(self.g, "activity_read", {})
        sn = getattr(self.g, "sn", {})
        readings, sn_steps = [], []
        for i, st in enumerate(rec["steps"]):
            sids = st.get("stmt_ids") or []
            for sid in sids:
                for side, rd in sorted(read.get(sid, {}).items()):
                    readings.append({"step": i, "stmt_id": sid, "side": side, "from": rd["from"], "rule": rd["rule"],
                                     "step_only_read": all(s in read for s in sids)})
            for f in sorted({sn[s] for s in sids if s in sn}):
                ids = [s for s in sids if sn.get(s) == f]
                sn_steps.append({"step": i, "flag": f, "stmt_ids": ids, "only": len(ids) == len(sids)})
        pops, regs = populations_of(rec["nodes"]), region_activity_of(rec["nodes"])
        rec.update({"activity_readings": readings, "reading_rules": sorted({r["rule"] for r in readings}),
                    "populations": pops, "region_activity": regs, "through_population": bool(pops),
                    "through_region_activity": bool(regs), "sn_flags": sorted({s["flag"] for s in sn_steps}), "sn_steps": sn_steps})
        return rec


__all__ = ["POPULATION_PLACES", "Searcher5", "place_after5", "populations_of", "region_activity_of"]
