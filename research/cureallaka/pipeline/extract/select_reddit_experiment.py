#!/usr/bin/env python3
"""Select the Reddit experiment set - the Ox Alpha comparison arm (2026-08-22).

    python pipeline/extract/select_reddit_experiment.py

Ten users from data/processed/reddit/user_index.json, echoing the FB
calibration recipe (CALIBRATION.md) at smaller scale. Deterministic: strata are
filtered, sorted by user_hash, and the first k taken - no RNG, so the set is
reproducible from the index alone. Writes
data/processed/reddit/calibration_set.json in the same shape the runner reads.

This set exists for ONE experiment: the same prompt on claude-sonnet-4-6 and
stealth/ox-alpha over identical Reddit documents, diffed as a diagnostic. It is
not the Reddit calibration set for the eventual batch run; that gets its own
recipe when Reddit extraction is actually scheduled.

| stratum | n | selector |
|---|---|---|
| mid_volume       | 3 | 10-40 items, >=3000 chars, 2+ threads |
| comment_only     | 2 | 0 posts, >=8 items |
| high_volume      | 1 | 41-150 items (rule fidelity under length) |
| low_volume_reply | 2 | 3-9 items, comment-heavy (context-sensitive class) |
| recovery_arc     | 1 | a post >=1500 chars containing a resolution phrase |
| caregiver        | 1 | a post >=1000 chars with a caregiver phrase |
"""

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
REDDIT = REPO_ROOT / "data" / "processed" / "reddit"

RECOVERY_RE = re.compile(
    r"recover(ed|y)|akathisia (is )?gone|fully (healed|resolved)|"
    r"i('m| am) (finally )?(better|healed|free)", re.I)
CAREGIVER_RE = re.compile(
    r"my (son|daughter|husband|wife|mother|mom|father|dad|brother|sister)\b", re.I)


def items_of(row):
    return row["n_posts"] + row["n_comments"]


def doc_posts(user_hash):
    doc = json.loads(
        (REDDIT / "user_docs" / (user_hash + ".json")).read_text(encoding="utf-8"))
    return [i for i in doc["items"] if i["kind"] == "post"]


def main():
    index = json.loads((REDDIT / "user_index.json").read_text(encoding="utf-8"))
    taken = set()
    candidates = []

    def take(stratum, rows, k, why):
        n = 0
        for row in sorted(rows, key=lambda r: r["user_hash"]):
            if row["user_hash"] in taken or n >= k:
                continue
            taken.add(row["user_hash"])
            candidates.append({
                "user_hash": row["user_hash"],
                "stratum": stratum,
                "metrics": {
                    "items": items_of(row),
                    "n_posts": row["n_posts"],
                    "n_threads": row["n_threads"],
                    "total_chars": row["total_chars"],
                },
                "why": why,
            })
            n += 1

    take("mid_volume",
         [r for r in index
          if 10 <= items_of(r) <= 40 and r["total_chars"] >= 3000
          and r["n_threads"] >= 2],
         3, "10-40 items, >=3000 chars, 2+ threads")
    take("comment_only",
         [r for r in index if r["n_posts"] == 0 and items_of(r) >= 8],
         2, "0 posts, >=8 items - majority class, wrong-context risk")
    take("high_volume",
         [r for r in index if 41 <= items_of(r) <= 150],
         1, "41-150 items - rule fidelity under length")
    take("low_volume_reply",
         [r for r in index
          if 3 <= items_of(r) <= 9 and r["n_comments"] >= r["n_posts"] * 2],
         2, "3-9 items, comment-heavy - the context-sensitive class")

    # Content-scanned strata: only fall back to reading docs for plausible rows.
    recovery_rows = []
    caregiver_rows = []
    for row in index:
        if row["n_posts"] == 0 or row["user_hash"] in taken:
            continue
        if row["total_chars"] < 1000 or items_of(row) > 40:
            continue
        for post in doc_posts(row["user_hash"]):
            if len(post["text"]) >= 1500 and RECOVERY_RE.search(post["text"]):
                recovery_rows.append(row)
                break
            if len(post["text"]) >= 1000 and CAREGIVER_RE.search(post["text"]):
                caregiver_rows.append(row)
                break
    take("recovery_arc", recovery_rows, 1,
         "long post with a resolution phrase - richest timeline")
    take("caregiver", caregiver_rows, 1,
         "long post with a caregiver phrase - human confirms patient != author")

    out = {
        "generated_at_utc": None,  # deterministic content; no timestamp on purpose
        "source": "pipeline/extract/select_reddit_experiment.py (deterministic)",
        "purpose": "ox-alpha comparison arm, owner-authorized 2026-08-22; "
                   "NOT the eventual Reddit batch calibration set",
        "strata": {c["stratum"]: sum(1 for x in candidates
                                     if x["stratum"] == c["stratum"])
                   for c in candidates},
        "candidates": candidates,
    }
    path = REDDIT / "calibration_set.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("wrote {} ({} users)".format(path, len(candidates)))
    for c in candidates:
        print("  {}  {:<16} {:>3} items  {:>6} chars  {}".format(
            c["user_hash"], c["stratum"], c["metrics"]["items"],
            c["metrics"]["total_chars"], c["why"]))


if __name__ == "__main__":
    main()
