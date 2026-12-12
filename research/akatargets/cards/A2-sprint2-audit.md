# A2 — SPRINT-2 AUDIT (adjudication of V1, V2, G1–G5, N1–N3 + 02-hierarchy-v1)

**Task A2 · sprint 2 · akatargets · 2026-11-28 · Auditor: z-ai/glm-5.3-flash (DSH subagent).**
**Inputs read in full:** `02-hierarchy-v1.md`, `00-context-and-brief.md`, and all ten sprint-2 cards (`V1-pimavanserin-verification`, `V2-ox1r-verification`, `G1`–`G5`, `N1`, `N2-gpr143-sigma1r`, `N3-pick1-5ht2c`). Program cards (P1a–P3c, 01/03) consulted for cross-reference as needed.
**Method:** adjudication, not re-verification of everything. Every load-bearing claim I rely on for a verdict was independently spot-verified this session by the auditor (register in §8) against Europe PMC REST records and primary web sources: the 2004 ACADIA press release, Meltzer 2012 (PMID 22954754), Rasmussen 2007 ×2 (PMIDs 17660489, 17063151), Fadel 2002 (PMID 12151553), Liu & Cunningham 2006 (PMID 16146672), Barnes 1989 (PMID 2574607), both agomelatine-akathisia case reports (PMIDs 25317372, 22290205), and the DTG regime-paradox paper (PMID 40383457). All verified verbatim as cited. Discipline carried: F1–F4, single-mechanism-first, subtype × region × direction, direction-ambiguous barred from Tier-1.

---

## 0. VERDICTS AT A GLANCE

| # | Question | Verdict |
|---|---|---|
| 1 | Pimavanserin claim survives verification? | **WEAKEN — confirmed.** Tier-1C slot 1 RETAINED with a downgraded anchor; drop-in re-label in §2. Howland 2016 dropped from the evidence chain. |
| 2 | OX1R earns a Tier-1C slot? | **NO.** Tier-2, strongest Tier-2 row (V2/N1 confirmed). Fails Tier-1C structurally: clean status requires ≥3 named gates, not one. |
| 3 | Gate protocols valid as designed? | **All five VALID with named fixes** — 1 power-arithmetic fix (G1), 1 outcome-tree gap (G3), 1 cell-type-tag control gap (G4), 1 species-transfer control gap (G5), plus regimen-harmonization across G3/G4/G5 (§4, §7). No protocol invalid as designed. |
| 4 | New blacklist kills? | **Two new entries** (#40 GPR143 orthosteric-ligand routes; #41 σ1R chronic high-tone regime) + two pre-registered conditional kills (5-HT2C wrong-way probes; PICK1 two-framing adjudication) + one design rule (DORA monotherapy). §5. |
| 5 | Tier-2 promotions/demotions? | **None.** OX1R upgraded-in-place (strongest Tier-2); GPR143/σ1R/PICK1/5-HT2C caveat-columns hardened; mirtazapine-15 re-anchored operationally as G1 arm 2. No Tier-1C demotions. |

---

## 1. ADJUDICATION 1 — the pimavanserin claim: WEAKEN confirmed; the honest re-labeling of Tier-1C slot 1

### 1a. Verification outcome

V1's verdict (**WEAKEN — re-label; slot survives with downgraded anchor**) is **confirmed by independent spot-check**. The two data points behind the old claim verify exactly as V1 registered them:

- **2004 haloperidol challenge:** the ACADIA press release (Sep 15, 2004, fetched verbatim this session) states: 18 healthy volunteers in Sweden; single 7.5 mg haloperidol; 11 of 18 developed measurable akathisia; single ACP-103 100 mg dose; "reduced akathisia symptoms in most subjects" and "four of the subjects had complete disappearance of haloperidol-induced akathisia as measured on the Barnes Subjective-Distress Rating Scale"; prolactin −33% (p<0.001, paired t-test). No between-group akathisia statistic appears anywhere in the release — descriptive only. The "Phase II program" framing is ACADIA's own sentence ("the first of a series of studies in our Phase II program") — a developer label, not a trial-phase classification. Publication = conference abstract only (ASCPT 2005, DOI 10.1016/j.clpt.2005.01.004).
- **Meltzer 2012 (PMID 22954754):** abstract verifies verbatim: "HAL2PBO and HAL2PIM were not significantly different from each other in efficacy but HAL2PIM had less EPS at end point." The title itself says haloperidol efficacy was **not** enhanced. The specific BARS p=0.052 / SAS p=0.07 figures are full-text details (not in the abstract) — abstract-consistent in direction, non-significant as claimed. 20 mg/day, not 34 mg.
- **Abbas & Roth 2008** = developer-affiliated review (Roth's lab originated ACP-103 pharmacology with ACADIA); **Howland 2016** = "may have potential" — prospective speculation, correctly dropped.

### 1b. The honest re-label of Tier-1C slot 1 (drop-in text for 02 §3-T1-1, 03 §D-3, P1b row 24, P2e §2/§5)

> **Evidence-distance line (replaces "the only clean single-mechanism datum is one unreplicated phase-II haloperidol-challenge signal"):** There is currently **no positive controlled akathisia-efficacy datum for pimavanserin — or any 5-HT2A-selective agent — in patients.** The akathisia-specific pimavanserin record is: (i) a single-dose haloperidol challenge in **18 healthy volunteers** (11 akathisia-developers), akathisia measured on the Barnes subjective-distress scale, reported **descriptively only** (2004 company press release + 2005 ASCPT conference abstract; never a full peer-reviewed paper; no between-group statistic); and (ii) **non-significant** BARS/SAS trends (p=0.052/0.07, full text) in a 423-patient adjunctive phase-2 (Meltzer 2012) in which the haloperidol arms showed **no efficacy enhancement**. Abbas & Roth 2008 is a developer-affiliated review characterizing company communications; Howland 2016 is prospective speculation and is removed from the evidence chain. What pimavanserin itself contributes is verified mechanism (label inverse agonist/antagonist, no D2 affinity — F1 premise holds), PET occupancy, PK, and QTc/safety facts — not akathisia efficacy.

### 1c. Tier status and ranking

- **T1-1 RETAINED as Tier-1C #1.** Reasons: (a) Tier-1C is defined as *one named gate from clean status with F1/F3/F4 passing* — F1 (verified label Ki table: no D2/muscarinic/H1/adrenergic affinity), F3 (anti-EPS direction; PDP motor-neutral precedent verified), and F4 (orthosteric; PET occupancy verified) all still pass; the deepened F2 flag does not change class (still "confounded/non-replicated", now with correct specificity). (b) Demoting it would leave the tier with zero human-pharmacology entries, contradicting the tier's function as the program's clinical anchor. (c) The class-level drug evidence (NMA −1.07, trazodone −0.84, cyproheptadine RCT, mirtazapine-15, clozapine experiment-of-nature) is untouched by V1 — the axis's *same-disorder* human record is polyvalent-carried, which was already the program's stated reading; V1 removed the false clean-agent component, not the class component.
- **Ranking effect:** evidence strength ↓, gate decisiveness ↑ (the G1 RCT is now unambiguously the **first controlled akathisia test of the axis**, not a replication). Net rank unchanged at slot 1.
- **Consequential sharpening:** kill-3 in G1 (acute-only benefit) now carries more weight, because P1b row 7's "direction conserved" anchor was evidentiary-shape-based (drug-level across populations). If the only human anchors are polyvalent drugs and the clean agent turns out acute-only, the shape-escape is empirically broken and the row re-enters adjudication — G1 §9 already pre-registers this. Confirmed as correct.
- **G1 §13.8 registry scan stands:** no dedicated pimavanserin akathisia-efficacy RCT is registered anywhere.

---

## 2. ADJUDICATION 2 — the OX1R nomination: NO Tier-1C slot; strongest Tier-2 row

### 2a. What verified

Rasmussen 2007a (PMID 17660489) and 2007b (PMID 17063151) verify verbatim from the records: block of HAL 1 / RIS 2 / OLZ 10 mg/kg catalepsy (SB-334867 0.01–10 mg/kg i.p.); reversal of established catalepsy; full canonical-D2 sparing (hypolocomotion HAL 0.1/RIS 0.3; DOPAC; prolactin); alone inert; all-Lilly. The 2007b abstract also verifies the efficacy-conflict datum exactly: SB-334867 alone inert on A9/A10, reverses both the acute HAL/OLZ **increase** and the chronic-21d **decrease** in spontaneously active A9/A10 cells, spares olanzapine's LC activation — and the paper's own conclusion sentence ("may play an important role in the clinical effects of antipsychotic drugs") grounds V2's efficacy-conflict reading in the authors' text, not in auditor invention. Fadel 2002 (PMID 12151553) verifies verbatim: weight-gain-APD-selective lateral LH/PFA orexin Fos; amphetamine medial-not-lateral; clozapine Fos in 75% of cortico-projecting orexin neurons.

**One audit bonus:** V2's "species/strain/catalepsy-scoring unverified" caveat is now partially resolvable without full text — the MeSH records for both Rasmussen papers list **Rats, Sprague-Dawley** (verified this session). Species/strain caveat downgraded; bar-test scoring method remains the only full-text-pending detail.

### 2b. Same-filter comparison against the five Tier-1C incumbents

| Filter | OX1R | vs T1-1 (5-HT2A) | vs T1-2 (α1B) | vs T1-3 (GRK6) | vs T1-4 (D2–GluN2B) | vs T1-5 (nNOS–CAPON) |
|---|---|---|---|---|---|---|
| **F1** | PASS-conditional — the *verified* human class record (3 DORAs ~12 yr, zero EPS/akathisia anywhere greppable; falls HR 0.35) is the second-best F1 on the board | Comparable (T1-1 = label-level Ki cleanliness; OX1R = class-safety record) | Better (T1-2 F1 is by-construction only) | Comparable | Better at tool level, but drug-level surface blacklisted | Comparable |
| **F2** | FLAG — **verified single-lab, zero replication in 19 yr**; anchor tool only ~50× selective (OX1/OX2 attribution of the anchor itself unverified); haloperidol-arm coherence partially repaired (Rojczyk 2015; Chen 2019) | Worse (T1-1 has multi-drug class record) | Comparable (T1-2: zero in-vivo state data) | Comparable (T1-3: correlational state-change only) | **Worse** (T1-4 is quadruple-replicated across 4 labs/3 drug contexts) | Comparable (T1-5 is also single-group — but see F3 row) |
| **F3** | FLAG — the efficacy-preservation trade-off is **unadjudicated and unique to OX1R** (A10 depolarization-block reversal; 0-record corpus for any efficacy test) | Clean (anti-EPS direction) | Flag = normal incentive gain | Flag = efficacy preservation *untested* but not conflict-demonstrated | Flag = aversive-learning load-bearing | Flag = cognition (mitigable by design) |
| **F4** | PASS — orthosteric throughout | PASS | PASS for decoy | PASS | PASS | PASS |
| **Direction-cleanliness (Tier-1 bar)** | **NOT established** — the wrong-way pull (efficacy loss) is a live, unmeasured, mechanism-grounded risk | Established (P1b r7 = N) | Established directionally; state unmeasured | Established directionally | Unresolved in disease state (named F2 cap) | Established (P1b r12 = N) |

### 2c. Why the comparison resolves to NO

The single-lab status alone does not settle it (T1-5 is also single-group and sits in Tier-1C). The decisive differences are three:

1. **Direction-cleanliness.** Tier-1 admits only direction-clean entries. OX1R carries an unadjudicated *opposite-side* risk — antipsychotic-efficacy blunting — which is qualitatively different from every incumbent's F3 flag (T1-5's cognition risk is design-mitigable; OX1R's efficacy risk, if real, disqualifies the add-on in the actual population entirely). An entry whose F3 outcome could be a wrong-way demonstration cannot hold a Tier-1C seat reserved for one-gate-from-clean.
2. **Gate count.** Tier-1C = *one* named gate from clean. OX1R's own cards (V2 §9; N1 §4) correctly require **≥3** gates to reach clean: (i) independent-lab replication of block+reversal, (ii) efficacy-preservation (conditioned avoidance), (iii) OX1-vs-OX2 tool re-attribution (SB-334867 ~50× window), plus the Gate-0 pattern battery. That is a multi-gate distance — the definition excludes it.
3. **Precedent coherence.** σ1R (human correlates on its own axis, single lab) and GPR143 (strongest causal package on the board, one network) were both capped at Tier-2. Promoting OX1R — also single-lab, with an *additional* attribution caveat and efficacy risk — past them would break the hierarchy's own rule.

**Adjudicated verdict:** **Tier-2, strongest Tier-2 row; not Tier-1C-promotable; not killed** (no filter fails outright; every blocker is a gate experiment). The N1 §4 five-arm, dual-tool composite gate (SB-334867 + RTIOX-276 + suvorexant + OX2-decomposition arm, co-primary AIW reversal + conditioned-avoidance preservation, behind Gate-0) is confirmed as the correct pre-registered promotion path, with one strengthening note: the OX2-decomposition arm is **mandatory, not optional** — it is the only arm that can attribute the anchor effect to OX1 pharmacology, and its absence was the condition that created the current unattributed evidence base. V2's and N1's handoff notes for 02-hierarchy-v2 are accepted verbatim (§7 below).

---

## 3. ADJUDICATION 3 — gate-protocol validity: all five valid as designed, with named fixes

**Blanket verdict: no gate protocol is invalid as designed.** Each resolves its Tier-1C F-gap into a pre-registered decision with kill conditions; the G-series also correctly enforces the blacklist (G2's GRK3-RH rescission; G3's genetic-only CP-AMPAR arm are both correct and now binding). The fixes below are pre-registration edits, not redesigns.

### 3a. G1 (pimavanserin RCT) — VALID; 3 fixes

1. **POWER FIX (the one arithmetic error found across the sprint).** The design states co-primaries at "Holm-split α = 0.025 two-sided each" but sizes n to the **unsplit** α=0.05 case. At d=0.5, 80% power: n/arm = 2(z₀.₉₈₇₅+z₀.₈)²/0.25 = 2(2.2414+0.8416)²/0.25 = **76.0 crude → ×0.64 (ANCOVA r=0.6) = 48.7 → ~49/arm evaluable**, i.e. ~57–58 randomized/arm at 15% attrition → **n≈172 randomized**, not 141. At the design's n=141 (≈40 evaluable/arm), power for d=0.5 at α=0.025 is **≈50%** (noncentrality 0.5·√20 = 2.24 vs z=2.24), and ≈61% even at α=0.05 — the "conservative 80%-power scenario" claim holds only for the unsplit α. **Fix (choose one, pre-registered):** (i) raise to n≈172 randomized (57/arm); or (ii) pre-commit a **single primary** (BARS global, α=0.05 two-sided) with the subjective composite as key secondary gated by the sedation battery — the cleanest statistical fix at the current N; or (iii) keep n=141 and pre-register the honest ~50%/61% power under the split (not acceptable as-is — a gate without adequate power cannot kill cleanly).
2. **BARS composite range check.** G1 §5 states the subjective composite as "0–8". Standard published BARS scoring gives subjective awareness 0–3 and subjective distress 0–4 → composite **0–7** (global 0–5; Barnes 1989 verified this session, PMID 2574607 — abstract confirms items + kappa 0.738–0.955; item ranges from the standard published scoring). **Fix:** verify and correct the range at protocol signing (scoring-anchors and the composite's minimum clinically important difference depend on it). Low severity; no validity impact.
3. **Population-restriction disclosure.** The QTc exclusion set ("any concomitant QT-prolonging drug — incl. several antipsychotics") effectively excludes patients on QT-prolonging antipsychotics (ziprasidone-class etc.), skewing the population toward QT-clean drugs. This is legitimate safety practice but must be stated as a named population restriction in the protocol (it interacts with the stratification and with generalization claims).
4. (Feasibility note, not validity) Requiring **BARS global ≥4 at two screening visits** enrolls only marked/severe akathisia — expect slow enrollment; if feasibility fails, the pre-registered fallback is ≥3 with severity-stratified randomization, decided before first-patient-in, never post hoc.

### 3b. G2 (SEA test) — VALID; 3 fixes

1. **Mouse-regimen dose lock.** Part A uses the Kruyer-2021 mouse minipump regimen "2 mg/kg/d ×21 d" as P2a-registered, but like Oda 2015 the indexed abstract likely carries no dose — G5 correctly flags exactly this class of problem as its own L2. **Fix:** same rule for G2 — lock the published Kruyer dose/duration from the source methods at protocol signing; never carry an abstract-sourced dose into dosing.
2. **Promote the muscarinic gate to mandatory for the opto-A2/NTS evocation mode.** A2/NTS→NAcb-shell afferents co-release glutamate/GABA/peptides; an opto-evoked flux therefore contains a possible mGlu-driven PKC component that the α1 gates would correctly exclude from the primary readout but that still inflates the evoked total and can distort mode-level comparisons. The scopolamine gate is listed "optional"; make it mandatory whenever mode 3 runs. (The triple-gated primary endpoint is already protected — this fix is for mode-level attribution hygiene.)
3. **Confirmed ruling:** the §4 GRK3-RH rescission (in-vivo rescue arm removed; ex-vivo probe only) is the correct resolution of the P2a/v1-vs-blacklist-#26 inconsistency and binds the program.

### 3c. G3 (Gate-0 + three-arm rescue + GRK6 mapping) — VALID; 2 fixes

1. **OUTCOME-TREE GAP (substantive).** §1.4 defines PASS (pattern at withdrawal d7 **and** d14), "exposure-only partial pass", and model-kill — but **pattern-present-at-d7-absent-at-d14 falls between outcomes**. A true persistence state that decays by d14 would be mis-scored. **Fix:** add a fourth pre-registered outcome — *withdrawal-brief*: pattern present at d7 only → rescue arms adjudicated at d7 with a persistence-limitation annotation attached to any promotion (Tier-2 ceiling for the layer claim until the pattern is re-demonstrated at a later withdrawal timepoint or in the fluoxetine model).
2. **Regimen pinning (cross-card; see §7).** Gate-0 validates the Oda-2015 exposure (dose itself to be copied from source methods — correctly flagged); G4's behavioral cohort uses Oda-2017 (0.75 mg/kg/d ×14 d). Gate-0 validation must be pinned to the exact induction regimen of each behavioral arm it gates, or all cards adopt one regimen with the others pre-registered as confirmatory variants.
3. Positives confirmed: numeric Gate-0 thresholds (the decisive upgrade over P2g's qualitative pattern); CNO→clozapine avoidance via compound 21 (verified concern); UNC9994 catalog availability correction with a mandatory lot-QC/bias-confirmation gate; the CAR preservation arm already supplies the efficacy analog V2 had to add for OX1R — G3 is the model to copy.

### 3d. G4 (D2–GluN2B haloperidol-state study) — VALID; 2 fixes

1. **CELL-TYPE TAG CONTROL GAP.** C1 tags "D2-MSNs" with **A2a-Cre;AAV-DIO-eGFP in NAc** — the same A2a-promoter specificity weakness in ventral striatum that G3 itself flags for its Arm A (and polices there with Drd1a/Drd2 co-stains). C2 cross-identifies with A2a-Cre in a subset, but C1 (the PLA state-change arm — the F2-deciding arm) mandates no post-hoc D2 verification. **Fix:** add mandatory post-hoc Drd2 verification (RNAscope or IHC co-stain on PLA-sectioned tissue, pre-registered concordance threshold) in C1, or switch C1 to Drd2-Cre directly. Without it, a promoter-mislabel could masquerade as a state-change in the gate's decisive readout.
2. **Regimen transfer (§7).** C3's behavioral induction (Oda-2017, 0.75 mg/kg/d ×14 d) is not the regimen Gate-0 (G3) validates; same fix as §3c-2.
3. Positives confirmed: the species-dose correction (P2b's rat-dose-on-mouse error fixed with dual-species architecture + occupancy-verified mouse pilot); the TAT-D2-KT (K211–T225) ≠ T225–A234 mapping caveat and the resulting **convergence rule** (single-arm behavioral effect = suggestive only) are the correct treatments; component-driven PLA normalization handles the two known confounds (human PSD D2R↓-heteromer↑; chronic-HAL NR2B↓); acute-state direction pre-registered exploratory after the eticlopride finding.

### 3e. G5 (nNOS–CAPON) — VALID; 3 fixes

1. **SPECIES-TRANSFER CONTROL.** The AAV-NOS1AP396-503 dominant-negative is mouse-validated (Candemir 2023) but delivered in rat. A rat null would then be confounded between "target not engaged" (K1) and "construct failed to express/function in rat". **Fix:** add either a mouse-positive-control cohort run in parallel, or a mandatory rat expression-verification step (in-situ NOS1AP396-503 transcript/protein at the chronic endpoint in a sentinel subset) so K1 can only fire on a verified-construct basis.
2. **Same-day motor covariate on CPA conditioning days.** Bar-test catalepsy is scheduled on a separate day; motor impairment *during* conditioning sessions could itself blunt context processing and mimic reduced aversion. **Fix:** challenge-day bar-test/rotarod (or open-field) sampled immediately before each conditioning session, pre-registered as a covariate.
3. **Promotion-scope wording.** A passing gate certifies the **amplifier-affective layer only** (adjunct, never monotherapy for the motor urge — already the entry's stated scope); make the promotion clause say "clean Tier-1 *amplifier-affective add-on*" so the certification cannot be read as an akathisia-generator claim. (The card's §11 already says this; carry it into the promotion condition verbatim.)
4. Positives confirmed: mandatory CTA US-dose validation pilot (the verified haloperidol-CTA dose-boundary negatives, PMIDs 2572001/22212241, make this non-optional and correctly so); ZLc-002 dose-locked to PLA-coupling reduction instead of assumed (no rat PK exists); diurnal sampling; CPA primary over CTA (verified 0.8–1.0 mg/kg anchor); normal-state co-arms scored honestly.

---

## 4. (Cross-cutting) Gate-0 and regimen harmonization — one program-level fix

Three cards use three different haloperidol-exposure regimens: G3 Gate-0/rescue = Oda 2015 (dose TBD from methods, 21-d class); G4 C3 = Oda 2017 (0.75 mg/kg/d ×14 d); G5 = Oda 2015 ×21 d. Gate-0's validation is regimen-specific by construction (exposure windows, withdrawal timing, DRD2-density trajectory all differ between a 14-d and a 21-d exposure). **Program-level fix:** declare Gate-0's validated induction as the *regimen-anchored* standard and require each behavioral arm to either (i) use the Gate-0-validated regimen, or (ii) pre-register a regimen-transfer mini-validation (Gate-0 control gates re-run in that arm's regimen) before behavioral scoring. Without this, a Gate-0 PASS does not license G4's C3.

---

## 5. ADJUDICATION 4 — new blacklist kills

**Two new entries (v2 → v3):**

| # | Target / route | Filter(s) | One-line kill |
|---|---|---|---|
| **40** | **GPR143 orthosteric-ligand routes for the EPS/akathisia axis** (agonist and antagonist directions) | F1+F2 (+wrong-direction agonist) | Only agonist = L-DOPA (wrong direction — activation ↑ D2 surface expression); only drug-like antagonist lead = **pimozide, a D2 neuroleptic — the EPS-causing class** (DCE has no systemic PK; niclosamide/ethacridine non-CNS); operative compartment in ChIs appears **intracellular**, so extracellular orthosterics may never reach the operative site. The GPR143–D2L *target* survives only as an interface-disruptor/genetic route (Tier-2 tool-first, N2 verdict upheld). |
| **41** | **σ1R chronic high-tone agonism** (DTG-style daily high-dose regime) | F3 | Direction wrong **by direct measurement**: daily DTG induces catalepsy by day 21 (PMID 40383457, verified this session; σ1-unadjudicated by the authors' own MD analysis — σ1 + D2). The σ1R *target* stays Tier-2 regime-gated; only the tonic 5-day-class window is the nominated regime; the chronic high-tone regime is killed. |

**Pre-registered conditional kills (fire only on their named probes; do not blacklist today):**
- **5-HT2C antagonism** → moves to the F3-AMBIGUOUS register with a **permanent Tier-1 bar** if N3's wrong-way probes return dirty (sensitized-expression ↑ under amphetamine challenge, or VCM worsening on rechallenge, or conditioned-avoidance efficacy impaired). The constitutive DA-disinhibition pull is now adjacent-state-demonstrated (PMID 16146672, verified: SB242084 0.5–1 mg/kg enhances cocaine-conditioned hyperactivity expression; MK212 suppresses; basal activity unaltered) — one in-state tardive demonstration away from the register.
- **PICK1–GluA2 master-switch row** → the whole insertion-machinery row demotes if the Kruyer 4-arm CI-coupling readout matches **neither** published framing (inserter, Scheyer/Tseng; remover, Briand-lab mPFC) — the master-switch concept itself would be mis-specified at the node.

**Design rules registered (not blacklist entries):** DORA *monotherapy* can never promote the OX1R row (sedation confound by construction — N1 §2a); the OX2-decomposition arm is mandatory in any OX1 gate.

---

## 6. ADJUDICATION 5 — Tier-2 promotions and demotions

**No promotions. No demotions.** Status changes are all caveat-column upgrades:

| Row | Status | Change |
|---|---|---|
| **OX1R antagonism** | Tier-2 → **strongest Tier-2 row** | F1 upgraded (verified human class record: zero EPS/akathisia in labels/FAERS/case literature; falls HR 0.35 vs BZD/Z; RLS motor-symptom PoC positive, actigraphy-null — the honest PH-adjacent picture); F2 sharpened (single-lab verified; **~50×-selectivity attribution caveat on the anchor tool**; haloperidol-arm coherence partially repaired by PMIDs 25888224/30204875); F3 gains the mandatory conditioned-avoidance efficacy arm; F4 stands. Circuit localization upgraded (SNc/SNr/GP OX1R verified in vivo; dorsal-CPu receptor protein present, fibers unmeasured). Distance: P3 + PH-adjacent. |
| **GPR143–D2L interface (ChIs)** | Tier-2 retained | F2 heavier: **new two-lab heterologous direction conflict** (Arai 2024: GPR143 ↑ DRD2 surface expression vs Bueschbell 2021: GPR143 ↓ DRD2/DRD3 activity 57–67%) — un-reconciled, must be adjudicated in ChIs before any pharmacology is trusted; rescue-agent identities abstract-level only; route-level kill registered (#40). Causal package remains the strongest on the board; still one-network. |
| **σ1R tonic agonism** | Tier-2 retained | Regime paradox formalized as the gate structure (acute-null / 5-day-tonic-help / chronic-high-tone-harm — all three regimes now have verified papers); **chronic regime killed (#41)**; clinical-vehicle gap filled (cutamesine Phase 2 completed 2008-09 with **no results posted**; fabomotizole polyvalent σ1+NQO2+MAO-A, jurisdiction-limited; blarcamesine M1-agonist arm = pro-EPS confound; no approved σ1 agonist anywhere); human-correlate caveats sharpened (dystonia correlate is σ-family-wide; LID PET r=0.893 is n=6 and σ2-heavy). |
| **PICK1–GluA2 master-switch** | Tier-2 retained | Caveat hardened from "genuinely unresolved" to **"verified two-lab opposite framings of PICK1's operative role"** (CI-AMPAR inserter vs AMPAR remover) — direction-ambiguous *by published evidence*, barred from Tier-1 until the Kruyer 4-arm CI-coupling readout adjudicates in the haloperidol substrate. Plus: zero independent-lab replication of the systemic effect (DolorestBio inventor-network line); male-only primary study; threshold dosing (0.3 inactive/3.0 active); verified sex-reversals mandate sex-stratified analysis. |
| **5-HT2C antagonism** | Tier-2 retained | Row correction delivered: **acute anti-catalepsy = two labs** (Creed-Carson Toronto + Marchese Cagliari); **chronic VCM = one lab** (Toronto) — 02 §4b's "in two labs" wording must be split per endpoint. F3 upgraded from "theoretical" to **constitutive + adjacent-state-demonstrated** DA-disinhibition (verified datum above); tardive-state undemonstrated. Clinical landscape verified: lorcaserin (2C agonist) withdrawn 2020 — the agonist direction is a confirmed dead-end; only advancing 2C program is an agonist (bexicaserin, epilepsy); **LY03017** (2A-inverse-agonist/2C-antagonist dual, China Phase II ADP) = nearest clinical chemistry, 2A-arm T1-1-compatible, developer claims ventral-DA *reduction* (pulls against pure-2C antagonism's DA direction); **agomelatine** = approved 2C-arm exposure carrying **two verified akathisia-induction case reports** (PMIDs 25317372 monotherapy; 22290205 duloxetine-DDI); mirtazapine MD ledger includes 10 akathisia cases (PMID 33163376). HTR2A/2C/6 polymorphisms NOT associated with haloperidol akathisia (n=229, PMID 32231051) — a small negative genetic datum for the 5-HT axis rows. |
| **Mirtazapine ≤15 mg** | Tier-2 retained | Operationally re-anchored as G1 arm 2 (active comparator); its promotion gate is now executed inside the slot-1 RCT. |
| **TRPV1/AM404 acetaminophen** | Tier-2 unchanged | No sprint-2 action; the P2c four-arm epistasis gate stands. |
| **eCB tone set-point** | Tier-2 unchanged | No sprint-2 action; microdialysis + inverted-U design stands. |

**Tier-1C:** all five slots survive sprint 2. T1-1 with the §1b downgraded anchor; T1-2/T1-3/T1-4/T1-5 unchanged in status, gates now fully specified (G2/G3/G4/G5). No re-ranking.

---

## 7. Drop-in instructions for 02-hierarchy-v2 (consolidated)

1. **§3-T1-1:** replace the evidence-distance line with the §1b re-label; add "first controlled akathisia test of the axis" to the gate sentence; add QTc/population-restriction caveat to the F1 line per §3a-3.
2. **§4b OX1R row:** V2 handoff notes 1–3 + N1 handoff notes 1–3, verbatim, plus this audit's OX2-arm-mandatory note; ladder entry becomes the five-arm dual-tool composite gate.
3. **§4b GPR143 row:** add the Bueschbell-vs-Arai conflict; register the orthosteric-route kill (#40); keep tool/genetic-first framing.
4. **§4b σ1R row:** restate as the regime gate (acute-null/tonic-help/chronic-harm); add #41; add the clinical-vehicle gap; add the BD-1063-reversal attribution arm to its gate.
5. **§4b PICK1 row:** rewrite caveat to the verified two-framing statement; add COI/sex/threshold-dosing notes.
6. **§4b 5-HT2C row:** per-endpoint replication shape; upgraded F3 caveat with the verified adjacent-state demonstration; landscape facts (lorcaserin/bexicaserin/LY03017/agomelatine cases).
7. **§7 ladder:** Gate-0 gains the G3 numeric thresholds and the regimen-pinning rule (§7 above); OX1R composite gate added; G1 power fix (§3a-1) noted against row #5.
8. **§8 limitations:** limitation 6 gains "OX1R/Lilly single-lab = verified fact with zero-replication corpus check"; add the SB-334867 ~50× attribution caveat; add the slice-vs-in-vivo SNc-DA discrepancy (PMIDs 11830281 vs 30102759) if the row survives.
9. **Blacklist:** append #40 and #41; register the two conditional kills and the DORA-monotherapy design rule as footnotes.
10. **UNC9994 premise correction:** the brief's "synthesis only, not commercial" line is outdated — catalog-purchasable at research scale (G3 §2.3, verified); carry as a registered premise correction.

---

## 8. Auditor's spot-verification register (this session)

| # | Claim spot-verified | Result | Source |
|---|---|---|---|
| 1 | 2004 ACADIA press release: 18 HV, Sweden, single 7.5 mg HAL, 11 akathisia-developers, single 100 mg ACP-103, Barnes Subjective-Distress Scale, "most subjects" reduced + 4 complete disappearance, prolactin −33% p<0.001, "Phase II program" framing, no between-group akathisia statistic | **VERIFIED verbatim** | [acadia.com news release](https://acadia.com/en-us/media/news-releases/acadia-clinical-study-shows-acp-103-improves-clinical-profile) |
| 2 | Meltzer 2012: "HAL2PBO and HAL2PIM were not significantly different... in efficacy but HAL2PIM had less EPS at end point"; title states HAL efficacy not enhanced; abstract carries no p-values | **VERIFIED verbatim** | [PMID 22954754](https://europepmc.org/article/MED/22954754) |
| 3 | Rasmussen 2007a: block HAL1/RIS2/OLZ10 catalepsy (0.01–10 mg/kg IP); reverses established (2-h HAL-pretreated); spares hypolocomotion (HAL0.1/RIS0.3), DOPAC, prolactin; alone inert; all-Lilly; **MeSH = Rats, Sprague-Dawley** (resolves V2's strain caveat) | **VERIFIED verbatim** | [PMID 17660489](https://europepmc.org/article/MED/17660489) |
| 4 | Rasmussen 2007b: SB-334867 2 mg/kg IV reverses orexin-A→LC excitation; alone inert on A9/A10; reverses acute HAL/OLZ increase AND chronic-21d decrease; spares olanzapine LC activation; authors' own "clinical effects" sentence | **VERIFIED verbatim** | [PMID 17063151](https://europepmc.org/article/MED/17063151) |
| 5 | Fadel 2002: weight-gain APDs ↑ Fos in orexin neurons; low/absent weight-gain APDs did not; amphetamine medial-not-lateral; clozapine Fos in 75% of cortico-projecting orexin neurons | **VERIFIED verbatim** | [PMID 12151553](https://europepmc.org/article/MED/12151553) |
| 6 | Liu & Cunningham 2006: SB242084 (0.5–1 mg/kg) enhances expression of cocaine-induced conditioned hyperactivity; MK212 suppresses; basal activity unaltered | **VERIFIED verbatim** | [PMID 16146672](https://europepmc.org/article/MED/16146672) |
| 7 | Agomelatine-induced akathisia case reports ×2 (monotherapy 38-y woman; with duloxetine, noradrenergic-DDI attribution) | **VERIFIED** (both records exist as cited) | [PMID 25317372](https://europepmc.org/article/MED/25317372), [PMID 22290205](https://europepmc.org/article/MED/22290205) |
| 8 | DTG regime paradox: single dose catalepsy-null; daily administration induces catalepsy by day 21; grasping/clamping immobility reduced d1–d21; σ1 + D2 MD affinity; single lab (IPN México) | **VERIFIED verbatim** | [PMID 40383457](https://europepmc.org/article/MED/40383457) |
| 9 | Barnes 1989: BARS items (observable movements, subjective awareness, distress, global severity); kappa 0.738–0.955 | **VERIFIED** (abstract; item ranges from standard published scoring — G1's "0–8" composite flagged for verification, likely 0–7) | [PMID 2574607](https://europepmc.org/article/MED/2574607) |

Non-verified this session (carried from the cards' own verification registers without contradiction): all CKAR3, GPR143, PICK1, ZLc-002, GRK6-mapping, DORA-label, and pipeline claims — each already carries a named verification register in its source card; no inconsistency with the program record was found during adjudication.

---

## 9. Bottom line (3 lines)

1. **The pinnacle claim dies as stated and the slot survives:** the "phase-II haloperidol-akathisia signal" re-labels to "no positive controlled akathisia datum for any 5-HT2A-selective agent in patients" — Tier-1C #1 retained with its anchor resting on the polyvalent class record, and the G1 RCT confirmed as the axis's first controlled test, with one power-arithmetic fix required before pre-registration.
2. **OX1R does not earn Tier-1C** — its human class-safety record is the second-best F1 on the board, but clean status would need three named gates (replication, efficacy preservation, OX1/OX2 re-attribution) against the incumbents' one; it is the strongest Tier-2 row and its five-arm dual-tool composite gate is confirmed, with the OX2-decomposition arm mandatory.
3. **The gate suite is sound and the blacklist is now operationally binding** — all five protocols valid with pre-registration edits (G1 power/composite-range; G3 withdrawal-brief outcome; G4 cell-type-tag verification; G5 species-transfer control; regimen harmonization), two new blacklist entries (#40, #41), two pre-registered conditional kills, and zero Tier-2 promotions or demotions.

---

*Agent-Model: z-ai/glm-5.3-flash · Handoff: task A2 (sprint-2 audit → cards/A2-sprint2-audit.md) — file write only, no commit.*
