---
id: "hypothesis/noradrenergic-interoceptive-gain"
type: hypothesis
schema_version: 1
title: "Interoceptive noradrenergic gain"
aliases: []
status: contested
hypothesis_id: H-0004
competes_with: ["hypothesis/accumbens-core-shell-mismatch", "hypothesis/dopamine-error-inverted-u", "hypothesis/indirect-pathway-msn-imbalance", "hypothesis/sensorimotor-prediction-mismatch", "hypothesis/serotonergic-5ht2a-overdrive", "hypothesis/striatal-iron-d2-coupling"]
explains: ["phenotype/akathisia"]
falsified_by: null
created: 2026-09-26
last_review: 2026-09-26
reviewed_by: []
---

## Claim

Akathisia's urge is amplified — and in part generated — by beta-adrenergic interoceptive afference from a hyperaroused sympathetic periphery being incorporated into body-awareness, which is why beta-blockers of either receptor subtype relieve it regardless of whether they penetrate the brain.

## Mechanism

Central disruption (dopaminergic or serotonergic) creates a raw sense of motor unrest, but its dysphoric amplitude is set by noradrenergic arousal: locus coeruleus/sympathetic activation drives cardiac, visceral and muscular adrenergic signals whose afferent traffic is integrated (insula, cingulate) into the felt body. In akathisia this afference is misweighted — noisy interoceptive gain makes internal signals read as 'movement needed'. Beta-adrenergic antagonists therefore relieve akathisia by turning down the gain of the afferent channel, not by fixing the dopaminergic lesion. The evidence pattern is the argument: hydrophilic, poorly brain-penetrant nadolol works (slowly); the beta-2-specific, peripherally restricted ICI 118,551 works; the beta-1-selective betaxolol matches propranolol in a double-blind crossover; metoprolol works. The model reads this as site-agnostic afferent attenuation — any beta blockade anywhere in the loop lowers the signal.

The model explicitly refuses to harmonize its two inconsistencies: (1) Central-vs-peripheral — nadolol's slow onset 'suggesting a central site' (Adler 1991) is equally consistent with slow peripheral receptor/compartment kinetics and dose accumulation; the model carries both readings and predicts a decisive dissociation only from plasma-verified, receptor-occupancy-controlled comparisons. (2) Beta-1-vs-beta-2 — both subtypes working rules out any single-subtype central story; the model's resolution is that the operative target is the afferent traffic itself, which both subtypes jointly carry (vascular/visceral beta-1, muscular/bronchial beta-2). Sotalol's failure inside the same open series that validated betaxolol is carried as a live anomaly, not explained away — possibly a class-III K+-channel or pharmacokinetic idiosyncrasy, possibly a fatal leak.

## Weakest link

The load-bearing, unproven link is the interoceptive-gain claim itself: no cited study has directly manipulated or measured adrenergic afferent signaling in akathisia, and the pharmacology the model must reconcile is internally contradictory — hydrophilic nadolol works slowly, hydrophilic sotalol fails outright, peripherally restricted ICI 118,551 works, and lipophilic agents work fast — a pattern the model survives only by invoking unmeasured kinetic and compartment arguments. Compounding this, the intervention evidence is fragile (propranolol fails NMA sensitivity analysis; B6 matches propranolol with no dose-response), so the noradrenergic component may be neither necessary nor sufficient for the syndrome.

## Kill condition

- Double-blind crossover of nadolol versus propranolol versus placebo with plasma-level verification and simultaneous central (EEG, pupilometry) and peripheral (MSA, HRV, baroreflex) autonomic monitoring: if antiakathisia onset tracks plasma/tissue occupancy regardless of brain penetration, the peripheral-afference reading wins; if it tracks CNS penetration markers, the model dies.
- Formal placebo-controlled RCT of a peripherally restricted beta-2 antagonist (ICI 118,551-class) versus betaxolol in unselected acute akathisia: equal efficacy of a non-brain-penetrant agent would establish the afferent site and reconcile the nadolol/sotalol conflict from outside.
- Sotalol replication at verified therapeutic plasma concentrations in akathisia non-responders to nadolol: distinguishes true pharmacodynamic inefficacy from under-dosing, closing the model's largest unexplained anomaly.
- Sympathetic challenge test in remitted akathisia patients (cold pressor or yohimbine, blinded): dose-dependent re-emergence of the urge under provoked adrenergic afference would directly demonstrate gain causality; absence would confine beta-blocker benefit to motor tremor suppression.
- Quantified urge ratings during active movement, passive motion and rest, with and without beta-blockade, in the same patients: tests whether adrenergic gain modulates specifically the passive-motion (mismatch) state or all movement states, separating this model from the sensorimotor-comparator account.

## Open questions



Provenance: akasynth@22054be models/noradrenergic-interoceptive-gain.json; origin: phase2-literature. Literature-grounded model with explicit kill statements; its evidence edges are not imported in this pass.
