# Mechanism Map P2b — report

**What ran.** Under `REGISTRATION-P2B`, the INDRA queries P2 left truncated were finished under the maintainer's
daily rule; UniProt catalytic activity and SIGNOR / INDRA state-activity (`ACTIVE_FORM`) statements were added;
ChEBI endpoints were normalised; the R2 admission rule was applied; and full-text checks were retried for the
statements it admits (NCBI PMC first, Europe PMC as the fallback). Store v2 and the P2 store both rebuild byte for
byte from the caches. V-B v2, a deterministic ChEMBL check, a calibration drawn from SIGNOR's full human dataset and
V-A on fresh items followed, judged with prompt v2. Every number below is generated from the files.

**What passed.** V-B v2 finds every textbook link: DARPP-32 to PP1 through the `ACTIVE_FORM` composition, and
PDE10A to cGMP through UniProt's curated reaction. Every ChEMBL statement keeps its source record's action type,
target and reference. The calibration set was drawn at its registered size.

**What did not.** The calibration fails its bars as measured. Positives clear, and direction, entity and sign
corruptions are caught, but most site corruptions are cleared: prompt v2 accepts a site marked human numbering as
any residue of the same type on that protein, and the site corruption keeps the residue type, so the design cannot
catch it. V-A below is therefore measured by a panel that failed calibration. Both R2 frames stay below the R2
floor, so R2 stays untraversed and P5 runs on R1 and R3; the sensitivity re-score of P2's verdicts under the
admission rule does not lift R2 either. The R1-SIGNOR frame could not be drawn: every paper behind the P2 store's
SIGNOR statements was judged in P2, so no fresh item exists (brief correction C4) and SIGNOR keeps its P2 state.

**Caveats.** The admission rule and the judging design were set after an error analysis of P2's rejections and were
tested only on fresh items. Calibration positives assume SIGNOR's curation is correct; the negatives are synthetic.
Context tags come from MeSH, not from the sentence. UniProt reactions whose participants cannot be placed on a side
by name (transport and protein-residue reactions) were skipped, never guessed (C3).

<!-- BEGIN GENERATED (tools/p2b_report.py) -->

| Calibration v2 | Value |
|---|---|
| verdict | FAIL |
| items judged | 48 of 48 (POS 24, NEG 24) |
| TF1 (POS cleared) | 0.875 (bar 0.8) |
| TF2 (NEG not cleared) | 0.8333 (bar 0.9) |
| catch DIR | 6/6 = 1.0 (bar 0.6667) |
| catch ENT | 6/6 = 1.0 (bar 0.6667) |
| catch SIGN | 6/6 = 1.0 (bar 0.6667) |
| catch SITE | 2/6 = 0.3333 (bar 0.6667) |
| frame steps | 1_pmid_at_most_3_rows 17291, 2_mapped 9093, 3_fresh_pmid 9041, 4_resolved 8250, 5_side_B 8249, 6_valid_V3 8249, 7_fresh_stmt 8249, 8_names_both_and_site 2567, distinct_pmids_drawn 48, frame_distinct_pmids 1993, minimum_distinct_pmids 48, neg 24, neg_by_type {'DIR': 6, 'ENT': 6, 'SIGN': 6, 'SITE': 6}, pos 24, rows 43588, state AS_REGISTERED |

| V-A v2 frame | n | CLEARED | REJECTED | INSUFFICIENT | precision | Wilson 95% | floor | state | sensitivity (P2 items admitted) |
|---|---|---|---|---|---|---|---|---|---|
| R1-SIGNOR | 0 | 0 | 0 | 0 | None | None | 0.9 | NOT_DRAWN | — |
| R2-V1 | 150 | 71 | 79 | 0 | 0.4733 | [0.3951, 0.5529] | 0.7 | BELOW_FLOOR | 0.383 over 94 |
| R2-V2 | 50 | 15 | 35 | 0 | 0.3 | [0.191, 0.4375] | 0.7 | BELOW_FLOOR | 0.325 over 40 |

Problem codes, R2-V1 (seat:code count): arbiter:NONE 4, arbiter:NOT_IN_TEXT 2, arbiter:OTHER 2, arbiter:WRONG_ENTITY 2, j1:NEGATED_OR_PROPOSED 7, j1:NONE 69, j1:NOT_IN_TEXT 50, j1:OTHER 4, j1:RELATION_TOO_STRONG 2, j1:WRONG_DIRECTION 1, j1:WRONG_ENTITY 4, j1:WRONG_SIGN 8, j1:WRONG_SITE 1, j2:NEGATED_OR_PROPOSED 8, j2:NONE 77, j2:NOT_IN_TEXT 30, j2:OTHER 3, j2:RELATION_TOO_STRONG 3, j2:WRONG_DIRECTION 5, j2:WRONG_ENTITY 9, j2:WRONG_SIGN 8.

Problem codes, R2-V2 (seat:code count): arbiter:NEGATED_OR_PROPOSED 2, arbiter:NONE 1, arbiter:NOT_IN_TEXT 1, arbiter:OTHER 1, j1:NEGATED_OR_PROPOSED 4, j1:NONE 16, j1:NOT_IN_TEXT 18, j1:OTHER 2, j1:RELATION_TOO_STRONG 2, j1:WRONG_DIRECTION 2, j1:WRONG_ENTITY 3, j1:WRONG_SIGN 3, j2:NEGATED_OR_PROPOSED 1, j2:NONE 17, j2:NOT_IN_TEXT 10, j2:OTHER 5, j2:RELATION_TOO_STRONG 2, j2:WRONG_DIRECTION 1, j2:WRONG_ENTITY 3, j2:WRONG_SIGN 4.

Problem codes, calibration v2 (seat:code count): arbiter:NONE 6, j1:NEGATED_OR_PROPOSED 1, j1:NONE 22, j1:NOT_IN_TEXT 6, j1:RELATION_TOO_STRONG 1, j1:WRONG_DIRECTION 5, j1:WRONG_ENTITY 3, j1:WRONG_SIGN 6, j1:WRONG_SITE 4, j2:NEGATED_OR_PROPOSED 1, j2:NONE 22, j2:NOT_IN_TEXT 4, j2:RELATION_TOO_STRONG 1, j2:WRONG_DIRECTION 5, j2:WRONG_ENTITY 3, j2:WRONG_SIGN 6, j2:WRONG_SITE 2.

| V-B v2 link | status | match | matching (route\|verification) | noise |
|---|---|---|---|---|
| VB1 | FOUND | FAMILY | R1\|V3 10, R2\|V1 2, R2\|V2 4 | 4 |
| VB2 | FOUND | FAMILY | R1\|V3 4, R2\|V1 2, R2\|V2 14 | 6 |
| VB3 | FOUND | EXACT | R1\|V3 2, R2\|V1 2, R2\|V2 20 | 9 |
| VB4 | FOUND | EXACT | R2\|V1 2, R2\|V2 15 | 24 |
| VB5 | FOUND | EXACT | R1\|V3 2, R2\|V1 2, R2\|V2 16 | 13 |
| VB6 | FOUND | COMPOSITION | R1\|V3 6, R2\|V1 3, R2\|V2 20 | 0 |
| VB7 | FOUND | EXACT | R1\|V3 1 | 0 |
| VB8 | FOUND | EXACT | R1\|V3 2, R2\|V2 6 | 5 |
| VB9 | FOUND | EXACT | R1\|V3 1, R2\|V1 4, R2\|V2 11 | 7 |
| VB10 | FOUND | EXACT | R1\|V3 1 | 0 |

ChEMBL check: 353 statements; AFFINITY|CONFIRMED 322, MECHANISM|CONFIRMED 31; mismatches 0.

Store v2: 132864 admitted, 145426 quarantined, 19 C-side; admitted for use 89643 (R1|V3 861, R1|V4 64, R2|V1 7111, R2|V2 31856, R2|V4 49751). R2 admission: ADMITTED 88718, MIN_PMIDS 31371, SMALL_MOLECULE 11850.

INDRA completion stop reasons: END 1, LOW_EVIDENCE_TAIL 17; new pages 21.

UniProt catalytic activity: NO_PUBMED 14, UNPLACED 26, USED 7.

Full-text retry: EPMC_BODY 182, FAILED_TWICE 360, PMC_BODY 25636; p7_candidate_articles 26178, p7_candidate_statements 58085, p7_fulltexts_with_firewall_term 36, p7_v2 31379, p7_v4_failed_twice 838, p7_v4_quote 25868.

P2b requests per host: db.indra.bio 21, eutils.ncbi.nlm.nih.gov 296, rest.uniprot.org 155, signor.uniroma2.it 1, www.ebi.ac.uk 1903.

Spend (tasks, seat prices): $2.5534 over 535 calls; arbiter:openai/gpt-6.1-sol $0.2065 (21), j1:z-ai/glm-5.3-flash $0.3563 (266), j2:anthropic/claude-opus-5.5 $1.9906 (248).

<!-- END GENERATED -->
