# P2c — TRPV1/AM404 ventral-striatal iMSN restoration node

**Agent:** z-ai/glm-5.3-flash (DSH session) · **Handoff:** akatargets program brief §4 node drill (P2c) · **Session:** 2026-11-28
**Anchors:** Nagaoka 2021, JCI Insight 6(10):e145632, PMID 33857021 (PMC8262333, open access — full text read) · Nagaoka 2023, J Pharmacol Sci 151(1):9–16, PMID 36522124, doi 10.1016/j.jphs.2022.10.006 (abstract read) · Tsuchiya/Takai/Mizoguchi review, Med Princ Pract 2026, doi 10.1159/mpp/adpag006, PMC13685681 (full text read — AM404 PK compendium) · Sharma 2017, J Pain Res 10:2703, PMID 29238213 (human CSF AM404). Venue correction to the program brief: the 2021 TRPV1 paper is **JCI Insight**, not J Pharmacol Sci.

---

## 1. Interface/residue-level map (with citations)

**TRPV1 is a channel, not a protein–protein interface; the "interface" is the vanilloid pocket plus its phosphorylation-control sites.** Six-transmembrane, Ca²⁺-permeable nonselective cation channel; the agonist site sits at the S3–S4 helix/inner-leaf junction: rat Y511 and S512 define capsaicin sensitivity, T550 is critical for resiniferatoxin-class ligands (capsaicin-bound and RTX-bound cryo-EM structures; cited in the field's standard structural map — Yang 2015 *Nature*; Gao 2016 *Nature*). AM404 (N-(4-hydroxyphenyl)-arachidonylamide) carries an arachidonoyl tail + 4-hydroxyaniline head — it lacks capsaicin's 3-methoxy vanillyl motif yet activates TRPV1 at equipotent-with-capsaicin potency (stated in Nagaoka 2021, citing De Petrocellis 2000, FEBS Lett 483:52; human TRPV1 activation >1 µM — Stueber, via Tsuchiya 2026 review).

**Potency-control sites (state dependence lives here):** PKA phosphorylates Ser800; PKC phosphorylates Ser502 (and Ser800); Ser800 phosphorylation reverses desensitization ("Integrating TRPV1 Receptor Function with Capsaicin Psychophysics," Wiley open-access review 2016). Desensitization itself is agonist- and Ca²⁺-influx-dependent (agonist-stimulated TRPV1 downregulation requires channel activation and Ca²⁺ influx, JBC). **Program-relevant inference (hypothesis, flagged as such):** chronic D2 blockade disinhibits iMSN adenylyl cyclase → elevated PKA → predicted Ser800 sensitization of iMSN TRPV1. If true, this is the molecular basis of the state-selectivity the program demands, and it is *testable in the discriminating experiment* by measuring TRPV1 current potency in iMSNs from chronic-haloperidol vs control animals.

**Metabolic interface (the AM404 formation axis, all verified in Tsuchiya 2026):** oral acetaminophen → hepatic deacetylation → 4-aminophenol (PAP) → crosses BBB → **FAAH** catalyzes PAP + arachidonic acid condensation → AM404 (Högestätt 2005, JBC 280:31405; brain AM404 ~15 pmol/g after rat 300 mg/kg i.p.; dose-dependent 3–667 pmol/g after PAP 10–100 mg/kg; FAAH-KO brain AM404 substantially reduced — Barrière; purified FAAH promotes formation in vitro; PMSF FAAH-inhibitor blocks in vivo). At the human-therapeutic-equivalent oral 20 mg/kg rat dose, brain AM404 is only **0.4 pmol/g** (Muramatsu, via Tsuchiya review). **On "peroxidation":** no dedicated peroxidase route to AM404 is established in the literature I could verify. What is documented is (i) PAP's competing oxidative fate (CYP/peroxidase → quinone-imine chemistry), which caps AM404 yield, and (ii) AM404 as a **COX-2 oxygenation substrate/substrate-selective inhibitor** (acetaminophen, PAP and AM404 inhibit endocannabinoid oxygenation by COX-2 — Rouzer/Marnett, ICRS 2012 symposium report). Treat "peroxidation route to AM404" as unverified; FAAH is the established formation enzyme.

**AM404's full off-target panel (the audit-relevant pharmacology):** anandamide-uptake inhibitor (Beltramo 1997, Science 277:1094); CB1 activation in vivo, blocked by AM251/rimonabant at 1–10 mg/kg (Tsuchiya review); COX-2 inhibition IC50 sub-µM (isolated enzyme; 1 µM AM404 ≈ 1 µM NS-398); **Nav1.7/Nav1.8 inhibition at nM IC50 via the local-anesthetic binding site** (Maatuf et al., via Tsuchiya review) — the largest unrecognized off-target.

**Cell-type distribution in striatum (the brief's "ChIs, iMSNs, terminals" — sharpened):**
- **Presynaptic glutamatergic terminals:** TRPV1 activation facilitates glutamate transmission in striatum (Musella 2009, Mol Cell Neurosci 40:89); presynaptic forebrain TRPV1 function is age-dependent, CB1-independent (Neuropharmacology 2013, PMID 23831917).
- **Postsynaptic iMSNs (the load-bearing datum):** in NAc, group I mGluR → endocannabinoid → **postsynaptic TRPV1 on indirect-pathway (D2R) MSNs, absent from direct-pathway MSNs**, triggering AMPAR-endocytosis LTD (Grueter/Brasnjo/Malenka 2010, Nat Neurosci 13:1519, PMID 21076424). This is the only direct single-cell evidence that striatal postsynaptic TRPV1 is iMSN-selective — and it is from NAc, not dorsal striatum.
- **ChIs:** I could find **no primary localization evidence** for TRPV1 on striatal cholinergic interneurons; the brief's "ChIs/iMSNs" phrasing overstates the ChI arm. ChI relevance to the phenotype is via the TD circuit literature (Bordia 2016, Exp Neurol 286:32), not TRPV1 localization.
- **Nagaoka's own cell attribution is indirect:** global Trpv1-KO necessity + ppENK/c-Fos readout + Adora2a-Cre-driven hM3Dq sufficiency; TRPV1-expressing-cell identity in dorsal striatum is **not directly resolved** in either paper.

**Direction tension to carry forward:** postsynaptic TRPV1 in iMSNs is classically an LTD inducer (AMPAR endocytosis, Grueter 2010), while Nagaoka's readout is *increased* iMSN activity (c-Fos⁺ppENK⁺). Acute depolarization vs plasticity timescales may coexist, but this is an unexplained internal tension in the mechanism — an honest F2 item.

## 2. Existing tools and reagents

| Tool class | Named items | Notes |
|---|---|---|
| Genetic epistasis | B6.129X1-Trpv1tm1Jul/J (global KO — used by Nagaoka 2021); Trpa1tm1Kykw/J (negative control — hypothermia is TRPA1); Trpv1-floxed lines + Adora2a-Cre / ChAT-Cre / Slc17a7-Cre (conditional, **not yet applied here**) | Global KO only so far; cell-type resolution is the open tool gap |
| Chemogenetic sufficiency | Adora2a-Cre × AAV-DIO-hM3Dq (mCherry), CNO | Nagaoka's own rescue tool; iMSN activation is sufficient to suppress VCMs |
| Research antagonists | capsazepine (used by Barrière to block PAP's antinociception; non-selective), SB-366791, BCTC, A-425619 | capsazepine's off-targets (nicotinic, Ca²⁺ channels) limit interpretability |
| Clinical-grade antagonists | ABT-102, MK-2295, AZD-1386 | All failed analgesia efficacy but carry human PK/safety data — useful epistasis reagents with known brain penetration |
| Agonists | capsaicin (10 ng/side intrastriatal — works acutely); AM404 (0.5–1 pmol/side dorsal striatum; 10–50 nmol ICV — poor diffusion); RTX-class ultrapotent full agonists (ablation-scale, PRTX-100 intravesical); "first ultra-potent capsaicinoid" J Med Chem 2024; olvanil/arvanil partial/hybrid CB1-TRPV1 ligands (arvanil anti-hyperkinetic in Huntington rat model — de Lago 2005, Brain Res 1050:210) | No clinically deliverable selective CNS TRPV1 agonist exists |
| Formation-enzymology | FAAH inhibitors URB597, PF-04457845; FAAH-KO mice; PAP itself (nephrotoxic/methemoglobinemic — not a prodrug candidate) | For formation-dependence arms |
| Analytics | LC-MS/MS for AM404 (Sharma 2017 method); **striatal microdialysate AM404 has never been measured** in the effect compartment | The missing PK link |
| Caveat reagent | TRPV1 antibodies are notoriously unreliable (immunostaining localizations from antibody work should be treated as hypothesis-level) | Affects much of the distribution literature |

## 3. Candidate agents

**Drug-level (clinically deliverable today):**
1. **Acetaminophen** — the only vehicle with any human exposure data. Rodent effective doses: rat acute 100 mg/kg p.o. (~16 mg/kg HED ≈ 1.1 g/70 kg — *within* a standard OTC single dose), rat chronic 50–100 mg/kg/d; mouse acute 300 mg/kg (~24 mg/kg HED ≈ 1.7 g — above a single OTC dose, within the 4 g/day ceiling). Epidemiology: FAERS/JMDC (dyskinesia, aripiprazole cohort: HR 0.33 [0.19–0.58]); FAERS/MarketScan (akathisia: "most effective" concomitant). Simplest forward trial: acetaminophen add-on RCT in tardive akathisia (BARS), preempted by the exposure question below.
2. No other approved TRPV1 agonist exists for CNS use; clinical TRPV1 pharmacology is antagonist-dominated (analgesia-failed).

**Tool-level (mechanism-deciding):**
- Local AM404 and capsaicin microinfusion (sufficiency, already shown in dorsal striatum — ventral striatum untested).
- Conditional Trpv1 deletion in Adora2a⁺ (iMSN), ChAT⁺, and glutamatergic-terminal compartments — turns global necessity into cell-type necessity.
- Clinical TRPV1 antagonists (ABT-102/AZD-1386) as pharmacological epistasis arms with human PK.
- FAAH blockade (PF-04457845 — clinically characterized) to test AM404-formation dependence.
- Non-desensitizing TRPV1 partial agonist (design spec in §4 context): partial efficacy, slow desensitization kinetics, no peripheral sensory activation, no CB1 agonism at working concentration, dialysate-verifiable exposure. Arvanil/olvanil-class hybrids are the existing chemical starting points (CB1 co-activity either a confound or the intended dual pharmacology — must be partitioned).

**Anti-candidates (do not develop):** PAP prodrugs (PAP is a nephrotoxin/methemoglobinemia agent — the deacetylation dependency is a liability, not a feature); systemic full agonists (RTX/capsaicin) for anything except local ablation contexts.

## 4. The ONE discriminating experiment

**Model:** chronic-haloperidol rat, Nagaoka 2023 akathisia protocol (21 d haloperidol 1 mg/kg/d p.o.), with within-subject crossover where feasible. **Endpoint battery:** (i) akathisia-relevant behavior — stereotypy count, immobility time, plus an explicit activation-without-ambulation metric (pacing/rearing vs ambulatory distance ratio — correcting the Teicher/Kruyer critique); (ii) molecular — c-Fos⁺preproenkephalin⁺ neuron counts in **ventral** striatum; (iii) exposure — **LC-MS/MS AM404 in striatal microdialysate** (never done; this is the PK gate).

**Four-arm epistasis design:**
- **A** vehicle; **B** acetaminophen 100 mg/kg p.o. (replication arm);
- **C** acetaminophen + striatal TRPV1 blockade (bilateral capsazepine/SB-366791 microinfusion, or systemic ABT-102 with its human-PK precedent);
- **D** local ventral-striatal AM404 alone (dose-matched to the dorsal-striatal effective 0.5–1 pmol/side) or a non-desensitizing partial agonist;
- **E** formation-dependence arm: PF-04457845/URB597 pretreatment ± acetaminophen (or FAAH-KO mice for the parallel VCM model).

**Kill conditions (any one kills the target as stated):**
- **C alive:** acetaminophen rescues behavior AND c-Fos⁺ppENK⁺ despite complete TRPV1 blockade → TRPV1 is not the operative effector; the node is dead (acetaminophen works elsewhere).
- **D fails:** local TRPV1 activation alone does not reproduce the rescue while acetaminophen still does → metabolite-through-TRPV1 sufficiency fails; target dead as mechanism.
- **E inverted:** FAAH blockade kills the benefit but TRPV1 blockade does not → the operative channel is not TRPV1 (formation-side death).

**Survival (promotion condition):** C abolishes the rescue, D reproduces it without acetaminophen, E attenuates it → end-to-end causal chain confirmed *in the akathisia model itself*, and the microdialysis dose-response simultaneously sets the rat exposure threshold to compare against human CSF AM404 (5–60 nM after 1 g IV) — converting the translation question from argument to measurement.

## 5. F1–F4 audit

- **F1 Sides — PASS with flags.** Acetaminophen at therapeutic dose is the cleanest drug-level vehicle in the entire program (no parkinsonism/Gq/NMDAR/D2-blockade class liability; overdose-confined hepatotoxicity; TRPA1-mediated hypothermia dissociated from the TRPV1 effect by TRPA1-KO). Flags: direct TRPV1 agonist tools activate peripheral nociceptors (burning/thermal dysregulation); AM404 specifically carries nM-potency Nav1.7/1.8 local-anesthetic off-target plus CB1 agonism.
- **F2 Caveats — FLAG (the heaviest filter hit).** Entire evidence chain is single-lab (Kyoto: Nagayasu/Shirakawa/Kaneko on both papers; akathisia paper cited-by ≈1, no independent replication identified). The akathisia paper carries **no TRPV1 epistasis of its own** — mechanism is imported by analogy from the dyskinesia paper. Rat "akathisia" = increased locomotor activity/stereotypy + reduced immobility — activation *with* ambulation, failing the Teicher/Kruyer criterion. Epidemiology is observational, confounding-by-indication (co-medication neighborhood includes CNS depressants and PPIs), and the only analyzable matched cohort was **aripiprazole** (D2 partial agonist — different D2 pharmacology from classic antagonists). TRPV1-KO is global. Grueter's iMSN-TRPV1 literature is LTD-forming (direction tension, §1).
- **F3 Phenotype/trade-off — PASS with subtype condition.** This is a **tardive/persistence-axis** direction (restoring chronically suppressed iMSN activation) and is the *opposite* pharmacological direction from acute-catalepsy interventions (A2A-antagonist class) — it must be annotated "tardive/withdrawal-persistence subtype only." Demonstrated sparing: acetaminophen did not reverse haloperidol's anti-methamphetamine effect or change locomotion (JCI Insight Suppl Fig 3). Unmeasured: parkinsonism interaction; acute-onset akathisia applicability.
- **F4 Allosteric fragility — PASS with note.** Vanilloid-pocket agonism is orthosteric and direction-stable — not conformational-stabilization or negative-cooperativity pharmacology. The real fragility is **pharmacokinetic**: AM404 yield depends on hepatic deacetylation + FAAH availability, making the dose–response non-linear and unmeasurable in patients. The phosphorylation state-dependence (PKA Ser800/PKC Ser502) is a potential mechanism-level asset (state-selectivity) rather than an instability — but it is untested, and if TRPV1 were sensitized globally (e.g., inflamed/injured tissue), the safety margin narrows.

## 6. What would SURPASS this target

The TRPV1 node is a **heterologous channel lever** on the iMSN-activation endpoint; the endpoint itself is now directly actionable, which makes the channel dispensable in principle:

1. **Cell-type-resolved necessity (immediate next level):** Adora2a-Cre × Trpv1-flox conditional KO in the akathisia model — replaces global-KO necessity with iMSN-specific necessity and resolves whether the operative TRPV1 is postsynaptic-iMSN (Grueter-style), presynaptic-terminal (Musella-style), or both. If the answer is "terminals," the target is really "presynaptic TRPV1-gated glutamate release onto iMSNs" — a different, possibly better druggability profile.
2. **Direct restoration of the D2-Gi state (bypasses the channel entirely):** the program's own kinase-audit assets — β-arrestin-biased D2 partial agonists (UNC9994: antipsychotic-like without catalepsy, Arrb2-dependent; synergy with haloperidol) and GRK6 (AAV; normalizes supersensitive ERK/p38 responses without diminishing anti-parkinsonian benefit) — target the same iMSN-restoration endpoint at its actual lesion (D2 signaling), with no metabolite-formation dependency. Any demonstration that such an agent restores ppENK⁺c-Fos⁺ in this model surpasses TRPV1/AM404 on both F2 and PK grounds.
3. **Exposure-controlled chemistry:** a purpose-built, non-pungent, non-desensitizing TRPV1 partial agonist with dialysate-verified accumbens exposure would surpass acetaminophen-as-prodrug; the arvanil/olvanil hybrid class is the chemical seed (with the CB1-vs-TRPV1 partition as first-order chemistry task — note the CB1 alternative is itself alive: anandamide attenuates haloperidol VCMs, Röpke 2014, Prog Neuropsychopharmacol Biol Psychiatry 54:195).
4. **Human validation tier:** a CSF-AM404-pharmacokinetic-guided add-on RCT in tardive akathisia (BARS) — if positive *with* measured exposure, the entire axis graduates from animal-only to same-disorder evidence; the program's evidence-distance ladder moves more here than at any other node.

**What kills the axis entirely:** the four-arm epistasis failing per §4 — after which the surviving asset is the iMSN-restoration endpoint, reachable via route 2.

## 7. Bottom-line verdict

1. **Best-assembled causal chain on the persistence/generator axis** (epidemiology + metabolite sufficiency + genetic epistasis + chemogenetic sufficiency) — but single-lab, dorsal-striatal for the epistasis, and the akathisia endpoint has no epistasis of its own.
2. **The human-dose exposure gate is open, not shut:** CSF AM404 = 5–60 nM after 1 g IV vs >1 µM in-vitro TRPV1/CB1/COX-2 potency — a 20–1000× gap, bridged only by an unproven membrane-partitioning hypothesis; target-level plausibility is high, drug-level translation is unproven.
3. **Verdict: Tier-2 conditional** (tardive/withdrawal-persistence subtype; acetaminophen as the only deliverable vehicle; F2 single-lab flag attached). Promote to Tier-1 only on survival of the four-arm epistasis + microdialysis experiment; if it fails, inherit the iMSN-restoration endpoint via D2-Gi restoration (UNC9994/GRK6) instead.
