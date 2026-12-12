#!/usr/bin/env python3
"""Self-test for the loader's suffix precedence. Stdlib only, no pytest.

    python pipeline/aggregate/test_load_profiles.py

Proves the rule that keeps constraint 7 honest once the working set has more
than one extractor: a user with a profile under two model suffixes is counted
ONCE, and the count goes to the higher-precedence suffix. Working set v2 is
exactly this shape - the users Ox Alpha never reached under prompt v0.6.0 have
a stale ox file AND a fresh glm one on disk - so a regression here inflates
every denominator in the project without erroring.
"""

import collections
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from pipeline.aggregate.load_profiles import load_dir, select_profiles  # noqa: E402

NEW = "z-ai_glm-5.3-flash"
OLD = "stealth_ox-alpha"
PRECEDENCE = (NEW, OLD)


def write(dirpath, user_hash, suffix, **over):
    body = {
        "user_hash": user_hash,
        "platform": "reddit",
        "identity_scope": "durable",
        "reporter_type": "self",
        "interventions_tried": [],
        "exposure_reports": [],
        "dechallenge_events": [],
    }
    body.update(over)
    (dirpath / "{}.{}.json".format(user_hash, suffix)).write_text(
        json.dumps(body), encoding="utf-8")


def check(fails, label, got, want):
    if got == want:
        print("  ok   {}".format(label))
    else:
        print("  FAIL {}: got {!r}, want {!r}".format(label, got, want))
        fails.append(label)


def main():
    root = Path(tempfile.mkdtemp(prefix="load_profiles_test_"))
    fails = []
    try:
        # aaaa: both extractors (the residual shape). bbbb: ox only (the
        # 9,845 users Ox finished). cccc: glm only.
        write(root, "aaaa", OLD, interventions_tried=[
            {"name_normalized": "propranolol", "outcome_class": "worsened"}])
        write(root, "aaaa", NEW, interventions_tried=[
            {"name_normalized": "propranolol", "outcome_class": "resolved"}])
        write(root, "bbbb", OLD)
        write(root, "cccc", NEW)

        counters = collections.Counter()
        rows = select_profiles(root, PRECEDENCE, counters)

        print("== one row per user, never one per file ==")
        check(fails, "rows", len(rows), 3)
        check(fails, "unique users", len({h for h, _, _ in rows}), 3)

        print("== the higher-precedence suffix wins, and says what it beat ==")
        by_user = {h: sfx for h, _, sfx in rows}
        check(fails, "aaaa -> newer extractor", by_user["aaaa"], NEW)
        check(fails, "bbbb -> its only file", by_user["bbbb"], OLD)
        check(fails, "cccc -> its only file", by_user["cccc"], NEW)
        check(fails, "supersession counted",
              counters["superseded_by_precedence.{}".format(OLD)], 1)
        check(fails, "selected.{}".format(NEW), counters["selected." + NEW], 2)
        check(fails, "selected.{}".format(OLD), counters["selected." + OLD], 1)

        print("== load_dir reads the winner's content, not the loser's ==")
        recs = {r["user_hash"]: r for r in load_dir(root, PRECEDENCE)}
        check(fails, "load_dir user count", len(recs), 3)
        check(fails, "aaaa outcome comes from the glm file",
              recs["aaaa"]["interventions"][0]["outcome_class"], "resolved")

        print("== a bare string still means one suffix (back-compat) ==")
        check(fails, "single-suffix rows", len(select_profiles(root, OLD)), 2)

        print("== precedence is the argument order, not a hardcoded winner ==")
        flipped = {h: sfx for h, _, sfx in select_profiles(root, (OLD, NEW))}
        check(fails, "aaaa -> ox when ox is listed first", flipped["aaaa"], OLD)
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print()
    if fails:
        print("FAILED: {}".format(", ".join(fails)))
        return 1
    print("all loader precedence checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
