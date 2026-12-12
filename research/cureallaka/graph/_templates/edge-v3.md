---
id: E-000000
schema_version: 3
from: readout/<slug>
to: phenotypes/akathisia          # phenotypes/motor-restlessness when the readout_kind is
                                  # ACTIGRAPHY or ACCELEROMETRY, else phenotypes/akathisia
relation: MEASURES                # only legal on schema-3 edges whose `from` is a readout node
polarity: SUPPORTS                # SUPPORTS | NULL_RESULT | CONTRADICTS (the lead's POLARITY)
epistemic: OBSERVED
tier: T4                          # from designClassTierCap(design_class); T4 + PRIMARY_PEER_REVIEWED
source_class: PRIMARY_PEER_REVIEWED  # when the cap is null
sponsor_conflict: false
independent_sources: 1
grounding: []                     # [{pmid: 12345678}] — the paper the panel judged
quantitative: null
model_system: HUMAN_OBS           # HUMAN_RCT when design_class is RCT; else HUMAN_OBS for human,
                                  # ANIMAL or CELL otherwise
corpus_counts: null
derivation_path: []
reasoning_step: null
reasoning_grounding: []
scope_note: null
non_selective: false
confound_note: null
asserted_by: roles/grounder
reviewed_by: []                   # the panel seats that judged it, as panel/<model id>
retrieved: <YYYY-MM-DD>
source_published: null            # the paper's year from the resolver record
last_review: <YYYY-MM-DD>
# ---- schema-3 required fields (wing-8 pilot, Appendix A) ----
clinical_form: UNCLASSIFIABLE     # the item's label; DISAGREE -> UNCLASSIFIABLE
causal_stage: NOT_APPLICABLE      # INDUCTION | MAINTENANCE | PERSISTENCE | NOT_APPLICABLE
human_akathisia_evidence: DIRECT  # DIRECT when scope AKATHISIA and species HUMAN; else
                                  # EXTRAPOLATED_EPS_GENERAL | EXTRAPOLATED_OTHER_CONDITION | NONE.
                                  # DIRECT only with a HUMAN_* model_system.
provenance: DIRECT_MEASUREMENT    # DIRECT_MEASUREMENT | PHARMACOLOGICAL_INFERENCE |
                                  # CROSS_CONDITION_EXTRAPOLATION | MODEL_DERIVED
observability: MEASURABLE_IN_AKATHISIA  # MEASURABLE_IN_AKATHISIA when DIRECT; else
                                  # MEASURABLE_IN_RELATED_CONDITION | NOT_OBSERVABLE_TODAY
perturbability: NOT_APPLICABLE    # DRUGGABLE_APPROVED | DRUGGABLE_EXPERIMENTAL |
                                  # PERTURBABLE_NON_PHARM | NONE | NOT_APPLICABLE
verification:                     # required mapping on schema-3 edges
  quote_check: EXACT              # EXACT | COMPACT — the deterministic check of the quote below
  panel_state: PANEL_CLEARED_HUMAN_UNVERIFIED
  registration: schema-wing8-pilot-v1
---

<The verbatim abstract sentence the clearing judge (or arbiter) quoted — the paper's own words —
then the pilot line: `Wing-8 pilot, registration schema-wing8-pilot-v1.`>