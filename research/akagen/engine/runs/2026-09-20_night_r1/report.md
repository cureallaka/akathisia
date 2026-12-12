# akagen engine run report — 2026-09-20_night_r1

**HYPOTHESIS WING — a model-consistency question ledger for mechanistic hypothesis generation. Nothing here is evidence, nothing is treatment guidance, and no entry is a reason for any person to start, stop, or change a medication (AGENTS.md rules 1, 5).**


- mode: ranked | cap: 50 | profile: <account> | generated: 2026-09-21T05:28:56.634Z
- asks in tranche: 50; records this run: 50
- statuses: {"extracted":50}
- ask latency seconds: min 54, max 412.3
- oe_health checks recorded: 3 (see health.jsonl)

## Per cell

### A:X-shared-core@any@any

- ask: extracted | profile: osler | latency: 82.8s | article: <id>
- why_now: A:X-shared-core@any@any (status unasked, profile <account>) — §4.2 priority #5; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Mesostriatal/mesolimbic D2 hypofunction (nucleus accumbens shell vs core dissociation) — underactive [components: subjective, motor] [state: acute]
  - Locus coeruleus–noradrenergic hyperactivity (autonomic + arousal driver) — overactive [components: autonomic, subjective] [state: any]
  - 5-HT2A–mediated suppression of midbrain dopamine (serotonergic route into the same low-DA state) — overactive [components: subjective, motor] [state: acute]
  - α2-adrenergic/5-HT2A cross-talk failure (a candidate binder of subjective, motor, and autonomic limbs) — dysregulated [components: subjective, motor, autonomic] [state: any]
  - Amygdala-centered limbic dysconnectivity under D2 blockade (subjective-terror generator) — dysregulated [components: subjective] [state: acute]
  - GABAergic hypofunction / glutamatergic rebound (withdrawal-emergent hyperexcitability) — state-dependent [components: subjective, autonomic, motor] [state: withdrawal]
  - Brain iron–dependent dopamine synthesis deficit (susceptibility/temporal modifier) — underactive [components: motor, temporal] [state: chronic]
- components covered: subjective, motor, autonomic, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:P-pressured-speech@any@any

- ask: extracted | profile: osler | latency: 78.5s | article: <id>
- why_now: A:P-pressured-speech@any@any (status unasked, profile <account>) — descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Locus coeruleus noradrenergic hyperactivity — overactive [components: motor, subjective]
  - Serotonergic activation syndrome (5-HT drive on frontal/mesocortical circuits) — overactive [components: motor, subjective]
  - Mesolimbic dopamine overactivity / disinhibition — state-dependent [components: motor, subjective]
  - Dopamine-deficiency (nigrostriatal D2 blockade) — the classic MOTOR akathisia lesion, and why it does NOT account for pressured speech — underactive [components: motor]
  - GABAergic disinhibition / hyperexcitable arousal state (benzodiazepine-withdrawal context) — underactive [components: motor, subjective, autonomic]
  - Vigilance/arousal dysregulation (autoregulatory hyperarousal) — dysregulated [components: motor, subjective, temporal]
- components covered: motor, subjective, autonomic, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:S-familiar-unrecognizable@any@any

- ask: extracted | profile: osler | latency: 85.1s | article: <id>
- why_now: A:S-familiar-unrecognizable@any@any (status unasked, profile <account>) — descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Cortico-limbic emotional disconnection (depersonalization–derealization) — dysregulated [components: subjective] [state: any]
  - Locus coeruleus–noradrenergic hyperarousal and threat tagging — overactive [components: subjective, autonomic, temporal]
  - Amygdala hyperresponsivity to faces under acute fear — overactive [components: subjective] [state: acute]
  - Loss of the affective familiarity signal (Capgras-type disconnection) — dysregulated [components: subjective] [state: any]
  - Dopaminergic aberrant salience and misattribution — state-dependent [components: subjective, motor] [state: acute]
  - NMDA/glutamatergic dissociative mechanism — dysregulated [components: subjective] [state: any]
- components covered: subjective, autonomic, temporal, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:T-failed-adaptation@any@any

- ask: extracted | profile: osler | latency: 65.5s | article: <id>
- why_now: A:T-failed-adaptation@any@any (status unasked, profile <account>) — descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - D2 receptor supersensitivity / maladaptive homeostatic plasticity — dysregulated [components: temporal, motor, subjective] [state: chronic]
  - Persistent hyperglutamatergic state from astroglial GLT-1 retraction — overactive [components: temporal, motor, subjective] [state: chronic]
  - Mesolimbic dopamine hypofunction (accumbens core/shell) — underactive [components: subjective, motor] [state: acute]
  - Corticolimbic circuit remodeling underlying persistent subjective symptoms — dysregulated [components: temporal, subjective] [state: chronic]
  - Neuroinflammatory / microglial priming as maladaptive slow adaptation — dysregulated [components: temporal, subjective, autonomic] [state: chronic]
  - Serotonergic (5-HT2A) suppression of striatal dopamine release — overactive [components: subjective, motor] [state: acute]
- components covered: temporal, motor, subjective, autonomic; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:T-single-exposure-onset@any@any

- ask: extracted | profile: osler | latency: 69.4s | article: <id>
- why_now: A:T-single-exposure-onset@any@any (status unasked, profile <account>) — descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Rapid mesostriatal D2 receptor blockade lowering ventral striatal dopamine tone — underactive [components: subjective, motor, temporal] [state: acute]
  - Nucleus accumbens shell/core dissociation generating dysphoric urge without proportionate movement — dysregulated [components: subjective] [state: any]
  - 5-HT2A-mediated suppression of striatal dopamine release — overactive [components: subjective, motor, temporal] [state: acute]
  - Locus coeruleus–noradrenergic hyperactivity driving arousal/terror — overactive [components: subjective, autonomic] [state: acute]
  - GABAergic hypofunction / insufficient inhibitory gating — underactive [components: subjective, motor] [state: acute]
  - Triggered maladaptive plasticity / aversive sensitization explaining persistence beyond drug clearance — dysregulated [components: temporal, subjective] [state: chronic]
- components covered: subjective, motor, temporal, autonomic; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:T-windows-waves@any@any

- ask: extracted | profile: osler | latency: 82.9s | article: <id>
- why_now: A:T-windows-waves@any@any (status unasked, profile <account>) — descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Circadian/diurnal dopamine–serotonin phase modulation — state-dependent [components: temporal, subjective] [state: any]
  - Pharmacokinetic dose-cycle / receptor-occupancy troughs — state-dependent [components: temporal, subjective, motor] [state: acute]
  - Dopamine receptor supersensitivity / D2High–D2Low re-equilibration — dysregulated [components: temporal, motor]
  - Maladaptive glutamatergic/astroglial homeostatic plasticity in accumbens D2-MSNs — overactive [components: temporal, motor, subjective]
  - Withdrawal/rebound receptor re-equilibration dynamics — state-dependent [components: temporal, subjective, autonomic] [state: withdrawal]
  - HPA/neuroimmune feedback oscillation (glucocorticoid–cytokine loop) — dysregulated [components: temporal, subjective, autonomic]
- components covered: temporal, subjective, motor, autonomic; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:S-terror-ego-alien@any@acute

- ask: extracted | profile: osler | latency: 63.8s | article: <id>
- why_now: A:S-terror-ego-alien@any@acute (status unasked, profile <account>) — §4.2 priority #1; descriptor mapping: unmapped, aggregate burden 1884; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Mesolimbic/mesocortical D2 blockade producing dysphoria dissociable from nigrostriatal motor akathisia — underactive [components: subjective, temporal] [state: acute]
  - Locus coeruleus–amygdala noradrenergic hyperactivity generating ego-alien visceral terror — overactive [components: subjective, autonomic, temporal] [state: acute]
  - Direct amygdala threat-circuit activation as the substrate of ego-alien, non-cognitive fear — overactive [components: subjective, autonomic, temporal] [state: acute]
  - 5-HT2A-mediated inhibition of dopamine release coupling serotonergic drive to dysphoric akathisia — overactive [components: subjective, temporal] [state: acute]
  - GABAergic disinhibition releasing limbic threat and arousal circuits — underactive [components: subjective, motor, temporal] [state: acute]
  - Interoceptive/insular mislabeling rendering visceral arousal as ego-alien terror — dysregulated [components: subjective, autonomic] [state: acute]
- components covered: subjective, temporal, autonomic, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:S-terror-ego-alien@any@chronic

- ask: extracted | profile: osler | latency: 80.4s | article: <id>
- why_now: A:S-terror-ego-alien@any@chronic (status unasked, profile <account>) — §4.2 priority #1; descriptor mapping: unmapped, aggregate burden 1884; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Tonic locus coeruleus–noradrenergic hyperactivity driving an ego-alien threat state — overactive [components: subjective, autonomic, temporal] [state: any]
  - Mesolimbic/ventral-striatal dopamine hypofunction generating dysphoric aversion — state-dependent [components: subjective, temporal] [state: acute]
  - Dorsal striatal D2 blockade — a motor mechanism that does NOT explain the terror — underactive [components: motor] [state: acute]
  - Interoceptive/salience-network dysregulation encoding the "visceral, ego-alien" quality — dysregulated [components: subjective, autonomic] [state: chronic]
  - Serotonergic 5-HT2A/2C dysregulation over dopaminergic and limbic tone — dysregulated [components: subjective, autonomic] [state: any]
  - Tardive dopaminergic supersensitivity / withdrawal-emergent dysregulation — state-dependent [components: subjective, motor, temporal] [state: tardive]
  - GABAergic hypofunction / withdrawal-related disinhibition — underactive [components: subjective, motor] [state: withdrawal]
- components covered: subjective, autonomic, temporal, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-terror-ego-alien@any@tardive

- ask: extracted | profile: osler | latency: 87.1s | article: <id>
- why_now: A:S-terror-ego-alien@any@tardive (status unasked, profile <account>) — §4.2 priority #1; descriptor mapping: unmapped, aggregate burden 1884; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Locus coeruleus–noradrenergic tonic hyperactivity — overactive [components: subjective, autonomic, temporal] [state: any]
  - Anterior-insula interoceptive/salience misattribution — dysregulated [components: subjective, autonomic] [state: any]
  - Mesolimbic (ventral striatal) dopamine hypofunction — underactive [components: subjective] [state: acute]
  - Tardive D2/D3 supersensitivity and maladaptive cortico-striatal plasticity — overactive [components: motor] [state: tardive]
  - Amygdalar GABAergic hypofunction / disinhibition — underactive [components: subjective, autonomic, temporal] [state: any]
  - Neuroinflammatory–glutamatergic excitotoxic remodeling — dysregulated [components: temporal, subjective] [state: tardive]
- components covered: subjective, autonomic, temporal, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:S-terror-ego-alien@any@withdrawal

- ask: extracted | profile: osler | latency: 78.7s | article: <id>
- why_now: A:S-terror-ego-alien@any@withdrawal (status unasked, profile <account>) — §4.2 priority #1; descriptor mapping: unmapped, aggregate burden 1884; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Locus coeruleus noradrenergic hyperactivity (withdrawal-driven) — overactive [components: subjective, autonomic, temporal] [state: withdrawal]
  - Mesolimbic dopamine hypofunction in the ventral striatal shell — state-dependent [components: subjective]
  - Accumbens D2-MSN hyperactivity / dopamine supersensitivity (withdrawal-emergent) — overactive [components: subjective, temporal] [state: withdrawal]
  - Aberrant interoceptive salience in insula–amygdala circuitry — dysregulated [components: subjective, autonomic] [state: any]
  - GABA_A hypofunction / benzodiazepine-receptor withdrawal — underactive [components: subjective, autonomic, temporal] [state: withdrawal]
  - Serotonergic dysregulation (5-HT2A/5-HT2C excess, 5-HT1A insufficiency) — dysregulated [components: subjective] [state: acute]
- components covered: subjective, autonomic, temporal; not addressed by any block: motor
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:P-autonomic-surge@any@acute

- ask: extracted | profile: osler | latency: 54s | article: <id>
- why_now: A:P-autonomic-surge@any@acute (status unasked, profile <account>) — §4.2 priority #2; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (5):
  - Locus coeruleus–noradrenergic hyperactivity driving central sympathetic outflow — overactive [components: autonomic, subjective, temporal] [state: acute]
  - Mesolimbic/accumbens dopamine depletion triggering compensatory adrenergic mismatch — underactive [components: subjective, motor, autonomic] [state: acute]
  - Serotonergic (5-HT2A) drive suppressing dopamine and amplifying anxious autonomic arousal — overactive [components: subjective, autonomic] [state: acute]
  - GABAergic disinhibition of arousal/autonomic circuits — underactive [components: subjective, autonomic] [state: acute]
  - Direct peripheral adrenergic/cholinergic receptor blockade (state- and dose-dependent autonomic distortion) — dysregulated [components: autonomic] [state: any]
- components covered: autonomic, subjective, temporal, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 5 block(s) rest on "inference" or no citation

### A:P-autonomic-surge@any@chronic

- ask: extracted | profile: osler | latency: 64.1s | article: <id>
- why_now: A:P-autonomic-surge@any@chronic (status unasked, profile <account>) — §4.2 priority #2; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Locus coeruleus–noradrenergic hyperactivity driving central sympathetic outflow — overactive [components: autonomic, subjective, temporal]
  - Ventral-striatal dopamine deficit triggering compensatory adrenergic drive — dysregulated [components: motor, autonomic, subjective]
  - α1-adrenergic receptor signaling imbalance — dysregulated [components: autonomic]
  - Central autonomic network / interoceptive misattribution (brain–heart axis) — dysregulated [components: autonomic, subjective]
  - 5-HT2A-mediated dopamine suppression with serotonergic sympathoexcitation — overactive [components: autonomic, subjective]
  - Direct peripheral autonomic effects of the offending drug (confound / competing driver) — state-dependent [components: autonomic]
- components covered: autonomic, subjective, temporal, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:P-autonomic-surge@any@tardive

- ask: extracted | profile: <account> | latency: 308.4s | article: <id>
- why_now: A:P-autonomic-surge@any@tardive (status unasked, profile <account>) — §4.2 priority #2; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Locus coeruleus noradrenergic hyperactivity driving central sympathoexcitation — overactive [components: autonomic, subjective] [state: any]
  - Loss of hypothalamic dopaminergic sympathoinhibition — underactive [components: autonomic]
  - Tardive postsynaptic dopamine supersensitivity — directional flip largely confined to the motor component — state-dependent [components: motor, temporal, autonomic] [state: tardive]
  - Central autonomic network / interoceptive prediction-error dysregulation — dysregulated [components: autonomic, subjective, motor] [state: any]
  - CRF–amygdala–LC stress-axis recruitment — overactive [components: autonomic, subjective, motor] [state: any]
  - Serotonergic (5-HT2A/5-HT2C) sympathoexcitation — insult-class dependent — overactive [components: autonomic, motor] [state: any]
  - GABAergic disinhibition / withdrawal-emergent hyperexcitability — underactive [components: autonomic, subjective, motor] [state: withdrawal]
- components covered: autonomic, subjective, motor, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:P-autonomic-surge@any@withdrawal

- ask: extracted | profile: <account> | latency: 293.1s | article: <id>
- why_now: A:P-autonomic-surge@any@withdrawal (status unasked, profile <account>) — §4.2 priority #2; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Locus coeruleus noradrenergic disinhibition — state-dependent [components: autonomic, subjective, motor] [state: withdrawal]
  - GABAergic disinhibition of the LC and brainstem (sedative-hypnotic withdrawal) — state-dependent [components: autonomic, subjective] [state: withdrawal]
  - CRF–LC feed-forward stress axis — overactive [components: autonomic, subjective, motor] [state: withdrawal]
  - Cholinergic rebound supersensitivity (anticholinergic-drug withdrawal) — overactive [components: autonomic] [state: withdrawal]
  - Serotonergic–noradrenergic co-overactivation on SRI cessation — overactive [components: autonomic, subjective] [state: withdrawal]
  - Dopaminergic D2 supersensitivity / NAc core–shell mismatch (MOTOR-restricted) — state-dependent [components: motor, subjective] [state: withdrawal]
  - Interoceptive misappraisal (insula–vmPFC) of adrenergic arousal — dysregulated [components: subjective, autonomic] [state: any]
- components covered: autonomic, subjective, motor; not addressed by any block: temporal
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-pressure-buildup@any@acute

- ask: extracted | profile: <account> | latency: 316.8s | article: <id>
- why_now: A:S-pressure-buildup@any@acute (status unasked, profile <account>) — §4.2 priority #3; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Locus coeruleus noradrenergic hyperarousal with NAc-shell adrenergic overdrive — overactive [components: subjective, autonomic] [state: acute]
  - Mesolimbic hypodopaminergia with NAc core–shell mismatch (drive without discharge) — underactive [components: subjective] [state: acute]
  - Serotonergic 5-HT2C/5-HT2A suppression of dopamine (final common path for non-D2 insults) — overactive [components: subjective] [state: acute]
  - Interoceptive / insular salience-network amplification (urge-for-action read-out) — dysregulated [components: subjective, temporal] [state: any]
  - GABAergic hypofunction / cortical disinhibition — state-dependent [components: subjective, autonomic] [state: acute]
  - Striatal µ-opioid striosome–pallidal restlessness circuit (shared urge substrate) — dysregulated [components: subjective, motor] [state: any]
  - Subthalamic / hyperdirect glutamatergic stop-signal dysfunction (motor tension only — discriminating restriction) — dysregulated [components: motor] [state: acute]
- components covered: subjective, autonomic, temporal, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-pressure-buildup@any@chronic

- ask: extracted | profile: <account> | latency: 357.7s | article: <id>
- why_now: A:S-pressure-buildup@any@chronic (status unasked, profile <account>) — §4.2 priority #3; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Interoceptive prediction-error accumulation (anterior insula / salience network) — dysregulated [components: subjective, temporal, autonomic] [state: chronic]
  - Mesocortical/mesolimbic D2 hypodopaminergia in ventral striatum — underactive [components: subjective, temporal] [state: chronic]
  - Locus coeruleus noradrenergic tonic hyperarousal — overactive [components: subjective, autonomic, temporal] [state: any]
  - Failed hyperdirect-pathway urge suppression (subthalamic "brake") — dysregulated [components: subjective, motor, temporal] [state: chronic]
  - Opioid-responsive striosomal MOR/D1–entopeduncular pathway — dysregulated [components: subjective, motor] [state: chronic]
  - A11 diencephalospinal dopaminergic disinhibition of the dorsal horn — underactive [components: subjective, autonomic] [state: chronic]
  - GABAergic disinhibition of sensorimotor/limbic gating — underactive [components: subjective, motor, temporal] [state: chronic]
- components covered: subjective, temporal, autonomic, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-pressure-buildup@any@tardive

- ask: extracted | profile: <account> | latency: 323.4s | article: <id>
- why_now: A:S-pressure-buildup@any@tardive (status unasked, profile <account>) — §4.2 priority #3; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Interoceptive prediction-error failure in the salience network (anterior insula–ACC) — dysregulated [components: subjective, temporal, autonomic] [state: any]
  - Mesocorticolimbic dopamine hypofunction without tolerance (subjective–motor dissociation) — underactive [components: subjective, temporal] [state: chronic]
  - Nucleus accumbens core–shell mismatch with noradrenergic shell drive — dysregulated [components: subjective, temporal, motor] [state: any]
  - Locus coeruleus noradrenergic hyperactivity driving limbic/autonomic arousal — overactive [components: subjective, autonomic] [state: acute]
  - Tardive dopaminergic supersensitivity / synaptic upregulation (D3-biased, presynaptic amplification) — state-dependent [components: motor] [state: tardive]
  - Spinal/diencephalospinal (A11) dopaminergic–D3 sensory disinhibition — underactive [components: subjective, autonomic] [state: any]
  - GABAergic inhibitory-gating failure (accumulation-and-discharge dynamic) — underactive [components: subjective, temporal, motor] [state: chronic]
- components covered: subjective, temporal, autonomic, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-pressure-buildup@any@withdrawal

- ask: extracted | profile: <account> | latency: 259.3s | article: <id>
- why_now: A:S-pressure-buildup@any@withdrawal (status unasked, profile <account>) — §4.2 priority #3; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Locus coeruleus noradrenergic surge (withdrawal disinhibition) — overactive [components: subjective, autonomic, temporal] [state: withdrawal]
  - Glutamatergic rebound hyperexcitability (AMPA/NMDA upregulation) — overactive [components: subjective, autonomic, temporal] [state: withdrawal]
  - Loss of GABAergic inhibitory gain control — underactive [components: subjective, motor] [state: withdrawal]
  - Mesolimbic dopamine dysregulation — NAc core/shell mismatch (state-dependent, direction flips) — state-dependent [components: subjective, motor] [state: any]
  - Aberrant interoceptive-salience processing (anterior insula read-out) — dysregulated [components: subjective] [state: any]
  - Neuroimmune / microglial destabilization of excitatory–inhibitory balance (emerging) — dysregulated [components: subjective, temporal] [state: withdrawal]
- components covered: subjective, autonomic, temporal, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:S-no-sleep-relief@any@acute

- ask: extracted | profile: <account> | latency: 259.7s | article: <id>
- why_now: A:S-no-sleep-relief@any@acute (status unasked, profile <account>) — §4.2 priority #4; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Tonic ventral-striatal dopamine hypofunction from continuous D2 occupancy — underactive [components: subjective, temporal] [state: acute]
  - Locus coeruleus noradrenergic hyperactivity that persists into NREM sleep — overactive [components: subjective, autonomic, temporal] [state: acute]
  - Extended-amygdala / BNST sustained-threat circuit generating objectless dread — overactive [components: subjective, temporal] [state: acute]
  - HPA-axis / cortisol awakening response priming morning dread — dysregulated [components: subjective, temporal] [state: acute]
  - Serotonergic 5-HT2C-mediated suppression of dopamine neurons (SSRI/SNRI insult route) — state-dependent [components: subjective, motor, temporal] [state: acute]
  - GABAergic hypofunction with loss of inhibitory limbic tone — underactive [components: subjective, temporal] [state: acute]
- components covered: subjective, temporal, autonomic, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:S-no-sleep-relief@any@chronic

- ask: extracted | profile: <account> | latency: 273s | article: <id>
- why_now: A:S-no-sleep-relief@any@chronic (status unasked, profile <account>) — §4.2 priority #4; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Mesolimbic dopamine hypofunction in the nucleus accumbens shell — underactive [components: subjective, temporal] [state: chronic]
  - Tonic locus coeruleus–limbic noradrenergic hyperactivity that fails to quiesce in sleep — overactive [components: subjective, temporal, autonomic] [state: chronic]
  - D2 blockade–induced REM suppression with failed overnight fear-extinction consolidation — dysregulated [components: temporal, subjective] [state: chronic]
  - Sustained amygdala activation and fear-ensemble intrusion during sleep — overactive [components: subjective, temporal] [state: chronic]
  - CRH/HPA-axis hyperactivation as a distress→sleep-fragmentation→waking-dread loop — overactive [components: temporal, autonomic, subjective] [state: chronic]
  - Serotonergic 5-HT2A/2C signaling: anxiety generation plus sleep-architecture disruption with on-waking 5-HT2A upregulation — overactive [components: subjective, temporal] [state: chronic]
  - Ventral striatal dynorphin/κ-opioid–driven aversion (dysphoric-dominant affect) — dysregulated [components: subjective] [state: chronic]
- components covered: subjective, temporal, autonomic; not addressed by any block: motor
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-no-sleep-relief@any@tardive

- ask: extracted | profile: <account> | latency: 343.6s | article: <id>
- why_now: A:S-no-sleep-relief@any@tardive (status unasked, profile <account>) — §4.2 priority #4; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Locus coeruleus noradrenergic hyperactivity with preserved NREM firing — overactive [components: subjective, temporal, autonomic] [state: any]
  - CRH–central extended amygdala sustained-anxiety circuit — dysregulated [components: subjective, temporal]
  - Mesolimbic/mesocortical dopamine hypofunction (nucleus accumbens shell) — underactive [components: subjective, motor]
  - Tardive dopamine supersensitivity / accumbal D2-MSN glutamatergic plasticity — dysregulated [components: temporal, subjective] [state: tardive]
  - HPA-axis dysregulation / cortisol awakening response — dysregulated [components: temporal, subjective]
  - GABAergic hypofunction / loss of inhibitory sleep-related gating — underactive [components: subjective, temporal, motor] [state: acute]
  - Serotonergic 5-HT2C/5-HT2A dysregulation of dopamine — overactive [components: subjective, motor] [state: any]
- components covered: subjective, temporal, autonomic, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-no-sleep-relief@any@withdrawal

- ask: extracted | profile: <account> | latency: 362.4s | article: <id>
- why_now: A:S-no-sleep-relief@any@withdrawal (status unasked, profile <account>) — §4.2 priority #4; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (8):
  - Locus coeruleus noradrenergic rebound driving the LC→basolateral amygdala β-adrenergic fear circuit — overactive [components: subjective, temporal, autonomic] [state: withdrawal]
  - Loss of slow-wave-sleep-dependent overnight anxiolysis (GABAergic PZ→LPB→ovBNST brake) — underactive [components: subjective, temporal] [state: withdrawal]
  - GABA-A hypofunction with AMPA/NMDA glutamatergic hyperexcitability (tonic, state-independent excitatory drive) — dysregulated [components: subjective, temporal, autonomic] [state: withdrawal]
  - HPA-axis / cortisol-awakening-response dysregulation (CRF rebound) — overactive [components: subjective, temporal] [state: withdrawal]
  - Amygdala fear-ensemble hyperactivity persisting across sleep — overactive [components: subjective, temporal] [state: any]
  - Mesolimbic dopamine dysregulation — nucleus accumbens shell (aversion) vs core (motor), with a state-dependent direction flip — state-dependent [components: subjective] [state: withdrawal]
  - Orexin/hypocretin arousal–fear coupling at the sleep–wake transition — overactive [components: subjective, temporal, autonomic] [state: any]
  - Serotonergic rebound on discontinuation — DRN 5-HT hyperactivity plus 5-HT2A-mediated striatal dopamine inhibition — state-dependent [components: subjective, temporal] [state: withdrawal]
- components covered: subjective, temporal, autonomic; not addressed by any block: motor
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 8 block(s) rest on "inference" or no citation

### A:X-shared-core@any@acute

- ask: extracted | profile: <account> | latency: 269.2s | article: <id>
- why_now: A:X-shared-core@any@acute (status unasked, profile <account>) — §4.2 priority #5; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Locus coeruleus noradrenergic hyperactivity as the tripartite binder — overactive [components: subjective, autonomic, motor] [state: acute]
  - Nucleus accumbens core–shell dopamine/noradrenaline mismatch — dysregulated [components: subjective, motor, autonomic] [state: acute]
  - Nigrostriatal / accumbens-core indirect-pathway activation (motor-only) — underactive [components: motor] [state: acute]
  - Salience-network / amygdala–insula–periaqueductal gray disinhibition — dysregulated [components: subjective, autonomic, motor, temporal] [state: acute]
  - Serotonergic 5-HT2C/2A-mediated dopamine suppression (insult-general) — overactive [components: subjective, motor] [state: acute]
  - GABAergic disinhibition of midbrain defensive circuitry — underactive [components: subjective, autonomic, motor] [state: acute]
  - Endogenous opioid / striatal μ-opioid-receptor hypofunction (restlessness core) — underactive [components: subjective, motor] [state: acute]
- components covered: subjective, autonomic, motor, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:X-shared-core@any@chronic

- ask: extracted | profile: <account> | latency: 279.2s | article: <id>
- why_now: A:X-shared-core@any@chronic (status unasked, profile <account>) — §4.2 priority #5; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Locus coeruleus–noradrenergic hyperactivity as a tri-component amplifier — overactive [components: subjective, autonomic] [state: any]
  - Disinhibition of the periaqueductal gray defensive column — overactive [components: subjective, motor, autonomic] [state: any]
  - Mesolimbic/mesocortical dopamine hypofunction (ventral striatal core/shell mismatch) — underactive [components: subjective, motor] [state: any]
  - Serotonergic (5-HT2C/5-HT2A) suppression of dopamine and disinhibition of defensive circuits — state-dependent [components: subjective, motor] [state: acute]
  - Striatal μ-opioid-receptor-expressing neuron dysfunction (shared restlessness substrate) — dysregulated [components: motor, subjective] [state: chronic]
  - Allostatic-interoceptive / salience-network dysregulation (cortical binding of urge, terror, and autonomic signal) — dysregulated [components: subjective, temporal, motor] [state: chronic]
  - GABAergic hypofunction with compensatory glutamatergic hyperexcitability (withdrawal-emergent axis) — state-dependent [components: subjective, motor, autonomic] [state: withdrawal]
- components covered: subjective, autonomic, motor, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:X-shared-core@any@tardive

- ask: extracted | profile: <account> | latency: 301.1s | article: <id>
- why_now: A:X-shared-core@any@tardive (status unasked, profile <account>) — §4.2 priority #5; descriptor mapping: unmapped; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Locus coeruleus noradrenergic hyperactivity as the shared convergence node — overactive [components: subjective, motor, autonomic] [state: acute]
  - CRH→LC→amygdala positive-feedback loop (the terror–autonomic pairing) — overactive [components: subjective, autonomic] [state: any]
  - Nucleus accumbens core–shell dopaminergic mismatch — underactive [components: subjective, motor, autonomic] [state: acute]
  - Mesocortical/mesolimbic D2 blockade without tolerance (why the subjective terror persists in tardive) — underactive [components: subjective, temporal] [state: tardive]
  - Striatal dopamine D2/D3 receptor supersensitivity (tardive motor driver — conflicts with M4) — overactive [components: motor, temporal] [state: tardive]
  - Tardive structural injury: oxidative stress, GABAergic interneuron loss, and glutamatergic excitotoxicity — dysregulated [components: motor, temporal] [state: tardive]
  - Serotonergic 5-HT2C-mediated dopamine suppression (with 5-HT2A modulation) — overactive [components: subjective, motor] [state: any]
- components covered: subjective, motor, autonomic, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### C:akagen:mesocortical-dopamine-hypofunction-cognitive-impairment

- ask: extracted | profile: <account> | latency: 404.6s | article: <id>
- why_now: C:akagen:mesocortical-dopamine-hypofunction-cognitive-impairment (status unasked, profile <account>) — compound seed from own STRONG cluster; family not yet engaged by any extracted claim (dangling-target rule, §3 rule 4)
- compound-target hypotheses (10):
  - D1 receptor full/partial agonists and D1 positive allosteric modulators — matches
  - Selective norepinephrine transporter inhibitors — atomoxetine — matches
  - α7 / α4β2 nicotinic acetylcholine receptor agonists — matches
  - Modafinil / atypical dopamine transporter inhibitors — state-dependent
  - α2δ voltage-gated calcium channel ligands — gabapentinoids — matches
  - Peripheral voltage-gated sodium channel blockers — Nav1.7 / Nav1.8 — matches
  - Iron repletion — matches
  - Pyridoxine — vitamin B6 — matches
  - μ-opioid receptor agonists — state-dependent
  - Capsaicin / TRPV1 defunctionalizing agonists — state-dependent
- component coverage: not applicable — compound blocks carry no COMPONENTS field (§4.4 block spec); each block names the seed mechanism it serves
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 10 block(s) rest on "inference" or no citation

### C:akagen:striatal-opioid-receptor-neuron-dysfunction-as-a-shared-restlessness-generator

- ask: extracted | profile: <account> | latency: 357.8s | article: <id>
- why_now: C:akagen:striatal-opioid-receptor-neuron-dysfunction-as-a-shared-restlessness-generator (status unasked, profile <account>) — compound seed from own STRONG cluster; family not yet engaged by any extracted claim (dangling-target rule, §3 rule 4)
- compound-target hypotheses (5):
  - Mu-opioid receptor full/partial agonists (methadone, oxycodone, morphine, codeine/propoxyphene) — matches
  - Buprenorphine (partial MOR agonist + kappa-opioid antagonist) — matches
  - Selective kappa-opioid receptor antagonists (aticaprant, navacaprant; nor-BNI as tool) — matches
  - Iron repletion (IV ferric carboxymaltose / ferric derisomaltose; oral iron) — matches
  - Adenosine A1 agonists / A2A antagonists (e.g., A2A antagonist istradefylline; A1-directed tool ligands) — state-dependent
- component coverage: not applicable — compound blocks carry no COMPONENTS field (§4.4 block spec); each block names the seed mechanism it serves
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 5 block(s) rest on "inference" or no citation

### A:S-current-flooding@any@any

- ask: extracted | profile: <account> | latency: 287.7s | article: <id>
- why_now: A:S-current-flooding@any@any (status unasked, profile <account>) — descriptor mapping: speculative, aggregate burden 1445; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Serotonergic rebound hyperexcitability with thalamocortical dysrhythmia (the "electrical" generator) — state-dependent [components: subjective, temporal]
  - Locus coeruleus noradrenergic hyperarousal amplifying somatosensory/interoceptive gain — overactive [components: subjective, autonomic] [state: acute]
  - GABA-A hypofunction / thalamocortical disinhibition (loss of sensory "tone") — underactive [components: subjective] [state: withdrawal]
  - Ventral striatal / mesocortical dopamine deficiency (the shared motor trigger that does NOT explain the sensory percept) — underactive [components: motor, subjective]
  - Aberrant interoception / salience-network (anterior insula) misattribution — the "flooding" phenomenology — dysregulated [components: subjective, autonomic]
  - Peripheral and descending serotonergic sensory-neuron excitation ("blood/bones on fire") — state-dependent
  - Neuroinflammatory central sensitization / cytokine-driven disinhibition — dysregulated [state: any]
- components covered: subjective, temporal, autonomic, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:P-early-morning-surge@any@any

- ask: extracted | profile: <account> | latency: 295.2s | article: <id>
- why_now: A:P-early-morning-surge@any@any (status unasked, profile <account>) — descriptor mapping: speculative; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (6):
  - Circadian dopaminergic trough unmasked by fixed D2 blockade — underactive [components: subjective, motor, temporal] [state: any]
  - Nocturnal melatonin suppression of central dopamine — dysregulated [components: subjective, motor, temporal] [state: any]
  - Pre-dawn CRH/HPA surge driving arousal and dysphoria (cortisol-independent) — overactive [components: subjective, autonomic, temporal] [state: any]
  - Pre-waking locus coeruleus / noradrenergic surge amplifying the dopamine–noradrenaline mismatch — overactive [components: subjective, autonomic, temporal, motor] [state: any]
  - Overnight pharmacokinetic trough / interdose mini-withdrawal — state-dependent [components: subjective, motor, autonomic, temporal] [state: withdrawal]
  - Sleep-state gating: REM sympathetic surges and nocturnal awakenings unmask a motorically silent akathisia — state-dependent [components: subjective, autonomic, temporal] [state: any]
- components covered: subjective, motor, temporal, autonomic; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 6 block(s) rest on "inference" or no citation

### A:S-wired-exhausted@any@any

- ask: extracted | profile: <account> | latency: 291.8s | article: <id>
- why_now: A:S-wired-exhausted@any@any (status unasked, profile <account>) — descriptor mapping: speculative; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Locus coeruleus noradrenergic hyperarousal — overactive [components: subjective, autonomic, temporal] [state: any]
  - Mesocortical–mesolimbic dopaminergic hypofunction — underactive [components: subjective, temporal] [state: any]
  - 5-HT2A-mediated arousal with slow-wave-sleep suppression — overactive [components: subjective, temporal] [state: any]
  - Orexin/hypocretin disinhibition as an arousal amplifier — dysregulated [components: subjective, temporal] [state: any]
  - HPA-axis biphasic dysregulation (hyperarousal → hypocortisolemic fatigue) — state-dependent [components: subjective, autonomic, temporal] [state: acute]
  - Homeostatic sleep debt overridden by arousal drive ("wake-effort" load) — dysregulated [components: temporal, subjective] [state: any]
  - GABAergic hypofunction / withdrawal-emergent hyperexcitability — underactive [components: subjective, autonomic] [state: withdrawal]
- components covered: subjective, autonomic, temporal; not addressed by any block: motor
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-current-flooding@any@acute

- ask: extracted | profile: <account> | latency: 343.1s | article: <id>
- why_now: A:S-current-flooding@any@acute (status unasked, profile <account>) — descriptor mapping: speculative, aggregate burden 1445; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Noradrenergic (locus coeruleus) interoceptive amplification — overactive [components: subjective, autonomic] [state: acute]
  - Serotonergic hyperexcitability and peripheral 5-HT2C sensory drive — state-dependent [components: subjective]
  - Thalamic sensory-gating failure — dysregulated [components: subjective] [state: any]
  - GABAergic disinhibition and cortico-spinal hyperexcitability — underactive [components: subjective] [state: withdrawal]
  - Aberrant interoception / salience-network (anterior insula–dACC) prediction error — dysregulated [components: subjective, motor] [state: any]
  - Dopaminergic ventral-striatal hypofunction (canonical driver — restricted) — underactive [components: motor, subjective] [state: acute]
  - Neuroimmune central sensitization — overactive [components: subjective] [state: any]
- components covered: subjective, autonomic, motor; not addressed by any block: temporal
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-current-flooding@any@chronic

- ask: extracted | profile: <account> | latency: 311.2s | article: <id>
- why_now: A:S-current-flooding@any@chronic (status unasked, profile <account>) — descriptor mapping: speculative, aggregate burden 1445; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Rebound serotonergic hyperexcitability generating ionotropic ectopic discharge — state-dependent [components: subjective] [state: withdrawal]
  - Persistent sodium current facilitation and ectopic afferent firing — overactive [components: motor]
  - Thalamocortical dysrhythmia producing a central positive sensory symptom — dysregulated [components: subjective] [state: chronic]
  - Locus coeruleus noradrenergic hyperactivity with interoceptive precision amplification — overactive [components: subjective, autonomic] [state: any]
  - Mesolimbic/mesocortical dopamine hypofunction (shared node) — underactive [components: subjective] [state: acute]
  - GABAergic disinhibition and excitatory/inhibitory imbalance — underactive [components: subjective, temporal] [state: withdrawal]
  - Peripheral serotonergic nociceptor sensitization (5-HT₂C/TRPV1) — overactive [state: any]
- components covered: subjective, motor, autonomic, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-current-flooding@any@tardive

- ask: extracted | profile: <account> | latency: 329.8s | article: <id>
- why_now: A:S-current-flooding@any@tardive (status unasked, profile <account>) — descriptor mapping: speculative, aggregate burden 1445; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (7):
  - Failed basal-ganglia/thalamic sensory gating driving posterior-insular paresthesia — dysregulated [components: subjective] [state: any]
  - Salience-network misattribution of interoceptive signal (anterior insula–aMCC) — overactive [components: subjective] [state: any]
  - Tardive glutamatergic excitotoxicity and NMDA-mediated sensory amplification — overactive [components: subjective, temporal] [state: tardive]
  - Loss of tonic GABAergic inhibition / interneuron damage (shared sensory–motor substrate) — underactive [components: subjective, motor] [state: tardive]
  - Locus coeruleus noradrenergic hyperactivity → sensory hyperarousal — overactive [components: subjective, autonomic] [state: any]
  - Serotonergic gain-control dysregulation / rebound discharge ("electric" quality; state-dependent) — state-dependent [components: subjective, temporal] [state: withdrawal]
  - Ventral-striatal (accumbens) D2-MSN dysfunction — aversive interoceptive drive — state-dependent [components: subjective] [state: tardive]
- components covered: subjective, temporal, motor, autonomic; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### A:S-current-flooding@any@withdrawal

- ask: extracted | profile: <account> | latency: 289.1s | article: <id>
- why_now: A:S-current-flooding@any@withdrawal (status unasked, profile <account>) — descriptor mapping: speculative, aggregate burden 1445; fills a descriptor-family gap (§3 rule 4)
- mechanisms named (8):
  - Withdrawal E/I imbalance: GABA-A collapse with glutamatergic rebound — state-dependent [components: subjective, autonomic, temporal] [state: withdrawal]
  - Serotonergic rebound with raphe 5-HT–glutamate co-release ("brain-zap" generator) — state-dependent [components: subjective, temporal] [state: withdrawal]
  - Locus coeruleus noradrenergic rebound → autonomic/thermal "flooding" — overactive [components: autonomic, subjective] [state: withdrawal]
  - Spinal dorsal-horn disinhibition with descending pronociceptive 5-HT₃ facilitation — dysregulated [state: any]
  - Thalamocortical dysrhythmia (theta–gamma "edge-effect" positive sensory symptoms) — dysregulated [components: subjective] [state: any]
  - Insular interoceptive prediction-error amplification (the percept-forming stage) — dysregulated [components: subjective] [state: any]
  - Cholinergic rebound (muscarinic supersensitivity unmasked) — overactive [components: autonomic] [state: withdrawal]
  - Mesolimbic/nigrostriatal dopamine hypofunction (discriminator — motor, not the descriptor) — state-dependent [components: motor] [state: any]
- components covered: subjective, autonomic, temporal, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 8 block(s) rest on "inference" or no citation

### B:benzodiazepine-withdrawal@acute

- ask: extracted | profile: <account> | latency: 318s | article: <id>
- why_now: B:benzodiazepine-withdrawal@acute (status unasked, profile <account>) — backtrace cell: insult → required downstream set of 15 normalized descriptors; time-course explananda in scope
- mechanisms named (7):
  - Locus coeruleus noradrenergic disinhibition — overactive [components: autonomic, subjective, motor] [state: withdrawal]
  - Amygdala feedback-inhibition collapse — overactive [components: subjective] [state: withdrawal]
  - GABA_A downregulation with AMPA-driven glutamatergic rebound (core E/I imbalance) — dysregulated [components: subjective, motor, autonomic] [state: withdrawal]
  - Sensory-pathway disinhibition → paresthetic "current/boiling" phenomena — overactive [components: subjective, autonomic] [state: withdrawal]
  - Circadian HPA rebound + pharmacokinetic trough → early-morning terror — state-dependent [components: temporal, subjective, autonomic] [state: withdrawal]
  - Rebound dopaminergic drive to motor circuits (motor-escape limb) — overactive [components: motor] [state: withdrawal]
  - Structural inhibitory-synapse loss, neuroimmune pruning, and kindling → persistence/chronicity — dysregulated [components: temporal, subjective, motor, autonomic] [state: chronic]
- components covered: autonomic, subjective, motor, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### B:benzodiazepine-withdrawal@any

- ask: extracted | profile: <account> | latency: 294.9s | article: <id>
- why_now: B:benzodiazepine-withdrawal@any (status unasked, profile <account>) — backtrace cell: insult → required downstream set of 15 normalized descriptors; time-course explananda in scope
- mechanisms named (7):
  - Collapse of tonic and phasic GABAergic inhibition (inhibitory synapse disassembly) — underactive [components: subjective, autonomic] [state: withdrawal]
  - Locus coeruleus noradrenergic disinhibition — overactive [components: autonomic, motor, subjective] [state: withdrawal]
  - CRF–LC feed-forward loop gated by circadian cortisol — dysregulated [components: temporal, autonomic, subjective] [state: withdrawal]
  - Glutamatergic AMPA-receptor potentiation in sensory and cortico-limbic circuits — overactive [components: subjective, autonomic, motor] [state: withdrawal]
  - Noradrenergic–dopaminergic imbalance in ventral striatum (core–shell mismatch) — dysregulated [components: motor, subjective] [state: withdrawal]
  - Kindling / NMDA–NO:cGMP sensitization and structural non-adaptation — dysregulated [components: temporal, subjective, motor] [state: chronic]
  - Neurosteroid (allopregnanolone) withdrawal and α4/δ GABA-A remodeling — dysregulated [components: subjective, temporal, motor] [state: withdrawal]
- components covered: subjective, autonomic, motor, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### B:benzodiazepine-withdrawal@chronic

- ask: extracted | profile: <account> | latency: 315.5s | article: <id>
- why_now: B:benzodiazepine-withdrawal@chronic (status unasked, profile <account>) — backtrace cell: insult → required downstream set of 15 normalized descriptors; time-course explananda in scope
- mechanisms named (8):
  - Collapse of GABA-A inhibitory synapses (the master lesion) — underactive [components: subjective, motor, autonomic, temporal] [state: withdrawal]
  - Locus coeruleus disinhibition → noradrenergic terror engine — overactive [components: subjective, autonomic] [state: withdrawal]
  - CRH–HPA rebound entrained to the circadian pre-dawn surge — dysregulated [components: subjective, autonomic, temporal] [state: withdrawal]
  - Glutamatergic rebound (AMPA/L-VGCC potentiation) → motor escape and somatic pressure — overactive [components: motor, subjective] [state: withdrawal]
  - Functional neurosteroid withdrawal at extrasynaptic δ-GABA-A receptors — underactive [components: subjective, autonomic, temporal] [state: withdrawal]
  - Limbic kindling / failure of adaptation → chronicity and wave–window alternation — dysregulated [components: temporal, subjective, autonomic] [state: withdrawal]
  - Cortical excitation/inhibition imbalance → depersonalization/derealization — dysregulated [components: subjective] [state: withdrawal]
  - Mesolimbic dopamine rebound → akathisic inner restlessness (and the limit of the benzodiazepine account) — dysregulated [components: subjective, motor] [state: withdrawal]
- components covered: subjective, motor, autonomic, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 8 block(s) rest on "inference" or no citation

### B:benzodiazepine-withdrawal@tardive

- ask: extracted | profile: <account> | latency: 347.1s | article: <id>
- why_now: B:benzodiazepine-withdrawal@tardive (status unasked, profile <account>) — backtrace cell: insult → required downstream set of 15 normalized descriptors; time-course explananda in scope
- mechanisms named (7):
  - Locus coeruleus noradrenergic disinhibition (the conjunction driver) — overactive [components: subjective, motor, autonomic] [state: withdrawal]
  - GABA-A subunit switch and loss of tonic/phasic sensory gating — underactive [components: subjective, motor, temporal] [state: tardive]
  - Glutamatergic rebound (GluR1-AMPAR) as self-sustaining hyperexcitation — overactive [components: subjective, temporal] [state: withdrawal]
  - Structural inhibitory-synapse disassembly and microglial pruning (the tardive-persistence node) — dysregulated [components: temporal] [state: tardive]
  - Neurosteroid dual-failure with circadian gating — underactive [components: subjective, temporal] [state: withdrawal]
  - Limbic kindling/sensitization (Papez–amygdala) driving derealization and waves — overactive [components: subjective, temporal] [state: chronic]
  - Scope finding — single-exposure persistent onset is dopaminergic, not reachable from benzodiazepine withdrawal — dysregulated [components: subjective, motor, temporal] [state: acute]
- components covered: subjective, motor, autonomic, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### B:d2-antagonist-antiemetic@any

- ask: extracted | profile: <account> | latency: 325.3s | article: <id>
- why_now: B:d2-antagonist-antiemetic@any (status unasked, profile <account>) — backtrace cell: insult → required downstream set of 15 normalized descriptors; time-course explananda in scope
- mechanisms named (8):
  - Mesolimbic dopamine collapse with nucleus accumbens core–shell mismatch — underactive [components: subjective, motor, autonomic] [state: acute]
  - Locus coeruleus disinhibition and noradrenergic surge — overactive [components: autonomic, subjective] [state: acute]
  - Indirect-pathway disinhibition / D1–D2 striatal output imbalance — dysregulated [components: motor] [state: acute]
  - Cmax/association-rate–driven acute occupancy spike (single-exposure onset) — state-dependent [components: temporal] [state: acute]
  - Descending dopaminergic (A11)/spinal D3 disinhibition with central sensitization — underactive [components: subjective] [state: any]
  - Insular interoceptive predictive-coding failure with aberrant salience — dysregulated [components: subjective] [state: any]
  - Circadian dopaminergic nadir — state-dependent [components: temporal] [state: any]
  - Neuroplastic consolidation / failure of mesolimbic tolerance (chronic–tardive account, kept separate from acute) — dysregulated [components: subjective, temporal] [state: chronic]
- components covered: subjective, motor, autonomic, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 8 block(s) rest on "inference" or no citation

### B:d2-antagonist-antiemetic@chronic

- ask: extracted | profile: <account> | latency: 331.7s | article: <id>
- why_now: B:d2-antagonist-antiemetic@chronic (status unasked, profile <account>) — backtrace cell: insult → required downstream set of 15 normalized descriptors; time-course explananda in scope
- mechanisms named (7):
  - Mesocorticolimbic D2 hypofunction generating ego-alien threat — underactive [components: subjective] [state: chronic]
  - Ventral striatal direct/indirect pathway mismatch driving motor escape — dysregulated [components: motor, subjective] [state: acute]
  - Compensatory locus coeruleus noradrenergic overdrive producing flight physiology — overactive [components: autonomic, subjective, motor] [state: any]
  - Postsynaptic D2-MSN hyperexcitability seeding persistence after clearance — dysregulated [components: temporal] [state: chronic]
  - Maladaptive corticostriatal plasticity as the tardive account (kept separate) — dysregulated [components: temporal, motor] [state: tardive]
  - Loss of dopaminergic descending pain inhibition producing the "current/boiling" sensory flood — underactive [components: subjective] [state: any]
  - Circadian dopamine trough coupled to the pre-dawn HPA/LC surge — dysregulated [components: temporal, autonomic, subjective] [state: chronic]
- components covered: subjective, motor, autonomic, temporal; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### B:d2-antagonist-antiemetic@tardive

- ask: extracted | profile: <account> | latency: 412.3s | article: <id>
- why_now: B:d2-antagonist-antiemetic@tardive (status unasked, profile <account>) — backtrace cell: insult → required downstream set of 15 normalized descriptors; time-course explananda in scope
- mechanisms named (8):
  - Mesolimbic dopamine withdrawal and accumbal core–shell mismatch — underactive [components: subjective] [state: any]
  - Locus coeruleus noradrenergic disinhibition as convergence hub — overactive [components: autonomic, subjective, temporal] [state: any]
  - Locus coeruleus → amygdala β-adrenergic threat misattribution — overactive [components: subjective] [state: any]
  - Striatal direct/indirect pathway imbalance — dysregulated [components: motor] [state: any]
  - Interoceptive/sensory amplification generating the "current/boiling" phenomenon — dysregulated [components: subjective, autonomic] [state: any]
  - Tardive receptor supersensitivity and accumbal D2-MSN excitatory hyperdrive — overactive [components: subjective, motor, temporal] [state: tardive]
  - Oxidative injury, GABAergic interneuron loss and maladaptive plasticity — underactive [components: temporal, motor, subjective] [state: tardive]
  - CRH–locus coeruleus circadian coupling and state bistability — state-dependent [components: temporal, autonomic, subjective] [state: any]
- components covered: subjective, autonomic, temporal, motor; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 8 block(s) rest on "inference" or no citation

### B:d2-antagonist-antiemetic@withdrawal

- ask: extracted | profile: <account> | latency: 373.4s | article: <id>
- why_now: B:d2-antagonist-antiemetic@withdrawal (status unasked, profile <account>) — backtrace cell: insult → required downstream set of 15 normalized descriptors; time-course explananda in scope
- mechanisms named (7):
  - Withdrawal-unmasked indirect-pathway supersensitivity — dysregulated [components: motor] [state: withdrawal]
  - Corticostriatal glutamatergic maladaptive plasticity (persistence engine) — overactive [components: temporal, motor, subjective] [state: chronic]
  - VTA→locus coeruleus disinhibition → central noradrenergic storm — overactive [components: autonomic, subjective, temporal] [state: withdrawal]
  - LC→amygdala β-adrenergic threat-salience amplification — overactive [components: subjective] [state: any]
  - Loss of descending dopaminergic inhibition → aberrant interoception/sensory disinhibition — dysregulated [components: subjective, motor] [state: withdrawal]
  - Mesolimbic (NAc shell/core) signaling dysregulation without tolerance — dysregulated [components: subjective, motor] [state: chronic]
  - Neuroinflammatory / oxidative conversion to chronicity — overactive [components: temporal] [state: chronic]
- components covered: motor, temporal, subjective, autonomic; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 7 block(s) rest on "inference" or no citation

### B:d2-antagonist-antipsychotic@acute

- ask: extracted | profile: <account> | latency: 299.4s | article: <id>
- why_now: B:d2-antagonist-antipsychotic@acute (status unasked, profile <account>) — backtrace cell: insult → required downstream set of 15 normalized descriptors; time-course explananda in scope
- mechanisms named (8):
  - Mesocortical/mesolimbic dopaminergic hypofunction without autoreceptor tolerance — underactive [components: subjective, temporal] [state: acute]
  - Nucleus accumbens core–shell activation mismatch — dysregulated [components: subjective, motor, autonomic] [state: acute]
  - Nigrostriatal indirect/direct pathway imbalance with unopposed D1 drive — dysregulated [components: motor] [state: acute]
  - Locus coeruleus noradrenergic disinhibition — overactive [components: autonomic, subjective, temporal] [state: acute]
  - D2-loss disinhibition of striatal glutamate release → excitatory build-up — overactive [components: subjective, temporal] [state: acute]
  - Aberrant interoceptive prediction in the insula–salience network — dysregulated [components: subjective] [state: acute]
  - Single-exposure induction with plasticity-locked persistence — dysregulated [components: temporal] [state: chronic]
  - Circadian dopamine/iron trough lowering the akathisia threshold — state-dependent [components: temporal] [state: acute]
- components covered: subjective, temporal, motor, autonomic; not addressed by any block: none
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 8 block(s) rest on "inference" or no citation

### C:akagen:locus-coeruleus-noradrenergic-hyperactivity

- ask: extracted | profile: <account> | latency: 206.8s | article: <id>
- why_now: C:akagen:locus-coeruleus-noradrenergic-hyperactivity (status unasked, profile <account>) — compound seed from own STRONG cluster; family not yet engaged by any extracted claim (dangling-target rule, §3 rule 4)
- compound-target hypotheses (8):
  - Non-selective lipophilic β-adrenergic antagonists (propranolol, nadolol, metoprolol, betaxolol) — matches
  - α2-adrenergic agonists (clonidine, guanfacine, lofexidine, dexmedetomidine) — matches
  - α1-adrenergic antagonists (prazosin; also the α1-adrenolytic component of trazodone/mianserin) — matches
  - Orexin/hypocretin receptor-1 antagonists (OX1R-selective and dual orexin antagonists) — matches
  - 5-HT2A receptor antagonists / inverse agonists (mirtazapine, mianserin, trazodone, cyproheptadine, ritanserin, pimavanserin) — state-dependent
  - GABAergic / α2δ inhibitory modulators (clonazepam, diazepam; gabapentin, pregabalin, gabapentin enacarbil) — matches
  - Omega-3 long-chain PUFA (EPA/DHA) — nutraceutical — matches
  - Vitamin B6 (pyridoxine) — repletion agent whose mechanism does NOT map cleanly to the seed — state-dependent
- component coverage: not applicable — compound blocks carry no COMPONENTS field (§4.4 block spec); each block names the seed mechanism it serves
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 8 block(s) rest on "inference" or no citation

### C:akapath:htr2a-gain-amplifier-family-rule

- ask: extracted | profile: <account> | latency: 221s | article: <id>
- why_now: C:akapath:htr2a-gain-amplifier-family-rule (status unasked, profile <account>) — akapath census seed, discovery_value 44.5
- compound-target hypotheses (10):
  - Non-selective 5-HT2A-antagonist antidepressants (mirtazapine, mianserin) — matches
  - Trazodone (5-HT2A + α1-adrenergic antagonist) — matches
  - Selective 5-HT2A inverse agonists (pimavanserin; investigational nelotanserin, volinanserin, eplivanserin) — state-dependent
  - Ritanserin (mixed 5-HT2A/5-HT2C antagonist) — matches
  - Cyproheptadine (5-HT2A/2C antagonist with H1 and muscarinic block) — state-dependent
  - Fyn/Src-family kinase inhibitors (saracatinib; dasatinib, bosutinib as tool compounds) — matches
  - Cannabidiol (phytocannabinoid, 5-HT2A negative allosteric modulator) — matches
  - Saffron (Crocus sativus)/crocin (nutraceutical) — opposes
  - Peptide and biologic antagonists of 5-HT2A/Fyn — negative-space finding — state-dependent
  - Cross-block state-dependence flag: VMAT2 inhibitors as the tardive-state inversion — opposes
- component coverage: not applicable — compound blocks carry no COMPONENTS field (§4.4 block spec); each block names the seed mechanism it serves
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 1 of 10 block(s) rest on "inference" or no citation

### C:akapath:corticostriatal-terminal-gain-convergence-node

- ask: extracted | profile: <account> | latency: 208.5s | article: <id>
- why_now: C:akapath:corticostriatal-terminal-gain-convergence-node (status unasked, profile <account>) — akapath census seed, discovery_value 43.6
- compound-target hypotheses (10):
  - Alpha-2 adrenergic agonists (clonidine, guanfacine, dexmedetomidine) — matches
  - Group II metabotropic glutamate (mGlu2/3) agonists (e.g., LY354740, pomaglumetad methionil) — matches
  - CB1 cannabinoid agonists / endocannabinoid tone (e.g., 2-AG mimetics, nabilone, THC:CBD) — matches
  - SV2A ligands (levetiracetam, brivaracetam) — matches
  - Adenosine A1 agonism / methylxanthine (caffeine) removal — matches
  - M4 muscarinic positive allosteric modulators / agonists (xanomeline-trospium, emraclidine) — matches
  - Histamine H3 heteroreceptor agonists (e.g., R-α-methylhistamine class) — state-dependent
  - Riluzole (and BBB-optimized prodrugs) — matches
  - 5-HT2A/2C antagonists (mirtazapine, mianserin, trazodone) — state-dependent
  - Parvalbumin-interneuron floor guards (N-acetylcysteine; GluN2A/NMDA-directed support) — the audit-layer candidate — opposes
- component coverage: not applicable — compound blocks carry no COMPONENTS field (§4.4 block spec); each block names the seed mechanism it serves
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 10 block(s) rest on "inference" or no citation

### C:akapath:sleep-deprivation-striatal-dopamine-threshold-lowering

- ask: extracted | profile: <account> | latency: 275.4s | article: <id>
- why_now: C:akapath:sleep-deprivation-striatal-dopamine-threshold-lowering (status unasked, profile <account>) — akapath census seed, discovery_value 41.8
- compound-target hypotheses (8):
  - Adenosine A2A receptor antagonists (istradefylline, SCH 412348, preladenant-class xanthines) — opposes
  - Caffeine (non-selective adenosine A1/A2A antagonist) — state-dependent
  - Alpha-2A adrenergic agonists (guanfacine, clonidine, dexmedetomidine) — opposes
  - Adenosine-enhancing agents (dipyridamole; adenosine reuptake/kinase modulation) — state-dependent
  - D2/D3 dopamine agonists (pramipexole, ropinirole, rotigotine) — opposes
  - VMAT2 inhibitors (valbenazine, deutetrabenazine, tetrabenazine) — state-dependent
  - Melatonin / sleep-consolidating chronobiotics (nutraceutical) — opposes
  - Dual orexin receptor antagonists (suvorexant, daridorexant, lemborexant) — opposes
- component coverage: not applicable — compound blocks carry no COMPONENTS field (§4.4 block spec); each block names the seed mechanism it serves
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 8 block(s) rest on "inference" or no citation

### C:akapath:brain-iron-deficiency-convergence-node

- ask: extracted | profile: <account> | latency: 361s | article: <id>
- why_now: C:akapath:brain-iron-deficiency-convergence-node (status unasked, profile <account>) — akapath census seed, discovery_value 41.7
- compound-target hypotheses (9):
  - Parenteral iron (ferric carboxymaltose, ferric derisomaltose) and oral ferrous salts co-administered with ascorbate — matches
  - Hepcidin-lowering strategies (anti-hepcidin biologics; oral lactoferrin as a nutraceutical hepcidin/iron-handling modulator) — state-dependent
  - D3-preferring dopamine agonists (pramipexole, ropinirole, rotigotine) — state-dependent
  - Adenosine A2A receptor antagonists (istradefylline; non-selective caffeine as a probe) — matches
  - 5-HT2A antagonists (mirtazapine, mianserin; trazodone, cyproheptadine) — opposes
  - Central β-adrenergic blockade (propranolol) and α2-agonism (clonidine) — matches
  - Antioxidant/heme-capacity support (vitamin E; N-acetylcysteine) — state-dependent
  - α2δ ligands / corticostriatal glutamate dampeners (gabapentin enacarbil, pregabalin) — matches
  - Remyelination-/oligodendrocyte-directed agents (myelin arm) — a negative finding — state-dependent
- component coverage: not applicable — compound blocks carry no COMPONENTS field (§4.4 block spec); each block names the seed mechanism it serves
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 9 block(s) rest on "inference" or no citation

### C:akapath:voluntary-movement-reafference-loop-closure

- ask: extracted | profile: <account> | latency: 362.4s | article: <id>
- why_now: C:akapath:voluntary-movement-reafference-loop-closure (status unasked, profile <account>) — akapath census seed, discovery_value 41.1
- compound-target hypotheses (8):
  - Propranolol and lipophilic non-selective beta-adrenergic antagonists — state-dependent
  - Baclofen (GABA-B agonist) — state-dependent
  - Gabapentinoids (gabapentin, pregabalin, gabapentin enacarbil) — state-dependent
  - Alpha-2 adrenergic / imidazoline agonists (clonidine, tizanidine) — state-dependent
  - Vitamin B12 (cobalamin) repletion — and functional-deficiency correction (e.g., nitrous-oxide, metformin, PPI contexts) — matches
  - Amantadine (uncompetitive NMDA antagonist with dopaminergic actions) — state-dependent
  - Cannabinoids / CB1 modulation (agonists; and FAAH/MAGL enhancement of endocannabinoid tone) — opposes
  - Direct proprioceptive-afferent "reafference-substitute" pharmacology — a null-class finding — matches
- component coverage: not applicable — compound blocks carry no COMPONENTS field (§4.4 block spec); each block names the seed mechanism it serves
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 1 of 8 block(s) rest on "inference" or no citation

### C:akapath:amantadine-dual-arm-attribution

- ask: extracted | profile: <account> | latency: 308.2s | article: <id>
- why_now: C:akapath:amantadine-dual-arm-attribution (status unasked, profile <account>) — akapath census seed, discovery_value 41
- compound-target hypotheses (8):
  - Memantine (uncompetitive NMDA channel blocker with sigma-1 agonism) — state-dependent
  - Magnesium (physiological voltage-dependent NMDA channel blocker; nutraceutical) — state-dependent
  - Dextromethorphan (± CYP2D6 inhibitor such as quinidine or bupropion) — state-dependent
  - Pridopidine (selective sigma-1 receptor agonist) — state-dependent
  - GluN2B (NR2B)-selective NMDA antagonists (e.g., Ro 25-6981, traxoprodil/CP-101,606, ifenprodil-class) — matches
  - Ketamine (high-affinity, slow-off NMDA channel blocker) — opposes
  - Dopamine/norepinephrine reuptake inhibitors as the isolated "dopaminergic-support" arm (e.g., bupropion; DAT-preferring agents) — opposes
  - Fluvoxamine (SSRI with the highest sigma-1 agonist affinity) — state-dependent
- component coverage: not applicable — compound blocks carry no COMPONENTS field (§4.4 block spec); each block names the seed mechanism it serves
- direction conflicts (both kept, never averaged): none
- what the answer could not discriminate: 0 of 8 block(s) rest on "inference" or no citation

## Night summary (§8)

- frontier statuses (coverage matrix recomputed from the ledger): {"unasked":595,"extracted":62}
- agreement within this run's cells: none — single-ask cells are singletons (rule 5)
- dangling akagen families not yet covered by any extracted claim: none
- extraction decisions: all first-attempt gemini
- seeding: 10 intervention-shaped census entries excluded (frontier.json.seed_exclusions)

## Treatment-language review (maintainer)

Phase C names compound classes by design (§4.4); the lexicon below lists ACTION framings (low-dose, taper, adjunct, repletion, route) that appeared inside quoted answer content. These are flags for maintainer review, not deletions — provenance stays verbatim (AGENTS.md rule 4). Hard recommendation syntax, if any, fails check.mjs.

- FLAG [high-dose] in A:P-pressured-speech@any@any — "Mesolimbic dopamine overactivity / disinhibition"
- FLAG [dose reduction] in A:T-windows-waves@any@any — "Withdrawal/rebound receptor re-equilibration dynamics"
- FLAG [dose reduction] in A:P-autonomic-surge@any@tardive — "Tardive postsynaptic dopamine supersensitivity — directional flip largely confined to the motor component"
- FLAG [dose reduction] in A:S-pressure-buildup@any@withdrawal — "Glutamatergic rebound hyperexcitability (AMPA/NMDA upregulation)"
- FLAG [low-dose] in A:X-shared-core@any@acute — "Endogenous opioid / striatal μ-opioid-receptor hypofunction (restlessness core)"
- FLAG [repletion, repletion] in C:akagen:mesocortical-dopamine-hypofunction-cognitive-impairment — "Selective norepinephrine transporter inhibitors — atomoxetine"
- FLAG [repletion, replete, repletion, replete] in C:akagen:mesocortical-dopamine-hypofunction-cognitive-impairment — "Iron repletion"
- FLAG [High-dose, high-dose] in C:akagen:mesocortical-dopamine-hypofunction-cognitive-impairment — "Pyridoxine — vitamin B6"
- FLAG [repletion, oral iron, repletion, repletion] in C:akagen:striatal-opioid-receptor-neuron-dysfunction-as-a-shared-restlessness-generator — "Iron repletion (IV ferric carboxymaltose / ferric derisomaltose; oral iron)"
- FLAG [repletion, high-dose] in C:akagen:locus-coeruleus-noradrenergic-hyperactivity — "Vitamin B6 (pyridoxine) — repletion agent whose mechanism does NOT map cleanly to the seed"
- FLAG [repletion, repletion, repletion] in C:akapath:brain-iron-deficiency-convergence-node — "Parenteral iron (ferric carboxymaltose, ferric derisomaltose) and oral ferrous salts co-administered with ascorbate"
- FLAG [repletion] in C:akapath:brain-iron-deficiency-convergence-node — "Hepcidin-lowering strategies (anti-hepcidin biologics; oral lactoferrin as a nutraceutical hepcidin/iron-handling modula"
- FLAG [repletion] in C:akapath:brain-iron-deficiency-convergence-node — "5-HT2A antagonists (mirtazapine, mianserin; trazodone, cyproheptadine)"
- FLAG [repletion] in C:akapath:brain-iron-deficiency-convergence-node — "Antioxidant/heme-capacity support (vitamin E; N-acetylcysteine)"
- FLAG [repletion] in C:akapath:voluntary-movement-reafference-loop-closure — "Baclofen (GABA-B agonist)"
- FLAG [repletion, replete] in C:akapath:voluntary-movement-reafference-loop-closure — "Vitamin B12 (cobalamin) repletion — and functional-deficiency correction (e.g., nitrous-oxide, metformin, PPI contexts)"
- FLAG [repletion] in C:akapath:amantadine-dual-arm-attribution — "Magnesium (physiological voltage-dependent NMDA channel blocker; nutraceutical)"

- extraction cost (OpenRouter, this run): $0.6924

Nothing in this report is evidence, treatment guidance, or a recommendation to any person. Scores and agreement are model-consistency measures (AGENTS.md rule 5).
