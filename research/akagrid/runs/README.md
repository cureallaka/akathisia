# runs/ — run records and cost ledger

One directory per run, `YYYYMMDDTHHMMSSZ_<job>/`, created by `lib/runrec.RunRecord`
**before** anything is launched:

| file | tracked | contents |
|---|---|---|
| `record.json` | yes | the run record: platform, GPU, model, prompt sha, params, inputs (pack path + counts), estimated and measured cost, timing, totals, status. Numbers, hashes, paths. Never content. |
| `scores.json` | yes | written by the job's local scoring step (`--score`, `eval_recall.py`): the metrics the memo is built from. |
| `memo.md` | yes | the decision memo: numbers plus the decision-rule checklist for the owner. |
| `outputs/` | **no** | whatever the job produced — raw model output, parsed profiles, top-k lists. May contain model output over patient text. Gitignored. |

## record.json schema (the values below are an illustrative example, not a run)

```json
{
  "job": "extract-bench",
  "started_at_utc": "2026-09-18T23:10:41Z",
  "ended_at_utc": "2026-09-18T23:31:07Z",
  "akagrid_commit": "…",
  "cureallaka_commit": "…",
  "budget_usd": 5.0,
  "prices_verified": "2026-09-18",
  "status": "ran",
  "platform": "modal",
  "gpu": "L40S",
  "model": "Qwen/Qwen3-30B-A3B-Instruct-2507-FP8",
  "vllm": "0.29.0",
  "prompt": {"file": "pipeline/extract/profile_prompt.md", "version": "0.6.0", "status": "DRAFT", "sha256": "…"},
  "params": {"temperature": 0.0, "seed": 0, "max_tokens": 16000, "max_model_len": 65536},
  "request_policy": "what was actually sent, in words",
  "inputs": {"pack": "out/packs/bench-v060", "n_docs": 31, "platforms": {"facebook": 21, "reddit": 10}},
  "egress": "lane, destination, authorization",
  "cost_estimate_usd": 0.53,
  "cost_actual_usd": 0.41,
  "cost_basis": "how cost_actual was computed; the platform dashboard is authoritative",
  "timing": {"model_load_s": 160.2, "generate_s": 240.9, "container_total_s": 410.4},
  "totals": {"rows": 31, "parsed": 30, "truncated": 0, "…": "…"},
  "notes": "…"
}
```

`status` moves `launching → ran | pass | fail | error`. A job that raises after
launch still finalizes the record with `status: error` and the error text, so
the spend is never invisible.

## Discipline

- **No run without a record.** If a run didn't write `record.json`, it didn't
  happen. `RunRecord.write()` runs before `.remote()`; that ordering is the gate.
- **Cost is data.** `cost_estimate_usd` is written before launch; the measured
  figure is compared against it afterwards and the deltas are how the cost
  models in each job file get corrected (their constants say so).
- **The budget gate.** `lib/runrec.budget_gate` reads `AKAGRID_MAX_JOB_USD`
  (default $5) and refuses to launch above it. Raising the ceiling for a run is
  a deliberate act recorded in `notes`.
- **Numbers out, content stays.** Before committing a run directory, run
  cureallaka's privacy gate over it, excluding the gitignored outputs:
  `py ../cureallaka/evaluation/gates/gate_privacy.py --target runs/<stamp> --exclude outputs --corpus ../cureallaka/data/raw`.
  A memo that quotes patient text does not get committed; fix the memo renderer.
- Records are append-only. Fixing a mistake means a new field with a dated
  note, not an edit.
