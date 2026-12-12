# Mechanism Map P5z: engine v3, one exploratory run on store r3d (EXPLORATORY)

EXPLORATORY throughout: no nulls, no time slice, no gate queries; nothing here is V-B, V-C or V-D, and nothing is ranked.

**What the map connects.** With complex formation and expression out of the steps, no path is FULL. Most signed PARTIAL
paths are short: a drug blocks D2 (a ChEMBL mechanism or its signed binding record) and D2 inhibits anxiety-like arousal
and the aversive internal state, read from one finding that the readout table maps to both constructs (MULTI_READOUT). A
few longer signed chains run through D1, ERK, PKA and NMDA-receptor families back to D2 or D4, then into a construct.
Partial agonists and drugs whose actions disagree give UNSIGNED paths: no tone variable is registered.
SHORTCUT paths, a drug statement straight into a construct, make up the rest. They include the only late-withdrawal path.

**Where it breaks.** No signed path visits a cell-population or circuit variable between the receptor and the
construct: the PARTIAL paths miss L3 and L4, and many miss L2. In the gap register, most drug starts stop at
L0>L1 in the withdrawal states, because few withdrawal-state statements name a drug. The lasting adaptations reach a circuit variable
and stop at L4>L5. Q3 reaches constructs only by SHORTCUT. Complex and binding records now sit beside the paths as
context, and the counter-evidence sits beside the SHORTCUT paths.

**Judging.** Every R2 item was judged against its own evidence sentence. The clearance rate was close to P5Y's for
sentence items and above P5Y's for abstract-fallback items. The queued relations differ from P5Y's, so this is not a
controlled comparison of the two renderings.

**Caveats.** R3 covers one slice of the literature, read from abstracts. A PARTIAL path's missing levels are gaps in
what was read, not evidence of absence. A MULTI_READOUT step reads one finding as several constructs, so its paths are
not independent; convergence counts each parent once. Constructs reach C-terms only through the bridge, and only for
reading. Nothing here is evidence of a mechanism in people.

<!-- BEGIN GENERATED (engine/v3/report.py) -->
All tables: label EXPLORATORY. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. FULL, PARTIAL and SHORTCUT paths, each split into SIGNED (net sign +1 or -1) and UNSIGNED, are separate tables in the files.

## Starts by basis (pass 1)

Start sources: ChEMBL mechanisms in store v3; Guide to PHARMACOLOGY 2026.3 (ODbL; contents CC BY-SA 4.0).

| question, state (, start kind) | basis (or all starts) | starts |
|---|---|---|
| Q1 ACUTE | A_SEED | 8 |
| Q1 ACUTE | CHEMBL_MECHANISM | 8 |
| Q1 ACUTE | GTOPDB_ACTION | 20 |
| Q1 ACUTE | all | 21 |
| Q2 ADAPTED | A_SEED | 8 |
| Q2 ADAPTED | CHEMBL_MECHANISM | 8 |
| Q2 ADAPTED | GTOPDB_ACTION | 20 |
| Q2 ADAPTED | all | 21 |
| Q2 EARLY_WITHDRAWAL | A_SEED | 8 |
| Q2 EARLY_WITHDRAWAL | CHEMBL_MECHANISM | 8 |
| Q2 EARLY_WITHDRAWAL | GTOPDB_ACTION | 20 |
| Q2 EARLY_WITHDRAWAL | all | 21 |
| Q2 LATE_WITHDRAWAL | A_SEED | 8 |
| Q2 LATE_WITHDRAWAL | CHEMBL_MECHANISM | 8 |
| Q2 LATE_WITHDRAWAL | GTOPDB_ACTION | 20 |
| Q2 LATE_WITHDRAWAL | LASTING_ADAPTATION | 4 |
| Q2 LATE_WITHDRAWAL | all | 25 |
| Q2 LATE_WITHDRAWAL LASTING_ADAPTATION | all | 4 |
| Q2 LATE_WITHDRAWAL LATE_WITHDRAWAL_STATEMENT | all | 21 |
| Q3 ACUTE | GTOPDB_ACTION | 3 |
| Q3 ACUTE | TARGET | 1 |
| Q3 ACUTE | all | 4 |

| question | state | BINDS step sign | start targets |
|---|---|---|---|
| Q1 | ACUTE | -1 | 18 |
| Q1 | ACUTE | UNKNOWN | 5 |
| Q2 | ADAPTED | -1 | 18 |
| Q2 | ADAPTED | UNKNOWN | 5 |
| Q2 | EARLY_WITHDRAWAL | -1 | 18 |
| Q2 | EARLY_WITHDRAWAL | UNKNOWN | 5 |
| Q2 | LATE_WITHDRAWAL | -1 | 18 |
| Q2 | LATE_WITHDRAWAL | UNKNOWN | 5 |
| Q3 | ACUTE | +1 | 1 |
| Q3 | ACUTE | -1 | 2 |

## Pass 1 (admitted and GATED statements) and the queue

Candidate paths: 207668 ({"FULL|SIGNED": 0, "FULL|UNSIGNED": 0, "PARTIAL|SIGNED": 167708, "PARTIAL|UNSIGNED": 39908, "SHORTCUT|SIGNED": 52, "SHORTCUT|UNSIGNED": 0}); capped starts 21. GATED statements on candidate paths: 5422 (by route: {"R1-SIGNOR": 464, "R2": 4958}); queued: 300.

| route | relation | queued |
|---|---|---|
| R1-SIGNOR | ACTIVATES | 1 |
| R2 | ACTIVATES | 235 |
| R2 | DECREASES_AMOUNT | 2 |
| R2 | INCREASES_AMOUNT | 24 |
| R2 | INHIBITS | 38 |

## On-demand judging

Queued 300, judged 300, not judged 0 ({}); arbiter calls 36; P5Y verdicts carried {"CLEARED": 57, "INSUFFICIENT": 4, "REJECTED": 118}; P5Y fallback verdicts not carried 121, requeued 11; cleared with an S answer 0; CLEARED statements used in pass 2 (R3 and on-demand): 952.

| run | route | text kind | final state | statements |
|---|---|---|---|---|
| P5Z | R1-SIGNOR | ABSTRACT | INSUFFICIENT | 1 |
| P5Z | R2 | SENTENCE | CLEARED | 109 |
| P5Z | R2 | SENTENCE | INSUFFICIENT | 9 |
| P5Z | R2 | SENTENCE | REJECTED | 181 |
| P5Y | R1-SIGNOR | ABSTRACT | CLEARED | 2 |
| P5Y | R1-SIGNOR | ABSTRACT | INSUFFICIENT | 3 |
| P5Y | R1-SIGNOR | ABSTRACT | REJECTED | 3 |
| P5Y | R2 | ABSTRACT | CLEARED | 27 |
| P5Y | R2 | ABSTRACT | INSUFFICIENT | 3 |
| P5Y | R2 | ABSTRACT | REJECTED | 91 |
| P5Y | R2 | FULL_TEXT | CLEARED | 2 |
| P5Y | R2 | FULL_TEXT | REJECTED | 16 |
| P5Y | R2 | SENTENCE | CLEARED | 53 |
| P5Y | R2 | SENTENCE | INSUFFICIENT | 1 |
| P5Y | R2 | SENTENCE | REJECTED | 99 |

Spend (seat prices): $3.021768 of the $5 cap; OpenRouter reported $2.985492; calls 662, void 0.

| seat | calls | cost USD |
|---|---|---|
| arbiter:openai/gpt-6.1-sol | 36 | 0.336794 |
| j1:z-ai/glm-5.3-flash | 326 | 0.504526 |
| j2:anthropic/claude-opus-5.5 | 300 | 2.180448 |

## Pass 2 (admitted and CLEARED statements only)

Usable statements: 1259 (by admission {"CLEARED": 952, "COUNTER": 158, "TRAVERSE": 307}; by flag {"CLEARED_J1_J2": 744, "CLEARED_J1_S": 208, "TRAVERSE": 307}). Read with a bare node: {"CLEARED|subject": 11, "CLEARED|subject+object": 52, "COUNTER|subject+object": 1}. Counter-evidence statements (never edges): {"MIXED": 7, "NULL_RESULT": 151}. Association statements (never steps): {"EXPRESSED_IN|CLEARED": 63, "FORMS_COMPLEX|CLEARED": 26}; context statements {"BINDS": 258, "EXPRESSED_IN": 63, "FORMS_COMPLEX": 26}. MULTI_READOUT statements usable 115 from 76 parents.

| excluded because | statements |
|---|---|
| CLAIM_TYPE | 7033 |
| VERIFICATION | 83907 |
| RETIRED_SIGNOR_ACTIVE_FORM | 5640 |
| POLARITY | 154 |
| SCOPE | 8284 |
| UNLEVELLED_NODE | 51 |
| R2_NOT_ADMITTED | 3384 |
| R3_NOT_CLEARED | 384 |
| GATED_NOT_CLEARED | 44569 |

### Paths per question, state, class and sign table

| question | state | FULL SIGNED | FULL UNSIGNED | PARTIAL SIGNED | PARTIAL UNSIGNED | SHORTCUT SIGNED | SHORTCUT UNSIGNED |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | 0 | 0 | 28 | 8 | 35 | 0 |
| Q2 | ADAPTED | 0 | 0 | 28 | 8 | 13 | 0 |
| Q2 | EARLY_WITHDRAWAL | 0 | 0 | 0 | 0 | 14 | 0 |
| Q2 | LATE_WITHDRAWAL | 0 | 0 | 0 | 0 | 1 | 0 |
| Q3 | ACUTE | 0 | 0 | 0 | 0 | 5 | 0 |

| question | state | FULL SIGNED via MULTI_READOUT / on CLEARED_J1_S | FULL UNSIGNED via MULTI_READOUT / on CLEARED_J1_S | PARTIAL SIGNED via MULTI_READOUT / on CLEARED_J1_S | PARTIAL UNSIGNED via MULTI_READOUT / on CLEARED_J1_S | SHORTCUT SIGNED via MULTI_READOUT / on CLEARED_J1_S | SHORTCUT UNSIGNED via MULTI_READOUT / on CLEARED_J1_S |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | 0 / 0 | 0 / 0 | 24 / 0 | 8 / 0 | 16 / 12 | 0 / 0 |
| Q2 | ADAPTED | 0 / 0 | 0 / 0 | 24 / 0 | 8 / 0 | 7 / 3 | 0 / 0 |
| Q2 | EARLY_WITHDRAWAL | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 8 / 6 | 0 / 0 |
| Q2 | LATE_WITHDRAWAL | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Q3 | ACUTE | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 1 | 0 / 0 |

| class | skipped level | paths |
|---|---|---|
| PARTIAL | L2 | 40 |
| PARTIAL | L3 | 72 |
| PARTIAL | L4 | 72 |
| PARTIAL | L5 | 72 |
| SHORTCUT | L1 | 68 |
| SHORTCUT | L2 | 68 |
| SHORTCUT | L3 | 68 |
| SHORTCUT | L4 | 68 |
| SHORTCUT | L5 | 68 |

| class | missing level (PARTIAL) | paths |
|---|---|---|
| PARTIAL | L2 | 40 |
| PARTIAL | L3 | 72 |
| PARTIAL | L4 | 72 |

| class | question | state | start basis | paths |
|---|---|---|---|---|
| PARTIAL | Q1 | ACUTE | A_SEED | 32 |
| PARTIAL | Q1 | ACUTE | CHEMBL_MECHANISM | 32 |
| PARTIAL | Q1 | ACUTE | GTOPDB_ACTION | 34 |
| PARTIAL | Q2 | ADAPTED | A_SEED | 32 |
| PARTIAL | Q2 | ADAPTED | CHEMBL_MECHANISM | 32 |
| PARTIAL | Q2 | ADAPTED | GTOPDB_ACTION | 34 |
| SHORTCUT | Q1 | ACUTE | A_SEED | 15 |
| SHORTCUT | Q1 | ACUTE | CHEMBL_MECHANISM | 15 |
| SHORTCUT | Q1 | ACUTE | GTOPDB_ACTION | 33 |
| SHORTCUT | Q2 | ADAPTED | A_SEED | 9 |
| SHORTCUT | Q2 | ADAPTED | CHEMBL_MECHANISM | 9 |
| SHORTCUT | Q2 | ADAPTED | GTOPDB_ACTION | 13 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | A_SEED | 7 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | CHEMBL_MECHANISM | 7 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | GTOPDB_ACTION | 14 |
| SHORTCUT | Q2 | LATE_WITHDRAWAL | GTOPDB_ACTION | 1 |
| SHORTCUT | Q3 | ACUTE | GTOPDB_ACTION | 5 |

| class | Q3 drug start sign | paths |
|---|---|---|
| SHORTCUT | +1 | 2 |
| SHORTCUT | -1 | 3 |

| class | question | state | net sign | paths |
|---|---|---|---|---|
| PARTIAL | Q1 | ACUTE | +1 | 20 |
| PARTIAL | Q1 | ACUTE | -1 | 8 |
| PARTIAL | Q1 | ACUTE | UNKNOWN | 8 |
| PARTIAL | Q2 | ADAPTED | +1 | 20 |
| PARTIAL | Q2 | ADAPTED | -1 | 8 |
| PARTIAL | Q2 | ADAPTED | UNKNOWN | 8 |
| SHORTCUT | Q1 | ACUTE | +1 | 15 |
| SHORTCUT | Q1 | ACUTE | -1 | 20 |
| SHORTCUT | Q2 | ADAPTED | +1 | 10 |
| SHORTCUT | Q2 | ADAPTED | -1 | 3 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | +1 | 12 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | -1 | 2 |
| SHORTCUT | Q2 | LATE_WITHDRAWAL | +1 | 1 |
| SHORTCUT | Q3 | ACUTE | +1 | 4 |
| SHORTCUT | Q3 | ACUTE | -1 | 1 |

### Counter-evidence and association context beside the paths

| class | paths with counter-evidence | steps with | statements | by polarity (step listings) |
|---|---|---|---|---|
| FULL | 0 | 0 | 0 | {} |
| PARTIAL | 0 | 0 | 0 | {} |
| SHORTCUT | 30 | 30 | 21 | {"MIXED": 2, "NULL_RESULT": 52} |

| class | paths with association context | statements | by relation (path listings) |
|---|---|---|---|
| FULL | 0 | 0 | {} |
| PARTIAL | 32 | 9 | {"BINDS": 56, "FORMS_COMPLEX": 40} |
| SHORTCUT | 0 | 0 | {} |

| class | paths via MULTI_READOUT | MULTI_READOUT statements | parents |
|---|---|---|---|
| FULL | 0 | 0 | 0 |
| PARTIAL | 64 | 2 | 1 |
| SHORTCUT | 34 | 46 | 29 |

### Weakest link (lowest verification, then GATED-cleared before TRAVERSE)

| class | verification | admission | paths |
|---|---|---|---|
| PARTIAL | V1 | CLEARED | 72 |
| SHORTCUT | V1 | CLEARED | 68 |

### Convergence (Q1 and Q3) and ambiguity

| class | sign table | shared nodes | with opposite signs | Q1 paths at them | the same, each MULTI_READOUT parent once | start-end pairs | pairs with opposite net signs |
|---|---|---|---|---|---|---|---|
| FULL | SIGNED | 0 | 0 | 0 | 0 | 0 | 0 |
| FULL | UNSIGNED | 0 | 0 | 0 | 0 | 0 | 0 |
| PARTIAL | SIGNED | 0 | 0 | 0 | 0 | 28 | 8 |
| PARTIAL | UNSIGNED | 0 | 0 | 0 | 0 | 16 | 0 |
| SHORTCUT | SIGNED | 2 | 2 | 20 | 20 | 62 | 6 |
| SHORTCUT | UNSIGNED | 0 | 0 | 0 | 0 | 0 | 0 |

## Gap register

Start rows 92 (capped searches: 0); adaptations with UNKNOWN reversal: 22; cleared statements of other polarities into a construct: 55 ({"MIXED": 4, "NULL_RESULT": 51}); unmapped readout phrases 827 from 1429 quarantined records (by side: {"OBJECT": 1270, "SUBJECT": 159}).

| question | state | missing transition (stepwise) | starts |
|---|---|---|---|
| Q1 | ACUTE | L0>L1 | 11 |
| Q1 | ACUTE | L2>L3 | 8 |
| Q1 | ACUTE | L3>L4 | 2 |
| Q2 | ADAPTED | L0>L1 | 11 |
| Q2 | ADAPTED | L2>L3 | 8 |
| Q2 | ADAPTED | L3>L4 | 2 |
| Q2 | EARLY_WITHDRAWAL | L0>L1 | 21 |
| Q2 | LATE_WITHDRAWAL | L0>L1 | 21 |
| Q2 | LATE_WITHDRAWAL | L4>L5 | 4 |
| Q3 | ACUTE | L0>L1 | 3 |
| Q3 | ACUTE | L2>L3 | 1 |

| question | state | furthest level with skips | starts |
|---|---|---|---|
| Q1 | ACUTE | L0 | 1 |
| Q1 | ACUTE | L4 | 2 |
| Q1 | ACUTE | L6 | 18 |
| Q2 | ADAPTED | L0 | 8 |
| Q2 | ADAPTED | L4 | 1 |
| Q2 | ADAPTED | L6 | 12 |
| Q2 | EARLY_WITHDRAWAL | L0 | 11 |
| Q2 | EARLY_WITHDRAWAL | L4 | 1 |
| Q2 | EARLY_WITHDRAWAL | L6 | 9 |
| Q2 | LATE_WITHDRAWAL | L0 | 19 |
| Q2 | LATE_WITHDRAWAL | L4 | 5 |
| Q2 | LATE_WITHDRAWAL | L6 | 1 |
| Q3 | ACUTE | L3 | 1 |
| Q3 | ACUTE | L6 | 3 |

| question | state | class | skipped transition | paths |
|---|---|---|---|---|
| Q1 | ACUTE | PARTIAL | L1>L6 | 20 |
| Q1 | ACUTE | PARTIAL | L2>L6 | 16 |
| Q1 | ACUTE | SHORTCUT | L0>L6 | 35 |
| Q2 | ADAPTED | PARTIAL | L1>L6 | 20 |
| Q2 | ADAPTED | PARTIAL | L2>L6 | 16 |
| Q2 | ADAPTED | SHORTCUT | L0>L6 | 13 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | L0>L6 | 14 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | L0>L6 | 1 |
| Q3 | ACUTE | SHORTCUT | L0>L6 | 5 |

| question | state | class | missing level | paths |
|---|---|---|---|---|
| Q1 | ACUTE | PARTIAL | L2 | 20 |
| Q1 | ACUTE | PARTIAL | L3 | 36 |
| Q1 | ACUTE | PARTIAL | L4 | 36 |
| Q2 | ADAPTED | PARTIAL | L2 | 20 |
| Q2 | ADAPTED | PARTIAL | L3 | 36 |
| Q2 | ADAPTED | PARTIAL | L4 | 36 |

### Late withdrawal by start kind

| start kind | starts |
|---|---|
| LASTING_ADAPTATION | 4 |
| LATE_WITHDRAWAL_STATEMENT | 21 |

| start kind | missing transition (stepwise) | starts |
|---|---|---|
| LASTING_ADAPTATION | L4>L5 | 4 |
| LATE_WITHDRAWAL_STATEMENT | L0>L1 | 21 |

| start kind | furthest level with skips | starts |
|---|---|---|
| LASTING_ADAPTATION | L4 | 4 |
| LATE_WITHDRAWAL_STATEMENT | L0 | 19 |
| LATE_WITHDRAWAL_STATEMENT | L4 | 1 |
| LATE_WITHDRAWAL_STATEMENT | L6 | 1 |

| start kind | class | sign table | paths |
|---|---|---|---|
| LATE_WITHDRAWAL_STATEMENT | SHORTCUT | SIGNED | 1 |

## Interpretation: constructs beside their usable bridge C-terms (for reading only)

| construct | FULL paths | PARTIAL paths | SHORTCUT paths | usable C-terms |
|---|---|---|---|---|
| construct:anxiety-like-arousal | 0 | 32 | 5 | none |
| construct:aversive-internal-state | 0 | 32 | 4 | c:subjective-restlessness M1 |
| construct:drug-induced-parkinsonism | 0 | 0 | 9 | separability endpoint (G1) |
| construct:failed-motor-suppression | 0 | 0 | 3 | c:objective-restless-movement M2 |
| construct:interoceptive-distress | 0 | 0 | 0 | c:subjective-restlessness M3 |
| construct:locomotor-hyperactivity | 0 | 8 | 26 | c:objective-restless-movement M1 |
| construct:movement-feedback-relief | 0 | 0 | 0 | c:relief-by-movement M1 |
| construct:movement-negative-reinforcement | 0 | 0 | 0 | none |
| construct:orofacial-dyskinesia | 0 | 0 | 8 | separability endpoint (G10) |
| construct:prediction-mismatch-reduction | 0 | 0 | 0 | none |
| construct:repetitive-motor-output | 0 | 0 | 13 | c:objective-restless-movement M3 |
| construct:rhythmic-motion-calming | 0 | 0 | 0 | c:relief-by-movement M4 |
| construct:urge-to-move-at-rest-circadian | 0 | 0 | 0 | separability endpoint (G11) |
<!-- END GENERATED -->
