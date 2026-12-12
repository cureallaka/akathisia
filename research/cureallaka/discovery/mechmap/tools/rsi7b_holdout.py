#!/usr/bin/env python3
"""RSI-7b holdout freeze (HANDOFF-2026-10-14c §5 W3, §6 T1a): the seeded 25% statement-level
split of the store-precision audit's 657 R-SUBTYPE-DROP-marked statements, committed BEFORE any
word-list authoring (the T1a rule: the lists cannot be authored before this commit lands).

W3 discipline implemented here:
- The 657 statement ids are recounted from the pinned audit (tools/rsi7_rules.py audit_marks(),
  which exits unless its recount is exactly 91 NAMED / 56 SUBREGION / 11 SUBSET / 17 OTHER /
  482 FALSE_POSITIVE). The R-SUBTYPE-PAREN statement is not part of the split: it is removed
  unconditionally under both ruling (a) and fallback (c).
- The split is deterministic: ids sorted in code-unit order, then one in-place shuffle by a
  seeded PRNG (python3 random.Random, Mersenne Twister; never the unseeded global); the first
  floor(n * 0.25) shuffled ids are the holdout, the rest the tuning set.
- The seed is fixed to the brief's date (20261014) before any split is seen and is never
  re-rolled; a holdout failure triggers fallback (c), not another split.
- Blindness (brief correction C1): this file carries statement IDS ONLY, never a per-statement
  audit class. List authoring (T1b) reads tuning-set mentions plus general domain knowledge and
  never opens per-statement holdout data. The by-class counts recorded here are aggregate only
  (C1 already records the aggregate word-count exposure).

No model call, no network: runs inside rsi6_rules.rsi5_scope() with rsi4_guard installed
(no URL); the only reads are the pinned audit, rsi7_rules' own recount, and this file on --check.

Usage: py -B tools/rsi7b_holdout.py [--check]. Writes runs/RSI-7b/holdout.json; --check exits 0
when a rebuild is byte-identical.
"""
import collections
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi6_rules as R6  # noqa: E402  (installs rsi4_guard with no URL; rsi5_scope below)
import rsi7_rules as R7  # noqa: E402  (the pinned-audit recount, unchanged)

VERSION = "rsi7b-holdout/v1.0"
RUNS_B = os.path.join(R6.MM, "runs", "RSI-7b")
OUT = os.path.join(RUNS_B, "holdout.json")
SEED = 20261014          # fixed to the brief's date before any split; never re-rolled (W3)
FRACTION = 0.25          # W3: a seeded 25% statement-level split
PRNG = "python3 random.Random (Mersenne Twister); seeded instance, never the unseeded global"
METHOD = ("audit marks recounted by tools/rsi7_rules.py audit_marks() (pinned audit; the recount "
          "must equal 91/56/11/17/482); statement ids sorted in code-unit order; one in-place "
          "shuffle by the seeded PRNG; the first floor(n * 0.25) shuffled ids are the holdout, "
          "the rest the tuning set")


def build():
    marks, _cases, paren, class_labels = R7.audit_marks()
    ids = sorted(marks)
    rng = random.Random(SEED)
    rng.shuffle(ids)
    n = len(ids)
    holdout_n = int(n * FRACTION)          # floor
    holdout, tuning = ids[:holdout_n], ids[holdout_n:]
    by = lambda part: dict(sorted(collections.Counter(marks[s] for s in part).items()))
    return {
        "schema": "mechmap/rsi7b-holdout/v1",
        "rules_version": VERSION,
        "rsi7_rules_version": R7.VERSION,
        "rsi6_rules_version": R6.VERSION,
        "purpose": ("the W3 holdout for the P5-widened refined test (rsi7b-rules/v2.0): lists are "
                    "authored against the tuning set only; the holdout is evaluated once, after "
                    "the lists are frozen and committed"),
        "prng": PRNG,
        "seed": SEED,
        "seed_note": "fixed to the brief's date before any split; never re-rolled (W3)",
        "method": METHOD,
        "holdout_fraction": FRACTION,
        "size_rule": "floor(n * holdout_fraction)",
        "n": n,
        "holdout_size": len(holdout),
        "tuning_size": len(tuning),
        "audit": R7.AUDIT,
        "audit_sha256": R7.AUDIT_SHA256,
        "audit_recount_by_class": by(marks),
        "holdout_by_class": by(holdout),
        "tuning_by_class": by(tuning),
        "class_labels": class_labels,
        "R-SUBTYPE-PAREN": {"statement_ids": sorted(paren),
                            "note": ("not part of the 657-statement split: removed unconditionally "
                                     "under ruling (a) and fallback (c) alike (14c §1)")},
        "blindness": ("statement ids only; no per-statement audit class is recorded here (C1). "
                      "Aggregate class counts of each part are recorded above; the aggregate "
                      "word-count exposure of the full-set inventory is C1's recorded exposure"),
        "command": "py -B tools/rsi7b_holdout.py",
        "rebuild": "rerun with --check; the same pinned audit and seed re-derive the same split",
        "holdout_ids": holdout,
        "tuning_ids": tuning,
    }


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=False, sort_keys=False) + "\n"


def main(check=False):
    with R6.rsi5_scope():
        text = dump(build())
        if check:
            same = os.path.exists(OUT) and open(OUT, encoding="utf-8", newline="").read() == text
            print("rsi7b_holdout --check:", "identical" if same else "DIFFERENT or missing")
            return 0 if same else 1
        os.makedirs(RUNS_B, exist_ok=True)
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        d = json.loads(text)
        print(json.dumps({k: d[k] for k in ("n", "holdout_size", "tuning_size",
                                            "holdout_by_class", "tuning_by_class")}, indent=1))
        return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
