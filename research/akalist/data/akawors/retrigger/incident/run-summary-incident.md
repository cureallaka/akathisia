# akawors incident arm (§7.4) — run summary

**Status: HYPOTHESIS — UNDERPOWERED lane. Incident-trigger COMPARISON ARM for the §7.3 contrast. No ranking, no signal language, no verdict. reported_suspicion role throughout. The arm is a co-occurrence PROXY (A4 ceiling) — it is not a clean control.**

Maintainer authorization: 2026-10-19 ("…" — memo next-action 2 lineage). Extractor: deterministic-lexer-v0 (no LLM; co-occurrence proxy; uncertainty kept as data).

## Funnel

| stage | n |
|---|---|
| sweep evidence lines (total) | 6680 |
| incident-side lines (class a + c) | 5680 |
| agent×line bindings in scope | 8597 |
| episode records written | 7035 |
| unresolved-token bindings routed to lexicon_gaps | 860 |
| treatment-context bindings excluded (recorded, never triggers) | 702 |
| distinct authors (platform-scoped, user_hash) | 1765 |

## Onset-mode distribution (proxy-coded from sweep excerpts; conservative)

- unclassifiable: 5544
- M2: 1383
- M1: 107
- M3: 1

## Per-agent author-deduped counts

| agent token | authors | doc-episodes | onset modes | sweep classes |
|---|---|---|---|---|
| benzodiazepine | 788 | 1966 | unclassifiable:1450 M2:493 M1:23 | a:1107 c:859 |
| metoclopramide | 84 | 124 | unclassifiable:119 M2:5 | a:107 c:17 |
| alcohol-as-agent | 110 | 138 | unclassifiable:121 M2:16 M1:1 | a:107 c:31 |
| ssri | 754 | 1748 | unclassifiable:1394 M2:319 M1:34 M3:1 | a:938 c:810 |
| antipsychotic-sga | 550 | 1202 | unclassifiable:973 M2:212 M1:17 | c:454 a:748 |
| snri | 155 | 362 | M2:92 unclassifiable:264 M1:6 | c:204 a:158 |
| hormone-therapy | 68 | 120 | unclassifiable:106 M1:1 M2:13 | a:100 c:20 |
| prochlorperazine | 66 | 124 | unclassifiable:105 M2:17 M1:2 | a:88 c:36 |
| anticonvulsant-valproate | 301 | 580 | unclassifiable:448 M2:122 M1:10 | a:337 c:243 |
| lithium | 48 | 73 | unclassifiable:52 M2:20 M1:1 | a:42 c:31 |
| antipsychotic-fga | 72 | 87 | unclassifiable:81 M2:5 M1:1 | a:71 c:16 |
| aripiprazole-class-partial-agonist | 143 | 221 | unclassifiable:184 M1:6 M2:31 | a:156 c:65 |
| corticosteroid | 61 | 90 | unclassifiable:80 M2:10 | a:78 c:12 |
| z-drug | 40 | 54 | unclassifiable:44 M2:9 M1:1 | a:42 c:12 |
| kratom-low-dose-pain | 57 | 81 | unclassifiable:67 M2:12 M1:2 | a:68 c:13 |
| stimulant-amphetamine | 38 | 42 | unclassifiable:36 M1:2 M2:4 | a:28 c:14 |
| montelukast | 4 | 4 | unclassifiable:3 M2:1 | a:3 c:1 |
| stimulant-methylphenidate | 10 | 10 | unclassifiable:9 M2:1 | c:2 a:8 |
| phenibut | 3 | 7 | unclassifiable:6 M2:1 | a:6 c:1 |
| finasteride | 2 | 2 | unclassifiable:2 | a:2 |

## Class distribution (pre-declared lexicon; disputed carried as disputed)

- T-transmitter-handle: 1685 authors / 6593 doc-episodes
- unassigned+disputed: 110 authors / 138 doc-episodes
- S-state-displacement+disputed: 123 authors / 201 doc-episodes
- S-state-displacement: 68 authors / 103 doc-episodes

## Lexicon gaps (next-pass queue)

- `antihistamines`: 425 bindings
- `nicotine_vaping`: 161 bindings
- `ondansetron_zofran`: 39 bindings
- `ppis`: 17 bindings
- `stimulant_unspecified`: 50 bindings
- `antibiotics_fq`: 95 bindings
- `statins`: 4 bindings
- `trazodone`: 56 bindings
- `domperidone_motilium`: 6 bindings
- `isotretinoin_accutane`: 1 bindings
- `imipramine_tofranil`: 1 bindings
- `iloperidone_fanapt`: 1 bindings
- `fluphenazine_prolixin`: 1 bindings
- `glp1_semaglutide_tirzepatide`: 3 bindings

## AW-P1 direction read (proxy strength only; DUAL READ)

- Read 1 (all agents): incident marginal is T-heavier than the re-trigger marginal by a wide margin - direction consistent with AW-P1's sensitized-substrate reading, AT PROXY STRENGTH ONLY (A4 ceiling; not a clean control)
  - Incident-side S share: 0.044 (n=304/6897); delta vs pilot: -0.946
- Read 2 (treatment-capable excluded — benzo/z-drug/mirtazapine ambiguity priced): incident marginal is T-heavier than the re-trigger marginal by a wide margin - direction consistent with AW-P1's sensitized-substrate reading, AT PROXY STRENGTH ONLY (A4 ceiling; not a clean control)
  - Incident-side S share: 0.067 (n=304/4557); delta vs pilot: -0.923
- Pilot re-trigger-side S share: 0.99 (n=100/101)
- The pilot's own selection caveat still applies to its marginal; this arm carries the A4 ceiling. If the direction holds in both reads, the treatment-confound defense is priced; if only in Read 1, the direction is likely confound-driven.

## What this arm does NOT claim

- No causation, no direction verdict, no AW-P1 confirmation. Proxy-only.
- Every count is far below the 500/5,000 power bars: UNDERPOWERED.
- The re-trigger register's status is unchanged: `gated-substrate-pending-calibration`.
- Akathisia carries a documented suicidality association; nothing here is treatment guidance.
