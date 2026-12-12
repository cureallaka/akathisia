---
id: "hypothesis/accumbens-core-shell-mismatch"
type: hypothesis
schema_version: 1
title: "Accumbens core/shell mismatch (Loonen & Stahl 2011, + 2023 author update)"
aliases: []
status: contested
hypothesis_id: H-0001
competes_with: ["hypothesis/dopamine-error-inverted-u", "hypothesis/indirect-pathway-msn-imbalance", "hypothesis/noradrenergic-interoceptive-gain", "hypothesis/sensorimotor-prediction-mismatch", "hypothesis/serotonergic-5ht2a-overdrive", "hypothesis/striatal-iron-d2-coupling"]
explains: ["phenotype/akathisia"]
falsified_by: null
created: 2026-09-26
last_review: 2026-09-26
reviewed_by: []
---

## Claim

Akathisia = ventral-striatal dopaminergic hypofunction producing a compensatory noradrenergic overdrive of the accumbens SHELL (the only subregion with beta-adrenergic input), creating a shell/core activity mismatch that is experienced as dysphoric urge-to-move.

## Mechanism

D2 antagonism (or any route lowering mesolimbic dopaminergic tone) inhibits both accumbens core (NAcbC, response-reinforcement learning, OFC-driven reward-seeking re-entry) and shell (NAcbS, unconditioned/defensive behavior, selective infralimbic/Cg25 input). A compensatory increase of locus-coeruleus adrenergic input stimulates only the shell (beta-adrenoceptors at terminal synapses); the resulting relative overstimulation of NAcbS vs NAcbC motivates 'curious/defensive' senseless movement (the urge) while the Cg25/IL route contributes the dysphoria. SSRIs reach the same state indirectly via 5-HT2A-mediated inhibition of dopamine release; dopamine depleters directly; atypicals less via 5-HT2A blockade. Propranolol's benefit is explained by beta-adrenoceptor blockade at LC terminal fields on NAc/PFC.

## Weakest link

The load-bearing and unproven link is the compensatory noradrenergic shell-overdrive itself: no study has measured LC beta-adrenergic input to the accumbens shell in affected humans, the core/shell functional mapping is imported from animal work, and propranolol's efficacy is the only indirect human evidence — propranolol also works in non-shell accounts (e.g., peripheral/central noradrenergic arousal), so it cannot arbitrate.

## Kill condition

- PET/[11C]carfentanil-independent test: D2/D3 occupancy (state) + LC-beta-shell pathway function in the same subjects during dechallenge/rechallenge, stratified acute vs tardive
- Propranolol vs nadolol vs atenolol (beta-2-selective central penetration) — if central beta-blockade is the mechanism, atenolol (poor CNS penetration) should fail
- Withdrawal-emergent design: measure shell-weighted ventral striatal activity (fMRI/ PET) during acute-off vs tardive-off windows

## Open questions

- PASS-C: the subregional DA substrate the core/shell story needs is contested between two systematic animal studies — Marcus/Nomikos/Svensson 1996 (PMID:8866935) found potent D2 antagonists (haloperidol, raclopride) raise DA preferentially in the CORE, the inverse of the model's shell-weighted mismatch, while Tanda/Di Chiara 2015 (PMID:25345736, freely-moving microdialysis) found no preferential core effect for ANY antipsychotic and no shell preference for haloperidol — both abstracts on disk; not written as edges here (3-edge cap) but available to Pass D/E as competing contradict candidates against the shell-specificity assumption

Provenance: akasynth@22054be models/accumbens-core-shell-mismatch.json; origin: loonen-stahl-2011. Literature-grounded model with explicit kill statements; its evidence edges are not imported in this pass.
