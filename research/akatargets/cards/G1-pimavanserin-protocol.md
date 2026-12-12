# G1 — TIER-1C SLOT 1 GATE PROTOCOL: pimavanserin 34 mg add-on RCT in antipsychotic-treated akathisia

**Task G1 · sprint 2 · 2026-11-28 · Operationalizes the Tier-1C #1 gate (02-hierarchy-v1.md §T1-1, ladder #5; kill conditions per P2e §4 / V1 §6).** This is the protocol SPEC the gate decision is pre-registered against — design decisions are asserted here; every NEW factual claim is verified in §13. Program facts are reused as registered (no re-litigation). This card is **not** a claim that the trial will run; it is the one-gate specification that the hierarchy's Tier-1C slot 1 stands or falls on.

---

## 1. What this experiment is gate FOR

Under the P3a audit, 5-HT2A inverse agonism is Tier-1C #1 — conditionally occupied, one named gate from clean Tier-1 status (V1 §6: after re-labeling, there is currently **NO positive controlled akathisia efficacy datum for pimavanserin or any 5-HT2A-selective agent in patients**; the registry scan below confirms none is registered). The RCT simultaneously: (a) resolves the F2 flag (clean-agent efficacy), (b) adjudicates the sedation confound that the cyproheptadine RCT left open, (c) produces the acute-vs-tardive subtype annotation P1b row 7 requires, and (d) re-anchors the mirtazapine Tier-2 row (≤15 mg) inside the same trial. The gate is **binary by program rule**: partial results do not half-promote; they route to the demotion grid (§9) with the named cause.

## 2. Dose selection and justification

**Dose: pimavanserin 34 mg p.o. once daily, no titration.**

1. **Exposure equivalence to the pivotal-studied dose (program-verified, V1 §3a):** FDA SPL label — each capsule contains 40 mg pimavanserin tartrate ≡ 34 mg free base; recommended dose 34 mg once daily. The PDP pivotal trial's "40 mg/day" is the same exposure. 34 mg is therefore the pivotal-studied, label-approved dose — not an extrapolation.
2. **PET occupancy logic (program-verified, V1 §3b / P2e §1b):** Nordström 2008 (PMID 17708779) — single oral 10–20 mg gives **near-maximal cortical 5-HT2 displacement; ≥10 mg fully saturates** cortical 5-HT2A in [¹¹C]N-methylspiperone PET. Chronic 34 mg sits far above these exposures (steady state in ~12 days; t½ 57 h parent; NEW-verified, §13.6), so **saturation at the maintenance dose is safely assumed** — law-of-mass-action pharmacodynamics, the F4-clean property the program requires.
3. **Adjunctive-with-antipsychotic exposure precedent:** ADVANCE-2 (phase 3 adjunctive in schizophrenia, NCT04531982, n=454, randomized parallel, quadruple-mask; NEW-verified registry facts, §13.7) used 34 mg adjunctive with antipsychotics (program-registered result: NSA-16 null, d=0.07 — a *tolerability* precedent, not an efficacy one). ADVANCE (phase 2, NCT02970305, n=403; NEW-verified) precedes it.
4. **Why not 17 mg or 10 mg:** 17 mg would also be expected to saturate (2), but is not the pivotal/label dose and lacks the adjunctive precedent; 10 mg is the label's dose-reduction step for **strong CYP3A4 inhibitors** (NEW-verified, §13.6) — reserved as the interaction-management dose, not the trial dose.

## 3. Population

**Inclusion:** adults 18–65; schizophrenia-spectrum, schizoaffective, or other psychotic disorder; on a **stable oral antipsychotic dose ≥4 weeks** (no dose change ≥2 weeks pre-baseline; dose frozen through the trial); **BARS global clinical assessment ≥4** (marked or severe on the 0–5 global item) **confirmed at two screening visits ≥1 week apart** after washout of akathisia-directed medications (below); capacity to consent.

**Stratification (randomization strata, pre-specified):**
- **Stratum A — acute/subacute:** current akathisia episode onset ≤3 months after the current antipsychotic or the precipitating dose change.
- **Stratum B — persistent/tardive:** present ≥3 months (encompasses Barnes' persistent and tardive categories). Equal-allocation strata expected (~20 evaluable/arm/stratum); within-stratum tests are therefore powered only for SMD ≥ ~0.9 (§7) — see §8 and §9.3 for the honest consequence.

**Exclusions — QTc/cardiac (label-driven, NEW-verified interaction/warning set, §13.6):** QTcF >450 ms (men) / >470 ms (women) on two screening ECGs; history of torsade/arrhythmia, symptomatic bradycardia (<50 bpm), congenital long QT; K⁺ <3.8 mmol/L or Mg²⁺ <1.8 mg/dL at baseline (correct and re-screen once); **any concomitant QT-prolonging drug** (label: avoid — incl. Class 1A/3 antiarrhythmics, several antipsychotics and antibiotics — if unavoidable, the antipsychotic stays and the QT-prolonging non-essential drug is replaced).

**Exclusions — pharmacokinetic (label-driven, NEW-verified):** strong or moderate CYP3A4 **inducers** (avoid per label); strong CYP3A4 **inhibitors** (label says dose-reduce to 10 mg — for trial uniformity these patients are excluded rather than dose-modified); severe renal impairment/ESRD (label: caution).

**Exclusions — confound control:** current dopamine agonists; any other 5-HT2A-active agent (mirtazapine, mianserin, trazodone, cyproheptadine) — washout ≥2 weeks; propranolol/other β-blockers, benzodiazepines, anticholinergics, B6 → washout ≥2 weeks with a standardized open-label rescue algorithm permitted only post-baseline (§6); pregnancy; acute exacerbation or unstable psychosis; dementia.

## 4. Arms and design

**Design:** prospective, randomized, double-blind, **double-dummy, three-arm add-on RCT** — 1:1:1, stratified by stratum (A/B) × baseline severity (global 4 vs 5) × site; blinded BARS raters separate from treating clinicians.

- **Arm 1:** pimavanserin 34 mg/d + mirtazapine placebo (nocte).
- **Arm 2:** mirtazapine **15 mg nocte** + pimavanserin placebo (the **active comparator**: the polyvalent drug with the program's best drug-level NMA estimate, SMD −1.20, P1b r22 — converts the design from mechanism test to **superiority/cleanliness test**; the α2/H1 components its effect may carry are exactly the confound the class NMA cannot decompose).
- **Arm 3:** double placebo.

**Two-arm fallback:** if the mirtazapine arm is dropped for any reason, 1:1 randomization with the same per-arm n retains full primary-contrast power (§7).

## 5. Endpoints and measurement

**Co-primary (Holm-split α = 0.025 two-sided each):**
1. Change from baseline to week 6 in **BARS global clinical assessment** (0–5; Barnes 1989 — NEW-verified scale record, §13.1; ≥4 = marked/severe).
2. Change from baseline to week 6 in the **BARS subjective-awareness + subjective-distress composite (0–8)** — the subjective urge layer the corpus reports as the dominant suffering (00 §2c) and the sedation discipline's forcing function (02 §8.5).

**Key secondary:** **CGI-I adapted to akathisia** (1–7) at week 6; response = CGI-I ≤2 AND BARS global reduction ≥2 points. BARS objective item (0–4) separately. Prolactin (mechanistic secondary — the 2004 haloperidol challenge showed −33% with ACP-103, program-registered).

**Objective sedation/motor battery (co-interpretation, not co-primary — it gates the interpretation, §9.2):**
- **ESS (0–24, 8 situations; Johns 1991 — NEW-verified, §13.3)** change.
- **10-min psychomotor vigilance task** at a fixed afternoon time: **lapses (RT >500 ms) and mean 1/RT** as primary metrics per the standardization analysis (Basner & Dinges 2011 — NEW-verified, §13.4; mean/median RT explicitly avoided as primary).
- **Wrist actigraphy, 7-day continuous per assessment window:** (i) **daytime motor-activity counts in the windows that discriminate NIA** (Poyurovsky 2000: 11:30–14:15 and 18:00–21:00, n=32, NIA > controls daytime, NOT nocturnal — NEW-verified, §13.2) — the akathisia-objective readout that also captures the corpus's evening peak; (ii) nocturnal sleep-continuity — the sedation readout.

**Safety:** serial 12-lead ECG (baseline, wk 1, 2, 4, 6, washout wk 8; concentration-dependent QTc per label); AIMS at baseline, wk 6, washout (dyskinesia monitoring in a tardive-capable population); somnolence AEs; suicide-risk monitoring per the corpus phenomenology (00 §2c).

## 6. Duration and schedule

**Screening ≤2 weeks** (plus up to 4 weeks if washout of prohibited akathisia meds is needed) → **6-week double-blind treatment** (matches the PDP pivotal 6-week design, program-verified V1 §1c) → **2-week post-treatment washout observation (weeks 7–8)** with a BARS assessment at week 8 (the paradoxical-induction kill window; note honestly: with active-metabolite exposure persisting beyond 2 weeks, week 8 is a bounded, not exhaustive, washout observation).

Visit grid: baseline (BARS, CGI, ESS, PVT, 7-day actigraphy, ECG, labs, prolactin) → wk 1 (ECG, safety) → wk 2 (BARS, ESS, PVT) → wk 4 (BARS, ESS, PVT, ECG; PET substudy window) → wk 6 (full endpoint battery) → wk 8 (BARS, ECG, AIMS, safety). Rescue rule: BARS global ≥ +2 over baseline or severe at any on-treatment visit → open-label propranolol/benzodiazepine rescue permitted, visit counts as non-responder (NRI sensitivity); permanent discontinuation on rescue → LOCF-equivalent handled by MMRM/NRI.

## 7. Power and sample-size arithmetic (shown)

Two-sample normal-approximation, n per arm = 2·(z₁−α/₂ + z₁−β)²/d². Allocation 1:1:1 with the primary contrast = pimavanserin vs placebo, so the two-sample per-arm n applies directly.

**Base case, d = 1.07** (the class SMD −1.07 [−1.42,−0.71], Schizophr Bull 2026 NMA — program-registered; expected to be INFLATED by the polyvalent drugs that generated it, so not the design anchor):
- 80% power, α=0.05: 2·(1.960+0.842)²/1.07² = 15.70/1.145 = **13.7 → 14/arm**.
- 90% power, α=0.05: 21.02/1.145 = **18.4 → 19/arm**; at the Holm-split α=0.025: 2·(2.241+0.842)²/1.145 = 19.01/1.145 = **16.6 → 17/arm**.

**Conservative anchor, d = 0.50** — justified because 0.50 is the largest effect size pimavanserin itself has ever demonstrated in a head-to-head-scale pivotal design (PDP SAPS-PD d=0.50, program-registered V1 §1c) and is the honest expectation for a clean single-mechanism agent where the class signal is partly carried by H1/α1/α2 components:
- 80% power, α=0.05: 15.70/0.25 = **62.8 → 63/arm** (crude).
- With baseline-ANCOVA at baseline-outcome r ≈ 0.6 → multiplier (1−r²) = 0.64 → **40.2 → 41/arm**.
- 90% power: 21.02/0.25 = 84.1/arm crude → **53.8 → 54/arm** ANCOVA-adjusted.

**Design choice:** n = **141 randomized (47/arm)**, 1:1:1, stratified → **~120 evaluable (40/arm)** at 15% attrition = the conservative 0.5-SMD/80%-power/ANCOVA scenario — i.e., the program's "n≈120" is sized to the conservative case, not to the optimistic class SMD. Mirtazapine vs placebo contrast at n=40/arm carries 80% power only for SMD ≥ ~0.63 — adequate for its NMA estimate (−1.20), inadequate for anything smaller (stated, not hidden). The pimavanserin-vs-mirtazapine superiority contrast is NOT powered at this N (needs ~78/arm for 0.5-SMD discrimination) — it is reported descriptively with 95% CIs; the formal hierarchy decision rests on pimavanserin vs placebo.

## 8. Statistical analysis plan essentials

- **Primary model:** MMRM on change from baseline (fixed effects: treatment, stratum, visit, treatment×visit, baseline, baseline×visit; random subject effect; site as random or fixed per convergence), on the evaluable+imputed (MAR) population; sensitivity: complete-case ANCOVA; NRI counting rescue/discontinuation as failure.
- **Effect size reporting:** SMD (pim − placebo) with 95% CI on both co-primaries; the **CI-based kill rule (§9.1)** is written against the SMD CI, not the p-value alone.
- **Strata:** within-stratum SMDs with 95% CIs (descriptive, underpowered — ~20/arm/stratum detects only SMD ≈ 0.9 at 80% power); the pre-specified treatment×stratum interaction test is **underpowered at this N and is NOT the acute-only adjudicator** (§9.3 states the decision rule instead — honest limitation carried explicitly).
- **Mediation (kill 2):** causal-mediation analysis (exposure = pim vs placebo; mediator = week-4 sedation composite = standardized ΔESS + ΔPVT-lapses + Δnocturnal-actigraphy fragmentation; outcome = week-6 BARS change); bootstrap CIs; **kill if proportion mediated ≥50% AND the direct-effect CI includes 0 AND the subjective co-primary is null.**
- Rater QC: central blinded video-review of a 20% sample of BARS administrations; certification kappa target ≥0.8 (Barnes 1989 scale inter-rater kappa ranged 0.738–0.955 — NEW-verified, §13.1).

## 9. Go / no-go decision grid

**GO — promotion of Tier-1C #1 to clean Tier-1 (all required):**
- Both co-primaries significant vs placebo (Holm α=0.025 each).
- Sedation does not mediate the effect: subjective co-primary moves, direct (non-sedation) share of the BARS effect ≥50%.
- Tardive stratum (B) point estimate same sign as acute, SMD ≥0.5 (CI may include 0 at this stratum size — annotation is by point estimate + CI width, per §8).
- Zero paradoxical-induction events attributable to pimavanserin; sedation battery shows no pimavanserin-linked worsening.

**KILL — any ONE of (v1 conditions, operationalized):**
1. **Null effect (class signal carried elsewhere):** both co-primaries null AND the 95% CI upper bound of the pim−placebo SMD < 0.80 ⇒ the selective inverse agonist fails where the polyvalent class "succeeded" ⇒ the class signal is carried by H1/α1/α2 components; the 5-HT2A axis is demoted from Tier-1C and enters the blacklist/annotation review as a clean-agent null (polyvalent rows retain Tier-2 with mechanism reassigned).
2. **Sedation-mediated effect:** global BARS improves, subjective-awareness/distress co-primary null, AND mediation index ≥50% with direct effect null ⇒ the target dies as an akathisia mechanism; annotated "hypnotic-grade sedation effect" only.
3. **Acute-only benefit:** tardive-stratum point estimate ≤0.2 SMD with 95% CI upper bound <0.5 while the acute stratum shows SMD ≥0.5 ⇒ the target dies for the persistent/tardive phenotype and is annotated **subtype-restricted (acute-only)** — and, importantly, this empirically breaks P1b row 7's "direction conserved" anchoring (the evidentiary-shape escape fails), which re-opens the direction-matrix row rather than quietly leaving it.
4. **Paradoxical induction:** any investigator-attributed treatment-emergent BARS worsening ≥+2 or new akathisia at week 8 washout in the pimavanserin arm with zero in placebo (single case triggers a blinded adjudication; ≥2 cases are auto-qualifying) ⇒ dose-state-conditional liability confirmed; entry demoted to Tier-2 with the mirtazapine-paradox annotation attached.

**Mirtazapine arm outcomes (Tier-2 row re-anchoring, independent of the gate):** mirtazapine ≥ pimavanserin significantly ⇒ polyvalent wins on effect size ⇒ the "cleanest vehicle" rationale for slot 1 collapses even if arm 1 passes; mirtazapine ≈ pimavanserin ≈ placebo ⇒ both rows demoted and the class-NMA suspicion (H1/α1 carryover) is confirmed across the board.

## 10. PET-occupancy substudy (optional, recommended)

**Ligand: [¹⁸F]altanserin** — verified as the actively used human 5-HT2A-occupancy PET radioligand (2026 open-label 5-HT2A occupancy study of remlifanserin with [¹⁸F]altanserin, PMID 42677352 — NEW, §13.5). [¹¹C]N-methylspiperone (the ligand behind the program's occupancy facts, PMID 17708779) is **not preferred here** because in antipsychotic-treated patients its D2 binding is blocked by the antipsychotic itself.
- **Design:** n=10 pimavanserin-arm participants (+6 placebo-arm optional), single scan at week 4 (steady state ~12 days — NEW-verified, §13.6); cortical 5-HT2A occupancy vs the placebo-arm binding-potential reference.
- **Purpose and rule:** a **QC gate, not a hypothesis test** — expected occupancy ≥90–95% (single 10–20 mg already near-maximal, program-verified). If measured occupancy <80% at 34 mg ⇒ **pharmacokinetic/protocol failure, NOT a target kill**: the gate result is voided pending exposure-audit and amendment review, because the trial would not have tested the mechanism at its intended occupancy.

## 11. Consequences for the hierarchy (pre-committed)

- **Pass** ⇒ 5-HT2A inverse agonism = the program's first clean single-mechanism akathisia drug; Tier-1 slot 1 unconditioned; mirtazapine-15 mg re-anchored; trazodone/cyproheptadine annotated as direction-carriers with the sedation question closed; F2 flag for the axis resolved.
- **Kill 1** ⇒ the entire 5-HT2A axis drops out of Tier-1 and the hierarchy's top clinical anchor is gone — Tier-1C #2 (α1B) becomes slot 1.
- **Kill 2** ⇒ the axis survives only as a sedation/hypnotic annotation; the "subjective urge is unmodeled" limitation (02 §8.5) gains its human counter-example.
- **Kill 3** ⇒ axis subtype-restricted; the direction-conservation premise of P1b row 7 is empirically falsified for tardive and the row re-enters adjudication.
- **Kill 4** ⇒ axis demoted with the dose-conditional paradox flag (mirtazapine-analogy).
- Registry context (NEW-verified, §13.8): no dedicated pimavanserin akathisia-efficacy RCT is registered anywhere — this protocol, if executed, would be the **first** controlled akathisia test of the axis, not a replication.

## 12. Honest limitations

1. The trial tests **pimavanserin**, not "inverse agonism" generically — a null could reflect a pimavanserin-specific failure (PK, QTc-driven dose caps) rather than axis failure; the PET substudy exists to firewall this, but exposure-equivalence is assumed, not individually verified outside the substudy.
2. BARS is rater-sensitive; central blinding and video QC mitigate but do not eliminate drift; the subjective composite is self-report and vulnerable to expectancy (a double-blind improvement in *distress* alone would NOT be distinguishable from placebo-response without the objective battery — hence the battery's gate role).
3. n≈120 cannot power the acute-vs-tardive interaction or the pimavanserin-vs-mirtazapine comparison; stratum conclusions ride on point estimates + CIs, and kill 3 is a rule, not a powered test.
4. The washout observation (2 weeks) is shorter than the active metabolite's full washout — "induction on washout" is bounded by the observation window.
5. Population: antipsychotic-treated schizophrenia-spectrum patients only; the corpus's withdrawal-SNRI/benzo cohort (00 §2c) is NOT tested by this trial — the trans-subtype claim is tested within one antipsychotic population, across subtypes.
6. Dose conflict: 34 mg has H1-inert selectivity, but the mirtazapine arm's H1 sedation is dose-locked at 15 mg nocte — if mirtazapine's sedation signal is large, the three-arm design risks sedation-differential confounding even with the battery; the battery is the answer, not a guarantee.

## 13. Verification log (NEW claims introduced by this card — all verified this session)

1. **Barnes Akathisia Rating Scale (Barnes TR, Br J Psychiatry 1989;154:672-676, PMID 2574607):** scale items for observable restless movements, subjective awareness of restlessness, distress, plus a global-severity item; incorporates diagnostic criteria for pseudoakathisia and mild/moderate/severe akathisia; inter-rater reliability kappa 0.738–0.955. *(Hygiene note: my first PMID guess for this paper, 2688622, resolved to an obstetrics case report — caught by verification; correct record is 2574607.)*
2. **Actigraphy in neuroleptic-induced akathisia (Poyurovsky M, et al. Eur Neuropsychopharmacol 2000;10:171-176, PMID 10793319):** 32 schizophrenic patients (16 NIA); NIA patients had persistently higher daytime motor activity (11:30–14:15 and 18:00–21:00), NO nighttime difference (NIA disappears during sleep); authors conclude actigraphy is "a reliable, non-invasive, method of measuring motor activity in patients with NIA." Grounds the actigraphy readout windows.
3. **Epworth Sleepiness Scale (Johns MW, Sleep 1991;14:540-545, PMID 1798888):** 8-situation self-administered daytime-sleepiness questionnaire; distinguishes patient groups from normals. Used as a continuous ΔESS endpoint (no dichotomous threshold asserted as verified).
4. **Psychomotor vigilance test (Basner M, Dinges DF. Sleep 2011;34:581-591, PMID 21532951):** standardization analysis of the 10-min PVT; **lapses and mean 1/RT are the recommended primary metrics** (high effect sizes vs sleep loss); mean/median RT advised against as primary. *(Hygiene note: PMID guess 21947902 resolved to a physics paper — caught; correct is 21532951.)*
5. **[¹⁸F]Altanserin as a working human 5-HT2A-occupancy PET ligand (Burstein ES, et al. Clin Pharmacol Drug Dev 2026;15(9):e70096, PMID 42677352):** open-label 5-HT2A receptor-occupancy study of remlifanserin (ACP-204) using [¹⁸F]altanserin PET — the ligand is in active clinical-PK use for this exact purpose.
6. **Pimavanserin dosing/interaction label facts (NUPLAZID HCP dosing page, NU-1872-v19, label-consistent):** strong CYP3A4 inhibitors → reduce to 10 mg daily; strong or moderate CYP3A4 inducers → avoid; avoid known QT prolongation, QT-prolonging co-medications, arrhythmia history, symptomatic bradycardia, hypokalemia/hypomagnesemia, congenital long QT; steady state ~12 days; t½ 57 h; 6-week PDP studies mean QTc increase ~5–8 ms at 34 mg; AEs ≥2% & >placebo: peripheral edema 7%, nausea 7%, confusional state 6%, hallucination 5%, constipation 4%, gait disturbance 2%.
7. **Registry records (ClinicalTrials.gov API, this session):** ADVANCE phase 2 = NCT02970305 (completed, n=403, randomized quadruple-mask); **ADVANCE-2 phase 3 = NCT04531982** (randomized parallel, quadruple-mask, n=454); ACP-103-008 = NCT00361166 (program-registered in V1).
8. **Registry scan "pimavanserin akathisia":** only two hits — NCT00361166 (BAS as secondary endpoint, the 2005-era phase-2 trial) and NCT03575052 (safety study in neuropsychiatric symptoms of neurodegenerative disease). **No dedicated pimavanserin akathisia-efficacy RCT is registered.**

Program facts reused without re-verification (as registered): class SMD −1.07 and mirtazapine −1.20 (Schizophr Bull 2026 NMA / P1b r22); PDP pivotal d=0.50 and 6-week design (PMID 24183563 via V1); 34 mg = 40 mg tartrate (V1 §3a); single-dose 10–20 mg near-maximal 5-HT2 occupancy (PMID 17708779 via V1); ADVANCE-2 NSA-16 null (V1 §3d); Meltzer 2012 non-significant BARS/SAS trends (PMID 22954754 via V1); mirtazapine 15 mg akathisia RCT results (Poyurovsky 2003/2006, P1b r22); cyproheptadine RCT (ARR 0.52, NNT≈2, sedation-confounded, 01 §line 21).

---

*Agent-Model: z-ai/glm-5.3-flash · Handoff: sprint-2 task G1 (Tier-1C slot 1 gate protocol → cards/G1-pimavanserin-protocol.md) — file write only, no commit.*
