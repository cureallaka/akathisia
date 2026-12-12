# B18 first-pass completion and count erratum

Independent GPT-latest first-pass review of `mtep`, `nebo`, `sarco`. No dual-review claim. Original inputs, graphs, ratings-v2, snapshot, UI and builds were not edited. No OpenEvidence or new literature research was performed.

## Saved deliverables and validation

- Manual draft: `drafts/B18.json`
- Strict-helper materialized original review: `reviews/B18.json`
- Command: `node tools/materialize-rank-v3-review.mjs rank/repass-v3-20261015/drafts/B18.json B18`
- PASS: exact assigned records/items; immutable raw + graph hashes; quote substrings; citation indices; enums; cross-field state contract; both graph reviews; atomic first save.
- Helper used `validateRecord(..., {semanticGuard:false})`; scientific source/timing reconciliation remains the parent's responsibility. This is not a claim of final builder/browser acceptance.
- Draft SHA256: `ee26a762ca17c9f8637acab213d0c8725eccefc2a60ac77944eca179be7fab69`
- Review SHA256: `535244877ad19a2c6223065fff4cba3e39a6e1e5216e10bfcac46d5f7c5b7c58`

## Complete reading and output counts

CONTRACT.md all133 lines; REVIEWER-INSTRUCTIONS.md all29 lines; assignments B18 confirmed.

| Record | Complete reading lines | Item decisions | Claims | Explicit claims:[] decisions | Graph1 nodes/edges | Graph2 nodes/edges |
|---|---:|---:|---:|---:|---:|---:|
| mtep | 1101 | 24 | 27 | 7 | 27 / 27 | 60 / 65 |
| nebo | 562 | 18 | 16 | 7 | 15 / 16 | 26 / 30 |
| sarco | 1039 | 22 | 32 | 4 | 25 / 27 | 49 / 58 |
| **Total** | **2702** | **64** | **75** | **18** | **67 / 70** | **135 / 153** |

All assigned reading lines read in contiguous manageable read-tool chunks without capped responses; all raw source fields/items, summaries, questions, historical selections, full graph1 and graph2 content/revisions/pass2 material, every `$graph1`/`$rawRecord` reference and complete citation dictionaries reviewed. Across6 graph versions:202 node representations and223 edge representations; all overflow arrays empty. References and repeated graph representations are not independent studies.

**Count erratum to immutable first-pass review:** `mtep.graphReview.graphs` says29 graph1 nodes, and `nebo.graphReview.graphs` says16 graph1 nodes. Correct actual original node-array counts are27 and15 respectively (above). These were prose counting errors, not missing reading. Graph1 neboglamine has16 **edges**. The original materialized review is deliberately preserved rather than silently overwritten. This note does not change item decisions or source hashes.

Claim kinds (all phenotypes, not scored support): harm4; unassessed8; context12; mechanism15; tolerability_null16; benefit18; efficacy_null2. These totals are representations, not deduplicated studies or akathisia evidence counts.

## Eligible AK observations and timing

Only sarcosine has eligible direct human AK claims:5 BARS comparative-null representations, conservatively2 stable trial identities after deduplication:

1. `Lane2005 sarcosine-D-serine acute-exacerbation schizophrenia RCT` — acute/0; human/0 Lane2005 portion; inv/0 Lane2005 portion. Endpoint BARS0.8±1.7 versus placebo0.7±2.2, P=.53. Low EPS, risperidone background, benztropine and limited movement-outcome power retained.
2. `PMID:15023571 sarcosine antipsychotic-add-on schizophrenia RCT 2004` — human/0 and inv/0 portions.

Both use states `["unspecified"]`: acute schizophrenia or6-week exposure alone does not document acute AK onset. They are tolerability_null, not symptom benefit, zero events, equivalence or low real-world incidence. No eligible AK benefit/harm, MTEP/neboglamine AK observation or explicitly identified animal AK-like finding. Other endpoints and unassessed/mechanism/context/efficacy_null claims use states `[]`.

## Omissions, overlaps and disagreements retained

Review arrays contain13 omission entries,16 duplicate/overlap entries and12 disagreement entries (mtep4/5/4; nebo4/4/3; sarco5/7/5). No assigned source item omitted. Important findings:

- MTEP rat/primate LID and catalepsy/rigidity are not AK. NAM human trials used other named agents; ordinary AE-table omission is unassessed for AK. Dyskinesia AEs, akinesia comparison, mixed class motor findings, dt-hamster nonresponse and graph-only mavoglurant clinical efficacy failure remain visible. Raw mech/2 reduced-glutamatergic-drive inference contrasts with graph e18 primarily-MPEP extracellular NAc glutamate increase; compartment and tested-ligand reconciliation is needed.
- Neboglamine unchanged basal locomotion and dorsolateral-striatal FLI are actual non-AK endpoints, not anti-akathisia. The repeatedly cited2010 rat experiment is one study family. Glycine/D-serine/D-cycloserine AIMS/SAS/VCM or PD-model results are other-agent/target precedents, not neboglamine clinical AK evidence. Human neocortex slices are assay evidence, not an exposed clinical human cohort.
- Sarcosine BARS targeted null must not be replaced with generic schizophrenia efficacy or discarded because historical status said insufficient. Clozapine augmentation efficacy_null is separate from generic EPS null and missing individually reported BARS outcome. Pooled no-signal prose is not another independent targeted AK null.
- Sarcosine inv/2 low AIMS/clinical-null description coexists with a P=.046 lower-comparator contrast. Arm identity and values are not supplied; preserve as an unfavorable relative-score tension/context pending reconciliation, not incident AK harm or an erased null.
- Sarcosine bio/2 mixes sarcosine MRS assertion with a1998 TD-marker citation. Graph p23 supplies actual2015 MRS trial references; original item citations were not silently repaired or presented as independent verification.
- Graph-only sarcosine e27 PMID24523591 irritability/inner tension at2g with citalopram/quetiapine and p31 PMID25784808 hypomania after10–12weeks with venlafaxine/olanzapine are observed **non-AK** activation/affective reports. Dose/co-medication/resolution and causality limitations remain. p31 is a PULSAR participant, not automatically independent of that trial; e27 is a distinct report with possible program overlap unresolved. Dose reduction to resolve symptoms is not withdrawal-emergent AK.
- Lane2005 BARS/SAS/AIMS are different outcomes in one trial.2004 trial is distinct. Meta-analysis overlaps both. MTEP dipraglurant/mavoglurant initial AE bundle overlaps separate human representations; parent should split bundle to canonical trial identities before any non-AK evidence counting. No extra independent trial is asserted by that bundled representation.
- PULSAR biomarker/MRS publications and within-program case need cohort overlap handling. Bitopertin/ALX5407 repeated mechanism/inventory statements share trials. Glycine/D-cycloserine VCM evidence crosses neboglamine/sarcosine records and is not multiple independent sarcosine studies. Duplicate dictionary IDs/titles are explicitly listed in review.

No genuine blocker. This note reports the preserved review and limited count correction; final scientific reconciliation and acceptance are not claimed.
