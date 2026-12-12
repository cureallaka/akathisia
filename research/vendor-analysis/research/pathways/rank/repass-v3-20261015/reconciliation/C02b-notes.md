# C02b independent family reconciliation — reviewed, not final

Status: **family-reviewed-not-final**. This is not acceptance of all119 records, an accepted final ledger, clinical risk estimate, treatment ranking or a live build. Independent GPT-latest reconciliation of the bounded B05/B06 family, not automatic approval of first pass.

## Exact input and reading coverage

- Packet: `family-input/C02b.md`, **392431 bytes**, SHA256 `b68f032509c6873e6a03004e08c2cbad625eceb0ea3fc48f5d8836e4317c0d71`.
- Metadata reports8457 lines including terminal newline; read tool returns **8456 actual content lines**. Read every actual line1–8456:1–200; contiguous250-line chunks beginning201,451,701,951,1201,1451,1701,1951,2201,2451,2701,2951,3201,3451,3701,3951,4201,4451,4701,4951,5201,5451,5701,5951,6201,6451,6701,6951,7201,7451,7701,7951,8201; then8451–8456. No capped return or omitted interval, no old brief or clipped excerpts substituted.
- Complete raw records and complete original first-pass reviews: **6 records /145 raw items /222 original claims**.

| Record | Raw items | Original claims |
|---|---:|---:|
| mlt |29|53|
| dsip |19|20|
| solri |21|35|
| fencl |22|30|
| fenfl |30|51|
| breti |24|33|

- Exact accepted-as-input references, not final approvals:
  - `reviews/B05.json`: `f5df940d2c2ec954b6e0a99fd31b19321fb4a160f8c246b386ba7d52cbc5e35c`
  - `reviews/B06.json`: `253c8010a9ed3cbf53ae841163a8206f684dad710bab9480df849e54c1fb771a`
- Independently verified packet byte count/hash, both original review-file hashes, per-record item/claim counts and **all12 original family graph byte hashes against the packet**. A fingerprint check is not full graph reading. Read CONTRACT, GRAPH-ADDENDUM, TIMING-ADDENDUM, FIRST-PASS-VALIDATION, BUILDER-INTERFACE and full family materializer before drafting.
- Original reviews, corpus, graph objects, source grades/inference flags, citation metadata/null IDs, ratings-v2, snapshots, implementation and UI were not edited by this child. No agents, background jobs, OE, external/new literature, replacement server, browser/live build or original source repair.

### Independent graph coverage — relevant full objects, not a second complete graph pass

Original graph paths/hashes and full lossless reading-packet paths are pinned in the family packet. First-pass reviewers reported reading all12 complete graphs. **My independent coverage is full relevant original objects/context in all12 files, not complete independent12-graph rereading:**

- `graphs/mlt.json`:1–154 (identity/formulations/MT1/MT2),574–656 (full e2/e3 delivery). `graphs2/mlt.json`:4001–4091 (full p12/p13 DAT versus DA release),5155–5234 (full p38 TD trial),5652–5763 (full p50/p51 CHO receptor regulation),6757–6860 (relevant search gaps).
- `graphs/dsip.json`:1–92 (native/modified peptide),635–725 (full ed6/ed7). `graphs2/dsip.json`:2498–2583 (full p1/p2 indirect opioid chain),2809–2859 (full p9 analogue TH),3759–3806 (full p32 untested EPS inference),4050–4109 (full p40 withdrawal relief).
- `graphs/solri.json`:1–128,1440–1461 (actual DNRI/SERT/release boundary). `graphs2/solri.json`:2179–2303 (full p7/p8),2543–2600 (full p15 PD crossover).
- `graphs/fencl.json`:1–85,2470–2490 (TPH inhibitor, stereochemical/form caveats). `graphs2/fencl.json`:727–764 (full stereotypy node),1205–1325 (full revised e7 synthesis blockade versus terminal destruction),3842–3895 (full p21),4637–4752 (full p36/p37).
- `graphs/fenfl.json`:1–112,2654–2674 (releaser/metabolite/salt boundary). `graphs2/fenfl.json`:1068–1106 (full pn_motor),4454–4561 (full p29/p30),4560–4614 (remainder full p31),5379–5424 (full p51).
- `graphs/breti.json`:1–142,683–741 (identity/targets/full e6 functional release). `graphs2/breti.json`:695–729 (full pn_motor),2930–2969 (full p19),3489–3565 (warnings and mechanism limitations).

Grep discovery was followed by these actual original-file reads. Parsing/hashing a whole graph is not represented as independent human/model reading of every object. No primary paper, all119 record or dual-complete-graph review is claimed.

## Substantive adjudications

### 1. Pharmacologic-class boundaries: substantive disagreement with B06

A broad serotonergic/antidepressant/arousal family or one shared target is not automatically a tested pharmacologic class. Prose saying “not equivalent” does not prevent numeric eligibility while the claim still has `relation:class`.

**Fenfluramine:** the frozen full graph identifies a substituted-amphetamine SERT/NET **substrate/releaser**, with active norfenfluramine5HT2A/2B/2C receptor agonism. The71-case SSRI EPS review concerns **SERT-blocking SSRIs**, not fenfluramine. Change `fenfl acute/2#0` and every `human/4` SSRI endpoint from class to target. Human AK harm remains observed, timing unspecified, causal/report-selection limits intact; it no longer contributes current-row numeric support. Other SSRI dystonia, parkinsonism and TD-like observations remain visible.5HTP/tryptophan precursor loading is likewise target precedent, not a fenfluramine-class trial.

**Bretisilocin:** actual SSRI/SNRI cohort, VigiBase antidepressants and case-review subjects are not tested GM2505. Current compound is a short-acting IV5HT2A/2C tryptamine agonist with additional serotonin-transporter pharmacology. The task supplies the5HT2A-agonist+SRI characterization; the frozen graph annotations instead specifically document rat-synaptosome5HT release and call transporter identity/substrate mechanism tentative, without an independently supplied conventional SRI assay in these objects. This source/descriptor distinction is retained, not resolved by treating an old graph arrow as up-to-date primary verification or fetching new literature. **Using the task's5HT2A+SRI characterization still does not by itself make this multimodal psychedelic the actual tested SSRI/SNRI pharmacologic class/cohort.** Preserve the human AK harms under target provenance, excluded from current-row numeric eligibility rather than erased or relabeled merely as mechanism.

- `breti acute/1`, `human/1`, `human/3`: target, not broad score-eligible class.
- Atomic `human/2` split: named SSRI AK associations (citalopram, escitalopram, paroxetine) are target precedent; **mirtazapine is not a SERT inhibitor**, and its5HT2 antagonist pharmacology is opposite the current agonist direction. Retain its AK PV association separately with opposite provenance. The same report's fluoxetine/paroxetine dystonia and venlafaxine TD remain their actual phenotypes/subjects, target provenance, no AK states.
- Mirtazapine/cyproheptadine therapeutic benefit in `mech/4` remains opposite-ligand human benefit. Benefit and harm in different contexts coexist; neither is subtracted or inverted into agonist harm.

**Solriamfetol:** agree with B05's atomoxetine NET case as target context, not solri-DNRI class harm. Tighten residual amphetamine/dextroamphetamine “class” labels in tardive/0 and mech/3 to target: broad stimulant grouping does not make a releasing amphetamine the same modality as low-potency DAT/NET reuptake blockade. Actual TD harm remains non-AK.

### 2. Same actual cohort timing: no extra acute plus unspecified unit

`breti acute/1` and `human/1` are the same **PMID39374042**, actual SSRI/SNRI cohort, human AK harm. Acute/1 independently says developed within4–8wk; human/1 omits that wording. Canonicalize the exact actual tested-subject label, retain identical study/kind/phenotype/domain, set human/1 acute with explicit **one-hop `timingSourceKeys:["acute/1"]`**. No anchor chain, different study, section-title timing or cluster-only permission. Both claims remain target-related and non-scoring.

**Historical validation issue identified and sent to parent before first derived save:** original `rank-v3-evidence.mjs` line191 allowed timing anchors only if numerically eligible. This would reject a scientifically valid same-study target-provenance observation. It was not “fixed” by restoring false class scoring, erasing observed harm/timing, or dropping explicit provenance. Parent confirmed the narrow correction and31passing unit regressions: genuinely observed humanAK/animalAK-like benefit/harm/null anchors may be target/background/opposite, with same actual identity and mandatory own-source endpoint/timing guards; numeric eligibility remains unchanged. I independently read updated TIMING-ADDENDUM(all13lines) and validator96–220, then ran the unmodified family helper successfully. No implementation edit or bypass by this child. The earlier draft blocker was cleared before first materialization; see validation status below.

### 3. Melatonin: agree only after full-source challenge and explicit uncertainty

- **10mg/6wk AIMS improvement is TD**, not AK.2mg/4wk failure, Cochrane therapeutic null and2025 NMA non-significance are failed/non-significant TD efficacy, not tolerability or AK benefit. Preserve them alongside positive10mg result; no netting.
- Full graph p38 specifies oral10mg controlled-release. Direct active-moiety evidence does not test each vendor powder/MLTBS/nasal product. Human intranasal PK and vendor water-soluble validation remain missing; graph e2 is rabbit/rat delivery, e3 unverified vendor claim.
- Read the **entire banked discontinuation finding, context, inventory, citations and review decisions**, not just “AK-like/type”. The complete available narrative is a sparse2003 TD-review-cited dyskinesia/subjective AK-like/type case, without a primary patient narrative establishing unambiguous AK diagnosis, distinguishing phenomenology or precise latency/duration. Retain **possible but unconfirmed AK** as human other-restlessness harm plus dyskinesia harm, explicit discontinuation association, same reported case; do not declare it disproven, synonymize automatically, use animal AK-like, or hide it as merely mechanism. Lack of BARS is not itself a universal diagnostic veto. The2003 paper itself was not provided as primary full text or fetched.
- Broad graph “no discontinuation syndrome documented” search statement does not erase this sparse review-cited observation. CHO receptor adaptation, RLS/PLM, PD motor endpoints, supersensitivity and DA/DAT mechanisms cannot manufacture withdrawal/persistent AK.

### 4. DSIP: actual benefit versus missing motor endpoint, native versus analogue

Agree that pDSIP brainstem TH lowering is modified-analogue animal biochemistry; onward EPS is untested inference. Native DSIP assays/indirect enkephalin and noradrenergic analgesia do not measure AK. No cloned receptor is inferred from antagonist sensitivity.

Qualify the mixed `withdrawal/0` disposition by **atomic split preserving somatic alcohol/opiate abstinence-treatment context** plus unassessed AK/movement endpoint. This source says DSIP was given “to relieve” symptoms but does not itself supply a measured response, so the added purpose/context clause is **context, not an extra observed benefit**. Human/1 explicitly reports87–97% improvement and continues to retain actual somatic benefit. Neither treatment context nor actual somatic relief is withdrawal-emergent AK after stopping DSIP or a targeted motor-safety null.

Keep actual1983/1984 report bundle distinct from conservative107-patient overlap cluster. Graph p40 formally identifies1983 PMID6328354 and relates its cohort to headache p30; exact1984 patient identity is not independently proven. Never add reports as independent patients or use cluster as timing permission.

### 5. Fenclonine: motor counterresults retained, no PK inference

Agree on pCPA synthesis inhibition versus5,7-DHT terminal destruction, pure(S) versus mostly DL/methyl-ester evidence, and strict tremor/catalepsy/VCM/stereotypy versus AK boundaries.

Add original full graph source decisions:

- `graphs2/edges/p21`: actual acute pCPA apomorphine stereotypy potentiation; linked full node additionally describes low-dose amphetamine locomotion. Retain conditional **absence after repeated dosing** and **not reversed by5HTP**, dissociable from depletion, not a PK explanation or AK-like model.
- `graphs2/edges/p37`: actual tacrine tremor attenuation and repeated physostigmine benefit as separate actual-study labels. Physostigmine is PMID11166949 repeated raw evidence; tacrine PMID15990178 is distinct. Do not turn graph's F97013-Gd-containing bibliography bundle into direct pCPA experiments for every citation.
- Raw weak/absent direct-D2-blocker catalepsy effects and weak reserpine effects remain qualified; lesion/mCPP dyskinesia harm stays alongside other-tool VCM benefit, no netting.

### 6. Fenfluramine: explicit graph-only null/harm, salt and report identity

Read full original **pn_motor AND p51**. Raw “consistent catalepsy benefit” overstates the evidence:

- PMID8386235: fenfluramine haloperidol catalepsy reversal — **animal non-AK benefit**.
- Broekkamp1988 PMID2972934: **no effect on haloperidol catalepsy** — **animal efficacy_null**, not safety.
- Same1988 paper: **enhanced morphine catalepsy** — **animal harm**, not AK.

Add all three atomic claims under `graphs2/nodes/pn_motor`; preserve full p51 as a separately hash-bound source decision with empty claims to avoid another duplicate outcome. Node has **no formal citations array**. Its PMID2972934 is original note text, not a new formal citation; selected citation indices remain empty. p51 retains original formal1993 citation. Original grades, hashes and text are unchanged. Contrary-paper species/method details are not newly primary-verified; only animal model context is asserted.

Retain raw NECA benefit and neurosteroid harm separately; no netting. Full graph motor conflict is no longer left only in narrative caution.

- Approved Fintepla is **HCl**. Direct claims here mean active-moiety evidence in specified HCl/racemate/enantiomer contexts, not verification or testing of vendor fumarate.
-2025 FAERS analyses are distinct actual reports with overlapping windows; split source-bundle identities from conservative overlap clusters. Report counts≈2612/9868 do not prove independent people. inv/3's FAERS balance clause has only an original label citation: select **no primary PV citation**, preserve full original citation trace and explicit gap, no borrowed ID.
-2023 trial report,2025 pooled label and2022 pediatric motor meta-analysis are distinct reports, possible underlying-trial overlap. Do not pretend a2022 synthesis includes a2023 report/cohort without methods. Label-only Dravet items are labeled as that actual report; historical autism n13 remains separate.
- Actual tremor, stereotypy, ataxia/balance/gait, twitching and behavioral harms remain visible. Explicitly assessed composite motor-risk nonsignificance remains `eps_unspecified tolerability_null`; AK coding/signal omissions remain unassessed. Neither can erase comparator-relative harms or become AK safety.

### 7. Case identity and persistence

2015 breti review's17 AK cases include an explicitly tardive paroxetine case. Preserve that stable review-plus-case identity and non-tardive days/weeks source context, not an invented17 independent studies, blanket acute classification or a new actual cohort. Original per-patient bibliographies/timing are unavailable in the complete banked item. Dechallenge resolution is not withdrawal emergence. HPPD persistence and drug-exposure years are not >3mo AK.

## Validation and output status

Created guarded `C02b-review.json`: **57 explicit original-bound patches**, including2 atomic item-array replacements;4 graph source decisions. No ordinary original-index patch touches a replaced item. Resulting proposed scope: **145 raw items /224 raw claims +4 graph items /7 graph claims =231 total claims**.

Read-only pre-materialization check **passed**:

- all57 exact expected values / expected-absent guards;
- replacement-array identity and no item/index mixing;
- every original/supplemental source hash;
- exact whitespace-normalized quote substrings;
- selected citation indices;
- enums and full phenotype/domain/kind/state combinations;
- packet SHA and original review hashes.

Read-only diagnostic aggregation (not a full build or final acceptance) confirms the substantive effect in human/all provenance views: original first pass gave fenfl unspecified harm1, and breti acute harm2 /tardive harm1 /unspecified harm2. Those were broad-family/target clinical precedents, including the duplicate cohort's acute+unspecified representation. Proposed current-row eligible support is0 on every AK axis/state in these six records; observed target/opposite clinical harms and other phenotypes remain inspectable. **Zero means unknown/no eligible evidence, not safe or no events.** Direct-only was already0 and remains0.

One initial shell verification command failed because PowerShell native argument quoting removed JS string quotes; investigated the syntax error and reran safely through a here-string to Node stdin. This was not a source/schema failure or file change.

**Strict family materialization PASS**, after parent confirmed the narrow observed-target timing fix and I read the updated implementation/addendum. Ran from `pathways`: `node tools/materialize-rank-v3-family.mjs C02b`. It wrote only permitted clone outputs `C02b-records.json` and `C02b-materialization.json`, status `family-materialization-validated-not-final`,6records/145raw items/4graph items/231claims,61explicit changes(57patches+4graph-source decisions). Original B05/B06 hashes remain unchanged; no expected-value, quote, hash, citation, state or timing validation failure occurred. No validation bypass or implementation edit by this child.

An additional independent read-only strict audit of materialized records **PASS**:

- `validateRecords`, `resolveRecord`, `aggregateRecords` and `validateAggregation` on the six-family inputs, not a full119/live build.
- **180 state/domain/provenance views /540 axis cells** checked: all current-row eligible AK benefit/harm/tolerability counts0, meaning no eligible evidence/unknown, **not safety**.
- `breti/human/1#0`: human AK harm, `relation:target`, `states:["acute"]`, resolved `timingSourceIds:["breti/acute/1"]`, **eligible:false**. Explicit factual timing retained without broad-class numeric inheritance.
- `fenfl/graphs2/nodes/pn_motor#1/#2`: actual PMID2972934 efficacy_null and harm, both `parkinsonism_catalepsy`, states[], ineligible for AK; positive1993 benefit remains separate.
- Breti PV retains4atomic claims, with mirtazapine opposite-provenance human harm separate from SSRI target associations.
- Packet, both original review-file hashes, materialization review-hash binding and all12original graph byte hashes verified. `unresolved:[]`; source/primary/overlap uncertainties remain explicit limitations, not erased by schema success.

Final bound SHA256s:

| Output | SHA256 |
|---|---|
| `C02b-review.json` | `af4a384b01246e3ee80386438cf45856071171752643863e8a926b215e2a2212` |
| `C02b-records.json` | `be5949b3c141fff890bf36f358ca7c741246204d843c70329f71751b6ef86941` |
| `C02b-materialization.json` | `6df857794379ff3d04586e3b27d963e059a413da9e8f1cc453646523aef8a43a` |

No original source/review fingerprint was refreshed. Parent's31unit-test result is reported as parent-run; the independent6record/180view audit above was actually executed by this child.

## Limits / acceptance boundary

No external research, primary paper/full label reading, exact patient-overlap reconstruction, contemporary pharmacologic assay verification, independent complete12-graph reread, full119 review, final119 acceptance, final numeric build or UI acceptance. Original null IDs remain null. All observed human/animal outcomes remain separated from assays and inference. Benefit, harm, assessed null, therapeutic failure and missing assessment remain independent; no conflict subtraction, source-grade rewrite, fallback8 or zero=safe interpretation.
