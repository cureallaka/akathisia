# Phase 5 pre-registration — DRAFT v2 (maintainer directives, 2026-10-02; no asks)

**Status: DRAFT v2.** Supersedes draft v1 in full (v1's tiered cross-profile design is
replaced by the repeat-run design; v1 remains in git history). Nothing here takes effect
until the maintainer registers it. **No OpenEvidence asks are spent by drafting this.** Every
count below is computed from files (`directions_v2.json`, `targets-v1.json` at
`FREEZE-2026-10-02.v2.json`) — none typed.

## Directive 1 — directions (executed)

Maintainer examples withdrawn (ADCY5, PDE10A → OPEN); all OmniPath-sign Tier-2 rows reclassified
OPEN with the signs kept in evidence; Tier 1 keeps ChEMBL-derived directions where the
curated action types agree. Totals (`engine/census/directions_v2.json`, computed from
files): **521 rows — 58 chosen (all Tier 1) / 463 open** (Tier 1: 58 chosen, 40 conflicts,
34 unmapped; Tier 2: 270 rows with signs in evidence, 119 with no edges). OPEN rows are
rated in BOTH directions. No direction screen: `census_direction_v1.md` is RETIRED (never
run, zero question hashes).

## Directive 2 — profiles are separate instruments (executed in the scorer)

`score_census.mjs` v2: **stability = agreement across repeat runs on ONE profile**
(unanimous verdicts across that profile's repeats; ≥ 2 repeats required to assess).
Cross-profile agreement is a **diagnostic only** — reported per phenotype as plain text,
never pooled, never voted. Runs carry `--as <profile>#<repeat>`. The pilot's three
single-run profiles now demonstrate the diagnostic form: e.g. ADCY5 acute reads
"osler:split | snow:beneficial | sackett:beneficial" — a description, not a verdict.

## Directive 3 — confidence is not a gate (executed in the scorer)

Signal-bearing cell = |effect| ≥ 1. Confidence is reported per row (mean of signal cells).
The pilot's registered 0.30-gated results stand as history; nothing recomputes them. If
confidence is ever to gate anything, the pre-condition is evidence that it predicts the
control results — a study that does not exist yet.

## Directive 4 — model families (DRAFT for maintainer review)

`engine/census/model_families_DRAFT.json` — six families on two boards; the scorer loads it
only with `--families-explicit-draft` and treats it as a lens (aggregate within family first:
family cells = the members' signal cells, verdict = majority sign; then agreement ACROSS
families; boards REPORTED, never voted across):

| family | board | members |
|---|---|---|
| dopamine-striatal-core | dopamine-striatal | indirect-pathway-msn-imbalance, dopamine-error-inverted-u |
| dopamine-striatal-compartment-modulators | dopamine-striatal | accumbens-core-shell-mismatch, striatal-mu-opioid-striosomal-signalling, adenosine-a2a-d2-gain-control, striatal-iron-d2-coupling |
| serotonergic | all-others | serotonergic-5ht2a-overdrive |
| noradrenergic-interoceptive | all-others | noradrenergic-interoceptive-gain |
| sensorimotor-prediction | all-others | sensorimotor-prediction-mismatch |
| plasticity-maintenance | all-others | corticostriatal-plasticity-maintenance |

Open questions for the maintainer (recorded in the draft file): iron and μ-opioid/striosomal as
their own families vs compartment-modulators; single-member families make within-family
agreement vacuous; the dopamine board carries 6 of 10 models by construction, so board
results are reported, never treated as majorities.

## Directive 5 — universe v2 (executed; new freeze)

`census/rules_v1.json` amended (on the record) and rebuilt: **521 rows — 258 rated /
263 null_reservoir**; new guaranteed-entry family rows **HAMP** (iron_axis: hepcidin, the
iron axis's endocrine arm) and **CRH + CRHR1** (receptor; deliberately not CRHR2). Freeze:
`FREEZE-2026-10-02.v2.json` (targets sha256 `f235df0e…`; stamped freezes never overwrite —
the pilot's `FREEZE-2026-10-02.json` is intact and cited by the pilot records). The null
reservoir's 263 generic neighbours are rated **only** as embedded negative controls: each
generation samples 30 by `engine/census/sample_null_reservoir.mjs` — rows ordered by
`sha256("<seed>:<target_id>")`, first 30 taken (library-free, machine-independent;
seed 20261002 verified reproducible). **The seed is an owner-registered value.**

## Directive 6 — step 0 (42 asks) and the registered exception it needs

Before generation 1: the **7 control targets × 3 profiles × 2 repeat runs = 42 asks**
(HTR2A, ADRB1, ADRB2, CHRM1, HTR1B, HTR1D, ALDH5A1 — all Tier-1 with directions stable
across v1/v2). Purpose: measure same-profile repeat agreement (the new stability
instrument, on cells whose published anchors are known) and re-test the null controls
under the v2 no-conf-gate semantics.

**Registered exception (proposed text):** engine §3 rule 2 ("a re-ask requires a different
profile") and the ≤3-asks-per-cell cap are excepted **for step 0 only, for exactly these
seven cells**: up to **3 asks per profile per control cell** (1 pilot ask + 2 repeat runs;
9 per cell across three profiles; 7 cells × 6 new asks = 42), rendered through the same
`census_target_v3.md` template with the canonical consultation suffix so every repeat is a
new question hash. Rationale: the repeat IS the measurement — the rule's anti-redundancy
intent is served because the redundancy is registered, bounded (42 asks), and aimed at
calibration cells whose published anchors make agreement interpretable. Scope hard limits:
these seven cells only; no rated-universe cell gains same-profile repeats; anything beyond
2 repeats per profile is refused by the planner, which reads the exception from this
registration. The doctor's cap check receives the same exception list.

## Directive 7 — generation-1 output is a screening shortlist

Generation 1's deliverable is a **screening shortlist** — rows that survived the sweep with
within-profile repeat agreement and family-level robustness (cross-family agreement from
the registered assignment) plus the embedded negative-control context. **"Surfaced"
requires all three of: repeat-run stability + family-level robustness + the adversarial
pass — which is still HELD**, so nothing can surface in generation 1 by construction, and
every shortlist row carries that flag.

## Directive 8 — generation-1 budget, 2 vs 3 repeats (table; nothing picked)

Grid rows per repeat run (computed from files): 58 chosen × 1 + 200 rated-open × 2
(74 Tier-1 + 126 Tier-2) + 30 sampled reservoir rows × 2 = **518 rows**. Wall-clock =
asks × (profile mean latency + 75 s pace), serial: osler mean 34 s (measured), snow 265 s
(measured), sackett unmeasured — assumed snow-class, recalibrated by the runner's
first-five baseline guard.

| item | asks | osler | snow | sackett (assumed) |
|---|---|---|---|---|
| step 0 — 7 cells × 3 profiles × 2 repeats | **42** | ≈ 0.4 h (14 asks) | ≈ 1.3 h (14 asks) | ≈ 1.3 h (14 asks) |
| sweep, **2 repeats** | **1,036** | ≈ 31.4 h | ≈ 97.8 h | ≈ 97.8 h |
| sweep, **3 repeats** | **1,554** | ≈ 47.1 h | ≈ 146.7 h | ≈ 146.7 h |
| optional diagnostic pass (second profile, shortlist rows only; diagnostic, never stability) | shortlist × rows | — | — | — |

Read with the account's measured ceiling (~57 asks/hour, then 429): osler pace ≈ 33/h fits
under it; snow pace ≈ 10.6/h sits far under it but at ~98–147 h wall-clock the sweep is a
multi-night, multi-week commitment on snow/sackett. Nights follow the engine discipline
(never plan a night over its wall-clock budget; ramp 50 → 100 → 120 asks/night).

## Open maintainer choices before registration

1. **Step 0 execution** (42 asks) — and, after it, the sweep profile (step 0's repeat
   agreement + null-control retest is the evidence that picks it).
2. **2 vs 3 repeat runs** for the sweep (the table above is the input; the pick is yours).
3. **The reservoir seed** (20261002 proposed) and the **registered exception text** (above).
4. **The family assignment** (DRAFT; the open questions in `model_families_DRAFT.json`).
5. Whether the optional cross-profile diagnostic pass runs for the shortlist, and on which
   second profile.

## Standing artifacts

Freeze `FREEZE-2026-10-02.v2.json` (rated 258 / reservoir 263) · `directions_v2.json`
(58 chosen / 463 open, both-direction rule) · `score_census.mjs` v2 (repeat stability,
conf reported-not-gated, family lens) · `model_families_DRAFT.json` ·
`sample_null_reservoir.mjs` · `check_record_format.mjs` (the gate every run passes) ·
`check_controls.mjs` (standing checks; CTL-4/5 permanent deviations) ·
`check_citations.mjs` (existence classes → evidence axis only) · `akapath_compare.mjs`
(held-out comparator) · template `census_target_v3.md` (frozen; any change restarts the
probe discipline).

*Research hypothesis-generation only. Nothing here is a reason to start, stop or change a
medication.*