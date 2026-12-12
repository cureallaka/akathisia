# Mechanism Map P2d — report

**What ran.** Under `REGISTRATION-P2D`, committed alone before the first statement-check-v4 call, the v4 rendering
showed each entity with the name its text uses (under the name guard), judged each SIGNOR fact against its curator
sentence, else open-access full-text sentences, else the abstract, and showed each SIGNOR-derived ACTIVE_FORM
statement as its row's claim. Calibration v4 (explicit positives; DIR, ENT, SIGN, SITE negatives) and a fresh R1-SIGNOR sample
were drawn from papers no earlier panel had judged; both panels ran within the box A2 cap.

**Corrections before registration.** va-v4's hedge list holds stems its whole-word rule cannot match, and its frame
names no site clause although prompt v4 clears a statement only when the text reports its site. Both were adapted
conservatively (hedges matched at a word start; va-v2's site clause), as brief corrections C1 and C2 record; the
frame doc also counts the frame the literal rule would have given.

**What passed.** Every corrupted negative was caught, so TF2 and every per-type bar are met again. The rendering
works as specified: most entities were shown with their text's name, the guard dropped the few names it should, and
no firewall term reached an item.

**What did not.** Calibration v4 fails on TF1, further below the bar than v3, so the gate stays CLOSED and every
route keeps its routes-v2 state. R1-SIGNOR's precision is far below its floor, its whole Wilson interval included,
in every text-slot kind. Open-access full text rarely helped: most papers that needed it have no PMC copy, or none
that may be downloaded, and the rest seldom name both entities in one sentence by a registered name. Source claims
fared worse than other statements in both panels.

**Caveats.** The issuing session set this design after reading P2c's rejected items; it was tested here on fresh
papers only. Calibration positives are explicit by construction (a family verb, both entities named, no hedge, a
residue of the site's type), so TF1 measures the panel on stated claims, except that va-v2's site clause checks the
residue type, not its position: some rejected positives name that residue only at another position (brief LOG).
Positives still assume SIGNOR's curation is right. Context tags (species, system, scope) come from MeSH.

<!-- BEGIN GENERATED (tools/p2d_report.py) -->

| Calibration v4 | Value |
|---|---|
| verdict | FAIL |
| items judged | 60 of 60 (POS 36, NEG 24) |
| TF1 (POS cleared) | 0.6667 (bar 0.8) |
| TF2 (NEG not cleared) | 1.0 (bar 0.9) |
| catch DIR | 6/6 = 1.0 (bar 0.6667) |
| catch ENT | 6/6 = 1.0 (bar 0.6667) |
| catch SIGN | 6/6 = 1.0 (bar 0.6667) |
| catch SITE | 6/6 = 1.0 (bar 0.6667) |
| frame steps | 1_pmid_at_most_3_rows 17291, 2_statement_admitted 10304, 3_fresh_pmid 9881, 4_V3 9881, 5_prefilter_hedge_free_parts_verb 6234, 6_kind1 2816, 7_kind1_text_verb_no_hedge 2802, 8_site_named 2363, claims_without_enzyme_entity_at_step5 16, diagnostic_frame_literal_whole_word_hedges {"7_verb_no_whole_word_hedge": 3027, "8_site_named": 2569}, distinct_pmids_drawn 60, frame_distinct_pmids 1557, frame_source_claims 613, minimum_distinct_pmids 60, name_lookups_failed 0, neg 24, neg_by_type {"DIR": 6, "ENT": 6, "SIGN": 6, "SITE": 6}, neg_skipped {}, pos 36, pos_site_not_named_in_text 0, pos_source_claims 8, pos_with_site 25, rows 43588, site_searches_failed 0, site_unverified_by_reason {"NO_PROTEIN": 1}, site_unverified_skipped 1, state "AS_REGISTERED" |

Diagnostics (never used for the gate): TF1 over positives whose text names their site's residue or that have no site 0.6667 (n 36); POS states by source claim {"False": {"CLEARED": 20, "INSUFFICIENT": 1, "REJECTED": 7}, "True": {"CLEARED": 4, "INSUFFICIENT": 0, "REJECTED": 4}}; NEG states by source claim {"False": {"CLEARED": 0, "INSUFFICIENT": 0, "REJECTED": 23}, "True": {"CLEARED": 0, "INSUFFICIENT": 0, "REJECTED": 1}}.

| R1-SIGNOR v4 | n | CLEARED | REJECTED | INSUFFICIENT | precision | Wilson 95% | floor | state |
|---|---|---|---|---|---|---|---|---|
| all | 100 | 42 | 55 | 3 | 0.433 | [0.3388, 0.5323] | 0.9 | BELOW_FLOOR |
| text slot SENTENCE | 44 | 19 | 22 | 3 | 0.4634 | [0.3206, 0.6125] | | |
| text slot FULL_TEXT | 1 | 0 | 1 | 0 | 0.0 | [0.0, 0.7935] | | |
| text slot ABSTRACT | 55 | 23 | 32 | 0 | 0.4182 | [0.2974, 0.5497] | | |
| source claim True | 34 | 9 | 24 | 1 | 0.2727 | [0.1507, 0.4422] | | |
| source claim False | 66 | 33 | 31 | 2 | 0.5156 | [0.3958, 0.6337] | | |

R1-SIGNOR frame: 1_admitted_signor_traversable 20935, 2_fresh_pmid 18219, 3_not_calibration_v4_pmid 18078, drawn 100, frame_distinct_pmids 7324, fulltext_requests_failed {}, kind3_reasons {"NO_OA_BODY": 18, "NO_PMCID": 29, "NO_SENTENCE_NAMES_BOTH": 8}, n 100, name_lookups_failed 0, site_searches_failed 0, site_unverified_by_reason {"NO_PROTEIN": 2}, site_unverified_skipped 2, source_claims 34, text_slot {"ABSTRACT": 55, "FULL_TEXT": 1, "SENTENCE": 44}.

Rendering, CALIBRATION: items 60, text_slot {"SENTENCE": 60}, sentences_by_kind {"ABSTRACT": 0, "FULL_TEXT": 0, "SENTENCE": 62}, kind3_reasons {}, source_claims 9, entities 120, entities_with_a_name_found 114, entities_shown_with_a_name 114, names_found 120, names_dropped_by_guard 0, names_dropped_by_reason {}, firewall_sentences_dropped 0.

Rendering, R1-SIGNOR: items 100, text_slot {"ABSTRACT": 55, "FULL_TEXT": 1, "SENTENCE": 44}, sentences_by_kind {"ABSTRACT": 0, "FULL_TEXT": 1, "SENTENCE": 44}, kind3_reasons {"NO_OA_BODY": 18, "NO_PMCID": 29, "NO_SENTENCE_NAMES_BOTH": 8}, source_claims 34, entities 200, entities_with_a_name_found 143, entities_shown_with_a_name 139, names_found 161, names_dropped_by_guard 4, names_dropped_by_reason {"OTHER_GENE": 1, "SHORT": 3}, firewall_sentences_dropped 0.

Problem codes, calibration v4 (seat:code count): arbiter:NONE 3, arbiter:NOT_IN_TEXT 1, arbiter:RELATION_TOO_STRONG 1, arbiter:WRONG_ENTITY 1, j1:NONE 24, j1:NOT_IN_TEXT 10, j1:RELATION_TOO_STRONG 1, j1:WRONG_DIRECTION 5, j1:WRONG_ENTITY 4, j1:WRONG_SIGN 6, j1:WRONG_SITE 10, j2:NONE 27, j2:NOT_IN_TEXT 5, j2:RELATION_TOO_STRONG 1, j2:WRONG_DIRECTION 4, j2:WRONG_ENTITY 3, j2:WRONG_SIGN 6, j2:WRONG_SITE 8.

Problem codes, R1-SIGNOR (seat:code count): arbiter:NONE 12, arbiter:NOT_IN_TEXT 2, arbiter:OTHER 4, j1:NEGATED_OR_PROPOSED 1, j1:NONE 46, j1:NOT_IN_TEXT 26, j1:RELATION_TOO_STRONG 2, j1:WRONG_ENTITY 2, j1:WRONG_SIGN 5, j1:WRONG_SITE 18, j2:NEGATED_OR_PROPOSED 2, j2:NONE 48, j2:NOT_IN_TEXT 19, j2:OTHER 5, j2:RELATION_TOO_STRONG 3, j2:WRONG_ENTITY 3, j2:WRONG_SIGN 3, j2:WRONG_SITE 11.

Abstentions, calibration v4: j1 calls_recorded 60, cannot_determine 3, filtered 0, quote_invalid 3, unparseable 0; j2 calls_recorded 60, cannot_determine 7, filtered 6, quote_invalid 1, unparseable 0; arbiter calls_recorded 6, cannot_determine 0, filtered 0, quote_invalid 0, unparseable 0.

Abstentions, R1-SIGNOR: j1 calls_recorded 100, cannot_determine 12, filtered 0, quote_invalid 10, unparseable 0; j2 calls_recorded 100, cannot_determine 10, filtered 6, quote_invalid 2, unparseable 0; arbiter calls_recorded 18, cannot_determine 1, filtered 0, quote_invalid 1, unparseable 0.

Gate: CLOSED (runs/P2D/metrics.json: {"TF1": 0.6667, "TF2": 1.0, "calibration_v4": "FAIL", "catch_per_type": {"DIR": 1.0, "ENT": 1.0, "SIGN": 1.0, "SITE": 1.0}}).

| Route | State | Basis |
|---|---|---|
| R1-ChEMBL | TRAVERSE | registry/routes-v2.json: {"basis_file": "runs/P2B/chembl-check.json", "basis_value": {"all_confirmed": true, "statements_checked": 353}, "state": "TRAVERSE"} |
| R1-UniProt-CA | TRAVERSE | registry/routes-v2.json: {"basis_file": "runs/P2C/uniprot-ca-check.json", "basis_value": {"mismatch_count": 0, "statements_checked": 18}, "state": "TRAVERSE"} |
| R1-SIGNOR | GATED | runs/P2D/metrics.json: {"floor": 0.9, "gate": "CLOSED", "precision": 0.433, "state": "COMPLETE", "wilson95": [0.3388, 0.5323]} |
| R2 | GATED | registry/routes-v2.json: {"basis_file": "runs/P2B/metrics.json", "basis_value": {"R2-V1": 0.4733, "R2-V2": 0.3}, "state": "GATED"} |
| R3 | GATED | registry/routes-v2.json: {"basis_file": "registry/routes-v1.json", "basis_value": null, "state": "GATED"} |

P2d requests per host: eutils.ncbi.nlm.nih.gov 2, rest.uniprot.org 541, www.ebi.ac.uk 8.

Spend (tasks, seat prices): $1.9366 over 345 calls; arbiter:openai/gpt-6.1-sol $0.3825 (24), j1:z-ai/glm-5.3-flash $0.0443 (161), j2:anthropic/claude-opus-5.5 $1.5098 (160).

<!-- END GENERATED -->
