# Extraction Architecture — user-level, not post-level

How raw scrapes become structured observations. This document reconciles the original spec
(§6.1: *"Primary unit: the user-timeline… Post-level classification is an intermediate
representation only"*) with the Track A fast path in `PROJECT_PLAN.md` §7, which as first
drafted was post-level and therefore contradicted the spec it was implementing.

The one-sentence answer to whether the model is built per patient:
**per patient.** One structured profile per pseudonymous user, assembled from their entire
posting and commenting history; community-level signal exists only as an aggregation over
those profiles, with denominators. There is no model trained on the corpus at all — the
LLM is the parser, not the model (`docs/LESSONS.md` §1 records the experiment that proved
why the alternative fails).

---

## 1. Why user-level

Post-level extraction produces redundant, mixed, contradictory rows because the same
person posts dozens of times retelling their story differently. Treated per-post, that is
noise and double-counting. Treated per-user, it is the opposite:

- **Retelling is triangulation.** Five tellings with varying details are five observations
  of one underlying history. The extractor reconciles them and records residual
  contradictions in `notes` rather than averaging them away.
- **Contradiction is signal.** "Propranolol helped" (month 3) and "propranolol made me
  worse" (month 9) is a time-dependent treatment response, not an inconsistency to resolve.
- **Denominators need identity.** One prolific poster is not twenty reports. Every count in
  every downstream signal is deduplicated by `user_hash` (Statistician contract:
  "duplicate voice").

## 2. Step 0 — identity assembly and pseudonymization (no LLM)

Pure string matching and sorting. Output: one chronological document per user under
`data/processed/user_docs/` (gitignored).

1. Parse posts **and full comment trees** (`data/manifest.md`: ~70% of users are
   comment-only; 60% of comments are nested `children`, invisible to a top-level-only
   walk). **Dedupe across scrape files by `post_id`** — the sample file overlaps the full
   scrape; union them, prefer the later scrape's copy, keep deleted-upstream posts flagged.
2. Key identity on **`author.id`** for Facebook and on username for Reddit (`[deleted]`
   authors excluded from longitudinal use). Measured on both Facebook files (2026-08-19,
   corrected after the step 0 run 2026-08-21): every item carries an author id; 157
   display names in the sample alone are shared by multiple ids — name-keyed linkage
   would merge strangers — and a handful of ids (6 in the union) carry two display names
   from genuine renames, which name-keyed linkage would split into two people. Both
   failure directions argue for the id as the only key. (An earlier version of this item
   claimed no id ever has two names; the step 0 run falsified that.)
3. **Anonymous posts get thread-scoped identities.** ~1 in 5 top-level posts is by an
   anonymous author (display name "Anonymous member", bare or numbered — not
   "Anonymous participant" as earlier drafts assumed); each carries a distinct synthetic
   id per thread, stable across scrape runs (791 recur in both files), and no anonymous
   id spans two threads (0 of 3,964 in the full corpus). Hash them like any id but mark
   the profile `identity_scope: thread`: eligible for single-observation intervention
   reports and symptom extraction (many continue inside their own thread), never for
   longitudinal analyses — and counted separately in any "unique users" figure, since one
   person may appear as several anonymous identities.
4. **Pseudonymize here, at the earliest possible point:** `user_hash = HMAC(secret, platform:author_id)`.
   The salt/secret and any reverse mapping live in `data/raw/` (gitignored). Downstream of
   step 0, nothing carries names, profile URLs, or avatars. This is a hard requirement,
   not hygiene — the fine-tuning experiment demonstrated this corpus can attach novel
   generated text to real named people from a vulnerable population (`docs/LESSONS.md` §1).
5. Preserve, per text unit: `corpus_ref` (platform + post/comment id), timestamp, thread
   position (top-level / comment / reply-to-X), reaction counts.
   **Doc format v2 (2026-08-22, run-4 human-review finding):** each item also
   carries `n`, a stable 1-based index the extraction model cites in place of
   transcribing long refs (the runner resolves `n` → `corpus_ref` post-parse),
   and each comment carries `in_reply_to` (its immediate parent — the root post
   for a top-level comment) and, for deeper replies, `thread_root`: text-only
   context blocks (capped, no author identity, no `n`, resolved against all
   walked items including unattributed ones). Rationale: a reply's meaning
   lives in what it answers, and ~two-thirds of users are comment-only; the
   prompt's context-discipline section makes context interpretation-only —
   never extractable, never citable. Reddit parse: `pipeline/step0_reddit.py`,
   same invariants, outputs under `data/processed/reddit/`.
6. Measured yield (`data/manifest.md`, 2026-08-19): the full corpus holds **4,246 named
   users** — 2,082 with 3+ items, 1,842 active in 2+ threads — plus 3,964 thread-scoped
   anonymous identities. The earlier "~200–800 multi-post users" guess was low ~3×
   because it ignored comment activity.

**The known hard part was identity linkage quality, and it has now been measured** (item
2): id-keyed grouping is clean in-sample. The residual risks are one person across two
platforms (not attempted; platforms stay separate populations) and one person behind
several anonymous identities (structurally unresolvable; handled by `identity_scope`).

## 3. Step 1 — profile construction (LLM as extractor)

One API call per user (chunked when needed, §8): the user's full chronological document,
plus a prompt requiring: extract only what is explicitly stated; every `not_stated` must
actually be unstated in the text, never inferred from tone or sentiment; reconcile
retellings; flag interpolation in `confidence`; return partial profiles rather than
guessing. The constraints from CLAUDE.md 2/3/4 are enforced in this prompt — it is doing
the epistemic work the annotation pipeline would otherwise do (`PROJECT_PLAN.md` §10).

## 4. Profile schema (v0.4)

The Aug-18 draft schema, extended with the fields the spec makes mandatory (causative-drug
status, dechallenge direction, denominator-ready outcome classes, caregiver attribution).
Amended to v0.2 on 2026-08-21 (owner-approved) after the first smoke test:
`exposure_reports` added for drugs taken against other conditions but carrying stated
akathisia-response data, and `corpus_refs` added to `causative_agents`, `key_symptoms`
and `predisposition_mentions`, which previously violated this section's own
every-element-carries-refs rule. Amended to v0.3 on 2026-08-22 after the first
calibration run: `dechallenge_events.agent` split into `name_raw`/`name_normalized`
like every other entry type — the bare `agent` field left normalization to model
whim (one model emitted `fluoxetine`, the other `Prozac`; obfuscated raws like
`am1triptyline` survived unnormalized), which made cross-model matching and any
future aggregation over dechallenge events impossible. Amended to v0.4 on 2026-08-22
after calibration run 2: `outcome_class` gains `not_stated` (a tried intervention
whose effect the author never states — previously one model fabricated
`partially_improved` from continued use while the other dumped silence into
`unclear_mixed`; at aggregation, `not_stated` pools with `unclear_mixed` into the
indeterminate class of constraint 2's four counts, but extraction distinguishes
silence from conflict), and `dechallenge_events.type` gains `reinstatement` —
rechallenge is half of constraint 3's acute/tardive discriminator and the schema
could not represent restarting a causative drug:

```json
{
  "user_hash": "a3f9…",
  "platform": "facebook",
  "identity_scope": "durable | thread",
  "reporter_type": "self | caregiver | mixed",
  "causative_agents": [
    {"name_raw": "clonazepam", "name_normalized": "clonazepam", "exposure": "4yr",
     "status_current": "ongoing | tapering | stopped | unknown",
     "cessation_method": "cold_turkey | taper | not_stated", "corpus_refs": ["fb:1234"]}
  ],
  "polydrug_cascade": false,
  "onset_to_first_post": "~6 months | not_stated",
  "timeline": [
    {"month": 6, "severity": 9, "state": "wave", "duration": "not_stated",
     "symptoms": ["burning", "insomnia", "terror"], "preceded_by": "not_stated",
     "corpus_refs": ["fb:1234"]},
    {"month": 14, "severity": 5, "state": "window", "duration": "3 days",
     "preceded_by": "not_stated", "broke_it": "dental anesthetic (attributed)",
     "corpus_refs": ["fb:2345"]}
  ],
  "dechallenge_events": [
    {"name_raw": "clonazep@m", "name_normalized": "clonazepam",
     "type": "stop | taper | dose_reduction | switch | reinstatement",
     "direction": "improved | worsened | unchanged | mixed | not_stated",
     "corpus_refs": ["fb:1234"]}
  ],
  "interventions_tried": [
    {"name_raw": "pr@pranolol", "name_normalized": "propranolol", "dose": "not_stated",
     "outcome_class": "resolved | significantly_improved | partially_improved | no_effect | worsened | intolerable_side_effect | unclear_mixed | not_stated",
     "causative_agent_status_at_time": "ongoing | tapering | stopped | not_stated",
     "confounded_by_dechallenge": true,
     "conditional_note": null, "corpus_refs": ["fb:3456"]}
  ],
  "exposure_reports": [
    {"name_raw": "paclitaxel", "name_normalized": "paclitaxel",
     "indication": "chemotherapy for breast cancer",
     "akathisia_response": "improved | worsened | tolerated | unclear | not_stated",
     "note": null, "corpus_refs": ["fb:4567"]}
  ],
  "key_symptoms": [
    {"symptom": "internal burning", "corpus_refs": ["fb:1234"]},
    {"symptom": "adrenaline surges", "corpus_refs": ["fb:2345"]}
  ],
  "predisposition_mentions": [
    {"mention": "hypermobility", "corpus_refs": ["fb:1234"]},
    {"mention": "low ferritin", "corpus_refs": ["fb:2345"]}
  ],
  "confidence": 0.7,
  "notes": "Cessation dates differ between posts 3 and 7; consistent within ±2 months."
}
```

Field notes:

- **`corpus_refs` on every extracted element.** These become the `corpus_ref` grounding on
  graph edges — a profile field with no ref cannot support anything.
- **`timeline[].state` (window/wave) is structured, not prose.** Windows and waves are
  discussed in thousands of posts and zero publications; `state`, `duration`,
  `preceded_by`, `broke_it` are the fields trajectory clustering and wave-trigger analysis
  need (ranked projects 2–3, `PROJECT_PLAN.md` §12).
- **`causative_agents` is a list, and `polydrug_cascade` is explicit.** Severe cases are
  frequently multi-insult (benzo withdrawal + SSRI + fluoroquinolone + …); a single
  causative-agent field cannot represent them, and single-agent causality grading
  (WHO-UMC/Naranjo) does not apply cleanly — flag rather than force.
- **`exposure_reports` (v0.2) captures drug exposures that are neither causes nor
  treatments:** taken for an unrelated condition (antibiotics, chemotherapy,
  anesthesia), with an explicitly stated akathisia response or tolerability statement.
  This is the predisposition/sensitivity layer's raw material — tolerated-antibiotic
  reports and premedication decisions are discussed constantly in the corpus and
  previously had no schema home. `akathisia_response: "tolerated"` asserts only that
  the subject reported tolerating the exposure, not that nothing changed. Actually
  taken + explicitly stated response are both required; feared or planned exposures
  don't qualify.
- **`reporter_type` keeps caregiver reports** (~15–20% of posts) instead of discarding
  them, with attribution logic separated: observed-by-other is a different observation
  class than self-reported, never pooled in the same denominator.
- **`dechallenge_events.direction` is the acute/tardive discriminator** (CLAUDE.md 3).
  The phenotype classifier consumes these anchors; the profile never records a phenotype
  label itself — that stays rule-derived and auditable downstream.
- **`identity_scope: thread` marks anonymous-author profiles** (§2 item 3): they carry
  single-observation weight, are excluded from longitudinal analyses, and are counted
  separately from unique persons in every denominator.

**Schema v0.5 (2026-08-25, prompt v0.6.0 unlock):** `causative_agents`
entries gain three temporal anchors for the phenotype classifier's label
rules — `onset_context`, `onset_latency_class`, `course_after_stopping` —
explicit-statement-only enums with `not_stated` defaults (rules in the
prompt's "Temporal anchors" section; rationale in
`phenotype_classifier/README.md`).

**Schema v0.6 (DRAFT, 2026-09-30, prompt v0.7.0 unlock; ruling 7.4; plan
`pipeline/extract/V0.7-PLAN.md`).** All additive; no existing field or enum
value changes meaning. `causative_agents` entries gain
`exposure_before_onset_class` (`under_1_month | 1_to_6_months |
6_months_to_2_years | 2_years_or_more | not_stated`), `onset_within_2_weeks`
and `resolved_within_2_weeks` (`yes | no | not_stated`; each filled only under
the 4-week bucket it splits), `single_dose` (bool) and `anchor_source`
(`explicit_statement | derived_from_stated_dates | not_stated`).
`interventions_tried` entries gain `order_rank` (int ≥ 1 in one author-stated
sequence, else null), `start_month` (the timeline's month scale, else null) and
`symptom_effects` (`[{symptom, direction}]` over a closed seven-value
vocabulary). `dechallenge_events.type` gains `dose_increase`. Not in the
working set until the plan's gate passes and the maintainer caps the
re-extraction; downstream enums (`pipeline/atlas/features.py`, the oracle's
`schema.py`, the classifier) take the new values only with that run.

## 5. The claim ledger — post-level rows as index and QA surface, never as evidence

Chunked extraction already emits post/comment-level rows before the merge pass folds them
into profiles (§8). Keep that pile as a named artifact — `data/processed/claims/`
(gitignored), one row per intervention/symptom/exposure mention with `user_hash`,
`corpus_ref`, `thread_ref`, `name_raw`/`name_normalized` and the local cue span — because
it has exactly four legitimate jobs:

1. **Corpus index.** Existence queries — "has anyone ever mentioned cyproheptadine?"
   (the Lab's corpus cross-checks, `docs/BACKLOG.md` §1) — answered in seconds, returning
   `corpus_ref`s to read in user context rather than a verdict.
2. **NER/normalization development.** The deobfuscation map, dictionary coverage, and the
   Gate 1 annotation benchmark are reviewed claim-by-claim, not user-by-user.
3. **Safety-signal existence and FAERS cross-reference** (ranked target 7,
   `PROJECT_PLAN.md` §12). Spontaneous-report pharmacovigilance is report-shaped; the
   ledger answers "does the corpus contain independent narratives naming drug X as a
   cause?" — but any *count* leaving the ledger still deduplicates by `user_hash`.
4. **Subset selection.** Thread-level keyword density for the Track A bounded subset (§6)
   is computed over ledger rows.

Two prohibitions, both now measured on the sample (`data/manifest.md`, 2026-08-19):

- **Never aggregate the ledger into effectiveness counts.** Post-level counting inflates
  mention counts 1.2–2.6× per intervention (benzodiazepines: 760 mentions from 295 users
  in the sample; the top 5% of mentioning users contribute a third of all mentions).
  Denominators come from profiles only.
- **Never put timeline covariates on a ledger row.** 38–55% of mentioning users are
  comment-only — the thread around their claim is someone else's story, so a post-level
  row would inherit the *wrong* causative-agent context — and dozens of users per major
  intervention state both improvement and worsening in different posts, which only a
  time-ordered profile can resolve (spec §6.1). Ledger rows therefore carry no
  acute/tardive field and no causative-status field; those exist only at profile level.

The ledger is a byproduct worth keeping, not a second evidence product. Community-level
numbers are aggregations over profiles, never over ledger rows — exactly the standing the
spec gave post-level output.

## 6. Subset selection — the discourse taxonomy

Most posts contain no extractable treatment data. Empirical post types, roughly by volume:
"is X safe?" hypervigilance; monosyllabic crisis posts; **medication-history dumps**;
venting/doctor-adversarial; **recovery/hope posts** (rare, highest engagement, richest
temporal trajectories); **veteran advice**; procedure posts (dental/contrast/anesthesia);
caregiver posts; hormonal-trigger posts; supplement speculation; self-care collapse;
community meta-discourse; advocacy.

Track A's bounded subset = medication-history dumps + recovery/hope + veteran advice
threads (selected at thread level, comments included). The hypervigilance and procedure
categories are low treatment-signal but are the raw material for the
predisposition/sensitivity layer — second pass, not discarded. Crisis and collapse posts
carry no extraction value and inform only the product's crisis-UX design.

## 7. Pre-NER text handling

- **Deobfuscation before normalization.** The community leetspeaks around platform
  filters: `m3ds`, `p1ll`, `m1rt`, `e$c1t`, `pr@pran@lol`, `ben*zo`, `b*ta blockers`.
  None of that matches RxNorm. Maintain a deobfuscation map + fuzzy match, keep `name_raw`
  verbatim alongside `name_normalized`.
- **Normalization dictionary priorities** the spec underweights: anti-emetics as a
  top-tier causation category (prochlorperazine/Compazine, metoclopramide/Reglan,
  droperidol — ER one-dose injury narratives are common, plausibly rivaling SSRIs in this
  corpus); iron/ferritin vocabulary (a major community explanatory axis); community terms
  as first-class entities (windows/waves, kindling, polydrugged, "mental akathisia" vs
  "physical akathisia").
- **Do not strip emoji/non-ASCII** in cleaning — they carry meaning in this corpus, and
  the previous pipeline's `clean_text` destroyed them (`docs/LESSONS.md` §1).

## 8. Prolific users and context limits

Median users fit one call (~5–15 posts). For 40+ post users: chunk chronologically,
extract per chunk (post-level intermediate), merge in a second pass that reconciles
across chunks. Merge conflicts land in `notes`, not silently resolved.

## 9. From profiles to signals

Aggregation reads `data/processed/user_profiles/*.json` and emits, per normalized
intervention: positive / negative / neutral / indeterminate / denominator (all four
counts, always — CLAUDE.md 2), deduplicated by `user_hash`, with
`confounded_by_dechallenge` and causative-status breakdowns carried through. These rows
become `graph/observations/` nodes with `source_class: CORPUS`, `corpus_counts`, and
`corpus_ref` grounding — the substrate Gates 2/3 run against.

## 10. Partial profiles and qualification flags

A profile with rich symptoms but no timeline still serves symptom clustering; one with
timeline but no interventions still serves trajectory work. Each profile carries derived
booleans — `qualifies_symptom_clustering`, `qualifies_trajectory`,
`qualifies_intervention_ranking` — rather than a keep/discard decision. Low `confidence`
routes to manual review, not deletion.

## 11. Cost and models

Step 0 is free (local parsing). Step 1 at sample scale: ~500–800 users × a few thousand
tokens ≈ **$10–30** with a cheap model via Batch API; full corpus remains O($100).
Extraction is mechanical — cheap model, locked prompt (versioned; CLAUDE.md 6), frontier
model only for spot-checks and the hand-checked calibration set (~20 users) before any
batch run.

## 12. Where the effort will actually go

Published multi-agent extraction work puts ~46% of failures in data transformation and
~21% in code errors, not in method selection. Budget debugging time for step 0 linkage
and step 1 schema fidelity, not for the aggregation or the graph.
