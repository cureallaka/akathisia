# Literature index memo — 20260919T133000Z_lit-index (backfill search)

*Written 2026-09-21, two days after the run. The run finished without a memo,
which AGENTS.md does not allow: "a job is not done when the compute finishes;
it is done when its memo exists and the decision it exists to inform has been
made or explicitly parked." This memo closes that gap. Nothing was re-run to
write it — every number below is recomputed offline from `record.json`, from
this run's `outputs/topk.json`, and from the merge log the consuming repo
wrote. No cloud job, no GPU, no LLM call, $0.*

- model: `Qwen/Qwen3-Embedding-0.6B` on L4; index
  `pubmed-2026-09-18_Qwen3-Embedding-0.6B` over 17,003 PubMed records; k=10
- queries: `akapath/runs/akagrid-backfill/claims.json`, 3,529 evidence claims
- cost: **$0.0075** (estimate $0.133); wall 43 s, container 31.3 s
- lane: O (open data) — claims are model-generated hypothesis prose, targets
  are PubMed abstracts. No pack, no egress sign-off.

## The question

Job 2's index was built and evaluated on 116 gold pairs. The evaluation
answered "can dense retrieval find the paper behind a claim *at all*", and it
said yes well enough to open a candidate lane. This run answers the operational
question that follows: **what does the lane actually produce when it is pointed
at akapath's real backlog** — the ~3.4k evidence claims that carry no PMID —
and is the volume and the score distribution such that a human can work
through it?

It does **not** answer whether the candidates are right. See "What this run did
not measure".

## What it produced

3,529 claims searched at k=10. Recomputed from this run's `outputs/topk.json`:
every query returned hits; rank-1 cosine ranges 0.429–0.9165, and 2,737 of the
3,529 have a rank-1 hit at cosine ≥ 0.60.

The consuming repo (akapath) then applied its own gates. Recomputed from
`akapath/runs/akagrid-backfill/merge-log.jsonl`, deduplicated by claim id (that
file contains the same pass twice — 7,058 rows for 3,529 claims, first half
byte-identical to the second):

| outcome | claims | rank-1 cosine |
|---|---:|---|
| `attached` — staged as a `backfilled` candidate | **1,571** | 0.6001 – 0.9165 |
| `below_bar` — eligible tier, score under the 0.60 floor | 414 | 0.4612 – 0.5996 |
| `below_floor` — tier not eligible for automated attachment | 1,544 | (no search result recorded) |
| **total** | **3,529** | |

Two facts about that table matter more than the headline:

- **Every one of the 1,544 `below_floor` claims is tier `mechanistic_inference`**,
  and the count is exact. That tier is refused wholesale, not on score, so 44%
  of the backlog was never a candidate for this lane at all. The backlog this
  lane can address is 1,985 claims, not 3,529.
- The 1,571 attachments point at only **773 distinct PMIDs** — a mean of 2.0
  citations per paper, with the ten most-used papers carrying 146 of the 1,571
  attachments (9.3%) and one (PMID 11779040) carrying 24. A small number of
  broad abstracts is being attached to many different claims. That is what a
  nearest-neighbour lane does when the corpus is thinner than the claim space,
  and it is the pattern most likely to produce plausible-but-wrong citations.
- 464 of the 1,571 attachments (29.5%) sit in the 0.60–0.65 band, just over the
  floor. Median 0.685, IQR 0.643–0.737.

## Cost

$0.0075 measured against a $0.133 estimate — 18× under. The estimate assumed a
cold start it did not pay (the index was already on the `akagrid-lit` volume
and the container warm-path applied). The cost model in `jobs/lit_index/` is
conservative on the re-search path by roughly that factor; the next re-search
should estimate from container-seconds actually observed here (31.3 s), not
from the cold-start constant. Total measured spend across all six akagrid run
records to date: **$0.1199**.

## What this run did not measure

**Candidate precision. This is the load-bearing omission.** The run measured
how many candidates the lane produces and at what cosine. It did not measure
what fraction of the 1,571 attached candidates is actually the paper that
supports the claim. Nothing in this repository establishes that fraction, and
the cosine score is not a substitute for it: job 2's own evaluation showed
recall@10 = 0.81 [0.57, 0.93] at n = 16 on a gold set in which **all 16 targets
had been injected into the corpus by construction**, so it is an upper bound
that does not transfer to these 1,571 (see
`runs/20260919T060225Z_lit-index/memo.md`, headline restated 2026-09-21, and
`jobs/lit_index/README.md`). The one directly relevant figure that exists —
recall@10 on the backfilled-tier gold targets the akathisia query returned on
its own, 0.39 [0.22, 0.57] — is the pessimistic end of the same evidence and is
below this job's own 0.5 threshold.

**Status of the sampled precision estimate.** The handoff for this pass names a
file that a sibling work package was to produce,
`akapath/runs/BACKFILL-PRECISION-2026-09-21.md`. **Checked 2026-09-21 21:23
local: that file does not exist.** This memo is therefore written without it,
and no precision number is cited here because none exists that this session
could verify. If it lands later, the citation belongs in this section, with its
sample size and its interval — and, if its adjudication was made by a language
model rather than a human reading the papers, that must be stated in the same
sentence as the number, because AGENTS.md rule 9 does not let a model's verdict
stand as a gate result.

Also not measured: recall on the backlog (how many of the 1,985 eligible claims
have a supporting paper in this corpus at all), and whether the 1,544
`below_floor` claims are unsupportable in principle or merely unsupported by
this corpus.

## Provenance note

`started_at_utc` on this record is exactly `2026-09-19T13:30:00Z`. It is
clock-derived — `lib.runrec.RunRecord.__init__` sets it from `utc_now()` and
`embed_index.py` passes no override — so the round value is a coincidence, not
a stamp. The `**fields` merge that follows in `__init__` would nevertheless
have let a future caller overwrite it silently. That hole was **closed on
2026-09-21**: `RunRecord.__init__`, `.update()` and `.finish()` now refuse a
caller-supplied `started_at_utc` or `ended_at_utc` outright, so a record's
timestamps are always this machine's clock reading and can be trusted as
evidence of when a run happened. No existing job passed such an override, so
no existing record is affected (see the ledger, T3.2).

## Decision — PARKED for the maintainer

This run does not carry a decision rule of its own; it executes the PROCEED
that job 2's memo produced. What it puts in front of the maintainer is whether the
1,571 staged candidates should stay staged, and under what conditions any of
them move.

Per AGENTS.md rule 9, no model fills this in. The checklist is blank.

- [ ] The 1,571 `backfilled` candidates stay `backfilled` and are never
      promoted without a human reading the paper (akapath's standing contract —
      confirm it is still the contract).
- [ ] A precision estimate is required before the candidates are used
      downstream — sample size, adjudication method, and who adjudicated.
- [ ] If the adjudication is done by a language model, it is recorded as a
      model verdict and does not count as a gate result (rule 9).
- [ ] The 1,544 `mechanistic_inference` claims refused at the tier floor are
      accepted as out of scope for this lane — or the floor is revisited.
- [ ] The concentration finding (773 papers for 1,571 claims; 9.3% of
      attachments on ten papers) is acceptable — or a per-paper cap is added
      before any further backfill.
- [ ] Re-search against a widened corpus (RLS / TD / Parkinson's adjacency, PMC
      OA full text) is authorized — or deferred.
- [ ] Maintainer sign-off, dated: ______________________
