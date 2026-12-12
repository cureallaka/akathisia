# Mechanism Map P5v: engine v4 (bridges from markers and amounts to activity), one exploratory run on store r3d (EXPLORATORY)

## What the map connects, and where it breaks (prose; every number is in the generated block)

Engine v4 adds the registry's bridge steps to engine v3, each an assumption flagged on its path and tabled apart from the
headline tables. The panel accepted every registered immediate-early gene as a marker of activity, and the queue was built by
reachability, so the path cap no longer chose what was judged; part of the queue lay on no candidate path at all.
Every bridged path uses one bridge: a protein's amount in a place steps to the protein. Receptor-amount findings (D2 in
striatal regions, serotonin receptors in several regions) now continue through that receptor's signalling statements
to a construct, in every case locomotor hyperactivity. The lasting D2 rise after haloperidol withdrawal reaches that
construct this way, so late withdrawal now has paths beyond its start; they run through generic D2 signalling only.
No reported path passes through a cell-population variable. The only circuit-level nodes on signed paths are the
receptor amounts the bridge starts from, never a population's or region's activity. The marker bridge carries no path:
the activity nodes it reaches have no cleared route to any construct, and merging firing rate with activity joined
nothing. A path that falls back to signalling through the amount bridge is PARTIAL, missing the cell and circuit levels
after it, and there is still no FULL path. Unbridged signed paths still pass through no cell or circuit variable.

Caveats. EXPLORATORY: no nulls, no time slice and no gate queries; nothing here is V-B, V-C or V-D, and nothing is ranked.
R3 covers one slice, drugs acting at D2 or A2A, read from abstracts. A bridge is an assumption, not a statement: it reads
a marker as activity, or a receptor's amount as more of that receptor's action, in that place. A PARTIAL path's missing
levels are gaps in what was read, not evidence that those levels play no part. A MULTI_READOUT step reads one finding as
several constructs; such paths are tabled apart and counted once per finding. Constructs reach C-terms only through the
bridge table, for reading. Nothing here is evidence of a mechanism in people. The engine's readings of rules the
registry left open (the amount bridge falls to the protein's own level; such a path must climb again to count as FULL)
are logged in the brief.

<!-- BEGIN GENERATED (engine/v4/report.py) -->
All tables: label EXPLORATORY. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. Paths are filed by class (FULL, PARTIAL, SHORTCUT), sign (SIGNED: net sign +1 or -1; UNSIGNED) and lane (HEADLINE: no bridge and a construct step resting on a statement read as one construct; BRIDGED; MULTI_READOUT; BRIDGED_MULTI_READOUT), 24 tables, never mixed. A bridge is an assumption, not a statement.

## Proxy review of the activity-marker genes

Items 6, judged 6; entered: ARC, EGR1, FOS, FOSB, JUNB, NR4A1; not entered: none. UniProt check: {"ARC": "MATCH", "EGR1": "MATCH", "FOS": "MATCH", "FOSB": "MATCH", "JUNB": "MATCH", "NR4A1": "MATCH"}.

| gene | J1 | J2 | S | J2 filtered | final state | direction | entered |
|---|---|---|---|---|---|---|---|
| ARC | SAME_DIRECTION | SAME_DIRECTION | None | False | ENTERED | SAME_DIRECTION | True |
| EGR1 | SAME_DIRECTION | SAME_DIRECTION | None | False | ENTERED | SAME_DIRECTION | True |
| FOS | SAME_DIRECTION | SAME_DIRECTION | None | False | ENTERED | SAME_DIRECTION | True |
| FOSB | SAME_DIRECTION | SAME_DIRECTION | None | False | ENTERED | SAME_DIRECTION | True |
| JUNB | SAME_DIRECTION | SAME_DIRECTION | None | False | ENTERED | SAME_DIRECTION | True |
| NR4A1 | SAME_DIRECTION | SAME_DIRECTION | None | False | ENTERED | SAME_DIRECTION | True |

## Starts by basis (pass 1)

Start sources: ChEMBL mechanisms in store v3; Guide to PHARMACOLOGY 2026.3 (ODbL; contents CC BY-SA 4.0). Carried verdicts (P5Y and P5Z): {"CLEARED": 166, "INSUFFICIENT": 14, "REJECTED": 299}.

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

## Pass 1 (admitted and GATED statements) and the reachability queue

Candidate paths (enumerated, capped per start and state): 308408 ({"FULL|SIGNED": 0, "FULL|UNSIGNED": 0, "PARTIAL|SIGNED": 268482, "PARTIAL|UNSIGNED": 39881, "SHORTCUT|SIGNED": 45, "SHORTCUT|UNSIGNED": 0}); capped starts 31. GATED statements usable: 36482; with a start-to-end walk within the hop cap: 16062 (by route {"R1-SIGNOR": 1666, "R2": 14396}); queued: 300. Of the reachable, on candidate paths 7305, not on them 8757; on candidate paths but not reachable 0; queued and not on a candidate path 92.

| walk hops | reachable GATED statements | queued |
|---|---|---|
| 2 | 7 | 7 |
| 3 | 54 | 54 |
| 4 | 464 | 239 |
| 5 | 2755 | 0 |
| 6 | 6988 | 0 |
| 7 | 4498 | 0 |
| 8 | 1296 | 0 |

| route | relation | queued |
|---|---|---|
| R1-SIGNOR | ACTIVATES | 7 |
| R1-SIGNOR | INHIBITS | 1 |
| R2 | ACTIVATES | 129 |
| R2 | DECREASES_AMOUNT | 15 |
| R2 | INCREASES_AMOUNT | 49 |
| R2 | INHIBITS | 99 |

## On-demand judging

Queued 300, judged 300, not judged 0 ({}); arbiter calls 51; verdicts carried from P5Y and P5Z: {"CLEARED": 166, "INSUFFICIENT": 14, "REJECTED": 299}; cleared with an S answer 0; CLEARED statements used in pass 2 (R3 and on-demand): 1056.

| route | text kind | final state | statements |
|---|---|---|---|
| R1-SIGNOR | ABSTRACT | INSUFFICIENT | 5 |
| R1-SIGNOR | ABSTRACT | REJECTED | 3 |
| R2 | SENTENCE | CLEARED | 104 |
| R2 | SENTENCE | INSUFFICIENT | 10 |
| R2 | SENTENCE | REJECTED | 178 |

Spend (seat prices): $3.626931 of the $5.5 cap (box A9).

| phase | calls | cost USD (seat prices) | OpenRouter reported USD | void calls |
|---|---|---|---|---|
| proxy-review | 12 | 0.023536 | 0.023503 | 0 |
| judging | 685 | 3.603395 | 3.552644 | 0 |

## Pass 2 (admitted and CLEARED statements only)

Usable statements: 1363 (by admission {"CLEARED": 1056, "COUNTER": 158, "TRAVERSE": 307}; by flag {"CLEARED_J1_J2": 848, "CLEARED_J1_S": 208, "TRAVERSE": 307}). Bridge steps made: {"ACTIVITY_MARKER": {"steps": 24, "to_node_with_exit": 11}, "AMOUNT_TO_ENTITY": {"steps": 77, "to_node_with_exit": 62}}; statements read under ACTIVITY_MEASURES: {"statements": 14, "usable": 11}; marker genes accepted: uniprot:P01100, uniprot:P17275, uniprot:P18146, uniprot:P22736, uniprot:P53539, uniprot:Q7LC44. Counter-evidence statements (never edges): {"MIXED": 7, "NULL_RESULT": 151}. Association statements (never steps): {"EXPRESSED_IN|CLEARED": 63, "FORMS_COMPLEX|CLEARED": 26}. MULTI_READOUT statements usable 115 from 76 parents.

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
| GATED_NOT_CLEARED | 44465 |

### Paths per question, state, class and sign: without bridges / with bridges (construct step read as one construct)

| question | state | FULL SIGNED | FULL UNSIGNED | PARTIAL SIGNED | PARTIAL UNSIGNED | SHORTCUT SIGNED | SHORTCUT UNSIGNED |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | 0 / 0 | 0 / 0 | 1303 / 123 | 601 / 0 | 23 / 0 | 0 / 0 |
| Q2 | ADAPTED | 0 / 0 | 0 / 0 | 725 / 295 | 344 / 0 | 9 / 0 | 0 / 0 |
| Q2 | EARLY_WITHDRAWAL | 0 / 0 | 0 / 0 | 0 / 392 | 0 / 0 | 11 / 0 | 0 / 0 |
| Q2 | LATE_WITHDRAWAL | 0 / 0 | 0 / 0 | 0 / 528 | 0 / 0 | 1 / 0 | 0 / 0 |
| Q3 | ACUTE | 0 / 0 | 0 / 0 | 52 / 0 | 0 / 0 | 3 / 0 | 0 / 0 |

### MULTI_READOUT tables (one finding read as several constructs): without / with bridges, paths (each parent finding once)

| question | state | FULL SIGNED | FULL UNSIGNED | PARTIAL SIGNED | PARTIAL UNSIGNED | SHORTCUT SIGNED | SHORTCUT UNSIGNED |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 466 (233) / 0 (0) | 188 (94) / 0 (0) | 12 (8) / 0 (0) | 0 (0) / 0 (0) |
| Q2 | ADAPTED | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 466 (233) / 0 (0) | 188 (94) / 0 (0) | 4 (4) / 0 (0) | 0 (0) / 0 (0) |
| Q2 | EARLY_WITHDRAWAL | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 3 (3) / 0 (0) | 0 (0) / 0 (0) |
| Q2 | LATE_WITHDRAWAL | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 0 (0) / 0 (0) |
| Q3 | ACUTE | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 52 (26) / 0 (0) | 0 (0) / 0 (0) | 2 (2) / 0 (0) | 0 (0) / 0 (0) |

### Bridge use

| question | state | class | sign | bridge | paths |
|---|---|---|---|---|---|
| Q1 | ACUTE | PARTIAL | SIGNED | AMOUNT_TO_ENTITY | 123 |
| Q2 | ADAPTED | PARTIAL | SIGNED | AMOUNT_TO_ENTITY | 295 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | AMOUNT_TO_ENTITY | 392 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | AMOUNT_TO_ENTITY | 528 |

| bridges on a path | paths |
|---|---|
| AMOUNT_TO_ENTITY | 1338 |
| none | 4453 |

| bridge | distinct bridge steps on reported paths |
|---|---|
| ACTIVITY_MEASURES | 0 |
| ACTIVITY_MARKER | 0 |
| AMOUNT_TO_ENTITY | 13 |

### Paths through cell-population (L3) and circuit (L4) variables

| class | sign | lane | paths | through L3 | through L4 | through both | through L3 or L4, by bridges |
|---|---|---|---|---|---|---|---|
| PARTIAL | SIGNED | HEADLINE | 2080 | 0 | 0 | 0 | {} |
| PARTIAL | SIGNED | BRIDGED | 1338 | 0 | 1034 | 0 | {"AMOUNT_TO_ENTITY": 1034} |
| PARTIAL | SIGNED | MULTI_READOUT | 984 | 0 | 0 | 0 | {} |
| PARTIAL | UNSIGNED | HEADLINE | 945 | 0 | 0 | 0 | {} |
| PARTIAL | UNSIGNED | MULTI_READOUT | 376 | 0 | 0 | 0 | {} |
| SHORTCUT | SIGNED | HEADLINE | 47 | 0 | 0 | 0 | {} |
| SHORTCUT | SIGNED | MULTI_READOUT | 21 | 0 | 0 | 0 | {} |

| level | node on SIGNED paths | paths |
|---|---|---|
| L4 | var:fam:FPLX:DRD|UBERON:0002435|density | 3 |
| L4 | var:uniprot:P08908|UBERON:4450000|level | 72 |
| L4 | var:uniprot:P14416|UBERON:0001873|level | 56 |
| L4 | var:uniprot:P14416|UBERON:0001881|level | 112 |
| L4 | var:uniprot:P14416|UBERON:0001882|level | 112 |
| L4 | var:uniprot:P14416|UBERON:0001883|level | 112 |
| L4 | var:uniprot:P14416|UBERON:0002435|density | 112 |
| L4 | var:uniprot:P14416|UBERON:0005382|level | 112 |
| L4 | var:uniprot:P14416|UBERON:0005383|level | 112 |
| L4 | var:uniprot:P28223|UBERON:0005383|density | 68 |
| L4 | var:uniprot:P28223|UBERON:0012170|density | 68 |
| L4 | var:uniprot:P28223|UBERON:4450000|level | 27 |
| L4 | var:uniprot:P28223|UBERON:8440032|density | 68 |

| class | skipped level | paths |
|---|---|---|
| PARTIAL | L1 | 1034 |
| PARTIAL | L2 | 1074 |
| PARTIAL | L3 | 5723 |
| PARTIAL | L4 | 5723 |
| PARTIAL | L5 | 5723 |
| SHORTCUT | L1 | 68 |
| SHORTCUT | L2 | 68 |
| SHORTCUT | L3 | 68 |
| SHORTCUT | L4 | 68 |
| SHORTCUT | L5 | 68 |

| class | missing level (PARTIAL) | paths |
|---|---|---|
| PARTIAL | L1 | 1034 |
| PARTIAL | L2 | 40 |
| PARTIAL | L3 | 5723 |
| PARTIAL | L4 | 5723 |

| class | question | state | start basis | paths |
|---|---|---|---|---|
| PARTIAL | Q1 | ACUTE | A_SEED | 2453 |
| PARTIAL | Q1 | ACUTE | CHEMBL_MECHANISM | 2453 |
| PARTIAL | Q1 | ACUTE | GTOPDB_ACTION | 2456 |
| PARTIAL | Q2 | ADAPTED | A_SEED | 1860 |
| PARTIAL | Q2 | ADAPTED | CHEMBL_MECHANISM | 1860 |
| PARTIAL | Q2 | ADAPTED | GTOPDB_ACTION | 1861 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | A_SEED | 392 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | CHEMBL_MECHANISM | 392 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | GTOPDB_ACTION | 392 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | A_SEED | 224 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | CHEMBL_MECHANISM | 224 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | GTOPDB_ACTION | 224 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | LASTING_ADAPTATION | 304 |
| PARTIAL | Q3 | ACUTE | TARGET | 104 |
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

| class | question | state | net sign | paths |
|---|---|---|---|---|
| PARTIAL | Q1 | ACUTE | +1 | 1093 |
| PARTIAL | Q1 | ACUTE | -1 | 799 |
| PARTIAL | Q1 | ACUTE | UNKNOWN | 789 |
| PARTIAL | Q2 | ADAPTED | +1 | 834 |
| PARTIAL | Q2 | ADAPTED | -1 | 652 |
| PARTIAL | Q2 | ADAPTED | UNKNOWN | 532 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | +1 | 133 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | -1 | 259 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | +1 | 192 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | -1 | 336 |
| PARTIAL | Q3 | ACUTE | +1 | 56 |
| PARTIAL | Q3 | ACUTE | -1 | 48 |
| SHORTCUT | Q1 | ACUTE | +1 | 15 |
| SHORTCUT | Q1 | ACUTE | -1 | 20 |
| SHORTCUT | Q2 | ADAPTED | +1 | 10 |
| SHORTCUT | Q2 | ADAPTED | -1 | 3 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | +1 | 12 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | -1 | 2 |
| SHORTCUT | Q2 | LATE_WITHDRAWAL | +1 | 1 |
| SHORTCUT | Q3 | ACUTE | +1 | 4 |
| SHORTCUT | Q3 | ACUTE | -1 | 1 |

### Counter-evidence, association context and MULTI_READOUT counts

| class | paths with counter-evidence | steps with | statements | by polarity (step listings) |
|---|---|---|---|---|
| FULL | 0 | 0 | 0 | {} |
| PARTIAL | 867 | 867 | 6 | {"NULL_RESULT": 867} |
| SHORTCUT | 30 | 30 | 21 | {"MIXED": 2, "NULL_RESULT": 52} |

| class | paths with association context | statements | by relation (path listings) |
|---|---|---|---|
| FULL | 0 | 0 | {} |
| PARTIAL | 4674 | 56 | {"BINDS": 7932, "EXPRESSED_IN": 238, "FORMS_COMPLEX": 2193} |
| SHORTCUT | 0 | 0 | {} |

| class | MULTI_READOUT paths | the same, each parent once | MULTI_READOUT statements | parents |
|---|---|---|---|---|
| FULL | 0 | 0 | 0 | 0 |
| PARTIAL | 1360 | 680 | 2 | 1 |
| SHORTCUT | 21 | 17 | 46 | 29 |

### Weakest link (lowest verification, then GATED-cleared before TRAVERSE)

| class | verification | admission | paths |
|---|---|---|---|
| PARTIAL | V1 | CLEARED | 5723 |
| SHORTCUT | V1 | CLEARED | 68 |

### Convergence (Q1 and Q3) and ambiguity (tables with paths)

| class | sign | lane | shared nodes | with opposite signs | Q1 paths at them | the same, each MULTI_READOUT parent once | start-end pairs | pairs with opposite net signs |
|---|---|---|---|---|---|---|---|---|
| PARTIAL | SIGNED | ALL_LANES | 22 | 19 | 12068 | 10965 | 59 | 55 |
| PARTIAL | SIGNED | BRIDGED | 0 | 0 | 0 | 0 | 11 | 11 |
| PARTIAL | SIGNED | HEADLINE | 20 | 17 | 8640 | 8640 | 17 | 17 |
| PARTIAL | SIGNED | MULTI_READOUT | 17 | 17 | 2672 | 1569 | 34 | 30 |
| PARTIAL | UNSIGNED | ALL_LANES | 0 | 0 | 0 | 0 | 24 | 0 |
| PARTIAL | UNSIGNED | HEADLINE | 0 | 0 | 0 | 0 | 8 | 0 |
| PARTIAL | UNSIGNED | MULTI_READOUT | 0 | 0 | 0 | 0 | 16 | 0 |
| SHORTCUT | SIGNED | ALL_LANES | 2 | 2 | 20 | 20 | 62 | 6 |
| SHORTCUT | SIGNED | HEADLINE | 1 | 1 | 14 | 14 | 42 | 5 |
| SHORTCUT | SIGNED | MULTI_READOUT | 1 | 1 | 3 | 3 | 21 | 0 |

### Late withdrawal by start kind

| start kind | class | sign | lane | paths |
|---|---|---|---|---|
| LASTING_ADAPTATION | PARTIAL | SIGNED | BRIDGED | 304 |
| LATE_WITHDRAWAL_STATEMENT | PARTIAL | SIGNED | BRIDGED | 224 |
| LATE_WITHDRAWAL_STATEMENT | SHORTCUT | SIGNED | HEADLINE | 1 |

| start kind | end | paths |
|---|---|---|
| LASTING_ADAPTATION | construct:locomotor-hyperactivity | 304 |
| LATE_WITHDRAWAL_STATEMENT | construct:drug-induced-parkinsonism | 1 |
| LATE_WITHDRAWAL_STATEMENT | construct:locomotor-hyperactivity | 224 |

| lasting-adaptation paths: bridges | paths |
|---|---|
| AMOUNT_TO_ENTITY | 304 |

## Gap register

Start rows 92 (capped searches: 0); adaptations with UNKNOWN reversal: 22; cleared statements of other polarities into a construct: 55 ({"MIXED": 4, "NULL_RESULT": 51}); unmapped readout phrases 827 from 1429 quarantined records.

| question | state | missing transition (stepwise) | starts |
|---|---|---|---|
| Q1 | ACUTE | L0>L1 | 11 |
| Q1 | ACUTE | L3>L4 | 10 |
| Q2 | ADAPTED | L0>L1 | 11 |
| Q2 | ADAPTED | L3>L4 | 10 |
| Q2 | EARLY_WITHDRAWAL | L0>L1 | 21 |
| Q2 | LATE_WITHDRAWAL | L0>L1 | 21 |
| Q2 | LATE_WITHDRAWAL | L4>L5 | 4 |
| Q3 | ACUTE | L0>L1 | 3 |
| Q3 | ACUTE | L3>L4 | 1 |

| question | state | furthest level with skips | starts |
|---|---|---|---|
| Q1 | ACUTE | L0 | 1 |
| Q1 | ACUTE | L4 | 2 |
| Q1 | ACUTE | L6 | 18 |
| Q2 | ADAPTED | L0 | 8 |
| Q2 | ADAPTED | L4 | 1 |
| Q2 | ADAPTED | L6 | 12 |
| Q2 | EARLY_WITHDRAWAL | L0 | 11 |
| Q2 | EARLY_WITHDRAWAL | L6 | 10 |
| Q2 | LATE_WITHDRAWAL | L0 | 19 |
| Q2 | LATE_WITHDRAWAL | L6 | 6 |
| Q3 | ACUTE | L6 | 4 |

| question | state | class | skipped transition | paths |
|---|---|---|---|---|
| Q1 | ACUTE | PARTIAL | L0>L4 | 123 |
| Q1 | ACUTE | PARTIAL | L1>L6 | 20 |
| Q1 | ACUTE | PARTIAL | L2>L6 | 2661 |
| Q1 | ACUTE | SHORTCUT | L0>L6 | 35 |
| Q2 | ADAPTED | PARTIAL | L0>L4 | 295 |
| Q2 | ADAPTED | PARTIAL | L1>L6 | 20 |
| Q2 | ADAPTED | PARTIAL | L2>L6 | 1998 |
| Q2 | ADAPTED | SHORTCUT | L0>L6 | 13 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L0>L4 | 392 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L2>L6 | 392 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | L0>L6 | 14 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L0>L4 | 224 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L2>L6 | 528 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | L0>L6 | 1 |
| Q3 | ACUTE | PARTIAL | L2>L6 | 104 |
| Q3 | ACUTE | SHORTCUT | L0>L6 | 5 |

| question | state | class | missing level | paths |
|---|---|---|---|---|
| Q1 | ACUTE | PARTIAL | L1 | 123 |
| Q1 | ACUTE | PARTIAL | L2 | 20 |
| Q1 | ACUTE | PARTIAL | L3 | 2681 |
| Q1 | ACUTE | PARTIAL | L4 | 2681 |
| Q2 | ADAPTED | PARTIAL | L1 | 295 |
| Q2 | ADAPTED | PARTIAL | L2 | 20 |
| Q2 | ADAPTED | PARTIAL | L3 | 2018 |
| Q2 | ADAPTED | PARTIAL | L4 | 2018 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L1 | 392 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L3 | 392 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L4 | 392 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L1 | 224 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L3 | 528 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L4 | 528 |
| Q3 | ACUTE | PARTIAL | L3 | 104 |
| Q3 | ACUTE | PARTIAL | L4 | 104 |

| late-withdrawal start kind | missing transition (stepwise) | starts |
|---|---|---|
| LASTING_ADAPTATION | L4>L5 | 4 |
| LATE_WITHDRAWAL_STATEMENT | L0>L1 | 21 |

| late-withdrawal start kind | furthest level with skips | starts |
|---|---|---|
| LASTING_ADAPTATION | L6 | 4 |
| LATE_WITHDRAWAL_STATEMENT | L0 | 19 |
| LATE_WITHDRAWAL_STATEMENT | L6 | 2 |

## Interpretation: constructs beside their usable bridge C-terms (for reading only)

| construct | FULL paths | PARTIAL paths | SHORTCUT paths | usable C-terms |
|---|---|---|---|---|
| construct:anxiety-like-arousal | 0 | 680 | 5 | none |
| construct:aversive-internal-state | 0 | 680 | 4 | c:subjective-restlessness M1 |
| construct:drug-induced-parkinsonism | 0 | 0 | 9 | separability endpoint (G1) |
| construct:failed-motor-suppression | 0 | 0 | 3 | c:objective-restless-movement M2 |
| construct:interoceptive-distress | 0 | 0 | 0 | c:subjective-restlessness M3 |
| construct:locomotor-hyperactivity | 0 | 4363 | 26 | c:objective-restless-movement M1 |
| construct:movement-feedback-relief | 0 | 0 | 0 | c:relief-by-movement M1 |
| construct:movement-negative-reinforcement | 0 | 0 | 0 | none |
| construct:orofacial-dyskinesia | 0 | 0 | 8 | separability endpoint (G10) |
| construct:prediction-mismatch-reduction | 0 | 0 | 0 | none |
| construct:repetitive-motor-output | 0 | 0 | 13 | c:objective-restless-movement M3 |
| construct:rhythmic-motion-calming | 0 | 0 | 0 | c:relief-by-movement M4 |
| construct:urge-to-move-at-rest-circadian | 0 | 0 | 0 | separability endpoint (G11) |
<!-- END GENERATED -->
