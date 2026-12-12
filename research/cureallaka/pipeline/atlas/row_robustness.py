#!/usr/bin/env python3
"""Row-level robustness probes over the atlas matrix (HYPOTHESIS lane; counts only).

Part A - separated-rows survival: the two rows whose platform (facebook vs
reddit) positive-of-stated Wilson intervals did NOT overlap in the `all` run
(split_intervals.py) are re-checked inside the `unconfounded` run. If the
separation dies there, it was dechallenge confounding, not platform.

Part B - denominator robustness per top row: the positive share depends on how
`indeterminate` is treated (it absorbs outcome_class `not_stated`, per the
four-class collapse). Published views per row: positive/named (worst case:
indeterminate counted as not-positive), positive/stated (base), and the
Dirichlet posterior mean with credible interval. A wide span means the row's
share is interpretation-fragile.

Output: pipeline/atlas/ROW_ROBUSTNESS.json + stdout. Counts only; no ranking;
not evidence; no treatment guidance.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ATLAS = REPO / "data" / "processed" / "atlas" / "atlas_v1.json"
OUT = Path(__file__).resolve().parent / "ROW_ROBUSTNESS.json"

LANE = ("HYPOTHESIS - row robustness probes; counts only; not evidence; "
        "no ranking; no treatment guidance")


def share(pos, den):
    return round(pos / den, 4) if den else None


def sep_status(wf, wr):
    if not wf or not wr:
        return None
    if wf[1] < wr[0]:
        return "rd_higher"
    if wr[1] < wf[0]:
        return "fb_higher"
    return "overlapping"


def main() -> int:
    atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
    runs = atlas["matrix"]["runs"]
    rows = []

    # ---- Part A: do the separated rows survive deconfounding? -------------
    # Uses the platform:facebook:unconfounded / platform:reddit:unconfounded
    # cross runs. If the atlas predates them, records "cross_runs_missing"
    # instead of pretending to answer.
    a_rows = []
    si = json.loads((Path(__file__).resolve().parent / "SPLIT_INTERVALS.json").read_text(encoding="utf-8"))
    separated_keys = [r["key"] for r in si["rows"] if r["separation"] in ("fb_higher", "rd_higher")]
    fbu = runs.get("platform:facebook:unconfounded", {}).get("cells", {})
    rdu = runs.get("platform:reddit:unconfounded", {}).get("cells", {})
    for key in separated_keys:
        rec = {"key": key}
        for run, fb_cells_run, rd_cells_run in (
            ("all", runs["platform:facebook"]["cells"], runs["platform:reddit"]["cells"]),
            ("unconfounded", fbu, rdu),
        ):
            f = fb_cells_run.get(key, {}).get("ALL_NAMED") or {}
            r = rd_cells_run.get(key, {}).get("ALL_NAMED") or {}
            wf = f.get("wilson_positive_of_stated")
            wr = r.get("wilson_positive_of_stated")
            rec[run] = {
                "fb_stated": f.get("stated"), "rd_stated": r.get("stated"),
                "fb_share": share(f.get("positive", 0), f.get("stated", 0)),
                "rd_share": share(r.get("positive", 0), r.get("stated", 0)),
                "fb_wilson": wf, "rd_wilson": wr,
                "separation": sep_status(wf, wr),
                "confounded_reports_all_run": (runs["all"]["cells"].get(key, {}).get("ALL_NAMED") or {}).get("confounded_reports"),
            }
        a_rows.append(rec)

    # ---- Part B: denominator-robustness spans for top rows ----------------
    all_cells = runs["all"]["cells"]
    order = atlas["matrix"]["row_order"]
    b_rows = []
    for key in order:
        c = all_cells.get(key, {}).get("ALL_NAMED") or {}
        if not c.get("named_users"):
            continue
        named = c["named_users"]
        stated = c.get("stated") or 0
        pos = c.get("positive") or 0
        post = (c.get("posterior") or {}).get("positive") or {}
        span_lo = share(pos, named)
        span_hi = share(pos, stated)
        b_rows.append({
            "key": key,
            "named_users": named,
            "stated": stated,
            "suppressed": c.get("suppressed"),
            "power": c.get("power"),
            "positive_of_named": span_lo,
            "positive_of_stated": span_hi,
            "span_width": round((span_hi or 0) - (span_lo or 0), 4),
            "posterior_mean": post.get("mean"),
            "posterior_cri": post.get("cri"),
            "interpretation_fragile": (span_hi is not None and span_lo is not None
                                       and (span_hi - span_lo) >= 0.10),
        })
        if len([x for x in b_rows if x["named_users"]]) >= 12:
            break
    b_rows.sort(key=lambda x: -(x["stated"] or 0))
    b_rows = b_rows[:12]

    # ---- Part C: stratum spread for the separated rows --------------------
    # Is a surviving platform separation spread across timing strata or driven
    # by one? Most stratum cells will be thin; that IS the honest answer.
    c_rows = []
    fb_all = runs["platform:facebook"]["cells"]
    rd_all = runs["platform:reddit"]["cells"]
    strata_order = [(s["axis"], s["id"]) for s in atlas["matrix"]["strata"]]
    for key in separated_keys:
        strata = []
        for axis, sid in strata_order:
            f = fb_all.get(key, {}).get(sid) or {}
            r = rd_all.get(key, {}).get(sid) or {}
            strata.append({
                "axis": axis, "stratum": sid,
                "fb_stated": f.get("stated"), "fb_suppressed": f.get("suppressed"),
                "fb_share": share(f.get("positive", 0), f.get("stated", 0)),
                "rd_stated": r.get("stated"), "rd_suppressed": r.get("suppressed"),
                "rd_share": share(r.get("positive", 0), r.get("stated", 0)),
                "separation": sep_status(f.get("wilson_positive_of_stated"), r.get("wilson_positive_of_stated")),
            })
        c_rows.append({"key": key, "strata": strata,
                       "separated_strata": [s["stratum"] for s in strata if s["separation"] in ("fb_higher", "rd_higher")]})

    report = {
        "schema": "row-robustness/v1",
        "lane": LANE,
        "method": ("A: platform-separated rows re-tested in the platform x "
                   "unconfounded cross runs (Wilson non-overlap on positive-of-stated). "
                   "B: per-row positive share span [positive/named, positive/stated] "
                   "plus the published Dirichlet posterior; indeterminate absorbs "
                   "outcome_class not_stated, so the span brackets the imputation "
                   "ambiguity. C: per-stratum fb/rd spread for the separated rows; "
                   "thin strata are expected to stay unresolved - the separation "
                   "lives at corpus level."),
        "part_a_separated_rows": a_rows,
        "part_b_top_rows": b_rows,
        "part_c_stratum_spread": c_rows,
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    print("Part A - separated rows, platform x unconfounded cross runs:")
    for r in a_rows:
        a, u = r["all"], r["unconfounded"]
        udesc = u["separation"] if u["separation"] else "cross_runs_missing"
        print(f"  {r['key']}: all={a['separation']} unconfounded={udesc} "
              f"(confounded_reports_all_run={u['confounded_reports_all_run']})")
    print("Part C - stratum spread for separated rows:")
    for r in c_rows:
        print(f"  {r['key']}: separated in strata: {r['separated_strata'] or 'none (corpus-level only)'}")
        for s in r["strata"]:
            if s["fb_stated"] or s["rd_stated"]:
                print(f"    {s['axis']}/{s['stratum']}: fb {s['fb_share']} (stated {s['fb_stated']}{' Sup' if s['fb_suppressed'] else ''}) "
                      f"vs rd {s['rd_share']} (stated {s['rd_stated']}{' Sup' if s['rd_suppressed'] else ''}) -> {s['separation']}")
    print("Part B - denominator spans (top 12 by stated):")
    for r in b_rows:
        flag = "FRAGILE" if r["interpretation_fragile"] else "ok"
        print(f"  {flag:7s} {r['key']}: named={r['positive_of_named']} stated={r['positive_of_stated']} "
              f"span={r['span_width']} posterior={r['posterior_mean']} cri={r['posterior_cri']} stated={r['stated']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
