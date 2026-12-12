# Rank build: tolerability separation and state gate

Completed 2026-10-15. This is an offline software/display correction over the existing banked v2.1 data and v2 ratings, not new research or treatment guidance.

**Preview:** http://127.0.0.1:8765/akathisia-rank.html  
**Tolerability view:** http://127.0.0.1:8765/akathisia-rank.html#acute.tolerability

## Backup

Fresh pre-edit backup, with mirrored relative paths:

`pathways/rank/backup-pre-tolerability-20261015-123315/`

Its `SHA256SUMS` covers 66 files, all verified after copying and again during validation. It includes the original page, generated rank data, full v2 data export, ranking tools, rubrics, crosstensions, active/parent v2 chunks, ratings, and prior handoff. The earlier `backup-pre-tolerability-20261015-120751/` was not changed.

Downloadable archive: `backup-pre-tolerability-20261015-123315.zip` (all 66 files plus the checksum manifest; every archived file was compared byte-for-byte by SHA-256 with the verified backup). Archive SHA-256: `5ca94fb91e1f27a0d53aa459aa6ebef9c6a7fc33d2c94afc6d53db930456f2c8`.

For a rollback of the three existing files changed by this fix, restore these relative paths from the fresh backup to the project root:

- `akathisia-rank.html`
- `akathisia-rank-data.js`
- `pathways/tools/rank-akathisia.mjs`

The new helper/review/test files are not used by the old builder. Preserve the corrected outputs separately before a rollback if they are still needed.

## Changes

### Evidence separation

The old `STRONG_BEN`/`ABSENCE` regex and its benefit-filter/⌀ stopgaps were replaced by explicit, full-text-reviewed decisions in `anchor-types-v2.json`. All 775 active state/direction anchor references were reviewed (691 distinct source anchors):

| Classification | References | Treatment in the build |
|---|---:|---|
| Directional | 707 | Preserve the existing rater direction/provenance; anti still passes the state gate |
| Tolerability | 51 | Separate tolerability score/driver lists, never anti or risk |
| Unassessed | 16 | Unscored: missing outcomes, selected-list omissions, or unassessed time/state windows |
| Null therapeutic efficacy | 1 | Unscored; lack of benefit is not safety evidence |

All 296 pro/risk references remain directional. None was a null-only risk anchor.

AE-surveillance nulls are explicitly limited to the ascertainment actually reported. A trial can report no movement AEs without a dedicated BARS instrument, but that is not a targeted negative screen or proof of safety. A drug merely missing from a top-N/common-AE/significant-drug list earns no tolerability points. Generic PV absence does not establish an unassessed withdrawal/persistent-state negative.

Mixed evidence is not processed with an “any null wins” rule. Actual motor improvement plus an unchanged ancillary endpoint remains directional; conflicting therapeutic findings remain flagged. In particular, `nNOS/NO signaling` no longer spuriously matches “no signal”, and reduced PV reporting odds are not mistaken for therapeutic improvement.

### State gate

Anti scores are allowed only when the **record's target-state status** is `documented` or `conflicting`.

`insufficient`, `studied_not_found`, `not_studied`, missing, and unknown statuses receive zero anti scores and empty anti driver lists, including when the rated anchor came from a whole-record mechanism/human/inventory section.

Of the 411 remaining anti-direction references, 80 pass this gate and 331 remain unscored status-gated hypotheses. They are not relabeled as tolerability. Their reasons and source quotes remain in the audit and in expandable review details (up to three highest-weight anchors per group in the page).

### Scoring conventions retained

- Grade weights: E1 100, E2 55, E3 30, E4 12, E5 6, E6 3; existing ungraded fallback 8.
- Provenance multipliers: direct 1, class 0.6, target 0.35, inferred 0.25.
- All-evidence score: sum of the top five eligible anchors per axis.
- Direct-only score: sum of **all** eligible direct anchors, preserving the pre-existing contract.
- Anti, risk, and tolerability are separate and never netted.
- The unit is a **banked anchor, not an independent study**. A study represented in several banked sections can contribute more than once; study-level deduplication was not added in this fix.
- Full source text and full rater rationale are used before any display clamping. Original grades, provenance, citations, source records and raw rating files were not rewritten.

### Fail-closed rebuilds

The reviewed input SHA-256 pins all active anchor membership, complete text/rationale, status, direction, provenance, grade, inference and state applicability. Input changes require review; generation timestamps alone do not.

Declared classification counts are also checked, catching accidental deletion/addition of review decisions with otherwise unchanged source inputs. Every source record must be represented in the active chunk/rating collection, including zero-anchor records; missing records or duplicate source IDs stop the build before either output is overwritten.

The current review intentionally covers **`ratings-v2`**. Legacy v1 inputs do not match this review and fail closed rather than silently reusing v2 decisions. Original v1 ratings/artifacts remain intact. Do not refresh the fingerprint merely to bypass an error: inspect the changed full inputs and review decisions first.

## Viewer

`akathisia-rank.html` now has three independent columns and sort axes: anti, risk, and tolerability. State status is displayed beneath each compound. The old benefit option and ⌀ marker are removed; legacy `#state.benefit` links map to the corrected all-evidence view.

Only positive values on the selected axis receive numeric ranks/top-five links. Records with other-axis evidence can remain in the table with a dash rank. Direct-only rows with no direct score move into the explicitly unranked list, not out of the data. Additional scored drivers genuinely expand inline; unscored panels disclose their top-three display limit and link to the complete audit. Tolerability labels say it is not benefit or proof of safety. Provenance mix is for scored directional evidence only. Existing tension/paradox/cross-record notes remain.

## Validation

- **119/119 records** accounted for in every state, including zero-anchor records; zero unrated records or anchor problems.
- **23 unit/corpus regression tests passed.**
- **2,856 score checks and 2,856 driver-list checks passed**, plus all state maxima and scored/unranked partitions.
- **952 historical risk-score checks passed** (119 records × four states × all/direct). Pro/risk values and driver identities/order/grades/provenance/citations are unchanged from the fresh backup.
- **66 backup checksums verified; 63 other backed-up files (including source/rating/rubric inputs) remain byte-identical.**
- A second normal build changed only generation timestamps in data/audit.
- A disposable-project regression removed the real zero-anchor record `5ht5a` from a chunk. The real builder rejected it and left both pre-existing output sentinels untouched; live inputs were never changed.
- Final Chrome browser regression passed **49,294 assertions across all 24 state × evidence-filter × sort-axis combinations**: numeric/visible scores, correct drivers, positive-only top-five ranks, statuses/gates, hashes/history/reload/legacy links, theme persistence, scrolling, expandable unranked lists, and restored in-memory empty-view fixtures. No runtime exceptions, console errors, failed requests, HTTP errors or warnings were recorded.
- Same-origin targets are checked over HTTP. External citation hrefs are validated without visiting them. A fresh disposable Chrome profile is closed/removed after testing; no interactive browser profile is reused.

Machine results: `tolerability-validation.json` and `tolerability-browser-validation.json`. Browser capture: `tolerability-verification.png`. Full 775-reference disposition/source audit: `tolerability-audit.json`.

### Acute examples (derived display scores, not clinical comparisons)

| Record | State status | Anti before → after | Tolerability after | Risk unchanged |
|---|---|---:|---:|---:|
| Ulotaront | studied_not_found | 410 → 0 | 355 | 0 |
| Tirzepatide | studied_not_found | 378 → 0 | 360 | 0 |
| SS-31 | studied_not_found | 200 → 0 | 200 | 0 |
| THN102 | documented | 218 → 8 | 100 | 265.75 |
| MAO-A reversible inhibitor | documented | 165 → 0 | 110 | 101.75 |

THN102's remaining 8 comes from the existing ungraded human-report fallback; its actual SAS-improvement anchor was retained, not regraded. Its unreported BARS outcomes earn neither score. Sarcosine's existing v2 mechanism anchors are status-gated; unanchored source findings were not added to the ratings to manufacture tolerability points.

## Reproduce

From `vendor-analysis/pathways`:

```powershell
node tools/rank-check.mjs ratings-v2
node tools/rank-akathisia.mjs ratings-v2 "rank/RUBRIC-v2.md"
node --test tools/test-rank-evidence.mjs
node tools/test-rank-build.mjs "rank/backup-pre-tolerability-20261015-123315" --rebuild
node tools/test-rank-browser.mjs "http://127.0.0.1:8765"
```

The browser check requires Node 24+ and Chrome/Edge. It uses built-in Node modules and raw CDP; no packages are installed. `CHROME_PATH` or `EDGE_PATH` can override executable discovery.

The static preview is rooted at `vendor-analysis`, matching `.claude/launch.json`. It is already running for this verification; if restarted later, run from that root (only when port 8765 is free):

```powershell
py -m http.server 8765 --bind 127.0.0.1
```

No OpenEvidence asks, literature searches, source re-ratings, or banked-data rebuild were performed.
