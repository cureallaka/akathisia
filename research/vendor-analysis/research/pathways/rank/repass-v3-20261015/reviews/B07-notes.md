# B07 independent first-pass review — completion and reconciliation notes

## Saved files and actual reading

- Manual draft: `rank/repass-v3-20261015/drafts/B07.json`.
- Immutable first materialization: `rank/repass-v3-20261015/reviews/B07.json`.
- Read complete CONTRACT.md (133 lines) and REVIEWER-INSTRUCTIONS.md (29 lines).
- Read every line, without omitted/clipped chunks, of reading/ariacf3.md **1–881**, reading/crocin.md **1–1492**, reading/tropi.md **1–1394**: **3,767 reading-packet lines**, complete raw source items, all raw summaries/open questions, both complete graphs, lossless references, complete citation dictionaries, historical selections, warnings/overflow and pass2 audit metadata.
- All `$graph1` references resolved to their previously printed exact graph1 content; all `$rawRecord` links resolved to complete raw source already read. No graph-only diagnosed akathisia observation absent from raw was identified; graph-only *dyskinesia* findings are explicitly documented below and in graphReview.
- This is one independent first-pass review, not dual review or independent primary clinical verification.

## Coverage and validation

| Record | Explicit items | Claims | Empty-claims items with specific reasons | Eligible AK representations |
|---|---:|---:|---:|---:|
| ariacf3 | 17 | 23 | 3 | 0 |
| crocin | 20 | 27 | 2 | 0 |
| tropi | 24 | 31 | 2 | 4 |
| Total | **61** | **81** | **7** | **4** |

Materialization command succeeded and attached immutable prereview raw/item fingerprints after checking assigned coverage, all raw+graph hashes, exact whitespace-normalized quotes, citation indices, enums, state-kind-domain combinations, and both graph reviews. Subsequently `validateRecord` with its default strict semantic guard passed all three saved records without any data rebuild. These mechanical passes do not resolve the scientific conflicts below.

The four eligible representations reduce to **two study/phenotype/domain/state/kind clusters**, both human/acute:

1. **Direct tropisetron tolerability_null**, PMID:8416720, represented by acute/0 + human/0 + inv/1. Explicit no-akathisia endpoint after single-infusion chemotherapy antiemetic exposure; acute/0 supplies hours-of-infusion context. One cluster, not three studies, not symptom treatment, and not proven general safety.
2. **Class granisetron harm**, PMID:10565803, human/3 frequent worsening during treatment of established acute neuroleptic-induced akathisia. Same cohort's failed BARS efficacy appears separately as efficacy_null (no numeric state support). No harm rate can be computed from 71.4% **unchanged or worse**.

There are no eligible animal akathisia-like outcomes. In a direct-only view there is one tolerability-null cluster and zero observed benefit/harm clusters; zero means missing eligible evidence, not absent real-world risk.

## Major disagreements and previously omitted findings

### Ariadne-CF3

- Raw mech/3 and inv/1 assert CF3/Ariadne auxilin-KO motor rescue. Both full graphs document **parent Ariadne** in e33 and call named CF3 e37 E6 analogy/untested; identity and claimed 29 nM pharmacology unverified. Raw non-akathisia benefit assertion retained with prominent dispute, not silently verified or removed. Parent reconciliation needed for actual tested analog identity.
- Parent Ariadne human historical PD remission is component provenance, not CF3 efficacy. Unknown AE completeness makes no-reported-akathisia **unassessed**, not a safety null.
- Historical acute anti/direct parkinsonism rescue and tardive pro DOI dyskinesia are phenotype/state leakage. DOI/Pitx3 harm and volinanserin reversal retained separately as dyskinesia, with PMID:23159831 reused.
- Graph2 DOI withdrawal exaggerated head-twitch 48–144 h is not withdrawal akathisia; p27/p28 predicted EPS is not an observed event.
- acute/0's SSRI analogy citation bundle includes a title about newly approved antipsychotics; citation-to-clause mapping uncertain.

### Crocin

- Saffron + risperidone n56 trial is **parent-mixture component provenance**, not direct purified crocin. ESRS/side-effect comparative null is **eps_unspecified**, not BARS/akathisia. inv/2 also retains failed EPS improvement as efficacy_null. Underpowering/non-significance is not equivalence or zero events.
- Raw human/1 actual crocin 2024 idiopathic-PD RCT MDS-UPDRS II/III improvement is retained as parkinsonism_catalepsy benefit, separately from urinary 8-OHdG/uCr efficacy_null (bio/3 repeat). Graph2 pn_parkinsons/p64 and human-trial search negative incorrectly say no human PD trial; unresolved banked-source conflict, no external verification claimed.
- **Graph2 p65 / pn_tardive** reports actual crocin 20–40 mg/kg rat haloperidol VCM/tongue-protrusion benefit, citing **PMID:27872703** (excerpt-only) and **PMID:39520654** (title-only, clavulanic acid AND crocin). This directly contradicts raw tardive/0/inv/1 no-model-study assertion. The first source is described as crocin-specific; the second's individual-arm/co-intervention design is not established by title-only. This is observed *dyskinesia* context, not akathisia, and is documented by exact graph path rather than invented raw index.
- Agitation (Talaei crocin) retained as restlessness_other adverse report; tremor and hypomania split, with unresolved saffron/crocin preparation attribution not silently upgraded to direct crocin. None adjudicated as akathisia.
- n66 schizophrenia no-serious-AE report explicitly lacks systematic EPS assessment and cites a preclinical-PD review title; cohort identity/citation linkage uncertain.

### Tropisetron

- Historical acute anti isolated-case EPS is actual **eps_unspecified harm** despite a favorable lower-frequency comparison with metoclopramide. acute/1, human/2, inv/0 duplicate PMID:7507039; no akathisia diagnosis/denominator or definite causality supplied.
- Targeted antiemetic akathisia null differs from missing studies, generic well-tolerated language, the risperidone composite-EPS null, and failed BARS therapeutic efficacy. These dispositions are not interchangeable.
- Granisetron human/3 **frequent worsening** preserved alongside failed efficacy; class result, small uncontrolled existing-acute-NIA treatment cohort, not demonstrated de novo causation.
- Rat tropisetron/ondansetron VCM (PMID:11408032), human ondansetron AIMS/TD, unnamed 5HT3 catalepsy precedent, alpha7 antidyskinetic precedent are other motor phenotypes, not tardive akathisia.
- tardive/1 + human/4 assert both ondansetron open-label and adjunct RCT benefit but cite only **PMID:10671405**, identified as the open-label paper. RCT identity unresolved; do not advertise the extra assertion as an independently verified second cohort.
- Graph2 pn_eps/p47 is E6/empty citations, single confounded case mainly attributed to risperidone; no extra AK event manufactured. Class serotonin warning is not a direct tropisetron event.

## Explicit first-pass correction for accepted reconciliation

The original first-save reviewer JSON is preserved. One non-akathisia modeling refinement was identified immediately after materialization: **crocin inv/3's observed toxin-catalepsy benefit currently bundles rotenone mice and malathion rats in one claim/study label.** Split this claim into the following two claims when producing the accepted reconciled overlay; retain inv/3's separate missing D2-blocker-study claim. This is a species/model/bibliographic split, not a change in outcome direction or AK numeric support. Both proposed quotes are the same exact contiguous source substring; actual species/identity follows its two citations and full-graph dictionary aliases.

```json
[
  {
    "quote": "Catalepsy improvement by crocin is documented only in TOXIN models (rotenone, malathion)",
    "phenotype": "parkinsonism_catalepsy",
    "subject": "crocin",
    "relation": "direct",
    "domain": "animal",
    "kind": "benefit",
    "states": [],
    "timingBasis": "Rotenone toxin-induced parkinsonism model, not an akathisia state.",
    "context": "Rotenone neurotoxicity in mice; catalepsy improvement is a non-akathisia motor endpoint, mechanistically distinct from antipsychotic D2 blockade. Raw C104 null-ID title equals graph2 C81 PMID:31214956.",
    "study": "PMID:31214956 rotenone mice 2019",
    "citationIndices": [0]
  },
  {
    "quote": "Catalepsy improvement by crocin is documented only in TOXIN models (rotenone, malathion)",
    "phenotype": "parkinsonism_catalepsy",
    "subject": "crocin",
    "relation": "direct",
    "domain": "animal",
    "kind": "benefit",
    "states": [],
    "timingBasis": "Malathion toxin-induced motor-deficit model, not an akathisia state.",
    "context": "Malathion motor/neurochemical study in rats, distinct from rotenone mice and from antipsychotic D2 blockade. Same PMID as mech/2 and bio/1 biochemical clauses, which are separate endpoints rather than independent studies.",
    "study": "PMID:29204935 malathion rat motor/neurochemistry",
    "citationIndices": [1]
  }
]
```

After this proposed accepted split there would be **82 claims**, while the preserved original review has **81**. Parent should separately reconcile same-cohort acute timing for tropi human/0 and inv/1 using acute/0's explicit hours-of-single-infusion context, rather than manufacturing duplicate acute/unspecified studies. The first-pass comments explicitly disclose that context-level timing reliance.

No original corpus, graphs, ratings-v2, snapshot, UI or build files were changed. No OpenEvidence/new literature, children or background jobs were used.
