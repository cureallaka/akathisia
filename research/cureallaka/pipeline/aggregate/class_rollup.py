#!/usr/bin/env python3
"""Class-rollup view - four-class denominators per pharmacological family.

    python pipeline/aggregate/class_rollup.py

HYPOTHESIS-LANE ONLY (pipeline/extract/OX_WORKING_SET.md). A separate table
from the per-key one, never merged into it: families are views over the same
users (a user counts once per family; `antidepressant` is a superset of
`ssri` by design). Same rules as aggregate.py: all four classes always,
conflicting collapses to indeterminate, anonymous identities on their own
line and never toward thresholds, sorted by denominator, POWERED gated at the
500-named-user bounded bar with the pooled/5,000 question still open.

Per-family member breakdowns (named-user count per member key) are included
so a family number can always be decomposed - a family line must never be
less inspectable than its members.
"""

import collections
import datetime
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import (  # noqa: E402
    MODEL_SUFFIX, POWER_BAR, SOURCES, collapse, four_class)
from pipeline.aggregate.class_map import FAMILIES, FAMILY_NOTES  # noqa: E402
from pipeline.aggregate.load_profiles import load_dir  # noqa: E402
from pipeline.step0_identity import git_head_sha  # noqa: E402

KEY_TO_FAMILIES = collections.defaultdict(list)
for fam, members in FAMILIES.items():
    for key in members:
        KEY_TO_FAMILIES[key].append(fam)


def main():
    counters = collections.Counter()

    def blank():
        return {
            "named": collections.Counter(),
            "anon": collections.Counter(),
            "conflicting": 0,
            "confounded_reports": 0,
            "platforms": collections.Counter(),
            "members": collections.Counter(),  # named users per member key
        }

    table = collections.defaultdict(blank)
    profiles = 0
    for platform, path in SOURCES:
        for rec in load_dir(path, MODEL_SUFFIX, counters):
            profiles += 1
            scope = "named" if rec["identity_scope"] == "durable" else "anon"
            fam_classes = collections.defaultdict(list)
            fam_confounded = collections.Counter()
            fam_member_hit = collections.defaultdict(set)
            for e in rec["interventions"]:
                for fam in KEY_TO_FAMILIES.get(e["key"], ()):
                    fam_classes[fam].append(four_class(e["outcome_class"]))
                    if e["confounded"]:
                        fam_confounded[fam] += 1
                    fam_member_hit[fam].add(e["key"])
            for fam, classes in fam_classes.items():
                cls, conflict = collapse(classes)
                t = table[fam]
                t[scope][cls] += 1
                if conflict:
                    t["conflicting"] += 1
                t["confounded_reports"] += fam_confounded.get(fam, 0)
                if scope == "named":
                    t["platforms"][platform] += 1
                    for key in fam_member_hit[fam]:
                        t["members"][key] += 1

    rows = []
    for fam, t in table.items():
        n_named = sum(t["named"].values())
        rows.append({
            "family": fam,
            "named_users": n_named,
            "positive": t["named"]["positive"],
            "negative": t["named"]["negative"],
            "neutral": t["named"]["neutral"],
            "indeterminate": t["named"]["indeterminate"],
            "conflicting": t["conflicting"],
            "confounded_reports": t["confounded_reports"],
            "anon_users": sum(t["anon"].values()),
            "platforms": dict(t["platforms"]),
            "members": dict(t["members"].most_common()),
            "note": FAMILY_NOTES.get(fam),
            "power": "POWERED_BOUNDED" if n_named >= POWER_BAR else "UNDERPOWERED",
        })
    rows.sort(key=lambda r: -r["named_users"])

    out_dir = REPO_ROOT / "data" / "processed" / "aggregates"
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {
        "lane": "HYPOTHESIS - Ox working set (OX_WORKING_SET.md); not evidence,"
                " not publishable, not graph-promotable",
        "view": "class rollup (pipeline/aggregate/class_map.py) - families are "
                "overlapping views over the same users, separate from and "
                "never merged into the per-key table",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc)
        .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_commit": git_head_sha(REPO_ROOT),
        "profiles_loaded": profiles,
        "power_bar_named_users": POWER_BAR,
    }
    (out_dir / "interventions_by_class.json").write_text(
        json.dumps({"meta": meta, "rows": rows}, indent=1) + "\n",
        encoding="utf-8")

    lines = [
        "# Intervention families - four-class denominators (HYPOTHESIS LANE)",
        "",
        "Class-rollup view over the same users as interventions.md; one count",
        "per named user per FAMILY; families overlap by design (ssri is a",
        "subset of antidepressant). Members listed so every family number",
        "decomposes. Sorted by denominator.",
        "",
        "| family | named | pos | neg | neutral | indet | conflict | confounded | anon | power |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in rows:
        lines.append(
            "| {family} | {named_users} | {positive} | {negative} | {neutral} "
            "| {indeterminate} | {conflicting} | {confounded_reports} "
            "| {anon_users} | {power} |".format(**r))
    lines.append("")
    for r in rows:
        members = ", ".join("`{}` {}".format(k, v) for k, v in r["members"].items())
        lines.append("- **{}** (n={}): {}{}".format(
            r["family"], r["named_users"], members,
            " — {}".format(r["note"]) if r["note"] else ""))
    (out_dir / "interventions_by_class.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")

    print("profiles loaded:", profiles)
    for r in rows:
        print("  {family:<36} n={named_users:<5} +{positive:<4} -{negative:<4} "
              "0:{neutral:<4} ?{indeterminate:<4} conf:{confounded_reports:<4} "
              "[{power}]".format(**r))
    print("wrote {}/interventions_by_class.json/.md".format(out_dir))


if __name__ == "__main__":
    main()
