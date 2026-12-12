# Mechanism Map RSI-6 — report

Cycle RSI-6 (`../../HANDOFF-2026-10-14.md`, `../../registry/rsi-v1.json`): a bundle of small fixes at no cost to the R3
store's quarantine, and a family-level mapping for ChEMBL protein complex groups. Every number is in the generated block
below (`../../tools/rsi6_report.py`); this prose and the card type none (rule 8).

**What was done.** The wrappers in `../../tools/rsi6_rules.py` (fixes a to e) run only after the registered step has
refused a row for the fix's own reason, so a row the base admits is unchanged. Fixes a to d (site grammar, the other
end's place, population in region, the replayed place) rebuild store/rsi4's chain into the inert `../../store/rsi6/`
(RSI6_CANDIDATE); fix e builds the inert `../../store/r1cg/` (R1CG_CANDIDATE) from RSI-5's quarantined complex-group
lines. No store row changed (M3); no model call and no network request (M4).

**What it found.** The R3 targets realised close to their audits' estimates; the other end's place exceeds its estimate
because the build resolves ends the audit's name map could not. The precision rules hold back what the hand checks found
wrong: R-SUBTYPE-PAREN (a receptor subtype read as its ligand) and R-SUBTYPE-DROP (a resolved place or cell id that loses
a word of the mention). After both, no admitted pair is WRONG; the UNSURE ones stand as stored. The complex groups gain
family-level BINDS to GRIN only where the member set is identical, the line has a relation and a human affinity line
exists. The new statements add entities and grow the largest component without merging components (M6); M2 corroborates
few of them.

**What is left.** The orchestrator adopted both stores (D-037) after its own re-run of every --check and the self-test,
accepting the drop rule's extra removals and its readings (registered names count as labels, a single plural is folded,
a record without end ids is not judged). `../../registry/targets.json` carries the realised yields (basis CYCLE, each
superseding its audit's record), re-sorted by expected_rows; STORE_SUBTYPE_PAREN is counted, not corrected. NAME_GUARD,
superset families and a paper-level place stay out of scope; maintainer sheet item A3 (the guard scoping) is open.

## API card (for a later cycle: store precision and complex groups)

Tools in `../../tools/`: `R6` = `rsi6_rules`, `S6` = `rsi6_store`, `Y6` = `rsi6_yields`, `T6` = `rsi6_selftest`.
Every new admission passes both precision rules inside the wrapped builder (`R6.RSI6Mixin`, applied by `R6.wrap`); a
held row stays in new-pairs.json with its reason, never in a store.

**R-SUBTYPE-PAREN** (`R6.subtype_paren(name, eid)`; D-034). True when a mention is written `<name>(<one capital or
digit>)` with no space (`R6._SUBTYPE_PAREN`) and its end resolved to `chebi:`: a receptor subtype misread as its ligand.
A protein end is unaffected. The admission is held SUBTYPE_PAREN. `R6.store_subtype_paren()` counts, from the RSI-4
build's mentions, the store/rsi4 statements the rule would affect (targets.json STORE_SUBTYPE_PAREN, which cites
`R6.SUBTYPE_PAREN_VERSION`); it never changes store/rsi4. A later correction cycle starts from that list.

**R-SUBTYPE-DROP** (`R6.subtype_drops(s, r, fixes, names)`, `R6.content_words`; D-036). Fix b, c and d admissions only
(`R6.DROP_FIXES`). For every cell mention (an end resolved to `CL:`) and every place mention (the var id's place part,
else the record's cell population and region), a content word is a token (`R6.tokens`: lower-case letters and digits;
punctuation never counts) found in none of the resolved id's label, the region's label, `R6.NON_CONTENT` and the recorded
qualifier_dropped. Any content word holds the admission SUBTYPE_DROPPED, with its words. A label is the slice's label
plus its registered names (`R6.slice_names`, `../../registry/r3-slice-v1.json`); a single plural 's' is folded; a record
with no end ids is not judged (D-037 accepts these readings). An adjective form of a region name is not folded: it is
held, a known false positive accepted rather than special-cased. No subtype name is written in code; `T6` greps for it.

**Guard scoping** (D-035's guard ruling, interim, maintainer sheet item A3). Importing `R6` installs `rsi4_guard` with no URL
for the whole process (rsi1_guard's closed list, no network). `rsi5_guard`'s closed list, P4 included, applies only
inside `R6.rsi5_scope()`: an audit hook on open, listdir and scandir, active while any scope is open. It covers every
entry point, `RSI6Mixin.record`, `_end` and `_place`, `RulesExt.apply` and `S6`'s keyed records; `R6.scoped` wraps a
function in it. `R6.chain_scope()` suspends it around `rsi4_resolve.build_rsi3` and `rsi4_store.compose` alone: the
unchanged registered R3 chain, whose `load_pools` reads a P4 file that RSI-6's own code never reads. `T6` checks the
refusal in scope, through a scoped step inside chain_scope, and after the chain. A tool that runs no chain (`Y6`, this
report's generator) installs `rsi5_guard` for its whole process instead.

**Family-level complex-group mapping** (fix e; `R6.fplx_member_sets`, `R6.family_for`, `S6.build_r1cg`). A ChEMBL
PROTEIN COMPLEX GROUP target maps to the single fam:FPLX entity whose member set (accessions of the stored family
entities in store/rsi4, store/v3 and store/r1cov) equals its component set. A family whose stores disagree is not used;
a superset family is never used (NO_FAMILY_WITH_IDENTICAL_MEMBER_SET); the statement stays family-level and is never
expanded to members. The lines are RSI-5's `pairs-t2.json` complex-group quarantine; `rsi5_r1cov.record_of` builds each
through store.py's R1 branch. A line without a relation stays UNMAPPED_RELATION, and an end that does not resolve
blocks its line. A relation that needs a quant takes RSI-5's own human Ki/Kd affinity line for the same drug and target
(`r1_chembl.quant_for`, no member fallback, over `rsi5_fetch.load()`); without one the line stays NO_QUANT (D-035's
quant ruling). Superset families or member expansion need a reviewed rule in a later cycle, not a flag.

**Outputs and checks.** `S6 build` writes both stores (statements-b, entities, quarantine-counts, manifest) and
runs/RSI-6/metrics.json and new-pairs.json; `S6 --check` rebuilds them offline into a temp dir and compares. Verdicts
are hand-written in new-pairs-verdicts.json; the build fails while an admission has none. `Y6` writes targets.json from
its pinned base commit; this report's generator reads the outputs and targets.json and rewrites only the block. No
engine loads either store (P3); wiring one in is a registration decision.

<!-- BEGIN GENERATED (tools/rsi6_report.py) -->

Inputs (sha256 of LF bytes, first 16): `runs/RSI-6/metrics.json` dceb05cd6bcad476; `runs/RSI-6/new-pairs.json` 8195622d1ba8389d; `runs/RSI-6/new-pairs-verdicts.json` bce21d484d994868; `runs/RSI-6/pairs-t1.json` 9984243e1e9a9e3f; `store/rsi6/manifest.json` f9b7a1f35048a370; `store/rsi6/statements-b.jsonl` 91c180eeb3aac5a4; `store/r1cg/manifest.json` 055d00399259a6d7; `store/r1cg/statements-b.jsonl` a4ded9fa212a2557; `registry/targets.json` 8bca2caa377ab0aa. `py -B discovery/mechmap/tools/rsi6_store.py --check` rebuilds both stores, metrics.json and new-pairs.json offline; `py -B discovery/mechmap/tools/rsi6_yields.py --check` rebuilds targets.json; `py -B discovery/mechmap/tools/rsi6_report.py --check` rebuilds this block. Rules rsi6-rules/v1.4, store tool rsi6-store/v1.1.

**M1, admission** (new statements; a statement counts once, under its pair-list fix):

| Fix | Target | Rule | New statements |
|---|---|---|---|
| a | SITE_UNPARSED | SITE_GRAMMAR: one phospho-acceptor residue and one position, bracketed forms read | 5 |
| b | VARIABLE_WITHOUT_PLACE | OTHER_END_PLACE: the place the same statement's other end names | 10 |
| c | PLACE_AMBIGUOUS | POPULATION_IN_REGION extended: '<population> in the <region>', one CL and one UBERON id | 2 |
| d | PLACE_RESOLVES_ON_REPLAY | REPLAY_PLACE: the end's own place text, the same words as its NEURON_AT_REGION region, resolves alone | 1 |
| e | R1_COMPLEX_GROUP_TARGETS | COMPLEX_GROUP_FAMILY: the FamPlex family with the identical member set, family-level only | 5 |

- store/rsi6: new 18, statements in total 2245; store/r1cg: new 5, by family fam:FPLX:GRIN 5, duplicate lines 0
- held by ruling: SUBTYPE_DROPPED 6 (P3A:9096399:5, P3C:16758237:7, P3E:25843402:0, P3E:25843402:2, P3E:38978598:3, P3E:38978598:4); SUBTYPE_PAREN 0; store/r1cg quarantined: NO_FAMILY_WITH_IDENTICAL_MEMBER_SET 7, NO_QUANT 2, UNMAPPED_RELATION 1
- unexplained new statements 0; fixed statements not new 0

**M2, database corroboration** (tools/rsi1_store.py m2(): (subject, object, sign) against store/v3 R1 records):

| New statements | Statements | Grades | Exact share | Exact or family share |
|---|---|---|---|---|
| rsi6_new | 18 | EXACT 1, FAMILY_LEVEL 4, NONE 13 | 0.0556 | 0.2778 |
| r1cg_new | 5 | NONE 5 | 0.0 | 0.0 |

**M3, regressions** against store/rsi4: 0; rows identical 2227 of 2227; changed 0, missing 0; candidates kept RSI1_CANDIDATE 67/67; RSI3_CANDIDATE 42/42; protected stores rsi4, v3, r1cov: digest unchanged True, git status entries 0, r1cg stmt_ids already in r1cov or rsi4 0.

**M4, cost**: model calls 0, requests 0, spend $0; points from the loop ledger, not this file.

**M5, precision list** (`runs/RSI-6/new-pairs.json`; runs/RSI-6/pairs-t1.json's rows in its order, with this build's admissions (stmt_ids, ends with labels) or its quarantine reasons):

- rows 52; admitted 23 (a 5, b 10, c 2, d 1, e 5), statements 23; verdicts on admitted OK 19, UNSURE 4; on judged rows OK 21, UNJUDGED 3, UNSURE 6, WRONG 5
- the orchestrator's checks: D-034 OK 19, UNSURE 4, WRONG 1; D-036 OK 5, WRONG 4; disagreements with D-034 3 (P3A:27196975:1 UNJUDGED, chembl:CHEMBL220492|CHEMBL2096670 UNJUDGED, chembl:CHEMBL220492|CHEMBL2109241 UNJUDGED), with D-036 0
- WRONG left 0; unlisted admissions 0; verdicts without a row 0; errors 0
- not admitted, by reason: AMBIGUOUS_OBJECT 4, NO_QUANT 2, SUBTYPE_DROPPED 6, UNMAPPED_RELATION 1, UNRESOLVED_OBJECT 10, VALIDATION_M05 1, VARIABLE_WITHOUT_PLACE 5

| Row | Fix | Statement (ids and labels) | Verdict | D-034 | D-036 |
|---|---|---|---|---|---|
| P5N:14529709:13 | a | fam:FPLX:PKA (PKA) PHOSPHORYLATES uniprot:Q9UD71 (PPP1R1B); region None (); cells None () | OK | OK | - |
| P5N:16353915:2 | a | uniprot:Q00535 (CDK5) PHOSPHORYLATES uniprot:Q9UD71 (PPP1R1B); region None (); cells None () | OK | OK | - |
| P5N:16353915:4 | a | fam:FPLX:CK2 (CK2) PHOSPHORYLATES uniprot:Q9UD71 (PPP1R1B); region None (); cells None () | OK | OK | - |
| P5N:30043390:2 | a | fam:FPLX:PKA (PKA) PHOSPHORYLATES uniprot:Q9UD71 (PPP1R1B); region None (); cells None () | OK | OK | - |
| P3A:10363818:1 | b | CL:1001474 (medium spiny neuron) RELEASES var:chebi:16865/UBERON:0002435/release (gamma-aminobutyric acid); region UBERON:0002435 (striatum); cells None () | UNSURE | - | - |
| P3A:21248720:8 | b | var:chebi:29108/UBERON:0002691/release (calcium(2+)) INHIBITS var:uniprot:P14416/UBERON:0002691/activity (DRD2); region UBERON:0002691 (ventral tegmental area); cells None () | OK | OK | - |
| P3A:41120321:0 | b | var:uniprot:P07492/UBERON:0002691/expression (GRP) EXPRESSED_IN CL:0000700 (dopaminergic neuron); region UBERON:0002691 (ventral tegmental area); cells None () | OK | - | OK |
| P3C:18055458:0 | b | var:fam:FPLX:CREB/UBERON:0001882/activity (CREB) ACTIVATES var:CL:1001474/UBERON:0001882/activity (medium spiny neuron); region UBERON:0001882 (nucleus accumbens); cells None () | OK | - | OK |
| P3C:18055458:1 | b | var:fam:FPLX:CREB/UBERON:0001882/activity (CREB) EXCITES var:CL:1001474/UBERON:0001882/firing_rate (medium spiny neuron); region UBERON:0001882 (nucleus accumbens); cells None () | OK | - | OK |
| P3C:25818655:0 | b | var:uniprot:Q96D21/UBERON:0002435/expression (RASD2) EXPRESSED_IN CL:1001474 (medium spiny neuron); region UBERON:0002435 (striatum); cells None () | OK | - | OK |
| P3C:32216748:0 | b | var:fam:FPLX:PKA/UBERON:0005382/activity (PKA) EXCITES var:CL:4023026/UBERON:0005382/firing_rate (direct pathway medium spiny neuron); region UBERON:0005382 (dorsal striatum); cells None () | UNSURE | - | - |
| P3C:40991929:4 | b | var:uniprot:Q96RJ0/UBERON:0001882/activity (TAAR1) PHOSPHORYLATES uniprot:P42261 (GRIA1); region UBERON:0001882 (nucleus accumbens); cells None () | UNSURE | UNSURE | - |
| P3E:26831103:0 | b | var:uniprot:P21728/UBERON:0001882/expression (DRD1) EXPRESSED_IN CL:4023026 (direct pathway medium spiny neuron); region UBERON:0001882 (nucleus accumbens); cells None () | OK | OK | - |
| P3E:26831103:1 | b | var:uniprot:P14416/UBERON:0001882/expression (DRD2) EXPRESSED_IN CL:4023029 (indirect pathway medium spiny neuron); region UBERON:0001882 (nucleus accumbens); cells None () | OK | OK | - |
| P3A:27068462:0 | c | chebi:18243 (dopamine) INCREASES_AMOUNT var:chebi:29108/CL:1001474/level (calcium(2+)); region UBERON:0012170 (core of nucleus accumbens); cells CL:1001474 (medium spiny neuron) | OK | OK | - |
| P3A:27068462:1 | c | uniprot:P21728 (DRD1) INCREASES_AMOUNT var:chebi:29108/CL:1001474/level (calcium(2+)); region UBERON:0012170 (core of nucleus accumbens); cells CL:1001474 (medium spiny neuron) | UNSURE | UNSURE | - |
| P3E:11431506:6 | d | chembl:CHEMBL53 (APOMORPHINE) INHIBITS_FIRING var:CL:0000540/UBERON:0002477/firing_rate (neuron); region UBERON:0002477 (medial globus pallidus); cells None () | OK | OK | - |
| chembl:CHEMBL660|CHEMBL2094124 | e | chembl:CHEMBL660 (AMANTADINE) BINDS fam:FPLX:GRIN (GRIN) | OK | OK | - |
| chembl:CHEMBL742|CHEMBL2094124 | e | chembl:CHEMBL742 (KETAMINE) BINDS fam:FPLX:GRIN (GRIN) | OK | OK | - |
| chembl:CHEMBL807|CHEMBL2094124 | e | chembl:CHEMBL807 (MEMANTINE) BINDS fam:FPLX:GRIN (GRIN) | OK | OK | - |
| chembl:CHEMBL275528|CHEMBL2094124 | e | chembl:CHEMBL275528 (PHENCYCLIDINE) BINDS fam:FPLX:GRIN (GRIN) | OK | OK | - |
| chembl:CHEMBL284237|CHEMBL2094124 | e | chembl:CHEMBL284237 (DIZOCILPINE) BINDS fam:FPLX:GRIN (GRIN) | OK | OK | - |
| P5N:16353915:0 | a | fam:FPLX:PKA (PKA) PHOSPHORYLATES uniprot:Q9UD71 (PPP1R1B); region None (); cells None () | OK | - | OK |

**Held by R-SUBTYPE-DROP** against 1554e03 (admitted statements 1554e03 28, now 23; added 0; D-036 WRONG still admitted 0; listed now: P5N:16353915:0):

| Row | Fix | Held | Mention | Content words | Resolved ids | Verdict at base | D-036 |
|---|---|---|---|---|---|---|---|
| P3A:9096399:5 | b | SUBTYPE_DROPPED | OBJECT place | denervated | UBERON:0005383 | OK | - |
| P3C:16758237:7 | b | SUBTYPE_DROPPED | OBJECT place | striatal | UBERON:0002435 | UNSURE | - |
| P3E:25843402:0 | b | SUBTYPE_DROPPED | OBJECT cell | prototypic | CL:0000540 | UNSURE | WRONG |
| P3E:25843402:2 | b | SUBTYPE_DROPPED | OBJECT cell | arkypallidal | CL:0000540 | UNSURE | WRONG |
| P3E:38978598:3 | b | SUBTYPE_DROPPED | SUBJECT cell | patch | CL:4023026 | UNSURE | WRONG |
| P3E:38978598:4 | b | SUBTYPE_DROPPED | SUBJECT cell | matrix | CL:4023026 | UNSURE | WRONG |

**M6, connectivity** (tools/rsi4_pairs.py connectivity (P7) on the union; reported, not a gate):

| Added | Against | New | Both ends known | Share | New entities | Degree 2+ | Components | Largest component | Merges | New pairs | 2+ PMIDs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rsi6_only | store/rsi4 | 18 | 15 | 0.8333 | 3 | 0 | 4 -> 4 | 360 -> 363 (+3) | 0 | 8 | 0 |
| r1cg_only | store/rsi4 + store/r1cov | 5 | 5 | 1.0 | 0 | 0 | 3 -> 3 | 506 -> 506 (+0) | 0 | 5 | 0 |
| union | store/rsi4 + store/r1cov | 23 | 20 | 0.8696 | 3 | 0 | 3 -> 3 | 506 -> 509 (+3) | 0 | 13 | 0 |

**Target yields** (`registry/targets.json`, 44 targets, 25 with a yield, sorted by expected_rows):

| Target | Rows | Basis | n | Hits | rows_est | expected_rows | Sha | Blocked on |
|---|---|---|---|---|---|---|---|---|
| R1_COVERAGE_DRUGS | 139 | CYCLE | 139 | 187 | 187 | 187.0 | f8e5fe0 | - |
| RESOLVED_NOT_ROUTED | 112 | BOUND | 112 | 112 | 103 | 103.0 | e278734 | […]) |
| DRUG_VIA_CHEBI_ONLY | 427 | CYCLE | 427 | 63 | 63 | 63.0 | 6ef3d2a | - |
| PLACE_CLASS:NON_ANATOMICAL | 83 | AUDIT | 83 | 83 | low 57, high 67 | 57 | 51ae3e9 | maintainer ratification |
| COMPLEX_FORM | 94 | AUDIT | 94 | 54 | 41 | 41 | 677f9cd | maintainer ratification |
| NO_REGISTERED_NAME | 1875 | CYCLE | 1875 | 29 | 29 | 29.0 | e278734 | maintainer box |
| REGISTERED_CLASS:LOSS_OF_FUNCTION | 44 | AUDIT | 44 | 37 | 16 | 16 | 51ae3e9 | maintainer ratification |
| REGISTERED_CLASS:RADIOLIGAND | 40 | AUDIT | 40 | 26 | 13 | 13 | 51ae3e9 | maintainer ratification |
| REGISTERED_CLASS:MIXTURE | 71 | AUDIT | 71 | 28 | 11 | 11 | 677f9cd | maintainer ratification |
| VARIABLE_WITHOUT_PLACE | 231 | CYCLE | 231 | 10 | 10 | 10 | 0a91acc | none |
| AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER | 41 | AUDIT | 41 | 33 | 10 | 10 | 51ae3e9 | maintainer ratification |
| REGISTERED_CLASS:GENOTYPE_OR_STRAIN | 65 | AUDIT | 65 | 15 | 8 | 8 | 677f9cd | maintainer ratification |
| PLACE_NOT_IN_SLICE | 178 | AUDIT | 176 | 7 | 7 | 7.08 | 30b8bfe | maintainer box |
| R1_COMPLEX_GROUP_TARGETS | 15 | CYCLE | 15 | 5 | 5 | 5 | 0a91acc | […] (resolve.py's registered rule quarantines them; HANDOFF-2026-10-13e §8 keeps it) |
| SITE_UNPARSED | 16 | CYCLE | 16 | 5 | 5 | 5 | 0a91acc | none |
| NAME_GUARD | 10 | AUDIT | 10 | - | 5 | 5 | 09901f0 | none |
| REGISTERED_CLASS:RADIOLIGAND_SITE | 46 | AUDIT | 46 | 8 | 3 | 3 | 51ae3e9 | maintainer ratification |
| PLACE_AMBIGUOUS | 3 | CYCLE | 3 | 2 | 2 | 2 | 0a91acc | none |
| PLACE_RESOLVES_ON_REPLAY | 1 | CYCLE | 1 | 1 | 1 | 1 | 0a91acc | none |
| NON_ENTITY_PHRASE | 395 | AUDIT | 395 | 0 | 0 | 0.0 | fdf4f45 | none |
| CODE_FORM_NOT_FOUND | 361 | SAMPLE | 10 | 0 | 0 | 0.0 | aad931b | maintainer box |
| STEREO_OR_ISOMER_FORM | 107 | SAMPLE | 5 | 0 | 0 | 0.0 | aad931b | maintainer box |
| AMBIGUOUS_DISTINCT_IDS | 53 | AUDIT | 53 | 0 | 0 | 0 | 677f9cd | maintainer ratification |
| RSI1_FIX_CLASS_LEFTOVERS | 30 | AUDIT | 36 | 11 | 0 | 0 | 51ae3e9 | none |
| R1_COVERAGE_PROTEINS | 35 | MIXED (SIGNOR AUDIT; ChEMBL SAMPLE; UniProt AUDIT) | 35 | 0 | 0 | 0 | 09901f017ad83a4e95b1b192618e949c2d340b18 | - |

- SITE_UNPARSED (CYCLE, fix a): realised 5 of rows 16; pair-list rows 11; verdicts OK 5; held none; the AUDIT it supersedes: rows_est 6, conservative 4
- VARIABLE_WITHOUT_PLACE (CYCLE, fix b): realised 10 of rows 231; pair-list rows 29; verdicts OK 7, UNSURE 3; held SUBTYPE_DROPPED 6; the AUDIT it supersedes: rows_est 8, conservative 6
- PLACE_AMBIGUOUS (CYCLE, fix c): realised 2 of rows 3; pair-list rows 3; verdicts OK 1, UNSURE 1; held none; the AUDIT it supersedes: rows_est 2, conservative 1
- PLACE_RESOLVES_ON_REPLAY (CYCLE, fix d): realised 1 of rows 1; pair-list rows 1; verdicts OK 1; held none; the AUDIT it supersedes: rows_est 1, conservative 1
- R1_COMPLEX_GROUP_TARGETS (CYCLE, fix e): realised 5 of rows 15; pair-list rows 8; verdicts OK 5; held none; quarantined NO_FAMILY_WITH_IDENTICAL_MEMBER_SET 7, NO_QUANT 2, UNMAPPED_RELATION 1 (accounts for rows True); the AUDIT it supersedes: rows_est 8, upper 15
- STORE_SUBTYPE_PAREN (counted, not corrected): rows 1, expected_rows -
- entries without a yield: 19 (unmeasured, not zero; rank order)

<!-- END GENERATED -->
