# G5 — TIER-1C SLOT 5 GATE PROTOCOL: nNOS–CAPON/NOS1AP uncoupling (chronic-D2-blockade rat; orthogonal-perturbation convergence)

**Task:** G5 · sprint 2 · akatargets · 2026-11-28. **Gates:** Tier-1C #5 (`02-hierarchy-v1.md` §T1-5) — the promotion gate whose kill conditions are pre-registered in v1 §T1-5 and `P2f-card.md` §4. **Inputs:** `P2f-card.md` (full drill), `02-hierarchy-v1.md` §T1-5/§7-#1, `P2g-card.md` §4.0 (Gate-0 battery + Oda regimen), `00-context-and-brief.md` (F1–F4). **Discipline:** single-mechanism-first (one PPI, one axis = amplifier-affective); subtype × region × direction annotation in §2; direction-ambiguous entries barred from Tier-1 — this entry is direction-clean (P1b row 12 = N), so the gate tests STATE-ENGAGEMENT and CAUSALITY, not direction.
**Verification discipline:** program facts carried as registered in `P2f`/v1 (cited to their PMIDs there; not re-verified). Every NEW factual claim introduced by this card is marked **[V]** and registered in §10 (verified this session against PubMed/eutils efetch abstracts, Europe PMC records, and one lab-source institutional summary). Design decisions and power arithmetic are *specification*, not claims.

---

## 1. What the gate must decide

**Registered hypothesis (v1 T1-5 / P2f §4):** chronic D2 blockade produces a chronic-stress-like hyper-coupled nNOS–CAPON state in mPFC, hippocampus and accumbens shell; removing that coupling attenuates the aversive/autonomic amplifier readouts of the D2-blockade state WITHOUT touching catalepsy (motor) and WITHOUT cognitive worsening. Three outcomes, all pre-registered as kills/promotions in §9: (i) no coupling increase → not engaged by the disease state → dead regardless of the anxiety literature; (ii) coupling ↑ but no behavioral rescue → amplifier not causal → dead; (iii) rescue co-tracks motor or cognition change → confound or the F3 trade-off → demoted/blacklisted.

## 2. Discipline annotation (subtype × region × direction)

- **Axis/role:** amplifier-affective add-on ONLY; explicitly NOT the motor-urge generator; adjunct to generator-directed care, never monotherapy (v1 T1-5).
- **Subtype:** trans-subtype affective layer (S4-class); no subtype reversal claimed; valid-if-proven for acute/tardive/withdrawal dysphoric-terror + autonomic broadcast, never for the motor urge alone.
- **Region:** measurement in mPFC (ACC/PL), ventral hippocampus, NAc shell (+ optional BLA); perturbation delivered to mPFC + hippocampus in the primary protocol (the two regions the AAV construct is validated in — §5); NAc shell is measured but NOT perturbed in the primary protocol — this is a named limitation carried, not hidden (see §8, limitation L3).
- **Direction:** coupling ↓ → aversive/autonomic readouts ↓; motor readouts unchanged; cognition non-inferior to the disease-state baseline.
- **Time-of-day:** PLA and autonomic sampling scheduled at BOTH the evening-peak window (the corpus's akathisia suffering peak) and a matched morning control timepoint — an untested region×diurnal interaction is cheap to measure and would otherwise confound a null.

## 3. Model and induction arms (chronic D2-blockade rat)

- **Species/strain:** male Sprague–Dawley (or Wistar, to match Oda), 250–350 g at implant; single-housed from telemetry implant onward.
- **Arm A (primary, program-standard):** continuous osmotic-minipump haloperidol per the **Oda 2015 DSP regimen** (program-verified in P2g §4.0: mini-pump haloperidol, Wistar rats → methamphetamine supersensitivity + striatal DRD2 ↑; PMID 26174132 **[V re-confirmed this session]**), 21 days; exact dose locked from the Oda source protocol at execution (the dose is not stated in the indexed abstract; P2g registered the regimen, not the dose — this is the one induction parameter requiring a source-protocol look-up, not a guess).
- **Arm B (clinical-realism confirmatory, smaller):** risperidone ×28 days — two verified precedents: **Karl 2006** (28-day osmotic-minipump haloperidol AND risperidone in SD rats at EPS-inducing doses, full behavioral phenotyping incl. VCMs + catalepsy; PMID 16697060 **[V]**) and **Fell 2008** (risperidone **0.5 mg/kg/day × 28 d**, female rats, ingestive/body-weight readouts; PMID 18308803 **[V]**) → spec 0.5 mg/kg/day minipump × 28 d as the clinically-real risperidone condition (P2f §4 called for "clinically-real risperidone").
- **Supporting precedent for the 21-d endpoint:** 21-day chronic haloperidol injections in rat produce DA supersensitivity (apomorphine stereotypy ↑, striatal ³H-spiroperidol binding ↑) with **baseline body temperature unchanged** — Lai 1982, PMID 7200179 **[V]** (also the autonomic-readout clean-baseline anchor, §6.2).
- **Controls:** vehicle-minipump, pair-fed to drug-arm intake (antipsychotics reduce intake/weight — Karl 2006/Fell 2008 both show intake effects **[V]**), same handling/surgery/sham-telemetry.
- **Optional sub-arm:** HAL-withdrawal d7 (program S3 interest; only run if Stage 1 chronic is positive — kill K1 forecloses it otherwise).
- **Gate-0 relationship:** the aversion/autonomic/cognition readouts do NOT require Gate-0 (they are not the akathisia pattern); the akathisia-analog dissociation scoring in §6.3 DOES require Gate-0's actometry battery (P2g §4.0). If Gate-0 has not passed, run the gate with readouts 1/2/4 + bar-test only and score the akathisia-analog as pending — the gate is not blocked by Gate-0, but its motor-dissociation evidence is provisional until Gate-0 passes (v1 §7 parallelism note).

## 4. Stage 1 — engagement: nNOS–CAPON coupling-PLA state-change

- **Assay:** in-situ proximity ligation assay for nNOS–CAPON, the exact assay validated for this target by the same lab group (BJP 2020, PMID 32343840: "The level of nNOS–CAPON interaction was determined by co-immunoprecipitation (CO-IP) and proximity ligation assay (PLA)" **[V re-confirmed via PMC full-text abstract this session]**).
- **Design:** four state groups — drug-naïve vehicle; chronic HAL 21 d; chronic RIS 28 d; HAL-withdrawal d7 (optional). n=12/group (§8). Brains collected at the evening window AND a matched morning subgroup (region×diurnal, §2).
- **Regions:** mPFC (ACC+PL), ventral hippocampus (CA1/dentate), NAc shell, ± BLA. Regions are within-animal factors.
- **Quantification:** PLA puncta per NeuN⁺ neuron and integrated puncta intensity per cell; blinded scorer; second antibody pair (nNOS vs CAPON order swapped) as technical cross-check; co-IP on a matched subset as the orthogonal biochemical confirm (BJP 2020 dual-assay precedent).
- **Prediction:** coupling ↑ vs vehicle in ≥1 of the three primary regions (the CMS/stroke precedents both show coupling increases in the disease-relevant state: Nat Med 2014 hippocampus; Stroke 2019 peri-infarct cortex — both abstracts re-confirmed **[V]**, PMIDs 25129479 / 30727847).
- **Fail-safe:** if PLA signal is undetectable or antibody-pair dependent in rat, fall back to co-IP as the primary engagement readout (pre-registered order swap; the gate survives on engagement evidence, whichever assay carries it).

## 5. Stage 2 — orthogonal perturbation convergence (the v1-mandated validation standard)

**Rule (v1 T1-5):** systemic ZLc-002 AND AAV-NOS1AP396-503 **must converge**. Either alone is suggestive; both reproducing the same dissociated profile is the validation standard.

### 5a. Small-molecule arm — ZLc-002, systemic

- **Published systemic dosing (verified — Zhu LJ, Chang L, Shi HJ, Li N. BBRC 2020;523:299-306, PMID 31864709 **[V]**):** in adult ICR mice — **i.p. 40 or 80 mg/kg/day × 14 d**; **i.v. 10, 20 or 40 mg/kg/day × 7 d**; a **3-day protocol already works at 80 mg/kg/day i.p. or 40 mg/kg/day i.v.**; **intragastric (oral) administration is ineffective even at high doses**. nNOS–CAPON disruption confirmed in hippocampus; anxiolytic-like effects in OF/EPM/NSF/LD — note the model animals were **normal adult mice**, i.e. the drug is not intrinsically state-selective (normal-state co-arm consequences in §6.4).
- **Routes of the other papers (abstract-level, re-confirmed **[V]**):** BJP 2020 treated CMS mice **intravenously** during the last week of stress; Stroke 2019 systemically injected ZLc-002 days 4–10 after tMCAO and microinjected Tat-CAPON-12C/ZLc-002 into peri-infarct cortex.
- **PK note:** the developer-lab institutional summary reports ZLc-002 is a **prodrug hydrolyzing rapidly in blood to ZLc-002-1 with ready blood–brain-barrier penetration** (Nanjing Medical University pharmacy-school release on the Nat Med 2014 paper **[V, lab-report grade]** — corroborating but not peer-reviewed-level; carried as such).
- **Rat protocol:** dose-anchored, not dose-assumed — rat PK/exposure at this interface has **no published anchor** (the mouse doses above are the only systemic numbers in the literature). Pre-registered ladder: **i.p. 20 / 40 / 80 mg/kg/day × 7 d** (mouse-validated range, final week of chronic exposure, state-maintained; the 3–7-day verified protocols make the short course feasible). **Dose-locking rule:** the Stage-2 dose = the lowest ladder dose that reduces coupling-PLA in a PLA-only dose-finding cohort (n=6/arm, §8) WITHOUT open-field sedation; IV (10–40 mg/kg/day × 7 d) as the backup route if i.p. tolerability fails; **oral is barred a priori** (verified ineffective in mice).
- **If no dose reduces coupling without sedation:** the small-molecule arm is scored INCONCLUSIVE (recorded, not a kill — §9 sub-rule); the viral arm carries the verdict.

### 5b. Viral arm — AAV-NOS1AP396-503 dominant-negative

- **Construct provenance (verified — Candemir E, et al. Eur Neuropsychopharmacol 2023;67:66-79, PMID 36513018 **[V re-confirmed]**):** stereotaxic **mPFC** injection of rAAV expressing full-length NOS1AP, **NOS1AP396-503** (the nNOS-binding region), or nNOS1-133, in C57BL/6J mice; NOS1AP396-503 expression impaired social recognition and spatial working memory (details §6.4).
- **Rat protocol:** bilateral mPFC + ventral hippocampus stereotaxy, AAV delivered at day −21 relative to minipump implant so expression is mature at the chronic endpoint; controls = scrambled-sequence AAV and AAV-GFP at matched titer/volume. NAc shell stays un-transduced in the primary protocol (limitation L3).
- **Positive-control use of the construct's known liabilities:** the Candemir cognition liabilities (social recognition, SWM) are simultaneously the gate's safeguard targets — the viral arm must show that in the D2-blockade state, uncoupling does not push those tasks below the disease-state baseline (§6.4).

### 5c. Optional disambiguation arm — Tat-CAPON-12C (terminal site)

Hippocampal infusion of Tat-CAPON-12C per Nat Med 2014 (abstract-verified anxiolytic via hippocampal delivery **[V]**; BJP 2020 also treated IV). Included ONLY if Stage 2a/2b disagree (§6 resolution logic); not required for promotion.

## 6. The quadruple readout

### 6.1 Aversion (amplifier-affective primary)
- **PRIMARY: haloperidol-conditioned place aversion.** Verified anchor: haloperidol produces CPA in the CPP/CPA paradigm at **0.8–1.0 mg/kg** (used as the aversion positive/negative-control in Sufka 2014, PMID 24212071: "Rats displayed place aversion … that exceeded that of haloperidol" **[V]**). Spec: acute HAL challenge (0.8 mg/kg s.c., pilot dose-locked) paired with a distinct context across 2 pairings during the final week of chronic exposure (state-maintained), drug-free test 24 h after the last pairing. Outcome of interest: chronically-uncoupled rats show a SMALLER aversion index than chronically-exposed vehicle rats at matched challenge dose.
- **SECONDARY/alternative: conditioned taste avoidance — with a mandatory US-dose validation pilot.** The published haloperidol-as-CTA-US record is dose- and design-bound: haloperidol **0.125–0.375 mg/kg did NOT induce CTA** to saccharin in thirsty rats (Asin & Montana 1989, PMID 2572001 **[V]**), and in Serafine 2012 (PMID 22212241 **[V]**) haloperidol alone at behaviorally active doses was **non-aversive** in their CTA design. Therefore: pre-register a pilot establishing an aversive (US-effective) haloperidol dose before any CTA scoring; an unvalidated CTA null is uninterpretable and cannot feed kill K2. This refines, not contradicts, the P2f register — P2f named CTA as the validated aversive interoceptive signal; the verified dose-boundary literature makes the dose-validation step non-optional.
- **Design note (this card):** CPA is preferred as primary because its haloperidol dose anchor is direct and verified; CTA is retained because interoceptive-illness conditioning is the closer analogue of the terror/nausea-like broadcast layer.

### 6.2 Autonomic (telemetry)
- Implantable radiotelemetry (HR, HRV, core temperature); ≥5-day baseline, continuous through chronic exposure and challenge days. Readouts: challenge-evoked HR/HRV/temperature deltas; corticosterone at challenge (P2f-registered).
- Verified anchor: after 21-day chronic haloperidol, **baseline body temperature is unchanged** while challenge-evoked hypothermic responses are measurable and supersensitivity-linked (Lai 1982, PMID 7200179 **[V]**) — i.e. the temperature channel is not confounded by the chronic exposure itself, and deltas ride on a clean baseline. D2-blockade modulation of thermoregulation is independently documented (haloperidol 1 mg/kg blocks D-fenfluramine hypothermia; Cryan 2000, PMID 10708734 **[V]**).
- No directional prior is registered for HR direction under D2 blockade (human akathisia autonomic broadcast is tachycardia-dominant but the rodent challenge literature is mixed); the readout is pre-specified as delta-from-baseline, direction-free, with evening-vs-morning sampling.

### 6.3 Motor dissociation (the bar-test/catalepsy control)
- Bar-test catalepsy on acute HAL challenge within the chronic state (separate day from CPA conditioning); open-field for sedation catch; akathisia-analog actometry via the Gate-0 battery (Teicher activation-without-ambulation; infrared ≥10 Hz; fluoxetine positive/amphetamine negative controls — P2g §4.0, all program-verified) whenever Gate-0 has passed.
- **Dissociation requirement:** aversion/autonomic benefit must occur WITHOUT a change in challenge catalepsy magnitude and WITHOUT locomotor decline. Catalepsy reduction co-occurring with aversion relief = shared motor/pharmacokinetic mechanism = kill K3 branch.

### 6.4 Cognition safeguards
- **Tasks:** spontaneous alternation (Y-maze, spatial-WM proxy), social recognition (directly-reciprocal social interaction paradigm), novel object recognition (non-social memory control). Judgment standard: non-inferior to the chronically-exposed vehicle baseline (relative-to-state), NOT naïve-sparing.
- **Verified pre-loaded risk (this construct's known liabilities — Candemir 2023 **[V]**):** mPFC rAAV-NOS1AP396-503 in naïve mice impaired **social recognition** and **spatial working memory** (spatial reference memory INTACT; acoustic-startle habituation was impaired for NOS1AP and nNOS1-133 but **NOT** for NOS1AP396-503 — so ASR habituation is NOT a pre-loaded liability of this construct and is dropped from the mandatory battery, kept optional); anxiety-related, exploratory and social-interaction behaviors were unchanged. These two tasks are exactly why v1's F3 flag names the cognitive trade-off; the gate operationalizes it as the cognition guardrail of §9.
- **Mitigation structure carried from v1:** short-course (7-day) systemic dosing; state-selective framing; if the viral arm's benefit requires chronic expression that also degrades cognition, the entry demotes (K3) rather than shipping a cognitively toxic add-on.

### 6.5 Normal-state co-arms (F3 integrity)
- Naïve rats + ZLc-002 (locked dose): expected normal-state anxiolysis-type change (verified in normal adult mice — BBRC 2020 **[V]**), scored as a normal-state surface, not assumed absent.
- Naïve rats + AAV-NOS1AP396-503: expected cognition-type cost (Candemir **[V]**), quantified against the same battery.
- Purpose: the gate's promotion claim is a STATE-SELECTIVE amplifier gain reduction; a benefit that exists identically in naïve animals is a sedative/anxiolytic-class effect without state-selectivity, which is recorded and weighed (it does not by itself kill — the F3 question is the D2-blockade-state direction, not normal-state action — but it removes the "disease-state-recruited substrate" framing and caps the entry at amplifier-adjunct with a polyvalency flag).

## 7. The two-site interface question (v1 T1-5 named; this § is the resolution logic)

**Registered structural map (P2f-registered, primary abstracts re-confirmed this session **[V]**):** NOS1AP recruitment to nNOS is **heterodivalent** — the internal **ExF motif** (the true binder; the nNOS-binding region = **residues 396–503**) plus the C-terminal PDZ motif, which is "neither sufficient nor necessary but stabilizes" (Li LL, et al. J Neurosci 2015;35(19):7349-64, PMID 25972165 — verified verbatim this session). Two labs' perturbation stories are discordant: Zhu lab engages the terminal handle (Tat-CAPON-12C) and a groove-site small molecule; Courtney lab holds the terminal motif is not a binder and the ExF internal region is (P2f §1/§5-F2).

| Perturbation | Site engaged | Mechanism | Site-class |
|---|---|---|---|
| **ZLc-002** | canonical carboxylate-binding groove of the nNOS PDZ domain (GLGF loop Gly21-Leu22-Gly23-Phe24 + Arg79) — docking/mapping-level, no co-structure (P2f-registered; Nat Med 2014 supplement) | groove occupancy blocks whatever docks there — the terminal handle per Zhu lab; the internal ExF pseudoligand per the reconciliation hypothesis | **groove/terminal-side** |
| **AAV-NOS1AP396-503** | internal ExF-region binder (396–503) — dominant-negative sequestration of the nNOS binding face (Candemir 2023 **[V]**: "the nNOS binding region of NOS1AP") | competes endogenous NOS1AP off nNOS via the true-binder face; leaves the terminal contact untouched | **internal ExF-side** |
| Tat-CAPON-12C (optional) | terminal C-terminal 12 aa stabilizing handle (Nat Med 2014 **[V]**) | partial uncoupling via the stabilizing contact | **terminal stabilizer** |

**Why convergence matters (pre-registered logic):**
1. The two modalities are **mechanistically independent** (small-molecule groove occupancy vs viral dominant-negative expression) and engage **different faces** of the same PPI — agreement on both the engagement assay and the behavioral readouts is the strongest non-genetic validation available, and it rules out single-tool artifacts (off-target pharmacology, expression-level artifacts).
2. Convergence **adjudicates the two-lab discordance by construction**: if the groove-site molecule AND the ExF-region dominant-negative both reduce coupling and move the same readouts, then either the internal ExF region docks into the canonical groove (reconciling the two stories — plausible but unproven, P2f §1) or both sites are independently load-bearing for complex stability. Either resolution leaves the PPI as the operative node and legitimizes partial-uncoupling dosing; neither resolution requires the discordance to be settled first.
3. Single-site-only success is NOT promotion: it leaves the discordance live, pins F2 (two-lab binding-site discordance + docking-level-only small-molecule site + single-group anxiolytic line), and caps the entry at Tier-1C-conditional → effectively Tier-2 retention with a named chemistry follow-up (ExF-selective chemistry per P2f §6.1).
4. Divergent behavioral readouts (one perturbation moves aversion, the other only PLA) = the coupling readout is not tracking the operative biology → treat as kill K2-equivalent for the discordant arm and re-adjudicate.

## 8. Power, statistics, animal budget

- **Stage 1 (engagement):** pre-registered contrast chronic-exposure vs vehicle per region; powered for d ≥ 1.2 (the CMS coupling increase was described as substantial/massive — Nat Med 2014 **[V]** — but this is a novel state, so the more conservative d 1.2 is used), α = 0.05 two-sided, 80% power → **n = 12/group** (two-sample t; ~11.9 → 12 with standard correction). Start 14/group for attrition. Four state groups × 14 ≈ 56 rats.
- **Stage 2 (behavior):** primary contrast per perturbation (HAL+perturbation vs HAL+vehicle on the CPA aversion index); powered for d ≥ 1.1, α = 0.05 two-sided, 80% power → **n = 14/group** (d 1.1 needs ≈ 13.7 → 14). Attrition-inclusive (minipump + AAV surgery + telemetry implants).
- **Stage 2 arms (7):** HAL+vehicle; HAL+ZLc-002(locked); HAL+scram-AAV; HAL+NOS1AP396-503-AAV; veh+ZLc-002; veh+scram-AAV; veh+NOS1AP396-503-AAV. ≈ 7 × 14 = 98 rats. Plus RIS confirmatory sub-arm ×2 conditions ≈ 28. Plus PLA-only ZLc-002 dose-finding (20/40/80 + vehicle, n=6 ≈ 24).
- **Multiple comparisons:** per-region PLA = Holm-corrected across the 3 primary regions; one pre-specified primary behavioral contrast per perturbation (no multiplicity inflation on the kill-critical endpoints); cognition guardrails = one-sided non-inferiority tests (margin pre-registered).
- **Total budget:** ≈ 210 rats across both stages (Stage 1 + dose-finding + Stage 2 + RIS sub-arm + normal-state co-arms already inside the 7 arms). Cost band in v1's ladder ("low-moderate — one rat study, published tools") holds.

**Named limitations carried (not hidden):**
- **L1:** no published rat PK/exposure for ZLc-002; the dose-locking-to-PLA rule is the mitigation, and an inconclusive small-molecule arm is a recorded outcome, not a silent drop.
- **L2:** the Oda 2015 minipump dose is not stated in the indexed abstract — one source-protocol look-up required at execution (the only induction parameter not locked here).
- **L3:** NAc shell is measured but NOT perturbed in the primary protocol (the validated AAV construct is mPFC-proven; Candemir 2023 **[V]**). A shell-positive/behavior-negative or shell-negative/behavior-positive pattern is therefore region-decomposed, not target-decomposed — an mPFC/hippocampus-only amplifier conclusion is still informative for the affective layer but must be reported as such.
- **L4:** the akathisia-analog dissociation is provisional until Gate-0 passes (§3).
- **L5:** single-lab provenance of the entire ZLc-002 pharmacology (Zhu-lab line) — the orthogonal-perturbation design is the program's answer, and F2 stays flagged until an independent lab reproduces.

## 9. Kill / promotion conditions (operationalizing v1 T1-5 + P2f §4)

- **K1 (state-engagement kill):** no coupling-PLA (or co-IP) increase under chronic D2 blockade in either drug arm (≥1 of 3 primary regions, Stage-1 negative in BOTH HAL and RIS) → target not engaged by the disease state → dead for akathisia regardless of the anxiety literature. (One drug positive keeps the gate open with the negative-drug condition named.)
- **K2 (causality kill):** coupling ↑ but NEITHER perturbation moves aversion/autonomic readouts while motor readouts stay flat → amplifier not causal → dead. Sub-rule: a single-arm behavioral move with no coupling reduction at the locked dose is scored INCONCLUSIVE for that arm (dose-locking failure, L1), not a kill — the convergent verdict needs both arms interpretable.
- **K3 (confound/trade-off kill):** benefit co-tracks challenge-catalepsy reduction, locomotor decline, or cognition worsening (social recognition / spontaneous alternation / NOR below the disease-state baseline beyond the pre-registered non-inferiority margin) → sedation/motor confound or the F3 cognitive trade-off → demoted to Tier-2/blacklisted.
- **Convergence kill (gate-specific, from §7):** the two perturbations produce discordant behavioral readouts with concordant PLA reduction → the PLA readout is not tracking operative biology → K2-equivalent, two-site question closed as unresolved.
- **PROMOTION:** coupling ↑ in ≥2 of 3 primary regions in BOTH drugs (evening and/or morning window, any consistent pattern) + BOTH modalities reduce PLA AND converge on aversion/autonomic relief + catalepsy unchanged + cognition non-inferior + normal-state surface characterized → **clean Tier-1 amplifier-affective add-on** (with the F2 single-lab flag transferred to the entry's standing record until independent reproduction).

## 10. Verification register — NEW claims introduced by this card **[V]**

| # | Claim | Source checked |
|---|---|---|
| 1 | ZLc-002 systemic dosing in mice: i.p. 40/80 mg/kg/d ×14 d; i.v. 10/20/40 mg/kg/d ×7 d; 3-day protocol effective at 80 i.p. / 40 i.v.; **oral ineffective even at high doses**; adult ICR mice; OF/EPM/NSF/LD; hippocampal nNOS–CAPON disruption confirmed; anxiolytic-like in normal adult mice | PubMed efetch PMID 31864709 (Zhu LJ, Chang L, Shi HJ, Li N. Biochem Biophys Res Commun 2020;523:299-306, doi 10.1016/j.bbrc.2019.12.037) — full abstract |
| 2 | Nat Med 2014: hippocampal nNOS–CAPON; CMS ↑ coupling; small-molecule blockers "rapidly produced anxiolytic-like effects"; Dexras1–ERK mediator; CAPON-125C/20C and Tat-CAPON-12C hippocampal overexpression/delivery | PubMed efetch PMID 25129479 — full abstract (dose not stated in abstract; dosing anchored to #1) |
| 3 | Stroke 2019: coupling ↑ in delayed peri-infarct cortex; AAV-CAPON-125C-GFP microinjected immediately; Tat-CAPON-12C and ZLc-002 microinjected days 4–10; ZLc-002 ALSO systemically injected days 4–10 after tMCAO; uncoupling → dendritic remodeling/spine density/mEPSC ↑ without affecting infarct/neuronal loss/edema | PubMed efetch PMID 30727847 — full abstract |
| 4 | BJP 2020: IV ZLc-002/Tat-CAPON12C during last week of CMS; CORT-hippocampal-infusion model; nNOS–CAPON interaction quantified by **co-IP AND PLA**; CREB–BDNF pathway | Europe PMC PMC7393190 XML (PMID 32343840, doi 10.1111/bph.15084) — abstract + front matter |
| 5 | Heterodivalent map verbatim: NOS1AP PDZ motif does NOT bind nNOS by multiple methods; internal **ExF motif** = novel internal region; C-terminal motif "neither sufficient nor necessary" but stabilizes; two distinct targetable sites; TAT-GESV or ExF-motif-bearing fragments regulate excitotoxic pathways even with C-terminal critical residues mutated | PubMed efetch PMID 25972165 (Li LL, et al. J Neurosci 2015;35:7349-64) — full abstract |
| 6 | Candemir 2023: mPFC rAAV {full NOS1AP; NOS1AP396-503; nNOS1-133} in C57BL/6J mice; **NOS1AP396-503 impaired social recognition + spatial WM; SRM intact; ASR-habituation failure in NOS1AP/nNOS1-133 but NOT NOS1AP396-503**; anxiety/exploration/social-interaction unchanged | PubMed efetch PMID 36513018 — full abstract |
| 7 | Karl 2006: 28-day osmotic-minipump **haloperidol AND risperidone** in SD rats (EPS-inducing doses); ↓ motor activity/exploration, impaired memory, ↑ anxiety; time-course-dependent VCMs + catalepsy; risperidone catalepsy phenotype ≠ haloperidol | PubMed efetch PMID 16697060 — full abstract |
| 8 | Lai 1982: 21-day chronic haloperidol → supersensitivity (apomorphine stereotypy ↑, striatal ³H-spiroperidol binding ↑); **baseline body temperature unchanged**; apomorphine/ethanol hypothermia potentiated | PubMed efetch PMID 7200179 — full abstract |
| 9 | Fell 2008: risperidone **0.5 mg/kg × 28 d** in rats (weight/intake readouts; intake effects documented → pair-feeding rationale) | PubMed efetch PMID 18308803 — full abstract |
| 10 | Haloperidol **0.8–1.0 mg/kg produces conditioned place aversion** (CPA/paradigm negative-control; botanicals' aversion "exceeded that of haloperidol") | PubMed efetch PMID 24212071 (Sufka 2014) — full abstract |
| 11 | Haloperidol **0.125–0.375 mg/kg did NOT induce CTA** to saccharin in thirsty rats (D1 antagonist also negative; SKF38393/quinpirole positive) | PubMed efetch PMID 2572001 (Asin & Montana 1989) — full abstract |
| 12 | Haloperidol alone **non-aversive at behaviorally active doses** in a CTA design (attenuated cocaine CTAs instead) | PubMed efetch PMID 22212241 (Serafine 2012) — full abstract |
| 13 | D2 blockade modulates thermoregulation (haloperidol 1 mg/kg blocks D-fenfluramine hypothermia) | PubMed efetch PMID 10708734 (Cryan 2000) — full abstract |
| 14 | ZLc-002 is a prodrug hydrolyzing to ZLc-002-1 with ready BBB penetration | NJMU pharmacy-school institutional release on the Nat Med 2014 paper (yxy.njmu.edu.cn) — **lab-report grade, carried as such** |
| 15 | Oda 2015 regimen re-confirmation: chronic continuous mini-pump haloperidol, Wistar rats → MAP supersensitivity + striatal DRD2 ↑; ARRB2 ↓ (trend); GRK6/ARRB2 ↑ | PubMed efetch PMID 26174132 — full abstract (program-registered in P2g; re-confirmed; dose not in abstract → L2) |

## 11. Bottom line (3 lines)

1. This gate converts Tier-1C #5 from "amplifier-affective add-on with zero D2-blockade-state data" to a decidable yes/no with published tools: one rat study, three verified readout pillars (CPA at a verified haloperidol dose, clean-baseline telemetry, pre-loaded cognition liabilities), and two mechanism-independent perturbations whose convergence is precisely what adjudicates the program's two-lab interface discordance.
2. The three design upgrades this card adds to v1's sketch: CTA dose-validation is mandatory (verified haloperidol-CTA dose-boundary negatives), the ZLc-002 rat dose is dose-locked to PLA-confirmed coupling reduction rather than assumed (no rat PK exists; verified mouse range i.p. 20–80 / i.v. 10–40; oral barred), and the two-site question is resolved by construction — groove-site molecule + ExF-region dominant-negative agreement = PPI operative, single-site = F2 stays live.
3. Budget ≈ 210 rats in two stages; the cheapest experiment on the ladder (#1 in v1 §7) is now fully specified with its kill conditions pre-registered, and a failed gate kills the nNOS–CAPON axis for akathisia unambiguously without touching the anxiety literature's validity.

---

*Agent-Model: z-ai/glm-5.3-flash · Handoff: sprint-2 task G5 (Tier-1C slot 5 gate protocol → cards/G5-nnos-capon-protocol.md) — file write only, no commit.*
