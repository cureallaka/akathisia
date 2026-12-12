# Mechanism Map RSI-7b — report

Cycle RSI-7b (`../../HANDOFF-2026-10-14c.md`, resuming the T1 blocked at `a23ca0d` under the maintainer's 2026-10-14
delegation): P5 widened by registered closed-class word lists, validated against a frozen holdout. Every number is in
the generated block below (`../../tools/rsi7b_report.py`); this prose and the card type none (rule 8).

**What was done.** The word lists (`../../registry/p5-wordlists-v1.json`, written only by `../../tools/rsi7b_wordlists.py`
and sha256-pinned) widen the refined test: `../../tools/rsi7b_rules.py` (`rsi7b-rules/v2.0`) filters rsi7 v1.0's survivor
list through the lists and adds the conjunction rule and the two floated readings (the row's context fields; a hyphen
compound of two region words surviving as one token). The holdout (`runs/RSI-7b/holdout.json`, frozen at `47c968f`
before any list authoring, statement ids only) was evaluated once. No model call, no network, $0.

**What it found.** Every full-set catch target is met - named 91/91 (the hyphen reading catches the 14b named miss),
subset 11/11, OTHER 17/17 - and the holdout misses no true positive (FN 0). The holdout's false-positive share is above
the 0.10 gate and two subregion-only statements remain flagged, so the W4 targets are unmet and the round lands in the
brief's fallback (c): `runs/RSI-7b/removals-t1.json` contains the R-SUBTYPE-PAREN statement only, T2 was not started,
and the residual is recorded for the next registration in `runs/RSI-7b/fallback.md`.

**What is left.** The unresolved classes are named in `fallback.md` with counts and reasons: the marker/subset words the
no-subtype rule (W1) forbids listing, the holdout fragments the lists could not see (C1), the conjunction limit of brief
correction C2, and the label-source gap behind the tissue words. Adopting the PAREN quarantine and designing the next
registration are maintainer items; `registry/targets.json` gains no WORDLIST_WIDENING row (the yields step belongs to a met
round).

## API card (for a later cycle: the widened refined test)

Tools in `../../tools/`: `RB` = `rsi7b_rules`, `W` = `rsi7b_wordlists`, `T` = `rsi7b_selftest`, this report's generator.
`W` writes the registered lists and validates them (no subtype names: no registered cell-name form or token, no
Schwartz-Hearst cell match that no region name shares; the acronym class must match a registered region name). `RB` loads
the lists pinned by sha256; `RB.content_words_v3(mention, ids, region, qualifier, ctx_cell)` is the per-mention test
(v1.0's foldings read-only, then the lists, the conjunction rule, the context-field reading, the hyphen reading);
`RB.run3()` scans store/rsi6; `RB.validate()` judges the audit marks and writes `validation-b.json`; `RB.removals()`
writes the W5 removal list (PAREN only under fallback). `T` covers each list class, a subregion-only case not flagged
(D-038), named subtypes flagged, the conjunction rule both ways, the firewall including the wordlists file, and store
digests. The refined test stays inert: no engine loads anything it flags, and a statement it flags is quarantined only
by an adopted store build (none this cycle).

<!-- BEGIN GENERATED (tools/rsi7b_report.py) -->

Inputs (sha256 of LF bytes, first 16): `registry/p5-wordlists-v1.json` b2e9ca0835ba33da; `runs/RSI-7b/holdout.json` 7bdde8763965619b; `runs/RSI-7b/validation-b.json` fc17f18e5638f1d7; `runs/RSI-7b/removals-t1.json` efbee0ea64825024; `store/rsi6/statements-b.jsonl` 91c180eeb3aac5a4. `py -B discovery/mechmap/tools/rsi7b_rules.py --check` rebuilds validation-b.json and removals-t1.json; `py -B discovery/mechmap/tools/rsi7b_report.py --check` rebuilds this block and fallback.md. Rules rsi7b-rules/v2.0, wordlists rsi7b-wordlists/v1.0, holdout seed 20261014.

**W4 targets** (full set: named 91/91, subset 11/11, OTHER 17/17, subregion-only flags = 0; holdout: FP share <= 0.10 and FN = 0):

| Set | flagged | TP | FP | FP share | named | subset | OTHER | subregion flags | FN |
|---|---|---|---|---|---|---|---|---|---|
| full | 152 | 119 | 33 | 0.2171 | 91/91 | 11/11 | 17/17 | 1 | 0 |
| holdout | 45 | 34 | 11 | 0.2444 | - | - | - | - | 0 |

- W4 met: **no** -> the round lands in the brief's fallback (c): removals-t1.json carries 1 statement(s) (R-SUBTYPE-PAREN 1); nothing else is removed this cycle and T2 was not started.
- R-SUBTYPE-PAREN: 1 statement(s), same as the audit's case: true.
- flagged outside RSI-6's refusals: 0; rows without end names: {"RSI6_ADMISSION": 18}; store rows 2245.
- the 14b named miss S-6dcc20f456d5670f: caught (the hyphen-compound reading).

**Residual** (33 kept-class statements still flagged, 22 tuning / 11 holdout), by class:

| Class | Statements | Tuning | Holdout | Surviving words (top) |
|---|---|---|---|---|
| marker or subset word | 19 | 17 | 2 | gabaergic x4, receptor x4, expressing x3, dopamine x2, da x2, or x2 |
| abbreviation | 7 | 2 | 5 | 5 x2, ht x2, ppn x1, and x1, direct x1, indirect x1 |
| preparation | 2 | 0 | 2 | co x2, cultured x2 |
| adjective form | 1 | 1 | 0 | mesencephalic x1 |
| function or marker phrasing | 1 | 0 | 1 | most x1 |
| spelling | 1 | 1 | 0 | 3 x1 |
| subregion | 1 | 0 | 1 | d2r x1 |
| the label is narrower than the mention; no subtype in the mention | 1 | 1 | 0 | projection x1 |

Subregion-only statements still flagged (the W4 subregion=0 residual):

- S-5161139eaf5ff2fe (holdout): surviving words ['d2r']; audit reasons ['pathway synonym of the label', 'subregion'].

Marker/subset statements (no list may name them, W1): 19; their words: and, chis, d1, d2, d2r, da, dopamine, enkephalin, expressing, gaba, gabaergic, imsns, interneurons, or, receptor, tans.

<!-- END GENERATED -->
