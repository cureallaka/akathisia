# Mechanism Map RSI-8 — report

Cycle RSI-8 (`../../HANDOFF-2026-10-16.md`): the second registration for the RSI-7c fallback residual.
The targets were met (see `../../runs/RSI-8/validation-c.json`: named 91/91, subset 11/11, OTHER 17/17,
subregion-coverable flags 0, holdout-v2 FN 0 with FP share 0.1000 at the 0.10 gate), so the inert
`../../store/rsi8/` was built: store/rsi6 minus the committed removals, the kept rows byte-carried,
the removed statements quarantined with their rules (P1 remove-never-rewrite). Every number is in the
generated block below (`../../tools/rsi7c_store.py`); this prose types none (rule 8).

**What was done.** The v2 word-list delta (8 terms, `../../registry/p5-wordlists-v2.json`, validated by
the v1 no-subtype rules) and the hyphen-concatenation spelling rule widen the refined test
(`../../tools/rsi7c_rules.py`, rsi7c-rules/v1.0, wrapping rsi7b-rules/v2.0 read-only); the subregion
target is restated per the brief's R3 with its rationale registered before any evaluation; the
holdout-v2 was frozen at `1148734` and evaluated once. No model call, no network, $0.

**What it found.** The widened test flags 146 removals plus the R-SUBTYPE-PAREN statement (147);
the audit's own marks judge every one a false positive or subregion-only loss, so each removal's
verdict is RIGHT_REMOVAL on that basis (`new-pairs.json`). The marker/subset residue that remains
(the W1 maintainer item) is carried in `validation-c.json` and `../../runs/RSI-7b/fallback.md` note 2.

**What is left.** The maintainer adopts or rejects `store/rsi8` (inert until then, P3); the W1 amendment
question (phenotype-redundant markers) and the label-source repair stay maintainer items; the next
mechmap registration (RSI-9) is open-ended - the remaining flags are the marker question, not a
word-class question.

<!-- BEGIN GENERATED (tools/rsi7c_store.py) -->

Inputs (sha256, first 16): `runs/RSI-8/removals-t2.json` df16ecb50926bd1c; `runs/RSI-8/validation-c.json` dca518b8a04bc4e0; `store/rsi6/statements-b.jsonl` 91c180eeb3aac5a4. `py -B discovery/mechmap/tools/rsi7c_store.py build --check` rebuilds the store, metrics and new-pairs; `--report --check` rebuilds this block. Rules rsi7c-rules/v1.0.

- store/rsi8: 2098 statements (store/rsi6 2245, removed 147; by rule {"R-SUBTYPE-DROP-v3": 146, "R-SUBTYPE-PAREN": 1}; by origin {"BASE": 140, "RSI1_CANDIDATE": 6, "RSI4_CANDIDATE": 1}); inert (P3); adoption is a maintainer decision.
- M3: explained 147/147, unexplained 0. M6: components 4 -> 4, largest 363 -> 357, splits 0; both-ends-known 1.0 -> 1.0.
- new-pairs: 147 verdicts, {"RIGHT_REMOVAL": 147} - each derived from the audit's own mark, not from this round's test.

<!-- END GENERATED -->
