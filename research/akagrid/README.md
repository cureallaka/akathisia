# akagrid

The **compute wing** for the akathisia project: outsourced GPU/CPU work —
self-hosted model inference, literature retrieval at scale, heavy analysis
passes — run on cloud hardware the agent drives directly, under strict
data-egress and budget rules.

> **Wing, not core.** Like `akapath` and `akasynth`: an independent repo that
> benefits cureallaka without touching its pipeline. Nothing here ships public
> artifacts; outputs return to cureallaka and pass *its* gates there.

---

## Why this wing exists (re-scoped by maintainer directive, 2026-09-19)

The original framing over-indexed on extraction. Extraction is DONE — working
set v2, 11,795 users at prompt v0.6.0, completed 2026-08-27, extractor arm
confirmed as `z-ai/glm-5.3-flash` — and every LLM-shaped need is already served
by the existing OpenRouter key. **GPU compute in this wing is for non-LLM
purposes only** (AGENTS.md rule 10). What outsourced compute is for now:

| what compute is needed for | what the wing does | job / status |
|---|---|---|
| **Citation grounding in akapath.** 3,421 of 3,536 evidence citations have no PMID; only 106/1,223 pathways carried a resolvable citation into the Discovery Lab's grounding pass; the title matcher measured 0/16 recall. | Dense retrieval over the akathisia PubMed slice: index built once (17,003 abstracts on the `akagrid-lit` volume), claims searched for cents. Open data, zero egress. | **2 — `jobs/lit_index/` — ran; PROCEED re-decided 2026-09-23 on unbiased gold: recall@10 = 0.842 [0.74, 0.91] per distinct PMID, n = 76 (per-claim 0.724, n = 246) — the earlier 0.81 [0.57, 0.93] at n=16 was inflated by construction (all 16 targets injected; see the retrieval line below); backfill landed** |
| **Corpus coverage for that index** — RLS, tardive dyskinesia and Parkinson's-adjacent literature the first query missed; PMC open-access full text where abstracts are thin. | Wider query windows and OA sections fetched locally, embedded for cents. | next lit pass, spec'd |
| **Trajectory / sequence mining over structured profile anchors** (PROJECT_PLAN target 2): recovery-trajectory clustering, temporal ordering of med→outcome anchors, gate-threshold sweeps — deterministic, descriptive, no text egress, no model training. | Mostly local CPU; cloud CPU/GPU only when it outgrows this machine. | spec'd, not built |

What it explicitly is **not**: a way to redo extraction (closed — maintainer
directive 2026-09-19), any LLM-shaped work (OpenRouter's job), a way to send
patient text to a new third party quietly (`docs/DATA_EGRESS.md`), a training
pipeline (LESSONS §1), or an end run around cureallaka's gates.

## The platform decision (`docs/PLATFORMS.md` has the matrix and the corrections)

| Role | Platform | Why |
|---|---|---|
| **Primary** | [Modal](https://modal.com/pricing) | Jobs are plain Python driven from this machine; per-second GPUs (T4 $0.59/h → L40S $1.95/h → H100 $3.95/h, verified 2026-09-18); **$30/month free compute** and 1 TiB free volume storage on the Starter plan. No browser, no notebook, no session cap. Everything queued today fits in the free tier. |
| Reserve | [Verda](https://verda.com/pricing) (ex-DataCrunch) | Agent-drivable CLI (`--agent`, JSON output, env-var auth — verified). Spot prices are 2–3× under Modal on the same silicon (A100-80GB $0.87/h spot), on-demand only ~1.3×. Instance-shaped, so it earns its ops cost only for multi-day campaigns. Not activated. |
| Free lane | Kaggle | ~30 free GPU-hours/week, headless push. Open data only. |
| **Rejected** | Colab / DeepNote | No agent-facing control plane on consumer Colab; DeepNote's API is notebook management, not batch orchestration. Both are human-in-the-loop surfaces; forcing them buys fragility for no capability. |

   the Lane-P-to-Modal proposal was declined with the stopped benchmark).

## Job queue

| # | Job | Lane | Status | Est. cost | Gate |
|---|---|---|---|---|---|
| 0 | Smoke test — `tools/modal_smoke.py` | — | **passed 2026-09-19** (T4, 4.5 s cold start) | $0.0008 measured | — |
| 2 | Literature retrieval index — `jobs/lit_index/` | O (open data) | **ran 2026-09-19; PROCEED re-decided 2026-09-23 on unbiased gold**: recall@10 = **0.842** (Wilson 95% CI [0.74, 0.91], 64/76 distinct PMIDs; per-claim 0.724, 178/246) vs the original 0.81 (13/16, [0.57, 0.93]) whose gold targets were all injected into the corpus by construction — the held-out run, pre-registered before its search, replaces that figure (`runs/20260923T235123Z_lit-index-heldout/memo.md`); wired into akapath's citation backfill | $0.11 + $0.006 measured | — |
| — | akapath backfill pass — search the index for the ~3.4k uncited claims, stage candidates as `backfilled` | O | **ran 2026-09-19** (`runs/20260919T133000Z_lit-index`): 3,529 claim queries at k=10, 43 s; 1,571 candidates staged in akapath at cosine ≥ 0.60, rank 1. Candidate **precision is unmeasured** — memo written 2026-09-21, decision parked | $0.0075 measured | — |
| — | Literature index expansion — wider query (RLS, TD, Parkinson's adjacency), PMC OA full text | O | spec'd | cents | backfill pass read |
| — | Trajectory / sequence mining over structured profile anchors (PROJECT_PLAN target 2) | P (derived) | spec'd | — | no text egress; no GPU until it outgrows this machine |
| ~~1~~ | ~~Extraction fidelity benchmark~~ — **STOPPED by maintainer directive 2026-09-19**, record only (`jobs/extraction_scale/`). Never launched, $0 spent. | — | closed | — | — |

Every job: dry run → estimate against `AKAGRID_MAX_JOB_USD` (default $5) →
run record written before launch → measured cost after → memo → maintainer
decision. `AGENTS.md` is the contract.

## What this wing has produced (updated 2026-09-28)

One embedding index (17,003 PubMed abstracts on the `akagrid-lit` volume); two searches against
it — 116 gold queries, then 3,529 backfill claims staging 1,571 candidates into akapath as
`backfilled` (precision unmeasured; `jobs/lit_index/threshold_curve.py` turns a filled human
adjudication kit into the precision-vs-cosine curve); and the held-out evaluation
(2026-09-23, pre-registered before its search): recall@10 = **0.842 [0.74, 0.91]** per distinct
PMID on unbiased gold (n = 76; per-claim 0.724, n = 246) → **PROCEED** on the job's own rule —
replacing the construction-inflated 0.81 [0.57, 0.93] at n = 16
(`runs/20260923T235123Z_lit-index-heldout/memo.md`). <!--spend-->Measured spend: **$0.2557**, 15 records (`runs/*/record.json`).<!--/spend-->
The ~70-line argument this replaced is git history (5cdd8d8): contracts
pay only while the jobs they gate keep coming — if the lit lane is the last job, wind down.
- 2026-09-18 verification pass — smoke torch fix; residue scan → structural block scan (`docs/DATA_EGRESS.md`); benchmark-spec bugs (stopped record); Verda prices (`docs/PLATFORMS.md`).
- 2026-09-19 maintainer directive — extraction closed (`AGENTS.md` rule 10; benchmark stopped, $0; Lane-P-to-Modal declined, `docs/DATA_EGRESS.md`).
- 2026-09-28 (HANDOFF-2026-09-25) — `jobs/lbd_persistent/`: persistence corpus, its index and held-out check, and an A–B–C MeSH pass (memos in `runs/20260928T061221Z_lbd-persistent/` and `runs/20260928T062140Z_lit-index-heldout-persistence/`); `jobs/geo_withdrawal/` (memo in `runs/20260928T061554Z_geo-withdrawal/`); `EXPORT.json` is the surface for other wings.

## Layout

```
AGENTS.md              operating contract (read first)
docs/DATA_EGRESS.md    what may leave this machine, in what form, to where — non-negotiable
docs/PLATFORMS.md      platform matrix, verified prices, the Colab/DeepNote verdict
lib/runrec.py          budget gate, run records, verified Modal prices, sibling-repo paths
lib/pack.py            pack reader
tools/modal_smoke.py   first paid job; --check needs no cloud
tools/pack_profiles.py Lane-P packer: structural BLOCK scan, content REPORT scan, --verify
jobs/extraction_scale/ job 1: benchmark + local scoring against cureallaka's own metrics
jobs/lit_index/        job 2: PubMed fetch (local) → embed + search (Modal) → recall eval (local)
runs/                  run records (tracked) and outputs (ignored) — cost ledger lives here
out/                   packs and corpora, gitignored
```


