"""Network profile P5O (HANDOFF-2026-10-11b §1.3), installed into net.py without changing its bytes. A copy of
tools/panel/net_p5q.py with P5O's cache root, counts file and caps, reading P5Q's root too; every earlier profile
module is imported, never changed.

`install()` replaces net.request and net.counts; every module that calls net.get / net.post / net.get_json then runs
under this profile:
- reads work/cache/http-p5o/ first, then the P5Q, P5R, P5S, P5U, P5V, P5Z, P5Y, P3d (when present), P3c, P3b, P3a,
  P2d, P2c, P2b and P2 roots (read only; caches first). In an earlier root a `cap_reached` marker, a `final_failure`
  record, or a status other than 200, 400 or 404 is that run's failure, not an answer, so it reads as a miss; it
  writes only to http-p5o/ (same key and record format as net.py);
- LIVE: a request whose URL starts with a prefix in LIVE_PREFIXES (the database re-check's records, P3: "against its
  live record") never reads an earlier root, only http-p5o/, so its first answer is fetched live and a rerun reads
  that answer back;
- counts live requests in work/net-counts-p5o.json, with the brief's caps: eutils.ncbi.nlm.nih.gov 200 (texts of V-A
  sample statements no earlier run cached), www.ebi.ac.uk 100 (ChEMBL records for the database re-check) and
  rest.uniprot.org 10 (the UniProt-CA re-check), at the earlier spacings (2.5 s, 1 s, 1 s). A cap reached caches a
  `cap_reached` marker, as net.py does;
- while installed, every earlier profile module's install() re-installs this profile.
Live requests only to the three hosts above (openrouter.ai is reached only through swarm/router.mjs). Offline
(net.set_offline / MM_NET_OFFLINE=1): a miss in every root raises net.CacheMiss.
"""
import json
import os
import sys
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

CACHE_P5O = os.path.join(net.WORK, "cache", "http-p5o")
COUNTS_P5O = os.path.join(net.WORK, "net-counts-p5o.json")
LOCK_P5O = COUNTS_P5O + ".lock"
# §1.3: host -> (spacing seconds, per-run cap)
HOSTS = {
    "eutils.ncbi.nlm.nih.gov": (2.5, 200),
    "www.ebi.ac.uk": (1.0, 100),
    "rest.uniprot.org": (1.0, 10),
}
LIVE_PREFIXES = []  # set by the database re-check (module docstring)
CACHE_P3D = os.path.join(net.WORK, "cache", "http-p3d")  # P3d's root, read only (its module is not imported)
ROOTS_READ = (CACHE_P5O, net_p5q.CACHE_P5Q, net_p5r.CACHE_P5R, net_p5s.CACHE_P5S, net_p5u.CACHE_P5U, net_p5v.CACHE_P5V, net_p5z.CACHE_P5Z, net_p5y.CACHE_P5Y, CACHE_P3D,
              net_p3c.CACHE_P3C, net_p3b.CACHE_P3B, net_p3a.CACHE_P3A, net_p2d.CACHE_P2D, net_p2c.CACHE_P2C,
              net_p2b.CACHE_P2B, net.CACHE)
ANSWER_STATUSES = (200, 400, 404)
_ORIG = {}


def utc_day():
    return time.strftime("%Y-%m-%d", time.gmtime())


def _root_path(root, method, url, body=""):
    k = net.cache_key(method, url, body)
    return os.path.join(root, k[:2], k + ".json")


def cache_path(method, url, body=""):
    """Where this profile writes a request's record."""
    return _root_path(CACHE_P5O, method, url, body)


def earlier_answer(rec):
    """True when an earlier root's record is an answer this profile reuses (module docstring)."""
    return not rec.get("cap_reached") and not rec.get("final_failure") and rec.get("status") in ANSWER_STATUSES


def cached_path(method, url, body=""):
    """The record this profile reads for a request, or None."""
    p = _root_path(ROOTS_READ[0], method, url, body)
    if os.path.exists(p):
        return p
    if any(url.startswith(x) for x in LIVE_PREFIXES):
        return None
    for root in ROOTS_READ[1:]:
        p = _root_path(root, method, url, body)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                if earlier_answer(json.load(f)):
                    return p
    return None


def _lock():
    t0 = time.time()
    while True:
        try:
            fd = os.open(LOCK_P5O, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            return
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(LOCK_P5O) > 60:
                    os.remove(LOCK_P5O)
                    continue
            except OSError:
                pass
            if time.time() - t0 > 120:
                raise net.ToolFailure("net-counts-p5o lock held for 120 s")
            time.sleep(0.05)


def _unlock():
    try:
        os.remove(LOCK_P5O)
    except OSError:
        pass


def read_counts():
    if not os.path.exists(COUNTS_P5O):
        return {"requests": {}, "last": {}}
    with open(COUNTS_P5O, encoding="utf-8") as f:
        return json.load(f)


def _write_counts(c):
    tmp = COUNTS_P5O + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, indent=1, sort_keys=True)
    os.replace(tmp, COUNTS_P5O)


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
    """net.request under profile P5O (module docstring). `cside` is accepted for signature compatibility and refused."""
    if cside:
        raise ValueError("P5O makes no C-side request (HANDOFF-2026-10-11b §1.3)")
    method = method.upper()
    host = urllib.parse.urlparse(url).hostname
    if host not in net.HOSTS or not url.startswith("https://"):
        raise ValueError("host not known to net.py: " + url[:60])
    body = body or ""
    rpath = cached_path(method, url, body)
    if rpath:
        with open(rpath, encoding="utf-8") as f:
            rec = json.load(f)
        if rec.get("cap_reached"):
            raise net.CapReached(f"{host}: cap reached when this request was first due (cached marker)")
        if not (rec.get("final_failure") and retry_failed and not net.OFFLINE):
            net.STATS["cached"] += 1
            return rec
    if net.OFFLINE:
        raise net.CacheMiss(f"{method} {url[:160]}")
    if host not in HOSTS:
        raise ValueError("host not in HANDOFF-2026-10-11b §1.3: " + url[:60])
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
    """host -> live P5O requests so far (all processes)."""
    return dict(read_counts()["requests"])


def install():
    """Route net.get/post/get_json and net.counts through this profile (idempotent); while installed, every earlier
    profile's install() re-installs this profile."""
    if not _ORIG:
        _ORIG.update(request=net.request, counts=net.counts, p2b_install=net_p2b.install, p2c_install=net_p2c.install,
                     p2d_install=net_p2d.install, p3a_install=net_p3a.install, p3a_counts=net_p3a.counts,
                     p3b_install=net_p3b.install, p3b_counts=net_p3b.counts, p3c_install=net_p3c.install,
                     p3c_counts=net_p3c.counts, p5y_install=net_p5y.install, p5y_counts=net_p5y.counts,
                     p5z_install=net_p5z.install, p5z_counts=net_p5z.counts, p5v_install=net_p5v.install,
                     p5v_counts=net_p5v.counts, p5u_install=net_p5u.install, p5u_counts=net_p5u.counts,
                     p5s_install=net_p5s.install, p5s_counts=net_p5s.counts,
                     p5r_install=net_p5r.install, p5r_counts=net_p5r.counts,
                     p5q_install=net_p5q.install, p5q_counts=net_p5q.counts)
    net.request, net.counts = request, counts
    for mod in (net_p2b, net_p2c, net_p2d, net_p3a, net_p3b, net_p3c, net_p5y, net_p5z, net_p5v, net_p5u, net_p5s, net_p5r,
                net_p5q):
        mod.install = install
    for mod in (net_p3a, net_p3b, net_p3c, net_p5y, net_p5z, net_p5v, net_p5u, net_p5s, net_p5r, net_p5q):
        mod.counts = counts


def uninstall():
    if _ORIG:
        net.request, net.counts = _ORIG["request"], _ORIG["counts"]
        net_p2b.install, net_p2c.install, net_p2d.install = _ORIG["p2b_install"], _ORIG["p2c_install"], _ORIG["p2d_install"]
        net_p3a.install, net_p3a.counts = _ORIG["p3a_install"], _ORIG["p3a_counts"]
        net_p3b.install, net_p3b.counts = _ORIG["p3b_install"], _ORIG["p3b_counts"]
        net_p3c.install, net_p3c.counts = _ORIG["p3c_install"], _ORIG["p3c_counts"]
        net_p5y.install, net_p5y.counts = _ORIG["p5y_install"], _ORIG["p5y_counts"]
        net_p5z.install, net_p5z.counts = _ORIG["p5z_install"], _ORIG["p5z_counts"]
        net_p5v.install, net_p5v.counts = _ORIG["p5v_install"], _ORIG["p5v_counts"]
        net_p5u.install, net_p5u.counts = _ORIG["p5u_install"], _ORIG["p5u_counts"]
        net_p5s.install, net_p5s.counts = _ORIG["p5s_install"], _ORIG["p5s_counts"]
        net_p5r.install, net_p5r.counts = _ORIG["p5r_install"], _ORIG["p5r_counts"]
        net_p5q.install, net_p5q.counts = _ORIG["p5q_install"], _ORIG["p5q_counts"]
