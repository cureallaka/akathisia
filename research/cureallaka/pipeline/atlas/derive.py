#!/usr/bin/env python3
"""Atlas derivation - the P0 run over the working set (plan s8).

    python pipeline/atlas/derive.py                 # full run (~2 min CPU; 108 s measured 2026-09-19)
    python pipeline/atlas/derive.py --quick         # no embedding, no bootstraps
    python pipeline/atlas/derive.py --seeds 0,1,2 --bootstrap 30

Reads: feature rows from pipeline/atlas/features.py (never profile text),
phenotype labels from data/processed/phenotype/user_patterns.json.
Writes: data/processed/atlas/atlas_v1.json (gitignored - it carries user
hashes for the owner-local viewer) and pipeline/atlas/PARAMS.md (tracked -
the locked parameter record for the run, constraint 6; counts and parameters
only, no hashes).

Views, in the OpenEvidence-revised priority order (plan s11):
  coverage         #8  built first; every other view links back to it
  case_series      #6  the scientific core: within-person dechallenge /
                       rechallenge per agent, N-of-1 repeats
  matrix           #1  treatment x stratum four-class denominators, run
                       nine ways (all / unconfounded / confounded /
                       platform:facebook / platform:reddit / reporter:self /
                       reporter:caregiver / platform x unconfounded cross
                       runs), Dirichlet-multinomial partial pooling
  constellation    #2  UMAP on Jaccard -> 10-D -> HDBSCAN; 2-D for display
                       only; seed stability; dual-arm replicate check
  descriptors      #4  symptom + predisposition buckets: PMI and an Ising /
                       eLasso conditional-dependence network with bootstrap
                       edge stability
  differential     #7  recast: within-case co-report association
                       (Fisher + BH-FDR), no risk language
  temporal         #3  what the month-anchored timelines can support
  itemsets         #5  co-trial itemsets; sequences declared INSUFFICIENT

HYPOTHESIS LANE throughout (OX_WORKING_SET.md). Nothing here ranks, nothing
here upgrades a tier, and every intervention cell carries all four classes.
"""

import argparse
import collections
import datetime
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import collapse  # noqa: E402
from pipeline.aggregate.analysis2 import COHORTS, SYMPTOM_BUCKETS  # noqa: E402
from pipeline.aggregate.class_map import FAMILIES, FAMILY_NOTES  # noqa: E402
from pipeline.atlas import features as F  # noqa: E402
from pipeline.step0_identity import git_head_sha  # noqa: E402

ATLAS_VERSION = "atlas/1.0.0"
FOUR = ("positive", "negative", "neutral", "indeterminate")
LABELS = ("UNCLASSIFIABLE", "CHRONIC", "ACUTE", "WITHDRAWAL", "TARDIVE",
          "TARDIVE+CHRONIC")
PATTERNS = ("NO_ANCHOR", "ACUTE_PATTERN", "REMOVAL_WORSENED_PATTERN",
            "PERSISTENT_PATTERN", "CONFLICTING")
DIRS = ("improved", "worsened", "unchanged", "mixed", "not_stated")
RESP = ("improved", "worsened", "tolerated", "unclear", "not_stated")

# Every number that shapes a reported figure lives here and is hashed into
# PARAMS.md. Changing one is a versioned pipeline-parameter change.
PARAMS = {
    "atlas_version": ATLAS_VERSION,
    "features_version": F.PARAMS_VERSION,
    "power_bar_bounded_named_users": 500,     # constraint 7, bounded subset
    "power_bar_pooled_named_users": 5000,     # constraint 7, pooled/unbounded
    "min_stated_per_cell": 25,                # stratum-cell suppression floor
    "matrix_min_named_users_row": 50,         # key rows carried in the matrix
    "case_series_min_named_users": 25,        # agents carried in case series
    "dirichlet_kappa_clip": [2.0, 50.0],      # concentration bounds (empirical Bayes)
    "dirichlet_kappa_fit_min_n": 50,          # keys used to fit kappa
    "credible_interval": 0.95,
    "umap_n_neighbors": 30,
    "umap_min_dist": 0.0,
    "umap_metric": "jaccard",
    "umap_cluster_dims": 10,
    "umap_display_dims": 2,
    "hdbscan_min_cluster_size": 150,
    "hdbscan_min_samples": 20,
    "stability_seeds": [0, 1, 2],
    "descriptor_log_odds_top": 15,
    "descriptor_min_in_cluster": 10,
    "elasso_c_grid": [0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0],
    "elasso_ebic_gamma": 0.25,
    "elasso_bootstrap": 30,
    "elasso_stable_threshold": 0.75,
    "elasso_knife_edge_margin": 0.02,
    "differential_min_co_reports": 10,
    "fdr_q": 0.05,
    "itemset_top_keys": 40,
    "temporal_months_grid": [0, 1, 2, 3, 6, 9, 12, 18, 24, 36, 48, 60],
}

LANE = ("HYPOTHESIS - Ox working set (pipeline/extract/OX_WORKING_SET.md); "
        "not evidence, not publishable, not graph-promotable. Aggregates "
        "only; one count per user per key; four classes always; no ranking.")


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def wilson(k, n, z=1.959964):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def bh_fdr(pvals):
    """Benjamini-Hochberg q-values, same order as input."""
    m = len(pvals)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvals[i])
    q = [0.0] * m
    prev = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        val = min(prev, pvals[i] * m / rank)
        q[i] = val
        prev = val
    return q


def power_lane(named):
    if named >= PARAMS["power_bar_pooled_named_users"]:
        return "POWERED_POOLED"
    if named >= PARAMS["power_bar_bounded_named_users"]:
        return "POWERED_BOUNDED"
    return "UNDERPOWERED"


def load_labels():
    path = REPO_ROOT / "data" / "processed" / "phenotype" / "user_patterns.json"
    if not path.exists():
        raise SystemExit("missing {} - run phenotype_classifier/classify.py".format(path))
    payload = json.loads(path.read_text(encoding="utf-8"))
    return ({r["user_hash"]: (r["released_label"], r["pattern"]) for r in payload["users"]},
            payload.get("meta", {}))


def attach_labels(rows, labels):
    missing = 0
    for r in rows:
        if r["identity_scope"] != "durable":
            r["label"], r["pattern"] = "THREAD_SCOPED", "THREAD_SCOPED"
            continue
        lp = labels.get(r["user_hash"])
        if lp is None:
            missing += 1
            r["label"], r["pattern"] = "UNCLASSIFIABLE", "NO_ANCHOR"
        else:
            r["label"], r["pattern"] = lp
    return missing


# ---------------------------------------------------------------------------
# #8 coverage / honesty
# ---------------------------------------------------------------------------

def quantiles(xs, qs=(0.1, 0.25, 0.5, 0.75, 0.9)):
    if not xs:
        return None
    a = np.asarray(sorted(xs), dtype=float)
    return {str(q): float(np.quantile(a, q)) for q in qs}


def jaccard(a, b):
    a, b = set(a), set(b)
    if not a and not b:
        return None
    return len(a & b) / len(a | b)


def coverage(rows, pairs, counters, label_meta):
    named = [r for r in rows if r["identity_scope"] == "durable"]
    out = {"lane": LANE}
    C = collections.Counter
    out["population"] = {
        "profiles": len(rows),
        "durable": len(named),
        "thread_scoped": len(rows) - len(named),
        "platform": dict(C(r["platform"] for r in rows)),
        "platform_x_scope": {"{}/{}".format(p, s): n for (p, s), n in
                             C((r["platform"], r["identity_scope"]) for r in rows).items()},
        "reporter_type": dict(C(r["reporter_type"] for r in rows)),
        "extractor": dict(C(r["extractor"] for r in rows)),
        "anchor_bearing_profiles": sum(1 for r in rows if r["anchor_bearing"]),
        "profiles_with_causative_agents": sum(1 for r in rows if r["causative_keys"]),
        "loader_counters": dict(counters),
    }
    comp = C(r["completeness"] for r in rows)
    out["completeness"] = {
        "histogram": {str(k): comp.get(k, 0) for k in range(8)},
        "empty_profiles": comp.get(0, 0),
        "empty_share": round(comp.get(0, 0) / len(rows), 4),
        "empty_by_platform_scope": {
            "{}/{}".format(p, s): n for (p, s), n in
            C((r["platform"], r["identity_scope"]) for r in rows if r["completeness"] == 0).items()},
        "array_populated": {arr: sum(1 for r in rows if _has(r, arr)) for arr in F.CONTENT_ARRAYS},
    }
    # field-level enum distributions - not_stated is a first-class value
    ints = [e for r in rows for e in r["interventions"]]
    dech = [d for r in rows for d in r["dechallenges"]]
    anchors = [a for r in rows for a in r["anchors"]]
    expo = [x for r in rows for x in r["exposures"]]
    out["fields"] = {
        "interventions": {
            "entries": len(ints),
            "outcome_class": dict(C(e["outcome_class"] for e in ints)),
            "four_class": dict(C(e["four"] for e in ints)),
            "status_at_time": dict(C(e["status"] for e in ints)),
            "confounded_by_dechallenge": dict(C(e["confounded"] for e in ints)),
            "unnormalized": sum(1 for e in ints if e["key"] == F.UNNORMALIZED),
        },
        "dechallenge_events": {
            "entries": len(dech),
            "type": dict(C(d["type"] for d in dech)),
            "direction": dict(C(d["direction"] for d in dech)),
            "causative_linked": dict(C(d["causative_linked"] for d in dech)),
            "direction_by_platform": {
                p: dict(C(d["direction"] for r in rows if r["platform"] == p
                          for d in r["dechallenges"])) for p in ("facebook", "reddit")},
        },
        "causative_anchors": {
            "entries": len(anchors),
            "onset_context": dict(C(a["onset_context"] for a in anchors)),
            "onset_latency_class": dict(C(a["latency"] for a in anchors)),
            "course_after_stopping": dict(C(a["course"] for a in anchors)),
            "status_current": dict(C(a["status_current"] for a in anchors)),
            "cessation_method": dict(C(a["cessation_method"] for a in anchors)),
        },
        "exposure_reports": {
            "entries": len(expo),
            "akathisia_response": dict(C(x["response"] for x in expo)),
        },
        "timeline": {
            "profiles_with_entries": sum(1 for r in rows if r["timeline"]["n_entries"]),
            "profiles_with_month_integers": sum(1 for r in rows if r["timeline"]["months"]),
            "profiles_with_severity_numbers": sum(1 for r in rows if r["timeline"]["n_severity"]),
            "profiles_with_wave_or_window": sum(1 for r in rows if r["timeline"]["waves"] or r["timeline"]["windows"]),
            "profiles_with_broke_it_stated": sum(1 for r in rows if r["timeline"]["broke_it_stated"]),
            "onset_to_first_post_stated": sum(1 for r in rows if r["onset_to_first_post_stated"]),
        },
        "symptoms": {
            "strings": sum(r["n_symptom_strings"] for r in rows),
            "unbucketed_strings": sum(r["n_symptom_unbucketed"] for r in rows),
            "profiles_with_any": sum(1 for r in rows if r["n_symptom_strings"]),
            "profiles_with_bucket_hit": sum(1 for r in rows if r["symptom_buckets"]),
        },
        "predispositions": {
            "strings": sum(r["n_predisposition_strings"] for r in rows),
            "unbucketed_strings": sum(r["n_predisposition_unbucketed"] for r in rows),
            "profiles_with_any": sum(1 for r in rows if r["n_predisposition_strings"]),
            "profiles_with_bucket_hit": sum(1 for r in rows if r["predisposition_buckets"]),
        },
    }
    conf = [r["confidence"] for r in rows if r["confidence"] is not None]
    hist = C(min(int(c * 10), 9) for c in conf)
    out["confidence"] = {"n": len(conf),
                         "histogram_tenths": {"{:.1f}".format(k / 10): hist.get(k, 0) for k in range(10)},
                         "quantiles": quantiles(conf)}
    out["n_items"] = {
        "durable": quantiles([r["n_items"] for r in named if r["n_items"] is not None]),
        "thread_scoped": quantiles([r["n_items"] for r in rows
                                    if r["identity_scope"] != "durable" and r["n_items"] is not None]),
        "missing_index_rows": sum(1 for r in rows if r["n_items"] is None),
    }
    # MNAR probe: does verbosity predict what gets stated?
    probe = []
    xs = sorted((r for r in named if r["n_items"] is not None and r["interventions"]),
                key=lambda r: r["n_items"])
    if xs:
        k = 5
        for i in range(k):
            chunk = xs[i * len(xs) // k:(i + 1) * len(xs) // k]
            ents = [e for r in chunk for e in r["interventions"]]
            probe.append({
                "quintile": i + 1,
                "users": len(chunk),
                "n_items_range": [chunk[0]["n_items"], chunk[-1]["n_items"]],
                "outcome_not_stated_share": round(sum(1 for e in ents if e["outcome_class"] == "not_stated") / max(1, len(ents)), 4),
                "status_not_stated_share": round(sum(1 for e in ents if e["status"] == "not_stated") / max(1, len(ents)), 4),
                "mean_completeness": round(sum(r["completeness"] for r in chunk) / len(chunk), 3),
                "interventions_per_user": round(len(ents) / len(chunk), 3),
            })
    out["missingness"] = {
        "mechanism_statement": (
            "Almost certainly MNAR: people report what is salient or negative, "
            "and recovered people stop posting. Nothing in this corpus can test "
            "that directly; the quintile probe below shows how much of what is "
            "stated tracks how much a user wrote (a MAR-on-verbosity component), "
            "which is the part that IS measurable."),
        "verbosity_probe_named_users_with_interventions": probe,
    }
    # dual-arm agreement (model + prompt version together)
    agree = collections.defaultdict(list)
    shared_outcome = [0, 0, 0]  # shared keys, exact outcome agree, four-class agree
    shared_dir = [0, 0]
    for a, b in pairs:
        agree["feature_jaccard"].append(jaccard(a["features"], b["features"]))
        ka, kb = {e["key"] for e in a["interventions"]}, {e["key"] for e in b["interventions"]}
        agree["intervention_key_jaccard"].append(jaccard(ka, kb))
        oa = {e["key"]: e for e in a["interventions"]}
        ob = {e["key"]: e for e in b["interventions"]}
        for key in ka & kb:
            shared_outcome[0] += 1
            shared_outcome[1] += oa[key]["outcome_class"] == ob[key]["outcome_class"]
            shared_outcome[2] += oa[key]["four"] == ob[key]["four"]
        da = {(d["key"], d["type"]): d["direction"] for d in a["dechallenges"]}
        db = {(d["key"], d["type"]): d["direction"] for d in b["dechallenges"]}
        agree["dechallenge_key_jaccard"].append(jaccard(da, db))
        for key in set(da) & set(db):
            shared_dir[0] += 1
            shared_dir[1] += da[key] == db[key]
        agree["causative_key_jaccard"].append(jaccard(a["causative_keys"], b["causative_keys"]))
        agree["symptom_bucket_jaccard"].append(jaccard(a["symptom_buckets"], b["symptom_buckets"]))
        agree["predisposition_bucket_jaccard"].append(jaccard(a["predisposition_buckets"], b["predisposition_buckets"]))
        agree["completeness_equal"].append(1.0 if a["completeness"] == b["completeness"] else 0.0)

    def summ(xs):
        xs = [x for x in xs if x is not None]
        return {"n": len(xs), "mean": round(float(np.mean(xs)), 4) if xs else None,
                "median": round(float(np.median(xs)), 4) if xs else None}
    out["dual_arm_agreement"] = {
        "what": ("1,956 users carry both a z-ai/glm-5.3-flash v0.6.0 profile (selected) "
                 "and a stale stealth_ox-alpha v0.5.0 profile. Agreement here mixes "
                 "model and prompt-version disagreement; it is a replicate check, "
                 "not a model comparison."),
        "pairs": len(pairs),
        "by_platform": dict(C(a["platform"] for a, _ in pairs)),
        **{k: summ(v) for k, v in agree.items()},
        "shared_intervention_keys": shared_outcome[0],
        "outcome_class_exact_agreement": round(shared_outcome[1] / shared_outcome[0], 4) if shared_outcome[0] else None,
        "four_class_agreement": round(shared_outcome[2] / shared_outcome[0], 4) if shared_outcome[0] else None,
        "shared_dechallenge_events": shared_dir[0],
        "direction_agreement": round(shared_dir[1] / shared_dir[0], 4) if shared_dir[0] else None,
    }
    # power prevalence
    per_key_named = C()
    per_fam_named = C()
    for r in named:
        keys = {e["key"] for e in r["interventions"]}
        fams = {f for e in r["interventions"] for f in e["families"]}
        for k in keys:
            per_key_named[k] += 1
        for f in fams:
            per_fam_named[f] += 1
    reports = sum(per_key_named.values())
    out["power"] = {
        "intervention_keys": len(per_key_named),
        "keys_at_bounded_bar": sum(1 for v in per_key_named.values() if v >= PARAMS["power_bar_bounded_named_users"]),
        "keys_at_pooled_bar": sum(1 for v in per_key_named.values() if v >= PARAMS["power_bar_pooled_named_users"]),
        "share_of_user_reports_in_bounded_powered_keys": round(
            sum(v for v in per_key_named.values() if v >= PARAMS["power_bar_bounded_named_users"]) / max(1, reports), 4),
        "families": len(per_fam_named),
        "families_at_bounded_bar": sum(1 for v in per_fam_named.values() if v >= PARAMS["power_bar_bounded_named_users"]),
        "families_at_pooled_bar": sum(1 for v in per_fam_named.values() if v >= PARAMS["power_bar_pooled_named_users"]),
        "open_owner_call": ("does the all-comers table count as pooled/unbounded "
                            "(5,000 bar) rather than bounded (500)? Both readings are "
                            "rendered until the maintainer rules."),
    }
    out["phenotype"] = {
        "classifier_lane": label_meta.get("lane"),
        "classifier": label_meta.get("classifier"),
        "label_distribution_named": dict(C(r["label"] for r in named)),
        "pattern_distribution_named": dict(C(r["pattern"] for r in named)),
        "unclassifiable_share_named": round(sum(1 for r in named if r["label"] == "UNCLASSIFIABLE") / max(1, len(named)), 4),
    }
    # negative-control exposures (plan s11 addition b)
    per = collections.defaultdict(lambda: {"named": C(), "anon": C()})
    for r in rows:
        scope = "named" if r["identity_scope"] == "durable" else "anon"
        seen = collections.defaultdict(set)
        for x in r["exposures"]:
            seen[x["key"]].add(x["response"])
        for k, vals in seen.items():
            per[k][scope][vals.pop() if len(vals) == 1 else "unclear"] += 1
    tot = C()
    for k, t in per.items():
        tot.update(t["named"])
    ex_rows = []
    for k, t in per.items():
        n = sum(t["named"].values())
        if n >= PARAMS["case_series_min_named_users"]:
            ex_rows.append({"key": k, "named_users": n, **{c: t["named"][c] for c in RESP},
                            "anon_users": sum(t["anon"].values())})
    ex_rows.sort(key=lambda x: -x["named_users"])
    stated = tot["improved"] + tot["worsened"] + tot["tolerated"]
    out["negative_control_exposures"] = {
        "what": ("exposure_reports are substances NOT taken for akathisia. The share "
                 "reported as tolerated vs worsened is a built-in calibration of "
                 "reporting/negativity bias, not an effect of anything."),
        "named_user_responses_total": dict(tot),
        "tolerated_share_of_stated": round(tot["tolerated"] / stated, 4) if stated else None,
        "worsened_share_of_stated": round(tot["worsened"] / stated, 4) if stated else None,
        "rows": ex_rows,
    }
    out["documented_defects"] = {
        "source": "pipeline/extract/OX_WORKING_SET.md (measured 2026-08-25/26)",
        "verbatim_overlap_profiles": {"facebook": "955 of 8,257 (12%)", "reddit": "723 of 3,538 (20%)"},
        "cross_model_agreement_v050": {
            "interventions_entity_match": {"reddit": 0.619, "facebook": 0.571},
            "dechallenge_entity_match": {"reddit": 0.882, "facebook": 0.533},
            "outcome_class_disagreement": {"reddit": 0.308, "facebook": 0.272},
            "confounded_flag_disagreement": {"reddit": 0.038, "facebook": 0.467},
            "dechallenge_direction_disagreement": {"reddit": 0.235, "facebook": 0.640},
        },
        "reading": ("Facebook confounder flags and dechallenge directions are "
                    "low-agreement fields; any view leaning on them is fragile "
                    "until its users are verified with the pinned model."),
    }
    return out


def _has(row, arr):
    if arr == "causative_agents":
        return bool(row["causative_keys"])
    if arr == "timeline":
        return row["timeline"]["n_entries"] > 0
    if arr == "dechallenge_events":
        return bool(row["dechallenges"])
    if arr == "interventions_tried":
        return bool(row["interventions"])
    if arr == "exposure_reports":
        return bool(row["exposures"])
    if arr == "key_symptoms":
        return row["n_symptom_strings"] > 0
    if arr == "predisposition_mentions":
        return row["n_predisposition_strings"] > 0
    return False


# ---------------------------------------------------------------------------
# #6 case series - within-person dechallenge / rechallenge per agent
# ---------------------------------------------------------------------------

def case_series(rows):
    C = collections.Counter
    named = [r for r in rows if r["identity_scope"] == "durable"]
    per_agent = collections.defaultdict(lambda: {
        "users": set(), "anon_users": set(),
        "type_dir": C(),             # (type, direction) user-level, named
        "removal_dir": C(),          # removal-type events collapsed per user
        "reinstatement_dir": C(),
        "linked_events": 0, "events": 0,
        "positive_rechallenge_users": 0, "mirror_rechallenge_users": 0,
        "reinstatement_users": 0, "repeat_removal_users": 0,
        "both_removal_and_reinstatement_users": 0,
        "removal_dir_by_platform": collections.defaultdict(C),
        "removal_dir_by_cointervention": collections.defaultdict(C),
        "families": set(),
    })
    # Distinct named users across ALL agents (floor or not). The per-agent
    # counters below, summed, would count a user positive on two agents
    # twice; these sets do not (plan s13.1 item 2).
    distinct = {"positive": set(), "mirror": set(), "repeat": set(),
                "both": set(), "reinstatement": set()}
    for r in rows:
        scope_named = r["identity_scope"] == "durable"
        by_key = collections.defaultdict(list)
        for d in r["dechallenges"]:
            by_key[d["key"]].append(d)
        has_int = bool(r["interventions"])
        has_conf = any(e["confounded"] for e in r["interventions"])
        co_stratum = ("no_interventions_reported" if not has_int else
                      "interventions_with_confounded_flag" if has_conf else
                      "interventions_none_confounded")
        for key, evs in by_key.items():
            A = per_agent[key]
            A["families"].update(f for d in evs for f in d["families"])
            if not scope_named:
                A["anon_users"].add(r["user_hash"])
                continue
            A["users"].add(r["user_hash"])
            A["events"] += len(evs)
            A["linked_events"] += sum(1 for d in evs if d["causative_linked"])
            tdir = collections.defaultdict(set)
            for d in evs:
                tdir[d["type"]].add(d["direction"])
            for t, ds in tdir.items():
                A["type_dir"][(t, ds.copy().pop() if len(ds) == 1 else "mixed")] += 1
            removals = [d for d in evs if d["type"] in F.REMOVAL_TYPES]
            reins = [d for d in evs if d["type"] == "reinstatement"]
            rdirs = {d["direction"] for d in removals}
            idirs = {d["direction"] for d in reins}
            if removals:
                rd = rdirs.pop() if len(rdirs) == 1 else "mixed"
                A["removal_dir"][rd] += 1
                A["removal_dir_by_platform"][r["platform"]][rd] += 1
                A["removal_dir_by_cointervention"][co_stratum][rd] += 1
            if reins:
                A["reinstatement_users"] += 1
                distinct["reinstatement"].add(r["user_hash"])
                A["reinstatement_dir"][idirs.copy().pop() if len(idirs) == 1 else "mixed"] += 1
            if removals and reins:
                A["both_removal_and_reinstatement_users"] += 1
                distinct["both"].add(r["user_hash"])
                rset = {d["direction"] for d in removals}
                iset = {d["direction"] for d in reins}
                if "improved" in rset and "worsened" in iset:
                    A["positive_rechallenge_users"] += 1
                    distinct["positive"].add(r["user_hash"])
                if "worsened" in rset and "improved" in iset:
                    A["mirror_rechallenge_users"] += 1
                    distinct["mirror"].add(r["user_hash"])
            if len(removals) >= 2:
                A["repeat_removal_users"] += 1
                distinct["repeat"].add(r["user_hash"])
    agents = []
    for key, A in per_agent.items():
        n = len(A["users"])
        if n < PARAMS["case_series_min_named_users"]:
            continue
        td = collections.defaultdict(dict)
        for (t, d), c in A["type_dir"].items():
            td[t][d] = c
        agents.append({
            "key": key,
            "families": sorted(A["families"]),
            "named_users": n,
            "anon_users": len(A["anon_users"]),
            "events_named": A["events"],
            "causative_linked_event_share": round(A["linked_events"] / A["events"], 4) if A["events"] else None,
            "type_x_direction": {t: {d: td[t].get(d, 0) for d in DIRS + ("mixed",)} for t in td},
            "removal_direction": {d: A["removal_dir"].get(d, 0) for d in DIRS},
            "removal_direction_not_stated_share": round(A["removal_dir"].get("not_stated", 0) / max(1, sum(A["removal_dir"].values())), 4),
            "reinstatement_users": A["reinstatement_users"],
            "reinstatement_direction": {d: A["reinstatement_dir"].get(d, 0) for d in DIRS},
            "both_removal_and_reinstatement_users": A["both_removal_and_reinstatement_users"],
            "positive_rechallenge_users": A["positive_rechallenge_users"],
            "mirror_rechallenge_users": A["mirror_rechallenge_users"],
            "repeat_removal_users": A["repeat_removal_users"],
            "removal_direction_by_platform": {p: {d: c.get(d, 0) for d in DIRS}
                                              for p, c in A["removal_dir_by_platform"].items()},
            "removal_direction_by_cointervention_proxy": {
                s: {d: c.get(d, 0) for d in DIRS}
                for s, c in A["removal_dir_by_cointervention"].items()},
            "power": power_lane(n),
        })
    agents.sort(key=lambda a: -a["named_users"])
    totals = {
        "named_users_with_any_dechallenge": sum(1 for r in named if r["dechallenges"]),
        "named_users_with_reinstatement": sum(1 for r in named if any(d["type"] == "reinstatement" for d in r["dechallenges"])),
        # distinct named users, any agent, floor or not (plan s13.1 item 2)
        "distinct_users_positive_rechallenge": len(distinct["positive"]),
        "distinct_users_mirror_rechallenge": len(distinct["mirror"]),
        "distinct_users_repeat_removal": len(distinct["repeat"]),
        "distinct_users_removal_and_reinstatement_same_agent": len(distinct["both"]),
        # per-agent sums over the agents carried in the table; a user positive
        # on two agents counts twice here - kept only as the column totals
        "per_agent_sums_over_carried_agents": {
            "positive_rechallenge": sum(a["positive_rechallenge_users"] for a in agents),
            "mirror_rechallenge": sum(a["mirror_rechallenge_users"] for a in agents),
            "repeat_removal": sum(a["repeat_removal_users"] for a in agents),
        },
        "pattern_layer_named": dict(C(r["pattern"] for r in named)),
    }
    return {
        "lane": LANE,
        "what": ("Within-person dechallenge/rechallenge per agent, one count per named "
                 "user per agent. Positive rechallenge = removal->improved AND "
                 "reinstatement->worsened on the same agent in the same user - the "
                 "strongest single causality signal available here and the acute-vs-"
                 "tardive discriminator (constraint 3). Mirror = the withdrawal/tardive "
                 "side. Repeat removal = >=2 removal-type events on one agent, the N-of-1 "
                 "replication candidates. Directions are author-stated enums only."),
        "insufficient": {
            "risk_window_case_crossover": (
                "INSUFFICIENT - the schema carries no event timestamps, so a risk-window "
                "case-crossover / self-controlled case series with defined windows "
                "cannot be computed. What is shown is the per-user direction ledger."),
            "co_intervention_clean_events": (
                "INSUFFICIENT for the strict definition (no co-timing between "
                "dechallenge events and treatment trials in the schema). The proxy "
                "strata split users by whether they report any treatment trial and "
                "whether any trial carries confounded_by_dechallenge."),
            "protopathic_bias": (
                "Not testable here: a drug started for prodromal restlessness that is "
                "later blamed for akathisia is indistinguishable from a true cause."),
        },
        "facebook_flag": "dechallenge direction is a low-agreement field on Facebook (64% cross-model disagreement at v0.5.0, 34.8% at v0.5.1); the platform split is shown so the reader can see how much of each row rests on it.",
        "totals": totals,
        "agents": agents,
    }


# ---------------------------------------------------------------------------
# #1 matrix - treatment x stratum, nine runs, Dirichlet-multinomial pooling
# ---------------------------------------------------------------------------

def fit_kappa(cells, base):
    """Method-of-moments Dirichlet concentration from per-key four-class
    proportions (keys with n >= fit_min_n). Excess between-key variance over
    the binomial expectation is attributed to the Dirichlet prior."""
    ks = []
    for k in range(4):
        m = base[k]
        if m <= 0 or m >= 1:
            continue
        ps, ns = [], []
        for counts in cells:
            n = sum(counts)
            if n >= PARAMS["dirichlet_kappa_fit_min_n"]:
                ps.append(counts[k] / n)
                ns.append(n)
        if len(ps) < 3:
            continue
        var = float(np.var(ps, ddof=1))
        within = float(np.mean([m * (1 - m) / n for n in ns]))
        excess = var - within
        if excess <= 0:
            ks.append(PARAMS["dirichlet_kappa_clip"][1])
        else:
            ks.append(m * (1 - m) / excess - 1)
    lo, hi = PARAMS["dirichlet_kappa_clip"]
    if not ks:
        return hi
    return float(min(hi, max(lo, np.median(ks))))


def posterior(counts, alpha):
    from scipy.stats import beta as beta_dist
    n = sum(counts)
    a0 = sum(alpha)
    q = (1 - PARAMS["credible_interval"]) / 2
    out = {}
    for i, cls in enumerate(FOUR):
        a = alpha[i] + counts[i]
        b = a0 - alpha[i] + n - counts[i]
        out[cls] = {"mean": round(a / (a + b), 4),
                    "cri": [round(float(beta_dist.ppf(q, a, b)), 4),
                            round(float(beta_dist.ppf(1 - q, a, b)), 4)]}
    return out


def matrix(rows):
    named = [r for r in rows if r["identity_scope"] == "durable"]
    # runs: (row_predicate | None, event_predicate). Row predicates scope the run
    # to a subset of profiles (e.g. one platform); event predicates scope reports.
    runs = {
        "all": (None, lambda e: True),
        "unconfounded": (None, lambda e: not e["confounded"]),
        "confounded": (None, lambda e: e["confounded"]),
        "platform:facebook": (lambda r: r["platform"] == "facebook", lambda e: True),
        "platform:reddit": (lambda r: r["platform"] == "reddit", lambda e: True),
        "reporter:self": (lambda r: r["reporter_type"] == "self", lambda e: True),
        "reporter:caregiver": (lambda r: r["reporter_type"] == "caregiver", lambda e: True),
        # cross runs: platform x dechallenge-confounding, so a platform difference
        # can be tested for survival after removing confounded reports
        "platform:facebook:unconfounded": (lambda r: r["platform"] == "facebook", lambda e: not e["confounded"]),
        "platform:reddit:unconfounded": (lambda r: r["platform"] == "reddit", lambda e: not e["confounded"]),
    }
    strata_defs = [("label", "ALL_NAMED", lambda r: True)]
    strata_defs += [("label", lab, (lambda l: lambda r: r["label"] == l)(lab)) for lab in LABELS]
    strata_defs += [("pattern", pat, (lambda p: lambda r: r["pattern"] == p)(pat)) for pat in PATTERNS]
    stratum_sizes = {name: sum(1 for r in named if pred(r)) for _, name, pred in strata_defs}

    # per run: key -> stratum -> user -> set(four); also family rows
    out_runs = {}
    row_keys = None
    for run_name, (row_keep, keep) in runs.items():
        seen = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(set)))
        anon = collections.defaultdict(lambda: collections.defaultdict(set))
        confounded_reports = collections.Counter()
        for r in rows:
            if row_keep is not None and not row_keep(r):
                continue
            strata = [name for _, name, pred in strata_defs if pred(r)] if r["identity_scope"] == "durable" else []
            per_key = collections.defaultdict(set)
            for e in r["interventions"]:
                if not keep(e):
                    continue
                per_key[e["key"]].add(e["four"])
                for f in e["families"]:
                    per_key["family:" + f].add(e["four"])
                if e["confounded"]:
                    confounded_reports[e["key"]] += 1
                    for f in e["families"]:
                        confounded_reports["family:" + f] += 1
            for key, classes in per_key.items():
                if r["identity_scope"] == "durable":
                    for s in strata:
                        seen[key][s][r["user_hash"]] |= classes
                else:
                    anon[key][r["user_hash"]] |= classes
        if row_keys is None:
            row_keys = [k for k, s in seen.items()
                        if len(s.get("ALL_NAMED", {})) >= PARAMS["matrix_min_named_users_row"]
                        or k.startswith("family:")]
        # base rate + kappa from ALL_NAMED cells of this run
        cells = []
        for k in seen:
            counts = [0, 0, 0, 0]
            for classes in seen[k].get("ALL_NAMED", {}).values():
                cls, _ = collapse(classes)
                counts[FOUR.index(cls)] += 1
            cells.append(counts)
        tot = [sum(c[i] for c in cells) for i in range(4)]
        base = [t / max(1, sum(tot)) for t in tot]
        kappa = fit_kappa(cells, base)
        alpha = [kappa * b for b in base]
        table = {}
        for key in row_keys:
            table[key] = {}
            for _, sname, _ in strata_defs:
                per_user = seen[key].get(sname, {})
                counts = [0, 0, 0, 0]
                conflicting = 0
                for classes in per_user.values():
                    cls, conflict = collapse(classes)
                    counts[FOUR.index(cls)] += 1
                    conflicting += conflict
                n = sum(counts)
                stated = counts[0] + counts[1] + counts[2]
                cell = {
                    "named_users": n,
                    **{c: counts[i] for i, c in enumerate(FOUR)},
                    "stated": stated,
                    "conflicting": conflicting,
                    "power": power_lane(n),
                    "suppressed": stated < PARAMS["min_stated_per_cell"],
                    "short_by": max(0, PARAMS["min_stated_per_cell"] - stated),
                }
                if n:
                    cell["posterior"] = posterior(counts, alpha)
                    cell["wilson_positive_of_named"] = wilson(counts[0], n)
                    cell["wilson_positive_of_stated"] = wilson(counts[0], stated) if stated else None
                if sname == "ALL_NAMED":
                    acounts = collections.Counter()
                    for classes in anon[key].values():
                        acounts[collapse(classes)[0]] += 1
                    cell["anon_users"] = sum(acounts.values())
                    cell["anon_four_class"] = {c: acounts.get(c, 0) for c in FOUR}
                    cell["confounded_reports"] = confounded_reports.get(key, 0)
                table[key][sname] = cell
        out_runs[run_name] = {
            "base_rate_four_class": {c: round(base[i], 4) for i, c in enumerate(FOUR)},
            "dirichlet_kappa": round(kappa, 3),
            "dirichlet_alpha": {c: round(alpha[i], 3) for i, c in enumerate(FOUR)},
            "cells": table,
        }
    # row order: ALL_NAMED denominator in the "all" run, descending - never by outcome
    order = sorted(row_keys, key=lambda k: -out_runs["all"]["cells"][k]["ALL_NAMED"]["named_users"])
    family_members = {}
    for fam, members in FAMILIES.items():
        family_members["family:" + fam] = sorted(members)
    return {
        "lane": LANE,
        "what": ("Four-class denominators per intervention key and per family, inside "
                 "each phenotype label and each pattern-layer stratum. Runs: "
                 "all reports; dechallenge-unconfounded reports only; the confounded "
                 "stratum on its own (non-rankable); platform (facebook / reddit) "
                 "and reporter (self / caregiver) splits answering the "
                 "selection-artifact question; and platform x unconfounded cross "
                 "runs so a platform difference can be tested for survival after "
                 "deconfounding - split and cross runs "
                 "inherit the row set selected in the `all` run and recompute their "
                 "own base rate and pooling. Phenotype is defined by dechallenge "
                 "direction while outcomes are confounded by dechallenge status - the "
                 "unconfounded run is the one to read inside a stratum. Posterior = "
                 "Dirichlet-multinomial partial pooling toward the run's corpus base "
                 "rate (empirical-Bayes concentration kappa); credible intervals never "
                 "point proportions. Rows sort by denominator only. Rows are selected "
                 "in the `all` run (>= matrix_min_named_users_row named users there, "
                 "plus every family), so a key powered only by confounded reports "
                 "cannot appear in the unconfounded run with a different row set."),
        "strata": [{"axis": ax, "id": nm, "named_users": stratum_sizes[nm]} for ax, nm, _ in strata_defs],
        "row_order": order,
        "family_members": family_members,
        "family_notes": FAMILY_NOTES,
        "runs": out_runs,
    }


# ---------------------------------------------------------------------------
# #2 constellation - UMAP on Jaccard -> 10-D -> HDBSCAN; 2-D display only
# ---------------------------------------------------------------------------

def constellation(rows, pairs, seeds):
    import umap
    from sklearn.cluster import HDBSCAN
    from sklearn.metrics import adjusted_rand_score
    from sklearn.neighbors import KNeighborsClassifier

    vocab, support = F.feature_vocabulary(rows)
    idx = {f: i for i, f in enumerate(vocab)}

    def vec(row):
        v = np.zeros(len(vocab), dtype=np.float32)
        for f in row["features"]:
            j = idx.get(f)
            if j is not None:
                v[j] = 1.0
        return v

    X_all = np.stack([vec(r) for r in rows])
    nz = X_all.sum(axis=1) > 0
    emb_rows = [r for r, keep in zip(rows, nz) if keep]
    X = X_all[nz]
    excluded = [r for r, keep in zip(rows, nz) if not keep]
    t0 = time.time()

    def embed(seed, dims):
        reducer = umap.UMAP(n_components=dims, n_neighbors=PARAMS["umap_n_neighbors"],
                            min_dist=PARAMS["umap_min_dist"], metric=PARAMS["umap_metric"],
                            random_state=seed, n_jobs=1)
        return reducer, reducer.fit_transform(X)

    def cluster(Z):
        # UMAP leaves a vertex it could not connect (Jaccard distance 1 to every
        # neighbour it found) at non-finite coordinates. Those rows are noise
        # by construction and are counted as `disconnected`, never dropped.
        finite = np.all(np.isfinite(Z), axis=1)
        out = np.full(Z.shape[0], -1, dtype=int)
        if finite.sum() >= PARAMS["hdbscan_min_cluster_size"]:
            out[finite] = HDBSCAN(min_cluster_size=PARAMS["hdbscan_min_cluster_size"],
                                  min_samples=PARAMS["hdbscan_min_samples"]).fit(Z[finite]).labels_
        return out

    primary_seed = seeds[0]
    reducer10, Z10 = embed(primary_seed, PARAMS["umap_cluster_dims"])
    labels = cluster(Z10)
    finite10 = np.all(np.isfinite(Z10), axis=1)
    _, Z2 = embed(primary_seed, PARAMS["umap_display_dims"])
    finite2 = np.all(np.isfinite(Z2), axis=1)
    disconnected = int((~finite10 | ~finite2).sum())
    stability = []
    for s in seeds[1:]:
        _, Zs = embed(s, PARAMS["umap_cluster_dims"])
        ls = cluster(Zs)
        stability.append({
            "seed": s,
            "n_clusters": int(len(set(ls)) - (1 if -1 in ls else 0)),
            "noise_share": round(float(np.mean(ls == -1)), 4),
            "ari_vs_primary": round(float(adjusted_rand_score(labels, ls)), 4),
        })
    # dual-arm replicate check through the fitted reducer
    knn = KNeighborsClassifier(n_neighbors=15).fit(Z10[finite10], labels[finite10])
    hash_to_i = {r["user_hash"]: i for i, r in enumerate(emb_rows)}
    same, tested, untransformable = 0, 0, 0
    stale_vecs, stale_idx = [], []
    for a, b in pairs:
        i = hash_to_i.get(a["user_hash"])
        vb = vec(b)
        if i is None or vb.sum() == 0:
            continue
        stale_vecs.append(vb)
        stale_idx.append(i)
    if stale_vecs:
        # One batched transform: a lone row whose Jaccard distance to every
        # embedded point is 1 has an empty neighbour graph and crashes UMAP;
        # in a batch it just comes back non-finite and is counted as such.
        Zb = reducer10.transform(np.stack(stale_vecs))
        finite = np.all(np.isfinite(Zb), axis=1)
        untransformable = int((~finite).sum())
        if finite.any():
            pred = knn.predict(Zb[finite])
            truth = labels[np.asarray(stale_idx)[finite]]
            tested = int(finite.sum())
            same = int((pred == truth).sum())
    # descriptors per cluster - log-odds of feature prevalence in vs out
    N = len(emb_rows)
    feat_tot = X.sum(axis=0)
    clusters = []
    for c in sorted(set(labels.tolist())):
        members = np.where(labels == c)[0]
        n_c = len(members)
        in_c = X[members].sum(axis=0)
        p_in = (in_c + 0.5) / (n_c + 1)
        p_out = (feat_tot - in_c + 0.5) / (N - n_c + 1)
        lo = np.log(p_in / (1 - p_in)) - np.log(p_out / (1 - p_out))
        cand = [(float(lo[j]), int(in_c[j]), j) for j in range(len(vocab))
                if in_c[j] >= PARAMS["descriptor_min_in_cluster"]]
        cand.sort(reverse=True)
        top = [{"feature": vocab[j], "log_odds": round(l, 3), "in_cluster": k,
                "prevalence_in": round(k / n_c, 3), "prevalence_out": round(float(feat_tot[j] - k) / max(1, N - n_c), 3)}
               for l, k, j in cand[:PARAMS["descriptor_log_odds_top"]]]
        mem_rows = [emb_rows[i] for i in members]
        C = collections.Counter
        clusters.append({
            "cluster": int(c),
            "is_noise": bool(c == -1),
            "size": int(n_c),
            "share_of_embedded": round(n_c / N, 4),
            "platform": dict(C(r["platform"] for r in mem_rows)),
            "identity_scope": dict(C(r["identity_scope"] for r in mem_rows)),
            "reporter_type": dict(C(r["reporter_type"] for r in mem_rows)),
            "extractor": dict(C(r["extractor"] for r in mem_rows)),
            "label": dict(C(r["label"] for r in mem_rows)),
            "pattern": dict(C(r["pattern"] for r in mem_rows)),
            "mean_completeness": round(float(np.mean([r["completeness"] for r in mem_rows])), 3),
            "median_n_items": float(np.median([r["n_items"] for r in mem_rows if r["n_items"] is not None])) if any(r["n_items"] is not None for r in mem_rows) else None,
            "mean_features": round(float(X[members].sum(axis=1).mean()), 2),
            "descriptors": top,
        })
    points = []
    for i, r in enumerate(emb_rows):
        if not (finite10[i] and finite2[i]):
            continue
        points.append({
            "h": r["user_hash"], "x": round(float(Z2[i, 0]), 3), "y": round(float(Z2[i, 1]), 3),
            "c": int(labels[i]), "p": r["platform"][0], "s": r["identity_scope"][0],
            "r": r["reporter_type"][0], "e": "g" if r["extractor"].startswith("z-ai") else "o",
            "k": r["completeness"], "l": r["label"], "t": r["pattern"],
            "n": r["n_items"], "f": int(X[i].sum()), "q": r["confidence"],
        })
    C = collections.Counter
    return {
        "lane": LANE,
        "what": ("Archetype map over every profile with at least one feature. Distance = "
                 "Jaccard over binary set features (no provenance fields); UMAP to 10-D "
                 "for clustering (HDBSCAN, noise is cluster -1 and first-class); a "
                 "separate 2-D UMAP for display only - never clustered on. Cluster "
                 "descriptors are log-odds of feature prevalence inside vs outside, "
                 "with counts. Profiles with zero features are not embedded and are "
                 "reported as their own first-class band."),
        "vocabulary_size": len(vocab),
        "vocabulary_hash": F.vocabulary_hash(),
        "feature_support": {f: int(support[f]) for f in vocab},
        "embedded": N,
        "plotted": len(points),
        "reconciliation": {
            "profiles": len(rows),
            "plotted_points": len(points),
            "disconnected_not_plotted": disconnected,
            "not_embedded_zero_features": len(excluded),
            "sums_to_profiles": (len(points) + disconnected + len(excluded)) == len(rows),
        },
        "not_embedded_zero_features": len(excluded),
        "not_embedded_empty_profiles": sum(1 for r in excluded if r["completeness"] == 0),
        "not_embedded_content_without_features": sum(1 for r in excluded if r["completeness"] > 0),
        "not_embedded_by_platform_scope": {"{}/{}".format(p, s): n for (p, s), n in
                                           C((r["platform"], r["identity_scope"]) for r in excluded).items()},
        "disconnected_vertices": disconnected,
        "n_clusters": int(len(set(labels.tolist())) - (1 if -1 in labels else 0)),
        "noise_share": round(float(np.mean(labels == -1)), 4),
        "primary_seed": primary_seed,
        "stability": stability,
        "dual_arm_replicate": {
            "what": "stale v0.5.0 ox profile of a dual-arm user projected through the fitted 10-D reducer and assigned by 15-NN majority; same-cluster rate vs the selected profile",
            "tested": tested,
            "untransformable": untransformable,
            "same_cluster": same,
            "same_cluster_rate": round(same / tested, 4) if tested else None,
        },
        "runtime_seconds": round(time.time() - t0, 1),
        "clusters": clusters,
        "points": points,
    }


# ---------------------------------------------------------------------------
# #4 descriptors - PMI + Ising/eLasso network with bootstrap stability
# ---------------------------------------------------------------------------

def elasso_network(M, names, rng, bootstrap):
    """M: users x nodes binary. eLasso: per node, L1 logistic on the others,
    C chosen by EBIC; edge by AND rule; weight = mean of the two coefs.
    Bootstrap = nonparametric user resample; stability = inclusion share."""
    from sklearn.linear_model import LogisticRegression
    p = M.shape[1]

    def fit_once(Mb):
        n = Mb.shape[0]
        W = np.zeros((p, p))
        for j in range(p):
            y = Mb[:, j]
            if y.sum() < 5 or (n - y.sum()) < 5:
                continue
            Xo = np.delete(Mb, j, axis=1)
            best = None
            for c in PARAMS["elasso_c_grid"]:
                clf = LogisticRegression(l1_ratio=1.0, solver="liblinear", C=c, max_iter=200)
                clf.fit(Xo, y)
                pr = np.clip(clf.predict_proba(Xo)[:, 1], 1e-9, 1 - 1e-9)
                ll = float(np.sum(y * np.log(pr) + (1 - y) * np.log(1 - pr)))
                k = int(np.sum(clf.coef_[0] != 0))
                ebic = -2 * ll + k * math.log(n) + 2 * PARAMS["elasso_ebic_gamma"] * k * math.log(max(1, p - 1))
                if best is None or ebic < best[0]:
                    best = (ebic, clf.coef_[0].copy())
            coefs = best[1]
            others = [i for i in range(p) if i != j]
            for t, i in enumerate(others):
                W[j, i] = coefs[t]
        return W

    W = fit_once(M)
    edges = {}
    for i in range(p):
        for j in range(i + 1, p):
            if W[i, j] != 0 and W[j, i] != 0:
                edges[(i, j)] = (W[i, j] + W[j, i]) / 2
    incl = collections.Counter()
    for _ in range(bootstrap):
        sample = rng.integers(0, M.shape[0], M.shape[0])
        Wb = fit_once(M[sample])
        for i in range(p):
            for j in range(i + 1, p):
                if Wb[i, j] != 0 and Wb[j, i] != 0:
                    incl[(i, j)] += 1
    out = []
    for (i, j), w in sorted(edges.items(), key=lambda kv: -abs(kv[1])):
        stab = incl[(i, j)] / bootstrap if bootstrap else None
        knife = (stab is not None
                 and abs(stab - PARAMS["elasso_stable_threshold"]) < PARAMS["elasso_knife_edge_margin"])
        rec = {"a": names[i], "b": names[j], "weight": round(float(w), 4),
               "stability": round(stab, 3) if stab is not None else None,
               "stable": (stab >= PARAMS["elasso_stable_threshold"]) if stab is not None else None}
        if stab is not None:
            rec["margin"] = round(stab - PARAMS["elasso_stable_threshold"], 3)
            if knife:
                rec["knife_edge"] = True
        out.append(rec)
    return out


def descriptor_block(rows, field, bucket_names, rng, bootstrap):
    universe = [r for r in rows if r[field]]
    named = [r for r in universe if r["identity_scope"] == "durable"]
    C = collections.Counter
    users_per = C(b for r in universe for b in r[field])
    named_per = C(b for r in named for b in r[field])
    pairs = C()
    for r in universe:
        bs = sorted(r[field])
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                pairs[(bs[i], bs[j])] += 1
    N = len(universe)
    pair_rows = []
    for (a, b), n in pairs.items():
        exp = users_per[a] * users_per[b] / N
        pair_rows.append({"a": a, "b": b, "users": n,
                          "pmi": round(math.log2(n / exp), 3) if exp > 0 and n > 0 else None})
    pair_rows.sort(key=lambda x: -x["users"])
    names = list(bucket_names)
    M = np.zeros((N, len(names)), dtype=np.float64)
    for i, r in enumerate(universe):
        for b in r[field]:
            M[i, names.index(b)] = 1
    edges = elasso_network(M, names, rng, bootstrap) if N >= 100 else []
    return {
        "universe": ("profiles with at least one bucket hit in this field - absence "
                     "means not mentioned among users who mentioned something"),
        "universe_size": N,
        "universe_named": len(named),
        "users_per_bucket": dict(users_per.most_common()),
        "named_users_per_bucket": dict(named_per.most_common()),
        "pairs": pair_rows,
        "elasso_edges": edges,
    }


def descriptors(rows, seed, bootstrap):
    rng = np.random.default_rng(seed)
    sym = descriptor_block(rows, "symptom_buckets", SYMPTOM_BUCKETS.keys(), rng, bootstrap)
    pred = descriptor_block(rows, "predisposition_buckets", F.PREDISPOSITION_BUCKETS.keys(), rng, bootstrap)
    return {
        "lane": LANE,
        "what": ("Symptom and predisposition descriptors as documented keyword buckets over "
                 "the extractor's paraphrases (no string ships). Raw co-occurrence is "
                 "confounded by completeness, so the network is an Ising / eLasso "
                 "conditional-dependence graph (L1 logistic per node, EBIC-selected, "
                 "AND rule) with nonparametric-bootstrap edge stability; unstable edges "
                 "are flagged rather than hidden. PMI is the plain companion."),
        "bootstrap_reps": bootstrap,
        "symptoms": {"buckets": {k: v for k, v in SYMPTOM_BUCKETS.items()}, **sym},
        "predispositions": {"buckets": dict(F.PREDISPOSITION_BUCKETS), **pred},
    }


# ---------------------------------------------------------------------------
# #7 recast - within-case differential co-report association
# ---------------------------------------------------------------------------

def differential(rows):
    from scipy.stats import fisher_exact
    named = [r for r in rows if r["identity_scope"] == "durable" and r["predisposition_buckets"]]
    N = len(named)
    fams = sorted(FAMILIES)
    axes = {
        "causative_family": {f: {r["user_hash"] for r in named
                                 if any(f in F.KEY_TO_FAMILIES.get(k, ()) for k in r["causative_keys"])} for f in fams},
        "phenotype_label": {l: {r["user_hash"] for r in named if r["label"] == l} for l in LABELS},
        "pattern": {p: {r["user_hash"] for r in named if r["pattern"] == p} for p in PATTERNS},
    }
    axes["causative_family"]["no causative stated"] = {r["user_hash"] for r in named if not r["causative_keys"]}
    buckets = {b: {r["user_hash"] for r in named if b in r["predisposition_buckets"]} for b in F.PREDISPOSITION_BUCKETS}
    results = {}
    for axis, groups in axes.items():
        cells, ps = [], []
        for g, gset in groups.items():
            if len(gset) < PARAMS["differential_min_co_reports"]:
                continue
            for b, bset in buckets.items():
                a = len(gset & bset)
                bb = len(gset) - a
                c = len(bset) - a
                d = N - a - bb - c
                orr, p = fisher_exact([[a, bb], [c, d]], alternative="two-sided")
                cells.append({"group": g, "bucket": b, "co_reports": a,
                              "group_users": len(gset), "bucket_users": len(bset),
                              "universe": N,
                              "odds_ratio": round(float(orr), 3) if np.isfinite(orr) else None,
                              "p": float(p),
                              "insufficient": a < PARAMS["differential_min_co_reports"]})
                ps.append(float(p))
        qs = bh_fdr(ps)
        for cell, q in zip(cells, qs):
            cell["q"] = round(q, 6)
            cell["p"] = round(cell["p"], 6)
            cell["fdr_flag"] = bool(q <= PARAMS["fdr_q"] and not cell["insufficient"])
        results[axis] = {"groups": {g: len(s) for g, s in groups.items()}, "cells": cells}
    return {
        "lane": LANE,
        "what": ("Within-case differential co-report association: among people with "
                 "akathisia who mention a predisposition, does bucket A co-report with "
                 "group X more than with the rest? Fisher exact, BH-FDR across the axis. "
                 "There is no akathisia-free comparator and the whole corpus is "
                 "conditioned on having akathisia (collider), so nothing here is a risk, "
                 "an enrichment over a population, or a cause. External population base "
                 "rates are required before any such claim."),
        "universe": N,
        "buckets": {b: len(s) for b, s in buckets.items()},
        "axes": results,
    }


# ---------------------------------------------------------------------------
# #3 temporal - what month-anchored timelines can support
# ---------------------------------------------------------------------------

def temporal(rows):
    named = [r for r in rows if r["identity_scope"] == "durable"]
    with_months = [r for r in named if r["timeline"]["months"]]
    grid = PARAMS["temporal_months_grid"]
    cohort_names = list(COHORTS) + ["no listed cohort"]

    def cohort_of(r):
        return r["cohorts"] or ["no listed cohort"]
    by_cohort = {}
    for name in cohort_names:
        rs = [r for r in with_months if name in cohort_of(r)]
        hz = [r["timeline"]["horizon"] for r in rs]
        by_cohort[name] = {
            "named_users_in_cohort": sum(1 for r in named if name in cohort_of(r)),
            "with_month_data": len(rs),
            "horizon_quantiles": quantiles(hz),
            "at_risk_by_month": {str(m): sum(1 for h in hz if h >= m) for m in grid},
            "entries_at_or_after_month": {str(m): sum(1 for r in rs for x in r["timeline"]["months"] if x >= m) for m in grid},
            "wave_users": sum(1 for r in rs if r["timeline"]["waves"]),
            "window_users": sum(1 for r in rs if r["timeline"]["windows"]),
            "broke_it_stated_users": sum(1 for r in rs if r["timeline"]["broke_it_stated"]),
            "severity_users": sum(1 for r in rs if r["timeline"]["n_severity"]),
        }
    return {
        "lane": LANE,
        "what": ("Month integers are counted from onset as the subject dates it (t0 = "
                 "onset, not drug start, not join date; docs/EXTRACTION.md). 'At risk' at "
                 "month m = users whose narrative horizon reaches m; recovered people stop "
                 "posting, so every later month is survivor-weighted."),
        "insufficient": {
            "severity_trajectory_archetypes": (
                "INSUFFICIENT - numeric severity is stated by {} named users, {} with two or "
                "more points. GBTM / latent-class growth and DTW k-medoids need series; "
                "there are none to cluster.".format(
                    sum(1 for r in named if r["timeline"]["n_severity"]),
                    sum(1 for r in named if r["timeline"]["n_severity"] >= 2))),
            "censoring_aware_survival": (
                "INSUFFICIENT for a Kaplan-Meier with left truncation: onset_to_first_post "
                "is stated by {} of {} named users and 'recovery' has no event field; the "
                "at-risk table is the honest substitute.".format(
                    sum(1 for r in named if r["onset_to_first_post_stated"]), len(named))),
        },
        "named_users_with_month_data": len(with_months),
        "users_with_3_or_more_month_entries": sum(1 for r in with_months if len(r["timeline"]["months"]) >= 3),
        "by_cohort": by_cohort,
    }


# ---------------------------------------------------------------------------
# #5 itemsets - co-trial; sequences INSUFFICIENT
# ---------------------------------------------------------------------------

def itemsets(rows):
    named = [r for r in rows if r["identity_scope"] == "durable" and r["interventions"]]
    N = len(named)
    C = collections.Counter
    per_key = C()
    per_fam = C()
    for r in named:
        for k in {e["key"] for e in r["interventions"]}:
            per_key[k] += 1
        for f in {f for e in r["interventions"] for f in e["families"]}:
            per_fam[f] += 1
    top = [k for k, _ in per_key.most_common(PARAMS["itemset_top_keys"]) if k != F.UNNORMALIZED]

    def pairs_for(items, getter):
        pc = C()
        for r in named:
            s = sorted(getter(r) & set(items))
            for i in range(len(s)):
                for j in range(i + 1, len(s)):
                    pc[(s[i], s[j])] += 1
        return pc
    kp = pairs_for(top, lambda r: {e["key"] for e in r["interventions"]})
    fp = pairs_for(list(FAMILIES), lambda r: {f for e in r["interventions"] for f in e["families"]})

    def rows_of(pc, sup):
        out = []
        for (a, b), n in pc.items():
            exp = sup[a] * sup[b] / N
            out.append({"a": a, "b": b, "users": n, "lift": round(n / exp, 3) if exp else None})
        out.sort(key=lambda x: -x["users"])
        return out
    return {
        "lane": LANE,
        "what": ("Which treatments the same named user reports having tried (itemsets, "
                 "user-deduplicated, lift vs independence over users with >=1 trial)."),
        "insufficient": {
            "sequences": ("INSUFFICIENT - interventions_tried carries no order across agents "
                          "(chronological order is required only for same-agent repeats) and "
                          "no timestamps; PrefixSpan/cSPADE over posting order would mine "
                          "posting order, not event order (immortal-time bias). Not computed.")
        },
        "universe_named_users_with_trials": N,
        "key_support": {k: per_key[k] for k in top},
        "family_support": dict(per_fam),
        "key_pairs": rows_of(kp, per_key),
        "family_pairs": rows_of(fp, per_fam),
    }


# ---------------------------------------------------------------------------

def params_hash():
    return hashlib.sha256(json.dumps(PARAMS, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def write_params_md(meta, atlas):
    lines = ["# Atlas run parameters (locked record - constraint 6)", "",
             "Generated by `pipeline/atlas/derive.py`. Every value here shapes a reported",
             "number; nothing moves silently. Counts only - no user hashes, no text.", "",
             "| field | value |", "|---|---|"]
    for k, v in meta.items():
        if k in ("params",):
            continue
        lines.append("| {} | {} |".format(k, json.dumps(v) if not isinstance(v, str) else v))
    lines += ["", "## Parameters", "", "| parameter | value |", "|---|---|"]
    for k, v in PARAMS.items():
        lines.append("| `{}` | `{}` |".format(k, json.dumps(v)))
    lines += ["", "## Run summary", ""]
    cov = atlas["coverage"]
    lines.append("- profiles {} (durable {}, thread-scoped {}); empty profiles {} ({:.1%})".format(
        cov["population"]["profiles"], cov["population"]["durable"], cov["population"]["thread_scoped"],
        cov["completeness"]["empty_profiles"], cov["completeness"]["empty_share"]))
    lines.append("- UNCLASSIFIABLE share of named users {:.1%}".format(cov["phenotype"]["unclassifiable_share_named"]))
    lines.append("- intervention keys {}; at bounded bar {}; at pooled bar {}".format(
        cov["power"]["intervention_keys"], cov["power"]["keys_at_bounded_bar"], cov["power"]["keys_at_pooled_bar"]))
    if "constellation" in atlas:
        c = atlas["constellation"]
        lines.append("- constellation: {} embedded, {} not embedded (zero features), {} clusters, noise share {:.1%}, vocabulary {} (hash {})".format(
            c["embedded"], c["not_embedded_zero_features"], c["n_clusters"], c["noise_share"],
            c["vocabulary_size"], c["vocabulary_hash"]))
        for s in c["stability"]:
            lines.append("  - seed {}: {} clusters, noise {:.1%}, ARI vs primary {}".format(
                s["seed"], s["n_clusters"], s["noise_share"], s["ari_vs_primary"]))
        d = c["dual_arm_replicate"]
        lines.append("  - dual-arm replicate: {} tested, same cluster {} ({})".format(
            d["tested"], d["same_cluster"], d["same_cluster_rate"]))
    for run, blk in atlas["matrix"]["runs"].items():
        lines.append("- matrix run `{}`: base rate {} kappa {}".format(run, blk["base_rate_four_class"], blk["dirichlet_kappa"]))
    lines.append("- case series agents carried: {}".format(len(atlas["case_series"]["agents"])))
    lines.append("- descriptor eLasso bootstrap reps: {}".format(atlas["descriptors"]["bootstrap_reps"]))
    lines.append("")
    (REPO_ROOT / "pipeline" / "atlas" / "PARAMS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Atlas derivation over the working set")
    ap.add_argument("--quick", action="store_true", help="skip embedding and bootstraps")
    ap.add_argument("--seeds", default=",".join(str(s) for s in PARAMS["stability_seeds"]))
    ap.add_argument("--bootstrap", type=int, default=PARAMS["elasso_bootstrap"])
    ap.add_argument("--out", default=str(REPO_ROOT / "data" / "processed" / "atlas" / "atlas_v1.json"))
    args = ap.parse_args()
    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
    PARAMS["stability_seeds"] = seeds
    PARAMS["elasso_bootstrap"] = 0 if args.quick else args.bootstrap

    t0 = time.time()
    counters = collections.Counter()
    rows = F.build_rows(counters=counters)
    labels, label_meta = load_labels()
    missing = attach_labels(rows, labels)
    pairs = F.dual_arm_rows()
    print("rows", len(rows), "pairs", len(pairs), "labels missing", missing, flush=True)

    atlas = {"coverage": coverage(rows, pairs, counters, label_meta)}
    print("coverage done", round(time.time() - t0), "s", flush=True)
    atlas["case_series"] = case_series(rows)
    print("case series done", flush=True)
    atlas["matrix"] = matrix(rows)
    print("matrix done", round(time.time() - t0), "s", flush=True)
    if not args.quick:
        atlas["constellation"] = constellation(rows, pairs, seeds)
        print("constellation done", round(time.time() - t0), "s", flush=True)
    atlas["descriptors"] = descriptors(rows, seeds[0], PARAMS["elasso_bootstrap"])
    print("descriptors done", round(time.time() - t0), "s", flush=True)
    atlas["differential"] = differential(rows)
    atlas["temporal"] = temporal(rows)
    atlas["itemsets"] = itemsets(rows)
    print("differential/temporal/itemsets done", round(time.time() - t0), "s", flush=True)

    import sklearn
    import scipy
    try:
        import umap
        umap_v = umap.__version__
    except ImportError:
        umap_v = None
    meta = {
        "atlas_version": ATLAS_VERSION,
        "lane": LANE,
        "generated_at_utc": now_utc(),
        "git_commit": git_head_sha(REPO_ROOT),
        "params_hash": params_hash(),
        "features_vocabulary_hash": F.vocabulary_hash(),
        "profiles_loaded": len(rows),
        "quick_run": bool(args.quick),
        "runtime_seconds": round(time.time() - t0, 1),
        "libraries": {"numpy": np.__version__, "scipy": scipy.__version__,
                      "scikit-learn": sklearn.__version__, "umap-learn": umap_v},
        "classifier_lane": label_meta.get("lane"),
        "params": PARAMS,
    }
    atlas["meta"] = meta
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(atlas, separators=(",", ":")) + "\n", encoding="utf-8")
    write_params_md(meta, atlas)
    print("wrote", out, "({:.1f} MB)".format(out.stat().st_size / 1e6))
    print("wrote", REPO_ROOT / "pipeline" / "atlas" / "PARAMS.md")


if __name__ == "__main__":
    main()
