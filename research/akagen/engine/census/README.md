# engine/census — the target-census pilot (Phase 4)

**HYPOTHESIS WING.** This lane rates the frozen census universe (518 targets,
`census/targets-v1.json` at `FREEZE-2026-10-02`) under the ten frozen akasynth
mechanism models, via OpenEvidence, on a target × model × phenotype grid. It is
hypothesis generation about mechanisms — **not evidence, not treatment guidance,
and nothing here is a reason for any person to start, stop, or change a
medication** (AGENTS.md rules 1 and 5).

The universe is defined in `census/` and never edited from here. This lane
consumes the freeze; it does not define the universe, and no row of the census
is changed by anything in this directory.

## What exists here

| File | What |
|---|---|
| `pilot_v1.json` | the pre-registration, fixed before any ask: 13 rated targets, 2 disposable probes, the control expectations and sign-rules, the run structure, the acceptance criteria, amendments on the record |
| `models_snapshot.json` | the ten frozen main-arm model definitions (label, one-line, persistence property, gate verdicts), each sha256-verified against `akasynth/runs/MODELS-FREEZE-2026-10-01.json` — the ask renders from this snapshot, never from akasynth live |
| `make_models_snapshot.mjs` | builds + verifies the snapshot (`--check` re-verifies offline); the sanctioned Phase-1 → Phase-4 hand-carry, reported as a firewall observation every run |
| `plan_census_pilot.mjs` | the planner: freeze-verified, assertion-checked, hash-deduped, cross-profile-re-ask rules enforced; dry-run by default |
| `check_record_format.mjs` | the format gate a run must pass before its records are used (10 slugs, 40 numeric cells, enums, falsifier, one record per cell) |
| `check_controls.mjs` | the deterministic control check — the pre-registered sign-rules applied to extracted matrices; **contains no judgement and no scores** |
| `make_fixture.mjs` + `engine/runs/_census_selftest/` | the fixture selftest: synthetic records with known outcomes for every control rule (see `_census_selftest/EXPECTED.md`) |
| `../templates/census_target_v1.md` + `../prompts/extract_census_target_v1.md` | the ask template and extraction contract (Astra-designed 2026-10-02; acceptance + integration notes in `../runs/census_design_2026-10-02/INTEGRATION-NOTES.md`) |

## The two data-model facts the pilot was built around

Both were flagged by Phase 3 and are encoded in `pilot_v1.json` BEFORE any ask:

1. **A positive calibration control has no target row.** Vitamin B6 resolves to
   CHEMBL1364, whose only curated mechanism record is *Supplement* with a null
   target. The control check reports `EXPECTED_UNCOMPUTABLE` — a data-model
   fact, never a pipeline failure (`check_controls.mjs` implements exactly
   that).
2. **16 of 164 resolved molecules have no curated mechanism record** (all
   treatment-side — `work/mechanisms.json` → `parents_without_mechanism`),
   including mianserin and ritanserin. Any calibration that depends on them
   directly is uncomputable from this universe; the 5-HT2A-class control runs
   through mirtazapine's records instead. Recorded, not discovered mid-run.

Plus two known limitations carried rather than hidden: biperiden's
route/duration split is a compound-level property and is **not computable in a
target-level grid** (the target-level expectation is only "no strong benefit
signal"; the compound-level check is deferred — maintainer decision), and valproate's
null control is partial by construction (ALDH5A1 inhibition is its only curated
mechanism record).

## Control blindness

The ask template is identical for control and example targets and reveals
nothing about calibration. The expected outcomes live only in `pilot_v1.json`
and in `check_controls.mjs`. Anchoring the model on the expected answer is the
failure mode this design exists to prevent.

## Runbook (after the maintainer's go; OE asks are the maintainer's budget)

```
node engine/census/make_models_snapshot.mjs --check          # snapshot still matches the frozen layer
node engine/tools/check-firewall.mjs                          # pre-run gate
node engine/census/plan_census_pilot.mjs --probe              # dry-run (already committed: see below)
node engine/run.mjs --tranche engine/runs/2026-10-02_census_probe1/tranche.json --pace 75
node engine/census/check_record_format.mjs --run engine/runs/2026-10-02_census_probe1
#   ^ the format gate. Pass -> commit + run P4-A; fail -> revise template, re-probe on SLC18A2
node engine/census/plan_census_pilot.mjs --run A --commit --stamp 2026-10-02_census_p4a
node engine/run.mjs --tranche engine/runs/2026-10-02_census_p4a/tranche.json --pace 75
node engine/census/check_controls.mjs --run engine/runs/2026-10-02_census_p4a
node engine/census/plan_census_pilot.mjs --run B --commit --stamp 2026-10-02_census_p4b   # snow
node engine/run.mjs --tranche engine/runs/2026-10-02_census_p4b/tranche.json --pace 75
node engine/census/check_controls.mjs --run engine/runs/2026-10-02_census_p4a --run engine/runs/2026-10-02_census_p4b
node engine/census/plan_census_pilot.mjs --run C --commit --stamp 2026-10-02_census_p4c   # sackett
node engine/run.mjs --tranche engine/runs/2026-10-02_census_p4c/tranche.json --pace 75
node engine/census/check_controls.mjs --run <p4a> --run <p4b> --run <p4c> --summary        # the acceptance verdict
node engine/check.mjs --run <each run dir>                    # the doctor, green after every run
```

Profiles run osler → snow → sackett (three OE model profiles, one ask per cell
per profile = the engine's 3-asks-per-cell cap exactly; osler first because it
is the cheapest and the format probe is real). P4-B/P4-C refuse to plan until
P4-A is committed, and every re-ask carries the canonical blind-consultation
suffix so question hashes stay unique. After every run: `node
engine/tools/status.mjs --write`, and a dated line in the wing README's session
history.

Environment (unset in a fresh shell — see `engine/README.md`): the OE relay
path (`AKAGEN_OE_MCP_SERVER` or gitignored `akagen.config.json`) for anything
that asks, and `OPENROUTER_API_KEY` for extraction. The machine's User-registry
key does not inherit into every process; inject it per invocation without
printing it.

## What the pilot does NOT do

No adversarial pass (Phase 5), no deterministic scoring or stability
computation (Phase 5), no census edits, no writes outside akagen, no treatment
guidance. The pilot's acceptance is the pre-registered one in `pilot_v1.json`;
a failed control is reported to the maintainer with the extracted matrix — never
iterated away silently.

*Research hypothesis-generation only. Nothing here is a reason to start, stop
or change a medication.*

## Generation 1 — screening shortlist (dated section added 2026-10-03; runs/HANDOFF-2026-10-03.md)

The banked sweep repeats are scored under a pre-registered analysis registration,
`engine/census/gen1/REGISTRATION.json` — D1–D12 copied verbatim from the handoff §6 and committed
BEFORE any effect value was computed. All tools below are offline and deterministic; no OE ask, no OpenRouter call.

- `engine/census/gen1_inventory.mjs` → `gen1/inventory.json` — coverage and provenance for all 502
  tranche rows × 2 repeats (D1–D4: earliest asked_at format-valid record wins; re-asks assigned via
  the ledger's failed sweep ask; ambiguous re-asks UNASSIGNED). Result: r1 500/2 and r2 500/2
  USED/MISSING; 499 rows carry both repeats.
- `engine/census/score_gen1.mjs` → `gen1/scores.json` — D5–D12: per-phenotype reservoir floor T
  (nearest-rank 95th percentile of |M| over the 60 reservoir rows), RELIEF/WORSEN shortlists,
  flags, D11 sensitivities, D12 diagnostics incl. step-0 control calibration. Byte-stable; verified
  against the synthetic fixture `make_gen1_fixture.mjs` → `engine/runs/_census_gen1_selftest/` (66/66 EXPECTED lines).
- `engine/census/gen1_report.mjs` → `gen1/SHORTLIST.md` — the generated report: HYPOTHESIS banner,
  diagnostics, coverage and deviations, RELIEF/WORSEN tables (chronic_persistent first; alphabetical
  by gene; never sorted by M), sensitivities, MISSING/CAP tables, and the T5 CITES column
  ("existence, not support"; T5 PARTIAL at the Crossref cap — `gen1_citations.mjs` is cache-only on re-run).
- The adversarial pass is held. Tables are never ordered by an effect value.

*Research hypothesis-generation only. Nothing here is a reason to start, stop or change a medication.*

## Generation 1 — viewer (dated section added 2026-10-04)

`gen1/viewer/index.html` is a local, offline viewer over the generation-1 results. Its data file
`gen1/viewer/data.js` is generated by `engine/census/gen1_viewer.mjs` from `gen1/scores.json`,
`gen1/inventory.json`, `gen1/citations.json`, `gen1/REGISTRATION.json`, `models_snapshot.json`,
`model_families_DRAFT.json` and the claims files the inventory selected (D4). It copies values and
computes none, and it is byte-stable (`--check` exits 1 when stale). Design:
GPT-6 Astra, under the maintainer directive of 2026-09-20 (`runs/census_viewer_design_2026-10-04/`).

- One table per phenotype, with "Persistent after stopping" (`chronic_persistent`) first. Rows are
  alphabetical by gene, then perturbation. RELIEF and WORSEN are badges and filters, never
  positions; the viewer offers no sort.
- Each of the ten model cells holds two numbered chips, repeat 1 left and repeat 2 right, rather
  than an average. Blue means relieves and red means worsens, saturating at ±3; "A" marks an
  abstention and "—" a missing repeat.
- CITES (citation existence) sits in its own column group, apart from the screening and
  consistency columns, as AGENTS rule 5 requires.
- The DRAFT families and boards appear only in a labelled disclosure in the row detail.
- The control-calibration caveat is generated above the table: the zolmitriptan weak nulls clear
  the floor more often than the positive controls.

```
node engine/census/gen1_viewer.mjs     # regenerate gen1/viewer/data.js
python -m http.server 8771 --directory engine/census/gen1/viewer
```

*Research hypothesis-generation only. Nothing here is a reason to start, stop or change a medication.*
