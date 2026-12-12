#!/usr/bin/env python3
"""Temporal phenotype classifier, v2 - deterministic, anchors + direction.

    python phenotype_classifier/classify.py

Implements spec §6 (docs/akathisia_project_full_spec.md) to the extent the
structured extraction anchors allow, and NOT ONE STEP FURTHER:

- Rule-first, no learned model (LESSONS §1: nothing trains on this corpus).
- The single discriminating variable is direction of symptom change on
  dechallenge/rechallenge of a CAUSATIVE agent (constraint 3). Directions are
  author-stated enums from extraction; sentiment never enters.
- ZERO phenomenology inputs - Gate 7 is satisfied by construction: this
  module never reads key_symptoms, notes, or any free text.
- Pass-3 mechanics are strict: a spec label is emitted only when its rule's
  anchors are all present. v2 (2026-08-25) emits full labels (ACUTE /
  TARDIVE(+CHRONIC) / WITHDRAWAL / CHRONIC) from the schema-v0.5 anchors
  (onset_context, onset_latency_class, course_after_stopping) combined with
  the direction pattern; profiles extracted before prompt v0.6.0 carry no
  anchors and remain UNCLASSIFIABLE exactly as v1 released them.
- Alongside the label, every user carries the anchor-pattern layer the labels
  are built on. It is emitted for anchored and anchor-less profiles alike, so
  an UNCLASSIFIABLE user still says WHY it is unclassifiable:

    ACUTE_PATTERN        removal of a causative agent -> improved, and/or
                         reinstatement -> worsened, no conflicting signal
    REMOVAL_WORSENED     removal -> worsened and/or reinstatement ->
      _PATTERN           improved (the withdrawal/tardive side; v1 cannot
                         split them - that needs onset+duration anchors)
    PERSISTENT_PATTERN   full stop with direction unchanged (chronic side)
    CONFLICTING          causative dechallenge directions disagree
    NO_ANCHOR            no causative-linked dechallenge with a stated
                         direction (the expected majority)

Causative linkage: a dechallenge event counts only if its key matches a
causative agent's key exactly, or both fall in the same pharmacological
family (pipeline/aggregate/class_map.py) - a stated direction on a NON-
causative drug is treatment response, and using it would be the circularity
the spec's hard rule bans.

Outputs: data/processed/phenotype/user_patterns.json (gitignored, per-user)
and phenotype_classifier/README.md's results section is written by hand from
the printed aggregates - this script prints counts only.
"""

import collections
import datetime
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import MODEL_SUFFIX, SOURCES  # noqa: E402
from pipeline.aggregate.load_profiles import select_profiles  # noqa: E402
from pipeline.aggregate.class_map import FAMILIES  # noqa: E402
from pipeline.step0_identity import git_head_sha  # noqa: E402

KEY_TO_FAMILIES = collections.defaultdict(set)
for fam, members in FAMILIES.items():
    for key in members:
        KEY_TO_FAMILIES[key].add(fam)

REMOVAL_TYPES = {"stop", "taper", "dose_reduction", "reduce", "switch"}
REINSTATEMENT_TYPES = {"reinstatement"}


def norm_key(value):
    return value.strip().lower() if isinstance(value, str) and value.strip() else None


def linked(dechallenge_key, causative_keys):
    if dechallenge_key in causative_keys:
        return True
    dfams = KEY_TO_FAMILIES.get(dechallenge_key, set())
    return any(dfams & KEY_TO_FAMILIES.get(c, set()) for c in causative_keys)


def classify_user(raw):
    """Deterministic. Returns (released_label, pattern, evidence_counts)."""
    causative_keys = {norm_key(c.get("name_normalized"))
                      for c in raw.get("causative_agents") or []
                      if isinstance(c, dict)}
    causative_keys.discard(None)
    ev = collections.Counter()
    for d in raw.get("dechallenge_events") or []:
        if not isinstance(d, dict):
            continue
        key = norm_key(d.get("name_normalized")) or norm_key(d.get("name_raw"))
        if key is None or not causative_keys or not linked(key, causative_keys):
            ev["nonlinked_events"] += 1
            continue
        typ = d.get("type")
        direction = d.get("direction")
        if direction in (None, "not_stated"):
            ev["linked_direction_not_stated"] += 1
            continue
        if typ in REMOVAL_TYPES:
            ev["removal_" + direction] += 1
        elif typ in REINSTATEMENT_TYPES:
            ev["reinstatement_" + direction] += 1

    acute_votes = ev["removal_improved"] + ev["reinstatement_worsened"]
    worsen_votes = ev["removal_worsened"] + ev["reinstatement_improved"]
    persist_votes = ev["removal_unchanged"]
    mixed_votes = ev["removal_mixed"] + ev["reinstatement_mixed"] + ev["reinstatement_unchanged"]

    if acute_votes and not worsen_votes and not mixed_votes:
        pattern = "ACUTE_PATTERN"
    elif worsen_votes and not acute_votes and not mixed_votes:
        pattern = "REMOVAL_WORSENED_PATTERN"
    elif persist_votes and not (acute_votes or worsen_votes or mixed_votes):
        pattern = "PERSISTENT_PATTERN"
    elif acute_votes or worsen_votes or mixed_votes or persist_votes:
        pattern = "CONFLICTING"
    else:
        pattern = "NO_ANCHOR"

    label = classify_labels_v2(raw, pattern)
    return label, pattern, dict(ev)


# --- v2: full spec-§6.2 labels from the schema-v0.5 anchors ------------------
# Active only for profiles extracted under prompt >=0.6.0 (the anchor fields
# exist); older profiles fall through to UNCLASSIFIABLE exactly as v1. Rules
# are mechanical transcriptions of the spec table; every missing anchor means
# the rule cannot fire (Pass 3). ACUTE and TARDIVE stay mutually exclusive;
# CHRONIC may co-code with TARDIVE (spec) - encoded as "TARDIVE+CHRONIC".

EARLY = {"within_days", "within_4_weeks"}
MONTHS_PLUS = {"one_to_6_months", "over_6_months"}
TIME_LIMITED = {"resolved_within_4_weeks", "resolved_1_to_6_months"}


def classify_labels_v2(raw, pattern):
    agent_labels = set()
    for c in raw.get("causative_agents") or []:
        if not isinstance(c, dict) or "onset_context" not in c:
            continue  # pre-v0.6.0 profile: no anchors, no label
        ctx = c.get("onset_context")
        lat = c.get("onset_latency_class")
        course = c.get("course_after_stopping")
        if (ctx == "on_initiation_or_increase" and lat in EARLY
                and pattern == "ACUTE_PATTERN"):
            agent_labels.add("ACUTE")
        elif (ctx == "during_ongoing_use" and lat in MONTHS_PLUS
                and pattern == "REMOVAL_WORSENED_PATTERN"):
            agent_labels.add("TARDIVE+CHRONIC" if course == "persisted_over_6_months"
                             else "TARDIVE")
        elif ctx == "on_or_after_discontinuation":
            if course in TIME_LIMITED:
                agent_labels.add("WITHDRAWAL")
            elif course == "persisted_over_6_months":
                agent_labels.add("CHRONIC")
        elif course == "persisted_over_6_months":
            # fully stopped, persisted beyond the window, onset context unknown
            agent_labels.add("CHRONIC")
    if len(agent_labels) == 1:
        return agent_labels.pop()
    if agent_labels:
        # multiple causative agents implying different phenotypes: real but
        # unresolvable at user level without adjudication
        return "UNCLASSIFIABLE"
    return "UNCLASSIFIABLE"


def main():
    out_rows = []
    dist = collections.Counter()
    label_dist = collections.Counter()
    platform_dist = collections.defaultdict(collections.Counter)
    extractor_dist = collections.Counter()
    for platform, path in SOURCES:
        for _h, f, suffix in select_profiles(path, MODEL_SUFFIX):
            raw = json.loads(f.read_text(encoding="utf-8"))
            if raw.get("identity_scope") != "durable":
                continue
            label, pattern, ev = classify_user(raw)
            dist[pattern] += 1
            label_dist[label] += 1
            platform_dist[platform][pattern] += 1
            extractor_dist[suffix] += 1
            out_rows.append({"user_hash": raw["user_hash"],
                             "platform": platform,
                             "extractor": suffix,
                             "released_label": label,
                             "pattern": pattern,
                             "evidence": ev})
    out_dir = REPO_ROOT / "data" / "processed" / "phenotype"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "user_patterns.json").write_text(json.dumps({
        "meta": {
            # Derived from THIS run, never asserted. The v1 text hardcoded
            # "UNCLASSIFIABLE for every user", which stopped being true the
            # moment anchored profiles landed - an artifact that misdescribes
            # its own contents is the provenance failure the epistemics rules
            # exist to prevent.
            "lane": "HYPOTHESIS - {} of {} named users carry a spec label; "
                    "the rest are UNCLASSIFIABLE by Pass-3 mechanics (no "
                    "schema-v0.5 anchors, or anchors that resolve to no "
                    "rule). Patterns are anchor annotations, not phenotype "
                    "labels.".format(
                        sum(v for k, v in label_dist.items()
                            if k != "UNCLASSIFIABLE"),
                        sum(label_dist.values())),
            # The working set stopped being single-extractor on 2026-08-26;
            # which model produced each user's profile is part of the
            # provenance, not an implementation detail.
            "extractors": dict(extractor_dist),
            "generated_at_utc": datetime.datetime.now(datetime.timezone.utc)
            .strftime("%Y-%m-%dT%H:%M:%SZ"),
            "git_commit": git_head_sha(REPO_ROOT),
            "classifier": "phenotype_classifier/classify.py v2 (deterministic; "
                          "spec-6.2 labels over schema-v0.5 anchors; zero "
                          "phenomenology inputs)",
        },
        "distribution": dict(dist),
        "label_distribution": dict(label_dist),
        "platform_distribution": {p: dict(c) for p, c in platform_dist.items()},
        "users": out_rows,
    }, indent=1) + "\n", encoding="utf-8")
    total = sum(dist.values())
    print("named users:", total)
    for k, v in dist.most_common():
        print("  {:<26} {:>5}  ({:.1%})".format(k, v, v / total))
    print("released labels:")
    for k, v in label_dist.most_common():
        print("  {:<26} {:>5}  ({:.1%})".format(k, v, v / total))
    print("platform split:")
    for p, c in platform_dist.items():
        print(" ", p, dict(c))


if __name__ == "__main__":
    main()
