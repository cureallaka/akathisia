# C01 independent cross-family reconciliation — not final acceptance

Status: **family-reviewed-not-final**. Outputs are an explicit patchset and this report, not replacement first-pass reviews or a final119 ledger. No children or background jobs were spawned. No corpus, graph, ratings-v2, snapshot, UI or implementation changes; no build, OE or new literature research.

## Exact input and reading coverage

Read CONTRACT.md (133 lines), GRAPH-ADDENDUM.md (11), TIMING-ADDENDUM.md (11), FIRST-PASS-VALIDATION.md (16), BUILDER-INTERFACE.md (80), primary-verification.md (145), family-input/C01.json (32), reconciliation/parent-proposals.json (34), and reconciliation/WORKLOG.md (48). The initial WORKLOG lookup at the repass root was absent; glob located the actual reconciliation/WORKLOG.md, which was read completely.

Read **every returned content line 1–8985 of family-input/C01.md**, including complete raw records, non-item context and complete original B01/B02 decisions. Reading sequence: 1–200; contiguous 250-line chunks beginning201,451,...,8701; final8951–8985. No capped result or skipped interval. The manifest reports8986 lines; the read tool reports8985 content lines, with the terminal newline counted differently. The exact packet byte hash verified as:

`b0d66ad5a6180ec25c46d0acc086db765b0c5aa6acc741309fc2511106216ba9`

The two immutable original reviews verified:

- reviews/B01.json — `0fedf0941a664206ac676d4fd2694eef23fa151ea0669547d63424acff928766`
- reviews/B02.json — `150b7589be73bee8ee7afd9d571203be71766bb7f6c9783407a09ce9a8ff90b6`

| Record | Raw decisions | Original claims | Proposed final claims |
|---|---:|---:|---:|
| a2a |25|34|34|
| kw6356 |27|36|36|
| istra |21|33|33|
| para |23|29|30|
| dicaf |34|46|48|
| thn102 |30|51|51|
| **Total** |**160**|**229**|**232**|

The actual immutable files contain **229**, not the approximate230 mentioned in the request. Three atomic mixed-subject splits add three claims, all non-akathisia; they do not add numeric AK support.

## Real graph-reading scope

I independently inspected **full relevant original objects and surrounding contexts in both versions for each family record**, not just reviewer prose. This is **not** an independent complete reading of all12 graphs. First-pass reviewers' complete-graph audit remains attributed to them. Grep was discovery only, followed by these actual reads:

| Record | Original graph1 lines | Original graph2 lines | Relevant inspected objects/context |
|---|---|---|---|
| a2a |807–904;1605–1694|770–799;4005–4134|full e10/e11/e31; pn_antieps/p32; heterogeneous member/model and clinical dyskinesia identities|
| kw6356 |1005–1068|245–314;1248–1297|full e21 in both versions, revised n_dysk, warnings and presynaptic context|
| istra |660–714;1430–1489|3725–3929|full e7/e27; full p34–p38: posture, caffeine adaptation, FAERS hyperpyrexia/freezing|
| para |670–749|832–856;4350–4524|full e5 A2A pharmacology, pn_akath_prot, p29–p32 clinical comparator/class prediction contexts|
| dicaf |1–154;2493–2557|3359–3433|named-formulation/component/metabolite identity, full A2A node/e53 marketing claim; full p3 istradefylline comparator|
| thn102 |1080–1136;1455–1519|3980–4144;4503–4557|full e17/e27; full p30–p33 and p42: armodafinil withdrawal, label motor AEs, Lohr SAS, revised Cx30 mechanism|

The frozen-input inspector verified source/graph hashes against the immutable manifest. That byte verification is not semantic reading of the other113 records or complete rereading of these12 graphs.

No additional missing graph-only eligible akathisia observation was found **in this inspected scope**. `graphItemsAdd:[]` is not an exhaustive independent graph-discovery claim.

## Main scientific reconciliation

### 1. One actual SCH412348 study, five row-local representations

The only eligible AK-related observation is **PMID24211858, SCH412348, Cebus apella, aripiprazole/MP-10-induced objective akathisia-like behavior**, not human subjective akathisia, generic locomotion or direct experiments on KW6356/istradefylline/paraxanthine/dicaffeine malate.

- a2a is a **class row** despite compound text mixing class and istradefylline. SCH is class, never generic direct evidence.
- KW/istra are named agents not tested in this model. Para/dicaf share A2A-antagonist pharmacology but were not administered; SCH remains a named class precedent, not an observed current-compound adverse event or efficacy result.
- Normalize B02's long study alias to the same actual `PMID:24211858` used in B01. This is actual-study identity, **not** a pooled-overlap shortcut.
- Add seven explicit timing links: three local inventory anchors and four direct `corpus/a2a/acute/0` anchors. a2a acute/0 independently supplies “acute post-dose”; KW acute/0 says “reversed acutely”; istra acute/1 explicitly describes acute model/latency.
- Correct four B02 timingBasis overstatements. Experimental induction, section/inventory labels, or para's negative statement that no acute paraxanthine study exists do **not** independently time the SCH experiment.
- All cross-source anchors match actual canonical study, tested subject, kind, phenotype/domain/state and have no timing links of their own. No chains, own-source reference, or cluster-based transfer. The current item still supplies its own endpoint/quote/citations.
- Two source representations per row remain traceable and collapse to one acute animal/class benefit unit per row. There is no extra unspecified duplicate. Across five rows these remain **one actual experiment**, not five independent studies.

### 2. KW6356 mixed dyskinesia paragraph must stay mixed by comparator, not vague direction

Read all of raw kw6356 inv/1, its complete B01 disposition and both original e21 objects. They support retaining:

1. KW monotherapy: little—not zero—dyskinesia in primed MPTP common marmosets, qualified low-burden motor safety observation.
2. KW plus low-dose L-DOPA: chronic adjunct dyskinesia increase versus **low-dose L-DOPA alone**.
3. Same adjunct context: lower dyskinesia than **optimal-dose L-DOPA**, which does not erase item2.
4. **Human istradefylline** comparator dyskinesia harm, class rather than direct KW evidence, from the2017 meta-analysis.

All are dyskinesia, none AK. No class200 copying into KW. The graph's “low risk” node is not blanket safety: e21 is explicitly `worsens` under chronic L-DOPA coadministration.

The separate verification report adds **abstract-only** context: primed adjunct conditions without enhanced dyskinesia and a distinct21-day increase versus low-dose L-DOPA. Full methods, animal counts/statistics and animal reuse remain unverified.21days is not >3-month persistent symptoms. Monotherapy and adjunct papers remain distinct actual papers, not one study because they share a research program.

### 3. Independent disagreement with first-pass mixed-provenance claims

Three whole-item guarded replacements are necessary; no original file is edited:

- **para tardive/0:** split caffeine (metabolic-parent **component**) from theophylline (**class**) in the same2006 VCM paper. Preserve separate2017 istradefylline+losartan and2023 opposite-agonist papers. A single mixed class claim hid the caffeine provenance.
- **dicaf tardive/0:** split caffeine (**component**,2006) from istradefylline (**class**,2017) instead of a synthetic combined study. Own text supplies both endpoints. The only original citation here is2006 caffeine paper: CI0 stays only with caffeine; the istradefylline and agonist clauses have `citationIndices:[]`, explicit missing-original-citation qualifications and banked same-paper context links—not borrowed citations/grades or independent primary verification.
- **dicaf inv/9:** split caffeine (**component**) from separately administered theophylline (**class**) in the same2001 hamster dystonia paper; keep opposite agonist benefit. Although theophylline is a caffeine metabolite, administering it as its own ligand is not testing the named formulation or its caffeine constituent arm. Same-study arms are not independent replications.

All split claims remain other phenotypes with `states:[]`; no numeric AK effect.

### 4. Resolve artificial single-agent versus combination ambiguity

B02 questioned whether dicaf inv/2 istradefylline benefit had to be combination-only because para summarized the2017 paper as co-treatment. Full same-paper **istra inv/2** explicitly gives dose-dependent istradefylline-alone VCM reduction **and** sub-effective istradefylline+losartan synergy, lost in A2A-knockout mice; KW's paragraph describes the combination arm. These are compatible experimental arms, not contradictory study identities.

Retain dicaf's own single-agent wording; replace its uncertainty-heavy subject/context with the actual istradefylline identity and explicit separate-arm qualification. This is banked-source reconciliation, **not primary-method verification**. Canonicalize the same2006/2017/2023 papers across family without merging those different experiments.

### 5. Actual report identities are not overlap clusters

First-pass repeatedly used `Istradefylline-pooled-RCT-label-dyskinesia` or a pooled2024/2026 FAERS label as if they were actual study identities. That confuses distinct reports with overlapping underlying cohorts.

Explicit corrections preserve:

- FDA label2019 report versus label2025-containing source bundle;
-2017 “The effect…” meta-analysis;
- ANA2020 pooled safety report (including unresolved N1160/four-pool versus eight-trial wording);
-2024 FAERS analysis;
-2026 combined RCT/meta/FAERS synthesis;
- mixed-source bundles when the source cannot allocate each numerical contribution to a report;
- long-term ANA2019 n2132 report and unidentified overdose case separately;
- unidentified established-LID **failed efficacy** trial/context separately from a pooled safety cohort.

Where justified by repeated adjunct-PD dyskinesia rates/pivotal trial pools, the patch adds a conservative RCT safety **cluster** separate from actual report `study` labels. It does not claim exact constituent mapping, independent populations, or permission to share time courses. FAERS-window overlap remains flagged rather than falsely resolved to one actual cohort. The2017 original PMID29273797 versus graph PMID29184313 discrepancy is preserved as a bibliographic limitation; no ID/grade was silently fixed.

### 6. Nine original B02 state errors: scientific gaps retained

Accept all nine parent schema fixes: para3, dicaf1, thn1025. Original unassessed claims had `["unspecified"]`; final representation is `[]`. **They remain unassessed** and numerically ineligible before and after. Preserve original B02 bytes and disclose the mismatch with its claimed audit under FIRST-PASS-VALIDATION.md.

Signal/common-AE-list omissions, missing granular tables, “well tolerated,” no reported case, and BARS collected-but-unreported are not measured targeted negatives. THN102's >=2-subject TEAE table cannot exclude single AK events. Categorical short paraphrases cannot overrule the detailed reporting threshold.

### 7. THN102 is not an A2A-antagonist class row

Mixture-specific direct observations are distinct from modafinil/flecainide monotherapy component data. No SCH class benefit or istradefylline adverse event is copied into THN102. DAT/NET, astroglial Cx30/Cx43 and indirect serotonin/GABA hypotheses do not establish AK direction.

Retain adrafinil as a conservative **class-related prodrug of a mixture component**, explicitly not a literal constituent or direct mixture exposure. Its parent-component lineage is noted, not treated as metabolic exposure equivalence. Its persistent orofacial dyskinesia is not AK; resolution on stopping does not mean withdrawal-emergent symptoms. Graph2 p30 cites **armodafinil**, despite a modafinil source node, and supplies no withdrawal-AK result.

THN102's SAS/MDS-UPDRS, muscle-spasm, label motor AE and other endpoints remain visible but not AK. The source's absolute “no validated scale ever used” claim is rejected because component RCTs collected BARS but did not report the result.

## Primary-verification distinction

I read **primary-verification.md**, not the underlying full primary Bonaventura article or the model/KW abstracts myself. The report author, not C01, performed those checks.

- Bonaventura's report-verified conditional D2 binding/signaling modulation depends on ligand, concentration, agonist/adenosine conditions and heteromer organization. It is not a general “adenosine PAM,” universal D2 blockade/potentiation, clinical AK result or measured brain occupancy threshold.
- KW6002 was tested; **KW6356 was not**. Neither greater nor lesser KW6356 susceptibility is established. Affinity/inverse agonism/slow dissociation do not close that gap.
- KW and SCH studies remain **abstract-checked by report author, full methods unverified**.
- Explicit `verificationAdditions` apply actor/access-qualified metadata to ten SCH claim representations and three KW motor claims. They do not edit original citations/grades or imply C01 primary access.

## Validation and exact patch application

Current patchset: **94 guarded patches**, including three exact whole-item claim-array replacements, plus **13 explicitly targeted verification annotations** and six substantive record-note sets. Item replacements are marked `scope:"item", claimIndex:null, field:"claims"`; no ordinary original-index patch addresses those replaced items. Parent's helper supports that form.

Ran read-only in-memory clone/application checks using immutable original reviews and source inputs:

- packet and both review SHA verification;
- frozen source/graph hash inspection;
- every `expected`/`expectedAbsent` guard matched;
- three full original-array expected values matched exactly;
- strict `validateRecords` passed: exact coverage/hashes, source quotes, original citation bounds, enums/state combinations, seven one-hop local/corpus timing links;
- `resolveRecord` and `aggregateView` passed with correct timing options and API calls;
- all160 source items retained;229 original claims become232; no graph supplements.

Two exploratory diagnostic invocations failed **after strict validateRecords had passed** because I called aggregateView with positional arguments, then passed resolveRecord options as metadata. I read the actual signatures, corrected those calls and reran successfully. They were invocation errors, not ignored patch-validation failures; no files were written by any validation command.

Derived eligible coverage, **not risk/probability/magnitude**:

- a2a/kw6356/istra/para/dicaf: each2 eligible source representations -> **one acute animal/class SCH412348 benefit unit per row**.
- THN102: none.
- Every record: **zero eligible human units in every state**, zero direct units in any domain/state; zero extra unspecified SCH unit.
- Five row-local units repeat **one actual study**, not independent experiments. Zero means no eligible evidence in this view/unknown, not safety or inefficacy.

Only the two requested files were saved. I did **not** invoke the helper's derived-file writer despite the parent offering extended derived-file scope; parent can materialize clones later. No final119 acceptance or build was attempted.

## Parent proposal decisions and remaining limits

Accept local SCH timing anchors, canonical same-study aliases, nine gap-state fixes, KW comparator distinctions and THN102 class boundary. Modify corpus timing proposals with explicit timingBasis corrections. Modify optional verified-abstract labels to identify the separate report author/access level. Independently require mixed-provenance splits and report-versus-overlap identity corrections rather than simply approving first-pass decisions.

No execution blocker remains for this bounded patchset. Scientific limitations remain explicit per record: inaccessible full primary model/KW methods, unreported human safety tables/BARS, citation/title discrepancies, source-bundle contributions, animal/cohort/FAERS overlap, sparse case causality and formulation/metabolic exposure equivalence. These are not filled by new literature, shared targets or graph sign inference. Remaining families, complete119 reconciliation/acceptance, final build/tests and actual served-browser verification belong to the parent and are **not complete here**.
