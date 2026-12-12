#!/usr/bin/env python3
"""Self-test for the atlas feature builder. Stdlib only, no pytest.

    python pipeline/atlas/test_features.py

Proves the two things the atlas's privacy and honesty rules rest on:

1. No free text survives: a synthetic profile with distinctive symptom,
   predisposition, note and name_raw strings yields a row in which none of
   those strings appears anywhere (recursively, including feature names).
2. Buckets and enums behave: known phrases land in the documented buckets,
   unmatched strings are counted as unbucketed rather than dropped, an
   invalid enum value coerces to not_stated, the causative-linkage rule
   fires on exact key and family match only, and provenance fields never
   become features.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from pipeline.atlas import features as F  # noqa: E402

SENTINELS = {
    "symptom": "zzqx electric marmalade crawling sensation",
    "mention": "zzqx hypothyroidism after childbirth quokka",
    "notes": "zzqx this entire note is private prose",
    "name_raw": "zzqx Brand-Name Pill",
    "conditional_note": "zzqx conditional prose",
}

PROFILE = {
    "user_hash": "deadbeefdeadbeef",
    "platform": "facebook",
    "identity_scope": "durable",
    "reporter_type": "caregiver",
    "causative_agents": [
        {"name_raw": "abilify", "name_normalized": "aripiprazole",
         "status_current": "stopped", "cessation_method": "taper",
         "onset_context": "on_initiation_or_increase",
         "onset_latency_class": "within_days",
         "course_after_stopping": "banana",  # invalid -> not_stated
         "corpus_refs": ["fb:1"]},
    ],
    "polydrug_cascade": False,
    "onset_to_first_post": "not_stated",
    "timeline": [
        {"month": 0, "severity": 8, "state": "wave", "symptoms": ["x"], "corpus_refs": [1]},
        {"month": 14, "severity": None, "state": "window", "broke_it": "a walk", "corpus_refs": [1]},
        {"month": True, "severity": "9/10", "corpus_refs": [1]},  # bools/strings ignored
    ],
    "dechallenge_events": [
        {"name_raw": SENTINELS["name_raw"], "name_normalized": "aripiprazole",
         "type": "stop", "direction": "improved", "corpus_refs": [1]},
        {"name_raw": "seroquel", "name_normalized": "quetiapine",
         "type": "reinstatement", "direction": "worsened", "corpus_refs": [1]},
        {"name_raw": "ativan", "name_normalized": "lorazepam",
         "type": "stop", "direction": "sideways", "corpus_refs": [1]},  # invalid
    ],
    "interventions_tried": [
        {"name_raw": "inderal", "name_normalized": "propranolol", "dose": "x",
         "outcome_class": "partially_improved", "causative_agent_status_at_time": "ongoing",
         "confounded_by_dechallenge": False, "conditional_note": SENTINELS["conditional_note"],
         "corpus_refs": [1]},
        {"name_raw": "5 htp", "name_normalized": "5 htp", "outcome_class": "nope",
         "causative_agent_status_at_time": None, "confounded_by_dechallenge": True,
         "corpus_refs": [1]},
        {"name_raw": "mystery", "name_normalized": None, "outcome_class": "no_effect",
         "causative_agent_status_at_time": "stopped", "corpus_refs": [1]},
    ],
    "exposure_reports": [
        {"name_raw": "coffee", "name_normalized": "caffeine",
         "akathisia_response": "worsened", "corpus_refs": [1]},
    ],
    "key_symptoms": [
        {"symptom": "constant inner restlessness and pacing", "corpus_refs": [1]},
        {"symptom": SENTINELS["symptom"], "corpus_refs": [1]},
        {"symptom": "an unusual descriptor nothing matches", "corpus_refs": [1]},
    ],
    "predisposition_mentions": [
        {"mention": SENTINELS["mention"], "corpus_refs": [1]},
        {"mention": "low ferritin found on bloodwork", "corpus_refs": [1]},
        {"mention": "nothing here matches a bucket", "corpus_refs": [1]},
    ],
    "confidence": 0.8,
    "notes": SENTINELS["notes"],
}


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


def main():
    row = F.profile_row(PROFILE, "stealth_ox-alpha", "facebook", n_items=42)
    blob = json.dumps(row).lower()

    # 1. no free text survives
    for label, s in SENTINELS.items():
        if "zzqx" in blob:
            fail("free text leaked from {}".format(label))
    if "childbirth" in blob or "marmalade" in blob or "quokka" in blob:
        fail("a content word from a free-text field survived")
    if "corpus_refs" in blob or "fb:1" in blob:
        fail("corpus refs leaked")

    feats = set(row["features"])
    # 2a. buckets
    if "sym:inner restlessness/agitation" not in feats or "sym:pacing/motor movement" not in feats:
        fail("symptom buckets not hit: {}".format(sorted(f for f in feats if f.startswith("sym:"))))
    if "sym:burning/electric/vibration" not in feats:
        fail("the sentinel symptom should still bucket as electric before being dropped")
    if row["n_symptom_unbucketed"] != 1:
        fail("expected exactly one unbucketed symptom string, got {}".format(row["n_symptom_unbucketed"]))
    if "pred:thyroid/endocrine" not in feats or "pred:hormonal/reproductive" not in feats:
        fail("predisposition buckets not hit: {}".format(sorted(f for f in feats if f.startswith("pred:"))))
    if "pred:iron/vitamin/mineral deficiency" not in feats:
        fail("ferritin should bucket as iron/vitamin deficiency")
    if row["n_predisposition_unbucketed"] != 1:
        fail("expected one unbucketed predisposition, got {}".format(row["n_predisposition_unbucketed"]))

    # 2b. enums coerce, never invent
    a = row["anchors"][0]
    if a["course"] != "not_stated" or a["onset_context"] != "on_initiation_or_increase":
        fail("anchor enum coercion wrong: {}".format(a))
    ints = {e["key"]: e for e in row["interventions"]}
    if ints["5-htp"]["outcome_class"] != "not_stated" or ints["5-htp"]["four"] != "indeterminate":
        fail("invalid outcome must coerce to not_stated/indeterminate")
    if ints["5-htp"]["status"] != "not_stated":
        fail("None status must coerce to not_stated")
    if F.UNNORMALIZED not in ints:
        fail("null name_normalized must bucket as unnormalized, never drop")
    if ints["propranolol"]["families"] != ["beta blocker"]:
        fail("family map not applied: {}".format(ints["propranolol"]["families"]))
    if "outcome_family:beta blocker=positive" not in feats:
        fail("family outcome feature missing")

    # 2c. causative linkage: exact key, same family, and neither
    d = {x["key"]: x for x in row["dechallenges"]}
    if not d["aripiprazole"]["causative_linked"]:
        fail("exact-key dechallenge must be causative-linked")
    if not d["quetiapine"]["causative_linked"]:
        fail("same-family (antipsychotic) dechallenge must be causative-linked")
    if d["lorazepam"]["causative_linked"]:
        fail("unrelated dechallenge must not be causative-linked")
    if d["lorazepam"]["direction"] != "not_stated":
        fail("invalid direction must coerce to not_stated")
    if "dech_linked:removal=improved" not in feats or "dech_linked:reinstatement=worsened" not in feats:
        fail("linked dechallenge features missing")

    # 2d. timeline numerics only
    tl = row["timeline"]
    if tl["months"] != [0, 14] or tl["n_severity"] != 1 or tl["horizon"] != 14:
        fail("timeline summary wrong: {}".format(tl))
    if tl["waves"] != 1 or tl["windows"] != 1 or tl["broke_it_stated"] != 1:
        fail("wave/window/broke_it counts wrong: {}".format(tl))
    if "tl:horizon>=12mo" not in feats or "tl:horizon>=36mo" in feats:
        fail("horizon features wrong")

    # 2e. provenance is carried, never a feature
    if row["reporter_type"] != "caregiver" or row["n_items"] != 42 or row["completeness"] != 7:
        fail("provenance fields wrong: {} {} {}".format(row["reporter_type"], row["n_items"], row["completeness"]))
    for f in feats:
        if f.startswith(("platform", "scope", "reporter", "extractor", "confidence", "n_items")):
            fail("provenance leaked into features: {}".format(f))

    # 2f. an empty profile is a valid row with zero features
    empty = F.profile_row({"user_hash": "0", "platform": "reddit", "identity_scope": "thread"},
                          "stealth_ox-alpha", "reddit")
    if empty["features"] or empty["completeness"] != 0:
        fail("empty profile must yield zero features and completeness 0")

    # 2g. vocabulary floor: rare keys are pruned, buckets are not
    rows = [row] * 5 + [empty] * 40
    vocab, support = F.feature_vocabulary(rows, min_users=30)
    if "tried:propranolol" in vocab or "sym:pacing/motor movement" not in vocab:
        fail("vocabulary floor misapplied: {}".format(vocab[:10]))
    if support["tried:propranolol"] != 5:
        fail("support counting wrong")

    print("ok - free text never leaves features.py; buckets, enums, linkage, "
          "timeline numerics and the vocabulary floor behave "
          "({} features on the synthetic row)".format(len(feats)))


if __name__ == "__main__":
    main()
