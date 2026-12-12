"""Regression checks for stale artifacts, including valid hashes of old output."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_outputs as checks


class FakeBuilder:
    def _git(self, args):
        raise AssertionError("provenance was not pinned")

    def build_lane_public(self, graph, out):
        info = {"source_git_sha": self._git(["rev-parse", "HEAD"]),
                "source_git_commit_date": self._git(["log", "-1", "--format=%cI"])}
        for filename, text in (
            ("index.html", "current graph\n"),
            ("observatory.json", '{"edges": ["new-edge"]}\n'),
            ("BUILD_INFO.json", json.dumps(info) + "\n"),
        ):
            (out / filename).write_text(text, encoding="utf-8")


class FreshnessTests(unittest.TestCase):
    SHA = "a" * 40
    DATE = "2026-10-15T16:00:00Z"

    def git_result(self, root, *args):
        value = self.DATE + "\n" if args[0] == "show" else ""
        return subprocess.CompletedProcess(args, 0, value, "")

    def fixture(self, root):
        out = root / "product/build/public"
        out.mkdir(parents=True)
        builder = FakeBuilder()
        with patch.object(builder, "_git", side_effect=lambda a: self.SHA if a[0] == "rev-parse" else self.DATE):
            builder.build_lane_public(root / "graph", out)
        return out, builder

    def test_current_outputs_pass_after_unrelated_commit(self):
        with tempfile.TemporaryDirectory() as td, patch.object(checks, "git", side_effect=self.git_result):
            root = Path(td)
            _, builder = self.fixture(root)
            self.assertTrue(all(r["fresh"] for r in checks.check_public(root, builder)))

    def test_old_json_with_valid_provenance_is_still_stale(self):
        with tempfile.TemporaryDirectory() as td, patch.object(checks, "git", side_effect=self.git_result):
            root = Path(td)
            out, builder = self.fixture(root)
            (out / "observatory.json").write_text('{"edges": []}\n', encoding="utf-8")
            failed = [r["artifact"] for r in checks.check_public(root, builder) if not r["fresh"]]
            self.assertEqual(failed, ["product/build/public/observatory.json"])

    def test_rendered_html_is_checked_too(self):
        with tempfile.TemporaryDirectory() as td, patch.object(checks, "git", side_effect=self.git_result):
            root = Path(td)
            out, builder = self.fixture(root)
            (out / "index.html").write_text("old graph\n", encoding="utf-8")
            self.assertFalse(checks.check_public(root, builder)[0]["fresh"])

    def test_changed_source_or_new_untracked_graph_is_rejected(self):
        for changed_command in ("diff", "ls-files"):
            with self.subTest(changed_command=changed_command), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                _, builder = self.fixture(root)
                def result(root, *args):
                    if args[0] == changed_command:
                        return subprocess.CompletedProcess(args, int(changed_command == "diff"), "graph/new.md\n", "")
                    return self.git_result(root, *args)
                with patch.object(checks, "git", side_effect=result), self.assertRaises(ValueError):
                    checks.check_public(root, builder)


if __name__ == "__main__":
    unittest.main()
