# census — the target universe, from databases only (target census, Phase 3)

> **Universe v2 (2026-10-02, maintainer directive, Phase 5 draft v2 item 5 — amended on the
> record in `rules_v1.json`):** two new pre-registered families (hepcidin `HAMP`, iron_axis;
> the CRH axis `CRH` + `CRHR1`, receptor — deliberately not CRHR2) take the file to 521 rows;
> the 263 generic Tier-2 neighbours are now a **null reservoir** (`universe_role`), rated only
> as embedded negative controls via a deterministic 30-row sample per generation (fixed,
> owner-registered seed — `engine/census/sample_null_reservoir.mjs`). The **rated universe is
> 258 rows**. Freeze: `FREEZE-2026-10-02.v2.json` (stamped freezes never overwrite — the
> pilot cites `FREEZE-2026-10-02.json`, intact). Direction provenance for the v2 universe:
> `engine/census/directions_v2.json` (58 chosen / 463 open; OPEN rows rated in both
> directions; maintainer examples withdrawn).

**HYPOTHESIS WING.** A row in this directory means *a public database links a molecule to a
protein, or links one protein to another*. It is **not** evidence about akathisia, **not** a
ranking, and **not** treatment guidance. Nothing here is a reason for any person to start, stop
or change a medication (AGENTS.md rules 1 and 5).

This is Phase 3 of the target census: build the list of targets the census will rate **before
any model or OpenEvidence ask sees it**, so that "the strongest targets surfaced on their own"
cannot be an artefact of what a model already emphasised. Phases 4–6 (the pilot, the
generations, the panel check) run later on `engine/`; **none of their fields are decided here**.

## The four things that make this phase worth doing

1. **No model contributes anything.** Every row traces to a database id. No LLM, no
   OpenEvidence ask, no recall. `build_census.mjs` hardcodes no drug, no target and no family —
   it reads them all from `rules_v1.json`.
2. **Built blind of akapath.** The builder never reads `../akapath`. akapath's recall-generated
   ratings stay a held-out comparator, so the later comparison measures something.
3. **Equal entry.** Every target enters regardless of how well studied it is. Nothing here
   carries a score, rank or priority, and `--check` fails the build if such a field appears.
   Literature and label counts are recorded as provenance and must never order anything.
4. **Pre-registered, with amendments on the record.** `rules_v1.json` fixes every inclusion rule
   before the run. It was amended once, on 2026-10-01, and that amendment is written into the
   file with its reason — see `amendments`.

## Where the universe comes from

| Tier | Source | Rule |
|---|---|---|
| Tier 1 | **ChEMBL curated mechanism-of-action records** for every input molecule | mechanism records only, never the bulk activity tables — activity volume reflects what was assayed most, which is the bias this phase exists to avoid |
| Tier 2 | **OmniPath** one-step neighbours of Tier 1 proteins | directed, `consensus_direction`, `curation_effort ≥ 1` |
| annotation | **GTEx** median TPM in caudate, putamen and nucleus accumbens | annotation only — never an inclusion filter and never a score |

The input molecules themselves are database-derived, from two sides:

- **trigger candidates** — generic names whose US product labels mention akathisia in the
  adverse-reactions section (openFDA). A label mention is *not* a causal or incidence claim;
  it may be class labelling or a single report. It is a candidate list for target extraction.
- **treatment candidates** — substances NLM's own indexers attached to the akathisia-therapy
  literature (PubMed `ChemicalList`). This route was chosen so the treatment side comes from an
  index rather than from model recall. ClinicalTrials.gov was tried first and rejected: too few
  registered akathisia studies to anchor a list.

A molecule can enter as both, and that is recorded rather than resolved. Salt and ester forms
collapse to the ChEMBL parent molecule. MeSH class headings (e.g. a drug-class heading rather
than a molecule) cannot resolve to one molecule; they are kept in the input record marked
`class_heading` and contribute no target.

## Run it

```
node engine/tools/check-firewall.mjs            # pre-run gate; census/ is in its scan
node census/build_census.mjs --stage all        # or one stage at a time, in order:
#   triggers treatments resolve mechanisms tier1 tier2 annotate build freeze
node census/build_census.mjs --check            # offline re-verification, makes no request
```

Every response is cached under `census/.cache/` (gitignored) and logged to `QUERIES.tsv`, so a
re-run is offline and the build is reproducible without the network. Failures are tool failures:
recorded in the row's provenance, never silently dropped. Per-host throttle, retry on
5xx/429/network only, and a package-wide request cap live in `rules_v1.json`.

**Zero OpenEvidence asks. Zero OpenRouter spend.** This phase spends no model budget at all.

## Outputs

| File | What |
|---|---|
| `targets-v1.json` | the universe, one row per target, with full provenance |
| `TARGETS.md` | the same, readable, with the per-family coverage table |
| `FREEZE-<date>.json` | sha256 of the universe, the rules and every intermediate |
| `inputs/`, `work/` | the stage artefacts, kept so any row can be traced back to its query |

Phase 4 must cite the freeze, so the pilot cannot run against a quietly edited universe.

## What this phase deliberately does not do

- No phenotype ratings, no per-model conditional effects, no persistence terms. Those are
  Phase 4 fields; no part of them is decided here.
- No evidence grading, no adversarial pass, no falsifiers.
- No claim that any row is relevant to akathisia. Tier 2 in particular is a *signalling
  neighbourhood*, and most of it will turn out to be irrelevant. That is the point of rating it
  rather than choosing it.

## What the first build got wrong, and why it is written down

The first build produced 402 targets and looked fine. It was not. `ADCY5` — the transducer the
maintainer had given as their own example — was **absent**, and so were the phosphodiesterases, the
G-protein signalling regulators, the GIRK channels, the entire iron axis, the AMPA subunits, the
metabotropic glutamate receptors, CaMKII and the plasticity effectors. Nine of the 25
pre-registered families had zero members.

The cause was an implementation bug, not a rule: `rules_v1.json` promised that a family member
with no curated edge still gets a row, and the code only *flagged* membership on rows OmniPath
had already returned. It never *added* a missing member. So the universe came out shaped by
curation volume, and Phase 4 could not have surfaced a transducer no matter how it rated one.

The fix enumerates each family from UniProt (reviewed, human) and adds the missing members with
`entry_route: ["preregistered_family"]`. That added 116 proteins and took the census from 402 to
518. A second bug found the same way: batch cache keys were positional, so once the gene list
grew, the annotation stage served one gene set's response for another and silently lost 79
genes' expression values. Cache keys are now content-addressed. Both are recorded in
`rules_v1.json` → `amendments`.

## Two findings Phase 4 must handle

1. **A positive calibration control has no target row at all.** Vitamin B6 resolves to a molecule
   (ChEMBL `CHEMBL1364`, reached through a declared spelling map because MeSH spells it
   `Vitamin B 6`), but its only curated mechanism record is *Supplement* with a **null target**.
   It therefore contributes nothing to Tier 1. Phase 4's control check must treat "control with
   no target in the universe" as a data-model fact rather than a pipeline failure — otherwise the
   first control run will look broken. `work/mechanisms.json` →
   `parents_with_mechanism_but_no_target` lists every molecule in this position.
2. **16 of 164 resolved molecules have no curated mechanism record at all**, all on the treatment
   side. Several are real pharmacological agents. They contribute no Tier 1 target, so any
   treatment-side calibration that depends on them cannot be computed from this universe.
   `work/mechanisms.json` → `parents_without_mechanism`.

## Known gaps, for Phase 4 to decide

- **Family coverage holes.** `TARGETS.md` ends with a table of how many members of each
  pre-registered family the databases actually produced. A family with zero members is a real
  gap: Phase 4 decides whether to add those proteins by hand with database ids, or to document
  the gap and proceed.
- **Tier 2 depth is one step.** Anything two steps downstream is out of the universe by
  construction.
- **openFDA labels are US-only**, and label text reflects regulatory history as much as
  pharmacology.
- **GTEx is bulk tissue.** A target absent from bulk striatal tissue may still act on a sparse
  interneuron population, or act outside the striatum entirely. Absence here is not evidence.
  `OPRM1` is the worked example: median 0.0 TPM across all three basal-ganglia tissues, while
  the receptor is known to sit on a sparse striatal population that bulk tissue cannot see. Any
  Phase 4 use of this annotation that treats 0.0 as "not present" will be wrong.
- **`Brain_Substantia_nigra` is available in GTEx and was not pre-registered here.** Phase 4 may
  add it as a fourth annotation tissue; it was left out rather than added mid-run.
- **6 of 513 gene symbols have no GTEx v26 match**, so 510 of 518 rows carry expression.

*Research hypothesis-generation only. Nothing here is a reason to start, stop or change a medication.*
