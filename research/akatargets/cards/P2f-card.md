# P2f — TARGET DRILL: nNOS–CAPON/NOS1AP amplifier

**Card:** P2f · akatargets program · 2026-11-28
**Axis (disease model):** Amplifier — adrenergic/dynorphin/nNOS gain on the aversive and autonomic components. **Axis role: affective-burden add-on ONLY.** This target does not touch the motor-urge generator (striatal action-selection/D2-iMSN state); it is nominated to treat the dysphoric terror / autonomic-broadcast component that the corpus (n=1–675) reports as the dominant suffering layer, as an adjunct to generator-directed care.
**Evidence distance:** adjacent (chronic-stress/ischemia animal models; zero akathisia, zero D2-blockade-state data, zero human psychiatric-pharmacology data for any nNOS–CAPON uncoupler).

---

## 1. Interface / residue-level map (with citations)

**The ternary complex.** NOS1AP (CAPON) is the dedicated ligand of the nNOS PDZ domain inside the NMDA-receptor–PSD95–nNOS ternary complex; NOS1AP/nNOS coupling regulates small GTPases, iron transport, p38MAPK-linked excitotoxicity and anxiety, and NOS1AP is genetically linked to schizophrenia, PTSD, autism and cardiovascular disease (Li-Li Li et al., J Neurosci 2015;35(19):7349–64, PMID 25972165, doi 10.1523/JNEUROSCI.0037-15.2015). The nNOS N-terminus (nNOS1-133, the extended PDZ domain) is sufficient to displace endogenous nNOS from PSD-95 when overexpressed (Candemir et al., Eur Neuropsychopharmacol 2023;67:66–79, PMID 36513018, doi 10.1016/j.euroneuro.2022.11.006). The extended nNOS PDZ domain is structurally solved with an associated peptide (Solution structure of the extended nNOS PDZ domain complexed with an associated peptide, doi 10.1038/8216), and its atypical β-hairpin finger is structurally confirmed in isolation (doi 10.1046/j.1432-1327.2000.01318.x); the nNOS PDZ groove recognizes non-canonical C-terminal peptide sequences (doi 10.1038/nbt0497-336; specificity revisited: doi 10.1074/jbc.m116.724427).

**THE HETERODIVALENT MAP (the key structural finding).** NOS1AP recruitment to nNOS differs radically from classical PDZ docking: the C-terminal PDZ-ligand motif does NOT bind nNOS by multiple assay methods; full-length NOS1AP nonetheless forms an unusually stable complex with nNOS; the discrepancy resolves to a novel INTERNAL region of NOS1AP termed the **ExF motif** — the actual binder — while the C-terminal motif is **neither sufficient nor necessary but stabilizes** the complex; the interaction is therefore targetable at **two distinct sites**; uncoupling was demonstrated in rat cortical neurons and organotypic hippocampal slices with either the previously described ligand TAT-GESV or ExF-motif-bearing NOS1AP fragments even when the C-terminal critical residues are mutated (Li-Li Li et al. 2015, PMID 25972165). Functionally, the nNOS-binding region of NOS1AP is **residues 396–503** (Candemir et al. 2023: rAAV-NOS1AP396-503 acts as dominant-negative in mPFC). Program consequence (already stated in brief, now residue-anchored): **a terminal-motif-only disruptor is mechanistically incomplete**; complete uncoupling in principle requires engagement of the internal ExF region, though in-vivo peptide data (below) show partial uncoupling via the terminal/stabilizing handle is behaviorally effective.

**Pharmacological engagement sites.**
- **Tat-CAPON-12C** = TAT + the C-terminal 12 aa of CAPON; delivered to hippocampus it dissociates CAPON from nNOS and is anxiolytic; CAPON-20C and CAPON-125C overexpression do the same (Li et al., Nature Medicine 2014;20(9), PMID 25129479, doi 10.1038/nm.3644).
- **ZLc-002**, a small-molecule nNOS–CAPON uncoupler, binds the canonical carboxylate-binding region of the nNOS PDZ domain — the GLGF loop (Gly21-Leu22-Gly23-Phe24) and Arg79 (Nature Medicine 2014 supplementary docking/MRS data, 41591_2014_BFnm3644 supplementary PDF). Systemically active: IV in chronic-mild-stress mice (BJP, doi 10.1111/bph.15084) and systemic + intracortical after stroke (Stroke 2019, PMID 30727847, doi 10.1161/STROKEAHA.118.022647).
- Interpretation caveat (F2 material): ZLc-002's site is defined at docking/mapping level (GLGF/Arg79), not by a co-crystal; there is no high-resolution co-structure of full-length NOS1AP on nNOS. The two labs' mechanistic stories (terminal-motif competition, Zhu lab; internal-ExF necessity, Courtney lab) are reconcilable only if the internal region docks as a pseudoligand into the canonical groove that ZLc-002 occupies — plausible but unproven.

**State-change evidence.** Chronic mild stress massively increases nNOS–CAPON coupling in mouse hippocampus and uncoupling rescues CMS anxiety-like behavior; downstream behavioral effect runs through **Dexras1–ERK** signaling; small-molecule uncouplers act rapidly (Li et al. 2014, PMID 25129479). After ischemia, coupling increases and uncoupling (AAV-CAPON-125C, Tat-CAPON-12C, ZLc-002) promotes recovery via structural neuroplasticity — dendritic remodeling, spine density, mEPSC frequency — without affecting infarct size or neuronal loss (Stroke 2019, PMID 30727847). BJP uncoupler study: ZLc-002 and Tat-CAPON-12C reverse CMS-/corticosterone-induced anxiety, increase synaptogenesis and dendritic remodeling, and activate the CREB–BDNF pathway; coupling quantified by co-IP and proximity ligation assay (PLA) — the engagement assay to reuse (doi 10.1111/bph.15084).

**Akathisia mapping (hypothesis, not established).** The corpus phenotype — terror qualitatively distinct from anxiety, autonomic broadcast (racing heart, adrenaline dumps, burning skin), evening peak — is an amplifier-state signature. The entry hypothesis is: chronic D2 blockade produces a chronic-stress-like hyper-coupled nNOS–CAPON state in mPFC/hippocampus/accumbens shell, amplifying the aversive interoceptive component, exactly the state CAPON uncouplers reverse in CMS. Nothing in the collected corpus or the controlled-evidence league table touches nNOS–CAPON; Nos1 KO mice show DECREASED anxiety-like behavior (direction consistent), and nNOS catalytic inhibition has a separate, motor-side history (see F1).

## 2. Existing tools and reagents

| Tool | Level | Status |
|---|---|---|
| **ZLc-002** | small-molecule uncoupler, systemically active (IV/i.p.) | preclinical; anxiolytic (CMS), stroke-recovery, likely neuro-pain (Pain 2018, doi 10.1097/j.pain.0000000000001152); no human data, no approved indication |
| **Tat-CAPON-12C** | cell-penetrant peptide (terminal handle) | published in 3 in-vivo models (Nat Med 2014; BJP 2020; Stroke 2019); hippocampal infusion feasible |
| CAPON-20C / CAPON-125C overexpression constructs | dominant-negative fragments | published (Nat Med 2014; AAV-CAPON-125C-GFP in Stroke 2019) |
| **rAAV-NOS1AP396-503** / rAAV-nNOS1-133 | AAV dominant-negatives acting on the internal binder / on nNOS–PSD95 | published with mPFC stereotaxy + full behavioral battery (Candemir 2023, PMID 36513018) |
| TAT-GESV | previously described nNOS-PDZ ligand peptide | published (Courtney 2015) |
| ZL006 / IC87201 / NA-1 (nerinetide, Tat-NR2B9c) | ternary-complex (nNOS–PSD95) uncouplers | adjacent tools; **NA-1 is the only CNS PPI-disruptor that reached a stroke RCT with benefit signal** (Li-Li Li et al. 2015) — the delivery/safety precedent for CNS PPI peptides |
| Coupling readouts | co-IP + **in-situ PLA** | validated for this exact target (BJP 2020) |
| Nos1ap-KO mice; NOS1AP L/S splice variants | genetics | established |

## 3. Candidate agents

**Drug-level:** ZLc-002 is the only systemic small molecule with in-vivo CNS efficacy data at this interface (anxiolysis in CMS, recovery promotion in stroke, neuropathic-pain suppression). Not approved, not in clinical development for any psychiatric indication. A ZL006/NA-1-class ternary-complex agent is the pharmacologically adjacent alternative. QTc note: NOS1AP itself is a replicated QTc GWAS locus and CAPON functionally reduces ICa,L and raises IKr (PLoS ONE 2010, doi 10.1371/journal.pone.0004333; J Physiol 2013, doi 10.1113/jphysiol.2013.254920) — so CAPON-ABUNDANCE or global-NOS1AP-level interventions carry cardiac liability; interface-level uncoupling (nNOS-binding face) does not touch the cardiac KCNQ1/ICa,L arm, which is precisely why the interface strategy is preferred over any CAPON knockdown.
**Tool-level:** Tat-CAPON-12C and AAV-NOS1AP396-503/nNOS1-133 are the ready-made orthogonal perturbation pair (peptide-pharmacology vs viral dominant-negative) for validation experiments; PLA kits/antibody pairs are the engagement assay.

## 4. The ONE discriminating experiment

**Model:** Male rats, chronic haloperidol (or clinically-real risperidone) 21–28 d followed by challenge/withdrawal — the program's amplifier model. Four measurements in one design:
1. **Engagement:** in-situ PLA for nNOS–CAPON coupling in mPFC, hippocampus, accumbens shell ± BLA, drug-naïve vs chronically-treated (the BJP 2020 assay, repurposed).
2. **Affective axis:** haloperidol-conditioned taste avoidance (validated aversive interoceptive signal of D2 blockade) and/or conditioned place aversion, plus autonomic proxy (telemetry HR/HRV + corticosterone at challenge).
3. **Motor axis (dissociation control):** bar-test catalepsy + akathisia-like restlessness scoring, with open-field to catch sedation.
4. **Cognition safeguard:** spontaneous alternation + social recognition (the exact tasks that fail in Candemir 2023).

**Orthogonal-perturbation validation design (explicit):** two mechanism-independent modalities must CONVERGE — (a) systemic ZLc-002 dosed to PLA-confirmed coupling reduction; (b) stereotaxic rAAV-NOS1AP396-503 dominant-negative in mPFC/hippocampus. Either alone is suggestive; both reproducing the same dissociated profile is the validation standard (peptide competition vs viral dominant-negative vs small molecule engage different faces of the same PPI — the strongest design available without genetics in humans).

**Prediction if the target is real:** chronic D2 blockade raises coupling-PLA signal; both perturbations reduce conditioned aversion and autonomic measures WITHOUT changing catalepsy and without cognitive decline.

**What result kills the target:**
- No coupling increase under chronic D2 blockade → target not engaged by the disease state → dead for akathisia regardless of the anxiety literature.
- Coupling ↑ but neither perturbation moves aversion/autonomic readouts while motor stays flat → amplifier not causal → dead.
- Benefit co-tracks catalepsy change, locomotor decline, or cognition worsening → sedation/motor confound or the F3 cognitive trade-off → demoted/blacklisted.

## 5. F1–F4 audit

- **F1 — PASS (conditional).** Interface disruption spares nNOS catalytic activity (NO/cGMP homeostasis and vascular roles preserved) and spares NOS1AP cardiac arm (QTc/ICa,L) by design; avoids all Gq/D2/NMDAR/anticholinergic liabilities. **Flag:** nNOS CATALYTIC inhibition is a different, motor-liability pharmacology — NOS inhibition cross-tolerizes with antipsychotic catalepsy in mouse lateral striatum (Fundam Clin Pharmacol 2019, PMID 29664745) — any drift from interface to catalytic targeting is F1-fail.
- **F2 — FLAG.** Two-lab mechanistic discordance: Zhu lab's Tat-CAPON-12C (terminal motif) vs Courtney lab's "terminal motif is not a binder; ExF internal region is" (J Neurosci 2015); ZLc-002 site defined by docking, no co-structure; anxiolytic line single-group (Zhu lab + collaborators) across its three papers.
- **F3 — FLAG (the named cognitive trade-off).** mPFC disruption impairs social recognition, spatial WM capacity and ASR habituation while leaving anxiety/exploration/social interaction intact (Candemir 2023); the complex is required for normal mPFC plasticity-dependent cognition; NO-cGMP-PKG→ERK gene expression in lateral amygdala is fear-memory machinery (Learn Mem 2010, doi 10.1101/lm.1592510); NOS1AP protein levels are altered in BA46/cerebellum in schizophrenia (Schizophr Res 2010, doi 10.1016/j.schres.2010.05.009) and NOS1AP is a replicated schizophrenia-susceptibility gene (Curr Psychiatry Rep 2008, doi 10.1007/s11920-008-0027-0; Am J Psychiatry 2009, doi 10.1176/appi.ajp.2008.08081266) — chronic uncoupling mimics a disease-associated direction. Mitigation: state-selective/short-course dosing with cognition co-endpoints; extinction direction is partly favorable — 7-NI before context re-exposure attenuated conditioned fear and facilitated extinction (Int J Neuropsychopharmacol 2015, doi 10.1093/ijnp/pyv005).
- **F4 — PASS.** Competitive orthosteric interface disruption (peptide, dominant-negative fragment, or groove-site small molecule) — no allosteric state-stabilization, no negative cooperativity, monotonic dose-response expected; heterodivalency means partial uncoupling is a real dosing question, but it is a coverage question, not a direction-instability mechanism.

## 6. What would SURPASS this target

1. **The ExF-site selective chemistry.** A small molecule or macrocycle engaging the internal ExF-region contact (the true per-site binder) while leaving the stabilizing terminal contact and the PSD95 arm untouched would be a strictly cleaner tool than Tat-CAPON-12C and would resolve the two-lab discordance by construction.
2. **Effector-level convergence.** If the aversive gain of nNOS–CAPON runs through Dexras1–ERK (Nat Med 2014), an effector node (Dexras1 or the ERK-gene-expression step shared with NO-cGMP-PKG plasticity) would supersede the interface: it would collapse the amplifier portfolio (α1-Gq, KOR-dynorphin, nNOS-CAPON) onto one downstream druggable point with a single F3 surface.
3. **Human anchoring.** NOS1AP risk-allele / QTc-locus stratification in antipsychotic-treated cohorts, plus a coupling-PLA or CSF-proximity correlate vs akathisia severity (BARS), would convert this from animal-model-adjacent to same-disorder evidence — currently it has zero akathisia data, and that is its weakest credential.
4. **State-selective delivery.** An exposure-gated or stress-state-selective uncoupler (dosing guided by coupling-PLA) would beat the current round-the-clock peptide/small-molecule paradigms and neutralize the chronic-uncoupling cognitive risk.

## 7. Bottom line (3 lines)

1. nNOS–CAPON is the only amplifier-axis candidate with a residue-anchored, two-site (ExF internal + terminal-stabilizing) interface map, in-vivo state-coupling increases under chronic stress, and a systemically active small-molecule uncoupler (ZLc-002) — but nothing at all connects it to akathisia or D2 blockade.
2. Honest position: an affective/autonomic-burden add-on for the terror/adrenaline layer of akathisia, with a real cognitive flag (mPFC social recognition/spatial WM, Candemir 2023) and a two-lab mechanism discordance that caps it at Tier-2 until the orthogonal-perturbation dissociation experiment runs.
3. Verdict: conditional amplifier candidate — the ONE discriminating experiment (chronic D2-blockade aversion vs catalepsy dissociation, PLA engagement, ZLc-002 + AAV-NOS1AP396-503 convergence) either upgrades it to the amplifier tier's flagship or kills it unambiguously; any cognitive worsening or motor confound kills it outright.
