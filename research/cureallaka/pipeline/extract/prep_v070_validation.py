#!/usr/bin/env python3
"""Prep the ISOLATED v0.7.0 validation environment. Touches nothing in place.

    python pipeline/extract/prep_v070_validation.py

data/processed/validation_v070_rd/: user_docs copies and the 12-user Reddit
comparability core of the 2026-08-26 extractor swap (V0.7-PLAN.md §4 step 3),
with that swap's z-ai/glm-5.3-flash prompt-v0.6.0 profiles seeded as
`<hash>.z-ai_glm-5.3-flash-v060.json` baselines. The v0.7.0 arm then runs the
SAME model on the same pinned route (seed 0, temperature 0), so
`diff_pair.py z-ai/glm-5.3-flash z-ai/glm-5.3-flash-v060` isolates the prompt
change - the version-diff bar - rather than a model difference.
"""

import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROC = REPO / "data" / "processed"
SRC = PROC / "validation_v060_rd"
DST = PROC / "validation_v070_rd"
BASE_SUFFIX = "z-ai_glm-5.3-flash"
SEED_SUFFIX = "z-ai_glm-5.3-flash-v060"


def prep_rerun():
    """--rerun: a second v0.7.0 draw on the same users, for the noise floor.

    validation_v070_rd_rerun/ gets the same docs and set, the v0.6.0 baselines,
    and the first v0.7.0 draw seeded as `-v070run1`. Re-running the v0.7.0 arm
    there makes `validate_v070.py --base-suffix z-ai_glm-5.3-flash-v070run1`
    measure same-prompt, same-seed run-to-run variation - the floor any
    version-diff disagreement has to clear before it counts as the prompt's.
    """
    dst = PROC / "validation_v070_rd_rerun"
    users = json.loads((DST / "calibration_set.json").read_text(encoding="utf-8"))["candidates"]
    (dst / "user_docs").mkdir(parents=True, exist_ok=True)
    prof = dst / "profiles_calibration"
    prof.mkdir(exist_ok=True)
    for h in users:
        shutil.copy2(DST / "user_docs" / (h + ".json"), dst / "user_docs" / (h + ".json"))
        for src_suffix, dst_suffix in ((SEED_SUFFIX, SEED_SUFFIX), (BASE_SUFFIX, "z-ai_glm-5.3-flash-v070run1")):
            src = DST / "profiles_calibration" / "{}.{}.json".format(h, src_suffix)
            if not src.exists():
                raise SystemExit("run the first v0.7.0 draw before --rerun")
            shutil.copy2(src, prof / "{}.{}.json".format(h, dst_suffix))
    shutil.copy2(DST / "calibration_set.json", dst / "calibration_set.json")
    print("validation_v070_rd_rerun: {} users; v0.6.0 and v0.7.0 run-1 profiles seeded".format(len(users)))


def main():
    if "--rerun" in sys.argv[1:]:
        return prep_rerun()
    src_set = json.loads((SRC / "calibration_set.json").read_text(encoding="utf-8"))
    users = src_set["candidates"]
    (DST / "user_docs").mkdir(parents=True, exist_ok=True)
    prof = DST / "profiles_calibration"
    prof.mkdir(exist_ok=True)
    missing, seeded = [], 0
    for h in users:
        doc = SRC / "user_docs" / (h + ".json")
        base = SRC / "profiles_calibration" / "{}.{}.json".format(h, BASE_SUFFIX)
        if not (doc.exists() and base.exists()):
            missing.append(h)
            continue
        shutil.copy2(doc, DST / "user_docs" / doc.name)
        target = prof / "{}.{}.json".format(h, SEED_SUFFIX)
        if not target.exists():
            shutil.copy2(base, target)
            seeded += 1
    (DST / "calibration_set.json").write_text(json.dumps({
        "purpose": "v0.7.0 validation (isolated; V0.7-PLAN.md §4 step 3): the "
                   "12-user Reddit comparability core of the 2026-08-26 extractor "
                   "swap; baselines are that swap's glm-5.3-flash v0.6.0 profiles",
        "core_users": src_set.get("core_users", []),
        "candidates": users,
    }, indent=1) + "\n", encoding="utf-8")
    if missing:
        raise SystemExit("{} user(s) lack a doc or a v0.6.0 glm baseline".format(len(missing)))
    print("validation_v070_rd: {} users, {} baselines seeded".format(len(users), seeded))


if __name__ == "__main__":
    main()
