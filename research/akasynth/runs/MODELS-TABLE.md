# Competing models (deterministic; generated 2026-10-01T15:05:38Z; arm: main)

| model | origin | edges (S/C) | net | net/edge | support | contradict | ungrounded | top profile |
|---|---|---|---|---|---|---|---|---|
| accumbens-core-shell-mismatch | loonen-stahl-2011 | 32 (26/6) | 4.145 | 0.130 | 9.17 | 5.025 | 0 | T1xOBSERVED,  T1xOBSERVED |
| adenosine-a2a-d2-gain-control | phase4-literature | 24 (20/4) | 3.04 | 0.127 | 4.57 | 1.53 | 0 | T3xOBSERVED,  T4xOBSERVED |
| striatal-mu-opioid-striosomal-signalling | phase4-literature | 20 (16/4) | 2.885 | 0.144 | 4.55 | 1.665 | 0 | T3xOBSERVED,  T3xOBSERVED |
| corticostriatal-plasticity-maintenance | phase4-literature | 21 (16/5) | 1.885 | 0.090 | 3.76 | 1.875 | 0 | T3xOBSERVED,  T4xOBSERVED |
| serotonergic-5ht2a-overdrive | phase2-literature | 16 (10/6) | 0.4 | 0.025 | 5.05 | 4.65 | 0 | T1xOBSERVED,  T1xOBSERVED |
| indirect-pathway-msn-imbalance | phase2-literature | 11 (6/5) | -1.275 | -0.116 | 2.85 | 4.125 | 0 | T1xOBSERVED,  T3xOBSERVED |
| sensorimotor-prediction-mismatch | phase2-literature | 15 (9/6) | -2.325 | -0.155 | 2.85 | 5.175 | 1 | T2xOBSERVED,  T2xOBSERVED |
| striatal-iron-d2-coupling | phase2-literature | 11 (5/6) | -2.625 | -0.239 | 3.15 | 5.775 | 0 | T1xOBSERVED,  T1xOBSERVED |
| noradrenergic-interoceptive-gain | phase2-literature | 12 (7/5) | -3.165 | -0.264 | 3.06 | 6.225 | 0 | T2xOBSERVED,  T2xOBSERVED |
| dopamine-error-inverted-u | phase2-literature | 12 (5/7) | -4.275 | -0.356 | 3.3 | 7.575 | 0 | T1xOBSERVED,  T1xOBSERVED |

Gate verdicts (constraints, not score components):

| model | G1 | G2 | G3 | G4 | G5 |
|---|---|---|---|---|---|
| accumbens-core-shell-mismatch | partial | fail | fail | pass | partial |
| adenosine-a2a-d2-gain-control | partial | partial | pass | partial | partial |
| striatal-mu-opioid-striosomal-signalling | partial | fail | partial | pass | partial |
| corticostriatal-plasticity-maintenance | partial | fail | pass | fail | partial |
| serotonergic-5ht2a-overdrive | partial | fail | partial | partial | partial |
| indirect-pathway-msn-imbalance | partial | pass | pass | partial | partial |
| sensorimotor-prediction-mismatch | partial | pass | partial | partial | partial |
| striatal-iron-d2-coupling | partial | partial | partial | partial | partial |
| noradrenergic-interoceptive-gain | partial | partial | partial | partial | partial |
| dopamine-error-inverted-u | partial | partial | pass | partial | partial |

Fairness note: raw net is edge-count-sensitive (anchor carries ~3x the edges of the
challengers); net/edge is reported beside it as a secondary lens. The formula is
unchanged — the asymmetry is disclosed, not engineered away.