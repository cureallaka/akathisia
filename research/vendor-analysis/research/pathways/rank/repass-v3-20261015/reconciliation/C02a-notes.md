# C02a independent cross-family reconciliation — family-reviewed, NOT final119 acceptance

## Completed bounded scope

- Independent GPT-latest reconciliation of **5ht1a, 5ht2c, 5ht5a, beta, esmir, h1a**. No additional agents or jobs were started.
- Read **every actual content line 1–10443** of `family-input/C02a.md`: complete six raw records, all **156 raw source decisions**, and complete original B03/B04 reviews containing **309 claims**. Read contiguous 200/250-line tool chunks, without clipping or substituting old briefs. Metadata's10444 split-line count includes the final newline.
- Recomputed packet: **467777 bytes**, SHA256 **9adbe24e5af4f47e44d8f7b53ddb0fb776ba1481000601fa84c5797e1780fabe**,10444 newline-split entries.
- Read CONTRACT.md, GRAPH-ADDENDUM.md, TIMING-ADDENDUM.md, FIRST-PASS-VALIDATION.md, BUILDER-INTERFACE.md, primary-graph-verification.md, reconciliation/WORKLOG.md, parent-proposals.json and the complete40-line materializer. Parent proposals for other families were not applied.
- Independently reread **complete relevant original graph objects and surrounding context**, not both complete graph versions for six rows. Exact graph-reading ranges are recorded in `C02a-review.json/coverage/graphs`: graph1 class/exemplar/target openings; graph2 h1a p31, related node and class/target objects, full revision and pass2 access/reconciliation context; beta p12/retraction and access/negative context;5ht1a p49,p71–p74;5ht5a e42,p8 and raphe context; esmir p29–p31,p47,p49;5ht2c p13–p18. Full-file searches located relevant terms, but search results were **not** called full-graph reading.
- Original full-graph reading remains attributed to first-pass B03/B04. No independent primary article/abstract retrieval or full119 review is claimed. Parent's targeted abstract/metadata report was read as such.

## Guarded changes and validation

`C02a-review.json` is a patchset, not a repetition/replacement of all309 original claims:

- **47 guarded field patches**, each with original expected value or expectedAbsent and scientific reason.
- **1 supplemental frozen graph item /1 claim**: `h1a/graphs2/edges/p31#0`, original object SHA256 **441a2a60591b606e19268181665fa48bd3960fea44a65f375befcf432dba1572**, original citation index **3**, actual study **PMID:24667488**.
- **1 explicit actor/access-qualified verification addition** to that graph claim.
- Substantive record notes for all six rows; unresolved issues/limitations remain explicit.
- Patch breakdown:29 conservative-cluster fields,3 canonical actual-NMA study labels,5 state fields,5 timingBasis fields,2 same-study timingSourceKeys,1 actual subject and2 LID co-treatment contexts. **No original claim was deleted**, no source/citation/grade was rewritten and no item-array split was needed.

A **read-only preflight** checked every expected value, cloned the original reviews, applied the proposed overlay in memory and passed the full strict `validateRecords` contract including exact quotes, frozen source references, cross-field dimensions and one-hop timing anchors **before the first materialization**. No guard was bypassed and no count-forcing changes were made.

Then ran only the permitted command from `pathways`:

`node tools/materialize-rank-v3-family.mjs C02a`

It passed on the **first materialization attempt**, wrote only the permitted clones/report, and returned:

- Status: **family-materialization-validated-not-final**
- Coverage: **6 records /156 raw items /1 supplemental graph item /310 claims**
- Explicit changes: **49** =47 field patches +1 graph addition +1 verification target
- `originalReviewFilesUnchanged: true`
- Family review SHA256: **dbdd735fdc9c67d985f32c11c4dc58074511a8eca3e834a05d7fd03508078666**

No final builder/build, UI, OE, new literature, corpus/graph/snapshot/ratings-v2/original-review or implementation edits were performed. The materializer's scientific validation is not final corpus acceptance. Original reviewer reasons/cautions are preserved; appended C02a resolutions explain superseded timing choices rather than silently rewriting historical review prose.

## Substantive decisions

### 5ht1a: retain both buspirone directions and actual motor endpoints

The1997 open-label **n10** cohort reports **benefit2/10 AND worsening2/10**. Both BARS directions remain one actual cohort, independently displayed, together with the limited-efficacy judgment. The raw RCT type tag does not override the explicit open-label design. No net benefit/risk inference.

Possible-AK label restlessness remains restlessness_other. Explicit premarketing/postmarketing AK reports remain harm with unspecified timing; they are not negated by list thresholds or a FAERS top-signal omission. The1988 approximately12-hour case is genuinely acute. Four-month oral dyskinesia and lasting dystonia/tremor are real non-AK harms, not persistent AK. PD motor worsening, LID, catalepsy, composite EPS, TD treatment and receptor/PET findings survive in their actual lanes. Graph-only p71's n8/12weeks is a TD treatment study, not the n10 AK cohort. Pure selective ligands cannot inherit buspirone's off-target adverse events merely through a shared receptor.

### 5ht2c: preserve the DDI harm; resolve its timing consistently

Changed **acute/2#0, human/1#0, inv/0#2** from acute to **unspecified**. The complete2012 case material says after agomelatine addition/dose increase and resolution on cessation, but supplies neither a short latency nor an explicit acute diagnosis for that case. The inv/0 heading and separate generic SSRI/SNRI acute clause cannot date another endpoint within the mixed item. This is scientific timing adjudication across **all three representations**, not deletion of harm or lexical-guard avoidance. Naranjo possible/noradrenergic interaction does not disprove the actual adverse association. Dechallenge is not withdrawal-emergence.

Retain mianserin1999 human acute BARS benefit. Retain the **explicitly analyzed** VigiBase AK aROR1.31[0.49–3.50] as a qualified reporting tolerability_null, never therapeutic efficacy, zero events, equivalence or proven no risk. Its nonsignificance can coexist with the2012 case harm. General safety AE-list omissions remain unassessed. RLS/PLM, tremor, UPDRS, rotarod, VCM/catalepsy and opposite-ligand mCPP activation remain non-AK endpoints.

**Unresolved:** inv/0#1's2021 mixed mianserin/mirtazapine/ritanserin benefit bundle cannot be assigned atomically to all primary studies using supplied texts. It remains a qualified secondary benefit with unspecified timing; final aggregation must not call it an independent cohort or borrow one constituent's time course. This was not hidden merely to make a numeric display cleaner.

### 5ht5a: zero eligible AK is unknown, not a negative safety verdict

No field correction required after challenge. Preserve failed SB699551 catalepsy/bradykinesia treatment as efficacy_null, ASP5736 explicit rodent catalepsy/sedation negatives as phenotype-specific tolerability_null, and actual sedation/writhing harms. No human AK or explicit animal AK-like outcome exists here. Original p8 specifies **guinea-pig microdialysis with5HT1A co-blockade required**; antagonist-alone cortical5HT elevation is not established. Receptor-assay human labels, ordinary exploration/startle and glial cAMP are not human clinical outcomes.

### beta: different receptor studies, no invented named AK trial

Retain the single direct tardive oromandibular **dystonia**, composite EPS non-worsening, overall-AE comparison and unassessed AK omissions. No conversion of exposure duration into persistent AK.

Full p12/retraction and context distinguish **PMID23994047(2013)** binding-null/retraction from raw **PMID25149912(2015)** chronic receptor-reversal claim. Preserve both as non-AK receptor evidence/context; the latter cannot be erased solely because another study is null, and neither is clinical AK benefit. Primary experimental-condition reconciliation remains unverified.

No **concrete named betahistine human AK finding** was present elsewhere in these six complete raw/review records or the targeted original beta graph context read. No outside-knowledge trial or inferred histamine-target effect was inserted. This is a bounded C02a finding, not a claim to have searched all119 records. H1 partial agonism/H3 antagonism is not mirtazapine H1 inverse agonism; no observed RLS/PLMS/AK event is transferred across those rows.

### esmir/h1a: actual studies separate from overlap clusters and same-study timing

- Actual racemic mirtazapine observations remain **component** for named esmirtazapine and **class** for the dual5HT2A/H1 class row, never direct enantiomer outcomes.
- **2003 pilot PMID12826992,2006 RCT PMID16497273,2018 7.5mg SGA series and2024 NMA retain distinct actual study identities.** NMA canonical labels now name the actual synthesis, not a fictitious pooled study.
- Use a separate conservative cluster for the represented **2003/2006 RCTs and overlapping2024 NMA**. This does not merge their actual cohorts or authorize borrowing response numbers or timing between different studies.2018 series is not silently assigned to that RCT cluster.
- h1a inv/0#1 pilot and#2 NMA now use acute with explicit one-hop **corpus/esmir/inv/0** provenance to their respective identical-study/subject/kind/phenotype/domain anchor claims. Each anchor has own acute source support and no timing link. No timing transfer from2006 or merely from a shared cluster.
- Conservative adverse-reporting cluster groups potentially overlapping label/PV/case representations without asserting identical patients. Actual label, VigiBase,2010 case and unresolved first-dose collection labels remain inspectable. First-dose cases retain explicit acute timing; label/PV/20yearcase remain unspecified. US claims identity is not invented as a separate primary study.
-20years exposure is not documented >3months of symptoms; dechallenge resolution is not withdrawal onset, and late exposure alone does not establish a paradoxical tardive pattern. Direct esmirtazapine insomnia trial motor omissions remain unassessed, not six-month safety negatives.
- Preserve RLS/PLMS first-dose experiment, RLS cohorts and reporting signals, dystonia/PD harms and negatives, human/marmoset LID and concurrent parkinsonian failed/non-worsening endpoints. Two esmir human LID contexts now explicitly retain the same2003 study's alone/with-amantadine co-treatment ambiguity rather than imply a clean isolated-drug comparison.

### Omitted2014 graph-only h1a observation

Retained **graphs2/edges/p31** explicitly, not a fabricated raw item. Read the entire original edge, revision, source/access notes, related AK node, class/exemplar and actual target objects. Though the edge runs from t_htr2a to pn_akathisia_tx, its2014 title/revision identifies actual **mirtazapine treatment**, not a receptor-only assay or an esmirtazapine trial. Original index3 is PMID24667488.

The graph's broad E1/RCT+Cochrane/RR0.33/propranolol metadata is preserved but **not reassigned to this2014 uncontrolled chart study**. Claim quote is the exact frozen title. Separate verification metadata explicitly attributes the primary-abstract check to the **parent**, not this reviewer: retrospective **n8**,15mg, mean8.5days; subjective/distress/global BARS improvement **BUT objective BARS P=.21**. Those external abstract facts qualify the graph assertion; the numeric null was **not** silently imported as a new frozen raw/graph endpoint claim. Full primary text and patient-level confounding remain unverified.

2014 15mg aripiprazole study is not2006 RCT or2018 7.5mg SGA series. Bibliographic/design/dose identities differ. Possible retrospective patient overlap cannot be established either way from provided texts; no independent-cohort guarantee or automatic merge.

## Local derived coverage counts (not incidence, magnitude, certainty or independent studies)

All rows have **zero human direct-only eligible AK units** here: class/component data do not become direct. Animal AK-like eligible support is zero. No eligible tardive/withdrawal/chronic_persistent AK observations were manufactured.

Human/all-provenance support clusters after the bounded patchset:

| Row | Total claims | Eligible source representations | Acute benefit/harm/null | Unspecified benefit/harm/null |
|---|---:|---:|---:|---:|
|5ht1a|75|11|1 /2 /0|0 /2 /0|
|5ht2c|54|7|1 /0 /0|1 /1 /1|
|5ht5a|22|0|0 /0 /0|0 /0 /0|
|beta|36|0|0 /0 /0|0 /0 /0|
|esmir|59|15|2 /0 /0|0 /1 /0|
|h1a|64|16|2 /1 /0|0 /1 /0|

The5ht2c unspecified benefit includes the explicitly unresolved mixed review bundle, **not a known independent cohort**. Conservative cluster choices and repeated sources are visible; counts cannot be interpreted as independent patients/studies, therapeutic superiority or real-world risk. Benefits and harms/nulls are not subtracted. Zero means no eligible evidence in that view/unknown.

## Parent handoff / remaining limits

Primary outputs: `C02a-review.json`, `C02a-notes.md`, materialized `C02a-records.json` and `C02a-materialization.json`.

Still unresolved: mixed5ht2c review-bundle cohort mapping;2014/2018 retrospective patient overlap; source identities for mirtazapine US claims and first-dose cases; label/PV overlap; incomplete RLS primary identities; beta2013/2015 receptor conditions; primary2014 full text. No new literature was used to fill these gaps.

Final119 accepted ledger must wait for whole-corpus reconciliation/global timing/overlap checks, strict final build and actual browser verification. These four artifacts are **family-reviewed/materialization-validated-not-final**, never accepted119 or a final risk/treatment ranking.
