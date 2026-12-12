"""RSI-4 T0 s6 (HANDOFF-2026-10-13d §1.2): download UniChem's ChEMBL-ChEBI mapping and one terms page, under
tools/rsi4_guard.py; `fetch()` is also the ChEMBL molecule fetcher of tools/rsi4_bridge.py.

    py -B discovery/mechmap/tools/rsi4_fetch.py            fetch what is not cached, write runs/RSI-4/sources.json
    py -B discovery/mechmap/tools/rsi4_fetch.py --offline  rebuild sources.json from the cache only (0 requests)
    py -B discovery/mechmap/tools/rsi4_fetch.py --licences print the licence/terms sentences of the cached page

Each URL is cached under work/cache/rsi4/ keyed by sha256 of the full URL, with a .meta.json beside it (name, status,
bytes, sha256, Last-Modified, same-host redirect hops, attempts). The §1.2 caps count every attempt ever recorded
in the cache for a name (a retry is an attempt): unichem_src1src7 3, chembl_molecules 20, terms_page 1. A reached cap
raises CapReached; it is never raised. 1 s between requests. sources.json carries no wall-clock time.
The terms page is EMBL-EBI's terms of use, which govern UniChem (LOG: the conservative choice of one page).
"""
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi4_guard as G  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
CACHE = os.path.join(MM, "work", "cache", "rsi4")
OUT = os.path.join(MM, "runs", "RSI-4", "sources.json")
UA = "akathisia-research-program/mechmap-rsi4 (python urllib)"
UNICHEM = ("https://ftp.ebi.ac.uk/pub/databases/chembl/UniChem/data/wholeSourceMapping/src_id1/src1src7.txt.gz")
TERMS = "https://www.ebi.ac.uk/about/terms-of-use"
COMPOUNDS = "https://ftp.ebi.ac.uk/pub/databases/chebi/flat_files/compounds.tsv.gz"  # T3c (Brief corrections C4)
SOURCES = [("unichem_src1src7", UNICHEM, "data"), ("terms_page", TERMS, "licence"),
           ("chebi_compounds", COMPOUNDS, "data")]
CAPS = {"unichem_src1src7": 3, "chembl_molecules": 20, "terms_page": 1, "chebi_compounds": 3}
PROBE = {"bytes": 354286, "sha256_prefix": "2b08e543", "sha256_suffix": "caac29"}  # the orchestrator's probe (§1.2)
PROBE_COMPOUNDS = {"bytes": 6993365, "last_modified": "Tue, 06 Oct 2026 11:01:19 GMT"}  # the orchestrator's HEAD probe


class CapReached(RuntimeError):
    pass


def cache_path(url):
    base = os.path.basename(urllib.parse.urlsplit(url).path.rstrip("/")) or "index"
    return os.path.join(CACHE, hashlib.sha256(url.encode("utf-8")).hexdigest()[:16] + "_" + base)


def used(name):
    """Attempts recorded in the cache for one §1.2 name."""
    n = 0
    if os.path.isdir(CACHE):
        for fn in sorted(os.listdir(CACHE)):
            if fn.endswith(".meta.json"):
                with open(os.path.join(CACHE, fn), encoding="utf-8") as f:
                    m = json.load(f)
                if m.get("name") == name:
                    n += m.get("attempts") or 0
    return n


class Hops(urllib.request.HTTPRedirectHandler):
    def __init__(self):
        self.hops = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if (urllib.parse.urlsplit(newurl).hostname or "").lower() != (urllib.parse.urlsplit(req.full_url).hostname
                                                                       or "").lower():
            raise PermissionError("RSI4_GUARD redirect to another host: %r" % newurl)
        self.hops.append([code, newurl])
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(name, url, offline=False):
    """Download url once into the cache; returns its meta dict (reused from disk when cached)."""
    path = cache_path(url)
    if os.path.exists(path + ".meta.json"):
        with open(path + ".meta.json", encoding="utf-8") as f:
            return json.load(f)
    if offline:
        raise SystemExit("not cached (offline): " + url)
    os.makedirs(CACHE, exist_ok=True)
    meta = {"name": name, "url": url, "attempts": 0, "status": None, "errors": []}
    while True:
        if used(name) + meta["attempts"] >= CAPS[name]:
            if meta["attempts"] == 0:
                raise CapReached("%s: cap %d reached" % (name, CAPS[name]))
            break
        meta["attempts"] += 1
        hops = Hops()
        try:
            with urllib.request.build_opener(hops).open(urllib.request.Request(url, headers={"User-Agent": UA}),
                                                        timeout=120) as r:
                h, n = hashlib.sha256(), 0
                with open(path + ".part", "wb") as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        h.update(b)
                        f.write(b)
                        n += len(b)
                meta.update(status=r.status, final_url=r.geturl(), hops=hops.hops, bytes=n, sha256=h.hexdigest(),
                            last_modified=r.headers.get("Last-Modified"),
                            content_length=r.headers.get("Content-Length"), content_type=r.headers.get("Content-Type"))
            os.replace(path + ".part", path)
            break
        except urllib.error.HTTPError as e:
            meta["status"] = e.code
            meta["errors"].append("HTTP %d" % e.code)
            if e.code != 429 and e.code < 500:
                break
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            meta["errors"].append(type(e).__name__ + ": " + str(getattr(e, "reason", e))[:120])
        time.sleep(2 ** meta["attempts"])
    time.sleep(1)
    with open(path + ".meta.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=1, sort_keys=True)
        f.write("\n")
    return meta


def record(key, role, meta):
    keep = ("url", "status", "final_url", "hops", "bytes", "sha256", "last_modified", "content_length", "attempts",
            "errors")
    return dict({"key": key, "role": role}, **{k: meta.get(k) for k in keep})


def run(offline):
    G.install(urls=() if offline else tuple(k for k, _, _ in SOURCES))
    rows = [record(k, role, fetch(k, url, offline)) for k, url, role in SOURCES]
    u = rows[0]
    probe = {"bytes": PROBE["bytes"], "sha256": PROBE["sha256_prefix"] + "…" + PROBE["sha256_suffix"],
             "same_as_probe": bool(u["sha256"]) and u["bytes"] == PROBE["bytes"]
             and u["sha256"].startswith(PROBE["sha256_prefix"]) and u["sha256"].endswith(PROBE["sha256_suffix"])}
    doc = {"schema": "mechmap/rsi4-sources/v1", "brief": "HANDOFF-2026-10-13d.md §1.2, T0 s6",
           "tool": "tools/rsi4_fetch.py", "cache": "work/cache/rsi4/ (gitignored, keyed by sha256 of the URL)",
           "unichem_vs_orchestrator_probe": probe,
           "chebi_compounds_vs_orchestrator_probe": dict(PROBE_COMPOUNDS, same_as_probe=rows[2]["bytes"] == PROBE_COMPOUNDS[
               "bytes"] and rows[2]["last_modified"] == PROBE_COMPOUNDS["last_modified"]), "requests": sum(r["attempts"] or 0 for r in rows),
           "bytes_downloaded": sum(r["bytes"] or 0 for r in rows), "sources": rows}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")
    for r in rows:
        print(r["key"], r["status"], r["bytes"], r["sha256"], r["last_modified"], "attempts", r["attempts"], "hops",
              r["hops"] or [], r["errors"] or "")
    print("requests", doc["requests"], "bytes", doc["bytes_downloaded"], "same_as_probe", probe["same_as_probe"])


def licences():
    G.install(urls=())
    path = cache_path(TERMS)
    with open(path, encoding="utf-8", errors="replace") as f:
        text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(
            r"(?is)<(script|style)[^>]*>.*?</\1>", " ", f.read()))))
    for s in re.split(r"(?<=[.;:])\s+", text):
        if re.search(r"(?i)licen[cs]|restrict|redistribut|terms of use|copyright|original data", s):
            print("-", s.strip()[:400])


if __name__ == "__main__":
    if "--licences" in sys.argv:
        licences()
    else:
        run("--offline" in sys.argv)
