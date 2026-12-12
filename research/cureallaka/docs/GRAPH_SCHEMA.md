# Graph Schema

The shared substrate. Both products read and write here — see `DISCOVERY_LAB.md` §2.

Format is **markdown + YAML frontmatter**, one file per node, one file per edge. Reasons: git
diffs are meaningful, humans can read it without tooling, Obsidian/Quartz render it as a navigable
graph for free, and every agent already speaks markdown. There is no database to migrate when the
schema changes — there is a validator and a `schema_version` field.

Nothing here is queried by full-text search. Everything load-bearing lives in frontmatter.

---

## 1. Layout

```
graph/
├── phenotypes/        observable clinical features (the thing being explained)
├── predispositions/   host factors that modulate risk — the corpus-fed layer
├── circuits/          brain regions, nuclei, projections
├── celltypes/
├── receptors/
├── pathways/          intracellular signalling, metabolic
├── mechanisms/        named causal chains (composite nodes)
├── compounds/
├── combinations/      multi-agent strategies — first-class, not a compound attribute
├── hypotheses/        competing explanatory models
├── experiments/       proposed discriminating tests
├── observations/      atomic data points, literature- or corpus-derived
├── edges/             ← every relation, one file each
└── _templates/
```

`edges/` is flat, filename = edge id (`E-000123.md`). Do not nest it; traversal reads all edges
into memory and directory structure would only invite a taxonomy argument.

---

## 2. Node frontmatter

Required on every node:

```yaml
---
id: compound/pimavanserin        # type/slug — matches path, unique, stable, never renamed
type: compound
schema_version: 1
title: Pimavanserin
aliases: [ACP-103, Nuplazid]
status: active                   # active | deprecated | merged
created: 2026-08-18
last_review: 2026-08-18
reviewed_by: []                  # role ids that have adversarially reviewed this node
---
```

Body is free-form markdown for humans, plus a required `## Open questions` section. Claims in the
body are **not authoritative** — if it is not an edge, it is not in the graph. The body is a
reading surface, not a data store. This is enforced by convention, not script; the validator warns
if a node body contains citation-like strings that appear in no edge.

### Type-specific required fields

**`compound`** — the axis distinction that combination strategy depends on:

```yaml
kinetic_class: neuromodulatory   # acute | neuromodulatory | both | unknown
onset_timescale: weeks           # minutes | hours | days | weeks | months | unknown
reversibility: reversible        # reversible | persistent | unknown
taper_context: untested          # helpful | harmful | untested | contraindicated
approval_status: approved_other_indication
external_ids:
  chembl: CHEMBL2111101
  pubchem_cid: 10071196
  drugbank: DB05316
```

`kinetic_class` is not cosmetic. An acute agent suppresses the phenotype now; a neuromodulatory
agent shifts the baseline over weeks and leaves the patient exposed in the interim. Most of the
population this project serves is mid-taper or multi-morbid, where that gap *is* the clinical
problem. Queries and combination scoring both key off this field, so `unknown` is a real answer
and must not be guessed.

`taper_context` exists because "works in stable patients on a fixed dose" and "works in someone
coming off the causative drug" are different claims, and the literature almost never separates
them (see CLAUDE.md constraint 4).

**`predisposition`** — the layer the patient corpus is uniquely able to populate:

```yaml
predisposition_kind: comorbidity  # comorbidity | genetic | metabolic | demographic | exposure | unknown
corpus_signal:
  n_reports: 0
  denominator: 0                  # mandatory — see CLAUDE.md constraint 2
  extraction_run: null
literature_support: none          # none | thin | moderate | strong
```

`literature_support: none` combined with a real `corpus_signal` is the most interesting state in
the graph, not an error. It is the case where the corpus knows something the literature has not
written down yet. It is also the case most likely to be an artefact of who posts in support groups
— so it routes straight to the Statistician role for selection-bias assessment before it can
support a hypothesis.

**`hypothesis`**:

```yaml
hypothesis_id: H-0001
competes_with: [hypotheses/H-0002]
explains: [phenotypes/subjective-restlessness]
status: exploratory              # exploratory | contested | supported | falsified | superseded
falsified_by: null
```

Hypotheses are never deleted. `falsified` is a status, and a falsified hypothesis with a clean
record of *why* is worth more than a quietly removed one.

**`combination`**:

```yaml
members: [compounds/x, compounds/y]
rationale_kind: temporal_bridge  # temporal_bridge | mechanistic_complement | tolerability_offset
timing: sequential               # concurrent | sequential | staggered
interaction_flags: [UNASSESSED]
```

**`experiment`** (optional field, added 2026-09-26): `tests: [hypothesis/<slug>, …]` names the
hypotheses the experiment discriminates. Gate 0 errors on any entry that is not an existing
hypothesis node — an experiment cannot claim to test a model the graph does not hold. Template:
`graph/_templates/experiment.md`; fixtures `graph_bad/experiments/`, `graph_good/experiments/`.

---

## 3. Edge frontmatter — the important one

```yaml
---
id: E-000123
schema_version: 2
from: compounds/pimavanserin
to: receptors/5ht2a
relation: ANTAGONIZES
polarity: SUPPORTS               # SUPPORTS | CONTRADICTS | NULL_RESULT | MIXED | SILENT
epistemic: OBSERVED              # OBSERVED | INFERRED | SPECULATIVE | PREDICTED
tier: T1
source_class: PRIMARY_PEER_REVIEWED
sponsor_conflict: false
independent_sources: 1
grounding:
  - pmid: 16469866
quantitative:
  measure: Ki
  value: 0.087
  unit: nM
model_system: HUMAN_IN_VITRO     # HUMAN_RCT | HUMAN_OBS | HUMAN_IN_VITRO | ANIMAL | CELL | IN_SILICO | CORPUS
derivation_path: []              # non-empty only when epistemic != OBSERVED
reasoning_step: null             # required, in prose, when epistemic == INFERRED
reasoning_grounding: []          # ids evidencing THE INFERENCE, not the observation.
                                 # Empty => the reasoning step is mechanistic plausibility
                                 # and caps the edge at T5 (EPISTEMICS §3).
scope_note: null                 # required when polarity == SILENT: which endpoint the
                                 # source does not address
confound_note: null              # required when the supporting agent is non-selective
asserted_by: roles/pharmacologist
reviewed_by: []
retrieved: 2026-08-18
source_published: 2006-02-01     # vs. `retrieved` — catches recapitulation-as-discovery
last_review: 2026-08-18
---
```

### Controlled relation vocabulary

Free-text relations destroy queryability, so `relation` is closed. Extending it requires bumping
`schema_version`.

| Domain | Relations |
|---|---|
| Pharmacology | `BINDS` `AGONIZES` `ANTAGONIZES` `INVERSE_AGONIZES` `MODULATES_POSITIVELY` `MODULATES_NEGATIVELY` `INHIBITS_TRANSPORT` `METABOLIZED_BY` |
| Expression | `EXPRESSED_IN` `UPREGULATES` `DOWNREGULATES` |
| Anatomy | `PROJECTS_TO` `PART_OF` |
| Causal | `CAUSES` `CONTRIBUTES_TO` `PREVENTS` `EXACERBATES` `NECESSARY_FOR` `SUFFICIENT_FOR` |
| Clinical | `TREATS` `FAILS_TO_TREAT` `INDUCES` `PREDISPOSES_TO` `CO_OCCURS_WITH` |
| Epistemic | `SUPPORTS` `CONTRADICTS` `PREDICTS` `TESTS` `SUPERSEDES` |

`FAILS_TO_TREAT` and `CONTRADICTS` exist so that negative results have somewhere to live. A graph
that can only express success will confidently rebuild every failure the field has already made.

### Why edges are files

Three properties fall out of this that are not available if edges are node attributes:

1. **Weakest-link queries.** `min(tier)` over a path requires per-edge tiers.
2. **Contradiction is addressable.** A `CONTRADICTS` edge points at a specific edge id, so
   "this link is disputed" is a graph fact rather than a note someone wrote.
3. **Blame is traceable.** `asserted_by` on every edge means a role that systematically overclaims
   is measurable.

---

## 4. Node id rules

`type/slug`, lowercase, hyphenated, ASCII. **Ids are permanent.** Renaming breaks every edge that
points at the node, and the validator will catch it, but the correct move is `status: merged` plus
a `SUPERSEDES` edge. Deprecation is cheap; rewriting history is not.

---

## 5. Templates and validation

`graph/_templates/` holds one skeleton per node type plus `edge.md`. Agents copy the template — they
do not compose frontmatter from memory, which is where drift starts.

`evaluation/gates/gate0_schema.py` is the executable contract. It enforces:

- required fields present, `schema_version` recognised
- `relation` in the controlled vocabulary
- every edge has ≥1 resolvable `grounding` id, else flags `UNGROUNDED`
- `tier` does not exceed the `source_class` ceiling (`docs/EPISTEMICS.md` §4)
- `sponsor_conflict: true` lowers that ceiling by one
- `epistemic: INFERRED` requires a non-empty `derivation_path` and a `reasoning_step`
- `epistemic: INFERRED` with empty `reasoning_grounding` caps at `T5` (`EPISTEMICS.md` §3)
- `reasoning_step` may not be the literal string `"null"` — presence is not content
- `polarity: SILENT` requires a resolvable `grounding` id, a `scope_note`, and `epistemic: OBSERVED`
- a `derivation_path` may not reference a `SILENT` edge
- `epistemic: OBSERVED` requires an empty `derivation_path`
- weakest-link: claimed `tier` ≤ `min(tier)` of the derivation path
- `from`/`to` resolve to existing node files
- corpus-sourced edges carry a denominator
- quantitative fields present on `BINDS`/`ANTAGONIZES`/`AGONIZES`/`MODULATES_*`
- `uniprot` grounding values match the official accession grammar (fixed 2026-09-21: the old
  `^[A-NR-Z0-9][A-Z0-9]{5,9}$` rejected every O/P/Q accession *and* accepted malformed strings
  like `Z99999`; fixtures `graph_good/edges/E-910001.md` and `graph_bad/edges/E-900010.md` pin
  both directions)

**Schema v2 note (2026-09-21).** `schema_version: 2` — ported from aka@5e8afbe — adds the
`SILENT` polarity and `reasoning_grounding` (the reasoning step is a link: an unevidenced
inference caps its edge at T5). Both v1 and v2 edges are valid; the v2 *rules* apply to v1
edges too, because they are corrections to rules the docs already stated, not new degrees of
freedom.

**Gate 0 runs in CI and blocks merge.** An agent that cannot produce schema-valid output does not
get to write to the graph. That is the whole enforcement story — everything upstream is advisory,
this is the part with teeth.

## 6. Schema v3 — the readout registry (2026-10-02, wing-8 pilot)

v3 adds `readout` nodes (`graph/readouts/`) and `MEASURES` edges (`schema_version: 3`) that record
*what can be measured* in akathisia — rating scales, actigraphy, reflexes, HRV, PET/SPECT, iron
indices, genetic markers — with the paper that shows it. Copy `graph/_templates/readout.md` and
`graph/_templates/edge-v3.md`; do not compose the frontmatter from memory.

- A **readout node** needs `readout_kind` (12 values) and `construct` (GLOBAL, OBJECTIVE_MOTOR,
  PHYSIOLOGICAL, PHARMACOLOGICAL_CAUSE, RISK_MARKER). The construct follows the kind: a PET
  readout whose READOUT contains "FDG" is PHYSIOLOGICAL; other PET and SPECT are
  PHARMACOLOGICAL_CAUSE.
- A **schema-3 edge** is `MEASURES`, `from` a readout, `to` `phenotypes/akathisia` (or
  `phenotypes/motor-restlessness` for ACTIGRAPHY/ACCELEROMETRY), `epistemic: OBSERVED`, tier and
  `source_class` from `designClassTierCap` (T4 + PRIMARY_PEER_REVIEWED when the cap is null), and
  carries the registration fields: `clinical_form` (UNCLASSIFIABLE unless the panel agreed on a
  form), `causal_stage: NOT_APPLICABLE`, `human_akathisia_evidence` (DIRECT only with a `HUMAN_*`
  `model_system`), `provenance`, `observability`, `perturbability`, and a `verification` mapping
  (`quote_check` EXACT/COMPACT, `panel_state`, `registration`).
- The edge body is the **verbatim abstract sentence** the clearing panel seat quoted — the paper's
  own words — plus the registration line. Gate 0 enforces all of this mechanically; the negative
  fixtures live in `evaluation/gates/fixtures/graph_bad/{readouts,edges}` (E-900011..E-900018).
