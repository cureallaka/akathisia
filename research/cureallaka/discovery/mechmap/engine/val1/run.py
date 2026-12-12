"""P5p validation layer: the run (HANDOFF-2026-10-11 T3; validation-v1.json). BUILD artefacts only in P5p: inputs,
coverage, sizes and timings; the registered run is P5o's and refuses to start before REGISTRATION-P5O.json exists.

    py -B discovery/mechmap/engine/val1/run.py candidates   # runs/P5P/candidates.json (ids and kinds)
    py -B discovery/mechmap/engine/val1/run.py n3           # runs/P5P/n3-counts.json (eutils esearch, cached)
    py -B discovery/mechmap/engine/val1/run.py coverage     # runs/P5P/coverage.json
    py -B discovery/mechmap/engine/val1/run.py sizes        # runs/P5P/slices.json and va-frame.json
    py -B discovery/mechmap/engine/val1/run.py timings      # runs/P5P/timings.json (the blinded harness, P1)
    py -B discovery/mechmap/engine/val1/run.py --check      # offline: exit 1 unless every deterministic output
                                                            #   regenerates byte for byte and timings.json's PROPOSED
                                                            #   counts follow from its measured times
    py -B discovery/mechmap/engine/val1/run.py registered   # P5o only: BLOCKED until registry/REGISTRATION-P5O.json;
                                                            #   then regrun.py (full | slices | vb | --check)

Blinding (P1): on the real graph or a slice of it the statistic (vstat.components and exemplars) runs only inside
timing_harness(), which keeps durations and sizes and discards every value. candidates, coverage and the V-A frame
read reachability (which nodes and statements lie on a witness path, which role drug reaches any construct), never a
vector component, sign count, gate or percentile. Generated files carry no wall-clock time; timings.json is a
measurement and is checked for its rule, not its bytes.
"""
import collections
import gc
import hashlib
import json
import math
import os
import statistics
import sys
import time
import urllib.parse

import val1path  # noqa: F401  (first: the import path)
from graph import MM, dumps_doc, node_kind, read_jsonl
from search import Start
from starts3 import starts_of3
import gates as G
import net_p5p
import nulls as NU
import par
import pool as poolmod
import roles as RO
import tslice as TS
import vstat as V

RUN_DIR = os.path.join(MM, "runs", "P5P")
WORK_DIR = os.path.join(MM, "work", "p5p")
REG = os.path.join(MM, "registry")
SCHEMA = "mechmap/p5p/{}/v1"
LABEL = "BUILD"
FILES = {"candidates": "candidates.json", "n3": "n3-counts.json", "coverage": "coverage.json", "slices": "slices.json",
         "va": "va-frame.json", "timings": "timings.json"}
CUTOFFS = ("2006-01-01", "2011-01-01", "2016-01-01")
N3_MAX_NAMES = 6
RUNS_MEDIAN = 3
N1_BUDGET_S, N1_CAP, N1_MIN, N1_HARD_S = 21600, 1000, 200, 43200
N2_BUDGET_S, N2_CAP = 7200, 1000


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def reg(name):
    return load_json(os.path.join(REG, name))


# ---------------------------------------------------------------- the frozen pool, roles and extended starts
class Frame:
    """The pool, the bridge's mapping sets, the roles doc, the extended starts, labels and trigger classes."""

    def __init__(self, pl=None):
        self.pl = pl or poolmod.load_pool()
        self.roles = load_json(os.path.join(RUN_DIR, RO.ROLE_FILE))
        self.msets = V.mapping_sets(self.pl.inp.bridge)
        self.starts = extended_starts(self.pl, self.roles)
        self.labels = {d: set(r["roles"]) for d, r in self.roles["drugs"].items() if r["roles"]}
        self.trig = self.roles["trigger_classes_if_cause"]["drugs"]
        self.class_members = {k: v["members"] for k, v in self.roles["classes"].items()}

    def searcher(self, graph=None, avoid=()):
        return V.Searcher9(graph or self.pl.graph, self.pl.levels, set(self.pl.ends), rule=self.pl.rule, avoid=avoid)


def extended_starts(pl, roles_doc, check=True):
    added = []
    for d, row in sorted(roles_doc["drugs"].items()):
        if row["start_status"] == "ADDED_START":
            added += RO.added_starts(pl, d, RO.added_basis(pl, d))
    out = sorted(list(pl.starts) + added, key=Start.key)
    if check:
        sj = load_json(os.path.join(RUN_DIR, RO.STARTS_FILE))
        keys = [(s["question"], s["state"], s["start"], s["origin_stmt_id"] or "") for s in sj["starts"]]
        if keys != [st.key() for st in out]:
            raise AssertionError("extended starts differ from runs/P5P/starts.json")
    return out


def reaches_of(sr, starts, nodes=True, workers=None, spec=None):
    """Every start's witness reach: in worker processes when `workers` is given (par.Workers; the same result)."""
    if workers is not None and spec is not None:
        return workers.reaches(spec, starts, nodes)
    return [V.reach_start(sr, st, nodes=nodes) for st in starts]


# ---------------------------------------------------------------- T3 s1: candidates (ids and kinds)
def candidates_doc(fr, reaches):
    cands = V.candidates_of(reaches, fr.msets)
    unver = sum(len(r.unverified) for r in reaches)
    return {"label": LABEL, "schema": SCHEMA.format("candidates"), "registry": "validation-v1.json",
            "rule": "validation-v1 candidates: every node at L1 to L4 (protein, protein state, family, complex, chebi:, GO:, "
                    "var: and proj:) with a witness path (a simple path engine v8 lists) from any extended start to a "
                    "construct of some mapping set (vstat.py). Ids and kinds only (P1)",
            "starts": len(fr.starts), "mapping_sets": list(fr.msets),
            "counts": {"candidates": len(cands), "by_kind": dict(sorted(collections.Counter(cands.values()).items())),
                       "unverified_node_end_sign_triples": unver},
            "candidates": [{"id": c, "kind": k} for c, k in cands.items()]}


# ---------------------------------------------------------------- T3 s2: N3 counts
def names_of(fr, cid):
    """Up to 6 names: the store's preferred label, then its registered names (entities.jsonl), deduplicated in order;
    a var: node uses its population's label when its entity is a population or region (CL:, pop:, UBERON:), else its
    place's; a protein state uses its protein's; a proj: node its own entity record. A node with no store record uses
    the gene symbol runs/P5Q/expression.json registers for it (I9-21)."""
    ents = fr.pl.inp.entities
    key = cid
    if node_kind(cid) == "VAR":
        parts = cid[4:].split("|")
        if len(parts) == 3:
            key = parts[0] if parts[0].startswith(("CL:", "pop:", "UBERON:")) else parts[1]
    elif node_kind(cid) == "STATE":
        key = cid.split("@", 1)[0]
    ent = ents.get(key) or {}
    names = [ent.get("label")] + list(ent.get("names") or [])
    if not any(names):  # I9-21: no store record; the gene symbol runs/P5Q/expression.json registers for the node
        names = [((getattr(fr.pl.rule, "doc", None) or {}).get("nodes", {}).get(key) or {}).get("symbol")]
    out, seen = [], set()
    for n in names:
        if not n or not isinstance(n, str):
            continue
        k = n.strip().lower()
        if k and k not in seen and '"' not in n:
            seen.add(k)
            out.append(n.strip())
        if len(out) >= N3_MAX_NAMES:
            break
    return out


def n3_query(names):
    return " OR ".join('"%s"[tiab]' % n for n in names)


def n3_doc(fr, cands, live=True):
    rows, used = [], collections.Counter()
    for c in cands:
        names = names_of(fr, c["id"])
        if not names:
            rows.append({"id": c["id"], "kind": c["kind"], "status": "NO_LABEL", "query_sha256": None, "count": None})
            used["NO_LABEL"] += 1
            continue
        q = n3_query(names)
        sha = hashlib.sha256(q.encode("utf-8")).hexdigest()
        try:
            j = net_p5p.get_json(net_p5p.esearch_url(q))
            n = int(((j or {}).get("esearchresult") or {}).get("count"))
            rows.append({"id": c["id"], "kind": c["kind"], "status": "OK", "names": len(names), "query_sha256": sha, "count": n})
            used["OK"] += 1
        except Exception as e:  # a tool failure or the firewall: counted, never retried here
            st = "FIREWALL" if type(e).__name__ == "FirewallMatch" else ("CAP_REACHED" if type(e).__name__ == "CapReached"
                                                                      else "TOOL_FAILURE")
            rows.append({"id": c["id"], "kind": c["kind"], "status": st, "names": len(names), "query_sha256": sha, "count": None})
            used[st] += 1
    body = dumps_doc(rows)
    return {"label": LABEL, "schema": SCHEMA.format("n3-counts"), "registry": "validation-v1.json nulls.N3",
            "rule": "one PubMed esearch per candidate with a name: up to 6 names (the store's preferred label, then its "
                    "registered names; with no store record, the gene symbol runs/P5Q/expression.json registers), each \"name\"[tiab], OR-joined; var: and proj: nodes use their population or "
                    "region label; the count and the query's sha256 are recorded; no name: NO_LABEL (counted). Inputs, "
                    "not results",
            "counts": dict(sorted(used.items())), "rows_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
            "rows": rows}


# ---------------------------------------------------------------- T3 s3: coverage
def coverage_doc(fr, end_reaches):
    by = collections.defaultdict(list)
    for r in end_reaches:
        d = V.drug_of(r.start)
        if d is not None:
            by[d].append(r)
    rows, c = [], collections.Counter()
    for d, row in sorted(fr.roles["drugs"].items()):
        if not row["roles"]:
            continue
        for state in RO.STATES:
            rs = [r for r in by.get(d, ()) if r.start.state == state]
            if row["start_status"] == "NO_START" or not rs:
                st = "NO_START"
            else:
                st = "REACHES_SOME_CONSTRUCT" if any(r.ends for r in rs) else "NONE"
            rows.append({"drug": d, "roles": row["roles"], "state": state, "status": st})
            for role in row["roles"]:
                c[f"{role}|{state}|{st}"] += 1
    return {"label": LABEL, "schema": SCHEMA.format("coverage"), "registry": "validation-v1.json",
            "rule": "for each role drug and state: REACHES_SOME_CONSTRUCT when one of its starts in that state has a "
                    "witness path (any sign, any lane) to any construct, NONE when it has starts and none does, NO_START "
                    "when it has no start. Nothing per candidate and nothing about sign (P1)",
            "counts": dict(sorted(c.items())), "rows": rows}


# ---------------------------------------------------------------- T3 s4: slices and the V-A frame
def resolved_id(fr, pid):
    for e in fr.roles["perturbations"]:
        if e["id"] == pid:
            return e["resolved"] if e["resolution"] == "DRUG" else None
    return pid if pid.startswith("chembl:") else None


def slices_doc(fr):
    facts = read_jsonl(os.path.join(REG, "c-facts-v3.jsonl"))
    newd = read_jsonl(os.path.join(REG, "newdrugs-v1.jsonl"))
    cc = {"chembl:" + d["chembl"] for d in reg("controls-v1.json")["cause_side"]["drugs"]}
    out = {}
    for cut in CUTOFFS:
        units = TS.held_out_units(facts, newd, cut, cc)
        held = sorted({resolved_id(fr, u["perturbation"]) for u in units if resolved_id(fr, u["perturbation"])})
        gs, _sin, counts = TS.slice_graph(fr.pl.inp, fr.pl.levels, cut, fr.pl.classes, held)
        st = collections.Counter()
        for u in units:
            d = resolved_id(fr, u["perturbation"])
            if u["kind"] != "DRUG":
                s = "NOT_A_DRUG"
            elif d is None:
                s = "UNRESOLVED"
            else:
                s = "HAS_SUBJECT_STATEMENT" if poolmod.subject_statements(gs, d) else "NO_START"
            st[f"{u['source']}|{'IN_SHARE' if u['in_share'] else 'OUTSIDE_SHARE'}|{s}"] += 1
        out[cut] = {"records": counts, "usable_by_admission": dict(sorted(collections.Counter(gs.admission.values()).items())),
                    "usable": len(gs.usable), "held_out_units": len(units), "held_out_by_source_share_status": dict(sorted(st.items())),
                    "slice_seed_perturbations": len(TS.slice_roles(facts, cut))}
    return {"label": LABEL, "schema": SCHEMA.format("slices"), "registry": "validation-v1.json time_slice",
            "rule": "tslice.py: records with evidence.published before the cutoff, undated excluded and counted, every "
                    "held-out drug's own start-to-target statements kept at any date; engine v8's pass-2 graph rebuilt "
                    "from them. Held-out units: facts HELD_OUT at the cutoff and newdrugs-v1 drugs new for it, never a "
                    "CONTROL_CAUSE drug; MIXED new drugs outside the share (I9-16). Sizes only",
            "primary": "2011-01-01", "cutoffs": out}


def va_doc(fr, sr, workers=None):
    if workers is not None:
        sids = workers.statements(("real",), len(fr.starts))
    else:
        sids = set()
        for st in fr.starts:
            sids |= TS.statements_on_paths(sr, st)
    frame = TS.va_frame(fr.pl.graph, sids)
    return {"label": LABEL, "schema": SCHEMA.format("va-frame"), "registry": "validation-v1.json va",
            "rule": "every pool statement on a witness path from any extended start to any construct, by route "
                    "(graph.route_name: R1 split by source); the sample (60 per route, random.Random(20261011)) is NOT "
                    "drawn in P5p",
            "statements": len(sids), "by_route": {k: len(v) for k, v in frame.items()},
            "frame_sha256": hashlib.sha256(dumps_doc(frame).encode("utf-8")).hexdigest(), "sample_drawn": False}


# ---------------------------------------------------------------- T3 s5: the blinded timing harness
def _median(fn, n=RUNS_MEDIAN):
    ts = []
    for _ in range(n):
        gc.collect()
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts), ts


def full_statistic(fr, sr, starts, exemplars=True, workers=None, spec=None):
    """The statistic (P3) on one graph; returns nothing a caller could log: the harness discards it."""
    reaches = reaches_of(sr, starts, workers=workers, spec=spec)
    cands = V.candidates_of(reaches, fr.msets)
    R = V.per_drug(reaches)
    comps = V.components(R, fr.labels, fr.trig, fr.msets, cands)
    if exemplars:
        V.exemplars(sr, reaches, fr.labels, fr.msets, cands, sr.g)
    return len(comps)


def slice_frame(fr, cut):
    """(searcher, starts) of a sliced pool: engine v8's starts on the sliced graph plus L0 starts for the slice's role
    drugs and held-out drugs with a usable statement there (the registered slice run is P5o's)."""
    facts = read_jsonl(os.path.join(REG, "c-facts-v3.jsonl"))
    newd = read_jsonl(os.path.join(REG, "newdrugs-v1.jsonl"))
    cc = {"chembl:" + d["chembl"] for d in reg("controls-v1.json")["cause_side"]["drugs"]}
    units = TS.held_out_units(facts, newd, cut, cc)
    held = sorted({resolved_id(fr, u["perturbation"]) for u in units if resolved_id(fr, u["perturbation"])})
    gs, sin, _c = TS.slice_graph(fr.pl.inp, fr.pl.levels, cut, fr.pl.classes, held)
    base, _drugs, _adapt = starts_of3(gs, fr.pl.levels, sin)
    have = {st.node for st in base}
    seeds = {resolved_id(fr, p) for p in TS.slice_roles(facts, cut)} | cc | set(held)
    sl = poolmod.Pool(sin, gs, fr.pl.levels, fr.pl.ends, fr.pl.rule, fr.pl.classes, fr.pl.gtopdb)
    extra = []
    for d in sorted(x for x in seeds if x and x.startswith("chembl:") and x not in have):
        if poolmod.subject_statements(gs, d):
            extra += RO.added_starts(sl, d, RO.added_basis(sl, d))
    sr = V.Searcher9(gs, fr.pl.levels, set(fr.pl.ends), rule=fr.pl.rule)
    return sr, sorted(base + extra, key=Start.key), gs


def timing_harness(fr, workers, log=print):
    """Durations and sizes only (P1): the statistic's values are discarded, never written, printed or logged. The
    witness reach runs in `workers` (warm: each worker has loaded the pool before the first timed run)."""
    sr = fr.searcher()
    out = {"workers": workers.n, "cpu_count": os.cpu_count()}
    t0 = time.perf_counter()
    reaches_of(sr, fr.starts[:1], workers=workers, spec=("real",))
    workers.reaches(("real",), fr.starts, nodes=False)
    out["worker_warmup_s"] = round(time.perf_counter() - t0, 3)
    W = {"workers": workers, "spec": ("real",)}
    t, ts = _median(lambda: full_statistic(fr, sr, fr.starts, exemplars=True, **W))
    out["t_stat_real"] = {"median_s": round(t, 3), "runs_s": [round(x, 3) for x in ts]}
    log(f"timing t_stat_real median {t:.1f} s")
    t, ts = _median(lambda: full_statistic(fr, sr, fr.starts, exemplars=False, **W))
    out["t_stat_real_components_only"] = {"median_s": round(t, 3), "runs_s": [round(x, 3) for x in ts]}
    log(f"timing t_stat_real_components_only median {t:.1f} s")
    spec, n_edges, n_fixed = NU.class_counts(fr.pl.graph, fr.pl.levels)
    pools = collections.Counter()
    nodes = set(fr.pl.graph.out)
    for lst in fr.pl.graph.out.values():
        nodes.update(e.dst for e in lst)
    for n in nodes:
        lv = fr.pl.levels.level_reached(n)
        pools[NU.POOL_OF_LEVEL.get(lv, "P") if lv is not None else "P"] += 1
    sg = NU.synthetic_graph(fr.pl.levels, spec, dict(pools), seed=1)
    _s2, sn_edges, _sf = NU.class_counts(sg, fr.pl.levels)
    info = {}

    def rewire():
        _g2, inf = NU.rewired_graph(sg, fr.pl.levels, NU.rng_for(1, 0))
        info.update(inf)
    t, ts = _median(rewire)
    out["t_rewire_synth"] = {"median_s": round(t, 3), "runs_s": [round(x, 3) for x in ts], "synthetic_seed": 1,
                             "real_distinct_edges": n_edges, "real_fixed_edges": n_fixed, "real_classes": len(spec),
                             "real_nodes_by_pool": dict(sorted(pools.items())), "synthetic_distinct_edges": sn_edges,
                             "successful_swaps": info.get("successful_swaps"), "target_swaps": info.get("target_swaps"),
                             "attempts": info.get("attempts")}
    log(f"timing t_rewire_synth median {t:.2f} s")
    reaches = reaches_of(sr, fr.starts, **W)
    cands = V.candidates_of(reaches, fr.msets)
    R = V.per_drug(reaches)
    sbd = collections.defaultdict(list)
    for st in fr.starts:
        if V.drug_of(st):
            sbd[st.node].append(st)
    bins = NU.drug_bins(fr.pl.graph, fr.pl.levels, sbd)
    labs = {d: fr.labels.get(d, set()) for d in bins}

    def permutation():
        perm = NU.permute(labs, bins, NU.rng_for(1, 0))  # a SYNTHETIC shuffle (seed 1), not the registered seed
        V.components(R, perm, fr.trig, fr.msets, cands)
    t, ts = _median(permutation)
    out["t_permutation"] = {"median_s": round(t, 4), "runs_s": [round(x, 4) for x in ts], "drugs_permuted": len(bins),
                            "bins": dict(sorted(collections.Counter(bins.values()).items()))}
    log(f"timing t_permutation median {t:.3f} s")
    del reaches, R, cands
    out["t_stat_slice"] = {}
    for cut in CUTOFFS:
        t0 = time.perf_counter()
        ssr, sstarts, gs = slice_frame(fr, cut)
        build = time.perf_counter() - t0
        reaches_of(ssr, sstarts, nodes=False, workers=workers, spec=("slice", cut))  # warm the workers' slice graph
        t, ts = _median(lambda: full_statistic(fr, ssr, sstarts, exemplars=True, workers=workers, spec=("slice", cut)))
        out["t_stat_slice"][cut] = {"median_s": round(t, 3), "runs_s": [round(x, 3) for x in ts], "build_s": round(build, 3),
                                    "starts": len(sstarts), "usable": len(gs.usable)}
        log(f"timing t_stat_slice {cut} median {t:.1f} s")
    return out


def proposed(t):
    t_net = t["t_rewire_synth"]["median_s"] + t["t_stat_real"]["median_s"]
    n1 = min(N1_CAP, math.floor(N1_BUDGET_S / t_net)) if t_net > 0 else N1_CAP
    if n1 >= N1_MIN:
        n1_status, n1_run = "PROPOSED", n1
    elif N1_MIN * t_net <= N1_HARD_S:
        n1_status, n1_run = "PROPOSED_MINIMUM_200", N1_MIN
    else:
        n1_status, n1_run = "N1_INFEASIBLE", None
    tp = t["t_permutation"]["median_s"]
    n2 = min(N2_CAP, math.floor(N2_BUDGET_S / tp)) if tp > 0 else N2_CAP
    return {"t_network_s": round(t_net, 3), "n_N1_rule": n1, "n_N1": n1_run, "n_N1_status": n1_status, "n_N2": n2,
            "n_N2_status": "PROPOSED",
            "rule": "validation-v1 nulls: n_N1 = min(1000, floor(21600 / t_network)), t_network = t_rewire_synth + "
                    "t_stat_real; below 200, 200 only when 200 x t_network <= 43200 s, else N1_INFEASIBLE; n_N2 = "
                    "min(1000, floor(7200 / t_permutation)). PROPOSED: P5o registers them"}


def timings_doc(t):
    return {"label": LABEL, "schema": SCHEMA.format("timings"), "registry": "validation-v1.json nulls",
            "rule": "each time the median of 3 runs in seconds, on this machine, with the values discarded (P1); "
                    "t_stat_real: the statistic (witness reach, components, exemplars) on the real pass-2 graph, every "
                    "extended start, all 8 mapping sets; t_rewire_synth: one N1 rewiring (10 x edges successful swaps) of "
                    "a SYNTHETIC graph with the real graph's per-class edge counts and node counts per level, seed 1; "
                    "t_permutation: one N2 recount from the cached per-drug reach under a synthetic shuffle; "
                    "t_stat_slice: the statistic on each sliced pool",
            "measured": t, "proposed": proposed(t)}


def check_timings(doc):
    p = proposed(doc["measured"])
    return p == doc["proposed"]


# ---------------------------------------------------------------- the registered run (P5o only)
def registered(argv):
    if not os.path.exists(os.path.join(REG, "REGISTRATION-P5O.json")):
        print("BLOCKED: registry/REGISTRATION-P5O.json is missing; the registered validation run is P5o's (P1)")
        return 3
    import regrun  # P5o: the registered run (regrun.py), its counts read from the registration
    return regrun.main(argv)


def validation_run(fr_like, sr, starts, labels, trig, class_members, msets, bridge, n_n1, n_n2, counts=None, kinds=None,
                   facts=(), vb_failed=False):
    """Every output of the registered run for one pool (P5o calls it; the self-test runs it on SYNTHETIC worlds)."""
    reaches = reaches_of(sr, starts)
    cands = V.candidates_of(reaches, msets)
    R = V.per_drug(reaches)
    comps = V.components(R, labels, trig, msets, cands)
    ex = V.exemplars(sr, reaches, labels, msets, cands, sr.g)
    first = next(iter(comps.values()), {})
    numeric = [k for k, x in first.items() if isinstance(x, int) and not isinstance(x, bool)]
    n1 = {k: {c: [] for c in numeric} for k in comps}
    for k in range(n_n1):
        g2, _info = NU.rewired_graph(sr.g, sr.lv, NU.rng_for(NU.N1_SEED, k))
        sr2 = V.Searcher9(g2, sr.lv, set(sr.ends), rule=sr.rule)
        c2 = V.components(V.per_drug(reaches_of(sr2, starts)), labels, trig, msets, cands)
        for key in comps:
            for c in numeric:
                n1[key][c].append(c2[key][c])
    sbd = collections.defaultdict(list)
    for st in starts:
        if V.drug_of(st):
            sbd[st.node].append(st)
    bins = NU.drug_bins(sr.g, sr.lv, sbd)
    labs = {d: labels.get(d, set()) for d in bins}
    n2 = {k: {c: [] for c in numeric} for k in comps}
    for k in range(n_n2):
        c3 = V.components(R, NU.permute(labs, bins, NU.rng_for(NU.N2_SEED, k)), trig, msets, cands)
        for key in comps:
            for c in numeric:
                n2[key][c].append(c3[key][c])
    pct = {key: {c: {"N1": NU.p_upper(comps[key][c], n1[key][c]) if n_n1 else None,
                     "N2": NU.p_upper(comps[key][c], n2[key][c]) if n_n2 else None} for c in numeric} for key in comps}
    n3 = {}
    if counts is not None:
        for m in msets:
            vals = {v: comps[(v, m)]["E_cause"] for v in cands}
            for v in cands:
                n3[(v, m)] = NU.n3_percentile(v, vals, kinds or cands, counts)
    ctx = G.Ctx(reaches, labels, trig, msets, cands, comps, sr.g, sr.lv, sr, sr.rule, class_members, facts)
    prof, cal, extra = G.gate_profiles(ctx)
    p_n1 = {k: pct[k]["E_cause"]["N1"] for k in comps}
    p_n2 = {k: pct[k]["E_cause"]["N2"] for k in comps}
    sl = G.shortlist(cands, msets, comps, prof, p_n1, p_n2, bridge)
    stop = G.stop_line(cands, msets, comps, prof, p_n1, p_n2, bridge, vb_failed)
    return {"candidates": cands, "components": comps, "exemplars": ex, "percentiles": pct, "n3": n3, "gates": prof,
            "calibration": cal, "gate_extra": extra, "shortlist": sl, "stop_line": stop}


# ---------------------------------------------------------------- the command line
def write(name, doc):
    os.makedirs(RUN_DIR, exist_ok=True)
    text = dumps_doc(doc)
    if len(text.encode("utf-8")) > 20_000_000:
        raise RuntimeError(f"{name} over 20 MB: write it under MM/work/p5p/")
    with open(os.path.join(RUN_DIR, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return text


def same(name, doc):
    p = os.path.join(RUN_DIR, name)
    return os.path.exists(p) and open(p, encoding="utf-8").read() == dumps_doc(doc)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd = argv[0]
    if cmd == "registered":
        return registered(argv[1:])
    check = cmd == "--check"
    if check:
        net_p5p.set_offline()
    fr = Frame()
    sr = fr.searcher()
    docs, stale = {}, []
    workers = par.Workers() if cmd in ("candidates", "--check", "sizes", "timings") else None
    try:
        W = {"workers": workers, "spec": ("real",)}
        if cmd in ("candidates", "--check"):
            reaches = reaches_of(sr, fr.starts, **W)
            docs["candidates"] = candidates_doc(fr, reaches)
            del reaches
        if cmd in ("n3", "--check"):
            cands = (docs.get("candidates") or load_json(os.path.join(RUN_DIR, FILES["candidates"])))["candidates"]
            docs["n3"] = n3_doc(fr, cands)
        if cmd in ("coverage", "--check"):
            docs["coverage"] = coverage_doc(fr, reaches_of(sr, fr.starts, nodes=False))
        if cmd in ("sizes", "--check"):
            docs["slices"] = slices_doc(fr)
            docs["va"] = va_doc(fr, sr, workers)
        if cmd == "timings":
            docs["timings"] = timings_doc(timing_harness(fr, workers))
    finally:
        if workers is not None:
            workers.close()
    if not docs:
        print(__doc__)
        return 2
    for k, doc in docs.items():
        pass
        if check:
            if not same(FILES[k], doc):
                stale.append(FILES[k])
        else:
            write(FILES[k], doc)
            print(k, "->", FILES[k], json.dumps(doc.get("counts", doc.get("by_route", doc.get("proposed", {}))), sort_keys=True)[:600])
    if check:
        tp = os.path.join(RUN_DIR, FILES["timings"])
        if not os.path.exists(tp) or not check_timings(load_json(tp)):
            stale.append(FILES["timings"] + " (PROPOSED counts do not follow from its measured times)")
        print("run --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
        return 0 if not stale else 1
    print("network", json.dumps(net_p5p.STATS, sort_keys=True), "live by endpoint (all runs)", json.dumps(net_p5p.counts(), sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
