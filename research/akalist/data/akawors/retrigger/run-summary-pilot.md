# akawors re-trigger pilot (pilot) - run summary

**Status: HYPOTHESIS - UNDERPOWERED lane. Episode-level pilot over spec v0 §7.1-7.3. No ranking, no signal language, no verdict. reported_suspicion role throughout.**

Extractor: deterministic-lexer-v0 (no LLM in the write path - the 22.5% model-recall lesson; uncertainty kept as data). The OE grading thread (topics-queue item 0) grades these aggregates later.

## Funnel

| stage | n |
|---|---|
| candidate docs in scope | 144 |
| episode records written (lexicon-resolved agent x candidate) | 141 |
| unresolved-token candidates routed to lexicon_gaps (gate 3) | 4 |
| distinct authors (platform-scoped) | 67 |
| text-source full-text | 37 |
| text-source excerpt-only | 104 |

## Per-agent author-deduped counts (the headline)

| agent token | authors | doc-episodes | worse-than-prior narrated | explicit attribution | healed_context |
|---|---|---|---|---|---|
| glp1-ra | 4 | 4 | 1 | 0 | unspecified:2 healed:1 active:1 |
| kratom-low-dose-pain | 18 | 83 | 6 | 39 | unspecified:54 healed:29 |
| snri | 1 | 1 | 0 | 0 | unspecified:1 |
| hormone-therapy | 12 | 13 | 2 | 3 | unspecified:10 healed:2 active:1 |
| alcohol-as-agent | 34 | 40 | 3 | 12 | unspecified:28 healed:10 active:2 |

## Class distribution (pre-declared lexicon; disputed carried as disputed)

- S-state-displacement: 4 authors / 4 doc-episodes
- S-state-displacement+disputed: 30 authors / 96 doc-episodes
- T-transmitter-handle: 1 authors / 1 doc-episodes
- unassigned+disputed: 34 authors / 40 doc-episodes

## Lexicon gaps (gate 3 - next-pass queue, never ad-hoc categories)

- `stimulant`: 4 candidates; split stimulant-amphetamine / stimulant-methylphenidate before the next pass

## Gates

- **privacy**: pass - every excerpt_ref <=12 words (enforced in the schema gate); no raw ids beyond opaque refs; doc ids resolve only inside cureallaka/thought-experiments
- **schema**: pass - every record validated against data/akawors/episode.schema.json before write; a failure aborts the run
- **lexicon**: pass - tokens resolve only through the declared ALIASES table; unresolved routed to lexicon_gaps, never ad-hoc categories
- **role**: pass - trigger_agent_role === reported_suspicion on every record (schema const)
- **dedup**: pass - headline counts author-deduplicated within platform; doc-episode counts reported alongside
- **threshold**: pass - everything ships UNDERPOWERED (no count approaches 500 bounded / 5,000 pooled)
- **contagion**: pass - GLP-1 candidates carry earliest-narrative dates; label-arrival approximations declared in the run record, not recomputed
- **no_ranking**: pass - counts, contrasts, schema'd episodes only; no composite score, no ranking, no mechanism ranking

## Files

- `episodes-pilot.jsonl` (141 records; excerpts <=12 words)
- `counts-pilot.json` (funnel + per-agent + class distribution + within-person pairs)
- `contrast-pilot.json` (section 7.3: re-trigger-side marginal + AW-P1 status)

## What this pilot does NOT claim

- No causation: every trigger is the author's own attribution (reported_suspicion).
- No incident arm ran (section 7.4), so prediction AW-P1 is UNTESTED, not failed.
- Every count is far below the 500-bounded / 5,000-pooled power bars: UNDERPOWERED.
- Akathisia carries a documented suicidality association; nothing here is treatment guidance.
