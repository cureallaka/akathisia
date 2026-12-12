# N3 — DRILL: PICK1–GluA2 master-switch (State-3) and 5-HT2C state-split (dual deep-dive)

**Card:** N3 · akatargets program · sprint 2 (post-synthesis; runs after `02-hierarchy-v1.md` 2026-11-28)
**Task:** drill the two P3c descendants the synthesis flagged as needing resolution — (A) the PICK1–GluA2 master-switch nomination (P3c N4; 02 §4b row "PICK1–GluA2 master-switch") and (B) the 5-HT2C state-split row (P3c §6.6 upgrade package; 02 §4b row "5-HT2C antagonism", P1b row 8).
**Conventions:** F1–F4 per 00 §1; phenotype-distance codes PH/PT/P1/P2/P3/P4 per P1a §0.1; discipline = single-mechanism-first, subtype × region × direction annotation, direction-ambiguous entries barred from Tier-1. Tags: **[V]** = verified this session via PubMed efetch/web (registered §7); **[P]** = program-grounded fact, cited by reference, not re-verified; **[U]** = stated but not verified (open item). Every NEW factual claim introduced here is [V] unless marked [U].

---

## PART A — PICK1–GluA2 PDZ interface drill (State-3 / withdrawal-limited)

### A.1 The systemic-tool evidence package (verified in full this session)

**Turner C, De Luca M, Wolfheimer J, Hernandez N, Madsen KL, Schmidt HD. Neuropharmacology 164:107901 (2020), PMID 31805281 [V — abstract + PMC6954965 full text]:**
- TAT-P4-(DATC5)2 = bivalent high-affinity PICK1 PDZ-domain peptide inhibitor, **Ki = 1.7 nM**, built from the best-known PICK1 PDZ ligand (DAT C-terminus, "DATC5") in a dimeric configuration (Erlendsson 2014 lineage). Systemic doses **0.3 and 3.0 nmol/g i.v.** (45 min before a 10 mg/kg cocaine prime); intra-shell microinfusions 0.3/3.0 pmol.
- Systemic 3.0 nmol/g dose-dependently attenuated cocaine-priming reinstatement; **0.3 nmol/g was inactive** (threshold-shaped: significance only at the top dose — dosing-edge caveat, honest note).
- At the active dose: **no operant-learning deficit (sucrose seeking intact), no locomotor suppression** (photobeam x–y).
- BBB penetration demonstrated with TAMRA-conjugated peptide: visualized in the **nucleus accumbens shell** at 15/45/90 min; molecular target-engagement validated — peptide accumulation in cultured striatal MSNs **scales with PICK1 expression** (shRNA knockdown ↓ signal; shRNA-resistant PICK1 overexpression ↑ signal). DARRP-32+ MSN localization.
- Rats were **male Sprague-Dawley only** (sex-variable gap in the primary study itself).
- Patent P4997EP00 filed; authors declare no competing financial interests.
- Lineage cited within Turner 2020 [V via PMC ref list]: blocking PICK1–GluA2 in the accumbens shell attenuates reinstatement (Famous 2008); PICK1–GluA2 disruption blocks cocaine-induced VTA LTP-type plasticity (Bellone & Lüscher 2006); Pick1-null mice show attenuated cocaine hyperlocomotion/self-administration (Jensen 2018); FSC231 small-molecule PICK1 inhibitor, Ki = 10.1 µM (Thorsen 2010) — the shell microinfusion tool, Schmidt 2013 (PMID 23986250, [P] registered in P3c §7).

**Replication status of the systemic tool [V, search-dated]:** an Esearch on the TAT-P4/DATC5 lineage returns only the Copenhagen group's own applications — the inflammatory-pain paper (TAT-P4-(C5)2, Jensen KL et al., Front Cell Neurosci 15:750902, 2021, PMID 34975407: mechanical-allodynia relief via central + peripheral PICK1 inhibition with **no significant effects on novelty-induced locomotion, abuse liability, or memory**) and their psychostimulant-treatment review (Jensen KL et al., Front Pharmacol 13:854176, 2022, PMID 36160447). The two other "Tat-P4" hits in the literature (Gean lab BLA dynamin peptide, PMID 21677169; perirhinal endocytosis blockade, PMID 36911226) are the **dynamin** inhibitory peptide, a different molecule — not to be conflated with the PICK1 ligand. **No independent-lab replication of the reinstatement effect exists as of this search.** Commercial translational status: the Copenhagen group declares a spinout (**DolorestBio**) with exclusive license on TAT-P4-(C5)2 and two EPO patent applications [V, both COI statements] — an inventor-owned single-network translational line (F2 relevance, same shape as the Kyoto/GME flag).

### A.2 The CI-AMPAR-replacement question — the card's headline structural finding

**Scheyer AF, Christian DT, Wolf ME, Tseng KY. Front Synaptic Neurosci 10:36 (2018), PMID 30459590 [V]:** in >35 d withdrawal from cocaine self-administration (the State-3-like substrate), an emergent **persistent mGlu1-mediated LTD** in NAc core MSNs is expressed as **dynamin-dependent (DIP-sensitive) endocytosis of CP-AMPARs**, and "CP-AMPAR endocytosis is normally coupled to the PICK1-mediated insertion of **CI-AMPARs**" — and this coupling is **not obligatory**: disrupting PICK1-mediated CI-AMPAR insertion with **pep2-EVKI spared mGlu1-mediated CP-AMPAR endocytosis**.

**The direction question, made concrete.** The task asks: does blocking PICK1–GluA2 *remove* CP-AMPARs, or does it *break the CI-AMPAR replacement* that normally follows removal? What is verified:

1. **"Blocking PICK1 removes CP-AMPARs" is falsified at the slice level in the mGlu1-LTD context.** CP-AMPAR removal in the emergent LTD is mGlu1→dynamin and runs fine when the PICK1–GluA2 PDZ arm is blocked (pep2-EVKI) [V]. PICK1 is not the remover in that paradigm; it is the **CI-AMPAR inserter** coupled to the removal event.
2. **Two verified, opposite published framings of PICK1's operative role.** Scheyer/Tseng framing: PICK1 mediates **insertion** of CI-AMPARs at accumbal synapses [V]. Briand-lab framing (mPFC, cocaine seeking): "PICK1 plays an opposing role to that of GRIP, **removing AMPARs from the synapse**" (Wickens MM et al., Addict Biol 2021, PMID 34110073, abstract [V]). These are literally opposite descriptions of the same protein's operative direction in adjacent synapse-population contexts. Both are verified; neither generalizes to the other's region.
3. **The addiction-behavioral benefit is real but composition-undecomposed.** Every successful PICK1 blockade (shell pep/FSC-231; systemic TAT-P4) improved behavior without any decomposition of whether the benefit rode CP-AMPAR removal, CI-AMPAR replacement failure, or a non-compositional readout. [V for the behavioral results; decomposition absent.]
4. **The qualifying-state interaction is entailed but never measured.** In the haloperidol/antipsychotic substrate, program ground truth [P: P2g line 38] states mGlu1 surface expression itself declines during the pathology — the removal route is hypoactive, so CP-AMPARs persist precisely because neither the remover nor the normal homeostasis runs. Prediction under the Scheyer reading: systemic PICK1-PDZ blockade in the haloperidol state does **nothing** to standing CP-AMPARs but forecloses any future CI-AMPAR re-insertion; combined with an mGlu1-PAM exchange (P2g SYN119 arm), it would yield CP-AMPAR removal **without replacement** — AMPAR-sparse synapses. This is a testable, falsifiable interaction signature, not a settled direction.

**Verdict on A.2:** the direction of a systemic PICK1-GluA2 blockade in the State-3 substrate is **genuinely unresolved**, now with the resolution path named: the ambiguity is a verified **two-lab framing conflict** (inserter vs remover), not just an unmeasured gap. Per program discipline (direction-ambiguous barred from Tier-1), the row stays Tier-2/tool-level **regardless of tool quality**, until the direction is adjudicated in the haloperidol substrate.

### A.3 Sex-specific reversals (verified)

- **PMID 34110073 [V]:** conditional mPFC PICK1 deletion **attenuates** cue-induced cocaine seeking in **male** mice; the same deletion **increases** it in **females** (opposite direction); gonadectomy of males **eliminated** the effect (androgen-dependent); no sucrose effects.
- **PMID 37541099 [V]:** in females, PICK1 and GRIP knockdown in mPFC both **increase** seeking (roles not dissociated); ovariectomy raised seeking in GFP controls with no ovariectomy effect in knockdowns — circulating ovarian hormones interact with PICK1 effects.
- Primary systemic-PICK1 efficacy study (Turner 2020) used **males only** [V].
- This is a machinery-level direction-reversal (region = mPFC, not NAc core D2-MSNs), so it is a caution rather than a State-3 falsifier — but it is exactly the kind of direction instability the program refuses at Tier-1, and it mandates sex-stratified analysis in any State-3 adjudication.

### A.4 F1–F4 audit (PICK1–GluA2 master-switch)

- **F1: PASS-conditional.** No D2/VMAT2/anticholinergic/global-Gq or NMDAR liability — the manipulation is AMPAR-composition control in state-recruited synapses. Sparing data [V]: no sucrose-seeking effect, no locomotor suppression at active dose (Turner); no memory/abuse-liability/novelty-locomotion effects (Jensen pain paper, TAT-P4-(C5)2). Flag: normal-state AMPAR trafficking (FSIs, basal synapses) runs on the same machinery — slice-level composition selectivity ≠ cell-pathology selectivity (program IEM-1460 caveat [P: P3c §1-N4]); systemic dosing reaches mPFC where the verified sex-reversal lives.
- **F2: FLAG (heavy).** (i) The verified two-lab opposite framing of PICK1's operative role (A.2). (ii) **Zero independent-lab replication** of the systemic reinstatement effect; follow-up literature is the inventor group's own (DolorestBio COI). (iii) Primary efficacy study male-only. (iv) Threshold-shaped dosing (0.3 inactive/3.0 active). (v) **No PICK1 manipulation has ever been run in a D2-blockade state** (program ground truth [P]); the CP-AMPAR rescue record is entirely cocaine-craving (P4 distance).
- **F3: N by construction — subtype-LIMITED.** Substrate is state-recruited (withdrawal-type CP-AMPAR states); absent in acute/tardive iMSN-hypoactivation states → inert elsewhere, per P1b row-4 convention [P]. Not a constitutive wrong-way pull; the residual shared-machinery note (TNFα-brake economy [P: P3b]) stands.
- **F4: PASS.** Competitive PDZ-ligand pharmacology at a protein–protein interface (orthosteric at the PPI surface; no conformational stabilization, no cooperativity). TAT delivery-kinetics fragility is PK, not F4.

### A.5 Subtype × region × direction annotation (PICK1)

- **Subtype:** withdrawal-emergent/persistent (State 3) ONLY; inert acute/tardive by substrate absence (subtype-LIMITED, not conflicted).
- **Region:** target = NAc core D2-MSNs (Kruyer substrate); demonstrated systemic penetration locus = NAc shell (Turner [V]); core inferred, not visualized.
- **Direction:** **unresolved — verified two-lab framing conflict (inserter vs remover); BARRED from Tier-1 by rule until adjudicated in the haloperidol substrate.**

### A.6 THE discriminating experiment (PICK1) — Kruyer-preparation 4-arm, molecular gate before behavior

**Preparation:** Kruyer haloperidol-withdrawal accumbal-core D2-MSN CP-AMPAR state [P: Mol Psychiatry 2021, program ground truth]. Gate-0 Teicher pattern battery (activation-without-ambulation) validated first [P: P2g §4.0].

**Arms (4):**
1. **TAT-P4-(DATC5)2 systemic**, 3.0 nmol/g i.v. (the verified active dose), 45-min pre-treatment.
2. **FSC-231 NAc-core microinfusion** (small-molecule PDZ-tool cross-check).
3. **AAV-Sh-Pick1 in core D2-MSNs** (genetic ground truth).
4. **Vehicle/scrambled-TAT control.**

**Molecular verification BEFORE behavior (mandatory, P2g discipline [P]):**
- **Rectification index + NASPM sensitivity** of AMPA EPSCs in core MSNs, per state/arm — the CP-AMPAR substrate must be confirmed present before any behavioral claim.
- **CI-coupling readout** (the direction-adjudicator): DHPG-induced CP-AMPAR endocytosis vs CI-AMPAR insertion in the haloperidol state (the Scheyer paradigm transplanted); GluA2 surface fraction; AMPA-EPSC CI/CP decomposition. **Direction readout:** if TAT-P4 reduces RI by itself in the haloperidol state → remover/anti-plasticity reading supported; if TAT-P4 leaves RI unchanged but blunts the CI-AMPAR insertion coupled to DHPG endocytosis → rebalancer-break reading supported. Extension sub-arm (named, optional): TAT-P4 × SYN119 interaction — predicts CP-AMPAR removal without replacement (AMPAR-sparse synapses) under the rebalancer-break reading [derived from A.2; the signature test].

**Behavior:** Teicher akathisia-pattern (AIW without ambulation, P2g Gate-0 instruments) in BOTH inductions (haloperidol-DSP + fluoxetine-akathisia [P]) with a full normal-state battery (basal actometry, progressive ratio, amphetamine/apomorphine response). **Sex-stratified analysis mandated** (A.3).

**Kill/adjudication conditions:** (a) molecular normalization without pattern reversal → the CP-AMPAR arm is phenotype-invalidated for akathisia (P2g Arm-B logic [P]); (b) pattern reversal with ≥24-h re-emergence and no permanent-replacement path → tool-level demotion only; (c) direction conflict between the two lab framings persists (CI-coupling readout matches neither prediction) → the master-switch concept itself is mis-specified at this node; demote the whole insertion-machinery row.

### A.7 VERDICT (PICK1–GluA2)

**Tier-2 (tool/probe-level) RETAINED; not promotable to Tier-1 under any current evidence.** The systemic, brain-penetrant tool package is real and better verified than P3c registered (Ki 1.7 nM; target-engagement validated; sparing data), but (i) the operative direction is a **verified two-lab framing conflict**, not merely unknown — this alone bars Tier-1; (ii) zero independent replication of the systemic behavioral effect, inventor-network translational line (DolorestBio), male-only primary study, threshold dosing; (iii) zero D2-blockade-state data anywhere. The Kruyer 4-arm with the CI-coupling readout is a **direction-adjudication experiment** (which framing holds), not an efficacy test — run it before any promotion language. Subtype-limited (State-3), region-nailed (NAc core), direction-barred.

---

## PART B — 5-HT2C state-split drill (acute catalepsy + chronic VCMs + the standalone-drug gap)

### B.1 In-state evidence, verified and refined

**Creed-Carson M, Oraha A, Nobrega JN. Behav Brain Res 219:273–279 (2011), PMID 21262266 [V — abstract]:**
- **Acute:** SB242084 (0.5 mg/kg) **reduced HAL-induced catalepsy**; the 5-HT2A-selective antagonist M100907 (0.5 mg/kg) and the mixed 5-HT2A/2C antagonist ketanserin (1 mg/kg) were **without effect** acutely. → The acute in-state signal is pharmacologically dissociated to the 2C subtype: 2C-selective hits, 2A-selective fails, mixed fails.
- **Chronic:** in HAL-treated rats, **both ketanserin and SB242084 attenuated VCMs**; M100907 had none. → The chronic (tardive-proxy) endpoint is hit by 2C-selective and mixed (not 2A-pure) pharmacology.
- **State-change:** **5-HT2C but not 5-HT2A mRNA was altered in several brain regions after chronic HAL.** [V for the change; the **sign (up vs down) is not reported in the abstract** — registered as an unsigned state-change; full-text sign check is an open item [U].]
- **Mechanism dissonance (honest caveat):** none of the three drugs reduced HAL-induced Fos in striatum or frontal cortex, and M100907 actually **potentiated** NAc Fos — the anti-cataleptic effect did not co-track the classic expression readout.

**Marchese G et al. Br J Pharmacol 140:520–526 (2003), PMID 12970091 [V — abstract]:** the 5-HT2A/2C antagonists ritanserin, RS102221 and **SB242084 antagonized HP-induced catalepsy** (more effective against HP alone than HP+THC catalepsy) — **independent-lab (Cagliari) replication of the acute anti-cataleptic effect.**

**Correction to the synthesis row (deliver to synthesis agent):** 02 §4b currently reads "SB242084 reduces acute catalepsy AND chronic VCMs in two labs." Verified shape is: **acute catalepsy = two labs (Toronto + Cagliari); chronic VCM = single lab (Toronto)**. The row's direction validation survives the refinement (in-state manipulation in two labs on the acute endpoint; VCM agreement inside one lab, plus the mRNA state-change), but the "two labs" wording must be split per endpoint.

### B.2 The standalone-drug gap (verified landscape this session)

**Answer: no 5-HT2C-selective antagonist is approved or in active clinical development, anywhere.**
- **Lorcaserin** = 5-HT2C agonist (Belviq/Belviq XR, obesity) — **voluntarily withdrawn from the US market 2020-02-13 at FDA request** over the CAMELLIA-TIMI 61 cancer signal [V — Eisai withdrawal press release; NEJM FDA-review commentary]. The 2C-agonist direction is a confirmed clinical dead-end.
- **Bexicaserin (LP352, Longboard)** = 5-HT2C-selective **agonist** — the only advancing 2C-directed clinical program, in Phase 3 for developmental and epileptic encephalopathies (PACIFIC OLE; "selectively activates 5-HT2C receptors" — thalamocortical circuit) [V — AES abstract + trial press]. Agonist direction again.
- **LY03017 (Luye Pharma)** = **5-HT2AR inverse agonist + 5-HT2CR antagonist** (dual): FDA IND cleared 2025-11-24 (SAD trial exempted); Phase I in China (safe, linear oral PK, steady state ~3 d, no serious TEAEs in healthy adults and seniors); **China Phase II for AD psychosis (first subject enrolled 2026-04-15**, randomized, double-blind, placebo-controlled); targets ADP/PDP/negative symptoms [V — both Luye press releases]. **Not 2C-selective** — so the 2C-selective gap stands — but this is the only clinical-grade orthosteric 2C-antagonist chemistry in active development, and its 2A-inverse-agonist arm is exactly the Tier-1C #1 direction (parkinsonism-neutral class by the pimavanserin precedent). Note its own mechanism claim: **"inhibiting dopamine release in the ventral striatum and enhancing dopamine release in the prefrontal cortex"** [V] — the developer's desired ventral-DA direction is DOWN, i.e., their dual chemistry pulls *against* pure-2C-antagonism's DA-disinhibition direction (see B.3).
- **Historical:** PRX-00023 (Epix, 2C-antagonist depression/anxiety program) terminated [V — trade press]; SB-206553 appears only in reagent catalogs (no active clinical program identified in searches) [V, search-dated].
- **Approved exposure with a 2C-antagonist arm:** **agomelatine** = MT1/MT2 agonist + 5-HT2C antagonist, approved antidepressant [V — Millan 2022 review PMID 35795687 (Servier COI flagged); cohort and trial papers agree on the profile]; AEs no higher than placebo at active doses in GAD studies (Millan) and no liver-enzyme abnormalities in a 12.5 mg AD-agitation RCT (n=56, CMAI benefit −12.39, PMID 40221303) [V]. **But: two published case reports of agomelatine-INDUCED akathisia** — PMID 25317372 (38-year-old woman, monotherapy) and PMID 22290205 (with duloxetine; authors attribute to noradrenergic overstimulation DDI) [V]. MT-first polyvalency prevents 2C-arm attribution — same confound shape as mirtazapine — but the nearest approved 2C-arm exposure carries its own rare akathisia-induction cases (F2/F3-relevant caution for the row).
- **Bundle-context negative safety ledger (2C-arm drugs):** mirtazapine-associated movement disorders review — 52 reports/179 cases including **10 akathisia cases**, management = withdrawal, no rechallenge [V — PMID 33163376]. Plus program-known mirtazapine label/akathisia ADR [P].
- **Negative human genetic signal:** HTR2A/HTR2C/HTR6 polymorphisms showed **no association with haloperidol akathisia** in a 229-patient male cohort (the HTR1B rs13212041 TT genotype was the associated one) [V — PMID 32231051]; HTR2C's replicated human pharmacogenetic association is **APD-induced weight gain**, not akathisia [V — PMID 20135898 review].
- **ALTO-300 (Alto Neuroscience, Phase II MDD, recruiting):** surfaced in the landscape search but its mechanism is **not disclosed in the registered trial record** (ClinicalTrials.gov NCT05922878; Alto investor pages inaccessible this session) [V for the trial record's silence; mechanism claim unverified → **excluded from the 2C landscape pending verification**].

### B.3 The DA-disinhibition tardive risk — sharpened from "theoretical" to "constitutive, with an adjacent-state demonstration"

- **Constitutive direction (program-cited [P: P1b row 8 note, Di Matteo PMID 11339973]):** 5-HT2C receptors exert tonic inhibitory control of brain dopaminergic function; blockade enhances DA transmission. This is the receptor's standing function, not a state-dependent quirk — under the program's own F3 operationalization ("constitutive target with a wrong-way pull elsewhere = conflict"), the wrong-way pull is **constitutive**, not merely prospective.
- **Adjacent-state directional demonstration (NEW, verified):** **SB242084 (0.5–1 mg/kg i.p.) ENHANCED expression of cocaine-induced conditioned hyperactivity**, while the 2C agonist MK212 suppressed it, at doses not altering basal activity (Liu S & Cunningham KA, Drug Alcohol Depend 2006, PMID 16146672) [V]. A sensitization-state expression construct moves the WRONG way under 2C blockade. This is not a tardive/D2-supersensitivity preparation, but it is a direct in-state demonstration of the pro-sensitized-expression direction the row's tardive-risk note worries about.
- **In-state data pulling the other way remain the row's anchor:** Creed-Carson's chronic-VCM attenuation (tardive-proxy state, correct direction [V]) — so the conflict is **axis-level and prospective, not yet demonstrated in a tardive akathisia preparation**. The row stays outside the F3-AMBIGUOUS register, but its F3 flag must now name: constitutive DA-disinhibition + verified sensitization-state enhancement datum + LY03017's counter-direction ventral-DA claim as the developer-side tension.
- **Antipsychotic-efficacy risk rides the same axis:** ventral-DA disinhibition in an antipsychotic-treated population is the wrong direction for both efficacy and tardive evolution; LY03017's claimed profile shows the industry wants ventral-DA reduced in psychosis populations — a pure 2C antagonist cannot deliver that.

### B.4 F1–F4 audit (5-HT2C antagonism)

- **F1: FLAG.** No 2C-selective standalone pharmacology exists for humans (research-only; every human exposure is bundle-only). Weight-gain class: HTR2C = the replicated APD-weight-gain pharmacogenetic association [V]; the anti-obesity program ran the opposite (agonist) direction [V]. Mitigations: pure 2C antagonism carries no anticholinergic/QTc/VMAT2 liability; agomelatine's safety package is benign at active doses (AEs ≈ placebo in GAD; no LFT abnormality in the AD RCT) [V] — though agomelatine's approved hepatic-monitoring requirement was not re-verified this session [U, label-check pending].
- **F2: FLAG.** Acute anti-catalepsy = two labs [V]; chronic VCM = single lab [V]; 5-HT2C mRNA state-change unsigned [U]; Fos dissonance (benefit did not co-track the expression readout) [V]; zero human akathisia data on any 2C-directed direction; two agomelatine-induced-akathisia case reports on the nearest approved 2C-arm drug (bundle-confounded) [V]; mirtazapine bundle MD-ledger includes 10 akathisia cases [V]; no HTR2C–akathisia genetic association (one cohort, negative) [V].
- **F3: FLAG (upgraded, not escalated).** In-state direction-validated in D2-blockade states (acute two-lab; chronic single-lab VCM); wrong-way pull = constitutive DA disinhibition, entailed and directionally demonstrated in an adjacent sensitization-expression state (Liu 2006 [V]), never demonstrated in a tardive/D2-supersensitivity akathisia preparation. Subtype annotation: acute = demonstrated; chronic/tardive-proxy = demonstrated in rat VCM only; prospective supersensitivity axis = UNTESTED and directionally at risk.
- **F4: PASS.** Orthosteric competitive antagonists (SB242084-class; agomelatine likewise orthosteric); monotonic law-of-mass-action pharmacology; no cooperativity/heteromer/state-trapping dependence on record.

### B.5 Subtype × region × direction annotation (5-HT2C)

- **Subtype:** acute (S1-adjacent, anti-cataleptic — two labs) + chronic/tardive-proxy (S2-adjacent, anti-VCM — single lab); tardive-direction prospective risk untested; withdrawal (S3) untested.
- **Region:** whole-brain systemic (2C distribution; relevant loci = striatal/midbrain DA control); no region-resolved analysis exists in any in-state study.
- **Direction:** ↓5-HT2C signaling — clean in every measured rodent D2-blockade state; constitutive wrong-way DA-disinhibition pull named and adjacent-state-demonstrated, tardive-state-undemonstrated.

### B.6 THE discriminating experiment (5-HT2C) — standalone 2C-selective agent in the Gate-0 battery

**Preparation:** Gate-0 Teicher pattern battery (IR actometry ≥10 Hz; activation-without-ambulation criterion; fluoxetine positive control; amphetamine negative control) run in **BOTH inductions** — haloperidol-DSP and fluoxetine-akathisia [P: P2g §4.0].

**Arms:** {SB242084-class 2C-selective antagonist, 0.5 mg/kg i.p. (the Creed-Carson active dose [V]); **agomelatine** as the human-adjacent approved 2C-arm comparator; vehicle}. Optional third pharmacology: a longer-half-life research 2C antagonist to control for SB242084's short PK [U — agent to be selected].

**Endpoints (primary):** akathisia-pattern reversal in both inductions.
**Dissociation endpoints:** catalepsy (acute induction) — the in-state replication check; open-field/rotarod sparing; weight/food-intake monitoring (F1 weight-gain class).
**Wrong-way probes (the F3 adjudication — mandatory):** (i) amphetamine-challenge/sensitization-expression probe (the Liu 2006 prediction test [V]: 2C blockade should enhance a sensitized-state expression if the DA-disinhibition direction is operative); (ii) VCM rechallenge in the chronic arm (tardive-proxy direction); (iii) conditioned-avoidance suppression (antipsychotic-efficacy preservation analog).

**Kill conditions:** (a) pattern persists while catalepsy is blocked (State-1-only effect; OX1R-shaped kill); (b) benefit co-tracks hypolocomotion/sedation; (c) **sensitized-expression ↑ or VCM worsening on rechallenge** → the wrong-way pull is DEMONSTRATED in a supersensitivity axis → the row moves to the F3-AMBIGUOUS register and is barred from Tier-1 permanently; (d) conditioned-avoidance efficacy impaired → antipsychotic-co-treatment conflict (standalone-agent premise collapses in the real population).

### B.7 VERDICT (5-HT2C state-split)

**Tier-2 RETAINED with a materially upgraded evidence spine and a materially upgraded risk spine.** Verified in this card: in-state direction-validated in rat D2-blockade states (acute anti-catalepsy two labs; chronic anti-VCM one lab; 2C/2A pharmacological dissociation inside the same study; chronic-HAL 5-HT2C-not-2A mRNA state-change, sign unsigned); **the 2C-selective standalone gap is confirmed absolute** — no 2C-selective antagonist approved or in development; the only advancing 2C program is an agonist (bexicaserin, epilepsy); the 2C-agonist direction is a confirmed clinical dead-end (lorcaserin withdrawn 2020); the nearest clinical chemistry carrying a 2C-antagonist arm is LY03017 (2A-inverse-agonist/2C-antagonist dual, China Phase II ADP, US IND cleared) — T1-1-compatible on the 2A arm, and its own program claims ventral-DA **reduction**, i.e., the developer pulls against pure-2C-antagonism's DA direction; agomelatine is the approved 2C-arm exposure and it carries **two akathisia-induction case reports**. The DA-disinhibition wrong-way pull is now **constitutive-and-adjacent-state-demonstrated** (SB242084 enhances cocaine-conditioned hyperactivity expression), tardive-state-undemonstrated. **Gate to promotion: the standalone 2C-selective agent in the Gate-0 battery with the amphetamine-challenge/VCM/avoidance wrong-way probes. Until those probes return clean, the row must not be promoted above Tier-2 (Tier-1 bar: direction-ambiguous barred).**

---

## §7. Verification register (all checked this session)

| Claim | Source |
|---|---|
| TAT-P4-(DATC5)2 systemic PICK1 PDZ inhibitor (Ki 1.7 nM; 0.3/3.0 nmol/g i.v., 0.3/3.0 pmol shell; reinstatement ↓ only at 3.0; no sucrose/locomotor deficit; BBB + NAc-shell visualization; MSN accumulation PICK1-dependent; male-only rats; patent P4997EP00) | [PMID 31805281 — abstract + PMC6954965 full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC6954965/) |
| FSC231 PICK1 Ki = 10.1 µM; lineage citations (Famous 2008; Bellone & Lüscher 2006; Jensen 2018 Pick1-KO) | cited within PMC6954965 |
| >WD35 emergent mGlu1-LTD = dynamin-dependent CP-AMPAR endocytosis; endocytosis coupled to PICK1-mediated CI-AMPAR insertion; coupling not obligatory (pep2-EVKI spared endocytosis) | [PMID 30459590](https://pubmed.ncbi.nlm.nih.gov/30459590/) |
| mPFC PICK1 deletion: attenuates male seeking, increases female seeking; androgen-dependent; no sucrose effect | [PMID 34110073](https://pubmed.ncbi.nlm.nih.gov/34110073/) |
| mPFC PICK1/GRIP knockdown both increase female seeking; ovarian-hormone interaction | [PMID 37541099](https://pubmed.ncbi.nlm.nih.gov/37541099/) |
| TAT-P4-(C5)2 in inflammatory pain: allodynia relief central+peripheral, no locomotion/abuse-liability/memory effects; DolorestBio exclusive license + 2 EPO patents (COI statements) | [PMID 34975407](https://pubmed.ncbi.nlm.nih.gov/34975407/) / [PMID 36160447](https://pubmed.ncbi.nlm.nih.gov/36160447/) |
| "Tat-P4" dynamin peptide (Gean lab BLA) = different molecule | [PMID 21677169](https://pubmed.ncbi.nlm.nih.gov/21677169/) |
| Creed-Carson 2011: SB242084 0.5 mg/kg ↓ acute HAL catalepsy; M100907 + ketanserin acute null; SB242084 + ketanserin ↓ chronic VCMs, M100907 null; 5-HT2C-not-2A mRNA altered after chronic HAL (sign unreported); no drug ↓ Fos; M100907 ↑ NAc Fos | [PMID 21262266](https://pubmed.ncbi.nlm.nih.gov/21262266/) |
| Marchese 2003: SB242084 (with ritanserin, RS102221) antagonizes HP catalepsy (second lab) | [PMID 12970091](https://pubmed.ncbi.nlm.nih.gov/12970091/) |
| Lorcaserin = 5-HT2C agonist; voluntary US withdrawal 2020-02-13 at FDA request (CAMELLIA-TIMI 61 cancer) | [Eisai press release](https://media-us.eisai.com/2020-02-13-Eisai-to-Voluntarily-Withdraw-BELVIQ-R-BELVIQ-XR-R-in-the-U-S) / [NEJM commentary](https://www.nejm.org/doi/full/10.1056/NEJMp2003873) |
| Bexicaserin = 5-HT2C-selective agonist; Phase 3 DEEs (PACIFIC OLE) | [AES abstract](https://cms.aesnet.org/abstractslisting/bexicaserin-selectively-activates-5-ht2c-receptors-to-modulate-activity-in-the-thalamocortical-circuit-relevant-for-absence-seizures) / [ACT headline](https://www.appliedclinicaltrialsonline.com/view/bexicaserin-seizure-reduction-developmental-epileptic-encephalopathies) |
| LY03017 = 5-HT2AR inverse agonist + 5-HT2CR antagonist; FDA IND 2025-11-24 (SAD exempted); Phase I China safe/linear PK; China Phase II ADP first subject 2026-04-15; claimed ventral-striatal DA ↓ / PFC DA ↑ | [Luye IND release](https://luye.cn/lvye_en/view.php?id=2358) / [Luye Phase II release](https://www.luye.cn/lvye_en/view.php?id=2389) |
| PRX-00023 (Epix) depression program terminated | [Epix termination report](https://www.pharmaceutical-business-review.com/news/cd4bdepix_terminates_depression_drug_develo/) |
| Agomelatine = MT1/MT2 agonist + 5-HT2C antagonist (approved antidepressant); GAD AEs ≈ placebo | [PMID 35795687 — Millan 2022 (Servier COI)](https://pubmed.ncbi.nlm.nih.gov/35795687/) / [PMID 39008875](https://pubmed.ncbi.nlm.nih.gov/39008875/) / [PMID 41731588](https://pubmed.ncbi.nlm.nih.gov/41731588/) |
| Agomelatine 12.5 mg add-on RCT in AD agitation: CMAI −12.39; no LFT abnormalities | [PMID 40221303](https://pubmed.ncbi.nlm.nih.gov/40221303/) |
| **Agomelatine-induced akathisia case reports ×2** | [PMID 25317372](https://pubmed.ncbi.nlm.nih.gov/25317372/) / [PMID 22290205](https://pubmed.ncbi.nlm.nih.gov/22290205/) |
| Mirtazapine-associated MDs: 52 reports/179 cases; 10 akathisia; withdrawal management | [PMID 33163376](https://pubmed.ncbi.nlm.nih.gov/33163376/) |
| SB242084 (0.5–1 mg/kg) ENHANCES cocaine-conditioned hyperactivity expression; MK212 suppresses; basal activity unchanged | [PMID 16146672](https://pubmed.ncbi.nlm.nih.gov/16146672/) |
| HTR2A/HTR2C/HTR6 polymorphisms NOT associated with haloperidol akathisia (n=229); HTR1B rs13212041 TT associated | [PMID 32231051](https://pubmed.ncbi.nlm.nih.gov/32231051/) |
| HTR2C = replicated APD-weight-gain pharmacogenetic association (not akathisia) | [PMID 20135898](https://pubmed.ncbi.nlm.nih.gov/20135898/) |
| ALTO-300 Phase II MDD recruiting; mechanism NOT disclosed in registered record | [NCT05922878](https://clinicaltrials.gov/study/NCT05922878) (record fetched; Alto pages inaccessible) |
| 5-HT2C mRNA state-change **sign**; agomelatine hepatic-monitoring label requirement | **[U] open items** — not verified this session |

## §8. Synthesis-agent handoff notes

1. **02 §4b row "PICK1–GluA2"** — keep Tier-2; rewrite the caveat from "direction of systemic PDZ blockade genuinely unresolved" to the stronger, verified statement: "**verified two-lab opposite framings of PICK1's operative role** (CI-AMPAR inserter, Scheyer/Tseng; AMPAR remover, Briand-lab mPFC) — direction-ambiguous by published evidence, barred from Tier-1 until the Kruyer 4-arm CI-coupling readout adjudicates which framing holds in the haloperidol substrate." Add: no independent-lab replication of the systemic effect; DolorestBio single-network translational line; male-only primary study; 0.3-inactive/3.0-active threshold dosing.
2. **02 §4b row "5-HT2C"** — correct "in two labs" to per-endpoint shape (acute two labs; chronic single lab). Upgrade the F3 caveat from "theoretical tardive wrong-way (DA disinhibition)" to "constitutive DA-disinhibition pull + adjacent-state demonstration (SB242084 enhances cocaine-conditioned hyperactivity expression, PMID 16146672); tardive-state undemonstrated." Add the clinical-landscape facts: lorcaserin agonist withdrawn 2020; only advancing 2C program = agonist (bexicaserin); LY03017 dual 2A-inverse-agonist/2C-antagonist = nearest clinical chemistry (2A arm = T1-1-compatible; developer claims ventral-DA reduction); agomelatine = approved 2C-arm exposure with two akathisia-induction case reports + the 10-case mirtazapine MD ledger.
3. **New cross-program note:** Luye's **LY03020 = TAAR1/5-HT2CR dual** (stated in the same press releases [V]) — flag to the TAAR1 row (02 §4a) as a clinical-grade TAAR1-arm chemistry with a 2C-antagonist arm; also LY03015 = VMAT2/σ1R (σ1R cross-link to P3c N3). No action required; register for future landscape passes.
4. **Discipline reminders carried forward:** both entries remain outside Tier-1 today — PICK1 by the verified direction-ambiguity rule, 5-HT2C by the unresolved prospective wrong-way axis; both discriminating experiments run the two-induction Gate-0 pattern battery with normal-state sparing; sex-stratified analysis is mandatory for the PICK1 arm (verified reversals) and advisable for 5-HT2C (HTR2C X-linked — population sex asymmetry [P: HTR2C is X-linked; P1b convention]). No Tier-1 seat is claimed by either entry; both verdicts are "gate-defined Tier-2 with the named kills above."

*Agent-Model: z-ai/glm-5.3-flash · Handoff: task N3 (PICK1–GluA2 + 5-HT2C state-split drill → cards/N3-pick1-5ht2c-card.md) — file write only, no commit.*
