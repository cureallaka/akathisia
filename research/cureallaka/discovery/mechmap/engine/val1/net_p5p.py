"""Network profile P5P (HANDOFF-2026-10-11 §1.3). A standalone requester over tools/net.py's cache key, record format,
user agent and firewall (net.py is imported, never changed, and never re-routed: no earlier module's request goes
through this profile).

- Reads work/cache/http-p5p/ first (any record), then every earlier root, read only: ols-p5r, http-p5r, http-p5s,
  http-p5u, http-p5v, http-p5z, http-p5y, http-p5q, http-p3e, http-p3d, http-p3c, http-p3b, http-p3a, http-p2d,
  http-p2c, http-p2b, http. In an earlier root a `cap_reached` marker, a `final_failure` record, or a status other than
  200, 400 or 404 is that run's failure, not an answer, so it reads as a miss.
- Writes only work/cache/http-p5p/ (net.py's key and record format), so an offline rerun reads the same answers.
- Live requests only to the brief's endpoints, each with its per-run cap, counted in work/net-counts-p5p.json:
    OLS4   https://www.ebi.ac.uk/ols4/...                              200, >= 1 s apart
    CHEMBL https://www.ebi.ac.uk/chembl/api/data/molecule/search.json   100, >= 1 s apart (one ebi.ac.uk clock)
    EUTILS https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi  3000, >= 0.4 s apart (no API key; the brief's
           floor is 0.34 s)
  A cap reached caches a `cap_reached` marker (net.py's rule) and raises net.CapReached.
- Offline (set_offline() or MM_NET_OFFLINE=1): a miss in every root raises net.CacheMiss.
- E-utilities calls carry tool=akathisia-research-program and no email address or key (COMMON RULES rule 4).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import val1path  # noqa: F401  (first: the import path)

TOOLS = os.path.join(val1path.MM, "tools")
if TOOLS not in sys.path:
    sys.path.append(TOOLS)
import net  # noqa: E402

CACHE = os.path.join(net.WORK, "cache", "http-p5p")
COUNTS = os.path.join(net.WORK, "net-counts-p5p.json")
LOCK = COUNTS + ".lock"
EARLIER = ("ols-p5r", "http-p5r", "http-p5s", "http-p5u", "http-p5v", "http-p5z", "http-p5y", "http-p5q", "http-p3e",
           "http-p3d", "http-p3c", "http-p3b", "http-p3a", "http-p2d", "http-p2c", "http-p2b", "http")
ROOTS = tuple(os.path.join(net.WORK, "cache", r) for r in EARLIER)
ANSWER_STATUSES = (200, 400, 404)
OLS_PREFIX = "https://www.ebi.ac.uk/ols4/"
CHEMBL_SEARCH = "https://www.ebi.ac.uk/chembl/api/data/molecule/search.json"
ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ENDPOINTS = {"OLS4": (OLS_PREFIX, "www.ebi.ac.uk", 1.0, 200), "CHEMBL": (CHEMBL_SEARCH, "www.ebi.ac.uk", 1.0, 100),
             "EUTILS": (ESEARCH, "eutils.ncbi.nlm.nih.gov", 0.4, 3000)}
OFFLINE = os.environ.get("MM_NET_OFFLINE") == "1"
STATS = {"live": 0, "cached": 0}


def set_offline(flag=True):
    global OFFLINE
    OFFLINE = bool(flag)


def endpoint(url):
    for name, (prefix, _h, _g, _c) in ENDPOINTS.items():
        if url.startswith(prefix):
            return name
    return None


def _path(root, url):
    k = net.cache_key("GET", url, "")
    return os.path.join(root, k[:2], k + ".json")


def _read(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def cached(url):
    """The record this profile reads for a GET, or None (module docstring)."""
    p = _path(CACHE, url)
    if os.path.exists(p):
        return _read(p)
    for root in ROOTS:
        p = _path(root, url)
        if os.path.exists(p):
            rec = _read(p)
            if not rec.get("cap_reached") and not rec.get("final_failure") and rec.get("status") in ANSWER_STATUSES:
                return rec
    return None


def _lock():
    t0 = time.time()
    while True:
        try:
            os.close(os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            return
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(LOCK) > 60:
                    os.remove(LOCK)
                    continue
            except OSError:
                pass
            if time.time() - t0 > 120:
                raise net.ToolFailure("net-counts-p5p lock held for 120 s")
            time.sleep(0.05)


def read_counts():
    if not os.path.exists(COUNTS):
        return {"requests": {}, "last": {}}
    return _read(COUNTS)


def _take_slot(name):
    _prefix, host, gap, cap = ENDPOINTS[name]
    while True:
        os.makedirs(net.WORK, exist_ok=True)
        _lock()
        try:
            c = read_counts()
            n = c["requests"].get(name, 0)
            if n >= cap:
                raise net.CapReached(f"{name}: cap {cap} reached")
            wait = c["last"].get(host, 0) + gap - time.time()
            if wait <= 0:
                c["requests"][name] = n + 1
                c["last"][host] = time.time()
                tmp = COUNTS + ".tmp"
                with open(tmp, "w", encoding="utf-8", newline="\n") as f:
                    json.dump(c, f, indent=1, sort_keys=True)
                os.replace(tmp, COUNTS)
                STATS["live"] += 1
                return
        finally:
            try:
                os.remove(LOCK)
            except OSError:
                pass
        time.sleep(wait)


def get(url, timeout=120, tries=4):
    """{method, url, status, body, charset[, final_failure]} for a GET (module docstring)."""
    rec = cached(url)
    if rec is not None:
        if rec.get("cap_reached"):
            raise net.CapReached("cap reached when this request was first due (cached marker)")
        STATS["cached"] += 1
        return rec
    if OFFLINE:
        raise net.CacheMiss("GET " + url[:160])
    name = endpoint(url)
    if name is None:
        raise ValueError("endpoint not in HANDOFF-2026-10-11 §1.3: " + url[:80])
    net.firewall_check(url, "")
    path = _path(CACHE, url)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    hdr = {"User-Agent": net.UA, "Accept": "application/json"}
    for i in range(tries):
        try:
            _take_slot(name)
        except net.CapReached:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                json.dump({"method": "GET", "url": url, "request_body": "", "status": 0, "body": "",
                           "cap_reached": True, "final_failure": True}, f)
            raise
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=timeout) as r:
                raw, status = r.read(), r.status
        except urllib.error.HTTPError as e:
            raw, status = e.read(), e.code
        except Exception as e:  # network or timeout
            raw, status = str(e).encode("utf-8"), 0
        try:
            text, charset = raw.decode("utf-8"), "utf-8"
        except UnicodeDecodeError:
            text, charset = raw.decode("latin-1"), "latin-1"
        rec = {"method": "GET", "url": url, "request_body": "", "status": status, "body": text, "charset": charset,
               "fetched": time.strftime("%Y-%m-%d", time.gmtime())}
        if status and status < 500 and status != 429:
            break
        if i + 1 < tries:
            time.sleep(min(16, 1.5 * 2 ** i))
    else:
        rec["final_failure"] = True
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f)
    return rec


def get_json(url):
    """The parsed body of a 200 answer; None for 400 or 404; net.ToolFailure otherwise."""
    rec = get(url)
    if rec.get("status") in (400, 404):
        return None
    if rec.get("status") != 200:
        raise net.ToolFailure(f"HTTP {rec.get('status')}: {url[:120]}")
    return json.loads(rec["body"])


def esearch_url(term):
    """tools/derive_c.py's esearch form: a count only (retmax 0), the program's tool id, no email or key."""
    return ESEARCH + "?" + urllib.parse.urlencode({"db": "pubmed", "retmode": "json", "retmax": "0", "tool": net.PROGRAM_ID,
                                                   "term": term})


def counts():
    return dict(read_counts()["requests"])
