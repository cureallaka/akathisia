# Mechanism Map RSI-3 — report

Cycle RSI-3 (`../../HANDOFF-2026-10-13c.md`, `../../registry/rsi-v1.json`, target NO_REGISTERED_NAME): bulk name sources.
Every number is in the generated block below (`../../tools/rsi3_report.py`); this prose and the card type none (rule 8).

**What was done.** HGNC, FamPlex, the Cell Ontology, UBERON and ChEBI were each downloaded once, cached offline, and turned
into exact-match name indexes (`../../tools/rsi3_sources.py`). Resolver v5.1 (`../../tools/rsi3_resolve.py`) runs them after
resolution v4, only on outcomes v4 leaves open; the kind picks the sources; a name resolves only to exactly one id across
them, otherwise it stays AMBIGUOUS (P1). The inert `../../store/rsi3/` carries every store/rsi1 row unchanged (M3).

**What it recovered.** Every new candidate is a protein or a protein family, matched through an HGNC approved symbol, name or
longer alias, or through FamPlex's own curated groundings. The Cell Ontology and UBERON admitted nothing. A hand check of
every new name -> id pair (M5) found one wrong class in S3's build: a short HGNC alias read as a gene. R-SHORT-ALIAS (v5.1)
quarantines short alias and previous symbols. It also drops a few correct short receptor aliases, a cost the orchestrator
accepted when it adopted v5.1 for the RSI method layer.

**What stays out, by rule.** Drug names only ChEBI knows stay DRUG_VIA_CHEBI_ONLY: the store's drug identity is ChEMBL, and
ChEBI's flat files carry no ChEMBL cross-reference (C6); RSI-4 targets them through UniChem. Small molecules ChEBI resolves
outside the r2-admission-v1 list stay RESOLVED_NOT_ROUTED, many without a cached OLS4 record for the is_a test (C9). Small
molecules with several ChEBI ids stay AMBIGUOUS. As in RSI-1, M2 is a weak proxy: the candidates are unjudged.

## API card (for RSI-4)

Tools in `../../tools/`: `rs3` = `rsi3_sources`, `rs5` = `rsi3_resolve`, `r4s` = `rsi1_store`, `rb` = `rs5.rb`. Importing
`rs3` or `rs5` installs `rsi3_guard` with no host (no network; closed paths refused); a fetch tool passes its hosts.
**Caches and indexes.** Downloads sit in `work/cache/rsi3/` (gitignored), named by `runs/RSI-3/sources.json` (url, sha256,
bytes, Last-Modified); `rs3.cached(src, key)` is the path, and `rsi3_fetch.py` re-downloads them. Builders: `rs3.hgnc(path)`,
`famplex(gmap, ents)`, `obo(path, prefix)`, `chebi(names, xref)` return an `Index` whose `.ix` maps a key
(`r3_resolve.key`) to a set of ids; `hgnc` adds `.via` ((key, id) -> HGNC columns) and `.symbol`; `chebi` returns
(chebi, chebi_chembl, equiv). `rsi3_sources.py [--check]` writes `work/rsi3/index-<source>.json` and the counts-only
`runs/RSI-3/indexes.json`. Licences: `registry/licences-v6.json` (`rsi3_licences.py --check`).
**Index loader.** `rs5.Sources.load()` builds every index in memory from the cache. `Sources(ix, labels, brain, hgnc_via,
hgnc_symbol)` takes prebuilt ones (`ix` = {source: {key: ids}} over `SOURCE_ORDER`). `lookup(key, kind)` -> {source: ids}
over `ROUTES[kind]`; `short_alias(key, ids)` is R-SHORT-ALIAS (`SHORT_ALIAS_MAX`, `WEAK_HGNC_COLUMNS`).
**Resolver5** (`rs5.Resolver5(rsi2_resolve.Resolver4D)`, `rs5.VERSION`). `resolve(name, kind, abbrevs, ctx)` is v4 then
`after_v4`, which touches only UNRESOLVED outcomes of a class in `OPEN_CLASSES` and a kind in `ROUTES` (memoised).
`forms()` = the name as written, its abbreviation expansion, and `small_norm` for SMALL_MOLECULE; the first form with a hit
decides. `_v5(o, name, kind, abbrevs)` -> (Out, hit); hit = {sources, key, state, id, cands, cls[, without_rule]} goes to
`self.v5_hits[(ctx, name, kind)]`; `_label` labels ids store v3 lacks. `rb.decided(ids, via)` applies P1;
`rb.Out("UNRESOLVED", cls=...)` quarantines.
**Subclassing.** Override `_v5`: call `super()._v5(...)`, inspect `hit`, return a new (Out, hit), and drop any labels added
for an outcome you reopen. `rsi3_store.Resolver5S` (the r2-admission-v1 step) is the worked example. To build with it,
wrap `rs5.load_part` in `r4s.patched(rs5, Resolver5=YourClass)`, as `rsi3_store.build` does.
**RSI-4 hook (DRUG via ChEBI).** In `Resolver5._v5`, branch `if kind == "DRUG"`: with no `chebi_chembl` entry for the key it
returns `Out("UNRESOLVED", cls=DRUG_VIA_CHEBI_ONLY)` with the ChEBI ids in `hit["cands"]`. Either (a) data: fill
`Sources.ix["chebi_chembl"]` (key -> `chembl:CHEMBL…` ids, composed from the chebi index and a UniChem ChEBI -> ChEMBL map as
`rs3.chebi` composes its `to_chembl`) and pass it to `rsi3_store.build(sources=...)`; the branch then resolves under P1, via
RSI3_CHEBI_CHEMBL, with no code change; or (b) code: override `_v5`, and when `hit["cls"] == rs5.DRUG_CHEBI` map
`hit["cands"]` to ChEMBL ids and call `rb.decided`. Several ChEMBL ids stay AMBIGUOUS (P1). `_label` labels the id with its
matched key (`KIND_OF["chebi_chembl"]` = DRUG). Whether the store admits it is for the RSI-4 build to measure.
**Store.** `rsi3_store.build(out, store_out, runs_out, names_root, cap_dir, sources)` runs `rsi1_store.build` unchanged with
Resolver5S into `work/rsi3/build/` (per-part work files, `v5-hits.jsonl`) and writes `store/rsi3/` and
`runs/RSI-3/{metrics,new-pairs}.json`; CLI `rsi3_store.py build`. `--check` rebuilds offline into a temp dir and compares
those, reading S3's baseline with `git show 27968c8:…` (C13); it still needs the cache and a prior `build` (C14).
`metrics()`, `end_hits()`, `quarantine_rows()` and `resolving_ends()` join hits to rows.
**Precision-list helper.** `rsi3_store.new_pairs(out, store_out, hits, sources)` -> `new-pairs.json`: one row per (name as
written, resolved id) with label, HGNC symbols and columns, keys, sources and the stmt_ids behind it. Verdicts are typed
by hand in `new-pairs-verdicts.json` (`"<name> -> <id>": {verdict, reason}`) and merged; others are UNJUDGED;
`verdicts_without_a_pair` catches stale keys. **Self-test** `rsi3_selftest.py [--fixtures-only]`. **Report** this file.

<!-- BEGIN GENERATED (tools/rsi3_report.py) -->

Inputs: `runs/RSI-3/metrics.json`, `runs/RSI-3/new-pairs.json` (last commit touching them `e278734`), resolution `rsi3-resolution-v5.1`; `py -B discovery/mechmap/tools/rsi3_store.py --check` rebuilds both offline and compares.

**M1, admission** (statements store/rsi3 admits that store/rsi1 did not (RSI3_CANDIDATE); an end counts under the kind and source of the v5 hit that resolved its entity):

- new statements (RSI3_CANDIDATE): 42 (store/rsi1 2122, store/rsi3 2164); without a v5 end 0
- by run: P3A 21, P3C 18, P5N 3
- by kind and source: PROTEIN:famplex 13, PROTEIN:hgnc 16, PROTEIN_FAMILY_OR_COMPLEX:famplex 13
- resolved ends by kind: PROTEIN 29, PROTEIN_FAMILY_OR_COMPLEX 13; by source: famplex 26, hgnc 16; by kind and source: PROTEIN:famplex 13, PROTEIN:hgnc 16, PROTEIN_FAMILY_OR_COMPLEX:famplex 13
- by relation: ACTIVATES 3, ADAPTS_DOWN 2, ADAPTS_UP 5, DECREASES_AMOUNT 5, DEPHOSPHORYLATES 1, FORMS_COMPLEX 3, INCREASES_AMOUNT 13, INHIBITS 3, NECESSARY_FOR 3, PHOSPHORYLATES 4

**v5 outcomes** ((context, name, kind) outcomes the v5 step changed, both parts):

| Kind | Source | State | Class | Outcomes |
|---|---|---|---|---|
| DRUG | chebi | UNRESOLVED | DRUG_VIA_CHEBI_ONLY | 170 |
| PROTEIN | famplex | RESOLVED | - | 36 |
| PROTEIN | hgnc | RESOLVED | - | 17 |
| PROTEIN | hgnc | UNRESOLVED | SHORT_ALIAS | 4 |
| PROTEIN_FAMILY_OR_COMPLEX | famplex | RESOLVED | - | 51 |
| SMALL_MOLECULE | chebi | AMBIGUOUS | - | 31 |
| SMALL_MOLECULE | chebi | RESOLVED_NOT_ROUTED | NO_ROUTE | 52 |

**Quarantined by rule** (rows = R3 rows quarantined with a touched mention, both parts):

| Rule | Outcomes | Distinct | Rows | Rows by reason |
|---|---|---|---|---|
| SHORT_ALIAS | 4 | keys 3, names 3 | 33 | UNRESOLVED_OBJECT 23, UNRESOLVED_SUBJECT 10 |
| RESOLVED_NOT_ROUTED | 52 | ids 36 | 112 | AMBIGUOUS_SUBJECT 3, UNMAPPED_READOUT 6, UNRESOLVED_OBJECT 34, UNRESOLVED_SUBJECT 69 |
| DRUG_VIA_CHEBI_ONLY | 170 | - | 427 | UNMAPPED_READOUT 114, UNRESOLVED_OBJECT 2, UNRESOLVED_SUBJECT 311 |
| AMBIGUOUS small molecules | 31 | - | 84 | AMBIGUOUS_OBJECT 20, AMBIGUOUS_SUBJECT 46, UNMAPPED_READOUT 2, UNRESOLVED_SUBJECT 16 |

- SHORT_ALIAS: R-SHORT-ALIAS (T3b): a hit keyed 3 characters or fewer whose hgnc ids include one named only through HGNC alias_symbol / prev_symbol -> UNRESOLVED class SHORT_ALIAS, whatever the other ids; by kind and source PROTEIN:hgnc 4; state without the rule RESOLVED 4.
- RESOLVED_NOT_ROUTED: r2-admission-v1.json unchanged (ruling): a v5 chebi: SMALL_MOLECULE resolution off the list, not its neutral parent's, not a direct is_a child of a listed id -> UNRESOLVED class NO_ROUTE; outcomes by admission check NOT_LISTED_NOT_A_CHILD 27, NOT_LISTED_NOT_A_CHILD_INCOMPLETE_CACHE 1, NOT_LISTED_NO_CACHED_RECORD 24; distinct ids by admission check NOT_LISTED_NOT_A_CHILD 16, NOT_LISTED_NOT_A_CHILD_INCOMPLETE_CACHE 1, NOT_LISTED_NO_CACHED_RECORD 19.
- Admitted by the admission check: none. AMBIGUOUS, all kinds: SMALL_MOLECULE:chebi 31 outcomes, 84 rows.

**Against S3's build** (store/rsi3/statements-b.jsonl at 27968c8 (sha256 ffe52ddd0cced2fb383b97bef9479dcd1566a04f27913ee84da85be919ef5fb3)): candidates 68 -> 42; removed 26, added 0, removed with a SHORT_ALIAS end 26. Names removed: FLI -> uniprot:Q13045 (rows 23); OTR -> uniprot:P30559 (rows 2); D1R -> uniprot:P21728 (rows 1).

**M2, database corroboration** (tools/rsi1_store.py m2(), unchanged; R1 triples 14847): new RSI3 42 statements, by grade EXACT 2, FAMILY_LEVEL 4, NONE 36; exact 0.0476, exact or family 0.1429. Baseline store r3e: 1986 statements, by grade EXACT 3, NONE 1983; exact 0.0015, exact or family 0.0015. RSI-1's new candidates (reference): 67 statements, by grade EXACT 1, FAMILY_LEVEL 5, NONE 61; exact 0.0149, exact or family 0.0896.

**M3, regressions** against store/rsi1/statements-b.jsonl: 0 of 2122 (missing 0, changed 0); rows identical 2122; RSI1 candidates kept with the same key 67 of 67; against stores r3e/r3f 0 (projection rows identical 2055 of 2055).

**M4, cost**: model calls 0, spend $0; live requests this build 0; downloaded (runs/RSI-3/sources.json) 11 requests, 60,888,505 bytes (T0 10 requests, 60,882,357 bytes; T2's HGNC licence page 6,148 bytes); points: the loop ledger; per-session estimates in the brief's §10 LOG (COMMON RULES rule 8: hand-typed numbers only in the LOG).

**M5, precision list** (`runs/RSI-3/new-pairs.json`; distinct (mention name as written, resolved id) over the v5 RESOLVED outcomes of both parts; rows = store/rsi3 RSI3_CANDIDATE statements with an end the pair resolved; verdicts: runs/RSI-3/new-pairs-verdicts.json, hand-written in S4: label and kind against the name):

- pairs 55, by verdict OK 54, UNSURE 1; statements behind them by verdict OK 42, UNSURE 0; verdicts without a pair 0
- pairs by source: famplex 40, hgnc 15; pairs with rows 23, their rows summed 42 over 42 distinct statements and 18 distinct ids
- not OK: adrenocorticotropic hormone -> uniprot:P01189 (label -, rows 0): UNSURE, ACTH is one POMC cleavage product; precursor-level grounding

| Name | Id | Label | Source | HGNC columns | Rows | Verdict |
|---|---|---|---|---|---|---|
| NMDA receptor | fam:FPLX:GRIN | GRIN | famplex | - | 4 | OK |
| zif 268 | uniprot:P18146 | EGR1 | hgnc | alias_symbol | 4 | OK |
| zif-268 | uniprot:P18146 | EGR1 | hgnc | alias_symbol | 4 | OK |
| PGC-1α | uniprot:Q9UBK2 | PPARGC1A | hgnc | alias_symbol | 3 | OK |
| protein kinase A | fam:FPLX:PKA | PKA | famplex | - | 3 | OK |
| AMPAR | fam:FPLX:GRIA | GRIA | famplex | - | 2 | OK |
| HSP-70 | fam:FPLX:HSPA | HSPA | famplex | - | 2 | OK |
| NMDA receptors | fam:FPLX:GRIN | GRIN | famplex | - | 2 | OK |
| Nav1.6 | uniprot:Q9UQD0 | SCN8A | hgnc | alias_symbol | 2 | OK |
| adenylate cyclase | fam:FPLX:ADCY | ADCY | famplex | - | 2 | OK |
| cAMP-dependent protein kinase | fam:FPLX:PKA | PKA | famplex | - | 2 | OK |
| Galphai | fam:FPLX:G_i_alpha | G_i_alpha | famplex | - | 1 | OK |
| Galphaq | fam:FPLX:G_q_alpha | G_q_alpha | famplex | - | 1 | OK |
| Galphas | fam:FPLX:G_s_alpha | G_s_alpha | famplex | - | 1 | OK |
| NMDAR | fam:FPLX:GRIN | GRIN | famplex | - | 1 | OK |
| PRLR | uniprot:P16471 | P16471 | hgnc | symbol | 1 | OK |
| Rxrgamma | uniprot:P48443 | RXRG | hgnc | alias_symbol | 1 | OK |
| actin filaments | fam:FPLX:F_actin | F_actin | famplex | - | 1 | OK |
| adenylyl cyclase | fam:FPLX:ADCY | ADCY | famplex | - | 1 | OK |
| glutamic acid decarboxylase | fam:FPLX:GAD | GAD | famplex | - | 1 | OK |
| methionine sulfoxide reductase A | uniprot:Q9UJ68 | MSRA | hgnc | name | 1 | OK |
| phosphodiesterases | fam:FPLX:PDE | PDE | famplex | - | 1 | OK |
| protein phosphatases | fam:FPLX:Phosphatase | Phosphatase | famplex | - | 1 | OK |

<!-- END GENERATED -->
