# Mechanism Map P5y: engine v2, one exploratory run on store r3b (EXPLORATORY)

**What the map connects.** Drugs with a curated action at D2 reach locomotor hyperactivity, and no other construct, by
PARTIAL chains: the drug's ChEMBL target, protein-protein complex statements (most cleared on demand from INDRA's
reading), then a protein that a cleared R3 statement says contributes to the construct. Their first step is usually a
ChEMBL binding record, and binding and complex steps carry no sign, so these chains say nothing about direction. ADORA2A
itself starts such a chain; its GtoPdb ligands reach constructs only by SHORTCUT, single drug-to-construct statements,
as the D2 drugs also do for parkinsonism, repetitive motor output and anxiety-like arousal. Shortcut pairs reached with
both signs are listed under ambiguity. Every path that rests on a statement cleared with seat S is a SHORTCUT. On-demand
judging cleared a minority of the queue; both judges most often found the pair not stated in the text shown.

**Where it breaks.** No path visits a cell-population or circuit variable on its way to a construct, so there is no FULL
path: the stepwise search reaches cell-population variables but finds no cleared step from them to a circuit variable
or a construct. The ADAPTED chains are the acute chains again, built only from GENERIC statements; ADAPTED statements
appear only in shortcuts. Early withdrawal reaches constructs only by shortcut, and no late-withdrawal path can start,
because no adaptation of a Q1 drug reports a lasting reversal. No path reaches the constructs the bridge maps to
subjective restlessness or to relief by movement. Pass 1 stopped some start searches at the path cap, which shaped
which gated statements were queued.

**Caveats.** Everything here is EXPLORATORY: no nulls, no time slice, no gates. R3 covers one slice, read from
abstracts. A PARTIAL path's missing levels are gaps in what was read, not findings. Constructs reach C-terms only
through the bridge table, for reading. Nothing here is evidence of a mechanism in people.

<!-- BEGIN GENERATED (engine/v2/report.py) -->
All tables: label EXPLORATORY. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. FULL, PARTIAL and SHORTCUT paths are separate tables in the files.

## Starts by basis (pass 1)

Start sources: ChEMBL mechanisms in store v3; Guide to PHARMACOLOGY 2026.3 (ODbL; contents CC BY-SA 4.0).

| question | state | basis | starts |
|---|---|---|---|
| Q1 | ACUTE | A_SEED | 8 |
| Q1 | ACUTE | CHEMBL_MECHANISM | 8 |
| Q1 | ACUTE | GTOPDB_ACTION | 17 |
| Q2 | ADAPTED | A_SEED | 8 |
| Q2 | ADAPTED | CHEMBL_MECHANISM | 8 |
| Q2 | ADAPTED | GTOPDB_ACTION | 17 |
| Q2 | EARLY_WITHDRAWAL | A_SEED | 8 |
| Q2 | EARLY_WITHDRAWAL | CHEMBL_MECHANISM | 8 |
| Q2 | EARLY_WITHDRAWAL | GTOPDB_ACTION | 17 |
| Q3 | ACUTE | GTOPDB_ACTION | 3 |
| Q3 | ACUTE | TARGET | 1 |

## Pass 1 (admitted and GATED statements) and the queue

Candidate paths: 206497 ({"FULL": 0, "PARTIAL": 206476, "SHORTCUT": 21}). GATED statements on candidate paths: 10158 (by route: {"R1-SIGNOR": 532, "R2": 9626}); queued: 300.

## On-demand judging

Queued 300, judged 300, not judged 0; arbiter calls 25; cleared with an S answer 0; CLEARED statements used in pass 2 (R3 and on-demand): 491.

| route | final state | statements |
|---|---|---|
| R1-SIGNOR | CLEARED | 2 |
| R1-SIGNOR | INSUFFICIENT | 3 |
| R1-SIGNOR | REJECTED | 3 |
| R2 | CLEARED | 82 |
| R2 | INSUFFICIENT | 4 |
| R2 | REJECTED | 206 |

Spend (seat prices): $3.160031 of the $5 cap; OpenRouter reported $3.138565; calls 633, void 0.

| seat | calls | cost USD |
|---|---|---|
| arbiter:openai/gpt-6.1-sol | 25 | 0.284872 |
| j1:z-ai/glm-5.3-flash | 308 | 0.253923 |
| j2:anthropic/claude-opus-5.5 | 300 | 2.621236 |

## Pass 2 (admitted and CLEARED statements only)

Usable statements: 798 (by admission {"CLEARED": 491, "COUNTER": 75, "TRAVERSE": 307}; by flag {"CLEARED_J1_J2": 380, "CLEARED_J1_S": 111, "TRAVERSE": 307}). Read with a bare node: {"CLEARED|subject": 9, "CLEARED|subject+object": 25}. Counter-evidence statements (never edges): {"MIXED": 3, "NULL_RESULT": 72}.

| excluded because | statements |
|---|---|
| CLAIM_TYPE | 7016 |
| VERIFICATION | 83907 |
| RETIRED_SIGNOR_ACTIVE_FORM | 5640 |
| POLARITY | 63 |
| SCOPE | 8283 |
| UNLEVELLED_NODE | 51 |
| R2_NOT_ADMITTED | 3384 |
| R3_NOT_CLEARED | 120 |
| GATED_NOT_CLEARED | 44651 |

### Paths per question, state and class

| question | state | FULL paths | PARTIAL paths | SHORTCUT paths | FULL resting on CLEARED_J1_S | PARTIAL resting on CLEARED_J1_S | SHORTCUT resting on CLEARED_J1_S |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | 0 | 62 | 19 | 0 | 0 | 10 |
| Q2 | ADAPTED | 0 | 62 | 3 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | 0 | 0 | 2 | 0 | 0 | 1 |
| Q3 | ACUTE | 0 | 1 | 3 | 0 | 0 | 1 |

| class | skipped level | paths |
|---|---|---|
| PARTIAL | L2 | 12 |
| PARTIAL | L3 | 125 |
| PARTIAL | L4 | 125 |
| PARTIAL | L5 | 125 |
| SHORTCUT | L1 | 27 |
| SHORTCUT | L2 | 27 |
| SHORTCUT | L3 | 27 |
| SHORTCUT | L4 | 27 |
| SHORTCUT | L5 | 27 |

| class | missing level (PARTIAL) | paths |
|---|---|---|
| PARTIAL | L2 | 12 |
| PARTIAL | L3 | 125 |
| PARTIAL | L4 | 125 |

| class | question | state | start basis | paths |
|---|---|---|---|---|
| PARTIAL | Q1 | ACUTE | A_SEED | 49 |
| PARTIAL | Q1 | ACUTE | CHEMBL_MECHANISM | 49 |
| PARTIAL | Q1 | ACUTE | GTOPDB_ACTION | 60 |
| PARTIAL | Q2 | ADAPTED | A_SEED | 49 |
| PARTIAL | Q2 | ADAPTED | CHEMBL_MECHANISM | 49 |
| PARTIAL | Q2 | ADAPTED | GTOPDB_ACTION | 60 |
| PARTIAL | Q3 | ACUTE | TARGET | 1 |
| SHORTCUT | Q1 | ACUTE | A_SEED | 6 |
| SHORTCUT | Q1 | ACUTE | CHEMBL_MECHANISM | 6 |
| SHORTCUT | Q1 | ACUTE | GTOPDB_ACTION | 19 |
| SHORTCUT | Q2 | ADAPTED | A_SEED | 1 |
| SHORTCUT | Q2 | ADAPTED | CHEMBL_MECHANISM | 1 |
| SHORTCUT | Q2 | ADAPTED | GTOPDB_ACTION | 3 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | A_SEED | 1 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | CHEMBL_MECHANISM | 1 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | GTOPDB_ACTION | 2 |
| SHORTCUT | Q3 | ACUTE | GTOPDB_ACTION | 3 |

| class | Q3 drug start sign | paths |
|---|---|---|
| SHORTCUT | +1 | 1 |
| SHORTCUT | -1 | 2 |

| class | question | state | net sign | paths |
|---|---|---|---|---|
| PARTIAL | Q1 | ACUTE | 0 | 59 |
| PARTIAL | Q1 | ACUTE | UNKNOWN | 3 |
| PARTIAL | Q2 | ADAPTED | 0 | 59 |
| PARTIAL | Q2 | ADAPTED | UNKNOWN | 3 |
| PARTIAL | Q3 | ACUTE | 0 | 1 |
| SHORTCUT | Q1 | ACUTE | +1 | 9 |
| SHORTCUT | Q1 | ACUTE | -1 | 10 |
| SHORTCUT | Q2 | ADAPTED | +1 | 2 |
| SHORTCUT | Q2 | ADAPTED | -1 | 1 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | +1 | 1 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | -1 | 1 |
| SHORTCUT | Q3 | ACUTE | +1 | 2 |
| SHORTCUT | Q3 | ACUTE | -1 | 1 |

### Counter-evidence beside the paths (cleared statements of other polarities between the same two nodes)

| class | paths with | steps with | statements | by polarity (step listings) |
|---|---|---|---|---|
| FULL | 0 | 0 | 0 | {} |
| PARTIAL | 0 | 0 | 0 | {} |
| SHORTCUT | 12 | 12 | 8 | {"NULL_RESULT": 18} |

### Weakest link (lowest verification, then GATED-cleared before TRAVERSE)

| class | verification | admission | paths |
|---|---|---|---|
| PARTIAL | V1 | CLEARED | 125 |
| SHORTCUT | V1 | CLEARED | 27 |

### Convergence (Q1 and Q3) and ambiguity

| class | shared nodes | with opposite signs | start-end pairs | pairs with opposite net signs |
|---|---|---|---|---|
| FULL | 0 | 0 | 0 | 0 |
| PARTIAL | 5 | 0 | 21 | 0 |
| SHORTCUT | 1 | 1 | 22 | 5 |

## Gap register

Start rows 58 (capped searches: 0); adaptations with UNKNOWN reversal: 6; cleared statements of other polarities into a construct: 25 ({"MIXED": 1, "NULL_RESULT": 24}); unmapped readout phrases 540 from 983 quarantined records (by side: {"OBJECT": 865, "SUBJECT": 118}).

| question | state | missing transition (stepwise) | starts |
|---|---|---|---|
| Q1 | ACUTE | L0>L1 | 8 |
| Q1 | ACUTE | L3>L4 | 10 |
| Q2 | ADAPTED | L0>L1 | 8 |
| Q2 | ADAPTED | L3>L4 | 10 |
| Q2 | EARLY_WITHDRAWAL | L0>L1 | 18 |
| Q3 | ACUTE | L0>L1 | 3 |
| Q3 | ACUTE | L3>L4 | 1 |

| question | state | furthest level with skips | starts |
|---|---|---|---|
| Q1 | ACUTE | L4 | 3 |
| Q1 | ACUTE | L6 | 15 |
| Q2 | ADAPTED | L0 | 7 |
| Q2 | ADAPTED | L6 | 11 |
| Q2 | EARLY_WITHDRAWAL | L0 | 14 |
| Q2 | EARLY_WITHDRAWAL | L4 | 2 |
| Q2 | EARLY_WITHDRAWAL | L6 | 2 |
| Q3 | ACUTE | L6 | 4 |

| question | state | class | skipped transition | paths |
|---|---|---|---|---|
| Q1 | ACUTE | PARTIAL | L1>L6 | 6 |
| Q1 | ACUTE | PARTIAL | L2>L6 | 56 |
| Q1 | ACUTE | SHORTCUT | L0>L6 | 19 |
| Q2 | ADAPTED | PARTIAL | L1>L6 | 6 |
| Q2 | ADAPTED | PARTIAL | L2>L6 | 56 |
| Q2 | ADAPTED | SHORTCUT | L0>L6 | 3 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | L0>L6 | 2 |
| Q3 | ACUTE | PARTIAL | L2>L6 | 1 |
| Q3 | ACUTE | SHORTCUT | L0>L6 | 3 |

| question | state | class | missing level | paths |
|---|---|---|---|---|
| Q1 | ACUTE | PARTIAL | L2 | 6 |
| Q1 | ACUTE | PARTIAL | L3 | 62 |
| Q1 | ACUTE | PARTIAL | L4 | 62 |
| Q2 | ADAPTED | PARTIAL | L2 | 6 |
| Q2 | ADAPTED | PARTIAL | L3 | 62 |
| Q2 | ADAPTED | PARTIAL | L4 | 62 |
| Q3 | ACUTE | PARTIAL | L3 | 1 |
| Q3 | ACUTE | PARTIAL | L4 | 1 |

No start: Q2 LATE_WITHDRAWAL (missing LASTING_ADAPTATION; lasting 0, unknown reversal 6, other 2).

## Interpretation: constructs beside their usable bridge C-terms (for reading only)

| construct | FULL paths | PARTIAL paths | SHORTCUT paths | usable C-terms |
|---|---|---|---|---|
| construct:anxiety-like-arousal | 0 | 0 | 1 | none |
| construct:aversive-internal-state | 0 | 0 | 0 | c:subjective-restlessness M1 |
| construct:drug-induced-parkinsonism | 0 | 0 | 4 | separability endpoint (G1) |
| construct:failed-motor-suppression | 0 | 0 | 0 | c:objective-restless-movement M2 |
| construct:interoceptive-distress | 0 | 0 | 0 | c:subjective-restlessness M3 |
| construct:locomotor-hyperactivity | 0 | 125 | 18 | c:objective-restless-movement M1 |
| construct:movement-feedback-relief | 0 | 0 | 0 | c:relief-by-movement M1 |
| construct:movement-negative-reinforcement | 0 | 0 | 0 | none |
| construct:orofacial-dyskinesia | 0 | 0 | 0 | separability endpoint (G10) |
| construct:prediction-mismatch-reduction | 0 | 0 | 0 | none |
| construct:repetitive-motor-output | 0 | 0 | 4 | c:objective-restless-movement M3 |
| construct:rhythmic-motion-calming | 0 | 0 | 0 | c:relief-by-movement M4 |
| construct:urge-to-move-at-rest-circadian | 0 | 0 | 0 | separability endpoint (G11) |
<!-- END GENERATED -->
