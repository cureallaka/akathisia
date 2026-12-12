"""P5s engine v6: strata and the VIA table (HANDOFF-2026-10-08f P2; registry/engine-x-v6.json `lanes`, `outputs`).
Engine v5's search (search5.Searcher5, and through it v4's to v1's) is imported unchanged and every path rule holds:
the branching, hop cap, level, place, state, scope, family, BINDS, bridge and AMOUNT_TO_ENTITY rules, the no-revisit
condition, v2's merge of parallel statements (one path per node sequence, step signs and bridge steps) and v5's path
record. Engine v6 changes what is enumerated and how it is filed, never which paths exist.

- Lane (engine-x-v6 `lanes`): the set of a path's flags, BRIDGED (any bridge step, v4's ACTIVITY_MEASURES junctions
  included), MULTI_READOUT (v4's construct_step_multi), NECESSITY and SUFFICIENCY (v5's sn_flags); HEADLINE is the
  empty set. The lane's name joins its flags with "+" in that order (lane_name).
- Product states. For one start, a 0-1 breadth-first search over v4's node states (node, level, place, family,
  pairing, AMOUNT_TO_ENTITY binding), each times the sign so far, the levels visited (and those visited since the last
  AMOUNT_TO_ENTITY landing, v4's I-6), the BRIDGED flag, the NECESSITY/SUFFICIENCY flags and, at a merged activity
  node, the original ends of the step into it (the ACTIVITY_MEASURES junction); without the no-revisit condition. A
  step into an end is a terminal: its stratum key (end, class, net sign, lane) is computed exactly as v2's to v5's
  build computes them for that one walk.
- A stratum (question, state, start, end, class, net sign, lane) is searched alone: a backward 0-1 search from its
  terminals gives each product state's fewest hops to it, and a depth-first enumeration of simple paths (no node
  revisited) keeps only steps that can still end in it within the hop cap. A step is one extension of a partial path;
  at most STEP_BOUND (100,000) per stratum. Within the bound the stratum's paths are counted (distinct v2 merge groups);
  past it the count is "more than" the bound and a best-first search (fewest hops first, the same bound on expansions)
  certifies the shortest paths instead. Each stratum lists its paths in order of hop count, then the stmt_id sequence
  (each step's stmt_ids joined), then path_id, at most LIST_CAP (25).
- Every listed path is v5's record: all raw variants along its node sequence, step signs and bridge steps are found
  (variants()) and merged by v5's build, so a listed path is byte for byte the record engine v5 would build. A record
  whose merged class or lane differs from its stratum's (possible only when variants merge, logged interpretation
  I6-2) is filed under its own stratum and counted as moved.
- VIA (engine-x-v6 `outputs.via`): for each question, state, start and construct, every node at L3 (cell population)
  or L4 (circuit) that lies on a SIGNED path, by lane, with the sign at the node (start to node) and the net sign;
  found by forward and backward reachability over the product states, then verified by one shortest exemplar: the
  shortest walk through the node when it revisits no node, else a best-first search for the shortest simple path
  through it (STEP_BOUND expansions). A node with no simple exemplar within the bound is not a VIA row; it is counted.
"""
import collections
import heapq
import itertools

import v6path  # noqa: F401  (first: the import path)
from graph import node_place
from levels import LEVEL_NAMES
from levels2 import CLASS_LEVELS
from search import INF
from search4 import PHOS, merged_activity
from search5 import Searcher5
from states import multiply
from states3 import sign_table

STEP_BOUND = 100000  # engine-x-v6 outputs.strata: steps per stratum
LIST_CAP = 25        # engine-x-v6 outputs.strata: paths listed per stratum
LANE_FLAGS = ("BRIDGED", "MULTI_READOUT", "NECESSITY", "SUFFICIENCY")
HEADLINE = "HEADLINE"
CLASS_ORDER = {"FULL": 0, "PARTIAL": 1, "SHORTCUT": 2}
VIA_LEVELS = (3, 4)
SN_BIT = {"NECESSITY": 1, "SUFFICIENCY": 2}


def lane_name(flags):
    fl = [f for f in LANE_FLAGS if f in set(flags)]
    return "+".join(fl) if fl else HEADLINE


def lane_flags_of(lane):
    return [] if lane == HEADLINE else lane.split("+")


def record_lane(rec):
    """engine-x-v6 lane of a v5 path record."""
    fl = set()
    if rec.get("bridged"):
        fl.add("BRIDGED")
    if rec.get("construct_step_multi"):
        fl.add("MULTI_READOUT")
    for f in rec.get("sn_flags") or ():
        fl.update(x for x in f.split("+") if x)
    return lane_name(fl)


def record_key(rec):
    return (rec["end"], rec["class"], rec["net_sign"], record_lane(rec))


def step_seq(rec):
    return tuple(",".join(st["stmt_ids"]) for st in rec["steps"])


def listing_key(rec):
    """hop count, then the stmt_id sequence, then path_id (engine-x-v6 outputs.strata)."""
    return (rec["hops"], step_seq(rec), rec["path_id"])


def sn_bits(g, edges):
    b = 0
    for e in edges:
        for f in (g.sn.get(e.stmt_id) or "").split("+"):
            b |= SN_BIT.get(f, 0)
    return b


def level_bit(nl):
    return (1 << nl) if nl in CLASS_LEVELS else 0


class Stop(Exception):
    pass


class Product:
    """One start's product states (module docstring): `states` (id -> state tuple), `fwd` (id -> fewest hops),
    `pred` (id -> (previous id, branch id) on a fewest-hops walk), `trans` (id -> [(target, cost, branch id)], target a
    state id or a terminal key), `branches` (branch id -> v4 branch tuple), `keys` (terminal keys, sorted)."""

    def __init__(self):
        self.states, self.index, self.fwd, self.pred, self.trans, self.branches, self.bindex = [], {}, [], [], [], [], {}
        self.keys = set()

    def sid(self, st):
        i = self.index.get(st)
        if i is None:
            i = self.index[st] = len(self.states)
            self.states.append(st)
            self.fwd.append(INF)
            self.pred.append(None)
            self.trans.append(None)
        return i

    def bid(self, br):
        k = (br[0], br[1], br[2], br[3], br[4], br[5], br[6], br[7] if isinstance(br[7], str) else tuple(e.key() for e in br[7]))
        i = self.bindex.get(k)
        if i is None:
            i = self.bindex[k] = len(self.branches)
            self.branches.append(br)
        return i


class Searcher6(Searcher5):
    def __init__(self, graph, levels, ends, step_bound=STEP_BOUND, list_cap=LIST_CAP, **kw):
        super().__init__(graph, levels, ends, **kw)
        self.step_bound, self.list_cap = step_bound, list_cap

    # ------------------------------------------------------------ product states
    def _all_branches(self, start, b, memo):
        if b not in memo:
            u, level, place, lu, lp, bound = b
            memo[b] = list(self.branches(u, level, place, start.state, 0, lu, lp, frozenset(), use_bound=False, bound=bound))
        return memo[b]

    def initial_state(self, start):
        b0 = (start.node, start.level, node_place(start.node), False, False, None)
        sg0 = start.first_sign if start.origin is not None else "+1"
        sn0, ins0 = 0, None
        if start.origin is not None:
            sn0 = sn_bits(self.g, [start.origin])
            if merged_activity(start.node):
                ins0 = frozenset({self.g.original_end(start.origin, "object")})
        return (b0, sg0, 0, None, False, sn0, ins0)

    def step_state(self, start, P, br):
        """(next product state or None, terminal key or None) after branch `br` from product state P."""
        b, sg, seen, land, bridged, sn, ins = P
        kind, v, s, nl, np_, tr, _cost, extra = br
        nb = self.next_state(kind, v, nl, np_, tr, extra)
        nb = nb[:5] + nb[6:]
        nsg = multiply(sg, s)
        edges = extra if kind == "STATEMENT" else ()
        nbr = bridged or kind == "BRIDGE"
        if ins and edges:
            outs = {self.g.original_end(e, "subject") for e in edges}
            if outs and not (ins & outs):
                nbr = True
        nsn = sn | sn_bits(self.g, edges)
        if v in self.ends:
            if b[0] == start.node:
                cls = "SHORTCUT"
            else:
                missing = any(lv > start.level and not seen & (1 << lv) for lv in CLASS_LEVELS)
                after = land is not None and any(lv > land[0] and not land[1] & (1 << lv) for lv in CLASS_LEVELS)
                cls = "PARTIAL" if (missing or after) else "FULL"
            multi = bool(edges) and all(e.stmt_id in self.g.multi for e in edges)
            flags = (["BRIDGED"] if nbr else []) + (["MULTI_READOUT"] if multi else []) + \
                    [f for f, bit in SN_BIT.items() if nsn & bit]
            return None, (v, cls, nsg, lane_name(flags))
        nseen = seen | level_bit(nl)
        if kind == "BRIDGE" and extra == "AMOUNT_TO_ENTITY":
            nland = (nl, 0)
        elif land is not None:
            nland = (land[0], land[1] | level_bit(nl))
        else:
            nland = None
        nins = None
        if merged_activity(v):
            nins = frozenset({self.g.original_end(e, "object") for e in edges}) | (frozenset({v}) if kind == "BRIDGE" else frozenset())
        return (nb, nsg, nseen, nland, nbr, nsn, nins), None

    def product(self, start):
        """One start's Product (forward 0-1 search over product states within the hop cap)."""
        self._start = start
        try:
            pg, memo, H = Product(), {}, self.hop_cap
            i0 = pg.sid(self.initial_state(start))
            pg.fwd[i0] = 0
            dq, done = collections.deque([i0]), set()
            while dq:
                i = dq.popleft()
                if i in done:
                    continue
                done.add(i)
                P, h = pg.states[i], pg.fwd[i]
                out = []
                for br in self._all_branches(start, P[0], memo):
                    v, cost = br[1], br[6]
                    if v == start.node or h + cost > H or h + cost + self.dist.get(v, INF) > H:
                        continue
                    nxt, key = self.step_state(start, P, br)
                    bi = pg.bid(br)
                    if key is not None:
                        out.append((key, cost, bi))
                        pg.keys.add(key)
                        continue
                    j = pg.sid(nxt)
                    out.append((j, cost, bi))
                    if h + cost < pg.fwd[j]:
                        pg.fwd[j] = h + cost
                        pg.pred[j] = (i, bi)
                        (dq.appendleft if cost == 0 else dq.append)(j)
                pg.trans[i] = out
            pg.keys = sorted(pg.keys, key=key_order)
            pg.rev = collections.defaultdict(list)
            pg.term = collections.defaultdict(list)
            for i, out in enumerate(pg.trans):
                for tgt, cost, bi in out or ():
                    if isinstance(tgt, tuple):
                        pg.term[tgt].append((i, cost, bi))
                    else:
                        pg.rev[tgt].append((i, cost, bi))
            return pg
        finally:
            self._start = None

    def backward(self, pg, seeds):
        """(dist, succ): fewest hops from each product state to the seeds ({state id: (hops, succ entry)}), and the
        next step on such a walk; a bucketed 0-1 search over the reversed product transitions."""
        H = self.hop_cap
        dist, succ = {}, {}
        buckets = [[] for _ in range(H + 1)]
        for i, (d, nx) in sorted(seeds.items()):
            if d <= H and d < dist.get(i, INF):
                dist[i], succ[i] = d, nx
                buckets[d].append(i)
        for d in range(H + 1):
            k = 0
            while k < len(buckets[d]):
                j = buckets[d][k]
                k += 1
                if dist.get(j) != d:
                    continue
                for i, cost, bi in pg.rev.get(j, ()):
                    nd = d + cost
                    if nd <= H and nd < dist.get(i, INF):
                        dist[i], succ[i] = nd, (j, bi)
                        buckets[nd].append(i)
        return dist, succ

    def to_key(self, pg, key):
        seeds = {}
        for i, cost, bi in pg.term.get(key, ()):
            if cost < seeds.get(i, (INF,))[0]:
                seeds[i] = (cost, (key, bi))
        return self.backward(pg, seeds)

    # ------------------------------------------------------------ raw paths of one stratum
    def _raw_of(self, start, pg, chain):
        """(merge key, hops, raw stmt_id sequence) of a chain [(state id, branch id), ...] from the initial state."""
        nodes, signs, bridges, seq = [start.node], [], [], []
        if start.origin is not None:
            signs.append(start.first_sign)
            bridges.append("")
            seq.append(start.origin.stmt_id)
        hops = 0
        for _i, bi in chain:
            kind, v, s, _nl, _np, _tr, cost, extra = pg.branches[bi]
            nodes.append(v)
            signs.append(s)
            bridges.append(extra if kind == "BRIDGE" else "")
            seq.append(",".join(sorted({e.stmt_id for e in extra})) if kind == "STATEMENT" else "")
            hops += cost
        return (tuple(nodes), tuple(signs), tuple(bridges)), hops, tuple(seq)

    def count_stratum(self, start, pg, key, rem):
        """(groups {merge key: (hops, raw seq)}, finished, steps): depth-first enumeration of the stratum's simple paths
        within the step bound."""
        H, bound = self.hop_cap, self.step_bound
        groups, visited, chain, steps = {}, {start.node}, [], [0]

        def dfs(i, h):
            for tgt, cost, bi in pg.trans[i] or ():
                v = pg.branches[bi][1]
                if v in visited:
                    continue
                nh = h + cost
                if isinstance(tgt, tuple):
                    if tgt != key or nh > H:
                        continue
                elif nh + rem.get(tgt, INF) > H:
                    continue
                steps[0] += 1
                if steps[0] > bound:
                    raise Stop
                chain.append((tgt, bi))
                if isinstance(tgt, tuple):
                    mk, hops, seq = self._raw_of(start, pg, chain)
                    old = groups.get(mk)
                    if old is None or (hops, seq) < old:
                        groups[mk] = (hops, seq)
                else:
                    visited.add(v)
                    dfs(tgt, nh)
                    visited.discard(v)
                chain.pop()

        try:
            dfs(0, 0)
            return groups, True, steps[0]
        except Stop:
            return groups, False, bound

    def shortest_stratum(self, start, pg, key, rem, through=None):
        """(groups popped {merge key: (hops, raw seq)}, finished, expansions): best-first search over simple paths in
        order of (hops lower bound, stmt_id sequence so far); the walk distance `rem` is an admissible, consistent bound,
        and a sequence prefix never sorts after its completions, so complete paths come off the heap in exactly the
        listing order (hops, then the stmt_id sequence). It stops once LIST_CAP merge groups are out and nothing left
        could tie the last of them, when the heap is empty, or at the step bound (expansions). `through` = (node, sign at
        node, walk distance via the node) restricts to paths through that node with that sign (VIA exemplars)."""
        H, bound, cap = self.hop_cap, self.step_bound, self.list_cap
        tie = itertools.count()
        found, heap = {}, []

        def at_through(i):
            P = pg.states[i]
            return P[0][0] == through[0] and P[0][1] in VIA_LEVELS and P[1] == through[1]

        def h_of(i, passed):
            return rem.get(i, INF) if passed else through[2].get(i, INF)

        seq0 = (start.origin.stmt_id,) if start.origin is not None else ()
        p0 = through is None or at_through(0)
        f0 = h_of(0, p0)
        if f0 <= H:
            heapq.heappush(heap, (f0, seq0, next(tie), 0, 0, None, p0))
        expansions, last = 0, None
        while heap:
            if last is not None and heap[0][:2] > last:
                break
            f, seq, t, h, i, link, passed = heapq.heappop(heap)
            if isinstance(i, tuple):  # a complete path
                chain = []
                x = link
                while x is not None:
                    chain.append((x[1], x[2]))
                    x = x[0]
                chain.reverse()
                mk, hops, rseq = self._raw_of(start, pg, chain)
                if mk not in found:
                    found[mk] = (hops, rseq)
                    if len(found) >= cap and last is None:
                        last = (f, seq)
                continue
            expansions += 1
            if expansions > bound:
                heapq.heappush(heap, (f, seq, t, h, i, link, passed))
                break
            onpath = {start.node}
            x = link
            while x is not None:
                onpath.add(pg.branches[x[2]][1])
                x = x[0]
            for tgt, cost, bi in pg.trans[i] or ():
                br = pg.branches[bi]
                if br[1] in onpath:
                    continue
                nh = h + cost
                nseq = seq + ((",".join(sorted({e.stmt_id for e in br[7]})) if br[0] == "STATEMENT" else ""),)
                if isinstance(tgt, tuple):
                    if tgt != key or nh > H or not passed:
                        continue
                    heapq.heappush(heap, (nh, nseq, next(tie), nh, tgt, (link, tgt, bi), passed))
                    continue
                np_ = passed or at_through(tgt)
                hv = h_of(tgt, np_)
                if nh + hv > H:
                    continue
                heapq.heappush(heap, (nh + hv, nseq, next(tie), nh, tgt, (link, tgt, bi), np_))
        return found, not heap, min(expansions, bound)

    # ------------------------------------------------------------ v5's record of one merge group
    def variants(self, start, mk):
        """Every raw path (v2's record tuple) along merge key mk = (nodes, step signs, bridge per step): v4's
        depth-first search restricted to that sequence, so the group is the one v4's paths() would merge."""
        nodes, signs, bridges = mk
        k = 1 if start.origin is not None else 0
        out, steps = [], []
        if start.origin is not None:
            steps.append({"kind": "ADAPTATION", "from": start.origin.src, "to": start.node, "edges": [start.origin],
                          "sign": start.first_sign, "transition": "START", "hop": 0})
        nd, lv, visited = [start.node], [start.level], {start.node}

        def dfs(j, u, level, place, hops, sign, last_up, last_phos, bound):
            target, si = nodes[j], j - 1 + k
            for kind, v, s, nl, np_, tr, cost, extra in self.branches(u, level, place, start.state, hops, last_up,
                                                                       last_phos, visited, True, bound):
                if v != target or s != signs[si] or (extra if kind == "BRIDGE" else "") != bridges[si]:
                    continue
                if kind == "STATEMENT":
                    steps.append({"kind": "STATEMENT", "from": u, "to": v, "edges": extra, "sign": s, "transition": tr, "hop": cost})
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

    def record6(self, start, mk):
        """v5's path record of merge group mk, with the engine-x-v6 lane (`lane`; v5's in `lane_v5`)."""
        self._start = start
        try:
            grp = self.variants(start, mk)
            if not grp:
                return None
            rec = self.build(start, grp)
        finally:
            self._start = None
        rec["lane_v5"] = rec["lane"]
        rec["lane"] = record_lane(rec)
        rec["lane_flags"] = lane_flags_of(rec["lane"])
        return rec

    # ------------------------------------------------------------ strata of one start
    def strata(self, start, pg=None):
        """(rows, records): one row per stratum of this start, its listed v5 records (path_id -> record)."""
        if start.node in self.ends:  # a start that is itself an end: v5's one zero-step path
            recs, _ = Searcher5.paths(self, start)
            for r in recs:
                r["lane_v5"], r["lane"] = r["lane"], record_lane(r)
                r["lane_flags"] = lane_flags_of(r["lane"])
            return [{"key": record_key(r), "count": 1, "finished": True, "steps": 0, "listing_steps": 0, "certified": 1,
                     "listed": [r], "moved_out": 0, "moved_in": 0} for r in recs], {r["path_id"]: r for r in recs}
        pg = pg or self.product(start)
        rows, records, moved = {}, {}, []
        for key in pg.keys:
            rem, _succ = self.to_key(pg, key)
            if rem.get(0, INF) > self.hop_cap:
                continue
            groups, finished, steps = self.count_stratum(start, pg, key, rem)
            listing_steps = 0
            if finished:
                cand = groups
            else:
                cand, _fin, listing_steps = self.shortest_stratum(start, pg, key, rem)
            chosen = self._choose(cand)
            listed, n_moved = [], 0
            for mk in chosen:
                rec = self.record6(start, mk)
                if rec is None:
                    continue
                if record_key(rec) != key:
                    moved.append(rec)
                    n_moved += 1
                    continue
                listed.append(rec)
            listed.sort(key=listing_key)
            rows[key] = {"key": key, "count": len(groups) if finished else None, "finished": finished, "steps": steps,
                         "listing_steps": listing_steps, "certified": len(cand), "listed": listed[:self.list_cap],
                         "moved_out": n_moved, "moved_in": 0}
        for rec in moved:  # I6-2: a merged record filed under its own stratum
            k = record_key(rec)
            row = rows.setdefault(k, {"key": k, "count": None, "finished": False, "steps": 0, "listing_steps": 0,
                                      "certified": 0, "listed": [], "moved_out": 0, "moved_in": 0})
            if all(r["path_id"] != rec["path_id"] for r in row["listed"]):
                row["listed"] = sorted(row["listed"] + [rec], key=listing_key)[:self.list_cap]
                row["moved_in"] += 1
        out = []
        for key in sorted(rows, key=key_order):
            row = rows[key]
            for r in row["listed"]:
                records[r["path_id"]] = r
            out.append(row)
        return out, records

    def _choose(self, cand):
        """The merge groups to build: the first LIST_CAP in (hops, raw stmt_id sequence) order, and any that tie the
        last of them exactly (a record's sequence differs from its raw one only when variants merge, I6-2)."""
        order = sorted(cand.items(), key=lambda kv: (kv[1], kv[0]))
        if len(order) <= self.list_cap:
            return [mk for mk, _ in order]
        cut = order[self.list_cap - 1][1]
        return [mk for mk, v in order if v <= cut]

    # ------------------------------------------------------------ the VIA table of one start
    def via(self, start, pg=None):
        """(rows, unverified): one row per (construct, node at L3 or L4, lane, sign at node, net sign) on a SIGNED
        path, with its shortest exemplar record; rows found by reachability but with no simple exemplar are counted."""
        if start.node in self.ends:
            return [], []
        pg = pg or self.product(start)
        H = self.hop_cap
        cands = collections.defaultdict(dict)  # row key -> {terminal key: (walk hops, state id)}
        for key in pg.keys:
            if sign_table(key[2]) != "SIGNED":
                continue
            rem, _succ = self.to_key(pg, key)
            for i, d in rem.items():
                P = pg.states[i]
                if P[0][1] not in VIA_LEVELS or pg.fwd[i] + d > H:
                    continue
                rk = (key[0], P[0][0], key[3], P[1], key[2])
                c = (pg.fwd[i] + d, i)
                if c < cands[rk].get(key, (INF,)):
                    cands[rk][key] = c
        by_key = collections.defaultdict(list)
        for rk, per in cands.items():
            for key, (L, i) in per.items():
                by_key[key].append((rk, L, i))
        walk = {}  # (row key, terminal key) -> record or None
        for key in sorted(by_key, key=key_order):
            _rem, succ = self.to_key(pg, key)
            for rk, _L, i in sorted(by_key[key]):
                walk[(rk, key)] = self._walk_exemplar(start, pg, key, i, succ)
        rows, unverified, searched = {}, [], 0
        for rk in sorted(cands):
            per = cands[rk]
            lmin = min(L for L, _i in per.values())
            got = [walk[(rk, k)] for k, (L, _i) in per.items() if walk.get((rk, k)) is not None]
            if not any(r["hops"] <= lmin for r in got):  # the shortest walk revisits a node: search each class's
                for key in sorted(per, key=key_order):
                    rem, _succ = self.to_key(pg, key)
                    searched += 1
                    r = self._search_exemplar(start, pg, key, rem, rk)
                    if r is not None:
                        got.append(r)
            if not got:
                unverified.append(rk)
                continue
            rows[rk] = min(got, key=listing_key)
        out = []
        for rk in sorted(rows):
            rec = rows[rk]
            end, node, lane, s_node, net = rk
            out.append({"end": end, "node": node, "level": rec["levels"][rec["nodes"].index(node)], "place": node_place(node),
                        "lane": lane, "lane_flags": lane_flags_of(lane), "sign_at_node": s_node, "net_sign": net,
                        "exemplar": rec})
        return out, {"unverified": sorted(unverified), "searched": searched}

    def _walk_exemplar(self, start, pg, key, i, succ):
        """The shortest walk through product state i into key's terminals, as a v5 record when it revisits no node."""
        back, j = [], i
        while pg.pred[j] is not None:
            p, bi = pg.pred[j]
            back.append((j, bi))
            j = p
        chain = list(reversed(back))
        j = i
        while True:
            nx = succ.get(j) if not isinstance(j, tuple) else None
            if nx is None:
                break
            tgt, bi = nx
            chain.append((tgt, bi))
            if isinstance(tgt, tuple):
                break
            j = tgt
        if not chain or not isinstance(chain[-1][0], tuple):
            return None
        mk, _hops, _seq = self._raw_of(start, pg, chain)
        if len(set(mk[0])) != len(mk[0]):
            return None
        return self._verified(start, mk, key, pg.states[i][0][0], pg.states[i][1])

    def _verified(self, start, mk, key, node, s_node):
        rec = self.record6(start, mk)
        if rec is None or record_key(rec)[2:] != key[2:] or rec["end"] != key[0] or node not in rec["nodes"]:
            return None
        if sign_at(rec, node, start) != s_node:
            return None
        return rec

    def _search_exemplar(self, start, pg, key, rem, rk):
        """Best-first search for the shortest simple path through rk's node with rk's sign at the node."""
        _end, node, _lane, s_node, _net = rk
        seeds = {}
        for i, P in enumerate(pg.states):
            if P[0][0] == node and P[0][1] in VIA_LEVELS and P[1] == s_node and i in rem:
                seeds[i] = (rem[i], None)
        if not seeds:
            return None
        via, _ = self.backward(pg, seeds)
        save = self.list_cap
        self.list_cap = 1
        try:
            cert, _fin, _n = self.shortest_stratum(start, pg, key, rem, through=(node, s_node, via))
        finally:
            self.list_cap = save
        for mk in self._choose(cert):
            rec = self._verified(start, mk, key, node, s_node)
            if rec is not None:
                return rec
        return None


def sign_at(rec, node, start):
    """The product of a record's step signs from the start (its adaptation included) to `node`."""
    j = rec["nodes"].index(node)
    k = 1 if start.origin is not None else 0
    s = "+1"
    for st in rec["steps"][:j + k]:
        s = multiply(s, st["sign"])
    return s


def key_order(key):
    end, cls, sign, lane = key
    return (end, CLASS_ORDER.get(cls, 9), sign, lane)


__all__ = ["CLASS_ORDER", "HEADLINE", "LANE_FLAGS", "LIST_CAP", "STEP_BOUND", "Searcher6", "key_order", "lane_flags_of",
           "lane_name", "listing_key", "record_key", "record_lane", "sign_at", "step_seq"]
