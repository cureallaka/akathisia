#!/usr/bin/env python3
"""Archive working set v1 (v0.5.0-era profiles + packets) before the v0.6.0
full re-extraction overwrites the dirs in place.

    python pipeline/extract/archive_ws_v1.py

Copies, never moves. Safe to re-run (skips existing archive dirs).
"""

import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROC = REPO / "data" / "processed"
ARCH = PROC / "archive_ws_v1_v050"

JOBS = [
    (PROC / "profiles_calibration", ARCH / "fb" / "profiles_calibration"),
    (PROC / "review_packets", ARCH / "fb" / "review_packets"),
    (PROC / "calibration_privacy_flags.json", ARCH / "fb" / "calibration_privacy_flags.json"),
    (PROC / "reddit" / "profiles_calibration", ARCH / "rd" / "profiles_calibration"),
    (PROC / "reddit" / "review_packets", ARCH / "rd" / "review_packets"),
    (PROC / "reddit" / "calibration_privacy_flags.json", ARCH / "rd" / "calibration_privacy_flags.json"),
]


def main():
    for src, dst in JOBS:
        if not src.exists():
            print("MISSING source:", src)
            continue
        if dst.exists():
            print("exists, skipping:", dst)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst)
            print("copied dir:", src.name, "->", dst,
                  "({} files)".format(sum(1 for _ in dst.rglob("*") if _.is_file())))
        else:
            shutil.copy2(src, dst)
            print("copied file:", src.name)


if __name__ == "__main__":
    main()
