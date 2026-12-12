"""P5x engine: the search (HANDOFF-2026-10-06c P5). Deterministic depth-first search from each start to the end
(construct:) nodes, under the level, order, place, state, scope, family and state-v1.2 rules.

- Branches at a node, in order: statement edges in stmt_id order, then family steps by target id. Statements that lead
  to the same node with the same sign, level, place and transition are one branch listing every statement (P5:
  parallel statements make one path). Opposite signs never merge (SPEC §4.7).
- Hops: every statement step is one hop, except an ACTIVE_FORM step taken straight after the (de)phosphorylation
  that entered its protein state (templates-v3 state_rule_v12: the two count as one) and family steps (family_rule:
  sign +1, recorded, no hop). Hop cap from templates-v3 (8). A path never revisits a node, and never steps
  member -> family -> a different member.
- Pruning by a lower bound on the hops still needed to reach an end (a 0-1 breadth-first search over the reversed
  graph, without the rules) removes no path the rules allow.
- At most PATH_CAP paths per start and state; reaching it is recorded on the run (`capped`).
- reach(): the furthest level a start reaches in its state, by a breadth-first search over (node, level, place,
  family, pairing, shortcut) states within the hop cap, under the same rules except the no-revisit condition; it
  reports the furthest level by full steps and with shortcuts apart (the gap register).
"""
import collections
import hashlib

from graph import LABEL, dumps_line, node_kind, node_place
from levels import LEVEL_NAMES, place_after
from states import TONE, holds, multiply, step_sign

PATH_CAP = 10000  # P5: per start and state
INF = float("inf")
REFUSED = frozenset({"DECREASE", "REPEAT", "UNLEVELLED"})
VERIFICATION_ORDER = {"V1": 1, "V2": 2, "V3": 3}
ADMISSION_ORDER = {"GATED": 0, "CLEARED": 1, "TRAVERSE": 2}  # weakest first: uncleared (pass 1), GATED-cleared, TRAVERSE


class Start:
    def __init__(self, question, state, node, level, focus=None, origin=None, first_sign="+1"):
        self.question, self.state, self.node, self.level = question, state, node, level
        self.focus = frozenset(focus) if focus is not None else None
        self.origin = origin          # the adaptation edge of a LATE_WITHDRAWAL start
        self.first_sign = first_sign

    def key(self):
        return (self.question, self.state, self.node, self.origin.stmt_id if self.origin else "")


class Searcher:
    def __init__(self, graph, levels, ends, hop_cap=None, path_cap=PATH_CAP, tone=TONE):
        self.g, self.lv = graph, levels
        self.ends = frozenset(ends)
        self.hop_cap = levels.hop_cap if hop_cap is None else hop_cap
        self.path_cap = path_cap
        self.tone = tone
        self.dist = self._distances()

    # ------------------------------------------------------------ lower bound
    def _distances(self):
        rev = collections.defaultdict(list)
        for src, lst in self.g.out.items():
            for e in lst:
                rev[e.dst].append((src, 0 if e.relation == "ACTIVE_FORM" else 1))
        for fam, mems in self.g.members.items():
            for m in mems:
                rev[fam].append((m, 0))
                rev[m].append((fam, 0))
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
    def branches(self, u, level, place, state, hops, last_up, last_phos, visited, use_bound=True):
        """Yield (kind, target, sign, level, place, transition, cost, edges_or_direction) in search order."""
        from_kind = node_kind(u)
        groups = {}
        order = []
        for e in self.g.edges_from(u):
            v = e.dst
            if v in visited or not holds(e.state, state):
                continue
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
            key = (v, step_sign(e, state, self.tone), new_level, new_place, tr, cost)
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

    # ------------------------------------------------------------ paths
    def paths(self, start):
        """(paths, capped) for one start: every template-valid path to an end, as path records."""
        out = []
        nodes, levels, steps = [start.node], [start.level], []
        if start.origin is not None:
            steps.append({"kind": "ADAPTATION", "from": start.origin.src, "to": start.node, "edges": [start.origin],
                          "sign": start.first_sign, "transition": "START", "hop": 0})
        visited = {start.node}
        state = {"capped": False}

        def dfs(u, level, place, hops, sign, last_up, last_phos):
            for kind, v, s, nl, np_, tr, cost, extra in self.branches(u, level, place, start.state, hops, last_up,
                                                                       last_phos, visited):
                if state["capped"]:
                    return
                if kind == "STATEMENT":
                    steps.append({"kind": "STATEMENT", "from": u, "to": v, "edges": extra, "sign": s, "transition": tr, "hop": cost})
                    nxt_up, nxt_phos = False, any(e.relation in ("PHOSPHORYLATES", "DEPHOSPHORYLATES") for e in extra)
                else:
                    steps.append({"kind": "FAMILY_" + extra, "from": u, "to": v, "edges": [], "sign": "+1", "transition": tr, "hop": 0})
                    nxt_up, nxt_phos = extra == "UP", False
                nodes.append(v)
                levels.append(nl)
                visited.add(v)
                new_sign = multiply(sign, s)
                if v in self.ends:
                    out.append(self.record(start, nodes, levels, steps, new_sign, hops + cost))
                    if len(out) >= self.path_cap:
                        state["capped"] = True
                else:
                    dfs(v, nl, np_, hops + cost, new_sign, nxt_up, nxt_phos)
                visited.discard(v)
                levels.pop()
                nodes.pop()
                steps.pop()

        first = start.first_sign if start.origin is not None else "+1"
        if start.node in self.ends:
            out.append(self.record(start, nodes, levels, steps, first, 0))
        else:
            dfs(start.node, start.level, node_place(start.node), 0, first, False, False)
        return out, state["capped"]

    def record(self, start, nodes, levels, steps, net_sign, hops):
        stmts = {}
        for st in steps:
            for e in st["edges"]:
                stmts.setdefault(e.stmt_id, e)
        ordered = [stmts[k] for k in sorted(stmts)]
        weakest = min(((VERIFICATION_ORDER.get(e.verification, 0), ADMISSION_ORDER.get(e.admission, -1)) for e in ordered),
                      default=None)
        node_steps = steps[1:] if start.origin is not None else steps  # step i joins nodes[i] and nodes[i + 1]
        skips = [f"{LEVEL_NAMES[levels[i]]}>{LEVEL_NAMES[levels[i + 1]]}" for i, st in enumerate(node_steps)
                 if st["transition"] == "SKIP"]
        through = None
        if start.focus is not None:
            through = nodes[0] in start.focus or (len(nodes) > 1 and nodes[1] in start.focus)
        step_rows = [{"kind": st["kind"], "from": st["from"], "to": st["to"], "sign": st["sign"], "transition": st["transition"],
                      "hop": st["hop"], "relations": sorted({e.relation for e in st["edges"]}),
                      "stmt_ids": sorted({e.stmt_id for e in st["edges"]})} for st in steps]
        rec = {
            "label": LABEL, "question": start.question, "state": start.state, "start": start.node, "end": nodes[-1],
            "origin_stmt_id": start.origin.stmt_id if start.origin else None,
            "nodes": list(nodes), "levels": [LEVEL_NAMES[l] for l in levels], "steps": step_rows,
            "stmt_ids": sorted(stmts), "net_sign": net_sign, "hops": hops,
            "shortcut": bool(skips), "skips": skips,
            "l1_skipped_non_protein_target": any(st["transition"] == "L1_SKIP" for st in steps),
            "through_focus": through,
            "species": sorted({e.species for e in ordered}),
            "verification_mix": dict(sorted(collections.Counter(e.verification for e in ordered).items())),
            "admission_mix": dict(sorted(collections.Counter(e.admission for e in ordered).items())),
            "route_mix": dict(sorted(collections.Counter(e.route for e in ordered).items())),
            "weakest_link": None if weakest is None else {
                "verification": "V%d" % weakest[0] if weakest[0] else None,
                "admission": {v: k for k, v in ADMISSION_ORDER.items()}.get(weakest[1]),
                "stmt_ids": sorted(e.stmt_id for e in ordered
                                   if (VERIFICATION_ORDER.get(e.verification, 0), ADMISSION_ORDER.get(e.admission, -1)) == weakest)},
            "pmids": sorted({e.pmid for e in ordered if e.pmid}),
        }
        core = [rec["question"], rec["state"], rec["origin_stmt_id"], rec["nodes"], [s["stmt_ids"] for s in step_rows]]
        rec["path_id"] = "P-" + hashlib.sha256(dumps_line(core).encode("utf-8")).hexdigest()[:16]
        return rec

    # ------------------------------------------------------------ reachability (gap register)
    def reach(self, start):
        init =(start.node, start.level, node_place(start.node), False, False, False)
        best = {init: 0}
        dq = collections.deque([init])
        while dq:
            st = dq.popleft()
            u, level, place, last_up, last_phos, short = st
            h = best[st]
            for kind, v, s, nl, np_, tr, cost, extra in self.branches(u, level, place, start.state, h, last_up, last_phos,
                                                                       frozenset(), use_bound=False):
                if v == start.node:
                    continue
                if kind == "STATEMENT":
                    nxt = (v, nl, np_, False, any(e.relation in ("PHOSPHORYLATES", "DEPHOSPHORYLATES") for e in extra),
                           short or tr == "SKIP")
                else:
                    nxt = (v, nl, np_, extra == "UP", False, short)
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
        for (v, level, _p, _u, _ph, short) in best:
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


def path_sort_key(p):
    return (p["start"], p["end"], "|".join(p["nodes"]), "|".join(",".join(s["stmt_ids"]) for s in p["steps"]),
            p["question"], p["state"], p["origin_stmt_id"] or "")
