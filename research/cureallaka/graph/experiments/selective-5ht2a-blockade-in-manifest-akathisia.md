---
id: experiment/selective-5ht2a-blockade-in-manifest-akathisia
type: experiment
schema_version: 1
title: "Selective 5-HT2A antagonist in manifest neuroleptic-induced akathisia, subjective endpoints separated"
status: active
created: 2026-08-26
last_review: 2026-08-26
---

## Purpose

E-000068 (`receptor/5ht2a CONTRIBUTES_TO phenotype/subjective-restlessness`, INFERRED) rests on one non-selective agent (mianserin, n=30, Poyurovsky 1999, pmid:10448449) plus class-level corroboration that never separates subjective from motor endpoints (Furukawa 2026 NMA, pmid:38869177). No study identified in this pass has tested a **selective** 5-HT2A probe against manifest akathisia with subjectively-rated endpoints separated from objective ones. This node specifies the missing test.

## Why the closest existing deployments do not settle it

- **ADVANCE-2** (Bugarski-Kirola et al. 2026, pmid:40181715, NCT04531982): pimavanserin 34 mg/day — a selective 5-HT2A inverse agonist/antagonist with negligible dopaminergic, muscarinic, histaminergic and adrenergic affinity — added to ongoing antipsychotics for 26 weeks, n=453 safety set, with BARS assessed at baseline and weeks 2, 14, 26. This proves the probe class is deployable and safe on antipsychotic background with akathisia ascertainment already scheduled. But the population was screened to exclude extrapyramidal-side-effect-confounded patients: mean BARS change was 0.0 in BOTH arms (floor) and treatment-emergent akathisia occurred in 0.9% vs 0.5%. Absence of manifest akathisia makes this uninformative for treatment of the phenotype — it is a null on enrollment, not on mechanism. Sponsor-funded (Acadia).
- **Cyproheptadine RCT 2026** (pmid:41670043, n=50) and **trazodone RCT 2020** (pmid:33044356): agent-level tests against manifest akathisia, but both agents retain substantial non-5HT2A activity (H1/anticholinergic; 5HT2 mixed with alpha-1), so neither isolates the receptor.

## Design

Randomised, double-blind, placebo-controlled; selective 5-HT2A antagonist/inverse agonist (pimavanserin-class) added to a stable antipsychotic in adults meeting DSM criteria for neuroleptic-induced akathisia with baseline BARS subjective-awareness and distress items ≥2. Powered (not piloted) — the akathisia add-on literature is dominated by n<60 trials, which the NMA flags as effect-inflating. Co-primary outcomes: (1) change in the two subjective BARS items; (2) change in objective BARS items, tested for DISSOCIATION — the graph's decomposition predicts these can part ways, and E-000068 implies the subjective items should respond. Mandatory sedation control: objective sedation rating as covariate and/or an active-placebo anchor arm, because somnolence is the named class adverse effect of every prior 5HT2 add-on and self-reported inner restlessness is exactly the item sedation would move.

## Outcome semantics

- Selective probe improves subjective items > objective items, sedation-controlled → SUPPORTS E-000068's component claim.
- Uniform improvement across subjective and objective items → supports a global 5-HT2A role, kills the component-specificity reading of E-000068.
- No separation from placebo with adequate power → the entire receptor-level attribution collapses back to non-5HT2A actions of the historical agents.

## Open questions

- Does any sponsor hold phase-2-grade safety data for a selective 5HT2A probe in an akathisic (EPS-active) population?
- Would regulators accept subscale-level powering on two BARS items, or is a dedicated subjective-akathisia instrument required?
- Is pimavanserin's 5-HT2C affinity low enough to keep the probe clean for this purpose, and does 2C matter independently?
> Imported 2026-09-23 from aka@8f0f42e graph/experiments/selective-5ht2a-blockade-in-manifest-akathisia.md (node id does not collide; E-00000[3-6] body references remapped to E-00006[7-9]/E-000070); per docs/HANDOFF-2026-09-23.md T1. Otherwise unchanged.
