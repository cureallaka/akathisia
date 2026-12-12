---
id: "hypothesis/serotonergic-5ht2a-overdrive"
type: hypothesis
schema_version: 1
title: "5-HT2A cortical overdrive"
aliases: []
status: contested
hypothesis_id: H-0006
competes_with: ["hypothesis/accumbens-core-shell-mismatch", "hypothesis/dopamine-error-inverted-u", "hypothesis/indirect-pathway-msn-imbalance", "hypothesis/noradrenergic-interoceptive-gain", "hypothesis/sensorimotor-prediction-mismatch", "hypothesis/striatal-iron-d2-coupling"]
explains: ["phenotype/akathisia"]
falsified_by: null
created: 2026-09-26
last_review: 2026-09-26
reviewed_by: []
---

## Claim

Akathisia is driven by serotonergic signal imbalance in which excess 5-HT2A/5-HT2C-mediated cortical and striatal excitation disrupts dopaminergic motor regulation; drugs that antagonize 5-HT2A relieve it, and drugs that raise synaptic serotonin through other receptors provoke it.

## Mechanism

The model holds that akathisia is produced when serotonergic tone is disproportionately carried by 5-HT2A/5-HT2C receptors relative to 5-HT1A-mediated inhibition. SSRIs raise synaptic serotonin and, under conditions of deficient 5-HT1A adaptation, shunt the excess onto 5-HT2A receptors on layer-V cortical glutamatergic neurons and striatal medium spiny neurons, driving glutamatergic overexcitation that suppresses and destabilizes dopaminergic regulation of motor output — the subjective restlessness without the bradykinesia of parkinsonism. Neuroleptic-induced akathisia and SSRI-induced akathisia converge here because D2 blockade and excess 5-HT2A signaling both distort the same corticostriatal gain-control loop.

The treatment signature is the model's evidence: the 5-HT2A antagonists ritanserin, mirtazapine, mianserin and trazodone relieve akathisia across open, controlled and meta-analytic settings, while serotonergic agonism (SSRI exposure) provokes a phenomenologically identical syndrome. Crucially the model predicts anticholinergics fail in acute akathisia (no muscarinic node in the circuit) and predicts passive-motion relief is invisible to it — a receptor-level account has no variable for an efference-copy/sensory-match computation, which is declared openly as the model's failing gate.

## Weakest link

The load-bearing, unproven link is the attribution itself: every controlled efficacy signal for this model comes from drugs whose 5-HT2A antagonism is entangled with α2, H1 and 5-HT2C actions, while the one selective 5-HT2 agent (ritanserin) has only a 10-patient single-blind series behind it. '5-HT2A antagonists relieve akathisia' is reasonably supported; 'excess 5-HT2A signaling causes akathisia' — the causal inversion the model requires — has no clean pharmacological evidence at all, and the mirtazapine paradox (raises serotonin, treats akathisia) actively strains the naive version.

## Kill condition

- Placebo-controlled RCT of a selective 5-HT2A inverse agonist (clinical-stage agent without α2/H1 activity) versus mirtazapine in acute antipsychotic-induced akathisia: a clean 5-HT2A agent matching mirtazapine proves the receptor attribution; its failure indicts the model.
- Cross-sectional [18F]altanserin PET measuring cortical 5-HT2A availability in antipsychotic-treated patients with versus without akathisia, controlling for D2 occupancy: elevated 5-HT2A signaling in the akathisia group would supply the missing causal evidence.
- m-Chlorophenylpiperazine (5-HT2 agonist) challenge in patients with remitted akathisia versus matched controls under blinded conditions: dose-dependent re-emergence of akathisia symptoms would directly test the 5-HT2A overdrive premise.
- SSRI rechallenge in SSRI-induced akathisia survivors randomized to co-treatment with a selective 5-HT2A antagonist versus placebo: protection from re-emergence would establish necessity of 5-HT2A signaling in the triggered state.

## Open questions

- PASS-C: the model's G5 verdict calls reserpine/tetrabenazine 'accommodable' via serotonin depletion, but serotonin-depleting triggers CAUSING akathisia is a polarity contradiction for a 5-HT2A-overdrive mechanism (depleting the transmitter should reduce 5-HT2A drive, not cause the syndrome); the strongest cached grounding for depleter-triggered akathisia is PMID:16476934 (tetrabenazine RCT), whose abstract is not cached in evidence/abstracts — confirm induction direction from full text before promoting to an edge

Provenance: akasynth@22054be models/serotonergic-5ht2a-overdrive.json; origin: phase2-literature. Literature-grounded model with explicit kill statements; its evidence edges are not imported in this pass.
