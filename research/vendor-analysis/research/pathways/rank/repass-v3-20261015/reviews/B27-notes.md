# B27 independent first-pass review and explicit timing reconciliation

Route: `openrouter/~openai/gpt-latest`. This is one independent first pass, not dual review or primary-literature verification.

## Saved artifacts

- `reviews/B27.json`: complete immutable first materialization, supplied `tools/materialize-rank-v3-review.mjs` succeeded. 3 records, 79 explicit item decisions, 125 claims. This artifact is **not silently rewritten** after the timing issue below was discovered.
- `drafts/B27.json`: complete manual draft, subsequently corrected to unspecified timing for the three repeated conjugated-estrogen/TCA AK representations. All 125 claims in this corrected draft pass current strict `validateRecord` / `validateClaim`, including exact quotes, citation indices, enums, phenotype/domain/kind/state combinations and semantic timing guard (forced also for non-scoring observed endpoints). Immutable pre-review hashes were attached in memory solely for validation; no corrected review was written over the first pass.
- `reviews/B27-notes.md`: this explicit reconciliation ledger.

**Acceptance instruction:** do not accept the first materialized B27 review unchanged as semantically timing-valid. Preserve it for provenance, and apply the three documented timing corrections during parent reconciliation, or materialize the corrected draft to a separate versioned review using the parent's versioned-output procedure. No source hashes need refreshing; source inputs are unchanged.

## Complete reading coverage

Read the whole `CONTRACT.md` (133 lines) and `REVIEWER-INSTRUCTIONS.md` (29 lines), then every line of:

| Record | Reading lines | Items | Claims | Complete graph versions | Dictionary entries |
|---|---:|---:|---:|---:|---:|
| dhed | 1–1120 | 36 | 57 | 2 | C1–C64 (64) |
| erbeta | 1–1365 | 30 | 51 | 2 | C1–C97 (97) |
| sr9009 | 1–1082 | 13 | 17 | 2 | C1–C61 (61) |
| **Total** | **3567** | **79** | **125** | **6** | **222** |

Reading used contiguous read-tool chunks of 200 lines and the final remainder for each record, with no capped/skipped intervals. Complete raw non-item fields/open questions/summaries, all raw state findings/mechanisms/biomarkers/human reports/inventories, both full lossless graph reconstructions including every `$graph1` reference and `$rawRecord` reference, overflow, revisions, pass2 notes/verdicts/search negatives/reconciliations, historical selections and complete citation dictionaries were covered. No original primary papers or uncompressed duplicate packets were independently fetched; this is full banked lossless-input review, not external clinical verification.

No assigned record or keyed source item was omitted. Every one of the 79 items has its own source-specific manual reason and explicit claims array. No regex/blanket auto-classification was used.

## Mandatory correction: onset is not established by 'drug-induced'

Initial first-pass `reviews/B27.json` used acute for the same three-case 1984 conjugated-estrogen/TCA series in three source representations. This is the only strict semantic validation failure. The record identifies AK and drug-induced context but gives no initiation interval, short latency, or actual duration. Therefore **unspecified** is the conservative supported timing.

| Record/item/claim (zero-based) | Preserved first-pass state | Corrected draft state | Stable study |
|---|---|---|---|
| `dhed/acute/4#0` | `["acute"]` | `["unspecified"]` | Tricyclic-Induced Akathisia in Patients Taking Conjugated Estrogens 1984 (three cases) |
| `dhed/human/4#0` | `["acute"]` | `["unspecified"]` | Same study |
| `dhed/inv/2#1` | `["acute"]` | `["unspecified"]` | Same study |

Corrected draft also updates those timing rationales, the `acute/4` item reason, and the corresponding record caution. No direction, phenotype, tested-subject name, relation, domain, study identity or citation index changed. They remain **human AK / harm / class**, named **conjugated estrogens with tricyclic antidepressants**, never direct DHED outcomes. They represent **one study/claim cluster**, not three independent studies. No tardive, withdrawal-emergent or >3-month persistent AK is documented.

Validation history:

1. Supplied helper succeeded: exact 3-record/79-item coverage; immutable raw and both-graph hashes; exact whitespace-normalized quote matches; graph reviews attached.
2. Preserved review: schema/enums/quotes/citations/state-kind checks passed for all 125 claims with semantic guard disabled.
3. Strict semantic check of preserved review failed **only** the three acute timing assignments above, no other failures.
4. Corrected complete draft validated with current strict module and `forceObservedEndpoint:true`: dhed 36 items/57 claims; erbeta 30/51; sr9009 13/17; all passed, no file output from validator.

## Major findings, omissions and historical misclassifications

### DHED

- DHED is an inert, brain-selective bioprecursor of **nonselective E2**. It is not itself an ERβ-selective agonist. E2 parent/metabolite pharmacology is component evidence, and ethinyl/conjugated estrogens/SERMs are named broader-estrogen precedents, not prodrug exposure.
- Sole specific human AK signal is the estrogen/TCA three-case series above, unknown onset. No direct DHED AK benefit, harm or assessed tolerability result.
- Historical anti-AK selections were biperiden/ESRS or menstrual-cycle EPS proxies, MPTP neuroprotection, animal stereotypy/binding/supersensitivity, VCM or TD. Chorea is not AK. All actual phenotypes remain visible with states `[]`.
- Retain marginal Glazer AIMS improvement **and** nonconfirmatory Cochrane efficacy-null; biperiden sparing **and** NS ESRS; Koller minority chorea benefit **and** dystonia failure; PD levodopa-threshold benefit **and** unchanged dyskinesia; HVA association **and** no estradiol-severity correlation.
- Retain estrogen concurrent-haloperidol synergistic supersensitivity against withdrawal-window attenuation, and intact-rat higher VCM against a simple protective-estrogen narrative. Inv/3 'estradiol-withdrawal' and progesterone citation allocation remain unresolved rather than silently corrected.

### Selective ERβ mechanism class

- Named ADIOL/cianidanol/DPN experiments are **class**, not directly tested generic mechanism class. ADIOL/Δ5-diol is chemically distinct from DHT metabolite 3β-diol.
- Broader nonselective E2, conjugated estrogen and **raloxifene are not selective-ERβ members**; retained as background, not inheritable selective-class clinical outcomes.
- Raloxifene BARS NS is an explicitly assessed comparative endpoint but onset/duration unspecified, no evidence of zero events, equivalence, diagnosed-AK treatment efficacy, selective ERβ efficacy, or safety. BARS is kept separate from AIMS and SAS; inventory four-state labels unsupported.
- Catalepsy improvement in rotenone models is not AK. DPN/Δ5-diol failed MPTP striatal-DA protection while PPT/E2 protected; cianidanol/ADIOL rotenone benefits and nonselective E2 neuroleptic-catalepsy potentiation all retained.
- ERβ knockout / Akt-GSK3β signaling is opposite perturbation; no selective-ligand dyskinesia or AK outcome inferred. ESR1 is ERα, not ESR2.

### SR9009

- No eligible observed named-agent human AK or explicitly identified animal AK-like result. TH-repression-to-AK is hypothesis, not harm. REV-ERBα deletion/SR8278 antagonism is the opposite pole, not SR9009 exposure.
- EEG wake induction/telemetry locomotion and nocturnal wheel suppression are arousal/circadian outcomes, not AK or assessed absence of AK.
- SR9009 neurotoxin-PD motor/neuron benefits retained as parkinsonism, not AK. SR9011 SOX2/neurogenesis and STL1267 off-target screens do not transfer as direct SR9009 findings.
- Graph2 `edges/p38` / `nodes/pn_scinjury`, PMID:41232745, contains an important graph-only non-AK qualifying negative: reduced acute spinal injury pathology but no functional recovery or chronic white-matter sparing at six weeks. Documented in graph review, no fabricated raw item.
- Double-KO cell effects prevent exclusive REV-ERB attribution. Human-report absence/doping distribution are gaps, not tolerability nulls. Structural toxicity alerts and adjacent SARM reports are not observed SR9009 events.

## Repeated studies and unresolved allocation

- DHED AK case series repeated at `acute/4`, `human/4`, `inv/2`: one cluster.
- Kulkarni 2015 n=183 and Weiser 2019 n=200 are two distinct cohorts repeated in DHED `acute/1`/`human/1`; the whole citation bundle is not one new study per representation.
- Glazer 1985 (n=10 versus 10–12 in source variants) and overlapping Cochrane 2018 recur in both estrogen-family records; no independent synthesis/trial count inflation.
- Raloxifene 2016 RCT repeats ERβ `bio/3`, `human/1`, `inv/6`; BARS/AIMS/SAS are distinct endpoints of one cohort.
- ADIOL 2018 and cianidanol 2023 are distinct experiments; cianidanol repeats multiple raw representations. DPN D2 study PMID:16309717 and ERβ knockout PMID:23357113 repeat mechanism/biomarker/inventory/graph representations.
- Estrogen 1980–1982 supersensitivity studies overlap across records and rat/monkey citation bundles; exact experiment allocation incomplete, flagged not advertised as independent counts. Monkey 1986 study is not automatically the same as rat work.
- Koller 1982, ESR1 genotype 2003 and menstrual-cycle cohort 2000 are cross-record overlaps.
- SR9009 C14/C61 same-year PD titles may overlap; conservative no extra independent study. PMID:39254874 is a distinct cited astrocyte dataset but model/endpoint allocation not fully resolved. C30/PMID:39084577 uses SR9011. PMID:31127047 cell study has repeated citation variants; PMID:42349828 iron/genetic review covers different endpoints, not drug studies.

## Note-array counts in complete saved review

| Record | Omission/misclassification notes | Duplicate/overlap notes | Cautions | Disagreement notes |
|---|---:|---:|---:|---:|
| dhed | 5 | 7 | 6 | 3 |
| erbeta | 6 | 6 | 6 | 4 |
| sr9009 | 5 | 5 | 6 | 3 |
| **Total** | **16** | **18** | **18** | **10** |

These are note-entry counts, not counts of independent experiments or actual missing decisions. The explicit three-representation timing correction above is an additional post-materialization disagreement/resolution.

## Scope restrictions observed

Only new B27 draft/review/notes were written. No original records, graphs, ratings-v2, snapshot, UI, build, OpenEvidence, external literature, builder or implementation changes. No subagents or background jobs started. No claim of browser/clinical/primary verification or dual independent review.
