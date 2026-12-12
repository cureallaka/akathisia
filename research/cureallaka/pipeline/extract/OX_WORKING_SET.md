# The Ox working set — status, known defects, loader contract

Maintainer decision 2026-08-25 (after multi-agent review; adjudication recorded in
the session log): the full-corpus Ox Alpha extractions — **Facebook 8,257 +
Reddit 3,538 profiles, both prompt v0.5.0, doc format v2** — are the project's
**working dataset**. Analysis, aggregation, and signal discovery proceed on
them now. No full Sonnet re-extraction sits on the critical path.

## The rule that makes this safe

**Everything computed from this dataset is HYPOTHESIS-LANE**: internal, never
in a public build, never a graph edge, never "official evidence." Promotion
works per signal, not per corpus: when a specific signal is ready to ship,
re-extract **only that signal's users** with the pinned verification model —
**`claude-opus-5` as of the 2026-08-25 maintainer adjudication** (locked prompt
v0.5.4, logged run; this generation rejects temperature, so the pinned id +
prompt sha is the reproducibility anchor) and promote from that
re-extraction (~$50–100 per major signal at Opus 5 rates — the maintainer accepted
the ~$20–40 premium over the retired Sonnet arm for its measured rule
fidelity). Constraint 6 then holds
for every reported signal, and the unversionable model never becomes the
system of record. Targeted verification MUST re-check `outcome_class`,
`causative_agent_status_at_time`, `confounded_by_dechallenge`, and
dechallenge `direction` — see the agreement numbers below for why.

## Cross-model agreement (Sonnet 4.6 vs Ox, same docs, same prompt v0.5.0)

| | Reddit (10 users) | Facebook (21 users, hard stratum) |
|---|---|---|
| interventions entity match | 61.9% | 57.1% |
| dechallenge entity match | 88.2% | 53.3% |
| outcome_class disagreement | 30.8% | 27.2% |
| confounded_by_dechallenge disagreement | **3.8%** | **46.7%** |
| dechallenge direction disagreement | 23.5% | **64.0%** |

Read: on messy Facebook histories the confounder and dechallenge-direction
fields are low-agreement between two strong models — much of it genuine
source ambiguity (run-3 lesson), but unadjudicated. **Any signal leaning on
FB confounder flags or dechallenge direction is fragile until its users are
verified.** Aggregates must carry confounded counts visibly, never fold them
away.

## Known defects (measured, both corpora; 26,000+ entries swept)

| defect | rate | handling |
|---|---|---|
| Model-invented non-schema JSON keys (`_raw` full-doc echo, `_meta`, `__proto__`, typo'd `decharge_events`, `confidence_note`…) | 34 / 11,795 profiles (0.29%) | **Loader strict-filters to schema keys.** `_raw` echoes contain raw corpus text — never ship profile JSON unfiltered. `decharge_events` typo cases: check for stranded real data before promotion of those users. |
| Enum violations | 2 / ~26k entries (one `improved` outcome, one `no_effect` exposure response) | Loader coerces invalid enums → `not_stated` and counts them. |
| Comma-joined `name_raw` multi-drug entries (granularity rule violation; e.g. one `benzodiazepine_class` entry for three named benzos) | 142 entries (83 FB + 59 RD) | Loader flags; per-drug denominators undercount for the named members. v0.5.1 prompt fix drafted. |
| `name_normalized: null` (sanctioned abstention) | ~1.6% of entries | Aggregated in an explicit `unnormalized` bucket, never dropped silently. |
| Key spelling variants (`5-htp`/`5 htp`, `bpc-157`/`bpc 157`, `coq10`) | handful | Loader applies a small documented variant map. |
| Brand keys (`olly supplements`, patch/cream brands) | ~4 keys, tail-only | Left as-is; tail never clears thresholds. |
| Joint-outcome rule failures (both models, opposite directions — Sonnet drops/invents gradation, Ox lumps) | see Opus review 2026-08-24 | The single highest-value v0.5.1 fix; applies to future extractions. |
| Verbatim ≥5-word overlap | FB 955/8,257 (12%), RD 723/3,538 (20%) | Profiles are local-only; overlap adjudication required before ANY profile text ships anywhere. |
| Privacy display-name flags (FB) | 70 flags → 68 false positives, 1 sanctioned obfuscated-substance collision, 1 `_raw` echo (above) | Adjudicated 2026-08-25. Zero real leaks in schema fields. |

**Provenance — RESOLVED 2026-08-26:** the extractor is identified. Z.AI
(Zhipu) confirmed Ox Alpha as a new GLM-series iteration and announced a
WEIGHTS RELEASE (Bloomberg, 2026-08-26; the preview 404 message announced
the reveal). Consequences: (1) the working-set snapshots (v1 = prompt
v0.5.0, v2 = prompt v0.6.0 with anchors) are now attributable to a named
lab and model family; (2) once weights ship, the exact extractor becomes
permanently pinnable and locally runnable — stronger long-term
reproducibility than any API model — which reopens the maintainer's
verification-arm question on new terms; (3) the preview window closed
2026-08-26 mid-re-extraction: **working set v2 coverage is FB 7,772/8,257
(94.1%) and RD 2,065/3,538 (58.4%) anchor-bearing**; the 1,958 residual
users retain valid v1 profiles (anchor-less → phenotype UNCLASSIFIABLE, by
design) and can be finished on the revealed model when it is priced or
self-hosted. Run logs record which users carry which prompt version.

> **SUPERSEDED 2026-08-26 LATER THE SAME DAY, and the figures in the
> paragraph above went stale at that point (the independent program review
> flagged them uncorrected on 2026-09-21; this note added the same day).**
> The re-extraction
> did not stop at the window: **working set v2 is COMPLETE at
> 11,795/11,795 (FB 8,257 + RD 3,538) at prompt v0.6.0** per `fce001a`.
> Zero users remain carrying causative agents without temporal anchors
> (down from 748 when the window closed); 4,255 users carry anchors and the
> other 7,540 state no causative agent, so anchors do not apply. Extractor
> split 9,839 ox / 1,956 glm-5.3-flash; residual spend under $7. The 94.1%/
> 58.4% figures above are the mid-extraction snapshot, kept as history.

## Deep-read audit, tranche 1 (2026-08-25, auditor: Fable — not the extractor)

15 profiles stratified over the six leading families (3 beta blocker, 3
benzodiazepine, 3 antidepressant, 2 antihistamine, 2 magnesium, 2
anticholinergic), both platforms, 2–25 entries each, selected
deterministically among numerator-driving users
(scratchpad selector; sample list reproducible). 13 examined this pass — 11
deep-read against source via packets, 2 structural — plus 2 covered by the
experiment diff. Complements the Opus review of 2026-08-24 (8 profiles + one
809-item giant hand-audit).

**Pass-bar axes: clean across the sample.** Zero fabricated outcomes, zero
missed explicit akathisia outcomes, zero privacy violations, zero unresolved
partially_improved; step-3 benefit routed to notes; two-year adherence not
read as improvement). Same-agent period splits correct with reasons stated.
**Joint outcomes handled correctly in 2 of 2 sampled instances** (one entry
per agent, same class, combination noted) — the lumping defect from the Opus
review is intermittent, not systematic. Normalization strong at depth
(fetzima→levomilnacipran, clopixol→zuclopenthixol). Retelling discrepancies
preserved without averaging. Context discipline held, including refusing a
context author's drug attributions while accepting an affirmed symptom set.

**Defects found (one per class; every one disclosed in the profile's own
notes except #1's rule breach itself):**

1. **Causal-chain over-attribution** (`<hash>…`): a statement that a
   was filed into `causative_agents` for the *akathisia*, also flipping
   `polydrug_cascade`. The most important finding: plausibly a systematic
   contributor to the weak FB causative entity match (51.7%). **v0.5.1: the
   causative definition needs "an upstream trigger of a different condition
   is not a causative agent of the akathisia."**
2. **Status by narrative inference** (`<hash>…`): `ongoing` reconstructed
   from the account's arc — the three-source rule says `not_stated`. Model
   disclosed the inference. Four-class aggregate unaffected; status covariate
   wrong.
3. **Wholesale-affirmation import** (`<hash>…`): six symptoms adopted from
   drug attributions correctly NOT adopted. Same rule-2/3 boundary as the
   run-5 sonnet context-detail import case — v0.5.1 must set the bar.
4. **Minor role over-inclusions** (`<hash>…`): a meal-replacement drink
   filed as a `dietary change` intervention (denominator noise, outcome
   not_stated); mirtazapine with unstated indication filed as intervention
   rather than exposure, ambiguity disclosed.
5. **Possible same-trial double count** (`<hash>…`): an early unnamed-drug
   entry plausibly the later-named benztropine trial; model flagged it and
   correctly refused to guess the link.

**Reading for the aggregate tables:** the four-class intervention numbers
look solid at depth in this sample; the weakest layer is
`causative_agents`-derived analysis (finding #1 + the FB diff), followed by
the already-flagged confounder fields on FB. Also note the structural gap
confirmed on `<hash>…`: reinstatement-relief of a treatment benzo with no
named causative agent counts as an unconfounded positive ("unknown is not
flagged") — read the benzodiazepine family's positives with that in mind.

## v0.5.1 → v0.5.2 validation (2026-08-25, isolated in `validation_v051_*`)

Four arms (Sonnet + Ox on both platforms, 36 users = the fixed comparability
cores + 5 audit regression users), cross-version diffs against seeded v0.5.0
baselines, cross-model diffs, targeted regression reads. ~$4.70; the working
set untouched.

**v0.5.1 wins, measured:** FB cross-model causative match 51.7% → **72.4%**
(fix 1; version diff shows sonnet removing 6 causative entries and adding 1 —
pruning, as intended; the regression user is fixed on BOTH models, cascade
flag included). FB dechallenge-direction disagreement 64% → **34.8%**. RD
outcome_class disagreement 30.8% → **13.3%**. Status-by-inference regression
case fixed; role over-inclusion (nutrition drink) gone; control user
unchanged.

**v0.5.1 costs, measured, repaired in v0.5.2:** (a) the reserved-keys
rewording destabilized the intervention-vs-exposure boundary on both
platforms (FB exposure version-match 53.7%; stated-tolerance analgesics
migrated into interventions) — v0.5.2 adds the tolerated-incidental-intake
boundary line; micro-validated: the analgesics returned to exposures.
(b) the affirmation-scope rule missed its question-answer case — v0.5.2
restates the import as the question's LITERAL content with a synthetic
example; micro-validated: the nap symptom is now clean of the asker's
details while the recovered heat-sensitivity signal survives.

**Still-open, for the run-6 human review rather than more prompt surgery:**
FB cross-model outcome_class disagreement rose (27.2% → 35.7%) and FB
interventions entity match fell (57.1% → 47.2%) — divergent from Reddit's
improvement on the same fields; per the run-3 lesson much of this is genuine
source ambiguity on the hard FB stratum, and the reference is the source,
not the other model. One nit left: unnamed practices sometimes get a
specific modality guess ("new techniques" → mindfulness) where null is
righter — reviewer judgment, not a blocker.

## Loader contract (`pipeline/aggregate/load_profiles.py`)

1. Accept only the 15 schema keys; drop everything else (count drops).
2. Coerce invalid enums to `not_stated` (count).
3. Apply the variant key map; bucket `name_normalized: null` as `unnormalized`.
4. Flag comma-joined `name_raw` entries.
5. Never emit profile free-text downstream of aggregation — numbers only.
6. One count per user per `name_normalized` per table; a user with
   conflicting collapsed classes counts as `indeterminate` (+ `conflicting`
   tally). Thread-scoped anonymous identities aggregate on a separate line
   and never count toward constraint-7 thresholds.
