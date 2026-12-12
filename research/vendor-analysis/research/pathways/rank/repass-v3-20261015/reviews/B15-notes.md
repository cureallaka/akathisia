# B15 independent first-pass review — coverage, validation and reconciliation notes

## Saved artifacts

- `drafts/B15.json`: manually authored every-item decisions.
- `reviews/B15.json`: first immutable materialized review; 3 records, 80 item decisions, 115 claims.
- Reviewer: `openrouter/~openai/gpt-latest`. This is one independent first pass, not dual review or primary clinical verification.

| Record | Decisions | Claims | Explicit claims:[] dispositions | Provisional eligible claim representations |
|---|---:|---:|---:|---:|
| ulot | 27 | 48 | 3 | 15 (3 harm, 12 tolerability_null) |
| vmat2 | 31 | 42 | 4 | 10 harm |
| phenyl | 22 | 25 | 4 | 0 |
| Total | 80 | 115 | 11 | 25 |

These are source representations, **not deduplicated studies, final scores, event incidence or independent evidence counts**. Repeated study/endpoint claims and pooled overlap remain explicitly described in each record's duplicates array. Opposite-direction depleter benefits are present but not eligible for upregulator support.

## Complete reading

Read all of CONTRACT.md (133 lines), REVIEWER-INSTRUCTIONS.md (29), assignment B15, and every line of:

- reading/ulot.md, lines 1–1160.
- reading/vmat2.md, lines 1–945.
- reading/phenyl.md, lines 1–705.

Total complete per-record reading: **2,810 lines**. Includes raw item and non-item fields/open questions/summaries, both graph versions, every referenced identical `$graph1` field/node/edge, `$rawRecord`, graph pass2 summaries/verdicts/searched negatives/reconciliations, historical selections and full citation dictionaries. Reads used sequential manageable chunks; none were capped or skipped. No OE, web/new-literature retrieval or primary-source verification performed. Originals, graphs, ratings-v2, snapshot, UI and builder were not edited or run.

Exact frozen graph top-level counts (overflow is additional context, read completely):

| Record | graphs nodes/edges | graphs2 nodes/edges |
|---|---:|---:|
| ulot | 33 / 37 | 65 / 76 |
| vmat2 | 22 / 29 | 45 / 58 |
| phenyl | 19 / 25 | 31 / 40 |

## Validation and explicit errata

1. Materialization helper verified assigned records/items, immutable raw/graph hashes, normalized exact source quotations, citation indices, enums and state-kind combinations, then atomically saved reviews/B15.json. One draft quotation had been taken from raw context rather than substantive item text; this was corrected **before first save** to the exact finding text at vmat2/chronic_persistent/0.
2. Original materialized review has **not been overwritten**.
3. Two minor graph-review prose counts are incorrect in that original: ulot graph1 prose says 36 nodes, actual is **33**; phenyl graph1 says 23 nodes, actual is **19**. Edge counts are correct. These counts do not alter item decisions or actual reading coverage. Reconciliation should use the exact table above.
4. An additional `semanticGuard:true` audit found one lexical timing-guard rejection, vmat2/withdrawal/0 claim 0. Its source expressly says **“A single imipramine discontinuation report of emergent akathisia”**, and raw context says **“within days of discontinuation”**. This is genuinely withdrawal-emergent; the guard's ordering/distance regex fails the wording. The same case is independently represented by inv/5, whose condition is “Imipramine withdrawal-emergent akathisia.”
5. Proposed reconciliation: add `timingSourceKeys:["inv/5"]` to vmat2/withdrawal/0 claim 0, retaining the same canonical study, imipramine subject, harm phenotype/domain and withdrawal state. This exact one-hop same-study timing anchor was tested **in memory**, and all 80 items then passed strict semantic validation. No files were written by that test. Do not downgrade the genuine event merely to satisfy lexical matching. Parent must author the accepted correction separately, preserving the original first-pass artifact.

## Main scientific choices and disagreements

### Ulotaront

- Preserve actual derived akathisia events, 0.68% versus 0.54% placebo, as reported/derived harm with rare-event ascertainment and causality limitations. A numerical difference is not proof of drug causation or statistically significant excess.
- Keep BARS-specific negative, composite EPS near-equality, FAERS-anchored comparative profile and no dose-response as distinct qualified null questions. No dose-response is not no events. Composite 3.3% versus 3.2% is not akathisia incidence.
- Faster AE resolution is descriptive recovery, not a therapeutic trial of established akathisia and not scored benefit.
- Actual parkinsonism, dyskinesia, tremor and restlessness events survive aggregate SAS/AIMS/BARS stability, but do not become AK.
- Conservatively use unspecified timing for these trial AK observations/nulls: follow-up length alone does not supply individual onset or persistence. Twenty-six-week exposure does not establish chronic_persistent AK freedom, nor make tardive detection intrinsically impossible. Withdrawal follow-up is absent.
- Phase2 NEJM trial PMID32294346 = DOI10.1056/NEJMoa1911772; derived-prevalence/FAERS reanalyses, OLE and pooled Hsu/DIAMOND overlap are explicitly flagged. OLE raw n156 versus graph n157 and PDP raw n39 versus graph n38 need reconciliation, not invented resolution.

### VMAT2 upregulator class

- No direct class intervention AK outcomes: lithium/TCA clinical AK events are **class-member** observations with separately documented rat/cell VMAT2 engagement, not proof that upregulation caused their effects.
- Lithium acute case has initiation days–weeks timing. Imipramine discontinuation event has genuine withdrawal timing despite historical insufficient status. Lithium withdrawal resolving AK is not withdrawal-emergent AK.
- Broad 28-antidepressant WHO withdrawal PV and unspecified broad antidepressant cases are background unless member-specific exposure is stated; no blanket class inheritance.
- DRBA tardive/persistent AK natural history is background. Actual suppression by reserpine/tetrabenazine is **opposite-direction** VMAT2 depletion benefit, not enhancer benefit/harm.
- SLC18A2 TD genetics, persistent clomipramine TD, lithium SILENT parkinsonism and oxidative buffering are retained in correct context/phenotype lanes, not AK state support. TD harm and opposing lithium-protective association coexist, with missing protective-cohort identity explicit.
- TCA review overlap is uncertain; reviewed case totals are not independent studies. “Acute” in one review summary does not date every case in other summaries. SILENT >2 months is not >3-month AK.

### Phenylpiracetam

- No eligible observed phenylpiracetam human AK or explicit animal AK-like evidence found. Regional exposure/FAERS nonflagging and no located reports are unassessed gaps, not safety negatives.
- R/S enantiomer experiments are components of the racemate. Structural parent piracetam is not an ingredient/metabolite; `component` follows the contract's parent convention, with explicit chemistry caveat for reconciliation.
- Piracetam TD/tardive-parkinsonism benefit and Cochrane ESRS therapeutic null are preserved separately; not AK or direct phenylpiracetam support. Possible trial overlap unresolved.
- Piracetam merely listed among agents **tried** for refractory AK has no supplied response or duration. Reject historical acute/persistent benefit attribution from that mention alone.
- Ordinary acute mouse locomotor stimulation versus chronic obese-model no-stimulation is not AK-like behavior or persistent safety evidence.
- Racetam arousal/agitation harms have class/partly anecdotal provenance per full graphs, despite stronger raw racemate attribution; not direct diagnosed phenylpiracetam AK.
- Raw mech/3 NET uncertainty conflicts with complete graphs' explicit sign-0/no NET/5HT effect. Raw mech/4 “unsupported” neuroleptic-like claim conflicts with graph2 p8/PMID23994920 phenotropil rodent apomorphine/5HTP/arecoline tests. Potential graph-only **arecoline-induced tremor benefit** is documented precisely in graphReview, not fabricated as a raw item or promoted to D2 binding/AK evidence.

No genuine access blocker. Remaining work is parent scientific/family reconciliation and accepted artifact corrections, not additional first-pass literature search.
