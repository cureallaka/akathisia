#!/usr/bin/env python3
"""v0.7.0 gate review, the deterministic half (V0.7-PLAN.md §4 steps 4-5). Counts only.

    py -B pipeline/extract/validate_v070.py --new-log pipeline/extract/runs/<v070 run>.json
    py -B pipeline/extract/validate_v070.py --new-log ... --write pipeline/extract/runs/<name>.json

Over the isolated validation set (prep_v070_validation.py), never a row of content:

1. Version-diff bar. Prompt v0.7.0 against the seeded v0.6.0 profiles of the
   SAME model on the same pinned route: entity match per entry type,
   load-bearing field disagreement, cross-field placements (the runner's own
   diff_user), plus the five existing causative fields on matched entries and
   the profile-level flags. A new field that moves a neighbour is dropped, not
   tuned (plan §4 step 4).
2. New-field conformance. Every schema v0.6 field present, in vocabulary, and
   consistent with the prompt's own gating rules; abstention per field. Rule
   checks are mechanical: they catch a field filled where the prompt forbids
   it, never whether a filled value is TRUE - that is the cross-family panel's
   precision read and the pre-registered recall audit, against source.
3. Output cost. Tokens per user, v0.7.0 vs v0.6.0, from the two run logs, and
   each new field's share of the added visible JSON (characters: a proxy -
   reasoning tokens cannot be attributed to a field).
4. Corpus projection for the costed plan: every working-set document's size
   (stat only) through token rates fitted on the v0.6.0 glm residual calls,
   scaled by the measured v0.7/v0.6 ratios, at the current listing price.
"""

import argparse
import json
import statistics
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from run_calibration import (  # noqa: E402
    LOAD_BEARING, MATCH_ARRAYS, MATCH_RATE_BAR, MATCH_RATE_BARRED, MODELS,
    diff_user, entity_match_rates, group_by_key, load_calibration_set)

MODEL = "z-ai/glm-5.3-flash"
NEW_SUFFIX = "z-ai_glm-5.3-flash"
BASE_SUFFIX = "z-ai_glm-5.3-flash-v060"
BASE_LOG = REPO / "pipeline/extract/runs/2026-08-26_calibration.4.json"
RESIDUAL_LOGS = [REPO / "pipeline/extract/runs" / n for n in (
    "2026-08-26_calibration.5.json", "2026-08-26_calibration.7.json")]
DOC_DIRS = {"facebook": REPO / "data/processed/user_docs",
            "reddit": REPO / "data/processed/reddit/user_docs"}
CORPUS_USERS = 11795

CAUSATIVE_OLD = ("status_current", "cessation_method", "onset_context",
                 "onset_latency_class", "course_after_stopping")
A1 = ("under_1_month", "1_to_6_months", "6_months_to_2_years", "2_years_or_more", "not_stated")
YN = ("yes", "no", "not_stated")
A5 = ("explicit_statement", "derived_from_stated_dates", "not_stated")
B3_SYMPTOMS = ("akathisia_subjective", "akathisia_motor", "anxiety", "insomnia",
               "parkinsonism", "dyskinesia", "other_stated")
B3_DIRECTIONS = ("improved", "worsened", "unchanged")
DECH_TYPES = ("stop", "taper", "dose_reduction", "switch", "reinstatement", "dose_increase")
SHORT_LATENCY = ("within_days", "within_4_weeks")
ANCHORS = ("onset_context", "onset_latency_class", "course_after_stopping",
           "exposure_before_onset_class", "onset_within_2_weeks", "resolved_within_2_weeks")
NEW_CAUSATIVE = ("exposure_before_onset_class", "onset_within_2_weeks",
                 "resolved_within_2_weeks", "single_dose", "anchor_source")
NEW_INTERVENTION = ("order_rank", "start_month", "symptom_effects")


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def load(prof_dir, users, suffix):
    out = {}
    for h in users:
        p = prof_dir / "{}.{}.json".format(h, suffix)
        if p.exists():
            out[h] = json.loads(p.read_text(encoding="utf-8"))
    return out


def version_diff(new, base):
    per_user = {h: diff_user(new[h], base[h]) for h in new if h in base}
    rates = entity_match_rates(per_user)
    fields = {}
    for arrays in per_user.values():
        for array in MATCH_ARRAYS:
            for f, (pairs, dis) in arrays[array]["field_stats"].items():
                acc = fields.setdefault("{}.{}".format(array, f), [0, 0])
                acc[0] += pairs
                acc[1] += dis
    anchors = {f: [0, 0] for f in CAUSATIVE_OLD}
    for h in per_user:
        left = group_by_key(new[h].get("causative_agents"), MATCH_ARRAYS["causative_agents"])
        right = group_by_key(base[h].get("causative_agents"), MATCH_ARRAYS["causative_agents"])
        for key in set(left) & set(right):
            for a, b in zip(left[key], right[key]):
                for f in CAUSATIVE_OLD:
                    anchors[f][0] += 1
                    anchors[f][1] += a.get(f) != b.get(f)
    flags = {f: sum(new[h].get(f) != base[h].get(f) for h in per_user)
             for f in ("reporter_type", "polydrug_cascade")}
    totals = {}
    for arr in list(MATCH_ARRAYS) + ["timeline", "key_symptoms", "predisposition_mentions"]:
        totals[arr] = {"v070": sum(len(new[h].get(arr) or []) for h in per_user),
                       "v060": sum(len(base[h].get(arr) or []) for h in per_user)}
    bars = {a: {"rate": r["rate"], "bar": MATCH_RATE_BAR,
                "pass": None if r["rate"] is None else r["rate"] >= MATCH_RATE_BAR}
            for a, r in rates.items() if a in MATCH_RATE_BARRED}
    return {
        "users": len(per_user),
        "entity_match": rates,
        "match_rate_bar": bars,
        "load_bearing_disagreement": {k: {"pairs": p, "disagree": d,
                                          "rate": round(d / p, 4) if p else None}
                                      for k, (p, d) in sorted(fields.items())},
        "causative_existing_fields": {k: {"pairs": p, "disagree": d,
                                          "rate": round(d / p, 4) if p else None}
                                      for k, (p, d) in anchors.items()},
        "cross_field_placements": sum(len(u["_cross_field"]) for u in per_user.values()),
        "profile_flag_changes": flags,
        "entry_totals": totals,
    }


def conformance(profiles):
    c = {"causative_entries": 0, "intervention_entries": 0, "dechallenge_entries": 0,
         "missing_key": {f: 0 for f in NEW_CAUSATIVE + NEW_INTERVENTION},
         "out_of_vocab": {f: 0 for f in NEW_CAUSATIVE + NEW_INTERVENTION + ("dechallenge.type",)},
         "rule_violations": {
             "A2_filled_outside_short_latency": 0,
             "A3_filled_outside_resolved_within_4_weeks": 0,
             "latency_stated_without_onset_context": 0,
             "anchor_source_not_stated_but_anchor_stated": 0,
             "anchor_source_stated_but_every_anchor_not_stated": 0,
             "single_dose_bound_departures_depot_possible": 0,
             "start_month_negative": 0,
             "symptom_effects_duplicate_symptom": 0,
             "order_rank_sequence_not_starting_at_1": 0,
         },
         "values": {f: {} for f in ("exposure_before_onset_class", "onset_within_2_weeks",
                                    "resolved_within_2_weeks", "anchor_source")},
         "eligible": {"A2": 0, "A3": 0},
         "single_dose_true": 0,
         "order_rank_set": 0, "start_month_set": 0, "symptom_effects_nonempty": 0,
         "symptom_effects": {s: {d: 0 for d in B3_DIRECTIONS} for s in B3_SYMPTOMS},
         "dose_increase_events": 0,
         "profiles_with_order_rank": 0}
    for prof in profiles.values():
        for e in prof.get("causative_agents") or []:
            c["causative_entries"] += 1
            for f in NEW_CAUSATIVE:
                if f not in e:
                    c["missing_key"][f] += 1
            vocab = {"exposure_before_onset_class": A1, "onset_within_2_weeks": YN,
                     "resolved_within_2_weeks": YN, "anchor_source": A5}
            for f, allowed in vocab.items():
                v = e.get(f, "not_stated")
                if v not in allowed:
                    c["out_of_vocab"][f] += 1
                c["values"][f][str(v)] = c["values"][f].get(str(v), 0) + 1
            if not isinstance(e.get("single_dose", False), bool):
                c["out_of_vocab"]["single_dose"] += 1
            lat, crs = e.get("onset_latency_class"), e.get("course_after_stopping")
            if lat in SHORT_LATENCY:
                c["eligible"]["A2"] += 1
            elif e.get("onset_within_2_weeks", "not_stated") != "not_stated":
                c["rule_violations"]["A2_filled_outside_short_latency"] += 1
            if crs == "resolved_within_4_weeks":
                c["eligible"]["A3"] += 1
            elif e.get("resolved_within_2_weeks", "not_stated") != "not_stated":
                c["rule_violations"]["A3_filled_outside_resolved_within_4_weeks"] += 1
            if e.get("onset_context") == "not_stated" and lat not in (None, "not_stated"):
                c["rule_violations"]["latency_stated_without_onset_context"] += 1
            stated = [a for a in ANCHORS if e.get(a, "not_stated") not in ("not_stated", None)]
            src = e.get("anchor_source", "not_stated")
            if src == "not_stated" and stated:
                c["rule_violations"]["anchor_source_not_stated_but_anchor_stated"] += 1
            if src != "not_stated" and not stated:
                c["rule_violations"]["anchor_source_stated_but_every_anchor_not_stated"] += 1
            if e.get("single_dose") is True:
                c["single_dose_true"] += 1
                if e.get("onset_context") == "on_initiation_or_increase" and not (
                        lat == "within_days"
                        and e.get("exposure_before_onset_class") == "under_1_month"
                        and e.get("onset_within_2_weeks") == "yes"):
                    c["rule_violations"]["single_dose_bound_departures_depot_possible"] += 1
        ranks = []
        for e in prof.get("interventions_tried") or []:
            c["intervention_entries"] += 1
            for f in NEW_INTERVENTION:
                if f not in e:
                    c["missing_key"][f] += 1
            r, m, fx = e.get("order_rank"), e.get("start_month"), e.get("symptom_effects", [])
            if r is not None:
                if not (is_int(r) and r >= 1):
                    c["out_of_vocab"]["order_rank"] += 1
                else:
                    c["order_rank_set"] += 1
                    ranks.append(r)
            if m is not None:
                if not is_int(m):
                    c["out_of_vocab"]["start_month"] += 1
                else:
                    c["start_month_set"] += 1
                    if m < 0:
                        c["rule_violations"]["start_month_negative"] += 1
            if not isinstance(fx, list):
                c["out_of_vocab"]["symptom_effects"] += 1
                continue
            if fx:
                c["symptom_effects_nonempty"] += 1
            seen = set()
            for item in fx:
                s = item.get("symptom") if isinstance(item, dict) else None
                d = item.get("direction") if isinstance(item, dict) else None
                if s not in B3_SYMPTOMS or d not in B3_DIRECTIONS:
                    c["out_of_vocab"]["symptom_effects"] += 1
                    continue
                if s in seen:
                    c["rule_violations"]["symptom_effects_duplicate_symptom"] += 1
                seen.add(s)
                c["symptom_effects"][s][d] += 1
        if ranks:
            c["profiles_with_order_rank"] += 1
            if min(ranks) != 1:
                c["rule_violations"]["order_rank_sequence_not_starting_at_1"] += 1
        for e in prof.get("dechallenge_events") or []:
            c["dechallenge_entries"] += 1
            t = e.get("type")
            if t not in DECH_TYPES:
                c["out_of_vocab"]["dechallenge.type"] += 1
            if t == "dose_increase":
                c["dose_increase_events"] += 1
    c["symptom_effects"] = {s: d for s, d in c["symptom_effects"].items() if any(d.values())}
    return c


def calls(log_path, users=None):
    log = json.loads(Path(log_path).read_text(encoding="utf-8"))
    out = {}
    for r in log["calls"]:
        if r.get("status") == "ok" and r.get("model") == MODEL and (users is None or r["user_hash"] in users):
            out[r["user_hash"]] = (r["input_tokens"], r["output_tokens"])
    return log, out


def price(tok_in, tok_out):
    return (tok_in * MODELS[MODEL]["price_in"] + tok_out * MODELS[MODEL]["price_out"]) / 1e6


def new_field_chars(new, base):
    """Visible characters each new field adds, summed over the validation set."""
    share = {f: 0 for f in NEW_CAUSATIVE + NEW_INTERVENTION + ("dechallenge.type=dose_increase",)}
    for prof in new.values():
        for e in prof.get("causative_agents") or []:
            for f in NEW_CAUSATIVE:
                if f in e:
                    share[f] += len(json.dumps({f: e[f]})) - 1
        for e in prof.get("interventions_tried") or []:
            for f in NEW_INTERVENTION:
                if f in e:
                    share[f] += len(json.dumps({f: e[f]})) - 1
    added = sum(len(json.dumps(new[h])) - len(json.dumps(base[h])) for h in new if h in base)
    return {"new_field_chars": share, "net_added_chars_all_fields": added}


def cost(new_log, users, new, base, base_log=BASE_LOG):
    log_new, c_new = calls(new_log, users)
    _, c_base = calls(base_log, users)
    paired = [h for h in users if h in c_new and h in c_base]
    if not paired:
        return {"paired_users": 0}
    tin_n = sum(c_new[h][0] for h in paired)
    tout_n = sum(c_new[h][1] for h in paired)
    tin_b = sum(c_base[h][0] for h in paired)
    tout_b = sum(c_base[h][1] for h in paired)
    per_user_ratio = [c_new[h][1] / c_base[h][1] for h in paired if c_base[h][1]]
    return {
        "paired_users": len(paired),
        "input_tokens": {"v070": tin_n, "v060": tin_b,
                         "system_prompt_delta_per_call": round((tin_n - tin_b) / len(paired))},
        "output_tokens": {"v070": tout_n, "v060": tout_b, "ratio": round(tout_n / tout_b, 3),
                          "per_user_ratio_median": round(statistics.median(per_user_ratio), 3)},
        "usd_per_user_at_current_price": {"v070": round(price(tin_n, tout_n) / len(paired), 5),
                                          "v060_repriced": round(price(tin_b, tout_b) / len(paired), 5)},
        "price_per_M": {"in": MODELS[MODEL]["price_in"], "out": MODELS[MODEL]["price_out"]},
        "field_attribution": new_field_chars({h: new[h] for h in paired}, base),
        "run_log_cost_usd": log_new.get("cost_usd"),
    }


def projection(ratio_out, sys_delta):
    """Corpus bill estimate: doc bytes (stat only) through fitted token rates."""
    fits = []
    for log_path in RESIDUAL_LOGS:
        log = json.loads(log_path.read_text(encoding="utf-8"))
        plat = "reddit" if "rd_" in log["calibration_set"]["path"] else "facebook"
        for r in log["calls"]:
            if r.get("status") != "ok" or r.get("model") != MODEL:
                continue
            doc = DOC_DIRS[plat] / (r["user_hash"] + ".json")
            if doc.exists():
                fits.append((doc.stat().st_size, r["input_tokens"], r["output_tokens"]))
    if len(fits) < 50:
        return {"note": "too few residual calls to fit"}
    xs = [f[0] for f in fits]
    mx = statistics.fmean(xs)

    def ols(ys):
        my = statistics.fmean(ys)
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        return my - b * mx, b
    a_in, b_in = ols([f[1] for f in fits])
    a_out, b_out = ols([f[2] for f in fits])
    sizes = [p.stat().st_size for d in DOC_DIRS.values() for p in d.glob("*.json")]
    tin = sum(a_in + sys_delta + b_in * s for s in sizes)
    tout_060 = sum(max(0.0, a_out + b_out * s) for s in sizes)
    tout = tout_060 * ratio_out
    return {
        "fit_calls": len(fits),
        "docs": len(sizes),
        "fit": {"input_tokens": [round(a_in, 1), round(b_in, 5)],
                "output_tokens": [round(a_out, 1), round(b_out, 5)],
                "form": "tokens = a + b * doc_bytes (v0.6.0 glm residual calls)"},
        "tokens": {"input": round(tin), "output_v060": round(tout_060), "output_v070": round(tout)},
        "usd": {"v060_at_current_price": round(price(tin - sys_delta * len(sizes), tout_060), 2),
                "v070_at_current_price": round(price(tin, tout), 2)},
        "caveats": [
            "the residual set was the smallest documents left when ox closed (largest-first), "
            "so the byte fit is extrapolated upward for the largest documents",
            "v0.7/v0.6 output ratio comes from 12 Reddit users",
            "reasoning length varies run to run; the fit is a mean, not a bound",
        ],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--processed", default=str(REPO / "data/processed/validation_v070_rd"))
    ap.add_argument("--new-log", required=True)
    ap.add_argument("--write", default=None, help="write the counts-only summary JSON here")
    ap.add_argument("--base-suffix", default=BASE_SUFFIX,
                    help="the comparison arm; z-ai_glm-5.3-flash-v070run1 in the rerun dir "
                         "measures the same-prompt noise floor")
    ap.add_argument("--base-log", default=str(BASE_LOG), help="run log of the comparison arm")
    args = ap.parse_args(argv)
    processed = Path(args.processed)
    users = load_calibration_set(processed / "calibration_set.json")
    prof_dir = processed / "profiles_calibration"
    new = load(prof_dir, users, NEW_SUFFIX)
    base = load(prof_dir, users, args.base_suffix)
    vd = version_diff(new, base)
    cf = conformance(new)
    cs = cost(args.new_log, set(users), new, base, Path(args.base_log))
    noise_run = args.base_suffix != BASE_SUFFIX
    proj = None if noise_run else projection(cs["output_tokens"]["ratio"], cs["input_tokens"]["system_prompt_delta_per_call"]) \
        if cs.get("paired_users") else None
    summary = {
        "schema": "v070-validation/1",
        "plan": "pipeline/extract/V0.7-PLAN.md §4 steps 4-5",
        "set": {"users": len(users), "v070_profiles": len(new), "comparison_profiles": len(base),
                "comparison_arm": args.base_suffix,
                "reading": "same-prompt noise floor" if noise_run else "version diff vs v0.6.0"},
        "version_diff": vd,
        "new_field_conformance": cf,
        "cost": cs,
        "corpus_projection": proj,
        "not_measured_here": [
            "new-field precision against source (cross-family panel, plan §4 step 4)",
            "recall of A1, A3 and course_after_stopping (pre-registered audit, plan §4 step 4)",
        ],
    }
    text = json.dumps(summary, indent=2) + "\n"
    if args.write:
        Path(args.write).write_text(text, encoding="utf-8", newline="\n")
        print("wrote", args.write)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
