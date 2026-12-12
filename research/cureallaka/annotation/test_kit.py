#!/usr/bin/env python3
"""Tests for the annotation kit (annotation/render_kit.py + annotation/ingest.py).

Synthetic profiles/documents in a temp dir only â€” the real patient data is
never read by these tests. ingest.py is exercised against a synthetic CSV.

Run: python annotation/test_kit.py
"""

import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

import ingest  # noqa: E402
import render_kit  # noqa: E402


def make_rec(user_hash, interventions=(), dechallenges=()):
    return {
        "user_hash": user_hash,
        "identity_scope": "durable",
        "interventions": [
            {"key": k, "outcome_class": o, "status_at_time": s,
             "confounded": c, "comma_joined": False}
            for (k, o, s, c) in interventions],
        "dechallenges": [
            {"key": k, "direction": d} for (k, d) in dechallenges],
        "exposures": [],
    }


class TestIngestValidation(unittest.TestCase):
    def _rows(self, *rows):
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=ingest.COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow(r)
        return buf.getvalue()

    def _ingest(self, text):
        """Run ingest on `text`; returns (code, [summary dicts], [private csv
        lines]) â€” read before the temp dir is cleaned up."""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "export.csv"
            p.write_text(text, encoding="utf-8")
            real_adj = ingest.ADJ_DIR
            ingest.ADJ_DIR = Path(td) / "adjudications"
            try:
                code = ingest.main_checked(str(p))
                summaries = [json.loads(f.read_text(encoding="utf-8"))
                             for f in ingest.ADJ_DIR.glob("summary-*.json")]
                priv = [f.read_text(encoding="utf-8")
                        for f in (ingest.ADJ_DIR / "private").glob("*.csv")]
            finally:
                ingest.ADJ_DIR = real_adj
            return code, summaries, priv

    def test_valid_csv_passes_and_summary_counts(self):
        text = self._rows(
            {"user_hash": "a" * 16, "field": "outcome_class", "value": "positive",
             "confidence": "high", "basis_fragment_or_paraphrase": "felt calm",
             "annotator_id": "t1", "notes": ""},
            {"user_hash": "a" * 16, "field": "dechallenge_direction",
             "value": "improved", "confidence": "medium",
             "basis_fragment_or_paraphrase": "off it, better",
             "annotator_id": "t1", "notes": ""},
        )
        code, summaries, priv = self._ingest(text)
        self.assertEqual(code, 0)
        self.assertEqual(len(summaries), 1)
        s = summaries[0]
        self.assertEqual(s["meta"]["n_rows"], 2)
        self.assertEqual(s["per_field"]["outcome_class"]["n_adjudicated"], 1)
        # no profile on disk in the test env -> not comparable, but counted
        self.assertEqual(
            s["per_field"]["outcome_class"]["n_not_comparable"], 1)
        # the private CSV carries the rows verbatim (header + 2 rows)
        self.assertEqual(len(priv), 1)
        lines = [ln for ln in priv[0].splitlines() if ln]
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0], ",".join(ingest.COLUMNS))

    def test_bad_value_rejected(self):
        text = self._rows(
            {"user_hash": "a" * 16, "field": "outcome_class", "value": "worked",
             "confidence": "high", "basis_fragment_or_paraphrase": "",
             "annotator_id": "t1", "notes": ""})
        code, _, _ = self._ingest(text)
        self.assertEqual(code, 1)

    def test_bad_hash_rejected(self):
        text = self._rows(
            {"user_hash": "NOTAHASH", "field": "outcome_class",
             "value": "positive", "confidence": "high",
             "basis_fragment_or_paraphrase": "", "annotator_id": "t1",
             "notes": ""})
        code, _, _ = self._ingest(text)
        self.assertEqual(code, 1)

    def test_long_basis_rejected(self):
        text = self._rows(
            {"user_hash": "a" * 16, "field": "outcome_class",
             "value": "positive", "confidence": "high",
             "basis_fragment_or_paraphrase":
                 "one two three four five six seven words",
             "annotator_id": "t1", "notes": ""})
        code, _, _ = self._ingest(text)
        self.assertEqual(code, 1)

    def test_wrong_columns_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.csv"
            p.write_text("user_hash,field,value\n,,\n", encoding="utf-8")
            code = ingest.main_checked(str(p))
            self.assertEqual(code, 1)


class TestIngestAgreement(unittest.TestCase):
    def test_agreement_logic(self):
        ext = {
            # raw loader enums as they appear in profiles (render_extracted shape)
            "outcome_class": ["significantly_improved", "no_effect"],
            "causative_agent_status_at_time": ["tapering"],
            "confounded_by_dechallenge": [True],
            "dechallenge_direction": ["improved"],
        }
        # outcome_class maps the raw enums through the pipeline's four_class()
        # first (significantly_improved -> positive, no_effect -> neutral).
        self.assertIs(ingest.agrees(
            "outcome_class", "positive", ext), True)
        self.assertIs(ingest.agrees(
            "outcome_class", "neutral", ext), True)
        self.assertIs(ingest.agrees(
            "outcome_class", "negative", ext), False)
        self.assertIs(ingest.agrees(
            "outcome_class", "indeterminate", ext), None)
        self.assertIs(ingest.agrees(
            "causative_agent_status_at_time", "tapering", ext), True)
        self.assertIs(ingest.agrees(
            "causative_agent_status_at_time", "stopped", ext), False)
        self.assertIs(ingest.agrees(
            "causative_agent_status_at_time", "unknown", ext), None)
        self.assertIs(ingest.agrees(
            "confounded_by_dechallenge", "true", ext), True)
        self.assertIs(ingest.agrees(
            "confounded_by_dechallenge", "false", ext), False)
        self.assertIs(ingest.agrees(
            "dechallenge_direction", "improved", ext), True)
        self.assertIs(ingest.agrees(
            "dechallenge_direction", "worsened", ext), False)
        self.assertIs(ingest.agrees(
            "dechallenge_direction", "not_stated", ext), None)

    def test_summary_has_no_hash_and_no_text(self):
        rows = [{
            "user_hash": "b" * 16, "field": "outcome_class",
            "value": "positive", "confidence": "low",
            "basis_fragment_or_paraphrase": "same", "annotator_id": "t2",
            "notes": "some note"}]
        s = ingest.summarise(rows, {"b" * 16: {
            "outcome_class": ["significantly_improved"],
            "causative_agent_status_at_time": [],
            "confounded_by_dechallenge": [],
            "dechallenge_direction": []}})
        blob = json.dumps(s)
        self.assertNotIn("b" * 16, blob)
        self.assertNotIn("some note", blob)
        self.assertEqual(s["per_field"]["outcome_class"]["n_agreeing"], 1)

    def test_empty_extraction_is_not_a_disagreement(self):
        rows = [{"user_hash": "c" * 16, "field": "causative_agent_status_at_time",
                 "value": "stopped", "confidence": "high",
                 "basis_fragment_or_paraphrase": "", "annotator_id": "t3", "notes": ""}]
        s = ingest.summarise(rows, {"c" * 16: {
            "outcome_class": [], "causative_agent_status_at_time": [],
            "confounded_by_dechallenge": [], "dechallenge_direction": []}})
        c = s["per_field"]["causative_agent_status_at_time"]
        self.assertEqual(c.get("n_no_extracted_entry"), 1)
        self.assertNotIn("n_disagreeing", c)


class TestRenderKit(unittest.TestCase):
    def test_renders_synthetic_profile_and_doc(self):
        """render_kit against a synthetic gold sample + doc in a temp tree."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "data" / "processed" / "user_docs").mkdir(parents=True)
            (root / "data" / "processed" / "profiles_calibration").mkdir(parents=True)
            (root / "annotation").mkdir()
            h = "c" * 16
            (root / "data" / "processed" / "user_docs" / f"{h}.json").write_text(
                json.dumps({"user_hash": h, "platform": "facebook",
                            "identity_scope": "durable", "doc_format": 2,
                            "items": [{"corpus_ref": "fb:1", "text": "doc text"}]}),
                encoding="utf-8")
            prof = make_rec(h, interventions=[
                ("propranolol", "significantly_improved", "tapering", True)],
                dechallenges=[("clonazepam", "improved")])
            (root / "data" / "processed" / "profiles_calibration" /
             f"{h}.stealth_ox-alpha.json").write_text(
                json.dumps(prof), encoding="utf-8")
            (root / "annotation" / "gold_sample.csv").write_text(
                "user_hash,platform,released_label,stratum\n"
                f"{h},facebook,CHRONIC,CHRONIC\n", encoding="utf-8")

            # point the module at the temp tree
            real_root = render_kit.REPO_ROOT
            real_out = render_kit.OUT
            real_gold = render_kit.GOLD
            render_kit.REPO_ROOT = root
            render_kit.OUT = root / "annotation" / "kit" / "kit.html"
            render_kit.GOLD = root / "annotation" / "gold_sample.csv"
            try:
                text, n_missing = render_kit.render()
            finally:
                render_kit.REPO_ROOT = real_root
                render_kit.OUT = real_out
                render_kit.GOLD = real_gold

            self.assertEqual(n_missing, 0)
            self.assertEqual(
                text.count("class='user-block'") + text.count('class="user-block"'), 1)
            self.assertIn("doc text", text)          # the document renders
            # the synthetic profile's loader-shaped extraction renders (hidden
            # in the details block); the four field rows and export machinery
            # render always
            self.assertIn("data-field=\"outcome_class\"", text)
            self.assertIn("data-field=\"dechallenge_direction\"", text)
            self.assertIn("Export CSV", text)
            self.assertIn("LOCAL ADJUDICATION KIT", text)
            # no network anything
            self.assertNotIn("http://", text)
            self.assertNotIn("https://", text)
            self.assertNotIn("<script src", text)

    def test_missing_doc_counted(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "annotation").mkdir()
            (root / "annotation" / "gold_sample.csv").write_text(
                "user_hash,platform,released_label,stratum\n"
                f"{'d' * 16},reddit,ACUTE,ACUTE\n", encoding="utf-8")
            real_root = render_kit.REPO_ROOT
            real_out = render_kit.OUT
            real_gold = render_kit.GOLD
            render_kit.REPO_ROOT = root
            render_kit.OUT = root / "annotation" / "kit" / "kit.html"
            render_kit.GOLD = root / "annotation" / "gold_sample.csv"
            try:
                text, n_missing = render_kit.render()
            finally:
                render_kit.REPO_ROOT = real_root
                render_kit.OUT = real_out
                render_kit.GOLD = real_gold
            self.assertEqual(n_missing, 1)
            self.assertIn("document missing on disk", text)


if __name__ == "__main__":
    unittest.main()
