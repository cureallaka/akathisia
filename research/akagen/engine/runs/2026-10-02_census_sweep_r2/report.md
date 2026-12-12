# akagen engine run report — 2026-10-02_census_sweep_r2

**HYPOTHESIS WING — a model-consistency question ledger for mechanistic hypothesis generation. Nothing here is evidence, nothing is treatment guidance, and no entry is a reason for any person to start, stop, or change a medication (AGENTS.md rules 1, 5).**


- mode: census-gen1-sweep-v1 | cap: 21 | profile: <account> | generated: 2026-10-03T17:35:17.753Z
- asks in tranche: 21; records this run: 21
- statuses: {"extracted":21}
- ask latency seconds: min 57.9, max 100.8
- oe_health checks recorded: 27 (see health.jsonl)

## Per cell

Per-cell detail (mechanisms named, components, conflicts, evidence): report_cells.md (21 cell(s)).

## Morning read (first screen)

- frontier statuses (family-id basis, persisted by build_families): {"unasked":579,"contested":22,"frozen":4,"extracted":86}
- frozen/contested cells: A:S-terror-ego-alien@any@acute [conflict]; A:S-terror-ego-alien@any@tardive; A:S-terror-ego-alien@any@withdrawal [conflict]; A:S-terror-ego-alien@any@chronic [conflict]; A:S-terror-ego-alien@any@any; A:S-no-sleep-relief@any@any; A:S-familiar-unrecognizable@any@any [conflict]; A:S-pressure-buildup@any@any [conflict]; A:S-current-flooding@any@chronic [conflict]; A:S-current-flooding@any@any [conflict]; A:S-wired-exhausted@any@any; A:P-pressured-speech@any@any [conflict]; A:P-autonomic-surge@any@acute [conflict]; A:P-autonomic-surge@any@chronic [conflict]; A:P-autonomic-surge@any@any [conflict]; A:P-early-morning-surge@any@any [conflict]; A:T-single-exposure-onset@any@any [conflict]; A:T-windows-waves@any@acute [conflict]; A:T-windows-waves@any@tardive [conflict]; A:T-windows-waves@any@any [conflict]; A:T-failed-adaptation@any@any [conflict]; A:X-shared-core@any@any [conflict]; B:d2-antagonist-antiemetic@acute [conflict]; B:ssri-snri@acute [conflict]; B:any@chronic [conflict]; R:P-autonomic-surge [conflict]
- negative-control observation (D5, TWO control asks total — NOT a base rate; with n≤2 no family under ~20 consultations has a meaningful rate): locus coeruleus noradrenergic hyperactivity 2/76 consults (2.6%); 5-HT2A/2C serotonergic dopamine suppression 1/39 consults (2.6%); striatal direct-indirect pathway motor imbalance 2/14 consults (14.3%); circadian dopaminergic rhythm dysregulation 1/12 consults (8.3%); sensorimotor gating motion override 1/6 consults (16.7%); central chemoreceptor acid-sensing hyperactivation 1/3 consults (33.3%)

### Families (top 20 of 142 registry-wide; observed in night r1: 89)

| family | consults | status | direction | explains |
|---|---|---|---|---|
| locus coeruleus noradrenergic hyperactivity | 76 | replicated | overactive | terror_panic, sleep, core, pacing_motor, burning_electric, inner_restlessness, cognitive, muscle_tension_pain, suicidality |
| GABAergic disinhibition and hypofunction | 50 | replicated | underactive | inner_restlessness, terror_panic, sleep, muscle_tension_pain, pacing_motor, core, burning_electric, suicidality |
| 5-HT2A/2C serotonergic dopamine suppression | 39 | replicated | overactive | core, pacing_motor, inner_restlessness, terror_panic, sleep, suicidality, burning_electric, depression_anhedonia, muscle_tension_pain |
| nucleus accumbens core-shell mismatch | 32 | contested | dysregulated (CONFLICT) | core, inner_restlessness, pacing_motor, terror_panic, depression_anhedonia, suicidality, muscle_tension_pain |
| anterior insula interoceptive misattribution | 25 | replicated | dysregulated | terror_panic, burning_electric, muscle_tension_pain, cognitive, inner_restlessness, suicidality, core, sleep |
| accumbens D2-MSN glutamatergic remodeling | 22 | replicated | overactive | inner_restlessness, pacing_motor, core, muscle_tension_pain, sleep, terror_panic, depression_anhedonia |
| striatal D2 postsynaptic supersensitivity | 21 | contested | state-dependent (CONFLICT) | core, inner_restlessness, pacing_motor, terror_panic |
| microglial neuroinflammatory priming | 16 | contested | overactive (CONFLICT) | depression_anhedonia, terror_panic, cognitive, sleep, core, muscle_tension_pain, burning_electric, suicidality, pacing_motor |
| striatal direct-indirect pathway motor imbalance | 14 | contested | underactive (CONFLICT) | pacing_motor, core, muscle_tension_pain, inner_restlessness |
| CRH-locus coeruleus stress circuit hyperactivation | 13 | contested | overactive (CONFLICT) | terror_panic, inner_restlessness, burning_electric, sleep, core, suicidality |
| circadian dopaminergic rhythm dysregulation | 12 | replicated | state-dependent | inner_restlessness, sleep, pacing_motor, core, depression_anhedonia |
| mesocorticolimbic dopamine hypofunction | 12 | replicated | underactive | core, depression_anhedonia, inner_restlessness, terror_panic, cognitive, pacing_motor, burning_electric, appetite_gi, sleep |
| nucleus accumbens shell dopamine hypofunction | 12 | replicated | underactive | terror_panic, core, depression_anhedonia, suicidality, inner_restlessness, sleep, pacing_motor |
| amygdala threat circuit hyperactivation | 11 | replicated | overactive | terror_panic, depression_anhedonia, suicidality, burning_electric, sleep |
| circadian HPA-noradrenergic surge dysregulation | 11 | contested | dysregulated (CONFLICT) | terror_panic, depression_anhedonia, sleep, inner_restlessness |
| corticostriatal glutamatergic maladaptive plasticity | 11 | replicated | dysregulated | pacing_motor, inner_restlessness, core, muscle_tension_pain, cognitive |
| brain iron deficiency dopaminergic vulnerability | 10 | contested | dysregulated (CONFLICT) | sleep, pacing_motor, inner_restlessness, muscle_tension_pain, burning_electric |
| periaqueductal gray defensive flight hyperactivation | 9 | replicated | overactive | core, terror_panic, burning_electric, pacing_motor, inner_restlessness, suicidality, sleep, muscle_tension_pain |
| striatal GABAergic interneuron oxidative loss | 8 | contested | dysregulated (CONFLICT) | pacing_motor, cognitive, core |
| striosomal mu-opioid hypofunction | 8 | replicated | dysregulated | inner_restlessness, core, muscle_tension_pain, pacing_motor, depression_anhedonia, terror_panic, sleep |

- flags: chained 22, mapped 2 · statuses {"replicated":34,"contested":42,"proposed":66}

### Contested directions (top 10 of 42)

- nucleus accumbens core-shell mismatch — dysregulated×16, underactive×13, state-dependent×4 (32 consultations)
- striatal D2 postsynaptic supersensitivity — state-dependent×11, overactive×6, dysregulated×5 (21 consultations)
- microglial neuroinflammatory priming — overactive×10, dysregulated×6 (16 consultations)
- striatal direct-indirect pathway motor imbalance — underactive×9, dysregulated×4, overactive×1 (14 consultations)
- CRH-locus coeruleus stress circuit hyperactivation — overactive×7, dysregulated×4, state-dependent×2 (13 consultations)
- circadian HPA-noradrenergic surge dysregulation — dysregulated×6, overactive×3, state-dependent×2 (11 consultations)
- brain iron deficiency dopaminergic vulnerability — dysregulated×5, state-dependent×3, underactive×2 (10 consultations)
- striatal GABAergic interneuron oxidative loss — dysregulated×6, underactive×3 (8 consultations)
- corticolimbic dissociative shutdown — dysregulated×5, state-dependent×2 (7 consultations)
- mesolimbic dopaminergic aberrant salience — dysregulated×4, state-dependent×3 (7 consultations)

### Compound registry (top 12 of 83 canonical classes)

| class | fit | blocks | consults | seeds served |
|---|---|---|---|---|
| Selective 5-HT2A inverse agonists (pimavanserin; investigational nelot | state-dependent | 10 | 7 | 6 |
| Iron repletion | state-dependent | 8 | 8 | 6 |
| Mu-opioid receptor full/partial agonists (methadone, oxycodone, morphi | matches | 6 | 6 | 4 |
| α2δ voltage-gated calcium channel ligands — gabapentinoids | matches | 5 | 5 | 4 |
| D2/D3 partial agonists — aripiprazole, cariprazine, brexpiprazole | opposes | 5 | 5 | 3 |
| VMAT2 inhibitors (valbenazine, deutetrabenazine, tetrabenazine) | opposes | 5 | 5 | 4 |
| Vitamin B6 (pyridoxine) — repletion agent whose mechanism does NOT map | state-dependent | 4 | 4 | 3 |
| α2-adrenergic agonists (clonidine, guanfacine, lofexidine, dexmedetomi | matches | 3 | 3 | 3 |
| 5-HT2A/2C antagonists (mirtazapine, mianserin, ritanserin, cyproheptad | state-dependent | 3 | 3 | 3 |
| Amantadine (uncompetitive NMDA antagonist with dopaminergic actions) | state-dependent | 3 | 3 | 2 |
| D2/D3 dopamine agonists (pramipexole, ropinirole, rotigotine) | opposes | 3 | 3 | 3 |
| Adenosine A2A receptor antagonists (istradefylline, SCH 412348, prelad | matches | 2 | 2 | 2 |

### Cross-insult chain convergence (D4)

- d2-antagonist-antiemetic: 43 chain(s) — top families: locus-coeruleus-noradrenergic-hyperactivity×16, mesolimbic-dopamine-collapse-with-nucleus-accumbens-core-shell-mismatch×10, indirect-pathway-d2-blockade-with-direct-indirect-imbalance×10, anterior-insula-interoceptive-misattribution×10
  terminals: "simultaneous dysphoric urge, motor escape drive, and limbic threat sig" | "hyperarousal without usable energy and pressured output"
- benzodiazepine-withdrawal: 36 chain(s) — top families: gabaergic-disinhibition-and-hypofunction×15, locus-coeruleus-noradrenergic-hyperactivity×9, glutamatergic-ampa-nmda-rebound-hyperexcitability×9, hpa-axis-cortisol-awakening-response-priming-morning-dread×7
  terminals: "autonomic surge (tachycardia, hypertension, sweating) + "wired but exh" | "objectless, ego-alien terror and misrecognition/derealization [34][35]"
- ssri-snri: 23 chain(s) — top families: locus-coeruleus-noradrenergic-hyperactivity×9, 5-ht2a-2c-serotonergic-dopamine-suppression×7, amygdala-crh-threat-circuit-hyperactivation×5, gabaergic-disinhibition-and-hypofunction×3
  terminals: "motor restlessness and urge to move [7][8][12][22]" | "free-floating, ego-alien dread [27][42][47]"
- d2-antagonist-antipsychotic: 15 chain(s) — top families: anterior-insula-interoceptive-misattribution×4, amygdala-crh-threat-circuit-hyperactivation×4, mesolimbic-dopamine-collapse-with-nucleus-accumbens-core-shell-mismatch×3, locus-coeruleus-noradrenergic-hyperactivity×3
  terminals: "continuous ego-alien dread that does not remit with sleep or reassuran" | "co-occurring dread, compulsion to move, and autonomic engagement in th"
- any: 15 chain(s) — top families: locus-coeruleus-noradrenergic-hyperactivity×6, mesolimbic-dopamine-collapse-with-nucleus-accumbens-core-shell-mismatch×3, gabaergic-disinhibition-and-hypofunction×3, indirect-pathway-d2-blockade-with-direct-indirect-imbalance×3
  terminals: "pacing, inner restlessness [8][11][13]" | "restlessness + dysphoria [15][35][11]"
- polypharmacy-stack: 8 chain(s) — top families: gabaergic-disinhibition-and-hypofunction×4, mesolimbic-dopamine-collapse-with-nucleus-accumbens-core-shell-mismatch×2, indirect-pathway-d2-blockade-with-direct-indirect-imbalance×2, amygdala-crh-threat-circuit-hyperactivation×2
  terminals: "inner pressure discharged as pacing that only partially relieves" | "sustained ego-alien dread that tags familiar percepts as threatening, "
- vmat2-depleter: 8 chain(s) — top families: locus-coeruleus-noradrenergic-hyperactivity×3, mesolimbic-dopamine-collapse-with-nucleus-accumbens-core-shell-mismatch×2, amygdala-crh-threat-circuit-hyperactivation×2, indirect-pathway-d2-blockade-with-direct-indirect-imbalance×2
  terminals: "continuous ego-alien visceral dysphoria not indexed to any thought con" | "stereotyped pacing, foot shuffling, pressured psychomotor output that "
- opioid-withdrawal: 6 chain(s) — top families: striatal-opioid-striosomal-d1-pathway-dysregulation×3, spinal-dorsal-horn-sensory-disinhibition×2, amygdala-crh-threat-circuit-hyperactivation×2, locus-coeruleus-noradrenergic-hyperactivity×1
  terminals: "co-occurring autonomic surge, hyperarousal-with-fa" | "compulsive urge to move and pacing that voluntary movement on"

- extraction decisions: all first-attempt gemini
- ABORT events recorded this run (see abort.log)

## Treatment-language review (maintainer)

Phase C names compound classes by design (§4.4); the lexicon below lists ACTION framings (low-dose, taper, adjunct, repletion, route) that appeared inside quoted answer content. These are flags for maintainer review, not deletions — provenance stays verbatim (AGENTS.md rule 4). Hard recommendation syntax, if any, fails check.mjs.

- no action-framing strings detected in claim content

- extraction cost (OpenRouter, this run): $6.1871

Nothing in this report is evidence, treatment guidance, or a recommendation to any person. Scores and agreement are model-consistency measures (AGENTS.md rule 5).
