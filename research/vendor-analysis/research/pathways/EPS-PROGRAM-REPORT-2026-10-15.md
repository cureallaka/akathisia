
## Addendum 2 — derived candidate rank (2026-10-15, later the same day)

inference must not be averaged into a single number. Route chosen: 20 local offline subagent raters over the
banked records under `rank/RUBRIC.md` (zero OpenEvidence asks; OE second-sample calibration designed but
not authorized). Output: `../akathisia-rank.html` + `../akathisia-rank-data.js` — per-state anti-signal and
risk bars (never netted), provenance-mix bars, Top-5 strip, "Direct evidence only" mode, paradox watchlist;
shareable hash views (`#tardive.direct`).

- 119/119 records rated, 115 with directional signal, **0 anchor problems** (every rater anchor index-checked
  against the banked record it cites), ratings kept verbatim in `rank/ratings-*.json` for audit.
- Operational lessons: 12-record chunks exhaust rater context (7/7 died) → 6-record halves are the unit, with
  2-record thirds as fallback; finished raters self-write their ratings file (avoids chat-transcription loss);
  one hallucinated-output rater was caught by id/index validation and rerun.
- Scoring remains deterministic in the aggregator (grade-weight × provenance-multiplier, anti/risk separate).
  Direct-only sums run over all direct anchors; direct-only driver lists are built independently.
- Headless-verified: all four tabs, direct-only mode, paradox watchlist, hash routing; dark and light themes.

## Addendum 3 — maintainer review fixes: absence flag + graph-aware re-pass (2026-10-15, same day)


1. **#1 absence-vs-benefit typing**: aggregator regex-types direct anti anchors (tested-benefit vs
   AE-null/never-assessed wording); rows whose direct evidence is dominated by absence get a ⌀ badge
   (tooltip states the 25% rule); new "Benefit evidence only" mode drops absence anchors and re-sums
   (sarcosine 316->0, ulotaront 340->196, SS-31 315->115; THN102 keeps its RCT benefit and stays unflagged).
2. **#3 graph-aware re-pass (v2)**: briefs from sibling mechanism graphs (shared node ids -> quoted
   direction lines), RUBRIC-v2 mandates surfacing sibling contradictions in ten/par, 24 raters re-rated
   119/119 (0 anchor problems). Movers: sarcosine 316->36 rank 48; ulotaront 410 #1 acute (with ⌀ and the
   buspirone cross-record flag); tirzepatide #2 acute; mGluR5 NAM 341->129; GLP-1-Sm 221->18.
   Still open (maintainer decision): bank memantine/amantadine/magnesium records to arbitrate the NMDAR
   direction sarcosine's rank hangs on; v1 data kept (rank/ratings-*.json, akathisia-v1-rank-backup.js).
- Tooling: rank-graph-briefs.mjs, rank-build2.mjs, RUBRIC-v2.md, chunks-v2/, ratings-v2/, crosstension.json
  (curated cross-record tensions, incl. ulotaront-buspirone), absence/xf/absflag rendering in the page.
- Verified headless: 119/119 rated both passes, 0 anchor problems both passes, v2 page render clean
  (rows, Top-5, ⌀ badges, ⏻ flags, rubric-v2 link, both themes checked earlier; no mojibake).
