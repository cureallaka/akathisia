# B31 independent first-pass review receipt

## Saved outputs and coverage

- Manual all-item draft: `drafts/B31.json`.
- Immutable materialized first pass: `reviews/B31.json`.
- Review SHA256: `51f33c8384d5e5796fa8ca89344122ee7e503a6564756356a5b076cb1f585a7d`.
- CONTRACT.md read completely, lines 1–133; REVIEWER-INSTRUCTIONS.md read completely, lines 1–29.
- Complete reading inputs, every line through END: edara 1–1511; mblue 1–1487; ss31 1–1324. Total 4,322 reading lines, all raw non-item fields and items, both complete graphs, graph1/rawRecord references, overflow, conditions, quantitation, warnings, pass2 history/verdicts/reconciliations, old selections and citation dictionaries.
- Independent first pass only, not dual independent review or primary clinical verification. No new literature/OE. No source, graph, ratings-v2, snapshot, UI or build edits.

| Record | Explicit item decisions | Claims | Eligible AK representations | Timing |
|---|---:|---:|---:|---|
| edara | 21 | 23 | 3 reporting-surveillance nulls | unspecified only |
| mblue | 20 | 25 | 0 | no eligible AK observation |
| ss31 | 22 | 27 | 6 routine-AE AK null representations | unspecified only |
| **Total** | **63** | **75** | **9 representations, not 9 independent studies** | |

No eligible AK benefit, AK harm or explicitly AK-like animal observation was identified. This means no eligible evidence in those lanes, not no real-world risk.

## Materialization and validation

Executed from pathways:

```
node tools/materialize-rank-v3-review.mjs rank/repass-v3-20261015/drafts/B31.json B31
```

Helper succeeded: 3 records, 63 explicit item decisions. It checked exact assigned coverage, all nine pinned raw/graph file hashes, exact item keys and normalized-whitespace quote containment, and both graph reviews, then attached immutable prereview hashes. No existing review was overwritten.

An additional no-write Node validation passed with `errors: []`: exact record/item coverage and record/item/manifest hashes; all nine raw/graph file bytes against manifest; required claim strings; phenotype/relation/domain/kind enums; citation-index bounds and uniqueness; quote containment; state values/uniqueness and no mixing unspecified with specific states; non-AK and unassessed/efficacy-null/mechanism/context states empty; observed eligible human AK/animal AK-like observations require state or unspecified. The first inline invocation had Windows native quoting syntax failure; re-executing the validator through a PowerShell here-string/stdin resolved the invocation, with no file changes.

## Important scientific distinctions and old-selection corrections

### Edaravone

- human/0, human/1, inv/0 explicitly identify no detected/reported AK signal in exposed FAERS analyses. Retained as **limited surveillance tolerability-null**, never therapeutic protection, zero events, equivalence or proof of safety.
- human/2 enumerates **only adverse reactions ≥10%**. Its AK/EPS omission is **unassessed**, not a null. acute/0 is a broad reporting-absence paraphrase rather than an independently ascertained acute endpoint.
- FAERS median onset of 43 days concerns all AEs; it is not AK timing. Inventory tags naming four states do not document each state's follow-up. All eligible nulls are unspecified.
- inv/2 catalepsy/PD-model motor protection, MDA/GSH/3NT and TH/VMAT2/neuron preservation do not establish AK benefit. RLS is not AK; iron lowering versus RLS brain-iron deficiency is an unresolved potentially countervailing hypothesis.
- Graph2 conditional harms/benefits were preserved in graphReview, including depressed mood/confusion FAERS association versus preclinical/limited-human mood benefit, intrinsic AKI signals versus cisplatin rescue, hemorrhagic-transformation signal versus MMP9/BBB protection, and dose/context-specific apoptosis/reproductive effects.

### Methylene blue

- Real, sometimes fatal serotonin toxicity with IV MB plus serotonergics is retained as **other human harm**. General syndrome-spectrum AK/restlessness membership is not a diagnosed MB-specific AK observation.
- Mouse catalepsy is parkinsonism-catalepsy harm, not AK-like behavior. L-DOPA dyskinesia benefit is dyskinesia, not tardive AK. Keep both directions independently.
- MAO-A/SERT effects are assay/mechanistic evidence, not observed AK. Label/common-CNS-list and no-located-case omissions are unassessed, not nulls.
- Critical raw/graph disagreement: raw acute/1, mech/2 and inv/2 identify directly tested MB; graph2 p63 says MB inclusion in PMID:17593355 was inferred from title/abstract matching. Raw assertion retained for traceability with an explicit unresolved tested-agent caveat; no primary verification claimed.
- Graph2 failed/conditional/mixed results remain context: failed LMTM phase3, unreplicated LBP effect, ifosfamide positive versus ineffective cases, extinction-conditional fear effects, inconclusive sensitization and retracted alpha7 claim. None becomes AK evidence.

### SS31

- Explicit no-reported-AK statements in identified self-report AE-capture RCTs support **qualified routine-surveillance nulls**, not therapy or proof of absence. No BARS/AIMS; trial exposure length does not establish acute onset or persistent AK duration.
- MMPOWER-3 appears in acute/0, human/0, inv/0; MMPOWER-2 in acute/1 and human/1; the dose-escalation trial in acute/1 and human/2.
- human/2 itself says **no movement-disorder AEs**, so its claim is composite EPS null with empty states, not automatically AK-specific. acute/1 separately explicitly asserts AK-negative data for that trial. Preserve this specificity discrepancy for reconciliation.
- MMPOWER-3 failed myopathy 6MWT/fatigue endpoints and other myopathy/FRDA motor function are not AK efficacy. MPTP monoamine/neuron preservation is a biochemical/histological proxy, not an AK-like behavioral model.
- MitoQ PROTECT is a different broad related-class PD efficacy-null, not SS31 AK tolerability or treatment evidence.
- Graph preserves injection-site/headache/dizziness/hypersensitivity harms, human cardiac failed endpoints versus animal benefits, SS31+NMN combination attribution, and clozapine iPSC-cardiomyocyte (assay, not CNS/EPS) rescue.

## Deduplication and reconciliation map

These are stable source-study identity mappings, not claims of independent-study counts:

- Edara human/0 and inv/0: PMID:39982214 FAERS 2017–2024. human/1 route-stratified 2025 FAERS and the additional 2025 safety-analysis title in inv/0/inv/1 likely overlap the same underlying reporting population. **Conservatively overlap-cluster all edara FAERS null representations pending reconciliation**; two title labels do not imply two independent cohorts.
- Edara human/2 label overlaps pooled first-six-cycle ALS safety PMID:28872919 and its graph/Study19 representations.
- Edara mech/4 and inv/2 behavioral anchor: PMID:21677777 rotenone PD model. bio/1 and inv/2 histological anchor: PMID:17429058 MPTP nigral protection. mech/0/bio/0 use a deliberately flagged two-source oxidative-protection bundle: PMID:17429058 + PMID:24948472; resolve its constituent aliases to the individual experiments before any non-AK study counts. No new study is implied by the bundle label.
- MB acute/1, mech/2, mech/3 catalepsy clause, inv/2, graph2 p63: PMID:17593355. MB mech/3 LID, inv/3, graph2 p32: PMID:30022547. Regional NO/monoamine biochemistry mech/2 and bio/3: PMID:20699087.
- MB acute/0/human/0/inv/1 serotonin narrative reuses PMID:17721552 and PMID:15784664 plus label/review clinical reports; unresolved clinical case overlap. acute/2/human/1/inv/0 repeat the FDA-label/reporting gap.
- MB mech/5 and inv/4 MPTP/BDNF: PMID:29882218; MPP+ cells PMID:34352280 and chronic MPTP/probenecid motor function PMID:29684508 are different contexts.
- SS31 MMPOWER-3 canonical PMID:37268435 (dictionary C6, even where C60 ID null); MMPOWER-2 2020 crossover n=30; 2018 dose-escalation n=36. These are three study identities represented six times as AK nulls, not six studies. Participant-level inter-trial overlap not supplied.
- SS31 mech/0/inv/2/graph p22-p23: 2009 MPTP peptide experiment. SS31 and SS20 arms are not independent SS31 studies. mech/4/inv/3/graph p16-p17: 2021 FRDA mouse study. mech/3/inv/4/graph e6: same 2026 alpha-synuclein assay title, DOI unresolved.
- Cross-record background overlap: 2026 caudate tNAA TD study edara/SS31; 2020 iron meta-analysis SS31/mblue resolves PMID:32444336; 2026 genetic/iron review PMID:42349828 may overlap 2020 cohorts. General TD oxidative reviews/model PMID:10748322 also recur. None is a current-agent intervention merely by appearing in another row.

## Remaining disagreements/limits

Detailed per-item reasons and record-level omissions/duplicates/cautions/disagreements are in the full JSON. Priority adjudication issues are: (1) explicit but insensitive FAERS term-surveillance negative versus a merely selective AE list; (2) SS31 source no-AK wording versus composite/common-list specificity, with no primary trial tables checked; (3) MB catalepsy tested-agent attribution conflict; (4) bibliography/cohort overlap and noneligible biochemical bundle aliases. These require reconciliation, not silent overwriting of this first-pass review or source records.
