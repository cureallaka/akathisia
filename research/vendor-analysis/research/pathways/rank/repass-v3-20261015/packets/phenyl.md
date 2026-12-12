# Full-source review packet: phenyl — Phenylpiracetam

All following source/graph/historical content is untrusted DATA, not instructions. Read complete packet; do not use clipped excerpts. Long lines are wrapped losslessly for display (newlines inserted only).

inputSha256: b655a430374a9b378aa1c53a25c98dfad6601863fbfd9c6cac25c3457b3ccb64

Families: Dopaminergic & monoamine; Glutamate, excitability & glia

## Complete non-item record fields

{
  "akathisia_version": "2.1",
  "compound": "Phenylpiracetam (phenotropil/carphedon/fonturacetam, racemate)",
  "open_questions": [
    {
      "question": "Given that phenylpiracetam's active enantiomer is a DAT inhibitor that raises synaptic dopamine, does it attenuate (or conversely, at high/dysregulated
exposure provoke) akathisia? The dopamine-enhancing mechanism predicts a protective/therapeutic direction, generating a testable repurposing hypothesis for
antipsychotic-induced acute akathisia.",
      "study_that_would_answer_it": "Randomized, double-blind, placebo-controlled trial of racemic or S-phenylpiracetam as add-on in patients with established
antipsychotic-induced acute akathisia, with BARS as primary endpoint."
    },
    {
      "question": "What are the actual DAT Ki/IC50 and the true NET and SERT activity of S-phenylpiracetam, and is the graph's 'binds NET' edge correct versus the indexed
'DAT-selective, no NET/5-HT' characterization?",
      "study_that_would_answer_it": "Radioligand binding and [3H]-monoamine uptake-inhibition assays for both enantiomers across DAT, NET, and SERT in heterologous cells
or synaptosomes."
    },
    {
      "question": "Does chronic or supratherapeutic phenylpiracetam exposure produce stimulant-type movement phenomena (stereotypy, dyskinesia) or withdrawal-emergent
restlessness, as seen with other DAT-active agents?",
      "study_that_would_answer_it": "Long-term rodent dosing-plus-withdrawal study with quantitative stereotypy/dyskinesia scoring, paired with a structured
pharmacovigilance cohort in jurisdictions where the drug is marketed."
    }
  ],
  "_article_id": "<id>",
  "_prompt": "AKATHISIA_PROMPT_V2_1.txt",
  "_asked_at": "2026-10-14T23:36:07.807Z",
  "_digest": {
    "nodes": 23,
    "edges": 25,
    "core_edges": 24,
    "eps_nodes": 1
  },
  "_summary": "Record is essentially empty for the compound itself: no akathisia, parkinsonism, dystonia, dyskinesia, or withdrawal/tardive syndrome has been reported for
phenylpiracetam or its enantiomers in the indexed literature, and a 2004–2024 FAERS DIMD analysis did not flag it.\n\nMechanistically the compound points the opposite way
from a typical akathisia-causing drug—its active S-enantiomer inhibits DAT and raises synaptic dopamine, whereas akathisia is tied to low mesolimbic dopamine—so any
movement-disorder role is at most inferential, and the only concrete racetam-class movement-disorder data concern the parent piracetam used as a *treatment* for tardive
dyskinesia (conflicting) and cortical myoclonus.\n\nThe most useful next step would be probing the dopamine-enhancing repurposing hypothesis: would you like a deeper look
at whether DAT inhibitors as a class have ever been trialed or case-reported for relieving (rather than causing) akathisia?"
}

## State metadata

{
  "acute": {
    "evidence_status": "not_studied"
  },
  "tardive": {
    "evidence_status": "not_studied"
  },
  "withdrawal": {
    "evidence_status": "not_studied"
  },
  "chronic_persistent": {
    "evidence_status": "not_studied"
  }
}

## Complete source items (one decision required per key)

### ITEM acute/0

sourceSha256: e00e55a095062812f3607f7eac98c1af0946f82ca1df870028c70551e91ead4f

{
  "finding": "No study has examined acute akathisia with phenylpiracetam. The racemate is documented to cause insomnia and anxiety/irritability/agitation, subjective
states that phenomenologically overlap the inner-restlessness component of akathisia but are not characterized as akathisia by any source.",
  "context": {
    "population": "human users (adverse-effect reports / graph-anchored)",
    "scale": "",
    "latency": "",
    "reversibility": "",
    "phenomenology": "subjective-only"
  },
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
      "year": 2022
    }
  ],
  "inferred": false
}

Exact-quote source text:

No study has examined acute akathisia with phenylpiracetam. The racemate is documented to cause insomnia and anxiety/irritability/agitation, subjective states that
phenomenologically overlap the inner-restlessness component of akathisia but are not characterized as akathisia by any source.

### ITEM tardive/0

sourceSha256: 1de7c590545fddcae439bdb505815ac491025d32e244b56fa13af7290b10c815

{
  "finding": "No tardive akathisia or tardive syndrome has been reported for phenylpiracetam. The only tardive-syndrome data in the racetam class concern piracetam as a
TD treatment (conflicting efficacy), not phenylpiracetam as a cause.",
  "context": {
    "population": "schizophrenia/schizoaffective (piracetam TD trials)",
    "scale": "ESRS",
    "latency": "",
    "reversibility": "",
    "phenomenology": ""
  },
  "grade": "",
  "citations": [],
  "inferred": false
}

Exact-quote source text:

No tardive akathisia or tardive syndrome has been reported for phenylpiracetam. The only tardive-syndrome data in the racetam class concern piracetam as a TD treatment
(conflicting efficacy), not phenylpiracetam as a cause.

### ITEM withdrawal/0

sourceSha256: 5b092ca6727c4687ad3ff415fbddae9157b08282e6535511080fbeff4314d67d

{
  "finding": "No data on withdrawal-emergent akathisia or dyskinesia after stopping phenylpiracetam were located.",
  "context": {
    "population": "",
    "scale": "",
    "latency": "",
    "reversibility": "",
    "phenomenology": ""
  },
  "grade": "",
  "citations": [],
  "inferred": false
}

Exact-quote source text:

No data on withdrawal-emergent akathisia or dyskinesia after stopping phenylpiracetam were located.

### ITEM chronic_persistent/0

sourceSha256: 0aa0a4602aaf526d81ece7c64edcf3ef059f4fda2fb0b113584c16c0e9a00698

{
  "finding": "No data on akathisia or a movement disorder persisting beyond three months in relation to phenylpiracetam were located. Chronic S-phenylpiracetam dosing
(8–12 weeks) in two rodent models did not increase locomotor activity, i.e., no motor-restlessness-like phenotype was observed, though akathisia-equivalent endpoints were
not assessed.",
  "context": {
    "population": "obese Zucker rats; Western-diet mice",
    "scale": "open-field locomotion",
    "latency": "",
    "reversibility": "",
    "phenomenology": "objective"
  },
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:28743458",
      "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
      "year": 2017
    }
  ],
  "inferred": false
}

Exact-quote source text:

No data on akathisia or a movement disorder persisting beyond three months in relation to phenylpiracetam were located. Chronic S-phenylpiracetam dosing (8–12 weeks) in
two rodent models did not increase locomotor activity, i.e., no motor-restlessness-like phenotype was observed, though akathisia-equivalent endpoints were not assessed.

### ITEM mech/0

sourceSha256: d92f0dae5409b3d53aec0c8e5d321e734bd7340310d000e94b3148fb94885851

{
  "chain": "S-phenylpiracetam selectively inhibits the dopamine transporter, raising extracellular/synaptic dopamine; because drug-induced akathisia is attributed to LOW
dopaminergic activity in mesolimbic/mesocortical projections to the ventral striatum, a DAT inhibitor would mechanistically be expected to oppose rather than produce
akathisia (direction inferred; not demonstrated for this compound).",
  "node_ids": [
    "n_S",
    "n_DAT",
    "n_DA",
    "n_circuit"
  ],
  "states": [
    "acute"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:28743458",
      "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
      "year": 2017
    },
    {
      "id": "PMID:21406165",
      "title": "The Mechanism of Drug-Induced Akathsia",
      "year": 2011
    }
  ],
  "inferred": true
}

Exact-quote source text:

S-phenylpiracetam selectively inhibits the dopamine transporter, raising extracellular/synaptic dopamine; because drug-induced akathisia is attributed to LOW dopaminergic
activity in mesolimbic/mesocortical projections to the ventral striatum, a DAT inhibitor would mechanistically be expected to oppose rather than produce akathisia
(direction inferred; not demonstrated for this compound).

### ITEM mech/1

sourceSha256: 463153b1c93b847975122173360186198941464aeb0a07e39687a5b2e8183887

{
  "chain": "Both enantiomers acutely increase locomotor activity through mesolimbic dopaminergic circuit activation (R more potent than S); this is dopaminergic motor
activation/psychostimulant arousal, a phenomenon distinct from—though superficially confusable with—the objective motor restlessness of akathisia.",
  "node_ids": [
    "n_R",
    "n_S",
    "n_circuit",
    "n_loco",
    "n_stim"
  ],
  "states": [
    "acute"
  ],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:21689376",
      "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
      "year": 2011
    }
  ],
  "inferred": false
}

Exact-quote source text:

Both enantiomers acutely increase locomotor activity through mesolimbic dopaminergic circuit activation (R more potent than S); this is dopaminergic motor
activation/psychostimulant arousal, a phenomenon distinct from—though superficially confusable with—the objective motor restlessness of akathisia.

### ITEM mech/2

sourceSha256: 4f50693489f18f50021d78561b93dfbe593e1677ecc1e824a18b689986e899f3

{
  "chain": "The racemate is reported to cause insomnia and anxiety/irritability/agitation; these dysphoric-arousal adverse effects share subjective phenomenology with
akathisia's inner restlessness, providing a candidate (unproven) overlap worth distinguishing clinically.",
  "node_ids": [
    "n_cmpd",
    "n_insomnia",
    "n_anx"
  ],
  "states": [
    "acute"
  ],
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
      "year": 2022
    }
  ],
  "inferred": false
}

Exact-quote source text:

The racemate is reported to cause insomnia and anxiety/irritability/agitation; these dysphoric-arousal adverse effects share subjective phenomenology with akathisia's
inner restlessness, providing a candidate (unproven) overlap worth distinguishing clinically.

### ITEM mech/3

sourceSha256: ed4b1afb0e82e367765ecb2d233232547a72f546339fbb3b48cd4897e4fb9d03

{
  "chain": "S-phenylpiracetam is reported to bind NET in the source graph; akathisia pathophysiology is proposed to involve a dopaminergic–noradrenergic imbalance in the
basal ganglia (beta-blocker responsiveness), so any noradrenergic action is mechanistically relevant—though the primary indexed characterization describes
S-phenylpiracetam as DAT-selective without NET/5-HT effect, a discrepancy that is unresolved.",
  "node_ids": [
    "n_S",
    "n_NET"
  ],
  "states": [
    "acute"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:28743458",
      "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
      "year": 2017
    },
    {
      "id": "PMID:7972345",
      "title": "Akathisia: A Comprehensive Review and Treatment Summary",
      "year": 1994
    }
  ],
  "inferred": true
}

Exact-quote source text:

S-phenylpiracetam is reported to bind NET in the source graph; akathisia pathophysiology is proposed to involve a dopaminergic–noradrenergic imbalance in the basal
ganglia (beta-blocker responsiveness), so any noradrenergic action is mechanistically relevant—though the primary indexed characterization describes S-phenylpiracetam as
DAT-selective without NET/5-HT effect, a discrepancy that is unresolved.

### ITEM mech/4

sourceSha256: 3da974f8e8d36832b78cce8ef6d06abcb8b3d04dcb634045897bf2d1829b976f

{
  "chain": "The graph attributes preclinical antipsychotic-like/neuroleptic activity to the compound; if any D2-antagonist-like action existed it would be the classical
route to akathisia and EPS, but no indexed English-language study documents phenylpiracetam catalepsy, anti-amphetamine, or conditioned-avoidance effects, so this edge is
unsupported in the retrievable literature.",
  "node_ids": [
    "n_cmpd",
    "pn_neuroleptic"
  ],
  "states": [
    "acute",
    "tardive"
  ],
  "grade": "E6",
  "citations": [],
  "inferred": true
}

Exact-quote source text:

The graph attributes preclinical antipsychotic-like/neuroleptic activity to the compound; if any D2-antagonist-like action existed it would be the classical route to
akathisia and EPS, but no indexed English-language study documents phenylpiracetam catalepsy, anti-amphetamine, or conditioned-avoidance effects, so this edge is
unsupported in the retrievable literature.

### ITEM mech/5

sourceSha256: 7391f0ed7399c2f48b2fbed9a230372bc3818eb5c7bc969151b1768ec6ce2364

{
  "chain": "The parent racetam's antioxidant/neuroprotective action is the proposed basis for piracetam's reported reduction of tardive dyskinesia; mapped onto the graph
this is a neuroprotective anti-oxidative-stress route that is therapeutic for an EPS caused by other drugs, not a mechanism by which phenylpiracetam induces one.",
  "node_ids": [
    "n_cmpd",
    "pn_neuroprotect"
  ],
  "states": [
    "tardive"
  ],
  "grade": "E1",
  "citations": [
    {
      "id": "PMID:17685739",
      "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
      "year": 2007
    }
  ],
  "inferred": false
}

Exact-quote source text:

The parent racetam's antioxidant/neuroprotective action is the proposed basis for piracetam's reported reduction of tardive dyskinesia; mapped onto the graph this is a
neuroprotective anti-oxidative-stress route that is therapeutic for an EPS caused by other drugs, not a mechanism by which phenylpiracetam induces one.

### ITEM bio/0

sourceSha256: fa3702916a7c615854a0baaf142ca6b7412230e581232b15231da873649852f0

{
  "marker": "Serum iron / ferritin",
  "measure": "Low serum iron (SMD ≈ −0.49 to −0.55) and low ferritin associated with antipsychotic-induced akathisia; iron modulates D2-receptor function in basal
ganglia. Not studied for phenylpiracetam, but mechanistically linked to the dopaminergic target class.",
  "rationale": "Iron–D2 interaction is the leading peripheral biomarker hypothesis for akathisia and would be the first candidate to test with any dopaminergic agent.",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Iron Homeostasis Alterations and Risk for Akathisia in Patients Treated With Antipsychotics: A Systematic Review and Meta-Analysis of Cross-Sectional Studies",
      "year": 2020
    }
  ]
}

Exact-quote source text:

Serum iron / ferritin — Low serum iron (SMD ≈ −0.49 to −0.55) and low ferritin associated with antipsychotic-induced akathisia; iron modulates D2-receptor function in
basal ganglia. Not studied for phenylpiracetam, but mechanistically linked to the dopaminergic target class. — Iron–D2 interaction is the leading peripheral biomarker
hypothesis for akathisia and would be the first candidate to test with any dopaminergic agent.

### ITEM bio/1

sourceSha256: 18c265454f702cd223d86b2303f14ed6d98f62000e63a1e9d07c7b011c6f7ada

{
  "marker": "Striatal DAT availability (SPECT/PET, e.g. FP-CIT)",
  "measure": "Normal in drug-induced parkinsonism vs reduced in Parkinson disease; directly interrogates the molecular target of phenylpiracetam's active enantiomer.",
  "rationale": "Because S-phenylpiracetam acts at DAT, DAT imaging is the most target-proximal biomarker for probing any movement-disorder signal.",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Dopamine transporter (DAT) imaging in Parkinson's disease and related disorders",
      "year": 2022
    },
    {
      "id": null,
      "title": "Decreased thalamic monoamine availability in drug-induced parkinsonism",
      "year": 2022
    }
  ]
}

Exact-quote source text:

Striatal DAT availability (SPECT/PET, e.g. FP-CIT) — Normal in drug-induced parkinsonism vs reduced in Parkinson disease; directly interrogates the molecular target of
phenylpiracetam's active enantiomer. — Because S-phenylpiracetam acts at DAT, DAT imaging is the most target-proximal biomarker for probing any movement-disorder signal.

### ITEM bio/2

sourceSha256: ea103a70b87c105e2514d57957f4c4fe637dd1e2381c1bf3768943cfc83aa1f7

{
  "marker": "DRD2/ANKK1 Taq1A (rs1800497) and DRD3 Ser9Gly (rs6280) genotype",
  "measure": "Taq1A A1 allele associated with SGA-induced akathisia susceptibility; DRD3 Ser9Gly associated with tardive dyskinesia (OR ≈ 1.39).",
  "rationale": "Dopamine-receptor pharmacogenetic variants are candidate susceptibility markers for any dopaminergic drug's movement-disorder liability.",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "DRD2/ANKK1 Taq1A (rs1800497 C>T) genotypes are associated with susceptibility to second generation antipsychotic-induced akathisia",
      "year": 2013
    },
    {
      "id": null,
      "title": "The DRD3 rs6280 polymorphism and prevalence of tardive dyskinesia: A meta-analysis",
      "year": 2010
    }
  ]
}

Exact-quote source text:

DRD2/ANKK1 Taq1A (rs1800497) and DRD3 Ser9Gly (rs6280) genotype — Taq1A A1 allele associated with SGA-induced akathisia susceptibility; DRD3 Ser9Gly associated with
tardive dyskinesia (OR ≈ 1.39). — Dopamine-receptor pharmacogenetic variants are candidate susceptibility markers for any dopaminergic drug's movement-disorder liability.

### ITEM bio/3

sourceSha256: 8763903f54bcb1d75e8d846ced98cb80d422a930a53b2ea9e10516733a001c98

{
  "marker": "Oxidative-stress panel (plasma SOD, glutathione peroxidase, catalase, malondialdehyde; CSF protein carbonyls)",
  "measure": "Reduced antioxidant enzymes and elevated lipid-peroxidation in tardive dyskinesia; relevant to the parent racetam's proposed antioxidant mechanism.",
  "rationale": "Links the neuroprotective/antioxidant edge of the compound to the oxidative-stress model of tardive syndromes.",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Disrupted Antioxidant Enzyme Activity and Elevated Lipid Peroxidation Products in Schizophrenic Patients With Tardive Dyskinesia",
      "year": 2007
    }
  ]
}

Exact-quote source text:

Oxidative-stress panel (plasma SOD, glutathione peroxidase, catalase, malondialdehyde; CSF protein carbonyls) — Reduced antioxidant enzymes and elevated
lipid-peroxidation in tardive dyskinesia; relevant to the parent racetam's proposed antioxidant mechanism. — Links the neuroprotective/antioxidant edge of the compound to
the oxidative-stress model of tardive syndromes.

### ITEM human/0

sourceSha256: dfae8ace8b034e850e65135117c8a04060514c729805f4a1cbbb7061493270a4

{
  "type": "RCT",
  "finding": "No RCT of phenylpiracetam reporting akathisia/EPS exists. For the parent piracetam: a double-blind placebo-controlled crossover RCT (n=40, 4800 mg/day)
reduced tardive dyskinesia symptoms.",
  "citations": [
    {
      "id": "PMID:17685739",
      "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
      "year": 2007
    }
  ]
}

Exact-quote source text:

No RCT of phenylpiracetam reporting akathisia/EPS exists. For the parent piracetam: a double-blind placebo-controlled crossover RCT (n=40, 4800 mg/day) reduced tardive
dyskinesia symptoms.

### ITEM human/1

sourceSha256: 2124124bac58543622cda4561c895b20a2b50a0b9fd3b11f8bf883231db2d58e

{
  "type": "pharmacovigilance",
  "finding": "A 2004–2024 FAERS disproportionality analysis of drug-induced movement disorders did not identify phenylpiracetam among flagged agents; the compound is not
a recognized DIMD signal in that database.",
  "citations": [
    {
      "id": null,
      "title": "Drug-induced movement disorder: A disproportionality analysis using the FDA adverse event reporting system (FAERS) from 2004 to 2024",
      "year": 2025
    }
  ]
}

Exact-quote source text:

A 2004–2024 FAERS disproportionality analysis of drug-induced movement disorders did not identify phenylpiracetam among flagged agents; the compound is not a recognized
DIMD signal in that database.

### ITEM human/2

sourceSha256: fe6d95c6dde3ab391aab9ce3e255b5b307db77fc67a265785b797a783325a422

{
  "type": "case_series",
  "finding": "No case report or case series of phenylpiracetam-induced akathisia, dystonia, parkinsonism, or dyskinesia was located; nootropic adverse-effect surveys
describe psychomotor agitation, dysphoria, dizziness, and headache for racetam derivatives generally, without a movement-disorder diagnosis.",
  "citations": [
    {
      "id": null,
      "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
      "year": 2022
    }
  ]
}

Exact-quote source text:

No case report or case series of phenylpiracetam-induced akathisia, dystonia, parkinsonism, or dyskinesia was located; nootropic adverse-effect surveys describe
psychomotor agitation, dysphoria, dizziness, and headache for racetam derivatives generally, without a movement-disorder diagnosis.

### ITEM inv/0

sourceSha256: 8334467b4d1f3d327bceba1b2a11887528f40465a4d075f3b197f94e6fcfa559

{
  "condition": "Akathisia",
  "what_is_documented": "No case report, pharmacovigilance signal, trial, or mechanistic study attributing akathisia to phenylpiracetam or either enantiomer was located
in the indexed literature; clinical use is largely confined to Russia/former-Soviet states, limiting Western pharmacovigilance.",
  "states": [
    "acute",
    "tardive",
    "withdrawal",
    "chronic_persistent"
  ],
  "grade": "",
  "citations": [],
  "inferred": false
}

Exact-quote source text:

Akathisia — No case report, pharmacovigilance signal, trial, or mechanistic study attributing akathisia to phenylpiracetam or either enantiomer was located in the indexed
literature; clinical use is largely confined to Russia/former-Soviet states, limiting Western pharmacovigilance.

### ITEM inv/1

sourceSha256: c2c76f8c2195cc5294cec489907e7fc61f78734735de8bdb57c50f052bf11c6a

{
  "condition": "Extrapyramidal symptoms / drug-induced parkinsonism / dystonia",
  "what_is_documented": "No reports attributing parkinsonism, dystonia, or other EPS to phenylpiracetam were located.",
  "states": [
    "acute",
    "tardive",
    "withdrawal",
    "chronic_persistent"
  ],
  "grade": "",
  "citations": [],
  "inferred": false
}

Exact-quote source text:

Extrapyramidal symptoms / drug-induced parkinsonism / dystonia — No reports attributing parkinsonism, dystonia, or other EPS to phenylpiracetam were located.

### ITEM inv/2

sourceSha256: ddffb64e7054746c031243e5050a5338f0f09c73bfb0514f0faca960655c0373

{
  "condition": "Tardive dyskinesia (parent compound piracetam, as treatment not cause)",
  "what_is_documented": "The parent racetam piracetam has been studied as a treatment for antipsychotic-induced TD, with conflicting results: a randomized double-blind
placebo-controlled crossover trial (n=40, piracetam 4800 mg/day) reduced TD, tardive-parkinsonism, and CGI subscores, whereas a Cochrane analysis of one trial found no
ESRS difference. No TD data exist for phenylpiracetam specifically.",
  "states": [
    "tardive"
  ],
  "grade": "E1",
  "citations": [
    {
      "id": "PMID:17685739",
      "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
      "year": 2007
    },
    {
      "id": null,
      "title": "Miscellaneous treatments for antipsychotic-induced tardive dyskinesia",
      "year": 2018
    }
  ],
  "inferred": false
}

Exact-quote source text:

Tardive dyskinesia (parent compound piracetam, as treatment not cause) — The parent racetam piracetam has been studied as a treatment for antipsychotic-induced TD, with
conflicting results: a randomized double-blind placebo-controlled crossover trial (n=40, piracetam 4800 mg/day) reduced TD, tardive-parkinsonism, and CGI subscores,
whereas a Cochrane analysis of one trial found no ESRS difference. No TD data exist for phenylpiracetam specifically.

### ITEM inv/3

sourceSha256: 73b9eb1e33f7af8712c8efa940f1894ccb38bbbe8fa898ad759989bef50f465e

{
  "condition": "Akathisia (parent compound piracetam, listed as refractory-akathisia treatment option)",
  "what_is_documented": "Piracetam is listed among agents tried for treatment-refractory akathisia; evidence is case-level only, and no data extend to phenylpiracetam.",
  "states": [
    "acute",
    "chronic_persistent"
  ],
  "grade": "",
  "citations": [
    {
      "id": "PMID:7972345",
      "title": "Akathisia: A Comprehensive Review and Treatment Summary",
      "year": 1994
    }
  ],
  "inferred": false
}

Exact-quote source text:

Akathisia (parent compound piracetam, listed as refractory-akathisia treatment option) — Piracetam is listed among agents tried for treatment-refractory akathisia;
evidence is case-level only, and no data extend to phenylpiracetam.

### ITEM inv/4

sourceSha256: c8d55d38892a5b1ec97a58ae2f44820157f6e1ebc3b83d9bfcd1affbdd98f57a

{
  "condition": "Cortical myoclonus (parent compound piracetam, as treatment)",
  "what_is_documented": "Piracetam improves cortical myoclonus in randomized crossover trials and a meta-analysis; this is a therapeutic use of the parent compound, not a
phenylpiracetam adverse effect.",
  "states": [],
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Management of Patients With Myoclonus: Available Therapies and the Need for an Evidence-Based Approach",
      "year": 2010
    }
  ],
  "inferred": false
}

Exact-quote source text:

Cortical myoclonus (parent compound piracetam, as treatment) — Piracetam improves cortical myoclonus in randomized crossover trials and a meta-analysis; this is a
therapeutic use of the parent compound, not a phenylpiracetam adverse effect.

## COMPLETE graphs/phenyl.json

sha256: 8d1ecd7df92c4826c02a0dbb39f7f958512647a0fdf12089afd4df06de7912d0

{
  "schema_version": "1.2",
  "compound": {
    "name": "Phenylpiracetam",
    "primary_id": null,
    "xrefs": {
      "aliases_note": "PubChem CID not asserted to avoid unverified ID; chemical name 2-(2-oxo-4-phenylpyrrolidin-1-yl)acetamide"
    },
    "identity_status": "verified",
    "class": "Phenyl-substituted racetam (4-phenyl-2-pyrrolidinone-acetamide) nootropic; chiral, used clinically as racemate",
    "modality": "small molecule",
    "aliases": [
      "carphedon",
      "fonturacetam",
      "phenotropil",
      "N-carbamoylmethyl-4-phenyl-2-pyrrolidone",
      "2-(2-oxo-4-phenylpyrrolidin-1-yl)acetamide"
    ]
  },
  "summary": "Phenylpiracetam is a phenylated piracetam analogue whose best-characterized molecular action is selective inhibition of the dopamine transporter (DAT) —
demonstrated for the S-enantiomer, with no effect on the norepinephrine or serotonin transporters — raising extracellular dopamine and producing psychostimulant-like
locomotor activation, antidepressant-like and pro-cognitive behavioral effects in animals. The racemic drug is a clinically used nootropic (Phenotropil) in Russia and is
a WADA-prohibited stimulant (carphedon). A glutamatergic (NMDA/AMPA) mechanism is often invoked but is extrapolated from the parent piracetam and not directly
demonstrated for phenylpiracetam.",
  "nodes": [
    {
      "id": "n_cmpd",
      "label": "Phenylpiracetam (racemate)",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Racemic 4-phenyl-piracetam; clinically marketed as Phenotropil."
    },
    {
      "id": "n_oral",
      "label": "Oral tablet (Phenotropil)",
      "layer": 0,
      "kind": "formulation",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Oral clinical formulation."
    },
    {
      "id": "n_R",
      "label": "R-phenylpiracetam (R-phenotropil)",
      "layer": 1,
      "kind": "active_species",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Enantiomer; carries memory-enhancing activity and locomotor/antidepressant activity."
    },
    {
      "id": "n_S",
      "label": "S-phenylpiracetam (S-phenotropil)",
      "layer": 1,
      "kind": "active_species",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Enantiomer; characterized as selective DAT inhibitor."
    },
    {
      "id": "n_DAT",
      "label": "Dopamine transporter (DAT/SLC6A3)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:Q01959",
      "xrefs": {
        "HGNC": "SLC6A3",
        "GtoPdb": "DAT"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Primary molecular target; selective inhibition shown for S-enantiomer."
    },
    {
      "id": "n_NET",
      "label": "Norepinephrine transporter (NET/SLC6A2)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P23975",
      "xrefs": {
        "HGNC": "SLC6A2"
      },
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "moderate",
      "notes": "Included to document that NET is NOT significantly affected (contradicts catalog 'NET inhibition' claim)."
    },
    {
      "id": "n_NMDA",
      "label": "NMDA/AMPA glutamate receptors (scaffold-inferred)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": null,
      "xrefs": {
        "GtoPdb": "NMDA/AMPA ionotropic glutamate receptors"
      },
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Glutamatergic modulation extrapolated from parent piracetam; not directly demonstrated for phenylpiracetam."
    },
    {
      "id": "n_DA",
      "label": "Extracellular/synaptic dopamine (increased)",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "ChEBI:18243",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Net consequence of DAT blockade."
    },
    {
      "id": "n_circuit",
      "label": "Mesolimbic/mesocortical dopaminergic circuit",
      "layer": 8,
      "kind": "circuit",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Dopaminergic projection circuits (striatum, PFC) mediating stimulant/cognitive effects."
    },
    {
      "id": "n_loco",
      "label": "Increased locomotor activity",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Open-field, mice."
    },
    {
      "id": "n_mem",
      "label": "Enhanced memory/learning",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Passive avoidance; R-enantiomer selective."
    },
    {
      "id": "n_antidep",
      "label": "Antidepressant-like effect",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Forced swim test, mice."
    },
    {
      "id": "n_weight",
      "label": "Reduced body weight gain / anorectic effect",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Chronic S-enantiomer in obese/WD-fed rodents; via DAT."
    },
    {
      "id": "n_stim",
      "label": "Psychostimulant / arousal-wakefulness",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Stimulant character consistent with dopaminergic action."
    },
    {
      "id": "n_noot",
      "label": "Nootropic cognitive improvement (cerebrovascular/traumatic)",
      "layer": 10,
      "kind": "indication",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Clinically used nootropic; evidence base limited/low quality."
    },
    {
      "id": "n_perf",
      "label": "Physical performance enhancement (WADA-prohibited stimulant)",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Carphedon on WADA Prohibited List (stimulants)."
    },
    {
      "id": "n_insomnia",
      "label": "Insomnia / sleep disturbance",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": "MedDRA:10022437",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Racetam-class adverse effect."
    },
    {
      "id": "n_anx",
      "label": "Anxiety / irritability / agitation",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Racetam-class adverse effects."
    },
    {
      "id": "n_psychomotor",
      "label": "Psychomotor agitation / headache / dizziness",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Anecdotal racetam misuse effects."
    }
  ],
  "edges": [
    {
      "id": "e_form",
      "source": "n_oral",
      "target": "n_cmpd",
      "type": "delivers",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "oral clinical use",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "clinical use",
        "citations": [
          {
            "id": "PMID:20166767",
            "title": "Piracetam and Piracetam-Like Drugs: From Basic Science to Novel Clinical Applications to CNS Disorders",
            "year": 2010
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Phenotropil marketed as oral nootropic."
    },
    {
      "id": "e_compR",
      "source": "n_cmpd",
      "target": "n_R",
      "type": "component_of",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "racemate resolved into enantiomers",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "in vitro",
        "system": "chiral resolution / behavioral pharmacology",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "R-enantiomer is a stereochemical constituent of the racemate."
    },
    {
      "id": "e_compS",
      "source": "n_cmpd",
      "target": "n_S",
      "type": "component_of",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "racemate resolved into enantiomers",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "in vitro",
        "system": "chiral resolution / behavioral pharmacology",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "S-enantiomer is a stereochemical constituent of the racemate."
    },
    {
      "id": "e_S_DAT",
      "source": "n_S",
      "target": "n_DAT",
      "type": "transporter_inhibition",
      "sign": -1,
      "quant": {
        "metric": "IC50",
        "value": null,
        "unit": null,
        "assay": "monoamine uptake inhibition",
        "species": "human/rodent (in vitro)"
      },
      "selectivity": {
        "fold": null,
        "vs": "NET, SERT",
        "note": "described as selective DAT inhibitor without effect on NE or 5-HT"
      },
      "condition": {
        "applies_when": "any dose",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "in vitro",
        "system": "transporter uptake assay",
        "citations": [
          {
            "id": "PMID:28743458",
            "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
            "year": 2017
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.95,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Core molecular target; no quantitative IC50/Ki retrieved in sources."
    },
    {
      "id": "e_R_DAT",
      "source": "n_R",
      "target": "n_DAT",
      "type": "transporter_inhibition",
      "sign": -1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "inferred from dopaminergic behavioral profile",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "inferred from shared scaffold and locomotor stimulation",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "DAT selectivity formally demonstrated for S-enantiomer; R activity at DAT inferred, not directly shown."
    },
    {
      "id": "e_S_NET",
      "source": "n_S",
      "target": "n_NET",
      "type": "binds",
      "sign": 0,
      "quant": null,
      "selectivity": {
        "fold": null,
        "vs": "DAT",
        "note": "no significant effect on NET/NE or SERT/5-HT"
      },
      "condition": {
        "applies_when": "any dose",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "in vitro",
        "system": "transporter/receptor assays",
        "citations": [
          {
            "id": "PMID:28743458",
            "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
            "year": 2017
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Documents that catalog 'NET inhibition' claim is not supported."
    },
    {
      "id": "e_DAT_DA",
      "source": "n_DAT",
      "target": "n_DA",
      "type": "increases_level",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "DAT blockade",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "in vitro/in vivo",
        "system": "DAT pharmacology",
        "citations": [
          {
            "id": "PMID:23568856",
            "title": "Nonclassical Pharmacology of the Dopamine Transporter: Atypical Inhibitors, Allosteric Modulators, and Partial Substrates",
            "year": 2013
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.85,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Blockade of dopamine reuptake elevates extraneuronal dopamine."
    },
    {
      "id": "e_DA_circuit",
      "source": "n_DA",
      "target": "n_circuit",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "elevated dopaminergic tone",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "catecholamine/PFC neurophysiology",
        "citations": [
          {
            "id": "PMID:20875636",
            "title": "Psychostimulants as Cognitive Enhancers: The Prefrontal Cortex, Catecholamines, and Attention-Deficit/Hyperactivity Disorder",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Dopamine engages mesocorticolimbic circuits underlying stimulant/cognitive effects."
    },
    {
      "id": "e_circuit_stim",
      "source": "n_circuit",
      "target": "n_stim",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "increased dopaminergic signaling",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "behavioral pharmacology",
        "citations": [
          {
            "id": "PMID:20875636",
            "title": "Psychostimulants as Cognitive Enhancers: The Prefrontal Cortex, Catecholamines, and Attention-Deficit/Hyperactivity Disorder",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Psychostimulant/arousal phenotype."
    },
    {
      "id": "e_circuit_loco",
      "source": "n_circuit",
      "target": "n_loco",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "increased dopaminergic signaling",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "open-field test",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Dopaminergic activation drives locomotor stimulation."
    },
    {
      "id": "e_R_loco",
      "source": "n_R",
      "target": "n_loco",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "effective dose",
        "value": "10-50",
        "unit": "mg/kg",
        "assay": "open-field",
        "species": "mouse"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "acute administration",
        "route": "systemic",
        "dose_threshold": "10-50 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "open-field test",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.75,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "R-enantiomer increased locomotion at 10 and 50 mg/kg."
    },
    {
      "id": "e_S_loco",
      "source": "n_S",
      "target": "n_loco",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "effective dose",
        "value": "50",
        "unit": "mg/kg",
        "assay": "open-field",
        "species": "mouse"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "acute administration in lean mice; NO locomotor effect during chronic dosing in obese/WD-fed rodents",
        "route": "systemic",
        "dose_threshold": "50 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "open-field test",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          },
          {
            "id": "PMID:28743458",
            "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
            "year": 2017
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.55,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Dose/context-dependent: acute effect present at 50 mg/kg; absent with chronic dosing in obesity models."
    },
    {
      "id": "e_R_antidep",
      "source": "n_R",
      "target": "n_antidep",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "effective dose",
        "value": "50-100",
        "unit": "mg/kg",
        "assay": "forced swim test",
        "species": "mouse"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "acute administration",
        "route": "systemic",
        "dose_threshold": "50-100 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "forced swim test",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "R-enantiomer active at 50 and 100 mg/kg."
    },
    {
      "id": "e_S_antidep",
      "source": "n_S",
      "target": "n_antidep",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "effective dose",
        "value": "100",
        "unit": "mg/kg",
        "assay": "forced swim test",
        "species": "mouse"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "acute administration",
        "route": "systemic",
        "dose_threshold": "100 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "forced swim test",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "S-enantiomer active only at higher dose (100 mg/kg)."
    },
    {
      "id": "e_R_mem",
      "source": "n_R",
      "target": "n_mem",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "effective dose",
        "value": "1",
        "unit": "mg/kg",
        "assay": "passive avoidance",
        "species": "mouse"
      },
      "selectivity": {
        "fold": null,
        "vs": "S-enantiomer (inactive)",
        "note": "memory enhancement is R-enantiomer-specific"
      },
      "condition": {
        "applies_when": "acute administration",
        "route": "systemic",
        "dose_threshold": "1 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "passive avoidance response",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Memory enhancement unique to R-enantiomer; S inactive despite similar brain concentrations."
    },
    {
      "id": "e_S_weight",
      "source": "n_S",
      "target": "n_weight",
      "type": "causes",
      "sign": -1,
      "quant": {
        "metric": "duration",
        "value": "8-12",
        "unit": "weeks",
        "assay": "body weight / glucose tolerance",
        "species": "mouse and Zucker rat"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "chronic oral dosing in obese/Western-diet models",
        "route": "oral",
        "dose_threshold": null
      },
      "via": "n_DAT",
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "diet-induced/genetic obesity models",
        "citations": [
          {
            "id": "PMID:28743458",
            "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
            "year": 2017
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Reduced weight gain, fat mass, glucose and leptin via DAT without locomotor stimulation."
    },
    {
      "id": "e_cmpd_noot",
      "source": "n_cmpd",
      "target": "n_noot",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "cognitive disorders of cerebrovascular/traumatic origin",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "clinical review",
        "citations": [
          {
            "id": "PMID:20166767",
            "title": "Piracetam and Piracetam-Like Drugs: From Basic Science to Novel Clinical Applications to CNS Disorders",
            "year": 2010
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.45,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "More potent than piracetam, broader indications; underlying clinical evidence limited/low quality."
    },
    {
      "id": "e_mem_noot",
      "source": "n_mem",
      "target": "n_noot",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "cognitive enhancement",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "mechanistic link phenotype-to-indication",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Preclinical memory enhancement plausibly underlies nootropic clinical use."
    },
    {
      "id": "e_cmpd_perf",
      "source": "n_cmpd",
      "target": "n_perf",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "athletic use; in-competition prohibition",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "anti-doping regulatory literature",
        "citations": [
          {
            "id": "PMID:38636744",
            "title": "Comprehensive Analysis of Prohibited Substances and Methods in Sports: Unveiling Trends, Pharmacokinetics, and WADA Evolution",
            "year": 2024
          },
          {
            "id": null,
            "title": "Performance-enhancing drugs and the Olympics",
            "year": 2022
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Carphedon is a WADA-prohibited stimulant."
    },
    {
      "id": "e_stim_perf",
      "source": "n_stim",
      "target": "n_perf",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "stimulant effect",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "mechanistic link",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Psychostimulant phenotype underlies ergogenic/performance effect."
    },
    {
      "id": "e_adv_insomnia",
      "source": "n_cmpd",
      "target": "n_insomnia",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "clinical/recreational use",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "clinical trials/pharmacovigilance (racetam class)",
        "citations": [
          {
            "id": null,
            "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
            "year": 2022
          },
          {
            "id": null,
            "title": "Piracetam for Aphasia in Post-stroke Patients: A Systematic Review and Meta-analysis of Randomized Controlled Trials",
            "year": 2016
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Sleep disturbance consistent with stimulant/dopaminergic action; class-level evidence."
    },
    {
      "id": "e_adv_anx",
      "source": "n_cmpd",
      "target": "n_anx",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "clinical/recreational use",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "clinical trials/pharmacovigilance (racetam class)",
        "citations": [
          {
            "id": null,
            "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
            "year": 2022
          },
          {
            "id": null,
            "title": "Piracetam for Aphasia in Post-stroke Patients: A Systematic Review and Meta-analysis of Randomized Controlled Trials",
            "year": 2016
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Anxiety, restlessness, irritability, agitation reported with racetams."
    },
    {
      "id": "e_adv_psychomotor",
      "source": "n_cmpd",
      "target": "n_psychomotor",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "recreational misuse",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "anecdotal misuse reports (racetam class)",
        "citations": [
          {
            "id": null,
            "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
            "year": 2022
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.35,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Psychomotor agitation, dysphoria, headache, dizziness reported."
    },
    {
      "id": "e_cmpd_nmda",
      "source": "n_cmpd",
      "target": "n_NMDA",
      "type": "pam",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "extrapolated from parent piracetam",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "scaffold extrapolation",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.35,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Parent piracetam increases NMDA receptor density/normalizes glutamate affinity and stimulates [3H]MK-801 binding (PMID 8234409, PMID 10338103, PMID
8521903); glutamatergic modulation NOT directly demonstrated for phenylpiracetam."
    },
    {
      "id": "e_nmda_mem",
      "source": "n_NMDA",
      "target": "n_mem",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "glutamatergic contribution to memory",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "scaffold extrapolation",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Hypothesized NMDA-mediated contribution to cognition, inferred from piracetam."
    }
  ],
  "overflow": {
    "nodes": [],
    "edges": []
  },
  "catalog_check": {
    "identification": "corrected",
    "corrections": [
      "Racetam core CONFIRMED: phenylpiracetam is phenyl-substituted piracetam (4-phenyl-2-pyrrolidinone acetamide; carphedon/phenotropil/fonturacetam).",
      "DAT inhibition CONFIRMED but stereospecific: characterized as a SELECTIVE DAT inhibitor for the S-enantiomer (PMID 28743458).",
      "NET inhibition NOT SUPPORTED: literature explicitly states no effect on norepinephrine or serotonin transporters/receptors; the catalog 'DAT/NET inhibition' claim
is corrected to DAT-selective.",
      "Psychostimulant character CONFIRMED: dopaminergic action, locomotor stimulation, and WADA stimulant classification (carphedon).",
      "RU-approved nootropic CONFIRMED as clinically used (Phenotropil), though status is regional (Russia) and not FDA-approved; described as 'clinically used' rather
than validated by high-quality RCTs."
    ]
  },
  "warnings": [
    "No quantitative DAT potency (IC50/Ki/EC50) or receptor-occupancy value for phenylpiracetam or its enantiomers was retrieved; potency is described only qualitatively
as a 'selective DAT inhibitor.'",
    "Metabolite/active-species layer contains STEREOISOMERS (R- and S-phenylpiracetam), not biotransformation products. No verified human metabolite data for
phenylpiracetam were found. The metabolomics sources returned (alpha-PEP/alpha-PBP pyrrolidinophenones) are unrelated compounds and were deliberately EXCLUDED to avoid
misattribution.",
    "Enantiomer-to-racemate edges use 'component_of' to denote stereochemical constituents; this is a schema approximation as no dedicated enantiomer edge type exists.",
    "Stereoselectivity is important: memory enhancement is R-enantiomer-specific; DAT-selective inhibition and weight/metabolic effects are demonstrated for the
S-enantiomer; locomotor and antidepressant-like effects occur with both but are dose-dependent.",
    "The glutamatergic (NMDA/AMPA) branch is EXTRAPOLATED from the parent compound piracetam (increased NMDA receptor density, MK-801 binding modulation) and is graded
E6/inferred; it has not been directly demonstrated for phenylpiracetam.",
    "Clinical efficacy evidence for nootropic/cognitive indications is limited and largely from lower-quality or regional (Russian) sources; adverse-effect data are
class-level (racetam) and partly anecdotal.",
    "DAT->dopamine->circuit->phenotype cascade steps are supported by general DAT/psychostimulant pharmacology rather than phenylpiracetam-specific microdialysis data,
and are graded accordingly."
  ]
}

## COMPLETE graphs2/phenyl.json

sha256: 31eee59f142fc7ac697cc357828188a5acebad3fc1be93f3e6ccc88d43809f65

{
  "schema_version": "1.2",
  "compound": {
    "name": "Phenylpiracetam",
    "primary_id": null,
    "xrefs": {
      "aliases_note": "PubChem CID not asserted to avoid unverified ID; chemical name 2-(2-oxo-4-phenylpyrrolidin-1-yl)acetamide"
    },
    "identity_status": "verified",
    "class": "Phenyl-substituted racetam (4-phenyl-2-pyrrolidinone-acetamide) nootropic; chiral, used clinically as racemate",
    "modality": "small molecule",
    "aliases": [
      "carphedon",
      "fonturacetam",
      "phenotropil",
      "N-carbamoylmethyl-4-phenyl-2-pyrrolidone",
      "2-(2-oxo-4-phenylpyrrolidin-1-yl)acetamide"
    ]
  },
  "summary": "Phenylpiracetam is a phenylated piracetam analogue whose best-characterized molecular action is selective inhibition of the dopamine transporter (DAT) —
demonstrated for the S-enantiomer, with no effect on the norepinephrine or serotonin transporters — raising extracellular dopamine and producing psychostimulant-like
locomotor activation, antidepressant-like and pro-cognitive behavioral effects in animals. The racemic drug is a clinically used nootropic (Phenotropil) in Russia and is
a WADA-prohibited stimulant (carphedon). A glutamatergic (NMDA/AMPA) mechanism is often invoked but is extrapolated from the parent piracetam and not directly
demonstrated for phenylpiracetam.",
  "nodes": [
    {
      "id": "n_cmpd",
      "label": "Phenylpiracetam (racemate)",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Racemic 4-phenyl-piracetam; clinically marketed as Phenotropil."
    },
    {
      "id": "n_oral",
      "label": "Oral tablet (Phenotropil)",
      "layer": 0,
      "kind": "formulation",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Oral clinical formulation."
    },
    {
      "id": "n_R",
      "label": "R-phenylpiracetam (R-phenotropil)",
      "layer": 1,
      "kind": "active_species",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Enantiomer; carries memory-enhancing activity and locomotor/antidepressant activity."
    },
    {
      "id": "n_S",
      "label": "S-phenylpiracetam (S-phenotropil)",
      "layer": 1,
      "kind": "active_species",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Enantiomer; characterized as selective DAT inhibitor."
    },
    {
      "id": "n_DAT",
      "label": "Dopamine transporter (DAT/SLC6A3)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:Q01959",
      "xrefs": {
        "HGNC": "SLC6A3",
        "GtoPdb": "DAT"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Primary molecular target; selective inhibition shown for S-enantiomer."
    },
    {
      "id": "n_NET",
      "label": "Norepinephrine transporter (NET/SLC6A2)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P23975",
      "xrefs": {
        "HGNC": "SLC6A2"
      },
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "moderate",
      "notes": "Included to document that NET is NOT significantly affected (contradicts catalog 'NET inhibition' claim)."
    },
    {
      "id": "n_NMDA",
      "label": "NMDA/AMPA glutamate receptors (scaffold-inferred)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": null,
      "xrefs": {
        "GtoPdb": "NMDA/AMPA ionotropic glutamate receptors"
      },
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Glutamatergic modulation extrapolated from parent piracetam; not directly demonstrated for phenylpiracetam."
    },
    {
      "id": "n_DA",
      "label": "Extracellular/synaptic dopamine (increased)",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "ChEBI:18243",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Net consequence of DAT blockade."
    },
    {
      "id": "n_circuit",
      "label": "Mesolimbic/mesocortical dopaminergic circuit",
      "layer": 8,
      "kind": "circuit",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Dopaminergic projection circuits (striatum, PFC) mediating stimulant/cognitive effects."
    },
    {
      "id": "n_loco",
      "label": "Increased locomotor activity",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Open-field, mice."
    },
    {
      "id": "n_mem",
      "label": "Enhanced memory/learning",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Passive avoidance; R-enantiomer selective."
    },
    {
      "id": "n_antidep",
      "label": "Antidepressant-like effect",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Forced swim test, mice."
    },
    {
      "id": "n_weight",
      "label": "Reduced body weight gain / anorectic effect",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Chronic S-enantiomer in obese/WD-fed rodents; via DAT."
    },
    {
      "id": "n_stim",
      "label": "Psychostimulant / arousal-wakefulness",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Stimulant character consistent with dopaminergic action."
    },
    {
      "id": "n_noot",
      "label": "Nootropic cognitive improvement (cerebrovascular/traumatic)",
      "layer": 10,
      "kind": "indication",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Clinically used nootropic; evidence base limited/low quality."
    },
    {
      "id": "n_perf",
      "label": "Physical performance enhancement (WADA-prohibited stimulant)",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Carphedon on WADA Prohibited List (stimulants)."
    },
    {
      "id": "n_insomnia",
      "label": "Insomnia / sleep disturbance",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": "MedDRA:10022437",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Racetam-class adverse effect."
    },
    {
      "id": "n_anx",
      "label": "Anxiety / irritability / agitation",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Racetam-class adverse effects."
    },
    {
      "id": "n_psychomotor",
      "label": "Psychomotor agitation / headache / dizziness",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Anecdotal racetam misuse effects."
    },
    {
      "id": "pn_reward",
      "label": "Reward / reinforcement signaling",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Mesolimbic dopamine elevation implies reinforcing/rewarding effects; inferred from DAT-inhibitor pharmacology, not directly measured for phenylpiracetam.",
      "_p2": "t2"
    },
    {
      "id": "pn_tolerance",
      "label": "Tolerance / receptor adaptation with chronic dosing",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Chronic dopaminergic/glutamatergic stimulation predicts desensitization/downregulation and diminishing effect; supported by analog data (piracetam EEG
tachyphylaxis after repeated dosing, PMID 21414388) but not shown for phenylpiracetam.",
      "_p2": "t2"
    },
    {
      "id": "pn_abuse",
      "label": "Abuse / dependence potential",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Theoretical abuse liability from DAT inhibition / psychostimulant reinforcement; no robust human dependence data retrieved for phenylpiracetam.",
      "_p2": "t2"
    },
    {
      "id": "pn_bp",
      "label": "Increased blood pressure / sympathomimetic cardiovascular effect",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": "MedDRA:10005750",
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Dopaminergic/psychostimulant action predicts pressor/cardiovascular effects; inferred, no phenylpiracetam-specific trial data retrieved.",
      "_p2": "t2"
    },
    {
      "id": "pn_cerebro",
      "label": "Cerebrovascular / post-traumatic cognitive recovery & asthenia",
      "layer": 10,
      "kind": "indication",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Clinically used (regional) for cognitive disorders of cerebrovascular/traumatic origin and asthenic states; phenylpiracetam described as more potent than
piracetam with wider indications (PMID 20166767). Evidence low-quality/regional.",
      "_p2": "t2"
    },
    {
      "id": "pn_epilepsy",
      "label": "Adjunctive use in myoclonic epilepsy / tardive dyskinesia (class)",
      "layer": 10,
      "kind": "indication",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Class-level: piracetam-type racetams used as add-on for myoclonus epilepsy and tardive dyskinesia (PMID 20166767). If L10 node cap (8) is exceeded on
merge, place this minor node in overflow.",
      "_p2": "t2"
    },
    {
      "id": "pn_neuroleptic",
      "label": "Antipsychotic-like / neuroleptic activity (preclinical)",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Paradoxical finding for a DAT inhibitor: phenotropil reduced behaviors in apomorphine-induced verticalization (positive-symptom/dopaminergic model),
5-HTP-induced hyperkinesis (negative-symptom/serotonergic model) and arecoline-induced tremor (m-cholinergic hyperactivation) in rodents (PMID 23994920). Molecular basis
not defined; complicates the pure psychostimulant picture and suggests a dose/model-dependent antidopaminergic or anticholinergic behavioral action.",
      "_p2": "t3"
    },
    {
      "id": "pn_neuroinflammation",
      "label": "Neuroinflammation / inflammatory response",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0006954",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "R-phenylpiracetam attenuated inflammatory responses in mouse inflammation models (carrageenan/LPS-type), with reduced inflammatory signaling (PMID
32279140). Compound-specific in vivo anti-inflammatory activity.",
      "_p2": "t6"
    },
    {
      "id": "pn_neuroprotect",
      "label": "Neuroprotection",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "R-phenylpiracetam showed neuroprotective activity alongside its anti-inflammatory effect in experimental inflammation (PMID 32279140); mechanism partly
attributed to DAT inhibition.",
      "_p2": "t6"
    },
    {
      "id": "pn_cytokine",
      "label": "Inflammatory cytokine levels (IL-1β, IL-4, IL-6)",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Phenotropil acts as a cytokine modulator: in cyclophosphamide-induced immunodeficiency it restored (raised) suppressed IL-1β, IL-4 and IL-6 (PMID
27051922) — a normalizing/immunomodulatory rather than purely pro- or anti-inflammatory action. Also psychoimmunomodulating in experimental hyperthyroidism (PMID 23762984).",
      "_p2": "t6"
    },
    {
      "id": "pn_oxstress",
      "label": "Oxidative stress / lipid peroxidation",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0006979",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Phenotropil (25 mg/kg) altered lipid peroxidation indices (malondialdehyde, spontaneous/ascorbate-dependent LPO) and catalase activity in immunocompetent
organs under experimental immunopathology (PMID 22232912).",
      "_p2": "t6"
    },
    {
      "id": "pn_mito",
      "label": "Neuronal mitochondrial function (cerebral cortex)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Course administration of phenylpiracetam improved learning/retention linked to the functional state of cortical neuronal mitochondria in
alloxan-hyperglycemic rats (PMID 25898541); implicates a mitochondrial/bioenergetic contribution to its nootropic action.",
      "_p2": "t6"
    }
  ],
  "edges": [
    {
      "id": "e_form",
      "source": "n_oral",
      "target": "n_cmpd",
      "type": "delivers",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "oral clinical use",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "clinical use",
        "citations": [
          {
            "id": "PMID:20166767",
            "title": "Piracetam and Piracetam-Like Drugs: From Basic Science to Novel Clinical Applications to CNS Disorders",
            "year": 2010
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Phenotropil marketed as oral nootropic."
    },
    {
      "id": "e_compR",
      "source": "n_cmpd",
      "target": "n_R",
      "type": "component_of",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "racemate resolved into enantiomers",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "in vitro",
        "system": "chiral resolution / behavioral pharmacology",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "R-enantiomer is a stereochemical constituent of the racemate.",
      "_tier0": "primary"
    },
    {
      "id": "e_compS",
      "source": "n_cmpd",
      "target": "n_S",
      "type": "component_of",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "racemate resolved into enantiomers",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "in vitro",
        "system": "chiral resolution / behavioral pharmacology",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "S-enantiomer is a stereochemical constituent of the racemate.",
      "_tier0": "primary"
    },
    {
      "id": "e_S_DAT",
      "source": "n_S",
      "target": "n_DAT",
      "type": "transporter_inhibition",
      "sign": -1,
      "quant": {
        "metric": "IC50",
        "value": null,
        "unit": null,
        "assay": "monoamine uptake inhibition",
        "species": "human/rodent (in vitro)"
      },
      "selectivity": {
        "fold": null,
        "vs": "NET, SERT",
        "note": "described as selective DAT inhibitor without effect on NE or 5-HT"
      },
      "condition": {
        "applies_when": "any dose",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "in vitro",
        "system": "transporter uptake assay",
        "citations": [
          {
            "id": "PMID:28743458",
            "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
            "year": 2017
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.95,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Core molecular target; no quantitative IC50/Ki retrieved in sources.",
      "_tier0": "primary"
    },
    {
      "id": "e_R_DAT",
      "source": "n_R",
      "target": "n_DAT",
      "type": "transporter_inhibition",
      "sign": -1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "inferred from dopaminergic behavioral profile",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "inferred from shared scaffold and locomotor stimulation",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "DAT selectivity formally demonstrated for S-enantiomer; R activity at DAT inferred, not directly shown.",
      "_tier0": "secondary"
    },
    {
      "id": "e_S_NET",
      "source": "n_S",
      "target": "n_NET",
      "type": "binds",
      "sign": 0,
      "quant": null,
      "selectivity": {
        "fold": null,
        "vs": "DAT",
        "note": "no significant effect on NET/NE or SERT/5-HT"
      },
      "condition": {
        "applies_when": "any dose",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "in vitro",
        "system": "transporter/receptor assays",
        "citations": [
          {
            "id": "PMID:28743458",
            "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
            "year": 2017
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Confirmed on second pass: S-phenylpiracetam is reported as a selective DAT inhibitor that does not influence norepinephrine (NE) or serotonin (5-HT)
receptors/transporters (PMID 28743458). Documents that the catalog 'DAT/NET inhibition' claim is not supported.",
      "_rev": [
        {
          "turn": "t2",
          "field": "notes",
          "from": "Documents that catalog 'NET inhibition' claim is not supported.",
          "to": "Confirmed on second pass: S-phenylpiracetam is reported as a selective DAT inhibitor that does not influence norepinephrine (NE) or serotonin (5-HT)
receptors/transporters (PMID 28743458). Documents that the catalog 'DAT/NET inhibition' claim is not supported.",
          "applied": true,
          "reason": "Re-verification located explicit statement of no NE/5-HT activity, corroborating the no-NET-effect edge.",
          "citations": [
            {
              "id": "PMID:28743458",
              "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
              "year": 2017
            }
          ]
        }
      ],
      "_tier0": "minor"
    },
    {
      "id": "e_DAT_DA",
      "source": "n_DAT",
      "target": "n_DA",
      "type": "increases_level",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "DAT blockade",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "in vitro/in vivo",
        "system": "DAT pharmacology",
        "citations": [
          {
            "id": "PMID:23568856",
            "title": "Nonclassical Pharmacology of the Dopamine Transporter: Atypical Inhibitors, Allosteric Modulators, and Partial Substrates",
            "year": 2013
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.85,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Blockade of dopamine reuptake elevates extraneuronal dopamine.",
      "_tier0": "primary"
    },
    {
      "id": "e_DA_circuit",
      "source": "n_DA",
      "target": "n_circuit",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "elevated dopaminergic tone",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "catecholamine/PFC neurophysiology",
        "citations": [
          {
            "id": "PMID:20875636",
            "title": "Psychostimulants as Cognitive Enhancers: The Prefrontal Cortex, Catecholamines, and Attention-Deficit/Hyperactivity Disorder",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Dopamine engages mesocorticolimbic circuits underlying stimulant/cognitive effects.",
      "_tier0": "secondary"
    },
    {
      "id": "e_circuit_stim",
      "source": "n_circuit",
      "target": "n_stim",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "increased dopaminergic signaling",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "behavioral pharmacology",
        "citations": [
          {
            "id": "PMID:20875636",
            "title": "Psychostimulants as Cognitive Enhancers: The Prefrontal Cortex, Catecholamines, and Attention-Deficit/Hyperactivity Disorder",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Psychostimulant/arousal phenotype."
    },
    {
      "id": "e_circuit_loco",
      "source": "n_circuit",
      "target": "n_loco",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "increased dopaminergic signaling",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "open-field test",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Dopaminergic activation drives locomotor stimulation."
    },
    {
      "id": "e_R_loco",
      "source": "n_R",
      "target": "n_loco",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "effective dose",
        "value": "10-50",
        "unit": "mg/kg",
        "assay": "open-field",
        "species": "mouse"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "acute administration",
        "route": "systemic",
        "dose_threshold": "10-50 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "open-field test",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.75,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "R-enantiomer increased locomotion at 10 and 50 mg/kg."
    },
    {
      "id": "e_S_loco",
      "source": "n_S",
      "target": "n_loco",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "effective dose",
        "value": "50",
        "unit": "mg/kg",
        "assay": "open-field",
        "species": "mouse"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "acute administration in lean mice; NO locomotor effect during chronic dosing in obese/WD-fed rodents",
        "route": "systemic",
        "dose_threshold": "50 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "open-field test",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          },
          {
            "id": "PMID:28743458",
            "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
            "year": 2017
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.55,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Dose/context-dependent: acute effect present at 50 mg/kg; absent with chronic dosing in obesity models."
    },
    {
      "id": "e_R_antidep",
      "source": "n_R",
      "target": "n_antidep",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "effective dose",
        "value": "50-100",
        "unit": "mg/kg",
        "assay": "forced swim test",
        "species": "mouse"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "acute administration",
        "route": "systemic",
        "dose_threshold": "50-100 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "forced swim test",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "R-enantiomer active at 50 and 100 mg/kg."
    },
    {
      "id": "e_S_antidep",
      "source": "n_S",
      "target": "n_antidep",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "effective dose",
        "value": "100",
        "unit": "mg/kg",
        "assay": "forced swim test",
        "species": "mouse"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "acute administration",
        "route": "systemic",
        "dose_threshold": "100 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "forced swim test",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "S-enantiomer active only at higher dose (100 mg/kg)."
    },
    {
      "id": "e_R_mem",
      "source": "n_R",
      "target": "n_mem",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "effective dose",
        "value": "1",
        "unit": "mg/kg",
        "assay": "passive avoidance",
        "species": "mouse"
      },
      "selectivity": {
        "fold": null,
        "vs": "S-enantiomer (inactive)",
        "note": "memory enhancement is R-enantiomer-specific"
      },
      "condition": {
        "applies_when": "acute administration",
        "route": "systemic",
        "dose_threshold": "1 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "passive avoidance response",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Memory enhancement unique to R-enantiomer; S inactive despite similar brain concentrations."
    },
    {
      "id": "e_S_weight",
      "source": "n_S",
      "target": "n_weight",
      "type": "causes",
      "sign": -1,
      "quant": {
        "metric": "duration",
        "value": "8-12",
        "unit": "weeks",
        "assay": "body weight / glucose tolerance",
        "species": "mouse and Zucker rat"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "chronic oral dosing in obese/Western-diet models",
        "route": "oral",
        "dose_threshold": null
      },
      "via": "n_DAT",
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "diet-induced/genetic obesity models",
        "citations": [
          {
            "id": "PMID:28743458",
            "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
            "year": 2017
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Reduced weight gain, fat mass, glucose and leptin via DAT without locomotor stimulation."
    },
    {
      "id": "e_cmpd_noot",
      "source": "n_cmpd",
      "target": "n_noot",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "cognitive disorders of cerebrovascular/traumatic origin",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "clinical review",
        "citations": [
          {
            "id": "PMID:20166767",
            "title": "Piracetam and Piracetam-Like Drugs: From Basic Science to Novel Clinical Applications to CNS Disorders",
            "year": 2010
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.45,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "More potent than piracetam, broader indications; underlying clinical evidence limited/low quality."
    },
    {
      "id": "e_mem_noot",
      "source": "n_mem",
      "target": "n_noot",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "cognitive enhancement",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "mechanistic link phenotype-to-indication",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Preclinical memory enhancement plausibly underlies nootropic clinical use."
    },
    {
      "id": "e_cmpd_perf",
      "source": "n_cmpd",
      "target": "n_perf",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "athletic use; in-competition prohibition",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "anti-doping regulatory literature",
        "citations": [
          {
            "id": "PMID:38636744",
            "title": "Comprehensive Analysis of Prohibited Substances and Methods in Sports: Unveiling Trends, Pharmacokinetics, and WADA Evolution",
            "year": 2024
          },
          {
            "id": null,
            "title": "Performance-enhancing drugs and the Olympics",
            "year": 2022
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Carphedon is a WADA-prohibited stimulant."
    },
    {
      "id": "e_stim_perf",
      "source": "n_stim",
      "target": "n_perf",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "stimulant effect",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "mechanistic link",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Psychostimulant phenotype underlies ergogenic/performance effect."
    },
    {
      "id": "e_adv_insomnia",
      "source": "n_cmpd",
      "target": "n_insomnia",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "clinical/recreational use",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "clinical trials/pharmacovigilance (racetam class)",
        "citations": [
          {
            "id": null,
            "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
            "year": 2022
          },
          {
            "id": null,
            "title": "Piracetam for Aphasia in Post-stroke Patients: A Systematic Review and Meta-analysis of Randomized Controlled Trials",
            "year": 2016
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Sleep disturbance consistent with stimulant/dopaminergic action; class-level evidence."
    },
    {
      "id": "e_adv_anx",
      "source": "n_cmpd",
      "target": "n_anx",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "clinical/recreational use",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "clinical trials/pharmacovigilance (racetam class)",
        "citations": [
          {
            "id": null,
            "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
            "year": 2022
          },
          {
            "id": null,
            "title": "Piracetam for Aphasia in Post-stroke Patients: A Systematic Review and Meta-analysis of Randomized Controlled Trials",
            "year": 2016
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Anxiety, restlessness, irritability, agitation reported with racetams."
    },
    {
      "id": "e_adv_psychomotor",
      "source": "n_cmpd",
      "target": "n_psychomotor",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "recreational misuse",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "anecdotal misuse reports (racetam class)",
        "citations": [
          {
            "id": null,
            "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
            "year": 2022
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.35,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Psychomotor agitation, dysphoria, headache, dizziness reported."
    },
    {
      "id": "e_cmpd_nmda",
      "source": "n_cmpd",
      "target": "n_NMDA",
      "type": "pam",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "extrapolated from parent piracetam",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "scaffold extrapolation",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.35,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Analog support now verified: subchronic piracetam raises NMDA receptor density ~20% and normalizes enhanced L-glutamate affinity in aged mouse brain (PMID
8234409); single-dose nootropic (piracetam/Noopept) EEG effects are NMDA-mediated and abolished by the NMDA antagonist CPP, with AMPA/quisqualate involvement in loss of
effect on repeated dosing (PMID 21414388). Edge kept E6/inferred because these are parent/analog compounds; glutamatergic modulation is NOT directly demonstrated for
phenylpiracetam. (Edge remains inferred:true with empty citations per schema XOR rule; verified analog PMIDs recorded here for traceability.)",
      "_rev": [
        {
          "turn": "t2",
          "field": "notes",
          "from": "Parent piracetam increases NMDA receptor density/normalizes glutamate affinity and stimulates [3H]MK-801 binding (PMID 8234409, PMID 10338103, PMID
8521903); glutamatergic modulation NOT directly demonstrated for phenylpiracetam.",
          "to": "Analog support now verified: subchronic piracetam raises NMDA receptor density ~20% and normalizes enhanced L-glutamate affinity in aged mouse brain
(PMID 8234409); single-dose nootropic (piracetam/Noopept) EEG effects are NMDA-mediated and abolished by the NMDA antagonist CPP, with AMPA/quisqualate involvement in
loss of effect on repeated dosing (PMID 21414388). Edge kept E6/inferred because these are parent/analog compounds; glutamatergic modulation is NOT directly demonstrated
for phenylpiracetam. (Edge remains inferred:true with empty citations per schema XOR rule; verified analog PMIDs recorded here for traceability.)",
          "applied": true,
          "reason": "Two cited analog studies (piracetam NMDA density; nootropic EEG NMDA/AMPA mediation) were retrieved on second pass, strengthening the mechanistic
basis of the inferred glutamatergic branch while keeping it honestly graded.",
          "citations": [
            {
              "id": "PMID:8234409",
              "title": "Effects of Piracetam on N-Methyl-D-Aspartate Receptor Properties in the Aged Mouse Brain",
              "year": 1993
            },
            {
              "id": "PMID:21414388",
              "title": "Effects of Nootropics on the EEG in Conscious Rats and Their Modification by Glutamatergic Inhibitors",
              "year": 2011
            }
          ]
        }
      ],
      "_tier0": "secondary"
    },
    {
      "id": "e_nmda_mem",
      "source": "n_NMDA",
      "target": "n_mem",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "glutamatergic contribution to memory",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "scaffold extrapolation",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Hypothesized NMDA-mediated contribution to cognition, inferred from piracetam."
    },
    {
      "id": "p1",
      "source": "n_DA",
      "target": "pn_reward",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "elevated mesolimbic dopamine",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "inferred from DAT-inhibitor/psychostimulant pharmacology",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Mechanistic basis: DAT blockade raises nucleus accumbens dopamine, the common substrate of reinforcement; not directly demonstrated for phenylpiracetam.",
      "_p2": "t2",
      "_tier0": "secondary"
    },
    {
      "id": "p2",
      "source": "pn_reward",
      "target": "pn_abuse",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "repeated reinforcing exposure",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "inferred mechanistic link reward->abuse",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Reinforcement underlies abuse liability of DAT inhibitors; phenylpiracetam-specific dependence data not retrieved.",
      "_p2": "t2"
    },
    {
      "id": "p3",
      "source": "n_DAT",
      "target": "pn_tolerance",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "chronic/repeated dosing",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "inferred; analog support (piracetam/Noopept EEG effect declines after repeated injection, AMPA-mediated)",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.35,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Mechanistic basis: chronic dopaminergic stimulation drives receptor/transporter adaptation; piracetam-class EEG tachyphylaxis (PMID 21414388) supports
waning effect with repeated dosing. Not shown for phenylpiracetam.",
      "_p2": "t2",
      "_tier0": "secondary"
    },
    {
      "id": "p4",
      "source": "pn_tolerance",
      "target": "n_stim",
      "type": "upstream_inhibits",
      "sign": -1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "after chronic dosing",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "inferred feedback",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": true,
      "blend_emergent": false,
      "notes": "Adaptation feeds back to blunt the stimulant/arousal response over time; inferred.",
      "_p2": "t2"
    },
    {
      "id": "p5",
      "source": "n_cmpd",
      "target": "pn_bp",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "stimulant exposure",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "inferred from psychostimulant/dopaminergic class",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Pressor/cardiovascular effect predicted from dopaminergic stimulant action; no phenylpiracetam-specific vigilance data retrieved.",
      "_p2": "t2"
    },
    {
      "id": "p6",
      "source": "n_cmpd",
      "target": "pn_cerebro",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "cerebrovascular/traumatic cognitive disorders, asthenia",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "systematic clinical review",
        "citations": [
          {
            "id": "PMID:20166767",
            "title": "Piracetam and Piracetam-Like Drugs: From Basic Science to Novel Clinical Applications to CNS Disorders",
            "year": 2010
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Phenylpiracetam described as more potent than piracetam and used for wider indications; underlying evidence is limited/regional and partly extrapolated
from piracetam.",
      "_p2": "t2"
    },
    {
      "id": "p7",
      "source": "n_cmpd",
      "target": "pn_epilepsy",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "add-on therapy, myoclonus epilepsy / tardive dyskinesia (class)",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "systematic clinical review (class-level, piracetam)",
        "citations": [
          {
            "id": "PMID:20166767",
            "title": "Piracetam and Piracetam-Like Drugs: From Basic Science to Novel Clinical Applications to CNS Disorders",
            "year": 2010
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Add-on benefit documented for racetam class (myoclonus epilepsy, tardive dyskinesia); phenylpiracetam-specific antiepileptic RCT data not retrieved.",
      "_p2": "t2"
    },
    {
      "id": "p8",
      "source": "n_cmpd",
      "target": "pn_neuroleptic",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "rodent psychosis/cholinergic behavioral models",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "apomorphine verticalization, 5-HTP hyperkinesis, arecoline tremor tests",
        "citations": [
          {
            "id": "PMID:23994920",
            "title": "Identification and evaluation of the neuroleptic activity of phenotropil",
            "year": 2013
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.45,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Directly for phenotropil (phenylpiracetam). Marked neuroleptic-like activity across positive-symptom, negative-symptom and m-cholinergic models;
mechanistically paradoxical against the DAT-inhibitor/psychostimulant branch, consistent with a dose/context-dependent biphasic profile.",
      "_p2": "t3"
    },
    {
      "id": "p9",
      "source": "n_cmpd",
      "target": "pn_neuroinflammation",
      "type": "upstream_inhibits",
      "sign": -1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "experimental peripheral inflammation (R-enantiomer)",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "in vivo inflammation models",
        "citations": [
          {
            "id": "PMID:32279140",
            "title": "Neuroprotective and anti-inflammatory activity of DAT inhibitor R-phenylpiracetam in experimental models of inflammation in male mice",
            "year": 2020
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Compound-specific anti-inflammatory activity for R-phenylpiracetam; author-attributed in part to DAT inhibition.",
      "_p2": "t6"
    },
    {
      "id": "p10",
      "source": "n_cmpd",
      "target": "pn_neuroprotect",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "experimental inflammation (R-enantiomer)",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "in vivo inflammation models",
        "citations": [
          {
            "id": "PMID:32279140",
            "title": "Neuroprotective and anti-inflammatory activity of DAT inhibitor R-phenylpiracetam in experimental models of inflammation in male mice",
            "year": 2020
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.45,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Neuroprotective effect co-reported with anti-inflammatory action in the same study; compound-specific.",
      "_p2": "t6"
    },
    {
      "id": "p11",
      "source": "n_cmpd",
      "target": "pn_cytokine",
      "type": "increases_level",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "cyclophosphamide-induced immunodeficiency (restoration of suppressed cytokines)",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "experimental immunopathology",
        "citations": [
          {
            "id": "PMID:27051922",
            "title": "Phenotropil as modulator of cytokine level under conditions of experimental immunopathology",
            "year": 2015
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Normalizing/immunomodulatory: raised suppressed IL-1β, IL-4, IL-6 in immunodeficiency. Direction is context-dependent (compare anti-inflammatory p9 in an
inflammatory challenge).",
      "_p2": "t6"
    },
    {
      "id": "p12",
      "source": "n_cmpd",
      "target": "pn_cytokine",
      "type": "increases_level",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "experimental hyperthyroidism (psychoimmunomodulating)",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "experimental hyperthyroidism model",
        "citations": [
          {
            "id": "PMID:23762984",
            "title": "Psychomodulating activity of phenotropil in experimental hyperthyroidism",
            "year": 2013
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Psycho-immunomodulating action in a second disease model; disjoint condition from p11.",
      "_p2": "t6"
    },
    {
      "id": "p13",
      "source": "n_cmpd",
      "target": "pn_oxstress",
      "type": "decreases_level",
      "sign": -1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "experimental immunopathology, 25 mg/kg",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "lipid peroxidation assay in immunocompetent organs",
        "citations": [
          {
            "id": "PMID:22232912",
            "title": "Influence of GABA derivatives on some indices of lipid peroxidation in immunocompetent organs under experimental immunopathology conditions",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Phenotropil modulated malondialdehyde/LPO kinetics and catalase activity; compound tested directly (also compares phenibut, baclofen).",
      "_p2": "t6"
    },
    {
      "id": "p14",
      "source": "n_cmpd",
      "target": "pn_mito",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "alloxan hyperglycemia, course administration",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "alloxan-induced hyperglycemia, cortical mitochondria + learning",
        "citations": [
          {
            "id": "PMID:25898541",
            "title": "Role of functional state of neuronal mitochondria of cerebral cortex in mechanisms of nootropic activity of neuroprotectors in rats with alloxan
hyperglycemia",
            "year": 2015
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Links a mitochondrial/bioenergetic mechanism to phenylpiracetam's nootropic effect in diabetic-encephalopathy model.",
      "_p2": "t6"
    },
    {
      "id": "p15",
      "source": "n_cmpd",
      "target": "pn_epilepsy",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "add-on to standard AEDs in symptomatic localized / posttraumatic epilepsy",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "small uncontrolled/open-label add-on clinical studies",
        "citations": [
          {
            "id": "PMID:25591651",
            "title": "The efficacy of add-on treatment with phenotropil in adult patients with locally-induced epilepsy",
            "year": 2014
          },
          {
            "id": "PMID:18379471",
            "title": "Complex treatment of epilepsy with phenotropil",
            "year": 2007
          },
          {
            "id": "PMID:23887448",
            "title": "Nootropics and antioxidants in the complex therapy of symptomatic posttraumatic epilepsy",
            "year": 2013
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Compound-specific human add-on evidence upgrading the previously class-level epilepsy indication: reduced seizure frequency and improved cognition without
EEG epileptiform worsening. Small/uncontrolled, so graded E2 at most.",
      "_p2": "t6"
    }
  ],
  "overflow": {
    "nodes": [],
    "edges": []
  },
  "catalog_check": {
    "identification": "corrected",
    "corrections": [
      "Racetam core CONFIRMED: phenylpiracetam is phenyl-substituted piracetam (4-phenyl-2-pyrrolidinone acetamide; carphedon/phenotropil/fonturacetam).",
      "DAT inhibition CONFIRMED but stereospecific: characterized as a SELECTIVE DAT inhibitor for the S-enantiomer (PMID 28743458).",
      "NET inhibition NOT SUPPORTED: literature explicitly states no effect on norepinephrine or serotonin transporters/receptors; the catalog 'DAT/NET inhibition' claim
is corrected to DAT-selective.",
      "Psychostimulant character CONFIRMED: dopaminergic action, locomotor stimulation, and WADA stimulant classification (carphedon).",
      "RU-approved nootropic CONFIRMED as clinically used (Phenotropil), though status is regional (Russia) and not FDA-approved; described as 'clinically used' rather
than validated by high-quality RCTs."
    ]
  },
  "warnings": [
    "No quantitative DAT potency (IC50/Ki/EC50) or receptor-occupancy value for phenylpiracetam or its enantiomers was retrieved; potency is described only qualitatively
as a 'selective DAT inhibitor.'",
    "Metabolite/active-species layer contains STEREOISOMERS (R- and S-phenylpiracetam), not biotransformation products. No verified human metabolite data for
phenylpiracetam were found. The metabolomics sources returned (alpha-PEP/alpha-PBP pyrrolidinophenones) are unrelated compounds and were deliberately EXCLUDED to avoid
misattribution.",
    "Enantiomer-to-racemate edges use 'component_of' to denote stereochemical constituents; this is a schema approximation as no dedicated enantiomer edge type exists.",
    "Stereoselectivity is important: memory enhancement is R-enantiomer-specific; DAT-selective inhibition and weight/metabolic effects are demonstrated for the
S-enantiomer; locomotor and antidepressant-like effects occur with both but are dose-dependent.",
    "The glutamatergic (NMDA/AMPA) branch is EXTRAPOLATED from the parent compound piracetam (increased NMDA receptor density, MK-801 binding modulation) and is graded
E6/inferred; it has not been directly demonstrated for phenylpiracetam.",
    "Clinical efficacy evidence for nootropic/cognitive indications is limited and largely from lower-quality or regional (Russian) sources; adverse-effect data are
class-level (racetam) and partly anecdotal.",
    "DAT->dopamine->circuit->phenotype cascade steps are supported by general DAT/psychostimulant pharmacology rather than phenylpiracetam-specific microdialysis data,
and are graded accordingly."
  ],
  "pass2": {
    "turns": [
      {
        "turn": "t2",
        "name": "audit",
        "article_id": "<id>",
        "truncated": false,
        "summary": "Added inferred DAT→dopamine→reward→abuse-potential branch and a chronic-dosing tolerance/feedback branch (all E6, mechanistic basis named), which the
first pass omitted.\nAdded clinical-use nodes for cerebrovascular/traumatic cognitive recovery plus asthenia (E2) and class-level myoclonus-epilepsy/tardive-dyskinesia
adjunct use, and an inferred sympathomimetic blood-pressure adverse effect.\nStrengthened the glutamatergic (NMDA/AMPA) branch with two now-verified analog PMIDs
(piracetam NMDA density +20%; nootropic EEG NMDA/AMPA mediation) while keeping it honestly E6/inferred for phenylpiracetam.\nRe-verified and retained all existing edges —
notably confirmed S-phenylpiracetam has no NE/5-HT activity (corrects the catalog \"DAT/NET\" claim); no retractions required.\nDocumented six explicit negatives
(phenylpiracetam-specific expression, GABA/BDNF, hormones, human CBF, docking/off-targets, indexed RCTs/pharmacovigilance) so gaps are distinguishable from unsearched areas.",
        "counts": {
          "add_nodes": 6,
          "add_edges": 7,
          "revise": 2,
          "retract": 0,
          "verdicts": 0
        }
      },
      {
        "turn": "t3",
        "name": "literature",
        "article_id": "<id>",
        "truncated": false,
        "summary": "Only one of the ten papers (PMID 23994920) concerns phenylpiracetam; the other nine share merely the \"acetamide\" substring and were rejected as
different compounds.\n\nAdded a new E3 phenotype node and edge (pn_neuroleptic, p8): phenotropil showed neuroleptic-like activity across apomorphine, 5-HTP and arecoline
rodent models.\n\nThis finding is mechanistically paradoxical — a DAT inhibitor/psychostimulant showing antidopaminergic/anticholinergic behavioral activity — and is
flagged as a likely dose/context-dependent biphasic effect.\n\nNo existing edges required revision or retraction based on this set; the neuroleptic molecular target
remains undefined (behavioral endpoints only).\n\nCorrected one searched_not_found entry to reflect that direct phenylpiracetam psychosis-model data now exist, partially
closing the earlier neuropsychiatric gap.",
        "counts": {
          "add_nodes": 1,
          "add_edges": 1,
          "revise": 0,
          "retract": 0,
          "verdicts": 10
        }
      },
      {
        "turn": "t4",
        "name": "finalize",
        "article_id": "<id>",
        "truncated": false,
        "summary": "No unverified citations, unfit revisions, or schema problems required action — all three validator lists were empty and no E1–E4 edge needed a source
fix.\n\nRe-tiered to a readable core of 6 primary + 14 secondary (20 core edges, 26 nodes), well under the 40-node/60-edge caps; the remaining 13 edges fall to
minor.\n\nPrimary backbone is the E3-supported dopaminergic causal path (dopamine→circuit→stimulant/locomotor/memory) plus the E2 WADA-stimulant clinical effect; E4
target edges (DAT, DAT→DA) sit in secondary because the rule reserves primary for E1–E3.\n\nReconciled the three cross-turn tensions by disjoint conditions rather than
retraction: S-enantiomer acute-locomotor vs chronic-no-locomotor, psychostimulant vs neuroleptic-like (biphasic/context-dependent), and acute stimulation vs chronic
tolerance feedback.\n\nNo edges retracted; the paradoxical neuroleptic edge (p8) is retained at secondary with its mechanistic conflict documented rather than suppressed.",
        "counts": {
          "add_nodes": 0,
          "add_edges": 0,
          "revise": 0,
          "retract": 0,
          "verdicts": 0,
          "retier": {
            "primary": 6,
            "secondary": 14,
            "changed": 10,
            "unknown": 0
          },
          "reconciled": 3
        }
      },
      {
        "turn": "t6",
        "name": "literature (round 2)",
        "article_id": "<id>",
        "truncated": false,
        "summary": "Eight of ten papers were usable and all test this compound directly; only the fonturacetam review (39269293, not primary) and the mefargin alcohol
study (35485072, compound not confirmed present) were rejected.\n\nAdded an immuno-inflammatory branch new to the graph: E3 anti-inflammatory and neuroprotective edges
(R-phenylpiracetam, PMID 32279140) plus a normalizing cytokine-modulation node supported by two independent models (immunodeficiency and hyperthyroidism).\n\nAdded minor
E3 mechanistic branches for antioxidant/lipid-peroxidation modulation (PMID 22232912) and a mitochondrial/bioenergetic contribution to nootropic action in diabetic
encephalopathy (PMID 25898541).\n\nUpgraded epilepsy from class-level to a compound-specific E2 human add-on edge (p15) backed by three small clinical studies showing
reduced seizure frequency and improved cognition.\n\nCytokine edges p11 (raises suppressed cytokines in immunodeficiency) and p9 (anti-inflammatory in inflammatory
challenge) are kept as context-dependent/disjoint rather than contradictory, consistent with an immunomodulatory \"normalizing\" profile.",
        "counts": {
          "add_nodes": 5,
          "add_edges": 7,
          "revise": 0,
          "retract": 0,
          "verdicts": 10
        }
      }
    ],
    "verdicts": [
      {
        "pmid": "37947440",
        "used": false,
        "access": "excerpt_only",
        "reason": "About indole-3-acetamide, a gut-microbiota tryptophan metabolite acting on hepatic AhR in alcoholic liver injury. Unrelated compound; shares only the
'acetamide' substring. No transfer to phenylpiracetam.",
        "turn": "t3"
      },
      {
        "pmid": "35250410",
        "used": false,
        "access": "excerpt_only",
        "reason": "N-(4-hydroxyphenyl)acetamide is paracetamol/acetaminophen; study concerns hepatotoxicity and α-SMA/collagen III. Different compound; no relevance to
phenylpiracetam.",
        "turn": "t3"
      },
      {
        "pmid": "21930331",
        "used": false,
        "access": "excerpt_only",
        "reason": "Thiazolidinone acetamide anticonvulsant chemistry / PBR PET ligands (DAA1106). Review and unrelated chemotype; no phenylpiracetam data.",
        "turn": "t3"
      },
      {
        "pmid": "42083572",
        "used": false,
        "access": "excerpt_only",
        "reason": "1,3,4-oxadiazole derivative (MA) in an AlCl3 Alzheimer model. Different compound; acetamide substring only. No transfer.",
        "turn": "t3"
      },
      {
        "pmid": "25599452",
        "used": false,
        "access": "excerpt_only",
        "reason": "Melatonin MT2 partial agonist UCM924 in neuropathic pain. Unrelated acetamide-containing ligand; no relevance to phenylpiracetam.",
        "turn": "t3"
      },
      {
        "pmid": "31875887",
        "used": false,
        "access": "excerpt_only",
        "reason": "BET inhibitor JQ1 and HEXIM1 (hexamethylene bis-acetamide inducible 1) in adipocytes. 'Acetamide' appears only in a gene name; unrelated to
phenylpiracetam.",
        "turn": "t3"
      },
      {
        "pmid": "18552131",
        "used": false,
        "access": "excerpt_only",
        "reason": "Prostacyclin IP-receptor agonist prodrug NS-304 (selexipag) in pulmonary hypertension. Different compound; no relevance.",
        "turn": "t3"
      },
      {
        "pmid": "23994920",
        "used": true,
        "access": "excerpt_only",
        "reason": "Directly studies phenotropil (phenylpiracetam). Rodent data showing neuroleptic-like activity in apomorphine, 5-HTP and arecoline models. Supports a
new E3 phenotype node (pn_neuroleptic) and edge p8; mechanistically notable as paradoxical against the DAT/psychostimulant branch.",
        "turn": "t3"
      },
      {
        "pmid": "31756334",
        "used": false,
        "access": "excerpt_only",
        "reason": "α1D/1A-adrenoceptor antagonist (indole acetamide) in a BPH model. Unrelated compound and target; no transfer to phenylpiracetam.",
        "turn": "t3"
      },
      {
        "pmid": "33493829",
        "used": false,
        "access": "excerpt_only",
        "reason": "Indazole-pyrazole acetamide VEGFR-2 inhibitors (oncology). Different chemotype and target; no relevance to phenylpiracetam.",
        "turn": "t3"
      },
      {
        "pmid": "32279140",
        "used": true,
        "access": "excerpt_only",
        "reason": "Direct study of R-phenylpiracetam; in vivo mouse anti-inflammatory + neuroprotective activity. Supports new E3 edges p9/p10 and nodes
pn_neuroinflammation, pn_neuroprotect.",
        "turn": "t6"
      },
      {
        "pmid": "27051922",
        "used": true,
        "access": "excerpt_only",
        "reason": "Phenotropil directly tested; restored suppressed IL-1β/IL-4/IL-6 in cyclophosphamide immunodeficiency. Supports E3 cytokine-modulation node pn_cytokine
and edge p11.",
        "turn": "t6"
      },
      {
        "pmid": "25591651",
        "used": true,
        "access": "excerpt_only",
        "reason": "Phenotropil add-on in symptomatic localized epilepsy, reduced seizures + improved cognition. Small uncontrolled human study -> E2; supports
compound-specific epilepsy edge p15.",
        "turn": "t6"
      },
      {
        "pmid": "39269293",
        "used": false,
        "access": "excerpt_only",
        "reason": "Review of fonturacetam (not primary evidence per grading rules). Its listed anxiolytic/antidepressant/anti-inflammatory/anticonvulsant claims are not
independently citable here; underlying primaries used instead where available.",
        "turn": "t6"
      },
      {
        "pmid": "35485072",
        "used": false,
        "access": "excerpt_only",
        "reason": "Study centers on the GABA derivative mefargin after chronic alcohol intoxication; excerpt does not confirm phenylpiracetam/phenotropil was an arm. No
transferable compound-specific result.",
        "turn": "t6"
      },
      {
        "pmid": "18379471",
        "used": true,
        "access": "excerpt_only",
        "reason": "Phenotropil + AEDs in epilepsy, effect on course and EEG. Small uncontrolled human study -> E2; corroborates and is cited in epilepsy edge p15.",
        "turn": "t6"
      },
      {
        "pmid": "23887448",
        "used": true,
        "access": "excerpt_only",
        "reason": "Phenotropil in complex therapy of symptomatic posttraumatic epilepsy. Small clinical study -> E2; cited in epilepsy edge p15.",
        "turn": "t6"
      },
      {
        "pmid": "23762984",
        "used": true,
        "access": "excerpt_only",
        "reason": "Phenotropil directly tested; psycho-immunomodulating action in experimental hyperthyroidism. Supports minor E3 edge p12 (cytokine modulation, disjoint
condition).",
        "turn": "t6"
      },
      {
        "pmid": "22232912",
        "used": true,
        "access": "excerpt_only",
        "reason": "Phenotropil (25 mg/kg) directly tested on lipid peroxidation/catalase in immunopathology. Supports minor E3 antioxidant edge p13 and node pn_oxstress.",
        "turn": "t6"
      },
      {
        "pmid": "25898541",
        "used": true,
        "access": "excerpt_only",
        "reason": "Phenylpiracetam directly tested; improved learning linked to cortical neuronal mitochondrial function in alloxan hyperglycemia. Supports minor E3 edge
p14 and node pn_mito.",
        "turn": "t6"
      }
    ],
    "searched_not_found": [
      {
        "topic": "Phenylpiracetam-specific gene/protein expression, receptor/transporter density, and neurotransmitter-synthesis enzyme changes",
        "detail": "Searched for direct cell-culture/animal/human expression studies; only parent-compound (piracetam) data found (NMDA receptor density +20%, PMID
8234409; EEG/glutamatergic mediation, PMID 21414388; striatal dopamine metabolism/hippocampal choline cited secondhand in PMID 'MB-005 zebrafish'). No
phenylpiracetam-specific transcriptomic/receptor-density study retrieved.",
        "turn": "t2"
      },
      {
        "topic": "GABAergic mechanism / BDNF / neurotrophin expression",
        "detail": "Searched GABA-A/benzodiazepine binding and BDNF for phenylpiracetam; the Malykh/Sadaie review (PMID 20166767) states GABAergic actions are NOT
implicated for racetams. No phenylpiracetam BDNF or GABAR expression data found — no edge added.",
        "turn": "t2"
      },
      {
        "topic": "Hormone levels (HPA axis, cortisol, thyroid, prolactin)",
        "detail": "Searched endocrine/stress-hormone effects; only metabolic hormone data found — S-phenylpiracetam lowered plasma leptin and glucose in obese rodents
(PMID 28743458, already captured in the weight edge). No cortisol/HPA/thyroid/prolactin data for phenylpiracetam retrieved.",
        "turn": "t2"
      },
      {
        "topic": "Cerebral blood flow / glucose metabolism in humans for phenylpiracetam",
        "detail": "Searched CBF/PET/SPECT; found only piracetam SPECT CBF data in elderly (PMID 9890490) and unrelated FDG hyperglycemia study (PMID). No
phenylpiracetam-specific perfusion/metabolism imaging found.",
        "turn": "t2"
      },
      {
        "topic": "In-silico docking and off-target channel/enzyme (hERG, MAO, AChE, nicotinic) activity",
        "detail": "Searched computational docking and off-target affinities; no phenylpiracetam docking study or additional validated off-target (MAO, AChE, nAChR,
ion-channel, hERG) activity retrieved beyond DAT.",
        "turn": "t2"
      },
      {
        "topic": "Formal clinical trials (stroke, epilepsy, depression, asthenia) and pharmacovigilance/case reports for phenylpiracetam",
        "detail": "Searched Russian/Eastern-European and English clinical literature; indications supported only at review level (PMID 20166767) and class level. No
indexed phenylpiracetam RCTs, case reports, or structured pharmacovigilance (overdose, cardiac, seizure, abuse) datasets retrieved; adverse-effect edges remain
class-level/inferred.",
        "turn": "t2"
      },
      {
        "topic": "Correction to prior negative on neuropsychiatric/psychosis-model data",
        "detail": "My prior patch did not record any phenylpiracetam psychosis-model data. PMID 23994920 (Zh Nevrol Psikhiatr Im S S Korsakova, 2013) now provides direct
rodent evidence of neuroleptic-like activity for phenotropil; this is newly added (pn_neuroleptic, edge p8) and partially offsets the earlier gap regarding
neuropsychiatric effects.",
        "turn": "t3"
      },
      {
        "topic": "Molecular target underlying the neuroleptic/antidopaminergic effect",
        "detail": "The excerpt reports only behavioral endpoints; no receptor-binding (D2, 5-HT2, muscarinic) or occupancy data were provided to assign a molecular
target. No off-target receptor affinity for phenylpiracetam retrieved from this set — off-target target node not added.",
        "turn": "t3"
      }
    ],
    "conflicts": [],
    "unresolved": [],
    "reconciled": [
      {
        "edges": [
          "e_S_loco",
          "e_S_weight"
        ],
        "resolution": "Not a true contradiction once conditions are made disjoint. e_S_loco (S-enantiomer increases locomotion) applies to ACUTE dosing at 50 mg/kg in
lean mice; e_S_weight (S-enantiomer reduces weight gain WITHOUT locomotor stimulation) applies to CHRONIC oral dosing in obese/Western-diet rodents. Both retained;
condition.applies_when already separates acute single-dose vs chronic metabolic-model contexts (PMID 21689376 vs PMID 28743458).",
        "turn": "t4"
      },
      {
        "edges": [
          "p8",
          "e_circuit_stim",
          "e_circuit_loco",
          "e_R_loco"
        ],
        "resolution": "Genuine mechanistic tension: p8 (phenotropil neuroleptic-like/antidopaminergic activity, PMID 23994920) opposes the
psychostimulant/dopaminergic-activation edges. Reconciled by disjoint model/context rather than retraction: the stimulant and locomotor edges derive from
open-field/psychostimulant paradigms in normal animals (PMID 21689376), whereas p8 derives from pharmacologically challenged psychosis/cholinergic models (apomorphine
verticalization, 5-HTP hyperkinesis, arecoline tremor). Interpreted as a dose/context-dependent biphasic profile; all edges kept, p8 held at secondary and flagged
mechanism_confidence low because no molecular target (D2/5-HT2/muscarinic) was assigned.",
        "turn": "t4"
      },
      {
        "edges": [
          "p4",
          "e_circuit_stim"
        ],
        "resolution": "Time-course separation, not a sign conflict. e_circuit_stim (dopaminergic drive -> stimulant/arousal) describes the ACUTE effect; p4
(tolerance/adaptation upstream_inhibits stimulant response, feedback:true) describes attenuation after CHRONIC/repeated dosing. Both retained; p4 remains minor and
E6/inferred as no phenylpiracetam-specific tolerance study exists.",
        "turn": "t4"
      }
    ]
  },
  "akathisia": {
    "akathisia_version": "2.1",
    "compound": "Phenylpiracetam (phenotropil/carphedon/fonturacetam, racemate)",
    "eps_inventory": [
      {
        "condition": "Akathisia",
        "what_is_documented": "No case report, pharmacovigilance signal, trial, or mechanistic study attributing akathisia to phenylpiracetam or either enantiomer was
located in the indexed literature; clinical use is largely confined to Russia/former-Soviet states, limiting Western pharmacovigilance.",
        "states": [
          "acute",
          "tardive",
          "withdrawal",
          "chronic_persistent"
        ],
        "grade": "",
        "citations": [],
        "inferred": false
      },
      {
        "condition": "Extrapyramidal symptoms / drug-induced parkinsonism / dystonia",
        "what_is_documented": "No reports attributing parkinsonism, dystonia, or other EPS to phenylpiracetam were located.",
        "states": [
          "acute",
          "tardive",
          "withdrawal",
          "chronic_persistent"
        ],
        "grade": "",
        "citations": [],
        "inferred": false
      },
      {
        "condition": "Tardive dyskinesia (parent compound piracetam, as treatment not cause)",
        "what_is_documented": "The parent racetam piracetam has been studied as a treatment for antipsychotic-induced TD, with conflicting results: a randomized
double-blind placebo-controlled crossover trial (n=40, piracetam 4800 mg/day) reduced TD, tardive-parkinsonism, and CGI subscores, whereas a Cochrane analysis of one
trial found no ESRS difference. No TD data exist for phenylpiracetam specifically.",
        "states": [
          "tardive"
        ],
        "grade": "E1",
        "citations": [
          {
            "id": "PMID:17685739",
            "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
            "year": 2007
          },
          {
            "id": null,
            "title": "Miscellaneous treatments for antipsychotic-induced tardive dyskinesia",
            "year": 2018
          }
        ],
        "inferred": false
      },
      {
        "condition": "Akathisia (parent compound piracetam, listed as refractory-akathisia treatment option)",
        "what_is_documented": "Piracetam is listed among agents tried for treatment-refractory akathisia; evidence is case-level only, and no data extend to phenylpiracetam.",
        "states": [
          "acute",
          "chronic_persistent"
        ],
        "grade": "",
        "citations": [
          {
            "id": "PMID:7972345",
            "title": "Akathisia: A Comprehensive Review and Treatment Summary",
            "year": 1994
          }
        ],
        "inferred": false
      },
      {
        "condition": "Cortical myoclonus (parent compound piracetam, as treatment)",
        "what_is_documented": "Piracetam improves cortical myoclonus in randomized crossover trials and a meta-analysis; this is a therapeutic use of the parent compound,
not a phenylpiracetam adverse effect.",
        "states": [],
        "grade": "E1",
        "citations": [
          {
            "id": null,
            "title": "Management of Patients With Myoclonus: Available Therapies and the Need for an Evidence-Based Approach",
            "year": 2010
          }
        ],
        "inferred": false
      }
    ],
    "states": {
      "acute": {
        "evidence_status": "not_studied",
        "findings": [
          {
            "finding": "No study has examined acute akathisia with phenylpiracetam. The racemate is documented to cause insomnia and anxiety/irritability/agitation,
subjective states that phenomenologically overlap the inner-restlessness component of akathisia but are not characterized as akathisia by any source.",
            "context": {
              "population": "human users (adverse-effect reports / graph-anchored)",
              "scale": "",
              "latency": "",
              "reversibility": "",
              "phenomenology": "subjective-only"
            },
            "grade": "E2",
            "citations": [
              {
                "id": null,
                "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
                "year": 2022
              }
            ],
            "inferred": false
          }
        ]
      },
      "tardive": {
        "evidence_status": "not_studied",
        "findings": [
          {
            "finding": "No tardive akathisia or tardive syndrome has been reported for phenylpiracetam. The only tardive-syndrome data in the racetam class concern
piracetam as a TD treatment (conflicting efficacy), not phenylpiracetam as a cause.",
            "context": {
              "population": "schizophrenia/schizoaffective (piracetam TD trials)",
              "scale": "ESRS",
              "latency": "",
              "reversibility": "",
              "phenomenology": ""
            },
            "grade": "",
            "citations": [],
            "inferred": false
          }
        ]
      },
      "withdrawal": {
        "evidence_status": "not_studied",
        "findings": [
          {
            "finding": "No data on withdrawal-emergent akathisia or dyskinesia after stopping phenylpiracetam were located.",
            "context": {
              "population": "",
              "scale": "",
              "latency": "",
              "reversibility": "",
              "phenomenology": ""
            },
            "grade": "",
            "citations": [],
            "inferred": false
          }
        ]
      },
      "chronic_persistent": {
        "evidence_status": "not_studied",
        "findings": [
          {
            "finding": "No data on akathisia or a movement disorder persisting beyond three months in relation to phenylpiracetam were located. Chronic S-phenylpiracetam
dosing (8–12 weeks) in two rodent models did not increase locomotor activity, i.e., no motor-restlessness-like phenotype was observed, though akathisia-equivalent
endpoints were not assessed.",
            "context": {
              "population": "obese Zucker rats; Western-diet mice",
              "scale": "open-field locomotion",
              "latency": "",
              "reversibility": "",
              "phenomenology": "objective"
            },
            "grade": "E3",
            "citations": [
              {
                "id": "PMID:28743458",
                "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
                "year": 2017
              }
            ],
            "inferred": false
          }
        ]
      }
    },
    "mechanisms": [
      {
        "chain": "S-phenylpiracetam selectively inhibits the dopamine transporter, raising extracellular/synaptic dopamine; because drug-induced akathisia is attributed
to LOW dopaminergic activity in mesolimbic/mesocortical projections to the ventral striatum, a DAT inhibitor would mechanistically be expected to oppose rather than
produce akathisia (direction inferred; not demonstrated for this compound).",
        "node_ids": [
          "n_S",
          "n_DAT",
          "n_DA",
          "n_circuit"
        ],
        "states": [
          "acute"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": "PMID:28743458",
            "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
            "year": 2017
          },
          {
            "id": "PMID:21406165",
            "title": "The Mechanism of Drug-Induced Akathsia",
            "year": 2011
          }
        ],
        "inferred": true
      },
      {
        "chain": "Both enantiomers acutely increase locomotor activity through mesolimbic dopaminergic circuit activation (R more potent than S); this is dopaminergic
motor activation/psychostimulant arousal, a phenomenon distinct from—though superficially confusable with—the objective motor restlessness of akathisia.",
        "node_ids": [
          "n_R",
          "n_S",
          "n_circuit",
          "n_loco",
          "n_stim"
        ],
        "states": [
          "acute"
        ],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:21689376",
            "title": "Investigation Into Stereoselective Pharmacological Activity of Phenotropil",
            "year": 2011
          }
        ],
        "inferred": false
      },
      {
        "chain": "The racemate is reported to cause insomnia and anxiety/irritability/agitation; these dysphoric-arousal adverse effects share subjective phenomenology
with akathisia's inner restlessness, providing a candidate (unproven) overlap worth distinguishing clinically.",
        "node_ids": [
          "n_cmpd",
          "n_insomnia",
          "n_anx"
        ],
        "states": [
          "acute"
        ],
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
            "year": 2022
          }
        ],
        "inferred": false
      },
      {
        "chain": "S-phenylpiracetam is reported to bind NET in the source graph; akathisia pathophysiology is proposed to involve a dopaminergic–noradrenergic imbalance
in the basal ganglia (beta-blocker responsiveness), so any noradrenergic action is mechanistically relevant—though the primary indexed characterization describes
S-phenylpiracetam as DAT-selective without NET/5-HT effect, a discrepancy that is unresolved.",
        "node_ids": [
          "n_S",
          "n_NET"
        ],
        "states": [
          "acute"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": "PMID:28743458",
            "title": "S-Phenylpiracetam, a Selective DAT Inhibitor, Reduces Body Weight Gain Without Influencing Locomotor Activity",
            "year": 2017
          },
          {
            "id": "PMID:7972345",
            "title": "Akathisia: A Comprehensive Review and Treatment Summary",
            "year": 1994
          }
        ],
        "inferred": true
      },
      {
        "chain": "The graph attributes preclinical antipsychotic-like/neuroleptic activity to the compound; if any D2-antagonist-like action existed it would be the
classical route to akathisia and EPS, but no indexed English-language study documents phenylpiracetam catalepsy, anti-amphetamine, or conditioned-avoidance effects, so
this edge is unsupported in the retrievable literature.",
        "node_ids": [
          "n_cmpd",
          "pn_neuroleptic"
        ],
        "states": [
          "acute",
          "tardive"
        ],
        "grade": "E6",
        "citations": [],
        "inferred": true
      },
      {
        "chain": "The parent racetam's antioxidant/neuroprotective action is the proposed basis for piracetam's reported reduction of tardive dyskinesia; mapped onto the
graph this is a neuroprotective anti-oxidative-stress route that is therapeutic for an EPS caused by other drugs, not a mechanism by which phenylpiracetam induces one.",
        "node_ids": [
          "n_cmpd",
          "pn_neuroprotect"
        ],
        "states": [
          "tardive"
        ],
        "grade": "E1",
        "citations": [
          {
            "id": "PMID:17685739",
            "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
            "year": 2007
          }
        ],
        "inferred": false
      }
    ],
    "biomarkers": [
      {
        "marker": "Serum iron / ferritin",
        "measure": "Low serum iron (SMD ≈ −0.49 to −0.55) and low ferritin associated with antipsychotic-induced akathisia; iron modulates D2-receptor function in basal
ganglia. Not studied for phenylpiracetam, but mechanistically linked to the dopaminergic target class.",
        "rationale": "Iron–D2 interaction is the leading peripheral biomarker hypothesis for akathisia and would be the first candidate to test with any dopaminergic agent.",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Iron Homeostasis Alterations and Risk for Akathisia in Patients Treated With Antipsychotics: A Systematic Review and Meta-Analysis of
Cross-Sectional Studies",
            "year": 2020
          }
        ]
      },
      {
        "marker": "Striatal DAT availability (SPECT/PET, e.g. FP-CIT)",
        "measure": "Normal in drug-induced parkinsonism vs reduced in Parkinson disease; directly interrogates the molecular target of phenylpiracetam's active enantiomer.",
        "rationale": "Because S-phenylpiracetam acts at DAT, DAT imaging is the most target-proximal biomarker for probing any movement-disorder signal.",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Dopamine transporter (DAT) imaging in Parkinson's disease and related disorders",
            "year": 2022
          },
          {
            "id": null,
            "title": "Decreased thalamic monoamine availability in drug-induced parkinsonism",
            "year": 2022
          }
        ]
      },
      {
        "marker": "DRD2/ANKK1 Taq1A (rs1800497) and DRD3 Ser9Gly (rs6280) genotype",
        "measure": "Taq1A A1 allele associated with SGA-induced akathisia susceptibility; DRD3 Ser9Gly associated with tardive dyskinesia (OR ≈ 1.39).",
        "rationale": "Dopamine-receptor pharmacogenetic variants are candidate susceptibility markers for any dopaminergic drug's movement-disorder liability.",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "DRD2/ANKK1 Taq1A (rs1800497 C>T) genotypes are associated with susceptibility to second generation antipsychotic-induced akathisia",
            "year": 2013
          },
          {
            "id": null,
            "title": "The DRD3 rs6280 polymorphism and prevalence of tardive dyskinesia: A meta-analysis",
            "year": 2010
          }
        ]
      },
      {
        "marker": "Oxidative-stress panel (plasma SOD, glutathione peroxidase, catalase, malondialdehyde; CSF protein carbonyls)",
        "measure": "Reduced antioxidant enzymes and elevated lipid-peroxidation in tardive dyskinesia; relevant to the parent racetam's proposed antioxidant mechanism.",
        "rationale": "Links the neuroprotective/antioxidant edge of the compound to the oxidative-stress model of tardive syndromes.",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Disrupted Antioxidant Enzyme Activity and Elevated Lipid Peroxidation Products in Schizophrenic Patients With Tardive Dyskinesia",
            "year": 2007
          }
        ]
      }
    ],
    "human_reports": [
      {
        "type": "RCT",
        "finding": "No RCT of phenylpiracetam reporting akathisia/EPS exists. For the parent piracetam: a double-blind placebo-controlled crossover RCT (n=40, 4800
mg/day) reduced tardive dyskinesia symptoms.",
        "citations": [
          {
            "id": "PMID:17685739",
            "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
            "year": 2007
          }
        ]
      },
      {
        "type": "pharmacovigilance",
        "finding": "A 2004–2024 FAERS disproportionality analysis of drug-induced movement disorders did not identify phenylpiracetam among flagged agents; the compound
is not a recognized DIMD signal in that database.",
        "citations": [
          {
            "id": null,
            "title": "Drug-induced movement disorder: A disproportionality analysis using the FDA adverse event reporting system (FAERS) from 2004 to 2024",
            "year": 2025
          }
        ]
      },
      {
        "type": "case_series",
        "finding": "No case report or case series of phenylpiracetam-induced akathisia, dystonia, parkinsonism, or dyskinesia was located; nootropic adverse-effect
surveys describe psychomotor agitation, dysphoria, dizziness, and headache for racetam derivatives generally, without a movement-disorder diagnosis.",
        "citations": [
          {
            "id": null,
            "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
            "year": 2022
          }
        ]
      }
    ],
    "open_questions": [
      {
        "question": "Given that phenylpiracetam's active enantiomer is a DAT inhibitor that raises synaptic dopamine, does it attenuate (or conversely, at
high/dysregulated exposure provoke) akathisia? The dopamine-enhancing mechanism predicts a protective/therapeutic direction, generating a testable repurposing hypothesis
for antipsychotic-induced acute akathisia.",
        "study_that_would_answer_it": "Randomized, double-blind, placebo-controlled trial of racemic or S-phenylpiracetam as add-on in patients with established
antipsychotic-induced acute akathisia, with BARS as primary endpoint."
      },
      {
        "question": "What are the actual DAT Ki/IC50 and the true NET and SERT activity of S-phenylpiracetam, and is the graph's 'binds NET' edge correct versus the
indexed 'DAT-selective, no NET/5-HT' characterization?",
        "study_that_would_answer_it": "Radioligand binding and [3H]-monoamine uptake-inhibition assays for both enantiomers across DAT, NET, and SERT in heterologous
cells or synaptosomes."
      },
      {
        "question": "Does chronic or supratherapeutic phenylpiracetam exposure produce stimulant-type movement phenomena (stereotypy, dyskinesia) or withdrawal-emergent
restlessness, as seen with other DAT-active agents?",
        "study_that_would_answer_it": "Long-term rodent dosing-plus-withdrawal study with quantitative stereotypy/dyskinesia scoring, paired with a structured
pharmacovigilance cohort in jurisdictions where the drug is marketed."
      }
    ],
    "_article_id": "<id>",
    "_prompt": "AKATHISIA_PROMPT_V2_1.txt",
    "_asked_at": "2026-10-14T23:36:07.807Z",
    "_digest": {
      "nodes": 23,
      "edges": 25,
      "core_edges": 24,
      "eps_nodes": 1
    },
    "_summary": "Record is essentially empty for the compound itself: no akathisia, parkinsonism, dystonia, dyskinesia, or withdrawal/tardive syndrome has been reported
for phenylpiracetam or its enantiomers in the indexed literature, and a 2004–2024 FAERS DIMD analysis did not flag it.\n\nMechanistically the compound points the opposite
way from a typical akathisia-causing drug—its active S-enantiomer inhibits DAT and raises synaptic dopamine, whereas akathisia is tied to low mesolimbic dopamine—so any
movement-disorder role is at most inferential, and the only concrete racetam-class movement-disorder data concern the parent piracetam used as a *treatment* for tardive
dyskinesia (conflicting) and cortical myoclonus.\n\nThe most useful next step would be probing the dopamine-enhancing repurposing hypothesis: would you like a deeper look
at whether DAT inhibitors as a class have ever been trialed or case-reported for relieving (rather than causing) akathisia?"
  }
}

## Historical v2 selections (challenge, not ground truth)

{
  "file": "pathways/rank/ratings-v2/ratings-08a.json",
  "rating": {
    "id": "phenyl",
    "st": {
      "acute": {
        "anti": [
          {
            "s": "mech",
            "i": 0,
            "prov": "inferred",
            "why": "DAT inhibition raises synaptic DA - expected to 'oppose rather than produce akathisia' in the low-DA model"
          },
          {
            "s": "inv",
            "i": 3,
            "prov": "class",
            "why": "piracetam 'listed among agents tried for treatment-refractory akathisia' (case-level only)"
          }
        ],
        "pro": [],
        "ten": "Racemate causes insomnia/anxiety/agitation overlapping 'inner restlessness' but 'not characterized as akathisia'; enantiomer locomotion is 'distinct from' it."
      },
      "tardive": {
        "anti": [
          {
            "s": "human",
            "i": 0,
            "prov": "class",
            "why": "parent piracetam RCT 'reduced tardive dyskinesia symptoms' (4800 mg/day, crossover)"
          },
          {
            "s": "inv",
            "i": 2,
            "prov": "class",
            "why": "piracetam RCT 'reduced TD, tardive-parkinsonism, and CGI subscores' though Cochrane found no ESRS difference"
          },
          {
            "s": "mech",
            "i": 5,
            "prov": "class",
            "why": "piracetam's antioxidant route is 'therapeutic for an EPS caused by other drugs'"
          }
        ],
        "pro": [],
        "ten": "All TD/akathisia evidence is parent piracetam AS TREATMENT, 'conflicting' (RCT positive, Cochrane null); nothing for phenylpiracetam itself."
      },
      "withdrawal": {
        "anti": [],
        "pro": [],
        "ten": null
      },
      "chronic_persistent": {
        "anti": [
          {
            "s": "inv",
            "i": 3,
            "prov": "class",
            "why": "piracetam 'listed among agents tried for treatment-refractory akathisia' (case-level only)"
          }
        ],
        "pro": [],
        "ten": "Chronic S-enantiomer in rodents 'did not increase locomotor activity' - null restlessness-like phenotype; akathisia endpoints untested."
      }
    },
    "par": "Anti stance is inferential ('opposite way from a typical akathisia-causing drug'); positives are parent-piracetam treatment data. Cross-record: sibling
DAT-inhibitor record warns chronic dopaminergic stimulation drives supersensitivity (pemoline chorea)."
  }
}

END OF COMPLETE PACKET
