# Offline v3 builder interface

**Implementation only: no final live build/output has been run.** Finish reviews/reconciliation and approve exact hashes first. Never refresh frozen fingerprints. Counts are support/coverage units, not clinical risk, magnitude, certainty, independent studies or treatment rankings. **Zero = unknown/no eligible evidence in this view.**

## Command/API

From project root, only after reconciliation:

```powershell
node pathways/tools/rank-akathisia-v3.mjs --check
# AFTER explicit approval of this reconciled.json byte hash:
node pathways/tools/rank-akathisia-v3.mjs --write --approve-reconciled <sha256>
```

Default is check-only. Optional `--root DIR`/`--backup DIR` relocate the SAME frozen inputs; `--generated ISO` fixes the only nondeterministic output field. Imports perform no I/O.

- `rank-v3-evidence.mjs`: enum constants; `validateClaim`, `validateRecord`, `validateRecords`, `resolveRecord`, `claimDisposition`, `isEligibleClaim`, `clusterSignature`, `aggregateView`, `aggregateRecords`, `validateAggregation`, `canonicalRecordSha256`, `stableStringify`, `sha256`, `extractSourceItems`, `extractGraphItems`, `graphLeafText`, `graphCitations`.
- `rank-akathisia-v3.mjs`: `inspectFrozenInputs({root,backupDir})`, `verifyBackup({backupDir})`, `historicalBaseline(inputs)`, `loadReconciledInputs(inputs)`, `validateAcceptedLedgers(ledgers,reconciled,inputs)`, `buildV3({root,backupDir,generated})`, `writeBuild(build,{approvedReconciledSha256})`, `main(args)`; reexports `canonicalRecordSha256`.
- `buildV3` returns `{data,audit,beforeAfter,reconciledSha256,options}` without writing. `writeBuild` revalidates inputs and rejects stale/mutated results before staging.

## Accepted inputs

`reconciled.json`:

```js
{version:3,status:'reconciled',inputManifestSha256,contractSha256,
 reviewFiles:[{path:'reviews/B01.json',sha256}, /* exact39 assigned files */],
 reconciliationFiles:[{path,sha256}, ...], records:[/* full reviewer records */]}
```

Preserve original review files; corrections belong in final records. Original hashes, assignments, full record/item coverage, quotes/citations/enums are checked. Extra/missing review JSON or duplicate decisions fail. A recovered original first-pass cross-field state-contract error is preserved and separately disclosed under FIRST-PASS-VALIDATION.md, not silently normalized or accepted scientifically; all final records pass the strict contract. The loader requires that explanation's accepted hash when such errors exist and audits affected records. Every final claim requires canonical trimmed `study` (optional `cluster` override). Every source decision requires a specific `reason` plus `claims:[]` or complete claims. Records require both graph reviews and explicit cautions/omissions/duplicates/disagreements arrays.

One or more **nonoverlapping accepted semantic JSON ledgers** must explicitly sign off all119 exact final records:

```js
{version:3,status:'accepted',inputManifestSha256,contractSha256,
 reviewFiles:[/* COMPLETE exact accepted39-file set with hashes */],
 records:[{id,acceptedRecordSha256,reason:'Actual reconciliation findings/resolution'}]}
```

`acceptedRecordSha256 = canonicalRecordSha256(finalRecord)`: recursively sorted object keys, array order preserved, SHA256 over UTF-8 canonical JSON. Changing a claim, caution, timing or graph addendum invalidates signoff. After actual reconciliation, print hashes without approving/writing anything:

```powershell
node --input-type=module -e "import fs from 'node:fs'; import {canonicalRecordSha256} from './pathways/tools/rank-v3-evidence.mjs'; const r=JSON.parse(fs.readFileSync('pathways/rank/repass-v3-20261015/reconciled.json','utf8').replace(/^\uFEFF/,'')); for(const x of r.records) console.log(x.id,canonicalRecordSha256(x));"
```

Separate bindings cover the frozen manifest/contract/assignments, **119 raw records, 2650 raw items, 238 full graphs**, full packets, all119 lossless reading views and all446 Desktop backup files. Reading-index SHA256: `f8fd84b57e563fbc8f84d57459ca19e35520ff18cc4289d68473ad3dd2a9c16e`. Inventory SHA256: `55d69b58f859cf95d86061e74ff4716d5faec1ae1e6f9a4b361f324d32ef0b69`. Unrelated graph IDs outside the curated119 are not captured drift. Verified legacy baseline:775 selected references/691 unique source items.

Quotes must be contiguous source substrings after **only** collapsing JavaScript whitespace runs to one space and trimming; no case/punctuation normalization. Citation indices are unique in-range integers; full originals/null IDs survive. Eligible observed endpoints require states; mechanisms/other phenotypes/non-observed kinds use `[]`. Unspecified cannot coexist with specific timing. Mechanical endpoint/timing guards can veto missing support, not classify evidence or replace semantic reconciliation.

### Graph/timing addenda

- Optional `record.graphItems:[{key,sourceSha256,reason,claims}]` resolves only to original frozen `graphs|graphs2/nodes|edges/ID` objects. Hash `JSON.stringify(originalObject)`. Source text joins recursively collected string leaves with ` — `; original citations recursively collect `citations[]`, deduplicated by exact JSON in traversal order. Use `extractGraphItems` for exact values. Retain actual graph path/index/ID; never invent raw indices. Hypotheses remain unscored. Raw2650 coverage and supplemental graph counts are separate. `reconciliationFiles` must hash-accept **GRAPH-ADDENDUM.md** if any original/final graph decision exists.
- Optional final `claim.timingSourceKeys:['acute/0']` borrows **timing only** from selected, reviewed sources. An explicit `corpus/otherId/acute/0` key can refer to the same represented experiment elsewhere in the frozen corpus, never an outcome absent from the current item. `validateRecords` supplies the complete accepted record/input set; standalone `resolveRecord`/`validateRecord` require `{timingRecords,timingInputs}` options for cross-record anchors. Anchors require genuinely observed endpoints with the same actual canonical `study`, tested subject, endpoint kind, phenotype/domain/state, no own timing links, and strict own-source support. Current-row scoring eligibility is NOT required: real target/background/opposite observations can carry factual timing while still scoring zero; inferred mechanisms cannot. Both anchor and receiving own endpoints are checked when a link is used. Matching overlap/dedup clusters alone is insufficient to transfer a time course; manual reconciliation must still verify cohort/comparator context. All requested states must be covered; self/unknown/unreviewed/different-study/chain/cycle links fail. Own endpoint/quote/citations cannot borrow. Resolved claims retain `timingSourceKeys` plus `timingSourceIds:['record/acute/0']`. `validateClaim` alone stays strict unless given already validated `timingItems`; `validateRecord` establishes the one-hop checks. Hash-accepted **TIMING-ADDENDUM.md** is mandatory when links occur. Accepted final-record hashes bind both extensions and their context/timing explanations.

## UI output

```js
window.AKATHISIA_RANK = {version:3,generated,against,
 rubric:'rank/repass-v3-20261015/CONTRACT.md',method,coverage,
 stateKeys:['acute','tardive','withdrawal','chronic_persistent','unspecified'],
 domains:['human','animal','all'],records:[/* all119, including zero */],
 maxima,problems:[],unrated:[]};
```

Modes: `direct|all`; axes: `benefit|harm|tolerability`; defaults: **human/direct**. Never fall back to legacy weighted `states.rows`.

- Record: `{id,name,families,exposure,compound,statusByState,items,claims,cautions,omissions,duplicates,disagreements,graphReview,views}`.
- `views[state][domain][mode] = {benefit,harm,tolerability,drivers:{benefit:[],harm:[],tolerability:[]},counts:{benefit,harm,tolerability,clusters,claims,sources}}`. Axis values equal complete driver-array lengths. `counts.claims` counts representations, not independent studies. `maxima[state][domain][mode] = {benefit,harm,tolerability}` uses true maxima, including0; handle zero denominators.
- Item: `{id:'record/key',key,sourceSha256,reason,claimIds,text,raw,path,section,index,sourceType:'raw'|'graph',graphId?,originalGrade,originalInferred,originalContext,originalCitations,originalStates}`. Source metadata/citations are immutable originals, never reviewer rewrites.
- Claim: `{...reviewedDimensions,id:'record/key#claimIndex',sourceId,selectedCitations,eligible,disposition,timingSourceIds?}`. Index is zero-based within its decision. Keep **all claims**, including phenotype/mechanism/gap lanes. Disposition: `eligible`, `excluded_kind:<kind>`, `excluded_relation:<relation>`, `excluded_phenotype_domain`.
- Driver: `{id:'record/cluster/<sha256>',key,study,cluster,studies,count:1,phenotype,domain,kind,state,representative:<full claim>,members:[all claim IDs],sources:[all source IDs],relations:[...]}`. `key=JSON.stringify([claim.cluster||claim.study,phenotype,domain,kind,state])`; context/cohort distinctions belong in canonical labels. Follow **members → claims → sourceId → items** for every trace. No top-N truncation.

Only observed human `akathisia`/animal `akathisia_like` benefit/harm/tolerability_null with direct/component/class provenance count. Identical filtering/grouping applies to all/direct; direct is a true subset. Human/animal remain separate clusters even in all-domain. Unspecified stays separate. Axes never subtract; grade/status never weights/gates. Other phenotypes, excluded provenance/domains, mechanisms, efficacy-null and unassessed remain visible but unscored.

## Outputs/caveats

After approval, writes **only** root `akathisia-rank-data.js`, repass `review-audit.json`, `before-after.json`. Parent owns UI/REPORT.md/primary verification. Audit includes dispositions, exhaustive clusters/memberships, cross-row overlaps, old selected reviewed/omitted/excluded, fresh raw items, graph supplements, timing provenance and accepted reconciliation. Before/after uses the verified Desktop backup and labels historical weights/new counts as different units; no historical-score invariance.

Validation/serialization precedes writes. Same-directory staging, per-file atomic renames and ordinary-I/O rollback are implemented; three separate files cannot be filesystem crash-atomic. Preserve leftover `.rollback` files after interrupted commits. No network/publication verification, browser/server, corpus/graph/ratings-v2/snapshot edits or final live build occurred during implementation/testing.
