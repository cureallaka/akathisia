"""Execution safety checks use captured-shaped fixtures, never paid calls."""
import copy
import json
import unittest
from unittest.mock import patch

import run_final_review as r


class ExecutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan, cls.packet, cls.key, _ = r.frozen_inputs()

    def response(self):
        return {"id": "fixture", "created": 100, "model": self.plan["seats"]["a"]["model"],
                "provider": self.plan["seats"]["a"]["provider"],
                "choices": [{"finish_reason": "stop", "message": {"content": json.dumps({"verdict": "SUPPORTED", "quote": self.packet["calibration"][0]["review"]["source_text"]})}}]}

    def check(self, response, at=1):
        return r.validate_response(response, self.packet["calibration"][0], self.plan["seats"]["a"], at)[0]

    def test_exact_response(self):
        self.assertEqual(self.check(self.response()), "VALID")

    def test_identity_drift(self):
        v = self.response(); v["model"] += "-new"
        self.assertEqual(self.check(v), "IDENTITY_DRIFT")

    def test_precommit_response(self):
        self.assertEqual(self.check(self.response(), 100), "MISSING_PROVENANCE")

    def test_quote_not_in_source(self):
        v = self.response(); v["choices"][0]["message"]["content"] = '{"verdict":"SUPPORTED","quote":"invented"}'
        self.assertEqual(self.check(v), "INVALID_SUPPORTING_QUOTE")

    def test_truncation_and_refusal(self):
        v = self.response(); v["choices"][0]["finish_reason"] = "length"
        self.assertEqual(self.check(v), "TRUNCATED")
        v["choices"][0]["finish_reason"] = "stop"; v["choices"][0]["message"]["refusal"] = "refused"
        self.assertEqual(self.check(v), "ABSTENTION")

    def results(self):
        return {(k["stmt_id"], s): {"validation": "VALID", "answer": {"verdict": k["expected"]}} for k in self.key for s in self.plan["seats"]}

    def test_calibration_per_seat_and_type(self):
        results = self.results()
        self.assertTrue(r.calibration_scores(self.key, results, self.plan)["passed"])
        neg = [k for k in self.key if k["expected"] == "NOT_SUPPORTED" and k["type"] == "ENTITY"]
        for k in neg[:2]:
            results[(k["stmt_id"], "a")]["answer"]["verdict"] = "SUPPORTED"
        scored = r.calibration_scores(self.key, results, self.plan)
        self.assertFalse(scored["passed"])
        self.assertTrue(scored["seats"]["b"]["passed"])

    def test_invalid_quote_does_not_pass_control(self):
        results = self.results()
        for k in self.key:
            if k["expected"] == "SUPPORTED":
                results[(k["stmt_id"], "a")]["validation"] = "INVALID_SUPPORTING_QUOTE"
        self.assertFalse(r.calibration_scores(self.key, results, self.plan)["passed"])

    def test_no_pilot_after_failed_calibration(self):
        runner = object.__new__(r.Runner)
        runner.key, runner.results, runner.plan = self.key, {}, self.plan
        runner.stop = r.threading.Event(); runner.lock = r.threading.Lock(); runner.stop_reason = None
        runner.pilot = {"status": "NOT_RUN", "claims": 0}; runner.reg_sha = "fixture"; runner.commit = "fixture"
        runner.ledger = {"calls": []}
        with patch.object(runner, "stage") as stage, patch.object(r, "write"):
            runner.run()
        stage.assert_called_once_with("calibration")
        self.assertEqual(runner.stop_reason, "STOP_CALIBRATION_FAILED")

    def test_cap_prevents_request(self):
        runner = object.__new__(r.Runner)
        runner.plan = self.plan; runner.reg = {"spend_cap_usd": 0}
        runner.lock = r.threading.Lock(); runner.stop = r.threading.Event(); runner.ledger = {"calls": []}; runner.stop_reason = None
        with patch.object(r.urllib.request, "urlopen") as send:
            runner.call("calibration", self.packet["calibration"][0], "a")
        send.assert_not_called()
        self.assertEqual(runner.stop_reason, "STOP_BUDGET_CAP")


if __name__ == "__main__":
    unittest.main()
