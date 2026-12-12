# E03 — bounded verification of E01 engineering fixes

**Status: review-complete. No unresolved concrete implementation defect identified in the bounded, pinned fix scope after the parent's follow-up temp-cleanup correction. This is not final build acceptance, scientific/clinical validation, or actual Chrome90-view verification.**

Only `E03-review.md` and `E03-review.json` were written. No implementation, UI, science or original data edits; no agents, jobs, network, browser, server, installation or final/live build. The JSON records source hashes, exact check scope and limits. Further parent changes need their own verification.

## What was read and run

Fully read current materializer, assembler, browser test and build test. Read current HTML citation/quote and skip/hash/event fixes; the full original HTML was read during E01. The full current inline script parsed successfully, but this is not a claim of a new full human reading of unchanged/truncated CSS/template lines.

Foreground, read-only checks:

- **All17 actual family `--check` commands passed**, each with both `existingRecordsMatched:true` and `existingReportMatched:true`, and `noFilesWritten:true`.
- Exact helper check branch in an in-memory fixture: valid pair passes; tampered records+report and partial pair reject.
- Exact paired commit block in an in-memory filesystem: second-rename EIO rolls back the first committed output and removes staged temps.
- Pure current UI helpers: escaped `.driver-quote` precedes closed details; readable study appears while opaque cluster ID survives in `title`; selected original citation indices `[2,5]` and null-ID metadata survive; skip handler prevents default, focuses/scrolls the panel and preserves the nondefault hash.
- Four changed `.mjs` syntax checks and HTML inline-script parse passed. Updated materializer syntax passed again after its final correction.
- Evidence units: **32 passed / 0 failed**.

These are source/consistency checks, not scientific signoff, proposed-count invariance or a synthetic actual-browser result.

## E01 fix disposition

| E01 finding | E03 verification |
|---|---|
| 01 — assembly could trust a forged generated record/report hash pair | **Addressed.** Assembler23–24 foreground-replays the guarded helper for **every** plan family, with inherited stdio and explicit error/nonzero rejection. Helper43–44 compares both complete reconstructed artifacts and rejects a partial pair. Actual17-family replay and in-memory negative pair probes passed. |
| 02 — hidden text satisfied quote visibility | **Addressed in source/pure helpers.** HTML168 emits escaped `.driver-quote` outside closed details. Browser52/67 uses `innerText`, client rects/computed styles and a closed-details ancestor check. Actual browser visibility remains untested. |
| 03 — cleanup not confirmed or success-gated | **Addressed in source.** Browser100–106 waits after forced termination and records cleanup flags; finally116 changes a would-be pass to failure/nonzero when browser/profile cleanup is not confirmed. No process/profile was launched here. |
| 04 — write negative tests never exercised their named guards | **Tests added; not executed.** E02 build-test28–160 now calls real `writeBuild` for missing/wrong approval, stale review/ledger/reconciled bytes, each mutated API output, staging/second-rename failure and failed rollback with retained originals. It uses a disposable copy of actual accepted inputs and is gated after complete `buildV3` at199–202. |
| 05 — helper could commit only one artifact | **Addressed, including follow-up correction below.** Both destinations are preflighted; both files stage before commit; ordinary commit errors roll back. `--check` checks both members. No crash-atomicity claim is made. |
| 06 — timestamp-only served-build identity | **Addressed in source.** Browser109–113 pins exact local HTML/data bytes, checks the current reconciled-byte hash, compares fetched artifact SHA256 and parsed browser payload to local expected output. No network/browser request was made. |
| 07 — selected citations renumbered | **Addressed.** HTML100–103/141 passes original indices through selected-list labels and `li` values. Noncontiguous and null-ID pure fixtures passed. |
| 08 — skip link reset the view | **Addressed.** HTML238 intercepts click without fragment mutation and focuses/scrolls `rankPanel`. The exact handler's in-memory event probe preserves the view hash. Real keyboard/history integration still needs Chrome. |

## E03-01 — partial-temp cleanup found, parent-fixed and reverified

The initially read materializer51 registered each temp **after** `writeFileSync(temp,...)`. An in-memory injected partial second write followed by ENOSPC left `report.123.456.tmp` untracked, though both main outputs stayed absent. This was a real ordinary-I/O cleanup defect, not a claim that final outputs partially committed.

Parent corrected line51 during this review to:

1. exclusive-open the temp;
2. immediately register the **owned** path;
3. write through that descriptor;
4. close it in `finally`;
5. let outer cleanup remove every owned partial temp.

Re-read the changed source and evaluated that exact updated staging/commit block with in-memory filesystem faults:

- Partial second-write ENOSPC: **both owned temps removed; both descriptors closed**.
- Second exclusive-open EEXIST: **other maintainer's existing temp retained**, first owned temp cleaned and descriptor closed.
- Second-rename EIO: **ordinary rollback still removes staged/committed artifacts**.

Final verified materializer SHA256: `bcf87c5f999dede90fa760e911aa9d7561f524b6b2a387bc745d6cc771172436`.

A first source-slicing fixture failed because its indentation anchor selected an empty code slice; corrected explicit anchors then executed the intended block. No project fixture files were created. Keeping these partial-write/ownership fault cases as persistent regressions would be useful, but the observed defect is resolved in the verified source.

## Remaining preflight, not an acceptance claim

- Parent was still extending browser scenarios. The pinned browser77–94 snapshot does not yet exercise actual history back/forward, malformed/unknown hashes, skip-click integration, positive search/jump or detailed visible full-source/grade/citation comparisons. Finish/review those cases before the actual run; this is not evidence those UI behaviors fail.
- Run E02's real disposable-root write/rollback negatives **only after** complete accepted119-record reconciliation exists. Source presence/syntax is not an executed transaction result.
- Verify the actual already-served project page at **8765** in installed Chrome/Edge after scientific acceptance: all90 combinations, visible quotes, lazy source/provenance/context panels, empty/unknown/search/hash/history cases, diagnostics and confirmed private-profile cleanup. Do not use DSH3080 or start a replacement server.
- Exact17-family reconstruction agreement does not accept all scientific decisions. No final ledger, build, clinical validation or proposed-count invariance is approved by E03.

Standalone build/browser commands were not run because they would write non-E03 reports, create on-disk fixtures or launch a browser. In-memory fake-fs/pure-function checks are deliberately not real disk-fault, DOM or crash tests.
