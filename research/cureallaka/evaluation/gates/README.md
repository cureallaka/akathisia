# Gates

Executable checks. Gates are the only part of this repo with teeth — everything upstream
(role contracts, schema docs, orchestration design) is advisory, and an agent that ignores advice
still has to get past these.

Gate numbering follows `docs/akathisia_project_full_spec.md` §8. Gate 0 and the privacy gate
are additions to that list; the privacy gate is named rather than numbered because the spec's
numbers were already taken, and renumbering a spec people cite is worse than a name.

| Gate | File | Blocks merge | Status |
|---|---|---|---|
| 0 — graph schema integrity | `gate0_schema.py` | yes | **live, in CI** |
| **privacy** — no identifying content in a public artifact | `gate_privacy.py` | yes (self-test + tracked tree) | **live, in CI**; **required before any public build** |
| 1 — human annotation benchmark | — | — | planned, Track B |
| 2 — known-positive recovery | — | — | planned, first real signal check |
| 3 — known-negative rejection (anticholinergics) | — | — | planned, the sharp one |
| 4 — phenotype adjudication | — | — | planned, Track B |
| 5 — negative-control exposure | — | — | planned, Track B |
| 6 — external concordance | — | — | planned, before public launch |
| 7 — phenomenology ablation | — | — | planned, Track B |

Gate 0 is the one the Discovery Lab depends on: agents write to `graph/`, and unvalidated writes
to a shared substrate are how a knowledge graph quietly becomes a pile of confident assertions.
Gates 2 and 3 are the cheapest real signal on whether extraction works and should run as soon as
there is an aggregated table (`PROJECT_PLAN.md` §7).

## Gate 0

```bash
pip install -r requirements.txt
python evaluation/gates/gate0_schema.py --graph graph        # validate
python evaluation/gates/gate0_schema.py --graph graph --json # machine-readable
python evaluation/gates/gate0_schema.py --graph graph --strict  # warnings are errors
bash evaluation/gates/test_gate0.sh                          # prove the rules still fire
```

Exit 0 clean · 1 errors · 2 could not run.

### What it enforces

Schema mechanics (required fields, controlled vocabulary, id/filename agreement, endpoint
resolution, duplicate ids) plus the epistemic rules that are the actual point:

- every edge carries a resolvable external identifier, or is honestly labelled `UNGROUNDED`
- `tier` never exceeds the `source_class` ceiling; `sponsor_conflict` drops it one further
- `OBSERVED` claims have no derivation path; `INFERRED` claims have one *and* a stated reasoning step
- **weakest link** — a derived claim cannot be stronger than the weakest edge it rests on
- corpus-derived edges carry all four counts and a denominator
- binding/affinity relations carry a measure, value and unit
- non-selective evidence carries a confound note
- no role reviews its own assertion
- hypotheses state a kill condition

### The self-test

`test_gate0.sh` runs the validator against `fixtures/graph_bad/`, a vault where every file violates
something specific, and asserts each rule still fires. A validator that silently stops checking is
worse than no validator, because the green check keeps appearing.

Adding a rule means adding a fixture and a line in `fixtures/expected_bad.txt`.

## The privacy gate

The check `CLAUDE.md`'s data-handling section requires before a website, an MCP server, or a
public repo flip. Nothing in the spec's Gates 1–7 covers it.

```bash
python evaluation/gates/gate_privacy.py --target signals_public       # an export
python evaluation/gates/gate_privacy.py --target product/build        # a site build
python evaluation/gates/gate_privacy.py --target . --corpus data/raw \
    --exclude evaluation/gates/fixtures                               # the tracked repo
bash evaluation/gates/test_gate_privacy.sh                            # prove the rules fire
```

Blocks on: raw-schema identity fields surviving into an export (`author`, `profile`,
`permalink`, …), profile URLs and reddit handles, emails, phone numbers, Facebook numeric/pfbid
ids, and **verbatim overlap with the raw corpus** (any shared 12-word span, tunable via
`--min-words`). Warns on first-person narrative phrasing, which is where a paraphrase that is
still someone's story shows up.

It skips gitignored local-only trees (`data/`, `junk/`, `private/`, `literature/`) by design —
the corpus is the thing being protected, not a publication target. Non-text files are listed
as unreviewable rather than silently passed: images, PDFs and media need human review.

#### 2026-09-21 — three defects fixed, one open question

Tracking the Discovery Lab's output (`swarm/`, 2,483 files) put the gate under load for the
first time and exposed three of its own bugs. All three are fixed; details and the commands
that measured them are in `docs/IMPROVEMENT-2026-09-21.md` (T1 addendum).

- `fb_numeric_id` fired on DOIs. Its lookbehind excluded a preceding digit, dot, slash or dash
  but not a preceding **letter**, so `10.1017/S1092852912000107` matched. Widened to `\w`.
- `phone_us` fired on DOI page ranges — `10.1128/AAC.46.3.716-723.2002` ends in a phone-shaped
  run. A second lookbehind excludes a digit-then-dot prefix only.
- `TEXT_SUFFIXES` had no `.mjs`, so the Lab's entire source was reported *unreviewable* rather
  than scanned. `.mjs`, `.cjs` and `.ps1` added; `.sh` deliberately left out, because the
  gates' own self-tests must quote fixture identifiers verbatim.

`fixtures/publish_good/literature_refs.md` pins the DOI shapes that must never block, and
`fixtures/publish_bad/leak.mjs` pins `.mjs` coverage via two rules that fire nowhere else.

**Open:** `IDENTITY_KEYS` contains `name`, which collides with mechanism labels in
`swarm/runs/synthesis/synthesis.json`. The key list was **not** narrowed; CI carries a
one-file exclusion instead. The decision is the maintainer's — see OQ-1 in the ledger.

**A clean run is a precondition for publishing, never a substitute for reading the output.**
It catches mechanical leaks. It cannot judge whether a paraphrase is still re-identifying, and
forum prose re-identifies easily. The open question flagged in `PROJECT_PLAN.md` §8 — whether
the source Facebook group is public or closed — is a human decision this script does not make.

### CI

`.github/workflows/gate0.yml` runs Gate 0, both self-tests, and the privacy gate over the
tracked tree on every push and PR. The self-test is invoked as
`bash evaluation/gates/test_gate0.sh` rather than `./…` on purpose: files pushed through the GitHub
API land as mode 100644, so relying on the executable bit is fragile. If you clone locally and want
`./` to work, run `git update-index --chmod=+x evaluation/gates/test_gate0.sh` once and commit it.
