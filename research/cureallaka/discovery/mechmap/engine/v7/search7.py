"""P5r engine v7: the search (HANDOFF-2026-10-08g P2; registry/engine-x-v7.json `bridges_added.TRANSMITTER_SIGN`).
Engine v6's search (search6.Searcher6, and through it v5's to v1's) is imported unchanged; every path rule, output, lane
and listing rule holds. The one change is the TRANSMITTER_SIGN step:

- A PROJECTS_TO statement whose subject population has a transmitter class (graph7.Graph7.ts_sign) gives its step that
  class's sign ("-1" GABAergic, "+1" glutamatergic) instead of v2's UNKNOWN. Its edges are split off v5's statement
  group into a branch of their own (logged interpretation I7-2), so a step is either transmitter-signed or not.
- Such a step carries the flag: BRIDGED in the product state (the stratum's lane), "TRANSMITTER_SIGN" in the bridge slot
  of v2's merge key (so it never merges with a statement-signed step, as v4 keeps bridge and statement steps apart, and
  the path has its own path_id), and a TRANSMITTER_SIGN entry in the record's `bridges` (bridged, bridge_names, lane).
- The step keeps its statement transition, hop and stmt_ids. A region's projection, a population with both classes or
  neither, and every other relation are as v6.
"""
import v7path  # noqa: F401  (first: the import path)
from graph import node_place
from search import INF  # noqa: F401
from search4 import lane_of
from search6 import Searcher6, lane_flags_of, lane_name
from states import multiply
from graph7 import TS, population_of


class Searcher7(Searcher6):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._ts_paths = {}

    # ------------------------------------------------------------ the TRANSMITTER_SIGN step
    def ts_edges(self, edges):
        ts = getattr(self.g, "ts_sign", {})
        return bool(edges) and all(e.relation == "PROJECTS_TO" and e.stmt_id in ts for e in edges)

    def is_ts_branch(self, br):
        return br[0] == "STATEMENT" and self.ts_edges(br[7])

    def bridge_of(self, br):
        """The bridge slot of a branch in v2's merge key: the bridge's name, TRANSMITTER_SIGN, or ""."""
        if br[0] == "BRIDGE":
            return br[7]
        return TS if self.is_ts_branch(br) else ""

    def statement_branches(self, u, *a, **kw):
        """v5's statement branches, with each group's transmitter-signed PROJECTS_TO edges split off into a branch of
        their own with the class's sign (module docstring)."""
        ts = getattr(self.g, "ts_sign", {})
        for br in super().statement_branches(u, *a, **kw):
            if br[0] != "STATEMENT" or not ts:
                yield br
                continue
            tse = [e for e in br[7] if e.relation == "PROJECTS_TO" and e.stmt_id in ts]
            if not tse:
                yield br
                continue
            rest = [e for e in br[7] if not (e.relation == "PROJECTS_TO" and e.stmt_id in ts)]
            if rest:
                yield br[:7] + (rest,)
            for s in sorted({ts[e.stmt_id] for e in tse}):
                yield (br[0], br[1], s) + tuple(br[3:7]) + ([e for e in tse if ts[e.stmt_id] == s],)

    # ------------------------------------------------------------ product states: the flag
    def step_state(self, start, P, br):
        nxt, key = super().step_state(start, P, br)
        if not self.is_ts_branch(br):
            return nxt, key
        if key is not None:
            v, cls, nsg, lane = key
            return None, (v, cls, nsg, lane_name(lane_flags_of(lane) + ["BRIDGED"]))
        return nxt[:4] + (True,) + nxt[5:], None

    # ------------------------------------------------------------ v2's merge key: the bridge slot
    def _raw_of(self, start, pg, chain):
        """search6's _raw_of with TRANSMITTER_SIGN in the bridge slot of a transmitter-signed step."""
        nodes, signs, bridges, seq = [start.node], [], [], []
        if start.origin is not None:
            signs.append(start.first_sign)
            bridges.append("")
            seq.append(start.origin.stmt_id)
        hops = 0
        for _i, bi in chain:
            br = pg.branches[bi]
            kind, v, s, _nl, _np, _tr, cost, extra = br
            nodes.append(v)
            signs.append(s)
            bridges.append(self.bridge_of(br))
            seq.append(",".join(sorted({e.stmt_id for e in extra})) if kind == "STATEMENT" else "")
            hops += cost
        return (tuple(nodes), tuple(signs), tuple(bridges)), hops, tuple(seq)

    def variants(self, start, mk):
        """search6's variants with the bridge slot read by bridge_of; a transmitter-signed step's raw record carries
        bridge TRANSMITTER_SIGN (so v4's build gives the path its own path_id)."""
        nodes, signs, bridges = mk
        k = 1 if start.origin is not None else 0
        out, steps = [], []
        if start.origin is not None:
            steps.append({"kind": "ADAPTATION", "from": start.origin.src, "to": start.node, "edges": [start.origin],
                          "sign": start.first_sign, "transition": "START", "hop": 0})
        nd, lv, visited = [start.node], [start.level], {start.node}

        def dfs(j, u, level, place, hops, sign, last_up, last_phos, bound):
            target, si = nodes[j], j - 1 + k
            for br in self.branches(u, level, place, start.state, hops, last_up, last_phos, visited, True, bound):
                kind, v, s, nl, np_, tr, cost, extra = br
                if v != target or s != signs[si] or self.bridge_of(br) != bridges[si]:
                    continue
                if kind == "STATEMENT":
                    st = {"kind": "STATEMENT", "from": u, "to": v, "edges": extra, "sign": s, "transition": tr, "hop": cost}
                    if bridges[si] == TS:
                        st["bridge"] = TS
                    steps.append(st)
                elif kind == "BRIDGE":
                    steps.append({"kind": "BRIDGE_" + extra, "from": u, "to": v, "edges": [], "sign": "+1", "transition": tr,
                                  "hop": 0, "bridge": extra, "place": np_})
                else:
                    steps.append({"kind": "FAMILY_" + extra, "from": u, "to": v, "edges": [], "sign": "+1", "transition": tr, "hop": 0})
                _v, _nl, _np, nxt_up, nxt_phos, _s, nxt_bound = self.next_state(kind, v, nl, np_, tr, extra)
                nd.append(v)
                lv.append(nl)
                visited.add(v)
                new_sign = multiply(sign, s)
                if j == len(nodes) - 1:
                    if v in self.ends:
                        out.append(self.record(start, nd, lv, steps, new_sign, hops + cost))
                elif v not in self.ends:
                    dfs(j + 1, v, nl, np_, hops + cost, new_sign, nxt_up, nxt_phos, nxt_bound)
                visited.discard(v)
                lv.pop()
                nd.pop()
                steps.pop()

        first = start.first_sign if start.origin is not None else "+1"
        if len(nodes) > 1:
            dfs(1, start.node, start.level, node_place(start.node), 0, first, False, False, None)
        return out

    # ------------------------------------------------------------ strata: how many counted paths take a TS step
    def count_stratum(self, start, pg, key, rem):
        groups, finished, steps = super().count_stratum(start, pg, key, rem)
        self._ts_paths[key] = sum(1 for mk in groups if TS in mk[2]) if finished else None
        return groups, finished, steps

    def strata(self, start, pg=None):
        """search6's strata; each row also gives `ts_paths`, the number of its counted paths with a TRANSMITTER_SIGN
        step (None when the count is past the step bound)."""
        self._ts_paths = {}
        try:
            rows, records = super().strata(start, pg)
        finally:
            ts, self._ts_paths = self._ts_paths, {}
        for row in rows:
            row["ts_paths"] = ts[row["key"]] if row["key"] in ts else (0 if row["finished"] else None)
        return rows, records

    # ------------------------------------------------------------ one path record: v6's, plus the TS bridge entries
    def build(self, start, grp):
        rec = super().build(start, grp)
        raw = grp[0][2]
        cls = getattr(self.g, "ts_class", {})
        ts_steps = []
        for i, st in enumerate(raw):
            if st.get("bridge") != TS:
                continue
            sids = sorted({e.stmt_id for r in grp for e in r[2][i]["edges"]})
            classes = sorted({cls.get(s) for s in sids if cls.get(s)})
            rec["steps"][i]["bridge"] = TS
            rec["steps"][i]["transmitter_class"] = classes[0] if len(classes) == 1 else classes
            ts_steps.append({"bridge": TS, "step": i, "from": st["from"], "to": st["to"], "place": node_place(st["from"]),
                             "population": population_of(st["from"]), "transmitter_class": rec["steps"][i]["transmitter_class"],
                             "stmt_ids": sids})
        if ts_steps:  # a record with no TRANSMITTER_SIGN step is engine v6's record, byte for byte
            rec["transmitter_sign_steps"] = [b["step"] for b in ts_steps]
            bridges = sorted(rec["bridges"] + ts_steps, key=lambda b: (b["step"], b["bridge"]))
            rec.update({"bridges": bridges, "bridge_names": sorted({b["bridge"] for b in bridges}), "bridged": True,
                        "lane": lane_of(True, rec["construct_step_multi"])})
        return rec


__all__ = ["Searcher7"]
