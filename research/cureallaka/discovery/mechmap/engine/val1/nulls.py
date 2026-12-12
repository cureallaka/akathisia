"""P5p validation layer: the nulls N1 to N3 and the percentile (validation-v1.json `nulls`; nulls-v1.json). Offline.
P5p builds and self-tests them; it never builds a null network of the real graph (HANDOFF-2026-10-11 P1).

N1  double-edge swaps within each class (source level, target level, relation sign class) of the graph's distinct
    edges (subject, object, relation). Source level: the node's own level (levels.level_reached with no edge: a drug L0,
    a protein, state, family, complex, chebi: or GO: L2, a var: by its place, proj: L4); target level: the level the
    edge reaches (a drug-target relation from a drug reaches L1). Sign class: the statements' sign field, joined when
    parallel statements differ (I9-10). Parallel statements move as one edge with every attribute. L0 -> L1 edges are
    fixed. A swap (a->b, c->d) -> (a->d, c->b) is rejected when it makes a self-loop or a duplicate (subject, object,
    relation), or changes nothing. Target: 10 x (distinct edges) successful swaps; attempts stop at 100 x the target
    (the shortfall is recorded). Network k uses random.Random(seed * 100000 + k) (seed 20261004). Node properties stay
    with the node: family membership, bridges, places and the context rule are unchanged; a moved PROJECTS_TO edge's
    transmitter sign follows its new subject population; a moved end's original id (ACTIVITY_MEASURES) is the new end.
N2  the drug starts' labels (each drug's role set; UNLABELLED is the empty set) shuffled among the drugs within bins of
    target count (1, 2-3, 4-7, 8+; a drug with none is in its own bin "0", I9-11): the distinct L1 nodes its first
    steps reach (a drug-target statement from the drug; a BINDS statement only to a target in its starts' binds).
    Permutation k uses random.Random(seed * 100000 + k) (seed 20261005). The statistic is recomputed from the real
    graph's per-drug reach (vstat.per_drug), which a permutation does not change.
N3  comparators: candidates of the same kind with a PubMed count, within +/-0.25 of the candidate's log10(count + 1)
    (I9-12: a zero count is log10(1)); at least 20 comparators, else widen in 0.05 steps up to the kind's full range,
    the width recorded. The candidate's E_cause percentile among its comparators (p_upper). No sampling is needed, so
    seed 20261006 is recorded and unused.
p_upper = (1 + number of null values >= the observed value) / (n + 1); ties count against the candidate.
"""
import collections
import copy
import math
import random

import val1path  # noqa: F401  (first: the import path)
from graph import Edge, node_kind
from graph7 import SIGN_TEXT, population_of, sign_of

N1_SEED, N2_SEED, N3_SEED = 20261004, 20261005, 20261006
SWAP_FACTOR, ATTEMPT_FACTOR = 10, 100
BINS = (("0", 0, 0), ("1", 1, 1), ("2-3", 2, 3), ("4-7", 4, 7), ("8+", 8, 10 ** 9))
N3_HALF, N3_STEP, N3_MIN = 0.25, 0.05, 20


def rng_for(seed, k):
    return random.Random(seed * 100000 + k)


def p_upper(obs, null_values):
    n = len(null_values)
    return (1 + sum(1 for x in null_values if x >= obs)) / (n + 1)


# ---------------------------------------------------------------- N1
def static_level(levels, node):
    return levels.level_reached(node)


def distinct_edges(graph):
    """(src, dst, relation) -> [Edge, ...] in stmt_id order."""
    groups = collections.OrderedDict()
    for src in sorted(graph.out):
        for e in graph.out[src]:
            groups.setdefault((e.src, e.dst, e.relation), []).append(e)
    return groups


def edge_class(levels, k, es):
    src, dst, _rel = k
    tl = levels.level_reached(dst, es[0], node_kind(src))
    sl = static_level(levels, src)
    sign = "|".join(sorted({str(e.sign) for e in es}))
    return (sl, tl, sign)


def classes_of(graph, levels):
    """(groups, class of each distinct edge, fixed set)."""
    groups = distinct_edges(graph)
    cls = {k: edge_class(levels, k, es) for k, es in groups.items()}
    fixed = {k for k, c in cls.items() if c[0] == 0 and c[1] == 1}
    return groups, cls, fixed


def class_counts(graph, levels):
    _g, cls, fixed = classes_of(graph, levels)
    c = collections.Counter("%s>%s|%s" % (a, b, s) for a, b, s in cls.values())
    return dict(sorted(c.items())), len(cls), len(fixed)


def rewire_keys(keys, cls, fixed, rng, target=None):
    """(new key list aligned with `keys`, successes, attempts): double-edge swaps (module docstring)."""
    cur = list(keys)
    present = set(cur)
    by_class = collections.defaultdict(list)
    for idx, k in enumerate(cur):
        if k not in fixed:
            by_class[cls[k]].append(idx)
    pool = [idx for c in sorted(by_class) for idx in by_class[c] if len(by_class[c]) >= 2]
    cls_of_idx = {idx: cls[cur[idx]] for idx in pool}
    target = SWAP_FACTOR * len(keys) if target is None else target
    succ = att = 0
    if not pool:
        return cur, 0, 0
    limit = ATTEMPT_FACTOR * target
    while succ < target and att < limit:
        att += 1
        i = pool[rng.randrange(len(pool))]
        members = by_class[cls_of_idx[i]]
        j = members[rng.randrange(len(members))]
        if i == j:
            continue
        (a, b, r1), (c, d, r2) = cur[i], cur[j]
        n1, n2 = (a, d, r1), (c, b, r2)
        if a == d or c == b or n1 == cur[i] or {n1, n2} == {cur[i], cur[j]}:
            continue
        if n1 in present or n2 in present or n1 == n2:
            continue
        present.discard(cur[i])
        present.discard(cur[j])
        present.update((n1, n2))
        cur[i], cur[j] = n1, n2
        succ += 1
    return cur, succ, att


def rewired_graph(graph, levels, rng, target=None):
    """(a rewired copy of `graph`, info): the original graph is never changed."""
    groups, cls, fixed = classes_of(graph, levels)
    keys = list(groups)
    new, succ, att = rewire_keys(keys, cls, fixed, rng, target)
    g2 = copy.copy(graph)
    out = collections.defaultdict(list)
    measures = {s: dict(v) for s, v in getattr(graph, "measures_read", {}).items()}
    ts_sign, ts_class = dict(getattr(graph, "ts_sign", {})), dict(getattr(graph, "ts_class", {}))
    transmitter = getattr(graph, "transmitter", {})
    moved = 0
    for old, nk in zip(keys, new):
        for e in groups[old]:
            kw = {s: getattr(e, s) for s in Edge.__slots__}
            kw["src"], kw["dst"] = nk[0], nk[1]
            e2 = Edge(**kw)
            out[e2.src].append(e2)
            if nk != old:
                if nk[0] != old[0]:
                    measures.setdefault(e.stmt_id, {})["subject"] = nk[0]
                if nk[1] != old[1]:
                    measures.setdefault(e.stmt_id, {})["object"] = nk[1]
                if e.relation == "PROJECTS_TO" and nk[0] != old[0]:
                    cid = population_of(nk[0])
                    tcl = transmitter.get(cid) if cid else None
                    s = sign_of(tcl) if tcl else None
                    ts_sign.pop(e.stmt_id, None)
                    ts_class.pop(e.stmt_id, None)
                    if s is not None:
                        ts_sign[e.stmt_id], ts_class[e.stmt_id] = SIGN_TEXT[s], tcl
        moved += int(nk != old)
    for lst in out.values():
        lst.sort(key=Edge.key)
    g2.out = dict(out)
    g2.measures_read = measures
    if hasattr(graph, "ts_sign"):
        g2.ts_sign, g2.ts_class = ts_sign, ts_class
    info = {"distinct_edges": len(keys), "fixed_edges": len(fixed), "target_swaps": SWAP_FACTOR * len(keys) if target is None
            else target, "successful_swaps": succ, "attempts": att, "edges_moved": moved}
    return g2, info


def degree_signature(graph, levels):
    """class -> sorted (node, out-degree, in-degree) over the class's distinct edges (the self-test's invariant)."""
    _g, cls, _f = classes_of(graph, levels)
    deg = collections.defaultdict(collections.Counter)
    for (s, d, _r), c in cls.items():
        deg[c][(s, "out")] += 1
        deg[c][(d, "in")] += 1
    return {c: sorted(v.items()) for c, v in sorted(deg.items())}


# ---------------------------------------------------------------- a SYNTHETIC graph for timing N1 (never the real one)
class SynthGraph:
    """A graph with the attributes rewired_graph reads: `out` (src -> Edge list), no families, no bridges."""

    def __init__(self, out):
        self.out = out
        self.members, self.parents, self.measures_read = {}, {}, {}

    def edges_from(self, node):
        return self.out.get(node, [])

    def family_steps(self, node):
        return []


POOL_OF_LEVEL = {0: "D", 1: "P", 2: "P", 3: "C", 4: "R", 5: "W", 6: "K"}


def synth_node(pool, i):
    return {"D": "chembl:S-D%d", "P": "uniprot:S-P%d", "C": "var:CL:S-C%d|CL:S-C%d|activity",
            "R": "var:UBERON:S-R%d|UBERON:S-R%d|activity", "W": "var:uniprot:S-W%d|whole-organism|activity",
            "K": "construct:S-K%d"}[pool].replace("%d", str(i))


def synthetic_graph(levels, class_spec, node_counts, seed=1):
    """A SYNTHETIC graph with class_spec {"<sl>><tl>|<sign>": distinct edges} and node_counts {pool letter: nodes}
    (POOL_OF_LEVEL): each class's edges drawn without self-loops or duplicates between the pools of its levels, with
    a relation that reaches the class's target level. random.Random(seed)."""
    rng = random.Random(seed)
    nodes = {p: [synth_node(p, i) for i in range(max(1, n))] for p, n in node_counts.items()}
    out, present, n_id = collections.defaultdict(list), set(), [0]
    for key in sorted(class_spec):
        lv, sign = key.split("|", 1)
        sl, tl = (int(x) for x in lv.split(">"))
        sp, tp = nodes.get(POOL_OF_LEVEL.get(sl, "P"), []), nodes.get(POOL_OF_LEVEL.get(tl, "P"), [])
        rel = "ANTAGONIZES" if (sl == 0 and tl == 1) else ("INCREASES_AMOUNT" if sl == 0 else
                                                         ("INHIBITS" if sign.startswith("-") else "ACTIVATES"))
        route = "R1-ChEMBL" if (sl == 0 and tl == 1) else "R1-UniProt-CA"
        want, tries = class_spec[key], 0
        made = 0
        while made < want and tries < 50 * want + 100 and sp and tp:
            tries += 1
            a, b = sp[rng.randrange(len(sp))], tp[rng.randrange(len(tp))]
            if a == b or (a, b, rel) in present:
                continue
            present.add((a, b, rel))
            n_id[0] += 1
            out[a].append(Edge(stmt_id="S-syn-%07d" % n_id[0], src=a, dst=b, relation=rel, sign=sign, state="GENERIC",
                               onset="UNKNOWN", reversal="NOT_APPLICABLE", species="SYNTHETIC", verification="V3",
                               route=route, admission="TRAVERSE", pmid=None, ctx_place=None, reverse=False, site=None))
            made += 1
    for lst in out.values():
        lst.sort(key=Edge.key)
    return SynthGraph(dict(out))


# ---------------------------------------------------------------- N2
def target_count(graph, levels, drug, starts):
    binds = set()
    for st in starts:
        binds |= set(getattr(st, "binds", {}) or {})
    t = set()
    for e in graph.edges_from(drug):
        if e.relation == "BINDS" and e.dst not in binds:
            continue
        if levels.level_reached(e.dst, e, "DRUG") == 1:
            t.add(e.dst)
    return len(t)


def bin_of(n):
    for name, lo, hi in BINS:
        if lo <= n <= hi:
            return name
    return "8+"


def drug_bins(graph, levels, starts_by_drug):
    return {d: bin_of(target_count(graph, levels, d, sts)) for d, sts in sorted(starts_by_drug.items())}


def permute(labels, bins, rng):
    """A permuted labelling: within each bin the drugs' role sets are shuffled (module docstring)."""
    out = {}
    by_bin = collections.defaultdict(list)
    for d in sorted(bins):
        by_bin[bins[d]].append(d)
    for b in sorted(by_bin):
        ds = by_bin[b]
        labs = [tuple(sorted(labels.get(d, ()))) for d in ds]
        rng.shuffle(labs)
        for d, lab in zip(ds, labs):
            out[d] = set(lab)
    return out


# ---------------------------------------------------------------- N3
def log_count(n):
    return math.log10(n + 1)


def n3_comparators(cid, kind_of, counts):
    """(comparator ids, width) for candidate cid, or (None, None) when it has no count (NO_LABEL)."""
    if counts.get(cid) is None:
        return None, None
    x = log_count(counts[cid])
    pool = sorted(c for c, k in kind_of.items() if k == kind_of[cid] and c != cid and counts.get(c) is not None)
    if not pool:
        return [], N3_HALF
    span = max(abs(log_count(counts[c]) - x) for c in pool)
    w = N3_HALF
    while True:
        comp = [c for c in pool if abs(log_count(counts[c]) - x) <= w + 1e-12]
        if len(comp) >= N3_MIN or w >= span:
            return comp, round(w, 2)
        w = round(w + N3_STEP, 10)


def n3_percentile(cid, values, kind_of, counts):
    """{"comparators", "width", "p_upper"} of a candidate's value among its comparators' values (None: NO_LABEL)."""
    comp, w = n3_comparators(cid, kind_of, counts)
    if comp is None:
        return {"status": "NO_LABEL"}
    return {"status": "OK", "comparators": len(comp), "width": w,
            "p_upper": p_upper(values.get(cid, 0), [values.get(c, 0) for c in comp])}


__all__ = ["N1_SEED", "N2_SEED", "N3_SEED", "bin_of", "class_counts", "degree_signature", "drug_bins", "n3_comparators",
           "n3_percentile", "p_upper", "permute", "rewire_keys", "rewired_graph", "rng_for", "target_count"]
