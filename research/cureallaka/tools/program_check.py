#!/usr/bin/env python3
"""Validate PROGRAM.json (program-manifest/v1) and every wing's EXPORT.json.

    py -B tools/program_check.py [--manifest PROGRAM.json]

Checks the manifest's shape; that every pin is a commit in its wing
(`git cat-file -e <sha>^{commit}`); and, for each wing, reads EXPORT.json with
`git show` AT ITS PIN and verifies every artifact's sha256 at that pin. The
canonical core cannot pin the commit that contains its own export, so its
EXPORT.json is read and verified at HEAD instead. Read-only: git show /
cat-file only, nothing is written anywhere.

Exit 1 only for an invalid manifest, a missing pin, or an artifact hash
mismatch / missing artifact. A wing with no EXPORT.json is a warning
("not yet exported").
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SHA40 = re.compile(r"^[0-9a-f]{40}$")
STATUSES = ("active", "frozen", "active-until-fold-in")
TOP = ("schema", "program", "canonical_core", "wings", "pins", "id_allocators", "interfaces",
       "tier_crosswalk", "owner_rulings", "open_owner_decisions")
INTERFACES = ("program-manifest/v1", "wing-export/v1", "corpus-query/v1", "corpus-result/v1",
              "prediction/v1")
EXPORT_LANES = ("literature", "model-recall", "corpus-counts", "design", "registry", "code")


def validate(m):
    errs = []
    if not isinstance(m, dict):
        return ["manifest is not an object"]
    for k in TOP:
        if k not in m:
            errs.append(f"missing key {k!r}")
    if m.get("schema") != "program-manifest/v1":
        errs.append("schema must be 'program-manifest/v1'")
    wings = m.get("wings") if isinstance(m.get("wings"), list) else []
    names = [w.get("wing") for w in wings if isinstance(w, dict)]
    if len(set(names)) != len(names) or not names:
        errs.append("wings must be a non-empty list with unique 'wing' names")
    if m.get("canonical_core") not in names:
        errs.append("canonical_core must name a wing")
    for w in wings:
        if not isinstance(w, dict):
            errs.append("wing entry is not an object")
            continue
        n = w.get("wing")
        for k in ("wing", "path", "status", "reads_patient_data", "export", "remote"):
            if k not in w:
                errs.append(f"{n}: missing {k!r}")
        if w.get("status") not in STATUSES:
            errs.append(f"{n}: status must be one of {STATUSES}")
        if w.get("status") == "frozen":
            for k in ("frozen_at", "successor"):
                if not w.get(k):
                    errs.append(f"{n}: frozen wing needs {k!r}")
        elif not w.get("role"):
            errs.append(f"{n}: missing 'role'")
        if not isinstance(w.get("reads_patient_data"), bool):
            errs.append(f"{n}: reads_patient_data must be true/false")
        if w.get("export") is not None and not isinstance(w.get("export"), str):
            errs.append(f"{n}: export must be a path or null")
    pins = m.get("pins") if isinstance(m.get("pins"), dict) else {}
    for n in names:
        if not SHA40.match(str(pins.get(n, ""))):
            errs.append(f"pins: {n} needs a 40-hex sha")
    for k in INTERFACES:
        if k not in (m.get("interfaces") or {}):
            errs.append(f"interfaces: missing {k!r}")
    for r in m.get("owner_rulings") or []:
        if not (isinstance(r, dict) and r.get("date") and r.get("ruling")):
            errs.append("owner_rulings entries need date and ruling")
    for d in m.get("open_owner_decisions") or []:
        if not (isinstance(d, dict) and d.get("id") and d.get("decision") and d.get("since")):
            errs.append("open_owner_decisions entries need id, decision, since")
    return errs


def _git(path, *args):
    return subprocess.run(["git", "-C", str(path), *args], capture_output=True)


def check_wing(w, pin, base, is_core):
    """-> (row dict, errors, warnings) for one wing."""
    errs, warns = [], []
    path = (base / w["path"]).resolve()
    row = {"wing": w["wing"], "status": w["status"], "pin": pin[:9], "export": "", "artifacts": 0}
    if _git(path, "cat-file", "-e", pin + "^{commit}").returncode != 0:
        errs.append(f"{w['wing']}: pin {pin[:9]} is not a commit in {w['path']}")
        row["export"] = "PIN MISSING"
        return row, errs, warns
    if w.get("export") is None:
        row["export"] = "none (by design)"
        return row, errs, warns
    ref = "HEAD" if is_core else pin
    shown = _git(path, "show", f"{ref}:{w['export']}")
    if shown.returncode != 0:
        warns.append(f"{w['wing']}: not yet exported (no {w['export']} at {ref if is_core else pin[:9]})")
        row["export"] = "not yet exported"
        return row, errs, warns
    try:
        exp = json.loads(shown.stdout.decode("utf-8"))
    except ValueError:
        errs.append(f"{w['wing']}: {w['export']} is not valid JSON")
        row["export"] = "INVALID"
        return row, errs, warns
    if exp.get("schema") != "wing-export/v1" or exp.get("wing") != w["wing"]:
        errs.append(f"{w['wing']}: EXPORT.json must be wing-export/v1 for this wing")
    for a in exp.get("artifacts") or []:
        blob = _git(path, "show", f"{ref}:{a.get('path')}")
        if blob.returncode != 0:
            errs.append(f"{w['wing']}: artifact {a.get('path')} missing at {ref}")
            continue
        if hashlib.sha256(blob.stdout).hexdigest() != a.get("sha256"):
            errs.append(f"{w['wing']}: sha256 mismatch for {a.get('path')} at {ref}")
        if a.get("lane") not in EXPORT_LANES:
            errs.append(f"{w['wing']}: artifact {a.get('path')} has lane {a.get('lane')!r}")
        row["artifacts"] += 1
    row["export"] = f"verified at {ref if is_core else pin[:9]}" if not errs else "FAILED"
    return row, errs, warns


def check(manifest, base):
    errs = validate(manifest)
    if errs:
        return [], errs, []
    rows, warns = [], []
    for w in manifest["wings"]:
        r, e, wn = check_wing(w, manifest["pins"][w["wing"]], base,
                              w["wing"] == manifest["canonical_core"])
        rows.append(r)
        errs += e
        warns += wn
    return rows, errs, warns


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=str(REPO_ROOT / "PROGRAM.json"))
    args = ap.parse_args(argv)
    mpath = Path(args.manifest)
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    rows, errs, warns = check(manifest, mpath.resolve().parent)
    if rows:
        print(f"{'wing':<11} {'status':<21} {'pin':<10} {'artifacts':>9}  export")
        for r in rows:
            print(f"{r['wing']:<11} {r['status']:<21} {r['pin']:<10} {r['artifacts']:>9}  {r['export']}")
    for w in warns:
        print("warning:", w)
    for e in errs:
        print("ERROR:", e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
