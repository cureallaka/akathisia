"""Fetch a PubMed abstract corpus and akapath's citation gold set (Lane O, job 2, step 1).

Local, stdlib, free, no cloud. Writes out/lit/<stamp>/:

    corpus.jsonl   one PubMed record per line: pmid, title, abstract, year,
                   journal, mesh[], pubtypes[]
    gold.json      claim -> true-PMID pairs harvested from akapath: the verified
                   citations (runs/cite-recall-control-results.json and
                   evidence[].citations[] with verification.state "verified")
                   plus the "backfilled" ones as a weaker tier
    meta.json      query, counts, timing

The corpus is the akathisia PubMed slice (query below) unioned with every
PMID akapath cites, so a gold paper is in the index whenever PubMed still
serves it; the eval measures retrieval, not coverage, and reports any gold
PMID the fetch could not return. Coverage of the wider literature is a
separate, stated limitation.

Usage:
    py jobs/lit_index/fetch_pubmed.py                       # default query, <=50k records
    py jobs/lit_index/fetch_pubmed.py --query "..." --max 20000
    py jobs/lit_index/fetch_pubmed.py --no-akapath          # corpus only, no gold set

E-utilities etiquette: <=3 requests/s without NCBI_API_KEY (10 with it),
tool=akagrid, NCBI_EMAIL sent when set. Retries with backoff on 400/429/5xx
and on truncated responses. Opt-in (defaults unchanged, added 2026-09-28 for
the shared-IP rounds): --interval S (seconds between requests), --tool NAME,
--cache DIR (every response body kept under sha256 of the full request, so a
re-run costs zero requests; failures kept as .err beside it), --dry-run
(esearch counts and date windows only; no efetch, nothing written).
meta.json records the request and cache-hit counts.
PubMed refuses retstart >= 10,000 even through the History server (measured
2026-09-18: "'retstart' cannot be larger than ..."), so a query with more
hits is bisected into publication-date windows of <10,000 each, every
window paged through its own usehistory=y / efetch by query_key/WebEnv.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import http.client
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lib.runrec import OUT_DIR, akapath_path, stamp, utc_now  # noqa: E402

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
DEFAULT_QUERY = ('akathisia[tiab] OR akathisia[mh] OR "drug-induced movement disorder*"[tiab] '
                 'OR "extrapyramidal side effect*"[tiab] OR "restless legs"[tiab]')
BATCH_IDS = 200        # efetch by explicit id list
BATCH_HISTORY = 200    # efetch by query_key/WebEnv (no 10k ceiling); larger XML pages get cut off mid-stream by NCBI
_last_call = 0.0
CONFIG: dict = {"interval": None, "tool": "akagrid", "cache": None}  # set from the CLI or by an importing job
STATS = {"requests": 0, "cache_hits": 0, "failures": 0}


def _interval() -> float:
    if CONFIG["interval"] is not None:
        return CONFIG["interval"]
    return 0.11 if os.environ.get("NCBI_API_KEY") else 0.34


def _cache_file(url: str, data: bytes | None) -> Path | None:
    if not CONFIG["cache"]:
        return None
    key = hashlib.sha256(url.encode() + b"\n" + (data or b"")).hexdigest()
    return Path(CONFIG["cache"]) / key[:2] / key


def eutils(endpoint: str, params: dict, post: bool = False) -> bytes:
    global _last_call
    params = dict(params, tool=CONFIG["tool"])
    if os.environ.get("NCBI_API_KEY"):
        params["api_key"] = os.environ["NCBI_API_KEY"]
    if os.environ.get("NCBI_EMAIL"):
        params["email"] = os.environ["NCBI_EMAIL"]
    data = urllib.parse.urlencode(params).encode()
    url = EUTILS + endpoint if post else EUTILS + endpoint + "?" + data.decode()
    cached = _cache_file(url, data if post else None)
    if cached is not None and cached.exists():
        STATS["cache_hits"] += 1
        return cached.read_bytes()
    for attempt in range(1, 6):  # at most 4 retries, exponential back-off
        wait = _interval() - (time.monotonic() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()
        STATS["requests"] += 1
        try:
            req = (urllib.request.Request(url, data=data) if post else urllib.request.Request(url))
            with urllib.request.urlopen(req, timeout=180) as resp:
                body = resp.read()
            if cached is not None:
                cached.parent.mkdir(parents=True, exist_ok=True)
                cached.write_bytes(body)
            return body
        except urllib.error.HTTPError as exc:
            _keep_failure(cached, attempt, f"HTTP {exc.code}".encode() + b"\n" + (exc.read() or b""))
            if exc.code in (429, 500, 502, 503, 504) and attempt < 5:
                time.sleep(2 ** attempt)
                continue
            raise
        except (OSError, http.client.HTTPException) as exc:
            # URLError, timeouts, connection resets and IncompleteRead (a
            # chunked response NCBI stopped sending) all land here.
            _keep_failure(cached, attempt, repr(exc).encode())
            if attempt < 5:
                time.sleep(2 ** attempt)
                continue
            raise
    raise RuntimeError("unreachable")


def _keep_failure(cached: Path | None, attempt: int, body: bytes) -> None:
    STATS["failures"] += 1
    if cached is not None:
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.with_name(cached.name + f".err{attempt}").write_bytes(body)


def esearch_history(query: str) -> tuple[int, str, str]:
    """Post the search to the History server; return (count, WebEnv, QueryKey)."""
    xml = eutils("esearch.fcgi", {"db": "pubmed", "term": query, "usehistory": "y",
                                  "retmax": 0, "retmode": "xml"})
    root = ET.fromstring(xml)
    return int(root.findtext("Count") or 0), root.findtext("WebEnv") or "", root.findtext("QueryKey") or ""


HISTORY_CEILING = 10000  # efetch retstart must stay below this


def esearch_count(query: str) -> int:
    xml = eutils("esearch.fcgi", {"db": "pubmed", "term": query, "retmax": 0, "retmode": "xml"})
    return int(ET.fromstring(xml).findtext("Count") or 0)


def plan_windows(query: str, lo: int, hi: int) -> list[tuple[str, int, int, int]]:
    """Split [lo, hi] publication years until every window has < HISTORY_CEILING hits.

    Returns (windowed_query, lo, hi, count) tuples. A single year over the
    ceiling cannot be split further and is taken truncated, loudly.
    """
    q = f"({query}) AND ({lo}[dp] : {hi}[dp])"
    n = esearch_count(q)
    if n < HISTORY_CEILING or lo == hi:
        if n >= HISTORY_CEILING:
            print(f"  WARNING: year {lo} alone has {n} hits; only the first {HISTORY_CEILING - 1} are reachable")
        return [(q, lo, hi, n)] if n else []
    mid = (lo + hi) // 2
    return plan_windows(query, lo, mid) + plan_windows(query, mid + 1, hi)


def _text(el) -> str:
    return "".join(el.itertext()).strip() if el is not None else ""


def parse_article(art) -> dict | None:
    pmid = art.findtext("MedlineCitation/PMID")
    if not pmid:
        return None
    a = art.find("MedlineCitation/Article")
    if a is None:
        return None
    parts = []
    for ab in a.findall("Abstract/AbstractText"):
        label = ab.get("Label")
        t = _text(ab)
        if t:
            parts.append(f"{label}: {t}" if label else t)
    year = (a.findtext("Journal/JournalIssue/PubDate/Year")
            or (a.findtext("Journal/JournalIssue/PubDate/MedlineDate") or "")[:4]
            or a.findtext("ArticleDate/Year") or "")
    return {
        "pmid": pmid,
        "title": _text(a.find("ArticleTitle")),
        "abstract": " ".join(parts),
        "year": int(year) if year.isdigit() else None,
        "journal": a.findtext("Journal/Title") or "",
        "mesh": [_text(m.find("DescriptorName")) for m in art.findall("MedlineCitation/MeshHeadingList/MeshHeading")],
        "pubtypes": [_text(p) for p in a.findall("PublicationTypeList/PublicationType")],
    }


def _collect(xml: bytes, out: list[dict], seen: set[str]) -> None:
    for art in ET.fromstring(xml).iter("PubmedArticle"):
        rec = parse_article(art)
        if rec and rec["pmid"] not in seen:
            seen.add(rec["pmid"])
            out.append(rec)


def efetch_history(webenv: str, qk: str, total: int, seen: set[str]) -> list[dict]:
    out: list[dict] = []
    for start in range(0, total, BATCH_HISTORY):
        xml = eutils("efetch.fcgi", {"db": "pubmed", "query_key": qk, "WebEnv": webenv,
                                     "retstart": start, "retmax": min(BATCH_HISTORY, total - start),
                                     "retmode": "xml"}, post=True)
        _collect(xml, out, seen)
        done = min(start + BATCH_HISTORY, total)
        if done % 2000 < BATCH_HISTORY or done == total:
            print(f"  fetched {done}/{total} from history")
    return out


def efetch_ids(pmids: list[str], seen: set[str]) -> list[dict]:
    out: list[dict] = []
    for i in range(0, len(pmids), BATCH_IDS):
        chunk = pmids[i:i + BATCH_IDS]
        xml = eutils("efetch.fcgi", {"db": "pubmed", "id": ",".join(chunk), "retmode": "xml"}, post=True)
        _collect(xml, out, seen)
    return out


def harvest_gold(akapath: Path) -> list[dict]:
    """Claim -> PMID pairs from akapath, with the tier of trust the pair carries."""
    gold: dict[tuple, dict] = {}
    control = akapath / "runs" / "cite-recall-control-results.json"
    if control.exists():
        for d in json.loads(control.read_text(encoding="utf-8")).get("detail", []):
            key = (d["slug"], d["entry"], str(d["truePmid"]))
            gold[key] = {"slug": d["slug"], "entry": d["entry"], "claim": d["claim"],
                         "pmid": str(d["truePmid"]), "tier": "verified", "source": "cite-recall-control"}
    for p in sorted(glob.glob(str(akapath / "pathways" / "*.json"))):
        rec = json.loads(Path(p).read_text(encoding="utf-8"))
        for i, ev in enumerate(rec.get("evidence") or []):
            for c in ev.get("citations") or []:
                if not isinstance(c, dict) or not c.get("pmid"):
                    continue
                state = (c.get("verification") or {}).get("state")
                if state not in ("verified", "backfilled"):
                    continue
                key = (rec["slug"], i, str(c["pmid"]))
                if key in gold:
                    continue
                gold[key] = {"slug": rec["slug"], "entry": i, "claim": ev.get("claim", ""),
                             "pmid": str(c["pmid"]), "tier": state, "source": "pathways",
                             "evidence_tier": ev.get("tier")}
    return [dict(v, id=f"{v['slug']}#{v['entry']}#{v['pmid']}") for v in gold.values() if v["claim"]]


def all_akapath_pmids(akapath: Path) -> set[str]:
    pmids: set[str] = set()
    for p in glob.glob(str(akapath / "pathways" / "*.json")):
        rec = json.loads(Path(p).read_text(encoding="utf-8"))
        for ev in rec.get("evidence") or []:
            for c in ev.get("citations") or []:
                if isinstance(c, dict) and c.get("pmid"):
                    pmids.add(str(c["pmid"]))
    return pmids


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--query", default=DEFAULT_QUERY)
    ap.add_argument("--max", type=int, default=50000, help="cap on query records (default 50000)")
    ap.add_argument("--no-akapath", action="store_true", help="skip the gold set and akapath PMID union")
    ap.add_argument("--out", metavar="DIR", help="default out/lit/<stamp>")
    ap.add_argument("--interval", type=float, help="seconds between requests (default 0.34, 0.11 with NCBI_API_KEY)")
    ap.add_argument("--tool", default="akagrid", help="E-utilities tool= value (default akagrid)")
    ap.add_argument("--cache", metavar="DIR", help="cache every response body here, keyed by sha256 of the full request")
    ap.add_argument("--dry-run", action="store_true", help="esearch counts and date windows only; no efetch, no files")
    args = ap.parse_args()
    CONFIG.update(interval=args.interval, tool=args.tool, cache=args.cache)

    if args.dry_run:
        count = esearch_count(args.query)
        year_hi = int(time.strftime("%Y")) + 1
        windows = plan_windows(args.query, 1900, year_hi) if count >= HISTORY_CEILING else [(args.query, 1900, year_hi, count)]
        print(json.dumps({"query": args.query, "esearch_count": count, "esearch_taken": min(count, args.max),
                          "date_windows": [{"years": [lo, hi], "count": n} for _, lo, hi, n in windows],
                          "eutils": dict(STATS)}, indent=2))
        return

    t0 = time.time()
    out_dir = Path(args.out) if args.out else OUT_DIR / "lit" / stamp()
    out_dir.mkdir(parents=True, exist_ok=True)

    gold: list[dict] = []
    extra: set[str] = set()
    if not args.no_akapath:
        ak = akapath_path()
        gold = harvest_gold(ak)
        extra = all_akapath_pmids(ak)
        tiers = {t: sum(1 for g in gold if g["tier"] == t) for t in ("verified", "backfilled")}
        print(f"gold set: {len(gold)} claim->PMID pairs {tiers}; akapath cites {len(extra)} distinct PMIDs")

    print(f"esearch: {args.query}")
    count = esearch_count(args.query)
    take = min(count, args.max)
    year_hi = int(time.strftime("%Y")) + 1
    windows = plan_windows(args.query, 1900, year_hi) if count >= HISTORY_CEILING else [(args.query, 1900, year_hi, count)]
    print(f"  {count} matching records, taking up to {take} across {len(windows)} date window(s)")
    seen: set[str] = set()
    records: list[dict] = []
    for wq, lo, hi, n in windows:
        if len(records) >= take:
            break
        _, webenv, qk = esearch_history(wq)
        print(f"  window {lo}-{hi}: {n} records")
        records += efetch_history(webenv, qk, min(n, HISTORY_CEILING - 1, take - len(records)), seen)
    extra_ids = sorted(extra - seen)
    if extra_ids:
        print(f"efetch: {len(extra_ids)} akapath PMIDs outside the query …")
        records += efetch_ids(extra_ids, seen)

    with (out_dir / "corpus.jsonl").open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out_dir / "gold.json").write_text(json.dumps(gold, indent=1, ensure_ascii=False), encoding="utf-8")
    gold_missing = sorted({g["pmid"] for g in gold} - seen)
    meta = {
        "created_utc": utc_now(), "query": args.query, "esearch_count": count, "esearch_taken": take,
        "date_windows": [{"years": [lo, hi], "count": n} for _, lo, hi, n in windows],
        "akapath_pmids": len(extra), "akapath_pmids_outside_query": len(extra_ids),
        "records": len(records), "with_abstract": sum(1 for r in records if r["abstract"]),
        "gold_pairs": len(gold), "gold_pmids_missing_from_corpus": gold_missing,
        "seconds": round(time.time() - t0, 1), "lane": "O (open data; no egress constraints)",
        "eutils": dict(STATS, tool=CONFIG["tool"], interval_s=_interval()),
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"\n{len(records)} records ({meta['with_abstract']} with abstracts) -> {out_dir}")
    if gold_missing:
        print(f"note: {len(gold_missing)} gold PMID(s) not served by PubMed (recorded in meta; the eval reports them as unindexed): {gold_missing[:10]}")
    print(f"next: py -m modal run jobs/lit_index/embed_index.py --corpus {out_dir / 'corpus.jsonl'} --gold {out_dir / 'gold.json'}")


if __name__ == "__main__":
    main()
