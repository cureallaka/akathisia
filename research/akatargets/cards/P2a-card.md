# P2a-card — α1B ICL3–Gq/11 interface decoupler

**Target ID:** P2a · **Axis:** Amplifier (adrenergic gain on the aversive/autonomic components) · **Locus:** NAcb shell medium spiny neurons + accumbal NE/DA terminals; extensions BNST/amygdala · **Direction:** reduce coupling GAIN without deleting the receptor or blocking Gq globally · **Status:** amplifier/expression-control candidate, NOT proven generator (program ground truth 00 §2a).

**Standing caveat carried from program:** "more NE ⇒ more akathisia" is falsified at drug level (mirtazapine/mianserin raise NE and work); LC-faucet suppression is dead. Amplifier-axis entries must act POSTSYNAPTICALLY at the α1–Gq effector level — which is exactly what this target is.

---

## 0. Fixed design requirement

**RECEPTOR-DIRECTED, NOT TRANSDUCER-DIRECTED.** Global Gq/11 inhibitors (FR900359, YM-254890) are blacklist #1 (F1+F2: every Gq input — M1, 5-HT2A, mGlu1, α1A — in every cell; low oral/brain exposure; Schlegel 2021, program 03 §C.1). Any product on this target must compete at the α1B receptor surface (its ICL2/ICL3 Gα-contact patch), so that only α1B-activated Gq is addressed. A transducer-directed Gq scavenger (GRK3-RH) is admissible **only as a region-scoped probe**, never as the product: within the same shell cells it would also strip M1/5-HT2A/mGlu1 Gq signaling.

---

## 1. Interface/residue-level map

**Contact patch = ICL2 (hydrophobic N-anchor region) + ICL3 (basic cluster), jointly specifying Gαq/11 coupling.** Residue numbers follow the α1B-AR sequence of the Cotecchia/Simon-lab papers (hamster α1B; human ADRA1B ortholog numbering may shift a few residues — flag for any synthesis step).

**Gα-subtype discrimination (Wu D, Jiang H, Simon MI 1995, JBC 270:9828-9832; PMID 7730363)** — site-directed mutations of α1B-ICL3 tested against all three Gq-class α subunits:
- **Lys240→His252**: required for **Gαq/11** activation; dispensable for Gα14 and Gα16. This 13-residue basic/aromatic stretch is the Gαq/11-selective determinant — the core of the target.
- **Tyr217–Val219** (N-terminal segment of the loop, ending at Asn226): required for BOTH Gαq/11 and Gα14 (partial Gα16) — a shared contact, N-terminal to the cluster.
- **Gα14** needs a second segment at the loop's C-terminus from **Ser278**, containing a **BBXXB basic motif** critical for Gα14 but not for Gα16 or Gαq/11 — the proof that the Gq-class Gαs read different receptor surfaces.

**Gq-contact refinements (Greasley PJ, Fanelli F, Scheer A, Abuin L, Nenniger-Tosato M, DeBenedetti PG, Cotecchia S 2001, JBC 276:46485-46494; PMID 11585821)** — all 23 basic + conserved hydrophobic cytosolic residues mutated; of these, only **Arg254 and Lys258 in ICL3**, **Lys291** (cytosolic extension of helix 6), and **Val147 + Leu151 in ICL2** markedly impaired inositol-phosphate production. Modeling (rhodopsin-homology) localizes **Arg254/Lys258/Leu151 as directly involved in receptor–Gα interaction/G-protein activation**, whereas h3/h6-extension residues govern the receptor's own activation machinery. Net contact-patch definition for the decoupler: **ICL2 {Val147, Leu151} + ICL3 {Tyr217–Val219; Lys240–His252; Arg254, Lys258}** → the decoy peptide is a composite spanning **Lys240–Arg254/Lys258 (~15–19 aa)**, with a Lys/Arg→Gln scrambled version as interface-negative control.

**Structural frame:** α1B-AR has a ligand-recognition crystal structure (PMID 35046410, 2022) but **no α1B–Gαq complex solved**; the transferable fold template is the **α1A-AR–Gq cryo-EM pair (A61603- and epinephrine-bound)** (Su M, Wang J, Xiang G, Do HN, Levitz J, Miao Y, Huang XY 2023, Nat Commun 14:4819; PMID 37563160) — which also engineered subtype-determinant swaps (α1A mutants unresponsive to A61603; α1B mutants made A61603-responsive), proving α1-specific interface residues are movable design material.

**Brake-side contrast (the mechanistic asymmetry that makes α1B the amplifier isoform):** RGS2 binds **directly and selectively to the α1A-AR ICL3** (RGS2 N-terminus required; **Lys219, Ser220, Arg238** in α1A-ICL3 essential), recruited by the *unstimulated* receptor, GAP-independent inhibition of receptor + Gq/11 signaling; **RGS2 does NOT bind α1B or α1D, and RGS16 binds no α1** (Hague C, Bernstein LS, Ramineni S, Chen Z, Minneman KP, Hepler JR 2005, JBC 280:27289-27295; PMID 15917235). So: **α1A carries a tethered brake; α1B has none.** A receptor-directed decoupler on α1B is therefore *adding* a negative regulator that α1B lacks; the α1A–RGS2 glue is the *strengthen-what-exists* sibling (separate card).

**Accumbens compartment map (in-vivo microdialysis, freely moving rats):**
- α1 receptors in NAcb act at two sites: **presynaptic on NE terminals** (inhibit NE efflux → disinhibit DA) and **postsynaptic on DA terminals** (inhibit DA efflux); α2 plays no major role in accumbal NE/DA efflux (Saigusa T, Aono Y, … Koshikawa N, Cools AR 2012, Eur J Pharmacol 688:35-41; PMID 22617026) — consistent with the program's α2-vs-α1B separation.
- Intra-accumbal methoxamine (α1A/B/D agonist) ↓ accumbal DA efflux; **each of 5-methylurapidil (α1A), cyclazosin (α1B), BMY 7378 (α1D) counteracted it — concomitant, not separate, activation required** for the efflux readout (Aono Y, Taguchi H, … Koshikawa N, Cools AR 2015, Behav Pharmacol 26:73-80; PMID 25438092). Geometry caveat kept visible below (F2).
- **Behavioral-gain anchor:** α1B-KO mice show dramatically decreased psychostimulant/opiate hyperlocomotion, sensitization and reward (CPP/oral preference) with **normal basal dopaminergic transmission (tissue levels, D1/D2 autoradiography, D1-agonist response intact) and normal responses to novelty, saline, scopolamine** (Drouin C, Darracq L, Trovero F, Blanc G, Glowinski J, Cotecchia S, Tassin JP 2002, J Neurosci 22:2873-2884; PMID 11923452; companion brief: amphetamine fails to raise extracellular DA in α1B-KO). This is the amplifier-gain anchor WITH an embedded normal-sparing datum — and simultaneously the F3 risk statement (incentive gain is α1B-dependent in health).

**Exposure-state correlates (all binding-level, none at the interface):** chronic haloperidol (1.5 mg/kg/d ×21 d) ↑ α1-AR binding density **73% in thalamus only**, no change in cortex/hippocampus/striatum; clozapine ↑ cortex/thalamus; α1 affinity unchanged; haloperidol upregulated striatal D2 (Cahir M, Mawhinney T, King DJ 2004, Psychopharmacology 172:196-201; PMID 14534772). Earlier: chronic haloperidol ↑ cortical + brainstem α1 density, no affinity change (Pazo JH et al. 1987, Brain Res 414:405-408; PMID 3040171). Human post-mortem α1 upregulation under antipsychotic exposure is program ground truth (Sharp 2007; PMID 17448072). **Accumbal α1 Bmax under chronic exposure is unmeasured; coupling-gain state-change is untested anywhere in vivo — this is the program's central gap for P2a and defines the discriminating experiment.**

---

## 2. Existing tools and reagents

- **Gq/11 inhibitors:** FR900359, YM-254890 — potent, but poor oral bioavailability/brain penetration; blacklist for therapy, admissible as **ex-vivo slice specificity gates** (program 03 §C.1; Schlegel 2021).
- **GRK3-RH / kinase-dead GRK3 constructs** (Ahmed MR, Bychkov E, Li L, Gurevich VV, Gurevich EV 2015, Sci Rep 5:10920; PMID 26043205): striatal AAV-overexpression of GRK3, kinase-dead GRK3, or the isolated **RGS-homology domain (RH)** suppressed LID; RH-dead mutant ineffective; **RH binds striatal Gq**; RH alleviated LID *without compromising* L-DOPA's anti-akinetic effect; GRK3 knockdown exacerbated ΔFosB accumulation. The one in-brain-validated kinase-independent Gq-scavenger tool on record. Context (program 03 §B): chronic haloperidol ↓ GRK3 in ventrolateral CPu (Ahmed 2008, PMID 18178904) — the natural scavenging capacity drops under exactly the exposure of interest; GRK3 is LC/SNc-enriched, striatum-low (so AAV-shell overexpression is region-buildable); GRK3-KO gives psychosis-like phenotype (Sellgren 2021, PMID 33976392).
- **AAV-RGS2; RGS2-KO mice;** RGS2 is exposure-responsive itself (single-dose eticlopride ↑ RGS2 mRNA +71%, program 03 §A; no chronic-state study).
- **In-vivo Gq-pathway readout — CKAR3** (Yahiro T, Bayless-Edwards L, Jones JA, Zhuo Y, Ma L, Qin M, Mao T, Zhong H 2025, Nat Commun 16:6378; PMID 40640216): genetically encoded fluorescence-lifetime **PKC-activity sensor** (major downstream effector of Gq/PLC), seconds kinetics, AAV-expressible, **validated in behaving mice by in-vivo two-photon lifetime imaging**; basal + locomotion-evoked PKC partly muscarinic. This is the state-change measurement instrument the field did not have for previous programs.
- **α1 pharmacology:** prazosin (pan-α1), **cyclazosin (α1B-selective — used intra-accumbally in brain, Aono 2015; brain penetration systemically unproven)**, 5-methylurapidil/WB4101 (α1A-preferring), BMY 7378 (α1D), methoxamine/phenylephrine/cirazoline (agonists; methoxamine = the accumbens-validated agonist).
- **Genetic:** α1A/α1B/α1D single-KO mice (α1B-KO behavioral anchor = Drouin 2002); **commercial Adra1b-flox conditional lines exist** (e.g., Modelorg) → shell-resolved conditional KO × Drd1a/Drd2-Cre for cell-type attribution.
- **Interface-peptide precedent:** TAT-fused interface-disruptor peptides of an intracellular GPCR interface reach brain and work in vivo (D1-D2 heteromer interface peptide, in vitro AND in vivo antagonism: Hasbi A et al. 2014, FASEB J 28:4806-4820; PMID 25063849). No published α1B-ICL3 peptide in vivo — the decoy is a design-needed tool (flag).
- **Human tissue correlate:** post-mortem α1 upregulation (Sharp 2007, program ground truth).
- **Rodent akathisia behavior:** chronic haloperidol → ↑ stereotypy + ↑ locomotion + ↓ immobility time, reversed acutely by acetaminophen (Nagaoka K, Nagayasu K, Shirakawa H, Kaneko S 2023, J Pharmacol Sci 151:9-16; PMID 36522124 — program's circuit-validated intervention). **No rodent akathisia model is fully validated** (Sachdev PS, Brüne M 2000, Neurosci Biobehav Rev 24:269-277; PMID 10781691) — behavior is a secondary readout in the design below; primate akathisia-like scale (Bleickardt 2014, program 01 §1a) is the translational confirmatory arm.

---

## 3. Candidate agents

**Drug-level (none is α1B-specific today):**
- **Cyclazosin** — the only α1B-selective antagonist with in-brain functional use (intra-accumbal, Aono 2015); systemic brain penetration unproven → proof-of-mechanism candidate, not product (F2 flag).
- **Prazosin/doxazosin** — amplifier-direction (α1 blockade) but isoform- and region-blind (F1: hypotension; does not discriminate shell amplifier from vascular/autonomic α1). Program-nominated-only.
- **Trazodone 50 mg** — carries the amplifier direction partially (α1 antagonism) but is polyvalent (5-HT2A dominant at low dose); clinical anchor exists (SMD −0.84, program 03 §D) — useful as the *class-level* comparator, not as this target's vehicle.
- No allosteric or orthosteric α1B–Gq small molecule exists.

**Tool-level (the actual product shapes):**
- **T1 — TAT-α1B-ICL3(240-258) decoy peptide**: cell-permeant ICL3-mimetic that binds Gαq and out-competes the receptor's own contact patch — receptor-directed by construction, orthosteric at a protein–protein interface (F4-clean by mechanism), reversible. Controls: scrambled + K/Arg→Gln mutant. Precedent for in-vivo feasibility: Hasbi 2014 TAT interface peptide.
- **T2 — shell AAV-GRK3-RH**: the existing transducer-scavenger, region-scoped, in-brain validated (Ahmed 2015). Probe/bridge only (within-region Gq collateral: M1, 5-HT2A, mGlu1 — F1-flagged as product; admissible as experiment).
- **T3 — α1A–RGS2 glue enhancer** (sibling target, separate card): strengthen the existing tethered brake on α1A; F4-flag (interface stabilization, dose depends on endogenous RGS2 state).
- **T4 — small-molecule/biologic PPI screen** against the ICL3-basic-cluster↔Gαq acidic patch, guided by the α1A–Gq cryo-EM template (Su 2023) + Wu/Greasley residue constraints. Feasibility flag: no precedented pocket; the peptide/AAV route is the near-term reality.
- **T5 — conditional Adra1b-flox × shell-Cre AAV**: causality/normal-sparing instrument, not a product.

---

## 4. THE ONE discriminating experiment

**Name: exposure×withdrawal state-change test of the shell α1B–Gq interface ("the SEA test" — state-change + engagement attribution + rescue), single pre-registered study.**

**Why this and not anything simpler:** the program's central gap is that **NO in-vivo state-change of this interface under chronic antipsychotic exposure has ever been measured** (all state evidence is binding-level: Cahir 2004, Pazo 1987, Sharp 2007 — and those are thalamic/cortical, not accumbal). Binding Bmax is the wrong variable; coupling gain is the hypothesis. CKAR3 (PMID 40640216) makes the coupling state measurable in vivo for the first time, and GRK3-RH (PMID 26043205) makes decoupling causally testable with a construct already validated in brain. One experiment must therefore do all three: (i) detect existence of an exposure/withdrawal-dependent coupling state, (ii) attribute it to the α1B-ICL3 interface, (iii) show it is causal for the phenotype.

**Model:** C57BL/6J mice (CKAR3 + conditional-Adra1b infrastructure is mouse-native); rat confirmatory arm for behavior (Nagaoka paradigm is rat-native) if the mouse behavioral anchor is weak. Chronic haloperidol osmotic minipump ~2 mg/kg/d ×21 d (Kruyer 2021 regimen, program ground truth; Cahir 2004 used 1.5 mg/kg/d i.p. ×21 d with matching binding endpoints). Three time arms: **d1 acute**, **d21 exposed**, **d21+48–72 h withdrawal** (supersensitivity window); vehicle at each arm.

**Measurement A (state-change, interface-attributed — primary endpoint):** bilateral NAcb shell AAV-hSyn-CKAR3 (± intersectional Drd1a/Drd2-Cre split); two-photon or fiber FLIM. Evoke endogenous α1-Gq flux: local methoxamine/phenylephrine or NE puff in acute slices, plus optogenetic stimulation of the A2/NTS-derived NE input to shell (program ground truth: A2/NTS, not LC, supplies shell NE) as the endogenous-release mode. Specificity gates on every response: (1) **prazosin** → α1-dependent fraction; (2) subtype decomposition with **cyclazosin (α1B)** vs 5-methylurapidil vs BMY 7378 (Aono 2015 toolset); (3) **FR900359 in-slice-only** → Gq-dependent fraction; (4) **TAT-α1B-ICL3(240-258) decoy vs TAT-scrambled/K→Q mutant** → interface-dependent fraction. Pre-registered primary readout: the **prazosin- + cyclazosin- + decoy-sensitive ΔPKC amplitude** (α1B-interface flux), per arm and per MSN subtype.

**Measurement B (causal rescue — secondary):** matched animals with shell **AAV-GRK3-RH vs AAV-scramble-RH** (Ahmed 2015 constructs), plus TAT-decoy-dosed animals, scored across exposure and withdrawal on the akathisia-like triple: **↑ stereotypy, ↑ locomotion, ↓ immobility time** (Nagaoka 2023 measures); normal-sparing battery: baseline locomotion, rotarod, sucrose preference, bar-test catalepsy.

**Establish / kill logic:**
- **KILL the target** if (a) the prazosin/cyclazosin/decoy-sensitive PKC flux is superimposable across acute/exposed/withdrawal in haloperidol vs vehicle groups (no state-change), AND (b) shell GRK3-RH or decoy fails to alter the akathisia-like triple without motor cost → the α1B ICL3–Gq amplifier role is dead at this node; the amplifier axis demotes to α1A–RGS2 (glue) or non-adrenergic amplifier nodes (KOR-p38, nNOS-CAPON — other cards).
- **ESTABLISH** if either the state-change appears (withdrawal- or exposure-specific amplification of α1B-interface flux, ≥ pre-registered effect size) OR decoupling rescues the phenotype with normal-sparing (both present = strongest possible). A state-change WITHOUT rescue = gain-up confirmed but amplifier causality unproven → keep Tier-2 with named caveat. Rescue WITHOUT state-change = the interface is engaged in the phenotype but not state-tuned → Tier-2, reagent-route entry.
- Confound discipline: GRK3-RH rescue that also attenuates haloperidol **catalepsy** would indicate generator/EPS-level action, not amplifier — this is why the catalepsy bar is a required control, not a success endpoint. Behavioral arm is explicitly secondary (Sachdev 2000: no validated rodent akathisia model); a positive physiological arm licenses a primate confirmatory study on the Bleickardt akathisia-like scale (program 01 §1a).

---

## 5. F1–F4 audit

- **F1 Sides — PASS by construction for the receptor-directed decoy (T1/T4); FLAG for the transducer route:** AAV-GRK3-RH in shell strips M1/5-HT2A/mGlu1 Gq in the same cells (probe-only); cyclazosin/prazosin carry isoform/cardiovascular liability; global Gq inhibitors remain blacklist #1.
- **F2 Caveats — FLAG:** all residue determinants are COS-7/mutant-era in vitro (Wu 1995; Greasley 2001); zero in-vivo state-change under antipsychotic exposure ever measured at this interface (the SEA test exists to fix exactly this); α1 upregulation correlates are thalamic/cortical, accumbal Bmax unknown; GRK3-RH efficacy is LID (different disorder, same Gq-scavenger logic); geometry tension — tripartite α1A+B+D cooperativity for the accumbal DA-efflux readout (Aono 2015) vs α1B-alone behavioral necessity (Drouin 2002): the two readouts disagree, which itself must be resolved by the SEA test's subtype decomposition.
- **F3 Phenotype trade-off — FLAG:** α1B-Gq is the normal incentive/activation gain node (α1B-KO abolishes psychostimulant locomotion/reward — Drouin 2002); continuous decoupling risks blunting normal salience/incentive; acute-vs-tardive-vs-withdrawal subtype×direction split unresolved; antimuscarinic-class comparison (biperiden paradox, program 01 §3.3) warns that "best SMD" can live on filter-worst scaffolds.
- **F4 Allosteric fragility — PASS for the decoy route (orthosteric competition at a protein–protein surface; no conformational stabilization, no homotropic cooperativity); FLAG for the RGS2-glue sibling (interface stabilization; dose-response depends on exposure-responsive endogenous RGS2 — eticlopride ↑ +71%, program 03 §A).**

**Net:** conditional pass. Every flag is either about missing in-vivo state evidence (fixable by the SEA test) or about route choice (decoy vs scavenger) — none is about the interface being structurally incoherent.

---

## 6. What would SURPASS this target

1. **State-gated, cell-type-resolved engaged-interface targeting.** If the SEA test succeeds, the next level is not a better α1B blocker but a **state-conditional** one: dosing only in the withdrawal window (biomarker-gated by the CKAR3-derived flux signature), restricted to the phenotype-defining shell MSN population (D1- vs D2-MSN split resolved by the same sensor) — receptor-selectivity replaced by state-selectivity, the axis the program values most.
2. **Dual-function decoy: ICL3-mimetic + RGS2-recruitment tail** — one agent that both blocks the α1B contact patch and recruits the α1A-style tethered brake α1B lacks (Hague 2005 asymmetry): decouple + accelerate shutoff. This subsumes T1 and T3 into a single receptor-directed product.
3. **Input-specific (synaptic-interface) version:** decouple α1-Gq on the A2/NTS-derived NE terminals to shell rather than somatic receptors — preserves somatic incentive signaling, removes the arrival-gated amplifier; subcellular refinement of the same residue map.
4. **If the SEA test kills the node:** the amplifier axis is carried by α1A–RGS2 glue, KOR-p38 assembly, or nNOS-CAPON (other cards); the α1B interface drops to blacklist-adjacent "no in-vivo engagement" status — which is itself a valuable program asset (a decisive negative for the adrenergic amplifier branch).

---

## 7. Bottom-line verdict

1. Best-specified amplifier interface on the board: subtype-discriminating residue determinants (Wu 1995, Greasley 2001), a structural template (α1A–Gq cryo-EM, Su 2023), a mechanistic asymmetry (α1B has no tethered brake — Hague 2005), and an in-brain-validated Gq-scavenger precedent (GRK3-RH, Ahmed 2015).
2. Evidence-distance is animal/adjacent with a zero at the decisive cell: no in-vivo state-change under antipsychotic exposure has ever been measured; rodent akathisia models unvalidated; tripartite-vs-α1B geometry tension unresolved.
3. Keep as conditional amplifier-tier: receptor-directed ICL3 decoy is the only F4-clean product shape; the SEA test (CKAR3 state-change + decoy attribution + GRK3-RH rescue, exposure×withdrawal) establishes or kills it in one pre-registered study — no state-change and no rescue = kill, and the axis moves on.
