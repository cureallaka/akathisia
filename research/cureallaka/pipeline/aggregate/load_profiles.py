#!/usr/bin/env python3
"""Strict profile loader - the only sanctioned way to read the working set.

Implements the loader contract in pipeline/extract/OX_WORKING_SET.md: schema
key allowlist (model-invented keys like ``_raw`` carry raw corpus text and
must never propagate), enum coercion with counts, variant key map, and
per-entry hygiene flags. Emits numbers-and-enums records; free text stays
behind.
"""

import collections
import json
from pathlib import Path

SCHEMA_KEYS = frozenset({
    "user_hash", "platform", "identity_scope", "reporter_type",
    "causative_agents", "polydrug_cascade", "onset_to_first_post", "timeline",
    "dechallenge_events", "interventions_tried", "exposure_reports",
    "key_symptoms", "predisposition_mentions", "confidence", "notes",
})

OUTCOME_CLASSES = frozenset({
    "resolved", "significantly_improved", "partially_improved", "no_effect",
    "worsened", "intolerable_side_effect", "unclear_mixed", "not_stated",
})
DIRECTIONS = frozenset({"improved", "worsened", "unchanged", "mixed", "not_stated"})
RESPONSES = frozenset({"improved", "worsened", "tolerated", "unclear", "not_stated"})
STATUSES = frozenset({"ongoing", "tapering", "stopped", "unknown", "not_stated"})

# Documented spelling-variant merges only - never semantic merges.
# Run-6 review additions (2026-08-25): collisions found splitting one
# substance across two keys in the same corpus.
VARIANT_KEYS = {
    "5 htp": "5-htp",
    "bpc 157": "bpc-157",
    "co q10": "coq10",
    "coenzyme q10": "coq10",
    "paracetamol": "acetaminophen",  # non-US synonym; spec is US/RxNorm
    "lions mane": "lion's mane",
    "chamomile tea": "chamomile",
    "sodium bicarbonate": "baking soda",  # community-standard name wins
}

UNNORMALIZED = "<unnormalized>"


def _clean_enum(value, allowed, counters, label):
    if value in allowed:
        return value
    if value is not None:
        counters["coerced_enum.{}".format(label)] += 1
    return "not_stated"


def _key_of(entry, counters):
    nn = entry.get("name_normalized")
    if not isinstance(nn, str) or not nn.strip():
        counters["unnormalized_entries"] += 1
        return UNNORMALIZED
    nn = nn.strip().lower()
    return VARIANT_KEYS.get(nn, nn)


def select_profiles(profiles_dir, model_suffixes, counters=None):
    """One profile file per user, chosen by suffix precedence.

    The working set stopped being single-extractor on 2026-08-26: Ox Alpha's
    free window closed with 1,950 users still on their v0.5.0 profiles, and
    the residual was finished on `z-ai/glm-5.3-flash`. Those users now have a
    file under BOTH suffixes on disk, and a plain per-suffix glob would count
    them twice - which constraint 7 counts users, not files, precisely to
    prevent. Precedence is by position in ``model_suffixes``: first match
    wins, later files for the same user are skipped and counted.

    Returns a list of (user_hash, path, suffix) sorted by user_hash.
    """
    if isinstance(model_suffixes, str):
        model_suffixes = (model_suffixes,)
    counters = counters if counters is not None else collections.Counter()
    chosen = {}
    for suffix in model_suffixes:
        for path in sorted(Path(profiles_dir).glob("*.{}.json".format(suffix))):
            user_hash = path.name[: -len(".{}.json".format(suffix))]
            if user_hash in chosen:
                counters["superseded_by_precedence.{}".format(suffix)] += 1
                continue
            chosen[user_hash] = (path, suffix)
            counters["selected.{}".format(suffix)] += 1
    return [(h, p, sfx) for h, (p, sfx) in sorted(chosen.items())]


def load_dir(profiles_dir, model_suffix, counters=None):
    """Yield one cleaned record per user, honouring suffix precedence.

    ``model_suffix`` is a single suffix or an ordered sequence of them; see
    select_profiles for why the working set now needs the sequence form.
    """
    counters = counters if counters is not None else collections.Counter()
    for _user_hash, path, _suffix in select_profiles(
            profiles_dir, model_suffix, counters):
        raw = json.loads(path.read_text(encoding="utf-8"))
        dropped = set(raw) - SCHEMA_KEYS
        if dropped:
            counters["profiles_with_dropped_keys"] += 1
            counters["dropped_keys_total"] += len(dropped)
        rec = {
            "user_hash": raw.get("user_hash"),
            "platform": raw.get("platform"),
            "identity_scope": raw.get("identity_scope"),
            "reporter_type": raw.get("reporter_type"),
            "confidence": raw.get("confidence"),
            "interventions": [],
            "exposures": [],
            "dechallenges": [],
        }
        for e in raw.get("interventions_tried") or []:
            if not isinstance(e, dict):
                counters["malformed_entries"] += 1
                continue
            comma = "," in (e.get("name_raw") or "")
            if comma:
                counters["comma_joined_name_raw"] += 1
            rec["interventions"].append({
                "key": _key_of(e, counters),
                "outcome_class": _clean_enum(
                    e.get("outcome_class"), OUTCOME_CLASSES, counters, "outcome"),
                "status_at_time": _clean_enum(
                    e.get("causative_agent_status_at_time"), STATUSES,
                    counters, "status"),
                "confounded": bool(e.get("confounded_by_dechallenge")),
                "comma_joined": comma,
            })
        for e in raw.get("exposure_reports") or []:
            if not isinstance(e, dict):
                counters["malformed_entries"] += 1
                continue
            rec["exposures"].append({
                "key": _key_of(e, counters),
                "response": _clean_enum(
                    e.get("akathisia_response"), RESPONSES, counters, "response"),
            })
        for e in raw.get("dechallenge_events") or []:
            if not isinstance(e, dict):
                counters["malformed_entries"] += 1
                continue
            rec["dechallenges"].append({
                "key": _key_of(e, counters),
                "direction": _clean_enum(
                    e.get("direction"), DIRECTIONS, counters, "direction"),
            })
        counters["profiles"] += 1
        yield rec
