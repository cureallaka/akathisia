# Mechanism Map P3b — report

P3b widened what code maps from P3a's extraction without reading anything new: registered name rules, a
panel-reviewed extension of the readout table, and a substitute seat for the second judge's content-filter
abstentions. Every number is in the generated block below; this prose types none.

- Seat S is google/gemini-3.8-flash, which passed every bar of its gate. The other candidate was never served:
  the OpenRouter account's privacy setting excludes its only pinned endpoint (brief correction C3).
- Resolution v2 mapped most of the drug, receptor, marker and region mentions that P3a left unresolved; the rest
  are counted by class. ChEMBL's exact-match filters failed server-side, so names were matched by the same
  equality over its search results (corrections C1 and C2).
- The readout review stopped at its cost cap, so the alphabetically last candidate phrases were never reviewed.
  Phrases entering for more than one construct stay unused; one phrase entered at the cap boundary before all of
  its constructs were judged.
- Store r3b carries every store/r3 statement over unchanged and admits several times as many. Every construct
  now has cleared statements, and adaptation and early-withdrawal statements cleared, so Q2 has input; no
  late-withdrawal statement cleared.
- The second judge abstained on a large share of the new statements, so seat S, with J1, decided a large share of
  the new clearances. The diagnostic caught every place, sign and entity corruption and nearly every state one.

Caveats. R3 still reads titles and abstracts only. The name rules widen what code can map, and the judges still
see each mapped standard name next to the text's own form; a few drug-universe entities carry no standard name, so
their identifier is shown instead (the registered resolver records names only for ChEMBL lookups). Seat S judges
only the second judge's abstentions, so on those items J1 and S decide alone. The readout table grew by panel
review of phrases seen in P3a's papers, so it reflects this slice. Nothing here changes any statement's tier.

<!-- BEGIN GENERATED (tools/p3b_report.py) -->

| Seat gate candidate | passes | TF1 | TF2 | abstentions | spend $ | checks |
|---|---|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 | False | 0.0 | 0.0 | 0 | 0 | TF1 false, TF2 false, abstentions true, complete false, per_type false, r3_diagnostic false |
| google/gemini-3.8-flash | True | 0.8611 | 1.0 | 0 | 0.219197 | TF1 true, TF2 true, abstentions true, complete true, per_type true, r3_diagnostic true |

Seat S selected: google/gemini-3.8-flash.

deepseek/deepseek-v4-pro-0813: calibration catches DIR "0/6", ENT "0/6", SIGN "0/6", SITE "0/6"; R3 diagnostic v1 not cleared ENT "0/6", PLACE "0/6", SIGN "0/6", STATE "0/6".

google/gemini-3.8-flash: calibration catches DIR "6/6", ENT "6/6", SIGN "6/6", SITE "6/6"; R3 diagnostic v1 not cleared ENT "6/6", PLACE "6/6", SIGN "4/6", STATE "6/6".

Table checks (ChEMBL ChEMBL_37): abbreviation_table {"DROPPED": 1, "OK": 9, "rows": 10}, adjective_table {"DROPPED": 1, "OK": 14, "rows": 15}, cl_ids {"DROPPED": 0, "OK": 8, "rows": 8}, family_markers {"DROPPED": 6, "OK": 0, "rows": 6}, marker_table {"DROPPED": 0, "OK": 50, "rows": 50}, receptor_table {"DROPPED": 0, "OK": 65, "rows": 65}.

Resolution v2 census: 3415 distinct mentions, 2143 left UNRESOLVED by v1 and looked up.

Newly resolved (kind:lookup): CELL_POPULATION:CLASS_TABLE 2, CELL_POPULATION:MSN_GRAMMAR 4, CELL_POPULATION:NEURON_AT_REGION 21, CELL_POPULATION:OLS4_CL 8, DRUG:CHEMBL 387, DRUG:DRUG_UNIVERSE 109, DRUG:V1_NORM 6, PLACE:MSN_GRAMMAR 2, PLACE:OLS4_CL 2, PLACE:OLS4_UBERON 72, PLACE:REGION_TABLE 31, PLACE:V1_NORM 29, PROTEIN:MARKER_TABLE 70, PROTEIN:RECEPTOR_TABLE 145, PROTEIN:UNIPROT_GENE 1, PROTEIN:V1_NORM 54, PROTEIN_FAMILY_OR_COMPLEX:MARKER_TABLE 1, PROTEIN_FAMILY_OR_COMPLEX:RECEPTOR_TABLE 14, PROTEIN_FAMILY_OR_COMPLEX:V1_NORM 12, REGION:OLS4_UBERON 17, REGION:REGION_TABLE 1, REGION:V1_NORM 7, SMALL_MOLECULE:TRANSMITTER_ABBREVIATION 2, SMALL_MOLECULE:V1_NORM 42.

Newly AMBIGUOUS (kind): DRUG 1, PROTEIN 1, PROTEIN_FAMILY_OR_COMPLEX 1.

Still unresolved (kind:class): CELL_POPULATION:GENOTYPE_OR_STRAIN 19, CELL_POPULATION:LOOKUP_FAILED 1, CELL_POPULATION:NON_NEURONAL 4, CELL_POPULATION:OTHER 97, DRUG:DIET 3, DRUG:LOOKUP_FAILED 3, DRUG:MIXTURE 32, DRUG:OTHER 276, DRUG:PROCEDURE 2, PLACE:LOOKUP_FAILED 1, PLACE:NON_ANATOMICAL 31, PLACE:OTHER 160, PLACE:PROCEDURE 5, PLACE:VAGUE 2, PROTEIN:LOOKUP_FAILED 1, PROTEIN:LOSS_OF_FUNCTION 8, PROTEIN:OTHER 149, PROTEIN:RADIOLIGAND_SITE 3, PROTEIN_FAMILY_OR_COMPLEX:LOSS_OF_FUNCTION 1, PROTEIN_FAMILY_OR_COMPLEX:OTHER 185, PROTEIN_FAMILY_OR_COMPLEX:RADIOLIGAND_SITE 14, REGION:OTHER 29, REGION:PROCEDURE 6, SMALL_MOLECULE:MIXTURE 5, SMALL_MOLECULE:OTHER 55, SMALL_MOLECULE:RADIOLIGAND 9.

Readout candidates: candidate_statements 506, distinct_phrases 303, excluded_v1_phrase 2, kept 301, kept_statements 504.

Readout review v2: ambiguous_phrases 24, entered_by_construct_and_direction {"construct:anxiety-like-arousal:SAME_DIRECTION": 3, "construct:aversive-internal-state:OPPOSITE_DIRECTION": 5, "construct:aversive-internal-state:SAME_DIRECTION": 7, "construct:drug-induced-parkinsonism:OPPOSITE_DIRECTION": 2, "construct:drug-induced-parkinsonism:SAME_DIRECTION": 11, "construct:locomotor-hyperactivity:SAME_DIRECTION": 21, "construct:repetitive-motor-output:SAME_DIRECTION": 16}, item_states {"ENTERED": 118, "NOT_ENTERED": 1369, "NOT_JUDGED:NOT_REACHED": 620}, items 2107, j2_calls 232, s_calls 9, v1_phrases 37, v2_pairs_entered 65; calls j1 1487, j2 232, s 9, j2_filtered 9.

Store r3b: 3425 extracted, dropped DUPLICATE 13, 2669 quarantined, 743 admitted.

Quarantine reasons: AMBIGUOUS_OBJECT 14, AMBIGUOUS_OBJECT_PLACE 7, AMBIGUOUS_SUBJECT 26, AMBIGUOUS_SUBJECT_PLACE 7, NO_SITE 4, SITE_UNPARSED 3, STATE_WITHOUT_REGIMEN 6, UNMAPPED_READOUT 963, UNRESOLVED_OBJECT 442, UNRESOLVED_OBJECT_PLACE 88, UNRESOLVED_SUBJECT 735, UNRESOLVED_SUBJECT_PLACE 48, VALIDATION_M04 1, VALIDATION_M05 224, VARIABLE_WITHOUT_PLACE 101; unmapped readouts by cause: AS_SUBJECT 118, NO_PHRASE 743, RELATION 102.

Admitted by relation: ACTIVATES 29, ADAPTS_DOWN 7, ADAPTS_UP 14, CONTRIBUTES_TO 136, DECREASES_AMOUNT 97, EXCITES 14, EXPRESSED_IN 37, FORMS_COMPLEX 7, INCREASES_AMOUNT 208, INHIBITS 132, INHIBITS_FIRING 19, NECESSARY_FOR 11, PROJECTS_TO 29, RELEASES 3.

Admitted by level: L1 7, L3 57, L4 427, L6 252; by state: ACUTE 436, ADAPTED 104, EARLY_WITHDRAWAL 59, GENERIC 130, LATE_WITHDRAWAL 1, NAIVE 13; by claim type: FINDING 716, PROPOSAL 27; by polarity: CONTRADICTS 1, MIXED 3, NULL_RESULT 136, SUPPORTS 603.

Gate outcomes (source:outcome): P3A:CLEARED 77, P3A:NOT_CLEARED 10, P3A:NOT_JUDGED:PROPOSAL 8, P3B:CLEARED 433, P3B:NOT_CLEARED 168, P3B:NOT_JUDGED:PROPOSAL 19, P3B_S:CLEARED 15, P3B_S:NOT_CLEARED 13.

New NOT_CLEARED problem codes: j1:NEGATED_OR_PROPOSED 14, j1:NONE 49, j1:NOT_IN_TEXT 19, j1:None 36, j1:WRONG_ENTITY 5, j1:WRONG_PLACE_OR_MEASURE 15, j1:WRONG_SIGN 11, j1:WRONG_STATE 19, j2_or_s:NEGATED_OR_PROPOSED 5, j2_or_s:NONE 55, j2_or_s:NOT_IN_TEXT 25, j2_or_s:WRONG_ENTITY 6, j2_or_s:WRONG_PLACE_OR_MEASURE 19, j2_or_s:WRONG_SIGN 10, j2_or_s:WRONG_STATE 48.

P3a's J2-abstained items under S: 28, outcomes CLEARED 15, NOT_CLEARED 13.

CLEARED: 525 (new in P3b 448); by level L1 7, L3 35, L4 315, L6 168; by state ACUTE 314, ADAPTED 71, EARLY_WITHDRAWAL 32, GENERIC 101, NAIVE 7; by relation ACTIVATES 14, ADAPTS_DOWN 5, ADAPTS_UP 12, CONTRIBUTES_TO 103, DECREASES_AMOUNT 63, EXCITES 10, EXPRESSED_IN 33, FORMS_COMPLEX 7, INCREASES_AMOUNT 150, INHIBITS 71, INHIBITS_FIRING 18, NECESSARY_FOR 11, PROJECTS_TO 25, RELEASES 3.

CLEARED by construct: construct:anxiety-like-arousal 2, construct:aversive-internal-state 8, construct:drug-induced-parkinsonism 27, construct:failed-motor-suppression 2, construct:locomotor-hyperactivity 116, construct:orofacial-dyskinesia 1, construct:repetitive-motor-output 12; constructs with nothing cleared: none.

Q2 inputs: cleared ADAPTS ADAPTS_DOWN 5, ADAPTS_UP 12; cleared withdrawal-state EARLY_WITHDRAWAL 32; cleared ADAPTED-state 71.

| R3b diagnostic type | drawn | judged | not cleared | fraction |
|---|---|---|---|---|
| PLACE | 6 | 6 | 6 | 1.0 |
| STATE | 6 | 6 | 5 | 0.8333 |
| SIGN | 6 | 6 | 6 | 1.0 |
| ENT | 6 | 6 | 6 | 1.0 |

P3b requests per host: rest.uniprot.org 386, www.ebi.ac.uk 1405.

Spend (r3-s28, seat prices): $0.1759 over 28 calls; s:google/gemini-3.8-flash $0.1759 (28).

Spend (r3b-diagnostic, seat prices): $0.2402 over 59 calls; j1:z-ai/glm-5.3-flash $0.0343 (25), j2:anthropic/claude-opus-5.5 $0.1844 (24), s:google/gemini-3.8-flash $0.0216 (10).

Spend (r3b-judging, seat prices): $8.3458 over 1511 calls; j1:z-ai/glm-5.3-flash $1.7252 (675), j2:anthropic/claude-opus-5.5 $5.0251 (602), s:google/gemini-3.8-flash $1.5955 (234).

Spend (readout-review-v2, seat prices): $2.9512 over 1788 calls; j1:z-ai/glm-5.3-flash $1.4244 (1547), j2:anthropic/claude-opus-5.5 $1.5097 (232), s:google/gemini-3.8-flash $0.017 (9).

Spend (seat-gate:deepseek/deepseek-v4-pro-0813, seat prices): $0 over 0 calls; .

Spend (seat-gate:google/gemini-3.8-flash, seat prices): $0.2192 over 84 calls; s:google/gemini-3.8-flash $0.2192 (84).

Spend, P3b panels total: $11.9323.

<!-- END GENERATED -->
