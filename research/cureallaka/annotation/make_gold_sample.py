#!/usr/bin/env python3
"""
make_gold_sample.py — build annotation/gold_sample.csv. Deterministic, seeded.

Reads ONLY data/processed/phenotype/user_patterns.json (the classifier's per-user label
output: user_hash, platform, released_label) and data/processed/user_index.json (platform
scope). Emits hashes and labels ONLY — no text is read, quoted, or written (COMMON_RULES
#5; the WP-1 T11 handoff requires "hashes only, no text").

Strata: platform (facebook/reddit) x released_label class, grouped for the sample into
ACUTE (released_label ACUTE), TARDIVE (TARDIVE and TARDIVE+CHRONIC), and UNCLASSIFIABLE,
per the WP-1 T11 handoff. Allocation: proportional to stratum size with a floor so the
rare TARDIVE stratum is actually represented (proportional allocation over 50 would give
it 0). The algorithm is fixed and the seed is recorded; re-running reproduces the file
byte-for-byte.

Seed: 20260921.
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PATTERNS = REPO / "data" / "processed" / "phenotype" / "user_patterns.json"
INDEX = REPO / "data" / "processed" / "user_index.json"
OUT = Path(__file__).resolve().parent / "gold_sample.csv"

SEED = 20260921
N = 50

def class_of(released_label: str) -> str:
    if released_label == "ACUTE":
        return "ACUTE"
    if released_label in ("TARDIVE", "TARDIVE+CHRONIC"):
        return "TARDIVE"
    if released_label == "UNCLASSIFIABLE":
        return "UNCLASSIFIABLE"
    return "OTHER"  # CHRONIC / WITHDRAWAL — outside the handoff's three strata


def main() -> None:
    d = json.loads(PATTERNS.read_text(encoding="utf-8-sig"))
    platforms = {}
    try:
        idx = json.loads(INDEX.read_text(encoding="utf-8-sig"))
        if isinstance(idx, dict):
            platforms = idx
    except (OSError, json.JSONDecodeError):
        platforms = {}

    rows = []
    for u in d["users"]:
        h = u["user_hash"]
        plat = u.get("platform") or (platforms.get(h, {}) or {}).get("platform") or "?"
        rows.append({
            "user_hash": h,
            "platform": plat,
            "released_label": u.get("released_label") or "?",
            "stratum": class_of(u.get("released_label") or ""),
        })

    # Only users the classifier actually labeled (the file's own lane meta governs which).
    from collections import defaultdict
    cells = defaultdict(list)
    for r in rows:
        cells[(r["stratum"], r["platform"])].append(r)
    for cell in cells.values():
        cell.sort(key=lambda r: r["user_hash"])

    rng = random.Random(SEED)
    total = sum(len(v) for v in cells.values())

    # Allocation (fixed, documented): ACUTE 10, TARDIVE 6 (of 14), UNCLASSIFIABLE the
    # remaining 34 — distributed across platforms within each stratum by largest-remainder,
    # each populated cell at least 1 where its size allows, capped by cell size. OTHER
    # labels (CHRONIC / WITHDRAWAL) are outside the handoff's three strata: excluded.
    TARGET = {"ACUTE": 10, "TARDIVE": 6}
    strata = sorted({s for (s, _) in cells} - {"OTHER"})
    want_unc = N - sum(TARGET.get(s, 0) for s in strata if s != "UNCLASSIFIABLE")
    alloc = {}
    for s in strata:
        plat_cells = {p: cells[(s, p)] for p in sorted(set(cells) and {"facebook", "reddit"})
                      if (s, p) in cells}
        tot = sum(len(v) for v in plat_cells.values())
        if not tot:
            continue
        want = TARGET.get(s, 0) if s != "UNCLASSIFIABLE" else max(0, want_unc)
        shares = {p: len(plat_cells[p]) * want / tot for p in plat_cells}
        allocs = {p: min(len(plat_cells[p]), max(1, int(shares[p]))) for p in plat_cells}
        while sum(allocs.values()) > want:
            p = max(allocs, key=lambda q: allocs[q] - shares[q])
            if allocs[p] <= 1:
                break
            allocs[p] -= 1
        while sum(allocs.values()) < want:
            room = {q: len(plat_cells[q]) - allocs[q] for q in allocs
                    if len(plat_cells[q]) > allocs[q]}
            if not room:
                break
            p = max(room, key=lambda q: shares[q] - allocs[q])
            allocs[p] += 1
        for p, a in allocs.items():
            alloc[(s, p)] = a

    picked = []
    for cell in sorted(cells):
        members = cells[cell]
        k = min(alloc.get(cell, 0), len(members))
        if k:
            picked.extend(rng.sample(members, k))
    picked = [r for r in picked if r["stratum"] != "OTHER"]
    picked.sort(key=lambda r: r["user_hash"])

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["user_hash", "platform", "released_label", "stratum"])
        for r in picked:
            w.writerow([r["user_hash"], r["platform"], r["released_label"], r["stratum"]])

    print("gold_sample: " + str(len(picked)) + " rows, seed " + str(SEED))
    from collections import Counter
    print("strata: " + str(dict(Counter(r["stratum"] for r in picked))))
    print("platforms: " + str(dict(Counter(r["platform"] for r in picked))))


if __name__ == "__main__":
    main()