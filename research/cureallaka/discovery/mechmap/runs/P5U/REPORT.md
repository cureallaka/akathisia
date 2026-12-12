# Mechanism Map P5u: engine v5 (populations and regions read as their activity in every step), one exploratory run on store r3e (EXPLORATORY)

## What the map connects, and where it breaks (prose; every number is in the generated block)

Engine v5 reads a bare cell population or region, and a population's activity measured in a region, as that population's
or region's activity in every step; the region stays as the step's context and the population is the step's place.
Store r3e adds P3e's circuit papers, its re-rendered items and necessity findings mapped to constructs.
Signed paths now pass through cell-population variables, without bridges as well as with them: medium spiny neurons into
locomotor hyperactivity in the headline tables, and direct-pathway medium spiny neurons into locomotor hyperactivity, the
aversive internal state and repetitive motor output, mostly through bridges. Indirect-pathway neurons sit on only a few.
Signed paths through a region's activity (lateral globus pallidus, subthalamic nucleus, striatum) reach mostly drug-induced
parkinsonism and locomotor hyperactivity, and almost all of them rest on the activity-marker bridge. No unbridged signed
path reaches the circuit level; signed paths through both levels exist only with a bridge, and no signed path is FULL.
FULL paths now exist, all unsigned. Haloperidol's c-Fos rise in indirect-pathway neurons does join the bare population's
contributions to constructs, but its start hit the path cap, so those paths are not in these tables (logged in the brief).
Late withdrawal still reaches constructs through the amount bridge, one shortcut excepted. Most signed paths, late
withdrawal's among them,
end through a necessity finding, mostly in the MULTI_READOUT lanes; no sufficiency finding cleared the gate.

Caveats. EXPLORATORY: no nulls, no time slice and no gate queries; nothing here is V-B, V-C or V-D, and nothing is ranked.
R3 reads titles and abstracts, and the registered query decided what was read. "Activity of" a bare population or region
is a reading of the statement, not its words; a necessity finding is read as a contribution to the construct. A bridge is
an assumption, not a statement. A capped start's tables are incomplete, so counts here are not frequencies. A PARTIAL
path's missing levels are gaps in what was read, not evidence that those levels play no part. MULTI_READOUT paths read
one finding as several constructs and are counted once per finding. Seat S decides some items with J1 alone. Nothing
here is evidence of a mechanism in people. The engine's readings of rules the registry left open are logged in the brief.

<!-- BEGIN GENERATED (engine/v5/report.py) -->
All tables: label EXPLORATORY. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. Paths are filed by class (FULL, PARTIAL, SHORTCUT), sign (SIGNED: net sign +1 or -1; UNSIGNED) and lane (HEADLINE: no bridge and a construct step resting on a statement read as one construct; BRIDGED; MULTI_READOUT; BRIDGED_MULTI_READOUT), 24 tables, never mixed. A bridge is an assumption, not a statement.

Engine v5 reads a bare cell population or region, and a population's activity in a region, as that population's or region's activity in every step: a reading of the statement, listed on each path. Marker genes: those the P5V proxy review accepted (uniprot:P01100, uniprot:P17275, uniprot:P18146, uniprot:P22736, uniprot:P53539, uniprot:Q7LC44); no review in this run.

## Starts by basis (pass 1)

Start sources: ChEMBL mechanisms in store v3; Guide to PHARMACOLOGY 2026.3 (ODbL; contents CC BY-SA 4.0). Carried verdicts (P5Y and P5Z and P5V): {"CLEARED": 270, "INSUFFICIENT": 29, "REJECTED": 480}.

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

Candidate paths (enumerated, capped per start and state): 309390 ({"FULL|SIGNED": 0, "FULL|UNSIGNED": 94, "PARTIAL|SIGNED": 268301, "PARTIAL|UNSIGNED": 40946, "SHORTCUT|SIGNED": 49, "SHORTCUT|UNSIGNED": 0}); capped starts 31. GATED statements usable: 36182; with a start-to-end walk within the hop cap: 16063 (by route {"R1-SIGNOR": 1920, "R2": 14143}); queued: 300. Of the reachable, on candidate paths 7427, not on them 8636; on candidate paths but not reachable 0; queued and not on a candidate path 12.

| walk hops | reachable GATED statements | queued |
|---|---|---|
| 3 | 114 | 114 |
| 4 | 2111 | 186 |
| 5 | 6514 | 0 |
| 6 | 4687 | 0 |
| 7 | 2325 | 0 |
| 8 | 312 | 0 |

| route | relation | queued |
|---|---|---|
| R1-SIGNOR | ACTIVATES | 2 |
| R1-SIGNOR | INCREASES_AMOUNT | 2 |
| R1-SIGNOR | INHIBITS | 1 |
| R2 | ACTIVATES | 174 |
| R2 | DECREASES_AMOUNT | 6 |
| R2 | INCREASES_AMOUNT | 20 |
| R2 | INHIBITS | 95 |

## On-demand judging

Queued 300, judged 300, not judged 0 ({}); arbiter calls 34; verdicts carried from P5Y and P5Z and P5V: {"CLEARED": 270, "INSUFFICIENT": 29, "REJECTED": 480}; cleared with an S answer 0; CLEARED statements used in pass 2 (R3 and on-demand): 1354.

| route | text kind | final state | statements |
|---|---|---|---|
| R1-SIGNOR | ABSTRACT | CLEARED | 1 |
| R1-SIGNOR | ABSTRACT | INSUFFICIENT | 1 |
| R1-SIGNOR | ABSTRACT | REJECTED | 2 |
| R1-SIGNOR | SENTENCE | REJECTED | 1 |
| R2 | SENTENCE | CLEARED | 143 |
| R2 | SENTENCE | REJECTED | 152 |

Spend (seat prices): $3.669241 of the $5 cap (box A11).

| phase | calls | cost USD (seat prices) | OpenRouter reported USD | void calls |
|---|---|---|---|---|
| proxy-review | 0 | 0 | 0 | 0 |
| judging | 661 | 3.669241 | 3.642728 | 0 |

## Pass 2 (admitted and CLEARED statements only)

Usable statements: 1661 (by admission {"CLEARED": 1354, "COUNTER": 173, "TRAVERSE": 307}; by flag {"CLEARED_J1_J2": 1093, "CLEARED_J1_S": 261, "TRAVERSE": 307}). Bridge steps made: {"ACTIVITY_MARKER": {"steps": 24, "to_node_with_exit": 16}, "AMOUNT_TO_ENTITY": {"steps": 77, "to_node_with_exit": 62}}; statements read under ACTIVITY_MEASURES: {"statements": 27, "usable": 20}; marker genes accepted: uniprot:P01100, uniprot:P17275, uniprot:P18146, uniprot:P22736, uniprot:P53539, uniprot:Q7LC44. Counter-evidence statements (never edges): {"MIXED": 11, "NULL_RESULT": 162}. Association statements (never steps): {"EXPRESSED_IN|CLEARED": 78, "FORMS_COMPLEX|CLEARED": 26}. MULTI_READOUT statements usable 143 from 94 parents.

| excluded because | statements |
|---|---|
| CLAIM_TYPE | 7047 |
| VERIFICATION | 83907 |
| RETIRED_SIGNOR_ACTIVE_FORM | 5640 |
| POLARITY | 171 |
| SCOPE | 8284 |
| R2_NOT_ADMITTED | 3384 |
| R3_NOT_CLEARED | 539 |
| GATED_NOT_CLEARED | 44321 |

### Paths per question, state, class and sign: without bridges / with bridges (construct step read as one construct)

| question | state | FULL SIGNED | FULL UNSIGNED | PARTIAL SIGNED | PARTIAL UNSIGNED | SHORTCUT SIGNED | SHORTCUT UNSIGNED |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | 0 / 0 | 3232 / 513 | 4722 / 24566 | 2346 / 24906 | 19 / 0 | 0 / 0 |
| Q2 | ADAPTED | 0 / 0 | 3304 / 487 | 7041 / 1146 | 4149 / 362 | 8 / 0 | 0 / 0 |
| Q2 | EARLY_WITHDRAWAL | 0 / 0 | 0 / 0 | 0 / 1331 | 0 / 40 | 11 / 0 | 0 / 0 |
| Q2 | LATE_WITHDRAWAL | 0 / 0 | 0 / 0 | 0 / 2575 | 0 / 20 | 1 / 0 | 0 / 0 |
| Q3 | ACUTE | 0 / 0 | 297 / 130 | 259 / 3603 | 0 / 2862 | 3 / 0 | 0 / 0 |

### MULTI_READOUT tables (one finding read as several constructs): without / with bridges, paths (each parent finding once)

| question | state | FULL SIGNED | FULL UNSIGNED | PARTIAL SIGNED | PARTIAL UNSIGNED | SHORTCUT SIGNED | SHORTCUT UNSIGNED |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | 0 (0) / 0 (0) | 291 (246) / 293 (248) | 19292 (19176) / 7019 (6841) | 8292 (8183) / 4984 (4477) | 10 (8) / 0 (0) | 0 (0) / 0 (0) |
| Q2 | ADAPTED | 0 (0) / 0 (0) | 523 (476) / 523 (476) | 43252 (43131) / 13370 (13370) | 24432 (24333) / 1360 (1341) | 3 (3) / 0 (0) | 0 (0) / 0 (0) |
| Q2 | EARLY_WITHDRAWAL | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 0 (0) / 15530 (15530) | 0 (0) / 28 (24) | 3 (3) / 0 (0) | 0 (0) / 0 (0) |
| Q2 | LATE_WITHDRAWAL | 0 (0) / 0 (0) | 0 (0) / 0 (0) | 0 (0) / 47391 (47391) | 0 (0) / 14 (12) | 0 (0) / 0 (0) | 0 (0) / 0 (0) |
| Q3 | ACUTE | 0 (0) / 0 (0) | 52 (47) / 54 (49) | 1277 (1246) / 645 (576) | 0 (0) / 838 (741) | 2 (2) / 0 (0) | 0 (0) / 0 (0) |

### Bridge use

| question | state | class | sign | bridge | paths |
|---|---|---|---|---|---|
| Q1 | ACUTE | FULL | UNSIGNED | ACTIVITY_MARKER | 19 |
| Q1 | ACUTE | FULL | UNSIGNED | ACTIVITY_MEASURES | 787 |
| Q1 | ACUTE | PARTIAL | SIGNED | ACTIVITY_MARKER | 25625 |
| Q1 | ACUTE | PARTIAL | SIGNED | ACTIVITY_MEASURES | 9251 |
| Q1 | ACUTE | PARTIAL | SIGNED | AMOUNT_TO_ENTITY | 5766 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | ACTIVITY_MARKER | 28682 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | ACTIVITY_MEASURES | 7875 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | AMOUNT_TO_ENTITY | 680 |
| Q2 | ADAPTED | FULL | UNSIGNED | ACTIVITY_MEASURES | 1010 |
| Q2 | ADAPTED | PARTIAL | SIGNED | ACTIVITY_MEASURES | 291 |
| Q2 | ADAPTED | PARTIAL | SIGNED | AMOUNT_TO_ENTITY | 14327 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | ACTIVITY_MEASURES | 407 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | AMOUNT_TO_ENTITY | 1363 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | ACTIVITY_MEASURES | 6 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | AMOUNT_TO_ENTITY | 16861 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | ACTIVITY_MEASURES | 46 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | AMOUNT_TO_ENTITY | 68 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | ACTIVITY_MEASURES | 3 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | AMOUNT_TO_ENTITY | 49966 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | ACTIVITY_MEASURES | 23 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | AMOUNT_TO_ENTITY | 34 |
| Q3 | ACUTE | FULL | UNSIGNED | ACTIVITY_MARKER | 17 |
| Q3 | ACUTE | FULL | UNSIGNED | ACTIVITY_MEASURES | 167 |
| Q3 | ACUTE | PARTIAL | SIGNED | ACTIVITY_MARKER | 4067 |
| Q3 | ACUTE | PARTIAL | SIGNED | ACTIVITY_MEASURES | 2794 |
| Q3 | ACUTE | PARTIAL | SIGNED | AMOUNT_TO_ENTITY | 91 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | ACTIVITY_MARKER | 3700 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | ACTIVITY_MEASURES | 815 |

| bridges on a path | paths |
|---|---|
| ACTIVITY_MARKER | 42347 |
| ACTIVITY_MARKER+ACTIVITY_MEASURES | 19763 |
| ACTIVITY_MEASURES | 3324 |
| ACTIVITY_MEASURES+AMOUNT_TO_ENTITY | 388 |
| AMOUNT_TO_ENTITY | 88768 |
| none | 122821 |

| bridge | distinct bridge steps on reported paths |
|---|---|
| ACTIVITY_MEASURES | 4 |
| ACTIVITY_MARKER | 6 |
| AMOUNT_TO_ENTITY | 13 |

### Paths through cell-population (L3) and circuit (L4) variables

| class | sign | lane | paths | through L3 | through L4 | through both | through L3 or L4, by bridges |
|---|---|---|---|---|---|---|---|
| FULL | UNSIGNED | HEADLINE | 6833 | 6833 | 6833 | 6833 | {"none": 6833} |
| FULL | UNSIGNED | BRIDGED | 1130 | 1130 | 1130 | 1130 | {"ACTIVITY_MARKER": 36, "ACTIVITY_MEASURES": 1094} |
| FULL | UNSIGNED | MULTI_READOUT | 866 | 866 | 866 | 866 | {"none": 866} |
| FULL | UNSIGNED | BRIDGED_MULTI_READOUT | 870 | 870 | 870 | 870 | {"ACTIVITY_MEASURES": 870} |
| PARTIAL | SIGNED | HEADLINE | 12022 | 5456 | 0 | 0 | {"none": 5456} |
| PARTIAL | SIGNED | BRIDGED | 33221 | 3364 | 28502 | 541 | {"ACTIVITY_MARKER": 18025, "ACTIVITY_MARKER+ACTIVITY_MEASURES": 9360, "ACTIVITY_MEASURES": 467, "ACTIVITY_MEASURES+AMOUNT_TO_ENTITY": 207, "AMOUNT_TO_ENTITY": 3266} |
| PARTIAL | SIGNED | MULTI_READOUT | 63821 | 0 | 0 | 0 | {} |
| PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | 83955 | 5 | 46291 | 3 | {"ACTIVITY_MARKER": 2, "ACTIVITY_MARKER+ACTIVITY_MEASURES": 2305, "ACTIVITY_MEASURES": 6, "AMOUNT_TO_ENTITY": 43980} |
| PARTIAL | UNSIGNED | HEADLINE | 6495 | 3141 | 273 | 266 | {"none": 3148} |
| PARTIAL | UNSIGNED | BRIDGED | 28190 | 2231 | 26676 | 717 | {"ACTIVITY_MARKER": 21154, "ACTIVITY_MARKER+ACTIVITY_MEASURES": 5945, "ACTIVITY_MEASURES": 694, "ACTIVITY_MEASURES+AMOUNT_TO_ENTITY": 105, "AMOUNT_TO_ENTITY": 292} |
| PARTIAL | UNSIGNED | MULTI_READOUT | 32724 | 117 | 120 | 117 | {"none": 120} |
| PARTIAL | UNSIGNED | BRIDGED_MULTI_READOUT | 7224 | 322 | 7224 | 322 | {"ACTIVITY_MARKER": 3130, "ACTIVITY_MARKER+ACTIVITY_MEASURES": 2153, "ACTIVITY_MEASURES": 193, "ACTIVITY_MEASURES+AMOUNT_TO_ENTITY": 76, "AMOUNT_TO_ENTITY": 1672} |
| SHORTCUT | SIGNED | HEADLINE | 42 | 0 | 0 | 0 | {} |
| SHORTCUT | SIGNED | MULTI_READOUT | 18 | 0 | 0 | 0 | {} |

| level | node on SIGNED paths | paths |
|---|---|---|
| L3 | var:CL:0000540|CL:0000540|activity | 6 |
| L3 | var:CL:0000700|CL:0000700|activity | 6 |
| L3 | var:CL:1001474|CL:1001474|activity | 5558 |
| L3 | var:CL:4023026|CL:4023026|activity | 3248 |
| L3 | var:CL:4023029|CL:4023029|activity | 15 |
| L3 | var:uniprot:P01100|CL:4023026|level | 2356 |
| L3 | var:uniprot:P01100|CL:4023029|expression | 15 |
| L4 | var:UBERON:0001906|UBERON:0001906|activity | 5949 |
| L4 | var:UBERON:0002435|UBERON:0002435|activity | 6991 |
| L4 | var:UBERON:0002476|UBERON:0002476|activity | 27335 |
| L4 | var:UBERON:0010011|UBERON:0010011|activity | 492 |
| L4 | var:fam:FPLX:CREB|UBERON:0001882|level | 1 |
| L4 | var:uniprot:P01100|UBERON:0002435|expression | 3496 |
| L4 | var:uniprot:P01100|UBERON:0002435|level | 7 |
| L4 | var:uniprot:P01100|UBERON:0002476|expression | 20337 |
| L4 | var:uniprot:P08908|UBERON:4450000|level | 42 |
| L4 | var:uniprot:P14416|UBERON:0001882|level | 3066 |
| L4 | var:uniprot:P14416|UBERON:0002435|density | 14136 |
| L4 | var:uniprot:P14416|UBERON:0005382|level | 6900 |
| L4 | var:uniprot:P14416|UBERON:0005383|level | 9793 |
| L4 | var:uniprot:P18146|UBERON:0002435|expression | 3481 |
| L4 | var:uniprot:P23560|UBERON:0000451|expression | 1423 |
| L4 | var:uniprot:P23560|UBERON:0001882|expression | 1957 |
| L4 | var:uniprot:P28223|UBERON:0012170|density | 4877 |
| L4 | var:uniprot:P28223|UBERON:4450000|level | 2383 |
| L4 | var:uniprot:P28223|UBERON:8440032|density | 2967 |

| class | skipped level | paths |
|---|---|---|
| FULL | L5 | 9699 |
| PARTIAL | L1 | 45303 |
| PARTIAL | L2 | 45885 |
| PARTIAL | L3 | 254080 |
| PARTIAL | L4 | 207639 |
| PARTIAL | L5 | 267652 |
| SHORTCUT | L1 | 60 |
| SHORTCUT | L2 | 60 |
| SHORTCUT | L3 | 60 |
| SHORTCUT | L4 | 60 |
| SHORTCUT | L5 | 60 |

| class | missing level (PARTIAL) | paths |
|---|---|---|
| PARTIAL | L1 | 45303 |
| PARTIAL | L2 | 1195 |
| PARTIAL | L3 | 253016 |
| PARTIAL | L4 | 207639 |

| class | question | state | start basis | paths |
|---|---|---|---|---|
| FULL | Q1 | ACUTE | A_SEED | 3477 |
| FULL | Q1 | ACUTE | CHEMBL_MECHANISM | 3477 |
| FULL | Q1 | ACUTE | GTOPDB_ACTION | 3862 |
| FULL | Q2 | ADAPTED | A_SEED | 3553 |
| FULL | Q2 | ADAPTED | CHEMBL_MECHANISM | 3553 |
| FULL | Q2 | ADAPTED | GTOPDB_ACTION | 4375 |
| FULL | Q3 | ACUTE | TARGET | 533 |
| PARTIAL | Q1 | ACUTE | A_SEED | 76516 |
| PARTIAL | Q1 | ACUTE | CHEMBL_MECHANISM | 76516 |
| PARTIAL | Q1 | ACUTE | GTOPDB_ACTION | 86594 |
| PARTIAL | Q2 | ADAPTED | A_SEED | 76440 |
| PARTIAL | Q2 | ADAPTED | CHEMBL_MECHANISM | 76440 |
| PARTIAL | Q2 | ADAPTED | GTOPDB_ACTION | 85574 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | A_SEED | 16929 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | CHEMBL_MECHANISM | 16929 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | GTOPDB_ACTION | 16929 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | A_SEED | 10000 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | CHEMBL_MECHANISM | 10000 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | GTOPDB_ACTION | 10000 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | LASTING_ADAPTATION | 40000 |
| PARTIAL | Q3 | ACUTE | GTOPDB_ACTION | 17 |
| PARTIAL | Q3 | ACUTE | TARGET | 9467 |
| SHORTCUT | Q1 | ACUTE | A_SEED | 6 |
| SHORTCUT | Q1 | ACUTE | CHEMBL_MECHANISM | 6 |
| SHORTCUT | Q1 | ACUTE | GTOPDB_ACTION | 29 |
| SHORTCUT | Q2 | ADAPTED | A_SEED | 7 |
| SHORTCUT | Q2 | ADAPTED | CHEMBL_MECHANISM | 7 |
| SHORTCUT | Q2 | ADAPTED | GTOPDB_ACTION | 11 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | A_SEED | 7 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | CHEMBL_MECHANISM | 7 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | GTOPDB_ACTION | 14 |
| SHORTCUT | Q2 | LATE_WITHDRAWAL | GTOPDB_ACTION | 1 |
| SHORTCUT | Q3 | ACUTE | GTOPDB_ACTION | 5 |

| class | question | state | net sign | paths |
|---|---|---|---|---|
| FULL | Q1 | ACUTE | UNKNOWN | 4329 |
| FULL | Q2 | ADAPTED | UNKNOWN | 4837 |
| FULL | Q3 | ACUTE | UNKNOWN | 533 |
| PARTIAL | Q1 | ACUTE | +1 | 29084 |
| PARTIAL | Q1 | ACUTE | -1 | 26515 |
| PARTIAL | Q1 | ACUTE | UNKNOWN | 40528 |
| PARTIAL | Q2 | ADAPTED | +1 | 36557 |
| PARTIAL | Q2 | ADAPTED | -1 | 28252 |
| PARTIAL | Q2 | ADAPTED | UNKNOWN | 30303 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | +1 | 5466 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | -1 | 11395 |
| PARTIAL | Q2 | EARLY_WITHDRAWAL | UNKNOWN | 68 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | +1 | 16509 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | -1 | 33457 |
| PARTIAL | Q2 | LATE_WITHDRAWAL | UNKNOWN | 34 |
| PARTIAL | Q3 | ACUTE | +1 | 3186 |
| PARTIAL | Q3 | ACUTE | -1 | 2598 |
| PARTIAL | Q3 | ACUTE | UNKNOWN | 3700 |
| SHORTCUT | Q1 | ACUTE | +1 | 13 |
| SHORTCUT | Q1 | ACUTE | -1 | 16 |
| SHORTCUT | Q2 | ADAPTED | +1 | 9 |
| SHORTCUT | Q2 | ADAPTED | -1 | 2 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | +1 | 12 |
| SHORTCUT | Q2 | EARLY_WITHDRAWAL | -1 | 2 |
| SHORTCUT | Q2 | LATE_WITHDRAWAL | +1 | 1 |
| SHORTCUT | Q3 | ACUTE | +1 | 4 |
| SHORTCUT | Q3 | ACUTE | -1 | 1 |

### Counter-evidence, association context and MULTI_READOUT counts

| class | paths with counter-evidence | steps with | statements | by polarity (step listings) |
|---|---|---|---|---|
| FULL | 0 | 0 | 0 | {} |
| PARTIAL | 90255 | 90255 | 8 | {"NULL_RESULT": 90255} |
| SHORTCUT | 25 | 25 | 21 | {"MIXED": 2, "NULL_RESULT": 40} |

| class | paths with association context | statements | by relation (path listings) |
|---|---|---|---|
| FULL | 9699 | 52 | {"BINDS": 5832, "EXPRESSED_IN": 49793, "FORMS_COMPLEX": 3892} |
| PARTIAL | 141487 | 72 | {"BINDS": 149879, "EXPRESSED_IN": 110324, "FORMS_COMPLEX": 33993} |
| SHORTCUT | 0 | 0 | {} |

| class | MULTI_READOUT paths | the same, each parent once | MULTI_READOUT statements | parents |
|---|---|---|---|---|
| FULL | 1736 | 1542 | 3 | 2 |
| PARTIAL | 187724 | 186372 | 14 | 10 |
| SHORTCUT | 18 | 16 | 49 | 30 |

### Weakest link (lowest verification, then GATED-cleared before TRAVERSE)

| class | verification | admission | paths |
|---|---|---|---|
| FULL | V1 | CLEARED | 9699 |
| PARTIAL | V1 | CLEARED | 267652 |
| SHORTCUT | V1 | CLEARED | 60 |

### Convergence (Q1 and Q3) and ambiguity (tables with paths)

| class | sign | lane | shared nodes | with opposite signs | Q1 paths at them | the same, each MULTI_READOUT parent once | start-end pairs | pairs with opposite net signs |
|---|---|---|---|---|---|---|---|---|
| FULL | UNSIGNED | ALL_LANES | 36 | 22 | 33402 | 32786 | 91 | 0 |
| FULL | UNSIGNED | BRIDGED | 24 | 13 | 4008 | 4008 | 51 | 0 |
| FULL | UNSIGNED | BRIDGED_MULTI_READOUT | 23 | 11 | 2289 | 1981 | 60 | 0 |
| FULL | UNSIGNED | HEADLINE | 31 | 20 | 24832 | 24832 | 51 | 0 |
| FULL | UNSIGNED | MULTI_READOUT | 23 | 11 | 2273 | 1965 | 60 | 0 |
| PARTIAL | SIGNED | ALL_LANES | 187 | 187 | 575278 | 573032 | 124 | 103 |
| PARTIAL | SIGNED | BRIDGED | 176 | 174 | 263710 | 263710 | 88 | 66 |
| PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | 171 | 171 | 62531 | 61133 | 57 | 46 |
| PARTIAL | SIGNED | HEADLINE | 41 | 41 | 37247 | 37247 | 36 | 32 |
| PARTIAL | SIGNED | MULTI_READOUT | 169 | 169 | 193521 | 192853 | 40 | 34 |
| PARTIAL | UNSIGNED | ALL_LANES | 164 | 37 | 339559 | 335438 | 135 | 0 |
| PARTIAL | UNSIGNED | BRIDGED | 161 | 37 | 221328 | 221328 | 80 | 0 |
| PARTIAL | UNSIGNED | BRIDGED_MULTI_READOUT | 35 | 28 | 42258 | 38471 | 87 | 0 |
| PARTIAL | UNSIGNED | HEADLINE | 0 | 0 | 0 | 0 | 57 | 0 |
| PARTIAL | UNSIGNED | MULTI_READOUT | 0 | 0 | 0 | 0 | 64 | 0 |
| SHORTCUT | SIGNED | ALL_LANES | 3 | 2 | 18 | 18 | 56 | 4 |
| SHORTCUT | SIGNED | HEADLINE | 1 | 1 | 12 | 12 | 39 | 3 |
| SHORTCUT | SIGNED | MULTI_READOUT | 2 | 1 | 3 | 3 | 18 | 0 |

### Late withdrawal by start kind

| start kind | class | sign | lane | paths |
|---|---|---|---|---|
| LASTING_ADAPTATION | PARTIAL | SIGNED | BRIDGED | 1896 |
| LASTING_ADAPTATION | PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | 38104 |
| LATE_WITHDRAWAL_STATEMENT | PARTIAL | SIGNED | BRIDGED | 679 |
| LATE_WITHDRAWAL_STATEMENT | PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | 9287 |
| LATE_WITHDRAWAL_STATEMENT | PARTIAL | UNSIGNED | BRIDGED | 20 |
| LATE_WITHDRAWAL_STATEMENT | PARTIAL | UNSIGNED | BRIDGED_MULTI_READOUT | 14 |
| LATE_WITHDRAWAL_STATEMENT | SHORTCUT | SIGNED | HEADLINE | 1 |

| start kind | end | paths |
|---|---|---|
| LASTING_ADAPTATION | construct:locomotor-hyperactivity | 1896 |
| LASTING_ADAPTATION | construct:repetitive-motor-output | 38104 |
| LATE_WITHDRAWAL_STATEMENT | construct:aversive-internal-state | 6 |
| LATE_WITHDRAWAL_STATEMENT | construct:drug-induced-parkinsonism | 1 |
| LATE_WITHDRAWAL_STATEMENT | construct:failed-motor-suppression | 2 |
| LATE_WITHDRAWAL_STATEMENT | construct:locomotor-hyperactivity | 694 |
| LATE_WITHDRAWAL_STATEMENT | construct:repetitive-motor-output | 9298 |

| lasting-adaptation paths: bridges | paths |
|---|---|
| AMOUNT_TO_ENTITY | 40000 |

### Paths through populations and regions

Statement ends read under engine-x-v5 (rule, side, admission): {"BARE_AS_ACTIVITY|object|CLEARED": 101, "BARE_AS_ACTIVITY|object|COUNTER": 1, "BARE_AS_ACTIVITY|subject|CLEARED": 141, "BARE_AS_ACTIVITY|subject|COUNTER": 4, "POPULATION_IN_REGION|object|CLEARED": 67, "POPULATION_IN_REGION|object|COUNTER": 21, "POPULATION_IN_REGION|subject|CLEARED": 9, "POPULATION_IN_REGION|subject|COUNTER": 2}; statements whose place rule takes the population as the place: 137 (usable 38). A reading is not a bridge and never changes a lane. Over all tables: {"paths": 277411, "sn_flagged": 215324, "through_both": 11126, "through_population": 24335, "through_region_activity": 69712, "with_reading": 71865}; paths with a step resting only on read statements: 70642.

| question | state | class | sign | lane | paths | through population | through region activity | through both | sn flagged | with reading |
|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED | 513 | 513 | 513 | 513 | 96 | 513 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED_MULTI_READOUT | 293 | 293 | 293 | 293 | 0 | 293 |
| Q1 | ACUTE | FULL | UNSIGNED | HEADLINE | 3232 | 3232 | 3232 | 3232 | 1543 | 3232 |
| Q1 | ACUTE | FULL | UNSIGNED | MULTI_READOUT | 291 | 291 | 291 | 291 | 0 | 291 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED | 24566 | 2770 | 21648 | 2 | 10308 | 17208 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | 7019 | 5 | 1745 | 3 | 5272 | 1746 |
| Q1 | ACUTE | PARTIAL | SIGNED | HEADLINE | 4722 | 2420 | 0 | 0 | 3309 | 2420 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 24906 | 1809 | 23590 | 493 | 9144 | 21683 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED_MULTI_READOUT | 4984 | 172 | 4616 | 172 | 368 | 4616 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | HEADLINE | 2346 | 1324 | 210 | 203 | 1526 | 1331 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT | 8292 | 81 | 84 | 81 | 8038 | 84 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED | 487 | 487 | 487 | 487 | 58 | 487 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED_MULTI_READOUT | 523 | 523 | 523 | 523 | 0 | 523 |
| Q2 | ADAPTED | FULL | UNSIGNED | HEADLINE | 3304 | 3304 | 3304 | 3304 | 476 | 3304 |
| Q2 | ADAPTED | FULL | UNSIGNED | MULTI_READOUT | 523 | 523 | 523 | 523 | 0 | 523 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED | 1146 | 359 | 0 | 0 | 299 | 359 |
| Q2 | ADAPTED | PARTIAL | SIGNED | HEADLINE | 7041 | 2882 | 0 | 0 | 4390 | 2882 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED | 362 | 362 | 164 | 164 | 110 | 362 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED_MULTI_READOUT | 1360 | 108 | 108 | 108 | 1252 | 108 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | HEADLINE | 4149 | 1817 | 63 | 63 | 2482 | 1817 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT | 24432 | 36 | 36 | 36 | 24216 | 36 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 1331 | 10 | 0 | 0 | 172 | 10 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 40 | 40 | 40 | 40 | 10 | 40 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED_MULTI_READOUT | 28 | 28 | 28 | 28 | 0 | 28 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 2575 | 5 | 0 | 0 | 2 | 5 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 20 | 20 | 20 | 20 | 5 | 20 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED_MULTI_READOUT | 14 | 14 | 14 | 14 | 0 | 14 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED | 130 | 130 | 130 | 130 | 41 | 130 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED_MULTI_READOUT | 54 | 54 | 54 | 54 | 0 | 54 |
| Q3 | ACUTE | FULL | UNSIGNED | HEADLINE | 297 | 297 | 297 | 297 | 130 | 297 |
| Q3 | ACUTE | FULL | UNSIGNED | MULTI_READOUT | 52 | 52 | 52 | 52 | 0 | 52 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED | 3603 | 220 | 3381 | 0 | 1326 | 2977 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | 645 | 0 | 566 | 0 | 79 | 566 |
| Q3 | ACUTE | PARTIAL | SIGNED | HEADLINE | 259 | 154 | 0 | 0 | 160 | 154 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 2862 | 0 | 2862 | 0 | 936 | 2862 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED_MULTI_READOUT | 838 | 0 | 838 | 0 | 0 | 838 |

| class | sign | population (cell-population variable on a path) | paths |
|---|---|---|---|
| FULL | UNSIGNED | CL:1001474 | 9625 |
| FULL | UNSIGNED | CL:4023026 | 74 |
| PARTIAL | SIGNED | CL:0000540 | 6 |
| PARTIAL | SIGNED | CL:0000700 | 6 |
| PARTIAL | SIGNED | CL:1001474 | 5558 |
| PARTIAL | SIGNED | CL:4023026 | 3248 |
| PARTIAL | SIGNED | CL:4023029 | 15 |
| PARTIAL | UNSIGNED | CL:0000540 | 285 |
| PARTIAL | UNSIGNED | CL:0000700 | 230 |
| PARTIAL | UNSIGNED | CL:1001474 | 3772 |
| PARTIAL | UNSIGNED | CL:4023026 | 1757 |
| PARTIAL | UNSIGNED | CL:4023029 | 42 |

| class | sign | region (its activity on a path) | paths |
|---|---|---|---|
| FULL | UNSIGNED | UBERON:0001906 | 3598 |
| FULL | UNSIGNED | UBERON:0001966 | 1034 |
| FULL | UNSIGNED | UBERON:0002142 | 1034 |
| FULL | UNSIGNED | UBERON:0002435 | 72 |
| FULL | UNSIGNED | UBERON:0002476 | 8955 |
| FULL | UNSIGNED | UBERON:0010011 | 388 |
| PARTIAL | SIGNED | UBERON:0001906 | 5949 |
| PARTIAL | SIGNED | UBERON:0002435 | 6991 |
| PARTIAL | SIGNED | UBERON:0002476 | 27335 |
| PARTIAL | SIGNED | UBERON:0010011 | 492 |
| PARTIAL | UNSIGNED | UBERON:0001906 | 14595 |
| PARTIAL | UNSIGNED | UBERON:0001966 | 2159 |
| PARTIAL | UNSIGNED | UBERON:0002043 | 82 |
| PARTIAL | UNSIGNED | UBERON:0002142 | 2159 |
| PARTIAL | UNSIGNED | UBERON:0002435 | 16712 |
| PARTIAL | UNSIGNED | UBERON:0002476 | 32066 |
| PARTIAL | UNSIGNED | UBERON:0010011 | 1324 |

| class | sign | reading | paths |
|---|---|---|---|
| FULL | UNSIGNED | BARE_AS_ACTIVITY | 9699 |
| FULL | UNSIGNED | POPULATION_IN_REGION | 4686 |
| PARTIAL | SIGNED | BARE_AS_ACTIVITY | 27514 |
| PARTIAL | SIGNED | POPULATION_IN_REGION | 4211 |
| PARTIAL | UNSIGNED | BARE_AS_ACTIVITY | 33428 |
| PARTIAL | UNSIGNED | POPULATION_IN_REGION | 3214 |

### Constructs: the populations and regions their SIGNED paths pass through

| construct | SIGNED paths | through a population | through a region's activity | populations (paths) | regions (paths) | by question, state, class, lane |
|---|---|---|---|---|---|---|
| construct:anxiety-like-arousal | 273 | 1 | 0 | {"CL:4023029": 1} | {} | {"Q1|ACUTE|PARTIAL|BRIDGED": 1} |
| construct:aversive-internal-state | 1086 | 816 | 0 | {"CL:0000540": 3, "CL:0000700": 2, "CL:4023026": 812, "CL:4023029": 2} | {} | {"Q1|ACUTE|PARTIAL|BRIDGED": 651, "Q1|ACUTE|PARTIAL|HEADLINE": 3, "Q2|ADAPTED|PARTIAL|BRIDGED": 97, "Q2|EARLY_WITHDRAWAL|PARTIAL|BRIDGED": 2, "Q2|LATE_WITHDRAWAL|PARTIAL|BRIDGED": 1, "Q3|ACUTE|PARTIAL|BRIDGED": 62} |
| construct:drug-induced-parkinsonism | 12525 | 1 | 12515 | {"CL:4023029": 1} | {"UBERON:0001906": 1819, "UBERON:0002435": 3251, "UBERON:0002476": 12514} | {"Q1|ACUTE|PARTIAL|BRIDGED": 10824, "Q3|ACUTE|PARTIAL|BRIDGED": 1691} |
| construct:failed-motor-suppression | 251 | 2 | 246 | {"CL:4023029": 2} | {"UBERON:0001906": 246, "UBERON:0002435": 51, "UBERON:0002476": 245, "UBERON:0010011": 246} | {"Q1|ACUTE|PARTIAL|BRIDGED": 1, "Q1|ACUTE|PARTIAL|BRIDGED_MULTI_READOUT": 177, "Q3|ACUTE|PARTIAL|BRIDGED_MULTI_READOUT": 69} |
| construct:locomotor-hyperactivity | 28746 | 7190 | 12760 | {"CL:0000540": 3, "CL:0000700": 4, "CL:1001474": 5558, "CL:4023026": 1624, "CL:4023029": 5} | {"UBERON:0001906": 2065, "UBERON:0002435": 3302, "UBERON:0002476": 12758, "UBERON:0010011": 246} | {"Q1|ACUTE|PARTIAL|BRIDGED": 12289, "Q1|ACUTE|PARTIAL|BRIDGED_MULTI_READOUT": 177, "Q1|ACUTE|PARTIAL|HEADLINE": 2417, "Q2|ADAPTED|PARTIAL|BRIDGED": 165, "Q2|ADAPTED|PARTIAL|HEADLINE": 2882, "Q2|EARLY_WITHDRAWAL|PARTIAL|BRIDGED": 6, "Q2|LATE_WITHDRAWAL|PARTIAL|BRIDGED": 3, "Q3|ACUTE|PARTIAL|BRIDGED": 1786, "Q3|ACUTE|PARTIAL|BRIDGED_MULTI_READOUT": 69, "Q3|ACUTE|PARTIAL|HEADLINE": 154} |
| construct:orofacial-dyskinesia | 7 | 1 | 0 | {"CL:4023029": 1} | {} | {"Q1|ACUTE|PARTIAL|BRIDGED_MULTI_READOUT": 1} |
| construct:repetitive-motor-output | 150191 | 814 | 1819 | {"CL:4023026": 812, "CL:4023029": 3} | {"UBERON:0001906": 1819, "UBERON:0002435": 387, "UBERON:0002476": 1818} | {"Q1|ACUTE|PARTIAL|BRIDGED": 650, "Q1|ACUTE|PARTIAL|BRIDGED_MULTI_READOUT": 1392, "Q2|ADAPTED|PARTIAL|BRIDGED": 97, "Q2|EARLY_WITHDRAWAL|PARTIAL|BRIDGED": 2, "Q2|LATE_WITHDRAWAL|PARTIAL|BRIDGED": 1, "Q3|ACUTE|PARTIAL|BRIDGED": 62, "Q3|ACUTE|PARTIAL|BRIDGED_MULTI_READOUT": 428} |

### SUFFICIENCY and NECESSITY

Usable flagged statements (flag, admission): {"NECESSITY|CLEARED": 11}; flagged statements on paths: {"NECESSITY": 215566}; steps resting only on flagged statements: 186675. A necessity or sufficiency finding is read as a contribution.

| question | state | class | sign | lane | flag | paths |
|---|---|---|---|---|---|---|
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED | NECESSITY | 96 |
| Q1 | ACUTE | FULL | UNSIGNED | HEADLINE | NECESSITY | 1543 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | NECESSITY | 5272 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED | NECESSITY | 10308 |
| Q1 | ACUTE | PARTIAL | SIGNED | HEADLINE | NECESSITY | 3309 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | NECESSITY | 19060 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED_MULTI_READOUT | NECESSITY | 368 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | NECESSITY | 9144 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | HEADLINE | NECESSITY | 1526 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT | NECESSITY | 8038 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED | NECESSITY | 58 |
| Q2 | ADAPTED | FULL | UNSIGNED | HEADLINE | NECESSITY | 476 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | NECESSITY | 13370 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED | NECESSITY | 299 |
| Q2 | ADAPTED | PARTIAL | SIGNED | HEADLINE | NECESSITY | 4390 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT | NECESSITY | 43010 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED_MULTI_READOUT | NECESSITY | 1252 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED | NECESSITY | 110 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | HEADLINE | NECESSITY | 2482 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT | NECESSITY | 24216 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | NECESSITY | 15530 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | NECESSITY | 172 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | NECESSITY | 10 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | NECESSITY | 47391 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | NECESSITY | 2 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | NECESSITY | 5 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED | NECESSITY | 41 |
| Q3 | ACUTE | FULL | UNSIGNED | HEADLINE | NECESSITY | 130 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED_MULTI_READOUT | NECESSITY | 79 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED | NECESSITY | 1326 |
| Q3 | ACUTE | PARTIAL | SIGNED | HEADLINE | NECESSITY | 160 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | NECESSITY | 1215 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | NECESSITY | 936 |

| flag | construct | paths |
|---|---|---|
| NECESSITY | construct:aversive-internal-state | 2615 |
| NECESSITY | construct:failed-motor-suppression | 1 |
| NECESSITY | construct:locomotor-hyperactivity | 29107 |
| NECESSITY | construct:repetitive-motor-output | 183601 |

## Gap register

Start rows 92 (capped searches: 26); adaptations with UNKNOWN reversal: 22; cleared statements of other polarities into a construct: 59 ({"MIXED": 4, "NULL_RESULT": 55}); unmapped readout phrases 988 from 1675 quarantined records.

| question | state | missing transition (stepwise) | starts |
|---|---|---|---|
| Q1 | ACUTE | L0>L1 | 11 |
| Q1 | ACUTE | L4>L5 | 10 |
| Q2 | ADAPTED | L0>L1 | 11 |
| Q2 | ADAPTED | L4>L5 | 10 |
| Q2 | EARLY_WITHDRAWAL | L0>L1 | 21 |
| Q2 | LATE_WITHDRAWAL | L0>L1 | 21 |
| Q2 | LATE_WITHDRAWAL | L4>L5 | 4 |
| Q3 | ACUTE | L0>L1 | 3 |
| Q3 | ACUTE | L4>L5 | 1 |

| question | state | furthest level with skips | starts |
|---|---|---|---|
| Q1 | ACUTE | L0 | 1 |
| Q1 | ACUTE | L4 | 1 |
| Q1 | ACUTE | L6 | 19 |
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
| Q1 | ACUTE | FULL | L4>L6 | 4329 |
| Q1 | ACUTE | PARTIAL | L0>L3 | 400 |
| Q1 | ACUTE | PARTIAL | L0>L4 | 5497 |
| Q1 | ACUTE | PARTIAL | L1>L3 | 272 |
| Q1 | ACUTE | PARTIAL | L1>L6 | 8 |
| Q1 | ACUTE | PARTIAL | L2>L4 | 51888 |
| Q1 | ACUTE | PARTIAL | L2>L6 | 36599 |
| Q1 | ACUTE | PARTIAL | L3>L6 | 7627 |
| Q1 | ACUTE | PARTIAL | L4>L6 | 51893 |
| Q1 | ACUTE | SHORTCUT | L0>L6 | 29 |
| Q2 | ADAPTED | FULL | L4>L6 | 4837 |
| Q2 | ADAPTED | PARTIAL | L0>L4 | 12460 |
| Q2 | ADAPTED | PARTIAL | L1>L3 | 285 |
| Q2 | ADAPTED | PARTIAL | L1>L6 | 17 |
| Q2 | ADAPTED | PARTIAL | L2>L4 | 3230 |
| Q2 | ADAPTED | PARTIAL | L2>L6 | 89531 |
| Q2 | ADAPTED | PARTIAL | L3>L6 | 5193 |
| Q2 | ADAPTED | PARTIAL | L4>L6 | 371 |
| Q2 | ADAPTED | SHORTCUT | L0>L6 | 11 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L0>L4 | 16929 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L2>L6 | 16851 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L3>L6 | 10 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L4>L6 | 68 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | L0>L6 | 14 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L0>L4 | 10000 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L2>L4 | 534 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L2>L6 | 49961 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L3>L6 | 5 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L4>L6 | 34 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | L0>L6 | 1 |
| Q3 | ACUTE | FULL | L4>L6 | 533 |
| Q3 | ACUTE | PARTIAL | L0>L4 | 17 |
| Q3 | ACUTE | PARTIAL | L2>L4 | 7721 |
| Q3 | ACUTE | PARTIAL | L2>L6 | 1463 |
| Q3 | ACUTE | PARTIAL | L3>L6 | 374 |
| Q3 | ACUTE | PARTIAL | L4>L6 | 7647 |
| Q3 | ACUTE | SHORTCUT | L0>L6 | 5 |

| question | state | class | missing level | paths |
|---|---|---|---|---|
| Q1 | ACUTE | PARTIAL | L1 | 5897 |
| Q1 | ACUTE | PARTIAL | L2 | 877 |
| Q1 | ACUTE | PARTIAL | L3 | 87546 |
| Q1 | ACUTE | PARTIAL | L4 | 44234 |
| Q2 | ADAPTED | PARTIAL | L1 | 12460 |
| Q2 | ADAPTED | PARTIAL | L2 | 302 |
| Q2 | ADAPTED | PARTIAL | L3 | 89548 |
| Q2 | ADAPTED | PARTIAL | L4 | 94741 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L1 | 16929 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L3 | 16851 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L4 | 16861 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L1 | 10000 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L3 | 49961 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L4 | 49966 |
| Q3 | ACUTE | PARTIAL | L1 | 17 |
| Q3 | ACUTE | PARTIAL | L2 | 16 |
| Q3 | ACUTE | PARTIAL | L3 | 9110 |
| Q3 | ACUTE | PARTIAL | L4 | 1837 |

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
| construct:anxiety-like-arousal | 0 | 444 | 4 | none |
| construct:aversive-internal-state | 962 | 3323 | 2 | c:subjective-restlessness M1 |
| construct:drug-induced-parkinsonism | 1872 | 25064 | 10 | separability endpoint (G1) |
| construct:failed-motor-suppression | 194 | 909 | 4 | c:objective-restless-movement M2 |
| construct:interoceptive-distress | 0 | 0 | 0 | c:subjective-restlessness M3 |
| construct:locomotor-hyperactivity | 5323 | 48090 | 23 | c:objective-restless-movement M1 |
| construct:movement-feedback-relief | 0 | 0 | 0 | c:relief-by-movement M1 |
| construct:movement-negative-reinforcement | 0 | 0 | 0 | none |
| construct:orofacial-dyskinesia | 0 | 1 | 6 | separability endpoint (G10) |
| construct:prediction-mismatch-reduction | 0 | 0 | 0 | none |
| construct:repetitive-motor-output | 1348 | 189821 | 11 | c:objective-restless-movement M3 |
| construct:rhythmic-motion-calming | 0 | 0 | 0 | c:relief-by-movement M4 |
| construct:urge-to-move-at-rest-circadian | 0 | 0 | 0 | separability endpoint (G11) |
<!-- END GENERATED -->
