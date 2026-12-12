#!/usr/bin/env python3
"""Aggregation v1 - four-class denominators per intervention over the working set.

    python pipeline/aggregate/aggregate.py

HYPOTHESIS-LANE ONLY (pipeline/extract/OX_WORKING_SET.md): input is the Ox
working set; every output row is labelled with its lane and power status and
none of it is publishable or graph-promotable. This module exists so signal
discovery can start; promotion re-extracts a signal's users with a pinned
model first (targeted verification).

The unit is the USER (CLAUDE.md): one count per user per intervention key.
Constraint 2: all four classes reported, every time. Constraint 7: named-user
counts gate the POWERED label at >=500 (bounded-subset threshold; whether the
all-comers table counts as "pooled/unbounded" at the 5,000 bar is an open
maintainer question, flagged in the output); thread-scoped anonymous identities
aggregate separately and never count toward thresholds. Rankings are withheld
below threshold - rows sort by denominator, never by outcome share.

Class mapping (constraint 2's four classes):
    positive      resolved | significantly_improved | partially_improved
    negative      worsened | intolerable_side_effect
    neutral       no_effect
    indeterminate unclear_mixed | not_stated | (conflicting entries)

A user whose collapsed entries span multiple classes for one key counts as
indeterminate and is tallied under `conflicting` - never averaged, never the
more dramatic version (prompt core rule 4 applied at aggregation altitude).

Output: data/processed/aggregates/interventions.json / dechallenge.json /
exposures.json + a human table interventions.md (all gitignored - the tables
carry only aggregate numbers, but they are hypothesis-lane and unshipped).
"""

import collections
import datetime
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.load_profiles import UNNORMALIZED, load_dir  # noqa: E402
from pipeline.step0_identity import git_head_sha  # noqa: E402

POSITIVE = {"resolved", "significantly_improved", "partially_improved"}
NEGATIVE = {"worsened", "intolerable_side_effect"}
NEUTRAL = {"no_effect"}
POWER_BAR = 500  # constraint 7, bounded-subset threshold, named users

SOURCES = (
    ("facebook", REPO_ROOT / "data" / "processed" / "profiles_calibration"),
    ("reddit", REPO_ROOT / "data" / "processed" / "reddit" / "profiles_calibration"),
)
# The working set's extractors, in precedence order (see
# load_profiles.select_profiles). Ox Alpha produced 9,845 of the 11,795 users
# under prompt v0.6.0 before its free window closed on 2026-08-26; the 1,950
# residual users were finished on z-ai/glm-5.3-flash, which is why they win
# where both files exist - the glm file is the v0.6.0 one, the ox file beside
# it is the user's stale v0.5.0 profile.
MODEL_SUFFIXES = ("z-ai_glm-5.3-flash", "stealth_ox-alpha")
MODEL_SUFFIX = MODEL_SUFFIXES  # name kept for the modules that import it


def four_class(outcome):
    if outcome in POSITIVE:
        return "positive"
    if outcome in NEGATIVE:
        return "negative"
    if outcome in NEUTRAL:
        return "neutral"
    return "indeterminate"


def collapse(classes):
    """One user's set of four-classes for one key -> one count + conflict flag."""
    distinct = set(classes)
    if len(distinct) == 1:
        return distinct.pop(), False
    return "indeterminate", True


def main():
    counters = collections.Counter()
    # table[key] -> per-scope tallies
    def blank():
        return {
            "named": collections.Counter(),      # four classes, named users
            "anon": collections.Counter(),       # four classes, thread-scoped
            "conflicting": 0,
            "confounded_reports": 0,             # entries with confounded flag
            "platforms": collections.Counter(),  # named users per platform
        }

    interventions = collections.defaultdict(blank)
    dechallenge = collections.defaultdict(lambda: {
        "named": collections.Counter(), "anon": collections.Counter()})
    exposures = collections.defaultdict(lambda: {
        "named": collections.Counter(), "anon": collections.Counter()})

    profiles = 0
    for platform, path in SOURCES:
        for rec in load_dir(path, MODEL_SUFFIX, counters):
            profiles += 1
            scope = "named" if rec["identity_scope"] == "durable" else "anon"
            by_key = collections.defaultdict(list)
            confounded_keys = collections.Counter()
            for e in rec["interventions"]:
                by_key[e["key"]].append(four_class(e["outcome_class"]))
                if e["confounded"]:
                    confounded_keys[e["key"]] += 1
            for key, classes in by_key.items():
                cls, conflict = collapse(classes)
                t = interventions[key]
                t[scope][cls] += 1
                if conflict:
                    t["conflicting"] += 1
                t["confounded_reports"] += confounded_keys.get(key, 0)
                if scope == "named":
                    t["platforms"][platform] += 1
            for table, entries, field in (
                    (dechallenge, rec["dechallenges"], "direction"),
                    (exposures, rec["exposures"], "response")):
                per = collections.defaultdict(set)
                for e in entries:
                    per[e["key"]].add(e[field])
                for key, vals in per.items():
                    val = vals.pop() if len(vals) == 1 else "mixed"
                    table[key][scope][val] += 1

    def named_total(t):
        return sum(t["named"].values())

    rows = []
    for key, t in interventions.items():
        n_named = named_total(t)
        rows.append({
            "key": key,
            "named_users": n_named,
            "positive": t["named"]["positive"],
            "negative": t["named"]["negative"],
            "neutral": t["named"]["neutral"],
            "indeterminate": t["named"]["indeterminate"],
            "conflicting": t["conflicting"],
            "confounded_reports": t["confounded_reports"],
            "anon_users": sum(t["anon"].values()),
            "anon_four_class": dict(t["anon"]),
            "platforms": dict(t["platforms"]),
            "power": "POWERED_BOUNDED" if n_named >= POWER_BAR else "UNDERPOWERED",
        })
    rows.sort(key=lambda r: -r["named_users"])

    out_dir = REPO_ROOT / "data" / "processed" / "aggregates"
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {
        "lane": "HYPOTHESIS - Ox working set (OX_WORKING_SET.md); not evidence,"
                " not publishable, not graph-promotable",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc)
        .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_commit": git_head_sha(REPO_ROOT),
        "model_suffix": MODEL_SUFFIX,
        "profiles_loaded": profiles,
        "power_bar_named_users": POWER_BAR,
        "open_question": "does the all-comers table count as pooled/unbounded "
                         "(constraint-7 5,000 bar) rather than bounded (500)? "
                         "Owner call before any POWERED label is used.",
        "loader_counters": dict(counters),
    }
    (out_dir / "interventions.json").write_text(
        json.dumps({"meta": meta, "rows": rows}, indent=1) + "\n",
        encoding="utf-8")

    def dump_simple(table, name, order):
        rows2 = []
        for key, t in table.items():
            n = sum(t["named"].values())
            rows2.append({"key": key, "named_users": n,
                          **{k: t["named"][k] for k in order},
                          "anon_users": sum(t["anon"].values())})
        rows2.sort(key=lambda r: -r["named_users"])
        (out_dir / name).write_text(
            json.dumps({"meta": meta, "rows": rows2}, indent=1) + "\n",
            encoding="utf-8")
        return rows2

    dump_simple(dechallenge, "dechallenge.json",
                ("improved", "worsened", "unchanged", "mixed", "not_stated"))
    dump_simple(exposures, "exposures.json",
                ("improved", "worsened", "tolerated", "unclear", "not_stated"))

    lines = [
        "# Interventions - four-class denominators (HYPOTHESIS LANE)",
        "",
        "Ox working set, one count per named user per key; anonymous",
        "identities separate; conflicting collapses to indeterminate.",
        "`confounded` counts entry-level confounded_by_dechallenge flags -",
        "on Facebook this field is low-agreement (OX_WORKING_SET.md).",
        "Sorted by denominator. No efficacy ranking below the power bar.",
        "",
        "| key | named | pos | neg | neutral | indet | conflict | confounded | anon | power |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in rows[:60]:
        lines.append(
            "| `{key}` | {named_users} | {positive} | {negative} | {neutral} "
            "| {indeterminate} | {conflicting} | {confounded_reports} "
            "| {anon_users} | {power} |".format(**r))
    (out_dir / "interventions.md").write_text("\n".join(lines) + "\n",
                                              encoding="utf-8")

    print("profiles loaded:", profiles)
    print("loader counters:", dict(counters))
    print("intervention keys:", len(rows))
    powered = [r for r in rows if r["power"] == "POWERED_BOUNDED"]
    print("keys at >={} named users: {}".format(POWER_BAR, len(powered)))
    for r in rows[:15]:
        print("  {key:<28} n={named_users:<5} +{positive} -{negative} "
              "0:{neutral} ?{indeterminate} conf:{confounded_reports} "
              "[{power}]".format(**r))
    print("wrote {}/interventions.json/.md, dechallenge.json, exposures.json"
          .format(out_dir))


if __name__ == "__main__":
    main()
