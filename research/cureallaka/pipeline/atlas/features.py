#!/usr/bin/env python3
"""Profile -> sparse feature row. The atlas's only reader of profile JSON.

    python pipeline/atlas/features.py          # smoke: build rows, print counts

Everything downstream of this module sees numbers, enums and bucket names -
never a symptom string, never a predisposition mention, never a note, never a
corpus ref. That is the privacy contract in docs/PROFILE_ATLAS_PLAN.md s5.8
enforced by construction: free text is reduced to documented keyword BUCKETS
here (the same regex vocabulary pipeline/aggregate/analysis2.py already uses
for symptoms, plus a new one for predispositions, both versioned below) and
the strings themselves are dropped on the floor.

Provenance fields (platform, identity_scope, reporter_type, extractor,
confidence, completeness, n_items) are carried on the row but are NOT
features: the OpenEvidence review (plan s11, view 2) requires them as
colour-by axes precisely so that a cluster that is really a platform or a
completeness artifact is visible as one. Putting them in the feature set
would guarantee the clusters split on provenance and hide that.

Constraint 6: every rule that changes a feature name or a bucket regex bumps
PARAMS_VERSION; derive.py records it in PARAMS.md with a hash of the
vocabulary.
"""

import collections
import hashlib
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import (  # noqa: E402
    MODEL_SUFFIX, SOURCES, four_class)
from pipeline.aggregate.analysis2 import COHORTS, SYMPTOM_BUCKETS  # noqa: E402
from pipeline.aggregate.class_map import FAMILIES  # noqa: E402
from pipeline.aggregate.load_profiles import (  # noqa: E402
    DIRECTIONS, OUTCOME_CLASSES, RESPONSES, STATUSES, UNNORMALIZED,
    VARIANT_KEYS, select_profiles)

PARAMS_VERSION = "atlas-features/1.0.0"

# Feature-inclusion floor. A key that fewer users than this report becomes
# no feature at all (it would only add noise to a Jaccard distance); the
# family-level feature still carries it. Counted over ALL profiles, durable
# and thread-scoped alike - features are for the embedding, not for
# constraint 7, which is applied downstream on named users only.
MIN_USERS_KEY_FEATURE = 30

# Predisposition buckets - documented keyword regexes over the extractor's
# paraphrases (the mention strings are the model's words, never the
# subject's, but they are still free text and never leave this module).
# Coarse by design, a string may hit several, unmatched strings are counted
# as unbucketed rather than dropped. Designed 2026-09-19 from a
# token-frequency pass over the 8,009 mentions in the working set; no mention
# text was copied anywhere.
PREDISPOSITION_BUCKETS = {
    "anxiety/panic disorder": r"\banxi|\bpanic|\bgad\b|generali[sz]ed",
    "depression/bipolar/mood": r"depress|bipolar|\bmood\b|dysthym|\bmania|\bmanic",
    "ocd": r"obsess|compuls|\bocd\b",
    "ptsd/trauma": r"ptsd|post-?traumatic|\btrauma|\babuse",
    "adhd/autism/neurodevelopmental": r"\badhd\b|attention[- ]deficit|hyperactiv|autis|asperger|neurodiverg",
    "psychosis/schizophrenia": r"psychos|psychotic|schizo",
    "prior drug sensitivity/adverse reaction": r"sensitiv|adverse|paradox|intoleran|hypersensitiv|\breaction|poor metaboli|slow metaboli",
    "prior akathisia episode": r"akathisia.*(prior|previous|earlier|past|predat|before|first)|(prior|previous|earlier|past|predat).*akathisia|episode of akathisia",
    "benzodiazepine/withdrawal history": r"benzo|withdrawal|taper|dependen|protracted",
    "antidepressant/antipsychotic history": r"antidepress|\bssri|\bsnri|antipsychotic|neuroleptic|psychiatric medication|psychotropic",
    "thyroid/endocrine": r"thyroid|hashimoto|graves|hypothyr|hyperthyr|cortisol|adrenal|endocrin",
    "iron/vitamin/mineral deficiency": r"\biron\b|ferritin|anemi|anaemi|deficien|\bb12\b|vitamin d\b|folate|\blow (iron|ferritin|b12|vitamin|magnesium|zinc)",
    "mast cell/histamine/allergy": r"mast cell|mcas|histamin|allerg|eczema|asthma|urticaria",
    "infection/lyme/covid/mold": r"infection|lyme|covid|viral|epstein|\bebv\b|\bmold|mould|sepsis|\bpandas\b|\bstrep",
    "autoimmune/inflammatory": r"autoimmun|lupus|rheumat|crohn|colitis|celiac|coeliac|psoria|sjogren|inflammat",
    "dysautonomia/pots/cardiac": r"dysautonom|\bpots\b|orthostat|tachycard|palpitat|arrhythm|cardiac|heart (condition|disease|problem)",
    "genetic/pharmacogenomic": r"genetic|\bgene\b|mthfr|\bcyp|pharmacogen|variant|polymorph|genesight|hereditar",
    "migraine/headache": r"migrain|headache",
    "chronic pain/fibromyalgia": r"fibromyalg|chronic pain|\bpain\b|arthritis|back injur|neuropath",
    "neurological/brain injury": r"brain injur|concussion|\btbi\b|head injur|seizure|epilep|neurolog|parkinson|tremor|dystonia|tourette|\btics?\b|movement disorder",
    "sleep disorder/insomnia": r"insomnia|sleep (disorder|apnea|apnoea|problem|issue)|narcolep|apnea|apnoea",
    "restless legs": r"restless leg|\brls\b",
    "family history": r"family history|\bmother\b|\bfather\b|\bsibling|\bsister\b|\bbrother\b|\bparent|runs in the family|relatives?\b",
    "substance use history": r"alcohol|drinking|cannabis|marijuana|cocaine|methamphet|opioid use|substance|addict|\bsober",
    "hypermobility/eds/connective tissue": r"hypermobil|ehlers|\beds\b|connective tissue|marfan",
    "gi/gut/microbiome": r"\bgut\b|microbiom|\bibs\b|gastro|\bsibo\b|leaky|dysbios",
    "hormonal/reproductive": r"pregnan|postpartum|post-?natal|menopaus|perimenopaus|hormon|\bpcos\b|endometri|hysterect|childbirth",
    "prior eps/tardive/movement reaction": r"tardive|dyskines|extrapyramid|\beps\b|dystonic|parkinsonism",
}
PRED_RES = {k: re.compile(v, re.I) for k, v in PREDISPOSITION_BUCKETS.items()}
SYM_RES = {k: re.compile(v, re.I) for k, v in SYMPTOM_BUCKETS.items()}

ONSET_CONTEXTS = ("on_initiation_or_increase", "during_ongoing_use",
                  "on_or_after_discontinuation", "not_stated")
LATENCIES = ("within_days", "within_4_weeks", "one_to_6_months",
             "over_6_months", "not_stated")
COURSES = ("resolved_within_4_weeks", "resolved_1_to_6_months",
           "persisted_over_6_months", "ongoing_at_last_report", "not_stated")
STATUS_CURRENT = ("ongoing", "tapering", "stopped", "unknown")
CESSATION = ("cold_turkey", "taper")
DECH_TYPES = ("stop", "taper", "dose_reduction", "switch", "reinstatement")
REMOVAL_TYPES = {"stop", "taper", "dose_reduction", "switch"}

KEY_TO_FAMILIES = collections.defaultdict(set)
for _fam, _members in FAMILIES.items():
    for _m in _members:
        KEY_TO_FAMILIES[_m].add(_fam)

# The seven content arrays; "completeness" is how many of them are non-empty.
CONTENT_ARRAYS = ("causative_agents", "timeline", "dechallenge_events",
                  "interventions_tried", "exposure_reports", "key_symptoms",
                  "predisposition_mentions")


def vocabulary_hash():
    """Hash of every rule that shapes a feature name - goes into PARAMS.md."""
    blob = json.dumps({
        "version": PARAMS_VERSION,
        "min_users_key_feature": MIN_USERS_KEY_FEATURE,
        "symptom_buckets": SYMPTOM_BUCKETS,
        "predisposition_buckets": PREDISPOSITION_BUCKETS,
        "families": {k: sorted(v) for k, v in FAMILIES.items()},
        "cohorts": {k: sorted(v) for k, v in COHORTS.items()},
        "variant_keys": VARIANT_KEYS,
    }, sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def norm_key(entry):
    nn = entry.get("name_normalized")
    if not isinstance(nn, str) or not nn.strip():
        return UNNORMALIZED
    nn = nn.strip().lower()
    return VARIANT_KEYS.get(nn, nn)


def _enum(value, allowed):
    return value if value in allowed else "not_stated"


def bucket_hits(strings, regexes):
    """Set of bucket names hit by any string; count of strings hitting none."""
    hit = set()
    unbucketed = 0
    for text in strings:
        if not isinstance(text, str):
            continue
        matched = False
        for bucket, rx in regexes.items():
            if rx.search(text):
                hit.add(bucket)
                matched = True
        if not matched:
            unbucketed += 1
    return hit, unbucketed


def load_user_index():
    """user_hash -> n_items (posts + comments) from the step-0 indexes."""
    out = {}
    for rel in ("data/processed/user_index.json",
                "data/processed/reddit/user_index.json"):
        p = REPO_ROOT / rel
        if not p.exists():
            continue
        for row in json.loads(p.read_text(encoding="utf-8")):
            out[row["user_hash"]] = (row.get("n_posts") or 0) + (row.get("n_comments") or 0)
    return out


def profile_row(raw, extractor, platform, n_items=None):
    """One profile dict -> one row. Never returns any free text.

    Row = provenance + numeric summaries + `features` (a sorted list of
    binary feature names) + the enum-level intervention / dechallenge /
    exposure records the analytic views need, keyed only.
    """
    feats = set()
    row = {
        "user_hash": raw.get("user_hash"),
        "platform": platform,
        "identity_scope": raw.get("identity_scope"),
        "reporter_type": raw.get("reporter_type")
        if raw.get("reporter_type") in ("self", "caregiver", "mixed") else "not_stated",
        "extractor": extractor,
        "confidence": raw.get("confidence")
        if isinstance(raw.get("confidence"), (int, float)) else None,
        "n_items": n_items,
    }
    completeness = 0
    for arr in CONTENT_ARRAYS:
        if raw.get(arr):
            completeness += 1
    row["completeness"] = completeness
    row["anchor_bearing"] = any(isinstance(c, dict) and "onset_context" in c
                                for c in raw.get("causative_agents") or [])

    # --- causative agents + anchors ---
    causative_keys = set()
    anchors = []
    for c in raw.get("causative_agents") or []:
        if not isinstance(c, dict):
            continue
        key = norm_key(c)
        causative_keys.add(key)
        feats.add("cause:" + key)
        for fam in KEY_TO_FAMILIES.get(key, ()):
            feats.add("cause_family:" + fam)
        ctx = _enum(c.get("onset_context"), ONSET_CONTEXTS)
        lat = _enum(c.get("onset_latency_class"), LATENCIES)
        course = _enum(c.get("course_after_stopping"), COURSES)
        anchors.append({
            "key": key, "onset_context": ctx, "latency": lat, "course": course,
            "status_current": _enum(c.get("status_current"), STATUS_CURRENT),
            "cessation_method": _enum(c.get("cessation_method"), CESSATION),
        })
        feats.add("anchor:onset_context=" + ctx)
        feats.add("anchor:latency=" + lat)
        feats.add("anchor:course=" + course)
    row["causative_keys"] = sorted(causative_keys)
    row["anchors"] = anchors
    row["cohorts"] = sorted(name for name, keys in COHORTS.items()
                            if causative_keys & keys)
    if raw.get("polydrug_cascade") is True:
        feats.add("cause:polydrug_cascade")
    if causative_keys:
        feats.add("cause:any_stated")

    # --- interventions ---
    interventions = []
    for e in raw.get("interventions_tried") or []:
        if not isinstance(e, dict):
            continue
        key = norm_key(e)
        outcome = _enum(e.get("outcome_class"), OUTCOME_CLASSES)
        status = _enum(e.get("causative_agent_status_at_time"), STATUSES)
        interventions.append({
            "key": key, "outcome_class": outcome, "four": four_class(outcome),
            "status": status,
            "confounded": bool(e.get("confounded_by_dechallenge")),
            "families": sorted(KEY_TO_FAMILIES.get(key, ())),
        })
        feats.add("tried:" + key)
        for fam in KEY_TO_FAMILIES.get(key, ()):
            feats.add("tried_family:" + fam)
            feats.add("outcome_family:{}={}".format(fam, four_class(outcome)))
    row["interventions"] = interventions

    # --- dechallenge events ---
    dech = []
    for d in raw.get("dechallenge_events") or []:
        if not isinstance(d, dict):
            continue
        key = norm_key(d)
        typ = d.get("type") if d.get("type") in DECH_TYPES else "not_stated"
        direction = _enum(d.get("direction"), DIRECTIONS)
        dfams = KEY_TO_FAMILIES.get(key, set())
        linked = key in causative_keys or any(
            dfams & KEY_TO_FAMILIES.get(c, set()) for c in causative_keys)
        dech.append({"key": key, "type": typ, "direction": direction,
                     "causative_linked": linked, "families": sorted(dfams)})
        feats.add("dech_key:" + key)
        feats.add("dech:{}={}".format(typ, direction))
        if linked:
            feats.add("dech_linked:{}={}".format(
                "reinstatement" if typ == "reinstatement" else "removal", direction))
    row["dechallenges"] = dech

    # --- exposures ---
    exposures = []
    for x in raw.get("exposure_reports") or []:
        if not isinstance(x, dict):
            continue
        key = norm_key(x)
        resp = _enum(x.get("akathisia_response"), RESPONSES)
        exposures.append({"key": key, "response": resp})
        feats.add("exposure:{}={}".format(key, resp))
    row["exposures"] = exposures

    # --- symptoms / predispositions -> buckets only ---
    sym_hits, sym_unb = bucket_hits(
        [s.get("symptom") for s in raw.get("key_symptoms") or [] if isinstance(s, dict)],
        SYM_RES)
    pred_hits, pred_unb = bucket_hits(
        [p.get("mention") for p in raw.get("predisposition_mentions") or []
         if isinstance(p, dict)],
        PRED_RES)
    row["symptom_buckets"] = sorted(sym_hits)
    row["predisposition_buckets"] = sorted(pred_hits)
    row["n_symptom_strings"] = len(raw.get("key_symptoms") or [])
    row["n_symptom_unbucketed"] = sym_unb
    row["n_predisposition_strings"] = len(raw.get("predisposition_mentions") or [])
    row["n_predisposition_unbucketed"] = pred_unb
    for b in sym_hits:
        feats.add("sym:" + b)
    for b in pred_hits:
        feats.add("pred:" + b)

    # --- timeline: numeric summaries only ---
    months, sevs, waves, windows, broke = [], [], 0, 0, 0
    n_tl = 0
    for t in raw.get("timeline") or []:
        if not isinstance(t, dict):
            continue
        n_tl += 1
        m = t.get("month")
        if isinstance(m, int) and not isinstance(m, bool) and 0 <= m <= 600:
            months.append(m)
        s = t.get("severity")
        if isinstance(s, (int, float)) and not isinstance(s, bool) and 0 <= s <= 10:
            sevs.append(float(s))
        if t.get("state") == "wave":
            waves += 1
        elif t.get("state") == "window":
            windows += 1
        b = t.get("broke_it")
        if isinstance(b, str) and b.strip() and b != "not_stated":
            broke += 1
    row["timeline"] = {
        "n_entries": n_tl, "months": sorted(months), "n_severity": len(sevs),
        "severity_first": sevs[0] if sevs else None,
        "severity_last": sevs[-1] if sevs else None,
        "waves": waves, "windows": windows, "broke_it_stated": broke,
        "horizon": max(months) if months else None,
    }
    row["onset_to_first_post_stated"] = raw.get("onset_to_first_post") not in (
        None, "", "not_stated")
    if n_tl:
        feats.add("tl:any")
    if months:
        feats.add("tl:has_months")
        if max(months) >= 12:
            feats.add("tl:horizon>=12mo")
        if max(months) >= 36:
            feats.add("tl:horizon>=36mo")
    if waves:
        feats.add("tl:wave")
    if windows:
        feats.add("tl:window")
    if broke:
        feats.add("tl:broke_it_stated")
    if sevs:
        feats.add("tl:severity_stated")
    if row["onset_to_first_post_stated"]:
        feats.add("tl:onset_to_first_post_stated")

    row["features"] = sorted(feats)
    return row


def build_rows(model_suffixes=MODEL_SUFFIX, sources=SOURCES, counters=None):
    """All working-set rows, one per user, suffix precedence as the loader."""
    counters = counters if counters is not None else collections.Counter()
    n_items = load_user_index()
    rows = []
    for platform, path in sources:
        for user_hash, f, suffix in select_profiles(path, model_suffixes, counters):
            raw = json.loads(f.read_text(encoding="utf-8"))
            rows.append(profile_row(raw, suffix, platform, n_items.get(user_hash)))
    return rows


def dual_arm_rows(sources=SOURCES):
    """(primary_row, stale_row) for every user with a file under BOTH suffixes.

    The glm file is the v0.6.0 profile that precedence selects; the ox file
    beside it is the same user's stale v0.5.0 profile. Comparing them measures
    model + prompt-version disagreement together - the plan's per-arm
    replicate check, honestly labelled.
    """
    pairs = []
    for platform, path in sources:
        path = Path(path)
        for g in sorted(path.glob("*.z-ai_glm-5.3-flash.json")):
            user_hash = g.name.split(".")[0]
            o = path / "{}.stealth_ox-alpha.json".format(user_hash)
            if not o.exists():
                continue
            a = profile_row(json.loads(g.read_text(encoding="utf-8")),
                            "z-ai_glm-5.3-flash", platform)
            b = profile_row(json.loads(o.read_text(encoding="utf-8")),
                            "stealth_ox-alpha", platform)
            pairs.append((a, b))
    return pairs


def feature_vocabulary(rows, min_users=MIN_USERS_KEY_FEATURE):
    """Ordered feature list for the embedding: key-level features need
    >= min_users users; bucket / family / anchor / enum features always in."""
    support = collections.Counter()
    for r in rows:
        for f in r["features"]:
            support[f] += 1
    keep = []
    for f, n in sorted(support.items()):
        prefix = f.split(":", 1)[0]
        if prefix in ("tried", "cause", "dech_key", "exposure") and n < min_users:
            continue
        keep.append(f)
    return keep, support


if __name__ == "__main__":
    counters = collections.Counter()
    rows = build_rows(counters=counters)
    vocab, support = feature_vocabulary(rows)
    print("rows:", len(rows), "loader:", dict(counters))
    print("features observed:", len(support), "kept for embedding:", len(vocab))
    print("vocabulary hash:", vocabulary_hash())
    empties = sum(1 for r in rows if not r["features"])
    print("rows with zero features:", empties)
    byprefix = collections.Counter(f.split(":", 1)[0] for f in vocab)
    print("kept by prefix:", dict(byprefix))
