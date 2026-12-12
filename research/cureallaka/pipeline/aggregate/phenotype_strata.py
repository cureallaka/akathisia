#!/usr/bin/env python3
"""Gates 2 and 3 re-run inside each phenotype label. Internal calibration only.

    python pipeline/aggregate/phenotype_strata.py

The question gates23.py cannot ask. Its ranking pools every user together, so
a treatment that works in one phenotype and not another averages into noise -
and akathisia's first-line drugs are phenotype-specific by definition
(propranolol for acute; the tardive/withdrawal side is a different problem
with different answers). Until schema v0.5's temporal anchors landed the
labels did not exist and this cut could not be made at all; the earlier
attempt stratified by dechallenge PATTERN, which is the layer beneath the
label, not the label.

Joins data/processed/phenotype/user_patterns.json (released_label, from
zero-phenomenology deterministic rules) onto the same four-class intervention
denominators every other view uses. One count per user per key per stratum.

HYPOTHESIS LANE, and doubly so: ranking is the sanctioned gate exception
(constraint 7), the strata are small, and a difference between two strata is
a question, never a finding. Cells below MIN_STATED are suppressed rather
than shown small - an unstable share is worse than no share.

Constraint 1 note: nothing here upgrades anything. A treatment separating
cleanly by phenotype is a hypothesis about indication, not evidence of effect.
"""

import collections
import datetime
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import (  # noqa: E402
    MODEL_SUFFIX, SOURCES, collapse, four_class)
from pipeline.aggregate.class_map import FAMILIES  # noqa: E402
from pipeline.aggregate.load_profiles import load_dir  # noqa: E402
from pipeline.step0_identity import git_head_sha  # noqa: E402

# Below this many outcome-STATED named users a cell is suppressed. Not a power
# threshold (constraint 7's 500 governs what ships); a floor under which a
# share is arithmetic noise.
MIN_STATED = 25

# Gate 2 (spec 8): these must surface among the top candidates from patient
# data alone. Gate 3: anticholinergics must NOT - they treat drug-induced
# parkinsonism, and ranking them high means the pipeline measures prescribing
# rather than effect.
GATE2 = ["propranolol", "mirtazapine", "benzodiazepine", "vitamin b6 (all forms)"]
GATE3 = "anticholinergic (antiparkinsonian)"

KEY_TO_FAMILY = {}
for _family, _members in FAMILIES.items():
    for _member in _members:
        KEY_TO_FAMILY.setdefault(_member, []).append(_family)


def load_labels():
    path = REPO_ROOT / "data" / "processed" / "phenotype" / "user_patterns.json"
    if not path.exists():
        raise SystemExit(
            "missing {}\nRun phenotype_classifier/classify.py first.".format(path))
    payload = json.loads(path.read_text(encoding="utf-8"))
    return ({row["user_hash"]: row["released_label"] for row in payload["users"]},
            payload.get("meta", {}))


def main():
    labels, label_meta = load_labels()
    counters = collections.Counter()

    # stratum -> key -> user_hash -> set of four-classes
    seen = collections.defaultdict(
        lambda: collections.defaultdict(lambda: collections.defaultdict(set)))
    stratum_users = collections.defaultdict(set)

    for _platform, path in SOURCES:
        for rec in load_dir(path, MODEL_SUFFIX, counters):
            if rec["identity_scope"] != "durable":
                continue
            label = labels.get(rec["user_hash"])
            if label is None:
                counters["users_missing_from_classifier"] += 1
                continue
            stratum_users[label].add(rec["user_hash"])
            for entry in rec["interventions"]:
                cls = four_class(entry["outcome_class"])
                for key in [entry["key"]] + KEY_TO_FAMILY.get(entry["key"], []):
                    seen[label][key][rec["user_hash"]].add(cls)

    strata = sorted(stratum_users, key=lambda s: -len(stratum_users[s]))
    rows = {}
    for label in strata:
        for key, per_user in seen[label].items():
            counts = collections.Counter()
            conflicting = 0
            for classes in per_user.values():
                # collapse returns (four_class, conflict_flag) - a user who
                # said both better and worse about the same key collapses to
                # indeterminate and is flagged, never split across two cells.
                collapsed, conflict = collapse(classes)
                counts[collapsed] += 1
                conflicting += conflict
            stated = counts["positive"] + counts["negative"] + counts["neutral"]
            rows.setdefault(key, {})[label] = {
                "named_users": sum(counts.values()),
                "conflicting": conflicting,
                "positive": counts["positive"],
                "negative": counts["negative"],
                "neutral": counts["neutral"],
                "indeterminate": counts["indeterminate"],
                "stated": stated,
                "pos_share": round(counts["positive"] / stated, 3) if stated else None,
                "suppressed": stated < MIN_STATED,
            }

    def cell(key, label):
        row = rows.get(key, {}).get(label)
        if row is None or row["suppressed"]:
            return None
        return row

    # Gate 3 inside each stratum: does the known-negative outrank the
    # known-positive where the known-positive is actually indicated?
    verdicts = {}
    for label in strata:
        neg = cell(GATE3, label)
        pos = cell("propranolol", label)
        if neg is None or pos is None:
            # An INSUFFICIENT that does not say HOW insufficient invites
            # somebody to go looking for the missing reports. Carry the
            # shortfall so the reader can see whether this is nearly-there or
            # nowhere near.
            short = {}
            for name, row in ((GATE3, rows.get(GATE3, {}).get(label)),
                              ("propranolol",
                               rows.get("propranolol", {}).get(label))):
                stated = row["stated"] if row else 0
                if stated < MIN_STATED:
                    short[name] = {"stated": stated,
                                   "short_by": MIN_STATED - stated}
            verdicts[label] = {
                "verdict": "INSUFFICIENT",
                "why": "below {} stated users in this stratum".format(MIN_STATED),
                "short": short,
            }
            continue
        verdicts[label] = {
            "verdict": "PASS" if pos["pos_share"] > neg["pos_share"] else "FAIL",
            "propranolol": pos["pos_share"],
            "propranolol_stated": pos["stated"],
            GATE3: neg["pos_share"],
            "anticholinergic_stated": neg["stated"],
        }

    out = {
        "meta": {
            "lane": "HYPOTHESIS - internal gate calibration only. Ranking is "
                    "the sanctioned gate exception (constraint 7); a "
                    "between-stratum difference is a question, never a "
                    "finding, and mechanism never upgrades it (constraint 1).",
            "generated_at_utc": datetime.datetime.now(datetime.timezone.utc)
            .strftime("%Y-%m-%dT%H:%M:%SZ"),
            "git_commit": git_head_sha(REPO_ROOT),
            "min_stated_per_cell": MIN_STATED,
            "classifier_lane": label_meta.get("lane"),
            "extractors": label_meta.get("extractors"),
            "loader_counters": dict(counters),
        },
        "stratum_sizes": {s: len(stratum_users[s]) for s in strata},
        "gate3_by_stratum": verdicts,
        "rows": rows,
    }
    out_dir = REPO_ROOT / "data" / "processed" / "aggregates"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "phenotype_strata.json").write_text(
        json.dumps(out, indent=1) + "\n", encoding="utf-8")

    print("stratum sizes:", out["stratum_sizes"])
    print()
    watch = GATE2 + [GATE3, "diphenhydramine", "benztropine", "beta blocker"]
    header = "{:<34}".format("intervention") + "".join(
        "{:>18}".format(s[:17]) for s in strata)
    print(header)
    print("-" * len(header))
    for key in watch:
        line = "{:<34}".format(key[:33])
        for label in strata:
            row = cell(key, label)
            line += "{:>18}".format(
                "{:.2f} (st={})".format(row["pos_share"], row["stated"])
                if row else "-")
        print(line)
    print()
    print("Gate 3 within each stratum (propranolol must outrank the "
          "anticholinergic family):")
    for label in strata:
        verdict = verdicts[label]
        if verdict["verdict"] == "INSUFFICIENT":
            detail = ", ".join(
                "{} at {} (short {})".format(name[:24], s["stated"], s["short_by"])
                for name, s in sorted(verdict["short"].items()))
            print("  {:<18} INSUFFICIENT - {}".format(label, detail))
        else:
            print("  {:<18} {}  propranolol {:.2f} (st={}) vs anticholinergic "
                  "{:.2f} (st={})".format(
                      label, verdict["verdict"], verdict["propranolol"],
                      verdict["propranolol_stated"], verdict[GATE3],
                      verdict["anticholinergic_stated"]))
    print()
    print("wrote", out_dir / "phenotype_strata.json")


if __name__ == "__main__":
    main()
