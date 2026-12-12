"""RSI-1 T0 s6 (HANDOFF-2026-10-13): rebuild store r3e offline into a scratch path and compare it with the tracked one.

Runs tools/r3e_store.py `run("build")` unchanged, offline, under tools/rsi1_guard.py (no evaluation-layer path, no
socket), into work/rsi1/baseline/{work,store}; then compares every store file with store/r3e/ (manifest.json as JSON,
the rest by LF-normalised sha256) and every work file with work/store-r3e/. Prints the manifest counts (brief F2) and
any cache miss. Exit 0 only when every file is identical.

    py -B discovery/mechmap/tools/rsi1_baseline.py
    py -B discovery/mechmap/tools/rsi1_baseline.py r3f   # S2, before T3: tools/r3f_store.py run(False) into
        work/rsi1/baseline-r3f/, its names tables and lookup-cap file read from copies under that folder (nothing of
        work/p5n/ is written), compared with store/r3f/ and work/store-r3f/ (every file by LF-normalised sha256)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi1_guard  # noqa: E402

rsi1_guard.install(network=False)

import collections  # noqa: E402

import net  # noqa: E402
import net_p3e  # noqa: E402
import r3_store as rs  # noqa: E402
import r3e_store as res  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "work", "rsi1", "baseline")
# 2026-10-21: archive moved <archive> -> <archive>\aka-cache-archive (maintainer move; bytes unchanged).
MANIFEST = r"<work>\<archive>\aka-cache-archive\mechmap-2026-10-12\MANIFEST.tsv"
SERVED = collections.Counter()
SERVED_KEYS = collections.defaultdict(set)
MISSES = []
UNRESTORED = ("http-p2c", "http-p2d")   # earlier than http-p2b in net_p3c.ROOTS_READ, not restorable (brief 1.2)


def archive_roots():
    """cache key -> archive roots holding it (the archive's MANIFEST.tsv)."""
    out = collections.defaultdict(list)
    with open(MANIFEST, encoding="utf-8") as f:
        next(f)
        for line in f:
            path = line.split("\t", 1)[0]
            out[path.rsplit("/", 1)[-1][:-5]].append(path.split("/", 1)[0])
    return out


def attribute():
    """Count the cache root that serves each request (net_p3e.cached_path wrapped in this process only)."""
    inner = net_p3e.cached_path

    def wrapped(method, url, body=""):
        p = inner(method, url, body)
        if p is None:
            MISSES.append(net.cache_key(method, url, body))
            SERVED["MISS"] += 1
        else:
            root = os.path.basename(os.path.dirname(os.path.dirname(p)))
            SERVED[root] += 1
            SERVED_KEYS[root].add(net.cache_key(method, url, body))
        return p
    net_p3e.cached_path = wrapped


def main():
    w, s = os.path.join(OUT, "work"), os.path.join(OUT, "store")
    attribute()
    try:
        man, qc = res.run("build", False, w, s)
    except net.CacheMiss as e:
        roots = archive_roots()
        print("CACHE_MISS", str(e)[:300], "archive roots", json.dumps({k: roots.get(k) for k in MISSES}))
        print("served", json.dumps(dict(sorted(SERVED.items()))))
        return 2
    print("served", json.dumps(dict(sorted(SERVED.items()))))
    roots = archive_roots()
    print("shadowed by an unrestored earlier root", json.dumps({r: sum(1 for k in SERVED_KEYS[r] if set(roots.get(k, [])) & set(UNRESTORED))
                                                                for r in ("http-p2b", "http")}))
    print(json.dumps({k: man[k] for k in ("statements_extracted", "admitted", "quarantined", "papers_selected")}))
    print("quarantined", json.dumps(qc["quarantined"]))
    bad = []
    for d_new, d_old, names in ((w, res.WORK_R3E, res.WORK_FILES), (s, res.STORE_R3E, res.STORE_FILES)):
        for n in names:
            a, b = os.path.join(d_new, n), os.path.join(d_old, n)
            same = rs.read_json(a) == rs.read_json(b) if n == "manifest.json" else (
                os.path.exists(b) and rs.sha_lf(a) == rs.sha_lf(b))
            print("compare", os.path.relpath(b, MM).replace(os.sep, "/"), "IDENTICAL" if same else "DIFFERENT")
            if not same:
                bad.append(n)
    print("net", json.dumps(net.STATS))
    print("rsi1_baseline:", "identical" if not bad else "DIFFERENT " + ",".join(bad))
    return 0 if not bad else 1


def main_r3f():
    import shutil
    import r3f_store as rfs
    out = os.path.join(MM, "work", "rsi1", "baseline-r3f")
    w, s, cp = os.path.join(out, "work"), os.path.join(out, "store"), os.path.join(out, "copies")
    os.makedirs(cp, exist_ok=True)
    src = {n: os.path.join(rfs.WORK_F, n) for n in ("guard-names.json", "uniprot-names.json", "lookup-cap.json")}
    before = {n: rs.sha_lf(p) for n, p in src.items()}
    for n, p in src.items():
        shutil.copyfile(p, os.path.join(cp, n))
    inner = rfs.load_context

    def load_context(online):
        ctx = inner(online)
        ctx["nmx"].guard_file = os.path.join(cp, "guard-names.json")
        ctx["nmx"].uniprot_file = os.path.join(cp, "uniprot-names.json")
        return ctx
    rfs.load_context, cap0 = load_context, rfs.CAP_FILE_F
    rfs.CAP_FILE_F = os.path.join(cp, "lookup-cap.json")
    try:
        man, qc = rfs.run(False, w, s)
    except net.CacheMiss as e:
        print("CACHE_MISS", str(e)[:300])
        return 2
    finally:
        rfs.load_context, rfs.CAP_FILE_F = inner, cap0
    print(json.dumps({k: man[k] for k in ("papers_selected", "statements_extracted", "new_admitted", "statements_total",
                                          "quarantined", "carry_over")}, sort_keys=True))
    print("quarantined", json.dumps(qc["quarantined"], sort_keys=True), "total", qc["quarantined_total"])
    bad = []
    for d_new, d_old, names in ((w, rfs.WORK_STORE_F, rfs.WORK_FILES), (s, rfs.STORE_R3F, rfs.STORE_FILES)):
        for n in names:
            a, b = os.path.join(d_new, n), os.path.join(d_old, n)
            same = os.path.exists(b) and rs.sha_lf(a) == rs.sha_lf(b)
            print("compare", os.path.relpath(b, MM).replace(os.sep, "/"), "IDENTICAL" if same else "DIFFERENT")
            if not same:
                bad.append(n)
    after = {n: rs.sha_lf(p) for n, p in src.items()}
    print("work/p5n/r3f files unchanged:", before == after)
    print("net", json.dumps(net.STATS))
    print("rsi1_baseline r3f:", "identical" if not bad and before == after else "DIFFERENT " + ",".join(bad))
    return 0 if not bad and before == after else 1


if __name__ == "__main__":
    sys.exit(main_r3f() if sys.argv[1:] == ["r3f"] else main())
