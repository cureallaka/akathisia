# G0206 independent final global QA — reviewed, not final acceptance

## Authority, exact input and real reading

Only `reconciliation/G0206-review.json` and this notes file are owned/written. No children, background jobs, network/OE/new literature, original/source/family/code/UI edits, materializer, ledger, final build or acceptance were undertaken.

Read all of GLOBAL-REVIEWER-INSTRUCTIONS, CONTRACT and the GRAPH, TIMING, **PROVENANCE** and FIRST-PASS-VALIDATION addenda before disposition. The authoritative `global-input/INDEX.json` entry at **217–241**, not guessed prompt metadata, says:

- packet **G0206**, **149** source items;
- **332260 bytes**;
- SHA256 **84978c70e52b34ff0cb71cd359add077cdd58c25fc1bc079e089517541b2d0da**;
- **8410** newline-split entries.

Independently measured bytes and SHA match. Actual content is **8409 newline-terminated lines**, with the END marker at **8409**; the 8410th split entry is empty. Personally read **every actual content line 1–8409**, including every full original source object, reason and assembled claim object: 1–200; contiguous 250-line chunks 201–450 through 7951–8200; then 8201–8409. No capped or skipped interval. Enumerated **149** actual headings, exactly matching the decisions.

Independently verified `reconciliation/assembled-draft.json` SHA256 **d8e1c000774b62468f5b4dc25ccf6f7f63b4d99e327d41072948debb38f01b2c**. Assembly JSON was used read-only for exact guard/count checking, **not** claimed as a third complete119-record semantic review.

### Declared coverage

| Dimension | Count |
|---|---:|
| Assigned source decisions | **149** |
| Raw source items | **148** |
| Supplemental graph source items | **1** (`pira/graphs2/edges/p50`) |
| Complete assembled claims in these items | **192** |
| Keep decisions | **135** |
| Correct decisions | **14** |
| Guarded field patches | **33** |
| Changed item arrays / added claims | **0 / 0** |

No local recovered observation establishes an additional eligible humanAK or explicitly identified animalAK-like outcome. This is a finding of the actual source audit, not an assumption that the G02 routing must be correct. Real nonAK benefits, harms, comparative nulls, failed outcomes and background diagnosedAK remain visible.

## Concrete corrections

### 1. Intact NAD+ identity, not a generic NAD-repletion row

Original `graphs/nad+.json` compound and `nad_plus` explicitly identify **ChEBI:15846**, endogenous pyridine dinucleotide cofactor. Membrane/BBB transport limits and distinct precursor use are explicit. The historical raw `compound` bundle of NAD+/NR/NAM/NMN/niacin is preserved verbatim; it does not redefine the current row after the parent scope decision.

**22 guarded relation changes** across the nine local NAD+ items replace **class → target** for actual NR, NAM and niacin precursor exposures. They remain target/parallel biological precedents, not the intact cofactor's narrow functional clinical class or actual current NAD+ administration. Nothing changes real outcomes into mechanisms or unknowns:

- NR-SAFE dyskinesia, tremor and poststop rigidity/cramps remain real nonAK events, with PD/levodopa confounding.
- NOPARK placebo-relative motor/nonmotor worsening remains harm, not erased by modest size or neutral imaging.
- NADPARK responder-subgroup benefit remains exploratory benefit, not whole-cohort efficacy.
- NR mouse early behavior benefit, later dopamine/gene decrease and NAM rat neurodegeneration remain separate conditions/directions.
- Target engagement is not a symptom endpoint; CD38-inhibitor plus NR assay is not isolated NR or intactNAD monotherapy.

One extra quote patch restores the full negation in NADPARK's EPS gap: **“new EPS reported” → “No akathisia or new EPS reported”**. Kind remains unassessed, but the displayed quote no longer implies a positive EPS observation.

The fully read foreign `nad+/human/1` source in G0102 has **five** NR claims, including a qualified banked AK-reporting null. Its exact hash/quote appear in the recommendation. Parent should change provenance under intactNAD scope **without deleting the actual limited negative**. It becomes **unscored for intactNAD because of provenance**, not because BARS was absent. No local patch touches that foreign item.

**NRH is different:** its original complete identity and functional precursor context support a qualified NAD-repleting nucleoside precursor class. Local actual NR class labels are retained for NRH, with no humanNRH exposure, dose/CNS equivalence or cell-pathway clinical equivalence implied. Do not propagate the intactNAD demotion indiscriminately.

### 2. Phenylpiracetam structural antecedent is not component exposure

`phenyl/human/0#1` and `phenyl/inv/3#0` still used **component** for piracetam, despite source contexts themselves saying it is neither ingredient nor metabolite. Apply PROVENANCE-ADDENDUM consistently: **background**, with context corrections removing the obsolete parent convention.

The real piracetam TD crossover benefit remains benefit, the Cochrane conflict remains visible, and the tried-for-refractoryAK mention remains unassessed rather than invented success/failure. Actual R/S phenylpiracetam constituents keep their exposure-grounded component classification. This is not a blanket rejection of chemical relatives or real constituents.

### 3. Actual PBA constituent exposure in a fixed mixture

C04f explicitly chose inferred for PB-TURSO because mixture effects cannot isolate PBA. Complete original `graphs2/pba.json` compound aliases identify PBA as **“component of AMX0035/Relyvrio/Albrioza”**; complete e19 states **co-formulated with taurursodiol**, oral, CENTAUR. Therefore actual named exposure is not hypothetical.

For the specific CENTAUR `pba/human/0` item, propose **component**, with strengthened context, for both the missingAK endpoint and actual GI/fatigue/dizziness AEs. This is **borrowed whole-formulation exposure, not direct monotherapy**, causal attribution, or a blanket combo-direct upgrade. Actual harms are not erased because the component effect is non-identifiable. AK remains unassessed, not promoted to a null.

The heterogeneous `pba/acute/0` UCD-label-plus-CENTAUR gap is left inferred as a combined-summary attribution, not silently rewritten into one formulation. Its reason now explicitly distinguishes the actual constituent exposure. The parent must adjudicate the enum convention transparently before extending it to any foreign mixture sources. Psychiatric adjunct PEA trials and resveratrol adjunct trials retain their actual named-agent exposure; lack of monotherapy isolation does not automatically erase those experiments either.

### 4. NMN/resveratrol: measured modality matters, but two-step transfer is not forced

Complete original `graphs2/nmnres.json` p2 specifies **human-recombinant enzyme assay**, kynuramine/HPLC, MAOA IC50~0.31uM, ~50-fold vs MAOB, **competitive/time-independent** inhibition. It is substantive functional evidence, not merely a chemical/nutraceutical family label. Local `mech/1#0` context now makes that evidence and the achievable-exposure/assay limitations explicit. Human enzyme origin remains **assay**, not clinical patients.

The separate observed moclobemide tardiveAK case was read in full at the three foreign G0102 representations. Recommendations contain their exact record/key/hash/quotes. Appropriate parent options:

1. Retain **target for the whole fixed blend**, with a rationale based on mixture/clinical exposure uncertainty and the component-to-class-to-mixture two-step — **not** a polyphenol/nutraceutical veto.
2. If a branch-level functional comparison is displayed, qualify **single-resveratrol reversible-MAOA class** conspicuously, without saying the blend was administered or shares established clinical RIMA exposure.

No forced eligible count or whole-combo class upgrade is proposed. All three representations are **one1991PMID1687486 case**; explicit tardive timing is retained, not >3month duration or withdrawal emergence borrowed from the distinct1989n52 cohort.

The local NOPARK NR context is similarly clarified as a qualified functional precursor-class precedent for the **NMN constituent only**, not proof the whole blend is an established clinical precursor-class exposure. Its real motor worsening remains.

## Active checks that did not warrant promotion

- **Muscimol human/3** genuinely reports a comparative restlessness/AK joint endpoint, RR1.05 CI0.32–3.49,2RCTs,n80. It was not ignored because it was negative. But drug allocation and isolated AK are not supplied; baclofen/progabide/THIP span modalities. Background other-restlessness comparative null remains, not a fabricated muscimol AK-specific null.
- **MTEP** dipraglurant/mavoglurant frequent-CNS-AE summaries do not establish complete AK-negative capture. Akinesia is not AK; dyskinesia AEs remain harms.
- **NR-SAFE** detailed foreign own-source negative is not a BARS-only exclusion. Generic bundled acute summaries, NOPARK/NADPARK favorable or no-signal wording, niacin-label omissions and incompletely identified nonPD NR bundles do not thereby become separate AK-reporting negatives. No missing-outcome or common-list term is upgraded.
- **Nipecotic/tiagabine** actual tremor and nervousness/agitation are retained, not diagnosed as AK. No validated scale is not alone dispositive, but the supplied omitted-term summaries/uncertain coding do not establish a targeted or complete AK endpoint.
- **PEA** formal composite ESRS nulls remain in two distinct adjunct cohorts, not monotherapy protection or isolated AK nulls. Single-case RLS benefit remains RLS despite shared urge-to-move biology.
- **NRH highdose mice**, muscimol regional locomotion/PLMS, phenylpiracetam stimulant open-field activity and neboglamine basal-locomotion/FLI findings are not explicitly identified AK-like models.
- **Pira p50** asserts only banked EPS benefit, not controlledAK. Its primary-outcome-unverified context is retained; another report's11270931 identity check cannot verify6128331 outcome.
- Original phenyl graph **e_S_NET** sign0/no significant NET/5HT activity overrides reading the bare “binds” edge label as positive NET inhibition. Original **p8** rodent neuroleptic-like tests do not establish D2 blockade, catalepsy or AK.
- **PP30** unverified identity does not inherit MPC clinical exposure from a vendor name. TZD antiLID source mismatch remains visible as context, not certified benefit from the impairment pilot or current-agent AK.

## Additional real reading, not inflated coverage

Full family notes: C04d1–99 and C04f1–121. Targeted family review JSON segments C04d45–57 and C04f1–80 were consulted for disputes; some long C04d JSON lines were capped, and no claim of reading their unread tails is made. Complete corresponding notes supply the rationale.

Targeted non-item/context packet ranges: NAD+1–180,737–836; NMN/resveratrol1–65,6100–6169; phenyl1–65. These are **not complete reread packets**.

Targeted complete **original** graph objects and surrounding ranges:

- `graphs/nad+.json`1–100: compound/nad_plus, IV/intranasal identity/transport context.
- `graphs2/nrh.json`1–55,2855–3022: compound/n_nrh, p1 classification, p2–p4 macrophage assay context. Partial neighbor p5 is not claimed complete.
- `graphs2/nmnres.json`1–70,2945–3029: compound/blend/NMN/resveratrol/oral identity, p2 MAOA assay. Partial neighboring edges not counted.
- `graphs2/pba.json`1–85,2355–2419: compound/PBA/oral/class identity, e19 co-formulation/CENTAUR.
- `graphs2/phenyl.json`590–669,1180–1269,1600–1654: complete e_S_NET,e_adv_insomnia,e_adv_anx,p8.

Foreign G0102 full items:755–881 and1003–1207, for recommendations only. `record-consistency.json`1–100 was inspected, not the complete file. No claim of complete unassigned graphs, primary papers, all119 records, or third all2650-item review.

## Read-only output self-check, disagreements and limits

A simple **read-only** PowerShell JSON/assembly guard check found:

-149 decisions, zero duplicate record/key decisions;
- zero differences against all149 actual packet headings;
-192 assembled claims,148raw/1graph items;
-33 patches across14 assigned items;
- **zero scope, missing-item or exact-expected-value guard errors** against post-family assembled arrays.

This is an output integrity check, **not** a scientific acceptance run or materializer/build. No arrays were replaced, so there is no mixed old-index/atomization issue. Original source grades/citations/null IDs/bytes are unchanged.

Disagreements are explicit: C04d precursor-class interpretation under intactNAD scope; structural-only component remnants in phenyl; C04f's mixture-to-component enum convention; and NMN/resveratrol functional-class rationale versus whole-blend exposure uncertainty. The parent owns adjudication, not a proposed count target.

No new timingSourceKeys, alias merges or generalized cross-record AE warnings were invented. Canonical reports are not the same as conservative overlap clusters; report bundles and uncertain denominators are not independent studies or permissions to borrow timing. Human-derived cells remain assays. Long trials, years of exposure, dechallenge, chronic neuroplasticity and TD do not establish persistent/withdrawal/tardiveAK without actual symptom evidence.

Primary complete AE term banks, original model methods, NOPARK410/393 denominator reconciliation, placeholder bibliography, graph author assertions and single-case clinical exposure equivalence remain qualified **banked uncertainties**, not independently verified papers. These are scientific limitations, not an execution blocker.

**Counts mean evidence support/coverage only — not incidence, clinical risk, certainty, safety or therapeutic superiority. Zero remains UNKNOWN/no eligible evidence in the selected view.**
