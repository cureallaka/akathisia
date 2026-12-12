# Mechanism Map — specification v1.17

> **Status: ADOPTED 2026-10-04; amended to v1.1–v1.17 on 2026-10-05/13 (§17).** The maintainer ticked D1–D11 (§15). The external comparator is
> sealed (§9). Phase P0 is registered (`registry/REGISTRATION-P0.json`); the C-fact list in it
> becomes final at P4 (§8 V-D), and `registry/STATUS.md` tracks every phase. Stores v1–v3 and the
> R3 pilot stores hold ingested statements; eight exploratory engine runs exist (P5x to P5q), and one
> registered run (P5o, 2026-10-12: no candidate; STOP on V-B). P5n's V-B repair reached 7 of 10, so the STOP stood. The comparator
> was unsealed and compared (P6). **The approach on the D2-blocker slice is PARKED by the maintainer (2026-10-12,
> `registry/owner-park-2026-10-12.json`).** No registered run has produced a candidate, so this remains architecture, not evidence.
>
> **Who wrote it:** a Claude Opus 5.5 session, at the maintainer's request. It is a model-written
> design document, not a finding. Design discussions and a review by OpenEvidence informed it;
> none of their text is reproduced here (maintainer ruling 2026-09-25: no chat-derived content in
> repos). What changed from v0.1, and why, is in §16.
>
> **Not treatment guidance.** Akathisia carries a documented association with suicidality.
> Nothing here is a reason to start, stop or change a medication.

---

## 0. In one screen

The Mechanism Map is a **literature-only engine for the pathophysiology of akathisia**. It does
three things, in this order of importance:

1. **Assemble.** Published biology goes into one causal network that runs from molecules, through
   cells and circuits, to the features of akathisia. Every link is a grounded statement that comes
   with the sentence it was read from. Every link also knows:
   - its species;
   - its place: compartment, cell type, region;
   - the drug state it holds in;
   - how fast it happens, and how fast it reverses.
2. **Search.** Deterministic code searches that network for mechanisms that explain the published
   akathisia facts: which drugs cause it, which help, and how it behaves over time. Every candidate
   is tested against known-answer gates, negative controls, shuffled networks and a time-sliced
   held-out set.
3. **Show.** A linked atlas of figures with overlays. It comes last (§12).

**What it mechanises.** In 2011 Loonen and Stahl reasoned by hand from how brain systems work to a
symptom. This engine does the same, with provenance on every step. In literature-based-discovery
(LBD) terms it works in two modes:
- **open discovery:** from the akathisia facts to mechanisms nobody has named;
- **closed discovery:** explaining how a named candidate, such as PDE10A inhibition, could produce
  akathisia.

**What it replaces.** It replaces the *direction* of the master schema (`discovery/schema/`, wings
1–9). That schema records claims *about* akathisia, not the machinery inside it: 269 of the schema
viewer's 373 edges point straight at the akathisia node.

The schema's work is not wasted. Its 184 staged claims become facts the engine has to explain
(§5.1, route R4).

**Where it sits in the Discovery Lab** (`DISCOVERY_LAB.md` §3–4). It is the substrate those passes
lack:
- ingestion is Pass A, from the literature rather than from generation;
- filtering is Pass B;
- contradiction handling is Pass C;
- discriminating experiments are Pass E;
- the explanation vectors are Pass F.

Its outputs are candidate mechanisms, each with its weakest link and the experiment that would test
it. They are never a ranked list of compounds.

**What counts as success.** The field is short of decisive experiments more than of hypotheses.
Most of the circuit ideas this engine will meet were in print before it existed. So a better map
is not the goal. The goal is for the map to make one unrun experiment specific and compelling enough
that a group with the right tools runs it. In practice that experiment is:
- a pre-registered prediction;
- one that tells the leading rival mechanisms apart;
- written as a protocol (§7.7, phase P8).

The engine is judged by two things:
- how quickly it produces that protocol;
- whether the pre-committed tests (§8) could have shown it wrong and did not.

Neither the size nor the elegance of the network counts. A second specification in place of a
first protocol would be failure.

---

## 1. Terms

| Term | Meaning here |
|---|---|
| **A-terms** | Perturbations: drugs and other interventions, plus candidate upstream mechanisms |
| **B-terms** | Bridges: biological entities, states and processes |
| **C-terms** | Endpoints: akathisia's features as the akathisia literature defines them (§6.3) |
| **B-literature** | Biology read **without** akathisia terms (§5.2). The only source of traversable links |
| **C-literature** | Akathisia-specific findings. Held apart as facts to explain, never traversed |
| **Statement** | The atomic unit: one claim, one source sentence, one context (§4.2) |
| **Edge** | A deterministic aggregate of statements that share subject, relation, object, context class and state (§4.7) |
| **System state** | The drug state a statement holds in: naive, acute, adapted, withdrawn (§4.3) |
| **Construct** | A B-side concept that the bridge table maps onto a C-term, e.g. an aversive internal state (§6.3) |
| **Open / closed discovery** | Open: start from the C-facts, find unknown A and B. Closed: A and C are given, find the B that links them |
| **Figure** | A curated view of part of the network, for people (§12) |

The method descends from Swanson's work linking two literatures that never cited each other:
- fish oil and Raynaud's (PMID 3797213), later confirmed by a controlled trial (2536517);
- magnesium and migraine (3075738).

Time-sliced evaluation of LBD systems is Yetisgen-Yildiz & Pratt 2009 (19124086).

---

## 2. Binding principles

- **P1 — Literature only.** The patient corpus is not used at any stage: not in building, tuning
  or validation. A corpus study is a separate, later project (§14.3).
- **P2 — The firewall.** The B-literature is read without akathisia terms. The C-literature is held
  apart and is never traversed (§5.2). This is the Swanson condition: the facts to be explained
  must not be wired into the network that explains them. Without it the engine can only find its
  own inputs.
- **P3 — Code reasons; models read.** Language models may do three things:
  - extract a statement from a quoted sentence;
  - judge whether the sentence entails it (the panel);
  - read for depth (§5.1, route R3).

  Every inference over the network is deterministic code. No model reasons over the graph to
  produce a finding.
- **P4 — Grounded and quote-anchored.** Every statement carries a resolvable identifier
  (constraint 11), the source sentence, and a verification level (§4.5).
- **P5 — Stateful.** Every link has a system state, an onset time scale and a reversal time scale.
  A static map cannot pose the persistence question.
- **P6 — Entity in state, in place.** A node is a protein *in a state* (isoform, phosphosite,
  complex membership), *in a place* (compartment, cell population, region). DARPP-32
  phosphorylated at Thr34 and at Thr75 are different causal objects.
- **P7 — Disagreement preserved.** Contradicting and null statements are first-class
  (EPISTEMICS §5). Opposite signs are never averaged.
- **P8 — Nothing ranked.** Outputs are vectors, not single scores (constraint 12, EPISTEMICS §6).
  Shortlists are called "screening shortlists" and are listed alphabetically.
- **P9 — Registered before run.** Templates, the bridge table, thresholds, null specifications,
  test facts and cutoffs are committed with hashes before every analytic run (constraint 6).
- **P10 — No chat-derived content.** OpenEvidence answers are never stored. Only a statement, its
  identifier and its quoted source sentence enter (ruling 2026-09-25).
- **P11 — No anchoring** (`DISCOVERY_LAB.md` §6). No prompt or query seeks support for a named
  account. Loonen–Stahl, Ferré, and akasynth's ten models enter as overlays and comparators only.
- **P12 — Absence is data.** "Searched, nothing found" is recorded and shown differently from "not
  searched".

---

## 3. Scope

**In (v1):**
- How akathisia-associated perturbations act, from receptor to circuit to system level.
- The four forms (acute, tardive, withdrawal-emergent, chronic/persistent) as separate endpoints.
- The subjective and motor components as separate endpoints (gate G4).
- Iron handling, as biology (gate G8).
- Drug exposure only as far as it decides which targets a drug engages at clinical doses (§7.2).

**Out (v1):**
- The patient corpus.
- Genetics and predisposition.
- Pharmacokinetics beyond engagement.
- Peripheral effects, unless a statement links them to a construct.
- Any public output.

**Pilot scope** is set in §13.2.

---

## 4. Data model

### 4.1 Entities

Entity ids are **species-agnostic**: the human canonical identifier. The species lives in each
statement's context, and orthologues map through HGNC/MGI. Ids are permanent, as in `graph/`.

| Kind | Id scheme | Example (verified 2026-10-04) |
|---|---|---|
| Protein | `uniprot:<accession>`; isoforms as UniProt isoform ids | `uniprot:P14416` DRD2; `uniprot:O95622` ADCY5; `uniprot:Q9Y233` PDE10A; `uniprot:P29274` ADORA2A |
| Protein state | `<protein>@<residue><position>:<mod>` | `uniprot:Q9UD71@T34:p` (DARPP-32, PKA site); `uniprot:Q9UD71@T75:p` (Cdk5 site) |
| Complex / heteromer | Complex Portal accession where one exists; else `cx:<sorted member ids>` | `cx:uniprot:P14416+uniprot:P29274` (A2A–D2). Carries `existence` evidence: native tissue vs heterologous cells |
| Family (v1.1) | `fam:<namespace>:<id>`: FamPlex (pinned commit), else SIGNOR, else ChEMBL; carries its member list | `fam:FPLX:PKA`; `fam:FPLX:G_i_alpha` (Gαi/o with transducins and Gαz) |
| Endogenous small molecule | `chebi:<id>` | cAMP, dopamine, iron species |
| Drug | `chembl:<id>` | `chembl:CHEMBL1112` aripiprazole; `chembl:CHEMBL562318` MP-10 (mardepodect) |
| Process / function | GO BP / MF | `GO:0007195` adenylate cyclase-inhibiting dopamine receptor signaling pathway |
| Compartment | GO CC | postsynaptic density, dendritic spine |
| Cell population | A precise CL term where one exists; else `pop:<CL>@<UBERON>` | `CL:4023029` indirect pathway MSN; `CL:4030052` NAc shell and olfactory tubercle D2 MSN; `CL:4072007` A10 dopaminergic neuron |
| Region | `UBERON:<id>` | `UBERON:0012171` shell of nucleus accumbens |
| Projection | `proj:<UBERON src>><UBERON tgt>[:<transmitter>]` | striatum → GPe, GABA |
| Variable | `var:<entity>\|<place>\|<property>`. Properties: level, activity, firing_rate, expression, density, release, occupancy | extracellular dopamine in ventral striatum; D2 receptor density in dorsal striatum |
| Construct | `construct:<slug>`, defined in the bridge table (§6.3) | `construct:aversive-internal-state` |
| C-term | `c:<slug>` | `c:akathisia-acute`, `c:subjective-restlessness` |

**Cell-population rule.** The Cell Ontology already carries region-bound and pathway-bound MSN and
dopamine-neuron classes. So the composed `CL@UBERON` id that G0 left open is needed only when no
precise term exists. This narrows, but does not close, G0's open node-type decision.

### 4.2 The statement record (JSONL)

One line per statement. `stmt_id` is a content hash of the normalised subject, relation, object,
context, state, source and quote, so the same claim read twice is the same statement.

| Field | Type | Rule |
|---|---|---|
| `stmt_id` | string | Content hash; never reassigned |
| `subject`, `object` | `{id, state?, isoform?}` | Resolved ids (§4.1). Unresolved or ambiguous → quarantined, never guessed |
| `relation` | enum | Appendix B. Closed vocabulary; extending it bumps the schema version |
| `sign` | +1 / −1 / 0 / `STATE_DEPENDENT` / `UNKNOWN` | `STATE_DEPENDENT` is required for partial agonists (sign depends on endogenous tone) |
| `mechanism` | `{via?, site?, intrinsic_activity?}` | `site` is mandatory for (de)phosphorylation |
| `context` | `{species, system, preparation, region?, cell_population?, compartment?, scope}` | `system`: IN_VITRO_CELL_LINE, PRIMARY_CULTURE, SLICE, IN_VIVO, HUMAN, NOT_STATED (v1.1). `scope`: IN_SCOPE, OUT_OF_SCOPE, NOT_ASSESSED (§5.3, v1.1) |
| `system_state` | `{state, regimen?}` | §4.3. `regimen` = drug, dose class, duration, route. Mandatory for every state except GENERIC and NAIVE |
| `timescale` | `{onset, reversal}` | §4.4. `UNKNOWN` is a real value, never guessed |
| `quant` | `{measure, value, unit}` or null | Mandatory on binding/agonism/antagonism (as GRAPH_SCHEMA requires) |
| `polarity` | SUPPORTS / NULL_RESULT / CONTRADICTS / MIXED | As in `graph/` |
| `evidence` | `{pmid or doi or db_record, published, quote, locus, verification}` | `published` is the source's publication date (needed for time slices). `locus`: ABSTRACT, OA_FULLTEXT, DATABASE |
| `extraction` | `{route, tool, tool_version, run_id}` | R1–R5 (§5.1) |
| `panel` | `{state, registration}` | As in G0 |
| `labels` | `{tier, source_class, epistemic, provenance, claim_type, model_system}` | Program vocabularies. `provenance`: DIRECT, PHARMACOLOGICAL_INFERENCE, CROSS_CONDITION, MODEL_DERIVED. `model_system` excludes CORPUS |
| `side` | `B` or `C` | Assigned by the firewall (§5.2), never by an agent |

Worked examples are in Appendix E.

### 4.3 System states

| State | Meaning | Schema causal stage |
|---|---|---|
| `GENERIC` | State-independent biochemistry (e.g. what an enzyme hydrolyses) | — |
| `NAIVE` | No drug on board | — |
| `ACUTE` | First hours to days of exposure, or of a dose increase | induction |
| `ADAPTED` | Weeks or more on the drug; adaptations present | maintenance |
| `EARLY_WITHDRAWAL` | Days to weeks after stopping or reducing | persistence (early) |
| `LATE_WITHDRAWAL` | Months or more after stopping | persistence |

**Withdrawal is computed, not asserted.** At time *t* after a drug is stopped, the active
perturbations are the **adaptation statements** (`ADAPTS_UP`/`ADAPTS_DOWN`, Appendix B) whose
reversal time exceeds *t*, while the drug's direct actions are absent.

The persistence question then becomes concrete. **Which adaptations on causal paths outlast the
drug?** An adaptation known to reverse within weeks cannot carry symptoms that last years. One with
an unknown reversal time is a gap to report. This is how gates G3 and G7 become queries (Appendix C).

### 4.4 Time scales

**Onset** takes one of: SUBSECOND, SECONDS_MINUTES, HOURS, DAYS, WEEKS, MONTHS_PLUS, UNKNOWN.

**Reversal after removal** uses the same classes plus IRREVERSIBLE_REPORTED and NOT_APPLICABLE.

Reversal is the field persistence reasoning depends on. Where the literature never measured it, it
stays `UNKNOWN` and goes into the gap register (§5.5).

### 4.5 Verification levels

| Level | Meaning | Traversed by default |
|---|---|---|
| V1 | Quote is in the PubMed abstract and is judged to entail the statement (quote check + panel) | yes |
| V2 | Quote is in open-access full text (Europe PMC), checked the same way | yes |
| V3 | Curated database record that carries a PMID (ChEMBL mechanism, SIGNOR, …), or a ChEMBL mechanism record that cites only a regulatory label, dated by the drug's first approval (v1.1) | yes |
| V4 | A quote exists but cannot be machine-checked (paywalled or truncated text) | no (registered parameter) |
| V0 | Unfiltered candidate, e.g. raw machine-reading output | never |

The deepest mechanistic detail often lives only in full text. So the deepest layer will also be the
least verified. Reports show the verification mix of every path.

### 4.6 Labels

`tier`, `source_class` and `epistemic` follow `docs/EPISTEMICS.md`, with tiers mapped through
`docs/TIER-CROSSWALK.json`. `provenance` is the master-schema field. `claim_type` follows G0:
- FINDING: traversable.
- PROPOSAL: SPECULATIVE, never traversed.
- BACKGROUND: admitted only when no primary statement exists, at its source-class ceiling, and
  flagged.

Textbook backbone should come from curated databases (V3) rather than from background sentences.

### 4.7 Edges

The network's edges are computed from statements by code:
- Statements group by (subject, relation, object, context class, state).
- Opposite signs never merge.
- `independent_sources` counts distinct labs, not papers (EPISTEMICS §4).

No agent writes an edge-level number.

---

## 5. Ingestion

### 5.1 Routes

| Route | What | Output level | Where it runs |
|---|---|---|---|
| **R1 Curated databases** | Backbone. ChEMBL (drug mechanisms, binding), GtoPdb (affinities), SIGNOR / OmniPath (signed causal links with PMIDs), UniProt (isoforms, sites), Complex Portal (complexes), Reactome (pathway membership). Each record keeps its own PMIDs and dates; licences checked per source first (D6) | V3 | cureallaka tooling |
| **R2 Machine reading** | Bulk B candidates. **INDRA** (Gyori 2017, PMID 29175850): statement types including site-specific phosphorylation and complexes, each with its evidence sentence and PMID. **SemMedDB** (Kilicoglu 2012, 23044550): predications from all PubMed abstracts, needs a UMLS licence (D6). Mostly rule-based readers, so a statement from a 2005 paper reflects only that paper, which keeps time slices clean | V0 until filtered | akagrid Lane O for bulk downloads; filtering in cureallaka |
| **R3 Deep reading** | Depth where R1/R2 are thin (§5.4). Entity-in-context dossiers from OpenEvidence asks (neutral, no verdict fields; maintainer rule 2026-10-03) and from Europe PMC open-access full text read by program models. Every returned citation is verified by title against PubMed before use. Only statement + identifier + quote are stored | V1/V2 after checks | cureallaka, OE MCP under a box (D7) |
| **R4 C-literature** | The facts to explain: (a) G0 v2's 184 staged edges after the slim v3 triple check (D5); (b) akasynth's gates G1–G11 and calibration statements, with their PMIDs (`akasynth/docs/PHENOTYPE-GATES.md`); (c) new C-side extraction with the G0 machinery where needed | as checked | cureallaka |
| **R5 Cross-condition persistence** | Only if D3 is ticked. Statements from akagrid's persistence corpus (tardive syndromes, protracted withdrawal and discontinuation, supersensitivity, restless legs, benzodiazepine receptor plasticity), all labelled `CROSS_CONDITION` | as checked | akagrid Lane O, then cureallaka |

**R2 is noisy and blind to context, so its output must be filtered.** A query on 2026-10-04 for PDE10A
returned 300 statements backed by 914 sentences. Among the most-evidenced were:
- statements from heart muscle, macrophages and ovarian-cancer cells;
- a statement that PDE10A *activates* cAMP, read from a sentence about lung-cancer cell lines.

That statement contradicts the enzyme's basic biochemistry. Machine reading proposes; the checks in
§5.3 decide.

**Expect a modest yield.** SemRep, the reader behind SemMedDB, scores:
- strict evaluation: 0.55 precision and 0.34 recall;
- relaxed evaluation, which its authors consider more representative: 0.69 and 0.42 (Kilicoglu
  2020, PMID 32410573).

After context filtering and the panel, the survivors of a bulk pull will be a fraction of the raw
statements. That is the design working, not a fault.

**Why not OpenEvidence for bulk.** It allows about 50 asks per rolling hour, shared by every
session. Two identical asks shared about 22% of their references. One answer is a sample, not a
census. OpenEvidence is for depth.

### 5.2 The firewall

- **F1 — Term list.** A registered, versioned list: *akathisia*, *akathisic*, *akathisia-like*,
  *tasikinesia*, *neuroleptic-induced restlessness*, and the MeSH descriptor *Akathisia,
  Drug-Induced*. Changing the list is a new registration.
- **F2 — Query check.** A deterministic checker scans every B-side query and prompt before it is
  sent. A match stops the run.
- **F3 — Source routing.** Any source whose title, abstract or MeSH terms match the list is routed
  to the C side, whole. Statements from it never enter the B side. Machine-reading output is
  routed by PMID.
- **F4 — C is never traversed.** C-side statements are used only as seeds (§6.1) and as test facts
  (§8).
- **F5 — Seeds are the question, not the answer.** Knowing that a drug causes akathisia (C-side)
  may start a search. The path from that drug to a construct must be built entirely from B-side
  statements.
- **F6 — Audit.** Each run reports B-side statements whose open-access full text mentions a list
  term. They are flagged, not silently kept.

### 5.3 Filtering and checks (Pass B)

1. **Resolution.** Use the program's one resolver (`swarm/lib/resolve.mjs`) plus G0 v2's alias
   table and OLS4 own-ontology filter. Ambiguous matches are quarantined.
2. **Context tagging.** Species, system, tissue and cell type come from the sentence and the
   paper's MeSH and title.
   - Statements from out-of-scope contexts (tumour lines, cardiac tissue, immune cells) are kept
     only for relation types registered as context-generic, such as an enzyme's substrate or a
     binding constant.
   - Otherwise they are excluded from neural traversal.
3. **Panel: triple faithfulness.** The cross-family panel (ruling 2026-09-25) judges the
   statement *as encoded* (subject, relation, object, sign, context, state) against its quote. It
   reuses G0 v3's triple-check design and corrupted-edge calibration. Content-filter refusals are
   abstentions, never retried (G0 v2 amendment 2).
4. **Coverage of the panel.**
   - Every statement that sits on a reported path is judged.
   - All others are audited at a registered sampling rate.
   - Per-route precision is measured and reported, never assumed.

### 5.4 Expansion (open discovery, Pass A)

1. **Round 0** is the seeds (§6).
2. **Each later round** admits a neighbouring entity (found via R1/R2) when both hold:
   - it lies on at least one template-valid path (§7.1) between an A-seed and a construct, within
     the hop cap, using admitted statements;
   - at least one V1–V3 statement supports its link.
3. **Quotas against study volume.** At most *q* new entities per family (protein family,
   transmitter system, region) per round.
   - A family with nothing admitted gets one mandatory search.
   - If that search finds nothing, it is logged as searched-not-found.
4. **Depth dossiers (R3)** go only to admitted entities whose context coverage is below a
   registered floor.
5. **Stop** on the first of:
   - saturation: fewer than *s* new entities in two consecutive rounds;
   - the hop cap;
   - a budget box running out.

### 5.5 Gap register

Every search that returns nothing is recorded as `SEARCHED_NOT_FOUND`, with entity, context, state,
query and date. Every reversal time that stays `UNKNOWN` is recorded too. The register feeds Pass E
(experiments) and the viewer.

**Expect the persistence layer to be mostly gaps.** For the adaptations that could outlast a drug,
"searched, nothing found" and "reversal unknown" will be common. They are legitimate results.
Those gaps are exactly where a discriminating experiment is most likely to come from.

---

## 6. Seeds, controls and the bridge table

### 6.1 A-seeds: perturbations (from the C-literature)

- **Causes.** From gate G5 (trigger breadth):
  - D2 antagonists;
  - D2 partial agonists;
  - antiemetic D2 antagonists (metoclopramide, prochlorperazine, droperidol);
  - SSRIs and SNRIs;
  - TCAs;
  - dopamine depleters (reserpine, tetrabenazine);
  - calcium-channel blockers (flunarizine, cinnarizine).
- **Treatments, presence-level only.** From akasynth's calibration, as revised by the Gerolymos
  2024 network meta-analysis (PMID 38451521):
  - mirtazapine, oral biperiden, vitamin B6, trazodone, mianserin;
  - propranolol, which does not survive that analysis's sensitivity check;
  - clonazepam, which was not significant there and is carried as such.
- **Discriminating controls.**
  - A single-dose intramuscular anticholinergic in acute akathisia: a negative RCT (17502777;
    gate G1).
  - **Negative-control perturbations.** Drugs that act on network entities but show akathisia
    rates at placebo level in placebo-controlled trials. P0 compiles them from the C-literature,
    with sources, and registers them. They are not chosen from memory.

### 6.2 Entity seeds

- **Engaged targets of the A-seeds.** Computed from ChEMBL/GtoPdb and the engagement rule (§7.2),
  not hand-listed.
- **Acute hand list.** D2 (both isoforms), A2A, the A2A–D2 assembly, Gαolf, Gαi/o, AC5, PDE10A,
  PKA, DARPP-32 states, PP1, 5-HT2A, 5-HT2C, SERT, β-adrenergic and α2-adrenergic receptors, H1,
  M1, M4.
- **Persistence hand list.** D3, GluN2B, mGluR5, CaMKII, ΔFosB, VMAT2, and iron-handling proteins
  (transferrin receptor, ferritin, hepcidin).
- **Circuit seeds.**
  - Basal ganglia: dorsal striatum, NAc core, NAc shell, GPe, STN, GPi/SNr, thalamus.
  - Monoamine and habenular nuclei: VTA, SNc, lateral habenula, locus coeruleus, dorsal raphe.
  - Cortex: motor, premotor and cingulate.

Seeds start the expansion. They receive no advantage in any vector (P11).

The census universe (`akagen/census/targets-v2.json`, 521 targets from ChEMBL and OmniPath) is
available as an entity pool. Its gen-1 ratings come from OpenEvidence, so they are a comparator
(§8, V-E), never an input.

### 6.3 The bridge table (C-terms ↔ constructs)

This table is the **largest researcher degree of freedom** in the design, so it is pre-registered,
versioned and panel-reviewed. The maintainer can veto rows. It cannot change inside a run.

Each row carries:
- the C-term and the B-construct;
- the direction;
- the rationale;
- the sources that establish the construct, with PMIDs;
- provenance, `CROSS_CONDITION` by construction.

**C-terms (v1):**
- `c:akathisia-acute`, `c:akathisia-tardive`, `c:akathisia-withdrawal-emergent`,
  `c:akathisia-chronic-persistent`;
- the components `c:subjective-restlessness`, `c:objective-restless-movement` and
  `c:relief-by-movement`.

**Constructs** are drafted in P0. Some rows map onto the same construct as another condition:

| C-term | Construct family | Shared with |
|---|---|---|
| subjective restlessness | aversive or dysphoric internal state | anxiety, aversion research |
| objective movement | locomotor and motor output | — |
| relief by movement (G2) | sensorimotor feedback loop | — |
| urge-to-move features | urge to move | restless legs (G11) |
| (separability endpoint for G10) | orofacial dyskinesia | tardive dyskinesia |

The shared ones must exist so the engine can show where akathisia is separable from the other
conditions (gates G10 and G11).

**Alternative mappings are registered with the primary one.** Registering a single mapping makes
an arbitrary choice auditable; it does not make it less arbitrary. So:
- **Three mappings per C-term.** Every C-term gets a primary mapping (M1) and at least two
  defensible alternatives (M2, M3), registered together in P0. An example: subjective restlessness
  → aversive internal state (M1); → anxiety-like arousal (M2); → interoceptive distress (M3).
- **One run per mapping set.** The engine runs once per mapping set: all M1, then each C-term's
  alternatives swapped in one at a time.
- **Bridge-stable** means shortlisted under M1 *and* under at least one alternative for every
  C-term it reaches.
- **Bridge-dependent** means shortlisted only under one mapping. It is reported separately as a
  bridge-table artefact and is never put on the shortlist.

This is the many-to-many problem handled the same way the nulls handle connectivity: by showing
the result does not hinge on one choice.

This is where `DISCOVERY_LAB.md` §6's phenotype-first rule becomes concrete. The question is what
biological system could produce this combination of subjective, motor and temporal features. It is
not what else resembles the drugs already used.

---

## 7. The engine (deterministic)

### 7.1 Path templates

Levels run L0 → L6, then across the bridge table to a C-term:

```
L0 perturbation  →  L1 molecular target  →  L2 intracellular signalling (0..n)
  →  L3 cell-population variable  →  L4 circuit variable (via projections)
  →  L5 system variable  →  L6 construct  ⇒ (bridge table) ⇒  C-term
```

- **Order.** Levels never go backwards, except through feedback templates registered for that
  purpose. G2 needs one: motor output → sensory feedback → construct.
- **Hop cap.** *H* is registered.
- **Place consistency.** A path changes cell population or region only through a `PROJECTS_TO`,
  `RELEASES` or `EXCITES`/`INHIBITS_FIRING` statement.
- **State consistency.** Every statement on a path holds in the path's state, or is GENERIC.
- **Species.** Mixing is allowed. The path's provenance is its weakest statement's provenance.
- **Verification.** V1–V3 only (parameter).
- **Sign.** A path's sign is the product of its signs. Any `UNKNOWN` makes it `UNKNOWN`.
  `STATE_DEPENDENT` resolves only against a registered tone variable, else `UNKNOWN`.

### 7.2 Engagement (gate G9)

A drug→target statement enters a path only if engagement at a clinical dose meets the registered
rule:
1. PET occupancy data where it exists;
2. otherwise affinity compared with estimated free brain concentration;
3. otherwise the path is labelled `ENGAGEMENT_UNKNOWN`.

Dose classes give separate paths. Without this rule every drug lights up every target it binds in a
test tube.

**Engagement will limit how many seeds yield paths.** What to expect, by slice:
- **D2 antagonists and partial agonists.** PET occupancy of primary targets is well measured, for
  example D2, 5-HT2 and 5-HT1A for aripiprazole (Mamo 2007, PMID 17728427).
- **SSRIs.** PET occupancy of the transporter is well measured: five SSRIs at several doses
  (Meyer 2004, 15121647). But secondary targets mostly fall to the affinity tier or to
  `ENGAGEMENT_UNKNOWN`.
- **Withdrawal slice.** It has no engagement step at all: the drug is gone. Its rate-limiter is
  the reversal-time data on adaptation statements (§4.3).

Every run reports, per slice, how many seed→target links fell to each tier. P0 registers the list
of occupancy and affinity sources before any path is computed.

### 7.3 Candidates and explanation vectors (Pass F)

A **candidate** is a node, a state-specific edge, or a connected module that sits on
template-valid paths. Code computes, and never collapses:

| Component | Definition |
|---|---|
| `E_cause` | Distinct cause seeds whose engaged paths pass through the candidate with the sign that reaches a C-term, and the number of distinct trigger **classes** among them |
| `E_treat` | Treatment seeds whose paths pass through it with the opposite sign |
| `E_neg` | Negative-control perturbations reaching it with the causal sign |
| Gate profile | G1–G11 verdicts as queries (Appendix C): PASS / FAIL / UNASSESSABLE (gap) |
| Weakest link | `min(tier)` over its supporting paths (constraint 10). Epistemic label alongside (constraint 9) |
| Evidence mix | Provenance, verification and species distribution of the supporting statements |
| State profile | The states it holds in, and the reversal times of its adaptation statements |
| Null standing | Percentile against the nulls (§7.4) |
| Ambiguity | Support for opposite-sign paths through the same candidate |

**Screening shortlist rule** (thresholds registered in P0):
- `E_cause` from at least two trigger classes (G5);
- at or above the 95th percentile under both null N1 and null N2;
- `E_neg` within the registered allowance;
- no FAIL among G1–G6 and G8–G11. G7 has weight 0 and is reported;
- **bridge-stable** (§6.3).

Shortlists are listed alphabetically. A candidate that fails is reported with the reason. When
nothing qualifies, the answer is "no candidate" (constraint 8, `INSUFFICIENT`), and it is
reportable.

### 7.4 Nulls

- **N1 — Degree-preserving rewiring** within level and relation class, 1,000 networks. This keeps
  hubs as hubs, so convergence that only reflects connectivity does not count.
- **N2 — Label permutation.** Cause and control labels are shuffled among perturbations with
  matched numbers of engaged targets.
- **N3 — Study-volume matching.** The candidate is compared with entities of matched publication
  count. This is the streetlight check.

Seeds and repetition counts are registered.

### 7.5 Closed mode

Input: a pair such as (PDE10A inhibition, akathisia-like behaviour). Output:
- every template-valid path, with signs, states, weakest links and ambiguities;
- the gaps on those paths;
- the smallest set of missing statements that would decide between the leading paths.

That last item is Pass E's input: the discriminating experiment, written as a `PREDICTED` edge per
EPISTEMICS §1.

### 7.6 Outputs per run

All generated by code and byte-reproducible with `--check`:
- the candidate table with vectors;
- path listings by statement id;
- the gap register;
- discriminating-experiment proposals;
- per-route precision;
- a generated `REPORT.md` whose numbers come only from code.

### 7.7 Discriminating predictions: the deliverable (Pass E)

For every pair of shortlisted candidates that explain the same facts, and for each shortlisted
candidate against "no candidate", the engine writes one **discriminating prediction**. It records:

| Field | Content |
|---|---|
| Rivals | The two candidates, with their path sets |
| Observable | What is measured, in whom or in what model, and in which state (e.g. LATE_WITHDRAWAL) |
| Expected result under each rival | Direction and, where the statements carry it, size |
| Kill condition | The result that removes each rival |
| Weakest link it tests | The gap-register entry or low-tier statement it would settle |
| Feasibility | The measurement in use (instrument, tracer, scale), with a source PMID for each |

**How it is written.** Each prediction is a `PREDICTED` edge per EPISTEMICS §1, with the gap entry
attached. It is never upgraded when it is later confirmed.

**What happens next.** Phase P8 picks one prediction and writes it as a collaborator-ready protocol
sketch. Where the design fits, P8 routes it through the program's existing collaborator track
(ruling 7.10: a validated instrument in a post-withdrawal population, starting from an
agent-drafted two-page collaboration brief).

The engine does not run experiments. It makes the case for one.

---

## 8. Validation

- **V-A — Extraction fidelity.** Panel-judged precision per route on registered random samples.
  Reported against registered floors. Below the floor, that route's statements stop being
  traversed.
- **V-B — Textbook recovery** (tests the pipeline, not the explanation). Registered canonical
  chains must be rebuildable from admitted statements:
  - D2 → Gαi/o ⊣ AC5 → cAMP → PKA → DARPP-32@T34 ⊣ PP1;
  - A2A → Gαolf → AC5;
  - PDE10A hydrolysis of cAMP and cGMP.

  Failure means the extraction is broken.
- **V-C — Known answers.** akasynth's gates G1–G11 as queries (Appendix C). The calibration
  treatments must be reachable with the treating sign. The test is presence, never order.
- **V-D — Time slice (corroborating, never primary).**
  - **Its standing.** It is the best available LBD evaluation, but here it is weak:
    - low power;
    - a disclosed design leak (see the leak rules below).

    It can add support to a result that already stands on V-B, V-C and the nulls. It can neither
    rescue a failing approach nor, alone, stop a passing one.
  - **Cutoffs.** The engine is rebuilt from sources published before the cutoff: statements
    filtered by `published`, database records by their evidence dates. The primary cutoff is
    2011-01-01 (D4), which matches akasynth's pre-2011 blind arm. Sensitivity cutoffs are 2006 and
    2016.
  - **Held-out facts.** C-literature *findings* first published after the cutoff. Hypotheses are
    excluded. They come from a deterministic selection rule (`registry/heldout-rule-v1.json`,
    generated by `tools/derive_c.py`) applied to the R4 sources. The rule and the hash of its
    output are committed in P0, before any engine run. The list becomes final after the slim G0 v3
    triple check, and only the triple-check outcome can remove a fact from it.

    There are two held-out sets:
    1. **Paper-based facts.** From R4 as it stands, the draft yields only **5** at the 2011 cutoff,
       2 of them drugs: too few to carry weight.
    2. **New drugs.** Drugs first tested in humans after the cutoff, with placebo-controlled
       akathisia data. At query time the engine is given each drug's receptor profile (B-side,
       akathisia-free input, any date) and must say, from the pre-cutoff network alone, whether the
       drug should raise akathisia above placebo. This tests the network's mechanistic knowledge
       rather than the literature's knowledge of that drug. It also admits low-akathisia drugs as
       true negatives. It is compiled through R4(c) in P0/P4.
  - **Metric.** The share of held-out facts whose perturbation already had, before the cutoff, a
    template-valid path with the right sign through a shortlisted candidate. It is compared with
    the same share under N1 and N2.
  - **Power.** The held-out set will be small, perhaps tens of facts. Report exact counts and exact
    tests. No post-hoc subsets.
  - **Leak rules:**
    - an LLM-extracted statement must be entailed by a pre-cutoff quote, judged with the quote
      alone in view;
    - path search is code only;
    - ontology structure is current, a residual leak that is disclosed;
    - templates, the bridge table and seeds were designed with post-cutoff knowledge, a leak
      channel that is disclosed as akasynth did with its blind arm.
- **V-E — Comparators.** Each is sealed until V-A to V-D are registered and run:
  - akasynth's ten models (as path sets);
  - akapath records;
  - the census gen-1 shortlist;
  - akagrid's MeSH A–B–C candidates;
  - the maintainer's external output (§9).

  Agreement and divergence are reported. None is truth; none is input.
- **V-F — Stop the line.** The decision rests on V-B, the nulls and the gates. The time slice only
  corroborates. The approach as specified stops, to be re-registered or parked, if the pilot shows
  any of:
  - a V-B failure that P2/P3 cannot fix within budget;
  - no bridge-stable candidate at or above the 95th percentile of both N1 and N2 across two or more
    trigger classes;
  - every candidate that clears the nulls failing a gate other than G7.

  The report gives the time-slice result beside the decision, never as its reason.

---

## 9. The sealed external comparator

**Status: SEALED 2026-10-04** (D10).

**What is sealed.** Two independent projects, produced on a separate machine without access to
this program: `lab` and `cleanslate`.
- They were moved by the maintainer's instruction to
  `<archive>/SEALED-mechmap-comparator-2026-10-04/`, outside every repo.
- `tools/seal_comparator.py` hashed all 2,260 files (205,775,075 bytes). The tree SHA-256 is
  `03f6908c9a84d3bbaafd6b7a3fd3a6e207f0d5d968e4ac83bdfa4db3e9264bdd`, recorded in
  `registry/sealed.json`.
- The full manifest (paths, sizes, hashes) sits inside the sealed folder, not in the repo.
- Each project's final review is named and hashed: `cleanslate/deliverable/REPORT-v8.md` and
  `lab/deliverable/REPORT-v3-39.md`.
- The sealing session did not open any file and did not print any file name.
- Anyone can check the seal with `py -B discovery/mechmap/tools/seal_comparator.py verify`.
- On 2026-12-11 the maintainer moved the whole archive, this folder included, to
  `<home>/akathisia/<archive>/SEALED-mechmap-comparator-2026-10-04/`. `verify` gave OK (2,260 files,
  the tree SHA-256 above) before and after the move. `registry/sealed.json` still names the old root and cannot be
  edited, so identify the folder by its tree hash and verify with `--root <the new folder>`.

**Maintainer metadata: received 2026-10-04** (v1.14 corrects "still owed"). The maintainer's file
`<archive>/akathisia-dual-lab-run-metadata.md` sits beside the sealed folder, outside
every repo. `registry/sealed.json` records its hash and its sections 1–6:
- the models and tools each run used;
- whether OpenEvidence was involved;
- what each run was given and asked;
- the dates.

No session that authors map content has read its sections 7–8.

**The rule until unsealing.** No session that authors Mechanism Map content opens the files, reads
the manifest, or moves or edits anything in the sealed folder.

**The unseal event** comes after the first full validation run (V-A to V-D) is registered and its
results are committed. Then:
1. A session that did not author that run maps the comparator's claims onto map entities.
2. It reports overlap and divergence with the candidate set and the gap register.

**Its standing.** It is a comparator, not ground truth. Its independence is partial: shared model
families and training data can produce agreement that is not evidence. The report says so.

At unsealing, the first step is `verify`. A mismatch is reported as a broken seal, never silently
re-sealed.

---

## 10. Relation to existing program parts

| Part | What the Mechanism Map takes from it | What it does not take |
|---|---|---|
| `cureallaka` constraints 1–12, `docs/EPISTEMICS.md` | Everything. Constraints 9–12 apply to every statement and vector | — |
| `discovery/schema/` (G0) | The quote check, panel machinery, resolver work, alias table and corrupted-edge calibration. The 184 staged claims become C-side facts | The wings 1–9 framing; symptom and readout families as network content |
| `discovery/schema/viewer/` | Stays as a view of the C-side claims | — |
| akasynth | Gates G1–G11, calibration, ten models (as overlays and comparators), blind-arm discipline | Its scores |
| akagen census | `targets-v2.json` as an entity pool | Gen-1 OpenEvidence ratings (comparator only) |
| akapath | — | Everything (comparator only, as the program already rules) |
| akagrid | Lane O: PubMed fetch tooling and caches, the 17,003-record akathisia index, the persistence corpus, budget gates, run records. MeSH tree access would fix its BC-3 gap | The MeSH co-occurrence A–B–C method as the engine. Its run found literature gaps between drug names, not mechanisms (the bridging terms were drug classes such as "Antipsychotic Agents"). It stays as a Level-1 comparator |
| Patient corpus | — | Everything (P1) |

Levels of discovery (`DISCOVERY_LAB.md` §4):
- akagrid's MeSH pass is Level 1, literature connection.
- The Mechanism Map aims at Level 2, mechanistic synthesis.
- Level 3, novel biology, is not promised, but nothing in the design excludes it.

---

## 11. Where it lives

- **`cureallaka/discovery/mechmap/`** — this spec, `registry/` (registrations, term list, bridge
  table, templates, null specifications, sealed hashes), `store/` (entities and statements, JSONL,
  staged; v1.1: quote text stays in the gitignored `work/store/`, and the tracked copy carries its
  sha256), `engine/`, `tests/`, `runs/` and `reports/`.
  - The engine is deterministic, as zero-dependency Node or stdlib Python like the existing
    discovery tooling. Generated files regenerate byte-identically with `--check`.
  - The name avoids the Profile Atlas (`pipeline/atlas/`).
- **`akagrid/jobs/`** — bulk fetches, open-access full text, machine-reading downloads and
  embeddings (Lane O). Results return through `EXPORT.json`.
- **`graph/`** — promotion only under a maintainer box (D2). It needs one of two routes:
  - a schema extension: relations, states, time scales and contexts, each with Gate 0 rules,
    fixtures and `expected_bad.txt` lines, per `CLAUDE.md`;
  - a promotion crosswalk onto existing types, as G0 v3's Appendix C does.
- **No new repo** (the 2026-09-23 "stop splitting" rule).

---

## 12. Viewer (last)

**When.** Not before the pilot's validation report.

**What it shows.** A figure atlas:
- curated submaps by level and topic (synapse, cell, circuit, system, endpoints), cross-linked
  wherever entities are shared.

Overlays:
- **perturbation:** engaged targets and signed propagation per state;
- **treatment;**
- **form and state;**
- **model:** akasynth's models as path sets;
- **evidence:** tier, verification, species;
- **gaps:** searched-not-found versus not searched.

**Notation.** Signed influences in the style of SBGN Activity Flow (SBGN: PMID 19668183; AF level 1:
26528563).

**Layout.**
- Semi-automatic, constrained by level and compartment, with manual pins stored as data.
- **Neutrality rule:** no account sits at a figure's centre by construction. Placing a core/shell
  circuit at the centre would favour one hypothesis.
- Precedents: disease maps (PD map 23832570; disease maps 29872544) and their viewer MINERVA
  (28725475).

**Audience.** Internal only. Any future public version follows the plain-language rule and the
privacy gate.

---

## 13. Phases and the pilot

### 13.1 Phases (each ends with a generated report and a maintainer decision)

| Phase | Work | Exit |
|---|---|---|
| P0 Registration | Maintainer boxes; term list; bridge table v1; templates; thresholds; nulls; cutoffs; test-fact list; negative controls; licence review; host list (Appendix D) | Registration commit with hashes |
| P1 Tooling | Statement validator (Gate-0-style rules with good/bad fixtures), firewall checker, resolver integration, store, `--check` regeneration | Self-test green |
| P2 Ingestion | R1 + R2 for pilot scope; filtering; panel; per-route precision | V-A measured |
| P3 Depth | R3 dossiers for below-floor entities, inside the ask box | Coverage report |
| P4 C side | Slim G0 v3 triple check on the 184 edges (D5); gates and calibration entered through R4 | C-fact set frozen |
| P5 Engine | Paths, engagement, vectors, nulls, gate queries, time slice | V-B to V-D run |
| P6 Report | Generated report and comparator unseal (§9) | Maintainer decision (V-F) |
| P7 Figures | One or two figures of the pilot scope | Maintainer review |
| P8 Protocol | One discriminating prediction (§7.7) written as a collaborator-ready protocol sketch, through the ruling-7.10 track where it fits | Maintainer decision to approach a collaborator |

P2/P3 (the B side) and P4 (the C side) are independent and may run in parallel once P1 is green.
P4's first step, the slim G0 v3 triple check, can start immediately: its brief is amended for D5.

### 13.2 Pilot scope

- **Three trigger classes, chosen by gate G5:**
  - D2 antagonists and partial agonists (including aripiprazole);
  - SSRIs and SNRIs;
  - withdrawal-emergent forms after dopamine-blocker exposure.
- **Persistence seeds** included from round 0.
- **Circuit seeds** as in §6.2.
- The akathisia search terms are never used on the B side.

**Pilot caps** (D7). These are registered in `registry/budgets-v1.json`; the maintainer may lower them:
- **R1 and R2:** $0 apart from time. akagrid jobs stay under akagrid's own per-job gate ($5
  default).
- **Panel:** at most **$120** of OpenRouter spend for the pilot's B-side and C-side judging. That is
  about 2,000–4,000 judged statements at G0 v2's rate of roughly $0.02–0.03 each. It is separate from
  G0 v3's own $25 box.
- **R3:** at most **80** OpenEvidence asks: 20–40 entities × 2 runs, about 1–2 hours at the
  rolling-hour limit, plus deleting the saved threads afterwards.

---

## 14. Risks and known limits

1. **Persistence is where the literature is thinnest.** PubMed has 2,471 records with akathisia in
   title or abstract. Only 79 have akathisia plus "persistent" or "chronic" in the title, and gate
   G7 still rests on one case series (PMID 2567492).
   - The engine will be strongest for acute antipsychotic akathisia and weakest where the program's
     priority lies.
   - Route R5 (cross-condition) is the mitigation, and every such link is labelled.
   - An honest output may be "the literature cannot carry this question; here are the adaptations
     whose reversal times would decide it".
2. **Animals cannot report inner restlessness.** Animal statements serve molecular and circuit
   steps. Links from animals to the experience level are cross-condition by construction.
3. **Streetlight.** Well-studied entities carry more statements and more paths. N1 and N3, family
   quotas and the gap register are the defences, and none of them is complete.
4. **Machine-reading noise.** Precision is measured per route (V-A). Routes below their floor stop
   being traversed.
5. **Full-text access.** Publisher licences truncate some sentences, and only open-access text can
   be checked by machine. The deepest layer is the least verified (§4.5).
6. **Weakest link.** Nearly every multi-level path will come out T4–T5. That is correct, and
   outputs are hypotheses to test. Constraint 1 holds: no path ever upgrades an empirical signal.
7. **Many-to-many.** Different mechanisms can give the same symptom. The output is a set of
   candidates with ambiguity reported, never "the mechanism".
8. **Researcher degrees of freedom.** The bridge table, templates and thresholds could be tuned
   until the answer looks right. Registration (P9) and version-per-run are the defence.

### 14.3 The later corpus study (out of scope here)

Comparing engine candidates with corpus phenomenology and course is a separate study with its own
spec. It would come after the OD-09 ethics determination, under constraints 2, 4 and 7.

---

## 15. Maintainer decisions (all ticked 2026-10-04)

**Execution notes:**
- **D5:** `discovery/schema/HANDOFF-2026-10-04.md` is amended. T4 is deferred and T5 no longer
  expects a promotion plan.
- **D6:** the licence review is recorded in `registry/licences-v1.json`. SemMedDB still needs the
  maintainer's own UMLS licence.
- **D7:** the caps are in §13.2.
- **D10:** sealed (§9). The maintainer's metadata was received on 2026-10-04 (`registry/sealed.json`).

- [x] **D1 — Direction.** Adopt this spec as the program's mechanism substrate. Retire the wings 1–9
      framing; reuse G0's staged claims as C-side facts.
- [x] **D2 — Home and promotion.** `cureallaka/discovery/mechmap/`, plus akagrid Lane-O jobs (§11).
      Promotion into `graph/` waits for a separate box.
- [x] **D3 — Persistence route.** Include cross-condition literature (R5) in v1, labelled.
- [x] **D4 — Time-slice cutoff.** Primary 2011-01-01; sensitivity 2006 and 2016.
- [x] **D5 — Slim G0 v3.** Run `HANDOFF-2026-10-04` tasks T0–T3 and T5 (the triple check and its
      metrics) within its existing $25 box. Defer T4 (node mapping and promotion dry-run) until D2
      settles the promotion route. This needs a short amendment to that brief before an agent
      starts it, because T5 and its definition of done currently expect T4's promotion plan.
- [x] **D6 — Sources and licences.**
  - INDRA DB public API.
  - SemMedDB: the maintainer registers for a UMLS licence. A session cannot accept licence terms.
  - SIGNOR, OmniPath, Reactome, GtoPdb, ChEMBL and Complex Portal: licences reviewed before
    ingestion.
- [x] **D7 — Budgets.** Pilot caps for OpenEvidence asks (R3), the OpenRouter panel, and akagrid
      spend.
- [x] **D8 — Hosts.** The allowlist in Appendix D, for briefs' network rules.
- [x] **D9 — Name.** "Mechanism Map", folder `mechmap`.
- [x] **D10 — Sealed comparator.** Provide it when ready; protocol §9.
- [x] **D11 — akagrid `lbd_persistent`.** Keep it as a Level-1 comparator. Do not extend the MeSH
      method; this supersedes that run's "re-register" option.

---

## 16. Changes from v0.1 (2026-10-04)

These come from an OpenEvidence review of v0.1 and a maintainer discussion. Each point was checked
before it was adopted.

| Change | Where | Why |
|---|---|---|
| Alternative bridge mappings registered with the primary; only bridge-stable candidates are shortlisted | §6.3, §7.3 | One registered mapping is auditable but still arbitrary. Stability across defensible mappings is the real test |
| The time slice is corroborating only; the stop rule rests on V-B, the nulls and the gates | §8 V-D, V-F | Low power plus a disclosed design leak. It cannot carry a verdict alone |
| The held-out list comes from a registered selection rule, committed in P0 | §8 V-D | Ticking D4 without a committed list would leave a researcher degree of freedom open |
| Engagement expectations, per slice | §7.2 | The review said occupancy data are sparse for SSRIs. **Not adopted as stated:** transporter occupancy for SSRIs is well measured by PET (PMID 15121647). The real limits are secondary targets and, for withdrawal, reversal-time data, since withdrawal has no engagement step |
| R2 yield and persistence gaps stated up front | §5.1, §5.5 | SemRep's published precision and recall (PMID 32410573: strict 0.55 / 0.34, relaxed 0.69 / 0.42) |
| The discriminating prediction is the deliverable; new phase P8 (protocol) | §0, §7.7, §13.1 | The field lacks decisive experiments more than hypotheses. Success is a protocol someone runs, not a larger map |
| D10 executed: comparator sealed | §9 | Maintainer instruction 2026-10-04 |
| D7 caps set: panel $120, R3 80 asks, akagrid per-job gate | §13.2 | The ticked box carried no amounts. These are the spec's upper estimates, and the maintainer may lower them |

---

## 17. Amendments after adoption (v1.1, 2026-10-05)

Live probes of the R1 and R2 sources, made while writing the P2 brief, showed four things v1.0
left open. Each change is registered in P2 (`registry/vocab-v2.json`, `templates-v2.json`,
`hosts-v2.json`, `licences-v2.json`); the v1 files stay as P0 registered them.

| Change | Where | Why |
|---|---|---|
| Protein families are entities (`fam:`), with member lists from FamPlex (CC0, pinned), SIGNOR or ChEMBL. A path may step between a family and a member, never sideways to a sibling | §4.1; templates-v2 | ChEMBL records haloperidol's D2 mechanism against the D2-like family target. SIGNOR and INDRA name PKA, PP1 and Gαi/o as families. V-B's chains cannot be rebuilt without them |
| A ChEMBL mechanism that cites only a regulatory label is V3, dated by first approval | §4.5 | Aripiprazole's three mechanism records cite DailyMed only. Excluding them would drop the pharmacology backbone, and dating them by today's label would push known mechanisms past every cutoff |
| `context.system` may be NOT_STATED; `context.scope` records the §5.3 out-of-scope test; a registered list of context-generic relations | §4.2, §5.3 | Database records and many abstracts state no system. The scope rule needs a field and a list to be checkable |
| R2 means reader evidence only. A machine-read statement with a drug agent is quarantined until a route supplies its regimen | §5.1 | INDRA also serves database-derived evidence, which enters through R1 under its own licence. Readers give no dose or duration, so a drug effect cannot be given a state (§4.3) |
| Quote text stays out of tracked files | §11 | Most INDRA evidence comes from full text, some of it from publishers' text-mining feeds. The tracked store carries the quote's hash |

**v1.2, the same day, after the P2 results** (`registry/review-p2-2026-10-05.json`). Registered by the P2b brief
(`vocab-v3`, `templates-v3`, `hosts-v3`, `r2-admission-v1`, `va-v2`, `vb-v2`):

| Change | Where | Why |
|---|---|---|
| `ACTIVE_FORM`: a phosphorylated state makes its protein more or less active; a path passes enzyme → state → protein as one hop, and a state is never inferred | Appendix B; templates-v3 | Readers report "phosphorylated DARPP-32 inhibits PP1" without a site. DARPP-32's T34 and T75 states act in opposite directions, so the switch must come from site-stating sources (SIGNOR, INDRA ActiveForm) |
| UniProt catalytic activity (Rhea, with PubMed evidence) is an R1 source; ChEBI microspecies map to their neutral parent; water and H+ are dropped | §5.1 | Readers misread PDE10A's hydrolysis of cGMP; UniProt curates it. UniProt uses charged forms (cGMP(1−)) where readers use neutral ones |
| R2 admits a statement only with reader evidence from at least two papers, and small-molecule endpoints only from a registered list | §5.3 | The P2 sample's R2 errors were mostly acronyms grounded to the wrong entity (several onto small molecules) and inverted signs |
| V-A for curated records judges every part of the curator's sentence, accepts a site numbered for another species, and falls back to the abstract for screen papers; the calibration set is drawn from SIGNOR's full human dataset | §8 V-A | Most P2 SIGNOR rejections were rodent residue numbering or screen papers whose quoted sentence names neither entity. The floors are unchanged |

**v1.3, after the P2b results** (`registry/review-p2b-2026-10-05.json`). Registered by the P2c brief (`routes-v1`,
`va-v3`, `r4c-rule-v1`, prompt v3):

| Change | Where | Why |
|---|---|---|
| A route below its floor is panel-gated rather than excluded: one of its statements enters a path only after the statement-check panel, under a passing calibration, clears it. A route at or above its floor is traversed in bulk (`routes-v1.json`) | §8 V-A, §5.3 | R2 stayed far below its floor on fresh items (0.47 and 0.30). Excluding it would leave the engine little beyond drug–target links, and §5.3(4) already requires every statement on a reported path to be judged |
| A site is shown with every position its residue holds in the human isoforms and the mouse and rat orthologues, found by matching the peptide around it; only those positions match | §8 V-A | v1.2's rule (any residue of the same type) made the SITE corruption undetectable by construction |
| R4(c) adds, by a fixed rule, cause facts for drugs whose placebo-controlled incidence aggregate (P0) is ELEVATED | §5.1 R4, §8 V-D | The triple check left seven cause facts. The rule adds asenapine, ziprasidone and brexpiprazole without choosing facts by hand |

**v1.4, after the P2c results** (`registry/review-p2c-2026-10-06.json`). Registered by the P2d brief (`va-v4`,
prompt v4, `licences-v3`):

| Change | Where | Why |
|---|---|---|
| The panel gate opens only under a passing calibration. Calibration positives must state their claim: a verb of the relation's family, both entities named, no hedge word | §8 V-A | All five positives P2c's panel rejected were hedged or weaker than the curated row; the panel was right each time. The bars are unchanged |
| Every judged statement shows each entity with the name its text uses; curated facts are judged against open-access full-text sentences when the curator's sentence does not name both entities; an ACTIVE_FORM statement derived from a SIGNOR row is shown as the row's claim | §8 V-A, §5.3 | Half of SIGNOR's P2c rejections were facts curated from full text but judged against an abstract, proteins named by synonyms the statement did not show, or derived state claims that texts rarely state as such |
| The maintainer's UMLS licence is recorded; SemMedDB stays unused until a brief names files | §5.1 R2 | SemRep's precision would make it a gated source like R2, and it is not on the critical path (the missing cell, circuit and construct layers) |

**v1.5, after the P2d results** (`registry/review-p2d-2026-10-06.json`). Registered by the P3a and P5x briefs
(`gate-v2`, `va-v5`, `r3-slice-v1`, `r3-readouts-v1`, `engine-x-v1`, prompts `statement-check-v5` and `r3-extract-v1`):

| Change | Where | Why |
|---|---|---|
| The gate opens on specificity: every corruption type caught and TF2 at least 0.90, with TF1 at least 0.50 as a check that the panel clears statements at all. TF1 is reported as the gate's expected recall | §8 V-A | The gate admits only cleared statements, so not clearing false ones is what protects the map. In two rounds the panel caught all 48 corruptions, while most positives it did not clear were curated rows that state more than their own text |
| ACTIVE_FORM statements derived from SIGNOR's effect field are retired; SIGNOR is gated for good. Site equivalents add the mature-chain position | §4.1, §8 V-A | Derived state claims scored worst in every round. Three bulk SIGNOR measurements stayed far below 0.90. EGFR sites are often written in mature-chain numbering |
| R3 reads abstracts with a model (the arbiter's model, which therefore never judges R3); code maps every name to an id from registered lists; an R3 statement is used only when both judges clear it; behaviour measures reach constructs only through a registered readout table | §5.1 R3, §6.3 | Store v3 holds no cell, circuit, behaviour or construct statement, so no drug can reach a construct without R3 |
| An exploratory engine run on one slice is allowed before the registered P5 runs, labelled EXPLORATORY everywhere and never reported as V-B, V-C or V-D | §13.1 | To see the engine's first output on the D2-MSN slice while the full validation design waits for broader R3 coverage |

**v1.6, after the P3a results** (`registry/review-p3a-2026-10-06.json`). Registered by the P3b brief
(`r3-resolution-v2`, `r3-readouts-v2`, `seats-v2`, `va-v6`, prompt `readout-review-v2`):

| Change | Where | Why |
|---|---|---|
| R3 names resolve by registered rules beyond the seed lists: ChEMBL names and the paper's own abbreviations for drugs; a receptor-nomenclature table, UniProt gene names and marker rows for proteins; brain regions and cell populations by exact UBERON and CL labels, an MSN grammar and "neurons of a region". A name still resolves to one id or none | §5.1 R3 | P3a's extraction was sound, but only 123 of its 3,425 statements were admitted. Four of the seven drugs its queries named were outside the seed list, and all 102 adaptation statements failed on drug or receptor names |
| A behaviour measure matches the readout table exactly after normalisation, never in part. New phrases enter by panel review against every construct, in either direction; a phrase entering for two constructs is unused | §6.3 | Partial matching would read "inhibition of locomotor activity" as locomotor activity. Panel review keeps the orchestration session from choosing mappings after seeing the data |
| A substitute seat from a fourth model family judges exactly the items on which J2 abstains by content filter, under the both-judges rule, once it passes its own gate. J2's call is never retried or reworded | §8 V-A | J2's filter removed 28 of 115 R3 items, a fixed and non-random part of the slice |
| The R3 diagnostic's SIGN type draws only from statements that report a finding, never a null result | §8 V-A | A null result stays null under either sign, so those corruptions cannot be caught |

**v1.7, after the P3b and P5x results** (`registry/review-p3b-2026-10-07.json`, `review-p5x-2026-10-07.json`).
Registered by the P5y and P3c briefs (`engine-x-v2`, `r3-slice-v2`, `r3-readouts-v3`):

| Change | Where | Why |
|---|---|---|
| A path may skip levels, and is reported as FULL (it visits L1 to L4; L5 is optional), PARTIAL (missing levels listed) or SHORTCUT (nothing between the start and the construct). L2, L3 and L4 may repeat. A bare region or cell population is read as its own activity | §7.1 | The P5x brief made any skip a shortcut, and L5 cannot be populated, so no full path could exist on any store. Circuits are chains within L4 |
| A null result is never traversed, but is listed beside the path step it bears on. Paths that differ only in parallel statements are one path | §7.1, §7.6 | A null result asserts no link, yet it is evidence against one. P5x split one path by context place |
| Q1 and Q3 start from any drug with a curated action at D2 or A2A (ChEMBL mechanisms, or the Guide to PHARMACOLOGY's bulk interactions), never only the A-seeds; the source qualifies a start and adds no edge. Q2 adds early withdrawal | §7, §13.1 | ChEMBL records raclopride only as a PET binder, and no A-seed drug is an A2A ligand |
| Statements cleared with the substitute seat are flagged on every path, and the seat's agreement with J2 is measured on items J2 answered, never for clearance | §8 V-A | The substitute decided 129 of 433 new clearances in P3b |
| R3 reads three targeted queries (persistence after withdrawal; signalling to MSN excitability; MSN populations to circuits and behaviour), and the readout review is completed in a seeded random order, never alphabetically | §5.1 R3, §6.3 | P5x found the L2>L3 and L3>L4 links and every lasting adaptation missing; P3b's review cap cut the alphabetically last phrases |

**v1.8, after the P5y and P3c results** (`registry/review-p5y-2026-10-08.json`, `review-p3c-2026-10-08.json`).
Registered by the P3d and P5z briefs (`r3-resolution-v3`, `r3-readouts-v4`, `r3-slice-v3`, `engine-x-v3`):

| Change | Where | Why |
|---|---|---|
| Complex formation and expression sites are never path steps, only context; a binding record is a step only from a start drug to its qualifying target, with that action's sign; unsigned paths are tabled apart | §7.1 | All 125 PARTIAL paths on store r3b were complex-formation chains from D2 to D1 with no sign |
| A machine-read (R2) statement is judged against its own evidence sentence, never the title and abstract | §8 V-A, §5.3 | Under the abstract fallback judges rejected about three in four items, mostly as not in the text, because reader evidence comes from full text |
| A place listing several regions splits into one statement per region; a cell population named with its region resolves to the population; the whole brain and slices of a region resolve | §5.1 R3 | The lasting D2 and D3 increase after haloperidol withdrawal, and human PET findings months after stopping, were quarantined on their places |
| A behaviour phrase the panel cleared for several constructs reads each of them, flagged; a construct's own name reads only that construct | §6.3 | The ambiguity rule discarded 190 statements, including the dyskinesia and chewing-movement readouts of tardive models |
| Late withdrawal is also reached from drug statements in that state, and the substitute seat's audit grows by 60 items per judging run | §7, §8 V-A | Months-long persistence was reported only at the behaviour level; 60 audited items is a small sample |

**v1.9, after the P3d and P5z results** (`registry/review-p3d-p5z-2026-10-08.json`). Registered by the P5v brief
(`engine-x-v4`):

| Change | Where | Why |
|---|---|---|
| Three bridge steps, each flagged and tabled apart: a population's or region's firing and activity are one node; expression of an immediate-early gene the panel accepts as an activity marker steps to that place's activity; a protein's amount in a place steps to the protein, then only within that place | §7.1 | Drug papers report markers and amounts in a place, circuit papers its activity; of 218 circuit-level nodes, 174 were entered and 30 had exits, but only 5 had both |
| One finding read as several constructs may carry a claim only through its individually cleared copy, tabled apart and counted once | §7.6 | The signed paths of P5z rested almost entirely on such copies |
| The judging queue is built by reachability over node states, never by enumerating paths | §7, engine passes | The path cap was reached for every start, so it decided which statements were judged |

**v1.10, after the P5v results** (`registry/review-p5v-2026-10-08.json`). Registered by the P3e and P5u briefs
(`engine-x-v5`, `r3-slice-v4`):

| Change | Where | Why |
|---|---|---|
| A bare cell population or region is read as its activity in every step, not only in circuit relations; a population's activity measured in a region is the population's activity, the region kept as context | §7.1 | The cleared statements linking a population to a construct have a bare population as subject, so the marker bridge's c-Fos findings never met them |
| A bare population or region is shown to the judges as its activity, and such statements rejected as not in the text or the wrong sign are judged again | §8 V-A | Two thirds of the statements from a population's activity to a construct were not cleared, mostly on those two objections |
| A necessity or sufficiency finding about a behaviour measure in the readout table reaches its construct, flagged | §6.3 | 64 population- or region-to-behaviour findings were quarantined for their relation alone |
| R3 reads the next 250 papers of the registered circuit query | §5.1 R3 | Population-to-behaviour statements are the missing link, and that query was two thirds unread |

**v1.11, after the P3e and P5u results** (`registry/review-p3e-p5u-2026-10-08.json`). Registered by the P5s brief
(`engine-x-v6`):

| Change | Where | Why |
|---|---|---|
| A path resting on a necessity or sufficiency finding is tabled apart from the headline lane, as bridged and multi-readout paths are | §7.6 | Most signed paths ended through a few necessity findings read as contributions |
| Outputs list each stratum's shortest paths first, at most 25, plus a table of the populations and regions on signed paths computed by reachability; no output is enumerated without bound, and nothing over 20 MB is tracked | §7.6 | The per-start cap hid haloperidol's path through indirect-pathway neurons, and the tables reached 1.6 GB |

**v1.12, after the P5s results** (`registry/review-p5s-2026-10-08.json`). Registered by the P5r brief (`engine-x-v7`):

| Change | Where | Why |
|---|---|---|
| A projection from a cell population takes its sign from the population's transmitter class in the Cell Ontology (GABAergic -1, glutamatergic +1), flagged as a bridge; a region's projection stays unsigned | §7.1 | The vocabulary already says a projection's sign comes from its transmitter; all 1,023 listed unbridged paths through cells and circuits were unsigned at an MSN projection, and the ontology lists MSNs as GABAergic |

**v1.13, the maintainer's next-phase decision** (`registry/review-next-phase-2026-10-08.json`: options A and B of
`PILOT-SYNTHESIS-2026-10-08.md`). Registered by the P5q brief (`engine-x-v8`, `hosts-v4`, `licences-v4`):

| Change | Where | Why |
|---|---|---|
| Every protein, family or complex on a path's signalling steps must be expressed (Human Protein Atlas tissue consensus: at least 1 nTPM and 1% of the gene's highest tissue) in the tissue of the next cell population or region on the path, or in some brain tissue when none follows; failing paths are excluded and counted | §7.1 | Unbridged paths chained signalling findings from unrelated tissues, such as prolactin from the pituitary, and most stored statements state no tissue |

**v1.14, option B's plan** (`registry/review-b-plan-2026-10-11.json`, after `review-p5q-2026-10-09.json`). Written into
`registry/validation-v1.json`; built and measured by the P5p brief, registered by P5o:

| Change | Where | Why |
|---|---|---|
| Cause, treatment and control roles come from the C-facts and the registered controls; a drug's own fact outranks its class; every other start is unlabelled context; role drugs with a statement in the pool become starts | §6.1, §7.3 | The exploratory starts were chosen by DRD2 action: they include two cause-side negative controls and a treatment, and most carry no C-fact |
| Withdrawal-emergent akathisia after dopamine blockers counts as its own trigger class, beside D2 blockade; the shared drugs are disclosed with every G5 verdict | §7.3, Appendix C G5 | §13.2 names it a trigger class; otherwise the one-class slice could never pass G5 |
| Every start-to-target step is ENGAGEMENT_UNKNOWN in option B and G9 is UNASSESSABLE | §7.2 | No occupancy value has been extracted and the dose classes are open |
| Candidates are nodes; vectors come from reachability counted only with a path the engine would list; N1 keeps drug-to-target edges fixed; percentiles use the upper tail with ties against the candidate | §7.3, §7.4 | The engine has no validation layer yet, and the rules must be fixed before any null exists |
| G8 is reported, never a FAIL, while the C-facts hold only negative iron findings | Appendix C | The triple check left no positive iron fact to require |
| V-A on statements the panel already cleared is reported as a re-clearance rate, an upper bound | §8 V-A | The same panel judged them before |
| The comparator metadata is recorded as received on 2026-10-04 | §9, §15 | The "still owed" lines were stale |

**v1.15, after P5p's blinded build** (`registry/review-p5p-2026-10-11.json`; `registry/validation-amendment-1.json`, registered
with `validation-v1.json` by P5o):

| Change | Where | Why |
|---|---|---|
| A one-drug OTHER trigger class is reported but never counts for breadth (G5, shortlist) | §7.3, Appendix C G5 | Two D2 antagonists and a calcium channel blocker fell to OTHER through gaps in the start rule and ChEBI roles |
| N1 uses 519 networks and N2 1,000 permutations (from measured runtimes), with a 24-hour wall-time guard fixed in advance | §7.4 | The counts must be fixed before any null exists, and a rewired network may cost more than the timed one |
| V-A for database routes with no sentence (ChEMBL mechanisms, UniProt reactions) re-checks each statement against its live record | §8 V-A | The panel has no text to judge for them |

**v1.16, after the first registered run** (`registry/review-p5o-2026-10-12.json`). P5o's result stands unchanged:
no candidate, STOP on V-B only. Every candidate that cleared both nulls with two trigger classes was reached by a
cause-side control drug. SPEC.md is not edited between a registration and its run's check.

| Change | Where | Why |
|---|---|---|
| The stop line's V-B criterion is read with §8's own wording, a failure that cannot be fixed within budget. Before a new registration (P5n), with every other rule unchanged, the repair judges the never-judged statements for the missing links, and a targeted R3 reading (one registered query per link) covers the links judging cannot repair. If V-B still fails, the STOP stands | §8 V-B, V-F | `validation-v1.json` shortened the criterion. Most of the missing links' statements exist in the store but were never queued for judging. One link's only statement was judged INSUFFICIENT, and one step is absent from the current store |
| The control allowance (E_neg 0) and the absent engagement tier stay as registered | §7.2, §7.3 | The controls emptied the shortlist as designed. Relaxing them after seeing that would be tuning |
| The comparator stays sealed until P5n's results are committed | §9 | It is a one-shot holdout, and a stopped run with no candidate gives it little to compare |

**v1.17, the improvement loop** (`registry/rsi-v1.json`; maintainer direction 2026-10-13). The D2-slice registered result
stays parked. The map continues as method-layer improvement cycles, measured on development metrics and adopted or
rejected per cycle. Registered runs come only at milestones, against a renewable holdout.

| Change | Where | Why |
|---|---|---|
| Cycles may change extraction, resolution, readout mapping, engine code, tooling and briefs. They never touch or consult the evaluation layer (V-B, controls, C-facts, time slices, nulls, thresholds, bridge, gate, seats; the spent comparator) | §2, §8 | Optimizing against the registered tests would turn them into training targets |
| Development metrics are pipeline measures only: admit rate, database corroboration of newly admitted statements, regressions, and cost. No model-authored list of true links is ever a metric | §8 | The 2026-09-25 ruling keeps model-authored mechanism content out of the repo |
| A milestone registration uses a renewable holdout: literature first published after a cutoff fixed at that registration, plus the new-drug set | §8 V-D, §9 | The comparator is spent; fresh literature is a holdout that renews |

---

## Appendix A — statement record, example shape

```json
{
  "stmt_id": "S-<sha256 prefix>",
  "subject": {"id": "uniprot:O95622"},
  "relation": "NECESSARY_FOR",
  "object": {"id": "GO:0007195"},
  "sign": 0,
  "mechanism": {"via": null, "site": null},
  "context": {"species": "MOUSE", "system": "IN_VIVO", "preparation": "AC5 knockout", "region": "striatum", "cell_population": null, "compartment": null},
  "system_state": {"state": "GENERIC", "regimen": null},
  "timescale": {"onset": "UNKNOWN", "reversal": "NOT_APPLICABLE"},
  "quant": null,
  "polarity": "SUPPORTS",
  "evidence": {"pmid": "12223546", "published": "2002-09-15",
               "quote": "the signal cascade from D2 to AC was completely abolished in AC5(-/-)",
               "locus": "ABSTRACT", "verification": "V1"},
  "extraction": {"route": "R2|R3", "tool": "<name>", "tool_version": "<v>", "run_id": "<id>"},
  "panel": {"state": "<panel state>", "registration": "<registration id>"},
  "labels": {"tier": "T1", "source_class": "PRIMARY_PEER_REVIEWED", "epistemic": "OBSERVED",
             "provenance": "DIRECT", "claim_type": "FINDING", "model_system": "ANIMAL"},
  "side": "B"
}
```

The region is shown as free text only for readability. A real record resolves it to UBERON.

---

## Appendix B — relation vocabulary (v1 draft)

| Relation | Sign | Meaning | `graph/` relation at promotion |
|---|---|---|---|
| `BINDS` | 0 | Physical binding, no functional direction | `BINDS` |
| `AGONIZES` | + | Full agonist | `AGONIZES` |
| `PARTIAL_AGONIZES` | `STATE_DEPENDENT` | Partial agonist. Carries intrinsic activity where reported | needs schema extension |
| `ANTAGONIZES` | − | | `ANTAGONIZES` |
| `INVERSE_AGONIZES` | − | | `INVERSE_AGONIZES` |
| `MODULATES_POSITIVELY` / `_NEGATIVELY` | + / − | Allosteric | same |
| `INHIBITS_TRANSPORT` | − | Transporter blockade | `INHIBITS_TRANSPORT` |
| `ACTIVATES` / `INHIBITS` | + / − | Changes the object's activity | extension |
| `INCREASES_AMOUNT` / `DECREASES_AMOUNT` | + / − | Changes the object's level (e.g. cAMP) | extension |
| `PHOSPHORYLATES` / `DEPHOSPHORYLATES` | + / − on the site state | Site mandatory | extension |
| `CATALYZES_CONVERSION` | − substrate, + product | e.g. hydrolysis of cAMP | extension |
| `ACTIVE_FORM` (v1.2) | + / − | A protein state makes its own protein more or less active (subject `<protein>@<site>:<mod>`, object the protein) | extension |
| `FORMS_COMPLEX` | 0 | Complex or heteromer membership | extension |
| `TRANSLOCATES` | 0 | Location change | extension |
| `EXPRESSION_UP` / `EXPRESSION_DOWN` | + / − | Gene expression | `UPREGULATES` / `DOWNREGULATES` |
| `EXPRESSED_IN` | 0 | Present in a population or compartment | `EXPRESSED_IN` |
| `PROJECTS_TO` | 0 | Anatomical. Sign comes from the transmitter | `PROJECTS_TO` |
| `RELEASES` | + | Transmitter release into a region | extension |
| `EXCITES` / `INHIBITS_FIRING` | + / − | Effect on population activity | extension |
| `ADAPTS_UP` / `ADAPTS_DOWN` | + / − | Chronic exposure changes the object. `regimen` and `reversal` mandatory | extension |
| `NECESSARY_FOR` / `SUFFICIENT_FOR` | 0 | Loss or gain of function | same |
| `CONTRIBUTES_TO` | + | Into constructs only | `CONTRIBUTES_TO` |

---

## Appendix C — gates as queries (first drafts; P0 registers the final forms)

| Gate | Query against a candidate | PASS when |
|---|---|---|
| G1 Anticholinergic non-response | ACUTE-state paths from a single-dose IM anticholinergic | They do not reach the candidate with the treating sign. Oral chronic partial response is allowed (calibration nuance) |
| G2 Passive-motion relief | A registered sensorimotor feedback loop modulates the candidate's path to a construct | The loop reaches it with the treating sign. No loop statements → UNASSESSABLE (gap), not PASS |
| G3 Acute vs tardive | ACUTE paths (direct drug action) versus withdrawal-state paths (adaptations without the drug) | Opposite dependence on drug presence: acute relieved by removal, tardive worsened by removal and masked by rechallenge |
| G4 Subjective/motor dissociation | Paths to `c:subjective-restlessness` and to `c:objective-restless-movement` | They pass through at least partly separable node sets |
| G5 Trigger breadth | `E_cause` by trigger class | At least 2 classes (registered; 3 preferred) |
| G6 Onset window | Onset time scales on the candidate's ACUTE paths | Onset of WEEKS or faster |
| G7 Persistence (PREDICTED, weight 0) | Adaptation statements on causal paths with reversal ≥ MONTHS or UNKNOWN | Reported only; a failure is flagged, never a rejection |
| G8 Iron | An iron-handling statement path reaches the candidate within *h* hops | Present (association, either direction) |
| G9 Dose/occupancy | Engagement by dose class (§7.2) | Causal support does not fall as the dose class rises |
| G10 Separable from TD | Overlap with paths to the orofacial-dyskinesia construct | The candidate is not necessary for the TD construct's paths |
| G11 Separable from RLS | Overlap with paths to the restless-legs construct, including its circadian/at-rest features | The candidate is not necessary for the RLS construct's paths |
| Calibration | Treatment seeds | Each reachable with the treating sign. Presence only, never order |

---

## Appendix D — hosts the briefs will need (D8)

- `eutils.ncbi.nlm.nih.gov` — PubMed, publication dates, MeSH routing.
- `www.ebi.ac.uk` — Europe PMC REST (open-access full text), ChEMBL, OLS4, Complex Portal.
- `rest.uniprot.org` — isoforms, sites.
- `db.indra.bio` — INDRA DB REST.
- `omnipathdb.org` and `signor.uniroma2.it` — signed causal interactions.
- `www.guidetopharmacology.org` — affinities.
- `reactome.org` — pathway membership.
- `nlm.nih.gov` — MeSH files, which also close akagrid's BC-3.
- `lhncbc.nlm.nih.gov` — SemMedDB, after the licence (D6).
- OpenEvidence through its MCP — R3 only, under a box.
- `openrouter.ai` — the panel, under a box.

---

## Appendix E — worked examples

**B side: admitted.**
- Source: Lee et al. 2002 (PMID 12223546), mouse knockout.
- Quote: "the signal cascade from D2 to AC was completely abolished in AC5(-/-)".
- Statement: AC5 `NECESSARY_FOR` `GO:0007195`, as in Appendix A.
- The abstract never mentions akathisia, so the firewall keeps it on the B side.
- The same abstract reports that low-dose haloperidol and clozapine *increased* locomotion in these
  mice, partly through increased D1 receptor activation. That becomes a separate statement, ACUTE
  state, with its own context.

**C side: a fact to explain.**
- Source: Bleickardt et al. 2014 (PMID 24211858), non-human primates.
- Quote: "Treatment with both compounds produced significantly greater akathisia scores on the
  rating scale than vehicle treatment." The compounds are aripiprazole and the PDE10A inhibitor
  MP-10. An A2A antagonist reduced or reversed the behaviour.
- The abstract names akathisia, so it is C side: it is never traversed.
- It is a natural **closed-mode** question: which B-side paths connect PDE10A inhibition in MSNs to
  the motor and aversive constructs, and does A2A antagonism oppose them?
- Published in 2014, it is also **held out** for the 2011 time slice.

**R2 candidate: rejected.**
- A machine-read statement says PDE10A activates cAMP.
- Its sentence concerns lung-cancer cell lines (PMID 33658076).
- It is rejected on two grounds:
  - the sign contradicts the enzyme's curated biochemistry (R1, V3);
  - the context is out of scope for neural traversal.

---

## Appendix F — references (PMIDs verified against PubMed, 2026-10-04)

**Literature-based discovery**
- Swanson 1986, fish oil and Raynaud's — 3797213
- Swanson 1988, magnesium and migraine — 3075738
- DiGiacomo 1989, fish-oil RCT in Raynaud's — 2536517
- Yetisgen-Yildiz & Pratt 2009, LBD evaluation — 19124086
- Lv 2024, BIOINF-ABC+ — 39609506. One worked example; cited as an idea, not as validation.
- Santangelo 2025, MGMLink: template paths and path prioritisation — 40011529

**Machine reading and notation**
- Kilicoglu 2012, SemMedDB — 23044550
- Kilicoglu 2020, SemRep evaluation (strict 0.55 P / 0.34 R; relaxed 0.69 / 0.42) — 32410573
- Gyori 2017, INDRA — 29175850
- Le Novère 2009, SBGN — 19668183
- Mi 2015, SBGN Activity Flow — 26528563

**Disease maps**
- Fujita 2014, Parkinson's disease map — 23832570
- Mazein 2018, disease maps — 29872544
- Gawron 2016, MINERVA — 28725475

**Examples and seeds** (gate PMIDs are as cited in `akasynth/docs/PHENOTYPE-GATES.md`)
- Lee 2002 — 12223546
- Iwamoto 2003 — 12665504
- Bleickardt 2014 — 24211858
- Ferré 2021 — 33985651
- Ferré 2024 — 37864837
- Lipinski 1989, SSRI akathisia — 2549018
- Gerolymos 2024 — 38451521
- Baskak 2007 — 17502777
- Burke 1989 (G7) — 2567492

**Engagement**
- Meyer 2004, serotonin-transporter occupancy of five SSRIs ([11C]DASB PET) — 15121647
- Mamo 2007, aripiprazole D2, 5-HT2 and 5-HT1A occupancy (PET) — 17728427
