# The phenotype gates

akasynth's known-answer controls. These are established facts about drug-induced akathisia that
ANY correct mechanistic model must accommodate. Every candidate model in `models/` carries a
`gate_assessments` array with one entry per gate:

```json
{ "gate": "G1", "verdict": "pass | partial | fail", "explanation": "..." }
```

A model that **quietly ignores** a gate is rejected by `tools/gates.mjs` (missing verdict or
empty explanation on any gate in that tool’s list). A model that explains a gate is stronger;
one that declares and justifies a failure is compliant but flagged. Gate verdicts constrain and
are reported; they are not score bonuses. A gate marked **PREDICTED** carries weight 0 and asks
models what they predict: its failures are flagged, not rejections.

---

## G1 — Anticholinergic non-response

Anticholinergics (benztropine, biperiden, trihexyphenidyl) treat drug-induced parkinsonism and
do **not** treat akathisia, yet are frequently co-prescribed for exactly that confusion. This is
the sharpest negative control available: a model that predicts anticholinergic benefit in
akathisia is wrong, and a model that cannot explain the dissociation between akathisia and
drug-induced parkinsonism is incomplete.

## G2 — Passive-motion relief

Relief while being passively moved (the classic report: eases in a moving car, as a passenger)
is pathognomonic of akathisia and unique among the extrapyramidal syndromes. It points at
sensorimotor integration — a mismatch between motor command and sensory feedback — not at motor
output alone. Most receptor-level models cannot explain it at all, which is exactly why it
discriminates between them.

## G3 — Acute vs tardive opposite drug response

Acute and tardive akathisia are phenomenologically similar but **opposite** in drug response:
acute improves on withdrawal (or dose reduction) of the offending agent; tardive **worsens** on
withdrawal (withdrawal-emergent) and often improves transiently on rechallenge. Any model must
produce this reversal as a property of its mechanism, not merely tolerate it by annotation.

## G4 — Subjective/motor dissociation

Akathisia is definitionally dual: an inner dysphoric restlessness ("…") plus observable restless movement — and the two can **dissociate** (subjective distress
without movement; movement without the reported urge). A purely motor-circuit model fails here.
The subjective axis is where clinical scales are weakest; treat patient-language descriptors as
phenotype data, but only from published literature, never from the excluded corpus.

## G5 — Trigger breadth

Drug-induced akathisia is caused by antipsychotics (D2 antagonists and partial agonists alike),
SSRIs/SNRIs, antiemetics (metoclopramide), dopamine depleters (reserpine, tetrabenazine), TCAs
and calcium-channel blockers (flunarizine, cinnarizine). A model that only works for D2
antagonists does not cover the syndrome. D2 blockade is the *best-studied* trigger, not the
*only* one — and partial agonists cause akathisia too, which any "hypodopaminergia" story must
square.

## Persistence gates (added 2026-10-01)

G6–G11 come from the pre-registered screen in `runs/PERSISTENCE-GATES-2026-10-01.json` (queries
fixed in 87e4109 before any request); contradictions found there are named, never averaged away.
C12 — *the substrate itself outlasts clearance* — is **not** a gate: its only T1–T3 OBSERVED
support lies outside akathisia, so it stands ANALOGUE_ONLY and nothing is assessed against it.

## G6 — Onset window

Most onsets fall within ~3 weeks of initiation or dose increase in pooled placebo-controlled trials
(PMID 20098527, 33915374, 20008446), and faster titration raises the hazard (PMID 30443794) — a
window, not accumulated exposure. Against it: delayed onset on a stable dose (PMID 21845006).
**Falsifier:** a prospective cohort with time-stamped onsets whose hazard is flat across exposure.

## G7 — Persistence after withdrawal (PREDICTED, weight 0)

**A prediction, not a control.** That akathisia outlives withdrawal and clearance is supported only
at T4 — 26 patients off dopamine antagonists, akathisia persisting a mean 2.7 years (PMID 2567492)
— and T4 never promotes. A failure here is *flagged*, never a rejection. **Falsifier, and equally
the study that would promote it:** prospective follow-up after documented withdrawal and clearance.

## G8 — Iron modulation

Akathisic patients have lower serum iron than treated non-akathisic patients: a meta-analysis of 10
cross-sectional studies (PMID 32444336) plus five series (PMID 7979885, 1676049, 2884371, 12650948,
10760378). The **association** is the gate; predisposition versus consequence is unsettled and five
contradicting edges including prospective nulls are carried. **Falsifier:** a powered prospective
cohort with pre-treatment iron indices and no association in either direction.

## G9 — Dose and occupancy dependence

Risk rises with dose: a dose-response meta-analysis of 98 RCTs with drug-specific plateauing curves
(PMID 37075639), 3× versus 1× the minimum effective dose (PMID 32415847), two RCTs (PMID 3555385,
8694168), and occupancy correlates (PMID 10688158, 1534178, 30449883). It does **not** license a
single occupancy threshold — none was located — and plasma-level and dose-reduction nulls are
carried. **Falsifier:** flat akathisia odds across the licensed dose range.

## G10 — Separable from tardive dyskinesia

They dissociate: over 8 years akathisia tracked the current agent while TD did not (PMID 18055180);
tardive akathisia had different cognitive and symptom correlates than orofacial TD (PMID 8831862);
chronic akathisia was unrelated to TD in 120 long-stay inpatients (PMID 7909711). A published
dissociation, not an assertion of difference; five co-occurrence findings are carried against it.
**Falsifier:** powered cohorts in which the two share determinants and course.

## G11 — Separable from restless legs syndrome

Direct comparisons separate them: RLS was worse at night and in repose far more often and periodic
movements in sleep were universal in RLS but not akathisia (PMID 1682986); the long-latency flexor
reflex differs (PMID 28115240, whose akathisia patients were drug-exposed and whose RLS patients
were drug-naive). Against it: periodic limb movements in akathisia (PMID 9538563), RLS raising
akathisia risk 13/17 versus 6/33 (PMID 12858135), and the shared-substrate hypotheses below.
**Falsifier:** matched comparisons where circadian profile, limb movements and reflexes coincide.

---

## Known-positive calibration

Agents with real (if low-certainty) supportive evidence: **propranolol, mirtazapine/mianserin,
benzodiazepines, vitamin B6.** Test for **presence in the supported set**, never for a rank
order — the underlying trials cannot justify ranking. A model that fails to accommodate
propranolol's benefit while predicting anticholinergic benefit has failed the calibration
twice at once.

### Calibration revision (2026-08-29, on reading the anchor T1 source)

Gerolymos et al. 2024 (JAMA Netw Open; PMID 38451521), the network meta-analysis covering the
15-RCT / 492-participant treatment base, revises this set, and the revision is carried as
evidence rather than absorbed silently:

- PRESENCE supported: mirtazapine (-1.20), **biperiden (-1.01, an anticholinergic)**, vitamin
  B6 (-0.92), trazodone (-0.84), mianserin (-0.81), propranolol (-0.78).
- **Propranolol does not survive the NMA's sensitivity analysis** (nor cyproheptadine) —
  propranolol's place in the calibration set now rests on the older, smaller trial base.
- **Benzodiazepines (clonazepam) are NOT significant in the NMA** — the founding brief's
  calibration included them; the best available evidence does not. Carried as a documented
  divergence from the founding brief (see FOUNDING-REPORT §6).
- The anticholinergic picture is now double-edged and dissociated by route/duration: oral
  biperiden 6 mg/d ≥14 d is NMA-significant (2nd place), while intramuscular single-shot
  biperiden in acute akathisia is a NEGATIVE double-blind RCT (Baskak 2007, PMID 17502777,
  7 vs 5 responders, "should not be considered first-line"). Gate 1's strong form
  ("anticholinergics do not treat akathisia") therefore needs nuance: acute IM
  anticholinergic non-response stands; chronic oral anticholinergic partial response is
  evidence-supported. Models are scored against both edges, not against a smoothed average.

## Admitted exceptions

- The Ferré 2024 *Sleep* proposal of a **shared striatal mu-opioid mechanism** across RLS /
  akathisia / opioid withdrawal is admitted as a **HYPOTHESIS NODE** — a candidate shared
  mechanism to be tested — never as ground truth about the akathisia phenotype. Pooling RLS,
  akathisia and opioid withdrawal uncritically contaminates the phenotype; that contamination
  is precisely what this curation exists to prevent.
- Iron deficiency enters as a predisposition/modulator hypothesis (not phenotype evidence).
