# P2e — TARGET DRILL: 5-HT2A class pharmacology (inverse-agonist axis)

**Status:** clinical-anchor tier candidate · 2026-11-28 · Reads 00/01/03. All PMIDs cited are new verifications via PubMed this session unless flagged "program file."

---

## 1. Interface/residue-level map

**Why an interface map for a "class" target.** The program rejected *5-HT2A–PSD95 scaffold disruption* (blacklist #19, F2/F4: trafficking/abundance change) — that is an interface-TOOLKIT rejection. The receptor-CLASS pharmacology (orthosteric inverse agonism) is a separate object: it acts through the ligand-binding pocket, not through the scaffold, and the program evidence (Schizophr Bull 2026 NMA class SMD −1.07) licenses drilling it. The relevant "interfaces" are four:

**(a) Ligand–receptor interface (orthosteric pocket).** Human HTR2A binds its antagonists/inverse agonists (clozapine, ketanserin, MDL100907, pimavanserin) in the canonical GPCR pocket anchored by the conserved Asp3.32; this is shared 5-HT2 receptor pharmacology (ketanserin is the classical "5-HT2" antagonist used in the electrophysiology below). The class-efficacy question is **inverse agonism vs neutral antagonism**: 5-HT2A (like 5-HT2C) shows constitutive receptor activity in vitro AND in vivo, and "most, if not all, atypical antipsychotic drugs have inverse agonist properties" at 5-HT2A/2C — Sullivan, Clarke & Berg 2015, Curr Pharm Des 21:3732-8 (**PMID 26044975**). The ACP-103 PET authors state it flatly: "clinically effective antipsychotic drugs are 5-HT2A receptor inverse agonists rather than neutral antagonists" — Nordström, Vanover, Weiner et al., Int J Neuropsychopharmacol 11:163-71 (**PMID 17708779**). Caveat: truly neutral 5-HT2A antagonists are scarce as reagents — see §2 gap. Program-file complement: akathisia-helping mianserin/mirtazapine raise NE yet work (α2 falsification), so the 5-HT2A benefit cannot be routed through NE lowering — it must be a local cortical/striatal action.

**(b) Gq/11 coupling interface.** 5-HT2A is Gαq/11-coupled → PLCβ → IP3/DAG, plus β-arrestin recruitment. This is the SAME Gq effector family the amplifier axis uses (α1B ICL3–Gq/11), but 5-HT2A inverse agonism is **receptor-directed, not global Gq blockade** — the program's global-Gq rejection (FR900359, blacklist #1) does not transfer. The ACP-103 PET shows dose→occupancy fits the law of mass action, with near-maximal displacement at 10–20 mg oral (**PMID 17708779**) — predictable, non-fragile pharmacodynamics.

**(c) Cellular localization in the akathisia circuit — the load-bearing map:**
- **Striatal cholinergic interneurons (ChIs):** 5-HT *powerfully* excites striatal ChIs by suppressing the SK-mediated medium and slow AHPs; the effect is fully blocked by the 5-HT2 antagonist ketanserin (10 µM), and 5-HT1A/3/4/7 agonists are inert on ChI firing — Blomeley & Bracci, J Physiol 569:715-21 (**PMID 16269435**). Directional implication: 5-HT2A blockade REDUCES striatal ACh drive — i.e., it reaches the same endpoint as the antimuscarinic biperiden (best drug-level SMD −1.01, program file; biperiden paradox note in 01 §3.3) but through the 5-HT2A receptor rather than the muscarinic class. This is the single most mechanism-coherent localization datum for akathisia.
- **Cortical/corticostriatal glutamate terminals:** 5-HT2A activation causes focal glutamate release onto apical dendrites of layer V mPFC pyramidal neurons and selectively enhances LATE (asynchronous) EPSC components — Aghajanian & Marek, Neuropsychopharmacology 21:16S-23S (**PMID 10432484**); Stutzmann, Marek & Aghajanian, Neuroscience 105:55-69 (**PMID 11483300**). 5-HT2A therefore sits on presynaptic glutamate release machinery in the cortex projecting into striatum — the "glutamatergic drive to iMSNs" axis (cf. gabapentinoid note in 01 §1b).
- **MSNs:** 5-HT2A immunolabeling occurs on somata/dendrites of spiny striatal neurons (dorsolateral caudate-putamen > NAc shell), co-expressed with NR1, but is mostly **cytoplasmic, rarely at synaptic/nonsynaptic plasma membranes** — Rodríguez, Garcia & Pickel, J Comp Neurol 413:219-31 (**PMID 10524335**). Expect intracellular/mRNA-complex behavior; surface pharmacology is not the only compartment.
- **Receptor–receptor interface (named for F4 completeness):** the 5-HT2A·mGlu2 heteromer — three residues at the intracellular end of mGlu2 TM4 (Ala-677⁴·⁴⁰, Ala-681⁴·⁴⁴, Ala-685⁴·⁴⁸) are necessary for heteromerization and hallucinogen-like behavior (Moreno et al., JBC 287:44301-19, **PMID 23129762**; Neurosci Lett 493:76-9, **PMID 21276828**). This interface matters for AGONIST signaling, not for orthosteric antagonist/inverse-agonist binding — it does not impose negative cooperativity on the nominated pharmacology (contrast A2A–D2, program file §1a).

**(d) 5-HT2C separation.** 5-HT2C agonism constrains mesolimbic DA function (Ro 60-0175 reduces amphetamine hyperactivity/cocaine responding; only "very mild" catalepsy at 3 mg/kg, far below haloperidol — Grottick, Fletcher & Higgins, JPET 295:1183-91, **PMID 11082456**); 5-HT2C receptors also gate STN firing (**PMID 24271033**, Aristieta 2014). So 2C co-blockade (mirtazapine/mianserin) disinhibits DA — directionally *compatible* with the hypo-dopaminergic generator model, but psychosis-relevant in schizophrenia-spectrum patients; this is exactly why a 2A-selective inverse agonist (pimavanserin, weak 2C affinity) is the cleaner probe than mirtazapine. **Why mirtazapine 15 mg works:** mirtazapine has high affinity for 5-HT2/5-HT3 and H1, low affinity for α1/DA/muscarinic, and no reuptake inhibition (Davis & Wilde review, CNS Drugs 5:389-402, **PMID 26071050**). At 15 mg the high-affinity 5-HT2A/2C + H1 components dominate the receptor-occupancy budget; the α2/noradrenergic component grows with dose — and the corpus shows 45–90 mg forced titration is mixed-to-negative (program file §2c) while 15 mg RCTs work (Poyurovsky 2003/2006). Consistency check: mirtazapine's own label lists "acatisia/inquietud psicomotora" as an antidepressant adverse reaction (AEMPS SmPC, Mirtazapina Tevagen 15 mg, checked this session) — direction is dose- and state-conditional; that lands in F2/F3, not in a blacklist.

**(e) The experiment-of-nature anchor.** Clozapine at 125–200 mg/d reaches **84%, 87%, 90% cortical 5-HT2 occupancy** at LOW D2 occupancy — Nordström, Farde & Halldin, Psychopharmacology 110:365-7 (**PMID 7831432**). Clozapine is the antipsychotic with the lowest akathisia/EPS liability: chronic near-saturating 5-HT2A occupancy with sub-threshold D2 blockade is a human condition under which akathisia does not occur at meaningful rates. The clean single-mechanism probe reproduces this without the D2 block: MDL100907 is clozapine-like with **no catalepsy and no striatal DA turnover increase** (Sorensen et al., JPET 266:684-91, **PMID 8102646**); ACP-103 reduces parkinsonian tremulous jaw movements (rat) and L-DOPA dyskinesia (monkey) (Vanover et al., Pharmacol Biochem Behav 90:540-4, **PMID 18534670**).

---

## 2. Existing tools and reagents

- **Approved clinical agents:** pimavanserin (Nuplazid, 10/17/34 mg; FDA-approved PD psychosis; label QTc warning; somnolence common; no motor worsening in PDP trials — Hunter, Anderson & Cox, Drugs Today 51:645-52, **PMID 26744739**); trazodone 50 mg; mirtazapine 15 mg; cyproheptadine 4 mg q12h (program-file RCT). Mianserin 15 mg (markets in Japan/EU, not US). Ketanserin (not US-marketed).
- **Research antagonist class:** MDL100907/volinanserin (highly selective 5-HT2A antagonist, **PMID 8102646**; discontinued development); eplivanserin (discontinued). These are the closest "neutral-ish antagonist" comparators.
- **PET occupancy ligands:** [11C]N-methylspiperone used for both clozapine (**PMID 7831432**) and ACP-103 (**PMID 17708779**) cortical 5-HT2 occupancy; [18F]altanserin as the standard 5-HT2A PET ligand. Enables a human occupancy substudy.
- **Genetic/anatomical tools:** 5-HT2A-KO mice; mGlu2-KO mice (head-twitch abolished, **PMID 21276828**); HSV-mediated conditional cortical rescue/chimera constructs (mGlu2ΔTM4N non-heteromerizing control) — Holloway, Moreno & González-Maeso, J Vis Exp 113 (**PMID 27501227**); DOI + head-twitch as the 5-HT2A agonist readout.
- **Known reagent gap:** selective, truly neutral 5-HT2A antagonists are rare — almost everything in the class behaves as an inverse agonist in constitutive-activity systems (**PMID 26044975**). The ONE experiment must therefore be designed around the approved inverse agonist rather than around an inverse-agonism-vs-neutral-antagonism head-to-head (see §6).
- **Subtype control tools:** Ro 60-0175 (5-HT2C agonist) and SB 242084 (5-HT2C antagonist) to parse the 2C component (**PMID 11082456**).

---

## 3. Candidate agents

**Drug-level (all Tier-2 until the discriminating RCT):**
1. **Pimavanserin 17–34 mg/d** — the cleanest single-mechanism 5-HT2A vehicle: selective inverse agonist, oral, CNS-penetrant, approved, no D2 blockade, no parkinsonism trade-off. Program file already flags its phase-II haloperidol-akathisia signal (Abbas & Roth 2008, PMID 19040345; Howland 2016 critique) as unreplicated. Liabilities: QTc, somnolence (~11%), no akathisia RCT exists.
2. **Trazodone 50 mg** — class SMD −0.84 with the sedation-free crossover datum (program file 01 §1b/§D); 5-HT2A + α1; the α1 component actually maps to the amplifier axis as a bonus.
3. **Mirtazapine 15 mg** — largest NMA estimate in program data (Gerolymos 2024 SMD −1.20); 5-HT2A/2C + H1 at low dose (**PMID 26071050**); carries the paradoxical-induction caveat (label akathisia ADR; Gulsun 2008).
4. **Mianserin 15 mg** — same receptor logic minus H1 dominance; α2 component (raises NE — already falsified as a problem).
5. **Cyproheptadine 4 mg q12h** — polyvalent (F1 flag), but carries the new N=50 RCT (NNT≈2) and the sedation confound (program file 03 §D).

**Tool-level:** pimavanserin as the mechanistic probe; PET occupancy substudy; MDL100907 as research comparator arm if ever developed.

---

## 4. THE ONE discriminating experiment

**Design:** prospective, randomized, double-blind, placebo-controlled add-on RCT of **pimavanserin 34 mg/d × 6 weeks** in antipsychotic-treated patients with drug-induced akathisia (BARS ≥ 4), stratified **acute vs tardive**, n ≈ 120. **Co-primary endpoints:** (i) BARS global + subjective-awareness/distress subscale change; (ii) an objective sedation battery that gates the interpretation — Epworth Sleepiness Scale, psychomotor vigilance task, wrist actigraphy. Optional substudy: [11C]NMSP or [18F]altanserin cortical 5-HT2 occupancy confirmation. Control arm choice matters: placebo + optional mirtazapine-15 mg active comparator (the class is already positive in NMA — a three-arm design converts this from mechanism test to superiority test).

**What result kills the target:** any ONE of —
1. BARS improvement statistically indistinguishable from placebo with the CI excluding the class-effect magnitude (~0.8 SMD), i.e., the selective inverse agonist fails where the polyvalent class "succeeded" ⇒ the class signal is carried by non-5-HT2A components (H1/α1/α2), and the 5-HT2A axis is dead as a target.
2. BARS improvement present but **fully mediated by sedation** (distress/awareness subscales unchanged; ESS/PVT changes statistically mediate the BARS effect) ⇒ program-file sedation discipline applied; the target dies as an akathisia mechanism and survives only as a hypnotic.
3. Improvement confined to the sedating/acute subtype with zero tardive benefit, or **akathisia induction/emergence** on washout (the label-level risk) ⇒ the target dies for the persistent/tardive phenotype and is annotated subtype-restricted.

**Why this experiment discriminates:** it is the only design that simultaneously tests (a) the clean-agent question left open by polyvalent drugs, (b) the sedation confound unresolved by the cyproheptadine RCT, and (c) the subtype-direction annotation demanded by 01 §3.1. No animal model substitutes: akathisia's subjective urge component has no validated animal analogue in the supersensitivity models (program file 03 §A Kruyer corrections).

---

## 5. F1–F4 audit

- **F1 (sides):** **PASS** for the tool-level entry (pimavanserin) — no D2 blockade, no anticholinergic, no VMAT2; residual liabilities: QTc (label), somnolence. *Flag* for the drug-level polyvalents: cyproheptadine (H1/α1/anticholinergic-adjacent), trazodone (α1 hypotension), mirtazapine (H1 sedation/weight).
- **F2 (caveats):** **FLAG** — class estimate low confidence (NMA, program file); the only pimavanserin akathisia datum is a single unreplicated haloperidol-challenge phase-II (Abbas & Roth 2008; Howland 2016); cyproheptadine RCT sedation-confounded; mirtazapine's own label lists akathisia induction (dose/state-conditional). No replication of the clean-agent signal exists — this is precisely what the RCT buys.
- **F3 (phenotype trade-offs):** **PASS** with subtype annotation — no parkinsonism trade-off: 5-HT2A antagonism shows the ANTI-EPS direction (no catalepsy with MDL100907, **PMID 8102646**; reduced tremor/LID with ACP-103, **PMID 18534670**). The 2C co-blockade psychosis concern is avoidable by 2A-selectivity. Direction risk is confined to rare paradoxical induction (mirtazapine higher doses) — dose-conditional, not class-intrinsic.
- **F4 (allosteric fragility):** **PASS** — orthosteric inverse agonism with law-of-mass-action dose–response demonstrated in human PET (**PMID 17708779**); no heteromer cooperativity dependence (the mGlu2·5-HT2A heteromer gates agonist signaling, not antagonist binding — **PMIDs 23129762, 21276828**); the receptor-class entry sits explicitly outside the F4 rejection that killed the PSD95-scaffold interface tool.

---

## 6. What would SURPASS this target

1. **Cell-type-resolved 5-HT2A causality.** The map in §1(c) carries two candidate sites — ChI SK-AHP suppression vs corticostriatal-terminal glutamate release. A genetic disambiguation (conditional cortical vs striatal ChI Htr2a deletion, or HSV-rescue style constructs per **PMID 27501227**) in the haloperidol-challenge setting would tell WHICH localization carries akathisia benefit. If it is the ChI component, the next-generation agent is a 5-HT2A inverse agonist engineered for striatal ChI exposure — surpassing the flat class effect with a cell-type-specific one.
2. **The inverse-agonism resolution.** A true neutral 5-HT2A antagonist (currently a reagent gap, §2) that matched pimavanserin in the RCT would prove constitutive-activity suppression is NOT required — widening the chemistry space and de-risking QTc. If only inverse agonism works, the target narrows to state-selective inverse agonism (exploiting the 5-HT2A upregulation/desensitization that chronic antipsychotic exposure produces — the pathological-state-selectivity the program hunts) — that state-gated agent would be the successor class.
3. **Generator-axis coupling.** If 5-HT2A antagonism is sedation-independent but partial, the surpass is a combination rationale: 5-HT2A inverse agonist (amplifier/ChI brake) + the one Tier-1 generator entry — the hierarchy should then be read as axis-complementary rather than competing.

---

## 7. Bottom-line verdict

1. 5-HT2A inverse agonism is the program's best clinical-anchor axis (class SMD −1.07) with a human "experiment of nature" (clozapine 84–90% 5-HT2 occupancy, lowest akathisia liability, **PMID 7831432**) and a mechanistically coherent striatal substrate (ChI excitation via 5-HT2, **PMID 16269435**) — Tier-1 candidate with sedation as the only live confound.
2. The PSD95-scaffold rejection does NOT transfer to the receptor-class pharmacology; F4 passes cleanly; F2 flags are exactly what the pimavanserin RCT resolves.
3. The ONE discriminating experiment — pimavanserin 34 mg vs placebo (± mirtazapine 15 mg arm) in BARS-measured akathisia with objective sedation gating — either establishes the first clean single-mechanism akathisia drug or retires the axis with its cause named (no effect / pure sedation / acute-only).
