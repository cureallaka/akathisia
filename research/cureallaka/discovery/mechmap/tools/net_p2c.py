"""Network profile P2C (HANDOFF-2026-10-05c §1.3), installed into net.py without changing its bytes.

net.py and net_p2b.py are hashed by the P2 and P2b store manifests (P2b Brief correction C2), so both keep their
bytes. `install()` replaces net.request and net.counts; every module that calls net.get / net.post / net.get_json
then runs under this profile:
- reads work/cache/http-p2c/ first, then the P2b root http-p2b/, then the P2 root http/ (both read only; a
  `cap_reached` marker in an earlier root is that run's outcome, not a P2c one, so it reads as a miss);
- writes only to http-p2c/ (same key and record format as net.py), so the P2 and P2b stores rebuild identically;
- counts live requests in work/net-counts-p2c.json: per-run caps (rest.uniprot.org 800, eutils 400, signor 3)
  and a per-UTC-day cap (www.ebi.ac.uk 1,000). A per-run cap reached caches a `cap_reached` marker in
  http-p2c/, as net.py does; a day cap raises DayStop and caches nothing, so the next UTC day resumes there.
- while installed, net_p2b.install() re-installs this profile, so a P2b module that installs its own profile
  cannot route a P2c request into the P2b root;
- `cside=True` (net.get(url, cside=True)): a C-side E-utilities request (derive_c's rules for R4(c), which name
  akathisia by design) skips the B-side firewall check, as P0's C-side fetcher (panel/pubmed.py) did; every other
  rule (host, spacing, counts, cache root) applies. Only tools/derive_r4c.py passes it.
Live requests only to the hosts below; cached reads for any host net.py knows. No INDRA host (§1.3).
Offline (net.set_offline / MM_NET_OFFLINE=1): a miss in all three roots raises net.CacheMiss.
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

import net
import net_p2b

CACHE_P2C = os.path.join(net.WORK, "cache", "http-p2c")
COUNTS_P2C = os.path.join(net.WORK, "net-counts-p2c.json")
LOCK_P2C = COUNTS_P2C + ".lock"
# §1.3: host -> (spacing seconds, per-run cap or None)
HOSTS = {
    "rest.uniprot.org": (1.0, 800),
    "eutils.ncbi.nlm.nih.gov": (2.5, 400),
    "www.ebi.ac.uk": (1.0, None),
    "signor.uniroma2.it": (2.0, 3),
}
DAY_CAPS = {"www.ebi.ac.uk": 1000}
ROOTS_READ = (CACHE_P2C, net_p2b.CACHE_P2B, net.CACHE)
_ORIG = {}


class DayStop(net.CapReached):
    """A per-UTC-day cap reached. Never cached."""
    pass


def utc_day():
    return time.strftime("%Y-%m-%d", time.gmtime())


def _root_path(root, method, url, body=""):
    k = net.cache_key(method, url, body)
    return os.path.join(root, k[:2], k + ".json")


def cache_path(method, url, body=""):
    """Where this profile writes a request's record."""
    return _root_path(CACHE_P2C, method, url, body)


def cached_path(method, url, body=""):
    """The record this profile reads for a request, or None."""
    p = _root_path(CACHE_P2C, method, url, body)
    if os.path.exists(p):
        return p
    for root in ROOTS_READ[1:]:
        p = _root_path(root, method, url, body)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                if not json.load(f).get("cap_reached"):
                    return p
    return None


def _lock():
    t0 = time.time()
    while True:
        try:
            fd = os.open(LOCK_P2C, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            return
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(LOCK_P2C) > 60:
                    os.remove(LOCK_P2C)
                    continue
            except OSError:
                pass
            if time.time() - t0 > 120:
                raise net.ToolFailure("net-counts-p2c lock held for 120 s")
            time.sleep(0.05)


def _unlock():
    try:
        os.remove(LOCK_P2C)
    except OSError:
        pass


def read_counts():
    if not os.path.exists(COUNTS_P2C):
        return {"requests": {}, "last": {}}
    with open(COUNTS_P2C, encoding="utf-8") as f:
        return json.load(f)


def _write_counts(c):
    tmp = COUNTS_P2C + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, indent=1, sort_keys=True)
    os.replace(tmp, COUNTS_P2C)


def _take_slot(host):
    """Wait for the host's spacing, then count one live request; CapReached at a per-run cap, DayStop at a day cap."""
    gap, cap = HOSTS[host]
    day_cap = DAY_CAPS.get(host)
    while True:
        os.makedirs(net.WORK, exist_ok=True)
        _lock()
        try:
            c = read_counts()
            n = c["requests"].get(host, 0)
            if cap is not None and n >= cap:
                raise net.CapReached(f"{host}: cap {cap} reached")
            day = utc_day()
            nd = c.get("by_day", {}).get(host, {}).get(day, 0)
            if day_cap is not None and nd >= day_cap:
                raise DayStop(f"{host}: day cap {day_cap} reached for UTC day {day}")
            wait = c["last"].get(host, 0) + gap - time.time()
            if wait <= 0:
                c["requests"][host] = n + 1
                c.setdefault("by_day", {}).setdefault(host, {})[day] = nd + 1
                c["last"][host] = time.time()
                _write_counts(c)
                net.STATS["live"] += 1
                return
        finally:
            _unlock()
        time.sleep(wait)


def request(method, url, body=None, timeout=120, tries=4, backoff=None, headers=None, retry_failed=False, cside=False):
    """net.request under profile P2C (see the module docstring)."""
    method = method.upper()
    host = urllib.parse.urlparse(url).hostname
    if host not in net.HOSTS or not url.startswith("https://"):
        raise ValueError("host not in HANDOFF-2026-10-05 §1.3: " + url[:60])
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
        raise ValueError("host not in HANDOFF-2026-10-05c §1.3: " + url[:60])
    if cside:
        if host != "eutils.ncbi.nlm.nih.gov":
            raise ValueError("a C-side request is an E-utilities request: " + url[:60])
    else:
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
        except DayStop:
            raise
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
    """host -> live P2c requests so far (all processes)."""
    return dict(read_counts()["requests"])


def day_counts(day=None):
    """host -> live P2c requests on a UTC day (default today)."""
    day = day or utc_day()
    return {h: v.get(day, 0) for h, v in read_counts().get("by_day", {}).items()}


def install():
    """Route net.get/post/get_json and net.counts through this profile (idempotent); while installed,
    net_p2b.install() re-installs this profile."""
    if not _ORIG:
        _ORIG.update(request=net.request, counts=net.counts, p2b_install=net_p2b.install)
    net.request, net.counts = request, counts
    net_p2b.install = install


def uninstall():
    if _ORIG:
        net.request, net.counts = _ORIG["request"], _ORIG["counts"]
        net_p2b.install = _ORIG["p2b_install"]
