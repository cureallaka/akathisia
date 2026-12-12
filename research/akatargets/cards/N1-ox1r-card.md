# N1 — OX1R DEEP DRILL: mechanism map, drug-handle, gate design

**Card:** N1 · akatargets program · sprint 2 · 2026-11-28 · Author: z-ai/glm-5.3-flash (DSH subagent)
**Task:** N1 (OX1R deep drill), executed **after** reading the V2 verification card (`V2-ox1r-verification.md`) and building on it. V2 verified the anchor papers, the DORA class record, the OX1-selective pipeline, and re-audited F1–F4. This card adds what V2 did not attempt: (1) the full circuit map of where OX1R sits in the antipsychotic-catalepsy apparatus, (2) the drug-handle adjudication (DORA vs OX1-preferring; is OX1-selectivity actually achievable), (3) an F1–F4 audit updated by the drill's own findings, (4) the single pre-registered discriminating experiment with kill conditions, (5) subtype mapping and the surpass list.
**Method:** facts carried from V2/P3c/P2g are cited to their PMIDs as registered there and were NOT re-verified. Every NEW factual claim introduced here was verified this session via PubMed eutils esearch/efetch (queries listed in §9); items marked **[V]** are this session's verifications, with PMIDs. Items labeled *synthesis* are compositions of verified facts, flagged as inference. Conventions: F1–F4 per `00-context-and-brief.md`; distance codes per P1a §0.1; Tier-1C per `02-hierarchy-v1.md` §3; Gate-0 per P2g §4.0.

---

## 0. VERDICT (up front)

**Tier-2 — retained; not Tier-1C-promotable on current evidence; not killed.** The drill materially strengthens the nomination's mechanism leg: orexin tone is now verifiably UP under antipsychotic exposure in both rodent (chronic haloperidol/olanzapine/CPZ ↑ preproorexin/orexin-A expression, PMID 25888224 [V]) and human (plasma orexin-A elevated in APD-treated schizophrenia patients, *higher* with the haloperidol-class, PMID 30204875 [V]) — which partially repairs V2's haloperidol-arm coherence failure — and OX1R is now verifiably present with endogenous-tone physiology inside the basal-ganglia motor circuit proper (SNc and globus pallidus, in-vivo single-unit + antagonist physiology, PMIDs 30102759, 27336845 [V]). But the three Tier-1C blockers from V2 all survive the drill and one got sharper: the behavioral anchor remains single-lab, unreproduced for 19 years, and now carries a **tooling-attribution caveat** (SB-334867 is only ~50-fold OX1-selective at ~100 nM whole-cell affinity [V]; OX2 engagement at the top behaviorally used doses is plausible); the efficacy-preservation question is still completely unmeasured (my sweep extends V2's zero: `orexin AND conditioned avoidance` = **0 records** [V]); and the OX1-selective clinical pipeline remains stalled. Per the σ1R/GPR143 precedent (single-lab caps Tier-2), the row stays Tier-2 with a pre-registered, now two-tool-hardened promotion gate (§6).

---

## 1. MECHANISM MAP — where OX1R sits in the antipsychotic-catalepsy circuit

The map below is the drill's deliverable. It is organized as three legs (hypothalamic output → midbrain DA → basal-ganglia/ventral-striatal effectors), each annotated with what blocking OX1R spares (the F1-sparing set V2 verified behaviorally).

### 1.1 Leg 0 — the hypothalamic driver, and the coherence repair

- **Source cell:** LH/PFA orexin neurons, the single orexin source; anatomically heterogeneous subpopulations (V2 §3; Fadel & Deutch 2002, PMID 12151553 — carried). The Fadel weight-gain-class Fos selectivity stands as a limitation of the *engagement* story for lateral subpopulations.
- **NEW STATE DATUM (rodent):** chronic (28 d) administration of olanzapine, chlorpromazine AND haloperidol in rats **upregulated hypothalamic preproorexin (PPOX) and orexin-A expression**, with little or no effect on OX1R/OX2R expression (Rojczyk, Pałasz & Wiaderkiewicz, Neuropeptides 2015; PMID 25888224 **[V]**). The haloperidol arm of the anticatalepsy data therefore *does* have an exposure→orexin-tone chain at the peptide-expression level — the V2 §2b coherence failure is **partially repaired**. The honest reframe of the mechanism is unchanged and slightly strengthened: *tonic orexin tone is up under chronic exposure across APD classes and is permissive for the motor expression of D2 blockade*; the APD engages the background, not the lesion.
- **NEW STATE DATUM (human):** plasma orexin-A was **significantly upregulated** in patients with schizophrenia taking antipsychotics, **highest in the less-obesogenic group (aripiprazole/amisulpride/ziprasidone/haloperidol) vs clozapine**, and higher orexin-A independently associated with a better metabolic profile (Chen et al., Int J Neuropsychopharmacol 2019; PMID 30204875 **[V]**). Two uses: (i) human confirmation that exposure → higher circulating orexin tone is not weight-gain-class-specific; (ii) a human stratification variable for any future OX1-akathisia probe (measure orexin-A at baseline; the akathisia population on haloperidol-class drugs is predicted to sit high).

### 1.2 Leg 1 — midbrain dopamine neurons (A9/A10), the locus Rasmussen's electrophysiology actually touched

- **VTA (A10):** dense LH→VTA projection with TH × orexin-receptor coexpression (PMID 11983323, 16407535 — carried from V2); in slices orexins directly depolarize DA and non-DA VTA neurons (TTX-resistant; single-cell PCR shows orexin receptors in both classes; responses split heterogeneous groups into increase / burst-firing / no-change) (Korotkova 2003, J Neurosci; PMID 12514194 **[V]**). On this anatomy, an A10-site mechanism for the *chronic* A10-inactivation reversal (PMID 17063151 — carried) is coherent: the same receptor whose blockade spares acute DOPAC can reverse the tonic excitation that drives depolarization block.
- **SNc (A9) — new in-vivo physiology, basal-ganglia-leg verified:** micropressure orexin-A and orexin-B increased spontaneous firing of SNc DA neurons by ~66% and ~90% in vivo; orexin-A's excitation was **mainly OX1R-mediated** (orexin-B's via OX2R); and selective OX1R / OX2R antagonists each **decreased SNc DA firing by ~37% / ~32%** — i.e., endogenous orexin tone measurably sustains nigral DA firing in the waking rat (Liu et al., J Neurochem 2018; PMID 30102759 **[V]**). Note this *contradicts* the slice result (Korotkova 2002: SNc DA unaffected in vitro, PMID 11830281 **[V]**) — slice vs in-vivo discrepancy is itself an F2-grade item to carry, but the in-vivo antagonist-decrease result is the one that matters for a tonic-gain story.
- **What this leg predicts for the anticatalepsy effect:** a nigral-DA tonic-excitation removal would look, behaviorally, like *less* motor output — the wrong direction for anti-catalepsy unless it acts through the output nuclei (1.3). The direction constraint this map imposes: the anticataleptic action, if OX1-mediated, must dominate at the **basal-ganglia output / postural axis**, not the DA-cell-body axis.

### 1.3 Leg 2 — basal-ganglia and postural output nuclei (the strongest new leg)

- **Substantia nigra pars reticulata:** in slices orexin-A (100 nM) and orexin-B **strongly excite SNr GABAergic output neurons** (direct, synaptic-blockade-resistant, PKA- and Ca-homeostasis-sensitive; orexinergic fibers present, density increasing rostrocaudally), while SNc DA neurons are unaffected — the authors' own reading: orexin maintains SNr's high firing rate during waking (Korotkova 2002, Regul Pept; PMID 11830281 **[V]**). Lowering SNr firing = disinhibition of the brainstem/superior-colliculus motor route — a mechanistically coherent pro-motor output for OX1R blockade, opposite in direction to the DA-cell-body effect and therefore a genuine dissociation substrate.
- **Globus pallidus:** both OX1 and OX2 receptors expressed (OX1R **positive by immunostaining** in normal and 6-OHDA-parkinsonian rat GP); orexin-A increased pallidal firing in vivo, **more strongly in parkinsonian rats**; SB-334867 alone decreased pallidal firing (endogenous-tone contribution verified); under systemic haloperidol, pallidal orexin-A microinjection produced contralateral deflection (Xue et al., Eur J Neurosci 2016; PMID 27336845 **[V]**). The GP is the indirect-pathway hub whose firing is upstream of SNr output — an orexin→GP→SNr arm under D2 blockade is anatomically and pharmacologically demonstrated.
- **Postural/locomotor brainstem:** MLR glutamatergic neurons are OX2R-expressing; MLR lesions → cataplexy + episodic gait immobility (PMID 26157418 — carried); orexin-A depolarizes lateral-vestibular neurons via OX1+OX2 (PMID 21338887 — carried). **Sparing consequence:** OX1 blockade spares the OX2-driven MLR locomotor arm; the SNr/GP arm is OX1+OX2 mixed, so OX1-preferring blockade removes only part of the output gain — consistent with Rasmussen's partial (dose-dependent, 0.01–10 mg/kg) catalepsy reduction rather than abolition.
- **Dorsal striatum (the P3c inference leg):** still not independently mapped at the fiber level in the searched corpus. **Partially filled this session:** rat OXR1/OXR2 protein is detectable and was directly measured in the dorsal striatum (caudate-putamen) — repeated cocaine upregulated OXR2 in NAc (long-lasting, 60 d) but left OXR1 and OXR2 **in the caudate-putamen** unchanged (Zhang et al., J Neurochem 2007; PMID 17623047 **[V]**). So OX receptor protein exists in the CPu; fiber density and functional OX1 contribution there remain unmeasured. The P3c line "plausibly at basal-ganglia OX1R" survives as "basal-ganglia OX1R — demonstrated in SNc/SNr/GP (in vivo); dorsal-striatal contribution untested."
- **Ventral striatum (amplifier adjacency, not the catalepsy leg):** dense orexin-immunopositive fibers in NAc shell; orexin-B directly excites ~78% of NAc-shell neurons (synaptic-blockade-resistant) and interacts with DA at the same cells — orexin-B+DA co-application doubled firing vs orexin-B alone in 63% of responsive cells, and *antagonized* it (−73%) in 37% (Mori et al., Peptides 2011; PMID 21055430 **[V]**); CB1R–OX1R colocalization and the TCS-1102 cannabinoid-catalepsy potentiation stand (PMID 34992518 — carried). This leg maps OX1R onto the program's S4/shell amplifier-adjacent territory and explains why the CB1 interaction caution is OX1-arm-specific.

### 1.4 What blocking OX1R spares (the dissociation set, now circuit-annotated)

| Spared by OX1 blockade | Evidence |
|---|---|
| Canonical D2 readouts: striatal/NAc DOPAC ↑, prolactin ↑, hypolocomotion | Rasmussen 2007 (PMID 17660489 — carried) |
| Olanzapine's LC-NE activation (not a global APD-opposer) | PMID 17063151 (carried) |
| OX2-driven serotonergic arousal arm (DRN) | OX2 mediates orexin excitation of serotonergic DRN neurons; OX1 mediates the LC-NE arm (Soffin 2004, Neuropharmacology; PMID 15111023 **[V]**) |
| MLR postural-locomotor drive | OX2R-expressing (PMID 26157418 — carried) |
| Orexin-A's thermogenic/sympathetic outputs (D2-gated; HAL already reduces them) | PMIDs 12507720, 29307079 (carried) |

**Touched by OX1 blockade (non-D2 costs to carry):** LC-NE drive (OX1-mediated, PMID 15111023 [V] — note this does NOT conflict with the program's LC-faucet falsification, which is a postsynaptic-amplifier argument); SNc and GP basal firing rates (§1.2–1.3 [V]); phasic DA signaling in NAc core — OX1 blockade reduced spontaneous DA transient amplitude and cue-evoked release, attributed to actions at DA cell bodies (Levy 2017, Psychopharmacology; PMID 28667509 **[V]** — another efficacy-adjacent caution, same shape as V2's A10 finding); residual sleep-machinery via dual occupancy (DORA arm only).

**Map-level synthesis (inference):** the circuit that best explains Rasmussen's block+reversal with full D2-sparing is a **wake-tonic orexin gain on the basal-ganglia indirect-pathway output chain (GP→SNr) and the midbrain DA population state**, acting permissively under D2 blockade — not an "APD engages orexin to create catalepsy" chain. Every arm of that synthesis is now separately verified; the synthesis itself is untested (that is what the gate must test).

---

## 2. THE DRUG-HANDLE QUESTION

### 2a. Is a DORA a plausible akathisia probe despite OX2 somnolence?

**Yes, as a proof-of-mechanism probe with sedation gating; no, as a clean single-mechanism probe.** The approved route (suvorexant/lemborexant/daridorexant) is motor-clean by every record that exists (V2 §4: zero EPS/akathisia in labels/FAERS/case literature; falls HR 0.35 vs BZD/Z, PMID 43039931 — carried) and gives immediate translational access — but by construction it imports the OX2 sleep arm, and the program's designated sedation-confound killer (Tier-1C #1 RCT logic: BARS subjective ≫ objective; BAPS caution) applies to any DORA-based akathisia readout. The corpus's evening/night peak and insomnia complaint (00-brief §2c) make evening dosing a compatible pull for tolerability — but an evening-dosed somnolent agent evaluated next-morning on subjective BARS is the worst sedation-confound geometry in the program. Therefore: DORA-only designs can never, on their own, promote this row; a DORA arm belongs inside the discriminating experiment as the class-bracket, not as the probe.

### 2b. Is OX1-selectivity pharmacologically achievable? — VERIFIED YES, with a graded tool spectrum

- **Achievable:** OX1-selective orthosteric antagonists exist across a verified potency/selectivity spectrum [V, Langmead 2004 BJP, PMID 14691055]: SB-334867 (whole-cell Ki 99 nM / membrane 38 nM), SB-408124 (57/27 nM), SB-410220 (19/4.5 nM), SB-674042 (radioligand-grade; [³H]-SB-674042 Kd 3.76–5.03 nM, single high-affinity site) — all **~50-fold selective over OX2** in the same assays. On top of the carried clinical-grade cases (CVN766 >1000-fold OX1:OX2, PMID 38295907; ACT-539313/nivasorexant, tebideutorexant — V2 §6), the answer to the P3c-era question "is OX1-selectivity pharmacologically achievable" is **unambiguously yes in research and clinical chemistry; the only missing piece is an approved compound**.
- **Nontrivial, empirically achieved:** both receptors' structures are solved (hOX1R + SB-674042 and suvorexant at ~2.8 Å, Yin 2016 Nat Struct Mol Biol, PMID 26950369 **[V]**) and the structures were explicitly framed as tools for selective-antagonist design — yet solution NMR shows "only subtle differences between OX1R and OX2R in the orthosteric site, which has hindered the rational development of subtype-selective antagonists," with subtype selectivity achieved empirically rather than by design; the suvorexant-bound state is also more structurally plastic than the subtype-selective EMPA-bound state (Tochio 2024 Structure, PMID 38194963 **[V]**). Selectivity is real but pocket-similarity-limited — do not expect unlimited windows.
- **The tooling caveat this creates for the historical anchor:** SB-334867 — the compound in the *only* anticatalepsy study — sits at the **bottom** of that spectrum (~50× selectivity at ~100 nM whole-cell affinity; pKB 7.27 vs OX1 vs 5.84 at OX2-like DRN sites, Soffin 2004, PMID 15111023 **[V]**). At Rasmussen's top dose (10 mg/kg i.p.) partial OX2 engagement is plausible, and the somnolence-confound door opens even in the rodent. This is an **attribution risk on the anchor itself**, distinct from (and additive to) the single-lab risk: the block must be re-demonstrated with a second-generation OX1-selective tool at doses where OX2 occupancy is demonstrably negligible.
- **Tool availability for the gate:** the España-lab series provides a validated second tool — RTIOX-276, characterized as a **novel, highly selective brain-penetrant HCRTr1 antagonist** (Levy 2017, PMID 28667509 **[V]**; functional cross-checks with the OX2-selective JNJ-10397049 in drug-disorder models, PMID 40854475 **[V]**). Dose-selection caution carried: RTIOX-276 produced **mild sedative-like locomotor reduction in drug-naïve and short-access rats** at some doses (Zarin 2025, PMID 40854475 **[V]**) — the OX1 arm is not automatically sedation-free in rodent either; dose-response must be bounded below the naive-state locomotor effect.
- **Pipeline reality (carried, restated for the drug-handle answer):** three OX1-selective clinical candidates exist, none approved; the schizophrenia-directed one (CVN766) is tracker-inactive; the other two hit negative efficacy readouts (MDD-adjunct, BED) that nevertheless establish human tolerability at OX1-selective exposures. **An akathisia probe cannot wait for this pipeline.** The nearest-term human route remains a DORA add-on readout with sedation gating; the clean route needs an OX1-selective IND-grade compound, which does not exist today.

### 2c. DDI and population-boundary conditions (carried + one addition)

CYP3A4 DDI class flag (lemborexant–clozapine case, PMID 37596710; nivasorexant moderate CYP3A4 inhibitor, PMID 37800597 — carried); cannabis interaction via CB1R–OX1R (PMID 34992518 — carried); narcolepsy/orexin-depleted-population boundary (PD 23→62% orexin-neuron loss, PMID 17491094; almorexant worsens cataplexy in narcolepsy mice, PMID 23449602 — carried). **Addition [V]:** a published narcolepsy-cataplexy + psychosis comorbidity case in which haloperidol 1 mg/d was the only tolerated antipsychotic (with expected worsening of narcolepsy symptoms) in a patient with undetectable CSF hypocretin (Canellas-Dols 2017, Rev Neurol; PMID 28675258) — consistent with the boundary rule: orexin-depleted patients are a different pharmacological population; never assume akathisia-population equivalence.

---

## 3. F1–F4 AUDIT (updated by the drill; deltas marked)

- **F1 Sides: PASS-conditional — unchanged in verdict, sharpened in content.** The human class record (three DORAs, ~12 years, zero EPS/akathisia signal, falls-favorable) stands (V2 §4). Carried flags: label warnings (cataplexy-like leg weakness, sleep paralysis, complex sleep behaviors, suicidality-monitoring), CYP3A4 DDI, cannabinoid interaction, chronic-OX1-blockade cognition (3xTg-AD, PMID 36280008). **Drill additions [V]:** (i) the OX1 arm itself touches LC-NE drive and phasic DA signaling (PMIDs 15111023, 28667509) — non-D2 physiological costs that a clean probe design must measure; (ii) even a selective OX1 tool can be sedative-like at the top of its rodent dose range (PMID 40854475) — dose-bounding requirement, not a class liability.
- **F2 Caveats: FLAG — retained; one delta positive, one delta negative.** Positive: the haloperidol-arm coherence failure is **partially repaired** — chronic haloperidol (among other APDs) upregulates hypothalamic PPOX/orexin-A (PMID 25888224 [V]) and human plasma orexin-A is elevated under APD treatment including the haloperidol class (PMID 30204875 [V]). Negative (new): the anchor's tool, SB-334867, is only ~50-fold selective at ~100 nM affinity (PMIDs 14691055, 15111023 [V]) — the strongest single-lab behavioral result was produced with the weakest selectivity window in the tool spectrum, so the OX1-vs-OX2 attribution of the anticatalepsy effect is itself unverified. Still standing: single-lab, zero independent replication in 19 years (V2 §1, carried); slice-vs-in-vivo SNc-DA discrepancy (PMIDs 11830281 vs 30102759 [V]); dorsal-striatal fiber mapping still absent (PMID 17623047 [V] only establishes receptor protein presence).
- **F3 Phenotype trade-off: FLAG — retained; the subtype map is now explicit (§7).** State-1 (acute D2-blockade) is the demonstrated state; tardive (S2) and withdrawal (S3) untested. The efficacy-preservation trade-off (chronic A10-inactivation reversal, PMID 17063151 — carried) remains unadjudicated and is now supported at a second point: OX1 blockade reduces phasic NAc-core DA release (PMID 28667509 [V]). Subtype direction inference: orexin's pro-plasticity role (orexin-A necessary for cocaine-sensitization plasticity induction, PMID 16476667 — carried; RTIOX-276 early-abstinence prevented incubation of cocaine seeking and aberrant DA adaptations, PMIDs 41639572/41765282 **[V]** — adjacent drug-disorder analog, NOT an akathisia measurement) predicts compatible-pull in the persistence state, inference-grade only.
- **F4 Allosteric fragility: PASS — unchanged.** Orthosteric competitive antagonists throughout (SB-series, DORAs, SO1RAs, RTIOX-276); monotonic, law-of-mass-action. The NMR plasticity note (suvorexant-bound state more plastic than EMPA-bound, PMID 38194963 [V]) is a monitoring note about the dual agent, not a direction-instability of the OX1 lever.

**Distance-from-akathisia (carried, restated):** P3 (catalepsy under the actual D2-blockade trigger, established-state reversal, canonical-D2-sparing) + PH-adjacent (RLS urge/motor PoC, PMID 38246901; null actigraphic read PMID 39260076; dopaminergic-pretreatment blunting PMID 40467956 — all carried).

---

## 4. THE ONE DISCRIMINATING EXPERIMENT (pre-registered; supersedes P3c N1 §1 and V2 §9 gate wording)

**Gate-0-qualified haloperidol-DSP rat** (P2g §4.0 induction + Teicher activation-without-ambulation battery passed), running the block, the reversal, and the efficacy question in **one study** (V2 §9 sequencing note, executed).

**Arms (n≈10–12/sex/arm; both sexes — the cocaine-model OX1 literature is two-sex):**
1. **Vehicle** (pretreatment + established-state reversal sub-arm).
2. **SB-334867** dose-response 0.01–10 mg/kg i.p. — faithful replication of the anchor's dose range.
3. **RTIOX-276** (second-generation OX1-selective tool), dose bounded **below** the naive-state sedative-locomotor effect (naive-state locomotor dose-finding arm runs first, per the PMID 40854475 caution); OX2 occupancy negligible by design.
4. **Suvorexant** (dual DORA arm — the class-bracket that also answers "would an approved route show this").
5. **OX2-decomposition control sub-arm:** OX2-selective antagonist (e.g., TCS-OX2-29, validated by cross-use in the same literature, PMIDs 31711894/33940327/36480169/28890208 **[V]** as the standard OX2 tool) — required because of the SB-334867 attribution risk: OX1-vs-OX2 decomposition of the anticatalepsy effect has never been run.

**Endpoints (co-primary, pre-registered):**
- (a) **Akathisia-pattern reversal** — Teicher actometry, activation-without-ambulation normalized (primary of record).
- (b) **Conditioned-avoidance suppression preserved** — the efficacy analog; closes the verified zero-record gap (V2 register row 32; this session's `orexin AND conditioned avoidance` = 0 [V]).
**Dissociation readouts:** bar-test catalepsy (block + established-state reversal, both directions of time); canonical-D2 sparing (DOPAC, prolactin, hypolocomotion) as carried from Rasmussen's design; sedation/psychomotor battery (naive-state actometry, open-field, psychomotor vigilance analog) to bound the sedation confound; optional electrophysiology add-on: A9/A10 spontaneously-active-cell counts per arm (replicating PMID 17063151's readout).

**Convergence requirement:** the effect must replicate with **both** OX1 tools (2 and 3) at OX2-spare doses, decompose against the OX2 arm (5), and be bracketed by the DORA arm (4). Single-tool demonstration = insufficient (that is the condition that created the current evidence base).

**Kill conditions (any one demotes or blacklists):**
1. **AIW pattern persists while catalepsy is blocked** (with either tool) → the OX1 effect is State-1-only/EPS-proxy; demote to an anti-EPS row (still valuable for parkinsonism-overlap management, not an akathisia target). *(This is the task-mandated kill.)*
2. **Conditioned-avoidance suppression lost with OX1 blockade** → efficacy trade-off confirmed; demote to adjunct-only-with-caution or blacklist-grade trade-off.
3. **Benefit co-tracks sedation/hypolocomotion** across the dose range or arms → sedation confound; fail (Tier-1C #1 sedation-killer logic transposed to the rodent gate).
4. **Neither OX1 tool blocks/reverses** under Gate-0-qualified conditions → the single-lab anchor collapses (either unreproduced or an SB-334867 off-target artifact); row to blacklist pending independent-lab replication.
5. **Promotion-to-Tier-1C condition:** AIW reversal + catalepsy block + conditioned-avoidance preservation + D2-sparing, with both OX1 tools converging and the OX2 arm inert — *and* an independent-lab replication of block+reversal — then the row is the board's cleanest generator-axis, drug-adjacent nomination and is Tier-1C-promotable on the next synthesis revision.

---

## 5. SUBTYPE MAPPING (subtype × region × direction, per program discipline)

| Subtype | State | Direction predicted | Evidence class |
|---|---|---|---|
| **Acute / subacute (S1)** | Dorsal-striatum iMSN over-drive; catalepsy axis | **↓ orexin gain helps** — the demonstrated state (block + reversal) | P3, same-state pharmacology (carried) |
| **Tardive (S2)** | Dorsal iMSN hypoactivation (restore-to-benefit) | **Untested.** Compatible-pull inference only: orexin is pro-plasticity in sensitization models (PMID 16476667 — carried); OX1 blockade prevented aberrant DA adaptations in the adjacent cocaine model (PMIDs 41639572/41765282 [V]) — drug-disorder analog, not an akathisia measurement | P4-adjacent inference; no akathisia-state datum |
| **Withdrawal-emergent / persistent (S3)** | NAcore D2-MSN hyperexcitability; CP-AMPAR state | **Untested.** NAc-shell OX1 physiology exists (PMID 21055430 [V]; CB1R–OX1R, PMID 34992518 — carried), so the amplifier-adjacent locus is real, but direction is unmeasured; note the OXR2 (not OXR1) is the exposure-upregulated arm in the NAc in the adjacent model (PMID 17623047 [V]) — the receptor-state-change question under chronic D2 blockade is open and OX2-leaving | P4 inference; no akathisia-state datum |

**Region annotation (where the effect is claimed to live):** midbrain (A10 state; A9 tonic firing) + basal-ganglia output chain (GP/SNr) — demonstrated OX1 presence and endogenous-tone physiology (§1.2–1.3 [V]); ventral striatum — demonstrated physiology, amplifier-adjacent role speculative; dorsal striatum — receptor protein present (PMID 17623047 [V]), fiber density and functional contribution unmeasured. **Human-population annotation:** evening-dosed, insomnia-carrying, CYP3A-heavy polypharmacy population; orexin-A baseline plausibly high (PMID 30204875 [V]) — a stratification variable, not yet a predictor.

---

## 6. WHAT WOULD SURPASS OX1R ANTAGONISM (the refinement ladder)

1. **A revived OX1-selective clinical agent with zero somnolence** (CVN766-class) reaching an antipsychotic-co-treated population — surpasses the entire DORA-probe route and converts the akathisia read into a low-cost add-on inside an existing schizophrenia program (carried from V2 handoff note 5, unchanged).
2. **Locus-resolved necessity:** conditional OX1R deletion in VTA-DA, SNr, or GP with the anticatalepsy/akathisia-pattern dissociation measured per locus — would fix the F2 localization residue (dorsal-striatal untested; slice-vs-in-vivo discrepancy) that pharmacology cannot.
3. **The measured state-change, not the block:** orexin peptide/OXR1/OXR2 expression measured across the acute → chronic-D2-blockade → withdrawal arc in the target regions (the Rojczyk 2015 hypothalamic datum [V] extended to GP/SNc/NAc), plus human plasma/CSF orexin-A in akathisia vs non-akathisia APD-treated patients — would convert the permissive-tone story from inference to measurement.
4. **A direction test at the output chain:** direct GP/SNr OX1 pharmacology under D2 blockade (intra-nucleus microinfusion of OX1 vs OX2 antagonist) — the only way to attribute the anticatalepsy effect to the basal-ganglia leg rather than the DA-cell-body leg.
5. **The efficacy-neutral form:** if a future OX1-selective agent preserves conditioned-avoidance suppression *and* A10 depolarization-block development (PMID 17063151's efficacy correlate) in the same animal — the OX1 lever becomes efficacy-clean and the F3 efficacy gate closes without a trade-off carve-out.

---

## 7. BOTTOM-LINE VERDICT

1. The mechanism map is now the strongest part of the nomination: every leg (hypothalamic output, midbrain DA state, basal-ganglia output chain, ventral-striatal adjacency) has separately verified anatomy/physiology, the exposure→orexin-tone chain is verified in rodent and human including the haloperidol class, and the D2-sparing dissociation set is behaviorally established.
2. The drug-handle question resolves to: **OX1-selectivity is pharmacologically achievable (verified ~50× to >1000× across the tool spectrum), but no approved OX1-selective drug exists; DORAs are motor-clean in humans yet sedation-confounded by construction; the historical anchor used the weakest selectivity window in the spectrum.**
3. Tier-1C is blocked by the same σ1R/GPR143-shaped facts as in V2 — single-lab, unreproduced, unadjudicated efficacy preservation, stalled pipeline — plus the new attribution caveat. **Not killed:** no filter is failed outright; every blocker is a gate experiment, not a structural defect.

**VERDICT LINE: Tier-2 — retained as the strongest Tier-2 row; not Tier-1C-promotable (single-lab unreproduced anchor with a ~50×-selectivity tool, unadjudicated efficacy preservation with a verified zero-record corpus, stalled OX1-selective pipeline); not killed (all four filters hold at pass-conditional/flag, and the drill repaired the haloperidol-arm coherence failure); Tier-1C promotion requires the §4 composite gate to land positive with dual-tool convergence plus independent-lab replication.**

---

## 8. VERIFICATION REGISTER — NEW claims introduced by this card **[V]** (all verified this session via PubMed eutils)

| # | Claim | Source |
|---|---|---|
| 1 | SB-334867 Ki 99 nM (whole cell)/38 nM (membrane); SB-408124 57/27; SB-410220 19/4.5; all ~50-fold OX1:OX2; [³H]-SB-674042 Kd 3.76–5.03 nM, single high-affinity site | [PMID 14691055](https://pubmed.ncbi.nlm.nih.gov/14691055/) |
| 2 | SB-334867 pKB 7.27 (hOX1-CHO) vs 5.84 (DRN, OX2-like) (~46×); OX1 mediates orexin excitation of LC-NE neurons, OX2 of serotonergic DRN neurons | [PMID 15111023](https://pubmed.ncbi.nlm.nih.gov/15111023/) |
| 3 | hOX1R crystal structure with SB-674042 (2.8 Å) and suvorexant (2.75 Å); structures framed as tools for selective orexin-antagonist design | [PMID 26950369](https://pubmed.ncbi.nlm.nih.gov/26950369/) |
| 4 | "Only subtle differences between OX1R and OX2R in the orthosteric site, which has hindered the rational development of subtype-selective antagonists"; suvorexant-bound state more structurally plastic than EMPA-bound | [PMID 38194963](https://pubmed.ncbi.nlm.nih.gov/38194963/) |
| 5 | Orexins directly depolarize DA and non-DA VTA neurons (TTX-resistant); responses split into increase/burst/no-change groups; orexin receptors in both classes by single-cell PCR | [PMID 12514194](https://pubmed.ncbi.nlm.nih.gov/12514194/) |
| 6 | In slices: SNc DA neurons unaffected by orexins; SNr GABAergic output neurons strongly excited (direct, PKA/Ca-homeostasis-sensitive); orexinergic fibers in SNr | [PMID 11830281](https://pubmed.ncbi.nlm.nih.gov/11830281/) |
| 7 | In vivo: orexin-A/B ↑ SNc DA firing ~66/90% (orexin-A arm mainly OX1-mediated); OX1/OX2 antagonist blockade ↓ SNc firing ~37/32% (endogenous tone); orexin microinjection → contralateral deflection under systemic haloperidol, antagonists opposite | [PMID 30102759](https://pubmed.ncbi.nlm.nih.gov/30102759/) |
| 8 | OX1+OX2 expressed in globus pallidus (OX1R immunostaining-positive, normal + parkinsonian); orexin-A ↑ GP firing (stronger in 6-OHDA rats); SB-334867 ↓ pallidal firing; pallidal orexin-A → contralateral deflection under systemic haloperidol | [PMID 27336845](https://pubmed.ncbi.nlm.nih.gov/27336845/) |
| 9 | Chronic (28 d) olanzapine/chlorpromazine/haloperidol upregulate hypothalamic PPOX and orexin-A with little/no effect on OX1R/OX2R expression | [PMID 25888224](https://pubmed.ncbi.nlm.nih.gov/25888224/) |
| 10 | Plasma orexin-A upregulated in APD-treated schizophrenia, highest with less-obesogenic APDs (incl. haloperidol) vs clozapine; higher orexin-A ↔ better metabolic profile | [PMID 30204875](https://pubmed.ncbi.nlm.nih.gov/30204875/) |
| 11 | Dense orexin-immunopositive fibers in NAc shell; orexin-B excites ~78% of shell neurons (synaptic-blockade-resistant); orexin-B+DA synergy (2× firing) in 63% and antagonism (−73%) in 37% of responsive cells | [PMID 21055430](https://pubmed.ncbi.nlm.nih.gov/21055430/) |
| 12 | Repeated cocaine ↑ OXR2 protein in NAc (long-lasting, 60 d); OXR1/OXR2 protein measured in caudate-putamen but not altered by cocaine there | [PMID 17623047](https://pubmed.ncbi.nlm.nih.gov/17623047/) |
| 13 | RTIOX-276 = novel, highly selective brain-penetrant HCRTr1 antagonist; OX1 blockade reduces spontaneous DA transient amplitude and cue-evoked DA release, likely via actions at DA cell bodies | [PMID 28667509](https://pubmed.ncbi.nlm.nih.gov/28667509/) |
| 14 | RTIOX-276 (vs OX2-selective JNJ-10397049) attenuates methamphetamine intake in long-access; mild sedative-like locomotor effects in drug-naïve/short-access rats; cross-tool validation context | [PMID 40854475](https://pubmed.ncbi.nlm.nih.gov/40854475/) |
| 15 | RTIOX-276 on abstinence day 1 prevents incubation of cocaine seeking and aberrant NAc DA transmission; single treatment reduces future cocaine demand | [PMID 41639572](https://pubmed.ncbi.nlm.nih.gov/41639572/); [PMID 41765282](https://pubmed.ncbi.nlm.nih.gov/41765282/) |
| 16 | `orexin AND conditioned avoidance` = **0 PubMed records** (extends V2's SB-334867-specific zero to the whole-orexin corpus) | [esearch](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=orexin+AND+%22conditioned+avoidance%22) |
| 17 | `haloperidol AND orexin` sweep (20 records): no new independent anticatalepsy bar-test replication beyond the Rasmussen pair; the haloperidol-context orexin studies are postural-test physiology (PMIDs 30102759/27336845) and metabolic/exposure papers | [esearch](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=haloperidol+AND+orexin) |
| 18 | Narcolepsy-cataplexy + psychosis comorbidity case: haloperidol 1 mg/d the only tolerated antipsychotic; undetectable CSF hypocretin (boundary-population datum) | [PMID 28675258](https://pubmed.ncbi.nlm.nih.gov/28675258/) |
| 19 | TCS-OX2-29 is the standard OX2-selective tool used systemically (20 mg/kg) and intracerebrally in the same literature as SB-334867 | [PMID 33940327](https://pubmed.ncbi.nlm.nih.gov/33940327/); [PMID 28890208](https://pubmed.ncbi.nlm.nih.gov/28890208/) |

*Facts carried from V2/P3c/P2g/02-hierarchy are cited to the PMIDs registered there and were not re-verified. §1.4 map-level synthesis and §5 direction inferences are compositions of verified facts, flagged as inference.*

---

## 9. Handoff notes to the synthesis agent (row updates for 02-hierarchy-v2)

1. **§4b OX1R row update:** add the tooling-attribution caveat (~50× selectivity anchor tool, PMIDs 14691055/15111023), the repaired haloperidol-arm coherence (PMIDs 25888224/30204875), and the circuit-localization upgrade (SNc/GP OX1R verified in vivo, PMIDs 30102759/27336845; dorsal CPu receptor protein present, PMID 17623047).
2. **Experiment-ladder §7:** the OX1R gate experiment (new ladder entry) is now a **five-arm, dual-tool** design with the conditioned-avoidance efficacy arm co-primary in the same study; it queues behind Gate-0 as already written and is run once, not twice.
3. **Limitation §8.6 (single-lab chains):** OX1R/Lilly single-lab status remains verified with zero replication (V2 register row 3 + this card's row 17 sweep); add the slice-vs-in-vivo SNc-DA discrepancy (PMIDs 11830281 vs 30102759) to the honest-limitations list if the row survives further rounds.
4. **Do not promote to Tier-1C** on this card; if §4's promotion condition lands, promote on the next revision with the two-tool + independent-replication evidence package.
5. **Surpass-candidate to watch:** a revived CVN766-class OX1-selective clinical program in schizophrenia is the single highest-leverage event for this row (V2 handoff note 5, unchanged; now with the tooling spectrum verification backing it).

*Agent-Model: z-ai/glm-5.3-flash · Handoff: task N1 (OX1R deep drill → cards/N1-ox1r-card.md) — file write only, no commit.*
