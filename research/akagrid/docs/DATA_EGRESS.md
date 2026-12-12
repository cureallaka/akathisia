# Data-egress policy — what may leave this machine, in what form, to where

Non-negotiable for every akagrid job. This wing exists to send work to remote
compute; the entire risk of the wing is concentrated in *what gets uploaded*
and *where*. Three lanes, and a destination rule. Exceptions need the maintainer's
explicit sign-off recorded in a run record.

## Lane O — open data (unrestricted)

PubMed/PMC text, MeSH, DrugBank-class public resources, open-weight model
artifacts, akapath's and akasynth's records (model-generated hypothesis
prose, no patient provenance). May be downloaded, uploaded, processed
anywhere. Literature jobs live entirely in this lane and are preferred
whenever the question allows it. `jobs/lit_index/` is Lane O end to end.

## Lane P — pseudonymized corpus (controlled)

`cureallaka/data/processed/user_docs/` (Facebook, 8,257) and
`data/processed/reddit/user_docs/` (Reddit, 3,538): the step-0 output, doc
format v2, pseudonymized at parse time (`user_hash` = HMAC of the platform
id; names, ids, profile URLs and avatars removed; the reverse map stays in
`data/raw/`). This is the same text cureallaka's runner sends to its
extraction destinations today.

Rules for leaving the machine:

1. **Only as packs produced by `tools/pack_profiles.py`.** Sharded
   `.jsonl.gz`, each row the step-0 file byte for byte with its sha256, plus
   a manifest. No ad-hoc copies, no zip-and-hope. `--verify` re-hashes a
   pack; `lib/pack.read_pack` is the only reader.
2. **The structural scan must be clean, and it has no override.** It blocks
   on anything that means pseudonymization regressed: an identity field
   (`author`, `name`, `avatar`, `profile`, `username`, … — the raw-schema
   keys `gate_privacy.py` lists) anywhere in the structure; a key outside the
   measured doc-format-v2 allowlist; a malformed `user_hash`; a filename that
   is not `<user_hash>.json`; any source path under `raw/`. Measured
   2026-09-18 over all 11,795 docs: clean.
3. **Content-level contact details are counted, not blocked.** Patients
   paste links, emails and phone numbers into their own posts. Measured
   2026-09-18: 18 profile-shaped Facebook URLs in 9 docs, 1 Reddit user URL,
   88 Reddit-handle mentions in 47 docs, 99 email addresses in 66 docs, 25 US
   phone numbers in 16 docs, 13,012 URLs of any kind in 2,156 docs. These
   are properties of the corpus, present in the text the pipeline already
   sends; the extraction prompt's privacy section governs what comes back
   out, and the runner's pre-scans check that it did. The packer records the
   counts in the manifest so the run record carries them. (The first draft
   of this scanner blocked on every URL and offered an `--allow-residue`
   flag to get past it — a check that always fires and is always overridden
   protects nothing. Retired.)
4. **Nothing from Lane P ships publicly from this wing.** Ever. Outputs
   return to cureallaka and face its gates (`evaluation/gates/gate_privacy.py`)
   there.

## Lane R — raw corpus (never leaves)

`cureallaka/data/raw/**` — the Facebook and Reddit scrapes,
`pseudonym_secret.bin`, and the pseudonym maps (`pseudonym_map*.json`). No
job, no platform, no convenience ever uploads these. The packer refuses any
source path containing `raw/`. Local code may *read* the pseudonym maps for
the privacy pre-scan (the benchmark's `--score` step does, exactly as the
runner does) and never writes them anywhere. If a question seems to require
raw data remotely, derive a Lane-P artifact locally first, or the answer is
no.

## Destinations — where Lane-P text is allowed to go

cureallaka's runner scopes destinations explicitly (`run_calibration.py`
docstring and `--openrouter-platforms`). The lineage:

| destination | authorized | scope |
|---|---|---|
| Anthropic Messages API | default since the pipeline's start | both platforms |
| OpenRouter (third-party model providers) | maintainer, 2026-08-22 | Reddit only |
| OpenRouter | maintainer, 2026-08-23, after multi-agent review (group stated public) | Facebook added; the runner's default stays Reddit so Facebook is a deliberate flag |
| Our own container on Modal (open-weight model served by vLLM) | **DECLINED by maintainer, 2026-09-19** — the extraction benchmark was stopped before any Lane-P text left the machine; all LLM-shaped work rides OpenRouter, and no new model destination is proposed | withdrawn |

Closed 2026-09-19: the extraction benchmark was stopped by maintainer directive
before any Lane-P text left the machine, and with it the destination question.
No Lane-P text goes to any model, self-hosted or API; `jobs/extraction_scale/`
is a stopped record. Job 2 (literature) never needed this destination. The
paragraphs above are kept because they remain the honest analysis of why a
self-hosted container would have been narrower exposure than a model API —
and why it would still have been exposure.

## Output side

What comes *back* is checked the way cureallaka checks its own outputs:
`privacy_prescan` (display names from the pseudonym map that survived into a
profile) and `verbatim_overlap` (5-gram lifts from source) run over every
benchmark profile in `--score`; the memo reports the counts, never the
strings. `record.json`, `scores.json` and `memo.md` are content-free by
construction and are the only run files git tracks (`runs/README.md`).

## Why this ordering is safe by construction

- Pseudonymization already happened at step 0 (`docs/EXTRACTION.md` §2);
  packs are downstream of that, not a substitute for it.
- The structural scan is an independent check on the *pack* that would catch
  a parsing regression letting identity fields back into docs — and it
  cannot be waved through.
- The one file that could deanonymize everything (the pseudonym secret) and
  the maps are Lane R with their own backup discipline (`data/manifest.md`).
- Every destination is named, dated and owner-authorized, in the runner and
  in this table, and a new one is a decision, not a side effect of a script.
