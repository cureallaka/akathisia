"""RSI-3 T0 s6 (HANDOFF-2026-10-13c §1.2): download each bulk name source once, under tools/rsi3_guard.py.

    py -B discovery/mechmap/tools/rsi3_fetch.py            fetch what is not cached, write runs/RSI-3/sources.json
    py -B discovery/mechmap/tools/rsi3_fetch.py --offline  rebuild sources.json from the cache only (0 requests)
    py -B discovery/mechmap/tools/rsi3_fetch.py --licences print the licence statements found in the cached pages

Each URL is cached under work/cache/rsi3/ keyed by sha256 of the full URL, with a .meta.json beside it (status,
bytes, sha256, Last-Modified, redirect hops without query strings, attempts). At most 3 attempts per URL, counting
retries (Brief correction C3: a redirect chain is one attempt); 1 s between requests. sources.json carries no
wall-clock time, so an unchanged rerun is byte-identical. The ChEBI ChEMBL cross-reference file is chosen from the
folder listing by a fixed rule: the first listed file whose name contains "chembl", else "database_accession".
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
import rsi3_guard as G  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
CACHE = os.path.join(MM, "work", "cache", "rsi3")
OUT = os.path.join(MM, "runs", "RSI-3", "sources.json")
UA = "akathisia-research-program/mechmap-rsi3 (python urllib)"
FP = "https://raw.githubusercontent.com/sorgerlab/famplex/e19b3a971f2bc64b3bcdb99fce223c020448a966/"
CHEBI_DIR = "https://ftp.ebi.ac.uk/pub/databases/chebi/flat_files/"
SOURCES = [  # key, url, role
    ("hgnc", "https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt", "data"),
    ("chebi_listing", CHEBI_DIR, "listing"),
    ("chebi_names", CHEBI_DIR + "names.tsv.gz", "data"),
    ("cl", "https://purl.obolibrary.org/obo/cl.obo", "data"),
    ("uberon", "https://purl.obolibrary.org/obo/uberon/uberon-basic.obo", "data"),
    ("famplex_grounding_map", FP + "grounding_map.csv", "data"),
    ("famplex_entities", FP + "entities.csv", "data"),
    ("famplex_licence", FP + "LICENSE", "licence"),
    ("chebi_licence", "https://www.ebi.ac.uk/chebi/aboutChebiForward.do", "licence"),
    ("hgnc_licence", "https://www.genenames.org/about/license/", "licence"),  # S2: orchestrator ruling for T2
]
MAX_ATTEMPTS = 3


def cache_path(url):
    base = os.path.basename(urllib.parse.urlsplit(url).path.rstrip("/")) or "index"
    return os.path.join(CACHE, hashlib.sha256(url.encode("utf-8")).hexdigest()[:16] + "_" + base)


def strip_query(url):
    s = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit((s.scheme, s.netloc, s.path, "", ""))


class Hops(urllib.request.HTTPRedirectHandler):
    def __init__(self, origin):
        self.origin, self.hops = origin, []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        host = urllib.parse.urlsplit(newurl).hostname or ""
        if host.lower() != (urllib.parse.urlsplit(req.full_url).hostname or "").lower():
            if not G.allow_redirect(self.origin, host):
                raise PermissionError("RSI3_GUARD redirect to %r from %r" % (host, self.origin))
        self.hops.append([code, strip_query(newurl)])
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url):
    """Download url once into the cache; returns its meta dict (reused from disk when cached)."""
    path = cache_path(url)
    if os.path.exists(path + ".meta.json"):
        with open(path + ".meta.json", encoding="utf-8") as f:
            return json.load(f)
    os.makedirs(CACHE, exist_ok=True)
    origin = urllib.parse.urlsplit(url).hostname
    meta = {"url": url, "attempts": 0, "status": None, "errors": []}
    for attempt in range(1, MAX_ATTEMPTS + 1):
        meta["attempts"] = attempt
        hops = Hops(origin)
        opener = urllib.request.build_opener(hops)
        try:
            with opener.open(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                h, n = hashlib.sha256(), 0
                with open(path + ".part", "wb") as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        h.update(b)
                        f.write(b)
                        n += len(b)
                meta.update(status=r.status, final_url=strip_query(r.geturl()), hops=hops.hops, bytes=n,
                            sha256=h.hexdigest(), last_modified=r.headers.get("Last-Modified"),
                            content_length=r.headers.get("Content-Length"),
                            content_type=r.headers.get("Content-Type"))
            os.replace(path + ".part", path)
            break
        except urllib.error.HTTPError as e:
            meta["status"] = e.code
            meta["errors"].append("HTTP %d" % e.code)
            if e.code != 429 and e.code < 500:
                break
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            meta["errors"].append(type(e).__name__ + ": " + str(getattr(e, "reason", e))[:120])
        time.sleep(2 ** attempt)
    time.sleep(1)
    with open(path + ".meta.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=1, sort_keys=True)
        f.write("\n")
    return meta


def listing_names(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    names = [html.unescape(m) for m in re.findall(r'href="([^"?/#][^"]*)"', text)]
    return [n for n in names if not n.startswith(("http:", "https:", "mailto:"))]


def pick_xref(names):
    for needle in ("chembl", "database_accession"):
        for n in names:
            if needle in n.lower() and not n.endswith("/"):
                return n
    return None


def record(key, role, meta):
    keep = ("url", "status", "final_url", "hops", "bytes", "sha256", "last_modified", "content_length", "attempts",
            "errors")
    return dict({"key": key, "role": role}, **{k: meta.get(k) for k in keep})


def run(offline):
    if not offline:
        G.install(hosts=tuple(G.HOSTS_RSI3))
    else:
        G.install(hosts=())
    rows, listing, xref = [], None, None
    for key, url, role in SOURCES:
        meta = fetch(url)
        rows.append(record(key, role, meta))
        if key == "chebi_listing" and meta.get("status") == 200:
            listing = listing_names(cache_path(url))
            xref = pick_xref(listing)
            if xref:
                xurl = CHEBI_DIR + xref
                rows.append(record("chebi_xref", "data", fetch(xurl)))
    doc = {"schema": "mechmap/rsi3-sources/v1", "brief": "HANDOFF-2026-10-13c.md §1.2, T0 s6",
           "tool": "tools/rsi3_fetch.py", "cache": "work/cache/rsi3/ (gitignored, keyed by sha256 of the URL)",
           "chebi_listing_files": listing, "chebi_xref_rule": "first listed name containing 'chembl', else "
           "'database_accession'", "chebi_xref_chosen": xref, "redirect_hosts_admitted": sorted(
               {urllib.parse.urlsplit(u).hostname for r in rows for _, u in (r.get("hops") or [])
                if urllib.parse.urlsplit(u).hostname != urllib.parse.urlsplit(r["url"]).hostname}),
           "requests": sum(r["attempts"] or 0 for r in rows),
           "bytes_downloaded": sum(r["bytes"] or 0 for r in rows), "sources": rows}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")
    for r in rows:
        print(r["key"], r["status"], r["bytes"], (r["sha256"] or "")[:12], r["last_modified"], "attempts",
              r["attempts"], "hops", len(r["hops"] or []), r["errors"] or "")
    print("requests", doc["requests"], "bytes", doc["bytes_downloaded"], "xref", xref)


def licences():
    G.install(hosts=())
    pat = re.compile(r"licen[cs]e|creative ?commons|CC[ -]?BY|CC0|public domain|terms of use", re.I)
    for key, url, role in SOURCES:
        path = cache_path(url)
        if role not in ("licence", "data") or not os.path.exists(path) or key in ("hgnc", "chebi_names"):
            continue
        with open(path, "rb") as f:
            raw = f.read(1 << 20 if role == "licence" else 200_000).decode("utf-8", "replace")
        if role == "data":
            raw = raw.split("[Term]")[0] if key in ("cl", "uberon") else raw[:3000]
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
        hits = [text[max(0, m.start() - 120):m.end() + 160] for m in pat.finditer(text)][:6]
        print("==", key, len(text), "chars")
        for s in hits:
            print("  ..", s)


if __name__ == "__main__":
    if "--licences" in sys.argv:
        licences()
    else:
        run(offline="--offline" in sys.argv)
