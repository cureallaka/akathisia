# Findings

_Generated from 1225 pathway records at the commit of 2026-09-28T09:19:11Z. Regenerate with `npm run report`._

> Hypothesis-generation for research. Not treatment guidance. Every mechanism here originates
> as model recall with no live literature retrieval; citations are checked against PubMed but
> the reasoning is not. Treat this as a map of what to investigate, not of what is true.

## Corpus health

| Metric | Value |
|---|---|
| Pathways | 1225 |
| Flat-restorative (helps all four phenotypes at ≥ +2) | 46 |
| Carrying a worsening rating in ≥ 1 phenotype | 159 |
| Citations with live verified PMIDs | 344 |
| Declared inference, no PMID claimed | 3428 |
| Backfilled citations (pending promotion review, not scored) | 937 |
| Mechanism systems covered | 32 / 32 |

**Citation audit (lifetime):** 355 citations ever claimed a PMID; 11 failed initial verification (3.1%): 5 repaired to real papers, 6 retracted to declared inference; 344 live PMIDs, all currently verified. The per-run "hallucination rate" is not reported: cite-repair exists to eliminate failed PMIDs, so a live ratio over what remains can only ever read 0%. The audit trail is the honest number.

## Falsification (Pass C)

- **falsify-2026-09-23**: **entered 50 · refuted 0 · weakened 14 · survived 27 · insufficient 9 · pending 0** — model judgement - GLM 5.3 Flash (Max-Thinking); verdicts and per-record query logs in `runs/falsify-2026-09-23/`.
- **falsify-2026-09-25** (rule persistent-priority): **entered 170 · refuted 1 · weakened 93 · survived 1 · insufficient 75 · pending 0** — model judgement (Claude Opus 5, with ranks 1-10 judged by Claude Opus 5.5); verdicts and per-record query logs in `runs/falsify-2026-09-25/`.
- **All runs combined**: **entered 220 · refuted 1 · weakened 107 · survived 28 · insufficient 84 · pending 0**.

Skeptic contract v1; every finding quote-verified against the cached PubMed abstract.

| # | Run | Pathway | Verdict | Strongest contradicting evidence |
|---|---|---|---|---|
| 1 | falsify-2026-09-23 | `cross-taper-to-low-affinity-d2-agent` | **WEAKENED** | [39464978](https://pubmed.ncbi.nlm.nih.gov/39464978/) (case_report_human) |
| 2 | falsify-2026-09-23 | `dose-reduction-of-causative-agent` | **SURVIVED** | — |
| 3 | falsify-2026-09-23 | `multi-agent-deprescribing-sequencing` | **INSUFFICIENT** | — |
| 4 | falsify-2026-09-23 | `dopaminergic-polypharmacy-burden-audit` | **WEAKENED** | [42725345](https://pubmed.ncbi.nlm.nih.gov/42725345/) (case_series_human) |
| 5 | falsify-2026-09-23 | `liquid-compounded-microtapering` | **SURVIVED** | — |
| 6 | falsify-2026-09-23 | `akathisia-emergent-suicidality-safety-protocol` | **WEAKENED** | [19552869](https://pubmed.ncbi.nlm.nih.gov/19552869/) (rct_human_adjacent) |
| 7 | falsify-2026-09-23 | `multi-arm-affinity-ranked-unmasking-sequence` | **SURVIVED** | — |
| 8 | falsify-2026-09-23 | `htr2a-gain-amplifier-family-rule` | **WEAKENED** | [38451521](https://pubmed.ncbi.nlm.nih.gov/38451521/) (rct_human_akathisia) |
| 9 | falsify-2026-09-23 | `rls-overlap-akathisia-subtype-protocol` | **INSUFFICIENT** | — |
| 10 | falsify-2026-09-23 | `corticostriatal-terminal-gain-convergence-node` | **SURVIVED** | — |
| 11 | falsify-2026-09-23 | `presynaptic-dopamine-supply-net-direction-audit` | **SURVIVED** | — |
| 12 | falsify-2026-09-23 | `sleep-deprivation-striatal-dopamine-threshold-lowering` | **SURVIVED** | — |
| 13 | falsify-2026-09-23 | `symptomatic-masking-overlay-ledger` | **SURVIVED** | — |
| 14 | falsify-2026-09-23 | `brain-iron-deficiency-convergence-node` | **SURVIVED** | — |
| 15 | falsify-2026-09-23 | `m1-m4-agonist-substitution-for-d2-antagonist` | **SURVIVED** | — |
| 16 | falsify-2026-09-23 | `voluntary-movement-reafference-loop-closure` | **SURVIVED** | — |
| 17 | falsify-2026-09-23 | `amantadine-dual-arm-attribution` | **WEAKENED** | [6470196](https://pubmed.ncbi.nlm.nih.gov/6470196/) (case_report_human) |
| 18 | falsify-2026-09-23 | `habit-reversal-competing-response-training` | **INSUFFICIENT** | — |
| 19 | falsify-2026-09-23 | `iron-deficiency-striatal-dopaminergic-remodelling` | **SURVIVED** | — |
| 20 | falsify-2026-09-23 | `iron-repletion-ferritin-deficiency` | **SURVIVED** | — |
| 21 | falsify-2026-09-23 | `a2a-gs-arm-of-indirect-msn-camp-cassette` | **SURVIVED** | — |
| 22 | falsify-2026-09-23 | `sv2a-binding-release-probability-limitation` | **WEAKENED** | [41939688](https://pubmed.ncbi.nlm.nih.gov/41939688/) (case_series_human) |
| 23 | falsify-2026-09-23 | `h3-heteroreceptor-brake-on-corticostriatal-glutamate-terminals` | **SURVIVED** | — |
| 24 | falsify-2026-09-23 | `grm5-negative-allosteric-modulation` | **SURVIVED** | — |
| 25 | falsify-2026-09-23 | `exercise-induced-myokine-anti-inflammatory-tone` | **SURVIVED** | — |
| 26 | falsify-2026-09-23 | `fabp-inhibition-endocannabinoid-carrier-tone` | **WEAKENED** | [35875351](https://pubmed.ncbi.nlm.nih.gov/35875351/) (animal_adjacent) |
| 27 | falsify-2026-09-23 | `grin2b-preferring-antagonism` | **SURVIVED** | — |
| 28 | falsify-2026-09-23 | `grm2-grm3-presynaptic-activation` | **WEAKENED** | [23694720](https://pubmed.ncbi.nlm.nih.gov/23694720/) (rct_human_adjacent) |
| 29 | falsify-2026-09-23 | `grm4-positive-allosteric-modulation` | **WEAKENED** | [35218231](https://pubmed.ncbi.nlm.nih.gov/35218231/) (rct_human_adjacent) |
| 30 | falsify-2026-09-23 | `kappa-opioid-receptor-antagonism` | **SURVIVED** | — |
| 31 | falsify-2026-09-23 | `peak-trough-locked-symptom-timing-phenotyping` | **INSUFFICIENT** | — |
| 32 | falsify-2026-09-23 | `riluzole-presynaptic-glutamate-release-reduction` | **WEAKENED** | [34979637](https://pubmed.ncbi.nlm.nih.gov/34979637/) (case_series_human) |
| 33 | falsify-2026-09-23 | `striatal-dopamine-acetylcholine-balance-restoration` | **INSUFFICIENT** | — |
| 34 | falsify-2026-09-23 | `mglu5-fyn-nmda-potentiation-amplifier` | **INSUFFICIENT** | — |
| 35 | falsify-2026-09-23 | `cb1-positive-allosteric-modulation` | **INSUFFICIENT** | — |
| 36 | falsify-2026-09-23 | `faah-inhibition-anandamide-elevation` | **SURVIVED** | — |
| 37 | falsify-2026-09-23 | `occult-iron-loss-source-audit` | **INSUFFICIENT** | — |
| 38 | falsify-2026-09-23 | `terminal-m4-heteroreceptor-brake-on-corticostriatal-glutamate` | **WEAKENED** | [12729838](https://pubmed.ncbi.nlm.nih.gov/12729838/) (animal_adjacent) |
| 39 | falsify-2026-09-23 | `endocannabinoid-system-modulation` | **SURVIVED** | — |
| 40 | falsify-2026-09-23 | `aerobic-exercise-endocannabinoid-elevation` | **SURVIVED** | — |
| 41 | falsify-2026-09-23 | `exercise-and-environmental-enrichment` | **SURVIVED** | — |
| 42 | falsify-2026-09-23 | `perimenopausal-oestradiol-withdrawal-akathisia` | **WEAKENED** | [3924191](https://pubmed.ncbi.nlm.nih.gov/3924191/) (rct_human_adjacent) |
| 43 | falsify-2026-09-23 | `ampa-receptor-antagonism-corticostriatal` | **SURVIVED** | — |
| 44 | falsify-2026-09-23 | `cannabidiol-multi-target-modulation` | **WEAKENED** | [36328984](https://pubmed.ncbi.nlm.nih.gov/36328984/) (animal_akathisia_model) |
| 45 | falsify-2026-09-23 | `htr2a-receptor-downregulation-induction` | **WEAKENED** | [21737536](https://pubmed.ncbi.nlm.nih.gov/21737536/) (animal_adjacent) |
| 46 | falsify-2026-09-23 | `symptom-triggered-closed-loop-neuromodulation` | **INSUFFICIENT** | — |
| 47 | falsify-2026-09-23 | `serotonergic-load-deprescribing` | **SURVIVED** | — |
| 48 | falsify-2026-09-23 | `postsynaptic-d2-supersensitivity-tardive` | **SURVIVED** | — |
| 49 | falsify-2026-09-23 | `d2-occupancy-window-dose-individualisation` | **SURVIVED** | — |
| 50 | falsify-2026-09-23 | `depot-to-oral-conversion-for-titrability` | **SURVIVED** | — |
| 51 | falsify-2026-09-25 | `taper-phase-emergence-attribution` | **WEAKENED** | [30528171](https://pubmed.ncbi.nlm.nih.gov/30528171/) (mechanistic_inference) |
| 52 | falsify-2026-09-25 | `withdrawal-to-chronic-conversion-prevention` | **WEAKENED** | [11267639](https://pubmed.ncbi.nlm.nih.gov/11267639/) (animal_adjacent) |
| 53 | falsify-2026-09-25 | `taper-plateau-hold-resumption-rule` | **INSUFFICIENT** | — |
| 54 | falsify-2026-09-25 | `multilayer-tardive-response-tracking-panel` | **WEAKENED** | [2137000](https://pubmed.ncbi.nlm.nih.gov/2137000/) (case_series_human) |
| 55 | falsify-2026-09-25 | `serotonergic-withdrawal-alpha4beta2-nicotinic-resensitisation-lability` | **INSUFFICIENT** | — |
| 56 | falsify-2026-09-25 | `withdrawal-restlessness-multichannel-package` | **WEAKENED** | [38451521](https://pubmed.ncbi.nlm.nih.gov/38451521/) (rct_human_adjacent) |
| 57 | falsify-2026-09-25 | `metaplasticity-threshold-retuning` | **INSUFFICIENT** | — |
| 58 | falsify-2026-09-25 | `striatal-insular-coupling-biomarker-panel` | **INSUFFICIENT** | — |
| 59 | falsify-2026-09-25 | `bdnf-trkb-signaling-restoration` | **WEAKENED** | [24411528](https://pubmed.ncbi.nlm.nih.gov/24411528/) (rct_human_adjacent) |
| 60 | falsify-2026-09-25 | `withdrawal-glutamate-rebound-dampening` | **WEAKENED** | [31688396](https://pubmed.ncbi.nlm.nih.gov/31688396/) (rct_human_adjacent) |
| 61 | falsify-2026-09-25 | `nmdar-dependent-depotentiation-of-corticostriatal-synapses` | **INSUFFICIENT** | — |
| 62 | falsify-2026-09-25 | `cystine-glutamate-antiporter-restoration` | **WEAKENED** | [41184790](https://pubmed.ncbi.nlm.nih.gov/41184790/) (rct_human_adjacent) |
| 63 | falsify-2026-09-25 | `hyperbolic-proportional-dose-tapering` | **WEAKENED** | [39394455](https://pubmed.ncbi.nlm.nih.gov/39394455/) (rct_human_adjacent) |
| 64 | falsify-2026-09-25 | `slc1a2-glt1-upregulation` | **WEAKENED** | [38825587](https://pubmed.ncbi.nlm.nih.gov/38825587/) (case_series_human) |
| 65 | falsify-2026-09-25 | `extrasynaptic-nmdar-tonic-overdrive-restraint` | **WEAKENED** | [31688396](https://pubmed.ncbi.nlm.nih.gov/31688396/) (rct_human_adjacent) |
| 66 | falsify-2026-09-25 | `vmat2` | **WEAKENED** | [31974564](https://pubmed.ncbi.nlm.nih.gov/31974564/) (rct_human_adjacent) |
| 67 | falsify-2026-09-25 | `htr2a-antagonism-slow-wave-sleep-restoration` | **WEAKENED** | [12826992](https://pubmed.ncbi.nlm.nih.gov/12826992/) (rct_human_akathisia) |
| 68 | falsify-2026-09-25 | `coordinated-reset-desynchronization-neuromodulation` | **WEAKENED** | [35326273](https://pubmed.ncbi.nlm.nih.gov/35326273/) (rct_human_adjacent) |
| 69 | falsify-2026-09-25 | `chronopharmacological-dose-timing-alignment` | **INSUFFICIENT** | — |
| 70 | falsify-2026-09-25 | `presynaptic-depletion-safety-corridor` | **WEAKENED** | [36242718](https://pubmed.ncbi.nlm.nih.gov/36242718/) (rct_human_adjacent) |
| 71 | falsify-2026-09-25 | `circulating-catecholamine-area-postrema-lc-route` | **WEAKENED** | [9335204](https://pubmed.ncbi.nlm.nih.gov/9335204/) (animal_akathisia_model) |
| 72 | falsify-2026-09-25 | `sleep-onset-stillness-conflict-conditioning` | **INSUFFICIENT** | — |
| 73 | falsify-2026-09-25 | `chronic-subjective-dominant-integrated-protocol` | **WEAKENED** | [39024181](https://pubmed.ncbi.nlm.nih.gov/39024181/) (case_series_human) |
| 74 | falsify-2026-09-25 | `scheduled-exercise-circadian-entrainment` | **WEAKENED** | [41370003](https://pubmed.ncbi.nlm.nih.gov/41370003/) (rct_human_adjacent) |
| 75 | falsify-2026-09-25 | `crh-locus-coeruleus-excitatory-drive` | **WEAKENED** | [20455246](https://pubmed.ncbi.nlm.nih.gov/20455246/) (rct_human_adjacent) |
| 76 | falsify-2026-09-25 | `striatal-msn-dendritic-spine-restoration` | **WEAKENED** | [9270058](https://pubmed.ncbi.nlm.nih.gov/9270058/) (animal_adjacent) |
| 77 | falsify-2026-09-25 | `bars-subjective-motor-dissociation-phenotyping` | **WEAKENED** | [28531028](https://pubmed.ncbi.nlm.nih.gov/28531028/) (case_series_human) |
| 78 | falsify-2026-09-25 | `social-evaluative-threat-stigma-arousal-amplification` | **WEAKENED** | [40877833](https://pubmed.ncbi.nlm.nih.gov/40877833/) (case_series_human) |
| 79 | falsify-2026-09-25 | `urge-relief-operant-entrenchment` | **INSUFFICIENT** | — |
| 80 | falsify-2026-09-25 | `serotonergic-htr2a-lc-excitation` | **WEAKENED** | [38451521](https://pubmed.ncbi.nlm.nih.gov/38451521/) (rct_human_akathisia) |
| 81 | falsify-2026-09-25 | `nptx2-ampar-clustering-feedforward-inhibition` | **INSUFFICIENT** | — |
| 82 | falsify-2026-09-25 | `brief-reinstatement-with-controlled-retaper` | **WEAKENED** | [37797288](https://pubmed.ncbi.nlm.nih.gov/37797288/) (rct_human_adjacent) |
| 83 | falsify-2026-09-25 | `d2-renormalisation-obstruction-audit` | **INSUFFICIENT** | — |
| 84 | falsify-2026-09-25 | `kynurenine-pathway-diversion-from-quinolinic-acid` | **INSUFFICIENT** | — |
| 85 | falsify-2026-09-25 | `pregnenolone-precursor-supplementation` | **WEAKENED** | [25030803](https://pubmed.ncbi.nlm.nih.gov/25030803/) (rct_human_adjacent) |
| 86 | falsify-2026-09-25 | `mindful-movement-proprioceptive-interoceptive-training` | **INSUFFICIENT** | — |
| 87 | falsify-2026-09-25 | `nmda-glycine-site-direction-selection-by-state-and-window` | **WEAKENED** | [40945815](https://pubmed.ncbi.nlm.nih.gov/40945815/) (rct_human_adjacent) |
| 88 | falsify-2026-09-25 | `astrocytic-grm3-trophic-control-of-glutamate-clearance` | **WEAKENED** | [35885427](https://pubmed.ncbi.nlm.nih.gov/35885427/) (case_series_human) |
| 89 | falsify-2026-09-25 | `homeostatic-intrinsic-excitability-renormalisation` | **WEAKENED** | [39394455](https://pubmed.ncbi.nlm.nih.gov/39394455/) (rct_human_adjacent) |
| 90 | falsify-2026-09-25 | `silent-synapse-maturation-withdrawal-window` | **WEAKENED** | [41353489](https://pubmed.ncbi.nlm.nih.gov/41353489/) (in_vitro) |
| 91 | falsify-2026-09-25 | `mesolimbic-ecb-stress-coping-buffer` | **WEAKENED** | [36696154](https://pubmed.ncbi.nlm.nih.gov/36696154/) (rct_human_adjacent) |
| 92 | falsify-2026-09-25 | `neuroimmune-endocrine-eaat2-suppression-reversal` | **WEAKENED** | [24424098](https://pubmed.ncbi.nlm.nih.gov/24424098/) (case_series_human) |
| 93 | falsify-2026-09-25 | `monoamine-depletion-psychiatric-safety-surveillance` | **WEAKENED** | [42267238](https://pubmed.ncbi.nlm.nih.gov/42267238/) (rct_human_adjacent) |
| 94 | falsify-2026-09-25 | `anticholinergic-deprescribing-attribution-window` | **WEAKENED** | [37838358](https://pubmed.ncbi.nlm.nih.gov/37838358/) (case_series_human) |
| 95 | falsify-2026-09-25 | `pineal-beta1-melatonin-suppression-compensation` | **WEAKENED** | [41874004](https://pubmed.ncbi.nlm.nih.gov/41874004/) (rct_human_adjacent) |
| 96 | falsify-2026-09-25 | `cbt-i-sleep-consolidation` | **INSUFFICIENT** | — |
| 97 | falsify-2026-09-25 | `propranolol-response-heterogeneity-moderators` | **WEAKENED** | [41324541](https://pubmed.ncbi.nlm.nih.gov/41324541/) (case_series_human) |
| 98 | falsify-2026-09-25 | `tuberomammillary-histaminergic-overdrive` | **WEAKENED** | [33131965](https://pubmed.ncbi.nlm.nih.gov/33131965/) (rct_human_adjacent) |
| 99 | falsify-2026-09-25 | `multi-arm-worst-case-union-rating-rule` | **INSUFFICIENT** | — |
| 100 | falsify-2026-09-25 | `glucocorticoid-allopregnanolone-deficit-loop` | **WEAKENED** | [3924191](https://pubmed.ncbi.nlm.nih.gov/3924191/) (rct_human_adjacent) |
| 101 | falsify-2026-09-25 | `noradrenergic-arousal-impulsivity-coupling` | **WEAKENED** | [38451521](https://pubmed.ncbi.nlm.nih.gov/38451521/) (rct_human_akathisia) |
| 102 | falsify-2026-09-25 | `opioid-maintenance-akathisia-attribution-checkpoint` | **WEAKENED** | [41998146](https://pubmed.ncbi.nlm.nih.gov/41998146/) (animal_adjacent) |
| 103 | falsify-2026-09-25 | `tardive-three-layer-integrated-protocol` | **WEAKENED** | [39695322](https://pubmed.ncbi.nlm.nih.gov/39695322/) (rct_human_adjacent) |
| 104 | falsify-2026-09-25 | `glutathione-repletion` | **INSUFFICIENT** | — |
| 105 | falsify-2026-09-25 | `process-s-homeostatic-pressure-restoration` | **WEAKENED** | [22105450](https://pubmed.ncbi.nlm.nih.gov/22105450/) (case_series_human) |
| 106 | falsify-2026-09-25 | `structured-aerobic-exercise` | **INSUFFICIENT** | — |
| 107 | falsify-2026-09-25 | `withdrawal-conversion-risk-score` | **INSUFFICIENT** | — |
| 108 | falsify-2026-09-25 | `allopregnanolone-deficit-convergence-node` | **INSUFFICIENT** | — |
| 109 | falsify-2026-09-25 | `mitochondrial-permeability-transition-pore-restraint` | **INSUFFICIENT** | — |
| 110 | falsify-2026-09-25 | `orthostatic-intolerance-dysautonomia-mimic-differentiation` | **WEAKENED** | [41870480](https://pubmed.ncbi.nlm.nih.gov/41870480/) (mechanistic_inference) |
| 111 | falsify-2026-09-25 | `adenosine-brake-on-tuberomammillary-arousal-output` | **WEAKENED** | [40535404](https://pubmed.ncbi.nlm.nih.gov/40535404/) (case_series_human) |
| 112 | falsify-2026-09-25 | `aggregate-histaminergic-pharmacodynamic-burden-audit` | **WEAKENED** | [41626088](https://pubmed.ncbi.nlm.nih.gov/41626088/) (case_report_human) |
| 113 | falsify-2026-09-25 | `deltafosb-striatal-entrenchment-decay` | **INSUFFICIENT** | — |
| 114 | falsify-2026-09-25 | `endocannabinoid-corticostriatal-ltd-restoration` | **INSUFFICIENT** | — |
| 115 | falsify-2026-09-25 | `expectation-nocebo-amplification-of-restlessness` | **INSUFFICIENT** | — |
| 116 | falsify-2026-09-25 | `resonance-frequency-breathing-hrv-biofeedback` | **WEAKENED** | [42156977](https://pubmed.ncbi.nlm.nih.gov/42156977/) (rct_human_adjacent) |
| 117 | falsify-2026-09-25 | `tmn-h1-insular-interoceptive-salience-drive` | **WEAKENED** | [34252190](https://pubmed.ncbi.nlm.nih.gov/34252190/) (case_series_human) |
| 118 | falsify-2026-09-25 | `movement-suppression-conflict-reduction` | **WEAKENED** | [42389054](https://pubmed.ncbi.nlm.nih.gov/42389054/) (case_series_human) |
| 119 | falsify-2026-09-25 | `grm5-upregulation-under-chronic-d2-blockade` | **WEAKENED** | [34014397](https://pubmed.ncbi.nlm.nih.gov/34014397/) (rct_human_adjacent) |
| 120 | falsify-2026-09-25 | `prefrontal-a2a-dendritic-network-stabilisation` | **WEAKENED** | [30712404](https://pubmed.ncbi.nlm.nih.gov/30712404/) (rct_human_adjacent) |
| 121 | falsify-2026-09-25 | `dagl-mediated-2ag-synthesis-restoration` | **INSUFFICIENT** | — |
| 122 | falsify-2026-09-25 | `gls-glutaminase-flux-limitation` | **INSUFFICIENT** | — |
| 123 | falsify-2026-09-25 | `grin2a-grin2b-synaptic-ratio-renormalisation` | **WEAKENED** | [23226551](https://pubmed.ncbi.nlm.nih.gov/23226551/) (case_series_human) |
| 124 | falsify-2026-09-25 | `nmda-glycine-co-agonist-site-antagonism` | **INSUFFICIENT** | — |
| 125 | falsify-2026-09-25 | `gad1-gad2-expression-restoration` | **INSUFFICIENT** | — |
| 126 | falsify-2026-09-25 | `iron-deficiency-corticostriatal-plasticity-permission` | **WEAKENED** | [23212700](https://pubmed.ncbi.nlm.nih.gov/23212700/) (case_series_human) |
| 127 | falsify-2026-09-25 | `lateral-habenula-kor-dynorphin-aversion-drive` | **INSUFFICIENT** | — |
| 128 | falsify-2026-09-25 | `astrocytic-slc1a3-eaat1-clearance-support` | **WEAKENED** | [39982625](https://pubmed.ncbi.nlm.nih.gov/39982625/) (animal_adjacent) |
| 129 | falsify-2026-09-25 | `cp-ampa-receptor-trafficking-reversal` | **WEAKENED** | [37355656](https://pubmed.ncbi.nlm.nih.gov/37355656/) (animal_adjacent) |
| 130 | falsify-2026-09-25 | `nape-pld-nae-biosynthesis-enhancement` | **INSUFFICIENT** | — |
| 131 | falsify-2026-09-25 | `naag-elevation-via-gcpii-inhibition` | **INSUFFICIENT** | — |
| 132 | falsify-2026-09-25 | `distal-skin-warming-core-cooling-sleep-onset` | **WEAKENED** | [34419870](https://pubmed.ncbi.nlm.nih.gov/34419870/) (rct_human_adjacent) |
| 133 | falsify-2026-09-25 | `evening-melanopsin-light-avoidance` | **WEAKENED** | [42682270](https://pubmed.ncbi.nlm.nih.gov/42682270/) (rct_human_adjacent) |
| 134 | falsify-2026-09-25 | `sleep-architecture-repair` | **WEAKENED** | [22105450](https://pubmed.ncbi.nlm.nih.gov/22105450/) (case_series_human) |
| 135 | falsify-2026-09-25 | `social-jetlag-chronotype-misalignment-amplifier` | **INSUFFICIENT** | — |
| 136 | falsify-2026-09-25 | `social-rhythm-regularity-stabilisation` | **WEAKENED** | [38837133](https://pubmed.ncbi.nlm.nih.gov/38837133/) (rct_human_adjacent) |
| 137 | falsify-2026-09-25 | `occult-nocturnal-fragmentation-contributor-audit` | **WEAKENED** | [42747526](https://pubmed.ncbi.nlm.nih.gov/42747526/) (rct_human_adjacent) |
| 138 | falsify-2026-09-25 | `scn-bright-light-phase-entrainment` | **INSUFFICIENT** | — |
| 139 | falsify-2026-09-25 | `allopregnanolone-gaba-a-pam` | **INSUFFICIENT** | — |
| 140 | falsify-2026-09-25 | `dlmo-guided-phase-positioning-stratification` | **INSUFFICIENT** | — |
| 141 | falsify-2026-09-25 | `extended-evening-darkness-arousal-reduction` | **WEAKENED** | [41421618](https://pubmed.ncbi.nlm.nih.gov/41421618/) (rct_human_adjacent) |
| 142 | falsify-2026-09-25 | `post-depressant-ei-setpoint-drift` | **INSUFFICIENT** | — |
| 143 | falsify-2026-09-25 | `adenosine-a2a-receptor-antagonism` | **SURVIVED** | — |
| 144 | falsify-2026-09-25 | `obstructive-sleep-apnea-correction` | **WEAKENED** | [22105450](https://pubmed.ncbi.nlm.nih.gov/22105450/) (case_series_human) |
| 145 | falsify-2026-09-25 | `slow-wave-sleep-enhancement` | **WEAKENED** | [42191834](https://pubmed.ncbi.nlm.nih.gov/42191834/) (rct_human_adjacent) |
| 146 | falsify-2026-09-25 | `hrh1-upregulation-transition-rebound` | **WEAKENED** | [33131965](https://pubmed.ncbi.nlm.nih.gov/33131965/) (rct_human_adjacent) |
| 147 | falsify-2026-09-25 | `wake-state-cholinergic-tone-coupling` | **INSUFFICIENT** | — |
| 148 | falsify-2026-09-25 | `alcohol-superimposed-gaba-deficit-cycle` | **WEAKENED** | [29663328](https://pubmed.ncbi.nlm.nih.gov/29663328/) (rct_human_adjacent) |
| 149 | falsify-2026-09-25 | `glucocorticoid-amygdala-threat-sensitisation` | **WEAKENED** | [42586788](https://pubmed.ncbi.nlm.nih.gov/42586788/) (animal_adjacent) |
| 150 | falsify-2026-09-25 | `endocannabinoid-glucocorticoid-feedback-restoration` | **INSUFFICIENT** | — |
| 151 | falsify-2026-09-25 | `srd5a-neurosteroid-biosynthesis-enhancement` | **WEAKENED** | [25030803](https://pubmed.ncbi.nlm.nih.gov/25030803/) (rct_human_adjacent) |
| 152 | falsify-2026-09-25 | `tmn-histaminergic-nocturnal-arousal-fragmenting-sleep` | **WEAKENED** | [34252190](https://pubmed.ncbi.nlm.nih.gov/34252190/) (case_series_human) |
| 153 | falsify-2026-09-25 | `glucocorticoid-gabaergic-interneuron-suppression` | **INSUFFICIENT** | — |
| 154 | falsify-2026-09-25 | `striatal-tan-d2-supersensitivity-ach-deficit-tardive` | **WEAKENED** | [40224553](https://pubmed.ncbi.nlm.nih.gov/40224553/) (case_series_human) |
| 155 | falsify-2026-09-25 | `gio-protein-upregulation-post-receptor-supersensitisation` | **INSUFFICIENT** | — |
| 156 | falsify-2026-09-25 | `kynurenic-acid-endogenous-glycine-site-antagonism` | **INSUFFICIENT** | — |
| 157 | falsify-2026-09-25 | `withdrawal-kindling-prevention` | **WEAKENED** | [31688396](https://pubmed.ncbi.nlm.nih.gov/31688396/) (rct_human_adjacent) |
| 158 | falsify-2026-09-25 | `d2-receptor-phosphorylation-barcode-retuning` | **INSUFFICIENT** | — |
| 159 | falsify-2026-09-25 | `gaba-a-subunit-reconfiguration-reversal` | **WEAKENED** | [38976524](https://pubmed.ncbi.nlm.nih.gov/38976524/) (case_series_human) |
| 160 | falsify-2026-09-25 | `vta-local-gabaergic-interneuron-restraint` | **INSUFFICIENT** | — |
| 161 | falsify-2026-09-25 | `astrocytic-kir41-spatial-buffering` | **INSUFFICIENT** | — |
| 162 | falsify-2026-09-25 | `orexin-receptor-antagonism` | **WEAKENED** | [39260076](https://pubmed.ncbi.nlm.nih.gov/39260076/) (rct_human_adjacent) |
| 163 | falsify-2026-09-25 | `rem-rebound-serotonergic-withdrawal-fragmentation` | **INSUFFICIENT** | — |
| 164 | falsify-2026-09-25 | `muscarinic-burden-sleep-architecture-fragmentation` | **INSUFFICIENT** | — |
| 165 | falsify-2026-09-25 | `lc-adenylyl-cyclase-sensitisation-reversal` | **WEAKENED** | [2115910](https://pubmed.ncbi.nlm.nih.gov/2115910/) (animal_adjacent) |
| 166 | falsify-2026-09-25 | `a11-diencephalospinal-dopamine-support` | **WEAKENED** | [29756335](https://pubmed.ncbi.nlm.nih.gov/29756335/) (rct_human_adjacent) |
| 167 | falsify-2026-09-25 | `gaba-a-surface-trafficking-stabilisation` | **INSUFFICIENT** | — |
| 168 | falsify-2026-09-25 | `neurosteroid-disrupting-coexposure-audit` | **INSUFFICIENT** | — |
| 169 | falsify-2026-09-25 | `hpa-axis-dysregulation` | **WEAKENED** | [39869966](https://pubmed.ncbi.nlm.nih.gov/39869966/) (rct_human_adjacent) |
| 170 | falsify-2026-09-25 | `lipophilic-beta-blocker-nocturnal-arousal-cost` | **WEAKENED** | [2878741](https://pubmed.ncbi.nlm.nih.gov/2878741/) (rct_human_adjacent) |
| 171 | falsify-2026-09-25 | `nocturnal-locus-coeruleus-dearousal-failure` | **WEAKENED** | [39788123](https://pubmed.ncbi.nlm.nih.gov/39788123/) (animal_adjacent) |
| 172 | falsify-2026-09-25 | `inflammatory-cytokine-vagal-lc-activation` | **INSUFFICIENT** | — |
| 173 | falsify-2026-09-25 | `noradrenergic-precision-weighting-of-urge-signals` | **WEAKENED** | [30712404](https://pubmed.ncbi.nlm.nih.gov/30712404/) (rct_human_adjacent) |
| 174 | falsify-2026-09-25 | `vmat2-inhibition` | **WEAKENED** | [28265459](https://pubmed.ncbi.nlm.nih.gov/28265459/) (rct_human_adjacent) |
| 175 | falsify-2026-09-25 | `cue-conditioned-withdrawal-surge-extinction` | **INSUFFICIENT** | — |
| 176 | falsify-2026-09-25 | `nocturnal-hypoglycaemia-sleep-fragmentation-window` | **REFUTED** | [26407587](https://pubmed.ncbi.nlm.nih.gov/26407587/) (rct_human_adjacent) |
| 177 | falsify-2026-09-25 | `opioid-induced-sleep-architecture-fragmentation` | **WEAKENED** | [41881295](https://pubmed.ncbi.nlm.nih.gov/41881295/) (animal_adjacent) |
| 178 | falsify-2026-09-25 | `adenosine-tone-restoration-versus-supraphysiological-elevation-rule` | **WEAKENED** | [41660259](https://pubmed.ncbi.nlm.nih.gov/41660259/) (case_series_human) |
| 179 | falsify-2026-09-25 | `h1-signalling-tolerance-sedative-fade-under-stable-exposure` | **INSUFFICIENT** | — |
| 180 | falsify-2026-09-25 | `hpa-axis-multimodal-phenotyping-panel` | **INSUFFICIENT** | — |
| 181 | falsify-2026-09-25 | `transient-vmat2-scaffolding-across-deblockade-window` | **WEAKENED** | [29141124](https://pubmed.ncbi.nlm.nih.gov/29141124/) (rct_human_adjacent) |
| 182 | falsify-2026-09-25 | `exercise-induced-endogenous-opioid-elevation` | **INSUFFICIENT** | — |
| 183 | falsify-2026-09-25 | `lc-thalamic-relay-gating-of-interoceptive-traffic` | **INSUFFICIENT** | — |
| 184 | falsify-2026-09-25 | `circadian-gating-of-histaminergic-arousal-tone` | **INSUFFICIENT** | — |
| 185 | falsify-2026-09-25 | `just-in-time-adaptive-urge-regulation-prompts` | **WEAKENED** | [42761105](https://pubmed.ncbi.nlm.nih.gov/42761105/) (rct_human_adjacent) |
| 186 | falsify-2026-09-25 | `rhythmic-auditory-motor-entrainment` | **WEAKENED** | [42610977](https://pubmed.ncbi.nlm.nih.gov/42610977/) (rct_human_adjacent) |
| 187 | falsify-2026-09-25 | `central-gabaergic-reserve-stratification` | **WEAKENED** | [42299227](https://pubmed.ncbi.nlm.nih.gov/42299227/) (case_series_human) |
| 188 | falsify-2026-09-25 | `fkbp5-nr3c1-genotype-stratification` | **INSUFFICIENT** | — |
| 189 | falsify-2026-09-25 | `hdc-inhibition-histamine-synthesis-limitation` | **WEAKENED** | [42434853](https://pubmed.ncbi.nlm.nih.gov/42434853/) (animal_adjacent) |
| 190 | falsify-2026-09-25 | `acamprosate-glutamatergic-abstinence-stabilisation` | **INSUFFICIENT** | — |
| 191 | falsify-2026-09-25 | `lc-tonic-phasic-mode-imbalance` | **WEAKENED** | [24395021](https://pubmed.ncbi.nlm.nih.gov/24395021/) (rct_human_adjacent) |
| 192 | falsify-2026-09-25 | `nighttime-h3-agonism-for-nocturnal-restlessness-window` | **WEAKENED** | [32387137](https://pubmed.ncbi.nlm.nih.gov/32387137/) (animal_adjacent) |
| 193 | falsify-2026-09-25 | `intermittent-opioid-antagonist-renormalisation` | **WEAKENED** | [25590027](https://pubmed.ncbi.nlm.nih.gov/25590027/) (case_series_human) |
| 194 | falsify-2026-09-25 | `mchr1-agonism-sleep-promotion` | **WEAKENED** | [37793486](https://pubmed.ncbi.nlm.nih.gov/37793486/) (animal_adjacent) |
| 195 | falsify-2026-09-25 | `aquatic-immersion-hydrostatic-counterstimulation` | **INSUFFICIENT** | — |
| 196 | falsify-2026-09-25 | `spak-osr1-kinase-restraint-kcc2-preservation` | **INSUFFICIENT** | — |
| 197 | falsify-2026-09-25 | `vlpo-preoptic-sleep-switch-recruitment` | **INSUFFICIENT** | — |
| 198 | falsify-2026-09-25 | `pacap-pac1-lc-stress-drive-attenuation` | **INSUFFICIENT** | — |
| 199 | falsify-2026-09-25 | `low-grade-inflammatory-destabilisation-of-arousal-switching` | **INSUFFICIENT** | — |
| 200 | falsify-2026-09-25 | `anandamide-adenosine-a1-sleep-pressure-coupling` | **WEAKENED** | [36696154](https://pubmed.ncbi.nlm.nih.gov/36696154/) (rct_human_adjacent) |
| 201 | falsify-2026-09-25 | `diurnal-glutamate-clearance-rhythm` | **INSUFFICIENT** | — |
| 202 | falsify-2026-09-25 | `sympathetically-driven-emergency-myelopoiesis-limitation` | **INSUFFICIENT** | — |
| 203 | falsify-2026-09-25 | `thalamocortical-synchrony-restoration` | **INSUFFICIENT** | — |
| 204 | falsify-2026-09-25 | `gut-microbiome-tyramine-oct3-akathisia-axis` | **INSUFFICIENT** | — |
| 205 | falsify-2026-09-25 | `subanesthetic-ketamine-nmda-antagonism` | **INSUFFICIENT** | — |
| 206 | falsify-2026-09-25 | `vagal-afferent-gut-to-brain-signalling` | **INSUFFICIENT** | — |
| 207 | falsify-2026-09-25 | `glucocorticoid-striatal-d2-attrition` | **INSUFFICIENT** | — |
| 208 | falsify-2026-09-25 | `cns-penetrant-h1-antagonism` | **WEAKENED** | [33131965](https://pubmed.ncbi.nlm.nih.gov/33131965/) (rct_human_adjacent) |
| 209 | falsify-2026-09-25 | `crhr1-antagonism` | **WEAKENED** | [20455246](https://pubmed.ncbi.nlm.nih.gov/20455246/) (rct_human_adjacent) |
| 210 | falsify-2026-09-25 | `nutraceutical-hpa-blunting-arm` | **INSUFFICIENT** | — |
| 211 | falsify-2026-09-25 | `sedative-deepened-sleep-counterregulatory-failure` | **INSUFFICIENT** | — |
| 212 | falsify-2026-09-25 | `stress-induced-hpg-suppression` | **INSUFFICIENT** | — |
| 213 | falsify-2026-09-25 | `triheptanoin-anaplerotic-c5-substrate` | **INSUFFICIENT** | — |
| 214 | falsify-2026-09-25 | `central-chemoreflex-lc-drive-nocturnal-hypercapnia` | **WEAKENED** | [22105450](https://pubmed.ncbi.nlm.nih.gov/22105450/) (case_series_human) |
| 215 | falsify-2026-09-25 | `carotid-baroreflex-activation-sympatholysis` | **INSUFFICIENT** | — |
| 216 | falsify-2026-09-25 | `bla-ecb-extinction-facilitation-conditioned-arousal` | **INSUFFICIENT** | — |
| 217 | falsify-2026-09-25 | `astrocytic-glutamine-shuttle-support` | **INSUFFICIENT** | — |
| 218 | falsify-2026-09-25 | `smr-thalamocortical-neurofeedback` | **WEAKENED** | [38053609](https://pubmed.ncbi.nlm.nih.gov/38053609/) (rct_human_adjacent) |
| 219 | falsify-2026-09-25 | `h3-receptor-activation` | **WEAKENED** | [41492821](https://pubmed.ncbi.nlm.nih.gov/41492821/) (animal_adjacent) |
| 220 | falsify-2026-09-25 | `sert-renormalisation-after-chronic-blockade` | **INSUFFICIENT** | — |

Survived-searched is **not** support: it means the failure-phrased searches found no contradiction. Several top records are protocols whose claims the literature has never tested (INSUFFICIENT).

## Most translationally ready — broad and already supported

| # | Pathway | A | T | W | C | translational_readiness | Evidence | Pass C |
|---|---|---|---|---|---|---|---|---|
| 1 | `rls-overlap-akathisia-subtype-protocol`<br><sub>Sequenced package for akathisia carrying restless-legs biology: enrolment by the overlap endoph</sub> | +2 | +2 | +3 | +3 | **39.8** | rct_human_adjacent | INSUFFICIENT |
| 2 | `m1-m4-agonist-substitution-for-d2-antagonist`<br><sub>Replacing a D2 antagonist with the xanomeline-trospium M1/M4 agonist profile treats psychosis t</sub> | +3 | +3 | +2 | +2 | **36.9** | rct_human_adjacent | SURVIVED |
| 3 | `iron-repletion-ferritin-deficiency`<br><sub>Targets the ferritin-defined subgroup (roughly below 50-75 ng/mL) where akathisia and restless-</sub> | +3 | +2 | +2 | +2 | **36** | rct_human_adjacent | SURVIVED |
| 4 | `grm5-negative-allosteric-modulation`<br><sub>Blocking the allosteric site of striatal mGlu5 dampens corticostriatal glutamate amplification </sub> | +3 | +2 | +2 | +2 | **33** | rct_human_adjacent | SURVIVED |
| 5 | `aerobic-exercise-endocannabinoid-elevation`<br><sub>Sustained moderate aerobic exercise releases anandamide and 2-AG in proportion to intensity, en</sub> | +2 | +2 | +2 | +2 | **31.7** | rct_human_adjacent | SURVIVED |
| 6 | `exercise-and-environmental-enrichment`<br><sub>Deliberate physical training and enriched environments as a multi-system restorative stimulus -</sub> | +2 | +2 | +2 | +2 | **31.7** | rct_human_adjacent | SURVIVED |
| 7 | `dose-reduction-of-causative-agent`<br><sub>Lowering or stopping the drug driving akathisia - the baseline intervention against which every</sub> | +4 | +2 | +2 | +2 | **28.8** | case_series_human | SURVIVED |
| 8 | `lipophilic-beta-adrenoceptor-antagonism`<br><sub>Central lipophilic beta-1/beta-2 adrenoceptor antagonism (propranolol-class): the corpus's flag</sub> | +3 | +1 | +3 | +1 | **21.4** | rct_human_akathisia | — |
| 9 | `d2-occupancy-minimisation`<br><sub>Choosing agents and doses whose striatal D2 occupancy stays below the band at which extrapyrami</sub> | +4 | +2 | +2 | +1 | **20.1** | open_label_human_akathisia | — |
| 10 | `structured-aerobic-exercise`<br><sub>Repeated structured aerobic exercise sessions acutely mobilise striatal dopamine and, over week</sub> | +1 | +2 | +2 | +2 | **17.2** | rct_human_adjacent | INSUFFICIENT |
| 11 | `oxidative-redox-mitochondrial-support`<br><sub>The source-and-sink hub: chronic catecholamine turnover and neuroleptic-associated free-radical</sub> | +1 | +3 | +1 | +3 | **16.1** | rct_human_adjacent | — |
| 12 | `sert-occupancy-threshold-model`<br><sub>Extends the corpus's mature D2 occupancy-window framework to the serotonin transporter, proposi</sub> | +4 | +2 | +3 | +1 | **16** | case_series_human | — |
| 13 | `adenosine-a2a-receptor-antagonism`<br><sub>Blockade of striatal A2A receptors on D2-expressing indirect-pathway MSNs lowers cAMP/PKA drive</sub> | +4 | -1 | +2 | +2 | **14.8** | rct_human_adjacent | SURVIVED |
| 14 | `acute-akathisia-multichannel-response-sequencing`<br><sub>Ordered acute-response sequence that coordinates the four independently supported channels (dos</sub> | +4 | +1 | +2 | +1 | **14.6** | open_label_human_akathisia | — |
| 15 | `cacna2d1-alpha2delta-antagonism`<br><sub>Gabapentinoids bind the alpha2delta-1 auxiliary subunit of presynaptic calcium channels, reduci</sub> | +2 | +1 | +3 | +1 | **14.3** | rct_human_adjacent | — |

_Model recall: citations verified against PubMed, the reasoning is not._

## Highest discovery value — compelling and untested

The column this project exists for: high breadth, thin evidence. These are the ones worth
actually testing.

| # | Pathway | A | T | W | C | discovery_value | Evidence | Pass C |
|---|---|---|---|---|---|---|---|---|
| 1 | `multi-agent-deprescribing-sequencing`<br><sub>When akathisia arises on a stack (D2 antagonist plus serotonergic agent plus hypnotic plus anti</sub> | +3 | +2 | +4 | +2 | **49.1** | mechanistic_inference | INSUFFICIENT |
| 2 | `liquid-compounded-microtapering`<br><sub>Compounded oral liquids or manufactured micro-dose strips replace tablet-count steps with sub-m</sub> | +2 | +2 | +4 | +2 | **46.8** | mechanistic_inference | SURVIVED |
| 3 | `multi-arm-affinity-ranked-unmasking-sequence`<br><sub>Broad-spectrum antagonists shed their receptor arms in affinity-ranked order during dose reduct</sub> | +2 | +3 | +3 | +2 | **44.6** | mechanistic_inference | SURVIVED |
| 4 | `corticostriatal-terminal-gain-convergence-node`<br><sub>Sixteen records converge on one terminal parameter — release probability at corticostriatal glu</sub> | +2 | +3 | +3 | +2 | **43.6** | mechanistic_inference | SURVIVED |
| 5 | `presynaptic-dopamine-supply-net-direction-audit`<br><sub>A net-direction ledger summing every co-prescribed lever that raises or lowers presynaptic dopa</sub> | +2 | +3 | +2 | +2 | **41.9** | mechanistic_inference | SURVIVED |
| 6 | `sleep-deprivation-striatal-dopamine-threshold-lowering`<br><sub>Even single nights of shortened or fragmented sleep measurably reduce striatal D2/D3 receptor a</sub> | +2 | +2 | +2 | +3 | **41.8** | mechanistic_inference | SURVIVED |
| 7 | `symptomatic-masking-overlay-ledger`<br><sub>A programme-level register that tracks every active symptomatic masker - beta-blocker, H1-sedat</sub> | +2 | +2 | +3 | +2 | **41.8** | mechanistic_inference | SURVIVED |
| 8 | `brain-iron-deficiency-convergence-node`<br><sub>The ~28-record iron family splits into deficiency arms (striatal D2/DAT remodelling, A2A counte</sub> | +3 | +2 | +2 | +2 | **41.7** | mechanistic_inference | SURVIVED |
| 9 | `voluntary-movement-reafference-loop-closure`<br><sub>Structured voluntary movement (walking, cycling, competing responses) satisfies the sensorimoto</sub> | +2 | +2 | +2 | +3 | **41.1** | mechanistic_inference | SURVIVED |
| 10 | `habit-reversal-competing-response-training`<br><sub>The protocolised habit-reversal package — awareness training, early-warning detection, a sustai</sub> | +2 | +2 | +2 | +3 | **40.8** | mechanistic_inference | INSUFFICIENT |
| 11 | `iron-deficiency-striatal-dopaminergic-remodelling`<br><sub>Beyond its TH cofactor role, iron scarcity measurably reduces striatal D2 receptor expression a</sub> | +3 | +2 | +2 | +2 | **40.8** | mechanistic_inference | SURVIVED |
| 12 | `a2a-gs-arm-of-indirect-msn-camp-cassette`<br><sub>The A2A receptor's Gs-coupled drive on cAMP-PKA-DARPP-32 signalling is the adenosinergic half o</sub> | +3 | +2 | +2 | +2 | **39.8** | mechanistic_inference | SURVIVED |
| 13 | `h3-heteroreceptor-brake-on-corticostriatal-glutamate-terminals`<br><sub>Agonism at H3 receptors located on glutamatergic corticostriatal axon terminals trims vesicular</sub> | +2 | +2 | +3 | +2 | **39.4** | mechanistic_inference | SURVIVED |
| 14 | `exercise-induced-myokine-anti-inflammatory-tone`<br><sub>Repeated aerobic contraction releases muscle-derived myokines (IL-6 pulse, irisin, rising IL-1r</sub> | +2 | +2 | +2 | +3 | **39** | mechanistic_inference | SURVIVED |
| 15 | `grin2b-preferring-antagonism`<br><sub>Selective negative modulation of NMDA receptors containing the GluN2B subunit, which predominat</sub> | +2 | +2 | +3 | +2 | **38.6** | mechanistic_inference | SURVIVED |

_Model recall: citations verified against PubMed, the reasoning is not._

## Model-belief breadth (composite) — how strongly the generators rate a mechanism across phenotypes; not evidence

| # | Pathway | A | T | W | C | composite | Evidence | Pass C |
|---|---|---|---|---|---|---|---|---|
| 1 | `cross-taper-to-low-affinity-d2-agent`<br><sub>Replacing the akathisiogenic drug with one that binds D2 loosely and briefly or adds 5-HT2A ant</sub> | +4 | +3 | +3 | +2 | **53.9** | mechanistic_inference | WEAKENED |
| 2 | `dose-reduction-of-causative-agent`<br><sub>Lowering or stopping the drug driving akathisia - the baseline intervention against which every</sub> | +4 | +2 | +2 | +2 | **52.3** | case_series_human | SURVIVED |
| 3 | `multi-agent-deprescribing-sequencing`<br><sub>When akathisia arises on a stack (D2 antagonist plus serotonergic agent plus hypnotic plus anti</sub> | +3 | +2 | +4 | +2 | **51.7** | mechanistic_inference | INSUFFICIENT |
| 4 | `dopaminergic-polypharmacy-burden-audit`<br><sub>Audit of summed D2-occupancy contribution across every co-prescribed agent - stacked antipsycho</sub> | +4 | +2 | +2 | +2 | **49.5** | case_series_human | WEAKENED |
| 5 | `liquid-compounded-microtapering`<br><sub>Compounded oral liquids or manufactured micro-dose strips replace tablet-count steps with sub-m</sub> | +2 | +2 | +4 | +2 | **49.3** | mechanistic_inference | SURVIVED |
| 6 | `akathisia-emergent-suicidality-safety-protocol`<br><sub>Operationalises the documented association between akathisia and suicidality as a structured mo</sub> | +2 | +2 | +2 | +3 | **48.7** | mechanistic_inference | WEAKENED |
| 7 | `multi-arm-affinity-ranked-unmasking-sequence`<br><sub>Broad-spectrum antagonists shed their receptor arms in affinity-ranked order during dose reduct</sub> | +2 | +3 | +3 | +2 | **47** | mechanistic_inference | SURVIVED |
| 8 | `htr2a-gain-amplifier-family-rule`<br><sub>5-HT2A signalling multiplies excitatory gain on every channel it sits on - locus coeruleus arou</sub> | +3 | +2 | +2 | +3 | **46.9** | case_series_human | WEAKENED |
| 9 | `rls-overlap-akathisia-subtype-protocol`<br><sub>Sequenced package for akathisia carrying restless-legs biology: enrolment by the overlap endoph</sub> | +2 | +2 | +3 | +3 | **46.9** | rct_human_adjacent | INSUFFICIENT |
| 10 | `corticostriatal-terminal-gain-convergence-node`<br><sub>Sixteen records converge on one terminal parameter — release probability at corticostriatal glu</sub> | +2 | +3 | +3 | +2 | **45.9** | mechanistic_inference | SURVIVED |
| 11 | `presynaptic-dopamine-supply-net-direction-audit`<br><sub>A net-direction ledger summing every co-prescribed lever that raises or lowers presynaptic dopa</sub> | +2 | +3 | +2 | +2 | **44.1** | mechanistic_inference | SURVIVED |
| 12 | `sleep-deprivation-striatal-dopamine-threshold-lowering`<br><sub>Even single nights of shortened or fragmented sleep measurably reduce striatal D2/D3 receptor a</sub> | +2 | +2 | +2 | +3 | **44** | mechanistic_inference | SURVIVED |
| 13 | `symptomatic-masking-overlay-ledger`<br><sub>A programme-level register that tracks every active symptomatic masker - beta-blocker, H1-sedat</sub> | +2 | +2 | +3 | +2 | **44** | mechanistic_inference | SURVIVED |
| 14 | `brain-iron-deficiency-convergence-node`<br><sub>The ~28-record iron family splits into deficiency arms (striatal D2/DAT remodelling, A2A counte</sub> | +3 | +2 | +2 | +2 | **43.9** | mechanistic_inference | SURVIVED |
| 15 | `m1-m4-agonist-substitution-for-d2-antagonist`<br><sub>Replacing a D2 antagonist with the xanomeline-trospium M1/M4 agonist profile treats psychosis t</sub> | +3 | +3 | +2 | +2 | **43.4** | rct_human_adjacent | SURVIVED |

_Model recall: citations verified against PubMed, the reasoning is not._

## Flat-restorative pathways

Helping all four phenotypes at ≥ +2 with no worsening — the profile the scoring is built to surface.

- `a2a-gs-arm-of-indirect-msn-camp-cassette` — The A2A receptor's Gs-coupled drive on cAMP-PKA-DARPP-32 signalling is the adenosinergic half of the indirect-MSN intracellular cassette; D2 blockade removes the Gi half while this arm persists, and A2A antagonism rebalances the cassette.
- `aerobic-exercise-endocannabinoid-elevation` — Sustained moderate aerobic exercise releases anandamide and 2-AG in proportion to intensity, engaging the same presynaptic CB1 braking machinery as drug-based endocannabinoid augmentation while simultaneously repairing sleep, HPA tone and interoceptive calibration.
- `akathisia-emergent-suicidality-safety-protocol` — Operationalises the documented association between akathisia and suicidality as a structured monitoring protocol: baseline risk documentation plus scheduled re-screening anchored to initiation, titration, switch and taper milestones, with explicit escalation triggers.
- `amantadine-dual-arm-attribution` — Amantadine's akathisia and tardive-dyskinesia benefit is confounded between a weak uncompetitive NMDA arm and a weak dopamine-releasing arm; this record isolates the attribution problem so neither existing NMDA nor dopaminergic records inherit the evidence wholesale.
- `ampa-receptor-antagonism-corticostriatal` — Noncompetitive AMPA receptor antagonists shrink the fast excitatory postsynaptic current that carries cortical command signals into the striatum, lowering the gain of the cortico-striato-subthalamic machinery of restlessness.
- `brain-iron-deficiency-convergence-node` — The ~28-record iron family splits into deficiency arms (striatal D2/DAT remodelling, A2A counter-adaptation, serotonin synthesis, haem-antioxidant capacity, corticostriatal plasticity, myelin, anaemia-LC arousal), one hepcidin gate, one BBB delivery chain and a diagnostic fan — all feeding one repletion decision that is a routing precondition in two other families; this hub owns that decision.
- `cannabidiol-multi-target-modulation` — Non-intoxicating cannabidiol engages several low-affinity targets at once - 5-HT1A positive modulation, TRPV1 desensitisation, GPR55 antagonism, adenosine-uptake inhibition, CB1 negative allosteric modulation and NF-kB suppression - aimed at the subjective and inflammatory layers of akathisia rather than the dopaminergic core.
- `cb1-positive-allosteric-modulation` — A positive allosteric modulator at CB1 deepens the action of locally released 2-AG and anandamide, keeping the brake event-scoped at active synapses and sidestepping the tolerance machinery of orthosteric agonists.
- `corticostriatal-terminal-gain-convergence-node` — Sixteen records converge on one terminal parameter — release probability at corticostriatal glutamate synapses — via Gi/o heteroreceptor brakes (A1, alpha-2, CB1, H3, 5-HT2C, D2, M4), vesicular machinery (SV2A, VGLUT), ionotropic autoreceptors (GluK1, presynaptic NMDAR), group-II mGlu and riluzole; this hub routes between arms and audits brake stacking against the PV-starvation floor.
- `cross-taper-to-low-affinity-d2-agent` — Replacing the akathisiogenic drug with one that binds D2 loosely and briefly or adds 5-HT2A antagonism, overlapping the two so total occupancy descends gradually rather than stepping abruptly.
- `dopaminergic-polypharmacy-burden-audit` — Audit of summed D2-occupancy contribution across every co-prescribed agent - stacked antipsychotics, LAI tails, oral top-ups, quetiapine-as-hypnotic and D2-blocking antiemetics - because akathisia tracks total postsynaptic occupancy, not the dose of any single named culprit.
- `dose-reduction-of-causative-agent` — Lowering or stopping the drug driving akathisia - the baseline intervention against which every engineered taper schedule and adjunct must be judged, and the most consistently evidence-supported move in the field.
- `endocannabinoid-system-modulation` — Stress and chronic drug exposure deplete tonic endocannabinoid braking of corticostriatal glutamate release and noradrenergic tone; restoring eCB tone systemically - via exercise, omega-3 substrate and stress-buffering - re-arms a restorative retrograde brake.
- `exercise-and-environmental-enrichment` — Deliberate physical training and enriched environments as a multi-system restorative stimulus - raising BDNF and endocannabinoid tone, normalising sleep and HPA output, and providing graded interoceptive recalibration for the subjective component.
- `exercise-induced-myokine-anti-inflammatory-tone` — Repeated aerobic contraction releases muscle-derived myokines (IL-6 pulse, irisin, rising IL-1ra and IL-10) that recalibrate systemic inflammatory tone downward - a restorative, phenotype-wide anti-entrenchment input.
- `faah-inhibition-anandamide-elevation` — Blocking fatty acid amide hydrolase slows anandamide breakdown, amplifying the brain's own on-demand CB1 braking signal on corticostriatal glutamate release without the continuous psychoactivity of direct agonists.
- `fabp-inhibition-endocannabinoid-carrier-tone` — Blocking intracellular FABP5/FABP7 slows anandamide delivery to FAAH, raising endogenous CB1 tone through the carrier step rather than enzyme active-site blockade.
- `grin2b-preferring-antagonism` — Selective negative modulation of NMDA receptors containing the GluN2B subunit, which predominate at corticostriatal and subthalamic synapses, to damp pathological drive with fewer cognitive trade-offs than pan-NMDA blockade.
- `grm2-grm3-presynaptic-activation` — Activating presynaptic Gi/o-coupled mGlu2/3 autoreceptors lowers the probability of vesicular glutamate release throughout corticostriatal and corticolimbic terminals, damping both motor overdrive and glutamatergic rebound.
- `grm4-positive-allosteric-modulation` — Potentiating the presynaptic Gi/o-coupled mGlu4 brake on cortico-subthalamic and subthalamo-pallidal glutamate release lowers basal ganglia output without stimulating mesolimbic dopamine.
- `grm5-negative-allosteric-modulation` — Blocking the allosteric site of striatal mGlu5 dampens corticostriatal glutamate amplification of indirect-pathway drive, lowering basal ganglia output without touching dopaminergic receptors.
- `h3-heteroreceptor-brake-on-corticostriatal-glutamate-terminals` — Agonism at H3 receptors located on glutamatergic corticostriatal axon terminals trims vesicular glutamate release into the dorsal striatum, damping the excitatory gain that multiplies indirect-pathway overdrive.
- `habit-reversal-competing-response-training` — The protocolised habit-reversal package — awareness training, early-warning detection, a sustained competing response incompatible with the urge-driven movement, and contingent reinforcement — applied to akathisia's urge-move-relief contingency.
- `htr2a-gain-amplifier-family-rule` — 5-HT2A signalling multiplies excitatory gain on every channel it sits on - locus coeruleus arousal, tuberomammillary arousal, cortical NMDA currents, interoceptive throughput, corticostriatal terminal release and sleep architecture - so 5-HT2A antagonism relieves the amplified component of akathisia across phenotypes without touching the dopaminergic driver.
- `htr2a-receptor-downregulation-induction` — Rather than occupying 5-HT2A receptors hour by hour, sustained exposure drives their density down, durably shrinking the serotonergic brake on dopamine so the system trends back toward baseline after the exposure ends.
- `iron-deficiency-striatal-dopaminergic-remodelling` — Beyond its TH cofactor role, iron scarcity measurably reduces striatal D2 receptor expression and perturbs DAT and vesicular dopamine handling, narrowing the D2 occupancy corridor so a standard blocking dose removes a larger functional signalling fraction.
- `iron-repletion-ferritin-deficiency` — Targets the ferritin-defined subgroup (roughly below 50-75 ng/mL) where akathisia and restless-legs physiology converge, and handles inflammation-driven functional iron lockaway through the hepcidin-ferroportin axis.
- `kappa-opioid-receptor-antagonism` — Blocking kappa-opioid receptors removes dynorphin-mediated suppression of mesolimbic dopamine and stress-coupled dysphoria, aiming at the intolerable subjective component of akathisia.
- `liquid-compounded-microtapering` — Compounded oral liquids or manufactured micro-dose strips replace tablet-count steps with sub-milligram decrements, making proportional descent physically executable below the smallest marketed strength.
- `m1-m4-agonist-substitution-for-d2-antagonist` — Replacing a D2 antagonist with the xanomeline-trospium M1/M4 agonist profile treats psychosis through cholinergic agonism, removing the D2 blockade that drives akathisia while actively rebuilding the cholinergic counterweight the blocked system lacked.
- `mglu5-fyn-nmda-potentiation-amplifier` — Group I mGlu5 signalling transactivates Fyn/Src-family kinase to phosphorylate GluN2B, potentiating NMDA currents - a metabotropic route by which corticostriatal glutamate gain is amplified in D2-blockaded and withdrawal states.
- `multi-agent-deprescribing-sequencing` — When akathisia arises on a stack (D2 antagonist plus serotonergic agent plus hypnotic plus anticholinergic), the order and spacing of removals determine which counter-adaptations unmask when; deliberate single-stream sequencing avoids overlapping withdrawal syndromes and preserves attribution clarity.
- `multi-arm-affinity-ranked-unmasking-sequence` — Broad-spectrum antagonists shed their receptor arms in affinity-ranked order during dose reduction: low-affinity D2 occupancy falls first while high-affinity muscarinic and H1 arms persist, so each counter-adaptation unmasks on its own schedule and masquerades as sequential new syndromes.
- `occult-iron-loss-source-audit` — Recurring hidden losses - frequent blood donation, distance-running haemolysis and GI microbleeding, NSAID gastropathy, H. pylori - hold ferritin below brain-relevant thresholds despite adequate intake; source control precedes supplementation.
- `peak-trough-locked-symptom-timing-phenotyping` — Mapping restlessness intensity onto the dose-cycle phase separates peak-locked pharmacodynamic overload from trough-locked unmasking from occupancy-independent arousal, routing the intervention to dose-shaping, taper-pacing or non-exposural channels respectively.
- `perimenopausal-oestradiol-withdrawal-akathisia` — Erratic perimenopausal oestradiol swings repeatedly shift striatal D2 transmission setpoints, creating recurring unmasking-like windows that amplify antipsychotic and antidepressant akathisia; cycle stabilisation identifies a high-yield, easily screenable adjunctive target.
- `presynaptic-dopamine-supply-net-direction-audit` — A net-direction ledger summing every co-prescribed lever that raises or lowers presynaptic dopamine supply — synthesis, storage, release, reuptake, catabolism — computed before committing to depletion or augmentation poles.
- `riluzole-presynaptic-glutamate-release-reduction` — Riluzole inactivates voltage-gated sodium channels to cut activity-dependent glutamate release while also inducing GLT-1 clearance, combining a suppressive and a restorative antiglutamate action in one approved, CNS-active molecule.
- `rls-overlap-akathisia-subtype-protocol` — Sequenced package for akathisia carrying restless-legs biology: enrolment by the overlap endophenotype, iron repletion through the hepcidin gate, A11 support, alpha2delta dampening and nocturnal-motor repair as the restorative core, spinal wind-up and bounded mu-agonism as refractory rungs - all behind the VMAT2 depletion guard.
- `sleep-deprivation-striatal-dopamine-threshold-lowering` — Even single nights of shortened or fragmented sleep measurably reduce striatal D2/D3 receptor availability and raise arousal-system gain, supplying the day-to-day variance on which akathisia severity rides.
- `striatal-dopamine-acetylcholine-balance-restoration` — Frames akathisia as a displaced striatal DA:ACh operating point and maps the interventions that move the balance back toward baseline rather than pinning either transmitter pole with a second blockade.
- `sv2a-binding-release-probability-limitation` — Binding the vesicle protein SV2A lowers the probability that glutamatergic terminals release vesicle content, trimming corticostriatal excitatory gain without blocking any postsynaptic receptor, with an antikindling profile suited to preventing rebound.
- `symptom-triggered-closed-loop-neuromodulation` — Delivery-layer principle releasing brief inhibitory stimulation only when wearable or LFP detectors flag urge-onset signatures, concentrating brake force at symptom crests.
- `symptomatic-masking-overlay-ledger` — A programme-level register that tracks every active symptomatic masker - beta-blocker, H1-sedative, dose-escalation occupancy, muscarinic anticholinergic and H1-tolerance rows - as one cumulative masking load, so a stacked programme can schedule deliberate single-system unmasking windows instead of discovering pseudo-relapses and misreading them as worsening.
- `terminal-m4-heteroreceptor-brake-on-corticostriatal-glutamate` — M4 receptors sitting on corticostriatal glutamatergic terminals inhibit evoked glutamate release when striatal acetylcholine rises, forming the glutamatergic face of the cholinergic gain system whose disengagement in the deficit state leaves corticostriatal drive unchecked.
- `voluntary-movement-reafference-loop-closure` — Structured voluntary movement (walking, cycling, competing responses) satisfies the sensorimotor prediction underlying the akathisia urge, converting compulsive pacing into planned, controllable movement with a refractory window afterwards.

_Model recall: citations verified against PubMed, the reasoning is not._

## Phenotype-specific leaders

**acute**
- `acute-akathisia-multichannel-response-sequencing` (+4) — The package assembles precisely the channels with human evidence in acute drug-induced akathisia and sequences them to minimise iatrogenic stacking; held below +5 because the composition itself is untested and the dose-hold step depends on prescriber willingness.
- `adenosine-a2a-receptor-antagonism` (+4) — In acute D2 blockade the indirect-pathway MSN loses dopaminergic inhibition while its A2A-Gs-cAMP drive persists, making A2A the dominant remaining excitatory input to the enkephalin neuron; antagonism attacks the operative cascade one step downstream of the blocked receptor, with preclinical haloperidol-catalepsy attenuation supporting direction. Both duplicate records agreed at +4; the canonical reading is retained.
- `clearance-decline-exposure-creep` (+4) — Re-derived under the corrected reading (exposure-creep phenomenon; the lever is detection and dose re-individualisation to the reduced-clearance state). Acute akathisia is occupancy-related, and silent clearance decline converts a previously tolerated dose into a functional overdose with no prescription change; correcting the dose to the measured clearance state removes the exposure driver directly. This places the record in the corpus's dose-correction family and the value survives first-principles re-derivation at +4; mode is corrected to 'unclear' because the creep is a hazard, not a restoration.
- `cross-taper-to-low-affinity-d2-agent` (+4) — Switching the causative antipsychotic is standard acute management when dose reduction fails or the agent is essential; a loose-binding 5-HT2A-antagonist replacement directly addresses both the motor and subjective components of acute akathisia.
- `cyp2d6-phenoconversion-exposure-amplification` (+4) — Acute akathisia is predominantly an exposure-state disease; detecting and reversing phenoconversion removes a newly installed driver and typically permits prompt dose or agent correction.

**tardive**
- `mitochondrial-complex-i-protection` (+4) — Tardive injury is precisely the chronic-exposure state where complex I inhibition, catecholamine-derived oxidative load and mitochondrial damage accumulate; repairing the electron-leak source addresses a core driver of this phenotype per the repository rubric, tempered only by absent akathisia-specific human data.
- `pgc1a-mitochondrial-biogenesis` (+4) — Capacity rebuilding counters the exact oxidative-repair arithmetic the rubric assigns to tardive injury, and the broad animal neuroprotection literature supports the direction; held below maximum confidence by absent akathisia-specific human data.
- `postsynaptic-d2-supersensitivity-tardive` (+4) — This record is the tardive core driver: the phenotype document defines tardive akathisia by postsynaptic D2 upregulation and supersensitivity meeting normal dopamine. Engaging the substrate directly earns +4; it stops short of +5 because the modern account adds corticostriatal malplasticity, PV-interneuron loss and oxidative injury that receptor-state work alone does not reverse. Reading-choice note: stratification content was reassigned to d2-sensitivity-challenge-stratification. Tardive and withdrawal ratings converged with sibling records d2-supersensitivity-reversal and d2-receptor-supersensitisation; the acute divergence is documented, not hidden.
- `striatal-tan-d2-supersensitivity-ach-deficit-tardive` (+4) — Tardive akathisia is precisely the supersensitivity-dominated pole this pathway describes: the CIN D2 brake is engaged by endogenous dopamine, ACh tone is low, and the anticholinergic-aggravation asymmetry follows mechanically; correcting the deficit addresses a core driver rather than masking it.
- `tardive-three-layer-integrated-protocol` (+4) — All three layers from which the tardive substrate is built are manipulated simultaneously, addressing the coexistence of supersensitive receptors, potentiated synapses and injured interneurons that explains monotherapy plateaus; rated below +5 because the composed package is untested and component sequencing is extrapolated.

**withdrawal**
- `brief-reinstatement-with-controlled-retaper` (+5) — This is the canonical rescue for withdrawal akathisia: the mechanism of harm is the uncontrolled unmasking, and reinstatement followed by a slower retaper is the only intervention that directly reverses that event while preserving the goal of eventual discontinuation.
- `hyperbolic-proportional-dose-tapering` (+5) — Withdrawal akathisia is caused by abrupt occupancy loss meeting adapted receptors; the hyperbolic schedule directly controls the causal variable, namely the rate of occupancy decline, and is the mechanistic core shared by benzodiazepine deprescribing schedules and SSRI hyperbolic taper proposals.
- `allopregnanolone-gaba-a-pam` (+4) — This is the core indication: GABAergic withdrawal (benzodiazepine, alcohol, postpartum allopregnanolone cliff, SSRI-supported allopregnanolone collapse) features a genuine neurosteroid and GABA-A deficit that endogenous-identical repletion addresses, and the neurosteroid site's independence from the uncoupled benzodiazepine site is the decisive mechanistic advantage.
- `alpha2a-adrenoceptor-agonism` (+4) — Alpha-2 agonists are the mechanistic standard for the noradrenergic surge common to opioid, alcohol and SSRI discontinuation, with adjacent controlled-trial evidence in opioid withdrawal; the same surge generates the restlessness of withdrawal akathisia, making this a directly matched lever.
- `benzodiazepine-withdrawal-lc-disinhibition` (+4) — For benzodiazepine and Z-drug withdrawal this links the two halves of the phenomenon that no dopaminergic framework reaches: the inhibitory deficit and the resulting noradrenergic surge, and it predicts the documented benefit of slow GABAergic taper plus alpha-2 support.

**chronic**
- `chronic-subjective-dominant-integrated-protocol` (+4) — This is the designated target: the rubric calls chronic akathisia the highest-value target, its core mechanism names the sensitised interoceptive-salience network as the sustainer of subjective torment, and the corpus owns every ingredient but the sequencing. Rated +4 rather than +5 because the composition is untested, the honest base rate is 'nothing reliably works', and the rubric demands conservative confidence - the breadth here comes from stacking five restorative levers on the component patients actually cannot tolerate, with no suppressive trade-off installed.
- `nlrp3-inflammasome-inhibition` (+4) — A self-amplifying IL-1B loop is a textbook mechanism for symptoms persisting after drug removal; blocking the amplifier is restorative and matches the phenotype's failure to respond to dopaminergic tactics.
- `sleep-fragmentation-microglial-priming-loop` (+4) — This is the archetypal chronic maintaining-factor record: restorative, mechanistically coherent, aimed squarely at the neuroimmune entrenchment the phenotype description names; capped below five because no human akathisia measurement exists.
- `tlr4-microglial-priming-suppression` (+4) — Persistent neuroinflammation is a named pillar of the chronic phenotype; unpriming microglia is one of the few restorative rather than additive strategies, and predicts benefit precisely where dopaminergic manoeuvres fail.
- `40hz-multisensory-entrainment-gamma-synchrony` (+3) — Chronic phenotype rewards restorative, low-risk, self-administered network interventions; gamma entrainment is exactly that profile — speculative, but the cost-risk profile justifies exploration where nothing reliable exists.

_Model recall: citations verified against PubMed, the reasoning is not._

## Coverage by system

- dopaminergic: 117
- noradrenergic: 83
- glutamatergic: 80
- serotonergic: 74
- pharmacokinetic: 72
- cholinergic: 70
- histaminergic: 69
- neuroinflammatory_glial: 65
- adenosinergic: 58
- gabaergic: 46
- hpa_endocrine: 45
- mitochondrial_metabolic: 41
- trace_metal_iron: 41
- network_circuit: 39
- neurotrophic_plasticity: 36
- circadian_sleep: 35
- ion_channel: 35
- oxidative_redox: 33
- cannabinoid: 32
- gut_microbiome: 24
- opioidergic: 24
- sensorimotor_integration: 20
- neurosteroid: 17
- peptidergic: 16
- interoceptive_salience: 14
- nonpharmacological: 12
- other: 8
- purinergic: 7
- thyroid_metabolic: 5
- vascular_perfusion: 4
- epigenetic: 2
- trace_amine: 1
