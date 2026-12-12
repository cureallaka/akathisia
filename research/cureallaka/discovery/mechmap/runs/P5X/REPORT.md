# Mechanism Map P5x: exploratory engine run on the D2-MSN slice (EXPLORATORY)

<!-- BEGIN GENERATED (engine/report.py) -->
All tables: label EXPLORATORY. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked.

## Pass 1 (admitted and GATED statements) and the queue

Candidate paths: 5. GATED statements on candidate paths: 0 (by route: {}); queued: 0.

| question | state | start | full | shortcut | capped | furthest (full) | furthest (shortcuts) |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | chembl:CHEMBL1112 | 0 | 0 | False | L3 | L4 |
| Q1 | ACUTE | chembl:CHEMBL12713 | 0 | 0 | False | L3 | L4 |
| Q1 | ACUTE | chembl:CHEMBL178803 | 0 | 0 | False | L3 | L4 |
| Q1 | ACUTE | chembl:CHEMBL2105760 | 0 | 0 | False | L3 | L4 |
| Q1 | ACUTE | chembl:CHEMBL218166 | 0 | 0 | False | L3 | L4 |
| Q1 | ACUTE | chembl:CHEMBL42 | 0 | 1 | False | L3 | L6 |
| Q1 | ACUTE | chembl:CHEMBL54 | 0 | 4 | False | L3 | L6 |
| Q1 | ACUTE | chembl:CHEMBL71 | 0 | 0 | False | L3 | L4 |
| Q2 | ADAPTED | chembl:CHEMBL1112 | 0 | 0 | False | L3 | L4 |
| Q2 | ADAPTED | chembl:CHEMBL12713 | 0 | 0 | False | L3 | L3 |
| Q2 | ADAPTED | chembl:CHEMBL178803 | 0 | 0 | False | L3 | L3 |
| Q2 | ADAPTED | chembl:CHEMBL2105760 | 0 | 0 | False | L3 | L3 |
| Q2 | ADAPTED | chembl:CHEMBL218166 | 0 | 0 | False | L3 | L3 |
| Q2 | ADAPTED | chembl:CHEMBL42 | 0 | 0 | False | L3 | L3 |
| Q2 | ADAPTED | chembl:CHEMBL54 | 0 | 0 | False | L3 | L4 |
| Q2 | ADAPTED | chembl:CHEMBL71 | 0 | 0 | False | L3 | L3 |
| Q3 | ACUTE | uniprot:P29274 | 0 | 0 | False | L3 | L4 |

## On-demand judging

Queued 0, judged 0, not judged 0; arbiter calls 0; CLEARED statements used in pass 2 (R3 and on-demand): 46.

| route | final state | statements |
|---|---|---|

Spend: no judging phase in the seat ledger.

## Pass 2 (admitted and CLEARED statements only)

Usable statements: 353 ({"CLEARED": 46, "TRAVERSE": 307}).

| excluded because | statements |
|---|---|
| CLAIM_TYPE | 6997 |
| VERIFICATION | 83907 |
| RETIRED_SIGNOR_ACTIVE_FORM | 5640 |
| POLARITY | 17 |
| SCOPE | 8283 |
| UNLEVELLED_NODE | 35 |
| R2_NOT_ADMITTED | 3384 |
| R3_NOT_CLEARED | 17 |
| GATED_NOT_CLEARED | 44735 |

### Paths per question and state (full paths and SHORTCUT paths are separate tables in the files)

| question | state | full paths | shortcut paths |
|---|---|---|---|
| Q1 | ACUTE | 0 | 5 |
| Q2 | ADAPTED | 0 | 0 |
| Q3 | ACUTE | 0 | 0 |

| table | question | state | through the focus target | paths |
|---|---|---|---|---|
| shortcut | Q1 | ACUTE | False | 5 |

| table | question | state | net sign | paths |
|---|---|---|---|---|
| shortcut | Q1 | ACUTE | +1 | 3 |
| shortcut | Q1 | ACUTE | -1 | 2 |

### Weakest link (lowest verification, then GATED-cleared before TRAVERSE)

| table | verification | admission | paths |
|---|---|---|---|
| shortcut | V1 | CLEARED | 5 |

| level skip (SHORTCUT) | occurrences |
|---|---|
| L0>L6 | 5 |

### Convergence (Q1 and Q3) and ambiguity

| table | shared nodes | with opposite signs | start-end pairs | pairs with opposite net signs |
|---|---|---|---|---|
| full | 0 | 0 | 0 | 0 |
| shortcut | 0 | 0 | 3 | 1 |

## Gap register

Start rows 17 (capped searches: 0); adaptations with UNKNOWN reversal: 0; unmapped readout phrases 607 from 1145 quarantined records (by side: {"OBJECT": 1027, "SUBJECT": 118}).

| question | state | missing transition (full steps) | starts |
|---|---|---|---|
| Q1 | ACUTE | L2>L3 | 6 |
| Q1 | ACUTE | L3>L4 | 2 |
| Q2 | ADAPTED | L2>L3 | 6 |
| Q2 | ADAPTED | L3>L4 | 2 |
| Q3 | ACUTE | L2>L3 | 1 |

| question | state | furthest level with shortcuts | starts |
|---|---|---|---|
| Q1 | ACUTE | L3 | 2 |
| Q1 | ACUTE | L4 | 4 |
| Q1 | ACUTE | L6 | 2 |
| Q2 | ADAPTED | L3 | 6 |
| Q2 | ADAPTED | L4 | 2 |
| Q3 | ACUTE | L3 | 1 |

No start: Q2 LATE_WITHDRAWAL (missing LASTING_ADAPTATION; lasting 0, unknown reversal 0, other 0).

## Interpretation: constructs beside their usable bridge C-terms (for reading only)

| construct | full paths | shortcut paths | usable C-terms |
|---|---|---|---|
| construct:anxiety-like-arousal | 0 | 0 | none |
| construct:aversive-internal-state | 0 | 0 | c:subjective-restlessness M1 |
| construct:drug-induced-parkinsonism | 0 | 1 | separability endpoint (G1) |
| construct:failed-motor-suppression | 0 | 0 | c:objective-restless-movement M2 |
| construct:interoceptive-distress | 0 | 0 | c:subjective-restlessness M3 |
| construct:locomotor-hyperactivity | 0 | 4 | c:objective-restless-movement M1 |
| construct:movement-feedback-relief | 0 | 0 | c:relief-by-movement M1 |
| construct:movement-negative-reinforcement | 0 | 0 | none |
| construct:orofacial-dyskinesia | 0 | 0 | separability endpoint (G10) |
| construct:prediction-mismatch-reduction | 0 | 0 | none |
| construct:repetitive-motor-output | 0 | 0 | c:objective-restless-movement M3 |
| construct:rhythmic-motion-calming | 0 | 0 | c:relief-by-movement M4 |
| construct:urge-to-move-at-rest-circadian | 0 | 0 | separability endpoint (G11) |
<!-- END GENERATED -->

## Reading (prose; every number is in the generated block above)

**What the map connects.** On this slice the D2 antagonists and partial agonists reach bridge constructs only by
SHORTCUT: R3 statements in which a drug changes a behaviour that the readout table reads as a construct. No full path
climbs from a receptor through cell-population, circuit and system variables to a construct. No path starts from
ADORA2A or a ligand of it, so Q3 meets Q1 nowhere, and a drug-construct pair reached with both signs stays in the
ambiguity table.

**Where it breaks.** By full steps the starts reach intracellular signalling, and a few reach a cell-population
variable; the missing transitions are L2>L3 and L3>L4. The cleared R3 statements hold no variable-to-variable step
and no system variable, so the circuit and system levels stay empty. Q2 has no adaptation statement with a reversal
time, so no withdrawal path can start: the reversal data is itself the gap. The gap register also lists the behaviour
phrases P3a quarantined as unmapped readouts, the material for the next readout review.

**Judging and one engine choice.** No GATED statement lay on a candidate path, so the queue was empty and no model was
called. That rests on one engine reading: a statement whose polarity is not SUPPORTS is never traversed, because a null
result asserts no link; the only cleared protein-to-construct statement is a null result. This reading and the others
the registry leaves open are listed in the brief's LOG for the owner.

**Known defect.** Some shortcut rows with the same drug, construct and sign differ only in the context place of their
parallel statements; P5 would list them as one path. The engine is reported as registered; the fix is a maintainer item.

**Caveats.** EXPLORATORY: no nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. R3 covers
one slice and reads abstracts only, and most of its extracted statements were quarantined, so a missing path mostly
means missing admitted statements. Constructs reach C-terms only through the bridge table, for reading. Nothing here is
evidence of a mechanism in people.
