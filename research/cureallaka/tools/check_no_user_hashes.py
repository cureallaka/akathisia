#!/usr/bin/env python3
"""Fail if any real user hash appears in any file under the given paths.

    py -B tools/check_no_user_hashes.py exports pipeline/oracle

Loads the working set's user hashes in memory (features.build_rows()) and
checks every file under each path against that exact set - never a pattern
guess. Every run of hex characters at least as long as a hash is split into
all its hash-length windows, so a hash embedded inside a longer hex string
is still found. Prints counts and file names only, never a hash. Exit 1 if
any is found.
"""

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.atlas.features import build_rows  # noqa: E402


def files_under(paths):
    for p in paths:
        p = Path(p)
        if p.is_file():
            yield p
        elif p.is_dir():
            yield from sorted(f for f in p.rglob("*") if f.is_file())
        else:
            raise SystemExit(f"no such path: {p}")


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    hashes = {r["user_hash"].lower() for r in build_rows() if r.get("user_hash")}
    lengths = sorted({len(h) for h in hashes})
    run_re = re.compile(rb"[0-9a-fA-F]{%d,}" % min(lengths))
    found_hashes, hit_files, n_files = set(), [], 0
    for f in files_under(argv):
        n_files += 1
        hits = set()
        for m in run_re.finditer(f.read_bytes()):
            run = m.group().decode("ascii").lower()
            for L in lengths:
                for i in range(len(run) - L + 1):
                    if run[i:i + L] in hashes:
                        hits.add(run[i:i + L])
        if hits:
            found_hashes |= hits
            hit_files.append(f"{f} ({len(hits)})")
    print(f"checked {n_files} files; {len(found_hashes)} of {len(hashes)} user hashes found")
    for name in hit_files:
        print("  in:", name)
    return 1 if found_hashes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
