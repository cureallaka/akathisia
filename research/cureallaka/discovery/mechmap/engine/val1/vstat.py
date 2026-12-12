"""P5p validation layer: the statistic (HANDOFF-2026-10-11 P3; validation-v1.json `candidates`, `mapping_sets`,
`vectors`). Offline: no network call, no model call. It computes; it never scores or ranks.

Reachability over engine v8's search states, generalising engine v6's VIA table (search6.Searcher6.via) from L3 and L4
nodes to every candidate:
- For one start, engine v8's product (search8.Searcher8.product: v6's forward 0-1 search over product states, with the
  context rule's pending mask) and, for each terminal key (end, class, net sign, lane), v6's backward search to it
  (to_key). A product state i at node v lies on a start-to-end walk within the hop cap when fwd[i] + rem[i] <= cap.
- A walk is not yet a path: engine v8 lists only simple paths (no node revisited). A node counts for (start, end, net
  sign) only with a WITNESS: the shortest walk through its best state when that walk revisits no node (v6's
  _walk_exemplar), else a best-first search for the shortest simple path through any of its states into the key
  (v6's shortest_stratum with the through-condition widened from (node at L3/L4, sign) to the node at any level and
  sign), within v6's STEP_BOUND expansions. A node with a walk but no witness within the bound is UNVERIFIED and
  counted; it never counts. A witness is a chain engine v8's count_stratum would enumerate in that stratum.
- Candidates (validation-v1 `candidates`): nodes of kind protein, protein state, family, complex, chebi:, GO:, var:
  and proj: at L1 to L4 (their level in the product state) with a witness to a construct of some mapping set.
- Mapping sets (validation-v1 `mapping_sets`): ALL_M1, then one C-term's alternative swapped in at a time.
- Vector components per candidate and mapping set, every one reported and never combined: E_cause (CAUSE drugs with a
  SIGNED path of net sign +1 through the candidate to a construct the set assigns to a C-term; its trigger classes and
  per-C-term breakdown), E_treat (TREAT drugs, net -1), E_neg (CONTROL_CAUSE drugs, net +1), treat_control
  (CONTROL_TREAT drugs, net -1), the same counts over UNSIGNED paths, ambiguity (CAUSE drugs with both net signs),
  the lanes of each component's supporting paths, and per supporting drug one shortest exemplar path (weakest link,
  evidence mix, state profile).
- A drug's starts are the starts whose node is the drug (the lasting-adaptation starts are never a drug's: I9-6).
"""
import collections
import itertools

import val1path  # noqa: F401  (first: the import path)
from graph import node_kind
from search import INF
from search6 import STEP_BOUND, listing_key
from search8 import Searcher8
from states3 import sign_table

CAND_KINDS = frozenset({"PROTEIN", "STATE", "FAMILY", "COMPLEX", "CHEBI", "GO", "VAR", "PROJ"})
CAND_LEVELS = (1, 2, 3, 4)
ROLES = ("CAUSE", "TREAT", "CONTROL_CAUSE", "CONTROL_TREAT")
COMPONENTS = (("E_cause", "CAUSE", "+1"), ("E_treat", "TREAT", "-1"), ("E_neg", "CONTROL_CAUSE", "+1"),
              ("treat_control", "CONTROL_TREAT", "-1"))
SHORT = {"c:subjective-restlessness": "subjective", "c:objective-restless-movement": "objective",
         "c:relief-by-movement": "relief"}
UNSIGNED = "U"
ADAPTATION_RELATIONS = ("ADAPTS_UP", "ADAPTS_DOWN")


# ---------------------------------------------------------------- mapping sets
def mapping_sets(bridge):
    """name -> {C-term: construct}: ALL_M1, then '<short>:<Mk>' for each alternative (validation-v1 sets order)."""
    base = {c["c_term"]: c["mappings"]["M1"]["construct"] for c in bridge["c_terms"]}
    out = {"ALL_M1": dict(base)}
    for c in bridge["c_terms"]:
        for mk in sorted(m for m in c["mappings"] if m != "M1"):
            ms = dict(base)
            ms[c["c_term"]] = c["mappings"][mk]["construct"]
            out[f"{SHORT.get(c['c_term'], c['c_term'])}:{mk}"] = ms
    return out


def construct_ends(msets):
    return sorted({c for ms in msets.values() for c in ms.values()})


def is_candidate(node, level):
    return level in CAND_LEVELS and node_kind(node) in CAND_KINDS


def net_class(net):
    return net if sign_table(net) == "SIGNED" else UNSIGNED


# ---------------------------------------------------------------- the searcher: engine v8's, plus an avoided-node set
class Searcher9(Searcher8):
    """engine v8's searcher (unchanged rules) whose product never steps into a node of `avoid` (gates G10 and G11)."""

    def __init__(self, graph, levels, ends, rule=None, avoid=(), **kw):
        super().__init__(graph, levels, ends, rule=rule, **kw)
        self.avoid = frozenset(avoid)

    def _all_branches(self, start, b, memo):
        brs = super()._all_branches(start, b, memo)
        return [br for br in brs if br[1] not in self.avoid] if self.avoid else brs


def walk_chain(pg, i, succ):
    """The shortest walk through product state i into the key succ leads to, as a chain [(target, branch id)]."""
    back, j = [], i
    while pg.pred[j] is not None:
        p, bi = pg.pred[j]
        back.append((j, bi))
        j = p
    chain = list(reversed(back))
    j = i
    while True:
        nx = succ.get(j)
        if nx is None:
            break
        tgt, bi = nx
        chain.append((tgt, bi))
        if isinstance(tgt, tuple):
            break
        j = tgt
    return chain if chain and isinstance(chain[-1][0], tuple) else None


class Stop(Exception):
    pass


def simple_path(sr, start, pg, key, rem, via, passes, passed0=False, lo=0, bound=STEP_BOUND):
    """(chain, finished): a fewest-hops simple path (no node revisited) into `key` that passes the through point, by
    depth-first search over the product transitions with the admissible bound (`via` before the point, `rem` after
    it), first with the hop cap as budget (most answers are 'none'), then by iterative deepening from `lo` to the hops
    of the path found, so the chain returned has the fewest hops. passes(i, bi, tgt) says whether the step from state
    i along branch bi into tgt passes the point. At most `bound` steps in all (engine v6's STEP_BOUND): past it the
    answer is (None, False), never a path."""
    H = sr.hop_cap
    trans, branches = pg.trans, pg.branches
    count = [0]

    def run(budget):
        visited, chain = {start.node}, []

        def dfs(i, h, passed):
            for tgt, cost, bi in trans[i] or ():
                v = branches[bi][1]
                if v in visited:
                    continue
                nh = h + cost
                np_ = passed or passes(i, bi, tgt)
                if isinstance(tgt, tuple):
                    if tgt == key and np_ and nh <= budget:
                        chain.append((tgt, bi))
                        return True
                    continue
                if nh + (rem.get(tgt, INF) if np_ else via.get(tgt, INF)) > budget:
                    continue
                count[0] += 1
                if count[0] > bound:
                    raise Stop
                visited.add(v)
                chain.append((tgt, bi))
                if dfs(tgt, nh, np_):
                    return True
                chain.pop()
                visited.discard(v)
            return False
        return list(chain) if dfs(0, 0, passed0) else None

    try:
        ch = run(H)
        if ch is None:
            return None, True
        hops = sum(pg.branches[bi][6] for _t, bi in ch)
        for budget in range(max(lo, 0), hops):
            c2 = run(budget)
            if c2 is not None:
                return c2, True
        return ch, True
    except Stop:
        return None, False


def chain_info(sr, start, pg, chain):
    """(merge key, hops, raw stmt_id sequence, simple?) of a chain."""
    mk, hops, seq = sr._raw_of(start, pg, chain)
    return mk, hops, seq, len(set(mk[0])) == len(mk[0])


# ---------------------------------------------------------------- one start
class StartReach:
    """One start's witnesses. `nodes`: node -> {(end, net): (hops, seq, merge key)}; `lanes`: (node, end, net) ->
    lanes; `ends`: (end, net) -> (hops, seq, merge key) of the shortest simple path to the end; `end_lanes`;
    `unverified`: (node, end, net) with a walk and no witness within the bound."""

    def __init__(self, start):
        self.start = start
        self.nodes = collections.defaultdict(dict)
        self.lanes = collections.defaultdict(set)
        self.ends, self.end_lanes = {}, collections.defaultdict(set)
        self.unverified = set()
        self.walk_checks = self.searches = 0


def better(old, new):
    return old is None or (new[0], new[1]) < (old[0], old[1])


def reach_start(sr, start, ends_of_interest=None, nodes=True, bound=STEP_BOUND):
    """StartReach of one start (module docstring). ends_of_interest: only terminal keys whose end is in the set."""
    out = StartReach(start)
    if start.node in sr.ends:
        return out
    pg = sr.product(start)
    H = sr.hop_cap
    by_node = collections.defaultdict(list)
    for j, P in enumerate(pg.states):
        by_node[P[0][0]].append(j)
    for key in pg.keys:
        end, _cls, net, lane = key
        if ends_of_interest is not None and end not in ends_of_interest:
            continue
        rem, succ = sr.to_key(pg, key)
        if rem.get(0, INF) > H:
            continue
        nc = net_class(net)
        # the end itself: a simple path into the key
        ch = walk_chain(pg, 0, succ)
        found = None
        if ch is not None:
            mk, hops, seq, simple = chain_info(sr, start, pg, ch)
            if simple:
                found = (hops, seq, mk)
        if found is None:
            ch, _fin = simple_path(sr, start, pg, key, rem, rem, lambda i, bi, t: True, True, rem.get(0, 0), bound)
            if ch is not None:
                mk, hops, seq, _s = chain_info(sr, start, pg, ch)
                found = (hops, seq, mk)
        if found is None:
            continue  # no simple path into this key at all
        if better(out.ends.get((end, nc)), found):
            out.ends[(end, nc)] = found
        out.end_lanes[(end, nc)].add(lane)
        if not nodes:
            continue
        best = {}
        for i, d in rem.items():
            P = pg.states[i]
            v, lv = P[0][0], P[0][1]
            if not is_candidate(v, lv):
                continue
            L = pg.fwd[i] + d
            if L <= H and (v not in best or L < best[v][0]):
                best[v] = (L, i)
        for v, (L, i) in sorted(best.items()):
            w = None
            known = out.nodes[v].get((end, nc)) if v in out.nodes else None
            if lane in out.lanes.get((v, end, nc), ()) and known is not None and known[0] <= L:
                continue  # this lane is witnessed and no path of this key can be shorter (L is a lower bound)
            ch = walk_chain(pg, i, succ)
            out.walk_checks += 1
            if ch is not None:
                mk, hops, seq, simple = chain_info(sr, start, pg, ch)
                if simple:
                    w = (hops, seq, mk)
            if w is None:
                seeds = {j: (rem[j], None) for j in by_node[v] if j in rem}
                via, _ = sr.backward(pg, seeds)
                out.searches += 1
                at_v = set(by_node[v])
                ch, fin = simple_path(sr, start, pg, key, rem, via,
                                      lambda i, bi, t, at_v=at_v: not isinstance(t, tuple) and t in at_v, 0 in at_v, L, bound)
                if ch is not None:
                    mk, hops, seq, _s = chain_info(sr, start, pg, ch)
                    w = (hops, seq, mk)
                elif not fin:
                    out.unverified.add((v, end, nc))
            if w is None:
                continue
            if better(out.nodes[v].get((end, nc)), w):
                out.nodes[v][(end, nc)] = w
            out.lanes[(v, end, nc)].add(lane)
    for k in [k for k in out.unverified if k[1:] in out.nodes.get(k[0], {})]:
        out.unverified.discard(k)  # found under another class or lane of the same (end, net)
    return out


# ---------------------------------------------------------------- labels and the per-drug reach
def drug_of(st):
    """The drug a start belongs to, or None (a lasting-adaptation start, a target start)."""
    if getattr(st, "start_kind", None) == "LASTING_ADAPTATION" or node_kind(st.node) != "DRUG":
        return None
    return st.node


def per_drug(reaches):
    """drug -> node -> set of (end, net class, state): the per-drug reachability N2 permutes over (no label read)."""
    R = collections.defaultdict(lambda: collections.defaultdict(set))
    for sr_ in reaches:
        d = drug_of(sr_.start)
        if d is None:
            continue
        for v, per in sr_.nodes.items():
            for (end, nc) in per:
                R[d][v].add((end, nc, sr_.start.state))
    return R


def candidates_of(reaches, msets):
    """Sorted candidate ids with their kinds: nodes with a witness to a construct of some mapping set, from any start."""
    ends = set(construct_ends(msets))
    kinds = {}
    for r in reaches:
        for v, per in r.nodes.items():
            if any(e in ends for (e, _n) in per):
                kinds[v] = node_kind(v)
    return dict(sorted(kinds.items()))


def counts_for_breadth(c):
    """validation-amendment-1 other_classes: only the named trigger classes count toward G5 and the shortlist's
    two-class criterion; an OTHER:<chembl id> class is reported and never counts (NONE never counts either)."""
    return c != "NONE" and not str(c).startswith("OTHER:")


def two_class_breadth(pairs):
    """True when two distinct trigger classes are witnessed by two distinct drugs (I9-9): pairs is a set of
    (drug, class); a system of two distinct representatives. OTHER classes never count (validation-amendment-1)."""
    by_class = collections.defaultdict(set)
    for d, c in pairs:
        if counts_for_breadth(c):
            by_class[c].add(d)
    cls = sorted(by_class)
    for a, b in itertools.combinations(cls, 2):
        A, B = by_class[a], by_class[b]
        if any(x != y for x in A for y in B):
            return True
    return False


def components(R, labels, trig, msets, cands):
    """{(candidate, mapping set): components} from the per-drug reach R and a labelling (drug -> roles). Counts and id
    lists only; the null statistic and the real one share this function. trig: drug -> state -> classes."""
    out = {}
    by_drug_role = {r: sorted(d for d, rs in labels.items() if r in rs) for r in ROLES}
    for m, ms in msets.items():
        ends = {c: [t for t, cc in ms.items() if cc == c] for c in set(ms.values())}
        for v in cands:
            row = {}
            for comp, role, sign in COMPONENTS:
                sup, uns, terms, cls_pairs = set(), set(), collections.defaultdict(set), set()
                for d in by_drug_role[role]:
                    for (end, nc, state) in R.get(d, {}).get(v, ()):
                        if end not in ends:
                            continue
                        if nc == sign:
                            sup.add(d)
                            for t in ends[end]:
                                terms[t].add(d)
                            if role == "CAUSE":
                                for c in trig.get(d, {}).get(state, ["NONE"]):
                                    cls_pairs.add((d, c))
                        elif nc == UNSIGNED:
                            uns.add(d)
                row[comp] = len(sup)
                row[comp + "_drugs"] = sorted(sup)
                row[comp + "_unsigned"] = len(uns)
                if role == "CAUSE":
                    row["E_cause_classes"] = sorted({c for _d, c in cls_pairs if c != "NONE"})
                    row["E_cause_counted_classes"] = sorted({c for _d, c in cls_pairs if counts_for_breadth(c)})
                    row["E_cause_class_pairs"] = sorted([d, c] for d, c in cls_pairs)
                    row["E_cause_two_class_breadth"] = two_class_breadth(cls_pairs)
                    row["E_cause_by_c_term"] = {t: len(terms.get(t, ())) for t in sorted(ms)}
            amb = set()
            for d in by_drug_role["CAUSE"]:
                signs = {nc for (end, nc, _s) in R.get(d, {}).get(v, ()) if end in ends}
                if "+1" in signs and "-1" in signs:
                    amb.add(d)
            row["ambiguity"] = len(amb)
            row["ambiguity_drugs"] = sorted(amb)
            out[(v, m)] = row
    return out


# ---------------------------------------------------------------- the real statistic's extras: lanes and exemplars
def exemplars(sr, reaches, labels, msets, cands, graph):
    """{(candidate, mapping set): {component: {"lanes", "drugs": {drug: exemplar summary}}}}: per supporting drug the
    shortest witness (hops, then the stmt_id sequence) over its starts and the set's constructs, as engine v8's record."""
    cache = {}
    by_start = collections.defaultdict(list)
    for r in reaches:
        d = drug_of(r.start)
        if d is not None:
            by_start[d].append(r)
    out = {}
    for m, ms in msets.items():
        cons = set(ms.values())
        for v in cands:
            row = {}
            for comp, role, sign in COMPONENTS:
                lanes, drugs = set(), {}
                for d in sorted(x for x, rs in labels.items() if role in rs):
                    best, states = None, set()
                    for r in by_start.get(d, ()):
                        for (end, nc), w in r.nodes.get(v, {}).items():
                            if end in cons and nc == sign:
                                states.add(r.start.state)
                                lanes |= r.lanes[(v, end, nc)]
                                if best is None or (w[0], w[1]) < (best[1][0], best[1][1]):
                                    best = (r, w)
                    if best is None:
                        continue
                    rec = record_of(sr, best[0].start, best[1][2], cache)
                    drugs[d] = summary_of(rec, sorted(states), graph)
                row[comp] = {"lanes": sorted(lanes), "drugs": drugs}
            out[(v, m)] = row
    return out


def record_of(sr, start, mk, cache):
    k = (start.key(), mk)
    if k not in cache:
        rec = sr.record6(start, mk)
        cache[k] = rec
    return cache[k]


def summary_of(rec, states, graph):
    if rec is None:
        return {"record": None}
    adapt = []
    for sid in rec["stmt_ids"] + ([rec["origin_stmt_id"]] if rec.get("origin_stmt_id") else []):
        u = graph.usable.get(sid) or {}
        if u.get("relation") in ADAPTATION_RELATIONS:
            adapt.append((u.get("timescale") or {}).get("reversal") or "UNKNOWN")
    return {"path_id": rec["path_id"], "start": rec["start"], "state": rec["state"], "end": rec["end"],
            "nodes": rec["nodes"], "hops": rec["hops"], "lane": rec["lane"], "weakest_link": rec["weakest_link"],
            "route_mix": rec["route_mix"], "verification_mix": rec["verification_mix"], "species": rec["species"],
            "stmt_ids": rec["stmt_ids"], "state_profile": {"states": states, "adaptation_reversals": sorted(adapt)}}


__all__ = ["CAND_KINDS", "COMPONENTS", "ROLES", "Searcher9", "StartReach", "candidates_of", "components", "construct_ends",
           "counts_for_breadth",
           "drug_of", "exemplars", "listing_key", "mapping_sets", "per_drug", "reach_start", "two_class_breadth"]
