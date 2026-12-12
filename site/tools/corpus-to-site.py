"""Write data/corpus/counts.json from the corpus counts: numbers only.

Usage:  py -I tools/corpus-to-site.py <work dir> data/corpus

<work dir> holds corpus-counts.json (from tools/corpus-counts.py). The raw posts stay private; nothing
here names a person, a place or a post, and no one's words are copied.
"""
import json, sys
from pathlib import Path
R = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
c = json.loads((R / "corpus-counts.json").read_text(encoding="utf-8-sig"))
v = json.loads((R / "voices.json").read_text(encoding="utf-8-sig"))

# The reviewer's counts file is already in the site's shape. Tidy the labels, drop the mixed benzo credit
# (cause and cure in one count) and items under 10, and keep groups under their own keys.
LAB = {"under 1 month": "Under 1 month", "1-3 months": "1 to 3 months", "3-6 months": "3 to 6 months", "6-12 months": "6 to 12 months",
       "1-2 years": "1 to 2 years", "2-5 years": "2 to 5 years", "over 5 years": "Over 5 years"}
def tidy(bs): return [{"bucket": LAB[b["bucket"]], "n": b["n"]} for b in bs]
SHORT = {"Stopping or getting off the drug that caused it": "Stopping the drug that caused it", "The group or community": "The group, people who understood",
         "Exercise, walking, running, swimming": "Exercise, walking", "Diet (no sugar, caffeine or alcohol; clean eating)": "Cutting sugar, caffeine or alcohol",
         "Vitamin B6, B12, niacin, B complex": "B vitamins (B6, B12)", "Slow taper": "A slow taper", "Switching, lowering or going back on a drug": "Switching, lowering, or going back on a drug"}
r = c["recovery"]
def credit_rows(items, grouped=False):
    # grouped: "got off and waited" / "went back on, switched or lowered" stand in for the two drug-change rows.
    drop = ("stopping_the_drug", "switch_lower_reinstate") if grouped else ("off_and_wait", "back_on_switch_or_lower")
    out = [{"id": x.get("key", ""), "what": SHORT.get(x["what"], x["what"]), "writers": x["writers"], **({"mixed": True} if "both as help and as cause" in x["what"] or "mixed" in x["what"] else {})}
           for x in items if x["writers"] >= 10 and x.get("key") not in drop]
    return sorted(out, key=lambda x: -x["writers"])
SHORT.update({"A benzo (named both as help and as cause)": "A benzo (named both as help and as cause)", "Switching, lowering or going back on a drug": "Switching, lowering, or going back on a drug",
              "Stopping or getting off the drug that caused it": "Stopping the drug that caused it"})
credited = credit_rows(r["credited"])
counts = {k: c[k] for k in ("writers_total", "facebook_writers", "reddit_writers", "themes", "texts", "date_range", "extra_counts")}
# Every theme the site shows: the loose count with its hand check, and the writers' own stories with a 95% floor.
counts["strict"] = {k: {"loose": v["loose"], "loose_true": v["loose_true"], "loose_checked": v["loose_checked"], "strict": v["strict"],
                        "true": v["true"], "checked": v["checked"], "floor_95": v["floor_95"]} for k, v in c["themes_checked"].items()}
counts["theme_labels"] = {k: v["loose_label"] for k, v in c["themes_checked"].items()}
dh = r["duration_hand"]
def hand(g): return {"basis": "hand", "labelled": g["labelled"], "n": g["length_given"], "median_months": g["median_months"], "buckets": tidy(g["buckets"]), "show": g["show"],
                     "not_real": g["not_a_real_recovery"], "full": g["full_or_near"], "partial": g["partial"], "came_back": g["got_out_then_it_came_back"]}
sd = r["one_dose_hand"]["single_dose_any_path"]
yi = r["years_in"]
counts["recovery"] = {
    "claims": r["claims"], "real_low": r["real_low"], "real_high": r["real_high"], "credited": credited,
    "duration_basis": "hand", "duration": tidy(dh["buckets"]), "duration_hand": hand(dh), "median_months": dh["median_months"],
    "within_six_months": ["Under 1 month", "1 to 3 months", "3 to 6 months"], "over_two_years": ["2 to 5 years", "Over 5 years"],
    "by_start": {k: hand(v) for k, v in dh["by_start"].items()},
    "single_dose": hand(sd), "er_benadryl_cogentin_days_floor": r["er_single_dose_then_benadryl_or_cogentin_out_within_days"]["writers"],
    "credit_by_start": {k: {"n": v["n"], "items": [{"id": x["key"], "what": x["what"], "writers": x["writers"]} for x in v["named"]]} for k, v in r["credited_by_path"].items()},
    "years": {"basis": yi["source"], "n": yi[yi["source"]]["n"], "credited": credit_rows(yi[yi["source"]]["named"], grouped=True)},
    "duration_note": (f"we read {dh['labelled']} recovery posts at random: {dh['full_or_near']} got out fully or nearly, {dh['partial']} partly, "
                      f"{dh['got_out_then_it_came_back']} got out and it came back, {dh['not_a_real_recovery']} were not recoveries. {dh['length_given']} said how long."),
    "came_back_near_claim": r["came_back_near_claim"], "residue_near_claim": r["residue_near_claim"],
}
counts["method"] = c["method"]
(OUT / "counts.json").write_text(json.dumps(counts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("counts:", len(counts["themes"]), "themes;", len(credited), "credited")
