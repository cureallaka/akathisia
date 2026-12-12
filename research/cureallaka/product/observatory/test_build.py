#!/usr/bin/env python3
"""Tests for the Observatory build (product/observatory/build.py).

Covers the handoff T2 contract:
  (a) building against the gate's graph_good fixtures yields exactly the
      fixture edges that pass the filter;
  (b) against graph_bad it excludes every bad edge and never crashes;
  (c) the public HTML contains the banner strings and no http(s) reference
      other than pubmed.ncbi.nlm.nih.gov / doi.org links;
  (d) the public lane never opens a path under data/ (open/Path.open are
      monkeypatched to raise on data/ while the build runs);
  (e) two consecutive builds are byte-identical.

Run: python product/observatory/test_build.py
"""

from __future__ import annotations

import builtins
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import build  # noqa: E402

FIXTURES = _REPO_ROOT / "evaluation" / "gates" / "fixtures"


def build_to(graph_dir: Path, out: Path) -> dict:
    return build.build_lane_public(graph_dir, out)


class TestGraphGoodFixtures(unittest.TestCase):
    """(a) Only fixture edges that pass the filter are rendered."""

    def test_good_fixture_edge_rendered(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            info = build_to(_REPO_ROOT / "evaluation" / "gates" / "fixtures" / "graph_good", out)
            obs = json.loads((out / "observatory.json").read_text(encoding="utf-8"))
            ids = [e["id"] for e in obs["edges"]]
            self.assertIn("E-910001", ids)
            self.assertEqual(info["counts"]["edges_shown"], len(ids))
            # the good fixture has exactly one edge and it grounds on UniProt P28223
            e = next(e for e in obs["edges"] if e["id"] == "E-910001")
            self.assertEqual(e["tier"], "T4")
            self.assertEqual(e["identifiers"][0]["scheme"], "uniprot")
            # a UniProt identifier has no rendered link (only pmid/doi link out)
            self.assertEqual(e["identifiers"][0]["url"], "")


class TestGraphBadFixtures(unittest.TestCase):
    """(b) graph_bad excludes every bad edge and never crashes."""

    def test_bad_fixtures_excluded_without_crash(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            info = build_to(_REPO_ROOT / "evaluation" / "gates" / "fixtures" / "graph_bad", out)
            obs = json.loads((out / "observatory.json").read_text(encoding="utf-8"))
            self.assertEqual(obs["edges"], [])
            bad_ids = {x["id"] for x in obs["excluded_edges"]}
            for n in range(1, 11):
                self.assertIn(f"E-9000{n:02d}", bad_ids)
            # every exclusion carries at least one reason
            for x in obs["excluded_edges"]:
                self.assertTrue(x["reasons"])


class TestHtmlContract(unittest.TestCase):
    """(c) Banner present; no external references beyond pubmed/doi links."""

    def _build(self, td: Path) -> str:
        build_to(_REPO_ROOT / "graph", td)
        return (td / "index.html").read_text(encoding="utf-8")

    def test_banner_strings_present(self):
        with tempfile.TemporaryDirectory() as td:
            html_text = self._build(Path(td))
            self.assertIn("Research hypothesis-generation", html_text)
            self.assertIn("not medical advice", html_text)
            self.assertIn("suicidality", html_text.lower())
            self.assertIn("nothing here is a treatment recommendation", html_text.lower())

    def test_no_external_references_beyond_identifier_links(self):
        with tempfile.TemporaryDirectory() as td:
            html_text = self._build(Path(td))
            urls = re.findall(r"https?://[^\"' <>]+", html_text)
            bad = [u for u in urls
                   if not u.startswith("https://pubmed.ncbi.nlm.nih.gov/")
                   and not u.startswith("https://doi.org/")
                   and not u.startswith("https://www.ebi.ac.uk/chembl/")]
            self.assertEqual(bad, [])
            self.assertNotIn("<script", html_text.lower())
            self.assertNotIn("http-equiv", html_text.lower())

    def test_corpus_counts_never_rendered(self):
        with tempfile.TemporaryDirectory() as td:
            html_text = self._build(Path(td))
            self.assertNotIn("corpus_counts", html_text)


class TestV02Sections(unittest.TestCase):
    """v0.2: (a) binding section, (b) hypotheses, (c) experiments with `tests`, on graph_good."""

    @classmethod
    def setUpClass(cls):
        cls.td = tempfile.TemporaryDirectory()
        out = Path(cls.td.name)
        build_to(FIXTURES / "graph_good", out)
        cls.html = (out / "index.html").read_text(encoding="utf-8")
        cls.obs = json.loads((out / "observatory.json").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.td.cleanup()

    def _section(self, heading):
        start = self.html.index(f"<h2>{heading}</h2>")
        end = self.html.find("<h2>", start + 4)
        return self.html[start:end]

    def test_binding_section(self):
        sec = self._section("Measured binding (ChEMBL-grounded)")
        self.assertIn("E-910002", sec)
        self.assertIn("pChEMBL (Ki)", sec)
        self.assertIn("-log10 M", sec)
        self.assertIn("https://www.ebi.ac.uk/chembl/explore/document/CHEMBL1127980", sec)
        self.assertIn("https://pubmed.ncbi.nlm.nih.gov/10448449/", sec)
        self.assertIn(">yes<", sec)  # non_selective
        # BINDS never doubles as an outcome row in the support table
        self.assertNotIn("E-910002", self._section("Literature edges that support a relation"))
        e = next(e for e in self.obs["edges"] if e["id"] == "E-910002")
        self.assertEqual(e["quantitative"]["value"], 8.0)

    def test_hypothesis_section(self):
        sec = self._section("Hypotheses under test")
        self.assertIn("hypothesis/h-9001-good", sec)
        self.assertIn("exploratory", sec)
        self.assertIn("Fixture.", sec)  # the kill condition text

    def test_experiment_section_lists_tests(self):
        sec = self._section("What would settle it")
        self.assertIn("Discriminates between", sec)
        self.assertIn("hypothesis/h-9001-good", sec)

    def test_section_clip_is_300_chars(self):
        body = "## Kill condition\n\n" + "x" * 1000 + "\n\n## Open questions\n"
        self.assertEqual(len(build._section(body, "Kill condition")), 300)


class TestPublicLaneNeverReadsData(unittest.TestCase):
    """(d) The public build never opens a path under data/."""

    def test_data_never_opened(self):
        real_open = builtins.open
        real_read_text = Path.read_text

        def guarded_open(file, *a, **k):  # noqa: ANN001
            if "data" in Path(str(file)).absolute().parts:
                raise AssertionError(f"public lane opened a data/ path: {file}")
            return real_open(file, *a, **k)

        def guarded_read_text(self, *a, **k):  # noqa: ANN001
            if "data" in self.absolute().parts:
                raise AssertionError(f"public lane read a data/ path: {self}")
            return real_read_text(self, *a, **k)

        builtins.open = guarded_open
        Path.read_text = guarded_read_text
        try:
            with tempfile.TemporaryDirectory() as td:
                build_to(_REPO_ROOT / "graph", Path(td))
        finally:
            builtins.open = real_open
            Path.read_text = real_read_text


class TestDeterminism(unittest.TestCase):
    """(e) Two consecutive builds are byte-identical."""

    def test_two_builds_identical(self):
        with tempfile.TemporaryDirectory() as td:
            out1, out2 = Path(td) / "a", Path(td) / "b"
            build_to(_REPO_ROOT / "graph", out1)
            build_to(_REPO_ROOT / "graph", out2)
            for name in ("index.html", "observatory.json", "BUILD_INFO.json"):
                self.assertEqual(
                    (out1 / name).read_bytes(), (out2 / name).read_bytes(),
                    f"{name} differs between consecutive builds")


if __name__ == "__main__":
    unittest.main()
