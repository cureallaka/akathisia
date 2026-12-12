---
id: "hypothesis/indirect-pathway-msn-imbalance"
type: hypothesis
schema_version: 1
title: "Indirect-pathway MSN imbalance with thalamo-cerebellar readout"
aliases: []
status: contested
hypothesis_id: H-0003
competes_with: ["hypothesis/accumbens-core-shell-mismatch", "hypothesis/dopamine-error-inverted-u", "hypothesis/noradrenergic-interoceptive-gain", "hypothesis/sensorimotor-prediction-mismatch", "hypothesis/serotonergic-5ht2a-overdrive", "hypothesis/striatal-iron-d2-coupling"]
explains: ["phenotype/akathisia"]
falsified_by: null
created: 2026-09-26
last_review: 2026-09-26
reviewed_by: []
---

## Claim

Akathisia is an urge-generating prediction error produced when the striatal direct/indirect MSN balance is unbalanced in either direction, read out as thalamo-cerebellar metabolic signature; acute akathisia is a reversible pharmacological imbalance of that circuit while tardive akathisia is a structural sensitization/loss within the enkephalinergic (preproenkephalin) MSN population, which is why the same circuit flips its drug response.

## Mechanism

The striatum sets a direct-pathway (D1-MSN, movement-facilitating) vs indirect-pathway (D2-MSN, preproenkephalin-expressing, movement-suppressing) balance; anything that pushes the indirect pathway relatively overactive — D2 antagonism, partial-agonist functional antagonism at high occupancy, or transmitter depletion — yields the akathisia state, and so does D1 blockade on the direct side, which is why selective D1 and D2 antagonists BOTH induce the syndrome. The metabolic signature follows the anatomy: MSN-level overdrive of the putamen (bilateral putaminal hypermetabolism in the aripiprazole case) coexists with hypometabolism at the output-relay nodes the indirect pathway overinhibits (thalamus and cerebellum in the olanzapine case), because FDG-PET reads node-specific neuronal activity, not a single global direction. The occupancy window (antipsychotic effect near 70% D2 occupancy, extrapyramidal effects above ~80%) marks where the balance tips; partial agonists at high occupancy behave as functional antagonists and enter the same window. The tardive reversal is a property of the substrate, not an annotation: chronic blockade imposes sustained indirect-MSN overdrive that damages or resets the vulnerable enkephalinergic MSN population — rodent work shows haloperidol causes a loss of c-Fos+ preproenkephalin+ neurons in ventral striatum that is preventable (acetaminophen, an anti-inflammatory/antioxidant), establishing that the indirect-MSN population is a physical, lasting lesion site. Once that population is sensitized/lost, the drug is no longer needed to maintain the imbalance: withdrawal restores transmitter release against a structurally altered postsynaptic balance and symptoms WORSEN (withdrawal-emergent), while catecholamine depleters (reserpine 87%, tetrabenazine 58% in tardive series) reduce the transmitter drive through the now-aberrant circuit and suppress it. Acute akathisia, by contrast, lives entirely in the pharmacological term of the balance and therefore remits on dose reduction. The reversal is thus produced by which component carries the pathology — drug-driven imbalance (acute) versus drug-induced circuit change (tardive) — not by any per-drug property.

## Weakest link

The load-bearing and unproven link is the identification of the tardive substrate with a structurally sensitized/damaged preproenkephalin-indirect-MSN population: the only direct evidence is a rodent c-Fos/PPE finding (with an unresolved exact citation) and its acetaminophen protection, which has never been replicated or translated; everything about withdrawal-emergent worsening and depleter benefit hangs on this single unproven structural claim — and both PET cases are n=1, incidental scans, with opposite-direction regional findings that the model survives only by assigning them to different circuit nodes.

## Kill condition

- Prospective [18F]FDG-PET (or arterial-spin/1H-MRS) in incident acute-akathisia cases and matched exposed controls, pre-specified putamen vs thalamus/cerebellum ROIs: the model requires putaminal hypermetabolism WITH thalamic/cerebellar hypometabolism in the same patients; putaminal hypometabolism in active akathisia falsifies the direction claim.
- Longitudinal FDG-PET plus behavioral testing across antipsychotic withdrawal in tardive akathisia (predicted: putaminal metabolic signature persists or paradoxically increases as symptoms worsen) vs acute akathisia withdrawal (predicted: rapid putaminal normalization with symptom resolution) — same scan, opposite trajectories is the model's central falsifiable signature.
- Haloperidol-challenge rodent study with/without acetaminophen (or another anti-inflammatory antioxidant) testing whether PPE+ MSN loss predicts which animals develop depleter-responsive (tetrabenazine-suppressible) restlessness rather than acute self-limited akathisia — converting the acetaminophen finding from anecdote into a causal substrate test.
- Occupancy-imaging crossover: measure D2 occupancy ([11C]raclopride) plus FDG putamen/thalamus in patients on quetiapine/sertindole (flat akathisia curves) vs high-akathisia agents at matched occupancy: if the metabolic imbalance signature is present only in the akathisiogenic group at matched occupancy, imbalance — not occupancy alone — is confirmed; if the signature is absent in both, the model loses its human in-vivo correlate.

## Open questions



Provenance: akasynth@22054be models/indirect-pathway-msn-imbalance.json; origin: phase2-literature. Literature-grounded model with explicit kill statements; its evidence edges are not imported in this pass.
