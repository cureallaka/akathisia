# V1 — CLAIM VERIFICATION: the pimavanserin (ACP-103) "phase-II haloperidol-akathisia signal" (Tier-1C slot 1's anchor)

**Task:** Sprint-2 verification of the pinnacle claim behind Tier-1C #1 (02-hierarchy-v1.md §T1-1). All NEW factual claims below were verified this session against primary/regulated sources (PubMed/Europe PMC records, the FDA SPL label, ClinicalTrials.gov registry API, and ACADIA's own press release). No program fact was re-litigated beyond the claim under test.

**The claim as registered in the program files:**
- 03-inputs-collected.md §D-3: "phase-II signal: reduced haloperidol-induced akathisia (Abbas & Roth 2008, PMID 19040345; Howland 2016)"
- 02-hierarchy-v1.md T1-1: "the only clean single-mechanism datum is one unreplicated phase-II haloperidol-challenge signal (Abbas & Roth 2008)"
- P1b row 24 and P2e §2/§5: same pairing (Abbas & Roth 2008 + Howland 2016), "unreplicated challenge design."

---

## 1. What the ACADIA ACP-103 program actually measured

### 1a. The haloperidol-challenge study (2004) — the true source of the akathisia phrase

**Design (verified from ACADIA's own press release, Sep 15, 2004, "ACADIA Clinical Study Shows ACP-103 Improves Clinical Profile of Antipsychotic Drug Treatment"):**
- Double-blind, placebo-controlled study in **Sweden, n = 18 HEALTHY VOLUNTEERS** (not patients).
- All subjects received a **single 7.5 mg haloperidol dose**; **11 of 18 developed measurable akathisia**.
- Intervention: a **single ACP-103 100 mg dose** (plasma levels ≈ steady state from chronic 20 mg/day). Maximal reductions at ACP-103 Cmax.
- **Akathisia endpoint: the Barnes Subjective-Distress Rating Scale** — a genuine akathisia instrument (the subjective-distress component of BARS). Reported result: "a single treatment with ACP-103 reduced akathisia symptoms in most subjects and, importantly, that four of the subjects had complete disappearance of haloperidol-induced akathisia."
- Prolactin: −33% (p<0.001, paired t-test). No serious adverse events.
- **No between-group akathisia statistic is reported in any retrievable source.** The reported akathisia findings are within-subject descriptive observations.

**Publication status:** conference abstract ONLY — "Reduction of haloperidol-induced side effects by ACP-103 in healthy volunteers," *Clinical Pharmacology & Therapeutics* 2005 (ASCPT annual-meeting abstracts; DOI 10.1016/j.clpt.2005.01.004; Grahnen, Vanover et al.). **Never published as a full peer-reviewed paper.** No ClinicalTrials.gov record located (pre-routine-registration era).

**Phase label:** this is a **Phase 1-type, single-dose pharmacodynamic challenge in healthy volunteers**. The "Phase II" framing originates with ACADIA itself ("the first of a series of studies in our Phase II program" — same press release) and was consolidated by Abbas & Roth 2008, which bundles it under "In Phase II clinical trials…". Calling it "phase-II" in the program files inherits a developer/affiliated-review framing rather than a trial-phase classification.

### 1b. The actual Phase 2 adjunctive trial — ACP-103-008 (NCT00361166; published as Meltzer et al. 2012)

**Registry (verified via ClinicalTrials.gov API):** NCT00361166, "Antipsychotic and Motor Effects of ACP-103 When Administered in Combination With Haloperidol and Risperidone" (study ID ACP-103-008); Phase 2, randomized, double-blind, multicenter; **Aug 2005 – Mar 2007 (completed)**; 400 planned/423 randomized; five arms (RIS2+PBO, RIS2+PIM20, RIS6+PBO, HAL2+PBO, HAL2+PIM20). Registry-stated purpose includes "**improve motoric tolerability**." **Registered secondary endpoints: Simpson-Angus Scale (SAS) and Barnes Akathisia Scale (BAS)** (plus CGI-S, CDSS). **hasResults = false** (no posted results).

**Published results (Meltzer HY, Elkis H, Vanover K, Weiner DM, van Kammen DP, Peters P, Hacksell U. Schizophr Res 2012;141(2-3):144-152; PMID 22954754):**
- **Efficacy, haloperidol arms: "HAL2PBO and HAL2PIM were not significantly different from each other in efficacy."** The adjunctive strategy did NOT enhance haloperidol's antipsychotic effect.
- **EPS/akathisia outcomes are NON-SIGNIFICANT TRENDS, not positive findings:**
  - BARS: in baseline-BARS-score-0 subjects, smaller akathisia increase with RIS2+PIM vs RIS2+PBO: **0.3 vs 0.9, p = 0.052** (this trend is in the RISPERIDONE comparison).
  - SAS: HAL2+PIM reduction 0.6 vs HAL2+PBO 0.3 at day 43, **p = 0.07**; vs RIS6+PBO, p = 0.06.
  - Abstract-level language: "HAL2PIM had less EPS at end point" (no p-values given in the abstract); author conclusion: pimavanserin "**could reduce akathisia and other symptoms extrapyramidal** associated with haloperidol" (hedged: "podría reducir la acatisia…" per the structured Spanish abstract).
- **The phase-2 trial used pimavanserin 20 mg/day** — not 34 mg.

### 1c. Parkinson disease psychosis trials — motor-neutral precedent, no akathisia endpoint anywhere

- Pivotal ACADIA-020 (NCT01174004): Phase 3, n=199, pimavanserin **40 mg/day** (= 34 mg free base, see §3a) vs placebo, 6 weeks. Primary: SAPS-PD (difference −3.06, 95% CI −4.91 to −1.20, p=0.001, d=0.50). Registry secondary outcome: "**Motor Symptoms Change From Baseline**." Abstract: "no significant safety concerns or **worsening of motor function**." Note: this trial is in **The Lancet** (Cummings et al., Lancet 2014;383(9916):533-540; PMID 24183563), **not** Lancet Neurology.
- No PDP trial ever carried an akathisia (BARS-type) endpoint. The "parkinsonism-neutral" precedent in T1-1/P1b row 24 is verified at motor-symptom secondary-outcome level.

---

## 2. The two cited sources are both secondary — one is a developer-affiliated review, the other is prospective speculation

- **Abbas & Roth 2008** (Expert Opin Pharmacother 2008;9(18):3251-9; PMID 19040345; verified via Europe PMC record: pubType = **Review**; authors Abbas A, Roth BL, Case Western Reserve). Abstract sentence: "Pimavanserin also potentiated the therapeutic effects of low-dose risperidone, **reduced haloperidol-induced akathisia**, and increased slow-wave sleep in older individuals." Three company-communicated results bundled under "Phase II clinical trials." Because Meltzer 2012 was unpublished in 2008, the akathisia item can only trace to the 2004/2005 healthy-volunteer challenge (§1a). Roth's lab is the origin of ACP-103's receptor pharmacology (ACADIA collaboration; NIMH grants R01 MH061887, U19 MH082441 on the record) — a **developer-affiliated secondary source**, not a primary report.
- **Howland 2016** (J Psychosoc Nurs Ment Health Serv 2016;54(6):21-24; DOI 10.3928/02793695-20160523-01; verified via publisher abstract): "Based on its inverse agonist effect at 5HT2A receptors, pimavanserin **may have potential for treating** … **akathisia associated with antipsychotic medications**." This is a **prospective statement of potential**, not a report of phase-2 akathisia data. **Citing Howland 2016 as co-evidence for the "phase-II signal" is a mis-citation** and should be removed from the evidence chain.

---

## 3. Dose basis, PET occupancy, QTc, indication history (all verified)

**3a. The 34 mg dose.** FDA SPL label (NUPLAZID, NDA 210793/207318, version 19, effective 2023-09-19): "Each capsule contains **40 mg of pimavanserin tartrate, which is equivalent to 34 mg of pimavanserin free base**." The approved recommended dose is **34 mg once daily**, and the pivotal trial's "40 mg per day" is the same exposure expressed as the tartrate salt. So the program's proposed "pimavanserin 34 mg/d × 6 weeks" is exactly the pivotal-studied exposure — **dose basis = salt-form equivalence of the studied 40 mg tartrate dose**, not an independent PK-modeled selection. (Caution for downstream files: much of the secondary literature reports the PDP dose as "40 mg.")

**3b. PET occupancy.** Nordström AL et al., Int J Neuropsychopharmacol 2008;11(2):163-171; PMID 17708779: 4 healthy volunteers, [11C]N-methylspiperone PET after single oral doses 1/2/5/10/20/100 mg; binding reduction detectable at 1 mg; "**reached near maximal displacement following the 10-20 mg dose**"; "single oral doses as low as 10 mg were found to **fully saturate** 5-HT2A receptors." P2e §1b's "near-maximal displacement at 10–20 mg oral" is **verified** (note: single-dose statement; chronic 34 mg with t½ ≈ 57 h parent / ≈ 200 h active metabolite AC-279 sits far above these exposures — saturation at the maintenance dose is safely assumed, law-of-mass-action PK confirmed).

**3c. QTc.** Label §12.2/§5.2: thorough QT study (n=252): maximum mean ΔQTc **13.5 ms** (upper bound of two-sided 90% CI 16.6 ms) at **twice the therapeutic dose**; concentration-dependent QTc prolongation in the therapeutic range; in 6-week placebo-controlled studies, mean QTc increase **~5–8 ms at 34 mg**; sporadic QTcF ≥500 ms / Δ≥60 ms observed with incidence generally similar to placebo; no torsade reported. Label warnings: QT prolongation (5.2); **class boxed warning (revised 9/2023): increased mortality in elderly patients with dementia-related psychosis** — not directly applicable to antipsychotic-treated (non-dementia) akathisia populations, but it belongs on the F1 line as a class-liability statement.

**3d. Was akathisia ever an announced indication? NO.** The label's only indication: "treatment of hallucinations and delusions associated with Parkinson's disease psychosis" (initial U.S. approval 2016). Development history: adjunctive schizophrenia (phase 2, §1b; later negative-symptoms program — ADVANCE phase 2 and ADVANCE-2 phase 3 both failed primary endpoints; ADVANCE-2: NSA-16 LS-mean difference −0.67, 95% CI −2.54 to 1.20, p=0.48, d=0.07 — Bugarski-Kirola et al., Schizophr Bull 2026;52(1):sbaf034), AD psychosis (discontinued), TRD adjunctive (phase 2). Akathisia appears in the public record only (i) in the 2004 press release as a side effect the adjunctive strategy aimed to reduce, and (ii) in Howland 2016 as "may have potential."

**3e. Receptor selectivity (supports the F1 premise).** Label §12.2: 5-HT2A Ki 0.087 nM (inverse agonist + antagonist); 5-HT2C Ki 0.44 nM ("to a lesser extent"); sigma-1 120 nM; **no appreciable affinity to dopaminergic (including D2), muscarinic, histaminergic, or adrenergic receptors**, or calcium channels. The "no D2 blockade" F1 premise is verified.

---

## 4. Endpoint taxonomy: true akathisia endpoint vs incidental observation vs reviewer characterization

| Data point | Instrument | Result grade |
|---|---|---|
| 2004 haloperidol challenge (n=18 HV, single-dose) | **Barnes Subjective-Distress Rating Scale — TRUE akathisia endpoint** | Descriptive only ("reduced in most subjects"; "complete disappearance in 4"); no between-group statistic published; conference-abstract-only + press release |
| ACP-103-008 phase 2 (n=423, 6 wk) | **Barnes Akathisia Scale + SAS registered secondary endpoints** | **Non-significant trends**: BARS 0.3 vs 0.9 (p=0.052, risperidone comparison); SAS 0.6 vs 0.3 (p=0.07, haloperidol comparison); HAL efficacy NOT enhanced |
| PDP trials (phase 2/3) | Motor symptoms secondary outcome (UPDRS-type) | No akathisia endpoint; motor-neutral precedent holds |
| Abbas & Roth 2008 sentence | — | **Reviewer characterization** (developer-affiliated review aggregating company communications) |
| Howland 2016 sentence | — | **Prospective speculation** ("may have potential"), not data |

---

## 5. Filter implications

- **F1:** PASS retained, with additions now documented: QT prolongation warning (thorough-QT numbers above), somnolence (~11%, peripheral edema 7% and confusional state 6% ≥2× placebo in the PDP database), and the dementia-mortality class boxed warning as a population-relevant caveat. "No D2 blockade / no anticholinergic" verified by label Ki table.
- **F2:** **FLAG WORSENS IN SPECIFICITY.** The old wording ("single unreplicated phase-II haloperidol-challenge signal") must be replaced: the datum is (i) a Phase 1-type single-dose challenge in 18 healthy volunteers, published only as a press release + conference abstract, with no reported between-group akathisia statistic; plus (ii) **non-significant** BARS/SAS trends (p=0.052/0.07) in one phase-2 trial in which haloperidol efficacy was NOT enhanced; and (iii) both named citations are secondary (one developer-affiliated review, one prospective comment). **There is currently NO positive controlled akathisia efficacy datum for pimavanserin — or any 5-HT2A-selective agent — in patients.**
- **F3:** Unchanged — anti-EPS direction intact (Meltzer 2012 concluding sentence: 5-HT2A blockade "can reduce EPS due to a typical APD"; MDL100907 no-catalepsy and ACP-103 tremor/LID data untouched; PDP motor-neutral precedent verified).
- **F4:** Unchanged — orthosteric, law-of-mass-action PET occupancy verified (§3b).

---

## 6. VERDICT: **WEAKEN — claim re-labeled; Tier-1C slot 1 survives with a downgraded anchor.**

Not "survive as-is": the registered claim ("phase-2 data reported reduced haloperidol-induced akathisia") is a mislabel over two distinct real data points, and one of its two citations (Howland 2016) is prospective speculation, not evidence.

Not "die": a genuine akathisia-specific instrument (Barnes subjective-distress scale) did measure reduced haloperidol-induced akathisia in humans, and the phase-2 trial registered BARS with directionally consistent (though non-significant) trends; the mechanism anchor (label inverse agonist/antagonist at 5-HT2A, no D2 affinity) and the parkinsonism-neutral precedent both verify.

**Required re-label (drop-in text for 02/03/P1b/P2e):** the only pimavanserin akathisia-specific data are (i) a single-dose haloperidol-challenge in 18 healthy volunteers (11 akathisia-developers), akathisia measured on the Barnes subjective-distress scale, reported only as a 2004 company press release + 2005 conference abstract, never as a full paper, with no between-group akathisia statistic; and (ii) non-significant phase-2 BARS/SAS trends (p=0.052/0.07, Meltzer 2012) in an adjunctive schizophrenia trial whose haloperidol arms showed no efficacy enhancement. Abbas & Roth 2008 is a developer-affiliated review asserting the result; Howland 2016 is a "may have potential" comment and should be dropped from the evidence chain.

**Consequences for the hierarchy:** T1-1's clinical anchor rests even more heavily than stated on the class NMA (−1.07), trazodone, cyproheptadine, mirtazapine-15 mg, and the clozapine experiment-of-nature; pimavanserin contributes occupancy/PK/safety facts and a plausible-but-unproven akathisia signal. The ladder experiment #5 (34 mg RCT, BARS ≥4, sedation battery, ± mirtazapine arm) is unchanged — it is now more clearly the FIRST controlled akathisia test of the axis, not a replication of an existing signal. Kill conditions (P2e §4; 02 T1-1) unaffected. The proposed RCT dose of 34 mg = the pivotal-studied 40 mg tartrate dose (label equivalence) — correct as designed.

---

## 7. Sources (verified this session)

1. ACADIA Pharmaceuticals press release, Sep 15, 2004 — "ACADIA Clinical Study Shows ACP-103 Improves Clinical Profile of Antipsychotic Drug Treatment" (acadia.com news release; n=18 HV study details).
2. Grahnen A, Vanover KE, et al. "Reduction of haloperidol-induced side effects by ACP-103 in healthy volunteers." *Clin Pharmacol Ther* 2005 (ASCPT abstracts; DOI 10.1016/j.clpt.2005.01.004) — conference abstract only.
3. Meltzer HY, Elkis H, Vanover K, Weiner DM, van Kammen DP, Peters P, Hacksell U. *Schizophr Res* 2012;141(2-3):144-152. **PMID 22954754** (BARS p=0.052; SAS p=0.07; HAL efficacy not enhanced; structured abstract cross-checked via Laboratorios Bagó biblioteca).
4. ClinicalTrials.gov NCT00361166 (ACP-103-008; Phase 2; BAS/SAS secondary endpoints; hasResults=false) and NCT01174004 (ACADIA-020; Phase 3; motor secondary outcome).
5. Cummings J, et al. *Lancet* 2014;383(9916):533-540. **PMID 24183563** (SAPS-PD −3.06, p=0.001, d=0.50; "no … worsening of motor function"; 40 mg/day = 34 mg free base).
6. Nordström AL, et al. *Int J Neuropsychopharmacol* 2008;11(2):163-171. **PMID 17708779** (PET [11C]NMSP; near-maximal displacement at single 10-20 mg; full saturation ≥10 mg).
7. Abbas A, Roth BL. *Expert Opin Pharmacother* 2008;9(18):3251-9. **PMID 19040345** (Review; "reduced haloperidol-induced akathisia" sentence).
8. Howland RH. *J Psychosoc Nurs Ment Health Serv* 2016;54(6):21-24 (DOI 10.3928/02793695-20160523-01) ("may have potential for treating akathisia").
9. NUPLAZID (pimavanserin) FDA SPL label v19, effective 2023-09-19 (NDA 210793/207318): 34 mg = 40 mg tartrate equivalence; QTc §12.2/§5.2; indication §1; Ki table.
10. Bugarski-Kirola D, et al. ADVANCE-2, *Schizophr Bull* 2026;52(1):sbaf034 (34 mg adjunctive; NSA-16 null, d=0.07) — program-context safety/efficacy datum.

---

*Agent-Model: z-ai/glm-5.3-flash · Handoff: sprint-2 task V1 (pinnacle-claim verification → cards/V1-pimavanserin-verification.md) — file write only, no commit.*
