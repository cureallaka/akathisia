# C04d independent family reconciliation — not final acceptance

## Exact scope and immutable inputs

- **9 records:** edara, mblue, ss31, ipam, ma5, motsc, nad+, nrh, nmnres.
- **186 raw source-item decisions / 265 original claims**, including empty decisions and every complete raw non-item field. Counts by original record: edara21/23; mblue20/25; ss3122/27; ipam13/17; ma522/18; motsc17/20; nad+22/49; nrh22/43; nmnres27/43 (items/claims).
- Personally read **every actual content line1–11018** of `family-input/C04d.md`: 1–200, then contiguous250-line chunks201–10950, then10951–11018. Actual END marker is line11018. Index metadata11019 includes the terminal newline; there is no invented unread content line11019. Independently checked **528647 bytes** and SHA256 **c3f37dd2dfaad9c7830df63178d3fb2acabd4cffdff7d3822066f985ec793779**.
- Read complete `family-input/C04d.json`1–39; this pins original B31/B32/B33 review hashes. Their complete9 raw records and complete original review decisions were read in the packet, not selected anchors.
- Read all of CONTRACT.md, FAMILY-REVIEWER-INSTRUCTIONS.md, GRAPH-ADDENDUM.md, TIMING-ADDENDUM.md, FIRST-PASS-VALIDATION.md, BUILDER-INTERFACE.md and `tools/materialize-rank-v3-family.mjs`. Read `B32-NOTES.md`1–34 for explicit post-save amendments. Original reviews are preserved, not silently rewritten.
- **Independent targeted original-graph inspection only:** nine original **graphs2** files, **53 complete edge objects,2 complete identity nodes,1 compound identity object**, plus surrounding context and SS31's complete searched_not_found list. This is **not** a second complete18-graph pass, a full primary-paper review, or a119-record pass. First-pass graphReview prose was read as author context, not counted as my independent full graph reading.

### Full targeted graph objects/ranges actually read

All ranges below refer to original `pathways/graphs2/<id>.json`; read calls included surrounding lines. Partial neighboring objects are **not** counted as full inspection.

| Record | Full objects and context |
|---|---|
| edara | e47(3137–3224); p43–p48(5225–5445); p51(5536–5581) |
| ss31 | p36–p39(4176–4336); searched_not_found5661–5732 |
| mblue | e27(2373–2451); p63(5805–5844) |
| ipam | e15(1564–1614); p31(3935–3969) |
| ma5 | compound/c_ee/m_ma5(1–41); e1(968–995); p12(2872–2906); p27–p32(3462–3684); p39–p45(3902–4171) |
| motsc | e40(2713–2746); p21–p22(3675–3745); p27(3904–3939); p37–p38(4321–4395); p44(4603–4647) |
| nad+ | e46(2877–2911); p40(4493–4521) |
| nrh | p2–p5(2904–3051); p26(3808–3847); p32–p37(4044–4258) |
| nmnres | p2(2964–3009); p72(5750–5784) |

Fourteen of these graph objects now have explicit hash-bound supplemental decisions with23 claims (MA5 six objects/nine claims; MOTS-c five/eleven; NRH three/three). Others adjudicate identity, ascertainment or disputes without duplicating existing raw observations.

## Ascertainment reconciliation: what a retained null does and does not mean

**All primary trial AE tables and FAERS full PT/search banks remain personally unverified.** This is a reconciliation of exact banked statements, not a claim that either first-pass reviewer independently verified primary tables. An explicit banked reporting negative is labeled and qualified as such; neither missingBARS alone nor favorable adjectives decide it. A complete/meaningful routine AE-surveillance negative can be retained without BARS. Conversely generic no-report/no-exposure or omission from common/top-N/significant-signal lists cannot become a negative.

### Edaravone

Retain three **banked** named-AK reporting/signal-negative representations:

1. human/0 identifies **3149 reports,2017–2024**, not exposed-person or examined-patient denominator; median43day onset is for **all AEs**, not AK.
2. human/1 explicitly says AK/motor-restlessness/tardive syndromes were not among detected signals in the route-stratified analysis. The bank asserts a named-term negative; actual primary exhaustive term inclusion versus selected-signal reporting, thresholds/CI and route denominator remain unverified.
3. inv/0 bundles PMID39982214 and two2025 FAERS titles, not a new cohort or sole PMID39982214 representation.

**Actual report identities remain different.** Added the same conservative FAERS overlap **cluster** to all three, and corrected inv/0's study identity to an explicit bibliography bundle. Result: one conservative reporting-support unit rather than two independent-looking units. Same reports likely overlap; neither exact equality nor independence is claimed.

The bank's explicit named-term negatives are not treated as therapeutic benefit, zero events, risk absence, incidence, or four-state follow-up. human/2 supplies only a **≥10% label/common-AE list**: stays unassessed. Generic acute/0 and tardive/withdrawal/persistent no-study summaries stay gaps. If primary checking reveals the purported term-negative is merely top-N/significant-list omission, demotion is required; the current annotation explicitly preserves that unresolved boundary.

### SS31

Retain six narrowly qualified **banked** AK reporting-negative representations across **three actual trial reports**, not six independent studies:

- MMPOWER-3: acute/0, human/0, inv/0;109active/109placebo,24weeks, explicitly self-report AE capture.
- MMPOWER-2: acute/1#0, human/1;N30 crossover, spontaneous AE capture.
- Adult dose escalation: acute/1#1;N36. This paragraph explicitly names no AK/EPS; the different human/2 paragraph supplies only a **composite movement-AE negative**, retained as eps_unspecified and not upgraded to AK-specific.

Full bank context says AEs were captured and explicitly names AK-negative wording, beyond a generic well-tolerated adjective or simply missing BARS. This supports a limited **reported-AE null**, not verified exhaustive screening. Primary table thresholds, complete term banks and participant overlap are unverified. Trial duration24weeks does not establish acute etiology, tardive latency, withdrawal ascertainment or >3months AK. All six remain unspecified; no states copied into four tabs.

### NR-SAFE consistency correction (material change from B33)

Changed **nad+/human/1#4** and **nrh/human/1#4** from unassessed to **tolerability_null / unspecified**. Their own source wording is **“no akathisia”**, attached to the same identified NR-SAFE report, not an outcome imported from another ligand or a broad family warning.

Full actually read family context supplies:

- NR-SAFE2023 / **PMID38016950**, PD **N20**,10NR/10placebo; **NR3000mg/day** for fourweeks.
- Explicit AE monitoring, **all AEs mild**, and the actual heterogeneous coded category: **3events/3persons of10 NR versus1/1 placebo**, comprising increased dyskinesia, increased rigidity after NR cessation, and reduced subjective levodopa need.
- Tremor **2NR/2placebo**, with during/poststop timing distinguished; cramps after stopping and underlyingPD/levodopa confounding.

That is an identified safety dataset capturing real neurological events, with an explicit banked noAK statement—not generic literature nonappearance. Excluding solely because noBARS/granular AK scale while retaining SS31 self-report negatives would be inconsistent. Retain the narrowly qualified reporting endpoint **alongside**, not instead of, the actual mixed nonAK events. Primary complete AE tables/AK term coverage were **not** checked. A conservative alternative is demotion pending primary table verification; the parent/global adversary should adjudicate this ascertainment boundary, not force equal counts.

**No current-compound direct AK null is created:** actual tested **oxidizedNR** remains conspicuously named and **class** relative to intactNAD+ or reducedNRH. Shared NAD metabolism does not establish equivalent dosing, CNS exposure, actual humanNRH exposure or clinical safety transfer. This same-claim reconciliation is not a blanket rule that every NR/precursor gap becomes a null.

NADPARK and NOPARK generic noAK/newEPS phrases remain unassessed **for source-specific reasons**: supplied safety summaries do not establish a complete/meaningful AK-negative enumeration or term-level capture in those actual reports. NADPARK has favorable well-tolerated/responder wording but no detailed AE ascertainment; NOPARK has a broad noAK/not-excess sentence, not a supplied complete negative endpoint. Bundled precursor-wide nonlisting, niacin-label omissions and incomplete nonPD/NIAGEN cohort bundles stay gaps. This is **not** a BARS-only veto. The bundled acute/0 NR-SAFE/NOPARK generic reporting summary is not a separate well-defined negative dataset and remains unassessed; the detailed NR-SAFE own-source endpoint is the qualified reporting representation.

## Nine record-specific scientific decisions

- **edara:** preserve catalepsy/PD-task and nigral biochemical benefit as nonAK, RLS/iron/ferroptosis hypotheses with possibly counterproductive iron lowering; actual FAERS denominators/term coverage limited as above.
- **mblue:** preserve real serotonin toxicity, generic restlessness-spectrum background, animal catalepsy harm and LID/PD-model benefit separately. No diagnosed MB-specific AK from syndrome membership. Full p63 explicitly says tested-MB inclusion inferred from abstract-level term matching, whereas raw directly attributes MB: preserve that unresolved identity uncertainty. e27 supplies serotonin-syndrome case PMID18166746, not an AK diagnosis. CommonCNS/overdose omissions remain gaps; dechallenge resolution is not withdrawalAK.
- **ss31:** banked trial nulls qualified above; preserve composite human/2 specificity, MPTP dopamine/neuron biomarkers, FRDA motor benefit and MitoQ failedPD efficacy as separate endpoints. Correct bio/3 study to actual2020 iron review, not a falsely combined2020/2026 report.
- **ipam:** full e15 says amide→IPA conversion and intact-amide receptor activity unproven. IPA parent/component is not demonstrated metabolic exposure, no receptor-class transfer. IPAM mitochondrial assays, IPA cell survival/DRD2 predictions, AhR ordinary locomotion, HIF1alpha opposing branches and RLS are not AK. FAERS nonappearance without exposedIPAM denominator is a gap.
- **ma5:** apply B32-NOTES explicit post-save **inv/1 and inv/2 opposite→background**. Haloperidol complexI toxicity is not opposite MIC60 liganding; human-cortex work remains assay. Catalog S-ethylester versus studied free-acid/racemate identity and hydrolysis stay unproven. Add actual graph MPTP36382486, C.elegans36076995, VPA37917568 and ALS42770300 motor/biomarker observations rather than repeating raw no-behavior generalization. Split ALS fly animal versus human-derived-cell assay. Add boar/ram lowdose sperm benefit and boar **10nM or>4h** membrane/ROS harm40589524; ex-vivo assay is not clinicalEPS/AK.
- **motsc:** apply B32-NOTES **mech/2#2 animal→unspecified**: metformin review gives no species/preparation for that6OHDA harm precedent. Preserve both AMPK protective/harmful target contexts. Add VPA41706383 social/repetitive benefit versus anxiety/neocortex failure and unchangedBH4/BDNF; native systemicYmaze null versus analogue/centralmemory benefit; oralnative inefficacy versusIPnative colitis benefit; healthspan benefit versus lifespanNS; painmodel limited-tolerance/no-motorimpairment. Native/engineered/parentbiology/endogenousmarkers/mixtures are not interchangeable actual exposure.
- **nad+:** intactNAD identity; NR/NAM/niacin class not direct. Preserve NR-SAFE mixedEPS/medicationneed and comparator tremor details, cessation rigidity/cramps as **notAK or withdrawalAK**, NOPARK failedbenefit/comparatorworsening **with neutralDaTSPECT**, short exploratorypositive/responder studies and B6-notB3 distinction. Graph e46 “Safety established” and p40 noEPS are stale/overbroad, not current safety proof.
- **nrh:** human evidence actuallyNR, no humanNRH exposure. DirectNRH highdose mouse behavior/circadian/treadmill harm is not explicitAK-like or persistentAK. Add macrophageproinflammation assay35479098, tissue-specific hearingbenefit41759794 and NQO2-clozapine14617031 genotype context, never NRHAE. NOPARKongoing p26 stale versus raw actualresult. Target-only primate AK-like benefit retained but unsupported **acute→unspecified** for acute/0#0 and inv/0#0: actual antagonist latency not given; genericacute framing/modelinduced title is not an independent timing anchor. Parent may adjudicate a genuine onehop same actualstudy/subject/kind/phenotype/domain global anchor; no outcome/class transfer or chained borrowing.
- **nmnres:** specific fixedmixture identity, monotherapycomponent versus oxidizedNRclass. Retain reserpineVCM/LID benefits with failedlocomotor/exploratory/bodyweight rescue across distinct actualmodels and preservedLDOPA efficacy. SHSY5YhaloperidolROS/autophagy rescue is assay, not AK/catalepsy. Moclobemide1687486 case is **target**, not established sameclassnutraceuticalcombo; retain **tardive only**, no>3monthduration/withdrawalonset borrowed from separate1989n52cohort. OpposedMAOA hypotheses do not become actual currentcompoundAEs; adjunctschizophrenia missingAK measures remain gap.

Every record has meaningful source-specific recordNotes in the patchset, including disagreement resolutions, overlap notes and remaining limits. Original grades, citations/nullIDs, source text and hashes are unchanged. All quotes/citationIndices are guarded/validated; no timingSourceKeys were added, because no new specific timing state was established by an independent onehop anchor.

## Guarded changes and validation

- **22 field patches +14 supplemental graph decisions =36 explicit changes**. These include three B32 post-save amendments; Edaravone actual-identity/overlap corrections and ascertainment qualifications; SS31 actual iron-review identity; the two NR-SAFE reporting-null corrections and their source-specific context/timing; and two nonscoring primate target timing corrections.
- **Read-only strict preflight passed** using `node tools/materialize-rank-v3-family.mjs C04d --check`:9records,186rawItems,14graphItems,**288totalclaims** (265original +23graph),36changes, no files written, no existingrecords before materialization.
- Helper validates exact original review/packet/frozen-source hashes, expected guards, source-item coverage, graph-object hashes, exact normalized-whitespace quotes, citation bounds and strict phenotype/kind/state/timing contracts. This is traceability/schema validation, **not scientific proof** or final ledger acceptance.
- **Materialization passed** using `node tools/materialize-rank-v3-family.mjs C04d`, writing NEW `C04d-records.json` and `C04d-materialization.json`: status family-materialization-validated-not-final,9records/186rawItems/14graphItems/288claims,36changes. No existing output was overwritten.
- **Post-save read-only reconstruction passed** using the same helper with `--check`: existingRecordsMatched:true, noFilesWritten:true. Original review hashes and all frozen source/graph hashes remain unchanged under the helper.
- A separate read-only eligibility audit using the core `isEligibleClaim` found: edara3 representations→1conservative direct human unspecified-tolerability cluster; ss316representations→3actualtrial direct human unspecified-tolerability clusters; nad+1 and nrh1representation each→1class-only human unspecified-tolerability cluster of the **same NR-SAFE report** (direct0 in both). All five other records0eligible; no eligibleAK benefit/harm, no animalAK-like direct/component/class observation and no specific acute/tardive/withdrawal/persistent scored state. The cross-row cluster totals are NOT independent evidence or risk estimates. All23graph-added claims remain nonAK/nonscoring.

## Remaining limits / parent adjudication

Primary full AE tables/FAERS termbanks remain unverified, as do MB tested identity, NOPARK410versus393 denominators, participant/report overlap and incomplete review-level bundles. Distinct actual studies/reports are not equated merely because conservatively clustered. No independent-study or incidence claim. Nonsignificance is not equivalence, zero events or no risk. Counts are derived reporting support/coverage; zero means unknown/no eligible evidence in the chosen view.

Only C04d reconciliation outputs were created. No originals/source/graphs/v2/snapshot/UI/code/OE/newliterature/livebuild or final119acceptance; no subagents or background jobs spawned. Parent must read/adjudicate all clinicalclass/null boundaries and the recorded conservative alternative before global acceptance.
