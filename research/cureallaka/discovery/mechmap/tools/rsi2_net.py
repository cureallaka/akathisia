"""Network profile RSI2 (HANDOFF-2026-10-13b §1.2), layered over profile RSI1 (tools/rsi1_net.py) without changing
either's bytes.

`wrap(base)` (base = net_p3e or panel/net_p5n) first applies rsi1_net.wrap(base), then replaces base.request again, so
base.install() installs this wrapper. Every request is first answered offline by the RSI1 chain: the store's own
profile (its cache chain, cached failures and cap markers) and then work/cache/http-rsi1/ (read only: RSI1 is never
live and never writes here; its cap markers replay as net.CapReached). Only a request that chain misses reaches this
profile, which:
- reads work/cache/http-rsi2/ (same key and record format as net.py) and writes only there;
- goes live only when the process is online, only to www.ebi.ac.uk and only for ChEMBL molecule/search.json and
  molecule/<id>.json (brief §1.2), at most one request per second, and only up to the cap from `set_caps` (the
  corrected dry run's prediction plus 10%, at most 150). A host or request outside that is deferred:
  rsi1_net.LookupDeferred (a net.CacheMiss, which r3b_resolve.Web.get_json re-raises; Resolver4 reads it as
  LOOKUP_DEFERRED; nothing is cached). A reached cap caches a `cap_reached` marker, as net.py does;
- counts live requests in work/rsi2/net-counts-rsi2.json;
- `dry(True)`: a request it would send is recorded in PREDICTED (host -> URLs) and raised as rsi1_net.DryRun with
  nothing sent.
TRACE, when a list, receives (url, served_by) for every request (BASE_OR_RSI1, RSI2, LIVE).
"""
import collections
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

import net
import rsi1_net

CACHE_RSI2 = os.path.join(net.WORK, "cache", "http-rsi2")
COUNTS_RSI2 = os.path.join(net.WORK, "rsi2", "net-counts-rsi2.json")
SPACING = 1.0
MAX_CAP = 150
LIVE_HOSTS = ("www.ebi.ac.uk",)
LIVE_PATHS = ("/chembl/api/data/molecule/search.json", "/chembl/api/data/molecule/")
_STATE = {"caps": {}, "dry": False}
PREDICTED = collections.defaultdict(set)
TRACE = None
_WRAPPED = {}


def set_caps(caps):
    """caps: host -> cap (int, at most MAX_CAP) or None (deferred). Hosts not named are deferred."""
    for h, c in caps.items():
        if c is not None and not (0 <= int(c) <= MAX_CAP):
            raise ValueError(f"cap for {h} must be 0..{MAX_CAP}")
    _STATE["caps"] = {h: (None if c is None else int(c)) for h, c in caps.items()}


def dry(flag=True):
    _STATE["dry"] = bool(flag)


def is_dry():
    return _STATE["dry"]


def live_allowed(url):
    u = urllib.parse.urlparse(url)
    return url.startswith("https://") and u.hostname in LIVE_HOSTS and u.path.startswith(LIVE_PATHS)


def _path(method, url, body=""):
    k = net.cache_key(method, url, body)
    return os.path.join(CACHE_RSI2, k[:2], k + ".json")


def cached(method, url, body=""):
    p = _path(method, url, body)
    return p if os.path.exists(p) else None


def read_counts():
    if not os.path.exists(COUNTS_RSI2):
        return {"requests": {}, "last": {}}
    with open(COUNTS_RSI2, encoding="utf-8") as f:
        return json.load(f)


def _write_counts(c):
    os.makedirs(os.path.dirname(COUNTS_RSI2), exist_ok=True)
    tmp = COUNTS_RSI2 + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, indent=1, sort_keys=True)
    os.replace(tmp, COUNTS_RSI2)


def _take_slot(host):
    """Wait for the host's spacing, then count one live request; CapReached at the cap (one process at a time)."""
    cap = _STATE["caps"].get(host)
    while True:
        c = read_counts()
        n = c["requests"].get(host, 0)
        if n >= cap:
            raise net.CapReached(f"{host}: RSI2 cap {cap} reached")
        wait = c["last"].get(host, 0) + SPACING - time.time()
        if wait <= 0:
            c["requests"][host] = n + 1
            c["last"][host] = time.time()
            _write_counts(c)
            net.STATS["live"] += 1
            return
        time.sleep(wait)


def _trace(url, by):
    if TRACE is not None:
        TRACE.append((url, by))


def _own(method, url, body, timeout=120, tries=4, backoff=None, headers=None):
    host = urllib.parse.urlparse(url).hostname
    p = _path(method, url, body)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            rec = json.load(f)
        if rec.get("cap_reached"):
            raise net.CapReached(f"{host}: RSI2 cap reached when this request was first due (cached marker)")
        net.STATS["cached"] += 1
        _trace(url, "RSI2")
        return rec
    if not live_allowed(url):
        raise net.CacheMiss(f"{method} {url[:160]}")
    if _STATE["dry"]:
        PREDICTED[host].add(url)
        raise rsi1_net.DryRun(f"DRY {method} {url[:160]}")
    if net.OFFLINE:
        raise net.CacheMiss(f"{method} {url[:160]}")
    if _STATE["caps"].get(host) is None:
        raise rsi1_net.LookupDeferred(f"{host}: deferred by the dry run (brief §1.2)")
    net.firewall_check(url, body)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    hdr = {"User-Agent": net.UA, "Accept": "*/*"}
    if headers:
        hdr.update(headers)
    data = body.encode("utf-8") if method == "POST" else None
    rec = None
    for i in range(tries):
        try:
            _take_slot(host)
        except net.CapReached:
            with open(p, "w", encoding="utf-8", newline="\n") as f:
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
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f)
    _trace(url, "LIVE")
    return rec


def wrap(base):
    """Route base.request through RSI1 (offline) and then this profile (idempotent); call before the build's
    load_context installs base."""
    if base.__name__ in _WRAPPED:
        return
    rsi1_net.wrap(base)
    inner = base.request   # RSI1's wrapper: the base chain offline, then http-rsi1

    def request(method, url, body=None, timeout=120, tries=4, backoff=None, headers=None, retry_failed=False, cside=False):
        method = method.upper()
        body = body or ""
        saved, dry_rsi1 = net.OFFLINE, rsi1_net._STATE["dry"]
        net.OFFLINE, rsi1_net._STATE["dry"] = True, False
        try:
            rec = inner(method, url, body=body, timeout=timeout, tries=tries, backoff=backoff, headers=headers,
                        retry_failed=retry_failed, cside=cside)
            _trace(url, "BASE_OR_RSI1")
            return rec
        except net.CacheMiss:
            pass
        finally:
            net.OFFLINE, rsi1_net._STATE["dry"] = saved, dry_rsi1
        return _own(method, url, body, timeout=timeout, tries=tries, backoff=backoff, headers=headers)

    _WRAPPED[base.__name__] = inner
    base.request = request


def counts():
    return dict(read_counts()["requests"])
