# Curation log

Every include/exclude decision, explicit and per item. The exclusion rules applied:

- NOT restless legs syndrome (RLS)
- NOT opioid-withdrawal restlessness
- NOT papers that use "akathisia" loosely for agitation or general restlessness

Exception: the Ferré 2024 *Sleep* proposal of a shared striatal mu-opioid mechanism across
RLS / akathisia / opioid withdrawal is admitted **as a HYPOTHESIS NODE only** if encountered,
never as phenotype ground truth. Status: not present in the local corpus; if the pipeline
surfaced it (e.g., via OE), it would enter T4-hypothesis with the contamination warning attached.

## Included (14 items)

| Item | Decision | Tier | Why |
|---|---|---|---|
| Loonen-Stahl 2011 (CNS Spectr 16:7-10) | INCLUDE — anchor hypothesis node | T4 | The target paper. Scored competitor on its citations, no other advantage. **Excluded from blind/ (Phase 1).** |
| Loonen 2023 ENP letter (ENP 75:65-66) | INCLUDE | T4 | Author restating the model 12 y later; single best evidence of what the field did/did not settle. Contains a claim in tension with Gate 1 (anticholinergics treating akathisia) — carried as competing edges, not harmonized. **Excluded from blind/.** |
| Nagaoka et al. 2022 (J Pharmacol Sci) | INCLUDE | T4 | Akathisia-specific modern mechanistic study (FAERS + MarketScan + rat validation; ventral striatal indirect-pathway MSN c-Fos/preproenkephalin). **Excluded from blind/.** |
| Lopes et al. 2024 (Res Soc Dev) | INCLUDE, flagged | T5 | Narrative "integrative review" in a non-indexed venue. Included for completeness; weight near zero; watched for loose-usage contamination. **Excluded from blind/.** |
| Ball 1985 (J R Soc Med 78:748) | INCLUDE | T4 | Pre-2011 clinical review; classical description, differential diagnosis, treatment section. **Also in blind/.** |
| Burke et al. 1989 (Mov Disord 4:157-175) | INCLUDE | T3 | n=52 tardive akathisia series + open trials (reserpine 87%, tetrabenazine 58% improvement; persistence after withdrawal). Gate-3 anchor. **Also in blind/.** |
| Van Putten 1975 (Compr Psychiatry 16:43-47) | INCLUDE | T4 | Classic on the subjective axis, misdiagnosis, dose-related dysphoria. Gate-4 anchor. **Also in blind/.** |
| Metoclopramide-akathisia/propranolol case report 2021 (IJMRHS 10:110-117) | INCLUDE | T4 | Antiemetic trigger (G5) + propranolol response; literature-review section. **Excluded from blind/ (post-2011).** |
| D1-D2 heteromer review (Hasbi/George/O'Dowd-lab material, undated, cites ≤2014) | INCLUDE — ADJACENT DOMAIN ONLY | T5 | Phase 3 analogise input (anhedonic depression, NAc D1-D2 heteromer, TAT-D1). Never phenotype evidence; provenance unclear so floor tier. **Excluded from blind/.** |
| adxs_clean.md | INCLUDE — T5 tertiary, two permitted uses | T5 | Mining cited primary sources; subjective-axis vocabulary. Never citable itself. |
| adxs_combined.md | INCLUDE — same restrictions | T5 | Fuller variant of the same scrape. |
| Patent landscape run1 | INCLUDE — hypothesis nodes | T5 | Records what has been proposed and tried, incl. unpublished-failure directions. |
| Patent landscape run2 | INCLUDE — hypothesis nodes | T5 | Overlapping second pass; deduped into sources/patents.json. |
| sources/patents.json | DERIVED | T5 | Structured, deduplicated hypothesis nodes with filing years. |

## Excluded or restricted (by rule, not by accident)

| Item | Decision | Reason |
|---|---|---|
| Facebook/Reddit patient corpus (<archive>/aka data/, <archive>/akathisia-reddit-attribution.html, akathisia_search_results_CLEANED.json, keywords.txt, akathisia_ml_project.md, project_*.doc) | **EXCLUDED BY SCOPE** | akasynth uses published literature and patents only. The corpus belongs to `aka`, carries an unresolved consent/IRB question, and is deliberately absent from this project's inputs. A mechanism paper does not need it; excluding it removes the largest governance risk at zero scientific cost. |
| akapath records (1,223 pathways, 99.3% at evidence floor) | NOT EVIDENCE — hypothesis pool only | May seed candidate models under the anchoring rule (no advantage, origin-tagged); never cited as evidence. Nothing from akapath enters blind/ (records are not pre-2011 literature). |
| RLS literature generally | EXCLUDED | Not the phenotype. Night-time predominance, dopamine-agonist responsiveness, and iron link overlap — which is exactly why pooling is contamination. |
| Opioid-withdrawal restlessness | EXCLUDED | Not the phenotype (see Ferré exception above). |
| Loonen-Stahl 2011 + Loonen 2023 + all post-2011 sources in the blind arm | EXCLUDED FROM BLIND/ | Phase 1 held-out validation requires the pre-2011 arm to be clean of the 2011 account and everything after it. |
| Patents filed after 2010 in blind/ | EXCLUDED FROM BLIND/ | Mechanical year filter; only filings ≤2010 (mirtazapine 1999, NK-1 1999, acamprosate 2000, Merck D2/5-HT1A 2001, RLS-iron 2006, DA-antagonist-related earlier families) may enter as hypothesis-pool entries. |
| ADXS editorial thesis ("ADHD is a chronic stress disorder") | REJECTED AS PRIOR | Importing ADHD constructs wholesale would smuggle in an ADHD-shaped prior. Its vocabulary is used only for decomposing the subjective axis (Gate 4), where clinical scales are weak. |
| Wu et al. 2023 ENP 72:40-49 dose-response meta-analysis | TO RESOLVE (not on disk) | Referenced by Loonen 2023; a T1-class source for incidence/dose data. Chase via Crossref/E-utilities; include in main corpus. |

## Known-positive calibration set (presence, not rank)

propranolol, mirtazapine/mianserin, benzodiazepines, vitamin B6. From Burke 1989 also:
reserpine/tetrabenazine improve **tardive** akathisia — which is simultaneously evidence FOR
dopamine-depleter efficacy (tardive) and a paradox FOR the simple hypodopaminergia story
(acute akathisia from D2 blockade looks like pharmacological dopamine depletion, yet depleters
help tardive and the withdrawal-reversal of G3 exists). Carried, not harmonized.

## Appendix: ADXS mining results (2026-08-29)

The brief expected the ADXS scrape's cited primary sources to be "the actual asset". Measured
reality: across 7.7M characters there are **6 unique PubMed links** (all ADHD-focused,
none akathisia-specific), 2 DOIs, and **5 mentions of akathisia** — of which one conjoins
"RLS (akathisia)" (the exact pooling the phenotype gates forbid), and the others wrap
akathisia inside the ADHD-receptor-density editorial thesis. Verdict: the ADXS mining use
case yields nothing citable; the vocabulary use case yields little beyond what Van Putten 1975
and Ball 1985 already provide with real provenance. ADXS is demoted to negligible input and
the RLS≡akathisia conflation is itself recorded as a documented contamination instance.

---

## Run-2 curation decisions (2026-08-30)

1. **`docs/PHENOTYPE-GATES-PRE2011.md` created as the blind-operative gates document.** Run 1
   disclosed that blind agents saw the 2024 treatment-calibration revision (leak (a)). The
   pre-2011 version restates all five gates from the blind corpus only (Ball 1985, Van Putten
   1975, Burke 1989 + the resolved blind evidence base). Mechanical diff:
   `runs/GATES-DIFF.md`. Dropped constraints (each unsupported by the blind corpus) are
   recorded here and in the run-2 report — NOT in the blind doc itself, which must remain a
   clean pre-2011 document. Drops: the passive-motion clause of G2 (its only pre-2011-in-time
   support, Smith 1998, is not part of the blind corpus; the knowing-session corpus carries it
   — see run-2 report §3); the TCA trigger clause of G5; mirtazapine/trazodone/B6 from the
   calibration set; the biperiden-chronic-oral NMA nuance in G1 (replaced by the corpus-native
   Van Putten biperiden-reversal tension); the Ferré 2024 and iron-exception paragraphs.
2. **No new sources added to the blind corpus.** The blind corpus remains exactly the run-1
   set (3 fulltexts + patents ≤2010). New blind models cite pre-2011 literature resolved by
   `tools/apply-refs.mjs` under the blind year cap (pubdate ≤ 2010 enforced at resolution,
   and post-2010 evidence zeroed by `score-all.mjs --blind`).
3. **Blind-arm seed derivation (run 2).** 15 additional blind models (5 generators × 3 disjoint
   seeds; total n = 18 with run 1's three). Seeds were derived from the pre-2011 corpus itself,
   not from a list of expected mechanism classes, and contain no accumbens-subregion,
   compartment-split, or target-account vocabulary. Seed → corpus anchor table is in the
   run-2 report; generators were restricted to `docs/PHENOTYPE-GATES-PRE2011.md` +
   `blind/sources/**` + `blind/evidence/index.json` and forbidden from reading any knowing-arm
   or sibling-blind content.

---

## Patent refresh (2026-10-13)

The maintainer tested PatSnap Eureka on three queries (akathisia/DBH/ADCY5 patents, Loonen–Stahl
shell/core, ventral-striatum dopamine models) and asked whether patent finding should enter
the program. Full record: `runs/PATENT-REFRESH-2026-10-13/REPORT.md`.

| Item | Decision | Tier | Why |
|---|---|---|---|
| PatSnap answers (prose) | NOT STORED | — | AI-generated summaries; the 2026-09-25 ruling keeps chat-derived content out of repos. Only the patent numbers were used. |
| `sources/patents-refresh-2026-10-13.list` | INCLUDE — input | T5 | 53 new numbers from the answers + the 35 existing nodes. |
| `sources/patents-registry-2026-10-13.json` | DERIVED | T5 | `tools/patent-registry.py`: status, family, claim text, akathisia and DBH/ADCY5 mentions, read from Google Patents; sha256 per page. |
| Trapidil EPS family (Sinopia; US20230201205A1 + 4) | INCLUDE — hypothesis node | T5 | Akathisia in dependent claims; claim 8 names "withdrawal or 'rebound' akathisia". |
| McLean akathisia diagnosis (EP1573440B1, US20040002636A1) | INCLUDE — hypothesis node | T5 | Akathisia in independent claim 1. Measurement, not treatment. |
| GlyTech DK2872139T3, US10660887B2, EP3263108B1, CA3067162A1 | ATTACHED to existing nodes | T5 | Same Google Patents family as US9486453B2 / ZA202000193B; recorded as `equivalents_added`, no new node. |
| `sources/patents-targets.json` (10 DBH, 2 ADCY5 families) | INCLUDE — target lookup only | T5 | Owner-named targets. None mentions akathisia. Not hypothesis nodes; not read by apply-refs. |
| DalCor WO2020178443A1 family | EXCLUDED | — | ADCY9 patent; ADCY5 only inside isoform lists. |
| Adenylate cyclase type IV filings (WO2002033100A2, AU2002215029A1) | EXCLUDED | — | Not ADCY5. |
| Registry block on the 35 original nodes | INCLUDE — additive | T5 | Original fields kept as written. Where they disagree with `registry`, `registry` is the patent text (e.g. CA2367015A1 and WO2017119936A1 never use the word). |
| New ≤2010 nodes in `blind/sources/patents-pre2011.json` | NOT PROPAGATED | — | Blind corpus frozen since run 2 (decision 2 above). McLean (filed 2003) stays out of blind/. |

Standing decisions from the same review:

1. **No standing patent lane.** Patents cap at T5 and cannot move a score, and PatSnap's
   per-run recall and classifications vary (report §PatSnap). Refreshes happen by
   number, through `tools/patent-registry.py`, when a specific question needs them.
2. **Deferred: per-target patent lookups** for the KarXT-style drug lane, once the target
   census has a shortlist. `patents-targets.json` is the pattern.
