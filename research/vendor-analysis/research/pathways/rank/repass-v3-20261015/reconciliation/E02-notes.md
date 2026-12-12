# E02 — disposable write-guard and rollback regressions

**Status: implementation + syntax/staged-only checks complete. The accepted-corpus write/rollback regressions have NOT run: `reconciled.json` is absent. No final build, scientific/clinical acceptance, or browser acceptance is claimed.**

## Ownership and inputs read

Modified only:

- `pathways/tools/test-rank-v3-build.mjs`
- This new `pathways/rank/repass-v3-20261015/reconciliation/E02-notes.md`

Fully read the existing build test before editing, the actual `rank-akathisia-v3.mjs` (including `buildV3`, `writeBuild`, and CLI), and `reconciliation/E01-review.md`, especially E01-04. No builder/core/UI/science/original-review/ledger/assembler edits or fingerprint updates were made. E01-01 assembler replay remains parent-owned.

## Implementation and isolation

`testDisposableWriteGuards(built)` is called only in the complete-reconciliation branch, after actual `buildV3()` validation and deterministic rebuilding succeed. It creates **one** `fs.mkdtempSync(os.tmpdir())` root, copies the captured **current project files** enumerated by the verified backup plus the repass directory, and invokes the **actual imported** `buildV3({root: fixture, backupDir: originalVerifiedBackup, generated: fixedTimestamp})`. All three rebuilt payloads must match the read-only accepted build. The fixture root must differ from live ROOT.

The original Desktop backup is only read/verified, never copied over or modified. All `writeBuild` invocations use the disposable-root API result or immutable payload variants retaining those exact fixture options. There is no synthetic accepted119 corpus and no live-root write fixture. The existing real `5ht5a` coverage-removal regression now shares this fixture instead of allocating another full copy; the existing small graph-drift fixture remains unchanged and is removed before the full fixture is needed.

The three disposable destinations start with distinct byte sentinels. Rejection helpers check the expected guard message, **zero fixture staging opens**, unchanged bytes at all three destinations, and no `.tmp`/`.rollback` residue. Review/ledger/reconciled changes are fixture-only and restored byte-for-byte in `finally`. `fs.openSync` / `fs.renameSync` interception is confined to exact fixture destination/staging/rollback pairs and restored in `finally`, including assertion-error paths. The fixture is removed in an outer `finally`.

Only one full-copy root exists at a time. The current repass alone is about 77.6 MB; accepted reconciliation/output size can increase the eventual peak, so this is not an exact 100 MB storage guarantee.

## New negative paths (implemented, NOT yet executed)

All paths below are in `pathways/tools/test-rank-v3-build.mjs`, inside `testDisposableWriteGuards`:

| Exact test name / API path | Perturbation and required proof |
| --- | --- |
| `writeBuild rejects missing approval before any disposable output changes` | Actually calls `writeBuild(fixtureBuild, undefined)`; requires the explicit exact-approval error, no staging, and all three sentinels. |
| `writeBuild rejects a well-formed but wrong exact approval SHA256` | Supplies a valid 64-hex SHA that is explicitly different from the accepted SHA; requires the approval guard itself, not merely hash-format assertions. |
| `writeBuild revalidates stale original-review bytes before staging` | Adds JSON whitespace to a real referenced original-review copy without refreshing its hash; requires `original reviews: stale file`. |
| `writeBuild revalidates stale accepted-ledger bytes before staging` | Selects a real referenced version3/status-accepted JSON ledger, changes only its fixture bytes without refreshing its hash, and requires `accepted reconciliation files: stale file`. |
| `writeBuild rejects changed reconciled bytes even with unchanged JSON semantics` | Adds whitespace to the fixture `reconciled.json` after building; the original approval remains unchanged and the required error is `build changed since validation/approval`. |
| `writeBuild rejects mutated API data without altering approved hash/options` | Changes the first returned record's name while retaining the exact approved SHA/options; requires the full-API comparison error before staging. |
| `writeBuild rejects mutated API audit without altering approved hash/options` | Adds an unauthorized audit caveat, retaining the exact approved SHA/options; same required rejection. |
| `writeBuild rejects mutated API beforeAfter without altering approved hash/options` | Changes the returned comparison warning, retaining the exact approved SHA/options; same required rejection. |
| `writeBuild second staging-open failure removes partial staging and preserves all three previous outputs` | Injects `EIO` only on the second destination's exclusive staging open. Checks exactly the first and second opens were attempted, the injected error occurred once, all prior output bytes survive, and partial staging is removed. |
| `writeBuild second-output rename failure ordinarily rolls back the first and preserves all three sentinels` | Allows the first actual commit, fails the second actual staging-to-destination rename, observes the first output's rollback rename, and requires all three prior byte sentinels plus no residue. |
| `writeBuild failed rollback explicitly retains original recovery backups rather than promising crash atomicity` | Fails the second commit and the first output's rollback rename. Requires the combined I/O/rollback error and explicit recovery instruction. The first output remains committed, outputs2/3 retain their sentinels, both retained `.rollback` files contain exact previous bytes, and no `.tmp` remains. Only **after** those assertions and restoring `fs.renameSync`, fixture-only manual recovery demonstrates usable backups and restores the three sentinels. |

The original real-record removal test remains: delete `5ht5a` from the fixture reconciliation and require `record coverage` rejection with all three prior outputs intact. Source-drift checks, independent eligibility/count/driver/maxima calculations, complete record/raw-item coverage, original grade/text/citation integrity, A2A semantics, graph-only piracetam/AMPA adjudication, and all four formerly zero-anchor records remain. No old weighted-risk invariance or proposed unverified positive-count assertion was added.

## Reporting and unchanged acceptance gate

- `report.writeGuards` records the eight actual approval/staleness/API negatives, all-three sentinel preservation, and rejection-before-staging proof.
- `report.stagingRollback` records second-open failure, ordinary second-rename recovery, and retained recoverable backups after rollback failure. `crashAtomicityClaimed` is explicitly `false`; failed rollback is **not** reported as preserving all three live destination sentinels.
- Both groups begin `status: "not-run"`, with unexecuted outcome flags `null`. Flags become `true` only after the corresponding assertions; a running group becomes `failed` on a thrown test.
- Default behavior still rejects absent reconciliation. `--allow-incomplete` still yields only `staged-only-incomplete`; it does not execute or mark these complete-corpus regressions as passing and never substitutes for final acceptance.
- The former hash-format-only test is accurately named `build metadata embeds the exact reconciled byte fingerprint`; authorization is now separately tested by actual API invocations.

## Checks actually run

Foreground only, Node **v24.19.0**:

1. `node --check pathways/tools/test-rank-v3-build.mjs` — passed.
2. An in-process `node --input-type=module -e <staged bootstrap>` invocation of the actual test module with `process.argv.push('--allow-incomplete')` — passed **five preliminary checks**:
   - Inline scripts parse (not browser acceptance).
   - Frozen corpus/original ratings/graphs/reading views and verified backup integrity.
   - Existing real frozen-graph drift rejects while preserving all three disposable sentinels (`pathways/graphs/5ht1a.json`, drift beyond excerpt boundary).
   - Existing semantic-ledger missing/duplicate/changed-record decision negatives.
   - Missing reconciliation rejects the build without changing outputs.

The bootstrap first asserted that actual `reconciled.json` was absent. To remain within E02's two-file ownership, it redirected **only** the test's usual `build-validation.json` write to a disposable OS-temp report, read/asserted that report, then deleted it and restored `fs.writeFileSync` in `finally`. It asserted `staged-only-incomplete`, five checks, both new groups `not-run`, and the relevant flags `null`. It also hashed the three live output paths **and the existing live build-validation report** before/after and proved they were unchanged. No live report was refreshed.

Observed integrity metadata was 119 frozen records, 2650 raw source items, 238 graphs, 119 packets and lossless reading views, 446 verified backup files, and historical 775 selected references / 691 unique items. These are integrity coverage figures, **not scientific acceptance**. Numeric/driver/maxima counters remained **0** because complete-corpus acceptance did not run. Inventory SHA256 remained `55d69b58f859cf95d86061e74ff4716d5faec1ae1e6f9a4b361f324d32ef0b69`.

## Remaining gate / limits

No new accepted-corpus `writeBuild` negative, I/O injection, real-zero-record acceptance-path regression, or complete numeric/driver/maxima/semantic acceptance was executed: actual reconciled data is absent. No default/full final unit command, browser, server, CDP, network, installation, subprocess capture, agent, or background job was started. No final rank data or live audit/comparison output was written.

Parent must finish scientific acceptance and exact-record ledger signoff, produce the actually approved final outputs through its owned process, then run the managed final `node pathways/tools/test-rank-v3-build.mjs` command without `--allow-incomplete`. That run, not this staged probe, is the first opportunity to exercise all new actual-data negative paths. Do not weaken `writeBuild` revalidation/full-payload comparison or update source fingerprints to make the tests green.
