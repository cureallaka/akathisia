# Data manifest

What sits in `data/raw/` (gitignored, local-only), what shape it is in, and the corpus
statistics that pipeline design decisions depend on. Aggregate numbers only — no patient
content belongs in this file, ever.

## Inventory

| File | Size | Format | Contents |
|---|---|---|---|
| `data/raw/facebook/posts.1785210626.json` | ~160 MB | JSON array, **UTF-8 with BOM** | Full a Facebook support group scrape: 9,734 posts, 113,304 comments (all depths), Mar 2016 – Jul 2026 |
| `data/raw/facebook/posts.1765266867.json` | ~17 MB | JSON array, **UTF-8 with BOM** | 1,005-post sample of the same group, scraped Dec 2025; 966 of its post ids recur in the full file |
| `data/raw/reddit/Akathisia_submissions` | ~14 MB | NDJSON (one object/line) | r/Akathisia submissions (Pushshift-style schema) |
| `data/raw/reddit/Akathisia_comments` | ~77 MB | NDJSON (one object/line) | r/Akathisia comments |

**Parsing gotchas, verified against the actual files:**

- The Facebook JSON files start with a UTF-8 BOM. `json.load()` on a default-`utf-8` handle
  raises `JSONDecodeError`; open with `encoding="utf-8-sig"`.
- The Reddit files have no extension but are newline-delimited JSON, one record per line.
- Reddit deleted accounts appear as author `[deleted]` — excluded from any user-level linkage.
- `comments[].children` nests replies one level deeper: the sample has 4,899 top-level
  comments but 12,374 total. A walk that skips `children` loses 60% of comments — and the
  reply-thread dialogue is where outcome data concentrates.
- The two Facebook files overlap. Union by `post_id`, preferring the later scrape's copy of
  a post (fuller comment trees). 39 sample posts are absent from the later scrape — deleted
  upstream between scrapes; keep them, flagged as such.
- Anonymous authors carry a distinct synthetic `author.id` **per thread** — 0 of 3,964
  anonymous ids in the full corpus appear in two threads. They are thread-scoped
  identities; see `docs/EXTRACTION.md` §2. The display name is `Anonymous member`, either
  bare or numbered (`Anonymous member 550`): 824 distinct variant strings in the union.
  Earlier drafts of this file and of `docs/HANDOFF_STEP0.md` said "Anonymous participant";
  that string does not occur in either scrape.

## Facebook schema (per post)

`post_id`, `content`, `url`, `reactionsCount`, `shareCount`, `commentCount`,
`author {id, name, avatar, profile}`, `createdAt` (unix), `feedbackId`, `storyId`,
`comments []` — each comment carrying its own `author`, `content`, `createdAt`,
`reactionsCount`, `depth`, `children []` (nested replies), `parentFeedbackId`.

Two fields matter structurally:

- **`author.id`** is the stable identity key for user-level assembly (`docs/EXTRACTION.md`
  step 0). Display names vary and change; the numeric id does not.
- **`comments[].children`** — reply threads carry structured back-and-forth
  ("did that dose help?" → "yes, within 3 days") that single posts do not. Comment
  processing is not optional; see the statistics below for why.

## Reddit schema (per submission)

Pushshift-style: `id`, `author`, `title`, `selftext`, `created_utc`, `score`, `ups`,
`num_comments`, `permalink`, `subreddit`, plus moderation/media fields. Comments carry
`body`, `author`, `link_id`, `parent_id`, `created_utc`, `score`. Reddit usernames are
platform-global, so cross-thread user timelines are stronger here than on Facebook.

## Corpus statistics (measured 2026-08-19; walks include full comment trees)

An earlier version of this table counted only top-level comments; those figures (4,899
comments, 1,726 users, ~70% comment-only) missed the 60% of comments that live in nested
`children` and undercounted users accordingly.

| Statistic | 1,005-post sample | Full Facebook file | Union (step 0 output) |
|---|---|---|---|
| Posts / comments (all depths) | 1,005 / 12,374 | 9,734 / 113,304 | 9,773 / 113,615 |
| Date range | May 2016 – Dec 2025 | Mar 2016 – Jul 2026 | Mar 2016 – Jul 2026 |
| Unique author ids | 1,948 | 8,210 | 8,257 |
| — named (cross-thread linkable) | 1,115 | 4,246 | 4,260 |
| — anonymous (thread-scoped) | 833 | 3,964 | 3,997 |
| Anonymous share of top-level posts | 21% | 18% | 18% |
| Named users, comment-only | 814 (73%) | 2,838 (67%) | 2,844 (67%) |
| Named users with 3+ items (posts or comments) | 608 | 2,082 | 2,086 |
| Named users active in 2+ / 3+ threads | 557 / 411 | 1,842 / 1,512 | 1,844 / 1,513 |
| Users with 3+ top-level posts | 71 | 469 | 472 |
| Posts >200 chars | 595 | — | — |
| Posts with 3+ treatment keywords (naive scan) | ~5% | — | — |

The **union column is the step 0 output** — `pipeline/step0_identity.py`, the corpus as
`data/processed/user_docs/` actually contains it: the full scrape plus the 39 posts that
were deleted upstream between scrapes, whose comment trees add 311 comments, 14 named
users and 33 anonymous identities. All six full-file figures are asserted by that script
and hard-fail the run on mismatch; the union column uses identical conventions.

Identity linkage, measured on both files: every item carries an `author.id`, and 157
display names in the sample alone are shared by multiple ids — key on the id, never the
name. Two ids in the full scrape (6 in the union) carry two display names each: genuine
renames, which is the case *for* id-keyed linkage, since the id holds one person together
across a rename where the name would split them. An earlier version of this note claimed
no id has two display names; that was wrong.

Anonymous synthetic ids are **stable across scrapes**, not regenerated per run: 791 of
them recur in both files. They remain strictly thread-scoped (0 of 3,964 span two threads,
and 0 of the 33 in the deleted-upstream posts collide with the full scrape), so the union
is safe — but the union rule still takes an overlapping post's comment tree wholesale from
one file rather than merging trees, since a merge would double-count items either way.
## Reddit corpus statistics (measured 2026-08-22, `pipeline/step0_reddit.py`)

First parse of the r/Akathisia Pushshift files; figures asserted by the step 0
run record (`data/processed/reddit/step0_reddit_run.json`).

| Statistic | Value |
|---|---|
| Submissions / comments | 3,917 / 40,341 |
| Users (usernames, `[deleted]` + AutoModerator excluded) | 3,538 |
| Comment-only users | 1,955 (55%) |
| Users with 3+ items | 1,885 |
| Users active in 2+ threads | 1,803 |
| Items by excluded authors (kept as reply context only) | 1,292 |
| Submissions with `[removed]`/`[deleted]` selftext | 279 |
| Comments whose submission is absent from the dump | 6 |

Notes, verified against the files: occasional records carry non-string
`link_id`/`parent_id` values (coerced); Pushshift carries no comment depth —
it is computed from the parent chain; usernames are platform-global, so all
Reddit identities are `identity_scope: durable` and cross-thread timelines are
structurally stronger than on Facebook (51% of users span 2+ threads vs 43%).

Design consequences:

1. **Comment trees are the corpus.** Comments outnumber posts 12:1 and ~70% of users never
   write a top-level post. Extraction scope is posts + full nested trees, and any statistic
   computed from top-level comments alone is wrong by an integer factor.
2. **The longitudinal pool is real, but named-only.** 1,842 named users are active in 2+
   threads of the full corpus — that is the population user-timeline assembly serves. The
   3,964 anonymous identities are thread-scoped by construction and can never join it.
3. **~5% keyword-dense posts** is the bounded high-signal subset Track A starts with —
   but selected at the *thread* level (post + its comments), not the post level.

## Intervention mention counts (naive keyword scan, full Facebook corpus)

Sizing input for the constraint 7 decision (CLAUDE.md) — **a mention is not an evaluable
report** ("doctor won't prescribe it" counts below and must not count there); expect well
under half to convert to outcome-stated reports. Users deduplicated by `author.id`.

| Family | Mentions | Named users | Anon ids |
|---|---|---|---|
| Benzodiazepines | 7,852 | 1,029 | 281 |
| Gabapentinoids | 1,564 | 344 | 83 |
| Propranolol / beta-blockers | 1,493 | 424 | 57 |
| Mirtazapine | 1,056 | 265 | 43 |
| Magnesium | 687 | 282 | 35 |
| Diphenhydramine | 421 | 187 | 16 |
| Vitamin B6 | 378 | 151 | 19 |
| Clonidine | 303 | 104 | 14 |
| Anticholinergics (benztropine class) | 236 | 108 | 5 |
| Acetaminophen | 227 | 129 | 11 |
| Cyproheptadine | 88 | 34 | 6 |

Only benzodiazepines clears 500 distinct named users at raw mention level. An earlier
9.7×-post-ratio extrapolation from the sample overestimated these counts roughly 2×:
users recur across the corpus, so distinct-user counts scale sublinearly with post count.

Post-level counting inflates: on the sample, mentions-per-user runs 1.2–2.6× by family,
the top 5% of mentioning users contribute up to a third of all mentions, and 38–55% of
mentioning users are comment-only. This is why aggregation happens over user profiles,
never over post-level rows (`docs/EXTRACTION.md` §5).

## Provenance and sensitivity

Scraped from a semi-closed Facebook support group and public subreddits. Treat all of it
as sensitive regardless of platform visibility (CLAUDE.md, Data handling). Raw files
contain real names, profile URLs, and avatars; nothing derived from them leaves
`data/raw/` without the pseudonymization step in `docs/EXTRACTION.md` §2.

**Pseudonym secret backup (2026-08-21).** `data/raw/pseudonym_secret.bin` is the one
file that cannot be regenerated: lose it and every existing `user_hash` becomes
unreproducible (the reverse map *can* be regenerated from secret + raw files, so only
the secret needs a copy). A byte-identical backup lives outside the repo at
a private location, protecting against repo-level
accidents (`git clean -xdf`, re-clone, folder deletion). It does **not** protect against
disk failure — an off-machine copy of the 32-byte secret (password manager) and of
`data/raw/` itself is still on the owner. The secret alone reveals nothing without the
raw files.
