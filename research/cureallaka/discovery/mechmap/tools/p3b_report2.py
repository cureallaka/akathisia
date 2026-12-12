"""p3b_report.py with its producing-commit inputs restricted to inputs (HANDOFF-2026-10-06d T6; blocking-bug fix).

p3b_report.py (registered in P3B-SEAT and P3B-R3, so never edited) takes `producing_commit` from the last commit
touching runs/P3B or store/r3b. That includes its own outputs, so committing metrics.json and REPORT.md would make its
--check STALE. p3a_report.py lists its inputs instead; this module sets p3b_report.INPUTS the same way and otherwise
runs p3b_report.py's functions unchanged (same metrics, same generated block).

    py -B discovery/mechmap/tools/p3b_report2.py [--check]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3b_report as pr  # noqa: E402

pr.INPUTS = ["discovery/mechmap/runs/P3B/" + p for p in (
    "tables-check.json", "readout-candidates.json", "seat-items.jsonl", "seat-gate.json", "seat-gate", "readout-review",
    "readouts-v2-cleared.json", "r3-judging", "r3-s28", "r3-diagnostic", "ledger.json")] + ["discovery/mechmap/store/r3b"]
# (metrics.json and REPORT.md are outputs, not inputs: committing them must not make them stale)

if __name__ == "__main__":
    pr.main()
