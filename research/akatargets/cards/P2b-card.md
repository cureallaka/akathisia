# P2b — Target Drill Card: D2–GluN2B complex (D2R–NMDAR heteromer interface)

**Drill ID:** P2b · **Axis hit:** Generator (D2-iMSN state, thalamic-input gated) with secondary amplifier echo · **Evidence distance:** adjacent (same circuit class, different exposure state — the complex is proven in normal aversive learning and in psychostimulant/morphine states, never measured under antipsychotic exposure)

---

## 1. Interface / residue-level map (citations)

**Core interaction.** Direct physical coupling between dopamine D2R and GluN2B-containing NMDARs, confined to the postsynaptic density of excitatory synapses. Interface defined on the D2R side: **D2R intracellular loop 3 (IL3), residues T225–A234**, interacting with the **GluN2B C-terminal tail** (a synthetic D2R-IL3 peptide and a recombinant GluN2B C-tail fragment bind directly). Functionally, D2R activation inhibits NMDA currents in D2-MSNs with ~150 ms kinetics (dual iontophoresis), **independent of PKA/cAMP, G protein and β-arrestin signaling** — a pure receptor–receptor tune. (Liu XY et al., *Neuron* 2006, 52:897–909, PMID 17145509: cocaine enhances the D2R–NR2B complex in neostriatum in vivo, disrupts CaMKII–NR2B association, lowers GluN2B Ser1303 phosphorylation, and inhibits NMDAR currents; Gong S et al., *Sci Adv* 2026, 12(30):eaee6579, PMID 42490424, PMC13394467.)

**Input specificity (Gong 2026, the program's anchor).** D2R–GluN2B tuning operates at **thalamic (mThal) but not mPFC (cortical) inputs converging on the same D2-MSNs**, because cortical inputs sit on dendritic spine heads where D2Rs are absent (perisynaptic/dendritic localization); blocking glutamate uptake (TBOA) rescues modulation at cortical inputs. The mThal NMDA EPSC is ifenprodil-sensitive (GluN2B). D2R–GluN2B signaling **constrains LTP in D2-MSNs** (sulpiride and D2-IL3 minigene both potentiate LTP equally; no additivity).

**Cell type and locus.** D2-MSNs (iMSNs) of the **medial ventral NAc (mvNAc)** — and only there — mediate the behavioral function: mvNAc D2-IL3 minigene spares open-field, rotarod and broad-region avoidance but **impairs active-avoidance learning**; conversely in Drd2-cKO, mvNAc rescue with D2R-WT restores avoidance while the interface-impaired mutant **D2R(Δ225–234) restores locomotion but fails to restore avoidance**. Normal motor function is interface-independent; aversive learning is interface-dependent. (Gong 2026, Figs 6–7.)

**Drug-of-abuse state data (the "direction" precedents).** The complex is *increased* under dopaminergic drive: cocaine enhances it (Liu 2006); persistent across cocaine withdrawal specifically in NAc core, and blocking it with doxycycline-inducible **AAV-Tet-On-D2R-IL3** blunts development AND maintenance of cocaine sensitization and CPP while sparing food CPP and basal locomotion, with canonical D2 Gi signaling intact (quinpirole cAMP IC50 unchanged; A/N ratio and NMDA deactivation kinetics unchanged by the tool itself) (Andrianarivelo A et al., *Sci Adv* 2021, 7(43):eabg5970, PMID 34669474, PMC8528421). Human post-mortem (caudate putamen, PLA): psychostimulant use disorder shows **decreased D2R protein yet increased relative D2R–NMDAR heteromerization** (inverse D2R-level/heteromer correlation) — human existence and exposure-responsiveness of the complex are established. In morphine models the complex increases and the brain-penetrant peptide **TAT-D2-KT** disrupts it, reducing CPP with ERK-signaling normalization (Li A et al., *Eur J Pharmacol* 2023, 961:176174, PMID 37939993). Note: the brief's "TAT-D2-interface peptides from cocaine studies" needs correction — the cocaine paper used viral D2R-IL3 interference, the TAT peptide comes from the morphine study.

**The hole: no measurement under antipsychotic exposure.** Searches of haloperidol × (D2R × GluN2B/NR2B) return only GluN2B-*arm* data, never the interface: CP-101,606 (GluN2B-selective) attenuates haloperidol-induced catalepsy and haloperidol-induced Fos across forebrain including NAc shell (Yanahashi S et al., *Brain Res* 2004, 1011:84–93, PMID 15140647); NR2B-containing NMDARs mediate haloperidol c-Fos in striatum/NAc (Lee J & Rajakumar N, *Neuroscience* 2003, 122:739–745, PMID 14622917); chronic haloperidol pumps **reduce striatal NR2B expression in non-DSP rats** (Oda Y et al., *Psychopharmacology* 2017, 234:3027–3036, PMID 28744562 — DSP rats instead showed higher GABA/glutamate ratio). So under D2 blockade: GluN2B-containing receptors are load-bearing for the EPS phenotype (catalepsy/Fos), yet chronic exposure may depress GluN2B expression; whether the D2R–GluN2B interface is up-, down- or unchanged during haloperidol exposure is **unknown** — the same fact pattern that makes it interesting.

**LID parallel (trade-off data).** Levodopa-induced dyskinesia: Grin2b mRNA knockdown **specifically in iSPNs** attenuates both development and expression of LID **without compromising levodopa's anti-parkinsonian benefit**; LID also drives iSPN GluN2B upregulation, silent synapses, and LTP (Shen W et al., *Neuron* 2026, 114(11):2006–2019, PMID 42086052; Northwestern patent application on targeting GluN2B in LID). Adjacent subunit-composition work: LID raises striatal synaptic GluN2A/GluN2B ratio and Rph3A/GluN2A interaction; Rph3A/GluN2A interfering peptide reduces dyskinesia (Stanic J et al., *Neurobiol Dis* 2017, 108:54–64, PMID 28823933); memantine's anti-LID effect is transient and linked to the same ratio shift (Tronci E et al., *Neuroscience* 2014, 265:245–252, PMID 24486947). Direction of interface disruption (lower NMDAR drive in iMSNs) = the validated anti-dyskinetic direction.

---

## 2. Existing tools and reagents

| Tool | Class | Status |
|---|---|---|
| **AAV-Tet-On-D2R-IL3** (+ PPE-Cre or A2a-Cre tagging of D2-MSNs; doxycycline-inducible) | Viral minigene interference | Published, in-use by Vanhoutte/Javitch/Ford groups; proven canonical-D2-sparing and NMDAR-sparing |
| **D2R(Δ225–234) mutant** (rescue construct) | Genetic interface-deficient receptor | Published (Gong 2026); clean dissociation tool |
| **TAT-D2-KT** | Brain-penetrant TAT-fused interfering peptide | Published (Li 2023), systemic in mice, disrupts D2R–NR2B, improved ERK readouts; no pharmacokinetics beyond mouse behavioral doses |
| **PLA: anti-D2R + anti-GluN2B** | Proximity quantification | Validated in mouse and human post-mortem tissue (Andrianarivelo 2021); commercial antibodies exist |
| **mThal vs mPFC opto-input slice prep** | Input-resolved electrophysiology | Published (Gong 2026); the definitive mechanistic readout |
| **CP-101,606 / RO 25-6981 / ifenprodil / traxoprodil** | GluN2B-selective small molecules | Available; NOT interface-selective (F1-adjacent) |
| **Drd2^loxp/loxp × A2a-Cre; PPE-Cre viral tagging; Grin2b^loxp/loxp** | Cell-type genetic chassis | Standard; enables iMSN-specific Grin2b knockdown |

---

## 3. Candidate agents

**Drug-level:** none with interface selectivity exists. The reachable drug-level surface is global GluN2B blockade (CP-101,606-class) — antipsychotic-EPS-direction evidence exists (Yanahashi 2004: attenuates haloperidol catalepsy/Fos) but this is subunit pharmacology, not interface pharmacology, and it drags F1 liabilities (mood/CV adverse reports on CP-101,606/traxoprodil development; sedation, cognitive dimming, and the program's blacklist adjacency to "global NMDAR blockade"). No small-molecule D2R-IL3/GluN2B-PPI inhibitor has ever been screened. **Tool-level:** TAT-D2-KT (acutely injectable peptide; feasible for a proof-of-mechanism animal trial); AAV-D2IL3 (research tool only, no realistic delivery route to human akathisia); PLA+haloperidol-exposure quantification (the measurement, not the drug). **Honest classification: a tool-first target** — its value today is mechanistic adjudication of the generator axis, not a pharmacological candidate.

---

## 4. The ONE discriminating experiment

**Model:** male+female C57BL/6 or Drd2/A2a-Cre reporter mice, haloperidol 0.3 mg/kg s.c. acute; 0.75 mg/kg/day mini-pump ×14 d (Oda dosing); withdrawal day 7.

**Measurement (three coupled readouts):** (i) **D2R–GluN2B PLA density in mvNAc D2-MSNs** (PPE-Cre-eGFP labeled) across the three exposure states vs vehicle — the direct state-dependence answer; (ii) **dopamine modulation of optogenetically evoked mThal NMDA EPSCs** in slices from each exposure state (is the ~150 ms inhibition preserved, amplified, or lost under D2 occupancy?); (iii) **TAT-D2-KT (or AAV-D2IL3 in mvNAc) on haloperidol-state behavior**: akathisia-pattern endpoint = AIW (restless jaw/limb movement **without** ambulation, Teicher criteria) + catalepsy bar + open-field + progressive-ratio effort + rechallenge dyskinesia/AIMs after washout.

**Kill conditions:** (a) PLA unchanged across all haloperidol states AND dopamine's modulation of thalamic NMDA EPSCs unchanged → the complex is a normal-state aversive-learning mechanism, not an antipsychotic-state mechanism → **target dies** (F2 direction-ambiguous for this disorder; demote to "only-if-subtype-blind normal-state" status). (b) Complex changes but disruption either does nothing to AIW, or reduces AIW only alongside hypolocomotion/catalepsy/progressive-ratio collapse, or drives rechallenge dyskinesia → **F3 kill**. **Advancing result:** complex increased during exposure + disruption reduces AIW-without-ambulation while sparing open-field, rotarod, catalepsy score and effort performance → the interface becomes the first generator-axis entry with an exposure-state selectivity measured in the actual drug state.

---

## 5. F1–F4 audit

- **F1 Sides — PASS (tool-level) / FLAG (drug-level).** Interface interference preserves canonical D2 Gi signaling, NMDAR function, locomotion, rotarod, and food reward in the normal state (Andrianarivelo 2021 Fig 4; Gong 2026 Fig 7) — no global Gi/Gq/NMDAR perturbation. Flag: the only systemic small molecules on this arm are global GluN2B blockers with mood/CV/cognitive liabilities.
- **F2 Caveats — PASS with named caveat.** Four independent labs (Liu 2006; Andrianarivelo 2021 incl. human PLA; Li 2023; Gong 2026) and three drug contexts converge on the same interface and same direction of current modulation; caveat: the biophysical mechanism of current inhibition (gating vs trafficking) is unresolved, and PLA proximity ≠ structural heteromer.
- **F3 Trade-off — FLAG (the program's designated greatest scrutiny).** The interface is load-bearing for aversive learning (mvNAc; D2R cKO rescued by WT but not Δ225–234), so disruption could blunt aversive salience — direction unpredictable for akathisia's dread component; and disrupting it during abstinence increased ΔFosB+ D2-MSNs after cocaine challenge (unknown consequence, possible supersensitivity flip). Offset: direction agrees with the validated anti-LID iSPN-GluN2B result (Shen 2026), and normal motor/effort are spared.
- **F4 Allosteric fragility — PASS.** Interference is steric/competitive at a protein interface, orthosteric-independent (quinpirole cAMP potency unchanged); no negative-cooperativity or conformational-stabilization signature. This flag would only re-arise if a future small-molecule disruptor acted as a conformational stabilizer.

---

## 6. What would SURPASS this target

The same glutamate node, resolved to the cell and the exposure state without needing the interface: **A2a-Cre–restricted Grin2b reduction in iMSNs** applied to the haloperidol supersensitive/withdrawal state — it inherits Shen 2026's validated LID trade-off data, a filed patent path, and a delivery vector class, and it does not drag the aversive-learning dependence (the interface's liability). A second surpasser: **thalamic-input-specific restoration of D2 Gi tone** in mvNAc D2-MSNs (e.g., GRK6-AAV per inputs-collected Rank 1) — treats the lesion (hyperexcitable iMSN state) rather than the tuning, with human dosability if a small-molecule route emerges. Either surpasses this target if it shows haloperidol-state akathisia rescue with cleaner normal-state sparing and no aversive-learning cost; the interface target only remains alive as the mechanism that explains *why* input-selective iMSN intervention works.

---

## 7. Bottom-line verdict

A mechanistically elegant, quadruple-replicated, G-protein/arrestin-independent D2R–GluN2B interface that cleanly dissociates aversive learning from canonical D2 motor function — but everything proven about it lives in the normal state and psychostimulant/morphine states, never under antipsychotic exposure. Its drug-level surface today is empty (tool-first), and its F3 exposure is exactly the aversive-salience trade-off the program named. Verdict: **Tier-2, tool-first, conditional on the one discriminating experiment** — the haloperidol-state PLA + mThal-EPSC + TAT-D2-KT study above; do not promote to Tier-1 without it.
