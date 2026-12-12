#!/usr/bin/env python3
"""Tests for the QA panel tooling. Synthetic rows only; annotation/kit/ is never read.

    py -B annotation/qa_panel/test_qa_panel.py
"""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import driver  # noqa: E402
import kappa  # noqa: E402
import register  # noqa: E402

SEATS = ["model-a:family-one", "model-b:family-two"]
ARBITER = "model-c:family-three"


class KappaTests(unittest.TestCase):
    def test_perfect_agreement(self):
        self.assertEqual(kappa.kappa_table([[10, 0], [0, 15]]), 1.0)
        self.assertEqual(kappa.kappa_labels(["x", "y", "y"], ["x", "y", "y"]), 1.0)

    def test_known_table(self):
        self.assertAlmostEqual(kappa.kappa_table([[20, 5], [10, 15]]), 0.4, places=12)

    def test_labels_match_table(self):
        a = ["p"] * 20 + ["p"] * 5 + ["n"] * 10 + ["n"] * 15
        b = ["p"] * 20 + ["n"] * 5 + ["p"] * 10 + ["n"] * 15
        self.assertAlmostEqual(kappa.kappa_labels(a, b), 0.4, places=12)

    def test_single_category_is_undefined(self):
        self.assertIsNone(kappa.kappa_labels(["x", "x"], ["x", "x"]))

    def test_report_counts_only(self):
        with tempfile.TemporaryDirectory() as td:
            a, b = Path(td) / "a.jsonl", Path(td) / "b.jsonl"
            a.write_text('{"row_id": 1, "outcome": "p"}\n{"row_id": 2, "outcome": "n"}\n', encoding="utf-8")
            b.write_text('{"row_id": 1, "outcome": "p"}\n{"row_id": 2, "outcome": "p"}\n', encoding="utf-8")
            rep = kappa.report(a, b, ["outcome"])
            self.assertEqual((rep["outcome"]["n"], rep["outcome"]["agree"]), (2, 1))
            self.assertEqual(sorted(rep["outcome"]), ["agree", "disagree", "kappa", "n"])


class PanelTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        d = Path(self.td.name)
        self.rows = d / "rows.jsonl"
        self.rows.write_text("".join(json.dumps({"row_id": i, "text": f"synthetic {i}"}) + "\n"
                                     for i in range(5)), encoding="utf-8")
        self.prompt = d / "prompt.txt"
        self.prompt.write_text("Label each field.\n", encoding="utf-8")
        self.work = d / "work"

    def tearDown(self):
        self.td.cleanup()

    def reg(self, seats=SEATS, arbiter=ARBITER, cap=None):
        return register.build("b-test", ["outcome", "status"], self.rows, seats, arbiter,
                              self.prompt, cap, commit="0" * 40)

    def _run(self, reg, *extra):
        p = Path(self.td.name) / "reg.json"
        p.write_text(register.dumps(reg), encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = driver.main([str(p), "--work-dir", str(self.work), *extra])
        return code, buf.getvalue()

    def test_registration_is_deterministic_and_row_free(self):
        a, b = register.dumps(self.reg()), register.dumps(self.reg())
        self.assertEqual(a, b)
        self.assertNotIn("synthetic", a)
        r = json.loads(a)
        self.assertEqual(r["row_count"], 5)
        self.assertEqual([s["family"] for s in r["seats"]], ["family-one", "family-two"])

    def test_refuses_tracked_rows_path(self):
        with self.assertRaises(SystemExit):
            register.build("b", ["f"], REPO_ROOT / "annotation" / "README.md", SEATS, ARBITER,
                           self.prompt, commit="0" * 40)

    def test_dry_run_renders_counts_only(self):
        code, out = self._run(self.reg())
        self.assertEqual(code, 0)
        self.assertNotIn("synthetic", out)
        files = sorted((self.work / "b-test").glob("seat-*.jsonl"))
        self.assertEqual([f.name for f in files], ["seat-A.jsonl", "seat-B.jsonl"])
        self.assertEqual(len(files[0].read_text(encoding="utf-8").splitlines()), 5)
        first = files[0].read_bytes()
        self._run(self.reg())
        self.assertEqual(files[0].read_bytes(), first)  # deterministic render

    def test_same_family_seats_refused(self):
        code, out = self._run(self.reg(seats=["m1:fam", "m2:fam"]))
        self.assertEqual(code, 1)
        self.assertIn("two model families", out)

    def test_arbiter_must_be_third_family(self):
        code, out = self._run(self.reg(arbiter="m3:family-one"))
        self.assertEqual(code, 1)
        self.assertIn("third family", out)

    def test_run_refused_without_cap(self):
        code, out = self._run(self.reg(), "--run")
        self.assertEqual(code, 2)
        self.assertIn("no positive spend cap", out)

    def test_run_refused_even_with_cap(self):
        code, out = self._run(self.reg(cap=5.0), "--run")
        self.assertEqual(code, 2)
        self.assertIn("makes no model call", out)

    def test_hash_mismatch_detected(self):
        reg = self.reg()
        self.rows.write_text('{"row_id": 99}\n', encoding="utf-8")
        code, out = self._run(reg)
        self.assertEqual(code, 1)
        self.assertIn("row_list sha256 does not match", out)


if __name__ == "__main__":
    unittest.main()
