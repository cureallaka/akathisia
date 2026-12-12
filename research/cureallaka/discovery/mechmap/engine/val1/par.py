"""P5p validation layer: the witness reach of many starts in worker processes (HANDOFF-2026-10-11 T3; the same code as
vstat.reach_start, start by start, so the result equals the serial one; the self-test checks it on SYNTHETIC worlds).

A graph spec names the graph a worker searches: ("real",) the frozen pass-2 pool; ("n1", k) the N1 network k of it
(nulls.rewired_graph with random.Random(20261004 * 100000 + k)); ("slice", cutoff) the sliced pool (run.slice_frame);
("world", name) a SYNTHETIC self-test world; ("reg", ...), ("reg_n1", ...), ("reg_slice", ...) and ("reg_slice_n1", ...)
P5o's registered traversed pool, its N1 networks, its slices and their N1 networks (regrun.searcher_of). Each worker loads the pool once (run.Frame) and keeps the last graph it
built. Results come back as plain dicts and are re-attached to the parent's own start objects, in start order.
Offline: no network call, no model call. Values are never printed here.
"""
import collections
import multiprocessing as mp
import os

import val1path  # noqa: F401  (first: the import path)
import vstat as V

_STATE = {}


def default_workers():
    return max(1, min(16, (os.cpu_count() or 2) - 4))


def _run_module():
    if "run" not in _STATE:
        _STATE["run"] = val1path.load("run_val1", os.path.join(val1path.HERE, "run.py"))
    return _STATE["run"]


def _searcher(spec):
    if _STATE.get("spec") == spec:
        return _STATE["sr"], _STATE["starts"]
    if spec[0] in ("reg", "reg_n1", "reg_slice", "reg_slice_n1"):
        import regrun  # P5o's registered pools (regrun.searcher_of); the P5p frame is never loaded for them
        sr, starts = regrun.searcher_of(spec, _STATE)
        _STATE.update(spec=spec, sr=sr, starts=starts)
        return sr, starts
    if spec[0] == "world":
        st = val1path.load("selftest_val1", os.path.join(val1path.HERE, "selftest.py"))
        sr, _g, _lv, starts, _ends = st.build(spec[1])
    else:
        run = _run_module()
        if "fr" not in _STATE:
            _STATE["fr"] = run.Frame()
        fr = _STATE["fr"]
        if spec[0] == "real":
            sr, starts = fr.searcher(), fr.starts
        elif spec[0] == "n1":
            import nulls as NU
            g2, _info = NU.rewired_graph(fr.pl.graph, fr.pl.levels, NU.rng_for(NU.N1_SEED, spec[1]))
            sr, starts = fr.searcher(g2), fr.starts
        elif spec[0] == "slice":
            sr, starts, _gs = run.slice_frame(fr, spec[1])
        else:
            raise ValueError(spec)
    _STATE.update(spec=spec, sr=sr, starts=starts)
    return sr, starts


def _work(args):
    spec, i, nodes = args
    sr, starts = _searcher(spec)
    r = V.reach_start(sr, starts[i], nodes=nodes)
    return i, ({v: dict(per) for v, per in r.nodes.items()}, {k: set(x) for k, x in r.lanes.items()}, dict(r.ends),
               {k: set(x) for k, x in r.end_lanes.items()}, set(r.unverified), r.walk_checks, r.searches)


def _work_va(args):
    import tslice as TS
    spec, i = args
    sr, starts = _searcher(spec)
    return i, sorted(TS.statements_on_paths(sr, starts[i]))


def _attach(start, payload):
    r = V.StartReach(start)
    nodes, lanes, ends, end_lanes, unver, wc, se = payload
    r.nodes = collections.defaultdict(dict, nodes)
    r.lanes = collections.defaultdict(set, lanes)
    r.ends = ends
    r.end_lanes = collections.defaultdict(set, end_lanes)
    r.unverified, r.walk_checks, r.searches = unver, wc, se
    return r


class Workers:
    """A pool of worker processes kept alive across calls (spawn; each worker loads the pool once)."""

    def __init__(self, n=None):
        self.n = n or default_workers()
        self.pool = mp.get_context("spawn").Pool(self.n)

    def reaches(self, spec, starts, nodes=True):
        out = [None] * len(starts)
        jobs = [(spec, i, nodes) for i in range(len(starts))]
        for i, payload in self.pool.imap_unordered(_work, jobs, chunksize=1):
            out[i] = _attach(starts[i], payload)
        return out

    def statements(self, spec, n_starts):
        """The union of tslice.statements_on_paths over the spec's starts (the V-A frame)."""
        out = set()
        for _i, sids in self.pool.imap_unordered(_work_va, [(spec, i) for i in range(n_starts)], chunksize=1):
            out.update(sids)
        return out

    def close(self):
        self.pool.close()
        self.pool.join()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


__all__ = ["Workers", "default_workers"]
