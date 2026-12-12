# Mechanism Map RSI-5 — report

Cycle RSI-5 (`../../HANDOFF-2026-10-13e.md`, `../../registry/rsi-v1.json`, target R1_COVERAGE_DRUGS): R1 records from
ChEMBL for the store's drugs that had none. Every number is in the generated block below (`../../tools/rsi5_report.py`);
this prose and the card type none (rule 8).

**What was done.** The coverage list (`../../registry/r1-coverage-v1.json`) names the store/rsi4 drugs that no store/v3
R1 statement touches. ChEMBL mechanisms and Ki/Kd affinity lines for them, their targets and documents, and the UniProt,
PubMed and Complex Portal records the resolver asked for were fetched once, under a capped guard that logs every request
(`requests.jsonl`). `r1_chembl.candidates()` ran unedited with its readers swapped for the fetch; store.py's R1 path
resolved and validated each line into the inert `../../store/r1cov/` (R1COV_CANDIDATE). No store row changed (M3).

**What it found.** Most coverage drugs gain an R1 statement, most new statements join entities the union graph already
holds, and the largest component grows (M6). M2 gains nothing: no RSI candidate triple matches a new drug -> target one.
The hand check of every non-single-protein pair and a random sample (M5) found no WRONG pair; the UNSURE selectivity-group
pairs stand as stored, family-level BINDS never expanded to members (orchestrator's ruling). Lines without a document year,
unmapped action types and non-protein targets stay quarantined under the registered rules; untiered statements stay untiered.

**What is left.** ChEMBL's protein complex groups (NMDA, GABA-A and other channels) are quarantined by resolve's registered
rule: a new target, R1_COMPLEX_GROUP_TARGETS, blocked on a reviewed rule in a later cycle, not on money.
`../../registry/targets.json` carries R1_COVERAGE_DRUGS's realised yield (basis CYCLE, superseding the audit's sample),
re-sorted by expected_rows. The orchestrator adopted the store after its own re-run and blind check.

## API card (for a later cycle: R1 coverage of proteins and families)

Tools in `../../tools/`: `r5c` = `rsi5_coverage`, `r5f` = `rsi5_fetch`, `r5r` = `rsi5_r1cov`, `r5s` = `rsi5_store`,
`rp` = `rsi4_pairs`, `r4s` = `rsi1_store`. Every one installs `rsi5_guard` first; its URL patterns are the brief's hosts.

**Where store/r1cov sits.** `../../store/r1cov/` beside store/rsi4 and store/v3, never inside them: `statements-b.jsonl`
(projection, stmt_id order, `rsi5.label` R1COV_CANDIDATE, `extraction.run_id` RSI5), `entities.jsonl`,
`quarantine-counts.json`, `manifest.json`. Written only by `r5s.main()` from `r5r.build(data, lk, maps, pairs_t1, keep)`
run offline over `r5f.load()` (`work/cache/rsi5/`); `--check` rebuilds all six outputs. No engine loads it (P3);
wiring it into an engine is a registration decision, not a cycle step.

**How the chain runs.** `r5c` -> list (`r1-coverage-v1.json`) -> `r5f.bundle(offline)` (mechanism, activity, target and
document pages; `check_page`/`step` validate; caps from `requests.jsonl`) -> `r5r.candidates(data, lk, maps)` (calls
`r1_chembl.candidates` with `mechanisms` and `affinity_lines` swapped, then restored) -> `r5r.resolve_all` (per target
`resolve.Resolver.chembl_target`; SINGLE PROTEIN, PROTEIN FAMILY and PROTEIN COMPLEX resolve, the rest quarantine
NON_PROTEIN_TARGET) -> `r5r.pass_b` / `record_of` (PubMed date, side, pubclass tier) -> `validate.check`.

**Extending to proteins and families.**
- List: a new registry file (never edit `r1-coverage-v1.json`) with `r5c`'s rule over store/rsi4 entities of kind PROTEIN
  and PROTEIN_FAMILY_OR_COMPLEX instead of `chembl:` drugs; covered = an end of a store/v3 R1 statement.
- Fetch: ChEMBL is drug-keyed. A protein needs its ChEMBL target first (a target lookup by UniProt accession: a URL
  pattern the brief must add to the guard), then mechanism and activity pages by `target_chembl_id__in` with
  `r5f.AFFINITY_FILTER` unchanged. Count the drug ends that are not store entities: each is a new entity, not an edge.
- Candidates: `r1_chembl.candidates` seeds on drugs (`A_SEED_DRUG`); seed it with the drugs the target pages return and
  keep the swap pattern of `r5r.candidates`. Protein -> protein R1 needs `r1_signor` (out of scope until a brief names it).
- Families: `chembl_target` already maps PROTEIN FAMILY targets to FAMILY entities; a store famplex family meets a
  ChEMBL family only through a registered mapping. Complex groups wait for R1_COMPLEX_GROUP_TARGETS' reviewed rule.
- Output: a new store directory with its own label and run id (or a new label in r1cov), the same six-file `--check`,
  and M3 against the pinned sha256 of every earlier store (`r5s.BASELINE`'s pattern).

**How M6 is computed on the union.** `r5s.metrics()`: earlier = store/rsi4 rows + `r5s.v3_r1()` (store/v3 rows whose
`extraction.route` is R1); `graph(add)` keeps the `add` rows whose stmt_id is not in earlier and calls
`rp.connectivity(earlier + new, earlier, against)`, ends by `rp.ends` (`r4s.end_entity`, variables stripped). It reports
(a) new statements with both ends known, (b) new entities and degree, (c) components merged and largest-component growth,
(d) new directed pairs. It runs twice: every r1cov statement (`after_all`) and the tiered ones (`after_tiered`).
`drug_share(r1_rows)` gives each RSI label's candidate drugs with an R1 edge. A later store joins by passing
`earlier + r1cov` as earlier and its own rows as `add`, so the earlier cycles' gains are not counted twice.

<!-- BEGIN GENERATED (tools/rsi5_report.py) -->

Inputs (sha256 of LF bytes, first 16): `runs/RSI-5/metrics.json` 3d7d5dbe471ce3d6; `runs/RSI-5/new-pairs.json` 75d4744728bbb1ba; `runs/RSI-5/pairs-t2.json` 13dcc8b77da95879; `store/r1cov/statements-b.jsonl` d5f32e4b48934fc2; `store/r1cov/manifest.json` 397b2eee116c94ef; `registry/r1-coverage-v1.json` 959d1daf3dc847c3; `store/rsi4/statements-b.jsonl` cbbea852d5268f69; `store/rsi4/entities.jsonl` d1485a5f8cd87c6a; `registry/targets.json` 714d5c998c8a5096. `py -B discovery/mechmap/tools/rsi5_store.py --check` rebuilds the store, metrics and pair list offline; `py -B discovery/mechmap/tools/rsi5_report.py --check` rebuilds targets.json's RSI-5 entries and this block.

**M1, admission** (store/r1cov statements (R1COV_CANDIDATE) and candidate lines):

- statements 643: by source CHEMBL_BINDS 608, CHEMBL_MECHANISM 35; drugs gaining a statement 112, of them already an end of a store/v3 R1 statement 0; stmt_ids also in store/v3 R1 0
- by source and relation: CHEMBL_BINDS|BINDS 608, CHEMBL_MECHANISM|AGONIZES 6, CHEMBL_MECHANISM|ANTAGONIZES 17, CHEMBL_MECHANISM|INHIBITS 9, CHEMBL_MECHANISM|INHIBITS_TRANSPORT 2, CHEMBL_MECHANISM|INVERSE_AGONIZES 1
- by source and tier: CHEMBL_BINDS|None 193, CHEMBL_BINDS|T1 277, CHEMBL_BINDS|T3 138, CHEMBL_MECHANISM|None 1, CHEMBL_MECHANISM|T1 13, CHEMBL_MECHANISM|T2 1, CHEMBL_MECHANISM|T3 9, CHEMBL_MECHANISM|T4 11
- by source and verification: CHEMBL_BINDS|V3 571, CHEMBL_BINDS|V4 37, CHEMBL_MECHANISM|V3 35
- quarantined lines by source and reason: CHEMBL_BINDS|NON_PROTEIN_TARGET 13, CHEMBL_BINDS|VALIDATION_M09 116, CHEMBL_MECHANISM|NON_PROTEIN_TARGET 4, CHEMBL_MECHANISM|NO_QUANT 6, CHEMBL_MECHANISM|UNMAPPED 13, CHEMBL_MECHANISM|VALIDATION_M09 10; C side 0

**M2, database corroboration** (tools/rsi1_store.py m2(), unchanged (EXACT, FAMILY_LEVEL by store v3's family table, NONE); R1 triples before 14847, r1cov triples new 643, tiered 449):

| Candidates | Before | After, all r1cov | After, tiered r1cov |
|---|---|---|---|
| RSI1_CANDIDATE | 67 (EXACT 1, FAMILY_LEVEL 5, NONE 61; exact 0.0149, exact or family 0.0896) | 67 (EXACT 1, FAMILY_LEVEL 5, NONE 61; exact 0.0149, exact or family 0.0896) | 67 (EXACT 1, FAMILY_LEVEL 5, NONE 61; exact 0.0149, exact or family 0.0896) |
| RSI3_CANDIDATE | 42 (EXACT 2, FAMILY_LEVEL 4, NONE 36; exact 0.0476, exact or family 0.1429) | 42 (EXACT 2, FAMILY_LEVEL 4, NONE 36; exact 0.0476, exact or family 0.1429) | 42 (EXACT 2, FAMILY_LEVEL 4, NONE 36; exact 0.0476, exact or family 0.1429) |
| RSI4_CANDIDATE | 63 (NONE 63; exact 0.0, exact or family 0.0) | 63 (NONE 63; exact 0.0, exact or family 0.0) | 63 (NONE 63; exact 0.0, exact or family 0.0) |

**M3, regressions** against store/rsi4 and store/v3 as committed at 4b70dc7 (store.sha_lf, pinned): 0 over 9 files (changed 0); r1cov rows written elsewhere 0; also py -B discovery/mechmap/tools/rsi4_store.py --check (logged).

**M4, cost**: model calls 0, spend $0; requests this build 0; cycle ledger (`runs/RSI-5/requests.jsonl`) 66 requests, 15,351,352 bytes; points: the loop ledger; per-session estimates in the brief's §10 LOG.

| Host | Requests | Cap | Bytes | Status |
|---|---|---|---|---|
| eutils.ncbi.nlm.nih.gov | 2 | 20 | 3,817,669 | 200 2 |
| rest.uniprot.org | 4 | 10 | 193,878 | 200 4 |
| www.ebi.ac.uk | 60 | 250 | 11,339,805 | 200 60 |

**M5, precision list** (`runs/RSI-5/new-pairs.json`; pairs-t2.json's drug -> target pairs (ChEMBL ids) in its order, with the resolved store entity; marked: every pair whose target_type is not SINGLE PROTEIN, every F1 pair, and 30 pairs by random.Random(20261013).sample over the unmarked pairs with rows >= 1 and a resolved entity, in pairs-t2.json order (pool 563)):

- pairs 769, with rows 619, statements 643; F1 targets 0; marked by NOT_SINGLE_PROTEIN 80, RANDOM 30
- checked 110, by verdict OK 108, UNSURE 2; statements behind them by verdict OK 87, UNSURE 2; WRONG 0; errors 0
- not OK: CHEMBL1215 -> CHEMBL2097169 (PHENYLEPHRINE -> Adrenergic receptor beta; ADRB1 & ADRB3): UNSURE; CHEMBL517712 -> CHEMBL2095219 (ATROPINE -> Muscarinic acetylcholine receptors; M1 & M2): UNSURE

| Pair | Drug | Target | Type | Entity | Rows | Marks | Verdict |
|---|---|---|---|---|---|---|---|
| CHEMBL3 -> CHEMBL1907589 | NICOTINE | Neuronal acetylcholine receptor; alpha4/beta2 | PROTEIN COMPLEX | cx:uniprot:P17787+uniprot:P43681 | 2 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL701 -> CHEMBL2111463 | BACLOFEN | GABA-B receptor | PROTEIN COMPLEX | cx:CPX-2955 | 2 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL511142 -> CHEMBL237 | BUPRENORPHINE | Kappa-type opioid receptor | SINGLE PROTEIN | uniprot:P41145 | 2 | RANDOM | OK |
| CHEMBL2 -> CHEMBL2094251 | PRAZOSIN | Adrenergic receptor alpha-1 | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094251 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL2 -> CHEMBL2095158 | PRAZOSIN | Adrenergic receptor alpha-2 | PROTEIN FAMILY | fam:FPLX:ADRA2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL2 -> CHEMBL2095203 | PRAZOSIN | Adrenergic receptor alpha | PROTEIN FAMILY | fam:FPLX:ADRA | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL3 -> CHEMBL1907588 | NICOTINE | Acetylcholine receptor; alpha1/beta1/delta/gamma | PROTEIN COMPLEX | cx:uniprot:P02708+uniprot:P07510+uniprot:P11230+uniprot:Q07001 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL3 -> CHEMBL1907591 | NICOTINE | Neuronal acetylcholine receptor; alpha4/beta4 | PROTEIN COMPLEX | cx:uniprot:P30926+uniprot:P43681 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL3 -> CHEMBL1907594 | NICOTINE | Neuronal acetylcholine receptor; alpha3/beta4 | PROTEIN COMPLEX | cx:uniprot:P30926+uniprot:P32297 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL3 -> CHEMBL2109230 | NICOTINE | Neuronal acetylcholine receptor; alpha2/beta4 | PROTEIN COMPLEX | cx:uniprot:P30926+uniprot:Q15822 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL3 -> CHEMBL2109234 | NICOTINE | Neuronal acetylcholine receptor; alpha3/beta2 | PROTEIN COMPLEX | cx:uniprot:P17787+uniprot:P32297 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL3 -> CHEMBL2109236 | NICOTINE | Neuronal acetylcholine receptor; alpha2/beta2 | PROTEIN COMPLEX | cx:uniprot:P17787+uniprot:Q15822 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL11 -> CHEMBL2096904 | IMIPRAMINE | Serotonin (5-HT) receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2096904 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL26 -> CHEMBL2885 | SULPIRIDE | Carbonic anhydrase 3 | SINGLE PROTEIN | uniprot:P07451 | 1 | RANDOM | OK |
| CHEMBL45 -> CHEMBL1945 | MELATONIN | Melatonin receptor type 1A | SINGLE PROTEIN | uniprot:P48039 | 1 | RANDOM | OK |
| CHEMBL45 -> CHEMBL2094268 | MELATONIN | Melatonin receptor | PROTEIN FAMILY | fam:FPLX:MTNR | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL56 -> CHEMBL229 | 8-OH-DPAT | Alpha-1A adrenergic receptor | SINGLE PROTEIN | uniprot:P35348 | 1 | RANDOM | OK |
| CHEMBL56 -> CHEMBL2095200 | 8-OH-DPAT | Serotonin 2 (5-HT2) receptor | PROTEIN FAMILY | fam:FPLX:HTR2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL85 -> CHEMBL214 | RISPERIDONE | 5-hydroxytryptamine receptor 1A | SINGLE PROTEIN | uniprot:P08908 | 1 | RANDOM | OK |
| CHEMBL85 -> CHEMBL234 | RISPERIDONE | D(3) dopamine receptor | SINGLE PROTEIN | uniprot:P35462 | 1 | RANDOM | OK |
| CHEMBL85 -> CHEMBL2094109 | RISPERIDONE | Muscarinic acetylcholine receptor | PROTEIN FAMILY | fam:FPLX:CHRM | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL85 -> CHEMBL2094251 | RISPERIDONE | Adrenergic receptor alpha-1 | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094251 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL85 -> CHEMBL2095158 | RISPERIDONE | Adrenergic receptor alpha-2 | PROTEIN FAMILY | fam:FPLX:ADRA2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL112 -> CHEMBL3510 | ACETAMINOPHEN | Carbonic anhydrase 14 | SINGLE PROTEIN | uniprot:Q9ULX7 | 1 | RANDOM | OK |
| CHEMBL112 -> CHEMBL2094253 | ACETAMINOPHEN | Cyclooxygenase | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094253 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL113 -> CHEMBL2094257 | CAFFEINE | Adenosine A2 receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094257 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL113 -> CHEMBL2111329 | CAFFEINE | Adenosine receptor | PROTEIN FAMILY | fam:FPLX:ADORA | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL113 -> CHEMBL3714531 | CAFFEINE | Palmitoleoyl-protein carboxylesterase NOTUM | SINGLE PROTEIN | uniprot:Q6P988 | 1 | RANDOM | OK |
| CHEMBL165 -> CHEMBL3729 | RESVERATROL | Carbonic anhydrase 4 | SINGLE PROTEIN | uniprot:P22748 | 1 | RANDOM | OK |
| CHEMBL183 -> CHEMBL2094257 | 1,3-DIPROPYL-8-CYCLOPENTYLXANTHINE [DPCPX] | Adenosine A2 receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094257 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL188 -> CHEMBL2096981 | WIN-552122 | Cannabinoid receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2096981 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL465 -> CHEMBL2096981 | DRONABINOL | Cannabinoid receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2096981 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL479 -> CHEMBL3155 | THIORIDAZINE | 5-hydroxytryptamine receptor 7 | SINGLE PROTEIN | uniprot:P34969 | 1 | RANDOM | OK |
| CHEMBL531 -> CHEMBL217 | PERGOLIDE | D(2) dopamine receptor | SINGLE PROTEIN | uniprot:P14416 | 1 | RANDOM | OK |
| CHEMBL596 -> CHEMBL217 | FENTANYL | D(2) dopamine receptor | SINGLE PROTEIN | uniprot:P14416 | 1 | RANDOM | OK |
| CHEMBL596 -> CHEMBL2095205 | FENTANYL | Monoamine oxidase | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2095205 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL597 -> CHEMBL2094251 | PHENTOLAMINE | Adrenergic receptor alpha-1 | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094251 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL597 -> CHEMBL2095158 | PHENTOLAMINE | Adrenergic receptor alpha-2 | PROTEIN FAMILY | fam:FPLX:ADRA2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL597 -> CHEMBL2095203 | PHENTOLAMINE | Adrenergic receptor alpha | PROTEIN FAMILY | fam:FPLX:ADRA | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL629 -> CHEMBL228 | AMITRIPTYLINE | Sodium-dependent serotonin transporter | SINGLE PROTEIN | uniprot:P31645 | 1 | RANDOM | OK |
| CHEMBL629 -> CHEMBL238 | AMITRIPTYLINE | Sodium-dependent dopamine transporter | SINGLE PROTEIN | uniprot:Q01959 | 1 | RANDOM | OK |
| CHEMBL660 -> CHEMBL1907604 | AMANTADINE | Glutamate NMDA receptor; GRIN1/GRIN2A | PROTEIN COMPLEX | cx:CPX-2202 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL708 -> CHEMBL225 | ZIPRASIDONE | 5-hydroxytryptamine receptor 2C | SINGLE PROTEIN | uniprot:P28335 | 1 | RANDOM | OK |
| CHEMBL708 -> CHEMBL2094251 | ZIPRASIDONE | Adrenergic receptor alpha-1 | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094251 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL708 -> CHEMBL2095158 | ZIPRASIDONE | Adrenergic receptor alpha-2 | PROTEIN FAMILY | fam:FPLX:ADRA2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL715 -> CHEMBL219 | OLANZAPINE | D(4) dopamine receptor | SINGLE PROTEIN | uniprot:P21917 | 1 | RANDOM | OK |
| CHEMBL715 -> CHEMBL2094109 | OLANZAPINE | Muscarinic acetylcholine receptor | PROTEIN FAMILY | fam:FPLX:CHRM | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL715 -> CHEMBL2094251 | OLANZAPINE | Adrenergic receptor alpha-1 | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094251 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL715 -> CHEMBL2095158 | OLANZAPINE | Adrenergic receptor alpha-2 | PROTEIN FAMILY | fam:FPLX:ADRA2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL715 -> CHEMBL2095200 | OLANZAPINE | Serotonin 2 (5-HT2) receptor | PROTEIN FAMILY | fam:FPLX:HTR2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL715 -> CHEMBL2331075 | OLANZAPINE | D2-like dopamine receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2331075 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL716 -> CHEMBL2094109 | QUETIAPINE | Muscarinic acetylcholine receptor | PROTEIN FAMILY | fam:FPLX:CHRM | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL716 -> CHEMBL2094251 | QUETIAPINE | Adrenergic receptor alpha-1 | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094251 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL716 -> CHEMBL2095158 | QUETIAPINE | Adrenergic receptor alpha-2 | PROTEIN FAMILY | fam:FPLX:ADRA2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL716 -> CHEMBL2095200 | QUETIAPINE | Serotonin 2 (5-HT2) receptor | PROTEIN FAMILY | fam:FPLX:HTR2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL742 -> CHEMBL1907604 | KETAMINE | Glutamate NMDA receptor; GRIN1/GRIN2A | PROTEIN COMPLEX | cx:CPX-2202 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL807 -> CHEMBL1907603 | MEMANTINE | Glutamate NMDA receptor; GRIN1/GRIN2B | PROTEIN COMPLEX | cx:CPX-285 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL1215 -> CHEMBL2095158 | PHENYLEPHRINE | Adrenergic receptor alpha-2 | PROTEIN FAMILY | fam:FPLX:ADRA2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL1215 -> CHEMBL2097169 | PHENYLEPHRINE | Adrenergic receptor beta; ADRB1 & ADRB3 | SELECTIVITY GROUP | fam:CHEMBL:CHEMBL2097169 | 1 | NOT_SINGLE_PROTEIN | UNSURE |
| CHEMBL14638 -> CHEMBL1916 | CIPROXIFAN | Alpha-2C adrenergic receptor | SINGLE PROTEIN | uniprot:P18825 | 1 | RANDOM | OK |
| CHEMBL17127 -> CHEMBL226 | SCH-58261 | Adenosine receptor A1 | SINGLE PROTEIN | uniprot:P30542 | 1 | RANDOM | OK |
| CHEMBL19224 -> CHEMBL241 | PAPAVERINE | cGMP-inhibited 3',5'-cyclic phosphodiesterase 3A | SINGLE PROTEIN | uniprot:Q14432 | 1 | RANDOM | OK |
| CHEMBL32503 -> CHEMBL2094121 | GABAZINE | GABA-A receptor; alpha-1/beta-3/gamma-2 | PROTEIN COMPLEX | cx:CPX-2167 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL64239 -> CHEMBL2096619 | sq22536 | Phosphatidylinositol 4-kinase, PI4K | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2096619 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL68738 -> CHEMBL2094257 | N6-CYCLOPENTYLADENOSINE | Adenosine A2 receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094257 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL220492 -> CHEMBL2111457 | TOPIRAMATE | Carbonic anhydrase V | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2111457 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL243712 -> CHEMBL1833 | AMISULPRIDE | 5-hydroxytryptamine receptor 2B | SINGLE PROTEIN | uniprot:P41595 | 1 | RANDOM | OK |
| CHEMBL243712 -> CHEMBL2095169 | AMISULPRIDE | Dopamine receptors; D2 & D3 | SELECTIVITY GROUP | fam:CHEMBL:CHEMBL2095169 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL243712 -> CHEMBL2096904 | AMISULPRIDE | Serotonin (5-HT) receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2096904 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL267014 -> CHEMBL2095200 | L-745870 | Serotonin 2 (5-HT2) receptor | PROTEIN FAMILY | fam:FPLX:HTR2 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL267930 -> CHEMBL217 | SPIPERONE | D(2) dopamine receptor | SINGLE PROTEIN | uniprot:P14416 | 1 | RANDOM | OK |
| CHEMBL267930 -> CHEMBL225 | SPIPERONE | 5-hydroxytryptamine receptor 2C | SINGLE PROTEIN | uniprot:P28335 | 1 | RANDOM | OK |
| CHEMBL273575 -> CHEMBL238 | NOMIFENSINE | Sodium-dependent dopamine transporter | SINGLE PROTEIN | uniprot:Q01959 | 1 | RANDOM | OK |
| CHEMBL297453 -> CHEMBL253 | EPIGALOCATECHIN GALLATE | Cannabinoid receptor 2 | SINGLE PROTEIN | uniprot:P34972 | 1 | RANDOM | OK |
| CHEMBL297453 -> CHEMBL4860 | EPIGALOCATECHIN GALLATE | Apoptosis regulator Bcl-2 | SINGLE PROTEIN | uniprot:P10415 | 1 | RANDOM | OK |
| CHEMBL297453 -> CHEMBL6101 | EPIGALOCATECHIN GALLATE | Signal transducer and activator of transcription 1-alpha/beta | SINGLE PROTEIN | uniprot:P42224 | 1 | RANDOM | OK |
| CHEMBL301265 -> CHEMBL234 | PRAMIPEXOLE | D(3) dopamine receptor | SINGLE PROTEIN | uniprot:P35462 | 1 | RANDOM | OK |
| CHEMBL301265 -> CHEMBL1898 | PRAMIPEXOLE | 5-hydroxytryptamine receptor 1B | SINGLE PROTEIN | uniprot:P28222 | 1 | RANDOM | OK |
| CHEMBL301265 -> CHEMBL1941 | PRAMIPEXOLE | Histamine H2 receptor | SINGLE PROTEIN | uniprot:P25021 | 1 | RANDOM | OK |
| CHEMBL382277 -> CHEMBL4506 | EX-527 | NAD-dependent protein deacetylase sirtuin-1 | SINGLE PROTEIN | uniprot:Q96EB6 | 1 | RANDOM | OK |
| CHEMBL464859 -> CHEMBL2094257 | NECA | Adenosine A2 receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094257 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL517712 -> CHEMBL2094109 | ATROPINE | Muscarinic acetylcholine receptor | PROTEIN FAMILY | fam:FPLX:CHRM | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL517712 -> CHEMBL2095219 | ATROPINE | Muscarinic acetylcholine receptors; M1 & M2 | SELECTIVITY GROUP | fam:CHEMBL:CHEMBL2095219 | 1 | NOT_SINGLE_PROTEIN | UNSURE |
| CHEMBL559612 -> CHEMBL2096981 | CP-55940 | Cannabinoid receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2096981 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL1200986 -> CHEMBL2331075 | HALOPERIDOL DECANOATE | D2-like dopamine receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2331075 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL3187365 -> CHEMBL2094251 | ASENAPINE | Adrenergic receptor alpha-1 | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2094251 | 1 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL3 -> CHEMBL2094132 | NICOTINE | Serotonin 3 (5-HT3) receptor | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL79 -> CHEMBL2331043 | LIDOCAINE | Sodium channel alpha subunit | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2331043 | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL137 -> CHEMBL2364041 | METRONIDAZOLE | DNA | NUCLEIC-ACID | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL165 -> CHEMBL383 | RESVERATROL | HL-60 | CELL-LINE | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL165 -> CHEMBL612794 | RESVERATROL | U-937 | CELL-LINE | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL479 -> CHEMBL2331075 | THIORIDAZINE | D2-like dopamine receptor | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2331075 | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL526 -> CHEMBL2093872 | PROPOFOL | GABA-A receptor; anion channel | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL660 -> CHEMBL2094124 | AMANTADINE | Glutamate [NMDA] receptor | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL708 -> CHEMBL2094132 | ZIPRASIDONE | Serotonin 3 (5-HT3) receptor | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL715 -> CHEMBL2094132 | OLANZAPINE | Serotonin 3 (5-HT3) receptor | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL730 -> CHEMBL2111348 | NITROGLYCERIN | Soluble guanylate cyclase | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL742 -> CHEMBL2094124 | KETAMINE | Glutamate [NMDA] receptor | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL807 -> CHEMBL2094124 | MEMANTINE | Glutamate [NMDA] receptor | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL1059 -> CHEMBL2363032 | PREGABALIN | Voltage-gated calcium channel | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL1423 -> CHEMBL2096905 | PIMOZIDE | Dopamine receptor | PROTEIN FAMILY | fam:FPLX:DRD | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL220492 -> CHEMBL2093872 | TOPIRAMATE | GABA-A receptor; anion channel | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL220492 -> CHEMBL2096670 | TOPIRAMATE | Glutamate receptor ionotropic AMPA | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL220492 -> CHEMBL2109241 | TOPIRAMATE | Glutamate receptor ionotropic kainate | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL220492 -> CHEMBL2331043 | TOPIRAMATE | Sodium channel alpha subunit | PROTEIN FAMILY | fam:CHEMBL:CHEMBL2331043 | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL273481 -> CHEMBL2093872 | MUSCIMOL | GABA-A receptor; anion channel | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL275528 -> CHEMBL2094124 | PHENCYCLIDINE | Glutamate [NMDA] receptor | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL284237 -> CHEMBL2094124 | DIZOCILPINE | Glutamate [NMDA] receptor | PROTEIN COMPLEX GROUP | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL297453 -> CHEMBL5169266 | EPIGALOCATECHIN GALLATE | BCL2/BAD | PROTEIN-PROTEIN INTERACTION | - | 0 | NOT_SINGLE_PROTEIN | OK |
| CHEMBL370805 -> CHEMBL612442 | COCAINE | Monoclonal antibody (mAb) 2E2 | UNKNOWN | - | 0 | NOT_SINGLE_PROTEIN | OK |

**M6, connectivity** (P5 M6 on the union graph (store/rsi4 + store/v3's R1 statements + store/r1cov) by tools/rsi4_pairs.py connectivity(), unchanged; union before: store/rsi4 2227, store/v3 R1 21306, shared ids 0):

| r1cov | New | Both ends known | Share | Both ends store/rsi4 | New entities | Degree 2+ | Components | Largest component | New pairs | 2+ PMIDs |
|---|---|---|---|---|---|---|---|---|---|---|
| after_all | 643 | 538 | 0.8367 | 239 | 61 | 21 | 164 -> 162 | 5095 -> 5160 (+65) | 601 | 22 |
| after_tiered | 449 | 397 | 0.8842 | 183 | 39 | 8 | 164 -> 162 | 5095 -> 5138 (+43) | 419 | 16 |

Candidate drugs with an R1 edge: RSI1_CANDIDATE before 2/9, after_all 7/9, after_tiered 7/9; RSI3_CANDIDATE before 1/12, after_all 10/12, after_tiered 10/12; RSI4_CANDIDATE before 0/19, after_all 12/19, after_tiered 9/19.

**Target yields** (`registry/targets.json`, 42 targets, 10 with a yield, sorted by expected_rows; fields.expected_rows):

| Target | Rows | Basis | n | Hits | rows_est | Open share | expected_rows | Sha | Blocked on |
|---|---|---|---|---|---|---|---|---|---|
| R1_COVERAGE_DRUGS | 139 | CYCLE | 139 | 187 | 187 | 0.0 | 187.0 | f8e5fe0 | - |
| RESOLVED_NOT_ROUTED | 112 | BOUND | 112 | 112 | 103 | 0.0804 | 103.0 | e278734 | […]) |
| DRUG_VIA_CHEBI_ONLY | 427 | CYCLE | 427 | 63 | 63 | 0.0 | 63.0 | 6ef3d2a | - |
| VARIABLE_WITHOUT_PLACE | 231 | AUDIT | 231 | 57 | 57 | null | 57.0 | 30b8bfe | none |
| NO_REGISTERED_NAME | 1875 | CYCLE | 1875 | 29 | 29 | 0.0 | 29.0 | e278734 | maintainer box |
| PLACE_NOT_IN_SLICE | 178 | AUDIT | 176 | 7 | 7 | 0.0 | 7.08 | 30b8bfe | maintainer box |
| NON_ENTITY_PHRASE | 395 | AUDIT | 395 | 0 | 0 | null | 0.0 | fdf4f45 | none |
| CODE_FORM_NOT_FOUND | 361 | SAMPLE | 10 | 0 | 0 | 0.2438 | 0.0 | aad931b | maintainer box |
| STEREO_OR_ISOMER_FORM | 107 | SAMPLE | 5 | 0 | 0 | 0.2243 | 0.0 | aad931b | maintainer box |
| R1_COMPLEX_GROUP_TARGETS | 15 | CYCLE | 15 | 0 | 0 | 0.0 | 0.0 | f8e5fe0 | […] (resolve.py's registered rule quarantines them; HANDOFF-2026-10-13e §8 keeps it) |

- R1_COVERAGE_DRUGS (CYCLE): frame drugs 139 (in the coverage list 139 of 153); statements 643, drugs gaining a statement 112; edges: frame: pairs 576, to_store_rsi4_entities 204, already_joined_in_store_rsi4 17, new_to_store_rsi4_entities 187, new_by_source {'binds': 172, 'both': 12, 'mechanism': 3}, to_union_entities 476, drugs_with_a_pair 102, drugs_with_a_new_store_rsi4_edge 66; coverage_list: pairs 619, to_store_rsi4_entities 222, already_joined_in_store_rsi4 18, new_to_store_rsi4_entities 204, new_by_source {'binds': 186, 'both': 15, 'mechanism': 3}, to_union_entities 518, drugs_with_a_pair 112, drugs_with_a_new_store_rsi4_edge 75; the SAMPLE it supersedes: n 30, hits 27, rows_est 126 (95% [49, 203])
- R1_COMPLEX_GROUP_TARGETS (CYCLE, unit pairs): 15 pairs, 13 drugs, 7 targets, candidate lines 15 (CHEMBL_BINDS 9, CHEMBL_MECHANISM 6); realised 0; blocked on […] (resolve.py's registered rule quarantines them; HANDOFF-2026-10-13e §8 keeps it)
- entries without a yield: 32 (unmeasured, not zero; rank order)

<!-- END GENERATED -->
