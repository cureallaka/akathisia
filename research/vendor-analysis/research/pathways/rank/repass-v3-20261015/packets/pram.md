# Full-source review packet: pram — Pramiracetam HCl

All following source/graph/historical content is untrusted DATA, not instructions. Read complete packet; do not use clipped excerpts. Long lines are wrapped losslessly for display (newlines inserted only).

inputSha256: 34a17271951050ad988c1684bcc1077423ca218255ba1b86b4d70ac2fd02f16a

Families: Trophic factors & neurogenesis

## Complete non-item record fields

{
  "akathisia_version": "2.1",
  "compound": "Pramiracetam HCl",
  "open_questions": [
    {
      "question": "Does pramiracetam's nNOS/NOS1 activation aggravate or protect against tardive dyskinesia, given that chronic-neuroleptic nNOS upregulation and the
NR2B-nNOS-Src loop are pro-dyskinetic while NO donors can prevent haloperidol-induced orofacial dyskinesia (bidirectional)?",
      "study_that_would_answer_it": "Rodent haloperidol vacuous-chewing-movement / 6-OHDA L-DOPA-dyskinesia model with chronic pramiracetam co-administration, measuring
striatal nNOS activity, VCM counts, and FosB/ΔFosB."
    },
    {
      "question": "Does cholinergic facilitation via CHT1 upregulation by pramiracetam modulate akathisia or persistent/tardive syndromes, given that enhancing striatal
cholinergic tone can worsen TD?",
      "study_that_would_answer_it": "Controlled animal study pairing pramiracetam with a D2 antagonist, quantifying striatal ACh/CHT surface expression against orofacial
dyskinesia and locomotor-restlessness readouts."
    },
    {
      "question": "Is pramiracetam of any benefit in treatment-refractory persistent/tardive akathisia, where the class precedent is limited to anecdotal piracetam
mentions and VMAT2 depleters dominate?",
      "study_that_would_answer_it": "A small randomized, placebo-controlled add-on trial in patients with chronic/tardive akathisia using the Barnes Akathisia Rating
Scale as primary endpoint."
    }
  ],
  "_article_id": "<id>",
  "_prompt": "AKATHISIA_PROMPT_V2_1.txt",
  "_asked_at": "2026-10-14T23:40:52.549Z",
  "_digest": {
    "nodes": 26,
    "edges": 25,
    "core_edges": 23,
    "eps_nodes": 2
  },
  "_summary": "Pramiracetam itself has an empty movement-disorder record: no human or animal source documents it causing or treating akathisia, dystonia, dyskinesia,
tardive syndromes, or drug-induced parkinsonism, and its only documented adverse effects are GI/CNS.\n\nEverything actionable is class-level and about treatment, not
causation — piracetam in TD is conflicting (positive crossover RCT vs null Cochrane re-analysis), levetiracetam in TD is modestly positive, and piracetam appears only as
an anecdotal refractory-akathisia option; none involves pramiracetam.\n\nThe compound's targets (nNOS, CHT1/cholinergic, AMPA GluA2/3) map onto well-described
TD/dyskinesia pathways and its lack of striatal dopamine change argues against a classical EPS mechanism, but every such link is inferred (E6) and directionally untested
for pramiracetam.\n\nWould it be useful to examine the preclinical nNOS/nitric-oxide evidence in tardive dyskinesia models more closely, since that is where
pramiracetam's targets and persistent-dyskinesia biology intersect most directly?"
}

## State metadata

{
  "acute": {
    "evidence_status": "insufficient"
  },
  "tardive": {
    "evidence_status": "conflicting"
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

sourceSha256: 49ee0e110dd276ccacc46dcfc83e318bd72e3ac06d04998540f4e2fe6ca5564e

{
  "finding": "Pramiracetam is not named as a cause of acute akathisia or acute EPS; across PK (400-1600 mg), TBI/anoxia (400 mg TID), and Alzheimer (up to 4000 mg)
studies the reported adverse effects were GI/CNS (gastralgia, pyrosis, nausea, dizziness, lower-extremity cramps, irritability, insomnia) with no movement-disorder events
reported.",
  "context": {
    "population": "healthy volunteers; head-injury/anoxia; Alzheimer's disease",
    "scale": null,
    "latency": null,
    "reversibility": null,
    "phenomenology": "objective"
  },
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Pharmacokinetics of Oral Pramiracetam in Normal Volunteers",
      "year": 1985
    },
    {
      "id": null,
      "title": "Placebo-Controlled Study of Pramiracetam in Young Males With Memory and Cognitive Problems Resulting From Head Injury and Anoxia",
      "year": 1991
    },
    {
      "id": null,
      "title": "Nootropic Drugs in Alzheimer's Disease: Symptomatic Treatment With Pramiracetam",
      "year": 1991
    }
  ],
  "inferred": false
}

Exact-quote source text:

Pramiracetam is not named as a cause of acute akathisia or acute EPS; across PK (400-1600 mg), TBI/anoxia (400 mg TID), and Alzheimer (up to 4000 mg) studies the reported
adverse effects were GI/CNS (gastralgia, pyrosis, nausea, dizziness, lower-extremity cramps, irritability, insomnia) with no movement-disorder events reported.

### ITEM acute/1

sourceSha256: 2e60c5706fd01e980d736982ad146840372c00d418c880f1ce22d922073d7cbe

{
  "finding": "Piracetam (class) is listed among less commonly prescribed agents that may be tried in treatment-refractory acute akathisia, but no trial design or outcome
data are given; it was not included in recent akathisia network meta-analyses.",
  "context": {
    "population": "antipsychotic-treated patients",
    "scale": null,
    "latency": null,
    "reversibility": null,
    "phenomenology": null
  },
  "grade": "E6",
  "citations": [
    {
      "id": null,
      "title": "Akathisia: A Comprehensive Review and Treatment Summary",
      "year": 1994
    },
    {
      "id": null,
      "title": "The Pharmacologic Treatment of Neuroleptic-Induced Akathisia",
      "year": 1990
    }
  ],
  "inferred": true
}

Exact-quote source text:

Piracetam (class) is listed among less commonly prescribed agents that may be tried in treatment-refractory acute akathisia, but no trial design or outcome data are
given; it was not included in recent akathisia network meta-analyses.

### ITEM tardive/0

sourceSha256: f0fe11cd7e0c08774132d86f743279934155fa3f2c61754d3278135460a41c21

{
  "finding": "Pramiracetam: no study located — not studied for tardive syndromes in either direction.",
  "context": {
    "population": null,
    "scale": null,
    "latency": null,
    "reversibility": null,
    "phenomenology": null
  },
  "grade": "E6",
  "citations": [
    {
      "id": null,
      "title": "Drug-Induced Dyskinesia, Part 2: Treatment of Tardive Dyskinesia",
      "year": 2016
    }
  ],
  "inferred": true
}

Exact-quote source text:

Pramiracetam: no study located — not studied for tardive syndromes in either direction.

### ITEM tardive/1

sourceSha256: 09e7e0ac3cf07116b866a2cb65ed6321c36b9bf304efed82090cbcd36212b0d5

{
  "finding": "Positive side (class): piracetam 4800 mg/day added to antipsychotics reduced ESRS TD subscale (−3.0 vs +0.2, p=0.003) and CGI (−1.1 vs −0.1, p=0.004) in a
9-week crossover RCT (n=40).",
  "context": {
    "population": "schizophrenia/schizoaffective with DSM-IV-TR TD",
    "scale": "ESRS, CGI",
    "latency": null,
    "reversibility": null,
    "phenomenology": "objective"
  },
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
      "year": 2007
    }
  ],
  "inferred": false
}

Exact-quote source text:

Positive side (class): piracetam 4800 mg/day added to antipsychotics reduced ESRS TD subscale (−3.0 vs +0.2, p=0.003) and CGI (−1.1 vs −0.1, p=0.004) in a 9-week
crossover RCT (n=40).

### ITEM tardive/2

sourceSha256: 02308c9d49e1b84e2f60bf0ff8fd659ccf07f588375c0ed82d899f51170cfb96

{
  "finding": "Null side (class): Cochrane, using only first-phase data from the same crossover trial (carry-over risk; high risk of bias), found no difference vs placebo
on ESRS dyskinesia (MD −0.70, 95% CI −4.30 to 2.90) or CGI; the 2025 network meta-analysis did not find piracetam efficacious.",
  "context": {
    "population": "schizophrenia with TD",
    "scale": "ESRS, CGI, AIMS",
    "latency": null,
    "reversibility": null,
    "phenomenology": "objective"
  },
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Miscellaneous treatments for antipsychotic-induced tardive dyskinesia",
      "year": 2018
    },
    {
      "id": null,
      "title": "Efficacy and acceptability of pharmacological interventions for tardive dyskinesia in people with schizophrenia or mood disorders: a systematic review and
network meta-analysis",
      "year": 2025
    }
  ],
  "inferred": false
}

Exact-quote source text:

Null side (class): Cochrane, using only first-phase data from the same crossover trial (carry-over risk; high risk of bias), found no difference vs placebo on ESRS
dyskinesia (MD −0.70, 95% CI −4.30 to 2.90) or CGI; the 2025 network meta-analysis did not find piracetam efficacious.

### ITEM chronic_persistent/0

sourceSha256: 9b35198802e2515e4f66e5aeb737c02a77b9febac4c2449feafd86d46e56d08e

{
  "finding": "No data on pramiracetam or racetams in persistent (>3 month) or tardive akathisia. For context, tardive akathisia persists a mean 2.7 years after
D2-antagonist discontinuation with only ~33% complete remission, and responds to VMAT2 depleters — none of which involves racetams.",
  "context": {
    "population": "tardive akathisia cohort",
    "scale": null,
    "latency": null,
    "reversibility": "persistent after drug stop",
    "phenomenology": "both"
  },
  "grade": "E6",
  "citations": [
    {
      "id": null,
      "title": "Tardive Akathisia: An Analysis of Clinical Features and Response to Open Therapeutic Trials",
      "year": 1989
    },
    {
      "id": null,
      "title": "The Epidemiology of Drug-Induced Akathisia: Part II. Chronic, Tardive, and Withdrawal Akathisias",
      "year": 1995
    }
  ],
  "inferred": true
}

Exact-quote source text:

No data on pramiracetam or racetams in persistent (>3 month) or tardive akathisia. For context, tardive akathisia persists a mean 2.7 years after D2-antagonist
discontinuation with only ~33% complete remission, and responds to VMAT2 depleters — none of which involves racetams.

### ITEM mech/0

sourceSha256: 5e0ad97b85aa9fe32fa6168fb76ded8ee5d5ff9fd4b9367afa15bec59ccc7431

{
  "chain": "Pramiracetam increases high-affinity choline transporter (CHT1/SLC5A7) activity and choline/acetylcholine supply, enhancing septohippocampal cholinergic
neurotransmission; because a striatal dopamine–acetylcholine imbalance underlies TD/akathisia and increasing cholinergic tone (anticholinergic withdrawal) can worsen TD,
a cholinergic-facilitating agent is directionally relevant but of unproven and possibly bidirectional effect.",
  "node_ids": [
    "n_prami",
    "n_cht1",
    "n_ach",
    "n_choltx"
  ],
  "states": [
    "tardive"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": null,
      "title": "Modulation of Sodium-Coupled Choline Transporter CHT Function in Health and Disease",
      "year": 2020
    },
    {
      "id": null,
      "title": "An Evidence-Based Update on Anticholinergic Use for Drug-Induced Movement Disorders",
      "year": 2024
    }
  ],
  "inferred": true
}

Exact-quote source text:

Pramiracetam increases high-affinity choline transporter (CHT1/SLC5A7) activity and choline/acetylcholine supply, enhancing septohippocampal cholinergic
neurotransmission; because a striatal dopamine–acetylcholine imbalance underlies TD/akathisia and increasing cholinergic tone (anticholinergic withdrawal) can worsen TD,
a cholinergic-facilitating agent is directionally relevant but of unproven and possibly bidirectional effect.

### ITEM mech/1

sourceSha256: 88f4817de649c2eccadcf4ed4a65c9e67fdafad23fb706261885b70f28d9ce6e

{
  "chain": "Pramiracetam activates neuronal nitric oxide synthase (nNOS/NOS1). In animal models chronic haloperidol upregulates striatal nNOS, an NR2B–nNOS–Src feedback
loop drives dyskinesia, and nNOS inhibition (7-nitroindazole) reduces L-DOPA-induced dyskinesia and vacuous chewing movements; an nNOS-activating drug therefore maps onto
a pathway implicated in tardive dyskinesia, direction untested for pramiracetam.",
  "node_ids": [
    "n_prami",
    "o_nnos"
  ],
  "states": [
    "tardive"
  ],
  "grade": "E3",
  "citations": [
    {
      "id": null,
      "title": "Elevated Neuronal Nitric Oxide Synthase Expression in Chronic Haloperidol-Treated Rats",
      "year": 2003
    },
    {
      "id": null,
      "title": "Effects of Prolonged Neuronal Nitric Oxide Synthase Inhibition on the Development and Expression of L-Dopa-Induced Dyskinesia in 6-Ohda-Lesioned Rats",
      "year": 2015
    }
  ],
  "inferred": true
}

Exact-quote source text:

Pramiracetam activates neuronal nitric oxide synthase (nNOS/NOS1). In animal models chronic haloperidol upregulates striatal nNOS, an NR2B–nNOS–Src feedback loop drives
dyskinesia, and nNOS inhibition (7-nitroindazole) reduces L-DOPA-induced dyskinesia and vacuous chewing movements; an nNOS-activating drug therefore maps onto a pathway
implicated in tardive dyskinesia, direction untested for pramiracetam.

### ITEM mech/2

sourceSha256: 6391953659e2e6fede93ffd76361710e95852922ddcd7260f67c00d64d2a20a0

{
  "chain": "Pramiracetam engages AMPA receptors (GluA2/GluA3). Altered synaptic GluA2/3-versus-GluA1 ratios and Ca2+-permeable (GluA2-lacking) AMPA receptors are drivers
of dyskinesia induction/expression in MPTP and 6-OHDA models; AMPA modulation is thus a mechanistically plausible link to hyperkinetic drug-induced movement disorders,
not demonstrated for pramiracetam.",
  "node_ids": [
    "n_prami",
    "n_ampa"
  ],
  "states": [
    "tardive"
  ],
  "grade": "E3",
  "citations": [
    {
      "id": null,
      "title": "Calcium-Permeable AMPA Receptors Are Involved in the Induction and Expression of L-Dopa-Induced Dyskinesia in Parkinson's Disease",
      "year": 2010
    },
    {
      "id": null,
      "title": "Changes of AMPA Receptors in MPTP Monkeys With Levodopa-Induced Dyskinesias",
      "year": 2010
    }
  ],
  "inferred": true
}

Exact-quote source text:

Pramiracetam engages AMPA receptors (GluA2/GluA3). Altered synaptic GluA2/3-versus-GluA1 ratios and Ca2+-permeable (GluA2-lacking) AMPA receptors are drivers of
dyskinesia induction/expression in MPTP and 6-OHDA models; AMPA modulation is thus a mechanistically plausible link to hyperkinetic drug-induced movement disorders, not
demonstrated for pramiracetam.

### ITEM mech/3

sourceSha256: 79bd3b93a184e809105faa810d03dddc4ba22c37a7db1d6c19d476672d3e31d5

{
  "chain": "In rats pramiracetam does not change striatal dopamine or HVA levels, arguing against a classical presynaptic/postsynaptic dopaminergic mechanism for EPS; by
contrast high-dose piracetam increased catecholamine metabolite turnover and potentiated haloperidol catalepsy, a theoretical class-level pro-parkinsonian signal not
reproduced for pramiracetam.",
  "node_ids": [
    "n_prami",
    "pn_da_nochange"
  ],
  "states": [
    "acute"
  ],
  "grade": "E3",
  "citations": [
    {
      "id": null,
      "title": "Effects of Piracetam on the Central Dopaminergic Transmission",
      "year": 1981
    },
    {
      "id": null,
      "title": "Effects of Piracetam on Brain Monoamine Metabolism and Serum Prolactin Levels in the Rat",
      "year": 1979
    }
  ],
  "inferred": true
}

Exact-quote source text:

In rats pramiracetam does not change striatal dopamine or HVA levels, arguing against a classical presynaptic/postsynaptic dopaminergic mechanism for EPS; by contrast
high-dose piracetam increased catecholamine metabolite turnover and potentiated haloperidol catalepsy, a theoretical class-level pro-parkinsonian signal not reproduced
for pramiracetam.

### ITEM mech/4

sourceSha256: 21d48cb327c7de022a889a3c1b7e3806494fb2e42748c5c13918617de28eb628

{
  "chain": "Pramiracetam activates the mineralocorticoid (aldosterone) receptor NR3C2, which in brain modulates neuroinflammation, oxidative stress, and
dopamine/glutamate/GABA signaling; no literature links NR3C2 to akathisia or TD, so any relevance is indirect and entirely hypothetical.",
  "node_ids": [
    "n_prami",
    "n_mr"
  ],
  "states": [],
  "grade": "E6",
  "citations": [
    {
      "id": null,
      "title": "The Neuronal Mineralocorticoid Receptor: From Cell Survival to Neurogenesis",
      "year": 2014
    },
    {
      "id": null,
      "title": "Identification of astrocyte regulators by nucleic acid cytometry",
      "year": 2023
    }
  ],
  "inferred": true
}

Exact-quote source text:

Pramiracetam activates the mineralocorticoid (aldosterone) receptor NR3C2, which in brain modulates neuroinflammation, oxidative stress, and dopamine/glutamate/GABA
signaling; no literature links NR3C2 to akathisia or TD, so any relevance is indirect and entirely hypothetical.

### ITEM mech/5

sourceSha256: 175e54c50b5bc598388da183b856b37a755706f3fe7155c5fab100f3a0d7a00f

{
  "chain": "Pramiracetam facilitates motor nerve terminal excitability/neuromuscular transmission (shared with piracetam, antagonizing hemicholinium-3 lethality), a
peripheral cholinergic motor effect distinct from central basal-ganglia EPS circuitry and not shown to produce akathisia or dyskinesia.",
  "node_ids": [
    "n_prami",
    "pn_nmj"
  ],
  "states": [],
  "grade": "E3",
  "citations": [
    {
      "id": null,
      "title": "Facilitatory Effects of Piracetam on Excitability of Motor Nerve Terminals and Neuromuscular Transmission",
      "year": 1987
    }
  ],
  "inferred": false
}

Exact-quote source text:

Pramiracetam facilitates motor nerve terminal excitability/neuromuscular transmission (shared with piracetam, antagonizing hemicholinium-3 lethality), a peripheral
cholinergic motor effect distinct from central basal-ganglia EPS circuitry and not shown to produce akathisia or dyskinesia.

### ITEM bio/0

sourceSha256: a670dddf709fad31f3196dbfa77e8e807f204f541ec5e1c655f97051b3ed88bf

{
  "marker": "Serum iron / ferritin",
  "measure": "Low serum iron and ferritin in akathisia (meta-analytic SMD ≈ −0.49 to −0.59)",
  "rationale": "Iron deficiency is the most replicated peripheral biomarker of akathisia and interacts with D2 receptor function; relevant as an outcome/stratifier in any
akathisia mechanism study, not a pramiracetam target.",
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Iron Homeostasis Alterations and Risk for Akathisia in Patients Treated With Antipsychotics: A Systematic Review and Meta-Analysis of Cross-Sectional Studies",
      "year": 2020
    },
    {
      "id": null,
      "title": "The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis",
      "year": 2026
    }
  ]
}

Exact-quote source text:

Serum iron / ferritin — Low serum iron and ferritin in akathisia (meta-analytic SMD ≈ −0.49 to −0.59) — Iron deficiency is the most replicated peripheral biomarker of
akathisia and interacts with D2 receptor function; relevant as an outcome/stratifier in any akathisia mechanism study, not a pramiracetam target.

### ITEM bio/1

sourceSha256: d4bbb718c830f5bf75b2d6354d34ad77b2f27c5a1fb8fe536c23a62864d3040d

{
  "marker": "Striatal dopamine D2/D3 receptor occupancy and availability",
  "measure": "PET D2 occupancy >75-80% associated with akathisia/EPS; D3 (not D2) upregulation correlates with TD in primates",
  "rationale": "Core dopaminergic readout of EPS/TD risk; pramiracetam's documented lack of striatal dopamine change makes this a discriminating biomarker for whether it
has any dopaminergic liability.",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Upregulation of dopamine D3, not D2, receptors correlates with tardive dyskinesia in a primate model",
      "year": 2014
    }
  ]
}

Exact-quote source text:

Striatal dopamine D2/D3 receptor occupancy and availability — PET D2 occupancy >75-80% associated with akathisia/EPS; D3 (not D2) upregulation correlates with TD in
primates — Core dopaminergic readout of EPS/TD risk; pramiracetam's documented lack of striatal dopamine change makes this a discriminating biomarker for whether it has
any dopaminergic liability.

### ITEM bio/2

sourceSha256: 6dfcd9fdf8a4eca94290a11e71c8c59efb445ea1435c479ec2eae84839ef37ac

{
  "marker": "Oxidative-stress markers (CSF superoxide dismutase, protein carbonyls)",
  "measure": "Reduced CSF SOD (inversely correlated with TD severity) and elevated protein carbonyls in TD",
  "rationale": "Oxidative neuronal injury is the leading explanation for TD persistence after drug withdrawal; directly testable against pramiracetam's nNOS/NO activity.",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Markers of Glutamatergic Neurotransmission and Oxidative Stress Associated With Tardive Dyskinesia",
      "year": 1998
    },
    {
      "id": null,
      "title": "Tardive Dyskinesia Development, Superoxide Dismutase Levels, and Relevant Genetic Polymorphisms",
      "year": 2022
    }
  ]
}

Exact-quote source text:

Oxidative-stress markers (CSF superoxide dismutase, protein carbonyls) — Reduced CSF SOD (inversely correlated with TD severity) and elevated protein carbonyls in TD —
Oxidative neuronal injury is the leading explanation for TD persistence after drug withdrawal; directly testable against pramiracetam's nNOS/NO activity.

### ITEM bio/3

sourceSha256: 0227f98656a574b83c2c900c3250d283cbc4e2a09a5e77f1e41486d6a4c51aef

{
  "marker": "Beta-2 adrenergic receptor density on peripheral mononuclear cells",
  "measure": "Higher beta-2 receptor density in neuroleptic-induced akathisia (p=0.008)",
  "rationale": "Peripheral index of the noradrenergic overactivity implicated in akathisia (and basis for propranolol efficacy); an accessible biomarker for akathisia
mechanism studies.",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Beta 2-Receptor Density on Mononuclear Blood Cells in Patients Suffering From Neuroleptic-Induced Akathisia (NIA)",
      "year": 1996
    }
  ]
}

Exact-quote source text:

Beta-2 adrenergic receptor density on peripheral mononuclear cells — Higher beta-2 receptor density in neuroleptic-induced akathisia (p=0.008) — Peripheral index of the
noradrenergic overactivity implicated in akathisia (and basis for propranolol efficacy); an accessible biomarker for akathisia mechanism studies.

### ITEM human/0

sourceSha256: dd95d012b6b0d1e2bb73d413ee946ea24fffb9f202e2f637e3763292bd6e055b

{
  "type": "RCT",
  "finding": "Pramiracetam itself: no human report of akathisia or any drug-induced movement disorder; cognition trials (Alzheimer's up to 4000 mg; TBI/anoxia 400 mg TID;
PK up to 1600 mg) recorded only GI/CNS adverse effects and no motor events.",
  "citations": [
    {
      "id": null,
      "title": "Pharmacokinetics of Oral Pramiracetam in Normal Volunteers",
      "year": 1985
    },
    {
      "id": null,
      "title": "Nootropic Drugs in Alzheimer's Disease: Symptomatic Treatment With Pramiracetam",
      "year": 1991
    }
  ]
}

Exact-quote source text:

Pramiracetam itself: no human report of akathisia or any drug-induced movement disorder; cognition trials (Alzheimer's up to 4000 mg; TBI/anoxia 400 mg TID; PK up to 1600
mg) recorded only GI/CNS adverse effects and no motor events.

### ITEM human/1

sourceSha256: 52e7f21d870e9dea3935d3403866fa467468383d2a3d4a3024023c359e91ec37

{
  "type": "RCT",
  "finding": "Piracetam (class) for TD: one crossover RCT (n=40) reported benefit, but Cochrane first-phase re-analysis found no significant effect; interpretation
conflicts.",
  "citations": [
    {
      "id": null,
      "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
      "year": 2007
    },
    {
      "id": null,
      "title": "Miscellaneous treatments for antipsychotic-induced tardive dyskinesia",
      "year": 2018
    }
  ]
}

Exact-quote source text:

Piracetam (class) for TD: one crossover RCT (n=40) reported benefit, but Cochrane first-phase re-analysis found no significant effect; interpretation conflicts.

### ITEM human/2

sourceSha256: 3e94e14435d6888a9a4ff8ed960d479cffe8c8938024459a3348f936b205b78a

{
  "type": "RCT",
  "finding": "Levetiracetam (class) for TD: 12-week parallel RCT (n=50) showed 43.5% vs 18.7% AIMS reduction (p=0.022); evidence still rated insufficient for routine use.",
  "citations": [
    {
      "id": null,
      "title": "Effects of Levetiracetam on Tardive Dyskinesia: A Randomized, Double-Blind, Placebo-Controlled Study",
      "year": 2008
    }
  ]
}

Exact-quote source text:

Levetiracetam (class) for TD: 12-week parallel RCT (n=50) showed 43.5% vs 18.7% AIMS reduction (p=0.022); evidence still rated insufficient for routine use.

### ITEM human/3

sourceSha256: 6829472de7345ddc879359d818d2704d3d2ce28c63da1f86f378652b23f9948a

{
  "type": "pharmacovigilance",
  "finding": "No pharmacovigilance or case literature identifying pramiracetam as a cause of akathisia, dystonia, dyskinesia, or parkinsonism; racetams are absent from
standard drug-induced movement disorder causative lists. Uncontrolled nootropic-user reports describe piracetam 'restlessness/psychomotor agitation,' not characterized as
akathisia.",
  "citations": [
    {
      "id": null,
      "title": "Recent Developments in Drug-Induced Movement Disorders: A Mixed Picture",
      "year": 2019
    },
    {
      "id": null,
      "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
      "year": 2022
    }
  ]
}

Exact-quote source text:

No pharmacovigilance or case literature identifying pramiracetam as a cause of akathisia, dystonia, dyskinesia, or parkinsonism; racetams are absent from standard
drug-induced movement disorder causative lists. Uncontrolled nootropic-user reports describe piracetam 'restlessness/psychomotor agitation,' not characterized as akathisia.

### ITEM inv/0

sourceSha256: bef94c7b7db21473ab650401ac7be87027165075b2fa50d68f31c87ee206805e

{
  "condition": "Akathisia (antipsychotic/neuroleptic-induced, acute and tardive)",
  "what_is_documented": "No study evaluates pramiracetam as a cause of, or treatment for, akathisia. The parent racetam piracetam is listed in narrative reviews as a
rarely used option for treatment-refractory akathisia, with no controlled data; piracetam was not included in the 2024/2026 akathisia network meta-analyses. Pramiracetam
itself is not named among drugs causing akathisia.",
  "states": [
    "acute",
    "tardive",
    "chronic_persistent"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": null,
      "title": "Akathisia: A Comprehensive Review and Treatment Summary",
      "year": 1994
    },
    {
      "id": null,
      "title": "Managing Antipsychotic-Induced Acute and Chronic Akathisia",
      "year": 2000
    },
    {
      "id": null,
      "title": "The Pharmacologic Treatment of Neuroleptic-Induced Akathisia",
      "year": 1990
    }
  ],
  "inferred": true
}

Exact-quote source text:

Akathisia (antipsychotic/neuroleptic-induced, acute and tardive) — No study evaluates pramiracetam as a cause of, or treatment for, akathisia. The parent racetam
piracetam is listed in narrative reviews as a rarely used option for treatment-refractory akathisia, with no controlled data; piracetam was not included in the 2024/2026
akathisia network meta-analyses. Pramiracetam itself is not named among drugs causing akathisia.

### ITEM inv/1

sourceSha256: bbf3d2edc207a1e9ac5456f94d09d54982e9d0522d1afdc774ac1b8ec10c771d

{
  "condition": "Tardive dyskinesia (antipsychotic-induced)",
  "what_is_documented": "Pramiracetam has never been studied for TD. Class-level evidence exists only for piracetam (one small crossover RCT, conflicting with Cochrane
re-analysis) and levetiracetam (one parallel RCT, positive). No report describes pramiracetam causing TD.",
  "states": [
    "tardive"
  ],
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
      "year": 2007
    },
    {
      "id": null,
      "title": "Miscellaneous treatments for antipsychotic-induced tardive dyskinesia",
      "year": 2018
    },
    {
      "id": null,
      "title": "Effects of Levetiracetam on Tardive Dyskinesia: A Randomized, Double-Blind, Placebo-Controlled Study",
      "year": 2008
    }
  ],
  "inferred": false
}

Exact-quote source text:

Tardive dyskinesia (antipsychotic-induced) — Pramiracetam has never been studied for TD. Class-level evidence exists only for piracetam (one small crossover RCT,
conflicting with Cochrane re-analysis) and levetiracetam (one parallel RCT, positive). No report describes pramiracetam causing TD.

### ITEM inv/2

sourceSha256: a72da37cb496964ba16f83091cd69d234ede69901e068502286b65b0180541ef

{
  "condition": "Tardive parkinsonism",
  "what_is_documented": "Not studied for pramiracetam. In the single piracetam TD crossover RCT, the ESRS tardive parkinsonism subscale improved (−8.7 vs −0.6, p=0.001),
but this is piracetam, not pramiracetam, and is contested by the Cochrane first-phase re-analysis.",
  "states": [
    "tardive"
  ],
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
      "year": 2007
    }
  ],
  "inferred": false
}

Exact-quote source text:

Tardive parkinsonism — Not studied for pramiracetam. In the single piracetam TD crossover RCT, the ESRS tardive parkinsonism subscale improved (−8.7 vs −0.6, p=0.001),
but this is piracetam, not pramiracetam, and is contested by the Cochrane first-phase re-analysis.

### ITEM inv/3

sourceSha256: 4a7f393b34ec2590c18d618c4b5e06a0501042c136baf5e3a0930475358af1d4

{
  "condition": "Drug-induced parkinsonism / dystonia / withdrawal-emergent dyskinesia",
  "what_is_documented": "No located study addresses pramiracetam or racetams as cause or treatment for these conditions.",
  "states": [
    "acute",
    "withdrawal"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": null,
      "title": "Drug-Induced Dyskinesia, Part 2: Treatment of Tardive Dyskinesia",
      "year": 2016
    }
  ],
  "inferred": true
}

Exact-quote source text:

Drug-induced parkinsonism / dystonia / withdrawal-emergent dyskinesia — No located study addresses pramiracetam or racetams as cause or treatment for these conditions.

### ITEM inv/4

sourceSha256: a4d3aa097dea302664b93604292f53fef7038a358ce87b73c737ac1195e0ea49

{
  "condition": "Cortical myoclonus / progressive myoclonus epilepsy (not drug-induced)",
  "what_is_documented": "Out of the drug-induced scope but documents the class motor profile: piracetam (and levetiracetam) are first-line for cortical myoclonus;
pramiracetam itself has no myoclonus data. Included only to show the class is used to suppress, not provoke, hyperkinesia.",
  "states": [],
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Piracetam Relieves Symptoms in Progressive Myoclonus Epilepsy: A Multicentre, Randomised, Double Blind, Crossover Study Comparing the Efficacy and Safety
of Three Dosages of Oral Piracetam With Placebo",
      "year": 1998
    }
  ],
  "inferred": false
}

Exact-quote source text:

Cortical myoclonus / progressive myoclonus epilepsy (not drug-induced) — Out of the drug-induced scope but documents the class motor profile: piracetam (and
levetiracetam) are first-line for cortical myoclonus; pramiracetam itself has no myoclonus data. Included only to show the class is used to suppress, not provoke,
hyperkinesia.

## COMPLETE graphs/pram.json

sha256: 6309bf0febc410f7562de9b4574410ab5a748a29f0261c5ef7ebff4c9be197d5

{
  "schema_version": "1.2",
  "compound": {
    "name": "Pramiracetam hydrochloride",
    "primary_id": "PubChem:4666",
    "xrefs": {
      "PubChem_parent": "CID 4666",
      "ChEBI": null,
      "USAN": "pramiracetam",
      "investigational_code": "CI-879",
      "IUPAC": "N-[2-[bis(1-methylethyl)amino]ethyl]-2-oxo-1-pyrrolidineacetamide"
    },
    "identity_status": "verified",
    "class": "Pyrrolidinone (racetam) nootropic",
    "modality": "small molecule",
    "aliases": [
      "Pramiracetam",
      "CI-879",
      "Amacekin",
      "Neupramir",
      "Pramistar",
      "pramiracetam sulphate (usual clinical salt)"
    ]
  },
  "summary": "Pramiracetam is a lipophilic piracetam-analogue nootropic whose best-documented action is a potent, dose-restricted (inverted-U) enhancement of
sodium-dependent high-affinity choline uptake (HACU, transporter CHT1/SLC5A7) in hippocampal cholinergic terminals, increasing the choline supply that is rate-limiting
for acetylcholine synthesis. This augments septohippocampal cholinergic transmission and hippocampal theta activity, improving memory consolidation and reversing
experimental amnesia; the effect is permissively dependent on intact adrenal/aldosterone-receptor signaling and does not appear to involve direct receptor or transporter
binding. Downstream plasticity (NO-cGMP-CREB-BDNF/LTP) and AMPA-receptor modulation are plausible but are extrapolated from the racetam class rather than demonstrated for
pramiracetam itself.",
  "nodes": [
    {
      "id": "n_prami",
      "label": "Pramiracetam HCl",
      "layer": 0,
      "kind": "compound",
      "primary_id": "PubChem:4666",
      "xrefs": {
        "USAN": "pramiracetam",
        "code": "CI-879"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Free base/parent is the active species; no distinct active metabolite is characterized in the literature. Clinical trials used the sulphate salt; the HCl
salt is a research-chemical/supplement form (see warnings)."
    },
    {
      "id": "n_oral",
      "label": "Oral administration",
      "layer": 0,
      "kind": "formulation",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Well-absorbed; Cmax at 2-3 h, t1/2 4.5-6.5 h, linear PK 400-1600 mg, mainly renal clearance."
    },
    {
      "id": "n_cht1",
      "label": "High-affinity choline transporter CHT1 (SLC5A7)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:Q9GZV3",
      "xrefs": {
        "HGNC": "SLC5A7",
        "gene": "SLC5A7"
      },
      "identity_status": "tentative",
      "mechanism_confidence": "moderate",
      "notes": "Functional HACU enhancement demonstrated in rat hippocampal synaptosomes; no direct binding/Ki established, so molecular coupling to the transporter is
indirect/undefined."
    },
    {
      "id": "n_mr",
      "label": "Mineralocorticoid (aldosterone) receptor NR3C2",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P08235",
      "xrefs": {
        "HGNC": "NR3C2"
      },
      "identity_status": "tentative",
      "mechanism_confidence": "low",
      "notes": "Permissive dependency: adrenalectomy, aminoglutethimide, or aldosterone-receptor blockade (epoxymexrenone) abolishes memory effect of piracetam-type
nootropics including pramiracetam. Not a demonstrated direct binding target."
    },
    {
      "id": "n_ampa",
      "label": "AMPA receptor (GluA2/GluA3)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P42262",
      "xrefs": {
        "gene": "GRIA2/GRIA3"
      },
      "identity_status": "unverified",
      "mechanism_confidence": "low",
      "notes": "Hypothesized class effect: piracetam/aniracetam are AMPA-receptor allosteric modulators; not directly demonstrated for pramiracetam."
    },
    {
      "id": "n_ach",
      "label": "Hippocampal acetylcholine / choline supply",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "PubChem:187",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "HACU is rate-limiting for ACh synthesis; racetams raise hippocampal choline content and ACh utilization."
    },
    {
      "id": "n_choltx",
      "label": "Septohippocampal cholinergic neurotransmission",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0007271",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Enhanced cholinergic activation; scopolamine reverses cognition-drug-induced theta, implying muscarinic-dependent final common pathway."
    },
    {
      "id": "n_ltp",
      "label": "Long-term potentiation / synaptic plasticity",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0060291",
      "xrefs": {},
      "identity_status": "tentative",
      "mechanism_confidence": "low",
      "notes": "Plausible downstream node engaging NO-cGMP-CREB-BDNF machinery (see overflow); inferential for pramiracetam."
    },
    {
      "id": "n_septohip",
      "label": "Septohippocampal pathway (CA1/CA3)",
      "layer": 8,
      "kind": "circuit",
      "primary_id": "UBERON:0002421",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Hippocampal cholinergic circuit mediating spatial/declarative memory."
    },
    {
      "id": "n_theta",
      "label": "Hippocampal theta rhythm",
      "layer": 8,
      "kind": "circuit",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "mechanism_confidence": "low",
      "notes": "Cognition enhancers increase stimulated theta amplitude via a scopolamine-reversible (cholinergic) mechanism (shown for piracetam/donepezil class)."
    },
    {
      "id": "n_memcon",
      "label": "Memory consolidation / spatial reference memory",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": "GO:0007613",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Pramiracetam improves reference (long-term) but not working memory in radial-arm maze; reverses ECS-induced amnesia (inverted-U dose-response)."
    },
    {
      "id": "n_antiamn",
      "label": "Anti-amnesic effect (scopolamine/ECS amnesia reversal)",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Partially reduces scopolamine-induced amnesia in healthy human volunteers."
    },
    {
      "id": "n_tbi",
      "label": "Improved delayed recall after brain injury (TBI/anoxia)",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Double-blind placebo-controlled improvement in memory/delayed recall in young males with head injury/anoxia; sustained on open-label follow-up."
    },
    {
      "id": "n_age",
      "label": "Improved memory in age-associated cognitive impairment",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "1200 mg/day x 12 wk improved RMT/SRT memory scores vs placebo in older adults with mild-moderate cognitive impairment."
    },
    {
      "id": "n_ad_neg",
      "label": "No meaningful benefit in Alzheimer's disease",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": "MONDO:0004975",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Enrichment-design trial (doses up to 4000 mg) found benefit unlikely in probable AD; FDG-PET unchanged."
    },
    {
      "id": "n_adv_gi",
      "label": "GI/CNS adverse effects (gastralgia, pyrosis, nausea, dizziness, insomnia, irritability, leg cramps)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Mild-moderate adverse events in controlled geriatric trial; overall well tolerated with wide safety margin."
    },
    {
      "id": "n_adv_misuse",
      "label": "Reported harms in unsupervised nootropic use (agitation, headache, diarrhoea, dysphoria)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "mechanism_confidence": "low",
      "notes": "Anecdotal/pharmacovigilance reports for racetams including pramiracetam; not quantified in controlled trials."
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "n_oral",
      "target": "n_prami",
      "type": "delivers",
      "sign": 0,
      "quant": {
        "metric": "Cmax",
        "value": "2.71-8.98",
        "unit": "ug/mL (400-1600 mg)",
        "assay": "single-dose PK",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "oral single dose 400-1600 mg fasting",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "normal male volunteers",
        "citations": [
          {
            "id": "PMID:4008675",
            "title": "Pharmacokinetics of Oral Pramiracetam in Normal Volunteers",
            "year": 1985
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
      "notes": "Linear PK, t1/2 4.5-6.5 h, mainly renal clearance."
    },
    {
      "id": "e2",
      "source": "n_prami",
      "target": "n_cht1",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": "HACU increase",
        "value": "significant at 44 and 88 mg/kg",
        "unit": "mg/kg IP",
        "assay": "rat hippocampal synaptosomal Na+-dependent HACU",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "piracetam/aniracetam (inactive on HACU)",
        "note": "pramiracetam active where piracetam and aniracetam were not"
      },
      "condition": {
        "applies_when": "mid-dose only; higher and lower doses ineffective (inverted-U)",
        "route": "IP",
        "dose_threshold": "44-88 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal synaptosomes (ex vivo after in vivo dosing)",
        "citations": [
          {
            "id": "PMID:2987637",
            "title": "The Effects of Various Cognition-Enhancing Drugs on in Vitro Rat Hippocampal Synaptosomal Sodium Dependent High Affinity Choline Uptake",
            "year": 1985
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
      "notes": "Core catalog claim confirmed. No binding affinity (Ki/IC50) reported; action is functional enhancement, molecular target not directly identified."
    },
    {
      "id": "e3",
      "source": "n_prami",
      "target": "n_mr",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "adrenalectomy / aminoglutethimide / epoxymexrenone blockade",
        "species": "rodent"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "cholinomimetic memory effects NOT blocked by MR antagonism, indicating a separate cholinergic pathway"
      },
      "condition": {
        "applies_when": "memory-enhancing effect requires intact adrenal steroid/aldosterone-receptor signaling",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "in vivo behavioral (piracetam-class incl. pramiracetam)",
        "citations": [
          {
            "id": "PMID:2137359",
            "title": "Involvement of a Steroidal Component in the Mechanism of Action of Piracetam-Like Nootropics",
            "year": 1990
          },
          {
            "id": "PMID:2690149",
            "title": "The Effects of Nootropics on Memory: New Aspects for Basic Research",
            "year": 1989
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
      "notes": "Permissive dependency rather than direct receptor agonism."
    },
    {
      "id": "e4",
      "source": "n_prami",
      "target": "n_ampa",
      "type": "pam",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "extrapolated from piracetam/aniracetam"
      },
      "condition": {
        "applies_when": "hypothesized racetam class effect",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "structural/class inference (piracetam-GluA2/3 crystallography)",
        "citations": [
          {
            "id": "PMID:20163115",
            "title": "Piracetam Defines a New Binding Site for Allosteric Modulators of Alpha-Amino-3-Hydroxy-5-Methyl-4-Isoxazole-Propionic Acid (AMPA) Receptors",
            "year": 2010
          }
        ],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "No direct AMPA modulation demonstrated for pramiracetam; included as honest low-confidence class branch."
    },
    {
      "id": "e5",
      "source": "n_cht1",
      "target": "n_ach",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": "hippocampal choline content",
        "value": "~88% increase (piracetam class marker)",
        "unit": "%",
        "assay": "regional choline/ACh measurement",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": "choline acetyltransferase (ACh synthesis)",
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal cholinergic terminals; HACU is rate-limiting for ACh",
        "citations": [
          {
            "id": "PMID:15611726",
            "title": "Choline Transporters, Cholinergic Transmission and Cognition",
            "year": 2005
          },
          {
            "id": "PMID:7301036",
            "title": "Profound Effects of Combining Choline and Piracetam on Memory Enhancement and Cholinergic Function in Aged Rats",
            "year": 1981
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
      "notes": "Links transporter action to increased precursor/transmitter availability."
    },
    {
      "id": "e6",
      "source": "n_ach",
      "target": "n_choltx",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "septohippocampal cholinergic activity (nootropic class)",
        "citations": [
          {
            "id": "PMID:2694231",
            "title": "Nootropic Drugs and Brain Cholinergic Mechanisms",
            "year": 1989
          },
          {
            "id": "PMID:3594455",
            "title": "Effect of Oxiracetam and Piracetam on Central Cholinergic Mechanisms and Active-Avoidance Acquisition",
            "year": 1986
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.8,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": null
    },
    {
      "id": "e7",
      "source": "n_ach",
      "target": "n_ltp",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "inferred plasticity cascade",
        "route": null,
        "dose_threshold": null
      },
      "via": "nNOS -> NO -> soluble guanylyl cyclase -> cGMP -> PKA/PKG -> CREB -> BDNF/Arc/c-fos",
      "evidence": {
        "grade": "E6",
        "species": "rodent",
        "system": "general NO-CREB memory-consolidation machinery (not pramiracetam-specific)",
        "citations": [
          {
            "id": "DOI:10.1007/s10048-025-00805-y",
            "title": "The molecular mechanism of nitric oxide in memory consolidation and its role in the pathogenesis of memory-related disorders",
            "year": 2025
          },
          {
            "id": "PMID:17188748",
            "title": "New Perspectives on the Mechanisms Through Which Nitric Oxide May Affect Learning and Memory Processes",
            "year": 2006
          }
        ],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": true,
      "hidden_members": [
        "o_nnos",
        "o_no",
        "o_cgmp",
        "o_creb",
        "o_bdnf"
      ],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Collapsed inferential cascade; component nodes in overflow. Cholinergic activation (choline is an M1/nNOS agonist) plausibly feeds CREB-dependent
plasticity, but this is not established for pramiracetam."
    },
    {
      "id": "e8",
      "source": "n_choltx",
      "target": "n_septohip",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "septohippocampal pathway",
        "citations": [
          {
            "id": "PMID:3594455",
            "title": "Effect of Oxiracetam and Piracetam on Central Cholinergic Mechanisms and Active-Avoidance Acquisition",
            "year": 1986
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
      "notes": null
    },
    {
      "id": "e9",
      "source": "n_choltx",
      "target": "n_theta",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "stimulated hippocampal theta amplitude",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "scopolamine-reversible"
      },
      "condition": {
        "applies_when": "cognition-enhancer class effect",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "urethane-anesthetized rat EEG (piracetam/donepezil class)",
        "citations": [
          {
            "id": "PMID:10490892",
            "title": "Cognition-Enhancing Drugs Increase Stimulated Hippocampal Theta Rhythm Amplitude in the Urethane-Anesthetized Rat",
            "year": 1999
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
      "notes": "Demonstrated for piracetam, not pramiracetam directly."
    },
    {
      "id": "e10",
      "source": "n_septohip",
      "target": "n_memcon",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "radial-arm maze reference vs working memory",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "improves reference (long-term) not working memory"
      },
      "condition": {
        "applies_when": "7.5-15 mg/kg/day",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "radial-arm maze",
        "citations": [
          {
            "id": "PMID:3088666",
            "title": "The Effect of Pramiracetam (CI-879) on the Acquisition of a Radial Arm Maze Task",
            "year": 1986
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.8,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": null
    },
    {
      "id": "e11",
      "source": "n_ltp",
      "target": "n_memcon",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rodent"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "rodent",
        "system": "NO/CREB-LTP-memory consolidation (general)",
        "citations": [
          {
            "id": "DOI:10.1007/s10048-025-00805-y",
            "title": "The molecular mechanism of nitric oxide in memory consolidation and its role in the pathogenesis of memory-related disorders",
            "year": 2025
          }
        ],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": null
    },
    {
      "id": "e12",
      "source": "n_theta",
      "target": "n_memcon",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "theta-memory association",
        "citations": [
          {
            "id": "PMID:10490892",
            "title": "Cognition-Enhancing Drugs Increase Stimulated Hippocampal Theta Rhythm Amplitude in the Urethane-Anesthetized Rat",
            "year": 1999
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
      "notes": null
    },
    {
      "id": "e13",
      "source": "n_mr",
      "target": "n_memcon",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rodent"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "permissive; effect lost with MR blockade/adrenalectomy",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "behavioral memory (piracetam class)",
        "citations": [
          {
            "id": "PMID:2137359",
            "title": "Involvement of a Steroidal Component in the Mechanism of Action of Piracetam-Like Nootropics",
            "year": 1990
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
      "notes": null
    },
    {
      "id": "e14",
      "source": "n_choltx",
      "target": "n_antiamn",
      "type": "ameliorates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "scopolamine-induced amnesia, verbal memory/attention",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "partial reversal in both young and older subjects"
      },
      "condition": {
        "applies_when": "600 mg BID x 10 days",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "double-blind placebo-controlled healthy volunteers",
        "citations": [
          {
            "id": "PMID:15374306",
            "title": "Pramiracetam Effects on Scopolamine-Induced Amnesia in Healthy Volunteers",
            "year": 1994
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
      "notes": "Scopolamine (muscarinic) reversibility supports cholinergic mechanism."
    },
    {
      "id": "e15",
      "source": "n_memcon",
      "target": "n_tbi",
      "type": "treats",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "delayed recall memory measures",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "400 mg TID (sulphate); head injury/anoxia",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "double-blind placebo-controlled trial (small, young males)",
        "citations": [
          {
            "id": "PMID:1786500",
            "title": "Placebo-Controlled Study of Pramiracetam in Young Males With Memory and Cognitive Problems Resulting From Head Injury and Anoxia",
            "year": 1991
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.8,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Most-cited human efficacy signal; small sample."
    },
    {
      "id": "e16",
      "source": "n_memcon",
      "target": "n_age",
      "type": "treats",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "Randt Memory Test / Selective Reminding Test",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "600 mg BID (1200 mg/day) x 12 wk; mild-moderate impairment",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "double-blind placebo-controlled (n=60 older adults)",
        "citations": [
          {
            "id": "PMID:10796585",
            "title": "Mild Cognitive Impairment: Potential Pharmacological Treatment Options",
            "year": 2000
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
      "notes": null
    },
    {
      "id": "e17",
      "source": "n_prami",
      "target": "n_ad_neg",
      "type": "treats",
      "sign": 0,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "cognitive endpoints, FDG-PET",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "probable Alzheimer's disease, doses up to 4000 mg",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "enrichment-design placebo-controlled trial (n=10)",
        "citations": [
          {
            "id": "PMID:2011259",
            "title": "Nootropic Drugs in Alzheimer's Disease: Symptomatic Treatment With Pramiracetam",
            "year": 1991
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
      "notes": "Negative result: benefit unlikely in AD; sign 0 (no effect)."
    },
    {
      "id": "e18",
      "source": "n_prami",
      "target": "n_adv_gi",
      "type": "adverse_effect",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "1200 mg/day chronic in older adults",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "controlled geriatric trial",
        "citations": [
          {
            "id": "PMID:10796585",
            "title": "Mild Cognitive Impairment: Potential Pharmacological Treatment Options",
            "year": 2000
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
      "notes": "Mild-moderate; no withdrawals in active arm."
    },
    {
      "id": "e19",
      "source": "n_prami",
      "target": "n_adv_misuse",
      "type": "adverse_effect",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "unsupervised/off-label nootropic use",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human",
        "system": "pharmacovigilance/anecdotal review of racetam misusers",
        "citations": [
          {
            "id": "PMID:35182350",
            "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
            "year": 2022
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
      "notes": "Reports pertain largely to the racetam class; efficacy in healthy individuals unproven."
    }
  ],
  "overflow": {
    "nodes": [
      {
        "id": "o_nnos",
        "label": "Neuronal nitric oxide synthase (nNOS/NOS1)",
        "layer": 3,
        "kind": "transducer",
        "primary_id": "UniProt:P29475",
        "xrefs": {
          "gene": "NOS1"
        },
        "identity_status": "unverified",
        "mechanism_confidence": "low",
        "notes": "Choline is a full M1-mediated agonist of nNOS; inferential link, not shown for pramiracetam."
      },
      {
        "id": "o_no",
        "label": "Nitric oxide",
        "layer": 4,
        "kind": "second_messenger",
        "primary_id": "PubChem:145068",
        "xrefs": {},
        "identity_status": "unverified",
        "mechanism_confidence": "low",
        "notes": "Retrograde messenger in LTP/memory consolidation."
      },
      {
        "id": "o_cgmp",
        "label": "cGMP",
        "layer": 4,
        "kind": "second_messenger",
        "primary_id": "PubChem:24316",
        "xrefs": {},
        "identity_status": "unverified",
        "mechanism_confidence": "low",
        "notes": "Via soluble guanylyl cyclase."
      },
      {
        "id": "o_creb",
        "label": "CREB",
        "layer": 6,
        "kind": "transcription_factor",
        "primary_id": "UniProt:P16220",
        "xrefs": {
          "gene": "CREB1"
        },
        "identity_status": "unverified",
        "mechanism_confidence": "low",
        "notes": "NO/PKA-dependent activation drives long-term memory genes."
      },
      {
        "id": "o_bdnf",
        "label": "BDNF (and Arc, c-fos)",
        "layer": 6,
        "kind": "gene",
        "primary_id": "HGNC:1033",
        "xrefs": {
          "gene": "BDNF"
        },
        "identity_status": "unverified",
        "mechanism_confidence": "low",
        "notes": "CREB target genes for synaptic plasticity."
      }
    ],
    "edges": []
  },
  "catalog_check": {
    "identification": "confirmed",
    "corrections": [
      "Catalog claim 'strong high-affinity choline-uptake enhancement' is CONFIRMED: pramiracetam increased rat hippocampal Na+-dependent HACU at 44 and 88 mg/kg IP where
piracetam and aniracetam were inactive (PMID:2987637).",
      "Catalog claim 'high-potency racetam' is supported: pramiracetam is more potent than piracetam and effective at far lower doses in amnesia-reversal/HACU assays
(PMID:6716406, PMID:2987637).",
      "Salt form: clinical trials used pramiracetam SULPHATE; the HCl salt named in the listing is a research-chemical/supplement variant not used in the pivotal human
studies (identity of the parent verified; specific HCl salt data not found).",
      "Mechanistic nuance: the choline-uptake effect is a FUNCTIONAL enhancement of HACU; no direct binding to the CHT1/SLC5A7 transporter (no Ki/IC50/EC50) has been
demonstrated, so the molecular target is not firmly identified."
    ]
  },
  "warnings": [
    "No binding affinity constants (Ki/IC50/EC50) or receptor-occupancy values exist for pramiracetam at any target; the primary action is defined functionally (HACU
enhancement), and the exact molecular coupling to CHT1/SLC5A7 is unproven.",
    "Dose-response is a pronounced inverted-U (both preclinically and clinically): the HACU effect occurs only at intermediate doses (44-88 mg/kg IP in rat), and both
lower and higher doses were ineffective (PMID:2987637); clinical dose-finding trials likewise showed non-monotonic responses (PMID:2011259).",
    "No characterized active metabolite: layer 1 is omitted; the parent compound is treated as the active species. Human PK shows largely renal elimination (PMID:4008675).",
    "The NO-cGMP-CREB-BDNF/LTP plasticity cascade and AMPA-receptor modulation are extrapolated from the racetam class / general memory-consolidation literature and are
NOT demonstrated specifically for pramiracetam; these branches are graded E6/E4 and marked low confidence. Note conflicting evidence that NOS inhibition does not impair
some forms of learning (PMID:8974642).",
    "The mineralocorticoid/aldosterone-receptor dependency is a permissive requirement inferred from adrenalectomy/antagonist studies of the piracetam class, not a
demonstrated direct binding target (PMID:2137359).",
    "Human efficacy data are old, small, and mixed: positive for TBI/anoxia delayed recall (PMID:1786500) and age-associated impairment, but essentially negative in
Alzheimer's disease (PMID:2011259); broader ABI/TBI meta-analyses do not establish a racetam evidence base (PMID:38294196, Cochrane 2015).",
    "Pramiracetam is not an FDA-approved drug in the US; it is sold as a supplement/research chemical. Efficacy and safety in healthy individuals are unproven, and
misuse-associated harms are anecdotal (PMID:35182350).",
    "Some citation DOIs/PMIDs for very recent or section-derived sources (e.g., the 2025 Neurogenetics NO review and the 2000 J Am Geriatr Soc review) are provided by
exact title; verify identifiers before use."
  ]
}

## COMPLETE graphs2/pram.json

sha256: 1e41ab6f7689048e2691fc3f73083bf92dfb73c19163752f3a0de01f63eb9982

{
  "schema_version": "1.2",
  "compound": {
    "name": "Pramiracetam hydrochloride",
    "primary_id": "PubChem:4666",
    "xrefs": {
      "PubChem_parent": "CID 4666",
      "ChEBI": null,
      "USAN": "pramiracetam",
      "investigational_code": "CI-879",
      "IUPAC": "N-[2-[bis(1-methylethyl)amino]ethyl]-2-oxo-1-pyrrolidineacetamide"
    },
    "identity_status": "verified",
    "class": "Pyrrolidinone (racetam) nootropic",
    "modality": "small molecule",
    "aliases": [
      "Pramiracetam",
      "CI-879",
      "Amacekin",
      "Neupramir",
      "Pramistar",
      "pramiracetam sulphate (usual clinical salt)"
    ]
  },
  "summary": "Pramiracetam is a lipophilic piracetam-analogue nootropic whose best-documented action is a potent, dose-restricted (inverted-U) enhancement of
sodium-dependent high-affinity choline uptake (HACU, transporter CHT1/SLC5A7) in hippocampal cholinergic terminals, increasing the choline supply that is rate-limiting
for acetylcholine synthesis. This augments septohippocampal cholinergic transmission and hippocampal theta activity, improving memory consolidation and reversing
experimental amnesia; the effect is permissively dependent on intact adrenal/aldosterone-receptor signaling and does not appear to involve direct receptor or transporter
binding. Downstream plasticity (NO-cGMP-CREB-BDNF/LTP) and AMPA-receptor modulation are plausible but are extrapolated from the racetam class rather than demonstrated for
pramiracetam itself.",
  "nodes": [
    {
      "id": "n_prami",
      "label": "Pramiracetam HCl",
      "layer": 0,
      "kind": "compound",
      "primary_id": "PubChem:4666",
      "xrefs": {
        "USAN": "pramiracetam",
        "code": "CI-879"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Free base/parent is the active species; no distinct active metabolite is characterized in the literature. Clinical trials used the sulphate salt; the HCl
salt is a research-chemical/supplement form (see warnings)."
    },
    {
      "id": "n_oral",
      "label": "Oral administration",
      "layer": 0,
      "kind": "formulation",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Well-absorbed; Cmax at 2-3 h, t1/2 4.5-6.5 h, linear PK 400-1600 mg, mainly renal clearance."
    },
    {
      "id": "n_cht1",
      "label": "High-affinity choline transporter CHT1 (SLC5A7)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:Q9GZV3",
      "xrefs": {
        "HGNC": "SLC5A7",
        "gene": "SLC5A7"
      },
      "identity_status": "tentative",
      "mechanism_confidence": "moderate",
      "notes": "Functional HACU enhancement demonstrated in rat hippocampal synaptosomes; no direct binding/Ki established, so molecular coupling to the transporter is
indirect/undefined."
    },
    {
      "id": "n_mr",
      "label": "Mineralocorticoid (aldosterone) receptor NR3C2",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P08235",
      "xrefs": {
        "HGNC": "NR3C2"
      },
      "identity_status": "tentative",
      "mechanism_confidence": "low",
      "notes": "Permissive dependency: adrenalectomy, aminoglutethimide, or aldosterone-receptor blockade (epoxymexrenone) abolishes memory effect of piracetam-type
nootropics including pramiracetam. Not a demonstrated direct binding target."
    },
    {
      "id": "n_ampa",
      "label": "AMPA receptor (GluA2/GluA3)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P42262",
      "xrefs": {
        "gene": "GRIA2/GRIA3"
      },
      "identity_status": "unverified",
      "mechanism_confidence": "low",
      "notes": "Hypothesized class effect: piracetam/aniracetam are AMPA-receptor allosteric modulators; not directly demonstrated for pramiracetam."
    },
    {
      "id": "n_ach",
      "label": "Hippocampal acetylcholine / choline supply",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "PubChem:187",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "HACU is rate-limiting for ACh synthesis; racetams raise hippocampal choline content and ACh utilization."
    },
    {
      "id": "n_choltx",
      "label": "Septohippocampal cholinergic neurotransmission",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0007271",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Enhanced cholinergic activation; scopolamine reverses cognition-drug-induced theta, implying muscarinic-dependent final common pathway."
    },
    {
      "id": "n_ltp",
      "label": "Long-term potentiation / synaptic plasticity",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0060291",
      "xrefs": {},
      "identity_status": "tentative",
      "mechanism_confidence": "low",
      "notes": "Plausible downstream node engaging NO-cGMP-CREB-BDNF machinery (see overflow); inferential for pramiracetam."
    },
    {
      "id": "n_septohip",
      "label": "Septohippocampal pathway (CA1/CA3)",
      "layer": 8,
      "kind": "circuit",
      "primary_id": "UBERON:0002421",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Hippocampal cholinergic circuit mediating spatial/declarative memory."
    },
    {
      "id": "n_theta",
      "label": "Hippocampal theta rhythm",
      "layer": 8,
      "kind": "circuit",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "mechanism_confidence": "low",
      "notes": "Cognition enhancers increase stimulated theta amplitude via a scopolamine-reversible (cholinergic) mechanism (shown for piracetam/donepezil class)."
    },
    {
      "id": "n_memcon",
      "label": "Memory consolidation / spatial reference memory",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": "GO:0007613",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Pramiracetam improves reference (long-term) but not working memory in radial-arm maze; reverses ECS-induced amnesia (inverted-U dose-response)."
    },
    {
      "id": "n_antiamn",
      "label": "Anti-amnesic effect (scopolamine/ECS amnesia reversal)",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Partially reduces scopolamine-induced amnesia in healthy human volunteers."
    },
    {
      "id": "n_tbi",
      "label": "Improved delayed recall after brain injury (TBI/anoxia)",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "moderate",
      "notes": "Double-blind placebo-controlled improvement in memory/delayed recall in young males with head injury/anoxia; sustained on open-label follow-up."
    },
    {
      "id": "n_age",
      "label": "Improved memory in age-associated cognitive impairment",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "1200 mg/day x 12 wk improved RMT/SRT memory scores vs placebo in older adults with mild-moderate cognitive impairment."
    },
    {
      "id": "n_ad_neg",
      "label": "No meaningful benefit in Alzheimer's disease",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": "MONDO:0004975",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Enrichment-design trial (doses up to 4000 mg) found benefit unlikely in probable AD; FDG-PET unchanged."
    },
    {
      "id": "n_adv_gi",
      "label": "GI/CNS adverse effects (gastralgia, pyrosis, nausea, dizziness, insomnia, irritability, leg cramps)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Mild-moderate adverse events in controlled geriatric trial; overall well tolerated with wide safety margin."
    },
    {
      "id": "n_adv_misuse",
      "label": "Reported harms in unsupervised nootropic use (agitation, headache, diarrhoea, dysphoria)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "mechanism_confidence": "low",
      "notes": "Anecdotal/pharmacovigilance reports for racetams including pramiracetam; not quantified in controlled trials."
    },
    {
      "id": "pn_ca_influx",
      "label": "AMPA-gated Ca2+ influx (enhanced)",
      "layer": 4,
      "kind": "ion",
      "primary_id": "PubChem:271",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Racetams (piracetam/aniracetam/oxiracetam) increase AMPA-stimulated 45Ca2+ influx in cerebellar granule cells (efficacy not potency;
nifedipine-insensitive). Not directly tested for pramiracetam.",
      "_p2": "t2"
    },
    {
      "id": "pn_ampa_density",
      "label": "Increased AMPA receptor binding-site density (Bmax up)",
      "layer": 6,
      "kind": "cellular_process",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "unverified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Piracetam/aniracetam/oxiracetam increased maximal [3H]AMPA binding-site density in rat cortical synaptic membranes (receptor upregulation/trafficking);
extrapolated to pramiracetam, not shown.",
      "_p2": "t2"
    },
    {
      "id": "pn_membrane",
      "label": "Neuronal membrane phospholipid fluidity modulation",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "unverified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Piracetam interacts with polar head groups of the phospholipid bilayer, restoring fluidity preferentially in aged/AD membranes (physicochemical mode of
action). Class property; no pramiracetam-specific biophysical study found.",
      "_p2": "t2"
    },
    {
      "id": "pn_hemorheology",
      "label": "Antiplatelet / erythrocyte-deformability (hemorheologic) effect",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "unverified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Piracetam inhibits platelet aggregation (prevents fibrinogen binding, IC50 25-60 mM in vitro; in vivo antithrombotic IC50 ~68 mg/kg) and improves RBC
deformability, plausibly downstream of membrane effects. No pramiracetam data.",
      "_p2": "t2"
    },
    {
      "id": "pn_antithrombotic",
      "label": "Antithrombotic / microcirculatory clinical effect (class)",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "unverified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Piracetam showed antiplatelet efficacy comparable to aspirin in secondary stroke prophylaxis (class exemplar); not an established pramiracetam effect.",
      "_p2": "t2"
    },
    {
      "id": "pn_nmj",
      "label": "Motor nerve terminal / neuromuscular junction",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "UBERON:0002515",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Pramiracetam (and piracetam congeners, 30-300 mg/kg) antagonize hemicholinium-3 lethality and enhance neuromuscular transmission, i.e. a peripheral
cholinergic/HACU action; may relate to the lower-extremity cramps reported clinically.",
      "_p2": "t2"
    },
    {
      "id": "pn_antidep",
      "label": "Antidepressant/anxiolytic-like behavioral effect",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Nootropics/ampakines (piracetam, aniracetam) reduce submissive behavior (antidepressant model); piracetam's class effect on lowering depression/anxiety
may exceed its memory effect. Pramiracetam not directly tested.",
      "_p2": "t2"
    },
    {
      "id": "pn_td",
      "label": "Tardive dyskinesia improvement (class, conflicting)",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": "MONDO:0005243",
      "xrefs": {
        "MedDRA": "tardive dyskinesia"
      },
      "identity_status": "unverified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Piracetam reported effective in TD in one crossover RCT/open trials (Vijayakumar & Jankovic 2016), but Cochrane (Soares-Weiser 2018, ESRS MD -0.70, 95% CI
-4.30 to 2.90) found no benefit. No pramiracetam data; class-level and conflicting.",
      "_p2": "t2"
    },
    {
      "id": "pn_myoclonus",
      "label": "Cortical myoclonus (adjunct, class)",
      "layer": 10,
      "kind": "indication",
      "primary_id": "MONDO:0002367",
      "xrefs": {},
      "identity_status": "unverified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Piracetam is an established add-on for cortical myoclonus; extrapolated class indication, not studied for pramiracetam.",
      "_p2": "t2"
    },
    {
      "id": "pn_hypoxia",
      "label": "Protection against hypoxic epileptic afterdischarge (modest)",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Pramiracetam only moderately/age-dependently shortened hypobaric-hypoxia-prolonged hippocampal afterdischarges in immature rats (effect in 18-day but not
12-day pups); weak neuroprotection.",
      "_p2": "t2"
    },
    {
      "id": "pn_tolerance",
      "label": "Reduced efficacy with repeated dosing (desensitization/tolerance)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Repeated piracetam injections abolished hippocampal EEG effects after ~4 doses; quisqualate/AMPA-receptor activation was associated with the loss of
efficacy on repeated use, implying AMPA-linked desensitization/tolerance. Class finding; pramiracetam not tested.",
      "_p2": "t2"
    },
    {
      "id": "pn_bbb_choline",
      "label": "Blood-brain barrier choline transport (scopolamine-induced alteration)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0015871",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Scopolamine (5 mg/kg/d) raised the extraction and permeability-surface (PS) product of choline across the rat BBB; co-injected pramiracetam (100 mg/kg/d)
prevented this. Pramiracetam-specific evidence that it normalizes CNS choline handling, complementing the synaptosomal HACU action.",
      "_p2": "t3"
    },
    {
      "id": "pn_da_nochange",
      "label": "Striatal dopamine / HVA levels (unchanged)",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "PubChem:681",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "moderate",
      "notes": "Pramiracetam increased hippocampal HACU but did NOT change striatal dopamine or homovanillic acid (HVA) levels. Pramiracetam-specific negative finding
that argues against a direct dopaminergic/reward mechanism.",
      "_p2": "t3"
    },
    {
      "id": "pn_eeg_firing",
      "label": "Cortical EEG activation / single-neuron firing-rate modulation",
      "layer": 8,
      "kind": "circuit",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "Pramiracetam alters behavior, EEG, and single-neuron firing with a defined pharmacologic therapeutic window (inverted-U). Pramiracetam-specific
electrophysiologic correlate of the HACU/cholinergic action.",
      "_p2": "t3"
    },
    {
      "id": "pn_arousal",
      "label": "Arousal / vigilance enhancement (aged brain)",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "moderate",
      "notes": "In aged rats with a quantitative-EEG arousal deficit, pramiracetam exerted an ameliorative action (compared favorably to piracetam). Pramiracetam-specific.",
      "_p2": "t3"
    },
    {
      "id": "pn_cvi",
      "label": "Memory improvement in chronic cerebrovascular insufficiency / post-stroke",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": "MONDO:0005098",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Open-label Pramistar monotherapy improved neuropsychological memory symptoms in patients with chronic cerebrovascular insufficiency and stroke sequelae
(carotid/basilar territory). Uncontrolled human study -> E2 ceiling.",
      "_p2": "t3"
    },
    {
      "id": "pn_pd_neuro",
      "label": "Endogenous neuroprotection markers (Parkinson's model, adjunct to amantadine)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Pramistar studied as an add-on to amantadine in a rat PD model measuring molecular markers of endogenous neuroprotection. Pramiracetam-specific
expression-level study, but the magnitude/direction of marker change is not extractable from the available excerpt (group design only).",
      "_p2": "t3"
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "n_oral",
      "target": "n_prami",
      "type": "delivers",
      "sign": 0,
      "quant": {
        "metric": "Cmax",
        "value": "2.71-8.98",
        "unit": "ug/mL (400-1600 mg)",
        "assay": "single-dose PK",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "oral single dose 400-1600 mg fasting",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "normal male volunteers",
        "citations": [
          {
            "id": "PMID:4008675",
            "title": "Pharmacokinetics of Oral Pramiracetam in Normal Volunteers",
            "year": 1985
          },
          {
            "id": "PMID:1473879",
            "title": "Pharmacokinetics of pramiracetam in healthy volunteers after oral administration",
            "year": 1992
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
      "notes": "Linear PK, t1/2 4.5-6.5 h, mainly renal clearance.",
      "_rev": [
        {
          "turn": "t3",
          "field": "evidence.citations",
          "from": [
            {
              "id": "PMID:4008675",
              "title": "Pharmacokinetics of Oral Pramiracetam in Normal Volunteers",
              "year": 1985
            }
          ],
          "to": [
            {
              "id": "PMID:4008675",
              "title": "Pharmacokinetics of Oral Pramiracetam in Normal Volunteers",
              "year": 1985
            },
            {
              "id": "PMID:1473879",
              "title": "Pharmacokinetics of pramiracetam in healthy volunteers after oral administration",
              "year": 1992
            }
          ],
          "applied": true,
          "reason": "Add a second independent human oral-PK study (600 mg solution vs tablet, HPLC, 11 fasting volunteers) corroborating the delivery/PK edge.",
          "citations": [
            {
              "id": "PMID:1473879",
              "title": "Pharmacokinetics of pramiracetam in healthy volunteers after oral administration",
              "year": 1992
            }
          ]
        }
      ]
    },
    {
      "id": "e2",
      "source": "n_prami",
      "target": "n_cht1",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": "HACU increase",
        "value": "significant at 44 and 88 mg/kg",
        "unit": "mg/kg IP",
        "assay": "rat hippocampal synaptosomal Na+-dependent HACU",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "piracetam/aniracetam (inactive on HACU)",
        "note": "pramiracetam active where piracetam and aniracetam were not"
      },
      "condition": {
        "applies_when": "mid-dose only; higher and lower doses ineffective (inverted-U)",
        "route": "IP",
        "dose_threshold": "44-88 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal synaptosomes (ex vivo after in vivo dosing)",
        "citations": [
          {
            "id": "PMID:2987637",
            "title": "The Effects of Various Cognition-Enhancing Drugs on in Vitro Rat Hippocampal Synaptosomal Sodium Dependent High Affinity Choline Uptake",
            "year": 1985
          },
          {
            "id": "PMID:3035858",
            "title": "Effects of nootropic drugs on brain cholinergic and dopaminergic transmission",
            "year": 1987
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
      "notes": "Core catalog claim confirmed. No binding affinity (Ki/IC50) reported; action is functional enhancement, molecular target not directly identified.",
      "_rev": [
        {
          "turn": "t3",
          "field": "evidence.citations",
          "from": [
            {
              "id": "PMID:2987637",
              "title": "The Effects of Various Cognition-Enhancing Drugs on in Vitro Rat Hippocampal Synaptosomal Sodium Dependent High Affinity Choline Uptake",
              "year": 1985
            }
          ],
          "to": [
            {
              "id": "PMID:2987637",
              "title": "The Effects of Various Cognition-Enhancing Drugs on in Vitro Rat Hippocampal Synaptosomal Sodium Dependent High Affinity Choline Uptake",
              "year": 1985
            },
            {
              "id": "PMID:3035858",
              "title": "Effects of nootropic drugs on brain cholinergic and dopaminergic transmission",
              "year": 1987
            }
          ],
          "applied": true,
          "reason": "Second pramiracetam-specific confirmation of HACU increase, additionally showing the effect is selective for cholinergic (not dopaminergic)
transmission.",
          "citations": [
            {
              "id": "PMID:3035858",
              "title": "Effects of nootropic drugs on brain cholinergic and dopaminergic transmission",
              "year": 1987
            }
          ]
        }
      ],
      "_tier0": "primary"
    },
    {
      "id": "e3",
      "source": "n_prami",
      "target": "n_mr",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "adrenalectomy / aminoglutethimide / epoxymexrenone blockade",
        "species": "rodent"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "cholinomimetic memory effects NOT blocked by MR antagonism, indicating a separate cholinergic pathway"
      },
      "condition": {
        "applies_when": "memory-enhancing effect requires intact adrenal steroid/aldosterone-receptor signaling",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "in vivo behavioral (piracetam-class incl. pramiracetam)",
        "citations": [
          {
            "id": "PMID:2137359",
            "title": "Involvement of a Steroidal Component in the Mechanism of Action of Piracetam-Like Nootropics",
            "year": 1990
          },
          {
            "id": "PMID:2690149",
            "title": "The Effects of Nootropics on Memory: New Aspects for Basic Research",
            "year": 1989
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
      "notes": "Permissive dependency rather than direct receptor agonism."
    },
    {
      "id": "e4",
      "source": "n_prami",
      "target": "n_ampa",
      "type": "pam",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "extrapolated from piracetam/aniracetam"
      },
      "condition": {
        "applies_when": "hypothesized racetam class effect",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "structural/class inference (piracetam-GluA2/3 crystallography)",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "No direct AMPA modulation demonstrated for pramiracetam; included as honest low-confidence class branch.",
      "_rev": [
        {
          "turn": "t2",
          "field": "evidence.citations",
          "from": [
            {
              "id": "PMID:20163115",
              "title": "Piracetam Defines a New Binding Site for Allosteric Modulators of Alpha-Amino-3-Hydroxy-5-Methyl-4-Isoxazole-Propionic Acid (AMPA) Receptors",
              "year": 2010
            }
          ],
          "to": [],
          "applied": true,
          "reason": "Schema validity: an edge with inferred:true at grade E6 must have EMPTY citations (citations non-empty XOR inferred-side). Pramiracetam-specific AMPA
modulation is unproven; the class/crystallography basis (PMID:20163115, PMID:1372342) is now carried by new E4 edges p1/p2 and named in notes.",
          "citations": []
        }
      ]
    },
    {
      "id": "e5",
      "source": "n_cht1",
      "target": "n_ach",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": "hippocampal choline content",
        "value": "~88% increase (piracetam class marker)",
        "unit": "%",
        "assay": "regional choline/ACh measurement",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": "choline acetyltransferase (ACh synthesis)",
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal cholinergic terminals; HACU is rate-limiting for ACh",
        "citations": [
          {
            "id": "PMID:15611726",
            "title": "Choline Transporters, Cholinergic Transmission and Cognition",
            "year": 2005
          },
          {
            "id": "PMID:7301036",
            "title": "Profound Effects of Combining Choline and Piracetam on Memory Enhancement and Cholinergic Function in Aged Rats",
            "year": 1981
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
      "notes": "Links transporter action to increased precursor/transmitter availability.",
      "_tier0": "primary"
    },
    {
      "id": "e6",
      "source": "n_ach",
      "target": "n_choltx",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "septohippocampal cholinergic activity (nootropic class)",
        "citations": [
          {
            "id": "PMID:2694231",
            "title": "Nootropic Drugs and Brain Cholinergic Mechanisms",
            "year": 1989
          },
          {
            "id": "PMID:3594455",
            "title": "Effect of Oxiracetam and Piracetam on Central Cholinergic Mechanisms and Active-Avoidance Acquisition",
            "year": 1986
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.8,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": null
    },
    {
      "id": "e7",
      "source": "n_ach",
      "target": "n_ltp",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "inferred plasticity cascade",
        "route": null,
        "dose_threshold": null
      },
      "via": "nNOS -> NO -> soluble guanylyl cyclase -> cGMP -> PKA/PKG -> CREB -> BDNF/Arc/c-fos",
      "evidence": {
        "grade": "E6",
        "species": "rodent",
        "system": "general NO-CREB memory-consolidation machinery (not pramiracetam-specific)",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": true,
      "hidden_members": [
        "o_nnos",
        "o_no",
        "o_cgmp",
        "o_creb",
        "o_bdnf"
      ],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Collapsed cascade. The ENTRY step (pramiracetam -> nNOS/NO) is now E3-supported by PMID:8557218 (see p14); the downstream NO->cGMP->CREB->LTP linkage to
memory remains inferential (edge kept inferred:true, E6, empty citations per XOR rule).",
      "_rev": [
        {
          "turn": "t2",
          "field": "evidence.citations",
          "from": [
            {
              "id": "DOI:10.1007/s10048-025-00805-y",
              "title": "The molecular mechanism of nitric oxide in memory consolidation and its role in the pathogenesis of memory-related disorders",
              "year": 2025
            },
            {
              "id": "PMID:17188748",
              "title": "New Perspectives on the Mechanisms Through Which Nitric Oxide May Affect Learning and Memory Processes",
              "year": 2006
            }
          ],
          "to": [],
          "applied": true,
          "reason": "Same XOR fix: e7 is inferred:true/E6 (NO-cGMP-CREB cascade not shown for pramiracetam), so citations must be empty; the general-literature basis is
named in notes.",
          "citations": []
        },
        {
          "turn": "t3",
          "field": "notes",
          "from": "Collapsed inferential cascade; component nodes in overflow. Cholinergic activation (choline is an M1/nNOS agonist) plausibly feeds CREB-dependent
plasticity, but this is not established for pramiracetam.",
          "to": "Collapsed cascade. The ENTRY step (pramiracetam -> nNOS/NO) is now E3-supported by PMID:8557218 (see p14); the downstream NO->cGMP->CREB->LTP linkage to
memory remains inferential (edge kept inferred:true, E6, empty citations per XOR rule).",
          "applied": true,
          "reason": "Reflect that the NOS step is now directly demonstrated for pramiracetam while keeping the LTP linkage inferential and schema-valid.",
          "citations": []
        }
      ]
    },
    {
      "id": "e8",
      "source": "n_choltx",
      "target": "n_septohip",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "septohippocampal pathway",
        "citations": [
          {
            "id": "PMID:3594455",
            "title": "Effect of Oxiracetam and Piracetam on Central Cholinergic Mechanisms and Active-Avoidance Acquisition",
            "year": 1986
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
      "notes": null
    },
    {
      "id": "e9",
      "source": "n_choltx",
      "target": "n_theta",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "stimulated hippocampal theta amplitude",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "scopolamine-reversible"
      },
      "condition": {
        "applies_when": "cognition-enhancer class effect",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "urethane-anesthetized rat EEG (piracetam/donepezil class)",
        "citations": [
          {
            "id": "PMID:10490892",
            "title": "Cognition-Enhancing Drugs Increase Stimulated Hippocampal Theta Rhythm Amplitude in the Urethane-Anesthetized Rat",
            "year": 1999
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
      "notes": "Demonstrated for piracetam, not pramiracetam directly."
    },
    {
      "id": "e10",
      "source": "n_septohip",
      "target": "n_memcon",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "radial-arm maze reference vs working memory",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "improves reference (long-term) not working memory"
      },
      "condition": {
        "applies_when": "7.5-15 mg/kg/day",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "radial-arm maze",
        "citations": [
          {
            "id": "PMID:3088666",
            "title": "The Effect of Pramiracetam (CI-879) on the Acquisition of a Radial Arm Maze Task",
            "year": 1986
          },
          {
            "id": "PMID:2765166",
            "title": "A New One-Trial Test for Neurobiological Studies of Memory in Rats. II: Effects of Piracetam and Pramiracetam",
            "year": 1989
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.8,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": null,
      "_rev": [
        {
          "turn": "t2",
          "field": "evidence.citations",
          "from": [
            {
              "id": "PMID:3088666",
              "title": "The Effect of Pramiracetam (CI-879) on the Acquisition of a Radial Arm Maze Task",
              "year": 1986
            }
          ],
          "to": [
            {
              "id": "PMID:3088666",
              "title": "The Effect of Pramiracetam (CI-879) on the Acquisition of a Radial Arm Maze Task",
              "year": 1986
            },
            {
              "id": "PMID:2765166",
              "title": "A New One-Trial Test for Neurobiological Studies of Memory in Rats. II: Effects of Piracetam and Pramiracetam",
              "year": 1989
            }
          ],
          "applied": true,
          "reason": "Add a second pramiracetam-specific behavioral citation: 30 mg/kg pramiracetam improved 24-h object-recognition retention, strengthening the
circuit-to-memory edge and confirming the inverted-U (only mid-dose active).",
          "citations": [
            {
              "id": "PMID:2765166",
              "title": "A New One-Trial Test for Neurobiological Studies of Memory in Rats. II: Effects of Piracetam and Pramiracetam",
              "year": 1989
            }
          ]
        }
      ]
    },
    {
      "id": "e11",
      "source": "n_ltp",
      "target": "n_memcon",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rodent"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "rodent",
        "system": "NO/CREB-LTP-memory consolidation (general)",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": null,
      "_rev": [
        {
          "turn": "t2",
          "field": "evidence.citations",
          "from": [
            {
              "id": "DOI:10.1007/s10048-025-00805-y",
              "title": "The molecular mechanism of nitric oxide in memory consolidation and its role in the pathogenesis of memory-related disorders",
              "year": 2025
            }
          ],
          "to": [],
          "applied": true,
          "reason": "Same XOR fix for inferred:true/E6 edge.",
          "citations": []
        }
      ]
    },
    {
      "id": "e12",
      "source": "n_theta",
      "target": "n_memcon",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "theta-memory association",
        "citations": [
          {
            "id": "PMID:10490892",
            "title": "Cognition-Enhancing Drugs Increase Stimulated Hippocampal Theta Rhythm Amplitude in the Urethane-Anesthetized Rat",
            "year": 1999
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
      "notes": null
    },
    {
      "id": "e13",
      "source": "n_mr",
      "target": "n_memcon",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rodent"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "permissive; effect lost with MR blockade/adrenalectomy",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "behavioral memory (piracetam class)",
        "citations": [
          {
            "id": "PMID:2137359",
            "title": "Involvement of a Steroidal Component in the Mechanism of Action of Piracetam-Like Nootropics",
            "year": 1990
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
      "notes": null
    },
    {
      "id": "e14",
      "source": "n_choltx",
      "target": "n_antiamn",
      "type": "ameliorates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "scopolamine-induced amnesia, verbal memory/attention",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "partial reversal in both young and older subjects"
      },
      "condition": {
        "applies_when": "600 mg BID x 10 days",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "double-blind placebo-controlled healthy volunteers",
        "citations": [
          {
            "id": "PMID:15374306",
            "title": "Pramiracetam Effects on Scopolamine-Induced Amnesia in Healthy Volunteers",
            "year": 1994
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
      "notes": "Scopolamine (muscarinic) reversibility supports cholinergic mechanism."
    },
    {
      "id": "e15",
      "source": "n_memcon",
      "target": "n_tbi",
      "type": "treats",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "delayed recall memory measures",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "400 mg TID (sulphate); head injury/anoxia",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "double-blind placebo-controlled trial (small, young males)",
        "citations": [
          {
            "id": "PMID:1786500",
            "title": "Placebo-Controlled Study of Pramiracetam in Young Males With Memory and Cognitive Problems Resulting From Head Injury and Anoxia",
            "year": 1991
          },
          {
            "id": "PMID:18418926",
            "title": "Application of nootropic agents in complex treatment of patients with concussion of the brain",
            "year": 2007
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.8,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Most-cited human efficacy signal; small sample.",
      "_rev": [
        {
          "turn": "t3",
          "field": "evidence.citations",
          "from": [
            {
              "id": "PMID:1786500",
              "title": "Placebo-Controlled Study of Pramiracetam in Young Males With Memory and Cognitive Problems Resulting From Head Injury and Anoxia",
              "year": 1991
            }
          ],
          "to": [
            {
              "id": "PMID:1786500",
              "title": "Placebo-Controlled Study of Pramiracetam in Young Males With Memory and Cognitive Problems Resulting From Head Injury and Anoxia",
              "year": 1991
            },
            {
              "id": "PMID:18418926",
              "title": "Application of nootropic agents in complex treatment of patients with concussion of the brain",
              "year": 2007
            }
          ],
          "applied": true,
          "reason": "Add a second human head-injury context (brain concussion): patients receiving pramistar had better restoration of orientation within a
complex-treatment trial. Lower-quality adjunctive trial, so edge grade is left at E1 on the strength of PMID:1786500, with the concussion study as corroboration.",
          "citations": [
            {
              "id": "PMID:18418926",
              "title": "Application of nootropic agents in complex treatment of patients with concussion of the brain",
              "year": 2007
            }
          ]
        }
      ]
    },
    {
      "id": "e16",
      "source": "n_memcon",
      "target": "n_age",
      "type": "treats",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "Randt Memory Test / Selective Reminding Test",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "600 mg BID (1200 mg/day) x 12 wk; mild-moderate impairment",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "double-blind placebo-controlled (n=60 older adults)",
        "citations": [
          {
            "id": "PMID:10796585",
            "title": "Mild Cognitive Impairment: Potential Pharmacological Treatment Options",
            "year": 2000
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
      "notes": null,
      "_tier0": "secondary"
    },
    {
      "id": "e17",
      "source": "n_prami",
      "target": "n_ad_neg",
      "type": "treats",
      "sign": 0,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "cognitive endpoints, FDG-PET",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "probable Alzheimer's disease, doses up to 4000 mg",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "enrichment-design placebo-controlled trial (n=10)",
        "citations": [
          {
            "id": "PMID:2011259",
            "title": "Nootropic Drugs in Alzheimer's Disease: Symptomatic Treatment With Pramiracetam",
            "year": 1991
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
      "notes": "Negative result: benefit unlikely in AD; sign 0 (no effect)."
    },
    {
      "id": "e18",
      "source": "n_prami",
      "target": "n_adv_gi",
      "type": "adverse_effect",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "1200 mg/day chronic in older adults",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "controlled geriatric trial",
        "citations": [
          {
            "id": "PMID:10796585",
            "title": "Mild Cognitive Impairment: Potential Pharmacological Treatment Options",
            "year": 2000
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
      "notes": "Mild-moderate; no withdrawals in active arm."
    },
    {
      "id": "e19",
      "source": "n_prami",
      "target": "n_adv_misuse",
      "type": "adverse_effect",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "unsupervised/off-label nootropic use",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human",
        "system": "pharmacovigilance/anecdotal review of racetam misusers",
        "citations": [
          {
            "id": "PMID:35182350",
            "title": "Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals",
            "year": 2022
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
      "notes": "Reports pertain largely to the racetam class; efficacy in healthy individuals unproven."
    },
    {
      "id": "p1",
      "source": "n_ampa",
      "target": "pn_ca_influx",
      "type": "channel_open",
      "sign": 1,
      "quant": {
        "metric": "AMPA-evoked 45Ca2+ influx",
        "value": "increased efficacy (not potency)",
        "unit": "micromolar racetam",
        "assay": "cerebellar granule cell cultures",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "kainate/NMDA (no effect)",
        "note": "AMPA-selective; nifedipine-insensitive"
      },
      "condition": {
        "applies_when": "AMPA-receptor positive modulation present",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "primary neuronal culture (racetam class)",
        "citations": [
          {
            "id": "PMID:1372342",
            "title": "Nootropic Drugs Positively Modulate Alpha-Amino-3-Hydroxy-5-Methyl-4-Isoxazolepropionic Acid-Sensitive Glutamate Receptors in Neuronal Cultures",
            "year": 1992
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
      "notes": "Receptor-pharmacology step (what AMPA PAM does); whether pramiracetam itself is an AMPA PAM remains unproven (see e4).",
      "_p2": "t2"
    },
    {
      "id": "p2",
      "source": "n_prami",
      "target": "pn_ampa_density",
      "type": "expression_up",
      "sign": 1,
      "quant": {
        "metric": "[3H]AMPA Bmax",
        "value": "increased",
        "unit": null,
        "assay": "rat cortical synaptic membranes",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "shown for piracetam/aniracetam/oxiracetam"
      },
      "condition": {
        "applies_when": "racetam class effect",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "rat",
        "system": "ex vivo binding (class; pramiracetam not tested)",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Inferred for pramiracetam; class evidence that racetams raise AMPA binding-site density is PMID:1372342.",
      "_p2": "t2"
    },
    {
      "id": "p3",
      "source": "pn_ca_influx",
      "target": "n_ltp",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "inferred plasticity link",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "rodent",
        "system": "general Ca2+/AMPA-LTP coupling",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Excess persistent Ca2+ influx may also be deleterious (Malykh & Sadaie PMID:20166767); honest low confidence.",
      "_p2": "t2"
    },
    {
      "id": "p4",
      "source": "n_prami",
      "target": "pn_membrane",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "effect greater in aged/AD membranes"
      },
      "condition": {
        "applies_when": "impaired/aged membrane state",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "class inference (piracetam biophysics)",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.35,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Membrane-fluidity restoration demonstrated for piracetam (PMID:10338102); plausible unifying mechanism for pramiracetam's lipophilic structure but not
directly measured.",
      "_p2": "t2",
      "_tier0": "secondary"
    },
    {
      "id": "p5",
      "source": "pn_membrane",
      "target": "n_choltx",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "inference (fluidity-dependent receptor/transporter function)",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Membrane fluidity governs cholinergic receptor/transporter function; mechanistic basis per PMID:10338102.",
      "_p2": "t2"
    },
    {
      "id": "p6",
      "source": "n_prami",
      "target": "pn_hemorheology",
      "type": "decreases_level",
      "sign": -1,
      "quant": {
        "metric": "platelet aggregation",
        "value": "class IC50 25-60 mM (in vitro human); in vivo ~68 mg/kg (piracetam)",
        "unit": null,
        "assay": "aggregometry / thrombus model",
        "species": "human/rodent"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "piracetam data; no pramiracetam data"
      },
      "condition": {
        "applies_when": "hyperaggregable states",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "class inference",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Antiplatelet/hemorheologic action documented for piracetam (PMID:10338108, PMID:9459351) and linked to membrane effects; unverified for pramiracetam.",
      "_p2": "t2",
      "_tier0": "secondary"
    },
    {
      "id": "p7",
      "source": "pn_hemorheology",
      "target": "pn_antithrombotic",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "secondary stroke prophylaxis RCT (piracetam)",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": "aspirin",
        "note": "piracetam ~ aspirin in responders"
      },
      "condition": {
        "applies_when": "piracetam class",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "RCT (piracetam, class exemplar)",
        "citations": [
          {
            "id": "PMID:11099714",
            "title": "Piracetam Versus Acetylsalicylic Acid in Secondary Stroke Prophylaxis. A Double-Blind, Randomized, Parallel Group, 2 Year Follow-Up Study",
            "year": 2000
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Class-level clinical outcome; not demonstrated for pramiracetam.",
      "_p2": "t2"
    },
    {
      "id": "p8",
      "source": "n_ampa",
      "target": "pn_antidep",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": "reduction of submissive behavior",
        "value": "dose-dependent",
        "unit": null,
        "assay": "reduction-of-submissive-behavior model",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "piracetam/aniracetam/ampakines"
      },
      "condition": {
        "applies_when": "chronic (~3 wk) dosing",
        "route": "IP",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "antidepressant behavioral model (class)",
        "citations": [
          {
            "id": "PMID:11959085",
            "title": "Antidepressant Activity of Memory-Enhancing Drugs in the Reduction of Submissive Behavior Model",
            "year": 2002
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.35,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Pramiracetam not included in Knapp 2002; class effect on mood/anxiety also noted in PMID:20166767. Mechanistically tied to AMPA/glutamatergic enhancement.",
      "_p2": "t2"
    },
    {
      "id": "p9",
      "source": "n_prami",
      "target": "pn_td",
      "type": "treats",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "class extrapolation; conflicting evidence",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "class inference (piracetam)",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Piracetam positive in one crossover RCT/open trials (Vijayakumar & Jankovic, Drugs 2016) but Cochrane 2018 (Soares-Weiser) found no benefit vs placebo; no
pramiracetam data.",
      "_p2": "t2"
    },
    {
      "id": "p10",
      "source": "n_prami",
      "target": "pn_myoclonus",
      "type": "treats",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": null
      },
      "condition": {
        "applies_when": "class extrapolation",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "class inference (piracetam add-on in myoclonus)",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Piracetam add-on benefit in myoclonus epilepsy per PMID:20166767; not demonstrated for pramiracetam.",
      "_p2": "t2"
    },
    {
      "id": "p11",
      "source": "n_prami",
      "target": "pn_hypoxia",
      "type": "ameliorates",
      "sign": 1,
      "quant": {
        "metric": "afterdischarge duration",
        "value": "shortened only in 18-day pups; no effect in 12-day",
        "unit": null,
        "assay": "hippocampal stimulation afterdischarge after hypobaric hypoxia",
        "species": "rat (immature)"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "age-dependent, incomplete"
      },
      "condition": {
        "applies_when": "hypobaric hypoxia (7000 m, 1 h)",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo immature rat (pramiracetam-specific)",
        "citations": [
          {
            "id": "PMID:9200217",
            "title": "The Action of Pramiracetam on Consequences of Hypobaric Hypoxia Is Only Moderate",
            "year": 1996
          },
          {
            "id": "PMID:2782009",
            "title": "Pramiracetam and epileptic after-discharges in young rats after hypoxia",
            "year": 1989
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Rare pramiracetam-specific neuroprotection study; effect weak, tempering the broader piracetam-class anti-ischemic claim.",
      "_p2": "t2",
      "_rev": [
        {
          "turn": "t3",
          "field": "evidence.citations",
          "from": [
            {
              "id": "PMID:9200217",
              "title": "The Action of Pramiracetam on Consequences of Hypobaric Hypoxia Is Only Moderate",
              "year": 1996
            }
          ],
          "to": [
            {
              "id": "PMID:9200217",
              "title": "The Action of Pramiracetam on Consequences of Hypobaric Hypoxia Is Only Moderate",
              "year": 1996
            },
            {
              "id": "PMID:2782009",
              "title": "Pramiracetam and epileptic after-discharges in young rats after hypoxia",
              "year": 1989
            }
          ],
          "applied": true,
          "reason": "Earlier pramiracetam-specific study on epileptic after-discharges in young rats after hypoxia corroborating the modest/age-dependent hypoxia-related
effect.",
          "citations": [
            {
              "id": "PMID:2782009",
              "title": "Pramiracetam and epileptic after-discharges in young rats after hypoxia",
              "year": 1989
            }
          ]
        }
      ]
    },
    {
      "id": "p12",
      "source": "n_ampa",
      "target": "pn_tolerance",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": "hippocampal/cortical EEG alpha effect",
        "value": "abolished after ~4 repeated injections",
        "unit": null,
        "assay": "conscious-rat EEG, glutamatergic antagonists",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "quisqualate/AMPA activation associated with loss of efficacy on repeated use"
      },
      "condition": {
        "applies_when": "repeated/chronic dosing",
        "route": "SC",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo EEG (piracetam class)",
        "citations": [
          {
            "id": "PMID:21414388",
            "title": "Effects of Nootropics on the EEG in Conscious Rats and Their Modification by Glutamatergic Inhibitors",
            "year": 2011
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.35,
      "collapsed": false,
      "feedback": true,
      "hidden_members": [],
      "blend_emergent": false,
      "notes": "Supports a desensitization/tolerance phenomenon with chronic dosing; pramiracetam not directly tested. Feedback=true (dampens the AMPA/EEG effect over time).",
      "_p2": "t2"
    },
    {
      "id": "p13",
      "source": "n_prami",
      "target": "pn_nmj",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": "HC-3 lethality antagonism",
        "value": "active 30-300 mg/kg",
        "unit": "mg/kg",
        "assay": "hemicholinium-3 lethality / neuromuscular transmission",
        "species": "mouse/cat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "pramiracetam explicitly tested"
      },
      "condition": {
        "applies_when": null,
        "route": "IP/IV",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse/cat",
        "system": "in vivo neuromuscular (pramiracetam included)",
        "citations": [
          {
            "id": "PMID:2829047",
            "title": "Facilitatory Effects of Piracetam on Excitability of Motor Nerve Terminals and Neuromuscular Transmission",
            "year": 1987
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
      "notes": "Peripheral cholinergic/HACU action at motor nerve terminals; mechanistically coherent with the central HACU effect and may underlie reported
lower-extremity cramps.",
      "_p2": "t2"
    },
    {
      "id": "p14",
      "source": "n_prami",
      "target": "o_nnos",
      "type": "activates_enzyme",
      "sign": 1,
      "quant": {
        "metric": "neuronal NOS activity + NOS mRNA",
        "value": "increased in cerebral cortex",
        "unit": null,
        "assay": "NOS catalytic activity and NOS mRNA expression, cortex and hippocampus",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "cortical effect emphasized"
      },
      "condition": {
        "applies_when": "systemic administration",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo (pramiracetam-specific)",
        "citations": [
          {
            "id": "PMID:8557218",
            "title": "Systemic administration of pramiracetam increases nitric oxide synthase activity in the cerebral cortex of the rat",
            "year": 1995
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
      "notes": "MAJOR UPGRADE: converts the previously E6-inferred NO cascade entry step into pramiracetam-specific E3 evidence (both enzyme activity and mRNA). Feeds
o_no -> o_cgmp -> o_creb cascade collapsed in e7.",
      "_p2": "t3"
    },
    {
      "id": "p15",
      "source": "n_prami",
      "target": "pn_bbb_choline",
      "type": "ameliorates",
      "sign": 1,
      "quant": {
        "metric": "choline PS-product / extraction across BBB",
        "value": "scopolamine-induced increase prevented",
        "unit": null,
        "assay": "BBB choline transport (indicator-dilution)",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "piracetam (also active)",
        "note": "pramiracetam 100 mg/kg/d"
      },
      "condition": {
        "applies_when": "scopolamine-induced choline-transport alteration",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo (pramiracetam-specific)",
        "citations": [
          {
            "id": "PMID:2610714",
            "title": "Reversal of scopolamine-induced alterations of choline transport across the blood-brain barrier by the nootropics piracetam and pramiracetam",
            "year": 1989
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
      "notes": "Pramiracetam-specific action on CNS choline supply at the BBB, mechanistically consistent with HACU enhancement.",
      "_p2": "t3"
    },
    {
      "id": "p16",
      "source": "n_prami",
      "target": "pn_da_nochange",
      "type": "increases_level",
      "sign": 0,
      "quant": {
        "metric": "striatal DA and HVA",
        "value": "no change",
        "unit": null,
        "assay": "striatal dopamine/HVA assay with concurrent HACU measurement",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "HACU (increased in same study)",
        "note": "dissociation: cholinergic up, dopaminergic unchanged"
      },
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo (pramiracetam-specific)",
        "citations": [
          {
            "id": "PMID:3035858",
            "title": "Effects of nootropic drugs on brain cholinergic and dopaminergic transmission",
            "year": 1987
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.35,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Negative dopaminergic finding; constrains speculation about reward/motor-dopamine effects raised in the 2nd-pass audit.",
      "_p2": "t3",
      "_tier0": "minor"
    },
    {
      "id": "p17",
      "source": "n_prami",
      "target": "pn_eeg_firing",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": "behavior / EEG / single-neuron firing",
        "value": "inverted-U therapeutic window",
        "unit": null,
        "assay": "combined behavior, EEG, and single-unit recording",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "dose-restricted window"
      },
      "condition": {
        "applies_when": "intermediate doses only (therapeutic window)",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo (pramiracetam-specific)",
        "citations": [
          {
            "id": "PMID:4043326",
            "title": "Pharmacologic therapeutic window of pramiracetam demonstrated in behavior, EEG, and single neuron firing rates",
            "year": 1985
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
      "notes": "Independent electrophysiologic confirmation of the inverted-U dose-response flagged in warnings.",
      "_p2": "t3"
    },
    {
      "id": "p18",
      "source": "n_prami",
      "target": "pn_arousal",
      "type": "ameliorates",
      "sign": 1,
      "quant": {
        "metric": "quantitative EEG arousal",
        "value": "arousal deficit ameliorated",
        "unit": null,
        "assay": "quantitative EEG in aged rats",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "piracetam (pramiracetam compared favorably)",
        "note": null
      },
      "condition": {
        "applies_when": "aged animals",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo aged rat (pramiracetam-specific)",
        "citations": [
          {
            "id": "PMID:4065299",
            "title": "Arousal deficit shown in aged rat's quantitative EEG and ameliorative action of pramiracetam compared to piracetam",
            "year": 1985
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
      "notes": null,
      "_p2": "t3"
    },
    {
      "id": "p19",
      "source": "n_prami",
      "target": "pn_cvi",
      "type": "treats",
      "sign": 1,
      "quant": {
        "metric": "neuropsychological memory scores",
        "value": "improved",
        "unit": null,
        "assay": "clinical neuropsychological testing",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "monotherapy"
      },
      "condition": {
        "applies_when": "chronic cerebrovascular insufficiency / post-stroke",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "open-label uncontrolled study (E2 ceiling by design)",
        "citations": [
          {
            "id": "PMID:14965012",
            "title": "Experience in the application of pramistar, a new nootropic preparation, in the treatment of memory disorders in patients with cerebrovascular
pathology",
            "year": 2003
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
      "notes": "Eastern-European (Ukrainian) clinical literature; low-quality uncontrolled design.",
      "_p2": "t3"
    },
    {
      "id": "p20",
      "source": "n_prami",
      "target": "pn_pd_neuro",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": "molecular neuroprotection markers",
        "value": "not extractable from excerpt",
        "unit": null,
        "assay": "brain molecular-marker panel",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "other adjuncts (Cerebrocurin, Gliatilin, Noophen, Pronoran, melatonin)",
        "note": "adjunct to amantadine"
      },
      "condition": {
        "applies_when": "experimental Parkinson's disease model, add-on to amantadine",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo PD model (pramiracetam-specific, excerpt only)",
        "citations": [
          {
            "id": "PMID:41759019",
            "title": "Molecular markers of endogenous neuroprotection in the brain of rats with experimental Parkinson's disease treated with various pharmacotherapy
regimens",
            "year": 2026
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Direction/magnitude provisional: only the nine-arm design is visible in the excerpt, not the marker results. Flagged low confidence pending full text.",
      "_p2": "t3"
    }
  ],
  "overflow": {
    "nodes": [
      {
        "id": "o_nnos",
        "label": "Neuronal nitric oxide synthase (nNOS/NOS1)",
        "layer": 3,
        "kind": "transducer",
        "primary_id": "UniProt:P29475",
        "xrefs": {
          "gene": "NOS1"
        },
        "identity_status": "tentative",
        "mechanism_confidence": "moderate",
        "notes": "Choline is a full M1-mediated agonist of nNOS; inferential link, not shown for pramiracetam.",
        "_rev": [
          {
            "turn": "t3",
            "field": "mechanism_confidence",
            "from": "low",
            "to": "moderate",
            "applied": true,
            "reason": "Pramiracetam-specific in vivo evidence (PMID:8557218) now shows it raises neuronal NOS activity and NOS mRNA, so the nNOS node is no longer purely
inferential.",
            "citations": [
              {
                "id": "PMID:8557218",
                "title": "Systemic administration of pramiracetam increases nitric oxide synthase activity in the cerebral cortex of the rat",
                "year": 1995
              }
            ]
          },
          {
            "turn": "t3",
            "field": "identity_status",
            "from": "unverified",
            "to": "tentative",
            "applied": true,
            "reason": "Direct pramiracetam NOS activity/mRNA data support nNOS engagement (still indirect as to binding, hence tentative not verified).",
            "citations": [
              {
                "id": "PMID:8557218",
                "title": "Systemic administration of pramiracetam increases nitric oxide synthase activity in the cerebral cortex of the rat",
                "year": 1995
              }
            ]
          }
        ]
      },
      {
        "id": "o_no",
        "label": "Nitric oxide",
        "layer": 4,
        "kind": "second_messenger",
        "primary_id": "PubChem:145068",
        "xrefs": {},
        "identity_status": "unverified",
        "mechanism_confidence": "low",
        "notes": "Retrograde messenger in LTP/memory consolidation."
      },
      {
        "id": "o_cgmp",
        "label": "cGMP",
        "layer": 4,
        "kind": "second_messenger",
        "primary_id": "PubChem:24316",
        "xrefs": {},
        "identity_status": "unverified",
        "mechanism_confidence": "low",
        "notes": "Via soluble guanylyl cyclase."
      },
      {
        "id": "o_creb",
        "label": "CREB",
        "layer": 6,
        "kind": "transcription_factor",
        "primary_id": "UniProt:P16220",
        "xrefs": {
          "gene": "CREB1"
        },
        "identity_status": "unverified",
        "mechanism_confidence": "low",
        "notes": "NO/PKA-dependent activation drives long-term memory genes."
      },
      {
        "id": "o_bdnf",
        "label": "BDNF (and Arc, c-fos)",
        "layer": 6,
        "kind": "gene",
        "primary_id": "HGNC:1033",
        "xrefs": {
          "gene": "BDNF"
        },
        "identity_status": "unverified",
        "mechanism_confidence": "low",
        "notes": "CREB target genes for synaptic plasticity."
      }
    ],
    "edges": []
  },
  "catalog_check": {
    "identification": "confirmed",
    "corrections": [
      "Catalog claim 'strong high-affinity choline-uptake enhancement' is CONFIRMED: pramiracetam increased rat hippocampal Na+-dependent HACU at 44 and 88 mg/kg IP where
piracetam and aniracetam were inactive (PMID:2987637).",
      "Catalog claim 'high-potency racetam' is supported: pramiracetam is more potent than piracetam and effective at far lower doses in amnesia-reversal/HACU assays
(PMID:6716406, PMID:2987637).",
      "Salt form: clinical trials used pramiracetam SULPHATE; the HCl salt named in the listing is a research-chemical/supplement variant not used in the pivotal human
studies (identity of the parent verified; specific HCl salt data not found).",
      "Mechanistic nuance: the choline-uptake effect is a FUNCTIONAL enhancement of HACU; no direct binding to the CHT1/SLC5A7 transporter (no Ki/IC50/EC50) has been
demonstrated, so the molecular target is not firmly identified."
    ]
  },
  "warnings": [
    "No binding affinity constants (Ki/IC50/EC50) or receptor-occupancy values exist for pramiracetam at any target; the primary action is defined functionally (HACU
enhancement), and the exact molecular coupling to CHT1/SLC5A7 is unproven.",
    "Dose-response is a pronounced inverted-U (both preclinically and clinically): the HACU effect occurs only at intermediate doses (44-88 mg/kg IP in rat), and both
lower and higher doses were ineffective (PMID:2987637); clinical dose-finding trials likewise showed non-monotonic responses (PMID:2011259).",
    "No characterized active metabolite: layer 1 is omitted; the parent compound is treated as the active species. Human PK shows largely renal elimination (PMID:4008675).",
    "The NO-cGMP-CREB-BDNF/LTP plasticity cascade and AMPA-receptor modulation are extrapolated from the racetam class / general memory-consolidation literature and are
NOT demonstrated specifically for pramiracetam; these branches are graded E6/E4 and marked low confidence. Note conflicting evidence that NOS inhibition does not impair
some forms of learning (PMID:8974642).",
    "The mineralocorticoid/aldosterone-receptor dependency is a permissive requirement inferred from adrenalectomy/antagonist studies of the piracetam class, not a
demonstrated direct binding target (PMID:2137359).",
    "Human efficacy data are old, small, and mixed: positive for TBI/anoxia delayed recall (PMID:1786500) and age-associated impairment, but essentially negative in
Alzheimer's disease (PMID:2011259); broader ABI/TBI meta-analyses do not establish a racetam evidence base (PMID:38294196, Cochrane 2015).",
    "Pramiracetam is not an FDA-approved drug in the US; it is sold as a supplement/research chemical. Efficacy and safety in healthy individuals are unproven, and
misuse-associated harms are anecdotal (PMID:35182350).",
    "Some citation DOIs/PMIDs for very recent or section-derived sources (e.g., the 2025 Neurogenetics NO review and the 2000 J Am Geriatr Soc review) are provided by
exact title; verify identifiers before use."
  ],
  "pass2": {
    "turns": [
      {
        "turn": "t2",
        "name": "audit",
        "article_id": "<id>",
        "truncated": false,
        "summary": "Fixed three schema-invalid edges (e4, e7, e11 had both citations and inferred:true, violating the XOR rule) by emptying their citations and relocating
the real AMPA/NO basis to properly graded edges or notes.\nAdded pramiracetam-specific, previously-missing findings: peripheral neuromuscular HACU action (E3,
pramiracetam explicitly tested), only-moderate hypoxia neuroprotection (E3), and a second object-recognition memory citation.\nAdded honest class-level branches graded
E6-inferred or E3/E1 with class notes: AMPA Ca2+ influx/receptor-density upregulation, membrane-fluidity mechanism, antiplatelet/hemorheologic→antithrombotic effect,
antidepressant/anxiolytic-like behavior, tardive dyskinesia (conflicting) and myoclonus indications, and AMPA-linked tolerance with repeated dosing.\nNo retractions; the
core HACU mechanism survives verification, but note no off-target binding constants, no monoaminergic/reward data, and no primary expression-level or Eastern-bloc
pramiracetam studies were retrievable.\nAll added E1–E4 edges carry checkable citations; all inferred cross-compound extrapolations are E6 with empty citations and the
congener source named in notes.",
        "counts": {
          "add_nodes": 11,
          "add_edges": 13,
          "revise": 4,
          "retract": 0,
          "verdicts": 0
        }
      },
      {
        "turn": "t3",
        "name": "literature",
        "article_id": "<id>",
        "truncated": false,
        "summary": "Biggest change: PMID:8557218 provides pramiracetam-specific NOS activity + mRNA data, upgrading the previously inferred NO-cascade entry step to E3
(p14) and the nNOS node's confidence.\n\nTwo prior \"not found\" entries are overturned: PMID:3035858 gives a pramiracetam-specific dopamine result (no change in striatal
DA/HVA, p16), and PMID:8557218/41759019 provide genuine expression-level data.\n\nAdded pramiracetam-specific nodes: BBB choline-transport normalization (p15),
EEG/single-neuron therapeutic window (p17), aged-brain arousal (p18), and cerebrovascular-memory clinical use (p19, E2).\n\nStrengthened existing edges with second
citations: human PK (e1), HACU (e2), brain-injury memory (e15, concussion), and hypoxia (p11); no retractions were warranted.\n\nRejected 4 papers: two title-only
\"nootropic\" studies (member not confirmed), one redundant animal PK, and one tangential analgesia paradigm; PMID:41759019 was used but flagged provisional pending
full-text results.",
        "counts": {
          "add_nodes": 6,
          "add_edges": 7,
          "revise": 7,
          "retract": 0,
          "verdicts": 15
        }
      },
      {
        "turn": "t4",
        "name": "finalize",
        "article_id": "<id>",
        "truncated": false,
        "summary": "No unverified citations, unapplied revisions, or validator errors remained to fix (items 1–3 were all empty), so this patch is structural
only.\n\nRe-tiered to a rule-compliant readable core: primary is restricted to the 7 E1–E3 causal-path edges (delivery → cholinergic transmission → circuit → memory →
TBI/age clinical benefit + scopolamine-amnesia reversal).\n\nThe defining HACU edges (e2, e5) are graded E4/E2, so they sit in the secondary core alongside off-targets
(nNOS, MR, NMJ), the negative dopamine/AD constraints, and adverse effects — 16 secondary edges total; the remaining 16 become minor.\n\nTwo substantive contradictions
were reconciled by condition rather than retraction: memory benefit is disease/model-dependent (present in TBI/age/cerebrovascular, absent in AD), and AMPA/EEG
facilitation is acute while chronic dosing causes desensitization (p12 feedback).\n\nCore now holds 23 of 39 edges, well within the 40-node/60-edge legibility cap; no
nodes or edges were added or dropped.",
        "counts": {
          "add_nodes": 0,
          "add_edges": 0,
          "revise": 0,
          "retract": 0,
          "verdicts": 0,
          "retier": {
            "primary": 7,
            "secondary": 16,
            "changed": 6,
            "unknown": 0
          },
          "reconciled": 3
        }
      }
    ],
    "verdicts": [
      {
        "pmid": "41759019",
        "used": true,
        "access": "excerpt_only",
        "reason": "Pramiracetam-specific (Pramistar) rat PD study of neuroprotection markers; added as p20/pn_pd_neuro but direction provisional since only the nine-arm
design, not results, is visible.",
        "turn": "t3"
      },
      {
        "pmid": "8557218",
        "used": true,
        "access": "excerpt_only",
        "reason": "Pramiracetam-specific in vivo increase in cortical NOS activity and NOS mRNA; added as p14 and upgrades o_nnos — key expression-level finding that
converts the NO cascade entry from inferred to E3.",
        "turn": "t3"
      },
      {
        "pmid": "11387954",
        "used": false,
        "access": "excerpt_only",
        "reason": "Animal (dog/rat) PK and tissue distribution; duplicates already-established PK (e1) without adding a distinct mechanistic edge. No brain-specific
penetration figure in the excerpt.",
        "turn": "t3"
      },
      {
        "pmid": "6716406",
        "used": true,
        "access": "excerpt_only",
        "reason": "Already cited in the base graph (catalog_check/warnings) for amnesia-reversal potency, USAN naming, and wide safety margin; no new edge required.",
        "turn": "t3"
      },
      {
        "pmid": "1473879",
        "used": true,
        "access": "excerpt_only",
        "reason": "Second human oral-PK study; added as a corroborating citation to the delivery edge e1.",
        "turn": "t3"
      },
      {
        "pmid": "14965012",
        "used": true,
        "access": "excerpt_only",
        "reason": "Open-label human Pramistar study in cerebrovascular memory disorders; new clinical-effect node pn_cvi (p19), graded E2 (uncontrolled).",
        "turn": "t3"
      },
      {
        "pmid": "18418926",
        "used": true,
        "access": "excerpt_only",
        "reason": "Human concussion trial showing better orientation recovery with pramistar; added as corroborating citation to the brain-injury memory edge e15.",
        "turn": "t3"
      },
      {
        "pmid": "2610714",
        "used": true,
        "access": "excerpt_only",
        "reason": "Pramiracetam-specific reversal of scopolamine-induced BBB choline-transport changes; new node pn_bbb_choline (p15), E3.",
        "turn": "t3"
      },
      {
        "pmid": "3785583",
        "used": false,
        "access": "excerpt_only",
        "reason": "Pramiracetam included, but footshock-induced analgesia as an avoidance-learning proxy is a tangential behavioral paradigm that does not map cleanly to
a new mechanistic edge beyond the existing cholinergic-memory pathway.",
        "turn": "t3"
      },
      {
        "pmid": "3035858",
        "used": true,
        "access": "excerpt_only",
        "reason": "Pramiracetam-specific: confirms HACU increase (strengthens e2) AND shows no change in striatal DA/HVA (new p16); corrects the prior dopaminergic 'not
found' entry.",
        "turn": "t3"
      },
      {
        "pmid": "1410129",
        "used": false,
        "access": "title_only",
        "reason": "Concerns corticosteroid blockade of 'nootropics and cholinomimetics' generically; cannot confirm pramiracetam was among the tested agents, so it does
not transfer. Corroborates the corticosteroid/MR dependency (e3/e13) only at class level.",
        "turn": "t3"
      },
      {
        "pmid": "19145827",
        "used": false,
        "access": "title_only",
        "reason": "'Nootropic agents' in concussion-related asthenic syndrome, but the specific agent(s) are not confirmed as pramiracetam from the title; cannot transfer.",
        "turn": "t3"
      },
      {
        "pmid": "4043326",
        "used": true,
        "access": "excerpt_only",
        "reason": "Pramiracetam-specific therapeutic window across behavior, EEG, and single-neuron firing; new node pn_eeg_firing (p17), independently confirming the
inverted-U.",
        "turn": "t3"
      },
      {
        "pmid": "4065299",
        "used": true,
        "access": "excerpt_only",
        "reason": "Pramiracetam-specific amelioration of aged-rat quantitative-EEG arousal deficit; new node pn_arousal (p18), E3.",
        "turn": "t3"
      },
      {
        "pmid": "2782009",
        "used": true,
        "access": "excerpt_only",
        "reason": "Pramiracetam-specific hypoxia/epileptic after-discharge study in young rats; added as corroborating citation to the hypoxia edge p11.",
        "turn": "t3"
      }
    ],
    "searched_not_found": [
      {
        "topic": "Pramiracetam effect on monoamine (dopamine/serotonin) neurotransmission and reward/motivation/anhedonia",
        "detail": "Searched dopamine/serotonin microdialysis, reward behavior, and reward circuitry for pramiracetam; found only generic reward reviews and
aniracetam-specific nAChR-mediated dopaminergic facilitation. No pramiracetam-specific monoaminergic or reward data; no edge added.",
        "turn": "t2"
      },
      {
        "topic": "Pramiracetam-specific gene/protein expression (BDNF, CREB, c-fos/Arc, immediate-early genes)",
        "detail": "Searched gene/protein expression and synthesis effects; only class/general memory-consolidation literature retrieved. No primary pramiracetam
transcriptomic/proteomic study found; downstream plasticity nodes remain E6 inferred.",
        "turn": "t2"
      },
      {
        "topic": "Russian/Eastern-European primary pramiracetam mechanism studies",
        "detail": "Searched translated Eastern-bloc literature (Bulletin of Experimental Biology and Medicine, Advances in Gerontology, Neuroscience and Behavioral
Physiology); no indexed pramiracetam primary mechanistic articles returned in the database.",
        "turn": "t2"
      },
      {
        "topic": "Off-target receptor/enzyme/transporter/channel binding affinity for pramiracetam (Ki/IC50 at GABA, muscarinic/nicotinic, glutamate, sigma, monoamine
transporters, AChE/ChAT)",
        "detail": "Searched receptor/enzyme affinity and ACh-synthesis/degradation enzymes; no direct binding constants for pramiracetam at any receptor; its action
remains functional HACU enhancement only (no ChAT/AChE inhibition demonstrated).",
        "turn": "t2"
      },
      {
        "topic": "Pramiracetam hormone/endocrine effects beyond the permissive MR dependency",
        "detail": "Searched hormone-level effects; found only the adrenal-steroid/aldosterone-receptor permissive requirement (class). No cortisol/aldosterone/thyroid
level measurements for pramiracetam.",
        "turn": "t2"
      },
      {
        "topic": "Pramiracetam motor adverse effects (akathisia, EPS, dyskinesia) and overdose/toxicology",
        "detail": "Searched EPS/akathisia/dyskinesia and toxicology/case reports; only 'wide margin of safety in animals' (PMID:6716406) and anecdotal misuse harms
(agitation, dysphoria, diarrhoea; PMID:35182350, E0/anecdotal) found. No drug-induced movement disorder or overdose toxicology specific to pramiracetam.",
        "turn": "t2"
      },
      {
        "topic": "Pramiracetam-specific chronic tolerance/withdrawal/rebound",
        "detail": "Searched chronic dosing, downregulation, withdrawal; only piracetam EEG desensitization after repeated dosing (PMID:21414388, added as class edge p12).
No pramiracetam-specific tolerance or discontinuation data.",
        "turn": "t2"
      },
      {
        "topic": "CORRECTION — pramiracetam dopaminergic/monoaminergic effect",
        "detail": "My 2nd-pass entry 'no pramiracetam-specific monoaminergic/reward data' is now SUPERSEDED: PMID:3035858 directly tested pramiracetam and found NO change
in striatal dopamine or HVA despite increased HACU (added as p16). This is a negative dopaminergic result, not absence of data. Reward/anhedonia behavior per se still
untested.",
        "turn": "t3"
      },
      {
        "topic": "CORRECTION — pramiracetam expression-level / NOS data",
        "detail": "My prior 'no primary pramiracetam transcriptomic/proteomic study' is now SUPERSEDED: PMID:8557218 shows increased NOS activity and NOS mRNA (added as
p14), and PMID:41759019 measured brain neuroprotection markers (p20). BDNF/CREB/c-fos/Arc expression specifically remains untested for pramiracetam.",
        "turn": "t3"
      },
      {
        "topic": "CORRECTION — Eastern-European clinical literature",
        "detail": "My prior 'no indexed Eastern-bloc pramiracetam primary articles' is partially SUPERSEDED by Ukrainian Lik Sprava clinical studies (PMID:14965012,
PMID:18418926) and Czech Act Nerv Super animal work (PMID:2782009, PMID:3035858). Translated Russian bioregulator journals (Bull Exp Biol Med, Advances in Gerontology)
still returned no pramiracetam primary mechanism papers.",
        "turn": "t3"
      },
      {
        "topic": "Pramiracetam receptor/transporter binding constants",
        "detail": "Still no Ki/IC50/EC50 or occupancy at any receptor, channel, or transporter (including CHT1/SLC5A7 itself); all actions remain functional, not
binding-defined.",
        "turn": "t3"
      },
      {
        "topic": "Pramiracetam drug-induced movement disorders and overdose toxicology",
        "detail": "No akathisia/EPS/dyskinesia, overdose, or formal toxicology reports specific to pramiracetam were found among these 15 papers; PMID:6716406 reiterates
only a wide animal safety margin and good human tolerability.",
        "turn": "t3"
      },
      {
        "topic": "Pramiracetam chronic tolerance/withdrawal/rebound",
        "detail": "Still no pramiracetam-specific chronic desensitization, downregulation, or discontinuation data; the tolerance inference (p12) remains piracetam-class
only.",
        "turn": "t3"
      }
    ],
    "conflicts": [],
    "unresolved": [],
    "reconciled": [
      {
        "edges": [
          "e14",
          "e15",
          "e16",
          "p19",
          "e17"
        ],
        "resolution": "Apparent disagreement over whether pramiracetam improves memory is population/model-dependent, not a true sign conflict. Positive effects hold in
post-traumatic/anoxic brain injury (e15, E1), age-associated cognitive impairment (e16, E1), chronic cerebrovascular insufficiency (p19, E2) and scopolamine-induced
amnesia (e14, E1); the Alzheimer's-disease edge (e17) is sign 0 (no meaningful benefit). The edges are already separated by disjoint condition.applies_when
(disease/model), so no sign or grade change is required; e17 is retained as a secondary negative clinical edge.",
        "turn": "t4"
      },
      {
        "edges": [
          "e4",
          "p1",
          "p17",
          "p12"
        ],
        "resolution": "The AMPA/glutamatergic-EEG branch (e4 class PAM, p1 AMPA-gated Ca2+ influx, p17 behaviour/EEG/single-unit therapeutic window) describes ACUTE,
dose-restricted (inverted-U) facilitation, whereas p12 (feedback:true) describes LOSS of the EEG effect after repeated dosing. These are reconciled by time course — acute
activation versus chronic desensitization/tolerance — rather than by opposing signs on the same target; condition.applies_when (acute vs repeated) already distinguishes
them.",
        "turn": "t4"
      },
      {
        "edges": [
          "e2",
          "e5",
          "e16"
        ],
        "resolution": "The core high-affinity-choline-uptake spine (e2, e5) and its downstream memory output (e16) carry only E4/E2 grades at the molecular step, so
despite being the compound's defining mechanism they are placed in the SECONDARY core rather than primary, which is reserved for E1–E3 causal-path edges. No contradiction
in sign or direction; this is a legibility/grade reconciliation keeping the defining mechanism inside the readable core.",
        "turn": "t4"
      }
    ]
  },
  "akathisia": {
    "akathisia_version": "2.1",
    "compound": "Pramiracetam HCl",
    "eps_inventory": [
      {
        "condition": "Akathisia (antipsychotic/neuroleptic-induced, acute and tardive)",
        "what_is_documented": "No study evaluates pramiracetam as a cause of, or treatment for, akathisia. The parent racetam piracetam is listed in narrative reviews as
a rarely used option for treatment-refractory akathisia, with no controlled data; piracetam was not included in the 2024/2026 akathisia network meta-analyses.
Pramiracetam itself is not named among drugs causing akathisia.",
        "states": [
          "acute",
          "tardive",
          "chronic_persistent"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": null,
            "title": "Akathisia: A Comprehensive Review and Treatment Summary",
            "year": 1994
          },
          {
            "id": null,
            "title": "Managing Antipsychotic-Induced Acute and Chronic Akathisia",
            "year": 2000
          },
          {
            "id": null,
            "title": "The Pharmacologic Treatment of Neuroleptic-Induced Akathisia",
            "year": 1990
          }
        ],
        "inferred": true
      },
      {
        "condition": "Tardive dyskinesia (antipsychotic-induced)",
        "what_is_documented": "Pramiracetam has never been studied for TD. Class-level evidence exists only for piracetam (one small crossover RCT, conflicting with
Cochrane re-analysis) and levetiracetam (one parallel RCT, positive). No report describes pramiracetam causing TD.",
        "states": [
          "tardive"
        ],
        "grade": "E1",
        "citations": [
          {
            "id": null,
            "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
            "year": 2007
          },
          {
            "id": null,
            "title": "Miscellaneous treatments for antipsychotic-induced tardive dyskinesia",
            "year": 2018
          },
          {
            "id": null,
            "title": "Effects of Levetiracetam on Tardive Dyskinesia: A Randomized, Double-Blind, Placebo-Controlled Study",
            "year": 2008
          }
        ],
        "inferred": false
      },
      {
        "condition": "Tardive parkinsonism",
        "what_is_documented": "Not studied for pramiracetam. In the single piracetam TD crossover RCT, the ESRS tardive parkinsonism subscale improved (−8.7 vs −0.6,
p=0.001), but this is piracetam, not pramiracetam, and is contested by the Cochrane first-phase re-analysis.",
        "states": [
          "tardive"
        ],
        "grade": "E1",
        "citations": [
          {
            "id": null,
            "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
            "year": 2007
          }
        ],
        "inferred": false
      },
      {
        "condition": "Drug-induced parkinsonism / dystonia / withdrawal-emergent dyskinesia",
        "what_is_documented": "No located study addresses pramiracetam or racetams as cause or treatment for these conditions.",
        "states": [
          "acute",
          "withdrawal"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": null,
            "title": "Drug-Induced Dyskinesia, Part 2: Treatment of Tardive Dyskinesia",
            "year": 2016
          }
        ],
        "inferred": true
      },
      {
        "condition": "Cortical myoclonus / progressive myoclonus epilepsy (not drug-induced)",
        "what_is_documented": "Out of the drug-induced scope but documents the class motor profile: piracetam (and levetiracetam) are first-line for cortical myoclonus;
pramiracetam itself has no myoclonus data. Included only to show the class is used to suppress, not provoke, hyperkinesia.",
        "states": [],
        "grade": "E1",
        "citations": [
          {
            "id": null,
            "title": "Piracetam Relieves Symptoms in Progressive Myoclonus Epilepsy: A Multicentre, Randomised, Double Blind, Crossover Study Comparing the Efficacy and
Safety of Three Dosages of Oral Piracetam With Placebo",
            "year": 1998
          }
        ],
        "inferred": false
      }
    ],
    "states": {
      "acute": {
        "evidence_status": "insufficient",
        "findings": [
          {
            "finding": "Pramiracetam is not named as a cause of acute akathisia or acute EPS; across PK (400-1600 mg), TBI/anoxia (400 mg TID), and Alzheimer (up to 4000
mg) studies the reported adverse effects were GI/CNS (gastralgia, pyrosis, nausea, dizziness, lower-extremity cramps, irritability, insomnia) with no movement-disorder
events reported.",
            "context": {
              "population": "healthy volunteers; head-injury/anoxia; Alzheimer's disease",
              "scale": null,
              "latency": null,
              "reversibility": null,
              "phenomenology": "objective"
            },
            "grade": "E1",
            "citations": [
              {
                "id": null,
                "title": "Pharmacokinetics of Oral Pramiracetam in Normal Volunteers",
                "year": 1985
              },
              {
                "id": null,
                "title": "Placebo-Controlled Study of Pramiracetam in Young Males With Memory and Cognitive Problems Resulting From Head Injury and Anoxia",
                "year": 1991
              },
              {
                "id": null,
                "title": "Nootropic Drugs in Alzheimer's Disease: Symptomatic Treatment With Pramiracetam",
                "year": 1991
              }
            ],
            "inferred": false
          },
          {
            "finding": "Piracetam (class) is listed among less commonly prescribed agents that may be tried in treatment-refractory acute akathisia, but no trial design
or outcome data are given; it was not included in recent akathisia network meta-analyses.",
            "context": {
              "population": "antipsychotic-treated patients",
              "scale": null,
              "latency": null,
              "reversibility": null,
              "phenomenology": null
            },
            "grade": "E6",
            "citations": [
              {
                "id": null,
                "title": "Akathisia: A Comprehensive Review and Treatment Summary",
                "year": 1994
              },
              {
                "id": null,
                "title": "The Pharmacologic Treatment of Neuroleptic-Induced Akathisia",
                "year": 1990
              }
            ],
            "inferred": true
          }
        ]
      },
      "tardive": {
        "evidence_status": "conflicting",
        "findings": [
          {
            "finding": "Pramiracetam: no study located — not studied for tardive syndromes in either direction.",
            "context": {
              "population": null,
              "scale": null,
              "latency": null,
              "reversibility": null,
              "phenomenology": null
            },
            "grade": "E6",
            "citations": [
              {
                "id": null,
                "title": "Drug-Induced Dyskinesia, Part 2: Treatment of Tardive Dyskinesia",
                "year": 2016
              }
            ],
            "inferred": true
          },
          {
            "finding": "Positive side (class): piracetam 4800 mg/day added to antipsychotics reduced ESRS TD subscale (−3.0 vs +0.2, p=0.003) and CGI (−1.1 vs −0.1,
p=0.004) in a 9-week crossover RCT (n=40).",
            "context": {
              "population": "schizophrenia/schizoaffective with DSM-IV-TR TD",
              "scale": "ESRS, CGI",
              "latency": null,
              "reversibility": null,
              "phenomenology": "objective"
            },
            "grade": "E1",
            "citations": [
              {
                "id": null,
                "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover
Study",
                "year": 2007
              }
            ],
            "inferred": false
          },
          {
            "finding": "Null side (class): Cochrane, using only first-phase data from the same crossover trial (carry-over risk; high risk of bias), found no difference
vs placebo on ESRS dyskinesia (MD −0.70, 95% CI −4.30 to 2.90) or CGI; the 2025 network meta-analysis did not find piracetam efficacious.",
            "context": {
              "population": "schizophrenia with TD",
              "scale": "ESRS, CGI, AIMS",
              "latency": null,
              "reversibility": null,
              "phenomenology": "objective"
            },
            "grade": "E1",
            "citations": [
              {
                "id": null,
                "title": "Miscellaneous treatments for antipsychotic-induced tardive dyskinesia",
                "year": 2018
              },
              {
                "id": null,
                "title": "Efficacy and acceptability of pharmacological interventions for tardive dyskinesia in people with schizophrenia or mood disorders: a systematic
review and network meta-analysis",
                "year": 2025
              }
            ],
            "inferred": false
          }
        ]
      },
      "withdrawal": {
        "evidence_status": "not_studied",
        "findings": []
      },
      "chronic_persistent": {
        "evidence_status": "not_studied",
        "findings": [
          {
            "finding": "No data on pramiracetam or racetams in persistent (>3 month) or tardive akathisia. For context, tardive akathisia persists a mean 2.7 years after
D2-antagonist discontinuation with only ~33% complete remission, and responds to VMAT2 depleters — none of which involves racetams.",
            "context": {
              "population": "tardive akathisia cohort",
              "scale": null,
              "latency": null,
              "reversibility": "persistent after drug stop",
              "phenomenology": "both"
            },
            "grade": "E6",
            "citations": [
              {
                "id": null,
                "title": "Tardive Akathisia: An Analysis of Clinical Features and Response to Open Therapeutic Trials",
                "year": 1989
              },
              {
                "id": null,
                "title": "The Epidemiology of Drug-Induced Akathisia: Part II. Chronic, Tardive, and Withdrawal Akathisias",
                "year": 1995
              }
            ],
            "inferred": true
          }
        ]
      }
    },
    "mechanisms": [
      {
        "chain": "Pramiracetam increases high-affinity choline transporter (CHT1/SLC5A7) activity and choline/acetylcholine supply, enhancing septohippocampal cholinergic
neurotransmission; because a striatal dopamine–acetylcholine imbalance underlies TD/akathisia and increasing cholinergic tone (anticholinergic withdrawal) can worsen TD,
a cholinergic-facilitating agent is directionally relevant but of unproven and possibly bidirectional effect.",
        "node_ids": [
          "n_prami",
          "n_cht1",
          "n_ach",
          "n_choltx"
        ],
        "states": [
          "tardive"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": null,
            "title": "Modulation of Sodium-Coupled Choline Transporter CHT Function in Health and Disease",
            "year": 2020
          },
          {
            "id": null,
            "title": "An Evidence-Based Update on Anticholinergic Use for Drug-Induced Movement Disorders",
            "year": 2024
          }
        ],
        "inferred": true
      },
      {
        "chain": "Pramiracetam activates neuronal nitric oxide synthase (nNOS/NOS1). In animal models chronic haloperidol upregulates striatal nNOS, an NR2B–nNOS–Src
feedback loop drives dyskinesia, and nNOS inhibition (7-nitroindazole) reduces L-DOPA-induced dyskinesia and vacuous chewing movements; an nNOS-activating drug therefore
maps onto a pathway implicated in tardive dyskinesia, direction untested for pramiracetam.",
        "node_ids": [
          "n_prami",
          "o_nnos"
        ],
        "states": [
          "tardive"
        ],
        "grade": "E3",
        "citations": [
          {
            "id": null,
            "title": "Elevated Neuronal Nitric Oxide Synthase Expression in Chronic Haloperidol-Treated Rats",
            "year": 2003
          },
          {
            "id": null,
            "title": "Effects of Prolonged Neuronal Nitric Oxide Synthase Inhibition on the Development and Expression of L-Dopa-Induced Dyskinesia in 6-Ohda-Lesioned Rats",
            "year": 2015
          }
        ],
        "inferred": true
      },
      {
        "chain": "Pramiracetam engages AMPA receptors (GluA2/GluA3). Altered synaptic GluA2/3-versus-GluA1 ratios and Ca2+-permeable (GluA2-lacking) AMPA receptors are
drivers of dyskinesia induction/expression in MPTP and 6-OHDA models; AMPA modulation is thus a mechanistically plausible link to hyperkinetic drug-induced movement
disorders, not demonstrated for pramiracetam.",
        "node_ids": [
          "n_prami",
          "n_ampa"
        ],
        "states": [
          "tardive"
        ],
        "grade": "E3",
        "citations": [
          {
            "id": null,
            "title": "Calcium-Permeable AMPA Receptors Are Involved in the Induction and Expression of L-Dopa-Induced Dyskinesia in Parkinson's Disease",
            "year": 2010
          },
          {
            "id": null,
            "title": "Changes of AMPA Receptors in MPTP Monkeys With Levodopa-Induced Dyskinesias",
            "year": 2010
          }
        ],
        "inferred": true
      },
      {
        "chain": "In rats pramiracetam does not change striatal dopamine or HVA levels, arguing against a classical presynaptic/postsynaptic dopaminergic mechanism for
EPS; by contrast high-dose piracetam increased catecholamine metabolite turnover and potentiated haloperidol catalepsy, a theoretical class-level pro-parkinsonian signal
not reproduced for pramiracetam.",
        "node_ids": [
          "n_prami",
          "pn_da_nochange"
        ],
        "states": [
          "acute"
        ],
        "grade": "E3",
        "citations": [
          {
            "id": null,
            "title": "Effects of Piracetam on the Central Dopaminergic Transmission",
            "year": 1981
          },
          {
            "id": null,
            "title": "Effects of Piracetam on Brain Monoamine Metabolism and Serum Prolactin Levels in the Rat",
            "year": 1979
          }
        ],
        "inferred": true
      },
      {
        "chain": "Pramiracetam activates the mineralocorticoid (aldosterone) receptor NR3C2, which in brain modulates neuroinflammation, oxidative stress, and
dopamine/glutamate/GABA signaling; no literature links NR3C2 to akathisia or TD, so any relevance is indirect and entirely hypothetical.",
        "node_ids": [
          "n_prami",
          "n_mr"
        ],
        "states": [],
        "grade": "E6",
        "citations": [
          {
            "id": null,
            "title": "The Neuronal Mineralocorticoid Receptor: From Cell Survival to Neurogenesis",
            "year": 2014
          },
          {
            "id": null,
            "title": "Identification of astrocyte regulators by nucleic acid cytometry",
            "year": 2023
          }
        ],
        "inferred": true
      },
      {
        "chain": "Pramiracetam facilitates motor nerve terminal excitability/neuromuscular transmission (shared with piracetam, antagonizing hemicholinium-3 lethality), a
peripheral cholinergic motor effect distinct from central basal-ganglia EPS circuitry and not shown to produce akathisia or dyskinesia.",
        "node_ids": [
          "n_prami",
          "pn_nmj"
        ],
        "states": [],
        "grade": "E3",
        "citations": [
          {
            "id": null,
            "title": "Facilitatory Effects of Piracetam on Excitability of Motor Nerve Terminals and Neuromuscular Transmission",
            "year": 1987
          }
        ],
        "inferred": false
      }
    ],
    "biomarkers": [
      {
        "marker": "Serum iron / ferritin",
        "measure": "Low serum iron and ferritin in akathisia (meta-analytic SMD ≈ −0.49 to −0.59)",
        "rationale": "Iron deficiency is the most replicated peripheral biomarker of akathisia and interacts with D2 receptor function; relevant as an outcome/stratifier
in any akathisia mechanism study, not a pramiracetam target.",
        "grade": "E1",
        "citations": [
          {
            "id": null,
            "title": "Iron Homeostasis Alterations and Risk for Akathisia in Patients Treated With Antipsychotics: A Systematic Review and Meta-Analysis of
Cross-Sectional Studies",
            "year": 2020
          },
          {
            "id": null,
            "title": "The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis",
            "year": 2026
          }
        ]
      },
      {
        "marker": "Striatal dopamine D2/D3 receptor occupancy and availability",
        "measure": "PET D2 occupancy >75-80% associated with akathisia/EPS; D3 (not D2) upregulation correlates with TD in primates",
        "rationale": "Core dopaminergic readout of EPS/TD risk; pramiracetam's documented lack of striatal dopamine change makes this a discriminating biomarker for
whether it has any dopaminergic liability.",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Upregulation of dopamine D3, not D2, receptors correlates with tardive dyskinesia in a primate model",
            "year": 2014
          }
        ]
      },
      {
        "marker": "Oxidative-stress markers (CSF superoxide dismutase, protein carbonyls)",
        "measure": "Reduced CSF SOD (inversely correlated with TD severity) and elevated protein carbonyls in TD",
        "rationale": "Oxidative neuronal injury is the leading explanation for TD persistence after drug withdrawal; directly testable against pramiracetam's nNOS/NO
activity.",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Markers of Glutamatergic Neurotransmission and Oxidative Stress Associated With Tardive Dyskinesia",
            "year": 1998
          },
          {
            "id": null,
            "title": "Tardive Dyskinesia Development, Superoxide Dismutase Levels, and Relevant Genetic Polymorphisms",
            "year": 2022
          }
        ]
      },
      {
        "marker": "Beta-2 adrenergic receptor density on peripheral mononuclear cells",
        "measure": "Higher beta-2 receptor density in neuroleptic-induced akathisia (p=0.008)",
        "rationale": "Peripheral index of the noradrenergic overactivity implicated in akathisia (and basis for propranolol efficacy); an accessible biomarker for
akathisia mechanism studies.",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Beta 2-Receptor Density on Mononuclear Blood Cells in Patients Suffering From Neuroleptic-Induced Akathisia (NIA)",
            "year": 1996
          }
        ]
      }
    ],
    "human_reports": [
      {
        "type": "RCT",
        "finding": "Pramiracetam itself: no human report of akathisia or any drug-induced movement disorder; cognition trials (Alzheimer's up to 4000 mg; TBI/anoxia 400
mg TID; PK up to 1600 mg) recorded only GI/CNS adverse effects and no motor events.",
        "citations": [
          {
            "id": null,
            "title": "Pharmacokinetics of Oral Pramiracetam in Normal Volunteers",
            "year": 1985
          },
          {
            "id": null,
            "title": "Nootropic Drugs in Alzheimer's Disease: Symptomatic Treatment With Pramiracetam",
            "year": 1991
          }
        ]
      },
      {
        "type": "RCT",
        "finding": "Piracetam (class) for TD: one crossover RCT (n=40) reported benefit, but Cochrane first-phase re-analysis found no significant effect; interpretation
conflicts.",
        "citations": [
          {
            "id": null,
            "title": "Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover Study",
            "year": 2007
          },
          {
            "id": null,
            "title": "Miscellaneous treatments for antipsychotic-induced tardive dyskinesia",
            "year": 2018
          }
        ]
      },
      {
        "type": "RCT",
        "finding": "Levetiracetam (class) for TD: 12-week parallel RCT (n=50) showed 43.5% vs 18.7% AIMS reduction (p=0.022); evidence still rated insufficient for
routine use.",
        "citations": [
          {
            "id": null,
            "title": "Effects of Levetiracetam on Tardive Dyskinesia: A Randomized, Double-Blind, Placebo-Controlled Study",
            "year": 2008
          }
        ]
      },
      {
        "type": "pharmacovigilance",
        "finding": "No pharmacovigilance or case literature identifying pramiracetam as a cause of akathisia, dystonia, dyskinesia, or parkinsonism; racetams are absent
from standard drug-induced movement disorder causative lists. Uncontrolled nootropic-user reports describe piracetam 'restlessness/psychomotor agitation,' not
characterized as akathisia.",
        "citations": [
          {
            "id": null,
            "title": "Recent Developments in Drug-Induced Movement Disorders: A Mixed Picture",
            "year": 2019
          },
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
        "question": "Does pramiracetam's nNOS/NOS1 activation aggravate or protect against tardive dyskinesia, given that chronic-neuroleptic nNOS upregulation and the
NR2B-nNOS-Src loop are pro-dyskinetic while NO donors can prevent haloperidol-induced orofacial dyskinesia (bidirectional)?",
        "study_that_would_answer_it": "Rodent haloperidol vacuous-chewing-movement / 6-OHDA L-DOPA-dyskinesia model with chronic pramiracetam co-administration, measuring
striatal nNOS activity, VCM counts, and FosB/ΔFosB."
      },
      {
        "question": "Does cholinergic facilitation via CHT1 upregulation by pramiracetam modulate akathisia or persistent/tardive syndromes, given that enhancing striatal
cholinergic tone can worsen TD?",
        "study_that_would_answer_it": "Controlled animal study pairing pramiracetam with a D2 antagonist, quantifying striatal ACh/CHT surface expression against
orofacial dyskinesia and locomotor-restlessness readouts."
      },
      {
        "question": "Is pramiracetam of any benefit in treatment-refractory persistent/tardive akathisia, where the class precedent is limited to anecdotal piracetam
mentions and VMAT2 depleters dominate?",
        "study_that_would_answer_it": "A small randomized, placebo-controlled add-on trial in patients with chronic/tardive akathisia using the Barnes Akathisia Rating
Scale as primary endpoint."
      }
    ],
    "_article_id": "<id>",
    "_prompt": "AKATHISIA_PROMPT_V2_1.txt",
    "_asked_at": "2026-10-14T23:40:52.549Z",
    "_digest": {
      "nodes": 26,
      "edges": 25,
      "core_edges": 23,
      "eps_nodes": 2
    },
    "_summary": "Pramiracetam itself has an empty movement-disorder record: no human or animal source documents it causing or treating akathisia, dystonia, dyskinesia,
tardive syndromes, or drug-induced parkinsonism, and its only documented adverse effects are GI/CNS.\n\nEverything actionable is class-level and about treatment, not
causation — piracetam in TD is conflicting (positive crossover RCT vs null Cochrane re-analysis), levetiracetam in TD is modestly positive, and piracetam appears only as
an anecdotal refractory-akathisia option; none involves pramiracetam.\n\nThe compound's targets (nNOS, CHT1/cholinergic, AMPA GluA2/3) map onto well-described
TD/dyskinesia pathways and its lack of striatal dopamine change argues against a classical EPS mechanism, but every such link is inferred (E6) and directionally untested
for pramiracetam.\n\nWould it be useful to examine the preclinical nNOS/nitric-oxide evidence in tardive dyskinesia models more closely, since that is where
pramiracetam's targets and persistent-dyskinesia biology intersect most directly?"
  }
}

## Historical v2 selections (challenge, not ground truth)

{
  "file": "pathways/rank/ratings-v2/ratings-08b.json",
  "rating": {
    "id": "pram",
    "st": {
      "acute": {
        "anti": [],
        "pro": [],
        "ten": "no movement AEs in pramiracetam's own trials (i:0) - negative existence; class piracetam listed as refractory-akathisia option without data (i:1)"
      },
      "tardive": {
        "anti": [
          {
            "s": "tardive",
            "i": 1,
            "prov": "class",
            "why": "piracetam crossover RCT 'reduced ESRS TD subscale' (-3.0 vs +0.2, p=0.003)"
          },
          {
            "s": "human",
            "i": 2,
            "prov": "class",
            "why": "levetiracetam RCT: '43.5% vs 18.7% AIMS reduction' (p=0.022)"
          },
          {
            "s": "inv",
            "i": 2,
            "prov": "class",
            "why": "class RCT: ESRS tardive parkinsonism '-8.7 vs -0.6, p=0.001' (piracetam, not pramiracetam)"
          }
        ],
        "pro": [
          {
            "s": "mech",
            "i": 1,
            "prov": "inferred",
            "why": "activates nNOS; NR2B-nNOS-Src loop 'drives dyskinesia', inhibition reduces LID - inferred pro-TD, untested"
          }
        ],
        "ten": "class split: crossover positive (i:1) vs Cochrane first-phase null (i:2); cholinergic arm 'possibly bidirectional' (mech i:0); AMPA arm direction unstated
(mech i:2)"
      },
      "withdrawal": {
        "anti": [],
        "pro": [],
        "ten": null
      },
      "chronic_persistent": {
        "anti": [],
        "pro": [],
        "ten": null
      }
    },
    "par": "Borrowed class direction throughout; pramiracetam's own motor record empty. Cross-record: IDRA-21 sibling infers pro-dyskinetic AMPA Ca2+ flux; M1-PAM sibling
infers cholinergic facilitation pro-movement; pramiracetam's own directions unstated."
  }
}

END OF COMPLETE PACKET
