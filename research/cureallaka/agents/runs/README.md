# Run records

One record per pass. Written by the orchestrator, never by a role.

Required fields: model, prompt version, role contract version, graph commit sha, tokens in/out,
nodes created, edges created, edges killed, pass name, trigger, wall time.

The reason this exists: when an edge turns out to be wrong, the question is *which model, under
which contract version, asserted it — and what else did that same run produce?* Without run records
that question is unanswerable and a systematic error cannot be swept out. With them, a bad run is
one query and one revert.

## Imported from aka (2026-09-23)

`2026-08-26T06-45-17-692Z-grounder-ground-seed-edges.json` and
`2026-08-26T07-08-52-842Z-skeptic-falsify-E-000004.json` are byte-identical copies of the aka
repo's run records (aka@8f0f42e). They reference aka's edge ids as history: aka `E-000003`→
`E-000067`, `E-000004`→`E-000068`, `E-000005`→`E-000069`, `E-000006`→`E-000070` in this
repository's graph. See docs/HANDOFF-2026-09-23.md T1.
