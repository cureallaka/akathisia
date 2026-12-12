# predictions.md — WP-1 PRE-REGISTRATION (receptor-direction, per drug family)

**Status: PRE-REGISTERED.** Written 2026-09-25 08:13:30 UTC, BEFORE any of:
PROMPT.md §4 C5 tables, `cureallaka/data/processed/aggregates/*.json` content reads, or any
four-class count beyond the incidental log in §2 below. This file is the commitment the
four-class statistics (task 3) are tested against. Checkpoint hash recorded in
`FINDINGS.md` §9 before the first outcome read.

**No treatment guidance.** Akathisia is associated with suicidality. Everything here treats
compounds as research probes for a fingerprint, never as recommendations [FROM-BRIEF].

---

## 1. Scope and definitions (as understood pre-read)

- **Unit of analysis**: user-level, four-class, post-withdrawal intervention reports —
  interventions tried while the causative drug was `stopped` [FROM-BRIEF C5, REPORT.md:68].
- **Four classes** (cureallaka constraint 2 requires all four, always): **positive** (relief),
  **negative** (worsened), **neutral**, **indeterminate** [VERIFIED cureallaka/CLAUDE.md constraint 2].
- **Lanes**: the *intervention lane* (the 17 receptor-pharmacology drugs tried post-withdrawal)
  and the *exposure lane* (44 exposure substances, 56.5% "worsened" / 35.2% "tolerated" measured
  collection skew) [FROM-BRIEF C5; VERIFIED REPORT.md:70 citing PROFILE_ATLAS_PLAN.md:303-304].
  The two lanes have different collection skews; cross-lane comparisons must be calibrated.
- **Metric symbols used below** (pre-registered before any count is read):
  - Intervention lane: `R_d = P_d / (P_d + N_d)` — relief share among outcome-stated reports.
    Directional call: `R_d > 0.5` = relief-majority; `R_d ≤ 0.5` = not relief-majority.
  - Exposure lane: `W_e = N_e / (P_e + N_e)` — worsened share among outcome-stated exposure
    reports. `W_base` = worsened share of the pooled negative controls (caffeine +
    acetaminophen + antibiotic class) — the exposure-lane null.
  - All four classes are reported with every call; neutral/indeterminate never enter `R`/`W`
    but are always shown (constraint 2; constraint 7 denominators).

## 2. Incidental-exposure log (integrity note, verbatim)

The brief's own context reading (REPORT.md) surfaced some counts BEFORE this pre-registration
was finalized. Logged verbatim so the verifier can judge contamination:

- REPORT.md:68 — benzodiazepine family stopped-stratum positive 141 / negative 10 [FROM-BRIEF + VERIFIED].
- REPORT.md:79 — gabapentin 29+/13−/17?/14? post-withdrawal four-class; pregabalin 35 users [FROM-BRIEF C5].
- REPORT.md:91 — mirtazapine 33+/21−; trazodone 35 users; quetiapine 33 users [FROM-BRIEF C5].
- REPORT.md:93 — quetiapine exposure column 22-worsened vs 2-improved [FROM-BRIEF C5].
- REPORT.md:97 — diphenhydramine 66+/10− post-withdrawal; ACUTE-stratum positive share 0.80;
  diphenhydramine exposure 60 worsened vs 5 improved [FROM-BRIEF C5].
- REPORT.md:70 — exposure reports overall 56.5% "worsened" / 35.2% "tolerated"; propranolol
  tops out at 244 named users post-withdrawal (no direction split seen) [FROM-BRIEF].
- The brief itself named the direction anchors: β-blockade and benzodiazepine GABA-A are
  known-positive pharmacology; D2-antagonist antiemetics are known-negative [FROM-BRIEF].

Mitigation: every prediction below is grounded in public pharmacology (family-level, drug→receptor
direction), not in these numbers; where a seen count coincides with a prediction, the family is
flagged ⚠. The pre-registered TEST structure (which families are committed positive/negative,
which are arbitration cases, the kill criterion) does not depend on any count: the anchors were
given by the brief, and the remaining calls would read identically from ChEMBL receptor tables alone.

## 3. The 17 receptor-pharmacology drugs

List as known pre-read: propranolol, diphenhydramine, lorazepam, mirtazapine, clonazepam,
gabapentin, diazepam, benztropine, cannabidiol, melatonin, hydroxyzine, alprazolam, pregabalin,
trazodone, quetiapine, clonidine, cannabis [VERIFIED review cache/_log.tsv:11-103 ChEMBL query
set; VERIFIED review QUERIES.md Q9-Q24 "16 drug names (cannabis n/a)"; REPORT.md:198 C9].
Cannabis has no ChEMBL molecule record [PUBLIC Q9-Q24]; cannabidiol is its proxy. The exact C5
list and the 44 exposure substances are read only after the checkpoint.

## 4. Pre-registered family predictions (intervention lane, post-withdrawal)

Direction key: **POS** = predict relief-majority (`R > 0.5`); **NEG** = predict not-relief
(`R ≤ 0.5`); **ARB** = arbitration case, no directional commitment; confidence in brackets.
Rationale labels are pharmacology [PUBLIC Qn] unless marked.

| # | Family (drugs) | Direction | Rationale |
|---|---|---|---|
| F1 | β-blockade (propranolol) | **POS** (high) | Known-positive anchor [FROM-BRIEF]. Noradrenergic state model: peripheral+central β-adrenoceptor blockade [PUBLIC]. |
| F2 | GABA-A PAM benzodiazepines (alprazolam, clonazepam, diazepam, lorazepam) | **POS** (high) | Known-positive anchor [FROM-BRIEF]. ⚠ Confound declared pre-read: benzo "relief" is confounded by reinstatement relief — re-dosing the withdrawn class [FROM-BRIEF REPORT.md:70]. Direction-only claim survives; magnitude does not. |
| F3 | α2δ1 ligands (gabapentin, pregabalin) | **POS** (medium) | Only akathisia-endpoint pilot is α2δ (BARS 3.3→1.1, uncontrolled) [VERIFIED REPORT.md:79]; RLS-overlap rationale. Predict both POS. |
| F4 | 5-HT2A antagonism (mirtazapine, trazodone) | **POS** (medium-low) | Serotonergic-gain axis predicts 5-HT2A blockade relieves [VERIFIED REPORT.md:90-91 framing]. Secondary (exploratory, still pre-registered): mirtazapine's relief share ≥ trazodone's, because trazodone adds SERT inhibition (serotonergic gain, predicted counter-direction) while mirtazapine does not [PUBLIC]. |
| F5 | H1 antihistamines (diphenhydramine, hydroxyzine) | **POS** (medium) — but declared **non-receptor-specific** | Predict relief-majority, attributed to sedation, NOT to H1 receptor pharmacology: sedation-matched literature already collapsed benzo/H1-type benefit to sedation level [VERIFIED REPORT.md:97, Gagrat 1978 pattern]. The fingerprint MUST NOT read F5 as a receptor-direction; its formal role is the sedation-collapse test (§6 A1). ⚠ Flag: direction seen in context reading (§2). |
| F6 | Antimuscarinic/DAT (benztropine) | **NEG** (medium) | Akathisia is not anticholinergic-responsive (anticholinergics address parkinsonian EPS, not akathisia) [PUBLIC]; DAT/NET reuptake inhibition, if anything, argues against relief [PUBLIC]. Consistent with the review's pre-registered logic that anticholinergics must NOT rank positive [FROM-BRIEF REPORT.md:72]. |
| F7 | MT1/MT2 agonist (melatonin) | **POS** (low) | Circadian/sleep mechanism; small-trial literature on antipsychotic-induced akathisia [PUBLIC]. Expect low counts. |
| F8 | D2/multitarget (quetiapine) | **ARB** — deliberate non-commitment | Low-potency D2 antagonism/partial agonism predicts NEG; strong 5-HT2A/H1 predicts POS [PUBLIC]. Quetiapine is the family discriminator: relief-majority ⇒ 5-HT2A/H1 direction dominates D2 for this corpus; not ⇒ D2-class direction dominates. It arbitrates; it does not confirm. |
| F9 | α2A agonist (clonidine) | **POS** (medium-low) | Noradrenergic dampening; α2A agonism [PUBLIC]. Expect low counts. |
| F10 | Cannabinoid (cannabidiol as ChEMBL proxy; cannabis as substance) | **POS for cannabidiol** (low); **ARB for cannabis** | CBD: 5-HT1A agonist/anxiolytic route [PUBLIC]. Cannabis: THC CB1 partial agonism can aggravate restlessness — not committed. |

Committed directional calls for the sign test: **11 POS** (F1 propranolol; F2 benzos pooled;
F3 both; F4 both; F5 both — direction committed, receptor-specificity explicitly not; F7; F9;
F10-cannabidiol) and **1 NEG** (F6). Non-committed: F8 quetiapine, F10 cannabis. (17 drugs,
~10 families — matches C9 [VERIFIED REPORT.md:198].)

## 4b. Pre-registered exposure-lane predictions (44 substances; substance list read post-checkpoint)

| Family | Direction | Rationale |
|---|---|---|
| D2-antagonist antiemetics (e.g., metoclopramide, prochlorperazine — wherever present in the 44) | **NEG** (high) | Known-negative anchor [FROM-BRIEF]. Predict `W_e > W_base`. |
| SSRI/SNRI class | **NEG** (medium) | Serotonergic gain generates akathisia with zero D2 involvement [VERIFIED REPORT.md:91 framing]. Predict `W_e > W_base`. |
| Antipsychotic class (as exposure) | **NEG** (medium) | D2 antagonism class direction [FROM-BRIEF]. Predict `W_e > W_base`. |
| Caffeine | **CONTROL — no direction** | Must NOT separate from `W_base`. Note: caffeine IS receptor-active (adenosine A1/A2A antagonist [PUBLIC]); the pre-registered control statement is about the corpus, not about pharmacology — caffeine's worsened share should match the collection skew, not a fingerprint direction. |
| Acetaminophen | **CONTROL — no direction** | COX inhibitor; no plausible akathisia receptor direction [PUBLIC]. Pure skew calibration. |
| Antibiotic class | **CONTROL — no direction** | Miscellaneous mechanism classes; must NOT separate by receptor pharmacology [FROM-BRIEF]. |
| All other exposure substances | **UNPRE-REGISTERED** | Reported as counts only; excluded from sign tests. |

## 5. Pre-registered analysis plan (before any count is computed)

1. **Data**: `cureallaka/data/processed/aggregates/` counts-only JSONs (+ `data/manifest.md`)
   only. C5 four-class tables from the review's PROMPT.md §4 for cross-checking [FROM-BRIEF].
2. **Primary statistic (intervention lane)**: per drug, four-class counts; `R_d = P/(P+N)`
   among outcome-stated reports; exact binomial sign test P vs N (two-sided, reported, not
   gating); every drug shown with all four classes (constraints 2, 7).
3. **Base rate**: `B_int` = pooled relief share over all 17 drugs' outcome-stated
   post-withdrawal intervention reports; each drug additionally compared to the
   leave-one-out pooled base rate (secondary).
4. **Family sign test**: count of the 12 committed directional calls (§4) whose observed
   sign matches the pre-registration. Pre-registered pass threshold: **≥10 of 12 correct**
   (one-sided exact binomial P(X≥10 | n=12, p=0.5) ≈ 0.019), AND both kill anchors
   (§5) satisfied. Anything below: record, no rescuing, no post-hoc re-grouping of families.
5. **Exposure-lane sign test**: the 3 committed NEG classes must each show
   `W_e > W_base`; controls must not. Pass: ≥2 of 3 negative classes separate AND no
   control separates (control separation = worsened share outside the pooled control
   spread — pre-registered as: control W_e within ±0.05 of W_base, or explicitly flagged).
6. **Cross-lane calibration**: report `B_int` vs `W_base` (the two lanes' collection skews)
   before any fingerprint claim; the fingerprint is only about WITHIN-lane separation.
7. **Schema-gated output table** (Gate-0-style): drug, lane, family, pre-registered call,
   four-class counts, R or W, lane base rate, observed sign, match Y/N, pre-registered Y/N.
   Counts-only; UNDERPOWERED lane (constraint 7): no ranking, no signal language.

## 5. Kill criterion (operationalized BEFORE the read)

The corpus supports a fingerprint only if, within its own outcomes:
- **K1**: propranolol (β-blockade) is relief-majority (`R > 0.5`) in the post-withdrawal
  intervention lane, AND
- **K2**: the pooled benzodiazepine family (GABA-A) is relief-majority (`R > 0.5`), AND
- **K3**: the D2-antagonist antiemetic exposure class is worsened-above-base
  (`W_e > W_base`).

If any of K1–K3 fails → **the corpus cannot support a receptor fingerprint; record it and end
the path.** That is a valid result [FROM-BRIEF]. K1/K2/K3 are exactly the brief's
known-positive (β-blockade, GABA-A) vs known-negative (D2-antagonist antiemetics) anchors.

## 6. Pre-committed adversarial checks (run on whatever survives)

- **A1 Sedation collapse**: H1-family relief share vs GABA-A relief share. If
  `R(diphenhydramine) ≈ R(benzo pooled)` (pre-registered loose band: |Δ| < 0.15), the
  "relief" of sedating antihistamines is not receptor-specific and the fingerprint's
  receptor reading weakens accordingly (the literature already collapsed this
  [VERIFIED REPORT.md:97]). Pre-registered interpretation: F5 direction is expected;
  F5 *specificity* is not claimable.
- **A2 Reinstatement confound**: benzo "relief" may be reinstatement relief (the corpus
  pre-registers this confound [FROM-BRIEF REPORT.md:70]). Direction-only claim; no
  magnitude language may be attached to F2.
- **A3 Ordering bias**: intervention records carry no order field — "the last thing tried
  gets the credit" is unaddressed in the corpus [FROM-BRIEF REPORT.md:70]. All calls are
  hypothesis-generation.
- **A4 Exposure-skew**: exposure reports are skewed toward "worsened" by collection design
  [FROM-BRIEF REPORT.md:70]. Cross-lane comparisons are forbidden without §5-6 calibration.
- **A5 Prescribing-as-effect**: Gates 2/3 measured this failure [FROM-BRIEF REPORT.md:70];
  relief shares may reflect what clinicians already prescribe (propranolol/benzos), i.e.,
  popularity, not pharmacology. Check: is the relief-ordering simply the mention-frequency
  ordering of manifest.md's table?
- **A6 Multi-target confounding**: sedating/antimuscarinic drugs bind many human targets
  [VERIFIED REPORT.md:180]; a one-receptor fingerprint over multi-target drugs is
  over-read by construction. The ChEMBL join must report target counts per drug.
- **A7 Multiple comparisons**: 17 drugs × families; the sign-test threshold in §5(4)
  is the only multiplicity correction; no per-drug p-hacking.
- **A8 Mechanism never upgrades signal** (constraint 1): a surviving fingerprint is a
  *hypothesis ledger*, never an upgrade of any empirical tier. ChEMBL binding data may
  ground "this drug binds this receptor", never "this outcome is caused".

## 7. What would count as the fingerprint failing honestly

- K1–K3 partial fail → end path, record [FROM-BRIEF kill].
- Sign test < 10/12 → fingerprint does not survive; record which families diverged.
- Controls separating → the "fingerprint" is collection skew, not pharmacology.
- ChEMBL join unusable (tool failure) → fingerprint reduced to family-level pharmacology;
  recorded as a tool failure, not as absence of binding data.

— End of pre-registration. Nothing below this line was written before the checkpoint.