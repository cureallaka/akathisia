# Job 2 — literature retrieval index (Lane O)

**Question.** Does dense retrieval over the akathisia PubMed slice find the
paper behind a mechanistic claim, where the title matcher akapath tried did
not? If yes, akapath's ~3,400 uncited evidence claims get a candidate source
each — and akasynth gets a search surface over the same index.

Zero egress risk: every input is open data (PubMed abstracts) or
model-generated hypothesis prose (akapath's pathway records). No pack, no
egress sign-off, no maintainer decision blocks this job. It is the first thing to
run once a Modal token exists, and the cheapest.

## The gap it addresses (measured in akapath, 2026-08/09)

- 3,536 citations across 1,223 pathways: **3,421 `no_pmid`**, 99 `backfilled`
  by title containment, **16 `verified`**.
- Only 106/1,223 pathways carried any resolvable citation into the swarm's
  Pass B; grounding ran on those alone (`swarm/RUN-REPORT-2026-09-18.md`).
- The title-oriented PubMed matcher was measured useless on prose claims:
  **recall 0/16 at k=8, 1/16 at k=20** (`akapath/runs/cite-recall-control-results.json`).
  akapath's honest response was OpenEvidence, one ask per pathway (`cite-oe`).

A claim is prose; a title is not. Embedding abstracts and claims in the same
space is the fix. (The 16 verified pairs proved inflated as a test set — all
injected by the union — so the decision now rests on unbiased akasynth gold.)

## Method (three steps, two of them local and free)

1. **`fetch_pubmed.py`** (local, stdlib): E-utilities esearch on the
   akathisia query below, unioned with every PMID akapath cites, efetch in
   pages of 200 through the History server, parse to `corpus.jsonl` (pmid,
   title, abstract, year, journal, MeSH, publication types). PubMed refuses
   `retstart` ≥ 10,000 even via History (measured), so a query with more hits
   is bisected into publication-date windows under that ceiling; larger
   pages get cut off mid-stream by NCBI, so 200 is the page size and
   truncated reads retry. Harvests `gold.json`: the 17 verified claim→PMID
   pairs (tier `verified`) plus the 99 `backfilled` ones as a weaker tier.
   Writes `meta.json`. A gold paper is in the index whenever PubMed still
   serves it; the evaluator reports any that are not as `unindexed` and
   leaves them out of the recall denominator.

   Default query: `akathisia[tiab] OR akathisia[mh] OR "drug-induced movement disorder*"[tiab] OR "extrapyramidal side effect*"[tiab] OR "restless legs"[tiab]`

2. **`embed_index.py`** (Modal, L4, $0.80/h): `Qwen/Qwen3-Embedding-0.6B`
   (Apache-2.0, 1024-d, 32k context) via sentence-transformers 5.2.3, fp16,
   normalized; documents are `title + abstract`, queries carry the task
   instruction the model card recommends. The index (float16 matrix + PMID
   list) is saved on the `akagrid-lit` volume. `search` returns top-k PMIDs
   with cosine scores for the gold claims and any extra queries. Record
   written before launch; measured cost after.

3. **`eval_recall.py`** (local, stdlib): recall@{1,5,8,10,20,50} and MRR per
   tier, per-claim ranks, `scores.json` + `memo.md`, decision line.

```
py jobs/lit_index/fetch_pubmed.py --out out/lit/pubmed-2026-09-18
py -m modal run jobs/lit_index/embed_index.py --corpus out/lit/pubmed-2026-09-18/corpus.jsonl --gold out/lit/pubmed-2026-09-18/gold.json
py jobs/lit_index/eval_recall.py runs/<stamp>_lit-index
```

## Cost model

- L4 at $0.80/h; cold start ~240 s (torch import + 1.2 GB weights), then
  ~40 abstracts/s conservatively. A 30k-record corpus: **≈ $0.30**. Re-search
  against a built index: cents.

## Decision rule — what result stops the line

- **recall@10 ≥ 0.5 on the tier under test → PROCEED**: wire `search` into
  akapath's citation backfill as a *candidate* source. Candidates enter
  akapath as `backfilled` — never `verified`; promotion stays a human read of
  the actual paper (akapath's contract, unchanged). **Below 0.5 → STOP**:
  dense retrieval does not find the paper behind a claim either, and the next
  experiment changes claim phrasing or corpus, as a new job — not a retune of
  this one.
- Tier under test 2026-09-19 (verified pairs): 0.81 [0.57, 0.93] (13/16) — an
  upper bound only; all 16 evaluable targets were injected by the corpus
  union (query-slice n = 0; backfilled split 0.75 injected vs 0.39 organic).
  Small n, optimistic interval.
- Tier under test 2026-09-23, pre-registered before its search
  (`runs/20260923T235123Z_lit-index-heldout/record.json`): unbiased gold the
  retriever was never built around — `gold_heldout_v1.json`, 246 claim→PMID
  pairs over 76 PMIDs from `akasynth@2f9ee84915b3` model edges
  (`make_heldout_gold.py`), all outside akapath@a4a55206's union set, zero
  title leakage (Jaccard > 0.6), all confirmed inside the windowed corpus
  query result. Primary = recall@10 per distinct PMID (first claim per PMID
  in file order), Wilson 95% CI. **0.842 [0.74, 0.91] (64/76) → PROCEED**, the
  CI's lower bound clearing the threshold; per-claim 0.724 (178/246);
  contradicts 0.871 / supports 0.621; the load-bearing failure mode is
  abstract availability: 0.863 with abstracts (205 targets) vs 0.024 on
  title-only records (41 targets). Detail: `runs/20260923T235123Z_lit-index-heldout/memo.md`.

## Limitations, stated up front

- Coverage: the corpus is the akathisia slice plus akapath's own PMIDs. A
  claim whose true support sits in, say, the RLS or Parkinson's literature is
  findable only if the query pulled it in. Widen the query deliberately, in a
  new run.
- The 16 verified pairs are the pairs the title matcher *could* verify, so
  they skew toward claims phrased close to a title. Expect the real-world
  recall on the 3,421 uncited claims to be lower than the memo's number.
- **The 2026-09-19 gold set is inflated by construction** (measured offline
  2026-09-21, $0): every verified target was injected by the corpus union,
  and on the backfilled tier the injected/organic split was 0.75 vs 0.39
  with non-overlapping R@1 intervals. The 2026-09-23 held-out gold
  (`gold_heldout_v1.json`, query-slice-only targets) removes that bias; its
  numbers supersede the ones above.

## Status

- `fetch_pubmed.py`: run 2026-09-18 → `out/lit/pubmed-2026-09-18/`
  (gitignored): 17,003 records across four date windows (14,091 with
  abstracts, 28.9 MB), 116 gold pairs (17 verified, 99 backfilled), one gold
  PMID (34912127) no longer served by PubMed and recorded as such. 118 s.
- **Run 2026-09-19, `runs/20260919T060225Z_lit-index` — PROCEED, superseded
  by the held-out run below.** Index `pubmed-2026-09-18_Qwen3-Embedding-0.6B`
  (17,003 × 1024, float16) on the `akagrid-lit` volume; embedding 419 s on an
  L4 (40.6 docs/s, matching the cost model), search 26 s; cost **$0.11**
  against a $0.20 estimate.

  | tier | pairs | indexed | R@1 | R@5 | R@10 (Wilson 95%) | R@20 | MRR |
  |---|---:|---:|---:|---:|---|---:|---:|
  | verified | 17 | 16 | 0.50 | 0.69 | **0.81 [0.57, 0.93]** (13/16) | 0.88 | 0.61 |
  | backfilled | 99 | 99 | 0.41 | 0.63 | 0.66 [0.56, 0.74] (65/99) | 0.71 | 0.50 |

  **The verified number is inflated by construction and is an upper bound**
  (see Limitations): all 16 evaluable verified targets entered the corpus
  only through the union, and the 16 pairs cover just 10 distinct PMIDs.
  Recomputed offline 2026-09-21, $0: `py jobs/lit_index/recall_intervals.py
  runs/20260919T060225Z_lit-index --corpus out/lit/pubmed-2026-09-18`.

  Baseline (title matcher): R@8 0/16, R@20 1/16. Two verified claims rank
  their paper outside the top 50 (`h3-receptor-activation` #1,
  `striatal-histamine-h2-cassette-lever` #6). Gold PMID 34912127 is no longer
  served by PubMed and is excluded as `unindexed`.
- A first attempt (`runs/20260919T034619Z_lit-index`) failed at container
  import and spent nothing; its post-mortem is in the record.
- **Run 2026-09-23, `runs/20260923T235123Z_lit-index-heldout` — PROCEED on
  unbiased gold** (search-only, $0.0057, pre-registered before the search;
  numbers in Decision rule above; `eval_recall.py --gold` scores it).
- **Next (in akapath, not here):** call `search` for each uncited evidence
  claim (`embed_index.py --search-index pubmed-2026-09-18_Qwen3-Embedding-0.6B --queries <claims.json>`,
  cents per run) and feed the top-k into `cite-backfill`'s candidate lane as
  `backfilled`; promotion stays a human read. The staged 1,571 candidates'
  precision is unmeasured; once a human fills akapath's adjudication kit,
  `threshold_curve.py` here yields the precision-vs-cosine curve.
