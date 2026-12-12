# Mechanism Map P2c — report

**What ran.** Under `REGISTRATION-P2C`, store v3 added every row of SIGNOR's full human dataset to store v2 by the
P2 rules (store v2 itself rebuilds byte for byte inside it); PubMed batches lost to a transient E-utilities outage
were asked once more before registration. Every drawn site statement lists each position its peptide holds in human
isoforms, mouse and rat. Calibration v3 and the R1-SIGNOR sample were drawn from papers no earlier panel had judged;
the UniProt catalytic-activity statements were re-derived from their cached entries; R4(c) added cause facts by rule
(`REGISTRATION-P4-R4C`); the two statement-check-v3 panels ran within the box A2 cap.

**What passed.** The site fix works: every SITE corruption was caught, as were all direction, entity and sign
corruptions, so TF2 and every per-type bar are met. The UniProt check confirms every statement, so that route is
TRAVERSE. R4(c) added exactly the rule's expected drugs and left every c-facts-v2 fact byte-identical. Store v3,
store v2 and the P2 store all pass their `--check`, and the validator is clean on store v3.

**What did not.** Calibration v3 fails on TF1: the positives cleared fall just short of the bar. R1-SIGNOR's
precision is far below its floor, its whole Wilson interval included. Under P7, R1-SIGNOR stays GATED, and P3 regimen
extraction does not start: its gate is a passing calibration v3 (review-p2b P2B-D3).

**Caveats.** The issuing session set this design after reading the P2 and P2b results; it was tested here on fresh
papers only. Calibration positives assume SIGNOR's curation is right: a rejected positive may be a curation error or
a judging error, and this run cannot tell which. Context tags (species, system, scope) come from MeSH, not from the
text. Many R1-SIGNOR items were judged against the abstract fallback, and NOT_IN_TEXT is the judges' commonest problem:
the precision measures statements against the text the panel saw, which may understate SIGNOR's own accuracy; that
reading is untested. The R4(c) co-mention queries name akathisia by design, so they run as C-side requests outside
the B-side firewall, as P0's did.

<!-- BEGIN GENERATED (tools/p2c_report.py) -->

| Calibration v3 | Value |
|---|---|
| verdict | FAIL |
| items judged | 48 of 48 (POS 24, NEG 24) |
| TF1 (POS cleared) | 0.7917 (bar 0.8) |
| TF2 (NEG not cleared) | 1.0 (bar 0.9) |
| catch DIR | 6/6 = 1.0 (bar 0.6667) |
| catch ENT | 6/6 = 1.0 (bar 0.6667) |
| catch SIGN | 6/6 = 1.0 (bar 0.6667) |
| catch SITE | 6/6 = 1.0 (bar 0.6667) |
| frame steps | 1_pmid_at_most_3_rows 17291, 2_statement_admitted 7376, 3_fresh_pmid 7256, 4_V3 7256, 5_names_both_and_site 2268, distinct_pmids_drawn 48, frame_distinct_pmids 1941, minimum_distinct_pmids 48, neg 24, neg_by_type {'DIR': 6, 'ENT': 6, 'SIGN': 6, 'SITE': 6}, pos 24, rows 43588, site_searches_failed 0, site_unverified_by_reason {}, site_unverified_skipped 0, state AS_REGISTERED |

| V-A v3 frame | n | CLEARED | REJECTED | INSUFFICIENT | precision | Wilson 95% | floor | state |
|---|---|---|---|---|---|---|---|---|
| R1-SIGNOR | 100 | 50 | 49 | 1 | 0.5051 | [0.4082, 0.6015] | 0.9 | BELOW_FLOOR |

R1-SIGNOR frame: 1_admitted_signor_traversable 20935, 2_fresh_pmid 18831, 3_not_calibration_v3_pmid 18716, drawn 100, frame_distinct_pmids 7483, n 100, site_searches_failed 0, site_unverified_by_reason {'CANONICAL_RESIDUE_MISMATCH': 2}, site_unverified_skipped 2, text_slot {'ABSTRACT_FALLBACK': 56, 'SENTENCE': 44}.

Problem codes, calibration v3 (seat:code count): arbiter:RELATION_TOO_STRONG 1, j1:NEGATED_OR_PROPOSED 1, j1:NONE 19, j1:NOT_IN_TEXT 9, j1:OTHER 2, j1:WRONG_DIRECTION 3, j1:WRONG_ENTITY 2, j1:WRONG_SIGN 6, j1:WRONG_SITE 5, j2:NEGATED_OR_PROPOSED 2, j2:NONE 20, j2:NOT_IN_TEXT 4, j2:OTHER 1, j2:RELATION_TOO_STRONG 2, j2:WRONG_DIRECTION 3, j2:WRONG_ENTITY 4, j2:WRONG_SIGN 6, j2:WRONG_SITE 5.

Problem codes, R1-SIGNOR (seat:code count): arbiter:NEGATED_OR_PROPOSED 1, arbiter:NONE 4, arbiter:NOT_IN_TEXT 2, arbiter:OTHER 2, j1:NEGATED_OR_PROPOSED 2, j1:NONE 47, j1:NOT_IN_TEXT 28, j1:OTHER 1, j1:RELATION_TOO_STRONG 6, j1:WRONG_ENTITY 1, j1:WRONG_SIGN 1, j1:WRONG_SITE 9, j2:NONE 55, j2:NOT_IN_TEXT 23, j2:OTHER 1, j2:RELATION_TOO_STRONG 8, j2:WRONG_ENTITY 1, j2:WRONG_SIGN 1, j2:WRONG_SITE 10.

Abstentions, calibration v3: j1 calls_recorded 48, cannot_determine 2, filtered 0, quote_invalid 1, unparseable 1; j2 calls_recorded 48, cannot_determine 2, filtered 1, quote_invalid 1, unparseable 0; arbiter calls_recorded 1, cannot_determine 0, filtered 0, quote_invalid 0, unparseable 0.

Abstentions, R1-SIGNOR: j1 calls_recorded 100, cannot_determine 6, filtered 0, quote_invalid 1, unparseable 5; j2 calls_recorded 100, cannot_determine 3, filtered 1, quote_invalid 1, unparseable 0; arbiter calls_recorded 9, cannot_determine 0, filtered 0, quote_invalid 0, unparseable 0.

UniProt catalytic-activity check: reactions NO_PUBMED 14, UNPLACED 26, USED 7; statements 18, confirmed 18, mismatches 0, expected without a statement 0.

Site equivalents: 114 rows; CALIBRATION\|CORRUPTED_SITE\|VERIFIED 6, CALIBRATION\|STATEMENT\|VERIFIED 34, R1-SIGNOR\|STATEMENT\|VERIFIED 74; positions by species HUMAN 306, MOUSE 91, RAT 60.

Store v3: 153245 admitted, 169282 quarantined, 19 C-side; by route R1 21306, R2 131939; by source chembl_rest:ChEMBL_37 353, indra_db_rest:eidos 2032, indra_db_rest:isi 17, indra_db_rest:reach 101096, indra_db_rest:rlimsp 1031, indra_db_rest:sparser 27662, indra_db_rest:trips 101, signor_getdata:getData.php 20935, uniprot_rest:cc_catalytic_activity 18. SIGNOR dataset rows 43588, in store v2 1092, new 42496; new rows: chebi_endpoints_normalised 286, entities_new 7872, entities_v2_names_extended 81, new_admitted 20381, new_c_side 0, new_candidates 49288, new_candidates_active_form 6792, new_duplicate_stmt_ids_merged 5051, new_pmids_cited 7603, new_pmids_fetched 7233, new_pmids_fetched_with_record 7232, new_pmids_retried 401, new_pmids_retried_with_record 400, new_pmids_with_phase1_record 370, new_quarantined 23856, new_rows 42496.

New rows quarantined by reason: INDIRECT_EFFECT 2588, NOT_ROUTED 2, NO_FAMILY_MEMBERS 4138, NO_HUMAN_ORTHOLOGUE 13, NO_SITE 2373, UNMAPPED 14473, UNRESOLVED 261, VALIDATION_M09 8.

R4(c): c-facts-v3 41 facts (38 from c-facts-v2, unchanged); additions: brexpiprazole (chembl:CHEMBL2105760, evidence 2, first 2017-02-01, 2006-01-01 HELD_OUT, 2011-01-01 HELD_OUT, 2016-01-01 EXCLUDED_PRIOR_MENTION); asenapine (chembl:CHEMBL3187365, evidence 3, first 2009-12-01, 2006-01-01 HELD_OUT, 2011-01-01 IN_SLICE, 2016-01-01 IN_SLICE); ziprasidone (chembl:CHEMBL708, evidence 1, first 2013-06-01, 2006-01-01 EXCLUDED_PRIOR_MENTION, 2011-01-01 EXCLUDED_PRIOR_MENTION, 2016-01-01 IN_SLICE). Expected additions: unexpected [], missing [].

| Route | State | Basis |
|---|---|---|
| R1-ChEMBL | TRAVERSE | runs/P2B/chembl-check.json: {"all_confirmed": true, "statements_checked": 353} |
| R1-UniProt-CA | TRAVERSE | runs/P2C/uniprot-ca-check.json: {"mismatch_count": 0, "statements_checked": 18} |
| R1-SIGNOR | GATED | runs/P2C/metrics.json: {"calibration_v3": "FAIL", "floor": 0.9, "precision": 0.5051, "state": "COMPLETE", "wilson95": [0.4082, 0.6015]} |
| R2 | GATED | runs/P2B/metrics.json: {"R2-V1": 0.4733, "R2-V2": 0.3} |
| R3 | GATED | registry/routes-v1.json: null |

P2c requests per host: eutils.ncbi.nlm.nih.gov 51, rest.uniprot.org 397, www.ebi.ac.uk 519.

Spend (tasks, seat prices): $2.0563 over 327 calls; arbiter:openai/gpt-6.1-sol $0.2519 (10), j1:z-ai/glm-5.3-flash $0.3648 (169), j2:anthropic/claude-opus-5.5 $1.4396 (148).

<!-- END GENERATED -->
