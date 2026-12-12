# B23 review version bookkeeping

- Original assigned review remains `reviews/B23.json`, unchanged: SHA256 `88a0e4d4de346b3a7e87cfd35ff275db52706932f743be992c7a0b98197fa212`, 115223 bytes, 3 records, 58 item decisions, 80 claims.
- Corrected candidate is now **`review-versions/B23-v2.json`**, unchanged after the move: SHA256 `d2c6f95912dd73ea83e6b282df5c9e04efa303134836a248aaa602cd4ea61c56`, 122770 bytes, 3 records, 58 item decisions, 88 claims.
- The candidate was initially created by temporarily moving the original review aside, running the unchanged materialization helper against the revised manual draft, renaming its new output to `B23-v2.json`, and restoring the original review. A before/after hash check confirmed byte-identical restoration. This is documented transparently, not a silent replacement of the independent original.
- Parent subsequently clarified that `reviews/` must contain exactly the assigned Bnn.json originals. Accordingly only the v2 candidate was moved outside that directory to `review-versions/`; neither review's contents were edited. There will be no further materialization or temporary movement of the original.
- `drafts/B23.json` contains the explicit 88-claim candidate and its revisionInfo has been updated with this bookkeeping and current candidate path. The preserved candidate's embedded revisionInfo still names its earlier `reviews/B23-v2.json` location because preserving its exact bytes/hash takes priority; this note is the authoritative location correction.
- Family C03f should compare original and candidate against the complete source and carry accepted explicit extra AE clauses into reconciliation. Do not accept/count both review versions or duplicate patients.

## Scientific scope unchanged

The eight added candidate claims make HER-096 Phase1b injection-site adverse events/general safety negatives and parent-CDNF mild/moderate adverse events/placebo-comparative nulls explicit rather than leaving them solely in context. All 58 source-item decisions remain present; no AK adjudication, source, graph, rating, snapshot, UI or build was changed. Zero eligible observed human AK/explicit animal AK-like claims were identified; this means unknown, not no risk. Full assigned reading was 1971 lines including both complete graphs per record, all raw items, lossless references and dictionaries.
