#!/usr/bin/env python3
"""corpus-query/v1 structural validation (SCHEMA.md, Appendix A.2).

validate(spec) -> list of human-readable errors; [] means well-formed.
Only shape is checked here: unknown fields, bad ops, missing required keys,
wrong types, enum values outside the documented vocabularies. A key, family,
bucket, label, pattern, platform or cohort family that does not occur in the
data is NOT a schema error - the engine answers NOT_EVALUABLE for it.
"""

SCHEMA_ID = "corpus-query/v1"
BATCH_SCHEMA_ID = "corpus-query-batch/v1"

STATUS_CURRENT = ("ongoing", "tapering", "stopped", "unknown")
COURSE = ("resolved_within_4_weeks", "resolved_1_to_6_months",
          "persisted_over_6_months", "ongoing_at_last_report", "not_stated")
CESSATION = ("cold_turkey", "taper", "not_stated")
ONSET_CONTEXT = ("on_initiation_or_increase", "during_ongoing_use",
                 "on_or_after_discontinuation", "not_stated")
LATENCY = ("within_days", "within_4_weeks", "one_to_6_months", "over_6_months",
           "not_stated")
STATUS_AT_TIME = ("ongoing", "tapering", "stopped", "unknown", "not_stated")
FOUR = ("positive", "negative", "neutral", "indeterminate")
RESPONSE = ("improved", "worsened", "tolerated", "unclear", "not_stated")
DECH_TYPE = ("stop", "taper", "dose_reduction", "switch", "reinstatement", "not_stated")
DIRECTION = ("improved", "worsened", "unchanged", "mixed", "not_stated")

# predicate -> {subfield: vocabulary tuple | "bool" | "str"}
ANY_SUBFIELDS = {
    "causative.any": {"status_current": STATUS_CURRENT, "course": COURSE,
                      "cessation_method": CESSATION, "onset_context": ONSET_CONTEXT,
                      "latency": LATENCY},
    "intervention.any": {"status_at_time": STATUS_AT_TIME, "four": FOUR,
                         "confounded": "bool"},
    "exposure.any": {"response": RESPONSE},
    "dechallenge.any": {"type": DECH_TYPE, "direction": DIRECTION,
                        "causative_linked": "bool"},
}
LIST_PREDICATES = ("platform", "label", "pattern", "cohort_family")
TIMELINE_FIELDS = ("waves_min", "windows_min", "horizon_months_min")
PREDICATES = (LIST_PREDICATES + tuple(ANY_SUBFIELDS)
              + ("symptom_bucket", "predisposition_bucket", "timeline",
                 "completeness_min", "not"))

MEASURES = {
    "cohort_size": {},
    "four_class": {"status_at_time": STATUS_AT_TIME, "exclude_confounded": "bool"},
    "exposure_response": {"count_mode": ("collapse", "any")},
    "dechallenge_direction": {"type": DECH_TYPE, "causative_linked": "bool",
                              "count_mode": ("collapse", "any")},
    "prevalence": {},
    "anchor_course": {},
    "within_user": {"status_at_time": STATUS_AT_TIME},
}
KEYED_MEASURES = ("four_class", "exposure_response", "dechallenge_direction")
SCALAR_ENUMS = ("count_mode",)  # measure fields that take one value, not a list

STATISTICS = ("share_positive", "share_worsened", "share_improved", "prevalence",
              "a_better_share")
TESTS = ("binomial_exact", "fisher_exact", "sign_test", "none")
DIRECTIONS = ("greater", "less", "not_greater", "not_less", "none")
COMPARATORS = ("value", "cohort_b", "measure_b", "query")

TOP_REQUIRED = ("schema", "query_id", "population", "measure", "prediction")
TOP_OPTIONAL = ("title", "source", "hypothesis_under_test", "contrast")


def _is_str(v):
    return isinstance(v, str) and v.strip() != ""


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _check_list(where, value, vocab, errs):
    if not isinstance(value, list) or not value:
        errs.append(f"{where}: must be a non-empty list")
        return
    for v in value:
        if not isinstance(v, str):
            errs.append(f"{where}: values must be strings")
        elif vocab is not None and v not in vocab:
            errs.append(f"{where}: {v!r} not in vocabulary {list(vocab)}")


def _check_key_family(where, obj, errs, star_ok=False, required=False):
    has_k, has_f = "key" in obj, "family" in obj
    if has_k and has_f:
        errs.append(f"{where}: 'key' and 'family' are mutually exclusive")
    if required and not (has_k or has_f):
        errs.append(f"{where}: needs 'key' or 'family'")
    if has_k and not _is_str(obj["key"]):
        errs.append(f"{where}.key: must be a non-empty string")
    if has_k and obj["key"] == "*" and not star_ok:
        errs.append(f"{where}.key: '*' not allowed here")
    if has_f and not _is_str(obj["family"]):
        errs.append(f"{where}.family: must be a non-empty string")


def _check_predicate(where, pred, errs):
    if not isinstance(pred, dict) or len(pred) != 1:
        errs.append(f"{where}: a predicate is an object with exactly one op")
        return
    op, val = next(iter(pred.items()))
    if op not in PREDICATES:
        errs.append(f"{where}: unknown op {op!r}")
        return
    w = f"{where}.{op}"
    if op in LIST_PREDICATES:
        _check_list(w, val, None, errs)
    elif op in ANY_SUBFIELDS:
        if not isinstance(val, dict):
            errs.append(f"{w}: must be an object")
            return
        allowed = ANY_SUBFIELDS[op]
        _check_key_family(w, val, errs)
        for f, v in val.items():
            if f in ("key", "family"):
                continue
            if f not in allowed:
                errs.append(f"{w}: unknown field {f!r}")
            elif allowed[f] == "bool":
                if not isinstance(v, bool):
                    errs.append(f"{w}.{f}: must be true/false")
            else:
                _check_list(f"{w}.{f}", v, allowed[f], errs)
    elif op in ("symptom_bucket", "predisposition_bucket"):
        if not _is_str(val):
            errs.append(f"{w}: must be a bucket name string")
    elif op == "timeline":
        if not isinstance(val, dict) or not val:
            errs.append(f"{w}: must be a non-empty object")
            return
        for f, v in val.items():
            if f not in TIMELINE_FIELDS:
                errs.append(f"{w}: unknown field {f!r}")
            elif not _is_int(v) or v < 0:
                errs.append(f"{w}.{f}: must be a non-negative integer")
    elif op == "completeness_min":
        if not _is_int(val) or not 0 <= val <= 7:
            errs.append(f"{w}: must be an integer 0-7")
    elif op == "not":
        _check_predicate(w, val, errs)


def _check_cohort(where, cohort, errs):
    if not isinstance(cohort, list):
        errs.append(f"{where}: must be a list of predicates")
        return
    for i, p in enumerate(cohort):
        _check_predicate(f"{where}[{i}]", p, errs)


def _check_measure(where, m, errs):
    if not isinstance(m, dict):
        errs.append(f"{where}: must be an object")
        return
    kind = m.get("kind")
    if kind not in MEASURES:
        errs.append(f"{where}.kind: unknown measure {kind!r}")
        return
    allowed = MEASURES[kind]
    extra = {"kind"}
    if kind in KEYED_MEASURES:
        _check_key_family(where, m, errs, star_ok=True, required=True)
        extra |= {"key", "family"}
    if kind == "prevalence":
        extra.add("feature")
        if "feature" not in m:
            errs.append(f"{where}: prevalence needs 'feature'")
        else:
            _check_predicate(f"{where}.feature", m["feature"], errs)
    if kind == "within_user":
        extra |= {"a", "b"}
        for side in ("a", "b"):
            s = m.get(side)
            if not isinstance(s, dict):
                errs.append(f"{where}.{side}: must be {{key}} or {{family}}")
                continue
            _check_key_family(f"{where}.{side}", s, errs, required=True)
            for f in s:
                if f not in ("key", "family"):
                    errs.append(f"{where}.{side}: unknown field {f!r}")
    for f, v in m.items():
        if f in extra:
            continue
        if f not in allowed:
            errs.append(f"{where}: unknown field {f!r} for {kind}")
        elif allowed[f] == "bool":
            if not isinstance(v, bool):
                errs.append(f"{where}.{f}: must be true/false")
        elif f in SCALAR_ENUMS:
            if v not in allowed[f]:
                errs.append(f"{where}.{f}: {v!r} not in {list(allowed[f])}")
        else:
            _check_list(f"{where}.{f}", v, allowed[f], errs)


def _check_prediction(p, errs):
    if not isinstance(p, dict):
        errs.append("prediction: must be an object")
        return
    known = ("statistic", "comparator", "expected_direction", "test", "alpha", "min_n")
    for f in p:
        if f not in known:
            errs.append(f"prediction: unknown field {f!r}")
    test = p.get("test")
    if test not in TESTS:
        errs.append(f"prediction.test: unknown test {test!r}")
    if "statistic" in p and p["statistic"] not in STATISTICS:
        errs.append(f"prediction.statistic: unknown statistic {p['statistic']!r}")
    if "expected_direction" in p and p["expected_direction"] not in DIRECTIONS:
        errs.append(f"prediction.expected_direction: unknown {p['expected_direction']!r}")
    if "alpha" in p and (isinstance(p["alpha"], bool) or not isinstance(p["alpha"], (int, float))
                         or not 0 < p["alpha"] < 1):
        errs.append("prediction.alpha: must be a number in (0, 1)")
    if "min_n" in p and (not _is_int(p["min_n"]) or p["min_n"] < 0):
        errs.append("prediction.min_n: must be a non-negative integer")
    if "comparator" in p:
        c = p["comparator"]
        if not isinstance(c, dict) or c.get("type") not in COMPARATORS:
            errs.append("prediction.comparator: needs type in " + str(list(COMPARATORS)))
        else:
            ct = c["type"]
            fields = {"value": ("type", "value"), "query": ("type", "query_id")}.get(ct, ("type",))
            for f in c:
                if f not in fields:
                    errs.append(f"prediction.comparator: unknown field {f!r}")
            if ct == "value" and (isinstance(c.get("value"), bool)
                                  or not isinstance(c.get("value"), (int, float))
                                  or not 0 <= c["value"] <= 1):
                errs.append("prediction.comparator.value: must be a number in [0, 1]")
            if ct == "query" and not _is_str(c.get("query_id")):
                errs.append("prediction.comparator.query_id: must be a string")
    if test in TESTS and test != "none":
        for f in ("statistic", "comparator", "expected_direction"):
            if f not in p:
                errs.append(f"prediction: test {test!r} requires {f!r}")


def validate(spec):
    errs = []
    if not isinstance(spec, dict):
        return ["spec: must be a JSON object"]
    for f in TOP_REQUIRED:
        if f not in spec:
            errs.append(f"missing required key {f!r}")
    for f in spec:
        if f not in TOP_REQUIRED + TOP_OPTIONAL:
            errs.append(f"unknown field {f!r}")
    if "schema" in spec and spec["schema"] != SCHEMA_ID:
        errs.append(f"schema: must be {SCHEMA_ID!r}")
    if "query_id" in spec and not (_is_str(spec["query_id"]) and spec["query_id"].startswith("Q-")):
        errs.append("query_id: must be a string starting 'Q-'")
    for f in ("title", "hypothesis_under_test"):
        if f in spec and not isinstance(spec[f], str):
            errs.append(f"{f}: must be a string")
    if "source" in spec and not isinstance(spec["source"], dict):
        errs.append("source: must be an object")
    pop = spec.get("population")
    if "population" in spec:
        if not isinstance(pop, dict) or set(pop) != {"cohort"}:
            errs.append("population: must be {\"cohort\": [...]}")
        else:
            _check_cohort("population.cohort", pop["cohort"], errs)
    if "measure" in spec:
        _check_measure("measure", spec["measure"], errs)
    con = spec.get("contrast")
    if con is not None:
        if not isinstance(con, dict) or len(con) != 1 or next(iter(con)) not in ("cohort_b", "measure_b"):
            errs.append("contrast: must be null, {\"cohort_b\": [...]} or {\"measure_b\": {...}}")
        elif "cohort_b" in con:
            _check_cohort("contrast.cohort_b", con["cohort_b"], errs)
        else:
            _check_measure("contrast.measure_b", con["measure_b"], errs)
            mk = spec.get("measure", {}).get("kind") if isinstance(spec.get("measure"), dict) else None
            if isinstance(con["measure_b"], dict) and con["measure_b"].get("kind") != mk:
                errs.append("contrast.measure_b: must be the same kind as measure")
    if "prediction" in spec:
        _check_prediction(spec["prediction"], errs)
    return errs


def validate_batch(batch, batch_id):
    errs = []
    if not isinstance(batch, dict):
        return ["batch.json: must be an object"]
    known = ("schema", "batch", "registered_by", "operationalized_by", "batch_rule",
             "verdict_labels")
    labels = batch.get("verdict_labels")
    if labels is not None and not (isinstance(labels, dict)
                                   and set(labels) == {"SATISFIED", "NOT_SATISFIED"}
                                   and all(_is_str(v) for v in labels.values())):
        errs.append("batch.json: verdict_labels must map SATISFIED and NOT_SATISFIED to strings")
    for f in batch:
        if f not in known:
            errs.append(f"batch.json: unknown field {f!r}")
    if batch.get("schema") != BATCH_SCHEMA_ID:
        errs.append(f"batch.json: schema must be {BATCH_SCHEMA_ID!r}")
    if batch.get("batch") != batch_id:
        errs.append("batch.json: 'batch' must equal the directory name")
    if not _is_str(batch.get("registered_by")):
        errs.append("batch.json: 'registered_by' required")
    rule = batch.get("batch_rule")
    if rule is not None:
        if not isinstance(rule, dict) or set(rule) != {"all"} or not isinstance(rule["all"], list):
            errs.append("batch.json: batch_rule must be null or {\"all\": [...]}")
        else:
            for i, c in enumerate(rule["all"]):
                ok = (isinstance(c, dict) and _is_str(c.get("query_id"))
                      and len(c) == 2 and (isinstance(c.get("verdict_in"), list)
                                           or isinstance(c.get("verdict_not_in"), list)))
                if not ok:
                    errs.append(f"batch.json: batch_rule.all[{i}] malformed")
    return errs
