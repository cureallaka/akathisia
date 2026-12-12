"""Stratified top-up sample of akagrid backfill candidates for the threshold curve.

Seeded (20260924). Excludes the 40 kit items. Allocation per cosine stratum is fixed
here before any review. Items carry claim, pathway one-liner, PMID, title, year,
publication types and abstract (from akagrid's local PubMed corpus); no scores or
earlier verdicts.
"""
import json
import random
from pathlib import Path

AKAPATH = Path(r"<work>\akapath")
CORPUS = Path(r"<work>\akagrid\out\lit\pubmed-2026-09-18\corpus.jsonl")
OUT = Path(__file__).resolve().parent  
STRATA = [(0.60, 0.64, 19), (0.64, 0.68, 15), (0.68, 0.72, 23), (0.72, 0.76, 28), (0.76, 0.80, 31), (0.80, 1.01, 30)]

kit = {x["id"] for x in json.load(open(AKAPATH / "runs/backfill-precision-sample.json", encoding="utf-8"))["items"]}
cands = []
for p in sorted((AKAPATH / "pathways").glob("*.json")):
    rec = json.loads(p.read_text(encoding="utf-8"))
    for i, e in enumerate(rec.get("evidence") or []):
        for c in e.get("citations") or []:
            v = c.get("verification") or {}
            if v.get("state") == "backfilled" and isinstance(v.get("cosine"), (int, float)):
                cid = f"{rec['slug']}#{i}"
                if cid not in kit:
                    cands.append({"id": cid, "cosine": v["cosine"], "pmid": str(c.get("pmid")),
                                  "claim": e.get("claim", ""), "pathway": rec.get("one_line", ""),
                                  "claimed_tier": e.get("tier", "")})
corpus = {}
with open(CORPUS, encoding="utf-8") as f:
    for line in f:
        d = json.loads(line)
        corpus[str(d["pmid"])] = d

rng = random.Random(20260924)
picked = []
for lo, hi, n in STRATA:
    pool = sorted([c for c in cands if lo <= c["cosine"] < hi], key=lambda c: c["id"])
    picked += rng.sample(pool, n)
rng.shuffle(picked)  # reviewers must not see items ordered by score

items, missing = [], 0
for c in picked:
    d = corpus.get(c["pmid"])
    if d is None:
        missing += 1
    items.append({
        "id": c["id"], "kind": "backfill", "pathway": c["pathway"], "claimed_tier": c["claimed_tier"],
        "claim_or_context": c["claim"], "pmid": c["pmid"],
        "paper": f"PMID {c['pmid']} ({(d or {}).get('year', '?')}): {(d or {}).get('title', '(title not in local corpus)')}"
                 + (f" [{'; '.join(d.get('pubtypes') or [])}]" if d else ""),
        "abstract": (d or {}).get("abstract") or "(no abstract available)",
    })
half = len(items) // 2
for name, part in (("ext-1", items[:half]), ("ext-2", items[half:])):
    json.dump({"items": part}, open(OUT / f"akapath-{name}-items.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
# cosine key kept apart from reviewer inputs
json.dump({c["id"]: c["cosine"] for c in picked}, open(OUT / "akapath-ext-cosines.json", "w", encoding="utf-8"), indent=1)
print(f"candidates available: {len(cands)} | picked {len(picked)} | not in corpus: {missing} | "
      f"no abstract: {sum(1 for i in items if i['abstract'] == '(no abstract available)')} | halves {half}/{len(items) - half}")
