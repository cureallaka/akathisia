# akalist / oe-convos - the master-list wing's conversation lane

This folder holds OpenEvidence conversations owned by the akalist wing: refinement
of the register's entries, calibration-pass consultation, and (once gated) corpus
ingestion questions. Threads live in `convos/<slug>/` using the program's standard
layout (`thread.jsonl`, `state.json`, `context.md`, `outbox-turn-*.txt`,
`articles/`, `side/`), driven by the shared runner at
`<home>\akathisia\<archive>\oe-convos\convos\akathisia-topn-sackett\side\oe-ask.ps1`
(copy or point at it; do not modify the seed convo's runner).

## Standing rules

- **Fresh threads only.** Never continue a closed thread from another wing; the
  seed register thread (`akathisia-topn-sackett`, root `196ae67c`) is CLOSED. The
  designated opener if that lane is ever revisited: "How should pole-specific
  akathisia outcomes be validated before they are used as mechanistic trial
  endpoints?"
- Model profile: `sackett` default; `snow` for heavy verification turns
  (exposure-base checks, meta-analysis number checks, provenance hunts - exactly
  the failure classes the seed audit caught: the false agomelatine/pimavanserin
  exposure-voids, the KarXT attenuation provenance, the iron sign).
- ASCII-only outgoing; <= 5,900 chars/ask; >= 80 s pacing; serial asks only;
  permanent abort on any 403/DataDome; never delete OE chats; 429 retry after
- **No OE asks without maintainer authorization.** The 2/day seed cap governs
  autonomous seeding; direct human commissions are logged here per-thread.
- Contamination contract per thread (`context.md`): side-matter only, never sent;
  withhold-then-release for program hypotheses; no silent collapse; no patient
  text or restricted-tier material ever enters a thread.
- Everything landed here is **hypothesis lane, model-consistency, not truth**.
  Promotion into `data/register-v2.1.json` is a human call and requires a
  provenance stamp (turn + article id) plus a criteria-spec check (any parameter
  change after seeing results forces a spec bump + full recalibration, both
  reports kept).

## Thread conventions for this wing

- Slug prefix `akalist-` (e.g., `akalist-calibration-pass`, `akalist-entry-vmat2`).
- Every thread's `context.md` states which register entries/columns it touches.
- Findings that change the register go through: thread artifact -> human review ->
  register edit + `criteria.md`/`params.json` version bump -> `node tools/test-score.mjs`
  -> `node tools/score.mjs` -> `node tools/build-html.mjs`.

## topics-queue (candidate threads, owner-gated)

See `topics-queue.md`.
