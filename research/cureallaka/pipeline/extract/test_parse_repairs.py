#!/usr/bin/env python3
"""Self-test for the runner's two sanctioned mechanical repairs. No pytest.

    python pipeline/extract/test_parse_repairs.py

The runner contract (profile_prompt.md, and the module docstring in
run_calibration.py) lets the runner repair the SHAPE of a response and nothing
else: strip a markdown fence, and - since 2026-08-26 - drop a comma sitting
immediately before a closing brace or bracket. Both are recorded per call.

The comma repair is the one that needs guarding. It walks raw text looking for
commas, and `notes` prose in this corpus is full of them; a repair that is not
string-literal aware would quietly corrupt a patient narrative rather than
fail loudly, which is the worst outcome available here. These cases pin that
down, plus the rule that an already-valid response is never rewritten.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from run_calibration import (  # noqa: E402
    parse_profile, strip_fences, strip_trailing_commas)

QUOTE = chr(34)
BACKSLASH = chr(92)

# (source, expected text, expected commas removed)
COMMA_CASES = [
    ("{QQaQQ: 1,}", "{QQaQQ: 1}", 1),
    ("{QQaQQ: [1, 2,], QQbQQ: 3,}", "{QQaQQ: [1, 2], QQbQQ: 3}", 2),
    # commas that live inside strings are content, never syntax
    ("{QQnQQ: QQone, two, threeQQ}", "{QQnQQ: QQone, two, threeQQ}", 0),
    ("{QQnQQ: QQtrailing comma inside,QQ}", "{QQnQQ: QQtrailing comma inside,QQ}", 0),
    ("{QQnQQ: QQa brace inside, }QQ}", "{QQnQQ: QQa brace inside, }QQ}", 0),
    # an escaped quote must not end the string early
    ("{QQnQQ: QQhe said BBQQhi,BBQQ then, }QQ}",
     "{QQnQQ: QQhe said BBQQhi,BBQQ then, }QQ}", 0),
    # separators between real elements stay
    ("{QQaQQ: 1, QQbQQ: 2}", "{QQaQQ: 1, QQbQQ: 2}", 0),
    ("{QQaQQ: 1}", "{QQaQQ: 1}", 0),
]


def unescape(text):
    return text.replace("BB", BACKSLASH).replace("QQ", QUOTE)


def check(fails, label, got, want):
    if got == want:
        print("  ok   {}".format(label))
    else:
        print("  FAIL {}: got {!r}, want {!r}".format(label, got, want))
        fails.append(label)


def main():
    fails = []

    print("== trailing-comma repair touches syntax, never content ==")
    for raw, want, want_n in COMMA_CASES:
        raw, want = unescape(raw), unescape(want)
        got, n = strip_trailing_commas(raw)
        check(fails, "{!r}".format(raw), (got, n), (want, want_n))

    # real whitespace between the comma and the closer, the shape the model
    # actually emits (BB-escapes above are literal characters, not newlines)
    nl = chr(10)
    # only the comma goes - the whitespace is left exactly as emitted, so the
    # repair can never be mistaken for a reformat
    got, n = strip_trailing_commas(unescape("{QQaQQ: 1,") + nl + "  " + nl + "}")
    check(fails, "comma, newline, spaces, closer", (got, n),
          (unescape("{QQaQQ: 1") + nl + "  " + nl + "}", 1))
    check(fails, "and the result parses", json.loads(got), {"a": 1})
    got, n = strip_trailing_commas(unescape("{QQnQQ: QQline one,") + nl +
                                   unescape("line two,QQ}"))
    check(fails, "a newline INSIDE a string is still string", n, 0)

    print("== parse_profile applies the repairs in the right order ==")
    profile, fenced, commas = parse_profile(unescape("{QQaQQ: 1}"))
    check(fails, "valid JSON is never rewritten", (profile, commas), ({"a": 1}, 0))

    profile, fenced, commas = parse_profile(unescape("{QQaQQ: 1,}"))
    check(fails, "trailing comma recovered", (profile, commas), ({"a": 1}, 1))

    fenced_src = "```json" + chr(10) + unescape("{QQaQQ: 1,}") + chr(10) + "```"
    profile, fenced, commas = parse_profile(fenced_src)
    check(fails, "fence then comma, both recorded",
          (profile, fenced, commas), ({"a": 1}, True, 1))

    profile, fenced, commas = parse_profile("not json at all")
    check(fails, "garbage still fails", profile, None)

    profile, fenced, commas = parse_profile(unescape("[QQa list is not a profileQQ]"))
    check(fails, "a non-object still fails", profile, None)

    # the real defect, verbatim in shape: a complete profile closed with a
    # comma after the final notes value (2 of 1,469 on the glm Reddit pass)
    real = unescape(
        "{QQuser_hashQQ: QQdeadbeefQQ, QQnotesQQ: "
        "QQTapered, then stopped, and it faded.QQ,}")
    profile, fenced, commas = parse_profile(real)
    check(fails, "the measured defect recovers",
          (profile or {}).get("notes"), "Tapered, then stopped, and it faded.")
    check(fails, "and cost exactly one comma", commas, 1)

    print("== fence strip still works on its own ==")
    got, stripped = strip_fences("```" + chr(10) + "{}" + chr(10) + "```")
    check(fails, "bare fence", (got, stripped), ("{}", True))
    got, stripped = strip_fences("{}")
    check(fails, "unfenced left alone", (got, stripped), ("{}", False))

    print()
    if fails:
        print("FAILED: {}".format(", ".join(fails)))
        return 1
    print("all parse-repair checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
