# MPR × ANCHORS-DRAFT crosscheck addendum (2026-10-16)

Status: post-calibration banking. The anchor epidemiology was compiled **independently** by a
separate agent (web literature, PMIDs/DOI/label citations; see `ANCHORS-DRAFT.md`) after the
engines were frozen and run. This addendum records where the independent compilation agrees or
complicates the engine calls. **No engine parameter was changed** (RULES.md §5 discipline: any
change would require a v3 re-freeze and re-run; nothing here contradicts a call).

## 1. Raise-direction calls vs independently compiled epidemiology

| Anchor | Engine call | Independent epidemiology (cited in ANCHORS-DRAFT.md) | Verdict |
|---|---|---|---|
| Haloperidol | RAISES (deep-compression) | 40% (5-mg test dose) – 75% (10 mg/d day 7), Van Putten 1984, PMID 6497564 | Supported |
| Fluphenazine | RAISES (deep) | 48% maintenance outpatients (39/82), Barnes & Braude 1985, PMID 2864031 | Supported |
| Risperidone | RAISES (compressed) | dose OR 1.76 [1.24–2.52] at 5.4 mg/d, Wu 2023, PMID 37075639 | Supported |
| Aripiprazole | RAISES (pinned-pool) | RR 1.52 vs controls (PMID 26467415); label ≥5% & 2× placebo; 7.2% vs 3.6% (Health Canada) | Supported |
| **Cariprazine** | **RAISES-STRONG** | 9.1–12.5% vs 3.6% placebo; 32.6% open-label mania (PMID 28843918); 15.5% long-term (PMID 28836957) | **Supported — and note:** the *lab model's* band prediction for cariprazine was its own recorded miss; the engine's direction call matches the registry data. The miss belongs to the model's magnitude claim, not to the engine's route logic. |
| SSRIs (fluoxetine/sertraline/paroxetine) | RAISES-acute | SRI class aOR 1.50 [1.34–1.68] (Revet 2020, PMID 32546134); case anchors (PMID 2549018) | Supported at class level. **Nuance displayed:** fluoxetine-specific VigiBase aROR 1.02 NS — per-drug heterogeneity the engine does not resolve; recorded. |
| Venlafaxine | RAISES-acute | rare, case-tier ≥150–225 mg/d (PMID 25538344) | Supported, rare/case tier |
| Amisulpride | RAISES | (in arms; serotonergically inert counterexample preserved) | Consistent |
| Quetiapine | NO-CALL (quiet at measured occupancy) | flat dose-response (PMID 37075639); NONE-ASSESSED | Consistent |
| Lumateperone | NO-CALL at 39% occupancy | (arm anchor) | Consistent |

## 2. Reducer calls vs the Gerolymos 2024 NMA (PMID 38451521)

SMDs: mirtazapine −1.20 · B6 −0.92 · trazodone −0.84 · propranolol −0.78 · clonazepam NS.

- Engine reducer routes (5-HT2A antagonism, CNS-penetrant β-blockade, GABA-A PAM) are
  directionally supported by this independent NMA.
- **Clonazepam**: one positive DBPC trial (PMID 2574191) but NMA-null — the engine's `contested`
  caveat already carries this; weight with penalty, as the compilation recommends.
- **B6**: engine correctly emits NO-ROUTE (mechanism open in the source models); the NMA SMD
  −0.92 confirms it is a real reducer with no receptor route — the designed displayed miss.
- **β-subtype detail**: betaxolol 8/8 (PMID 1686812), nadolol slow/poor (PMIDs 1561, 2884889),
  d-propranolol inert (PMID 1673844) — the engine's hydrophilic-fail rule and β1-sufficiency
  handling match the independently compiled data.

## 3. MIXED calls

- **Valbenazine**: label akathisia/restlessness ~2–3% pooled; **deutetrabenazine label carries an
  akathisia warning, valbenazine does not** (PMC13064733) — engine MIXED is the right shape.
  Caveat adopted: BARS was NOT used in VMAT2/TD trials (AIMS there) — direction-comparability
  limit recorded.
- **Methylphenidate**: paradoxical-treatment letter (Carman 1972, PMID 4117423) + case — engine's
  contested-flag handling supported.
- **Diltiazem/nimodipine**: single unverifiable 1983 letter (PMID 6651024) — per the compilation's
  recommendation these were **not** encoded as treatment anchors (they never entered anchors.mjs).

## 4. Negative control

- **Metformin** (and GLP-1 class): surveillance absence documented (label GI-only; cross-search 4
  non-attributed hits). The engine was not run on it (not encoded); its feature vector would
  contain no engine route → NO-ROUTE, consistent with the absence-of-signal reading. A 2026 FAERS
  psychiatric-signal preprint (Pharmaceuticals 19:953) was access-blocked — flagged for later
  re-check; no engine change justified now.

## 5. Accepted gaps (carried, not patched)

1. No modern drug-specific % for fluphenazine/risperidone (class ranges / dose-ORs only).
2. No SSRI trial-level akathisia incidence anywhere — VigiBase + cases only; the SSRI raise call
   rests on the class-level aOR and the mechanism route.
3. Fluoxetine's null VigiBase signal vs class signal — per-drug heterogeneity unresolved.
4. BARS-vs-AIMS instrument mismatch in the VMAT2 tier.
