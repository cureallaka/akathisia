---
id: "hypothesis/striatal-iron-d2-coupling"
type: hypothesis
schema_version: 1
title: "Striatal iron-D2 coupling: competing deficiency and deposition stories"
aliases: []
status: contested
hypothesis_id: H-0007
competes_with: ["hypothesis/accumbens-core-shell-mismatch", "hypothesis/dopamine-error-inverted-u", "hypothesis/indirect-pathway-msn-imbalance", "hypothesis/noradrenergic-interoceptive-gain", "hypothesis/sensorimotor-prediction-mismatch", "hypothesis/serotonergic-5ht2a-overdrive"]
explains: ["phenotype/akathisia"]
falsified_by: null
created: 2026-09-26
last_review: 2026-09-26
reviewed_by: []
---

## Claim

Akathisia arises when iron-dysregulated striatal dopaminergic signaling drops below an initiation threshold — deficiency lowering D2 receptor availability (peripheral-iron story) versus neuroleptic-driven chelation and basal-ganglia iron deposition poisoning dopaminergic signaling from the other direction (Gold-Lenox counter-story) — with both arms carried, not harmonized.

## Mechanism

Deficiency arm: iron is a required cofactor for tyrosine hydroxylase and for normal striatal D2 receptor expression (rodent iron deficiency selectively downregulates striatal D2/D1 density), so low iron lowers D2-mediated gain; acute D2 antagonism or depletion then drives effective D2 signaling below a threshold that presents as the urge-to-move, which explains why the ferritin/iron correlates appear in BOTH acute and chronic akathisia subgroups (Schoretsanitis 2020) and why susceptibility is interindividually variable and partly genetic (Ahmadi 2026: pooled OR 1.73 for neurotransmitter-pathway variants, lower ferritin SMD -0.59). Deposition arm (the counter-story carried as a competing edge): neuroleptics chelate iron, mobilize it from peripheral stores, and deposit it in the basal ganglia (Gold & Lenox 1995), so low serum iron in akathisia patients may be a downstream readout of peripheral mobilization accompanying CENTRAL iron excess; basal-ganglia iron excess catalyzes catecholamine redox cycling and progressive striatal dysfunction, the same iron-excess biology established for Hallervorden-Spatz and Parkinsonian movement disorders. Under the deposition arm, the tardive paradox gets its one iron-arm explanation: in the late state, symptoms are driven by catecholamine-turnover-dependent oxidative signaling in an iron-loaded basal ganglia, so catecholamine depleters (reserpine 87%, tetrabenazine 58% in Burke's tardive series) reduce the toxic turnover and help, while peripheral iron status diverges from central iron entirely — which is precisely Gold & Lenox's warning that serum ferritin is not the relevant variable and supplementation could be adverse. The two arms are NOT merged: they disagree on whether iron supplementation should help (deficiency) or harm over the long run (deposition), on the sign of central striatal iron in akathisia, and on whether the peripheral iron correlation is cause or epiphenomenon.

## Weakest link

The load-bearing and unproven link is the sign and magnitude of CENTRAL striatal iron in akathisia: the entire deficiency arm rests on peripheral serum iron/ferritin correlations of small effect that did not survive random-effects modeling for ferritin (Schoretsanitis) and rest on one biomarker study (Ahmadi), while Gold & Lenox document a mechanism (neuroleptic iron chelation and basal-ganglia deposition) that predicts these same peripheral measures are inversely related to brain iron — and as of that review no study had measured brain iron in akathisia at all; the two arms make opposite supplementation predictions and the model's core iron claim is currently unfalsifiable-in-practice without direct CNS iron measurement.

## Kill condition

- Quantitative susceptibility mapping / R2* MRI of basal ganglia iron in matched groups: antipsychotic-treated-with-akathisia (acute and tardive separately), treated-without-akathisia, and drug-naive — deficiency arm predicts LOW striatal iron in akathisia; deposition arm predicts HIGH iron, highest in tardive; a null QSM difference or a serum/central sign inversion kills one arm each.
- Ferritin-stratified (e.g., <50 ng/mL) double-blind RCT of oral iron vs placebo in acute AIA with 12-month tardive-akathisia incidence follow-up: deficiency arm predicts symptomatic benefit and no tardive excess; deposition arm predicts null benefit and elevated long-term risk.
- [11C]raclopride or [18F]fallypride D2-availability PET in iron-deficient vs iron-replete antipsychotic-treated patients: predicts lower D2 availability in the iron-deficient group, with akathisia incidence tracking the combination (deficiency x occupancy interaction).
- Cerebrospinal fluid ferritin/transferrin in acute vs tardive akathisia with prospectively recorded response to tetrabenazine: deposition arm predicts CSF iron-axis markers higher in tardive cases and predictive of depleter response; null CSF differences demote the deposition arm to unmeasurable speculation.

## Open questions



Provenance: akasynth@22054be models/striatal-iron-d2-coupling.json; origin: phase2-literature. Literature-grounded model with explicit kill statements; its evidence edges are not imported in this pass.
