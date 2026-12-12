# Budgeted comparison — main arm (knowing models) + blind arm (pre-2011 models) at equal supporting-edge budgets

Deterministic output of `tools/score-all.mjs` (budget mode). No agent wrote a score.

**Budget rule (primary):** top-N grounded SUPPORTING edges by contribution + ALL grounded contradicting edges (contradictions are never trimmed — they are the adversarial test). **N = 5** (auto: min grounded supporting-edge count across the compared models).
**Sensitivity rule (budget-total):** supports AND contradictions both capped at top-N by contribution.

| model | arm | edges | supports avail | contrad | net_raw | net_budgeted | net_budgeted(total-cap) | eff (net_raw/edge) | state |
|---|---|---|---|---|---|---|---|---|---|
| lesion-analog-mesocortical-denervation | blind-pre2011 | 10 | 9 | 1 | 3.085 | **2.275** | 2.275 | 0.308 | BUDGET-LIMITED |
| sensorimotor-striatal-gate-instability | blind-pre2011 | 10 | 9 | 1 | 2.705 | **2.275** | 2.275 | 0.271 | BUDGET-LIMITED |
| gaba-restraint-of-movement-programs | blind-pre2011 | 10 | 9 | 1 | 3.075 | **2.265** | 2.265 | 0.307 | BUDGET-LIMITED |
| stereotypy-striatal-program-release | blind-pre2011 | 10 | 8 | 1 | 2.025 | **1.575** | 1.575 | 0.202 | BUDGET-LIMITED |
| noradrenergic-arousal-gating | blind-pre2011 | 10 | 8 | 2 | 1.95 | **1.55** | 1.55 | 0.195 | BUDGET-LIMITED |
| serotonergic-dopaminergic-gain-shift | blind-pre2011 | 10 | 8 | 2 | 2.15 | **1.4** | 1.4 | 0.215 | BUDGET-LIMITED |
| temporal-gradient-threshold-kinetics | blind-pre2011 | 10 | 9 | 1 | 2.375 | **1.375** | 1.375 | 0.237 | BUDGET-LIMITED |
| axial-afference-postural-comparator | blind-pre2011 | 10 | 9 | 1 | 1.81 | **1.2** | 1.2 | 0.181 | BUDGET-LIMITED |
| iron-modulated-dopaminergic-reserve | blind-pre2011 | 10 | 6 | 2 | 1.25 | **1** | 1 | 0.125 | BUDGET-LIMITED |
| catecholamine-store-biphasic-urgency-gate | blind-pre2011 | 10 | 8 | 2 | 1.575 | **0.825** | 0.825 | 0.158 | BUDGET-LIMITED |
| opioid-buffer-failure | blind-pre2011 | 10 | 8 | 2 | 1.36 | **0.8** | 0.8 | 0.136 | BUDGET-LIMITED |
| dopaminergic-compartment-state-inversion | blind-pre2011 | 10 | 8 | 2 | 0.79 | **0.61** | 0.61 | 0.079 | BUDGET-LIMITED |
| muscarinic-striatal-amplifier-state-gating | blind-pre2011 | 10 | 8 | 2 | 0.85 | **0.4** | 0.4 | 0.085 | BUDGET-LIMITED |
| supersensitivity-adaptation-timecourse | blind-pre2011 | 10 | 8 | 2 | 0.875 | **0.325** | 0.325 | 0.087 | BUDGET-LIMITED |
| autoreceptor-turnover-mismatch | blind-pre2011 | 10 | 8 | 2 | 0.775 | **0.225** | 0.225 | 0.077 | BUDGET-LIMITED |
| nmda-corticostriatal-gain-control | blind-pre2011 | 10 | 7 | 2 | 0.295 | **0.175** | 0.175 | 0.029 | BUDGET-LIMITED |
| accumbens-core-shell-mismatch | main | 32 | 26 | 6 | 4.145 | **-0.625** | -0.25 | 0.13 | BUDGET-LIMITED |
| fear-dysphoric-aversion-circuit | blind-pre2011 | 10 | 8 | 2 | -0.175 | **-0.725** | -0.725 | -0.017 | BUDGET-LIMITED |
| mesocortical-dopamine-urge-disinhibition | blind-pre2011 | 10 | 8 | 2 | -0.275 | **-0.725** | -0.725 | -0.028 | BUDGET-LIMITED |
| serotonergic-5ht2a-overdrive | main | 16 | 10 | 6 | 0.4 | **-0.8** | -0.65 | 0.025 | BUDGET-LIMITED |
| indirect-pathway-msn-imbalance | main | 11 | 6 | 5 | -1.275 | **-1.525** | -1.525 | -0.116 | BUDGET-LIMITED |
| striatal-iron-d2-coupling | main | 11 | 5 | 6 | -2.625 | **-2.625** | -2.25 | -0.239 | AT-BUDGET |
| sensorimotor-prediction-mismatch | main | 15 | 7 | 6 | -2.325 | **-2.825** | -2.45 | -0.155 | BUDGET-LIMITED |
| noradrenergic-interoceptive-gain | main | 12 | 7 | 5 | -3.165 | **-3.475** | -3.475 | -0.264 | BUDGET-LIMITED |
| dopamine-error-inverted-u | main | 12 | 5 | 7 | -4.275 | **-4.275** | -2.925 | -0.356 | AT-BUDGET |

## Ranks

| model | arm | rank net_raw | rank net_budgeted | rank net_budgeted(total-cap) | rank efficiency |
|---|---|---|---|---|---|
| lesion-analog-mesocortical-denervation | blind-pre2011 | 2 | **1** | 1 | 1 |
| sensorimotor-striatal-gate-instability | blind-pre2011 | 4 | **2** | 2 | 3 |
| gaba-restraint-of-movement-programs | blind-pre2011 | 3 | **3** | 3 | 2 |
| stereotypy-striatal-program-release | blind-pre2011 | 7 | **4** | 4 | 6 |
| noradrenergic-arousal-gating | blind-pre2011 | 8 | **5** | 5 | 7 |
| serotonergic-dopaminergic-gain-shift | blind-pre2011 | 6 | **6** | 6 | 5 |
| temporal-gradient-threshold-kinetics | blind-pre2011 | 5 | **7** | 7 | 4 |
| axial-afference-postural-comparator | blind-pre2011 | 9 | **8** | 8 | 8 |
| iron-modulated-dopaminergic-reserve | blind-pre2011 | 12 | **9** | 9 | 12 |
| catecholamine-store-biphasic-urgency-gate | blind-pre2011 | 10 | **10** | 10 | 9 |
| opioid-buffer-failure | blind-pre2011 | 11 | **11** | 11 | 10 |
| dopaminergic-compartment-state-inversion | blind-pre2011 | 15 | **12** | 12 | 15 |
| muscarinic-striatal-amplifier-state-gating | blind-pre2011 | 14 | **13** | 13 | 14 |
| supersensitivity-adaptation-timecourse | blind-pre2011 | 13 | **14** | 14 | 13 |
| autoreceptor-turnover-mismatch | blind-pre2011 | 16 | **15** | 15 | 16 |
| nmda-corticostriatal-gain-control | blind-pre2011 | 18 | **16** | 16 | 17 |
| accumbens-core-shell-mismatch | main | 1 | **17** | 17 | 11 |
| fear-dysphoric-aversion-circuit | blind-pre2011 | 19 | **18** | 19 | 19 |
| mesocortical-dopamine-urge-disinhibition | blind-pre2011 | 20 | **19** | 20 | 20 |
| serotonergic-5ht2a-overdrive | main | 17 | **20** | 18 | 18 |
| indirect-pathway-msn-imbalance | main | 21 | **21** | 21 | 21 |
| striatal-iron-d2-coupling | main | 23 | **22** | 22 | 23 |
| sensorimotor-prediction-mismatch | main | 22 | **23** | 23 | 22 |
| noradrenergic-interoceptive-gain | main | 24 | **24** | 25 | 24 |
| dopamine-error-inverted-u | main | 25 | **25** | 24 | 25 |

## Rank changes (raw → budgeted)

- **accumbens-core-shell-mismatch** (main): raw #1 → budgeted #17 (↓ down)
- **sensorimotor-prediction-mismatch** (main): raw #22 → budgeted #23 (↓ down)
- **serotonergic-5ht2a-overdrive** (main): raw #17 → budgeted #20 (↓ down)
- **striatal-iron-d2-coupling** (main): raw #23 → budgeted #22 (↑ up)
- **autoreceptor-turnover-mismatch** (blind-pre2011): raw #16 → budgeted #15 (↑ up)
- **axial-afference-postural-comparator** (blind-pre2011): raw #9 → budgeted #8 (↑ up)
- **dopaminergic-compartment-state-inversion** (blind-pre2011): raw #15 → budgeted #12 (↑ up)
- **fear-dysphoric-aversion-circuit** (blind-pre2011): raw #19 → budgeted #18 (↑ up)
- **iron-modulated-dopaminergic-reserve** (blind-pre2011): raw #12 → budgeted #9 (↑ up)
- **lesion-analog-mesocortical-denervation** (blind-pre2011): raw #2 → budgeted #1 (↑ up)
- **mesocortical-dopamine-urge-disinhibition** (blind-pre2011): raw #20 → budgeted #19 (↑ up)
- **muscarinic-striatal-amplifier-state-gating** (blind-pre2011): raw #14 → budgeted #13 (↑ up)
- **nmda-corticostriatal-gain-control** (blind-pre2011): raw #18 → budgeted #16 (↑ up)
- **noradrenergic-arousal-gating** (blind-pre2011): raw #8 → budgeted #5 (↑ up)
- **sensorimotor-striatal-gate-instability** (blind-pre2011): raw #4 → budgeted #2 (↑ up)
- **stereotypy-striatal-program-release** (blind-pre2011): raw #7 → budgeted #4 (↑ up)
- **supersensitivity-adaptation-timecourse** (blind-pre2011): raw #13 → budgeted #14 (↓ down)
- **temporal-gradient-threshold-kinetics** (blind-pre2011): raw #5 → budgeted #7 (↓ down)

## Sensitivity: budgeted (supports-capped) vs budget-total (both capped)

- **dopamine-error-inverted-u** (main): budgeted #25 → budgeted_totalcap #24 (↑ up)
- **noradrenergic-interoceptive-gain** (main): budgeted #24 → budgeted_totalcap #25 (↓ down)
- **serotonergic-5ht2a-overdrive** (main): budgeted #20 → budgeted_totalcap #18 (↑ up)
- **fear-dysphoric-aversion-circuit** (blind-pre2011): budgeted #18 → budgeted_totalcap #19 (↓ down)
- **mesocortical-dopamine-urge-disinhibition** (blind-pre2011): budgeted #19 → budgeted_totalcap #20 (↓ down)

## Budget state

- BUDGET-STARVED (fewer grounded supports than N — cannot even fill the budget): none at this N.
- BUDGET-LIMITED (more supports than N; surplus discarded): accumbens-core-shell-mismatch (main), indirect-pathway-msn-imbalance (main), noradrenergic-interoceptive-gain (main), sensorimotor-prediction-mismatch (main), serotonergic-5ht2a-overdrive (main), autoreceptor-turnover-mismatch (blind-pre2011), axial-afference-postural-comparator (blind-pre2011), catecholamine-store-biphasic-urgency-gate (blind-pre2011), dopaminergic-compartment-state-inversion (blind-pre2011), fear-dysphoric-aversion-circuit (blind-pre2011), gaba-restraint-of-movement-programs (blind-pre2011), iron-modulated-dopaminergic-reserve (blind-pre2011), lesion-analog-mesocortical-denervation (blind-pre2011), mesocortical-dopamine-urge-disinhibition (blind-pre2011), muscarinic-striatal-amplifier-state-gating (blind-pre2011), nmda-corticostriatal-gain-control (blind-pre2011), noradrenergic-arousal-gating (blind-pre2011), opioid-buffer-failure (blind-pre2011), sensorimotor-striatal-gate-instability (blind-pre2011), serotonergic-dopaminergic-gain-shift (blind-pre2011), stereotypy-striatal-program-release (blind-pre2011), supersensitivity-adaptation-timecourse (blind-pre2011), temporal-gradient-threshold-kinetics (blind-pre2011).

NOTE: net_budgeted draws only the top 5 supporting edges per model; all contradicting edges are retained at 1.5x weight. BUDGET-STARVED is a real finding, not an artifact: a model that cannot muster N grounded supporting edges is genuinely weaker at this budget.
