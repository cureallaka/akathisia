#!/usr/bin/env python3
"""Pre-register one cross-family QA panel batch (maintainer ruling 2026-09-25 #2).

    py -B annotation/qa_panel/register.py --batch-id <id> --fields outcome,status \
        --rows <gitignored rows.jsonl> --seat <model_id>:<family> --seat <model_id>:<family> \
        --arbiter <model_id>:<family> --prompt <prompt file> [--cap-usd N]

Writes annotation/qa_panel/registrations/<batch-id>.json (tracked): batch id, fields, row
count, the sha256 OF the row-list file (never its rows), each seat's model id and family,
the arbiter's family, the prompt path + sha256, the commit, the spend cap. The row list
must not be trackable: inside this repository it must be gitignored. No timestamps, so a
re-registration at the same commit is byte-identical. Registering calls no model.
"""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
REG_DIR = REPO_ROOT / "annotation" / "qa_panel" / "registrations"
SCHEMA = "qa-panel-registration/v1"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows_path_is_safe(path):
    """Outside the repo: cannot be tracked. Inside: must be gitignored."""
    p = Path(path).resolve()
    try:
        p.relative_to(REPO_ROOT)
    except ValueError:
        return True
    return subprocess.run(["git", "-C", str(REPO_ROOT), "check-ignore", "-q", str(p)]).returncode == 0


def _model(spec):
    model, _, family = spec.rpartition(":")
    if not model or not family:
        raise SystemExit(f"expected <model_id>:<family>, got {spec!r}")
    return {"model_id": model, "family": family}


def _shown(path):
    """Repo-relative for files inside the repository (no absolute home paths in tracked JSON)."""
    p = Path(path).resolve()
    try:
        return p.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return str(p)


def head():
    r = subprocess.run(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or None


def build(batch_id, fields, rows, seats, arbiter, prompt, cap_usd=None, commit=None):
    if not rows_path_is_safe(rows):
        raise SystemExit("refusing: the row-list file is inside the repository and not gitignored")
    n = sum(1 for line in Path(rows).read_text(encoding="utf-8").splitlines() if line.strip())
    return {
        "schema": SCHEMA, "batch_id": batch_id, "fields": list(fields), "row_count": n,
        "row_list": {"path": _shown(rows), "sha256": sha256(rows)},
        "seats": [dict(_model(s), seat=chr(ord("A") + i)) for i, s in enumerate(seats)],
        "arbiter": _model(arbiter),
        "prompt": {"path": _shown(prompt), "sha256": sha256(prompt)},
        "commit": commit if commit is not None else head(),
        "spend_cap_usd": cap_usd,
        "lane": "model judgement: one pre-registered panel pass; never adjudication; an "
                "unresolved row is INSUFFICIENT",
    }


def dumps(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch-id", required=True)
    ap.add_argument("--fields", required=True)
    ap.add_argument("--rows", required=True)
    ap.add_argument("--seat", action="append", required=True)
    ap.add_argument("--arbiter", required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--cap-usd", type=float)
    ap.add_argument("--out-dir", default=str(REG_DIR))
    args = ap.parse_args(argv)
    reg = build(args.batch_id, [f for f in args.fields.split(",") if f], args.rows,
                args.seat, args.arbiter, args.prompt, args.cap_usd)
    out = Path(args.out_dir) / f"{args.batch_id}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(dumps(reg).encode("utf-8"))
    print(f"registered {args.batch_id}: {reg['row_count']} rows, {len(reg['fields'])} fields, "
          f"{len(reg['seats'])} seats")
    return 0


if __name__ == "__main__":
    sys.exit(main())
