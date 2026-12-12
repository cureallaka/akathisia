#!/usr/bin/env python3
"""Step 0 - identity assembly and pseudonymization (docs/EXTRACTION.md section 2).

Turns the raw Facebook scrapes into one chronological document per pseudonymous
user. No LLM, no network, no third-party dependencies: pure parsing, grouping and
HMAC.

    python pipeline/step0_identity.py --raw data/raw --out data/processed

The point of this step is that it is the *last* place a real name exists. The
secret and the reverse mapping are written under ``data/raw/`` and nowhere else;
downstream of here no record carries a name, avatar, profile URL, permalink,
``feedbackId``, ``storyId`` or ``parentFeedbackId``. ``post_id`` / ``commentId``
survive inside ``corpus_ref`` deliberately - grounding requires them, and
``data/processed/`` is gitignored.

Known residual, documented not fixed: free-text bodies keep in-text names and
tags ("Jane did you try..."). Step 0 does not scrub prose. That is why
``data/processed/`` stays gitignored and why the profile-extraction prompt must
forbid copying personal names into profiles.

Facebook only in this pass. ``facebook_adapter`` is the platform seam - a Reddit
adapter yielding the same normalized item dicts can slot in beside it
(``pipeline/step0_reddit.py``).

Doc format v2 (2026-08-22, run-4 review finding): items gain ``n`` (a stable
1-based chronological index the extraction model cites instead of transcribing
long base64 refs - 15 of 390 refs in run 4 were id-transcription corruptions)
and comments gain thread context. ``in_reply_to`` is the immediate parent (the
root post for a top-level comment, the parent comment otherwise) and
``thread_root`` is the root post for deeper replies; both carry only
kind/created_at/text (capped at CONTEXT_TEXT_CAP chars), never any author
identity. When the parent is the subject's own item the context is a
``{"item_n": k, "by_subject": true}`` pointer instead of duplicated text.
Context is resolved against ALL walked items - including ones skipped from
attribution for having no author - so a reply to a deleted or unattributable
item still carries its text. Rationale: two-thirds of users are comment-only
and a reply like "Yes" is uninterpretable without the message it answers;
verified on calibration users in the run-4 human review. Context is for
interpretation only - the prompt forbids extracting from it, and context
entries deliberately carry no ``n`` so they cannot be cited.
"""

import argparse
import collections
import datetime
import hashlib
import hmac
import json
import secrets
import sys
from pathlib import Path

PLATFORM = "facebook"
FULL_FILE = "posts.1785210626.json"
SAMPLE_FILE = "posts.1765266867.json"

# Anonymous participants carry a synthetic author.id that is distinct per thread.
# Matched on display name; the exact variant strings encountered are logged to the
# run record, and the anonymous-count assertion below validates this matcher.
ANON_NAME_PREFIX = "Anonymous"

# Fields that must not survive into anything under data/processed/.
BANNED_KEYS = frozenset(
    {"name", "avatar", "profile", "url", "feedbackId", "storyId", "parentFeedbackId"}
)
# The only key whose value is exempt from the identity/permalink value scan,
# because it is verbatim corpus prose (see "known residual" above).
TEXT_KEY = "text"

# Doc format v2: context text (in_reply_to / thread_root) is capped so one
# enormous root post cannot multiply across every commenter's doc. The cap is
# generous relative to the p90 post; truncation is marked in-band.
CONTEXT_TEXT_CAP = 2000
CONTEXT_TRUNCATION_MARK = " ...[context truncated]"

# Acceptance checks - data/manifest.md, measured 2026-08-19, re-verified 2026-08-21.
EXPECTED_FULL = {
    "posts": 9734,
    "comments": 113304,
    "author_ids": 8210,
    "named": 4246,
    "anonymous": 3964,
    "named_3plus_items": 2082,
}
EXPECTED_UNION_POSTS = 9773
EXPECTED_DELETED_UPSTREAM = 39


class AcceptanceError(RuntimeError):
    """A measured count disagreed with data/manifest.md. Stop, do not adapt."""


class PrivacyError(RuntimeError):
    """An emitted file carried something that must never leave data/raw/."""


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------


def iso_utc(unix_seconds):
    """Unix seconds -> ISO-8601 UTC, e.g. 2016-03-13T10:26:20Z."""
    dt = datetime.datetime.fromtimestamp(unix_seconds, datetime.timezone.utc)
    return dt.isoformat().replace("+00:00", "Z")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def git_head_sha(repo_root):
    """Read the current commit sha straight out of .git (no subprocess)."""
    git = repo_root / ".git"
    head = git / "HEAD"
    if not head.exists():
        return None
    txt = head.read_text(encoding="utf-8").strip()
    if not txt.startswith("ref: "):
        return txt
    ref = txt[5:].strip()
    loose = git / ref
    if loose.exists():
        return loose.read_text(encoding="utf-8").strip()
    packed = git / "packed-refs"
    if packed.exists():
        for line in packed.read_text(encoding="utf-8").splitlines():
            if line.startswith("#") or not line.strip():
                continue
            parts = line.split()
            if len(parts) == 2 and parts[1] == ref:
                return parts[0]
    return None


def is_anonymous(display_name):
    return bool(display_name) and str(display_name).startswith(ANON_NAME_PREFIX)


# --------------------------------------------------------------------------
# platform adapter - Facebook
# --------------------------------------------------------------------------


def load_facebook_file(path):
    """The scrapes are a JSON array with a UTF-8 BOM (data/manifest.md)."""
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def _walk_comment(comment, thread_ref, parent_ref, seen_comment_ids, out, stats,
                  all_texts):
    """Recurse the comment tree with no depth limit.

    The comment schema is uniform at every depth - every entry of ``children[]``
    carries the same keys as a top-level comment. A walk that skips ``children``
    loses 60% of the corpus (data/manifest.md).
    """
    comment_id = comment.get("commentId") or comment.get("id")
    if comment_id is None:
        stats["skipped_no_comment_id"] += 1
        return
    if comment_id in seen_comment_ids:
        # Scrape artifact: keep the first occurrence, count the rest.
        stats["deduped_comment_ids"] += 1
        return
    seen_comment_ids.add(comment_id)

    corpus_ref = "{}#{}".format(thread_ref, comment_id)
    author = comment.get("author") or {}
    author_id = author.get("id")

    # Context lookup (doc format v2): every walked item's text is resolvable as
    # reply context, attributed or not. No author identity is stored here.
    all_texts[corpus_ref] = {
        "kind": "comment",
        "created_ts": comment.get("createdAt"),
        "text": (comment.get("content") or "").strip(),
    }

    if not author_id:
        # Cannot be attributed to a user, so it cannot join identity assembly.
        stats["skipped_no_author"] += 1
    else:
        out.append(
            {
                "author_id": author_id,
                "author_name": author.get("name"),
                "corpus_ref": corpus_ref,
                "thread_ref": thread_ref,
                "kind": "comment",
                "depth": comment.get("depth"),
                "parent_ref": parent_ref,
                "created_ts": comment.get("createdAt"),
                "reactions": comment.get("reactionsCount"),
                "text": (comment.get("content") or "").strip(),
            }
        )
        stats["comments"] += 1

    for child in comment.get("children") or []:
        _walk_comment(child, thread_ref, corpus_ref, seen_comment_ids, out, stats,
                      all_texts)


def normalize_post(post, deleted_upstream, stats, all_texts):
    """One raw post + its full comment tree -> a list of normalized items."""
    post_id = post.get("post_id")
    thread_ref = "fb:{}".format(post_id)
    items = []

    author = post.get("author") or {}
    author_id = author.get("id")

    all_texts[thread_ref] = {
        "kind": "post",
        "created_ts": post.get("createdAt"),
        "text": (post.get("content") or "").strip(),
    }

    if not author_id:
        stats["skipped_no_author"] += 1
    else:
        items.append(
            {
                "author_id": author_id,
                "author_name": author.get("name"),
                "corpus_ref": thread_ref,
                "thread_ref": thread_ref,
                "kind": "post",
                # A post is the thread root, not a comment. Source `depth` starts
                # at 0 for top-level comments, so null here rather than colliding
                # with them. Photo-only posts keep text "" - they anchor the
                # thread and its timestamp.
                "depth": None,
                "parent_ref": None,
                "created_ts": post.get("createdAt"),
                "reactions": post.get("reactionsCount"),
                "text": (post.get("content") or "").strip(),
            }
        )
        stats["posts"] += 1

    seen_comment_ids = set()
    for comment in post.get("comments") or []:
        _walk_comment(comment, thread_ref, None, seen_comment_ids, items, stats,
                      all_texts)

    if deleted_upstream:
        for item in items:
            item["deleted_upstream"] = True
    return items


def facebook_adapter(raw_dir):
    """Union the two Facebook scrapes and return normalized items.

    Union by ``post_id``, preferring the full (later) scrape's copy of an
    overlapping post **wholesale**. Comment trees are never merged across files
    for the same post: mixing them would fabricate identities. The sample-only
    posts were deleted upstream between scrapes - keep them, flagged.
    """
    full_path = raw_dir / PLATFORM / FULL_FILE
    sample_path = raw_dir / PLATFORM / SAMPLE_FILE
    for path in (full_path, sample_path):
        if not path.exists():
            raise SystemExit("missing input: {}".format(path))

    stats = collections.Counter()
    all_texts = {}

    full_posts = load_facebook_file(full_path)
    full_post_ids = {p.get("post_id") for p in full_posts}
    items = []
    for post in full_posts:
        items.extend(normalize_post(post, False, stats, all_texts))
    full_only_stats = dict(stats)
    full_only_items = list(items)
    del full_posts

    sample_posts = load_facebook_file(sample_path)
    sample_only = [p for p in sample_posts if p.get("post_id") not in full_post_ids]
    for post in sample_only:
        items.extend(normalize_post(post, True, stats, all_texts))
    del sample_posts

    meta = {
        "full_path": full_path,
        "sample_path": sample_path,
        "full_post_ids": len(full_post_ids),
        "sample_only_posts": len(sample_only),
        "union_posts": len(full_post_ids) + len(sample_only),
        "full_only_stats": full_only_stats,
        "full_only_items": full_only_items,
        "union_stats": dict(stats),
    }
    return items, meta, all_texts


def context_block(ref, all_texts, subject_ref_to_n):
    """One doc-format-v2 context object, or None when the ref resolves to nothing.

    A ``{"item_n": k, "by_subject": true}`` pointer when the referenced item is
    the subject's own (its full text already sits in ``items[]``); otherwise
    kind/created_at/text - never any author identity, and no ``n``, so context
    can never be cited as a corpus ref.
    """
    if ref is None:
        return None
    n = subject_ref_to_n.get(ref)
    if n is not None:
        return {"item_n": n, "by_subject": True}
    src = all_texts.get(ref)
    if src is None:
        return None
    text = src["text"]
    if len(text) > CONTEXT_TEXT_CAP:
        text = text[:CONTEXT_TEXT_CAP] + CONTEXT_TRUNCATION_MARK
    return {
        "kind": src["kind"],
        "created_at": iso_utc(src["created_ts"]) if src["created_ts"] else None,
        "text": text,
        "by_subject": False,
    }


def attach_context(emitted_items, all_texts, stats):
    """Doc format v2: give every comment its reply context, in place.

    ``in_reply_to`` is the immediate parent - the root post for a top-level
    comment (source ``parent_ref`` is null there; the post is the parent),
    the parent comment otherwise. ``thread_root`` is added for deeper replies
    so a reply-to-a-reply still sees the post that frames the thread.
    """
    ref_to_n = {e["corpus_ref"]: e["n"] for e in emitted_items}
    for emitted in emitted_items:
        if emitted["kind"] != "comment":
            continue
        parent_ref = emitted["parent_ref"] or emitted["thread_ref"]
        reply_ctx = context_block(parent_ref, all_texts, ref_to_n)
        if reply_ctx is not None:
            emitted["in_reply_to"] = reply_ctx
            stats["context_in_reply_to"] += 1
            if reply_ctx.get("text", "").endswith(CONTEXT_TRUNCATION_MARK):
                stats["context_truncated"] += 1
        else:
            stats["context_parent_unresolved"] += 1
        root_ref = emitted["thread_ref"]
        if root_ref != parent_ref:
            root_ctx = context_block(root_ref, all_texts, ref_to_n)
            if root_ctx is not None:
                emitted["thread_root"] = root_ctx
                stats["context_thread_root"] += 1
                if root_ctx.get("text", "").endswith(CONTEXT_TRUNCATION_MARK):
                    stats["context_truncated"] += 1


# --------------------------------------------------------------------------
# identity + pseudonymization
# --------------------------------------------------------------------------


def author_summary(items):
    """author_id -> {names, threads, n_items, is_anon}."""
    summary = {}
    for item in items:
        rec = summary.get(item["author_id"])
        if rec is None:
            rec = summary[item["author_id"]] = {
                "names": [],
                "threads": set(),
                "n_items": 0,
                "is_anon": False,
            }
        rec["names"].append((item["created_ts"] or 0, item["author_name"]))
        rec["threads"].add(item["thread_ref"])
        rec["n_items"] += 1
        if is_anonymous(item["author_name"]):
            rec["is_anon"] = True
    return summary


def check_full_file_acceptance(meta):
    """Hard-fail on any disagreement with data/manifest.md."""
    summary = author_summary(meta["full_only_items"])
    anon = {a for a, r in summary.items() if r["is_anon"]}
    named = set(summary) - anon
    measured = {
        "posts": meta["full_only_stats"].get("posts", 0),
        "comments": meta["full_only_stats"].get("comments", 0),
        "author_ids": len(summary),
        "named": len(named),
        "anonymous": len(anon),
        "named_3plus_items": sum(1 for a in named if summary[a]["n_items"] >= 3),
    }
    mismatches = [
        "  {}: measured {}, manifest says {}".format(k, measured[k], EXPECTED_FULL[k])
        for k in EXPECTED_FULL
        if measured[k] != EXPECTED_FULL[k]
    ]
    if mismatches:
        raise AcceptanceError(
            "full-file counts disagree with data/manifest.md:\n"
            + "\n".join(mismatches)
            + "\nStop and reconcile the manifest before trusting this run."
        )
    return measured


def assert_anonymous_are_thread_scoped(summary):
    """Hard assertion: no anonymous author.id spans two post threads.

    Measured 0 of 3,964. If this fires the scrape's anonymity model changed and
    docs/EXTRACTION.md section 2 needs revisiting - anonymous identities would no
    longer be thread-scoped, and profiles built on that assumption would be wrong.
    """
    offenders = [
        (a, sorted(r["threads"]))
        for a, r in summary.items()
        if r["is_anon"] and len(r["threads"]) > 1
    ]
    if offenders:
        detail = "\n".join(
            "  anon id {} appears in {} threads".format(a, len(t))
            for a, t in offenders[:10]
        )
        raise AcceptanceError(
            "{} anonymous author id(s) span more than one thread:\n{}\n"
            "docs/EXTRACTION.md section 2 assumes thread-scoped anonymous "
            "identity. Stop.".format(len(offenders), detail)
        )


def load_or_create_secret(raw_dir):
    """32 random bytes at data/raw/pseudonym_secret.bin.

    Never printed, never logged, never copied out of data/raw/.
    """
    path = raw_dir / "pseudonym_secret.bin"
    if path.exists():
        secret = path.read_bytes()
        if len(secret) < 32:
            raise SystemExit("{} is too short to be the pseudonym secret".format(path))
        created = False
    else:
        secret = secrets.token_bytes(32)
        path.write_bytes(secret)
        created = True
    try:
        path.chmod(0o600)
    except OSError:
        pass  # best effort; Windows ACLs do not map onto POSIX bits
    return secret, path, created


def pseudonymize(secret, author_ids, digest_chars=16):
    """user_hash = HMAC_SHA256(secret, "facebook:" + author_id), hex, truncated.

    Truncation is asserted collision-free globally; the full digest is the
    documented fallback if that assertion ever fires.
    """
    mapping = {}
    collisions = []
    for author_id in sorted(author_ids):
        message = "{}:{}".format(PLATFORM, author_id).encode("utf-8")
        digest = hmac.new(secret, message, hashlib.sha256).hexdigest()
        user_hash = digest[:digest_chars]
        if user_hash in mapping:
            collisions.append((mapping[user_hash], author_id, user_hash))
        mapping[user_hash] = author_id
    return mapping, collisions


# --------------------------------------------------------------------------
# privacy self-checks
# --------------------------------------------------------------------------


def scan_emitted(obj, path_label, display_names, findings):
    """Recursive structural scan of one emitted JSON document.

    Keys are checked everywhere. Values are checked everywhere *except* the
    verbatim ``text`` body, which is the documented residual.
    """
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in BANNED_KEYS:
                findings.append("{}: banned key {!r}".format(path_label, key))
            if key == TEXT_KEY and isinstance(value, str):
                continue
            scan_emitted(value, path_label, display_names, findings)
    elif isinstance(obj, list):
        for value in obj:
            scan_emitted(value, path_label, display_names, findings)
    elif isinstance(obj, str):
        if "facebook.com/" in obj:
            findings.append("{}: profile/permalink URL in metadata".format(path_label))
        for name in display_names:
            if name and name in obj:
                findings.append(
                    "{}: display name leaked into metadata".format(path_label)
                )
                break


def run_privacy_checks(out_dir, raw_dir, secret_path, map_path, display_names):
    findings = []

    # 1. The secret and the reverse map live under data/raw/ and nowhere else.
    raw_resolved = raw_dir.resolve()
    for path in (secret_path, map_path):
        if raw_resolved not in path.resolve().parents:
            findings.append("{} is not under {}".format(path, raw_resolved))
    for stray in out_dir.rglob("pseudonym*"):
        findings.append("pseudonym material leaked into the build: {}".format(stray))

    # 2/3. Every file THIS step emitted: no banned keys, no permalinks, and no
    #      sampled display name in any metadata field. Scoped to step 0's own
    #      outputs - other pipeline stages write their own artifacts into
    #      data/processed/ (e.g. calibration_privacy_flags.json, whose records
    #      key on "profile" meaning which extracted profile flagged), and this
    #      scan has no authority over their key vocabulary.
    emitted = sorted((out_dir / "user_docs").glob("*.json"))
    for name in ("user_index.json", "step0_run.json"):
        path = out_dir / name
        if path.exists():
            emitted.append(path)
    for path in emitted:
        with open(path, encoding="utf-8") as fh:
            scan_emitted(json.load(fh), path.name, display_names, findings)

    if findings:
        raise PrivacyError(
            "privacy self-check failed ({} finding(s)):\n{}".format(
                len(findings), "\n".join("  " + f for f in findings[:20])
            )
        )
    return len(emitted)


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------


def build(raw_dir, out_dir, repo_root):
    print("reading {} ...".format(raw_dir / PLATFORM))
    items, meta, all_texts = facebook_adapter(raw_dir)

    print("checking full-file counts against data/manifest.md ...")
    full_measured = check_full_file_acceptance(meta)
    meta.pop("full_only_items")

    if meta["union_posts"] != EXPECTED_UNION_POSTS:
        raise AcceptanceError(
            "union has {} posts, handoff/manifest expect {}".format(
                meta["union_posts"], EXPECTED_UNION_POSTS
            )
        )
    if meta["sample_only_posts"] != EXPECTED_DELETED_UPSTREAM:
        raise AcceptanceError(
            "{} sample-only posts, handoff/manifest expect {}".format(
                meta["sample_only_posts"], EXPECTED_DELETED_UPSTREAM
            )
        )

    summary = author_summary(items)
    assert_anonymous_are_thread_scoped(summary)

    secret, secret_path, secret_created = load_or_create_secret(raw_dir)
    digest_chars = 16
    hash_to_id, collisions = pseudonymize(secret, summary, digest_chars)
    n_collisions = len(collisions)
    if collisions:
        print(
            "  !! {} truncated-hash collision(s); falling back to the full "
            "digest".format(n_collisions)
        )
        digest_chars = 64
        hash_to_id, collisions = pseudonymize(secret, summary, digest_chars)
        if collisions:
            raise RuntimeError("HMAC-SHA256 collision at full digest length")
    id_to_hash = {v: k for k, v in hash_to_id.items()}

    # Reverse map - data/raw/ only, never shipped.
    pseudonym_map = {}
    renamed_ids = 0
    for user_hash, author_id in hash_to_id.items():
        observed = summary[author_id]["names"]
        distinct = sorted({n for _, n in observed if n})
        latest = sorted(observed, key=lambda p: (p[0], str(p[1])))[-1][1]
        entry = {"author_id": author_id, "display_name": latest}
        if len(distinct) > 1:
            # Two ids in the full corpus carry two display names each (real
            # renames). Keeping both preserves the reverse map's fidelity; this
            # file is the only remaining record of them.
            entry["display_names_other"] = [n for n in distinct if n != latest]
            renamed_ids += 1
        pseudonym_map[user_hash] = entry
    map_path = raw_dir / "pseudonym_map.json"
    map_path.write_text(
        json.dumps(pseudonym_map, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Group items by user, chronologically.
    by_user = collections.defaultdict(list)
    for item in items:
        by_user[id_to_hash[item["author_id"]]].append(item)

    docs_dir = out_dir / "user_docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    for stale in docs_dir.glob("*.json"):
        stale.unlink()

    index = []
    context_stats = collections.Counter()
    for user_hash, user_items in by_user.items():
        user_items.sort(key=lambda i: (i["created_ts"] or 0, i["corpus_ref"]))
        author_id = hash_to_id[user_hash]
        scope = "thread" if summary[author_id]["is_anon"] else "durable"
        emitted_items = []
        n_posts = n_comments = total_chars = deleted_count = 0
        threads = set()
        for n, item in enumerate(user_items, 1):
            if item["kind"] == "post":
                n_posts += 1
            else:
                n_comments += 1
            total_chars += len(item["text"])
            threads.add(item["thread_ref"])
            if item.get("deleted_upstream"):
                deleted_count += 1
            emitted_items.append(
                {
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
                }
            )
        attach_context(emitted_items, all_texts, context_stats)
        doc = {
            "user_hash": user_hash,
            "platform": PLATFORM,
            "identity_scope": scope,
            "doc_format": 2,
            "deleted_upstream_items": deleted_count,
            "items": emitted_items,
        }
        (docs_dir / "{}.json".format(user_hash)).write_text(
            json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        index.append(
            {
                "user_hash": user_hash,
                "identity_scope": scope,
                "n_posts": n_posts,
                "n_comments": n_comments,
                "n_threads": len(threads),
                "first_activity": emitted_items[0]["created_at"],
                "last_activity": emitted_items[-1]["created_at"],
                "total_chars": total_chars,
            }
        )

    index.sort(key=lambda r: (-(r["n_posts"] + r["n_comments"]), r["user_hash"]))
    (out_dir / "user_index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Run record - constraint 6. No secret material.
    anon_variants = sorted(
        {n for r in summary.values() if r["is_anon"] for _, n in r["names"] if n}
    )
    anon_variant_shapes = sorted(
        {
            (
                n.rsplit(" ", 1)[0] + " <N>"
                if n.rsplit(" ", 1)[-1].isdigit()
                else n
            )
            for n in anon_variants
        }
    )
    union_anon = {a for a, r in summary.items() if r["is_anon"]}
    union_named = set(summary) - union_anon
    union_named_3plus = sum(1 for a in union_named if summary[a]["n_items"] >= 3)
    run = {
        "step": "step0_identity",
        "run_at_utc": iso_utc(
            int(datetime.datetime.now(datetime.timezone.utc).timestamp())
        ),
        "git_commit": git_head_sha(repo_root),
        "platform": PLATFORM,
        "user_hash_algorithm": (
            "HMAC-SHA256(secret, 'facebook:'+author_id), hex[:{}]".format(digest_chars)
        ),
        "inputs": [
            {
                "file": meta["full_path"].name,
                "role": "full",
                "sha256": sha256_file(meta["full_path"]),
            },
            {
                "file": meta["sample_path"].name,
                "role": "sample",
                "sha256": sha256_file(meta["sample_path"]),
            },
        ],
        "full_file_only": full_measured,
        "full_file_expected": EXPECTED_FULL,
        "union": {
            "posts": meta["union_stats"].get("posts", 0),
            "comments": meta["union_stats"].get("comments", 0),
            "post_ids": meta["union_posts"],
            "deleted_upstream_posts": meta["sample_only_posts"],
            "deleted_upstream_items": sum(1 for i in items if i.get("deleted_upstream")),
            "author_ids": len(summary),
            "named_users": len(union_named),
            "anonymous_identities": len(union_anon),
            "named_3plus_items": union_named_3plus,
            "named_2plus_threads": sum(
                1 for a in union_named if len(summary[a]["threads"]) >= 2
            ),
        },
        "union_deltas_vs_full_file": {
            "posts": meta["union_stats"].get("posts", 0) - full_measured["posts"],
            "comments": (
                meta["union_stats"].get("comments", 0) - full_measured["comments"]
            ),
            "author_ids": len(summary) - full_measured["author_ids"],
            "named": len(union_named) - full_measured["named"],
            "anonymous": len(union_anon) - full_measured["anonymous"],
            "named_3plus_items": union_named_3plus
            - full_measured["named_3plus_items"],
        },
        "anonymous_name_variants_seen": len(anon_variants),
        "anonymous_name_variant_shapes": anon_variant_shapes,
        "skipped_no_author": meta["union_stats"].get("skipped_no_author", 0),
        "skipped_no_comment_id": meta["union_stats"].get("skipped_no_comment_id", 0),
        "deduped_comment_ids": meta["union_stats"].get("deduped_comment_ids", 0),
        "author_ids_with_multiple_display_names": renamed_ids,
        "truncated_hash_collisions": n_collisions,
        "doc_format": 2,
        "context": {
            "text_cap_chars": CONTEXT_TEXT_CAP,
            "in_reply_to_attached": context_stats.get("context_in_reply_to", 0),
            "thread_root_attached": context_stats.get("context_thread_root", 0),
            "truncated": context_stats.get("context_truncated", 0),
            "parent_unresolved": context_stats.get("context_parent_unresolved", 0),
        },
        "outputs": {"user_docs": len(index), "user_index": "user_index.json"},
    }
    (out_dir / "step0_run.json").write_text(
        json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("running privacy self-checks ...")
    sample_names = [
        e["display_name"]
        for e in list(pseudonym_map.values())
        if e.get("display_name") and not is_anonymous(e["display_name"])
    ][:50]
    if len(sample_names) < 50:
        raise PrivacyError("could not sample 50 display names for the leak check")
    n_files = run_privacy_checks(out_dir, raw_dir, secret_path, map_path, sample_names)

    return run, index, n_files, secret_created


def report(run, index, n_files, secret_created, out_dir):
    u = run["union"]
    f = run["full_file_only"]
    d = run["union_deltas_vs_full_file"]
    print()
    print("=" * 70)
    print("STEP 0 COMPLETE - identity assembly + pseudonymization")
    print("=" * 70)
    print("git commit : {}".format(run["git_commit"]))
    print("user_hash  : {}".format(run["user_hash_algorithm"]))
    print(
        "secret     : {}".format(
            "created (new)" if secret_created else "loaded (existing)"
        )
    )
    print()
    print("full file alone (all six match data/manifest.md):")
    print("  posts {}   comments {}".format(f["posts"], f["comments"]))
    print(
        "  author ids {} = named {} + anonymous {}".format(
            f["author_ids"], f["named"], f["anonymous"]
        )
    )
    print("  named users with 3+ items {}".format(f["named_3plus_items"]))
    print()
    print(
        "union (full + {} deleted-upstream sample posts):".format(
            u["deleted_upstream_posts"]
        )
    )
    print(
        "  posts {} ({:+d})   comments {} ({:+d})".format(
            u["posts"], d["posts"], u["comments"], d["comments"]
        )
    )
    print(
        "  author ids {} ({:+d}) = named {} ({:+d}) + anonymous {} ({:+d})".format(
            u["author_ids"],
            d["author_ids"],
            u["named_users"],
            d["named"],
            u["anonymous_identities"],
            d["anonymous"],
        )
    )
    print(
        "  named with 3+ items {} ({:+d})   named in 2+ threads {}".format(
            u["named_3plus_items"], d["named_3plus_items"], u["named_2plus_threads"]
        )
    )
    print("  items flagged deleted_upstream {}".format(u["deleted_upstream_items"]))
    print()
    print("parsing:")
    print(
        "  anonymous name variants seen : {} ({})".format(
            run["anonymous_name_variants_seen"],
            ", ".join(run["anonymous_name_variant_shapes"]),
        )
    )
    print("  skipped, no author           : {}".format(run["skipped_no_author"]))
    print("  deduped duplicate commentIds : {}".format(run["deduped_comment_ids"]))
    print(
        "  ids with 2+ display names    : {} (renames; id-keyed linkage holds "
        "them together)".format(run["author_ids_with_multiple_display_names"])
    )
    ctx = run["context"]
    print(
        "  context (doc format v2)      : {} in_reply_to, {} thread_root, "
        "{} truncated at {} chars, {} parent(s) unresolved".format(
            ctx["in_reply_to_attached"], ctx["thread_root_attached"],
            ctx["truncated"], ctx["text_cap_chars"], ctx["parent_unresolved"]
        )
    )
    print()
    print("assertions passed:")
    print("  no anonymous author id spans two threads")
    print("  no truncated user_hash collision")
    print(
        "  {} emitted files scanned: no name/avatar/profile/url keys, no".format(
            n_files
        )
    )
    print("    facebook.com/ in metadata, no sampled display name in metadata")
    print()
    print("top 10 users by item count (hashes only):")
    for row in index[:10]:
        print(
            "  {}  {:>4} items ({:>3} posts, {:>4} comments)  {:>3} threads  "
            "{:>7} chars  {}".format(
                row["user_hash"],
                row["n_posts"] + row["n_comments"],
                row["n_posts"],
                row["n_comments"],
                row["n_threads"],
                row["total_chars"],
                row["identity_scope"],
            )
        )
    print()
    print(
        "wrote {}/user_docs/*.json ({} users), user_index.json, "
        "step0_run.json".format(out_dir, len(index))
    )
    print()
    print("RESIDUAL (documented, not fixed): free-text bodies keep in-text names")
    print("and tags. Step 0 does not scrub prose - this is why data/processed/ stays")
    print("gitignored and why the profile-extraction prompt must forbid copying")
    print("personal names into profiles.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--raw", default="data/raw", type=Path)
    parser.add_argument("--out", default="data/processed", type=Path)
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parent.parent
    raw_dir, out_dir = args.raw, args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        run, index, n_files, secret_created = build(raw_dir, out_dir, repo_root)
    except (AcceptanceError, PrivacyError) as exc:
        print("\nSTEP 0 FAILED\n{}".format(exc), file=sys.stderr)
        return 1
    report(run, index, n_files, secret_created, out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
