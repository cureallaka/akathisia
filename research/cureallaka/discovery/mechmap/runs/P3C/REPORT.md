# Mechanism Map P3c — report

P3c read the D2-MSN slice deeper along the three registered queries (persistence after withdrawal, signalling to
MSN excitability, MSN populations to circuits and behaviour), leaving out every paper P3a had read. The registered
extractor read the selected papers; store r3c was built from P3a's and P3c's extractions with the name fixes and readout
table v3, and carries every store r3b statement over unchanged. Readout review v3 judged P3b's unreached phrases and
the boundary construct first, then P3c's new phrases in seeded order, and stopped at its cost cap inside that last group.
Every new finding and the twelve re-rendered P3b items went through the two-judge gate, with seat S in J2's place
where J2 abstained; the S audit and the specificity diagnostic ran on samples and changed no outcome.

What is new: the signalling-to-cell and cell-to-circuit steps that P5x found empty now hold cleared statements, and
the first cleared late-withdrawal statements appear. Months-long persistence is reported only by drug-to-construct
statements; no cleared adaptation reports a lasting change, so a late-withdrawal path still lacks its mechanistic step.
In the audit S agreed with J2 on most sampled items, never cleared one J2 had not supported, and was the stricter seat
where the two differed. J1 sometimes timed out twice on an item, which then stays not cleared by rule.

Process notes (LOG and brief corrections): the extraction resumed once after the session ended, with its ledger rebuilt
from the raw call records; ChEMBL's search failed intermittently during the lookups, so its failed requests were retried
once it answered again, until none was left; the panels ran at a higher concurrency than before, a speed setting only.

Caveats. R3 reads titles and abstracts only, and the three queries decided what was read. The name rules widen what
code can map, and the judges see each mapped standard name. Seat S decides some items with J1 alone, and the audit
measures it on a sample only. Nothing here changes any statement's tier.

<!-- BEGIN GENERATED (tools/p3c_report.py) -->

| Query | esearch count | returned | read by P3a | duplicate | kept | routing |
|---|---|---|---|---|---|---|
| QD_persistence | 243 | 200 | 9 | 0 | 191 | B 187, C 4, NO_ABSTRACT 0, NO_RECORD 0 |
| QE_signal_to_cell | 137 | 125 | 3 | 1 | 121 | B 121, C 0, NO_ABSTRACT 0, NO_RECORD 0 |
| QF_cell_to_circuit | 506 | 125 | 2 | 0 | 123 | B 123, C 0, NO_ABSTRACT 0, NO_RECORD 0 |

Selected for extraction: 431 of 435 kept; routing B 431, C 4, NO_ABSTRACT 0, NO_RECORD 0.

Extraction: 431 papers, OK 431; run COMPLETE; 2839 statements returned; extracted by run P3A 3425, P3C 2839; dropped by run P3A:DUPLICATE 15, P3C:DUPLICATE 10; 431 calls, $8.2897 at seat prices (OpenRouter reported $8.2897), 0 void.

Resolution, P3A mentions: 3415 distinct, 2143 looked up after v1; newly resolved CELL_POPULATION:CLASS_TABLE 2, CELL_POPULATION:MSN_GRAMMAR 4, CELL_POPULATION:NEURON_AT_REGION 21, CELL_POPULATION:OLS4_CL 8, DRUG:CHEMBL 387, DRUG:DRUG_UNIVERSE 109, DRUG:V1_NORM 6, PLACE:MSN_GRAMMAR 2, PLACE:OLS4_CL 2, PLACE:OLS4_UBERON 72, PLACE:REGION_TABLE 31, PLACE:V1_NORM 29, PROTEIN:MARKER_TABLE 70, PROTEIN:RECEPTOR_TABLE 145, PROTEIN:UNIPROT_GENE 1, PROTEIN:V1_NORM 54, PROTEIN_FAMILY_OR_COMPLEX:MARKER_TABLE 1, PROTEIN_FAMILY_OR_COMPLEX:RECEPTOR_TABLE 14, PROTEIN_FAMILY_OR_COMPLEX:V1_NORM 12, REGION:OLS4_UBERON 17, REGION:REGION_TABLE 1, REGION:V1_NORM 7, SMALL_MOLECULE:TRANSMITTER_ABBREVIATION 2, SMALL_MOLECULE:V1_NORM 42; newly ambiguous DRUG 1, PROTEIN 1, PROTEIN_FAMILY_OR_COMPLEX 1; still unresolved CELL_POPULATION:GENOTYPE_OR_STRAIN 19, CELL_POPULATION:NON_NEURONAL 4, CELL_POPULATION:OTHER 98, DRUG:DIET 3, DRUG:MIXTURE 33, DRUG:OTHER 278, DRUG:PROCEDURE 2, PLACE:NON_ANATOMICAL 31, PLACE:OTHER 161, PLACE:PROCEDURE 5, PLACE:VAGUE 2, PROTEIN:LOSS_OF_FUNCTION 8, PROTEIN:OTHER 150, PROTEIN:RADIOLIGAND_SITE 3, PROTEIN_FAMILY_OR_COMPLEX:LOSS_OF_FUNCTION 1, PROTEIN_FAMILY_OR_COMPLEX:OTHER 185, PROTEIN_FAMILY_OR_COMPLEX:RADIOLIGAND_SITE 14, REGION:OTHER 29, REGION:PROCEDURE 6, SMALL_MOLECULE:MIXTURE 5, SMALL_MOLECULE:OTHER 55, SMALL_MOLECULE:RADIOLIGAND 9.

Resolution, P3C mentions: 3062 distinct, 1902 looked up after v1; newly resolved CELL_POPULATION:CLASS_TABLE 1, CELL_POPULATION:MSN_GRAMMAR 4, CELL_POPULATION:NEURON_AT_REGION 32, CELL_POPULATION:OLS4_CL 15, DRUG:CHEMBL 224, DRUG:DRUG_UNIVERSE 86, DRUG:V1_NORM 8, PLACE:CLASS_TABLE 2, PLACE:MSN_GRAMMAR 2, PLACE:OLS4_CL 1, PLACE:OLS4_UBERON 58, PLACE:REGION_TABLE 47, PLACE:V1_NORM 16, PROTEIN:MARKER_TABLE 41, PROTEIN:RECEPTOR_TABLE 54, PROTEIN:UNIPROT_GENE 1, PROTEIN:V1_NORM 26, PROTEIN_FAMILY_OR_COMPLEX:RECEPTOR_TABLE 13, PROTEIN_FAMILY_OR_COMPLEX:V1_NORM 5, REGION:OLS4_UBERON 30, REGION:REGION_TABLE 4, REGION:V1_NORM 8, SMALL_MOLECULE:TRANSMITTER_ABBREVIATION 1, SMALL_MOLECULE:V1_NORM 18; newly ambiguous DRUG 3, PROTEIN 2; still unresolved CELL_POPULATION:GENOTYPE_OR_STRAIN 6, CELL_POPULATION:OTHER 192, DRUG:MIXTURE 9, DRUG:OTHER 246, PLACE:NON_ANATOMICAL 30, PLACE:OTHER 183, PLACE:PROCEDURE 1, PROTEIN:LOSS_OF_FUNCTION 5, PROTEIN:OTHER 163, PROTEIN_FAMILY_OR_COMPLEX:LOSS_OF_FUNCTION 3, PROTEIN_FAMILY_OR_COMPLEX:OTHER 195, PROTEIN_FAMILY_OR_COMPLEX:RADIOLIGAND_SITE 10, REGION:NON_ANATOMICAL 2, REGION:OTHER 51, SMALL_MOLECULE:MIXTURE 1, SMALL_MOLECULE:OTHER 86, SMALL_MOLECULE:RADIOLIGAND 17.

Name fixes (entities): CHEMBL_MATCHED_NAME 3, DRUG_UNIVERSE_LABEL 35; LOOKUP_FAILED mentions by run P3A 0, P3C 0.

Readout candidates: boundary_items 1, boundary_phrases 1, excluded_judged_all_seven 6, excluded_on_purpose 1, new_items 1638, new_phrases 234, new_statements 378, p3c_candidate_statements 400, p3c_distinct_phrases 247, p3c_phrase_in_group_1_or_2 6, partial_not_entered_items 10, partial_not_entered_phrases 5, unreached_phrases 87, unreached_statements 147.

Readout review v3 (CAP_REACHED): items ENTERED 174, NOT_ENTERED 1974, NOT_JUDGED:CAP 100; v3 pairs entered 89, by construct and direction construct:anxiety-like-arousal:OPPOSITE_DIRECTION 3, construct:anxiety-like-arousal:SAME_DIRECTION 3, construct:aversive-internal-state:OPPOSITE_DIRECTION 6, construct:aversive-internal-state:SAME_DIRECTION 13, construct:drug-induced-parkinsonism:OPPOSITE_DIRECTION 6, construct:drug-induced-parkinsonism:SAME_DIRECTION 8, construct:failed-motor-suppression:SAME_DIRECTION 4, construct:locomotor-hyperactivity:OPPOSITE_DIRECTION 1, construct:locomotor-hyperactivity:SAME_DIRECTION 20, construct:repetitive-motor-output:SAME_DIRECTION 25; AMBIGUOUS phrases 63 (39 with a v3 entry); v2 pairs removed 0; calls j1 2148, j2 304, s 8, j2_filtered 8.

Store r3c: papers by run P3A 391, P3C 431; 6264 extracted, dropped DUPLICATE 25, 4949 quarantined, 1290 admitted (by run P3A 802, P3C 488).

Carry-over of store r3b: defects 0, identical 743, r3b_statements 743, removed_ambiguous 0.

Quarantine reasons: AMBIGUOUS_OBJECT 46, AMBIGUOUS_OBJECT_PLACE 31, AMBIGUOUS_SUBJECT 56, AMBIGUOUS_SUBJECT_PLACE 13, NO_SITE 10, SITE_UNPARSED 3, STATE_WITHOUT_REGIMEN 13, UNMAPPED_READOUT 1599, UNRESOLVED_OBJECT 929, UNRESOLVED_OBJECT_PLACE 174, UNRESOLVED_SUBJECT 1495, UNRESOLVED_SUBJECT_PLACE 94, VALIDATION_M04 1, VALIDATION_M05 305, VARIABLE_WITHOUT_PLACE 180; unmapped readouts by cause: AMBIGUOUS_PHRASE 190, AS_SUBJECT 159, NO_PHRASE 1055, RELATION 195.

Admitted by relation: ACTIVATES 57, ADAPTS_DOWN 14, ADAPTS_UP 28, CONTRIBUTES_TO 281, DECREASES_AMOUNT 138, DEPHOSPHORYLATES 2, EXCITES 42, EXPRESSED_IN 66, FORMS_COMPLEX 10, INCREASES_AMOUNT 281, INHIBITS 253, INHIBITS_FIRING 41, NECESSARY_FOR 13, PHOSPHORYLATES 3, PROJECTS_TO 58, RELEASES 3.

Admitted by level: L1 11, L2 1, L3 109, L4 680, L6 489; by state: ACUTE 638, ADAPTED 178, EARLY_WITHDRAWAL 183, GENERIC 270, LATE_WITHDRAWAL 6, NAIVE 15; by claim type: FINDING 1248, PROPOSAL 42; by polarity: CONTRADICTS 1, MIXED 11, NULL_RESULT 215, SUPPORTS 1063.

Gate outcomes (source:outcome): P3A:CLEARED 77, P3A:NOT_CLEARED 10, P3A:NOT_JUDGED:PROPOSAL 8, P3B:CLEARED 424, P3B:NOT_CLEARED 165, P3B:NOT_JUDGED:PROPOSAL 19, P3B_S:CLEARED 15, P3B_S:NOT_CLEARED 13, P3C:CLEARED 333, P3C:NOT_CLEARED 199, P3C:NOT_JUDGED:PROPOSAL 15, P3C_RERENDER:CLEARED 10, P3C_RERENDER:NOT_CLEARED 2.

New CLEARED by rule: J1_AND_J2 228, J1_AND_S 105; new NOT_CLEARED problem codes: j1:NEGATED_OR_PROPOSED 21, j1:NONE 52, j1:NOT_IN_TEXT 53, j1:None 32, j1:OTHER 1, j1:RELATION_TOO_STRONG 3, j1:WRONG_ENTITY 2, j1:WRONG_PLACE_OR_MEASURE 13, j1:WRONG_SIGN 12, j1:WRONG_STATE 10, j2_or_s:NEGATED_OR_PROPOSED 6, j2_or_s:NONE 42, j2_or_s:NOT_IN_TEXT 62, j2_or_s:OTHER 4, j2_or_s:RELATION_TOO_STRONG 6, j2_or_s:WRONG_ENTITY 7, j2_or_s:WRONG_PLACE_OR_MEASURE 36, j2_or_s:WRONG_SIGN 10, j2_or_s:WRONG_STATE 26.

The twelve re-rendered items: 12; P3b outcome > P3c outcome CLEARED>CLEARED 8, CLEARED>NOT_CLEARED 1, NOT_CLEARED>CLEARED 2, NOT_CLEARED>NOT_CLEARED 1.

CLEARED: 859 (new in P3c 333); by level L1 9, L2 1, L3 78, L4 494, L6 277; by state ACUTE 428, ADAPTED 128, EARLY_WITHDRAWAL 96, GENERIC 196, LATE_WITHDRAWAL 4, NAIVE 7; by relation ACTIVATES 27, ADAPTS_DOWN 11, ADAPTS_UP 26, CONTRIBUTES_TO 189, DECREASES_AMOUNT 89, DEPHOSPHORYLATES 2, EXCITES 27, EXPRESSED_IN 62, FORMS_COMPLEX 9, INCREASES_AMOUNT 205, INHIBITS 111, INHIBITS_FIRING 32, NECESSARY_FOR 11, PHOSPHORYLATES 2, PROJECTS_TO 53, RELEASES 3.

CLEARED by level transition (all; new in P3c): L2>L3 5, L3>L3 15, L3>L4 17, L4>L4 44, L3>L6 6, L4>L6 7; L2>L3 4, L3>L3 12, L3>L4 5, L4>L4 18, L3>L6 6, L4>L6 3.

CLEARED by construct: construct:anxiety-like-arousal 2, construct:aversive-internal-state 17, construct:drug-induced-parkinsonism 40, construct:failed-motor-suppression 4, construct:locomotor-hyperactivity 150, construct:orofacial-dyskinesia 20, construct:repetitive-motor-output 44; constructs with nothing cleared: none.

Q2 inputs: cleared ADAPTS ADAPTS_DOWN 11, ADAPTS_UP 26, by reversal DAYS 1, UNKNOWN 33, WEEKS 3; all cleared by reversal DAYS 17, MONTHS_PLUS 6, UNKNOWN 821, WEEKS 15; cleared withdrawal-state EARLY_WITHDRAWAL 96, LATE_WITHDRAWAL 4; cleared ADAPTED-state 128.

S audit (clears nothing): drawn J2_NOT_SUPPORTED_OR_CD 30, J2_SUPPORTED 30; S answered 60, abstained 0; S vs J2, SUPPORTED or not agree 57, fraction 0.95, kappa 0.9, n 60; three verdicts agree 57, fraction 0.95, kappa 0.9, n 60; S vs J1, SUPPORTED or not agree 53, fraction 0.8833, kappa 0.7697, n 60; of 30 J2 non-supports S found 0 SUPPORTED, J1 and S both 0.

| R3c diagnostic type | drawn | judged | not cleared | fraction |
|---|---|---|---|---|
| ENT | 6 | 6 | 5 | 0.8333 |
| PLACE | 6 | 6 | 6 | 1.0 |
| SIGN | 6 | 6 | 6 | 1.0 |
| STATE | 6 | 6 | 6 | 1.0 |

P3c requests per host: eutils.ncbi.nlm.nih.gov 6, rest.uniprot.org 351, www.ebi.ac.uk 1454.

Spend (r3c-diagnostic, seat prices): $0.2806 over 58 calls; j1:z-ai/glm-5.3-flash $0.0442 (26), j2:anthropic/claude-opus-5.5 $0.2113 (24), s:google/gemini-3.8-flash $0.0251 (8).

Spend (r3c-judging, seat prices): $7.0084 over 1390 calls; j1:z-ai/glm-5.3-flash $1.1119 (629), j2:anthropic/claude-opus-5.5 $4.3219 (532), s:google/gemini-3.8-flash $1.5746 (229).

Spend (r3c-twelve, seat prices): $0.1546 over 34 calls; j1:z-ai/glm-5.3-flash $0.033 (14), j2:anthropic/claude-opus-5.5 $0.072 (12), s:google/gemini-3.8-flash $0.0496 (8).

Spend (readout-review-v3, seat prices): $4.9198 over 2585 calls; j1:z-ai/glm-5.3-flash $2.7735 (2273), j2:anthropic/claude-opus-5.5 $2.1319 (304), s:google/gemini-3.8-flash $0.0144 (8).

Spend (s-audit, seat prices): $0.2451 over 60 calls; s:google/gemini-3.8-flash $0.2451 (60).

Spend, P3c panels total: $12.6084.

Spend, P3c extractor: $8.2897.

<!-- END GENERATED -->
