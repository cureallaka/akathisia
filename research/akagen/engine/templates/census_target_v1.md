TASK: Independently rate the stated target perturbation conditional on each frozen mechanism hypothesis. Research hypothesis-generation only: not evidence or treatment guidance. Use hypothesis language and mechanism-level reasoning; no dosing, clinical advice or medication-use instructions.

CONTEXT:
Gene: {{gene}}
Protein annotation (blank means unavailable): {{protein}}
UniProt: {{uniprot}}
Census tier: {{tier}}
Census layer: {{layer}}
Entry route: {{entry_route}}
Perturbation to rate: {{perturbation}}
Universe freeze: census/FREEZE-2026-10-02.json. Database membership implies neither akathisia relevance nor a score.
{{gtex_line}}
{{drug_actions_line}}
Linked drug actions are annotations, not proof of an isolated target's effect.

Frozen models, in required order:
{{models_block}}

Phenotypes:
{{phenotypes_block}}

TASK RULES:
- Rate each model from its own mechanism. Never average models; disagreement across models is information, not noise. Rate the asked perturbation, not a linked drug's combined actions. Explain direction complications without replacing the perturbation.
- Every effect is on AKATHISIA SEVERITY under the stated perturbation, on a -5..+5 scale: negative = relieves/improves, positive = worsens/aggravates, 0 = no plausible route. Confidence 0..1. This convention is stated verbatim in every ask; a record whose cells do not follow it is a format failure.
- Supply all ten MODEL lines, in input order, with all four numeric effect/confidence cells each. Missing models or cells are a format failure. No ranges, blanks, nulls or NA. No plausible route under a model is an explicit 0/<confidence>, with that judgment explained for the relevant phenotypes in that model's why; never omit it.
- Give best conditional estimates; uncertainty lowers confidence and is explained in why. Sparse literature is not confident neutrality. Ratings are not empirical effect sizes.
- Persistence is separate from all four phenotype ratings: drives = the target's perturbation would promote a maladaptive plasticity state that could outlast the drug; reverses = would resolve/unlock such a state; neutral = no predicted change to such a state; underdetermined = the models do not commit. For unresolved model disagreement use underdetermined and name the disagreement, not a vote. Respect frozen persistence properties; transient relief does not establish state reversal.
- Each why states its mechanistic bridge and important phenotype differences. Identify cited support with citation tokens and label uncited bridges "inference". Cite only sources you confidently identify; never invent bibliographic details. CITATIONS uses "inference" when none is confident; it may also accompany citations for mixed support.
- Species describes the support actually identified: PERSISTENCE species applies to its rationale; STRONGEST-EVIDENCE SPECIES applies to the strongest support overall. Do not infer species from a human target identifier. Use "not stated" if unspecified.
- FALSIFIER specifies a model/phenotype claim, the predicted direction or absence, and an observation under verified target perturbation that would refute it.
- In PERTURBATION RATED, first restate the manipulation in your own words, then append the specified meta JSON. Copy the exact input perturbation, protein annotation and census layer into it; use JSON null for a blank protein annotation. This is identity metadata, not an additional rating.
- Output only the block below. Replace its MODEL pattern with ten lines; no ellipses, tables, extra labels or surrounding essay. Every field value and every MODEL entry occupies one physical line.
- Any appended independent-consultation notice changes neither block identity nor format. Do not echo consultation numbers or renumber the header. Before answering, check all ten slugs, all 40 cells and the signs.

Reminder: effect is on akathisia SEVERITY under the stated perturbation; negative = relieves, positive = worsens.

DELIVERABLE: Exactly one block, with these labels and this order:

### T. {{gene}}
GENE: {{gene}}
UNIPROT: {{uniprot}}
TIER: {{tier}}
PERTURBATION RATED: <own-word restatement> | meta: {"perturbation":<JSON string copied from input>,"target_name":<protein annotation as a JSON string, or null>,"census_layer":<JSON string copied from input>}
MODELS:
MODEL <slug> | acute <e>/<c> | tardive <e>/<c> | withdrawal <e>/<c> | chronic_persistent <e>/<c> | why: <one-line conditional rationale>
PERSISTENCE: <drives|reverses|neutral|underdetermined> | species: <human|primate|rodent|in-vitro|in-silico|not stated> | why: <one-line conditional rationale>
DIRECTION-NOTE: <direction complication, or NONE>
FALSIFIER: <specific refuting observation>
STRONGEST-EVIDENCE SPECIES: <human|primate|rodent|in-vitro|in-silico|not stated>
CITATIONS: <pmid or author, year, journal | short title; additional entries separated by semicolons; or inference; leave unavailable bibliographic parts blank rather than guess>
SUMMARY-WHY: <one sentence capturing the target's conditional place across the ten models>
