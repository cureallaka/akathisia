#!/usr/bin/env python3
"""Step 0 for the Reddit corpus - identity assembly and pseudonymization.

    python pipeline/step0_reddit.py --raw data/raw --out data/processed/reddit

The Reddit twin of ``step0_identity.py`` (docs/EXTRACTION.md section 2), kept
as its own script because the two corpora share almost nothing structurally:
Pushshift NDJSON instead of a scraped JSON tree, platform-global usernames
instead of per-scrape author ids, no anonymous-member identity model, no
overlapping-scrape union, and no manifest acceptance counts yet - this script
is what MEASURES the Reddit corpus statistics for data/manifest.md.

Shared invariants, identical to the Facebook pass:
- pseudonymize at step 0: user_hash = HMAC-SHA256(secret, "reddit:"+username),
  same secret file, reverse map in data/raw/pseudonym_map_reddit.json;
- one chronological doc per user, doc format v2 (items carry ``n``; comments
  carry ``in_reply_to``/``thread_root`` context, resolved against ALL walked
  items so replies to deleted-author comments keep their context);
- nothing under the output dir carries a username or permalink outside
  verbatim prose bodies (the documented step 0 residual).

Reddit-specific handling, measured against the actual files:
- authors ``[deleted]`` and ``AutoModerator`` are excluded from identity
  assembly (data/manifest.md; a bot is not a patient) but their texts remain
  resolvable as reply context;
- a submission's text is ``title`` + blank line + ``selftext``; ``[removed]``/
  ``[deleted]`` selftext bodies are kept verbatim and counted;
- comment ``parent_id`` prefixes: ``t3_`` = reply to the submission,
  ``t1_`` = reply to a comment. Depth is computed from the parent chain
  (Pushshift carries no depth field);
- comments whose submission is absent from the submissions file keep their
  thread_ref; the missing root simply yields no context and is counted.

Outputs (all under --out, gitignored):
    user_docs/<hash>.json, user_index.json, step0_reddit_run.json
"""

import argparse
import collections
import datetime
import hashlib
import hmac
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.step0_identity import (  # noqa: E402
    CONTEXT_TEXT_CAP,
    attach_context,
    git_head_sha,
    iso_utc,
    sha256_file,
)

PLATFORM = "reddit"
SUBMISSIONS_FILE = "Akathisia_submissions"
COMMENTS_FILE = "Akathisia_comments"
EXCLUDED_AUTHORS = frozenset({"[deleted]", "AutoModerator"})


class PrivacyError(RuntimeError):
    """An emitted file carried something that must never leave data/raw/."""


def read_ndjson(path):
    with open(path, encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                raise SystemExit(
                    "{}:{}: bad NDJSON line ({})".format(path, line_no, exc)
                )


def to_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def load_corpus(raw_dir, stats):
    """Parse both NDJSON files into normalized items + a context text lookup."""
    sub_path = raw_dir / PLATFORM / SUBMISSIONS_FILE
    com_path = raw_dir / PLATFORM / COMMENTS_FILE
    for path in (sub_path, com_path):
        if not path.exists():
            raise SystemExit("missing input: {}".format(path))

    items = []          # attributable items only
    all_texts = {}      # every item incl. excluded authors, for context
    seen_ids = set()

    for rec in read_ndjson(sub_path):
        sub_id = rec.get("id")
        if not sub_id or ("t3", sub_id) in seen_ids:
            stats["submissions_deduped_or_no_id"] += 1
            continue
        seen_ids.add(("t3", sub_id))
        if rec.get("subreddit") != "Akathisia":
            stats["off_subreddit"] += 1
        thread_ref = "rd:{}".format(sub_id)
        title = (rec.get("title") or "").strip()
        selftext = (rec.get("selftext") or "").strip()
        if selftext in ("[removed]", "[deleted]"):
            stats["selftext_removed_or_deleted"] += 1
        text = (title + "\n\n" + selftext).strip()
        all_texts[thread_ref] = {
            "kind": "post",
            "created_ts": to_int(rec.get("created_utc")),
            "text": text,
        }
        author = (rec.get("author") or "").strip()
        if not author or author in EXCLUDED_AUTHORS:
            stats["submissions_excluded_author"] += 1
            continue
        items.append({
            "author_id": author,
            "corpus_ref": thread_ref,
            "thread_ref": thread_ref,
            "kind": "post",
            "depth": None,
            "parent_ref": None,
            "created_ts": to_int(rec.get("created_utc")),
            "reactions": rec.get("score"),
            "text": text,
        })
        stats["posts"] += 1

    # Comments: two passes - first index parents, then compute depth.
    raw_comments = []
    parent_of = {}  # comment_id -> parent comment_id, or None if root-child
    for rec in read_ndjson(com_path):
        cid = rec.get("id")
        if not cid or ("t1", cid) in seen_ids:
            stats["comments_deduped_or_no_id"] += 1
            continue
        seen_ids.add(("t1", cid))
        # Occasional records carry non-string link/parent ids; coerce.
        link = str(rec.get("link_id") or "")
        parent = str(rec.get("parent_id") or "")
        if not link.startswith("t3_"):
            stats["comments_no_link_id"] += 1
            continue
        sub_id = link[3:]
        parent_of[cid] = parent[3:] if parent.startswith("t1_") else None
        raw_comments.append((cid, sub_id, rec))

    depth_memo = {}

    def depth_of(cid):
        chain = []
        cur = cid
        while cur is not None and cur not in depth_memo:
            chain.append(cur)
            cur = parent_of.get(cur)
            if len(chain) > 10000:  # cycle guard; never seen, fail loud
                raise SystemExit("parent cycle at comment {}".format(cid))
        base = depth_memo.get(cur, -1)  # cur is None (root child) or memoized
        for c in reversed(chain):
            base += 1
            depth_memo[c] = base
        return depth_memo[cid]

    for cid, sub_id, rec in raw_comments:
        thread_ref = "rd:{}".format(sub_id)
        corpus_ref = "{}#{}".format(thread_ref, cid)
        parent_cid = parent_of.get(cid)
        parent_ref = (
            "{}#{}".format(thread_ref, parent_cid) if parent_cid else None
        )
        text = (rec.get("body") or "").strip()
        all_texts[corpus_ref] = {
            "kind": "comment",
            "created_ts": to_int(rec.get("created_utc")),
            "text": text,
        }
        if thread_ref not in all_texts:
            stats["comments_orphan_thread"] += 1
        author = (rec.get("author") or "").strip()
        if not author or author in EXCLUDED_AUTHORS:
            stats["comments_excluded_author"] += 1
            continue
        items.append({
            "author_id": author,
            "corpus_ref": corpus_ref,
            "thread_ref": thread_ref,
            "kind": "comment",
            "depth": depth_of(cid),
            "parent_ref": parent_ref,
            "created_ts": to_int(rec.get("created_utc")),
            "reactions": rec.get("score"),
            "text": text,
        })
        stats["comments"] += 1

    return items, all_texts, {"submissions": sub_path, "comments": com_path}


def pseudonymize(secret, usernames, digest_chars=16):
    mapping = {}
    for username in sorted(usernames):
        message = "{}:{}".format(PLATFORM, username).encode("utf-8")
        digest = hmac.new(secret, message, hashlib.sha256).hexdigest()
        user_hash = digest[:digest_chars]
        if user_hash in mapping and mapping[user_hash] != username:
            raise SystemExit(
                "truncated user_hash collision; raise digest_chars"
            )
        mapping[user_hash] = username
    return mapping


def scan_emitted(obj, path_label, usernames_low, findings):
    """No username or reddit permalink outside verbatim ``text`` bodies."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in ("author", "permalink", "name", "url"):
                findings.append("{}: banned key {!r}".format(path_label, key))
            if key == "text" and isinstance(value, str):
                continue
            scan_emitted(value, path_label, usernames_low, findings)
    elif isinstance(obj, list):
        for value in obj:
            scan_emitted(value, path_label, usernames_low, findings)
    elif isinstance(obj, str):
        low = obj.lower()
        if "reddit.com/" in low:
            findings.append("{}: permalink in metadata".format(path_label))
        for name in usernames_low:
            if name and name in low:
                findings.append(
                    "{}: username leaked into metadata".format(path_label)
                )
                break


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--raw", default="data/raw", type=Path)
    parser.add_argument("--out", default="data/processed/reddit", type=Path)
    args = parser.parse_args(argv)

    raw_dir, out_dir = args.raw, args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    stats = collections.Counter()
    print("reading {} ...".format(raw_dir / PLATFORM))
    items, all_texts, paths = load_corpus(raw_dir, stats)

    secret_path = raw_dir / "pseudonym_secret.bin"
    if not secret_path.exists():
        raise SystemExit(
            "missing {} - run the Facebook step 0 first (shared secret)".format(
                secret_path
            )
        )
    secret = secret_path.read_bytes()

    by_author = collections.defaultdict(list)
    for item in items:
        by_author[item["author_id"]].append(item)
    hash_to_user = pseudonymize(secret, by_author)
    user_to_hash = {v: k for k, v in hash_to_user.items()}

    map_path = raw_dir / "pseudonym_map_reddit.json"
    map_path.write_text(
        json.dumps(
            {h: {"username": u} for h, u in hash_to_user.items()},
            ensure_ascii=False, indent=2,
        ),
        encoding="utf-8",
    )

    docs_dir = out_dir / "user_docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    for stale in docs_dir.glob("*.json"):
        stale.unlink()

    index = []
    context_stats = collections.Counter()
    for username, user_items in by_author.items():
        user_items.sort(key=lambda i: (i["created_ts"] or 0, i["corpus_ref"]))
        user_hash = user_to_hash[username]
        emitted_items = []
        n_posts = n_comments = total_chars = 0
        threads = set()
        for n, item in enumerate(user_items, 1):
            if item["kind"] == "post":
                n_posts += 1
            else:
                n_comments += 1
            total_chars += len(item["text"])
            threads.add(item["thread_ref"])
            emitted_items.append({
                "n": n,
                "corpus_ref": item["corpus_ref"],
                "thread_ref": item["thread_ref"],
                "kind": item["kind"],
                "depth": item["depth"],
                "parent_ref": item["parent_ref"],
                "created_at": (
                    iso_utc(item["created_ts"]) if item["created_ts"] else None
                ),
                "reactions": item["reactions"],
                "text": item["text"],
            })
        attach_context(emitted_items, all_texts, context_stats)
        doc = {
            "user_hash": user_hash,
            "platform": PLATFORM,
            "identity_scope": "durable",  # usernames are platform-global
            "doc_format": 2,
            "items": emitted_items,
        }
        (docs_dir / "{}.json".format(user_hash)).write_text(
            json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        index.append({
            "user_hash": user_hash,
            "identity_scope": "durable",
            "n_posts": n_posts,
            "n_comments": n_comments,
            "n_threads": len(threads),
            "first_activity": emitted_items[0]["created_at"],
            "last_activity": emitted_items[-1]["created_at"],
            "total_chars": total_chars,
        })

    index.sort(key=lambda r: (-(r["n_posts"] + r["n_comments"]), r["user_hash"]))
    (out_dir / "user_index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    users = len(index)
    comment_only = sum(1 for r in index if r["n_posts"] == 0)
    run = {
        "step": "step0_reddit",
        "run_at_utc": iso_utc(
            int(datetime.datetime.now(datetime.timezone.utc).timestamp())
        ),
        "git_commit": git_head_sha(REPO_ROOT),
        "platform": PLATFORM,
        "user_hash_algorithm": "HMAC-SHA256(secret, 'reddit:'+username), hex[:16]",
        "inputs": [
            {"file": paths["submissions"].name,
             "sha256": sha256_file(paths["submissions"])},
            {"file": paths["comments"].name,
             "sha256": sha256_file(paths["comments"])},
        ],
        "corpus": {
            "posts": stats.get("posts", 0),
            "comments": stats.get("comments", 0),
            "users": users,
            "comment_only_users": comment_only,
            "users_3plus_items": sum(
                1 for r in index if r["n_posts"] + r["n_comments"] >= 3),
            "users_2plus_threads": sum(1 for r in index if r["n_threads"] >= 2),
            "excluded_author_items": (
                stats.get("submissions_excluded_author", 0)
                + stats.get("comments_excluded_author", 0)),
            "selftext_removed_or_deleted": stats.get(
                "selftext_removed_or_deleted", 0),
            "orphan_thread_comments": stats.get("comments_orphan_thread", 0),
            "off_subreddit": stats.get("off_subreddit", 0),
            "deduped_or_no_id": (
                stats.get("submissions_deduped_or_no_id", 0)
                + stats.get("comments_deduped_or_no_id", 0)),
        },
        "doc_format": 2,
        "context": {
            "text_cap_chars": CONTEXT_TEXT_CAP,
            "in_reply_to_attached": context_stats.get("context_in_reply_to", 0),
            "thread_root_attached": context_stats.get("context_thread_root", 0),
            "truncated": context_stats.get("context_truncated", 0),
            "parent_unresolved": context_stats.get(
                "context_parent_unresolved", 0),
        },
        "outputs": {"user_docs": users, "user_index": "user_index.json"},
    }
    (out_dir / "step0_reddit_run.json").write_text(
        json.dumps(run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print("running privacy self-checks ...")
    sample = [u.lower() for u in sorted(by_author, key=lambda u: -len(u))[:50]]
    findings = []
    emitted = sorted(docs_dir.glob("*.json")) + [
        out_dir / "user_index.json", out_dir / "step0_reddit_run.json"]
    for path in emitted:
        scan_emitted(
            json.loads(path.read_text(encoding="utf-8")),
            path.name, sample, findings,
        )
    for stray in out_dir.rglob("pseudonym*"):
        findings.append("pseudonym material leaked into the build: {}".format(stray))
    if findings:
        raise PrivacyError(
            "privacy self-check failed ({} finding(s)):\n{}".format(
                len(findings), "\n".join("  " + f for f in findings[:20])
            )
        )

    c = run["corpus"]
    ctx = run["context"]
    print()
    print("=" * 70)
    print("STEP 0 (REDDIT) COMPLETE")
    print("=" * 70)
    print("posts {}   comments {}   users {}".format(
        c["posts"], c["comments"], c["users"]))
    print("comment-only {} ({:.0%})   3+ items {}   2+ threads {}".format(
        c["comment_only_users"], c["comment_only_users"] / users,
        c["users_3plus_items"], c["users_2plus_threads"]))
    print("excluded-author items {}   removed/deleted selftexts {}   "
          "orphan-thread comments {}".format(
              c["excluded_author_items"], c["selftext_removed_or_deleted"],
              c["orphan_thread_comments"]))
    print("context: {} in_reply_to, {} thread_root, {} truncated, "
          "{} unresolved".format(
              ctx["in_reply_to_attached"], ctx["thread_root_attached"],
              ctx["truncated"], ctx["parent_unresolved"]))
    print("{} files scanned clean".format(len(emitted)))
    print("wrote {} (docs), user_index.json, step0_reddit_run.json".format(docs_dir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
