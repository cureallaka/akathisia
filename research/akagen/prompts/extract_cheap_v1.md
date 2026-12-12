Extract every mechanism block from the input akathisia answer as a JSON array. Output ONLY the JSON array - no prose, no code fences.

Object schema per block:
{"name": string, "slug": string, "target": string or null,
 "system": "dopaminergic"|"serotonergic"|"noradrenergic"|"GABAergic"|"glutamatergic"|"neuroimmune"|"endocrine/metabolic"|"other",
 "explains": [string], "direction": "overactive"|"underactive"|"dysregulated"|"state-dependent",
 "intervention_direction": "reduce"|"enhance"|"normalize"|"depends",
 "why_verbatim": string (quote the WHY text exactly, max 400 chars),
 "key_evidence": [string], "test": string or null}

Optional block lines - extract when present, defaults when absent:
 "components": ["subjective"|"motor"|"autonomic"|"temporal", ...] (from COMPONENTS line; [] if absent),
 "state": "acute"|"tardive"|"withdrawal"|"chronic"|"any" (from STATE line; null if absent),
 "chain": string max 400 chars (from CHAIN line; null if absent)

Strict rules: only mechanisms present in the input; never invent, merge or split; WHY is a verbatim quote, never a paraphrase; missing fields are null (arrays []); no blocks found means output [].
