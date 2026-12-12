# akawors re-trigger extraction pass — spec v0 (for maintainer review; NOTHING RUNS until approved)

> **Status: PARTIALLY RUN as of 2026-10-19 — see the run log below.** The original
> header is preserved verbatim below. The maintainer's 2026-10-18 "Complete the
> recommended sequence" (memo `memo-akawors-worsening-list.md` next-action 2)
> authorized §7.1 (dry run) and, contingent on its pass, §7.2/§7.3. What has
> actually run, what it produced, and every deviation is recorded in
> `data/akawors/retrigger-run-log.md`. Nothing below this block was edited.

> **Status: DRAFT SPEC — NOT APPROVED, NOT RUN.** This document specifies a corpus
> extraction pass over the akathisia patient communities (cureallaka working set v2;
> thought-experiments FB + Reddit corpora). It does not authorize execution. The
> maintainer decides whether, when, and in what order any of it runs. Every number this
> pass would produce is hypothesis-lane, narrative-tier, UNDERPOWERED unless it
> clears cureallaka's reporting thresholds (≥500 distinct users bounded, ≥5,000
> pooled; four-class denominators; UNDERPOWERED lane below that).

> **HYPOTHESIS LANE. Hypothesis-generation for research. Not treatment guidance.**
> Akathisia carries a documented suicidality association.

## 0. Why this pass exists (the construction-order argument)

The help register (akalist) was built OE-thread-first because the corpus cannot
rank treatments (relief-majority is non-specific: akafp leave-one-out base 0.691;
gabapentin exactly at base; the A1 sedation collapse showed the corpus cannot
separate pharmacology from generic soothing). **The worsening question is the
opposite**: the corpus is an 11,795-user observational pharmacovigilance dataset
with denominators, dechallenge/rechallenge coding, and a built re-trigger ledger —
it is the only akathisia-specific observational base that exists anywhere. Model
recall has measured precision 22.5% strict (9/40, Wilson CI [12.3%, 37.5%]) on
this program's own backfill audit. So: **corpus-generates, OE-grades** — the
inverse of the help register's order.

This pass extracts the corpus side. The OE grading thread (sackett; snow for
verification turns) is a SEPARATE, later, owner-gated step — see §9.

## 1. The two registers this pass must not conflate

The "worsening" question splits into two objects with different construction
orders and different evidence bases:

| | **Culprit register** (class/compound level) | **Re-trigger register** (episode level, non-obvious agents) |
|---|---|---|
| Question | Which drug classes/compounds cause or worsen akathisia, per stage? | Which agents re-ignite akathisia in people who had already resolved? |
| Evidence base | vendor-analysis akathisia-v2 119-record batch; akafp exposure lane; FAERS RORs; MPR risk-side ladders; akalist `worsening_mirror` (seeded) | the healed→re-ignited episode ledger (retrigger_ledger.json; HB-02/03/45/47) |
| Construction | INGESTION + schema unification (no generation needed) | NEW extraction pass (this spec) |
| OE role | none required for ingestion; one grading thread later | one grading thread later, mechanism-first |
| Key confound | indication-confounding (K3: ondansetron matched metoclopramide's worsening profile — 5-HT3, not D2) | attribution-to-newest-drug bias; co-medication; contagion |
| Unit | compound × stage × role | episode (per-author, per-platform), within-person cross-episode contrast |

This spec covers #2 (the re-trigger register). The culprit register is a wiring
task (ingest the v2 batch behind the same calibration gate as everything else) and
is specified in §8 only as an interface, not a work plan.

## 2. What already exists on disk (read-only inventory; nothing re-derived)

- `thought-experiments/analysis/retrigger_ledger.json` — the pilot ledger:
  122,486 docs scanned; agent_counts kratom 275 / stimulant 128 / pristiq 33 /
  glp1 13 (doc-mention level, NOT episodes); **episode-level dedup: kratom 37
  doc-episodes / 7 authors; GLP-1 4 authors; stimulants 4 authors; pristiq 1
  author**; healed_and_retrigger_docs_any_agent = 211. One author (74b7598165c4)
  dominates the kratom class — the author-level count is the honest one.
- `thought-experiments/docs/attribution-analysis.md` §5/§9 — re-trigger and
  cheapest-probe sections (glp1/kratom/stimulant; ferritin/CRP shared probe).
- `thought-experiments/analysis/phenom_*` — the phenomenology instruments the
  episode coding should inherit (relief-shape, referent-stability, loop channels).
- `thought-experiments/docs/hypothesis_backlog.csv` — HB-02 (rechallenge
  reproduces above base; latency shortens, recovery lengthens with episode count
  — kindling), HB-03/45/47 (cross-class retriggering; ≥12/37 kratom episodes
  citing 5–10-year symptom-free intervals before the retrigger), HB-04 (dose-RATE
  predicts onset better than dose level), HB-08 (reinstatement bifurcates
  etiology: rescues withdrawal-caused, fails drug-caused), HB-09 (ferritin <30–50
  interacts with D2 blockade), HB-13 (benzo rescue is masking, not treatment),
  HB-52 (recovery-duration distribution is cohort-conditioned).
- `cureallaka` per-user aggregates (counts-only; access via its own gates).
- `vendor-analysis` akathisia-v2 records (119 compounds, 4-state matrix, roles
  schema) — the culprit register's substrate.
- akalist `worsening_mirror` — 14 stage-signed claims already seeded from the
  help register's liability fields, each with evidence class and confound flags.

**Maintainer ruling carried (2026-09-25): mechanism rankings from forum counts are
barred.** This pass produces observations with labeled mechanism hypotheses,
never scored mechanism rankings. HB-05/HB-12/HB-32 were retired for exactly this.

## 3. The unit of analysis and the within-person contrast

**Unit = episode**, not post, not patient. An episode is one author's narrated
akathisia bout with: onset trigger, agent exposure at onset, healed-context
(yes/no/partial), re-ignition event (yes/no), latency from resolution to
re-ignition, per-episode severity curve, dechallenge/rechallenge direction,
co-medication at onset, and (where narrated) dose-trajectory shape.

The register's discriminating structure is the **within-person cross-episode
contrast**: for authors with ≥2 episodes, episode 1's trigger vs episode 2's
trigger in the same nervous system. This contrast cancels person-level reporting
bias — the same property that makes the reinstatement bifurcation (HB-08)
informative and that made the corpus's rechallenge data usable at all. The
non-obvious agents (kratom, GLP-1, phenibut) survive as signals *because* of this
conditioning while the obvious ones (antipsychotics, SSRIs) drown in the
exposure-lane ceiling (W≈0.88–1.0 even for sugar — akafp A4).

Pre-registered prediction (testable on extraction alone, no OE needed): in
within-person episode pairs, the re-trigger agent distribution differs from the
incident-trigger distribution — specifically, re-triggers over-represent
agents with **no primary transmitter handle at the lesion** (see §5) relative to
first-episode triggers. If the distributions do NOT differ, the "sensitized
substrate vs naive substrate" reading loses its observational support and the
re-trigger register collapses into the culprit register. This is the pass's
single most discriminating output and it is cheap.

## 4. Episode schema (one JSON per episode; deterministic extraction)

```
{
  "schema": "akawors-episode/v0",
  "episode_id": "<opaque ref>",            // pseudonymous; resolves via cureallaka's id system only
  "platform": "fb|reddit",
  "author_ref": "<opaque, platform-scoped>",
  "episode_index_within_author": 1,        // 1 = first narrated episode
  "onset": {
    "mode": "M1|M2|M3|unclassifiable",     // attribution-analysis §2 modes (M3 = late onset on stable dose)
    "trigger_agent": "<token>",            // normalized agent token (lexicon below)
    "trigger_agent_role": "reported_suspicion",   // ALWAYS this value; never "causation"
    "attribution_confidence": "explicit|inferred|unclear",
    "co_medication_at_onset": ["<token>"], // mandatory field; empty array is data, not omission
    "dose_trajectory_shape": "na|constant|titration-up|taper-down|reinstatement|bolus",
    "dose_rate_narrated": "na|slow|fast",  // HB-04: titration speed over dose level
  },
  "prior_state": {
    "healed_context": "healed|partial|active|unspecified",
    "resolution_latency_narrated": "na|<free text>",
    "episode_free_interval_narrated": "na|<months/years free text>",
    "prior_episode_trigger_same_agent": true|false|null,
  },
  "retrigger": {
    "is_retrigger_event": true|false,
    "agent": "<token>",
    "latency_to_reignite_narrated": "na|<free text>",
    "severity_vs_prior": "worse|same|milder|unspecified",   // the Zepbound 'worse than the first time' datum class
    "dechallenge_direction": "improved|worsened|no_change|not_stated",
    "rechallenge_attempted": true|false|null,
    "rechallenge_outcome": "na|reproduced|worsened|tolerated|not_stated",
  },
  "phenomenology": {                        // inherited from phenom_counts instruments
    "channels_present": ["motor","subjective","terror","entrapment","loop","veh_urge"],
    "si_marker_present": true|false|null,  // audited lexicons only; never re-lexiconed ad hoc
  },
  "extraction": {
    "doc_ids": ["<opaque>"],
    "excerpt_refs": ["<opaque>"],          // ≤12-word cuts only; privacy gate applies
    "extractor_model": "<model id + version>",
    "extraction_revision": 1,
  },
  "provenance": { "corpus": "thought-experiments|cureallaka", "extraction_run": "<run id>" }
}
```

Hard fields (refuse to write without them): episode_id, platform, author_ref,
onset.mode ∈ lexicon, attribution_confidence, co_medication_at_onset (may be
empty but must exist), healed_context. Soft fields default "na"/null and are
reported as missing-rates in the run summary.

**Role discipline**: `trigger_agent_role` is ALWAYS `reported_suspicion` — the
author's own attribution, never the engine's. Role ≠ validated causation
(depleter-paradox thread generalizable). Any row where the extractor upgrades
role beyond reported_suspicion is a spec violation; the gate rejects it.

## 5. Agent lexicon: two classes, pre-declared (the register's new axis)

The axis the help register lacks: **transmitter-handle-at-lesion vs
state-displacement re-trigger**. Pre-declared before extraction (no peeking):

- **Class T (transmitter-handle):** agents whose primary known pharmacology acts
  at the striatal/mesolimbic transmitter systems the program's mechanism arms
  already cover (D2 antagonists, SSRIs/SNRIs, VMAT2 depleters, stimulants,
  antipsychotics, benzos, gabapentinoids...). These are the culprit register's
  home turf.
- **Class S (state-displacement / non-obvious):** agents with no primary
  transmitter handle at the lesion, plausibly acting via state variables (HPA
  load, sleep architecture, metabolic/iron dynamics, dose-rate kinetics):
  **GLP-1 RAs, kratom (at low doses / for pain), phenibut, alcohol, corticosteroids,
  hormonal therapy, montelukast, isotretinoin, finasteride** — plus the corpus's
  own folk triggers (dietary change, sugar, weight loss) as a SEPARATE
  folk-trigger class, not pharmacology.

Pre-assignment is deliberately coarse and contestable; the OE grading thread may
reassign, but the extraction itself must record the pre-assignment and never let
the extractor reassign at write time. Ambiguity is data: agents the two graders
disagree on get a `class_disputed: true` flag rather than a forced call (the t5
forced-direction flaw, fixed at the schema level).

**Folk-trigger hygiene (A9 inversion hazard):** the corpus's largest relief signal
is "dietary change" (212+/7−) — generic lifestyle-improvement bias will
contaminate any relapse narrative that mentions diet, sugar, or alcohol. Class-S
folk triggers therefore never pool with pharmacological agents in any count; they
carry `folk_trigger: true` and are analyzed only as within-person contrast pairs.

## 6. Gates (fail-loud; the pass's own CI)

1. **Privacy gate first.** No raw ids, no verbatim quotes >12 words, no salts.
   Excerpts are opaque-ref-resolvable only inside cureallaka. Any output file
   failing the structural privacy scan kills the run (akagrid's no-override rule).
2. **Schema gate.** Every episode record validates against the v0 schema; a
   failing write is reverted, not logged-and-continued.
3. **Lexicon gate.** Agent tokens must resolve to the pre-declared lexicon; an
   unresolved token routes to `lexicon_gaps` in the run summary (it becomes queue
   item for the NEXT pass, never an ad-hoc category).
4. **Role gate.** `trigger_agent_role` must be `reported_suspicion` everywhere.
5. **Author-dedup gate.** Any per-class headline count is author-deduplicated
   within platform; doc-episode counts are reported alongside but never
   headline. Cross-platform author merge is NOT attempted (cureallaka owns the
   user-level unit; this pass stays platform-scoped).
6. **Threshold gate.** Any per-class rate below cureallaka's thresholds ships in
   the UNDERPOWERED lane with four-class denominators and no ranking. Expected:
   nearly everything in this pass is UNDERPOWERED. That is fine; it is the lane
   the corpus actually supports.
7. **Contagion/change-point gate.** For any agent with a media notoriety
   predecessor (GLP-1 is the canonical case), the run records the earliest
   narrative date and the label/press-arrival date; narratives before label
   arrival are the validation set, narratives after are the sensitive-but-
   low-specificity set (gray-market thread's change-point spec, imported).
8. **No-ranking gate.** The pass produces counts, contrasts, and schema'd
   episodes. It produces no composite score, no ranking, no mechanism-ranking.
   The OE grading thread does the grading; the corpus pass does the observing.

## 7. Run plan (once approved; smallest first)

- **7.1 Dry run (n=30 docs, kratom class only).** Extractor prompt v0, schema
  gate, role gate, dedup gate exercised. Output: a run record + a defect list.
  No aggregate output published.
- **7.2 Pilot pass (the existing ledger's agents only: kratom, GLP-1, stimulant,
  pristiq + phenibut/alcohol/hormone mention-sweeps).** Full episode extraction
  over the 211 healed∧retrigger docs + agent-sweep expansion. Outputs:
  episodes.jsonl, per-class author-dedup counts, within-person episode-pair
  contrast table, missing-rates report, lexicon-gaps report.
- **7.3 The §3 prediction test.** Re-trigger vs incident-trigger distribution
  contrast (T vs S class over-representation), with CIs. UNDERPOWERED lane
  regardless; the point is the direction and the discriminating shape, not
  significance.
- **7.4 (Optional, owner-gated)** incident-trigger side pass for the comparison
  arm — this touches cureallaka's aggregates and needs its own access decision.

Where it runs: akagrid lane (deterministic scripts; extractor model behind the
one-way firewall; "GPU compute is for non-LLM purposes only" — the extraction
LLM call is the parser, never trained on corpus). Outputs land in
`akalist/data/akawors/` (this wing owns the register; the corpus stays in
cureallaka/thought-experiments).

## 8. Culprit-register interface (wiring, not this pass)

> **2026-10-18 WIRED-AS-SPECIFIED CORRECTION.** This section originally named
> "the roles schema {causes, worsens, candidate_treatment,
> possible_contributor, mechanistic_probe, none_found, uncertain} as the target
> vocabulary." The actual batch is **akathisia-v2.1**: the 2026-10-14 amendment
> (`vendor-analysis/pathways/AKATHISIA_SCHEMA_V2_REGISTRATION.md`, amendment
> section A2) removed every role/direction/verdict enum — v2's per-state `role`
> became the epistemic-only `evidence_status` (documented · insufficient ·
> studied_not_found · conflicting · not_studied). The culprit register is
> therefore **evidence-typed, not role-typed**: it records what is documented
> per state and asserts no verdict that a compound causes/worsens akathisia.
> Signs live only in the seeded `worsening_mirror` claims and the re-trigger
> lexicon; the substrate never manufactures new ones. The correction also
> honors the maintainer's original reason for the amendment (v1's fixed categories
> forced a direction on every compound — the t5 flaw this spec's own gates
> exist to prevent).

The akalist `worsening_mirror` (14 seeded claims) is the class-level seed.
Ingestion status:

- **DONE (2026-10-18, `tools/ingest-vendor-v2.mjs`):** the vendor
  akathisia-v2.1 batch — 119 records × 4-state evidence-status matrix, no
  verdict enums — is ingested into `data/akawors/culprit-register.json`
  (schema `akawors-culprit/v0`), deterministic (`--check` byte-identical),
  fail-loud (batch manifest, per-record shape, verdict-enum ban, byte-match
  no-invention lint), written as `gated-substrate-pending-calibration`.
  Mirror joins are a declared table only (istra→a2a-antagonism,
  vmat2→vmat2-inhibition); nothing inferred. The akafp exposure-lane
  negatives are appended verbatim as one source row with the A4 ceiling
  attached; the K3 indication-confounded flag rides that row (the vendor
  slice is research-compound-only and carries zero D2-antiemetic rows).
- **NOT LOADED (recorded as such in the register's sources block):** the MPR
  risk-side ladders — the live vendor-analysis folder is absent on disk and
  the 2026-10-15 handoff snapshot carries no MPR CALIBRATION.md; the pointer
  is preserved so the coverage is honest about the gap.
- **FAERS Evans-flagged RORs** (benztropine 11.85, asenapine 70.69,
  aripiprazole 43.96...) are ingested as pointer-level provenance
  (akafp HANDOFF-2026-09-25.md LOG-003, line 989) with signal≠effect
  attached; not recomputed.

Ingestion remains gated behind the same calibration pass as everything else
in akalist (data/anchors.json still PENDING-CALIBRATION — the register is a
`gated-substrate`: written, wired into the viewer's "Culprit substrate"
section, and used for nothing corpus-scale until the gate passes). No new
mechanism claims are created at ingestion; provenance is preserved verbatim;
the `indication-confounded` flag travels with the D2-antiemetic data.

## 9. The OE grading thread (separate; owner-gated; AFTER §7.2/7.3)

One fresh thread, sackett profile, snow for verification turns. Subject: grade
the extraction's outputs — the episode-pair contrast, the T/S class assignment,
the confound structure, and whether any re-trigger agent earns a mechanism
hypothesis worth registering. Construction order: corpus-generates, OE-grades
(the inverse of the help register). The thread sees ONLY the aggregate outputs
(counts, contrasts, schema'd episodes with opaque refs) — never raw patient text,
never restricted-tier material. Its conclusions feed akawors v0.1, not akalist.

## 10. What would kill this pass's value

- If the §3 prediction contrast comes back null AND the episode-pair structure
  is too thin to re-test: the re-trigger register collapses into the culprit
  register and this spec retires honestly (the corpus cannot support the
  distinction).
- If the privacy gate cannot be satisfied at extraction scale: the pass dies
  before it runs (the 2026-10-16 audit's finding is the reason this gate is
  first, not last).
- If the OE grading thread re-imports mechanism rankings from the counts: the
  thread's output is void and the maintainer ruling stands.
