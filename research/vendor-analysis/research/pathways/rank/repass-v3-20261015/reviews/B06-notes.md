# B06 independent GPT-latest full-corpus first-pass review

## Saved outputs and validation

- Manual draft: `rank/repass-v3-20261015/drafts/B06.json`.
- Materialized immutable first-pass review: `rank/repass-v3-20261015/reviews/B06.json`.
- This complete result note: `rank/repass-v3-20261015/reviews/B06-notes.md`.
- Materialization command: `node tools/materialize-rank-v3-review.mjs rank/repass-v3-20261015/drafts/B06.json B06` from `vendor-analysis/pathways`.
- Materializer passed: **3 records, 76 explicit item decisions**, exact assigned coverage, immutable prereview input/item hashes attached, source/graph hashes checked, exact whitespace-normalized quote checks passed.
- Additional independent mechanical check called `validateRecord` from `tools/rank-v3-evidence.mjs` on all three materialized records against `input-manifest.json`: **passed**, including enums, citation indices, state/kind/phenotype/domain combinations and semantic guard.
- One initial aggregate-check invocation failed because PowerShell/native argument parsing removed JavaScript string quotes. The check was rerun as a PowerShell here-string piped to Node and passed. This was not a corpus/schema failure, and no source files were changed to fix it.

## Exact full reading and item coverage

Completely read CONTRACT.md (133 lines), REVIEWER-INSTRUCTIONS.md (29 lines), assignment, helper and relevant strict validation code. Read every line of each assigned lossless packet in sequential read-tool chunks, without skipped/capped lines:

| Record | Full reading | Item decisions | Claims | Empty claim arrays | Eligible representations | Eligible direct representations |
|---|---:|---:|---:|---:|---:|---:|
| fencl | 1–1336 | 22 | 30 | 0 | 0 | 0 |
| fenfl | 1–1531 | 30 | 51 | 0 | 2 | 0 |
| breti | 1–966 | 24 | 33 | 0 | 5 | 0 |
| **Total** | **3833 lines** | **76** | **114** | **0** | **7** | **0** |

The full reading includes complete raw source findings, all mechanisms/biomarkers/human reports/inventories, state metadata, summaries/open questions, BOTH full graphs per record (six complete graph versions), every graph1/rawRecord lossless reference, overflow, quantitative values/conditions, revisions, pass2 verdicts/search gaps/reconciliations, historical selections and complete citation dictionaries. No fresh external literature/OE requests were made. This is one independent first-pass review, not dual independent review or primary clinical verification.

Claim kinds (these are source representations, NOT independent-study or support totals):

- fencl: 8 context, 4 harm, 5 unassessed, 8 benefit, 5 mechanism = 30.
- fenfl: 12 unassessed, 7 context, 22 harm, 4 mechanism, 4 benefit, 2 tolerability_null = 51.
- breti: 8 unassessed, 11 harm, 7 context, 6 mechanism, 1 benefit = 33.

All 76 items have manually authored source-specific reasons and explicit claims; no automatic blanket classifications or source-text regex exclusions were generated. Non-akathisia findings are retained, not erased because ineligible for akathisia support.

## Primary scientific dispositions and historical disagreements

### fencl — pCPA/fenclonine

1. **No demonstrated diagnosed human akathisia or explicit animal akathisia-like observation**. Report-search gaps are unassessed, not measured absence of harm or failed treatment endpoints.
2. Historical acute anti selections mech/0, mech/1 and acute/0 concern **physostigmine tremor, neuroleptic catalepsy and reduced open-field exploration**, not akathisia improvement. Those actual findings remain in other-phenotype/context lanes.
3. acute/1 has two retained animal activity effects: transient hyperactivity/partial insomnia 1–2 days after a single dose (PMID:6452888), and increased daytime activity peaking day 3 of repeated dosing (PMID:153478). Neither is an explicitly akathisia-like model; neither cancels the early hypolocomotion finding.
4. inv/2 preserves anti-cataleptic benefit with amine-depleting neuroleptics, weak/absent effects with direct D2 blockers, weak reserpine action, and loss of WAY-100635 catalepsy enhancement as different challenge contexts. Weak/absent efficacy is not a tolerability null.
5. inv/4's 5,7-DHT/5-HT2 antagonist VCM reduction is **other-tool dyskinesia**, not pCPA tardive-akathisia benefit. Its **transient increased m-CPP oral dyskinesia** is separately retained.
6. 5,7-DHT terminal destruction is not equivalent to pCPA reversible synthesis depletion; graph2 e7 explicitly establishes this limitation. Graph2 p21's acute apomorphine stereotypy/amphetamine locomotion potentiation, p36's conditional DA effects and p37's tacrine/physostigmine tremor attenuation are graph-only/different-phenotype context, documented by precise paths/citations in graphReview.
7. The named catalog (S)/L agent is narrower than the largely DL-pCPA/methyl ester study literature. This stereochemical/form uncertainty is explicit, not silently promoted to pure-enantiomer evidence.

### fenfl — fenfluramine

1. **No demonstrated named-agent diagnosed akathisia or explicit animal akathisia-like observation**. Generic serotonin-syndrome symptom lists and overdose agitation/restlessness/tremor/twitching do not establish fenfluramine akathisia. These toxicity outcomes remain retained as actual other phenotypes.
2. Clinical comparator-relative harms retained: tremor **3–9% vs 0%**, ataxia/balance/gait **7–10% vs 1%**, stereotypy **5% vs 0%** in Dravet trials; separate historical autism cohort increased stereotypy **2/13**, reversible on dose reduction (dechallenge, NOT withdrawal emergence). FAERS muscle twitching/agitation/balance signals are retained with causality/reporting limitations.
3. FAERS no highlighted akathisia signal and trial none-coded statements are classified **unassessed**, not targeted tolerability-null endpoints, because supplied text lacks term-specific negative estimates/assessment details. Parent reconciliation may review this ascertainment judgment, but it must not infer zero events from signal omission.
4. Pediatric movement-disorder meta-analysis (human/2 and inv/8) explicitly assessed a composite endpoint and found no significant increased risk difference: **eps_unspecified / tolerability_null**, no akathisia state. Nonsignificance is not equivalence, no events, or tardive protection. Historical tardive anti inv/8 is therefore rejected as akathisia support.
5. Catalepsy reversal (PMID:8386235 haloperidol rat; PMID:9629997 NECA mouse) and neurosteroid catalepsy potentiation (PMID:11292445 mouse) remain distinct other-phenotype benefit/harm contexts.
6. **Important full-graph contradiction:** graph2 **pn_motor / p51** explicitly records **PMID:2972934 (Broekkamp 1988)**: **no effect on haloperidol catalepsy and enhanced morphine catalepsy**, contrary to raw mech/2 + inv/9 + summary's suggestion of consistent reversal. This is a graph-only **catalepsy efficacy-null plus catalepsy harm**, NOT an akathisia safety null. Both are visibly documented in graphReview/cautions; no fictitious raw item was created.
7. SSRI review PMID:8909330 supplies class akathisia harm with **unspecified timing** (acute/2 and human/4 duplicate representations), not direct fenfluramine harm. Serotonin release/5-HT2A/2C mechanisms remain inferred and unscored.
8. Vendor fumarate identity is unverified; approved Fintepla is **hydrochloride**. Parent and norfenfluramine-only receptor data are distinguished. General receptor/interaction cautions are not observed harms copied to this row.

### breti — GM-2505/bretisilocin

1. Phase1 SAD n=48 (acute/0, human/0, inv/0) did not specifically assess akathisia; mild psychedelic AE tables not listing it are **unassessed**, not tolerability-null evidence. PhaseIIa inv/1 has no granular frequency/motor result; absent frequency data are not zero events.
2. **No demonstrated direct GM-2505 human akathisia or explicit animal akathisia-like observation**. Head-twitch, motor activation, oral dyskinesia, anxiety, HPPD and receptor adaptations are not akathisia diagnoses.
3. Actual **class-only** SSRI/SNRI BARS cohort PMID:39374042 retained: **50/198 (source describes 25%) developed akathisia within 4–8 weeks**, acute in acute/1. human/1 repeats the same cohort but omits timing, so locally unspecified pending canonical same-study timing reconciliation. These cannot become two independent studies or an acute+unspecified replicated signal.
4. Named antidepressant VigiBase associations retained by phenotype: citalopram/escitalopram/mirtazapine/paroxetine akathisia (**unspecified timing**), fluoxetine/paroxetine dystonia, venlafaxine TD. No GM-2505 data. Mirtazapine does not have uniform SERT-inhibitor/agonist pharmacology; broad antidepressant class labels are qualified.
5. Review of 17 SSRI/SNRI akathisia cases split into **days-to-weeks acute cases** and the explicitly **paroxetine tardive-akathisia case**. Discontinuation/propranolol resolution is not withdrawal onset; no >3-month persistence invented from a tardive label.
6. Opposite-ligand **mirtazapine/cyproheptadine treatment benefit** retained with relation opposite and unspecified timing, not eligible row support and not inverted into GM-2505 harm. Apparent mirtazapine treatment benefit and PV association are distinct contexts, not cancellation.
7. Full graph explicitly qualifies SERT identity/substrate mechanism as inferred despite demonstrated rat-synaptosome serotonin release. 5-HT2C/DA and absent-antagonist-protection chains remain cautions. Short half-life/single/intermittent exposure cannot establish withdrawal, tardive or persistent safety.
8. HPPD is persistent **perceptual**, not motor. Chronic-akathisia SPECT case PMID:34566725 is one background biomarker case repeated in chronic_persistent/0 and bio/2, unrelated to GM-2505 exposure.

## Stable clusters and overlaps requiring parent reconciliation

- fencl mech/0 + inv/1 + graph2 p37 physostigmine component: PMID:11166949. Tacrine components in graph2 are other specific studies, not extra akathisia support.
- fencl mech/1 + inv/2 1979 catalepsy title corresponds to fenfl **PMID:40649** (cross-row canonical bibliographic mapping); 1975 synthesis-inhibitor and 2000 WAY-100635 studies are not automatically independent replicas of the same claim.
- fencl bio/2 + human/1 one 1979 CSF/tremor cohort; bio/0 genetic/iron 2026 and iron 2020 reviews have likely shared underlying studies, also cross-row fenfl iron literature.
- fenfl acute/2 + human/4 (+ mechanism/inventory summaries) = one PMID:8909330 SSRI case-review claim cluster, unspecified timing. Proportions among 71 selected EPS cases are not exposed-patient incidence.
- fenfl human/1 + inv/1 therapeutic tremor + inv/2 Dravet stereotypy + inv/3 ataxia/balance = conservatively **fenfluramine-Dravet-RCT-label-motor-safety-family**. Label and trial summaries are repeated representations; pooled source ranges do not permit precise individual-trial splitting.
- fenfl human/2 + inv/8 same pediatric meta-analysis; likely overlaps trial/label source pool, not independent replication.
- fenfl human/0 + inv/0 + inv/3 FAERS balance + inv/4 twitching = **fenfluramine-FAERS-2020-2024-overlap-family**. Different analyses/report counts over the same database/years do not establish independent patients.
- fenfl mech/2 + inv/9 + graph2 p51 repeat PMID:8386235 and PMID:9629997 benefits. PMID:2972934 is a distinct conflicting study and must not be netted away.
- breti acute/0 + human/0 + inv/0 same Phase1 SAD; withdrawal/0 cites its missing assessment, not another trial. inv/1/graph e38 secondary PhaseIIa reports are one NCT06236880 study.
- breti acute/1 + human/1 one PMID:39374042 cohort; canonical timing must reconcile explicit acute onset versus unspecified local summary without independent double-counting.
- breti human/3 is a review containing acute and tardive subclaims, not 17 newly independently verified cases. Exact overlap with older reviews and VigiBase reports uncertain, explicitly flagged.
- HPPD review and extended-difficulties cohorts can overlap; not motor evidence. General serotonin/akathisia mechanisms and biomarkers cross many family rows; cross-row totals are not independent-study counts.

## Counts are not final evidence scores

Seven mechanically eligible claim representations remain, all **class** harm: two fenfl representations of one SSRI review, and five breti representations with four study/case labels (including duplicate PMID:39374042 with local timing discrepancy). There are **zero eligible direct observed akathisia/akathisia-like representations** across B06. Opposite-ligand benefit and all other phenotypes/mechanisms/unassessed claims remain visible but unscored. Final clustering/class-boundary/timing decisions belong to family/adversarial reconciliation; no clinical risk, incidence, independent-study-count or treatment ranking is claimed.

No source, graphs, ratings-v2, frozen snapshot, UI, build or implementation files were edited. No background jobs or child agents were started. Complete source-specific decisions and full graph reviews are saved in the JSON outputs, not only this summary.
