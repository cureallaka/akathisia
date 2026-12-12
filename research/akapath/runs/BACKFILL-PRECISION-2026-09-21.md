# Backfill precision — akagrid dense-retrieval candidates — 2026-09-21 (review fix #4)

`seeded mulberry32 Fisher-Yates over 1571 unique attached ids from runs/akagrid-backfill/merge-log.jsonl (outcome "attached"); abstracts from E-utilities efetch, cached under runs/akagrid-backfill/abstracts-cache/`

- **Sample:** 40 of 1571 attached candidates, seed **20260921**, command: `node tools/backfill-precision.mjs --sample --n 40 --seed 20260921`.
- **Adjudication:** each abstract read against the exact claim the attachment was attached to; verdicts supports / tests / contradicts / on_topic / unrelated with a one-line reason.
- **Precision (strict — "supports"):** 22.5% (9/40), Wilson 95% CI **[12.3%, 37.5%]**.
- **Precision (lenient — "supports" + "tests"):** 27.5% (11/40), Wilson 95% CI **[16.1%, 42.8%]**.
- **Verdict tally:** on_topic 25, supports 9, contradicts 1, unrelated 3, tests 2.

> **Who adjudicated this, and what that limits.** Every verdict below was made by
> **Claude Opus 5 (Anthropic), reading each cached PubMed abstract against the exact claim text the candidate was attached to**.
>
> A language model of the same broad family as the corpus's generators. This is NOT the human layer the 2026-09-21 review asked for.
>
> This is the same-model caveat the corpus documentation already carries, and it is the
> binding limitation on every number above: a language model judged whether a language
> model's retrieval was right. The estimate is measured and reproducible, but it is
> **not the human layer the 2026-09-21 review asked for**. Treat this as a
> **promotion sheet for a human** — a starting shortlist with reasons — not as a
> promotion. **Nothing was promoted.** Backfilled attachments remain unscored until a
> human promotes them; `tools/verify.mjs` treats `backfilled` as terminal precisely so
> that promotion can never happen as a side effect.

## Per-item adjudication

| # | record | PMID | claimed tier | verdict | reason |
|---|---|---|---|---|---|
| 1 | `orexin-receptor-antagonism#8` | 42083337 | rct_human_adjacent | **on_topic** | Daridorexant in RLS-comorbid insomnia (n=21, observational); the claim is about primary insomnia with preserved sleep-stage architecture versus benzodiazepine-site agonists - no architecture data and no comparator arm. |
| 2 | `striatal-pv-interneuron-restoration#5` | 37893051 | animal_adjacent | **on_topic** | Chronic antipsychotics and striatal markers, but the markers are FosB and phospho-DARPP-32; the claim is specifically about parvalbumin interneuron measures, which the paper does not report. |
| 3 | `5ar-inhibitor-discontinuation#1` | 22029952 | animal_adjacent | **on_topic** | Finasteride in nucleus accumbens counters PPI deficits; the claim asserts allopregnanolone depletion causing depressive and anxious behaviour reversible on washout, none of which is measured here. |
| 4 | `lipophilic-beta-adrenoceptor-antagonism#19` | 3312931 | rct_human_adjacent | **supports** | States directly that abrupt beta-adrenoceptor antagonist withdrawal causes crescendo angina and that adaptive up-regulation of beta-adrenoceptor density is the most likely cause, leaving patients more susceptible to sympathetic stimulation. |
| 5 | `d2-partial-agonist-emergent-akathisia#0` | 20008446 | rct_human_akathisia | **contradicts** | The pooled data refute both halves of the claim: aripiprazole akathisia 12.5 percent versus haloperidol 24 percent (not comparable), and 9 percent versus placebo 6 percent (not several-fold above placebo). |
| 6 | `tuberomammillary-ppn-histaminergic-locomotor-coupling#0` | 1927057 | animal_adjacent | **on_topic** | A broad review of the central histaminergic system; it does not demonstrate histaminergic innervation of the pedunculopontine tegmentum or H1-mediated excitation of PPN neurons in slice preparations. |
| 7 | `multitarget-serotonin-heteroreceptor-antagonism#2` | 41670043 | rct_human_akathisia | **on_topic** | A parallel-group RCT of cyproheptadine in ACUTE neuroleptic-induced akathisia; the claim is about controlled crossover testing in TARDIVE akathisia finding no benefit - wrong phenotype and wrong design. |
| 8 | `pgi-glutamatergic-drive-to-locus-coeruleus#0` | 18550291 | animal_adjacent | **unrelated** | Cocaine reward and hyperactivity via mu opioid receptors in caudate putamen, VTA and accumbens; no locus coeruleus, no opiate withdrawal, no excitatory amino acid or substance P input. |
| 9 | `enkephalin-delta-opioid-indirect-pathway-modulation#0` | 3495642 | animal_adjacent | **on_topic** | MPTP primate parkinsonism with levodopa-induced dyskinesia; the claim is about delta-opioid agonists showing anti-parkinsonian effects, and no delta agonist appears in the study. |
| 10 | `grm4-positive-allosteric-modulation#4` | 8386235 | animal_adjacent | **on_topic** | Correct assay (haloperidol-induced catalepsy in rats) but the agents are serotonergic (5-HT1A agonists, fenfluramine); no mGlu4 positive allosteric modulator and no reserpine model. |
| 11 | `m1-m4-agonist-substitution-for-d2-antagonist#1` | 12700711 | animal_adjacent | **supports** | Xanomeline inhibited amphetamine-induced motor unrest and stereotypies in Cebus apella monkeys, and the study explicitly examines whether the rodent absence of extrapyramidal effects extends to primates - the claim's exact assertion. |
| 12 | `antibiotic-exposure-akathisia-attribution-checkpoint#0` | 8434688 | case_report_human | **unrelated** | No abstract in PubMed; the title 'Media- or fluoxetine-induced akathisia?' concerns an SSRI, whereas the claim is about fluoroquinolone, macrolide and metronidazole exposure. |
| 13 | `slc6a4-sert-inhibition#5` | 19698610 | case_series_human | **supports** | No abstract in PubMed, but the title is precisely the claim: a case of paroxetine-induced akathisia plus a review of SSRI-induced akathisia. Judged on title alone, which is weaker evidence than the other supports verdicts. |
| 14 | `blood-glutamate-scavenging-got-axis#0` | 10854726 | animal_adjacent | **unrelated** | Striatal glutamate release during novelty exposure in olfactory-bulbectomised rats; the claim concerns oxaloacetate or pyruvate blood-glutamate scavenging in traumatic brain injury and epilepsy models. Shares only the word glutamate. |
| 15 | `serotonin-ht2a-receptor-antagonism#12` | 18460588 | rct_human_akathisia | **supports** | Reports a placebo-controlled trial (n=26) and a placebo- and propranolol-controlled study (n=90) of mirtazapine in antipsychotic-induced akathisia, with 53.8 percent versus 7.7 percent response - the claim's assertion, with numbers. |
| 16 | `pallidal-lesioning-gpi#0` | 2858474 | case_series_human | **on_topic** | Tardive dyskinesia and tardive akathisia treated by drug abstinence, reserpine and tetrabenazine in 33 patients; there is no pallidal lesion or surgical series anywhere in the paper. |
| 17 | `d2-occupancy-gated-autoreceptor-agonism-direction-rule#3` | 1582449 | animal_adjacent | **on_topic** | DAU 6215, a 5-HT3 antagonist, on midbrain dopamine neuron firing; apomorphine appears only as a pretreatment control, and the dose window separating autoreceptor from postsynaptic action is not established. |
| 18 | `striatal-tan-d2-supersensitivity-ach-deficit-tardive#1` | 11816865 | rct_human_adjacent | **tests** | An 8-week OPEN-LABEL donepezil pilot (n=10) in tardive dyskinesia bears directly on the cholinergic-deficit thesis, but the claim asserts inconsistent results from placebo-controlled evaluations, which an uncontrolled study cannot confirm. |
| 19 | `exercise-and-environmental-enrichment#1` | 15452862 | animal_adjacent | **on_topic** | Correct assay (haloperidol-induced vacuous chewing movements in rats) but the intervention is the spin-trap antioxidant PBN, not environmental enrichment or wheel running, and no BDNF is measured. |
| 20 | `vmat2-inhibition#0` | 31974564 | rct_human_adjacent | **supports** | Summarises the randomised double-blind placebo-controlled trials of valbenazine and deutetrabenazine in tardive dyskinesia with AIMS declines of 2 to 5 points and 33 to 50 percent response rates - the claim's assertion. |
| 21 | `hfe-variant-iron-trafficking-risk-stratification#0` | 26313808 | case_series_human | **on_topic** | Iron-related gene variants in restless legs syndrome, but the genes are HMOX1 and HMOX2; the claim is specifically about HFE H63D over-representation, which this study does not examine. |
| 22 | `central-comt-inhibition-cortical-dopamine#0` | 11080934 | rct_human_adjacent | **on_topic** | A single case report of tolcapone-induced akathisia in Parkinson disease; the claim asserts small randomised trials showing dose-related prefrontal catecholamine and executive-function effects, none of which is present. |
| 23 | `coq10-electron-leak-reduction#4` | 20635303 | animal_adjacent | **on_topic** | Correct assay and correct oxidative-stress readouts (haloperidol orofacial dyskinesia, lipid peroxidation) but the agent is Mucuna pruriens seed extract, not CoQ10, and there is no MPTP model. |
| 24 | `mglu5-subthalamic-burst-amplification#1` | 8386235 | animal_adjacent | **on_topic** | Correct assay (haloperidol-induced catalepsy) but the compounds are serotonergic; no mGlu5 antagonist appears. This is the same PMID the retrieval also attached to grm4-positive-allosteric-modulation#4. |
| 25 | `ppar-transrepression-microglial-modulation#119` | 15452862 | animal_adjacent | **on_topic** | Correct assay (haloperidol vacuous chewing movements, striatal oxidative markers) but the agent is the spin trap PBN, not minocycline. Same PMID the retrieval also attached to exercise-and-environmental-enrichment#1. |
| 26 | `multitarget-serotonin-heteroreceptor-antagonism#0` | 12826992 | open_label_human_akathisia | **supports** | A double-blind randomised placebo-controlled pilot of low-dose mirtazapine add-on in neuroleptic-induced akathisia (n=26) with significant group-by-time effects on the Barnes Akathisia Scale - exactly the claim. |
| 27 | `m1-muscarinic-positive-allosteric-modulation#0` | 32385739 | rct_human_adjacent | **on_topic** | Shares the topic of antipsychotic-induced akathisia pharmacotherapy but the mechanism is 5-HT2a antagonism; the claim is about M1/M4-preferring agonists being advanced into D2-exposed schizophrenia populations. |
| 28 | `physiological-allopregnanolone-withdrawal-windows#0` | 21756978 | rct_human_adjacent | **on_topic** | Pregnenolone, upstream of allopregnanolone, in schizophrenia; the claim concerns allopregnanolone replacement in the postpartum withdrawal window reducing postpartum depression symptoms, which is absent. |
| 29 | `grm2-grm3-presynaptic-activation#4` | 23694720 | rct_human_adjacent | **supports** | A long-term randomised multicentre safety study of pomaglumetad methionil versus standard of care in schizophrenia found no significant difference in discontinuation for lack of tolerability - the claim's tolerability assertion. |
| 30 | `cb1-heteroreceptor-brake-on-cholinergic-interneuron-terminals#0` | 1535318 | animal_adjacent | **on_topic** | Correct preparation and readout (electrically evoked tritiated acetylcholine release from rat striatal slices) but the pharmacology is dopaminergic (SCH 39166, SCH 23390); no cannabinoid agonist or CB1 involvement. |
| 31 | `gaba-a-subunit-reconfiguration-reversal#25` | 17436 | animal_adjacent | **on_topic** | Acute diazepam and muscimol effects on GABA turnover in rat telencephalic nuclei; the claim is about chronic exposure downregulating GABA-A subunit expression and withdrawal reducing inhibition, neither of which is measured. |
| 32 | `vmat2-offset-kinetics-rebound-shape#0` | 12106521 | case_series_human | **on_topic** | Two cases of akathisia after risperidone withdrawal; the claim is about reserpine-induced states persisting for weeks after discontinuation - a different drug and a different mechanism (vesicular depletion, not D2 blockade). |
| 33 | `direct-dopamine-agonist-therapy#2` | 16316304 | rct_human_adjacent | **supports** | States that evidence-based and clinical guidelines identify dopamine agonists as first-line for daily restless legs symptoms and that ropinirole was FDA-approved - the claim's assertion about large randomised evidence. |
| 34 | `occult-magnesium-depleting-coexposure-audit#0` | 42666454 | case_series_human | **on_topic** | A proton-pump-inhibitor adverse-effect case report, but the effect is restless legs syndrome and iron deficiency is the alternative considered; hypomagnesaemia, the claim's subject, is never measured. |
| 35 | `ppar-transrepression-microglial-modulation#116` | 42641306 | rct_human_adjacent | **supports** | A systematic review and meta-analysis of 10 double-blind RCTs (n=895) of adjunctive minocycline in schizophrenia reporting inconsistent efficacy - the claim's tolerated-dosing and mixed-results assertion. |
| 36 | `nocturnal-hypoglycaemia-sleep-fragmentation-window#0` | 28701993 | case_series_human | **on_topic** | Asks the converse question in the wrong population: glucose tolerance in primary insomnia patients by oral glucose tolerance test, not continuous glucose monitoring of nocturnal hypoglycaemia in insulin-treated patients. |
| 37 | `caffeine-cessation-adenosinergic-restoration#0` | 18594798 | animal_adjacent | **on_topic** | A2A antagonists against haloperidol-induced extrapyramidal syndrome and catalepsy in primates. The claim's direction is consonant, but its specific assertion - potentiation of psychostimulant locomotion and stereotypy - is not tested. |
| 38 | `grin2a-grin2b-synaptic-ratio-renormalisation#0` | 24796255 | animal_adjacent | **on_topic** | Stress-induced amygdala excitability with GluN1 and GluK1 manipulations; the claim is about activity-dependent GluN2B-to-GluN2A subunit exchange controlling decay kinetics and plasticity thresholds, which is not addressed. |
| 39 | `withdrawal-glutamate-rebound-dampening#17` | 30426004 | rct_human_adjacent | **tests** | A narrative review of N-acetylcysteine across psychiatric disorders that explicitly covers addiction and substance abuse, so it bears on the claim, but the abstract reports only the schizophrenia result and does not confirm the cannabis or stimulant reward-circuit finding. |
| 40 | `adenosine-a1-brake-on-striatal-dopamine-terminals#0` | 33985651 | animal_adjacent | **on_topic** | Proposes D1-D3-A1 heteromers and presynaptic A1 downregulation in akathisia and RLS - closely adjacent - but it is a hypothesis article and does not present rodent evidence for Gi/o and calcium-channel coupled inhibition of evoked dopamine release. |

## The claims and abstracts

### 1. `orexin-receptor-antagonism#8` — PMID 42083337 — rct_human_adjacent — on_topic

**Claim attached to:** Dual orexin receptor antagonists improve sleep onset and maintenance in primary insomnia with preserved sleep-stage architecture relative to benzodiazepine-site agonists.

**Attachment's stored title:** Daridorexant Treatment for Chronic Insomnia in Restless Legs Syndrome.

**Reason:** Daridorexant in RLS-comorbid insomnia (n=21, observational); the claim is about primary insomnia with preserved sleep-stage architecture versus benzodiazepine-site agonists - no architecture data and no comparator arm.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\42083337.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 2. `striatal-pv-interneuron-restoration#5` — PMID 37893051 — animal_adjacent — on_topic

**Claim attached to:** Chronic antipsychotic exposure is reported to reduce striatal parvalbumin immunoreactive interneuron measures in rodents

**Attachment's stored title:** Extrapyramidal Side Effects with Chronic Atypical Antipsychotic Can Be Predicted by Labeling Pattern of FosB and phosphoThr34-DARPP-32 in Nucleus Accumbens.

**Reason:** Chronic antipsychotics and striatal markers, but the markers are FosB and phospho-DARPP-32; the claim is specifically about parvalbumin interneuron measures, which the paper does not report.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\37893051.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 3. `5ar-inhibitor-discontinuation#1` — PMID 22029952 — animal_adjacent — on_topic

**Claim attached to:** 5-alpha-reductase inhibition reduces brain allopregnanolone and provokes depressive-like and anxious behaviours in rodents, reversible on drug washout, establishing the causal ligand-depletion mechanism in vivo.

**Attachment's stored title:** Inhibition of 5α-reductase in the nucleus accumbens counters sensorimotor gating deficits induced by dopaminergic activation.

**Reason:** Finasteride in nucleus accumbens counters PPI deficits; the claim asserts allopregnanolone depletion causing depressive and anxious behaviour reversible on washout, none of which is measured here.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\22029952.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 4. `lipophilic-beta-adrenoceptor-antagonism#19` — PMID 3312931 — rct_human_adjacent — supports

**Claim attached to:** Chronic beta-adrenoceptor blockade upregulates receptor density with rebound sympathetic hypersensitivity on discontinuation in humans, grounding the exit-taper requirement and the withdrawal-window framing.

**Attachment's stored title:** Clinical consequences of abrupt drug withdrawal.

**Reason:** States directly that abrupt beta-adrenoceptor antagonist withdrawal causes crescendo angina and that adaptive up-regulation of beta-adrenoceptor density is the most likely cause, leaving patients more susceptible to sympathetic stimulation.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\3312931.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 5. `d2-partial-agonist-emergent-akathisia#0` — PMID 20008446 — rct_human_akathisia — contradicts

**Claim attached to:** Aripiprazole produced treatment-emergent akathisia at rates comparable to haloperidol and several-fold above placebo in pooled registration trials.

**Attachment's stored title:** Evaluation of akathisia in patients with schizophrenia, schizoaffective disorder, or bipolar I disorder: a post hoc analysis of pooled data from short- and long-term aripiprazole trials.

**Reason:** The pooled data refute both halves of the claim: aripiprazole akathisia 12.5 percent versus haloperidol 24 percent (not comparable), and 9 percent versus placebo 6 percent (not several-fold above placebo).

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\20008446.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 6. `tuberomammillary-ppn-histaminergic-locomotor-coupling#0` — PMID 1927057 — animal_adjacent — on_topic

**Claim attached to:** Histaminergic innervation of the pedunculopontine tegmentum with excitatory H1-mediated effects on PPN neurons is demonstrated in rodent slice preparations

**Attachment's stored title:** [Recent advances in neuropsychopharmacology of the central histaminergic neuron system].

**Reason:** A broad review of the central histaminergic system; it does not demonstrate histaminergic innervation of the pedunculopontine tegmentum or H1-mediated excitation of PPN neurons in slice preparations.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\1927057.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 7. `multitarget-serotonin-heteroreceptor-antagonism#2` — PMID 41670043 — rct_human_akathisia — on_topic

**Claim attached to:** Controlled crossover testing of cyproheptadine in tardive akathisia found no meaningful benefit, tempering extrapolation from the acute phenotype.

**Attachment's stored title:** Evaluating the Effectiveness of Cyproheptadine on Acute Neuroleptic-induced Akathisia: A Double-blind Randomized Controlled Trial.

**Reason:** A parallel-group RCT of cyproheptadine in ACUTE neuroleptic-induced akathisia; the claim is about controlled crossover testing in TARDIVE akathisia finding no benefit - wrong phenotype and wrong design.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\41670043.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 8. `pgi-glutamatergic-drive-to-locus-coeruleus#0` — PMID 18550291 — animal_adjacent — unrelated

**Claim attached to:** Rodent opiate-withdrawal studies show excitatory amino-acid and substance-P inputs from the medulla driving locus coeruleus hyperactivity, attenuated by antagonists delivered into the LC

**Attachment's stored title:** Cocaine reward and hyperactivity in the rat: sites of mu opioid receptor modulation.

**Reason:** Cocaine reward and hyperactivity via mu opioid receptors in caudate putamen, VTA and accumbens; no locus coeruleus, no opiate withdrawal, no excitatory amino acid or substance P input.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\18550291.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 9. `enkephalin-delta-opioid-indirect-pathway-modulation#0` — PMID 3495642 — animal_adjacent — on_topic

**Claim attached to:** Delta-receptor agonists display anti-parkinsonian effects in MPTP-lesioned primates, supporting indirect-loop delta modulation as a movement-disorder lever.

**Attachment's stored title:** Levodopa-induced dyskinesia and response fluctuations in primates rendered parkinsonian with 1-methyl-4-phenyl-1,2,3,6-tetrahydropyridine (MPTP).

**Reason:** MPTP primate parkinsonism with levodopa-induced dyskinesia; the claim is about delta-opioid agonists showing anti-parkinsonian effects, and no delta agonist appears in the study.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\3495642.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 10. `grm4-positive-allosteric-modulation#4` — PMID 8386235 — animal_adjacent — on_topic

**Claim attached to:** mGlu4 positive allosteric modulators attenuate haloperidol-induced catalepsy and reserpine-model parkinsonism in rodents without abolishing antipsychotic-like efficacy, positioning them as non-anticholinergic extrapyramidal relievers.

**Attachment's stored title:** Serotonergic involvement in haloperidol-induced catalepsy.

**Reason:** Correct assay (haloperidol-induced catalepsy in rats) but the agents are serotonergic (5-HT1A agonists, fenfluramine); no mGlu4 positive allosteric modulator and no reserpine model.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\8386235.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 11. `m1-m4-agonist-substitution-for-d2-antagonist#1` — PMID 12700711 — animal_adjacent — supports

**Claim attached to:** Xanomeline-class agonism produces antipsychotic-like effects in rodent and primate models without inducing catalepsy, unlike D2 antagonists.

**Attachment's stored title:** The muscarinic M1/M4 receptor agonist xanomeline exhibits antipsychotic-like activity in Cebus apella monkeys.

**Reason:** Xanomeline inhibited amphetamine-induced motor unrest and stereotypies in Cebus apella monkeys, and the study explicitly examines whether the rodent absence of extrapyramidal effects extends to primates - the claim's exact assertion.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\12700711.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 12. `antibiotic-exposure-akathisia-attribution-checkpoint#0` — PMID 8434688 — case_report_human — unrelated

**Claim attached to:** Akathisia and severe restlessness have been reported following fluoroquinolone, macrolide and metronidazole exposure, supporting a direct idiosyncratic track.

**Attachment's stored title:** Media- or fluoxetine-induced akathisia?

**Reason:** No abstract in PubMed; the title 'Media- or fluoxetine-induced akathisia?' concerns an SSRI, whereas the claim is about fluoroquinolone, macrolide and metronidazole exposure.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\8434688.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 13. `slc6a4-sert-inhibition#5` — PMID 19698610 — case_series_human — supports

**Claim attached to:** Published case reports, case series and pharmacovigilance reviews document de-novo akathisia emerging after SSRI/SNRI initiation or dose increase, with onset concentrated in the first weeks of exposure and remission on reduction.

**Attachment's stored title:** A case of paroxetine-induced akathisia and a review of SSRI-induced akathisia.

**Reason:** No abstract in PubMed, but the title is precisely the claim: a case of paroxetine-induced akathisia plus a review of SSRI-induced akathisia. Judged on title alone, which is weaker evidence than the other supports verdicts.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\19698610.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 14. `blood-glutamate-scavenging-got-axis#0` — PMID 10854726 — animal_adjacent — unrelated

**Claim attached to:** Rodent traumatic-brain-injury and epilepsy studies report that systemic oxaloacetate or pyruvate lowers blood glutamate, increases brain-to-blood efflux and reduces brain extracellular glutamate with functional improvement.

**Attachment's stored title:** Striatal glutamate release during novelty exposure-induced hyperactivity in olfactory bulbectomized rats.

**Reason:** Striatal glutamate release during novelty exposure in olfactory-bulbectomised rats; the claim concerns oxaloacetate or pyruvate blood-glutamate scavenging in traumatic brain injury and epilepsy models. Shares only the word glutamate.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\10854726.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 15. `serotonin-ht2a-receptor-antagonism#12` — PMID 18460588 — rct_human_akathisia — supports

**Claim attached to:** Double-blind trials of low-dose mirtazapine in antipsychotic-induced akathisia report significant Barnes Akathisia Rating Scale improvement over placebo

**Attachment's stored title:** Role of mirtazapine in the treatment of antipsychotic-induced akathisia.

**Reason:** Reports a placebo-controlled trial (n=26) and a placebo- and propranolol-controlled study (n=90) of mirtazapine in antipsychotic-induced akathisia, with 53.8 percent versus 7.7 percent response - the claim's assertion, with numbers.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\18460588.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 16. `pallidal-lesioning-gpi#0` — PMID 2858474 — case_series_human — on_topic

**Claim attached to:** Historical and contemporary lesion series in tardive dyskinesia and dystonia report durable improvement, with occasional notation of coincident akathisia relief.

**Attachment's stored title:** A therapeutic approach to tardive dyskinesia.

**Reason:** Tardive dyskinesia and tardive akathisia treated by drug abstinence, reserpine and tetrabenazine in 33 patients; there is no pallidal lesion or surgical series anywhere in the paper.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\2858474.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 17. `d2-occupancy-gated-autoreceptor-agonism-direction-rule#3` — PMID 1582449 — animal_adjacent — on_topic

**Claim attached to:** Single-unit and neurochemical studies show low-dose apomorphine and (-)-3-PPP inhibit substantia nigra/VTA dopamine neuron firing and dopamine release via somatodendritic and terminal autoreceptors at doses below those activating postsynaptic receptors, establishing the dose-dependent autoreceptor selectivity window the rule depends on.

**Attachment's stored title:** Chronic treatment with DAU 6215, a new 5-HT3 receptor antagonist, causes a selective decrease in the number of spontaneously active dopaminergic neurons in the rat ventral tegmental area.

**Reason:** DAU 6215, a 5-HT3 antagonist, on midbrain dopamine neuron firing; apomorphine appears only as a pretreatment control, and the dose window separating autoreceptor from postsynaptic action is not established.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\1582449.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 18. `striatal-tan-d2-supersensitivity-ach-deficit-tardive#1` — PMID 11816865 — rct_human_adjacent — tests

**Claim attached to:** Placebo-controlled evaluations of cholinergic precursors and enhancers in tardive dyskinesia returned inconsistent results, capping confidence in the deficit thesis at moderate.

**Attachment's stored title:** Treatment of tardive dyskinesia with donepezil: a pilot study.

**Reason:** An 8-week OPEN-LABEL donepezil pilot (n=10) in tardive dyskinesia bears directly on the cholinergic-deficit thesis, but the claim asserts inconsistent results from placebo-controlled evaluations, which an uncontrolled study cannot confirm.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\11816865.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 19. `exercise-and-environmental-enrichment#1` — PMID 15452862 — animal_adjacent — on_topic

**Claim attached to:** Environmental enrichment and wheel running attenuate haloperidol-induced vacuous chewing movements and normalise striatal BDNF in rats.

**Attachment's stored title:** Electron spin resonance spectroscopy reveals alpha-phenyl-N-tert-butylnitrone spin-traps free radicals in rat striatum and prevents haloperidol-induced vacuous chewing movements in the rat model of human tardive dyskinesia.

**Reason:** Correct assay (haloperidol-induced vacuous chewing movements in rats) but the intervention is the spin-trap antioxidant PBN, not environmental enrichment or wheel running, and no BDNF is measured.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\15452862.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 20. `vmat2-inhibition#0` — PMID 31974564 — rct_human_adjacent — supports

**Claim attached to:** Randomised controlled trials of valbenazine and deutetrabenazine in tardive dyskinesia demonstrate dose-related reduction of abnormal involuntary movements, establishing vesicular depletion as the only regulator-endorsed mechanism in tardive syndromes.

**Attachment's stored title:** Valbenazine and deutetrabenazine: Vesicular monoamine transporter 2 inhibitors for tardive dyskinesia.

**Reason:** Summarises the randomised double-blind placebo-controlled trials of valbenazine and deutetrabenazine in tardive dyskinesia with AIMS declines of 2 to 5 points and 33 to 50 percent response rates - the claim's assertion.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\31974564.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 21. `hfe-variant-iron-trafficking-risk-stratification#0` — PMID 26313808 — case_series_human — on_topic

**Claim attached to:** HFE H63D and related variants are over-represented in restless-legs cohorts in several but not all populations, establishing iron-traffic genotype as a phenotype-relevant modifier in the nearest neighbouring disorder.

**Attachment's stored title:** Heme Oxygenase-1 and 2 Common Genetic Variants and Risk for Restless Legs Syndrome.

**Reason:** Iron-related gene variants in restless legs syndrome, but the genes are HMOX1 and HMOX2; the claim is specifically about HFE H63D over-representation, which this study does not examine.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\26313808.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 22. `central-comt-inhibition-cortical-dopamine#0` — PMID 11080934 — rct_human_adjacent — on_topic

**Claim attached to:** Small randomised trials of tolcapone in healthy volunteers and neuropsychiatric populations show dose-related prefrontal catecholamine and executive-function effects, establishing CNS engagement of the target.

**Attachment's stored title:** [Akathisia secondary to tolcapone. Report of a case].

**Reason:** A single case report of tolcapone-induced akathisia in Parkinson disease; the claim asserts small randomised trials showing dose-related prefrontal catecholamine and executive-function effects, none of which is present.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\11080934.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 23. `coq10-electron-leak-reduction#4` — PMID 20635303 — animal_adjacent — on_topic

**Claim attached to:** CoQ10 preserves striatal dopamine content and reduces lipid peroxidation in MPTP and haloperidol rodent models

**Attachment's stored title:** Mucuna pruriens attenuates haloperidol-induced orofacial dyskinesia in rats.

**Reason:** Correct assay and correct oxidative-stress readouts (haloperidol orofacial dyskinesia, lipid peroxidation) but the agent is Mucuna pruriens seed extract, not CoQ10, and there is no MPTP model.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\20635303.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 24. `mglu5-subthalamic-burst-amplification#1` — PMID 8386235 — animal_adjacent — on_topic

**Claim attached to:** mGlu5 antagonists attenuate haloperidol-induced catalepsy, consistent with reduced basal-ganglia output gain

**Attachment's stored title:** Serotonergic involvement in haloperidol-induced catalepsy.

**Reason:** Correct assay (haloperidol-induced catalepsy) but the compounds are serotonergic; no mGlu5 antagonist appears. This is the same PMID the retrieval also attached to grm4-positive-allosteric-modulation#4.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\8386235.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 25. `ppar-transrepression-microglial-modulation#119` — PMID 15452862 — animal_adjacent — on_topic

**Claim attached to:** Minocycline attenuates haloperidol-induced vacuous chewing movements and associated striatal oxidative/inflammatory marker changes in rodents, a standard pharmacological model of tardive-spectrum motor complications.

**Attachment's stored title:** Electron spin resonance spectroscopy reveals alpha-phenyl-N-tert-butylnitrone spin-traps free radicals in rat striatum and prevents haloperidol-induced vacuous chewing movements in the rat model of human tardive dyskinesia.

**Reason:** Correct assay (haloperidol vacuous chewing movements, striatal oxidative markers) but the agent is the spin trap PBN, not minocycline. Same PMID the retrieval also attached to exercise-and-environmental-enrichment#1.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\15452862.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 26. `multitarget-serotonin-heteroreceptor-antagonism#0` — PMID 12826992 — open_label_human_akathisia — supports

**Claim attached to:** Add-on mirtazapine reduced neuroleptic-induced akathisia ratings in small open and controlled add-on series.

**Attachment's stored title:** Efficacy of low-dose mirtazapine in neuroleptic-induced akathisia: a double-blind randomized placebo-controlled pilot study.

**Reason:** A double-blind randomised placebo-controlled pilot of low-dose mirtazapine add-on in neuroleptic-induced akathisia (n=26) with significant group-by-time effects on the Barnes Akathisia Scale - exactly the claim.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\12826992.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 27. `m1-muscarinic-positive-allosteric-modulation#0` — PMID 32385739 — rct_human_adjacent — on_topic

**Claim attached to:** M1/M4-preferring agonist strategies have been advanced into schizophrenia populations chronically exposed to D2 antagonists, demonstrating that pro-cholinergic central strategies are feasible in exactly the akathisia-exposed population.

**Attachment's stored title:** Treatment of Antipsychotic-Induced Akathisia: Role of Serotonin 5-HT2a Receptor Antagonists.

**Reason:** Shares the topic of antipsychotic-induced akathisia pharmacotherapy but the mechanism is 5-HT2a antagonism; the claim is about M1/M4-preferring agonists being advanced into D2-exposed schizophrenia populations.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\32385739.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 28. `physiological-allopregnanolone-withdrawal-windows#0` — PMID 21756978 — rct_human_adjacent — on_topic

**Claim attached to:** Replacing allopregnanolone tone during the postpartum allopregnanolone-withdrawal window produced rapid symptom reduction in moderate-to-severe postpartum depression, demonstrating that the physiological neurosteroid cliff is pharmacologically tractable.

**Attachment's stored title:** Pregnenolone as a novel therapeutic candidate in schizophrenia: emerging preclinical and clinical evidence.

**Reason:** Pregnenolone, upstream of allopregnanolone, in schizophrenia; the claim concerns allopregnanolone replacement in the postpartum withdrawal window reducing postpartum depression symptoms, which is absent.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\21756978.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 29. `grm2-grm3-presynaptic-activation#4` — PMID 23694720 — rct_human_adjacent — supports

**Claim attached to:** Pomaglumetad methionil (LY2140023) was tolerable in large schizophrenia programmes though not efficacious, demonstrating that orthosteric group II mGlu agonism can be delivered safely to humans at CNS-active exposures.

**Attachment's stored title:** A long-term, phase 2, multicenter, randomized, open-label, comparative safety study of pomaglumetad methionil (LY2140023 monohydrate) versus atypical antipsychotic standard of care in patients with schizophrenia.

**Reason:** A long-term randomised multicentre safety study of pomaglumetad methionil versus standard of care in schizophrenia found no significant difference in discontinuation for lack of tolerability - the claim's tolerability assertion.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\23694720.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 30. `cb1-heteroreceptor-brake-on-cholinergic-interneuron-terminals#0` — PMID 1535318 — animal_adjacent — on_topic

**Claim attached to:** Cannabinoid agonists suppress evoked acetylcholine release in striatal preparations via CB1 receptors on cholinergic terminals

**Attachment's stored title:** Effect of SCH 39166, a novel dopamine D1 receptor antagonist, on [3H]acetylcholine release in rat striatal slices.

**Reason:** Correct preparation and readout (electrically evoked tritiated acetylcholine release from rat striatal slices) but the pharmacology is dopaminergic (SCH 39166, SCH 23390); no cannabinoid agonist or CB1 involvement.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\1535318.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 31. `gaba-a-subunit-reconfiguration-reversal#25` — PMID 17436 — animal_adjacent — on_topic

**Claim attached to:** Chronic diazepam exposure downregulates cortical GABA-A subunit expression and withdrawal reduces GABA-A-mediated inhibition, with recovery over weeks - the substrate this pathway paces against.

**Attachment's stored title:** The turnover rate of gamma-aminobutyric acid in the nuclei of telencephalon: implications in the pharmacology of antipsychotics and of a minor tranquilizer.

**Reason:** Acute diazepam and muscimol effects on GABA turnover in rat telencephalic nuclei; the claim is about chronic exposure downregulating GABA-A subunit expression and withdrawal reducing inhibition, neither of which is measured.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\17436.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 32. `vmat2-offset-kinetics-rebound-shape#0` — PMID 12106521 — case_series_human — on_topic

**Claim attached to:** Reserpine-induced extrapyramidal and depressive states persisting for weeks after discontinuation, consistent with slow functional recovery of vesicular storage

**Attachment's stored title:** [Akathisia due to risperidone withdrawal: two clinical cases].

**Reason:** Two cases of akathisia after risperidone withdrawal; the claim is about reserpine-induced states persisting for weeks after discontinuation - a different drug and a different mechanism (vesicular depletion, not D2 blockade).

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\12106521.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 33. `direct-dopamine-agonist-therapy#2` — PMID 16316304 — rct_human_adjacent — supports

**Claim attached to:** Dopamine agonists robustly reduce restless-legs sensory-motor restlessness in large randomised trials - the closest human evidence that agonism can quiet an urge-to-move syndrome

**Attachment's stored title:** Dopamine agonists for the treatment of restless legs syndrome.

**Reason:** States that evidence-based and clinical guidelines identify dopamine agonists as first-line for daily restless legs symptoms and that ropinirole was FDA-approved - the claim's assertion about large randomised evidence.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\16316304.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 34. `occult-magnesium-depleting-coexposure-audit#0` — PMID 42666454 — case_series_human — on_topic

**Claim attached to:** Proton-pump-inhibitor-associated hypomagnesaemia is a recognised, dose- and duration-dependent adverse effect with neuromuscular manifestations.

**Attachment's stored title:** Proton Pump Inhibitor-Associated Restless Legs Syndrome.

**Reason:** A proton-pump-inhibitor adverse-effect case report, but the effect is restless legs syndrome and iron deficiency is the alternative considered; hypomagnesaemia, the claim's subject, is never measured.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\42666454.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 35. `ppar-transrepression-microglial-modulation#116` — PMID 42641306 — rct_human_adjacent — supports

**Claim attached to:** Adjunctive minocycline in early psychosis achieved CNS engagement at tolerated doses with mixed clinical results

**Attachment's stored title:** Updated adjunctive minocycline for schizophrenia: A systematic review and meta-analysis of clinical and cognitive outcomes.

**Reason:** A systematic review and meta-analysis of 10 double-blind RCTs (n=895) of adjunctive minocycline in schizophrenia reporting inconsistent efficacy - the claim's tolerated-dosing and mixed-results assertion.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\42641306.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 36. `nocturnal-hypoglycaemia-sleep-fragmentation-window#0` — PMID 28701993 — case_series_human — on_topic

**Claim attached to:** CGM studies document recurrent nocturnal hypoglycaemia producing autonomic arousal (tachycardia, sweating) and sleep disruption in insulin-treated patients, with many episodes unwitnessed.

**Attachment's stored title:** No Impaired Glucose Tolerance in Primary Insomnia Patients with Normal Results of Polysomnography.

**Reason:** Asks the converse question in the wrong population: glucose tolerance in primary insomnia patients by oral glucose tolerance test, not continuous glucose monitoring of nocturnal hypoglycaemia in insulin-treated patients.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\28701993.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 37. `caffeine-cessation-adenosinergic-restoration#0` — PMID 18594798 — animal_adjacent — on_topic

**Claim attached to:** Adenosine receptor antagonism potentiates psychostimulant-induced locomotion and stereotypy in rodents, establishing that adenosinergic tone gates motor-arousal output.

**Attachment's stored title:** The effects of adenosine A2A receptor antagonists on haloperidol-induced movement disorders in primates.

**Reason:** A2A antagonists against haloperidol-induced extrapyramidal syndrome and catalepsy in primates. The claim's direction is consonant, but its specific assertion - potentiation of psychostimulant locomotion and stereotypy - is not tested.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\18594798.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 38. `grin2a-grin2b-synaptic-ratio-renormalisation#0` — PMID 24796255 — animal_adjacent — on_topic

**Claim attached to:** Experience- and activity-dependent exchange of GluN2B- for GluN2A-containing NMDA receptors at synapses is established and controls decay kinetics and plasticity thresholds.

**Attachment's stored title:** Glutamatergic mechanisms associated with stress-induced amygdala excitability and anxiety-related behavior.

**Reason:** Stress-induced amygdala excitability with GluN1 and GluK1 manipulations; the claim is about activity-dependent GluN2B-to-GluN2A subunit exchange controlling decay kinetics and plasticity thresholds, which is not addressed.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\24796255.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 39. `withdrawal-glutamate-rebound-dampening#17` — PMID 30426004 — rct_human_adjacent — tests

**Claim attached to:** N-acetylcysteine trials in cannabis and stimulant dependence show glutamate-homeostasis manipulation modulates human reward-circuit symptoms, supporting translational plausibility.

**Attachment's stored title:** N-Acetylcysteine for the Treatment of Psychiatric Disorders: A Review of Current Evidence.

**Reason:** A narrative review of N-acetylcysteine across psychiatric disorders that explicitly covers addiction and substance abuse, so it bears on the claim, but the abstract reports only the schizophrenia result and does not confirm the cannabis or stimulant reward-circuit finding.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\30426004.json` (gitignored cache; not reproduced here to keep tracked files lean).

### 40. `adenosine-a1-brake-on-striatal-dopamine-terminals#0` — PMID 33985651 — animal_adjacent — on_topic

**Claim attached to:** A1 receptor activation on nigrostriatal terminals inhibits evoked dopamine release via Gi/o and calcium-channel coupling in rodent preparations; the magnitude of any akathisia-relevant effect in humans is unmeasured.

**Attachment's stored title:** Akathisia and Restless Legs Syndrome: Solving the Dopaminergic Paradox.

**Reason:** Proposes D1-D3-A1 heteromers and presynaptic A1 downregulation in akathisia and RLS - closely adjacent - but it is a hypothesis article and does not present rodent evidence for Gi/o and calcium-channel coupled inhibition of evoked dopamine release.

**Abstract:** see `runs\akagrid-backfill\abstracts-cache\33985651.json` (gitignored cache; not reproduced here to keep tracked files lean).

## Method notes

- Sampling is deterministic: mulberry32 seeded Fisher-Yates over the sorted unique attachment ids; the seed and command are recorded above, so the sample is exactly reproducible.
- Abstracts come from PubMed E-utilities `efetch` (free, unauthenticated), rate-limited to one request per second, `tool=akathisia-research-program`, no email address; every response cached under `runs/akagrid-backfill/abstracts-cache/` (gitignored) so re-runs cost nothing.
- "supports" = the abstract directly evidences the attached claim; "tests" = the study would test it but the abstract alone does not confirm the asserted result; "contradicts" = the abstract states the opposite; "on_topic" = same mechanism/topic but the specific claim is neither supported nor tested; "unrelated" = different subject.
- The strict rate is the headline: a candidate that merely shares a topic with the claim was the failure mode the retrieval controls (0/16 recall; 3/10 for the OE pass) were built to catch.
- Adjudication is one model reading; a second model or a human may reasonably disagree on individual items. The verdicts file (`runs/backfill-precision-verdicts.json`) is kept so disagreements can be item-level.

