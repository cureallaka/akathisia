"""P5o: the registered validation run (HANDOFF-2026-10-11b T3 to T6; registry/validation-v1.json with
registry/validation-amendment-1.json; SPEC.md §8 V-A to V-D and V-F). Written before REGISTRATION-P5O.json and frozen
by it (P1). It computes; it never scores or ranks (constraint 12, SPEC P8); nothing is written to graph/.

    py -B discovery/mechmap/engine/val1/run.py registered            # T4: the full traversed pool (detached)
    py -B discovery/mechmap/engine/val1/run.py registered slices     # T5: the three sliced pools (detached)
    py -B discovery/mechmap/engine/val1/run.py registered vb         # T3: V-B on the traversed pool -> runs/P5O/vb.json
    py -B discovery/mechmap/engine/val1/run.py registered --check [full|slices] [--all-networks]   # default: both

Counts. n_N1, n_N2, the N1 wall-time guard, the minimum and the worker count are read from runs/P5O/counts.json, and
only when registry/REGISTRATION-P5O.json lists that file with its hash; every registered file must still match its
hash, else the run is BLOCKED (P1). Nothing here holds a count as a constant.
Pool. runs/P5O/pool.json (T3, V-A's consequence) names the routes dropped from the traversed pool: their records are
removed before engine v8 builds the pass-2 graph (as a slice removes post-cutoff records), its starts are rebuilt by
the same rules (an ADDED_START role drug with no usable statement left has no start), and the registered roles and
trigger classes of runs/P5P/roles.json are kept (a drug's role and class are properties of the drug and the state).
With no route dropped the starts must equal runs/P5P/starts.json.
Order of one build (T4 1): the real statistic for every mapping set (witness reach, components, exemplars); N2
(n_N2 permutations, seed 20261005); N3 (full pool only, registered PubMed counts); the gates and calibration; N1 in
seed order (network k = random.Random(20261004 * 100000 + k)) under the wall-time guard; then the percentiles, the
shortlist with bridge stability and the stop line. N1 guard (validation-amendment-1 counts): the networks are built
and scored one after another, each over the worker processes; a network that completes after the build's cumulative
N1 wall time has reached the guard is discarded and N1 stops; the count used is the number of complete networks
before it (at least n1_min, else N1_INFEASIBLE: no N1 percentile exists, and option B stops at that step). The guard
reads time only, never a value. Every network's UNVERIFIED count (a (node, end, sign) triple past the witness step
bound, I9-20: never counted) and its swap counts are recorded.
Per-network values are appended to MM/work/p5o/n1-<build>.jsonl as each network completes (a later process resumes
after the last complete line; the cumulative wall time carries over); their sha256 and rows go to the outputs.
Slices (validation-v1 time_slice; I9-16, I9-17): each cutoff's sliced traversed pool, the held-out drugs' own
start-to-target statements kept at any date; roles only from facts IN_SLICE at the cutoff (a role a drug holds in
runs/P5P/roles.json through a perturbation whose facts are IN_SLICE there; CONTROL_CAUSE always; a held-out or
excluded drug takes no class role); starts: engine v8's on the slice plus L0 starts for the slice's role drugs and the
held-out drugs with a usable statement there; the full run's n_N1 and n_N2 and its own N1 guard.
Slice metric: the share of the in-share held-out units whose drug has, in the sliced network, a witness with the
unit's sign through a candidate the slice shortlists (tslice.slice_metric). Its N1 null: the same share on each N1
network of the slice with the same shortlist (the held-out drugs' reach recomputed on the network); its N2 null: the
same share when each held-out unit's marker moves with its drug's role set under the slice's permutation k (a
permutation moves whole label sets within target-count bins, so the components' N2 and this one use the same
permutations); p_upper as validation-v1 nulls percentile. Corroborating only.
Heartbeat (P5): MM/work/p5o/<task>.heartbeat.json holds the phase, networks done, wall times and UNVERIFIED counts,
and DONE at the end; no value before the end. pid: MM/work/p5o/<task>.pid.
--check regenerates every output from the registered inputs and the cached per-network rows (whose hashes the
outputs record), recomputes the real statistic, N2, N3, the gates and the slice metric, and re-derives networks 0,
1 and the last one used of each build from their seeds (--all-networks: every network); exit 1 on any difference.
"""
import collections
import copy
import datetime
import hashlib
import json
import math
import os
import sys
import time

import val1path  # noqa: F401  (first: the import path)
from graph import MM, dumps_doc, read_jsonl, route_name
from graph8 import Graph8
from search import Start
from starts3 import starts_of3
import gates as G
import nulls as NU
import par
import pool as poolmod
import roles as RO
import tslice as TS
import vstat as V

RUN_DIR = os.path.join(MM, "runs", "P5O")
WORK_DIR = os.path.join(MM, "work", "p5o")
REG = os.path.join(MM, "registry")
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
REG_FILE = os.path.join(REG, "REGISTRATION-P5O.json")
COUNTS_FILE = os.path.join(RUN_DIR, "counts.json")
POOL_FILE = os.path.join(RUN_DIR, "pool.json")
SCHEMA = "mechmap/p5o/{}/v1"
LABEL = "REGISTERED"
MAX_TRACKED = 20_000_000
NUMERIC = ("E_cause", "E_cause_unsigned", "E_treat", "E_treat_unsigned", "E_neg", "E_neg_unsigned", "treat_control",
           "treat_control_unsigned", "ambiguity")
OUTPUT_RUN_FILES = ("pool.json", "vb.json", "va.json", "va-db.json")  # T3 files (inputs to T4 and T5, never registered)


class Blocked(Exception):
    pass


def run_module():
    return par._run_module()


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sha_lf(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


# ---------------------------------------------------------------- the registration, the counts and the pool
def registration_check(rec=None):
    """[changed or missing registered files] (P1: none may change after T2)."""
    rec = rec or load_json(REG_FILE)
    return sorted(p for p, h in rec["files"].items()
                  if not os.path.isfile(os.path.join(ROOT, p)) or sha_lf(os.path.join(ROOT, p)) != h)


def registered_counts(require_registration=True):
    """The registered counts (runs/P5O/counts.json), only when REGISTRATION-P5O.json lists the file with its hash."""
    if not os.path.exists(COUNTS_FILE):
        raise Blocked("runs/P5O/counts.json is missing")
    if require_registration:
        if not os.path.exists(REG_FILE):
            raise Blocked("registry/REGISTRATION-P5O.json is missing; the registered validation run is P5o's (P1)")
        rec = load_json(REG_FILE)
        key = rel(COUNTS_FILE)
        if rec["files"].get(key) != sha_lf(COUNTS_FILE):
            raise Blocked(f"{key} is not registered in REGISTRATION-P5O.json with its present hash")
        changed = registration_check(rec)
        if changed:
            raise Blocked(f"{len(changed)} registered files changed since registration (P1), first {changed[0]}")
    c = load_json(COUNTS_FILE)
    for k in ("n_N1", "n_N2", "n1_wall_time_guard_s", "n1_min", "workers", "cutoffs", "check_networks"):
        if k not in c:
            raise Blocked(f"runs/P5O/counts.json has no {k}")
    return c


def dropped_routes(path=POOL_FILE):
    if not os.path.exists(path):
        raise Blocked("runs/P5O/pool.json is missing: V-A's floors (T3) come first")
    return tuple(sorted(load_json(path)["dropped_routes"]))


def traversed_pool(drop=()):
    """engine v8's pass-2 pool without the records of the dropped routes (module docstring)."""
    pl = poolmod.load_pool()
    if not drop:
        return pl
    inp = copy.copy(pl.inp)
    inp.records = [r for r in pl.inp.records if route_name(r) not in set(drop)]
    g = Graph8(inp, poolmod.PASS, pl.classes)
    return poolmod.Pool(inp, g, pl.levels, pl.ends, pl.rule, pl.classes, pl.gtopdb)


def reg_starts(pl, roles, drop):
    R = run_module()
    if not drop:
        return R.extended_starts(pl, roles, check=True)
    added = []
    for d, row in sorted(roles["drugs"].items()):
        if row["start_status"] == "ADDED_START" and poolmod.subject_statements(pl.graph, d):
            added += RO.added_starts(pl, d, RO.added_basis(pl, d))
    return sorted(list(pl.starts) + added, key=Start.key)


class RegFrame:
    """The traversed pool, the registered roles, mapping sets, starts, labels, trigger classes and class members."""

    def __init__(self, drop=(), pl=None):
        R = run_module()
        self.drop = tuple(sorted(drop))
        self.pl = pl or traversed_pool(self.drop)
        self.roles = R.load_json(os.path.join(R.RUN_DIR, RO.ROLE_FILE))
        self.msets = V.mapping_sets(self.pl.inp.bridge)
        self.starts = reg_starts(self.pl, self.roles, self.drop)
        self.labels = {d: set(r["roles"]) for d, r in self.roles["drugs"].items() if r["roles"]}
        self.trig = self.roles["trigger_classes_if_cause"]["drugs"]
        self.class_members = {k: v["members"] for k, v in self.roles["classes"].items()}
        self.facts = read_jsonl(os.path.join(REG, "c-facts-v3.jsonl"))
        self.newdrugs = read_jsonl(os.path.join(REG, "newdrugs-v1.jsonl"))
        self.control_cause = {"chembl:" + d["chembl"] for d in R.reg("controls-v1.json")["cause_side"]["drugs"]}
        self._slices = {}

    def searcher(self, graph=None):
        return V.Searcher9(graph or self.pl.graph, self.pl.levels, set(self.pl.ends), rule=self.pl.rule)

    def resolve(self, pid):
        return run_module().resolved_id(self, pid)

    def slice(self, cut):
        if cut not in self._slices:
            self._slices[cut] = slice_build(self, cut)
        return self._slices[cut]


# ---------------------------------------------------------------- slices
class Slice:
    def __init__(self, cut, sr, starts, gs, labels, units, held, counts, blocked):
        self.cut, self.sr, self.starts, self.gs, self.labels = cut, sr, starts, gs, labels
        self.units, self.held, self.counts, self.blocked = units, held, counts, blocked


def drug_level(fr, src, d):
    if src == d:
        return True
    for e in fr.roles["perturbations"]:
        if e["id"] == src:
            return e.get("resolution") == "DRUG" and e.get("resolved") == d
    return False


def slice_labels(fr, cut, held):
    """drug -> roles at the cutoff (module docstring; I9-17) and the drugs that take no class role there."""
    in_slice = collections.defaultdict(set)
    blocked = set(held)
    for f in fr.facts:
        role = (f.get("time_slices") or {}).get(cut, {}).get("role")
        pid = f["perturbation"]["id"]
        if role == "IN_SLICE" and f.get("role_full_run") in RO.ROLE_OF_FACT:
            in_slice[pid].add(RO.ROLE_OF_FACT[f["role_full_run"]])
        if role != "IN_SLICE":
            d = fr.resolve(pid)
            if d:
                blocked.add(d)
    labels = {}
    for d, row in sorted(fr.roles["drugs"].items()):
        rs = set()
        for role, src in row["via"]:
            if role == "CONTROL_CAUSE":
                rs.add(role)
                continue
            if role not in in_slice.get(src, ()):
                continue
            if d in blocked and not drug_level(fr, src, d):
                continue
            rs.add(role)
        if rs:
            labels[d] = rs
    return labels, blocked


def slice_build(fr, cut):
    units = TS.held_out_units(fr.facts, fr.newdrugs, cut, fr.control_cause)
    held = sorted({fr.resolve(u["perturbation"]) for u in units if fr.resolve(u["perturbation"])})
    gs, sin, counts = TS.slice_graph(fr.pl.inp, fr.pl.levels, cut, fr.pl.classes, held)
    labels, blocked = slice_labels(fr, cut, held)
    base, _drugs, _adapt = starts_of3(gs, fr.pl.levels, sin)
    have = {st.node for st in base}
    sl = poolmod.Pool(sin, gs, fr.pl.levels, fr.pl.ends, fr.pl.rule, fr.pl.classes, fr.pl.gtopdb)
    extra = []
    for d in sorted(set(labels) | set(held)):
        if d.startswith("chembl:") and d not in have and poolmod.subject_statements(gs, d):
            extra += RO.added_starts(sl, d, RO.added_basis(sl, d))
    sr = V.Searcher9(gs, fr.pl.levels, set(fr.pl.ends), rule=fr.pl.rule)
    return Slice(cut, sr, sorted(base + extra, key=Start.key), gs, labels, units, held, counts, sorted(blocked))


# ---------------------------------------------------------------- worker graphs (par.py specs)
def searcher_of(spec, state):
    """(searcher, starts) for a registered spec in a worker: ("reg", drop), ("reg_n1", drop, k), ("reg_slice", drop,
    cut), ("reg_slice_n1", drop, cut, k)."""
    kind, drop = spec[0], tuple(spec[1])
    frames = state.setdefault("reg_frames", {})
    if drop not in frames:
        frames.clear()
        frames[drop] = RegFrame(drop)
    fr = frames[drop]
    if kind == "reg":
        return fr.searcher(), fr.starts
    if kind == "reg_n1":
        g2, _i = NU.rewired_graph(fr.pl.graph, fr.pl.levels, NU.rng_for(NU.N1_SEED, spec[2]))
        return fr.searcher(g2), fr.starts
    sl = fr.slice(spec[2])
    if kind == "reg_slice":
        return sl.sr, sl.starts
    if kind == "reg_slice_n1":
        g2, _i = NU.rewired_graph(sl.gs, fr.pl.levels, NU.rng_for(NU.N1_SEED, spec[3]))
        return V.Searcher9(g2, fr.pl.levels, set(fr.pl.ends), rule=fr.pl.rule), sl.starts
    raise ValueError(spec)


# ---------------------------------------------------------------- heartbeat and pid
class Beat:
    def __init__(self, task, path_dir=WORK_DIR):
        os.makedirs(path_dir, exist_ok=True)
        self.path = os.path.join(path_dir, f"{task}.heartbeat.json")
        self.pid_path = os.path.join(path_dir, f"{task}.pid")
        self.t0 = time.time()
        self.doc = {"task": task, "pid": os.getpid(), "status": "RUNNING", "phase": None, "builds": {}}

    def start(self):
        with open(self.pid_path, "w", encoding="utf-8") as f:
            f.write(str(os.getpid()))
        self.write()

    def write(self, **kw):
        self.doc.update(kw)
        self.doc["wall_s"] = round(time.time() - self.t0, 1)
        self.doc["at_utc"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        tmp = self.path + ".tmp"
        for _i in range(5):  # a reader holding the file open (Windows) must never stop the run: the beat is not an output
            try:
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(self.doc, f, indent=1, sort_keys=True)
                os.replace(tmp, self.path)
                return
            except OSError:
                time.sleep(0.2)

    def build(self, name, **kw):
        self.doc["builds"].setdefault(name, {}).update(kw)
        self.write()

    def end(self, status):
        self.write(status=status, phase="END")
        try:
            if os.path.exists(self.pid_path) and open(self.pid_path).read().strip() == str(os.getpid()):
                os.remove(self.pid_path)
        except OSError:
            pass


class NoBeat(Beat):
    def __init__(self):
        self.doc = {"builds": {}}

    def start(self):
        pass

    def write(self, **kw):
        pass

    def build(self, name, **kw):
        pass

    def end(self, status):
        pass


# ---------------------------------------------------------------- one build
def keys_of(cands, msets):
    return [(v, m) for m in msets for v in cands]


def null_row(comps, keys):
    return {c: [comps[k][c] for k in keys] for c in NUMERIC}


def held_reach(reaches, drugs, cands):
    """drug -> {"+1": [candidates], "-1": [...]} reached with that net sign to any end (the slice metric's input)."""
    out = {}
    for r in reaches:
        d = V.drug_of(r.start)
        if d not in drugs:
            continue
        row = out.setdefault(d, {"+1": set(), "-1": set()})
        for v, per in r.nodes.items():
            if v not in cands:
                continue
            for (_e, nc) in per:
                if nc in row:
                    row[nc].add(v)
    return {d: {s: sorted(x) for s, x in row.items()} for d, row in sorted(out.items())}


def n1_cache_path(build):
    return os.path.join(WORK_DIR, f"n1-{build}.jsonl")


def read_n1_cache(path, keys_sha):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.endswith("\n"):
                break  # a line cut by a stopped process: dropped, its network rebuilt
            try:
                r = json.loads(line)
            except ValueError:
                break
            if r.get("keys_sha256") != keys_sha or r["k"] != len(rows):
                raise Blocked(f"{rel(path)} does not continue this build (keys or network order)")
            rows.append(r)
    return rows


def truncate_cache(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n")


def run_n1(build, spec_of, starts, workers, labels, trig, msets, cands, keys, counts, beat, held=None, check_ks=None,
           clock=time.time, cache_dir=None):
    """The N1 networks of one build in seed order under the wall-time guard (module docstring). Returns (rows used,
    status). check_ks: re-derive only these networks and return their rows (the --check path)."""
    keys_sha = hashlib.sha256(json.dumps([list(k) for k in keys]).encode("utf-8")).hexdigest()
    n_target, guard, n_min = counts["n_N1"], counts["n1_wall_time_guard_s"], counts["n1_min"]

    def one(k):
        t0 = clock()
        reaches = workers.reaches(spec_of(k), starts)
        comps = V.components(V.per_drug(reaches), labels, trig, msets, cands)
        row = {"k": k, "keys_sha256": keys_sha, "values": null_row(comps, keys),
               "unverified": sum(len(r.unverified) for r in reaches)}
        if held is not None:
            row["held_reach"] = held_reach(reaches, held, cands)
        return row, clock() - t0

    if check_ks is not None:
        return [one(k)[0] for k in check_ks], None
    path = os.path.join(cache_dir, f"n1-{build}.jsonl") if cache_dir else n1_cache_path(build)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rows = read_n1_cache(path, keys_sha)
    truncate_cache(path, rows)
    cum = sum(r["wall_s"] for r in rows)
    status = None
    if rows and rows[-1].get("guard_stop"):
        rows, status = rows[:-1], "GUARD_REACHED"
    while status is None and len(rows) < n_target:
        k = len(rows)
        row, wall = one(k)
        cum_end = cum + wall
        row["wall_s"] = round(wall, 3)
        if cum_end >= guard:
            row["guard_stop"] = True  # completed after the guard: recorded, never used
            with open(path, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
            status = "GUARD_REACHED"
            break
        cum = cum_end
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
        rows.append(row)
        beat.build(build, phase="N1", networks_done=len(rows), n1_wall_s=round(cum, 1),
                   unverified_total=sum(r["unverified"] for r in rows))
    if status is None:
        status = "COMPLETE"
    if len(rows) < n_min:
        status = "N1_INFEASIBLE"
    return rows, status


def n1_values(rows, keys):
    """(cand, set) -> component -> [values over the networks used]."""
    out = {k: {c: [] for c in NUMERIC} for k in keys}
    for r in rows:
        for c in NUMERIC:
            for k, x in zip(keys, r["values"][c]):
                out[k][c].append(x)
    return out


def n2_values(R, labels, trig, msets, cands, bins, keys, n_n2):
    labs = {d: labels.get(d, set()) for d in bins}
    out = {k: {c: [] for c in NUMERIC} for k in keys}
    for k in range(n_n2):
        c3 = V.components(R, NU.permute(labs, bins, NU.rng_for(NU.N2_SEED, k)), trig, msets, cands)
        for key in keys:
            for c in NUMERIC:
                out[key][c].append(c3[key][c])
    return out


def bins_of(sr, starts):
    sbd = collections.defaultdict(list)
    for st in starts:
        if V.drug_of(st):
            sbd[st.node].append(st)
    return NU.drug_bins(sr.g, sr.lv, sbd)


def percentiles(comps, keys, n1, n2, n1_ok):
    return {k: {c: {"N1": NU.p_upper(comps[k][c], n1[k][c]) if n1_ok else None, "N2": NU.p_upper(comps[k][c], n2[k][c])}
                for c in NUMERIC} for k in keys}


def slice_share(units, reach_of_drug, resolve, shortlisted):
    """tslice.slice_metric over a drug -> {"+1": [...], "-1": [...]} reach table (the N1 rows' form)."""
    S = set(shortlisted)
    share_units = [u for u in units if u["in_share"]]

    def reached(u, d):
        return bool(d) and bool(S & set((reach_of_drug.get(d) or {}).get(u["sign"], ())))
    hit = sum(1 for u in share_units if reached(u, resolve(u["perturbation"])))
    return hit, len(share_units)


def build_run(name, sr, starts, labels, trig, class_members, msets, bridge, workers, spec_real, spec_n1, counts, beat,
              facts=(), vb_failed=False, n3=None, held=None, check=None, n1kw=None):
    """Every output of one build (the order of the module docstring). check: {"n1_rows": cached rows, "ks": [...]}
    re-derives those networks and compares them with the cache instead of running N1."""
    beat.build(name, phase="REAL")
    reaches = workers.reaches(spec_real, starts) if workers is not None else [V.reach_start(sr, st) for st in starts]
    cands = V.candidates_of(reaches, msets)
    keys = keys_of(cands, msets)
    R = V.per_drug(reaches)
    comps = V.components(R, labels, trig, msets, cands)
    ex = V.exemplars(sr, reaches, labels, msets, cands, sr.g)
    real_unver = sum(len(r.unverified) for r in reaches)
    beat.build(name, phase="N2", unverified_real=real_unver)
    bins = bins_of(sr, starts)
    n2 = n2_values(R, labels, trig, msets, cands, bins, keys, counts["n_N2"])
    n3v = {}
    if n3 is not None:
        kinds, cnt = n3
        for m in msets:
            vals = {v: comps[(v, m)]["E_cause"] for v in cands}
            kind_of = dict(kinds)
            for v in cands:
                kind_of.setdefault(v, cands[v])
                n3v[(v, m)] = NU.n3_percentile(v, vals, kind_of, cnt)
    beat.build(name, phase="GATES")
    ctx = G.Ctx(reaches, labels, trig, msets, cands, comps, sr.g, sr.lv, sr, sr.rule, class_members, facts)
    prof, cal, extra = G.gate_profiles(ctx)
    beat.build(name, phase="N1")
    held_set = set(held or ())
    if check is None:
        rows, n1_status = run_n1(name, spec_n1, starts, workers, labels, trig, msets, cands, keys, counts, beat,
                                 held=held_set if held is not None else None, **(n1kw or {}))
        n1_diff = None
    else:
        rows, n1_status = check["n1_rows"], check["n1_status"]
        got = run_n1(name, spec_n1, starts, workers, labels, trig, msets, cands, keys, counts, beat,
                     held=held_set if held is not None else None, check_ks=check["ks"], **(n1kw or {}))[0]
        want = {r["k"]: {x: r.get(x) for x in ("values", "unverified", "held_reach")} for r in rows}
        n1_diff = [g["k"] for g in got if {x: g.get(x) for x in ("values", "unverified", "held_reach")} != want.get(g["k"])]
    n1_ok = n1_status != "N1_INFEASIBLE"
    n1 = n1_values(rows, keys)
    pct = percentiles(comps, keys, n1, n2, n1_ok)
    p_n1 = {k: pct[k]["E_cause"]["N1"] for k in keys}
    p_n2 = {k: pct[k]["E_cause"]["N2"] for k in keys}
    sl = G.shortlist(cands, msets, comps, prof, p_n1, p_n2, bridge)
    stop = G.stop_line(cands, msets, comps, prof, p_n1, p_n2, bridge, vb_failed)
    beat.build(name, phase="DONE", networks_done=len(rows), n1_status=n1_status,
               unverified_total=sum(r["unverified"] for r in rows))
    return {"reaches": reaches, "cands": cands, "keys": keys, "comps": comps, "exemplars": ex, "n2": n2, "n3": n3v,
            "prof": prof, "cal": cal, "extra": extra, "rows": rows, "n1_status": n1_status, "pct": pct, "shortlist": sl,
            "stop": stop, "bins": bins, "R": R, "real_unverified": real_unver, "n1_diff": n1_diff}


def slice_metric_doc(res, units, resolve, labels, n_n2):
    """The slice metric with its N1 and N2 percentiles (module docstring)."""
    S = res["shortlist"]["bridge_stable"]
    held = sorted({resolve(u["perturbation"]) for u in units if resolve(u["perturbation"])})
    real = held_reach(res["reaches"], set(held), res["cands"])
    hit, n = slice_share(units, real, resolve, S)
    mixed = [u for u in units if not u["in_share"]]
    mixed_hit = sum(1 for u in mixed if resolve(u["perturbation"]) and set(S) & set(
        (real.get(resolve(u["perturbation"])) or {}).get(u["sign"], ())))
    n1_hits = [slice_share(units, r["held_reach"], resolve, S)[0] for r in res["rows"]]
    by_drug_units = collections.defaultdict(list)
    for u in units:
        if u["in_share"] and resolve(u["perturbation"]):
            by_drug_units[resolve(u["perturbation"])].append(u["unit"])
    bins = res["bins"]
    labs = {d: set(labels.get(d, set())) | {"HO:" + x for x in by_drug_units.get(d, ())} for d in bins}
    all_reach = held_reach(res["reaches"], set(bins), res["cands"])
    sign_of = {u["unit"]: u["sign"] for u in units}
    n2_hits = []
    for k in range(n_n2):
        perm = NU.permute(labs, bins, NU.rng_for(NU.N2_SEED, k))
        h = 0
        for d, ls in perm.items():
            for lab in ls:
                if lab.startswith("HO:") and set(S) & set((all_reach.get(d) or {}).get(sign_of[lab[3:]], ())):
                    h += 1
        n2_hits.append(h)
    n1_ok = res["n1_status"] != "N1_INFEASIBLE"
    return {"shortlist_used": S if S else "NO_CANDIDATE", "in_share": n, "reached": hit,
            "share": (hit / n) if n else None, "mixed_units": len(mixed), "mixed_reached_with_plus_sign": mixed_hit,
            "held_out_units_without_a_start_drug": sum(1 for u in units if u["in_share"] and resolve(u["perturbation"]) not in bins),
            "N1": {"networks": len(n1_hits), "p_upper": NU.p_upper(hit, n1_hits) if n1_ok and n else None,
                   "null_reached_distribution": dict(sorted(collections.Counter(n1_hits).items()))},
            "N2": {"permutations": len(n2_hits), "p_upper": NU.p_upper(hit, n2_hits) if n else None,
                   "null_reached_distribution": dict(sorted(collections.Counter(n2_hits).items()))},
            "standing": "corroborating only: printed beside the stop-line decision, never as its reason (validation-v1 "
                        "time_slice standing)"}


# ---------------------------------------------------------------- outputs
def jkey(k):
    return f"{k[0]}|{k[1]}"


def cache_facts(build):
    p = n1_cache_path(build)
    if not os.path.exists(p):
        return None
    with open(p, "rb") as f:
        b = f.read()
    return {"file": rel(p), "sha256": hashlib.sha256(b).hexdigest(), "rows": b.count(b"\n"), "bytes": len(b)}


def candidates_doc(res, msets, name):
    out = {}
    for (v, m) in res["keys"]:
        row = dict(res["comps"][(v, m)])
        row["null_percentiles"] = res["pct"][(v, m)]
        if res["n3"]:
            row["N3"] = res["n3"][(v, m)]
        out.setdefault(m, {})[v] = row
    kinds = collections.Counter(res["cands"].values())
    return {"label": LABEL, "schema": SCHEMA.format("candidates"), "build": name,
            "registry": "validation-v1.json vectors, nulls; validation-amendment-1.json",
            "rule": "per candidate and mapping set every component (vstat.components: E_cause with its trigger classes, "
                    "the classes that count for breadth (OTHER never counts) and its per-C-term breakdown; E_treat; "
                    "E_neg; treat_control; the unsigned counts; ambiguity), each numeric component's p_upper under N1 "
                    "and N2 (None when N1 is N1_INFEASIBLE) and, for the full pool, the N3 standing. Never combined, "
                    "never ranked",
            "mapping_sets": list(msets), "candidates": len(res["cands"]), "by_kind": dict(sorted(kinds.items())),
            "kinds": res["cands"], "per_set": out}


def exemplars_doc(res, name):
    return {"label": LABEL, "schema": SCHEMA.format("exemplars"), "build": name,
            "rule": "per candidate, mapping set and component: the lanes of its supporting paths and, per supporting "
                    "drug, one shortest witness (I9-18) with its weakest link, route mix, verification mix, species and "
                    "state profile",
            "exemplars": {jkey(k): v for k, v in sorted(res["exemplars"].items())}}


def gates_doc(res, name, msets):
    verd = collections.Counter()
    for k, p in res["prof"].items():
        for g, x in p["verdicts"].items():
            verd[f"{k[1]}|{g}|{x}"] += 1
    return {"label": LABEL, "schema": SCHEMA.format("gates"), "build": name,
            "registry": "validation-v1.json gates; validation-amendment-1.json; review-p5p-2026-10-11.json P5P-D1",
            "rule": "SPEC Appendix C as queries per candidate and mapping set (gates.py); presence only, never order; "
                    "G1 UNASSESSABLE (P5P-D1), G2 and G9 UNASSESSABLE, G7 listed with weight 0, G8 reported and never FAIL",
            "verdict_counts": dict(sorted(verd.items())),
            "profiles": {jkey(k): v for k, v in sorted(res["prof"].items())},
            "calibration": res["cal"], "extra": res["extra"],
            "controls": {m: {v: {"E_neg": res["comps"][(v, m)]["E_neg"], "E_neg_drugs": res["comps"][(v, m)]["E_neg_drugs"],
                                 "treat_control": res["comps"][(v, m)]["treat_control"],
                                 "treat_control_drugs": res["comps"][(v, m)]["treat_control_drugs"]}
                             for v in res["cands"]} for m in msets}}


def nulls_doc(res, name, counts, build_key):
    rows = res["rows"]
    return {"label": LABEL, "schema": SCHEMA.format("nulls"), "build": name,
            "registry": "validation-v1.json nulls; validation-amendment-1.json counts; runs/P5O/counts.json",
            "n_N1_registered": counts["n_N1"], "n_N1_used": len(rows), "n1_status": res["n1_status"],
            "n_N2": counts["n_N2"], "seeds": {"N1": NU.N1_SEED, "N2": NU.N2_SEED, "N3": NU.N3_SEED},
            "unverified_real": res["real_unverified"],
            "unverified_per_network": [r["unverified"] for r in rows],
            "unverified_total_networks": sum(r["unverified"] for r in rows),
            "n1_cache": cache_facts(build_key),
            "rule": "N1 in seed order under the wall-time guard (validation-amendment-1 counts); UNVERIFIED triples never "
                    "count (I9-20); per-network values in the cache file named here (its sha256 and rows); wall times "
                    "are in run-log.json (a measurement)"}


def shortlist_doc(res, name):
    sl = res["shortlist"]
    return {"label": LABEL, "schema": SCHEMA.format("shortlist"), "build": name,
            "registry": "validation-v1.json shortlist; thresholds-v1.json shortlist; validation-amendment-1.json other_classes",
            "rule": "per mapping set: two counted trigger classes (two distinct drugs, OTHER never counts), E_cause "
                    "p_upper <= 0.05 under N1 and N2, E_neg <= 0, no FAIL among G1-G6 and G8-G11; then bridge-stable "
                    "across mapping sets. Alphabetical, never ranked",
            "answer": sl["answer"], "bridge_stable": sl["bridge_stable"], "bridge_dependent": sl["bridge_dependent"],
            "status": sl["status"], "failing": sl["failing"],
            "failure_reasons_by_criterion": {m: dict(sorted(collections.Counter(c for f in fl.values() for c in f).items()))
                                             for m, fl in sl["failing"].items()}}


def stop_doc(res, name, vb_failed, slice_docs=None):
    return {"label": LABEL, "schema": SCHEMA.format("stop-line"), "build": name,
            "registry": "validation-v1.json stop_line (SPEC §8 V-F)", "vb_failed": vb_failed,
            "criteria": res["stop"]["criteria"], "decision": res["stop"]["decision"],
            "rule": "any criterion that HOLDS stops the approach as specified, to be re-registered or parked by the maintainer; "
                    "VACUOUS: no candidate clears both nulls in any set. The time slice is printed beside the decision, "
                    "never as its reason"}


def coverage_doc(fr, res, name):
    R = run_module()
    cov = R.coverage_doc(fr, res["reaches"])
    cov["label"], cov["schema"], cov["build"] = LABEL, SCHEMA.format("coverage"), name
    return cov


def gaps_doc(res, name, fr_roles=None):
    unass = collections.Counter()
    for k, p in res["prof"].items():
        for g, x in p["verdicts"].items():
            if x == "UNASSESSABLE":
                unass[g] += 1
    no_start = sorted(d for d, r in (fr_roles or {}).get("drugs", {}).items() if r["roles"] and r["start_status"] == "NO_START")
    return {"label": LABEL, "schema": SCHEMA.format("gaps"), "build": name,
            "rule": "the gap register: every UNASSESSABLE gate verdict (by gate), the role drugs with no start, the "
                    "engagement tier of every start-to-target step (ENGAGEMENT_UNKNOWN), the deferred candidate kinds "
                    "and the UNVERIFIED triples",
            "unassessable_by_gate": dict(sorted(unass.items())), "role_drugs_no_start": no_start,
            "engagement": "ENGAGEMENT_UNKNOWN for every start-to-target step (validation-v1 starts engagement)",
            "deferred": "state-specific edges and connected modules not built (validation-v1 candidates deferred)",
            "unverified_real": res["real_unverified"]}


def write_doc(name, doc, subdir=None, written=None, check=False, stale=None):
    """Write (or compare under --check) one output; over 20 MB it goes to MM/work/p5o/ and its sha256 is listed."""
    text = dumps_doc(doc)
    b = text.encode("utf-8")
    d = os.path.join(RUN_DIR, subdir) if subdir else RUN_DIR
    if len(b) > MAX_TRACKED:
        d = os.path.join(WORK_DIR, subdir) if subdir else WORK_DIR
    p = os.path.join(d, name)
    if check:
        if not os.path.exists(p) or open(p, encoding="utf-8").read() != text:
            stale.append(rel(p))
    else:
        os.makedirs(d, exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    if written is not None:
        written[rel(p)] = {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b), "tracked": len(b) <= MAX_TRACKED}
    return p


def outputs(fr, res, name, subdir, counts, vb_failed, written, check, stale, cache_key, metric=None):
    write_doc("candidates.json", candidates_doc(res, fr.msets, name), subdir, written, check, stale)
    write_doc("exemplars.json", exemplars_doc(res, name), subdir, written, check, stale)
    write_doc("gates.json", gates_doc(res, name, fr.msets), subdir, written, check, stale)
    write_doc("nulls.json", nulls_doc(res, name, counts, cache_key), subdir, written, check, stale)
    write_doc("shortlist.json", shortlist_doc(res, name), subdir, written, check, stale)
    write_doc("stop-line.json", stop_doc(res, name, vb_failed), subdir, written, check, stale)
    write_doc("gaps.json", gaps_doc(res, name, fr.roles), subdir, written, check, stale)
    if metric is not None:
        write_doc("slice-metric.json", dict({"label": LABEL, "schema": SCHEMA.format("slice-metric"), "build": name}, **metric),
                  subdir, written, check, stale)


def vb_failed_of():
    p = os.path.join(RUN_DIR, "vb.json")
    if not os.path.exists(p):
        raise Blocked("runs/P5O/vb.json is missing: V-B on the traversed pool (T3) comes first")
    return not load_json(p)["pass"]


def n3_inputs():
    R = run_module()
    doc = R.load_json(os.path.join(R.RUN_DIR, "n3-counts.json"))
    kinds = {r["id"]: r["kind"] for r in doc["rows"]}
    cnt = {r["id"]: r["count"] for r in doc["rows"] if r["status"] == "OK"}
    return kinds, cnt


def run_log(task, entry):
    p = os.path.join(RUN_DIR, "run-log.json")
    log = load_json(p) if os.path.exists(p) else {"label": LABEL, "schema": SCHEMA.format("run-log"),
                                                  "rule": "measurements of the detached runs (wall times, counts used, "
                                                          "UNVERIFIED totals); not byte-reproducible by design",
                                                  "runs": {}}
    log["runs"][task] = entry
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps_doc(log))


# ---------------------------------------------------------------- the commands
def full(argv, check=False):
    counts = registered_counts()
    drop = dropped_routes()
    vb_failed = vb_failed_of()
    task = "t4-full"
    beat = NoBeat() if check else Beat(task)
    beat.start()
    t0 = time.time()
    status = "ERROR"
    workers = par.Workers(counts["workers"])
    try:
        beat.write(phase="LOAD")
        fr = RegFrame(drop)
        sr = fr.searcher()
        spec_real = ("reg", drop)
        spec_n1 = lambda k: ("reg_n1", drop, k)  # noqa: E731
        chk = check_inputs("full", counts, argv) if check else None
        res = build_run("full", sr, fr.starts, fr.labels, fr.trig, fr.class_members, fr.msets, fr.pl.inp.bridge, workers,
                        spec_real, spec_n1, counts, beat, facts=fr.facts, vb_failed=vb_failed, n3=n3_inputs(), check=chk)
        stale, written = [], {}
        outputs(fr, res, "full", None, counts, vb_failed, written, check, stale, "full")
        write_doc("coverage.json", coverage_doc(fr, res, "full"), None, written, check, stale)
        if check:
            return report_check("full", res, stale)
        run_log(task, {"wall_s": round(time.time() - t0, 1), "n_N1_used": len(res["rows"]), "n1_status": res["n1_status"],
                       "n1_wall_s": round(sum(r["wall_s"] for r in res["rows"]), 1),
                       "unverified_real": res["real_unverified"],
                       "unverified_total_networks": sum(r["unverified"] for r in res["rows"]),
                       "dropped_routes": list(drop), "workers": counts["workers"], "outputs": written})
        status = "DONE"
        print(f"registered full: {len(res['rows'])} N1 networks ({res['n1_status']}), outputs {len(written)}")
        return 0
    finally:
        workers.close()
        beat.end(status if not check else "CHECK")


def slices(argv, check=False):
    counts = registered_counts()
    drop = dropped_routes()
    vb_failed = vb_failed_of()
    task = "t5-slices"
    beat = NoBeat() if check else Beat(task)
    beat.start()
    t0 = time.time()
    status = "ERROR"
    workers = par.Workers(counts["workers"])
    stale, written, log = [], {}, {}
    try:
        beat.write(phase="LOAD")
        fr = RegFrame(drop)
        for cut in counts["cutoffs"]:
            name = "slice-" + cut[:4]
            sl = fr.slice(cut)
            spec_real = ("reg_slice", drop, cut)
            spec_n1 = lambda k, cut=cut: ("reg_slice_n1", drop, cut, k)  # noqa: E731
            held = sorted({fr.resolve(u["perturbation"]) for u in sl.units if fr.resolve(u["perturbation"])})
            chk = check_inputs(name, counts, argv) if check else None
            t1 = time.time()
            res = build_run(name, sl.sr, sl.starts, sl.labels, fr.trig, fr.class_members, fr.msets, fr.pl.inp.bridge,
                            workers, spec_real, spec_n1, counts, beat, facts=fr.facts, vb_failed=vb_failed, held=held,
                            check=chk)
            metric = slice_metric_doc(res, sl.units, fr.resolve, sl.labels, counts["n_N2"])
            metric.update({"cutoff": cut, "primary": cut == counts["cutoffs"][0], "slice_records": sl.counts,
                           "starts": len(sl.starts), "role_drugs": len(sl.labels),
                           "labels_by_role": dict(sorted(collections.Counter(r for x in sl.labels.values() for r in x).items())),
                           "held_out_units": len(sl.units), "held_out_drugs": len(held),
                           "no_class_role_drugs": len(sl.blocked)})
            outputs(fr, res, name, name, counts, vb_failed, written, check, stale, name, metric=metric)
            if check and res["n1_diff"]:
                stale.append(f"{name} N1 networks {res['n1_diff']} differ from the cache")
            log[name] = {"wall_s": round(time.time() - t1, 1), "n_N1_used": len(res["rows"]), "n1_status": res["n1_status"],
                         "n1_wall_s": round(sum(r.get("wall_s", 0) for r in res["rows"]), 1),
                         "unverified_real": res["real_unverified"],
                         "unverified_total_networks": sum(r["unverified"] for r in res["rows"])}
        if check:
            print("registered slices --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
            return 0 if not stale else 1
        run_log(task, {"wall_s": round(time.time() - t0, 1), "builds": log, "dropped_routes": list(drop),
                       "workers": counts["workers"], "outputs": written})
        status = "DONE"
        print("registered slices: " + ", ".join(f"{k} {v['n_N1_used']} N1 ({v['n1_status']})" for k, v in log.items()))
        return 0
    finally:
        workers.close()
        beat.end(status if not check else "CHECK")


def check_inputs(build, counts, argv):
    """The --check inputs of one build: the cached rows used (their count from nulls.json) and the networks to re-derive."""
    sub = None if build == "full" else build
    nd = os.path.join(RUN_DIR, sub, "nulls.json") if sub else os.path.join(RUN_DIR, "nulls.json")
    if not os.path.exists(nd):
        raise Blocked(f"{rel(nd)} is missing: nothing to check")
    nulls = load_json(nd)
    path = n1_cache_path(build)
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if not r.get("guard_stop"):
                rows.append(r)
    rows = rows[:nulls["n_N1_used"]]
    cf = cache_facts(build)
    used = len(rows)
    if "--all-networks" in argv:
        ks = list(range(used))
    else:
        ks = sorted({k if k >= 0 else used + k for k in counts["check_networks"] if -used <= k < used})
    return {"n1_rows": rows, "n1_status": nulls["n1_status"], "ks": ks, "cache": cf}


def report_check(build, res, stale):
    if res["n1_diff"]:
        stale.append(f"{build} N1 networks {res['n1_diff']} differ from the cache")
    print(f"registered {build} --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
    return 0 if not stale else 1


def vb_doc(fr):
    """V-B (vb-v2.json) on the traversed pool: tools/vb.py's evaluate_v2 over the statements the run traverses (the
    pass-2 graph's usable statements) that vb's traversable() also admits (vocab-v3); never adds or edits a statement."""
    tools = os.path.join(MM, "tools")
    vb = val1path.load("vb_tool", os.path.join(tools, "vb.py"))
    saved = vb.VOCAB
    vb.VOCAB = vb.load_registry("vocab-v3.json")
    try:
        stmts = [fr.pl.graph.usable[s] for s in sorted(fr.pl.graph.usable)]
        links = vb.evaluate_v2(stmts, fr.pl.inp.entities, vb.load_registry("vb-v2.json"))
        trav = sum(1 for s in stmts if vb.traversable(s))
    finally:
        vb.VOCAB = saved
    return {"label": LABEL, "schema": SCHEMA.format("vb"), "registry": "vb-v2.json; validation-v1.json vb",
            "rule": "vb-v2 on the pool the registered run traverses (after V-A's consequence): a link is FOUND when a "
                    "statement of the traversed pass-2 graph that vb's traversable() admits matches it; pass = all ten "
                    "links FOUND; a failure is stop-line criterion 1",
            "dropped_routes": list(fr.drop), "statements_traversed": len(stmts), "vb_traversable": trav,
            "links": links, "found": sum(1 for l in links if l["status"] == "FOUND"),
            "partial": sum(1 for l in links if l["status"] == "PARTIAL"),
            "missing": [l["id"] for l in links if l["status"] == "MISSING"],
            "pass": all(l["status"] == "FOUND" for l in links)}


def vb_command(argv):
    registered_counts()
    drop = dropped_routes()
    fr = RegFrame(drop)
    doc = vb_doc(fr)
    p = os.path.join(RUN_DIR, "vb.json")
    if "--check" in argv:
        ok = os.path.exists(p) and open(p, encoding="utf-8").read() == dumps_doc(doc)
        print("registered vb --check: " + ("identical" if ok else "STALE"))
        return 0 if ok else 1
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps_doc(doc))
    print(f"vb: found {doc['found']}/{len(doc['links'])}, missing {doc['missing']}, pass {doc['pass']}")
    return 0


def main(argv):
    try:
        if argv[:1] == ["vb"]:
            return vb_command(argv[1:])
        check = "--check" in argv
        rest = [a for a in argv if a != "--check"]
        what = rest[0] if rest and not rest[0].startswith("--") else ("all" if check else "full")
        if check and what == "all":
            a = full(rest, True)
            b = slices(rest, True)
            print("run registered --check: " + ("identical" if a == 0 and b == 0 else "STALE"))
            return 0 if a == 0 and b == 0 else 1
        if what == "slices":
            return slices(rest, check)
        if what == "full":
            return full(rest, check)
        print(__doc__)
        return 2
    except Blocked as e:
        print(f"BLOCKED: {e}")
        return 3


__all__ = ["Blocked", "RegFrame", "build_run", "main", "registered_counts", "run_n1", "searcher_of", "slice_build",
           "slice_labels", "slice_metric_doc", "slice_share", "vb_doc"]
