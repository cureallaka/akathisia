#!/usr/bin/env python3
"""Tests for pipeline/aggregate/within_user.py (pre-registered machinery).

Synthetic in-memory records only — no real profile is read. Proves: the exact
sign test, tie handling, the non-tied floor (INSUFFICIENT), the verdict rule
(PASS/FAIL/INCONCLUSIVE), the indeterminate-drop rule, the named-user scope
rule, and the order-check verdict shape.

Run: python pipeline/aggregate/test_within_user.py
"""

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.within_user import (  # noqa: E402
    ALPHA, MIN_NON_TIED, PAIRS, STRATUM_ALL, analyze, sign_test)


def rec(user_hash, interventions, scope="durable", label="CHRONIC"):
    return {
        "user_hash": user_hash,
        "identity_scope": scope,
        "interventions": [
            {"key": k, "outcome_class": o, "status_at_time": "unknown",
             "confounded": False, "comma_joined": False}
            for k, o in interventions
        ],
    }, label


def run_cases(cases, strata=None, labels=None):
    """cases: list of (user_hash, [(key, outcome_class), ...]) already labelled."""
    records = []
    lab = {}
    for user_hash, ivs, label in cases:
        r, l = rec(user_hash, ivs, label=label)
        records.append(r)
        lab[user_hash] = l
    if labels is not None:
        lab = labels
    return analyze(records, lab, strata=strata)


class TestSignTest(unittest.TestCase):
    def test_zero_non_tied(self):
        self.assertEqual(sign_test(0, 0), {"n": 0, "k": 0, "p": None})

    def test_exact_binomial(self):
        # Two-sided exact test, tail = min(k, n-k): p = 2*sum_{i<=tail} C(n,i)/2^n.
        # k=0 and k=n are the same extreme: p = 2/2^n in both directions.
        self.assertAlmostEqual(sign_test(0, 2)["p"], 0.5)      # 2*C(2,0)/4
        self.assertAlmostEqual(sign_test(0, 4)["p"], 0.125)    # 2*C(4,0)/16
        self.assertAlmostEqual(sign_test(5, 0)["p"], 0.0625)   # 2*C(5,0)/32
        self.assertAlmostEqual(sign_test(6, 0)["p"], 0.03125)  # 2*C(6,0)/64
        self.assertAlmostEqual(sign_test(7, 0)["p"], 0.015625)
        self.assertAlmostEqual(sign_test(9, 0)["p"], 2/512)
        self.assertAlmostEqual(sign_test(10, 0)["p"], 2/1024)
        # balanced-ish mid cases
        self.assertAlmostEqual(sign_test(3, 3)["p"], 1.0)      # k = n-k
        # 2 of 10 one way: p = 2*(C(10,0)+C(10,1)+C(10,2))/1024
        self.assertAlmostEqual(sign_test(2, 8)["p"], 2*56/1024)
        self.assertLess(sign_test(20, 0)["p"], 0.001)
        self.assertLessEqual(sign_test(3, 0)["p"], 1.0)

    def test_symmetric(self):
        # k wins vs n-k wins give the same two-sided p
        self.assertAlmostEqual(sign_test(2, 8)["p"], sign_test(8, 2)["p"])


class TestVerdictRule(unittest.TestCase):
    def test_pass_known_positive_wins(self):
        # 30 A-better vs 0 B-better, no ties: p < 0.001 -> PASS
        cases = [(f"u{i}", [("propranolol", "significantly_improved"),
                            ("benztropine", "worsened")], "CHRONIC")
                 for i in range(30)]
        rows = {(r["pair_id"], r["stratum"]): r
                for r in run_cases(cases)["rows"]}
        r = rows[("propranolol-vs-anticholinergic", "CHRONIC")]
        self.assertEqual(r["verdict"], "PASS")
        self.assertEqual(r["a_better"], 30)
        self.assertEqual(r["b_better"], 0)
        self.assertLess(r["p"], ALPHA)

    def test_fail_known_negative_wins(self):
        cases = [(f"u{i}", [("propranolol", "worsened"),
                            ("benztropine", "significantly_improved")], "CHRONIC")
                 for i in range(30)]
        rows = {(r["pair_id"], r["stratum"]): r
                for r in run_cases(cases)["rows"]}
        r = rows[("propranolol-vs-anticholinergic", "CHRONIC")]
        self.assertEqual(r["verdict"], "FAIL")

    def test_inconclusive_when_balanced(self):
        cases = [(f"u{i}", [("propranolol",
                             "significantly_improved" if i % 2 else "worsened"),
                            ("benztropine",
                             "worsened" if i % 2 else "significantly_improved")],
                  "CHRONIC")
                 for i in range(30)]
        rows = {(r["pair_id"], r["stratum"]): r
                for r in run_cases(cases)["rows"]}
        self.assertEqual(
            rows[("propranolol-vs-anticholinergic", "CHRONIC")]["verdict"],
            "INCONCLUSIVE")

    def test_majority_below_alpha_is_inconclusive(self):
        # 16 A-better vs 14 B-better (n=30): p ~ 0.856 -> INCONCLUSIVE
        cases = [(f"u{i}", [("propranolol",
                             "significantly_improved" if i < 16 else "worsened"),
                            ("benztropine",
                             "worsened" if i < 16 else "significantly_improved")],
                  "CHRONIC")
                 for i in range(30)]
        rows = {(r["pair_id"], r["stratum"]): r
                for r in run_cases(cases)["rows"]}
        self.assertEqual(
            rows[("propranolol-vs-anticholinergic", "CHRONIC")]["verdict"],
            "INCONCLUSIVE")
        self.assertEqual(rows[
            ("propranolol-vs-anticholinergic", "CHRONIC")]["non_tied"], 30)


class TestTieHandling(unittest.TestCase):
    def test_ties_excluded_from_test_but_counted(self):
        # 30 clean A-better users + 40 ties (both neutral) + 40 dropped
        # (propranolol side indeterminate: unclear_mixed)
        cases = []
        for i in range(30):
            cases.append((f"w{i}", [("propranolol", "significantly_improved"),
                                    ("benztropine", "worsened")], "CHRONIC"))
        for i in range(40):
            cases.append((f"t{i}", [("propranolol", "no_effect"),
                                    ("benztropine", "no_effect")], "CHRONIC"))
        for i in range(40):
            cases.append((f"m{i}", [("propranolol", "unclear_mixed"),
                                    ("benztropine", "partially_improved")],
                          "CHRONIC"))
        rows = {(r["pair_id"], r["stratum"]): r
                for r in run_cases(cases)["rows"]}
        r = rows[("propranolol-vs-anticholinergic", "CHRONIC")]
        self.assertEqual(r["ties"], 40)          # neutral/neutral
        self.assertEqual(r["n_both"], 70)        # resolved both sides only
        self.assertEqual(r["dropped_indeterminate"], 40)
        self.assertEqual(r["non_tied"], 30)      # only decisive pairs tested
        self.assertEqual(r["verdict"], "PASS")

    def test_ties_push_below_floor(self):
        # 20 decisive + 10 ties: non_tied 20 < 25 -> INSUFFICIENT despite 20-0
        cases = []
        for i in range(20):
            cases.append((f"w{i}", [("propranolol", "significantly_improved"),
                                    ("benztropine", "worsened")], "CHRONIC"))
        for i in range(10):
            cases.append((f"t{i}", [("propranolol", "no_effect"),
                                    ("benztropine", "no_effect")], "CHRONIC"))
        rows = {(r["pair_id"], r["stratum"]): r
                for r in run_cases(cases)["rows"]}
        r = rows[("propranolol-vs-anticholinergic", "CHRONIC")]
        self.assertEqual(r["verdict"], "INSUFFICIENT")
        self.assertEqual(r["non_tied"], 20)
        self.assertEqual(r["p"], None)  # below floor: no direction, no p


class TestDropRule(unittest.TestCase):
    def test_indeterminate_side_drops_the_user(self):
        # one-sided users never enter; two-sided enter once
        cases = [
            ("only_a", [("propranolol", "significantly_improved")], "CHRONIC"),
            ("only_b", [("benztropine", "worsened")], "CHRONIC"),
            ("both", [("propranolol", "significantly_improved"),
                      ("benztropine", "worsened")], "CHRONIC"),
            ("unknown", [("propranolol", "not_stated"),
                         ("benztropine", "worsened")], "CHRONIC"),
        ]
        result = run_cases(cases)
        rows = {(r["pair_id"], r["stratum"]): r for r in result["rows"]}
        r = rows[("propranolol-vs-anticholinergic", "CHRONIC")]
        self.assertEqual(r["n_both"], 1)   # only "both" enters
        self.assertEqual(r["a_better"], 1)


class TestScopeAndStrata(unittest.TestCase):
    def test_anonymous_users_excluded(self):
        cases = [(f"w{i}", [("propranolol", "significantly_improved"),
                            ("benztropine", "worsened")], "CHRONIC")
                 for i in range(30)]
        records = []
        for user_hash, ivs, label in cases:
            r, _ = rec(user_hash, ivs, scope="thread", label=label)
            records.append(r)
        lab = {h: l for h, _, l in cases}
        result = analyze(records, lab)
        self.assertTrue(all(r["n_both"] == 0 for r in result["rows"]))

    def test_stratum_isolation(self):
        # 30 PASS-worthy in CHRONIC, 30 reversed in ACUTE; neither bleeds across
        cases = []
        for i in range(30):
            cases.append((f"c{i}", [("propranolol", "significantly_improved"),
                                    ("benztropine", "worsened")], "CHRONIC"))
        for i in range(30):
            cases.append((f"a{i}", [("propranolol", "worsened"),
                                    ("benztropine", "significantly_improved")],
                          "ACUTE"))
        rows = {(r["pair_id"], r["stratum"]): r
                for r in run_cases(cases)["rows"]}
        self.assertEqual(
            rows[("propranolol-vs-anticholinergic", "CHRONIC")]["verdict"],
            "PASS")
        self.assertEqual(
            rows[("propranolol-vs-anticholinergic", "ACUTE")]["verdict"],
            "FAIL")
        # the ALL stratum pools to a 30-30 tie -> INCONCLUSIVE
        self.assertEqual(
            rows[("propranolol-vs-anticholinergic", STRATUM_ALL)]["verdict"],
            "INCONCLUSIVE")

    def test_family_side_uses_family_map(self):
        # benztropine is in the anticholinergic family; trihexyphenidyl too
        cases = [(f"u{i}", [("propranolol", "significantly_improved"),
                            ("trihexyphenidyl", "worsened")], "CHRONIC")
                 for i in range(30)]
        rows = {(r["pair_id"], r["stratum"]): r
                for r in run_cases(cases)["rows"]}
        self.assertEqual(rows[
            ("propranolol-vs-anticholinergic", "CHRONIC")]["verdict"], "PASS")

    def test_unlabelled_user_dropped(self):
        cases = [(f"u{i}", [("propranolol", "significantly_improved"),
                            ("benztropine", "worsened")], "CHRONIC")
                 for i in range(30)]
        result = run_cases(cases, labels={})
        self.assertTrue(all(r["n_both"] == 0 for r in result["rows"]))


class TestPairContract(unittest.TestCase):
    def test_pre_registered_pairs_present(self):
        ids = {p["pair_id"] for p in PAIRS}
        self.assertIn("propranolol-vs-anticholinergic", ids)
        self.assertIn("mirtazapine-vs-anticholinergic", ids)
        self.assertIn("benzodiazepine-family-vs-anticholinergic", ids)
        self.assertIn("vitamin-b6-family-vs-anticholinergic", ids)
        self.assertIn("beta-blocker-family-vs-anticholinergic", ids)
        self.assertEqual(len(PAIRS), 5)
        # every pair's b-side is the Gate 3 target
        for p in PAIRS:
            self.assertEqual(p["b"], ("family",
                                      "anticholinergic (antiparkinsonian)"))

    def test_meta_records_floor_alpha_and_no_ranking(self):
        cases = [(f"u{i}", [("propranolol", "significantly_improved"),
                            ("benztropine", "worsened")], "CHRONIC")
                 for i in range(30)]
        result = run_cases(cases)
        self.assertEqual(result["meta"]["floor_non_tied"], MIN_NON_TIED)
        self.assertEqual(result["meta"]["alpha"], ALPHA)
        self.assertIn("no ranking", result["meta"]["lane"])
        self.assertIn("order unavailable",
                      result["meta"]["order_check"]["status"])


if __name__ == "__main__":
    unittest.main()
