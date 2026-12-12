# akalist - the akathisia master-list wing

> **HYPOTHESIS LANE. Hypothesis-generation for research. Not treatment guidance.**
> Every entry is a probe or a candidate carrying a kill condition; several carry
> stage-signed liabilities; none is a recommendation. Akathisia carries a documented
> suicidality association.

## What this wing is

The **synthesis/top layer** of the akathisia program. The sibling wings produce
breadth; this wing holds the distilled, adversarially cross-graded register of the
highest-priority candidate compounds and/or pathways - with stage signs, axis
discounts, kill conditions, pre-registered floors, an experiment sequence, and the
program's own criteria machinery made **deterministic and executable**.

Provenance of the seed: the `oe-convos/convos/akathisia-topn-sackett` thread
(14 turns, OpenEvidence model profile `sackett`, closed 2026-10-18 by mutual
wind-down; zero 403s). The register froze there as **v2.1 - an audit-corrected
research register, not a validated ranked portfolio**: "a map of missing
instruments and discriminating experiments, not a computed hierarchy of
mechanisms."

## Why it exists (the audit that justifies it)

The seed thread's closing audit withdrew its own numerical ranking and
weighting-invariance claims because **no executable model stood behind them**.
This wing is the fix: every coefficient is explicit, pre-registered, and marked
provisional; every score is computed by `tools/score.mjs` (no agent writes a
score, ever); every entry carries provenance (turn + article id); every death in
the kill ledger is tagged with one of four kinds:

> **invalid discriminator | unavailable dataset | unselected compound | falsified
> biological hypothesis** - never interchangeable.

## Relationship to the sibling wings (one-way firewall)

| Wing | What it holds | Relationship |
|---|---|---|
| `akathisia\akapath` | 1,225 pathway records, deterministic scores | upstream supply; may be ingested ONLY via its `EXPORT.json` and only AFTER the anchor pass (below) |
| `akathisia\vendor-analysis` (+ Desktop handoff snapshot) | 242 gray-market compounds, pathway graphs, rank v1-v4 / MPR | upstream supply, same gate |
| `akathisia\cureallaka` (+ akafp folded in) | corpus, Observatory, fingerprint ledger (902 rows) | canonical core; counts-only, never ranked here |
| `akasynth` | literature-only mechanism models | upstream hypotheses, `origin:`-tagged, no scoring advantage |
| `akathisia\<archive>\oe-convos\convos\*` | closed OE threads (a2a, summit, tardive-acute, dual-origin, urge-output, terror-entrapment, depleter-paradox, gray-market, camp-cassette, d1d2, nac-core-shell, apap-tardive, topn) | seed provenance for this wing's register |

Nothing in this wing writes into any sibling repo. Promotion of any hypothesis
into a registry is a **human-only** call.

## Layout

```
akalist/
  README.md                  this file
  schema/entry.schema.json   the per-entry record format (incl. the worsening_mirror field)
  schema/criteria.md         the frozen v2.1 criteria machinery (the spec)
  data/params.json           pre-registered coefficients (status: provisional-until-anchored)
  data/register-v2.1.json    the frozen register (11 seated + 1 folded record + gaps + instruments
                             + kill ledger + flags + misses + triggers + the seeded worsening mirror)
  data/anchors.json          calibration anchors (status: PENDING-CALIBRATION)
  data/akawors/              the WORSENING register lane (spec v0; re-trigger side owner-gated, nothing run;
                             culprit side INGESTED as a gated substrate - see below)
  tools/score.mjs            deterministic criteria engine (fail-loud)
  tools/ingest-vendor-v2.mjs deterministic culprit-register ingestion (gated; --check idempotence)
  tools/build-html.mjs       generates viewer/index.html from data + scores
  tools/test-score.mjs       self-tests (engine, viewer fidelity, protection-cap, fail-loud,
                             worsens view, culprit substrate, ingestion idempotence)
  viewer/index.html          generated static viewer (no dependencies, no server;
                             sort/filter incl. the explicit worsens chips/rank-stability
                             chips/relationship map/worsening mirror/culprit substrate,
                             view state in the URL hash, no-JS fallback intact)
  oe-convos/README.md        the wing's own conversation lane (conventions; no asks without maintainer authorization)
  EXPORT.json                wing-export/v1 manifest (draft), written by tools/export-manifest.mjs (--check)
  .gitignore                 OS junk, test temp files, and the patient-derived episode outputs (below)
```

## Repository

Since 2026-12-11 this folder is `<home>\akathisia\akalist`, a standalone local git repository
(branch `main`). It was `<work>\akalist` from 2026-10-21, and before that
`<archive>\akalist`; the sibling wings moved with it. The maintainer ruled that an OE-seeded register may
live in a wing as model-recall content, as akagen's ensemble ledger does. Its PROGRAM.json entry is drafted in
cureallaka but not committed. It has no remote yet.

- **Not tracked, on purpose:** every `episodes-*.jsonl` under `data/akawors/` (today the pilot, dry-run and
  incident outputs). They carry per-author refs and patient excerpts of up to 12 words; the incident set
  holds 898 of cureallaka's working-set user hashes (`tools/check_no_user_hashes.py`). They stay on this
  machine and are regenerated by `tools/extract-episodes-*.mjs`. Their counts, contrasts and run records hold no
  refs and are tracked.
- **Byte-safe config:** `core.autocrlf=false`, `core.longpaths=true`. The viewer and the culprit register are
  byte-checked by `tools/test-score.mjs` and `--check`, so never let git rewrite line endings.
- **Before any remote:** run cureallaka's `tools/check_no_user_hashes.py` and
  `evaluation/gates/gate_privacy.py --target <this folder>/data` (its default walk skips `data/`). On
  2026-10-21 the tracked tree had no user hashes; the privacy gate's only blocks were `name` keys holding
  compound, axis and experiment names.

## The worsening register lane (data/akawors/)

Two registers live here, deliberately not conflated (construction orders differ):

1. **Culprit register** (class/compound level: which agents cause/worsen, per
   stage): built by INGESTION, not generation. **Status: ingested 2026-10-18,
   extended 2026-10-19**
   (`data/akawors/culprit-register.json`, schema `akawors-culprit/v0`, written
   by `tools/ingest-vendor-v2.mjs`): the vendor-analysis **akathisia-v2.1**
   119-record batch (119 × 4-state evidence-status matrix — **evidence-typed,
   not role-typed**: the 2026-10-14 amendment removed every role/direction
   enum, so the substrate records what is documented per state and asserts no
   verdict; the handoff snapshot directory is no longer on disk, so the batch is
   carried through verbatim and cross-checked field-by-field against the batch's
   surviving serialization), the akafp exposure-lane negatives appended verbatim
   (with the A4 ceiling and the K3 indication-confound attached), the
   **cureallaka-atlas-surfaces row** (owner-authorized 2026-10-18: three
   corpus-derived surfaces — per-agent dechallenge/rechallenge directions +
   rechallenge flags from atlas case_series, interventions negative-class rates
   n≥25, exposure-lane worsened rows — as ONE counts-only pointer row with
   A4/K3/dechallenge-fragility flags, reported_suspicion role, UNDERPOWERED
   throughout), and FAERS Evans-flagged RORs as **per-compound pointer rows**
   (9 rows, added 2026-10-19, from the fold-in HANDOFF LOG-003 record; signal≠effect
   caveat on every row). The MPR
   risk-side ladders are recorded as NOT-LOADED (their file is absent on
   disk). The help register's `worsening_mirror` field (14 seeded claims
   across 7 entries, each with evidence class + confound flags) is the
   register's seed; it renders in the viewer's "Worsening mirror" section and
   feeds no help-register score. The substrate is **gated**:
   `gated-substrate-pending-calibration` — wired into the viewer's "Culprit
   substrate" section, used for nothing corpus-scale until the calibration
   gate passes.
2. **Re-trigger register** (episode level, the non-obvious agents: kratom, GLP-1,
   phenibut, alcohol...): built by the NEW corpus extraction pass specified in
   `data/akawors/retrigger-pass-spec-v0.md`. **Status: PILOT + INCIDENT ARM RUN 2026-10-19**
   (owner-authorized; §7.1 dry run + §7.2/§7.3 pilot + §7.4 incident arm;
   run log `data/akawors/retrigger-run-log.md`): 141 episode records
   (`data/akawors/retrigger/episodes-pilot.jsonl`, schema `akawors-episode/v0`)
   extracted by a conservative deterministic lexer (no LLM in the write path;
   specificity over recall; uncertainty kept as data), all 8 spec gates
   enforced (privacy/schema/lexicon/role/dedup/threshold/contagion/no-ranking).
   Unit = episode; the discriminating structure is the within-person
   cross-episode contrast (episode 1 trigger vs episode 2 trigger in the same
   nervous system), which cancels the person-level reporting bias that drowns the
   obvious agents in the exposure-lane ceiling (W = 0.88-1.0 even for sugar). Its
   new axis: transmitter-handle (class T) vs state-displacement (class S)
   triggers, pre-declared in `agent-lexicon-v0.json` with a pre-registered
   prediction (AW-P1) — recorded DIRECTION-READ-ONLY (the §7.4 incident arm ran
   2026-10-19 as a co-occurrence proxy carrying the A4 ceiling: incident-side
   S share 0.044 vs re-trigger-side 0.99, direction consistent with the
   sensitized-substrate prediction at proxy strength only; a clean test needs
   the §9 OE grading or a narrated-causation pass).
   Construction order: corpus-generates, OE-grades - the inverse of the help
   register. Everything UNDERPOWERED; no ranking; the culprit register's
   calibration gate is unchanged. **Privacy status:** the formal gate passes
   with 0 blockers on the §7.4 incident outputs (HMAC-canonical opaque refs);
   on the PILOT outputs it reports 3 blockers (raw FB/Reddit ids in the ref
   scheme) — the pilot outputs stand as the honest record, regeneration is an
   maintainer decision, and no pilot record may be quoted with its refs until then.

Standing confounds carried on every worsening claim (the program's audit
history): indication-confounded (K3), ascertainment-biased,
co-medication-confounded, masking-inversion, relief-base-inversion (A9),
contagion-suspect.

## The calibration gate (prerequisite for any corpus-scale use)

The criteria machinery was co-evolved in one thread with one model profile and has
**never been calibrated**. Before it re-ranks akapath's 1,225 records or the
vendor 119, it must reproduce known anchors (see `data/anchors.json`): the
haloperidol 57% > risperidone 20% > aripiprazole 18.2% ordering; nadolol must NOT
relieve (BBB); propranolol LOWERS; biperiden no-call; caffeine-class treated as
control-in-corpus. The MPR v1 lesson (rho 0.464 below its pre-committed 0.5 floor
-> spec v2 + full recalibration, both reports kept) is the standing precedent:
**any parameter change after seeing results forces a spec bump and a full
recalibration with both reports preserved.**

## How to run

```
node tools/test-score.mjs       # self-tests (must pass before anything else)
node tools/score.mjs            # writes data/scores.json (3 vectors x protection on/off)
node tools/build-html.mjs       # regenerates viewer/index.html
```

Node >= 18, zero dependencies.

## Status

- Register: **v2.1 frozen** (audit-corrected; research register, not a ranked
  portfolio) + **worsening mirror seeded** (14 claims / 7 entries; renders in the
  viewer; the liability column is queryable via the viewer's explicit
  worsens / may-worsen / state-contingent filter chips).
- Engine: **skeleton with pre-registered provisional coefficients**; all outputs
  are labeled provisional-until-anchored; self-tests green (14 tests).
- Worsening lane: re-trigger register **PILOT + INCIDENT ARM RUN 2026-10-19**
  (§7.1/§7.2/§7.3 + §7.4 incident arm at proxy strength; AW-P1
  direction-read-only; run log `data/akawors/retrigger-run-log.md`;
  formal privacy gate: 0 blockers on incident outputs, 3 blockers recorded on
  the pilot outputs — id scheme, regeneration is a maintainer decision);
  culprit register **ingested as a gated substrate and extended 2026-10-19**
  (119 vendor-v2.1 carry-through records + akafp exposure row +
  cureallaka-atlas-surfaces row + 9 FAERS per-compound pointer rows;
  deterministic `--check`; viewer "Culprit substrate" section; used for nothing
  corpus-scale until the calibration pass).
- Corpus ingestion (help register): **gated** behind the calibration pass.
- Conversation lane: `oe-convos/` - fresh threads only; sackett default; snow for
  heavy verification turns (exposure-base checks, meta-analysis number checks,
  provenance hunts - the failure classes the seed audit actually caught).
  The OE grading thread (topics-queue item 0) is UNBLOCKED for the pilot
  outputs and stays ordered AFTER §7.4's incident arm for any final grading.
