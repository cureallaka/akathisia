# V2 — VERIFY AND STRESS-TEST THE OX1R NOMINATION

**Card:** V2 · akatargets program · sprint 2 · 2026-11-28 · Author: z-ai/glm-5.3-flash (DSH subagent)
**Task:** verify and stress-test P3c N1 (OX1R antagonism) — the strongest new nomination — for a possible Tier-1C slot. Verify PMID 17660489 (block + reversal, D2-sparing), PMID 12151553 (APD→orexin activation), OX1R localization in the catalepsy circuit; stress-test translation (DORAs, OX1-selective pipeline, OX2 contamination); re-audit F1–F4.
**Method:** every NEW factual claim below was verified this session via PubMed eutils efetch, openFDA label API (full SPL text grepped), ClinicalTrials.gov API, Cerevance/Ozmosi trackers, and targeted PubMed searches (queries listed in §10). PMC full texts were reCAPTCHA-gated this session; where a claim rests on an abstract, that is stated. Conventions: F1–F4 per 00-brief; distance codes per P1a §0.1; Tier-1C per 02-hierarchy §3.

---

## 0. VERDICT (up front)

**Tier-2 — retained and upgraded as the strongest Tier-2 row; NOT Tier-1C-promotable on current evidence.** All three anchor papers verify exactly as cited. The nomination gains unexpected translational support (human class safety + a positive RLS motor-symptom proof-of-concept + three OX1-selective clinical candidates with no somnolence signal) but picks up four new stress findings: (i) single-lab status confirmed with **zero independent replication** of the anticatalepsy effect anywhere in PubMed; (ii) a **mechanism-coherence failure** — the orexin-activation premise is weight-gain-APD-selective and does not cover the haloperidol arm of the catalepsy data; (iii) a **new efficacy-conflict signal** — SB-334867 also reverses the chronic depolarization-inactivation of A10 neurons, the classical electrophysiological correlate of antipsychotic efficacy, and no efficacy test of OX1 blockade exists (0 PubMed hits); (iv) the one schizophrenia-directed OX1-selective candidate (CVN766) is tracker-**inactive** — the tooling gap persists. Per P3a precedent (σ1R, GPR143 — both single-lab with human correlates — capped at Tier-2), single-lab status alone caps this row at Tier-2. The promotion path is now sharper and pre-registered (§9).

---

## 1. Verification: PMID 17660489 (the behavioral anchor)

**CONFIRMED — paper, model, doses, reversibility, and D2-sparing all verify from the abstract; single-lab status confirmed.**

- Rasmussen K, Hsu MA, Noone S, Johnson BG, Thompson LK, Hemrick-Luecke SK. "The orexin-1 antagonist SB-334867 blocks antipsychotic treatment emergent catalepsy: implications for the treatment of extrapyramidal symptoms." *Schizophr Bull* 2007 Nov;33(6):1291–7. **All six authors are Lilly Research Laboratories, Indianapolis — single-lab status CONFIRMED** (no external collaborator, no academic partner).
- Doses verified: SB-334867 **0.01–10 mg/kg i.p.** pretreatment significantly decreased catalepsy produced by **haloperidol 1 mg/kg s.c.**, **risperidone 2 mg/kg s.c.**, and **olanzapine 10 mg/kg s.c.** (dose-dependency across the 0.01–10 range stated in abstract).
- **Reversibility verified:** "Administration of SB-334867 also reversed catalepsy after it had been established in animals pretreated 2 hours earlier with haloperidol." The card's "10 mg/kg at 2 h" specifies the reversal dose — this is a **full-text detail not verifiable from accessible sources this session** (PMC2779883 reCAPTCHA-gated; Europe PMC fullTextXML 406/404). The reversal event itself is abstract-confirmed; carry the dose figure as P3c-sourced with a one-item full-text check pending.
- **D2-sparing dissociation verified:** SB-334867 (1–10 mg/kg i.p.) did **not** block (a) hypolocomotion from haloperidol 0.1 mg/kg s.c. or risperidone 0.3 mg/kg s.c.; (b) nucleus-accumbens/striatal **DOPAC** elevation (HAL 0.1 / RIS 1 mg/kg); (c) serum **prolactin** elevation. SB-334867 **alone** produced no catalepsy, no locomotor change, no DOPAC or prolactin change.
- **Model caveat:** species/strain/catalepsy-scoring method are full-text details not confirmable from the abstract this session (flagged; presumably rat bar-test per the companion paper's rat methods — carried as assumption, not verified).
- **The EPS extrapolation is the authors' own:** the abstract ends "catalepsy is thought to be a good predictor of EPS in humans… might decrease the occurrence or severity of antipsychotic treatment-emergent EPS in humans" — the P3 distance code is correct and is not the journal's endorsement.

**Replication search:** PubMed `orexin AND catalepsy` returns **11 records total**; excluding narcolepsy case literature, the only antipsychotic-catalepsy papers are Rasmussen's own (17660489) and the cannabinoid-interaction study (Kim 2021, §7.4). **No independent lab has replicated or extended the OX1-antagonist anticatalepsy finding in 19 years.** Single-lab status is now a verified fact, not an assumption.

---

## 2. Verification: PMID 17063151 and PMID 12151553 — both confirmed, both with new stress readings

### 2a. PMID 17063151 — Rasmussen K, Hsu MA, Yang Y. *Neuropsychopharmacology* 2007 Apr;32(4):786–92. CONFIRMED — and it cuts both ways.

- Verified: SB-334867 (2 mg/kg i.v.) reversed orexin-A (6 µg i.c.v.) excitation of LC neurons (validation). SB-334867 **alone did not alter** the number of spontaneously active A9/A10 DA neurons; it **reversed (1)** the acute **increase** in spontaneously active A9/A10 cells from haloperidol (1 mg/kg s.c.) or olanzapine (10 mg/kg s.c.) **and (2) the decrease** in spontaneously active A9/A10 cells caused by **chronic** haloperidol/olanzapine (1/10 mg/kg/day × 21 d). It did **not** block olanzapine's LC activation (not a global APD-opposer).
- **NEW STRESS READING (not surfaced by P3c):** reversal of the *chronic* decrease in active A10 cells = reversal of depolarization-block development, the classical electrophysiological correlate of antipsychotic efficacy. The paper's own conclusion ("may play an important role in the clinical effects of antipsychotic drugs") reads as efficacy-relevant, not side-effect-relevant. **OX1R blockade may blunt antipsychotic action on midbrain DA neurons.** A PubMed search for `SB-334867 AND (conditioned avoidance OR antipsychotic efficacy)` returns **0 records** — no efficacy test of OX1 blockade has ever been published. The efficacy-preservation question is therefore completely open and must become a named gate (§9).

### 2b. PMID 12151553 — Fadel J, Bubser M, Deutch AY. *J Neurosci* 2002 Aug 1;22(15):6742–6. CONFIRMED — with a mechanism-coherence failure the P3c card under-flagged.

- Verified: APDs with **significant weight-gain liability increased Fos in lateral LH/PFA orexin neurons**; APDs with **low or absent weight-gain liability did not**; weight-gain liability correlated with Fos induction; amphetamine (weight-losing control) activated **medial**, not lateral, orexin neurons; clozapine induced Fos in **75%** of orexin neurons projecting to cortex (anatomically heterogeneous orexin populations).
- **NEW STRESS READING:** the exposure→orexin-engagement premise is **weight-gain-class-selective**. Haloperidol is the canonical low-weight-gain APD — per this paper's rule it should NOT activate lateral orexin neurons — yet haloperidol is one of Rasmussen's three anticatalepsy probes. **"APD activates orexin → orexin drives catalepsy" is therefore not a supported chain for the haloperidol arm.** The empirically supported reframe is weaker but still real: *tonic orexin tone is permissive for the motor expression of D2 blockade* (orexin neurons fire during wakefulness; OX1R antagonism removes a required gain node). This preserves the empirical block/reversal result but strips the mechanistic narrative of its "APD engages the target" story and makes olanzapine the only probe whose exposure-engagement is demonstrated. A related nuance: orexin-A's sympathetic/thermogenic outputs are themselves D2-gated — haloperidol reduces orexin-A-induced sympathetic firing, thermogenesis, and HR (PMID 12507720; review PMID 29307079) — the orexin–D2 interaction is bidirectional, further complicating a clean "downstream of D2" story (the behavioral dissociations still stand).

---

## 3. Localization audit (task item 3): what is verified, what is not

| Circuit node | OX1R/OX2R status | Verified source |
|---|---|---|
| **LH/PFA orexin neurons** | Orexin-only source; ~20% of LH→VTA projecting neurons are orexin-A+; heterogeneous functional subpopulations | PMID 11983323 (Fadel & Deutch 2002); PMID 12151553 |
| **VTA DA (A10)** | Orexin fibers throughout VTA in close proximity to DA somata/dendrites; **extensive TH × orexin-receptor coexpression in mouse VTA**; orexin-A/B microinjection into VTA ↑ accumbens DA; intra-VTA SB334867A blocks morphine CPP | PMID 11983323; **PMID 16407535** (Narita 2006) |
| **Ventral striatum (NAc)** | Orexin fibers present at **lower density** in medial shell; **CB1R–OX1R colocalization in ventral striatum** demonstrated functionally (catalepsy additivity with cannabinoid agonism) | PMID 11983323; **PMID 34992518** (Kim 2021) |
| **LC, dorsal raphe, PFC, PVT, VMH** | OX1R mRNA mapped (the classic atlas) | **PMID 11370008** (Marcus 2001, J Comp Neurol) |
| **Dorsal striatum** | **NOT verified this session.** Marcus 2001 abstract does not list striatum among OX1R-mapped regions; no basal-ganglia OX1R localization study was retrieved. The P3c line "plausibly at basal-ganglia OX1R" is **the Rasmussen authors' inference**, not a mapping result. Downgrade to: VTA/nigral + ventral-striatal OX1R demonstrated; dorsal-striatal OX1R expression unverified. | search result (absence); Marcus 2001 |
| **Substantia nigra / MLR** | MLR (dorsal/ventral) neurons are non-cholinergic, glutamatergic, **OX2R-expressing**; disynaptic SN→MEA input; MLR lesions → cataplexy + episodic gait immobility | **PMID 26157418** (Sherman 2015) |
| **Vestibular motor axis** | Orexin-A depolarizes lateral-vestibular neurons via **both** OX1 and OX2; regulates posture/balance — orexin is a motor peptide, not only arousal | **PMID 21338887** (Zhang 2011, Neuron) |

**Localization verdict:** the orexin→VTA anatomy and VTA-DA OX-receptor expression that the nomination needs are verified; the "striatal OX1R" leg of the P3c mechanism one-liner is not — the anticatalepsy locus should be stated as **midbrain/ventral-striatal OX1R (demonstrated) with dorsal-striatal contribution untested**.

---

## 4. Stress-test A: the approved DORA class — EPS/akathisia/movement signals

**Result: no EPS, akathisia, parkinsonism, dystonia, or tremor signal exists anywhere in the searched label, trial, review, pharmacovigilance, or case-report literature — the class is motor-clean by every measure that exists, and even fall-FAVORABLE vs comparators.** This is a major upgrade to the P3c F1 read.

### 4a. FDA labels (verified from full SPL text / openFDA term-search)
- **Belsomra (suvorexant), label rev. 3/2025 (openFDA, full SPL grepped):** most common ADR somnolence 7% vs placebo 3%; headache 7%; dizziness 3%; dry mouth 2%; abnormal dreams 2%; cough 2%; **falls 2% vs 0%** in the mild–moderate Alzheimer's insomnia study. Warnings: CNS-depressant/next-day impairment (dose-related, incl. driving impairment at 20 mg); **worsening of depression/suicidal ideation** (dose-dependent increase in questionnaire-assessed suicidal ideation in trials); **complex sleep behaviors**; **sleep paralysis, hypnagogic/hypnopompic hallucinations, and cataplexy-like symptoms** — including dose-related **leg-weakness** episodes day or night; respiratory-function caution; **contraindicated in narcolepsy**. Post-marketing: palpitations, tachycardia, nausea/vomiting, **psychomotor hyperactivity**, anxiety, pruritus. **Grep of the full SPL for akathisia / parkinson / extrapyramidal / rigidity / tremor: zero matches.**
- **Dayvigo (lemborexant):** openFDA search `"akathisia" AND brand_name:DAYVIGO` → **no match** (method validated: `"somnolence" AND DAYVIGO` → match). Somnolence/fatigue 6.9–9.6% vs 1.3% placebo; sleep paralysis 1.6%/1.3%; hypnagogic hallucinations 0.7%/0.1%; 2 complex-sleep-behavior events; suicidal-ideation questionnaire 0.3–0.4% vs 0.2%; cataplexy-like warning; **CYP3A substrate with inhibitor/inducer avoidance rules and a CYP2B6-substrate interaction (bupropion, methadone exposure ↓)**.
- **Quviviq (daridorexant):** openFDA search `"akathisia" AND brand_name:QUVIVIQ` → **no match**.
- **Class ADR signature (reviews):** somnolence dominant, mild; hallucinations/sleep paralysis/somnambulism rare (Keks 2017, PMID 28994603); lemborexant next-day residual effects ≈ placebo on ataxiameter/driving across 9 studies (Moline 2021, PMID 33119423).

### 4b. Pharmacovigilance
- **FAERS suicidality analysis (PMID 38804896, McIntyre 2025):** ROR vs trazodone — **no significant association** between any DORA and any suicidality parameter; DORAs had *lower* ROR for completed suicide than trazodone. The label's suicidality warning rests on trial questionnaire data, not FAERS disproportionality.
- **FAERS-derived movement landscape (eHealthMe consumer mining, 2026-10-26 — low-quality source, used only as an absence check):** 13,836 suvorexant reports; "movement disorder" 0.54% (75 reports, 67% age 60+, 79% within 1 month of start); companion phenomena dominated by **sleep paralysis (240), sleep-walking (157), gait disturbance (115), weakness (201)** — an akathisia/parkinsonism-dominant pattern is absent. No published peer-reviewed disproportionality analysis naming EPS/akathisia for the class was found.

### 4c. Falls/motor pharmacoepidemiology (the strongest new F1 datum)
- **PMID 43039931 (Transl Psychiatry 2026, TriNetX, 734 matched pairs, ≥65 y with dementia+insomnia):** DORAs vs BZD/Z-drugs — **falls HR 0.35 [0.18–0.71]**, delirium HR 0.39, hospitalization HR 0.31, ED visits HR 0.32; mortality ns. In the oldest, most movement-frail hypnotic population that exists, the orexin class is **less** fall-associated than its comparators.

### 4d. Case reports
- Only motor-adjacent case found: **suvorexant-induced dream-enactment behavior in a Parkinson patient** (PMID 28212694, Tabata 2017, J Clin Sleep Med) — a REM-motor dyscontrol event, not EPS/akathisia, in a synucleinopathy patient. No akathisia, parkinsonism, dystonia, or EPS case report for any DORA was found in any searched source.

---

## 5. Stress-test B: DORA / orexin-antagonist exposure in antipsychotic-treated and Parkinson populations

- **No randomized trial of any orexin antagonist in antipsychotic-treated patients exists** (searched: orexin-antagonist × schizophrenia/antipsychotic × trial — 20 records, none an intervention RCT in schizophrenia).
- **Real-world co-prescription is substantial and quiet:** Japanese claims data (PMID 36867350, MSD/JMDC, n≈58.9k new hypnotic users) — schizophrenia-spectrum comorbidity is independently associated with orexin-antagonist prescription (OR 1.07 [1.01–1.14]); daridorexant real-world study including patients with comorbid psychiatric disorders (n=55; schizophrenia subgroup improved on AIS; 8 nonserious TEAEs; no motor AEs; PMID 41262489); lemborexant switch study in mental disorders (SLIM, n=61; Epworth unchanged; PMID 37243798). Japanese delirium practice positions lemborexant/suvorexant explicitly as **non-EPS-exacerbating alternatives to antipsychotics** (PMID 35099287 "without causing extrapyramidal symptoms"; PMID 35219983 fewer AEs than antipsychotics; PMID 40931621 DLB perioperative case). **Ten-plus years of class exposure with no published EPS/akathisia signal in antipsychotic-coprescribed populations.**
- **Parkinson's disease:** no dedicated DORA motor-outcome RCT in PD was found. The PD angle cuts the other way: **PD is a partially orexin-depleted state** — hypothalamic orexin-neuron loss of **23% (Braak I) → 62% (stage V)** (PMID 17491094, Thannickal 2007, Brain) — and in orexin-depleted narcolepsy mice almorexant produced dose/genotype-complex effects and **worsened cataplexy**, with the authors warning against orexin antagonists in orexin-neurodegenerative populations (PMID 23449602). The DLB lemborexant tolerability study (n=13; sleep and cognition unchanged; PMID 42877305) is the closest human synucleinopathy check and was neutral. Register as a **population-boundary condition**: the akathisia population (drug-induced, non-neurodegenerative) is not orexin-depleted, but severe parkinsonism-overlap presentations should not be assumed equivalent.

---

## 6. Stress-test C: OX1-selective development and the OX2-contamination question

**Three OX1-selective clinical candidates exist (all post-P3c or absent from P3c). None is approved; none is directed at EPS; the schizophrenia one appears stalled.**

| Compound | Sponsor | Selectivity | Clinical record (verified) | Somnolence signal |
|---|---|---|---|---|
| **Tebideutorexant (JNJ-61393215)** | Janssen | OX1-selective | Phase 2a MDD-anxious-distress adjunct (135 mg, n=222, NCT04080752): **primary and key secondary both NULL**; no serious AEs (PMID 40215570). Human SAD 1–90 mg: t½ 13.6–24.6 h; **no significant effect on alertness, attention, visuo-motor coordination, or balance** at any dose; somnolence 16.7% vs placebo 12.5% (ns) (PMID 37165642) | Not significant vs placebo |
| **Nivasorexant (ACT-539313)** | Idorsia | SO1RA — first in clinic | BED phase II completed 2022: **not efficacious vs placebo** (PMID 38331429; PMID 38456603). CYP: moderate CYP3A4 inhibitor at steady state; weak CYP2C9; strong CYP2C19 after 8 d (PMID 37800597) | Somnolence most frequent AE in the cocktail study |
| **CVN766** | Cerevance (ex-Takeda Cambridge) | **>1000-fold OX1:OX2**, brain-penetrant, occupancy-demonstrated (PMID 38295907, J Med Chem letter 2024: "currently being investigated in clinical trials for schizophrenia") | Phase 1 SAD/MAD completed 2022-11-21 (NCT05105243, n=64, 5–250 mg SAD / 45–250 mg MAD, CSF:plasma ≈ 11.6/13.1): well tolerated, no serious AEs, **no somnolence signal** (Cerevance topline 2023-01-09; CT.gov results) | **None reported** (0 somnolence rows in CT.gov AE table) |
| Seltorexant (JNJ-42847922) | Janssen | **OX2-selective** (for contrast) | Phase 3 MDD adjunct, mixed results, modest effect sizes (PMID 42668390) | Class-typical |

- **Schizophrenia-directed status:** Cerevance announced CVN766 Phase 2 in schizophrenia (negative/cognitive symptoms) for Q4 2023 (2023-02-13 financing release), but **no Phase 2 trial was ever registered** (ClinicalTrials.gov: only NCT05105243 exists) and the Ozmosi tracker lists CVN766 as **Inactive** (update 2025-09-22). The J Med Chem 2024 statement ("currently being investigated") is stale. **Tooling/program-continuity risk is real and now verified.**
- **OX2-contamination question (task item): RESOLVED in principle.** Somnolence is the OX2-arm signature; the OX1-selective agents above (especially CVN766, >1000-fold selective, zero somnolence in P1) demonstrate that **the somnolence liability is avoidable within OX1-selective pharmacology** — but only in unapproved compounds. The approved route (DORAs) carries somnolence by construction and therefore imports the program's designated sedation-confound killer into any DORA-based akathisia trial. The P3c F2 flag "no OX1-selective clinical agent" is now **partially answered**: none approved; three clinical-stage; two with negative efficacy readouts that nevertheless establish human tolerability at OX1-selective exposures.
- **DDI with the akathisia population's co-medication (NEW, class-relevant):** lemborexant is a **time-dependent CYP3A4 inhibitor** — a verified clozapine–lemborexant DDI case with ~2–3× clozapine/N-desmethylclozapine C-trough rise and oversedation, confirmed mechanistically in vitro (PMID 37596710); nivasorexant is a moderate CYP3A4 inhibitor at steady state (PMID 37800597); suvorexant is CYP3A-metabolized with label dose-caps against moderate inhibitors. Several antipsychotics are CYP3A4 substrates (clozapine, quetiapine, aripiprazole, lurasidone). Any OX1-axis add-on must be CYP3A-inert or dose-managed.

---

## 7. Stress-test D: new risks and interaction cautions found this session

1. **Efficacy-conflict (the sharpest new risk):** chronic A10 depolarization-inactivation reversal (§2a) + zero published efficacy testing (§2a) → OX1R blockade cannot currently be assumed efficacy-neutral. This must be adjudicated **before** any Tier-1C claim; it is not fatal in principle (A9/EPS vs A10/efficacy dissociation is possible, and the Rasmussen DOPAC/prolactin/locomotor sparing shows the dissociation is pharmacologically real at the readout level), but it is unmeasured.
2. **Mechanism-coherence failure (§2b):** the haloperidol arm of the catalepsy data lacks a demonstrated orexin-engagement premise; the reframed tonic-permissive story is unmeasured.
3. **Cannabinoid interaction:** the DORA TCS-1102 **potentiated** cannabinoid-agonist (CP55,940) catalepsy via CB1R–OX1R colocalization in ventral striatum; OX2-selective blockade did not (PMID 34992518). In the cannabis-using antipsychotic population this is a concrete real-world interaction caution on the OX1 arm specifically.
4. **Chronic OX1 blockade cognition flag:** chronic SB-334867 aggravated short-term/long-term memory and LTP with ↑Aβ oligomers/p-tau in 3xTg-AD mice (PMID 36280008) — a chronic-blockade cognition warning analogous to the nNOS–CAPON F3 cognition flag (Tier-1C #5), relevant if the use-case becomes chronic.
5. **Zero evidence of benefit on any akathisia endpoint** and zero literature linking orexin to akathisia directly (orexin×akathisia/tardive/EPS PubMed corpus contains no akathisia-specific study) — novelty is real; the flip side is that nothing human-akathisia exists on this axis at all.

---

## 8. F1–F4 re-audit for the OX1 axis (updated)

- **F1: PASS-conditional — UPGRADED.** Verified human record: three approved DORAs, ~12 years, labels and FAERS-mining and case literature show **no EPS/akathisia/parkinsonism**, falls **reduced** vs BZD/Z (HR 0.35), RLS motor-symptom proof-of-concept **positive** (§5/§4c). Named flags (all verified): (a) label warnings — dose-related cataplexy-like leg weakness, sleep paralysis, complex sleep behaviors, suicidality monitoring (FAERS-negative but label-positive), narcolepsy contraindication; (b) **CYP3A4 DDI class flag** with antipsychotic co-medication (lemborexant–clozapine case verified); (c) CVN766 P1 orthostatic dizziness/presyncope-type TEAEs; (d) cannabinoid interaction potentiation of catalepsy (OX1-arm specific).
- **F2: FLAG — retained, sharpened.** Single lab (Lilly) **confirmed with zero independent replication in 19 years** (verified by corpus inspection); full-text model details (species/strain/bar-test; reversal dose) not verifiable this session; mechanism narrative has the Fadel weight-gain-selectivity coherence failure (§2b); localization "basal-ganglia OX1R" is author inference — VTA/ventral-striatal demonstrated, dorsal-striatal unverified (§3).
- **F3: FLAG — retained, plus the new efficacy gate.** State-1 (acute D2-blockade) demonstrated with both directions of time; tardive/withdrawal (States 2/3) untested — unchanged from P3c. NEW: chronic A10-inactivation reversal = unadjudicated efficacy trade-off; no efficacy test exists anywhere (0 PubMed hits). Subtype annotation: acute-weighted; evening-dosing co-targets the corpus's insomnia/evening-peak profile (compatible-pull), but a DORA-based human design imports the sedation confound that is the program's designated killer (BAPS/Tier-1C #1 logic).
- **F4: PASS.** Orthosteric competitive antagonists throughout (SB-334867 class, DORAs, SO1RAs); monotonic, law-of-mass-action; no cooperativity, heteromer-dependence, or state-trapping in the receptor pharmacology itself. Heteromer-adjacent note recorded (CB1R–OX1R colocalization, §7.3) as an interaction caution, not a direction-instability of the OX1 lever.

**Distance-from-akathisia (updated):** P3 (catalepsy under the actual D2-blockade trigger, with established-state reversal and canonical-D2-sparing) + **PH-adjacent strengthened**: the class has a positive human proof-of-concept on an **urge-to-move motor state** (RLS sensory+motor symptoms, class II crossover, m-SIT immobilization-provoked readout — the closest human analog to akathisia's urge; PMID 38246901) and a null human actigraphic/sleep-only read in the same population (PMID 39260076) — the honest human picture is "sensory/motor-symptom improvement reported, sleep-metrics-null, one study each." One caveat transplant: dopaminergic-treatment history blunted suvorexant response in RLS (PMID 40467956) — an untested analog question for the D2-blockade-exposed akathisia state.

---

## 9. Tier status and pre-registered promotion gate

**Status: Tier-2 (P3c N1), upgraded to the strongest Tier-2 row. Tier-1C blocked by (i) verified single-lab status with zero replication, (ii) the unadjudicated efficacy-preservation gate, (iii) the mechanism-coherence failure on the haloperidol arm, (iv) the stalled OX1-selective pipeline.** These are the same filter shapes that keep σ1R (human correlates, single lab) and GPR143 (cell-type necessity, one network) at Tier-2; promoting OX1R past them would break the hierarchy's own rule.

**THE promotion gate (one composite experiment, pre-registered):** haloperidol-DSP rat **passing Gate-0** (P2g §4.0 Teicher activation-without-ambulation battery), arms {OX1-preferring antagonist (SB-334867); dual DORA (suvorexant); vehicle}, with **conditioned-avoidance suppression preserved** (efficacy analog, now mandatory — closes the §2a gap) and a sedation/psychomotor battery; plus **an independent-lab replication** of the block+reversal with DOPAC/prolactin/locomotor sparing before any human step.
**Kill conditions:** (1) akathisia-pattern persists while catalepsy is blocked → State-1-only effect, demote to EPS-proxy row; (2) conditioned-avoidance efficacy lost with OX1 blockade → efficacy trade-off confirmed, demote to adjunct-only-with-caution or blacklist-grade trade-off; (3) benefit co-tracks sedation/hypolocomotion → sedation confound, fail; (4) reversal fails to replicate in a second lab → the P3c N1 evidence base collapses to a single unreproduced chain.

**Sequencing note (updates 02-hierarchy §7):** the OX1R gate queues behind Gate-0 as already written; its efficacy arm (conditioned avoidance) should be run **in the same study** as the pattern battery to make the efficacy-conflict adjudication one-experiment cheap.

---

## 10. Verification register (all NEW claims introduced by this card — verified this session)

| # | Claim | Source |
|---|---|---|
| 1 | Rasmussen 2007 SB-334867 blocks HAL 1 / RIS 2 / OLZ 10 mg/kg catalepsy (SB 0.01–10 mg/kg IP), reverses established catalepsy (2-h HAL-pretreated), spares hypolocomotion (HAL 0.1/RIS 0.3), NAc/striatal DOPAC (HAL 0.1/RIS 1), prolactin; alone inert; all-Lilly authorship | [PMID 17660489 (eutils efetch abstract)](https://pubmed.ncbi.nlm.nih.gov/17660489/) |
| 2 | Reversal dose (card's 10 mg/kg) + species/strain/bar-test = full-text-only details, not verifiable this session (PMC2779883 gated; Europe PMC 406/404) | access failure log (this session) |
| 3 | PubMed `orexin AND catalepsy` = 11 records; no independent replication of OX1-antagonist anticatalepsy | [esearch](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=orexin+AND+catalepsy) |
| 4 | SB-334867 (2 mg/kg IV) reverses orexin-A→LC excitation; alone inert on A9/A10; reverses acute HAL/OLZ A9/A10 increase AND chronic-21d decrease; spares OLZ LC activation | [PMID 17063151](https://pubmed.ncbi.nlm.nih.gov/17063151/) |
| 5 | Fadel 2002: weight-gain APDs ↑ Fos in lateral LH/PFA orexin neurons; low-weight-gain APDs did not; amphetamine activates medial not lateral; clozapine Fos in 75% of cortico-projecting orexin neurons | [PMID 12151553](https://pubmed.ncbi.nlm.nih.gov/12151553/) |
| 6 | Haloperidol reduces orexin-A-induced sympathetic firing, thermogenesis, HR (D2-gating of an orexin output) | [PMID 12507720](https://pubmed.ncbi.nlm.nih.gov/12507720/); review [PMID 29307079](https://pubmed.ncbi.nlm.nih.gov/29307079/) |
| 7 | LH→VTA orexin anatomy: ~20% of projecting cells orexin-A+; fibers apposed to DA somata/dendrites; low-density medial-NAc-shell innervation | [PMID 11983323](https://pubmed.ncbi.nlm.nih.gov/11983323/) |
| 8 | OX1R mRNA atlas: PFC/infralimbic, hippocampus, PVT, VMH, dorsal raphe, LC (striatum not named in abstract) | [PMID 11370008](https://pubmed.ncbi.nlm.nih.gov/11370008/) |
| 9 | Extensive TH × orexin-receptor coexpression in mouse VTA; VTA orexin-A/B ↑ NAc DA; intra-VTA SB334867A blocks morphine CPP | [PMID 16407535](https://pubmed.ncbi.nlm.nih.gov/16407535/) |
| 10 | DORA TCS-1102 + CP55,940 potentiated catalepsy via ventral-striatal CB1R–OX1R colocalization; OX2-selective did not | [PMID 34992518](https://pubmed.ncbi.nlm.nih.gov/34992518/) |
| 11 | MLR neurons are glutamatergic OX2R+; SN→MEA disynaptic input; MLR lesions → cataplexy + episodic gait immobility | [PMID 26157418](https://pubmed.ncbi.nlm.nih.gov/26157418/) |
| 12 | Orexin-A depolarizes lateral-vestibular neurons via OX1+OX2; posture/balance regulation | [PMID 21338887](https://pubmed.ncbi.nlm.nih.gov/21338887/) |
| 13 | Belsomra label (rev 3/2025): somnolence 7/3%, falls 2/0% in AD insomnia study; warnings incl. cataplexy-like leg weakness, sleep paralysis, complex sleep behaviors, suicidality; post-marketing "psychomotor hyperactivity"; grep for akathisia/parkinson/extrapyramidal/rigidity/tremor = zero | [openFDA BELSOMRA SPL](https://api.fda.gov/drug/label.json?search=openfda.brand_name:%22BELSOMRA%22) |
| 14 | Dayvigo label: "akathisia" term-search no-match (somnolence positive control matched); somnolence/fatigue 6.9–9.6% vs 1.3%; sleep paralysis 1.6/1.3%; CYP3A + CYP2B6 interactions | [openFDA Dayvigo searches](https://api.fda.gov/drug/label.json?search=%22akathisia%22+AND+openfda.brand_name:%22DAYVIGO%22) |
| 15 | Quviviq label: "akathisia" term-search no-match | [openFDA Quviviq search](https://api.fda.gov/drug/label.json?search=%22akathisia%22+AND+openfda.brand_name:%22QUVIVIQ%22) |
| 16 | FAERS: no significant DORA–suicidality association (ROR vs trazodone; completed suicide ROR lower for DORAs) | [PMID 38804896](https://pubmed.ncbi.nlm.nih.gov/38804896/) |
| 17 | FAERS-derived suvorexant landscape: 13,836 reports; "movement disorder" 0.54% (n=75); companion terms = sleep paralysis/sleep-walking/gait disturbance/weakness (consumer-mining source, caveat) | [eHealthMe](https://www.ehealthme.com/ds/belsomra/movement-disorder/) |
| 18 | DORAs vs BZD/Z in older adults with dementia: falls HR 0.35 [0.18–0.71], delirium HR 0.39, hospitalization HR 0.31 | [PMID 43039931](https://pubmed.ncbi.nlm.nih.gov/43039931/) |
| 19 | Suvorexant RLS proof-of-concept (class II crossover, n=40/41): improved IRLS, CGI, m-SIT, PLM ± arousal; sensory AND motor symptoms; well tolerated | [PMID 38246901](https://pubmed.ncbi.nlm.nih.gov/38246901/) |
| 20 | Suvorexant in well-controlled RLS+insomnia: no actigraphic change; ISI subjective improvement; fatigue 29.4% | [PMID 39260076](https://pubmed.ncbi.nlm.nih.gov/39260076/) |
| 21 | Dopaminergic-pretreated RLS patients respond worse to suvorexant/dipyridamole | [PMID 40467956](https://pubmed.ncbi.nlm.nih.gov/40467956/) |
| 22 | Lemborexant in DLB (n=13): sleep and cognition unchanged (tolerability) | [PMID 42877305](https://pubmed.ncbi.nlm.nih.gov/42877305/) |
| 23 | Japanese real-world: schizophrenia-spectrum comorbidity associated with ORA prescription (OR 1.07); daridorexant real-world in psychiatric comorbidity incl. schizophrenia (AIS −6.0, 8 nonserious TEAEs); SLIM lemborexant switch (ESS unchanged); delirium practice: ORAs as non-EPS alternatives | PMIDs [36867350](https://pubmed.ncbi.nlm.nih.gov/36867350/), [41262489](https://pubmed.ncbi.nlm.nih.gov/41262489/), [37243798](https://pubmed.ncbi.nlm.nih.gov/37243798/), [35099287](https://pubmed.ncbi.nlm.nih.gov/35099287/), [35219983](https://pubmed.ncbi.nlm.nih.gov/35219983/), [40931621](https://pubmed.ncbi.nlm.nih.gov/40931621/) |
| 24 | PD orexin-neuron loss 23% (Braak I) → 62% (stage V) | [PMID 17491094](https://pubmed.ncbi.nlm.nih.gov/17491094/) |
| 25 | Almorexant worsens cataplexy in orexin-depleted narcolepsy mice; caution in orexin-neurodegenerative populations; suvorexant dream-enactment case in PD | PMIDs [23449602](https://pubmed.ncbi.nlm.nih.gov/23449602/), [28212694](https://pubmed.ncbi.nlm.nih.gov/28212694/) |
| 26 | Tebideutorexant (JNJ-61393215): OX1-selective; phase 2a MDD-anxious-distress NULL on primary+key secondary, no serious AEs; human SAD 1–90 mg no significant PD effects (alertness/attention/motor/balance), somnolence 16.7 vs 12.5% ns | PMIDs [40215570](https://pubmed.ncbi.nlm.nih.gov/40215570/), [37165642](https://pubmed.ncbi.nlm.nih.gov/37165642/) |
| 27 | Nivasorexant (ACT-539313): first SO1RA in clinic; BED phase II completed 2022, not efficacious; CYP2C9/2C19/3A4 inhibition (moderate CYP3A4 at steady state) | PMIDs [38331429](https://pubmed.ncbi.nlm.nih.gov/38331429/), [38456603](https://pubmed.ncbi.nlm.nih.gov/38456603/), [37800597](https://pubmed.ncbi.nlm.nih.gov/37800597/) |
| 28 | CVN766: >1000-fold OX1-selective, brain-penetrant; Phase 1 SAD/MAD completed 2022 (NCT05105243, n=64, 5–250 mg; CSF:plasma ≈11.6/13.1); topline: no serious AEs, no somnolence signal; Phase 2 schizophrenia announced 2023 but never registered; tracker status Inactive (2025-09-22) | [PMID 38295907](https://pubmed.ncbi.nlm.nih.gov/38295907/); [Cerevance CVN766 page](https://www.cerevance.com/studies/cvn766); [CT.gov NCT05105243](https://clinicaltrials.gov/study/NCT05105243); [Ozmosi profile](https://pryzm.ozmosi.com/product/24707) |
| 29 | Seltorexant = selective OX2R antagonist; phase 3 MDD adjunct, mixed results | [PMID 42668390](https://pubmed.ncbi.nlm.nih.gov/42668390/) |
| 30 | Lemborexant–clozapine DDI: lemborexant = time-dependent CYP3A4 inhibitor; clozapine C-trough ↑ with oversedation; in vitro TD-CYP3A4 IC50 2.8/4.1 µM | [PMID 37596710](https://pubmed.ncbi.nlm.nih.gov/37596710/) |
| 31 | Chronic SB-334867 aggravated memory/LTP with ↑Aβ oligomers/p-tau in 3xTg-AD mice | [PMID 36280008](https://pubmed.ncbi.nlm.nih.gov/36280008/) |
| 32 | `SB-334867 AND (conditioned avoidance OR antipsychotic efficacy)` = **0 PubMed records** | [esearch](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=SB-334867+AND+(%22conditioned+avoidance%22+OR+%22antipsychotic+efficacy%22)) |
| 33 | Mirtazapine-independent F1 re-read of DORA suicidality: label warning exists (trial questionnaire, dose-dependent), FAERS-negative | PMIDs 38804896 + openFDA label text (row 13) |

---

## 11. Handoff notes to the synthesis agent (row updates for 02-hierarchy-v2)

1. **Update the §4b OX1R row** with: F1 upgraded (human class record + RLS PoC + falls HR 0.35); F2 sharpened (single-lab verified; no replication; haloperidol-arm coherence failure; dorsal-striatal localization unverified); F3 gains the mandatory efficacy-preservation arm; F4 stands. Distance line: P3 + PH-adjacent (RLS motor PoC).
2. **Update §8 limitation 6** ("single-lab chains"): OX1R/Lilly single-lab status is now a *verified* fact with a zero-replication corpus check, not a program assumption.
3. **Add to the experiment ladder (§7):** the OX1R gate experiment should merge its efficacy-preservation arm (conditioned avoidance) into the Gate-0-validated pattern battery — one study adjudicates both.
4. **Do not promote to Tier-1C** on this card. If an independent replication + efficacy-preservation demonstration both land positive, this becomes the board's cleanest generator-axis drug-adjacent nomination and a Tier-1C candidate on the next revision.
5. Carry forward the **CVN766-class opportunity**: an OX1-selective, somnolence-sparing, schizophrenia-indicated compound exists at Phase-1-complete (currently inactive). If Cerevance or anyone revives it, the akathisia-adjunct read becomes a low-cost add-on readout inside an existing schizophrenia program.

*Agent-Model: z-ai/glm-5.3-flash · Handoff: task V2 (OX1R verification/stress-test → cards/V2-ox1r-verification.md) — file write only, no commit.*
