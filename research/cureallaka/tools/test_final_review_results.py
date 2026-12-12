"""Credit failures must propagate without inventing charges or calibration scores."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import final_review_results as results
import program_panel_loop as loop
from run_final_review import write, digest, LIVE, ROOT, PLAN, ACTIVE


class ResultTests(unittest.TestCase):
    def fixture(self, root, tamper=False):
        live = root / LIVE.relative_to(ROOT)
        response = {"error": {"code": 402}}
        capture = "responses/rejected.json"
        reg = {"protocol": {"git_commit": "a" * 40}}
        ledger = {"registration_sha256": digest(reg), "calls": [{"stage": "calibration", "seat": "a", "stmt_id": "CTRL-test",
                  "attempt": 1, "reserved_usd": .1, "response_file": str((live / capture).relative_to(root)),
                  "response_sha256": "wrong" if tamper else digest(response)}]}
        outcome = {"status": "STOP_ACCOUNT_HTTP_402", "registration_sha256": digest(reg),
                   "registration_commit": "b" * 40, "ledger_sha256": digest(ledger),
                   "calibration": {"passed": False}, "pilot": {"status": "NOT_RUN", "claims": 0}}
        plan = {"seats": {"a": {}, "b": {}}, "budget": {"calibration_plus_entire_ready_store": {"recommended_cap_usd": 720}}}
        write(root / ACTIVE, reg); write(root / PLAN, plan)
        write(live / "ledger.json", ledger); write(live / "outcome.json", outcome)
        write(live / capture, {"http_status": 402, "response": response})
        return results.summarize(root)

    def test_credit_error_not_zero_accuracy(self):
        with tempfile.TemporaryDirectory() as td:
            v = self.fixture(Path(td))
        self.assertEqual(v["calibration"]["status"], "NOT_EVALUABLE")
        self.assertNotIn("scores", v["calibration"])
        self.assertEqual(v["actual_model_responses"], 0)
        self.assertEqual(v["pilot"]["status"], "NOT_RUN")

    def test_no_usage_is_not_zero_measured_charge(self):
        with tempfile.TemporaryDirectory() as td:
            v = self.fixture(Path(td))
        self.assertIsNone(v["billing"]["measured_cost_usd"])
        self.assertIsNone(v["stage_usage"]["calibration"]["a"]["prompt_tokens"])
        self.assertEqual(v["billing"]["unreconciled_reservation_usd"], .1)
        self.assertEqual(v["full_panel_estimate"]["status"], "NOT_UPDATED_NO_MEASURED_MODEL_USAGE")
        self.assertFalse(v["full_panel_estimate"]["full_panel_authorized"])

    def test_captured_response_tampering_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaisesRegex(ValueError, "response hash mismatch"):
                self.fixture(Path(td), tamper=True)

    def test_account_error_reaches_three_outputs_without_admission(self):
        with tempfile.TemporaryDirectory() as td:
            v = self.fixture(Path(td))
        docs = {name: {"independent_review": {"status": "PREREGISTERED_AWAITING_SPEND_AUTHORIZATION"},
                       "accepted_final_claims": []} for name in ("theory.json", "sources.json", "translation.json", "status.json")}
        docs["status.json"].update(inputs={}, next_actions=[{"action": "INDEPENDENT_FINAL_ENCODING_PANEL"}])
        with patch.object(loop.base, "compute", return_value=(Path("output"), docs, {})), patch.object(loop, "summarize", return_value=v), patch.object(loop.base, "read_json", return_value=v), patch.object(loop, "current_tracked_inputs", return_value={}):
            _, actual, _, _ = loop.compute()
        for name in ("theory.json", "sources.json", "translation.json"):
            self.assertEqual(actual[name]["independent_review"]["status"], "STOP_ACCOUNT_HTTP_402")
            self.assertEqual(actual[name]["independent_review"]["spend_authorized_usd"], 50)
            self.assertEqual(actual[name]["accepted_final_claims"], [])
        self.assertEqual(actual["status.json"]["next_actions"][0]["action"], "RESTORE_REVIEW_ACCOUNT_CREDITS")


if __name__ == "__main__":
    unittest.main()
