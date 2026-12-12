# Three-metric cross-arm comparison — main arm (knowing models) + blind arm (pre-2011 models)

Deterministic output of `tools/score-all.mjs --metrics --cross`. No agent wrote a score.

**Metric 1 — ACCUMULATED (`net_raw`):** Σ over ALL grounded edges (supports − 1.5×contradicts). Measures total evidence assembled; confounded by curation effort.
**Metric 2 — EFFORT-NEUTRAL (PRIMARY, `net_EN`):** top-N_S supports + top-N_C contradicts (1.5×), per-side caps N_S = 5 = min grounded-support count and N_C = 2 = min grounded-contradict count across the compared 25 models. Measures best-evidence-per-model with both curation channels capped.
**Metric 3 — TOP-SUPPORT QUALITY (`TSQ`):** mean w(tier)·m(epistemic) of each model's top-5 grounded supporting edges (denominator min(5, available)). Measures the strength of a model's best evidence, independent of quantity.
**Sensitivity — single-N (`net_EN_singleN`):** both sides capped at N = 2 = min over all support AND contradict counts (the brief's literal single-N reading).

| model | arm | ACC (net_raw) | net_EN (PRIMARY) | net_EN single-N | TSQ (top-5 mean) | survivor (net_EN > 0) |
|---|---|---|---|---|---|---|
| accumbens-core-shell-mismatch | main | 4.145 | **1.85** | -0.55 | 0.88 (n=5) | yes |
| lesion-analog-mesocortical-denervation | blind-pre2011 | 0.385 | **1.3** | 0.35 | 0.53 (n=5) | yes |
| serotonergic-5ht2a-overdrive | main | 0.4 | **1.3** | -0.55 | 0.77 (n=5) | yes |
| gaba-restraint-of-movement-programs | blind-pre2011 | 2.025 | **1.215** | 0.245 | 0.534 (n=5) | yes |
| iron-modulated-dopaminergic-reserve | blind-pre2011 | -1.45 | **0.7** | -0.45 | 0.41 (n=5) | yes |
| noradrenergic-arousal-gating | blind-pre2011 | -2.25 | **0.5** | -0.65 | 0.52 (n=5) | yes |
| temporal-gradient-threshold-kinetics | blind-pre2011 | -0.7 | **0.325** | -0.825 | 0.41 (n=5) | yes |
| dopamine-error-inverted-u | main | -4.275 | **0.3** | -1 | 0.66 (n=5) | yes |
| serotonergic-dopaminergic-gain-shift | blind-pre2011 | -0.025 | **0.275** | -0.875 | 0.49 (n=5) | yes |
| stereotypy-striatal-program-release | blind-pre2011 | -0.375 | **0.225** | -0.825 | 0.39 (n=5) | yes |
| axial-afference-postural-comparator | blind-pre2011 | -0.14 | **0.15** | -0.8 | 0.42 (n=5) | yes |
| striatal-iron-d2-coupling | main | -2.625 | **0.15** | -1 | 0.63 (n=5) | yes |
| opioid-buffer-failure | blind-pre2011 | -1.715 | **0.125** | -0.825 | 0.37 (n=5) | yes |
| sensorimotor-striatal-gate-instability | blind-pre2011 | -1.195 | **0.1** | -0.85 | 0.53 (n=5) | yes |
| catecholamine-store-biphasic-urgency-gate | blind-pre2011 | -0.525 | **0** | -0.95 | 0.42 (n=5) | no |
| supersensitivity-adaptation-timecourse | blind-pre2011 | -2.95 | **-0.05** | -1.2 | 0.41 (n=5) | no |
| dopaminergic-compartment-state-inversion | blind-pre2011 | -1.61 | **-0.065** | -0.825 | 0.332 (n=5) | no |
| noradrenergic-interoceptive-gain | main | -3.165 | **-0.25** | -1.6 | 0.55 (n=5) | no |
| nmda-corticostriatal-gain-control | blind-pre2011 | -2.855 | **-0.35** | -0.95 | 0.35 (n=5) | no |
| indirect-pathway-msn-imbalance | main | -1.275 | **-0.4** | -1.55 | 0.52 (n=5) | no |
| autoreceptor-turnover-mismatch | blind-pre2011 | -2.375 | **-0.45** | -1.4 | 0.42 (n=5) | no |
| sensorimotor-prediction-mismatch | main | -2.325 | **-0.65** | -1.6 | 0.47 (n=5) | no |
| fear-dysphoric-aversion-circuit | blind-pre2011 | -4 | **-1.1** | -1.85 | 0.29 (n=5) | no |
| mesocortical-dopamine-urge-disinhibition | blind-pre2011 | -2.075 | **-1.1** | -1.85 | 0.29 (n=5) | no |
| muscarinic-striatal-amplifier-state-gating | blind-pre2011 | -3.05 | **-1.1** | -1.85 | 0.29 (n=5) | no |

## Ranks (run 2 published baseline → run 3)

| model | arm | rank run2 (net_budgeted, published) | rank ACC | rank EN (PRIMARY) | rank TSQ | Δ run2→EN |
|---|---|---|---|---|---|---|
| accumbens-core-shell-mismatch | main | 17 | 1 | **1** | 1 | ↑ 16 |
| lesion-analog-mesocortical-denervation | blind-pre2011 | 1 | 4 | **2** | 7 | ↓ 1 |
| serotonergic-5ht2a-overdrive | main | 20 | 3 | **3** | 2 | ↑ 17 |
| gaba-restraint-of-movement-programs | blind-pre2011 | 3 | 2 | **4** | 6 | ↓ 1 |
| iron-modulated-dopaminergic-reserve | blind-pre2011 | 9 | 12 | **5** | 16 | ↑ 4 |
| noradrenergic-arousal-gating | blind-pre2011 | 5 | 16 | **6** | 10 | ↓ 1 |
| temporal-gradient-threshold-kinetics | blind-pre2011 | 7 | 9 | **7** | 18 | 0 |
| dopamine-error-inverted-u | main | 25 | 25 | **8** | 3 | ↑ 17 |
| serotonergic-dopaminergic-gain-shift | blind-pre2011 | 6 | 5 | **9** | 11 | ↓ 3 |
| stereotypy-striatal-program-release | blind-pre2011 | 4 | 7 | **10** | 19 | ↓ 6 |
| axial-afference-postural-comparator | blind-pre2011 | 8 | 6 | **11** | 14 | ↓ 3 |
| striatal-iron-d2-coupling | main | 22 | 19 | **12** | 4 | ↑ 10 |
| opioid-buffer-failure | blind-pre2011 | 11 | 14 | **13** | 20 | ↓ 2 |
| sensorimotor-striatal-gate-instability | blind-pre2011 | 2 | 10 | **14** | 8 | ↓ 12 |
| catecholamine-store-biphasic-urgency-gate | blind-pre2011 | 10 | 8 | **15** | 15 | ↓ 5 |
| supersensitivity-adaptation-timecourse | blind-pre2011 | 14 | 21 | **16** | 17 | ↓ 2 |
| dopaminergic-compartment-state-inversion | blind-pre2011 | 12 | 13 | **17** | 22 | ↓ 5 |
| noradrenergic-interoceptive-gain | main | 24 | 23 | **18** | 5 | ↑ 6 |
| nmda-corticostriatal-gain-control | blind-pre2011 | 16 | 20 | **19** | 21 | ↓ 3 |
| indirect-pathway-msn-imbalance | main | 21 | 11 | **20** | 9 | ↑ 1 |
| autoreceptor-turnover-mismatch | blind-pre2011 | 15 | 18 | **21** | 13 | ↓ 6 |
| sensorimotor-prediction-mismatch | main | 23 | 17 | **22** | 12 | ↑ 1 |
| fear-dysphoric-aversion-circuit | blind-pre2011 | 18 | 24 | **23** | 23 | ↓ 5 |
| mesocortical-dopamine-urge-disinhibition | blind-pre2011 | 19 | 15 | **24** | 24 | ↓ 5 |
| muscarinic-striatal-amplifier-state-gating | blind-pre2011 | 13 | 22 | **25** | 25 | ↓ 12 |

## Rank changes run 2 → run 3 (primary metric) and their attribution

The run-2 baseline is the published net_budgeted ranking (supports capped at N=5, ALL contradicts retained at 1.5×) from `runs/budget-scores.json` (run-2 artifact, not recomputed). The run-3 primary changes TWO rules at once, per pre-registration: (i) contradictions are capped at top-N_C as well as supports (effort-neutral on both channels), and (ii) the blind arm's contradiction evidence base was extended by the run-3 Pass C pass (pre-2011 only). Blind-arm rank changes therefore combine (i)+(ii); main-arm rank changes are attributable to (i) alone, since main-arm edges were not touched.

- **dopamine-error-inverted-u** (main): run2 #25 → run3 EN #8 (up 17).
- **serotonergic-5ht2a-overdrive** (main): run2 #20 → run3 EN #3 (up 17).
- **accumbens-core-shell-mismatch** (main): run2 #17 → run3 EN #1 (up 16).
- **muscarinic-striatal-amplifier-state-gating** (blind-pre2011): run2 #13 → run3 EN #25 (down 12).
- **sensorimotor-striatal-gate-instability** (blind-pre2011): run2 #2 → run3 EN #14 (down 12).
- **striatal-iron-d2-coupling** (main): run2 #22 → run3 EN #12 (up 10).
- **noradrenergic-interoceptive-gain** (main): run2 #24 → run3 EN #18 (up 6).
- **autoreceptor-turnover-mismatch** (blind-pre2011): run2 #15 → run3 EN #21 (down 6).
- **stereotypy-striatal-program-release** (blind-pre2011): run2 #4 → run3 EN #10 (down 6).
- **catecholamine-store-biphasic-urgency-gate** (blind-pre2011): run2 #10 → run3 EN #15 (down 5).
- **dopaminergic-compartment-state-inversion** (blind-pre2011): run2 #12 → run3 EN #17 (down 5).
- **fear-dysphoric-aversion-circuit** (blind-pre2011): run2 #18 → run3 EN #23 (down 5).
- **mesocortical-dopamine-urge-disinhibition** (blind-pre2011): run2 #19 → run3 EN #24 (down 5).
- **iron-modulated-dopaminergic-reserve** (blind-pre2011): run2 #9 → run3 EN #5 (up 4).
- **axial-afference-postural-comparator** (blind-pre2011): run2 #8 → run3 EN #11 (down 3).
- **nmda-corticostriatal-gain-control** (blind-pre2011): run2 #16 → run3 EN #19 (down 3).
- **serotonergic-dopaminergic-gain-shift** (blind-pre2011): run2 #6 → run3 EN #9 (down 3).
- **opioid-buffer-failure** (blind-pre2011): run2 #11 → run3 EN #13 (down 2).
- **supersensitivity-adaptation-timecourse** (blind-pre2011): run2 #14 → run3 EN #16 (down 2).
- **indirect-pathway-msn-imbalance** (main): run2 #21 → run3 EN #20 (up 1).
- **sensorimotor-prediction-mismatch** (main): run2 #23 → run3 EN #22 (up 1).
- **gaba-restraint-of-movement-programs** (blind-pre2011): run2 #3 → run3 EN #4 (down 1).
- **lesion-analog-mesocortical-denervation** (blind-pre2011): run2 #1 → run3 EN #2 (down 1).
- **noradrenergic-arousal-gating** (blind-pre2011): run2 #5 → run3 EN #6 (down 1).
