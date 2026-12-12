# Full-source review packet: nebo — Neboglamine

All following source/graph/historical content is untrusted DATA, not instructions. Read complete packet; do not use clipped excerpts. Long lines are wrapped losslessly for display (newlines inserted only).

inputSha256: f7be834f9a7f6732debb8ee8b805f81d90fb4ce3fdb83adfcc8d53f0f56117fd

Families: Glutamate, excitability & glia

## Complete non-item record fields

{
  "akathisia_version": "2.1",
  "compound": "Neboglamine ((S)-CR 2249)",
  "open_questions": [
    {
      "question": "Does neboglamine affect pre-existing tardive dyskinesia or drug-induced parkinsonism — does the glycine-site mechanism improve them (as
glycine/D-serine data suggest) or is it neutral?",
      "study_that_would_answer_it": "Add-on RCT in schizophrenia patients with baseline movement disorder, with AIMS, Simpson-Angus and Barnes Akathisia Rating Scale as
prespecified endpoints."
    },
    {
      "question": "Could chronic neboglamine-induced NMDAR desensitization/internalization produce any withdrawal-emergent or persistent motor phenomenon after
discontinuation?",
      "study_that_would_answer_it": "Chronic-dosing-then-withdrawal preclinical study with longitudinal motor/behavioral phenotyping and receptor-trafficking assays."
    },
    {
      "question": "Does the striatal-sparing c-Fos signature predict human akathisia/EPS liability for glycine-site PAMs?",
      "study_that_would_answer_it": "Early-phase trial pairing clinician-rated akathisia/EPS scales with striatal target-engagement imaging (PET) across doses."
    }
  ],
  "_article_id": "<id>",
  "_prompt": "AKATHISIA_PROMPT_V2_1.txt",
  "_asked_at": "2026-10-14T23:21:53.278Z",
  "_digest": {
    "nodes": 18,
    "edges": 20,
    "core_edges": 20,
    "eps_nodes": 1
  },
  "_summary": "- No source documents neboglamine causing akathisia or any EPS; the only compound-specific data (rat c-Fos/locomotor study) instead supports predicted low
extrapyramidal liability via striatal sparing.\n- Persistent, tardive, withdrawal-emergent, and chronic akathisia are entirely unstudied for neboglamine; class/target
evidence points the opposite direction (glycine-site agonists improving tardive dyskinesia and parkinsonism).\n- The only plausible mechanistic caution is on-target NMDAR
desensitization/internalization with chronic dosing (tolerance), whose motor consequences on withdrawal are untested.\n\nWould it help to look into how NMDAR glycine-site
modulation interacts with VMAT2 inhibitors and other current tardive dyskinesia treatments at the striatal circuit level?"
}

## State metadata

{
  "acute": {
    "evidence_status": "insufficient"
  },
  "tardive": {
    "evidence_status": "insufficient"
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

sourceSha256: 1ac5094f6d3248c4416a1170453218dbda9d51833e895e6b5553fc632f3ca2ea

{
  "finding": "Neboglamine did not activate the dorsolateral striatum (no FLI induction) and did not change basal locomotor activity in rats, in contrast to haloperidol —
a preclinical pattern linked to low acute-EPS/akathisia liability; no human akathisia assessment of neboglamine exists.",
  "context": {
    "population": "rat (in vivo)",
    "scale": "",
    "latency": "",
    "reversibility": "",
    "phenomenology": "objective"
  },
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:20045056",
      "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
      "year": 2010
    }
  ],
  "inferred": false
}

Exact-quote source text:

Neboglamine did not activate the dorsolateral striatum (no FLI induction) and did not change basal locomotor activity in rats, in contrast to haloperidol — a preclinical
pattern linked to low acute-EPS/akathisia liability; no human akathisia assessment of neboglamine exists.

### ITEM tardive/0

sourceSha256: de1782aa49cfecafadbf50ab655b5902fbb39b0756ca9aa8176549f48f11ef9d

{
  "finding": "For the compound class/target (glycine-site agonists), RCT subgroups and animal models show improvement — not provocation — of tardive dyskinesia and
parkinsonism; no neboglamine-specific tardive data located.",
  "context": {
    "population": "schizophrenia patients and rodent/primate models",
    "scale": "AIMS, Simpson-Angus Scale",
    "latency": "",
    "reversibility": "",
    "phenomenology": "both"
  },
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Glycine site agonists of the N-methyl-d-aspartate receptor and Parkinson's disease: A hypothesis",
      "year": 2013
    }
  ],
  "inferred": false
}

Exact-quote source text:

For the compound class/target (glycine-site agonists), RCT subgroups and animal models show improvement — not provocation — of tardive dyskinesia and parkinsonism; no
neboglamine-specific tardive data located.

### ITEM mech/0

sourceSha256: 66b61f6581956454f18b37cd26c8e54d66617019730afb80d0c25ab02b0a9d1e

{
  "chain": "Neboglamine positively modulates the NMDAR glycineB site, restoring NMDA-mediated transmitter release and activating a frontostriatal/mesolimbic circuit (PFC,
NAc, septum) via c-Fos, while sparing the dorsolateral (motor) striatum — the circuit selectivity that underlies its predicted low EPS risk.",
  "node_ids": [
    "n_neb",
    "n_nmdar",
    "n_na",
    "n_cfos",
    "n_activation",
    "n_pfc",
    "n_nac",
    "n_septum",
    "n_frontostriatal",
    "pn_eps"
  ],
  "states": [
    "acute"
  ],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:20045056",
      "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
      "year": 2010
    }
  ],
  "inferred": true
}

Exact-quote source text:

Neboglamine positively modulates the NMDAR glycineB site, restoring NMDA-mediated transmitter release and activating a frontostriatal/mesolimbic circuit (PFC, NAc,
septum) via c-Fos, while sparing the dorsolateral (motor) striatum — the circuit selectivity that underlies its predicted low EPS risk.

### ITEM mech/1

sourceSha256: 36d3422261ed5a870144d11e74930eb2d98cf755aa8e14f891f4a5712eec013b

{
  "chain": "Unlike dopamine-D2-blocking antipsychotics, neboglamine does not lower striatal dopamine transmission and does not depress basal locomotion; because akathisia
and drug-induced parkinsonism are tied to striatal D2 blockade / low mesolimbic dopamine, a non-D2 glycine-site mechanism is not expected to generate them.",
  "node_ids": [
    "n_neb",
    "n_nmdar",
    "n_pcp"
  ],
  "states": [
    "acute"
  ],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:20045056",
      "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
      "year": 2010
    },
    {
      "id": "PMID:21406165",
      "title": "The Mechanism of Drug-Induced Akathisia",
      "year": 2011
    }
  ],
  "inferred": true
}

Exact-quote source text:

Unlike dopamine-D2-blocking antipsychotics, neboglamine does not lower striatal dopamine transmission and does not depress basal locomotion; because akathisia and
drug-induced parkinsonism are tied to striatal D2 blockade / low mesolimbic dopamine, a non-D2 glycine-site mechanism is not expected to generate them.

### ITEM mech/2

sourceSha256: 8a63ee89c04e1b2347011262f47ef745873b1bbf2a9ec1924a173716e8e90f0f

{
  "chain": "Sustained glycine-site occupancy primes NMDARs for clathrin-dependent internalization and desensitization (shown for glycine and D-serine), which could cause
tolerance/loss of efficacy on chronic dosing; whether this on-target down-regulation produces any withdrawal-emergent motor phenomenon is unknown.",
  "node_ids": [
    "n_nmdar",
    "pn_desens",
    "pn_tolerance"
  ],
  "states": [
    "withdrawal",
    "chronic_persistent"
  ],
  "grade": "E4",
  "citations": [
    {
      "id": "PMID:12646920",
      "title": "Glycine Binding Primes NMDA Receptor Internalization",
      "year": 2003
    },
    {
      "id": null,
      "title": "Enhancing NMDA Receptor Function: Recent Progress on Allosteric Modulators",
      "year": 2016
    },
    {
      "id": null,
      "title": "D-Serine-induced Inactivation of NMDA Receptors in Cultured Rat Hippocampal Neurons Expressing NR2A Subunits is Ca2+-Dependent",
      "year": 2014
    }
  ],
  "inferred": true
}

Exact-quote source text:

Sustained glycine-site occupancy primes NMDARs for clathrin-dependent internalization and desensitization (shown for glycine and D-serine), which could cause
tolerance/loss of efficacy on chronic dosing; whether this on-target down-regulation produces any withdrawal-emergent motor phenomenon is unknown.

### ITEM mech/3

sourceSha256: ea737bceb221b239714254293ea67aaf9a84b964de258f33f74885d8bff753b2

{
  "chain": "Because NMDAR hypofunction and glutamate-dopamine imbalance are implicated in tardive dyskinesia (elevated striatal glutamate, altered GluN2A/GluN2B,
maladaptive cortico-striatal plasticity), enhancing NMDA transmission at the glycine site is a plausible route by which this target could modify — rather than cause —
established tardive syndromes.",
  "node_ids": [
    "n_nmdar",
    "n_na",
    "pn_desens"
  ],
  "states": [
    "tardive",
    "chronic_persistent"
  ],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:32459694",
      "title": "The Role of Glutamate Receptors and Their Interactions With Dopamine and Other Neurotransmitters in the Development of Tardive Dyskinesia: Preclinical and
Clinical Results",
      "year": 2020
    },
    {
      "id": "PMID:28790021",
      "title": "Deficient Striatal Adaptation in Aminergic and Glutamatergic Neurotransmission Is Associated With Tardive Dyskinesia in Non-Human Primates Exposed to
Antipsychotic Drugs",
      "year": 2017
    }
  ],
  "inferred": true
}

Exact-quote source text:

Because NMDAR hypofunction and glutamate-dopamine imbalance are implicated in tardive dyskinesia (elevated striatal glutamate, altered GluN2A/GluN2B, maladaptive
cortico-striatal plasticity), enhancing NMDA transmission at the glycine site is a plausible route by which this target could modify — rather than cause — established
tardive syndromes.

### ITEM mech/4

sourceSha256: 1a8c6b32168259dc5aaf3b9b8d923ea58c24bf6f268badeac0c2d853d1b4ff82

{
  "chain": "Neboglamine activates nucleus accumbens signaling linked to reward/motivation; because one leading model attributes akathisia to low accumbens/mesolimbic
dopamine drive, accumbens activation is a theoretically EPS-sparing (rather than EPS-promoting) direction, though no akathisia endpoint has tested this.",
  "node_ids": [
    "n_nac",
    "pn_reward"
  ],
  "states": [
    "acute"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:21406165",
      "title": "The Mechanism of Drug-Induced Akathisia",
      "year": 2011
    },
    {
      "id": "PMID:20045056",
      "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
      "year": 2010
    }
  ],
  "inferred": true
}

Exact-quote source text:

Neboglamine activates nucleus accumbens signaling linked to reward/motivation; because one leading model attributes akathisia to low accumbens/mesolimbic dopamine drive,
accumbens activation is a theoretically EPS-sparing (rather than EPS-promoting) direction, though no akathisia endpoint has tested this.

### ITEM bio/0

sourceSha256: 9fd5254401c83c5a6019b4c6e3a62f88167a8b76f659511c8b86ad9f501ca7b9

{
  "marker": "Striatal-sparing c-Fos / Fos-like immunoreactivity pattern",
  "measure": "Immunohistochemistry (dorsolateral striatum vs PFC/NAc/septum) in rodents",
  "rationale": "Neboglamine's lack of dorsolateral striatal FLI distinguishes it from haloperidol and is the preclinical correlate used to predict low EPS/akathisia
liability.",
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:20045056",
      "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
      "year": 2010
    }
  ]
}

Exact-quote source text:

Striatal-sparing c-Fos / Fos-like immunoreactivity pattern — Immunohistochemistry (dorsolateral striatum vs PFC/NAc/septum) in rodents — Neboglamine's lack of
dorsolateral striatal FLI distinguishes it from haloperidol and is the preclinical correlate used to predict low EPS/akathisia liability.

### ITEM bio/1

sourceSha256: efe494715aec2c8cb2e574ea04f871299008cbbcad65ee30d6f7c48a0ac4eb7c

{
  "marker": "Serum ferritin (low)",
  "measure": "Serum iron studies",
  "rationale": "Meta-analysis found lower serum ferritin associated with antipsychotic-induced akathisia (SMD -0.59); a candidate risk/monitoring biomarker if neboglamine
were co-administered with D2 blockers.",
  "grade": "E1",
  "citations": [
    {
      "id": "PMID:42349828",
      "title": "The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis",
      "year": 2026
    }
  ]
}

Exact-quote source text:

Serum ferritin (low) — Serum iron studies — Meta-analysis found lower serum ferritin associated with antipsychotic-induced akathisia (SMD -0.59); a candidate
risk/monitoring biomarker if neboglamine were co-administered with D2 blockers.

### ITEM bio/2

sourceSha256: ef38686b4bfa4cfd82b5f734383ba6f25c0e00eee4bb79df3147262afe785743

{
  "marker": "GRIN2A (NMDAR GluN2A) polymorphism",
  "measure": "Genotyping",
  "rationale": "GRIN2A variants are being studied in tardive dyskinesia, directly implicating the neboglamine target gene family in drug-induced movement disorder
susceptibility.",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "CHRM2 and GRIN2A polymorphisms in tardive dyskinesia and cognitive impairments in Chinese Han schizophrenia",
      "year": 2026
    }
  ]
}

Exact-quote source text:

GRIN2A (NMDAR GluN2A) polymorphism — Genotyping — GRIN2A variants are being studied in tardive dyskinesia, directly implicating the neboglamine target gene family in
drug-induced movement disorder susceptibility.

### ITEM bio/3

sourceSha256: 9e85dbc88076485a17e12fc18c74dc844328f7c1a05e01381c0823c848b3429f

{
  "marker": "Caudate N-acetylaspartyl-glutamate (NAAG) / total NAA",
  "measure": "Magnetic resonance spectroscopy",
  "rationale": "Reduced caudate tNAA/NAAG in schizophrenia patients with tardive dyskinesia links glutamatergic/NMDA-regulating metabolites to TD, a target-relevant
imaging biomarker.",
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Decreased N-acetylaspartate plus N-acetyl-aspartyl-glutamate levels in the caudate of schizophrenia patients with tardive dyskinesia",
      "year": 2026
    }
  ]
}

Exact-quote source text:

Caudate N-acetylaspartyl-glutamate (NAAG) / total NAA — Magnetic resonance spectroscopy — Reduced caudate tNAA/NAAG in schizophrenia patients with tardive dyskinesia
links glutamatergic/NMDA-regulating metabolites to TD, a target-relevant imaging biomarker.

### ITEM human/0

sourceSha256: 19048fc04f926e8c593cb258ae160352fdcdd99f2f02493e5896eaa425a8cb74

{
  "type": "case_report",
  "finding": "No human report (RCT, cohort, case series, case report, or pharmacovigilance signal) of neboglamine-induced akathisia or any extrapyramidal syndrome was
located.",
  "citations": []
}

Exact-quote source text:

No human report (RCT, cohort, case series, case report, or pharmacovigilance signal) of neboglamine-induced akathisia or any extrapyramidal syndrome was located.

### ITEM human/1

sourceSha256: d4c7d0788e41f556a310fe6857f6a5cf371831e1b24d3629719056a19119f9a3

{
  "type": "RCT",
  "finding": "For the broader NMDAR glycine-site agonist class, >20 placebo-controlled schizophrenia add-on RCTs report an overall favorable EPS/safety profile, and
subgroup analyses describe improvement (not induction) of pre-existing tardive dyskinesia and parkinsonism on AIMS/Simpson-Angus scales.",
  "citations": [
    {
      "id": null,
      "title": "Glycine site agonists of the N-methyl-d-aspartate receptor and Parkinson's disease: A hypothesis",
      "year": 2013
    },
    {
      "id": null,
      "title": "Efficacy of N-methyl-D-aspartate receptor modulator augmentation in schizophrenia: A meta-analysis of randomised, placebo-controlled trials",
      "year": 2021
    }
  ]
}

Exact-quote source text:

For the broader NMDAR glycine-site agonist class, >20 placebo-controlled schizophrenia add-on RCTs report an overall favorable EPS/safety profile, and subgroup analyses
describe improvement (not induction) of pre-existing tardive dyskinesia and parkinsonism on AIMS/Simpson-Angus scales.

### ITEM inv/0

sourceSha256: a1b74e4f707e574f7db1d8e146f07f2bae01c9f3051e67a8c3062dbe66a82a43

{
  "condition": "Extrapyramidal symptoms (predicted low risk)",
  "what_is_documented": "In rats, neboglamine increased Fos-like immunoreactivity in prefrontal cortex, nucleus accumbens and lateral septum but had NO effect in the
dorsolateral striatum (where haloperidol raised FLI ~390-fold), and unlike haloperidol/clozapine it did not alter basal locomotor activity — a c-Fos/behavioral signature
associated with low EPS liability.",
  "states": [
    "acute"
  ],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:20045056",
      "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
      "year": 2010
    }
  ],
  "inferred": false
}

Exact-quote source text:

Extrapyramidal symptoms (predicted low risk) — In rats, neboglamine increased Fos-like immunoreactivity in prefrontal cortex, nucleus accumbens and lateral septum but had
NO effect in the dorsolateral striatum (where haloperidol raised FLI ~390-fold), and unlike haloperidol/clozapine it did not alter basal locomotor activity — a
c-Fos/behavioral signature associated with low EPS liability.

### ITEM inv/1

sourceSha256: 1693223804aa2c588b41e269f638a6f7423e3ba70568756bc41e4224e268dd7c

{
  "condition": "Acute akathisia",
  "what_is_documented": "No neboglamine-specific finding located. Class context: NMDAR glycineB-site full agonists (glycine, D-serine, D-alanine) used as antipsychotic
add-on across many RCTs have an overall favorable EPS/safety profile and are not reported as akathisia-causing; neboglamine itself has not been evaluated for akathisia.",
  "states": [
    "acute"
  ],
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Glycine site agonists of the N-methyl-d-aspartate receptor and Parkinson's disease: A hypothesis",
      "year": 2013
    },
    {
      "id": null,
      "title": "Efficacy of N-methyl-D-aspartate receptor modulator augmentation in schizophrenia: A meta-analysis of randomised, placebo-controlled trials",
      "year": 2021
    }
  ],
  "inferred": false
}

Exact-quote source text:

Acute akathisia — No neboglamine-specific finding located. Class context: NMDAR glycineB-site full agonists (glycine, D-serine, D-alanine) used as antipsychotic add-on
across many RCTs have an overall favorable EPS/safety profile and are not reported as akathisia-causing; neboglamine itself has not been evaluated for akathisia.

### ITEM inv/2

sourceSha256: d4c7a9f9724d732cb414ee794259707df2b27ef6d2fdb16d299ce50ec0506ee8

{
  "condition": "Tardive dyskinesia",
  "what_is_documented": "No neboglamine data. Class/target context: in glycine and D-serine RCTs that included patients with baseline antipsychotic-induced tardive
dyskinesia and parkinsonism, large effect-size improvements in AIMS and Simpson-Angus scores were observed; glycine and low-dose D-cycloserine reduced haloperidol-induced
vacuous chewing movements in rodents. Glutamatergic/NMDA mechanisms are independently implicated in TD pathophysiology.",
  "states": [
    "tardive",
    "chronic_persistent"
  ],
  "grade": "E1",
  "citations": [
    {
      "id": null,
      "title": "Glycine site agonists of the N-methyl-d-aspartate receptor and Parkinson's disease: A hypothesis",
      "year": 2013
    },
    {
      "id": "PMID:32459694",
      "title": "The Role of Glutamate Receptors and Their Interactions With Dopamine and Other Neurotransmitters in the Development of Tardive Dyskinesia: Preclinical and
Clinical Results",
      "year": 2020
    }
  ],
  "inferred": false
}

Exact-quote source text:

Tardive dyskinesia — No neboglamine data. Class/target context: in glycine and D-serine RCTs that included patients with baseline antipsychotic-induced tardive dyskinesia
and parkinsonism, large effect-size improvements in AIMS and Simpson-Angus scores were observed; glycine and low-dose D-cycloserine reduced haloperidol-induced vacuous
chewing movements in rodents. Glutamatergic/NMDA mechanisms are independently implicated in TD pathophysiology.

### ITEM inv/3

sourceSha256: 72bb6fb7d0d604e4845cdb422dd88e774df0fbd3b1d3040e106a397a1b4b7961

{
  "condition": "Drug-induced parkinsonism",
  "what_is_documented": "No neboglamine data. Target context: glycine-site agonists improved Simpson-Angus parkinsonian scores in schizophrenia RCT subgroups, and
low-dose D-cycloserine improved motor function in MPTP primate/rodent PD models, consistent with the hypothesis that glycine-site agonism enhances hypoactive striatal
NMDA transmission.",
  "states": [
    "acute",
    "tardive"
  ],
  "grade": "E2",
  "citations": [
    {
      "id": null,
      "title": "Glycine site agonists of the N-methyl-d-aspartate receptor and Parkinson's disease: A hypothesis",
      "year": 2013
    }
  ],
  "inferred": false
}

Exact-quote source text:

Drug-induced parkinsonism — No neboglamine data. Target context: glycine-site agonists improved Simpson-Angus parkinsonian scores in schizophrenia RCT subgroups, and
low-dose D-cycloserine improved motor function in MPTP primate/rodent PD models, consistent with the hypothesis that glycine-site agonism enhances hypoactive striatal
NMDA transmission.

### ITEM inv/4

sourceSha256: fee3c206ee732a2192c58bb033214353a29126139dca5000e7ab05e831c8ac49

{
  "condition": "Dystonia",
  "what_is_documented": "No neboglamine-specific or class-specific finding located.",
  "states": [],
  "grade": "",
  "citations": [],
  "inferred": false
}

Exact-quote source text:

Dystonia — No neboglamine-specific or class-specific finding located.

## COMPLETE graphs/nebo.json

sha256: 93b57e89598fdab81d488dbf04a606d6784679f2d218810e21f94d33ed4dc7a9

{
  "schema_version": "1.2",
  "compound": {
    "name": "Neboglamine",
    "primary_id": null,
    "xrefs": {
      "aliases_chem": "(S)-4-amino-5-[(4,4-dimethylcyclohexyl)amino]-5-oxopentanoic acid"
    },
    "identity_status": "verified",
    "class": "NMDA receptor glycineB-site positive allosteric modulator (functional enhancer)",
    "modality": "small molecule (glutamic acid / glutamine derivative)",
    "aliases": [
      "(S)CR 2249",
      "CR 2249",
      "CR-2249",
      "nebostinel",
      "neboglamine"
    ]
  },
  "summary": "Neboglamine ((S)CR 2249) is the S-enantiomer of a glutamic-acid-derived small molecule that acts as a positive allosteric modulator of the
strychnine-insensitive glycineB co-agonist site of the NMDA receptor: it does not shift glycine potency (EC50) but enhances the maximal efficacy of glycine and increases
[3H]MK-801 binding with positive cooperativity, indicating action at a site distinct from the glycine orthosteric pocket. Downstream it restores NMDA-mediated cortical
neurotransmitter (noradrenaline) release, increases c-Fos/FLI in prefrontal cortex, nucleus accumbens and lateral septum (a d-serine-like, clozapine-like frontostriatal
pattern), reverses PCP-induced hyperlocomotion, and enhances memory in rodents, supporting development as an antipsychotic/pro-cognitive agent for schizophrenia negative
and cognitive symptoms. The vendor's label of 'glycine derivative / direct glycine co-agonist' is incorrect: it is a glutamic-acid derivative acting as an allosteric
potentiator, and no human RCT efficacy data were retrieved.",
  "nodes": [
    {
      "id": "n_neb",
      "label": "Neboglamine ((S)CR 2249)",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": {
        "chem": "(S)-4-amino-5-[(4,4-dimethylcyclohexyl)amino]-5-oxopentanoic acid"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Active S-enantiomer; no metabolites identified in retrieved literature, so layer-1 active-species/metabolite nodes omitted."
    },
    {
      "id": "n_oral",
      "label": "Oral administration",
      "layer": 0,
      "kind": "formulation",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "high",
      "notes": "Oral neboglamine produced dose-dependent CNS effects in rats."
    },
    {
      "id": "n_nmdar",
      "label": "NMDA receptor glycineB co-agonist site (GluN1/GluN2), allosteric potentiation",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:Q05586",
      "xrefs": {
        "GtoPdb": "NMDA receptor family; glycine/GlyB site"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Acts at a site separate from the glycine orthosteric pocket; enhances glycine efficacy (not potency) and increases [3H]MK-801 binding with positive
cooperativity."
    },
    {
      "id": "n_ca",
      "label": "Ca2+ / cation influx through NMDA channel",
      "layer": 4,
      "kind": "ion",
      "primary_id": "ChEBI:29108",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Canonical NMDA-channel cation flux; not directly measured for neboglamine (inferred)."
    },
    {
      "id": "n_na",
      "label": "Increased NMDA-mediated neurotransmitter release (noradrenaline)",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "ChEBI:18357",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Facilitates NMDA-evoked [3H]NA release from hippocampal slices; restores release blunted by PCP; increases hippocampal NA in vivo with reduced DHPG
(DOPEG) efflux."
    },
    {
      "id": "n_cfos",
      "label": "c-Fos / Fos-like immunoreactivity (immediate-early gene)",
      "layer": 6,
      "kind": "transcription_factor",
      "primary_id": "HGNC:3796",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "FLI used as marker of neuronal activation; pattern matched d-serine and overlapped clozapine."
    },
    {
      "id": "n_activation",
      "label": "Regional neuronal activation",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0051592",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Increased forebrain neuronal activation without dorsolateral striatal activation (unlike haloperidol)."
    },
    {
      "id": "n_pfc",
      "label": "Prefrontal cortex",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "UBERON:0000451",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "FLI 3.2-fold over control."
    },
    {
      "id": "n_nac",
      "label": "Nucleus accumbens",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "UBERON:0001882",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "FLI 4.8-fold over control."
    },
    {
      "id": "n_septum",
      "label": "Lateral septal nucleus",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "UBERON:0002663",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "high",
      "notes": "FLI 4.5-fold over control."
    },
    {
      "id": "n_frontostriatal",
      "label": "Frontostriatal circuit",
      "layer": 8,
      "kind": "circuit",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "medium",
      "notes": "Activation of frontostriatal system proposed as basis of antipsychotic-like action."
    },
    {
      "id": "n_pcp",
      "label": "Reversal of PCP-induced hyperlocomotion/rearing",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Predictive model of antipsychotic activity; no effect on basal locomotion (unlike haloperidol/clozapine)."
    },
    {
      "id": "n_memory",
      "label": "Memory/learning enhancement (nootropic)",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Reversed scopolamine- and ECS-induced memory deficits and improved acquisition; hypothesized noradrenergic mediation."
    },
    {
      "id": "n_scz",
      "label": "Schizophrenia negative/cognitive symptoms (indication)",
      "layer": 10,
      "kind": "indication",
      "primary_id": "MONDO:0005090",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Proposed clinical indication; only preclinical/predictive evidence retrieved. No RCT efficacy data confirmed."
    },
    {
      "id": "n_ae",
      "label": "no_verified_adverse_effect_data",
      "layer": 10,
      "kind": "placeholder",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "unknown",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Adverse-effect profile not characterized in retrieved sources."
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "n_oral",
      "target": "n_neb",
      "type": "delivers",
      "sign": 0,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rat"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "oral dosing",
        "route": "PO",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo behaviour (PCP model)",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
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
      "notes": "Oral neboglamine dose-dependently active in vivo."
    },
    {
      "id": "e2",
      "source": "n_neb",
      "target": "n_nmdar",
      "type": "pam",
      "sign": 1,
      "quant": {
        "metric": "efficacy enhancement / [3H]MK-801 binding increase",
        "value": "3-30",
        "unit": "µM (active range)",
        "assay": "NMDA-evoked [3H]NA release; [3H]MK-801 binding; glycine reversal of kynurenate block",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "glycine orthosteric site",
        "note": "Does not change glycine EC50 (21.5 µM); enhances glycine maximal efficacy; positive cooperativity with glycine indicates a distinct allosteric site."
      },
      "condition": {
        "applies_when": "baseline glycine present",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "cortical/hippocampal membranes and slices (in vitro)",
        "citations": [
          {
            "id": "PMID:9294970",
            "title": "Characterization of a Novel Putative Cognition Enhancer Mediating Facilitation of Glycine Effect on Strychnine-Resistant Sites Coupled to NMDA
Receptor Complex",
            "year": 1997
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 1,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Core mechanism: allosteric potentiation of the glycineB co-agonist site, NOT direct glycine-site co-agonism."
    },
    {
      "id": "e3",
      "source": "n_nmdar",
      "target": "n_na",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": "NMDA-evoked [3H]noradrenaline release",
        "value": null,
        "unit": null,
        "assay": "hippocampal slice superfusion; frontal cortex punches; in vivo microdialysis",
        "species": "rat"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "NMDA receptor co-activated",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "hippocampal slices, frontal cortex punches, in vivo microdialysis",
        "citations": [
          {
            "id": "PMID:9294970",
            "title": "Characterization of a Novel Putative Cognition Enhancer Mediating Facilitation of Glycine Effect on Strychnine-Resistant Sites Coupled to NMDA
Receptor Complex",
            "year": 1997
          },
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
          },
          {
            "id": "PMID:9004193",
            "title": "CR 2249: A New Putative Memory Enhancer. Behavioural Studies on Learning and Memory in Rats and Mice",
            "year": 1996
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
      "notes": "Restores NMDA-mediated release blunted by PCP; increases hippocampal NA and reduces DHPG efflux in vivo."
    },
    {
      "id": "e4",
      "source": "n_nmdar",
      "target": "n_ca",
      "type": "channel_open",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rat"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "glutamate + glycine co-bound",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "canonical NMDA channel biophysics",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Increased channel activity is inferred from increased [3H]MK-801 (open-channel) binding; direct Ca2+ measurement for neboglamine not retrieved."
    },
    {
      "id": "e5",
      "source": "n_nmdar",
      "target": "n_cfos",
      "type": "expression_up",
      "sign": 1,
      "quant": {
        "metric": "Fos-like immunoreactivity",
        "value": "3.2-4.8",
        "unit": "fold over control (region-dependent)",
        "assay": "immunohistochemistry",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "dorsolateral striatum",
        "note": "No FLI increase in dorsolateral striatum (unlike haloperidol 390-fold), consistent with low EPS liability."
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
        "system": "in vivo forebrain immunohistochemistry",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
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
      "notes": "FLI pattern matched d-serine and clozapine, not haloperidol."
    },
    {
      "id": "e6",
      "source": "n_cfos",
      "target": "n_activation",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "FLI as activation marker",
        "species": "rat"
      },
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
        "system": "in vivo immunohistochemistry",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": true,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "c-Fos induction is read as the neuronal-activation signature."
    },
    {
      "id": "e7",
      "source": "n_activation",
      "target": "n_pfc",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "FLI",
        "value": "3.2",
        "unit": "fold over control",
        "assay": "immunohistochemistry",
        "species": "rat"
      },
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
        "system": "in vivo immunohistochemistry",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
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
      "notes": null
    },
    {
      "id": "e8",
      "source": "n_activation",
      "target": "n_nac",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "FLI",
        "value": "4.8",
        "unit": "fold over control",
        "assay": "immunohistochemistry",
        "species": "rat"
      },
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
        "system": "in vivo immunohistochemistry",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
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
      "notes": null
    },
    {
      "id": "e9",
      "source": "n_activation",
      "target": "n_septum",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "FLI",
        "value": "4.5",
        "unit": "fold over control",
        "assay": "immunohistochemistry",
        "species": "rat"
      },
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
        "system": "in vivo immunohistochemistry",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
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
      "notes": null
    },
    {
      "id": "e10",
      "source": "n_pfc",
      "target": "n_frontostriatal",
      "type": "component_of",
      "sign": 0,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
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
        "system": "neuroanatomy",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Anatomical framing of frontostriatal system."
    },
    {
      "id": "e11",
      "source": "n_nac",
      "target": "n_frontostriatal",
      "type": "component_of",
      "sign": 0,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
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
        "system": "neuroanatomy",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Anatomical framing of frontostriatal system."
    },
    {
      "id": "e12",
      "source": "n_frontostriatal",
      "target": "n_pcp",
      "type": "ameliorates",
      "sign": -1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "PCP-induced hyperlocomotion/rearing",
        "species": "rat"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "PCP challenge",
        "route": "PO/systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo behaviour",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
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
      "notes": "Predictive model of antipsychotic activity; basal locomotion unaffected."
    },
    {
      "id": "e13",
      "source": "n_na",
      "target": "n_memory",
      "type": "ameliorates",
      "sign": -1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "passive/active avoidance; scopolamine and ECS deficit models",
        "species": "rat/mouse"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "administered 45 min before training",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat/mouse",
        "system": "in vivo learning/memory behaviour",
        "citations": [
          {
            "id": "PMID:9004193",
            "title": "CR 2249: A New Putative Memory Enhancer. Behavioural Studies on Learning and Memory in Rats and Mice",
            "year": 1996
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
      "notes": "Nootropic effect hypothesized to be noradrenergically mediated; sign -1 = reduces memory deficit."
    },
    {
      "id": "e14",
      "source": "n_pcp",
      "target": "n_scz",
      "type": "treats",
      "sign": -1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "human (extrapolated)"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "translation from animal predictive model",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "translational inference",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Antipsychotic-like phenotype in predictive model implies but does not prove human efficacy."
    },
    {
      "id": "e15",
      "source": "n_neb",
      "target": "n_scz",
      "type": "treats",
      "sign": -1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "human"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "clinical development for negative/cognitive symptoms",
        "route": "PO",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "clinical development hypothesis",
        "citations": [],
        "inferred": true
      },
      "tier": "primary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Reached clinical evaluation, but no controlled human efficacy data retrieved; treatment claim remains unverified."
    },
    {
      "id": "e16",
      "source": "n_neb",
      "target": "n_ae",
      "type": "adverse_effect",
      "sign": 0,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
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
        "system": "no data",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Placeholder: adverse-effect profile not characterized in retrieved literature."
    }
  ],
  "overflow": {
    "nodes": [],
    "edges": []
  },
  "catalog_check": {
    "identification": "corrected",
    "corrections": [
      "Chemistry: the catalog calls it a 'glycine derivative'; neboglamine ((S)CR 2249, (S)-4-amino-5-[(4,4-dimethylcyclohexyl)amino]-5-oxopentanoic acid) is a
glutamic-acid/glutamine derivative, not a glycine derivative.",
      "Mechanism: the catalog calls it a 'glycine-site NMDA co-agonist (D-serine-adjacent)'; the retrieved primary pharmacology shows it is a positive allosteric
modulator / functional enhancer that acts at a site distinct from the glycine orthosteric pocket — it does not change glycine EC50 (21.5 µM) but increases glycine's
maximal efficacy and increases [3H]MK-801 binding with positive cooperativity (PMID:9294970). The 'D-serine-adjacent' phenotype is supported functionally: its c-Fos/FLI
activation pattern matches d-serine (PMID:20045056).",
      "Target/indication direction (schizophrenia negative symptoms) is directionally plausible and preclinically supported, but the confident clinical framing is not
verified by any RCT in the retrieved literature."
    ]
  },
  "warnings": [
    "No human RCT or PK/biomarker (E1/E2) data for neboglamine were retrieved; all direct evidence is in vitro (E4) or animal (E3). Clinical efficacy/'clinical status'
could not be independently confirmed and human-facing edges (e14, e15) are E6 inferred.",
    "primary_id/PubChem CID for the compound and the NMDA GluN1 target xref were not independently verified in-session; compound primary_id left null and UniProt for
GluN1 (Q05586) provided tentatively.",
    "No metabolites or active metabolic species were identified in retrieved sources, so layer 1 is omitted; downstream cascade starts from the parent (active S-enantiomer).",
    "Downstream Ca2+ influx and any kinase/CREB/transcriptional coupling beyond c-Fos are canonical NMDA inferences, not directly measured for neboglamine (edge e4
flagged E6/inferred; layer 5 omitted for honesty).",
    "Adverse-effect profile is uncharacterized in retrieved literature (placeholder node n_ae).",
    "A phase II add-on trial in schizophrenia is plausible given the compound's development history, but no such trial was retrieved here; the clozapine-augmentation
meta-analyses retrieved discuss glycine/d-serine/other glutamatergic agents, not neboglamine specifically."
  ]
}

## COMPLETE graphs2/nebo.json

sha256: 1f09e2a68d09cf79ac825a2790543790f98c02be665ab1a7be2461c3c0ae3cdb

{
  "schema_version": "1.2",
  "compound": {
    "name": "Neboglamine",
    "primary_id": null,
    "xrefs": {
      "aliases_chem": "(S)-4-amino-5-[(4,4-dimethylcyclohexyl)amino]-5-oxopentanoic acid"
    },
    "identity_status": "verified",
    "class": "NMDA receptor glycineB-site positive allosteric modulator (functional enhancer)",
    "modality": "small molecule (glutamic acid / glutamine derivative)",
    "aliases": [
      "(S)CR 2249",
      "CR 2249",
      "CR-2249",
      "nebostinel",
      "neboglamine"
    ]
  },
  "summary": "Neboglamine ((S)CR 2249) is the S-enantiomer of a glutamic-acid-derived small molecule that acts as a positive allosteric modulator of the
strychnine-insensitive glycineB co-agonist site of the NMDA receptor: it does not shift glycine potency (EC50) but enhances the maximal efficacy of glycine and increases
[3H]MK-801 binding with positive cooperativity, indicating action at a site distinct from the glycine orthosteric pocket. Downstream it restores NMDA-mediated cortical
neurotransmitter (noradrenaline) release, increases c-Fos/FLI in prefrontal cortex, nucleus accumbens and lateral septum (a d-serine-like, clozapine-like frontostriatal
pattern), reverses PCP-induced hyperlocomotion, and enhances memory in rodents, supporting development as an antipsychotic/pro-cognitive agent for schizophrenia negative
and cognitive symptoms. The vendor's label of 'glycine derivative / direct glycine co-agonist' is incorrect: it is a glutamic-acid derivative acting as an allosteric
potentiator, and no human RCT efficacy data were retrieved.",
  "nodes": [
    {
      "id": "n_neb",
      "label": "Neboglamine ((S)CR 2249)",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": {
        "chem": "(S)-4-amino-5-[(4,4-dimethylcyclohexyl)amino]-5-oxopentanoic acid"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Active S-enantiomer; no metabolites identified in retrieved literature, so layer-1 active-species/metabolite nodes omitted."
    },
    {
      "id": "n_oral",
      "label": "Oral administration",
      "layer": 0,
      "kind": "formulation",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "high",
      "notes": "Oral neboglamine produced dose-dependent CNS effects in rats."
    },
    {
      "id": "n_nmdar",
      "label": "NMDA receptor glycineB-site positive allosteric modulator (efficacy enhancer; separate allosteric site)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:Q05586",
      "xrefs": {
        "GtoPdb": "NMDA receptor family; glycine/GlyB site"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Acts at a site separate from the glycine orthosteric pocket; enhances glycine efficacy (not potency) and increases [3H]MK-801 binding with positive
cooperativity.",
      "_rev": [
        {
          "turn": "t2",
          "field": "label",
          "from": "NMDA receptor glycineB co-agonist site (GluN1/GluN2), allosteric potentiation",
          "to": "NMDA receptor glycineB-site positive allosteric modulator (efficacy enhancer; separate allosteric site)",
          "applied": true,
          "reason": "Second-pass sources reconfirm action at a site distinct from the glycine orthosteric pocket (efficacy enhancement, positive cooperativity), and the
2010 paper labels it a 'functional modulator of the glycine site' — label sharpened for precision.",
          "citations": [
            {
              "id": "PMID:9294970",
              "title": "Characterization of a Novel Putative Cognition Enhancer Mediating Facilitation of Glycine Effect on Strychnine-Resistant Sites Coupled to NMDA
Receptor Complex",
              "year": 1997
            },
            {
              "id": "PMID:20045056",
              "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
              "year": 2010
            }
          ]
        }
      ]
    },
    {
      "id": "n_ca",
      "label": "Ca2+ / cation influx through NMDA channel",
      "layer": 4,
      "kind": "ion",
      "primary_id": "ChEBI:29108",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Canonical NMDA-channel cation flux; not directly measured for neboglamine (inferred)."
    },
    {
      "id": "n_na",
      "label": "Increased NMDA-mediated neurotransmitter release (noradrenaline)",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": "ChEBI:18357",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Facilitates NMDA-evoked [3H]NA release from hippocampal slices; restores release blunted by PCP; increases hippocampal NA in vivo with reduced DHPG
(DOPEG) efflux."
    },
    {
      "id": "n_cfos",
      "label": "c-Fos / Fos-like immunoreactivity (immediate-early gene)",
      "layer": 6,
      "kind": "transcription_factor",
      "primary_id": "HGNC:3796",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "FLI used as marker of neuronal activation; pattern matched d-serine and overlapped clozapine."
    },
    {
      "id": "n_activation",
      "label": "Regional neuronal activation",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0051592",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Increased forebrain neuronal activation without dorsolateral striatal activation (unlike haloperidol)."
    },
    {
      "id": "n_pfc",
      "label": "Prefrontal cortex",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "UBERON:0000451",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "FLI 3.2-fold over control."
    },
    {
      "id": "n_nac",
      "label": "Nucleus accumbens",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "UBERON:0001882",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "FLI 4.8-fold over control."
    },
    {
      "id": "n_septum",
      "label": "Lateral septal nucleus",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "UBERON:0002663",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "high",
      "notes": "FLI 4.5-fold over control."
    },
    {
      "id": "n_frontostriatal",
      "label": "Frontostriatal circuit",
      "layer": 8,
      "kind": "circuit",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "medium",
      "notes": "Activation of frontostriatal system proposed as basis of antipsychotic-like action."
    },
    {
      "id": "n_pcp",
      "label": "Reversal of PCP-induced hyperlocomotion/rearing",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Predictive model of antipsychotic activity; no effect on basal locomotion (unlike haloperidol/clozapine)."
    },
    {
      "id": "n_memory",
      "label": "Memory/learning enhancement (nootropic)",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Reversed scopolamine- and ECS-induced memory deficits and improved acquisition; hypothesized noradrenergic mediation."
    },
    {
      "id": "n_scz",
      "label": "Schizophrenia negative/cognitive symptoms (indication)",
      "layer": 10,
      "kind": "indication",
      "primary_id": "MONDO:0005090",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Proposed clinical indication; only preclinical/predictive evidence retrieved. No RCT efficacy data confirmed."
    },
    {
      "id": "n_ae",
      "label": "no_verified_adverse_effect_data",
      "layer": 10,
      "kind": "placeholder",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "unknown",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Adverse-effect profile not characterized in retrieved sources."
    },
    {
      "id": "pn_ltp",
      "label": "Hippocampal long-term potentiation (LTP)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0060291",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "NMDA-dependent LTP is the canonical substrate linking enhanced NMDA function to memory; not directly measured for neboglamine (inferred intermediate on
the memory path).",
      "_p2": "t2"
    },
    {
      "id": "pn_desens",
      "label": "Chronic NMDAR desensitization / internalization (tolerance mechanism)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0043198",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Class effect: sustained glycineB-site agonism (glycine, D-serine, D-cycloserine, ACPC) promotes NMDAR internalization/desensitization; extrapolated to
neboglamine, untested.",
      "_p2": "t2"
    },
    {
      "id": "pn_nr2c",
      "label": "GluN2C (NR2C) subunit RNA upregulation",
      "layer": 6,
      "kind": "gene",
      "primary_id": "HGNC:4587",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Sustained ACPC exposure selectively raised NR2C RNA (~2.5-fold) without NR1/NR2A/NR2B change; class inference, not shown for neboglamine.",
      "_p2": "t2"
    },
    {
      "id": "pn_tolerance",
      "label": "Tolerance / loss of efficacy with chronic dosing",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Chronic glycineB enhancers show no clear long-term clinical benefit despite acute efficacy; proposed tachyphylaxis for the class.",
      "_p2": "t2"
    },
    {
      "id": "pn_excitotox",
      "label": "NMDA-mediated excitotoxicity (excess Ca2+ load)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0060291",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "GlycineB co-agonism potentiates NMDA-mediated neurotoxicity; potential on-target liability of enhancers, not demonstrated for neboglamine.",
      "_p2": "t2"
    },
    {
      "id": "pn_neurotox",
      "label": "On-target excitotoxic neurotoxicity (theoretical adverse effect)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Theoretical class adverse effect (e.g., relevance to ALS/neurodegeneration); no neboglamine safety data retrieved.",
      "_p2": "t2"
    },
    {
      "id": "pn_gi",
      "label": "Gastrointestinal upset (glycineB-agonist class)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": "HP:0011024",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Recurrent GI upset reported with glycine; class-level inference, not reported for neboglamine specifically.",
      "_p2": "t2"
    },
    {
      "id": "pn_reward",
      "label": "Reward/motivation, reduced anhedonia (mesolimbic)",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Implied by nucleus accumbens/frontostriatal activation; a mechanistic route to improvement of motivational negative symptoms (anhedonia/avolition). Not
directly measured.",
      "_p2": "t2"
    },
    {
      "id": "pn_eps",
      "label": "Extrapyramidal symptoms (predicted low risk)",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": "HP:0002071",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Neboglamine caused NO dorsolateral-striatal FLI (vs haloperidol 390-fold) and did not alter basal locomotion, predicting low EPS/catalepsy liability.",
      "_p2": "t2"
    },
    {
      "id": "pn_cocaine",
      "label": "Cocaine/stimulant use disorder (investigational, mechanism-class)",
      "layer": 10,
      "kind": "indication",
      "primary_id": "MONDO:0007037",
      "xrefs": {},
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Glutamatergic/NMDA modulators (e.g., AFQ056, ketamine, N-acetylcysteine) are under investigation for cocaine use disorder; a plausible class use. No
neboglamine-specific cocaine trial was retrieved.",
      "_p2": "t2"
    },
    {
      "id": "pn_human_ctx",
      "label": "Human neocortex (ex vivo slices)",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "UBERON:0001950",
      "xrefs": {},
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Human neocortical slices used in the kynurenate test; first human-tissue confirmation that CR 2249 acts on the NMDA/glycineB complex, previously only
shown in rat.",
      "_p2": "t3"
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "n_oral",
      "target": "n_neb",
      "type": "delivers",
      "sign": 0,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rat"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "oral dosing",
        "route": "PO",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo behaviour (PCP model)",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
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
      "notes": "Oral neboglamine dose-dependently active in vivo."
    },
    {
      "id": "e2",
      "source": "n_neb",
      "target": "n_nmdar",
      "type": "pam",
      "sign": 1,
      "quant": {
        "metric": "efficacy enhancement / [3H]MK-801 binding increase",
        "value": "3-30",
        "unit": "µM (active range)",
        "assay": "NMDA-evoked [3H]NA release; [3H]MK-801 binding; glycine reversal of kynurenate block",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "glycine orthosteric site",
        "note": "Does not change glycine EC50 (21.5 µM); enhances glycine maximal efficacy; positive cooperativity with glycine indicates a distinct allosteric site.
Stereoselective: active S-enantiomer CR 2249 prevents kynurenate block of NMDA-evoked NE release (EC50 <10 µM) whereas its enantiomer CR 2361 is inactive, confirming a
defined stereospecific site."
      },
      "condition": {
        "applies_when": "baseline glycine present; acute / single-exposure",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "cortical/hippocampal membranes and slices (in vitro)",
        "citations": [
          {
            "id": "PMID:9294970",
            "title": "Characterization of a Novel Putative Cognition Enhancer Mediating Facilitation of Glycine Effect on Strychnine-Resistant Sites Coupled to NMDA
Receptor Complex",
            "year": 1997
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 1,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Core mechanism: allosteric potentiation of the glycineB co-agonist site, NOT direct glycine-site co-agonism.",
      "_rev": [
        {
          "turn": "t3",
          "field": "selectivity.note",
          "from": "Does not change glycine EC50 (21.5 µM); enhances glycine maximal efficacy; positive cooperativity with glycine indicates a distinct allosteric site.",
          "to": "Does not change glycine EC50 (21.5 µM); enhances glycine maximal efficacy; positive cooperativity with glycine indicates a distinct allosteric site.
Stereoselective: active S-enantiomer CR 2249 prevents kynurenate block of NMDA-evoked NE release (EC50 <10 µM) whereas its enantiomer CR 2361 is inactive, confirming a
defined stereospecific site.",
          "applied": true,
          "reason": "The kynurenate-test paper adds stereoselectivity (CR 2249 active vs CR 2361 inactive) and confirms glycineB-site action in human tissue, supporting a
defined binding site rather than nonspecific enhancement.",
          "citations": [
            {
              "id": "PMID:10381808",
              "title": "Activity of putative cognition enhancers in kynurenate test performed with human neocortex slices",
              "year": 1999
            }
          ]
        },
        {
          "turn": "t4",
          "field": "condition.applies_when",
          "from": "baseline glycine present",
          "to": "baseline glycine present; acute / single-exposure",
          "applied": true,
          "reason": "Reconciliation with the chronic-dosing desensitization branch (p3): e2 captures the acute positive allosteric potentiation of the glycineB site,
which must be separated in time course from the opposing chronic NMDAR downregulation modelled by p3. Making e2's condition explicitly acute gives the two edges disjoint
applies_when.",
          "citations": [
            {
              "id": "PMID:9294970",
              "title": "Characterization of a Novel Putative Cognition Enhancer Mediating Facilitation of Glycine Effect on Strychnine-Resistant Sites Coupled to NMDA
Receptor Complex",
              "year": 1997
            }
          ]
        }
      ]
    },
    {
      "id": "e3",
      "source": "n_nmdar",
      "target": "n_na",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": "NMDA-evoked [3H]noradrenaline release",
        "value": null,
        "unit": null,
        "assay": "hippocampal slice superfusion; frontal cortex punches; in vivo microdialysis",
        "species": "rat"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "NMDA receptor co-activated",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat; corroborated in human neocortex ex vivo (see p13)",
        "system": "hippocampal slices, frontal cortex punches, in vivo microdialysis",
        "citations": [
          {
            "id": "PMID:9294970",
            "title": "Characterization of a Novel Putative Cognition Enhancer Mediating Facilitation of Glycine Effect on Strychnine-Resistant Sites Coupled to NMDA
Receptor Complex",
            "year": 1997
          },
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
          },
          {
            "id": "PMID:9004193",
            "title": "CR 2249: A New Putative Memory Enhancer. Behavioural Studies on Learning and Memory in Rats and Mice",
            "year": 1996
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
      "notes": "Restores NMDA-mediated release blunted by PCP; increases hippocampal NA and reduces DHPG efflux in vivo.",
      "_rev": [
        {
          "turn": "t3",
          "field": "evidence.species",
          "from": "rat",
          "to": "rat; corroborated in human neocortex ex vivo (see p13)",
          "applied": true,
          "reason": "The NMDAR->noradrenaline-release step is no longer rodent-only; it is reproduced in ex vivo human neocortex, materially raising translational
confidence for this core edge.",
          "citations": [
            {
              "id": "PMID:10381808",
              "title": "Activity of putative cognition enhancers in kynurenate test performed with human neocortex slices",
              "year": 1999
            }
          ]
        }
      ]
    },
    {
      "id": "e4",
      "source": "n_nmdar",
      "target": "n_ca",
      "type": "channel_open",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "rat"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "glutamate + glycine co-bound",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "canonical NMDA channel biophysics",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Increased channel activity is inferred from increased [3H]MK-801 (open-channel) binding; direct Ca2+ measurement for neboglamine not retrieved.",
      "_tier0": "secondary"
    },
    {
      "id": "e5",
      "source": "n_nmdar",
      "target": "n_cfos",
      "type": "expression_up",
      "sign": 1,
      "quant": {
        "metric": "Fos-like immunoreactivity",
        "value": "3.2-4.8",
        "unit": "fold over control (region-dependent)",
        "assay": "immunohistochemistry",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "dorsolateral striatum",
        "note": "No FLI increase in dorsolateral striatum (unlike haloperidol 390-fold), consistent with low EPS liability."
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
        "system": "in vivo forebrain immunohistochemistry",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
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
      "notes": "FLI pattern matched d-serine and clozapine, not haloperidol."
    },
    {
      "id": "e6",
      "source": "n_cfos",
      "target": "n_activation",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "FLI as activation marker",
        "species": "rat"
      },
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
        "system": "in vivo immunohistochemistry",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.7,
      "collapsed": true,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "c-Fos induction is read as the neuronal-activation signature."
    },
    {
      "id": "e7",
      "source": "n_activation",
      "target": "n_pfc",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "FLI",
        "value": "3.2",
        "unit": "fold over control",
        "assay": "immunohistochemistry",
        "species": "rat"
      },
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
        "system": "in vivo immunohistochemistry",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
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
      "notes": null
    },
    {
      "id": "e8",
      "source": "n_activation",
      "target": "n_nac",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "FLI",
        "value": "4.8",
        "unit": "fold over control",
        "assay": "immunohistochemistry",
        "species": "rat"
      },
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
        "system": "in vivo immunohistochemistry",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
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
      "notes": null
    },
    {
      "id": "e9",
      "source": "n_activation",
      "target": "n_septum",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": "FLI",
        "value": "4.5",
        "unit": "fold over control",
        "assay": "immunohistochemistry",
        "species": "rat"
      },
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
        "system": "in vivo immunohistochemistry",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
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
      "notes": null
    },
    {
      "id": "e10",
      "source": "n_pfc",
      "target": "n_frontostriatal",
      "type": "component_of",
      "sign": 0,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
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
        "system": "neuroanatomy",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Anatomical framing of frontostriatal system."
    },
    {
      "id": "e11",
      "source": "n_nac",
      "target": "n_frontostriatal",
      "type": "component_of",
      "sign": 0,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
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
        "system": "neuroanatomy",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Anatomical framing of frontostriatal system."
    },
    {
      "id": "e12",
      "source": "n_frontostriatal",
      "target": "n_pcp",
      "type": "ameliorates",
      "sign": -1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "PCP-induced hyperlocomotion/rearing",
        "species": "rat"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "PCP challenge",
        "route": "PO/systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo behaviour",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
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
      "notes": "Predictive model of antipsychotic activity; basal locomotion unaffected."
    },
    {
      "id": "e13",
      "source": "n_na",
      "target": "n_memory",
      "type": "ameliorates",
      "sign": -1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": "passive/active avoidance; scopolamine and ECS deficit models; hippocampal microdialysis showing increased NA and reduced DHPG (DOPEG) efflux (reduced NA
degradation)",
        "species": "rat/mouse"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "administered 45 min before training",
        "route": "systemic",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat/mouse",
        "system": "in vivo learning/memory behaviour",
        "citations": [
          {
            "id": "PMID:9004193",
            "title": "CR 2249: A New Putative Memory Enhancer. Behavioural Studies on Learning and Memory in Rats and Mice",
            "year": 1996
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
      "notes": "Nootropic effect hypothesized to be noradrenergically mediated; sign -1 = reduces memory deficit.",
      "_rev": [
        {
          "turn": "t2",
          "field": "quant.assay",
          "from": "passive/active avoidance; scopolamine and ECS deficit models",
          "to": "passive/active avoidance; scopolamine and ECS deficit models; hippocampal microdialysis showing increased NA and reduced DHPG (DOPEG) efflux (reduced NA
degradation)",
          "applied": true,
          "reason": "Second-pass re-read of the 1996 primary study confirms the noradrenergic mechanism includes reduced DHPG efflux (decreased NA catabolism),
strengthening the noradrenergic attribution of the nootropic effect.",
          "citations": [
            {
              "id": "PMID:9004193",
              "title": "CR 2249: A New Putative Memory Enhancer. Behavioural Studies on Learning and Memory in Rats and Mice",
              "year": 1996
            }
          ]
        }
      ]
    },
    {
      "id": "e14",
      "source": "n_pcp",
      "target": "n_scz",
      "type": "treats",
      "sign": -1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "human (extrapolated)"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "translation from animal predictive model",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "translational inference",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Antipsychotic-like phenotype in predictive model implies but does not prove human efficacy."
    },
    {
      "id": "e15",
      "source": "n_neb",
      "target": "n_scz",
      "type": "treats",
      "sign": -1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": "human"
      },
      "selectivity": null,
      "condition": {
        "applies_when": "clinical development for negative/cognitive symptoms",
        "route": "PO",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "clinical development hypothesis",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Reached clinical evaluation, but no controlled human efficacy data retrieved; treatment claim remains unverified.",
      "_tier0": "primary"
    },
    {
      "id": "e16",
      "source": "n_neb",
      "target": "n_ae",
      "type": "adverse_effect",
      "sign": 0,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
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
        "system": "no data",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Placeholder: adverse-effect profile not characterized in retrieved literature."
    },
    {
      "id": "p1",
      "source": "n_nmdar",
      "target": "pn_ltp",
      "type": "upstream_activates",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": null,
      "condition": {
        "applies_when": "enhanced NMDA function",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "canonical NMDA-dependent plasticity",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Mechanistic basis: NMDAR activation is required for hippocampal LTP; not directly tested for neboglamine.",
      "_p2": "t2",
      "_tier0": "secondary"
    },
    {
      "id": "p2",
      "source": "pn_ltp",
      "target": "n_memory",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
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
        "system": "LTP-memory correlation",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Parallel to the noradrenergic route (e13); the 1996 study attributed the memory effect primarily to noradrenaline, so this NMDA/LTP branch is inferential.",
      "_p2": "t2",
      "_tier0": "secondary"
    },
    {
      "id": "p3",
      "source": "n_nmdar",
      "target": "pn_desens",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": null,
      "condition": {
        "applies_when": "chronic/sustained dosing",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "class extrapolation (in vitro glycineB ligands)",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.45,
      "collapsed": false,
      "hidden_members": [],
      "feedback": true,
      "blend_emergent": false,
      "notes": "Mechanistic basis: prolonged exposure to glycineB agonists/partial agonists (glycine, D-serine, D-cycloserine, ACPC) desensitizes/internalizes NMDARs
(Boje 1993 PMID:8096423; Fossom 1995 PMID:8848014; Yao & Zhou 2016 'Enhancing NMDA Receptor Function: Recent Progress on Allosteric Modulators'). Feedback flag =
homeostatic downregulation of the target. Untested for neboglamine.",
      "_p2": "t2"
    },
    {
      "id": "p4",
      "source": "pn_desens",
      "target": "pn_nr2c",
      "type": "expression_up",
      "sign": 1,
      "quant": {
        "metric": "NR2C RNA",
        "value": "~2.5",
        "unit": "fold",
        "assay": "cerebellar granule cells, ACPC 24 h",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "NR1/NR2A/NR2B",
        "note": "Selective for NR2C RNA in the class study."
      },
      "condition": {
        "applies_when": "chronic exposure",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "class extrapolation",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Quant is from the ACPC class study (Fossom 1995 PMID:8848014); attributed to neboglamine only by inference, hence E6.",
      "_p2": "t2"
    },
    {
      "id": "p5",
      "source": "pn_desens",
      "target": "pn_tolerance",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": null,
      "condition": {
        "applies_when": "chronic dosing",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "class inference",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.4,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Basis: acute but not sustained efficacy reported for glycineB enhancers (Yao & Zhou 2016). Predicts possible tachyphylaxis with chronic neboglamine.",
      "_p2": "t2"
    },
    {
      "id": "p6",
      "source": "n_nmdar",
      "target": "pn_excitotox",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": null,
      "condition": {
        "applies_when": "excessive co-agonism + high glutamate",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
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
      "notes": "Basis: glycineB-site occupancy potentiates NMDA-mediated neurotoxicity (Patel 1990 PMID:2106010; Yao & Zhou 2016). On-target risk of enhancers; not
demonstrated for neboglamine, and its PAM (efficacy-only) profile may limit this vs a full orthosteric agonist.",
      "_p2": "t2"
    },
    {
      "id": "p7",
      "source": "pn_excitotox",
      "target": "pn_neurotox",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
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
        "system": "class inference",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": true,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Theoretical adverse outcome; no neboglamine toxicology retrieved.",
      "_p2": "t2"
    },
    {
      "id": "p8",
      "source": "n_neb",
      "target": "pn_gi",
      "type": "adverse_effect",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": "PO",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "class inference",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Basis: recurrent GI upset reported with glycine dosing (Yao & Zhou 2016). Not reported for neboglamine; speculative.",
      "_p2": "t2"
    },
    {
      "id": "p9",
      "source": "n_nac",
      "target": "pn_reward",
      "type": "causes",
      "sign": 1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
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
        "system": "circuit inference from FLI activation",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.35,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Basis: neboglamine activated nucleus accumbens (FLI 4.8-fold, PMID:20045056), the mesolimbic reward hub; provides a plausible route to reduced
anhedonia/avolition. Behavioral reward endpoints not tested.",
      "_p2": "t2"
    },
    {
      "id": "p10",
      "source": "pn_reward",
      "target": "n_scz",
      "type": "ameliorates",
      "sign": -1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": null,
      "condition": {
        "applies_when": "motivational negative symptoms",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "translational inference",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Anhedonia/avolition are core negative symptoms; mechanistic link only.",
      "_p2": "t2"
    },
    {
      "id": "p11",
      "source": "n_neb",
      "target": "pn_eps",
      "type": "adverse_effect",
      "sign": 0,
      "quant": {
        "metric": "dorsolateral striatal FLI",
        "value": "no increase",
        "unit": "vs haloperidol 390-fold",
        "assay": "immunohistochemistry + basal locomotion",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "haloperidol",
        "note": "Absence of dorsal-striatal activation and no change in basal locomotion predict low EPS/catalepsy liability."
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
        "system": "in vivo immunohistochemistry + behaviour",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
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
      "notes": "Edge records a PREDICTED LOW EPS risk (favorable), supported by the striatal-sparing FLI pattern; not a confirmed human adverse effect.",
      "_p2": "t2"
    },
    {
      "id": "p12",
      "source": "n_neb",
      "target": "pn_cocaine",
      "type": "treats",
      "sign": -1,
      "quant": {
        "metric": null,
        "value": null,
        "unit": null,
        "assay": null,
        "species": null
      },
      "selectivity": null,
      "condition": {
        "applies_when": "mechanism-class hypothesis",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": null,
        "system": "mechanism-class inference",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.2,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Basis: glutamatergic/NMDA modulators are being investigated for cocaine use disorder (Karila 2008 PMID:17927843; Correll 2023 World Psychiatry). No
neboglamine-specific cocaine study was retrieved; kept minor/inferred.",
      "_p2": "t2"
    },
    {
      "id": "p13",
      "source": "n_nmdar",
      "target": "n_na",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": "prevention of 300 µM kynurenate block of NMDA-evoked [3H]NE release",
        "value": "<10",
        "unit": "µM (EC50)",
        "assay": "kynurenate test, human neocortex slice superfusion",
        "species": "human"
      },
      "selectivity": {
        "fold": null,
        "vs": "enantiomer CR 2361",
        "note": "Stereoselective: active S-enantiomer CR 2249 prevents kynurenate antagonism; the enantiomer CR 2361 does not."
      },
      "condition": {
        "applies_when": "glycineB site antagonized by kynurenate",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human",
        "system": "ex vivo human neocortex slices",
        "citations": [
          {
            "id": "PMID:10381808",
            "title": "Activity of putative cognition enhancers in kynurenate test performed with human neocortex slices",
            "year": 1999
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
      "notes": "Human-tissue analogue of rat edge e3: by preventing the glycineB antagonist kynurenate from blocking NMDA-evoked NE release, CR 2249 confirms
glycineB-site facilitation in human cortex. Ex vivo tissue = E4, not in vivo human (not E2).",
      "_p2": "t3"
    },
    {
      "id": "p14",
      "source": "n_na",
      "target": "pn_human_ctx",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": "NMDA-evoked [3H]NE release",
        "value": null,
        "unit": null,
        "assay": "kynurenate test",
        "species": "human"
      },
      "selectivity": null,
      "condition": {
        "applies_when": null,
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human",
        "system": "ex vivo human neocortex slices",
        "citations": [
          {
            "id": "PMID:10381808",
            "title": "Activity of putative cognition enhancers in kynurenate test performed with human neocortex slices",
            "year": 1999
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
      "notes": "Locates the noradrenergic-facilitation effect anatomically in human neocortical tissue.",
      "_p2": "t3"
    }
  ],
  "overflow": {
    "nodes": [],
    "edges": []
  },
  "catalog_check": {
    "identification": "corrected",
    "corrections": [
      "Chemistry: the catalog calls it a 'glycine derivative'; neboglamine ((S)CR 2249, (S)-4-amino-5-[(4,4-dimethylcyclohexyl)amino]-5-oxopentanoic acid) is a
glutamic-acid/glutamine derivative, not a glycine derivative.",
      "Mechanism: the catalog calls it a 'glycine-site NMDA co-agonist (D-serine-adjacent)'; the retrieved primary pharmacology shows it is a positive allosteric
modulator / functional enhancer that acts at a site distinct from the glycine orthosteric pocket — it does not change glycine EC50 (21.5 µM) but increases glycine's
maximal efficacy and increases [3H]MK-801 binding with positive cooperativity (PMID:9294970). The 'D-serine-adjacent' phenotype is supported functionally: its c-Fos/FLI
activation pattern matches d-serine (PMID:20045056).",
      "Target/indication direction (schizophrenia negative symptoms) is directionally plausible and preclinically supported, but the confident clinical framing is not
verified by any RCT in the retrieved literature."
    ]
  },
  "warnings": [
    "No human RCT or PK/biomarker (E1/E2) data for neboglamine were retrieved; all direct evidence is in vitro (E4) or animal (E3). Clinical efficacy/'clinical status'
could not be independently confirmed and human-facing edges (e14, e15) are E6 inferred.",
    "primary_id/PubChem CID for the compound and the NMDA GluN1 target xref were not independently verified in-session; compound primary_id left null and UniProt for
GluN1 (Q05586) provided tentatively.",
    "No metabolites or active metabolic species were identified in retrieved sources, so layer 1 is omitted; downstream cascade starts from the parent (active S-enantiomer).",
    "Downstream Ca2+ influx and any kinase/CREB/transcriptional coupling beyond c-Fos are canonical NMDA inferences, not directly measured for neboglamine (edge e4
flagged E6/inferred; layer 5 omitted for honesty).",
    "Adverse-effect profile is uncharacterized in retrieved literature (placeholder node n_ae).",
    "A phase II add-on trial in schizophrenia is plausible given the compound's development history, but no such trial was retrieved here; the clozapine-augmentation
meta-analyses retrieved discuss glycine/d-serine/other glutamatergic agents, not neboglamine specifically."
  ],
  "pass2": {
    "turns": [
      {
        "turn": "t2",
        "name": "audit",
        "article_id": "<id>",
        "truncated": false,
        "summary": "Reclassified the primary target from \"co-agonist site\" to a **positive allosteric modulator at a separate allosteric site** (efficacy-only
enhancement, positive cooperativity), sharpening the first-pass label.\nAdded a **chronic-dosing tolerance branch** (NMDAR desensitization/internalization → NR2C
upregulation → tachyphylaxis) and an **on-target excitotoxicity** liability, both E6 class-inferences from D-serine/D-cycloserine/ACPC data since no neboglamine chronic
study exists.\nAdded neuropsychiatric consequences the mechanism implies: a **mesolimbic reward/anti-anhedonia** route and a **predicted-low-EPS** edge (E3, from the
striatal-sparing FLI pattern), plus a speculative **glutamatergic-class cocaine-use-disorder** indication.\nStrengthened the noradrenergic memory route by capturing
**reduced DHPG efflux** (decreased NA catabolism) from the 1996 primary study.\nSix honest negatives logged — no off-target binding panel, no human PK/occupancy, no
endocrine data, no Russian-language literature (correctly, as it is an Italian small molecule), and no retrievable schizophrenia or cocaine trial outcomes.",
        "counts": {
          "add_nodes": 10,
          "add_edges": 12,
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
        "summary": "First human-tissue evidence added: CR 2249 prevents kynurenate blockade of NMDA-evoked NE release in ex vivo human neocortex (EC50 <10 µM), graded E4,
previously the graph had only rat data for this step.\n\nNew stereoselectivity confirmed and written into e2 — the active S-enantiomer CR 2249 works while its enantiomer
CR 2361 does not, evidence of a defined stereospecific glycineB-coupled site.\n\nCore NMDAR→noradrenaline edge (e3) upgraded from rodent-only to rodent + human ex vivo
corroboration, raising translational confidence.\n\nCorrected a prior negative: the \"all evidence is rodent/in vitro\" framing was overstated — human ex vivo tissue data
exist, though in vivo human PK/PET/occupancy remains genuinely absent.\n\nThe paper is on-compound and was accepted (excerpt-only); no retractions were warranted, and the
off-target binding-panel gap still stands.",
        "counts": {
          "add_nodes": 1,
          "add_edges": 2,
          "revise": 2,
          "retract": 0,
          "verdicts": 1
        }
      },
      {
        "turn": "t4",
        "name": "finalize",
        "article_id": "<id>",
        "truncated": false,
        "summary": "Re-tiered to a readable core: 8 primary edges forming the compound→glycineB-PAM→noradrenaline/c-Fos→frontostriatal-activation→PCP-reversal spine (all
E3/E4, including the human-tissue edge p13), and 12 secondary edges covering memory, the clinical indication, predicted-low-EPS, the tolerance branch, and the reward
route; the remaining 10 E6 inferential edges drop to minor.\n\nReconciled the one real directional tension — acute potentiation (e2) versus chronic NMDAR desensitization
(p3) — by narrowing e2's condition to acute, leaving the two edges with disjoint time-course conditions.\n\nConfirmed e3 and p13 are complementary (rodent vs ex vivo
human) not contradictory, and e13/p2 are consistent parallel pro-memory routes.\n\nNo unverified citations, no failed revisions, and no schema problems were flagged, so
no downgrades or retractions were needed.\n\nGraph finalized at 26 nodes / 30 edges, within all caps.",
        "counts": {
          "add_nodes": 0,
          "add_edges": 0,
          "revise": 1,
          "retract": 0,
          "verdicts": 0,
          "retier": {
            "primary": 8,
            "secondary": 12,
            "changed": 4,
            "unknown": 0
          },
          "reconciled": 3
        }
      }
    ],
    "verdicts": [
      {
        "pmid": "10381808",
        "used": true,
        "access": "excerpt_only",
        "reason": "Judged from the provided excerpt (full text not retrieved). Relevant and on-compound: CR 2249 = neboglamine's active S-enantiomer. It prevents 300 µM
kynurenate (a glycineB antagonist) from blocking NMDA-evoked [3H]NE release in HUMAN neocortex slices with EC50 <10 µM, while the enantiomer CR 2361 is inactive. Supports
(a) a new human-tissue edge p13/p14 for the glycineB->NE-release step, (b) a stereoselectivity revision to e2, and (c) a species upgrade to e3. Graded E4 (ex vivo human
tissue slices), not E2, per the schema's in vitro/ex vivo definition.",
        "turn": "t3"
      }
    ],
    "searched_not_found": [
      {
        "topic": "Neboglamine-specific cocaine/stimulant use-disorder trial or animal self-administration study",
        "detail": "Searched 'neboglamine effect on cocaine self-administration or reinstatement' and cocaine-pharmacotherapy reviews; retrieved only generic
cocaine-treatment reviews (PMID:17927843, JGIM 2019, World Psychiatry 2023) with no mention of neboglamine. Its cocaine indication could not be confirmed.",
        "turn": "t2"
      },
      {
        "topic": "Off-target receptor/enzyme/transporter/channel binding panel for neboglamine",
        "detail": "Searched 'receptor binding profile and selectivity of neboglamine/CR 2249'; the only characterization retrieved (PMID:9294970) profiled NMDA/glycineB
coupling only. No 5-HT, dopamine, adrenergic, sigma, MAO, or transporter affinity data were found.",
        "turn": "t2"
      },
      {
        "topic": "Human PK, PET/SPECT receptor occupancy, or CSF biomarker data (E2)",
        "detail": "No human mechanistic/PK/occupancy studies for neboglamine were returned by any query; all direct evidence remains in vitro (E4) or rodent (E3).",
        "turn": "t2"
      },
      {
        "topic": "Hormone/endocrine effects (prolactin, cortisol, HPA axis)",
        "detail": "No neboglamine endocrine data retrieved; glycineB PAM mechanism is not predicted to elevate prolactin (contrasts with D2-blocking antipsychotics), but
this is untested.",
        "turn": "t2"
      },
      {
        "topic": "Russian/Eastern-European primary literature (Bull Exp Biol Med, Neurosci Behav Physiol, etc.)",
        "detail": "Searched for expression-level and neurotransmitter-enzyme studies; none found. Neboglamine ((S)CR 2249) is an Italian Rotta/Rottapharm glutamic-acid
derivative, not a peptide bioregulator, so it does not sit in that Eastern-bloc literature — a genuine negative rather than an untranslated gap.",
        "turn": "t2"
      },
      {
        "topic": "Neboglamine schizophrenia clinical-trial efficacy and adverse-event results",
        "detail": "Searched 'neboglamine add-on to clozapine RCT' and 'adverse effects of neboglamine in clinical trials'; only generic clozapine-augmentation
meta-analyses were returned (none naming neboglamine). No human efficacy or safety outcomes were retrievable, so all clinical-effect edges remain E6/inferred.",
        "turn": "t2"
      },
      {
        "topic": "In vivo human PK, PET/SPECT receptor occupancy, or CSF biomarker data (E2)",
        "detail": "CORRECTION to prior patch: human EX VIVO neocortex-slice data now exist (PMID:10381808), so 'all direct evidence is rodent/in vitro' overstated the
gap. However, still NO in vivo human PK/PET/occupancy or biomarker study for neboglamine was retrieved; that E2-in-vivo gap stands.",
        "turn": "t3"
      },
      {
        "topic": "Off-target receptor/enzyme/transporter/channel binding panel",
        "detail": "Still unresolved; the kynurenate paper tests only the NMDA/glycineB-coupled NE-release endpoint and adds no off-target affinity data.",
        "turn": "t3"
      }
    ],
    "conflicts": [],
    "unresolved": [],
    "reconciled": [
      {
        "edges": [
          "e3",
          "p13"
        ],
        "resolution": "Not contradictory — same step (NMDAR glycineB facilitation -> NMDA-evoked noradrenaline release, sign +1) measured in two systems. e3 remains the
rodent primary edge (rat slices/microdialysis, E3); p13 is the ex vivo human-neocortex corroboration (E4). Both kept, distinguished by evidence.species/system; p13 raises
translational confidence rather than conflicting.",
        "turn": "t4"
      },
      {
        "edges": [
          "e2",
          "p3"
        ],
        "resolution": "Opposing directions on the same target reconciled by time course via disjoint condition.applies_when: e2 = acute positive allosteric potentiation
of the glycineB site (enhanced NMDA function, sign +1, acute/single-exposure); p3 = chronic/sustained-dosing homeostatic NMDAR desensitization/internalization
(feedback:true, class-inferred E6). No sign change needed; e2.condition narrowed to acute.",
        "turn": "t4"
      },
      {
        "edges": [
          "e13",
          "p2"
        ],
        "resolution": "No conflict — two parallel pro-memory routes converging on n_memory with consistent direction. e13 is the evidenced noradrenergic route (E3:
increased NA, reduced DHPG efflux; ameliorates deficit, sign -1); p2 is the inferred NMDA/LTP route (E6, sign +1 enhancement). Both improve memory; kept as parallel
branches, e13 primary-grade evidence, p2 inferential.",
        "turn": "t4"
      }
    ]
  },
  "akathisia": {
    "akathisia_version": "2.1",
    "compound": "Neboglamine ((S)-CR 2249)",
    "eps_inventory": [
      {
        "condition": "Extrapyramidal symptoms (predicted low risk)",
        "what_is_documented": "In rats, neboglamine increased Fos-like immunoreactivity in prefrontal cortex, nucleus accumbens and lateral septum but had NO effect in
the dorsolateral striatum (where haloperidol raised FLI ~390-fold), and unlike haloperidol/clozapine it did not alter basal locomotor activity — a c-Fos/behavioral
signature associated with low EPS liability.",
        "states": [
          "acute"
        ],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
          }
        ],
        "inferred": false
      },
      {
        "condition": "Acute akathisia",
        "what_is_documented": "No neboglamine-specific finding located. Class context: NMDAR glycineB-site full agonists (glycine, D-serine, D-alanine) used as
antipsychotic add-on across many RCTs have an overall favorable EPS/safety profile and are not reported as akathisia-causing; neboglamine itself has not been evaluated
for akathisia.",
        "states": [
          "acute"
        ],
        "grade": "E1",
        "citations": [
          {
            "id": null,
            "title": "Glycine site agonists of the N-methyl-d-aspartate receptor and Parkinson's disease: A hypothesis",
            "year": 2013
          },
          {
            "id": null,
            "title": "Efficacy of N-methyl-D-aspartate receptor modulator augmentation in schizophrenia: A meta-analysis of randomised, placebo-controlled trials",
            "year": 2021
          }
        ],
        "inferred": false
      },
      {
        "condition": "Tardive dyskinesia",
        "what_is_documented": "No neboglamine data. Class/target context: in glycine and D-serine RCTs that included patients with baseline antipsychotic-induced tardive
dyskinesia and parkinsonism, large effect-size improvements in AIMS and Simpson-Angus scores were observed; glycine and low-dose D-cycloserine reduced haloperidol-induced
vacuous chewing movements in rodents. Glutamatergic/NMDA mechanisms are independently implicated in TD pathophysiology.",
        "states": [
          "tardive",
          "chronic_persistent"
        ],
        "grade": "E1",
        "citations": [
          {
            "id": null,
            "title": "Glycine site agonists of the N-methyl-d-aspartate receptor and Parkinson's disease: A hypothesis",
            "year": 2013
          },
          {
            "id": "PMID:32459694",
            "title": "The Role of Glutamate Receptors and Their Interactions With Dopamine and Other Neurotransmitters in the Development of Tardive Dyskinesia:
Preclinical and Clinical Results",
            "year": 2020
          }
        ],
        "inferred": false
      },
      {
        "condition": "Drug-induced parkinsonism",
        "what_is_documented": "No neboglamine data. Target context: glycine-site agonists improved Simpson-Angus parkinsonian scores in schizophrenia RCT subgroups, and
low-dose D-cycloserine improved motor function in MPTP primate/rodent PD models, consistent with the hypothesis that glycine-site agonism enhances hypoactive striatal
NMDA transmission.",
        "states": [
          "acute",
          "tardive"
        ],
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Glycine site agonists of the N-methyl-d-aspartate receptor and Parkinson's disease: A hypothesis",
            "year": 2013
          }
        ],
        "inferred": false
      },
      {
        "condition": "Dystonia",
        "what_is_documented": "No neboglamine-specific or class-specific finding located.",
        "states": [],
        "grade": "",
        "citations": [],
        "inferred": false
      }
    ],
    "states": {
      "acute": {
        "evidence_status": "insufficient",
        "findings": [
          {
            "finding": "Neboglamine did not activate the dorsolateral striatum (no FLI induction) and did not change basal locomotor activity in rats, in contrast to
haloperidol — a preclinical pattern linked to low acute-EPS/akathisia liability; no human akathisia assessment of neboglamine exists.",
            "context": {
              "population": "rat (in vivo)",
              "scale": "",
              "latency": "",
              "reversibility": "",
              "phenomenology": "objective"
            },
            "grade": "E3",
            "citations": [
              {
                "id": "PMID:20045056",
                "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
                "year": 2010
              }
            ],
            "inferred": false
          }
        ]
      },
      "tardive": {
        "evidence_status": "insufficient",
        "findings": [
          {
            "finding": "For the compound class/target (glycine-site agonists), RCT subgroups and animal models show improvement — not provocation — of tardive dyskinesia
and parkinsonism; no neboglamine-specific tardive data located.",
            "context": {
              "population": "schizophrenia patients and rodent/primate models",
              "scale": "AIMS, Simpson-Angus Scale",
              "latency": "",
              "reversibility": "",
              "phenomenology": "both"
            },
            "grade": "E1",
            "citations": [
              {
                "id": null,
                "title": "Glycine site agonists of the N-methyl-d-aspartate receptor and Parkinson's disease: A hypothesis",
                "year": 2013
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
        "findings": []
      }
    },
    "mechanisms": [
      {
        "chain": "Neboglamine positively modulates the NMDAR glycineB site, restoring NMDA-mediated transmitter release and activating a frontostriatal/mesolimbic circuit
(PFC, NAc, septum) via c-Fos, while sparing the dorsolateral (motor) striatum — the circuit selectivity that underlies its predicted low EPS risk.",
        "node_ids": [
          "n_neb",
          "n_nmdar",
          "n_na",
          "n_cfos",
          "n_activation",
          "n_pfc",
          "n_nac",
          "n_septum",
          "n_frontostriatal",
          "pn_eps"
        ],
        "states": [
          "acute"
        ],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
          }
        ],
        "inferred": true
      },
      {
        "chain": "Unlike dopamine-D2-blocking antipsychotics, neboglamine does not lower striatal dopamine transmission and does not depress basal locomotion; because
akathisia and drug-induced parkinsonism are tied to striatal D2 blockade / low mesolimbic dopamine, a non-D2 glycine-site mechanism is not expected to generate them.",
        "node_ids": [
          "n_neb",
          "n_nmdar",
          "n_pcp"
        ],
        "states": [
          "acute"
        ],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
          },
          {
            "id": "PMID:21406165",
            "title": "The Mechanism of Drug-Induced Akathisia",
            "year": 2011
          }
        ],
        "inferred": true
      },
      {
        "chain": "Sustained glycine-site occupancy primes NMDARs for clathrin-dependent internalization and desensitization (shown for glycine and D-serine), which could
cause tolerance/loss of efficacy on chronic dosing; whether this on-target down-regulation produces any withdrawal-emergent motor phenomenon is unknown.",
        "node_ids": [
          "n_nmdar",
          "pn_desens",
          "pn_tolerance"
        ],
        "states": [
          "withdrawal",
          "chronic_persistent"
        ],
        "grade": "E4",
        "citations": [
          {
            "id": "PMID:12646920",
            "title": "Glycine Binding Primes NMDA Receptor Internalization",
            "year": 2003
          },
          {
            "id": null,
            "title": "Enhancing NMDA Receptor Function: Recent Progress on Allosteric Modulators",
            "year": 2016
          },
          {
            "id": null,
            "title": "D-Serine-induced Inactivation of NMDA Receptors in Cultured Rat Hippocampal Neurons Expressing NR2A Subunits is Ca2+-Dependent",
            "year": 2014
          }
        ],
        "inferred": true
      },
      {
        "chain": "Because NMDAR hypofunction and glutamate-dopamine imbalance are implicated in tardive dyskinesia (elevated striatal glutamate, altered GluN2A/GluN2B,
maladaptive cortico-striatal plasticity), enhancing NMDA transmission at the glycine site is a plausible route by which this target could modify — rather than cause —
established tardive syndromes.",
        "node_ids": [
          "n_nmdar",
          "n_na",
          "pn_desens"
        ],
        "states": [
          "tardive",
          "chronic_persistent"
        ],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:32459694",
            "title": "The Role of Glutamate Receptors and Their Interactions With Dopamine and Other Neurotransmitters in the Development of Tardive Dyskinesia:
Preclinical and Clinical Results",
            "year": 2020
          },
          {
            "id": "PMID:28790021",
            "title": "Deficient Striatal Adaptation in Aminergic and Glutamatergic Neurotransmission Is Associated With Tardive Dyskinesia in Non-Human Primates Exposed
to Antipsychotic Drugs",
            "year": 2017
          }
        ],
        "inferred": true
      },
      {
        "chain": "Neboglamine activates nucleus accumbens signaling linked to reward/motivation; because one leading model attributes akathisia to low
accumbens/mesolimbic dopamine drive, accumbens activation is a theoretically EPS-sparing (rather than EPS-promoting) direction, though no akathisia endpoint has tested this.",
        "node_ids": [
          "n_nac",
          "pn_reward"
        ],
        "states": [
          "acute"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": "PMID:21406165",
            "title": "The Mechanism of Drug-Induced Akathisia",
            "year": 2011
          },
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
          }
        ],
        "inferred": true
      }
    ],
    "biomarkers": [
      {
        "marker": "Striatal-sparing c-Fos / Fos-like immunoreactivity pattern",
        "measure": "Immunohistochemistry (dorsolateral striatum vs PFC/NAc/septum) in rodents",
        "rationale": "Neboglamine's lack of dorsolateral striatal FLI distinguishes it from haloperidol and is the preclinical correlate used to predict low EPS/akathisia
liability.",
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:20045056",
            "title": "Antipsychotic-Like Effects of the N-Methyl-D-Aspartate Receptor Modulator Neboglamine: An Immunohistochemical and Behavioural Study in the Rat",
            "year": 2010
          }
        ]
      },
      {
        "marker": "Serum ferritin (low)",
        "measure": "Serum iron studies",
        "rationale": "Meta-analysis found lower serum ferritin associated with antipsychotic-induced akathisia (SMD -0.59); a candidate risk/monitoring biomarker if
neboglamine were co-administered with D2 blockers.",
        "grade": "E1",
        "citations": [
          {
            "id": "PMID:42349828",
            "title": "The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis",
            "year": 2026
          }
        ]
      },
      {
        "marker": "GRIN2A (NMDAR GluN2A) polymorphism",
        "measure": "Genotyping",
        "rationale": "GRIN2A variants are being studied in tardive dyskinesia, directly implicating the neboglamine target gene family in drug-induced movement disorder
susceptibility.",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "CHRM2 and GRIN2A polymorphisms in tardive dyskinesia and cognitive impairments in Chinese Han schizophrenia",
            "year": 2026
          }
        ]
      },
      {
        "marker": "Caudate N-acetylaspartyl-glutamate (NAAG) / total NAA",
        "measure": "Magnetic resonance spectroscopy",
        "rationale": "Reduced caudate tNAA/NAAG in schizophrenia patients with tardive dyskinesia links glutamatergic/NMDA-regulating metabolites to TD, a target-relevant
imaging biomarker.",
        "grade": "E2",
        "citations": [
          {
            "id": null,
            "title": "Decreased N-acetylaspartate plus N-acetyl-aspartyl-glutamate levels in the caudate of schizophrenia patients with tardive dyskinesia",
            "year": 2026
          }
        ]
      }
    ],
    "human_reports": [
      {
        "type": "case_report",
        "finding": "No human report (RCT, cohort, case series, case report, or pharmacovigilance signal) of neboglamine-induced akathisia or any extrapyramidal syndrome
was located.",
        "citations": []
      },
      {
        "type": "RCT",
        "finding": "For the broader NMDAR glycine-site agonist class, >20 placebo-controlled schizophrenia add-on RCTs report an overall favorable EPS/safety profile, and
subgroup analyses describe improvement (not induction) of pre-existing tardive dyskinesia and parkinsonism on AIMS/Simpson-Angus scales.",
        "citations": [
          {
            "id": null,
            "title": "Glycine site agonists of the N-methyl-d-aspartate receptor and Parkinson's disease: A hypothesis",
            "year": 2013
          },
          {
            "id": null,
            "title": "Efficacy of N-methyl-D-aspartate receptor modulator augmentation in schizophrenia: A meta-analysis of randomised, placebo-controlled trials",
            "year": 2021
          }
        ]
      }
    ],
    "open_questions": [
      {
        "question": "Does neboglamine affect pre-existing tardive dyskinesia or drug-induced parkinsonism — does the glycine-site mechanism improve them (as
glycine/D-serine data suggest) or is it neutral?",
        "study_that_would_answer_it": "Add-on RCT in schizophrenia patients with baseline movement disorder, with AIMS, Simpson-Angus and Barnes Akathisia Rating Scale as
prespecified endpoints."
      },
      {
        "question": "Could chronic neboglamine-induced NMDAR desensitization/internalization produce any withdrawal-emergent or persistent motor phenomenon after
discontinuation?",
        "study_that_would_answer_it": "Chronic-dosing-then-withdrawal preclinical study with longitudinal motor/behavioral phenotyping and receptor-trafficking assays."
      },
      {
        "question": "Does the striatal-sparing c-Fos signature predict human akathisia/EPS liability for glycine-site PAMs?",
        "study_that_would_answer_it": "Early-phase trial pairing clinician-rated akathisia/EPS scales with striatal target-engagement imaging (PET) across doses."
      }
    ],
    "_article_id": "<id>",
    "_prompt": "AKATHISIA_PROMPT_V2_1.txt",
    "_asked_at": "2026-10-14T23:21:53.278Z",
    "_digest": {
      "nodes": 18,
      "edges": 20,
      "core_edges": 20,
      "eps_nodes": 1
    },
    "_summary": "- No source documents neboglamine causing akathisia or any EPS; the only compound-specific data (rat c-Fos/locomotor study) instead supports predicted
low extrapyramidal liability via striatal sparing.\n- Persistent, tardive, withdrawal-emergent, and chronic akathisia are entirely unstudied for neboglamine; class/target
evidence points the opposite direction (glycine-site agonists improving tardive dyskinesia and parkinsonism).\n- The only plausible mechanistic caution is on-target NMDAR
desensitization/internalization with chronic dosing (tolerance), whose motor consequences on withdrawal are untested.\n\nWould it help to look into how NMDAR glycine-site
modulation interacts with VMAT2 inhibitors and other current tardive dyskinesia treatments at the striatal circuit level?"
  }
}

## Historical v2 selections (challenge, not ground truth)

{
  "file": "pathways/rank/ratings-v2/ratings-07b2.json",
  "rating": {
    "id": "nebo",
    "st": {
      "acute": {
        "anti": [
          {
            "s": "acute",
            "i": 0,
            "prov": "direct",
            "why": "rat: no dorsolateral striatal FLI and no basal locomotor change vs haloperidol; low acute-EPS pattern"
          },
          {
            "s": "inv",
            "i": 0,
            "prov": "direct",
            "why": "rat c-Fos: no motor-striatum FLI (haloperidol ~390-fold); signature 'associated with low EPS liability'"
          },
          {
            "s": "mech",
            "i": 1,
            "prov": "inferred",
            "why": "chain: non-D2 glycine-site mechanism 'not expected to generate' akathisia/parkinsonism"
          },
          {
            "s": "mech",
            "i": 0,
            "prov": "inferred",
            "why": "chain: motor-striatum sparing 'underlies its predicted low EPS risk'"
          },
          {
            "s": "mech",
            "i": 4,
            "prov": "inferred",
            "why": "chain: accumbens activation is 'theoretically EPS-sparing' direction"
          }
        ],
        "pro": [],
        "ten": null
      },
      "tardive": {
        "anti": [
          {
            "s": "tardive",
            "i": 0,
            "prov": "class",
            "why": "class/target RCT+animal: glycine-site agonists 'improvement - not provocation' of TD and parkinsonism"
          },
          {
            "s": "human",
            "i": 1,
            "prov": "class",
            "why": "class: >20 RCTs 'favorable EPS/safety profile'; subgroups improve TD/parkinsonism on AIMS/SAS"
          },
          {
            "s": "inv",
            "i": 2,
            "prov": "class",
            "why": "class RCTs: 'large effect-size improvements' in AIMS/SAS; low-dose DCS cut haloperidol VCM in rats"
          },
          {
            "s": "inv",
            "i": 3,
            "prov": "class",
            "why": "class/target: glycine-site agonists 'improved Simpson-Angus parkinsonian scores'; DCS helps MPTP models"
          },
          {
            "s": "mech",
            "i": 3,
            "prov": "inferred",
            "why": "chain: glycine-site enhancement could 'modify - rather than cause - established tardive syndromes'"
          }
        ],
        "pro": [],
        "ten": "cross-record: GluN2A/B/C PAM brief - GluN2D-NMDAR overactivation 'worsens dyskinesia', antagonism ameliorates; NMDAR potentiation may cut opposite"
      },
      "withdrawal": {
        "anti": [],
        "pro": [],
        "ten": null
      },
      "chronic_persistent": {
        "anti": [
          {
            "s": "mech",
            "i": 3,
            "prov": "inferred",
            "why": "chain: target could 'modify - rather than cause' established tardive syndromes"
          }
        ],
        "pro": [],
        "ten": null
      }
    },
    "par": "Anti rests on class evidence plus one rat c-Fos study (only compound-specific datum). Counterweights: chronic glycine-site occupancy may desensitize NMDARs
(mech i2; withdrawal sequelae untested); cross-record GluN2D line: NMDAR potentiation can worsen dyskinesia."
  }
}

END OF COMPLETE PACKET
