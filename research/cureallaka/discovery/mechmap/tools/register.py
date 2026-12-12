"""Registration records for the Mechanism Map (SPEC.md P9): hash a named set of files before a run.

    py -B discovery/mechmap/tools/register.py write  <STAGE> <path-or-glob> [...]
    py -B discovery/mechmap/tools/register.py verify <STAGE>
    py -B discovery/mechmap/tools/register.py audit  <STAGE>

`write` creates registry/REGISTRATION-<STAGE>.json with the git HEAD it was made at and the sha256
of every matched file (LF-normalised, so a CRLF checkout hashes the same). It refuses to overwrite
an existing record: a registration is never edited, only superseded by a new STAGE name.
Commit the record ALONE, before the first call it governs. `verify` re-hashes the listed files and
exits 1 on any difference. `audit` checks the record against its own commit instead: committed
alone, made at that commit's parent, every hash equal to the file as committed there. It also lists
the files changed since, which is expected when a later step writes a result into a registered file.

Paths and globs are relative to the cureallaka root. The record carries no timestamp (rule 8:
generated files are reproducible); the commit that adds it is the time stamp.
"""
import glob
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
REG = os.path.normpath(os.path.join(HERE, "..", "registry"))


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def record_path(stage):
    if not stage.replace("-", "").replace("_", "").isalnum():
        sys.exit("STAGE must be letters, digits, - or _")
    return os.path.join(REG, f"REGISTRATION-{stage}.json")


def write(stage, patterns):
    out = record_path(stage)
    if os.path.exists(out):
        sys.exit(f"{os.path.relpath(out, ROOT)} exists: registrations are never edited; use a new STAGE name")
    files = {}
    for pat in patterns:
        hits = sorted(glob.glob(os.path.join(ROOT, pat), recursive=True))
        hits = [h for h in hits if os.path.isfile(h) and os.path.abspath(h) != os.path.abspath(out)]  # earlier records chain in; never itself
        if not hits:
            sys.exit(f"pattern matched no file: {pat}")
        for h in hits:
            files[os.path.relpath(h, ROOT).replace(os.sep, "/")] = sha(h)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    rec = {"schema": "mechmap/registration/v1", "stage": stage, "registered_at_head": head,
           "files": dict(sorted(files.items()))}
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"wrote {os.path.relpath(out, ROOT)}: {len(files)} files at {head[:7]}; commit it alone, before the first call it governs")


def verify(stage):
    with open(record_path(stage), encoding="utf-8") as f:
        rec = json.load(f)
    bad = [p for p, h in rec["files"].items() if not os.path.isfile(os.path.join(ROOT, p)) or sha(os.path.join(ROOT, p)) != h]
    for p in bad:
        print(f"CHANGED OR MISSING: {p}")
    print(f"{'OK' if not bad else 'MISMATCH'}: {len(rec['files']) - len(bad)}/{len(rec['files'])} files match REGISTRATION-{stage}")
    sys.exit(1 if bad else 0)


def audit(stage):
    out = record_path(stage)
    rel = os.path.relpath(out, ROOT).replace(os.sep, "/")
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True).stdout
    added = git("log", "--diff-filter=A", "--format=%H", "--", rel).decode().split()
    if not added:
        sys.exit(f"{rel} is not committed")
    c = added[-1]
    with open(out, encoding="utf-8") as f:
        rec = json.load(f)
    alone = git("show", "--name-only", "--format=", c).decode().split() == [rel]
    parent = git("rev-parse", c + "^").decode().strip()
    at = [p for p, h in rec["files"].items()
          if hashlib.sha256(git("show", f"{c}:{p}").replace(b"\r\n", b"\n")).hexdigest() != h]
    since = [p for p, h in rec["files"].items() if not os.path.isfile(os.path.join(ROOT, p)) or sha(os.path.join(ROOT, p)) != h]
    for p in at:
        print(f"DIFFERS AT ITS OWN COMMIT: {p}")
    for p in since:
        print(f"changed since: {p}")
    ok = alone and parent == rec["registered_at_head"] and not at
    print(f"{'OK' if ok else 'FAILED'}: REGISTRATION-{stage} committed {'alone' if alone else 'WITH OTHER FILES'} at {c[:7]}, "
          f"parent {'=' if parent == rec['registered_at_head'] else '!='} registered_at_head; "
          f"{len(rec['files']) - len(at)}/{len(rec['files'])} files match there; {len(since)} changed since")
    sys.exit(0 if ok else 1)


def main():
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "write":
        write(a[1], a[2:])
    elif len(a) == 2 and a[0] == "verify":
        verify(a[1])
    elif len(a) == 2 and a[0] == "audit":
        audit(a[1])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
