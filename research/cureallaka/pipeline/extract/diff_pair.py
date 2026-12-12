#!/usr/bin/env python3
"""Diff any two model arms' profiles over one calibration set. Diagnostic only.

    python pipeline/extract/diff_pair.py --processed data/processed/reddit \
        claude-sonnet-4-6 stealth/ox-alpha

The runner's built-in diff only runs batch-vs-frontier; this reuses the same
matching and rendering for an arbitrary pair (first model fills the "batch"
column, second the "frontier" column - labels, not roles). It gates nothing
(CALIBRATION.md: inter-model agreement is retired as a gate).
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from run_calibration import diff_user, load_calibration_set, render_diff  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("model_a")
    ap.add_argument("model_b")
    ap.add_argument("--processed", default="data/processed")
    ap.add_argument("--set", dest="set_path", default=None)
    args = ap.parse_args()

    processed = Path(args.processed)
    set_path = Path(args.set_path) if args.set_path else processed / "calibration_set.json"
    prof_dir = processed / "profiles_calibration"

    per_user = {}
    missing = []
    for user_hash in load_calibration_set(set_path):
        pair = []
        for model in (args.model_a, args.model_b):
            path = prof_dir / "{}.{}.json".format(
                user_hash, model.replace("/", "_"))
            pair.append(
                json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
            )
        if all(pair):
            per_user[user_hash] = diff_user(pair[0], pair[1])
        else:
            missing.append(user_hash)

    if not per_user:
        raise SystemExit("no user has both profiles under {}".format(prof_dir))

    body = render_diff(per_user, args.model_a, args.model_b)
    note = (
        "<!-- diff_pair.py: 'batch' column = {}, 'frontier' column = {} - "
        "column labels only, neither arm is a reference. Diagnostic; gates "
        "nothing. -->\n".format(args.model_a, args.model_b)
    )
    safe_b = args.model_b.replace("/", "_")
    out = processed / "calibration_diff.{}.vs.{}.md".format(
        args.model_a.replace("/", "_"), safe_b)
    out.write_text(note + body, encoding="utf-8")
    print("wrote {} ({} users{})".format(
        out, len(per_user),
        ", {} missing a profile".format(len(missing)) if missing else ""))


if __name__ == "__main__":
    main()
