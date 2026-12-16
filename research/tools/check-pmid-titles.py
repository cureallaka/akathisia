#!/usr/bin/env python3
"""Check that one PMID never carries two different papers.

    python3 research/tools/check-pmid-titles.py          # report
    python3 research/tools/check-pmid-titles.py --check   # exit 1 on a mismatch

Every wing cites PubMed by id, and the same paper is cited from many files under
many shorthand labels. A model that invents a citation, or a hand edit that moves
an id onto the wrong line, shows up as one id carrying two unrelated titles. This
walks every JSON and JSONL file in the repository, collects each pmid with the
title beside it, and reports the ids whose titles do not look like the same paper.

A shorthand ("zolmitriptan for nia") counts as the same paper as the full title
when they share at least two content words. Seven ids share fewer than that and
were still the same paper when read by hand; they sit in
pmid-titles-reviewed.json and are reported but do not fail --check. Delete an id
from that file to see it fail again. Stdlib only, no network.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

STOP = set("the of and a an in for to on with by is are as at from its it be".split())
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TITLE_KEYS = ("title", "article_title", "citation", "name")


def norm(text):
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", str(text).lower()).split())[:90]


def content_words(title):
    return {w for w in title.split() if w not in STOP and len(w) > 3}


def collect(node, path, found):
    if isinstance(node, dict):
        pmid = node.get("pmid") or node.get("PMID")
        title = next((node[k] for k in TITLE_KEYS if node.get(k)), None)
        if title and pmid and re.fullmatch(r"\d{6,9}", str(pmid).strip()):
            found[str(pmid).strip()][norm(title)] += 1
        for value in node.values():
            collect(value, path, found)
    elif isinstance(node, list):
        for value in node:
            collect(value, path, found)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="exit 1 on a mismatch")
    args = ap.parse_args()

    found = defaultdict(Counter)
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            if not name.endswith((".json", ".jsonl")):
                continue
            full = os.path.join(dirpath, name)
            try:
                if name.endswith(".jsonl"):
                    for line in open(full, encoding="utf-8", errors="ignore"):
                        if line.strip():
                            collect(json.loads(line), full, found)
                else:
                    collect(json.load(open(full, encoding="utf-8", errors="ignore")), full, found)
            except (ValueError, OSError):
                continue

    reviewed_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "pmid-titles-reviewed.json")
    reviewed = set(json.load(open(reviewed_path, encoding="utf-8"))["reviewed"])

    mismatches = []
    shorthand = 0
    for pmid, titles in found.items():
        if len(titles) < 2:
            continue
        longest = max(titles, key=len)
        words = content_words(longest)
        if any(len(content_words(t) & words) < 2 for t in titles):
            mismatches.append((pmid, sorted(titles)))
        else:
            shorthand += 1

    print("pmids carrying a title: {}".format(len(found)))
    print("pmids written more than one way: {}".format(shorthand + len(mismatches)))
    print("of those, titles that do not look like the same paper: {}".format(len(mismatches)))
    unreviewed = [m for m in mismatches if m[0] not in reviewed]
    print("of those, read by hand and confirmed the same paper: {}".format(
        len(mismatches) - len(unreviewed)))
    for pmid, titles in sorted(unreviewed):
        print("\nPMID {}".format(pmid))
        for t in titles:
            print("  - {}".format(t))
    if unreviewed and args.check:
        print("\nRead each one. If it is the same paper, add it to "
              "pmid-titles-reviewed.json; if not, the citation is wrong.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
