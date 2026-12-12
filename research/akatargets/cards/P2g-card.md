# P2g — TARGET DRILL: Persistence/kinase layer (GRK6/ARRB2 · RGS9-2 · GRK3-RH Gq scavenging · CP-AMPAR exchange · D2-MSN Gi restoration)

**Task:** P2g (persistence/kinase layer drill) · Session akatargets · 2026-11-28
**Inputs used:** `00-context-and-brief.md` (F1–F4 rules, generator/amplifier/persistence axes), `01-evidence-snapshot.md`, `03-inputs-collected.md` (§A Snow maintenance audit, §B kinase-hunt report).
**Verification discipline:** facts carried from the three program files are cited to their PMIDs as given there and were NOT re-verified. Every NEW claim introduced by this drill is marked **[V]** and registered in §8 (PubMed/EuropePMC/PMC full-text checks). Where a program-file claim was incidentally cross-checked against its primary abstract, agreement was confirmed (Oda 2015 direction; Ahmed 2015 RH mechanism). Items labeled *synthesis* are compositions of verified facts, flagged as inference.

---

## 1. Interface/residue-level map

### N1 — D2R ↔ GRK6/ARRB2 desensitization-restoration axis (layer rank 1)

Molecular chain: agonist-occupied D2R → intracellular-loop-3 (ICL3) phosphorylation → β-arrestin2 (ARRB2) recruitment → internalization/desensitization. The D2R lacks the long C-terminal tail that carries GRK phosphorylation on most GPCRs; its regulated sites are in ICL3.

- **Residue map (hD2LR numbering; sites conserved in D2SR):** T287/S288 and T293/S296 are constitutively phosphorylated (λ-phosphatase-sensitive but agonist-insensitive); **S317/T318 is the agonist-induced site, phosphorylated by GRK2 and GRK3** (siRNA single and combined; GRK2+3 knockdown synergistic), while **GRK5/GRK6 siRNA has no effect on agonist-induced pS317/pT318**; mutagenesis work (Namkung et al., summarized in Mann 2021) mapped eight GRK2/3 sites and five PKC sites in ICL3; cmpd101 (GRK2/3 inhibitor) fully blocks pS317/pT318 but only partially blocks β-arrestin2 recruitment (phosphorylation-dependent and -independent arrestin components). D2 antagonists haloperidol/L741,626 abolish the agonist-induced phosphorylation (Mann 2021, PMID 33859231 **[V]**). D2R also recruits/activates GRK2 directly, without G-protein activation (Pack 2018, PMID 29487132 **[V]**).
- **GRK6 functional role (in vivo):** GRK6-KO mice are supersensitive to psychostimulants (cocaine, amphetamine), show enhanced striatal D2-like–G protein coupling and augmented agonist locomotor responses — postsynaptic D2-like receptors are physiological GRK6 targets (Gainetdinov 2003, PMID 12718862; Neuron).
- **DSP state-change (the persistence-lesion candidate):** continuous mini-pump haloperidol in Wistar rats → methamphetamine locomotor supersensitivity + striatal DRD2 density ↑; striatal **ARRB2 tended to decrease**, **GRK6/ARRB2 ratio significantly ↑** (Oda 2015, PMID 26174132 **[V]**). Reading: the internalization arm (ARRB2) is depleted relative to kinase output — desensitization machinery out of balance, consistent with failure-to-desensitize supersensitivity.
- **Mechanistic synthesis (this drill, from two verified facts):** antagonist-occupied D2R cannot phosphorylate/recruit the arrestin machinery (Mann 2021) → chronic D2 blockade enforces arrestin starvation → ARRB2 depletion + receptor upregulation (Oda 2015). This makes the GRK6/ARRB2 axis the first persistence node with a coherent blocker→state causal chain, but it remains a *synthesis*, not a demonstrated causal sequence.
- **Causal rescue precedent — adjacent model, NOT the haloperidol-DSP model:** striatal AAV-GRK6 alleviates LID in rodent AND monkey, preserves/prolongs L-DOPA anti-parkinsonian benefit, normalizes supersensitive ERK+p38 challenge responses (Ahmed 2010, PMID 20410529; Ahmed 2015, PMID 25687550 — program inputs). **Gap the nomination must close:** state-change (haloperidol-DSP, correlational) and causal rescue (LID, causal) have never been joined in one model, and the restoration VECTOR is unresolved — the depleted arm in the DSP state is ARRB2 (Oda), while the proven rescue vector is GRK6 overexpression (Ahmed); GRK6's own D2R phosphosites are unmapped (S317/T318 is GRK2/3-only in HEK). This is an F2-grade molecular gap, honestly carried.
- **Pharmacological handle for the ARRB2 branch:** arrestin-biased D2 ligands UNC9975/UNC9994 — D2R/β-arrestin partial agonism **without Gi/o effect** (Allen 2011, PMID 22025698 — program inputs); UNC9994 is purchasable (AdooQ; Mann 2021 methods). UNC9994 (0.25 mg/kg) + haloperidol (0.15 mg/kg) synergistically reverses MK-801/Grin1-KD hyperactivity and PPI deficits; pAkt-S473 proposed as PD biomarker (Lipina 2024, PMID 39612588 **[V]**). Normal-sparing datum for the branch: D2R-arrestin signaling mediates locomotion but NOT incentive motivation (arrestin-biased D2R knock-in in D2-MSNs; Donthamsetti 2020, PMID 30120413 **[V]**) — boosting the arrestin branch is not predicted to produce incentive-motor overdrive.

### N2 — RGS9-2 ↔ Gαi/o GAP node

- **Architecture/interface:** R7-family RGS (DEP–GGL–RH domains); GGL binds Gβ5; the RH domain executes GAP on the Gαi/o switch regions; R7BP (palmitoylated) anchors the complex at postsynaptic membranes. RGS9-2 is the striatal splice isoform and a D2R-preferring GAP for Gi/Go (Masuho 2013 — program inputs). Built-in state sensor: activity-dependent uncoupling of RGS9-2/R7BP → proteasomal degradation (Anderson & Martemyanov 2009 — program inputs) — node abundance is itself use-dependent, which cuts both ways for a "restore it" strategy.
- **Phenotype chain:** RGS9-KO mice show abnormal involuntary movements after a D2-blockade→D2-activation sequence — the closest rodent pharmacology to withdrawal-rechallenge dyskinesia (Kovoor 2005, PMID 15728856); NAc RGS9-2 overexpression ↓ cocaine AND D2-agonist responses (Rahman 2003, PMID 12818179); MPTP-monkey striatal RGS9-2 overexpression ↓ LID without lessening L-DOPA benefit BUT diminishes ropinirole's anti-parkinsonian effect (Gold 2007, PMID 18160641); RGS9-2 ablation reprograms D2-MSN NMDAR via eCB retrograde signaling (Song 2018 — program inputs); RGS9-2 mRNA ↓22% in schizophrenia hippocampus (Seeman 2007 — program inputs; region mismatch — hippocampus, not striatum).
- **Direction problem (layer-internal, this drill's finding):** the Kruyer chronic-haloperidol-withdrawal state has D2-Gi hypo-function (impaired D2 inhibitory currents). A GAP augmentation shortens Gi signals → the RGS9-2-↑ direction is anti-restorative for the withdrawal subtype while pro-suppressive for agonist-excess/LID states. The node is direction-ambiguous ACROSS subtypes — the same subtype×direction bifurcation the program already flagged for the whole indirect pathway (01 §3.1).

### N3 — GRK3-RH ↔ Gαq scavenger (kinase-independent bridge to the amplifier axis)

- **Interface:** the N-terminal RGS-homology (RH) domain of GRK3 binds/sequesters active Gαq; scavenging needs no kinase activity. In hemiparkinsonian-LID rats: striatal GRK3 overexpression attenuates LID, GRK3 knockdown exacerbates; **kinase-dead GRK3 AND the isolated RH domain both suppress LID sensitization, while GRK3 with a disabled RH does not** — the RH/Gq-scavenging function carries the effect; **RH alleviated LID WITHOUT compromising the anti-akinetic L-DOPA effect**; RH-dead mutant ineffective; ΔFosB accumulation blocked (Ahmed 2015, PMID 26043205 **[V]**).
- **State-change:** 21-day continuous haloperidol → GRK3 ↓ in ventrolateral caudate-putamen (Ahmed 2008, PMID 18178904 — program inputs) — the same desensitization-machinery-depletion signature as ARRB2 (N1).
- **Anchors/flags:** GRK3 is LC/SNc-enriched, striatum-LOW (program inputs) → striatal restoration is supraphysiologic; GRK3-KO carries a psychosis-like phenotype (Sellgren 2021, PMID 33976392 — program inputs) — loss is bad, gain is untested beyond LID.
- **Bridge function (this drill):** a striatal Gq scavenger reaches the same Gq pool the amplifier-axis α1B-ICL3–Gq/11 nomination targets — it is the persistence-layer expression of an amplifier-interface strategy, and the only node whose normal-sparing evidence is explicitly recorded (L-DOPA benefit preserved).

### N4 — CP-AMPAR synaptic-exchange machinery: mGlu1-PAM route vs pore blockade

- **State substrate:** accumbens-core D2-MSNs after chronic haloperidol + withdrawal show CP-AMPAR recruitment (rectification-index evidence; impaired D2 inhibitory currents; bulk D2 density unchanged) (Kruyer 2021 — program inputs). No NASPM confirmation and no CP-AMPAR-selective behavioral rescue exist in the qualifying haloperidol model.
- **Exchange mechanism — verified in the adjacent cocaine-incubation model:** mGlu1 stimulation (or systemic mGlu1 PAM SYN119, 10 mg/kg IP) → mGlu1-LTD expressed as **dynamin-dependent internalization of GluA1-homomeric (GluA2-lacking) CP-AMPARs with replacement by lower-conductance Ca-impermeable AMPARs**; mechanism = ISR activation (p-eIF2α) → translation of OPHN1 → OPHN1–endophilin A2/3 endocytic engagement; ISRIB (3 mg/kg) or OPHN1 knockdown blocks both the synaptic removal and the behavioral effect; postsynaptic PKC-dependent canonical group-I signaling upstream (Kawa et al., Biol Psychiatry 2022;92:871-879, PMID 35871097 **[V]**). **Critical limitation:** CP-AMPARs re-emerge ~24 h (single dose) / ~72 h (repeated dosing) and return to pre-treatment levels — "mGlu1 is a dimmer, not the master switch"; mGlu1 surface expression itself declines during the pathology, enabling CP-AMPAR accumulation.
- **Pore-blockade route:** NASPM/IEM-1460 block the GluA2-lacking pore (intracellular polyamine site; use-dependent), but fast-spiking interneurons normally express CP-AMPARs → pore blockade suppresses FSIs → dyskinesia/dystonia-like movements (program inputs) — composition selectivity ≠ cell-pathology selectivity.
- **Residue-level note:** the "residue" controlling permeability is the Q/R edit in the AMPAR M2 pore segment (an RNA-editing state, not a drug-contact residue); the drug-contact surface is the mGlu1 7TM allosteric pocket — non-orthosteric by definition → F4 exposure.

### N5 — D2-MSN Gi restoration (bypass node)

- **Interface:** engineered inhibitory DREADD (hM4Di) expressed in accumbens-core D2/iMSNs; CNO-activated Gi mimic restores inhibitory tone and prevented behavioral supersensitivity (Kruyer 2021 — program inputs). El Hage 2015: NONSPECIFIC NAc inactivation fails to suppress supersensitivity → the rescue's cell-type specificity is real (program inputs).
- **Measurement-integrity caveats (program inputs):** "unchanged D2 density" = bulk Western only (not surface Bmax/conformation); impaired currents = D2/Gi-GIRK reporter, not GABA IPSCs; behavioral rescue endpoint = cocaine cross-sensitization (hyperlocomotion), NOT an akathisia-pattern state; VCMs dissociated from supersensitivity in the same paper.

---

## 2. Existing tools and reagents

| Node | Genetic / viral / behavioral tools | Pharmacology | Assay & PD tools |
|---|---|---|---|
| N1 GRK6/ARRB2 | GRK6-KO mice (Gainetdinov 2003); AAV-GRK6 validated rodent+primate (Ahmed 2010/2015); ARRB2-KO & D2-MSN arrestin-biased knock-in lines (Donthamsetti 2020); D2R-GIRK reporter | UNC9975/UNC9994 (arrestin-biased; UNC9994 purchasable); cmpd101 (GRK2/3 inhibitor, tool-grade) | D2R phosphosite-specific antibodies: anti-pS317/pT318 (agonist-induced) + constitutive-site controls pT287/S288, pT293/S296 + loading-control anti-ICL3 223–243 (Mann 2021); pAkt-S473 PD marker (Lipina 2024) |
| N2 RGS9-2 | RGS9-KO mice (Kovoor 2005); AAV-RGS9-2 (NAc rodent, Rahman 2003; MPTP-monkey striatum, Gold 2007); R7BP-KO | none selective | in-vitro GAP assays; RGS9-2/R7BP-uncoupling assays |
| N3 GRK3-RH | GRK3-KO mice; kinase-dead GRK3 constructs; isolated RH-domain construct/AAV (Ahmed 2015) | none selective for RH scavenging | ΔFosB accumulation as effector readout (Ahmed 2015); Gq-binding/sequestration assays |
| N4 CP-AMPAR exchange | OPHN1 shRNA-LV (Kawa 2022); AAV-GluA2(R)-flip permanent replacement (proposed here, untested in this model); slice phenotyping infrastructure (Kruyer) | SYN119 (mGlu1 PAM, systemic); ISRIB (mechanism control); NASPM, IEM-1460 (pore blockers; IEM-1460 FSI-toxic); JNJ16259685 (mGlu1 NAM — direction control) | rectification index I–V + NASPM sensitivity in NAc-core MSNs (Kawa 2022 protocol, directly transferable); AMPA/NMDA ratio |
| N5 D2-MSN Gi | AAV-hM4Di under iMSN-enriched promoter (A2A lineage); non-specific-inactivation negative control (El Hage 2015) | CNO (+ back-metabolism-controlled alternative ligands) | D2/Gi-GIRK reporter currents; ex vivo D2-MSN excitability |

Cross-node behavioral instruments: **Teicher akathisia-pattern actometry battery** (§4); haloperidol-DSP induction (Oda 2015 regimen); fluoxetine-akathisia induction (Teicher 1995).

---

## 3. Candidate agents

**Drug-level (systemic, nearest-term):**
1. **UNC9994 (± haloperidol)** — arrestin-biased D2 partial agonist; the ONLY drug-level agent directly engaging a layer node's pharmacology (the ARRB2 branch) while Gi stays blocked; preclinical (Allen 2011; Lipina 2024); pAkt-S473 PD biomarker exists; aripiprazole-analog heritage gives developability. Never tested against any akathisia-pattern or haloperidol-DSP endpoint.
2. **mGlu1 PAM class (SYN119 lead)** — research-stage; single systemic dose removes synaptic CP-AMPARs in the adjacent model; **F4-flagged** (allosteric) with re-emergence pharmacology; cerebellar exposure risk (mGluR1-null motor deficit, Conquet 1994, PMID 7969468 **[V]**; note mGluR1-null also disrupts PPI — Brody 2003, PMID 14686909 **[V]** — a PAM direction is PPI-compatible).
3. **PLG/CLG (± PAOPA)** — D2 conformational modulators; **F4-flagged by program rule** (heterotropic positive modulation of agonist affinity = allosteric conformational stabilization); treatment-history conditional selectivity; CLG-alone paradox (↑ apomorphine stereotypy, region-opposite affinity effects — program inputs).
4. **No drug-level agent exists** for RGS9-2 augmentation, GRK3-RH scavenging, or Gi restoration — all gene/vector/tool-level. This asymmetry is itself a finding: the persistence layer has exactly one clean drug-level handle (arrestin-biased D2 ligands) and one borderline-allosteric class (mGlu1 PAMs).

**Tool-level:** AAV-GRK6 / AAV-ARRB2 (restoration vector an open question, §1-N1); AAV-RGS9-2; AAV-GRK3-RH mini-scavenger (kinase-independent by design); AAV-GluA2(R)-flip permanent exchange (removes the re-emergence caveat; untested); AAV-hM4Di + CNO (bypass); NASPM/IEM-1460 microinfusion (retained only as timing/negative-control tool given FSI toxicity); SYN119 + ISRIB as a mechanism-controls pair; phosphosite antibodies as pharmacodynamic state markers; Teicher actometry battery.

---

## 4. The ONE discriminating experiment (+ the minimal matrix)

### 4.0 Gate 0 — induction validation (mandatory; the layer has never used the right phenotype)
In the haloperidol-DSP rat (continuous mini-pump haloperidol per Oda 2015 **[V]**), run the **Teicher akathisia-pattern battery** (Teicher 1995, PMID 8868211 **[V]**): infrared motion tracking (≥10 Hz; ~0.04 mm resolution), 72-h habituation. Metrics — **activation:** time immobile ↓, position changes ↑, temporal scaling exponent ↑; **ambulation:** total distance ↑, forward-movement:reversal ratio ↑, spatial scaling exponent ↓. The akathisia signature = **activation WITHOUT ambulation**. Controls: fluoxetine (positive — produces exactly this pattern; Teicher 1995), amphetamine (negative — produces activation AND ambulation, distinguishing akathisia from psychostimulant hyperactivity). Add 24-h ankle-actigraphy rest-activity recording (human-translatable; Gardos/Teicher 1992, PMID 1348369 **[V]**; actometric patterns diagnostically discriminate neuroleptic-induced akathisia in patients — Janno 2008, PMID 18419829 **[V]**).
- **Gate-0 kill:** if the haloperidol-DSP state does not carry activation-without-ambulation, the entire layer's rodent basis collapses → program-level negative (re-test in the fluoxetine-akathisia model before abandoning).

### 4.1 The ONE experiment — same-model three-arm comparative rescue with dual endpoints
**Model:** haloperidol-DSP rat passing Gate 0, plus ex vivo phenotyping (rectification index/NASPM sensitivity in NAc-core MSNs; striatal ARRB2/GRK6 ELISA; D2-GIRK reporting). **Arms** (Snow's minimal matrix), each with molecular verification BEFORE behavioral scoring (prevents false-negative kills):
- **Arm A — Gi bypass:** AAV-hM4Di (iMSN promoter, NAc core) + CNO. Tests sufficiency of restored inhibitory tone.
- **Arm B — CP-AMPAR exchange:** SYN119 systemic (mechanistically bracketed by ISRIB and OPHN1-knockdown control arms), plus a permanent-replacement sub-arm (AAV-GluA2(R)-flip). Tests whether the CP-AMPAR insertion state is the operative lesion.
- **Arm C — D2 conformational modulation:** UNC9994 + haloperidol (and/or PLG/CLG). Tests whether the D2R conformational/arrestin state is the operative lesion.

**Primary behavioral endpoint (all arms):** reversal of the Gate-0 akathisia-pattern (activation-without-ambulation normalized) — explicitly NOT reversal of cocaine-supersensitivity-style hyperlocomotion, which is not an akathisia-pattern (program inputs).
**Normal-state sparing endpoints (all arms, naïve rats, identical interventions):** baseline actometry intact; amphetamine- and apomorphine-locomotor dose-response intact; **haloperidol catalepsy magnitude preserved** (therapeutic-blockade analog; precedent: RH spares L-DOPA anti-akinetic effect, Ahmed 2015); antipsychotic-efficacy analog preserved (e.g., conditioned-avoidance suppression); pAkt-S473 not forced outside physiological range (Lipina 2024 biomarker).

### 4.2 Kill conditions
- **Arm A kills the node-family:** Gi restoration normalizes D2-GIRK currents but the akathisia-pattern persists → D2-Gi deficit is not sufficient for the phenotype → GRK6/ARRB2-restoration, RGS9-2, and D2-conformational nominations (all presupposing the Gi-restore direction) demote to Tier-2/blacklist for the generator axis.
- **Arm B kills the exchange node (or promotes its successor):** SYN119 normalizes RI/NASPM sensitivity ex vivo but the akathisia-pattern persists → CP-AMPAR insertion is not the operative akathisia lesion (its cocaine-craving role does not transfer). If the pattern reverses but re-emerges ≥24 h without permanent-replacement rescue → tool-level demotion only; the *insertion machinery* (master switch) becomes the successor target (§6.1).
- **Arm C kills the conformational node:** UNC9994±haloperidol (or PLG/CLG) fails to shift the pattern at behaviorally validated doses, or shifts it only WITH catalepsy/EPS worsening or non-monotonic dose-response (F4 signature) → node dies; the F4 finding retires the PLG/CLG branch program-wide.
- **Layer-level kill:** ≥2 of 3 arms fail the pattern endpoint while the same manipulations (per published record) DO rescue cocaine-supersensitivity endpoints → the persistence layer is not the akathisia generator; its causal record is phenotype-invalidated. **Survival → promotion:** any arm that reverses the pattern AND passes the normal-state battery in both induction models (haloperidol-DSP + fluoxetine-akathisia) is the layer's Tier-1 nomination.

---

## 5. F1–F4 audit per node

| Node | F1 sides | F2 caveats | F3 trade-off | F4 allosteric fragility |
|---|---|---|---|---|
| **N1 GRK6/ARRB2** | **Pass** — striatal AAV; primate rescue preserved anti-parkinsonian benefit (Ahmed 2015); no parkinsonism induction on record | **Flag** — human DSP SNP negative (PMID 26251601); state-change correlational (Oda); restoration VECTOR unresolved (ARRB2↓ vs GRK6↑); GRK6's D2R phosphosites unmapped (S317/T318 is GRK2/3-only, Mann 2021) | **Flag** — antipsychotic-efficacy preservation untested for akathisia; supportive indirect data: arrestin branch drives locomotion without incentive motivation (Donthamsetti 2020) and UNC9994+haloperidol is synergistic, not antagonistic (Lipina 2024) | **Pass** — kinase/arrestin expression restoration; not allosteric |
| **N2 RGS9-2** | **Flag** — striatum-enriched (good) but the GAP hits all Gi/o signaling in D2-MSNs; primate OE dimmed ropinirole benefit (Gold 2007) | **Flag** — KO phenotype is the D2-blockade→activation sequence, not akathisia; human finding is hippocampal mRNA-only; direction conflicts with the Kruyer Gi-hypo withdrawal state | **Flag** — named ropinirole/D2-agonist trade-off in primate | **Pass** — catalytic GAP augmentation |
| **N3 GRK3-RH** | **Flag** — Gq sequestration phenocopies antimuscarinic-class Gq reduction (biperiden-paradox liability); hits all Gq sources in transduced cells; GRK3 striatum-LOW → supraphysiologic expression | **Flag** — evidence entirely from the LID model; state-change (vlCPu GRK3↓) descriptive only | **Flag** — parkinsonism risk via M1-cholinergic Gq-support loss; normal-sparing proven only against L-DOPA benefit (Ahmed 2015) | **Pass** — physical RH-peptide scavenger; no allosteric mechanism |
| **N4 CP-AMPAR exchange** | **Flag** — mGlu1 essential for cerebellar motor coordination (mGluR1-null motor deficit, Conquet 1994) → systemic-PAM exposure risk; pore route: FSI suppression → dyskinesia/dystonia-like movements | **Flag** — state substrate = rectification index only; no NASPM confirmation in the haloperidol model; SYN119 mechanism established in the adjacent cocaine-withdrawal model | **Flag** — re-emergence at ~24 h/~72 h with the master switch intact (Kawa 2022) = rebound risk in a persistent disorder; pore route's composition selectivity ≠ pathology selectivity | **Flag** — PAM = allosteric conformational stabilization by program definition; activity/state-dependent exchange makes dose-response unpredictable |
| **N5 D2-MSN Gi** | **Pass** — cell-type-targeted AAV; non-specific inactivation fails (El Hage 2015) → specificity real | **Flag** — bypass does not identify the native lesion; rescue endpoint = cocaine cross-sensitization, not the akathisia pattern; normal-state sparing untested; D2-density claim bulk-only | **Flag** — helps the withdrawal-supersensitivity direction; could aggravate the acute-catalepsy direction if applied early (subtype-direction annotation required) | **Pass** — synthetic orthosteric-actuated receptor |

**Layer roll-up:** zero nodes pass all four filters. N1 is the only double-pass (F1+F4) node; N2–N5 each carry one or more F2/F3 flags; N4 is the only F4 flag. The layer's common fatal gap is F2-phenotype: every causal endpoint on record is cocaine-supersensitivity or LID, never the akathisia pattern.

---

## 6. What would SURPASS this target (next-level refinement)
1. **The master switch, not the dimmer:** the state-dependent CP-AMPAR *insertion* machinery in D2-MSNs (whatever enables GluA2-lacking assembly/trafficking under chronic D2 blockade). The mGlu1/ISR/OPHN1 removal pathway is downstream and re-emergence-prone; a target that turns off the insertion program (or replaces receptors permanently, AAV-GluA2) surpasses every removal-based node.
2. **Interface glue for the desensitization machinery:** a molecular glue stabilizing phosphorylated-D2R-ICL3 ↔ ARRB2 recruitment (analogous to the program's α1A–RGS2 glue nomination). It would subsume the GRK6/ARRB2 node's open vector question (kinase vs arrestin) into ONE interface target — but only after the phosphosite barcode is mapped in the DSP state with the Mann-2021 antibody tools.
3. **State-gated, cell-type-restricted expression:** D2-MSN promoter + activity/state-dependent promoter so restoration is self-limiting to the pathological state — resolves F1 and F3 simultaneously for ALL vector-based nodes and converts restoration into a closed-loop, phenotype-triggered therapy.
4. **A human-readable PD marker for the layer:** D2R phosphosite state (antibody-based) or a rectification-index surrogate in iPSC-MSNs from DSP patients. The layer currently has zero human validation (SNP negative; mRNA finding region-mismatched); a human-tissue signature would outrank any further rodent work.
5. **Dual-induction convergence:** any candidate reversing the Teicher pattern in BOTH haloperidol-DSP and fluoxetine-akathisia models outranks single-model evidence; the fluoxetine model (Teicher 1995) is currently unused by this program and costs little.

---

## 7. Bottom-line verdict
1. The persistence/kinase layer owns the program's best causal-rescue toolkit (AAV-GRK6 across rodent+primate, hM4Di bypass, SYN119 exchange) but its entire causal record is phenotype-mismatched — cocaine-supersensitivity and LID endpoints, never the Teicher activation-without-ambulation pattern, and the haloperidol state has never even been shown to carry that pattern (Gate 0 is the real first experiment).
2. GRK6/ARRB2 restoration is the layer's only F1+F4-clean nomination; RGS9-2 and the pore-blockade route carry named trade-offs (ropinirole; FSI), the mGlu1-PAM route is double-flagged (F4 allosteric + re-emergence), and GRK3-RH is the strongest amplifier-bridge but its Gq scavenging risks an antimuscarinic-class liability.
3. One gated three-arm comparative rescue (Gi bypass vs CP-AMPAR exchange vs conformational modulation), with the Teicher pattern as primary and the normal-state battery as co-primary, either promotes GRK6/ARRB2 to Tier-1 — or, if the state fails Gate 0, invalidates the rodent DSP-model basis of the entire program.

---

## 8. Verification register — NEW claims added by this drill **[V]**

Program-file facts are cited to the PMIDs given in 00/01/03 and were not re-verified. Newly verified:

| Claim introduced here | Source checked |
|---|---|
| Oda 2015 model specifics: mini-pump haloperidol, Wistar rats; MAP-supersensitivity + DRD2 density ↑; ARRB2 tended ↓; GRK6/ARRB2 ratio significantly ↑ | PubMed efetch PMID 26174132 (abstract) |
| Ahmed 2015: kinase-dead GRK3 and isolated RH suppress LID sensitization; RH-disabled GRK3 ineffective; RH binds striatal Gq; RH spares L-DOPA anti-akinetic effect; ΔFosB inhibited | PubMed efetch PMID 26043205 (abstract) |
| Gainetdinov 2003 = Neuron; GRK6-KO psychostimulant supersensitivity; enhanced striatal D2-like–G protein coupling; postsynaptic D2-like receptors = physiological GRK6 targets | PubMed efetch PMID 12718862 (abstract) |
| Teicher 1995 fluoxetine-akathisia rat model; operational metrics (activation: immobility↓, position changes↑, temporal scaling exponent↑; ambulation: distance↑, forward:reversal↑, spatial scaling exponent↓); amphetamine contrast | EuropePMC core PMID 8868211 (abstract) |
| Gardos/Teicher 1992: 24-h ankle actigraphy in neuroleptic-treated patients; psychiatric-state confound | EuropePMC core PMID 1348369 (abstract) |
| Janno 2008: actometric movement patterns diagnostically discriminate neuroleptic-induced movement disorders | EuropePMC lite PMID 18419829 |
| Mann 2021 residue map: ICL3 sites T287/S288 + T293/S296 constitutive; S317/T318 agonist-induced, GRK2/3-mediated, GRK5/6-siRNA-negative; cmpd101; haloperidol/L741,626 block induced phosphorylation; 8 GRK2/3 + 5 PKC sites in ICL3 (Namkung et al. as summarized); UNC9994 purchasable (AdooQ) | PMC full text PMC8050214 |
| Pack 2018: D2R recruits/activates GRK2 without G-protein activation | EuropePMC lite PMID 29487132 |
| Donthamsetti 2020: arrestin-mediated D2 signaling = locomotion but not incentive motivation | EuropePMC lite PMID 30120413 |
| Lipina 2024: haloperidol 0.15 + UNC9994 0.25 mg/kg in MK-801/Grin1-KD mice; pAkt-S473 biomarker; UNC9994 = β-arrestin partial agonist without Gi/o effect | EuropePMC core PMID 39612588 (abstract) |
| Kawa 2022: SYN119 10 mg/kg IP; ISR→OPHN1→endophilin A2/3→dynamin-dependent CP-AMPAR internalization + replacement by Ca-impermeable AMPARs; ISRIB/OPHN1-KD block; re-emergence ~24 h/~72 h; mGlu1 surface expression declines during incubation; postsynaptic PKC-dependent upstream | PMC full text PMC10656746 (PMID 35871097) |
| Conquet 1994: mGluR1-null motor deficit (cerebellar flag) | EuropePMC lite PMID 7969468 |
| Brody 2003: mGluR1-null PPI disruption | EuropePMC lite PMID 14686909 |

*Items labeled "synthesis" in §1 (blocker→arrestin-starvation→ARRB2-depletion chain) are compositions of the Mann 2021 and Oda 2015 verified facts and are presented as inference, not as an established causal sequence.*
