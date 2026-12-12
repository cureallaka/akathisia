# G4 — Gate Protocol Card: Tier-1C #4 D2R–GluN2B interface — the haloperidol-state gate study

**Task:** G4 (sprint 2) · Program akatargets · Gate for **T1-4** of `02-hierarchy-v1.md` (ladder experiment #3, P2b §4).
**Inputs:** `02-hierarchy-v1.md` (§3 T1-4, §7 #3), `00-context-and-brief.md` (F1–F4), `cards/P2b-card.md`, `cards/P2g-card.md` (Gate-0, kill grammar), Gong 2026 / Andrianarivelo 2021 / Li 2023 full methods, patent family WO2023082805A1.
**Discipline markers:** single-mechanism-first; subtype × region × direction annotation; direction-ambiguous entries barred from Tier-1 (a failed direction call here = demotion, not annotation-as-promotion). Every NEW claim marked **[V]** and registered in §10; program-carried facts cited to their registered PMIDs without re-verification, except where a load-bearing dosing/model fact was spot-checked (§10).

---

## 0. What this gate decides

T1-4 is capped by exactly one F2 gap: **the D2R–GluN2B interface has never been measured under antipsychotic exposure** (P2b §1 "the hole"; v1 §8.7). This protocol produces the three coupled readouts that resolve the gap — (i) interface state-change, (ii) input-resolved functional state-change, (iii) causal behavior with a trade-off battery — and executes the two pre-written kill conditions of v1 (§3 T1-4; P2b §4). Outcomes feed F2 (state evidence) and F3 (trade-off) directly; F1/F4 are already settled at tool level (steric interface competition; canonical-D2- and NMDAR-sparing verified in Andrianarivelo 2021 Fig 4 and Gong 2026 Figs 1–3).

**Gate-0 dependency.** The behavioral arm (§5–§6) requires the Teicher activation-without-ambulation validation of the haloperidol-DSP rodent (P2g §4.0) before formal scoring; the PLA arm (§2) and the ephys arm (§3) are Gate-0-independent and run in parallel.

---

## 1. Study architecture (cohorts)

| Cohort | Species/line | States | Readout | n |
|---|---|---|---|---|
| C1 PLA | Mouse — A2a-Cre; AAV-DIO-eGFP into NAc (D2-MSN tag) | vehicle / acute / d14 / d14+w7 | D2R–GluN2B PLA in mvNAc D2-MSNs | 12/state (6M/6F) |
| C2 ephys | Mouse — Drd2^loxp/loxp; D1-tdTomato + mThal or mPFC input opto-tagging | vehicle / acute / d14 / d14+w7 | DA modulation of optically evoked mThal vs mPFC NMDA EPSCs in mvNAc D2-MSNs | 8 mice/state × ~4–6 cells |
| C3 behavior | Rat — haloperidol-DSP induction (Oda 2017 regimen) | d14 exposed + d14+w7 | AIW pattern primary; trade-off battery; rechallenge AIMs | 14–16/arm (§6) |
| C4 viral | Mouse — AAV-D2IL3 arm (mvNAc) | vehicle / d14 / d14+w7 (dox-timing sub-arms) | molecular verification → behavior subset | 12/arm/sub-arm |

**Species correction carried into G4 (explicit):** the P2b §4 spec applied Oda's **rat** mini-pump dose to a **mouse** model. G4 fixes this by (a) running the Oda 0.75 mg/kg/day × 14-d mini-pump in the **rat** behavioral cohort [V: Oda 2017 abstract states 0.75 mg/kg/day, 14 d, mini-pump], and (b) establishing the mouse exposure regimen for C1/C2/C4 in a dose-finding pilot (§2.1) with D2-occupancy verification, because no chronic mouse haloperidol dose was verifiable in accessible sources (§10, design item D-2). Mini-pump = 14-day osmotic pump class; withdrawal = +7 d off-drug.

---

## 2. Arm 1 — D2R–GluN2B PLA density in mvNAc D2-MSNs across states

### 2.1 Induction pilot (mice, n=6/condition)
Acute state = haloperidol 0.3 mg/kg s.c. (program spec, P2b §4) verified by catalepsy-bar positive response; chronic state = dose-finding for mini-pump with **D2-occupancy verification** (ex vivo striatal binding displacement or in-vivo quinpirole/challenge response as occupancy surrogate) and brain exposure matched to the rat regimen's intent; withdrawal d7 confirmed by D2 supersensitivity probe. Pilot kill-switch: if mouse D2 occupancy at the chosen dose is <60% of rat-equivalent intent, the PLA/ephys arms run in rats with the published antibody/PLA chain re-validated in rat tissue before proceeding.

### 2.2 PLA method (published chain, all elements [V] from Andrianarivelo 2021 full methods)
- **Assay:** Duolink bright-field PLA on 30-µm free-floating sections; anti-rat PLA plus/minus probes made with the PLA Probemaker Kit + goat anti-rat IgG (one primary is a rat monoclonal in the published chain). **Reagent-validation gates (in lieu of unverifiable catalog numbers — §10 D-3):** (i) single-primary omission produces no puncta; (ii) puncta absent in D2R-deficient control tissue (Drd2^loxp/loxp unrescued, or D2R-KO per the Trifilieff 2011 lineage this PLA derives from); (iii) puncta absent in Grin2b-deficient control tissue; (iv) puncta reduced ≥30% by AAV-D2IL3 expression in transduced D2-MSNs (Andrianarivelo Fig 1I effect direction, pre-registered threshold).
- **Quantification (published parameters):** 63× objective, z-step 0.2 µm; ICY spot detector (scale 3:65; size 6–30 px); ≥6 random fields per structure per mouse; mouse = unit of analysis; min 4 mice/condition [V]. Bright-field (brown) and fluorescent variants both permitted; fixation/antigen-retraction parameters fixed across all four states in one batch to prevent batch confound.
- **Cell-type gating:** mvNAc = medial portion of ventral NAc; D2-MSNs = eGFP+ (A2a-Cre tag). Report **absolute puncta density per D2-MSN** AND **D2R-immunostain-normalized density** AND **GluN2B-immunostain-normalized density** — mandated because two verified facts make raw density ambiguous: human psychostimulant-use-disorder tissue shows D2R protein ↓ with heteromer *proportion* ↑ [V: Andrianarivelo human PLA], and chronic haloperidol reduces striatal NR2B expression in non-DSP rats [V: Oda 2017]. A density change that is fully explained by component-protein change is annotated as "component-driven," not as interface-state change.
- **Sensitivity arm:** the eticlopride datum [V: D2 antagonist 0.5 mg/kg i.p. blocked cocaine-evoked D2R–NMDAR heteromerization, Andrianarivelo Fig 2E] makes the *acute* state's direction genuinely uncertain (antagonist prevented heteromer formation in the cocaine paradigm, yet chronic blockade + supersensitivity is a different state); acute-state direction is therefore pre-registered as exploratory and never supports promotion alone.

### 2.3 Outcome matrix (pre-registered)
| Result (d14 exposed vs vehicle) | Interpretation |
|---|---|
| ↑ and not component-driven | State-recruited interface → proceed to Arms 2–4 with primary hypothesis "exposure-gains." |
| ↓ | State-suppressed interface → proceed; hypothesis flips to "disruption-as-restoration is wrong-direction; test whether the *decrease* itself tracks phenotype severity." |
| unchanged at d14 but changed at w7 | Persistence-state mechanism only → subtype annotation = withdrawal-limited; proceed with w7-only hypothesis. |
| unchanged at all states | Feeds kill condition K-1 (§7) jointly with Arm 2 null. |

---

## 3. Arm 2 — Input-specificity requirement: mThal vs mPFC inputs, DA modulation of NMDA EPSCs per state

All parameters below are the published Gong 2026 chain [V], carried as the execution spec.

### 3.1 Optogenetic input identification (mandatory — this is the input-specificity requirement)
- **Mice:** Drd2^loxp/loxp; D1-tdTomato^+/−. Inject AAV.mCherry-Cre + AAV-DIO-ChR2(H134R)-mCherry (Addgene 20297-AAV5) into **mThal** (midline/medial thalamus: PVT + mediodorsal; coordinates AP −1.2, ML ±0.4, DV −3.4 from bregma) or **mPFC** (PrL/IfL; AP +2.1, ML ±0.4, DV −1.5) — separate cohorts per input; 3–6 weeks expression.
- **Why this prep:** Cre in the presynaptic population knocks out presynaptic D2R in the tagged input, removing the presynaptic-D2R confound — verified: dopamine has no effect on evoked AMPA EPSC amplitude or paired-pulse ratio in this preparation [V: Gong 2026 fig. S3 statement in text]. D2-MSNs are identified as **tdTomato−** putative D2-MSNs; cross-identify in a subset with A2a-Cre;DIO-eGFP.
- **Recordings:** mvNAc D2-MSNs (medial ventral position verified in fixed tissue post-hoc); Mg²⁺-free aCSF + picrotoxin 100 µM + NBQX 100 µM + DhβE 1 µM + AM251 3 µM; **3-ms blue-light flash**, EPSCs every 30 s, holding −70 mV; **dopamine 100 µM or quinpirole 1 µM bath, 5 min**; modulation = % change of the average of 3–5 consecutive responses.
- **Mechanism-validity controls per state:** ifenprodil 3 µM occlusion test (confirm GluN2B dependence of the evoked EPSC); TBOA 20 µM (+ glycine 10 µM) spillover-rescue test on mPFC inputs (the published dissociation: mPFC modulation appears only under enhanced spillover [V]).

### 3.2 Per-state questions (primary contrasts)
For each of vehicle / acute / d14 / d14+w7: (i) magnitude of DA (and quinpirole) inhibition of **mThal** NMDA EPSCs; (ii) absence/presence of modulation at **mPFC** inputs (specificity preserved or collapsed — specificity collapse under exposure is itself a state finding that bears on the akathisia core/shell-mismatch model); (iii) occlusion-by-ifenprodil retained.
**Published state-change precedent for the design:** chronic elevated dopamine tone (cocaine 20 mg/kg i.p. ×7 d) shifted the DA-inhibition dose-response **upward without EC50 change** [V: Gong 2026 Fig 4A,B] — i.e., the assay detects efficacy shifts, not just potency shifts; pre-register efficacy (max % inhibition) as the primary parameter.

### 3.3 Interface-occlusion control
In a vehicle-state subset, AAV9.DIO.EF1a.RFP.P2A.D2IL3 (T225–A234; §5) expression must abolish DA modulation of mThal EPSCs while sparing D2-GIRK IPSCs and the AMPA/NMDA ratio [V: Gong 2026 Figs 3A–D] — this validates that any per-state change in modulation is interface-mediated.

---

## 4. Arm 3 — TAT-D2-KT: construct identity, dosing, PK, and the behavioral battery

### 4.1 Construct identity and the mapping caveat [V]
- **TAT-D2-KT = TAT(YGRKKRRQRRR)-fused D2R-IL3 K211–T225, sequence KIYIVLRRRRKRVNT** [V: WO2023082805A1 SEQ ID NO:1 + TAT SEQ ID NO:6; granted family member JP7756968B2]. The patent explicitly records that K211–T225 **does not contain** the canonical Liu-2006 motif T225–A234 (TKRSSRAFRA) and nevertheless reduces the D2R–NR2B interaction [V: JP7756968B2 text] — a mapping caveat that makes the systemic peptide and the viral minigene (T225–A234, §5) *partially independent* disruptors of overlapping interface determinants. Consequence for the gate: a behavioral effect must be counted as interface-causal **only if both arms converge** (§7 convergence rule); TAT-D2-KT alone cannot carry promotion.
- Li 2023 (PMID 37939993) confirms the tool in morphine CPP/BS mice: complex ↑, ERK impairment, disruption ↓ addictive-like behavior with ERK normalization (program-carried; abstract re-confirmed [V]).

### 4.2 Dosing and PK (no published PK exists — P2b §2; the protocol therefore measures it)
- **Dose bridge:** Li 2023's exact dose was not retrievable from accessible full text (§10 D-1). Start from the same lab's published i.p. convention for a TAT-fused IL3 peptide: **3 nmol/g i.p., 100 µL/10 g** [V: CN114767832A Example 5/6 for TAT-D2R-KL], dissolved in 0.9% saline [V-lite: SIAT institutional repository methods snippet].
- **PK arm (mandatory, pre-behavior):** labeled TAT-D2-KT (N-terminal biotin or stable-isotope) LC-MS/MS/ELISA; plasma + brain + NAc micropunch at 0.25/1/4/8/24 h after 3 nmol/g i.p.; Cmax, t½, brain:plasma ratio, dose-linearity at 1×/3×/10×. **Dosing schedule rule:** the behavioral arm's frequency is set so that trough NAc concentration ≥ the concentration that produced ≥30% PLA puncta reduction in the PD arm; if that requires ≥TID dosing or exceeds tolerability, escalate to an osmotic-pump peptide formulation rather than abandoning the arm (pre-registered).
- **PD arm (mandatory, pre-behavior):** single-dose time-course of PLA puncta reduction in NAc D2-MSNs at 1/4/8/24 h; plus D2-GIRK IPSC and AMPA/NMDA-ratio preservation ex vivo at peak brain exposure (the tool-chain's canonical-sparing endpoints [V]).

### 4.3 Behavioral battery (rat, haloperidol-DSP induction)
- **Induction:** haloperidol 0.75 mg/kg/day × 14 d mini-pump [V: Oda 2017]; exposure-phase and withdrawal-phase treatment timing both tested (treatment during d10–14 of exposure; and during w1–7 after pump removal).
- **Primary endpoint — Teicher AIW pattern** (activation WITHOUT ambulation; Teicher 1995, program-verified): infrared actometry ≥10 Hz (~0.04 mm resolution) after 72-h habituation; metrics: time immobile ↓, position changes ↑, temporal scaling exponent ↑ (activation) with total distance NOT ↑, forward:reversal ratio NOT ↑, spatial scaling exponent NOT ↓ (ambulation-free). Composite AIW score pre-registered before unblinding. Controls: fluoxetine positive, amphetamine negative (both program-verified in P2g §4.0). **Gate-0 flag applies.**
- **Trade-off battery (co-primary, all F3 killers):**
  1. **Catalepsy bar test** (parameters pre-registered; haloperidol-state relevant since CP-101,606 and ifenprodil attenuate haloperidol catalepsy and Fos including NAc shell [V: Yanahashi 2004], with BD-1407/prazosin as negative controls in that literature).
  2. **Open field** (basal locomotion; published precedent that the tool-chain spares OF — TAT-D2R-KL did not change OF total distance [V: CN114767832A Fig 12]).
  3. **Accelerating rotarod** (motor coordination; precedents: rotarod co-screening in the AIM-scale validation literature [V: Dekundy 2007]; accelerating rotarod in the Gong behavior battery [V]).
  4. **Progressive ratio** (effort/motivation breakpoint; Hodos 1961 origin [V: PMID 13714876]) — the program's designated effort-collapse detector.
  5. **Rechallenge AIMs after washout:** 7-d washout → haloperidol rechallenge → AIMs scored on the Cenci rating scale (axial/limb/orolingual; Cenci & Lundblad 2007 protocol [V: PMID 18428668]; scale validation with rotarod co-testing [V: Dekundy 2007]; original scale description Cenci, Lee & Björklund 1998 [V: PMID 16325000 attribution]) **+ ΔFosB+ D2-MSN count in mvNAc post-rechallenge** — this targets the named supersensitivity-flip risk (interface disruption during abstinence increased ΔFosB+ D2-MSNs after cocaine challenge; program-carried from Andrianarivelo 2021 via P2b §5 F3).
- **Vehicle/scrambled arms:** TAT-scrambled peptide control; vehicle; and a normal-sparing sub-cohort (naïve rats, identical dosing, full battery) — required for the F3 "sparing" half of the advancing condition.

---

## 5. Arm 4 — AAV-D2IL3 minigene (the alternative, mechanism-anchored disruptor)

- **Constructs [V]:** AAV9.DIO.EF1a.RFP.P2A.D2IL3 (T225–A234 = TKRSSRAFRA) vs AAV9.DIO.EF1a.RFP.P2A.scramble (KFARRTSASR), both validated for canonical-D2-sparing (GIRK D2-IPSCs, AMPA/NMDA ratio unchanged) in Gong 2026; dox-inducible version AAV-Tet-On-D2R-IL3 per Andrianarivelo 2021 (0.7 µL/hemisphere @ 5×10¹³ vg/mL; induction 9TB-dox 10 mg/kg i.p. ×4 d, maintenance dox HCl 2 mg/mL + 9TB-dox 80 µg/mL + 1% sucrose in drinking water) for temporal control.
- **Targeting:** mvNAc coordinates AP +1.54, ML ±0.5, DV −4.5, 250 nl [V: Gong 2026 behavioral-injection coordinates]; D2-MSN restriction by A2a-Cre or PPE-Cre; post-hoc spread verification mandatory (mvNAc-only, no dorsal-striatum spill — region annotation discipline).
- **Dox-timing sub-arms (pre-registered):** (a) disrupt during exposure only; (b) disrupt during withdrawal only. The timing contrast separates "exposure-state mechanism" from "persistence-state mechanism" and maps directly onto the subtype-by-region-by-direction annotation.
- **Molecular verification BEFORE behavior (prevents false-negative kills):** PLA reduction ≥30% in transduced D2-MSNs + GIRK D2-IPSC preservation + AMPA/NMDA ratio intact; failure of any → arm blocked and re-engineered, not scored as a null.

---

## 6. Power and statistics

- **PLA (C1):** primary contrast vehicle vs d14 on D2R-normalized puncta density; detectable standardized effect d = 1.2 (two-sample, α = 0.05 two-sided, power 0.8) → **n = 12 mice/state** (15.7/d²); four states × 12 = 48 mice; sexes balanced 6/6, sex × state interaction declared exploratory (unpowered); 6 sections/mouse averaged before testing (mouse = unit); hierarchical (cells nested) sensitivity model.
- **Ephys (C2):** mouse-level mean of cell values as the unit; n = 8 mice/state detects d ≈ 1.4; cells-per-mouse inflation handled by mixed model with random mouse intercept; DA and quinpirole within-cell paired contrasts (Wilcoxon signed-rank as published [V]); input (mThal vs mPFC) × state two-way design.
- **Behavior (C3):** primary AIW composite between TAT-D2-KT and scrambled-TAT under exposure + withdrawal; assuming d = 1.0 → n ≈ 16/arm (two-sided 0.05, 0.8; RM-ANOVA benefit → n = 14 acceptable); arms: TAT-D2-KT, TAT-scrambled, vehicle × {exposure-timing, withdrawal-timing}; normal-sparing cohort n = 10/arm. AAV arm mirrors this with D2IL3 vs scrambled. Interim re-estimate allowed after pilot at fixed information fraction (α-spending).
- **Multiplicity:** one primary endpoint per arm (PLA normalized density; mThal EPSC efficacy; AIW composite); all else secondary/exploratory; FWER controlled per arm; kill conditions evaluated on pre-specified joint rules (§7), not on multiplicity-adjusted secondary p-values.

---

## 7. Kill / advance conditions (from v1; verbatim core preserved)

**K-1 (normal-state-only kill, F2):** PLA unchanged across all haloperidol states **AND** dopamine's modulation of thalamic NMDA EPSCs unchanged → the complex is a normal-state (aversive-learning) mechanism, not an antipsychotic-state mechanism → **target dies for this disorder**; demote from Tier-1C to Tier-2 "normal-state-only" annotation (P2b §4a language preserved). Joint rule: either arm alone changing does NOT trigger K-1 — the two must be jointly null, and a single-arm change forces re-run of the other arm before any verdict.

**K-2 (F3 kill):** disruption reduces AIW **only** alongside hypolocomotion / catalepsy increase / progressive-ratio collapse, **or** drives rechallenge dyskinesia (AIMs elevation or mvNAc ΔFosB+ D2-MSN expansion after rechallenge) → F3 kill; demote to blacklist-adjacent Tier-2 with the trade-off named.

**A (advance):** interface increases during exposure (not component-driven) + disruption (either arm) reduces AIW-without-ambulation while sparing open field, rotarod, catalepsy score and progressive-ratio performance, with no rechallenge dyskinesia and convergence of TAT-D2-KT and AAV-D2IL3 → **T1-4 promoted from conditional to clean Tier-1**; the interface becomes the first generator-axis entry with exposure-state selectivity measured in the actual drug state.

**S (subtype-split):** opposite directions across states (e.g., exposure ↑ / withdrawal ↓) → no promotion and no kill; entry re-annotated as subtype-limited and stays below Tier-1 until a single-state-dominant mechanism is demonstrated. Direction-ambiguity is not resolved by averaging.

**Convergence rule (new, forced by the KT/motif mapping caveat §4.1):** causal attribution requires that TAT-D2-KT and AAV-D2IL3 produce concordant behavioral effects; a single-arm effect is recorded as suggestive only, because the two constructs disrupt overlapping-but-nonidentical interface determinants.

---

## 8. Filter linkage (what each arm means for F2/F3)

- **F2:** Arm 1 + Arm 2 are the state measurements the whole entry waits on (v1 §8.7 zero). PLA normalization (§2.2) prevents the two known confounds (D2R↓-yet-heteromer↑ in human PSD tissue; NR2B↓ under chronic haloperidol). The PLA≠structural-heteromer caveat is carried unchanged from P2b; the ephys occlusion control (§3.3) is the functional hedge.
- **F3:** the battery is the trade-off detector: aversive-learning load-bearing (Gong: mvNAc interface necessary for avoidance) means disruption could blunt aversive salience — the shuttle-box/avoidance analog is included as a *secondary* readout in C3 to quantify, not assume, this cost; the rechallenge AIMs + ΔFosB arm quantifies the supersensitivity-flip risk.
- **F1/F4:** unchanged from P2b (PASS tool-level; steric interface competition; the only drug-level surface remains blacklisted global-GluN2B class #23 — no systemic CP-101,606-class arm in this protocol by design).

---

## 9. Corrections and caveats carried into the record

1. **Species-dose correction:** P2b §4 placed Oda's rat dose on mice; G4 replaces it with the dual-species architecture (§1) + mouse dose-finding pilot with occupancy verification.
2. **Construct-mapping caveat:** TAT-D2-KT (K211–T225) ≠ the T225–A234 motif of the viral minigene, per the patent's own statement; convergence rule (§7) added accordingly.
3. **Acute-state direction uncertainty:** the eticlopride block of cocaine-evoked heteromerization [V] makes the acute PLA direction non-forecastable; pre-registered exploratory.
4. **Li 2023 dose unverified in open sources** → dose-bridge pilot + mandatory PK/PD arms instead of an asserted dose.
5. **PLA ≠ structural heteromer; PLA proximity ≠ stoichiometry** — carried unchanged; PLA is treated as a proximity state-marker, not an interface structure claim.

---

## 10. Verification register — NEW claims introduced by this card **[V]**

| # | Claim | Source checked |
|---|---|---|
| V1 | Gong 2026 = Sci Adv 12(30):eaee6579, PMID 42490424; minigene T225–A234; D2R(Δ225–234); ~150-ms DA-before-NMDA maximal inhibition; DA 100 µM / quinpirole 1 µM inhibit NMDA currents; ifenprodil 3 µM occludes; input specificity mThal vs mPFC; TBOA 20 µM rescues mPFC modulation; LTP constrained; mvNAc aversive-learning necessity | PubMed efetch abstract + Ovid full-text mirror (methods/results) |
| V2 | Opto identification method: Drd2^loxp/loxp; D1-tdTomato; AAV.Cre + AAV-DIO-ChR2 into mThal (PVT+MD; AP −1.2, ML ±0.4, DV −3.4) and mPFC (AP +2.1, ML ±0.4, DV −1.5); presynaptic D2R KO removes presynaptic effect (no effect on AMPA EPSC/PPR); tdTomato− = D2-MSNs | Ovid full-text mirror (Gong 2026 Methods) |
| V3 | Slice conditions: Mg²⁺-free aCSF + picrotoxin 100 µM + NBQX 100 µM + DhβE 1 µM + AM251 3 µM; 3-ms blue flash; EPSCs every 30 s; −70 mV; DA/quinpirole 5-min bath; % change of 3–5-response average; glycine 10 µM with TBOA; NMDA iontophoresis 200 mM | Ovid full-text mirror |
| V4 | Chronic cocaine 20 mg/kg i.p. ×7 d shifted DA-inhibition dose-response upward without EC50 change | Ovid full-text mirror (Fig 4A,B text) |
| V5 | Andrianarivelo 2021 PLA chain: Duolink bright-field; anti-rat Probemaker probes + goat anti-rat IgG; ICY spot detector (scale 3:65, size 6–30); ≥6 fields/structure/mouse; 4 mice/condition; 63×, z 0.2 µm; human 6-µm paraffin, citrate pH-6 retrieval, 25 ROIs 500×500 µm, Find Maxima prominence >40 | Ovid full-text mirror (Methods) |
| V6 | AAV-Tet-On-D2R-IL3 encodes 225-TKRSSRAFRA-234; scrambled = KFARRTSASR; 0.7 µL/hemisphere @ 5×10¹³ vg/mL; 9TB-dox 10 mg/kg i.p. ×4 d then drinking water dox 2 mg/mL + 9TB-dox 80 µg/mL + 1% sucrose | Ovid full-text mirror (Methods) |
| V7 | Eticlopride 0.5 mg/kg i.p. 30 min pre-challenge blocked cocaine-evoked D2R–NMDAR heteromerization (SCH23390 0.25 mg/kg likewise for D1) | Ovid full-text mirror (Fig 2E) |
| V8 | D2R–NMDAR heteromerization sustained in NAc core after 7-d abstinence (+15 ± 3.5% vs saline); D2R protein ↓ but heteromer proportion ↑ in human PSD NAc | Ovid full-text mirror (Results + human section) |
| V9 | TAT-D2-KT polypeptide = SEQ ID NO:1 KIYIVLRRRRKRVNT + TAT YGRKKRRQRRR; explicitly stated to LACK the TKRSSRAFRA motif yet reduce D2R–NR2B; D2R/NR2B co-IP increased in morphine-CPP/BS mouse hippocampus | Google Patents WO2023082805A1/en; US20240424119A1/en; JP7756968B2/en |
| V10 | Same lab's TAT-fused IL3 peptide i.p. convention: 3 nmol/g, 100 µL/10 g; no effect on open-field total distance (motor sparing precedent) | Google Patents CN114767832A/en (TAT-D2R-KL, D2R–5-HT2CR interface) |
| V11 | Oda 2017 regimen confirmed: haloperidol 0.75 mg/kg/day × 14 d mini-pump (rats); DSP vs non-DSP split by locomotion; striatal NR2B2B expression ↓ in non-DSP rats | PubMed efetch PMID 28744562 (abstract) |
| V12 | Yanahashi 2004: haloperidol 1 mg/kg (mice); CP-101,606 1 mg/kg and ifenprodil 10 mg/kg attenuate catalepsy + Fos incl. NAc shell; BD-1407 (3 mg/kg) and prazosin (3 mg/kg) negative | PubMed efetch PMID 15140647 (abstract) |
| V13 | Lee & Rajakumar 2003: Ro 25-6981 attenuates haloperidol (and raclopride) c-Fos, strongest in medial striatum | PubMed efetch PMID 14622917 (abstract) |
| V14 | AIMs rating scale: protocol Cenci & Lundblad 2007 (Curr Protoc Neurosci; PMID 18428668); validation with rotarod co-screening Dekundy 2007 (PMID 17306893); scale origin attributed to Cenci, Lee & Björklund 1998 (Monville 2005, PMID 16325000) | PubMed efetch ×3 |
| V15 | Progressive-ratio breakpoint origin: Hodos 1961, Science 134:943–944 | PubMed efetch PMID 13714876 |
| V16 | Core abstracts re-confirmed for Li 2023 (PMID 37939993), Andrianarivelo 2021 (PMID 34669474), Liu 2006 (PMID 17145509), Gong 2026 (PMID 42490424) | PubMed efetch ×4 |

**Design parameters (not claims; set by this protocol):** acute mouse/rat dose-finding and occupancy verification; mini-pump model class; PK sampling grid and label choice; actometry composite weighting; bar-test and PR schedule parameters; behavioral n pending pilot re-estimate; antibody catalog numbers (replaced by §2.2 validation gates, because Andrianarivelo's antibody Table 1 was not retrievable in accessible sources).

---

*Agent-Model: z-ai/glm-5.3-flash · Handoff: task G4 (gate protocol → cards/G4-d2glun2b-protocol.md) — file write only, no commit.*
