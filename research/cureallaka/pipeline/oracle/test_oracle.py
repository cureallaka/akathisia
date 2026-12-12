#!/usr/bin/env python3
"""Tests for the corpus oracle. Synthetic rows built here - never real data.

    py -B pipeline/oracle/test_oracle.py
"""

import copy
import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.class_map import FAMILIES  # noqa: E402
from pipeline.oracle import engine, schema, stats  # noqa: E402

BB = "beta blocker"
assert "propranolol" in FAMILIES[BB] and "atenolol" in FAMILIES[BB]


def iv(key, outcome="resolved", status="stopped", confounded=False):
    return {"key": key, "outcome_class": outcome, "status": status,
            "confounded": confounded, "families": []}


def anchor(key="sertraline", status="stopped", course="persisted_over_6_months",
           cessation="taper", onset="on_initiation_or_increase", latency="within_days"):
    return {"key": key, "status_current": status, "course": course,
            "cessation_method": cessation, "onset_context": onset, "latency": latency}


def row(h, named=True, platform="facebook", label=None, pattern=None, completeness=3,
        anchors=(), interventions=(), exposures=(), dechallenges=(), cohorts=(),
        sym=(), pred=(), waves=0, windows=0, horizon=None):
    return {"user_hash": h, "named": named,
            "identity_scope": "durable" if named else "thread",
            "platform": platform, "label": label, "pattern": pattern,
            "completeness": completeness, "anchors": list(anchors),
            "interventions": list(interventions), "exposures": list(exposures),
            "dechallenges": list(dechallenges), "cohorts": list(cohorts),
            "symptom_buckets": list(sym), "predisposition_buckets": list(pred),
            "timeline": {"waves": waves, "windows": windows, "horizon": horizon}}


def q(measure, cohort=(), prediction=None, contrast=None, qid="Q-test-T-01"):
    return {"schema": "corpus-query/v1", "query_id": qid, "title": "t",
            "population": {"cohort": list(cohort)}, "measure": measure,
            "contrast": contrast, "prediction": prediction or {"test": "none", "min_n": 0}}


def ev(spec, rows, prior=None):
    assert schema.validate(spec) == [], schema.validate(spec)
    return engine.evaluate(spec, rows, prior or {})


class StatsTests(unittest.TestCase):
    def test_binomial_exact_value(self):
        self.assertEqual(stats.binom_tail(7, 8, 0.5, "greater"), 9 / 256)
        self.assertEqual(stats.binom_tail(7, 8, 0.5, "greater"), 0.03515625)
        self.assertAlmostEqual(stats.binom_tail(1, 8, 0.5, "less"), 9 / 256, places=15)

    def test_binomial_large_n_no_underflow(self):
        p = stats.binom_tail(4000, 7798, 0.5, "greater")
        self.assertTrue(0.0 < p < 0.05)

    def test_fisher_exact_values(self):
        self.assertAlmostEqual(stats.fisher_exact_2x2(3, 1, 1, 3), 34 / 70, places=12)
        self.assertAlmostEqual(stats.fisher_exact_2x2(10, 0, 0, 10), 2 / 184756, places=15)

    def test_sign_test_is_reexport(self):
        from pipeline.aggregate.within_user import sign_test
        self.assertIs(stats.sign_test, sign_test)

    def test_side_fold_head_to_head(self):
        from pipeline.oracle.render import head_to_head
        small = head_to_head(10, 20)  # matches within_user.sign_test where that one works
        self.assertAlmostEqual(small["p"], stats.sign_test(10, 20)["p"], places=12)
        self.assertEqual((small["verdict"], small["lane"]), ("INCONCLUSIVE", "UNDERPOWERED"))
        big = head_to_head(800, 700)  # past within_user.sign_test's float overflow
        self.assertEqual(big["n"], 1500)
        self.assertEqual((big["verdict"], big["lane"]), ("SUPPORTED", "POWERED_BOUNDED"))
        self.assertEqual(head_to_head(500, 700)["verdict"], "CONTRADICTED")
        self.assertEqual(head_to_head(10, 10)["verdict"], "INSUFFICIENT")  # n = 20 < 25


class SchemaTests(unittest.TestCase):
    def test_missing_query_id(self):
        spec = q({"kind": "cohort_size"})
        del spec["query_id"]
        self.assertTrue(any("query_id" in e for e in schema.validate(spec)))

    def test_unknown_op(self):
        spec = q({"kind": "cohort_size"}, cohort=[{"shoe_size": ["9"]}])
        self.assertTrue(any("unknown op" in e for e in schema.validate(spec)))

    def test_unknown_field_and_bad_enum(self):
        spec = q({"kind": "cohort_size"}, cohort=[{"causative.any": {"course": ["forever"]}}])
        spec["extra"] = 1
        errs = schema.validate(spec)
        self.assertTrue(any("unknown field 'extra'" in e for e in errs))
        self.assertTrue(any("forever" in e for e in errs))

    def test_unknown_family_is_not_a_schema_error(self):
        spec = q({"kind": "four_class", "family": "no such family"})
        self.assertEqual(schema.validate(spec), [])


class EngineTests(unittest.TestCase):
    def test_named_only_with_anon_line(self):
        rows = [row("h1"), row("h2", platform="reddit"), row("h3", named=False)]
        r = ev(q({"kind": "cohort_size"}), rows)
        self.assertEqual(r["counts"]["a"]["users"], 2)
        self.assertEqual(r["counts"]["a"]["by_platform"], {"facebook": 1, "reddit": 1})
        self.assertEqual(r["counts"]["a"]["anon_users"], 1)
        self.assertEqual(r["counts"]["anon"]["users"], 1)
        self.assertEqual(r["cohort_users"]["a"], 2)
        self.assertEqual(r["verdict"], "DESCRIPTIVE")

    def test_key_vs_family(self):
        rows = [row("h1", interventions=[iv("propranolol")]),
                row("h2", interventions=[iv("atenolol", "worsened")]),
                row("h3", interventions=[iv("clonidine")])]
        rk = ev(q({"kind": "four_class", "key": "propranolol"}), rows)
        rf = ev(q({"kind": "four_class", "family": BB}), rows)
        self.assertEqual((rk["counts"]["a"]["users"], rk["counts"]["a"]["positive"]), (1, 1))
        self.assertEqual((rf["counts"]["a"]["users"], rf["counts"]["a"]["negative"]), (2, 1))

    def test_status_at_time_filter(self):
        rows = [row("h1", interventions=[iv("propranolol", status="stopped")]),
                row("h2", interventions=[iv("propranolol", status="ongoing")])]
        r = ev(q({"kind": "four_class", "key": "propranolol", "status_at_time": ["stopped"]}), rows)
        self.assertEqual(r["counts"]["a"]["users"], 1)

    def test_exclude_confounded(self):
        rows = [row("h1", interventions=[iv("propranolol", confounded=True)]),
                row("h2", interventions=[iv("propranolol")])]
        r0 = ev(q({"kind": "four_class", "key": "propranolol"}), rows)
        r1 = ev(q({"kind": "four_class", "key": "propranolol", "exclude_confounded": True}), rows)
        self.assertEqual((r0["counts"]["a"]["users"], r1["counts"]["a"]["users"]), (2, 1))

    def test_collapse_conflict(self):
        rows = [row("h1", interventions=[iv("propranolol", "resolved"),
                                         iv("propranolol", "worsened")])]
        c = ev(q({"kind": "four_class", "key": "propranolol"}), rows)["counts"]["a"]
        self.assertEqual((c["indeterminate"], c["conflicting"], c["positive"]), (1, 1, 0))

    def test_exposure_priority_and_any(self):
        x = lambda resp: {"key": "caffeine", "response": resp}  # noqa: E731
        rows = [row("h1", exposures=[x("improved"), x("worsened")]),
                row("h2", exposures=[x("worsened"), x("tolerated")]),
                row("h3", exposures=[x("tolerated"), x("unclear")])]
        c = ev(q({"kind": "exposure_response", "key": "caffeine"}), rows)["counts"]["a"]
        self.assertEqual((c["conflicting"], c["worsened"], c["tolerated"], c["users"]), (1, 1, 1, 3))
        a = ev(q({"kind": "exposure_response", "key": "caffeine", "count_mode": "any"}),
               rows)["counts"]["a"]
        self.assertEqual((a["improved"], a["worsened"], a["tolerated"], a["unclear"]), (1, 2, 2, 1))

    def test_dechallenge_priority_and_filters(self):
        d = lambda direction, typ="stop", linked=True: {  # noqa: E731
            "key": "sertraline", "type": typ, "direction": direction, "causative_linked": linked}
        rows = [row("h1", dechallenges=[d("mixed"), d("unchanged")]),
                row("h2", dechallenges=[d("improved"), d("mixed")]),
                row("h3", dechallenges=[d("worsened", typ="reinstatement")]),
                row("h4", dechallenges=[d("worsened", linked=False)])]
        m = {"kind": "dechallenge_direction", "key": "sertraline", "type": ["stop"],
             "causative_linked": True}
        c = ev(q(m), rows)["counts"]["a"]
        self.assertEqual((c["mixed"], c["improved"], c["worsened"], c["users"]), (1, 1, 0, 2))
        m["count_mode"] = "any"
        a = ev(q(m), rows)["counts"]["a"]
        self.assertEqual((a["mixed"], a["unchanged"], a["improved"]), (2, 1, 1))

    def test_causative_any_multi_subfield(self):
        rows = [row("h1", anchors=[anchor(status="stopped", course="persisted_over_6_months")]),
                row("h2", anchors=[anchor(status="stopped", course="resolved_within_4_weeks"),
                                   anchor(status="ongoing", course="persisted_over_6_months")]),
                row("h3", anchors=[anchor(status="stopped", course="ongoing_at_last_report",
                                          cessation="cold_turkey")])]
        pred = {"causative.any": {"status_current": ["stopped"],
                                  "course": ["persisted_over_6_months", "ongoing_at_last_report"],
                                  "cessation_method": ["taper"]}}
        self.assertEqual(ev(q({"kind": "cohort_size"}, [pred]), rows)["cohort_users"]["a"], 1)

    def test_not(self):
        rows = [row("h1", platform="reddit"), row("h2"), row("h3")]
        r = ev(q({"kind": "cohort_size"}, [{"not": {"platform": ["reddit"]}}]), rows)
        self.assertEqual(r["cohort_users"]["a"], 2)

    def test_completeness_min(self):
        rows = [row("h1", completeness=2), row("h2", completeness=4), row("h3", completeness=7)]
        r = ev(q({"kind": "cohort_size"}, [{"completeness_min": 4}]), rows)
        self.assertEqual(r["cohort_users"]["a"], 2)

    def test_prevalence(self):
        rows = [row(f"h{i}", pred=["restless legs"] if i < 3 else []) for i in range(10)]
        spec = q({"kind": "prevalence", "feature": {"predisposition_bucket": "restless legs"}},
                 prediction={"test": "none", "statistic": "prevalence", "min_n": 0})
        r = ev(spec, rows)
        self.assertEqual(r["counts"]["a"], {"numerator": 3, "denominator": 10, "anon_users": 0})
        self.assertAlmostEqual(r["statistic"]["a"], 0.3)

    def test_contrast_cohort_b_fisher(self):
        rows = ([row(f"a{i}", platform="facebook", interventions=[iv("propranolol")]) for i in range(10)]
                + [row(f"b{i}", platform="reddit", interventions=[iv("propranolol", "worsened")])
                   for i in range(10)])
        spec = q({"kind": "four_class", "key": "propranolol"}, [{"platform": ["facebook"]}],
                 contrast={"cohort_b": [{"platform": ["reddit"]}]},
                 prediction={"statistic": "share_positive", "comparator": {"type": "cohort_b"},
                             "expected_direction": "greater", "test": "fisher_exact",
                             "alpha": 0.05, "min_n": 5})
        r = ev(spec, rows)
        self.assertAlmostEqual(r["test"]["p"], 2 / 184756, places=15)
        self.assertEqual(r["verdict"], "SUPPORTED")
        self.assertEqual(r["cohort_users"], {"a": 10, "b": 10})
        self.assertNotIn("approximate", r["test"])

    def test_contrast_measure_b_fisher_overlap(self):
        rows = ([row(f"a{i}", interventions=[iv("propranolol"), iv("clonidine", "worsened")])
                 for i in range(3)]
                + [row("x1", interventions=[iv("propranolol", "worsened")]),
                   row("x2", interventions=[iv("clonidine")])])
        spec = q({"kind": "four_class", "key": "propranolol"},
                 contrast={"measure_b": {"kind": "four_class", "key": "clonidine"}},
                 prediction={"statistic": "share_positive", "comparator": {"type": "measure_b"},
                             "expected_direction": "greater", "test": "fisher_exact", "min_n": 1})
        r = ev(spec, rows)
        self.assertEqual(r["counts"]["overlap_users"], 3)
        self.assertIs(r["test"]["approximate"], True)
        self.assertAlmostEqual(r["test"]["p"], 34 / 70, places=12)
        self.assertEqual(r["verdict"], "INCONCLUSIVE")

    def _eight(self, k_pos):
        return [row(f"h{i}", interventions=[iv("propranolol", "resolved" if i < k_pos else "worsened")])
                for i in range(8)]

    def test_binomial_value_comparator(self):
        spec = q({"kind": "four_class", "key": "propranolol"},
                 prediction={"statistic": "share_positive", "comparator": {"type": "value", "value": 0.5},
                             "expected_direction": "greater", "test": "binomial_exact",
                             "alpha": 0.05, "min_n": 8})
        r = ev(spec, self._eight(7))
        self.assertEqual(r["test"]["p"], 0.03515625)
        self.assertEqual(r["verdict"], "SUPPORTED")
        self.assertEqual(r["power_lane"], "UNDERPOWERED")

    def test_binomial_query_comparator(self):
        rows = self._eight(7)
        base = q({"kind": "four_class", "key": "propranolol"}, qid="Q-test-T-00",
                 prediction={"test": "none", "statistic": "share_positive", "min_n": 0})
        prior = {"Q-test-T-00": copy.deepcopy(ev(base, self._eight(4)))}
        self.assertEqual(prior["Q-test-T-00"]["statistic"]["a"], 0.5)
        spec = q({"kind": "four_class", "key": "propranolol"},
                 prediction={"statistic": "share_positive",
                             "comparator": {"type": "query", "query_id": "Q-test-T-00"},
                             "expected_direction": "greater", "test": "binomial_exact", "min_n": 8})
        r = ev(spec, rows, prior)
        self.assertEqual(r["statistic"]["comparator_value"], 0.5)
        self.assertEqual(r["test"]["p"], 0.03515625)
        self.assertIn("sampling error ignored", r["reason"])
        missing = ev(spec, rows, {})
        self.assertEqual(missing["verdict"], "NOT_EVALUABLE")

    def test_min_n_floor_insufficient(self):
        spec = q({"kind": "four_class", "key": "propranolol"},
                 prediction={"statistic": "share_positive", "comparator": {"type": "value", "value": 0.5},
                             "expected_direction": "greater", "test": "binomial_exact"})
        r = ev(spec, self._eight(7))
        self.assertEqual(r["verdict"], "INSUFFICIENT")
        self.assertIsNone(r["test"]["p"])
        self.assertEqual(r["counts"]["a"]["positive"], 7)

    def test_not_greater(self):
        def spec():
            return q({"kind": "four_class", "key": "propranolol"},
                     prediction={"statistic": "share_positive",
                                 "comparator": {"type": "value", "value": 0.5},
                                 "expected_direction": "not_greater", "test": "binomial_exact",
                                 "min_n": 8})
        self.assertEqual(ev(spec(), self._eight(4))["verdict"], "CONSISTENT")
        rows = [row(f"h{i}", interventions=[iv("propranolol")]) for i in range(10)]
        self.assertEqual(ev(spec(), rows)["verdict"], "CONTRADICTED")

    def test_unknown_family_not_evaluable(self):
        r = ev(q({"kind": "four_class", "family": "no such family"}),
               [row("h1", interventions=[iv("propranolol")])])
        self.assertEqual(r["verdict"], "NOT_EVALUABLE")
        self.assertIn("no such family", r["reason"])

    def test_within_user_sign_test(self):
        rows = [row(f"h{i}", interventions=[iv("propranolol", "resolved"),
                                            iv("clonidine", "worsened")]) for i in range(7)]
        rows.append(row("t", interventions=[iv("propranolol"), iv("clonidine")]))
        rows.append(row("d", interventions=[iv("propranolol", "unclear_mixed"), iv("clonidine")]))
        spec = q({"kind": "within_user", "a": {"key": "propranolol"}, "b": {"key": "clonidine"}},
                 prediction={"statistic": "a_better_share", "comparator": {"type": "value", "value": 0.5},
                             "expected_direction": "greater", "test": "sign_test", "min_n": 5})
        r = ev(spec, rows)
        c = r["counts"]["a"]
        self.assertEqual((c["n_both"], c["a_better"], c["ties"], c["dropped_indeterminate"]), (9, 7, 1, 1))
        self.assertAlmostEqual(r["test"]["p"], 2 / 128)
        self.assertEqual(r["verdict"], "SUPPORTED")

    def test_anchor_course(self):
        rows = [row("h1", anchors=[anchor(course="resolved_within_4_weeks"),
                                   anchor(course="persisted_over_6_months")]),
                row("h2", anchors=[anchor(course="not_stated")]),
                row("h3", anchors=[anchor(status="ongoing")])]
        c = ev(q({"kind": "anchor_course"}), rows)["counts"]["a"]
        self.assertEqual((c["persisted_over_6_months"], c["not_stated"], c["users"]), (1, 1, 2))

    def test_batch_rule(self):
        from pipeline.oracle import run
        rule = {"all": [{"query_id": "Q-a", "verdict_in": ["SUPPORTED"]},
                        {"query_id": "Q-b", "verdict_not_in": ["CONTRADICTED"]}]}
        ok = {"Q-a": {"verdict": "SUPPORTED"}, "Q-b": {"verdict": "INCONCLUSIVE"}}
        bad = {"Q-a": {"verdict": "SUPPORTED"}, "Q-b": {"verdict": "CONTRADICTED"}}
        self.assertEqual(run.batch_verdict(rule, ok), "SATISFIED")
        self.assertEqual(run.batch_verdict(rule, bad), "NOT_SATISFIED")
        self.assertEqual(run.batch_verdict(rule, {"Q-a": {"verdict": "SUPPORTED"}}), "NOT_SATISFIED")
        self.assertIsNone(run.batch_verdict(None, ok))
        labels = {"SATISFIED": "CALIBRATED", "NOT_SATISFIED": "NOT_CALIBRATED"}
        self.assertEqual(run.batch_verdict(rule, ok, labels), "CALIBRATED")
        self.assertEqual(run.batch_verdict(rule, bad, labels), "NOT_CALIBRATED")
        self.assertEqual(schema.validate_batch({"schema": "corpus-query-batch/v1", "batch": "b1",
                                                "registered_by": "x", "batch_rule": rule,
                                                "verdict_labels": labels}, "b1"), [])
        self.assertTrue(schema.validate_batch({"schema": "corpus-query-batch/v1", "batch": "b1",
                                               "registered_by": "x", "batch_rule": rule,
                                               "verdict_labels": {"PASS": "x"}}, "b1"))
        self.assertEqual(schema.validate_batch({"schema": "corpus-query-batch/v1", "batch": "b1",
                                                "registered_by": "x", "batch_rule": rule}, "b1"), [])

    def test_order_puts_dependencies_first(self):
        from pipeline.oracle import run
        dep = q({"kind": "cohort_size"}, qid="Q-z")
        user = q({"kind": "cohort_size"}, qid="Q-a",
                 prediction={"test": "binomial_exact", "statistic": "share_positive",
                             "comparator": {"type": "query", "query_id": "Q-z"},
                             "expected_direction": "greater"})
        self.assertEqual(run.order({"Q-a": (user, ""), "Q-z": (dep, "")}), ["Q-z", "Q-a"])

    def test_deterministic_and_hash_free(self):
        rows = [row("deadbeefcafe0001", interventions=[iv("propranolol")]),
                row("deadbeefcafe0002", interventions=[iv("propranolol", "worsened")]),
                row("deadbeefcafe0003", named=False, interventions=[iv("propranolol")])]
        spec = q({"kind": "four_class", "key": "propranolol"},
                 prediction={"test": "none", "statistic": "share_positive", "min_n": 0})
        a = json.dumps(ev(spec, rows), sort_keys=True, ensure_ascii=False)
        b = json.dumps(ev(spec, rows), sort_keys=True, ensure_ascii=False)
        self.assertEqual(a, b)
        self.assertNotIn('"user_hash"', a)
        for r in rows:
            self.assertNotIn(r["user_hash"], a)


if __name__ == "__main__":
    unittest.main()
