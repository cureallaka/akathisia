#!/usr/bin/env python3
"""Tests for tools/program_check.py: a synthetic manifest over temp git repos.

    py -B tools/test_program_check.py
"""

import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from tools import program_check as pc  # noqa: E402


def git(path, *args):
    # empty user.email: git accepts it, and the privacy gate's email rule has nothing to match
    return subprocess.run(["git", "-C", str(path), "-c", "user.name=t",
                           "-c", "user.email=", *args],
                          capture_output=True, text=True, check=True).stdout.strip()


def make_repo(root, name, files):
    p = root / name
    p.mkdir()
    git(p, "init", "-q")
    for rel, data in files.items():
        f = p / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    git(p, "add", "-A")
    git(p, "commit", "-q", "-m", "init")
    return git(p, "rev-parse", "HEAD")


def export_for(wing, path, data, sha=None):
    return json.dumps({"schema": "wing-export/v1", "wing": wing, "generator": "x", "check": "x",
                       "artifacts": [{"id": "a", "path": path, "schema": "s/1",
                                      "sha256": sha or hashlib.sha256(data).hexdigest(),
                                      "bytes": len(data), "records": 1, "lane": "literature",
                                      "consumers": [], "description": "d"}]}).encode("utf-8")


def manifest(pins):
    return {
        "schema": "program-manifest/v1", "program": "p", "canonical_core": "core",
        "wings": [
            {"wing": "core", "path": "../core", "status": "active", "role": "r",
             "reads_patient_data": True, "export": "EXPORT.json", "remote": None},
            {"wing": "good", "path": "../good", "status": "active", "role": "r",
             "reads_patient_data": False, "export": "EXPORT.json", "remote": None},
            {"wing": "bare", "path": "../bare", "status": "frozen", "frozen_at": "abc",
             "successor": "core", "reads_patient_data": False, "export": "EXPORT.json",
             "remote": None},
        ],
        "pins": pins,
        "id_allocators": {}, "interfaces": {k: "x" for k in pc.INTERFACES},
        "tier_crosswalk": "x", "owner_rulings": [{"date": "d", "ruling": "r"}],
        "open_owner_decisions": [{"id": "OD-01", "decision": "d", "since": "s"}],
    }


class ProgramCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        data = b'{"x": 1}\n'
        self.pins = {
            "core": make_repo(root, "core", {"a.json": data,
                                             "EXPORT.json": export_for("core", "a.json", data)}),
            "good": make_repo(root, "good", {"a.json": data,
                                             "EXPORT.json": export_for("good", "a.json", data)}),
            "bare": make_repo(root, "bare", {"README": b"x"}),
        }
        self.base = root / "core"
        self.root = root

    def tearDown(self):
        self.tmp.cleanup()

    def test_clean_manifest_passes_with_warning(self):
        rows, errs, warns = pc.check(manifest(self.pins), self.base)
        self.assertEqual(errs, [])
        self.assertEqual(len(warns), 1)
        self.assertIn("not yet exported", warns[0])
        self.assertEqual([r["artifacts"] for r in rows], [1, 1, 0])

    def test_hash_mismatch_is_an_error(self):
        data = b'{"x": 1}\n'
        (self.root / "good" / "EXPORT.json").write_bytes(
            export_for("good", "a.json", data, sha="0" * 64))
        git(self.root / "good", "commit", "-q", "-am", "bad")
        pins = dict(self.pins, good=git(self.root / "good", "rev-parse", "HEAD"))
        _, errs, _ = pc.check(manifest(pins), self.base)
        self.assertTrue(any("sha256 mismatch" in e for e in errs))

    def test_export_read_at_pin_not_head(self):
        (self.root / "good" / "a.json").write_bytes(b"changed later\n")
        git(self.root / "good", "commit", "-q", "-am", "later")
        _, errs, _ = pc.check(manifest(self.pins), self.base)
        self.assertEqual(errs, [])

    def test_missing_pin_is_an_error(self):
        pins = dict(self.pins, good="f" * 40)
        _, errs, _ = pc.check(manifest(pins), self.base)
        self.assertTrue(any("not a commit" in e for e in errs))

    def test_invalid_manifest(self):
        m = copy.deepcopy(manifest(self.pins))
        del m["tier_crosswalk"]
        m["wings"][1]["status"] = "retired"
        _, errs, _ = pc.check(m, self.base)
        self.assertTrue(any("tier_crosswalk" in e for e in errs))
        self.assertTrue(any("status" in e for e in errs))

    def test_real_manifest_is_valid(self):
        m = json.loads((REPO_ROOT / "PROGRAM.json").read_text(encoding="utf-8"))
        self.assertEqual(pc.validate(m), [])
        self.assertEqual(len(m["wings"]), 9)


if __name__ == "__main__":
    unittest.main()
