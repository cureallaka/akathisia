# swarm/curriculum — Pass-A seeds from Pass-C (v1)

Every Pass-C verdict file (`swarm/runs/C/*.json`) ends each challenge with the Skeptic's
`experiment_needed`: what would test the claim it attacked. Until v1, nothing read those fields.
`swarm/lib/curriculum.mjs` copies each one verbatim into a seed that a human can launch a Pass-A
session on. It parses, validates, dedupes and writes. It does not select, rank, schedule or call
a model. Brief: `swarm/HANDOFF-2026-10-14.md`.

| File | What |
|---|---|
| `seeds-v1.json` | every seed, built with default flags (no filter, no limit); totals in its `counts` block. **Adopted 2026-10-14** as r2's input of record (`ADOPTION.md`) |
| `ADOPTION.md` | the adoption record: maintainer delegation, sha256 pin, input commit, check commands |
| `seeds-v1.md` | sample launch sheet, the first 25 seeds in file order (`--md 25`). File order clusters by slug, so this shows the format and is not a selection |
| `preregistration-passa-r1.json` | round 1's preregistration: selection rule, sheet sha256, model tier, cost estimate, $20 cap, success criteria. Committed before any model call |
| `sheet-r1.json` / `sheet-r1.md` | the 80 seeds round 1 actually ran on, with the selection provenance |
| `movement-r1.json` | verdict-movement baseline: per-seed origin mapping, append-ready `events`, and the `c_snapshot` state `movement.mjs --since` diffs against |

## Build and check

```
node swarm/lib/curriculum.mjs                  # rebuild seeds-v1.json
node swarm/lib/curriculum.mjs --check          # exit 0 identical, 1 different or missing
node swarm/lib/curriculum.mjs --md 25 --check  # also checks seeds-v1.md
node swarm/lib/selftest-curriculum.mjs         # PASS
```

| Flag | Effect |
|---|---|
| `--severity LIST` | keep only these severities (comma list from `critical,major,minor`; anything else exits 2) |
| `--limit N` | cap the seed count after filter, dedupe and sort (N ≥ 0) |
| `--md N` | also write the `.md` sheet next to the `.json`, with the first N seeds (0 = skip) |
| `--out PATH` | another `.json` path; it must resolve inside `swarm/curriculum/`, or the run exits 2 and writes nothing |
| `--check` | rebuild in memory and compare; never writes |

## Schema

`tool`, `input` (`source`, `commit`, `files`), `counts` (always the full recount, even under
`--severity`/`--limit`), `flags` (what was applied), `seeds`. Each seed has exactly `id`
(`<slug>#c<index>`, 0-based), `slug`, `verdict`, `severity`, `polarity`, `evidence_id`,
`experiment_needed`, `also_in`. Verdict, severity, polarity and evidence_id are recorded
provenance. They are not a rank, and no score, priority or weight field exists anywhere.

## Rules

- **Deterministic.** The same inputs give byte-identical output, with no wall-clock time.
  `input.commit` is the commit that last changed `swarm/runs/C`, plus `-dirty` when the input has
  uncommitted changes. It is not HEAD, which moves on every unrelated commit. Seeds sort by
  slug in code-unit order, then challenge index.
- **Verbatim.** `experiment_needed` is copied as written. Trimming is used only to test for
  emptiness. Absent and empty fields are counted, not seeded.
- **Dedupe.** The key is lowercased, with whitespace runs collapsed and the ends trimmed. The first
  seed in sort order is kept with its own text, and `also_in` lists the slugs that collapsed into
  it. `--severity` filters before dedupe, so a kept severity is never lost to a collision with a
  dropped one.
- **Malformed input stops the build.** A file that does not parse, a severity outside the
  Skeptic's vocabulary (`swarm/passes/falsify.mjs`), or a duplicate slug exits 2 and names the
  file. No file is skipped silently.
- **`--check` and line endings.** The repo runs `core.autocrlf=true`, so the comparison is against
  the bytes git stores (CRLF read as LF), as `tools/export_manifest.py` does.

## Trigger discipline

A human runs the tool when new Pass-C verdicts land (`DISCOVERY_LAB.md` §5: new evidence, not
the clock). It schedules nothing. A failing `--check` only means the inputs changed. A Pass-A
session on a seed follows `agents/roles/scientist.md`: it drafts the competing mechanisms that the
quoted experiment would discriminate. The sheet names a seed's origin as context and leaves out
the claim the Skeptic attacked. It never asks for evidence for a named model (`DISCOVERY_LAB.md`
§6).

## Round 1 (r2, 2026-10-14, under the maintainer's delegation of the review steps)

`swarm/passes/expand.mjs` + `swarm/tools/run-a.mjs` ran Pass A (Scientist contract,
`z-ai/glm-5.3-flash`, preregistered seed/temperature/tokens) on the 80-seed sheet: 3-record pilot,
then 80 round records, 0 retries, **$0.0639 billed** against the $20 cap. Records:
`swarm/runs/A/records/` (+ `pilot/`, `checkpoint.json`, `RUN-REPORT-r1.md`).

Delegated compliance review (nothing repaired, deleted or ranked — findings recorded):

| Criterion | Result |
|---|---|
| (a) ≥2 mutually incompatible mechanisms, cross-named | **79/83** — 4 records with `incompatible_with` empty on every mechanism (substance competes; the marker is missing) |
| (b) every mechanism has statement/explains/fails_to_explain/kills/level | **82/83** — 1 record with empty `kills` on 3 of 4 mechanisms (`scientist.md` makes kills mandatory) |
| (c) zero confidence-language phrases | 83/83 |
| (d) spend ≤ cap | pass ($0.0639 / $20) |

Full read of the 10 seeded-sample records: `swarm/runs/A/review-r1.json` (`full_read`), notes in
`swarm/runs/A/review-notes-r1.json`. `swarm/lib/movement.mjs` (+ selftest) builds the movement
baseline and lists §5 triggers (`--since`); it lists, never schedules.

## Round 3 (r3, 2026-10-14, GLM continuation session)

Pass C on the r1 A records, preregistered at `preregistration-passc-r3.json` (amendments 1–3 in
its `registered.amendments`): the mid-tier pilot was killed 166/166 by the provider-side content
filter (the same rejection that flagged the Opus session — `finish_reason: content_filter`,
empty content, no usage), so Pass C re-registered on `openai/gpt-6-astra`, September's Pass C
model (1,223/1,223 then, zero filter hits); the cap moved $20 → $25 on pilot actuals; and a
3-id input dedupe (r1's pilot seeds duplicate round records with independently generated
mechanisms) was registered, with the affected verdicts re-run against the main generation.

| | |
|---|---|
| records attacked | 80 unique (deduped; 87 calls incl. corrections) |
| mechanism verdicts (352) | WEAKENED 231 · INSUFFICIENT 100 · FALSIFIED 21 · SURVIVES 0 |
| challenges (896) | CONTRADICTS 236 · MIXED 366 · INSUFFICIENT 268 · NULL_RESULT 6 |
| registered criteria | a PASS · b FAIL on one record (extra `id` key on 9 challenges) · c PASS · d PASS |
| spend of record | $20.17 checkpoint (incl. ~$0.99 replaced-call spend); per-record sum $18.72 |

Outputs: `swarm/runs/A/C/` — `records/` (+ `pilot/`, checkpoints), `RUN-REPORT-r3.md`,
`review-r3.json` (+ `review-notes-r3.json`; the seeded 10-record sample read in full, 9/10
schema-perfect). The loop's next input already exists: r3's challenges carry `experiment_needed`
again, so curriculum round 2 can emit seeds from C-on-A challenges.

## Round 4 (r4, 2026-10-16, GLM 5.3 Flash self-looped under the maintainer's go-ahead)

The two recorded prompt hardenings were applied before anything ran: `swarm/passes/expand-r4.mjs`
(a new module — expand.mjs stays byte-identical, its r1 registration pins its prompt bytes) makes
`incompatible_with` cross-naming and mandatory `kills` explicit; `falsify-a.mjs` states the exact
challenge-schema key set in place (r3's registration pins rules as text). `swarm/lib/curriculum.mjs`
v2 gained `--in`/`--shape r3a`, and seeds-v2 was emitted from the r3 C-on-A challenges: 80 records,
876 challenges, 876 seeds, dedupe 0, input commit `8539886`.

`swarm/tools/run-a-r4.mjs` drew `sheet-r4` (80 seeds over 60 distinct A-record slugs, mulberry32
seed 20261016, the FALSIFIED rule plus the remainder draw under the slug cap — the first draft's
hard minimums were infeasible under the cap and were dropped before anything was committed), and
`preregistration-passa-r4.json` was committed before any model call. Pilot 3/3 OK; the round ran on
`z-ai/glm-5.3-flash`: **83 records (pilot + round), 0 failed, 0 retries, billed $0.0700 against the
$20 cap**. Registered criteria: **a PASS, b PASS, c PASS, d PASS — 83/83 each**; both r1 failure
classes (empty `incompatible_with`; empty `kills`) are closed by the hardening. Outputs:
`swarm/runs/A/r4/` — `records/` (+ `pilot/`, `checkpoint.json`, `RUN-REPORT-r4.md`), `review-r4.json`
(+ `review-notes-r4.json`; the seeded 10-record sample read in full, 10/10 fully compliant on every
hard item, judgment-level findings recorded: level-fit looseness in 4 records, negated hedges in
`fails_to_explain`, template repetition across records). `movement.mjs --since` lists no triggers
(swarm/runs/C is unchanged since `a1557b3`; the r4 records' origins live under `swarm/runs/A/C/`,
which movement v1 does not snapshot — a v2 question for a later round).

## What the next round would add (owner-gated)

- **r5, Pass C on the r4 records**: the hardened falsify-a prompt is already in place
  (`falsify-a.mjs`, "exactly these seven keys"); the round attacks 83 r4 records (~$19 at r3's
  expensive-tier actuals; the cheap tier is content-filter-proven for Pass A but unproven for
  Pass C) — its own preregistration and cap.
- **Origin-claim movement**: re-running Pass C on the origin pathways fills
  `movement-r1.json`'s `events`; a movement v2 would also snapshot `swarm/runs/A/C/` so r4's
  origins are trackable. Bigger round; needs its own preregistration and cap.
- Both can run in either order; movement is the metric that makes the loop's progress
  measurable, seeds are the metric that makes it compound.
