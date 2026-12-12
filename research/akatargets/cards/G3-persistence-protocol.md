# G3 — Tier-1C slot 3 gate protocol: Gate-0 (activation-without-ambulation validation) + three-arm comparative rescue, with the GRK6 site-mapping prerequisite

**Task:** G3 (sprint 2) · Session akatargets · 2026-11-28
**Executes:** the T1-3 gate in `02-hierarchy-v1.md` §T1-3 and experiment-ladder rows #0 and #4 (§7); supersedes the sketch in `cards/P2g-card.md` §4 in four named ways (§0).
**Inputs used:** `02-hierarchy-v1.md`, `00-context-and-brief.md`, cards P2g (full), P1a (§0.1, States 1/3, §6.3), P1b (rows 3/14, §3.1), P3b (blacklist #27/#29).
**Verification discipline:** program-file facts are cited to their registered PMIDs and were NOT re-verified. Every NEW factual claim introduced by this card is marked **[V]** and registered in §6 (Europe PMC REST, PubMed, vendor pages — checked this session). Design parameters (thresholds, sample sizes, staging, dose selections flagged as protocol choices) are pre-registrable protocol decisions, not literature claims.

---

## 0. Deltas vs P2g §4 (what this protocol changes and why)

1. **Arm B is genetic-only.** P2g's arm B ran the mGlu1-PAM route (SYN119 ± ISRIB/OPHN1 controls) with AAV-GluA2(R)-flip as a sub-arm. Since P3b, both pharmacological routes to the CP-AMPAR substrate are blacklisted (#27 CP-AMPAR pore/removal — F1+F4, FSI suppression and state-trapping; #29 mGlu1 PAM — F3+F4, state-flipping sign and conformational stabilization). The qualifying exchange arm is therefore **AAV-GluA2(R)-flip permanent replacement only**, which additionally bypasses the ~24 h/~72 h re-emergence caveat (Kawa 2022, PMID 35871097 — program record) because replacement is not removal.
2. **UNC9994 availability re-verified — the brief's "synthesis only, not commercial" premise is contradicted.** Current catalog listings exist (§2.3, §6). The operative logistics constraint is lot QC, not synthesis access; both scenarios and their implications are carried (§2.3d).
3. **The GRK6 site-mapping F2 gap is promoted from a named flag to a concrete experiment** (in-vitro + in-cell + in-state) with its own kill conditions (§3). Mapping runs in parallel with Gate-0 and must close before any promotion decision on the node.
4. **Gate-0 is given pre-registered numeric thresholds** (§1.4). P2g defined the pattern qualitatively; a gate without numbers cannot kill.

---

## 1. GATE-0 — Teicher activation-WITHOUT-ambulation (AIW) validation of the haloperidol-DSP rat

### 1.1 Rig and operationalization (≥10 Hz infrared actometry)

Verified specification of the Teicher paradigm (Teicher MH, Klein DA, Andersen SL, Wallace P. "Development of an animal model of fluoxetine akathisia." Prog Neuropsychopharmacol Biol Psychiatry 19:1305–1319, 1995; PMID 8868211 **[V — abstract fetched this session; metrics and doses below are verbatim from it]**):

- Adult rats, **72-h habituation** to the test environment; movement tracked by **infrared motion analysis at 10 readings/s (≥10 Hz) with 0.04 mm resolution**; 90-min post-injection recording in the acute-challenge version. Gate-0 adopts the rig at **≥10 Hz and ≥0.04 mm** and extends the spontaneous-state version to **24-h continuous sessions** (below).
- The six Teicher metrics, grouped by axis:
  - **Activation metrics:** time immobile **↓**; number of position changes **↑**; temporal scaling exponent **↑** (degree the animal is "acting" in its environment).
  - **Ambulation metrics:** total distance traversed **↑**; ratio of forward movements-to-reversals **↑**; spatial scaling exponent **↓** (less complex, more linear movement pattern).
- The operational definition from the source: akathisia = **activation without ambulation**; psychostimulant = activation **and** ambulation. This is the program's standing Teicher criterion (P1a §0.1; 02 §2).

**AIW composite (pre-registration).** Each metric is z-scored against the same-session vehicle group; the **activation composite** = mean z of {−immobility, +position changes, +temporal exponent}; the **ambulation composite** = mean z of {+distance, +forward:reversal, −spatial exponent}. **AIW-index = activation composite − ambulation composite.** All thresholds in §1.4 are defined on these composites; no metric is read alone.

### 1.2 Inductions

- **Primary: haloperidol-DSP rat.** Continuous mini-pump haloperidol in Wistar rats per Oda 2015 (J Psychopharmacol 29:1308–1313; PMID 26174132 **[V — abstract fetched this session]**): chronic continuous HAL → higher locomotor response to methamphetamine and higher striatal DRD2 density (radioligand binding); striatal ARRB2 tended ↓, GRK6/ARRB2 ratio significantly ↑. *The abstract does not state pump dose/duration; the dose/duration is to be copied verbatim from Oda's methods at protocol finalization.* Actometry windows: (i) **exposure day 14** (mini-pump in place); (ii) **withdrawal day 7 and day 14** (pump removed — the supersensitivity window Oda probed with MAP). Primary Gate-0 readout = **withdrawal** (the persistence state the rescue arms target); the exposure window is secondary and distinguishes a persistent state from an acute-occupancy rebound.
- **Secondary/convergence: fluoxetine-akathisia induction** (Teicher 1995, same rig): single s.c. injections of racemic fluoxetine at **10 and 30 mg/kg** (from the verified 0/3/10/20/30 mg/kg series) in drug-naïve rats; 90-min post-injection actometry. This induction carries no D2 machinery — it is the cross-induction convergence test and the assay's in-house positive control (P2g §6.5), not a rescue-arm substrate.
- Strain note (protocol choice): Oda used Wistar, Teicher used Sprague-Dawley (MeSH, both abstracts **[V]**). Gate-0 runs all groups in Wistar so the positive/negative controls re-establish the Teicher pattern in the model strain within the same rig — that is precisely what the control gates in §1.4 are for.
- Sex note: both source paradigms are male (MeSH "Male" in both abstracts **[V]**); Gate-0 is male-only to match the induction literature, with the sex limitation carried to any promotion.

### 1.3 Control predictions (verified from the Teicher 1995 abstract)

- **Positive control — fluoxetine:** prediction = the AIW pattern itself: ↓ time immobile, ↑ temporal scaling exponent, ↑ position changes, **with no significant change** in forward:reversal ratio or spatial scaling exponent ("little effect on locomotion" — verbatim). Quantified gate: activation composite ≥ +0.8 SD with 95% CI lower bound > +0.5; ambulation composite with 95% CI upper bound < +0.5. If fluoxetine fails this in-rig, the assay cannot detect an akathisia pattern → **assay-level kill** (fix instrumentation; no model inference).
- **Negative control — amphetamine:** prediction = activation AND ambulation: ↓ immobility, ↑ temporal exponent, ↑ position changes, **plus** marked ↑ total distance, ↑ forward:reversal, ↓ spatial exponent (verbatim). Quantified gate at d-amphetamine 1.0 mg/kg s.c.: ambulation composite ≥ +1.0 SD with CI lower bound > +0.5, and the amphetamine AIW-index significantly below fluoxetine's (state×metric interaction p<0.01). If amphetamine's pattern is not separable from fluoxetine's, the rig does not discriminate psychostimulant hyperactivity from akathisia → **assay-level kill**.

### 1.4 Pass/fail thresholds for "akathisia-pattern" status (pre-registered)

The haloperidol-DSP state **counts as akathisia-pattern** iff ALL of the following hold at withdrawal (d7 and d14):

1. **Activation leg:** activation composite vs vehicle-exposed controls ≥ +0.8 SD, 95% CI lower bound > +0.5.
2. **Ambulation leg (the "without"):** ambulation composite vs controls with 95% CI upper bound < +0.5 (point estimate may be negative).
3. **Signature concordance:** ≥4 of the 6 metrics show the fluoxetine-signature sign.
4. **Dissociation from psychostimulant pattern:** significant state×metric interaction (mixed model on the six z-scored metrics) separating HAL-DSP from the amphetamine direction (p<0.01).
5. **Persistence:** the pattern is present at both withdrawal timepoints (d7 AND d14) — distinguishes a maintained state from a transient discontinuation rebound.
6. **Control gates (1.3) both pass** in the same rig and strain.
7. **Human-translatable anchor (subset, n=6/group):** 24-h ankle actigraphy (Gardos/Teicher 1992, PMID 1348369; actometric patterns discriminate neuroleptic-induced movement disorders in patients — Janno 2008, PMID 18419829 — program records) shows rest-activity fragmentation (shortened immobility bouts) without increased locomotor distance, i.e., the rodent spontaneous pattern maps onto the patient actometric signature directionally.

**Outcomes.**
- **PASS (1–6 all met):** the haloperidol-DSP state is a validated AIW substrate; the three-arm rescue (§2) is unlocked, adjudicated on the withdrawal state.
- **Exposure-only partial pass (pattern present during exposure, absent at withdrawal):** the model carries an acute-D2-blockade (State-1) pattern, not the persistence lesion; arms may still be run but their promotion claim is capped — the rescue would be State-1-adjacent, not persistence-validated.
- **Model kill (pattern absent at both windows, or activation WITH ambulation at both windows):** the DSP state is either hypoactive/catalepsy-dominated or psychostimulant-like — not an akathisia pattern → the layer's rodent basis collapses for this induction (P2g §4.0); **re-test in the fluoxetine-akathisia induction before any program-level abandonment**; if the fluoxetine induction validates but haloperidol-DSP fails, the three-arm rescue may proceed only as a fluoxetine-model adjudication, and the D2-machinery arms lose their state anchor (the arms presuppose a D2-exposure state; a non-D2 induction tests generalization, not the node).

### 1.5 Power (Gate-0)

n=20/group for the two exposure groups (vehicle-exposed, HAL-exposed; repeated measures across exposure-d14/withdrawal-d7/d14, mixed model with within-subject correlation assumed r≈0.5) → ≈80% power to detect the d=0.8 activation threshold at withdrawal. Control-challenge groups (vehicle, fluoxetine 10, fluoxetine 30, amphetamine 1.0) n=10 each (direction gates; d≥1.5 separations detected at n=10 with >95% power). **Gate-0 total ≈ 80 rats.** Blinding: actometry is automated and pre-registered — no scorer; the pump/withdrawal code is broken only after composites are computed.

---

## 2. THE THREE-ARM COMPARATIVE RESCUE (under Gate-0)

### 2.0 Design logic

- **Layer-internal coexistence (P1b §3.1):** arm A (cell-state Gi restoration) and arm C (receptor-level desensitization restoration) pull opposite on Gi magnitude yet coexist because hM4Di **bypasses the receptor**; the three-arm design makes that resolution measurable rather than asserted: concordance of A+B vs C discriminates cell-state lesion from receptor-level lesion.
- **State/regional annotation (program discipline):** all arms are State-3 (withdrawal/persistent) × **nucleus accumbens core, D2-MSN compartment** × direction as specified per arm. Dorsal-striatum spillover is measured (virus spread + terminal tissue) to police the region restriction that the P1b dorsal-vs-ventral tension (P1b §3.2) demands.
- **Molecular verification BEFORE behavioral scoring (staged; prevents false-negative kills — P2g §4.1).** Stage 1 (n=4/arm): molecular verification cohort. Stage 2 (n=12/arm): behavioral cohort, unlocked only after Stage-1 pass. A Stage-1 failure = arm indeterminate (troubleshoot/re-run), NOT a kill.
- **Endpoints.** Primary behavioral endpoint for every arm = **reversal of the Gate-0 AIW pattern** (activation and ambulation composites return toward vehicle norms) in the withdrawal window — explicitly NOT reversal of cocaine-supersensitivity hyperlocomotion (P4, not akathisia). Co-primary = the normal-state battery (§2.4).

### 2.1 Arm A — D2-MSN Gi bypass (AAV-hM4Di)

- **Construction:** bilateral AAV-hM4Di-mCitrine into NAcore under an iMSN-enriched promoter (A2A-lineage per P2g §2-N5); Drd1a/Drd2 co-stain on Stage-1 tissue to police promoter specificity in NAc core (A2A-promoter specificity is weaker in ventral striatum than dorsal); target ≥60% Drd2+ MSN transduction in the core. Region control: mirrored shell injection cohort (n=6) — shell expression should NOT rescue if the substrate is core-restricted (P1a State-3 region claim).
- **Ligand choice (verified concerns):** CNO is reverse-metabolized to clozapine with clozapine-like interoceptive effects in rats and mice (Manvich et al., Sci Rep 8:3840, 2018; PMID 29497149 **[V]**); CNO/clozapine/compound-21 PK-PD compared in DREADD chemogenetics (Jendryka et al., Sci Rep 9:4522, 2019; PMID 30872749 **[V]**). Protocol choice: **compound 21** as primary ligand (no clozapine back-metabolism liability), with a CNO arm only if dose-plasma-clozapine is verified below behaviorally active levels.
- **Stage-1 molecular verification:** (i) transduction density and cell-type specificity (Drd2 co-stain; Drd1a exclusion count); (ii) ex-vivo activation proof — D2/Gi–GIRK reporter current enhancement or hM4Di ex-vivo excitability suppression in ligand-vs-vehicle slices from Stage-1 animals; (iii) dorsal-striatum absence of expression.
- **Prediction:** ligand-on withdrawal sessions normalize the AIW pattern (activation composite returns toward control) while ligand-off days do not — a within-subject ligand-cycle design doubles the causal contrast.
- **Direction caveat carried:** hM4Di Gi restoration is F3-AMBIGUOUS at the nomination level (P1b row 3: validated withdrawal rescue vs entailed tardive wrong-way). It is admitted here **only as a within-experiment bypass probe**, never as a drug nomination; the tardive wrong-way risk is measured, not assumed, by the normal-state battery's dorsal-striatum probes (catalepsy, apomorphine oral-movement counts).

### 2.2 Arm B — CP-AMPAR exchange, genetic route ONLY (AAV-GluA2(R)-flip)

- **Blacklist rationale (why genetic-only):** pore route = #27 (F1: FSI suppression → dyskinesia/dystonia-like movements; F4: polyamine site = state-trapping pharmacology); mGlu1-PAM route = #29 (F3+F4). The genetic route expresses the edited, Ca²⁺-impermeable GluA2(R)-flip form in NAcore D2-MSNs to permanently re-cap the synaptic AMPAR population — replacing composition, not blocking pores. No SYN119, no NASPM systemic behavioral use; NASPM is retained **ex vivo as a verification probe** (post-replacement synaptic EPSCs should become NASPM-insensitive).
- **Construction:** bilateral AAV-GluA2(R)-flip into NAcore (D2-MSN-enriched promoter as in Arm A); eGFP-vector control; shell-region control as in Arm A.
- **Stage-1 molecular verification:** (i) GluA2 expression level and synaptic localization (biochemical fractionation or super-resolution); (ii) **ex-vivo electrophysiology in NAcore MSNs from chronic-HAL-withdrawal rats: rectification index normalization toward ~1 and loss of NASPM sensitivity of EPSCs** (Kawa 2022 transferable protocol — program record); (iii) single-cell level confirmation targeting the 21% hyperexcitable D2-MSN subpopulation (post-hoc Drd2-identified patched cells — P1a State-3 caveat 3).
- **Prediction:** molecular exchange normalizes the AIW pattern; if the pattern reverses with molecular verification passed, the CP-AMPAR insertion state is the operative lesion of the akathisia-pattern in this model — the first CP-AMPAR-selective behavioral rescue anywhere in the qualifying model (the program's named zero, P1a State-3 caveat 4).
- **What this arm cannot do:** it cannot distinguish "insertion is the lesion" from "normalizing the composition masks the lesion" without the arm-A concordance read; that ambiguity is resolved by the cross-arm logic in §2.6.

### 2.3 Arm C — D2 conformational/arrestin branch (UNC9994 + haloperidol)

- **Mechanism under test:** arrestin-biased D2 partial agonism **without Gi/o effect** (Allen 2011, PMID 22025698 — program record), co-administered with haloperidol (Gi stays blocked; the combination is synergistic in MK-801/Grin1-KD models at 0.25 mg/kg UNC9994 + 0.15 mg/kg haloperidol — Lipina 2024, PMID 39612588 — program record) to test whether the operative lesion is the D2R conformational/arrestin-desensitization state rather than the cell-state Gi level. pAkt-S473 as PD biomarker (Lipina 2024 — program record).
- **Availability (VERIFIED — corrects the sprint brief's premise).** The brief stated UNC9994 is "synthesis only, not commercial." This session's check found **multiple commercial catalog listings**: MedChemExpress HY-117829, CAS 1354030-51-5 (plus HCl salt HY-111385); TargetMol UNC9994 product page; CenMed C09-1184-100; Biorbyt orb1699052 and orb1699052-HCl (orb1687190); Aladdin Scientific (via Biocompare listing) — all **[V, §6]**. UNC9994 is therefore **research-scale purchasable from catalog vendors today**; what does NOT exist is pharmaceutical-grade or clinical supply (it remains a preclinical tool compound — consistent with the program's preclinical ceiling for this node).
- **QC gate (mandatory before dosing, because catalog-grade ≠ primary-source-grade):** identity and purity of the specific lot (¹H-NMR + LC-MS; purity ≥95%); functional re-verification in-house of the defining property — arrestin recruitment partial agonism **with no Gi/o cAMP effect** in a matched BRET/cAMP pair at the working concentration — before any animal receives it. If the lot fails, fallback = sister compound UNC9975 (same class, program record) after the same QC, or collaboration synthesis with the originating lab (see §2.3d).
- **Dosing:** start from the Lipina-combination doses (0.25/0.15 mg/kg — program record), with a small dose-range check (0.1–1.0 mg/kg UNC9994) in the Stage-1 cohort; **non-monotonicity at behavior = the F4 signature → automatic arm-level kill flag** (P2g §4.2 language).
- **(d) Implications of the availability finding.** (i) If procurement is catalog-based (verified state): no chemistry collaboration is on the critical path; the constraint is lot QC and single-lot risk for the behavioral cohort (total requirement is milligram-scale — trivial); repurchase for replicate studies is straightforward. (ii) If the program nonetheless sources from the originators (the brief's premise): a synthesis collaboration dependency, months of lead time, single-batch risk, and no independent QC reference — the protocol would then need to include identity verification of in-house material as a Stage-1 gate regardless. Either way, **the QC gate, not the sourcing route, is the protocol's control point**; the P2g note "UNC9994 purchasable (AdooQ)" is consistent with the verified listings, and the brief's premise is registered as an outdated/incorrect premise in §6.

### 2.4 Co-primary normal-state battery (all arms; naïve rats receiving the identical interventions)

1. **Basal actometry** (24-h infrared, same rig): total distance, immobility, position changes within pre-registered bounds of vehicle (|d|<0.5, CI including 0) — the intervention must not change normal motor output.
2. **Amphetamine dose-response** (0.3/1.0/3.0 mg/kg d-amphetamine, locomotion): curve unchanged — the intervention must not blunt psychostimulant sensitivity globally in the normal state (and, in DSP-exposed arms, the amphetamine challenge doubles as the Oda supersensitivity probe to check that "rescue" is not simply challenge-blunting).
3. **Apomorphine dose-response** (0.1–1.0 mg/kg s.c.; locomotion + oral-movement counts): ED50 unchanged — direct-D2 sensitivity probe; oral-movement counts serve as the tardive-direction sensor.
4. **Haloperidol-catalepsy preservation** (bar test): catalepsy magnitude with the arm intervention on board vs haloperidol alone — unchanged within bounds. This is the F3 analog of Ahmed's RH-spares-L-DOPA-benefit test (Ahmed 2015, PMID 25687550/26043205 — program records): the manipulation must not strip therapeutic D2 blockade.
5. **Conditioned-avoidance preservation (CAR):** with the arm intervention on board, haloperidol must still suppress CAR like haloperidol alone — antipsychotic-efficacy analog (CAR test as the standard preclinical antipsychotic screen — Wadenberg & Hicks, Neurosci Biobehav Rev 23:851–862, 1999; PMID 10541060 **[V]**).
Pass = all five within pre-registered bounds; a single bound breach = arm's nomination fails F3 regardless of the rescue result (the rescue "worked by removing the therapeutic state" interpretation).

### 2.5 Power and staging (rescue phase)

- Stage 1 (molecular verification): n=4/arm × 3 arms (+4 vector-control, +4 ligand-control) — qualitative pass/fail per pre-registered criteria; no behavioral inference.
- Stage 2 (behavior): n=12/arm; 8 groups (arms A/B/C × {DSP-withdrawal, naïve} + DSP-vehicle + naïve-vehicle) = 96 rats; ≈80% power at d=1.15 (two-sided α=0.05) for the pre-registered rescue effect-size assumption; the ligand-cycle (on/off days) within-subject contrast adds power for arms A and C.
- Dual-model requirement for promotion: any surviving arm must be re-run in the fluoxetine-akathisia induction (§1.2) — reversal in BOTH inductions is the promotion bar (P2g §4.2 survival clause and §6.5 convergence criterion).
- **Total protocol (Gate-0 + rescue) ≈ 176–190 rats, one site, ~6 months including AAV expression (4–6 weeks) and the mini-pump schedule.**

### 2.6 Kill conditions (arm-level, layer-level, promotion)

- **Arm A kill (node-family):** molecular pass but AIW pattern persists → the D2-Gi deficit is not sufficient for the akathisia-pattern → GRK6/ARRB2-restoration, RGS9-2, and D2-conformational nominations (all presupposing the Gi-restore direction) demote for the generator axis (P2g §4.2, preserved verbatim in logic).
- **Arm B kill:** molecular exchange verified but pattern persists → CP-AMPAR insertion is not the operative akathisia lesion (its cocaine-craving role does not transfer); successor target = the insertion machinery (P2g §6.1), not the receptors. Molecular failure = indeterminate, not kill.
- **Arm C kill:** no pattern shift at behaviorally verified doses, or shift only WITH catalepsy/EPS worsening or non-monotonic dose-response (F4 signature) → node dies and the PLG/CLG branch retires program-wide.
- **Cross-arm interpretation matrix:**
  - A rescues, B rescues, C fails → cell-state lesion (Gi/excitability) operative; receptor-level conformational branch demoted; the desensitization-restoration vector survives only via the §3 mapping outcome.
  - C rescues, A/B fail → receptor-level desensitization state is the operative lesion; cell-state restoration demoted.
  - A and C both rescue → the layer-internal coexistence (P1b §3.1) is empirically vindicated — both levels are lesions; promotion goes to the arm with the cleaner normal-state profile.
- **Layer-level kill:** ≥2 of 3 arms fail the pattern endpoint while the same manipulations (per published record) DO rescue cocaine-supersensitivity endpoints → the persistence layer is not the akathisia generator; its causal record is phenotype-invalidated. All-three-fail with molecular passes = the stronger form of the same negative.
- **Promotion:** any arm reversing the AIW pattern AND passing the full normal-state battery in BOTH inductions = the layer's Tier-1 nomination (GRK6/ARRB2 axis, if the arm is A or C, or the CP-AMPAR-substrate successor axis if the arm is B), with the §3 mapping status attached as a condition.

---

## 3. THE GRK6 SITE-MAPPING PREREQUISITE (closes the F2 gap before any promotion)

**The gap (program record):** D2R's regulated phosphosites are in ICL3; S317/T318 is the agonist-induced site phosphorylated by GRK2/GRK3, with GRK5/GRK6 siRNA showing no effect on it (Mann 2021, PMID 33859231 — program record); **the GRK6 phosphosites on D2R are unmapped**; Oda 2015 shows the GRK6/ARRB2 ratio ↑ in the DSP state, but which residues GRK6 would (re)phosphorylate — and whether those change in the state — is unknown. Promotion of the node without this map would leave the "restoration VECTOR unresolved" flag permanently open.

### 3.1 In-vitro mapping experiment (no animals)

- **Kinase:** recombinant full-length active human GRK6 — commercially available for kinase assays (e.g., Sigma/Merck SRP5035, active N-terminal 6His-tagged full-length human GRK6; Invitrogen GST-tagged GRK6; AssayQuant GRK6 assay platform) **[V — vendor listings, §6]**. GRK2 and GRK3 run in parallel as **positive controls** (they must produce the verified pS317/pT318 response — workflow validation per Mann 2021).
- **Substrate:** GST-fused D2L-ICL3 (long isoform intracellular loop 3) AND, for conformational context, full-length D2R reconstituted in lipid nanodiscs under four occupancy conditions: vehicle, agonist (quinpirole), antagonist (haloperidol), agonist+antagonist. (Mann 2021's verified finding that antagonist occupancy abolishes agonist-induced GRK2/3 phosphorylation makes the occupancy dimension mandatory — GRK6 may behave differently, and that difference is itself a result.)
- **Readout:** LC-MS/MS phosphoproteomics after TiO2/IMAC enrichment; trypsin + complementary digests (chymotrypsin/AspN) for ICL3 coverage; site-localization scoring; time course 0/5/15/60 min for kinetic rank-order and site stoichiometry.
- **Feasibility precedent:** MS-based mapping of distinct GRK2-vs-GRK6 phosphosite "barcodes" on a GPCR is established — Nobles et al., Sci Signal 4(185):ra51 (2011), PMID 21868357/PMC3415961, mapped β2AR sites phosphorylated by GRK2 vs GRK6 using quantitative proteomics with GRK-selective siRNA **[V]**. The same logic, applied to D2R ICL3, is the experiment.

### 3.2 In-cell confirmation (HEK, no animals)

- SILAC-style or label-free quantification on HEK-D2R cells with GRK6 OE vs GRK6 siRNA (Nobles design), ± quinpirole/haloperidol; confirmed sites must (i) appear in the in-vitro map, (ii) shift with GRK6 expression level, (iii) not be explained by the GRK2/3 site set (dissociation test: mutating S317/T318 must NOT abolish the GRK6-dependent signal).
- **Functional validation of mapped sites:** S→A mutants at each candidate site (± phosphomimetic S→D) in GRK6-overexpressing HEK-D2R → β-arrestin2 recruitment (BRET) and desensitization kinetics (cAMP inhibition recovery). The mapped barcode must connect to arrestin recruitment to be mechanistically meaningful — not merely present.

### 3.3 In-state crosscheck (uses Gate-0 terminal tissue; no extra animals)

- Striatal D2R immunoprecipitation + TiO2 phosphoproteomics from Gate-0 animals: vehicle-exposed vs HAL-withdrawal vs HAL-exposure. Question: do GRK6-tunable sites change in the DSP state (linking the mapping to the Oda 2015 state-change)? This also delivers the node's first **PD marker**: phosphosite-specific antibodies per the Mann 2021 tooling precedent.

### 3.4 Mapping kill conditions

- **K1:** GRK6 fails to phosphorylate D2R ICL3 above background at any site (with GRK2/3 controls active in parallel) → the "GRK6-restoration" vector is substrate-empty; the rescue vector resolves to **ARRB2-expression restoration** (Oda's depleted arm); AAV-GRK6 is dropped from any promotion path and replaced by AAV-ARRB2 as the next rescue-vector test.
- **K2:** GRK6 phosphorylates only the GRK2/3 site set (no distinct barcode) → "GRK6-specific" framing collapses to generic desensitization restoration; node identity downgraded, F2 flag persists, vector still testable but the nomination loses its isoform-specific claim.
- **K3:** barcode exists and is functionally validated in vitro/in-cell, but the in-state crosscheck shows no site change in HAL-withdrawal striatum → the mapping is normal-state-only knowledge; the Oda state-change is not site-explainable → node demotes to Tier-2 with the named caveat.
- **Timing rule:** the mapping (§3.1–3.2) runs in parallel with Gate-0 and MUST be complete before any Tier-1 promotion decision on T1-3 — it is the promotion gate, not the behavioral gate.

---

## 4. Sequencing

1. **Weeks 0–8 (parallel):** rig build-out + control-gate validation (§1.3) → Gate-0-A; AAV production; §3.1–3.2 in-vitro/in-cell mapping; UNC9994 lot QC (§2.3c).
2. **Weeks 8–16:** Gate-0 verdict → if PASS, Stage-1 molecular verification → Stage-2 behavioral rescue; §3.3 in-state crosscheck on Gate-0 terminal tissue.
3. **Weeks 16–24:** fluoxetine-model re-run of surviving arm(s); promotion/demotion verdicts; pre-registered reporting.

---

## 5. Summary table

| Element | Decisive question | Pass | Kill |
|---|---|---|---|
| Gate-0 | Does haloperidol-DSP carry AIW? | 7 pre-registered criteria (§1.4) | Model kill → fluoxetine re-test; assay kill → fix rig; program-level negative if both inducts fail |
| Arm A (hM4Di) | Is the Gi deficit sufficient? | Pattern reverses + normal-state pass | Pattern persists → node-family demotion |
| Arm B (AAV-GluA2) | Is CP-AMPAR insertion the lesion? | Pattern reverses + molecular exchange verified | Pattern persists → insertion-machinery successor |
| Arm C (UNC9994+HAL) | Is the receptor-level desensitization state the lesion? | Pattern reverses + normal-state pass | No shift / F4 signature / catalepsy cost → node dies |
| §3 mapping | Which sites does GRK6 phosphorylate? | Distinct validated barcode + state-change | K1/K2/K3 (§3.4) |
| Layer | Is the persistence layer the akathisia generator? | ≥1 arm reverses pattern in BOTH inducts + normal-state pass | ≥2 arms fail while cocaine-endpoint record stands |

---

## 6. Verification register — NEW claims introduced by this card **[V]**

| Claim introduced here | Source checked this session |
|---|---|
| Teicher 1995 operationalization verbatim: 72-h habituation; infrared 10 readings/s, 0.04 mm resolution; 90-min post-injection window; adult male Sprague-Dawley rats; d-amphetamine 0/0.3/1.0 mg/kg; racemic fluoxetine 0/3/10/20/30 mg/kg s.c.; amphetamine = activation AND ambulation (↓immobility, ↑temporal exponent, ↑position changes, ↑distance, ↑forward:reversal, ↓spatial exponent); fluoxetine = activation with no significant change in forward:reversal or spatial exponent | Europe PMC REST, PMID 8868211 (full abstract, resultType=core) |
| Oda 2015 model verbatim: chronic continuous mini-pump haloperidol, Wistar rats, male; MAP locomotor supersensitivity + striatal DRD2 density ↑ (radioligand binding); ARRB2 tended ↓; GRK6/ARRB2 ratio significantly ↑; abstract states NO pump dose/duration (hence §1.2's "copy from methods" instruction) | Europe PMC REST, PMID 26174132 (full abstract, resultType=core) |
| UNC9994 commercially listed (research scale): MCE HY-117829, CAS 1354030-51-5 (+ HCl HY-111385); TargetMol UNC9994; CenMed C09-1184-100; Biorbyt orb1699052 / orb1687190 (HCl); Aladdin Scientific via Biocompare | [TargetMol](https://www.targetmol.com/compound/UNC9994); [MCE datasheet PDF](https://file.medchemexpress.com/batch_PDF/HY-111385/UNC9994-hydrochloride-DataSheet-MedChemExpress.pdf); [Namiki HY-117829](https://www.namiki-s.co.jp/compound/compound_detail.php?code=HY-117829); [Biorbyt datasheet](https://www.biorbyt.com/download-datasheet/orb1699052); [CenMed](https://cenmed.com/unc9994-c09-1184-100/); [Biocompare/Aladdin](https://www.biocompare.com/11119-Chemicals-and-Reagents/21257034-UNC9994-hydrochloride/) |
| The brief's "UNC9994 = synthesis only, not commercial" premise is contradicted by current listings | Same vendor set as above (registered as a premise correction, per program bibliographic-hygiene practice) |
| CNO is reverse-metabolized to clozapine with clozapine-like interoceptive effects in rats and mice | Manvich et al., Sci Rep 8:3840 (2018); PMID 29497149 (Europe PMC core) |
| CNO/clozapine/compound-21 PK-PD compared for DREADD chemogenetics in mice | Jendryka et al., Sci Rep 9:4522 (2019); PMID 30872749 (Europe PMC core) |
| CAR test as standard preclinical antipsychotic screen | Wadenberg & Hicks, Neurosci Biobehav Rev 23:851–862 (1999); PMID 10541060 (Europe PMC lite) |
| MS-based GRK2-vs-GRK6 phosphosite "barcode" mapping on a GPCR is established (β2AR) | Nobles et al., Sci Signal 4(185):ra51 (2011); PMID 21868357, PMC3415961, DOI 10.1126/scisignal.2001707 (Europe PMC lite + PMC render snippet confirming GRK2/GRK6 siRNA mapping design) |
| Recombinant active full-length human GRK6 is commercially available for kinase assays | [Sigma/Merck SRP5035](https://www.sigmaaldrich.com/MX/en/product/sigma/srp5035); [Invitrogen/Fisher GRK6 GST-tagged](https://www.fishersci.es/shop/products/grk6-recombinant-human-protein-5/10557533); [AssayQuant GRK6](https://www.assayquant.com/products/kinase-assays/grk6) |
| As of this session's search, no published MS map of GRK6 phosphosites on D2R exists (gap still open) | Web search for D2R phosphoproteomics/GRK6 site mapping returned only Mann 2021 (PMC8050214) and UniProt/kinase-portal entries — registered as verified-by-absence, dated 2026-11-28 |

*All other facts (Kruyer 2021 state details, El Hage 2015, Kawa 2022 exchange mechanism, Allen 2011 bias profile, Lipina 2024 combination, Gainetdinov 2003, Ahmed 2010/2015, Donthamsetti 2020, human DSP SNP negative PMID 26251601, blacklist entries #27/#29) are program-file facts carried without re-verification, cited to their registered PMIDs.*

---

## 7. Bottom line

1. Gate-0 is now a numeric, pre-registered gate: six Teicher metrics → two composites → one AIW-index, with fluoxetine (10/30 mg/kg) and amphetamine (1.0 mg/kg) control gates validated in-model before any model inference, and a withdrawal-window persistence requirement that separates the persistence lesion from acute-occupancy rebound.
2. The three-arm rescue keeps P2g's logic but hardens it: genetic-only CP-AMPAR exchange (blacklist-compliant), a CNO-back-metabolism-safe chemogenetic ligand, a mandatory lot-QC and bias-confirmation gate for UNC9994, molecular verification before behavior, and a normal-state battery that measures the F3 risk (catalepsy preservation, CAR preservation, apomorphine/amphetamine curves) instead of asserting it.
3. The GRK6 site-mapping experiment converts the node's standing F2 flag ("sites unmapped, vector unresolved") into a cheap, animal-free experiment with three named kill outcomes that each resolve the promotion vector differently.
4. One verified correction travels with this card: UNC9994 is catalog-purchasable at research scale (multiple vendors, CAS 1354030-51-5); the "synthesis-only" premise is outdated — the binding constraint is compound QC and single-mechanism attribution, not access.

*Agent-Model: z-ai/glm-5.3-flash · Handoff: task G3 (Tier-1C slot 3 gate protocol → cards/G3-persistence-protocol.md) — file write only, no commit.*
