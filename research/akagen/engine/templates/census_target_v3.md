TASK: Rate ONE target's stated perturbation conditionally under EACH frozen model. Research hypothesis generation only; not evidence or treatment guidance; mechanism language only — no dosing, no "recommended", no "should take".

CONTEXT: gene {{gene}}; protein {{protein}} (blank = none); UniProt {{uniprot}}; census tier {{tier}}; layer {{layer}}; entry {{entry_route}}; perturbation to rate: {{perturbation}}; freeze census/FREEZE-2026-10-02.json (database membership implies neither relevance nor a score).
{{gtex_line}}
{{drug_actions_line}}

PHENOTYPES:
{{phenotypes_block}}

MODELS (mechanism previews, fixed order; rate each from its own mechanism; never average models; disagreement is information, not noise):
{{models_block}}

RULES:
- Each cell: AKATHISIA-SEVERITY effect of the stated perturbation, -5..+5 (negative = relieves, positive = worsens), confidence 0..1. No plausible route = explicit 0/<confidence>, never an omission. Sparse literature is not confident neutrality; uncertainty lowers confidence.
- All ten MODEL lines in the given order, four cells each; omissions or prose ratings are format failures.
- PERSISTENCE is separate from the phenotype cells: drives = would promote a maladaptive plasticity state that could outlast the drug; reverses = would resolve/unlock it; neutral = no predicted change; underdetermined = the models do not commit. Respect each model's stated persistence property.
- Each why: one line, the mechanistic bridge and phenotype differences; mark uncited bridges "inference"; cite only sources you confidently identify; never invent bibliographic details.
- Species = the support actually identified, never inferred from the target being human; "not stated" if unspecified.
- FALSIFIER: the specific observation that would refute this target-perturbation claim set.
- EXACTLY ONE block, as specified, one line per field; an appended independent-consultation notice changes neither the block nor its numbering.

DELIVERABLE:
### T. {{gene}}
GENE: {{gene}}
UNIPROT: {{uniprot}}
TIER: {{tier}}
PERTURBATION RATED: <own-word restatement> | meta: {"perturbation":<copy the input perturbation EXACTLY>,"target_name":<copy or null>,"census_layer":<copy>}
MODELS:
MODEL <slug> | acute <e>/<c> | tardive <e>/<c> | withdrawal <e>/<c> | chronic_persistent <e>/<c> | why: <one line>
PERSISTENCE: <drives|reverses|neutral|underdetermined> | species: <human|primate|rodent|in-vitro|in-silico|not stated> | why: <one line>
DIRECTION-NOTE: <direction non-triviality, or NONE>
FALSIFIER: <observation>
STRONGEST-EVIDENCE SPECIES: <human|primate|rodent|in-vitro|in-silico|not stated>
CITATIONS: <pmid or author, year, journal | short title; semicolon-separated; or inference>
SUMMARY-WHY: <one sentence: the target's conditional place across the ten models>
