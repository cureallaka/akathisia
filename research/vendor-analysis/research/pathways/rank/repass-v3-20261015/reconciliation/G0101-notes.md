# G0101 independent final GLOBAL audit — recommendations, not acceptance

**Status:** `global-reviewed-not-final`. Only `reconciliation/G0101-review.json` and this notes file were written. No children, agents or jobs were started; no network, OE, new literature, implementation, source/original/family edits, UI, materializer, build or final ledger/acceptance run occurred.

## Exact coverage and access

- **96/96 assigned source keys, exactly one decision each:** **92 keep, 4 correct**. This is **94 raw source items + 2 graph source objects**, representing **29 records**.
- Read **all 202 complete claim objects**, all original source objects and every complete family decision reason in this packet, including mixed and ineligible co-claims. The draft has **82 eligible claim representations**. These are neither deduplicated support units nor independent studies.
- **Every actual content line** of `global-input/G0101.md` was read: **1–200**, then contiguous **250-line chunks 201–450, 451–700, …, 7201–7450**, then **7451–7616**, ending at **END OF COMPLETE GLOBAL AUDIT PACKET**. No capped gaps, quote-only reading or unreturned tail was treated as reviewed.
- Tool reports **7616 actual content lines**; supplied index metadata **7617 includes terminal newline**. File length is **330891 bytes**. Foreground file hash exactly matches **`a3530d7190f0a5badbda661ecf2a62cf59b5e1383874426f2b4fc237004c6381`**.
- Read exact `global-input/INDEX.json` G0101 entry, lines11–50. Foreground hash confirms governing `reconciliation/assembled-draft.json` **`d8e1c000774b62468f5b4dc25ccf6f7f63b4d99e327d41072948debb38f01b2c`**.
- Completely read `GLOBAL-REVIEWER-INSTRUCTIONS.md`, `CONTRACT.md`, `GRAPH-ADDENDUM.md`, `TIMING-ADDENDUM.md`, **`PROVENANCE-ADDENDUM.md`** and `FIRST-PASS-VALIDATION.md`.
- Read complete `S01-notes.md`1–148, `primary-verification.md`1–145 and `primary-graph-verification.md`1–41. The latter reports are **their authors' access/verification**, not my personal primary-paper reading. Foreground hashes confirm report SHA256s `ba0c744e11707a0d24dd95a6e1a1c7d8e220df589a27f324f7f55c1190cfb444` and `005077ae8bd741eeda9dd85a2a5a63da837fb7659c7e0384d74597812f318a2b`.

### Additional actual source/context reading

This was targeted original-object inspection, **not a claim to reread entire graph files or another full packet**. Complete objects relied upon, including their conditions/citations/revisions, were actually returned:

| File under `pathways/` | Actual ranges | Full relevant objects used |
|---|---|---|
| `graphs2/a23pam.json` |1–110;890–1089|compound, selective-class/exemplar nodes, full e5–e8 efficacy-selectivity|
| `graphs2/bifem.json` |1–100;690–789|compound/MAO identities; full e2/e3 measured reversible MAO-A/B inhibition|
| `graphs2/derm.json` |1–130;950–1074|compound/primary MOR identity; full e4/e5|
| `graphs2/dhed.json` |1–135;765–984|compound/E2 identity; full e4/e5 conversion and revisions|
| `graphs2/fphenibut.json` |1–125;850–1029|compound/class/phenibut/baclofen/active-free-base identity; full salt-dissociation/defluorination/e_gabab/e_a2d including revision|
| `graphs2/ariacf3.json` |1–120;1838–2037|compound/CF3/Ariadne/class/placeholder; full e33–e37, especially parent observation versus CF3 untested analogy|
| `graphs2/hbt1.json` |1–80;460–654|compound/functional AMPA-PAM class; full AK node/e1/e2; full p17 itself in assigned packet|
| `graphs2/cordy.json` |1610–1709;3835–3929|full e8 including revisions and p14/p15; acute agonist-like versus chronic hippocampal expression conditions|
| `graphs2/dicaf.json` |1–170;1504–1563|formulation/caffeine/malate/A2A identity; full e7 antagonist object|
| `graphs2/idra.json` |1–100;410–634|compound/racemate/active-enantiomer/AMPA identity; full e1–e4 and e3 revisions|

Adjacent **partial unrelated objects are not asserted complete or used as new observations**. Human-recombinant and postmortem/sperm/tissue preparations are **assays, not exposed clinical patients**.

Additional assembled reading: **complete ariacf3 record9682–10214**, including record-wide/family reasons; targeted fphenibut complete arrays38216–38491,38990–39059,39300–39374 and complete record/family reasoning39377–39460; bifem family13130–13158; HBT family44637–44662. `record-consistency.json`1–150 was only a targeted opening, not the full10177-line file. Foreign raw complete objects read only for recommendations: ariacf3 inv/1,mech/3,human/0; fphenibut acute/1,withdrawal/0, with exact ranges recorded in JSON.

## Assigned guarded changes

### 1. Cordycepin: factual same-study timing, not class or compound transfer

`cordy/mech/1#0` already correctly retains **SCH412348**, **animal AK-like benefit**, **opposite**, **acute**, canonical **PMID24211858**. The incomplete part is its timing provenance: “induced” model wording alone is not acute latency, a distinction already applied to the same experiment under dicaffeine.

Two field patches:

1. Add **`timingSourceKeys:["corpus/a2a/acute/0"]`**, guarded `expectedAbsent:true`.
2. Replace the exact existing `timingBasis` with explicit same-study, independent **acute post-dose** provenance.

The anchor is `a2a/acute/0#0`, source SHA **`79d3ebf256be6db9f375ccb8d612e077764fc420dad8da498b8171902d5cddfb`**. Its own raw context supplies timing and it has no timing link. This is **one hop**, same actual study/subject/domain/phenotype/kind; no cluster-derived time, no chained reference and no imported outcome.

**Unchanged:** cordy source SHA `287eeb17c9d89ef1384531a79b3d5397e8548e648d76a37d80e1e08809861946`, original citation0 **PMID24525240**, explicit identifier conflict, opposite provenance and **zero current-row numerical eligibility**. The broad raw list does not establish that preladenant and istradefylline were tested on this exact AK-like endpoint. Full e8 and p14 do not turn hippocampal expression-down into functional striatal antagonist membership.

### 2. Gabapentin reinstatement: missing reversal direction, still background/unscored

Three assigned fphenibut sources explicitly report actual diagnosed withdrawal AK **reversing/resolving within8h of gabapentin reinstatement**:

- `withdrawal/2`: source SHA `33953ba28062cfd97298e68dbc976090b5d88f960369aef0515ddfb5b752e2ca`.
- `human/5`: source SHA `eb137535c76281bd5c39e0260e95d73635031d854d232c0ccd51b355d4523758`.
- `inv/5`: source SHA `da1626f1c182c9fbc37e829b7682231323eb5221a36b6385843b565e5e823e20`.

Existing arrays preserve that reversal only in harm quotes/context. The same type of explicit reinstatement reversal is separately represented as benefit in the dermorphin/morphine withdrawal case. For consistent atomic direction retention, propose **three guarded complete-array replacements**, each **appending one own-source `gabapentin reinstatement` / human / AK / benefit / withdrawal / background claim**.

- Every **existing seven claims stays exactly unchanged**, including pregabalin treatment harm, other non-AK motor outcomes, citation selection and timing links.
- All new claims use the **same2011single76-year-old/3600mg/daycase** identity. This is **one repeated reversal observation**, not three treatment studies or an independent cohort.
- Reinstatement association is not controlled efficacy, a causal rate, F-phenibut exposure or F-phenibut benefit. Current **α2δ engagement remains untested**, and gabapentin is not a GABA-B agonist.
- The new observations remain **BACKGROUND/UNSCORED**. No benefit was imported into `mech/3`, because its own complete source does not state reinstatement resolution.

**Proposal totals:**202→**205 claim representations**; eligible representations remain **82**. No numerical incidence/risk/safety inference and no derived count rebuild was performed.

## Provenance judgments and cross-packet recommendations

The **exposure-grounded component refinement is deliberately adopted after S01**. The broad old contract did allow named parents; these recommendations **do not pretend it had unambiguously forbidden all structural parents**. Original/family artifacts remain immutable.

### CF3: a named structural antecedent is not an actual constituent

Full compound/CF3/Ariadne/placeholder objects and e33/e37 confirm: Ariadne has actual banked human/animal observations, while exact vendor CF3 identity/low-Gq action is unverified and e37 is untested analogy. Foreign assembled claims still use `component` in:

- `ariacf3/mech/3#1`;
- `ariacf3/human/0#0–1`;
- `ariacf3/inv/1#1–2`.

Recommend **background**, preserving actual Ariadne benefit and historical reporting gaps, and transparently superseding stale structural-parent cautions in the derived global version. Do not erase real parent observations, treat unknown AE completeness as a negative, or change original grades/citations. Exact foreign keys/hashes/quotes/subjects/domains are in **CP1**; no foreign patches were applied.

### F-phenibut: independent functional class differs from α2δ scaffold speculation

Full `e_gabab` reports measured Purkinje-cell functional GABA-B agonism; full `e_a2d` explicitly remains inferred/untested for F-phenibut. This supports the assigned **intrathecal baclofen class AK harm**, with route/frequency/causality/onset limits, while gabapentin/pregabalin AK remains background.

Foreign phenibut non-AK claims that use structural-only `component` should be reconciled consistently. **Qualified GABA-B class can be justified independently**, not literal parent exposure and not proof GABA-B mediated each clinical symptom. **CP2** gives two fully inspected foreign examples, exact hashes/quotes and a request for parent/source-owner enumeration of remaining companions; it is **not a blind patch across unread arrays**. Tremor/agitation/twitches remain non-AK and receive no AK support.

### Actual class retained where established, not forced to zero

- **Bifemelane:** full measured reversible preferential MAO-A inhibition/dialysis reversal supports qualified narrow class precedent from moclobemide's one explicitly tardive-AK case. Mixed actions, potency, exposure and mediator uncertainties remain. Not just a broad MAOI label and not direct bifemelane efficacy.
- **Esmirtazapine:** racemate really contains S(+); qualified component evidence differs from piracetam-style structural lineage. Racemate outcomes do not isolate enantiomer causation.
- **DHED:** demonstrated E2 conversion is actual active-species chemistry. Conjugated estrogens in TCA cases are distinct qualified estrogen-class precedents, **not DHED/E2 component exposures**. Unknown Keradiol identity appropriately keeps the same cases background there.
- **α2/α3 PAM:** full efficacy-selective/α1-sparing class does not include nonselective benzodiazepines merely because both use a BZ site.
- **HBT/IDRA:** actual AMPA-current PAM activity supports a narrow modality, not a shared GRIA2 or BDNF node. This does not prove common clinical mediation or equivalent liability.

### Report identity is not patient independence

**CP3:** normalize derived aliases for the actual2020VigiBase antidepressant movement-disorder report across its multiple title labels. Keep agent-specific harm/null differences and distinct row clusters; no report-wide timing transfer or broad-antidepressant class propagation. The separately asserted USclaims study is still unresolved, not a new invented bibliography.

**CP4:** the1989tardive-AK report appears as **26patients** in ASP4345 context and **52cases** in FGIN/Fphen context. Exact title/year permits a common bibliographic report alias, not automatic cohort equivalence. Preserve numerical wording and unresolved subgroup/follow-up linkage. Do not invent independent cohorts, silently replace52with26, or assign a subgroup's follow-up to all cases. Actual explicit years of symptoms remain background tardive/chronic-persistent timing, never current-drug persistence.

## Warnings: explicit foreign context, not copied local AEs

### Org26576 → IDRA, not universal AMPA/BDNF propagation

**W1** uses actual foreign source `hbt1/graphs2/edges/p17`, SHA **`7c0b9b3a849c06bd925151c603c9d8b2819d6fa0684571586627134ae6ef2c04`**, exact quote **“dose-escalation RCT, single discontinuation for akathisia (Org 26576)”** and oral600mgBID condition.

Recommend an **UNSCORED foreign-source class caution for IDRA**, whose full actual functional PAM objects were read. It is **not an observed IDRA AE, local IDRA index, copied numerical unit or cross-agent risk estimate**. No automatic transfer to pramiracetam/Noopept or every glutamate-related agent.

The event remains **BANKED-GRAPH-REPORTED / primary-event-unverified**. Parent author verified identity/available abstract, **not the specific AK event**; no full granular AE table, denominator, comparator events, BARS diagnosis or onset was obtained. Node/edge/pass2 refer to one event. The assigned HBT class claim is retained with that qualification, not forced positive or removed just to match a proposed count.

### A2A mechanism caveat is external assay context

**W2** references the separately hash-bound local report and actual Bonaventura2015 URL, **not a fabricated banked index**. Actual tested central antagonists were caffeine,SCH58261,KW6002/istradefylline; KW6356 and dicaffeine-malate preparation were not tested. CGS21680 and D2 probe conditions, agonist tone, concentration and receptor organization matter; mixed agonist/antagonist conditions can cancel.

Keep consistent **UNSCORED** caveats for a2a/istra/kw6356/dicaf; no generic “adenosine PAM”, universal D2 antagonist, clinical AK or greater KW6356 susceptibility claim. Human postmortem membranes are assays, not patients; rat locomotion is not an explicit AK-like model. S01's additional para applicability is clearly attributed and requires parent confirmation because that foreign row was not personally reread. No cordy antagonist-class conversion or THN102 warning from downstream D2/arousal overlap.

## Qualified retentions, unresolved sources and limits

- **ASP4345 routine-AE negatives:** full banked text expressly reports no AK/EPS in an actual exposed TEAE dataset. Retain only narrow banked reporting nulls, not BARS negatives or safety. Parent abstract confirms36active/12placebo/TEAEs, **not the AK endpoint**. No primary-specific-negative upgrade.
- **Edaravone PV negatives:** complete banked sources explicitly assert AK not detected rather than merely omitting it from supplied common-AE lists. Retain qualified reporting nulls with unknown primary PT coverage/thresholds and conservative report overlap. If primary inspection establishes only a top-N/significant-list omission, demote consistently. No event-free, protective or incidence interpretation.
- **Cannabis:** true subjective+objective withdrawal AK and2010detoxassociation remain target-only facts with unresolved primary mapping/cohort linkage. Not ART27.13 clinical observations.
- **Mirtazapine2014graph benefit:** retain retrospective design and parent-abstract qualification of subjective/distress/global improvement **but objective BARS not significant**. Broad graphE1/RCT/Cochrane/RR0.33 cannot be assigned to this2014study. Keep distinct from2006RCT and2018series; retrospective patient overlap remains unknown.
- **Mixed results:** preserve buspirone benefit and worsening; mirtazapine treatment and adverse contexts; galantamine BARSnull alongside SASharm/failedTDendpoint/rebound/dropouts; KarXT actualAKevents alongside BARS comparative null despite not-drug-related adjudication. No netting or false zero-event verdict.
- **Timing:** actual symptom onset/duration is separate from years of exposure, trial length, recovery after cessation, brief provocation and meta-overlap. Morphine/gabapentin withdrawal diagnoses are genuine syndrome emergence, not dechallenge. Unspecified remains its own state.
- Original grades, citations/null IDs, source bytes/hashes and historical access metadata are unchanged. No primary papers were personally retrieved or checked.
- **Output checks:** grep found96 packet headings and96 decision entries; ordered record/key comparison was performed against the complete packet. Source/report hashes were checked with foreground read-only cmdlets. A foreground `Test-Json` syntax-only attempt failed because the cmdlet is unavailable (`CommandNotFoundException`), not because JSON content was reported invalid. No code/materializer workaround or final acceptance validation was run. **Parent must parse and verify guarded arrays before application.** This is a disclosed validation limit, not an execution blocker or a claim of acceptance.

All numbers here describe **source/claim support coverage**. They are **not incidence, probability, risk, safety, certainty, effect magnitude, independent-study totals or clinical superiority**. **Zero means unknown/no eligible evidence in the selected view.**
