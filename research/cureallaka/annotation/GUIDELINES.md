# Annotation guidelines — fragile fields (v1, 2026-09-21)

How a human adjudicates the four fragile fields on `data/processed/user_docs/`-derived
profiles. Nothing here has been exercised yet — see `README.md` — and **no adjudication of
any profile has been performed by the program** (WP-1 T11 deliberately does not adjudicate).

## The fragile fields

| Field | Why it is fragile | What a human must decide |
|---|---|---|
| `outcome_class` | self-report paraphrases carry sentiment, timing and attribution ambiguity; the extraction can silently invert a direction | one of the four classes — **positive / negative / neutral / indeterminate** — per intervention report |
| `causative_agent_status_at_time` | reconstructed from narrative arcs; the working set's own audit found `ongoing` inferred from story shape where the three-source rule says `not_stated` (OX_WORKING_SET.md defect 2) | one of **ongoing / tapering / stopped / unknown** — `unknown` is a real answer, never inferred from overall sentiment |
| `confounded_by_dechallenge` | improvement after dose reduction is clinically real but confounds efficacy attribution | **true / false**, with the basis the source text actually states |
| dechallenge `direction` | the strongest clean structure in the corpus (AGGREGATE GATES.md), also the layer where acute/tardive is decided | **worsened / improved / unchanged / not_stated** for each stated dechallenge event |

## Hard rules that bind the annotator (from `CLAUDE.md`, restated here because they bind)

1. **Four-class denominators, always.** Every intervention report gets positive, negative,
   neutral AND indeterminate; a row without all four is not shippable. Never report "N
   people said it worked" without how many tried it and it didn't.
2. **Acute vs. tardive is decided only by direction of symptom change on
   dechallenge/rechallenge.** If the source text does not state it, the timeline is
   `UNCLASSIFIABLE` — never inferred from the patient's sentiment about the drug.
3. **Concurrent causative-drug status is mandatory** on every intervention report
   (ongoing / tapering / stopped / unknown); tag `CONFOUNDED_BY_DECHALLENGE` where
   relevant.
4. **≥5-word verbatim rule.** When an adjudication needs to justify itself with the
   source, quote at most a ≥5-word verbatim span *inside the private annotation sheet*,
   never in anything that ships. Anything ≥5 consecutive words from the corpus is verbatim
   overlap and must never leave `data/`-derived local material without the privacy gate
   (and a maintainer decision) on it. Annotations quote *fragments* (≤4 words) or paraphrase.
5. **No adjudication scores itself.** An annotator may not adjudicate a field they
   extracted or wrote. Inter-annotator agreement needs two humans; one human's pass is
   not agreement.

## Denominators to carry into any adjudicated report

Every adjudicated cell reports its four classes over named users, counted once per user
per intervention: positive (improved), negative (worsened), neutral (no change stated),
indeterminate (unstated/unclassifiable). Subgroup floors before any signal language:
**≥500 distinct named users** for a bounded subset, **≥5,000 for a pooled/unbounded one**
(constraint 7); below floor, aggregates ship only in the explicitly-labelled
`UNDERPOWERED` lane — full four-class denominators, no ranking, no signal language.

## Procedure per profile

1. Read the profile's structured fields and the source document. Never adjudicate from the
   extraction alone.
2. For each of the four fragile fields: decide, and record **the fragment or paraphrase
   that justifies it** (≤4 words verbatim) plus confidence (high / medium / low).
3. Where the field cannot be decided, write `INSUFFICIENT` — that is a scored outcome, not
   a failure (constraint 8).
4. Two annotators per profile; disagreements go to a third (the arbiter role). Record the
   per-field agreement in the IAA report (not yet built — see README.md).