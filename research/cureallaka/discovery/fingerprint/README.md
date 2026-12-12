# discovery/fingerprint — post-withdrawal receptor fingerprint, and the step from receptors to molecules

**Folded in from `akafp@cc3bedf` on 2026-09-28.** akafp is frozen, and its history, `cache/`
request record, `EXPORT.json` and FAERS data remain there. The fold-in followed `FOLD-IN.json`
with the following changes:
- The vendored resolver was removed. Its one importer now uses `swarm/lib/resolve.mjs`.
- The hand-typed C5 constants now read `exports/post-withdrawal-v1.json`. Every value is
  unchanged.
- The cureallaka root is `../..`.
- `repurposing/faers-v1.json` was held back, so the ledger has **no FAERS column**. The column
  folds in only once it is complete and restricted to suspect-role reports (maintainer rulings
  2.1/2.5, review amendment A2).

The builders re-verify offline from the gitignored `.cache/`: `node repurposing/build_ledger.mjs --check`,
`node alpha2delta/build_series.mjs --check`.

WP-1 asked whether the corpus's own post-withdrawal outcomes separate known-positive from
known-negative receptor pharmacology. They do, coarsely: 7 of 8 computable pre-registered
directional calls matched (one-sided p ≈ 0.035), the kill criteria passed in sign only, multi-target
binding is the dominant confound — [FINDINGS.md](FINDINGS.md), pre-registered in [predictions.md](predictions.md).

Then the KarXT question: *which molecules*. [repurposing/LEDGER.md](repurposing/LEDGER.md) (rules
pre-registered in `repurposing/rules_v1.json`) lists 902 rows, each one compound acting at a target
the program's persistent-priority hypotheses name, grounded by a ChEMBL mechanism id. Nothing is
ranked and no row is a treatment suggestion. [alpha2delta/series-v1.json](alpha2delta/series-v1.json)
rebuilds WP-2's α2δ-1 series: ChEMBL's curation of PMID 15109633 carries the author-label crosswalk
that was believed to need a paywalled table, and confirms the α2δ-2, functional and kinetic
counter-data is absent.
