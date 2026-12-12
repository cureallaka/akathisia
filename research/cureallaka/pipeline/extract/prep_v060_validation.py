#!/usr/bin/env python3
"""Prep the ISOLATED v0.6.0 validation environment. Touches nothing in place.

    python pipeline/extract/prep_v060_validation.py

data/processed/validation_v060_{fb,rd}/: user_docs copies, validation set =
comparability core + the run-6 finding users, and the CURRENT working-set Ox
profiles seeded as `<hash>.stealth_ox-alpha-v05x.json` baselines so
diff_pair.py measures existing-field stability under the anchor addition.
"""

import json
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROC = REPO / "data" / "processed"

FB_EXTRA = ["<hash>", "<hash>", "<hash>",
            "<hash>", "<hash>"]
RD_EXTRA = ["<hash>", "<hash>", "<hash>"]

CONFIGS = [
    ("validation_v060_fb", PROC / "user_docs", PROC / "calibration_set.json",
     FB_EXTRA, PROC / "profiles_calibration"),
    ("validation_v060_rd", PROC / "reddit" / "user_docs",
     PROC / "reddit" / "calibration_set.json", RD_EXTRA,
     PROC / "reddit" / "profiles_calibration"),
]


def load_hashes(path):
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload.get("candidates", payload) if isinstance(payload, dict) else payload
    return [r["user_hash"] if isinstance(r, dict) else r for r in rows]


def main():
    for name, docs, set_src, extras, baseline_dir in CONFIGS:
        root = PROC / name
        (root / "user_docs").mkdir(parents=True, exist_ok=True)
        prof = root / "profiles_calibration"
        prof.mkdir(exist_ok=True)
        core = load_hashes(set_src)
        users = core + [h for h in extras if h not in core]
        missing = []
        seeded = 0
        for h in users:
            src = docs / (h + ".json")
            if src.exists():
                shutil.copy2(src, root / "user_docs" / src.name)
            else:
                missing.append(h)
            base = baseline_dir / (h + ".stealth_ox-alpha.json")
            if base.exists():
                shutil.copy2(base, prof / (h + ".stealth_ox-alpha-v05x.json"))
                seeded += 1
        (root / "calibration_set.json").write_text(json.dumps({
            "purpose": "v0.6.0 anchor validation (isolated); core + run-6 "
                       "finding users; baselines are the CURRENT working-set "
                       "ox profiles (v0.5.0-era)",
            "core_users": core,
            "candidates": users,
        }, indent=1) + "\n", encoding="utf-8")
        print("{}: {} users, {} baselines seeded{}".format(
            name, len(users), seeded,
            ", MISSING: {}".format(missing) if missing else ""))


if __name__ == "__main__":
    main()
