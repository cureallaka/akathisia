"""Cached, paced GETs for the Mechanism Map P0 builders (HANDOFF-2026-10-04 T1): PubMed E-utilities and the
ChEMBL REST API only (brief §1.3). Every response is cached under discovery/mechmap/work/cache/http/
keyed by sha256(full URL), the record shape {url, status, body} shared with panel/lib.mjs
cachedGetText. Pacing: E-utilities >= 2.5 s apart, ChEMBL >= 1 s (brief correction C3).
429/5xx/network errors: exponential back-off, at most 4 tries, then a tool failure (raised).
PubMed XML is parsed the way tools/firewall.py parses it (title and AbstractText itertext), so the
text shown to a panel is the text the firewall routed. Nothing here prints text.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, "..", ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
REG = os.path.join(MM, "registry")
WORK = os.path.join(MM, "work")
CACHE = os.path.join(WORK, "cache", "http")
ITEMS = os.path.join(WORK, "items")
RUNS = os.path.join(MM, "runs", "P0")
EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
CHEMBL = "https://www.ebi.ac.uk/chembl/api/data/"
TOOL = "akathisia-research-program"
ALLOWED = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/", "https://www.ebi.ac.uk/chembl/api/data/")
GAP = {"eutils.ncbi.nlm.nih.gov": 2.5, "www.ebi.ac.uk": 1.0}
_last = {}
STATS = {"live": 0, "cached": 0}


class ToolFailure(Exception):
    pass


def get(url):
    """{url, status, body}; cached permanently when status < 500 and != 429."""
    if not url.startswith(ALLOWED):
        raise ValueError("host not in brief §1.3: " + url[:60])
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    path = os.path.join(CACHE, key[:2], key + ".json")
    if os.path.exists(path):
        STATS["cached"] += 1
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    host = urllib.parse.urlparse(url).hostname
    rec = None
    for i in range(4):
        wait = _last.get(host, 0) + GAP.get(host, 1.0) - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[host] = time.time()
        STATS["live"] += 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "akathisia-research-program/0.1", "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=120) as r:
                rec = {"url": url, "status": r.status, "body": r.read().decode("utf-8")}
        except urllib.error.HTTPError as e:
            rec = {"url": url, "status": e.code, "body": e.read().decode("utf-8", "replace")}
        except Exception as e:  # network
            rec = {"url": url, "status": 0, "body": str(e)}
        if rec["status"] and rec["status"] < 500 and rec["status"] != 429:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(rec, f)
            return rec
        time.sleep(min(8, 1.5 * 2 ** i))
    raise ToolFailure(f"HTTP {rec['status']} after 4 tries: {url[:120]}")


def get_json(url):
    rec = get(url)
    if rec["status"] != 200:
        raise ToolFailure(f"HTTP {rec['status']}: {url[:120]}")
    return json.loads(rec["body"])


# ---------------- PubMed ----------------
def eu(cmd, params):
    return EU + cmd + ".fcgi?" + urllib.parse.urlencode({"db": "pubmed", **params, "tool": TOOL})


def esearch(term, sort=None, retstart=0, retmax=20):
    p = {"retmode": "json", "term": term, "retstart": str(retstart), "retmax": str(retmax)}
    if sort:
        p["sort"] = sort
    r = get_json(eu("esearch", p))["esearchresult"]
    if "ERROR" in r:
        raise ToolFailure("esearch error: " + str(r["ERROR"])[:200])
    return int(r["count"]), list(r.get("idlist", []))


def count(term):
    return esearch(term, retmax=0)[0]


def oldest_ids(term, n):
    """The oldest n records by publication date: sort=pub_date (newest first), paged from the end.
    PubMed serves at most 9,999 records per search, so a larger result is first narrowed with a
    publication-date window ending at a year (the earliest window that holds >= n records)."""
    c = count(term)
    if c == 0:
        return [], 0
    t = term
    if c > 9999:
        for y in (1960, 1970, 1980, 1990, 2000, 2005, 2010, 2015, 2020, 2030):
            w = f'({term}) AND ("1800/01/01"[dp] : "{y}/12/31"[dp])'
            cw = count(w)
            if cw >= n or y == 2030:
                if cw > 9999:
                    raise ToolFailure("more than 9,999 records even in the narrowest window")
                t, c = w, cw
                break
    start = max(0, c - n)
    _, ids = esearch(t, sort="pub_date", retstart=start, retmax=n)
    return ids, count(term)


def top_ids(term, n, sort="relevance"):
    c, ids = esearch(term, sort=sort, retmax=n)
    return ids, c


def sortdate(s):
    s = (s or "")[:10].replace("/", "-")
    return s if re.match(r"^\d{4}-\d{2}-\d{2}$", s) else None


def esummary(pmids):
    """pmid -> {sortpubdate (YYYY-MM-DD or None), pubtype [..]}"""
    out = {}
    ids = sorted({str(p) for p in pmids}, key=int)
    for i in range(0, len(ids), 200):
        chunk = ids[i:i + 200]
        res = get_json(eu("esummary", {"retmode": "json", "id": ",".join(chunk)}))["result"]
        for u in res.get("uids", []):
            out[u] = {"sortpubdate": sortdate(res[u].get("sortpubdate")), "pubtype": list(res[u].get("pubtype") or [])}
    return out


def efetch(pmids):
    """pmid -> {title, abstract, mesh [..], pubtypes [..]} parsed as tools/firewall.py does."""
    out = {}
    ids = sorted({str(p) for p in pmids}, key=int)
    for i in range(0, len(ids), 200):
        chunk = ids[i:i + 200]
        rec = get(eu("efetch", {"retmode": "xml", "id": ",".join(chunk)}))
        if rec["status"] != 200:
            raise ToolFailure(f"efetch HTTP {rec['status']}")
        root = ET.fromstring(rec["body"].encode("utf-8"))
        for art in root.iter("PubmedArticle"):
            pmid = art.findtext(".//MedlineCitation/PMID")
            t = art.find(".//ArticleTitle")
            title = "".join(t.itertext()) if t is not None else ""
            abstract = " ".join("".join(x.itertext()) for x in art.iter("AbstractText"))
            mesh = [d.text or "" for d in art.iter("DescriptorName")]
            pts = [p.text or "" for p in art.iter("PublicationType")]
            out[pmid] = {"title": title, "abstract": abstract, "mesh": mesh, "pubtypes": pts}
    return out


def quoted(names):
    """'"a" OR "b"' (internal double quotes dropped)."""
    return " OR ".join('"' + n.replace('"', "").strip() + '"' for n in names if n.replace('"', "").strip())


# ---------------- the firewall (read-only tool, brief P4) ----------------
FIREWALL = os.path.join(MM, "tools", "firewall.py")


def firewall_check_text(text, tag):
    """Write text to a scratch file under MM/work and run firewall.py check on it. True = clean."""
    d = os.path.join(WORK, "firewall")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, tag + ".txt")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    r = subprocess.run([sys.executable, "-B", FIREWALL, "check", p], capture_output=True, text=True, cwd=ROOT)
    return r.returncode == 0


def firewall_route(pmids):
    """pmid -> 'B' | 'C' | 'UNKNOWN' via firewall.py route."""
    pmids = sorted({str(p) for p in pmids}, key=int)
    out = {}
    for i in range(0, len(pmids), 100):
        r = subprocess.run([sys.executable, "-B", FIREWALL, "route", *pmids[i:i + 100]], capture_output=True, text=True, cwd=ROOT)
        if r.returncode != 0:
            raise ToolFailure("firewall route failed: " + r.stderr[-300:])
        for line in r.stdout.split("\n"):
            parts = line.split()
            if len(parts) == 2 and parts[0].isdigit():
                out[parts[0]] = parts[1]
    return out


# ---------------- ChEMBL ----------------
def chembl_url(endpoint, params):
    return CHEMBL + endpoint + ".json?" + urllib.parse.urlencode(params)


def chembl_all(endpoint, params, key, limit=1000):
    """Every record of a paged ChEMBL list endpoint."""
    rows, offset = [], 0
    while True:
        j = get_json(chembl_url(endpoint, {**params, "limit": str(limit), "offset": str(offset)}))
        rows.extend(j.get(key, []))
        meta = j.get("page_meta") or {}
        total = meta.get("total_count") or 0
        offset += limit
        if not meta.get("next") or offset >= total:
            return rows


# ---------------- small helpers ----------------
def sha256_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def file_sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, sort_keys=True, ensure_ascii=False)
        f.write("\n")


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def item_id(prefix, *parts):
    return prefix + "-" + hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()[:10]
