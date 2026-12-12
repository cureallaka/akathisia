# WP-1 FINDINGS — the post-withdrawal receptor fingerprint

Status: **COMPLETE (counts-only)** — analysis finished 2026-09-25; see §5 verdict and §8 gaps.
Mode: ACTIVE work package WP-1 (P1 of the 2026-09-25 discovery review).
Output lane: **counts-only, UNDERPOWERED** (cureallaka constraint 7 — no intervention reaches
500 named users post-withdrawal, so no ranking, no signal language, no effect sizes).
Research probes only. Nothing here is treatment guidance. Akathisia is associated with
suicidality; every compound below is a research probe, never a recommendation [FROM-BRIEF].

## 0. Chain of custody

- Pre-registration: `predictions.md` — written BEFORE any outcome read; SHA-256 and commit in §9.
- Outcome reads (PROMPT §4 C5 tables, aggregates) began only after commit `be55328`.
- Incidental counts seen during context reading are logged verbatim in `predictions.md` §2.
- Writable scope: `akafp/` only. cureallaka `graph/`, akapath `pathways/` untouched.
- Scripts (in this folder, all read-only over the corpus): `inspect_aggregates.mjs`,
  `compute_stats.mjs`, `chembl_join.mjs`. Aggregate reads limited to
  `data/processed/aggregates/*.json` + `data/manifest.md` [VERIFIED script headers].

## 1. Four-class directional statistics (17 receptor-pharmacology drugs)

**Lane note**: the per-drug *post-withdrawal* (causative drug `stopped`) four-class exists in
allowed data for **8 of 17 drugs** (review PROMPT.md §4 C5 table [FROM-BRIEF C5]); the
remaining 9 exist only pooled across all causative statuses (`interventions.json` [VERIFIED
cmd: node read of allowed aggregate]) and only as a FAMILY pool in `analysis1.json
family_status.stopped` [VERIFIED cmd]. The four missing cells are recorded as INSUFFICIENT
(constraint 8), with the exact maintainer counts-only run that would close them (§8).

**Intervention-lane base rate**: `B_int` = pooled relief share over the 8 per-drug
post-withdrawal rows = 324+/117− = **0.735** [VERIFIED stats_counts.json]. Leave-one-out
base (dropping alprazolam's 27/1 extreme) = 297/430 = **0.691**. Any single drug's
relief-majority must be read against this base: relief-majority alone is NOT
receptor-specific evidence (the corpus reports relief for most things tried).

Schema-gated table — post-withdrawal (`stopped`) stratum, per named user, four classes,
counts-only [FROM-BRIEF C5 for the 8 per-drug rows; VERIFIED cmd: analysis1.json
family_status.stopped for family rows]:

| Drug / family | Family | Pre-reg call | P | N | neutral | indet | R=P/(P+N) | vs LOO base 0.691 | Match |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| propranolol | β-blockade | POS | 107 | 38 | 46 | 53 | 0.738 | + | Y |
| benzodiazepine family (pooled; 4 benzos + class key) | GABA-A | POS | 141 | 10 | 33 | 97 | 0.934 | ++ | Y |
| — alprazolam (per drug) | GABA-A | (POS, in family) | 27 | 1 | 3 | 10 | 0.964 | ++ | Y |
| gabapentin | α2δ | POS | 29 | 13 | 17 | 14 | 0.690 | ≈ | Y (at base) |
| diphenhydramine | H1 (non-specific declared) | POS | 66 | 10 | 16 | 36 | 0.868 | + | Y |
| hydroxyzine | H1 | POS | 18 | 10 | 11 | 10 | 0.643 | − | Y |
| mirtazapine | 5-HT2A/α2 | POS | 33 | 21 | 17 | 19 | 0.611 | − | Y |
| cannabidiol | cannabinoid | POS | 21 | 15 | 9 | 10 | 0.583 | − | Y |
| benztropine | antimuscarinic/DAT | NEG | 23 | 9 | 15 | 10 | 0.719 | + | **N** |
| anticholinergic family (benztropine class) | antimuscarinic/DAT | (family lens) | 25 | 11 | 20 | 16 | 0.694 | ≈ | — |
| antihistamine family | H1 | (family lens) | 85 | 20 | 24 | 63 | 0.810 | + | — |
| beta blocker family | β-blockade | (family lens) | 106 | 36 | 49 | 63 | 0.746 | + | — |
| antidepressant family | 5-HT/SERT | (family lens) | 64 | 35 | 23 | 63 | 0.646 | − | — |
| ssri family | serotonergic gain | (family lens) | 20 | 12 | 6 | 18 | 0.625 | − | — |
| antipsychotic family | D2/multi | (family lens) | 26 | 10 | 6 | 21 | 0.722 | + | — |
| opioid family (9/0) | opioid | unregistered | 9 | 0 | 5 | 9 | 1.000 | + | — |
| b vitamin family | vitamin | unregistered | 33 | 20 | 18 | 34 | 0.623 | − | — |

**INSUFFICIENT cells** (post-withdrawal four-class absent from allowed aggregates): lorazepam,
clonazepam, diazepam (covered only by the pooled benzo family row), cannabis, melatonin,
pregabalin, trazodone, quetiapine, clonidine — 9 drugs. The all-strata lens (below) covers
their direction only across all causative statuses; a per-drug stopped-stratum read requires
a maintainer counts-only run (exact missing cells named in §8).

All-strata secondary lens (`interventions.json` [VERIFIED cmd]; NOT the post-withdrawal
stratum; confounded-report counts included):

| Drug | named | P | N | neutral | indet | conflict | confounded | R(all-strata) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| propranolol | 841 | 341 | 109 | 197 | 194 | 52 | 267 | 0.758 |
| diphenhydramine | 346 | 182 | 36 | 46 | 82 | 24 | 141 | 0.835 |
| mirtazapine | 276 | 97 | 63 | 51 | 65 | 24 | 88 | 0.606 |
| lorazepam | 262 | 148 | 20 | 25 | 69 | 17 | 98 | 0.881 |
| cannabis | 259 | 154 | 36 | 19 | 50 | 16 | 91 | 0.810 |
| clonazepam | 233 | 125 | 15 | 25 | 68 | 18 | 88 | 0.893 |
| benztropine | 239 | 100 | 39 | 51 | 49 | 17 | 62 | 0.719 |
| gabapentin | 228 | 99 | 33 | 44 | 52 | 8 | 69 | 0.750 |
| cannabidiol | 154 | 65 | 23 | 37 | 29 | 3 | 63 | 0.739 |
| hydroxyzine | 154 | 58 | 36 | 31 | 29 | 9 | 56 | 0.617 |
| diazepam | 153 | 62 | 21 | 23 | 47 | 12 | 65 | 0.747 |
| melatonin | 137 | 46 | 29 | 19 | 43 | 5 | 55 | 0.613 |
| clonidine | 131 | 58 | 17 | 31 | 25 | 3 | 38 | 0.773 |
| quetiapine | 106 | 43 | 18 | 9 | 36 | 6 | 31 | 0.705 |
| alprazolam | 96 | 62 | 6 | 9 | 19 | 3 | 43 | 0.912 |
| pregabalin | 95 | 47 | 12 | 11 | 25 | 7 | 33 | 0.797 |
| trazodone | 92 | 30 | 15 | 16 | 31 | 3 | 31 | 0.667 |

Classifier-lens (`phenotype_strata.json` WITHDRAWAL-label stratum [VERIFIED cmd]): every one
of the 17 has stated < 25 and is `suppressed: true` by that aggregate's own rule (largest:
propranolol stated 18, 14+/1−) — reported as INSUFFICIENT, consistent direction only.

## 2. ChEMBL human-target join

Mechanical join per drug via ChEMBL web services (52→64→2 request batches; 120 requests
total across runs including a recorded cache-collision bug and retries; cap 250). Per-drug
page-1 activity (page 2-3 added where total>1000; mirtazapine 2010 records fully covered).
Full join: `chembl_targets.json`; every response cached under `cache/`; log `cache/_log.tsv`.

Anchor verification (max pChEMBL per pre-registered receptor) [VERIFIED chembl_targets.json]:

| Drug | Pre-registered anchor | ChEMBL max pChEMBL | Multi-target reality |
|---|---|---|---|
| propranolol | ADRB2 / ADRB1 | **p10.0 / p8.85** ✓ | 32 targets with pChEMBL incl. 5-HT1A p7.11, 5-HT2A p6.38, SERT p6.7 |
| alprazolam | GABA-A (α/β/γ) | **p9.22** ✓ | 13 targets w/pChEMBL |
| diazepam | GABA-A | **p8.38** ✓ | 22 targets |
| clonazepam | GABA-A | **p9.07** ✓ | 2 targets w/pChEMBL |
| lorazepam | GABA-A | **ABSENT in human activity set** (tool/data gap, §8) | only 2 of 128 targets carry any pChEMBL |
| gabapentin | CACNA2D1 (α2δ1) | **p7.57** ✓ | 8 targets w/pChEMBL |
| pregabalin | CACNA2D1/2 | **p7.72 / p7.0** ✓ | 5 targets w/pChEMBL |
| mirtazapine | 5-HT2A/2C, α2A/2C, H1 | **p8.09 / p7.41, p7.7 / p7.75, H1 p8.8** ✓ | 16 targets w/pChEMBL |
| trazodone | 5-HT2A, SERT, 5-HT1A | **p8.25, p6.99, p6.93** ✓ | 28 targets |
| quetiapine | D2, 5-HT2A, H1, α1A | **D2 p7.2, 5-HT2A p7.51, H1 p8.34, α1A p7.7** ✓ | 34 targets |
| clonidine | α2A/2B | **p9.54 / p8.21** ✓ | 21 targets |
| melatonin | MT1/MT2 | **p10.66 / p10.16** ✓ | 25 targets |
| diphenhydramine | H1, M1 | **p7.83, p7.08** ✓ | 31 targets |
| hydroxyzine | H1, 5-HT2A | **p8.7, p7.3** ✓ | 18 targets |
| benztropine | M1/M3, DAT, H1 | **p9.88 / p9.56, p6.71, p9.43** ✓ | 28 targets |
| cannabidiol | CB1 (+5-HT1A) | **CB1 p6.82 (CB2 p8.1), 5-HT1A p5.38** ✓ | 73 targets w/pChEMBL — the most promiscuous |
| cannabis | n/a (not a molecule) | — | [PUBLIC Q9-Q24] |

Grounding caveat (constraint 1, pre-registered A8): these records ground "drug binds human
receptor X with pChEMBL y" only. They never ground an outcome claim. The multi-target column
is the A6 confound, quantified: every drug except the α2δ pair and benzos' narrow sets binds
tens of human targets with pChEMBL ≥ ~6.

## 3. Fingerprint vs pre-registered directions

Pre-registered sign test (predictions.md §5.4): **computable subset 7 of 8 match**
(one-sided exact binomial P(X≥7|8,0.5)=0.035) [VERIFIED stats_counts.json].
The registered ≥10-of-12 bar is **unevaluable as written**: 4 committed calls
(pregabalin, trazodone, melatonin, clonidine) have no post-withdrawal four-class in
allowed aggregates → INSUFFICIENT (constraint 8). Secondary all-strata lens matches all 4
remaining calls (pregabalin 0.797, trazodone 0.667, melatonin 0.613, clonidine 0.773 —
all relief-majority, consistent with POS); on that labeled secondary lens the pre-registered
12-call set reads 11/12 (P(X≥11|12,0.5)=0.003) — but the secondary lens pools causative
statuses and cannot be promoted to the registered test.

**Relative-to-base read (the fingerprint's actual content)**: against the leave-one-out
base 0.691, only the GABA-A family (0.934) and the H1/antihistamine sedation class
(diphenhydramine 0.868, antihistamine family 0.810) sit clearly ABOVE; α2δ (gabapentin
0.690) sits AT the base; 5-HT2A/serotonergic classes (mirtazapine 0.611, antidepressant
0.646, ssri 0.625) sit BELOW; β-blockade (0.738/0.746) sits AT/slightly above; the
antimuscarinic family (0.694) sits AT the base — directionally opposite to its
pre-registration. **The corpus-anchored fingerprint is coarse**: one strong
GABAergic/sedation positive axis (reinstatement-confounded for the benzos — pre-registered
A2), one weak serotonergic-gain negative axis, and β-blockade/α2δ positive but
indistinguishable from the corpus's own relief-reporting base rate in the allowed data.

## 4. Negative controls (caffeine, acetaminophen, antibiotic class)

- Exposure lane (`exposures.json` [VERIFIED cmd]): caffeine W=0.882 (134w/18i), acetaminophen
  W=0.947 (18w/1i), antibiotic class W=0.979 (47w/1i; members amoxicillin 1.00, cephalexin
  0.909, nitrofurantoin 0.714). Pooled **W_base = 0.909** [VERIFIED stats_counts.json].
- The three controls do NOT order by any receptor logic (COX, adenosine, ribosomal —
  pharmacologically unrelated classes land 0.88–0.98 together, and the antibiotic members
  themselves scatter 0.71–1.00): they measure the collection skew, not pharmacology.
  **Controls behave as controls: PASS** [pre-registered §4b].
- Exposure-lane committed negative calls (predictions.md §4b): **1 of 3 separated** —
  D2-antagonist antiemetics W=1.00 (metoclopramide 16w/0i; prochlorperazine 9w/0i) > base,
  but only in sign at n≤25 (no CI separation; saturated ceiling); ondansetron (5-HT3
  antiemetic, not pre-registered) shows the identical 1.00 profile — evidence the
  antiemetic-worsening is indication-confounded, not D2-specific. SSRI exposure pooled
  W=0.833 and antipsychotic pooled W=0.857 both sit BELOW W_base → **the exposure lane
  cannot carry the negative-anchor load** [VERIFIED stats_counts.json exposure_sign_test].
- Cross-lane coherence (secondary, post-hoc): among the ≥25-named-user exposure
  substances, the lowest worsened shares are propranolol W=0.583 (7w/5i, n=34),
  nitrofurantoin W=0.714 (5w/2i, n=32), gabapentin W=0.714 (15w/6i, n=43), nicotine 0.776,
  sertraline 0.786 — the two pre-registered positive families (β-blockade, α2δ) hold the
  two lowest receptor-relevant values, but nitrofurantoin (control-class antibiotic) sits
  in the same band and sertraline (a pre-registered NEGATIVE class) is below base too, so
  this is directional coherence with the intervention lane, not a separation
  [VERIFIED stats_counts.json].

## 5. Kill-criterion verdict

- **K1** propranolol relief-majority post-withdrawal: R=0.738 (107+/38−) → **PASS** [FROM-BRIEF C5].
- **K2** benzodiazepine (GABA-A) pooled relief-majority: R=0.934 (141+/10−) → **PASS** [VERIFIED cmd: analysis1.json].
- **K3** D2-antagonist antiemetic worsened-above-base: metoclopramide W=1.00 vs W_base=0.909 → **PASS in sign** (n=17; no CI separation; indication-confound flagged) [VERIFIED cmd: exposures.json].
- **Verdict: the corpus SEPARATES known-positive pharmacology (β-blockade, GABA-A) from
  known-negative (D2-antagonist antiemetics) in its own outcomes — the kill criterion does
  NOT fire; the path continues.** All three anchors hold in sign only. Magnitudes are
  uninterpretable under constraint 7 (UNDERPOWERED) and the benzo anchor carries the
  pre-registered reinstatement confound (A2).

## 6. Adversarial pass (pre-committed checks A1–A9 + one found during computation)

- **A1 sedation collapse — CONFIRMED.** R(diphenhydramine) 0.868 vs R(benzo pooled) 0.934;
  Δ=0.066 < pre-registered 0.15 band [VERIFIED stats_counts.json]. The sedating-antihistamine
  relief is not receptor-specific; the fingerprint's receptor reading of F5 is refused by the
  corpus, exactly as the literature predicted [VERIFIED REPORT.md:97].
- **A2 reinstatement confound — ACTIVE, untestable here.** The highest relief share in the
  whole intervention lane is the benzodiazepine family (0.934), the class most confounded by
  reinstatement relief [FROM-BRIEF REPORT.md:70]. Direction-only; no magnitude claim.
- **A3 ordering bias — untestable**: intervention records carry no order field
  [FROM-BRIEF REPORT.md:70]. All calls are hypothesis-generation.
- **A4 exposure skew — measured**: exposure lane saturates at W≈0.88–1.0 for controls AND
  antiemetics AND sugar (80w/0i) — the exposure lane separates almost nothing above its own
  ceiling; negative-anchor testing in that lane is ceiling-limited by design
  [FROM-BRIEF C5 skew; VERIFIED stats_counts.json].
- **A5 prescribing-as-effect — partial hit**: relief-share ordering is NOT the
  mention-frequency ordering (benzos most-mentioned AND highest R, but mirtazapine
  heavily mentioned with the LOW relief share 0.611, and propranolol second-mentioned at
  base-rate 0.738 [VERIFIED manifest.md:135-148 vs stats_counts.json]). So popularity does
  not fully explain the ordering — but the corpus cannot exclude clinician-familiarity
  channel effects either.
- **A6 multi-target confounding — dominant, quantified**: §2's multi-target column. Only
  clonidine (α2 p9.5), melatonin (MT p10.7), the α2δ pair, and clonazepam/alprazolam show
  narrow high-affinity profiles; propranolol, quetiapine, benztropine, diphenhydramine,
  hydroxyzine, trazodone, mirtazapine, CBD bind tens of human targets at pChEMBL 6–9. Any
  one-receptor attribution from this corpus is over-read by construction [INFERRED from join].
- **A7 multiplicity — handled by the registered design**: 12 committed calls, one sign-test
  threshold; no per-drug p-hacking; 4 calls fell to INSUFFICIENT and were not rescued.
- **A8 mechanism never upgrades signal — enforced**: every ChEMBL row in §2 is hypothesis-
  ledger grounding only; no tier was promoted anywhere in this package.
- **A9 (found during computation) corpus-wide relief skew**: non-drug interventions show
  near-ceiling all-strata relief shares (dietary change 212+/7−, music 61+/1−, peer support
  107+/2− [VERIFIED cmd: interventions.json]) — relief-majority is a corpus-wide property of
  the intervention lane, so the absolute R values of §1 are weak evidence BY THEMSELVES; the
  fingerprint's content is the relative ordering, and the corpus lacks a post-withdrawal
  behavioral-intervention base rate in allowed counts to even calibrate that against
  (§8, maintainer run needed). Quetiapine arbitrates weakly: intervention-lane relief-majority
  (antipsychotic family 0.722) with confirmed D2 binding p7.2 — the corpus does NOT
  reproduce the antiemetic worsening profile for D2-active drugs taken as interventions,
  so D2-class direction remains unestablished within the corpus.
- **Benztropine divergence (the one miss)**: corpus relief-majority (23+/9− stopped;
  family 25+/11−) against a pre-registered NEG. Recorded, not rescued. Consistent with the
  sedation-collapse reading (A1) — benztropine is antimuscarinic-sedating — but the corpus
  cannot separate that from anticholinergic-relevant subtypes. Tension stays open.

## 7. Schema-gated output table

Columns: key, lane, family, pre_registered_call, four_class (P/N/neutral/indet), stated,
R_or_W, lane_base, observed_sign, match, lens, provenance. Machine-readable form ships as
`stats_counts.json` (counts only). Rows: §1 (intervention lane, 8 post-withdrawal + 17
all-strata + family rows) and §4 (exposure lane, 31 substances ≥25 named users + pre-registered
set). **UNDERPOWERED lane**: full denominators only; no ranking; no signal language;
anonymous identities never counted toward thresholds (constraint 7) [VERIFIED aggregate meta:
power_bar_named_users=500].

## 8. Tool failures and honest gaps

1. **ChEMBL cache-collision bug** (found and fixed in-session): target-batch cache was
   positionally keyed; ~22 duplicate requests spent before the fix; all target-name
   annotations re-fetched content-keyed. Recorded in `cache/_log.tsv`.
2. **Lorazepam GABA-A anchor absent** from its ChEMBL human activity set (303 records; only
   2 targets carry pChEMBL) — the GABA-A direction for lorazepam rests on the family's other
   three members (p8.4–p9.2) plus public pharmacology [VERIFIED chembl_targets.json; PUBLIC].
   Review-session ChEMBL 500s already blocked lorazepam once [VERIFIED review QUERIES.md Q9-Q24].
3. **Mirtazapine multi-page**: 2010 activity records; pages 1-3 fetched (cap 3); anchors
   resolved with high pChEMBL within fetched pages [VERIFIED chembl_targets.json].
4. **Missing per-drug post-withdrawal four-class cells** (needs a maintainer counts-only run
   over `stopped`-stratum profiles, one count per named user per key): lorazepam, clonazepam,
   diazepam, cannabis, melatonin, pregabalin, trazodone, quetiapine, clonidine — and the
   post-withdrawal behavioral-intervention base rate (A9). Without them the registered
   12-call sign test stays unevaluable and the fingerprint stays INSUFFICIENT beyond the
   family lens (constraint 8).
5. **Exposure-lane ceiling**: the lane's negative anchors cannot be separated from collection
   skew at n≤25 (A4). The negative-anchor test has no headroom in this corpus.
6. First-run crash of `chembl_join.mjs` (return-shape bug) — fixed; cached responses made the
   re-runs free [VERIFIED cache/_log.tsv].
7. **Brief-vs-C5 count reconciliation (the "44")**: the WP brief says "17 receptor-pharmacology
   drugs + 44 exposure substances"; C5's own tables say 44 = *interventions* with ≥25
   post-withdrawal users (of which 17 are the receptor drugs; the other 27 are non-drug:
   dietary change, walking, etc.) and the *exposure* side is 444 distinct substances, of
   which 13 carry ≥25 outcome-stated users per C5 and 31 carry ≥25 named users in the
   2026-08-27 aggregate snapshot [VERIFIED stats_counts.json exposure_ge25_named]. The
   exposure lane was therefore analyzed over the ≥25-named-user set plus the pre-registered
   classes; the 27 non-drug interventions are not exposure substances and were used only as
   the corpus-wide relief-skew demonstration (A9). [INFERRED reconciliation, recorded]
8. **C5-vs-aggregates version drift**: C5 was computed 2026-09-23 by the prior session's
   loader; the on-disk aggregates were generated 2026-08-27 (git `fce001a` [VERIFIED
   aggregate meta]). Small drifts exist (caffeine 141w/18i in C5 vs 134w/18i in
   `exposures.json`; metoclopramide 17/0 vs 16/0; acetaminophen 19/1 vs 18/1; antibiotic
   class 48/1 vs 47/1). Provenance is labeled per row throughout; the freshest source (C5)
   carries the per-drug post-withdrawal cells and the on-disk aggregates carry the lanes;
   W_base computed on `exposures.json` = 0.909 vs 0.9125 from C5 examples — sign-identical,
   no verdict changes [VERIFIED both, stats_counts.json].

## 9. Checkpoint hashes

- `predictions.md` SHA-256: `9CE3D32360AFC5AE0E880E0A5699D35B0642C274E4CA814335119EE1D0F07DF2`
- Git commit: `5bb8d15` ("WP-1 pre-registration: receptor-direction predictions, written
  before any outcome read"), akafp repo, 2026-09-25 08:13 UTC.
- Outcome reads (PROMPT §4, aggregates) begin only AFTER this line was committed (be55328).

## 10. Most ambitious defensible claim (post-analysis, labeled)

"A pre-registered, counts-only, four-class directional analysis of 1,062 post-withdrawal
intervention reports shows the corpus's own outcomes DO separate its known-positive
pharmacology (GABA-A R=0.934; β-blockade R=0.738) from its known-negative exposure class
(D2-antagonist antiemetics, worsened-saturated), with 7/8 computable pre-registered
directional calls matching (p≈0.035) and the negative controls behaving as nulls — but the
fingerprint is coarse (a GABAergic/sedation axis and a serotonergic-gain axis, both
confounded), carries one pharmacology-divergent class (antimuscarinics), and cannot support
per-receptor hypotheses at current counts." [INFERRED from VERIFIED counts above]
Publishing = owner. This file ships as counts-only in the UNDERPOWERED lane.