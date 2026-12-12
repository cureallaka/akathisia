#!/usr/bin/env python3
"""corpus-query/v1 -> corpus-result/v1 (SCHEMA.md; brief Appendix A.2-A.3).

evaluate(spec, rows, prior_results) answers one well-formed query (run
schema.validate first) over oracle rows (rows.oracle_rows(), or synthetic
rows in tests). Counts only: the result carries counts, shares, p-values,
enum verdicts and version ids - never a user_hash, never a key list per user.

Semantics reused, not re-implemented: aggregate.four_class / collapse
(one class per user per key; differing classes -> indeterminate +
conflicting), class_map.FAMILIES for `family`, analysis2.COHORTS for
`cohort_family`, within_user.sign_test. Population is always named users
(constraint 7); thread-scoped users are measured on a separate `anon` line
and never enter a denominator, a floor or a power lane.

Decisions the schema leaves open (logged in the handoff LOG, T1):
- a key/family/label/pattern/platform/bucket/cohort family that the data
  does not contain -> NOT_EVALUABLE (a key is checked against the entry type
  the predicate or measure reads: anchors, interventions, exposures,
  dechallenges);
- binomial_exact: `test.p` is the one-sided tail in the expected direction
  (for not_greater / not_less, the tail in the excluded direction);
  CONTRADICTED for greater/less needs the opposite one-sided tail < alpha,
  and that tail is stated in `reason`;
- `"key": "*"` pools (user, key) pairs, which are not distinct users, so its
  power lane is always UNDERPOWERED (constraint 7's pooled bar has no lane);
- with no statistic (test "none"), `min_n` applies to the measure's unit
  count (users, pairs, n_both or denominator);
- INSUFFICIENT reports counts and shares but computes no p-value.
"""

import collections
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import POWER_BAR, collapse, four_class  # noqa: E402
from pipeline.aggregate.analysis2 import COHORTS, SYMPTOM_BUCKETS  # noqa: E402
from pipeline.aggregate.class_map import FAMILIES  # noqa: E402
from pipeline.aggregate.load_profiles import VARIANT_KEYS  # noqa: E402
from pipeline.atlas.features import PREDISPOSITION_BUCKETS  # noqa: E402
from pipeline.oracle import stats  # noqa: E402
from pipeline.oracle.schema import COURSE, FOUR  # noqa: E402

RESULT_SCHEMA = "corpus-result/v1"
ENTRY_TYPES = ("anchors", "interventions", "exposures", "dechallenges")
ANY_OPS = {  # predicate -> (row field, {query subfield: entry field})
    "causative.any": ("anchors", {}),
    "intervention.any": ("interventions", {"status_at_time": "status"}),
    "exposure.any": ("exposures", {}),
    "dechallenge.any": ("dechallenges", {}),
}
EXPO_PRIORITY = ("worsened", "improved", "tolerated", "unclear", "not_stated")
DECH_PRIORITY = ("worsened", "improved", "mixed", "unchanged", "not_stated")
EXPO_CLASSES = ("improved", "worsened", "tolerated", "unclear", "not_stated")
DECH_CLASSES = ("improved", "worsened", "unchanged", "mixed", "not_stated")
COURSE_ORDER = ("persisted_over_6_months", "ongoing_at_last_report",
                "resolved_1_to_6_months", "resolved_within_4_weeks")
SCORE = {"positive": 1, "neutral": 0, "negative": -1}
# statistic -> (measure kinds, numerator count, denominator counts or None)
STATISTIC_DEFS = {
    "share_positive": (("four_class",), "positive", ("positive", "negative")),
    "share_worsened": (("exposure_response", "dechallenge_direction"), "worsened",
                       ("worsened", "improved")),
    "share_improved": (("exposure_response", "dechallenge_direction"), "improved",
                       ("improved", "worsened")),
    "prevalence": (("prevalence",), "numerator", None),
    "a_better_share": (("within_user",), "a_better", ("a_better", "b_better")),
}
UNIT_FIELD = ("users", "pairs", "n_both", "denominator")


class NotEvaluable(Exception):
    pass


def _vocab(rows):
    keys = {t: set() for t in ENTRY_TYPES}
    vals = {"platform": set(), "label": set(), "pattern": set()}
    for r in rows:
        for t in ENTRY_TYPES:
            keys[t].update(e["key"] for e in r.get(t) or ())
        for v in vals:
            if r.get(v) is not None:
                vals[v].add(r[v])
    return keys, vals


def _norm_key(k):
    k = k.strip().lower()
    return VARIANT_KEYS.get(k, k)


def _matcher(obj, etype, keys):
    """Entry predicate for an object's key/family (or everything)."""
    if "key" in obj:
        if obj["key"] == "*":
            return lambda e: True
        k = _norm_key(obj["key"])
        if k not in keys[etype]:
            raise NotEvaluable(f"key {obj['key']!r} not present in {etype}")
        return lambda e: e["key"] == k
    if "family" in obj:
        fam = obj["family"]
        if fam not in FAMILIES:
            raise NotEvaluable(f"family {fam!r} not in class_map.FAMILIES")
        members = set(FAMILIES[fam])
        if not members & keys[etype]:
            raise NotEvaluable(f"family {fam!r} has no member present in {etype}")
        return lambda e: e["key"] in members
    return lambda e: True


def _field(e, name):
    return four_class(e["outcome_class"]) if name == "four" else e[name]


def _entry_filter(obj, etype, keys, rename):
    km = _matcher(obj, etype, keys)
    conds = []
    for f, v in obj.items():
        if f in ("key", "family"):
            continue
        conds.append((rename.get(f, f), (v,) if isinstance(v, bool) else frozenset(v)))
    return lambda e: km(e) and all(_field(e, f) in allowed for f, allowed in conds)


def _compile(pred, vocab):
    keys, vals = vocab
    op, val = next(iter(pred.items()))
    if op in ("platform", "label", "pattern"):
        missing = sorted(v for v in val if v not in vals[op])
        if missing:
            raise NotEvaluable(f"{op} value(s) {missing} not present in the data")
        s = set(val)
        return lambda r: r.get(op) in s
    if op == "cohort_family":
        missing = sorted(v for v in val if v not in COHORTS)
        if missing:
            raise NotEvaluable(f"cohort_family {missing} not in analysis2.COHORTS")
        s = set(val)
        return lambda r: bool(s.intersection(r["cohorts"]))
    if op in ANY_OPS:
        field, rename = ANY_OPS[op]
        ok = _entry_filter(val, field, keys, rename)
        return lambda r: any(ok(e) for e in r[field])
    if op == "symptom_bucket":
        if val not in SYMPTOM_BUCKETS:
            raise NotEvaluable(f"symptom_bucket {val!r} not in analysis2.SYMPTOM_BUCKETS")
        return lambda r: val in r["symptom_buckets"]
    if op == "predisposition_bucket":
        if val not in PREDISPOSITION_BUCKETS:
            raise NotEvaluable(f"predisposition_bucket {val!r} not in PREDISPOSITION_BUCKETS")
        return lambda r: val in r["predisposition_buckets"]
    if op == "timeline":
        def tl(r):
            t = r["timeline"]
            if "waves_min" in val and t["waves"] < val["waves_min"]:
                return False
            if "windows_min" in val and t["windows"] < val["windows_min"]:
                return False
            if "horizon_months_min" in val and (t["horizon"] is None
                                                or t["horizon"] < val["horizon_months_min"]):
                return False
            return True
        return tl
    if op == "completeness_min":
        return lambda r: r["completeness"] >= val
    if op == "not":
        inner = _compile(val, vocab)
        return lambda r: not inner(r)
    raise NotEvaluable(f"predicate {op!r} not computable")


def _cohort(preds, rows, vocab):
    fs = [_compile(p, vocab) for p in preds]
    return [r for r in rows if all(f(r) for f in fs)]


def _collapse_priority(values, priority):
    s = set(values)
    if "improved" in s and "worsened" in s:
        return "conflicting"
    return next(c for c in priority if c in s)


def _measure(m, vocab):
    """Compile a measure -> fn(rows) -> (counts dict, unit count, set of row ids)."""
    keys, _ = vocab
    kind = m["kind"]
    star = m.get("key") == "*"
    unit = "pairs" if star else "users"

    def groups(ents):
        if not star:
            return [ents]
        by = collections.defaultdict(list)
        for e in ents:
            by[e["key"]].append(e)
        return [by[k] for k in sorted(by)]

    if kind == "cohort_size":
        def run(rs):
            plat = collections.Counter(r["platform"] for r in rs)
            return ({"users": len(rs), "by_platform": dict(sorted(plat.items()))},
                    len(rs), {id(r) for r in rs})
        return run

    if kind == "four_class":
        km = _matcher(m, "interventions", keys)
        st = frozenset(m["status_at_time"]) if m.get("status_at_time") else None
        excl = m.get("exclude_confounded", False)

        def run(rs):
            c, conflicting, units, ids = collections.Counter(), 0, 0, set()
            for r in rs:
                ents = [e for e in r["interventions"] if km(e)
                        and (st is None or e["status"] in st)
                        and not (excl and e["confounded"])]
                for g in groups(ents) if ents else ():
                    cls, conflict = collapse([four_class(e["outcome_class"]) for e in g])
                    c[cls] += 1
                    conflicting += int(conflict)
                    units += 1
                    ids.add(id(r))
            out = {k: c[k] for k in FOUR}
            out.update({"conflicting": conflicting, unit: units})
            return out, units, ids
        return run

    if kind in ("exposure_response", "dechallenge_direction"):
        if kind == "exposure_response":
            field, attr, prio, classes = "exposures", "response", EXPO_PRIORITY, EXPO_CLASSES
            km = _matcher(m, field, keys)
            keep = km
        else:
            field, attr, prio, classes = "dechallenges", "direction", DECH_PRIORITY, DECH_CLASSES
            km = _matcher(m, field, keys)
            types = frozenset(m["type"]) if m.get("type") else None
            linked = m.get("causative_linked")

            def keep(e):
                return (km(e) and (types is None or e["type"] in types)
                        and (linked is None or e["causative_linked"] == linked))
        any_mode = m.get("count_mode", "collapse") == "any"

        def run(rs):
            c, units, ids = collections.Counter(), 0, set()
            for r in rs:
                ents = [e for e in r[field] if keep(e)]
                for g in groups(ents) if ents else ():
                    vals = [e[attr] for e in g]
                    if any_mode:
                        for v in set(vals):
                            c[v] += 1
                    else:
                        c[_collapse_priority(vals, prio)] += 1
                    units += 1
                    ids.add(id(r))
            out = {k: c[k] for k in classes}
            out.update({"conflicting": c["conflicting"], unit: units})
            return out, units, ids
        return run

    if kind == "prevalence":
        feat = _compile(m["feature"], vocab)

        def run(rs):
            hit = [r for r in rs if feat(r)]
            return ({"numerator": len(hit), "denominator": len(rs)}, len(rs),
                    {id(r) for r in hit})
        return run

    if kind == "anchor_course":
        def run(rs):
            c, users, ids = collections.Counter(), 0, set()
            for r in rs:
                courses = [a["course"] for a in r["anchors"] if a["status_current"] == "stopped"]
                if not courses:
                    continue
                best = next((k for k in COURSE_ORDER if k in courses), "not_stated")
                c[best] += 1
                users += 1
                ids.add(id(r))
            out = {k: c[k] for k in COURSE}
            out["users"] = users
            return out, users, ids
        return run

    if kind == "within_user":
        ka = _matcher(m["a"], "interventions", keys)
        kb = _matcher(m["b"], "interventions", keys)
        st = frozenset(m["status_at_time"]) if m.get("status_at_time") else None

        def side(r, km):
            return [four_class(e["outcome_class"]) for e in r["interventions"]
                    if km(e) and (st is None or e["status"] in st)]

        def run(rs):
            n_both = a_b = b_b = ties = dropped = 0
            ids = set()
            for r in rs:
                sa, sb = side(r, ka), side(r, kb)
                if not sa or not sb:
                    continue
                n_both += 1
                ids.add(id(r))
                ca, cb = collapse(sa)[0], collapse(sb)[0]
                if ca == "indeterminate" or cb == "indeterminate":
                    dropped += 1
                elif SCORE[ca] > SCORE[cb]:
                    a_b += 1
                elif SCORE[cb] > SCORE[ca]:
                    b_b += 1
                else:
                    ties += 1
            return ({"n_both": n_both, "a_better": a_b, "b_better": b_b, "ties": ties,
                     "dropped_indeterminate": dropped}, n_both, ids)
        return run

    raise NotEvaluable(f"measure {kind!r} not computable")


def _stat(kind, counts):
    _, num_f, den_f = STATISTIC_DEFS[kind]
    num = counts[num_f]
    n = counts["denominator"] if den_f is None else sum(counts[f] for f in den_f)
    return num, n, (num / n if n else None)


def _two_sided_verdict(p, obs_sign, direction, alpha):
    sig = p is not None and p < alpha
    if direction in ("greater", "less"):
        want = 1 if direction == "greater" else -1
        if sig and obs_sign == want:
            return "SUPPORTED"
        if sig and obs_sign == -want:
            return "CONTRADICTED"
        return "INCONCLUSIVE"
    if direction in ("not_greater", "not_less"):
        excluded = 1 if direction == "not_greater" else -1
        return "CONTRADICTED" if sig and obs_sign == excluded else "CONSISTENT"
    return "INCONCLUSIVE"


def _sign(x):
    return (x > 0) - (x < 0)


def evaluate(spec, rows, prior_results, context=None):
    """One corpus-result/v1 dict. `prior_results`: {query_id: result} of this batch."""
    ctx = context or {}
    pred = spec["prediction"]
    test = pred["test"]
    alpha = pred.get("alpha", 0.05) if test != "none" else None
    min_n = pred.get("min_n", 25)
    direction = pred.get("expected_direction", "none")
    stat_kind = pred.get("statistic")
    res = {
        "schema": RESULT_SCHEMA, "query_id": spec["query_id"],
        "query_sha256": ctx.get("query_sha256"),
        "evaluated_at_commit": ctx.get("evaluated_at_commit"),
        "data": ctx.get("data"),
        "cohort_users": None, "counts": None, "statistic": None,
        "test": {"kind": test, "p": None, "alpha": alpha},
        "verdict": None, "reason": None, "power_lane": "UNDERPOWERED",
        "lane": "HYPOTHESIS",
    }
    notes = []
    try:
        vocab = _vocab(rows)
        named = [r for r in rows if r["named"]]
        anon = [r for r in rows if not r["named"]]
        cohort = spec["population"]["cohort"]
        a_rows, a_anon = _cohort(cohort, named, vocab), _cohort(cohort, anon, vocab)
        m = spec["measure"]
        kind = m["kind"]
        run_a = _measure(m, vocab)
        contrast = spec.get("contrast") or {}
        b_rows, run_b = None, None
        if "cohort_b" in contrast:
            b_rows, run_b = _cohort(contrast["cohort_b"], named, vocab), run_a
        elif "measure_b" in contrast:
            b_rows, run_b = a_rows, _measure(contrast["measure_b"], vocab)
        res["cohort_users"] = {"a": len(a_rows),
                               "b": len(b_rows) if "cohort_b" in contrast else None}
        ca, units_a, ids_a = run_a(a_rows)
        canon, units_anon, _ = run_a(a_anon)
        ca["anon_users"] = units_anon
        counts = {"a": ca, "b": None, "anon": canon}
        cb, units_b, ids_b = (None, None, None)
        if run_b is not None:
            cb, units_b, ids_b = run_b(b_rows)
            counts["b"] = cb
        if "measure_b" in contrast:
            counts["overlap_users"] = len(ids_a & ids_b)
        res["counts"] = counts

        if kind in ("cohort_size", "anchor_course") and (test != "none" or stat_kind):
            raise NotEvaluable(f"measure {kind!r} has no statistic; use test 'none'")
        if stat_kind and kind not in STATISTIC_DEFS[stat_kind][0]:
            raise NotEvaluable(f"statistic {stat_kind!r} is not computable from measure {kind!r}")

        comp = pred.get("comparator") or {}
        comp_value = None
        if test == "binomial_exact":
            if run_b is not None:
                raise NotEvaluable("binomial_exact compares one arm with a value; drop the contrast")
            if comp.get("type") == "value":
                comp_value = float(comp["value"])
            elif comp.get("type") == "query":
                prior = prior_results.get(comp["query_id"])
                if prior is None:
                    raise NotEvaluable(f"comparator query {comp['query_id']!r} not evaluated in this batch")
                comp_value = (prior.get("statistic") or {}).get("a")
                if comp_value is None:
                    raise NotEvaluable(f"comparator query {comp['query_id']!r} has no statistic value")
                notes.append(f"comparator = statistic of {comp['query_id']} treated as fixed "
                             "(its sampling error ignored)")
            else:
                raise NotEvaluable("binomial_exact needs a 'value' or 'query' comparator")
        elif test == "fisher_exact":
            want = "cohort_b" if "cohort_b" in contrast else "measure_b" if "measure_b" in contrast else None
            if want is None or comp.get("type") != want:
                raise NotEvaluable("fisher_exact needs a contrast and the matching comparator type")
        elif test == "sign_test":
            if kind != "within_user":
                raise NotEvaluable("sign_test needs the within_user measure")
            if comp.get("type") != "value" or comp.get("value") != 0.5:
                raise NotEvaluable("sign_test tests a_better_share against 0.5; comparator must be value 0.5")
            comp_value = 0.5

        if stat_kind:
            num_a, n_a, val_a = _stat(stat_kind, ca)
            num_b, n_b, val_b = _stat(stat_kind, cb) if cb is not None else (None, None, None)
            res["statistic"] = {"kind": stat_kind, "a": val_a, "n_a": n_a, "b": val_b,
                                "n_b": n_b, "comparator_value": comp_value}
            ns = [n_a] + ([n_b] if cb is not None else [])
        else:
            ns = [units_a] + ([units_b] if cb is not None else [])

        pooled = m.get("key") == "*" or (contrast.get("measure_b") or {}).get("key") == "*"
        if pooled:
            notes.append("pooled '*' measure counts (user, key) pairs: power lane fixed UNDERPOWERED")
        elif all(n >= POWER_BAR for n in ns):
            res["power_lane"] = "POWERED_BOUNDED"

        if any(n < min_n for n in ns):
            res["verdict"] = "INSUFFICIENT"
            notes.insert(0, f"denominator below min_n={min_n}")
        elif test == "none":
            res["verdict"] = "DESCRIPTIVE"
        elif test == "binomial_exact":
            up = stats.binom_tail(num_a, n_a, comp_value, "greater")
            down = stats.binom_tail(num_a, n_a, comp_value, "less")
            if direction == "greater":
                p, p_opp = up, down
            elif direction == "less":
                p, p_opp = down, up
            elif direction == "not_greater":
                p, p_opp = up, None
            elif direction == "not_less":
                p, p_opp = down, None
            else:
                p, p_opp = min(1.0, 2 * min(up, down)), None
            res["test"]["p"] = p
            if direction in ("greater", "less"):
                if p < alpha:
                    res["verdict"] = "SUPPORTED"
                elif p_opp < alpha:
                    res["verdict"] = "CONTRADICTED"
                    notes.append(f"opposite one-sided tail p={p_opp!r}")
                else:
                    res["verdict"] = "INCONCLUSIVE"
            elif direction in ("not_greater", "not_less"):
                res["verdict"] = "CONTRADICTED" if p < alpha else "CONSISTENT"
            else:
                res["verdict"] = "INCONCLUSIVE"
                notes.append("expected_direction 'none': two-sided p, no directional verdict")
        elif test == "fisher_exact":
            p = stats.fisher_exact_2x2(num_a, n_a - num_a, num_b, n_b - num_b)
            res["test"]["p"] = p
            if "measure_b" in contrast:
                res["test"]["approximate"] = True
            res["verdict"] = _two_sided_verdict(p, _sign(num_a * n_b - num_b * n_a),
                                                direction, alpha)
        elif test == "sign_test":
            p = stats.sign_test(ca["a_better"], ca["b_better"])["p"]
            res["test"]["p"] = p
            res["verdict"] = _two_sided_verdict(p, _sign(ca["a_better"] - ca["b_better"]),
                                                direction, alpha)
    except NotEvaluable as e:
        res["verdict"] = "NOT_EVALUABLE"
        notes.insert(0, str(e))
        res["power_lane"] = "UNDERPOWERED"
    res["reason"] = "; ".join(notes) if notes else None
    return res
