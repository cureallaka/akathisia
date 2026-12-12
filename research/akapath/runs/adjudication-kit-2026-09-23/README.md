# Adjudication kit — 2026-09-23 (47 items, one afternoon)

1. Open `kit.html` in a browser (offline; the only links are PubMed abstract pages).
   It does not save as you go: keep the tab open until you have downloaded.
2. For each of the 47 items read the claim and the abstract, choose one option
   (40 backfill items: SUPPORTS / ON_TOPIC_NOT_SUPPORTING / OFF_TOPIC / UNSURE;
   7 design-class items, one per paper: one of the `design_classes`, with
   `unresolved` as "can't tell"), optionally add a note.
3. "show the model's verdict" stays disabled until you have chosen — anti-anchoring
   (backfill items only; the design-class items have no model verdict).
4. Enter your initials at the bottom, click **Download decisions**, keep the JSON.
5. Dry-run the apply tool from the repo root:
   `node tools/apply-adjudication.mjs <path-to-decisions>.json`
   — it prints strict/lenient precision (Wilson 95% CI), Cohen's kappa vs the
   2026-09-21 model verdicts, and every planned write, and writes nothing.
6. If the plan looks right: `node tools/apply-adjudication.mjs <file>.json --apply`
7. Then rescore: `npm run score && npm run report && npm run brainmap`.

SUPPORTS promotes the backfilled citation to `verified` (scored from now on);
ON_TOPIC_NOT_SUPPORTING / OFF_TOPIC mark it `rejected` (excluded from scores,
never resurrected by a re-verify); UNSURE leaves it untouched. Design-class
choices write `design_class` + `design_class_source: "human:<initials>"` on every
citation of that paper the pubtype audit flagged, and re-cap those evidence
entries' tiers with the standard pubtype-audit rule (only ever weakens).

**Model review, 2026-09-24 (model judgement, not human adjudication):** at the maintainer's
direction, two independent Claude reviewers did all 47 items blind to the 2026-09-21
model verdicts, and a third arbitrated their 8 disagreements (all OFF_TOPIC vs
ON_TOPIC_NOT_SUPPORTING, which apply identically). Files are in `model-review/`.
Model actually used, per the subagent logs: all three were launched to inherit Claude
Opus 5.5, but ran mostly on **Claude Opus 5**. The reviewers switched after their first 2
of 14–16 turns and the arbiter after 5 of 11. The switch was not requested, and the logs
give no reason.
- A and B picked the same 10 SUPPORTS and agreed on all 7 design classes. Backfill kappa
  A-vs-B was 0.69.
- Consensus dry-run: strict precision 25.0% (10/40, Wilson 95% CI 14.2–40.2%), lenient
  77.5%. Kappa vs the 2026-09-21 model verdicts was 0.647.
- Applied 2026-09-24 at the maintainer's direction as `model:claude-consensus-2026-09-24`: 10
  citations verified, 29 rejected (PMID 17436 was no longer in its record), 8 design classes
  set. The apply tool now records the file's declared provenance (`human:` or `model:`).
  Two of the 10 verified were borderline for both reviewers: `slc6a4-sert-inhibition#5` was
  judged on its title alone (no abstract), and `lipophilic-beta-adrenoceptor-antagonism#19`
  is a narrative review.

**Threshold curve, 2026-09-24 (model judgement):** a seeded stratified top-up of 146 more
backfill candidates, with the same two-reviewers-plus-arbiter method (promote/reject
agreement 143/146), plus the kit's 40, run through akagrid's
`jobs/lit_index/threshold_curve.py`. Files are in `model-review/threshold-extension/`.
Supported share by cosine stratum:

| cosine | 0.60-0.64 | 0.64-0.68 | 0.68-0.72 | 0.72-0.76 | 0.76-0.80 | 0.80+ |
|---|---|---|---|---|---|---|
| supported | 0/25 | 2/25 | 3/30 | 8/35 | 13/35 | 23/35 |

Population-weighted results:
- All 1,568 candidates: 15.9% [11.1, 20.7], about 249 correct.
- A cut at 0.76 keeps 274 at 49.1%; a cut at 0.80 keeps 115 at 65.7%.
No cut makes promotion without review safe.

**Top-down census + purge, 2026-09-25 (model judgement).** Every unreviewed candidate at
cosine >= 0.76 (204) was reviewed the same way (two blind reviewers, kappa 0.87 on labels,
0.90 on promote/reject; 16 disagreements arbitrated in the main session). Both top strata are
now a census, not a sample: 0.76-0.80 is 60/159 supported, 0.80+ is 66/115. Applied, and every
still-unreviewed candidate below 0.64 (342) was rejected by rule
(`tools/purge-backfill-below.mjs`, stamped `rule:cosine-below-0.64`, 0/25 supported in review).
Pool after: 139 verified, 591 rejected, 838 still unreviewed (all between 0.64 and 0.76).
Live verified citations across the corpus: 54 -> 183.

Model note for all three rounds: every reviewer was launched to inherit Claude Opus 5.5 and
each switched to Opus 5 within its first few turns, unrequested and with no reason logged.
The extension arbiter ran on Opus 5.5; the census arbiter (main session) ran on Opus 5.

Research adjudication of citation-to-claim fit. Not treatment guidance.
