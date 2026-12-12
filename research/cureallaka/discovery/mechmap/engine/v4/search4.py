"""P5v engine v4: the search (HANDOFF-2026-10-08c P2, P4; engine-x-v4.json `bridges`, `multi_readout`, `queue`). Engine
v3's search (search3.py, and through it v2's and v1's: branching order, hop cap, family, place, scope, state and
BINDS rules, the lower bound, the path cap, the merge, reach) with v4's rules:

- Bridge steps (graph4.py), each flagged, sign +1, no statement and no hop, branched after statements and family
  steps: ACTIVITY_MARKER (to the place's activity node, the same level, so a REPEAT at L3 or L4) and AMOUNT_TO_ENTITY
  (to the protein at its own level, L2; transition BRIDGE, the one step exempt from "levels never decrease", logged
  interpretation I-1). After AMOUNT_TO_ENTITY the next step must be a statement whose context place is the amount's
  place P or unstated (I-2): no family or bridge step, no statement placed elsewhere. Bridges hold in every state.
- Paths that differ only in bridge versus statement steps are not merged; a path with a bridge step has its own
  path_id (its bridge steps join v2's id core), every other path keeps v3's id.
- Each path records its bridges (bridge steps, and ACTIVITY_MEASURES at each junction that needs the merge: no
  original end shared by the steps into and out of the activity node), `bridged`, `construct_step_multi` (the step
  into the construct rests only on MULTI_READOUT copies) and its lane: HEADLINE, BRIDGED, MULTI_READOUT or
  BRIDGED_MULTI_READOUT.
- Class (logged interpretation I-6): v2's FULL/PARTIAL/SHORTCUT assumes levels never fall. A path that falls to a
  protein through AMOUNT_TO_ENTITY is FULL only if, after its last such landing, it visits every level of L1-L4 above
  the landing level again before the construct; the levels it does not are added to its missing levels
  (`missing_after_amount_bridge`) and the path is PARTIAL. Every other path is classed as v3 classes it.
- reach() (the gap register) and the queue run over node states (node, level, place, family, pairing and the
  AMOUNT_TO_ENTITY binding) without the no-revisit condition. through_lengths(): for one start, the length in hops of
  the shortest start-to-end walk through each GATED statement within the hop cap (forward 0-1 BFS from the start,
  backward 0-1 BFS from the end states over the transitions found; queue.rule).
"""
import collections
import hashlib

import v4path  # noqa: F401
from graph import dumps_line, node_kind, node_place, var_parts
from graph3 import parent_id  # noqa: F401
from levels import LEVEL_NAMES
from levels2 import CLASS_LEVELS
from search import INF, REFUSED
from search3 import Searcher3
from states import multiply

LANES = ("HEADLINE", "BRIDGED", "MULTI_READOUT", "BRIDGED_MULTI_READOUT")
PHOS = ("PHOSPHORYLATES", "DEPHOSPHORYLATES")


def lane_of(bridged, multi):
    return LANES[(1 if bridged else 0) + (2 if multi else 0)]


def merged_activity(nid):
    """True for var:X|X|activity with X a CL: or UBERON: id (the node ACTIVITY_MEASURES merges into)."""
    vp = var_parts(nid)
    return bool(vp) and vp[0] == vp[1] and vp[0].startswith(("CL:", "UBERON:")) and vp[2] == "activity"


class Searcher4(Searcher3):
    # ------------------------------------------------------------ lower bound, with the bridges (no hop)
    def _distances(self):
        rev = collections.defaultdict(list)
        for src, lst in self.g.out.items():
            for e in lst:
                rev[e.dst].append((src, 0 if e.relation == "ACTIVE_FORM" else 1))
        for fam, mems in self.g.members.items():
            for m in mems:
                rev[fam].append((m, 0))
                rev[m].append((fam, 0))
        for src, lst in getattr(self.g, "bridges", {}).items():
            for dst, _name, _place in lst:
                rev[dst].append((src, 0))
        dist = {e: 0 for e in self.ends}
        dq = collections.deque(sorted(self.ends))
        while dq:
            v = dq.popleft()
            for u, w in rev.get(v, ()):
                nd = dist[v] + w
                if nd < dist.get(u, INF):
                    dist[u] = nd
                    if w == 0:
                        dq.appendleft(u)
                    else:
                        dq.append(u)
        return dist

    # ------------------------------------------------------------ branching
    def branches(self, u, level, place, state, hops, last_up, last_phos, visited, use_bound=True, bound=None):
        """v3's branches, then the bridge steps; under an AMOUNT_TO_ENTITY binding (bound = P) only statements whose
        context place is P or unstated."""
        for br in super().branches(u, level, place, state, hops, last_up, last_phos, visited, use_bound):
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

    @staticmethod
    def next_state(kind, v, nl, np_, tr, extra, short=False):
        """(node, level, place, last_up, last_phos, shortcut, bound) after one branch."""
        if kind == "STATEMENT":
            return (v, nl, np_, False, any(e.relation in PHOS for e in extra), short or tr == "SKIP", None)
        if kind == "BRIDGE":
            return (v, nl, np_, False, False, short, np_ if extra == "AMOUNT_TO_ENTITY" else None)
        return (v, nl, np_, extra == "UP", False, short, None)

    # ------------------------------------------------------------ paths: v1's depth-first search with the bridges
    def raw_paths(self, start):
        out = []
        nodes, levels, steps = [start.node], [start.level], []
        if start.origin is not None:
            steps.append({"kind": "ADAPTATION", "from": start.origin.src, "to": start.node, "edges": [start.origin],
                          "sign": start.first_sign, "transition": "START", "hop": 0})
        visited = {start.node}
        state = {"capped": False}

        def dfs(u, level, place, hops, sign, last_up, last_phos, bound):
            for kind, v, s, nl, np_, tr, cost, extra in self.branches(u, level, place, start.state, hops, last_up,
                                                                       last_phos, visited, True, bound):
                if state["capped"]:
                    return
                if kind == "STATEMENT":
                    steps.append({"kind": "STATEMENT", "from": u, "to": v, "edges": extra, "sign": s, "transition": tr, "hop": cost})
                elif kind == "BRIDGE":
                    steps.append({"kind": "BRIDGE_" + extra, "from": u, "to": v, "edges": [], "sign": "+1", "transition": tr,
                                  "hop": 0, "bridge": extra, "place": np_})
                else:
                    steps.append({"kind": "FAMILY_" + extra, "from": u, "to": v, "edges": [], "sign": "+1", "transition": tr, "hop": 0})
                _v, _nl, _np, nxt_up, nxt_phos, _s, nxt_bound = self.next_state(kind, v, nl, np_, tr, extra)
                nodes.append(v)
                levels.append(nl)
                visited.add(v)
                new_sign = multiply(sign, s)
                if v in self.ends:
                    out.append(self.record(start, nodes, levels, steps, new_sign, hops + cost))
                    if len(out) >= self.path_cap:
                        state["capped"] = True
                else:
                    dfs(v, nl, np_, hops + cost, new_sign, nxt_up, nxt_phos, nxt_bound)
                visited.discard(v)
                levels.pop()
                nodes.pop()
                steps.pop()

        first = start.first_sign if start.origin is not None else "+1"
        if start.node in self.ends:
            out.append(self.record(start, nodes, levels, steps, first, 0))
        else:
            dfs(start.node, start.level, node_place(start.node), 0, first, False, False, None)
        return out, state["capped"]

    def paths(self, start):
        """v2's merge of the raw paths (same nodes and step signs), kept apart where bridge steps differ."""
        self._start = start
        try:
            raw, capped = self.raw_paths(start)
        finally:
            self._start = None
        groups = {}
        for r in raw:
            key = (tuple(r[0]), tuple(st["sign"] for st in r[2]), tuple(st.get("bridge", "") for st in r[2]))
            groups.setdefault(key, []).append(r)
        return [self.build(start, grp) for grp in groups.values()], capped

    # ------------------------------------------------------------ one path record
    def build(self, start, grp):
        rec = super().build(start, grp)
        raw = grp[0][2]
        merged = []  # each step's edges over the group (v2's merge)
        for i in range(len(raw)):
            edges = {}
            for r in grp:
                for e in r[2][i]["edges"]:
                    edges.setdefault(e.key(), e)
            merged.append([edges[k] for k in sorted(edges)])
        bridges = []
        for i, st in enumerate(raw):
            if st["kind"].startswith("BRIDGE_"):
                rec["steps"][i].update({"transition": "BRIDGE", "bridge": st["bridge"], "place": st["place"]})
                bridges.append({"bridge": st["bridge"], "step": i, "from": st["from"], "to": st["to"], "place": st["place"]})
        k = 1 if start.origin is not None else 0
        nodes = rec["nodes"]
        for j in range(0 if k else 1, len(nodes) - 1):
            if not merged_activity(nodes[j]):
                continue
            i_in, i_out = j - 1 + k, j + k
            ins = {self.g.original_end(e, "object") for e in merged[i_in]} if merged[i_in] else set()
            if raw[i_in]["kind"].startswith("BRIDGE_"):
                ins.add(nodes[j])
            outs = {self.g.original_end(e, "subject") for e in merged[i_out]}
            if ins and outs and not (ins & outs):
                bridges.append({"bridge": "ACTIVITY_MEASURES", "step": i_out, "from": nodes[j], "to": nodes[j], "place": node_place(nodes[j]),
                                "read_from": sorted((ins | outs) - {nodes[j]})})
        bridges.sort(key=lambda b: (b["step"], b["bridge"]))
        landing = [i - k + 1 for i, st in enumerate(raw) if st.get("bridge") == "AMOUNT_TO_ENTITY"]
        rec["missing_after_amount_bridge"] = []
        if landing:  # I-6: after a fall to the protein, every level above it must be visited again before the end
            lv = [LEVEL_NAMES.index(x) for x in rec["levels"]]
            seg = lv[landing[-1]:]
            after = [x for x in CLASS_LEVELS if x > seg[0] and x not in set(seg[1:-1])]
            if after:
                rec["missing_levels"] = [LEVEL_NAMES[x] for x in sorted({LEVEL_NAMES.index(m) for m in rec["missing_levels"]} | set(after))]
                rec["class"] = "PARTIAL"
            rec["missing_after_amount_bridge"] = [LEVEL_NAMES[x] for x in after]
        multi = bool(rec["steps"]) and bool(rec["steps"][-1]["stmt_ids"]) and all(s in self.g.multi for s in rec["steps"][-1]["stmt_ids"])
        rec.update({"bridges": bridges, "bridge_names": sorted({b["bridge"] for b in bridges}), "bridged": bool(bridges),
                    "construct_step_multi": multi, "lane": lane_of(bool(bridges), multi)})
        if any(st.get("bridge") for st in raw):
            core = [rec["question"], rec["state"], rec["start"], rec["origin_stmt_id"], rec["nodes"], [r["sign"] for r in rec["steps"]],
                    [st.get("bridge", "") for st in raw]]
            rec["path_id"] = "P-" + hashlib.sha256(dumps_line(core).encode("utf-8")).hexdigest()[:16]
        return rec

    # ------------------------------------------------------------ reachability (gap register)
    def reach(self, start):
        """v1's reach() with the bridges and the AMOUNT_TO_ENTITY binding in the state."""
        init = (start.node, start.level, node_place(start.node), False, False, False, None)
        best = {init: 0}
        dq = collections.deque([init])
        while dq:
            st = dq.popleft()
            u, level, place, last_up, last_phos, short, bound = st
            h = best[st]
            for kind, v, s, nl, np_, tr, cost, extra in self.branches(u, level, place, start.state, h, last_up, last_phos,
                                                                       frozenset(), use_bound=False, bound=bound):
                if v == start.node:
                    continue
                nxt = self.next_state(kind, v, nl, np_, tr, extra, short)
                nh = h + cost
                if nh < best.get(nxt, INF):
                    best[nxt] = nh
                    if v in self.ends:
                        continue
                    if cost == 0:
                        dq.appendleft(nxt)
                    else:
                        dq.append(nxt)
        full = collections.defaultdict(set)
        anyl = collections.defaultdict(set)
        for (v, level, _p, _u, _ph, short, _b) in best:
            anyl[level].add(v)
            if not short:
                full[level].add(v)
        f_full, f_any = max(full), max(anyl)
        return {
            "furthest_level_full": LEVEL_NAMES[f_full], "furthest_level_with_shortcuts": LEVEL_NAMES[f_any],
            "missing_transition": None if f_full >= 6 else f"{LEVEL_NAMES[f_full]}>{LEVEL_NAMES[f_full + 1]}",
            "nodes_by_level_full": {LEVEL_NAMES[k]: len(v) for k, v in sorted(full.items())},
            "nodes_by_level_with_shortcuts": {LEVEL_NAMES[k]: len(v) for k, v in sorted(anyl.items())},
        }

    # ------------------------------------------------------------ the reachability queue (engine-x-v4 queue)
    def through_lengths(self, start, gated):
        """stmt_id -> hops of the shortest start-to-end walk through it within the hop cap, for the statements
        `gated(stmt_id)` accepts, over node states without the no-revisit condition (module docstring)."""
        self._start = start
        try:
            init = (start.node, start.level, node_place(start.node), False, False, None)
            fwd = {init: 0}
            dq = collections.deque([init])
            trans = set()
            while dq:
                s = dq.popleft()
                u, level, place, last_up, last_phos, bound = s
                h = fwd[s]
                if u in self.ends and s != init:
                    continue
                for kind, v, _sg, nl, np_, tr, cost, extra in self.branches(u, level, place, start.state, h, last_up, last_phos,
                                                                             frozenset(), use_bound=False, bound=bound):
                    if v == start.node:
                        continue
                    nxt = self.next_state(kind, v, nl, np_, tr, extra)
                    nxt = nxt[:5] + nxt[6:]  # no shortcut flag
                    ids = tuple(sorted({e.stmt_id for e in extra if gated(e.stmt_id)})) if kind == "STATEMENT" else ()
                    trans.add((s, nxt, cost, ids))
                    nh = h + cost
                    if nh < fwd.get(nxt, INF):
                        fwd[nxt] = nh
                        if v in self.ends:
                            continue
                        if cost == 0:
                            dq.appendleft(nxt)
                        else:
                            dq.append(nxt)
        finally:
            self._start = None
        rev = collections.defaultdict(list)
        for s, t, cost, _ids in trans:
            rev[t].append((s, cost))
        bwd = {t: 0 for t in fwd if t[0] in self.ends and t != init}
        dq = collections.deque(sorted(bwd, key=repr))
        while dq:
            t = dq.popleft()
            for s, cost in rev.get(t, ()):
                nd = bwd[t] + cost
                if nd < bwd.get(s, INF):
                    bwd[s] = nd
                    if cost == 0:
                        dq.appendleft(s)
                    else:
                        dq.append(s)
        out = {}
        if start.origin is not None and gated(start.origin.stmt_id) and init in bwd and bwd[init] <= self.hop_cap:
            out[start.origin.stmt_id] = bwd[init]  # the adaptation a LATE_WITHDRAWAL start rests on (no hop)
        for s, t, cost, ids in trans:
            if not ids or t not in bwd:
                continue
            length = fwd[s] + cost + bwd[t]
            if length > self.hop_cap:
                continue
            for sid in ids:
                if length < out.get(sid, INF):
                    out[sid] = length
        return out
