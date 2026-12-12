#!/usr/bin/env python3
"""Bias probes over the profile-atlas aggregates (HYPOTHESIS lane; counts only).

Reads data/processed/atlas/atlas_v1.json (aggregate layer only; no profile JSON,
no constellation points, no user hashes) and derives the cheap internal
cross-checks OpenEvidence recommended in the ask11 consult:

  P1  four-class denominator conservation (must equal interventions.entries)
  P2  dechallenge type/direction conservation (must equal dechallenge entries)
  P3  rechallenge tally reconciliation (distinct-users vs per-agent carried sums)
  P4  tipping-point sensitivity over the outcome_class not_stated cell
  P5  platform and reporter stratification of key distributions
  P6  reported-missingness concentration

Output: pipeline/atlas/BIAS_PROBES.json (generated artifact; counts only;
no ranking; not evidence). probe(atlas) is importable so test_bias_probes.py
can assert the conservation invariants as a permanent fixture.

Exit code 0 always unless the atlas itself is unreadable - probe failures are
recorded as findings, not crashes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ATLAS = REPO / "data" / "processed" / "atlas" / "atlas_v1.json"
OUT = Path(__file__).resolve().parent / "BIAS_PROBES.json"


def probe(atlas: dict) -> list:
    """Return the findings list for one atlas. Pure: no I/O, no globals."""
    findings = []

    def add(fid, status, detail, numbers=None):
        findings.append({"id": fid, "status": status, "detail": detail, "numbers": numbers or {}})

    cov = atlas.get("coverage", {})
    fields = cov.get("fields", {})

    # ---- P1: four-class conservation ------------------------------------
    iv = fields.get("interventions", {})
    fc = iv.get("four_class", {})
    p1_sum = sum(fc.get(k, 0) for k in ("positive", "indeterminate", "negative", "neutral"))
    p1_ok = p1_sum == iv.get("entries")
    add("P1-four-class-conservation",
        "ok" if p1_ok else "FAIL",
        "four_class cells sum to interventions.entries"
        if p1_ok else
        "four_class cells do NOT sum to interventions.entries",
        {"sum": p1_sum, "entries": iv.get("entries")})

    # ---- P2: dechallenge conservation ------------------------------------
    de = fields.get("dechallenge_events", {})
    t_sum = sum(de.get("type", {}).values())
    d_sum = sum(de.get("direction", {}).values())
    add("P2-dechallenge-conservation",
        "ok" if (t_sum == de.get("entries") and d_sum == de.get("entries")) else "FAIL",
        "type and direction cells each sum to dechallenge entries",
        {"type_sum": t_sum, "direction_sum": d_sum, "entries": de.get("entries")})

    # ---- P3: rechallenge tally reconciliation -----------------------------
    cs = atlas.get("case_series", {}).get("totals", {})
    carried = cs.get("per_agent_sums_over_carried_agents", {}) or {}
    add("P3-rechallenge-tally-gap",
        "info",
        "distinct-user rechallenge tallies vs per-agent carried sums; the gap quantifies multi-agent carrying and must be explained, not ignored",
        {"distinct_positive_rechallenge": cs.get("distinct_users_positive_rechallenge"),
         "per_agent_carried_positive": carried.get("positive_rechallenge"),
         "distinct_mirror": cs.get("distinct_users_mirror_rechallenge"),
         "carried_mirror": carried.get("mirror_rechallenge"),
         "distinct_repeat_removal": cs.get("distinct_users_repeat_removal"),
         "carried_repeat_removal": carried.get("repeat_removal")})

    # ---- P7: per-agent rechallenge tally reconciliation -------------------
    # The totals layer reports distinct-user tallies (a user counted once even
    # if they blame several agents) alongside per-agent carried sums. Sum the
    # per-agent fields and show where the distinct-vs-carried gaps live.
    agents = atlas.get("case_series", {}).get("agents", []) or []
    p7 = {"agents_counted": len(agents)}
    for field, distinct_key, carried_key in (
        ("positive_rechallenge_users", "distinct_users_positive_rechallenge", "positive_rechallenge"),
        ("mirror_rechallenge_users", "distinct_users_mirror_rechallenge", "mirror_rechallenge"),
        ("repeat_removal_users", "distinct_users_repeat_removal", "repeat_removal"),
    ):
        per_agent = sorted(
            ((a.get("key"), a.get(field)) for a in agents if a.get(field)),
            key=lambda kv: -kv[1])
        total = sum(v for _, v in per_agent)
        p7[field] = {
            "sum_over_agents": total,
            "carried_totals": carried.get(carried_key),
            "distinct_users_totals": cs.get(distinct_key),
            "agents_contributing": len(per_agent),
            "top_agents": per_agent[:6],
        }
    add("P7-rechallenge-per-agent-reconciliation",
        "info",
        "per-agent *_users sums vs the totals layer's carried sums and distinct-user tallies; the carried-vs-distinct gap decomposes into multi-agent users (deflates distinct) and non-carried small agents (deflates carried sums)",
        p7)

    # ---- P4: tipping-point over outcome_class not_stated ------------------
    oc = iv.get("outcome_class", {})
    ns = oc.get("not_stated", 0)
    pos = oc.get("significantly_improved", 0) + oc.get("resolved", 0)
    entries = iv.get("entries", 0)
    tip = {"entries": entries, "not_stated": ns, "strongly_positive_stated": pos,
           "share_base_stated_only": round(pos / (entries - ns), 4) if entries - ns else None,
           "share_worst_case_all_ns_negative": round(pos / entries, 4) if entries else None,
           "share_best_case_all_ns_positive": round((pos + ns) / entries, 4) if entries else None}
    add("P4-tipping-point-not-stated",
        "info",
        "strongly-positive share under base (stated only), worst case (all not_stated non-positive), best case (all not_stated strongly positive); if the conclusion depends on this span, the number is not trustworthy",
        tip)

    # ---- P5: platform / reporter stratification ---------------------------
    # The base atlas publishes platform splits only for dechallenge direction.
    # We report what the aggregate layer supports WITHOUT re-deriving from profiles.
    dbp = de.get("direction_by_platform", {})
    pop = cov.get("population", {})
    strat = {
        "population_by_platform": pop.get("platform"),
        "reporter_type": pop.get("reporter_type"),
        "dechallenge_direction_by_platform": dbp,
        "notes": [
            "dechallenge direction by platform is the only platform-split distribution the base atlas publishes; intervention outcomes are NOT split by platform in the base atlas - extending the split is a derive.py change (landed 2026-10-13: matrix platform runs)",
            "facebook dechallenge direction is documented as a low-agreement field in the atlas case-series description; treat facebook splits as the weaker arm",
        ],
    }
    add("P5-platform-reporter-stratification",
        "info",
        "platform split of dechallenge direction + population/reporter composition; intervention-outcome stratification now available via matrix runs platform:facebook / platform:reddit (derive.py, 2026-10-13)",
        strat)

    # ---- P6: reported-missingness concentration ---------------------------
    miss = {
        "outcome_class_not_stated": ns,
        "status_at_time_not_stated": iv.get("status_at_time", {}).get("not_stated"),
        "dechallenge_direction_not_stated": de.get("direction", {}).get("not_stated"),
        "empty_profiles_share": cov.get("completeness", {}).get("empty_share"),
    }
    add("P6-missingness-concentration",
        "info",
        "the large not_stated cells any proportion must be re-computed against (MNAR suspected, not testable from aggregates)",
        miss)

    return findings


def main() -> int:
    try:
        atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - probe report must exist even on failure
        OUT.write_text(json.dumps({"error": str(exc), "findings": []}, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {OUT} (atlas unreadable: {exc})")
        return 0

    findings = probe(atlas)
    report = {
        "schema": "bias-probes/v1",
        "lane": "HYPOTHESIS - aggregate self-check; counts only; not evidence; no ranking; no treatment guidance",
        "source_atlas": "data/processed/atlas/atlas_v1.json",
        "atlas_meta": {k: atlas.get("meta", {}).get(k) for k in ("atlas_version", "generated_at_utc")},
        "findings": findings,
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} with {len(findings)} findings")
    for f in findings:
        if f["status"] == "FAIL":
            print(f"FAIL {f['id']}: {f['detail']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
