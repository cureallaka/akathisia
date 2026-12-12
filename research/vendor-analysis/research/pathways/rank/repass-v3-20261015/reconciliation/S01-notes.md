# S01 independent global consistency review — recommendations only

**Status: review-complete-not-final.** This is a bounded cross-family source-applicability review before parent adjudication/final119 acceptance, not a new first pass, final ledger, source correction, clinical ranking or119 dual review. Only `reconciliation/S01-review.json` and this notes file were written. **No agents or jobs** were started. No original/source/graph/v2/snapshot/review/clone/UI/code edits, materializer/build/browser work, new literature, OE or web retrieval occurred.

## Reading and verification scope

Read the complete CONTRACT, FAMILY-REVIEWER-INSTRUCTIONS, GRAPH/TIMING addenda, FIRST-PASS-VALIDATION and BUILDER-INTERFACE; current materializer1–48 and source-extraction/eligibility helper1–105. Read both complete local verification reports **as their authors' checks**, not personal primary reading:

- `primary-verification.md`1–145: SHA256 `ba0c744e11707a0d24dd95a6e1a1c7d8e220df589a27f324f7f55c1190cfb444`.
- `primary-graph-verification.md`1–41: SHA256 `005077ae8bd741eeda9dd85a2a5a63da837fb7659c7e0384d74597812f318a2b`.

Actual files were glob-discovered before use. Read complete relevant notes C01,C02c,C02d,C03a,C03b,C03d,C03e,C04c,C04d,C04e; targeted notes C02a60–89,C03f58–89,C04b43–86. C04e was already materialized when discovered; no unfinished C04e/f decision was awaited or presumed accepted. C04f is not needed for the requested source relationships.

**Targeted full original object/context inspection, NOT complete graph rereading:**

| Original path under `pathways/` | Actual read ranges | Complete relevant objects relied upon |
|---|---|---|
| graphs2/hbt1.json |1–65;460–524;518–642;2038–2187|compound; actual class/AMPA/AK nodes; full e1/e2,p17 and neighboring trial-AE context. Partial e3 is not used as affinity proof.|
| graphs2/idra.json |1–220;410–629|compound/active enantiomer/AMPA identity; full e1/e2/e3 and e3 revisions|
| graphs2/pram.json |1–220;600–759|salt/free-base/CHT/MR/AMPA identities; full e3/e4 and revision|
| graphs2/noop.json |1–150;985–1204|intact/cPG/alpha7/NMDA/AMPA identities; full e2–e6|
| graphs2/a2a.json |1–140;1193–1290|class/exemplar/A2A context; full e5 and revision|
| graphs2/kw6356.json |1–120;535–654|compound/A2A/D2 context; full e3/e4/e5|
| graphs2/istra.json |1–130;1040–1129|compound/A2A context; full e4 and revision|
| graphs2/para.json |1–135;1290–1349|compound/metabolite/A2A context; full e5|
| graphs2/dicaf.json |1–165;1504–1558|formulation/caffeine/malate/metabolite/A2A context; full e7|
| graphs2/thn102.json |1–140|actual mixture/components/DAT/NET/Cx30 identity, not exhaustive off-target search|
| graphs2/esmir.json |1–110|compound/esmirtazapine identity|
| graphs2/seph1.json |1–100;383–412;2990–3169;3580–3637|compound/Sephin1/guanabenz identities; full p19–p21,p34|
| graphs2/dhed.json |1–130;765–979|DHED/E2 identities; full e4/e5 and revisions|
| graphs2/fphenibut.json |1–120;850–1024|compound/class/phenibut/baclofen/free-base identities; full salt/defluorination/GABA-B/alpha2delta objects|
| graphs2/ariacf3.json |1–110|compound/CF3/Ariadne/class/placeholder identity|
| graphs2/phenyl.json |1–95|racemate/R/S identities and target context|
| graphs2/isrba17.json |1–105;606–668;835–889|compound/A17/ISRIB/class/placeholder; full e1/e2/e6|
| graphs2/klow.json |1–110|compound including candidate-identity revision; KLOW/KP1/placeholder|
| graphs2/cclz.json |1–110|compound/class/pemoline/cyclazodone/placeholder identity|
| graphs2/cycl.json |1–110|compound/class/structural parent/placeholder identity|
| graphs2/cgl.json |1–110|compound/intact-active c0/D2 with full revision|
| graphs2/semax.json |1–100|compound/native/hypothesized-parent versus actual metabolites/site identity|
| graphs2/cordy.json |1610–1704;3835–3924|full e8 including revisions,p14; distinct acute/chronic action contexts|

Partial adjacent unrelated objects are context only, not additional complete-object claims. No graph briefs or bare node overlap were used as an applicability oracle.

**Raw actual source objects:** a2a1–30,118–167 (inv/0,acute/0); kw6356 1–42,115–143 (inv/0,acute/0); istra83–107,146–172 (inv/4,acute/1); para1–23,126–157 (inv/0,acute/0); dicaf1–25,238–266 (inv/0,acute/0); cordy1–130,166–215 (complete mech/1 plus local gaps); nrh1–148 (inv/0,acute/0); seph1 342–398 (human/0–3); phenyl29–81 (inv/2–4); noop26–54 (complete inv/1).

**Materialized output inspection:** read actual C01-records26–59,2440–2476,3160–3196; C03f-records1730–1764; C04c-records5310–5384; C04d-records4560–4602,5070–5106; C04e-records3270–3369. Also parsed targeted identity/provenance/state/anchor/source-hash/index metadata in existing C01,C02a,C02c,C03b,C03d,C03e,C03f,C04b,C04c,C04d,C04e records. That enumeration is **not complete prose rereading** of those clones. Full family coverage belongs to family authors, not S01.

## A. Org26576: a relevant foreign caution, not local IDRA risk

Full actual `hbt1/graphs2/edges/p17`:

- Object SHA256 **`7c0b9b3a849c06bd925151c603c9d8b2819d6fa0684571586627134ae6ef2c04`**.
- Exact quote: **“dose-escalation RCT, single discontinuation for akathisia (Org 26576)”**.
- Actual highest-dose condition: oral **Org26576 600mg BID**. Original E2/human/inferred:false, citation id:null/title2012; no invented local raw index or replacement citation.
- Related full AK node says one subject discontinued for AK. Node/edge are **one** event, not independent sources of clinical replication.
- Parent report author checked identity/complete available abstract (PMID22954616, DOI10.1177/0269881112458728). **Abstract does not enumerate AK/discontinuation; full granular AE table unavailable.** Event remains **BANKED-GRAPH-REPORTED / primary-event-unverified**. S01 did not read a primary paper.

Actual class boundary matters. Original HBT class is defined by **potentiation of glutamate-evoked AMPA-R currents**. Full IDRA e3 reports native/recombinant patch-clamp PAM action, slowed desensitization/deactivation and prolonged current, including complete conditions/citations/revisions. That establishes genuine functional modality, not merely shared GRIA2 or BDNF nodes. **Recommend an explicit UNSCORED foreign-source caution for IDRA**, with precise hbt1/p17 path/hash/tested subject and primary-event ceiling. No observed IDRA AE, local source index, copied class unit or risk magnitude.

By contrast:

- **Pram e4** is explicitly E6/inferred, empty citations, with no demonstrated pramiracetam AMPA modulation. HACU function/MR dependency do not establish that modality. No established-class warning propagation; at most an explicitly hypothetical target footnote.
- **Noopept e5** is repeated-dose EEG/GDEE involvement, not direct intact-compound allosteric PAM pharmacology. Full e6 describes **cPG metabolite** AMPA-current enhancement. Full e2 really supports Noopept→cPG, but metabolite current enhancement does not establish intact Noopept membership in the same narrow administered-ligand class. No automatic Org26576 class-event propagation. Any indirect/metabolite hypothesis must remain explicit and unscored.

The current C03f retained HBT class claim is not direct HBT evidence. Its source-supported factual timing is **unspecified**: dose-escalation trial label does not establish AK onset, and stopping for an AE is not withdrawal emergence. In **human/direct default it is excluded**; **human/all, unspecified** can retain the conspicuously named Org26576 banked class precedent. S01's warning adds **no second unit** and does not remove that separately adjudicated claim.

## B. Uniform external A2A mechanism caveat, with actual tested ligands

The warning source is **the separately hash-bound verification report**, not a fabricated banked source index or new corpus claim. Report author read Bonaventura2015 full primary text (PMID26100888/PMC4500251/DOI10.1073/pnas.1507704112); S01 read that report only.

Actually tested central antagonists: **caffeine, SCH58261, KW6002/istradefylline**. KW6356, paraxanthine, dicaffeine-malate preparation and THN102 were not tested. CGS21680, quinpirole/NPA and raclopride conditions must not be omitted. Exact report-carried primary quote: **“these allosteric modulations disappear on agonist and antagonist coadministration.”**

Binding, ERK, slice electrophysiology and rat locomotion show **conditional** cross-receptor modulation depending on concentration, agonist/adenosine tone, receptor organization and endpoint. Binding buffer contained adenosine deaminase. Mixed agonist/antagonist effects can cancel. Not generic **adenosine PAM**, not universal D2 antagonist action, not clinical AK, not measured universal brain occupancy thresholds, and **not greater KW6356 susceptibility** from affinity/inverse agonism/slow dissociation. The separate Ferré article is a review, not another primary replication.

Full actual ligand/action objects support relevant caveats for:

- **a2a:** actual antagonist class/exemplar; conditional rather than one-way disinhibition narrative.
- **istra:** actual tested KW6002 ligand in external mechanism experiments, **not clinical AK** evidence.
- **kw6356:** established A2A antagonist/inverse agonist but **untested** in this paper; comparative susceptibility remains unknown.
- **para:** actual full CHO-hA2A antagonist functional context, but untested in paper and additional mechanisms/exposure differ.
- **dicaf:** caffeine **component** actually tested; preparation not tested, no direct mixture result.

**Do not attach this as an A2A-antagonist-class warning to THN102** solely because of downstream D2/arousal overlap. Its actual identity is DAT/NET modafinil plus astroglial-connexin flecainide. Nor does cordy hippocampal expression-down convert it to an antagonist class member: full e8 acute agonist-like and p14 chronic expression contexts differ.

All caveats are **UNSCORED mechanism/assay context**, external to banked outcome counts.

## C. One actual SCH412348 model: normalize factual identity/time, not eligibility

Canonical identity is **PMID:24211858 / SCH 412348 / Cebus apella / aripiprazole-MP10 induced objective AK-like benefit / animal / acute**. Report author's primary check is **abstract only**; full2014 paper/methods remain unavailable. No human subjective AK or current-compound result.

C01 has ten representations across five rows, all already actual SCH/class/animal/benefit and one actual study, not five independent experiments. Existing independent raw anchors:

- `a2a/acute/0#0`: actual `context.latency = acute post-dose`; SHA256 **`79d3ebf256be6db9f375ccb8d612e077764fc420dad8da498b8171902d5cddfb`**; original CI0 names24211858; inv/0 identifies ligand. **No timing link on this anchor.**
- kw6356 acute/0 says **“reversed acutely”**; inventory local link is justified.
- istra acute/1 explicitly supplies acute model/latency; inv/4 local link is justified.
- para and dicaf each use direct `corpus/a2a/acute/0` for their two endpoint representations. Their own absence statements/model-induction wording are not the proof of time.

**Concrete recommended global corrections:**

1. `cordy/mech/1#0` already has SCH412348/PMID24211858/opposite/animal/benefit/acute, but current timingBasis merely cites induced-model wording and has **no anchor**. Add **`timingSourceKeys:["corpus/a2a/acute/0"]`** and replace that rationale with the explicit same-study post-dose provenance. Source SHA **`287eeb17c9d89ef1384531a79b3d5397e8548e648d76a37d80e1e08809861946`**.
2. `nrh/acute/0#0` and `nrh/inv/0#0` already contain actual target-only primate AK-like benefit and the identical2014 title. Normalize actual study to **PMID:24211858**, tested subject to **SCH 412348** with conspicuous mapped-identity qualification; then use **acute** with the same **direct independent one-hop a2a anchor**. Original hashes **`e2974a55af583d359a663db1a351b6c41630c07988d470cead4d1d905ef10b84`**, **`7b36a22a8b7db0d8179f1a288ba1bb2cfad19d8229af4c1fde804c8d70d9723c`**. Do not pretend the name was local wording. Keep target/unscored, original null IDs/CI0 and CI1 respectively, E6/inferred metadata, exact own endpoints and no human NRH exposure.

**Cordy citation conflict:** original CI0 is24525240 despite same actual title/model canonical24211858. Preserve it; canonical mapping is not citation rewriting. Raw paragraph bundles SCH/preladenant/istra; parent's abstract supports SCH specifically. Additional ligand intervention mapping remains **UNVERIFIED**, not disproved by inaccessible full text. Its separate haloperidol-EPS clause is not this AK endpoint.

All receiving claims retain their **own** endpoint/quote/citations. No link through para/cordy/another linked claim; no overlapcluster-based borrowing, current-agent benefit, class conversion or numeric support transfer. NRH and cordy remain unscored even with accurate factual timing.

## D. Parent/component convention: real differences versus inconsistent rules

### Legitimate source-grounded differences

| Relationship | Actual meaning and boundary |
|---|---|
| esmirtazapine / racemic mirtazapine | Verified stereochemical constituent relationship. Whole racemate contains S-(+), but whole-racemate outcome does not isolate enantiomer effects. Component/parent lane is reasonable with explicit tested subject; never direct esmirtazapine.|
| DHED / E2 | Full e5 has demonstrated NADPH-dependent **reductive** conversion with stable-isotope/LC-MS/MS conditions. E2 is actual active species; exact converting isoform unknown. Conjugated/ethinyl estrogen formulations are distinct class precedents, not DHED metabolite exposures.|
| F-phenibut / phenibut | Phenibut is a verified **unsubstituted structural scaffold**, not known administered ingredient/metabolite. F-phenibut has demonstrated functional GABA-B agonism, unlike its untested alpha2delta action. Actual functional class can be justified independently of structural-parent convention; no mediator equivalence.|
| phenyl / piracetam | Defined phenylated chemical antecedent, **not** racemate constituent or demonstrated metabolite. R/S phenyl enantiomers really are racemate components and must not be demoted with piracetam lineage.|
| pram / clinical parent/free-base/sulfate | Actual same-active-moiety/formulation relation differs from **piracetam** structural antecedence. Do not confuse these two senses of parent.|
| Noopept / piracetam versus cPG | Piracetam is a topological/structural antecedent, not a demonstrated metabolic parent or established common narrow modality. **cPG**, not piracetam, is the actual Noopept metabolite. This is a legitimate difference from true metabolic/constituent evidence.|
| Sephin1 / guanabenz | Verified **design/structural precursor**, not administered ingredient/metabolite. Sephin1 lacks guanabenz alpha2 function; shared GADD34 assignment contested. Full p34 preserves guanabenz VWM benefit versus Sephin1 failure; not interchangeable clinical exposure.|
| Ariadne-CF3 / Ariadne | Ariadne is documented, but exact vendor CF3 identity/structure/potency is unverified. Its presumed structural relation cannot establish an actual tested CF3 exposure/class.|
| A17 / ISRIB | Exact identity, stereochemistry, engagement and even activator versus I-state-stabilizing direction unverified. Existing background treatment is justified.|
| KLOW / full Klotho/KP1/alphaKL-F | Product sequence/identity unknown, with competing candidate constructs. Known protein/fragments are not known product constituents or metabolites. Existing background treatment is justified.|

CGL is active intact and molecular engagement is incompletely established; MIF/PLG is scaffold precedent, not activating metabolism. Semax's ACTH-derived sequence and absent corticotropic/MSH activity differ from its actual HFPGP/PGP metabolites. Cclz/cycl have uncertain current identity/function, not a proven narrow human stimulant class. These are substantive qualifiers, not just different headings.

### The real unresolved policy inconsistency

The broad CONTRACT expressly allows **named component/parent**. C02c explicitly uses a **structural-parent convention**, C03b uses it for piracetam→phenyl, and materialized C04e uses it for guanabenz→Sephin1. C02d/C03a instead reject structural-only parentage as background; pram's piracetam is background; Noopept topological lineage is background.

This is not automatically a scientific error for every pair: verified constituent/metabolic identity, chemical versus topological lineage, unknown product identity and actual functional modality differ. But **“no administered component/metabolite” cannot alone reject one equally established named chemical parent while accepting another solely because it is called parent**. Similarly, alpha2 loss defeats a Sephin1 **alpha2 class** claim; it does not logically erase structural parentage if that is the convention being used. The decision rule needs explicit reconciliation.

**Recommend parent adopt an exposure-grounded numeric rule:** actual constituent/racemate or demonstrated active moiety/metabolite supports the component lane; structural-only antecedents stay visible background unless independent established functional modality supports class; unverified/topological/remote identities do not establish component/class. Document this as a deliberate refinement of a **broad** contract, not an assertion that C04e violates an already unambiguous rule. Alternatively, retain broad structural-parent convention consistently with conspicuous subtype/no-current-exposure qualifiers and justify real exceptions. **Do not force equal counts.**

**Concrete numeric priority:** `seph1/human/0#0`, currently component/human/AK/tolerability_null/unspecified, is a banked guanabenz n33 reporting-negative—not Sephin1 safety. Under the recommended narrower rule, recategorize **background**, but preserve actual guanabenz null, original citation/null ID, unstructured ascertainment/primary-event limits and actual coexisting AEs. Apply the same category to companion guanabenz non-AK claims, not selectively only to the numerically eligible AK claim. Under a deliberately retained broad rule, the qualified component label is contract-defensible, but all-view support must explicitly mean **structural-parent precedent**, not exposure or tolerability of Sephin1.

Do not turn parent-boundary concerns into kind changes merely to obtain zero. Guanabenz AK reporting-null ascertainment is a **separate** banked-summary judgment; S01 did not independently check a primary event table. Actual clonidine benefits remain background because Sephin1 lacks the relevant alpha2 modality, and they remain observed benefits rather than erased mechanisms.

Phenyl/pram/Noopept structural precedents and F-phenibut parents should follow the chosen rule with actual chemistry and pharmacology qualifiers. The phenyl piracetam **tried-for-AK** paragraph remains **unassessed**: no supplied response/duration, and no foreign pira graph outcome can fill it. Ariadne's actual parent outcomes remain visible without pretending exact CF3 identity is verified. A17/KLOW cannot be upgraded by name resemblance.

## Checks and parent handoff

`S01-review.json` has **2 warning recommendations,4 timing recommendation groups,15 provenance recommendations**, explicit policy findings and limits. It is not a guarded family patchset and was not applied anywhere.

Foreground, read-only source check passed: **34 original-object/report hash-and-quote/anchor checks**, actual `JSON.stringify(originalObject)` SHA256, exact contiguous source text (recursive graph string leaves), report-byte hashes, JSON parse. No source quote/hash was copied on assumption. This check verifies recommendation traceability only, **not full119/final scientific validation**. The notes/schema do not claim primary-paper access or a second complete corpus review.

Parent was notified during review about (1) materialized Sephin1's numerical structural-parent boundary and (2) exact cordy/NRH same-model one-hop corrections. Parent must adjudicate/merge and the assembled119 adversarial pass still follows. Any final accepted-record hash must reflect actual parent decisions; no family successful clone should be silently overwritten.

Counts remain support/coverage, **not incidence, probability, magnitude, certainty, independent-study totals, clinical superiority or safety**. Zero means unknown/no eligible evidence in the selected view.
