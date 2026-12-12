#!/usr/bin/env python3
"""Check that shared/public artifacts still represent their current source.

Unlike program_check.py (integrity at deliberately pinned commits), this checks
the working tree. Offline; no patient files, model calls, writes to artifacts,
or changes to the scientific evaluation layer. Exit 1 on drift or missing input.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_graph_index  # noqa: E402
import export_manifest  # noqa: E402


def read_lf(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def compare(path: Path, expected: str) -> bool:
    return path.is_file() and read_lf(path) == expected


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args],
                          capture_output=True, text=True, timeout=30)


def public_builder(root: Path):
    spec = importlib.util.spec_from_file_location(
        "observatory_output_check", root / "product/observatory/build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_public(root: Path, builder=None) -> list[dict]:
    """Regenerate with verified, recorded provenance, comparing *all* bytes.

    Unrelated later commits do not make a build stale. The recorded commit must
    be an ancestor, and its graph, renderer and gate must match the working
    tree. Thus pinning an old SHA cannot hide a changed graph or renderer.
    """
    out = root / "product/build/public"
    info = json.loads(read_lf(out / "BUILD_INFO.json"))
    sha = info.get("source_git_sha")
    if not isinstance(sha, str) or len(sha) != 40 or any(c not in "0123456789abcdef" for c in sha):
        raise ValueError("Observatory source_git_sha must be a full commit SHA")
    if git(root, "merge-base", "--is-ancestor", sha, "HEAD").returncode:
        raise ValueError("Observatory source commit is missing or is not an ancestor of HEAD")
    date = git(root, "show", "-s", "--format=%cI", sha)
    if date.returncode or info.get("source_git_commit_date") != date.stdout.strip():
        raise ValueError("Observatory source commit date does not match git")
    inputs = ["graph", "product/observatory/build.py", "evaluation/gates/gate0_schema.py"]
    diff = git(root, "diff", "--exit-code", sha, "--", *inputs)
    untracked = git(root, "ls-files", "--others", "--exclude-standard", "--", *inputs)
    if diff.returncode or untracked.returncode or untracked.stdout.strip():
        raise ValueError("Observatory source inputs differ from its recorded commit; rebuild after recording source changes")
    builder = builder or public_builder(root)
    provenance = {("rev-parse", "HEAD"): sha,
                  ("log", "-1", "--format=%cI"): date.stdout.strip()}

    def recorded_git(args):
        return provenance[tuple(args)]

    rows = []
    with tempfile.TemporaryDirectory(prefix="akathisia-output-check-") as td:
        temp = Path(td)
        with patch.object(builder, "_git", side_effect=recorded_git):
            builder.build_lane_public(root / "graph", temp)
        for filename in ("index.html", "observatory.json", "BUILD_INFO.json"):
            rows.append({"artifact": f"product/build/public/{filename}",
                         "fresh": compare(out / filename, read_lf(temp / filename))})
    return rows


def check(root: Path = ROOT) -> list[dict]:
    rows = []
    for artifact, generate in (
        ("exports/graph-index-v1.json",
         lambda: export_graph_index.dumps(export_graph_index.build(root / "graph"))),
        ("EXPORT.json", lambda: export_manifest.dumps(export_manifest.build())),
    ):
        try:
            rows.append({"artifact": artifact,
                         "fresh": compare(root / artifact, generate())})
        except (OSError, ValueError, KeyError, SystemExit) as exc:
            rows.append({"artifact": artifact, "fresh": False, "error": str(exc)})
    try:
        rows.extend(check_public(root))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        rows.append({"artifact": "product/build/public", "fresh": False, "error": str(exc)})
    try:
        if (root / "program/reviews/FINAL-REVIEW-V1-results.json").exists():
            import program_panel_loop as program_loop
        else:
            import program_loop
        summary = json.loads(read_lf(root / "exports/program-output-status-v1.json"))
        # Verify tracked dependencies without private caches or model calls.
        # Full local --check additionally verifies current review inputs/receipts.
        for key, value in program_loop.current_tracked_inputs(root).items():
            rows.append({"artifact": "program-output-status-v1:" + key,
                         "fresh": summary.get("inputs", {}).get(key) == program_loop.display_hashes({key: value})[key]})
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, StopIteration) as exc:
        rows.append({"artifact": "exports/program-output-status-v1.json", "fresh": False, "error": str(exc)})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    rows = check()
    ok = all(row["fresh"] for row in rows)
    if args.json:
        print(json.dumps({"schema": "output-freshness/v1", "fresh": ok,
                          "research_validation": "NOT_ASSESSED", "checks": rows}, indent=2))
    else:
        for row in rows:
            print(("PASS " if row["fresh"] else "STALE ") + row["artifact"]
                  + (": " + row["error"] if row.get("error") else ""))
        print("Output freshness only; biological validity and publication approval are separate.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
