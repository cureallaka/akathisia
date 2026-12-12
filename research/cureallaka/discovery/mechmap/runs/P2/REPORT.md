# Mechanism Map P2 — report

**What ran.** Round-0 seeds fed the curated-database route (ChEMBL mechanisms and affinities, SIGNOR)
and the reader route (INDRA reader evidence, paged breadth-first until the request cap, so the
largest queries keep only their best-supported statements). Pass B routed every cited PubMed record
through the firewall, tagged species, system and scope from MeSH, and checked quotes against
abstracts and a bounded Europe PMC subset. The store rebuilds byte for byte from caches. V-B and the
statement-check panel ran under `REGISTRATION-P2`; every number below is generated from the files.

**V-B.** Most textbook links are found. DARPP-32 inhibiting PP1 appears only with the unmodified
subject (PARTIAL), and the PDE10A to cGMP link is missing: per SPEC §8 a finding about extraction,
not something to patch.

**Calibration.** The frame held too few PMIDs for the registered design (brief correction C6), and
the panel rejected most SIGNOR positives, mainly because the sentence part the registered rule picks
does not state the row (dataset papers). It fails TF1 as measured; V-A below is measured by a panel
that failed calibration.

**V-A.** Every judged frame is below its route's precision floor, with intervals in the table; by
SPEC §8 those statements stop being traversed until re-registered. ChEMBL mechanism records have no
sentence and were not judged. A post-hoc check found rejections do not track whether the entity names
appear verbatim in the sentence; judges mostly reported the relation missing from the sentence, a
wrong entity, a wrong sign, or a negated or proposed finding.

**Caveats.** The positive labels assume SIGNOR's curation and the mapping table are right. The
negative corruptions are synthetic. Most reader evidence is full text, only a bounded subset was
checked, and Europe PMC answered server errors for many articles (C9). Machine-read statements with a
drug agent wait for R3. Context tags come from MeSH, not from the sentence. The generated V-B table's
route column contains unescaped pipes (the registered generator was not edited); `metrics.json` holds
the same values.

<!-- BEGIN GENERATED (tools/p2_report.py) -->

| Calibration | Value |
|---|---|
| verdict | UNDERPOWERED |
| TF1 (POS cleared) | 0.375 (bar 0.8) |
| TF2 (NEG not cleared) | 1.0 (bar 0.9) |
| catch DIR | 2/2 = 1.0 (bar 0.6667) |
| catch ENT | 0/0 = None (bar 0.6667) |
| catch SIGN | 0/0 = None (bar 0.6667) |
| catch SITE | 0/0 = None (bar 0.6667) |

| V-A frame | n | CLEARED | REJECTED | INSUFFICIENT | precision | Wilson 95% | floor | below floor |
|---|---|---|---|---|---|---|---|---|
| R1-SIGNOR | 53 | 32 | 21 | 0 | 0.6038 | [0.4694, 0.7241] | 0.9 | BELOW_FLOOR |
| R1-CHEMBL | 0 | 0 | 0 | 0 | None | None | 0.9 | NOT_JUDGED |
| R2-V1 | 150 | 56 | 94 | 0 | 0.3733 | [0.3, 0.453] | 0.7 | BELOW_FLOOR |
| R2-V2 | 50 | 19 | 31 | 0 | 0.38 | [0.2586, 0.5185] | 0.7 | BELOW_FLOOR |

| V-B link | status | match | matching (route\|verification) | noise |
|---|---|---|---|---|
| VB1 | FOUND | FAMILY | R1|V3 10, R2|V1 2 | 4 |
| VB2 | FOUND | FAMILY | R1|V3 4, R2|V1 2 | 0 |
| VB3 | FOUND | EXACT | R1|V3 1, R2|V1 2, R2|V2 1 | 4 |
| VB4 | FOUND | EXACT | R2|V1 2 | 5 |
| VB5 | FOUND | EXACT | R1|V3 2, R2|V1 2, R2|V2 2 | 5 |
| VB6 | PARTIAL | PARTIAL | R1|V3 4, R2|V1 2, R2|V2 2 | 0 |
| VB7 | FOUND | EXACT | R1|V3 1 | 0 |
| VB8 | FOUND | EXACT | R1|V3 2 | 1 |
| VB9 | FOUND | EXACT | R2|V1 4 | 2 |
| VB10 | MISSING | — | — | 0 |

Store: 131445 admitted, 142950 quarantined, 19 C-side. By route and verification: R1|V3 805, R1|V4 64, R2|V0 83053, R2|V1 11218, R2|V2 603, R2|V4 35702. By scope: IN_SCOPE 95816, NOT_ASSESSED 869, OUT_OF_SCOPE 34760.

Quarantine by route and reason: R1|INDIRECT_EFFECT 7, R1|NON_PROTEIN_TARGET 10, R1|NO_FAMILY_MEMBERS 9, R1|NO_HUMAN_ORTHOLOGUE 1, R1|NO_QUANT 16, R1|NO_SITE 6, R1|UNMAPPED 511, R1|VALIDATION_M09 139, R2|AMBIGUOUS 30, R2|NARY_COMPLEX 3324, R2|NEGATED 231, R2|NOT_ROUTED 445, R2|NO_FAMILY_MEMBERS 904, R2|NO_HUMAN_ORTHOLOGUE 8694, R2|NO_SITE 39210, R2|NO_SUBJECT 2308, R2|STATE_UNRESOLVED 23071, R2|UNMAPPED 3291, R2|UNRESOLVED 59447, R2|VALIDATION_M08 10, R2|VALIDATION_M09 1285, R2|VALIDATION_M13 1.

Requests per host: db.indra.bio 800, eutils.ncbi.nlm.nih.gov 291, raw.githubusercontent.com 3, rest.uniprot.org 153, signor.uniroma2.it 50, www.ebi.ac.uk 4000.

Spend (tasks, seat prices): $3.2542 over 613 calls; arbiter:openai/gpt-6.1-sol $0.4499 (26), j1:z-ai/glm-5.3-flash $0.5167 (308), j2:anthropic/claude-opus-5.5 $2.2875 (279).

<!-- END GENERATED -->
