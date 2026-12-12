# v3 rank — reproduction of the sealed build, 2026-10-16

**Why.** The v3 rank's banked acceptance records in `../repass-v3-20261015/` were overwritten on
2026-10-16 by failed post-seal re-runs: `SOURCE-PRESERVATION.json` (00:53, failed 439/446) and
`build-validation.json` (01:36, failed, 0 checks). The checks failed because the live corpus had grown to
241 records and several pinned inputs had been edited, not because the v3 build was wrong. No backup held
the passing originals. Those failed files are left in place as the true record of those runs.

**What was done.** In a scratch sandbox only (no write to the live project, the Desktop backup or the
handoff bundle; no network):
1. Extracted the 2026-10-16 11:59 snapshot (`../../../../vendor-analysis-snapshot-2026-10-16-pre-opus.tgz`).
2. Overlaid the verified pre-re-pass backup `<work>\akathisia-backup-pre-repass-v3-20261015\`
   (446 files, all matching its `SHA256SUMS` and `BACKUP-MANIFEST.json`), keeping the v3 outputs
   (`akathisia-rank.html`, `akathisia-rank-data.js`, `repass-v3-20261015/`). 438 files were already
   identical; 6 were restored (`akathisia-v2-data.js`, `akathisia-v2.html`, `pathways.html`, `README.md`,
   `pathways/AKATHISIA_SCHEMA_V2_REGISTRATION.md`, `pathways/tools/build-akathisia-v2.mjs`).
   Log: `overlay-log.json`, `overlay-postcheck.json`; script: `scripts/overlay.mjs`.
3. Moved the 122 schema-v2.2 records (asked 2026-10-16) out of the sandbox's `pathways/akathisia/`,
   leaving the 119 sealed v2.1 records (`removed-akathisia-extras.txt` + `.sha256`).

**Results** (`SHA256SUMS` covers every file here):

| Run | Result |
|---|---|
| `rank-akathisia-v3.mjs --check` | PASS — reconciled `3f8838ed…b361`; 119 records, 2,650 items, 238 graphs, 3,972 claims |
| `verify-rank-v3-preservation.mjs` → `run2-SOURCE-PRESERVATION.json` | passed — 446 captured, 444 unchanged, 2 intended (rank html + data), 0 unexpected, 0 missing, 39/39 original reviews unchanged |
| `test-rank-v3-build.mjs` → `run3-build-validation.json` | passed — 24 tests; 10,710 numeric, 10,710 driver, 90 maxima checks; write guards, staging/rollback, zero-record and drift guards |
| `rank-akathisia-v3.mjs --write --approve-reconciled 3f8838ed… --generated 2026-10-15T23:16:33.919Z` → `run4-regen-compare.json` | `akathisia-rank-data.js` (`0c4c701a…`), `review-audit.json`, `before-after.json` regenerated **byte-identical** to the live/sealed files |
| Handoff bundle `VERIFY.mjs` on an identical copy → `run5-*`, `run5b-handoff-sources-vs-sandbox.json` | PASS — 455 package files, 446 snapshot files, 119 records, 238 graphs, 775 anchors; 444/446 snapshot sources match the sandbox (the 2 rank outputs differ by design) |

**Reading.** The sealed v3 build is intact and reproducible from its original inputs; the live
`akathisia-rank-data.js` is exactly what the accepted ledger produces. These sandbox records can stand in
for the overwritten acceptance records. **Done (2026-10-16):** `run3-build-validation.json`
and `run2-SOURCE-PRESERVATION.json` were copied byte-identical to `../repass-v3-20261015/build-validation.json`
and `SOURCE-PRESERVATION.json`; the failed files moved to
`_archive/2026-10-16-cleanup/pathways/rank/repass-v3-20261015/` (see that folder's `MANIFEST.tsv`).
These records describe the sandbox state above (119 records, pre-re-pass inputs), not the live folder,
whose checks still refuse until v3 is re-sealed against the 241-record corpus. Extending v3 to the 122 v2.2 records still needs a new review pass.
