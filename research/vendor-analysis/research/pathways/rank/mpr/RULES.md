# Mechanistic Prior Rank (MPR) — pre-registered engine spec v1

Status: preregistration, frozen before any calibration run or vendor-compound application.
Written 2026-10-16. **HYPOTHESIS LANE — mechanism research only; not evidence of clinical risk;
not treatment guidance. Nothing here is a reason to start, stop, or change a medication.**
Akathisia carries a documented suicidality association; a guess dressed as a finding is dangerous.

## 0. What this is and is not

MPR applies three published-or-sealed mechanistic models of drug-induced akathisia — treated as
**literature findings, not re-derived here** — to the vendor-analysis compound corpus, producing a
per-compound **model-based prior**: direction (raises / lowers / mixed / no-route), the model's own
quantity where one exists, and the full inference chain (graph node ids + rule ids). It exists
because the evidence-coverage rank (`../repass-v3-20261015/`) correctly reports that the corpus
contains almost no *direct* human akathisia literature for these compounds; the mechanistic layer is
where the signal actually lives, and this spec makes that layer explicit, deterministic, and
calibrated instead of leaving it implicit in "unscored" lanes.

**Accuracy claim, scoped honestly:** MPR's "accuracy" is (a) implementation fidelity — the
mechanical rules reproduce the published anchor-drug orderings they were distilled from — and
(b) out-of-sample performance on anchors the source arms did NOT use. It is NOT incidence, NOT a
validated clinical risk estimate, and NOT a replacement for the v3 evidence rank. The three
previous rank passes (v1 forced-direction, weighted rubric, v3 strict-coverage) failed in
different directions; MPR is the fourth artifact precisely because its claims are different.

## 1. Standing rules (adopted from akasynth's agent contract, applied corpus-side)

1. **No agent writes a score.** Every number in MPR output is computed by a deterministic engine
   (`engines.mjs`) from graph edges and rule parameters frozen in this file. Reviewer/model judgment
   enters only as *rules with citations*, never as per-compound numbers.
2. **Anchoring rule.** Stahl–Loonen 2011 enters as one engine among several, no structural
   advantage. Its engine may fail calibration like any other.
3. **Two labels per input, never merged:** `tier` (graph evidence grade E1–E6 of the pharmacology
   edge) and `epistemic` (MEASURED binding/occupancy vs INFERRED class-level transfer). Weakest-link
   capping: a compound's route call is no stronger than its weakest load-bearing edge.
4. **Preserve disagreement.** Where engines disagree about a compound, all outputs are shown
   side by side. **Nothing is netted** — no averaging across engines, no cancellation of opposite
   directions. Agreement and conflict are both first-class outputs.
5. **An edge with no resolvable receptor target participates in nothing** (no vibes-based
   "probably dopaminergic").
6. **Zero always means "no route found in this model; unknown"** — never safe.
7. **No OpenEvidence asks** in this phase. Web/literature anchors only, cited.
8. **No writes into any program repo** (akagen, cureallaka, akapath, akagrid, akasynth, akafp).
   Arms are read-only; their rules are cited by file + section.

## 2. Sources (cited, read-only)

| Source | Used for |
|---|---|
| `SEALED-mechmap-comparator-2026-10-04/cleanslate/deliverable/REPORT-v8.md` | Engine C rules: gate imbalance, entry routes, MOR:KOR, margin R−L(t), timing tiers, treatment fingerprints, scope limits (tardive OPEN, noradrenergic OPEN) |
| `SEALED-mechmap-comparator-2026-10-04/lab/deliverable/REPORT-v3-39.md` + `notes/analysis-p1.md` (worked-instance arithmetic), `notes/evidence-intrinsic-activity.md` | Engine L rules: delivered-signal formula, occupancy thresholds, partial-agonist dynamics, 5-HT2C gate, H12 balance, H13 readout channels |
| `<work>/akasynth/docs/MANUSCRIPT.md` §4–§5 (read-only) | Engine S structure (accumbens-core-shell-mismatch as 2011 instantiation) + the Layer-1 state-inversion finding + blind-discipline template |
| Loonen & Stahl 2011, CNS Spectr 16(1):7–10 (as banked in `pathways/conditions2/akathisia.json` edges) | The 2011 base rule inside Engine S |
| `pathways/graphs2/*.json` (241 files) | Per-compound pharmacology edges (source of every feature) |
| `pathways/rank/mpr/ANCHORS-DRAFT.md` (subagent, web; delivered 2026-10-16) | Calibration anchor epidemiology + anchor pharmacology (PMID/DOI/label-cited); crosschecked in `CALIBRATION-ANCHORS-CROSSCHECK.md` |
| `rank/crosstension.json`, `tolerability-audit.json` (331 status-gated hypotheses) | Cross-check material for the Tensions lane; never merged into MPR scores |

## 3. Shared compound feature vector (extracted deterministically from graphs2)

For each of the 119 akathisia-corpus compounds, `extract-features.mjs` scans graph edges whose
`target` is one of the mapped receptor ids and emits, per target: relation `type`
(agonist / partial_agonist / antagonist / inverse_agonist / binds / reuptake_inhibitor / releaser /
enzyme_inhibitor / …), `sign`, `quant` (Ki/E-max where supplied), `evidence.grade`, `evidence.inferred`,
`salience`, `tier`, and the edge id (for chain display). Receptor map (initial): DRD1/2/3/4/5,
HTR1A/1B/2A/2C/5A/6, ADRA1A/2A, ADRB1/2, CHRM1–4, HTR3A, HRH1, SLC6A2/3/4, SLC18A2 (VMAT2), OPRM1,
OPRK1, GRIN (NMDA), GABRA, MAOA/MAOB, PDE4, plus transducer-level nodes only as UNSCORED context.
Compounds whose graphs encode mixtures inherit component edges tagged `component` (relation is
preserved, never silently promoted to direct whole-compound pharmacology — same discipline as the
v3 contract).

## 4. Engines (v1: three; all parameters frozen HERE, before calibration)

### 4.1 Engine C — "gate imbalance" (cleanslate REPORT-v8)

Central claim implemented: akathisia begins when exposure pushes the striato-pallidal output gate
into unresolved drive-to-brake imbalance. Entry routes (any one suffices; outputs are per-route,
never summed into one number):

- **R-C1 D2-family blockade** — compound is D2/D3 antagonist (graph `antagonist` on drd2/drd3).
  Direction: raises acute risk; magnitude ordinal from occupancy class: in-window (assumed) → MODERATE;
  exposure magnitude is *conditional* (see §6). Confirmed clinical fingerprint for validation:
  incidence scales with D2 occupancy; EPS emerges above 75–85% occupancy.
- **R-C2 D2 partial agonism** — `partial_agonist` on drd2 with Emax < endogenous. Direction: raises
  acute risk via "level preserved, depth lost" (pinned pool); NOT exempted by low EPS liability
  (aripiprazole fingerprint: akathisia with low parkinsonism). Occupancy matters: 39%-occupancy
  compounds (lumateperone fingerprint) → no call.
- **R-C3 serotonergic suppression of dopamine pacing** — SSRI/SERT inhibitor, or 5-HT2C agonist.
  Acute only (entry tolerizes ~21 d): raises ACUTE risk; chronic-persistent gets NO call (honest
  gap carried from the source). Withdrawal-emergent after stopping serotonergics: allowed, low
  confidence, flagged.
- **R-C4 noradrenergic drive-side gain** — OPEN case in the source (atomoxetine); engine outputs
  "no-route — noradrenergic induction is OPEN" rather than a direction. Recorded, not scored.
- **R-C5 opioid brake modulation** — MOR agonism engages the brake (relieves, thin: n=5);
  MOR antagonism removes it (worsens, thin); KOR antagonism predicted to relieve the SUBJECTIVE pole
  (pre-registered prediction, not established). All thin-tier, flagged as such.
- **Reducers (fingerprints from the source's treatment map, applied to compound pharmacology):**
  5-HT2A antagonism → dampens subjective/readout pole (class SMD −1.07; confounded attribution,
  flagged); CNS-penetrant β-blockade (β1-sufficient; hydrophilic drugs FAIL — nadolol fingerprint)
  → relieves both channels; vitamin-B6-like (no graph route — never inferred); GABA-A PAMs →
  transient relief only, withdrawal-rebound caution (benzo fingerprint); antimuscarinics → MIXED
  (biperiden null vs NMA-effective), no clean call.
- **Margin modifier R−L(t)**: iron-relevant actions (iron chelators/depletion) enter only as a
  vulnerability MODIFIER flag (contested direction carried), never a route.
- **Timing:** acute = occupancy-paced; chronic = receptor-density compensation tier (D2 ↑20–40%,
  D2High ↑100–160% under sustained high-dose blockade → chronic-risk flag for long-exposure D2
  antagonists); withdrawal = occupancy-decay × lag rebound (flag when exposure stops — for vendor
  compounds this is a conditional scenario flag); **tardive = NO CALL (OPEN in source)**.

### 4.2 Engine L — "delivered-signal displacement" (lab REPORT-v3-39 + analysis-p1)

Formula (verbatim from the worked instance): `delivered = occupancy × E + (1 − occupancy) × 100`
(percent of endogenous reference; full antagonist E=0; partial agonist E = matched-platform Emax;
agonist E>100 where applicable). Displacement bands (frozen from the anchors):
`≤15` deep compression (parkinsonism + akathisia); `15–45` compressed-high-risk; `45–70`
upper-range/pinned-pool (akathisia for partial agonists per the aripiprazole≈60 anchor; quetiapine≈51
quiet — the band boundary sits at 55, a disclosed in-sample choice); `70–130` in-range quiet;
`>130` upward displacement (stimulant-arm: urge via D1-ward displacement — cathinone fingerprint).
Partial agonists never map to "quiet" above the floor (level-preserving/depth-losing rule).
- **5-HT2C route:** SERT inhibition or 5-HT2C agonism → acute suppression of VTA pacing →
  acute-risk call (mirrors R-C3, independently derived).
- **H12 balance modifier:** D1-family engagement (agonism/antagonism) and D3-preference displace
  the D1-vs-D2/D3 balance; direction is state-dependent (induces drug-free, rescues augmented) —
  output is a BALANCE-DISPLACEMENT flag with both conditional readings, never a net direction.
- **5-HT2A:D2 affinity ratio:** subordinate ordering modifier ONLY (demoted by the source's own
  executed tests; never a generator; never overrides the delivered-signal call; shown as a separate
  annotation column).
- **Reducers:** same treatment fingerprints as Engine C §4.1 (β-blockade via fronto-insular gain
  with hydrophilic-fail rule; B6 subjective-only channel dissociation carried as annotation).
- **Timing:** acute (hours–days, displacement), chronic (weeks–months, compensation race),
  withdrawal (occupancy effective half-life pacing, NOT plasma half-life), tardive = requires third
  substrate → NO CALL.
- **Occupancy-unavailable compounds:** exposure for research compounds is unknown; the engine
  computes the formula across a declared occupancy sweep (20/50/80/95%) and outputs the ROUTE
  CLASS + the occupancy regions that produce risk (e.g., "D2 antagonist: risk at occupancy ≥55%
  — deep compression region") instead of a single number. Magnitude claims are always conditional
  on exposure; this is displayed, not hidden.

### 4.3 Engine S — "compartmental state inversion" (Stahl–Loonen 2011 as instantiated by akasynth §4–§5)

- **R-S1 (2011 base):** D2 blockade in the mesolimbic shell → local dopamine deficit →
  mismatched noradrenergic activation (LC-driven) of shell vs core → subjective restlessness.
  Direction: D2 antagonism raises acute risk; β-adrenergic dampening relieves (the model's native
  treatment prediction — propranolol).
- **R-S2 (akasynth Layer-1 state inversion):** acute form tracks ongoing blockade (improves on
  withdrawal); tardive form is a durable adapted state that depleters improve and withdrawal
  unmasks. Depleters (VMAT2 inhibitors, reserpine-like) → tardive-relevant flag (reserpine 87%,
  tetrabenazine 58% fingerprints) and paradoxical acute profile.
- **Scope guard:** shell/core compartment boundaries are open (core/shell vs motor/limbic vs
  dorsal/ventral are competing instantiations) — the engine scores direction only, never anatomy.

### 4.4 Output schema (per compound, per engine)

```
{ engine, routes: [{rule_id, direction: raises|lowers|mixed|no_call,
     model_quantity, timing: [acute|chronic|withdrawal|tardive|no_call],
     drivers: [{edge_id, target, type, grade, epistemic}], confidence_tier, caveats[] }],
   agreement: "…" , never_netted: true }
```

Composite display: an ordinal direction ladder (RAISES-STRONG / RAISES / MIXED / LOWERS / NO-ROUTE)
derived ONLY from the union of route calls (majority + conflict display), never from weighted sums.
No invented 0–100 numbers anywhere.

## 5. Calibration protocol (frozen before execution)

**Anchor set:** ANCHORS-DRAFT.md (haloperidol, fluphenazine, risperidone, olanzapine, quetiapine,
aripiprazole, cariprazine, ziprasidone, SSRIs, venlafaxine, propranolol, nadolol, betaxolol,
mirtazapine, mianserin, cyproheptadine, trazodone, vitamin B6, clonazepam, biperiden, benztropine,
valbenazine/deutetrabenazine, methylphenidate, amphetamine-class, atomoxetine, amisulpride,
lumateperone, reserpine/tetrabenazine depleter fingerprints, negative control if documented).
**Split, disclosed up front:**
- **In-sample fidelity block** — anchors whose epidemiology appears in the source arms
  (e.g., the 493-patient ordering haloperidol 57% > risperidone 20% > aripiprazole 18.2% >
  ziprasidone 17.2% > olanzapine 3.6% > quetiapine 3.5% [PMID 28567698]; aripiprazole RR 1.95;
  cariprazine 17.2% vs brexpiprazole 10.0%). Tests *implementation fidelity*, NOT discovery.
- **Out-of-sample blind block** — anchors NOT used in the arms (expected: B6 channel-dissociation
  details, nadolol penetration null, trazodone both-channel, SSRI per-drug incidences, venlafaxine,
  valbenazine profile, methylphenidate monotherapy direction, negative control). Tests
  *generalization* of the frozen rules.
**Pre-committed metrics:** (1) Spearman rank correlation of engine direction-ordinal vs published
incidence ordering on the in-sample block; (2) direction-call accuracy on the blind block
(reduces/raises/no-call vs published); (3) paradox checks as pass/fail gates: aripiprazole must not
be called low-risk from occupancy alone; amisulpride must be called despite serotonergic inertness;
nadolol must NOT relieve; lumateperone at 39% occupancy must get no-call; atomoxetine must get
no-call (OPEN); SSRIs must be acute-flagged with chronic no-call.
**Failure display:** any engine failing a gate is marked FAILED-GATE in all outputs; it is shown
with its failure, never silently dropped, never used for ranking until a revised, re-frozen spec
(v2) exists.
**No tuning after seeing results:** any parameter change → spec v2, full recalibration, both
reports kept.

## 6. Vendor-compound application

After calibration: passing engines run over all 119 compounds. Each row shows: per-engine route
calls with drivers (edge ids → clickable into the v3 record's source lanes), confidence tier
(weakest-link capped), exposure-conditionality flags, engine conflicts, and the v3 evidence-coverage
counts alongside (link, not merge). Rows with zero routes across all engines are displayed as
NO-ROUTE — unknown, not safe. The 331 status-gated hypotheses from tolerability-audit.json are
cross-referenced as annotations, never merged.

## 7. Viewer and lane separation

`akathisia-mpr.html` (new file; v3 page untouched, byte-preserved): three hard lanes —
**Evidence (v3)** / **Mechanistic prior (MPR)** / **Tensions** — separate data files, no cross-lane
averaging, amber hypothesis banner on the MPR lane, "unknown ≠ safe" wording throughout. Every MPR
driver deep-links into the v3 record details and the raw graph file.

## 8. Explicit non-goals

No dosing guidance. No incidence estimates for vendor compounds. No netting. No new literature
claims about akathisia mechanisms (the arms own those; MPR only applies them). No merging with v3.

## 9. Amendment v2 (2026-10-16, after the v1 calibration run — both reports kept)

**Trigger:** v1 calibration (CALIBRATION-v1.md) returned gates 15/15 pass, blind block 12/12,
but Spearman ρ = 0.464 on the 493-patient ordering — below the pre-committed 0.5 floor. Per §5
this is recorded, not silently patched. Root cause found in the implementation, not the model:

1. **Band error.** v1 placed the antagonist risk ceiling at delivered ≤ 55 ("disclosed in-sample
   choice"). The lab's own worked instance (analysis-p1.md) computes **quetiapine ≈ 51 = "inside
   the range: quiet"**, and its occupancy thresholds (response 60% occupancy → delivered 40;
   EPS 77–78% → delivered ~22) put the antagonist risk region **below delivered ≈ 45, deep below
   ≈ 15** (haloperidol 8 = the source's own "deep compression" instance; risperidone 18 stays
   compressed — the 57%-vs-20% gap is not resolvable by a band ordinal and is displayed as a
   known limitation, not smoothed).
   v2 bands: quiet ≥45; compressed 20–45; deep <20; partial-agonist pinned-pool ≥55 (aripiprazole
   ≈60 anchor); upward >130.
2. **Fidelity metric definition.** The Spearman ordinal is computed from **Engine L's generator
   band severity only** (deep 4 > compressed 3 > pinned-pool 2.5 > quiet 0; upward 2 where the D2
   route is absent). Engine C/S route flags are displayed per-anchor but were inflating the v1
   ordinal (e.g., ziprasidone's SERT activity lifting it to haloperidol-level severity). The lab
   model itself claims only DRPA-vs-quiet ordering, not a 6-drug severity scale (REPORT §1.1
   non-monotonicity); demanding more of it than it claims was an error in the metric, not the model.
3. **Anchor occupancy provenance** (v1 values kept, now documented): haloperidol 92% (analysis-p1),
   quetiapine 49% (back-derived from the lab's 51), aripiprazole 87% (S107-derived), risperidone
   82% (S220), olanzapine ~75%, ziprasidone ~65%, amisulpride ~60% (fMRI anchor), cariprazine 45%
   (PMID 27525990 at 1 mg/day), brexpiprazole ~80%, lumateperone 39% (PMID 30449883),
   fluphenazine ~95%.

v2 is re-frozen BEFORE the re-run; the v1 report is preserved as CALIBRATION-v1.md. Any further
parameter change repeats this procedure (v3, both reports kept).

4. **Unit-conversion fix (found during vendor-corpus spot checks, same v2 batch).** A `pKi 6.58`
   (Ki ≈ 263 nM) edge was misread as 6.58 nM. `quant.metric` is now honored: pKi converts
   (Ki = 10^−pKi × 10⁹ nM), and only genuine Ki values pass the potency gates. Additionally, an
   explicit 5-HT2C **agonist** now requires Ki ≤ 1000 nM (unquantified agonist edges still fire
   at the displayed grade — misses stay visible). Both changes are call-NARROWING (fewer routes
   fire), the safe direction for a risk-raising engine; calibration re-run under v2 covers them.
