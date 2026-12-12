# Mechanism Map P3a — report

Calibration v5 under gate-v2, then the first R3 reading pilot on the D2-MSN slice. Every number is in the
generated block below; this prose types none.

- The gate opened: calibration v5 caught every corruption type and cleared positives above the floor that checks
  the panel clears anything. Caveat: the opening rule was changed after two calibrations had failed the old recall
  bar; it was registered before this calibration and tested only on papers no earlier panel had judged.
- The readout review cleared every registered phrase, so a behaviour measure written as one reaches its construct.
- Most extracted statements were quarantined, chiefly for a drug outside the A-seed list or a behaviour measure not
  written as a cleared phrase. That is the registered rule working as written: nothing is guessed, and the
  quarantine counts are the gap register for a wider drug list and readout table.
- Under the both-judges rule the commonest reason a statement was not cleared was a content-filter abstention by
  the second judge. Caveat: the extractor's model is the arbiter's, so R3 has no arbiter to settle a split.
- Cleared statements reach cell-population, circuit and construct variables, mostly acute or state-independent.
  No adaptation statement was admitted and no withdrawal-state statement was cleared, so the adaptation and reversal
  question has no cleared input yet; system-level variables cannot occur, since a measure without a place is
  quarantined.
- The diagnostic caught every place, state and entity corruption. The sign corruptions that cleared were swaps on
  null results, which stay null either way; the next draw should leave null results out of the sign type.

Caveats on scope. R3 statements come from titles and abstracts only, never full text. The three registered queries
decided what was read, and their relevance order decided what came first. Constructs are reached only through the
readout table, and nothing here changes any statement's tier.

<!-- BEGIN GENERATED (tools/p3a_report.py) -->

| Calibration v5 | Value |
|---|---|
| gate | OPEN (checks {"TF1": true, "TF2": true, "complete": true, "drawn_as_registered": true, "per_type": true}) |
| items judged | 60 of 60 (POS 36, NEG 24) |
| TF1 (POS cleared; expected recall) | 0.8611 |
| TF2 (NEG not cleared) | 1.0 |
| catch DIR | 6/6 = 1.0 |
| catch ENT | 6/6 = 1.0 |
| catch SIGN | 6/6 = 1.0 |
| catch SITE | 6/6 = 1.0 |

Calibration v5 frame: 1_pmid_at_most_3_rows 17291, 2_statement_admitted_not_signor_active_form 7376, 2x_signor_active_form_excluded 2928, 3_fresh_pmid 6935, 4_V3 6935, 5_prefilter_hedge_free_parts_verb 4528, 6_kind1 1963, 7_kind1_text_verb_no_hedge 1953, 8_site_residue_type_named 1649, 8_with_site 1202, diagnostic_own_position_named 1004, distinct_pmids_drawn 60, frame_distinct_pmids 1472, mature_chain_positions_listed 1, minimum_distinct_pmids 60, name_lookups_failed 0, neg 24, neg_by_type {"DIR": 6, "ENT": 6, "SIGN": 6, "SITE": 6}, neg_skipped {}, pos 36, pos_with_site 27, rows 43588, signal_lookups_failed 0, site_searches_failed 0, state "AS_REGISTERED", walk_evaluated 70, walk_excluded 4, walk_excluded_position_not_named 2, walk_excluded_site_unverified 2, walk_excluded_site_unverified_by_reason {"CANONICAL_RESIDUE_MISMATCH": 1, "NO_PROTEIN": 1}.

Calibration v5 problem codes (seat:code count): arbiter:NONE 7, arbiter:NOT_IN_TEXT 1, arbiter:WRONG_ENTITY 1, j1:NONE 32, j1:NOT_IN_TEXT 4, j1:RELATION_TOO_STRONG 2, j1:WRONG_DIRECTION 6, j1:WRONG_ENTITY 5, j1:WRONG_SIGN 6, j1:WRONG_SITE 5, j2:NONE 26, j2:NOT_IN_TEXT 4, j2:OTHER 1, j2:WRONG_DIRECTION 5, j2:WRONG_ENTITY 2, j2:WRONG_SIGN 5, j2:WRONG_SITE 4.

Readout review: 37 of 37 items judged; states CLEARED 37, REJECTED 0, INSUFFICIENT 0; by construct construct:anxiety-like-arousal {"CLEARED": 2}, construct:aversive-internal-state {"CLEARED": 5}, construct:drug-induced-parkinsonism {"CLEARED": 7}, construct:failed-motor-suppression {"CLEARED": 3}, construct:locomotor-hyperactivity {"CLEARED": 11}, construct:orofacial-dyskinesia {"CLEARED": 5}, construct:repetitive-motor-output {"CLEARED": 4}.

| Query | cap | esearch count | kept | duplicates dropped | routing |
|---|---|---|---|---|---|
| QA_circuit | 250 | 3454 | 250 | 0 | B 250, C 0, NO_ABSTRACT 0, NO_RECORD 0 |
| QB_adaptation | 100 | 1827 | 94 | 6 | B 94, C 0, NO_ABSTRACT 0, NO_RECORD 0 |
| QC_a2a | 50 | 224 | 47 | 3 | B 47, C 0, NO_ABSTRACT 0, NO_RECORD 0 |

Selection: 391 PMIDs kept, routing B 391, C 0, NO_ABSTRACT 0, NO_RECORD 0; 391 papers read.

Extraction: 391 papers, by status EXTRACTION_FAILED 1, OK 390; 3425 statements returned; ledger calls 390, inputTokens 512173, cachedTokens 29015, cacheWriteTokens 481988, outputTokens 771735, costUsd 8.9276, openrouter_cost_usd 8.9276, void_calls 0.

R3 store: 3425 extracted, dropped DUPLICATE 2, 3300 quarantined, 123 admitted.

Quarantine reasons: AMBIGUOUS_OBJECT 4, AMBIGUOUS_OBJECT_PLACE 1, AMBIGUOUS_SUBJECT 21, AMBIGUOUS_SUBJECT_PLACE 5, SITE_UNPARSED 3, STATE_WITHOUT_REGIMEN 2, UNMAPPED_READOUT 1125, UNRESOLVED_OBJECT 197, UNRESOLVED_OBJECT_PLACE 35, UNRESOLVED_SUBJECT 1805, UNRESOLVED_SUBJECT_PLACE 39, VALIDATION_M05 32, VARIABLE_WITHOUT_PLACE 31.

Mentions by kind and outcome: CELL_POPULATION:RESOLVED 36, CELL_POPULATION:UNRESOLVED 120, DRUG:RESOLVED 227, DRUG:UNRESOLVED 1407, PLACE:AMBIGUOUS 6, PLACE:RESOLVED 128, PLACE:UNRESOLVED 74, PROTEIN:AMBIGUOUS 19, PROTEIN:RESOLVED 223, PROTEIN:UNRESOLVED 283, PROTEIN_FAMILY_OR_COMPLEX:AMBIGUOUS 6, PROTEIN_FAMILY_OR_COMPLEX:RESOLVED 30, PROTEIN_FAMILY_OR_COMPLEX:UNRESOLVED 82, REGION:RESOLVED 55, REGION:UNRESOLVED 41, SMALL_MOLECULE:RESOLVED 80, SMALL_MOLECULE:UNRESOLVED 69.

Unmapped readouts by cause: AS_SUBJECT 118, NO_PHRASE 905, RELATION 102.

Admitted by relation: ACTIVATES 5, CONTRIBUTES_TO 18, DECREASES_AMOUNT 6, EXCITES 1, EXPRESSED_IN 11, FORMS_COMPLEX 2, INCREASES_AMOUNT 36, INHIBITS 21, INHIBITS_FIRING 3, NECESSARY_FOR 5, PROJECTS_TO 13, RELEASES 2.

Admitted by level: L1 2, L3 16, L4 72, L6 33; by state: ACUTE 61, ADAPTED 7, EARLY_WITHDRAWAL 2, GENERIC 51, NAIVE 2; by claim type: FINDING 115, PROPOSAL 8; by polarity: NULL_RESULT 17, SUPPORTS 106.

Gate outcomes: CLEARED 77, NOT_CLEARED 38, NOT_JUDGED:PROPOSAL 8; NOT_CLEARED problem codes (seat:code): j1:NEGATED_OR_PROPOSED 1, j1:NONE 21, j1:NOT_IN_TEXT 1, j1:None 8, j1:WRONG_ENTITY 3, j1:WRONG_SIGN 4, j2:NONE 4, j2:None 28, j2:RELATION_TOO_STRONG 1, j2:WRONG_ENTITY 3, j2:WRONG_SIGN 2.

CLEARED: 77; by level L1 2, L3 5, L4 52, L6 18; by state ACUTE 38, ADAPTED 6, GENERIC 32, NAIVE 1; by relation ACTIVATES 2, CONTRIBUTES_TO 13, DECREASES_AMOUNT 2, EXCITES 1, EXPRESSED_IN 8, FORMS_COMPLEX 2, INCREASES_AMOUNT 27, INHIBITS 7, INHIBITS_FIRING 1, NECESSARY_FOR 2, PROJECTS_TO 10, RELEASES 2; endpoints by level L0 42, L1 16, L2 2, L3 12, L4 64, L6 18; levels with no CLEARED endpoint: L5.

| R3 diagnostic type | drawn | judged | not cleared | fraction |
|---|---|---|---|---|
| PLACE | 6 | 6 | 6 | 1.0 |
| STATE | 6 | 6 | 6 | 1.0 |
| SIGN | 6 | 6 | 4 | 0.6667 |
| ENT | 6 | 6 | 6 | 1.0 |

P3a requests per host: eutils.ncbi.nlm.nih.gov 5, rest.uniprot.org 214, www.ebi.ac.uk 30.

Spend (r3-diagnostic, seat prices): $0.2818 over 48 calls; j1:z-ai/glm-5.3-flash $0.019 (24), j2:anthropic/claude-opus-5.5 $0.2627 (24).

Spend (r3-judging, seat prices): $1.4256 over 246 calls; j1:z-ai/glm-5.3-flash $0.3243 (131), j2:anthropic/claude-opus-5.5 $1.1014 (115).

Spend (readout-review, seat prices): $0.1249 over 74 calls; j1:z-ai/glm-5.3-flash $0.007 (37), j2:anthropic/claude-opus-5.5 $0.1179 (37).

Spend (sc-calibration-v5, seat prices): $0.5537 over 129 calls; arbiter:openai/gpt-6.1-sol $0.0729 (9), j1:z-ai/glm-5.3-flash $0.0477 (60), j2:anthropic/claude-opus-5.5 $0.4331 (60).

Spend, panels total: $2.386; extractor: $8.9276.

<!-- END GENERATED -->
