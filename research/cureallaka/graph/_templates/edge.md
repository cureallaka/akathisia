---
id: E-000000
schema_version: 2
from: type/slug
to: type/slug
relation: BINDS                  # controlled vocabulary — docs/GRAPH_SCHEMA.md §3
polarity: SUPPORTS               # SUPPORTS | CONTRADICTS | NULL_RESULT | MIXED | SILENT
                                 # SILENT = the source does not address this endpoint at all.
                                 # NOT the same as NULL_RESULT, which means it looked and
                                 # found nothing. Requires scope_note + grounding + OBSERVED.
epistemic: OBSERVED              # OBSERVED | INFERRED | SPECULATIVE | PREDICTED
tier: T5                         # capped by source_class — docs/EPISTEMICS.md §4
source_class: NONE               # PRIMARY_PEER_REVIEWED | SECONDARY_REVIEW | PREPRINT |
                                 # REGISTRY | CORPUS | PATENT | SPONSOR_MATERIAL | NONE
sponsor_conflict: false          # true lowers the tier ceiling by one
independent_sources: 0           # distinct research GROUPS, not papers
grounding: []                    # [{pmid: 12345678}] — empty means UNGROUNDED
quantitative: null               # {measure:, value:, unit:} — required on binding relations
model_system: null               # HUMAN_RCT | HUMAN_OBS | HUMAN_IN_VITRO | ANIMAL | CELL |
                                 # IN_SILICO | CORPUS
corpus_counts: null              # required when source_class or model_system is CORPUS:
                                 # {positive:, negative:, neutral:, indeterminate:, denominator:}
derivation_path: []              # edge ids — non-empty only when epistemic != OBSERVED
reasoning_step: null             # required prose when epistemic == INFERRED
reasoning_grounding: []          # ids evidencing THE INFERENCE itself, not the observation.
                                 # Empty => unevidenced => the edge caps at T5, because an
                                 # unevidenced reasoning step is the weakest link in its own
                                 # derivation (docs/EPISTEMICS.md §3).
scope_note: null                 # required when polarity == SILENT: name the endpoint the
                                 # source fails to address
non_selective: false             # true when the supporting agent hits other targets
confound_note: null              # required when non_selective is true
asserted_by: roles/scientist
reviewed_by: []                  # may not contain asserted_by
retrieved: 2026-01-01
source_published: null           # vs retrieved — catches recapitulation-as-discovery
last_review: 2026-01-01
---

One paragraph: what the source actually reports, in its own terms. Not what it implies.

If this edge was downgraded, say by whom and why.
