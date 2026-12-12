"""Network profile P5N (HANDOFF-2026-10-12 §1.2), installed into net.py without changing its bytes. A copy of
tools/panel/net_p5o.py with P5N's cache root, counts file and caps, reading P5O's and P3e's roots too; every earlier
profile module is imported, never changed.

`install()` replaces net.request and net.counts; every module that calls net.get / net.post / net.get_json then runs
under this profile:
- reads work/cache/http-p5n/ first, then the P5O, P5Q, P5R, P5S, P5U, P5V, P5Z, P5Y, P3e, P3d (when present), P3c, P3b,
  P3a, P2d, P2c, P2b and P2 roots (read only; caches first). In an earlier root a `cap_reached` marker, a
  `final_failure` record, or a status other than 200, 400 or 404 is that run's failure, not an answer, so it reads as
  a miss; it writes only to http-p5n/ (same key and record format as net.py);
- LIVE_PREFIXES: as P5O's (empty; nothing here re-checks a live record);
- counts live requests in work/net-counts-p5n.json, with the brief's caps: eutils.ncbi.nlm.nih.gov 200 (T1 texts no
  earlier run cached; T2's two queries, abstracts and statement texts), www.ebi.ac.uk 100 (OLS4, ChEMBL search) and
  rest.uniprot.org 50, at the earlier spacings (2.5 s, 1 s, 1 s). A cap reached caches a `cap_reached` marker, as
  net.py does;
- while installed, every earlier profile module's install() re-installs this profile (P3d's, P3e's and P5O's
  included, so the R3 tools of T2, which install P3e's profile, run under this one).
Live requests only to the three hosts above (openrouter.ai is reached only through swarm/router.mjs). Offline
(net.set_offline / MM_NET_OFFLINE=1): a miss in every root raises net.CacheMiss.

Cache-hit counting (instrumentation, maintainer request 2026-10-12; added in T2 before the r3f store): each process tallies
which root answered each request, cap markers met, offline misses and live requests by host, and at exit adds them to
work/p5n/cache-hits.json (under the counts lock). Counting only: the lookup order, caps and results are unchanged.
"""
import atexit
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

TOOLS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import net  # noqa: E402
import net_p2b  # noqa: E402
import net_p2c  # noqa: E402
import net_p2d  # noqa: E402
import net_p3a  # noqa: E402
import net_p3b  # noqa: E402
import net_p3c  # noqa: E402
import net_p5y  # noqa: E402
import net_p5z  # noqa: E402
import net_p5v  # noqa: E402
import net_p5u  # noqa: E402
import net_p5s  # noqa: E402
import net_p5r  # noqa: E402
import net_p5q  # noqa: E402
import net_p3d  # noqa: E402
import net_p3e  # noqa: E402
import net_p5o  # noqa: E402

CACHE_P5N = os.path.join(net.WORK, "cache", "http-p5n")
COUNTS_P5N = os.path.join(net.WORK, "net-counts-p5n.json")
LOCK_P5N = COUNTS_P5N + ".lock"
# §1.2: host -> (spacing seconds, per-run cap)
HOSTS = {
    "eutils.ncbi.nlm.nih.gov": (2.5, 200),
    "www.ebi.ac.uk": (1.0, 100),
    "rest.uniprot.org": (1.0, 50),
}
LIVE_PREFIXES = []  # module docstring
CACHE_P3D = os.path.join(net.WORK, "cache", "http-p3d")  # P3d's root, read only
ROOTS_READ = (CACHE_P5N, net_p5o.CACHE_P5O, net_p5q.CACHE_P5Q, net_p5r.CACHE_P5R, net_p5s.CACHE_P5S, net_p5u.CACHE_P5U, net_p5v.CACHE_P5V,
              net_p5z.CACHE_P5Z, net_p5y.CACHE_P5Y, net_p3e.CACHE_P3E, CACHE_P3D,
              net_p3c.CACHE_P3C, net_p3b.CACHE_P3B, net_p3a.CACHE_P3A, net_p2d.CACHE_P2D, net_p2c.CACHE_P2C,
              net_p2b.CACHE_P2B, net.CACHE)
ANSWER_STATUSES = (200, 400, 404)
_ORIG = {}
HITS_P5N = os.path.join(net.WORK, "p5n", "cache-hits.json")
_TALLY = {"hits": {}, "cap_markers": {}, "offline_misses": 0, "live_by_host": {}}
_TALLY_LOCK = threading.Lock()


def utc_day():
    return time.strftime("%Y-%m-%d", time.gmtime())


def _root_path(root, method, url, body=""):
    k = net.cache_key(method, url, body)
    return os.path.join(root, k[:2], k + ".json")


def cache_path(method, url, body=""):
    """Where this profile writes a request's record."""
    return _root_path(CACHE_P5N, method, url, body)


def earlier_answer(rec):
    """True when an earlier root's record is an answer this profile reuses (module docstring)."""
    return not rec.get("cap_reached") and not rec.get("final_failure") and rec.get("status") in ANSWER_STATUSES


def cached_root(method, url, body=""):
    """(root, record path) this profile reads for a request, or (None, None)."""
    p = _root_path(ROOTS_READ[0], method, url, body)
    if os.path.exists(p):
        return ROOTS_READ[0], p
    if any(url.startswith(x) for x in LIVE_PREFIXES):
        return None, None
    for root in ROOTS_READ[1:]:
        p = _root_path(root, method, url, body)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                if earlier_answer(json.load(f)):
                    return root, p
    return None, None


def cached_path(method, url, body=""):
    """The record this profile reads for a request, or None."""
    return cached_root(method, url, body)[1]


def _tally(kind, key=None):
    with _TALLY_LOCK:
        if key is None:
            _TALLY[kind] += 1
        else:
            _TALLY[kind][key] = _TALLY[kind].get(key, 0) + 1


def _flush_tally():
    """Add this process's tally to work/p5n/cache-hits.json (module docstring); nothing when it counted nothing."""
    with _TALLY_LOCK:
        t = json.loads(json.dumps(_TALLY))
    if not (t["hits"] or t["cap_markers"] or t["offline_misses"] or t["live_by_host"]):
        return
    cache_dir = os.path.join(net.WORK, "cache")
    names = [os.path.basename(r) for r in ROOTS_READ]
    _lock()
    try:
        doc = {}
        if os.path.exists(HITS_P5N):
            with open(HITS_P5N, encoding="utf-8") as f:
                doc = json.load(f)
        doc["schema"] = "mechmap/p5n/cache-hits/v1"
        doc["read_order"] = names
        doc["not_in_read_path"] = sorted(d for d in os.listdir(cache_dir)
                                         if os.path.isdir(os.path.join(cache_dir, d)) and d not in names)
        hits = doc.get("hits_by_root") or {}
        doc["hits_by_root"] = {n: hits.get(n, 0) + t["hits"].get(n, 0) for n in names}
        caps = doc.get("cap_markers_by_root") or {}
        doc["cap_markers_by_root"] = {n: caps.get(n, 0) + t["cap_markers"].get(n, 0) for n in names}
        doc["offline_misses"] = doc.get("offline_misses", 0) + t["offline_misses"]
        live = dict(doc.get("live_by_host") or {})
        for h, n in t["live_by_host"].items():
            live[h] = live.get(h, 0) + n
        doc["live_by_host"] = dict(sorted(live.items()))
        doc.setdefault("processes", []).append({
            "tool": " ".join([os.path.basename(sys.argv[0])] + [a for a in sys.argv[1:] if "/" not in a and "\\" not in a]),
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "hits_by_root": {n: t["hits"][n] for n in names if t["hits"].get(n)},
            "cap_markers_by_root": {n: t["cap_markers"][n] for n in names if t["cap_markers"].get(n)},
            "offline_misses": t["offline_misses"], "live_by_host": dict(sorted(t["live_by_host"].items()))})
        os.makedirs(os.path.dirname(HITS_P5N), exist_ok=True)
        tmp = HITS_P5N + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, indent=1)
        os.replace(tmp, HITS_P5N)
    finally:
        _unlock()


atexit.register(_flush_tally)


def _lock():
    t0 = time.time()
    while True:
        try:
            fd = os.open(LOCK_P5N, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            return
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(LOCK_P5N) > 60:
                    os.remove(LOCK_P5N)
                    continue
            except OSError:
                pass
            if time.time() - t0 > 120:
                raise net.ToolFailure("net-counts-p5n lock held for 120 s")
            time.sleep(0.05)


def _unlock():
    try:
        os.remove(LOCK_P5N)
    except OSError:
        pass


def read_counts():
    if not os.path.exists(COUNTS_P5N):
        return {"requests": {}, "last": {}}
    with open(COUNTS_P5N, encoding="utf-8") as f:
        return json.load(f)


def _write_counts(c):
    tmp = COUNTS_P5N + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, indent=1, sort_keys=True)
    os.replace(tmp, COUNTS_P5N)


def _take_slot(host):
    """Wait for the host's spacing, then count one live request; CapReached at the per-run cap."""
    gap, cap = HOSTS[host]
    while True:
        os.makedirs(net.WORK, exist_ok=True)
        _lock()
        try:
            c = read_counts()
            n = c["requests"].get(host, 0)
            if n >= cap:
                raise net.CapReached(f"{host}: cap {cap} reached")
            wait = c["last"].get(host, 0) + gap - time.time()
            if wait <= 0:
                c["requests"][host] = n + 1
                day = utc_day()
                c.setdefault("by_day", {}).setdefault(host, {})[day] = c.get("by_day", {}).get(host, {}).get(day, 0) + 1
                c["last"][host] = time.time()
                _write_counts(c)
                net.STATS["live"] += 1
                return
        finally:
            _unlock()
        time.sleep(wait)


def request(method, url, body=None, timeout=120, tries=4, backoff=None, headers=None, retry_failed=False, cside=False):
    """net.request under profile P5N (module docstring). `cside` is accepted for signature compatibility and refused."""
    if cside:
        raise ValueError("P5N makes no C-side request (HANDOFF-2026-10-12 §1.2)")
    method = method.upper()
    host = urllib.parse.urlparse(url).hostname
    if host not in net.HOSTS or not url.startswith("https://"):
        raise ValueError("host not known to net.py: " + url[:60])
    body = body or ""
    rroot, rpath = cached_root(method, url, body)
    if rpath:
        with open(rpath, encoding="utf-8") as f:
            rec = json.load(f)
        if rec.get("cap_reached"):
            _tally("cap_markers", os.path.basename(rroot))
            raise net.CapReached(f"{host}: cap reached when this request was first due (cached marker)")
        if not (rec.get("final_failure") and retry_failed and not net.OFFLINE):
            net.STATS["cached"] += 1
            _tally("hits", os.path.basename(rroot))
            return rec
    if net.OFFLINE:
        _tally("offline_misses")
        raise net.CacheMiss(f"{method} {url[:160]}")
    if host not in HOSTS:
        raise ValueError("host not in HANDOFF-2026-10-12 §1.2: " + url[:60])
    net.firewall_check(url, body)
    path = cache_path(method, url, body)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    hdr = {"User-Agent": net.UA, "Accept": "*/*"}
    if headers:
        hdr.update(headers)
    data = body.encode("utf-8") if method == "POST" else None
    if data is not None and "Content-Type" not in hdr:
        hdr["Content-Type"] = "application/x-www-form-urlencoded"
    rec = None
    for i in range(tries):
        try:
            _take_slot(host)
        except net.CapReached:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                json.dump({"method": method, "url": url, "request_body": body, "status": 0, "body": "",
                           "cap_reached": True, "final_failure": True}, f)
            raise
        _tally("live_by_host", host)
        try:
            req = urllib.request.Request(url, data=data, headers=hdr, method=method)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw, status = r.read(), r.status
        except urllib.error.HTTPError as e:
            raw, status = e.read(), e.code
        except Exception as e:  # network or timeout
            raw, status = str(e).encode("utf-8"), 0
        try:
            text, charset = raw.decode("utf-8"), "utf-8"
        except UnicodeDecodeError:
            text, charset = raw.decode("latin-1"), "latin-1"
        rec = {"method": method, "url": url, "request_body": body, "status": status, "body": text, "charset": charset,
               "fetched": utc_day()}
        if status and status < 500 and status != 429:
            break
        if i + 1 < tries:
            time.sleep(backoff if backoff is not None else min(16, 1.5 * 2 ** i))
    else:
        rec["final_failure"] = True
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f)
    return rec


def counts():
    """host -> live P5N requests so far (all processes)."""
    return dict(read_counts()["requests"])


_HOOKED = (net_p2b, net_p2c, net_p2d, net_p3a, net_p3b, net_p3c, net_p3d, net_p3e, net_p5y, net_p5z, net_p5v, net_p5u,
           net_p5s, net_p5r, net_p5q, net_p5o)
_COUNTED = (net_p3a, net_p3b, net_p3c, net_p3d, net_p3e, net_p5y, net_p5z, net_p5v, net_p5u, net_p5s, net_p5r, net_p5q, net_p5o)


def install():
    """Route net.get/post/get_json and net.counts through this profile (idempotent); while installed, every earlier
    profile's install() re-installs this profile."""
    if not _ORIG:
        _ORIG.update(request=net.request, counts=net.counts)
        for mod in _HOOKED:
            _ORIG[mod.__name__] = (mod.install, getattr(mod, "counts", None))
    net.request, net.counts = request, counts
    for mod in _HOOKED:
        mod.install = install
    for mod in _COUNTED:
        mod.counts = counts


def uninstall():
    if _ORIG:
        net.request, net.counts = _ORIG["request"], _ORIG["counts"]
        for mod in _HOOKED:
            inst, cnt = _ORIG[mod.__name__]
            mod.install = inst
            if mod in _COUNTED:
                mod.counts = cnt
