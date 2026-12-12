# Mechanism Map — registration status

Updated 2026-12-05 (UTC): the runs that had no row here (PLACES-AUDIT, RSI-7, RSI-7b, RSI-8, FINAL-CLAIMS-V1, B1-B3, M1), and the adoption, tag and push state that changed after a row was written, are in **Status on 2026-12-05** at the end of this file. It is appended so that the line numbers the briefs cite stay valid. The paragraph below was last updated 2026-10-05 (UTC); the file was first written 2026-10-04 (UTC, `d6642c8`). **P0, P2 and P4-CFACTS are registered.** P0: `REGISTRATION-P0.json`, committed alone at
`ad0b60f` (made at `7af2f5b`, 82 files). The P0 items were completed by the agent brief
`../HANDOFF-2026-10-04.md`.

Registration happens in commits that hash every governing file (`../tools/register.py`, SPEC.md
P9), always before the first call they govern. `register.py audit <STAGE>` checks a record against
its own commit; `verify` checks it against the working tree, which fails by design once a later
step writes a result into a registered file.

## P0 items

| # | Item | File | State | Open |
|---|---|---|---|---|
| 1 | Maintainer decisions D1–D11 | `../SPEC.md` §15 | DONE (ticked 2026-10-04) | — |
| 2 | Firewall term list | `terms-v1.json` | DRAFTED; checker self-test PASS | — |
| 3 | Vocabulary and relations | `vocab-v1.json` | DRAFTED; validator self-test PASS | — |
| 4 | Path templates | `templates-v1.json` | DRAFTED | FB1 (G2) stays OPEN this registration: G2 = UNASSESSABLE until it exists |
| 5 | Nulls N1–N3 | `nulls-v1.json` | DRAFTED | — |
| 6 | Cutoffs | `cutoffs-v1.json` | DRAFTED (D4) | — |
| 7 | Thresholds | `thresholds-v1.json` | DRAFTED | dose-class values are P2 (P0 registers the label sources) |
| 8 | Budgets | `budgets-v1.json` | CONFIRMED by the maintainer 2026-10-04 | — |
| 9 | Hosts | `hosts-v1.json` | DRAFTED (D8); openFDA added | — |
| 10 | Licences | `licences-v1.json` | REVIEWED; INDRA DB and Complex Portal owner-approved 2026-10-04 | UMLS application pending; INDRA DB key request on hold: db.indra.bio serves anonymous queries (checked 2026-10-05); ask for a key before sustained use |
| 11 | Bridge table | `bridge-v1.json` | sources and panel mapping review recorded (brief T4; `../runs/P0/bridge-*`); unusable rows reviewed, kept unusable (`review-p0-2026-10-04.json`, owner-delegated); relief-by-movement replacement M4 sourced and review-cleared (`../tools/panel/bridge-r1.mjs`) | — |
| 12 | C-fact set | `c-facts-v1.jsonl` + `.meta.json` (`../tools/derive_c.py`) | REGISTERED in P0 as drafted, with its rule (SPEC §8): 47 facts; earliest anchors applied (`c-anchors-v1.jsonl`); new-drug set `newdrugs-v1.jsonl` over `drug-universe-v1.json` (brief T5); held out 6 / 5 / 4; MIXED new drugs excluded from scoring (review) after a label route (`newdrugs-label-v1.jsonl`, box H1) | frozen at P4 (below): only the triple check can remove a fact |
| 13 | Controls | `controls-v1.json` | treatment side DERIVED (9); cause side DERIVED (brief T5); review vetoes chlorpromazine (`review-p0-2026-10-04.json`) | — |
| 14 | Engagement sources | `engagement-sources-v1.json` | 3 verified entries; affinity, PET-source and US-label lists per drug (`affinity-v1.jsonl`, `occupancy-sources-v1.jsonl`, `label-sources-v1.jsonl`; box H1 ticked by the maintainer 2026-10-05) | dose classes and occupancy values are phase P2 |
| 15 | Panel seats | `seats-v1.json`, `prompts/`, `seatcal-amendment-1.json`, `seatcal-amendment-2.json` | gate run (brief T2), re-run under amendment 1 (cache-priced served check), then a fresh run on the audited set (amendment 2): Sol PASSES; arbiter = `openai/gpt-6.1-sol` (P0 task panels were adjudicated by Astra, registered then) | — |
| 16 | Sealed comparator | `sealed.json` | DONE: sealed and verified; maintainer metadata recorded | — |
| 17 | Registration | `REGISTRATION-*.json` | SEATCAL, SEATCAL-A1, SEATCAL-A2, P0PANEL, P0PANEL-L and P0 committed; all pass `register.py audit` | P4-CFACTS after G0 v3 (below) |

## Tools

| Tool | State |
|---|---|
| `tools/validate.py` (17 rules, fixtures) | self-test PASS |
| `tools/firewall.py` (F2 checks, F3 routing) | self-test PASS; live routing checked |
| `tools/seal_comparator.py` | sealed; verify OK |
| `tools/derive_c.py` (`--tf`, `--anchors`, `--out`, meta sidecar) | `--check` OK; options tested on throwaway inputs |
| `tools/register.py` (write / verify / audit registration records) | six records written; audit OK on all |
| `swarm/router.mjs` pass-through (reasoning, provider, seed, usage; served model/provider) | `node swarm/test-router-passthrough.mjs` PASS |
| Panel runner for the new prompts (`tools/panel/`, adapted from G0 v2's panel tools; brief T1) | `node tools/panel/selftest.mjs` PASS; P0 report `tools/panel/p0-report.mjs --check` |
| P2 pipeline (`tools/net.py`, `famplex.py`, `resolve.py`, `seeds.py`, `r1_chembl.py`, `r1_signor.py`, `r2_indra.py`, `mappings.py`, `passb.py`, `store.py`, `vb.py`, `make_sc_calibration.py`, `va.py`, `p2_report.py`; brief 2026-10-05) | `py -B tools/selftest_p2.py` PASS; `store.py --check`, `vb.py --check`, `make_sc_calibration.py --check`, `va.py --check`, `p2_report.py --check` OK |
| Panel P2 parameters (`MM_RUN=P2`, task `statement-check`) | `node tools/panel/selftest-p2.mjs` PASS (through `selftest_p2.py`) |
| P2b pipeline (`tools/net_p2b.py`, `r2_complete.py`, `chebi.py`, `r1_uniprot_ca.py`, `cands_v2.py`, `validate_v3.py`, `admission.py`, `passb_p2b.py`, `store_v2.py`, `items_v2.py`, `chembl_check.py`, `p2b_report.py`; `--version 2` of `vb.py`, `make_sc_calibration.py`, `va.py`; brief 2026-10-05b) | `py -B tools/selftest_p2b.py` PASS; `store_v2.py --check`, `admission.py --check`, `chembl_check.py --check`, `p2b_report.py --check` and the three `--version 2 --check` OK; the P2 files above stay byte-identical (brief correction C2) |
| Panel P2b parameters (`MM_RUN=P2B`, task `statement-check-v2`) | `node tools/panel/selftest-p2b.mjs` PASS (through `selftest_p2b.py`) |
| P2c pipeline (`tools/net_p2c.py`, `store_v3.py`, `sites.py`, `items_v3.py`, `make_sc_calibration_v3.py`, `va_v3.py`, `uniprot_ca_check.py`, `derive_r4c.py`, `p2c_report.py`; brief 2026-10-05c) | `py -B tools/selftest_p2c.py` PASS; `store_v3.py --check`, `make_sc_calibration_v3.py --check`, `va_v3.py --check`, `sites.py --check`, `uniprot_ca_check.py --check`, `derive_r4c.py --check` and `p2c_report.py --check` OK; the P2 and P2b stores still pass their checks and their hashed tools are unchanged |
| Panel P2c parameters (`MM_RUN=P2C`, task `statement-check-v3`) | `node tools/panel/selftest-p2c.mjs` PASS (through `selftest_p2c.py`) |
| P2d pipeline (`tools/net_p2d.py`, `names.py`, `ft_sentences.py`, `items_v4.py`, `make_sc_calibration_v4.py`, `va_v4.py`, `p2d_report.py`; brief 2026-10-06) | `py -B tools/selftest_p2d.py` PASS; `make_sc_calibration_v4.py --check`, `va_v4.py --check` and `p2d_report.py --check` OK; the P2, P2b and P2c self-tests still pass and no manifest-hashed tool changed |
| Panel P2d parameters (`MM_RUN=P2D`, task `statement-check-v4`) | `node tools/panel/selftest-p2d.mjs` PASS (through `selftest_p2d.py`) |
| P3a pipeline (`tools/net_p3a.py`, `sites_v5.py`, `items_v5.py`, `make_sc_calibration_v5.py`, `r3_ids.py`, `r3_select.py`, `r3_resolve.py`, `r3_store.py`, `r3_gate.py`, `r3_diag.py`, `readout_review.py`, `p3a_report.py`; brief 2026-10-06b) | `py -B tools/selftest_p3a.py` PASS; `make_sc_calibration_v5.py --check`, `r3_select.py --check`, `r3_store.py --check`, `r3_gate.py gate --check` and `p3a_report.py --check` OK; the P2d and panel self-tests still pass and no manifest-hashed tool changed |
| Panel and extractor P3a (`MM_RUN=P3A`, `tools/panel/panel-p3a.mjs`, `r3_extract.mjs`, tasks `statement-check-v5` and `readout-review`) | `node tools/panel/selftest-p3a.mjs` PASS (through `selftest_p3a.py`) |
| P5x engine (`engine/`: `graph.py`, `levels.py`, `states.py`, `search.py`, `run.py`, `report.py`; brief 2026-10-06c) | `py -B engine/selftest.py` PASS on synthetic graphs (`engine/fixtures/`); `engine/run.py --check` identical; `engine/report.py --check` OK |
| P3b pipeline (`tools/net_p3b.py`, `r3b_resolve.py`, `r3b_store.py`, `readout_v2.py`, `seat_gate.py`, `r3b_gate.py`, `r3b_diag.py`, `p3b_report.py`, `p3b_report2.py`; brief 2026-10-06d) | `py -B tools/selftest_p3b.py` PASS; `r3b_store.py --check` identical and `r3b_store.py carry` intact; `seat_gate.py result --check`, `readout_v2.py cleared --check`, `r3b_gate.py gate --check` and `p3b_report2.py --check` OK; the P3a and panel self-tests still pass and no manifest-hashed tool changed |
| Panel P3b (`MM_RUN=P3B`, `tools/panel/panel-p3b.mjs`, `p3blib.mjs`; task `readout-review-v2`, seat S from `seats-v2.json`) | `node tools/panel/selftest-p3b.mjs` PASS (through `selftest_p3b.py`) |
| P3c pipeline (`tools/net_p3c.py`, `r3c_select.py`, `r3c_resolve.py`, `r3c_store.py`, `readout_v3.py`, `r3c_gate.py`, `s_audit.py`, `r3c_diag.py`, `p3c_report.py`, `p3c_report2.py`, `p3c_ledger_rebuild.py`; brief 2026-10-07b) | `py -B tools/selftest_p3c.py` PASS; `r3c_store.py --check` identical and `r3c_store.py carry` without defects; `r3c_select.py --check`, `readout_v3.py candidates/items/cleared --check`, `r3c_gate.py items/gate --check`, `s_audit.py items/report --check`, `r3c_diag.py items/report --check`, `p3c_ledger_rebuild.py --check` and `p3c_report2.py --check` OK; the P3b and panel self-tests still pass and no manifest-hashed tool changed |
| Panel P3c (`MM_RUN=P3C`, `tools/panel/panel-p3c.mjs`; extractor `tools/panel/r3c_extract.mjs`) | `node tools/panel/selftest-p3c.mjs` PASS (through `selftest_p3c.py`) |
| P3d pipeline (`tools/net_p3d.py`, `p3d_places.py`, `readout_v4.py`, `r3d_store.py`, `r3d_gate.py`, `p3d_audit.py`, `p3d_report.py`; brief 2026-10-08) | `py -B tools/selftest_p3d.py` PASS; `r3d_store.py --check` identical, `r3d_store.py validate` 0 errors, `r3d_store.py carry` without defects; `readout_v4.py items/cleared --check`, `r3d_gate.py items/gate --check`, `p3d_audit.py audit-items/audit-report/diag-items/diag-report --check` and `p3d_report.py --check` OK; no manifest-hashed tool or existing panel file changed |
| Panel P3d (`MM_RUN=P3D`, `tools/panel/panel-p3d.mjs`; box A7 sub-caps checked against `r3-slice-v3.json`) | run specs and caps checked by `selftest_p3d.py`; the P3c, P3b and P3a panel self-tests still pass |
| P3e pipeline (`tools/net_p3e.py`, `r3e_select.py`, `r3e_store.py`, `readout_v5.py`, `r3e_gate.py`, `p3e_audit.py`, `p3e_report.py`; brief 2026-10-08d) | `py -B tools/selftest_p3e.py` PASS; `r3e_store.py --check` identical, `validate` 0 errors, `carry` without defects; `r3e_select.py`, `readout_v5.py candidates/items/cleared`, `r3e_gate.py items/gate`, `p3e_audit.py` and `p3e_report.py` `--check` OK; no manifest-hashed tool or existing panel file changed |
| Panel P3e and extractor (`MM_RUN=P3E`, `tools/panel/panel-p3e.mjs`, `tools/panel/r3e_extract.mjs`; boxes E5 and A10 checked against `r3-slice-v4.json`) | run specs, caps and the extractor seed checked by `selftest_p3e.py`; the P3d self-test and the panel self-tests still pass |
| P5y engine v2 (`engine/v2/`: `graph2.py`, `levels2.py`, `states2.py`, `search2.py`, `starts.py`, `run.py`, `report.py`; brief 2026-10-07) | `py -B engine/v2/selftest.py` PASS on synthetic graphs (`engine/v2/fixtures/`); `engine/v2/run.py --check` identical; `engine/v2/report.py --check` OK; engine v1's self-test and `engine/run.py --check` unchanged |
| Panel P5y (`MM_RUN=P5Y`, `tools/panel/panel-p5y.mjs`, `items_p5y.py`, `net_p5y.py`; task `statement-check-v5`) | `items_p5y.py --check` OK; `panel-p5y.mjs --dry-run` built every prompt with no model call; hashed by `REGISTRATION-P5Y.json` |
| P5z engine v3 (`engine/v3/`: `graph3.py`, `states3.py`, `starts3.py`, `search3.py`, `run.py`, `report.py`, `v3path.py`; brief 2026-10-08b) | `py -B engine/v3/selftest.py` PASS on synthetic graphs (`engine/v3/fixtures/`, and v2's checks under v3 with two named differences); `engine/v3/run.py --check` identical; `engine/v3/report.py --check` OK; engines v1 and v2 unchanged |
| Panel P5z (`MM_RUN=P5Z`, `tools/panel/panel-p5z.mjs`, `items_p5z.py`, `net_p5z.py`; task `statement-check-v5`; R2 judged on its own evidence sentence) | `items_p5z.py --check` OK; `panel-p5z.mjs --dry-run` built every prompt with no model call; hashed by `REGISTRATION-P5Z.json` |
| P5v engine v4 (`engine/v4/`: `graph4.py`, `search4.py`, `run.py`, `report.py`, `v4path.py`; brief 2026-10-08c) | `py -B engine/v4/selftest.py` PASS on synthetic graphs (`engine/v4/fixtures/`, and v3's checks under v4 with two named differences, both the queue order); `engine/v4/run.py --check` identical; `engine/v4/report.py --check` OK; engines v1, v2 and v3 unchanged |
| Panel P5v (`MM_RUN=P5V`, `tools/panel/panel-p5v.mjs`, `proxy_p5v.py`, `items_p5v.py`, `marker_ids_p5v.py`, `net_p5v.py`; tasks `readout-review-v2` (proxy review) and `statement-check-v5` (judging)) | `proxy_p5v.py --check` OK; `items_p5v.py --check` OK; `marker_ids_p5v.py --check` identical; both runs dry-run first; hashed by `REGISTRATION-P5V.json` |
| P5u engine v5 (`engine/v5/`: `graph5.py`, `search5.py`, `run.py`, `report.py`, `v5path.py`; brief 2026-10-08e) | `py -B engine/v5/selftest.py` PASS on synthetic graphs (`engine/v5/fixtures/`, and every v4 check under v5 with two named differences, both engine v2's bare-node list); `engine/v5/run.py --check` identical; `engine/v5/report.py --check` OK; engines v1 to v4 unchanged |
| Panel P5u (`MM_RUN=P5U`, `tools/panel/panel-p5u.mjs`, `items_p5u.py`, `net_p5u.py`; task `statement-check-v5`; R2 judged on its own evidence sentence) | `items_p5u.py --check` OK; `panel-p5u.mjs --dry-run` first; box A11 checked against `engine-x-v5.json`; hashed by `REGISTRATION-P5U.json` |
| P5s engine v6 (`engine/v6/`: `graph6.py`, `search6.py`, `run.py`, `report.py`, `v6path.py`; brief 2026-10-08f) | `py -B engine/v6/selftest.py` PASS on synthetic graphs (`engine/v6/fixtures/` and v5's; v5's self-test runs unchanged inside it); `engine/v6/run.py --check` identical, untracked outputs included; `engine/v6/report.py --check` OK; engines v1 to v5 unchanged |
| Panel P5s (`MM_RUN=P5S`, `tools/panel/panel-p5s.mjs`, `items_p5s.py`, `net_p5s.py`; task `statement-check-v5`; R2 judged on its own evidence sentence) | `items_p5s.py --check` OK; `panel-p5s.mjs --dry-run` first; box A12 checked against `engine-x-v6.json`; hashed by `REGISTRATION-P5S.json` |

## P2 items (brief `../HANDOFF-2026-10-05.md`)

| Item | File | State |
|---|---|---|
| Seeds | `seeds-v1.json` | committed before any R1 or R2 fetch; hand list all OK; quarantined rows named in the brief's LOG |
| Mappings | `mappings-v1.json` | committed before any statement was built |
| R1, R2 retrieval | `../runs/P2/retrieval/r2-queries.json` | INDRA pull ended at its request cap; some queries truncated at their best-supported statements (brief correction C7) |
| Store | `../store/` (manifest, quarantine counts, entities, gzip projection) | rebuilt offline byte for byte; validator clean on admitted records; NOT_ROUTED added to the closed list (C8) |
| V-B | `../runs/P2/vb-v1-result.json` | not passed: links PARTIAL and MISSING are listed there |
| Calibration | `../runs/P2/calibration-sc-v1.jsonl`, `../runs/P2/sc-calibration/` | UNDERPOWERED (C6) and below the TF1 bar as measured |
| V-A | `../runs/P2/va-sample-v1.jsonl`, `../runs/P2/va/`, `../runs/P2/metrics.json` | every judged frame BELOW_FLOOR; ChEMBL frame not judged |
| Registration | `REGISTRATION-P2.json` | committed alone before the first statement-check call; `register.py audit P2` OK |
| Report | `../runs/P2/REPORT.md` | generated block plus prose; `p2_report.py --check` OK |

## P2b items (brief `../HANDOFF-2026-10-05b.md`)

| Item | File | State |
|---|---|---|
| Mappings v2 | `mappings-v2.json` | v1 rows unchanged; committed alone before store v2 was built |
| INDRA completion | `../runs/P2B/retrieval/r2-completion.json` | every truncated query stopped at END or LOW_EVIDENCE_TAIL; no 429 |
| UniProt catalytic activity | `../runs/P2B/retrieval/uniprot-ca.json` | placed reactions used; transport and protein-residue reactions skipped, never guessed (C3) |
| Store v2 | `../store/v2/` (manifest, quarantine counts, entities, admission sidecar, gzip projection) | rebuilt offline byte for byte; validator (vocab-v3) clean on admitted records; the P2 store still passes its own check |
| Full-text retry | `../runs/P2B/retrieval/fulltext-retry.json` | PMC first, Europe PMC fallback, within the day caps; nothing left unattempted |
| V-B v2 | `../runs/P2B/vb-v2-result.json` | PASS: every link found (VB6 by the ACTIVE_FORM composition, VB10 through UniProt) |
| ChEMBL check | `../runs/P2B/chembl-check.json` | every ChEMBL statement confirmed against its source record |
| Calibration v2 | `../runs/P2B/calibration-sc-v2.jsonl`, `../runs/P2B/sc-calibration-v2/` | drawn as registered; FAIL as measured (site corruptions cleared under the human-numbering rule) |
| V-A v2 | `../runs/P2B/va-sample-v2.jsonl`, `../runs/P2B/va-v2/`, `../runs/P2B/metrics.json` | R2 frames BELOW_FLOOR; R1-SIGNOR NOT_DRAWN (no fresh item, C4); sensitivity reported beside them |
| Registration | `REGISTRATION-P2B.json` | committed alone before the first statement-check-v2 call; `register.py audit P2B` OK |
| Report | `../runs/P2B/REPORT.md` | generated block plus prose; `p2b_report.py --check` OK |

## P2c items (brief `../HANDOFF-2026-10-05c.md`)

| Item | File | State |
|---|---|---|
| Store v3 | `../store/v3/` (manifest, quarantine counts, entities, admission sidecar, gzip projection) | store v2 plus SIGNOR's full human dataset; rebuilt offline byte for byte; validator clean on admitted records |
| Calibration v3 | `../runs/P2C/calibration-sc-v3.jsonl`, `../runs/P2C/sc-calibration-v3/` | drawn as registered on fresh papers; FAIL as measured (TF1 below its bar; every corruption type caught) |
| V-A v3 | `../runs/P2C/va-sample-v3.jsonl`, `../runs/P2C/va-v3/`, `../runs/P2C/metrics.json` | R1-SIGNOR BELOW_FLOOR |
| Site equivalents | `../runs/P2C/site-equivalents.jsonl` | every drawn site statement and every SITE corruption verified |
| UniProt catalytic-activity check | `../runs/P2C/uniprot-ca-check.json` | every statement confirmed against its entry |
| R4(c) | `c-facts-v3.jsonl` (with its meta), `REGISTRATION-P4-R4C.json` | c-facts-v2 unchanged plus the rule's expected additions; `register.py audit P4-R4C` OK |
| Routes | `routes-v2.json` | generated: ChEMBL and UniProt catalytic activity TRAVERSE; SIGNOR, R2 and R3 GATED |
| Registration | `REGISTRATION-P2C.json` | committed alone before the first statement-check-v3 call; `register.py audit P2C` OK |
| Report | `../runs/P2C/REPORT.md` | generated block plus prose; `p2c_report.py --check` OK |

## P2d items (brief `../HANDOFF-2026-10-06.md`)

| Item | File | State |
|---|---|---|
| Calibration v4 | `../runs/P2D/calibration-sc-v4.jsonl`, `../runs/P2D/sc-calibration-v4/` | drawn as registered on fresh papers, after brief corrections C1 and C2; FAIL as measured (TF1 below its bar; every corruption type caught) |
| V-A v4 | `../runs/P2D/va-sample-v4.jsonl`, `../runs/P2D/va-v4/`, `../runs/P2D/metrics.json` | R1-SIGNOR BELOW_FLOOR in every text-slot kind |
| Rendering record | `../runs/P2D/rendering-v4.jsonl` | per item: names found and dropped by the guard, text-slot kind, sentence count |
| Routes | `routes-v3.json` | generated: gate CLOSED; ChEMBL and UniProt catalytic activity TRAVERSE; SIGNOR, R2 and R3 GATED |
| Registration | `REGISTRATION-P2D.json` | committed alone before the first statement-check-v4 call; `register.py audit P2D` OK |
| Report | `../runs/P2D/REPORT.md` | generated block plus prose; `p2d_report.py --check` OK |

## P3a items (brief `../HANDOFF-2026-10-06b.md`)

| Item | File | State |
|---|---|---|
| Calibration v5 | `../runs/P3A/calibration-sc-v5.jsonl`, `../runs/P3A/sc-calibration-v5/` | drawn as registered on fresh papers; gate-v2 OPEN as measured (`../runs/P3A/gate.json`) |
| Routes | `routes-v4.json` | generated: routes-v3's routes plus the gate, OPEN, with its basis |
| Readout review | `../runs/P3A/readout-review/`, `../runs/P3A/readouts-cleared.json` | every registered phrase CLEARED |
| R3 selection | `../runs/P3A/selection.json` | the three registered queries; every paper side B |
| R3 extraction | `../runs/P3A/extract/`, `../runs/P3A/extractor-ledger.json` | complete within box E2; one paper EXTRACTION_FAILED |
| R3 store | `../store/r3/` | `r3_store.py --check` identical; validator clean; most statements quarantined (gap register) |
| R3 gate | `../store/r3/gate.jsonl`, `../runs/P3A/r3-judging/` | every statement has an outcome; both judges, no arbiter |
| R3 diagnostic | `../runs/P3A/r3-diagnostic/` | a diagnostic, never a gate |
| Registrations | `REGISTRATION-P3A-GATE.json`, `REGISTRATION-P3A-R3.json` | each committed alone before the calls it governs; `register.py audit` OK |
| Report | `../runs/P3A/REPORT.md` | generated block plus prose; `p3a_report.py --check` OK |

## P5x items (brief `../HANDOFF-2026-10-06c.md`; every output EXPLORATORY)

| Item | File | State |
|---|---|---|
| Engine | `../engine/` | deterministic and offline; self-test PASS; readings of rules the registry leaves open are in the brief's LOG |
| Pass 1 and the queue | `../runs/P5X/queue.json` | generated; no GATED statement lies on a candidate path, so the queue is empty |
| Registration | `REGISTRATION-P5X.json` | committed alone before any judging call; `register.py audit` OK |
| On-demand judging | none | SKIPPED: the queue is empty; no model call, no spend |
| Pass 2 outputs | `../runs/P5X/paths.jsonl`, `shortcut-paths.jsonl`, `convergence.json`, `gap-register.jsonl`, `ambiguity.json` | `run.py --check` identical; SHORTCUT paths only; known defect: parallel statements split by context place (maintainer item) |
| Report | `../runs/P5X/REPORT.md`, `../runs/P5X/metrics.json` | generated block plus prose; `report.py --check` OK |

## P5y items (brief `../HANDOFF-2026-10-07.md`; every output EXPLORATORY)

| Item | File | State |
|---|---|---|
| Engine v2 | `../engine/v2/` | deterministic and offline; self-test PASS; engine v1 unchanged; readings of rules the registry leaves open are in the brief's LOG |
| Starts | `../runs/P5Y/starts.json` | curated action at D2 and A2A: ChEMBL mechanisms and the Guide to PHARMACOLOGY 2026.3 bulk files (sha256 recorded; ODbL, contents CC BY-SA 4.0); GtoPdb never adds an edge |
| Pass 1 and the queue | `../runs/P5Y/queue.json` | generated; the GATED statements on the most candidate paths, up to the cap |
| Registration | `REGISTRATION-P5Y.json` | committed alone before any judging call; `register.py audit` OK; the panel profile was written before it (brief correction C4) |
| On-demand judging | `../runs/P5Y/judging/`, `../runs/P5Y/ledger.json` | every queued statement judged within the cap: G0's combine with the seats-v1 arbiter on splits |
| Pass 2 outputs | `../runs/P5Y/paths-full.jsonl`, `paths-partial.jsonl`, `paths-shortcut.jsonl`, `convergence.json`, `ambiguity.json`, `gap-register.jsonl` | `engine/v2/run.py --check` identical; no FULL path; PARTIAL and SHORTCUT tables apart, never ranked |
| Report | `../runs/P5Y/REPORT.md`, `../runs/P5Y/metrics.json` | generated block plus prose; `engine/v2/report.py --check` OK |

## P3b items (brief `../HANDOFF-2026-10-06d.md`)

| Item | File | State |
|---|---|---|
| Table checks | `../runs/P3B/tables-check.json` | every row checked against UniProt, OLS4 or the pinned FamPlex; failed rows dropped; ChEMBL release recorded |
| Readout candidates | `../runs/P3B/readout-candidates.json` | normalised phrases whose readout was a statement's only failing check; firewall-checked |
| Seat gate | `../runs/P3B/seat-items.jsonl`, `../runs/P3B/seat-gate.json`, `../runs/P3B/seat-gate/` | seat S is google/gemini-3.8-flash; the other candidate BLOCKED by the account's data policy (brief correction C3) |
| Readout review v2 | `../runs/P3B/readout-review/`, `../runs/P3B/readouts-v2-cleared.json` | stopped at its cost cap; the v1 phrases plus the entered pairs; AMBIGUOUS phrases unused |
| Store r3b | `../store/r3b/` | `r3b_store.py --check` identical; validator clean; every store/r3 statement carried over unchanged |
| R3b gate | `../store/r3b/gate.jsonl`, `../runs/P3B/r3-judging/`, `../runs/P3B/r3-s28/` | every statement has an outcome; both judges, seat S in J2's place on its abstentions; P3a's J2-abstained items judged by S |
| R3b diagnostic | `../runs/P3B/r3-diagnostic/` | a diagnostic, never a gate (`va-v6.json`) |
| Registrations | `REGISTRATION-P3B-SEAT.json`, `REGISTRATION-P3B-R3.json` | each committed alone before the calls it governs; `register.py audit` OK |
| Report | `../runs/P3B/REPORT.md`, `../runs/P3B/metrics.json` | generated block plus prose; `p3b_report2.py --check` OK (why not `p3b_report.py`: the brief's LOG) |

## P3c items (brief `../HANDOFF-2026-10-07b.md`)

| Item | File | State |
|---|---|---|
| Selection | `../runs/P3C/selection.json` | three registered queries in relevance order; P3a's papers, a cross-query duplicate and C-routed papers dropped; registered in P3C-R3 before extraction |
| Extraction | `../runs/P3C/extract/`, `../runs/P3C/extractor-ledger.json` | complete within box E4; resumed once after the session ended, ledger rebuilt from the raw call records (brief correction C4) |
| Readout review v3 | `../runs/P3C/readout-candidates.json`, `../runs/P3C/readout-review/`, `../runs/P3C/readouts-v3-cleared.json` | P3b's unreached phrases and the boundary construct judged, then P3c's new phrases in seeded order until the cost cap; AMBIGUOUS phrases unused; no v2 pair removed |
| Store r3c | `../store/r3c/` | `r3c_store.py --check` identical; validator clean; every store r3b statement carried over unchanged (`carry-over.json`) |
| R3c gate | `../store/r3c/gate.jsonl`, `../runs/P3C/r3-judging/`, `../runs/P3C/r3-twelve/` | every statement has an outcome; both judges, seat S in J2's place on its abstentions; the twelve re-rendered with names and re-judged |
| S audit | `../runs/P3C/s-audit/`, `../runs/P3C/s-audit.json` | a measurement of S against J2 and J1 on J2-answered items; clears nothing and changes no outcome |
| R3c diagnostic | `../runs/P3C/r3-diagnostic/` | a diagnostic, never a gate (`va-v6.json`) |
| Registration | `REGISTRATION-P3C-R3.json` | committed alone before any extraction, readout-review or judging call; `register.py audit` OK |
| Report | `../runs/P3C/REPORT.md`, `../runs/P3C/metrics.json` | generated block plus prose; `p3c_report2.py --check` OK (why not `p3c_report.py`: the brief's LOG) |

## P3d items (brief `../HANDOFF-2026-10-08.md`)

| Item | File | State |
|---|---|---|
| Place rules (pre-store) | `../store/r3d/quarantine-counts.json` (`place_rules`) | the four rules of `r3-resolution-v3.json` on place mentions v2 left unresolved or ambiguous; hits, pattern failures and list parts counted |
| Readout review v4 and table v4 | `../runs/P3D/readout-review/`, `../runs/P3D/readouts-v4-cleared.json` | the items P3c's cap left, judged in v3's order; multi-construct phrases map to each construct (MULTI_READOUT), own names to their construct only |
| Store r3d | `../store/r3d/` | rebuilt from P3a's and P3c's extractions, nothing read anew; `r3d_store.py --check` identical; validator clean; every store r3c statement carried over unchanged (`carry-over.json`); `:p`/`:c` copies carry `derivation` |
| R3d gate | `../store/r3d/gate.jsonl`, `../runs/P3D/r3-judging/` | every new finding judged (no cap stop); both judges, seat S in J2's place on its abstentions; store r3c outcomes carried |
| S audit | `../runs/P3D/s-audit/`, `../runs/P3D/s-audit.json` | sixty more J2-answered items, and all audits pooled; clears nothing and changes no outcome |
| R3d diagnostic | `../runs/P3D/r3-diagnostic/` | a diagnostic, never a gate (`va-v6.json`) |
| Registration | `REGISTRATION-P3D-R3.json` | committed alone before any readout-review or judging call; `register.py audit` OK (P7's globs restricted to tracked files: brief correction) |
| Report | `../runs/P3D/REPORT.md`, `../runs/P3D/metrics.json` | generated block plus prose; `p3d_report.py --check` OK |

## P5z items (brief `../HANDOFF-2026-10-08b.md`; every output EXPLORATORY)

| Item | File | State |
|---|---|---|
| Engine v3 | `../engine/v3/` | deterministic and offline; complex and expression statements are context, binding steps only from a start drug to its basis target; self-test PASS; engines v1 and v2 unchanged; readings of open rules are in the brief's LOG |
| Starts | `../runs/P5Z/starts.json` | as P5y, plus late withdrawal from the Q1 drugs' late-withdrawal statements and each drug's signed binding targets |
| Pass 1 and the queue | `../runs/P5Z/queue.json` | generated; P5Y's verdicts carried except R2 judged on the abstract fallback |
| Registration | `REGISTRATION-P5Z.json` | committed alone before any judging call; `register.py audit` OK |
| On-demand judging | `../runs/P5Z/judging/`, `../runs/P5Z/ledger.json` | every queued statement judged within the cap: G0's combine with the seats-v1 arbiter on splits |
| Pass 2 outputs | `../runs/P5Z/paths-<class>-<signed or unsigned>.jsonl`, `convergence.json`, `ambiguity.json`, `gap-register.jsonl` | `engine/v3/run.py --check` identical |
| Report | `../runs/P5Z/REPORT.md`, `../runs/P5Z/metrics.json` | generated block plus prose; `engine/v3/report.py --check` OK |

## P5v items (brief `../HANDOFF-2026-10-08c.md`; every output EXPLORATORY)

| Item | File | State |
|---|---|---|
| Engine v4 | `../engine/v4/` | deterministic and offline; three flagged bridge steps (activity measures merged, activity markers to activity, an amount to its protein bound to its place), paths tabled by class, sign and lane, MULTI_READOUT apart and counted once per finding, the queue by reachability; self-test PASS; engines v1 to v3 unchanged; readings of open rules in the brief's LOG |
| Marker ids and proxy review | `../runs/P5V/marker-ids.json`, `../runs/P5V/proxy-review.json`, `../runs/P5V/proxy-review/` | ids checked against UniProt; readout-review-v2 with J1 and J2 (S on a J2 abstention); a gene enters only on SAME_DIRECTION from both |
| Starts | `../runs/P5V/starts.json` | as P5z, plus the accepted marker genes and the carried verdicts (P5Y with P5Z's deciding) |
| Pass 1 and the queue | `../runs/P5V/queue.json` | generated; GATED statements on a start-to-end walk within the hop cap, by shortest walk; its relation to the capped candidate paths is reported |
| Registration | `REGISTRATION-P5V.json` | committed alone before the proxy review and any judging call; `register.py audit` OK |
| On-demand judging | `../runs/P5V/judging/`, `../runs/P5V/ledger.json` | every queued statement judged within box A9: G0's combine with the seats-v1 arbiter on splits; R2 on its own sentence |
| Pass 2 outputs | `../runs/P5V/paths-<class>-<sign>[-bridged][-multi].jsonl`, `convergence.json`, `ambiguity.json`, `gap-register.jsonl` | `engine/v4/run.py --check` identical |
| Report | `../runs/P5V/REPORT.md`, `../runs/P5V/metrics.json` | generated block plus prose; `engine/v4/report.py --check` OK |

## P3e items (brief `../HANDOFF-2026-10-08d.md`)

| Item | File | State |
|---|---|---|
| Selection | `../runs/P3E/selection.json` | the registered circuit query's next relevance window; papers P3a or P3c read dropped and counted; C-routed papers dropped |
| Extraction | `../runs/P3E/extract/`, `../runs/P3E/extractor-ledger.json` | complete within box E5; raw answers only under `../work/` |
| Readout review v5 and table v5 | `../runs/P3E/readout-review/`, `../runs/P3E/readouts-v5-cleared.json` | P3e's new phrases judged as v3 judged them; table v4 unchanged, new entries added with the multi-construct rule |
| Store r3e | `../store/r3e/` | P3a's, P3c's and P3e's extractions with necessity and sufficiency findings mapped and flagged; store r3d carried over identical |
| R3e gate | `../store/r3e/gate.jsonl`, `../runs/P3E/r3-judging/` | new findings and the re-rendered ("activity of") store r3d statements judged (no cap stop); earlier verdicts kept on record |
| S audit | `../runs/P3E/s-audit/`, `../runs/P3E/s-audit.json` | sixty more J2-answered items, and all audits pooled; clears nothing and changes no outcome |
| R3e diagnostic | `../runs/P3E/r3-diagnostic/` | a diagnostic, never a gate (`va-v6.json`) |

## P5u items (brief `../HANDOFF-2026-10-08e.md`; every output EXPLORATORY)

| Item | File | State |
|---|---|---|
| Engine v5 | `../engine/v5/` | deterministic and offline; bare populations and regions read as their activity in every step, a population's activity in a region merged into the population's (the population as the step's place), necessity and sufficiency flags on paths; paths through populations and regions counted |
| Starts | `../runs/P5U/starts.json` | as P5v, with the carried verdicts of P5Y, P5Z and P5V and P5V's accepted marker genes |
| Pass 1 and the queue | `../runs/P5U/queue.json` | generated; GATED statements on a start-to-end walk within the hop cap, by shortest walk (engine-x-v4's queue) |
| Registration | `REGISTRATION-P5U.json` | committed alone before any judging call; `register.py audit` OK |
| On-demand judging | `../runs/P5U/judging/`, `../runs/P5U/ledger.json` | every queued statement judged within box A11: G0's combine with the seats-v1 arbiter on splits; R2 on its own sentence |
| Pass 2 outputs | `../runs/P5U/paths-<class>-<sign>[-bridged][-multi].jsonl`, `convergence.json`, `ambiguity.json`, `gap-register.jsonl` | `engine/v5/run.py --check` identical |
| Report | `../runs/P5U/REPORT.md`, `../runs/P5U/metrics.json` | generated block plus prose; `engine/v5/report.py --check` OK |
| Registration | `REGISTRATION-P3E-R3.json` | committed alone before any extraction, readout-review or judging call; `register.py audit` OK |
| Report | `../runs/P3E/REPORT.md`, `../runs/P3E/metrics.json` | generated block plus prose; `p3e_report.py --check` OK |

## P5s items (brief `../HANDOFF-2026-10-08f.md`; every output EXPLORATORY)

| Item | File | State |
|---|---|---|
| Engine v6 | `../engine/v6/` | deterministic and offline; v5's path rules; lanes as flag sets (BRIDGED, MULTI_READOUT, NECESSITY, SUFFICIENCY); each stratum's shortest paths listed (at most 25) and counted within the step bound; the VIA table by reachability |
| Starts | `../runs/P5S/starts.json` | as P5u, with the carried verdicts of P5Y, P5Z, P5V and P5U |
| Pass 1 and the queue | `../runs/P5S/queue.json` | generated; GATED statements no earlier run judged, by shortest walk (engine-x-v4's queue) |
| Registration | `REGISTRATION-P5S.json` | committed alone before any judging call; `register.py audit` OK |
| On-demand judging | `../runs/P5S/judging/`, `../runs/P5S/ledger.json` | judged in queue order within box A12 until the cap stop; G0's combine with the arbiter on splits; R2 on its own sentence |
| Pass 2 outputs | `../runs/P5S/strata-<question>-<state>.jsonl`, `via.jsonl`, `summary.json`, `gap-register.jsonl`, `outputs.json`; `../work/p5s/paths.jsonl` (over 20 MB, untracked; sha256 and rows in `outputs.json`) | `engine/v6/run.py --check` identical |
| Report | `../runs/P5S/REPORT.md`, `../runs/P5S/metrics.json` | generated block plus prose; `engine/v6/report.py --check` OK |

## P5r items (brief `../HANDOFF-2026-10-08g.md`; every output EXPLORATORY)

| Item | File | State |
|---|---|---|
| Engine v7 | `../engine/v7/` | deterministic and offline; engine v6 plus the TRANSMITTER_SIGN bridge (a population's PROJECTS_TO takes its Cell Ontology transmitter class's sign, flagged, BRIDGED lane); self-test PASS |
| Transmitter classes | `../runs/P5R/transmitter-classes.json` | generated from OLS4 (cached); `engine/v7/transmitter.py --check` identical |
| Starts | `../runs/P5R/starts.json` | as P5s, with the carried verdicts of P5Y, P5Z, P5V, P5U and P5S |
| Pass 1 and the queue | `../runs/P5R/queue.json` | generated; P5S's unjudged statements first, then GATED statements no earlier run judged, by shortest walk |
| Registration | `REGISTRATION-P5R.json` | committed alone before any judging call; `register.py audit` OK |
| On-demand judging | `../runs/P5R/judging/`, `../runs/P5R/ledger.json` | judged in queue order within box A13 until the cap stop; G0's combine with the arbiter on splits; R2 on its own sentence |
| Pass 2 outputs | `../runs/P5R/strata-<question>-<state>.jsonl`, `via.jsonl`, `summary.json`, `gap-register.jsonl`, `outputs.json`; `../work/p5r/paths.jsonl` (over 20 MB, untracked; sha256 and rows in `outputs.json`) | `engine/v7/run.py --check` identical |
| Report | `../runs/P5R/REPORT.md`, `../runs/P5R/metrics.json` | generated block plus prose; `engine/v7/report.py --check` OK |

## P5q items (brief `../HANDOFF-2026-10-08h.md`; every output EXPLORATORY)

| Item | File | State |
|---|---|---|
| Engine v8 | `../engine/v8/` | deterministic and offline; engine v7 plus the context rule (each L1/L2 protein, family or complex must be expressed, by the Human Protein Atlas tissue consensus, in the tissue of the next cell population or region, or in some brain tissue when none follows; a filter on paths, no edge); self-test PASS |
| Expression record | `../runs/P5Q/expression.json` | generated from the HPA file (cached under `../work/cache/hpa/`, untracked) and UniProt gene names (cached); per-node flags, the place table and the file's sha256 only, no nTPM; `engine/v8/expression.py --check` identical |
| Starts | `../runs/P5Q/starts.json` | as P5r, with the carried verdicts of P5Y, P5Z, P5V, P5U, P5S and P5R |
| Pass 1 and the queue | `../runs/P5Q/queue.json` | generated; P5R's unjudged statements on candidate paths the rule keeps first, then GATED statements on such paths, by shortest walk |
| Registration | `REGISTRATION-P5Q.json` | committed alone before any judging call; `register.py audit` OK |
| On-demand judging | `../runs/P5Q/judging/`, `../runs/P5Q/ledger.json` | judged in queue order within box A14 until the cap stop; G0's combine with the arbiter on splits; R2 on its own sentence |
| Pass 2 outputs | `../runs/P5Q/strata-<question>-<state>.jsonl`, `via.jsonl`, `summary.json`, `gap-register.jsonl`, `context.jsonl` (kept and excluded paths per stratum), `outputs.json`; `../work/p5q/paths.jsonl` (over 20 MB, untracked; sha256 and rows in `outputs.json`) | `engine/v8/run.py --check` identical |
| Report | `../runs/P5Q/REPORT.md`, `../runs/P5Q/metrics.json` | generated block plus prose; `engine/v8/report.py --check` OK |

## P5p items (brief `../HANDOFF-2026-10-11.md`; every output a BUILD artefact, no result on real data)

| Item | File | State |
|---|---|---|
| Validation layer | `../engine/val1/` | built on engine v8 (unchanged) from `validation-v1.json`; `engine/val1/selftest.py` PASS on SYNTHETIC worlds, the statistic equal to engine v8's full enumeration on every world; engine v8's self-test still PASS |
| Roles and extended starts | `../runs/P5P/roles.json`, `../runs/P5P/starts.json` | OLS4 and ChEMBL search only, cached; ChEBI ids by OLS4 search confirmed by InChIKey (brief correction C2); `engine/val1/roles.py --check` identical |
| Inputs, coverage, sizes | `../runs/P5P/candidates.json`, `n3-counts.json`, `coverage.json`, `slices.json`, `va-frame.json` | ids, kinds, PubMed counts (inputs), coverage and sizes only; no V-A sample drawn; `engine/val1/run.py --check` identical |
| Timings and proposed counts | `../runs/P5P/timings.json` | measured with every value discarded; n_N1 and n_N2 PROPOSED for P5o |
| Report and draft registration list | `../runs/P5P/REPORT.md`, `metrics.json`, `registration-draft.json` | generated block plus prose; `engine/val1/report.py --check` identical; the draft is a list for `register.py write P5O`, not a registration |

## P5o items (brief `../HANDOFF-2026-10-11b.md`; every output REGISTERED)

| Item | File | State |
|---|---|---|
| Registration | `REGISTRATION-P5O.json` | committed alone before any V-A judging call or real-graph value; `register.py audit P5O` OK, no registered file changed |
| V-A and the floors | `../runs/P5O/va-sample.json`, `va-db.json`, `va-panel/`, `va.json`, `pool.json`, `ledger.json` | database routes re-checked against live records, panel routes re-cleared (a re-clearance rate); no route below its floor, none dropped; spend inside box A15; `va.py measure --check` identical |
| V-B on the traversed pool | `../runs/P5O/vb.json` | FAILS (stop-line criterion 1); `run.py registered vb --check` identical |
| Registered run, full pool | `../runs/P5O/candidates.json`, `exemplars.json`, `gates.json`, `nulls.json`, `shortlist.json`, `stop-line.json`, `gaps.json`, `coverage.json`, `run-log.json`; N1 cache `../work/p5o/n1-full.jsonl` (untracked; sha256 in `nulls.json`) | N1 complete under its guard; shortlist NO_CANDIDATE; decision STOP on criterion 1 alone |
| Time slice | `../runs/P5O/slice-2011/` (primary), `slice-2006/`, `slice-2016/` | each N1 complete under its own guard; every slice NO_CANDIDATE; corroborating only |
| Check and report | `../runs/P5O/REPORT.md`, `metrics.json` | `run.py registered --check` identical (outputs regenerated from the recorded N1 caches; the networks re-derived are listed in the brief's LOG, per D-008); `report.py registered --check` identical |

## Next

- **P4, C side: DONE.** G0 v3 PASSED (`../../schema/g0/v3/REPORT.md`). The C-fact list is frozen as
  `c-facts-v2.jsonl` (38 facts; the triple check removed 9; held out 6 / 5 / 4), registered as
  `REGISTRATION-P4-CFACTS.json` (committed alone at `a486be0`). The owner-delegated G0 v3 decisions
  (`../../schema/g0/v3/MAINTAINER-DECISIONs-2026-10-05.json`): proposals are a 22-edge comparator overlay
  for the P6 report, never facts; no J2 substitute seat; T4 stays deferred.
- **P2 decisions: made** (owner-delegated, `review-p2-2026-10-05.json`). Nothing is traversed until
  re-measured. R2 gets a narrower admission rule; SIGNOR's judging design is corrected; the
  calibration is redrawn from SIGNOR's full dataset; VB10 gets UniProt catalytic activity; VB6
  gets an ACTIVE_FORM relation (SPEC v1.2). The drug-agent reader pool goes to P3 by (PMID, drug).
  INDRA: at most 1,000 requests per UTC day, act only on a 429 (maintainer-delegated).
- **P2b: DONE** (`../HANDOFF-2026-10-05b.md`, report `../runs/P2B/REPORT.md`). V-B v2 passes and the
  ChEMBL check confirms every statement; the calibration fails as measured; both R2 frames stay below
  the R2 floor, so R2 stays untraversed; R1-SIGNOR could not be re-measured on fresh items (C4).
- **P2b decisions: made** (owner-delegated, `review-p2b-2026-10-05.json`; SPEC v1.3). A route below
  its floor is now panel-gated, not excluded (`routes-v1.json`): ChEMBL TRAVERSE; R2 and R3 GATED;
  SIGNOR and UniProt catalytic activity PENDING their P2c checks. Two of the issuing session's own
  design errors are fixed (the SITE contradiction; the empty fresh SIGNOR frame). P3 starts once
  calibration v3 passes. R4(c) adds three cause facts by rule (`r4c-rule-v1.json`).
- **P2c: DONE** (`../HANDOFF-2026-10-05c.md`, report `../runs/P2C/REPORT.md`). Store v3 holds SIGNOR's
  full human dataset; the site fix works (every SITE corruption caught), but calibration v3 fails on TF1
  and R1-SIGNOR is below its floor, so `routes-v2.json` keeps SIGNOR GATED beside R2 and R3; ChEMBL and
  UniProt catalytic activity TRAVERSE. R4(c) adds the rule's cause facts (`c-facts-v3.jsonl`).
- **P2c decisions: made** (owner-delegated, `review-p2c-2026-10-06.json`; SPEC v1.4). The five
  rejected positives were label problems (hedged, or weaker than the curated row), so calibration
  positives must now state their claim; every judged statement is shown with the names its text
  uses, full-text sentences for curated facts, and source claims for derived ACTIVE_FORM
  statements; bars unchanged. UMLS licence recorded (`licences-v3.json`); SemMedDB not yet.
- **P2d: DONE** (`../HANDOFF-2026-10-06.md`, report `../runs/P2D/REPORT.md`). Every corruption is
  caught again, but calibration v4 fails on TF1 and R1-SIGNOR stays far below its floor, so
  `routes-v3.json` keeps the gate CLOSED: SIGNOR, R2 and R3 GATED; ChEMBL and UniProt catalytic activity
  TRAVERSE. Open-access full text seldom replaced the abstract.
- **P2d decisions: made** (owner-delegated, `review-p2d-2026-10-06.json`; SPEC v1.5). The gate now opens on
  specificity (`gate-v2.json`: TF2 at least 0.90, every corruption type caught, TF1 at least 0.50 as a
  non-degeneracy check), tested only on a fresh calibration v5. Sites must be named at a listed position
  (mature chain added). SIGNOR-derived ACTIVE_FORM retired; SIGNOR gated for good. A patient-corpus sweep
  is not adopted (literature-only engine; no ethics determination). One comparator exposure is logged in
  `sealed-exposures.json`.
- **P3a: DONE** (`../HANDOFF-2026-10-06b.md`, report `../runs/P3A/REPORT.md`). gate-v2 opened on calibration v5
  (`routes-v4.json`). The R3 pilot cleared cell, circuit and construct statements on the D2-MSN slice
  (`../store/r3/gate.jsonl`), but no adaptation or withdrawal statement; most extracted statements wait in the
  gap register (drug list, readout phrases). P5x can read the cleared statements.
- **P5x: briefed** in `../HANDOFF-2026-10-06c.md` (NOT STARTED): the deterministic engine, built now, run
  once on the slice after P3a (`engine-x-v1.json`), every output labelled EXPLORATORY.
- **P5x: DONE** (`../HANDOFF-2026-10-06c.md`, report `../runs/P5X/REPORT.md`; supersedes the line above). EXPLORATORY:
  drugs reach constructs only by SHORTCUT; no full, Q3 or withdrawal path; empty queue, so no judging call.
- **P3b: DONE** (`../HANDOFF-2026-10-06d.md`, report `../runs/P3B/REPORT.md`). Resolution v2 and a panel-reviewed readout
  extension widened the R3 store far beyond store/r3, which it carries over unchanged; seat S (google/gemini-3.8-flash) judged
  J2's abstentions. Every construct and Q2 (adaptation, early withdrawal) now have cleared input; no late-withdrawal statement
  cleared. Maintainer items: re-running P5x's engine on store r3b, the second seat candidate's endpoint, and whether P3c is needed.
- **P5y: DONE** (`../HANDOFF-2026-10-07.md`, report `../runs/P5Y/REPORT.md`). EXPLORATORY: engine v2 on store r3b. No FULL
  path: no cleared step leads from a cell-population variable to a circuit variable. PARTIAL chains reach locomotor
  hyperactivity through unsigned binding and complex steps; Q3 and early withdrawal reach constructs only by shortcut;
  no late-withdrawal start. Maintainer items: running engine v2 on store r3c after P3c, and push.
- **P3c: DONE** (`../HANDOFF-2026-10-07b.md`, report `../runs/P3C/REPORT.md`). Store r3c adds P3c's reading to store r3b,
  which it carries over unchanged; the signalling-to-cell and cell-to-circuit steps and late withdrawal now have cleared
  statements, but no cleared adaptation reports a lasting change. Seat S's audit agreement with J2 is in `../runs/P3C/s-audit.json`.
  Maintainer items: Q2's missing step, keeping the J1-and-S clearances, and running engine v2 on store r3c.
- **P3d: DONE** (`../HANDOFF-2026-10-08.md`, report `../runs/P3D/REPORT.md`). Store r3d rebuilds store r3c's inputs under the
  place rules and table v4 and carries store r3c over unchanged; the first cleared adaptation with a months-long change (a
  D2 receptor rise after haloperidol withdrawal) comes from the list rule, one finding split across its regions. Most new
  clearances are MULTI_READOUT copies. Maintainer items: whether split and multi copies count as evidence for Q2, the S audit
  across runs, P5z's engine v3 run on store r3d, and push.
- **P5z: DONE** (`../HANDOFF-2026-10-08b.md`, report `../runs/P5Z/REPORT.md`). EXPLORATORY: engine v3 on store r3d. No
  FULL path; signed PARTIAL paths run from D2 blockade into anxiety-like arousal and the aversive internal state through
  one MULTI_READOUT finding, missing the cell and circuit levels; the one late-withdrawal path is a shortcut. Maintainer items:
  the missing L2-L4 statements, whether MULTI_READOUT copies count for Q1, and push.
- **P5v: DONE** (`../HANDOFF-2026-10-08c.md`, report `../runs/P5V/REPORT.md`). EXPLORATORY: engine v4 on store r3d. Every
  bridged path uses the amount bridge and ends at locomotor hyperactivity; the lasting D2 rise now reaches it through
  D2's signalling; no path passes through a cell-population or circuit activity variable, and the marker bridge carries
  nothing. Maintainer items: cell and circuit statements that reach constructs, the SSRI slice, and push.
- **P3e: DONE** (`../HANDOFF-2026-10-08d.md`, report `../runs/P3E/REPORT.md`). Store r3e adds the circuit query's next
  window and maps necessity and sufficiency findings about behaviour to their constructs, flagged; store r3d is carried over
  unchanged. Showing bare populations as their activity cleared few of the re-judged statements. Maintainer items: P5u's engine v5
  run on store r3e, whether flagged necessity and sufficiency links count as evidence, and push.
- **P5u: DONE** (`../HANDOFF-2026-10-08e.md`, report `../runs/P5U/REPORT.md`). EXPLORATORY: engine v5 on store r3e. Signed
  paths now pass through cell-population variables (medium spiny neurons, unbridged; direct-pathway neurons, mostly bridged)
  and, through the marker bridge, regions' activity; no signed path is FULL. Haloperidol's start hit the path cap. Maintainer
  items: the path cap, the large path tables left untracked, whether necessity links count as evidence, and push.
- **P5s: DONE** (`../HANDOFF-2026-10-08f.md`, report `../runs/P5S/REPORT.md`). EXPLORATORY: engine v6 on store r3e; F4 is
  listed (BRIDGED lane); signed HEADLINE paths pass through cell populations only. Maintainer items: signed population-to-region
  statements, the unjudged end of the queue, whether necessity links count, and push.
- **P5r: DONE** (`../HANDOFF-2026-10-08g.md`, report `../runs/P5R/REPORT.md`). EXPLORATORY: engine v7 on store r3e; a
  GABAergic population's projection is signed through its Cell Ontology class (a bridge), so signed paths through both
  cells and circuits run through medium spiny neurons into the pallidum, all bridged; P5S's leftovers judged. Maintainer items:
  the unjudged end of the queue, what the slice still lacks, and push.
- **P5q: DONE** (`../HANDOFF-2026-10-08h.md`, report `../runs/P5Q/REPORT.md`). EXPLORATORY: engine v8 on store r3e; a
  tissue-context rule from Human Protein Atlas expression removes paths whose signalling proteins are not expressed where
  the path goes next (the aripiprazole-prolactin chain among them); the three synthesis chains and every construct's cell
  populations survive. Maintainer items: the bulk-tissue limits of the rule, what option B should register, and push.
- **P5q decisions: made** (owner-delegated, `review-p5q-2026-10-09.json`). No further context rule before option B; engine
  v8 is frozen for B. B first builds the nulls, the candidate table, the gate queries and the time-slice rebuild (no engine
  has them), then registers them with the statement pool frozen at P5q's verdicts. The HPA licence is CC BY 4.0
  (`licences-v5.json`). Pushed.
- **Option B plan: made** (owner-delegated, `review-b-plan-2026-10-11.json`; SPEC v1.14; `validation-v1.json`). B runs
  as three sessions: P5p builds the validation layer and measures it (no model call, no result on real data), P5o
  registers it and runs V-A, the registered run and the time slice ($8 box), and P6 unseals the comparator. Roles come
  from the C-facts; withdrawal-emergent akathisia is a second trigger class; engagement stays unknown. The comparator
  metadata was received on 2026-10-04; the "still owed" lines were stale. Maintainer item left: the P6 session's access to
  the sealed folder outside the repo.
- **P5p: DONE** (`../HANDOFF-2026-10-11.md`, report `../runs/P5P/REPORT.md`; loop worker). The validation layer
  `engine/val1/` passes its self-test and equals engine v8's enumeration on every synthetic world; roles, 168 starts, 233
  candidates, N3 counts, coverage, sizes and timings are written, blinded. **Decisions made** (`review-p5p-2026-10-11.json`,
  `validation-amendment-1.json`, SPEC v1.15): OTHER trigger classes never count for breadth; n_N1 519 and n_N2 1000 with
  a 24 h wall-time guard; database routes' V-A is a record re-check; G1 is UNASSESSABLE. Next: P5o. Pushed.
- **Maintainer: P6 may read the sealed folder** (2026-10-11, `owner-p6-access-2026-10-11.json`). Only the P6 session, after
  P5o's registered results are committed, by a session that did not author that run; `seal_comparator.py verify` first.
- Only one panel at a time on this machine: the router rewrites `swarm/ledger.json` on every call.
- **P5o: DONE** (`../HANDOFF-2026-10-11b.md`, report `../runs/P5O/REPORT.md`; loop worker). The program's
  first REGISTERED run: NO_CANDIDATE, decision STOP (V-B fails on the traversed pool); every slice also shortlists none (corroborating only). Maintainer
  items: the V-F decision (re-register or park), whether P6 may open the comparator, and push. Not pushed.
- **P5o decisions: made** (owner-delegated, `review-p5o-2026-10-12.json`; SPEC v1.16). Verified by the orchestrator:
  audit 690/690, report check identical, 5 null-clearing ALL_M1 candidates all failing on E_neg alone (sertindole,
  chlorpromazine). Re-register as P5n with one change, the V-B repair: judge the 78 statements behind the missing links
  (they exist, GATED, never queued), every other rule unchanged; E_neg stays. P6 held until P5n's results. Pushed.
- **P5n: STOPPED at T3** (`../HANDOFF-2026-10-12.md`; loop worker, two sessions). The V-B repair judged the
  never-judged statements (repairing VB2 and VB8; the "78" in the row above came from P2b's store, 21 on the current one) and read 38
  targeted papers into store r3f (63 statements cleared, none matching a V-B link). V-B on the repaired pool: 7 of 10,
  VB5 and VB7 missing (R3 resolution quarantines PKA, PP1 and Golf as ambiguous), VB6 partial. Spend $2.38 of $5.
  **Decisions** (`review-p5n-2026-10-12.json`): the STOP stands and the registered approach on this slice is parked
  pending the maintainer (park, continue with a resolution amendment, or widen to a second drug class); P6 proceeds under the
  maintainer's OK; old-phase fetch caches are safe to archive for the active line. Tagged `p5n-final`. Pushed.
- **P6: BLOCKED** (`../HANDOFF-2026-10-12b.md`; loop worker). The seal verified OK and the comparator was opened
  (`unseal-2026-10-12.json`). Both sessions were then stopped by an API error: Opus 5.5's safeguards flagged them
  (category [bio]), after 20.4 min and after 1.9 min. T2 is unfinished and no overlap table exists. The comparator is no longer a sealed holdout. Maintainer
  decision needed; the loop does not switch models or rephrase to get past a safeguard.
- **P6: COMPLETE** (`../HANDOFF-2026-10-12b.md`; owner-directed GLM 5.3 Flash session, 2026-10-12). The blocked row's maintainer
  decision was made: the maintainer directed a new worker session to execute the brief where the earlier sessions left off. The
  seal had verified OK (`runs/P6/seal-verify.json`); the two named reports and the metadata file were re-read in full (paths
  recorded, names only, in `unseal-2026-10-12.json`, updated from the blocked-event record to the completed unseal event).
  Claim lists were written to the private folder outside every repo (`<work>\p6\private\`):
  claims per lab, mapped and unmapped, and the comparator-only entity counts are in `runs/P6/counts.json`; the names stay
  private. `runs/P6/overlap.json` + `counts.json` hold the P4 overlap (per-candidate labels beside P5o's null standing and
  failure reasons; V-B links; the three pilot chains; gap-register categories), generated by `runs/P6/build_overlap.py` with a
  byte-identical `--check`; `runs/P6/REPORT.md` is generated by `runs/P6/render_report.py` (also `--check`-able) plus prose.
  Content firewall held: no comparator claim, quote, paraphrase or comparator-only entity name entered any repository,
  registry file or the worker's final message. The comparator is spent as a holdout for any later registered run. Push
  pending (orchestrator pushes).
- **P6: DONE** (completed by an owner-directed GLM 5.3 Flash session on DSH after the two Opus safeguard stops). A
  non-authoring firewall check (loop task `p6-firewall-check`) found comparator paraphrase in the report's prose and a
  method field copied from the private files. Before any push, the same session rewrote the unpushed P6 history so no
  commit holds that text (5d95e44 → 14338a5, c156c13 → ac23a1d; other commits unchanged; `HANDOFF-2026-10-12b.md` §10's
  references to 5d95e44 and c156c13 mean these). It then fixed `build_overlap.py` to write its method text from code
  (3747f88). The orchestration session has read only counts and checks, never the comparator text. Pushed.
- **PARKED by the maintainer** (2026-10-12, `owner-park-2026-10-12.json`). The registered approach on the D2-blocker slice
  stops here; P5o's result (NO_CANDIDATE, STOP) is the answer for this slice. Tags, val1, the frozen pool and the
  archived fetch caches allow a later restart; the comparator is spent.
- **Improvement loop adopted** (2026-10-13, `rsi-v1.json`, SPEC v1.17; maintainer: "…"). The D2-slice
  registered result stays parked; the map continues as method-layer cycles on development metrics (admit rate,
  database corroboration, regressions, cost), with the evaluation layer held out. Baseline (store r3e): 7,356 R3
  statements extracted, 1,986 admitted, 5,643 quarantined (unresolved subject 2,011, unmapped readout 1,644,
  unresolved object 1,067). Cycle RSI-1 targets resolution and readout coverage, offline.
- **RSI-1: DONE** (`../HANDOFF-2026-10-13.md`, report `../runs/RSI-1/REPORT.md`; loop worker, three sessions). Resolution v4
  (`../tools/rsi1_resolve.py`: Resolver3 unchanged plus FamPlex-family, symbol-variant, ChEMBL-spelling and code-form rules
  on open outcomes only) admits new candidates in every run into the inert `../store/rsi1/`, with no regression on the
  carried-over statements, no model call and lookups inside the dry-run cap. Most of the quarantine is out of a resolver's
  reach (unregistered names already looked up, unmapped readouts). Maintainer items: adopt or reject v4 under `rsi-v1.json`
  (its review file), the judging budget for the candidates (in the report), the next target (the readout table), the
  dry-run under-count and its cached cap marker, a small-molecule lookup route, and push. Not pushed.
- **RSI-3: DONE** (`../HANDOFF-2026-10-13c.md`, report `../runs/RSI-3/REPORT.md`; loop worker, five sessions). $0, no model
  call. Resolver v5.1 (`../tools/rsi3_resolve.py`: resolution v4 plus exact-match name indexes from HGNC, FamPlex, the Cell
  Ontology, UBERON and ChEBI, and R-SHORT-ALIAS) admits 42 candidates, protein and protein-family only, into the inert
  `../store/rsi3/`; M3 = 0 regressions against store/rsi1; M5 = 0 WRONG among the hand-checked name -> id pairs. Adopted by
  the orchestrator for the RSI method layer (its decision record). DRUG names only ChEBI knows stay DRUG_VIA_CHEBI_ONLY, the
  next cycle's input (RSI-4: ChEBI -> ChEMBL through UniChem). Not pushed.
- **RSI-4: DONE** (`../HANDOFF-2026-10-13d.md`, report `../runs/RSI-4/REPORT.md`; loop worker, eight sessions). $0, no model
  call. Resolution v6 (`../tools/rsi4_resolve.py`: v5.1 plus a ChEBI -> ChEMBL bridge through UniChem, one ChEBI id and one
  ChEMBL parent only, and R-STEREO-SHADOW) admits 63 candidates, every one through a DRUG end bridged via UniChem, into the
  inert `../store/rsi4/`; M3 = 0 regressions against store/rsi3; M5 = 0 WRONG among the hand-checked name -> id pairs after
  R-STEREO-SHADOW (T3c removed T3b's AMPA pair). Adopted by the orchestrator. `targets.json` now carries measured yields and
  expected_rows (`../tools/rsi4_yields.py`); its head is R1_COVERAGE_DRUGS (RSI-5: R1 coverage of the store's drugs), then
  RESOLVED_NOT_ROUTED, blocked on the maintainer's ratification of r2-admission-v1. Not pushed.
- **RSI-5: DONE** (`../HANDOFF-2026-10-13e.md`, report `../runs/RSI-5/REPORT.md`; loop worker, eight sessions). $0, no model
  call; 66 logged requests to ChEMBL, UniProt, PubMed and Complex Portal under the cycle's caps. ChEMBL mechanisms and Ki/Kd
  affinity lines for the store's drugs without R1 (`r1-coverage-v1.json`), through `r1_chembl.candidates()` and store.py's
  R1 path unedited, give 643 R1 statements (608 BINDS, 35 mechanism) for 112 drugs in the inert `../store/r1cov/`
  (R1COV_CANDIDATE); M3 = 0 regressions; M5 = 0 WRONG among the hand-checked drug -> target pairs; M6 largest component
  +65 on the union graph; M2 gains nothing. Adopted by the orchestrator. `targets.json` (`../tools/rsi5_report.py`):
  R1_COVERAGE_DRUGS now carries its realised yield (basis CYCLE), and R1_COMPLEX_GROUP_TARGETS (15 pairs whose ChEMBL
  PROTEIN COMPLEX GROUP targets resolve's registered rule quarantines) waits for a reviewed rule in a later cycle. Not pushed.
- **RSI-6: DONE** (`../HANDOFF-2026-10-14.md`, report `../runs/RSI-6/REPORT.md`; loop worker, sessions S1 to S4). $0, no
  model call, no network. A bundle of small fixes (`../tools/rsi6_rules.py`: site grammar, the other end's place,
  population in region, the replayed place, and ChEMBL complex groups mapped family-level to the FamPlex family with the
  identical member set) gives 18 R3 statements in the inert `../store/rsi6/` (RSI6_CANDIDATE) plus 5 R1 family-level
  statements (BINDS fam:FPLX:GRIN) in the inert `../store/r1cg/` (R1CG_CANDIDATE); M3 = 0 regressions against
  store/rsi4; M5 = 0 WRONG among the hand-checked pairs after R-SUBTYPE-PAREN and R-SUBTYPE-DROP. Adopted by the
  orchestrator (D-037). `targets.json` (`../tools/rsi6_yields.py`): SITE_UNPARSED, VARIABLE_WITHOUT_PLACE,
  PLACE_AMBIGUOUS, PLACE_RESOLVES_ON_REPLAY and R1_COMPLEX_GROUP_TARGETS carry their realised yields (basis CYCLE);
  STORE_SUBTYPE_PAREN is counted, not corrected, for a later cycle. Not pushed.
- **RSI-8b: DONE, awaiting adoption** (`../HANDOFF-2026-10-19.md`, report `../runs/RSI-8b/REPORT.md`; loop worker,
  sessions S1 to S3). $0, no model call, no network. A mark-keyed correction of known statements, not a general rule
  (D-045): the inert `../store/rsi8b/` is store/rsi6 minus the statements the store-precision audit itself marks as real
  errors (a named class or an activity-defined subset lost, another resolution error, and the R-SUBTYPE-PAREN statement),
  each quarantined and never re-resolved; subregion-only and false-positive marks stay in, and a future build is not
  covered. The marks were checked blind before the build (D-051: none NOT_CONFIRMED); M3 explains every removal with kept
  lines byte-identical; M6 is reported, not a gate; every number is in the report's generated block
  (`../tools/rsi8b_store.py --report --check`). The orchestrator re-checked the store with its own code (D-052).
  `targets.json` (`../tools/rsi8b_yields.py`): STORE_SUBTYPE_DROP and STORE_SUBTYPE_PAREN carry their realised yields
  (basis CYCLE). Not adopted, not tagged, not pushed.
- **RSI-9: DONE, awaiting adoption** (`../HANDOFF-2026-10-19b.md`, report `../runs/RSI-9/REPORT.md`; loop worker, one
  session). $0, no model call, no network. A label repair of one term on store/rsi8b (D-054's baseline). In the inert
  `../store/rsi9/`, UBERON:0000955 gets kind REGION and its name from the UBERON release RSI-3 cached (`brain`). The
  VARIABLE entities placed in it are relabelled by the store's own rule ("DRD2 expression in brain"). Statements are
  byte-identical to store/rsi8b's, and so is every other entity line. No entity label is left null or embedding a raw
  UBERON:/CL: id. Every number is in the report's block, the output of `../tools/rsi9_labels.py --check`. M5 was not
  run. Not adopted, not tagged, not pushed.
- **RSI-10: DONE, adopted** (`../HANDOFF-2026-10-19d.md`, report `../runs/RSI-10/REPORT.md`; loop worker, sessions S1
  to S13). $0, no model call, no network. The maintainer's sheet item C (delegated by D-068; ruled by D-069 as amended by
  D-073, D-076 and D-077, with D-085's G1–G3, D-086 and D-089) is admitted through wrappers (`../tools/rsi10_rules.py`,
  `../tools/rsi10_store.py`): 47 RSI10_CANDIDATE statements (C1 1, C2 6, C4 26, C6 11, C7 3) in the inert
  `../store/rsi10/`, store/rsi9's lines kept byte for byte; M3 = 0 regressions against store/rsi9; M5 = 0 WRONG among
  the 24 hand-checked pairs, C6-004 UNSURE, admitted and flagged. Adopted by the orchestrator after its blind comparison
  (D-091); checked by the non-authoring rsi10-check (D-093), which makes it the cycle baseline from the tag on.
  `targets.json` (`../tools/rsi10_yields.py`): the six admitted targets carry their realised yields (basis CYCLE), and
  RESOLVED_NOT_ROUTED the c3-not-routed audit's yield, verdict REJECTED (D-074). Every number is in the report's block
  (`../tools/rsi10_report.py --check`). Not tagged, not pushed.
- **A3: DONE, adopted (D-144)** (`../HANDOFF-2026-10-21.md`, decision record `review-a3-adopt-2026-10-21.json`, report
  `../runs/A3/REPORT.md`; loop worker, sessions AD-T to AD-R). $0, no model call, no network. The maintainer's D-144 adopts
  a3-1 of review-a3 (A3R-2): drug pool U (`drug-universe-v1.json`) replaces the evaluation-derived drug list […] for every new build (`chain_scope` stays only in the frozen registered files
  and their historical --checks; `../tools/a3_adopt_selftest.py` enforces it). `../store/a3/` (15 files + manifest.json,
  a sha256-verified copy of run1 == run2 == m3-1's pins) is the cycle baseline; later cycles compose on store/a3/rsi10.
  M1 2172 -> 2140 statements: rsi-v1's rule is not met and the adoption stands on D-144 (D-081). M3: 35 lost, all DRUG
  ids outside U; 2 changed; 3 gained. Every number is in `../runs/A3/metrics.json` (`../tools/a3_adopt.py metrics
  --check`). Open for the maintainer: seeds-v1's second-order read; 28 Pools compound ids not in U. Not tagged, not pushed.
- **RSI-2: DONE, adopted (D-191)** (`../HANDOFF-2026-10-24.md`, decision record `review-rsi-2-2026-10-24.json`, report
  `../runs/RSI-2/REPORT.md`; loop worker, sessions R2-T to R2-R; RSI-2's own brief `../HANDOFF-2026-10-13b.md`). $0, no
  model call, no network. B2's entered readouts (`../runs/RSI-2/readouts-rsi2-cleared.json`) are admitted on
  store/a3/rsi10 by route C (D-155): one wrapped base build with the table patched in-process, then a compose
  (`../tools/rsi2_store.py`, rsi2-store/v1.1). `../store/rsi2/` keeps store/a3/rsi10's 2140 lines byte for byte and adds
  45 RSI2_CANDIDATE statements (inert until the gate) from 40 of the 267 rows in scope; 223 stay held for a second reason
  (UNRESOLVED_SUBJECT 197, a candidate target), 2 are listed CHAIN10 (already in the base) and 2 MULTI_CONFLICT (D-186:
  a row entering drug-induced parkinsonism and locomotor hyperactivity in the same direction is held). M1 2140 -> 2185
  statements; M3 0 lost, 0 changed; M2 0 of 45 with an R1 record (reported, not a gate); M5 0 WRONG in the orchestrator's
  blind check (74 pairs: 72 OK, 2 UNSURE; readout 24 rows: 23 OK, 1 UNSURE). Later cycles compose on store/rsi2. Every
  number is in `../runs/RSI-2/metrics.json` (`../tools/rsi2_store.py metrics --check`). Not tagged, not pushed.
- **RSI-11: DONE, adopted (D-236)** (`../HANDOFF-2026-10-25.md`, decision record `review-rsi-11-2026-10-26.json`, report
  `../runs/RSI-11/REPORT.md`; loop worker, sessions R11-T to R11-R2). $0, no model call, no network. The maintainer's D-212
  (M05 option a): R3 binding/agonism/antagonism statements without a quant are admitted on store/rsi2, labelled
  quant-less (rule `m05-r3-quantless-v1.json`), by RSI-2's route C (`../tools/rsi11_store.py`, rsi11-store/v1): around
  the build a wrapper drops M05, and only M05, from R3 lines of a quant relation whose quant is null; then a compose.
  `../store/rsi11/` keeps store/rsi2's 2185 lines byte for byte and adds 342 RSI11_CANDIDATE statements (quant_status
  QUANTLESS, inert until the gate) from the 393 VALIDATION_M05 rows; 51 are held over new lines (F2_HOLD 8,
  F2_HOLD+TARGET_SHAPE_HOLD 9, TARGET_SHAPE_HOLD 33, SUBUNIT_HOLD 1; D-214, D-228, D-232). M1 2185 -> 2527 statements,
  VALIDATION_M05 393 -> 0, no row newly held by another code; M3 0 lost, 0 changed; M2 42 of 342 with an R1 record
  (0.1228 vs the baseline's 0.0119); M5 0 WRONG on admitted lines in the orchestrator's blind check (174 pairs; the one
  WRONG pair held SUBUNIT_HOLD); relation sense 20 of 20 after D-232. Known limits: the base's WRONG pairs (ACEA, "A2A",
  "Cannabinoids", CCPA) stay; before any engine loads store/rsi11, quant_status must survive rsi10_store's STRIP and quant-less lines must be
  date-gated. Later cycles compose on store/rsi11. Every number is in `../runs/RSI-11/metrics.json`
  (`../tools/rsi11_store.py metrics --check`). Not tagged, not pushed.

## Status on 2026-12-05

Written 2026-12-05 by a documentation sweep session (Claude Opus 5.5), from the registry, the run records, the briefs and
`git log`. It ran no tool, made no model call or network request and re-measured nothing. Every row above keeps the state
it had when it was written. This section adds the runs that had no row and the state that changed afterwards.
Dates are UTC commit times.

### Runs that had no row

| Run | Brief | When (commits) | Status | Where it lives |
|---|---|---|---|---|
| PLACES-AUDIT | none named in the file; its task is the input audit for `targets.json` #7 VARIABLE_WITHOUT_PLACE and #8 PLACE_NOT_IN_SLICE | 2026-10-13 (`30b8bfe`) | DONE: counts only, $0, no model call, no network request | `../runs/PLACES-AUDIT/audit.json`; its script stays in the gitignored `../work/places-audit/` (sha256 in the file) |
| RSI-7 | `../HANDOFF-2026-10-14b.md` | 2026-10-14 (`a23ca0d` validation, `4c6bc1e` decision record) | NOT ADOPTED (`review-rsi-7-2026-10-14.json`, RSI7-D1): the refined token test failed P5's precision gate, so no store/rsi7 was built. Tag `rsi-7-closed` on `4c6bc1e` | `../runs/RSI-7/validation.json`, `review-rsi-7-2026-10-14.json` |
| RSI-7b | `../HANDOFF-2026-10-14c.md` | 2026-10-16 (`bb707d2` to `7c72dcd`; the commit titles say rsi-7c) | DONE in the brief's fallback (c): every full-set catch target met, but the holdout's false-positive share is above the 0.10 gate. The removal list holds only the R-SUBTYPE-PAREN statement, T2 was not started and no store was built; $0 | `../runs/RSI-7b/` (REPORT.md, fallback.md, holdout.json, validation-b.json, removals-t1.json); `p5-wordlists-v1.json` |
| RSI-8 | `../HANDOFF-2026-10-16.md` (issued to the DSH orchestration session, GLM 5.3 Flash) | 2026-10-16 (`1148734` to `82e0942`, addendum `4b10f15`) | Built the inert `../store/rsi8/` (2098 statements: store/rsi6's 2245 minus 147). REJECTED as built by the loop's decision D-045 (cited at `../HANDOFF-2026-10-19.md:4` and `:52`); RSI-8b replaced it | `../runs/RSI-8/`, `../store/rsi8/`, `p5-wordlists-v2.json` |
| FINAL-CLAIMS-V1 | `../../../program/README.md` (the final-claim review) | 2026-10-16 (`75f1a87`) | Preparation only: 2098 claims of `../store/rsi8/` prepared, 0 blocked, 0 model calls. The review's own state is kept in `../../../program/STATUS.md`, not here | `../runs/FINAL-CLAIMS-V1/preparation.json`; code in `../validation/` |
| B3 | `../HANDOFF-2026-10-20.md` | registered 2026-10-20 (`f6a051e`, `REGISTRATION-B3.json`); readout `723ead7` | COMPLETE: the 657 store-precision statements re-judged with the unchanged gate; 626 judged, 31 not judged (PROPOSAL). The readout's outcome is BLIND ("one-sided Fisher p 0.0182 >= 0.01"). Ledger costUsd 9.789159 (openrouter_cost_usd 9.152634) against a $10 cap | `../runs/B3/` (readout.json, ledger.json, judging/); rule `b3-readout-v1.json` |
| B1 | `../HANDOFF-2026-10-20c.md` | registered 2026-10-20 (`050ad92`, `REGISTRATION-B1.json`); readout `5518add` | COMPLETE: store/rsi10's RSI-origin candidates judged with the unchanged gate. B1 judged 168 (111 CLEARED, 57 NOT_CLEARED); 59 were joined from B3 (39 CLEARED, 20 NOT_CLEARED). Ledger costUsd 2.604653 (openrouter_cost_usd 2.463784) against a $5 box | `../runs/B1/`; rule `b1-readout-v1.json` |
| B2 | `../HANDOFF-2026-10-20d.md` | registered 2026-10-21 (`eb8fbd7`, `REGISTRATION-B2.json`); readout `c8a80bc` | COMPLETE: the RSI-2 readout review with the unchanged readout rule. Of 3559 items, 260 were ENTERED and 3299 NOT_ENTERED; the entered readouts are RSI-2's input (row above). Ledger costUsd 5.606333 (openrouter_cost_usd 4.628321) against a $10 box | `../runs/B2/`; rule `b2-readout-v1.json` |
| M1 | `../HANDOFF-2026-10-27.md`; maintainer decision `owner-milestone-m1-2026-10-27.json` (D-244) | 2026-10-27 (`1a44010` to `4c0924f`, nine commits, not in origin/main) | **HELD on maintainer decisions** (below). Not registered: there is no `REGISTRATION-M1.json`. Brief board: T0-T4 DONE, T5 OPEN, T6 BLOCKED, T7-T13 OPEN | `../runs/M1/` (preconditions.json, gate/items.jsonl, gate/items-frame.json, headroom.json); `../tools/m1_preconditions.py`, `m1_store.py`, `../tools/panel/items_m1.py`, `m1_guard.mjs`, `panel-m1.mjs`, `preflight_m1.mjs` |

**M1: what holds it.** The record shows two open maintainer questions. This file decides neither.
- **The panel cap.** T6 stopped at its step 1 (rule R1, D-247). `../runs/M1/headroom.json` sums `phases.*.costUsd` over the
  21 tracked `runs/*/ledger.json` files it measured: $91.788456. That leaves $28.211544 under the $120
  `openrouter_panel_usd_cap` (`budgets-v1.json`), below the $73 ceiling, so its verdict is BLOCKED ("credit and cap are the
  maintainer's"). By its own note the figure is an upper bound, because P0's ledger was not opened. Its listing does not take
  in the tracked `extractor-ledger.json` files under `../runs/P3A/`, `P3C/`, `P3E/` and `P5N/`. `budgets-v1.json` scopes
  the cap as "pilot B-side and C-side judging"; which ledgers sit outside it is one of the choices the T6 report
  leaves to the maintainer (`../HANDOFF-2026-10-27.md` LOG, 2026-10-27T08:09Z).
- **The dates.** The maintainer decision sets the registration window to 2026-10-27 to 2026-10-31, with cutoff 2026-11-01, and
  T6's acceptance requires its commit by 2026-10-31. The window has passed and nothing was registered.
- The loop's decision log, outside this repo, holds T6 for the maintainer (D-259) and adds the date question (D-262). It
  also records a T5 check run on 2026-10-27 as "PASS in substance" (D-260). T5 writes no repo file by design, so the board
  above still shows T5 OPEN.

### State that changed after a row was written

| Row above | It says | State on 2026-12-05 | Source |
|---|---|---|---|
| RSI-1 | "Owner items: adopt or reject v4 ... Not pushed." | Resolution v4 adopted for future store builds. No `rsi-1-final` tag. In origin/main | `review-rsi-1-2026-10-13.json` (RSI1-D1); git |
| RSI-3, RSI-4, RSI-5, RSI-6 | "Not pushed." | In origin/main. Tags `rsi-3-final` (`2ca88e2`), `rsi-4-final` (`67a8ed9`), `rsi-5-final` (`09901f0`), `rsi-6-final` (`bd93ec7`) | git |
| RSI-8b | "DONE, awaiting adoption ... Not adopted, not tagged, not pushed." | Adopted as the baseline (the loop's D-054). Tag `rsi-8b-final` (`9760890`). In origin/main | `../HANDOFF-2026-10-19b.md:4`; git |
| RSI-9 | "DONE, awaiting adoption ... Not adopted, not tagged, not pushed." | The baseline RSI-10 built on (D-060, D-065). Tag `rsi-9-final` (`31479b8`). In origin/main | `../HANDOFF-2026-10-19d.md:117`; git |
| RSI-10 | "Not tagged, not pushed." | Tag `rsi-10-final` (annotated, on `3d92d00`). In origin/main | git |
| A3 | "Not tagged, not pushed." | Tag `a3-final` (annotated, on `e6bbbac`). In origin/main | git |
| RSI-2 | "Not tagged, not pushed." | Tag `rsi-2-final` (annotated, on `ed157c3`). In origin/main | git |
| RSI-11 | "Not tagged, not pushed." | Tag `rsi-11-final` on `9c4c296`, which is origin/main's head. store/rsi11 is the base later cycles compose on, and the store M1 would pin | git; RSI-11 row above |
| P5o | "Not pushed." | In origin/main. Tag `p5o-final` (annotated, on `e8fd178`) | git |
| P5y, P3d, P5z, P5v, P3e, P5u, P5s, P5r, P5q | maintainer items ending "... and push." | In origin/main | git |
| P5n | "Spend $2.38 of $5." | `../runs/P5N/ledger.json` reads costUsd 1.445461 (openrouter_cost_usd 1.355369). headroom.json gives that figure, and so does the M1 brief's 2026-10-27T08:09Z correction. `../runs/P5N/extractor-ledger.json` is a separate file that headroom.json does not count. This file does not reconcile the two figures | `../runs/M1/headroom.json`; `../HANDOFF-2026-10-27.md` LOG |

"In origin/main" means the commit is an ancestor of the local remote-tracking ref `origin/main` (`9c4c296`, RSI-11's
targets write-back, 2026-10-27T02:35Z). No network request was made, so GitHub itself was not checked, and it is not known
whether the tags were pushed. Before this update `main` was at `4c0924f`, its nine commits past origin/main were M1's,
and no commit had touched `discovery/mechmap/` since `4c0924f`.
