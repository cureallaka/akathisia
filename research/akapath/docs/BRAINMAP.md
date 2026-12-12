# Brain Map — Reviewer Report

Generated 2026-08-29T19:00:11.943Z by `z-ai/glm-5.3-flash` over 1223 pathways. Run `run_20260829182601._tev6d`.

> Structural review only. The reviewer does not change ratings, mechanisms or evidence —
> it reports what it found so a generator pass can fix it.

## Summary

This is a genuinely large corpus whose strongest feature is that it partially self-organises: it contains its own convergence hubs (corticostriatal-terminal-gain-convergence-node, brain-iron-deficiency-convergence-node, allopregnanolone-deficit-convergence-node, darpp32-camp-signalling-cassette, locus-coeruleus-noradrenergic-hyperactivity) and its own governance layer (state-gated direction rules, heteromer guard rails, multi-arm union rating). The dominant architecture is a state-conditional logic — D2-occupancy state, GABAergic reserve, iron status and sleep architecture decide lever direction — and most families honour it. The corpus's weakest point is that its own direction-selection rules are not applied uniformly: the ventral-striatal A2A records assert opposite signs of the same intervention without shared state-gating, the allopregnanolone hub mis-states the 5-AR route direction relative to 5ar-inhibitor-discontinuation, and the astrocytic BEST1 family carries opposite valences on the same effector. I could not audit phenotype_ratings directly because those fields were truncated in transmission, so this review certifies mechanism-level structure and internal consistency, not the numeric ratings; anything rating-shaped below is inferred from the one-line claims. The highest-value missing artefact is a single state-vector-to-direction router: the corpus proves a dozen times that sign is state-dependent, then leaves the integration to the reader.

## Convergence points

Where independent pathways land on the same node. The strongest signal in the corpus, and the thing no single generator could see.

> Same-model caveat: every record in this corpus descends from one generator model family, so cross-record convergence partly measures one model agreeing with itself. "Independent" here means independently written records, not independently generated ones — convergence is a lead to investigate, never corroboration.

### Indirect-pathway MSN excitability (dorsal striatum)  `strong`

Six unrelated transmitter systems (D2 blockade, A2A, H2, beta-adrenoceptor, mGlu5, M1-cholinergic) each independently raise the same iMSN gain, and iron deficiency raises A2A density on top. This explains why arousal- and cholinergic-stacking audits are as protective as any single lever, and why the DARPP-32 cassette (darpp32-camp-signalling-cassette) is the corpus's single highest-leverage intracellular node — at least five Gs/Gi inputs and one pharmacological fence (pde10a-inhibition-striatal-camp-direction-guard-rail) already point at it.

- `d2-blockade-indirect-pathway-overdrive`
- `m1-gq-facilitation-of-indirect-pathway-msns`
- `striatal-beta-adrenoceptor-camp-signalling-arm`
- `striatal-histamine-h2-corticostriatal-facilitation`
- `a2a-gs-arm-of-indirect-msn-camp-cassette`
- `darpp32-camp-signalling-cassette`
- `ampar-phosphorylation-state-retuning`
- `striatal-a2a-upregulation-under-chronic-d2-blockade`
- `iron-deficiency-a2a-counter-adaptation`
- `striatal-adiponectin-parvalbumin-neuroprotection`

### Presynaptic glutamate release probability at corticostriatal terminals  `strong`

At least seven receptor families (adenosine A1, alpha-2, CB1, H3, 5-HT2C, D2, M4) all converge on one quantal parameter at the same terminal population. This is the corpus's strongest cross-family convergence: it predicts additive (and therefore hazardous) stacking of terminal brakes, and it makes SV2A-versus-VMAT2 lever selection (sv2a-versus-vmat2-trim-lever-selection) a genuine corridor decision rather than a style choice.

- `corticostriatal-terminal-gain-convergence-node`
- `a1-a2a-heteromer-corticostriatal-terminal-gain`
- `alpha2-heteroreceptor-brake-on-corticostriatal-glutamate-terminals`
- `cb1-partial-agonism-corticostriatal-terminals`
- `ht2c-heteroreceptor-brake-on-corticostriatal-glutamate-terminals`
- `h3-heteroreceptor-brake-on-corticostriatal-glutamate-terminals`
- `d2-heteroreceptor-brake-on-corticostriatal-terminals`
- `terminal-m4-heteroreceptor-brake-on-cortico striatal-glutamate`
- `grm2-grm3-presynaptic-activation`
- `riluzole-presynaptic-glutamate-release-reduction`
- `sv2a-binding-release-probability-limitation`
- `vglut-vesicular-filling-limitation`
- `grik1-kainate-presynaptic-antagonism`

### Evoked nigrostriatal dopamine delivery onto supersensitive D2 receptors  `strong`

Roughly ten pharmacologically independent arms reach the tardive endpoint 'less dopamine released per impulse'. This is a real convergence lead: it predicts dose-sparing combinations, it explains why VMAT2 and terminal-brake levers (sv2a-versus-vmat2-trim-lever-selection) should be treated as substitutes with different floors, and it means the true combination risk at this node is additive parkinsonism, which the corpus's presynaptic-depletion-safety-corridor only partially governs.

- `vmat2-inhibition`
- `nigrostriatal-terminal-cav2-release-throttle`
- `chrna6-containing-nicotinic-terminal-modulation`
- `striatal-alpha2-heteroreceptor-dopamine-release-trimming`
- `chrm5-negative-allosteric-modulation-nigrostriatal`
- `h3-dopamine-terminal-compartment-split-dorsal-versus-mesolimbic`
- `taar1-agonism-presynaptic-monoamine-regulation`
- `nk3-tacr3-antagonism-dopaminergic-gain`
- `symptom-locked-intermittent-autoreceptor-agonism`
- `striatal-tan-d2-supersensitivity-ach-deficit-tardive`

### Tonic locus coeruleus output  `strong`

Twelve-plus independent inputs (orexin, TMN-H1, PGi glutamate, CRH, PACAP, NPY, inflammatory vagal and prostaglandin routes, pontine cholinergic, nicotinic) all converge on one neuronal population, and one drug (propranolol) samples the output. This is why the arousal-burden audit (noradrenergic-arousal-burden-audit) outperforms any single antagonists and why hyperadrenergic-mimic-differentiation is mandatory: propranolol response cannot arbitrate among these inputs.

- `locus-coeruleus-noradrenergic-hyperactivity`
- `alpha2a-adrenoceptor-agonism`
- `galanin-locus-coeruleus-brake`
- `npy-y1-receptor-agonism`
- `orexin-to-locus-coeruleus-arousal-relay`
- `pgi-glutamatergic-drive-to-locus-coeruleus`
- `crh-locus-coeruleus-excitatory-drive`
- `pge2-ep4-prostaglandin-excitation-of-locus-coeruleus`
- `inflammatory-cytokine-vagal-lc-activation`
- `pontine-cholinergic-locus-coeruleus-arousal-drive`
- `locus-coeruleus-histaminergic-drive-suppression`
- `pacap-pac1-lc-stress-drive-attenuation`

### Striatal TAN acetylcholine efflux  `moderate`

At least six arms (D2 state, M2/M4 autoreceptors, CB1, A1, A2A, 5-HT2A, Cav2) converge on striatal ACh efflux probability. This reframes the corpus's sharpest asymmetry (anticholinergic helps acute, worsens tardive) as a quantal-release problem with six presynaptic solutions — several of which (cin-m2-m4-autoreceptor-engagement, striatal-h3-heteroreceptor-brake-on-cholinergic-terminals) claim to escape the tardive liability, a claim the tardive ACh-deficit records contradict (see contradictions).

- `striatal-cholinergic-interneuron-d2-blockade-disinhibition`
- `cin-m2-m4-autoreceptor-engagement`
- `striatal-h3-heteroreceptor-brake-on-cholinergic-terminals`
- `cb1-heteroreceptor-brake-on-cholinergic-interneuron-terminals`
- `cav2-calcium-channel-throttling-at-cholinergic-terminals`
- `a1-heteroreceptor-brake-on-striatal-cholinergic-terminals`
- `presynaptic-acetylcholine-release-limitation`
- `a2a-facilitation-of-striatal-acetylcholine-release`
- `htr2a-striatal-cholinergic-interneuron-excitation`

### PV fast-spiking interneuron bioenergetic failure → loss of feed-forward inhibition  `moderate`

Oxidative, mitochondrial, inflammatory and endocrine arms all converge on one cell class whose loss is the structural tardive lesion. The implication no single record states: every restorative programme in the corpus (BDNF, exercise, HDAC, AMPK) is gated on PV survival, making striatal-adiponectin-parvalbumin-neuroprotection and parvalbumin-interneuron-bioenergetic-vulnerability upstream of the entire plasticity family.

- `striatal-pv-interneuron-restoration`
- `parvalbumin-interneuron-bioenergetic-vulnerability`
- `striatal-adiponectin-parvalbumin-neuroprotection`
- `parvalbumin-fast-spiking-nav11-support`
- `nptx2-ampar-clustering-feedforward-inhibition`
- `nrg1-erbb4-fast-spiking-interneuron-connectivity`
- `glucocorticoid-gabaergic-interneuron-suppression`
- `perineuronal-net-softening-adult-plasticity`
- `kv3-facilitation-fast-spiking-fidelity`
- `40hz-multisensory-entrainment-gamma-synchrony`

### PVN CRH neurons (HPA arousal transducer)  `moderate`

Serotonergic, cholinergic, histaminergic and catecholaminergic arousal systems all converge on CRH neurons, which then re-excite LC (crh-locus-coeruleus-excitatory-drive) — a single endocrine node through which four arousal families jointly amplify restlessness. This explains why HPA phenotyping (hpa-axis-multimodal-phenotyping-panel) routes so many otherwise-unrelated arms.

- `ht2a-ht2c-pvn-crh-drive-dampening`
- `muscarinic-m1-hypothalamic-crh-drive`
- `tmn-histaminergic-crh-acth-drive`
- `crh-locus-coeruleus-excitatory-drive`
- `withdrawal-hpa-surge-feedback-closure`
- `glucocorticoid-receptor-feedback-restoration`

### Allopregnanolone synthesis floor (neurosteroid-GABA-A allosteric tone)  `strong`

Five independent installation routes (glucocorticoid repression, neuroimmune cycle, SSRI-withdrawal collapse, 5-AR blockade, hypogonadism) converge on one metabolite floor that gates GABA-A allosteric support — the corpus's clearest example of multiple aetiologies, one metabolite, route-gated therapy. Its value is capped by the hub's own 5-AR direction error (see contradictions).

- `allopregnanolone-deficit-convergence-node`
- `glucocorticoid-allopregnanolone-deficit-loop`
- `neurosteroid-neuroimmune-vicious-cycle`
- `serotonergic-withdrawal-allopregnanolone-cliff`
- `hyperprolactinaemic-gnrh-suppression-hypogonadism`
- `opioid-induced-hypogonadism-threshold-lowering`
- `5ar-inhibitor-discontinuation`
- `physiological-allopregnanolone-withdrawal-windows`

### Brain-iron delivery chain (hepcidin gate → BBB TfR transcytosis → TH cofactor)  `moderate`

One delivery chain feeds six downstream arms (D2 density, TH, TPH2, catalase, myelin, plasticity permission); the corpus already names this hub, and the false-high-ferritin audit plus the latency-window record show unusual attribution discipline here.

- `brain-iron-deficiency-convergence-node`
- `iron-repletion-ferritin-deficiency`
- `hepcidin-ferroportin-axis-modulation`
- `false-high-ferritin-attribution-audit`
- `gastric-acid-iron-absorption-dependence`
- `dietary-polyphenol-iron-absorption-antagonism`
- `vdr-hepcidin-suppression-iron-availability`
- `iron-excess-catecholamine-oxidation-guard-rail`

## Mechanism families

### D2 occupancy state and supersensitivity core

The primary causative cascade and its tardive remnant: postsynaptic D2 state (blocked, supersensitive, remodelled) as the master routing variable for every other family.

**Phenotype profile.** Acute and tardive define the poles; withdrawal shares the tardive supersensitivity state.

- `d2-blockade-indirect-pathway-overdrive`
- `mesocortical-d2-blockade-subjective-driver`
- `postsynaptic-d2-supersensitivity-tardive`
- `d2-partial-agonist-state-gated-direction-rule`
- `receptor-reserve-amplified-partial-agonist-efficacy`
- `gio-protein-upregulation-post-receptor-supersensitisation`
- `d2-high-affinity-state-fraction-normalisation`
- `d2-receptor-phosphorylation-barcode-retuning`
- `rgs-mediated-d2-signal-termination-restoration`
- `drd2-negative-allosteric-modulation-gain-control`
- `dose-escalation-masking-of-tardive-akathisia`
- `d2-compartment-attribution-family-rule`
- `striatal-d2-availability-pet-stratification`

### Presynaptic dopamine supply, vesicular depletion and its hazards

Multiple independent arms reach the same endpoint — less evoked dopamine reaching supersensitive receptors — with VMAT2 as the best-evidenced instance and calcium-channel, M5, alpha-6 nicotinic, alpha-2 and SV2A arms as gentler alternatives.

**Phenotype profile.** Tardive and withdrawal-scaffolding; contraindicated in acute blockade states per rubric.

- `vmat2`
- `vmat2-inhibition`
- `transient-vmat2-scaffolding-across-deblockade-window`
- `vesicular-refill-paced-depletion-taper`
- `vmat2-depletion-restlessness-initiation-cessation-windows`
- `short-half-life-depletion-sawtooth`
- `cytosolic-dopamine-autoxidation-under-vesicular-depletion`
- `nigrostriatal-terminal-cav2-release-throttle`
- `chrm5-negative-allosteric-modulation-nigrostriatal`
- `chrna6-containing-nicotinic-terminal-modulation`
- `striatal-alpha2-heteroreceptor-dopamine-release-trimming`
- `catecholamine-supply-enlargement-supersensitivity-guard-rail`
- `false-neurotransmitter-vesicular-dilution`
- `presynaptic-depletion-safety-corridor`

### Noradrenergic arousal layer (LC-centred)

Tonic LC output as the arousal amplifier shared by acute, withdrawal and chronic phenotypes; beta-blockade is the flagship lever with a pharmacokinetic penetration gate (beta1-selective-adrenoceptor-antagonism as negative control).

**Phenotype profile.** Helps acute and withdrawal strongly, weak in tardive — matching the rubric row.

- `locus-coeruleus-noradrenergic-hyperactivity`
- `lipophilic-beta-adrenoceptor-antagonism`
- `alpha2a-adrenoceptor-agonism`
- `central-beta-blockade-compartment-split`
- `baroreflex-feedback-arm-of-systemic-beta-blockade`
- `noradrenergic-precision-weighting-of-urge-signals`
- `lc-striatal-adaptive-gain-explore-exploit`
- `beta2-adrenoceptor-antagonism-midbrain-dopamine-gain`
- `arousal-coupled-midbrain-dopamine-gain-family`
- `cue-conditioned-withdrawal-surge-extinction`
- `beta-adrenoceptor-upregulation-on-discontinuation`
- `noradrenergic-precision-weighting-of-urge-signals`
- `stellate-ganglion-block-noradrenergic-reset`

### Serotonergic lever family (5-HT2A/2C/1B/3/6/7) and SSRI/SNRI withdrawal

One gain-amplifier receptor (5-HT2A) plus two dopamine brakes (5-HT2C, 5-HT1B) whose signs flip with D2 state, plus the withdrawal-kinetics family around SERT.

**Phenotype profile.** Acute (SSRI-initiation) is the home phenotype; tardive use is supply-hazardous per the corpus's own direction rule.

- `serotonin-ht2a-receptor-antagonism`
- `htr2a-gain-amplifier-family-rule`
- `htr2a-direction-selection-by-tardive-substrate-state`
- `serotonin-ht2c-receptor-agonism`
- `htr2c-direction-selection-by-d2-occupancy-state`
- `htr2c-compartment-split-dorsal-versus-mesolimbic`
- `serotonergic-da-disinhibition-supply-enlargement-arm`
- `sert-occupancy-threshold-model`
- `htr2a-upregulation-withdrawal-rebound`
- `ssri-discontinuation-stabilisation`
- `serotonergic-htr2a-corticostriatal-terminal-facilitation`
- `serotonergic-load-deprescribing`

### Striatal cholinergic arm and DA:ACh balance

The corpus's sharpest discriminator: ACh excess in acute blockade vs ACh deficit in tardive, with presynaptic (M2/M4, H3, CB1, A1) arms proposed as tardive-compatible alternatives to postsynaptic blockade.

**Phenotype profile.** Sharp acute/tardive asymmetry — the corpus's single most important discriminator, correctly reproduced.

- `striatal-cholinergic-interneuron-d2-blockade-disinhibition`
- `m1-gq-facilitation-of-indirect-pathway-msns`
- `muscarinic-receptor-antagonism`
- `m1-versus-m4-subtype-selective-antagonism`
- `striatal-tan-d2-supersensitivity-ach-deficit-tardive`
- `striatal-cin-gaba-corelease-deficit-tardive`
- `cin-m2-m4-autoreceptor-engagement`
- `postsynaptic-m4-gio-braking-on-indirect-pathway-spns`
- `acetylcholinesterase-inhibition`
- `m1-dependent-corticostriatal-plasticity-permission`
- `anticholinergic-burden-deprescribing`
- `cholinergic-direction-selection-by-phenotype-state`

### Adenosinergic A1/A2A lever with state-gating

One bidirectional lever (striatal A2A tone) decomposed into postsynaptic, terminal, cholinergic and sleep arms, with the corpus's most elaborate state-gating.

**Phenotype profile.** Antagonism for acute; tone restoration for tardive; the ventral compartment is where this family currently contradicts itself.

- `a2a-agonism-arm-decomposition-rule`
- `adenosine-a2a-receptor-antagonism`
- `a2a-agonism-supersensitivity-counterweight`
- `a2a-d2-heteromer-allosteric-targeting`
- `a2a-direction-selection-by-d2-occupancy-state`
- `ventral-striatal-a2a-agonism-dysphoria-arm`
- `ventral-striatal-a2a-tone-elevation-subjective-arm`
- `adenosine-a2a-d3-heteromer-ventral-striatal`
- `iron-deficiency-a2a-counter-adaptation`
- `striatal-a2a-upregulation-under-chronic-d2-blockade`
- `nonselective-xanthine-adenosine-antagonism`
- `caffeine-cessation-adenosinergic-restoration`

### Histaminergic arousal relay (TMN-centred)

TMN histamine as the arousal broadcast hub feeding LC, striatum, STN, thalamus and insula; H1/H3 as the volume controls, with HDC induction under chronic D2 blockade as the slow amplifier.

**Phenotype profile.** Arousal-amplification layer across all phenotypes; strongest in acute and chronic.

- `tuberomammillary-histaminergic-overdrive`
- `hdc-induction-under-chronic-d2-blockade`
- `hdc-inhibition-histamine-synthesis-limitation`
- `cns-penetrant-h1-antagonism`
- `h3-receptor-activation`
- `striatal-histamine-h1h2-corticostriatal-facilitation`
- `tmn-h1-excitation-of-midbrain-dopamine-neurons`
- `tmn-h1-insular-interoceptive-salience-drive`
- `histaminergic-h1-neuroimmune-activation-arm`
- `h1-occupancy-sedative-masking-unmasking`

### GABAergic deficit, withdrawal and inhibitory-infrastructure repair

Inhibitory-deficit states (GABAergic withdrawal, tardive interneuron loss) addressed from receptor, trafficking, synthesis, scaffold and cell-population angles.

**Phenotype profile.** Withdrawal-specific (GABAergic withdrawal per rubric) plus tardive/chronic structural repair.

- `gaba-a-subunit-reconfiguration-reversal`
- `barbiturate-site-gaba-a-potentiation`
- `allopregnanolone-gaba-a-pam`
- `bzb-none`
- `z-drug-withdrawal-stabilisation`
- `gabrd-extrasynaptic-tonic-inhibition`
- `nkcc1-kcc2-chloride-gradient-restoration`
- `gad-cofactor-pyridoxine-repletion`
- `striatal-pv-interneuron-restoration`
- `oral-gaba-supplement-bbb-exclusion-guard-rail`
- `central-gabaergic-reserve-stratification`
- `flumazenil-paradoxical-challenge-probe`

### Corticostriatal glutamatergic gain and terminal brake stack

Corticostriatal release probability and postsynaptic NMDA/AMPA gain as the shared excitatory dial; the corpus correctly pairs every dampening lever with its plasticity-cost guard rail (grm5, glycine-site, NMDA-antagonist rebound).

**Phenotype profile.** Withdrawal (rebound) and tardive (plasticity substrate); direction is window-dependent.

- `corticostriatal-terminal-gain-convergence-node`
- `uncompetitive-nmda-channel-blockade`
- `grm5-negative-allosteric-modulation`
- `grm5-upregulation-under-chronic-d2-blockade`
- `grm2-grm3-presynaptic-activation`
- `sv2a-binding-release-probability-limitation`
- `riluzole-presynaptic-glutamate-release-reduction`
- `withdrawal-glutamate-rebound-dampening`
- `glycine-site-partial-agonism-tone-dependent-sign-inversion`
- `nmda-glycine-site-direction-selection-by-state-and-window`
- `mglu5-positive-allosteric-modulation-aggravator-guard-rail`
- `grm5-antagonism-plasticity-cost-guard-rail`

### Neuroimmune entrenchment layer

The largest family: primed microglia, complement pruning and barrier leakage as the entrenchment substrate of tardive/chronic, with restorative (checkpoint restoration) and suppressive arms.

**Phenotype profile.** Weak acute, plausible tardive, most relevant to chronic — matching the rubric's neuroinflammatory row.

- `microglial-nfkb-activation`
- `nlrp3-inflammasome-inhibition`
- `complement-mediated-synaptic-pruning`
- `csf1r-microglial-remodelling-reset`
- `p2rx7-receptor-antagonism`
- `fibrinogen-leak-microglial-activation-axis`
- `bbb-permeability-restoration-neuroimmune-gate`
- `microglial-trained-immunity-erasure`
- `sleep-fragmentation-microglial-priming-loop`
- `tspo-pet-neuroinflammatory-stratification`

### Oxidative, redox and mitochondrial repair

Source-and-sink accounting of catecholamine-derived oxidant load in tardive/chronic entrenchment, with metabolite-injury (HPP+) records anchoring the aetiology.

**Phenotype profile.** Tardive and chronic; correctly weak in acute.

- `oxidative-redox-mitochondrial-support`
- `catecholamine-quinone-detoxification`
- `cytosolic-dopamine-autoxidation-under-vesicular-depletion`
- `coq10-electron-leak-reduction`
- `nrf2-are-pathway-activation`
- `glutathione-repletion`
- `mitochondrial-complex-i-protection`
- `haloperidol-pyridinium-metabolite-mitochondrial-toxicity`
- `lipophilic-cation-mitochondrial-toxin-class`
- `ginkgo-biloba-flavonoid-radical-scavenging`
- `epa-dha-eicosanoid-resolution-shift`

### HPA, gonadal, thyroid and neurosteroid axes

Endocrine state as a permissive amplifier converging on allopregnanolone floor, D2 density and LC excitability; the corpus's strongest explicit convergence hub outside the striatum.

**Phenotype profile.** Withdrawal and chronic amplification; route-gated per the allopregnanolone hub.

- `hpa-axis-dysregulation`
- `allopregnanolone-deficit-convergence-node`
- `glucocorticoid-allopregnanolone-deficit-loop`
- `neurosteroid-neuroimmune-vicious-cycle`
- `hyperprolactinaemic-gnrh-suppression-hypogonadism`
- `perimenopausal-oestradiol-withdrawal-akathisia`
- `postpartum-neuroendocrine-akathisia-window`
- `glucocorticoid-striatal-d2-attrition`
- `serotonergic-withdrawal-allopregnanolone-cliff`

### Trace-metal sufficiency and mimic audits

One metal, one hepcidin gate, one BBB delivery chain, fan-out to D2, TH, TPH2, catalase, myelin and plasticity arms — plus iron-excess and mimic (NBIA, manganese) fences.

**Phenotype profile.** Helps acute (rubric row), plausible tardive/chronic; the repletion-vs-chelation split is correctly conditioned on phenotype.

- `brain-iron-deficiency-convergence-node`
- `iron-repletion-ferritin-deficiency`
- `iron-excess-catecholamine-oxidation-guard-rail`
- `bbb-iron-transport-limitation`
- `hepcidin-ferroportin-axis-modulation`
- `false-high-ferritin-attribution-audit`
- `alternate-day-oral-iron-hepcidin-window`
- `iron-repletion-response-latency-window`
- `iron-deficiency-a2a-counter-adaptation`
- `copper-status-catecholamine-balance-audit`
- `manganese-burden-reduction`

### Exposure kinetics, occupancy transients and attribution machinery

Occupancy accounting: every way exposure moves without a prescription change, plus the attribution instruments that convert kinetics into causal claims.

**Phenotype profile.** Cross-cutting; mostly acute-generation and withdrawal-timing logic.

- `d2-blockade-indirect-pathway-overdrive`
- `cyp2d6-phenoconversion-exposure-amplification`
- `depot-release-tail-occupancy-persistence`
- `switch-window-occupancy-transients`
- `cytokine-cyp-suppression-transient-exposure-spike`
- `body-composition-exposure-drift`
- `multi-arm-affinity-ranked-unmasking-sequence`
- `peak-trough-locked-symptom-timing-phenotyping`
- `taper-phase-emergence-attribution`
- `propranolol-cyp2d6-exposure-interaction`

### Sleep architecture, circadian and nocturnal arousal repair

Sleep architecture as the nightly reset that independently sets next-day restlessness thresholds; the corpus's strongest restorative, phenotype-wide lever per the rubric's chronic row.

**Phenotype profile.** Helps chronic most; helps withdrawal; mild elsewhere — as the asymmetry table prescribes.

- `sleep-architecture-repair`
- `nrem-glymphatic-metabolite-clearance`
- `sws-growth-hormone-trophic-axis`
- `nocturnal-locus-coeruleus-dearousal-failure`
- `obstructive-sleep-apnea-correction`
- `process-s-homeostatic-pressure-restoration`
- `evening-melanopsin-light-avoidance`
- `social-jetlag-chronotype-misalignment-amplifier`
- `sleep-onset-stillness-conflict-conditioning`

### Interoceptive-salience and subjective-torment layer

The insula-ACC salience layer that decouples inner torment from motor signs in chronic akathisia; the corpus's honest answer to 'nothing reliably works' in chronic.

**Phenotype profile.** Chronic-dominant, with the subjective arm of acute and withdrawal.

- `interoceptive-salience-network-sensitisation`
- `insular-neuromodulation-interoceptive-gain`
- `interoceptive-network-neurofeedback-insula-acc`
- `mindfulness-interoceptive-exposure`
- `affect-labelling-granularity-precision-training`
- `noradrenergic-precision-weighting-of-urge-signals`
- `amygdaloid-h1-threat-tagging-of-urge-interoception`
- `social-evaluative-threat-stigma-arousal-amplification`
- `bars-subjective-motor-dissociation-phenotyping`

### Governance rules, guard rails and audits

The corpus's self-governance layer: direction rules, heteromer evidence standards, multi-arm union rating, masking ledgers and attribution checkpoints. Distinctive and largely well-constructed — but inconsistently enforced (see contradictions).

**Phenotype profile.** Cross-phenotype; these records carry the state variables the ratings depend on.

- `heteromer-dependent-claim-decomposition-rule`
- `gpcr-heteromer-scaffolding-hypothesis-guard-rail`
- `state-gated-direction-selection-family-rule`
- `multi-arm-worst-case-union-rating-rule`
- `gpcr-heteromer-native-tissue-demonstration-panel`
- `symptomatic-masking-overlay-ledger`
- `restlessness-misattribution-escalation-guard`
- `toxidrome-exclusion-before-akathisia-attribution`
- `d2-occupancy-gated-autoreceptor-agonism-direction-rule`
- `htr2c-direction-selection-by-d2-occupancy-state`
- `a2a-agonism-arm-decomposition-rule`

### Challenge probes, phenotyping panels and measurement layers

Challenge-based and imaging-based state assignment that gates the direction rules; collectively the corpus's answer to 'which pole is this patient in'.

**Phenotype profile.** Routing infrastructure for all four phenotypes.

- `striatal-d2-availability-pet-stratification`
- `anticholinergic-response-phenotype-probe`
- `cholinomimetic-response-phenotype-probe`
- `propranolol-response-phenotype-probe`
- `caffeine-challenge-a2a-phenotype-probe`
- `clonidine-challenge-lc-alpha2-responsiveness`
- `levodopa-challenge-pole-discrimination-probe`
- `flumazenil-paradoxical-challenge-probe`
- `bars-subjective-motor-dissociation-phenotyping`
- `dopamine-state-quadrant-assignment`

## Contradictions

| Severity | Pathways | Issue | Rubric basis | Suggested fix |
|---|---|---|---|---|
| high | `ventral-striatal-a2a-tone-elevation-subjective-arm`<br>`ventral-striatal-a2a-agonism-dysphoria-arm`<br>`a2a-d2-heteromer-dorsal-ventral-compartment-split` | The corpus states the same intervention three ways with contradictory signs: ventral-striatal A2A agonism is 'the dysphoria-amplifying arm' (harmful), the tardive subjective 'remedy' (helpful), and the compartment-split parent's harm arm ('amplifies dysphoric gain harmfully in ventral striatum'). Both ventral records target 'the dysphoric driver' with opposite directions and neither carries the state-gating that a2a-direction-selection-by-d2-occupancy-state requires. | State-gated direction-selection family rule (state-gated-direction-selection-family-rule): a bidirectional lever must be rated per-pole with the gating stated; ventral-striatal-a2a-tone-elevation-subjective-arm as written omits the blockade-state harm arm its own parent describes. | Re-issue both ventral records as state-gated twins (agonism: tardive-helpful, blockade-harmful; relief: the reverse), each explicitly referencing the compartment-split parent, mirroring the 5-HT2C pair (serotonin-ht2c-receptor-agonism / ht2c-receptor-inverse-agonism / htr2c-direction-selection-by-d2-occupancy-state). |
| medium | `allopregnanolone-deficit-convergence-node`<br>`5ar-inhibitor-discontinuation` | The convergence hub lists '5-AR-inhibitor discontinuation' among five routes that INSTALL collapsed allopregnanolone tone, while 5ar-inhibitor-discontinuation defines discontinuation of the inhibitor as the restorative lever (it is 5AR-inhibitor exposure that collapses allopregnanolone). The hub's route inventory is causally inverted for this route. | Causal-direction integrity: a convergence hub's route list is the input to route-gated bridging; mis-stating installation direction corrupts every downstream neurosteroid-bridging rating (srd5a-neurosteroid-biosynthesis-enhancement, allopregnanolone-gaba-a-pam). | Correct the hub's five routes to '5-AR-inhibitor exposure' (or 'post-finasteride 5-AR suppression') as the installing route and keep 5ar-inhibitor-discontinuation as the corrective lever. |
| medium | `serotonin-ht2a-receptor-antagonism`<br>`htr2a-direction-selection-by-tardive-substrate-state`<br>`serotonergic-da-disinhibition-supply-enlargement-arm` | The standalone 5-HT2A-antagonism record presents blockade as unconditionally beneficial, while the corpus's own direction-selection record states that in supersensitivity-dominated states the identical direction is a dopamine-supply hazard feeding the sensitised receptors. The standalone record's framing invites a tardive rating its own routing rule would veto. | Rubric 5-HT2A row ('plausible' in tardive) must be read as state-qualified; a flat mechanism-level rating contradicts htr2a-direction-selection-by-tardive-substrate-state. | Annotate serotonin-ht2a-receptor-antagonism with the supply-hazard caveat and defer tardive/withdrawal ratings to the direction-selection record. |
| medium | `astrocytic-gaba-bestrophin-tonic-inhibition`<br>`astrocytic-striatal-gaba-tone-normalisation` | Two records assign opposite valence to the same effector: BEST1-mediated astrocytic GABA release is 'inhibitory support to be strengthened' in one record and part of the pathological reactive-astrocyte GABA shift to be normalised in the other, with no cross-reference or state-conditioning. (A third record, reactive-astrocyte-best1-glutamate-efflux, gives BEST1 a third role — glutamate efflux — which compounds the ambiguity.) | Same-mechanism consistency: pathways describing one mechanism cannot carry opposite phenotype signs without an explicit state/compartment qualifier. | Merge into one dual-role record stating that BEST1 support is helpful only where the astrocytic GABA source is deficient (GABAergic withdrawal) and harmful where reactive-astrocyte handling has shifted ambient GABA upward. |
| medium | `cin-m2-m4-autoreceptor-engagement`<br>`striatal-h3-heteroreceptor-brake-on-cholinergic-terminals`<br>`kcna-ignored`<br>`striatal-tan-d2-supersensitivity-ach-deficit-tardive` | The M2/M4-autoreceptor and H3-on-cholinergic-terminal records both claim 'anticholinergic-like relief without the tardive liability', but the tardive state is defined by striatal ACh deficit (striatal-tan-d2-supersensitivity-ach-deficit-tardive). Any arm that lowers ACh release — presynaptic or not — points the tardive-wrong direction; only the H3 striatal record even flags the tension, and neither reconciles with the deficit model. | Asymmetry-table row 'Anticholinergic — worsens tardive': any ACh-release-lowering arm should carry tardive-negative or neutral-with-caveat ratings regardless of presynaptic site. | Add explicit tardive-negative caveats to cin-m2-m4-autoreceptor-engagement and striatal-h3-heteroreceptor-brake-on-cholinergic-terminals, or state the compartment condition under which presynaptic ACh trimming escapes the deficit-state objection. |
| medium | `levodopa-precursor-loading`<br>`endogenous-dopamine-competition-occupancy-buffering` | One record calls levodopa augmentation 'inert under full D2 blockade'; the other argues endogenous dopamine competition is 'the only coherent route by which raising dopamine gain could relieve acute akathisia'. Both cannot hold: competition either does or does not offset occupancy under blockade. | Internal consistency across records describing the same presynaptic-supply lever; also interfaces with catecholamine-supply-enlargement-supersensitivity-guard-rail, which correctly forbids supply enlargement in supersensitivity states. | Reconcile as a state-gated note (competition matters at partial occupancy; inert at saturation) and cross-reference the guard rail so neither record's acute rating is read unconditionally. |
| medium | `gpcr-heteromer-scaffolding-hypothesis-guard-rail`<br>`heteromer-dependent-claim-decomposition-rule`<br>`5ht2a-d2-heteromer-functional-interference`<br>`cb1-d2-heteromer-striatal-gain-control`<br>`adrenergic-alpha2a-d2-like-heteromer-terminal`<br>`melatonin-mt1-dopamine-d1-heteromer-retinal-basal`<br>`serotonin-ht1b-d2-heteromer-corticostriatal-terminal`<br>`histamine-h1-dopamine-d2-heteromer-striatal`<br>`ghrelin-ghsr-dopamine-heteromer-ventral`<br>`a2a-d3-d3-heteromer-stub`<br>`cb1-d2-heteromer-striatal-gain-control` | The corpus's own guard rails cap heteromer-dependent claims at +1 with confidence ≤0.2 and mode 'unclear', yet roughly two-thirds of the ~20 heteromer records (e.g. cb1-d2-heteromer-striatal-gain-control, adenosine-a2a-d3-heteromer-ventral-striatal, ghrelin-ghsr-dopamine-heteromer-ventral, melatonin-mt1-dopamine-d1-heteromer-retinal-basal) carry status 'draft' rather than the governance-consistent 'contested' flag the two a2a heteromer records use. Enforcement is inconsistent across the family. | The corpus's own heteromer-dependent-claim-decomposition-rule and its evidence-standard guard rail; inconsistent flagging risks heteromer-specific therapeutic increments being read at face value — the exact evidence-tier overstatement class this review is charged to find. | Either apply the contested/capped status uniformly to all heteromer-dependent records, or add an explicit per-record field carrying the guard-rail cap so downstream scoring cannot treat a draft heteromer record as unconditioned. |
| low | `beta2-adrenoceptor-antagonism-midbrain-dopamine-gain`<br>`arousal-coupled-midbrain-dopamine-gain-family` | The standalone beta-2-antagonism record still carries its disputed beta-2-to-dopamine-gain hypothesis as a standalone pathway, while the family rule (arousal-coupled-midbrain-dopamine-gain-family) explicitly quarantines the beta-2 arm's sign as disputed and unverified in humans. Two records, one disputed mechanism, no cross-reference. | Corpus's own family-rule discipline: disputed-sign arms must be rated under the family rule, not as standalone pathways with independent ratings. | Fold beta2-adrenoceptor-antagonism-midbrain-dopamine-gain into the family rule as its quarantined member and keep only the beta2-agonist-challenge-dopamine-gain-probe as the falsification instrument. |

## Probable duplicates

- `transient-vmat2-scaffolding-across-deblockade-window` + `vmat2-inhibition` → keep `vmat2-inhibition`. Both describe the identical intervention: short-course reversible VMAT2 inhibition co-timed with D2-antagonist taper to buffer supersensitivity unmasking. The canonical names describe the same manoeuvre from the store-depletion and the scaffolding frames. _Carry across:_ Carry the scaffold framing and exit conditions into vmat2-inhibition; the timing logic already lives in vesicular-refill-paced-depletion-taper and vmat2-depletion-withdrawal-suitability-gate, which should absorb the scheduling content. Retain vmat2-offset-kinetics-rebound-shape as the exit-kinetics arm.
- `striatal-histamine-h2-cassette-lever` + `striatal-histamine-h2-corticostriatal-facilitation` → keep `striatal-histamine-h2-corticostriatal-facilitation`. Both describe H2-Gs-cAMP facilitation of corticostriatal transmission in the D2-blockaded striatum with famotidine-class antagonism as the lever — one as mechanism, one as repurposed drug. Same molecular arm, same cassette (PPP1R1B), same striatal locus. A third record, striatal-histamine-h1h2-corticostriatal-facilitation, overlaps the H1 share and should become an alias of the split pair. _Carry across:_ Fold the famotidine deployment content into the H2-dominant decomposition record; add the explicit CNS-occupancy caveat (famotidine at gastric doses is largely BBB-excluded) before either record carries tardive-relevant ratings.
- `smoking-cessation-dual-arm-akathisia-unmasking` + `serotonergic-withdrawal-alpha4beta2-nicotinic-resensitisation-lability` → keep `smoking-cessation-dual-arm-akathisia-unmasking`. One compound window described twice: nicotinic desensitised-brake loss + CYP1A2 de-induction overlapping a serotonergic taper. The smoking record frames it under smoking cessation with antipsychotics; the other frames the same alpha4beta2 resensitisation window under SSRI taper. _Carry across:_ Carry the serotonergic-overlap clause into the smoking record's rationale; keep lc-nicotinic-excitation-reduction and nicotinic-excitation-of-tuberomammillary-neurons as the underlying mechanism records.
- `multitarget-serotonin-heteroreceptor-antagonism` + `mirtazapine-multi-arm-attribution` → keep `mirtazapine-multi-arm-attribution`. The class-level record (5-HT2A/2C/3 + alpha-2 antagonism) and the mirtazapine attribution record describe the same pharmacodynamic profile; the multitarget record adds no mechanism the agent-level records (mirtazapine, trazodone, cyproheptadine attributions) do not already carry. _Carry across:_ Demote multitarget-serotonin-heteroreceptor-antagonism to a class-level alias pointing at mirtazapine-multi-arm-attribution, and route the per-agent arms to trazodone-multi-arm-attribution, cyproheptadine-multi-arm-attribution and doxepin-multi-arm-attribution.
- `caffeine-a2a-tone-confound-audit` + `caffeine-exposure-interaction-audit` → keep `caffeine-a2a-tone-confound-audit`. Two audits of the same standing caffeine exposure split only by PK (CYP1A2 dynamics) and PD (A2A tone) arms of the identical exposure; the corpus elsewhere merges PK+PD audit pairs (see caffeine-a2a-tone-confound-audit's own target list including CYP1A2). _Carry across:_ Merge the CYP1A2-dynamics arm of caffeine-exposure-interaction-audit into the tone-confound audit as a second arm; retain caffeine-withdrawal-dysphoria-window and caffeine-exposure-interaction-audit's unique smoking-cessation crossover pointer.

## Gaps worth filling

| Priority | Proposed slug | Domain | Why |
|---|---|---|---|
| high | `unified-state-vector-lever-direction-router` | other | The corpus proves a dozen times that lever sign is state-dependent (a2a-direction-selection-by-d2-occupancy-state, htr2a-direction-selection-by-tardive-substrate-state, htr2c-direction-selection-by-d2-occupancy-state, cholinergic-direction-selection-by-phenotype-state, nmda-glycine-site-direction-selection-by-state-and-window, the vmat2 hub) and supplies the state measurements (dopamine-state-quadrant-assignment, striatal-d2-availability-pet-stratification, central-gabaergic-reserve-stratification, noradrenergic-tone-multimodal-phenotyping-panel), but nothing composes them. A router record joining the measured state vector to the per-lever direction table would convert the corpus from a hypothesis library into a decision instrument, and would have caught the ventral-A2A sign conflict automatically. |
| medium | `nonverbal-observational-akathisia-measurement` | nonpharmacological | The corpus's central routing instrument (bars-subjective-motor-dissociation-phenotyping) and its chronic-track assignment (striatal-insular-coupling-biomarker-panel) all presuppose reliable self-report of the subjective component. In exactly the populations most heavily antipsychotic-exposed, the subjective arm is unreportable, so the corpus's motor/subjective dissociation logic — its single best chronic-phenotype idea — has no measurement path. This is the largest single blind spot in an otherwise measurement-rich corpus. |
| medium | `clozapine-switch-rescue-refractory-tardive-akathisia` | pharmacokinetic | cross-taper-to-low-affinity-d2-agent is generic, but clozapine is the specific, evidence-anchored rescue for refractory tardive syndromes and carries its own arms (H1 sedation masking, muscarinic load, seizure and metabolic liability, CYP1A2 titration) that deserve an attribution record like those already written for propranolol, mirtazapine, trazodone and cyproheptadine. Its absence leaves the most evidence-backed tardive rescue move implicit in a generic record. |
| medium | `paediatric-akathisia-sequenced-response-protocol` | nonpharmacological | paediatric-developmental-striatal-vulnerability-window establishes the heightened-risk window and stakes but no sequenced management package follows, unlike the tardive, withdrawal, RLS-overlap, chronic-subjective and non-discontinuable tracks which all have protocols. A paediatric track would convert the vulnerability-window insight into the escalation-avoidance sequence the record itself calls 'higher stakes'. |
| medium | `non-d2-causative-exposure-audit-lithium-levetiracetam-flunarizine` | pharmacokinetic | The corpus audits occult D2 blockers (occult-d2-antagonist-coprescription-audit), serotonergic stacking and sympathomimetics, but omits several established akathisia-provoking classes — lithium, levetiracetam/brivaracetam, flunarizine/cinnarizine — whose removal is a causal lever of the same rank as occult-d2-antagonist-coprescription-audit. Their absence means the exposure bookkeeping is incomplete exactly where attribution is hardest. |
| medium | `chronic-motor-dominant-sequenced-protocol` | network_circuit | The corpus supplies a sequenced package for the subjective-dominant chronic track (chronic-subjective-dominant-integrated-protocol) and a routing instrument (chronic-akathisia-depletion-component-decoupling), but the motor-dominant chronic patient — the largest chronically-suffering group — has no sequenced counterpart combining depletion-with-floor-governance, SV2A-versus-VMAT2 selection, depotentiation and PV-interneuron protection. The routing logic exists; the motor-track package does not. |

---

_Hypothesis-generation for research. Not treatment guidance._