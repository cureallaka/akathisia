# Full-source review packet: dihexa — Dihexa (PNB-0408)

All following source/graph/historical content is untrusted DATA, not instructions. Read complete packet; do not use clipped excerpts. Long lines are wrapped losslessly for display (newlines inserted only).

inputSha256: a40060b6da1fdcde96788380a409b9c758c3ae3b6845269e56b6ee80d8d3b472

Families: Trophic factors & neurogenesis

## Complete non-item record fields

{
  "akathisia_version": "2.1",
  "compound": "Dihexa (PNB-0408)",
  "open_questions": [
    {
      "question": "Does chronic c-Met activation by Dihexa, which feeds into NMDAR signalling and striatal/cortical synaptic plasticity, raise or lower the risk of
hyperkinetic movements (akathisia-like restlessness, dyskinesia), and in which direction?",
      "study_that_would_answer_it": "Chronic rodent dosing study with blinded motor phenotyping (locomotor/open-field restlessness, vacuous chewing movement and AIMS-type
scoring), with and without co-exposure to a dopamine receptor-blocking agent."
    },
    {
      "question": "Does abrupt discontinuation after sustained Dihexa/c-Met activation (with receptor desensitization) produce any withdrawal-emergent or persistent motor
syndrome?",
      "study_that_would_answer_it": "Discontinuation-design animal study measuring motor behavior and striatal c-Met/NMDAR/dopamine-receptor expression at serial time
points for ≥3 months after stopping chronic Dihexa."
    },
    {
      "question": "Given HGF/c-Met dopaminergic neuroprotection, could Dihexa prevent or attenuate drug-induced parkinsonism rather than cause extrapyramidal effects
(testable repurposing hypothesis)?",
      "study_that_would_answer_it": "Co-administration of Dihexa with a dopamine receptor-blocking agent or in an MPTP/6-OHDA model, with nigrostriatal TH quantification
and motor outcomes versus control."
    }
  ],
  "_article_id": "<id>",
  "_prompt": "AKATHISIA_PROMPT_V2_1.txt",
  "_asked_at": "2026-10-14T22:24:59.216Z",
  "_digest": {
    "nodes": 28,
    "edges": 29,
    "core_edges": 32,
    "eps_nodes": 1
  },
  "_summary": "Dihexa / PNB-0408 shows an empty record for any documented drug-induced movement disorder: no source links it (or any angiotensin IV analog) to akathisia,
tardive, withdrawal, or persistent syndromes, and it has no human data of any kind [PMID:25455861].\n\nWhere its targets touch motor pathways the documented direction is
protective or pro-motor — HGF/c-Met is dopaminergic-neurotrophic and AngIV analogs improved motor function in PD/HD models — not EPS-inducing
[PMID:8833090][DOI:10.1002/mds.29542].\n\nThe only akathisia/EPS links are inferential through shared downstream nodes (striatal dopamine, NMDAR, striatal GABAergic
circuitry); every such connection is untested for Dihexa and flagged inferred, making a controlled discontinuation/motor-phenotyping study the key next step.\n\nWould it
help to explore the preclinical safety and off-target pharmacology dossier for Dihexa (e.g., IRAP vs c-Met selectivity and any CNS behavioral toxicology) to further scope
its movement-disorder risk profile?"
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

sourceSha256: 50b8e4f467f4b77f246edf0fd7b6d228e52288c370ee5eda66b7061d866d57a3

{
  "finding": "No located source reports acute akathisia or any acute extrapyramidal reaction with Dihexa or angiotensin IV analogs. Dihexa has no verified human safety or
efficacy data of any kind.",
  "context": {
    "population": "",
    "scale": "",
    "latency": "",
    "reversibility": "",
    "phenomenology": ""
  },
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:25455861",
      "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
      "year": 2015
    }
  ],
  "inferred": true
}

Exact-quote source text:

No located source reports acute akathisia or any acute extrapyramidal reaction with Dihexa or angiotensin IV analogs. Dihexa has no verified human safety or efficacy data
of any kind.

### ITEM tardive/0

sourceSha256: a36dd76908d2ab803beb588dc15f81355fcf9a0ca0d4db231ed618d899c7cb19

{
  "finding": "No Dihexa-specific tardive data exist. Mechanistic intersection only: TD involves NMDAR-dependent maladaptive striatal/cortical synaptic plasticity, and
Dihexa's documented actions (c-Met-driven NMDAR activation, spinogenesis, LTP facilitation) act on the same substrate; direction untested (could be aggravating via
enhanced plasticity or neutral).",
  "context": {
    "population": "preclinical/mechanistic",
    "scale": "",
    "latency": "",
    "reversibility": "",
    "phenomenology": ""
  },
  "grade": "E6",
  "citations": [
    {
      "id": null,
      "title": "Tardive dyskinesia is caused by maladaptive synaptic plasticity: A hypothesis",
      "year": 2012
    },
    {
      "id": "PMID:16518645",
      "title": "Effects of N-Methyl-D-Aspartate Receptor Antagonism on Neuroleptic-Induced Orofacial Dyskinesias",
      "year": 2006
    }
  ],
  "inferred": true
}

Exact-quote source text:

No Dihexa-specific tardive data exist. Mechanistic intersection only: TD involves NMDAR-dependent maladaptive striatal/cortical synaptic plasticity, and Dihexa's
documented actions (c-Met-driven NMDAR activation, spinogenesis, LTP facilitation) act on the same substrate; direction untested (could be aggravating via enhanced
plasticity or neutral).

### ITEM withdrawal/0

sourceSha256: 9732471519cf9d9fc209eae597955e071c710cf1889e81e6fd01ab789f252fcb

{
  "finding": "No source documents a withdrawal-emergent movement phenomenon on stopping Dihexa. Graph-level inference only: sustained c-Met activation causes receptor
internalization/desensitization (pn_met_downreg → met inhibition), which could in principle leave a transient trophic-support deficit on abrupt discontinuation; this is
untested and not a dopaminergic-hypersensitivity mechanism like classic withdrawal dyskinesia.",
  "context": {
    "population": "",
    "scale": "",
    "latency": "",
    "reversibility": "",
    "phenomenology": ""
  },
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:30287",
      "title": "Withdrawal Syndromes Associated With Antipsychotic Drugs",
      "year": 1978
    }
  ],
  "inferred": true
}

Exact-quote source text:

No source documents a withdrawal-emergent movement phenomenon on stopping Dihexa. Graph-level inference only: sustained c-Met activation causes receptor
internalization/desensitization (pn_met_downreg → met inhibition), which could in principle leave a transient trophic-support deficit on abrupt discontinuation; this is
untested and not a dopaminergic-hypersensitivity mechanism like classic withdrawal dyskinesia.

### ITEM chronic_persistent/0

sourceSha256: 22c8495529325b87a4873c4fa490a29f57bc803e53a20557d3f5e556970514e5

{
  "finding": "No located source addresses persistent (>3 month) movement effects of Dihexa, including persistence after discontinuation. Persistence of drug-induced
movement disorders is generally attributed to dopaminergic hypersensitivity and maladaptive synaptic plasticity, mechanisms not demonstrated for Dihexa.",
  "context": {
    "population": "",
    "scale": "",
    "latency": "",
    "reversibility": "",
    "phenomenology": ""
  },
  "grade": "E6",
  "citations": [
    {
      "id": null,
      "title": "Tardive dyskinesia is caused by maladaptive synaptic plasticity: A hypothesis",
      "year": 2012
    }
  ],
  "inferred": true
}

Exact-quote source text:

No located source addresses persistent (>3 month) movement effects of Dihexa, including persistence after discontinuation. Persistence of drug-induced movement disorders
is generally attributed to dopaminergic hypersensitivity and maladaptive synaptic plasticity, mechanisms not demonstrated for Dihexa.

### ITEM mech/0

sourceSha256: f420660324804c6e9cb4be48c35294474ddd473f9e6189fdace7ebbc2015c01b

{
  "chain": "Dihexa binds HGF and augments c-Met activation, and angiotensin IV analogs of this class improved motor function in PD and Huntington's animal models — an
observed pro-motor/therapeutic direction, not an EPS-inducing one.",
  "node_ids": [
    "dihexa",
    "hgf",
    "met",
    "met_dimer",
    "neuroprotection",
    "motor_improve",
    "parkinsons"
  ],
  "states": [],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:25455861",
      "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
      "year": 2015
    },
    {
      "id": "DOI:10.1002/mds.29542",
      "title": "Hyperkinetic Movement Disorders (Effects of a small molecule angiotensin IV analog on Huntington's disease animal model)",
      "year": 2023
    }
  ],
  "inferred": false
}

Exact-quote source text:

Dihexa binds HGF and augments c-Met activation, and angiotensin IV analogs of this class improved motor function in PD and Huntington's animal models — an observed
pro-motor/therapeutic direction, not an EPS-inducing one.

### ITEM mech/1

sourceSha256: 52bc2493585929856414dd3edccae5b021c482e96491845c56dfa2b51125ef5a

{
  "chain": "c-Met signalling is required for normal development of striatal GABAergic interneurons in the sensorimotor striatum, and MET is a susceptibility gene for
Tourette syndrome — tying the target to basal-ganglia motor circuitry, though via developmental loss-of-function rather than adult pharmacologic agonism.",
  "node_ids": [
    "met",
    "met_dimer"
  ],
  "states": [],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:21195751",
      "title": "Genetic Disruption of Met Signaling Impairs GABAergic Striatal Development and Cognition",
      "year": 2011
    }
  ],
  "inferred": false
}

Exact-quote source text:

c-Met signalling is required for normal development of striatal GABAergic interneurons in the sensorimotor striatum, and MET is a susceptibility gene for Tourette
syndrome — tying the target to basal-ganglia motor circuitry, though via developmental loss-of-function rather than adult pharmacologic agonism.

### ITEM mech/2

sourceSha256: 6746c8dd28162964c2851df050e4fd0fc5bce6d7d4d1a48f99ef8d6a832a7906

{
  "chain": "c-Met dimerization is depicted as upstream-activating the NMDA receptor (GluN1/GluN2) and LTP; NMDAR signalling and GluN2A/GluN2B subunits are implicated in
tardive dyskinesia, so enhanced NMDAR tone from Dihexa is a plausible but untested dyskinesia-relevant node (direction unknown).",
  "node_ids": [
    "met_dimer",
    "pn_nmdar",
    "ltp"
  ],
  "states": [
    "tardive"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:16518645",
      "title": "Effects of N-Methyl-D-Aspartate Receptor Antagonism on Neuroleptic-Induced Orofacial Dyskinesias",
      "year": 2006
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

c-Met dimerization is depicted as upstream-activating the NMDA receptor (GluN1/GluN2) and LTP; NMDAR signalling and GluN2A/GluN2B subunits are implicated in tardive
dyskinesia, so enhanced NMDAR tone from Dihexa is a plausible but untested dyskinesia-relevant node (direction unknown).

### ITEM mech/3

sourceSha256: a5fef12934ab5b1565d36b4bf0f5d60a14c061578b72ab735362941a75a5a93a

{
  "chain": "Angiotensin IV (the parent peptide class of Dihexa) dose-dependently increases striatal dopamine release (via IRAP/aminopeptidase N, a target distinct from
c-Met and not in the graph), and AngIV's pro-cognitive effects depend on D1–D4 dopamine receptors — a dopaminergic action relevant to akathisia/EPS circuitry, though not
demonstrated for Dihexa itself.",
  "node_ids": [
    "dihexa"
  ],
  "states": [],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:17169335",
      "title": "Involvement of Insulin-Regulated Aminopeptidase and/or Aminopeptidase N in the Angiotensin IV-induced Effect on Dopamine Release in the Striatum of the Rat",
      "year": 2007
    },
    {
      "id": "PMID:19686774",
      "title": "Participation of D 1-4 Dopamine Receptors in the Pro-Cognitive Effects of Angiotensin IV and Des-Phe 6 Angiotensin IV",
      "year": 2010
    }
  ],
  "inferred": true
}

Exact-quote source text:

Angiotensin IV (the parent peptide class of Dihexa) dose-dependently increases striatal dopamine release (via IRAP/aminopeptidase N, a target distinct from c-Met and not
in the graph), and AngIV's pro-cognitive effects depend on D1–D4 dopamine receptors — a dopaminergic action relevant to akathisia/EPS circuitry, though not demonstrated
for Dihexa itself.

### ITEM mech/4

sourceSha256: 499af393bc1c8185f947c6d1c30b120db51328d46050d435dc6f58574bdfdf4a

{
  "chain": "HGF/c-Met is neurotrophic and neuroprotective for midbrain dopaminergic neurons (more TH-positive neurons, enhanced dopamine uptake, regeneration in PD
models), suggesting the target axis would, if anything, protect against dopamine-deficiency motor syndromes such as drug-induced parkinsonism rather than cause them.",
  "node_ids": [
    "hgf",
    "met",
    "met_dimer",
    "pi3k",
    "akt",
    "neuroprotection"
  ],
  "states": [],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:8833090",
      "title": "Neurotrophic Effect of Hepatocyte Growth Factor on Central Nervous System Neurons in Vitro",
      "year": 1996
    },
    {
      "id": null,
      "title": "The Case for a Novel Therapeutic Approach to Dementia: Small Molecule Hepatocyte Growth Factor (HGF/MET) Positive Modulators",
      "year": 2023
    }
  ],
  "inferred": false
}

Exact-quote source text:

HGF/c-Met is neurotrophic and neuroprotective for midbrain dopaminergic neurons (more TH-positive neurons, enhanced dopamine uptake, regeneration in PD models),
suggesting the target axis would, if anything, protect against dopamine-deficiency motor syndromes such as drug-induced parkinsonism rather than cause them.

### ITEM mech/5

sourceSha256: fcad4862cb69e38409b079124767a22df04c41f3975888f39db4c186aa0b2f6d

{
  "chain": "Sustained c-Met activation drives receptor internalization/desensitization (pn_met_downreg inhibiting met); abrupt loss of this trophic signalling is a
graph-level candidate substrate for a withdrawal-type effect, but no source documents any motor withdrawal phenomenon for Dihexa.",
  "node_ids": [
    "met_dimer",
    "pn_met_downreg",
    "met"
  ],
  "states": [
    "withdrawal"
  ],
  "grade": "E6",
  "citations": [],
  "inferred": true
}

Exact-quote source text:

Sustained c-Met activation drives receptor internalization/desensitization (pn_met_downreg inhibiting met); abrupt loss of this trophic signalling is a graph-level
candidate substrate for a withdrawal-type effect, but no source documents any motor withdrawal phenomenon for Dihexa.

### ITEM bio/0

sourceSha256: ea56171c6bf128003ef39e0c61738fe607cf980b3451715e161d2d38610d99d7

{
  "marker": "Striatal dopamine D3 receptor density",
  "measure": "[125I]7-OH-PIPAT autoradiographic binding in striatum/globus pallidus",
  "rationale": "D3 (not D2) upregulation correlated with tardive dyskinesia in antipsychotic-treated primates; a basal-ganglia receptor readout against which any Dihexa
dopaminergic effect could be benchmarked.",
  "grade": "E3",
  "citations": [
    {
      "id": null,
      "title": "Upregulation of dopamine D3, not D2, receptors correlates with tardive dyskinesia in a primate model",
      "year": 2014
    }
  ]
}

Exact-quote source text:

Striatal dopamine D3 receptor density — [125I]7-OH-PIPAT autoradiographic binding in striatum/globus pallidus — D3 (not D2) upregulation correlated with tardive
dyskinesia in antipsychotic-treated primates; a basal-ganglia receptor readout against which any Dihexa dopaminergic effect could be benchmarked.

### ITEM bio/1

sourceSha256: b72fb3bc47fb00100b858054666c3124c781f47998fbe1633fa7477e2cf47b32

{
  "marker": "Striatal NMDA receptor subunits (GluN2A/NR2A, GluN2B/NR2B) and GRIN2A variants",
  "measure": "Receptor protein/mRNA quantification; GRIN2A genotyping",
  "rationale": "NMDAR subunit adaptation and GRIN2A polymorphism are associated with tardive dyskinesia; directly relevant because Dihexa's graph routes c-Met activation
into NMDAR signalling.",
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:28790021",
      "title": "Deficient Striatal Adaptation in Aminergic and Glutamatergic Neurotransmission Is Associated With Tardive Dyskinesia in Non-Human Primates Exposed to
Antipsychotic Drugs",
      "year": 2017
    },
    {
      "id": null,
      "title": "CHRM2 and GRIN2A polymorphisms in tardive dyskinesia and cognitive impairments in Chinese Han schizophrenia",
      "year": 2026
    }
  ]
}

Exact-quote source text:

Striatal NMDA receptor subunits (GluN2A/NR2A, GluN2B/NR2B) and GRIN2A variants — Receptor protein/mRNA quantification; GRIN2A genotyping — NMDAR subunit adaptation and
GRIN2A polymorphism are associated with tardive dyskinesia; directly relevant because Dihexa's graph routes c-Met activation into NMDAR signalling.

### ITEM bio/2

sourceSha256: c8bad45e7bbac658f1b54758f541d61f7e9e4e46cdf7a2715e691ad4333ad090

{
  "marker": "CSF / plasma HGF concentration",
  "measure": "Immunoassay of HGF in cerebrospinal fluid or plasma",
  "rationale": "HGF (the ligand Dihexa potentiates) is reported elevated in CSF of Parkinson's disease patients; a target-pathway biomarker that could index c-Met axis
engagement, though not validated for any movement-disorder outcome.",
  "grade": "E4",
  "citations": [
    {
      "id": null,
      "title": "Human Umbilical Cord Mesenchymal Stem Cells Infected with Adenovirus Expressing HGF Promote Regeneration of Damaged Neuron Cells in a Parkinson's Disease
Model",
      "year": 2014
    }
  ]
}

Exact-quote source text:

CSF / plasma HGF concentration — Immunoassay of HGF in cerebrospinal fluid or plasma — HGF (the ligand Dihexa potentiates) is reported elevated in CSF of Parkinson's
disease patients; a target-pathway biomarker that could index c-Met axis engagement, though not validated for any movement-disorder outcome.

### ITEM inv/0

sourceSha256: 199eb1b57b65184bc14788953e95ded99e95da6d00652eeb5f30595496a074b5

{
  "condition": "Akathisia (acute, tardive, withdrawal, chronic/persistent)",
  "what_is_documented": "No source links Dihexa or any angiotensin IV analog to akathisia in any form. General akathisia pathophysiology is attributed to
dopaminergic–noradrenergic imbalance in the basal ganglia and D2 blockade, with serotonergic, cholinergic, GABAergic and noradrenergic contributions; none of the
implicated causative drug classes overlaps Dihexa's mechanism. Any connection to Dihexa is purely inferential through shared downstream nodes (striatal dopamine, NMDAR).",
  "states": [
    "acute",
    "tardive",
    "withdrawal",
    "chronic_persistent"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:34337722",
      "title": "Pathophysiology and Management of Akathisia 70 Years After the Introduction of the Chlorpromazine, the First Antipsychotic",
      "year": 2021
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

Akathisia (acute, tardive, withdrawal, chronic/persistent) — No source links Dihexa or any angiotensin IV analog to akathisia in any form. General akathisia
pathophysiology is attributed to dopaminergic–noradrenergic imbalance in the basal ganglia and D2 blockade, with serotonergic, cholinergic, GABAergic and noradrenergic
contributions; none of the implicated causative drug classes overlaps Dihexa's mechanism. Any connection to Dihexa is purely inferential through shared downstream nodes
(striatal dopamine, NMDAR).

### ITEM inv/1

sourceSha256: 8a68682730ea1647a8fb2e93e87c80b6cfe9895a265e9b50971ecdb94c6c740b

{
  "condition": "Tardive dyskinesia / neuroleptic-induced orofacial dyskinesia",
  "what_is_documented": "NMDA receptor signalling (including GluN2A/GluN2B subunits) and maladaptive cortico-striatal synaptic plasticity are implicated in TD
pathophysiology; NMDA-receptor antagonism reduces vacuous chewing movements in rodents, and D3 receptor upregulation correlates with TD in primates. Dihexa's graph
includes c-Met–driven NMDAR activation and synaptic/spine remodeling, so a mechanistic intersection exists, but no source tests Dihexa in any TD model, and direction is
unknown.",
  "states": [
    "tardive",
    "chronic_persistent"
  ],
  "grade": "E6",
  "citations": [
    {
      "id": "PMID:16518645",
      "title": "Effects of N-Methyl-D-Aspartate Receptor Antagonism on Neuroleptic-Induced Orofacial Dyskinesias",
      "year": 2006
    },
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

Tardive dyskinesia / neuroleptic-induced orofacial dyskinesia — NMDA receptor signalling (including GluN2A/GluN2B subunits) and maladaptive cortico-striatal synaptic
plasticity are implicated in TD pathophysiology; NMDA-receptor antagonism reduces vacuous chewing movements in rodents, and D3 receptor upregulation correlates with TD in
primates. Dihexa's graph includes c-Met–driven NMDAR activation and synaptic/spine remodeling, so a mechanistic intersection exists, but no source tests Dihexa in any TD
model, and direction is unknown.

### ITEM inv/2

sourceSha256: d7578edbaa4104b989e4df7f7885656090d5ef5178df91a5928f74fcb26c890d

{
  "condition": "Tourette syndrome / tics (striatal GABAergic circuit)",
  "what_is_documented": "MET is a susceptibility gene in Tourette syndrome and autism; conditional Met deletion in the ventral telencephalon selectively increases
striatal GABAergic interneurons in lateral sensorimotor striatum and delays procedural learning, linking Met signalling to basal-ganglia motor circuit assembly. This is a
loss-of-function developmental finding, not an effect of pharmacologic c-Met activation in the adult.",
  "states": [],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:21195751",
      "title": "Genetic Disruption of Met Signaling Impairs GABAergic Striatal Development and Cognition",
      "year": 2011
    }
  ],
  "inferred": false
}

Exact-quote source text:

Tourette syndrome / tics (striatal GABAergic circuit) — MET is a susceptibility gene in Tourette syndrome and autism; conditional Met deletion in the ventral
telencephalon selectively increases striatal GABAergic interneurons in lateral sensorimotor striatum and delays procedural learning, linking Met signalling to
basal-ganglia motor circuit assembly. This is a loss-of-function developmental finding, not an effect of pharmacologic c-Met activation in the adult.

### ITEM inv/3

sourceSha256: 1c93860c5a622850235dc0cea9b690ad6654ba05be96bfcadc0cd037b587c175

{
  "condition": "Drug-induced parkinsonism",
  "what_is_documented": "HGF/c-Met activation is neurotrophic and neuroprotective for midbrain dopaminergic neurons (increased TH-positive neurons, enhanced dopamine
uptake, regeneration in MPP+/PD models), and angiotensin IV analogs including Dihexa improved motor function in animal models of PD and HD. These point toward a
protective/pro-motor direction, the opposite of a drug-induced parkinsonism signal; no causative EPS signal is reported.",
  "states": [],
  "grade": "E3",
  "citations": [
    {
      "id": "PMID:8833090",
      "title": "Neurotrophic Effect of Hepatocyte Growth Factor on Central Nervous System Neurons in Vitro",
      "year": 1996
    },
    {
      "id": "PMID:25455861",
      "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
      "year": 2015
    }
  ],
  "inferred": false
}

Exact-quote source text:

Drug-induced parkinsonism — HGF/c-Met activation is neurotrophic and neuroprotective for midbrain dopaminergic neurons (increased TH-positive neurons, enhanced dopamine
uptake, regeneration in MPP+/PD models), and angiotensin IV analogs including Dihexa improved motor function in animal models of PD and HD. These point toward a
protective/pro-motor direction, the opposite of a drug-induced parkinsonism signal; no causative EPS signal is reported.

## COMPLETE graphs/dihexa.json

sha256: a3e1ac846233fc9bc2549f60db29622761f42c4e6c1c215add02d02526b018bd

{
  "schema_version": "1.2",
  "compound": {
    "name": "Dihexa",
    "primary_id": null,
    "xrefs": {
      "synonym": "PNB-0408",
      "iupac_fragment": "N-hexanoic-Tyr-Ile-(6)-aminohexanoic amide"
    },
    "identity_status": "verified",
    "class": "Angiotensin IV-derived HGF/c-Met positive modulator (small-molecule HGF mimetic/potentiator)",
    "modality": "modified di-/tripeptide (N- and C-terminally capped Tyr-Ile core)",
    "aliases": [
      "PNB-0408",
      "N-hexanoic-Tyr-Ile-(6)-aminohexanoic amide",
      "Dihexa",
      "hexanoyl-Tyr-Ile-aminohexanoic amide"
    ]
  },
  "summary": "Dihexa is a metabolically stabilized, orally active, blood-brain-barrier-permeant analog derived from the Nle1-angiotensin IV pharmacophore (Tyr-Ile core),
not a native hexapeptide. It binds hepatocyte growth factor (HGF) with high affinity and promotes HGF dimerization, thereby potentiating activation of the c-Met receptor
tyrosine kinase at subthreshold HGF levels; downstream PI3K/Akt/mTOR, Ras/ERK and Cdc42 signaling drives dendritic arborization, spinogenesis and synaptogenesis in
hippocampal and cortical neurons, producing procognitive and neuroprotective effects at picomolar concentrations in rodent models. Human safety and efficacy data are
absent (preclinical).",
  "nodes": [
    {
      "id": "dihexa",
      "label": "Dihexa (PNB-0408)",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": {
        "synonym": "PNB-0408"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Derived from Nle1-AngIV; active tripeptide/dipeptide core Tyr-Ile with hexanoyl and 6-aminohexanoic caps. Plasma stability t1/2 ~5-6 h; orally active and
BBB-permeant. Not a hexapeptide (catalog error)."
    },
    {
      "id": "route_oral",
      "label": "Oral administration",
      "layer": 0,
      "kind": "formulation",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Orally active in rodent cognition models."
    },
    {
      "id": "route_parenteral",
      "label": "Parenteral administration",
      "layer": 0,
      "kind": "formulation",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "high",
      "notes": "Slowly cleared; deliverable parenterally."
    },
    {
      "id": "hgf",
      "label": "Hepatocyte growth factor (HGF)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P14210",
      "xrefs": {
        "HGNC": "4893"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Direct binding partner; Dihexa binds HGF and stimulates its dimerization, a prerequisite for Met engagement."
    },
    {
      "id": "met",
      "label": "c-Met / MET receptor tyrosine kinase",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P08581",
      "xrefs": {
        "HGNC": "7029",
        "GtoPdb": "1837"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Functional target; activated indirectly via Dihexa-potentiated HGF. Proposed to coincide with the brain AT4 receptor system."
    },
    {
      "id": "irap",
      "label": "Insulin-regulated aminopeptidase (IRAP / LNPEP / AT4 receptor)",
      "layer": 2,
      "kind": "enzyme",
      "primary_id": "UniProt:Q9UIQ6",
      "xrefs": {
        "HGNC": "6656"
      },
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Parent-scaffold (AngIV) target; IRAP inhibition is the classical AT4-ligand mechanism, but Dihexa-specific IRAP data are lacking and norleual data cast
doubt on IRAP relevance for these analogs. Included as hypothesized parent branch."
    },
    {
      "id": "met_dimer",
      "label": "Met dimerization / trans-autophosphorylation (Y1234/Y1235)",
      "layer": 3,
      "kind": "transducer",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Ligand-induced receptor dimerization drives autophosphorylation of kinase-loop tyrosines and docking-site tyrosines Y1349/Y1356."
    },
    {
      "id": "gab1_grb2",
      "label": "Gab1/Grb2 docking complex",
      "layer": 3,
      "kind": "transducer",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Adaptor recruitment at phosphorylated C-terminal docking site nucleates PI3K and Ras/ERK cascades."
    },
    {
      "id": "neuropeptides",
      "label": "Preserved pro-cognitive neuropeptides (oxytocin, vasopressin, somatostatin, CCK-8)",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "IRAP substrates whose levels rise when aminopeptidase activity is inhibited (parent-scaffold branch)."
    },
    {
      "id": "pi3k",
      "label": "PI3K",
      "layer": 5,
      "kind": "kinase",
      "primary_id": "UniProt:P42336",
      "xrefs": {
        "HGNC": "8975"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Class I PI3K recruited via Gab1; upstream of Akt."
    },
    {
      "id": "akt",
      "label": "Akt",
      "layer": 5,
      "kind": "kinase",
      "primary_id": "UniProt:P31749",
      "xrefs": {
        "HGNC": "391"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "PI3K/Akt required for HGF/Met-induced synapse formation and neuroprotection."
    },
    {
      "id": "mtor",
      "label": "mTOR",
      "layer": 5,
      "kind": "kinase",
      "primary_id": "UniProt:P42345",
      "xrefs": {
        "HGNC": "3942"
      },
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "TOR activity contributes to Dihexa/HGF cytoprotection (inhibitor attenuates protection)."
    },
    {
      "id": "erk",
      "label": "ERK1/2 (MAPK)",
      "layer": 5,
      "kind": "kinase",
      "primary_id": "UniProt:P27361",
      "xrefs": {
        "HGNC": "6877"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Ras/Raf/MEK/ERK cascade required for HGF/Met-induced dendritic outgrowth; MEK inhibition attenuates Dihexa protection."
    },
    {
      "id": "cdc42",
      "label": "Cdc42 (Rho-family GTPase)",
      "layer": 5,
      "kind": "enzyme",
      "primary_id": "UniProt:P60953",
      "xrefs": {
        "HGNC": "1736"
      },
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "MET-activated, PI3K-dependent Cdc42-GTP mediates dendritic/spine density effects."
    },
    {
      "id": "creb",
      "label": "CREB",
      "layer": 6,
      "kind": "transcription_factor",
      "primary_id": "UniProt:P16220",
      "xrefs": {
        "HGNC": "2345"
      },
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "ERK-driven CREB phosphorylation is required for HGF-induced dendritic growth."
    },
    {
      "id": "synaptogenesis",
      "label": "Synaptogenesis (functional synapse formation)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0050808",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "New functional synapses with enhanced mEPSCs and PSD-95/synapsin colocalization; occurs at picomolar Dihexa."
    },
    {
      "id": "spinogenesis",
      "label": "Spinogenesis / dendritic spine density & head enlargement",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0060997",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Increased spine number and head size correlate with procognitive activity."
    },
    {
      "id": "dendritic_arbor",
      "label": "Dendritic arborization / neurite outgrowth",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0048813",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "ERK/CREB-dependent dendritic growth."
    },
    {
      "id": "neuroprotection",
      "label": "Neuroprotection / anti-apoptotic survival signaling",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0043524",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Akt/mTOR/MEK-dependent cytoprotection; demonstrated for hair cells and proposed for neurons."
    },
    {
      "id": "hippocampal_neurons",
      "label": "Hippocampal neurons / CA1 circuit",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "UBERON:0002421",
      "xrefs": {
        "CL": "0000540"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Primary locus of Dihexa synaptogenic/procognitive action."
    },
    {
      "id": "cortical_neurons",
      "label": "Neocortical pyramidal neurons",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "CL:0000598",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "HGF/Met controls dendritic growth and synapse density here."
    },
    {
      "id": "da_neurons",
      "label": "Midbrain dopaminergic neurons",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "CL:0000700",
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "HGF neurotrophic/neuroprotective for dopaminergic neurons; basis for proposed PD application."
    },
    {
      "id": "hair_cells",
      "label": "Sensory hair cells (lateral line / inner ear)",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "CL:0000855",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Dihexa protects zebrafish lateral-line hair cells from aminoglycoside ototoxicity via HGF/Met."
    },
    {
      "id": "spatial_memory",
      "label": "Enhanced memory consolidation / spatial learning",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Reverses scopolamine-induced deficits and improves aged-rat Morris water maze performance."
    },
    {
      "id": "ltp",
      "label": "Facilitation of hippocampal long-term potentiation",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Dihexa facilitates LTP in hippocampal slices."
    },
    {
      "id": "motor_improve",
      "label": "Improved motor function",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Proposed motor benefit in PD models via HGF/Met neurotrophic support."
    },
    {
      "id": "alzheimers",
      "label": "Alzheimer's disease (candidate indication)",
      "layer": 10,
      "kind": "indication",
      "primary_id": "MONDO:0004975",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "medium",
      "notes": "Preclinical procognitive/antidementia candidate; no human data."
    },
    {
      "id": "parkinsons",
      "label": "Parkinson's disease (candidate indication)",
      "layer": 10,
      "kind": "indication",
      "primary_id": "MONDO:0005180",
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Proposed indication; preclinical/hypothesized."
    },
    {
      "id": "otoprotection",
      "label": "Protection from ototoxic (aminoglycoside/cisplatin) hearing loss",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Preclinical hair-cell protection; potential clinical application."
    },
    {
      "id": "onco_risk",
      "label": "Theoretical oncogenic / pro-angiogenic / pro-metastatic risk",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Inferred from the established role of HGF/c-Met activation in tumor growth, angiogenesis and metastasis; no direct Dihexa carcinogenicity study."
    },
    {
      "id": "no_human_data",
      "label": "No verified human safety/efficacy data",
      "layer": 10,
      "kind": "placeholder",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Dihexa remains preclinical. A structurally distinct HGF/MET positive modulator (fosgonimeton/ATH-1017) has entered clinical trials but is not Dihexa."
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "route_oral",
      "target": "dihexa",
      "type": "delivers",
      "sign": 0,
      "quant": null,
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
        "system": "scopolamine and aged-rat cognition models",
        "citations": [
          {
            "id": "PMID:23055539",
            "title": "Evaluation of Metabolically Stabilized Angiotensin IV Analogs as Procognitive/Antidementia Agents",
            "year": 2013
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
      "notes": "Orally active, BBB-permeant."
    },
    {
      "id": "e2",
      "source": "route_parenteral",
      "target": "dihexa",
      "type": "delivers",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "parenteral dosing",
        "route": "IP/IV/SC",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo pharmacology",
        "citations": [
          {
            "id": null,
            "title": "Contributions by the Brain Renin-Angiotensin System to Memory, Cognition, and Alzheimer's Disease",
            "year": 2019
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
      "notes": "Plasma stability t1/2 ~5-6 h."
    },
    {
      "id": "e3",
      "source": "dihexa",
      "target": "hgf",
      "type": "binds",
      "sign": 1,
      "quant": {
        "metric": "effective concentration for spinogenesis/synaptogenesis",
        "value": "picomolar",
        "unit": "pM",
        "assay": "hippocampal neuron spine/synapse assay",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "angiotensin IV",
        "note": "Reported to potentiate HGF/c-Met signaling orders of magnitude beyond AngIV"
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
        "system": "in vitro/in vivo hippocampus",
        "citations": [
          {
            "id": null,
            "title": "Contributions by the Brain Renin-Angiotensin System to Memory, Cognition, and Alzheimer's Disease",
            "year": 2019
          },
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": "Binds HGF with high affinity and stimulates HGF dimerization, forming a functional Met-activating ligand."
    },
    {
      "id": "e4",
      "source": "dihexa",
      "target": "met",
      "type": "agonist",
      "sign": 1,
      "quant": {
        "metric": "optimal protective concentration",
        "value": "1",
        "unit": "uM",
        "assay": "zebrafish lateral-line hair-cell protection",
        "species": "zebrafish"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "Effect abolished by HGF antagonist 6-AH, confirming HGF-dependence"
      },
      "condition": {
        "applies_when": "subthreshold endogenous HGF present",
        "route": null,
        "dose_threshold": null
      },
      "via": "HGF dimerization",
      "evidence": {
        "grade": "E3",
        "species": "rat/zebrafish",
        "system": "hippocampus; lateral line",
        "citations": [
          {
            "id": null,
            "title": "Contributions by the Brain Renin-Angiotensin System to Memory, Cognition, and Alzheimer's Disease",
            "year": 2019
          },
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": "Induces Met phosphorylation only in presence of subthreshold HGF; allosteric/positive-modulator mechanism."
    },
    {
      "id": "e5",
      "source": "met",
      "target": "met_dimer",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human/rodent",
        "system": "neuronal and epithelial cells",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
          },
          {
            "id": null,
            "title": "Targeting c-MET in gastrointestinal tumours: rationale, opportunities and challenges",
            "year": 2017
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.9,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Dimerization drives trans-autophosphorylation of Y1234/Y1235 and docking Y1349/Y1356."
    },
    {
      "id": "e6",
      "source": "met_dimer",
      "target": "gab1_grb2",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human/rodent",
        "system": "cell lines/neurons",
        "citations": [
          {
            "id": null,
            "title": "MET targeting: time for a rematch",
            "year": 2020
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
      "notes": "Phospho-docking site recruits Grb2/Gab1."
    },
    {
      "id": "e7",
      "source": "gab1_grb2",
      "target": "pi3k",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neocortical neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": null
    },
    {
      "id": "e8",
      "source": "pi3k",
      "target": "akt",
      "type": "phosphorylates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neocortical neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": null
    },
    {
      "id": "e9",
      "source": "akt",
      "target": "mtor",
      "type": "activates_enzyme",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "zebrafish/rodent",
        "system": "hair cells / neurons",
        "citations": [
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": "TOR inhibitor attenuates Dihexa protection."
    },
    {
      "id": "e10",
      "source": "gab1_grb2",
      "target": "erk",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "Ras/Raf/MEK",
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neocortical neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": "MEK inhibitor attenuates Dihexa hair-cell protection."
    },
    {
      "id": "e11",
      "source": "met_dimer",
      "target": "cdc42",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "PI3K-dependent",
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "cortical neurons",
        "citations": [
          {
            "id": null,
            "title": "The autism-associated MET receptor tyrosine kinase engages early neuronal growth mechanism and controls glutamatergic circuits development in the
forebrain",
            "year": 2016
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
      "notes": "MET-induced Cdc42-GTP requires kinase activity and PI3K."
    },
    {
      "id": "e12",
      "source": "erk",
      "target": "creb",
      "type": "phosphorylates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": "CREB phosphorylation required for HGF-induced dendritic growth."
    },
    {
      "id": "e13",
      "source": "mtor",
      "target": "synaptogenesis",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "PI3K/Akt",
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "neocortical neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.8,
      "collapsed": true,
      "hidden_members": [
        "akt"
      ],
      "feedback": false,
      "blend_emergent": false,
      "notes": "PI3K/Akt pathway (not ERK) specifically required for HGF/Met-induced synapse formation."
    },
    {
      "id": "e14",
      "source": "erk",
      "target": "dendritic_arbor",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neocortical neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": "MAPK/ERK required for dendritic outgrowth."
    },
    {
      "id": "e15",
      "source": "cdc42",
      "target": "spinogenesis",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "actin remodeling (LIMK/cofilin)",
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "cortical neurons",
        "citations": [
          {
            "id": null,
            "title": "The autism-associated MET receptor tyrosine kinase engages early neuronal growth mechanism and controls glutamatergic circuits development in the
forebrain",
            "year": 2016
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
      "notes": "Cdc42 mediates MET effects on spine density."
    },
    {
      "id": "e16",
      "source": "akt",
      "target": "neuroprotection",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "Akt/TOR/MEK",
      "evidence": {
        "grade": "E3",
        "species": "zebrafish",
        "system": "lateral-line hair cells",
        "citations": [
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": "Protection partially attenuated by Akt/TOR/MEK inhibitors."
    },
    {
      "id": "e17",
      "source": "synaptogenesis",
      "target": "hippocampal_neurons",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "hippocampus",
        "citations": [
          {
            "id": "PMID:23055539",
            "title": "Evaluation of Metabolically Stabilized Angiotensin IV Analogs as Procognitive/Antidementia Agents",
            "year": 2013
          },
          {
            "id": "PMID:21719467",
            "title": "Facilitation of Hippocampal Synaptogenesis and Spatial Memory by C-Terminal Truncated Nle1-Angiotensin IV Analogs",
            "year": 2011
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
      "notes": "New functional synapses with enhanced mEPSCs."
    },
    {
      "id": "e18",
      "source": "spinogenesis",
      "target": "hippocampal_neurons",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "hippocampus",
        "citations": [
          {
            "id": "PMID:21719467",
            "title": "Facilitation of Hippocampal Synaptogenesis and Spatial Memory by C-Terminal Truncated Nle1-Angiotensin IV Analogs",
            "year": 2011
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
      "notes": "Spine number/head-size increases correlate with procognitive activity."
    },
    {
      "id": "e19",
      "source": "dendritic_arbor",
      "target": "cortical_neurons",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neocortical culture",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": null
    },
    {
      "id": "e20",
      "source": "neuroprotection",
      "target": "da_neurons",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "dopaminergic neuron models",
        "citations": [
          {
            "id": "PMID:25455861",
            "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
            "year": 2015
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
      "notes": "HGF neurotrophic support proposed for dopaminergic neurons."
    },
    {
      "id": "e21",
      "source": "neuroprotection",
      "target": "hair_cells",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "aminoglycoside/ototoxin exposure",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "zebrafish",
        "system": "lateral line",
        "citations": [
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": null
    },
    {
      "id": "e22",
      "source": "hippocampal_neurons",
      "target": "spatial_memory",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "Morris water maze; scopolamine & aged models",
        "citations": [
          {
            "id": "PMID:23055539",
            "title": "Evaluation of Metabolically Stabilized Angiotensin IV Analogs as Procognitive/Antidementia Agents",
            "year": 2013
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.9,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Reverses scopolamine-induced deficits and improves aged-rat memory."
    },
    {
      "id": "e23",
      "source": "hippocampal_neurons",
      "target": "ltp",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal slices",
        "citations": [
          {
            "id": null,
            "title": "Contributions by the Brain Renin-Angiotensin System to Memory, Cognition, and Alzheimer's Disease",
            "year": 2019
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
      "notes": "Dihexa facilitates hippocampal LTP."
    },
    {
      "id": "e24",
      "source": "da_neurons",
      "target": "motor_improve",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "PD-relevant models",
        "citations": [
          {
            "id": "PMID:25455861",
            "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
            "year": 2015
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
      "notes": null
    },
    {
      "id": "e25",
      "source": "hair_cells",
      "target": "otoprotection",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "zebrafish",
        "system": "lateral line",
        "citations": [
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": "Preclinical; potential mitigation of chemical ototoxicity."
    },
    {
      "id": "e26",
      "source": "spatial_memory",
      "target": "alzheimers",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "AD models",
        "citations": [
          {
            "id": "PMID:25649658",
            "title": "The Brain Hepatocyte Growth Factor/C-Met Receptor System: A New Target for the Treatment of Alzheimer's Disease",
            "year": 2015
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
      "notes": "Candidate antidementia agent; no human data."
    },
    {
      "id": "e27",
      "source": "ltp",
      "target": "alzheimers",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal slice",
        "citations": [
          {
            "id": null,
            "title": "Contributions by the Brain Renin-Angiotensin System to Memory, Cognition, and Alzheimer's Disease",
            "year": 2019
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
      "id": "e28",
      "source": "motor_improve",
      "target": "parkinsons",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "PD models",
        "citations": [
          {
            "id": "PMID:25455861",
            "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
            "year": 2015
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
      "notes": "Hypothesized indication."
    },
    {
      "id": "e29",
      "source": "met",
      "target": "onco_risk",
      "type": "worsens",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "sustained systemic Met activation",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "extrapolation from HGF/c-Met oncology literature",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "No direct Dihexa carcinogenicity study; risk inferred because HGF/c-Met activation drives tumor proliferation, angiogenesis and metastasis. A key
unresolved safety concern for a Met-potentiating agent."
    },
    {
      "id": "e30",
      "source": "dihexa",
      "target": "no_human_data",
      "type": "adverse_effect",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "evidence-gap statement",
        "citations": [],
        "inferred": true
      },
      "tier": "primary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Confirms catalog 'no human safety data' claim. Dihexa is preclinical; the clinical-stage HGF/MET modulator fosgonimeton (ATH-1017) is a distinct compound."
    },
    {
      "id": "e31",
      "source": "dihexa",
      "target": "irap",
      "type": "inhibits_enzyme",
      "sign": -1,
      "quant": null,
      "selectivity": {
        "fold": null,
        "vs": "c-Met pathway",
        "note": "AngIV-class ligands inhibit IRAP competitively (AngIV IC50 ~32 nM binding), but Dihexa-specific IRAP inhibition is unproven"
      },
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "hypothesized from AngIV parent scaffold",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Parent-scaffold branch. Established for AngIV/AT4 ligands (Albiston 2001; Lew 2003), but norleual data and HGF-dependence of Dihexa effects argue the
procognitive action is HGF/c-Met- rather than IRAP-mediated."
    },
    {
      "id": "e32",
      "source": "irap",
      "target": "neuropeptides",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": "IRAP-binding IC50 (AngIV, parent)",
        "value": "32",
        "unit": "nM",
        "assay": "125I-Nle1-AngIV competition, IRAP-HEK293T",
        "species": "human"
      },
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human",
        "system": "recombinant IRAP",
        "citations": [
          {
            "id": "PMID:11707427",
            "title": "Evidence That the Angiotensin IV (AT(4)) Receptor Is the Enzyme Insulin-Regulated Aminopeptidase",
            "year": 2001
          },
          {
            "id": "PMID:12871575",
            "title": "Angiotensin AT4 Ligands Are Potent, Competitive Inhibitors of Insulin Regulated Aminopeptidase (IRAP)",
            "year": 2003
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
      "notes": "IRAP inhibition extends half-life of oxytocin, vasopressin, somatostatin, CCK-8 (mechanism valid for AngIV-class ligands generally)."
    },
    {
      "id": "e33",
      "source": "neuropeptides",
      "target": "spatial_memory",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "rodent",
        "system": "parent-scaffold cognitive pathway",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Hypothesized contribution of preserved neuropeptides to cognition; not demonstrated for Dihexa specifically."
    },
    {
      "id": "e34",
      "source": "creb",
      "target": "dendritic_arbor",
      "type": "expression_up",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "CREB-CRTC1",
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": "CREB-dependent transcription supports HGF-driven dendritic growth."
    }
  ],
  "overflow": {
    "nodes": [],
    "edges": []
  },
  "catalog_check": {
    "identification": "corrected",
    "corrections": [
      "Catalog calls Dihexa an 'Angiotensin-IV-derived hexapeptide' — INCORRECT. Dihexa (N-hexanoic-Tyr-Ile-(6)-aminohexanoic amide) is a metabolically stabilized small
molecule derived from the three N-terminal residues (Nle-Tyr-Ile core) of Nle1-AngIV, retaining only a Tyr-Ile dipeptide core with hexanoyl and 6-aminohexanoic acid caps;
it is not a hexapeptide.",
      "Catalog claim 'potentiates HGF/c-Met signaling orders of magnitude beyond ANG-IV' — SUPPORTED in direction/magnitude: Dihexa binds HGF, promotes HGF dimerization
and induces Met phosphorylation at subthreshold HGF, with spinogenesis/synaptogenesis at picomolar concentrations.",
      "Catalog claim 'synaptogenesis and memory enhancement in rodents' — CONFIRMED (E3): Morris water maze reversal of scopolamine/aged-rat deficits with hippocampal
synaptogenesis.",
      "Catalog claim 'no human safety data' — CONFIRMED: Dihexa itself remains preclinical. Note that a structurally distinct HGF/MET positive modulator, fosgonimeton
(ATH-1017), has advanced to clinical trials, but it is not Dihexa."
    ]
  },
  "warnings": [
    "Dihexa's precise mechanism (HGF binding/dimerization vs. IRAP inhibition vs. direct c-Met interaction) is debated; the strongest evidence supports an HGF-dependent,
c-Met-potentiating mechanism (HGF antagonist 6-AH abolishes activity). The IRAP branch is retained only as a low-confidence, hypothesized parent-scaffold contribution.",
    "No exact published Kd/EC50 for Dihexa–HGF binding was retrieved; potency is described qualitatively as 'high affinity' with functional effects at picomolar
concentrations. The 1 μM value is the optimal protective concentration in the zebrafish hair-cell assay, not a binding constant.",
    "primary_id (PubChem/ChEBI CURIE) for Dihexa was not verified against a retrieved source and is left null to avoid fabricating an identifier.",
    "Oncogenic/pro-angiogenic risk (edge e29) is inferred from the well-established role of HGF/c-Met activation in tumor growth and angiogenesis; no direct
carcinogenicity study of Dihexa was found. This is the principal theoretical safety liability of a Met-potentiating agent.",
    "Several downstream signaling and cell-type edges (PI3K/Akt/mTOR, ERK, Cdc42, cortical/dopaminergic neurons) are extrapolated from HGF/c-Met biology (E4) rather than
Dihexa-specific experiments; they are graded accordingly and marked medium/low confidence where applicable.",
    "Parkinson's disease and ototoxicity indications are preclinical/hypothesized (E3 animal or extrapolated); no clinical evidence exists."
  ]
}

## COMPLETE graphs2/dihexa.json

sha256: 88d463dbaf3939b02d490a771e386d00e16894adef7506416f8b2bf967887bfb

{
  "schema_version": "1.2",
  "compound": {
    "name": "Dihexa",
    "primary_id": null,
    "xrefs": {
      "synonym": "PNB-0408",
      "iupac_fragment": "N-hexanoic-Tyr-Ile-(6)-aminohexanoic amide"
    },
    "identity_status": "verified",
    "class": "Angiotensin IV-derived HGF/c-Met positive modulator (small-molecule HGF mimetic/potentiator)",
    "modality": "modified di-/tripeptide (N- and C-terminally capped Tyr-Ile core)",
    "aliases": [
      "PNB-0408",
      "N-hexanoic-Tyr-Ile-(6)-aminohexanoic amide",
      "Dihexa",
      "hexanoyl-Tyr-Ile-aminohexanoic amide"
    ]
  },
  "summary": "Dihexa is a metabolically stabilized, orally active, blood-brain-barrier-permeant analog derived from the Nle1-angiotensin IV pharmacophore (Tyr-Ile core),
not a native hexapeptide. It binds hepatocyte growth factor (HGF) with high affinity and promotes HGF dimerization, thereby potentiating activation of the c-Met receptor
tyrosine kinase at subthreshold HGF levels; downstream PI3K/Akt/mTOR, Ras/ERK and Cdc42 signaling drives dendritic arborization, spinogenesis and synaptogenesis in
hippocampal and cortical neurons, producing procognitive and neuroprotective effects at picomolar concentrations in rodent models. Human safety and efficacy data are
absent (preclinical).",
  "nodes": [
    {
      "id": "dihexa",
      "label": "Dihexa (PNB-0408)",
      "layer": 0,
      "kind": "compound",
      "primary_id": null,
      "xrefs": {
        "synonym": "PNB-0408"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Derived from Nle1-AngIV; active tripeptide/dipeptide core Tyr-Ile with hexanoyl and 6-aminohexanoic caps. Plasma stability t1/2 ~5-6 h; orally active and
BBB-permeant. Not a hexapeptide (catalog error)."
    },
    {
      "id": "route_oral",
      "label": "Oral administration",
      "layer": 0,
      "kind": "formulation",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Orally active in rodent cognition models."
    },
    {
      "id": "route_parenteral",
      "label": "Parenteral administration",
      "layer": 0,
      "kind": "formulation",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "high",
      "notes": "Slowly cleared; deliverable parenterally."
    },
    {
      "id": "hgf",
      "label": "Hepatocyte growth factor (HGF)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P14210",
      "xrefs": {
        "HGNC": "4893"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Direct binding partner; Dihexa binds HGF and stimulates its dimerization, a prerequisite for Met engagement."
    },
    {
      "id": "met",
      "label": "c-Met / MET receptor tyrosine kinase",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:P08581",
      "xrefs": {
        "HGNC": "7029",
        "GtoPdb": "1837"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Functional target; activated indirectly via Dihexa-potentiated HGF. Proposed to coincide with the brain AT4 receptor system."
    },
    {
      "id": "irap",
      "label": "Insulin-regulated aminopeptidase (IRAP / LNPEP / AT4 receptor)",
      "layer": 2,
      "kind": "enzyme",
      "primary_id": "UniProt:Q9UIQ6",
      "xrefs": {
        "HGNC": "6656"
      },
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Parent-scaffold (AngIV) target; IRAP inhibition is the classical AT4-ligand mechanism, but Dihexa-specific IRAP data are lacking and norleual data cast
doubt on IRAP relevance for these analogs. Included as hypothesized parent branch."
    },
    {
      "id": "met_dimer",
      "label": "Met dimerization / trans-autophosphorylation (Y1234/Y1235)",
      "layer": 3,
      "kind": "transducer",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Ligand-induced receptor dimerization drives autophosphorylation of kinase-loop tyrosines and docking-site tyrosines Y1349/Y1356."
    },
    {
      "id": "gab1_grb2",
      "label": "Gab1/Grb2 docking complex",
      "layer": 3,
      "kind": "transducer",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Adaptor recruitment at phosphorylated C-terminal docking site nucleates PI3K and Ras/ERK cascades."
    },
    {
      "id": "neuropeptides",
      "label": "Preserved pro-cognitive neuropeptides (oxytocin, vasopressin, somatostatin, CCK-8)",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "IRAP substrates whose levels rise when aminopeptidase activity is inhibited (parent-scaffold branch)."
    },
    {
      "id": "pi3k",
      "label": "PI3K",
      "layer": 5,
      "kind": "kinase",
      "primary_id": "UniProt:P42336",
      "xrefs": {
        "HGNC": "8975"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Class I PI3K recruited via Gab1; upstream of Akt."
    },
    {
      "id": "akt",
      "label": "Akt",
      "layer": 5,
      "kind": "kinase",
      "primary_id": "UniProt:P31749",
      "xrefs": {
        "HGNC": "391"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "PI3K/Akt required for HGF/Met-induced synapse formation and neuroprotection."
    },
    {
      "id": "mtor",
      "label": "mTOR",
      "layer": 5,
      "kind": "kinase",
      "primary_id": "UniProt:P42345",
      "xrefs": {
        "HGNC": "3942"
      },
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "TOR activity contributes to Dihexa/HGF cytoprotection (inhibitor attenuates protection)."
    },
    {
      "id": "erk",
      "label": "ERK1/2 (MAPK)",
      "layer": 5,
      "kind": "kinase",
      "primary_id": "UniProt:P27361",
      "xrefs": {
        "HGNC": "6877"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Ras/Raf/MEK/ERK cascade required for HGF/Met-induced dendritic outgrowth; MEK inhibition attenuates Dihexa protection."
    },
    {
      "id": "cdc42",
      "label": "Cdc42 (Rho-family GTPase)",
      "layer": 5,
      "kind": "enzyme",
      "primary_id": "UniProt:P60953",
      "xrefs": {
        "HGNC": "1736"
      },
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "MET-activated, PI3K-dependent Cdc42-GTP mediates dendritic/spine density effects."
    },
    {
      "id": "creb",
      "label": "CREB",
      "layer": 6,
      "kind": "transcription_factor",
      "primary_id": "UniProt:P16220",
      "xrefs": {
        "HGNC": "2345"
      },
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "ERK-driven CREB phosphorylation is required for HGF-induced dendritic growth."
    },
    {
      "id": "synaptogenesis",
      "label": "Synaptogenesis (functional synapse formation)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0050808",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "New functional synapses with enhanced mEPSCs and PSD-95/synapsin colocalization; occurs at picomolar Dihexa."
    },
    {
      "id": "spinogenesis",
      "label": "Spinogenesis / dendritic spine density & head enlargement",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0060997",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Increased spine number and head size correlate with procognitive activity."
    },
    {
      "id": "dendritic_arbor",
      "label": "Dendritic arborization / neurite outgrowth",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0048813",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "ERK/CREB-dependent dendritic growth."
    },
    {
      "id": "neuroprotection",
      "label": "Neuroprotection / anti-apoptotic survival signaling",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0043524",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Akt/mTOR/MEK-dependent cytoprotection; demonstrated for hair cells and proposed for neurons."
    },
    {
      "id": "hippocampal_neurons",
      "label": "Hippocampal neurons / CA1 circuit",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "UBERON:0002421",
      "xrefs": {
        "CL": "0000540"
      },
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Primary locus of Dihexa synaptogenic/procognitive action."
    },
    {
      "id": "cortical_neurons",
      "label": "Neocortical pyramidal neurons",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "CL:0000598",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "HGF/Met controls dendritic growth and synapse density here."
    },
    {
      "id": "da_neurons",
      "label": "Midbrain dopaminergic neurons",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "CL:0000700",
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "HGF neurotrophic/neuroprotective for dopaminergic neurons; basis for proposed PD application."
    },
    {
      "id": "hair_cells",
      "label": "Sensory hair cells (lateral line / inner ear)",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "CL:0000855",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Dihexa protects zebrafish lateral-line hair cells from aminoglycoside ototoxicity via HGF/Met."
    },
    {
      "id": "spatial_memory",
      "label": "Enhanced memory consolidation / spatial learning",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "high",
      "notes": "Reverses scopolamine-induced deficits and improves aged-rat Morris water maze performance."
    },
    {
      "id": "ltp",
      "label": "Facilitation of hippocampal long-term potentiation",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Dihexa facilitates LTP in hippocampal slices."
    },
    {
      "id": "motor_improve",
      "label": "Improved motor function",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Proposed motor benefit in PD models via HGF/Met neurotrophic support."
    },
    {
      "id": "alzheimers",
      "label": "Alzheimer's disease (candidate indication)",
      "layer": 10,
      "kind": "indication",
      "primary_id": "MONDO:0004975",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "medium",
      "notes": "Preclinical procognitive/antidementia candidate; no human data."
    },
    {
      "id": "parkinsons",
      "label": "Parkinson's disease (candidate indication)",
      "layer": 10,
      "kind": "indication",
      "primary_id": "MONDO:0005180",
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Proposed indication; preclinical/hypothesized."
    },
    {
      "id": "otoprotection",
      "label": "Protection from ototoxic (aminoglycoside/cisplatin) hearing loss",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Preclinical hair-cell protection; potential clinical application."
    },
    {
      "id": "onco_risk",
      "label": "Theoretical oncogenic / pro-angiogenic / pro-metastatic risk",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "secondary",
      "mechanism_confidence": "low",
      "notes": "Inferred from the established role of HGF/c-Met activation in tumor growth, angiogenesis and metastasis; no direct Dihexa carcinogenicity study."
    },
    {
      "id": "no_human_data",
      "label": "No verified human safety/efficacy data",
      "layer": 10,
      "kind": "placeholder",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "primary",
      "mechanism_confidence": "low",
      "notes": "Dihexa remains preclinical. A structurally distinct HGF/MET positive modulator (fosgonimeton/ATH-1017) has entered clinical trials but is not Dihexa."
    },
    {
      "id": "pn_nmdar",
      "label": "NMDA receptor (GluN1/GluN2 complex)",
      "layer": 2,
      "kind": "target_protein",
      "primary_id": "UniProt:Q05586",
      "xrefs": {
        "HGNC": "4584"
      },
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Functional downstream effector, not a direct Dihexa binding target. HGF/c-Met augments NMDA receptor-mediated currents and enhances GluN1 Ser896/897
phosphorylation; principal neurotransmitter-level action of the pathway.",
      "_p2": "t2"
    },
    {
      "id": "pn_glutamate",
      "label": "Glutamatergic transmission / NMDA current",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "HGF promotes depolarization-evoked glutamate release and augments NMDA currents; also modulates astrocytic glutamate transporters (dual: can be protective
against excitotoxicity).",
      "_p2": "t2"
    },
    {
      "id": "pn_dopamine",
      "label": "Dopaminergic neurotransmission",
      "layer": 4,
      "kind": "second_messenger",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "HGF increases TH-positive mesencephalic neuron number and dopamine uptake in vitro; parent AngIV raises striatal DA. No direct Dihexa dopamine measurement.",
      "_p2": "t2"
    },
    {
      "id": "pn_glun2b",
      "label": "Synaptic protein expression/clustering (GluN2B/NR2B, GluA1, CaMKII, PSD-95)",
      "layer": 6,
      "kind": "gene",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "HGF increases expression and cluster size/number of NR2B, GluA1/GluR1, CaMKII and promotes PSD-95 clustering at excitatory synapses. Fills a layer-6
expression gap missed in pass 1.",
      "_p2": "t2"
    },
    {
      "id": "pn_met_downreg",
      "label": "c-Met internalization / desensitization (receptor degradation)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0007175",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "secondary",
      "mechanism_confidence": "medium",
      "notes": "Inverted-U dose-response: disproportionately high HGF drives Y1003/Cbl-mediated ubiquitination, endocytosis and proteasomal/lysosomal degradation of
c-Met; Ser985-PKC and GAB1 degradation add negative feedback. Basis for tolerance with chronic/supra-optimal exposure.",
      "_p2": "t2"
    },
    {
      "id": "pn_microglia",
      "label": "Reactive microglia (neuroinflammatory context)",
      "layer": 8,
      "kind": "cell_tissue",
      "primary_id": "CL:0000129",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Context-dependent arm: in TBI and diabetes models microglial/HGFR Met activation drives detrimental reactive microglia and NF-kB neuroinflammation;
contrasts with anti-inflammatory M2 macrophage shift elsewhere.",
      "_p2": "t2"
    },
    {
      "id": "pn_anxiolytic",
      "label": "Anxiolytic effect",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Inferred for Dihexa from HGF pathway data: ICV HGF is anxiolytic (elevated plus maze, light/dark) and HGF antisense is anxiogenic. Not directly tested
with Dihexa.",
      "_p2": "t2"
    },
    {
      "id": "pn_antidepressant",
      "label": "Antidepressant-like effect",
      "layer": 9,
      "kind": "phenotype",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Inferred: HGF antisense produces depressive phenotype (forced swim), low hippocampal HGF/MET methylation/expression associates with human depression,
serum HGF predicts antidepressant response. Neuronal arm favors antidepressant action.",
      "_p2": "t2"
    },
    {
      "id": "pn_depression_worsen",
      "label": "Paradoxical neuroinflammatory mood worsening",
      "layer": 10,
      "kind": "adverse_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Context paradox: in diabetic/inflamed brain, KLK8/HGF/Met activation of microglial Src/Btk/NF-kB drives neuroinflammation and depression-like behavior
(Met inhibitor is protective). Net mood effect of HGF/c-Met potentiation depends on cellular context (neuron vs microglia) and inflammatory state.",
      "_p2": "t2"
    },
    {
      "id": "pn_hlc_diff",
      "label": "Hepatoblast / hepatocyte-like cell differentiation (HGF-agonist functional readout)",
      "layer": 7,
      "kind": "cellular_process",
      "primary_id": "GO:0070365",
      "xrefs": null,
      "identity_status": "verified",
      "tier": "minor",
      "mechanism_confidence": "high",
      "notes": "Dihexa substitutes for recombinant HGF to drive hepatic specification/maturation of human pluripotent stem cells (used explicitly as an 'HGF
agonist/mimetic'). This is the first HUMAN-cell confirmation that Dihexa functionally engages the HGF/c-Met axis — an off-target (non-neuronal) but mechanism-confirming
use. In Pan 2022 it is one component of the Vitamin C + Dihexa + Forskolin (VDF) cocktail, so its isolated contribution is not fully resolved.",
      "_p2": "t3"
    },
    {
      "id": "pn_nerve_repair",
      "label": "Peripheral nerve regeneration / limb functional recovery",
      "layer": 10,
      "kind": "clinical_effect",
      "primary_id": null,
      "xrefs": null,
      "identity_status": "tentative",
      "tier": "minor",
      "mechanism_confidence": "low",
      "notes": "Investigational use: Dihexa tested (with mesenchymal stem cells and/or G-CSF) to promote recovery in a rat sciatic nerve transection-repair model. Strong
confound — Dihexa was co-administered with MSC/G-CSF, so an independent Dihexa effect cannot be isolated from this design. Consistent with the established role of
HGF/c-Met in Schwann-cell support and motor-axon regeneration.",
      "_p2": "t3"
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "route_oral",
      "target": "dihexa",
      "type": "delivers",
      "sign": 0,
      "quant": null,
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
        "system": "scopolamine and aged-rat cognition models",
        "citations": [
          {
            "id": "PMID:23055539",
            "title": "Evaluation of Metabolically Stabilized Angiotensin IV Analogs as Procognitive/Antidementia Agents",
            "year": 2013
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
      "notes": "Orally active, BBB-permeant."
    },
    {
      "id": "e2",
      "source": "route_parenteral",
      "target": "dihexa",
      "type": "delivers",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "parenteral dosing",
        "route": "IP/IV/SC",
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "in vivo pharmacology",
        "citations": [
          {
            "id": null,
            "title": "Contributions by the Brain Renin-Angiotensin System to Memory, Cognition, and Alzheimer's Disease",
            "year": 2019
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
      "notes": "Plasma stability t1/2 ~5-6 h."
    },
    {
      "id": "e3",
      "source": "dihexa",
      "target": "hgf",
      "type": "binds",
      "sign": 1,
      "quant": {
        "metric": "effective concentration for spinogenesis/synaptogenesis",
        "value": "picomolar",
        "unit": "pM",
        "assay": "hippocampal neuron spine/synapse assay",
        "species": "rat"
      },
      "selectivity": {
        "fold": null,
        "vs": "angiotensin IV",
        "note": "Reported to potentiate HGF/c-Met signaling orders of magnitude beyond AngIV"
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
        "system": "in vitro/in vivo hippocampus",
        "citations": [
          {
            "id": "PMID:25187433",
            "title": "The procognitive and synaptogenic effects of angiotensin IV-derived peptides are dependent on activation of the hepatocyte growth factor/c-met system",
            "year": 2014
          },
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": "Binds HGF with high affinity and stimulates HGF dimerization, forming a functional Met-activating ligand.",
      "_rev": [
        {
          "turn": "t3",
          "field": "evidence.citations",
          "from": "[{\"id\": null, \"title\": \"Contributions by the Brain Renin-Angiotensin System to Memory, Cognition, and Alzheimer's Disease\", \"year\": 2019},
{\"id\": \"PMID:25674052\", \"title\": \"Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure\", \"year\": 2015}]",
          "to": [
            {
              "id": "PMID:25187433",
              "title": "The procognitive and synaptogenic effects of angiotensin IV-derived peptides are dependent on activation of the hepatocyte growth factor/c-met system",
              "year": 2014
            },
            {
              "id": "PMID:25674052",
              "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
              "year": 2015
            }
          ],
          "applied": true,
          "reason": "Replace the secondary review citation with the primary experimental source that directly demonstrates high-affinity Dihexa–HGF binding and HGF
dimerization. This is the foundational mechanistic paper and should anchor the HGF-binding edge.",
          "citations": [
            {
              "id": "PMID:25187433",
              "title": "The procognitive and synaptogenic effects of angiotensin IV-derived peptides are dependent on activation of the hepatocyte growth factor/c-met system",
              "year": 2014
            }
          ]
        }
      ]
    },
    {
      "id": "e4",
      "source": "dihexa",
      "target": "met",
      "type": "agonist",
      "sign": 1,
      "quant": {
        "metric": "optimal protective concentration",
        "value": "1",
        "unit": "uM",
        "assay": "zebrafish lateral-line hair-cell protection",
        "species": "zebrafish"
      },
      "selectivity": {
        "fold": null,
        "vs": null,
        "note": "Effect abolished by HGF antagonist 6-AH, confirming HGF-dependence"
      },
      "condition": {
        "applies_when": "subthreshold endogenous HGF present",
        "route": null,
        "dose_threshold": null
      },
      "via": "HGF dimerization",
      "evidence": {
        "grade": "E3",
        "species": "rat/zebrafish",
        "system": "hippocampus; lateral line",
        "citations": [
          {
            "id": "PMID:25187433",
            "title": "The procognitive and synaptogenic effects of angiotensin IV-derived peptides are dependent on activation of the hepatocyte growth factor/c-met system",
            "year": 2014
          },
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": "Induces Met phosphorylation only in presence of subthreshold HGF; allosteric/positive-modulator mechanism.",
      "_rev": [
        {
          "turn": "t3",
          "field": "evidence.citations",
          "from": "[{\"id\": null, \"title\": \"Contributions by the Brain Renin-Angiotensin System to Memory, Cognition, and Alzheimer's Disease\", \"year\": 2019},
{\"id\": \"PMID:25674052\", \"title\": \"Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure\", \"year\": 2015}]",
          "to": [
            {
              "id": "PMID:25187433",
              "title": "The procognitive and synaptogenic effects of angiotensin IV-derived peptides are dependent on activation of the hepatocyte growth factor/c-met system",
              "year": 2014
            },
            {
              "id": "PMID:25674052",
              "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
              "year": 2015
            }
          ],
          "applied": true,
          "reason": "Primary source directly shows Dihexa (and parent Nle1-AngIV) induce c-Met phosphorylation in the presence of subthreshold HGF and augment
HGF-dependent cell scattering — the exact claim of this edge. Add as the anchoring citation.",
          "citations": [
            {
              "id": "PMID:25187433",
              "title": "The procognitive and synaptogenic effects of angiotensin IV-derived peptides are dependent on activation of the hepatocyte growth factor/c-met system",
              "year": 2014
            }
          ]
        }
      ]
    },
    {
      "id": "e5",
      "source": "met",
      "target": "met_dimer",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human/rodent",
        "system": "neuronal and epithelial cells",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
          },
          {
            "id": null,
            "title": "Targeting c-MET in gastrointestinal tumours: rationale, opportunities and challenges",
            "year": 2017
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.9,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Dimerization drives trans-autophosphorylation of Y1234/Y1235 and docking Y1349/Y1356.",
      "_tier0": "primary"
    },
    {
      "id": "e6",
      "source": "met_dimer",
      "target": "gab1_grb2",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human/rodent",
        "system": "cell lines/neurons",
        "citations": [
          {
            "id": null,
            "title": "MET targeting: time for a rematch",
            "year": 2020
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
      "notes": "Phospho-docking site recruits Grb2/Gab1.",
      "_tier0": "primary"
    },
    {
      "id": "e7",
      "source": "gab1_grb2",
      "target": "pi3k",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neocortical neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": null,
      "_tier0": "primary"
    },
    {
      "id": "e8",
      "source": "pi3k",
      "target": "akt",
      "type": "phosphorylates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "neocortical neurons",
        "citations": [
          {
            "id": "PMID:34827486",
            "title": "AngIV-Analog Dihexa Rescues Cognitive Impairment and Recovers Memory in the APP/PS1 Mouse via the PI3K/AKT Signaling Pathway",
            "year": 2021
          },
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": null,
      "_rev": [
        {
          "turn": "t3",
          "field": "evidence.citations",
          "from": "[{\"id\": null, \"title\": \"Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis\", \"year\": 2016}]",
          "to": [
            {
              "id": "PMID:34827486",
              "title": "AngIV-Analog Dihexa Rescues Cognitive Impairment and Recovers Memory in the APP/PS1 Mouse via the PI3K/AKT Signaling Pathway",
              "year": 2021
            },
            {
              "id": null,
              "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
              "year": 2016
            }
          ],
          "applied": true,
          "reason": "Upgrade from purely in vitro (E4) class evidence to include a direct in vivo demonstration that Dihexa activates PI3K/AKT signaling in the APP/PS1
mouse hippocampus — Dihexa-specific confirmation of this cascade step.",
          "citations": [
            {
              "id": "PMID:34827486",
              "title": "AngIV-Analog Dihexa Rescues Cognitive Impairment and Recovers Memory in the APP/PS1 Mouse via the PI3K/AKT Signaling Pathway",
              "year": 2021
            }
          ]
        },
        {
          "turn": "t3",
          "field": "evidence.grade",
          "from": "E4",
          "to": "E3",
          "applied": true,
          "reason": "A Dihexa-specific in vivo study (APP/PS1 mouse) now supports PI3K→AKT engagement, justifying upgrade from in vitro-only to in vivo animal grade.",
          "citations": [
            {
              "id": "PMID:34827486",
              "title": "AngIV-Analog Dihexa Rescues Cognitive Impairment and Recovers Memory in the APP/PS1 Mouse via the PI3K/AKT Signaling Pathway",
              "year": 2021
            }
          ]
        }
      ]
    },
    {
      "id": "e9",
      "source": "akt",
      "target": "mtor",
      "type": "activates_enzyme",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "zebrafish/rodent",
        "system": "hair cells / neurons",
        "citations": [
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": "TOR inhibitor attenuates Dihexa protection."
    },
    {
      "id": "e10",
      "source": "gab1_grb2",
      "target": "erk",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "Ras/Raf/MEK",
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neocortical neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": "MEK inhibitor attenuates Dihexa hair-cell protection.",
      "_tier0": "primary"
    },
    {
      "id": "e11",
      "source": "met_dimer",
      "target": "cdc42",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "PI3K-dependent",
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "cortical neurons",
        "citations": [
          {
            "id": null,
            "title": "The autism-associated MET receptor tyrosine kinase engages early neuronal growth mechanism and controls glutamatergic circuits development in the
forebrain",
            "year": 2016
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
      "notes": "MET-induced Cdc42-GTP requires kinase activity and PI3K.",
      "_tier0": "secondary"
    },
    {
      "id": "e12",
      "source": "erk",
      "target": "creb",
      "type": "phosphorylates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": "CREB phosphorylation required for HGF-induced dendritic growth."
    },
    {
      "id": "e13",
      "source": "mtor",
      "target": "synaptogenesis",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "PI3K/Akt",
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "neocortical neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.8,
      "collapsed": true,
      "hidden_members": [
        "akt"
      ],
      "feedback": false,
      "blend_emergent": false,
      "notes": "PI3K/Akt pathway (not ERK) specifically required for HGF/Met-induced synapse formation."
    },
    {
      "id": "e14",
      "source": "erk",
      "target": "dendritic_arbor",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neocortical neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.8,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "MAPK/ERK required for dendritic outgrowth.",
      "_tier0": "primary"
    },
    {
      "id": "e15",
      "source": "cdc42",
      "target": "spinogenesis",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "actin remodeling (LIMK/cofilin)",
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "cortical neurons",
        "citations": [
          {
            "id": null,
            "title": "The autism-associated MET receptor tyrosine kinase engages early neuronal growth mechanism and controls glutamatergic circuits development in the
forebrain",
            "year": 2016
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
      "notes": "Cdc42 mediates MET effects on spine density.",
      "_tier0": "secondary"
    },
    {
      "id": "e16",
      "source": "akt",
      "target": "neuroprotection",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "non-inflammatory / neuronal context",
        "route": null,
        "dose_threshold": null
      },
      "via": "Akt/TOR/MEK",
      "evidence": {
        "grade": "E3",
        "species": "zebrafish",
        "system": "lateral-line hair cells",
        "citations": [
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": "Protection partially attenuated by Akt/TOR/MEK inhibitors.",
      "_rev": [
        {
          "turn": "t4",
          "field": "condition",
          "from": null,
          "to": {
            "applies_when": "non-inflammatory / neuronal context",
            "route": null,
            "dose_threshold": null
          },
          "applied": true,
          "reason": "Neuroprotective neuronal arm (e16) and the detrimental reactive-microglia arm (p10) act on opposite outcomes; scoping e16 to the non-inflammatory
neuronal context makes it disjoint from the microglial neuroinflammatory branch.",
          "citations": [
            {
              "id": "PMID:25674052",
              "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
              "year": 2015
            }
          ]
        }
      ]
    },
    {
      "id": "e17",
      "source": "synaptogenesis",
      "target": "hippocampal_neurons",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "hippocampus",
        "citations": [
          {
            "id": "PMID:23055539",
            "title": "Evaluation of Metabolically Stabilized Angiotensin IV Analogs as Procognitive/Antidementia Agents",
            "year": 2013
          },
          {
            "id": "PMID:21719467",
            "title": "Facilitation of Hippocampal Synaptogenesis and Spatial Memory by C-Terminal Truncated Nle1-Angiotensin IV Analogs",
            "year": 2011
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
      "notes": "New functional synapses with enhanced mEPSCs."
    },
    {
      "id": "e18",
      "source": "spinogenesis",
      "target": "hippocampal_neurons",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "hippocampus",
        "citations": [
          {
            "id": "PMID:21719467",
            "title": "Facilitation of Hippocampal Synaptogenesis and Spatial Memory by C-Terminal Truncated Nle1-Angiotensin IV Analogs",
            "year": 2011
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
      "notes": "Spine number/head-size increases correlate with procognitive activity."
    },
    {
      "id": "e19",
      "source": "dendritic_arbor",
      "target": "cortical_neurons",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neocortical culture",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": null
    },
    {
      "id": "e20",
      "source": "neuroprotection",
      "target": "da_neurons",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "dopaminergic neuron models",
        "citations": [
          {
            "id": "PMID:25455861",
            "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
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
      "notes": "HGF neurotrophic support proposed for dopaminergic neurons.",
      "_tier0": "minor"
    },
    {
      "id": "e21",
      "source": "neuroprotection",
      "target": "hair_cells",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "aminoglycoside/ototoxin exposure",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "zebrafish",
        "system": "lateral line",
        "citations": [
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": null
    },
    {
      "id": "e22",
      "source": "hippocampal_neurons",
      "target": "spatial_memory",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "Morris water maze; scopolamine & aged models",
        "citations": [
          {
            "id": "PMID:23055539",
            "title": "Evaluation of Metabolically Stabilized Angiotensin IV Analogs as Procognitive/Antidementia Agents",
            "year": 2013
          }
        ],
        "inferred": false
      },
      "tier": "primary",
      "salience": 0.9,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Reverses scopolamine-induced deficits and improves aged-rat memory."
    },
    {
      "id": "e23",
      "source": "hippocampal_neurons",
      "target": "ltp",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal slices",
        "citations": [
          {
            "id": null,
            "title": "Contributions by the Brain Renin-Angiotensin System to Memory, Cognition, and Alzheimer's Disease",
            "year": 2019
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
      "notes": "Dihexa facilitates hippocampal LTP."
    },
    {
      "id": "e24",
      "source": "da_neurons",
      "target": "motor_improve",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "PD-relevant models",
        "citations": [
          {
            "id": "PMID:25455861",
            "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
            "year": 2015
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
      "notes": null
    },
    {
      "id": "e25",
      "source": "hair_cells",
      "target": "otoprotection",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "zebrafish",
        "system": "lateral line",
        "citations": [
          {
            "id": "PMID:25674052",
            "title": "Hepatocyte Growth Factor Mimetic Protects Lateral Line Hair Cells From Aminoglycoside Exposure",
            "year": 2015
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
      "notes": "Preclinical; potential mitigation of chemical ototoxicity."
    },
    {
      "id": "e26",
      "source": "spatial_memory",
      "target": "alzheimers",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "AD models",
        "citations": [
          {
            "id": "PMID:34827486",
            "title": "AngIV-Analog Dihexa Rescues Cognitive Impairment and Recovers Memory in the APP/PS1 Mouse via the PI3K/AKT Signaling Pathway",
            "year": 2021
          },
          {
            "id": "PMID:25649658",
            "title": "The Brain Hepatocyte Growth Factor/C-Met Receptor System: A New Target for the Treatment of Alzheimer's Disease",
            "year": 2015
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
      "notes": "Candidate antidementia agent; no human data.",
      "_rev": [
        {
          "turn": "t3",
          "field": "evidence.citations",
          "from": "[{\"id\": \"PMID:25649658\", \"title\": \"The Brain Hepatocyte Growth Factor/C-Met Receptor System: A New Target for the Treatment of Alzheimer's
Disease\", \"year\": 2015}]",
          "to": [
            {
              "id": "PMID:34827486",
              "title": "AngIV-Analog Dihexa Rescues Cognitive Impairment and Recovers Memory in the APP/PS1 Mouse via the PI3K/AKT Signaling Pathway",
              "year": 2021
            },
            {
              "id": "PMID:25649658",
              "title": "The Brain Hepatocyte Growth Factor/C-Met Receptor System: A New Target for the Treatment of Alzheimer's Disease",
              "year": 2015
            }
          ],
          "applied": true,
          "reason": "Add direct in vivo transgenic-AD evidence: Dihexa restored Morris water maze performance in APP/PS1 mice and engaged the PI3K/AKT pathway, moving the
AD indication from scopolamine/aged-model support to a genuine amyloid-pathology model.",
          "citations": [
            {
              "id": "PMID:34827486",
              "title": "AngIV-Analog Dihexa Rescues Cognitive Impairment and Recovers Memory in the APP/PS1 Mouse via the PI3K/AKT Signaling Pathway",
              "year": 2021
            }
          ]
        }
      ]
    },
    {
      "id": "e27",
      "source": "ltp",
      "target": "alzheimers",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal slice",
        "citations": [
          {
            "id": null,
            "title": "Contributions by the Brain Renin-Angiotensin System to Memory, Cognition, and Alzheimer's Disease",
            "year": 2019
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
      "id": "e28",
      "source": "motor_improve",
      "target": "parkinsons",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rodent",
        "system": "PD models",
        "citations": [
          {
            "id": "PMID:25455861",
            "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
            "year": 2015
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
      "notes": "Hypothesized indication."
    },
    {
      "id": "e29",
      "source": "met",
      "target": "onco_risk",
      "type": "worsens",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "sustained systemic Met activation",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "n/a",
        "system": "extrapolation from HGF/c-Met oncology literature",
        "citations": [
          {
            "id": null,
            "title": "Diverse Tumorigenesis Associated With Aberrant Development in Mice Overexpressing Hepatocyte Growth Factor/Scatter Factor",
            "year": 1997
          },
          {
            "id": null,
            "title": "Hepatocyte Growth Factor Promotes Hepatocarcinogenesis Through C-Met Autocrine Activation and Enhanced Angiogenesis in Transgenic Mice Treated With
Diethylnitrosamine",
            "year": 2002
          },
          {
            "id": null,
            "title": "Combined Analysis of Clinical Data on HGF Gene Therapy to Treat Critical Limb Ischemia in Japan",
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
      "notes": "Transgenic HGF/SF overexpression causes diverse tumors, metastatic melanoma and accelerated hepatocarcinogenesis, establishing oncogenicity of sustained
pathway activation (E3). Counterweight: HGF can be tumor-suppressive in early hepatocarcinogenesis and HGF plasmid gene therapy (AMG0001/VM202) showed no cancer signal in
limb-ischemia trials. Risk is context-dependent (constitutive/autocrine activation and existing tumors are the danger); transient positive modulation may differ. No
Dihexa- or fosgonimeton-specific carcinogenicity bioassay is published.",
      "_rev": [
        {
          "turn": "t2",
          "field": "evidence.grade",
          "from": "E6",
          "to": "E3",
          "applied": true,
          "reason": "Class-level oncogenicity of sustained HGF/c-Met activation is directly demonstrated: HGF/SF-overexpressing transgenic mice develop diverse
mesenchymal/epithelial tumors and melanoma, and HGF overexpression accelerates DEN-induced hepatocarcinogenesis (33% HCC in transgenic males vs 0% WT). Dihexa-specific
carcinogenicity remains untested, so the Dihexa-to-risk inference stays qualitative.",
          "citations": [
            {
              "id": null,
              "title": "Diverse Tumorigenesis Associated With Aberrant Development in Mice Overexpressing Hepatocyte Growth Factor/Scatter Factor",
              "year": 1997
            },
            {
              "id": null,
              "title": "Hepatocyte Growth Factor Promotes Hepatocarcinogenesis Through C-Met Autocrine Activation and Enhanced Angiogenesis in Transgenic Mice Treated
With Diethylnitrosamine",
              "year": 2002
            }
          ]
        },
        {
          "turn": "t2",
          "field": "evidence.inferred",
          "from": true,
          "to": false,
          "applied": true,
          "reason": "Now supported by cited transgenic in vivo oncogenicity data rather than pure inference.",
          "citations": [
            {
              "id": null,
              "title": "Diverse Tumorigenesis Associated With Aberrant Development in Mice Overexpressing Hepatocyte Growth Factor/Scatter Factor",
              "year": 1997
            }
          ]
        },
        {
          "turn": "t2",
          "field": "notes",
          "from": "No direct Dihexa carcinogenicity study; risk inferred because HGF/c-Met activation drives tumor proliferation, angiogenesis and metastasis. A key
unresolved safety concern for a Met-potentiating agent.",
          "to": "Transgenic HGF/SF overexpression causes diverse tumors, metastatic melanoma and accelerated hepatocarcinogenesis, establishing oncogenicity of sustained
pathway activation (E3). Counterweight: HGF can be tumor-suppressive in early hepatocarcinogenesis and HGF plasmid gene therapy (AMG0001/VM202) showed no cancer signal in
limb-ischemia trials. Risk is context-dependent (constitutive/autocrine activation and existing tumors are the danger); transient positive modulation may differ. No
Dihexa- or fosgonimeton-specific carcinogenicity bioassay is published.",
          "applied": true,
          "reason": "Incorporate both oncogenic and counterbalancing clinical/transgenic evidence and the constitutive-vs-transient distinction.",
          "citations": [
            {
              "id": null,
              "title": "Combined Analysis of Clinical Data on HGF Gene Therapy to Treat Critical Limb Ischemia in Japan",
              "year": 2020
            }
          ]
        }
      ]
    },
    {
      "id": "e30",
      "source": "dihexa",
      "target": "no_human_data",
      "type": "adverse_effect",
      "sign": 0,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "evidence-gap statement",
        "citations": [],
        "inferred": true
      },
      "tier": "secondary",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Confirms catalog 'no human safety data' claim. Dihexa is preclinical; the clinical-stage HGF/MET modulator fosgonimeton (ATH-1017) is a distinct compound.",
      "_tier0": "primary"
    },
    {
      "id": "e31",
      "source": "dihexa",
      "target": "irap",
      "type": "inhibits_enzyme",
      "sign": -1,
      "quant": null,
      "selectivity": {
        "fold": null,
        "vs": "c-Met pathway",
        "note": "AngIV-class ligands inhibit IRAP competitively (AngIV IC50 ~32 nM binding), but Dihexa-specific IRAP inhibition is unproven"
      },
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "n/a",
        "system": "hypothesized from AngIV parent scaffold",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.3,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Parent-scaffold branch retained at low confidence. Dihexa itself has never been formally assayed for IRAP binding/inhibition. Three arguments against IRAP
relevance: (1) the analog norleual is bioactive in IRAP-negative HEK293 cells and inhibits HGF/c-Met at ~3 pM; (2) Dihexa is truncated to the Tyr-Ile core, removing the
His-Pro-Phe residues important for IRAP binding; (3) neuron-specific IRAP knockout IMPAIRS memory (opposite of an IRAP-inhibition procognitive mechanism). No published
in-silico docking of Dihexa to IRAP, HGF or c-Met exists.",
      "_rev": [
        {
          "turn": "t2",
          "field": "notes",
          "from": "Parent-scaffold branch. Established for AngIV/AT4 ligands (Albiston 2001; Lew 2003), but norleual data and HGF-dependence of Dihexa effects argue the
procognitive action is HGF/c-Met- rather than IRAP-mediated.",
          "to": "Parent-scaffold branch retained at low confidence. Dihexa itself has never been formally assayed for IRAP binding/inhibition. Three arguments against
IRAP relevance: (1) the analog norleual is bioactive in IRAP-negative HEK293 cells and inhibits HGF/c-Met at ~3 pM; (2) Dihexa is truncated to the Tyr-Ile core, removing
the His-Pro-Phe residues important for IRAP binding; (3) neuron-specific IRAP knockout IMPAIRS memory (opposite of an IRAP-inhibition procognitive mechanism). No
published in-silico docking of Dihexa to IRAP, HGF or c-Met exists.",
          "applied": true,
          "reason": "Second-pass evidence further weakens IRAP as Dihexa's operative target and documents absence of binding/docking data.",
          "citations": [
            {
              "id": "PMID:38489193",
              "title": "Effects of an Angiotensin IV Analog on 3-Nitropropionic Acid-Induced Huntington's Disease-Like Symptoms in Rats",
              "year": 2024
            }
          ]
        }
      ]
    },
    {
      "id": "e32",
      "source": "irap",
      "target": "neuropeptides",
      "type": "increases_level",
      "sign": 1,
      "quant": {
        "metric": "IRAP-binding IC50 (AngIV, parent)",
        "value": "32",
        "unit": "nM",
        "assay": "125I-Nle1-AngIV competition, IRAP-HEK293T",
        "species": "human"
      },
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human",
        "system": "recombinant IRAP",
        "citations": [
          {
            "id": "PMID:11707427",
            "title": "Evidence That the Angiotensin IV (AT(4)) Receptor Is the Enzyme Insulin-Regulated Aminopeptidase",
            "year": 2001
          },
          {
            "id": "PMID:12871575",
            "title": "Angiotensin AT4 Ligands Are Potent, Competitive Inhibitors of Insulin Regulated Aminopeptidase (IRAP)",
            "year": 2003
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
      "notes": "IRAP inhibition extends half-life of oxytocin, vasopressin, somatostatin, CCK-8 (mechanism valid for AngIV-class ligands generally)."
    },
    {
      "id": "e33",
      "source": "neuropeptides",
      "target": "spatial_memory",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E6",
        "species": "rodent",
        "system": "parent-scaffold cognitive pathway",
        "citations": [],
        "inferred": true
      },
      "tier": "minor",
      "salience": 0.25,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Hypothesized contribution of preserved neuropeptides to cognition; not demonstrated for Dihexa specifically."
    },
    {
      "id": "e34",
      "source": "creb",
      "target": "dendritic_arbor",
      "type": "expression_up",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": "CREB-CRTC1",
      "evidence": {
        "grade": "E4",
        "species": "rodent",
        "system": "neurons",
        "citations": [
          {
            "id": null,
            "title": "Distinct intracellular signaling mediates C-MET regulation of dendritic growth and synaptogenesis",
            "year": 2016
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
      "notes": "CREB-dependent transcription supports HGF-driven dendritic growth."
    },
    {
      "id": "p1",
      "source": "met_dimer",
      "target": "pn_nmdar",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal slices/dissociated neurons",
        "citations": [
          {
            "id": null,
            "title": "Hepatocyte Growth Factor as an Enhancer of Nmda Currents and Synaptic Plasticity in the Hippocampus",
            "year": 2004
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
      "notes": "HGF/c-Met augments NMDA receptor-mediated currents; class-level evidence, Dihexa-specific NMDA measurement not published.",
      "_p2": "t2"
    },
    {
      "id": "p2",
      "source": "pn_nmdar",
      "target": "ltp",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal CA1 slices",
        "citations": [
          {
            "id": null,
            "title": "Hepatocyte Growth Factor as an Enhancer of Nmda Currents and Synaptic Plasticity in the Hippocampus",
            "year": 2004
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
      "notes": "HGF enhances LTP (not LTD) via NMDA receptor potentiation.",
      "_p2": "t2"
    },
    {
      "id": "p3",
      "source": "met_dimer",
      "target": "pn_glun2b",
      "type": "expression_up",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal neurons",
        "citations": [
          {
            "id": null,
            "title": "The Receptor Tyrosine Kinase Met and Its Ligand Hepatocyte Growth Factor Are Clustered at Excitatory Synapses and Can Enhance Clustering of Synaptic
Proteins",
            "year": 2006
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.6,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "HGF increases expression/cluster size of NR2B, GluR1, CaMKII and PSD-95 clustering. Note: HGF overexpression increased NR2B/NR2A protein but did NOT
change total synaptophysin/PSD-95 or BDNF mRNA (regulation is of clustering/subset, not global).",
      "_p2": "t2",
      "_tier0": "secondary"
    },
    {
      "id": "p4",
      "source": "pn_glun2b",
      "target": "pn_nmdar",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal neurons",
        "citations": [
          {
            "id": null,
            "title": "The Receptor Tyrosine Kinase Met and Its Ligand Hepatocyte Growth Factor Are Clustered at Excitatory Synapses and Can Enhance Clustering of Synaptic
Proteins",
            "year": 2006
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.45,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "NR2B subunit expression/clustering composes functional synaptic NMDA receptors.",
      "_p2": "t2"
    },
    {
      "id": "p5",
      "source": "met_dimer",
      "target": "pn_glutamate",
      "type": "increases_level",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampal neurons",
        "citations": [
          {
            "id": null,
            "title": "Hepatocyte Growth Factor Promotes the Number of PSD-95 Clusters in Young Hippocampal Neurons",
            "year": 2007
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.45,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "HGF promotes PSD-95 clustering and depolarization-evoked glutamate release.",
      "_p2": "t2"
    },
    {
      "id": "p6",
      "source": "pn_glutamate",
      "target": "pn_nmdar",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "rat",
        "system": "hippocampus",
        "citations": [
          {
            "id": null,
            "title": "Hepatocyte Growth Factor as an Enhancer of Nmda Currents and Synaptic Plasticity in the Hippocampus",
            "year": 2004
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
      "notes": "Glutamatergic drive converges on potentiated NMDA receptors.",
      "_p2": "t2"
    },
    {
      "id": "p7",
      "source": "da_neurons",
      "target": "pn_dopamine",
      "type": "increases_level",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "embryonic mesencephalic cultures",
        "citations": [
          {
            "id": null,
            "title": "Neurotrophic Effect of Hepatocyte Growth Factor on Central Nervous System Neurons in Vitro",
            "year": 1996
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
      "notes": "HGF increases TH-positive neuron number and dopamine uptake. Class/HGF-level evidence; Dihexa-specific dopamine data absent.",
      "_p2": "t2"
    },
    {
      "id": "p8",
      "source": "hippocampal_neurons",
      "target": "pn_anxiolytic",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "ICV HGF; elevated plus maze/light-dark",
        "citations": [
          {
            "id": null,
            "title": "Anxiolytic Effect of Hepatocyte Growth Factor Infused Into Rat Brain",
            "year": 2005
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
      "notes": "Evidence is for ICV HGF (anxiolytic) and HGF antisense (anxiogenic); Dihexa effect is inferred from pathway potentiation, not directly tested.",
      "_p2": "t2"
    },
    {
      "id": "p9",
      "source": "hippocampal_neurons",
      "target": "pn_antidepressant",
      "type": "causes",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "non-inflamed / healthy brain, neuronal HGF arm",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat/human",
        "system": "HGF antisense forced swim (rat); hippocampal HGF/MET methylation & expression (human)",
        "citations": [
          {
            "id": null,
            "title": "Administration of Antisense DNA for Hepatocyte Growth Factor Causes an Depressive and Anxiogenic Response in Rats",
            "year": 2007
          },
          {
            "id": null,
            "title": "Longitudinal DNA Methylation Changes at MET May Alter HGF/c-MET Signalling in Adolescents at Risk for Depression",
            "year": 2019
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
      "notes": "HGF deficiency is pro-depressive; low HGF/MET associates with human depression; serum HGF predicts antidepressant response. Antidepressant-like action of
Dihexa is inferred (neuronal arm).",
      "_p2": "t2",
      "_rev": [
        {
          "turn": "t4",
          "field": "condition",
          "from": null,
          "to": {
            "applies_when": "non-inflamed / healthy brain, neuronal HGF arm",
            "route": null,
            "dose_threshold": null
          },
          "applied": true,
          "reason": "Make the antidepressant-like neuronal arm condition-disjoint from the pro-depressive microglial arm (p11), which applies only in inflamed/diabetic
brain. Prevents an unqualified sign conflict on mood phenotype.",
          "citations": [
            {
              "id": null,
              "title": "Administration of Antisense DNA for Hepatocyte Growth Factor Causes an Depressive and Anxiogenic Response in Rats",
              "year": 2007
            }
          ]
        }
      ]
    },
    {
      "id": "p10",
      "source": "met_dimer",
      "target": "pn_microglia",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "neuroinflammatory / diabetic / TBI context",
        "route": null,
        "dose_threshold": null
      },
      "via": "Src/Btk/NF-kB",
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "diabetic hippocampus; TBI",
        "citations": [
          {
            "id": null,
            "title": "KLK8/HGF/Met Signaling Pathway Mediates Diabetes-Associated Hippocampal Neuroinflammation in Male Mice",
            "year": 2024
          },
          {
            "id": null,
            "title": "Met/HGFR Triggers Detrimental Reactive Microglia in TBI",
            "year": 2022
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.45,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Context-dependent pro-inflammatory arm; opposite of the neuronal neuroprotective arm. Disjoint condition from protective edges.",
      "_p2": "t2"
    },
    {
      "id": "p11",
      "source": "pn_microglia",
      "target": "pn_depression_worsen",
      "type": "worsens",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "inflamed/diabetic brain",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "mouse",
        "system": "diabetes-associated depression model",
        "citations": [
          {
            "id": null,
            "title": "KLK8/HGF/Met Signaling Pathway Mediates Diabetes-Associated Hippocampal Neuroinflammation in Male Mice",
            "year": 2024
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
      "notes": "Microglial Met activation drives neuroinflammation-associated depression-like behavior; Met inhibitor is protective in this context.",
      "_p2": "t2"
    },
    {
      "id": "p12",
      "source": "met_dimer",
      "target": "pn_met_downreg",
      "type": "causes",
      "sign": -1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "supra-optimal or chronic HGF/c-Met activation",
        "route": null,
        "dose_threshold": "disproportionately high HGF"
      },
      "via": "Y1003/Cbl ubiquitination; PKC-Ser985; GAB1 degradation",
      "evidence": {
        "grade": "E4",
        "species": "human/cell lines",
        "system": "receptor trafficking assays",
        "citations": [
          {
            "id": null,
            "title": "Disproportionately High Levels of HGF Induce the Degradation of the C-Met Receptor Through the Proteasomal Degradation Pathway",
            "year": 2018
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
      "notes": "Inverted-U dose-response and tolerance mechanism; high/chronic stimulation reduces responsiveness to subsequent optimal dosing.",
      "_p2": "t2"
    },
    {
      "id": "p13",
      "source": "pn_met_downreg",
      "target": "met",
      "type": "upstream_inhibits",
      "sign": -1,
      "quant": null,
      "selectivity": null,
      "condition": null,
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human/cell lines",
        "system": "receptor degradation assays",
        "citations": [
          {
            "id": null,
            "title": "Disproportionately High Levels of HGF Induce the Degradation of the C-Met Receptor Through the Proteasomal Degradation Pathway",
            "year": 2018
          },
          {
            "id": null,
            "title": "The Endophilin-Cin85-CBL Complex Mediates Ligand-Dependent Downregulation of C-Met",
            "year": 2002
          }
        ],
        "inferred": false
      },
      "tier": "secondary",
      "salience": 0.5,
      "collapsed": false,
      "hidden_members": [],
      "feedback": true,
      "blend_emergent": false,
      "notes": "Negative feedback loop: ligand-induced Cbl downregulation depletes available c-Met.",
      "_p2": "t2"
    },
    {
      "id": "p14",
      "source": "met_dimer",
      "target": "pn_hlc_diff",
      "type": "upstream_activates",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "human pluripotent stem cell hepatic differentiation protocols",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E4",
        "species": "human",
        "system": "human pluripotent/induced pluripotent stem cells",
        "citations": [
          {
            "id": "PMID:27532814",
            "title": "Small-Molecule-Directed Hepatocyte-Like Cell Differentiation of Human Pluripotent Stem Cells",
            "year": 2016
          },
          {
            "id": "PMID:35410439",
            "title": "Efficiently Generate Functional Hepatic Cells From Human Pluripotent Stem Cells by Complete Small-Molecule Strategy",
            "year": 2022
          }
        ],
        "inferred": false
      },
      "tier": "minor",
      "salience": 0.45,
      "collapsed": false,
      "hidden_members": [],
      "feedback": false,
      "blend_emergent": false,
      "notes": "Dihexa (N-hexanoic-Tyr-Ile-6-aminohexanoic amide) replaces recombinant HGF to induce hepatic specification in human iPSCs; corroborated by its use as an
HGF mimetic in human liver-organoid maturation (Harrison 2023). Key value: demonstrates functional c-Met agonism in human cells, strengthening the otherwise rodent-only
pathway evidence.",
      "_p2": "t3"
    },
    {
      "id": "p15",
      "source": "met_dimer",
      "target": "pn_nerve_repair",
      "type": "treats",
      "sign": 1,
      "quant": null,
      "selectivity": null,
      "condition": {
        "applies_when": "co-administered with MSC and/or G-CSF after nerve transection-repair",
        "route": null,
        "dose_threshold": null
      },
      "via": null,
      "evidence": {
        "grade": "E3",
        "species": "rat",
        "system": "sciatic nerve transection-repair model",
        "citations": [
          {
            "id": "PMID:34703584",
            "title": "Stem cell, Granulocyte-Colony Stimulating Factor and/or Dihexa to promote limb function recovery in a rat sciatic nerve damage-repair model:
Experimental animal studies",
            "year": 2021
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
      "notes": "Combination-therapy design precludes attributing the effect to Dihexa alone; graded E3 but flagged as low confidence. New investigational indication not
previously in the graph.",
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
      "Catalog calls Dihexa an 'Angiotensin-IV-derived hexapeptide' — INCORRECT. Dihexa (N-hexanoic-Tyr-Ile-(6)-aminohexanoic amide) is a metabolically stabilized small
molecule derived from the three N-terminal residues (Nle-Tyr-Ile core) of Nle1-AngIV, retaining only a Tyr-Ile dipeptide core with hexanoyl and 6-aminohexanoic acid caps;
it is not a hexapeptide.",
      "Catalog claim 'potentiates HGF/c-Met signaling orders of magnitude beyond ANG-IV' — SUPPORTED in direction/magnitude: Dihexa binds HGF, promotes HGF dimerization
and induces Met phosphorylation at subthreshold HGF, with spinogenesis/synaptogenesis at picomolar concentrations.",
      "Catalog claim 'synaptogenesis and memory enhancement in rodents' — CONFIRMED (E3): Morris water maze reversal of scopolamine/aged-rat deficits with hippocampal
synaptogenesis.",
      "Catalog claim 'no human safety data' — CONFIRMED: Dihexa itself remains preclinical. Note that a structurally distinct HGF/MET positive modulator, fosgonimeton
(ATH-1017), has advanced to clinical trials, but it is not Dihexa."
    ]
  },
  "warnings": [
    "Dihexa's precise mechanism (HGF binding/dimerization vs. IRAP inhibition vs. direct c-Met interaction) is debated; the strongest evidence supports an HGF-dependent,
c-Met-potentiating mechanism (HGF antagonist 6-AH abolishes activity). The IRAP branch is retained only as a low-confidence, hypothesized parent-scaffold contribution.",
    "No exact published Kd/EC50 for Dihexa–HGF binding was retrieved; potency is described qualitatively as 'high affinity' with functional effects at picomolar
concentrations. The 1 μM value is the optimal protective concentration in the zebrafish hair-cell assay, not a binding constant.",
    "primary_id (PubChem/ChEBI CURIE) for Dihexa was not verified against a retrieved source and is left null to avoid fabricating an identifier.",
    "Oncogenic/pro-angiogenic risk (edge e29) is inferred from the well-established role of HGF/c-Met activation in tumor growth and angiogenesis; no direct
carcinogenicity study of Dihexa was found. This is the principal theoretical safety liability of a Met-potentiating agent.",
    "Several downstream signaling and cell-type edges (PI3K/Akt/mTOR, ERK, Cdc42, cortical/dopaminergic neurons) are extrapolated from HGF/c-Met biology (E4) rather than
Dihexa-specific experiments; they are graded accordingly and marked medium/low confidence where applicable.",
    "Parkinson's disease and ototoxicity indications are preclinical/hypothesized (E3 animal or extrapolated); no clinical evidence exists."
  ],
  "pass2": {
    "turns": [
      {
        "turn": "t2",
        "name": "audit",
        "article_id": "<id>",
        "truncated": false,
        "summary": "Dihexa's layer-6 expression effects were added (NR2B/GluA1/CaMKII/PSD-95 clustering) with the important caveat that total synaptic protein and BDNF
mRNA are unchanged — the \"HGF upstream of BDNF\" claim is unsupported by overexpression data.\nAdded the glutamatergic/NMDA axis as the principal neurotransmitter-level
action, plus an inferred dopaminergic arm; no serotonin/GABA/monoamine-enzyme data exist for Dihexa.\nAdded neuropsychiatric branches (anxiolytic, antidepressant-like)
plus the paradoxical context-dependent microglial neuroinflammatory/pro-depressive arm, and a c-Met desensitization/inverted-U tolerance feedback loop
(Cbl/Ser985/GAB1).\nUpgraded the oncogenicity edge e29 to E3 with transgenic data while noting counterbalancing tumor-suppressor and HGF-gene-therapy safety evidence;
strengthened the anti-IRAP note (norleual in IRAP-negative cells, no Dihexa IRAP assay, no docking studies).\nOverflow/negatives captured: Dihexa failed in a 3-NP
Huntington model, fosgonimeton (class exemplar) failed ACT-AD/LIFT-AD AD endpoints with injection-site AEs, and MSP/Ron and AT1 off-targets remain untested inferences.",
        "counts": {
          "add_nodes": 9,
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
        "summary": "Of the twelve papers, five are string-collision false hits (\"dihexa\" inside dihexadecanoyl/dihexyloxacarbocyanine chemical names) and two are
reviews — all rejected with no evidence transfer.\n\nPMID:25187433 (JPET 2014) is the foundational primary source and was promoted to anchor the Dihexa→HGF binding (e3)
and c-Met phosphorylation (e4) edges, replacing the weaker review citations previously used.\n\nPMID:34827486 added genuine transgenic-AD (APP/PS1) in vivo evidence,
upgrading the PI3K→AKT edge (e8) to E3 and strengthening the Alzheimer indication (e26).\n\nThree human iPSC papers (PMID:27532814, PMID:35410439, plus the retrieved
Harrison 2023 organoid protocol) establish the first human-cell confirmation of Dihexa functioning as an HGF/c-Met agonist (new node pn_hlc_diff, edge p14), partially
correcting the prior \"no human-derived mechanistic data\" framing.\n\nPMID:34703584 adds a new, confounded investigational use (peripheral nerve/limb recovery, node
pn_nerve_repair, edge p15, E3), flagged because Dihexa was co-administered with MSC/G-CSF.",
        "counts": {
          "add_nodes": 2,
          "add_edges": 2,
          "revise": 5,
          "retract": 0,
          "verdicts": 12
        }
      },
      {
        "turn": "t4",
        "name": "finalize",
        "article_id": "<id>",
        "truncated": false,
        "summary": "No citation or schema fixes were required — items 1–3 were reported clean, so no E1–E4 edge was downgraded or retracted for a missing
source.\n\nRe-tiered to an 11-edge primary spine (compound → HGF/c-Met → PI3K/AKT and Cdc42 → synaptogenesis/spinogenesis → hippocampal neurons → spatial memory →
Alzheimer's), all E3, with 21 secondary edges carrying the E4 signaling links, off-targets, adverse (oncogenicity), and the no-human-data placeholder.\n\nThe resulting
primary+secondary core spans 28 nodes and 32 edges (under the 40-node/60-edge limit); the 14 peripheral nodes (IRAP, neuropeptides, dopamine/glutamate/NR2B branches, mood
nodes, hepatic-differentiation, nerve-repair, Parkinson's, otoprotection) drop to minor.\n\nReconciled the two genuine contradictions by condition-separation rather than
deletion: Met activation vs. Cbl-mediated degradation (dose/time inverted-U), and the antidepressant/neuroprotective neuronal arm vs. the pro-depressive microglial arm
(neuronal vs. inflamed-brain context).",
        "counts": {
          "add_nodes": 0,
          "add_edges": 0,
          "revise": 2,
          "retract": 0,
          "verdicts": 0,
          "retier": {
            "primary": 11,
            "secondary": 21,
            "changed": 10,
            "unknown": 0
          },
          "reconciled": 2
        }
      }
    ],
    "verdicts": [
      {
        "pmid": "34827486",
        "used": true,
        "access": "excerpt_only",
        "reason": "Direct in vivo Dihexa study in APP/PS1 Alzheimer mice: restored Morris water maze memory via PI3K/AKT. Added as primary citation to the AD indication
(e26) and upgraded the PI3K→AKT edge (e8) to E3 with Dihexa-specific in vivo support. Also noted AngIV rise after Dihexa (searched_not_found).",
        "turn": "t3"
      },
      {
        "pmid": "34703584",
        "used": true,
        "access": "excerpt_only",
        "reason": "Direct Dihexa animal study introducing a new investigational use (peripheral nerve/limb-function recovery); added node pn_nerve_repair and edge p15 at
E3, flagged for MSC/G-CSF co-administration confound. Exact paper not retrieved; related BMSC+G-CSF sciatic-nerve papers returned instead.",
        "turn": "t3"
      },
      {
        "pmid": "25187433",
        "used": true,
        "access": "excerpt_only",
        "reason": "Foundational primary paper establishing high-affinity Dihexa–HGF binding, HGF dimerization and c-Met phosphorylation at subthreshold HGF with augmented
cell scattering. Promoted to the anchoring citation for edges e3 and e4, replacing/augmenting prior review citations.",
        "turn": "t3"
      },
      {
        "pmid": "41490200",
        "used": false,
        "access": "excerpt_only",
        "reason": "Narrative review, not primary evidence; cannot establish edges. Its BDNF-enhancement claim conflicts with existing found-negative data and is not adopted.",
        "turn": "t3"
      },
      {
        "pmid": "15745423",
        "used": false,
        "access": "excerpt_only",
        "reason": "'dihexa' here is dihexyloxacarbocyanine iodide (DiOC6), an ER-labeling fluorescent dye — an unrelated compound. No transfer.",
        "turn": "t3"
      },
      {
        "pmid": "18097939",
        "used": false,
        "access": "excerpt_only",
        "reason": "'diHexa(NC-NC)' denotes a dimeric DOTA-α-MSH radiopeptide scaffold, unrelated to PNB-0408. No transfer.",
        "turn": "t3"
      },
      {
        "pmid": "24914896",
        "used": false,
        "access": "excerpt_only",
        "reason": "'dihexa' is a fragment of dihexadecanoyl phospholipid names (DPPE/DPPG); unrelated membrane-chemistry study. No transfer.",
        "turn": "t3"
      },
      {
        "pmid": "27532814",
        "used": true,
        "access": "excerpt_only",
        "reason": "Uses Dihexa explicitly as an HGF agonist to differentiate human pluripotent stem cells into hepatocyte-like cells — human-cell functional confirmation
of c-Met agonism. Added node pn_hlc_diff and edge p14 (E4, human). Corroborated by retrieved Harrison 2023 organoid protocol.",
        "turn": "t3"
      },
      {
        "pmid": "1514645",
        "used": false,
        "access": "excerpt_only",
        "reason": "'dihexa' is part of 1,2-dihexadecyl-sn-glycero-3-phosphocholine (a DPPC ether analogue); unrelated surfactant-clearance study. No transfer.",
        "turn": "t3"
      },
      {
        "pmid": "35410439",
        "used": true,
        "access": "retrieved",
        "reason": "Retrieved: Vitamin C + Dihexa + Forskolin (VDF) cocktail substitutes growth factors for hepatic specification of human pluripotent stem cells. Supports
edge p14 (human c-Met agonism); confound noted that Dihexa acts within a three-compound cocktail.",
        "turn": "t3"
      },
      {
        "pmid": "25332729",
        "used": false,
        "access": "title_only",
        "reason": "Lipid-membrane filter fabrication; 'dihexa' refers to a dihexadecyl-type polymerizable lipid, unrelated to PNB-0408. No transfer.",
        "turn": "t3"
      },
      {
        "pmid": "29733881",
        "used": false,
        "access": "title_only",
        "reason": "Systematic review of AngIV/Ang(1-7) cognition studies — secondary source, not primary evidence; no new edge established.",
        "turn": "t3"
      }
    ],
    "searched_not_found": [
      {
        "topic": "Dihexa direct quantitative expression assays (PSD-95, synapsin, BDNF by Western blot/qPCR)",
        "detail": "Searched primary Dihexa/AngIV-analog papers (McCoy 2013, Benoist 2011, Wright/Harding reviews). Synaptic-marker data are immunofluorescence
colocalization confirming functional synapses, not quantitative expression. No Dihexa-specific WB/qPCR of PSD-95, synapsin or BDNF found.",
        "turn": "t2"
      },
      {
        "topic": "HGF 'upstream of BDNF' claim",
        "detail": "Asserted in Moebius/Church 2023, but HGF-overexpressing transgenic mice showed NO change in NGF, BDNF, GDNF or VEGF mRNA; HGF and BDNF act additively
on MAPK/CREB. Found-negative: no direct Dihexa->BDNF upregulation demonstrated. Intentionally not drawn as an edge.",
        "turn": "t2"
      },
      {
        "topic": "Russian/Eastern European peptide-bioregulator literature on Dihexa",
        "detail": "Searched for Dihexa in Bulletin of Experimental Biology and Medicine, Advances in Gerontology, Neuroscience and Behavioral Physiology. No Dihexa
publications found; only mechanistically unrelated peptide products (Cerebrolysin, Cortexin) identified. These do not share the HGF/c-Met mechanism.",
        "turn": "t2"
      },
      {
        "topic": "Dihexa off-target selectivity panel (GPCRs, hERG, monoamine/muscarinic/adrenergic receptors, transporters, channels)",
        "detail": "No broad safety-pharmacology or binding-panel data published for Dihexa. AT1/AT2 residual affinity (plausible from AngIV scaffold), aminopeptidase N,
and MSP/Ron modulation are untested for Dihexa (added only as E6 overflow inferences).",
        "turn": "t2"
      },
      {
        "topic": "In-silico docking of Dihexa",
        "detail": "No molecular-docking or MD studies of Dihexa binding to IRAP, HGF, c-Met or any target found, despite extensive docking literature for other AngIV/IRAP
ligands.",
        "turn": "t2"
      },
      {
        "topic": "Dihexa effects on monoamine synthesis/degradation enzymes (ChAT, TH, GAD, MAO, AChE) and on serotonin/GABA systems",
        "detail": "No Dihexa-specific data. ACh potentiation and striatal dopamine release are documented only for parent AngIV, not Dihexa.",
        "turn": "t2"
      },
      {
        "topic": "Dihexa sleep, motor side effects (akathisia, EPS, dyskinesia), compulsivity, anhedonia",
        "detail": "No direct behavioral studies found for any of these domains. HGF/c-Met is expressed in choroid plexus/pineal/pons (circadian-relevant regions) but no
sleep data exist. All neuropsychiatric edges added are inferred (E6) or HGF-class (E3).",
        "turn": "t2"
      },
      {
        "topic": "Dihexa human trials, pharmacovigilance, case reports, toxicology",
        "detail": "No IND, no human PK/safety/efficacy, no formal GLP toxicology, genotoxicity or carcinogenicity data for Dihexa. No poison-center or published case
reports from nootropic/research-chemical self-use were located. Vendor/forum claims found but none at a citable medical-literature level (would be E0 only).",
        "turn": "t2"
      },
      {
        "topic": "Dihexa efficacy in Huntington's disease",
        "detail": "Found-negative (E3): PNB-0408/Dihexa did NOT protect rats from 3-nitropropionic-acid-induced motor or cognitive deficits (Wells 2024, PMID:38489193).
Captured as overflow edge to a Huntington indication node with sign 0.",
        "turn": "t2"
      },
      {
        "topic": "Correction to prior 'no human-derived mechanistic data' framing",
        "detail": "Partial correction: no human in vivo/clinical data still exist, BUT human pluripotent stem-cell studies (PMID:27532814; PMID:35410439; Harrison 2023
organoid protocol) use Dihexa as a functional HGF/c-Met agonist to drive hepatic differentiation. This is E4 human-cell pharmacology confirming c-Met agonism in human
tissue — the only human-derived mechanistic evidence located. It does not constitute human safety/efficacy data.",
        "turn": "t3"
      },
      {
        "topic": "Dihexa metabolism to / modulation of endogenous AngIV levels",
        "detail": "PMID:34827486 reports brain/tissue AngIV increased after Dihexa administration in APP/PS1 mice. Excerpt-level only; mechanism (reduced AngIV catabolism
vs. metabolic conversion) is unclear, so no metabolite/level edge was drawn. Flagged for future verification against full text.",
        "turn": "t3"
      },
      {
        "topic": "Isolated Dihexa effect on peripheral nerve regeneration",
        "detail": "Only one study (PMID:34703584) tested Dihexa in nerve repair, and it was co-administered with MSC and/or G-CSF. No study isolates Dihexa monotherapy
for peripheral nerve regeneration; edge p15 is therefore flagged confounded/low-confidence.",
        "turn": "t3"
      },
      {
        "topic": "Disambiguation of false 'dihexa' hits",
        "detail": "Five retrieved papers use 'dihexa' as a string fragment of unrelated chemicals, NOT the compound PNB-0408: PMID:15745423 (dihexyloxacarbocyanine/DiOC6
ER dye), PMID:18097939 (diHexa(NC-NC) MSH radiopeptide), PMID:24914896 and PMID:1514645 (dihexadecanoyl/dihexadecyl phospholipids), PMID:25332729 (dihexadecyl-type
polymerizable lipid). All rejected — no transfer of evidence.",
        "turn": "t3"
      },
      {
        "topic": "Primary-evidence value of review articles in the set",
        "detail": "PMID:41490200 (orthopaedic therapeutic-peptides review) and PMID:29733881 (AngIV/Ang(1-7) cognition systematic review) are reviews, not primary
studies; per grading rules they do not establish edges. The PMID:41490200 claim that dihexa 'enhances BDNF' is a review assertion and remains contradicted by the
found-negative that HGF overexpression does not raise BDNF mRNA.",
        "turn": "t3"
      }
    ],
    "conflicts": [],
    "unresolved": [],
    "reconciled": [
      {
        "edges": [
          "e4",
          "e5",
          "p12",
          "p13"
        ],
        "resolution": "c-Met activation vs. desensitization are not contradictory but dose/time-disjoint: e4/e5 (positive) describe transient receptor activation at
subthreshold-to-optimal HGF (condition.applies_when = 'subthreshold endogenous HGF present'); p12/p13 (negative) describe Cbl/Ser985/GAB1-mediated internalization and
proteasomal degradation of c-Met under supra-optimal or chronic stimulation (condition.applies_when = 'supra-optimal or chronic HGF/c-Met activation'). Both retained; p13
kept as feedback:true. No sign change required — this is the mechanistic inverted-U.",
        "turn": "t4"
      },
      {
        "edges": [
          "p9",
          "e16",
          "p10",
          "p11"
        ],
        "resolution": "Mood/neuroprotection paradox resolved by cellular context: the neuronal HGF arm (p9 antidepressant-like; e16 neuroprotective) now carries
condition.applies_when scoping it to non-inflamed/healthy brain, while the microglial arm (p10 → p11, pro-inflammatory and pro-depressive) is already scoped to
inflamed/diabetic/TBI context. The opposite mood/outcome signs are thus condition-disjoint rather than conflicting; both arms retained.",
        "turn": "t4"
      }
    ]
  },
  "akathisia": {
    "akathisia_version": "2.1",
    "compound": "Dihexa (PNB-0408)",
    "eps_inventory": [
      {
        "condition": "Akathisia (acute, tardive, withdrawal, chronic/persistent)",
        "what_is_documented": "No source links Dihexa or any angiotensin IV analog to akathisia in any form. General akathisia pathophysiology is attributed to
dopaminergic–noradrenergic imbalance in the basal ganglia and D2 blockade, with serotonergic, cholinergic, GABAergic and noradrenergic contributions; none of the
implicated causative drug classes overlaps Dihexa's mechanism. Any connection to Dihexa is purely inferential through shared downstream nodes (striatal dopamine, NMDAR).",
        "states": [
          "acute",
          "tardive",
          "withdrawal",
          "chronic_persistent"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": "PMID:34337722",
            "title": "Pathophysiology and Management of Akathisia 70 Years After the Introduction of the Chlorpromazine, the First Antipsychotic",
            "year": 2021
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
        "condition": "Tardive dyskinesia / neuroleptic-induced orofacial dyskinesia",
        "what_is_documented": "NMDA receptor signalling (including GluN2A/GluN2B subunits) and maladaptive cortico-striatal synaptic plasticity are implicated in TD
pathophysiology; NMDA-receptor antagonism reduces vacuous chewing movements in rodents, and D3 receptor upregulation correlates with TD in primates. Dihexa's graph
includes c-Met–driven NMDAR activation and synaptic/spine remodeling, so a mechanistic intersection exists, but no source tests Dihexa in any TD model, and direction is
unknown.",
        "states": [
          "tardive",
          "chronic_persistent"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": "PMID:16518645",
            "title": "Effects of N-Methyl-D-Aspartate Receptor Antagonism on Neuroleptic-Induced Orofacial Dyskinesias",
            "year": 2006
          },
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
        "condition": "Tourette syndrome / tics (striatal GABAergic circuit)",
        "what_is_documented": "MET is a susceptibility gene in Tourette syndrome and autism; conditional Met deletion in the ventral telencephalon selectively increases
striatal GABAergic interneurons in lateral sensorimotor striatum and delays procedural learning, linking Met signalling to basal-ganglia motor circuit assembly. This is a
loss-of-function developmental finding, not an effect of pharmacologic c-Met activation in the adult.",
        "states": [],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:21195751",
            "title": "Genetic Disruption of Met Signaling Impairs GABAergic Striatal Development and Cognition",
            "year": 2011
          }
        ],
        "inferred": false
      },
      {
        "condition": "Drug-induced parkinsonism",
        "what_is_documented": "HGF/c-Met activation is neurotrophic and neuroprotective for midbrain dopaminergic neurons (increased TH-positive neurons, enhanced
dopamine uptake, regeneration in MPP+/PD models), and angiotensin IV analogs including Dihexa improved motor function in animal models of PD and HD. These point toward a
protective/pro-motor direction, the opposite of a drug-induced parkinsonism signal; no causative EPS signal is reported.",
        "states": [],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:8833090",
            "title": "Neurotrophic Effect of Hepatocyte Growth Factor on Central Nervous System Neurons in Vitro",
            "year": 1996
          },
          {
            "id": "PMID:25455861",
            "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
            "year": 2015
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
            "finding": "No located source reports acute akathisia or any acute extrapyramidal reaction with Dihexa or angiotensin IV analogs. Dihexa has no verified human
safety or efficacy data of any kind.",
            "context": {
              "population": "",
              "scale": "",
              "latency": "",
              "reversibility": "",
              "phenomenology": ""
            },
            "grade": "E6",
            "citations": [
              {
                "id": "PMID:25455861",
                "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
                "year": 2015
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
            "finding": "No Dihexa-specific tardive data exist. Mechanistic intersection only: TD involves NMDAR-dependent maladaptive striatal/cortical synaptic
plasticity, and Dihexa's documented actions (c-Met-driven NMDAR activation, spinogenesis, LTP facilitation) act on the same substrate; direction untested (could be
aggravating via enhanced plasticity or neutral).",
            "context": {
              "population": "preclinical/mechanistic",
              "scale": "",
              "latency": "",
              "reversibility": "",
              "phenomenology": ""
            },
            "grade": "E6",
            "citations": [
              {
                "id": null,
                "title": "Tardive dyskinesia is caused by maladaptive synaptic plasticity: A hypothesis",
                "year": 2012
              },
              {
                "id": "PMID:16518645",
                "title": "Effects of N-Methyl-D-Aspartate Receptor Antagonism on Neuroleptic-Induced Orofacial Dyskinesias",
                "year": 2006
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
            "finding": "No source documents a withdrawal-emergent movement phenomenon on stopping Dihexa. Graph-level inference only: sustained c-Met activation causes
receptor internalization/desensitization (pn_met_downreg → met inhibition), which could in principle leave a transient trophic-support deficit on abrupt discontinuation;
this is untested and not a dopaminergic-hypersensitivity mechanism like classic withdrawal dyskinesia.",
            "context": {
              "population": "",
              "scale": "",
              "latency": "",
              "reversibility": "",
              "phenomenology": ""
            },
            "grade": "E6",
            "citations": [
              {
                "id": "PMID:30287",
                "title": "Withdrawal Syndromes Associated With Antipsychotic Drugs",
                "year": 1978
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
            "finding": "No located source addresses persistent (>3 month) movement effects of Dihexa, including persistence after discontinuation. Persistence of
drug-induced movement disorders is generally attributed to dopaminergic hypersensitivity and maladaptive synaptic plasticity, mechanisms not demonstrated for Dihexa.",
            "context": {
              "population": "",
              "scale": "",
              "latency": "",
              "reversibility": "",
              "phenomenology": ""
            },
            "grade": "E6",
            "citations": [
              {
                "id": null,
                "title": "Tardive dyskinesia is caused by maladaptive synaptic plasticity: A hypothesis",
                "year": 2012
              }
            ],
            "inferred": true
          }
        ]
      }
    },
    "mechanisms": [
      {
        "chain": "Dihexa binds HGF and augments c-Met activation, and angiotensin IV analogs of this class improved motor function in PD and Huntington's animal models —
an observed pro-motor/therapeutic direction, not an EPS-inducing one.",
        "node_ids": [
          "dihexa",
          "hgf",
          "met",
          "met_dimer",
          "neuroprotection",
          "motor_improve",
          "parkinsons"
        ],
        "states": [],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:25455861",
            "title": "The Development of Small Molecule Angiotensin IV Analogs to Treat Alzheimer's and Parkinson's Diseases",
            "year": 2015
          },
          {
            "id": "DOI:10.1002/mds.29542",
            "title": "Hyperkinetic Movement Disorders (Effects of a small molecule angiotensin IV analog on Huntington's disease animal model)",
            "year": 2023
          }
        ],
        "inferred": false
      },
      {
        "chain": "c-Met signalling is required for normal development of striatal GABAergic interneurons in the sensorimotor striatum, and MET is a susceptibility gene
for Tourette syndrome — tying the target to basal-ganglia motor circuitry, though via developmental loss-of-function rather than adult pharmacologic agonism.",
        "node_ids": [
          "met",
          "met_dimer"
        ],
        "states": [],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:21195751",
            "title": "Genetic Disruption of Met Signaling Impairs GABAergic Striatal Development and Cognition",
            "year": 2011
          }
        ],
        "inferred": false
      },
      {
        "chain": "c-Met dimerization is depicted as upstream-activating the NMDA receptor (GluN1/GluN2) and LTP; NMDAR signalling and GluN2A/GluN2B subunits are
implicated in tardive dyskinesia, so enhanced NMDAR tone from Dihexa is a plausible but untested dyskinesia-relevant node (direction unknown).",
        "node_ids": [
          "met_dimer",
          "pn_nmdar",
          "ltp"
        ],
        "states": [
          "tardive"
        ],
        "grade": "E6",
        "citations": [
          {
            "id": "PMID:16518645",
            "title": "Effects of N-Methyl-D-Aspartate Receptor Antagonism on Neuroleptic-Induced Orofacial Dyskinesias",
            "year": 2006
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
        "chain": "Angiotensin IV (the parent peptide class of Dihexa) dose-dependently increases striatal dopamine release (via IRAP/aminopeptidase N, a target distinct
from c-Met and not in the graph), and AngIV's pro-cognitive effects depend on D1–D4 dopamine receptors — a dopaminergic action relevant to akathisia/EPS circuitry, though
not demonstrated for Dihexa itself.",
        "node_ids": [
          "dihexa"
        ],
        "states": [],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:17169335",
            "title": "Involvement of Insulin-Regulated Aminopeptidase and/or Aminopeptidase N in the Angiotensin IV-induced Effect on Dopamine Release in the Striatum of
the Rat",
            "year": 2007
          },
          {
            "id": "PMID:19686774",
            "title": "Participation of D 1-4 Dopamine Receptors in the Pro-Cognitive Effects of Angiotensin IV and Des-Phe 6 Angiotensin IV",
            "year": 2010
          }
        ],
        "inferred": true
      },
      {
        "chain": "HGF/c-Met is neurotrophic and neuroprotective for midbrain dopaminergic neurons (more TH-positive neurons, enhanced dopamine uptake, regeneration in PD
models), suggesting the target axis would, if anything, protect against dopamine-deficiency motor syndromes such as drug-induced parkinsonism rather than cause them.",
        "node_ids": [
          "hgf",
          "met",
          "met_dimer",
          "pi3k",
          "akt",
          "neuroprotection"
        ],
        "states": [],
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:8833090",
            "title": "Neurotrophic Effect of Hepatocyte Growth Factor on Central Nervous System Neurons in Vitro",
            "year": 1996
          },
          {
            "id": null,
            "title": "The Case for a Novel Therapeutic Approach to Dementia: Small Molecule Hepatocyte Growth Factor (HGF/MET) Positive Modulators",
            "year": 2023
          }
        ],
        "inferred": false
      },
      {
        "chain": "Sustained c-Met activation drives receptor internalization/desensitization (pn_met_downreg inhibiting met); abrupt loss of this trophic signalling is a
graph-level candidate substrate for a withdrawal-type effect, but no source documents any motor withdrawal phenomenon for Dihexa.",
        "node_ids": [
          "met_dimer",
          "pn_met_downreg",
          "met"
        ],
        "states": [
          "withdrawal"
        ],
        "grade": "E6",
        "citations": [],
        "inferred": true
      }
    ],
    "biomarkers": [
      {
        "marker": "Striatal dopamine D3 receptor density",
        "measure": "[125I]7-OH-PIPAT autoradiographic binding in striatum/globus pallidus",
        "rationale": "D3 (not D2) upregulation correlated with tardive dyskinesia in antipsychotic-treated primates; a basal-ganglia receptor readout against which any
Dihexa dopaminergic effect could be benchmarked.",
        "grade": "E3",
        "citations": [
          {
            "id": null,
            "title": "Upregulation of dopamine D3, not D2, receptors correlates with tardive dyskinesia in a primate model",
            "year": 2014
          }
        ]
      },
      {
        "marker": "Striatal NMDA receptor subunits (GluN2A/NR2A, GluN2B/NR2B) and GRIN2A variants",
        "measure": "Receptor protein/mRNA quantification; GRIN2A genotyping",
        "rationale": "NMDAR subunit adaptation and GRIN2A polymorphism are associated with tardive dyskinesia; directly relevant because Dihexa's graph routes c-Met
activation into NMDAR signalling.",
        "grade": "E3",
        "citations": [
          {
            "id": "PMID:28790021",
            "title": "Deficient Striatal Adaptation in Aminergic and Glutamatergic Neurotransmission Is Associated With Tardive Dyskinesia in Non-Human Primates Exposed
to Antipsychotic Drugs",
            "year": 2017
          },
          {
            "id": null,
            "title": "CHRM2 and GRIN2A polymorphisms in tardive dyskinesia and cognitive impairments in Chinese Han schizophrenia",
            "year": 2026
          }
        ]
      },
      {
        "marker": "CSF / plasma HGF concentration",
        "measure": "Immunoassay of HGF in cerebrospinal fluid or plasma",
        "rationale": "HGF (the ligand Dihexa potentiates) is reported elevated in CSF of Parkinson's disease patients; a target-pathway biomarker that could index c-Met
axis engagement, though not validated for any movement-disorder outcome.",
        "grade": "E4",
        "citations": [
          {
            "id": null,
            "title": "Human Umbilical Cord Mesenchymal Stem Cells Infected with Adenovirus Expressing HGF Promote Regeneration of Damaged Neuron Cells in a Parkinson's
Disease Model",
            "year": 2014
          }
        ]
      }
    ],
    "human_reports": [],
    "open_questions": [
      {
        "question": "Does chronic c-Met activation by Dihexa, which feeds into NMDAR signalling and striatal/cortical synaptic plasticity, raise or lower the risk of
hyperkinetic movements (akathisia-like restlessness, dyskinesia), and in which direction?",
        "study_that_would_answer_it": "Chronic rodent dosing study with blinded motor phenotyping (locomotor/open-field restlessness, vacuous chewing movement and
AIMS-type scoring), with and without co-exposure to a dopamine receptor-blocking agent."
      },
      {
        "question": "Does abrupt discontinuation after sustained Dihexa/c-Met activation (with receptor desensitization) produce any withdrawal-emergent or persistent
motor syndrome?",
        "study_that_would_answer_it": "Discontinuation-design animal study measuring motor behavior and striatal c-Met/NMDAR/dopamine-receptor expression at serial time
points for ≥3 months after stopping chronic Dihexa."
      },
      {
        "question": "Given HGF/c-Met dopaminergic neuroprotection, could Dihexa prevent or attenuate drug-induced parkinsonism rather than cause extrapyramidal effects
(testable repurposing hypothesis)?",
        "study_that_would_answer_it": "Co-administration of Dihexa with a dopamine receptor-blocking agent or in an MPTP/6-OHDA model, with nigrostriatal TH
quantification and motor outcomes versus control."
      }
    ],
    "_article_id": "<id>",
    "_prompt": "AKATHISIA_PROMPT_V2_1.txt",
    "_asked_at": "2026-10-14T22:24:59.216Z",
    "_digest": {
      "nodes": 28,
      "edges": 29,
      "core_edges": 32,
      "eps_nodes": 1
    },
    "_summary": "Dihexa / PNB-0408 shows an empty record for any documented drug-induced movement disorder: no source links it (or any angiotensin IV analog) to
akathisia, tardive, withdrawal, or persistent syndromes, and it has no human data of any kind [PMID:25455861].\n\nWhere its targets touch motor pathways the documented
direction is protective or pro-motor — HGF/c-Met is dopaminergic-neurotrophic and AngIV analogs improved motor function in PD/HD models — not EPS-inducing
[PMID:8833090][DOI:10.1002/mds.29542].\n\nThe only akathisia/EPS links are inferential through shared downstream nodes (striatal dopamine, NMDAR, striatal GABAergic
circuitry); every such connection is untested for Dihexa and flagged inferred, making a controlled discontinuation/motor-phenotyping study the key next step.\n\nWould it
help to explore the preclinical safety and off-target pharmacology dossier for Dihexa (e.g., IRAP vs c-Met selectivity and any CNS behavioral toxicology) to further scope
its movement-disorder risk profile?"
  }
}

## Historical v2 selections (challenge, not ground truth)

{
  "file": "pathways/rank/ratings-v2/ratings-04a.json",
  "rating": {
    "id": "dihexa",
    "st": {
      "acute": {
        "anti": [
          {
            "s": "mech",
            "i": 4,
            "prov": "inferred",
            "why": "HGF/c-Met axis 'would, if anything, protect against dopamine-deficiency motor syndromes' (inferred)"
          },
          {
            "s": "mech",
            "i": 0,
            "prov": "class",
            "why": "'AngIV analogs of this class improved motor function' in PD/HD models - pro-motor, not EPS-inducing"
          }
        ],
        "pro": [],
        "ten": null
      },
      "tardive": {
        "anti": [],
        "pro": [],
        "ten": "c-Met-driven NMDAR tone is 'plausible but untested...direction unknown'; cross-record: sibling Crocin is a functional NMDA antagonist - opposite-direction
at the shared node."
      },
      "withdrawal": {
        "anti": [],
        "pro": [],
        "ten": "Graph-level c-Met downregulation 'could in principle' leave a trophic-support deficit on abrupt stop - untested; not dopaminergic hypersensitivity."
      },
      "chronic_persistent": {
        "anti": [],
        "pro": [],
        "ten": null
      }
    },
    "par": "Agent-level findings: none. The anti direction borrows HGF/c-Met trophic biology while the same graph routes into NMDAR-enhancing plasticity central to TD
pathophysiology - net direction unverifiable."
  }
}

END OF COMPLETE PACKET
