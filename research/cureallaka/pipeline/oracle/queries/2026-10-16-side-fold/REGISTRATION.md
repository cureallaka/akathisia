# Batch 2026-10-16-side-fold — pre-registration

Registered by Claude Opus 5.5 on 2026-10-16, before any query in this folder was run (COMMON
RULES 9). Designed against cureallaka `a11f6fb`; this file, the queries and the reporting code
land in one commit, and the run happens after it. Cost: $0 (no model calls; fields v0.6.0
already extracts).

## Why this batch exists

The 2026-10-16 audit of the GLM-built thought-experiments folder
(`<archive>/thought-experiments/AUDIT-2026-10-16.md`, §7.1) found four questions
that cureallaka can answer on its own fields at $0. That folder counts posts and sentences,
includes thread-scoped anonymous ids, and sits outside the program's rules, so **none of its
counts enters any test here**. Only the claims, as the audit and its `overlap.csv` state them,
are carried over, and each is restated below as a user-level question. Nothing else came across:
no quotes, no corpus refs, no pseudonyms, and no mechanism claims (maintainer ruling 2026-09-25). Only
the audit, `overlap.csv` and `docs/hypothesis_backlog.csv` were read. The folder's `data/`,
`analysis/` and `reddit-corpus/` were not opened.

| section | side-folder item | claim as audited | cureallaka question |
|---|---|---|---|
| A | HB-48, Run F | discontinuation onset is the largest mode (57% Facebook / 51% Reddit of onset narrators) | per platform, do named users with only discontinuation-onset anchors outnumber users with only initiation-onset anchors? |
| B | HB-08 | reinstatement rescues withdrawal-caused cases and fails drug-caused ones | is an improved causative-linked reinstatement more common in discontinuation-onset-only users than in initiation-onset-only users? |
| C | HB-19, HB-53 | residual arousal and insomnia outlast motor recovery | are sleep, inner-restlessness, terror and suicidality buckets more prevalent in PPW-strict than in RES? |
| D | HB-13 | benzodiazepine rescue masks rather than treats | are benzodiazepine-rescued users under-represented among the persistent? |

## Data, unit and lanes

- Rows come from `pipeline/oracle/rows.oracle_rows()`: `pipeline/atlas/features.build_rows()`
  (the atlas's only reader of profile JSON, through `pipeline/aggregate/load_profiles.py`) plus
  the classifier labels. The working set is v0.6.0 Ox/GLM, the same as every earlier batch.
- **Unit: named users** (`identity_scope == "durable"`). Thread-scoped identities are counted on
  the result's separate `anon` line and never enter a denominator, a floor or a lane.
- **Power lane:** `POWERED_BOUNDED` only when every compared denominator is at least 500 named
  users; otherwise `UNDERPOWERED`: full denominators, no ranking, no signal language. RES has 380
  users (Q-cure-PG-00c), so every B, C and D comparison will be UNDERPOWERED.
- **Lane: HYPOTHESIS.** Never a graph edge, never public, never a ranking, never an effect size.
- `min_n` 25 and alpha 0.05 throughout. Nine primaries; a Bonferroni line at 0.05/9 = 0.0056 is
  reported as a secondary line, as in the persistence contrast.
- PPW-strict and RES are copied from `Q-cure-PVR-01` and its `cohort_b`: a stopped causative
  anchor with `course = persisted_over_6_months`, versus a stopped anchor that resolved within 6
  months with no stopped anchor persisting or ongoing. Each C and D primary has a
  `completeness_min 4` twin, labelled `same direction` or `completeness-sensitive` as before.

## Primaries

| # | query | test | expected direction |
|---|---|---|---|
| 1 | A head-to-head, Facebook (`Q-cure-SF-A-fb-disconly` vs `-initonly`) | exact two-sided sign test | discontinuation-only > initiation-only |
| 2 | A head-to-head, Reddit (`Q-cure-SF-A-rd-disconly` vs `-initonly`) | exact two-sided sign test | discontinuation-only > initiation-only |
| 3 | `Q-cure-SF-B-01` | Fisher | greater (disc-only) |
| 4–7 | `Q-cure-SF-C-01` sleep · `-02` inner restlessness · `-03` terror · `-04` suicidality | Fisher | greater (PPW-strict) |
| 8 | `Q-cure-SF-D-01` benzodiazepine-family intervention, all named users | Fisher | not_less (PPW-strict) |
| 9 | `Q-cure-SF-D-02` the same, benzodiazepine-withdrawal cohort excluded from both cohorts | Fisher | not_less (PPW-strict) |

## A. Onset-mode shares by platform (HB-48)

**Fields.** `onset_context` on every causative anchor: `on_initiation_or_increase` (init),
`during_ongoing_use` (during), `on_or_after_discontinuation` (disc). Mode is stored per agent,
not per episode (side HB-50), so one user can carry several.

**Cells** (`cohort_size`, per scope all / facebook / reddit): stated (any of the three modes),
init (any), disc (any), during (any), both init and disc, init-only (init and no disc), disc-only
(disc and no init). Cells overlap and are never summed.

**Primary test.** Per platform, an exact two-sided sign test of disc-only against init-only users;
users with both are ties and drop out. The oracle cannot express "exactly one of two" as a
cohort, so `render.py` `head_to_head()` computes the test from the two registered counts with
`pipeline/oracle/stats.binom_tail` (it equals `within_user.sign_test`, which overflows past about
a thousand pairs). The verdict rule is the engine's: SUPPORTED if p < 0.05 and disc-only >
init-only; CONTRADICTED if p < 0.05 and init-only > disc-only; INCONCLUSIVE otherwise;
INSUFFICIENT below 25. The lane is POWERED_BOUNDED when disc-only + init-only is at least 500.

**What settles HB-48.** SUPPORTED on a platform means the side folder's ordering holds per user
there. CONTRADICTED means initiation onset leads. INCONCLUSIVE means parity. Either of the last
two leaves HB-48's "largest mode" unsupported on that platform.

**Secondaries.** The pooled head-to-head. The share of stated-onset users with any disc anchor,
binomial against 0.5, expected greater: the audited claim's literal form (57% / 51%).
Descriptively, the classifier's REMOVAL_WORSENED share of REMOVAL_WORSENED + ACUTE users, which is
dechallenge direction, not onset context. It is the cross-reference the audit's overlap row cites
(`phenotype_classifier/README.md`).

## B. Reinstatement direction × onset mode (HB-08)

**Cohorts.** Disc-only users versus init-only users (as in A), each restricted to users with a
causative-linked reinstatement (`dechallenge_events` type `reinstatement`, `causative_linked`
per `features.py`: the reinstated key or its family matches a causative key) whose direction is
`improved` or `worsened`.

**Primary `Q-cure-SF-B-01`.** The prevalence of an improved linked reinstatement, disc-only versus
init-only, Fisher, expected greater. A user with both an improved and a worsened reinstatement
counts as improved. That is the only expressible user-level choice, and B-02 shows how many such
(user, key) pairs exist.

**Descriptive `Q-cure-SF-B-02`.** Every direction class (improved, worsened, unchanged, mixed,
not_stated, conflicting) over (user, key) pairs. Because it is pooled, its lane is fixed
UNDERPOWERED.

**Caveats, registered now.**
1. In clinical terms, reinstating a drug whose start caused the akathisia is a rechallenge, and
   worsening is expected. The contrast is close to definitional. The informative quantities are
   the cell sizes, and how many discontinuation-onset users report a reinstatement that did not
   help.
2. A user-level predicate cannot join the reinstated key to the anchor that carries the onset
   mode. Exclusive cohorts limit the mismatch to anchors whose onset is `during_ongoing_use` or
   `not_stated`.
3. The classifier patterns are not used here, because they are defined from these same
   dechallenge directions.

## C. Four symptom buckets added to the persistence contrast (HB-19, HB-53)

**Primaries `Q-cure-SF-C-01`…`04`,** each with an `s` twin: the prevalence of the buckets
`sleep disruption`, `inner restlessness/agitation`, `terror/fear/panic` and `suicidality`
(`pipeline/aggregate/analysis2.SYMPTOM_BUCKETS`, `atlas-features/1.0.0`; regexes over the
extractor's `key_symptoms` paraphrases), PPW-strict versus RES, Fisher, expected greater.

**Reference panel `Q-cure-SF-C-R1`…`R7`** (descriptive): the seven buckets in no registered
contrast (pacing/motor movement, cognitive impairment, appetite/GI, cardiac sensations, muscle
tension/pain, depression/anhedonia, crying/emotional lability).

**Reading rule, fixed now.** RESULTS.md's persistence-contrast caution says PPW-strict users
document more, which can raise every bucket. If 5 or more of the 7 reference buckets are also
higher in PPW-strict, no C primary is read as specific to persistence. The batch is then reported
as consistent with a general documentation-volume difference, whatever its p-values.

**Not tested.** HB-53's ordering of residual channels (restlessness, then anxiety, then sleep) is
a ranking of shares among partial recoveries. cureallaka has no partial-recovery state, and
ranking is barred below the threshold.

`inner restlessness/agitation` matches `restless`, so it is expected near ceiling in both
cohorts. That is a known property of the regex, not a finding.

## D. Benzodiazepine-as-rescue, persistent vs resolved (HB-13)

**Primaries.** `Q-cure-SF-D-01`: the prevalence of any benzodiazepine-family intervention
(`class_map.FAMILIES["benzodiazepine"]`, any causative status at the time), PPW-strict versus RES,
Fisher, expected `not_less`. `Q-cure-SF-D-02`: the same with the benzodiazepine-withdrawal cohort
(`analysis2.COHORTS`) removed from both cohorts, which takes out the reinstatement-relief confound
(GATES.md). Each has an `s` twin.

**Why `not_less`.** HB-13 says rescued users progress to persistence "at the same rate". That is
an equivalence claim, which this design cannot confirm. What it can do is reject the alternative.
If benzodiazepine rescue were treatment, rescued users would sit in RES more than in PPW-strict.
So only CONTRADICTED (PPW-strict significantly lower) is informative. CONSISTENT is weak, because
documentation volume and reverse causation (persistent users try more rescues) both push PPW-strict
up.

**References** (descriptive), each with all named users (`a`) and with the benzodiazepine-withdrawal
cohort excluded (`x`): beta-blocker-family intervention (`R1`) and any intervention (`R2`).
Reading rule, fixed now: if the references are also higher in PPW-strict, any benzodiazepine
over-representation is not distinguished from rescue volume.

**Four-class tables** `Q-cure-SF-D-03` / `-03x` (descriptive): the full four-class outcome of
benzodiazepine-family interventions in each cohort. No ranking, and no test between cohorts.

## After the run

- `py -B pipeline/oracle/run.py --batch pipeline/oracle/queries/2026-10-16-side-fold`, then
  `render.py --write` (the "side fold" block of RESULTS.md and `exports/oracle-results.jsonl`),
  then `tools/export_manifest.py`.
- The hand-written reading under the block keeps to the rules above. Verdicts are reported as
  they come out, with no re-operationalisation after the fact. Any extra cut is labelled
  post-hoc and lives outside this batch.
- Nothing is promoted: no graph edge, no new export, no public output. The results inform the
  v0.8 field proposal (`pipeline/extract/V0.8-FIELD-PROPOSAL.md`) and answer the audit's HB-48
  disagreement. The side folder itself is not edited by this work.

## Query list (54)

Generated by `pipeline/oracle/make_side_fold_batch.py` (`--check` confirms the folder matches).

- A (27): `Q-cure-SF-A-{all,fb,rd}-{stated,init,disc,during,both,initonly,disconly,share,pattern}`
- B (2): `Q-cure-SF-B-01`, `-02`
- C (15): `Q-cure-SF-C-01`…`04` with `s` twins; `Q-cure-SF-C-R1`…`R7`
- D (10): `Q-cure-SF-D-01`, `-01s`, `-02`, `-02s`; `Q-cure-SF-D-R1a`, `-R1x`, `-R2a`, `-R2x`;
  `Q-cure-SF-D-03`, `-03x`
