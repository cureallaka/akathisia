"""Network profile RSI1 (HANDOFF-2026-10-13 §1.3), wrapped around a build's own profile without changing its bytes.

`wrap(base)` (base = net_p3e for the P3A/P3C/P3E extractions, panel/net_p5n for P5N's) replaces the base module's
`request` attribute, so base.install() (and every earlier profile's install(), which the base hooks) installs this
wrapper. Every request is first answered by the base profile with net.OFFLINE forced on (its own cache chain, its
cached failures and cap markers, exactly as the store's build reads them); only a request the base chain misses
reaches this profile, which:
- reads work/cache/http-rsi1/ (same key and record format as net.py) and writes only there;
- goes live only when the process is online, only to www.ebi.ac.uk and rest.uniprot.org, at most one request per
  second per host, and only up to the host's cap from `set_caps` (the T2 step-3 dry run's prediction plus 10%, at
  most 300; brief §1.3). A host whose cap is None is deferred: no request is sent and LookupDeferred is raised (a
  net.CacheMiss, which r3b_resolve.Web.get_json re-raises unchanged; tools/rsi1_resolve.py reads it as the class
  LOOKUP_DEFERRED; nothing is cached). A cap reached caches a `cap_reached` marker, as net.py does, so an offline
  rebuild meets the same stop (net.CapReached, which Web.get_json turns into LOOKUP_CAP);
- counts live requests in work/rsi1/net-counts-rsi1.json;
- `dry(True)`: a request this profile would send is recorded in PREDICTED (host -> URLs) and raised as net.CacheMiss
  with nothing sent (the dry run of T2 step 3).
Offline (net.set_offline): a miss everywhere raises net.CacheMiss. TRACE, when a list, receives (url, served_by) for
every request (served_by: BASE, RSI1, LIVE).
"""
import collections
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

import net

CACHE_RSI1 = os.path.join(net.WORK, "cache", "http-rsi1")
COUNTS_RSI1 = os.path.join(net.WORK, "rsi1", "net-counts-rsi1.json")
SPACING = 1.0
MAX_CAP = 300
LIVE_HOSTS = ("www.ebi.ac.uk", "rest.uniprot.org")
_STATE = {"caps": {}, "dry": False}
PREDICTED = collections.defaultdict(set)
TRACE = None
_WRAPPED = {}


class LookupDeferred(net.CacheMiss):
    """A host the dry run deferred (prediction above the cap): nothing is sent."""
    pass


class DryRun(net.CacheMiss):
    """A request the dry run recorded instead of sending."""
    pass


def set_caps(caps):
    """caps: host -> cap (int, at most MAX_CAP) or None (deferred). Hosts not named are deferred."""
    for h, c in caps.items():
        if c is not None and not (0 <= int(c) <= MAX_CAP):
            raise ValueError(f"cap for {h} must be 0..{MAX_CAP}")
    _STATE["caps"] = {h: (None if c is None else int(c)) for h, c in caps.items()}


def dry(flag=True):
    _STATE["dry"] = bool(flag)


def _path(method, url, body=""):
    k = net.cache_key(method, url, body)
    return os.path.join(CACHE_RSI1, k[:2], k + ".json")


def cached(method, url, body=""):
    p = _path(method, url, body)
    return p if os.path.exists(p) else None


def read_counts():
    if not os.path.exists(COUNTS_RSI1):
        return {"requests": {}, "last": {}}
    with open(COUNTS_RSI1, encoding="utf-8") as f:
        return json.load(f)


def _write_counts(c):
    os.makedirs(os.path.dirname(COUNTS_RSI1), exist_ok=True)
    tmp = COUNTS_RSI1 + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, indent=1, sort_keys=True)
    os.replace(tmp, COUNTS_RSI1)


def _take_slot(host):
    """Wait for the host's spacing, then count one live request; CapReached at the cap (one process at a time)."""
    cap = _STATE["caps"].get(host)
    while True:
        c = read_counts()
        n = c["requests"].get(host, 0)
        if n >= cap:
            raise net.CapReached(f"{host}: RSI1 cap {cap} reached")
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
            raise net.CapReached(f"{host}: RSI1 cap reached when this request was first due (cached marker)")
        net.STATS["cached"] += 1
        _trace(url, "RSI1")
        return rec
    if host not in LIVE_HOSTS or not url.startswith("https://"):
        raise net.CacheMiss(f"{method} {url[:160]}")
    if _STATE["dry"]:
        PREDICTED[host].add(url)
        raise DryRun(f"DRY {method} {url[:160]}")
    if net.OFFLINE:
        raise net.CacheMiss(f"{method} {url[:160]}")
    if _STATE["caps"].get(host) is None:
        raise LookupDeferred(f"{host}: deferred by the dry run (brief §1.3)")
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
    """Route base.request through this profile (idempotent); call before the build's load_context installs base."""
    if base.__name__ in _WRAPPED:
        return
    inner = base.request

    def request(method, url, body=None, timeout=120, tries=4, backoff=None, headers=None, retry_failed=False, cside=False):
        method = method.upper()
        body = body or ""
        saved = net.OFFLINE
        net.OFFLINE = True
        try:
            rec = inner(method, url, body=body, timeout=timeout, tries=tries, backoff=backoff, headers=headers,
                        retry_failed=retry_failed, cside=cside)
            _trace(url, "BASE")
            return rec
        except net.CacheMiss:
            pass
        finally:
            net.OFFLINE = saved
        return _own(method, url, body, timeout=timeout, tries=tries, backoff=backoff, headers=headers)

    _WRAPPED[base.__name__] = inner
    base.request = request


def counts():
    return dict(read_counts()["requests"])
