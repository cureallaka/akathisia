#!/usr/bin/env python3
"""RSI-8 holdout freeze (HANDOFF-2026-10-16 §1 R4, §2 T1): the fresh seeded 25% statement-level
split of the store-precision audit's 657 R-SUBTYPE-DROP-marked statements, committed BEFORE any
wordlists-v2 authoring.

Shape and discipline as tools/rsi7b_holdout.py (W3, RSI-7c), with the RSI-8 registrations:
- the seed is 20261016 (fixed to this registration's date before any split, never re-rolled);
- the output is runs/RSI-8/holdout.json and carries statement IDS only (no per-statement class);
- the disclosure supersedes RSI-7c's C1: the RSI-7c residual is public (runs/RSI-7b/fallback.md
  names the 33 failed statements), so total statement-level blindness is no longer achievable;
  what remains blind is the per-statement wording of the ~624 statements the residual does not
  name. The holdout is evaluated once (T3); a failure is recorded for RSI-9, not revised.
- the R-SUBTYPE-PAREN statement is not part of the split (removed under any ruling).

No model call, no network: runs inside rsi6_rules.rsi5_scope(); the only reads are the pinned
audit, rsi7_rules' recount, and this file on --check.

Usage: py -B tools/rsi7c_holdout.py [--check]. Writes runs/RSI-8/holdout.json; --check exits 0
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

VERSION = "rsi7c-holdout/v1.0"
RUNS_8 = os.path.join(R6.MM, "runs", "RSI-8")
OUT = os.path.join(RUNS_8, "holdout.json")
SEED = 20261016
FRACTION = 0.25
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
    holdout_n = int(n * FRACTION)
    holdout, tuning = ids[:holdout_n], ids[holdout_n:]
    by = lambda part: dict(sorted(collections.Counter(marks[s] for s in part).items()))
    return {
        "schema": "mechmap/rsi8-holdout/v1",
        "rules_version": VERSION,
        "rsi7_rules_version": R7.VERSION,
        "rsi6_rules_version": R6.VERSION,
        "purpose": ("the R4 holdout for the RSI-8 registration (wordlists-v2 + the "
                    "hyphen-concatenation spelling rule): the v2 lists are authored against the "
                    "recorded RSI-7c residual plus the tuning set; the holdout is evaluated once"),
        "prng": PRNG,
        "seed": SEED,
        "seed_note": "fixed to this registration's date before any split; never re-rolled (R4)",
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
                                     "under any ruling (RSI-7c §1, RSI-8 §1)")},
        "disclosure": ("statement ids only; no per-statement audit class is recorded here. "
                       "Supersedes RSI-7c's C1: the RSI-7c residual is public "
                       "(runs/RSI-7b/fallback.md names the 33 failed statements), so total "
                       "statement-level blindness is no longer achievable; what remains blind is "
                       "the per-statement wording of the statements the residual does not name "
                       "(624 of 657). The aggregate class counts of each part are recorded above"),
        "command": "py -B tools/rsi7c_holdout.py",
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
            print("rsi7c_holdout --check:", "identical" if same else "DIFFERENT or missing")
            return 0 if same else 1
        os.makedirs(RUNS_8, exist_ok=True)
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        d = json.loads(text)
        print(json.dumps({k: d[k] for k in ("n", "holdout_size", "tuning_size",
                                            "holdout_by_class", "tuning_by_class")}, indent=1))
        return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
