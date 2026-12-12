# Literature index memo — 20260919T060225Z_lit-index

- model: `Qwen/Qwen3-Embedding-0.6B` on L4; index `pubmed-2026-09-18_Qwen3-Embedding-0.6B` over 17003 PubMed records; k=50
- cost: $0.1114 (estimate $0.201)

## Headline, restated 2026-09-21 (WP-6; recomputed offline, $0)

Dense retrieval put the true paper in the top 10 for **13 of 16** evaluable
verified claims — recall@10 = **0.81, Wilson 95% CI [0.57, 0.93], n = 16** —
against a title-matcher baseline of 0/16; **and all 16 of those gold targets are
PMIDs that the union with akapath's own citations injected into the corpus, so the
figure is inflated by construction and is an upper bound, not an expectation for
the 3,421 uncited claims.** Recall with the injected targets excluded cannot be
reported on this tier at all: n = 0. The backfilled tier is the only place the
split can be measured, and there recall@10 falls from 0.75 [0.64, 0.84] on the 73
injected targets to **0.39 [0.22, 0.57]** on the 26 the akathisia query returned on
its own — below this job's own 0.5 threshold. The 16 verified pairs also cover only
**10 distinct PMIDs** (one supplies 6 of them), so n = 16 overstates the
independent evidence and the interval above is itself optimistic.

Reproduce: `py jobs/lit_index/recall_intervals.py runs/20260919T060225Z_lit-index
--corpus out/lit/pubmed-2026-09-18`. The tables below are the original generated
output, unchanged.

## Recall of the true PMID among the top-k (denominator: indexed pairs)

| tier | pairs | indexed | R@1 | R@5 | R@8 | R@10 | R@20 | R@50 | MRR | not in top-k |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| verified | 17 | 16 | 0.5 | 0.688 | 0.75 | 0.812 | 0.875 | 0.875 | 0.605 | 2 |
| backfilled | 99 | 99 | 0.414 | 0.626 | 0.636 | 0.657 | 0.707 | 0.747 | 0.501 | 25 |

Baseline: akapath cite-recall-control (title matcher), n=16: R@8 = 0.000, R@20 = 0.062.

## Per-claim ranks (verified tier)

| pathway | entry | rank |
|---|---:|---:|
| cns-penetrant-h1-antagonism | 1 | 1 |
| enteric-microbial-xenobiotic-metabolism | 0 | 1 |
| evening-melanopsin-light-avoidance | 0 | 1 |
| lc-striatal-adaptive-gain-explore-exploit | 0 | 1 |
| microbial-gaba-central-tone | 0 | 1 |
| microbial-gaba-central-tone | 3 | 1 |
| scfa-ffar2-ffar3-signalling | 2 | 1 |
| complement-mediated-synaptic-pruning | 4 | 1 |
| histamine-precursor-supplementation | 1 | 2 |
| locus-coeruleus-histaminergic-drive-suppression | 0 | 2 |
| h3-receptor-inverse-agonism | 0 | 3 |
| multi-arm-affinity-ranked-unmasking-sequence | 1 | 7 |
| evening-melanopsin-light-avoidance | 0 | 9 |
| abrupt-serotonergic-cessation-guard-rail | 0 | 11 |
| h3-receptor-activation | 1 | — |
| striatal-histamine-h2-cassette-lever | 6 | — |
| complement-mediated-synaptic-pruning | 4 | unindexed |

## Decision

recall@10 (verified, indexed) = 0.812 — Wilson 95% CI [0.57, 0.93], n = 16, every
gold target injected by construction — vs threshold 0.5 → **PROCEED**

The interval's lower bound clears 0.5 by 0.07, and the construction inflation
pushes the true value down, not up. PROCEED therefore stands only in the sense it
was written: candidates enter akapath as `backfilled`, never `verified`. It is not
evidence that four claims in five get the right paper.

- PROCEED means: wire `search` into akapath's citation backfill as a *candidate* source. Candidates
  enter as `backfilled`, never `verified` — promotion stays a human read of the paper (akapath contract).
- STOP means: dense retrieval over this corpus does not find the paper behind a claim either; the
  bottleneck is claim phrasing or corpus coverage, and the next experiment must change one of those.
