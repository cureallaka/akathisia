#!/usr/bin/env python3
"""Drive one registered QA panel batch. Dry-run by default; this tooling calls no model.

    py -B annotation/qa_panel/driver.py <registration.json>          # validate + render inputs
    py -B annotation/qa_panel/driver.py <registration.json> --run    # refuses (see below)

Validation: >= 2 seats from >= 2 distinct model families, an arbiter from a family no seat
uses (maintainer ruling 2026-09-25 #2), the row-list and prompt hashes match the registration.
Dry run renders one input file per seat into the gitignored work directory
(annotation/qa_panel/work/<batch>/seat-<X>.jsonl) and prints counts only - never a row.
--run refuses unless the registration is valid AND names a positive spend cap (owner box
A2); even then it stops, because box A1 authorises tooling with no model call.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK = REPO_ROOT / "annotation" / "qa_panel" / "work"


def validate(reg):
    errs = []
    seats = reg.get("seats") or []
    fams = [s.get("family") for s in seats]
    if len(seats) < 2:
        errs.append("needs at least two seats")
    if len(set(fams)) < 2:
        errs.append("seats must come from at least two model families")
    arb = (reg.get("arbiter") or {}).get("family")
    if not arb or arb in fams:
        errs.append("the arbiter must come from a third family no seat uses")
    if not reg.get("fields"):
        errs.append("no fields registered")
    for key in ("row_list", "prompt"):
        item = reg.get(key) or {}
        p = Path(item.get("path") or "")
        if not p.is_absolute():
            p = REPO_ROOT / p
        if not p.is_file():
            errs.append(f"{key} file missing")
        elif hashlib.sha256(p.read_bytes()).hexdigest() != item.get("sha256"):
            errs.append(f"{key} sha256 does not match the registration")
    return errs


def _abs(path):
    p = Path(path)
    return p if p.is_absolute() else REPO_ROOT / p


def render(reg, work_root=WORK):
    rows = [json.loads(line) for line in
            _abs(reg["row_list"]["path"]).read_text(encoding="utf-8").splitlines() if line.strip()]
    out_dir = Path(work_root) / reg["batch_id"]
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for s in reg["seats"]:
        lines = [json.dumps({"row_id": r.get("row_id"), "seat": s["seat"], "model_id": s["model_id"],
                             "prompt_sha256": reg["prompt"]["sha256"], "fields": reg["fields"],
                             "row": r}, sort_keys=True, ensure_ascii=False) for r in rows]
        f = out_dir / f"seat-{s['seat']}.jsonl"
        f.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
        written.append(f)
    return len(rows), written


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("registration")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--work-dir", default=str(WORK))
    args = ap.parse_args(argv)
    reg = json.loads(Path(args.registration).read_text(encoding="utf-8"))
    errs = validate(reg)
    for e in errs:
        print("invalid:", e)
    if args.run:
        cap = reg.get("spend_cap_usd")
        if errs:
            print("refusing --run: the registration is invalid")
        elif not isinstance(cap, (int, float)) or cap <= 0:
            print("refusing --run: no positive spend cap registered (owner box A2)")
        else:
            print("refusing --run: this tooling makes no model call (owner box A1)")
        return 2
    if errs:
        return 1
    n, files = render(reg, args.work_dir)
    print(f"dry run {reg['batch_id']}: {n} rows x {len(files)} seats -> {len(files)} input files "
          f"(gitignored work dir); fields {len(reg['fields'])}; arbiter family registered")
    return 0


if __name__ == "__main__":
    sys.exit(main())
