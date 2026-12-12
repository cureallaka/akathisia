#!/usr/bin/env python3
"""Check the hand-typed "C5" post-withdrawal numbers against generated ones.

    py -B pipeline/aggregate/reconcile_c5.py           # write exports/c5-reconciliation-v1.json
    py -B pipeline/aggregate/reconcile_c5.py --check   # exit 1 if that file is stale

The TYPED values below are the object under test, not data this program
uses. Each is recomputed from data/processed/aggregates/post_withdrawal.json
(post_withdrawal.py, i.e. the oracle engine) and reported as
{measure, typed, generated, match, delta, definition_used}. Where C5's wording
admits two counting conventions both are computed (`candidates`) and the row
names the one that reproduces the typed value; a typed row with no
unambiguous key or family is UNRESOLVED rather than guessed.
"""

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FULL = REPO_ROOT / "data" / "processed" / "aggregates" / "post_withdrawal.json"
OUT = REPO_ROOT / "exports" / "c5-reconciliation-v1.json"

# typed values from the 2026-09-25 discovery-review brief §4 C5 and
# akafp@7c9dfd6 compute_stats.mjs — reproduced here only to be checked
TYPED_COHORT = {
    "named users with >= 1 intervention report": 3137,
    "named users who tried an intervention while the causing drug was stopped": 1062,
    "distinct interventions tried in that state": 744,
    "interventions in that state with >= 10 users": 84,
    "interventions in that state with >= 25 users": 44,
    "interventions in that state with >= 50 users": 21,
    "interventions in that state with >= 100 users": 5,
    "named users reporting an exposure that clearly worsened or improved akathisia": 1089,
    "distinct exposure substances": 444,
    "exposure substances with >= 25 users": 13,
}
TYPED_STOPPED_USERS = {
    "propranolol": 244, "diphenhydramine": 128, "lorazepam": 95, "cannabis": 92,
    "mirtazapine": 90, "clonazepam": 82, "gabapentin": 73, "diazepam": 61,
    "benztropine": 57, "cannabidiol": 55, "melatonin": 52, "hydroxyzine": 49,
    "alprazolam": 41, "pregabalin": 35, "trazodone": 35, "quetiapine": 33, "clonidine": 32,
}
TYPED_FOUR_CLASS = {  # positive, negative, neutral, indeterminate
    "propranolol": (107, 38, 46, 53), "diphenhydramine": (66, 10, 16, 36),
    "mirtazapine": (33, 21, 17, 19), "gabapentin": (29, 13, 17, 14),
    "alprazolam": (27, 1, 3, 10), "benztropine": (23, 9, 15, 10),
    "cannabidiol": (21, 15, 9, 10), "hydroxyzine": (18, 10, 11, 10),
}
TYPED_EXPOSURE = {  # label -> (("key"|"family", name), worsened, improved)
    "caffeine": (("key", "caffeine"), 141, 18),
    "alcohol": (("key", "alcohol"), 90, 22),
    "diphenhydramine": (("key", "diphenhydramine"), 60, 5),
    "antibiotic class": (("family", "antibiotic"), 48, 1),
    "quetiapine": (("key", "quetiapine"), 22, 2),
    "acetaminophen": (("key", "acetaminophen"), 19, 1),
    "ondansetron": (("key", "ondansetron"), 17, 0),
    "metoclopramide": (("key", "metoclopramide"), 17, 0),
}
FOUR = ("positive", "negative", "neutral", "indeterminate")


def _row(measure, typed, candidates):
    """candidates: ordered {definition: generated value or None}; first is primary."""
    known = {d: v for d, v in candidates.items() if v is not None}
    if not known:
        return {"measure": measure, "typed": typed, "generated": None, "match": False,
                "delta": None, "definition_used": "UNRESOLVED"}
    hit = next((d for d, v in known.items() if v == typed), None)
    used = hit or next(iter(known))
    gen = known[used]
    row = {"measure": measure, "typed": typed, "generated": gen, "match": gen == typed,
           "delta": gen - typed, "definition_used": used}
    if len(candidates) > 1:
        row["candidates"] = candidates
    return row


def reconcile(pw):
    c, ex = pw["cohort"], pw["exposures"]
    keys = pw["interventions_stopped_state"]["keys"]
    mins = c["stopped_state_keys_min_users"]
    rows = []
    cohort_defs = [
        ("named_with_intervention", c["named_with_intervention"]),
        ("named_stopped_state", c["named_stopped_state"]),
        ("stopped_state_distinct_keys", c["stopped_state_distinct_keys"]),
        ("stopped_state_keys_min_users>=10", mins["10"]),
        ("stopped_state_keys_min_users>=25", mins["25"]),
        ("stopped_state_keys_min_users>=50", mins["50"]),
        ("stopped_state_keys_min_users>=100", mins["100"]),
        ("exposures.named_users_improved_or_worsened", ex["named_users_improved_or_worsened"]),
    ]
    labels = list(TYPED_COHORT)
    for label, (d, v) in zip(labels, cohort_defs):
        rows.append(_row(label, TYPED_COHORT[label], {d: v}))
    rows.append(_row(labels[8], TYPED_COHORT[labels[8]], {
        "distinct exposure keys over all entries": ex["distinct_keys_all_entries"],
        "distinct exposure keys over improved/worsened entries":
            ex["distinct_keys_improved_or_worsened_entries"]}))
    rows.append(_row(labels[9], TYPED_COHORT[labels[9]], {
        "keys with >= 25 named users reporting improved/worsened":
            ex["keys_min25_users_improved_or_worsened"],
        "keys with >= 25 named users reporting any response": ex["keys_min25_users_any_response"]}))
    for k, typed in TYPED_STOPPED_USERS.items():
        v = keys.get(k, {}).get("named", {}).get("users")
        rows.append(_row(f"stopped-state named users: {k}", typed,
                         {f"four_class key={k} status_at_time=[stopped] users": v}))
    for k, vals in TYPED_FOUR_CLASS.items():
        named = keys.get(k, {}).get("named", {})
        for cls, typed in zip(FOUR, vals):
            rows.append(_row(f"stopped-state four-class {cls}: {k}", typed,
                             {f"four_class key={k} status_at_time=[stopped] {cls}": named.get(cls)}))
    for label, ((kind, name), t_w, t_i) in TYPED_EXPOSURE.items():
        src = (ex["keys"] if kind == "key" else ex["families"]).get(name, {})
        for cls, typed in (("worsened", t_w), ("improved", t_i)):
            rows.append(_row(f"exposure {cls} users: {label}", typed, {
                f"exposure_response {kind}={name} count_mode=collapse {cls}":
                    src.get("collapse", {}).get("named", {}).get(cls),
                f"exposure_response {kind}={name} count_mode=any {cls}":
                    src.get("any", {}).get("named", {}).get(cls)}))
    exact = sum(1 for r in rows if r["match"])
    return {"schema": "c5-reconciliation/v1",
            "typed_source": "2026-09-25 discovery-review brief §4 C5; akafp@7c9dfd6 compute_stats.mjs "
                            "(C5_FOURCLASS, DRUGS17)",
            "generated_source": "data/processed/aggregates/post_withdrawal.json (oracle engine)",
            "post_withdrawal_meta": pw["meta"],
            "summary": {"typed_values": len(rows), "exact": exact,
                        "mismatch": sum(1 for r in rows if not r["match"]
                                        and r["definition_used"] != "UNRESOLVED"),
                        "unresolved": sum(1 for r in rows if r["definition_used"] == "UNRESOLVED")},
            "rows": rows}


def dumps(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    result = reconcile(json.loads(FULL.read_text(encoding="utf-8")))
    text = dumps(result)
    if args.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("c5 reconciliation matches" if ok else f"STALE: {OUT.relative_to(REPO_ROOT)}")
        return 0 if ok else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(text.encode("utf-8"))
    s = result["summary"]
    print(f"{s['exact']} of {s['typed_values']} typed values reproduce exactly; "
          f"{s['mismatch']} mismatch; {s['unresolved']} unresolved")
    for r in result["rows"]:
        if not r["match"]:
            print(f"  {r['measure']}: typed {r['typed']} generated {r['generated']} "
                  f"[{r['definition_used']}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
