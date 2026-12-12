# Test answer fixture (G0 selftest, offline)

RECORD 1
FROM: DRD2
FROM_KIND: PROTEIN
RELATION: ANTAGONIZES
TO: akathisia
TO_KIND: AKATHISIA
CLAIM: Blockade of DRD2 worsened drug-induced akathisia in a dose-dependent way.
POLARITY: SUPPORTS
FORM: ACUTE
STAGE: INDUCTION
SCOPE: AKATHISIA
SPECIES: HUMAN
REF: Snyder | 2019 | Lancet Neurology | D2 blockade and [1] akathisia
QUOTE: "Blockade of DRD2 worsened drug-induced akathisia in a dose-dependent way."

RECORD 2
FROM: putamen
FROM_KIND: REGION
RELATION: CO_OCCURS_WITH
TO: akathisia
TO_KIND: AKATHISIA
CLAIM: Putaminal iron deposition was associated with chronic akathisia ratings [2, 3].
POLARITY: SUPPORTS
FORM: CHRONIC_UNSPECIFIED
STAGE: MAINTENANCE
SCOPE: AKATHISIA
SPECIES: HUMAN
REF: Hauser | 2021 | Movement Disorders | Putaminal iron and persistent akathisia
QUOTE: "Putaminal iron deposition was associated with chronic akathisia ratings."

RECORD 3
FROM: GABA
FROM_KIND: COMPOUND
RELATION: MODULATES_NEGATIVELY
TO: inner restlessness
TO_KIND: SYMPTOM
CLAIM: No significant difference was found between the GABA agonist and placebo.
POLARITY: NULL_RESULT
FORM: TARDIVE
STAGE: MAINTENANCE
SCOPE: AKATHISIA
SPECIES: ANIMAL
REF: Waddington | 2018 | Psychopharmacology | GABAergic modulation of oral dyskinesia
QUOTE: "No significant difference was found between the GABA agonist and placebo."

RECORD 4
FROM: DRD1
FROM_KIND: PROTEIN
RELATION: MODULATES_POSITIVELY
TO: akathisia
TO_KIND: AKATHISIA
CLAIM: DRD1 stimulation increased locomotor response.
POLARITY: SUPPORTS
FORM: ACUTE
STAGE: INDUCTION
SCOPE: AKATHISIA
SPECIES: HUMAN
REF: Miller | 2020 | Biological Psychiatry | DRD1 stimulation and restlessness
(QUOTE omitted on purpose)

RECORD 5
FROM: DRD3
FROM_KIND: PROTEIN
RELATION: BINDS
TO: akathisia
TO_KIND: AKATHISIA
CLAIM: DRD3 binding was reduced.
POLARITY: MAYBE
FORM: ACUTE
STAGE: QUANTUM
SCOPE: AKATHISIA
SPECIES: HUMAN
REF: Chen | 2017 | Brain | DRD3 binding in tardive dyskinesia
QUOTE: "DRD3 binding was reduced."

GAPS:
no fixture record exists for
pupillometry
petrosal vein sampling