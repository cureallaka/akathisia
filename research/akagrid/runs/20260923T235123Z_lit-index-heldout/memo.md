# Held-out evaluation memo — 20260923T235123Z_lit-index-heldout

- model: `Qwen/Qwen3-Embedding-0.6B` on L4; index `pubmed-2026-09-18_Qwen3-Embedding-0.6B` (17003 docs); k=50
- cost: $0.0 own (search measured $0.0057 in runs\20260923T235219Z_lit-index); gold `jobs/lit_index/gold_heldout_v1.json` sha256 4beee783282a…, 246 claims / 76 PMIDs

## Numbers

| metric | value | Wilson 95% CI | successes/n |
|---|---:|---|---:|
| **primary: recall@10 per distinct PMID** | **0.842** | [0.74, 0.91] | 64/76 |
| per-claim recall@10 (all rows) | 0.724 | [0.66, 0.78] | 178/246 |
| per-claim recall@1 / @5 / @20 | 0.467 / 0.65 / 0.76 | — | n=246 |
| per-claim recall@10, arm=blind | 0.669 | [0.60, 0.73] | 117/175 |
| per-claim recall@10, arm=main | 0.859 | [0.76, 0.92] | 61/71 |
| per-claim recall@10, relation=contradicts | 0.871 | [0.79, 0.92] | 88/101 |
| per-claim recall@10, relation=supports | 0.621 | [0.54, 0.70] | 90/145 |

Ranks (per claim): 1: 115, 2-5: 45, 6-10: 18, 11-20: 9, 21-50: 14, not in top-50: 45.
Full per-claim and per-PMID rank tables: `scores.json` (`per_claim_rows`, `primary_rows`).

## Decision (pre-registered in record.json before the search)

primary recall@10 (per distinct PMID) = 0.842 Wilson 95% CI [0.74, 0.91], n = 76 — vs threshold 0.5 → **PROCEED**

## Caveats

- The gold claims are literature-synthesis prose written by a different wing (akasynth), grounded
  by its own resolver; they are homogeneous in style, unlike akapath's mixed-provenance backlog.
- 101 of the claims are *contradicts* claims; the search
  task instruction asks for abstracts that support, test, or contradict a claim, so refuting
  papers are in-scope targets. Measured: contradicts claims landed BETTER than supports ones
  (the opposite of the anticipated difficulty ordering); the split is reported, not explained.
- Abstract availability is the load-bearing split. Where the corpus record has an abstract the
  retriever works (R@10 177/205 = 0.863); on title-only records it
  almost never does (1/41 = 0.024). The primary metric on the
  76 units splits the same way; 41 of the 246 targets are title-only corpus records.
- Blind-arm claims are restricted to pre-2011 papers by design. Its gap versus the main arm is
  its 40 title-only targets; with abstracts the arms are close.
- 0 gold targets were unindexed and excluded from every denominator.

## Maintainer checklist (rule 9 — blank until a human fills it)

- [ ] Accept the pre-registered decision rule as applied (point estimate vs 0.5, CI beside it).
- [ ] Given the verdict: keep, re-threshold or purge akapath's 1,571 backfilled candidates.
- [ ] Whether the blind-arm (pre-2011) result warrants a widened corpus before any re-search.
- [ ] Maintainer sign-off, dated: ______________________
