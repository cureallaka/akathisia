# Privacy residuals — the bystander display-name residual (2026-09-21)

**HYPOTHESIS-LANE CONTEXT, LOCAL-ONLY DATA.** Everything below was measured by
`pipeline/privacy_bystanders.py` over `data/processed/user_docs/` (the step-0 output,
8,257 docs, one per pseudonymous user). The script prints **counts only** — no name, no
text, and no `user_hash` ever appears in this file or its output (COMMON_RULES #5).

## The design fact that produces the residual

Pseudonymization happens at step 0, not at publication (`CLAUDE.md`; `docs/EXTRACTION.md`
§2; `docs/HANDOFF_STEP0.md`): `user_hash` replaces every name, id, profile URL and avatar
**of the doc's author** as the corpus is parsed. Step 0 deliberately does not scrub prose
("free-text bodies keep in-text names and tags" — the script's own privacy self-checks
record the residual). Consequence: community members *other than* the author — **bystanders
— keep their platform display names inside the author's verbatim text** (mentions, replies,
quoted thread text). The 2026-09-21 program review confirmed this directly on a sample; this
file is its measurement.

## Measured counts (2026-09-21; command: `py pipeline/privacy_bystanders.py --plan`)

| Quantity | Count |
|---|---:|
| user docs scanned | 8,257 |
| **(a)** docs containing at least one non-author (bystander) display name inside verbatim item text | **3,216** (39.0% of docs) |
| **(b)** distinct bystander display names occurring this way | **1,452** (count only; names never printed) |
| **(c)** subset of (a) where a bystander name also appears in the author's own top-level post (`kind: post`) | 53 |
| item texts carrying at least one bystander mention | 41,845 |
| rewrite plan: item texts a bystander-hashing rewrite would touch, by kind | posts 76, comments 41,769 |
| pseudonym-map entries usable for matching (display_name/username present) | 6,954 of 11,795 map records |

Matching method and honest limits (stated in the script's docstring too): candidate
capitalised word runs of length 1–3, checked case-insensitively against the known
display-name set. This **undercounts** lowercase/misspelled/partial mentions, nicknames,
and any bystander whose map record carries no display name (the 6,954/11,795 line above —
the unreadable rest are thread-scoped or nameless records). The counts are therefore a
**floor, not a ceiling**.

## Risk statement

- The bystanders never consented to community membership being attributed to them inside
  another member's document; the author's consent posture cannot cover them.
- `data/processed/` is gitignored and local-only, so today the residual governs **shipping,
  not storage**. The exposure materialises the moment any derived artifact — an aggregate,
  an Atlas page, a memo, a quote — carries text spans from these documents. The privacy
  gate checks verbatim overlap against the *raw corpus*, so a paraphrased bystander
  mention in a derived artifact would NOT mechanically block (the gate cannot tell whether
  a paraphrase is still re-identifying — CLAUDE.md says so explicitly).
- The author-hashing design is not broken: the doc's own subject is hashed everywhere the
  schema is structural. The residual is confined to prose, which is exactly why it must be
  counted and remediated *before shipping*, not before analysis.

## Remedy options (maintainer decisions; none taken here)

1. **Rewrite (bystander hashing).** Implemented behind `--apply` on
   `pipeline/privacy_bystanders.py`: replaces every bystander display-name occurrence with
   a `"[bystander:<8-hex>]"` token, writing rewritten **copies** to
   `data/processed/user_docs_bystander_rewrite/` plus a versioned run record; originals
   are never modified. **`--apply` has NEVER been executed** — working set v2 is closed by
   maintainer directive (`akagrid/AGENTS.md` rule 10) and constraint 6 requires a versioned,
   logged change before any rewrite; both guard keys must be supplied deliberately.
2. **Ship-side scrubbing:** hash bystanders at export time (every consumer of
   `data/processed/` that produces public output runs the same rewrite before the privacy
   gate). Keeps the working set frozen; moves the cost to every consumer.
3. **Extraction-side rule (already specified):** the extraction prompt must forbid copying
   personal names into structured fields (HANDOFF_STEP0.md's documented residual note) —
   the residual measured here lives in the *verbatim* layer, which no prompt can reach.
4. **Leave frozen:** the working set is closed; the residual is documented; nothing
   ships until a maintainer decision. This is the state this file records.

## Provenance

Script: `pipeline/privacy_bystanders.py` (WP-1 T10, 2026-09-21; committed with this file).
`--apply` is implemented and **has never been executed** — verified by the absence of
`data/processed/user_docs_bystander_rewrite/` and `data/processed/bystander_rewrite_log.json`
at the time of this writing.