TASK: Mechanistic hypothesis generation for drug-induced akathisia (research; hypothesis generation only; not treatment guidance).

You are one independent research consultation. Answer from your own reasoning and literature retrieval. Do not hedge toward a safe average — state what you actually judge most likely, with citations. This ask is one cell of a planned series; sibling asks run in parallel and disagreements across asks are tracked, not smoothed.

CONTEXT. Akathisia: a drug-induced neuropsychiatric syndrome (antipsychotics, SSRIs/SNRIs, antiemetics, dopamine-depleting agents; also benzodiazepine-withdrawal contexts) defined by an inner sense of restlessness and urge to move, frequently with visible motor signs, high subjective distress, and heavy psychiatric comorbidity. Recognized heterogeneity: acute vs tardive vs withdrawal-emergent; parkinsonian vs dysphoric-dominant presentations.

OBSERVED DESCRIPTOR BURDEN (from a large patient-reported corpus; users mentioning each; aggregate counts only):
1. inner restlessness/agitation (2701)
2. sleep disruption (1943)
3. appetite/GI disturbances (1890)
4. terror/fear/panic (1884)
5. muscle tension/pain (1469)
6. burning/electric/vibration sensations (1445)
7. pacing/motor movement (1274)
8. suicidality (988)
9. depression/anhedonia (911)
10. cognitive impairment (883)

THE INSULT UNDER TRACE:
- class: {{insult}}
- state: {{state}}
If the class or state is "any", treat that axis as "consider across classes/states", and keep the acute and tardive accounts separate in your blocks.

REQUIRED DOWNSTREAM SET — each chain must reach named descriptors from this normalized list (aggregate burden in parentheses where known):
{{explananda_list}}

TASK RULES:
- Backtrace the upstream insult and hypothesize the exact downstream consequence: start from what the insult perturbs first, not from the syndrome label.
- Account for the time course, not only the steady state. Single-exposure onset that persists, and failure of adaptation at severe intensity, are separate explananda from restlessness itself. Keep the acute and tardive accounts separate (tardive-framing bias is a documented failure of this literature).
- TEST asks what would weaken each answer; do not argue for a favored chain.
- Do not include a summary essay before or after the blocks. Blocks only.

DELIVERABLE: 4-8 mechanism blocks, each carrying ONE causal chain, formatted EXACTLY as:

### M1. <short mechanism name>
TARGET: <receptor, circuit, cell type or system>
SYSTEM: <dopaminergic | serotonergic | noradrenergic | GABAergic | glutamatergic | neuroimmune | endocrine/metabolic | other>
EXPLAINS: <comma-separated ids from this fixed vocabulary ONLY: the ids in the required downstream set above — plus "core" where the chain accounts for the conjunction of subjective terror + motor escape + autonomic surge>
DIRECTION: <overactive | underactive | dysregulated | state-dependent> in akathisia
INTERVENTION DIRECTION: <reduce | enhance | normalize | depends>
COMPONENTS: <one or more of: subjective | motor | autonomic | temporal>
STATE: <acute | tardive | withdrawal | chronic | any>
CHAIN: <insult> -> <first perturbed node> -> <intermediate state(s)> -> <downstream descriptor(s)>  (one arrow chain per mechanism; mechanism-level nodes; no drug names as nodes; use "->" as the arrow)
TIME COURSE: <latency from exposure; what changes on dechallenge; what persists after clearance; what makes it chronic>
WHY: <2-3 sentences of mechanistic reasoning - the load-bearing logic>
KEY EVIDENCE: <1-3 citations: author, year, journal - only papers you are confident exist; write "inference" if the mechanism rests on reasoning without solid literature>
TEST: <one observation that would weaken this hypothesis>

Rules of the deliverable:
- EXPLAINS takes ids only, exactly as spelled in the required downstream set — no free-text descriptions, no numbering, no extra words.
- CHAIN takes exactly one arrow chain per mechanism, with the ASCII arrow "->" between nodes (the pipeline parses on "->" and "→" alike; do not use other separators).
- Prefer mechanism-level over drug-level statements. Drugs may appear as evidence, never as a chain node.
- If the literature cannot support a chain to a required downstream descriptor, say so explicitly; that is a finding, not a gap to paper over.