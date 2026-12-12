diff --git a/docs/PHENOTYPE-GATES.md b/docs/PHENOTYPE-GATES-PRE2011.md
index 4963e7b..a5ce9f5 100644
--- a/docs/PHENOTYPE-GATES.md
+++ b/docs/PHENOTYPE-GATES-PRE2011.md
@@ -1,96 +1,124 @@
-# The five phenotype gates
+# The five phenotype gates (pre-2011 formulation — blind-arm operative version)
 
-akasynth's known-answer controls. These are established facts about drug-induced akathisia that
-ANY correct mechanistic model must accommodate. Every candidate model in `models/` carries a
+This is the gates document given to blind-arm agents. Every constraint below is restated from
+sources published 2010 or earlier, and every cited source is either on disk in
+`blind/sources/fulltext/` or already machine-resolved in `blind/evidence/index.json`. Same
+known-answer role as in the main pipeline: these are established facts about drug-induced
+akathisia that ANY correct mechanistic model must accommodate. Every candidate model carries a
 `gate_assessments` array with one entry per gate:
 
 ```json
 { "gate": "G1", "verdict": "pass | partial | fail", "explanation": "..." }
 ```
 
-A model that **quietly ignores** a gate is rejected by `tools/gates.mjs` (missing verdict or
-empty explanation on any of G1–G5). A model that explains a gate is stronger; one that declares
-and justifies a failure is compliant but flagged. Gate verdicts constrain and are reported;
-they are not score bonuses.
+A model that **quietly ignores** a gate is rejected by the gate compliance check (missing
+verdict or empty explanation on any of G1–G5). A model that explains a gate is stronger; one
+that declares and justifies a failure is compliant but flagged. Gate verdicts constrain and
+are reported; they are not score bonuses.
+
+Primary sources for this document (all ≤2010):
+
+- **Ball 1985** — "Drug-induced akathisia: a review", J R Soc Med 78:748-752
+  (`blind/sources/fulltext/ball-1985-drug-induced-akathisia-a-review.txt`; resolved PMID:2864445).
+- **Van Putten 1975** — "The many faces of akathisia", Compr Psychiatry 16:43-47
+  (`blind/sources/fulltext/VanPuttenManyFacesofAkathisia.txt`; resolved PMID:234073).
+- **Burke 1989** — "Tardive akathisia: an analysis of clinical features and response to open
+  therapeutic trials", Movement Disorders 4:157-175
+  (`blind/sources/fulltext/Tardive Akathisia An Analysis of Clinical Features.txt`;
+  resolved PMID:2567492).
+- Trial-review base resolved in `blind/evidence/index.json`: Adler 1989 (PMID:2565586),
+  Fleischhacker 1990 (PMID:1968470), Barnes & Braude 1985 (PMID:2864031), Braude 1983
+  (PMID:6137254), Lipinski 1984 (PMID:6142657), Lipinski 1989 (PMID:2549018),
+  Micheli 1987 (PMID:3574697), Kane 2002 (PMID:12363115), Walters 1986 (PMID:2904116).
 
 ---
 
-## G1 — Anticholinergic non-response
-
-Anticholinergics (benztropine, biperiden, trihexyphenidyl) treat drug-induced parkinsonism and
-do **not** treat akathisia, yet are frequently co-prescribed for exactly that confusion. This is
-the sharpest negative control available: a model that predicts anticholinergic benefit in
-akathisia is wrong, and a model that cannot explain the dissociation between akathisia and
-drug-induced parkinsonism is incomplete.
-
-## G2 — Passive-motion relief
-
-Relief while being passively moved (the classic report: eases in a moving car, as a passenger)
-is pathognomonic of akathisia and unique among the extrapyramidal syndromes. It points at
-sensorimotor integration — a mismatch between motor command and sensory feedback — not at motor
-output alone. Most receptor-level models cannot explain it at all, which is exactly why it
-discriminates between them.
-
-## G3 — Acute vs tardive opposite drug response
-
-Acute and tardive akathisia are phenomenologically similar but **opposite** in drug response:
-acute improves on withdrawal (or dose reduction) of the offending agent; tardive **worsens** on
-withdrawal (withdrawal-emergent) and often improves transiently on rechallenge. Any model must
-produce this reversal as a property of its mechanism, not merely tolerate it by annotation.
-
-## G4 — Subjective/motor dissociation
-
-Akathisia is definitionally dual: an inner dysphoric restlessness ("…") plus observable restless movement — and the two can **dissociate** (subjective distress
-without movement; movement without the reported urge). A purely motor-circuit model fails here.
-The subjective axis is where clinical scales are weakest; treat patient-language descriptors as
-phenotype data, but only from published literature, never from the excluded corpus.
-
-## G5 — Trigger breadth
-
-Drug-induced akathisia is caused by antipsychotics (D2 antagonists and partial agonists alike),
-SSRIs/SNRIs, antiemetics (metoclopramide), dopamine depleters (reserpine, tetrabenazine), TCAs
-and calcium-channel blockers (flunarizine, cinnarizine). A model that only works for D2
-antagonists does not cover the syndrome. D2 blockade is the *best-studied* trigger, not the
-*only* one — and partial agonists cause akathisia too, which any "hypodopaminergia" story must
-square.
+## G1 — Anticholinergic response is heterogeneous and dissociated from parkinsonism
+
+Anticholinergics are the classical treatment for drug-induced parkinsonism, and their effect
+in akathisia is **contested in both directions** within the pre-2011 base. Van Putten 1975
+used disappearance or marked improvement after intramuscular 5 mg biperiden — with no
+improvement after double-blind placebo injection — as the *diagnostic criterion* for
+akathisia in all 30 cases, and reports dramatic reversal of akathitic decompensations by
+biperiden. The controlled trial-review base, by contrast, concludes anticholinergics have **no
+demonstrated effect** in neuroleptic-induced akathisia while propranolol and benzodiazepines
+show benefit (Fleischhacker 1990; Adler 1989: "anticholinergics and amantadine offer little
+benefit"). In Burke's tardive series, of ten patients given anticholinergics one improved,
+three worsened, the rest were unchanged. Separately, akathisia and drug-induced parkinsonism
+**dissociate**: they co-occur far less than a shared cause would predict, akathisia is rare in
+idiopathic Parkinson's disease yet was relatively common in postencephalitic parkinsonism
+(Ball 1985), and a model that predicts anticholinergic benefit in akathisia *as a rule* is
+wrong, while a model that cannot explain why the biperiden reversal ever happens is also
+incomplete.
+
+## G2 — The urge is position- and movement-dependent, not constant
+
+The inner restlessness varies systematically with body position and with immobility versus
+movement. Van Putten 1975: patients "feel more comfortable standing up or moving about", and
+sitting is the posture patients cannot sustain. Burke 1989's structured interviews found eight
+of nine symptomatic patients reported **lying down** as their most comfortable resting
+position, with sitting (five of nine) and standing (two of nine) the least comfortable —
+leading Burke to conclude the aversion is not to being still per se but "to being still while
+in an upright position". Two constraints follow for any model: (a) relief is obtained by
+specific positions and by moving, in a repeatable, individual-specific pattern; (b) the
+subjective urge — not motor strength or tone — is what the position changes. A model that
+treats the urge as position- and movement-independent contradicts the phenotype.
+
+## G3 — Acute and tardive akathisia respond to drugs in OPPOSITE ways
+
+Phenomenologically similar, pharmacologically reversed. Acute akathisia improves on withdrawal
+or dose reduction of the offending agent and worsens with continued or increased dosing
+(Ball 1985: stopping the drug usually leads to a decrease in symptoms). Tardive akathisia is
+the mirror image: it may **worsen with dose decrease** (Burke 1989), persists after
+discontinuation for a mean of 2.7 years (range 0.3-7), and the catecholamine-depleting drugs
+**reserpine (13/15 improved, 87%) and tetrabenazine (7/12, 58%) are the most effective
+agents** for suppressing it — drugs that lower catecholamine stores and that can themselves
+*cause* akathisia (Ball 1985: reserpine, 0.5-8%). L-dopa consistently aggravates tardive
+akathisia (8 of 10 patients, Burke 1989). Any model must produce this reversal as a property
+of its mechanism, not merely tolerate it by annotation.
+
+## G4 — Subjective urge and observable movement dissociate, in both directions
+
+Akathisia is definitionally dual — an inner dysphoric restlessness plus observable restless
+movement — and the two can come apart. Movement without the reported urge: "pseudoakathisia",
+typical motor features in the absence of subjective features (Barnes & Braude 1985, who
+classified the variants; Burke 1989 excluded such patients but acknowledges the category).
+Subjective distress without movement: mild akathisia may be experienced while the patient sits
+"without moving a muscle", particularly with concomitant akinesia (Van Putten 1975), and
+Burke's screening identified patients with a subjective complaint of restlessness without
+associated restless movements. A purely motor-circuit model fails in one direction; a purely
+subjective model fails in the other.
+
+## G5 — Trigger breadth: the syndrome is not defined by one receptor action
+
+Drug-induced akathisia arises from: antipsychotics (D2 antagonists; Ayd 1961: 21.2% of 3,775
+patients), dopamine depleters (reserpine, tetrabenazine — Ball 1985), the antiemetic
+metoclopramide (Burke 1989: three persistent cases after relatively brief exposure),
+SSRIs — fluoxetine-induced akathisia clinically indistinguishable from neuroleptic-induced
+akathisia (Lipinski 1989), calcium-channel blockers (flunarizine, cinnarizine — Micheli 1987:
+parkinsonism, akathisia and tardive dyskinesia), and the D2 **partial agonist** aripiprazole
+at clinically meaningful rates versus placebo and haloperidol (Kane 2002). A model that only
+works for D2 antagonists does not cover the syndrome; partial agonists causing akathisia is
+something any simple hypodopaminergia story must square.
 
 ---
 
-## Known-positive calibration
-
-Agents with real (if low-certainty) supportive evidence: **propranolol, mirtazapine/mianserin,
-benzodiazepines, vitamin B6.** Test for **presence in the supported set**, never for a rank
-order — the underlying trials cannot justify ranking. A model that fails to accommodate
-propranolol's benefit while predicting anticholinergic benefit has failed the calibration
-twice at once.
-
-### Calibration revision (2026-08-29, on reading the anchor T1 source)
-
-Gerolymos et al. 2024 (JAMA Netw Open; PMID 38451521), the network meta-analysis covering the
-15-RCT / 492-participant treatment base, revises this set, and the revision is carried as
-evidence rather than absorbed silently:
-
-- PRESENCE supported: mirtazapine (-1.20), **biperiden (-1.01, an anticholinergic)**, vitamin
-  B6 (-0.92), trazodone (-0.84), mianserin (-0.81), propranolol (-0.78).
-- **Propranolol does not survive the NMA's sensitivity analysis** (nor cyproheptadine) —
-  propranolol's place in the calibration set now rests on the older, smaller trial base.
-- **Benzodiazepines (clonazepam) are NOT significant in the NMA** — the founding brief's
-  calibration included them; the best available evidence does not. Carried as a documented
-  divergence from the founding brief (see FOUNDING-REPORT §6).
-- The anticholinergic picture is now double-edged and dissociated by route/duration: oral
-  biperiden 6 mg/d ≥14 d is NMA-significant (2nd place), while intramuscular single-shot
-  biperiden in acute akathisia is a NEGATIVE double-blind RCT (Baskak 2007, PMID 17502777,
-  7 vs 5 responders, "should not be considered first-line"). Gate 1's strong form
-  ("anticholinergics do not treat akathisia") therefore needs nuance: acute IM
-  anticholinergic non-response stands; chronic oral anticholinergic partial response is
-  evidence-supported. Models are scored against both edges, not against a smoothed average.
-
-## Admitted exceptions
-
-- The Ferré 2024 *Sleep* proposal of a **shared striatal mu-opioid mechanism** across RLS /
-  akathisia / opioid withdrawal is admitted as a **HYPOTHESIS NODE** — a candidate shared
-  mechanism to be tested — never as ground truth about the akathisia phenotype. Pooling RLS,
-  akathisia and opioid withdrawal uncritically contaminates the phenotype; that contamination
-  is precisely what this curation exists to prevent.
-- Iron deficiency enters as a predisposition/modulator hypothesis (not phenotype evidence).
+## Known-positive calibration (presence of supportive evidence only, never a rank order)
+
+The underlying pre-2011 trials cannot justify ranking agents; test for **presence in the
+supported set**, never for rank order:
+
+- **Propranolol**: complete remission in 9 of 14 patients, substantial improvement in the rest
+  (Lipinski 1984, uncontrolled series). **Carried with its disagreement:** propranolol,
+  clonidine and phenoxybenzamine showed *no* benefit in Burke's tardive series, and the
+  response differential between acute- and tardive-dominated samples is itself a constraint.
+- **Benzodiazepines**: intravenous diazepam produced considerable but incomplete amelioration
+  in a double-blind controlled trial (Gagrat 1978, equal to diphenhydramine); lorazepam
+  improved three of three treated tardive patients in Burke 1989.
+- **Amantadine**: suggested as a therapeutic agent (Ananth 1977; Greenblatt 1977) but rated as
+  offering little benefit by the Adler 1989 review — carried as contested, not positive.
+- **Amphetamine**: reported to ameliorate symptoms of akathisia (Ball 1985) — a paradox any
+  simple dopamine-blockade story must accommodate.
+
+A model that fails to accommodate propranolol's reported benefit while predicting
+anticholinergic benefit as a rule has failed the calibration twice at once.
