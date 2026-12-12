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

THE EXPLANANDUM — the descriptor this ask must dissect (a normalized descriptor type, not a quote from any person):
- id: {{explanandum_id}}
- component: {{explanandum_component}}
- descriptor: {{explanandum_descriptor}}

INSULT CLASS under consideration: {{insult}}
STATE under consideration: {{state}}
If the insult class or state is "any", treat that axis as "consider across the classes/states where this descriptor is reported, and mark state-dependence wherever direction flips by acute/tardive/withdrawal state or dose phase".

TASK RULES:
- Do not explain the syndrome label. Explain the descriptor named above, and say which mechanisms are shared with the motor component and which are not. If the literature cannot discriminate, say so; that is a finding.
- A mechanism that accounts for the motor component (urge to move, pacing) but not the named descriptor — or the reverse — must restrict its COMPONENTS line accordingly.
- Prefer mechanism-level over drug-level statements. Drugs may appear as evidence, never as the headline.
- Do not include a summary essay before or after the blocks. Blocks only.

DELIVERABLE: 4-8 mechanism blocks, formatted EXACTLY as:

### M1. <short mechanism name>
TARGET: <receptor, circuit, cell type or system>
SYSTEM: <dopaminergic | serotonergic | noradrenergic | GABAergic | glutamatergic | neuroimmune | endocrine/metabolic | other>
EXPLAINS: <comma-separated ids from this fixed vocabulary ONLY: inner_restlessness, sleep, appetite_gi, terror_panic, muscle_tension_pain, burning_electric, pacing_motor, suicidality, depression_anhedonia, cognitive — plus the explanandum id {{explanandum_id}} and/or "core" where true>
DIRECTION: <overactive | underactive | dysregulated | state-dependent> in akathisia
INTERVENTION DIRECTION: <reduce | enhance | normalize | depends>
COMPONENTS: <one or more of: subjective | motor | autonomic | temporal — which component(s) of the explanandum this mechanism accounts for>
STATE: <acute | tardive | withdrawal | chronic | any>
WHY: <2-3 sentences of mechanistic reasoning - the load-bearing logic>
KEY EVIDENCE: <1-3 citations: author, year, journal - only papers you are confident exist; write "inference" if the mechanism rests on reasoning without solid literature>
TEST: <one observation that would weaken this hypothesis>

Rules of the deliverable:
- EXPLAINS takes ids only, exactly as spelled above — no free-text descriptions, no numbering, no extra words.
- Extract nothing about persons; this is mechanism mapping from aggregate descriptors.
- If two of your mechanisms genuinely conflict, keep both and say so in WHY; the pipeline tracks disagreements across asks.