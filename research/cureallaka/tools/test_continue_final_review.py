"""The funded continuation retains the first attempt's budget reservation."""
import unittest
from unittest.mock import patch

import continue_final_review as continuation
import run_final_review as original


class ContinuationTests(unittest.TestCase):
    def test_original_runner_is_still_exactly_committed(self):
        reg = original.read(original.ROOT / original.ACTIVE)
        self.assertEqual(reg["runner_sha256"], original.text_hash(original.Path(original.__file__).read_text(encoding="utf-8")))

    def test_previous_reservation_counts_against_same_cap(self):
        runner = object.__new__(continuation.ContinuedRunner)
        runner.reg = {"carried_reservation_usd": .294}
        runner.ledger = {"calls": [{"cost_usd": 2, "reserved_usd": 3}, {"reserved_usd": .5}]}
        self.assertAlmostEqual(runner.spent(), 2.794)

    def test_no_new_calls_after_combined_cap_reached(self):
        plan, packet, _, _ = original.frozen_inputs()
        runner = object.__new__(continuation.ContinuedRunner)
        runner.plan = plan; runner.reg = {"spend_cap_usd": 50, "carried_reservation_usd": .294}
        runner.ledger = {"calls": [{"cost_usd": 49.7, "reserved_usd": 49.7}]}
        runner.lock = original.threading.Lock(); runner.stop = original.threading.Event(); runner.stop_reason = None
        with patch.object(original.urllib.request, "urlopen") as send:
            runner.call("calibration", packet["calibration"][0], "a")
        send.assert_not_called()
        self.assertEqual(runner.stop_reason, "STOP_BUDGET_CAP")


if __name__ == "__main__":
    unittest.main()
