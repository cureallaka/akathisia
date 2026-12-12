"""P5y engine v2: the search (HANDOFF-2026-10-07 P5; engine-x-v2.json `changes`, `outputs_added`). v1's deterministic
depth-first search (search.py, imported unchanged: branching order, hop cap 8, family, place, scope and state-v1.2
rules, the lower-bound pruning, the 10,000 path cap per start and state, reach()) with v2's rules:
- the v2 levels (Levels2: L2-L4 repeat; skips allowed), the v2 state rule (EARLY_WITHDRAWAL: the first step from the
  drug is an EARLY_WITHDRAWAL statement) and the PROJECTS_TO step sign (UNKNOWN);
- paths with the same node sequence and the same step signs are one path, listing every parallel statement and every
  context place (changes.parallel_merge; the P5x place-split defect). The search still branches by level and place,
  as v1 does, so the place rule sees each statement's own place; its paths are merged per start afterwards. On a
  merged path a node's level is the lowest its paths give it: only the node after the start drug can differ (L1 when
  any parallel statement is a drug-target statement, else L2), and every later step stays valid. The path cap counts
  paths before the merge;
- each path records its class, skipped and missing levels, its start's basis and sign, each statement's clearance flag,
  and the counter-evidence beside each step (the cleared statements of other polarities between the same two nodes).
Step transitions on a path: NEXT (one level up), REPEAT (same level, L2-L4), SKIP (one or more levels skipped), START
(the adaptation that begins a LATE_WITHDRAWAL path).
"""
import collections
import hashlib

import graph2  # noqa: F401  (puts engine v1's modules on the import path)
from graph import LABEL, dumps_line, node_kind
from levels import LEVEL_NAMES, place_after
from levels2 import path_class, skipped
from search import ADMISSION_ORDER, INF, PATH_CAP, REFUSED, VERIFICATION_ORDER, Searcher, Start, path_sort_key  # noqa: F401
from states2 import TONE, step_allowed, step_sign


class Start2(Start):
    """v1's Start plus the start's basis (A_SEED, CHEMBL_MECHANISM, GTOPDB_ACTION, TARGET, LASTING_ADAPTATION) and,
    for Q3 drug starts, its sign (+1 agonist or partial agonist, -1 antagonist or inverse agonist, else UNKNOWN)."""

    def __init__(self, question, state, node, level, focus=None, origin=None, first_sign="+1", basis=(), start_sign=None):
        super().__init__(question, state, node, level, focus, origin, first_sign)
        self.basis = tuple(basis)
        self.start_sign = start_sign


class Searcher2(Searcher):
    def branches(self, u, level, place, state, hops, last_up, last_phos, visited, use_bound=True):
        """v1's branches (search.py) with the v2 state rule and step sign; the level rule comes from Levels2."""
        from_kind = node_kind(u)
        groups, order = {}, []
        for e in self.g.edges_from(u):
            v = e.dst
            if v in visited or not step_allowed(e, state, from_kind):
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

    # ------------------------------------------------------------ paths: v1's search, then the merge
    def record(self, start, nodes, levels, steps, net_sign, hops):
        """Called by v1's paths() for each path found: a raw copy, merged and built after the search."""
        return (list(nodes), list(levels), [dict(st, edges=list(st["edges"])) for st in steps], net_sign, hops)

    def paths(self, start):
        raw, capped = super().paths(start)
        groups = {}
        for r in raw:
            groups.setdefault((tuple(r[0]), tuple(st["sign"] for st in r[2])), []).append(r)
        return [self.build(start, grp) for grp in groups.values()], capped

    def step_row(self, st, transition):
        edges = sorted(st["edges"], key=lambda e: e.key())
        return {"kind": st["kind"], "from": st["from"], "to": st["to"], "sign": st["sign"], "transition": transition,
                "hop": st["hop"], "relations": sorted({e.relation for e in edges}), "stmt_ids": sorted({e.stmt_id for e in edges}),
                "flags": {e.stmt_id: self.g.flag.get(e.stmt_id) for e in edges},
                "context_places": sorted({e.ctx_place for e in edges if e.ctx_place}),
                "counter_evidence": [dict(c) for c in self.g.counter.get((st["from"], st["to"]), [])]}

    def build(self, start, grp):
        nodes, net_sign = grp[0][0], grp[0][3]
        levels = [min(r[1][i] for r in grp) for i in range(len(nodes))]
        hops = min(r[4] for r in grp)
        steps = []
        for i, st0 in enumerate(grp[0][2]):
            edges = {}
            for r in grp:
                for e in r[2][i]["edges"]:
                    edges.setdefault(e.key(), e)
            steps.append(dict(st0, edges=[edges[k] for k in sorted(edges)]))
        k = 1 if start.origin is not None else 0  # a LATE_WITHDRAWAL path's steps[0] is its adaptation
        rows = [self.step_row(steps[0], "START")] if k else []
        skips, skipped_levels, l1_skip = [], set(), False
        for i, st in enumerate(steps[k:]):  # step i joins nodes[i] and nodes[i + 1]
            a, b = levels[i], levels[i + 1]
            tr = "SKIP" if b > a + 1 else ("REPEAT" if b == a else "NEXT")
            if tr == "SKIP":
                skips.append(f"{LEVEL_NAMES[a]}>{LEVEL_NAMES[b]}")
                skipped_levels.update(skipped(a, b))
                l1_skip = l1_skip or (a == 0 and b == 2 and node_kind(nodes[i + 1]) in ("CHEBI", "GO")
                                      and any(self.lv.is_drug_target(e) for e in st["edges"]))
            rows.append(self.step_row(st, tr))
        cls, missing = path_class(levels, levels[0])
        stmts = {}
        for st in steps:
            for e in st["edges"]:
                stmts.setdefault(e.stmt_id, e)
        ordered = [stmts[s] for s in sorted(stmts)]
        rank = lambda e: (VERIFICATION_ORDER.get(e.verification, 0), ADMISSION_ORDER.get(e.admission, -1))  # noqa: E731
        weakest = min((rank(e) for e in ordered), default=None)
        flags = collections.Counter(self.g.flag.get(e.stmt_id) for e in ordered)
        through = None
        if start.focus is not None:
            through = nodes[0] in start.focus or (len(nodes) > 1 and nodes[1] in start.focus)
        rec = {
            "label": LABEL, "question": start.question, "state": start.state, "start": start.node,
            "start_level": LEVEL_NAMES[start.level], "start_basis": list(start.basis), "start_sign": start.start_sign,
            "end": nodes[-1], "origin_stmt_id": start.origin.stmt_id if start.origin else None,
            "nodes": list(nodes), "levels": [LEVEL_NAMES[lv] for lv in levels], "steps": rows,
            "stmt_ids": sorted(stmts), "net_sign": net_sign, "hops": hops,
            "class": cls, "missing_levels": [LEVEL_NAMES[lv] for lv in missing], "skips": skips,
            "skipped_levels": [LEVEL_NAMES[lv] for lv in sorted(skipped_levels)],
            "l1_skipped_non_protein_target": l1_skip, "through_focus": through,
            "species": sorted({e.species for e in ordered}),
            "verification_mix": dict(sorted(collections.Counter(e.verification for e in ordered).items())),
            "admission_mix": dict(sorted(collections.Counter(e.admission for e in ordered).items())),
            "route_mix": dict(sorted(collections.Counter(e.route for e in ordered).items())),
            "flag_mix": dict(sorted(flags.items())), "rests_on_cleared_j1_s": flags.get("CLEARED_J1_S", 0) > 0,
            "counter_evidence_stmt_ids": sorted({c["stmt_id"] for r in rows for c in r["counter_evidence"]}),
            "weakest_link": None if weakest is None else {
                "verification": "V%d" % weakest[0] if weakest[0] else None,
                "admission": {v: k_ for k_, v in ADMISSION_ORDER.items()}.get(weakest[1]),
                "stmt_ids": sorted(e.stmt_id for e in ordered if rank(e) == weakest)},
            "pmids": sorted({e.pmid for e in ordered if e.pmid}),
        }
        core = [rec["question"], rec["state"], rec["start"], rec["origin_stmt_id"], rec["nodes"], [r["sign"] for r in rows]]
        rec["path_id"] = "P-" + hashlib.sha256(dumps_line(core).encode("utf-8")).hexdigest()[:16]
        return rec

    # ------------------------------------------------------------ reachability (gap register)
    def reach2(self, start):
        """v1's reach() (a breadth-first search under the same rules, without the no-revisit condition), its keys
        renamed for v2: the furthest level by steps that skip nothing, and with skips."""
        r = self.reach(start)
        return {"furthest_level_stepwise": r["furthest_level_full"], "furthest_level_with_skips": r["furthest_level_with_shortcuts"],
                "missing_transition": r["missing_transition"], "nodes_by_level_stepwise": r["nodes_by_level_full"],
                "nodes_by_level_with_skips": r["nodes_by_level_with_shortcuts"]}
