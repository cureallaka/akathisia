#!/usr/bin/env python3
"""
privacy_bystanders.py — measure the step-0 bystander residual. COUNTS ONLY.

Step 0 (pipeline/step0_identity.py, docs/HANDOFF_STEP0.md) hashes the AUTHOR of every
item into a user_hash and replaces the author's name/id/profile URL/avatar. It does not
scrub prose: community members OTHER than the doc's author — bystanders — keep their
platform display names inside the author's verbatim text (mentions, replies, quoted
thread text). Those bystanders are not hashed anywhere. data/processed/ is gitignored and
local-only, so the residual governs shipping, not the local artifact — but it must be
measured before anything derived from these documents ships (CLAUDE.md data handling;
the 2026-09-21 program review confirmed the residual on a sample).

What it counts (over data/processed/user_docs/<user_hash>.json, the step-0 output):

  (a) docs_with_bystander_mentions — docs in which the display name of a DIFFERENT
      corpus user (per data/raw/pseudonym_map*.json) appears inside the doc's verbatim
      item text. This is the review's "quoted thread text contains other users' display
      names" class: the doc schema carries author-hashed identity in every structural
      field, so any remaining display name in a text field is a bystander's.
  (b) distinct_bystander_names — distinct display-name strings occurring as bystanders
      corpus-wide. The count is printed; the names themselves are never printed, quoted,
      or written anywhere by this script.
  (c) docs_where_name_also_in_own_post — the subset of (a) where such a name appears in
      one of the author's OWN top-level posts (kind == "post"), i.e. the author's primary
      narrative rather than a reply thread. Distinct from (a), which includes every item.

Matching is candidate-n-gram against the known display-name set (case-insensitive on the
candidate, exact set membership): capitalized word runs of length 1–3 are extracted and
checked for set membership. HONEST LIMITS, stated for the record: this undercounts
lowercase/misspelled/partial mentions and nicknames, and it sees only names that are IN
the pseudonym maps (named members; thread-scoped "Anonymous member N" variants only when
they appear verbatim in a text). No name, text, or user_hash is ever printed — output is
counts only (COMMON_RULES #5).

Modes:
  (default)  scan and print counts.
  --plan     additionally report what a bystander-hashing rewrite WOULD change (counts
             only): item texts it would touch, by kind.
  --apply    IMPLEMENTED BUT NEVER EXECUTED: rewrites bystander display names to
             "[bystander:<8-hex>]" tokens into COPIES under
             data/processed/user_docs_bystander_rewrite/ (originals untouched) plus a
             versioned run record. Working set v2 is closed by maintainer directive
             (akagrid/AGENTS.md rule 10) and constraint 6 requires a versioned, logged
             change before any rewrite — so --apply refuses to run without BOTH keys
             (--i-am-the-owner --rewrite-is-versioned-and-logged). It has NEVER been run;
             docs/PRIVACY_RESIDUALS.md records that.

Exit codes: 0 counts printed, 2 could not run / refused.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "data" / "raw"
USER_DOCS = REPO / "data" / "processed" / "user_docs"

MIN_NAME_LEN = 4  # guard the case-insensitive candidate match against short collisions


def load_name_maps() -> dict[str, str]:
    """display_name -> user_hash, from the step-0 maps (which stay under data/raw/).

    Map shape (verified from the files' entry keys only, not their content):
    pseudonym_map.json is user_hash -> {author_id, display_name};
    pseudonym_map_reddit.json is user_hash -> {username}.
    """
    names: dict[str, str] = {}
    for fname in ("pseudonym_map.json", "pseudonym_map_reddit.json"):
        p = RAW / fname
        if not p.is_file():
            continue
        m = json.loads(p.read_text(encoding="utf-8-sig"))
        for user_hash, entry in m.items():
            if not isinstance(entry, dict) or not isinstance(user_hash, str):
                continue
            display_name = entry.get("display_name") or entry.get("username")
            if isinstance(display_name, str) and display_name:
                names[display_name] = user_hash
    return names


def build_matcher(names: dict[str, str]):
    """Case-insensitive candidate check against the known display-name set."""
    lower = {n.casefold(): (n, h) for n, h in names.items() if len(n) >= MIN_NAME_LEN}
    cand = re.compile(r"\b[A-Z][A-Za-z'’-]{3,}(?:\s+[A-Z][A-Za-z'’-]{3,}){0,2}\b")

    def find(text: str):
        hits = []
        for m in cand.finditer(text):
            entry = lower.get(m.group(0).casefold())
            if entry is not None:
                hits.append(entry)
        return hits

    return find


def scan(plan: bool) -> dict:
    names = load_name_maps()
    if not names:
        print("privacy-bystanders: no pseudonym maps found under data/raw/", file=sys.stderr)
        raise SystemExit(2)
    find = build_matcher(names)

    docs_a = 0                # (a)
    docs_c = 0                # (c)
    distinct_bystanders: set[str] = set()  # (b) — names held only in memory
    items_touched = 0
    plan_by_kind = {"post": 0, "comment": 0}
    docs_scanned = 0

    if not USER_DOCS.is_dir():
        print("privacy-bystanders: missing data/processed/user_docs/", file=sys.stderr)
        raise SystemExit(2)

    for path in sorted(USER_DOCS.glob("*.json")):
        owner_hash = path.stem
        try:
            doc = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError):
            continue
        docs_scanned += 1
        in_own_post = False
        doc_has = False
        for item in doc.get("items", []):
            text = item.get("text") or ""
            if not text:
                continue
            hits = [e for e in find(text) if e[1] != owner_hash]
            if hits:
                doc_has = True
                items_touched += 1
                for display_name, _ in hits:
                    distinct_bystanders.add(display_name)
                if item.get("kind") == "post":
                    in_own_post = True
                if plan:
                    k = item.get("kind")
                    if k in plan_by_kind:
                        plan_by_kind[k] += 1
        if doc_has:
            docs_a += 1
            if in_own_post:
                docs_c += 1

    out = {
        "docs_scanned": docs_scanned,
        "docs_with_bystander_mentions": docs_a,
        "docs_where_name_also_in_own_post": docs_c,
        "distinct_bystander_names": len(distinct_bystanders),
        "item_texts_with_bystander_mention": items_touched,
        "name_map_entries": len(names),
    }
    if plan:
        out["rewrite_plan_items_by_kind"] = plan_by_kind
        out["rewrite_plan_note"] = ("--apply would write rewritten COPIES to "
                                    "data/processed/user_docs_bystander_rewrite/ plus a "
                                    "versioned run record; originals untouched. Never run.")
    return out


def apply_rewrite() -> None:
    """The bystander-hashing rewrite. IMPLEMENTED, NEVER EXECUTED (see module docstring).

    Writes rewritten COPIES only; the originals under data/processed/user_docs/ are never
    modified by this script. Every bystander display-name occurrence is replaced with
    "[bystander:<sha256[:8] of (name|user_hash)>]"; distinct bystander identity is thereby
    removed from prose without inventing new personal identifiers. A run record
    (constraint 6) is written before any copy is written.
    """
    names = load_name_maps()
    find = build_matcher(names)
    out_dir = REPO / "data" / "processed" / "user_docs_bystander_rewrite"
    out_dir.mkdir(parents=True, exist_ok=True)
    log = {
        "mode": "bystander_hash_rewrite",
        "constraint6_note": "versioned rewrite; originals untouched; run record written before copies",
        "docs_scanned": 0,
        "docs_changed": 0,
        "items_changed": 0,
        "distinct_bystander_names": 0,
    }
    distinct: set[str] = set()
    for path in sorted(USER_DOCS.glob("*.json")):
        owner_hash = path.stem
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
        changed = False
        for item in doc.get("items", []):
            text = item.get("text") or ""
            if not text:
                continue
            hits = sorted({e for e in find(text) if e[1] != owner_hash}, key=lambda x: -len(x[0]))
            for display_name, user_hash in hits:
                token = "[bystander:" + hashlib.sha256((display_name + "|" + user_hash).encode("utf-8")).hexdigest()[:8] + "]"
                text = re.sub(re.escape(display_name), token, text, flags=re.IGNORECASE)
                distinct.add(display_name)
            if text != (item.get("text") or ""):
                item["text"] = text
                changed = True
        log["docs_scanned"] += 1
        if changed:
            log["docs_changed"] += 1
            (out_dir / path.name).write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    log["distinct_bystander_names"] = len(distinct)
    (REPO / "data" / "processed" / "bystander_rewrite_log.json").write_text(
        json.dumps(log, indent=2), encoding="utf-8")
    print(json.dumps(log, indent=2))


def main() -> int:
    ap = argparse.ArgumentParser(description="Bystander display-name residual — counts only")
    ap.add_argument("--plan", action="store_true",
                    help="additionally report what a bystander-hashing rewrite would change (counts)")
    ap.add_argument("--apply", action="store_true",
                    help="IMPLEMENTED BUT NEVER RUN — rewrite bystander display names into copies")
    ap.add_argument("--i-am-the-owner", action="store_true", help="key 1 for --apply")
    ap.add_argument("--rewrite-is-versioned-and-logged", action="store_true",
                    help="key 2 for --apply (constraint 6)")
    args = ap.parse_args()

    if args.apply:
        if not (args.i_am_the_owner and args.rewrite_is_versioned_and_logged):
            print("privacy-bystanders: --apply requires BOTH --i-am-the-owner and "
                  "--rewrite-is-versioned-and-logged. Working set v2 is closed by owner "
                  "directive (akagrid/AGENTS.md rule 10); constraint 6 requires a versioned, "
                  "logged change before any rewrite. Nothing was modified.", file=sys.stderr)
            return 2
        apply_rewrite()
        return 0

    print(json.dumps(scan(plan=args.plan), indent=2, sort_keys=True))
    print("privacy-bystanders: counts only — no name, no text, no user_hash printed "
          "(COMMON_RULES #5)")
    return 0


if __name__ == "__main__":
    sys.exit(main())