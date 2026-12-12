#!/usr/bin/env python3
"""Gates 2 and 3 (spec §8) over the Ox working set - internal calibration only.

    python pipeline/aggregate/gates23.py

Gate 2 (known-positive recovery): propranolol, mirtazapine, benzodiazepines,
vitamin B6 must surface among the top candidates from patient data alone.
Gate 3 (known-negative rejection): anticholinergics must NOT surface as
effective - they treat drug-induced parkinsonism, and ranking them high means
the pipeline measures prescribing, not effect. Spec: "This error is
undetectable from internal metrics alone" - which is why this gate exists.

INTERNAL ranking metric, used nowhere else and never shipped (the hypothesis
lane forbids ranking; gates are the sanctioned exception, run internally per
constraint 7): among outcome-STATED reports (positive+negative+neutral;
indeterminate excluded), the positive share, computed twice - all reports,
and the clean lane only (no confounded entries). Qualifying rows: >=50 named
users stated. Both key-level and family-level tables.

HYPOTHESIS-LANE INPUT: a gate PASS here calibrates the pipeline's shape; it
does not promote anything. A gate FAIL is a finding about the pipeline.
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

KEY_TO_FAMILIES = collections.defaultdict(list)
for fam, members in FAMILIES.items():
    for key in members:
        KEY_TO_FAMILIES[key].append(fam)

GATE2_TARGETS = [("key", "propranolol"), ("key", "mirtazapine"),
                 ("family", "benzodiazepine"), ("family", "vitamin b6 (all forms)")]
GATE3_TARGET = ("family", "anticholinergic (antiparkinsonian)")
MIN_STATED = 50


def main():
    counters = collections.Counter()
    key_t = collections.defaultdict(lambda: {"all": collections.Counter(),
                                             "clean": collections.Counter()})
    fam_t = collections.defaultdict(lambda: {"all": collections.Counter(),
                                             "clean": collections.Counter()})
    for platform, path in SOURCES:
        for rec in load_dir(path, MODEL_SUFFIX, counters):
            if rec["identity_scope"] != "durable":
                continue
            by_key = collections.defaultdict(list)
            key_confounded = collections.defaultdict(bool)
            for e in rec["interventions"]:
                by_key[e["key"]].append(four_class(e["outcome_class"]))
                if e["confounded"]:
                    key_confounded[e["key"]] = True
            fam_cls = collections.defaultdict(list)
            fam_conf = collections.defaultdict(bool)
            for key, classes in by_key.items():
                cls, _ = collapse(classes)
                key_t[key]["all"][cls] += 1
                if not key_confounded[key]:
                    key_t[key]["clean"][cls] += 1
                for fam in KEY_TO_FAMILIES.get(key, ()):
                    fam_cls[fam].append(cls)
                    if key_confounded[key]:
                        fam_conf[fam] = True
            for fam, classes in fam_cls.items():
                cls, _ = collapse(classes)
                fam_t[fam]["all"][cls] += 1
                if not fam_conf[fam]:
                    fam_t[fam]["clean"][cls] += 1

    def table(t):
        rows = []
        for name, lanes in t.items():
            c = lanes["all"]
            stated = c["positive"] + c["negative"] + c["neutral"]
            if stated < MIN_STATED:
                continue
            cl = lanes["clean"]
            cl_stated = cl["positive"] + cl["negative"] + cl["neutral"]
            rows.append({
                "name": name, "stated": stated,
                "pos_share": c["positive"] / stated,
                "clean_stated": cl_stated,
                "clean_pos_share": (cl["positive"] / cl_stated) if cl_stated else None,
            })
        rows.sort(key=lambda r: -r["pos_share"])
        for i, r in enumerate(rows, 1):
            r["rank"] = i
        return rows

    keys = table(key_t)
    fams = table(fam_t)

    def find(rows, name):
        for r in rows:
            if r["name"] == name:
                return r
        return None

    gate2 = []
    for kind, name in GATE2_TARGETS:
        rows = keys if kind == "key" else fams
        r = find(rows, name)
        gate2.append({"kind": kind, "name": name,
                      "rank": r and r["rank"], "of": len(rows),
                      "pos_share": r and round(r["pos_share"], 3),
                      "clean_pos_share": r and r["clean_pos_share"] is not None
                      and round(r["clean_pos_share"], 3)})
    g3 = find(fams, GATE3_TARGET[1])
    bztrp = find(keys, "benztropine")

    # Provisional criteria, stated in the artifact: gate 2 = every target in
    # the top half of its table AND pos_share above the table median; gate 3 =
    # the anticholinergic family BELOW every gate-2 target in its table.
    g2_pass = all(g["rank"] is not None and g["rank"] <= (g["of"] // 2)
                  for g in gate2)
    fam_targets = [g for g in gate2 if g["kind"] == "family"]
    g3_pass = (g3 is not None
               and all(g3["rank"] > g["rank"] for g in fam_targets)
               and g3["rank"] > len(fams) // 2)

    out = {
        "meta": {
            "lane": "INTERNAL CALIBRATION over the hypothesis-lane working set; "
                    "ranking metric exists only inside this gate",
            "generated_at_utc": datetime.datetime.now(datetime.timezone.utc)
            .strftime("%Y-%m-%dT%H:%M:%SZ"),
            "git_commit": git_head_sha(REPO_ROOT),
            "metric": "positive / (positive+negative+neutral), stated>=50 named",
        },
        "gate2": {"targets": gate2, "provisional": "PASS" if g2_pass else "FAIL"},
        "gate3": {"family": g3, "benztropine_key": bztrp,
                  "provisional": "PASS" if g3_pass else "FAIL"},
        "key_table_top20": keys[:20],
        "family_table": fams,
    }
    agg = REPO_ROOT / "data" / "processed" / "aggregates"
    (agg / "gates23.json").write_text(json.dumps(out, indent=1) + "\n",
                                      encoding="utf-8")
    print(json.dumps({"gate2": out["gate2"], "gate3": {"family": g3,
          "benztropine": bztrp, "provisional": out["gate3"]["provisional"]}},
          indent=1))
    print("families ranked:", [(r['rank'], r['name'], round(r['pos_share'], 2))
                               for r in fams])


if __name__ == "__main__":
    main()
