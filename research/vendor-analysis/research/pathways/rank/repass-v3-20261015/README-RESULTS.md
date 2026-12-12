# Completed akathisia re-pass — results

[Open the actual served ranking](http://127.0.0.1:8765/akathisia-rank.html) · [Full report](REPORT.md) · [Actual-page screenshot](browser-verification.png)

**Complete:**119 records,2650 raw-item decisions,238 complete graph files,39 first-pass batches,17 family reconciliations,10 final global audits,132 graph-source supplements,3972 typed claims and an exact119-record accepted ledger.

**Verified:**32 evidence units; full build/determinism/source/semantic/write-approval/stale-input/rollback tests;10710 numeric and10710 driver checks;90 maxima; actual Chrome15590 views/88561 assertions; source links, search/theme/history/citation/failclosed scenarios; private-profile cleanup; visual screenshot inspection.444/446 original captured files remain byte-identical; only ranking HTML/data intentionally changed. Banked records, graph/grade/citation bytes, ratings-v2 and frozen handoff preserved.

## Primary artifacts

- `REPORT.md` — coverage, meaningful before/after changes, A2A/KW/Bonaventura resolution, disagreements, validation, limitations.
- `reconciled.json` — accepted119-record scientific overlay; SHA256 `3f8838ed4e3e5b79c04fc91917ddba6f97c1bf8a3f341cd539fba479e381b361`.
- `reconciliation/final-accepted-ledger.json` — exact canonical record hashes, source-specific reasons and39 original-review hashes.
- `review-audit.json`, `before-after.json`, `summary-data.json` — full trace/coverage, old weighted versus new-unit comparison and selected examples.
- `build-validation.json`, `browser-validation.json`, `SOURCE-PRESERVATION.json` — actual final validation outputs.
- `browser-verification.png` — actual2000×1400 served-page capture, opened/visually inspected.
- `primary-verification.md`, `primary-graph-verification.md` — actual access scope: Bonaventura full-primary report, other targeted abstract/bibliography checks and unverified event limits.
- `reconciliation/PARENT-DECISIONS.md`, scientific addenda and immutable original/family/global review artifacts — methodological decisions and audit history.

Working project outputs are `../../../akathisia-rank.html` and `../../../akathisia-rank-data.js`. The actual served HTML/data hashes are pinned in `browser-validation.json` and `SOURCE-PRESERVATION.json`. Preview uses the working project root on loopback8765, not the DSH GUI3080; the managed preview is intentionally left running for inspection.

## Interpretation

The page ranks **derived evidence-support/coverage**, not validated clinical risk, incidence, effect size, certainty or independent-study totals. Human/direct is default. Benefit, harm and assessed/reporting nulls do not net. Source-grade labels are preserved, not scoring weights. Unspecified timing is not multiplied into four other states. **Zero means unknown/no eligible evidence in view, never safe.** Some retained graph/reporting claims remain primary-event/capture-unverified. See the full report before interpreting any row position or borrowed class context.

## Reproduce validation (from vendor-analysis project root)

```text
node pathways/tools/rank-akathisia-v3.mjs --check
node --test pathways/tools/test-rank-v3-evidence.mjs
node pathways/tools/test-rank-v3-build.mjs
node pathways/tools/test-rank-v3-browser.mjs http://127.0.0.1:8765/akathisia-rank.html
node pathways/tools/verify-rank-v3-preservation.mjs
```

The full build test uses disposable roots for failure injections and never mutates live originals. Publishing is separately exact-hash gated; no default check command overwrites the ranking. Do not rerun old weighted-score invariance as v3 acceptance. Historical progress/recovery text remains preserved under explicit completion preambles; no continuation queue is pending.
