# Held-out predictions — adjudication (2026-09-21)

**Scope and method.** The 16 held-out predictions in `swarm/runs/synthesis/synthesis.json`
(`result.held_out_predictions`; each is a `pre_2011_predicts` / `testable_against` pair over a
synthesis cluster). This adjudication is a **corpus-side check only**: for each prediction it
names the corpus-derived quantity that would test it, states whether `pipeline/aggregate/`
outputs (or the Atlas derivation) already compute that quantity, and — where the existing
aggregates do compute it — issues a verdict. It does **not** touch patient text: every number
below is quoted from committed aggregate write-ups (`pipeline/aggregate/ANALYSIS.md`,
`ANALYSIS2.md`, `GATES.md`) and commit `fce001a`, all of which are counts-only by design
(COMMON_RULES #5). Verdict vocabulary: **HIT** (corpus data are consistent with the
prediction), **MISS** (inconsistent), **INSUFFICIENT** — which includes both "no corpus
quantity is computed by any existing aggregate" and constraint 7's underpowered-cell rule (a
bounded subset below 500 named users, or a pooled set below 5,000, is UNDERPOWERED and cannot
produce a signal verdict). Caveat that binds every corpus-side HIT: `GATES.md` proved on the
first run that a positive-share metric measures prescribing and positivity, not effect — a
corpus HIT confirms *consistency with the corpus*, never pharmacological effect
(`CLAUDE.md` constraint 1).

**Four-class denominators used below** (from `pipeline/aggregate/ANALYSIS.md`,
"four-class split by dechallenge confounding" and "platform replication" tables; four classes
= positive / negative / neutral / unknown, one count per named user per family):

| family (clean lane) | n | + | − | 0 | ? | confounded n | + | − | 0 | ? |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| beta blocker | 628 | 253 | 76 | 155 | 144 | 265 | 108 | 36 | 51 | 70 |
| antidepressant | 350 | 120 | 72 | 56 | 102 | 171 | 65 | 30 | 18 | 58 |
| anticholinergic | 244 | 107 | 41 | 42 | 54 | 78 | 29 | 10 | 20 | 19 |

Platform replication for the beta-blocker family: FB 365 users (127+ / 63−), RD 528 users
(234+ / 49−). Causative-agent table (blamed agents): aripiprazole 456 named users (58
ongoing / 12 tapering / 297 stopped / 89 unknown). Symptom buckets (`ANALYSIS2.md`): inner
restlessness/agitation 2,374; sleep disruption 1,682; pacing/motor movement 1,146;
inner-restlessness + sleep-disruption co-occurrence 1,149. Cohort horizons
(`ANALYSIS2.md`): dopamine-blocker cohort median observed horizon 5 months (n=968 with
month data), benzodiazepine-withdrawal cohort 31 months (n=270), antidepressant 21 months
(n=578). Phenotype-stratum shares (commit `fce001a`): propranolol positive share ACUTE 0.63
(n one cell **15 stated reports short of the constraint-7 floor**) / CHRONIC 0.46 / pooled
0.53; Gate 3 passes inside CHRONIC (anticholinergic 0.41 vs propranolol 0.46) and still
fails pooled.

**Adjudication note on the held-out direction:** several `testable_against` fields test
against *post-2011 literature*, which the corpus cannot replicate — those predictions are
corpus-adjacent only and score INSUFFICIENT here with the reason stated; they are not
adjudicated MISS for failing a test the corpus cannot run.

| # | cluster | corpus quantity that would test it | computed by existing aggregates? | verdict | basis |
|---|---|---|---|---|---|
| 1 | Exposure, receptor occupancy, transition kinetics | exposure-magnitude vs outcome (dose-response, interaction events, delayed transitions) | **No** — no existing aggregate relates exposure magnitude to outcome; cohort horizons (ANALYSIS2) are survivorship-confounded by their own caveat | **INSUFFICIENT** | the needed quantity (exposure-stratified outcomes) is not computed anywhere in the committed aggregates |
| 2 | Dopamine signaling state / compartment direction; aripiprazole counterexample | existence of aripiprazole-blamed akathisia users (partial agonism NOT uniformly protective) | **Yes** — causative-agent table, ANALYSIS.md | **HIT** | aripiprazole is the most-blamed agent: 456 named users with akathisia outcomes attribute it (297 stopped, 58 ongoing). An existence test needs no threshold; the corpus contains the counterexample the prediction requires. It cannot test the four-quadrant structure (no computed quantity) — that part stays INSUFFICIENT |
| 3 | Adenosine-D2-cAMP integration | akathisia-specific A2A-antagonist outcomes | No — no A2A-family row in the computed family tables | INSUFFICIENT | no existing aggregate computes it; the held-out test itself is literary (istradefylline), which the corpus cannot run |
| 4 | Cholinergic amount/timing/compartment | anticholinergic four-class outcomes in acute akathisia | **Yes** — family table | **INSUFFICIENT (constraint 7)** | anticholinergic clean n=244 < 500 bounded floor (107+/41−/42/54). Direction of the count is *consistent with* limited-benefit caution but the cell is underpowered; stratum split (fce001a) shows the same prescribing-confound warning |
| 5 | Serotonergic amplification, multi-target attribution | antidepressant-family four-class outcomes (5-HT2-active agents) | **Yes** — family table, ANALYSIS.md | **INSUFFICIENT (constraint 7)** | antidepressant family clean n=350 < 500 bounded floor (120+/72−/56/102). The literature-facing half (2024 NMA) is not corpus-testable |
| 6 | Central/peripheral adrenergic amplification (propranolol) | beta-blocker four-class outcomes with denominators | **Yes** — family + platform tables, ANALYSIS.md; Gate 2 share | **HIT** | clean lane n=628 ≥ 500 (bounded subset): 253+ / 76− / 155 neutral / 144 unknown; replicated in FB (127+/63−) and RD (234+/49−). "Benefit in some patients" is what a 0.40–0.51 positive share with a substantial positive class means. Caveats travel: constraint 1 (prescribing produces the same picture — Gate 2's own reading), the ACUTE-stratum split is UNDERPOWERED (fce001a) so no acute-specific verdict is possible |
| 7 | Corticostriatal excitation / glutamate clearance | antiglutamate-agent outcomes | No | INSUFFICIENT | no computed quantity (NAC/amantadine-family outcomes not aggregated) |
| 8 | Endocannabinoid regulation | FAAH/CB1-agent outcomes | No | INSUFFICIENT | no computed quantity |
| 9 | Withdrawal inhibitory adaptation / neurosteroids | benzo-withdrawal course structure; neurosteroid outcomes | **Partly** — ANALYSIS2 cohort table | **INSUFFICIENT** | the corpus quantity that IS computed (benzo-withdrawal cohort median horizon 31 months, n=270, `broke_it` median month 6) is consistent with slow course structure but is explicitly survivorship-confounded by its own caveat; the neurosteroid-drug test is literary and not computable from existing aggregates |
| 10 | Sleep-circadian-arousal feedback | sleep-treatment adjunct → restlessness outcome | **No** — only descriptive co-occurrence exists (1,149 users with both inner-restlessness and sleep-disruption buckets) | INSUFFICIENT | co-occurrence is not the test; no aggregate computes sleep-intervention outcomes |
| 11 | Iron, RLS overlap, spinal drive | iron/RLS-stratified responder subgroup | No | INSUFFICIENT | no iron or RLS family is computed in any existing aggregate |
| 12 | Subjective distress, aversion, sensorimotor prediction | per-user divergence of motor vs subjective restlessness | **No** — the symptom buckets co-occur (1,149) but no existing aggregate measures their *divergence* within users; the phenotype-classifier that would compute it is unbuilt (fce001a) | INSUFFICIENT | the decisive quantity (motor vs subjective separation) is exactly what the unbuilt classifier would produce |
| 13 | Persistent circuit plasticity | persistence after documented withdrawal; DBS-class outcomes | No | INSUFFICIENT | no computed quantity; held-out test is literary and mixed-syndrome |
| 14 | Neuroimmune-redox-bioenergetic persistence | antioxidant/anti-inflammatory-agent outcomes in TD-spectrum users | **Partly** — magnesium family (217 clean, < 500) is the only adjacent computed row and it is not the test; no creatine/CoQ10/inosine/deferiprone aggregate exists | INSUFFICIENT | the literary negative-transfer tests the prediction names (PDE trials) are outside the corpus; the one computed adjacent cell is under the floor anyway |
| 15 | Endocrine, metabolic, visceral modifiers | thyroid/hypoglycemia/orthostasis modifier outcomes | No | INSUFFICIENT | no endocrine family or modifier analysis is computed |
| 16 | Vesicular depletion: benefit vs systemic costs | VMAT2/tetrabenazine-family treatment outcomes | **No** — causative-agents table covers *blamed* agents; no VMAT2 treatment-family row exists in the computed family table | INSUFFICIENT | the prediction's subtype-transfer warning is literary; no corpus quantity for it is computed |

**Tally: 2 HIT, 0 MISS, 14 INSUFFICIENT** (2 by the no-computed-quantity route bundled with
literary held-out tests; 4 by constraint 7's floor where the cell IS computed).

**What would upgrade the INSUFFICIENT rows:** the quantities they need are mostly one
`pipeline/aggregate/` script away (per-user motor/subjective divergence from the existing
phenotype classes; VMAT2 and iron family rows; exposure-stratified outcomes), but each new
signal report is bound by constraint 7's floors and by the GATES.md finding that no
share-based ranking ships until the dechallenge-anchored classifier exists. Nothing in this
adjudication creates a ranking or a signal claim.

*Recomputed 2026-09-21 (third seat). Sources: `pipeline/aggregate/ANALYSIS.md`,
`ANALYSIS2.md`, `GATES.md` (all committed), `git show fce001a -s --format=%B`
(phenotype-stratum shares and floors), `swarm/runs/synthesis/synthesis.json`
(`result.held_out_predictions`, 16 items — counted from the JSON). No patient text was read,
quoted, or moved; every figure above is a count from a committed aggregate write-up.*