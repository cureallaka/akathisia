# discovery/mechmap — the Mechanism Map

A literature-only engine for akathisia pathophysiology. **Start with [SPEC.md](SPEC.md)**: it was
adopted 2026-10-04 (maintainer decisions D1–D11).

The engine assembles grounded, quote-anchored, state-aware statements into a multi-level causal
network. It then uses deterministic code to search for mechanisms that explain the published
akathisia facts. Its deliverable is a discriminating experiment (SPEC §7.7), not a ranking.

Status checked 2026-12-05, from the registry, the run records and git. Per-run detail is in
[registry/STATUS.md](registry/STATUS.md), whose closing section "Status on 2026-12-05" covers what
the older rows miss.

- The registered D2-slice approach returned NO_CANDIDATE (P5o, 2026-10-12). It stays parked
  ([registry/owner-park-2026-10-12.json](registry/owner-park-2026-10-12.json)). P6 unsealed the
  comparator, so it is spent as a holdout.
- Method improvement ran under [SPEC.md §17](SPEC.md) and [registry/rsi-v1.json](registry/rsi-v1.json):
  cycles RSI-1 to RSI-11 and A3, and the paid panel runs B1-B3 (registered 2026-10-20/21).
  RSI-7 was not adopted, and RSI-8's store was rejected and replaced by RSI-8b. The latest adopted
  cycle is RSI-11 ([runs/RSI-11/REPORT.md](runs/RSI-11/REPORT.md), tag `rsi-11-final`). Its
  `store/rsi11/` is the base later cycles compose on. Like every RSI store it is an inert candidate:
  no registered engine run has used one (the only registered engine run is P5o; P5x to P5q were
  exploratory, per SPEC's header). None has passed the final-claim review either
  ([program/STATUS.md](../../program/STATUS.md): the 2098 claims prepared from `store/rsi8/` are all NEEDS_REVIEW).
- The milestone M1 would register a run on `store/rsi11/`
  ([registry/owner-milestone-m1-2026-10-27.json](registry/owner-milestone-m1-2026-10-27.json), brief
  [HANDOFF-2026-10-27.md](HANDOFF-2026-10-27.md)). It is **held on maintainer decisions**. Its registration
  row T6 stopped at step 1 because the panel-cap headroom in [runs/M1/headroom.json](runs/M1/headroom.json)
  is below the $73 ceiling. Its registration window (2026-10-27 to 2026-10-31, cutoff 2026-11-01) has
  also passed. No M1 registration exists.
- Before this documentation update, the last commit here was `4c0924f` (2026-10-27). The local remote-tracking
  ref origin/main is at `9c4c296` (RSI-11), and the nine M1 commits after it are not in it (GitHub itself was not
  checked).

The successor [final-claim gate](../../program/README.md) binds new reviews to the
actual resolved meaning and engine reading; old ID-only approvals remain replay inputs.
Run records and decision files take precedence over historical
status paragraphs in the older briefs. No validated replacement mechanism is claimed.

## Layout

| Path | What |
|---|---|
| `SPEC.md` | The specification (v1.17 at its header; amendment history in §17) |
| `HANDOFF-*.md` | One brief per phase or cycle, 2026-10-04 to 2026-10-27, each with its status board and LOG |
| `PILOT-SYNTHESIS-2026-10-08.md`, `A3-DESIGN-s1.md` | The pilot synthesis (EXPLORATORY) and the design for A3's store rebuild |
| `registry/` | Registered parameters: term list, vocabulary, templates, nulls, cutoffs, thresholds, budgets, hosts, licences, bridge table, controls, engagement sources, the C-fact set, the sealed-comparator record. Also the `REGISTRATION-*.json` records, review and MAINTAINER-DECISION files, `targets.json` and `STATUS.md` |
| `engine/` | Deterministic engines: v1 at the top level, then `v2/` to `v8/`, plus the validation layers `val1/` (P5p, P5o) and `val2/` (P5n) |
| `store/` | Tracked statement stores: the P2 store at the top level, then one folder per build (`v2`, `v3`, `r3` to `r3f`, `rsi1`, `rsi2`, `rsi3`, `rsi4`, `rsi6`, `rsi8`, `rsi8b`, `rsi9`, `rsi10`, `rsi11`, `a3`, `r1cov`, `r1cg`) |
| `runs/` | One folder per phase, cycle or panel run: reports, metrics, ledgers and judging records |
| `validation/` | Final-claim review preparation code used with `../../program/` (added 2026-10-16) |
| `tools/` | Deterministic tools (stdlib Python), plus `tools/panel/` (panel drivers in Node and their item builders) |
| `tests/` | Validator fixtures (one real, the rest marked FIXTURE) and `expected_bad.txt` |
| `work/` | Caches and scratch (gitignored) |

## Commands

```bash
py -B discovery/mechmap/tools/validate.py --selftest          # statement validator
py -B discovery/mechmap/tools/firewall.py --selftest          # firewall term matcher
py -B discovery/mechmap/tools/firewall.py route <pmid> ...    # F3: which side a paper belongs to
py -B discovery/mechmap/tools/derive_c.py --anchors discovery/mechmap/registry/c-anchors-v1.jsonl --check   # C-fact set regenerates byte-identically
py -B discovery/mechmap/tools/register.py audit P0           # a registration matches its own commit
py -B discovery/mechmap/tools/seal_comparator.py verify       # the sealed comparator is untouched
py -B discovery/mechmap/tests/make_fixtures.py                # rebuild validator fixtures
```

## Rules that bind every session working here

- **No patient corpus** (SPEC P1).
- **No chat-derived content** (maintainer ruling 2026-09-25): OpenEvidence text is never stored.
- **Do not open the sealed comparator** (`<home>/akathisia/<archive>/SEALED-mechmap-comparator-2026-10-04/`,
  in `<archive>/` until 2026-12-11) or its manifest before the unseal event (SPEC §9).
- **Nothing ranked.** No agent writes a score (constraint 12).
- **Not treatment guidance.**
