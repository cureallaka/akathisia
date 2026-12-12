"""One cached HTTP layer for every host in HANDOFF-2026-10-05 §1.3 (T1 s1).

Every response is cached under discovery/mechmap/work/cache/http/ keyed by
sha256(method + " " + URL + "\\n" + body), so a rebuild makes zero requests. Per-host spacing and
request caps (§1.3) hold across processes: the last-request time and the live-request count of each
host live in work/net-counts.json, updated under a lock file. Every live attempt counts as a request.
429/5xx/network errors: exponential back-off, at most `tries` attempts (COMMON RULES rule 4), then
the final failure is cached (so an offline rebuild sees the same failure) and returned with
`final_failure: true`; `retry_failed=True` re-fetches it. A cap reached raises CapReached.
Offline (`set_offline(True)`, env MM_NET_OFFLINE=1, or a tool's --offline): a cache miss raises
CacheMiss. Bodies are stored as text: UTF-8 when the bytes decode strictly, else latin-1 (lossless)
with `charset` recording which. Nothing here prints a body.
A request first due when its host's cap is already reached leaves a `cap_reached` marker in the cache
and raises CapReached; reading that marker raises CapReached again (online or offline), so a rebuild
replays the same outcome.
Firewall F2 (SPEC §5.2; brief P4): before every live request the decoded URL and body are matched
against the term list (mmlib.Firewall, the matcher firewall.py check uses); a match raises
FirewallMatch and nothing is sent. Each new cache record carries its UTC fetch date.
"""
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK = os.path.join(MM, "work")
CACHE = os.path.join(WORK, "cache", "http")
COUNTS = os.path.join(WORK, "net-counts.json")
LOCK = COUNTS + ".lock"
UA = "akathisia-research-program/0.1"
PROGRAM_ID = "akathisia-research-program"

# §1.3: host -> (spacing seconds, cap on live requests)
HOSTS = {
    "eutils.ncbi.nlm.nih.gov": (2.5, 400),
    "www.ebi.ac.uk": (1.0, 4000),
    "rest.uniprot.org": (1.0, 400),
    "signor.uniroma2.it": (2.0, 300),
    "db.indra.bio": (2.0, 800),
    "raw.githubusercontent.com": (1.0, 3),
}
OFFLINE = os.environ.get("MM_NET_OFFLINE") == "1"
STATS = {"live": 0, "cached": 0}


class CacheMiss(Exception):
    pass


class CapReached(Exception):
    pass


class ToolFailure(Exception):
    pass


class FirewallMatch(Exception):
    pass


_FW = None


def firewall_check(url, body=""):
    """F2: raise FirewallMatch when the decoded URL or body matches the term list."""
    global _FW
    if _FW is None:
        import sys
        sys.path.insert(0, HERE)
        from mmlib import Firewall
        _FW = Firewall()
    text = urllib.parse.unquote_plus(url) + " " + urllib.parse.unquote_plus(body or "")
    # The program's own E-utilities identifier (tool=akathisia-research-program, COMMON RULES rule 4) is
    # not query content; it is removed before matching, and nothing else is.
    text = text.replace(PROGRAM_ID, " ")
    hits = _FW.hits(text)
    if hits:
        raise FirewallMatch(",".join(hits))


def set_offline(flag=True):
    global OFFLINE
    OFFLINE = bool(flag)


def cache_key(method, url, body=""):
    return hashlib.sha256(f"{method.upper()} {url}\n{body or ''}".encode("utf-8")).hexdigest()


def cache_path(method, url, body=""):
    k = cache_key(method, url, body)
    return os.path.join(CACHE, k[:2], k + ".json")


def _lock():
    t0 = time.time()
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            return
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(LOCK) > 60:
                    os.remove(LOCK)
                    continue
            except OSError:
                pass
            if time.time() - t0 > 120:
                raise ToolFailure("net-counts lock held for 120 s")
            time.sleep(0.05)


def _unlock():
    try:
        os.remove(LOCK)
    except OSError:
        pass


def read_counts():
    if not os.path.exists(COUNTS):
        return {"requests": {}, "last": {}}
    with open(COUNTS, encoding="utf-8") as f:
        return json.load(f)


def _write_counts(c):
    tmp = COUNTS + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, indent=1, sort_keys=True)
    os.replace(tmp, COUNTS)


def _take_slot(host):
    """Wait for the host's spacing, then count one live request (raises CapReached at the cap)."""
    gap, cap = HOSTS[host]
    while True:
        os.makedirs(WORK, exist_ok=True)
        _lock()
        try:
            c = read_counts()
            n = c["requests"].get(host, 0)
            if n >= cap:
                raise CapReached(f"{host}: cap {cap} reached")
            wait = c["last"].get(host, 0) + gap - time.time()
            if wait <= 0:
                c["requests"][host] = n + 1
                c["last"][host] = time.time()
                _write_counts(c)
                STATS["live"] += 1
                return
        finally:
            _unlock()
        time.sleep(wait)


def request(method, url, body=None, timeout=120, tries=4, backoff=None, headers=None, retry_failed=False):
    """{method, url, status, body, charset[, final_failure]}; see the module docstring."""
    method = method.upper()
    host = urllib.parse.urlparse(url).hostname
    if host not in HOSTS or not url.startswith("https://"):
        raise ValueError("host not in HANDOFF-2026-10-05 §1.3: " + url[:60])
    body = body or ""
    path = cache_path(method, url, body)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
        if rec.get("cap_reached"):
            raise CapReached(f"{host}: cap reached when this request was first due (cached marker)")
        if not (rec.get("final_failure") and retry_failed and not OFFLINE):
            STATS["cached"] += 1
            return rec
    if OFFLINE:
        raise CacheMiss(f"{method} {url[:160]}")
    firewall_check(url, body)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    hdr = {"User-Agent": UA, "Accept": "*/*"}
    if headers:
        hdr.update(headers)
    data = body.encode("utf-8") if method == "POST" else None
    if data is not None and "Content-Type" not in hdr:
        hdr["Content-Type"] = "application/x-www-form-urlencoded"
    rec = None
    for i in range(tries):
        try:
            _take_slot(host)
        except CapReached:
            # cache the fact, so an offline rebuild replays the same CapReached at the same request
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
               "fetched": time.strftime("%Y-%m-%d", time.gmtime())}
        if status and status < 500 and status != 429:
            break
        if i + 1 < tries:
            time.sleep(backoff if backoff is not None else min(16, 1.5 * 2 ** i))
    else:
        rec["final_failure"] = True
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f)
    return rec


def get(url, **kw):
    return request("GET", url, **kw)


def post(url, body, **kw):
    return request("POST", url, body=body, **kw)


def get_json(url, **kw):
    rec = get(url, **kw)
    if rec["status"] != 200:
        raise ToolFailure(f"HTTP {rec['status']}: {url[:160]}")
    return json.loads(rec["body"])


def counts():
    """host -> live requests so far (all processes)."""
    return dict(read_counts()["requests"])
