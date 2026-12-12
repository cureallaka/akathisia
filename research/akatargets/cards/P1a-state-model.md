# P1a — State Model: Striatal/Neural States Underlying Drug-Induced Akathisia Subtypes

**Program:** akathisia mechanistic-target hierarchy (akatargets) · 2026-11-28
**Written by:** z-ai/glm-5.3-flash agent (DSH subagent), executing task P1a after reading 00/01/03.
**Purpose:** consolidates the four distinct striatal/neural states so downstream tiers annotate every target with **subtype × region × direction**. Each state gives: primary measurement, direction of abnormality, best-matching human subtype, phenotype-distance audit. §6 = union list of state-dependent molecular findings. §7 = consequences for the hierarchy. §8 = provenance (what was/wasn't re-verified).

---

## 0. Conventions

**0.1 Phenotype-distance scale** (used in every audit; the program's vocabulary — same-disorder / same-circuit / adjacent / animal-only — maps onto it):

| Code | Meaning |
|---|---|
| **PH** | Human akathisia measurement (BARS, subjective vs objective, RCT-level drug estimates) |
| **PT** | Human tissue correlate (post-mortem, PET) |
| **P1** | Non-human primate, akathisia-like scale under D2-class challenge |
| **P2** | Rodent, akathisia/tardive-akathisia scoring in a D2-antagonist paradigm |
| **P3** | Rodent EPS proxy: catalepsy bar test, haloperidol hypolocomotion, VCMs, chewing movements (parkinsonism/dyskinesia co-phenotypes) |
| **P4** | Rodent different-construct behavior (cocaine cross-sensitization hyperlocomotion, cue-seeking) |

Distance increases PH → PT → P1 → P2 → P3 → P4. **P4 endpoints are explicitly NOT akathisia patterns** (Teicher criterion: akathisia = activation *without* ambulation).

**0.2 Naming rule:** "iMSN/D2-MSN" is a cell-type label reused across states with OPPOSITE directions (01 §3.1). No target may be named "the iMSN target" without state annotation.

---

## 1. STATE 1 — Acute D2-blockade striatal state (iMSN over-drive; catalepsy axis)

**Construct.** Hours-to-days D2 blockade → loss of Gi brake on striatopallidal (indirect-pathway iMSN) population → iMSN over-recruitment. This is the acute pole of the generator axis. Pharmacological signature: interventions that *lower* iMSN drive (A2A antagonism on iMSNs; M1/Gq cholinergic-support blockade; α2δ-exploratory) relieve the acute phenotype; interventions that *raise* iMSN cAMP (A2A agonism, PDE10A inhibition) induce or worsen it.

**Primary measurement.**
- Animal: catalepsy bar test (dorsal-striatum-dependent); haloperidol-induced hypolocomotion; CGS-21680-induced catalepsy; reserpine catalepsy.
- Primate: akathisia-like behavior scale after MP-10 (PDE10A inhibitor) or aripiprazole (Bleickardt; PMID 24211858).
- Human: BARS in acute antipsychotic akathisia. No direct human neural measurement of this state exists (occupancy correlations only).

**Direction of abnormality:** iMSN output UP (over-drive); iMSN cAMP/PKA gain UP. In this state, "more iMSN" = worse.

**Human subtype mapping:** acute antipsychotic-induced akathisia (the classic β-blocker/benzo trial population; parkinsonism overlap is highest here).

**Phenotype-distance audit:**
- Catalepsy bar test (**P3**): same trigger pharmacology, wrong phenotype facet — rigidity/immobility, not urge-to-move; akathisia and parkinsonism dissociate clinically.
- Haloperidol hypolocomotion (**P3**): motor-suppression proxy; no restlessness construct.
- CGS-21680 / reserpine catalepsy models (**P3**): pharmacology-dissociation value, phenotype distance high.
- MP-10/aripiprazole primate akathisia-like scale (**P1**): the closest animal proxy on record — drug-induced, akathisia-scored, primate; still no subjective-urge dimension.
- Human BARS (**PH**): unmodeled subjective>objective dissociation is the single largest phenotype gap for this state.

**Direction consequences for the hierarchy:** A2A antagonism is clean State-1 pharmacology but carries (i) the A2A–D2 heterotetramer F4 constraint (§6.5), (ii) chronic-state direction reversal (State 2), and (iii) adaptation risk (§6.5). Tier-2 ceiling per 01 §1a.

---

## 2. STATE 2 — Chronic/tardive dorsal-striatal iMSN hypoactivation state

**Construct.** Weeks-to-years D2-antagonist exposure → tardive/persistent pole. Dorsal (and ventral) striatum shows **reduced iMSN activation** — loss-of-function, not over-drive. The direction flip vs State 1 is the program's central structural finding (01 §3.1): the same cell-type label carries opposite abnormal directions on opposite time scales.

**Ground truth (program files).** Nagaoka 2023 line: (i) acetaminophen improved tardive akathisia in D2-antagonist rats via AM404 → striatal TRPV1 → iMSN/preproenkephalin ventral-striatal neuron restoration (PMID 36522124; verified first-author record: Nagaoka K, Nagayasu K, Shirakawa H, Kaneko S, J Pharmacol Sci 151:9–16, 2023, DOI 10.1016/j.jphs.2022.10.006); (ii) A2A agonist CGS-21680A (incl. intrastriatal) restored reduced dorsal-striatal iMSN activation and improved chewing movements (01 §1a). Bibliographic note for auditors: the A2A-agonist arm is most plausibly **Asaoka et al., Front Neurosci 16:1082375 (2023), PMID 36760795** — "Enhancement of adenosine A2A signaling improves dopamine D2 receptor antagonist-induced dyskinesia via β-arrestin signaling" (title verified this session; same Kyoto co-author network: Nagayasu/Shirakawa/Kaneko). The β-arrestin link in that title is a NEW verified detail for this state.

**Primary measurement.**
- Rat D2-antagonist paradigm: chewing-movement counts (tardive-like orofacial), tardive-akathisia scoring; dorsal-striatal iMSN activation readout (indirect-pathway marker; preproenkephalin enrichment named for the acetaminophen arm).
- Human: BARS in tardive akathisia; no iMSN-specific human assay.

**Direction of abnormality:** iMSN activation DOWN (hypoactivation); restoring it = benefit. A2A agonism and TRPV1 activation both act in the RESTORE direction — opposite sign to State 1.

**Human subtype mapping:** tardive akathisia (long exposure, persistence). Chronic rodent paradigms reproduce exposure duration but not multi-year human phenomenology.

**Phenotype-distance audit:**
- Chewing movements (**P3**): dyskinesia proxy; TD ≠ akathisia (dissociable); rat scoring unvalidated against BARS.
- Tardive-akathisia rat scoring (**P2**): same-named phenotype in rodent; construct validity asserted by motor scoring only.
- iMSN-activation restoration: circuit-level mechanistic anchor — its value is *intervention-direction validation*, not phenotype modeling.
- Acetaminophen translation: animal-only; no human akathisia trial exists.

**Direction consequences:** the A2A axis flips sign between States 1 and 2 → every A2A entry must be state-split; TRPV1/AM404 and all "restore-iMSN-activation" interventions are tardive-direction-specific.

---

## 3. STATE 3 — Withdrawal/persistent accumbens-core D2-MSN hyperexcitability (persistence/supersensitivity state)

**Construct.** Chronic haloperidol + withdrawal → long-lasting pre-, post- and perisynaptic plasticity in **nucleus accumbens core (NAcore) D2-MSNs**: CP-AMPAR insertion, loss of D2-dependent inhibitory signaling, hyperexcitability prominent in a subpopulation (21% of D2-MSNs). This is the persistence axis substrate and the "maintenance mechanism" of 00 §2a. Verified record: **Kruyer A, Parrilla-Carrero J, Powell C, Brandt L, Gutwinski S, Angelis A, Chalhoub RM, Jhou TC, Kalivas PW, Amato D. Mol Psychiatry 26(11):6159–6169 (2021); DOI 10.1038/s41380-021-01235-6.**

**Corrections that MUST travel with this state (03 §A):**
1. "D2 density unchanged" = **bulk Western blot only** — no surface Bmax or conformational measure.
2. Impaired currents: abstract-level claim is loss of D2-dependent IPSCs; program-level correction — the readout was the **D2/Gi–GIRK reporter**, not direct GABA IPSCs.
3. Rescue = **neuronal hM4Di (Gi) in D2-MSNs, NOT astrocytic**; El Hage 2015 (PMID 25823912): nonspecific NAc inactivation (GABA agonists) FAILS to suppress supersensitivity → cell-type specificity is real.
4. CP-AMPAR recruitment **inferred from rectification index; NOT NASPM-confirmed**, and no CP-AMPAR-selective behavioral rescue in the qualifying model. IEM-1460-type pore blockers suppress FSIs → dyskinesia/dystonia-like movements: composition selectivity ≠ cell-pathology selectivity.
5. Behavioral phenotype = **cocaine cross-sensitization hyperlocomotion** (+ disrupted extinction learning, augmented cue-induced seeking, treatment-resistance endophenotypes per abstract) — **NOT an akathisia pattern** (Teicher: activation WITHOUT ambulation). **VCMs were dissociated from supersensitivity in the same paper.**

**Primary measurement.**
- Animal: whole-cell electrophysiology in NAcore D2-MSNs (rectification index; D2/Gi–GIRK reporter currents); chemogenetic rescue; locomotor cross-sensitization.
- Human: none. Mapping is by exposure profile (cessation/rebound, persistence) and by the supersensitivity construct (Chouinard-type supersensitivity psychosis/rebound literature carried in the paper).

**Direction of abnormality:** D2-MSN inhibitory signaling DOWN; excitability UP; CP-AMPAR at synapses UP (all in NAcore, withdrawal phase). Distinct from State 1: both are "output UP" but differ in region (dorsal vs NAcore), mechanism (acute occupancy vs plasticity-maintained), and timing — **do not merge**.

**Human subtype mapping:** withdrawal-emergent and persistent akathisia (SNRI/benzo cohort: ~2-year persistence, windows-and-waves). Best *exposure-profile* fit; the SNRI/benzo trigger is not a D2 antagonist, so this state is a mechanism template, not a demonstrated identity.

**Phenotype-distance audit:**
- Cocaine cross-sensitization/hyperlocomotion (**P4**): different construct; locomotion direction is opposite to the akathisia demand (activation without ambulation).
- Extinction/cue-seeking (**P4**): treatment-resistance endophenotype adjacency.
- VCMs (**P3**): present but dissociated from supersensitivity — a negative control inside the source paper itself.
- Electrophysiological state: mechanism-anchoring, not phenotype — its value is the causal-rescue proof (hM4Di prevented supersensitivity), the strongest causal maintenance-lesion evidence in the file set.

---

## 4. STATE 4 — Accumbens-shell adrenergic amplifier state

**Construct.** Loonen–Stahl 2011: reduced dopaminergic tone in accumbens core+shell → compensatory adrenergic stimulation preferentially in **shell** → core/shell mismatch → akathisia. Amplifier axis: gain on the aversive and autonomic components, not the generator.

**Primary measurement — the honest audit point: there is no direct human assay of this state.** Measurement is pharmacological-direction inference plus one human tissue correlate:
- Post-mortem: **α1-adrenoceptor upregulation after chronic neuroleptic exposure** (Sharp 2007, PMID 17448072) — the closest human-tissue correlate in the file set.
- Slice physiology: α2 (not α1B) disengages feedforward inhibition in NAcb shell (J Neurosci 2021).
- Tracing: A2/NTS (not LC) supplies most accumbens-shell NE.
- Drug-level directions (PH evidence): mirtazapine ≤15 mg (Tier-2 top: Poyurovsky 2003/2006, Praharaj 2015 meta, Gerolymos 2024 NMA SMD −1.20), mianserin −0.81, trazodone −0.84 (5-HT2A + α1), cyproheptadine RCT (direction-carrier, F1 polyvalent), prazosin nomination, clonidine/guanfacine weak positives.

**Direction of abnormality:** shell adrenergic gain UP (compensatory); postsynaptic α1-Gq amplifier UP. **The LC-faucet direction is falsified at drug level:** mianserin/mirtazapine RAISE NE yet work (01 §3.5). Amplifier entries must act postsynaptically (α1-Gq interface) or at β/Gs effector level, never by lowering LC output.

**Sub-node direction tension (new synthesis note):** α2 blockade helps (mianserin, and the α2 arm of mirtazapine) while α2 agonism (clonidine) has weak tardive-akathisia case positives — receptor-level attribution on α2 is unsecure (F2-style flag). The α1 and 5-HT2A arms carry the cleaner directions.

**Human subtype mapping:** cross-subtype amplifier — the autonomic broadcast (racing heart, adrenaline dumps, sweats, burning/"…" skin), terror/dysphoria of the corpus phenomenology map here; strongest behavioral expression in the withdrawal-SNRI/benzo cohort, but not subtype-specific.

**Phenotype-distance audit:**
- Slice/feedforward-inhibition physiology and tracing: mechanism-anchoring with **no** akathisia behavioral endpoint → animal-only, but with the *lowest* phenotype distance on the human side of any state (drug-level RCT estimates + tissue correlate).
- Pharmacological-direction inference (**PH-adjacent**): confounded because mirtazapine/mianserin are polyvalent — amplifier attribution rides on subcomponents (5-HT2A dominance at low dose).
- Sharp 2007 (**PT**): tissue correlate, not a phenotype.
- Net: the distance gradient runs the OPPOSITE way from States 1–3 — animal evidence thinnest, human pharmacology densest.

---

## 5. (reserved)

## 6. UNION LIST — state-dependent molecular findings

### 6.1 State 1 (acute D2-blockade)
1. D2 receptor occupancy as trigger (Kapur 2000; occupancy logic — program blacklist #4 context).
2. A2A on iMSNs; A2A antagonism reverses haloperidol hypolocomotion (Shiozaki 1999; Weiss 2003); **A1 antagonist DPCPX ineffective** → indirect-pathway selectivity.
3. A2A-knockout mice: reduced haloperidol sensitivity.
4. Preladenant/SCH-412348 attenuate rat catalepsy (Hodgson 2009/2010).
5. SCH-412348 (10–30 mg/kg) reduces/reverses MP-10- and aripiprazole-induced akathisia-like behaviors in Cebus (Bleickardt; PMID 24211858; title verified) — best primate akathisia experiment on record.
6. CGS-21680 catalepsy model; KW-6002 ED50 0.05 mg/kg (CGS-21680 catalepsy) / 0.26 (reserpine) (Shiozaki 1999) → **A2A agonism is itself pro-catalepsy**.
7. PDE10A inhibition (MP-10) induces akathisia-like behavior — convergent cAMP gain on iMSNs.
8. Istradefylline: anti-catalepsy locus = ventrolateral striatum (Salamone 2008); Cebus EPS delay 57–100 mg/kg p.o. ≥6 h (Varty 2008); no dyskinesia in rats (Jones 2013) vs dyskinesia-dominant AE in PD trials — direction-ambiguous AE profile.
9. LRRK2: MLi-2 attenuates acute/subchronic catalepsy; effect NOT persistent at chronic timepoint.
10. HDAC1: striatal overexpression worsens catalepsy; CRISPR knockdown improves (aged mice; catalepsy endpoint, not supersensitivity).
11. β-arrestin-biased D2 ligands UNC9975/UNC9994: antipsychotic-like WITHOUT catalepsy, Arrb2-dependent (PMID 22025698); UNC9994+haloperidol synergy (PMID 39612588) → biased agonism can decouple efficacy from this state's phenotype.
12. Exploratory only: α2δ (gabapentinoid) direction — reduced glutamatergic drive to iMSNs; no state-change evidence.

### 6.2 State 2 (chronic/tardive dorsal-striatal)
1. Reduced dorsal-striatal iMSN activation in chronic D2-antagonist rats; restored by acetaminophen (AM404 → striatal TRPV1) and by A2A agonist CGS-21680A (incl. intrastriatal) (Nagaoka 2023 line: PMID 36522124; PMID 36760795).
2. Striatal TRPV1 node (AM404 direction; capsaicin is NOT a demonstrated treatment).
3. GRK3 ↓ in ventrolateral caudate-putamen after 21 d haloperidol (Ahmed 2008, PMID 18178904); clozapine-specific: arrestin2/GRK2 ↑ + sustained ERK2 activation in vlCPu, haloperidol did NOT — regional drug divergence within the same exposure paradigm.
4. Kinase-dead GRK3 and isolated RGS-homology domain suppress LID by sequestering striatal Gq (Ahmed 2015, PMID 26043205) — kinase-independent bridge to the α1B–Gq/11 amplifier interface; LID endpoint = adjacent-disorder evidence.
5. GRK6/ARRB2 ratio ↑ + DRD2 density ↑ in haloperidol supersensitivity rats (Oda 2015, PMID 26174132); GRK6-KO psychostimulant supersensitivity + enhanced D2-like coupling (Gainetdinov 2003, PMID 12718862) — bridges toward State 3.
6. PKA RII isoforms ↑ (Dwivedi 2002); PKCα/ε ↓ chronically (Dwivedi 1999).
7. Negatives: RGS4 NOT altered by chronic haloperidol (Mirnics 2001); DARPP-32/NCS-1 expression unchanged.
8. GSK-3 direction ambiguous (TAAR1-KO vs haloperidol-DSS).
9. Striatal A2A–D2 heteromerization decreased in schizophrenia post-mortem; antipsychotic treatment associated with restoration (Valle-León 2021, Neuropsychopharmacology 46(3):665–672) → heteromer disruption contra-indicated on direction (strengthens F4).
10. Human tissue: α1-adrenoceptor upregulation with chronic neuroleptic exposure (Sharp 2007, PMID 17448072) — shared with State 4.

### 6.3 State 3 (withdrawal/persistent accumbens-core)
1. CP-AMPAR insertion in NAcore D2-MSNs (rectification index; NOT NASPM-confirmed in the qualifying model).
2. Loss of D2-dependent inhibitory signaling in D2-MSNs (abstract-level IPSC loss; program caveat: D2/Gi–GIRK reporter readout).
3. Hyperexcitability concentrated in a subpopulation (21%) of D2-MSNs.
4. Chemogenetic Gi restoration (hM4Di, neuronal) prevented behavioral supersensitivity — strongest causal rescue on record; bypass does NOT identify the native lesion; normal-state sparing untested.
5. El Hage 2015 (PMID 25823912): nonspecific NAc inactivation fails to suppress supersensitivity → cell-type specificity real.
6. Behavioral anchors: cocaine cross-sensitization, disrupted extinction learning, cue-induced seeking (P4 constructs); VCMs dissociated.
7. PLG/CLG-sensitive D2 adaptation — treatment-history-dependent prevention AND post-haloperidol attenuation of behavioral supersensitivity + receptor-binding-site upregulation; peptide-only groups unchanged; CLG alone increased apomorphine stereotypy with opposite regional effects; PLG/PAOPA = heterotropic POSITIVE modulation (allosteric conformational stabilization → F4-flag). Conditional treatment-history selectivity, not a clean state sensor.
8. CaM/CaMKII: withdrawal ↑ (Lau 2003); confound — haloperidol itself inhibits CaMKII (PMID 21436292).
9. Astrocytic positioning/GLT-1: Kimura DSS found GLT-1 INCREASED — direction conflict.
10. Negatives/ambiguous: AC/PDE negative (Vonvoigtlander); GSK-3 ambiguous; ERK direction-wrong (D2-MSN ERK deletion → hyperlocomotion; Hutton 2017, PMID 28733355); CDK5/JNK none; DARPP-32/NCS-1 unchanged; D2-high contested (DBH-KO negative) — NOT a target; Drd2 epigenetics: no causal supersensitivity lesion.
11. RGS9-2: KO → abnormal involuntary movements after D2-blockade→D2-activation (Kovoor 2005, PMID 15728856 — closest rodent pharmacology to withdrawal-rechallenge dyskinesia); NAc RGS9-2 overexpression ↓ cocaine AND D2-agonist responses (Rahman 2003, PMID 12818179); MPTP monkey striatal overexpression ↓ LID but diminishes ropinirole's anti-parkinsonian effect (Gold 2007, PMID 18160641 — F3 flag); GAP for Gi/Go, D2R-preferring (Masuho 2013); activity-dependent uncoupling RGS9-2/R7BP → degradation (Anderson & Martemyanov 2009); ablation alters D2-MSN NMDAR via eCB retrograde signaling (Song 2018).
12. TAAR1-KO = postsynaptic-D2 supersensitivity (Espinoza 2015, PMID 25721394); ulotaront phase 3 (F1 breadth flag; genetic, not exposure, model).
13. TNFα–AMPAR adaptive brake: prolonged D2 blockade ↑ striatal TNFα; TNFα internalizes CP-AMPARs preferentially; NECESSARY to reduce haloperidol EPS (Lewitus 2014, PMID 24790185) — endogenous brake on the exact insertion event; NOT a target (removal = F3).
14. PDLIM5/PKCε: chronic haloperidol ↓ Pdlim5 mRNA (PFC — region caveat); PKCε-translocation blockade protects against METH hyperlocomotion.
15. D2–GluN2B interface (accumbal aversive learning, input-specific, canonical-D2-sparing): same-cell-type anchor as this state's excitatory-drive lesion; carries the greatest motor/TD-plasticity trade-off scrutiny (GluN2B in iMSNs drives LID).
16. NAC/xCT cystine-glutamate axis: mechanistically adjacent (glutamate homeostasis at the same synapses); clinical nulls in the withdrawal corpus (n=107, 522).

### 6.4 State 4 (accumbens-shell amplifier)
1. Loonen–Stahl 2011 model (core/shell dopaminergic deficit → shell adrenergic compensation → core/shell mismatch).
2. A2/NTS-dominant NE innervation of accumbens shell (tracing studies) — anatomically severs the state from LC-faucet pharmacology.
3. α2 (not α1B) disengages feedforward inhibition in NAcb shell (J Neurosci 2021).
4. α1B ICL3 (Lys240–His252)–Gq/11 interface nomination; α1A–RGS2 (molecular-glue direction; single-dose eticlopride RGS2 mRNA ↑ +71%; NO chronic state study; RGS2 = Gq-GAP).
5. nNOS–CAPON/NOS1AP — affective amplification component; mPFC cognitive flag on disruption (social recognition/spatial WM).
6. KOR→p38α aversion branch — F3: p38 deletion removes compensatory desensitization; no state-change in p38.
7. α1 upregulation post-mortem with chronic neuroleptic exposure (Sharp 2007, PMID 17448072) — human-tissue correlate.
8. Drug-level PH directions: 5-HT2A class SMD −1.07 (Schizophr Bull 2026 NMA); trazodone −0.84 (α1 arm; crossover without reported sedation); mianserin −0.81 (α2 paradox); mirtazapine ≤15 mg Tier-2 top; cyproheptadine RCT (ARR 0.52, NNT ≈2; F1 polyvalent but direction-carrier); clonidine/guanfacine weak positives (α2 direction tension); prazosin nomination only (F1 hypotension flag).
9. RGS4 negative (Mirnics 2001) — cross-reference from 6.2 item 7.

### 6.5 Cross-state constraints
1. **A2A–D2 heterotetramer negative cooperativity** → non-monotonic D2 modulation by A2A ligands; conformational preference is ligand-dependent (SCH-58261/preladenant inverse-agonist-like; istradefylline/caffeine neutral) (Bonaventura 2015; Orru 2011; Fernández-Dueñas state-binding). Permanent F4 constraint on EVERY A2A nomination, both directions.
2. **TNFα–AMPAR brake**: any CP-AMPAR-blocking strategy in State 3 must preserve the endogenous brake (removal = F3).
3. **Haloperidol-CaMKII inhibitor confound** (PMID 21436292) contaminates any CaMKII claim built on haloperidol preparations.
4. **Central negative** (03 §A): no kinase/phosphatase/RGS/HDAC/heteromer node combines direct causal rescue + normal-state sparing.
5. **Adaptation risk**: repeated selective A2A blockade → locomotor sensitization + cross-sensitization (Hsu 2010) — State-1 pharmacology can manufacture State-3-like phenomena.
6. Rejected memory-based claim (audit hygiene): "arrestin3-KO abolishes haloperidol supersensitivity" — no such paper exists; verified equivalents are Oda 2015 + Skinbjerg 2009.

---

## 7. Consequences for the hierarchy

1. **Direction bifurcation matrix.**

| | State 1 acute | State 2 tardive | State 3 withdrawal | State 4 amplifier |
|---|---|---|---|---|
| Output direction | iMSN UP (over-drive) | iMSN DOWN (hypoactivation) | D2-MSN excitability UP (NAcore) | shell NE gain UP |
| A2A direction | antagonism helps | agonism helps | untested; sensitization risk | — |
| Human pharmacology density | high (class estimates) | none (TRPV1/A2A animal-only) | none | high (drug-level SMDs) |

2. **Refuse direction-ambiguous entries.** The same receptor (A2A) helps in State 1 by antagonism and in State 2 by agonism; the CGS-21680 agonism is pro-catalepsy acutely yet restorative chronically — reconciliation must be state- or time-dependent, never collapsed.
3. **"D2/iMSN" is not one target label**: State 1 vs State 3 differ in region (dorsal striatum vs NAcore), mechanism (occupancy-driven vs plasticity-maintained), and timing; State 2 flips the sign. Annotate every target with subtype × region × direction.
4. **Measurement asymmetry must be carried, not collapsed**: States 1–3 are animal-rich/human-poor; State 4 is human-pharmacology-rich with no animal akathisia endpoint. Evidence-distance annotations (PH/P1/P3/P4) travel with every tier entry.
5. **Discriminating experiments** (one per state, for the synthesis agent):
   - S1: SCH-412348-class A2A antagonism against human acute akathisia (BARS) without heteromer-confounded D2 readouts — and pimavanserin's phase-II haloperidol-akathisia signal re-read as the 5-HT2A arm of the same challenge design.
   - S2: replicate the iMSN-restoration direction with a TRPV1-selective (non-acetaminophen) agonist AND an A2A agonist in the same chronic-D2-antagonist cohort — does chronic-only direction reversal hold?
   - S3: CP-AMPAR-selective (NASPM-class) behavioral rescue in the Kruyer model, with an akathisia-pattern readout (activation WITHOUT ambulation) instead of cocaine cross-sensitization.
   - S4: α1-selective (prazosin-class) BARS effect independent of 5-HT2A/sedation in a crossover design.

---

## 8. Provenance

- **Consolidated from 00/01/03 without re-verification**: all construct text, directions, subtype mappings, and every molecular item except the bibliographic records explicitly listed below as "verified this session."
- **Verified this session** (Crossref / PubMed-adjacent records):
  - Kruyer A, et al. "Accumbens D2-MSN hyperactivity drives antipsychotic-induced behavioral supersensitivity." Mol Psychiatry 26(11):6159–6169 (2021); DOI 10.1038/s41380-021-01235-6. Abstract confirms: CP-AMPAR insertion; loss of D2-dependent IPSCs (abstract wording) in NAcore D2-MSNs; 21% subpopulation hyperexcitability; cocaine locomotor sensitization; chemogenetic IPSC restoration sufficient to prevent supersensitivity.
  - Nagaoka K, Nagayasu K, Shirakawa H, Kaneko S. "Acetaminophen improves tardive akathisia induced by dopamine D2 receptor antagonists." J Pharmacol Sci 151:9–16 (2023); DOI 10.1016/j.jphs.2022.10.006; PMID 36522124 (first-author record confirmed — program's "Nagaoka 2023" attribution stands).
  - Asaoka N et al. "Enhancement of adenosine A2A signaling improves dopamine D2 receptor antagonist-induced dyskinesia via β-arrestin signaling." Front Neurosci 16:1082375 (2023); PMID 36760795 (title/journal verified; most plausible citation for the CGS-21680A arm of 01 §1a — minor bibliographic uncertainty flagged for auditors).
  - Bleickardt et al. "Antagonism of the adenosine A2A receptor attenuates akathisia-like behavior induced with MP-10 or aripiprazole in a novel non-human primate model." Pharmacol Biochem Behav; PMID 24211858 (title verified).
  - El Hage C, Bédard AM, Samaha AN. "Antipsychotic treatment leading to dopamine supersensitivity persistently alters nucleus accumbens function." (Neuropharmacology, 2015); PMID 25823912 (title/authors verified).
  - Valle-León M et al. "Decreased striatal adenosine A2A-dopamine D2 receptor heteromerization in schizophrenia." Neuropsychopharmacology 46(3):665–672 (2021) (title/journal verified).
- **Left at program-file level (not re-verified here)**: Shiozaki 1999 / Weiss 2003 / Hodgson 2009–2010 / Hsu 2010 details; J Neurosci 2021 α2-shell physiology; Loonen–Stahl 2011 specifics; Lewitus 2014 / Oda 2015 / Gainetdinov 2003 numeric claims beyond PMIDs; corpus n-numbers.

*Agent-Model: z-ai/glm-5.3-flash · Handoff: task P1a (state model) — no commit made; file write only.*
