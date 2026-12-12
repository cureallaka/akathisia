# akasynth run report — 2026-10-01T15:05:38Z

## MAIN arm

| model | origin | net | ungrounded | violations | gates |
|---|---|---|---|---|---|
| accumbens-core-shell-mismatch | loonen-stahl-2011 | 4.145 | 0 | 0 | G1:partial G2:fail G3:fail G4:pass G5:partial G6:partial G7:fail G8:partial G9:pass G10:partial G11:partial |
| adenosine-a2a-d2-gain-control | phase4-literature | 3.04 | 0 | 0 | G1:partial G2:partial G3:pass G4:partial G5:partial G6:partial G7:partial G8:pass G9:partial G10:partial G11:partial |
| striatal-mu-opioid-striosomal-signalling | phase4-literature | 2.885 | 0 | 0 | G1:partial G2:fail G3:partial G4:pass G5:partial G6:partial G7:fail G8:pass G9:partial G10:partial G11:fail |
| corticostriatal-plasticity-maintenance | phase4-literature | 1.885 | 0 | 0 | G1:partial G2:fail G3:pass G4:fail G5:partial G6:partial G7:pass G8:fail G9:partial G10:fail G11:partial |
| serotonergic-5ht2a-overdrive | phase2-literature | 0.4 | 0 | 0 | G1:partial G2:fail G3:partial G4:partial G5:partial G6:partial G7:partial G8:fail G9:partial G10:partial G11:partial |
| indirect-pathway-msn-imbalance | phase2-literature | -1.275 | 0 | 0 | G1:partial G2:pass G3:pass G4:partial G5:partial G6:partial G7:pass G8:partial G9:partial G10:partial G11:partial |
| sensorimotor-prediction-mismatch | phase2-literature | -2.325 | 1 | 0 | G1:partial G2:pass G3:partial G4:partial G5:partial G6:partial G7:partial G8:fail G9:partial G10:pass G11:partial |
| striatal-iron-d2-coupling | phase2-literature | -2.625 | 0 | 0 | G1:partial G2:partial G3:partial G4:partial G5:partial G6:partial G7:pass G8:pass G9:partial G10:partial G11:fail |
| noradrenergic-interoceptive-gain | phase2-literature | -3.165 | 0 | 0 | G1:partial G2:partial G3:partial G4:partial G5:partial G6:fail G7:fail G8:fail G9:fail G10:partial G11:partial |
| dopamine-error-inverted-u | phase2-literature | -4.275 | 0 | 0 | G1:partial G2:partial G3:pass G4:partial G5:partial G6:partial G7:pass G8:partial G9:partial G10:fail G11:partial |

## BLIND (pre-2011) arm

| model | origin | net | ungrounded | violations | gates |
|---|---|---|---|---|---|
| gaba-restraint-of-movement-programs | phase1-blind | 2.025 | 0 | 0 | G1:partial G2:partial G3:pass G4:pass G5:partial |
| lesion-analog-mesocortical-denervation | phase1-blind | 0.385 | 0 | 0 | G1:partial G2:partial G3:pass G4:pass G5:partial |
| serotonergic-dopaminergic-gain-shift | phase1-blind | -0.025 | 0 | 0 | G1:partial G2:pass G3:pass G4:pass G5:pass |
| axial-afference-postural-comparator | phase1-blind | -0.14 | 0 | 0 | G1:partial G2:pass G3:partial G4:pass G5:pass |
| stereotypy-striatal-program-release | phase1-blind | -0.375 | 0 | 0 | G1:partial G2:pass G3:partial G4:pass G5:partial |
| catecholamine-store-biphasic-urgency-gate | phase1-blind | -0.525 | 0 | 0 | G1:pass G2:pass G3:pass G4:pass G5:pass |
| temporal-gradient-threshold-kinetics | phase1-blind | -0.7 | 0 | 0 | G1:partial G2:partial G3:partial G4:partial G5:pass |
| sensorimotor-striatal-gate-instability | phase1-blind | -1.195 | 0 | 0 | G1:partial G2:pass G3:pass G4:partial G5:partial |
| iron-modulated-dopaminergic-reserve | phase1-blind | -1.45 | 1 | 0 | G1:partial G2:partial G3:fail G4:partial G5:pass |
| dopaminergic-compartment-state-inversion | phase1-blind | -1.61 | 0 | 0 | G1:partial G2:pass G3:pass G4:pass G5:partial |
| opioid-buffer-failure | phase1-blind | -1.715 | 0 | 0 | G1:partial G2:partial G3:pass G4:pass G5:partial |
| mesocortical-dopamine-urge-disinhibition | phase1-blind | -2.075 | 0 | 0 | G1:pass G2:partial G3:partial G4:pass G5:partial |
| noradrenergic-arousal-gating | phase1-blind | -2.25 | 0 | 0 | G1:partial G2:pass G3:pass G4:pass G5:partial |
| autoreceptor-turnover-mismatch | phase1-blind | -2.375 | 0 | 0 | G1:partial G2:partial G3:pass G4:pass G5:pass |
| nmda-corticostriatal-gain-control | phase1-blind | -2.855 | 0 | 0 | G1:pass G2:partial G3:partial G4:pass G5:partial |
| supersensitivity-adaptation-timecourse | phase1-blind | -2.95 | 0 | 0 | G1:partial G2:fail G3:pass G4:partial G5:partial |
| muscarinic-striatal-amplifier-state-gating | phase1-blind | -3.05 | 0 | 0 | G1:partial G2:fail G3:partial G4:partial G5:partial |
| fear-dysphoric-aversion-circuit | phase1-blind | -4 | 0 | 0 | G1:partial G2:partial G3:partial G4:partial G5:partial |

## Experiments (5)
- **beta-blocker-cns-penetration-dissociation** (accumbens-core-shell-mismatch vs noradrenergic-arousal accounts vs peripheral beta-2 accounts): Adequately powered double-blind RCT of propranolol vs atenolol (BBB-impermeant, beta-1 selective) vs placebo in acute antipsychotic-induced akathisia, with pharmacokinetic verification of CNS exposure, to settle whether the anti-akathisia action of beta-blockade is central or peripheral — and by extension whether the load-bearing claim of shell-noradrenergic-overdrive models is testable at all.
- **mirtazapine-5ht2a-occupancy-attribution** (serotonergic-5ht2a-overdrive vs accumbens-core-shell-mismatch vs noradrenergic-interoceptive-gain): [18F]altanserin 5-HT2A binding-potential PET before and during low-dose mirtazapine treatment (the top-ranked NMA regimen) in acute antipsychotic-induced akathisia, correlating achieved cortical 5-HT2A occupancy with symptom change, to test whether 5-HT2A blockade is the operative anti-akathisia mechanism or whether the relief rides on mirtazapine's alpha2/H1 actions — the causal-inversion problem the serotonergic model has never cleanly faced.
- **passive-motion-kinematics-urge-dissociation** (sensorimotor-prediction-mismatch vs accumbens-core-shell-mismatch vs noradrenergic-interoceptive-gain): Blinded matched-kinematics passive-motion paradigm with continuous urge ratings — rest vs self-generated movement vs robotic passive motion matched to each patient's own spontaneous movement kinematics vs kinematics-mismatched sham — across active, pseudoakathisic, remitted and treated-control groups under double-blind propranolol/placebo crossover, turning the pathognomonic but never-controlled Gate-2 relief phenomenon into a laboratory measurement that arbitrates the comparator, motivational and afferent-gain accounts.
- **striatal-iron-qsm-sign-test** (striatal-iron-d2-coupling vs dopamine-error-inverted-u vs accumbens-core-shell-mismatch): Quantitative susceptibility mapping and R2* mapping of basal-ganglia iron in acute-akathisia, tardive-akathisia, antipsychotic-treated-unaffected and drug-naive groups, with scan-day serum ferritin/iron, to measure the sign of CENTRAL striatal iron in akathisia for the first time — the measurement whose absence makes the iron model's two arms unfalsifiable-in-practice and inverts the meaning of every peripheral iron correlation.
- **tardive-dopamine-tone-pet-challenge** (dopamine-error-inverted-u vs accumbens-core-shell-mismatch vs indirect-pathway-msn-imbalance): Amphetamine-challenge [11C]raclopride PET plus a blinded single-dose methylphenidate clinical arm, in tardive-akathisia vs acute-akathisia vs treated-unaffected patients on stable antipsychotic regimens, to measure effective evoked striatal dopamine tone in the tardive state for the first time — directly testing which limb of the inverted-U the tardive state actually occupies.