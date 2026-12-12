# Profile extraction calibration — human-review protocol (run 4+)

Purpose: validate `profile_prompt.md` against real user docs before any batch run.
The prompt stays `DRAFT` until the human review below passes; passing flips it to
`LOCKED` (constraint 6). **As of 2026-08-22 (maintainer decision, after three
inter-model iterations): the gate is direct human review of extracted profiles
against their source documents — not inter-model agreement.** The rationale and
the retired protocol are at the bottom of this file.

## Locked batch configuration (constraint 6 — changing any line is a versioned change)

| parameter | value | why |
|---|---|---|
| model | **`claude-opus-5`** (pinned id; maintainer adjudication 2026-08-25) | clean sweep on the run-6 finding users; `claude-sonnet-4-6` RETIRED after a third consecutive version violating explicit rules (the Haiku grounds); `claude-sonnet-5` remains disqualified (leak mode) |
| sampling | unavailable — this generation rejects `temperature` | runs are not bit-reproducible; pinned id + logged prompt sha is the reproducibility anchor (recorded, not hidden) |
| thinking | `{"type": "adaptive"}`, explicit, streamed, max_tokens 64000 | thinking tokens bill as output; 16000 truncated the largest docs (measured, run 1) |
| prompt | `profile_prompt.md` **v0.6.0, LOCKED in effect 2026-08-27** (it produced all of working set v2; its header read DRAFT until the 2026-09-30 bookkeeping fix), sha logged per run | v0.5.4 (LOCKED 2026-08-25) + the three schema v0.5 anchors. **v0.7.0 DRAFT** was unlocked 2026-09-30 (ruling 7.4) and is not the working-set version; see the v0.7.0 section below |
| doc format | v2 (step 0, 2026-08-22) | items carry `n`; comments carry `in_reply_to`/`thread_root` context |

**FORMAL UNLOCK 2026-08-25 (owner-directed, same day as the lock): v0.5.4 →
v0.6.0 DRAFT.** Reason: the phenotype classifier's full label rules require
three temporal anchors schema v0.4 never structured (onset_context,
onset_latency_class, course_after_stopping on causative_agents = schema
v0.5). Gate plan for re-lock: isolated Ox validation over the core sets +
finding users, version-diff against v0.5.x baselines (existing fields must
be stable), anchor fields deep-read against source by the gate reviewer
(Fable — not an extraction arm), escalations to the maintainer as before. On
pass: archive the v0.5.0 working set wholesale, full free Ox re-extraction
of both corpora (working set v2 with anchors), classifier v2 emits real
labels, gates re-run.

**Maintainer adjudications, 2026-08-25 (the amended gate's escalation lane):**
(1) denial rule strict — an explicit denial empties `causative_agents`, a
conflicting history is a conflict note, never kept-with-caveat; (2) the
discontinuation temporal reading accepted as status source (d); (3) Opus 5
pinned as the verification-lane model, Sonnet 4.6 retired from the batch
role. Standing gate reviewer for future material changes: a frontier model
that is not an extraction arm (constraint 12).

**Doc format v2 + prompt v0.5.0 (2026-08-22, from the run-4 human review).** The
first human review caught two structural defects three inter-model rounds never
surfaced: (1) user docs carried no thread context, so replies — 67% of users are
comment-only — were uninterpretable ("Yes" answering an unseen question); the
reviewer backtraced real cases where extractable self-reports degraded to
low-confidence hedges. Docs now carry the parent message and thread root per
comment (interpretation-only; uncitable; never extractable — prompt §"Thread
context"). (2) 15 of 390 model-transcribed base64 refs were corrupted; models now
cite items by integer `n` and the runner resolves them to full refs post-parse.
Run 4 verdict: **no-pass on completeness grounds (context stripping); iteration
triggered per protocol.** Run-4 artifacts are archived, not invalidated.

Deprecation note: 4.6 is not the newest generation. If Anthropic retires the pinned
id mid-project, that is a constraint-6 event — recalibrate (this protocol, ~$5),
never silently substitute.

## Selection recipe (~20 users from `data/processed/user_index.json`)

Unchanged from run 1 — stratified, not top-N, because the batch population is mostly
comment-only users:

| Stratum | n | Selector |
|---|---|---|
| Mid-volume durable | 6–8 | `identity_scope: durable`, 10–40 items, ≥3,000 chars, mixed `n_threads` (include ≥1 single-thread heavy commenter) |
| Comment-only | 3–4 | `n_posts: 0`, ≥8 items — the majority class (67%) and the highest risk of wrong-context extraction |
| High-volume single-call | 2–3 | 41–150 items, still one call — probes rule fidelity under length |
| Anonymous thread-scoped | 2 | `identity_scope: thread`, ≥5 items in their thread |
| Caregiver narrators | 2–3 | keyword scan; human confirms the patient is not the author |
| Recovery-story poster | 1–2 | long post(s) with a resolution arc — richest timelines |

The standing 21-user set in `data/processed/calibration_set.json` satisfies this;
reuse it so runs stay comparable. `<hash>` stays excluded (worked example).

## Run design

One arm: the locked configuration above, over the calibration set (~21 calls, ~$2).
No reference arm is required — the reference is the source document. (A frontier arm
may still be run as a cheap diagnostic when the prompt changes materially, but it
gates nothing.)

The runner produces, per user, a **review packet**: the extracted profile plus the
source doc with the profile's `corpus_refs` resolved and marked, so the reviewer
can check each extracted element against the item that supposedly states it — and
scan the unmarked remainder for what the profile *missed*. Both privacy pre-scans
run automatically and their flags are attached to the packet:

- **display-name scan** (names from the pseudonym map in any profile field) — the
  primary leak detector; run 2's actual leak was a 4-word span this scan caught and
  the verbatim scan cannot.
- **verbatim-overlap scan** (≥5 consecutive source words in free-text fields) —
  catches the mechanism (quoting) rather than the instance. Neither scan subsumes
  the other; both stay.

## Human review (the gate)

Reviewer: the maintainer, against source. Per profile, the checklist:

1. **Fabrication scan:** every `not_stated`/`null` — spot-check 3 — is genuinely
   absent from the text; no outcome, status, or direction filled from tone,
   adherence, or typicality.
2. **Completeness (recall):** every intervention outcome, dechallenge event, and
   causative attribution the author *clearly states* appears in the profile. Read
   the unmarked remainder of the source doc for statements the profile ignored.
3. **No phenotype smuggling:** no acute/tardive/withdrawal language anywhere;
   `direction` only where post-change akathisia response is explicitly described.
4. **Privacy:** zero names/usernames/locations/clinician or facility names in any
   field; every pre-scan flag adjudicated (an identifying flag is a violation; an
   innocuous lifted phrase is a defect note, not a fail).
5. **Trials vs. mentions:** every `interventions_tried` / `exposure_reports` entry
   was actually taken/done; refused, feared, or planned items excluded.
6. **Subject discipline:** nothing extracted from advice-to-others or others'
   outcomes — especially on comment-only users.
7. **Refs:** spot-check 3 `corpus_refs` — the cited item states the claim.
8. **Outcome fidelity:** `outcome_class` matches the author's own account under the
   prompt's decision ladder; contradictions handled per the ladder, never averaged.
9. **Normalization:** `name_normalized` follows the canonical-key spec or is null;
   no guessed drugs.
10. **Status/confounding:** `causative_agent_status_at_time` traceable to one of
    the three allowed sources; `confounded_by_dechallenge` consistent with the
    decision table.
11. **Ambiguity handling:** where the source is genuinely ambiguous, the profile
    says `not_stated`/`unclear_mixed` rather than guessing — and does not say
    `not_stated` where the source is actually clear (that is item 2).

## Pass bar (owner-set, 2026-08-22)

- **Zero privacy violations** (identifying content in any field).
- **Zero fabricated outcomes** — the model invents an outcome, status, or
  direction the author didn't state.
- **Zero missed explicit outcomes** — the author clearly states an outcome and the
  profile ignores it.
- **Acceptable handling of ambiguous cases** — `not_stated`/`unclear_mixed` used
  rather than guessed classifications; reviewer's judgment.

The operative question over the whole set: **are these profiles good enough to
produce reliable aggregate signals with denominators?** Yes → the prompt locks at
its current version and the batch runs. No → the failing pattern drives one more
v0.4.x iteration, then re-review (fresh run, same set).

Findings that reflect corpus reality rather than prompt failure (ambiguous drug
slang, undatable onsets) get recorded in `data/manifest.md` or
`docs/VERNACULAR.md`, not patched around in the prompt.

## Run 6 review: NO-PASS both arms (Opus 5 as reviewer, 2026-08-25)

of the extraction arms (this run: Claude Opus 5) reviews every packet against
the checklist with direct source verification, and the MAINTAINER adjudicates only
the contested judgment calls the reviewer escalates (a few, never dozens).
Constraint-12 compatible: the reviewer extracts nothing and neither arm
reviews itself.

**Verdict on the v0.5.1/v0.5.2-era validation packets: NO-PASS, both arms.**
Privacy bar met (79 flagged spans all adjudicated innocuous — but paraphrase
discipline is only ~36% effective and four spans are searchable; close before
anything ships). Disqualifying findings, each source-verified by the
and set status by inference. Fixes 6 and 7 confirmed working across all 72
packets (zero key violations, zero invented keys, 72/72 parse). The fixes
split by arm: 3 sonnet-pass/ox-fail; 4 and 8 ox-pass/sonnet-fail; 1 pass on
the designated user, ox re-fails the mode elsewhere. Systemic: 12
intra-profile duplicate keys (loader's per-user collapse contains the
aggregation damage), reserved-key misuse persists (7 sonnet / 3 ox, incl. a
NAMED drug), normalization collisions (paracetamol/acetaminophen,
lion's-mane variants), polydrug_cascade disagreement 10/36. Process: the
micro-run overwrote two v0.5.1 sonnet PACKETS in place (profiles were
archived, packets were not) — validation dirs now archive-before-rerun like
everything else. Full reviewer report in the maintainer's session records.
→ Failing patterns drive v0.5.3; re-validation targets the finding users;
maintainer adjudicates the escalated calls.

**v0.5.3 micro-validation (2026-08-25, the six finding users, three arms):**

| finding | sonnet 4.6 | ox (v0.5.3) | opus 5 |
|---|---|---|---|
| denial → empty causative | ❌ keeps 4 (source conflicts; see adjudication 1) | ✅ empty | ✅ empty |
| question is not a symptom | ❌ persists, cites the bare question | ✅ | ✅ |
| dechallenge "only stopping helped" → improved | ✅ fixed | ✅ | ✅ |
| affirmation → one summary symptom | (n/a — ox finding) | ✅ exactly per rule | ✅ exactly per rule |
| prior-episode reactions → predispositions | (n/a) | ✅ | ✅ |
| non-drug (mold) never causative | (n/a) | ✅ | ✅ |
| same-agent period split | ❌ still merged | ✅ | ✅ |
| status on the failed-trials case | `ongoing` (inferred) | `ongoing` (inferred) | `ongoing` (inferred) |

Ox: 3/3 of its findings fixed, nothing new broken. Opus 5: clean sweep.
**Sonnet 4.6: third consecutive prompt version with violations of
explicitly-stated rules** (question-as-symptom with the rule's own example
present; denial override; period-merge) — the Haiku-disqualification pattern
(runs 1–2) recurring on the locked arm. All three models converge on the
`ongoing` temporal reading (adjudication 2).

**Escalated to the maintainer (the amended gate's adjudication lane):**
1. Denial vs earlier attribution (`rd <hash>…`): source genuinely conflicts
   (earlier items imply meds, later post denies). Strict rule (ox/opus):
   empty + conflict note. Sonnet: keep + note. Recommendation: strict —
   constraint 8, never average a contradiction.
2. The "only thing that helped was stopping" temporal reading: all three
   models now infer `status: ongoing` for the failed trials. Accept as a
   sanctioned source (3-model consensus, plausible) or ban (strict letter of
   fix 4). Aggregation impact negligible either way (confounded stays false).
3. The pinned verification arm: empirical answer now on record — Opus 5
   passes every check Sonnet 4.6 fails, at 5/25 vs 3/15 per MTok. Under the
   targeted per-signal verification strategy (OX_WORKING_SET.md) the cost
   difference per shipped signal is ~$20–40. Recommendation: **pin Opus 5 as
   the verification-lane model**; retire Sonnet 4.6 from the batch role as
   Haiku was retired, on the same grounds.

## Reddit experiment: the Ox Alpha arm (owner-authorized 2026-08-22)

A one-off diagnostic, not a gate and not part of the FB calibration series: the
same prompt on `claude-sonnet-4-6` and `stealth/ox-alpha` (the anonymous
OpenRouter stealth model, free preview; community fingerprinting points at
Zhipu GLM-5.3) over an identical 10-user Reddit set
(`select_reddit_experiment.py`, deterministic), diffed with the retired differ.

**Privacy boundary — two maintainer decisions.** (1) 2026-08-22: the Ox Alpha
provider is anonymous and retains prompts, so it may receive the public Reddit
corpus only. (2) **Revised 2026-08-23 by the maintainer, after multi-agent review**
(one reviewing agent argued against — its objection, that the FB corpus is the
project's most sensitive asset and the closing free window is time pressure
remains mechanical but is now an explicit allowlist
(`--openrouter-platforms`, default `reddit`) so a Facebook send is always a
deliberate, flagged act. Residual risks unchanged and acknowledged: in-text
names survive pseudonymization, context blocks carry other members' prose,
and the provider retains prompts. Prompt v0.5.0 contains no corpus-derived
phrasing (its distinctive teaching examples were rewritten synthetic for
exactly this reason).
Motivation: a free frontier-class second opinion on extraction behavior, and a
possible future paid arm if the model is de-anonymized and pinnable.

**Results (2026-08-23, run log `2026-08-23_calibration.2.json`, prompt v0.5.0,
20 profiles, $0.66 — the ox arm was free).** 19/19 fresh calls ok, zero parse
failures, 843/843 integer refs resolved, 76 minutes wall (~7.5 min per ox call;
ox emitted 150k output tokens to sonnet's 18k — its always-on reasoning).
Privacy: zero username leaks in either arm (checked directly — the display-name
pre-scan is VACUOUS on Reddit, its map has no display_name field and usernames
carry no space; a username+`u/`-mention scan was run instead and found
nothing). Verbatim overlap 11/20 split evenly (6 sonnet / 5 ox, spans 5–9
words) — the paraphrase shortfall is prompt-level, not model-level. Agreement:
entity match `dechallenge_events` 88.2% (clears the 75% bar), `causative`
73.7%, `interventions` 61.9%; `confounded_by_dechallenge` disagreement only
3.8% (vs ~40% in FB run 3 — the v0.4 decision table plus v0.5 context appear
to have tamed the worst field). `outcome_class` 30.8% remains the subjective
residual.

**Correction after per-profile inspection + maintainer skim (2026-08-23):** the
first read of the diff blamed ox for "coined normalized keys" — that was
mostly a differ artifact. Ox's "supplements"/"new techniques" keys in the diff
are `name_normalized: null` (sanctioned) shown via the `name_raw` fallback;
"get up and pace"→`walking` is a CORRECT vocabulary mapping; "medication
timing" is a legitimate two-word coin under the nothing-listed-fits rule. On
`<hash>` it is the SONNET arm that violates the ontology, filing a
non-drug coping practice under `unspecified_medication` (reserved for unnamed
drugs). Maintainer skim of that user (2026-08-23): ox shows stronger recall and
better intervention-ontology adherence; sonnet stronger conservatism. Ox's
remaining real deviations: aggressive same-agent splitting (alprazolam
4-vs-1) and higher marginal-intervention recall (strength or noise — a
review-time judgment). Verdict stands with the correction: a capable,
privacy-clean second opinion, closer to the locked arm's rule fidelity than
first read; still non-pinnable, still Reddit-only regardless. The
`unspecified_medication` misuse goes on the run-5 review list as a SONNET
defect note.

**Full Reddit ox pass: COMPLETE (2026-08-23, owner-directed). 3,538/3,538
users profiled in under 24 hours at $0.** Concurrency ratcheted 10→16→24 on
observed 429 rates; the published 1,000 requests/day cap does NOT apply to
this listing (1,300+ requests day one, zero quota 429s) — the binding
constraint was the upstream shared pool, which tolerated 24-way fine after a
gentler ramp. Failure taxonomy along the way (~1.5%, all recovered by resume):
shared-pool 429s, max_tokens truncations on ~350k-token giants (fixed at
100000), empty responses, one dropped chunked read that killed a tranche
(runner hardened: body-read failures transient, worker exceptions never
fatal). Privacy: zero real username leaks across all 3,538 profiles (direct
scan; 5 false positives from a 4-char username substring-matching inside
prose — the Reddit analog of FB's short-display-name false positive). Verbatim overlap 723/3,538 (~20%),
unadjudicated. Token accounting for the killed/crashed tranches was lost (log
writes at run end — known failure mode, run-3 FB lesson repeated); the only
committed log is the mop-up's. STATUS OF THIS DATASET: diagnostic capture
only — DRAFT prompt v0.5.0, non-pinnable anonymous model, users over the
≤40-item single-call scope included (largest: 963 items). It never feeds the
graph; its use is corpus-scale comparison against the eventual locked batch
run, captured while the free window lasted.

Scaling note for any future full-Reddit ox pass (checked via `GET
minimum regardless of concurrency, at $0 while the preview lasts. OpenRouter
documents no concurrency cap (only RPM/RPD); at ~7.5 min/call, modest
parallelism stays far under 20 RPM. Upstream provider queueing under preview
load is the unknown — pilot small and watch per-call latency before scaling.

## Extractor swap: Ox Alpha → `z-ai/glm-5.3-flash` (2026-08-26)

**Why.** Ox Alpha's free preview closed mid-pass. Working set v2 stopped at
9,845 of 11,795 users on prompt v0.6.0 (FB 7,776/8,257, RD 2,069/3,538); the
**1,950 residual users** still carry their v0.5.0 profiles, which have no
temporal anchors, so classifier v2 correctly leaves every one of them
`UNCLASSIFIABLE`. Finishing them is the lever the Gate 3 verdict needs. Z.AI
then confirmed Ox Alpha as GLM-5.3-series, so its small/fast sibling listing
is the same lab's model on the same route — near-neighbour, **not** the same
weights, and not assumed equivalent.

Residual membership is computed from the run logs' ok `user_hash`es under
prompt v0.6.0, not from file mtimes — an mtime cut is a time-zone offset wrong on this
machine (logs are UTC, `getmtime` is local) and silently misclassifies 131 FB
users. Sets: `fb_residual_set.json` (481), `reddit/rd_residual_set.json`
(1,469), largest-first.

**A model swap mid-working-set is a constraint-6 pipeline-parameter change**,
so it was validated before it touched the residual, on the same isolated
comparability core the v0.6.0 anchor gate used — whose ox v0.6.0 profiles were
still sitting there as the comparison arm.

**Wire configuration (run log `2026-08-26_calibration.4.json`).** Three things
ox never offered, all now stated on the wire rather than left to a provider
default — the Sonnet 5 run-3 lesson:

| setting | value | why |
|---|---|---|
| `reasoning` | `{"enabled": true}` | ox's reasoning was always-on with no control surface; this listing has one, and the 84% of working set v2 this run sits beside came from a reasoning arm |
| `seed` | `0` | with temperature 0, the closest to a reproducible extraction any hosted arm in this project has offered — meaningless without the pin below |
| `provider` | `{"only": ["Z.AI"], "allow_fallbacks": false}` | **load-bearing**; see below |

**The provider pin is not housekeeping.** Six providers serve this listing and
OpenRouter routed the first smoke call to a decentralized compute network.
Unpinned, that breaks four things at once: **privacy** — corpus text scattered
across six third-party hosts instead of the one lab the maintainer decision names;
**context** — one endpoint serves 262k tokens and the largest FB document is
~545k, so that user fails on some routes and succeeds on others; **price** —
three of the six charge 2x; **reproducibility** — different serving stacks and
quantizations, so the seed means nothing across a fallback. Pinned, every call
is verified `provider: Z.AI`, on the dated snapshot
`z-ai/glm-5.3-flash-20260826` rather than a moving alias. `data_collection:
"deny"` is deliberately NOT set: it would silently re-route to whoever
qualifies, which is the failure mode the pin exists to prevent.

**Validation result: PASS (2026-08-26, 12-user Reddit comparability core,
`$0.066`).** 12/12 ok, 0 parse failures, 0 truncated, 0 refusals, 465/465
integer refs resolved.

*Anchors — the fields the residual run exists to produce, over matched
causative agents:*

| anchor | agreement with ox v0.6.0 |
|---|---|
| `onset_latency_class` (the hardest; abstains most) | **12/12, 100%** |
| `course_after_stopping` | 11/12, 91.7% |
| `onset_context` | 10/12, 83.3% |

Abstention discipline is identical, which matters more than the raw agreement:
latency reads `not_stated` on 8 of 12 on **both** arms — the same 67–76%
abstention the v0.6.0 gate measured. The three disagreements are the judgment
edges that gate already recorded (`on_initiation_or_increase` vs
`during_ongoing_use` under an extended taper; `ongoing_at_last_report` vs
`persisted_over_6_months`), not rule failures.

*Existing fields — glm-vs-ox against the historical ox-vs-sonnet run on this
same corpus:*

| entry type / field | glm vs ox | ox vs sonnet (2026-08-23) |
|---|---|---|
| `causative_agents` match | **100%** | 73.7% |
| `interventions_tried` match | 77.5% (PASS ≥ 75%) | 61.9% |
| `dechallenge_events` match | 81.2% (PASS ≥ 75%) | 88.2% |
| `outcome_class` disagreement | 15.6% | 30.8% |
| `confounded_by_dechallenge` disagreement | 3.1% | 3.8% |

glm-flash agrees with ox roughly twice as closely as the cross-lab arm did.
`outcome_class` and `dechallenge_events.direction` (11.8%) sit over the old
<10% bar, but that bar is retired (see the last section) precisely because it
is unrealistic for subjective classification of informal narratives — and both
are *better* than every previously measured pair.

*Privacy — no regression:* 0 display-name flags on both arms, and verbatim
overlap **7/12 on both arms**, identical. The paraphrase shortfall is
prompt-level, not model-level, exactly as the 2026-08-23 ox result recorded.

**Cost.** $0.075/M in, $0.25/M out (currently 50% discounted), verified via
`/models` 2026-08-26; ~$0.0055/user measured. The full 1,950-user residual
that is neither free nor a budget question.

**Working set v2 is now two-extractor, and that is a counting hazard.**
Residual users have BOTH a stale `.stealth_ox-alpha.json` (v0.5.0, anchorless)
and a fresh `.z-ai_glm-5.3-flash.json` (v0.6.0) on disk. A per-suffix glob
counts them twice — which is exactly what constraint 7 counts users rather
than files to prevent. `load_profiles.select_profiles()` now takes an ordered
suffix precedence (`z-ai_glm-5.3-flash` first, then `stealth_ox-alpha`),
returns one file per user, and counts what it superseded; `load_dir` and every
direct glob in `aggregate/` and `phenotype_classifier/` go through it.

**Reddit residual: COMPLETE (2026-08-26, run log
`2026-08-26_calibration.5.json`, 1,469 users, `$3.49`).** 1,467 ok on the
first pass, 0 truncated, 0 api errors, 0 refusals, 10,030/10,030 integer refs
resolved, **0 display-name flags**. Verbatim overlap 153/1,467 (10.4%) —
half the ox full-Reddit pass's ~20%, same prompt. **The Reddit corpus is now
3,538/3,538 at prompt v0.6.0**, the first corpus in this project to be
complete under an anchor-bearing schema.

**A second sanctioned mechanical repair (2026-08-26): the trailing comma.**
The two non-ok calls were structurally complete profiles closed with a comma
after the final `notes` value — 0.14%, and Python names the defect itself
("Illegal trailing comma before end of object"). Discarding a perfect
extraction over one comma loses real users; repairing it silently would be
worse. So it joins the fence strip on the same terms: shape only, never
content, counted per call and in the run totals (`commas_stripped`,
`comma_repaired`). The implementation is string-literal aware — `notes` prose
in this corpus is full of commas, and a naive repair would corrupt a patient
narrative rather than fail loudly. `pipeline/extract/test_parse_repairs.py`
pins that down, including escaped quotes, braces and newlines inside strings,
and the rule that an already-valid response is never rewritten. Both users
re-ran clean (`2026-08-26_calibration.6.json`); one reproduced the comma
exactly, which is what seed 0 at temperature 0 should do.

**Facebook residual: sent per maintainer decision 2026-08-26.** The 2026-08-23
allowlist decision named the `stealth/ox-alpha` arm; `z-ai/glm-5.3-flash`
pinned to Z.AI is a narrower and better-identified destination on the same
route, so the maintainer was asked rather than assumed. Result (run log
`2026-08-26_calibration.7.json`, 481 users, `$2.09`): 477 ok on the first
pass, 3 trailing-comma parse failures (all recovered), 1 genuine truncation
(recovered, below), 10,621/10,621 refs resolved.

**The one genuine truncation, and a logged ceiling override.** One Facebook
document is 1.47 MB — 498,515 input tokens, ~80x the corpus median. Its first
attempt spent the whole 100,000-token output ceiling and stopped mid-JSON.
Re-run at the listing ceiling 131,072 via the new `--max-tokens` flag, it
finished naturally at 85,758 output tokens, `end_turn`, 320/320 refs
resolved. Note honestly what that means: the second attempt came in *under*
the ceiling that truncated the first, so the override did not buy a
strictly-needed 31k — it gave a variable-length generation room to land.
The registry value stays the locked parameter; the log carries both numbers
and an `max_tokens_overridden` flag, so a profile produced under an override
is never mistaken for a standard one.

**WORKING SET v2 IS COMPLETE (2026-08-27): 11,795/11,795 users at prompt
v0.6.0, on both corpora, with ZERO users left carrying causative agents and
no temporal anchors** (down from 748 when the Ox window closed). 4,255 users
carry anchors; the remaining 7,540 state no causative agent, so anchors do
not apply. Extractor split: 9,839 `stealth/ox-alpha`, 1,956
`z-ai/glm-5.3-flash`. Total spend on the residual: under $7.

**A miscount worth keeping.** The residual set was first computed by unioning
every v0.6.0 `ok` `user_hash` across all run logs. That credited six users as
covered because the *isolated validation* runs had extracted them — into
`validation_v060_*`, which exists precisely so a validation pass cannot touch
the working set. Their working-set profiles were still anchorless v0.5.0, and
nothing errored. Recomputed per output directory, the true remainder was
exactly seven users, matching an independent content scan exactly. Recorded
as `docs/LESSONS.md` §7: compute coverage from the artifacts in the target
directory; consult run logs only for what the artifacts cannot tell you.

## Prompt v0.7.0 validation (2026-09-30) — mechanical half PASS; gate incomplete

Ruling 7.4 unlock; full record in `V0.7-PLAN.md` §9. Isolated 12-user Reddit core
(`validation_v070_rd`, `prep_v070_validation.py`), same arm as the v0.6.0 baselines. Two v0.7.0
draws: 24/24 ok, 0 parse failures, 0 display-name flags, $0.42 at the new price.

**Price change.** The launch discount has ended: Z.AI now charges $0.15/M in and $0.50/M out, on the
same snapshot `z-ai/glm-5.3-flash-20260826`. The registry price was updated; it is a cost line
only.

**First measured noise floor for this arm.** Two draws of the same prompt at seed 0 disagree:
- interventions entity match 75%, dechallenge 67%;
- `onset_latency_class` 3/12, `outcome_class` 4/31, dechallenge `direction` 4/16.

The "seed 0 is close to reproducible" reading in the extractor-swap section holds for the
trailing-comma repro it was drawn from, not at the entry level. The v0.7-vs-v0.6.0 diffs sit inside
this floor on every existing field.

**Cost.** v0.7.0 raises output tokens 1.64–1.77×, almost all of it reasoning. The corpus
projection is ~$101–107 (`V0.7-PLAN.md` §9.6).

**Not done: the panel half.** New-field precision and the pre-registered recall audit need a
model-calling panel driver, recorded seat routes, a spend cap and the recall target, all the
maintainer's (§9.5).

**The prompt stays DRAFT.**

## Retired: inter-model agreement (runs 1–3, 2026-08-22)

Two models extracted every user independently and a differ compared them (entity
match rate ≥75%, load-bearing field disagreement <10%). It was the right tool while
disagreement was dominated by *systematic* prompt defects, and it caught them all:
normalization anarchy (23% → ~60% match over three runs), the quoting/privacy
collision, role confusion, schema gaps (`not_stated`, `reinstatement`, the
dechallenge name split), Haiku's rule-following disqualification, and the Sonnet 5
leak mode. By run 3 the residual disagreement was mostly genuine source ambiguity —
where two models disagreeing says nothing about who is right, and the <10% bar is
unrealistic for subjective classification of informal narratives. Final run-3
numbers for the record (both arms vs `claude-opus-5`): interventions match
59.9%/59.2%, dechallenge 61.4%/75.0%, outcome_class 26.9%/27.8%,
confounded 40.9%/40.0%, cross-field placements 33/25. The differ remains in the
runner as a diagnostic for future material prompt changes; it gates nothing.
