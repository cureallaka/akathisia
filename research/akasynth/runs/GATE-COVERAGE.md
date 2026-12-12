# Gate-coverage matrix (deterministic; generated 2026-10-01T15:05:38Z)

Output of `tools/gate-matrix.mjs`. Cells are the models' own gate_assessments verdicts
(pass / partial / fail / SILENT for a missing assessment). No score is computed here —
gate verdicts are constraints and are reported, never added to net.

## main (knowing arm) (10 models)

| model | G1 | G2 | G3 | G4 | G5 | pass/partial/fail |
|---|---|---|---|---|---|---|
| accumbens-core-shell-mismatch | PARTIAL | FAIL | FAIL | PASS | PARTIAL | 1/2/2 |
| adenosine-a2a-d2-gain-control | PARTIAL | PARTIAL | PASS | PARTIAL | PARTIAL | 1/4/0 |
| corticostriatal-plasticity-maintenance | PARTIAL | FAIL | PASS | FAIL | PARTIAL | 1/2/2 |
| dopamine-error-inverted-u | PARTIAL | PARTIAL | PASS | PARTIAL | PARTIAL | 1/4/0 |
| indirect-pathway-msn-imbalance | PARTIAL | PASS | PASS | PARTIAL | PARTIAL | 2/3/0 |
| noradrenergic-interoceptive-gain | PARTIAL | PARTIAL | PARTIAL | PARTIAL | PARTIAL | 0/5/0 |
| sensorimotor-prediction-mismatch | PARTIAL | PASS | PARTIAL | PARTIAL | PARTIAL | 1/4/0 |
| serotonergic-5ht2a-overdrive | PARTIAL | FAIL | PARTIAL | PARTIAL | PARTIAL | 0/4/1 |
| striatal-iron-d2-coupling | PARTIAL | PARTIAL | PARTIAL | PARTIAL | PARTIAL | 0/5/0 |
| striatal-mu-opioid-striosomal-signalling | PARTIAL | FAIL | PARTIAL | PASS | PARTIAL | 1/3/1 |

Per-gate totals (main (knowing arm)):

| gate | pass | partial | fail | silent |
|---|---|---|---|---|
| G1 | 0 | 10 | 0 | 0 |
| G2 | 2 | 4 | 4 | 0 |
| G3 | 4 | 5 | 1 | 0 |
| G4 | 2 | 7 | 1 | 0 |
| G5 | 0 | 10 | 0 | 0 |

## blind (pre-2011 arm) (18 models)

| model | G1 | G2 | G3 | G4 | G5 | pass/partial/fail |
|---|---|---|---|---|---|---|
| autoreceptor-turnover-mismatch | PARTIAL | PARTIAL | PASS | PASS | PASS | 3/2/0 |
| axial-afference-postural-comparator | PARTIAL | PASS | PARTIAL | PASS | PASS | 3/2/0 |
| catecholamine-store-biphasic-urgency-gate | PASS | PASS | PASS | PASS | PASS | 5/0/0 |
| dopaminergic-compartment-state-inversion | PARTIAL | PASS | PASS | PASS | PARTIAL | 3/2/0 |
| fear-dysphoric-aversion-circuit | PARTIAL | PARTIAL | PARTIAL | PARTIAL | PARTIAL | 0/5/0 |
| gaba-restraint-of-movement-programs | PARTIAL | PARTIAL | PASS | PASS | PARTIAL | 2/3/0 |
| iron-modulated-dopaminergic-reserve | PARTIAL | PARTIAL | FAIL | PARTIAL | PASS | 1/3/1 |
| lesion-analog-mesocortical-denervation | PARTIAL | PARTIAL | PASS | PASS | PARTIAL | 2/3/0 |
| mesocortical-dopamine-urge-disinhibition | PASS | PARTIAL | PARTIAL | PASS | PARTIAL | 2/3/0 |
| muscarinic-striatal-amplifier-state-gating | PARTIAL | FAIL | PARTIAL | PARTIAL | PARTIAL | 0/4/1 |
| nmda-corticostriatal-gain-control | PASS | PARTIAL | PARTIAL | PASS | PARTIAL | 2/3/0 |
| noradrenergic-arousal-gating | PARTIAL | PASS | PASS | PASS | PARTIAL | 3/2/0 |
| opioid-buffer-failure | PARTIAL | PARTIAL | PASS | PASS | PARTIAL | 2/3/0 |
| sensorimotor-striatal-gate-instability | PARTIAL | PASS | PASS | PARTIAL | PARTIAL | 2/3/0 |
| serotonergic-dopaminergic-gain-shift | PARTIAL | PASS | PASS | PASS | PASS | 4/1/0 |
| stereotypy-striatal-program-release | PARTIAL | PASS | PARTIAL | PASS | PARTIAL | 2/3/0 |
| supersensitivity-adaptation-timecourse | PARTIAL | FAIL | PASS | PARTIAL | PARTIAL | 1/3/1 |
| temporal-gradient-threshold-kinetics | PARTIAL | PARTIAL | PARTIAL | PARTIAL | PASS | 1/4/0 |

Per-gate totals (blind (pre-2011 arm)):

| gate | pass | partial | fail | silent |
|---|---|---|---|---|
| G1 | 3 | 15 | 0 | 0 |
| G2 | 7 | 9 | 2 | 0 |
| G3 | 10 | 7 | 1 | 0 |
| G4 | 12 | 6 | 0 | 0 |
| G5 | 6 | 12 | 0 | 0 |
