# Condition-graph schema `cond-1.0` — frozen 2026-10-14, before the first condition ask

**HYPOTHESIS LANE — mechanism research only; not evidence; not treatment guidance. Nothing here is a reason
for any person to start, stop, or change a medication.**

One OpenEvidence **Snow** graph per condition, built so condition graphs and the 241 compound graphs
(`../graphs2/`) join by ontology identity. Prompt: `CONDITION_PROMPT.txt` (≤ 6,000 characters filled).
Validator: `../tools/parse-condition.mjs`. Runner: `../tools/conditions.mjs`. Condition list: `conditions.json`.
Anchors: `ANCHORS.json` (MONDO/HPO checked against EBI OLS4).

## How it was decided (3 Snow consults, banked verbatim in `consults/`)

| consult | article id | asked | what it decided |
|---|---|---|---|
| c1 condition schema | `<id>` | 2026-10-14 20:58Z | **Design B′, not the inverted design A** from IDEAS.md §4B |
| c2 states and dimensions | `<id>` | 20:58Z | state vocabulary per disorder; separate phenomenology and chronicity; five evidence states |
| c3 ontology anchors and family | `<id>` | 20:59Z | EPS family list; umbrella graph only as a relation layer; RLS as a mimic, not a family member |

**Why B′ and not the inverted layers (c1, and my own check):** in the inverted design the D2 receptor
sits at L7 in a condition graph and at L2 in a compound graph. Once the two join on `UniProt:P14416`,
one node carries two layers, the monotone edge rule breaks, and no validator or viewer code can be
shared. In B′ every node keeps the layer its kind has in the compound schema, so a join is identity
only and the existing viewer draws condition graphs unchanged. The condition sits at L10 with
`focus:true`, and drugs sit at L0. This is a change from the handoff's sketch (which inverted the layers), adopted on
the consult's argument.

## Layers (identical integers to the compound schema)

0 drugs / classes / exposures (causative and treating) · 1 metabolites · 2 molecular targets ·
3 transducers · 4 messengers / ions / transmitter levels · 5 kinases / effectors · 6 transcription ·
7 cellular process · 8 cell / tissue / circuit · 9 phenotype and phenotype domains · 10 condition,
subtypes, biomarkers, rating scales. **Meta planes, `layer: null`:** `risk_factor`, `hypothesis` —
exempt from the monotone edge rule (drawn in their own lane in the viewer).

## Node kinds and edge types

- Kinds: the compound kinds minus formulation chains, plus `condition` (exactly one, `focus:true`),
  `condition_subtype`, `biomarker` (`modality`), `clinical_measure` (the scale), `risk_factor`,
  `hypothesis` (`status`, `summary`).
- Edge types: the compound pharmacology set plus clinical `induces +1`, `predisposes +1`,
  `protects_against −1`; measurement `measured_by 0`, `increased_in +1`, `decreased_in −1`,
  `associated_with 0`, `has_phenotype 0`; taxonomy `subtype_of 0`, `differential_of 0`,
  `comorbid_with 0`; hypotheses `supports +1`, `contradicts −1`, `competes_with 0`, `subsumes 0`.
- Field names stay those of the compound schema (`source`/`target`/`type`), not c1's `src`/`dst`, so
  the parser, citation checker and viewer are shared.

## Evidence

- Grades: E1–E6 as in compound graphs, plus a parallel observational axis **O1** meta-analysis of
  observational studies / large cohort · **O2** case-control · **O3** cross-sectional / registry ·
  **O4** pharmacovigilance disproportionality (signal, not causality) · **O5** case report / series.
  E1–E4 and O1–O5 require a citation `{"id","title","year"}` with the exact title.
- `evidence.status`: established · supported · contested · refuted. **Hypothesis gating** (validator
  error): an edge that carries a `hypothesis_id` of a non-established hypothesis may not be
  `established`. Competing accounts are linked by `competes_with`; findings attach to hypotheses by
  `supports` / `contradicts`, never to the condition as fact.
- `searched_not_found` at graph level records what was looked for and not found (c2: absence of
  evidence must never read as evidence of absence).

## Join keys (c1 §3, applied mechanically after parsing, never by Snow)

- Same normalized CURIE within the same kind: UniProt↔UniProt for proteins, HGNC↔HGNC for genes (a
  gene never joins a protein), MONDO for conditions, HPO for signs (MONDO and HPO are linked, not
  joined), ChEBI/PubChem **parent** for drugs (salts are xrefs).
- L0 drug nodes are matched to vendor-map items by name, alias and PubChem id; a match writes the
  item id into `xrefs.vendor_map` — the compound↔condition join the handoff asks for. Labels alone
  never join mechanism nodes.

## State vocabulary (c2) — used by the condition subtypes and by the akathisia v2.1 records

| disorder | states the literature supports |
|---|---|
| akathisia | acute · tardive (defined by paradoxical response to dose change, not timing alone) · withdrawal (emerging within ~2 weeks of reduction/stop, may persist) · chronic (> 3 months, **whether or not** the drug continues — Sachdev) |
| tardive dyskinesia | Schooler–Kane course categories; withdrawal-emergent dyskinesia (transitional) |
| drug-induced parkinsonism | active / resolving; contested tardive or persistent form (often unmasked Parkinson disease) |
| drug-induced dystonia | acute · tardive |

Subjective-only akathisia and pseudoakathisia are a phenomenology axis, not states.

## Caps

≤ 8 nodes per layer (12 for L0 and L10), ≤ 6 hypothesis and ≤ 8 risk_factor nodes, ≤ 40 nodes,
≤ 60 edges; the rest in `overflow`. Tiers primary / secondary / minor.

## The condition set of this pass (`conditions.json`) and spend

Six graphs: drug-induced akathisia (umbrella; acute/tardive/withdrawal/chronic as subtypes) · tardive
dyskinesia and the tardive syndromes · drug-induced parkinsonism (rabbit syndrome as a subtype, per c3)
· drug-induced dystonia (acute + tardive) · the EPS family as a **relation graph** (c3: worth having
only for cross-condition edges) · restless legs syndrome (the closest differential, per c3 a mimic
node, mapped for its shared and distinct mechanisms). Neuroleptic malignant syndrome appears only as a
subtype in the family graph; its own graph is not in this pass.

Each condition is asked **twice in independent fresh threads (r1, r2)**: a single Snow run is one
sample (two runs of one prompt have shared only 22% of references). Total cap 15 condition asks,
retries included (`--max-asks 15`). `conditions2/` holds the r1 ∪ r2 union with r2-only elements
marked; agreement between runs is **model consistency, never truth**, and single-run elements stay
visible.
