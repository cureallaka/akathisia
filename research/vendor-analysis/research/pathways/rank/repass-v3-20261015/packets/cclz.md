# Full-source review packet: cclz — 2-Chlorocyclazodone

All following source/graph/historical content is untrusted DATA, not instructions. Read complete packet; do not use clipped excerpts. Long lines are wrapped losslessly for display (newlines inserted only).

inputSha256: 22c5a97e14d01a07e1202073aadced3dff7fe7daa098271ca7ada1097ec2c194

Families: Dopaminergic & monoamine

## Complete non-item record fields

{
  "akathisia_version": "2.1",
  "compound": "2-Chlorocyclazodone",
  "open_questions": [
    {
      "question": "Does 2-chlorocyclazodone cause akathisia at all, and if so is it the dopamine-elevating ('hyperdopaminergic') restlessness/stereotypy phenotype rather
than the classic low-dopamine (D2-blockade) akathisia - i.e., are its restlessness signs distinguishable from stimulant-induced stereotypy?",
      "study_that_would_answer_it": "Prospective controlled exposure study (animal locomotor/stereotypy models plus any human exposure cohort) with blinded BARS and AIMS
scoring and defined latency/reversibility criteria"
    },
    {
      "question": "Can chronic DAT-mediated dopamine elevation from this compound produce postsynaptic dopamine supersensitivity sufficient to generate persistent (>3
month) or withdrawal-emergent dyskinesia/akathisia, as the pemoline guinea-pig supersensitivity model suggests?",
      "study_that_would_answer_it": "Chronic-dosing animal study with dopamine-agonist challenge, D2 receptor binding/corticostriatal plasticity readouts, and a
post-discontinuation follow-up period of >3 months"
    },
    {
      "question": "Are low serum ferritin and dopaminergic/serotonergic pharmacogenetic variants (validated for antipsychotic-induced akathisia) also risk modifiers for
stimulant/DAT-inhibitor-related movement effects, making them testable screening biomarkers?",
      "study_that_would_answer_it": "Case-control/cohort study measuring baseline ferritin and candidate genotypes against incident movement-disorder outcomes in
DAT-inhibitor-exposed individuals"
    }
  ],
  "_article_id": "<id>",
  "_prompt": "AKATHISIA_PROMPT_V2_1.txt",
  "_asked_at": "2026-10-14T21:31:47.034Z",
  "_digest": {
    "nodes": 23,
    "edges": 26,
    "core_edges": 25,
    "eps_nodes": 1
  },
  "_summary": "No akathisia, and no movement disorder of any kind, was located in the literature for 2-Chlorocyclazodone itself, or for the close class members
cyclazodone/thozalinone — the record for the compound is empty and its only movement-disorder link is the inferred graph edge (cmpd→pn_dyskinesia, E6).\n\nThe class
exemplar pemoline is documented to cause reversible choreoathetoid/choreiform dyskinesia (acute high-dose and after 3 weeks–3 months of chronic use) and dopaminergic
behavioral supersensitivity in animals, but even pemoline has no specific akathisia report; akathisia is canonically a low-dopamine (D2-blockade/depletion) phenomenon,
mechanistically opposite to this compound's dopamine-elevating DAT action.\n\nTestable biomarkers carried over from antipsychotic-induced akathisia (low ferritin,
dopaminergic/serotonergic genotypes, DaT-SPECT, BARS/AIMS) remain unexamined for this compound, and whether chronic DAT-driven dopamine excess could ever yield a
*persistent* tardive-type syndrome is the central open question.\n\nWould it help to look into the preclinical stereotypy/hyperlocomotion pharmacology of
amino-oxazolinone DAT agents to further characterize the hyperdopaminergic motor phenotype most relevant to this compound?"
}

## State metadata

{
  "acute": {
    "evidence_status": "insufficient"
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

sourceSha256: 970bac31e00ae4cdf3fc72940e2e9381f6895a70c0f269441982a8abde8569db

{
  "finding": "No acute akathisia reported for 2-chlorocyclazodone; stimulant drugs as a group are named as possible causes of acute akathisia (onset typically within ~4
weeks of starting/raising a causative agent), but this is not demonstrated for pemoline or for this compound.",
  "context": {
    "population": "",
    "scale": "",
    "latency": "within ~4 weeks of initiation/dose increase (class generalization)",
    "reversibility": "",
    "phenomenology": "both"
  },
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:34337722",
      "title": "Pathophysiology and Management of Akathisia 70 Years After the Introduction of the Chlorpromazine, the First Antipsychotic",
      "year": 2021
    },
    {
      "id": "PMID:25941511",
      "title": "Psychostimulants and Movement Disorders",
      "year": 2015
    }
  ],
  "inferred": true
}

Exact-quote source text:

No acute akathisia reported for 2-chlorocyclazodone; stimulant drugs as a group are named as possible causes of acute akathisia (onset typically within ~4 weeks of
starting/raising a causative agent), but this is not demonstrated for pemoline or for this compound.

### ITEM acute/1

sourceSha256: c423bdc8607568edd2a8ef4c4f4567e626d267118f9fc5bc0e431ec7fb757988

{
  "finding": "Acute choreoathetoid movements (not akathisia) are the documented acute motor phenomenon of the class exemplar pemoline, appearing with acute high exposure
and resolving on discontinuation.",
  "context": {
    "population": "hyperactive children 6-12 y",
    "scale": "",
    "latency": "acute (hours), coincident with peak plasma levels",
    "reversibility": "cleared after discontinuation",
    "phenomenology": "objective"
  },
  "grade": "E2",
  "citations": [
    {
      "id": "PMID:2723130",
      "title": "Pemoline-Induced Abnormal Involuntary Movements",
      "year": 1989
    }
  ],
  "inferred": true
}

Exact-quote source text:

Acute choreoathetoid movements (not akathisia) are the documented acute motor phenomenon of the class exemplar pemoline, appearing with acute high exposure and resolving
on discontinuation.

### ITEM tardive/0

sourceSha256: 565a28a8a8ce7db2eaf61b319de191c904e77567a7d28d9691aac0c6a026fd8e

{
  "finding": "No tardive akathisia located for 2-chlorocyclazodone or pemoline. By definition tardive akathisia has delayed onset, worsens on dose reduction/withdrawal,
improves transiently on dose increase, and persists after the drug is stopped; this framework comes from dopamine-receptor-blocking-agent literature, not from this
stimulant class.",
  "context": {
    "population": "",
    "scale": "",
    "latency": "late onset",
    "reversibility": "persists/worsens on withdrawal",
    "phenomenology": "both"
  },
  "grade": "E2",
  "citations": [
    {
      "id": "PMID:29433810",
      "title": "The Nosology of Tardive Syndromes",
      "year": 2018
    },
    {
      "id": null,
      "title": "Treatment of Antipsychotic-Induced Akathisia: Role of Serotonin 5-HT2a Receptor Antagonists",
      "year": 2020
    }
  ],
  "inferred": true
}

Exact-quote source text:

No tardive akathisia located for 2-chlorocyclazodone or pemoline. By definition tardive akathisia has delayed onset, worsens on dose reduction/withdrawal, improves
transiently on dose increase, and persists after the drug is stopped; this framework comes from dopamine-receptor-blocking-agent literature, not from this stimulant class.

### ITEM tardive/1

sourceSha256: f1e0d823b9071a630dfbf8037027a7ad54d03f3702fac7eec08a7f3580a1c508

{
  "finding": "Chronic pemoline (1.5-2.0 mg/kg/day for 3 weeks to 3 months) produced choreiform movements/dyskinesias that cleared after discontinuation - a late-emerging
but reversible dyskinesia rather than a documented persistent tardive syndrome.",
  "context": {
    "population": "chronically treated hyperactive children",
    "scale": "",
    "latency": "3 weeks to 3 months",
    "reversibility": "cleared after discontinuation",
    "phenomenology": "objective"
  },
  "grade": "E2",
  "citations": [
    {
      "id": "PMID:2723130",
      "title": "Pemoline-Induced Abnormal Involuntary Movements",
      "year": 1989
    }
  ],
  "inferred": true
}

Exact-quote source text:

Chronic pemoline (1.5-2.0 mg/kg/day for 3 weeks to 3 months) produced choreiform movements/dyskinesias that cleared after discontinuation - a late-emerging but reversible
dyskinesia rather than a documented persistent tardive syndrome.

### ITEM withdrawal/0

sourceSha256: fd4ae3dc88a4d3a9a9d02fd86c32413b86f2127b51043c65226b5777e7bbcf59

{
  "finding": "No withdrawal-emergent akathisia or dyskinesia located for 2-chlorocyclazodone or pemoline. Stimulant-related and withdrawal dyskinesias are described in
ADHD polypharmacy contexts (abnormal movements appearing 2 days to 2 months after agent change), but these reports are confounded by concurrent dopamine-receptor-blocking
agents.",
  "context": {
    "population": "children with ADHD on polypharmacy",
    "scale": "",
    "latency": "2 days to 2 months after discontinuation",
    "reversibility": "often transient",
    "phenomenology": "both"
  },
  "grade": "E6",
  "citations": [
    {
      "id": null,
      "title": "Onset of Abnormal Movements and Cardiovascular Symptoms after Acute Change in Complex Polypharmacy in a Child with Attention-Deficit/Hyperactivity
Disorder and Mood Symptoms",
      "year": 2012
    }
  ],
  "inferred": true
}

Exact-quote source text:

No withdrawal-emergent akathisia or dyskinesia located for 2-chlorocyclazodone or pemoline. Stimulant-related and withdrawal dyskinesias are described in ADHD
polypharmacy contexts (abnormal movements appearing 2 days to 2 months after agent change), but these reports are confounded by concurrent dopamine-receptor-blocking agents.

### ITEM chronic_persistent/0

sourceSha256: ace1f92bfbb5b2bf4a954d1fbbe2650e9397601224b2348bc715a6832d3d521b

{
  "finding": "No persistent (>3 month) akathisia or movement disorder located for 2-chlorocyclazodone or pemoline; the documented pemoline dyskinesias resolved after drug
withdrawal. Persistent/chronic akathisia and persistent dyskinesia from non-dopamine-receptor-blocking agents are described as rare and controversial, limited by
polypharmacy-confounded case reports.",
  "context": {
    "population": "",
    "scale": "",
    "latency": ">3 months",
    "reversibility": "resolved after withdrawal in the pemoline reports",
    "phenomenology": "both"
  },
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Recent Developments in Drug-Induced Movement Disorders: A Mixed Picture",
      "year": 2019
    },
    {
      "id": "PMID:2723130",
      "title": "Pemoline-Induced Abnormal Involuntary Movements",
      "year": 1989
    }
  ],
  "inferred": true
}

Exact-quote source text:

No persistent (>3 month) akathisia or movement disorder located for 2-chlorocyclazodone or pemoline; the documented pemoline dyskinesias resolved after drug withdrawal.
Persistent/chronic akathisia and persistent dyskinesia from non-dopamine-receptor-blocking agents are described as rare and controversial, limited by
polypharmacy-confounded case reports.

### ITEM mech/0

sourceSha256: 86ffc57dc604361ae2ead6d6373ce372ff8f04e761a0ac2872727ef3ff1cb76b

{
  "chain": "2-Chlorocyclazodone inhibits/reverses the dopamine transporter, raising extracellular dopamine and activating mesocorticolimbic/nigrostriatal circuits,
producing psychostimulation, hyperlocomotion and stereotypy - the substrate from which excess-dopamine hyperkinetic movements (chorea/dyskinesia) arise. Direction is
inferred from the pemoline class.",
  "node_ids": [
    "cmpd",
    "dat",
    "da",
    "meso",
    "psychostim",
    "stereo",
    "pn_dyskinesia"
  ],
  "states": [
    "acute"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:25941511",
      "title": "Psychostimulants and Movement Disorders",
      "year": 2015
    },
    {
      "id": null,
      "title": "Seminar on Choreas",
      "year": 2006
    }
  ],
  "inferred": true
}

Exact-quote source text:

2-Chlorocyclazodone inhibits/reverses the dopamine transporter, raising extracellular dopamine and activating mesocorticolimbic/nigrostriatal circuits, producing
psychostimulation, hyperlocomotion and stereotypy - the substrate from which excess-dopamine hyperkinetic movements (chorea/dyskinesia) arise. Direction is inferred from
the pemoline class.

### ITEM mech/1

sourceSha256: ac9b92667948493fc08bb25ff724a737c76c4c069274081b5350549342b41af0

{
  "chain": "Excess dopaminergic transmission (opposite of the D2-blockade mechanism) drives choreoathetoid dyskinesia; documented for pemoline acutely and with chronic
dosing, reversible on withdrawal.",
  "node_ids": [
    "pemoline",
    "dat",
    "da",
    "pn_dyskinesia"
  ],
  "states": [
    "acute",
    "tardive"
  ],
  "grade": "E2",
  "citations": [
    {
      "id": "PMID:2723130",
      "title": "Pemoline-Induced Abnormal Involuntary Movements",
      "year": 1989
    },
    {
      "id": "PMID:7193830",
      "title": "Pemoline-Induced Chorea",
      "year": 1981
    }
  ],
  "inferred": false
}

Exact-quote source text:

Excess dopaminergic transmission (opposite of the D2-blockade mechanism) drives choreoathetoid dyskinesia; documented for pemoline acutely and with chronic dosing,
reversible on withdrawal.

### ITEM mech/2

sourceSha256: db545f00836640d19fc5a95d5018fd977170c86eb12a7e70ca5e5106ad9ac095

{
  "chain": "Chronic dopaminergic stimulation induces postsynaptic dopaminergic supersensitivity; pemoline produced behavioral supersensitivity to dopamine agonists in a
guinea-pig chorea model, paralleling amphetamine/methylphenidate, a candidate route to late/persistent hyperkinesia.",
  "node_ids": [
    "pemoline",
    "pn_supersens",
    "pn_dyskinesia"
  ],
  "states": [
    "tardive",
    "chronic_persistent"
  ],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:7193830",
      "title": "Pemoline-Induced Chorea",
      "year": 1981
    }
  ],
  "inferred": false
}

Exact-quote source text:

Chronic dopaminergic stimulation induces postsynaptic dopaminergic supersensitivity; pemoline produced behavioral supersensitivity to dopamine agonists in a guinea-pig
chorea model, paralleling amphetamine/methylphenidate, a candidate route to late/persistent hyperkinesia.

### ITEM mech/3

sourceSha256: 8f9cd739f72c256a7d035aa224d4937fc23f52fc57ab9b0e3ee8355dec293ac1

{
  "chain": "Akathisia (general pathophysiology, not compound-specific) is attributed to an imbalance of dopaminergic and noradrenergic transmission in the basal ganglia
with contributions from D2, 5-HT2A, GABAergic and noradrenergic systems; notably it is associated with LOW-dopamine states (D2 blockers, dopamine depleters), which is
mechanistically opposite to this compound's dopamine-elevating action.",
  "node_ids": [
    "meso",
    "da"
  ],
  "states": [
    "acute"
  ],
  "grade": "E2",
  "citations": [
    {
      "id": "PMID:34337722",
      "title": "Pathophysiology and Management of Akathisia 70 Years After the Introduction of the Chlorpromazine, the First Antipsychotic",
      "year": 2021
    },
    {
      "id": null,
      "title": "Sensory Aspects of Movement Disorders",
      "year": 2014
    }
  ],
  "inferred": false
}

Exact-quote source text:

Akathisia (general pathophysiology, not compound-specific) is attributed to an imbalance of dopaminergic and noradrenergic transmission in the basal ganglia with
contributions from D2, 5-HT2A, GABAergic and noradrenergic systems; notably it is associated with LOW-dopamine states (D2 blockers, dopamine depleters), which is
mechanistically opposite to this compound's dopamine-elevating action.

### ITEM mech/4

sourceSha256: bc0c89ecc0ce8cc1d7ad428e1217997e8bbf548815de4c2683fc64f994ec6387

{
  "chain": "Tardive/persistent akathisia and tardive dyskinesia are linked to D2-receptor upregulation/supersensitivity and maladaptive corticostriatal (direct/indirect
pathway) plasticity that perpetuate abnormal movements after drug withdrawal; established for dopamine-receptor-blocking agents, invoked here only as a theoretical
persistence mechanism.",
  "node_ids": [
    "pn_supersens",
    "pn_dyskinesia"
  ],
  "states": [
    "tardive",
    "chronic_persistent"
  ],
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Antipsychotic-induced sensitization and tolerance: Behavioral characteristics, developmental impacts, and neurobiological mechanisms",
      "year": 2016
    },
    {
      "id": "PMID:31077727",
      "title": "Antipsychotic-Evoked Dopamine Supersensitivity",
      "year": 2020
    }
  ],
  "inferred": true
}

Exact-quote source text:

Tardive/persistent akathisia and tardive dyskinesia are linked to D2-receptor upregulation/supersensitivity and maladaptive corticostriatal (direct/indirect pathway)
plasticity that perpetuate abnormal movements after drug withdrawal; established for dopamine-receptor-blocking agents, invoked here only as a theoretical persistence
mechanism.

### ITEM mech/5

sourceSha256: 678034acc151887485455cfe8df71eeefcdd5f9cd1ba040fa22efaa136d482f4

{
  "chain": "Chronic DAT inhibition can produce DAT downregulation/internalization and tolerance; relevant as a potential substrate for withdrawal-state dopaminergic
dysregulation, but no movement-disorder outcome is documented for this compound.",
  "node_ids": [
    "cmpd",
    "dat",
    "da",
    "pn_dat_downreg"
  ],
  "states": [
    "withdrawal"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:25941511",
      "title": "Psychostimulants and Movement Disorders",
      "year": 2015
    }
  ],
  "inferred": true
}

Exact-quote source text:

Chronic DAT inhibition can produce DAT downregulation/internalization and tolerance; relevant as a potential substrate for withdrawal-state dopaminergic dysregulation,
but no movement-disorder outcome is documented for this compound.

### ITEM bio/0

sourceSha256: c3b1f0e6829b71f2a00f2703b564d6c746918b0baedcbba43c58a9a84d7b8a9a

{
  "marker": "Serum ferritin / iron status",
  "measure": "Lower serum ferritin associated with presence of akathisia (SMD -0.59; 95% CI -1.13 to -0.05, preliminary, one study); iron-deficiency akathisia is
phenomenologically similar to drug-induced akathisia",
  "rationale": "Iron is a cofactor for dopamine synthesis and D2 receptor function; low iron may lower the threshold for akathisia",
  "grade": "E2",
  "citations": [
    {
      "id": "PMID:42349828",
      "title": "The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis",
      "year": 2026
    }
  ]
}

Exact-quote source text:

Serum ferritin / iron status — Lower serum ferritin associated with presence of akathisia (SMD -0.59; 95% CI -1.13 to -0.05, preliminary, one study); iron-deficiency
akathisia is phenomenologically similar to drug-induced akathisia — Iron is a cofactor for dopamine synthesis and D2 receptor function; low iron may lower the threshold
for akathisia

### ITEM bio/1

sourceSha256: 61313404354557d7d702d98a0e3e8e83d9b72ea6c2880b5b47744992b9f3b6dd

{
  "marker": "Pharmacogenetic variants in dopaminergic, serotonergic and metabolic pathways",
  "measure": "Pooled OR 1.73 (95% CI 1.20-2.49) for akathisia across variants, no heterogeneity",
  "rationale": "Supports a multifactorial genetic susceptibility to akathisia that could in principle modify risk with any dopaminergic drug",
  "grade": "E2",
  "citations": [
    {
      "id": "PMID:42349828",
      "title": "The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis",
      "year": 2026
    }
  ]
}

Exact-quote source text:

Pharmacogenetic variants in dopaminergic, serotonergic and metabolic pathways — Pooled OR 1.73 (95% CI 1.20-2.49) for akathisia across variants, no heterogeneity —
Supports a multifactorial genetic susceptibility to akathisia that could in principle modify risk with any dopaminergic drug

### ITEM bio/2

sourceSha256: ea5f9bc3d22ea7d236ca2eb758b758849c4162ca26c4cede2cfb7e8d545daf3a

{
  "marker": "Dopamine transporter (DaT) SPECT imaging",
  "measure": "Presynaptic dopaminergic integrity / nigrostriatal signal; abnormal in drug-induced parkinsonism/tardive phenomena",
  "rationale": "Directly interrogates the DAT target of this compound and could test for presynaptic dopaminergic change after exposure",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Schizophrenia and disordered sensorimotor control: challenges, mechanisms and opportunities",
      "year": 2026
    }
  ]
}

Exact-quote source text:

Dopamine transporter (DaT) SPECT imaging — Presynaptic dopaminergic integrity / nigrostriatal signal; abnormal in drug-induced parkinsonism/tardive phenomena — Directly
interrogates the DAT target of this compound and could test for presynaptic dopaminergic change after exposure

### ITEM bio/3

sourceSha256: 370df2269d7b890cbd93f554359f8786fb8a414ffedccb7860266f804148734e

{
  "marker": "Standardized movement rating scales (BARS/Barnes, AIMS, ESRS, DIEPSS)",
  "measure": "Objective + subjective quantification of akathisia (BARS), dyskinesia (AIMS), and composite EPS (ESRS/DIEPSS)",
  "rationale": "Required instruments to detect and phenotype any akathisia/EPS signal in a prospective study of the compound",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Scales for Antipsychotic-Associated Movement Disorders: Systematic Review, Critique, and Recommendations",
      "year": 2023
    }
  ]
}

Exact-quote source text:

Standardized movement rating scales (BARS/Barnes, AIMS, ESRS, DIEPSS) — Objective + subjective quantification of akathisia (BARS), dyskinesia (AIMS), and composite EPS
(ESRS/DIEPSS) — Required instruments to detect and phenotype any akathisia/EPS signal in a prospective study of the compound

### ITEM human/0

sourceSha256: c47efeaccf237b7b425cff245251b630c05cc0cd02f0817820f7fe325728f6c5

{
  "type": "case_series",
  "finding": "Pemoline (class exemplar) produced acute choreoathetoid movements in 5/20 children and chronic choreiform/dyskinetic movements in 4 patients (exposure 3
weeks-3 months), all reversible on discontinuation; no akathisia specifically described",
  "citations": [
    {
      "id": "PMID:2723130",
      "title": "Pemoline-Induced Abnormal Involuntary Movements",
      "year": 1989
    }
  ]
}

Exact-quote source text:

Pemoline (class exemplar) produced acute choreoathetoid movements in 5/20 children and chronic choreiform/dyskinetic movements in 4 patients (exposure 3 weeks-3 months),
all reversible on discontinuation; no akathisia specifically described

### ITEM human/1

sourceSha256: 6f73ff5b6764755534b43b73585a2df071df5a04df15973a2497185e2dcbc752

{
  "type": "case_report",
  "finding": "Acute chorea in a child after pemoline mesylate ingestion; companion guinea-pig model showed dopaminergic behavioral supersensitivity with chronic pemoline",
  "citations": [
    {
      "id": "PMID:7193830",
      "title": "Pemoline-Induced Chorea",
      "year": 1981
    }
  ]
}

Exact-quote source text:

Acute chorea in a child after pemoline mesylate ingestion; companion guinea-pig model showed dopaminergic behavioral supersensitivity with chronic pemoline

### ITEM human/2

sourceSha256: b7849a0399c0ceb89dcc6a87074cbb73d6315413c0cd053d7f2df400dd230bcf

{
  "type": "case_series",
  "finding": "Pemoline overdose in 5 children caused choreoathetoid movements, hyperactivity, tachycardia, hypertension and hallucinations within 6 h, lasting up to 48 h",
  "citations": [
    {
      "id": "PMID:11865963",
      "title": "Pemoline Ingestion in Children: A Report of Five Cases and Review of the Literature",
      "year": 2002
    }
  ]
}

Exact-quote source text:

Pemoline overdose in 5 children caused choreoathetoid movements, hyperactivity, tachycardia, hypertension and hallucinations within 6 h, lasting up to 48 h

### ITEM human/3

sourceSha256: 71f2a87ce759aa0e233651c33742c1eadf841d0288aab476531ffb363c08502d

{
  "type": "case_report",
  "finding": "Stimulant (amphetamine/dextroamphetamine) initiation associated with tardive dyskinesia that improved after stimulant discontinuation - a related-class
human signal, confounded by psychiatric polypharmacy",
  "citations": [
    {
      "id": "PMID:41349717",
      "title": "Consultation-Liaison Case Conference: Stimulant-Induced Tardive Dyskinesia",
      "year": 2025
    }
  ]
}

Exact-quote source text:

Stimulant (amphetamine/dextroamphetamine) initiation associated with tardive dyskinesia that improved after stimulant discontinuation - a related-class human signal,
confounded by psychiatric polypharmacy

### ITEM human/4

sourceSha256: f8bdac7effcf2953033f3f5cb40067f130a3b9ed072c3d53c44eeb9ccc5a067d

{
  "type": "pharmacovigilance",
  "finding": "Amphetamines are listed among non-antidopaminergic drugs reported to produce tardive dyskinesia; FAERS-type disproportionality frameworks catalog
stimulant-associated dyskinesia/choreoathetosis among drug-induced movement disorders",
  "citations": [
    {
      "id": null,
      "title": "Current Methods for the Treatment and Prevention of Drug-Induced Parkinsonism and Tardive Dyskinesia in the Elderly",
      "year": 2018
    },
    {
      "id": null,
      "title": "Drug-induced movement disorder: A disproportionality analysis using the FDA adverse event reporting system (FAERS) from 2004 to 2024",
      "year": 2025
    }
  ]
}

Exact-quote source text:

Amphetamines are listed among non-antidopaminergic drugs reported to produce tardive dyskinesia; FAERS-type disproportionality frameworks catalog stimulant-associated
dyskinesia/choreoathetosis among drug-induced movement disorders

### ITEM inv/0

sourceSha256: d8fbd363c368cc74299ecd158230f95deab619a2b965569ca71cf297a67327dc

{
  "condition": "Akathisia / medication-induced acute akathisia",
  "what_is_documented": "No report of akathisia located for 2-chlorocyclazodone, for cyclazodone/thozalinone, or specifically for pemoline. Stimulants as a drug class are
listed among agents that can induce akathisia, so a class-level signal exists but is not demonstrated for this compound.",
  "states": [
    "acute"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:34337722",
      "title": "Pathophysiology and Management of Akathisia 70 Years After the Introduction of the Chlorpromazine, the First Antipsychotic",
      "year": 2021
    },
    {
      "id": "PMID:25941511",
      "title": "Psychostimulants and Movement Disorders",
      "year": 2015
    }
  ],
  "inferred": true
}

Exact-quote source text:

Akathisia / medication-induced acute akathisia — No report of akathisia located for 2-chlorocyclazodone, for cyclazodone/thozalinone, or specifically for pemoline.
Stimulants as a drug class are listed among agents that can induce akathisia, so a class-level signal exists but is not demonstrated for this compound.

### ITEM inv/1

sourceSha256: 92087c73c37e665ef927d77ea7668f717eb715123ed1ebad91780c6313c11dd0

{
  "condition": "Choreoathetoid movements / chorea / dyskinesia",
  "what_is_documented": "Documented for the class exemplar pemoline: acute choreoathetoid movements of face, limbs and trunk in 5 of 20 hyperactive children given 2
mg/kg, and choreiform movements/dyskinesias after 3 weeks to 3 months of chronic exposure, all clearing after discontinuation. Pemoline is listed among psychostimulants
causing chorea. For 2-chlorocyclazodone itself this is an inferred class effect (graph edge cmpd->pn_dyskinesia, E6).",
  "states": [
    "acute",
    "tardive"
  ],
  "grade": "E2",
  "citations": [
    {
      "id": "PMID:2723130",
      "title": "Pemoline-Induced Abnormal Involuntary Movements",
      "year": 1989
    },
    {
      "id": "PMID:7193830",
      "title": "Pemoline-Induced Chorea",
      "year": 1981
    },
    {
      "id": null,
      "title": "Seminar on Choreas",
      "year": 2006
    }
  ],
  "inferred": true
}

Exact-quote source text:

Choreoathetoid movements / chorea / dyskinesia — Documented for the class exemplar pemoline: acute choreoathetoid movements of face, limbs and trunk in 5 of 20
hyperactive children given 2 mg/kg, and choreiform movements/dyskinesias after 3 weeks to 3 months of chronic exposure, all clearing after discontinuation. Pemoline is
listed among psychostimulants causing chorea. For 2-chlorocyclazodone itself this is an inferred class effect (graph edge cmpd->pn_dyskinesia, E6).

### ITEM inv/2

sourceSha256: 83a39b1c8f5b9fb2bb0b0b67cbf424bd8f3a07586eaafb75235cdb773c4298b0

{
  "condition": "Choreoathetosis in overdose/toxidrome",
  "what_is_documented": "Pemoline overdose in children produced choreoathetoid movements, hyperactivity, tachycardia and hallucinations with onset within 6 hours lasting
up to 48 hours. Extrapolated to 2-chlorocyclazodone only as a class inference.",
  "states": [
    "acute"
  ],
  "grade": "E2",
  "citations": [
    {
      "id": "PMID:11865963",
      "title": "Pemoline Ingestion in Children: A Report of Five Cases and Review of the Literature",
      "year": 2002
    }
  ],
  "inferred": true
}

Exact-quote source text:

Choreoathetosis in overdose/toxidrome — Pemoline overdose in children produced choreoathetoid movements, hyperactivity, tachycardia and hallucinations with onset within 6
hours lasting up to 48 hours. Extrapolated to 2-chlorocyclazodone only as a class inference.

### ITEM inv/3

sourceSha256: 15e28b68d36c3f016bcce7b3f17fd63c575e2ac16664599fc107658ffb6f61c2

{
  "condition": "Drug-induced parkinsonism",
  "what_is_documented": "No report located for the compound or the pemoline class; dopamine-enhancing psychostimulants are not characteristic causes of parkinsonism.",
  "states": [],
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:24262159",
      "title": "Acute and Subacute Drug-Induced Movement Disorders",
      "year": 2014
    }
  ],
  "inferred": true
}

Exact-quote source text:

Drug-induced parkinsonism — No report located for the compound or the pemoline class; dopamine-enhancing psychostimulants are not characteristic causes of parkinsonism.

### ITEM inv/4

sourceSha256: 6bac32e4a5416f367fc674478fece9854976f799f82ff577163cbf97c0bd520f

{
  "condition": "Dystonia",
  "what_is_documented": "No report located for 2-chlorocyclazodone or the pemoline class specifically.",
  "states": [],
  "grade": "E6",
  "citations": [],
  "inferred": true
}

Exact-quote source text:

Dystonia — No report located for 2-chlorocyclazodone or the pemoline class specifically.

## COMPLETE graphs/cclz.json

sha256: 2047d305952f27e40922cb4fb93acd9dc5da38c27fc53f2c2175dc260f722c93

{
  "schema_version": "1.2",
  "compound": {
    "name": "2-Chlorocyclazodone",
    "primary_id": null,
    "xrefs": {},
    "identity_status": "unverified",
    "class": "putative pemoline-family (2-amino/2-imino-5-aryl-oxazolin-4-one) monoamine reuptake inhibitor",
    "modality": "small molecule",
    "aliases": [
      "chloro-cyclazodone",
      "2-chloro analogue of cyclazodone"
    ]
  },
  "summary": "2-Chlorocyclazodone is a vendor-only research chemical described as a ring-chlorinated analogue of cyclazodone (an N-cyclopropyl pemoline homologue); it has
no indexed pharmacological, PK, or toxicology literature under any name, so its identity and mechanism are unverified. By scaffold analogy only, the pemoline family acts
as a selective dopamine-reuptake inhibitor / indirect dopamine agonist (weak releaser, minimal noradrenergic action), producing psychostimulant and wakefulness-promoting
effects, with class-associated idiosyncratic hepatotoxicity and, at high doses in animals, stereotypy and self-injurious behavior. All target-level claims for this
specific compound are inferred (E6) and none are experimentally confirmed.",
  "nodes": [
    {
      "id": "cmpd",
      "label": "2-Chlorocyclazodone",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "unverified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "No indexed literature, no CAS/PubChem entry confirmed, no PK/metabolite/tox data. Vendor identity only."
    },
    {
      "id": "class",
      "label": "Pemoline-family 2-amino/2-imino-oxazolin-4-one DAT reuptake inhibitor class",
      "layer": 0,
      "kind": "mechanism_class",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Oxazolidinone psychostimulant class; selective DA reuptake blockade with weak release, minimal sympathomimetic effect."
    },
    {
      "id": "pemoline",
      "label": "Pemoline (class exemplar)",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": {
        "ATC": "N06BA05"
      },
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "high",
      "notes": "Best-characterized member of the scaffold; used as evidentiary precedent only, not identical to the query compound."
    },
    {
      "id": "cyclazodone",
      "label": "Cyclazodone (parent, N-cyclopropyl homologue)",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Named research chemical parent; itself lacks indexed pharmacology data."
    },
    {
      "id": "ph",
      "label": "no_verified_mechanism",
      "layer": 2,
      "kind": "placeholder",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "unknown",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Placeholder: no experimentally verified molecular target exists for 2-chlorocyclazodone."
    },
    {
      "id": "dat",
      "label": "Dopamine transporter (SLC6A3/DAT)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:Q01959",
      "xrefs": {
        "HGNC": "HGNC:11049"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Presumed principal target by class analogy; not demonstrated for this compound."
    },
    {
      "id": "net",
      "label": "Norepinephrine transporter (SLC6A2/NET)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P23975",
      "xrefs": {
        "HGNC": "HGNC:11048"
      },
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Catalog claims NET action; pemoline family shows minimal noradrenergic effect, so NET contribution is speculative."
    },
    {
      "id": "da",
      "label": "Increased extracellular/synaptic dopamine",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "ChEBI:18243",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Result of reduced reuptake."
    },
    {
      "id": "ne",
      "label": "Increased extracellular norepinephrine",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "ChEBI:18357",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Speculative for this compound."
    },
    {
      "id": "meso",
      "label": "Mesocorticolimbic/nigrostriatal dopamine circuit",
      "layer": 8,
      "kind": "circuit",
      "primary_id": "UBERON:0002420",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Circuit mediating psychostimulant and stereotypy effects for the class."
    },
    {
      "id": "psychostim",
      "label": "Psychostimulation / hyperlocomotion / stereotypy propensity",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Documented for pemoline in animals; inferred for analogue."
    },
    {
      "id": "wake",
      "label": "Increased wakefulness / arousal / attention",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Documented for pemoline in humans."
    },
    {
      "id": "stim",
      "label": "CNS stimulant / wakefulness-promoting clinical effect",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Class effect; no clinical data for the analogue."
    },
    {
      "id": "sympath",
      "label": "Sympathomimetic / cardiovascular / insomnia / appetite suppression",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Pemoline itself has minimal sympathomimetic effect; magnitude for analogue unknown."
    },
    {
      "id": "stereo",
      "label": "Stereotypy / self-injurious behavior (high dose, animal)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Dose-dependent in rats for pemoline; inferred for analogue."
    },
    {
      "id": "hepatox",
      "label": "Idiosyncratic (metabolic) hepatotoxicity / fulminant hepatic failure",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": "HP:0001399",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Class-defining serious risk that led to pemoline withdrawal; potentially shared by analogues, unverified."
    },
    {
      "id": "abuse",
      "label": "Abuse / dependence liability",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Inferred from DAT-mediated dopaminergic reinforcement."
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "cmpd",
      "target": "ph",
      "type": "causes",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "identity and mechanism unverified",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E0",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "primary",
      "salience": 1,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Only defensible statement: no verified target/mechanism exists for this vendor compound. E0 unverified-claim edge to placeholder per protocol."
    },
    {
      "id": "e2",
      "source": "cmpd",
      "target": "class",
      "type": "exemplar_of",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "structural analogy to cyclazodone/pemoline",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "primary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Hypothesized class membership only; no experimental confirmation."
    },
    {
      "id": "e3",
      "source": "pemoline",
      "target": "class",
      "type": "exemplar_of",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "clinical/pharmacology review",
        "citations": [
          {
            "id": "PMID:16988907",
            "title": "EFNS guidelines on management of narcolepsy",
            "year": 2006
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
      "notes": "Pemoline is an oxazolidine derivative that selectively blocks dopamine reuptake and weakly stimulates release."
    },
    {
      "id": "e4",
      "source": "cyclazodone",
      "target": "class",
      "type": "exemplar_of",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Cyclazodone is the named parent but itself has no indexed pharmacology; class assignment is inferred."
    },
    {
      "id": "e5",
      "source": "cmpd",
      "target": "dat",
      "type": "transporter_inhibition",
      "sign": -1,
      "quant": null,
      "selectivity": {
        "fold": null,
        "vs": "NET/SERT",
        "note": "presumed DAT-preferring by class analogy; unquantified"
      },
      "condition": {
        "applies_when": "hypothesized",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Inferred from pemoline precedent (indirect DA agonist, selective DA reuptake blockade). No Ki/IC50 exists for this compound."
    },
    {
      "id": "e6",
      "source": "cmpd",
      "target": "net",
      "type": "transporter_inhibition",
      "sign": -1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized, catalog claim",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Catalog labels it a DAT/NET stimulant, but pemoline family shows minimal noradrenergic/sympathomimetic action, so NET involvement is doubtful."
    },
    {
      "id": "e7",
      "source": "pemoline",
      "target": "dat",
      "type": "transporter_inhibition",
      "sign": -1,
      "quant": null,
      "selectivity": {
        "fold": null,
        "vs": "release",
        "note": "reuptake blockade predominates over release"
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
        "system": "6-OHDA unilateral lesion rotation model + review",
        "citations": [
          {
            "id": "PMID:8771605",
            "title": "Pemoline produces ipsilateral turning behavior in unilateral 6-OHDA-lesioned rats",
            "year": 1996
          },
          {
            "id": "PMID:16988907",
            "title": "EFNS guidelines on management of narcolepsy",
            "year": 2006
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
      "notes": "Ipsilateral rotation in DA-depleted rats indicates pemoline acts as an indirect dopamine agonist."
    },
    {
      "id": "e8",
      "source": "dat",
      "target": "da",
      "type": "increases_level",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": "reduced presynaptic dopamine reuptake",
      "evidence": {
        "grade": "E4",
        "species": "human/rat",
        "system": "transporter structure/function",
        "citations": [
          {
            "id": "PMID:25970245",
            "title": "Neurotransmitter and psychostimulant recognition by the dopamine transporter",
            "year": 2015
          },
          {
            "id": "PMID:16722238",
            "title": "The dopamine transporter: a vigilant border control for psychostimulant action",
            "year": 2006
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
      "notes": "Canonical consequence of DAT blockade; shared downstream node for the class."
    },
    {
      "id": "e9",
      "source": "net",
      "target": "ne",
      "type": "increases_level",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "if NET inhibition occurs",
        "route": null,
        "dose_threshold": null
      },
      "via": "reduced norepinephrine reuptake",
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Contingent on unproven NET activity."
    },
    {
      "id": "e10",
      "source": "da",
      "target": "meso",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "behavioral pharmacology",
        "citations": [
          {
            "id": "PMID:6213967",
            "title": "Pharmacologic control of pemoline induced self-injurious behavior in rats",
            "year": 1982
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
      "notes": "Pemoline behaviors are blocked by dopamine antagonists (haloperidol/pimozide), implicating central dopaminergic circuits."
    },
    {
      "id": "e11",
      "source": "meso",
      "target": "psychostim",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "locomotor/stereotypy assays",
        "citations": [
          {
            "id": "PMID:8771605",
            "title": "Pemoline produces ipsilateral turning behavior in unilateral 6-OHDA-lesioned rats",
            "year": 1996
          },
          {
            "id": "PMID:6213967",
            "title": "Pharmacologic control of pemoline induced self-injurious behavior in rats",
            "year": 1982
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
      "notes": "Hyperlocomotion and amphetamine-type stereotypy for pemoline."
    },
    {
      "id": "e12",
      "source": "da",
      "target": "wake",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "sleep-latency/vigilance study",
        "citations": [
          {
            "id": "PMID:2160627",
            "title": "Dopaminergic transmission and the sleep-wakefulness continuum in man",
            "year": 1990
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
      "notes": "Pemoline 30-90 mg lengthened sleep latency, improved attention, increased wakefulness."
    },
    {
      "id": "e13",
      "source": "psychostim",
      "target": "stim",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "ADHD trials / practice parameter",
        "citations": [
          {
            "id": "PMID:11837404",
            "title": "Practice parameter for the use of stimulant medications in the treatment of children, adolescents, and adults",
            "year": 2002
          },
          {
            "id": "PMID:1564025",
            "title": "Pharmacodynamics of pemoline in attention deficit disorder with hyperactivity",
            "year": 1992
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
      "notes": "Pemoline showed cognitive/behavioral benefit in ADHD; class effect only, no data for analogue."
    },
    {
      "id": "e14",
      "source": "wake",
      "target": "stim",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "narcolepsy/vigilance",
        "citations": [
          {
            "id": "PMID:2160627",
            "title": "Dopaminergic transmission and the sleep-wakefulness continuum in man",
            "year": 1990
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
      "notes": "Wakefulness-promoting arm of the clinical stimulant effect."
    },
    {
      "id": "e15",
      "source": "pemoline",
      "target": "hepatox",
      "type": "adverse_effect",
      "sign": 1,
      "quant": {
        "metric": "relative_risk_fulminant_hepatic_failure",
        "value": 45.3,
        "unit": "RR (95% CI 4.1-510)",
        "assay": "case-based epidemiologic estimate",
        "species": "human"
      },
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": "oral",
        "dose_threshold": null
      },
      "via": "idiosyncratic metabolic (non-immunologic) mechanism",
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "postmarketing surveillance / case series",
        "citations": [
          {
            "id": "PMID:7781270",
            "title": "Pemoline-associated fulminant liver failure: testing the evidence for causation",
            "year": 1995
          },
          {
            "id": "PMID:11392339",
            "title": "Pemoline hepatotoxicity and postmarketing surveillance",
            "year": 2001
          },
          {
            "id": "PMID:2210262",
            "title": "Pemoline-associated hepatic injury",
            "year": 1990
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
      "notes": "Serious hepatotoxicity led to FDA/EU withdrawal of pemoline; judged idiosyncratic metabolic in origin."
    },
    {
      "id": "e16",
      "source": "cmpd",
      "target": "hepatox",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized class risk",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Potential shared class hepatotoxicity; a halogenated analogue could have altered reactive-metabolite profile, entirely unstudied. Flagged as a safety concern."
    },
    {
      "id": "e17",
      "source": "pemoline",
      "target": "stereo",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "high dose",
        "route": "oral/sc",
        "dose_threshold": "e.g. 70-250 mg/kg in rat"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "behavioral toxicology",
        "citations": [
          {
            "id": "PMID:6213967",
            "title": "Pharmacologic control of pemoline induced self-injurious behavior in rats",
            "year": 1982
          },
          {
            "id": "PMID:2551071",
            "title": "Methylphenidate and pemoline do not cause depletion of rat brain monoamine markers similar to that observed with methamphetamine",
            "year": 1989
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
      "notes": "Persistent self-biting/stereotypy at high doses; dopaminergically mediated. Note pemoline did NOT deplete monoamine transport sites (non-neurotoxic
pattern vs methamphetamine)."
    },
    {
      "id": "e18",
      "source": "cmpd",
      "target": "stereo",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized, high dose",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Inferred dose-dependent stereotypy risk by class analogy."
    },
    {
      "id": "e19",
      "source": "ne",
      "target": "sympath",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "if NET action present",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Sympathomimetic/cardiovascular/insomnia effects contingent on unproven noradrenergic activity; pemoline itself is minimally sympathomimetic."
    },
    {
      "id": "e20",
      "source": "cmpd",
      "target": "abuse",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized",
        "route": null,
        "dose_threshold": null
      },
      "via": "DAT-mediated increase in mesolimbic dopamine",
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Reinforcement/abuse liability inferred from dopaminergic mechanism; magnitude unknown and unstudied."
    }
  ],
  "overflow": {
    "nodes": [],
    "edges": []
  },
  "catalog_check": {
    "identification": "unconfirmed",
    "corrections": [
      "No indexed literature (PubMed, trials, labels, or chemical databases) was located for '2-chlorocyclazodone' under any synonym; identity, structure, and CAS/PubChem
entry could not be independently verified.",
      "Even the parent 'cyclazodone' lacks primary pharmacological characterization in the retrieved literature; class assignment rests on structural analogy to pemoline.",
      "Catalog descriptor 'DAT/NET stimulant' is only partially consistent with the class: pemoline-family agents behave predominantly as selective dopamine-reuptake
inhibitors / indirect dopamine agonists with weak dopamine release and minimal noradrenergic (NET) / sympathomimetic effect. Strong NET activity and a 'releaser'
(amphetamine-type) mechanism are not established for the scaffold.",
      "Catalog 'uncertain potency' is accurate — no Ki/IC50/EC50 or occupancy value exists for this compound."
    ]
  },
  "warnings": [
    "Vendor-only, unverified identity: all molecular-target edges for 2-chlorocyclazodone are E6 inferred (hypothesized from pemoline/cyclazodone scaffold) or the single
E0 placeholder edge. None are experimentally confirmed.",
    "No pharmacokinetic, metabolite, protein-binding, or human safety data exist; the metabolite/active-species layer (1) is omitted because nothing is known — a halogen
substituent could substantially change metabolism, reactive-metabolite formation, potency, and selectivity.",
    "Hepatotoxicity is a class-defining, potentially fatal risk (pemoline was withdrawn by the FDA and in several countries); whether the chloro analogue shares or
amplifies this liability is unknown and should be treated as a serious unquantified hazard.",
    "Quantitative binding/occupancy values are absent for this compound; the only numeric datum in the graph (RR 45.3 for pemoline fulminant hepatic failure) pertains to
pemoline, not the analogue.",
    "NET-mediated and abuse-liability branches are speculative (E6) and included only for completeness; do not treat as established.",
    "This is a mechanistic/structural analysis of an unstudied research chemical and is not an endorsement of human use; the compound is not an approved drug."
  ]
}

## COMPLETE graphs2/cclz.json

sha256: 5820c180fd48ebb33e00698a8b5e19a1611212349b159573db905af0666b2876

{
  "schema_version": "1.2",
  "compound": {
    "name": "2-Chlorocyclazodone",
    "primary_id": null,
    "xrefs": {},
    "identity_status": "unverified",
    "class": "putative pemoline-family (2-amino/2-imino-5-aryl-oxazolin-4-one) monoamine reuptake inhibitor",
    "modality": "small molecule",
    "aliases": [
      "chloro-cyclazodone",
      "2-chloro analogue of cyclazodone"
    ]
  },
  "summary": "2-Chlorocyclazodone is a vendor-only research chemical described as a ring-chlorinated analogue of cyclazodone (an N-cyclopropyl pemoline homologue); it has
no indexed pharmacological, PK, or toxicology literature under any name, so its identity and mechanism are unverified. By scaffold analogy only, the pemoline family acts
as a selective dopamine-reuptake inhibitor / indirect dopamine agonist (weak releaser, minimal noradrenergic action), producing psychostimulant and wakefulness-promoting
effects, with class-associated idiosyncratic hepatotoxicity and, at high doses in animals, stereotypy and self-injurious behavior. All target-level claims for this
specific compound are inferred (E6) and none are experimentally confirmed.",
  "nodes": [
    {
      "id": "cmpd",
      "label": "2-Chlorocyclazodone",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "unverified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "No indexed literature, no CAS/PubChem entry confirmed, no PK/metabolite/tox data. Vendor identity only."
    },
    {
      "id": "class",
      "label": "Pemoline-family 2-amino/2-imino-oxazolin-4-one DAT reuptake inhibitor class",
      "layer": 0,
      "kind": "mechanism_class",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Oxazolidinone psychostimulant class; selective DA reuptake blockade with weak release, minimal sympathomimetic effect."
    },
    {
      "id": "pemoline",
      "label": "Pemoline (class exemplar)",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": {
        "ATC": "N06BA05"
      },
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "high",
      "notes": "Best-characterized member of the scaffold; used as evidentiary precedent only, not identical to the query compound."
    },
    {
      "id": "cyclazodone",
      "label": "Cyclazodone (parent, N-cyclopropyl homologue)",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Named research chemical parent; itself lacks indexed pharmacology data."
    },
    {
      "id": "ph",
      "label": "no_verified_mechanism",
      "layer": 2,
      "kind": "placeholder",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "unknown",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Placeholder: no experimentally verified molecular target exists for 2-chlorocyclazodone."
    },
    {
      "id": "dat",
      "label": "Dopamine transporter (SLC6A3/DAT)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:Q01959",
      "xrefs": {
        "HGNC": "HGNC:11049"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Presumed principal target by class analogy; not demonstrated for this compound."
    },
    {
      "id": "net",
      "label": "Norepinephrine transporter (SLC6A2/NET)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P23975",
      "xrefs": {
        "HGNC": "HGNC:11048"
      },
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Catalog claims NET action; pemoline family shows minimal noradrenergic effect, so NET contribution is speculative."
    },
    {
      "id": "da",
      "label": "Increased extracellular/synaptic dopamine",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "ChEBI:18243",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Result of reduced reuptake."
    },
    {
      "id": "ne",
      "label": "Increased extracellular norepinephrine",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "ChEBI:18357",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Speculative for this compound."
    },
    {
      "id": "meso",
      "label": "Mesocorticolimbic/nigrostriatal dopamine circuit",
      "layer": 8,
      "kind": "circuit",
      "primary_id": "UBERON:0002420",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Circuit mediating psychostimulant and stereotypy effects for the class."
    },
    {
      "id": "psychostim",
      "label": "Psychostimulation / hyperlocomotion / stereotypy propensity",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Documented for pemoline in animals; inferred for analogue."
    },
    {
      "id": "wake",
      "label": "Increased wakefulness / arousal / attention",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Documented for pemoline in humans."
    },
    {
      "id": "stim",
      "label": "CNS stimulant / wakefulness-promoting clinical effect",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Class effect; no clinical data for the analogue."
    },
    {
      "id": "sympath",
      "label": "Sympathomimetic / cardiovascular / insomnia / appetite suppression",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Pemoline itself has minimal sympathomimetic effect; magnitude for analogue unknown."
    },
    {
      "id": "stereo",
      "label": "Stereotypy / self-injurious behavior (high dose, animal)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Dose-dependent in rats for pemoline; inferred for analogue."
    },
    {
      "id": "hepatox",
      "label": "Idiosyncratic (metabolic) hepatotoxicity / fulminant hepatic failure",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": "HP:0001399",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Class-defining serious risk that led to pemoline withdrawal; potentially shared by analogues, unverified."
    },
    {
      "id": "abuse",
      "label": "Abuse / dependence liability",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Inferred from DAT-mediated dopaminergic reinforcement."
    },
    {
      "id": "pn_taar1",
      "label": "Trace amine-associated receptor 1 (TAAR1)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:Q96RJ0",
      "xrefs": {
        "HGNC": "HGNC:17734"
      },
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Speculative off-target. Amphetamine analogues and PEA-scaffold amines are sub-micromolar TAAR1 agonists; cyclazodone/aminorex-type oxazolines are
structurally adjacent, but no TAAR1 assay exists for pemoline, cyclazodone, or the chloro analogue.",
      "_p2": "t2"
    },
    {
      "id": "pn_5ht_turn",
      "label": "Decreased serotonin/PEA turnover (urinary 5-HIAA & phenylethylamine)",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Human metabolite-level effect documented for pemoline; direction of serotonergic modulation, not a synthesis-enzyme measurement.",
      "_p2": "t2"
    },
    {
      "id": "pn_prl",
      "label": "Decreased serum prolactin (tuberoinfundibular D2 effect)",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Dopaminergic suppression of lactotroph prolactin release; used as an in vivo index of central dopaminergic activity for pemoline.",
      "_p2": "t2"
    },
    {
      "id": "pn_dat_downreg",
      "label": "Chronic DAT downregulation / internalization (tolerance substrate)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0098703",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Time-dependent neuroadaptation: sustained D2/D3 stimulation drives PKCβ-dependent DAT ubiquitination and degradation; mechanistic basis for possible
tolerance/rebound, inferred for this class.",
      "_p2": "t2"
    },
    {
      "id": "pn_supersens",
      "label": "Dopaminergic postsynaptic supersensitivity (chronic)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Chronic pemoline induced behavioral supersensitivity to dopamine agonists in guinea pigs; proposed substrate for emergent chorea/dyskinesia.",
      "_p2": "t2"
    },
    {
      "id": "pn_psychosis",
      "label": "Paranoid/delusional psychosis (reversible)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": "HP:0000708",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Amphetamine-type psychosis reported with pemoline abuse; resolved on discontinuation, recurred on rechallenge.",
      "_p2": "t2"
    },
    {
      "id": "pn_dyskinesia",
      "label": "Choreoathetoid movements / chorea / dyskinesia",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": "HP:0002072",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Documented acutely and with chronic pemoline; dopaminergically mediated.",
      "_p2": "t2"
    },
    {
      "id": "pn_appetite",
      "label": "Appetite suppression / weight loss / growth attenuation",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": "HP:0004396",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Dopaminergic class effect (delayed gastric emptying, GH suppression); magnitude for this analogue unknown.",
      "_p2": "t2"
    },
    {
      "id": "pn_cv",
      "label": "Cardiac autonomic effects (↑HR, ↑QT variability, vagolytic)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Pemoline decreased high-frequency heart-period variability and increased QT variability; less sympathomimetic than amphetamines.",
      "_p2": "t2"
    },
    {
      "id": "pn_overdose",
      "label": "Overdose toxidrome (hallucinations, choreoathetosis, rhabdomyolysis, tachycardia, HTN, seizures)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Pediatric pemoline ingestion series; accentuation of CNS/cardiovascular pharmacology plus rhabdomyolysis.",
      "_p2": "t2"
    },
    {
      "id": "pn_depression",
      "label": "Depression augmentation (investigational)",
      "layer": 10,
      "kind": "indication",
      "primary_id": "MONDO:0002050",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Psychostimulant class adjunct for depression; evidence for pemoline specifically is weak/low-certainty.",
      "_p2": "t2"
    },
    {
      "id": "pn_adhd",
      "label": "Attention-deficit/hyperactivity disorder",
      "layer": 10,
      "kind": "indication",
      "primary_id": "MONDO:0005302",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Historical approved use of pemoline (now withdrawn); class precedent only, no data for the analogue.",
      "_p2": "t2"
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "cmpd",
      "target": "ph",
      "type": "causes",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "identity and mechanism unverified",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E0",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 1,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Only defensible statement: no verified target/mechanism exists for this vendor compound. E0 unverified-claim edge to placeholder per protocol.",
      "_tier0": "primary"
    },
    {
      "id": "e2",
      "source": "cmpd",
      "target": "class",
      "type": "exemplar_of",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "structural analogy to cyclazodone/pemoline",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Hypothesized class membership only; no experimental confirmation.",
      "_tier0": "primary"
    },
    {
      "id": "e3",
      "source": "pemoline",
      "target": "class",
      "type": "exemplar_of",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "clinical/pharmacology review",
        "citations": [
          {
            "id": "PMID:16988907",
            "title": "EFNS guidelines on management of narcolepsy",
            "year": 2006
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Pemoline is an oxazolidine derivative that selectively blocks dopamine reuptake and weakly stimulates release.",
      "_tier0": "secondary"
    },
    {
      "id": "e4",
      "source": "cyclazodone",
      "target": "class",
      "type": "exemplar_of",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Cyclazodone is the named parent but itself has no indexed pharmacology; class assignment is inferred."
    },
    {
      "id": "e5",
      "source": "cmpd",
      "target": "dat",
      "type": "transporter_inhibition",
      "sign": -1,
      "quant": null,
      "selectivity": {
        "fold": null,
        "vs": "NET/SERT",
        "note": "presumed DAT-preferring by class analogy; unquantified"
      },
      "condition": {
        "applies_when": "hypothesized",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Inferred from pemoline precedent (indirect DA agonist, selective DA reuptake blockade). No Ki/IC50 exists for this compound.",
      "_tier0": "primary"
    },
    {
      "id": "e6",
      "source": "cmpd",
      "target": "net",
      "type": "transporter_inhibition",
      "sign": -1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized, catalog claim",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Catalog labels it a DAT/NET stimulant, but pemoline family shows minimal noradrenergic/sympathomimetic action, so NET involvement is doubtful."
    },
    {
      "id": "e7",
      "source": "pemoline",
      "target": "dat",
      "type": "transporter_inhibition",
      "sign": -1,
      "quant": null,
      "selectivity": {
        "fold": null,
        "vs": "release",
        "note": "reuptake blockade predominates over release"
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
        "system": "6-OHDA unilateral lesion rotation model + review",
        "citations": [
          {
            "id": "PMID:8771605",
            "title": "Pemoline produces ipsilateral turning behavior in unilateral 6-OHDA-lesioned rats",
            "year": 1996
          },
          {
            "id": "PMID:16988907",
            "title": "EFNS guidelines on management of narcolepsy",
            "year": 2006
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
      "notes": "Ipsilateral rotation in DA-depleted rats indicates pemoline acts as an indirect dopamine agonist.",
      "_tier0": "secondary"
    },
    {
      "id": "e8",
      "source": "dat",
      "target": "da",
      "type": "increases_level",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": "reduced presynaptic dopamine reuptake",
      "evidence": {
        "grade": "E4",
        "species": "human/rat",
        "system": "transporter structure/function",
        "citations": [
          {
            "id": "PMID:25970245",
            "title": "Neurotransmitter and psychostimulant recognition by the dopamine transporter",
            "year": 2015
          },
          {
            "id": "PMID:16722238",
            "title": "The dopamine transporter: a vigilant border control for psychostimulant action",
            "year": 2006
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.7,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Canonical consequence of DAT blockade; shared downstream node for the class.",
      "_tier0": "primary"
    },
    {
      "id": "e9",
      "source": "net",
      "target": "ne",
      "type": "increases_level",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "if NET inhibition occurs",
        "route": null,
        "dose_threshold": null
      },
      "via": "reduced norepinephrine reuptake",
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Contingent on unproven NET activity."
    },
    {
      "id": "e10",
      "source": "da",
      "target": "meso",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "behavioral pharmacology",
        "citations": [
          {
            "id": "PMID:6213967",
            "title": "Pharmacologic control of pemoline induced self-injurious behavior in rats",
            "year": 1982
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
      "notes": "Pemoline behaviors are blocked by dopamine antagonists (haloperidol/pimozide), implicating central dopaminergic circuits."
    },
    {
      "id": "e11",
      "source": "meso",
      "target": "psychostim",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "locomotor/stereotypy assays",
        "citations": [
          {
            "id": "PMID:8771605",
            "title": "Pemoline produces ipsilateral turning behavior in unilateral 6-OHDA-lesioned rats",
            "year": 1996
          },
          {
            "id": "PMID:6213967",
            "title": "Pharmacologic control of pemoline induced self-injurious behavior in rats",
            "year": 1982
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
      "notes": "Hyperlocomotion and amphetamine-type stereotypy for pemoline."
    },
    {
      "id": "e12",
      "source": "da",
      "target": "wake",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "sleep-latency/vigilance study",
        "citations": [
          {
            "id": "PMID:2160627",
            "title": "Dopaminergic transmission and the sleep-wakefulness continuum in man",
            "year": 1990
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
      "notes": "Wakefulness benefit is weak/inconsistent: in a class II narcolepsy study pemoline (18.75-112.5 mg/day) did NOT improve wakefulness, though 112.5 mg
improved cognitive test performance; EFNS notes only 'mild action.' Treat the wakefulness arm as low-salience.",
      "_rev": [
        {
          "turn": "t2",
          "field": "notes",
          "from": "Pemoline 30-90 mg lengthened sleep latency, improved attention, increased wakefulness.",
          "to": "Wakefulness benefit is weak/inconsistent: in a class II narcolepsy study pemoline (18.75-112.5 mg/day) did NOT improve wakefulness, though 112.5 mg
improved cognitive test performance; EFNS notes only 'mild action.' Treat the wakefulness arm as low-salience.",
          "applied": true,
          "reason": "Deeper review of the EFNS narcolepsy guideline shows the original wakefulness claim overstated the evidence.",
          "citations": [
            {
              "id": null,
              "title": "EFNS guidelines on management of narcolepsy",
              "year": 2006
            }
          ]
        },
        {
          "turn": "t2",
          "field": "salience",
          "from": 0.5,
          "to": 0.3,
          "applied": true,
          "reason": "Downgraded given negative class II wakefulness data in narcolepsy.",
          "citations": [
            {
              "id": null,
              "title": "EFNS guidelines on management of narcolepsy",
              "year": 2006
            }
          ]
        }
      ],
      "_tier0": "secondary"
    },
    {
      "id": "e13",
      "source": "psychostim",
      "target": "stim",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "ADHD trials / practice parameter",
        "citations": [
          {
            "id": "PMID:11837404",
            "title": "Practice parameter for the use of stimulant medications in the treatment of children, adolescents, and adults",
            "year": 2002
          },
          {
            "id": "PMID:1564025",
            "title": "Pharmacodynamics of pemoline in attention deficit disorder with hyperactivity",
            "year": 1992
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Pemoline showed cognitive/behavioral benefit in ADHD; class effect only, no data for analogue.",
      "_tier0": "secondary"
    },
    {
      "id": "e14",
      "source": "wake",
      "target": "stim",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "narcolepsy/vigilance",
        "citations": [
          {
            "id": "PMID:2160627",
            "title": "Dopaminergic transmission and the sleep-wakefulness continuum in man",
            "year": 1990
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
      "notes": "Wakefulness-promoting arm of the clinical stimulant effect."
    },
    {
      "id": "e15",
      "source": "pemoline",
      "target": "hepatox",
      "type": "adverse_effect",
      "sign": 1,
      "quant": {
        "metric": "relative_risk_fulminant_hepatic_failure",
        "value": 45.3,
        "unit": "RR (95% CI 4.1-510)",
        "assay": "case-based epidemiologic estimate",
        "species": "human"
      },
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": "oral",
        "dose_threshold": null
      },
      "via": "idiosyncratic hepatotoxicity of unclear mechanism — notably pemoline shows NO evidence of chemically reactive metabolites and has no structural alerts;
proposed mechanisms include metabolic idiosyncrasy, hypersensitivity, and autoimmune injury",
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "postmarketing surveillance / case series",
        "citations": [
          {
            "id": "PMID:7781270",
            "title": "Pemoline-associated fulminant liver failure: testing the evidence for causation",
            "year": 1995
          },
          {
            "id": "PMID:11392339",
            "title": "Pemoline hepatotoxicity and postmarketing surveillance",
            "year": 2001
          },
          {
            "id": "PMID:2210262",
            "title": "Pemoline-associated hepatic injury",
            "year": 1990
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
      "notes": "Serious hepatotoxicity led to FDA/EU withdrawal of pemoline; judged idiosyncratic metabolic in origin.",
      "_rev": [
        {
          "turn": "t2",
          "field": "via",
          "from": "idiosyncratic metabolic (non-immunologic) mechanism",
          "to": "idiosyncratic hepatotoxicity of unclear mechanism — notably pemoline shows NO evidence of chemically reactive metabolites and has no structural alerts;
proposed mechanisms include metabolic idiosyncrasy, hypersensitivity, and autoimmune injury",
          "applied": true,
          "reason": "A drug-induced liver disease review states pemoline lacks reactive-metabolite evidence and structural alerts, and a case review lists
hypersensitivity/autoimmune/dose hypotheses, so the first pass's single 'metabolic' attribution was too confident.",
          "citations": [
            {
              "id": null,
              "title": "Drug-Induced Liver Disease: Mechanism and Diagnosis",
              "year": 2019
            },
            {
              "id": "PMID:9562136",
              "title": "Pemoline Therapy Resulting in Liver Transplantation",
              "year": 1998
            }
          ]
        }
      ]
    },
    {
      "id": "e16",
      "source": "cmpd",
      "target": "hepatox",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized class risk",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Potential shared class hepatotoxicity. Note the parent scaffold (pemoline) is itself devoid of structural alerts and reactive metabolites, yet still
caused fatal idiosyncratic DILI; ring chlorination could ADD a structural alert / reactive-metabolite pathway absent in pemoline, so the analogue's hepatic risk is
unpredictable and potentially greater. Unstudied safety concern.",
      "_rev": [
        {
          "turn": "t2",
          "field": "notes",
          "from": "Potential shared class hepatotoxicity; a halogenated analogue could have altered reactive-metabolite profile, entirely unstudied. Flagged as a safety
concern.",
          "to": "Potential shared class hepatotoxicity. Note the parent scaffold (pemoline) is itself devoid of structural alerts and reactive metabolites, yet still
caused fatal idiosyncratic DILI; ring chlorination could ADD a structural alert / reactive-metabolite pathway absent in pemoline, so the analogue's hepatic risk is
unpredictable and potentially greater. Unstudied safety concern.",
          "applied": true,
          "reason": "New evidence that pemoline lacks reactive metabolites sharpens the specific concern that halogenation may introduce one.",
          "citations": [
            {
              "id": null,
              "title": "Drug-Induced Liver Disease: Mechanism and Diagnosis",
              "year": 2019
            }
          ]
        }
      ]
    },
    {
      "id": "e17",
      "source": "pemoline",
      "target": "stereo",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "high dose",
        "route": "oral/sc",
        "dose_threshold": "e.g. 70-250 mg/kg in rat"
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "behavioral toxicology",
        "citations": [
          {
            "id": "PMID:6213967",
            "title": "Pharmacologic control of pemoline induced self-injurious behavior in rats",
            "year": 1982
          },
          {
            "id": "PMID:2551071",
            "title": "Methylphenidate and pemoline do not cause depletion of rat brain monoamine markers similar to that observed with methamphetamine",
            "year": 1989
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Persistent self-biting/stereotypy at high doses; dopaminergically mediated. Confirmed: repeated high-dose (70 mg/kg) pemoline did NOT deplete monoamine
transport sites (non-neurotoxic vs methamphetamine), but DID alter regional 5-HIAA, DA and NE levels, a pattern linked to the self-injurious behavior.",
      "_rev": [
        {
          "turn": "t2",
          "field": "notes",
          "from": "Persistent self-biting/stereotypy at high doses; dopaminergically mediated. Note pemoline did NOT deplete monoamine transport sites (non-neurotoxic
pattern vs methamphetamine).",
          "to": "Persistent self-biting/stereotypy at high doses; dopaminergically mediated. Confirmed: repeated high-dose (70 mg/kg) pemoline did NOT deplete monoamine
transport sites (non-neurotoxic vs methamphetamine), but DID alter regional 5-HIAA, DA and NE levels, a pattern linked to the self-injurious behavior.",
          "applied": true,
          "reason": "Direct re-read of the toxicology study confirms and sharpens the non-neurotoxic transporter finding plus regional monoamine-level changes.",
          "citations": [
            {
              "id": "PMID:2551071",
              "title": "Methylphenidate and Pemoline Do Not Cause Depletion of Rat Brain Monoamine Markers Similar to That Observed With Methamphetamine",
              "year": 1989
            }
          ]
        }
      ],
      "_tier0": "secondary"
    },
    {
      "id": "e18",
      "source": "cmpd",
      "target": "stereo",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized, high dose",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Inferred dose-dependent stereotypy risk by class analogy."
    },
    {
      "id": "e19",
      "source": "ne",
      "target": "sympath",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "if NET action present",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Sympathomimetic/cardiovascular/insomnia effects contingent on unproven noradrenergic activity; pemoline itself is minimally sympathomimetic."
    },
    {
      "id": "e20",
      "source": "cmpd",
      "target": "abuse",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized",
        "route": null,
        "dose_threshold": null
      },
      "via": "DAT-mediated increase in mesolimbic dopamine",
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Reinforcement/abuse liability inferred from dopaminergic mechanism; magnitude unknown and unstudied.",
      "_rev": [
        {
          "turn": "t2",
          "field": "evidence.grade",
          "from": "E6",
          "to": "E6",
          "applied": true,
          "reason": "No change to grade for the analogue-specific edge (kept E6/inferred), but see new edge p11 which adds E2 human evidence for abuse liability of the
parent pemoline.",
          "citations": [
            {
              "id": "PMID:4021028",
              "title": "Pemoline Abuse",
              "year": 1985
            }
          ]
        }
      ]
    },
    {
      "id": "p1",
      "source": "cmpd",
      "target": "pn_taar1",
      "type": "agonist",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized off-target",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Inferred only from structural adjacency to aminorex/PEA-type TAAR1 agonists [see TAAR1 reviews, PMID:34796480-class]; no direct assay for
pemoline/cyclazodone exists.",
      "_p2": "t2"
    },
    {
      "id": "p2",
      "source": "pemoline",
      "target": "pn_5ht_turn",
      "type": "decreases_level",
      "sign": -1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": "oral",
        "dose_threshold": "~2.9 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "urinary monoamine excretion, open trial in ADHD boys",
        "citations": [
          {
            "id": "PMID:2420216",
            "title": "Pemoline and Urinary Excretion of Catecholamines and Indoleamines in Children With Attention Deficit Disorder",
            "year": 1986
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Urinary PEA and 5-HIAA fell significantly; catecholamine and serotonin excretion unchanged — argues against a strong peripheral noradrenergic releaser
action.",
      "_p2": "t2",
      "_tier0": "minor"
    },
    {
      "id": "p3",
      "source": "da",
      "target": "pn_prl",
      "type": "decreases_level",
      "sign": -1,
      "quant": {
        "metric": "plasma pemoline vs prolactin correlation",
        "value": -0.84,
        "unit": "r (p=0.005, hour 1)",
        "assay": "plasma prolactin radioimmunoassay",
        "species": "human"
      },
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": "oral",
        "dose_threshold": null
      },
      "via": "D2 receptors on anterior pituitary lactotrophs",
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "ADHD pharmacodynamic study",
        "citations": [
          {
            "id": "PMID:1564025",
            "title": "Pharmacodynamics of Pemoline in Attention Deficit Disorder With Hyperactivity",
            "year": 1992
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
      "notes": "Inverse plasma pemoline–prolactin relationship confirms a central dopaminergic action; included as endocrine readout the first pass omitted.",
      "_p2": "t2",
      "_tier0": "minor"
    },
    {
      "id": "p4",
      "source": "da",
      "target": "pn_dat_downreg",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "chronic/prolonged exposure",
        "route": null,
        "dose_threshold": null
      },
      "via": "D2/D3 autoreceptor -> PKCβ-dependent DAT ubiquitination and endosomal degradation",
      "evidence": {
        "grade": "E4",
        "species": "mouse/HEK",
        "system": "DAT-D3 transfected cells + mouse striatum, biotinylation/immunoprecipitation",
        "citations": [
          {
            "id": "PMID:33484816",
            "title": "Prolonged Dopamine D Receptor Stimulation Promotes Dopamine Transporter Ubiquitination and Degradation Through a PKC-dependent Mechanism",
            "year": 2021
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": true,
      "blend_emergent": false,
      "notes": "Time-dependent/paradoxical neuroadaptation: acute D-receptor stimulation recruits DAT to membrane, but prolonged stimulation lowers total DAT below
baseline. Feedback branch relevant to tolerance; inferred for this compound from class mechanism.",
      "_p2": "t2"
    },
    {
      "id": "p5",
      "source": "pemoline",
      "target": "pn_supersens",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "chronic dosing",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "guinea pig",
        "system": "experimental chorea model, chronic pemoline",
        "citations": [
          {
            "id": "PMID:7193830",
            "title": "Pemoline-Induced Chorea",
            "year": 1981
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.35,
      "collapsed": false,
      "hidden_members": [],
      "feedback": true,
      "blend_emergent": false,
      "notes": "Chronic pemoline produced behavioral supersensitivity to dopamine agonists — a time-dependent receptor-adaptation effect, mechanistic basis for emergent
chorea/dyskinesia.",
      "_p2": "t2"
    },
    {
      "id": "p6",
      "source": "pn_supersens",
      "target": "pn_dyskinesia",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "chronic exposure",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "guinea pig/human",
        "system": "chorea model + pediatric case series",
        "citations": [
          {
            "id": "PMID:7193830",
            "title": "Pemoline-Induced Chorea",
            "year": 1981
          },
          {
            "id": "PMID:2723130",
            "title": "Pemoline-Induced Abnormal Involuntary Movements",
            "year": 1989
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
      "notes": "Choreiform movements/dyskinesias after 3 weeks–3 months of pemoline, reversible on discontinuation.",
      "_p2": "t2"
    },
    {
      "id": "p7",
      "source": "pemoline",
      "target": "pn_dyskinesia",
      "type": "adverse_effect",
      "sign": 1,
      "quant": {
        "metric": "incidence of acute choreoathetoid movements",
        "value": "5/20",
        "unit": "subjects (acute 2 mg/kg)",
        "assay": "clinical observation",
        "species": "human"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "acute and chronic",
        "route": "oral",
        "dose_threshold": "1.5-2 mg/kg"
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "pediatric ADHD cohort/case series",
        "citations": [
          {
            "id": "PMID:2723130",
            "title": "Pemoline-Induced Abnormal Involuntary Movements",
            "year": 1989
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Acute choreoathetosis correlated with total amount absorbed; chronic dyskinesias independent of pharmacokinetics.",
      "_p2": "t2",
      "_tier0": "secondary"
    },
    {
      "id": "p8",
      "source": "cmpd",
      "target": "pn_dyskinesia",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Inferred class risk from dopaminergic mechanism.",
      "_p2": "t2"
    },
    {
      "id": "p9",
      "source": "pemoline",
      "target": "pn_psychosis",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "high-dose/abuse",
        "route": null,
        "dose_threshold": null
      },
      "via": "mesolimbic dopaminergic excess",
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "case report (JAMA)",
        "citations": [
          {
            "id": "PMID:4021028",
            "title": "Pemoline Abuse",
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
      "notes": "Addictive pemoline use precipitated a reversible paranoid/delusional psychosis (amphetamine-like); recurred on rechallenge.",
      "_p2": "t2"
    },
    {
      "id": "p10",
      "source": "cmpd",
      "target": "pn_psychosis",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized high-dose",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Inferred class risk.",
      "_p2": "t2"
    },
    {
      "id": "p11",
      "source": "pemoline",
      "target": "abuse",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": "DAT-mediated mesolimbic dopamine",
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "case report",
        "citations": [
          {
            "id": "PMID:4021028",
            "title": "Pemoline Abuse",
            "year": 1985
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
      "notes": "Upgrades the abuse-liability branch from pure inference: documented addictive use of pemoline. (cmpd->abuse edge e20 remains E6 for the specific analogue.)",
      "_p2": "t2"
    },
    {
      "id": "p12",
      "source": "da",
      "target": "pn_appetite",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": "dopaminergic delay of gastric emptying and GH suppression",
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "pediatric stimulant meta-analyses/reviews",
        "citations": [
          {
            "id": null,
            "title": "Managing the Risks of ADHD Treatments",
            "year": 2014
          },
          {
            "id": null,
            "title": "Stimulant Medications and Bone Health",
            "year": 2026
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
      "notes": "Appetite suppression is a robust dopaminergic stimulant-class effect (up to ~50% of children); chronic effect on growth and bone mass possible. Class
evidence, not specific to analogue.",
      "_p2": "t2"
    },
    {
      "id": "p13",
      "source": "pemoline",
      "target": "pn_cv",
      "type": "adverse_effect",
      "sign": 1,
      "quant": {
        "metric": "QT variability index",
        "value": "increased (p=0.05)",
        "unit": "QTvi",
        "assay": "24h Holter, 8 wk 56.25 mg/day",
        "species": "human"
      },
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "randomized Holter study in healthy volunteers",
        "citations": [
          {
            "id": "PMID:12932798",
            "title": "Effect of Fluoxetine, Pemoline and Placebo on Heart Period and QT Variability in Normal Humans",
            "year": 2003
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
      "notes": "Decreased high-frequency heart-period variability (vagolytic) and increased QT variability; resting HR also rose ~8 bpm in adult ADHD trial. Refines the
first pass's speculative NET-driven sympathomimetic branch with real human data.",
      "_p2": "t2",
      "_tier0": "minor"
    },
    {
      "id": "p14",
      "source": "pemoline",
      "target": "pn_overdose",
      "type": "adverse_effect",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "acute overdose",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E2",
        "species": "human",
        "system": "pediatric ingestion case series (n=5) + literature review",
        "citations": [
          {
            "id": "PMID:11865963",
            "title": "Pemoline Ingestion in Children: A Report of Five Cases and Review of the Literature",
            "year": 2002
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
      "notes": "Toxidrome: sinus tachycardia, hypertension, hyperactivity, choreoathetoid movements, hallucinations, and rhabdomyolysis (elevated CPK); seizures possible.",
      "_p2": "t2",
      "_tier0": "minor"
    },
    {
      "id": "p15",
      "source": "pemoline",
      "target": "pn_depression",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "adjunctive",
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "network meta-analysis of stimulants for depression",
        "citations": [
          {
            "id": "PMID:34144366",
            "title": "Comparative Efficacy and Safety of Stimulant-Type Medications for Depression: A Systematic Review and Network Meta-Analysis",
            "year": 2021
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Pemoline included among psychostimulants studied for depression augmentation; evidence low-to-very-low certainty, only methylphenidate showed clear efficacy.",
      "_p2": "t2",
      "_tier0": "minor"
    },
    {
      "id": "p16",
      "source": "pemoline",
      "target": "pn_adhd",
      "type": "treats",
      "sign": 1,
      "quant": {
        "metric": "responder rate",
        "value": "60 vs 11",
        "unit": "% (pemoline vs placebo, adolescents)",
        "assay": "ADHD rating scale, crossover RCT",
        "species": "human"
      },
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": "oral",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E1",
        "species": "human",
        "system": "double-blind controlled trials (children/adolescents/adults)",
        "citations": [
          {
            "id": "PMID:11052410",
            "title": "Pemoline Treatment of Adolescents With Attention Deficit Hyperactivity Disorder: A Short-Term Controlled Trial",
            "year": 2000
          },
          {
            "id": null,
            "title": "Efficacy of Stimulants in Adult ADHD",
            "year": 2003
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Historical primary indication of pemoline (later relegated to last-line and withdrawn over hepatotoxicity); class precedent for the putative stimulant
action of the analogue.",
      "_p2": "t2",
      "_tier0": "secondary"
    },
    {
      "id": "p17",
      "source": "cmpd",
      "target": "pn_depression",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "hypothesized",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": null,
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.15,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Inferred class possibility only; no study of the analogue.",
      "_p2": "t2"
    }
  ],
  "overflow": {
    "nodes": [],
    "edges": []
  },
  "catalog_check": {
    "identification": "unconfirmed",
    "corrections": [
      "No indexed literature (PubMed, trials, labels, or chemical databases) was located for '2-chlorocyclazodone' under any synonym; identity, structure, and CAS/PubChem
entry could not be independently verified.",
      "Even the parent 'cyclazodone' lacks primary pharmacological characterization in the retrieved literature; class assignment rests on structural analogy to pemoline.",
      "Catalog descriptor 'DAT/NET stimulant' is only partially consistent with the class: pemoline-family agents behave predominantly as selective dopamine-reuptake
inhibitors / indirect dopamine agonists with weak dopamine release and minimal noradrenergic (NET) / sympathomimetic effect. Strong NET activity and a 'releaser'
(amphetamine-type) mechanism are not established for the scaffold.",
      "Catalog 'uncertain potency' is accurate — no Ki/IC50/EC50 or occupancy value exists for this compound."
    ]
  },
  "warnings": [
    "Vendor-only, unverified identity: all molecular-target edges for 2-chlorocyclazodone are E6 inferred (hypothesized from pemoline/cyclazodone scaffold) or the single
E0 placeholder edge. None are experimentally confirmed.",
    "No pharmacokinetic, metabolite, protein-binding, or human safety data exist; the metabolite/active-species layer (1) is omitted because nothing is known — a halogen
substituent could substantially change metabolism, reactive-metabolite formation, potency, and selectivity.",
    "Hepatotoxicity is a class-defining, potentially fatal risk (pemoline was withdrawn by the FDA and in several countries); whether the chloro analogue shares or
amplifies this liability is unknown and should be treated as a serious unquantified hazard.",
    "Quantitative binding/occupancy values are absent for this compound; the only numeric datum in the graph (RR 45.3 for pemoline fulminant hepatic failure) pertains to
pemoline, not the analogue.",
    "NET-mediated and abuse-liability branches are speculative (E6) and included only for completeness; do not treat as established.",
    "This is a mechanistic/structural analysis of an unstudied research chemical and is not an endorsement of human use; the compound is not an approved drug."
  ],
  "pass2": {
    "turns": [
      {
        "turn": "t2",
        "name": "audit",
        "article_id": "<id>",
        "truncated": false,
        "summary": "Most important changes: added a chronic-dosing/neuroadaptation layer absent from the first pass — DAT downregulation via PKCβ ubiquitination
(feedback) and dopaminergic supersensitivity driving reversible chorea/dyskinesia. Added documented human neuropsychiatric and endocrine effects of the parent pemoline
(reversible paranoid psychosis, abuse, prolactin suppression, choreoathetosis, decreased PEA/5-HIAA turnover) plus cardiac-autonomic (↑QT variability, vagolytic),
overdose, appetite/growth, and ADHD/depression indications. Corrected the hepatotoxicity mechanism: pemoline has NO reactive metabolites or structural alerts, so the
chloro analogue's halogen could introduce a novel hepatic hazard — flagged as the key unverified safety concern. Downgraded the overstated wakefulness edge against
negative class II narcolepsy data. Confirmed the compound and its parent cyclazodone remain entirely literature-absent, including in Russian/Eastern-European sources, so
all analogue-specific target edges stay E6/E0.",
        "counts": {
          "add_nodes": 12,
          "add_edges": 17,
          "revise": 6,
          "retract": 0,
          "verdicts": 0
        }
      },
      {
        "turn": "t4",
        "name": "finalize",
        "article_id": "<id>",
        "truncated": false,
        "summary": "Re-tiered to a readable core of 9 primary + 16 secondary edges (25 total; 12 remaining become minor), well under the 40-node/60-edge caps. Primary is
the E1–E3 causal spine through the pemoline exemplar: class membership → DAT inhibition → mesolimbic dopamine → psychostimulation → clinical stimulant/ADHD effect, plus
the defining E2–E3 adverse edges (hepatotoxicity, stereotypy, dyskinesia). The speculative NET→sympathomimetic branch was reconciled against human data (unchanged
catecholamines, vagolytic/QT-variability cardiac profile) by keeping it minor/E6 while elevating the evidenced E2 cardiac-autonomic edge. Acute DAT blockade and chronic
DAT downregulation were confirmed as a time-separated feedback pair, and the two abuse-liability edges as a complementary analogue-vs-parent pair. No unverified
citations, failed revisions, or schema errors required correction, so revise/retract are empty.",
        "counts": {
          "add_nodes": 0,
          "add_edges": 0,
          "revise": 0,
          "retract": 0,
          "verdicts": 0,
          "retier": {
            "primary": 9,
            "secondary": 16,
            "changed": 16,
            "unknown": 0
          },
          "reconciled": 3
        }
      }
    ],
    "verdicts": [],
    "searched_not_found": [
      {
        "topic": "Direct pharmacology/chemistry/toxicology of 2-chlorocyclazodone or cyclazodone",
        "detail": "Searched medical-literature database for any indexed study on cyclazodone or its 2-chloro analogue; only an unrelated pyridobenzoxazepine
medicinal-chemistry paper surfaced. No binding, PK, metabolite, docking, or toxicology data exist for either name — the compound remains literature-absent, confirming the
first pass.",
        "turn": "t2"
      },
      {
        "topic": "Russian/Eastern-European literature (Bull. Exp. Biol. Med., Advances in Gerontology, Neuroscience and Behavioral Physiology)",
        "detail": "Searched specifically for Eastern-bloc/peptide-bioregulator and translated-journal coverage of cyclazodone/chlorocyclazodone; nothing retrieved. The
scaffold appears to have no Soviet/Russian pharmacology record in the indexed set.",
        "turn": "t2"
      },
      {
        "topic": "Monoamine oxidase (MAO-A/B) inhibition by pemoline/oxazoline stimulants",
        "detail": "Searched whether the pemoline/oxazoline scaffold inhibits MAO; no evidence found. Only general trace-amine/MAO degradation biology was retrieved, not a
pemoline MAO assay.",
        "turn": "t2"
      },
      {
        "topic": "Direct TAAR1 assay for pemoline, cyclazodone, or the chloro analogue",
        "detail": "Searched TAAR1 pharmacology; retrieved class/structural material (amphetamine- and PEA-type agonism) but no measured TAAR1 affinity/EC50 for any
oxazolidinone stimulant in this family. Added only as an E6 inferred branch.",
        "turn": "t2"
      },
      {
        "topic": "In-silico docking / computational target prediction for 2-chlorocyclazodone",
        "detail": "Searched for any computational (E5) docking or QSAR study of the compound or parent; none found.",
        "turn": "t2"
      },
      {
        "topic": "Serotonin/norepinephrine transporter (SERT/NET) quantitative affinity for the scaffold",
        "detail": "Searched for Ki/IC50 at SERT/NET; none exist. Human urinary data (unchanged catecholamines/serotonin, decreased PEA/5-HIAA) argue against strong
peripheral monoamine-release/NET action but are not transporter-binding measurements.",
        "turn": "t2"
      }
    ],
    "conflicts": [],
    "unresolved": [],
    "reconciled": [
      {
        "edges": [
          "e6",
          "e9",
          "e19",
          "p2",
          "p13"
        ],
        "resolution": "The first-pass noradrenergic branch cmpd->NET (e6) -> NE (e9) -> sympathomimetic/cardiovascular (e19) conflicts with human data for the parent:
urinary catecholamines were unchanged and PEA/5-HIAA fell (p2), and the measured cardiac effect is vagolytic/autonomic with increased QT variability rather than a strong
peripheral sympathomimetic surge (p13). Reconciled by evidence grade and tier rather than by opposite signs: e6/e9/e19 remain E6 inferred and minor (speculative NET
route), while p13 (E2) is the evidenced cardiovascular route and is placed in the secondary core. No sign changes required; the branches are kept disjoint by grade/salience.",
        "turn": "t4"
      },
      {
        "edges": [
          "e8",
          "p4"
        ],
        "resolution": "Acute vs chronic effects on DAT/dopamine are opposite in direction but already separated by condition.applies_when: e8 (acute DAT blockade raising
synaptic dopamine) has no time condition, whereas p4 (feedback:true, applies_when 'chronic/prolonged exposure') lowers total DAT via PKCβ-dependent ubiquitination.
Retained both as a time-dependent pair; no change needed.",
        "turn": "t4"
      },
      {
        "edges": [
          "e20",
          "p11"
        ],
        "resolution": "Both assign abuse liability the same sign (+1) and are complementary, not contradictory: e20 (cmpd->abuse) stays E6/inferred and minor for the
unstudied analogue, while p11 (pemoline->abuse, E2 human case evidence) carries the parent-compound support and is placed in the secondary core. Retained both.",
        "turn": "t4"
      }
    ]
  },
  "akathisia": {
    "akathisia_version": "2.1",
    "compound": "2-Chlorocyclazodone",
    "eps_inventory": [
      {
        "condition": "Akathisia / medication-induced acute akathisia",
        "what_is_documented": "No report of akathisia located for 2-chlorocyclazodone, for cyclazodone/thozalinone, or specifically for pemoline. Stimulants as a drug
class are listed among agents that can induce akathisia, so a class-level signal exists but is not demonstrated for this compound.",
        "states": [
          "acute"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": "PMID:34337722",
            "title": "Pathophysiology and Management of Akathisia 70 Years After the Introduction of the Chlorpromazine, the First Antipsychotic",
            "year": 2021
          },
          {
            "id": "PMID:25941511",
            "title": "Psychostimulants and Movement Disorders",
            "year": 2015
          }
        ],
        "inferred": true
      },
      {
        "condition": "Choreoathetoid movements / chorea / dyskinesia",
        "what_is_documented": "Documented for the class exemplar pemoline: acute choreoathetoid movements of face, limbs and trunk in 5 of 20 hyperactive children given 2
mg/kg, and choreiform movements/dyskinesias after 3 weeks to 3 months of chronic exposure, all clearing after discontinuation. Pemoline is listed among psychostimulants
causing chorea. For 2-chlorocyclazodone itself this is an inferred class effect (graph edge cmpd->pn_dyskinesia, E6).",
        "states": [
          "acute",
          "tardive"
        ],
        "grade": "E2",
        "citations": [
          {
            "id": "PMID:2723130",
            "title": "Pemoline-Induced Abnormal Involuntary Movements",
            "year": 1989
          },
          {
            "id": "PMID:7193830",
            "title": "Pemoline-Induced Chorea",
            "year": 1981
          },
          {
            "id": null,
            "title": "Seminar on Choreas",
            "year": 2006
          }
        ],
        "inferred": true
      },
      {
        "condition": "Choreoathetosis in overdose/toxidrome",
        "what_is_documented": "Pemoline overdose in children produced choreoathetoid movements, hyperactivity, tachycardia and hallucinations with onset within 6 hours
lasting up to 48 hours. Extrapolated to 2-chlorocyclazodone only as a class inference.",
        "states": [
          "acute"
        ],
        "grade": "E2",
        "citations": [
          {
            "id": "PMID:11865963",
            "title": "Pemoline Ingestion in Children: A Report of Five Cases and Review of the Literature",
            "year": 2002
          }
        ],
        "inferred": true
      },
      {
        "condition": "Drug-induced parkinsonism",
        "what_is_documented": "No report located for the compound or the pemoline class; dopamine-enhancing psychostimulants are not characteristic causes of parkinsonism.",
        "states": [],
        "grade": "E6",
        "citations": [
          {
            "id": "PMID:24262159",
            "title": "Acute and Subacute Drug-Induced Movement Disorders",
            "year": 2014
          }
        ],
        "inferred": true
      },
      {
        "condition": "Dystonia",
        "what_is_documented": "No report located for 2-chlorocyclazodone or the pemoline class specifically.",
        "states": [],
        "grade": "E6",
        "citations": [],
        "inferred": true
      }
    ],
    "states": {
      "acute": {
        "evidence_status": "insufficient",
        "findings": [
          {
            "finding": "No acute akathisia reported for 2-chlorocyclazodone; stimulant drugs as a group are named as possible causes of acute akathisia (onset typically
within ~4 weeks of starting/raising a causative agent), but this is not demonstrated for pemoline or for this compound.",
            "context": {
              "population": "",
              "scale": "",
              "latency": "within ~4 weeks of initiation/dose increase (class generalization)",
              "reversibility": "",
              "phenomenology": "both"
            },
            "grade": "E6",
            "citations": [
              {
                "id": "PMID:34337722",
                "title": "Pathophysiology and Management of Akathisia 70 Years After the Introduction of the Chlorpromazine, the First Antipsychotic",
                "year": 2021
              },
              {
                "id": "PMID:25941511",
                "title": "Psychostimulants and Movement Disorders",
                "year": 2015
              }
            ],
            "inferred": true
          },
          {
            "finding": "Acute choreoathetoid movements (not akathisia) are the documented acute motor phenomenon of the class exemplar pemoline, appearing with acute high
exposure and resolving on discontinuation.",
            "context": {
              "population": "hyperactive children 6-12 y",
              "scale": "",
              "latency": "acute (hours), coincident with peak plasma levels",
              "reversibility": "cleared after discontinuation",
              "phenomenology": "objective"
            },
            "grade": "E2",
            "citations": [
              {
                "id": "PMID:2723130",
                "title": "Pemoline-Induced Abnormal Involuntary Movements",
                "year": 1989
              }
            ],
            "inferred": true
          }
        ]
      },
      "tardive": {
        "evidence_status": "not_studied",
        "findings": [
          {
            "finding": "No tardive akathisia located for 2-chlorocyclazodone or pemoline. By definition tardive akathisia has delayed onset, worsens on dose
reduction/withdrawal, improves transiently on dose increase, and persists after the drug is stopped; this framework comes from dopamine-receptor-blocking-agent
literature, not from this stimulant class.",
            "context": {
              "population": "",
              "scale": "",
              "latency": "late onset",
              "reversibility": "persists/worsens on withdrawal",
              "phenomenology": "both"
            },
            "grade": "E2",
            "citations": [
              {
                "id": "PMID:29433810",
                "title": "The Nosology of Tardive Syndromes",
                "year": 2018
              },
              {
                "id": null,
                "title": "Treatment of Antipsychotic-Induced Akathisia: Role of Serotonin 5-HT2a Receptor Antagonists",
                "year": 2020
              }
            ],
            "inferred": true
          },
          {
            "finding": "Chronic pemoline (1.5-2.0 mg/kg/day for 3 weeks to 3 months) produced choreiform movements/dyskinesias that cleared after discontinuation - a
late-emerging but reversible dyskinesia rather than a documented persistent tardive syndrome.",
            "context": {
              "population": "chronically treated hyperactive children",
              "scale": "",
              "latency": "3 weeks to 3 months",
              "reversibility": "cleared after discontinuation",
              "phenomenology": "objective"
            },
            "grade": "E2",
            "citations": [
              {
                "id": "PMID:2723130",
                "title": "Pemoline-Induced Abnormal Involuntary Movements",
                "year": 1989
              }
            ],
            "inferred": true
          }
        ]
      },
      "withdrawal": {
        "evidence_status": "not_studied",
        "findings": [
          {
            "finding": "No withdrawal-emergent akathisia or dyskinesia located for 2-chlorocyclazodone or pemoline. Stimulant-related and withdrawal dyskinesias are
described in ADHD polypharmacy contexts (abnormal movements appearing 2 days to 2 months after agent change), but these reports are confounded by concurrent
dopamine-receptor-blocking agents.",
            "context": {
              "population": "children with ADHD on polypharmacy",
              "scale": "",
              "latency": "2 days to 2 months after discontinuation",
              "reversibility": "often transient",
              "phenomenology": "both"
            },
            "grade": "E6",
            "citations": [
              {
                "id": null,
                "title": "Onset of Abnormal Movements and Cardiovascular Symptoms after Acute Change in Complex Polypharmacy in a Child with
Attention-Deficit/Hyperactivity Disorder and Mood Symptoms",
                "year": 2012
              }
            ],
            "inferred": true
          }
        ]
      },
      "chronic_persistent": {
        "evidence_status": "not_studied",
        "findings": [
          {
            "finding": "No persistent (>3 month) akathisia or movement disorder located for 2-chlorocyclazodone or pemoline; the documented pemoline dyskinesias resolved
after drug withdrawal. Persistent/chronic akathisia and persistent dyskinesia from non-dopamine-receptor-blocking agents are described as rare and controversial, limited
by polypharmacy-confounded case reports.",
            "context": {
              "population": "",
              "scale": "",
              "latency": ">3 months",
              "reversibility": "resolved after withdrawal in the pemoline reports",
              "phenomenology": "both"
            },
            "grade": "E2",
            "citations": [
              {
                "id": null,
                "title": "Recent Developments in Drug-Induced Movement Disorders: A Mixed Picture",
                "year": 2019
              },
              {
                "id": "PMID:2723130",
                "title": "Pemoline-Induced Abnormal Involuntary Movements",
                "year": 1989
              }
            ],
            "inferred": true
          }
        ]
      }
    },
    "mechanisms": [
      {
        "chain": "2-Chlorocyclazodone inhibits/reverses the dopamine transporter, raising extracellular dopamine and activating mesocorticolimbic/nigrostriatal circuits,
producing psychostimulation, hyperlocomotion and stereotypy - the substrate from which excess-dopamine hyperkinetic movements (chorea/dyskinesia) arise. Direction is
inferred from the pemoline class.",
        "node_ids": [
          "cmpd",
          "dat",
          "da",
          "meso",
          "psychostim",
          "stereo",
          "pn_dyskinesia"
        ],
        "states": [
          "acute"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": "PMID:25941511",
            "title": "Psychostimulants and Movement Disorders",
            "year": 2015
          },
          {
            "id": null,
            "title": "Seminar on Choreas",
            "year": 2006
          }
        ],
        "inferred": true
      },
      {
        "chain": "Excess dopaminergic transmission (opposite of the D2-blockade mechanism) drives choreoathetoid dyskinesia; documented for pemoline acutely and with
chronic dosing, reversible on withdrawal.",
        "node_ids": [
          "pemoline",
          "dat",
          "da",
          "pn_dyskinesia"
        ],
        "states": [
          "acute",
          "tardive"
        ],
        "grade": "E2",
        "citations": [
          {
            "id": "PMID:2723130",
            "title": "Pemoline-Induced Abnormal Involuntary Movements",
            "year": 1989
          },
          {
            "id": "PMID:7193830",
            "title": "Pemoline-Induced Chorea",
            "year": 1981
          }
        ],
        "inferred": false
      },
      {
        "chain": "Chronic dopaminergic stimulation induces postsynaptic dopaminergic supersensitivity; pemoline produced behavioral supersensitivity to dopamine agonists
in a guinea-pig chorea model, paralleling amphetamine/methylphenidate, a candidate route to late/persistent hyperkinesia.",
        "node_ids": [
          "pemoline",
          "pn_supersens",
          "pn_dyskinesia"
        ],
        "states": [
          "tardive",
          "chronic_persistent"
        ],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:7193830",
            "title": "Pemoline-Induced Chorea",
            "year": 1981
          }
        ],
        "inferred": false
      },
      {
        "chain": "Akathisia (general pathophysiology, not compound-specific) is attributed to an imbalance of dopaminergic and noradrenergic transmission in the basal
ganglia with contributions from D2, 5-HT2A, GABAergic and noradrenergic systems; notably it is associated with LOW-dopamine states (D2 blockers, dopamine depleters),
which is mechanistically opposite to this compound's dopamine-elevating action.",
        "node_ids": [
          "meso",
          "da"
        ],
        "states": [
          "acute"
        ],
        "grade": "E2",
        "citations": [
          {
            "id": "PMID:34337722",
            "title": "Pathophysiology and Management of Akathisia 70 Years After the Introduction of the Chlorpromazine, the First Antipsychotic",
            "year": 2021
          },
          {
            "id": null,
            "title": "Sensory Aspects of Movement Disorders",
            "year": 2014
          }
        ],
        "inferred": false
      },
      {
        "chain": "Tardive/persistent akathisia and tardive dyskinesia are linked to D2-receptor upregulation/supersensitivity and maladaptive corticostriatal
(direct/indirect pathway) plasticity that perpetuate abnormal movements after drug withdrawal; established for dopamine-receptor-blocking agents, invoked here only as a
theoretical persistence mechanism.",
        "node_ids": [
          "pn_supersens",
          "pn_dyskinesia"
        ],
        "states": [
          "tardive",
          "chronic_persistent"
        ],
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Antipsychotic-induced sensitization and tolerance: Behavioral characteristics, developmental impacts, and neurobiological mechanisms",
            "year": 2016
          },
          {
            "id": "PMID:31077727",
            "title": "Antipsychotic-Evoked Dopamine Supersensitivity",
            "year": 2020
          }
        ],
        "inferred": true
      },
      {
        "chain": "Chronic DAT inhibition can produce DAT downregulation/internalization and tolerance; relevant as a potential substrate for withdrawal-state dopaminergic
dysregulation, but no movement-disorder outcome is documented for this compound.",
        "node_ids": [
          "cmpd",
          "dat",
          "da",
          "pn_dat_downreg"
        ],
        "states": [
          "withdrawal"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": "PMID:25941511",
            "title": "Psychostimulants and Movement Disorders",
            "year": 2015
          }
        ],
        "inferred": true
      }
    ],
    "biomarkers": [
      {
        "marker": "Serum ferritin / iron status",
        "measure": "Lower serum ferritin associated with presence of akathisia (SMD -0.59; 95% CI -1.13 to -0.05, preliminary, one study); iron-deficiency akathisia is
phenomenologically similar to drug-induced akathisia",
        "rationale": "Iron is a cofactor for dopamine synthesis and D2 receptor function; low iron may lower the threshold for akathisia",
        "grade": "E2",
        "citations": [
          {
            "id": "PMID:42349828",
            "title": "The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis",
            "year": 2026
          }
        ]
      },
      {
        "marker": "Pharmacogenetic variants in dopaminergic, serotonergic and metabolic pathways",
        "measure": "Pooled OR 1.73 (95% CI 1.20-2.49) for akathisia across variants, no heterogeneity",
        "rationale": "Supports a multifactorial genetic susceptibility to akathisia that could in principle modify risk with any dopaminergic drug",
        "grade": "E2",
        "citations": [
          {
            "id": "PMID:42349828",
            "title": "The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis",
            "year": 2026
          }
        ]
      },
      {
        "marker": "Dopamine transporter (DaT) SPECT imaging",
        "measure": "Presynaptic dopaminergic integrity / nigrostriatal signal; abnormal in drug-induced parkinsonism/tardive phenomena",
        "rationale": "Directly interrogates the DAT target of this compound and could test for presynaptic dopaminergic change after exposure",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Schizophrenia and disordered sensorimotor control: challenges, mechanisms and opportunities",
            "year": 2026
          }
        ]
      },
      {
        "marker": "Standardized movement rating scales (BARS/Barnes, AIMS, ESRS, DIEPSS)",
        "measure": "Objective + subjective quantification of akathisia (BARS), dyskinesia (AIMS), and composite EPS (ESRS/DIEPSS)",
        "rationale": "Required instruments to detect and phenotype any akathisia/EPS signal in a prospective study of the compound",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Scales for Antipsychotic-Associated Movement Disorders: Systematic Review, Critique, and Recommendations",
            "year": 2023
          }
        ]
      }
    ],
    "human_reports": [
      {
        "type": "case_series",
        "finding": "Pemoline (class exemplar) produced acute choreoathetoid movements in 5/20 children and chronic choreiform/dyskinetic movements in 4 patients (exposure
3 weeks-3 months), all reversible on discontinuation; no akathisia specifically described",
        "citations": [
          {
            "id": "PMID:2723130",
            "title": "Pemoline-Induced Abnormal Involuntary Movements",
            "year": 1989
          }
        ]
      },
      {
        "type": "case_report",
        "finding": "Acute chorea in a child after pemoline mesylate ingestion; companion guinea-pig model showed dopaminergic behavioral supersensitivity with chronic
pemoline",
        "citations": [
          {
            "id": "PMID:7193830",
            "title": "Pemoline-Induced Chorea",
            "year": 1981
          }
        ]
      },
      {
        "type": "case_series",
        "finding": "Pemoline overdose in 5 children caused choreoathetoid movements, hyperactivity, tachycardia, hypertension and hallucinations within 6 h, lasting up to
48 h",
        "citations": [
          {
            "id": "PMID:11865963",
            "title": "Pemoline Ingestion in Children: A Report of Five Cases and Review of the Literature",
            "year": 2002
          }
        ]
      },
      {
        "type": "case_report",
        "finding": "Stimulant (amphetamine/dextroamphetamine) initiation associated with tardive dyskinesia that improved after stimulant discontinuation - a
related-class human signal, confounded by psychiatric polypharmacy",
        "citations": [
          {
            "id": "PMID:41349717",
            "title": "Consultation-Liaison Case Conference: Stimulant-Induced Tardive Dyskinesia",
            "year": 2025
          }
        ]
      },
      {
        "type": "pharmacovigilance",
        "finding": "Amphetamines are listed among non-antidopaminergic drugs reported to produce tardive dyskinesia; FAERS-type disproportionality frameworks catalog
stimulant-associated dyskinesia/choreoathetosis among drug-induced movement disorders",
        "citations": [
          {
            "id": null,
            "title": "Current Methods for the Treatment and Prevention of Drug-Induced Parkinsonism and Tardive Dyskinesia in the Elderly",
            "year": 2018
          },
          {
            "id": null,
            "title": "Drug-induced movement disorder: A disproportionality analysis using the FDA adverse event reporting system (FAERS) from 2004 to 2024",
            "year": 2025
          }
        ]
      }
    ],
    "open_questions": [
      {
        "question": "Does 2-chlorocyclazodone cause akathisia at all, and if so is it the dopamine-elevating ('hyperdopaminergic') restlessness/stereotypy phenotype
rather than the classic low-dopamine (D2-blockade) akathisia - i.e., are its restlessness signs distinguishable from stimulant-induced stereotypy?",
        "study_that_would_answer_it": "Prospective controlled exposure study (animal locomotor/stereotypy models plus any human exposure cohort) with blinded BARS and
AIMS scoring and defined latency/reversibility criteria"
      },
      {
        "question": "Can chronic DAT-mediated dopamine elevation from this compound produce postsynaptic dopamine supersensitivity sufficient to generate persistent (>3
month) or withdrawal-emergent dyskinesia/akathisia, as the pemoline guinea-pig supersensitivity model suggests?",
        "study_that_would_answer_it": "Chronic-dosing animal study with dopamine-agonist challenge, D2 receptor binding/corticostriatal plasticity readouts, and a
post-discontinuation follow-up period of >3 months"
      },
      {
        "question": "Are low serum ferritin and dopaminergic/serotonergic pharmacogenetic variants (validated for antipsychotic-induced akathisia) also risk modifiers for
stimulant/DAT-inhibitor-related movement effects, making them testable screening biomarkers?",
        "study_that_would_answer_it": "Case-control/cohort study measuring baseline ferritin and candidate genotypes against incident movement-disorder outcomes in
DAT-inhibitor-exposed individuals"
      }
    ],
    "_article_id": "<id>",
    "_prompt": "AKATHISIA_PROMPT_V2_1.txt",
    "_asked_at": "2026-10-14T21:31:47.034Z",
    "_digest": {
      "nodes": 23,
      "edges": 26,
      "core_edges": 25,
      "eps_nodes": 1
    },
    "_summary": "No akathisia, and no movement disorder of any kind, was located in the literature for 2-Chlorocyclazodone itself, or for the close class members
cyclazodone/thozalinone — the record for the compound is empty and its only movement-disorder link is the inferred graph edge (cmpd→pn_dyskinesia, E6).\n\nThe class
exemplar pemoline is documented to cause reversible choreoathetoid/choreiform dyskinesia (acute high-dose and after 3 weeks–3 months of chronic use) and dopaminergic
behavioral supersensitivity in animals, but even pemoline has no specific akathisia report; akathisia is canonically a low-dopamine (D2-blockade/depletion) phenomenon,
mechanistically opposite to this compound's dopamine-elevating DAT action.\n\nTestable biomarkers carried over from antipsychotic-induced akathisia (low ferritin,
dopaminergic/serotonergic genotypes, DaT-SPECT, BARS/AIMS) remain unexamined for this compound, and whether chronic DAT-driven dopamine excess could ever yield a
*persistent* tardive-type syndrome is the central open question.\n\nWould it help to look into the preclinical stereotypy/hyperlocomotion pharmacology of
amino-oxazolinone DAT agents to further characterize the hyperdopaminergic motor phenotype most relevant to this compound?"
  }
}

## Historical v2 selections (challenge, not ground truth)

{
  "file": "pathways/rank/ratings-v2/ratings-02b.json",
  "rating": {
    "id": "cclz",
    "st": {
      "acute": {
        "anti": [
          {
            "s": "mech",
            "i": 3,
            "prov": "inferred",
            "why": "Akathisia 'associated with LOW-dopamine states' - 'mechanistically opposite to this compound's dopamine-elevating action'"
          }
        ],
        "pro": [
          {
            "s": "acute",
            "i": 0,
            "prov": "inferred",
            "why": "'Stimulant drugs as a group are named as possible causes of acute akathisia' - class-level, not shown for the compound"
          },
          {
            "s": "acute",
            "i": 1,
            "prov": "class",
            "why": "Pemoline (class exemplar) 'produced acute choreoathetoid movements' resolving on discontinuation"
          },
          {
            "s": "mech",
            "i": 1,
            "prov": "class",
            "why": "'Excess dopaminergic transmission... drives choreoathetoid dyskinesia' - pemoline, acute and chronic dosing"
          },
          {
            "s": "human",
            "i": 2,
            "prov": "class",
            "why": "Overdose 'produced choreoathetoid movements' within 6 h lasting up to 48 h (5 children)"
          },
          {
            "s": "human",
            "i": 1,
            "prov": "class",
            "why": "Child 'acute chorea' after pemoline ingestion; guinea-pig model showed dopaminergic behavioral supersensitivity"
          },
          {
            "s": "mech",
            "i": 0,
            "prov": "inferred",
            "why": "DAT inhibition raises dopamine - 'the substrate from which excess-dopamine hyperkinetic movements (chorea/dyskinesia) arise'"
          }
        ],
        "ten": null
      },
      "tardive": {
        "anti": [],
        "pro": [
          {
            "s": "tardive",
            "i": 1,
            "prov": "class",
            "why": "Chronic pemoline 'produced choreiform movements/dyskinesias' (3 wk-3 mo), reversible on withdrawal"
          },
          {
            "s": "mech",
            "i": 1,
            "prov": "class",
            "why": "'Excess dopaminergic transmission... drives choreoathetoid dyskinesia' - pemoline, acute and chronic dosing"
          },
          {
            "s": "mech",
            "i": 2,
            "prov": "class",
            "why": "Pemoline 'produced behavioral supersensitivity to dopamine agonists' - candidate route to late/persistent hyperkinesia"
          },
          {
            "s": "human",
            "i": 0,
            "prov": "class",
            "why": "Pemoline 'acute choreoathetoid movements' in 5/20 children and chronic choreiform dyskinesias - all reversible"
          },
          {
            "s": "human",
            "i": 3,
            "prov": "class",
            "why": "'tardive dyskinesia that improved after stimulant discontinuation' - related-class signal, polypharmacy-confounded"
          },
          {
            "s": "human",
            "i": 4,
            "prov": "class",
            "why": "Amphetamines 'listed among non-antidopaminergic drugs reported to produce tardive dyskinesia'"
          }
        ],
        "ten": "Class shows tardive dyskinesia signals (pemoline, amphetamines) but 'no tardive akathisia located' for any class member - dyskinesia-only tardive evidence."
      },
      "withdrawal": {
        "anti": [],
        "pro": [],
        "ten": "Chronic DAT inhibition may drive 'DAT downregulation/internalization and tolerance' - proposed withdrawal-dysregulation substrate, no movement outcome
documented."
      },
      "chronic_persistent": {
        "anti": [],
        "pro": [
          {
            "s": "mech",
            "i": 2,
            "prov": "class",
            "why": "Pemoline 'produced behavioral supersensitivity to dopamine agonists' - candidate route to late/persistent hyperkinesia"
          }
        ],
        "ten": "Pemoline dyskinesias 'resolved after drug withdrawal'; persistent non-D2-blocker syndromes 'rare and controversial' - no persistence demonstrated for this
class."
      }
    },
    "par": "Akathisia is low-dopamine; this DAT stimulant raises dopamine - its real liability is reversible pemoline-class chorea/dyskinesia, not akathisia.
Cross-record: Cyclazodone sibling adds NE elevation to the akathisia dopamine/NE-imbalance model."
  }
}

END OF COMPLETE PACKET
