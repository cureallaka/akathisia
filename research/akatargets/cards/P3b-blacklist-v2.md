# P3b — BLACKLIST v2 (final merged blacklist)

**Task P3b** · akatargets · 2026-11-28 · Inputs: `00-context-and-brief.md`, `01-evidence-snapshot.md`, `03-inputs-collected.md` §C, `cards/P3a-reaudit.md`.
**Provenance:** P3a landed at 04:24 during this task (agent waited and read it in full). **No new claims are introduced by this card** — every entry is a merge of facts already in the shared files, so no external re-verification was performed.

**Merge rules.** Base = v1 19-entry blacklist (03 §C). P3a killed 22 of 42 audited nominations; 2 of those rows dedupe into v1 entries (VMAT2 → #5; biperiden-class antimuscarinics → #6), leaving **20 new kills**. Master table = **39 entries**. No v1 entry was reversed by P3a. Rows 20–39 are P3a-original.

---

## 1. Master table — 39 entries

| # | Target | Filter | One-line reason | Citation | Source |
|---|---|---|---|---|---|
| 1 | Global Gq/11 inhibition (FR900359/YM-254890) | F1+F2 | Global Gq blockade is pan-liability; the tool lacks oral bioavailability and brain penetration | Schlegel 2021 (03 §C1) | v1 |
| 2 | Global p38α inhibition | F1+F3 | Deletes the compensatory desensitization machinery of the KOR→p38 aversion branch | Clayton/Chavkin 2009 (03 §C2; 00 §2a) | v1 |
| 3 | Global NMDAR blockade (ketamine/memantine) | F1 | Global channel blockade carries dissociation/cognition/EPS liability | Krystal 1994 (03 §C3) | v1 |
| 4 | D2 blockade as treatment | F3 | Re-occupancy of the offending receptor deepens the lesion; occupancy logic runs backwards | Kapur 2000 (03 §C4) | v1 |
| 5 | VMAT2 inhibition for akathisia | F3 | Dopamine depletion is itself a route TO akathisia; helps hyperkinesia while deepening parkinsonism/depression; TD evidence ≠ akathisia evidence | Tetrabenazine label; 01 §1b; P3a row 36 | v1 + P3a |
| 6 | Anticholinergics (biperiden-class included) | F1+F3 | Cognitive-decline/dementia meta + TD aggravation; worsened in corpus (benztropine n=147); the biperiden paradox — best drug-level SMD (−1.01) on the filter-worst scaffold — survives only as the PLCβ1b–Shank3 research question | Pieper 2020; APA no-routine note (01 §1b); 00 §2c n=147; P3a rows 21/22 | v1 + P3a |
| 7 | 5-HT2A PAM (ebelin lactone direction) | F2+F4 | Binding-only Ki (0.45 µM M1), not a validated PAM; wrong functional direction vs 5-HT2A antagonism evidence | 00 §2b; Poyurovsky 2006 (03 §C7) | v1 |
| 8 | AC5 targeting via vidarabine | F2 | Vidarabine is NOT AC5-selective (does not discriminate AC5/AC6) | Brand 2013; Seifert 2014 (00 §2b; 03 §C8) | v1 |
| 9 | A2A–D2 heteromer-disrupting peptides | F4 | Interface disruption alters orthosteric recognition — the canonical allosteric-fragility kill | Borroto-Escuela 2018; Ferré 2018 (03 §C9) | v1 |
| 10 | D2–DISC1 and D2–CaMKII peptides | F2 | Internalization/trafficking change and Gi-determinant overlap, not state-selective interface pharmacology | Su 2014 Neuron; Zhang 2014 (03 §C10) | v1 |
| 11 | Mitragynine as α2-directed agent | F2 | Low-potency α2A ANTAGONIST — direction wrong for an LC-NE suppressor | Chen 2025 (00 §2b) / Ware 2025 (03 §C11) — citation-name discrepancy flagged for auditors | v1 |
| 12 | L-DOPA / dopaminergic agonists | F3 | Psychosis/dyskinesia liability; ropinirole gave no akathisia benefit in corpus | 00 §2c n=262, 295 (03 §C12) | v1 |
| 13 | Broad modulators (thymoquinone, curcumin, resveratrol, CBD, ginkgo) | F2 | No akathisia outcome measure exists anywhere for any of them | 03 §C13 | v1 |
| 14 | Opioids | F1+F3 | Respiratory/dependence liability + masking-not-mechanism; dysphoric trade-offs | 03 §C14 | v1 |
| 15 | Mirtazapine 45–90 mg forced titration | F1 dose-conditional | Dose-conditional failure in corpus (n=592–603); 15 mg RCT evidence is explicitly NOT blacklisted | 00 §2c; Poyurovsky 2003/2006 (03 §C15) | v1 |
| 16 | Trace lithium (orotate 1–5 mg elemental) | F2 | Inert at trace doses; corpus nulls/shakes | 00 §2c n=203, 497, 499 (03 §C16) | v1 |
| 17 | Catch-all F4 (allosteric-stabilization / negative-cooperativity-only pharmacology) | F4 | Any nominee whose only available pharmacology is conformational stabilization or negative cooperativity is excluded by definition — instantiated concretely in v2 by rows 27, 29, 30, 34 | Christopoulos & Kenakin 2002 (03 §C17) | v1 |
| 18 | D1–D2 heteromer Gq targets | F2 | SKF-83959 heteromer actions are off-target confounds; heteromer Gq coupling itself contested | Lee/Mailman 2014 (03 §C18; 00 §2a) | v1 |
| 19 | 5-HT2A–PSD95 disruption | F2+F4 | PSD95-scaffold disruption changes receptor trafficking/abundance; rejecting this interface does NOT reject the 5-HT2A receptor-class pharmacology (kept as Tier-2 top axis) | 00 §2a; 01 §2 note (03 §C19) | v1 |
| 20 | A2A antagonism (receptor class) | F2+F3+F4 | Ligand-dependent conformational preference/pre-post profiles (F2); demonstrated opposite requirement in the tardive-like state — A2A agonist restores dorsal iMSN activation (F3); heterotetramer negative cooperativity makes D2 modulation non-monotonic (F4); plus locomotor cross-sensitization risk | Bonaventura 2015; Orru 2011; Nagaoka 2023; Hsu 2010 (01 §1a; P3a row 1) | P3a |
| 21 | A2A agonism (receptor class) | F3+F4 | Mirror conflict: pro-cataleptic acutely (CGS-21680); same heteromer non-monotonicity; no clinical program | Nagaoka 2023 via 01 §1a (P3a row 2) | P3a |
| 22 | Istradefylline (drug) | F1+F2+F3+F4 | PD AE profile (dyskinesia OR 1.77, hallucination OR 2.08, label vs major psychotic disorder); direction-ambiguous AEs; tardive state requires the opposite target direction; inherits heteromer non-monotonicity; zero human akathisia data | 2026 istradefylline meta; Varty 2008; Bonaventura 2015 (01 §1a; 03 §D2; P3a row 3) | P3a |
| 23 | Global GluN2B blockade (CP-101,606-class) | F1+F3 | Mood/CV/cognitive liability; entailed tardive wrong-way — further reduces already-hypoactive iMSN activation | P2b via P3a row 4; 01 §3.1 bifurcation | P3a |
| 24 | M1-Gq cholinergic-support reduction (receptor class) | F3 (+F2 flag) | Acute-help vs tardive/withdrawal-worse class direction; M4-KO shows the catalepsy-dominant receptor is M4, not M1 — benefit attribution uncertain; the admissible remainder is the PLCβ1b–Shank3 effector-localized shape | P1b r9 + P2d via P3a row 5 | P3a |
| 25 | RGS9-2 enhancement | F3 | GAP augmentation shortens the D2-Gi signals the withdrawal state needs (layer-internal direction conflict, P2g N2); primate overexpression also diminishes ropinirole's benefit; KO phenotype is rechallenge dyskinesia, not akathisia | Gold 2007 PMID 18160641; Kovoor 2005 PMID 15728856 (03 §B2; P3a rows 7/§3.2) | P3a |
| 26 | GRK3-RH Gq scavenging | F1+F2+F3 | Region-scoped Gq strip also hits M1/5-HT2A/mGlu1; GRK3 is striatum-LOW (supraphysiologic dosing); inherits the antimuscarinic tardive flip; GRK3-KO psychosis-like phenotype — retained only as ex-vivo probe tooling inside the P2a SEA test | Ahmed 2008 PMID 18178904; Ahmed 2015 PMID 26043205; Sellgren 2021 PMID 33976392 (03 §B3; P3a row 8) | P3a |
| 27 | CP-AMPAR removal / exchange | F1+F4 | Pore route suppresses FSIs → dyskinesia/dystonia-like movements (composition ≠ cell-pathology selectivity); only available pharmacology is use-dependent state-trapping pore blockade or an mGlu1 PAM — the "only F4-class modulators exist" kill condition; AAV-GluA2(R) survives as genetic tool | 03 §A3; P2g N4 via P3a row 10/§3.3 | P3a |
| 28 | D2-MSN Gi restoration (hM4Di) | F3 (chemogenetic-only) | The gold-standard causal rescue, not a drug target: bypasses the native lesion, endpoint is cocaine cross-sensitization (not an akathisia pattern), and sign-conflicts with the entailed tardive wrong-way | Kruyer 2021 via 01 §1a; 03 §A2 (P3a row 11) | P3a |
| 29 | mGlu1 PAM (SYN119) | F3+F4 | No single direction serves all subtypes (constitutive pro-excitatory face vs substrate-mediated effect); PAM = allosteric conformational stabilization with post-washout re-emergence | 03 §A3 (P3a row 12) | P3a |
| 30 | PLG / CLG / PAOPA (D2 conformational modulation) | F2+F3+F4 | Old, endpoint-limited, conformation-unmeasured evidence; CLG-alone region-opposite apomorphine effects; heterotropic positive modulation of agonist affinity = allosteric conformational stabilization, F4 literal | 03 §A1 (P3a row 13) | P3a |
| 31 | α2A agonism (clonidine ± guanfacine) | F3 | Bidirectional α2 incoherence: α2-antagonist RCT-grade acute signal (mianserin/mirtazapine raise NE and work) vs α2-agonist tardive case reports — with the LC-faucet premise falsified at drug level, the axis cannot hold one direction | Zubenko 1984; Adler 1987; Nishikawa 1990 (03 §D6); 01 §3.5 (P3a row 14/§3.6) | P3a |
| 32 | Cyproheptadine as drug | F1 (as product) | Polyvalent H1/α1/anticholinergic-adjacent liability with unresolved sedation confound; the 2026 RCT (ARR 0.52, NNT≈2) is retained as the carrier of the 5-HT2A direction, not of the product | Shams-Alizadeh 2026 (01 §1b; 03 §D; P3a row 15) | P3a |
| 33 | GME (geissoschizine methyl ether) | F1+F2 | NaV/CaV/IK/nACh inhibition at IC50s overlapping functional receptor doses; manufacturer-COI binding review + single heterologous assay; ~10³ brain-exposure gap (Cmax nM vs µM potency) with zero akathisia data — fails the program bottleneck formula on 2 of 3 terms; surpassed by pimavanserin on the same axis | P2h §3/§7 via P3a row 16/§3.5 | P3a |
| 34 | Conantokin–GluN2B peptides | F4 (+F2/F3 flags) | Ca²⁺-dependent helix conformation and channel-state trapping = F4 literal; heterologous-only selectivity; acute-vs-chronic direction-conflict risk mirroring the A2A bifurcation; intrathecal tool-grade only, no CNS-penetrant analog | P2h via P3a row 17 | P3a |
| 35 | LRRK2 inhibition (MLi-2) | F2 | Effect attenuates acute/subchronic catalepsy but is NOT persistent at the chronic timepoint — evaporates exactly where the program needs it | 03 §A (P3a row 18) | P3a |
| 36 | HDAC1 knockdown | F1 | Epigenomic breadth; catalepsy-only endpoint in aged mice via CRISPR — no supersensitivity evidence; the program's central negative (no causal + normal-sparing node) applies | 03 §A (P3a row 19) | P3a |
| 37 | TNFα–AMPAR brake as a target | F3 anti-nomination | The brake is protective: TNFα internalizes CP-AMPARs preferentially and is NECESSARY to reduce haloperidol EPS — removing it is direction-wrong by program rule | Lewitus 2014 PMID 24790185 (03 §B6; P3a row 20) | P3a |
| 38 | NAC / xCT cystine–glutamate | F2+F3 | Corpus nulls (n=107, 522); GLT-1 INCREASED in the DSS state — direction conflict | Kimura DSS via 03 §A4; 00 §2c (P3a row 21) | P3a |
| 39 | α2δ gabapentinoid | F3 | Entailed tardive wrong-way — reducing iMSN glutamate drive in an iMSN-hypoactivation state; withdrawal-induced-akathisia report; no established akathisia RCT (N=9 enacarbil pilot only) | See 2011; Takeshima 2018 (03 §D5; P3a row 22) | P3a |

**Count:** 19 v1 base + 20 P3a-original = 39. P3a kill-rows deduped: VMAT2 → #5; biperiden-class → #6. (P3a headline "22 of 42 killed" reconciles as 20 new + 2 dedupes.)

---

## 2. Borderline-with-conditions — carried UNCHANGED from 03 §C

- **Vitamin B6, short-course only** (600–1200 mg/day × 5 d): very-low confidence, subjective > objective; sensory neuropathy at chronic high dose. The only clean clinical positive in the program; a short-course probe, not a mechanism target.
- **Mirtazapine 15 mg, short-course**: RCT-anchored (Poyurovsky 2003, 2006; Praharaj 2015 meta RR 6.67; Gerolymos 2024 NMA SMD −1.20 [−1.83,−0.58]) — best drug-level anchor, capped below Tier-1 by polyvalency discipline (H1 sedation/weight + α2 antagonism raising NE) and rare paradoxical induction.
- **Propranolol as comparator only**: class SMD −0.46 (low confidence); corpus-weak in the withdrawal-SNRI/benzo cohort (failures at n=231, 258, 342, 358, 372, 386, 442) — potency/evidence problem, not a direction problem.
- **Benzos as adjunct only**: class SMD −1.62 (very low confidence); temporary masking; Valium made one subject worse (n=265). Never a mechanistic arm.

**v1 "unadjudicated" remainder — v2 status deltas** (carried for completeness; the four entries above are the unchanged borderline list):
- Istradefylline: borderline → **blacklisted v2** (#22). NAC/xCT: borderline → **blacklisted v2** (#38).
- Buspirone, amantadine, levetiracetam, 5-HT3 antagonists (granisetron): excluded at drug-screen (03 §D: buspirone open-negative ×2 and self-induces akathisia — Rissardo 2020; amantadine pro-agitation F1; levetiracetam SV2A-remote/can-induce; granisetron open pilot negative). **These four were never independently P3a-audited** — flagged for the synthesis agent to either fold in or leave as drug-screen footnotes.
- Valproate: null (SMD −0.18, 01 §1b). Iron, CB1 (Tier-2 low), σ1R: remain unadjudicated.

---

## 3. Auditor notes

1. **No v1 reversals.** Every one of the 19 base entries stands as killed in v2; P3a independently reproduced VMAT2 and the antimuscarinic class kill without diverging.
2. **The A2A axis is now fully blacklisted** at every level (antagonism #20, agonism #21, istradefylline #22, heteromer-disruption #9) — superseding 01 §1a's "Tier-2 at best" hold, which P3a upgraded on the demonstrated tardive-state direction reversal.
3. **The catch-all F4 (entry #17) is now non-empty in concrete terms**: rows 27, 29, 30, 34 are its instantiations; any future nominee with only allosteric-stabilization pharmacology is presumed blacklisted under it.
4. **Citation discrepancy flagged** (row 11): mitragynine α2A-antagonism source is "Chen 2025" in 00 §2b and "Ware 2025" in 03 §C11 — one name is wrong; auditors should reconcile against the primary paper before any downstream reuse.
5. **Tier-2 survivors are not blacklisted and are not relisted here** — pimavanserin/5-HT2A axis, mirtazapine ≤15 mg, trazodone 50 mg, B6 short-course, TRPV1/AM404 (tardive-only), α1B ICL3–Gq/11 decoy, α1A–RGS2, nNOS–CAPON, KOR→p38α assembly, GRK6/ARRB2, D2–GluN2B, PLCβ1b–Shank3, 5-HT2C, cyclazosin, prazosin, yokukansan (deconvolution comparator), CB1-low, TAAR1 (state-split). Per P3a §2, the synthesis hierarchy should publish Tier-1 as explicitly empty/vacated rather than force a clean candidate.

*Agent-Model: z-ai/glm-5.3-flash · Handoff: task P3b (blacklist v2) — no commit made; file write only.*
