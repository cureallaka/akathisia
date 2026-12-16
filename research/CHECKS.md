# Checks that run in a fresh clone

This copy leaves out the raw posts, the sellers' pages, the outside AI answers and the
private git history. Some checks need those, so they can't pass here. This page lists which
checks do run, so anyone can confirm the published code still does what it says.

Last run on 2026-12-16 with Node 22 and Python 3.11, from a fresh clone, no network needed:
**30 pass. 11 need files that aren't published, and 3 are one-off scripts rather than checks.**

`bash research/run-checks.sh` runs all of them in one go, and that is what the
`research` workflow runs on every change under `research/`.

## The site

```
cd site
node build.mjs && node tools/check.mjs
```

Builds every page and checks each patient-report count against `site/data/community/`.
Passes.

## Checks that pass

Run each one from its own folder, for example
`cd research/cureallaka/pipeline/extract && python3 test_privacy_prescan.py`.
Python needs `pyyaml` (`pip install -r research/cureallaka/requirements.txt`).

| Wing | Checks |
|---|---|
| `cureallaka` | `annotation/test_kit.py`, `annotation/qa_panel/test_qa_panel.py`, `pipeline/aggregate/test_load_profiles.py`, `test_post_withdrawal.py`, `test_within_user.py`, `pipeline/atlas/test_bias_probes.py`, `test_features.py`, `pipeline/extract/test_parse_repairs.py`, `test_privacy_prescan.py`, `pipeline/oracle/test_oracle.py`, `product/observatory/test_build.py`, `swarm/lib/test-cache-dir.mjs`, `swarm/test-router-passthrough.mjs`, and in `tools/`: `test_check_outputs.py`, `test_crosswalk.py`, `test_final_claims.py`, `test_final_review_preregistration.py`, `test_final_review_results.py`, `test_program_check.py`, `test_program_loop.py`, `test_review_registry.py` |
| `akagen` | `engine/tools/test_apply_oracle_results.mjs`, `test_consensus_vs_gated.mjs`, `test_operationalize.mjs`, `pipeline/test_cost_null.mjs` |
| `akagrid` | `jobs/lbd_persistent/test_lbd.py` |
| `akaprobe` | `tools/test-probe.mjs` |
| `vendor-analysis` | `research/pathways/audit/test-apply.mjs`, `research/pathways/tools/test-legacy-rank-write-guard.mjs`, `test-rank-v3-evidence.mjs` |

The `*-browser.mjs` checks in `vendor-analysis` need a browser and weren't run.

## Checks that need unpublished files

| Check | Needs |
|---|---|
| `akalist/tools/test-score.mjs` (2 of its cases) | a dated backup of the `vendor-analysis` rank data |
| `cureallaka/tools/test_continue_final_review.py`, `test_run_final_review.py` | commits from the private history, before the wings were folded into one repository |
| `vendor-analysis/research/pathways/rank/mpr/tools/test-mpr-coverage.mjs`, `tools/test-catalog-integrity.mjs`, `test-claim-support.mjs`, `test-page-nav.mjs`, `test-page-theme.mjs`, `test-rank-build.mjs`, `test-rank-evidence.mjs`, `test-rank-v3-build.mjs` | rank data, citation caches, backups and pages that weren't published |

`vendor-analysis/research/pathways/audit/test-rank.mjs`, `test-sweep.mjs` and `test-terms.mjs`
are one-off scripts that take compound ids as arguments, not checks.
