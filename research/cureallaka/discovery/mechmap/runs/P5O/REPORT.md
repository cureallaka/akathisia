# P5o — the registered validation run (REGISTERED)

<!-- BEGIN GENERATED (engine/val1/report.py registered) -->

Generated from runs/P5O/*.json by engine/val1/report.py registered. REGISTERED (REGISTRATION-P5O.json).

### V-A by route and the floors

| route | n | judged or checked | CLEARED or MATCH | REJECTED or MISMATCH | INSUFFICIENT | ABSTAINED | not judged or not checked | precision | Wilson 95% | label | floor | verdict | consequence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1-ChEMBL | 56 | 56 | 56 | 0 | - | - | 0 | 1.0000 | [0.935806, 1.0] | PRECISION_ESTIMATE | 0.9 | AT_OR_ABOVE_FLOOR | KEPT |
| R1-SIGNOR | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 1.0000 | [0.510109, 1.0] | RE_CLEARANCE_RATE | 0.9 | AT_OR_ABOVE_FLOOR | KEPT |
| R1-UniProt-CA | 1 | 1 | 1 | 0 | - | - | 0 | 1.0000 | [0.206549, 1.0] | PRECISION_ESTIMATE | 0.9 | AT_OR_ABOVE_FLOOR | KEPT |
| R2 | 60 | 60 | 57 | 2 | 1 | 0 | 0 | 0.9500 | [0.862995, 0.98285] | RE_CLEARANCE_RATE | 0.7 | AT_OR_ABOVE_FLOOR | KEPT |
| R3 | 60 | 60 | 51 | 3 | 6 | 0 | 0 | 0.8500 | [0.738854, 0.919026] | RE_CLEARANCE_RATE | 0.8 | AT_OR_ABOVE_FLOOR | KEPT |

panel rows 124; rows with a content-filtered seat 22; panel run status COMPLETE

Traversed pool: dropped routes none; kept R1-ChEMBL, R1-SIGNOR, R1-UniProt-CA, R2, R3; frame statements dropped 0

### V-B on the traversed pool

found 5 of 10; partial 1; missing ['VB2', 'VB5', 'VB7', 'VB8']; pass False; statements traversed 1942

### Registered run: full pool

| candidate kind | candidates |
|---|---|
| CHEBI | 2 |
| FAMILY | 31 |
| GO | 1 |
| PROTEIN | 160 |
| VAR | 39 |

N1 networks used 519 of 519 (COMPLETE); N2 permutations 1000; UNVERIFIED triples: real graph 314, all N1 networks 89261

Null standing of E_cause in aggregate (counts of candidates per mapping set):

| mapping set | E_cause_both_nulls | E_cause_gt_0 | E_cause_p_N1_le_0.05 | E_cause_p_N2_le_0.05 | N3_NO_LABEL | N3_OK | N3_p_le_0.05 | candidates | two_counted_classes |
|---|---|---|---|---|---|---|---|---|---|
| ALL_M1 | 6 | 189 | 28 | 22 | 2 | 231 | 4 | 233 | 56 |
| objective:M2 | 1 | 110 | 11 | 1 | 2 | 231 | 5 | 233 | 7 |
| objective:M3 | 101 | 206 | 176 | 103 | 2 | 231 | 1 | 233 | 173 |
| relief:M2 | 6 | 189 | 28 | 22 | 2 | 231 | 4 | 233 | 56 |
| relief:M3 | 6 | 189 | 28 | 22 | 2 | 231 | 4 | 233 | 56 |
| relief:M4 | 6 | 189 | 28 | 22 | 2 | 231 | 4 | 233 | 56 |
| subjective:M2 | 6 | 189 | 28 | 22 | 2 | 231 | 4 | 233 | 56 |
| subjective:M3 | 6 | 189 | 28 | 22 | 2 | 231 | 4 | 233 | 56 |

Shortlist (bridge-stable, alphabetical): NO_CANDIDATE

Bridge-dependent: none

Failure reasons by criterion (candidates per mapping set):

| mapping set | E_NEG | GATE_G3 | GATE_G4 | GATE_G5 | N1 | N2 | TRIGGER_CLASSES |
|---|---|---|---|---|---|---|---|
| ALL_M1 | 168 | 0 | 3 | 133 | 205 | 211 | 177 |
| objective:M2 | 91 | 0 | 0 | 103 | 222 | 232 | 226 |
| objective:M3 | 185 | 3 | 10 | 33 | 57 | 130 | 60 |
| relief:M2 | 168 | 0 | 3 | 133 | 205 | 211 | 177 |
| relief:M3 | 168 | 0 | 3 | 133 | 205 | 211 | 177 |
| relief:M4 | 168 | 0 | 3 | 133 | 205 | 211 | 177 |
| subjective:M2 | 168 | 0 | 0 | 133 | 205 | 211 | 177 |
| subjective:M3 | 168 | 0 | 0 | 133 | 205 | 211 | 177 |

Gates by verdict (candidate x mapping set):

| gate | ABSENT | FAIL | LISTED | PASS | PRESENT | UNASSESSABLE |
|---|---|---|---|---|---|---|
| G1 | 0 | 0 | 0 | 0 | 0 | 1864 |
| G2 | 0 | 0 | 0 | 0 | 0 | 1864 |
| G3 | 0 | 3 | 0 | 516 | 0 | 1345 |
| G4 | 0 | 22 | 0 | 444 | 0 | 1398 |
| G5 | 0 | 934 | 0 | 516 | 0 | 414 |
| G6 | 0 | 0 | 0 | 0 | 0 | 1864 |
| G7 | 0 | 0 | 1864 | 0 | 0 | 0 |
| G8 | 1648 | 0 | 0 | 0 | 216 | 0 |
| G9 | 0 | 0 | 0 | 0 | 0 | 1864 |
| G10 | 0 | 0 | 0 | 1864 | 0 | 0 |
| G11 | 0 | 0 | 0 | 0 | 0 | 1864 |

Calibration (TREAT drugs per mapping set):

| mapping set | NOT_REACHED | NO_START | REACHED |
|---|---|---|---|
| ALL_M1 | 7 | 4 | 4 |
| objective:M2 | 8 | 4 | 3 |
| objective:M3 | 8 | 4 | 3 |
| relief:M2 | 7 | 4 | 4 |
| relief:M3 | 7 | 4 | 4 |
| relief:M4 | 7 | 4 | 4 |
| subjective:M2 | 7 | 4 | 4 |
| subjective:M3 | 7 | 4 | 4 |

Controls (candidates per mapping set):

| mapping set | E_neg > 0 | treat_control > 0 |
|---|---|---|
| ALL_M1 | 168 | 0 |
| objective:M2 | 91 | 0 |
| objective:M3 | 185 | 0 |
| relief:M2 | 168 | 0 |
| relief:M3 | 168 | 0 |
| relief:M4 | 168 | 0 |
| subjective:M2 | 168 | 0 |
| subjective:M3 | 168 | 0 |

### Stop line (SPEC §8 V-F)

| criterion | evaluation |
|---|---|
| 1_vb_fails | HOLDS |
| 2_no_bridge_stable_null_clearing_two_class_candidate | NOT_HELD |
| 3_every_null_clearing_candidate_fails_a_gate | NOT_HELD |

Decision: STOP

Time slice beside the decision (corroborating only, never its reason):

| cutoff | kind | held-out units reached | in share | share | N1 networks | N1 p_upper | N2 permutations | N2 p_upper | slice shortlist |
|---|---|---|---|---|---|---|---|---|---|
| 2006-01-01 | sensitivity | 0 | 11 | 0.0000 | 519 | 1.0000 | 1000 | 1.0000 | NO_CANDIDATE |
| 2011-01-01 | primary | 0 | 8 | 0.0000 | 519 | 1.0000 | 1000 | 1.0000 | NO_CANDIDATE |
| 2016-01-01 | sensitivity | 0 | 4 | 0.0000 | 519 | 1.0000 | 1000 | 1.0000 | NO_CANDIDATE |

### Registered run: slice-2006

| candidate kind | candidates |
|---|---|
| CHEBI | 1 |
| FAMILY | 7 |
| PROTEIN | 5 |
| VAR | 7 |

N1 networks used 519 of 519 (COMPLETE); N2 permutations 1000; UNVERIFIED triples: real graph 0, all N1 networks 0

Null standing of E_cause in aggregate (counts of candidates per mapping set):

| mapping set | E_cause_both_nulls | E_cause_gt_0 | E_cause_p_N1_le_0.05 | E_cause_p_N2_le_0.05 | candidates | two_counted_classes |
|---|---|---|---|---|---|---|
| ALL_M1 | 0 | 18 | 0 | 0 | 20 | 0 |
| objective:M2 | 0 | 0 | 0 | 0 | 20 | 0 |
| objective:M3 | 0 | 0 | 0 | 0 | 20 | 0 |
| relief:M2 | 0 | 18 | 0 | 0 | 20 | 0 |
| relief:M3 | 0 | 18 | 0 | 0 | 20 | 0 |
| relief:M4 | 0 | 18 | 0 | 0 | 20 | 0 |
| subjective:M2 | 0 | 18 | 0 | 0 | 20 | 0 |
| subjective:M3 | 0 | 18 | 0 | 0 | 20 | 0 |

Shortlist (bridge-stable, alphabetical): NO_CANDIDATE

Bridge-dependent: none

Failure reasons by criterion (candidates per mapping set):

| mapping set | E_NEG | GATE_G5 | N1 | N2 | TRIGGER_CLASSES |
|---|---|---|---|---|---|
| ALL_M1 | 17 | 18 | 20 | 20 | 20 |
| objective:M2 | 0 | 0 | 20 | 20 | 20 |
| objective:M3 | 0 | 0 | 20 | 20 | 20 |
| relief:M2 | 17 | 18 | 20 | 20 | 20 |
| relief:M3 | 17 | 18 | 20 | 20 | 20 |
| relief:M4 | 17 | 18 | 20 | 20 | 20 |
| subjective:M2 | 17 | 18 | 20 | 20 | 20 |
| subjective:M3 | 17 | 18 | 20 | 20 | 20 |

Gates by verdict (candidate x mapping set):

| gate | FAIL | LISTED | PASS | UNASSESSABLE |
|---|---|---|---|---|
| G1 | 0 | 0 | 0 | 160 |
| G2 | 0 | 0 | 0 | 160 |
| G3 | 0 | 0 | 0 | 160 |
| G4 | 0 | 0 | 0 | 160 |
| G5 | 108 | 0 | 0 | 52 |
| G6 | 0 | 0 | 0 | 160 |
| G7 | 0 | 160 | 0 | 0 |
| G8 | 0 | 0 | 0 | 160 |
| G9 | 0 | 0 | 0 | 160 |
| G10 | 0 | 0 | 160 | 0 |
| G11 | 0 | 0 | 0 | 160 |

Calibration (TREAT drugs per mapping set):

| mapping set | NOT_REACHED | NO_START | REACHED |
|---|---|---|---|
| ALL_M1 | 7 | 3 | 2 |
| objective:M2 | 9 | 3 | 0 |
| objective:M3 | 9 | 3 | 0 |
| relief:M2 | 7 | 3 | 2 |
| relief:M3 | 7 | 3 | 2 |
| relief:M4 | 7 | 3 | 2 |
| subjective:M2 | 7 | 3 | 2 |
| subjective:M3 | 7 | 3 | 2 |

Controls (candidates per mapping set):

| mapping set | E_neg > 0 | treat_control > 0 |
|---|---|---|
| ALL_M1 | 17 | 0 |
| objective:M2 | 0 | 0 |
| objective:M3 | 0 | 0 |
| relief:M2 | 17 | 0 |
| relief:M3 | 17 | 0 |
| relief:M4 | 17 | 0 |
| subjective:M2 | 17 | 0 |
| subjective:M3 | 17 | 0 |

### Registered run: slice-2011

| candidate kind | candidates |
|---|---|
| CHEBI | 2 |
| FAMILY | 13 |
| PROTEIN | 14 |
| VAR | 9 |

N1 networks used 519 of 519 (COMPLETE); N2 permutations 1000; UNVERIFIED triples: real graph 0, all N1 networks 0

Null standing of E_cause in aggregate (counts of candidates per mapping set):

| mapping set | E_cause_both_nulls | E_cause_gt_0 | E_cause_p_N1_le_0.05 | E_cause_p_N2_le_0.05 | candidates | two_counted_classes |
|---|---|---|---|---|---|---|
| ALL_M1 | 0 | 35 | 0 | 0 | 38 | 0 |
| objective:M2 | 0 | 0 | 0 | 0 | 38 | 0 |
| objective:M3 | 0 | 0 | 0 | 0 | 38 | 0 |
| relief:M2 | 0 | 35 | 0 | 0 | 38 | 0 |
| relief:M3 | 0 | 35 | 0 | 0 | 38 | 0 |
| relief:M4 | 0 | 35 | 0 | 0 | 38 | 0 |
| subjective:M2 | 0 | 35 | 0 | 0 | 38 | 0 |
| subjective:M3 | 0 | 35 | 0 | 0 | 38 | 0 |

Shortlist (bridge-stable, alphabetical): NO_CANDIDATE

Bridge-dependent: none

Failure reasons by criterion (candidates per mapping set):

| mapping set | E_NEG | GATE_G5 | N1 | N2 | TRIGGER_CLASSES |
|---|---|---|---|---|---|
| ALL_M1 | 35 | 35 | 38 | 38 | 38 |
| objective:M2 | 0 | 0 | 38 | 38 | 38 |
| objective:M3 | 0 | 0 | 38 | 38 | 38 |
| relief:M2 | 35 | 35 | 38 | 38 | 38 |
| relief:M3 | 35 | 35 | 38 | 38 | 38 |
| relief:M4 | 35 | 35 | 38 | 38 | 38 |
| subjective:M2 | 35 | 35 | 38 | 38 | 38 |
| subjective:M3 | 35 | 35 | 38 | 38 | 38 |

Gates by verdict (candidate x mapping set):

| gate | FAIL | LISTED | PASS | UNASSESSABLE |
|---|---|---|---|---|
| G1 | 0 | 0 | 0 | 304 |
| G2 | 0 | 0 | 0 | 304 |
| G3 | 0 | 0 | 0 | 304 |
| G4 | 0 | 0 | 0 | 304 |
| G5 | 210 | 0 | 0 | 94 |
| G6 | 0 | 0 | 0 | 304 |
| G7 | 0 | 304 | 0 | 0 |
| G8 | 0 | 0 | 0 | 304 |
| G9 | 0 | 0 | 0 | 304 |
| G10 | 0 | 0 | 304 | 0 |
| G11 | 0 | 0 | 0 | 304 |

Calibration (TREAT drugs per mapping set):

| mapping set | NOT_REACHED | NO_START | REACHED |
|---|---|---|---|
| ALL_M1 | 6 | 3 | 3 |
| objective:M2 | 9 | 3 | 0 |
| objective:M3 | 9 | 3 | 0 |
| relief:M2 | 6 | 3 | 3 |
| relief:M3 | 6 | 3 | 3 |
| relief:M4 | 6 | 3 | 3 |
| subjective:M2 | 6 | 3 | 3 |
| subjective:M3 | 6 | 3 | 3 |

Controls (candidates per mapping set):

| mapping set | E_neg > 0 | treat_control > 0 |
|---|---|---|
| ALL_M1 | 35 | 0 |
| objective:M2 | 0 | 0 |
| objective:M3 | 0 | 0 |
| relief:M2 | 35 | 0 |
| relief:M3 | 35 | 0 |
| relief:M4 | 35 | 0 |
| subjective:M2 | 35 | 0 |
| subjective:M3 | 35 | 0 |

### Registered run: slice-2016

| candidate kind | candidates |
|---|---|
| CHEBI | 2 |
| FAMILY | 16 |
| PROTEIN | 36 |
| VAR | 23 |

N1 networks used 519 of 519 (COMPLETE); N2 permutations 1000; UNVERIFIED triples: real graph 0, all N1 networks 0

Null standing of E_cause in aggregate (counts of candidates per mapping set):

| mapping set | E_cause_both_nulls | E_cause_gt_0 | E_cause_p_N1_le_0.05 | E_cause_p_N2_le_0.05 | candidates | two_counted_classes |
|---|---|---|---|---|---|---|
| ALL_M1 | 1 | 68 | 7 | 1 | 77 | 21 |
| objective:M2 | 0 | 0 | 0 | 0 | 77 | 0 |
| objective:M3 | 1 | 65 | 21 | 1 | 77 | 48 |
| relief:M2 | 1 | 68 | 7 | 1 | 77 | 21 |
| relief:M3 | 1 | 68 | 7 | 1 | 77 | 21 |
| relief:M4 | 1 | 68 | 7 | 1 | 77 | 21 |
| subjective:M2 | 1 | 68 | 7 | 1 | 77 | 21 |
| subjective:M3 | 1 | 68 | 7 | 1 | 77 | 21 |

Shortlist (bridge-stable, alphabetical): NO_CANDIDATE

Bridge-dependent: none

Failure reasons by criterion (candidates per mapping set):

| mapping set | E_NEG | GATE_G3 | GATE_G5 | N1 | N2 | TRIGGER_CLASSES |
|---|---|---|---|---|---|---|
| ALL_M1 | 57 | 11 | 47 | 70 | 76 | 56 |
| objective:M2 | 0 | 0 | 0 | 77 | 77 | 77 |
| objective:M3 | 53 | 0 | 17 | 56 | 76 | 29 |
| relief:M2 | 57 | 11 | 47 | 70 | 76 | 56 |
| relief:M3 | 57 | 11 | 47 | 70 | 76 | 56 |
| relief:M4 | 57 | 11 | 47 | 70 | 76 | 56 |
| subjective:M2 | 57 | 11 | 47 | 70 | 76 | 56 |
| subjective:M3 | 57 | 11 | 47 | 70 | 76 | 56 |

Gates by verdict (candidate x mapping set):

| gate | FAIL | LISTED | PASS | UNASSESSABLE |
|---|---|---|---|---|
| G1 | 0 | 0 | 0 | 616 |
| G2 | 0 | 0 | 0 | 616 |
| G3 | 66 | 0 | 174 | 376 |
| G4 | 0 | 0 | 0 | 616 |
| G5 | 299 | 0 | 174 | 143 |
| G6 | 0 | 0 | 0 | 616 |
| G7 | 0 | 616 | 0 | 0 |
| G8 | 0 | 0 | 0 | 616 |
| G9 | 0 | 0 | 0 | 616 |
| G10 | 0 | 0 | 616 | 0 |
| G11 | 0 | 0 | 0 | 616 |

Calibration (TREAT drugs per mapping set):

| mapping set | NOT_REACHED | NO_START | REACHED |
|---|---|---|---|
| ALL_M1 | 6 | 3 | 4 |
| objective:M2 | 10 | 3 | 0 |
| objective:M3 | 8 | 3 | 2 |
| relief:M2 | 6 | 3 | 4 |
| relief:M3 | 6 | 3 | 4 |
| relief:M4 | 6 | 3 | 4 |
| subjective:M2 | 6 | 3 | 4 |
| subjective:M3 | 6 | 3 | 4 |

Controls (candidates per mapping set):

| mapping set | E_neg > 0 | treat_control > 0 |
|---|---|---|
| ALL_M1 | 57 | 0 |
| objective:M2 | 0 | 0 |
| objective:M3 | 53 | 0 |
| relief:M2 | 57 | 0 |
| relief:M3 | 57 | 0 |
| relief:M4 | 57 | 0 |
| subjective:M2 | 57 | 0 |
| subjective:M3 | 57 | 0 |

### Counts used, UNVERIFIED totals and wall times (run-log.json, a measurement)

| run | build | N1 used | N1 status | N1 wall s | wall s | UNVERIFIED real | UNVERIFIED networks |
|---|---|---|---|---|---|---|---|
| t4-full | full | 519 | COMPLETE | 46905.5 | 47019.2 | 314 | 89261 |
| t5-slices | slice-2006 | 519 | COMPLETE | 78.5 | 81.4 | 0 | 0 |
| t5-slices | slice-2011 | 519 | COMPLETE | 144.6 | 155.5 | 0 | 0 |
| t5-slices | slice-2016 | 519 | COMPLETE | 1009.8 | 1028.3 | 0 | 0 |

### Spend (seat prices, runs/P5O/ledger.json)

| phase | calls | USD |
|---|---|---|
| va | 284 | 1.5612 |

total 1.5612 of the 8 box

### Self-tests

| self-test | status | checks |
|---|---|---|
| v8 | PASS | 131 |
| val1 | PASS | 268 |

### Disclosures

- **shared trigger-class drugs**: D2_BLOCKADE and WITHDRAWAL_EMERGENT share their drugs; two classes reached only through them are weaker breadth than SPEC §13.2 intends (printed beside every G5 verdict)
- **OTHER classes**: an OTHER:<chembl id> class is reported and never counts toward G5 or the two-class criterion (validation-amendment-1.json other_classes)
- **engagement**: every start-to-target step is ENGAGEMENT_UNKNOWN: no occupancy value, dose class or unbound concentration exists (engagement-sources-v1.json OPEN); G9 is UNASSESSABLE for every candidate
- **G1**: UNASSESSABLE for every candidate: diphenhydramine, the only anticholinergic control after precedence, reaches no construct (review-p5p-2026-10-11.json P5P-D1)
- **G2**: UNASSESSABLE for every candidate: the feedback template FB1 stays OPEN (bridge-v1.json fb1_note)
- **G8**: reported as PRESENT, ABSENT or UNASSESSABLE and never FAIL: c-facts-v3 keeps only NEG iron facts
- **re-clearance**: V-A for R1-SIGNOR, R2 and R3 is a re-clearance rate: the same panel cleared those statements before, so it is an upper bound on precision and not independent of the clearance; the database routes' figure is a precision estimate from a record re-check
- **E_neg and calibration**: E_neg rests on chlorpromazine and sertindole (iloperidone has no start, xanomeline reaches no construct); role drugs with no start are NO_START in calibration (P5P-D2)
- **leak channels**: ontology structure is current (a residual leak); templates, the bridge table and the seeds were designed with post-cutoff knowledge; LLM-extracted statements are kept by their publication date only (SPEC §8 V-D leak rules). The time slice corroborates and never decides
- **bulk tissue**: the context rule reads bulk-tissue expression (runs/P5Q/expression.json from the HPA file), not cell-type expression in the striatal populations the paths name
- **UNVERIFIED**: a (node, end, sign) triple past the witness step bound is UNVERIFIED and never counts, on the real graph and on every null network (I9-20)
- **standing**: presence and counts only: nothing is ranked, scored or combined (constraint 12, SPEC P8); no claim is written to graph/

<!-- END GENERATED -->

## What the registered run shows, and what it does not

The run answers SPEC §8 V-F's question once, under the rules frozen by `REGISTRATION-P5O.json`. The answer is
NO_CANDIDATE: in no mapping set does any candidate meet every shortlist condition at once. The decision is STOP.

The STOP rests on the V-B criterion alone. V-B fails on the pool the run traverses because several reference links of
`vb-v2.json` are absent from the pass-2 statement pool. The other two criteria do not hold on the full pool: some
candidates clear both nulls with two counted trigger classes and fail no gate. Every candidate that clears both nulls
with two counted classes fails the shortlist on E_neg alone: a cause-side control drug (one whose trials show
akathisia no more often than placebo) reaches it with the same sign. Among the null-clearing candidates, the controls
and not the gates empty the full pool's shortlist.

V-A kept every route: each point estimate is at or above its floor. For R1-SIGNOR, R2 and R3 the figure is a
re-clearance rate by the panel that first cleared those statements. That makes it an upper bound on precision, not an
independent measure. The database routes' figure comes from a re-check against the live records.

The time slice corroborates and never decides. Every slice also shortlists no candidate, so the slice metric reaches
no held-out unit at any cutoff, and both of its null p-values are at their maximum. It neither supports nor undercuts
the decision. UNVERIFIED triples occur on the full pool only. An exploratory step count, logged in the brief and not a
registered output, finds every bounded search in the smaller slice graphs finishing well inside the step bound.

The run does not show that no mechanism links these drugs to akathisia. It tests one statement pool, one bridge table
and the registered rules, and a pool missing reference links can fail to reach a true candidate. Engagement is unknown
for every step; G1, G2 and G9 are UNASSESSABLE for every candidate; G8 is reported only; the context rule reads bulk
tissue. No row of the tables above is a mechanism claim, and nothing is ranked, scored or written to `graph/`.
