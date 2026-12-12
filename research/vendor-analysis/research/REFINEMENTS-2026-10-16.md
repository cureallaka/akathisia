# Vendor-analysis refinements — 2026-10-16

This follow-up to `AUDIT-2026-10-16.md` checked the existing work with two independent code reviewers,
then implemented and tested fixes in a disposable project copy before updating this folder.
No OpenEvidence asks, paid model calls, new literature claims, or comparator-report reads were made.

## Corrected behavior

1. **Source absence flags survive the evidence-table export.** The previous builder dropped all 140
   explicit `absence` fields (138 true, 2 false). It now preserves each boolean and leaves missing
   flags missing. The drawer displays true flags as source annotations, without inferring benefit,
   safety, or whether an endpoint was assessed. Source records and statuses are unchanged.
2. **Schemas can be examined separately.** The evidence table filters the 119 v2.1 and 122 v2.2
   records; coverage cards use the current filters, including empty results. The lone v2.2
   `not_studied` state with findings is labelled a schema inconsistency rather than v2.1 wording.
   The generic null tooltip no longer claims every null came from an adequately sized study.
3. **MPR evidence coverage counts stable cluster IDs once.** Nested domain/provenance views had been
   added together. SS-31 showed 12 for 3 clusters; tirzepatide 2 for 1; 5-HT1A 10 for 5. Across the
   historical 119 records, the old summed-view total was 117; the unique cluster total is 48.
   The page now separates outcome, population and provenance and links to a matching timing view
   with the compound opened. Scoring engines, model results and calibration were not changed.
   Its text escaping also preserves literal reserved characters rather than interpreting source text as HTML.
4. **Physiologic depression no longer becomes a mood association.** The concept matcher now excludes
   marrow, motor, neuromuscular, synaptic and related suppression phrases. Thymalin's hematopoietic
   and motor labels had generated a human-treatment role for major depression. Four compounds
   (thymal, a3, derm, oxir) lose false mood associations; mgac retains its separate mood-labelled
   clinical-effect entry. Mood concept coverage changes from 175 to 171; the dashboard was rebuilt
   from the corrected roll-up. This is label disambiguation, not new medical evidence.
5. **Direct rank visitors see the review boundary.** A visible notice states that 119 of 241 records
   have the historical review; the remaining 122 are outside the ranking. `?record=<id>` plus the
   existing view hash opens the named record. The accepted rank payload remains byte-identical.
6. **Legacy writers cannot downgrade v3 or erase its historical chunks.** A shared guard runs before
   writes, deletion or rebuild subprocesses in `rank-akathisia.mjs`, `rank-build2.mjs`,
   `rank-chunks.mjs`, and `test-rank-build.mjs --rebuild`. It refuses v3/future outputs and malformed
   canonical data without executing that data. Recognized legacy projects still work in separate copies.

## Verification

`node pathways/tools/check-project.mjs --browser` runs the selected current checks without rebuilding
project artifacts or banking acceptance records:

- 59 offline tests: source/export fidelity, mood-label distinctions, historical review coverage,
  MPR deduplication and links, legacy write protection, and the existing v3 evidence rules.
- Evidence-table browser checks: 241 rows, schema filters, matching coverage denominators, empty
  results, source absence annotations, drawer navigation and zero page errors.
- Dashboard browser checks, including every condition × family cell recomputed from the corrected data.
- Export browser checks, including actual CSV/JSON downloads and full-record preservation.
- Rank browser checks: all 90 view combinations, 88,565 assertions, the MPR-to-rank compound link,
  partial-coverage notice, source links, and private-browser cleanup.

The rank screenshot was also inspected. The full comparison of the disposable copy against the
source folder showed no changes to raw records, graphs, prompts, banked review records, accepted rank
data, or MPR model results. Only the listed viewer/tooling changes and their derived payloads were applied.

## Preservation and limits

Before replacement, each affected existing file is copied under
`_archive/2026-10-16-codex-refinements/`, preserving its relative path. `MANIFEST.json` records original
and replacement SHA-256 values and identifies newly added files. Nothing is deleted.

The project is still a local research collection rather than a source-verified medical database.
The rank remains a historical 119-record review; its full-corpus rebuild/preservation checks still
refuse the 241-record inventory. Extending the review, source-claim adjudication, MPR/comparator
governance and the other maintainer decisions in `README.md` remain open. Current checks do not resolve them.
The older condition-browser suites still require an explicit correct server URL; they are not included
in this runner. The current suites check for external requests after observation, rather than claiming
to provide network isolation.
