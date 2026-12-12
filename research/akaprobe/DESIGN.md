# akaprobe — the miracle-revive reverse-engineering pipeline, spec v0

> **HYPOTHESIS LANE. Hypothesis-generation for research. Not treatment guidance.**
> Akathisia carries a documented suicidality association.
>
> Status: BUILT 2026-11-27 (v0). Pilot clusters run under the maintainer's in-chat
> commission of the same date (logged per-thread). Everything below describes
> what v0 actually does, not what it aspires to do.

## 0. Why this wing exists (the construction-order argument)

The community has been running the largest uncontrolled akathisia experiment in
history: tens of thousands of n-of-1s, all the miracle claims and all the
casualties, no denominators, no stratification. cureallaka fixed the denominator
half (11,795 pseudonymised profiles, four-class counts, phenotype classifier).
The OpenEvidence side fixed the literature-adjudication half (the program has
been stress-testing designs against OE since its first round, and the
2026-11 maintainer chat proved the unit operation: one compiled community-claims
probe -> a corrected mechanistic ranking with an explicit falsification event).

The missing piece is the seam: nobody has built the loop that takes the corpus's
relief/miracle clusters, compiles them into paste-ready probes, runs the
adversarial back-and-forth, and harvests the result into knowledge. akagen
ensembles are single-shot (no challenge turns, so no corrections); the oe-convos
runner supports back-and-forth but threads were opened as designed
conversations, not as a batch over extracted claims. This wing is the seam.

**The pipeline's job is to make the prognosis honest rather than falsely
hopeful or falsely fatal.** Its deliverable per cluster is a falsifier set:
ranked mechanism candidates with demonstrated-vs-assumed link labels, an
explicit corrections log, removals with reasons, and discriminator observables
the corpus could collect next. Negative verdicts are logged as first-class
outputs — they are what stops the next person from chasing the next miracle
thread.

## 1. What already exists on disk (read-only inventory)

- `<home>\akathisia\cureallaka\data\processed\aggregates\interventions.json`
  — 1,268 intervention rows, four-class counts (positive/negative/neutral/
  indeterminate + conflicting + confounded_reports), named vs anon users,
  platform split, power label. The selector's primary input.
- `...\data\processed\atlas\atlas_v1.json` — case_series.agents carry per-agent
  removal/reinstatement directions and positive/mirror rechallenge user counts
  for the CAUSATIVE side; used only as a dual-use cross-reference.
- `...\data\processed\aggregates\exposures.json` — exposure outcomes (context).
- `<home>\akathisia\<archive>\oe-convos\runner.ps1` — the shared
  OE conversation runner (one thread per slug, original_article chaining,
  per-turn article archives, gatekeeper-dialog handling, DataDome 403 abort).
- `<home>\akathisia\akapath\runs\cite-oe-artifacts\` — 515 OE payloads
  with citations + crossref-validation files; the citation-validation precedent.
- akalist's re-trigger register — the corpus-generates/OE-grades precedent this
  wing mirrors for the relief side, including its gates and ref discipline.
- The maintainer's 2026-11 niacin chat (paste-ready probe + corrected ranking) —
  seeded as cluster #0's reference artifact.

## 2. The unit of analysis

**Unit = cluster**: one substance (and, where the corpus separates them, one
form — e.g. flushing niacin vs non-flushing niacinamide) aggregated across
authors. Cluster fields are aggregate counts plus narrated-pattern ranges
(dose, latency buckets, reproducibility) where an episode-level pass has
extracted them. v0's selector is aggregate-only: reproducibility/habituation
fields exist in the schema as nulls-with-note ("nulls are data"), because the
episode-level relief pass (v1, a deterministic lexer mirroring akalist's
re-trigger extractor) has not run. Cluster #0 (niacin) is owner-compiled and
carries the rich narrative fields by hand.

The discriminating structure the pipeline is built to surface is the same one
the re-trigger register uses: **within-person repeated-use structure**
(habituation = reproducibility decay across repeated challenges), which cancels
person-level reporting bias. At aggregate scale v0 cannot compute it; the
probes instead ask OE for the discriminator observables that a v1 episode pass
should extract.

## 3. The five stages

1. **select** (`tools/select.mjs`) — read interventions.json; filter to the
   pre-declared relief lexicon; emit cluster records with four-class
   denominators, relief-class preassignment (R1 transmitter-handle /
   R2 state-or-nutrient / R3 folk-or-lifestyle; disputed carried as disputed),
   dual-use causative cross-reference, auto confound flags, and generated
   aggregate claim sentences. Output: `runs/select-<date>/clusters.json`
   (counts-only) + a lexicon-gaps report. Queue order = named_users desc;
   labeled SELECTION-QUEUE, never an evidence ranking.
2. **compile** (`tools/compile.mjs`) — one cluster record -> one probe file:
   the paste-ready community-claims summary in the maintainer's niacin-quote shape
   (what is claimed, denominators INCLUDED in the probe, dose/latency patterns,
   reproducibility status, confounds) plus the four-part question. Gates:
   ASCII-only, <=5,800 chars, all four class counts present, zero verbatim
   patient quotes, no program-internal banners (the counterpart sees only the
   thread).
3. **the back-and-forth** (shared runner, one convo per cluster) — the fixed
   challenge protocol (§4). This is the part akagen's ensembles cannot do and
   where the unit test's value came from: the challenge turn that forced
   "the previous ranking was wrong."
4. **harvest** (`tools/harvest.mjs`) — read the thread + article payloads;
   extract candidates, corrections (verbatim model sentences), removals,
   discriminator observables, and the reference list; emit
   `probes/<cluster>/adjudication.json` (schema `akaprobe-adjudication/v0`)
   with full provenance. Citations recorded as-cited; crossref validation
   status PENDING in v0 (akapath's machinery is the v1 path).
5. **loop closure** (owner-gated) — discriminator observables become candidate
   intake fields for cureallaka's extraction prompt (versioned per constraint
   6). That is how the no-denominator corpus starts growing denominators: the
   mechanism's needs structure the next person's report. v0 records them in
   `probes/<cluster>/discriminators.md`; nothing is pushed anywhere.

## 4. The challenge protocol (the fixed back-and-forth)

- **Turn 1 — probe (sackett).** The compiled probe. Question: rank the
  plausible mechanisms for the reported relief, separating the traditions the
  corpus itself separates (form, dose, latency).
- **Turn 2 — challenge (snow via -ModelOnce).** A fixed adversarial turn:
  name the affected cell and the direction of the signaling change for each
  candidate; label every mechanistic link demonstrated vs assumed; state the
  strongest evidence AGAINST the leading candidate; identify anything in the
  earlier ranking that should be withdrawn or downgraded. (This is the turn
  that produced "The previous ranking was wrong" in the unit test.)
- **Turn 3 — discriminators (sackett).** For the surviving candidates: what
  observable in an uncontrolled community report would discriminate the
  candidate from habituation, placebo/expectancy, sedation, distraction, or
  natural remission; and what cheap measurement a support community could
  actually collect.
- Gatekeeper dialogs (if OE pauses with intake questions) are answered per the
  runner's Q:/A: convention; each such turn is logged in the thread and counted.
- Any turn may be followed by at most ONE repair turn (truncation or dialog);
  a thread exceeding 6 total turns is closed and flagged.

## 5. Gates (fail-loud)

1. **Egress gate.** Probe text: ASCII-only, <=5,800 chars, zero verbatim
   patient quotes (compiler inserts only template text and aggregate claims),
   no user hashes, no doc ids. Enforced in compile; re-checked by harvest.
2. **Denominator gate.** Every probe states all four classes (positive,
   negative, neutral, indeterminate) plus conflicting and confounded counts.
3. **No-ranking gate.** Selector emits a SELECTION-QUEUE (named_users desc),
   never a score, never a mechanism ranking. Mechanism ranking happens only
   inside OE threads, and lands back as hypothesis-lane candidates, never as
   program scores.
4. **Provenance gate.** Adjudications without slug+turn+article-id provenance
   fail the schema gate.
5. **Role gate.** Corpus-side claims are always attributed as community
   reports ("users report..."), never as established effects; OE-side claims
   are attributed as the model's literature-grounded adjudication ("as cited
   by the model"), never as verified findings.
6. **Promotion gate.** Nothing akaprobe writes enters any register, graph, or
   aggregate. Human-only.
7. **Idempotence gate.** Every tool supports `--check`: re-run in memory and
   require byte-identical outputs.

## 6. v0 run plan (owner-commissioned 2026-11-27)

- Cluster #0 `niacin-flushing`: owner-compiled record (the reference artifact),
  full three-turn protocol, harvest, comparison against the maintainer's chat.
- Up to two further clusters from the selector output (chosen for four-class
  completeness and dual-use interest), same protocol.
- Everything else lands in `topics-queue.md` (owner-gated).

## 7. What would kill this pipeline's value (pre-registered)

- If compiled probes cannot stay inside the egress gate at cluster granularity
  (i.e., honest probes need patient text): the pipeline dies before scale.
- If OE adjudications are unstable across independent replication of the same
  probe (the niacin re-run is exactly this test): instability is recorded per
  cluster, and the pipeline's deliverable shifts to falsifier sets and
  discriminators only — the ranked-candidate tables lose their standing.
- If the challenge turn stops producing corrections (OE agrees with itself
  under adversarial pressure), the back-and-forth collapses into akagen-style
  single-shot and the wing retires the challenge protocol as theater.

## 8. Honest edges

- OE grades mechanistic coherence against literature. It cannot confirm that
  community reports are real effects, and its corrections are corrections of
  model reasoning, not experimental refutations.
- The corpus side of every probe is confounded by natural remission,
  co-medication, sedation, expectancy, and relief-base inversion (A9). The
  probes say so in their own text.
- The atlas aggregates are HYPOTHESIS-lane (OX working set); v0 inherits that
  lane wholesale. Nothing here is publishable as a finding.
- The v1 episode-level relief pass (latency/reproducibility/habituation at
  corpus scale) is the obvious next increment and is deliberately NOT bundled
  into v0.
