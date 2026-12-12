#!/usr/bin/env python3
"""Prep for the full Facebook ox pass (maintainer decision 2026-08-23).

    python pipeline/extract/prep_fb_ox_pass.py

1. Archives run-5 artifacts that the pass would overwrite
   (calibration_privacy_flags.json; packets and sonnet profiles copied for
   completeness) to data/processed/archive_run5_v0.5.0/.
2. Writes data/processed/fb_full_set.json - all 8,257 FB users, largest first.

Read-only toward everything else; safe to re-run.
"""

import json
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROC = REPO / "data" / "processed"
ARCH = PROC / "archive_run5_v0.5.0"


def main():
    ARCH.mkdir(parents=True, exist_ok=True)
    flags = PROC / "calibration_privacy_flags.json"
    if flags.exists():
        shutil.copy2(flags, ARCH / flags.name)
    packets_src = PROC / "review_packets"
    packets_dst = ARCH / "review_packets"
    if packets_src.exists() and not packets_dst.exists():
        shutil.copytree(packets_src, packets_dst)
    prof_dst = ARCH / "profiles_calibration"
    prof_dst.mkdir(exist_ok=True)
    n_prof = 0
    for p in (PROC / "profiles_calibration").glob("*.claude-sonnet-4-6.json"):
        shutil.copy2(p, prof_dst / p.name)
        n_prof += 1
    print("archived run 5: flags + {} packets + {} profiles -> {}".format(
        len(list(packets_dst.glob('*.md'))) if packets_dst.exists() else 0,
        n_prof, ARCH))

    index = json.loads((PROC / "user_index.json").read_text(encoding="utf-8"))
    hashes = [r["user_hash"] for r in index]
    out = PROC / "fb_full_set.json"
    out.write_text(json.dumps({
        "purpose": "full Facebook ox-alpha pass, owner-decided 2026-08-23 "
                   "(CALIBRATION.md); largest users first",
        "candidates": hashes,
    }, indent=1) + "\n", encoding="utf-8")
    print("wrote {} ({} users)".format(out, len(hashes)))


if __name__ == "__main__":
    main()
