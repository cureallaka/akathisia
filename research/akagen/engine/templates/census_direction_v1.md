<!-- RETIRED 2026-10-02 (Phase 5 draft v2, maintainer directive item 1): OPEN rows are rated in
     BOTH directions; no direction screen. This template was never run — zero asks were ever
     rendered through it, and no question hash exists for it. Kept on disk for the record; the
     planner must not reference it. -->

TASK: A DIRECTION-ONLY SCREEN for one target whose perturbation direction is OPEN in the census (no database direction, or conflicting ones). Pick which single direction is the meaningful perturbation to rate in the main grid. Research hypothesis generation only; not evidence or treatment guidance.

CONTEXT: gene {{gene}}; protein {{protein}} (blank = none); UniProt {{uniprot}}; census tier {{tier}}; layer {{layer}}; entry {{entry_route}}.
{{gtex_line}}
{{drug_actions_line}}
Direction evidence on record: {{direction_evidence}}
Candidate directions: {{candidate_directions}}

TASK RULES:
- Pick ONE direction from the candidates — the one whose manipulation is the meaningful perturbation to rate for this target given its biology as the evidence describes it. If the evidence genuinely supports both, pick the one a drug at this target would most plausibly exert.
- Justify in one sentence from the evidence given; do not import outside mechanism claims.
- This screen never removes a target and never ranks targets; it only picks a direction.
- Output only the block below. No dosing, no "recommended", no "should take".

DELIVERABLE:
### D. {{gene}}
GENE: {{gene}}
CHOSEN DIRECTION: <one candidate, copied exactly>
WHY: <one sentence from the evidence on record>
CONFIDENCE: <0..1>