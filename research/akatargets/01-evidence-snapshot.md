# Evidence Snapshot v1 — akathisia target hierarchy program (2026-11-28)

Read this BEFORE working. It is the shared ground truth for all agents in this program.
Companion files: `00-context-and-brief.md` (filters + disease model + candidate pool).

---

## 1. New OE results (this session)

### 1a. A2A antagonism adjudication (Sackett, article b1ef9a92) — VERDICT: Tier-2 at best, double-filtered

- **Preclinical (strong):** KW-6002/istradefylline + SCH-58261 reverse haloperidol hypolocomotion (Shiozaki 1999; Weiss 2003); A1 antagonist DPCPX ineffective; A2A-ko mice show reduced haloperidol sensitivity. Preladenant/SCH-412348 attenuate rat catalepsy potently (Hodgson 2009/2010). **Primate akathisia-like scale:** SCH-412348 10–30 mg/kg reduced/reversed aripiprazole- and PDE10A-inhibitor-induced akathisia-like behaviors (Bleickardt 2014) — the most directly relevant experiment on record.
- **Human (unestablished):** No antipsychotic-EPS/akathisia RCT. PD trials measure OFF-time. Café-PD caffeine: no sustained motor benefit.
- **F4 FAILURE — heteromer negative cooperativity:** Bonaventura 2015: A2A antagonists *negatively modulate D2 affinity/efficacy* via the A2A–D2 heterotetramer; antagonist concentration → D2 function is NON-MONOTONIC. Orru 2011: ligand-dependent pre/post-synaptic profile differences. Conformational preference differs by ligand: SCH-58261/preladenant prefer inactive state (inverse agonism); istradefylline/caffeine neutral (Fernández-Dueñas/state-binding work).
- **F3 FAILURE — trade-offs + direction conflict:** Istradefylline meta-analysis 2026: dyskinesia OR 1.77 (1.32–2.36), hallucinations OR 2.08 (1.11–3.90); label warns against major psychotic disorder (limits antipsychotic-treated populations). **Direction conflict:** in chronic-haloperidol tardive-like state, the A2A AGONIST CGS-21680A (incl. intrastriatal) improved chewing movements and restored reduced dorsal-striatal iMSN activation (Nagaoka 2023 — same group as the acetaminophen akathisia paper) — the OPPOSITE direction from acute-catalepsy antagonism.
- **Adaptation risk:** repeated selective A2A blockade → locomotor sensitization + cross-sensitization (Hsu 2010). D2 supersensitivity not demonstrated as consequence.
- **Kruyer 2021 (cited inside):** chronic haloperidol + withdrawal → accumbens-core D2-MSN hyperexcitability (enhanced glutamatergic drive, CP-AMPAR recruitment, impaired D2 inhibitory currents), D2 density unchanged; chemogenetic Gi restoration prevented behavioral supersensitivity. Endpoints: cocaine sensitization/seeking — NOT validated akathisia.

### 1b. Clinical-evidence enumeration (Sackett, article 0486935c) — the controlled-evidence league table

Drug-level placebo estimates (JAMA Netw Open 2024 NMA arms): **biperiden −1.01 (−1.69,−0.34)** [6 mg/d ≥14 d; antimuscarinic]; **trazodone −0.84 (−1.54,−0.14)** [50 mg/d ≥5 d; 5-HT2A + α1 antagonism; crossover trial 100 mg nocte ×3 d without reported sedation]; **mianserin −0.81 (−1.44,−0.19)** [15 mg/d; 5-HT2 + α2 blockade — α2 blockade RAISES NE: contradicts "treatment must lower LC-NE"]; **cyproheptadine** — new 50-pt RCT positive: subjective awareness, distress, objective, global BARS; ARR 0.52, NNT ≈2, but drowsiness significantly increased (sedation confound unresolved); 4 mg q12h ×7 d. **Zolmitriptan** (5-HT1B/1D agonist, 7.5 mg/d): not significant vs placebo in network (active-comparator only). **Valproate 1700 mg/d: null (−0.18)**. Class-level (Schizophr Bull 2026 NMA, 19 trials/661 pts, searches to 2023-07-24): **5-HT2A antagonists −1.07 (−1.42,−0.71) low confidence — the best class estimate**; β-blockers −0.46 (−0.85,−0.07) low; benzos −1.62 (−2.64,−0.59) very low; B6 −0.99 (−1.49,−0.50) very low.
- **Negative/absent:** 5-HT3 antagonists — granisetron open-label pilot 2 mg/d ×4 d, n=10, NO significant BARS change; ondansetron/tropisetron postoperative-EPS RRs are NOT akathisia evidence. Gabapentin/pregabalin: no established akathisia RCT (α2δ mechanism directionally compatible: reduced glutamatergic drive to iMSNs — exploratory only). Buspirone: limited exploratory; metabolite 1-PP is an α2 antagonist → net direction unclassifiable. Amantadine: evidence is for parkinsonism, not akathisia. Levetiracetam: no akathisia-specific estimate. VMAT2: TD evidence is not akathisia evidence; dopamine depletion is itself a route TO akathisia (directionally adverse on the dopamine side). Dose reduction/switching: NO randomized trials exist (Furukawa).
- **Mechanistic direction notes:** biperiden/benztropine = M1/Gq blockade reduces cholinergic support of indirect-pathway excitability (does NOT restore D2 signaling; APA does not recommend anticholinergics routinely). Trazodone 5-HT2A + α1 antagonism = directionally compatible with both dopamine-disinhibition and α1-amplifier reduction. Mianserin/mirtazapine = α2 antagonism raises NE while helping — the LC-NE-suppression theory is already falsified at drug level.
- **Sedation discipline:** reduced pacing alone is inadequate evidence; BAPS cautions sedation confounds. Trazodone crossover = the cleanest "improvement without reported sedation" datum.

### 1c. Maintenance/kinase node inventory (Snow, article 89d292a6) — PENDING (replacement ask; original 9aff6e0a wedged in gatekeeper dialog)

## 2. Standing chat conclusions (from the two prior Snow chats — see 00-context-and-brief.md §2)

Summarized there; key deltas for THIS session:
- The interface portfolio stands: α1B ICL3–Gq/11 (receptor-directed), D2–GluN2B (highest trade-off scrutiny), nNOS–CAPON (cognitive flag), KOR–p38 (compensatory F3), α1A–RGS2 (glue).
- iMSN/ventral-striatal restoration (acetaminophen→AM404→TRPV1; Nagaoka 2023) = closest circuit-validated intervention direction for the tardive/persistent state.
- Geissoschizine methyl ether = cleanest natural multitarget lead (5-HT1A PA + 5-HT2A/2C/7 antagonist + weak D2 PA; rat brain distribution shown).
- 5-HT2A antagonism is now the best-supported CLASS estimate (−1.07) — this upgrades the 5-HT2A axis above where turn-3 of the α1 chat left it (where 5-HT2A–PSD95 was rejected on trafficking grounds — note: rejecting the PSD95-scaffold interface does not reject the receptor-class pharmacology).

## 3. Structural findings this session (these RESHAPE the hierarchy)

1. **Direction bifurcation:** the striatal indirect-pathway has OPPOSITE abnormal directions in acute D2-blockade (iMSN over-drive → catalepsy; A2A antagonism direction) vs chronic/tardive (dorsal iMSN activation REDUCED; Nagaoka) vs accumbens withdrawal (D2-MSN hyperexcitable via glutamate; Kruyer). A single "D2/iMSN" target label is not one target — the hierarchy must carry subtype×direction annotations and refuse direction-ambiguous entries.
2. **A2A–D2 heteromer pharmacology is intrinsically non-monotonic** (negative cooperativity) — the exact F4 mechanism the program excludes. Any A2A-based nomination must stay Tier-2 with this named.
3. **Biperiden paradox:** the best drug-level SMD (−1.01) belongs to the filter-worst drug class (antimuscarinic). This creates a live research question: can the M1→Gq→PLCβ→iMSN cholinergic-support branch be interrupted WITHOUT the antimuscarinic liability class? The PLCβ1b–Shank3 effector-localization decoupler (from the α1 chat) is precisely the precedent-shaped tool for the muscarinic Gq branch.
4. **5-HT2A class upgrade:** −1.07 class SMD + trazodone's sedation-free improvement + cyproheptadine's new RCT make the 5-HT2A axis the best "clinical-anchor" tier-1 candidate; pimavanserin-class inverse agonism (selective, approved, CNS-penetrant) is the unadjudicated clean-agent question.
5. **The α2A-NE falsification:** mianserin/mirtazapine raise NE yet work ⇒ any hierarchy entry premised on lowering NE output is demoted; amplifier-axis entries must act postsynaptically (α1-Gq interface) or at β/Gs effector level, not at the LC faucet.

## 4. Subagent reports — appended when they land
- kinase/maintenance hunt: (pending)
- blacklist audit: (pending)
- approved-drug screen: (pending)
