#!/usr/bin/env python3
"""Analysis pass 2 - temporal structure, symptom buckets, non-drug modalities.

    python pipeline/aggregate/analysis2.py

HYPOTHESIS-LANE ONLY (OX_WORKING_SET.md). Aggregate numbers only in the
committed report; no user hashes, no profile free text (symptom strings are
reduced to keyword BUCKETS, never quoted).

1. TEMPORAL: timeline `month` integers only (text durations ignored - too
   messy to parse honestly). Per named profile: observed course horizon
   (max month), whether any `broke_it` is stated, and the month of the first
   entry whose `broke_it` is stated - split by CAUSATIVE COHORT (which family
   the profile's causative_agents fall in). The acute-vs-withdrawal course-
   length question, asked with counts and constraint 3 untouched.
2. SYMPTOMS: key_symptoms strings mapped to ~14 keyword buckets (documented
   regexes below; a string can hit several buckets; unmatched strings are
   counted as unbucketed, not dropped silently). Users per bucket +
   top co-occurring bucket pairs.
3. MODALITIES: the four-class table restricted to non-drug intervention keys
   (the prompt's modality vocabulary plus observed coins), one count per
   named user per key - the community's non-pharmacological repertoire.
"""

import collections
import datetime
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import (  # noqa: E402
    MODEL_SUFFIX, SOURCES, collapse, four_class)
from pipeline.aggregate.load_profiles import select_profiles  # noqa: E402
from pipeline.aggregate.class_map import FAMILIES  # noqa: E402
from pipeline.aggregate.load_profiles import load_dir  # noqa: E402
from pipeline.step0_identity import git_head_sha  # noqa: E402

# Causative cohorts: DA-blocking = antipsychotics + the antiemetic dopamine
# blockers that dominate the causative table; benzo = the withdrawal cohort.
COHORTS = {
    "dopamine blocker (antipsychotic/antiemetic)":
        set(FAMILIES["antipsychotic"]) | {"metoclopramide", "prochlorperazine",
                                          "droperidol"},
    "benzodiazepine (withdrawal cohort)": set(FAMILIES["benzodiazepine"]),
    "antidepressant": set(FAMILIES["antidepressant"]),
}

SYMPTOM_BUCKETS = {
    "inner restlessness/agitation": r"restless|agitat|inner (tension|vibrat|unrest)|can'?t (sit|be) still",
    "pacing/motor movement": r"pacing|pace|rocking|writh|constant movement|jerk|myoclon",
    "terror/fear/panic": r"terror|panic|fear|dread|impending doom",
    "suicidality": r"suicid|end (their|her|his|my) life|not want(ing)? to live|ideation",
    "sleep disruption": r"insomnia|sleep|nap|awake|waking",
    "burning/electric/vibration": r"burning|electric|vibrat|buzz|zaps|current",
    "depersonalization/derealization": r"depersonal|dereal|unreal|detach",
    "sensory sensitivity": r"sensitiv|hyperacusis|sound|light|noise|smell",
    "cognitive impairment": r"focus|concentrat|memory|think|cognit|brain fog",
    "appetite/GI": r"appetite|eat|nausea|stomach|gastro|weight",
    "cardiac sensations": r"heart|palpitat|chest",
    "muscle tension/pain": r"muscle|tension|pain|ache|cramp|spasm|rigid",
    "depression/anhedonia": r"depress|anhedon|hopeless|flat|joy",
    "crying/emotional lability": r"crying|weep|tearful|labil|rage|anger|irritab",
}
BUCKET_RES = {k: re.compile(v, re.I) for k, v in SYMPTOM_BUCKETS.items()}

MODALITY_KEYS = {
    "meditation", "mindfulness", "breathing exercises", "cold water immersion",
    "cold shower", "epsom salt bath", "sauna", "walking", "exercise",
    "stretching", "massage", "acupuncture", "hypnosis", "affirmations",
    "prayer", "peer support", "distraction", "behavioral activation",
    "dietary change", "journaling", "grounding", "music", "yoga",
    "lying down", "vibration plate", "medication timing", "car rides",
    "cold exposure", "swimming", "gardening",
}


def main():
    counters = collections.Counter()
    cohort_stats = collections.defaultdict(lambda: {
        "profiles": 0, "with_months": 0, "horizons": [], "broke_stated": 0,
        "broke_months": []})
    bucket_users = collections.Counter()
    pair_users = collections.Counter()
    unbucketed = 0
    total_symptom_strings = 0
    modality = collections.defaultdict(collections.Counter)
    profiles = 0

    for platform, path in SOURCES:
        for _h, f, _sfx in select_profiles(path, MODEL_SUFFIX):
            raw = json.loads(f.read_text(encoding="utf-8"))
            if raw.get("identity_scope") != "durable":
                continue
            profiles += 1

            # cohorts from causative_agents
            causes = {(c.get("name_normalized") or "").strip().lower()
                      for c in raw.get("causative_agents") or []
                      if isinstance(c, dict)}
            my_cohorts = [name for name, keys in COHORTS.items()
                          if causes & keys]

            months = []
            broke_months = []
            any_broke = False
            for t in raw.get("timeline") or []:
                if not isinstance(t, dict):
                    continue
                m = t.get("month")
                if isinstance(m, int) and 0 <= m <= 600:
                    months.append(m)
                b = t.get("broke_it")
                if isinstance(b, str) and b.strip() and b != "not_stated":
                    any_broke = True
                    if isinstance(m, int) and 0 <= m <= 600:
                        broke_months.append(m)
            for name in my_cohorts:
                st = cohort_stats[name]
                st["profiles"] += 1
                if months:
                    st["with_months"] += 1
                    st["horizons"].append(max(months))
                if any_broke:
                    st["broke_stated"] += 1
                if broke_months:
                    st["broke_months"].append(min(broke_months))

            # symptom buckets
            hit = set()
            for s in raw.get("key_symptoms") or []:
                if not isinstance(s, dict):
                    continue
                text = s.get("symptom") or ""
                total_symptom_strings += 1
                matched = False
                for bucket, rx in BUCKET_RES.items():
                    if rx.search(text):
                        hit.add(bucket)
                        matched = True
                if not matched:
                    unbucketed += 1
            for b in hit:
                bucket_users[b] += 1
            for a in sorted(hit):
                for b in sorted(hit):
                    if a < b:
                        pair_users[(a, b)] += 1

    # modalities via the strict loader (four-class discipline)
    for platform, path in SOURCES:
        for rec in load_dir(path, MODEL_SUFFIX, counters):
            if rec["identity_scope"] != "durable":
                continue
            by_key = collections.defaultdict(list)
            for e in rec["interventions"]:
                if e["key"] in MODALITY_KEYS:
                    by_key[e["key"]].append(four_class(e["outcome_class"]))
            for key, classes in by_key.items():
                cls, _ = collapse(classes)
                modality[key][cls] += 1

    def med(xs):
        xs = sorted(xs)
        return xs[len(xs) // 2] if xs else None

    meta = {
        "lane": "HYPOTHESIS - Ox working set (OX_WORKING_SET.md)",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc)
        .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_commit": git_head_sha(REPO_ROOT),
        "named_profiles": profiles,
        "symptom_strings": total_symptom_strings,
        "symptom_strings_unbucketed": unbucketed,
        "notes": [
            "temporal uses integer timeline months only; text durations ignored",
            "symptom buckets are documented keyword regexes over paraphrases - "
            "coarse by design; cross-bucket keyword collisions possible",
            "no ranking, no signal language",
        ],
    }
    out = {
        "meta": meta,
        "cohort_temporal": {
            name: {
                "profiles": st["profiles"],
                "with_month_data": st["with_months"],
                "median_observed_horizon_months": med(st["horizons"]),
                "broke_it_stated": st["broke_stated"],
                "median_month_at_first_broke": med(st["broke_months"]),
                "n_broke_month_data": len(st["broke_months"]),
            } for name, st in cohort_stats.items()
        },
        "symptom_buckets": dict(bucket_users.most_common()),
        "symptom_pairs_top": [
            {"pair": list(p), "users": n} for p, n in pair_users.most_common(20)],
        "modalities": {k: dict(v) for k, v in
                       sorted(modality.items(),
                              key=lambda x: -sum(x[1].values()))},
    }
    agg = REPO_ROOT / "data" / "processed" / "aggregates"
    agg.mkdir(parents=True, exist_ok=True)
    (agg / "analysis2.json").write_text(json.dumps(out, indent=1) + "\n",
                                        encoding="utf-8")

    L = []
    A = L.append
    A("# Analysis pass 2 — temporal cohorts, symptom buckets, non-drug modalities")
    A("")
    A("**HYPOTHESIS LANE.** Generated by `pipeline/aggregate/analysis2.py`;")
    A("counts only; caveats in `aggregates/analysis2.json` meta (temporal uses")
    A("integer months only; symptom buckets are coarse keyword regexes over")
    A("paraphrases; no ranking).")
    A("")
    A("## Course structure by causative cohort (named users)")
    A("")
    A("**Read with care:** 'observed horizon' is the span of the user's own")
    A("narrative months, NOT illness duration — longer sufferers post longer")
    A("and later (community-tenure and survivorship confounds), and cohorts")
    A("differ in who finds these communities at all. The cross-cohort")
    A("difference is a hypothesis about course length, not a measurement of it.")
    A("")
    A("| cohort | profiles | with month data | median observed horizon (mo) | broke_it stated | median month at first broke_it |")
    A("|---|---:|---:|---:|---:|---:|")
    for name, st in out["cohort_temporal"].items():
        A("| {} | {} | {} | {} | {} | {} |".format(
            name, st["profiles"], st["with_month_data"],
            st["median_observed_horizon_months"], st["broke_it_stated"],
            st["median_month_at_first_broke"]))
    A("")
    A("## Symptom buckets (named users; keyword-bucketed paraphrases)")
    A("")
    A("| bucket | users |")
    A("|---|---:|")
    for b, n in out["symptom_buckets"].items():
        A("| {} | {} |".format(b, n))
    A("")
    A("Top co-occurring pairs (users reporting both):")
    A("")
    for row in out["symptom_pairs_top"][:12]:
        A("- {} + {} — {}".format(row["pair"][0], row["pair"][1], row["users"]))
    A("")
    A("## Non-drug modalities (four-class, one count per named user)")
    A("")
    A("**Read with care:** negatives are near-zero across this whole table —")
    A("textbook reporting bias (nobody posts that walking failed them; cheap")
    A("self-directed practices are reported when they helped). These rows")
    A("describe the community's repertoire and its self-reported experience,")
    A("not comparative effectiveness of any kind.")
    A("")
    A("| modality | n | pos | neg | neutral | indet |")
    A("|---|---:|---:|---:|---:|---:|")
    for k, v in out["modalities"].items():
        n = sum(v.values())
        if n < 10:
            continue
        A("| `{}` | {} | {} | {} | {} | {} |".format(
            k, n, v.get("positive", 0), v.get("negative", 0),
            v.get("neutral", 0), v.get("indeterminate", 0)))
    A("")
    (REPO_ROOT / "pipeline" / "aggregate" / "ANALYSIS2.md").write_text(
        "\n".join(L) + "\n", encoding="utf-8")
    print("named profiles:", profiles)
    print(json.dumps(out["cohort_temporal"], indent=1))
    print("top buckets:", list(out["symptom_buckets"].items())[:6])
    print("wrote analysis2.json + ANALYSIS2.md")


if __name__ == "__main__":
    main()
