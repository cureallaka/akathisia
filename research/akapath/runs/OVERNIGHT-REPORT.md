# Overnight report — OpenEvidence citation repair + hypothesis generation

Date: 2026-08-29 (overnight run). Working directory: `<work>\akapath` (confirmed
with pwd before any work). Nobody was awake to ask questions; every unilateral decision is
listed in §6.

---

## 1. OE health at start; did the OE pass run?

`oe_health` at preflight: **healthy: true, extension_connected: true** (daemon up, port 8787,
uptime ~29 min, 18 requests served, 0 errored, `ask_min_interval_ms: 1000`). The OE pass
therefore ran in full. Post-run health (after all 35 asks): still healthy, 0 relay errors,
35 asks in the last hour.

## 2. cite-oe — what it did

Tool: `tools/cite-oe.mjs` (registered as `npm run cite-oe`). One OE ask per **pathway**, never
per claim; targets ranked by `gain = composite × (claimed_tier_weight − evidence_strength)`;
queue checkpointed to `runs/cite-oe-queue.json` after every single ask; OE answer bodies never
pulled into context — citations harvested from the artifact JSON (`runs/cite-oe-artifacts/`).

| Metric | Value |
|---|---|
| Pathways attempted | 25 (of 1,059 eligible; `--limit` default 25) |
| Citations attached | 25 (one best gate-passing citation per pathway, at `backfilled`) |
| OE asks spent | 25 |
| OE citations returned across asks | 227 |
| Gate-1 passers | 209 |
| Gate-1 rejections | 7 (5 `crossref_error`, 1 `crossref_not_found`, 1 `crossref_candidate`) |
| Citations without a PMID in artifact | 11 (dropped, not gated) |
| Score movement caused | **zero** — everything attached at `backfilled`, which the scorer ignores |

Gate 1 = PubMed existence via `fetchSummaries` + `classify()` title match ≥ 0.5 + Crossref
`validated`. Gate 2 = no lexical bar; auditability via exact question + OE article id in
`source_note`. `provenance.grounding` untouched (still `parametric_recall`); every touched
record gained `cite-oe` in `provenance.enriched_by`.

The probe held up in production: ask #5 (the exact claim cite-backfill could not retrieve)
returned Volkow 2008, PMID 18716203, and it attached with title similarity 1.0.

## 3. THE PROMOTION PREVIEW — read this first

`runs/cite-oe-promotion-preview.json`. **Counterfactual only — nothing was written.** It
computes what would change if every `backfilled` citation were `verified`:

- **37 records carry backfilled citations** (41 citations: 27 on records touched by cite-oe
  tonight — 25 attached this run + 2 earlier backfills on those same records — and 14 from
  earlier cite-backfill-era runs on untouched records).
- **All 37 would leave the 0.05 evidence_strength floor.** None would stay.
- New evidence_strength distribution: **0.85 × 30** (rct_human_adjacent), **1.00 × 1**
  (rct_human_akathisia: mandatory-antipsychotic-maintenance-akathisia-strategy),
  **0.55 × 2** (case_series_human), **0.25 × 4** (animal_adjacent).
- **Corpus translational_readiness total: 59.2 → 976.1 (~16×).**
- Top movers: cross-taper-to-low-affinity-d2-agent +43.1, dose-reduction-of-causative-agent
  +41.9, dopaminergic-polypharmacy-burden-audit +39.6, htr2a-gain-amplifier-family-rule +37.5,
  sleep-deprivation-striatal-dopamine-threshold-lowering +35.2.
- **Head of the translational_readiness ranking:** 10 enter (habit-reversal-competing-response-
  training, iron-repletion-ferritin-deficiency, sv2a-binding-release-probability-limitation,
  grm2-grm3-presynaptic-activation, grm4-positive-allosteric-modulation,
  kappa-opioid-receptor-antagonism, riluzole-presynaptic-glutamate-release-reduction,
  faah-inhibition-anandamide-elevation, endocannabinoid-system-modulation,
  aerobic-exercise-endocannabinoid-elevation) and 10 exit (evening-melanopsin-light-avoidance,
  complement-mediated-synaptic-pruning, scfa-ffar2-ffar3-signalling,
  multi-agent-deprescribing-sequencing, lc-striatal-adaptive-gain-explore-exploit,
  liquid-compounded-microtapering, akathisia-emergent-suicidality-safety-protocol,
  presynaptic-dopamine-supply-net-direction-audit, voluntary-movement-reafference-loop-closure,
  a2a-gs-arm-of-indirect-msn-camp-cassette).

Caveats attached to the preview: attachment established **existence + retrieval**, not that the
paper says what the claim asserts — nobody has read them. OE's answers themselves repeatedly
qualified the claims (e.g. clozapine-for-tardive "overstates the controlled evidence";
pimavanserin, xanomeline-trospium, pomaglumetad, mavoglurant, foliglurax narratives were
checked against their trial records and several were corrected in the direction of less
efficacy). Promotion to `verified` is exactly the one-flag decision left for the morning.

## 4. cite-oe-control — honest head-to-head

Tool: `tools/cite-oe-control.mjs` (registered as `npm run cite-oe-control`); results in
`runs/cite-oe-control-results.json`. Same population as the recall control (16 controls deduped
to **10 distinct true papers**), question built from CLAIM TEXT ONLY.

| Retrieval path | Recall on the 10 controls |
|---|---|
| PubMed query path (cite-backfill's engine), real path | **0/10 at k=8, 1/10 at k=50** |
| **OpenEvidence ask path** | **3/10** (hits at ranks 1, 4, 1; mean 10.8 citations/ask) |
| (Full original control, n=16) | 0/16 at k=8, 1/16 at k=50 |

**Honest reading: OE is ~3× the recall of the PubMed path — and still nowhere near complete.**
3/10 is far from the near-total recall the production flow would want, and it did worse on
mechanistic/review-type claims than on trial-type claims. Two further observations that matter
more than the raw number:

1. **Retrieval is broader than the citation artifact.** For at least three misses (Kapur &
   Seeman 2001 fast-off, PMID 11229973; Maini Rekdal 2019 levodopa metabolism, 31196984;
   Aston-Jones & Cohen 2005 adaptive gain, 16022602) OE's answer prose discussed the true paper
   centrally, but the paper did not appear in the machine-readable citation list we harvest
   from. OE retrieved it; the artifact dropped it. Any future tooling should know the citation
   list is a lossy view of what OE actually used.
2. **The control caught a corpus defect.** Control 3's "known true PMID" 34912127 is the
   *Nature 2022 Author Correction* to Sekar 2016, not the main paper (26814963, whose title
   matches the cited title). `verify` had passed it because containment scoring cannot
   distinguish a correction notice from the paper. OE returned 26814963. Left unchanged for
   human adjudication; documented in `review_notes` on
   `pathways/complement-mediated-synaptic-pruning.json`.

## 5a. Priority 4 outcome

All four baseline dangling slugs were **closed** by two recall-only subagents on disjoint
domain pairs (no OE access, no scores object, four individually-argued phenotype ratings,
generous census-grounded interactions, counter-argument + testable predictions filled):

| Record | Ratings (A/T/W/C) | Notes |
|---|---|---|
| `nts-baroreflex-locus-coeruleus-relay` | +2/0/+2/+1 | shared NTS→LC substrate its four neighbours pointed at; route ratings deliberately left with route records |
| `resonance-frequency-breathing-hrv-biofeedback` | +2/+1(masking_only)/+2/+2 | stationary paced-breathing practice; honours every neighbour's boundary statement |
| `symptom-locked-intermittent-autoreceptor-agonism` | −1/+2/+1/+1 | honest negative acute; answers the effector-arm record's open scheduling question, including the pramipexole half-life catch |
| `trem2-dap12-microglial-survey-restoration` | 0/+1/+1/+3 | carries the DAM paradox as counter-argument AND risk; closes ~17 neighbours' dangling references |

- **Citations: 0 PMIDs emitted** across all four records (every citation is
  `pmid: null` + `source_note`, declared inference) — 0% hallucination **by abstention**,
  which is the recall-only contract working as designed.
- **New dangling slugs opened (deliberate, 2):** `parabrachial-nucleus-interoceptive-relay`
  (sister NTS output arm) and `pulsed-autoreceptor-recovery-pharmacodynamics` (the missing
  D2S desensitisation/resensitisation scheduling-safety prerequisite).
- One transient alias collision was self-caught by a subagent and fixed by renaming *its own*
  alias (`resonance-paced baroreflex breathing`); no neighbour file was touched.
- Corpus after Priority 4: **1216/1216 valid**; `verify` clean (0 new failures; 41 backfilled
  citations correctly still unscored).

### Review / brainmap / report

- `npm run review` needed **3 attempts** (2 empty-content/transport failures — the reasoning
  field ate a 100k-token budget and the route dropped a second connection — the streaming
  client's own retry ladder recovered at max_tokens 131072). It delivered on the full
  699k-char compacted view: **22 clusters, 11 convergence points, 10 contradictions,
  6 duplicates, 8 gaps, 10 new interaction edges**. Headline finding (HIGH): D2 partial
  agonism is framed as ameliorative in one record and causative in another, receptor state
  provably inverts the sign, and **no direction-selection rule exists for partial agonism** —
  the most clinically consequential drug class in the field. Full output: `docs/BRAINMAP.md`,
  `graph/review.json`.
- **The 10 new edges were NOT applied** (`--apply` re-asks the model; its reply came back
  unparseable after transport flakiness, and 4 further requests on a reply lottery for 10
  additive edges was not worth the metered budget at 5 a.m.). A morning
  `npm run review -- --apply` lands them. Decision logged in §6.
- `npm run brainmap`: 1216 pathways, 1320 targets, 37 loci, 18,046 edges →
  `graph/brainmap.html` (2 dangling targets shown, the two deliberate new slugs).
- `npm run report` (deterministic): `docs/FINDINGS.md` rewritten — 1216 pathways,
  42 flat-restorative; citation audit: 24 ever claimed a PMID, 8 failed initial verify
  (5 repaired, 3 retracted), 16 live verified.

## 7. The single pathway most worth testing — and why

**`resonance-frequency-breathing-hrv-biofeedback`** — specifically the within-patient crossover
of resonance-frequency (~0.1 Hz) versus matched-duration non-resonance slow breathing, with
beat-to-beat baroreflex loading (sequence-method BRS, 0.1 Hz HF power) and pupil-based LC
proxies as mediators.

Why this one over flashier candidates: it is the only pathway in the corpus that is testable
this week with a chest strap and a BARS rater, at zero pharmacological risk, in a population
(antipsychotic-treated) where every drug lever carries tardive or relapse downside. It is also
the experiment that adjudicates an entire family at once: the newly written
`nts-baroreflex-locus-coeruleus-relay` record is the single substrate over which resonance
breathing, locomotor-respiratory coupling, carotid baroreflex activation and the baroreflex arm
of beta-blockade all claim their benefit — and the corpus's own counter-argument is that the
effect may be attention/expectancy/vagal-chemosensory-mediated instead. If symptom change
tracks baroreflex-loading amplitude in the resonance arm only, route selection becomes
mechanistic rather than fashionable; if it does not, a whole family's attribution collapses
cheaply, which is equally valuable. Runner-up, from tonight's retrieval work:
`sleep-deprivation-striatal-dopamine-threshold-lowering` — its Volkow 2008 anchor (PMID
18716203) is now attached, and the prediction "poor sleep in the first two weeks of
antipsychotic exposure predicts acute akathisia onset" is a pure cohort question.

## 6. Decisions made unilaterally (nobody was awake)

1. **Alias adjudication (9 pre-existing check failures).** The overnight contract required
   `npm run check` green, but baseline was 1203/1212 with 9 alias-key collisions. Resolved by
   *removal only* of the duplicate alias string from the record where it was least
   load-bearing (generic umbrella records lose specific-identity duplicates; no alias invented
   or renamed). Every removal is enumerated in `runs/fix-aliases.mjs` with rationale, and in
   `review_notes` on each touched record. A reviewer may re-adjudicate.
2. **One citation per entry, not all passers.** 209 candidates passed gate 1; only the single
   best (highest title similarity, artifact order as tiebreak) was attached per entry, to keep
   the diff minimal and the promotion decision clean. All passers remain in the queue/artifacts.
3. **Stored citation title = PubMed's actual title**, not OE's rendered title (OE's version
   stays in the artifact; PubMed is the stored truth).
4. **Question template fixed** to `What is the evidence that <claim>?` with the mechanism
   vocabulary verbatim — deterministic, auditable, and stored in both the queue and every
   `source_note`.
5. **Preview scope = all backfilled citations**, split by tool (cite-oe vs earlier), not just
   tonight's 25 — the morning decision covers all 41; the split is in the JSON.
6. **Nothing was promoted to verified.** `verify` was checked first and confirmed to skip
   `backfilled` (it never auto-promotes); nothing was run that could flip states.
7. **The 34912127 correction-notice mis-anchor was documented, not repaired** — changing a
   verified citation's PMID is a data decision for the maintainer, and the fix is one edit away.
8. **Control population** deduped by true PMID (16 → 10 distinct papers) to make the
   head-to-head a fair same-paper comparison; strict recall is reported against the recorded
   control PMIDs, with the retrieval-vs-artifact nuance in §4.
9. **Ask pacing:** ≥15 s of added delay between serialized OE asks on top of the relay's own
   1 s throttle; 35 asks total, zero relay errors, no retries needed, no fan-out ever.
10. **Priority 4 via two subagents (2 slugs each) on disjoint domains** rather than four
    subagents or the generate script — the 4 slugs span 4 domains, and pairing them halves the
    request spend while keeping domain disjointness; generation stayed recall-only and
    script-gated (`npm run check`).
11. **cite-backfill left untouched**, as instructed — it stands as the negative result.
    its full analysis; the second (apply) run's reply could not be parsed after transport
    failures. Rather than spend more metered requests on a retry lottery for 10 additive
    edges, the skip was documented and the morning one-command path is
    `npm run review -- --apply`.
14. **`npm run verify` left backfilled state untouched** (verified first that verify.mjs skips
    `backfilled` by design); the 41 backfilled citations remain score-neutral through every
    downstream pass tonight.

## 7. The single pathway most worth testing — see §7 above (finalised after Priority 4)

## 8. Commit chain

Baseline alias fixes → cite-oe tool → pass 1–10 → full production pass + preview → control →
docs → (Priority 4 commits). `npm run check` green (1212/1212) from the first commit onward;
`npm run doctor` green (with `OPENROUTER_API_KEY` exported from the user-scope environment —
the harness process does not inherit user-scope variables; noted for future runs).
