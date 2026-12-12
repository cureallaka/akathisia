#!/usr/bin/env python3
"""Prep the ISOLATED v0.5.1 validation environment. Touches nothing in place.

    python pipeline/extract/prep_v051_validation.py

Creates data/processed/validation_v051_fb/ and .../validation_v051_rd/, each a
self-contained --processed dir: user_docs/ (copies), calibration_set.json (the
fixed comparability core PLUS the audit's defect-regression users, extras
documented in the set file), and profiles_calibration/ pre-seeded with the
v0.5.0 baselines under pseudo-model names (<hash>.claude-sonnet-4-6-v050.json
/ <hash>.stealth_ox-alpha-v050.json) so diff_pair.py can produce
cross-VERSION diffs alongside the cross-model ones. The v0.5.0 working set
and its archives are read, never written.
"""

import json
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROC = REPO / "data" / "processed"

# Regression users, from the deep-read audit (OX_WORKING_SET.md tranche 1):
FB_EXTRA = [
    ("<hash>", "regression: causal-chain over-attribution (v0.5.1 fix 1)"),
    ("<hash>", "regression: affirmation-scope + role over-inclusions (fixes 3, 8)"),
    ("<hash>", "regression: reinstatement-positive structure (documented gap; watch only)"),
]
RD_EXTRA = [
    ("<hash>", "regression: status-by-inference (v0.5.1 fix 4)"),
    ("<hash>", "regression: clean case - must stay clean"),
]

CONFIGS = [
    {
        "name": "validation_v051_fb",
        "docs": PROC / "user_docs",
        "set_src": PROC / "calibration_set.json",
        "extras": FB_EXTRA,
        "baselines": [
            (PROC / "archive_run5_v0.5.0" / "profiles_calibration",
             ".claude-sonnet-4-6.json", ".claude-sonnet-4-6-v050.json"),
            (PROC / "profiles_calibration",
             ".stealth_ox-alpha.json", ".stealth_ox-alpha-v050.json"),
        ],
    },
    {
        "name": "validation_v051_rd",
        "docs": PROC / "reddit" / "user_docs",
        "set_src": PROC / "reddit" / "calibration_set.json",
        "extras": RD_EXTRA,
        "baselines": [
            (PROC / "reddit" / "profiles_calibration",
             ".claude-sonnet-4-6.json", ".claude-sonnet-4-6-v050.json"),
            (PROC / "reddit" / "profiles_calibration",
             ".stealth_ox-alpha.json", ".stealth_ox-alpha-v050.json"),
        ],
    },
]


def load_hashes(path):
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload.get("candidates", payload) if isinstance(payload, dict) else payload
    return [r["user_hash"] if isinstance(r, dict) else r for r in rows]


def main():
    for cfg in CONFIGS:
        root = PROC / cfg["name"]
        (root / "user_docs").mkdir(parents=True, exist_ok=True)
        prof = root / "profiles_calibration"
        prof.mkdir(exist_ok=True)

        core = load_hashes(cfg["set_src"])
        extras = [h for h, _ in cfg["extras"] if h not in core]
        users = core + extras

        missing = []
        for h in users:
            src = cfg["docs"] / (h + ".json")
            if src.exists():
                shutil.copy2(src, root / "user_docs" / src.name)
            else:
                missing.append(h)

        (root / "calibration_set.json").write_text(json.dumps({
            "purpose": "v0.5.1 validation (isolated; prep_v051_validation.py). "
                       "Core = the fixed v0.5.0 set for comparability; extras "
                       "are audit regression users.",
            "core_users": core,
            "regression_extras": [
                {"user_hash": h, "why": why} for h, why in cfg["extras"]],
            "candidates": users,
        }, indent=1) + "\n", encoding="utf-8")

        seeded = 0
        for src_dir, old_suffix, new_suffix in cfg["baselines"]:
            for h in users:
                src = src_dir / (h + old_suffix)
                if src.exists():
                    shutil.copy2(src, prof / (h + new_suffix))
                    seeded += 1
        print("{}: {} users ({} core + {} extras), {} baseline profiles "
              "seeded{}".format(
                  cfg["name"], len(users), len(core), len(extras), seeded,
                  ", MISSING DOCS: {}".format(missing) if missing else ""))


if __name__ == "__main__":
    main()
