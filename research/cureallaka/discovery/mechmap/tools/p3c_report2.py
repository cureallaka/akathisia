"""p3c_report.py with its producing-commit inputs restricted to inputs (HANDOFF-2026-10-07b T6; blocking-bug fix, as
P3b's tools/p3b_report2.py).

p3c_report.py (registered in P3C-R3, so never edited) takes `producing_commit` from the last commit touching runs/P3C or
store/r3c. That includes its own outputs, so committing metrics.json and REPORT.md would make its --check STALE. This
module sets p3c_report.INPUTS to the input files only and otherwise runs p3c_report.py's functions unchanged (same
metrics, same generated block).

    py -B discovery/mechmap/tools/p3c_report2.py [--check]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3c_report as pr  # noqa: E402

pr.INPUTS = ["discovery/mechmap/runs/P3C/" + p for p in (
    "selection.json", "extract", "extractor-ledger.json", "readout-candidates.json", "readout-review",
    "readouts-v3-cleared.json", "r3-judging", "r3-twelve", "s-audit", "s-audit.json", "r3-diagnostic",
    "ledger.json")] + ["discovery/mechmap/store/r3c"]
# (metrics.json and REPORT.md are outputs, not inputs: committing them must not make them stale)

if __name__ == "__main__":
    pr.main()
