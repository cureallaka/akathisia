"""Seal or verify the external comparator for the Mechanism Map (SPEC.md §9).

The comparator lives OUTSIDE every repo. This tool never prints file contents or file names:
it hashes every file under the named subtrees, writes the full manifest (paths, sizes, hashes)
INTO the sealed folder, and writes only a summary (counts, bytes, tree hash, the two named
reports' hashes) into this repo's registry. A session that authors Mechanism Map content may run
this tool; it may not open the files or read the manifest.

    py -B discovery/mechmap/tools/seal_comparator.py seal   --root <sealed dir> --subtree lab --subtree cleanslate \
        --report cleanslate/deliverable/REPORT-v8.md --report lab/deliverable/REPORT-v3-39.md
    py -B discovery/mechmap/tools/seal_comparator.py verify --root <sealed dir>

Tree hash: sha256 over the manifest text, one line per file, "<sha256>  <bytes>  <relpath>\n",
sorted by relpath (POSIX separators, relative to the sealed root). Any change to any byte, any
rename, any added or removed file changes it.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTRY = os.path.normpath(os.path.join(HERE, "..", "registry", "sealed.json"))
MANIFEST_NAME = "MANIFEST.sha256"
README_NAME = "README-SEALED.txt"


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def walk(root, subtrees):
    entries = []
    for sub in subtrees:
        top = os.path.join(root, sub)
        if not os.path.isdir(top):
            sys.exit(f"subtree missing: {sub}")
        for dirpath, dirnames, filenames in os.walk(top, followlinks=False):
            dirnames.sort()
            for name in sorted(filenames):
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, root).replace(os.sep, "/")
                if os.path.islink(full):
                    target = os.readlink(full)
                    entries.append((rel, hashlib.sha256(("symlink:" + target).encode("utf-8")).hexdigest(), 0, None))
                    continue
                st = os.stat(full)
                entries.append((rel, file_sha256(full), st.st_size, st.st_mtime))
    entries.sort(key=lambda e: e[0])
    return entries


def manifest_text(entries):
    return "".join(f"{sha}  {size}  {rel}\n" for rel, sha, size, _ in entries)


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cmd_seal(a):
    root = os.path.abspath(a.root)
    if os.path.exists(REGISTRY) and not a.force:
        sys.exit(f"registry already exists: {REGISTRY} (use verify; --force only with maintainer approval)")
    entries = walk(root, a.subtree)
    text = manifest_text(entries)
    tree = hashlib.sha256(text.encode("utf-8")).hexdigest()
    with open(os.path.join(root, MANIFEST_NAME), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    by_rel = {rel: (sha, size) for rel, sha, size, _ in entries}
    reports = {}
    for r in a.report:
        if r not in by_rel:
            sys.exit("named report not found in the sealed subtrees (check the path you were given)")
        reports[r] = {"sha256": by_rel[r][0], "bytes": by_rel[r][1]}
    mtimes = [m for _, _, _, m in entries if m is not None]
    per_sub = {}
    for rel, _, size, _ in entries:
        s = rel.split("/", 1)[0]
        c = per_sub.setdefault(s, {"files": 0, "bytes": 0})
        c["files"] += 1
        c["bytes"] += size
    rec = {
        "schema": "mechmap/sealed-comparator/v1",
        "id": "SC-2026-10-04",
        "protocol": "discovery/mechmap/SPEC.md §9",
        "decision": "D10 ticked by the maintainer 2026-10-04",
        "sealed_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sealed_by": "Claude Opus 5.5 session (authors Mechanism Map content): contents not opened, file names not printed",
        "root": root.replace(os.sep, "/"),
        "subtrees": per_sub,
        "file_count": len(entries),
        "total_bytes": sum(e[2] for e in entries),
        "tree_sha256": tree,
        "manifest_file": f"{MANIFEST_NAME} inside root (paths, sizes, hashes; do not read before unsealing)",
        "named_reports": reports,
        "mtime_range_utc": [utc(min(mtimes)), utc(max(mtimes))] if mtimes else None,
        "owner_metadata": {
            "status": "PENDING",
            "requested": [
                "models and tools each run used",
                "whether OpenEvidence was involved, and how",
                "what each run was given (inputs) and asked (prompts/goal)",
                "run dates",
            ],
        },
        "unseal_condition": "only after the first full validation run (SPEC V-A..V-D) is registered and its results are committed; the comparison is done by a session that did not author that run",
        "standing": "comparator, not ground truth; independence is partial (shared model families and training data)",
    }
    os.makedirs(os.path.dirname(REGISTRY), exist_ok=True)
    with open(REGISTRY, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, indent=2, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(root, README_NAME), "w", encoding="utf-8", newline="\n") as f:
        f.write(
            "SEALED: external comparator for the Mechanism Map (cureallaka/discovery/mechmap/SPEC.md §9).\n"
            "Do not open, move, rename or edit anything under lab/ or cleanslate/ before the unseal event.\n"
            f"Tree sha256 {tree} over {len(entries)} files; verify with seal_comparator.py verify.\n"
        )
    print(f"sealed: {len(entries)} files, {rec['total_bytes']} bytes, subtrees {sorted(per_sub)}")
    print(f"tree_sha256 {tree}")
    print(f"named reports hashed: {len(reports)}")
    print(f"registry: {REGISTRY}")


def cmd_verify(a):
    with open(REGISTRY, encoding="utf-8") as f:
        rec = json.load(f)
    root = os.path.abspath(a.root or rec["root"])
    entries = walk(root, sorted(rec["subtrees"]))
    tree = hashlib.sha256(manifest_text(entries).encode("utf-8")).hexdigest()
    ok = tree == rec["tree_sha256"] and len(entries) == rec["file_count"]
    print(f"{'OK' if ok else 'MISMATCH'}: {len(entries)} files, tree_sha256 {tree}")
    sys.exit(0 if ok else 1)


def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("seal")
    s.add_argument("--root", required=True)
    s.add_argument("--subtree", action="append", required=True)
    s.add_argument("--report", action="append", default=[])
    s.add_argument("--force", action="store_true")
    v = sp.add_parser("verify")
    v.add_argument("--root")
    a = p.parse_args()
    cmd_seal(a) if a.cmd == "seal" else cmd_verify(a)


if __name__ == "__main__":
    main()
