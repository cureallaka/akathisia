# Astra design brief — census pilot ask template + extraction contract (v1)

You are designing the OpenEvidence ask interface for the **target-census pilot**
(Phase 4) of the akagen hypothesis wing. You own the design work product (wing
design authority, maintainer directive 2026-09-20); a harness session verifies your
output, patches only integration seams, and implements the planner and checkers
around it. Everything you produce is research hypothesis-generation design:
**not evidence, not treatment guidance, nothing a person would act on
medically.**

## The system you are designing into (facts, do not re-derive)

- The **census universe** is 518 database-derived targets (ChEMBL curated
  mechanism records -> Tier 1; OmniPath neighbours + pre-registered families ->
  Tier 2), frozen at `census/FREEZE-2026-10-02.json`. It carries no scores and
  no akathisia claims — see `census/README.md` (context file).
- The pilot rates **13 pre-registered targets x 10 frozen mechanism models x 4
  phenotypes** — a 40-cell matrix per target — plus a persistence axis,
  falsifier, species tag and citations per target. The 13 targets, their
  pre-registered perturbations, the control expectations (which the ASK MUST
  NEVER REVEAL), and the run structure are fixed in
  `engine/census/pilot_v1.json` (context file). You are designing the ask
  interface on top of that fixed content; you do NOT get to change the target
  list, perturbations, control expectations, sign convention or run structure.
- The **ten models** are frozen mechanism records (label + one-line mechanism +
  persistence property). Their exact render text is in
  `engine/census/models_snapshot.json` (context file). The template receives
  them pre-rendered as ONE placeholder value (`{{models_block}}`) — you design
  around that; you do not enumerate the models in the template body.
- **Ask mechanics**: serial OpenEvidence asks (`oe_ask`), one target per ask,
  explicit model profile (snow/sackett/osler), no caching. The engine re-renders
  every stored question byte-exactly from `template + vars` in its doctor
  (`engine/check.mjs` privacy scan), so your template may only use
  `{{double_brace}}` placeholders and every placeholder must be supplied by the
  planner — a leftover `{{...}}` in a rendered question is a pipeline failure.
  A canonical suffix (`(Independent consultation N of M for this cell — answer
  independently, without assuming any other consultation's conclusions.)`) may
  be appended verbatim to the rendered question for cross-profile
  re-consultations; design the template so that suffix does not confuse the
  answer's block format.
- **Wing rules that bind the template** (`AGENTS.md` + `engine/README.md`,
  context file): hypothesis language throughout; no dosing anywhere; the words
  "recommended" and "should take" must not appear (and the pipeline scans the
  ANSWER for recommendation syntax — instruct the answer to stay
  mechanism-level); prompts carry only normalized labels, ids, enum values and
  aggregate counts — never patient text, never quotes from any corpus; no
  "find evidence for X" framing (anchoring hazard). One house-style reference
  template is provided (`engine/templates/compound_v1.md`, context file) —
  match its discipline (TASK / CONTEXT / TASK RULES / DELIVERABLE with an
  exact block format), not its content.
- **Extraction**: each answer is parsed by a strict schema-bound extractor
  (cheap model, temperature 0, "JSON only") that may only report what the
  answer states; load-bearing content must be quotable verbatim from the
  answer. The extraction prompt you design (`extract_census_target_v1.md`)
  maps your answer block format to exactly ONE JSON record per answer.

## What the planner supplies (the complete vars list)

Your template must use ONLY these placeholders (plus static text you write):

- `{{gene}}` — gene symbol, e.g. `HTR2A`
- `{{protein}}` — protein name (may be null for some Tier 2 rows; if null the
  planner supplies the empty string — write the template so a missing protein
  name never reads as an error)
- `{{uniprot}}` — UniProt accession
- `{{tier}}` — `1` or `2`
- `{{layer}}` — census layer string (e.g. `transducer`, `receptor_or_direct_drug_target`)
- `{{entry_route}}` — e.g. `chembl_mechanism`, `preregistered_family`
- `{{perturbation}}` — the pre-registered perturbation text, e.g. `antagonism`
- `{{gtex_line}}` — a single pre-rendered sentence of GTEx bulk-tissue medians
  (or `no expression annotation in the universe`); already carries the
  annotation-only caveat and the "0.0 is not evidence of absence" caveat
- `{{drug_actions_line}}` — a single pre-rendered sentence of linked drug
  mechanisms (e.g. `mirtazapine: ANTAGONIST of 5-HT2a`) or the Tier 2 note
- `{{models_block}}` — the ten model definitions, one per line, fixed order:
  `<slug> | <label> | <one_line> | persists after drug: <yes|no|underdetermined>`
- `{{phenotypes_block}}` — the four phenotype definitions, one per line
  (acute / tardive / withdrawal / chronic_persistent), pre-rendered

Every one of these MUST appear in the template; none may be invented beyond
them. Target size for the rendered question: **≤ 7000 characters**.

## Required response block structure (the extractor parses THIS; you may
refine wording inside each field, not the field skeleton)

Exactly one block per answer, exact labels, this order:

```
### T. <GENE SYMBOL>
GENE: <gene>
UNIPROT: <accession>
TIER: <1 or 2>
PERTURBATION RATED: <restate the perturbation asked, in your own words>
MODELS:
MODEL <slug> | acute <e>/<c> | tardive <e>/<c> | withdrawal <e>/<c> | chronic_persistent <e>/<c> | why: <one line>
MODEL ... (one line per model slug, same order as the ask listed them, all ten)
PERSISTENCE: <drives|reverses|neutral|underdetermined> | species: <human|primate|rodent|in-vitro|in-silico|not stated> | why: <one line>
DIRECTION-NOTE: <where the pre-registered perturbation is non-trivial for this target, e.g. partial agonists; or NONE>
FALSIFIER: <the specific observation that would refute this target-perturbation-phenotype claim set>
STRONGEST-EVIDENCE SPECIES: <human|primate|rodent|in-vitro|in-silico|not stated>
CITATIONS: <as-given citations, semicolon-separated: pmid or author, year, journal | short title; or the word "inference" where none is confident>
SUMMARY-WHY: <one sentence, in your own answer's words, that captures this target's overall place across the ten models>
```

Requirements the block must satisfy (verify each against your own design
before finishing):

1. All 10 model lines present, all 4 phenotype cells per line, each cell
   `effect/confidence` numeric (`-5..+5` / `0..1`). Missing models or cells are
   a format failure — say so explicitly in the TASK RULES, and make
   "no plausible route under this model" an explicit `0/<confidence>` answer
   with its own `why`, never an omission.
2. Sign convention verbatim in the template: effect is on akathisia SEVERITY
   under the stated perturbation; negative = relieves, positive = worsens.
   State it twice if that is what makes it unmissable.
3. The persistence axis is separate from the four phenotype ratings and the
   template must say what drives/reverses/neutral mean (drives = the target's
   perturbation would promote a maladaptive plasticity state that could
   outlast the drug; reverses = would resolve/unlock such a state; neutral;
   underdetermined = the models do not commit).
4. Model independence is explicit: rate each model from its own mechanism;
   never average models; disagreement across models is information, not noise.
5. Control blindness: the template must be identical for control and example
   targets, must NOT hint that any target is special, must NOT list
   calibration expectations, and must be free of "find evidence for/against
   this target" framing. The ask is a conditional rating task.
6. No treatment guidance: no dosing, no "recommended"/"should take", no
   clinical advice; hypothesis-generating research framing only.
7. Honest citation behaviour: citations as-given with "inference" where the
   answer has no confident citation (the wing splits cited from inferred —
   never let the answer blur them).
8. The template renders a `### T.` block header even when `{{protein}}` is
   empty (some Tier 2 rows have null protein names).
9. The depth suffix tolerance: the appended consultation line must not tempt
   the answer to renumber its block or change format.

## Deliverables (exactly three, in this order, each in its own fenced block
with a one-line file header comment)

1. `<!-- FILE: engine/templates/census_target_v1.md -->` — the complete ask
   template.
2. `<!-- FILE: prompts/extract_census_target_v1.md -->` — the extraction
   prompt: strict, schema-bound, "may only report what the answer states",
   verbatim-quote fields preserved (`why` per model line, PERSISTENCE why,
   SUMMARY-WHY), output is ONE JSON object per answer with exactly this shape
   (your prompt must restate this shape and forbid extra fields):

```json
{
  "name": "<GENE> <perturbation> — census target rating",
  "target_id": "<GENE>",
  "target_name": "<protein name or null>",
  "uniprot": "<accession>",
  "census_tier": 1,
  "census_layer": "<layer string>",
  "perturbation": "<perturbation text>",
  "models": { "<slug>": { "acute": { "effect": 0, "conf": 0.0 }, "tardive": { "effect": 0, "conf": 0.0 }, "withdrawal": { "effect": 0, "conf": 0.0 }, "chronic_persistent": { "effect": 0, "conf": 0.0 }, "why": "<verbatim one-line why>" } },
  "persistence_term": { "relation": "drives|reverses|neutral|underdetermined", "species": "human|primate|rodent|in-vitro|in-silico|not-stated", "why": "<verbatim>" },
  "species_system": "human|primate|rodent|in-vitro|in-silico|not-stated",
  "direction_note": "<text or null>",
  "falsifier": "<text>",
  "citations": [ { "id": "<pmid or as-given>", "title": "<as-given>", "year": 0 } ],
  "why_verbatim": "<the SUMMARY-WHY sentence>"
}
```

3. A short `## Design notes` section: the choices you made and why, any
   requirement you could not satisfy (say so plainly — the harness session
   adjudicates), and the two failure modes you consider most likely when this
   meets a real OpenEvidence answer, each with the guard you built in.

Constraints on your output: no prose before deliverable 1; total output
preferably under 600 lines; markdown only. Do not restate the context files'
content beyond what the design needs. Do not number sections beyond the three
deliverables.
