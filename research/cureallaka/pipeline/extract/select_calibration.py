#!/usr/bin/env python3
"""Calibration set selection - the stratified recipe in ``CALIBRATION.md``.

No LLM, no network. Reads ``data/processed/user_index.json`` plus (for the two
text-scanned strata) the step 0 user documents, and emits ~30 *candidates* to
``data/processed/calibration_candidates.json``.

    python pipeline/extract/select_calibration.py

This script does not choose the calibration set. It proposes candidates with the
metrics that qualified them; a human trims to ~20 and saves the result as
``data/processed/calibration_set.json`` (same shape). ``run_calibration.py``
reads only that hand-trimmed file.

Two strata are flagged rather than decided, because the selector cannot tell a
caregiver narrator from someone mentioning their son in passing, and cannot tell
a recovery arc from the word "recovered":

- **Caregiver narrators** - a caregiver phrase and akathisia vocabulary inside
  the same item, within ``PROXIMITY_CHARS`` of each other.
- **Recovery-story posters** - at least one post over ``RECOVERY_POST_CHARS``
  characters containing recovery language.

Both emit the trigger phrases (from the fixed lists below - never corpus text)
and match counts so the human has something to trim on.

Output carries no patient text: hashes, counts, character totals, timestamps and
the selector's own phrase constants only.

Determinism: every stratum sorts its eligible pool on a stated key and then picks
either the top N (rare strata, where match strength is the point) or N evenly
spaced positions across the sorted pool (volume strata, where covering the range
is the point). Same index + same docs + same constants = same candidates.
"""

import argparse
import datetime
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.step0_identity import git_head_sha  # noqa: E402

# The worked example (data/processed/profiles_calibration/<hash>.fable5-draft.json).
# Already hand-extracted; including it would let the reference contaminate the test.
WORKED_EXAMPLE = "<hash>"

# Upper bound on items for every stratum. profile_prompt.md v0.2.0 is scoped to
# single-call users (<=40 items); CALIBRATION.md deliberately waives that up to
# 150 for the high-volume stratum to probe rule fidelity under length. Nothing in
# this calibration goes past 150 - the chunk->merge pass (docs/EXTRACTION.md §8)
# is a different, later prompt.
MAX_ITEMS = 150

# --- text-scan constants (CALIBRATION.md caregiver + recovery rows) -------------

# Exactly the phrases named in docs/HANDOFF_CALIBRATION_RUNNER.md.
CAREGIVER_PHRASES = (
    "my son",
    "my daughter",
    "my husband",
    "my wife",
    "my mom",
    "my mother",
)

# Akathisia vocabulary the caregiver phrase has to sit near. Deliberately tight:
# this is a proximity gate for a human-reviewed candidate list, not a classifier.
# Misspellings are corpus-attested (see the dry-run counts in the output file).
AKATHISIA_VOCAB = (
    "akathisia",
    "akathesia",
    "acathisia",
    "akathisa",
    "akithisia",
    "restless",
    "can't sit still",
    "cant sit still",
    "pacing",
)

# Maximum character distance between a caregiver phrase and akathisia vocabulary
# inside one item for the item to count as a caregiver-context match.
PROXIMITY_CHARS = 300

# Exactly the phrases named in docs/HANDOFF_CALIBRATION_RUNNER.md.
RECOVERY_PHRASES = (
    "recovered",
    "healed",
    "back to normal",
    "windows got longer",
    "100%",
    "my recovery",
)

RECOVERY_POST_CHARS = 1500

# --- strata --------------------------------------------------------------------

# Quotas are ~1.5x the CALIBRATION.md targets: the recipe wants ~20 in the final
# set, the handoff wants ~30 candidates so the human has something to trim.
# Ordered rarest-first - a caregiver narrator that also fits "mid-volume durable"
# is worth more as a caregiver, and the volume strata have hundreds of eligibles
# to spare.
STRATUM_ORDER = (
    "caregiver_narrator",
    "recovery_story",
    "anonymous_thread_scoped",
    "high_volume_single_call",
    "comment_only",
    "mid_volume_durable",
)

QUOTAS = {
    "caregiver_narrator": 4,  # recipe target 2-3
    "recovery_story": 3,  # recipe target 1-2
    "anonymous_thread_scoped": 3,  # recipe target 2
    "high_volume_single_call": 4,  # recipe target 2-3
    "comment_only": 6,  # recipe target 3-4
    "mid_volume_durable": 12,  # recipe target 6-8
}

# mid_volume_durable is split across n_threads buckets ("mixed n_threads", and
# "include >=1 single-thread heavy commenter"). The single bucket ranks by
# comment count so the pick is a heavy commenter by construction.
THREAD_BUCKETS = ("single", "few", "several", "many")
MID_VOLUME_BUCKET_QUOTA = 3


def thread_bucket(n_threads):
    if n_threads <= 1:
        return "single"
    if n_threads <= 3:
        return "few"
    if n_threads <= 9:
        return "several"
    return "many"


def n_items(row):
    return row["n_posts"] + row["n_comments"]


def eligible(stratum, row):
    """Index-only eligibility. The two scanned strata add a text test on top."""
    scope = row["identity_scope"]
    items = n_items(row)
    if row["user_hash"] == WORKED_EXAMPLE or items > MAX_ITEMS:
        return False
    if stratum == "mid_volume_durable":
        return scope == "durable" and 10 <= items <= 40 and row["total_chars"] >= 3000
    if stratum == "comment_only":
        return scope == "durable" and row["n_posts"] == 0 and items >= 8
    if stratum == "high_volume_single_call":
        return scope == "durable" and 41 <= items <= MAX_ITEMS
    if stratum == "anonymous_thread_scoped":
        return scope == "thread" and items >= 5
    if stratum == "caregiver_narrator":
        # Scan pool: enough history to profile at all. The text test decides.
        return scope == "durable" and items >= 5 and row["total_chars"] >= 1000
    if stratum == "recovery_story":
        return scope == "durable" and row["n_posts"] >= 1
    raise KeyError(stratum)


# --- selection helpers ---------------------------------------------------------


def spread(ordered, k):
    """k evenly spaced picks across an ordered list, both ends included."""
    n = len(ordered)
    if k <= 0 or n == 0:
        return []
    if n <= k:
        return list(ordered)
    if k == 1:
        return [ordered[0]]
    return [ordered[round(i * (n - 1) / (k - 1))] for i in range(k)]


def shortlist_then_spread(ranked, k, factor=3):
    """Take the strongest `factor * k` matches, then spread them across volume.

    Ranking the text-scanned strata on match strength alone selects the biggest
    documents - a user with 120 items mentions their husband more often than one
    with 15. The shortlist keeps the signal requirement; the spread across
    n_items keeps the candidate list from being four copies of the high-volume
    stratum.
    """
    short = ranked[: max(k, factor * k)]
    short = sorted(short, key=lambda r: (n_items(r), r["user_hash"]))
    return spread(short, k)


def find_all(haystack, needle):
    out = []
    start = haystack.find(needle)
    while start != -1:
        out.append(start)
        start = haystack.find(needle, start + 1)
    return out


def scan_item(text):
    """Return (caregiver phrases matched near akathisia vocab, vocab hit or not).

    A caregiver match needs both a caregiver phrase and akathisia vocabulary in
    the same item, within PROXIMITY_CHARS of each other.
    """
    low = text.lower()
    vocab_hits = []
    for term in AKATHISIA_VOCAB:
        vocab_hits.extend((pos, term) for pos in find_all(low, term))
    if not vocab_hits:
        return (), ()
    matched = []
    for phrase in CAREGIVER_PHRASES:
        for pos in find_all(low, phrase):
            near = [t for p, t in vocab_hits if abs(p - pos) <= PROXIMITY_CHARS]
            if near:
                matched.append((phrase, near[0]))
                break
    return tuple(m[0] for m in matched), tuple(sorted({m[1] for m in matched}))


def scan_recovery(items):
    """Long posts carrying recovery language. Returns (phrases, n_posts, longest)."""
    phrases = set()
    n_matched = 0
    longest = 0
    for item in items:
        if item.get("kind") != "post":
            continue
        text = item.get("text") or ""
        if len(text) <= RECOVERY_POST_CHARS:
            continue
        low = text.lower()
        hit = [p for p in RECOVERY_PHRASES if p in low]
        if hit:
            phrases.update(hit)
            n_matched += 1
            longest = max(longest, len(text))
    return tuple(sorted(phrases)), n_matched, longest


def scan_docs(rows, docs_dir):
    """One pass over the scan-pool docs, feeding both text-scanned strata."""
    caregiver = {}
    recovery = {}
    care_pool = {r["user_hash"] for r in rows if eligible("caregiver_narrator", r)}
    rec_pool = {r["user_hash"] for r in rows if eligible("recovery_story", r)}
    vocab_counts = dict.fromkeys(AKATHISIA_VOCAB, 0)
    for user_hash in sorted(care_pool | rec_pool):
        path = docs_dir / "{}.json".format(user_hash)
        if not path.exists():
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        items = doc.get("items", [])
        if user_hash in care_pool:
            phrases = set()
            vocab = set()
            n_matched = 0
            for item in items:
                got, near = scan_item(item.get("text") or "")
                if got:
                    phrases.update(got)
                    vocab.update(near)
                    n_matched += 1
            for term in vocab:
                vocab_counts[term] += 1
            if phrases:
                caregiver[user_hash] = {
                    "caregiver_phrases": sorted(phrases),
                    "akathisia_vocab_matched": sorted(vocab),
                    "matching_items": n_matched,
                }
        if user_hash in rec_pool:
            phrases, n_matched, longest = scan_recovery(items)
            if phrases:
                recovery[user_hash] = {
                    "recovery_phrases": list(phrases),
                    "matching_posts": n_matched,
                    "longest_matching_post_chars": longest,
                }
    return caregiver, recovery, vocab_counts


def select(index, caregiver, recovery):
    """Assign candidates stratum by stratum, rarest first, no user twice."""
    taken = set()
    picks = []
    notes = []

    def take(stratum, rows, why_of):
        chosen = []
        for row in rows:
            if row["user_hash"] in taken:
                continue
            taken.add(row["user_hash"])
            chosen.append(row)
            picks.append((stratum, row, why_of(row["user_hash"])))
        return chosen

    for stratum in STRATUM_ORDER:
        pool = [r for r in index if eligible(stratum, r) and r["user_hash"] not in taken]
        quota = QUOTAS[stratum]

        if stratum == "caregiver_narrator":
            pool = [r for r in pool if r["user_hash"] in caregiver]
            pool.sort(
                key=lambda r: (
                    -caregiver[r["user_hash"]]["matching_items"],
                    -r["total_chars"],
                    r["user_hash"],
                )
            )
            take(stratum, shortlist_then_spread(pool, quota), lambda h: dict(caregiver[h]))

        elif stratum == "recovery_story":
            pool = [r for r in pool if r["user_hash"] in recovery]
            pool.sort(
                key=lambda r: (
                    -recovery[r["user_hash"]]["longest_matching_post_chars"],
                    -recovery[r["user_hash"]]["matching_posts"],
                    r["user_hash"],
                )
            )
            take(stratum, shortlist_then_spread(pool, quota), lambda h: dict(recovery[h]))

        elif stratum == "mid_volume_durable":
            for bucket in THREAD_BUCKETS:
                sub = [r for r in pool if thread_bucket(r["n_threads"]) == bucket]
                if bucket == "single":
                    # "include >=1 single-thread heavy commenter"
                    sub.sort(key=lambda r: (-r["n_comments"], r["user_hash"]))
                    chosen = sub[:MID_VOLUME_BUCKET_QUOTA]
                    rank = "top by n_comments (heavy commenter)"
                else:
                    sub.sort(key=lambda r: (-r["total_chars"], r["user_hash"]))
                    chosen = spread(sub, MID_VOLUME_BUCKET_QUOTA)
                    rank = "evenly spaced across total_chars desc"
                got = take(
                    stratum,
                    chosen,
                    lambda h, b=bucket, k=rank, n=len(sub): {
                        "n_threads_bucket": b,
                        "eligible_in_bucket": n,
                        "ranking": k,
                    },
                )
                if bucket == "single" and not got:
                    notes.append(
                        "mid_volume_durable: no single-thread candidate available "
                        "(bucket size {}); CALIBRATION.md asks for >=1 single-thread "
                        "heavy commenter - pick one by hand.".format(len(sub))
                    )

        elif stratum == "high_volume_single_call":
            pool.sort(key=lambda r: (n_items(r), r["user_hash"]))
            rank = "evenly spaced across n_items asc"
            take(
                stratum,
                spread(pool, quota),
                lambda h, k=rank, n=len(pool): {"eligible": n, "ranking": k},
            )

        else:
            pool.sort(key=lambda r: (r["total_chars"], r["user_hash"]))
            rank = "evenly spaced across total_chars asc"
            take(
                stratum,
                spread(pool, quota),
                lambda h, k=rank, n=len(pool): {"eligible": n, "ranking": k},
            )

    # Every other stratum each candidate would also have qualified for - the
    # human trimming the list should see the overlap.
    rows = []
    for stratum, row, why in picks:
        also = [
            s
            for s in STRATUM_ORDER
            if s != stratum
            and eligible(s, row)
            and (s != "caregiver_narrator" or row["user_hash"] in caregiver)
            and (s != "recovery_story" or row["user_hash"] in recovery)
        ]
        rows.append(
            {
                "user_hash": row["user_hash"],
                "stratum": stratum,
                "also_matches": also,
                "metrics": {
                    "identity_scope": row["identity_scope"],
                    "n_posts": row["n_posts"],
                    "n_comments": row["n_comments"],
                    "n_items": n_items(row),
                    "n_threads": row["n_threads"],
                    "total_chars": row["total_chars"],
                    "first_activity": row["first_activity"],
                    "last_activity": row["last_activity"],
                },
                "why": why,
            }
        )
    rows.sort(key=lambda r: (STRATUM_ORDER.index(r["stratum"]), r["user_hash"]))
    return rows, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--processed", default=str(REPO_ROOT / "data" / "processed"))
    ap.add_argument("--out", default=None, help="default: <processed>/calibration_candidates.json")
    args = ap.parse_args()

    processed = Path(args.processed)
    out_path = Path(args.out) if args.out else processed / "calibration_candidates.json"
    index_path = processed / "user_index.json"
    docs_dir = processed / "user_docs"
    for path in (index_path, docs_dir):
        if not path.exists():
            raise SystemExit("missing {} - run pipeline/step0_identity.py first".format(path))

    index = json.loads(index_path.read_text(encoding="utf-8"))
    index = [r for r in index if r["user_hash"] != WORKED_EXAMPLE]
    caregiver, recovery, vocab_counts = scan_docs(index, docs_dir)
    rows, notes = select(index, caregiver, recovery)

    strata_report = {}
    for stratum in STRATUM_ORDER:
        pool = [r for r in index if eligible(stratum, r)]
        if stratum == "caregiver_narrator":
            matched = sum(1 for r in pool if r["user_hash"] in caregiver)
        elif stratum == "recovery_story":
            matched = sum(1 for r in pool if r["user_hash"] in recovery)
        else:
            matched = len(pool)
        strata_report[stratum] = {
            "quota": QUOTAS[stratum],
            "eligible": len(pool),
            "passing_text_scan": matched,
            "selected": sum(1 for r in rows if r["stratum"] == stratum),
        }

    payload = {
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        ),
        "git_commit": git_head_sha(REPO_ROOT),
        "recipe": "pipeline/extract/CALIBRATION.md - selection recipe table",
        "excluded": {WORKED_EXAMPLE: "worked example, already hand-extracted"},
        "constants": {
            "max_items": MAX_ITEMS,
            "proximity_chars": PROXIMITY_CHARS,
            "recovery_post_chars": RECOVERY_POST_CHARS,
            "caregiver_phrases": list(CAREGIVER_PHRASES),
            "akathisia_vocab": list(AKATHISIA_VOCAB),
            "recovery_phrases": list(RECOVERY_PHRASES),
        },
        "akathisia_vocab_users_matched": vocab_counts,
        "strata": strata_report,
        "notes": notes,
        "candidates": rows,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print("candidates : {}".format(len(rows)))
    for stratum in STRATUM_ORDER:
        rep = strata_report[stratum]
        print(
            "  {:<24} {}/{} selected (eligible {}, text-scan {})".format(
                stratum, rep["selected"], rep["quota"], rep["eligible"], rep["passing_text_scan"]
            )
        )
    for note in notes:
        print("NOTE: {}".format(note))
    print("wrote      : {}".format(out_path))
    print("Human step : trim to ~20 and save as {}".format(processed / "calibration_set.json"))


if __name__ == "__main__":
    main()
