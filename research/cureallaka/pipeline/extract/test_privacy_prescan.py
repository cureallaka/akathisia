#!/usr/bin/env python3
"""Self-test for the display-name privacy pre-scan. Stdlib only, no pytest.

    python pipeline/extract/test_privacy_prescan.py

The pre-scan is the first line of defence against a real name reaching a
profile, so both of its failure directions matter, and they pull against each
other:

  MISS   a leaked display name that does not flag - the failure that ships a
         patient's name.
  NOISE  a display name that flags inside an ordinary word - one in FB
         run 3, and on the 2026-08-26 glm pass "Al Ru" four times inside
         "feel like" plus "Ty Green" inside "scattered white-matter injury".
         Harmless once, corrosive as a habit: a scan that cries wolf trains
         the reviewer to wave the next one through.

The scan was tightened from bare substring matching to word boundaries on
2026-08-26. These cases hold both ends: every realistic leak SHAPE still
flags, the measured false positives are reclassified to `substring_only`
rather than deleted, and a clean profile stays silent.

The display names here are placeholders. The public copy of this repository
replaced the names and sentences from that run, so the noise strings below
are written to hide each placeholder name inside longer words the same way.
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from run_calibration import privacy_prescan  # noqa: E402

NAMES = {"u1": {"display_name": "Al Ru"}, "u2": {"display_name": "Ty Green"}}

# A leak flags however it is punctuated. Each of these must appear in `flags`.
LEAKS = {
    "leak_plain": "Al Ru said the akathisia started in March",
    "leak_sentence_start": "Al Ru reported severe pacing",
    "leak_sentence_end": "the account came from Ty Green",
    "leak_possessive": "this mirrors Al Ru's account of the taper",
    "leak_parenthesised": "another member (Al Ru) described the same",
    "leak_comma": "per Al Ru, the dose was halved",
    "leak_quoted": 'she wrote "Al Ru helped me taper"',
}

# Measured false positives - the name hides inside a longer word. These must
# land in `substring_only`, never in `flags`, and never be dropped entirely.
NOISE = {
    "noise_typical_rush": "a typical rush of restlessness after each dose",
    "noise_typical_run": "said the evening was a typical run of pacing",
    "noise_pretty_greenery": "sat in the pretty greenery outside to calm down",
}

CLEAN = {"clean": "the member tapered and improved"}


def check(fails, label, got, want):
    if got == want:
        print("  ok   {}".format(label))
    else:
        print("  FAIL {}: got {!r}, want {!r}".format(label, got, want))
        fails.append(label)


def main():
    fails = []
    profiles = {k: {"notes": v}
                for k, v in list(LEAKS.items()) + list(NOISE.items())
                + list(CLEAN.items())}

    tmp = Path(tempfile.mkdtemp(prefix="prescan_test_"))
    map_path = tmp / "pseudonym_map.json"
    map_path.write_text(json.dumps(NAMES), encoding="utf-8")

    result, error = privacy_prescan(profiles, map_path)
    check(fails, "scan ran", error, None)
    if result is None:
        print("FAILED: scan did not run")
        return 1

    flagged = {f["profile"] for f in result["flags"]}
    subonly = {f["profile"] for f in result.get("substring_only") or []}

    print("== every leak shape still flags ==")
    for name in sorted(LEAKS):
        check(fails, name, name in flagged, True)

    print("== measured false positives are reclassified, not deleted ==")
    for name in sorted(NOISE):
        check(fails, "{} not a flag".format(name), name in flagged, False)
        check(fails, "{} retained for audit".format(name), name in subonly, True)

    print("== a clean profile stays silent in both buckets ==")
    check(fails, "clean", "clean" in flagged or "clean" in subonly, False)

    print("== a missing map is an error, never a silent pass ==")
    result2, error2 = privacy_prescan(profiles, tmp / "does_not_exist.json")
    check(fails, "missing map reports", (result2, error2 is not None),
          (None, True))

    print()
    if fails:
        print("FAILED: {}".format(", ".join(fails)))
        return 1
    print("all privacy pre-scan checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
