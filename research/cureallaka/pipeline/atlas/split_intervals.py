#!/usr/bin/env python3
"""Interval honesty for split-run differences (HYPOTHESIS lane; counts only).

Reads the atlas matrix runs and asks one question per top row: does the
facebook-vs-reddit difference in positive share (of stated) exceed interval
noise? Separation = the two runs' Wilson intervals for
wilson_positive_of_stated do NOT overlap. This is a statistical-stability
statement about the corpus splits, NOT an efficacy ranking and NOT evidence;
a separated row means "read the platforms separately", nothing more.

Output: pipeline/atlas/SPLIT_INTERVALS.json + stdout summary.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ATLAS = REPO / "data" / "processed" / "atlas" / "atlas_v1.json"
OUT = Path(__file__).resolve().parent / "SPLIT_INTERVALS.json"

LANE = ("HYPOTHESIS - split-run interval honesty; counts only; not evidence; "
        "no ranking; no treatment guidance")


def main() -> int:
    atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
    runs = atlas["matrix"]["runs"]
    all_cells = runs["all"]["cells"]
    fb_cells = runs["platform:facebook"]["cells"]
    rd_cells = runs["platform:reddit"]["cells"]
    self_cells = runs["reporter:self"]["cells"]
    car_cells = runs["reporter:caregiver"]["cells"]

    order = atlas["matrix"]["row_order"]
    rows = []
    for key in order:
        a = all_cells.get(key, {}).get("ALL_NAMED") or {}
        f = fb_cells.get(key, {}).get("ALL_NAMED") or {}
        r = rd_cells.get(key, {}).get("ALL_NAMED") or {}
        if not a.get("named_users"):
            continue
        wfs, wfr = f.get("wilson_positive_of_stated"), r.get("wilson_positive_of_stated")
        sep = None
        gap_dir = None
        if wfs and wfr and f.get("stated") and r.get("stated"):
            ps = f["positive"] / f["stated"]
            pr = r["positive"] / r["stated"]
            gap_dir = "fb>rd" if ps > pr else ("rd>fb" if pr > ps else "equal")
            # non-overlap check: one interval entirely above the other
            if wfs[1] < wfr[0]:
                sep = "rd_higher"
            elif wfr[1] < wfs[0]:
                sep = "fb_higher"
            else:
                sep = "overlapping"
        rows.append({
            "key": key,
            "all_named_users": a.get("named_users"),
            "fb_named_users": f.get("named_users"),
            "fb_stated": f.get("stated"),
            "fb_suppressed": f.get("suppressed"),
            "fb_positive_share_of_stated": round(f["positive"] / f["stated"], 4) if f.get("stated") else None,
            "fb_wilson_stated": wfs,
            "rd_named_users": r.get("named_users"),
            "rd_stated": r.get("stated"),
            "rd_suppressed": r.get("suppressed"),
            "rd_positive_share_of_stated": round(r["positive"] / r["stated"], 4) if r.get("stated") else None,
            "rd_wilson_stated": wfr,
            "direction": gap_dir,
            "separation": sep,
        })

    separated = [x for x in rows if x["separation"] in ("fb_higher", "rd_higher")]

    # ---- reporter axis, same honest treatment ----------------------------
    # caregiver cells are thin (342 caregiver profiles corpus-wide); most rows
    # will be too-thin or suppressed - that IS the finding, stated not hidden.
    rep_rows = []
    for key in order:
        s = self_cells.get(key, {}).get("ALL_NAMED") or {}
        c = car_cells.get(key, {}).get("ALL_NAMED") or {}
        if not s.get("named_users"):
            continue
        ws, wc = s.get("wilson_positive_of_stated"), c.get("wilson_positive_of_stated")
        sep = None
        direction = None
        if ws and wc and s.get("stated") and c.get("stated"):
            ps = s["positive"] / s["stated"]
            pc = c["positive"] / c["stated"]
            direction = "self>caregiver" if ps > pc else ("caregiver>self" if pc > ps else "equal")
            if ws[1] < wc[0]:
                sep = "caregiver_higher"
            elif wc[1] < ws[0]:
                sep = "self_higher"
            else:
                sep = "overlapping"
        rep_rows.append({
            "key": key,
            "self_named_users": s.get("named_users"),
            "self_stated": s.get("stated"),
            "self_suppressed": s.get("suppressed"),
            "self_positive_share_of_stated": round(s["positive"] / s["stated"], 4) if s.get("stated") else None,
            "self_wilson_stated": ws,
            "caregiver_named_users": c.get("named_users"),
            "caregiver_stated": c.get("stated"),
            "caregiver_suppressed": c.get("suppressed"),
            "caregiver_positive_share_of_stated": round(c["positive"] / c["stated"], 4) if c.get("stated") else None,
            "caregiver_wilson_stated": wc,
            "direction": direction,
            "separation": sep,
        })
    rep_separated = [x for x in rep_rows if x["separation"] in ("self_higher", "caregiver_higher")]
    report = {
        "schema": "split-intervals/v1",
        "lane": LANE,
        "method": "Wilson intervals for positive-of-stated as published in each run's cells; separation = non-overlap of the two intervals; counts only",
        "rows": rows,
        "reporter_rows": rep_rows,
        "summary": {
            "rows_compared": len(rows),
            "rows_separated": len(separated),
            "rows_overlapping": sum(1 for x in rows if x["separation"] == "overlapping"),
            "rows_too_thin": sum(1 for x in rows if x["separation"] is None),
            "reporter_rows_compared": len(rep_rows),
            "reporter_rows_separated": len(rep_separated),
            "reporter_rows_overlapping": sum(1 for x in rep_rows if x["separation"] == "overlapping"),
            "reporter_rows_too_thin": sum(1 for x in rep_rows if x["separation"] is None),
        },
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"platform: separated {report['summary']['rows_separated']}/{report['summary']['rows_compared']} "
          f"(overlapping {report['summary']['rows_overlapping']}, too-thin {report['summary']['rows_too_thin']})")
    for x in separated[:15]:
        print(f"  {x['separation']:9s} {x['key']}: fb {x['fb_positive_share_of_stated']} "
              f"[{x['fb_wilson_stated'][0]}, {x['fb_wilson_stated'][1]}] vs rd {x['rd_positive_share_of_stated']} "
              f"[{x['rd_wilson_stated'][0]}, {x['rd_wilson_stated'][1]}] (stated {x['fb_stated']}/{x['rd_stated']})")
    print(f"reporter: separated {report['summary']['reporter_rows_separated']}/{report['summary']['reporter_rows_compared']} "
          f"(overlapping {report['summary']['reporter_rows_overlapping']}, too-thin {report['summary']['reporter_rows_too_thin']})")
    for x in rep_separated[:15]:
        print(f"  {x['separation']:16s} {x['key']}: self {x['self_positive_share_of_stated']} "
              f"[{x['self_wilson_stated'][0]}, {x['self_wilson_stated'][1]}] vs caregiver {x['caregiver_positive_share_of_stated']} "
              f"[{x['caregiver_wilson_stated'][0]}, {x['caregiver_wilson_stated'][1]}] (stated {x['self_stated']}/{x['caregiver_stated']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
