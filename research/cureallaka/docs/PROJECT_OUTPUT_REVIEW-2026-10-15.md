# Akathisia program: supervised output review, 2026-10-15

The program has substantial working research infrastructure and a method-improvement loop. It does
not yet have a validated replacement for Loonen–Stahl, a harmonized external patient-cohort layer,
or a verified intervention-access ledger by phenotype. Those are three different outputs. More
generated hypotheses, admitted statements or completed worker sessions cannot substitute for them.

This pass repaired a real delivery failure: the shared graph index and the saved Observatory had
fallen behind the source graph while the existing program-integrity check still passed. The
working-tree freshness check now fails on that condition and runs in CI. It assesses artifact
freshness, not biological validity.

**Scope of reading.** Program manifest and wing contracts; core specification, epistemics,
extraction and classifier documentation; Observatory and oracle contracts and implementation;
akasynth's manuscript framing, scoring rules, prediction registry and experiment inventory;
akagen's hypothesis-engine and oracle-consumer interfaces; akapath's grounding limitations;
akagrid's retrieval and withdrawal-data work; Mechanism Map specifications, active engine inputs,
RSI decisions and the latest fallback; swarm curriculum, movement tracking and orchestration.
Some large historical handoffs and implementation files were read in relevant sections. This was
a program-wide architecture and functionality review, not a source-by-source adjudication of
every stored biological assertion. No patient narrative text was brought into the review, and
the spent comparator was not opened. Privacy and user-hash tooling ran locally against the data.

The associated OpenEvidence conversation was read across all 17 textual question-and-answer
turns, rather than only the linked final answer. Its text remains outside the repositories;
published-source provenance is still required before any biological claim can enter the program.
Separate image attachments and the final generated document are not asserted to have been read.

**What each part contributes.**

| Part | Actual contribution | Limit relevant to the requested outputs |
|---|---|---|
| cureallaka Observatory | Filtered literature graph and reproducible local display | A display is not a causal model or an efficacy estimate |
| cureallaka corpus/atlas/oracle | User-level extraction, contextual counts and registered queries | Selected narratives, missing timing, unvalidated fields and small phenotype/intervention cells limit inference |
| Mechanism Map | Literature-only, signed, state- and place-aware assembly and deterministic path search | The registered D2-slice approach is parked; improved RSI candidate stores do not automatically become traversable evidence |
| swarm | Hypothesis generation, grounding/falsification artifacts and a curriculum derived from challenges | A new question or verdict is not an experimental observation |
| akasynth | Competing-model manuscript, sensitivity analyses, registered predictions and discriminating experiments | Its score comparisons depend on evidence budgets and scoring rules; the disclosed blind leaks remain material |
| akagen | Provenance-tracked model hypotheses, agreement/conflict maps and a corpus-results consumer | Agreement measures model consistency; the one-way firewall deliberately prevents automatic scientific promotion |
| akapath | Broad candidate-mechanism inventory | Citation existence/title matching does not establish entailment or therapeutic effect |
| akagrid | Open-literature retrieval, retrieval evaluation, cross-condition and GEO searches | Retrieval recall is not claim precision; a scoped negative GEO search is not proof that all relevant datasets are absent |
| aka / akafp | Frozen predecessors with successors in the core | Do not restart duplicate implementations |

**Anchor 1: validating or surpassing the incumbent.**

Loonen–Stahl is a specific anatomical hypothesis and is a legitimate comparator. The 2011 source
itself describes a proposed mechanism, rather than a demonstrated disease circuit
([published record](https://research.rug.nl/en/publications/the-mechanism-of-drug-induced-akathisia/)).
Its 2023 continuation should be represented through the actual publication, not reconstructed
from adjacent papers ([DOI](https://doi.org/10.1016/j.euroneuro.2023.07.005)).

The appropriate output is a source-grounded comparison of rival accounts with explicit failure
conditions, followed by one feasible discriminating protocol. The protocol must specify the
population, drug state, subjective and objective endpoints, predicted differences, controls and
the result that would defeat each account. A literature score can organize that work; it cannot
establish which account is true. Similarly, NO_CANDIDATE after a failed pipeline-recovery test
does not falsify the biology under study.

The existing post-withdrawal persistence-battery registry record is a useful concrete proposal,
but its `feasibility` field is null, and several cited prior imaging studies are in tardive
dyskinesia. Filling the phenotype/measurement crosswalk and tracer/instrument feasibility is
part of turning that proposal into the required protocol; the existence of the JSON record is
not the acceptance test.

An example of why claim-level scrutiny matters: the rat tracing study by Delfs and colleagues
identified A2/NTS as the principal source of shell noradrenergic afferents, with smaller A1/LC
contributions. That is relevant anatomical evidence, not confirmation of a human akathisia
mechanism ([primary study](https://pubmed.ncbi.nlm.nih.gov/9739125/)). Cross-species, compartment
and disease-state gaps must remain visible.

The clinical calibration set must also preserve contradictory findings. The 2024 analysis
included oral biperiden among interventions outperforming placebo; it therefore does not
support treating every anticholinergic exposure as a universally ineffective control
([analysis](https://pubmed.ncbi.nlm.nih.gov/38451521/)). The later strategy analysis reports low
confidence for its leading drug-class findings ([publication](https://pubmed.ncbi.nlm.nih.gov/38869177/)).
Neither analysis identifies a receptor-specific causal mechanism. This review changes no
registered control, threshold or scientific evaluation rule.

The pasted prediction-error account belongs in the hypothesis lane. Shared symptom descriptions
do not establish a shared latent cause. Nor should acute, tardive, withdrawal-emergent and
persistent presentations be forced into a binary dopamine-sign rule before that rule is tested.
Keep the project's operational classifier unchanged, while distinguishing its output from an
independent clinical phenotype assessment in any future cohort.

**Anchor 2: aggregate in layers, with a declared inferential purpose.**

The first deliverable is a source-access and fitness register, not indiscriminate pooling. For
each source record its version, access route, licence/use conditions, population, instrument,
drug/dose/timing fields, usable sample, missingness, identity/deduplication unit, and which
question it can actually answer. Sources with different units remain separate until a justified
analysis joins them. Synthetic patients cannot supply missing empirical validation.

| Layer / source | Access and current position | Useful AI/computational task | Output required before integration |
|---|---|---|---|
| Existing Facebook/Reddit working set | Local; core-only processing and existing egress rules | Structured parsing, missingness audits, registered descriptive queries | Four-class denominators, exposure state, phenotype uncertainty, bias and extraction validation |
| [CATIE / NDA](https://nda.nih.gov/edit_collection.html?id=2081) | Collection exists; qualified-researcher access must be established | Harmonize repeated medication and outcome measures | Confirm the exact akathisia forms, item-level fields, visits and request requirements; do not assume archive coverage from the collection title |
| Other trial participant data | Access varies by sponsor/repository; not demonstrated local | Extract trial schemas, identify compatible outcomes, support IPD synthesis when obtained | Trial-level access/fitness decisions; requested data are not acquired data |
| [ClinicalTrials.gov](https://clinicaltrials.gov/data-api/about-api) | Public registry/results; trial archaeology already exists in akasynth | Trial deduplication, outcome/AE extraction, unpublished-result discovery | Distinguish scale outcomes from adverse-event terms; retain study denominators |
| [FDA AEMS/FAERS files](https://www.fda.gov/drugs/fdas-adverse-event-reporting-system-faers/fda-adverse-event-reporting-system-faers-latest-quarterly-data-files) | Public reporting data; existing FAERS lane is incomplete | Deduplicate reports, separate suspect/concomitant roles, compute reporting contrasts | Reporting-bias and role audit; no incidence or treatment-response claim without an exposure denominator |
| PubMed / licensed PMC or Europe PMC text | Already used | Retrieval, quote extraction, entailment checking, contradiction search | Source-specific rights, resolvable identifiers, quotes and claim-level review |
| ChEMBL / GtoPdb / [BindingDB](https://www.bindingdb.org/rwd/bind/FAQ2.jsp) | Binding/mechanism resources; several already used | Entity reconciliation, affinity/selectivity comparison | Assay units, species, functional versus binding measures, brain exposure/engagement uncertainty |
| UniProt, SIGNOR, OmniPath, Reactome, Complex Portal | Curated molecular/circuit backbone; several already used | Context-aware joining and signed network construction | Preserve source records, biological context, dates, licences and conflicts |
| [GEO](https://www.ncbi.nlm.nih.gov/geo/) / existing withdrawal search | A scoped search exists; its memo found no PRESENT series under its criteria | Study-design screening and matched state/timepoint comparisons | Verify design and sample tables before declaring a suitable withdrawal dataset or a global absence |
| [LINCS L1000](https://lincsproject.org/LINCS/tools/workflows/find-the-best-place-to-obtain-the-lincs-l1000-data) | Perturbational signatures available through documented access paths | Compare dose/time/cell-specific perturbations | Neural-context and exposure fitness; signature reversal is a hypothesis, not clinical rescue |
| [Allen cell data](https://celltypes.brain-map.org/data) | Downloadable cell-level data | Anatomical/cell-type plausibility and expression constraints | Coverage of the relevant region/cell population; expression is not functional causation |
| [Open Targets](https://platform-docs.opentargets.org/data-access) and genomic resources | Candidate association layer; task-specific access and phenotype fitness need review | Target evidence retrieval and locus-to-function triage | Distinguish an akathisia phenotype from schizophrenia, RLS or TD proxies |
| Institutional EHR, claims, biobanks and imaging cohorts | Controlled or collaborator access; not established by this pass | Case finding and longitudinal analysis after phenotype validation | Permissions, validated case definition, medication timing, confounding and usable scale measurements |
| New collaborator cohort, movement/video and repeated symptom measures | New collection needed where existing data cannot answer the question | Instrument assistance and prospective hypothesis testing | Feasible protocol, consent/access route and independently measured endpoints |

For small clinical datasets, use AI mainly to extract and reconcile evidence. Fit interpretable,
regularized or hierarchical analyses appropriate to the available data; do not presume that a
large neural model will solve small-sample identifiability. Evaluate on held-out studies,
patients and drug classes where feasible, with those divisions chosen before analysis. Keep
retrieval recall, statement precision, clinical prediction and causal identification separate.

**Anchor 3: availability and translational relevance are independent axes.**

The existing repurposing ledger is a useful starting inventory: 902 target–compound rows,
700 distinct ChEMBL molecule IDs. Its `max_phase` and `first_approval` fields describe
development history. They do not certify current local access, formulation, human-grade supply,
approval for akathisia or suitability in any phenotype.

One intervention record should therefore carry: exact identity (including salt/stereochemistry
or botanical preparation), proposed action, direct versus adjacent evidence, phenotype and drug
state, acute effect versus adaptation/reversal, engagement/exposure uncertainty, interaction and
tolerability evidence, access category, jurisdiction, dated access source and the next missing
experiment. UNKNOWN is an acceptable value on each axis.

| Access category | What it means | What it does not establish |
|---|---|---|
| Retail / botanical / supplement | A specified product or preparation is obtainable | Efficacy, standardized composition, relevant CNS exposure or safety |
| Prescription product | A marketed formulation exists in a jurisdiction | An akathisia indication or applicability to acute/tardive disease |
| Investigational / trial access | A formal development/access route exists | Routine availability or evidence for this indication |
| Research reagent | A compound can be obtained for laboratory use | Human-grade or clinical availability |
| Synthesis needed | No suitable existing material has been identified after documented searches | That a new molecule is necessary merely because a database query returned nothing |
| No tractable intervention / unknown | A mechanism lacks a verified usable probe or access information | A reason to invent a ligand or recommendation |

[DailyMed labels and downloads](https://dailymed.nlm.nih.gov/dailymed/spl-resources.cfm) can ground
the marketed-product layer. They must be joined by exact product/ingredient identity and dated;
commercial availability and biological relevance remain separate. Herbal preparations need the
same discipline. No treatment shortlist was inferred from receptor direction in this pass.

**Does the project route itself coherently toward its goals?**

Partly. Two useful loops exist, but their endpoints differ:

1. The scientific-question loop can turn Pass-C challenges into new seeds, run competing
   hypotheses, attack them and generate further questions. The movement baseline records origin
   verdicts, but its events array is empty in the reviewed snapshot. A new curriculum round was
   being registered/run by another session during this review; it is not credited here as an
   adjudicated scientific improvement.
2. The method loop diagnoses resolution/readout failures, changes code, checks regressions and
   adopts or rejects the change. That is real workflow improvement. The method-development and
   scientific-evaluation layers are intentionally separated. The latest RSI-7b holdout failed
   its precision target and correctly fell back rather than relaxing the target.

The incomplete route is: improved method → correctly encoded and adjudicated statements →
traversable engine inputs → a fresh registered evaluation → discriminating prediction →
collaborator-ready protocol → new measured evidence. Making candidate stores inert until they
clear the gate is necessary; treating their creation as completion is the failure to avoid.
Separately, the literature-only firewall means the Mechanism Map cannot silently incorporate
patient cohorts. That requires the explicitly separate corpus study in SPEC §14.3.

The current records also identify an important semantic defect: judging an extracted phrase
before resolution does not guarantee that a broader resolved cell ID still expresses that
phrase. RSI-7's review locates over-generalization after judging. The correction must evaluate
the final encoded claim and its context. This review does not silently rewrite protected stores
or reuse the spent comparator as a new holdout.

An output-directed supervisor should choose the next job by the decision it can change. It
should require an accepted artifact and a reasoned next action before declaring completion;
record zero-yield runs; stop repeated work with no new evidence; and retain the permission,
budget and evaluation boundaries already adopted. It need not run continuously when the next
meaningful step needs an external dataset or a specified adjudication budget.

**What this supervised pass changed and checked.**

- Regenerated the graph export from 112 nodes / 129 edges to 171 nodes / 189 edges.
- Regenerated the saved local Observatory from 125 shown edges to 185, with four exclusions.
- Regenerated the core export manifest after its dependent artifacts changed.
- Added `tools/check_outputs.py`: byte comparison against regenerated graph/index/manifest and
  all saved public-build files; verified source commit/date; changed or untracked source inputs
  invalidate provenance. Unrelated later commits are allowed. No network or patient-file reads.
- Added four regression tests (including changed/untracked-source subcases), wired the check
  into CI with the history needed for provenance, and corrected stale front-door descriptions.
- Ran the existing graph gate: zero errors, 37 warnings (including untraversable prose-only
  citations and one ungrounded edge). Warnings were not upgraded to evidence or silently waived.
- Passed the new tests (4), program-check tests (6), Observatory tests (11), oracle tests (31),
  QA-panel tests (13), program pin/export integrity, 164-result oracle regeneration, curriculum
  self-tests and freshness, and the latest RSI-7b self-test/report check.
- The exact rebuilt Observatory passed the strict privacy gate against `data/raw`: three files
  scanned, zero blocks, warnings or unreviewable items. This is no publication approval.

The pass made no paid model call, deployed nothing and changed no registered scientific
threshold or evaluation dataset. Other sessions were active in the shared workspace. The
dispatcher configuration was read, not rearmed or altered.

**Next output gates, in dependency order.**

| Work | Concrete acceptance artifact | Present state |
|---|---|---|
| Keep accepted knowledge reaching consumers | Fresh graph/index/manifest/display, with exact checks | Repaired and verified in this pass |
| Repair semantic admission and use the improved method | Final-encoding adjudication, accepted store and regression record; then a fresh registered evaluation | Candidate improvements exist; biological progress not established |
| Turn model comparison into an experiment | One protocol that discriminates rival accounts, with measurement feasibility and failure conditions | Experiment proposals exist; no validated replacement circuit claimed |
| Add real patient cohorts | Source/field/access register, harmonization report, usable denominators and independent phenotype validation | Existing narrative layer works; external cohort integration remains incomplete |
| Make translation actionable for research | Exact-intervention × phenotype × access ledger, each access claim dated and sourced | Development metadata exists; verified access/suitability join remains incomplete |
| Close scientific feedback | Registered predictions joined to independent measured outcomes, with misses retained | Partial registries/interfaces exist; end-to-end experimental feedback remains incomplete |

These gates distinguish a successful supervised engineering pass from achievement of the larger
research program. The practical direction is to finish the evidence-to-experiment and
evidence-to-access routes before expanding hypothesis generation simply because another run is
available.
