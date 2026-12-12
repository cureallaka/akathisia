# **STOPPED by maintainer directive, 2026-09-19 — do not run.**

> Extraction is DONE (working set v2, 11,795 users, prompt v0.6.0, 2026-08-27,
> extractor arm confirmed as `z-ai/glm-5.3-flash`). Re-benchmarking it is
> re-litigating a closed question. All LLM-shaped work goes through the
> existing OpenRouter key; GPU compute in this wing is for **non-LLM purposes
> only** (AGENTS.md rule 10). This directory is kept as the record of the
> decision, not as a plan. The `out/packs/bench-v060` pack was deleted with it.
> The benchmark never launched; nothing was spent on it.

---

# Job 1 — extraction fidelity and throughput benchmark

*(Everything below this line is the preserved spec of the stopped job.)*

**Question.** Can an open-weight model, self-hosted in our own container on
Modal, reproduce this project's profile extraction (prompt v0.6.0, doc format
v2) on the validation users well enough to become an extraction lane of its
own — and what does it cost and how fast is it?

This is a decision job: its output is `runs/<stamp>_extract-bench/memo.md`,
not a pipeline. It either opens a self-hosted lane or closes the approach with
numbers attached.

## Why the question changed (read before running)

The first draft framed this as "cheaper than the OpenRouter path". That
premise is stale on both counts:

- **Bulk extraction is done.** The working set v2 — all 11,795 users at
  prompt v0.6.0 — completed 2026-08-27 (`OX_WORKING_SET.md`,
  `phenotype_classifier/README.md`). There is no corpus-scale pass waiting
  on throughput.
- **The batch extractor was nearly free.** The working set was produced by a
  stealth model (Ox Alpha, later revealed as Z.AI GLM-series) at $0/$0, then
  `z-ai/glm-5.3-flash` at $0.075/M input tokens. A self-hosted model cannot
  win on dollars against that, and the memo must not pretend otherwise.

What a self-hosted lane *can* offer, and what this benchmark measures:

1. **Reproducibility.** The pinned verification model (`claude-opus-5`)
   rejects sampling parameters, so runs are not bit-reproducible
   (`CALIBRATION.md`); the free stealth model was unversionable by
   construction. Pinned open weights + temperature 0 + seed = the same profile
   every time, which is what constraint 6 wants and neither current arm gives.
2. **Retention.** Patient text served inside our container never enters a
   model provider's retention pipeline. Modal is still a third party
   (`docs/DATA_EGRESS.md`), but a narrower one.
3. **Verification-cost triage.** Signal promotion re-extracts a signal's
   users with Opus 5 at ~$50–100 per major signal (`OX_WORKING_SET.md`). A
   faithful cheap arm that flags where the working-set profile and a second
   extractor disagree would let those dollars go to the users who need them.
4. **Throughput and cost per profile**, honestly, for any future re-extraction
   (a v0.7 prompt would re-walk the corpus).

## What "the same extraction" means here

Nothing in this job re-implements cureallaka's extraction. `bench_extract.py`
imports `pipeline/extract/run_calibration.py` and uses:

- `load_system_prompt()` — the system prompt is everything after the
  `## SYSTEM PROMPT` marker, byte for byte, sha256 in the record. (The first
  draft hashed and sent the whole file, changelog and runner contract
  included — a different prompt.)
- the user message is the step-0 file **verbatim** (the pack stores the file
  bytes; `tools/pack_profiles.py`), exactly as the runner sends it;
- `parse_profile()` — the two sanctioned mechanical repairs (fence strip,
  trailing-comma strip), counted;
- `resolve_int_refs()` and the identity-field overwrite, mirroring
  `extract_one()`;
- `diff_user()` — the project's own agreement metrics (entity match on keys,
  disagreement on load-bearing fields, cross-field placements);
- `privacy_prescan()` and `verbatim_overlap()` over the benchmark's outputs;
- `load_profiles.SCHEMA_KEYS` for the key allowlist.

The model's own chat template is applied (system + user turns), thinking is
disabled explicitly, and there is **no guided decoding**: the runner doesn't
constrain output, so neither does the benchmark. A guided-JSON arm would be a
second experiment with its own record, not a silent upgrade.

## Reference set

The users are the two v0.6.0 validation sets, not "the first 100 by
filename":

- `data/processed/validation_v060_fb/calibration_set.json` — 24 candidates
  (21 core + run-6 finding users), Facebook
- `data/processed/validation_v060_rd/calibration_set.json` — 12 candidates
  (10 core), Reddit

filtered to ≤40 items (prompt v0.6.0's stated scope; the chunk→merge pass for
larger users is a separate prompt, `EXTRACTION.md` §8). Packed with:

```
py tools/pack_profiles.py --set <fb set> --set <rd set> --max-items 40 --pack --out out/packs/bench-v060
```

Reference profiles for each user, labelled by source and arm:
`validation_v060_*/profiles_calibration/<hash>.stealth_ox-alpha.json`
(the v0.6.0 anchor-validation arm), `…z-ai_glm-5.3-flash.json` where it exists,
and the working-set profile under `data/processed[/reddit]/profiles_calibration/`.
None is ground truth (CALIBRATION.md retired inter-model agreement as a gate);
they are the spread two strong models already show on these users, and the
memo reads the benchmark's numbers against that spread.

## Model and GPU fit (Modal prices verified 2026-09-18)

| model (HF id) | weights | Modal GPU | $/h | note |
|---|---|---|---|---|
| `Qwen/Qwen3-30B-A3B-Instruct-2507-FP8` (**default**) | ~31 GB | L40S 48 GB | 1.95 | MoE, 3B active: fast; instruct-only, no thinking mode; 262k native context; Apache-2.0; FP8 needs Ada/Hopper (L40S ok) |
| `Qwen/Qwen3-30B-A3B-Instruct-2507` (bf16) | ~61 GB | A100-80GB / H100 | 2.50 / 3.95 | same model unquantized — the arm to run if FP8 shows any quality gap |
| `Qwen/Qwen3-32B` (dense, hybrid) | ~65 GB bf16 | H100 | 3.95 | `enable_thinking=False` is essential; slower per token than the MoE |
| `openai/gpt-oss-120b` (MXFP4) | ~63 GB | H100 | 3.95 | reasoning model with an effort dial; different extraction behaviour — a separate arm, verify the vLLM recipe first |

Context: the system prompt is ~7.3k tokens; docs at ≤40 items are mostly under
10k. `AKAGRID_BENCH_MAX_MODEL_LEN` defaults to 65,536; a doc whose prompt +
16,000 output tokens would exceed it is **skipped and counted**, never
truncated. Prefix caching makes the shared system prompt nearly free across
the batch.

## Method

1. Pack (above). Dry-run first; the packer's structural scan must be clean.
2. `py jobs/extraction_scale/bench_extract.py --estimate --pack out/packs/bench-v060`
   — prints the pre-launch estimate against `AKAGRID_MAX_JOB_USD`.
3. `py -m modal run jobs/extraction_scale/bench_extract.py --pack out/packs/bench-v060`
   — writes the record before launch, runs one container, writes raw rows,
   parses with the runner's repairs, writes profiles under `outputs/`.
4. `py jobs/extraction_scale/bench_extract.py --score runs/<stamp>_extract-bench`
   — local, $0: agreement vs every reference arm found, privacy pre-scans,
   throughput and cost, `scores.json` + `memo.md`.
5. The maintainer (or the standing gate reviewer — a frontier model that is not an
   extraction arm, constraint 12) reads a sample of the profiles against
   source and fills in the memo's checklist.

## Cost model (constants in `bench_extract.py`, to be replaced by run 1's actuals)

- cold start: ~420 s (31 GB weight download + vLLM load), ~150 s once the
  weights sit on the `akagrid-hf-cache` volume;
- 10 s per doc serial (deliberately pessimistic — batching should do far
  better); margin ×1.25;
- 25 docs on L40S: **≈ $0.45** estimated; the free tier absorbs it.
- Full-corpus projection in the memo = measured $/doc × 11,795, with the
  caveat that model load amortizes over larger batches.

## Decision rule — what result stops the line

- **Schema-valid rate below the working-set extractor's on these users, or
  any truncation at 16k tokens** → STOP. Cheap and fast does not buy back
  parse failures.
- **Entity match or load-bearing field disagreement clearly outside the
  spread the reference arms already show each other** → STOP for this
  model; one more arm (the bf16 or dense candidate) is allowed before the
  approach closes.
- **Any privacy pre-scan flag that is not adjudicated as a false positive**
  → STOP until explained. Same standard as the main runner.
- **Comparable fidelity** → the memo states the lane's value in the four
  terms above (reproducibility, retention, triage, $/profile), and the maintainer
  decides whether to open it. Opening a lane is a constraint-6 event in
  cureallaka (model pinned, prompt sha logged), recorded there, not here.

## Status

- Pack built and verified: `out/packs/bench-v060` (25 docs: 15 Facebook /
  10 Reddit after the ≤40-item filter; 11 candidates skipped as oversize —
  a second pack with `--max-items 0` measures long-doc behaviour separately).
- `bench_extract.py`: complete, **not yet executed**. Token and smoke gates
  cleared 2026-09-19 (`runs/20260919T034529Z_smoke`, T4 visible in 4.5 s).
  Estimate for the 25-doc pack on L40S: $0.45 against the $5 ceiling.
- **The one remaining gate is the maintainer's:** confirmation that Lane-P text
  may run in our own Modal container (`docs/DATA_EGRESS.md`, "Destinations",
  records the lineage of the equivalent OpenRouter authorizations). The
  first run record will cite that confirmation verbatim.
