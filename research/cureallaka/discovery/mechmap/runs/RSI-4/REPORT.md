# Mechanism Map RSI-4 — report

Cycle RSI-4 (`../../HANDOFF-2026-10-13d.md`, `../../registry/rsi-v1.json`, target DRUG_VIA_CHEBI_ONLY): drug identity
from ChEBI to ChEMBL through UniChem. Every number is in the generated block below (`../../tools/rsi4_report.py`);
this prose and the card type none (rule 8).

**What was done.** UniChem's ChEBI-to-ChEMBL mapping and one batch of ChEMBL molecule records were downloaded once and
cached (`../../tools/rsi4_bridge.py`, `bridge.json`). Resolution v6 (`../../tools/rsi4_resolve.py`) bridges a DRUG name
that only ChEBI resolves to its ChEMBL parent, and only when it finds exactly one ChEBI id and exactly one parent; several
ChEBI ids, no UniChem row, a short synonym or a stereo shadow keep the outcome open. The inert `../../store/rsi4/` carries
every store/rsi3 row unchanged (M3).

**What it recovered.** Every new candidate has a bridged DRUG subject. A hand check of every new name -> id pair (M5)
found a WRONG pair in T3b's build: the abbreviation AMPA bridged to a single parent, while ChEBI carries the name only
behind a stereo descriptor (C5). R-STEREO-SHADOW (T3c) quarantines such names, and the rebuilt list has no WRONG pair.
M2 finds no R1 record behind any new candidate; R1 covers few of the store's drugs, and that gap is the next target.

**Target yields.** `../../registry/targets.json` carries a measured yield and expected_rows for every target this
program has measured, sorted by expected_rows (`../../tools/rsi4_yields.py --check`). R1_COVERAGE_DRUGS heads it, from
the orchestrator's r1-coverage audit (a sample; rows are new drug -> target edges). RESOLVED_NOT_ROUTED follows, a bound
blocked on the maintainer's ratification of r2-admission-v1. The candidates are unjudged.

## API card (for RSI-5: R1 coverage)

Tools in `../../tools/`: `r4st` = `rsi4_store`, `rv6` = `rsi4_resolve`, `r4s` = `rsi1_store`, `rs3s` = `rsi3_store`.
Importing `r4st` installs `rsi4_guard` with no host (no network; closed paths refused). RSI-5's brief names its hosts.

**How store/rsi4 builds** (`py -B discovery/mechmap/tools/rsi4_store.py [--check]`; `--check` rebuilds and compares).
- `r4st.build(base, store_out, runs_out)`: `rv6.Bridge.load()` (bridge.json and its cached work files) ->
  `rv6.build_rsi3(bridge, out, mid_store, mid_runs, names_root, cap_dir)` (`rs3s`'s build unchanged, resolution v6 in
  Resolver5S's place) -> `r4st.compose(out, mid_store, store_out)` -> `r4st.metrics(...)` -> `metrics.json`; then
  `rsi4_pairs.new_pairs` -> `new-pairs.json`.
- `compose` carries store/rsi3's rows as built and labels the rest `RSI4_CANDIDATE`; `BASELINE` pins T3b's build.
- `m3_against(rows, old, against)` is the regression check; `resolving_hits`, `diag_causes` and `dcause` join a
  statement to the v6 hits and the RSI-1 diagnosis causes behind its ends.

**Where R1 statements enter a store.** None enters an RSI store: store/rsi4 holds R3 rows only. R1 rows live in
`../../store/v3/statements-b.jsonl.gz` (`extraction.route` R1), written by `tools/store.py`: candidates (`r1_chembl`,
`r1_signor`, `r2_indra`) -> `prefetch(res, cands)` -> `resolve_spec(res, spec)` -> `base_record(c)` ->
`write_projection(store_dir, rows)`. Readers: `r4s.m2` (M2) and `rsi4_yields.store_drugs_without_r1`. RSI-5's hook is a
new step after `r4st.compose`: R1 records for its coverage list, built on store.py's path into its own work dir and
appended under a new label, with M3 against store/rsi4.

**`r1_chembl.candidates(seeds, maps, lk, release, run_id)`.** Drugs = `a_seed_drugs(seeds)` (rows with source
`A_SEED_DRUG`); per drug `mechanisms(d)` (live mechanism API) -> CHEMBL_MECHANISM candidates, relation from
`maps["chembl_action_types"]` (UNMAPPED kept with `map_reason`); then `affinity_lines(drugs)` -> BINDS candidates.
`affinity_lines` reads `registry/affinity-v1.jsonl`, whose drug list came from engagement's `drugs()`: RSI-5 passes its
own coverage list as `seeds` and its own affinity lines (same shape: chembl, target_chembl_id, n, median_pchembl,
document_chembl_ids) in place of that file.

**`resolve.Resolver.chembl_target(tid)`** -> (entity, species) by `target_type`; SINGLE PROTEIN needs exactly one
component accession (`Resolver.protein`), otherwise `Quarantine("UNRESOLVED")`. `resolve.Lookups` batches and caches.

**Affinity filter (`tools/panel/engagement.py`, inside `affinity()`).** Copy the filter only: activity rows by
molecule_chembl_id with standard_type__in Ki,Kd, target_organism Homo sapiens and a pchembl_value; median pChEMBL per
(drug, target) with its document ids. Never call `drugs()`: it reads evaluation-layer files. Never call `affinity()`
itself either: it reads `runs/P0/engagement/drugs.json` and overwrites `registry/affinity-v1.jsonl`.

**Frame.** `rsi4_yields.r1_frame(audit)`: the r1-coverage audit's ids still in store/rsi4 (R1_COVERAGE_DRUGS rows).
The audit's `5_registration` asks RSI-5 for its own registered coverage list and affinity table.

<!-- BEGIN GENERATED (tools/rsi4_report.py) -->

Inputs (sha256 of LF bytes, first 16): `runs/RSI-4/metrics.json` 8db945f9fac98a9a; `runs/RSI-4/new-pairs.json` e504acda08647c0b; `registry/targets.json` dee0f2d7c0d8ce58. Resolution `rsi4-resolution-v6`; `py -B discovery/mechmap/tools/rsi4_store.py --check` rebuilds the first two offline and `py -B discovery/mechmap/tools/rsi4_yields.py --check` the third.

**M1, admission** (statements store/rsi4 admits that store/rsi3 did not (RSI4_CANDIDATE); an end counts under the kind and source of the v6 hit that resolved its entity; cause BRIDGE_END when one of those hits came through the bridge (sources chebi+unichem, via RSI4_UNICHEM)):

- new statements (RSI4_CANDIDATE): 63 (store/rsi3 2164, store/rsi4 2227); by cause BRIDGE_END 63
- by run: P3A 30, P3C 15, P3E 18
- by kind and source: DRUG:chebi+unichem 63, PROTEIN_FAMILY_OR_COMPLEX:famplex 1; resolved ends by kind and source: DRUG:chebi+unichem 63, PROTEIN_FAMILY_OR_COMPLEX:famplex 1; bridged ends by kind and role: DRUG:SUBJECT 63
- by relation: ACTIVATES 4, ADAPTS_UP 1, CONTRIBUTES_TO 9, DECREASES_AMOUNT 7, EXCITES 12, INCREASES_AMOUNT 8, INHIBITS 17, INHIBITS_FIRING 5
- bridged outcomes 72 (32 distinct ids), by RSI-1 diagnosis cause CHEMBL_SPELLING_VARIANT 2, CODE_FORM_NOT_FOUND 13, NOT_IN_RSI1_DIAGNOSIS 7, NO_REGISTERED_NAME 44, STEREO_OR_ISOMER_FORM 6; bridged rows by cause CHEMBL_SPELLING_VARIANT 3, CODE_FORM_NOT_FOUND 12, NO_REGISTERED_NAME 48

**v6 outcomes of DRUG_VIA_CHEBI_ONLY names, by bridge class:**

| Bridge class | v6 state | Class | Outcomes |
|---|---|---|---|
| NO_UNICHEM_ROW | UNRESOLVED | DRUG_VIA_CHEBI_ONLY | 55 |
| SEVERAL_CHEBI | UNRESOLVED | DRUG_VIA_CHEBI_ONLY | 27 |
| SHORT_SYNONYM | UNRESOLVED | DRUG_VIA_CHEBI_ONLY | 9 |
| SHORT_SYNONYM | UNRESOLVED | SHORT_SYNONYM | 6 |
| UNIQUE_PARENT | AMBIGUOUS | STEREO_SHADOW | 1 |
| UNIQUE_PARENT | RESOLVED | - | 72 |

- SHORT_SYNONYM: 15 short-key outcomes over 11 keys; by class without the rule NO_UNICHEM_ROW 1, SEVERAL_CHEBI 8, UNIQUE_PARENT 6
- STEREO_SHADOW (R-STEREO-SHADOW): 1 outcomes over 1 keys; state without the rule DRUG:RESOLVED 1; rows 4

**Quarantined by rule** (rows = R3 rows quarantined with a touched mention, both parts):

| Rule | Outcomes | Rows | Rows by reason |
|---|---|---|---|
| DRUG_VIA_CHEBI_ONLY | 91 | 224 | UNMAPPED_READOUT 75, UNRESOLVED_SUBJECT 149 |
| SHORT_SYNONYM | 6 | 17 | UNMAPPED_READOUT 3, UNRESOLVED_OBJECT 2, UNRESOLVED_SUBJECT 12 |
| STEREO_SHADOW | 1 | 4 | AMBIGUOUS_SUBJECT 4 |
| AMBIGUOUS_VIA_BRIDGE | 0 | 0 | none |

- RSI-3's quarantine sections over the v6 hits, rows: AMBIGUOUS_ALL_KINDS 88, AMBIGUOUS_SMALL_MOLECULE 84, DRUG_VIA_CHEBI_ONLY 224, RESOLVED_NOT_ROUTED 112, SHORT_ALIAS 33

**Against T3b's build** (git show cd65451:discovery/mechmap/{store/rsi4/statements-b.jsonl, runs/RSI-4/metrics.json} (sha256 pinned in tools/rsi4_store.py BASELINE)): statements 2230 -> 2227; removed 3 (by the changed end's kind, state and class DRUG:AMBIGUOUS:STEREO_SHADOW 3), added 0, changed 0.

**M2, database corroboration** (tools/rsi1_store.py m2(), unchanged; R1 triples 14847): new RSI4 63 statements, by grade NONE 63; exact 0.0, exact or family 0.0. With a bridged end: 63 statements, by grade NONE 63; exact 0.0, exact or family 0.0. RSI-3's new candidates (reference): 42 statements, by grade EXACT 2, FAMILY_LEVEL 4, NONE 36; exact 0.0476, exact or family 0.1429. Baseline store r3e: 1986 statements, by grade EXACT 3, NONE 1983; exact 0.0015, exact or family 0.0015.

**M3, regressions** against store/rsi3/statements-b.jsonl: 0 of 2164 (missing 0, changed 0); rows identical 2164; candidates kept with the same key: RSI1_CANDIDATE 67 of 67; RSI3_CANDIDATE 42 of 42; against store/rsi1 0 of 2122; against stores r3e/r3f 0 (projection rows identical 2055 of 2055).

**M4, cost**: model calls 0, spend $0; live requests this build 0; downloaded 4 requests, 7,536,638 bytes (ChEMBL molecules 1 requests, 158,835 bytes; sources.json 3 requests, 7,377,803 bytes); points: the loop ledger; per-session estimates in the brief's §10 LOG (COMMON RULES rule 8: hand-typed numbers only in the LOG).

**M5, precision list** (`runs/RSI-4/new-pairs.json`; distinct (mention name as written, ChEMBL id) over the v6 outcomes RESOLVED via RSI4_UNICHEM, both parts; rows = store/rsi4 RSI4_CANDIDATE statements with an end the pair's bridged hit resolved; verdicts: runs/RSI-4/new-pairs-verdicts.json, hand-written in T3b: ChEMBL preferred name, ChEBI id and long form against the name):

- pairs 39, by verdict OK 39; statements behind them 63, by verdict OK 63; flags set F1 3, F2 15, F3 0
- pairs with rows 23; verdicts without a pair: AMPA -> chembl:CHEMBL41873
- not OK: none

| Name | Id | ChEMBL label | ChEBI | Rows | Flags | Verdict |
|---|---|---|---|---|---|---|
| 6-OHDA | chembl:CHEMBL337702 | OXIDOPAMINE | chebi:78741 | 12 | F1 | OK |
| 6-hydroxydopamine | chembl:CHEMBL337702 | OXIDOPAMINE | chebi:78741 | 10 | F1 | OK |
| 6-hydroxydopamine (6-OHDA) | chembl:CHEMBL337702 | OXIDOPAMINE | chebi:78741 | 7 | F1 | OK |
| Ro 60-0175 | chembl:CHEMBL76781 | - | chebi:142183 | 4 | - | OK |
| MPTP | chembl:CHEMBL24172 | - | chebi:17963 | 3 | F2 | OK |
| AM 251 | chembl:CHEMBL285932 | - | chebi:90724 | 2 | - | OK |
| AM251 | chembl:CHEMBL285932 | - | chebi:90724 | 2 | F2 | OK |
| GBL | chembl:CHEMBL95681 | BUTYROLACTONE | chebi:42639 | 2 | F2 | OK |
| LiCl | chembl:CHEMBL69710 | CHLOROLITHIUM | chebi:48607 | 2 | F2 | OK |
| MDMA | chembl:CHEMBL43048 | MIDOMAFETAMINE | chebi:1391 | 2 | F2 | OK |
| MPEP | chembl:CHEMBL66654 | - | chebi:64159 | 2 | F2 | OK |
| SL327 | chembl:CHEMBL3183697 | - | chebi:92211 | 2 | F2 | OK |
| gamma-butyrolactone | chembl:CHEMBL95681 | BUTYROLACTONE | chebi:42639 | 2 | - | OK |
| α-PVP | chembl:CHEMBL205082 | - | chebi:234463 | 2 | F2 | OK |
| 5-CT | chembl:CHEMBL18840 | - | chebi:48292 | 1 | F2 | OK |
| 8-cyclopentyl-1,3-dipropylxanthine | chembl:CHEMBL183 | 1,3-DIPROPYL-8-CYCLOPENTYLXANTHINE [DPCPX] | chebi:73282 | 1 | - | OK |
| CNQX | chembl:CHEMBL222418 | - | chebi:34468 | 1 | F2 | OK |
| Delta(9)-THC | chembl:CHEMBL465 | DRONABINOL | chebi:66964 | 1 | - | OK |
| EGCG | chembl:CHEMBL297453 | EPIGALOCATECHIN GALLATE | chebi:4806 | 1 | F2 | OK |
| EtOH | chembl:CHEMBL545 | ALCOHOL | chebi:16236 | 1 | F2 | OK |
| GBR12935 | chembl:CHEMBL26320 | - | chebi:64093 | 1 | - | OK |
| NECA | chembl:CHEMBL464859 | NECA | chebi:73284 | 1 | F2 | OK |
| SQ22536 | chembl:CHEMBL64239 | - | chebi:90232 | 1 | - | OK |

**M6, connectivity** (P7 (method review #6, item 12): store statements only; ends as entities (rsi1_store end_entity); undirected entity graph; degree = distinct neighbours in the later store; pairs (d) directed, PMIDs from evidence.pmid; reported, not a gate):

| Cycle | Against | New, both ends known | Share | New entities | Degree 2+ | Largest component | New pairs | 2+ PMIDs |
|---|---|---|---|---|---|---|---|---|
| RSI-1 | store/rsi1 minus its RSI1_CANDIDATE rows | 6 | 0.0896 | 12 | 6 | 322 -> 334 | 36 | 7 |
| RSI-3 | store/rsi1 | 23 | 0.5476 | 13 | 1 | 334 -> 344 | 29 | 0 |
| RSI-4 | store/rsi3 | 4 | 0.0635 | 16 | 8 | 344 -> 360 | 40 | 7 |

**Target yields** (`registry/targets.json`, 41 targets, 9 with a yield, sorted by expected_rows; rows × hits / n × (1 − other_end_open_share), null share as 0. The list is sorted by it, descending (ties keep rank order); entries without a yield follow in rank order: unmeasured, not zero. rank keeps method.sort's upper-bound order. CYCLE yields are realised, not remaining; R1_COVERAGE_DRUGS's rows are its frame's drugs and its hits are edges, so its expected_rows is in rows (new drug->target edges) like every other entry's):

| Target | Rows | Basis | n | Hits | rows_est | Open share | expected_rows | Sha | Blocked on |
|---|---|---|---|---|---|---|---|---|---|
| R1_COVERAGE_DRUGS | 139 | SAMPLE | 30 | 27 | 126 | null | 125.1 | cd65451 | - |
| RESOLVED_NOT_ROUTED | 112 | BOUND | 112 | 112 | 103 | 0.0804 | 103.0 | e278734 | […]) |
| DRUG_VIA_CHEBI_ONLY | 427 | CYCLE | 427 | 63 | 63 | 0.0 | 63.0 | 6ef3d2a | - |
| VARIABLE_WITHOUT_PLACE | 231 | AUDIT | 231 | 57 | 57 | null | 57.0 | 30b8bfe | none |
| NO_REGISTERED_NAME | 1875 | CYCLE | 1875 | 29 | 29 | 0.0 | 29.0 | e278734 | maintainer box |
| PLACE_NOT_IN_SLICE | 178 | AUDIT | 176 | 7 | 7 | 0.0 | 7.08 | 30b8bfe | maintainer box |
| NON_ENTITY_PHRASE | 395 | AUDIT | 395 | 0 | 0 | null | 0.0 | fdf4f45 | none |
| CODE_FORM_NOT_FOUND | 361 | SAMPLE | 10 | 0 | 0 | 0.2438 | 0.0 | aad931b | maintainer box |
| STEREO_OR_ISOMER_FORM | 107 | SAMPLE | 5 | 0 | 0 | 0.2243 | 0.0 | aad931b | maintainer box |

- R1_COVERAGE_DRUGS: frame 140 drugs at the audit, 139 now (left the store: chembl:CHEMBL41873; sampled drugs that left 0); rows_est 126 at frame 140, 95% [49, 203] (bootstrap [51, 215]); drugs with edges in the sample 9 of 30, estimated 42 (95% [23, 68]); store drugs 169, without R1 153
- entries without a yield: 32 (unmeasured, not zero; rank order)

<!-- END GENERATED -->
