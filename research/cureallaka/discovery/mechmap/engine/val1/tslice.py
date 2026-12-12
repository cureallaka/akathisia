"""P5p validation layer: the time slice and the V-A frame and sampler (validation-v1.json `time_slice`, `va`; SPEC §8
V-A, V-D; cutoffs-v1.json; heldout-rule-v1.json; c-facts-v3.jsonl time_slices; newdrugs-v1.jsonl). Offline. P5p sizes
the slices and the frame; it never runs the statistic on a slice outside the timing harness and never draws the sample.

- Slice: the pool's records with evidence.published (YYYY-MM-DD) before the cutoff; a record with no such date is
  excluded and counted (UNDATED); every held-out drug's own start-to-target statements (subject the drug, a drug-target
  statement: a relation with quant or an R1-ChEMBL record) are kept at any date (its receptor profile). The graph is
  rebuilt by engine v8 (Graph8, pass 2) from the filtered records; nothing else changes.
- Held-out units at a cutoff: the c-facts-v3 facts whose role there is HELD_OUT, and the newdrugs-v1 drugs new for it;
  a drug that is a CONTROL_CAUSE is never held out. Sign: CAUSE +1, TREAT -1; a new drug ELEVATED +1; a MIXED new drug
  is reported apart and is outside the share (I9-16). Slice roles: only facts IN_SLICE at the cutoff seed a role; a
  held-out or EXCLUDED_PRIOR_MENTION drug takes no role from any class there (I9-17).
- Metric: the share of held-out units whose perturbation has, in the sliced network, a SIGNED path with the unit's sign
  through a candidate shortlisted in that slice (exact counts), with the same share on every null as a percentile.
- V-A frame: every pool statement on a witness path (a simple path engine v8 lists) from any start to any construct,
  by route (graph.route_name; R1 split by source). Sampler: per route, 60 statements drawn without replacement with
  random.Random(20261011) over the route's stmt_ids in sorted order (all of them when 60 or fewer).
"""
import collections
import copy
import random
import re

import val1path  # noqa: F401  (first: the import path)
from graph import route_name
from graph8 import Graph8
from search import INF

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VA_SEED, VA_N = 20261011, 60
HELD_OUT = "HELD_OUT"


def published(rec):
    p = (rec.get("evidence") or {}).get("published")
    return p if isinstance(p, str) and DATE.match(p) else None


def is_start_step(rec, levels, drug):
    if rec["subject"]["id"] != drug:
        return False
    return rec.get("relation") in levels.drug_target_relations or route_name(rec) == "R1-ChEMBL"


def slice_inputs(inp, levels, cutoff, held_out_drugs=()):
    """(a copy of inp holding the sliced records, counts)."""
    held = set(held_out_drugs)
    kept, c = [], collections.Counter()
    for rec in inp.records:
        p = published(rec)
        subj = rec["subject"]["id"]
        if subj in held and is_start_step(rec, levels, subj):
            kept.append(rec)
            c["kept_held_out_start_step"] += 1
            if p is None or p >= cutoff:
                c["kept_held_out_start_step_after_cutoff_or_undated"] += 1
            continue
        if p is None:
            c["undated"] += 1
            continue
        if p >= cutoff:
            c["after_cutoff"] += 1
            continue
        kept.append(rec)
        c["kept_dated_before_cutoff"] += 1
    out = copy.copy(inp)
    out.records = kept
    c["records_in"] = len(inp.records)
    c["records_kept"] = len(kept)
    return out, dict(sorted(c.items()))


def slice_graph(inp, levels, cutoff, classes, held_out_drugs=()):
    sin, counts = slice_inputs(inp, levels, cutoff, held_out_drugs)
    return Graph8(sin, 2, classes), sin, counts


def held_out_units(facts, newdrugs, cutoff, control_cause):
    """[{unit, kind, perturbation, sign, in_share}] at a cutoff (module docstring)."""
    cc = set(control_cause)
    out = []
    for f in sorted(facts, key=lambda x: x["fact_id"]):
        if (f.get("time_slices") or {}).get(cutoff, {}).get("role") != HELD_OUT:
            continue
        pid = f["perturbation"]["id"]
        if pid in cc:
            continue
        sign = "+1" if f.get("effect") == "CAUSE" else "-1"
        out.append({"unit": f["fact_id"], "source": "C_FACT", "perturbation": pid, "kind": f["perturbation"].get("kind"),
                    "sign": sign, "in_share": True})
    for d in sorted(newdrugs, key=lambda x: x["chembl"]):
        if cutoff not in (d.get("new_for") or []):
            continue
        cid = "chembl:" + d["chembl"]
        if cid in cc:
            continue
        elevated = d.get("verdict") == "ELEVATED"
        out.append({"unit": "NEW:" + d["chembl"], "source": "NEW_DRUG", "perturbation": cid, "kind": "DRUG",
                    "sign": "+1", "verdict": d.get("verdict"), "in_share": elevated})
    return out


def slice_roles(facts, cutoff):
    """{perturbation id: [role_full_run, ...]} of the facts IN_SLICE at the cutoff (the slice's seeds)."""
    out = collections.defaultdict(list)
    for f in facts:
        if (f.get("time_slices") or {}).get(cutoff, {}).get("role") == "IN_SLICE":
            out[f["perturbation"]["id"]].append(f["role_full_run"])
    return {k: sorted(v) for k, v in sorted(out.items())}


def slice_metric(units, reaches_by_drug, shortlisted, resolve=lambda p: p):
    """{"in_share", "reached", "share", "mixed": {...}}: a unit is reached when one of its drug's starts has a witness
    with the unit's sign through a shortlisted candidate to any end."""
    def reached(u):
        d = resolve(u["perturbation"])
        for r in reaches_by_drug.get(d, ()):
            for v in shortlisted:
                if any(nc == u["sign"] for (_e, nc) in r.nodes.get(v, {})):
                    return True
        return False
    share_units = [u for u in units if u["in_share"]]
    hit = sum(1 for u in share_units if reached(u))
    mixed = [u for u in units if not u["in_share"]]
    return {"in_share": len(share_units), "reached": hit, "share": (hit / len(share_units)) if share_units else None,
            "mixed_units": len(mixed), "mixed_reached_plus": sum(1 for u in mixed if reached(u))}


# ---------------------------------------------------------------- the V-A frame and sampler
def statements_on_paths(sr, start, bound=None):
    """stmt_ids on a witness path from one start to any end: for each terminal key and each statement transition on a
    walk within the hop cap, the shortest walk through it when it revisits no node, else an exact best-first search for
    a simple path that takes it (_search_edge); a lasting-adaptation start's adaptation is on each of its paths."""
    import vstat as V
    if start.node in sr.ends:
        return set()
    pg = sr.product(start)
    H = sr.hop_cap
    out, any_path = set(), False
    for key in pg.keys:
        rem, succ = sr.to_key(pg, key)
        if rem.get(0, INF) > H:
            continue
        any_path = True
        for i, trs in enumerate(pg.trans):
            if pg.fwd[i] > H:
                continue
            for tgt, cost, bi in trs or ():
                br = pg.branches[bi]
                if br[0] != "STATEMENT":
                    continue
                sids = {e.stmt_id for e in br[7]}
                if sids <= out:
                    continue
                if isinstance(tgt, tuple):
                    if tgt != key or pg.fwd[i] + cost > H:
                        continue
                elif pg.fwd[i] + cost + rem.get(tgt, INF) > H:
                    continue
                chain = through_transition_walk(pg, i, tgt, bi, succ)
                ok = chain is not None and V.chain_info(sr, start, pg, chain)[3]
                if not ok:
                    d = cost if isinstance(tgt, tuple) else cost + rem[tgt]
                    via, _ = sr.backward(pg, {i: (d, None)})
                    ok = _search_edge(sr, start, pg, key, rem, i, bi, via, bound)
                if ok:
                    out |= sids
    if start.origin is not None and any_path and out:
        out.add(start.origin.stmt_id)
    return out


def through_transition_walk(pg, i, tgt, bi, succ):
    """The fewest-hops walk to state i, the step (i, bi), then the fewest-hops walk from its target into the key."""
    back, j = [], i
    while pg.pred[j] is not None:
        p, b = pg.pred[j]
        back.append((j, b))
        j = p
    chain = list(reversed(back)) + [(tgt, bi)]
    if isinstance(tgt, tuple):
        return chain
    j = tgt
    while True:
        nx = succ.get(j)
        if nx is None:
            return None
        t, b = nx
        chain.append((t, b))
        if isinstance(t, tuple):
            return chain
        j = t


def _search_edge(sr, start, pg, key, rem, i, bi, via, bound=None):
    """True when a simple path into key takes the step (i, bi) (vstat.simple_path; v6's step bound)."""
    import vstat as V
    from search6 import STEP_BOUND
    ch, _fin = V.simple_path(sr, start, pg, key, rem, via, lambda j, b, t: j == i and b == bi, False, 0, bound or STEP_BOUND)
    return ch is not None


def va_frame(graph, stmt_ids):
    """route -> sorted stmt_ids of the frame."""
    by = collections.defaultdict(list)
    for s in sorted(stmt_ids):
        rec = graph.usable.get(s)
        if rec is not None:
            by[route_name(rec)].append(s)
    return dict(sorted(by.items()))


def va_sample(frame, seed=VA_SEED, n=VA_N):
    """route -> sampled stmt_ids (sorted): one random.Random(seed) stream, routes in sorted order."""
    rng = random.Random(seed)
    out = {}
    for route in sorted(frame):
        ids = sorted(frame[route])
        out[route] = ids if len(ids) <= n else sorted(rng.sample(ids, n))
    return out


__all__ = ["held_out_units", "published", "slice_graph", "slice_inputs", "slice_metric", "slice_roles",
           "statements_on_paths", "va_frame", "va_sample"]
