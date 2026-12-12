# Akathisia Treatment Discovery System — Full Project Specification

---

## 1. What This Is

A social media pharmacovigilance and treatment discovery system for akathisia, built on three integrated components: patient narrative extraction from online communities, literature/mechanism annotation, and compound/pathway exploration. The system scrapes, structures, and cross-references patient-reported treatment data against the published literature to surface treatment signals the clinical trial pipeline has never captured.

The formal evidence base is thin. The largest network meta-analysis (JAMA Network Open, 2024) included 15 trials with 492 total participants. A 2026 Schizophrenia Bulletin meta-analysis found 19 trials with 661 participants, with confidence rated low to very low across the board. No trials have examined dose reduction or antipsychotic switching — the consensus first-line intervention. Akathisia affects 14–35% of patients on antipsychotics. The patient community has run thousands of uncontrolled n-of-1 experiments across supplements, drugs, dosing strategies, and combinations. That data is trapped in forum posts with no systematic aggregation.

---

## 2. Data Assets

### 2.1 Primary Patient Narrative Sources

**Facebook — a Facebook support group**

- Full file: ~156 MB, ~9,700 posts
- Sample analyzed: 1,005 posts, 4,899 comments
- Date range: May 2016 – December 2025 (~9.5 years)
- 1,726 unique users (512 post authors, 1,460 comment authors)
- 71 users with 3+ posts (temporal sequence mining candidates; top poster: 42 posts)
- 595 posts with substantial content (>200 chars)
- Schema: post_id, content, url, reactionsCount, shareCount, commentCount, author (name, id, url), createdAt (unix timestamp), comments (nested with children, depth, own author/timestamp/reactions)
- Most treatment data is in the comments, not top-level posts (~70% of unique users are comment-only authors)

**Reddit — Akathisia + health subreddits**

- Subreddits: r/Akathisia, r/Nootropics, r/NooTopics, r/NootropicsDepot, r/Supplements, r/Biohackers
- Query: akathisia-related posts
- Reddit's public user history enables stronger temporal sequence mining than Facebook
- Upvote/downvote provides crowd-validated quality signal
- Cross-subreddit posting behavior gives multi-community treatment data

### 2.2 Domain Knowledge Sources

**Direct akathisia literature**

- Loonen & Stahl 2011, network meta-analyses (Gerolymos 2024, Furukawa 2026), and dozens more
- Core reference set for validation gates and evidence tiering
- Does NOT include broader dopamine literature — OpenEvidence already covers that

**ADXS.org (full site scrape)**

- Two versions: clean (references removed) and annotated (references preserved)
- Most comprehensive clinical reference for akathisia pathophysiology, pharmacology, subtypes, treatment
- Use: domain knowledge injection for entity normalization, drug-symptom ontology, mechanism reference, ground truth validation

**OpenEvidence-generated QA pairs**

- Programmatically generated queries fed to OE, producing literature-grounded answers with citations
- Captures the "adjacent possible" — compounds and mechanisms one logical step from known akathisia treatments but not yet connected
- Moves past retrospective patient mining into prospective mechanism-based hypothesis generation
- Built in parallel with the patient data pipeline; becomes the literature backbone of the RAG system

### 2.3 Deferred Assets (not in initial build)

- **Patents (PatSnap):** pharmaceutical/commercial landscape mapping. Useful for grant applications and identifying gaps between commercial interest and patient-reported efficacy. Not needed for core product.
- **Legal results (judyrecords.com):** litigation-drug cross-reference. Secondary priority.
- **SEO keywords (keywordtool.io):** possibly useful for entity normalization (what patients actually search for). Low priority.

---

## 3. Multi-Agent Architecture

Three agents operating as a feedback loop. The critical constraint (from OE review): mechanism never upgrades confidence on an empirical signal. Each agent's role is strictly bounded.

### Agent A — Patient Narrative Extraction

Owns: the structured knowledge graph derived from forum data. Surfaces treatment signals with denominators, negative reports, causative-drug-on-board status, and temporal phenotype labels.

Delivers: "47 users with evaluable mentions report magnesium; 31 positive, 8 negative, 8 indeterminate. 12 of the positive reports co-administered B6. 8 reports of failure had an SSRI still on board. 6 of the 31 positive reports are tagged CONFOUNDED_BY_DECHALLENGE."

Does not deliver: effect sizes, response rates, comparative efficacy, or mechanism.

### Agent B — Literature / Mechanism Annotator

Owns: the literature corpus (direct akathisia papers + OE-generated QA pairs + ADXS reference). Receives signals from Agent A and attaches mechanistic hypotheses and evidence tiers.

Delivers: "B6 evidence tier: T1 (two NMAs, very low confidence). Mechanism per literature: GAD cofactor for GABA synthesis, correction of dopamine imbalance, free radical scavenging. Note: the akathisia literature attributes B6's effect primarily to dopamine imbalance correction, not GAD-mediated GABA synthesis."

Hard constraint: Agent B annotates. It never modifies the empirical signal's confidence score. A plausible receptor-level story can be constructed for nearly any compound-outcome pair — mechanism is metadata, not evidence.

### Agent C — Compound / Pathway Explorer

Owns: pathway databases, OE-generated mechanism queries. Receives validated signals from A+B and searches for mechanistically adjacent compounds.

Delivers: "Given the GAD + NMDA signal, compounds hitting similar targets include taurine (low-potency partial GABA-A agonist, EC₅₀ 116 µM vs 3.7 µM for GABA; oral CNS bioavailability unestablished; evidence tier: T5, no human akathisia data)."

Hard constraint: every candidate carries an immutable evidence tier. Tier is never promotable by forum frequency or mechanistic argument. Tier and forum-frequency rank are displayed as separate columns, never merged.

### Orchestration Layer

Routes queries between agents and recognizes when a finding from one should trigger a search in another. The intelligence is in the routing, not in the individual agents. Each agent exposes its knowledge graph as a tool (MCP server) that the others query.

The loop: A surfaces signal → B annotates mechanism and tier → C extends to adjacent compounds → A checks whether anyone in the patient data tried the extension → B annotates the extension's evidence tier → output is the convergence.

What the loop cannot do: upgrade a T5 candidate to T3 because forum mentions appeared, or upgrade a forum signal because mechanism is plausible.

---

## 4. Architectural Constraints (from OE Review)

### 4.1 Constraints That Changed the Design

**Mechanism does not corroborate an observational signal.** A plausible receptor-level story can be constructed for nearly any compound-outcome pair. Agent B attaches mechanistic hypotheses and evidence tiers but never alters the confidence of the empirical signal. This was the central flaw OE identified in the original description.

**Pipeline parameters are versioned and locked before analytic runs.** "Modify effectiveness signals in real time" was sloppy language. What is permissible: modifying NER thresholds, entity normalization rules, classification boundaries during development. What is not: adjusting signal-generating parameters toward a desired output during analysis. Analysis plans are pre-specified. All parameter changes are logged and versioned.

**Denominators and negative reports are mandatory.** Forum data has massive survivorship bias — people who improve post more recovery narratives than those who tried something and it didn't work. Agent A must actively extract "tried X, didn't help" with equal weight. Every intervention report includes: mentions, evaluable mentions, positive, negative, neutral, indeterminate.

**Acute vs. tardive classification is a required covariate.** Phenomenologically identical but opposite in drug response. A patient still on the offending drug who reports improvement from magnesium is a fundamentally different data point than a patient years off the drug. The knowledge graph encodes this or the signals are uninterpretable.

**Concurrent causative-drug status is a required field.** A response occurring while the offending drug was being tapered is not attributable to the intervention alone. Tagged CONFOUNDED_BY_DECHALLENGE.

### 4.2 What the System Cannot Claim

| Claim type | Why blocked |
|---|---|
| Incidence or response rate | No denominator; responder self-selection; silent non-reporters |
| Comparative efficacy between agents | Confounded by indication, severity, concurrent causative drug, spontaneous acute remission |
| Receptor- or subunit-level mechanism | Not identifiable from behavioral text; field-level pathophysiology unresolved |
| Signal from small subsets | ≥500 reports for a bounded subset, ≥5,000 for unbounded/pooled subsets |

### 4.3 Confounders Modeled as a Pre-Specified DAG

- Responder self-selection and survivorship
- Spontaneous remission of acute akathisia (regression to the mean)
- Concurrent causative-drug exposure or taper
- Notoriety bias (media/forum attention spikes over the decade)
- Duplicate accounts, cross-posting, quoted text violating report independence
- Confounding by indication, comedication, age, sex
- Masking (dominant drug/event suppresses other signals)
- Misclassification via imprecise event retrieval (restlessness ≠ akathisia)

---

## 5. NLP Pipeline — Extraction Layers

### 5.1 Named Entity Recognition (NER)

Custom-trained on akathisia community vocabulary. Base: scispaCy / BioBERT / UmlsBERT-Clinical, fine-tuned on annotated subset.

**Entities:**

- Intervention (drug name, supplement, non-pharmacological strategy)
- Dose (amount, unit, frequency)
- Form (e.g., "magnesium glycinate" vs "mag oxide")
- Duration
- Outcome (self-reported effect, direction of change, durability)
- Timeline (onset of effect, latency from exposure)
- Causative agent (what caused the akathisia)
- Causative agent status at time of intervention (ongoing / reduced / stopped / unknown)
- Akathisia subtype signals (temporal anchors for phenotype classifier)

**Entity normalization:** "Mag glycinate," "magnesium bisglycinate," "chelated magnesium" → single canonical form. RxNorm for drugs, custom ontology for supplements. Map lay language to UMLS/MedDRA.

### 5.2 Relation Extraction

Transformer-based, fine-tuned on annotated subset. Critical relations:

- Intervention → Outcome (what did what)
- Intervention → Intervention (co-treatments, sequences, replacements)
- Causative agent → Akathisia onset
- Conditional dependencies ("B6 helped but only after I dropped the SSRI")
- Temporal ordering within a user's narrative

### 5.3 Outcome Classification

Domain-specific classifier. Not standard sentiment analysis.

**Classes:** Resolved, significantly improved, partially improved, no effect, worsened, intolerable side effect, unclear/mixed.

### 5.4 Topic Modeling (Unsupervised)

LDA or BERTopic for unsupervised discovery of treatment clusters, symptom clusters, and temporal patterns not anticipated by supervised extraction.

### 5.5 Temporal Sequence Mining

Highest-value component. Extracts treatment arcs across a user's post history.

A single post is low-value. A user's post history over months — tried propranolol → failed → added magnesium → partial response → switched to B6 → resolved — is a structured n-of-1 trial in natural language. Extracted across hundreds of users, this provides treatment sequence comparisons no existing trial has captured.

The dose-reduction/switch question is where this dataset has genuine comparative advantage — consensus first-line intervention with zero trial evidence, and forum timelines contain exactly the taper-and-outcome sequences that trials never collected.

---

## 6. Temporal Phenotype Classifier

### 6.1 Unit of Analysis

**Primary unit: the user-timeline** (all posts by a pseudonymous author, ordered, with extracted exposure and symptom events). Post-level classification is an intermediate representation only and is never released as a phenotype label.

Single posts cannot distinguish acute from tardive. The discriminating variable is direction of symptom change on dechallenge, which requires timeline-level data.

### 6.2 Label Set

| Label | Decision Rule (Timeline Level) |
|---|---|
| ACUTE | Onset ≤4 weeks of initiation or dose increase of a causative agent, AND improvement on dechallenge/dose reduction OR worsening on dose increase |
| WITHDRAWAL | Onset temporally locked to discontinuation or dose reduction, time-limited course |
| TARDIVE | Onset after prolonged exposure (months+), AND worsening or emergence on dechallenge/dose reduction |
| CHRONIC | Symptoms persist after causative agent fully withdrawn, beyond the withdrawal window; may co-code with TARDIVE |
| SECONDARY_NON_DRUG | Restlessness attributed to Parkinson's disease, iron deficiency, or another non-drug cause |
| NOT_AKATHISIA | Better explained by anxiety, mania, psychotic agitation, ADHD, delirium, substance effects, or restless legs |
| UNCLASSIFIABLE | Insufficient temporal data — expected to be the majority label (55–80%) |

ACUTE and TARDIVE are mutually exclusive. Direction-of-response on drug removal is the single discriminating variable. If a post lacks it, the label is UNCLASSIFIABLE. Guessing inverts treatment implications.

**Sub-phenotype flags** (non-exclusive, no hierarchy): sensory/urge-predominant, dysphoria-predominant, suicidality-associated, nocturnal-predominant, remote-exposure-persistent, comorbid drug-induced parkinsonism.

### 6.3 Feature Set

**Timeline-anchored temporal features (highest weight):**

- latency_days — symptom onset minus exposure start
- latency_confidence — explicit date / relative expression / inferred from timestamps
- dechallenge_occurred, dechallenge_type (stop / taper / dose reduction / switch)
- dechallenge_direction — improved / worsened / unchanged / mixed (the single most informative feature)
- rechallenge_occurred, rechallenge_direction (rare, highest-value, flag for manual review)
- dose_increase_direction
- exposure_duration_before_onset
- time_since_last_exposure

**Exposure features:**

- Causative agent class with potency tier
- Anticholinergic reduction event flag (akathisia can follow anticholinergic reduction — distinct trigger, easily misread)
- Concurrent-exposure vector at each symptom timepoint
- Depot/long-acting formulation flag (breaks naive dechallenge timing)
- Polypharmacy count, cross-taper flag

**Phenomenology features (screening only, not phenotyping):**

- Inner restlessness/urge, motor descriptors (pacing, rocking, weight-shifting, leg-swinging)
- relief_partial_only — discriminates from RLS
- passive_motion_relief (car passenger) — relatively specific
- qualitatively_distinct_from_prior_anxiety — high-value NOT_AKATHISIA discriminator
- Dysphoria, irritability, suicidality
- dose_increase_after_misattribution — restlessness read as psychosis → dose increased → worsening. Flag as harm event.

**Severity mapping (BAS-Barnes-aligned, not "BARS" which is ambiguous):**

Three ordinal domains extracted separately, never collapsed:
- objective_restlessness (0–3)
- subjective_awareness (0–3)
- subjective_distress (0–3)
- global_severity (0–5), only if supported

Emit NOT_ASSESSABLE per domain rather than imputing. Label all downstream use as text-derived ordinal proxy, not clinician rating.

### 6.4 Labeling Rubric (Human Annotators)

**Pass 1 — Eligibility.** First-person account of akathisia-compatible experience? Exclude commentary, caregiver reports (code separately), quoted material. Apply NOT_AKATHISIA screen.

**Pass 2 — Anchor extraction.** Record with verbatim span offsets and resolvability grade: exposure start, symptom onset, every dose change, every dechallenge, and direction of change after each. If direction is not stated, mark NOT_STATED. Annotators may not infer direction from patient's overall sentiment about the drug.

**Pass 3 — Phenotype assignment.** Apply label rules mechanically. Assign UNCLASSIFIABLE whenever an anchor is NOT_STATED. Record annotator confidence separately.

**Adjudication.** Two independent annotators plus clinician adjudicator on disagreements. Report Cohen's/Krippendorff's κ per label. Report ACUTE vs TARDIVE pairwise κ separately — pooled κ inflated by easy UNCLASSIFIABLE agreement.

**Hard rule:** No label may be assigned based on which treatment the patient reported helping. Treatment response is an outcome variable. Using it as a phenotype feature creates circularity.

### 6.5 Expected Class Distribution

| Label | Expected Share | Basis |
|---|---|---|
| UNCLASSIFIABLE | 55–80% | Dechallenge direction and latency jointly required, rarely both narrated |
| ACUTE | 10–25% | Most common clinical presentation |
| CHRONIC / TARDIVE | 5–15% combined | Forum populations over-represent persistent, treatment-resistant cases |
| WITHDRAWAL | 3–10% | Distinct but frequently conflated with tardive in narratives |
| NOT_AKATHISIA | 10–25% of screened | Restlessness is nonspecific |

**Known distortions:** Forum populations are enriched for tardive/chronic/severe cases (acute resolves → patient stops posting). Weight by unique timeline, never by post count. Antiemetic-induced cases are systematically under-labeled (4–6 month diagnostic delay).

### 6.6 Modeling Approach

Rule-first, model-second. The label decision rules are deterministic given extracted anchors. The learned component's job is anchor extraction, not phenotype assignment. Keeps the phenotype auditable.

- Anchor extraction: transformer NER/relation extraction, pretrained on clinical/consumer text
- Class imbalance: do not oversample ACUTE/TARDIVE. Imbalance is informative. Use class-weighted loss for anchor extraction only
- Calibration required: report expected calibration error for ACUTE vs TARDIVE (overconfident classifier produces opposite treatment implications)
- Abstention: tune operating point for high precision on ACUTE and TARDIVE at cost of recall. UNCLASSIFIABLE is the safe default

### 6.7 Classifier Evaluation

- Held-out double-annotated timeline set; per-class metrics and κ
- **Ablation (critical):** train a phenomenology-only variant (no temporal anchors). Its ACUTE vs TARDIVE performance should approach chance. If it doesn't, the model is exploiting a corpus artifact (era effects, drug-name leakage, forum sub-community), and full model performance is not attributable to real temporal reasoning
- Negative-control exposure: insert a drug with no akathisia relationship; no phenotype signal should emerge
- Temporal holdout: train on years 1–7, test on years 8–10
- Downstream gate: phenotype labels released to treatment-signal layer only if ACUTE/TARDIVE precision exceeds a pre-registered threshold

---

## 7. Evidence Tiering

Every intervention candidate carries an immutable tier derived from external literature, assigned independently of forum frequency.

| Tier | Definition | Examples |
|---|---|---|
| T1 | RCT / meta-analytic evidence in akathisia | Propranolol, mirtazapine, benzodiazepines, vitamin B6 |
| T2 | Consensus/expert practice, no trial support | Dose reduction, switching, discontinuation of inciting agent |
| T3 | Human observational or small-series only | Gabapentinoids, clonidine, amantadine, cyproheptadine |
| T4 | Animal or in vitro only | — |
| T5 | Mechanistic inference only, no human akathisia data | Taurine, magnesium (for akathisia specifically) |

A candidate may never be promoted between tiers by forum frequency or by mechanistic argument. Tier and forum-frequency rank are displayed as two separate columns, never merged into one score.

---

## 8. Validation Gates — All Must Pass Before Output Release

**Gate 1 — Human annotation benchmark.** Per-entity accuracy against held-out double-annotated set. Inter-annotator agreement reported.

**Gate 2 — Known-positive recovery.** The pipeline must independently rank propranolol, mirtazapine, benzodiazepines, and vitamin B6 into its top candidates from patient data alone, before any novel candidate is reported. Failure = pipeline not calibrated.

**Gate 3 — Known-negative rejection (sharpest test).** Anticholinergics must NOT surface as effective for akathisia. They are effective for drug-induced parkinsonism and are a classic clinical error when applied to akathisia. If they rank high, the pipeline is measuring what patients were prescribed, not what worked. This error is undetectable from internal metrics alone.

**Gate 4 — Phenotype adjudication.** Clinician review of random sample of ACUTE/TARDIVE assignments, with dechallenge-direction rule as ground truth.

**Gate 5 — Negative-control exposure.** Insert a drug with no plausible akathisia relationship. It must not produce a signal.

**Gate 6 — External concordance.** Compare treatment-pattern estimates against published observational ranges.

**Gate 7 — Phenomenology ablation.** Phenomenology-only classifier must not separate ACUTE from TARDIVE above chance.

---

## 9. Mandatory Refusal Conditions

Emit INSUFFICIENT rather than an answer when:

- Temporal data cannot distinguish acute from tardive, and the question depends on that distinction
- The only support for a candidate is mechanistic adjacency (T5) with no patient data
- Subgroup n falls below minimum-size thresholds
- The user requests an effect size, response rate, or receptor-level mechanism from this corpus

---

## 10. Deliverables Worth Building For

1. **Phenotype-labeled corpus** with acute/withdrawal/tardive/chronic assignment, per-timeline confidence, and BAS-Barnes-mappable severity components

2. **Causality-graded exposure ledger** per user-timeline using both WHO-UMC and Naranjo logic (κ 0.14–0.45 between systems; report both plus disagreement)

3. **Rank-ordered intervention candidates** with evidence tier and hard separation between "frequently mentioned" and "plausibly effective"

4. **Dose-reduction/switch analysis** — the one question with zero trial coverage but consensus first-line status, and which forum timelines actually contain

5. **Negative/harm signal set** — worsening, akathisia-induced suicidality, misattribution-to-psychosis with subsequent dose escalation. Highest-yield safety output; a "treatment discovery" framing will systematically underweight this

---

## 11. Product — Website and MCP

### 11.1 Patient-Facing Layer

"I have akathisia from Abilify, I've tried propranolol and it partially helped, what else should I try."

System pulls from the knowledge graph (patient-reported outcomes with denominators), cross-references against literature layer (mechanism, safety, interactions, evidence tier), and returns ranked suggestions with evidence quality tags. Tags are explicit: "reported by N users (M positive, K negative), evidence tier T1/T2/T3/T4/T5, mechanistic rationale: [annotation]." Clean UI, no jargon, actionable.

Phenotype-aware: system asks enough to classify (what caused it, how long ago, still on the drug, what happened when dose changed) and routes to the appropriate treatment logic. Does not give tardive-appropriate advice to an acute case or vice versa.

### 11.2 Researcher / Clinician Layer

Full knowledge graph access. Filter by causative agent, akathisia subtype, treatment class, outcome. Visualize treatment sequence networks. Export structured data. Publication-ready output with denominator reporting and confounder documentation.

### 11.3 MCP Server / Open API

Other LLMs and tools query the dataset programmatically. The knowledge graph is a public good. Anyone building clinical decision support, pharmacovigilance systems, or patient-facing apps can plug in. Open-sourcing the MCP makes the project infrastructure, not just an application.

---

## 12. Build Order

### Phase 1 — Core Pipeline (Facebook only)

- Data cleaning, preprocessing, timeline assembly
- Annotate 200–300 post subset (stratified by treatment density, engagement, temporal spread)
- Train and evaluate NER, relation extraction, outcome classification
- Run validation gates 1–3
- Build minimal queryable interface (CLI or notebook)
- Validate extracted signals against domain knowledge and literature

### Phase 2 — Phenotype Classifier

- Implement temporal phenotype classifier per specification
- Run gates 4, 5, 7
- Release phenotype labels to treatment-signal layer only if precision thresholds met

### Phase 3 — Integration

- Layer in Reddit data
- Integrate direct akathisia literature as Agent B's reference corpus
- Build OE-generated QA pairs in parallel (Agent C's backbone)
- Cross-reference patient signals against literature annotations

### Phase 4 — Product

- Website with patient-facing and researcher layers
- MCP server for external access
- Gate 6 (external concordance) before public release

### Phase 5 — Extension

- Patent/legal cross-referencing (if useful after core is proven)
- Academic partnership for pragmatic trials testing top signals
- Continuous ingestion of new forum posts

---

## 13. What OE Stress-Testing Revealed

Three rounds of OE queries tested the architecture against the akathisia literature. Key findings that changed the design:

**Round 1 — Architecture plausibility.** OE confirmed the social media pharmacovigilance methodology is validated (Dong 2025, Audeh 2020, van Stekelenborg 2019) but identified the central flaw: Agent B was described as returning "confidence upgrades" based on mechanistic plausibility. Mechanism does not corroborate observational signals. Fix: Agent B annotates, never modifies confidence.

Additional corrections: taurine's GABA-A agonism is weaker than stated (EC₅₀ 116 µM vs 3.7 µM for GABA). Magnesium/NMDA is basic physiology, not an established therapeutic mechanism for akathisia. The SSRI-on-board failure is both a confounder AND a potential mechanistic explanation — observational data cannot distinguish them.

**Round 2 — Subunit-level resolution.** OE demonstrated that receptor-subunit hierarchies are not identifiable from patient narratives. Every compound is polypharmacologic and phenotype descriptors are nonspecific. A sandbox agent team would produce subunit rankings that look mechanistic but are actually restatements of which compounds the forum population happened to try, dressed in receptor vocabulary. No human akathisia subunit data exists.

Additionally flagged: the acute/tardive distinction is the most clinically consequential variable and the one the system is most likely to miss. Dopamine augmentation helping a remote-exposure case suggests low-dopamine-tone physiology (like Parkinson's akathisia), not tardive supersensitivity — the system must handle this distinction or it will generate opposite treatment recommendations.

**Round 3 — Achievable deliverables.** OE specified the five concrete deliverables the pipeline can actually produce (phenotype-labeled corpus, causality-graded ledger, ranked candidates with evidence tiers, dose-reduction/switch analysis, negative/harm signal set) and produced a SKILL.md-format specification for the extraction layer. Also specified the temporal-phenotype classifier with the critical ablation test: a phenomenology-only model that separates ACUTE from TARDIVE is by definition detecting corpus artifacts, not phenotype.

The key insight across all three rounds: the system's value is in the patient data extraction done rigorously, not in the mechanism-chasing. The literature/mechanism layer is essential as annotation and context, but the moment it starts generating confidence in empirical signals, the system produces artifacts that look like knowledge but aren't.
