# The five phenotype gates (pre-2011 formulation — blind-arm operative version)

This is the gates document given to blind-arm agents. Every constraint below is restated from
sources published 2010 or earlier, and every cited source is either on disk in
`blind/sources/fulltext/` or already machine-resolved in `blind/evidence/index.json`. Same
known-answer role as in the main pipeline: these are established facts about drug-induced
akathisia that ANY correct mechanistic model must accommodate. Every candidate model carries a
`gate_assessments` array with one entry per gate:

```json
{ "gate": "G1", "verdict": "pass | partial | fail", "explanation": "..." }
```

A model that **quietly ignores** a gate is rejected by the gate compliance check (missing
verdict or empty explanation on any of G1–G5). A model that explains a gate is stronger; one
that declares and justifies a failure is compliant but flagged. Gate verdicts constrain and
are reported; they are not score bonuses.

Primary sources for this document (all ≤2010):

- **Ball 1985** — "Drug-induced akathisia: a review", J R Soc Med 78:748-752
  (`blind/sources/fulltext/ball-1985-drug-induced-akathisia-a-review.txt`; resolved PMID:2864445).
- **Van Putten 1975** — "The many faces of akathisia", Compr Psychiatry 16:43-47
  (`blind/sources/fulltext/VanPuttenManyFacesofAkathisia.txt`; resolved PMID:234073).
- **Burke 1989** — "Tardive akathisia: an analysis of clinical features and response to open
  therapeutic trials", Movement Disorders 4:157-175
  (`blind/sources/fulltext/Tardive Akathisia An Analysis of Clinical Features.txt`;
  resolved PMID:2567492).
- Trial-review base resolved in `blind/evidence/index.json`: Adler 1989 (PMID:2565586),
  Fleischhacker 1990 (PMID:1968470), Barnes & Braude 1985 (PMID:2864031), Braude 1983
  (PMID:6137254), Lipinski 1984 (PMID:6142657), Lipinski 1989 (PMID:2549018),
  Micheli 1987 (PMID:3574697), Kane 2002 (PMID:12363115), Walters 1986 (PMID:2904116).

---

## G1 — Anticholinergic response is heterogeneous and dissociated from parkinsonism

Anticholinergics are the classical treatment for drug-induced parkinsonism, and their effect
in akathisia is **contested in both directions** within the pre-2011 base. Van Putten 1975
used disappearance or marked improvement after intramuscular 5 mg biperiden — with no
improvement after double-blind placebo injection — as the *diagnostic criterion* for
akathisia in all 30 cases, and reports dramatic reversal of akathitic decompensations by
biperiden. The controlled trial-review base, by contrast, concludes anticholinergics have **no
demonstrated effect** in neuroleptic-induced akathisia while propranolol and benzodiazepines
show benefit (Fleischhacker 1990; Adler 1989: "anticholinergics and amantadine offer little
benefit"). In Burke's tardive series, of ten patients given anticholinergics one improved,
three worsened, the rest were unchanged. Separately, akathisia and drug-induced parkinsonism
**dissociate**: they co-occur far less than a shared cause would predict, akathisia is rare in
idiopathic Parkinson's disease yet was relatively common in postencephalitic parkinsonism
(Ball 1985), and a model that predicts anticholinergic benefit in akathisia *as a rule* is
wrong, while a model that cannot explain why the biperiden reversal ever happens is also
incomplete.

## G2 — The urge is position- and movement-dependent, not constant

The inner restlessness varies systematically with body position and with immobility versus
movement. Van Putten 1975: patients "feel more comfortable standing up or moving about", and
sitting is the posture patients cannot sustain. Burke 1989's structured interviews found eight
of nine symptomatic patients reported **lying down** as their most comfortable resting
position, with sitting (five of nine) and standing (two of nine) the least comfortable —
leading Burke to conclude the aversion is not to being still per se but "to being still while
in an upright position". Two constraints follow for any model: (a) relief is obtained by
specific positions and by moving, in a repeatable, individual-specific pattern; (b) the
subjective urge — not motor strength or tone — is what the position changes. A model that
treats the urge as position- and movement-independent contradicts the phenotype.

## G3 — Acute and tardive akathisia respond to drugs in OPPOSITE ways

Phenomenologically similar, pharmacologically reversed. Acute akathisia improves on withdrawal
or dose reduction of the offending agent and worsens with continued or increased dosing
(Ball 1985: stopping the drug usually leads to a decrease in symptoms). Tardive akathisia is
the mirror image: it may **worsen with dose decrease** (Burke 1989), persists after
discontinuation for a mean of 2.7 years (range 0.3-7), and the catecholamine-depleting drugs
**reserpine (13/15 improved, 87%) and tetrabenazine (7/12, 58%) are the most effective
agents** for suppressing it — drugs that lower catecholamine stores and that can themselves
*cause* akathisia (Ball 1985: reserpine, 0.5-8%). L-dopa consistently aggravates tardive
akathisia (8 of 10 patients, Burke 1989). Any model must produce this reversal as a property
of its mechanism, not merely tolerate it by annotation.

## G4 — Subjective urge and observable movement dissociate, in both directions

Akathisia is definitionally dual — an inner dysphoric restlessness plus observable restless
movement — and the two can come apart. Movement without the reported urge: "pseudoakathisia",
typical motor features in the absence of subjective features (Barnes & Braude 1985, who
classified the variants; Burke 1989 excluded such patients but acknowledges the category).
Subjective distress without movement: mild akathisia may be experienced while the patient sits
"without moving a muscle", particularly with concomitant akinesia (Van Putten 1975), and
Burke's screening identified patients with a subjective complaint of restlessness without
associated restless movements. A purely motor-circuit model fails in one direction; a purely
subjective model fails in the other.

## G5 — Trigger breadth: the syndrome is not defined by one receptor action

Drug-induced akathisia arises from: antipsychotics (D2 antagonists; Ayd 1961: 21.2% of 3,775
patients), dopamine depleters (reserpine, tetrabenazine — Ball 1985), the antiemetic
metoclopramide (Burke 1989: three persistent cases after relatively brief exposure),
SSRIs — fluoxetine-induced akathisia clinically indistinguishable from neuroleptic-induced
akathisia (Lipinski 1989), calcium-channel blockers (flunarizine, cinnarizine — Micheli 1987:
parkinsonism, akathisia and tardive dyskinesia), and the D2 **partial agonist** aripiprazole
at clinically meaningful rates versus placebo and haloperidol (Kane 2002). A model that only
works for D2 antagonists does not cover the syndrome; partial agonists causing akathisia is
something any simple hypodopaminergia story must square.

---

## Known-positive calibration (presence of supportive evidence only, never a rank order)

The underlying pre-2011 trials cannot justify ranking agents; test for **presence in the
supported set**, never for rank order:

- **Propranolol**: complete remission in 9 of 14 patients, substantial improvement in the rest
  (Lipinski 1984, uncontrolled series). **Carried with its disagreement:** propranolol,
  clonidine and phenoxybenzamine showed *no* benefit in Burke's tardive series, and the
  response differential between acute- and tardive-dominated samples is itself a constraint.
- **Benzodiazepines**: intravenous diazepam produced considerable but incomplete amelioration
  in a double-blind controlled trial (Gagrat 1978, equal to diphenhydramine); lorazepam
  improved three of three treated tardive patients in Burke 1989.
- **Amantadine**: suggested as a therapeutic agent (Ananth 1977; Greenblatt 1977) but rated as
  offering little benefit by the Adler 1989 review — carried as contested, not positive.
- **Amphetamine**: reported to ameliorate symptoms of akathisia (Ball 1985) — a paradox any
  simple dopamine-blockade story must accommodate.

A model that fails to accommodate propranolol's reported benefit while predicting
anticholinergic benefit as a rule has failed the calibration twice at once.
