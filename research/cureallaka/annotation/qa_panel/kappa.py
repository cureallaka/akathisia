#!/usr/bin/env python3
"""Cohen's kappa per field for two panel seats. Stdlib only.

    py -B annotation/qa_panel/kappa.py --a seatA.jsonl --b seatB.jsonl --fields f1,f2 [--out summary.json]

Seat files are JSONL, one object per row: {"row_id": ..., "<field>": <label>, ...}; they
live in the gitignored work directory. Rows are paired by row_id; a row missing a label
in either seat is not counted for that field. Output is counts and kappa only.
"""

import argparse
import collections
import json
import sys
from pathlib import Path


def kappa_table(table):
    """Cohen's kappa from a k x k agreement table (rows: seat A, cols: seat B)."""
    n = sum(sum(r) for r in table)
    if n == 0:
        return None
    po = sum(table[i][i] for i in range(len(table))) / n
    rows = [sum(r) for r in table]
    cols = [sum(table[i][j] for i in range(len(table))) for j in range(len(table))]
    pe = sum(r * c for r, c in zip(rows, cols)) / (n * n)
    if pe == 1:
        return None  # one category used by both seats: kappa undefined
    return (po - pe) / (1 - pe)


def kappa_labels(a, b):
    """Cohen's kappa for two equal-length label lists."""
    if len(a) != len(b):
        raise ValueError("label lists differ in length")
    cats = sorted(set(a) | set(b), key=str)
    idx = {c: i for i, c in enumerate(cats)}
    table = [[0] * len(cats) for _ in cats]
    for x, y in zip(a, b):
        table[idx[x]][idx[y]] += 1
    return kappa_table(table)


def _load(path):
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            out[rec["row_id"]] = rec
    return out


def report(a_path, b_path, fields):
    a, b = _load(a_path), _load(b_path)
    out = {}
    for f in fields:
        pairs = [(a[r][f], b[r][f]) for r in sorted(set(a) & set(b), key=str)
                 if a[r].get(f) is not None and b[r].get(f) is not None]
        agree = sum(1 for x, y in pairs if x == y)
        k = kappa_labels([x for x, _ in pairs], [y for _, y in pairs]) if pairs else None
        out[f] = {"n": len(pairs), "agree": agree, "disagree": len(pairs) - agree, "kappa": k}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--fields", required=True)
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    rep = report(args.a, args.b, [f for f in args.fields.split(",") if f])
    text = json.dumps(rep, sort_keys=True, indent=2) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
