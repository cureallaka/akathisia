# Discrimination status — why 139 asks have discriminated zero hypotheses (2026-09-21)

**HYPOTHESIS WING.** Everything below is model-consistency bookkeeping. Nothing here is
evidence, nothing is treatment guidance, and no line is a reason for any person to start, stop
or change a medication (AGENTS.md rules 1, 5).

This is a **negative result, published deliberately.** After 139 executed OE consultations the
wing has discriminated zero hypotheses. That is not a bug report and not an apology: the reasons
are structural, they are visible in the code, and they say something true about what this wing
can and cannot do.

Every number below was recomputed from disk for this file. Commands are in
[Reproduction](#reproduction). Zero OE asks and zero OpenRouter calls were made to produce it.

## The counts

| quantity | value | source on disk |
|---|---|---|
| hypotheses (mechanism families promoted to primary state) | **142** | `engine/ledger/hypotheses.json` `summary.hypotheses` |
| — status `proposed` (named in 1 consultation) | 66 | same, `summary.statuses` |
| — status `replicated` (≥2 consultations, no direction conflict) | 34 | same |
| — status `contested` (≥2 consultations, direction conflict flagged) | 42 | same |
| — flag `discriminated` | **0** | same, `summary.flags.discriminated` |
| families named by ≥2 consultations | 76 | `families.json`, `n_consultations >= 2` |
| families carrying the `direction_conflict` flag | 43 | `families.json` |
| cells `frozen` | **4** | `frontier.json` `status_counts` |
| cells `contested` | **22** | same |
| cells `extracted` (productive, not yet frozen or contested) | 86 | same |
| cells `unasked` | 579 of 691 | same |
| claims carrying a **source-stated falsification test** | **697 of 697 (100%)** | claim JSONs under `engine/runs/*/claims/`, field `test` |
| claims carrying key evidence and a verbatim why-quote | 697 of 697 (100%) | same, fields `key_evidence`, `why_verbatim` |
| families with a citation-existence result | 142; 113 resolved at least one string | `grounded.json` |

So: **697 falsification tests are written down, and none has been run.** The wing is not short
of discriminating questions. It is structurally unable to answer them.

## Why nothing has been discriminated

### 1. The flag has no producer. It cannot currently be set by anything.

`discriminated` is derived in `engine/lib/hypotheses.mjs`:

```js
discriminated: discrimByFamily.has(fam.id),
// where: const discrimByFamily = new Map(Object.entries(discriminatorDoc?.families || {}));
```

`discriminatorDoc` defaults to `null`, and the **only** call site,
`engine/tools/build_hypotheses.mjs:46`, is:

```js
const doc = deriveHypotheses({ familiesDoc, chainsDoc, compoundsDoc, groundedDoc });
```

No `discriminatorDoc` is passed, no tool in the repository writes one, and no
`discriminators.json` exists under `engine/ledger/`. The count is therefore not a measurement
of 139 asks failing to discriminate — it is **hard zero by construction**. Any future reading of
"0 discriminated" as an empirical result would be a misreading, and this paragraph exists so
that it cannot be.

### 2. The wing runs no experiment and reads no full text.

The instrument is: ask OE a question, extract the answer against a strict schema, merge claims
deterministically, map them. Every input is a model's synthesis. A falsification test stated in
an answer ("if subjective terror severity correlated tightly with objective motor score and with
nigrostriatal rather than mesolimbic occupancy, a shared motor-striatal origin would be favored")
names an observation nobody here can make. The wing has no patient data it may touch
(AGENTS.md rule 3 forbids corpus text leaving the machine, and the firewall in rule 2 forbids
writing anywhere else), no trial arm, no assay, and no full-text reading step. `grounded.json`
establishes that a cited string resolves to a real paper — **existence, not support**, and the
file says so in its own lane line.

### 3. More asking cannot resolve the conflicts that exist, because the rule closes them.

Engine §3 rule 3 is explicit: a direction conflict gets **exactly one** adjudication ask on the
other profile, and then the cell freezes as `contested` **with both directions kept, never
averaged**. `engine/lib/frontier.mjs eligible()` implements it — for a contested cell,
`if (cell.adjudicated) return null;`.

Of the 22 contested cells, **16 are already adjudicated** (two profiles, ask budget spent) and
are closed to further asking by design. Being contested is a terminal state here, not a queue.
That is a deliberate epistemic choice — the wing records disagreement rather than voting it
away — and it means "contested" will never become "discriminated" through more consultations.

### 4. Agreement, where it exists, is mostly cross-profile recitation.

Of 27 cells carrying ≥2 asks, 24 are a single osler-and-snow pair and only 3 are same-profile
pairs; 55 of 64 pooled agreement family-mentions exist only because an osler ask and a snow ask
were summed. Details and the stratified recount are in
`runs/AGREEMENT-STRATIFIED-2026-09-21.md`. Agreement that thin is not a discriminating signal
in either direction.

### 5. The negative controls show a real funnel base rate.

The two standing Phase N controls (a non-akathisia descriptor and a scrambled explanandum, run
through the dissect template with everything else held constant) named **11 families**, and
those include the registry's **most-consulted family** —
`fam_locus-coeruleus-noradrenergic-hyperactivity` (76 consultations) — and its third
(`fam_5-ht2a-2c-serotonergic-dopamine-suppression`, 39). **2 of the top 8 families appear even
when the question is a control.** With n=2 controls this is a direction, not a rate; but it is
evidence that some of the funnel is question-independent, which is exactly what the r1 handoff
asked to be measured before recurrence counted as convergence. It also means that recurrence
alone can never discriminate: a family that appears for a scrambled prompt has not been
selected by the prompt.

## What "discriminated" would have to mean here

A hypothesis is discriminated when an observation is made that **one rival predicts and another
forbids**, and the observation comes down on one side. Three readings are available to this
wing, and only the weakest is reachable alone:

1. **Biological discrimination** — the real thing. Requires an experiment or a dataset that
   separates rivals. **Unreachable by this wing, alone or ever**, and AGENTS.md rule 5 already
   says why: consensus is model consistency, never biological validity. Any artifact claiming
   this from akagen data would be the exact failure mode the wing was built to avoid.
2. **Literature discrimination** — a rival is contradicted by a paper that actually reports the
   discriminating observation. Requires full-text reading and evidence appraisal.
   **Unreachable by this wing alone.** `grounded.json` gets as far as "this citation exists".
   akagrid (literature index) and cureallaka's evidence layer are where that capability lives;
   a hypothesis would have to be carried across by hand, since rule 2 forbids akagen writing
   anywhere but itself.
3. **Model-discrimination** — a consultation is posed so that two rival families give
   incompatible answers, and the answers come back incompatible. **Reachable here**, and it is
   the only kind this wing can produce. It would need: a rival-pair registry, a discriminating
   question template that names both rivals and their incompatible predictions, and a
   `discriminators.json` that `deriveHypotheses` is actually handed. None of the three exists.
   It should be labelled `model_discriminated`, never `discriminated`, because it discriminates
   between *models' beliefs*, not between mechanisms.

**The honest answer to "can this wing discriminate?" is: not in the sense that matters, not
alone, and not ever.** It can map beliefs, count their consistency, record their conflicts
faithfully, and hand a sibling wing a short list of questions worth real evidence. That is the
job. Reading (3) is worth building precisely because it is cheap and because labelling it
honestly keeps it from being mistaken for (1) or (2).

## Adjudication plan — ranked (this is a plan for the maintainer; NO ASK WAS MADE)

Six contested cells are still eligible for one additional ask under the rules: not yet
adjudicated (one profile so far), under the ≤3-asks-per-cell ceiling, and returned as
`kind: "adjudication"` by `eligible()`. Ranked by: (a) aggregate descriptor burden, then (b) how
close the conflicting family's direction vote sits to a tie (a near-tie is what one more ask can
actually move), then (c) the family's consultation count, since a tiebreak on a
much-consulted family buys more than one on a singleton.

| # | cell | asks / profile | conflicting family | direction votes | why this one |
|---|---|---|---|---|---|
| 1 | `A:S-current-flooding@any@any` | 2 / snow | `fam_somatosensory-serotonergic-sensory-hyperactivation` (6 consults) | state-dependent 3, overactive 2, dysregulated 2 | Highest burden on the list (1445 users) and a genuine three-way near-tie — the modal direction leads by one vote. Both existing asks are snow, so this cell has never been seen by a second profile at all. |
| 2 | `A:S-current-flooding@any@chronic` | 1 / snow | same family | same | Same descriptor and burden, one ask only. Ranked below #1 because the any×any cell is the one the registry and graph key on; do #1 first and this one may not be needed. |
| 3 | `A:T-windows-waves@any@tardive` | 1 / snow | `fam_striatal-d2-postsynaptic-supersensitivity` (21 consults) | state-dependent 11, overactive 6, dysregulated 5 | The most-consulted family on this list, and the tardive state is where D2-supersensitivity claims are most load-bearing. A second profile here moves the direction reading of a family that appears across many cells. |
| 4 | `A:P-early-morning-surge@any@any` | 2 / snow | `fam_circadian-hpa-noradrenergic-surge-dysregulation` (11) **and** `fam_circadian-dopaminergic-rhythm-dysregulation` (12) | dysregulated 6 / overactive 3 / state-dependent 2; and state-dependent 9 / dysregulated 3 / underactive 1 | The only candidate whose single ask would bear on **two** conflicting families at once — best conflicts-resolved-per-ask on the list. Ranked below #3 because neither vote is as close. |
| 5 | `A:T-windows-waves@any@acute` | 1 / snow | `fam_circadian-dopaminergic-rhythm-dysregulation` (12) | state-dependent 9, dysregulated 3, underactive 1 | Same family as #4's second conflict, weaker margin to move (modal leads 9 to 3); do #4 first and re-read this one. |
| 6 | `R:P-autonomic-surge` | 1 / snow | `fam_arterial-baroreflex-desensitization` (1) | dysregulated 1, underactive 1 | A perfect tie, but **inside a single ask** — one answer contradicted itself on one family it named once. Cheapest possible tiebreak; ranked last because the family has one consultation total, so resolving it changes almost nothing downstream. |

**Two things the maintainer must decide before any of this is executed.**

- **The adjudication profile is `sackett`, and the wing has never run it.** `eligible()` uses
  `flip = { snow: "sackett", sackett: "snow" }`, and all six candidates are snow-only, so all six
  flip to sackett. **There are 0 sackett asks on disk.** Executing this plan means the first
  sackett consultations in the wing's history — unknown answer shape, unknown extraction
  behaviour, unverified relay support. Run one and inspect it before committing a tranche of six.
- **This resolves conflicts; it does not discriminate anything.** Six adjudication asks would, at
  best, move six cells from `contested` to a settled direction. Under §3 rule 3 a resolved
  conflict freezes the cell with both directions kept; it produces no discrimination in any of
  the three senses above, and `discriminated` would remain 0 until a producer exists for it.
  Worth six asks for coverage hygiene; not worth them if the goal is discrimination.

The other **16 contested cells are closed** — already adjudicated across two profiles, both
directions kept, no further ask permitted by the rule. They are not a backlog and should not be
reported as one.

## Reproduction

```
node engine/tools/status.mjs --json        # cells by status, hypotheses, families, extractors
node engine/check.mjs --run engine/runs/2026-09-21_night_r2
```

Contested-cell and falsification-test counts were recomputed directly from
`engine/ledger/frontier.json`, `engine/ledger/families.json`, `engine/ledger/hypotheses.json`,
`engine/ledger/grounded.json`, `engine/ledger/explananda.json` and the claim JSONs pooled by
`poolMechanismClaims()` over the three engine runs. The exact commands and their output are
recorded in `runs/IMPROVEMENT-2026-09-21.md` under T3.

Offline and deterministic throughout: **zero OE asks, zero OpenRouter calls, no network.**
`engine/ledger/asks.jsonl` was 310 lines before this file was written and 310 lines after.
