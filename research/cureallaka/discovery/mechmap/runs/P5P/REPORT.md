# P5p — validation layer build (BUILD artefacts)

What was built. `engine/val1/` implements `registry/validation-v1.json` on engine v8, which is left unchanged: roles and extended starts, a witness-reachability statistic, the nulls N1 to N3, gates G1 to G11, the shortlist, the time slice, the V-A frame and sampler, the stop line, and `run.py` and `report.py` with `--check`.
On every SYNTHETIC world (cycles, the hop cap, the context rule, a state rule, several lanes) the statistic equals engine v8's full enumeration. On real data only inputs, coverage, sizes and timings exist: nothing in this directory is a result.
ChEMBL records no longer carry ChEBI ids, so ChEBI entries come from an OLS4 search confirmed by InChIKey (Brief correction C2).

What coverage means for the registered run. Iloperidone, clonazepam, propoxyphene, pyridoxine and gabapentin enacarbil have no usable statement as subject. Calibration lists the TREAT drugs among them as NO_START, and E_neg rests on the other cause-side controls.
After precedence, diphenhydramine is the only anticholinergic CONTROL_TREAT drug, and it reaches no construct in any state. G1 can therefore only be UNASSESSABLE as the pool stands. Midazolam, valproate and xanomeline also reach no construct.
Few CAUSE drugs reach a construct in LATE_WITHDRAWAL, so G3's drug-absent side rests mostly on EARLY_WITHDRAWAL. A held-out STATE_CHANGE fact never has a start, and it stays in the slice metric's denominator.

Whether the proposed counts fit. Both counts follow the file's rule from `timings.json`. n_N1 lands above the file's minimum and n_N2 at its cap.
The times were measured with worker processes on this machine and include the exemplars. A rewired network may cost more or less than the real graph, so P5o should time its first networks before trusting the budget.

Interpretations that could change a result.
- The lasting-adaptation starts are never counted (I9-6).
- Breadth across trigger classes counts only when different drugs witness the classes (I9-9).
- CALCIUM_CHANNEL_BLOCKER and OTHER classes hold only while the drug is present (I9-4).
- Lurasidone, asenapine and flunarizine each form their own OTHER class, as the file says, which can widen G5 breadth.
- Precedence drops every class role that disagrees with a drug's own fact, among them clozapine's and ziprasidone's anticholinergic one (I9-3).
- A witness search that passes the step bound never counts (I9-20; its count is in `candidates.json`).
- G1 reads "some construct" as a construct of the mapping set (I9-13).
- MIXED new drugs stay outside the slice share (I9-16).

<!-- BEGIN GENERATED (engine/val1/report.py) -->

Generated from runs/P5P/*.json by engine/val1/report.py. BUILD artefacts only: no vector value, gate verdict, null value, percentile or shortlist on real data.

### Roles

| role\|start status | drugs |
|---|---|
| CAUSE\|ADDED_START | 4 |
| CAUSE\|START | 11 |
| CONTROL_CAUSE\|ADDED_START | 1 |
| CONTROL_CAUSE\|NO_START | 1 |
| CONTROL_CAUSE\|START | 2 |
| CONTROL_TREAT\|ADDED_START | 6 |
| CONTROL_TREAT\|NO_START | 1 |
| TREAT\|ADDED_START | 10 |
| TREAT\|NO_START | 4 |
| TREAT\|START | 1 |

UNRESOLVED: 0; MIXED_EVIDENCE: chembl:CHEMBL1185, chembl:CHEMBL452, chembl:CHEMBL516; class roles outranked: chembl:CHEMBL267777, chembl:CHEMBL42, chembl:CHEMBL621, chembl:CHEMBL708, chembl:CHEMBL71

| class | members |
|---|---|
| CHEBI:48561 | 12 |
| CHEBI:48873 | 3 |
| CHEBI:50949 | 2 |

| state\|trigger class | CAUSE drugs |
|---|---|
| ACUTE\|D2_BLOCKADE | 11 |
| ACUTE\|OTHER:CHEMBL1237021 | 1 |
| ACUTE\|OTHER:CHEMBL30008 | 1 |
| ACUTE\|OTHER:CHEMBL3187365 | 1 |
| ACUTE\|SSRI_SNRI | 1 |
| ADAPTED\|D2_BLOCKADE | 11 |
| ADAPTED\|OTHER:CHEMBL1237021 | 1 |
| ADAPTED\|OTHER:CHEMBL30008 | 1 |
| ADAPTED\|OTHER:CHEMBL3187365 | 1 |
| ADAPTED\|SSRI_SNRI | 1 |
| EARLY_WITHDRAWAL\|NONE | 4 |
| EARLY_WITHDRAWAL\|WITHDRAWAL_EMERGENT | 11 |
| LATE_WITHDRAWAL\|NONE | 4 |
| LATE_WITHDRAWAL\|WITHDRAWAL_EMERGENT | 11 |

### Starts

total 168, added 76

### Candidates by kind

| kind | candidates |
|---|---|
| CHEBI | 2 |
| FAMILY | 31 |
| GO | 1 |
| PROTEIN | 160 |
| VAR | 39 |

total 233; unverified (node, end, sign) triples 314

### N3 counts

| status | candidates |
|---|---|
| NO_LABEL | 2 |
| OK | 231 |

### Coverage by role and state

| role\|state\|status | drugs |
|---|---|
| CAUSE\|ACUTE\|NONE | 3 |
| CAUSE\|ACUTE\|REACHES_SOME_CONSTRUCT | 12 |
| CAUSE\|ADAPTED\|NONE | 5 |
| CAUSE\|ADAPTED\|REACHES_SOME_CONSTRUCT | 10 |
| CAUSE\|EARLY_WITHDRAWAL\|NONE | 8 |
| CAUSE\|EARLY_WITHDRAWAL\|REACHES_SOME_CONSTRUCT | 7 |
| CAUSE\|LATE_WITHDRAWAL\|NONE | 13 |
| CAUSE\|LATE_WITHDRAWAL\|REACHES_SOME_CONSTRUCT | 2 |
| CONTROL_CAUSE\|ACUTE\|NONE | 1 |
| CONTROL_CAUSE\|ACUTE\|NO_START | 1 |
| CONTROL_CAUSE\|ACUTE\|REACHES_SOME_CONSTRUCT | 2 |
| CONTROL_CAUSE\|ADAPTED\|NONE | 1 |
| CONTROL_CAUSE\|ADAPTED\|NO_START | 1 |
| CONTROL_CAUSE\|ADAPTED\|REACHES_SOME_CONSTRUCT | 2 |
| CONTROL_CAUSE\|EARLY_WITHDRAWAL\|NONE | 2 |
| CONTROL_CAUSE\|EARLY_WITHDRAWAL\|NO_START | 1 |
| CONTROL_CAUSE\|EARLY_WITHDRAWAL\|REACHES_SOME_CONSTRUCT | 1 |
| CONTROL_CAUSE\|LATE_WITHDRAWAL\|NONE | 3 |
| CONTROL_CAUSE\|LATE_WITHDRAWAL\|NO_START | 1 |
| CONTROL_TREAT\|ACUTE\|NONE | 2 |
| CONTROL_TREAT\|ACUTE\|NO_START | 1 |
| CONTROL_TREAT\|ACUTE\|REACHES_SOME_CONSTRUCT | 4 |
| CONTROL_TREAT\|ADAPTED\|NONE | 2 |
| CONTROL_TREAT\|ADAPTED\|NO_START | 1 |
| CONTROL_TREAT\|ADAPTED\|REACHES_SOME_CONSTRUCT | 4 |
| CONTROL_TREAT\|EARLY_WITHDRAWAL\|NONE | 6 |
| CONTROL_TREAT\|EARLY_WITHDRAWAL\|NO_START | 1 |
| CONTROL_TREAT\|LATE_WITHDRAWAL\|NONE | 6 |
| CONTROL_TREAT\|LATE_WITHDRAWAL\|NO_START | 1 |
| TREAT\|ACUTE\|NONE | 1 |
| TREAT\|ACUTE\|NO_START | 4 |
| TREAT\|ACUTE\|REACHES_SOME_CONSTRUCT | 10 |
| TREAT\|ADAPTED\|NONE | 2 |
| TREAT\|ADAPTED\|NO_START | 4 |
| TREAT\|ADAPTED\|REACHES_SOME_CONSTRUCT | 9 |
| TREAT\|EARLY_WITHDRAWAL\|NONE | 10 |
| TREAT\|EARLY_WITHDRAWAL\|NO_START | 4 |
| TREAT\|EARLY_WITHDRAWAL\|REACHES_SOME_CONSTRUCT | 1 |
| TREAT\|LATE_WITHDRAWAL\|NONE | 11 |
| TREAT\|LATE_WITHDRAWAL\|NO_START | 4 |

### Time slices

| cutoff | records kept | undated | after cutoff | held-out start steps kept | usable | held-out units |
|---|---|---|---|---|---|---|
| 2006-01-01 | 21226 | 0 | 134005 | 82 | 726 | 33 |
| 2011-01-01 | 39175 | 0 | 116056 | 52 | 955 | 16 |
| 2016-01-01 | 68816 | 0 | 86415 | 2 | 1216 | 8 |

2006-01-01 held-out units by source|share|status: C_FACT|IN_SHARE|HAS_SUBJECT_STATEMENT 3; C_FACT|IN_SHARE|NOT_A_DRUG 3; C_FACT|IN_SHARE|NO_START 2; NEW_DRUG|IN_SHARE|HAS_SUBJECT_STATEMENT 3; NEW_DRUG|OUTSIDE_SHARE|HAS_SUBJECT_STATEMENT 11; NEW_DRUG|OUTSIDE_SHARE|NO_START 11
2011-01-01 held-out units by source|share|status: C_FACT|IN_SHARE|HAS_SUBJECT_STATEMENT 2; C_FACT|IN_SHARE|NOT_A_DRUG 3; C_FACT|IN_SHARE|NO_START 1; NEW_DRUG|IN_SHARE|HAS_SUBJECT_STATEMENT 2; NEW_DRUG|OUTSIDE_SHARE|HAS_SUBJECT_STATEMENT 2; NEW_DRUG|OUTSIDE_SHARE|NO_START 6
2016-01-01 held-out units by source|share|status: C_FACT|IN_SHARE|NOT_A_DRUG 3; C_FACT|IN_SHARE|NO_START 1; NEW_DRUG|OUTSIDE_SHARE|HAS_SUBJECT_STATEMENT 1; NEW_DRUG|OUTSIDE_SHARE|NO_START 3

### V-A frame (no sample drawn)

| route | statements |
|---|---|
| R1-ChEMBL | 56 |
| R1-SIGNOR | 4 |
| R1-UniProt-CA | 1 |
| R2 | 472 |
| R3 | 319 |

total 852

### Timings (median of 3, seconds) and PROPOSED counts

| measure | seconds |
|---|---|
| t_stat_real | 41.579 |
| t_stat_real_components_only | 38.389 |
| t_rewire_synth | 0.017 |
| t_permutation | 0.0335 |
| t_stat_slice 2006-01-01 | 0.046 |
| t_stat_slice 2011-01-01 | 0.365 |
| t_stat_slice 2016-01-01 | 2.136 |

t_network 41.596 s; n_N1 by the rule 519 -> 519 (PROPOSED); n_N2 1000 (PROPOSED)

### Self-tests

| self-test | status | checks |
|---|---|---|
| v8 | PASS | 131 |
| val1 | PASS | 225 |

### Interpretations

| id | where | reading |
|---|---|---|
| I9-1 | roles | a ChEBI class stands only for start drugs (pass-2 start drugs and ADDED_START role drugs); it adds no start |
| I9-2 | roles | class membership from the drug's own has_role targets and is_a ancestors; roles inherited through is_a ancestors are not read |
| I9-3 | roles | precedence applied to every class role: a drug-level role outranks any class role it does not also hold |
| I9-4 | trigger classes | CALCIUM_CHANNEL_BLOCKER and OTHER:<id> only in ACUTE and ADAPTED (drug present) |
| I9-5 | trigger classes | a CAUSE start in a state with no class carries NONE: it counts in E_cause and adds no class |
| I9-6 | starts | the lasting-adaptation starts are UNLABELLED (never counted); their WITHDRAWAL_EMERGENT class is listed only |
| I9-7 | starts | added starts: Q1 ACUTE and Q2 ADAPTED, EARLY and LATE_WITHDRAWAL; basis every usable R1-ChEMBL statement from the drug and GtoPdb rows at DRD2 or ADORA2A; no lasting-adaptation start added |
| I9-8 | trigger classes | SSRI_SNRI's mechanism: a usable R1-ChEMBL INHIBITS or INHIBITS_TRANSPORT statement on SLC6A4 or SLC6A2 |
| I9-9 | shortlist, G5 | two trigger classes count only when witnessed by two distinct drugs |
| I9-10 | N1 | the relation sign class is the statements' sign field, joined when parallel statements differ; source level is the node's own level |
| I9-11 | N2 | a drug with no L1 target is in its own bin 0 |
| I9-12 | N3 | a candidate's study volume is log10(count + 1); the window widens to the kind's full range at most |
| I9-13 | G1 | 'some construct' read as a construct of the mapping set |
| I9-14 | G4 | node sets exclude the starts and the constructs; one shortest exemplar per CAUSE drug |
| I9-15 | G6 | PASS needs one exemplar with a stated onset and every stated onset at WEEKS or faster; FAIL when every exemplar has a MONTHS_PLUS onset |
| I9-16 | time slice | a MIXED new drug is reported apart and is outside the share; an ELEVATED one has sign +1 |
| I9-17 | time slice | in a slice only facts IN_SLICE there seed a role; a held-out or EXCLUDED_PRIOR_MENTION drug takes no class role there |
| I9-18 | statistic | an exemplar is a shortest witness (fewest hops); among equal-hop paths the one the backward search reaches first |
| I9-19 | timings | t_stat_real includes the exemplars; the components-only time is recorded beside it |
| I9-20 | statistic | a node whose witness search passes engine v6's step bound is UNVERIFIED and never counts |
| I9-21 | N3 | a candidate with no store entity record is named by the gene symbol runs/P5Q/expression.json registers |

<!-- END GENERATED -->
