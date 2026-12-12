#!/usr/bin/env python3
"""Analysis pass 1 over the Ox working set - the epistemic cuts.

    python pipeline/aggregate/analysis1.py

HYPOTHESIS-LANE ONLY (OX_WORKING_SET.md). Maintainer directive 2026-08-25: the Ox
full-corpus profiles are the working set; analysis proceeds on them now;
formal pinned-model verification happens per subset only at promotion time.

What this adds over aggregate.py / class_rollup.py:
1. CONFOUNDING CUT (constraint 4's payoff): per family and per leading key,
   the four-class table split into users whose reports are confounded by
   dechallenge vs not - the benzodiazepine row is unreadable without this.
2. STATUS CUT: four-class by causative_agent_status_at_time (ongoing /
   tapering / stopped / unknown+not_stated) at the user level.
3. PLATFORM REPLICATION: per family, the four-class on Facebook vs Reddit
   independently - two corpora agreeing is a real (hypothesis-lane) signal
   axis; disagreeing is a finding either way.
4. CAUSATIVE TABLE: named users per blamed agent, with the standing caveat
   that causative extraction is the working set's weakest layer (ledger).
5. DECHALLENGE DIRECTIONS: per agent, stop/taper/reduction/reinstatement
   direction distributions - the raw material for the (later, gated)
   acute-vs-withdrawal analyses. NO phenotype classification happens here
   (constraint 3): these are counts of author-stated directions only.

Output: data/processed/aggregates/analysis1.json (gitignored, full detail)
and pipeline/aggregate/ANALYSIS.md (COMMITTED - aggregate numbers only: keys
and counts, no user hashes, no free text from any profile; rows ordered by
denominator, never by outcome share; no ranking, no signal language).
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
from pipeline.aggregate.load_profiles import select_profiles  # noqa: E402
from pipeline.aggregate.class_map import FAMILIES  # noqa: E402
from pipeline.aggregate.load_profiles import load_dir  # noqa: E402
from pipeline.step0_identity import git_head_sha  # noqa: E402

KEY_TO_FAMILIES = collections.defaultdict(list)
for fam, members in FAMILIES.items():
    for key in members:
        KEY_TO_FAMILIES[key].append(fam)

CLASSES = ("positive", "negative", "neutral", "indeterminate")
STATUS_BUCKETS = ("ongoing", "tapering", "stopped", "unknown_or_not_stated")


def status_bucket(status):
    return status if status in ("ongoing", "tapering", "stopped") else "unknown_or_not_stated"


def main():
    counters = collections.Counter()

    def fc():  # four-class counter
        return collections.Counter()

    fam_conf = collections.defaultdict(lambda: {"confounded": fc(), "clean": fc()})
    fam_status = collections.defaultdict(lambda: collections.defaultdict(fc))
    fam_platform = collections.defaultdict(lambda: collections.defaultdict(fc))
    key_conf = collections.defaultdict(lambda: {"confounded": fc(), "clean": fc(),
                                                "n": 0})
    causative = collections.defaultdict(lambda: {"users": 0,
                                                 "status": collections.Counter()})
    dechallenge = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    profiles = 0

    for platform, path in SOURCES:
        for rec in load_dir(path, MODEL_SUFFIX, counters):
            profiles += 1
            if rec["identity_scope"] != "durable":
                continue  # named users only in every table; anon reported in v1 tables
            by_key = collections.defaultdict(list)
            key_confounded = collections.defaultdict(bool)
            key_status = {}
            for e in rec["interventions"]:
                by_key[e["key"]].append(four_class(e["outcome_class"]))
                if e["confounded"]:
                    key_confounded[e["key"]] = True
                # user-level status: most-specific wins (tapering > ongoing >
                # stopped > unknown), mirroring the prompt's multi-agent rule
                prev = key_status.get(e["key"])
                cur = status_bucket(e["status_at_time"])
                order = {"tapering": 3, "ongoing": 2, "stopped": 1,
                         "unknown_or_not_stated": 0}
                if prev is None or order[cur] > order[prev]:
                    key_status[e["key"]] = cur
            fam_seen = collections.defaultdict(list)
            fam_confounded = collections.defaultdict(bool)
            for key, classes in by_key.items():
                cls, _ = collapse(classes)
                lane = "confounded" if key_confounded[key] else "clean"
                kc = key_conf[key]
                kc[lane][cls] += 1
                kc["n"] += 1
                for fam in KEY_TO_FAMILIES.get(key, ()):
                    fam_seen[fam].append(cls)
                    if key_confounded[key]:
                        fam_confounded[fam] = True
            for fam, classes in fam_seen.items():
                cls, _ = collapse(classes)
                lane = "confounded" if fam_confounded[fam] else "clean"
                fam_conf[fam][lane][cls] += 1
                fam_platform[fam][platform][cls] += 1
                # status at family level: most-specific across member keys
                order = {"tapering": 3, "ongoing": 2, "stopped": 1,
                         "unknown_or_not_stated": 0}
                stats = [key_status[k] for k in by_key
                         if fam in KEY_TO_FAMILIES.get(k, ())]
                fam_status[fam][max(stats, key=lambda s: order[s])][cls] += 1
            # causative: one count per user per blamed key
            seen_causes = set()
            for c in rec.get("interventions", []):
                pass  # (causatives live on the raw profile; loader v2 below)
            # dechallenge directions: one count per user per (key, type)
            per = collections.defaultdict(set)
            for d in rec["dechallenges"]:
                per[d["key"]].add(d["direction"])
            for key, dirs in per.items():
                val = dirs.pop() if len(dirs) == 1 else "mixed"
                dechallenge[key]["any"][val] += 1

    # causative needs raw profiles (loader doesn't carry causative_agents yet)
    for platform, path in SOURCES:
        for _h, f, _sfx in select_profiles(path, MODEL_SUFFIX):
            raw = json.loads(f.read_text(encoding="utf-8"))
            if raw.get("identity_scope") != "durable":
                continue
            seen = set()
            for c in raw.get("causative_agents") or []:
                if not isinstance(c, dict):
                    continue
                nn = c.get("name_normalized")
                key = nn.strip().lower() if isinstance(nn, str) and nn.strip() else "<unnormalized>"
                if key in seen:
                    continue
                seen.add(key)
                causative[key]["users"] += 1
                sc = c.get("status_current")
                causative[key]["status"][sc if sc in ("ongoing", "tapering", "stopped") else "unknown_or_not_stated"] += 1

    meta = {
        "lane": "HYPOTHESIS - Ox working set; not evidence, not publishable, "
                "not graph-promotable (OX_WORKING_SET.md)",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc)
        .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_commit": git_head_sha(REPO_ROOT),
        "profiles_loaded": profiles,
        "loader_counters": dict(counters),
        "caveats": [
            "causative_agents is the working set's weakest layer (ledger; "
            "FB cross-model match 51.7-73.3% depending on prompt version)",
            "FB confounder fields are low-agreement between models",
            "benzodiazepine positives include unconfoundable "
            "reinstatement-relief cases (unknown-is-not-flagged gap)",
            "no ranking, no signal language; rows ordered by denominator",
            "constraint-7 pooled-vs-bounded question still open with the owner",
        ],
    }
    out = {
        "meta": meta,
        "family_confounding": {f: {ln: dict(c) for ln, c in t.items()}
                               for f, t in fam_conf.items()},
        "family_status": {f: {s: dict(c) for s, c in t.items()}
                          for f, t in fam_status.items()},
        "family_platform": {f: {p: dict(c) for p, c in t.items()}
                            for f, t in fam_platform.items()},
        "key_confounding_top": {k: {"n": v["n"],
                                    "confounded": dict(v["confounded"]),
                                    "clean": dict(v["clean"])}
                                for k, v in sorted(key_conf.items(),
                                                   key=lambda x: -x[1]["n"])[:40]},
        "causative_top": {k: {"users": v["users"], "status": dict(v["status"])}
                          for k, v in sorted(causative.items(),
                                             key=lambda x: -x[1]["users"])[:40]},
        "dechallenge_top": {k: dict(v["any"]) for k, v in
                            sorted(dechallenge.items(),
                                   key=lambda x: -sum(x[1]["any"].values()))[:30]},
    }
    agg_dir = REPO_ROOT / "data" / "processed" / "aggregates"
    agg_dir.mkdir(parents=True, exist_ok=True)
    (agg_dir / "analysis1.json").write_text(
        json.dumps(out, indent=1) + "\n", encoding="utf-8")

    # --- the committed report: keys and counts only -------------------------
    L = []
    A = L.append
    A("# Analysis pass 1 — confounding, status, platform, causation, dechallenge")
    A("")
    A("**HYPOTHESIS LANE.** Generated by `pipeline/aggregate/analysis1.py` over")
    A("the Ox working set ({} profiles; OX_WORKING_SET.md carries the defect".format(profiles))
    A("ledger and lane rules). Aggregate numbers only. One count per NAMED user")
    A("per key/family; four classes always; no ranking — rows order by")
    A("denominator. Caveats in `data/processed/aggregates/analysis1.json` meta.")
    A("")
    A("## Families: four-class split by dechallenge confounding")
    A("")
    A("`clean` = no entry for the family carried `confounded_by_dechallenge`.")
    A("Read the benzodiazepine row with the reinstatement-relief caveat.")
    A("")
    A("| family | clean n | cl+ | cl− | cl0 | cl? | confounded n | cf+ | cf− | cf0 | cf? |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    fams = sorted(fam_conf.items(),
                  key=lambda x: -(sum(x[1]["clean"].values())
                                  + sum(x[1]["confounded"].values())))
    for fam, t in fams:
        cl, cf = t["clean"], t["confounded"]
        if sum(cl.values()) + sum(cf.values()) < 50:
            continue
        A("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            fam, sum(cl.values()), *(cl[c] for c in CLASSES),
            sum(cf.values()), *(cf[c] for c in CLASSES)))
    A("")
    A("## Families: platform replication (named users, four-class)")
    A("")
    A("| family | fb n | fb + | fb − | rd n | rd + | rd − |")
    A("|---|---:|---:|---:|---:|---:|---:|")
    for fam, t in fams:
        fb, rd = t and fam_platform[fam]["facebook"], fam_platform[fam]["reddit"]
        if sum(fb.values()) + sum(rd.values()) < 50:
            continue
        A("| {} | {} | {} | {} | {} | {} | {} |".format(
            fam, sum(fb.values()), fb["positive"], fb["negative"],
            sum(rd.values()), rd["positive"], rd["negative"]))
    A("")
    A("## Causative agents (named users blaming; weakest extraction layer — see ledger)")
    A("")
    A("| agent | users | ongoing | tapering | stopped | unknown |")
    A("|---|---:|---:|---:|---:|---:|")
    for k, v in list(out["causative_top"].items())[:20]:
        s = v["status"]
        A("| `{}` | {} | {} | {} | {} | {} |".format(
            k, v["users"], s.get("ongoing", 0), s.get("tapering", 0),
            s.get("stopped", 0), s.get("unknown_or_not_stated", 0)))
    A("")
    A("## Dechallenge directions (author-stated only; NO phenotype classification)")
    A("")
    A("| agent | improved | worsened | unchanged | mixed | not_stated |")
    A("|---|---:|---:|---:|---:|---:|")
    for k, v in list(out["dechallenge_top"].items())[:20]:
        A("| `{}` | {} | {} | {} | {} | {} |".format(
            k, v.get("improved", 0), v.get("worsened", 0),
            v.get("unchanged", 0), v.get("mixed", 0), v.get("not_stated", 0)))
    A("")
    (REPO_ROOT / "pipeline" / "aggregate" / "ANALYSIS.md").write_text(
        "\n".join(L) + "\n", encoding="utf-8")

    print("profiles:", profiles)
    print("wrote analysis1.json +", str(REPO_ROOT / "pipeline/aggregate/ANALYSIS.md"))
    for fam, t in fams[:6]:
        cl, cf = t["clean"], t["confounded"]
        print("  {:<28} clean n={} (+{} -{})  confounded n={} (+{} -{})".format(
            fam, sum(cl.values()), cl["positive"], cl["negative"],
            sum(cf.values()), cf["positive"], cf["negative"]))


if __name__ == "__main__":
    main()
