"""Build the unbiased held-out gold set from akasynth's model edges (T1, handoff 2026-09-23).

Deterministic, stdlib-only, $0 of compute. akagrid's lit-index corpus is the
akathisia PubMed query slice unioned with every PMID akapath cites, so its own
gold (akapath's pairs) is inflated by construction: every verified target was
injected. This script derives a gold set the retriever was never built around:

  akasynth@2f9ee84915b3 model edges (models/*.json, blind/models/*.json)
    -> keep edges whose evidence_id is PMID:<n>
    -> whose PMID is in the local corpus (out/lit/pubmed-2026-09-18)
    -> whose PMID is NOT among akapath's PMIDs at a4a55206 (the union set —
       so the target entered the corpus through the query, not the union)
    -> drop any pair with token-Jaccard(claim, corpus title) > 0.6 (title leakage)
    -> one row per (claim, PMID).

The claims were written by a different wing (akasynth), grounded by its own
resolver, and never touched by this retriever. Published-literature synthesis
prose only — no patient text — so the gold file is tracked (Lane O).

Optional exact check (--skip-query-check to disable): re-runs the corpus query
through E-utilities, date-windowed exactly as fetch_pubmed.py windowed it
(window bounds from the corpus meta.json), and confirms every gold PMID is in
the returned set — i.e. the query alone would have fetched it. E-utilities
etiquette (COMMON RULES 4): at most 1 request / 2.5 s, tool=akathisia-research-program,
never an email address or API key, back-off on 429/5xx, responses cached under
a gitignored path so a re-run costs zero requests.

Usage:
    py jobs/lit_index/make_heldout_gold.py
    py jobs/lit_index/make_heldout_gold.py --skip-query-check

Writes jobs/lit_index/gold_heldout_v1.json (tracked) and
jobs/lit_index/gold_heldout_v1.queries.json (tracked), prints their sha256.
The script contains no timestamps and iterates deterministic sorted file
lists, so re-running it reproduces byte-identical output.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import io
import json
import re
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AKASYNTH_SHA = "2f9ee84915b3bf81069ee288621d4f5524cd8e3f"
AKAPATH_SHA = "a4a55206364df3bf0a8c610c1e9866a90814f116"
CORPUS_DIR = ROOT / "out" / "lit" / "pubmed-2026-09-18"
OUT_GOLD = ROOT / "jobs" / "lit_index" / "gold_heldout_v1.json"
OUT_QUERIES = ROOT / "jobs/lit_index/gold_heldout_v1.queries.json"
CACHE_DIR = CORPUS_DIR / "query-check-cache"  # gitignored (out/)

PMID_RE = re.compile(r"^PMID:(\d+)$")
TOKEN_RE = re.compile(r"[a-z0-9]+")
JACCARD_MAX = 0.6

# ---- read-only git access to the pinned sibling repos (COMMON RULES 1) ------

def git_bytes(repo: str, args: list[str]) -> bytes:
    p = subprocess.run(["git", "-C", str(ROOT.parent / repo), *args],
                       capture_output=True, timeout=120)
    if p.returncode != 0:
        raise SystemExit(f"git -C {repo} {' '.join(args)} failed:\n{p.stderr.decode(errors='replace')[:500]}")
    return p.stdout


def akasynth_model_paths() -> list[str]:
    """models/*.json and blind/models/*.json at the pinned sha, sorted."""
    out = git_bytes("akasynth", ["ls-tree", "--name-only", "-r", AKASYNTH_SHA,
                                 "--", "models", "blind/models"]).decode("utf-8")
    paths = sorted(p for p in out.splitlines() if p.endswith(".json"))
    if not paths:
        raise SystemExit("no model JSON files at the pinned akasynth sha")
    return paths


def akapath_pmids_at_pinned_sha() -> set[str]:
    """Every PMID akapath cites at a4a55206 — the same set fetch_pubmed.py's
    all_akapath_pmids() unions into the corpus, read from git history (no
    working-tree reads, nothing written into akapath)."""
    tar = git_bytes("akapath", ["archive", AKAPATH_SHA, "--", "pathways"])
    pmids: set[str] = set()
    n_files = 0
    with tarfile.open(fileobj=io.BytesIO(tar), mode="r:") as tf:
        for m in tf:
            if not re.fullmatch(r"pathways/[^/]+\.json", m.name):
                continue
            rec = json.loads(tf.extractfile(m).read().decode("utf-8"))
            n_files += 1
            for ev in rec.get("evidence") or []:
                for c in ev.get("citations") or []:
                    if isinstance(c, dict) and c.get("pmid"):
                        pmids.add(str(c["pmid"]))
    print(f"akapath@{AKAPATH_SHA[:9]}: {n_files} pathway files, {len(pmids)} distinct cited PMIDs (the union set)")
    return pmids


# ---- the corpus -------------------------------------------------------------

def load_corpus() -> tuple[dict[str, dict], dict]:
    meta = json.loads((CORPUS_DIR / "meta.json").read_text(encoding="utf-8"))
    corpus: dict[str, dict] = {}
    with (CORPUS_DIR / "corpus.jsonl").open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            corpus[str(r["pmid"])] = r
    return corpus, meta


def tokens(s: str) -> frozenset[str]:
    return frozenset(TOKEN_RE.findall(s.lower()))


def jaccard(a: frozenset[str], b: frozenset[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


# ---- optional exact check: would the query alone have fetched every gold PMID?

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
_last_call = 0.0


def esearch_ids(query: str, cache: Path) -> list[str]:
    """esearch the windowed query, returning every PMID; cached on disk."""
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    global _last_call
    params = {"db": "pubmed", "term": query, "retmax": "10000", "retmode": "xml",
              "tool": "akathisia-research-program"}
    data = urllib.parse.urlencode(params).encode()
    xml = None
    for attempt in range(1, 4):
        wait = 2.5 - (time.monotonic() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()
        try:
            with urllib.request.urlopen(urllib.request.Request(EUTILS + "esearch.fcgi", data=data),
                                        timeout=180) as resp:
                xml = resp.read()
            break
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            raise
    ids = [el.text for el in ET.fromstring(xml).iter("Id") if el.text]
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(ids), encoding="utf-8")
    return ids


def query_check(gold: list[dict], meta: dict) -> None:
    """Confirm every gold PMID is in the windowed query result (free, cached)."""
    query = meta["query"]
    windows = [(w["years"][0], w["years"][1]) for w in meta["date_windows"]]
    print(f"query check: re-running the corpus query over {len(windows)} date windows "
          f"(1 req / 2.5 s, cached under {CACHE_DIR.relative_to(ROOT)})")
    union: set[str] = set()
    for lo, hi in windows:
        ids = esearch_ids(f"({query}) AND ({lo}[dp] : {hi}[dp])",
                          CACHE_DIR / f"esearch_{lo}_{hi}.json")
        meta_n = next((w["count"] for w in meta["date_windows"] if w["years"] == [lo, hi]), None)
        drift = "" if meta_n is None or meta_n == len(ids) else f" (meta.json recorded {meta_n}; PubMed drift)"
        print(f"  window {lo}-{hi}: {len(ids)} ids{drift}")
        union.update(ids)
    missing = sorted({g["gold_pmid"] for g in gold} - union)
    if missing:
        raise SystemExit(f"QUERY CHECK FAILED: {len(missing)} gold PMID(s) the query does not return: {missing}")
    print(f"query check: OK — all {len({g['gold_pmid'] for g in gold})} gold PMIDs are in the query result set")


# ---- main -------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skip-query-check", action="store_true",
                    help="skip the E-utilities confirmation (4 cached requests)")
    args = ap.parse_args()

    paths = akasynth_model_paths()
    corpus, meta = load_corpus()
    union_set = akapath_pmids_at_pinned_sha()

    meta_akapath = int(meta.get("akapath_pmids", -1))
    if len(union_set) != meta_akapath:
        print(f"WARNING: akapath@{AKAPATH_SHA[:9]} PMID set has {len(union_set)} members but "
              f"meta.json says akapath_pmids={meta_akapath}. The gold definition does not depend on "
              f"the count (exclusion by membership), but log this as a brief correction.")
    else:
        print(f"union-set check: {len(union_set)} members == meta.json akapath_pmids ({meta_akapath})")

    rows: list[dict] = []
    seen_pairs: set[tuple[str, str]] = set()
    n_edges = n_pmid_edges = n_in_corpus = 0
    jaccard_drops: list[tuple[str, str, float]] = []
    by_arm: dict[str, int] = {}
    by_relation: dict[str, int] = {}
    for path in paths:
        doc = json.loads(git_bytes("akasynth", ["show", f"{AKASYNTH_SHA}:{path}"]).decode("utf-8"))
        arm = "blind" if path.startswith("blind/") else "main"
        stem = Path(path).stem
        for i, edge in enumerate(doc.get("edges") or []):
            n_edges += 1
            m = PMID_RE.match(str(edge.get("evidence_id", "")))
            if not m:
                continue
            n_pmid_edges += 1
            pmid = m.group(1)
            rec = corpus.get(pmid)
            if rec is None:
                continue
            n_in_corpus += 1
            if pmid in union_set:
                continue  # injected into the corpus by the akapath union — not unbiased gold
            claim = str(edge.get("claim", "")).strip()
            if not claim:
                continue
            if (claim, pmid) in seen_pairs:
                continue
            seen_pairs.add((claim, pmid))
            jac = jaccard(tokens(claim), tokens(str(rec.get("title", ""))))
            if jac > JACCARD_MAX:
                jaccard_drops.append((f"{arm}-{stem}#{i}", pmid, round(jac, 3)))
                continue
            rel = str(edge.get("relation", ""))
            rows.append({
                "id": f"{arm}-{stem}#{i}",
                "text": claim,
                "gold_pmid": pmid,
                "relation": rel,
                "arm": arm,
                "source": f"akasynth@{AKASYNTH_SHA[:9]}:{path}#{i}",
                "has_abstract": bool(str(rec.get("abstract", "")).strip()),
            })
            by_arm[arm] = by_arm.get(arm, 0) + 1
            by_relation[rel] = by_relation.get(rel, 0) + 1

    print(f"\nedges seen {n_edges}; with PMID {n_pmid_edges}; PMID in corpus {n_in_corpus}; "
          f"outside the akapath union & kept {len(rows)}")
    print(f"distinct gold PMIDs: {len({r['gold_pmid'] for r in rows})}")
    print(f"by arm: {by_arm}; by relation: {by_relation}")
    print(f"jaccard>{JACCARD_MAX} drops: {len(jaccard_drops)} {jaccard_drops if jaccard_drops else ''}")
    no_abs = sum(1 for r in rows if not r["has_abstract"])
    print(f"gold targets without an abstract in the corpus: {no_abs}")

    if args.skip_query_check:
        print("query check: SKIPPED (--skip-query-check)")
    else:
        query_check(rows, meta)

    OUT_GOLD.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_QUERIES.write_text(json.dumps([{"id": r["id"], "text": r["text"]} for r in rows],
                                      indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for p in (OUT_GOLD, OUT_QUERIES):
        print(f"wrote {p.relative_to(ROOT)}  sha256 {hashlib.sha256(p.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
