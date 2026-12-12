"""RSI-1 T0 s6 (HANDOFF-2026-10-13 §1.2): verify restored cache roots under work/cache/ against the archive's MANIFEST.tsv.

Every MANIFEST row whose first path segment is one of the named roots must exist under work/cache/ with the same size
and sha256, and no extra file may exist under those roots. Prints counts per root; exit 1 on any mismatch.

    py -B discovery/mechmap/tools/rsi1_restore_verify.py http-p3a http-p3b http-p3c http-p3c-failed http-p3d http-p3e
"""
import collections
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
CACHE = os.path.join(MM, "work", "cache")
# 2026-10-21: archive moved <archive> -> <archive>\aka-cache-archive (maintainer move; bytes unchanged).
MANIFEST = r"<work>\<archive>\aka-cache-archive\mechmap-2026-10-12\MANIFEST.tsv"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(roots):
    want = {}
    with open(MANIFEST, encoding="utf-8") as f:
        next(f)
        for line in f:
            path, size, digest = line.rstrip("\n").split("\t")
            if path.split("/", 1)[0] in roots:
                want[path] = (int(size), digest)
    out = collections.Counter()
    for path, (size, digest) in sorted(want.items()):
        root = path.split("/", 1)[0]
        p = os.path.join(CACHE, *path.split("/"))
        if not os.path.exists(p):
            out[root + ":MISSING"] += 1
        elif os.path.getsize(p) != size or sha256(p) != digest:
            out[root + ":MISMATCH"] += 1
        else:
            out[root + ":OK"] += 1
    for root in roots:
        for d, _, files in os.walk(os.path.join(CACHE, root)):
            for n in files:
                rel = os.path.relpath(os.path.join(d, n), CACHE).replace(os.sep, "/")
                if rel not in want:
                    out[root + ":EXTRA"] += 1
    for k in sorted(out):
        print(k, out[k])
    bad = sum(v for k, v in out.items() if not k.endswith(":OK"))
    print("restore-verify:", "PASS" if not bad else f"FAIL ({bad})", "files", sum(out.values()))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
