#!/usr/bin/env python3
"""atlas_checks - one-command digest of the atlas analysis suite (HYPOTHESIS lane).

Default mode: runs, in order, the features self-test, conservation fixture,
bias probes, split intervals, row robustness - then prints a compact digest.
In default mode the staleness warnings are informational only, because the
run itself just refreshed the artifacts.

--digest-only mode: skips regeneration and prints the digest against
whatever is on disk - here the staleness warnings are real (artifact older
than the atlas it was derived from). Use after a derive to see whether the
analysis suite needs a re-run.

Exit 0 iff nothing failed (or nothing is stale in --digest-only with tests
skipped). Counts only; not evidence; no ranking.

Usage:  py -B pipeline/atlas/atlas_checks.py [--digest-only]
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ATLAS = REPO / "data" / "processed" / "atlas" / "atlas_v1.json"

SCRIPTS = [
    "test_features.py",
    "test_bias_probes.py",
    "bias_probes.py",
    "split_intervals.py",
    "row_robustness.py",
]

DIGEST_ONLY = "--digest-only" in sys.argv[1:]

failures = []
stale = []
print(f"== atlas_checks @ {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} =="
      + ("  (--digest-only: no regeneration, staleness is real)" if DIGEST_ONLY else ""))
atlas_mtime = ATLAS.stat().st_mtime if ATLAS.exists() else 0
if atlas_mtime > time.time() + 5:
    print("WARN: atlas mtime is in the FUTURE (touch artifact or clock skew) - "
          "staleness checks are unreliable until the atlas is rewritten")

if not DIGEST_ONLY:
    for s in SCRIPTS:
        p = HERE / s
        r = subprocess.run([sys.executable, "-B", str(p)], capture_output=True, text=True)
        tail = (r.stdout or "").strip().splitlines()
        last = tail[-1] if tail else (r.stderr or "").strip().splitlines()[-1:] or ["(no output)"]
        status = "ok " if r.returncode == 0 else "FAIL"
        if r.returncode != 0:
            failures.append(s)
        print(f"[{status}] {s}  |  {last if isinstance(last, str) else last[0]}")
else:
    print("(skipping regeneration; testing artifacts as they sit on disk)")

# ---- digest ---------------------------------------------------------------
try:
    atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
    meta = atlas.get("meta", {})
    print(f"\natlas: {meta.get('atlas_version')} generated {meta.get('generated_at_utc')} "
          f"params {meta.get('params_hash')} bootstrap={atlas.get('descriptors', {}).get('bootstrap_reps')} "
          f"matrix_runs={len(atlas.get('matrix', {}).get('runs', {}))}")

    bp = HERE / "BIAS_PROBES.json"
    if bp.exists():
        fnd = {f["id"]: f["status"] for f in json.loads(bp.read_text(encoding="utf-8"))["findings"]}
        print(f"conservation: P1={fnd.get('P1-four-class-conservation')} P2={fnd.get('P2-dechallenge-conservation')}")
        if bp.stat().st_mtime < atlas_mtime:
            print("  WARN: BIAS_PROBES.json older than atlas")
            stale.append("BIAS_PROBES.json")
    else:
        print("  WARN: BIAS_PROBES.json missing")
        stale.append("BIAS_PROBES.json")

    si = HERE / "SPLIT_INTERVALS.json"
    if si.exists():
        s = json.loads(si.read_text(encoding="utf-8"))["summary"]
        print(f"platform separation: {s['rows_separated']}/{s['rows_compared']} rows "
              f"(overlapping {s['rows_overlapping']}, too-thin {s['rows_too_thin']})")
        rs = s.get("reporter_rows_separated")
        if rs is not None:
            print(f"reporter separation: {rs}/{s.get('reporter_rows_compared')} rows "
                  f"(overlapping {s.get('reporter_rows_overlapping')}, too-thin {s.get('reporter_rows_too_thin')})")
        if si.stat().st_mtime < atlas_mtime:
            print("  WARN: SPLIT_INTERVALS.json older than atlas")
            stale.append("SPLIT_INTERVALS.json")
    else:
        print("  WARN: SPLIT_INTERVALS.json missing")
        stale.append("SPLIT_INTERVALS.json")

    rr = HERE / "ROW_ROBUSTNESS.json"
    if rr.exists():
        a = json.loads(rr.read_text(encoding="utf-8")).get("part_a_separated_rows", [])
        states = ", ".join(f"{r['key']}: {r['unconfounded'].get('separation') or 'cross_runs_missing'}" for r in a)
        print(f"separated-row survival (unconfounded): {states}")
        if rr.stat().st_mtime < atlas_mtime:
            print("  WARN: ROW_ROBUSTNESS.json older than atlas")
            stale.append("ROW_ROBUSTNESS.json")
    else:
        print("  WARN: ROW_ROBUSTNESS.json missing")
        stale.append("ROW_ROBUSTNESS.json")
except Exception as exc:  # noqa: BLE001
    print(f"digest error: {exc}")
    failures.append("digest")

print(f"\n== {'FAIL: ' + ', '.join(failures) if failures else 'all checks ok'} ==")
if DIGEST_ONLY and stale:
    print(f"STALE: {', '.join(stale)} -> re-run atlas_checks without --digest-only (or the individual scripts)")
    sys.exit(2)
sys.exit(1 if failures else 0)
