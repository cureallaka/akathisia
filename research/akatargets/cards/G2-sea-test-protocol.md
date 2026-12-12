# G2 — TIER-1C #2 gate protocol: the SEA test for the α1B ICL3–Gq/11 amplifier interface

**Task G2 · akatargets sprint 2 · 2026-11-28 · Gate card for Tier-1C occupant #2 (α1B ICL3–Gq/11 interface decoupler; source card P2a; v1 §3-T1-2, §7 row 2).**
**Inputs:** `02-hierarchy-v1.md` (T1-2 gate sentence; ladder row 2; limitations 7), `P2a-card.md` (interface map §1, tools §2, SEA-test sketch §4), `P3a-reaudit.md` (α1B row; GRK3-RH row), `P3b-blacklist-v2.md` #1/#26, `P2g-card.md` §4.0 (Gate-0 actometry battery). PMIDs as registered in program files except where newly verified — new-claim log in §11.

**Discipline carried:** F1–F4 exclusion filters; single-mechanism-first; **subtype × region × direction** annotation — region = **NAcb SHELL** throughout (the amplifier compartment, S4). Kruyer 2021's supersensitivity plasticity is **NAcore** D2-MSN (PMID 34349226 — verified); its 21-day haloperidol regimen is borrowed here as the *exposure protocol only*, not as a core-plasticity claim. Direction-ambiguous entries are barred from Tier-1: T1-2 is Tier-1C precisely because this gate converts its F2 "direction-unmeasured" flag into a measured, per-arm direction call.

---

## 0. Gate charter — two questions, one pre-registered study

- **Q1 (state-change, primary):** does the α1B ICL3–Gq/11 interface of NAcb-shell MSNs show an exposure/withdrawal-dependent **coupling-gain state** under chronic antipsychotic exposure? This is the program's central zero: no in-vivo state-change of this interface has ever been measured under antipsychotic exposure (P2a §1; v1 limitation 7). Binding Bmax is the wrong variable; **coupling gain** is the hypothesis.
- **Q2 (rescue, gated):** once the state question resolves (in either direction — see §7), does **receptor-directed decoupling** (TAT-α1B-ICL3 decoy) rescue an akathisia-relevant phenotype at behavioral cost parity?

**Fixed design requirement (P2a §0):** receptor-directed, not transducer-directed. Global Gq/11 inhibition stays blacklist #1; FR900359 is admitted **in-slice only**. GRK3-RH is admitted **ex-vivo only** (blacklist #26; §5). The only product-shaped rescue agent in this study is the TAT-α1B-ICL3 decoy.

---

## 1. Measurement instrument — CKAR3 (verified spec)

**What CKAR3 is (Yahiro, Bayless-Edwards, … Mao, Zhong 2025, Nat Commun 16:6378; PMID 40640216; PMC12246085 — full text verified this sprint):**
- A genetically encoded **fluorescence-lifetime (FLIM) PKC-activity sensor** — PKC is the major downstream effector of the Gq pathway (Gq→PLCβ→DAG/IP3→PKC). CKAR3 reports **PKC phosphorylation flux**, not PKC abundance, not the G protein itself.
- Construction: CKAR2 scaffold (FHA1 phosphopeptide-binding domain + PKC substrate sequence, phosphorylation site **T416**) rebuilt as a lifetime-only FRET sensor with donor **mEGFPΔ** and dark acceptor **cp-sREACh** (tAKARβ-type framework). Lifetime dynamic range ΔLT ≈ 0.43: **>10× vs CKAR2, ~5× vs any tested PKC sensor**. Two-photon excitation of mEGFP (~920 nm); TCSPC lifetime readout is insensitive to expression level, z-drift, and pH 6–8.5.
- Kinetics: τon ≈ 2.6 s / τoff ≈ 24 s at 37 °C (hM3D puff assay); in-vivo behaviorally evoked τon ≈ 4 s / τoff ≈ 14 s. Seconds-scale — adequate for evoked-flux pharmacology in slices.
- Non-perturbing: mEPSC amplitude/frequency, PPR, AMPA/NMDA ratio, sAHP regulation all unchanged by expression (paper-verified).
- **Specificity controls (paper-verified, mandatory in this protocol):** **mutCKAR3 (T416A)** = phosphorylation-deficient negative control — run as a routine sub-cohort, not once; **Gö6983 1 µM** reverses responses (multi-isoform PKC); no response to NE (PKA) or insulin (Akt); maximal calibration = **PDBu 1 µM + ionomycin 1 µM** at slice end (sensor-function check that survives downstream-of-Gq blocks); basal PKC is partly **muscarinic** (scopolamine-sensitive; mGlu1 antagonist JNJ16259685 had no effect on basal in cortex — but shell mGlu1/5-HT2A collaterals must be gated here, not assumed absent); in-vivo basal lifetime set-point is cell- and region-specific and stable week-to-week (supports within-animal longitudinal reads).
- **Delivery (paper-verified):** **AAV2/1**, promoter **hSyn** (pan-neuronal) or **CAG-FLEX** (Cre-dependent) — both routes exist in the deposited constructs; plasmids **deposited to Addgene**; expression imaged **20–25 days post-infection** in the paper's cortex work.
- **What CKAR3 does NOT report:** the receptor–Gα contact interface itself. The SEA test's *interface attribution* comes entirely from the drug gates (§4); CKAR3 is the flux instrument, the gates are the attribution. Every headline number must therefore be reported as "gated ΔPKC flux", never as "α1B-Gq coupling" unqualified.

---

## 2. Arms and timeline (Part A — the state question)

| Arm | Drug state | Timeline | Part-A n | Notes |
|---|---|---|---|---|
| A1 **acute** | haloperidol day 1 | first exposure day | 10 | acute-occupancy state (S1-flavored) |
| A2 **exposed** | haloperidol day 21 | 21 d on drug | 10 | continuous-exposure state |
| A3 **withdrawal** | haloperidol d21 **+7 d** | 7 d after pump removal | 10 | the G2-specified withdrawal arm |
| V1–V3 | **vehicle**, matched timelines | d1 / d21 / d21+7d | 10 each | time-matched controls |
| Probe cohort | shell AAV-GRK3-RH vs AAV-scramble-RH | sliced at A1 and A3 | 8/genotype | ex-vivo only (§5) |
| Sub-cohort | mutCKAR3 (T416A), vehicle + A2 | — | ~8 | sensor-artifact control per CKAR3 paper |
| Optional | NAcb-**core** mirror (A2, A3) | — | 6/arm | pre-registered secondary: tests shell-specificity of the flux state (S4 vs S3 disambiguation) |
| Optional | longitudinal same-animal reads (A1→A2→A3) | — | reduces A1–A3 n | licensed by the paper's week-to-week basal stability; expression set-point per cell is a built-in control |

- **Exposure regimen:** haloperidol **osmotic minipump 2 mg/kg/d ×21 d** (P2a-registered as the Kruyer-2021 supersensitivity regimen; PMID 34349226) — fallback 1.5 mg/kg/d i.p. ×21 d (Cahir 2004, PMID 14534772) only if minipump logistics fail; **never mix regimens across arms**.
- **AAV timing:** shell AAV-CKAR3 surgery at **t−21 d** relative to drug start (expression maturity per the paper's 20–25 dpi window), then minipump, then A1/A2/A3. Bilateral NAcb shell targeting per Franklin–Paxinos atlas (finalize exact coordinates at protocol-signing: approximately AP +1.3 to +1.5, ML ±0.5–0.7, DV −4.2 to −4.6 relative to bregma; verify against atlas before surgery; post-hoc targeting verification by fluorophore distribution in fixed tissue — mis-targeted animals excluded by a pre-written criterion).
- **Sex balance 50/50; the optional 72-h satellite inside A3** (P2a's supersensitivity window note) is pre-specified before unblinding.
- Cell-type attribution: hSyn primary; **Drd1a-Cre/Drd2-Cre × CAG-FLEX-CKAR3** split as optional attribution arm (P2a §4, "MSN subtype" annotation requirement).

---

## 3. Evocation modes and specificity gating (per arm, ex-vivo slice FLIM)

**Evocation (each slice assigned one mode; mode order randomized across slices):**
1. **Methoxamine puff** — α1A/B/D agonist, the accumbens-validated agonist (Aono 2015, PMID 25438092; Saigusa 2012, PMID 22617026). Slice concentration confirmed against published α1 slice pharmacology before protocol-signing.
2. **NE puff** — endogenous transmitter (α2 is Gi-coupled and should not drive PLCβ-PKC directly; the prazosin gate makes this empirical rather than assumed).
3. **Optogenetic activation of the A2/NTS-derived shell NE input** — the physiological release mode (program ground truth: A2/NTS, not LC, supplies shell NE; LC-faucet is falsified at drug level).

**Gate ladder (parallel slices per evocation mode; readout = evoked Δlifetime amplitude per cell, animal-level means):**

| Gate | Agent | Question answered |
|---|---|---|
| G-α1 | **prazosin** pre-block → re-test | α1-dependent fraction (total adrenergic flux) |
| G-α1B | **cyclazosin** pre-block → re-test | **α1B fraction** (the target's own gate) |
| G-α1A | **5-methylurapidil** pre-block | α1A contribution |
| G-α1D | **BMY 7378** pre-block | α1D contribution |
| G-Gq | **FR900359 in-slice** pre-block (blacklist #1 route — slices only) | Gq/11-PLCβ-dependence; functions as the **positive control for the Gq-mediated character of the flux** — flux must be FR-sensitive to enter the primary readout. Post-FR **PDBu+ionomycin** response = the sensor-function positive control (proves FR did not artifactually silence the sensor) |
| G-decoy | **TAT-α1B-ICL3 decoy pre-incubation vs TAT-scrambled vs TAT-K→Q** | interface-dependent fraction (the receptor-directed attribution gate) |
| G-M | scopolamine (optional) | muscarinic collateral fraction of the evoked flux (CKAR3-verified tool) |

- **Primary pre-registered readout:** the **prazosin- AND cyclazosin- AND decoy-triple-sensitive component** of the evoked Δlifetime amplitude — the "α1B-interface flux", per arm.
- **Secondary (required):** the **subtype decomposition** resolves the program's F2 geometry tension — is the shell flux α1B-dominant (Drouin-2002-shaped behavioral necessity) or concomitant-α1A+B+D-required (Aono-2015-shaped efflux geometry)? This decomposition is a deliverable of the gate, not an afterthought (P2a §5).
- **Direction rule:** pre-registered hypothesis = interface flux **UP** in A2 and/or A3 vs A1 and vs vehicle-matched controls. A **suppression** result is not a kill and not a discard — it is a legitimate direction call that re-routes the intervention logic; report it, never collapse it (subtype×region×direction discipline).

---

## 4. The GRK3-RH ex-vivo probe arm (probe tooling only — blacklist #26)

**Ruling and harmonization note:** P3a killed **GRK3-RH Gq scavenging as product** (strips M1/5-HT2A/mGlu1 Gq in the same cells; GRK3 striatum-LOW; inherits the antimuscarinic tardive flip) and ruled it "retained only as ex-vivo probe tooling inside the SEA test" (blacklist #26). **The in-vivo AAV-GRK3-RH rescue arm named in P2a §4 and echoed in v1 §7 is hereby RESCINDED by the blacklist ruling; the rescue arm is the receptor-directed TAT-decoy, and the required catalepsy control transfers to it.** This card is the G-series resolution of that inconsistency.

**Probe execution:** shell **AAV-GRK3-RH vs AAV-scramble-RH** (Ahmed 2015 constructs, PMID 26043205 — the one in-brain-validated kinase-independent Gq-scavenger tool on record; RH binds striatal Gq). Slices at A1 and A3. Question: does GRK3-RH **blunt the α1B-interface flux** — corroborating the FR900359 gate that the flux is Gq/11-PLCβ-derived and interface-competent?

**Expected collateral (documented, not a confound):** GRK3-RH should also blunt M1/5-HT2A/mGlu1-evoked fluxes in the same transduced cells — that breadth is exactly why it is probe-only and never therapeutic. **Probe failure mode:** if FR abolishes the flux but GRK3-RH does not, the flux's Gq/11 attribution is suspect → **attribution-negative** outcome (§9 attribution-fail rule), not target-establishment and not a tool-free kill.

---

## 5. TAT-α1B-ICL3 decoy — design constraints

**Contact patch (Wu 1995, PMID 7730363; Greasley 2001, PMID 11585821):**
- **ICL2 hydrophobic anchor:** **Val147, Leu151** (markedly impaired inositol-phosphate production when mutated; localized to receptor–Gα interaction).
- **ICL3 basic patch:** **Lys240–His252** — the Gαq/11-selective determinant (dispensable for Gα14/Gα16).
- Refinements to honor: **Arg254, Lys258** (Greasley Gq-contact residues); Tyr217–Val219 is a shared Gαq/14 contact — optional extension, not core.

**Geometry options (design-needed; no published α1B-ICL3 decoy exists — P2a flag):**
- (i) **Single chimeric peptide:** ICL2 segment (~residues 143–155, containing Val147/Leu151) linked to the ICL3 patch (240–254/258); **linker geometry is unvalidated** — the contact patch is conformational, so the composite is a hypothesis, not a solved structure.
- (ii) **Two co-delivered fragments** (ICL2-anchor peptide + ICL3-patch peptide).
- Both variants must pass the ex-vivo decoy gate (G-decoy, §3) before any in-vivo use; the winning variant carries forward.

**Controls:** **TAT-scrambled** (same composition, reordered) and **TAT-K→Q** (Lys→Gln across the basic patch — size-preserving charge removal, interface-negative by Wu/Greasley determinants). mutCKAR3 animals carry the sensor-side control.

**TAT-fusion:** N-terminal TAT (YGRKKRRQRRR); in-vivo precedent = the D1–D2 heteromer interface peptide (Hasbi 2014, PMID 25063849 — TAT-fused intracellular GPCR-interface peptide active in brain).

**D-amino-acid option:** all-D or D-retro-inverso conversion for proteolytic stability — anchored on a verified L→D conversion study of a TAT-analog cell-penetrating peptide showing the conversion changes **proteolytic stability, endocytic uptake AND endosomal escape** (JBC 2017;292:847-861; PMID 27923812): stereochemistry rewrites biodistribution, so this option requires its own empirical mapping, not assumption.

**Stapling option:** i,i+4 hydrocarbon staple to fix the contact-patch conformation — **rationale-only flag:** no verified BBB-penetrant PPI-decoy precedent for a GPCR intracellular loop was located this sprint (verification gap recorded in §11). **F4 scope note:** decoy-side chemistry (staple/D-aa) fixes the *ligand*, not the *target* — it is orthosteric competition at a protein–protein surface and does not implicate target-side allosteric conformational stabilization.

**Numbering flag (P2a):** residue numbers follow hamster α1B (Cotecchia/Simon era); **BLAST-align human ADRA1B and report both numberings** in the final sequence definition before synthesis.

**Pre-requisites before Part B:** (i) ex-vivo decoy-sensitivity gate passes (decoy blunts interface flux at predicted brain concentrations; scrambled/K→Q do not); (ii) **brain-penetration pilot** (LC-MS/MS brain/plasma at intended dosing); (iii) acknowledgment that **no published PK exists for any α1B-ICL3 peptide** — dosing is design-needed, not literature-derived.

---

## 6. Part B — behavioral rescue arm (runs only after Q1 resolves)

**Trigger:** Q1 resolved in either direction. (i) If Q1 **positive** (state-change present and interface-attributed), Part B tests rescue of the state-marked phenotype — the strongest-possible configuration. (ii) If Q1 **negative**, Part B still runs as the **kill-completion arm** (decoy only, no state biomarker), because the v1 kill requires BOTH no-state-change AND no-rescue-without-motor-cost.

**Phenotype and endpoints:**
- **Preferred pattern endpoint (where infrastructure exists):** the **Gate-0 Teicher actometry battery** (≥10 Hz infrared tracking; akathisia signature = **activation WITHOUT ambulation** — time immobile ↓, position changes ↑, temporal scaling exponent ↑, with total distance NOT co-elevated; fluoxetine positive control, amphetamine negative control; Teicher 1995, PMID 8868211; P2g §4.0).
- **Fallback/exploratory anchor:** the **Nagaoka triple** (chronic-haloperidol state: ↑ stereotypy, ↑ locomotion, ↓ immobility; Nagaoka 2023, PMID 36522124) — explicitly labeled **P3**: it is activation-with-ambulation-mixed, and no rodent akathisia model is validated (Sachdev & Brüne 2000, PMID 10781691). Mixed endpoints are never collapsed into one "akathisia" score.
- **Motor-cost bar (required controls, NOT success endpoints):** haloperidol **catalepsy bar test unattenuated**; basal locomotion unblunted; rotarod intact; sucrose preference intact (P2a normal-sparing battery). Decoy benefit that co-tracks catalepsy attenuation or hypolocomotion = **F3-confound → reclassification as generator/EPS-level action, not amplifier rescue**.

**Design:** worst-flux arm (whichever of A2/A3 carried the maximal interface flux state); four arms — **TAT-decoy, TAT-scrambled, TAT-K→Q, vehicle**; rat-native platform if the mouse behavioral anchor is weak (P2a's rat confirmatory clause). Daily systemic dosing through the withdrawal window; dose from the PK pilot (§5).

---

## 7. Power, statistics, pre-registration

- **Unit of analysis = animal** (cells nested within animal; mixed-effects model; per-cell amplitudes averaged before contrasts; reporting at cell level as supplementary).
- **Pre-registered state-change threshold:** ≥**1.5-fold** interface-flux amplitude change (A2 and/or A3 vs A1, AND vs vehicle-matched), two-sided α=0.05, power 0.8.
- **Pilot:** n=6/arm at A1 to estimate animal-level CV; with CV ≤25% a 1.5× change gives d≈1.6 → **n=10/arm is sufficient**; CV 30–40% → recompute (≈13–15/arm); **cap 15/arm**, beyond cap → declare the measurement infeasible and escalate — never silently publish an underpowered null.
- **Part-A totals:** 60 (A1–A3 + V1–V3) + probe 16 + mutCKAR3 ~8 ≈ **84 mice** (+15% AAV-targeting attrition ≈ 97 received).
- **Part B:** pilot n=6/arm; final n=12/arm × 4 = 48 for a pre-registered d≥1.2 on the akathisia-pattern index; primary family = {decoy vs scrambled}; secondary family = {decoy vs vehicle; decoy vs K→Q}; Holm correction within family.
- **Rigor:** OSF pre-registration; slice→gate randomization; outcome coding blinded to drug state; no unblinded interim efficacy peeking (adaptation limited to the pre-registered n rule).

---

## 8. Kill conditions and outcome tree (from v1 / P2a §4)

1. **KILL (target demoted):** no state-change (interface flux superimposable across A1/A2/A3 in haloperidol vs vehicle) **AND** no rescue without motor cost → the α1B amplifier role is dead at this node; the amplifier axis demotes to **α1A–RGS2 glue** or non-adrenergic amplifier nodes (KOR-p38, nNOS–CAPON — other cards). A decisive negative for the adrenergic-amplifier branch is itself a program asset (P2a §6.4).
2. **State-change WITHOUT rescue:** gain-up confirmed, causality unproven → **Tier-2** with named caveat (state-selective flux signature retained as a biomarker for the α1A-glue sibling and §6-SURPASS state-gated design).
3. **Rescue WITHOUT state-change:** interface engaged in the phenotype but not state-tuned → **Tier-2**, reagent-route entry.
4. **Full establish (D1):** state-change + interface-attribution (cyclazosin/decoy gates) + rescue with intact normal-state battery and no catalepsy cost → **T1-2 → clean Tier-1**; the F3 incentive-gain flag is then resolved into subtype/behavior gating, not eliminated.
5. **Attribution-fail (no kill):** FR/GRK3-RH disagreement, or a decoy gate that fails while cyclazosin passes → tooling problem, not a target verdict; re-audit reagents and re-run gating before any decision (F2-reagent vs F2-target separation).

---

## 9. Program-rule compliance checklist

- **F1:** no global Gq inhibition anywhere in-vivo (FR900359 slices-only, blacklist #1 respected); GRK3-RH ex-vivo only (blacklist #26); the decoy is receptor-directed by construction (only α1B-activated Gq addressed).
- **F2:** the gate exists to convert the F2 zero (no in-vivo state measurement) into measured per-arm data; the tripartite-vs-α1B geometry tension is a required deliverable; tool failures are separated from target failures.
- **F3:** per-arm subtype annotation (acute/exposed/withdrawal); motor-cost bar as control-not-endpoint; the α1B incentive-gain trade-off (α1B-KO abolishes psychostimulant reward with normal basal DA — Drouin 2002, PMID 11923452) is carried by the normal-sparing battery, not assumed away.
- **F4:** decoy = orthosteric competition at a PPI surface (clean); decoy-side stapling/D-aa chemistry is ligand engineering, not target allostery; the α1A–RGS2-glue sibling's F4 flag stays on its own card.
- **Single-mechanism-first:** one interface, one decoy mechanism, one flux instrument — no bundled mechanisms admitted into the verdict.

---

## 10. Bottom line

The SEA test as specified here is one pre-registered study that (i) measures, for the first time, an in-vivo state-change of the α1B ICL3–Gq/11 interface under chronic antipsychotic exposure — CKAR3 makes the coupling state measurable (PMID 40640216), (ii) attributes it to the α1B interface with a full specificity gate (prazosin / cyclazosin / 5-methylurapidil / BMY-7378 / in-slice FR900359 / TAT-decoy vs scrambled vs K→Q), (iii) uses GRK3-RH strictly as an ex-vivo probe per blacklist #26, and (iv) only then, and only per the outcome tree, runs the gated behavioral rescue with the catalepsy bar and normal-sparing battery. No state-change AND no rescue = kill; either alone = Tier-2 with a named caveat; both = clean Tier-1.

---

## 11. Verification log — NEW claims introduced by this card

| Claim | Source checked (web-verified this sprint) |
|---|---|
| CKAR3 = lifetime-only FRET PKC-activity sensor (mEGFPΔ donor/cp-sREACh dark acceptor; T416 phosphorylation site; mutCKAR3 T416A negative control; PDBu 1 µM + ionomycin 1 µM maximal calibration; Gö6983 1 µM reversal; no PKA/Akt response; ΔLT ≈0.43, >10× CKAR2, ~5× vs any tested PKC sensor; τon ≈2.6 s/τoff ≈24 s at 37 °C, τon ≈4 s in vivo; mEPSC/PPR/AMPA-NMDA/sAHP unaffected; basal PKC partly muscarinic, scopolamine-sensitive, mGlu1-negative in cortex; week-to-week basal stability) | [Nat Commun 2025;16:6378 — PMC12246085](https://pmc.ncbi.nlm.nih.gov/articles/PMC12246085/) (PMID 40640216) |
| CKAR3 delivery = AAV2/1, hSyn or CAG-FLEX promoter; plasmids deposited to Addgene; in-vivo expression imaged 20–25 days post-infection | [Nat Commun 2025;16:6378 — PMC12246085](https://pmc.ncbi.nlm.nih.gov/articles/PMC12246085/) (PMID 40640216) |
| Kruyer 2021 = Mol Psychiatry 26:6159-6169 (PMID 34349226); the supersensitivity plasticity it reports is **NAcore** D2-MSN (21% subpopulation; CP-AMPAR; hM4Di restoration) — shell inference excluded | [EuropePMC PMID 34349226](https://europepmc.org/article/MED/34349226) |
| L→D amino-acid conversion in a TAT-analog cell-penetrating peptide changes proteolytic stability, endocytic uptake and endosomal escape (D-aa option anchor + biodistribution caveat) | [JBC 2017;292:847-861 — PMID 27923812](https://pubmed.ncbi.nlm.nih.gov/27923812/) |
| Stapled-PPI-decoy option: no verified BBB-penetrant GPCR-loop decoy precedent located this sprint — carried as rationale-only design option | verification gap recorded in this card |

All other statements trace to program-registered facts (00/02/P2a/P3a/P3b/P2g) and are not re-verified per program rules.

---

*Agent-Model: z-ai/glm-5.3-flash · Handoff: task G2 (SEA-test gate protocol → cards/G2-sea-test-protocol.md) — file write only, no commit.*
