"""Pre-registration provenance regressions, using synthetic Git responses."""
import copy
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_final_claims import fixture, reviewed
from final_claims import digest, make_item
from review_registry import load_registrations


class RegistryTests(unittest.TestCase):
    def setUp(self):
        record, entities, quote = fixture()
        item = make_item(record, entities, quote=quote)
        self.receipts, regs = reviewed(item)
        self.reg = next(iter(regs.values())) | {"spend_cap_usd": 1}
        self.sha = digest(self.reg)
        self.receipts[0]["registration_sha256"] = self.sha
        for judge in self.receipts[0]["judgements"]:
            judge["response"]["created"] = 201
        self.index = {"schema": "final-claim-review-index/v1", "registrations": [
            {"sha256": self.sha, "git_commit": "a" * 40, "path": "program/reviews/registrations/FIXTURE.json"}]}

    def git(self, args, **kwargs):
        return b"200\n" if "--format=%ct" in args else json.dumps(self.reg).encode("utf-8")

    def test_loads_committed_registration_and_checks_response_order(self):
        with patch("review_registry.subprocess.check_output", side_effect=self.git):
            self.assertEqual(load_registrations(Path.cwd(), self.index, self.receipts), {self.sha: self.reg})

    def test_working_tree_or_heldout_path_is_refused_before_git_read(self):
        for change in ({"git_commit": "HEAD"}, {"path": "discovery/mechmap/registry/vb-v2.json"}):
            index = copy.deepcopy(self.index)
            index["registrations"][0].update(change)
            with self.subTest(change=change), patch("review_registry.subprocess.check_output") as git:
                with self.assertRaises(ValueError):
                    load_registrations(Path.cwd(), index, self.receipts)
                git.assert_not_called()

    def test_posthoc_registration_or_missing_time_is_refused(self):
        for created in (None, 199, 200):
            self.receipts[0]["judgements"][0]["response"]["created"] = created
            with self.subTest(created=created), patch("review_registry.subprocess.check_output", side_effect=self.git):
                with self.assertRaises(ValueError):
                    load_registrations(Path.cwd(), self.index, self.receipts)

    def test_changed_registration_and_missing_budget_are_refused(self):
        with patch("review_registry.subprocess.check_output", side_effect=self.git):
            self.reg["spend_cap_usd"] = 0
            with self.assertRaises(ValueError):
                load_registrations(Path.cwd(), self.index, self.receipts)
            self.index["registrations"][0]["sha256"] = digest(self.reg)
            with self.assertRaisesRegex(ValueError, "budget"):
                load_registrations(Path.cwd(), self.index, [])


if __name__ == "__main__":
    unittest.main()
