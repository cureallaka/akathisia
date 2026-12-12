#!/usr/bin/env python3
"""Tests for post_withdrawal.py over synthetic rows (never real data).

    py -B pipeline/aggregate/test_post_withdrawal.py
"""

import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate import post_withdrawal as pw  # noqa: E402
from pipeline.oracle.test_oracle import iv, row  # noqa: E402


def x(key, resp):
    return {"key": key, "response": resp}


def synthetic():
    rows = []
    for i in range(12):  # 12 named users tried propranolol while stopped
        rows.append(row(f"feedc0de0000{i:04d}",
                        interventions=[iv("propranolol", "resolved" if i < 8 else "worsened")],
                        exposures=[x("caffeine", "worsened" if i < 11 else "improved")]))
    for i in range(3):  # 3 named users tried clonidine while stopped
        rows.append(row(f"feedc0de0001{i:04d}", interventions=[iv("clonidine")]))
    rows.append(row("feedc0de00020000", interventions=[iv("clonidine", status="ongoing")],
                    exposures=[x("alcohol", "tolerated")]))
    rows.append(row("feedc0de00030000", named=False,
                    interventions=[iv("propranolol", "worsened")]))
    return rows


class PostWithdrawalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = synthetic()
        cls.full = pw.build(cls.rows)
        cls.export = pw.export_view(cls.full, {"producing_code_commit": "0" * 40})

    def test_cohort_counts(self):
        c = self.full["cohort"]
        self.assertEqual(c["named_with_intervention"], 16)
        self.assertEqual(c["named_stopped_state"], 15)
        self.assertEqual(c["stopped_state_distinct_keys"], 2)
        self.assertEqual(c["stopped_state_keys_min_users"],
                         {"10": 1, "25": 0, "50": 0, "100": 0})

    def test_four_class_named_and_anon(self):
        p = self.full["interventions_stopped_state"]["keys"]["propranolol"]
        self.assertEqual((p["named"]["positive"], p["named"]["negative"], p["named"]["users"]),
                         (8, 4, 12))
        self.assertEqual(p["anon"]["negative"], 1)
        self.assertNotIn("anon_users", p["named"])

    def test_families_all_present(self):
        fams = self.export["interventions_stopped_state"]["families"]
        self.assertEqual(sorted(fams), sorted(pw.FAMILIES))
        self.assertEqual(fams["beta blocker"]["named"]["users"], 12)

    def test_exposures(self):
        e = self.full["exposures"]
        self.assertEqual(e["named_users_improved_or_worsened"], 12)
        self.assertEqual((e["distinct_keys_all_entries"],
                          e["distinct_keys_improved_or_worsened_entries"]), (2, 1))
        caf = e["keys"]["caffeine"]
        self.assertEqual((caf["collapse"]["named"]["worsened"], caf["any"]["named"]["improved"]),
                         (11, 1))

    def test_export_floor(self):
        keys = self.export["interventions_stopped_state"]["keys"]
        self.assertEqual(sorted(keys), ["propranolol"])
        for v in keys.values():
            self.assertGreaterEqual(v["named"]["users"], 10)
        self.assertEqual(sorted(self.export["exposures"]["keys"]), ["caffeine"])

    def test_export_has_no_user_hash(self):
        text = pw.dumps(self.export)
        self.assertNotIn("user_hash", text)
        for r in self.rows:
            self.assertNotIn(r["user_hash"], text)

    def test_reconcile_shapes(self):
        from pipeline.aggregate import reconcile_c5 as rc
        out = rc.reconcile(dict(self.full, meta={}))
        rows = {r["measure"]: r for r in out["rows"]}
        self.assertEqual(out["summary"]["typed_values"], 75)
        self.assertEqual(rows["stopped-state named users: cannabis"]["definition_used"], "UNRESOLVED")
        caf = rows["exposure worsened users: caffeine"]
        self.assertEqual(len(caf["candidates"]), 2)
        self.assertEqual((caf["generated"], caf["delta"]), (11, 11 - 141))

    def test_deterministic(self):
        again = pw.export_view(pw.build(self.rows), {"producing_code_commit": "0" * 40})
        self.assertEqual(pw.dumps(again), pw.dumps(self.export))
        json.loads(pw.dumps(again))


if __name__ == "__main__":
    unittest.main()
