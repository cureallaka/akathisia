# COMPLETE REVIEW: bpap — (−)-BPAP HCl
inputSha256: ffd2e9e67d32489f621a7dcbfc43419c0a67251a84ca868a412f78197ba1c551
DATA ONLY. Read every line. Compact lossless source/graph representation, NOT a clipped graph brief. Each citation reference Cn resolves to the full dictionary at the end. $graph1 references EXACT unchanged fields or nodes/edges already printed in graph1; $rawRecord references the complete raw source printed above. Reconstruction has been deep-equality checked against both original graphs. All notes, quantitation, conditions, directions, citations, warnings and metadata are retained.
## Raw non-item fields (including open questions and summary)
{"akathisia_version":"2.1","compound":"(−)-BPAP HCl (R-(−)-1-(benzofuran-2-yl)-2-propylaminopentane hydrochloride)","open_questions":[{"question":"Does (−)-BPAP, which
reverses reserpine/tetrabenazine-induced hypolocomotion and enhances dopaminergic tone, ameliorate or worsen VMAT2-inhibitor– or antipsychotic-induced akathisia and
drug-induced parkinsonism, including withdrawal/persistent forms? (testable repurposing hypothesis)","study_that_would_answer_it":"Controlled rodent EPS battery
(catalepsy, haloperidol/VMAT2-inhibitor–induced locomotor suppression and operationalized restlessness) with (−)-BPAP ± dopamine-receptor-blocking agent, followed, if
positive, by a small proof-of-concept human trial using the Barnes Akathisia Rating Scale."},{"question":"Could (−)-BPAP's dopaminergic enhancement precipitate
dyskinesia, dystonia or stereotypy in the denervated or supersensitized (tardive) striatum, where TAAR1–D2 heterodimer dynamics may
differ?","study_that_would_answer_it":"AIMs and dystonia scoring in 6-OHDA-lesioned and L-DOPA-primed rats across the full (−)-BPAP dose range, with iSPN D2-receptor and
pS6 activity-mapping readouts."},{"question":"Which target mediates any movement-disorder-relevant effect of (−)-BPAP—TAAR1 agonism, TAAR1–D2 heterodimerization, DAT/NET
inhibition, or enhancer regulation—and in which direction?","study_that_would_answer_it":"Component dissection using TAAR1-knockout animals, EPPTB (TAAR1 antagonist)
co-administration, and transporter-selective comparators against evoked-release and behavioral movement
endpoints."}],"_article_id":"<id>","_prompt":"AKATHISIA_PROMPT_V2_1.txt","_asked_at":"2026-10-14T21:30:44.102Z","_digest":{"nodes":30,"edg
es":34,"core_edges":42,"eps_nodes":1},"_summary":"No published or preclinical study has examined (−)-BPAP HCl for akathisia or any akathisia subtype, and no human
exposure data exist; the record for akathisia itself is empty.\n\nWhat is documented is adjacent, not confirmatory: (−)-BPAP is a putative TAAR1 agonist and DAT/NET
inhibitor that enhances activity-dependent dopamine/noradrenaline/serotonin release, increases locomotion (D1-mediated), reverses reserpine/6-OHDA/tetrabenazine
parkinsonian states, and shows no reported stereotypy up to 10 mg/kg—so its direction on akathisia circuitry is untested and plausibly either way.\n\nWould it help to map
this against the tetrabenazine/VMAT2-inhibitor akathisia-and-parkinsonism literature to sharpen the repurposing versus liability hypothesis for a movement-disorder model?"}
## Raw state metadata
{"acute":{"evidence_status":"not_studied"},"tardive":{"evidence_status":"not_studied"},"withdrawal":{"evidence_status":"not_studied"},"chronic_persistent":{"evidence_stat
us":"not_studied"}}
## ITEM mech/0 sourceSha256=633bcc129a6f6d2a5bc0af6262db78c7f26b9a4329c803f47e50bde5749b99c9
COMPLETE ITEM:
{"chain":"(−)-BPAP acts as a putative TAAR1 agonist: at 10⁻¹³–10⁻¹¹ mol/L it increased electrically evoked striatal [3H]dopamine release in parallel with [3H]GABA
release, with bell-shaped curves attributed to TAAR1–D2 heterodimerization switching off TAAR1 signaling at higher concentrations. Links the compound to the striatal
dopaminergic–GABAergic node implicated in movement
control.","node_ids":["n_bpap","n_taar1","n_gs","n_camp","n_het","n_da","n_gaba","n_gabaN"],"states":[],"grade":"E4","citations":[{"$citation":"C3"}],"inferred":false}
## ITEM mech/1 sourceSha256=a83e84ee0cfcfe69555eaabde1d1f14f39ec6867826b65ceab50f0d33151e340
COMPLETE ITEM:
{"chain":"Catecholaminergic/serotonergic 'enhancer' regulation: (−)-BPAP amplifies impulse-propagation (activity-dependent) release of dopamine, noradrenaline and
serotonin from nigrostriatal, locus coeruleus and raphe terminals at low nanomolar/sub-nanomolar concentrations, mechanistically distinct from uptake or MAO inhibition
and from amphetamine-type releasers.","node_ids":["n_bpap","n_cae","n_da","n_na","n_5ht","n_exo","n_nigro","n_lc","n_raphe"],"states":[],"grade":"E3","citations":[{"$cita
tion":"C2"},{"$citation":"C8"},{"$citation":"C9"}],"inferred":false}
## ITEM mech/2 sourceSha256=53a815d9c2dc3d7016d88163937d04e121a38128a4592c61ffc4a3cc7b26f655
COMPLETE ITEM:
{"chain":"Monoamine-transporter inhibition: (−)-BPAP inhibits DAT (IC50 ~42 nM) and NET (IC50 ~52 nM) and weakly SERT (~640 nM), raising synaptic catecholamine
availability; it is not a substrate-type releaser and actually blocks tyramine-induced noradrenaline/dopamine
release.","node_ids":["n_bpap","n_dat","n_net","n_da","n_na"],"states":[],"grade":"E4","citations":[{"$citation":"C5"}],"inferred":false}
## ITEM mech/3 sourceSha256=9cbb49e457b40fb01195b69df089474223e351091483790a998cf1ffecfb4a70
COMPLETE ITEM:
{"chain":"(−)-BPAP counteracts VMAT2-depletion states: it antagonizes tetrabenazine-induced inhibition and reverses reserpine-induced hypolocomotion dependent on residual
catecholamine synthesis—i.e., it opposes the dopamine-depleting mechanism of VMAT2 inhibitors (the drug class used to treat tardive dyskinesia and itself capable of
inducing akathisia/parkinsonism).","node_ids":["n_bpap","n_vmat2","n_da","n_exo","n_loco","n_pd"],"states":[],"grade":"E3","citations":[{"$citation":"C2"},{"$citation":"C
23"}],"inferred":false}
## ITEM mech/4 sourceSha256=470643dda15840d9641c28d9f366da39d6c9d00c8504ba395ba741ca82f5ddb9
COMPLETE ITEM:
{"chain":"TAAR1 agonists as a class do not induce catalepsy and, lacking D2 antagonism, are considered unlikely to cause D2-mediated extrapyramidal effects; selective
agonists even reduce haloperidol-induced catalepsy. Applied to (−)-BPAP this is extrapolation from the class, not a BPAP-specific EPS
finding.","node_ids":["n_bpap","n_taar1","n_het"],"states":[],"grade":"E6","citations":[{"$citation":"C24"},{"$citation":"C25"}],"inferred":true}
## ITEM mech/5 sourceSha256=7ccb34f186a413fff04d0ea9c1fc5fcf4c24f08b0e3b446767b0150a7747658d
COMPLETE ITEM:
{"chain":"Directional contrast (hypothesis-generating): drug-induced akathisia is associated with striatal/ventral-striatal hypodopaminergia (D2 occupancy ~77–89%),
relative locus-coeruleus noradrenergic overactivity and 5-HT2A-mediated dopamine suppression; (−)-BPAP enhances dopaminergic, noradrenergic and serotonergic release—so
its net direction on an akathisia circuit is untested and could be ameliorating or aggravating depending on
tone.","node_ids":["n_bpap","n_da","n_na","n_5ht","n_nigro","n_lc"],"states":["acute","tardive","withdrawal","chronic_persistent"],"grade":"E6","citations":[{"$citation":
"C26"}],"inferred":true}
## ITEM bio/0 sourceSha256=1967d7dd21e3a9126b18d9c8448c11f465c77bf7cbf80e94e727170e1c1c830c
COMPLETE ITEM:
{"marker":"Serum iron / ferritin","measure":"Peripheral iron indices (serum iron, ferritin, TIBC)","rationale":"Lower serum iron and ferritin are meta-analytically
associated with antipsychotic-induced akathisia (acute and chronic subgroups); iron modulates D2 sensitivity and basal-ganglia dopaminergic function. Untested with
(−)-BPAP.","grade":"E1","citations":[{"$citation":"C27"},{"$citation":"C28"}]}
## ITEM bio/1 sourceSha256=6e45d55b8b1cbcb470abcfd72284f0bd900145dc6ea5286b3194c994ef788613
COMPLETE ITEM:
{"marker":"Striatal presynaptic dopamine synthesis capacity","measure":"[18F]-DOPA PET (influx constant Ki)","rationale":"TAAR1 agonism reduces striatal dopamine
synthesis capacity in a Phase 1b schizophrenia trial; because (−)-BPAP engages TAAR1 and enhances dopamine release, this PET measure is a candidate
pharmacodynamic/mechanistic marker for its dopaminergic action relevant to movement-disorder liability.","grade":"E2","citations":[{"$citation":"C29"}]}
## ITEM bio/2 sourceSha256=a5cff17bda523030ec41903e9487fa38499aa83071a2fdbbd7ebce6a56270e0f
COMPLETE ITEM:
{"marker":"DRD2/ANKK1 Taq1A (rs1800497) genotype","measure":"SNP genotyping of DRD2/ANKK1","rationale":"A1 allele (lower striatal D2 density) is associated with higher
second-generation-antipsychotic-induced akathisia; a pharmacogenetic stratifier for akathisia susceptibility, not yet linked to
(−)-BPAP.","grade":"E2","citations":[{"$citation":"C30"}]}
## ITEM bio/3 sourceSha256=d592f52b865addd6f2e514f97f318cf75a750c5b5b1288366eac785af1b1b086
COMPLETE ITEM:
{"marker":"Brainstem reflex excitability","measure":"Auditory startle reflex and trigemino-cervical reflex","rationale":"Hyperactive startle and prolonged
trigemino-cervical reflexes are documented in drug-induced akathisia, interpreted as a suprasegmental hypodopaminergic state; a candidate physiological readout for
probing whether a dopaminergic enhancer modifies akathisia circuitry.","grade":"E2","citations":[{"$citation":"C31"}]}
## ITEM inv/0 sourceSha256=d5a27089db5fafb06e91ae93650ba0edfaa398a0d8264a669544c4d5af5352a5
COMPLETE ITEM:
{"condition":"Akathisia / motor restlessness","what_is_documented":"No identified study—animal or human—has assessed (−)-BPAP for akathisia, motor restlessness, or any
akathisia subtype. No human exposure data exist for this compound.","states":["acute","tardive","withdrawal","chronic_persistent"],"grade":"","citations":[],"inferred":false}
## ITEM inv/1 sourceSha256=87808bbad9a5c80b1757b07f98763a90b8646e8a7d46c67bded1bb90e1db952b
COMPLETE ITEM:
{"condition":"Drug-induced parkinsonism (reserpine, 6-OHDA, tetrabenazine models)","what_is_documented":"(−)-BPAP reverses reserpine-induced hypolocomotion (1–3 mg/kg
s.c.) and shows an L-DOPA–sparing effect; in unilateral 6-OHDA-lesioned rats it produces ipsilateral rotation (presynaptic releaser pattern); it antagonizes
tetrabenazine-induced performance inhibition ~130× more potently than selegiline. These are parkinsonism/VMAT2-depletion models, not EPS caused by
BPAP.","states":[],"grade":"E3","citations":[{"$citation":"C2"},{"$citation":"C32"},{"$citation":"C23"}],"inferred":false}
## ITEM inv/2 sourceSha256=416e3d04eaab1f2dfb54a724b12ffcafea726198879d8f82038918251afb3347
COMPLETE ITEM:
{"condition":"Increased locomotor activity","what_is_documented":"(−)-BPAP dose-dependently increased locomotor activity in normal rats (0.3–10 mg/kg s.c.), an effect
blocked by the D1 antagonist SCH 23390; with chronic dosing in olfactory-bulbectomized rats, open-field and circadian locomotion were
unaffected.","states":[],"grade":"E3","citations":[{"$citation":"C32"},{"$citation":"C13"}],"inferred":false}
## ITEM inv/3 sourceSha256=a427de17aa2a5ba154b490c05ca9622bdcec3e92eea6099c2d3cf5e1caf83652
COMPLETE ITEM:
{"condition":"Stereotypy","what_is_documented":"No stereotyped behavior was reported for (−)-BPAP at doses up to 10 mg/kg s.c. in the locomotor studies that tested it;
stereotypy was not formally scored. (Absence of report, not formal negative study.)","states":[],"grade":"E3","citations":[{"$citation":"C32"}],"inferred":false}
## ITEM inv/4 sourceSha256=0683bc5d432df3ffffa5b566ad4311f8819514ab5bdd021b5c00bb09a5f40392
COMPLETE ITEM:
{"condition":"Tardive dyskinesia / dystonia / dyskinesia","what_is_documented":"Not studied for (−)-BPAP. No abnormal-involuntary-movement (AIMs) scoring has been
performed with the compound, alone or with L-DOPA, in any model.","states":[],"grade":"","citations":[],"inferred":false}
## GRAPH1 schema_version
"1.2"
## GRAPH1 compound
{"name":"(−)-BPAP hydrochloride","primary_id":null,"xrefs":{"note":"R-(−)-1-(benzofuran-2-yl)-2-propylaminopentane hydrochloride; PubChem/ChEBI CID not confirmed from
retrieved sources"},"identity_status":"verified","class":"Synthetic catecholaminergic/serotonergic activity enhancer (CAE/SAE); tryptamine-derived
benzofuranylalkylamine","modality":"small molecule","aliases":["(−)-BPAP","R-(−)-BPAP","(2R)-1-(1-benzofuran-2-yl)-N-propylpentan-2-amine","BPAP HCl"]}
## GRAPH1 summary
"(−)-BPAP is the most potent known synthetic 'enhancer substance,' amplifying impulse-propagation (activity-dependent) release of dopamine, noradrenaline and serotonin at
femto- to picomolar concentrations without amphetamine-like efflux. The proposed mechanism is agonism at TAAR1 (Gs/Gq → cAMP/PKA/PKC signaling) with interaction at
distinct sites on VMAT2, producing characteristic bimodal bell-shaped concentration-response curves; at higher nanomolar concentrations it also inhibits DAT/NET (and
weakly SERT). Downstream effects include enhanced monoaminergic neurotransmission, neurotrophic factor synthesis and neuroprotection, translating in preclinical models to
increased locomotion, cognitive/anti-parkinsonian effects, and longevity/tumor-manifestation-suppressing signals."
## GRAPH1 nodes
{"id":"n_bpap","label":"(−)-BPAP HCl","layer":0,"kind":"compound","primary_id":null,"xrefs":{},"identity_status":"verified","tier":"primary","mechanism_confidence":"high"
,"notes":"Active parent; no clinically characterized active metabolites reported in retrieved literature."}
{"id":"n_cae","label":"Catecholaminergic/serotonergic activity enhancer (CAE/SAE) mechanism
class","layer":0,"kind":"mechanism_class","primary_id":null,"xrefs":{},"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Endogenous
exemplars: β-phenylethylamine, tryptamine; synthetic exemplars: (−)-deprenyl, (−)-PPAP."}
{"id":"n_route","label":"Subcutaneous administration
(preclinical)","layer":0,"kind":"formulation","primary_id":null,"xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":"Route
used in rodent studies; no human/approved formulation exists (preclinical)."}
{"id":"n_taar1","label":"TAAR1 (trace amine-associated receptor
1)","layer":2,"kind":"target_protein","primary_id":"UniProt:Q96RJ0","xrefs":{"GtoPdb":"364"},"identity_status":"verified","tier":"primary","mechanism_confidence":"low","n
otes":"Proposed/'potential' agonist target inferred functionally; no direct BPAP binding assay confirmed in retrieved sources."}
{"id":"n_vmat2","label":"VMAT2 (SLC18A2)","layer":2,"kind":"target_protein","primary_id":"UniProt:Q05940","xrefs":{"HGNC":"SLC18A2"},"identity_status":"verified","tier":"
primary","mechanism_confidence":"medium","notes":"Interaction with distinct sites on VMAT2 proposed as principal mechanism explaining bimodal bell-shaped curves (Knoll
2017)."}
{"id":"n_dat","label":"Dopamine transporter (DAT,
SLC6A3)","layer":2,"kind":"target_protein","primary_id":"UniProt:Q01959","xrefs":{"HGNC":"SLC6A3"},"identity_status":"verified","tier":"secondary","mechanism_confidence":
"high","notes":"Uptake inhibition at nanomolar concentrations."}
{"id":"n_net","label":"Norepinephrine transporter (NET,
SLC6A2)","layer":2,"kind":"target_protein","primary_id":"UniProt:P23975","xrefs":{"HGNC":"SLC6A2"},"identity_status":"verified","tier":"secondary","mechanism_confidence":
"high","notes":"Uptake inhibition; also blocks tyramine-induced NE release."}
{"id":"n_sert","label":"Serotonin transporter (SERT,
SLC6A4)","layer":2,"kind":"target_protein","primary_id":"UniProt:P31645","xrefs":{"HGNC":"SLC6A4"},"identity_status":"verified","tier":"minor","mechanism_confidence":"hig
h","notes":"Weak uptake inhibitor."}
{"id":"n_gs","label":"Gs (GNAS) heterotrimeric G
protein","layer":3,"kind":"transducer","primary_id":"UniProt:P63092","xrefs":{"HGNC":"GNAS"},"identity_status":"verified","tier":"primary","mechanism_confidence":"medium"
,"notes":"TAAR1 canonically couples Gs (also Gq/Gi depending on ligand)."}
{"id":"n_d2","label":"Dopamine D2 receptor
(DRD2)","layer":3,"kind":"target_protein","primary_id":"UniProt:P14416","xrefs":{"HGNC":"DRD2"},"identity_status":"verified","tier":"secondary","mechanism_confidence":"lo
w","notes":"Partner in proposed TAAR1–D2 heterodimer producing declining phase of bell-shaped curve."}
{"id":"n_het","label":"TAAR1–D2 heterodimer","layer":3,"kind":"transducer","primary_id":null,"xrefs":{},"identity_status":"tentative","tier":"secondary","mechanism_confid
ence":"low","notes":"Hypothesized: heterodimerization switches off TAAR1 signaling and switches on D2 transduction."}
{"id":"n_camp","label":"cAMP","layer":4,"kind":"second_messenger","primary_id":"ChEBI:17489","xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confide
nce":"medium","notes":"TAAR1–Gs → adenylyl cyclase → cAMP."}
{"id":"n_da","label":"Dopamine (evoked release
↑)","layer":4,"kind":"second_messenger","primary_id":"ChEBI:18243","xrefs":{},"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Impulse
-propagation-mediated (activity-dependent) release enhancement."}
{"id":"n_na","label":"Noradrenaline (evoked release
↑)","layer":4,"kind":"second_messenger","primary_id":"ChEBI:18357","xrefs":{},"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Locus
coeruleus release enhancement."}
{"id":"n_5ht","label":"Serotonin (evoked release
↑)","layer":4,"kind":"second_messenger","primary_id":"ChEBI:28790","xrefs":{},"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Raphe
release enhancement (SAE effect)."}
{"id":"n_gaba","label":"GABA (evoked release
↑)","layer":4,"kind":"second_messenger","primary_id":"ChEBI:16865","xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Str
iatal GABAergic release rises in parallel with dopamine, bell-shaped."}
{"id":"n_pka","label":"Protein kinase A
(PKA)","layer":5,"kind":"kinase","primary_id":null,"xrefs":{},"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes":"Downstream of cAMP; TAAR1
modulates PKA signaling."}
{"id":"n_pkc","label":"Protein kinase C
(PKC)","layer":5,"kind":"kinase","primary_id":null,"xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"low","notes":"TAAR1 modulates PKC;
proposed to phosphorylate VMAT2 (catalog claim, not directly verified)."}
{"id":"n_ngf","label":"NGF (nerve growth
factor)","layer":6,"kind":"gene","primary_id":null,"xrefs":{"HGNC":"NGF"},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Astrocy
te synthesis enhanced, single bell-shaped curve peaking at high concentration."}
{"id":"n_bdnf","label":"BDNF (brain-derived neurotrophic
factor)","layer":6,"kind":"gene","primary_id":null,"xrefs":{"HGNC":"BDNF"},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Astroc
yte synthesis enhanced."}
{"id":"n_gdnf","label":"GDNF (glial cell line-derived neurotrophic
factor)","layer":6,"kind":"gene","primary_id":null,"xrefs":{"HGNC":"GDNF"},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Astroc
yte synthesis enhanced."}
{"id":"n_exo","label":"Enhanced activity-dependent monoaminergic
neurotransmission","layer":7,"kind":"cellular_process","primary_id":"GO:0099643","xrefs":{},"identity_status":"verified","tier":"primary","mechanism_confidence":"high","n
otes":"Amplification of impulse-evoked exocytosis without amphetamine-like carrier-mediated efflux."}
{"id":"n_neuroprot","label":"Neuroprotection / anti-apoptotic
cytoprotection","layer":7,"kind":"cellular_process","primary_id":"GO:0043524","xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","
notes":"Protection vs β-amyloid and hypoxia-reoxygenation."}
{"id":"n_nigro","label":"Nigrostriatal dopaminergic
circuit","layer":8,"kind":"circuit","primary_id":"UBERON:0001891","xrefs":{},"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Presynap
tic activation of nigrostriatal terminals."}
{"id":"n_lc","label":"Locus coeruleus noradrenergic
neurons","layer":8,"kind":"cell_tissue","primary_id":"UBERON:0002148","xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":null}
{"id":"n_raphe","label":"Raphe serotonergic
neurons","layer":8,"kind":"cell_tissue","primary_id":"UBERON:0002298","xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":null}
{"id":"n_gabaN","label":"Striatal GABAergic projection
neurons","layer":8,"kind":"cell_tissue","primary_id":"CL:0000617","xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":null}
{"id":"n_astro","label":"Astrocytes","layer":8,"kind":"cell_tissue","primary_id":"CL:0000127","xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confid
ence":"medium","notes":"Source of enhanced neurotrophic factor synthesis."}
{"id":"n_hippo","label":"Hippocampal
neurons","layer":8,"kind":"cell_tissue","primary_id":"CL:0000540","xrefs":{},"identity_status":"verified","tier":"minor","mechanism_confidence":"medium","notes":"Protecte
d from β-amyloid toxicity."}
{"id":"n_loco","label":"Increased locomotor
activity","layer":9,"kind":"phenotype","primary_id":null,"xrefs":{},"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"D1-dependent
(blocked by SCH 23390); reverses reserpine hypolocomotion."}
{"id":"n_learn","label":"Enhanced learning/cognition
(anti-tetrabenazine)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"~
130× more potent than deprenyl at antagonizing tetrabenazine-induced shuttle-box deficit."}
{"id":"n_mood","label":"Antidepressant-like / mood-elevating
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":{},"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Inferred from
enhanced NA/5-HT transmission; preclinical."}
{"id":"n_pd","label":"Parkinson's disease (symptomatic
candidate)","layer":10,"kind":"indication","primary_id":"MONDO:0005180","xrefs":{},"identity_status":"tentative","tier":"primary","mechanism_confidence":"medium","notes":
"Candidate for early PD symptomatic treatment; preclinical only."}
{"id":"n_dep","label":"Depression (hypothesized
indication)","layer":10,"kind":"indication","primary_id":"MONDO:0002050","xrefs":{},"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":
"Hypothesized; parent-class agent selegiline is FDA-approved for MDD, but BPAP untested clinically."}
{"id":"n_aging","label":"Anti-aging / longevity
effect","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":{},"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Rat
longevity studies; 'enhancer regulation' concept; preclinical."}
{"id":"n_tumor","label":"Tumor-manifestation-suppressing
effect","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":{},"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Reduced
fibromyxosarcoma manifestation in rats; not a direct cytotoxic effect."}
{"id":"n_tyr","label":"Reduced tyramine 'cheese' pressor
risk","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":{},"identity_status":"tentative","tier":"minor","mechanism_confidence":"medium","notes":"Inhibits
tyramine-induced NE release; potential safety advantage vs releasers/MAOIs."}
{"id":"n_adv","label":"Potential dopaminergic overstimulation / hyperlocomotion
(adverse)","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":{},"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Inferred
from dose-dependent locomotor stimulation; no clinical adverse dataset exists."}
## GRAPH1 edges
{"id":"e1","source":"n_route","target":"n_bpap","type":"delivers","sign":0,"quant":{"metric":"effective s.c. dose","value":"0.0001","unit":"mg/kg","assay":"in vivo
enhancer effect","species":"rat"},"selectivity":null,"condition":{"applies_when":"preclinical
dosing","route":"subcutaneous","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"in
vivo","citations":[{"$citation":"C1"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":null}
{"id":"e2","source":"n_bpap","target":"n_cae","type":"exemplar_of","sign":0,"quant":null,"selectivity":{"fold":"~130","vs":"(−)-deprenyl","note":"potency in shuttle-box
tetrabenazine antagonism"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"ex vivo/in
vivo","citations":[{"$citation":"C2"}],"inferred":false},"tier":"primary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Most potent/selective known synthetic enhancer substance."}
{"id":"e3","source":"n_bpap","target":"n_taar1","type":"agonist","sign":1,"quant":{"metric":"effective concentration (evoked DA/GABA release)","value":"1e-13 to
1e-11","unit":"mol/L","assay":"electrical-stimulation-evoked [3H]DA/[3H]GABA release, striatal
slices","species":"rat"},"selectivity":null,"condition":{"applies_when":"low (fM–pM) concentration range, rising phase","route":null,"dose_threshold":"1e-11
mol/L"},"via":null,"evidence":{"grade":"E4","species":"rat","system":"striatal slices ex
vivo","citations":[{"$citation":"C3"}],"inferred":false},"tier":"primary","salience":0.9,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"'Potential agonist' — functional inference; direct binding not demonstrated."}
{"id":"e4","source":"n_bpap","target":"n_vmat2","type":"binds","sign":1,"quant":null,"selectivity":{"fold":null,"vs":null,"note":"interaction with distinct sites on VMAT2
proposed to explain bimodal bell-shaped
curves"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat/human cell","system":"ex
vivo/analysis","citations":[{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":0.75,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent"
:false,"notes":"Knoll's proposed principal mechanism site."}
{"id":"e5","source":"n_bpap","target":"n_dat","type":"transporter_inhibition","sign":-1,"quant":{"metric":"IC50 ([3H]DA
uptake)","value":"42±9","unit":"nM","assay":"HEK293-hDAT uptake; RTI-55 binding IC50 16±2 nM","species":"human"},"selectivity":null,"condition":{"applies_when":"nanomolar
concentration range","route":null,"dose_threshold":"~16–42 nM"},"via":null,"evidence":{"grade":"E4","species":"human","system":"HEK293 expressing
hDAT","citations":[{"$citation":"C5"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":null}
{"id":"e6","source":"n_bpap","target":"n_net","type":"transporter_inhibition","sign":-1,"quant":{"metric":"IC50 ([3H]NE
uptake)","value":"52±19","unit":"nM","assay":"HEK293-hNET uptake; RTI-55 binding IC50 211±61
nM","species":"human"},"selectivity":null,"condition":{"applies_when":"nanomolar concentration range","route":null,"dose_threshold":"~52
nM"},"via":null,"evidence":{"grade":"E4","species":"human","system":"HEK293 expressing
hNET","citations":[{"$citation":"C5"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":null}
{"id":"e7","source":"n_bpap","target":"n_sert","type":"transporter_inhibition","sign":-1,"quant":{"metric":"IC50 ([3H]5-HT
uptake)","value":"640±120","unit":"nM","assay":"HEK293-hSERT uptake; RTI-55 binding IC50 638±63 nM","species":"human"},"selectivity":{"fold":"~15","vs":"DAT","note":"weak
SERT vs DAT inhibition"},"condition":{"applies_when":"higher nanomolar range","route":null,"dose_threshold":"~640
nM"},"via":null,"evidence":{"grade":"E4","species":"human","system":"HEK293 expressing
hSERT","citations":[{"$citation":"C5"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":null}
{"id":"e8","source":"n_taar1","target":"n_gs","type":"upstream_activates","sign":1,"quant":null,"selectivity":{"fold":null,"vs":null,"note":"TAAR1 couples Gs, and Gq/G13
depending on ligand"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human/mouse","system":"BRET
G-protein activation assay","citations":[{"$citation":"C6"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"ble
nd_emergent":false,"notes":"Canonical TAAR1 coupling; not BPAP-specific G-protein profiling."}
{"id":"e9","source":"n_taar1","target":"n_het","type":"component_of","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"higher concentration (declining
phase of bell-shaped curve)","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"striatal slices ex
vivo","citations":[{"$citation":"C3"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Authors' hypothesis; mechanism_confidence low."}
{"id":"e10","source":"n_d2","target":"n_het","type":"component_of","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"higher
concentration","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"striatal slices ex
vivo","citations":[{"$citation":"C3"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":null}
{"id":"e11","source":"n_het","target":"n_taar1","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"higher concentration —
heterodimer switches off TAAR1 signaling (bell-shaped declining
phase)","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"striatal slices ex
vivo","citations":[{"$citation":"C3"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":true,"blend_emergent":false,"n
otes":"Mechanistic basis of the bell-shaped concentration-response (hypothesized)."}
{"id":"e12","source":"n_gs","target":"n_camp","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thresh
old":null},"via":"adenylyl cyclase","evidence":{"grade":"E4","species":"cell line","system":"TAAR1 signaling
assays","citations":[{"$citation":"C7"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"TAAR1 activation raises intracellular cAMP."}
{"id":"e13","source":"n_camp","target":"n_pka","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"cell line","system":"TAAR1 signaling
assays","citations":[{"$citation":"C7"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":null}
{"id":"e14","source":"n_taar1","target":"n_pkc","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":"Gq/PLC","evidence":{"grade":"E4","species":"cell line","system":"TAAR1 signaling
assays","citations":[{"$citation":"C7"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"TAAR1 modulates PKC signaling (class-level)."}
{"id":"e15","source":"n_pkc","target":"n_vmat2","type":"phosphorylates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":null,"evidence":{"grade":"E6","species":null,"system":null,"citations":[],"inferred":true},"tier":"secondary","salience":0.35,"collapsed":false,"hidden_
members":[],"feedback":true,"blend_emergent":false,"notes":"Catalog claim (PKC phosphorylation increasing VMAT2 operation) not directly verified in retrieved literature;
inferred link between TAAR1-PKC signaling and VMAT2 modulation."}
{"id":"e16","source":"n_vmat2","target":"n_da","type":"releases","sign":1,"quant":{"metric":"peak enhancer concentration (striatal
DA)","value":"1e-13","unit":"mol/L","assay":"impulse-evoked [3H]DA release","species":"rat"},"selectivity":null,"condition":{"applies_when":"low concentration bell-shaped
enhancer range","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"isolated brain regions ex
vivo","citations":[{"$citation":"C8"}],"inferred":false},"tier":"primary","salience":0.85,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Activity-dependent, not carrier-mediated efflux."}
{"id":"e17","source":"n_vmat2","target":"n_na","type":"releases","sign":1,"quant":{"metric":"peak enhancer concentration (LC
noradrenaline)","value":"1e-13","unit":"mol/L","assay":"impulse-evoked [3H]NA release, locus
coeruleus","species":"rat"},"selectivity":null,"condition":{"applies_when":"low concentration range; second peak at ~1e-6
mol/L","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"locus coeruleus ex
vivo","citations":[{"$citation":"C8"}],"inferred":false},"tier":"primary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Bimodal bell-shaped: peak ~1e-13 M (low range) and ~1e-6 M (high range)."}
{"id":"e18","source":"n_vmat2","target":"n_5ht","type":"releases","sign":1,"quant":{"metric":"peak enhancer concentration (raphe
serotonin)","value":"1e-12","unit":"mol/L","assay":"impulse-evoked [3H]5-HT release, raphe","species":"rat"},"selectivity":null,"condition":{"applies_when":"low
concentration range (SAE effect)","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"raphe ex
vivo","citations":[{"$citation":"C8"}],"inferred":false},"tier":"primary","salience":0.75,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":null}
{"id":"e19","source":"n_dat","target":"n_da","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"nanomolar concentrations
(reuptake inhibition, distinct from enhancer effect)","route":null,"dose_threshold":"~16–42
nM"},"via":null,"evidence":{"grade":"E4","species":"human","system":"HEK293-hDAT","citations":[{"$citation":"C5"}],"inferred":false},"tier":"secondary","salience":0.45,"c
ollapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Synaptic level raised via reuptake blockade at higher concentrations."}
{"id":"e20","source":"n_net","target":"n_na","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"nanomolar
concentrations","route":null,"dose_threshold":"~52
nM"},"via":null,"evidence":{"grade":"E4","species":"human","system":"HEK293-hNET","citations":[{"$citation":"C5"}],"inferred":false},"tier":"secondary","salience":0.4,"co
llapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":null}
{"id":"e21","source":"n_sert","target":"n_5ht","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"higher nanomolar
concentrations","route":null,"dose_threshold":"~640
nM"},"via":null,"evidence":{"grade":"E4","species":"human","system":"HEK293-hSERT","citations":[{"$citation":"C5"}],"inferred":false},"tier":"minor","salience":0.25,"coll
apsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":null}
{"id":"e22","source":"n_taar1","target":"n_gaba","type":"releases","sign":1,"quant":{"metric":"effective concentration (striatal GABA)","value":"1e-13 to
1e-11","unit":"mol/L","assay":"electrical-stimulation-evoked [3H]GABA release, striatal slices","species":"rat"},"selectivity":null,"condition":{"applies_when":"low
concentration bell-shaped range","route":null,"dose_threshold":"1e-11 mol/L"},"via":null,"evidence":{"grade":"E4","species":"rat","system":"striatal slices ex
vivo","citations":[{"$citation":"C3"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"GABAergic release rises in parallel with dopamine; TAAR1 present on striatal GABAergic neurons."}
{"id":"e23","source":"n_da","target":"n_exo","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"ex
vivo","citations":[{"$citation":"C9"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":true,"hidden_members":["n_pka"],"feedback":false,"blend_emergent":fal
se,"notes":"Distinct from uptake/MAO inhibition; PKA branch collapsed here."}
{"id":"e24","source":"n_na","target":"n_exo","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"ex
vivo","citations":[{"$citation":"C9"}],"inferred":false},"tier":"primary","salience":0.65,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":null}
{"id":"e25","source":"n_5ht","target":"n_exo","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"ex
vivo","citations":[{"$citation":"C9"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":null}
{"id":"e26","source":"n_exo","target":"n_nigro","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"in vivo (6-OHDA ipsilateral
turning)","citations":[{"$citation":"C1"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":null}
{"id":"e27","source":"n_exo","target":"n_lc","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"ex vivo/in vivo locus
coeruleus","citations":[{"$citation":"C8"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":null}
{"id":"e28","source":"n_exo","target":"n_raphe","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"raphe ex
vivo","citations":[{"$citation":"C2"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":null}
{"id":"e29","source":"n_gaba","target":"n_gabaN","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_
threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"striatal slices ex
vivo","citations":[{"$citation":"C3"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Dopaminergic–GABAergic interaction within a proposed quadrilateral striatal organization."}
{"id":"e30","source":"n_bpap","target":"n_astro","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"high (µM–sub-mM)
concentration; single bell-shaped curve","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"cultured
astrocytes","citations":[{"$citation":"C10"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Neurotrophin induction occurs only in high concentration range (no fM–pM effect)."}
{"id":"e31","source":"n_astro","target":"n_ngf","type":"expression_up","sign":1,"quant":{"metric":"minimum effective
concentration","value":"5e-5","unit":"mol/L","assay":"ELISA of conditioned medium; peak ~1e-4 M","species":"mouse"},"selectivity":null,"condition":{"applies_when":"high
concentration range","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"cultured
astrocytes","citations":[{"$citation":"C10"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent"
:false,"notes":null}
{"id":"e32","source":"n_astro","target":"n_bdnf","type":"expression_up","sign":1,"quant":{"metric":"minimum effective
concentration","value":"1e-5","unit":"mol/L","assay":"ELISA; peak ~1e-3 M","species":"mouse"},"selectivity":null,"condition":{"applies_when":"high concentration
range","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"cultured
astrocytes","citations":[{"$citation":"C10"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent"
:false,"notes":null}
{"id":"e33","source":"n_astro","target":"n_gdnf","type":"expression_up","sign":1,"quant":{"metric":"minimum effective
concentration","value":"1e-6","unit":"mol/L","assay":"ELISA; peak ~1e-4 M","species":"mouse"},"selectivity":null,"condition":{"applies_when":"high concentration
range","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"cultured
astrocytes","citations":[{"$citation":"C10"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent"
:false,"notes":null}
{"id":"e34","source":"n_ngf","target":"n_neuroprot","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"do
se_threshold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"cultured
astrocytes/neurons","citations":[{"$citation":"C10"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":true,"hidden_members":["n_bdnf","n_gdnf"],"feedback"
:false,"blend_emergent":false,"notes":"Collapsed neurotrophin→neuroprotection cascade (BDNF, GDNF)."}
{"id":"e35","source":"n_bpap","target":"n_neuroprot","type":"upstream_activates","sign":1,"quant":{"metric":"effective concentration (β-amyloid
protection)","value":"1e-14 to 1e-15","unit":"mol/L","assay":"cultured hippocampal neurons vs β-amyloid
toxicity","species":"rat"},"selectivity":null,"condition":{"applies_when":"ultra-low concentration
range","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"cultured hippocampal
neurons","citations":[{"$citation":"C11"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":true,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Direct neuroprotection; also cytoprotective in PC12 and human brain endothelial cells under hypoxia-reoxygenation (PMID:16624331)."}
{"id":"e36","source":"n_neuroprot","target":"n_hippo","type":"ameliorates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_th
reshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"cultured hippocampal
neurons","citations":[{"$citation":"C2"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":null}
{"id":"e37","source":"n_nigro","target":"n_loco","type":"causes","sign":1,"quant":{"metric":"dose-dependent locomotor
potentiation","value":"0.3–10","unit":"mg/kg","assay":"open-field locomotion; reversal of reserpine hypolocomotion at 1–3
mg/kg","species":"rat"},"selectivity":{"fold":null,"vs":null,"note":"blocked by D1 antagonist SCH 23390"},"condition":{"applies_when":"higher behavioral dose
range","route":"s.c./systemic","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"in vivo
behavior","citations":[{"$citation":"C1"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"D1-receptor dependent."}
{"id":"e38","source":"n_nigro","target":"n_learn","type":"causes","sign":1,"quant":{"metric":"peak specific-enhancer
dose","value":"0.0001","unit":"mg/kg","assay":"shuttle-box anti-tetrabenazine learning; non-specific peak 0.05
mg/kg","species":"rat"},"selectivity":{"fold":"~130","vs":"(−)-deprenyl","note":null},"condition":{"applies_when":"low-dose specific enhancer
range","route":"s.c.","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"in vivo
learning","citations":[{"$citation":"C12"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":null}
{"id":"e39","source":"n_raphe","target":"n_mood","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":n
ull},"via":null,"evidence":{"grade":"E6","species":"rat","system":"inferred from enhanced NA/5-HT
transmission","citations":[],"inferred":true},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":["n_lc"],"feedback":false,"blend_emergent":false,"notes
":"Antidepressant-like effect inferred from SAE/CAE actions; no dedicated BPAP depression model retrieved."}
{"id":"e40","source":"n_loco","target":"n_pd","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null
},"via":null,"evidence":{"grade":"E3","species":"rat","system":"reserpine/6-OHDA PD
models","citations":[{"$citation":"C1"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Improves reserpine-induced ptosis/hypolocomotion; candidate for early PD symptomatic therapy (preclinical)."}
{"id":"e41","source":"n_neuroprot","target":"n_pd","type":"ameliorates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":null,"evidence":{"grade":"E6","species":null,"system":"inferred neuroprotective disease-modification
hypothesis","citations":[],"inferred":true},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Disease-m
odification hypothesis; not demonstrated clinically."}
{"id":"e42","source":"n_mood","target":"n_dep","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":nul
l},"via":null,"evidence":{"grade":"E6","species":null,"system":"hypothesized (class analogy to
selegiline)","citations":[],"inferred":true},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Pare
nt-class selegiline is FDA-approved for MDD; BPAP untested clinically."}
{"id":"e43","source":"n_bpap","target":"n_aging","type":"ameliorates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"chronic low-dose
administration","route":"s.c.","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"longevity
study","citations":[{"$citation":"C4"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Knoll 'enhancer regulation' anti-aging concept; rat data only."}
{"id":"e44","source":"n_bpap","target":"n_tumor","type":"ameliorates","sign":1,"quant":{"metric":"fibromyxosarcoma manifestation","value":"7–8/40 vs 20/40
saline","unit":"incidence","assay":"rat longevity cohort","species":"rat"},"selectivity":null,"condition":{"applies_when":"chronic dosing 0.0001–0.05
mg/kg","route":"s.c.","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"in vivo longevity
cohort","citations":[{"$citation":"C4"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Brain-mediated tumor-manifestation suppression; BPAP not directly cytotoxic to tumor cells."}
{"id":"e45","source":"n_bpap","target":"n_tyr","type":"ameliorates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold
":null},"via":"NET","evidence":{"grade":"E4","species":"rat","system":"brain synaptosome
superfusion","citations":[{"$citation":"C5"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Inhibits tyramine-induced NE release; lacks tyramine-like releasing action, potentially avoiding hypertensive crisis."}
{"id":"e46","source":"n_loco","target":"n_adv","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"higher behavioral dose
range","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E6","species":null,"system":"inferred from dose-dependent locomotor
stimulation","citations":[],"inferred":true},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"No
clinical adverse-effect dataset exists for BPAP; theoretical dopaminergic overstimulation."}
## GRAPH1 overflow
{"nodes":[{"id":"n_pea","label":"β-phenylethylamine (endogenous CAE)","layer":0,"kind":"compound","note":"Endogenous enhancer/TAAR1 ligand; exemplar_of CAE
class."},{"id":"n_deprenyl","label":"(−)-deprenyl / selegiline (reference enhancer)","layer":0,"kind":"compound","note":"Clinically used PEA-derived enhancer; comparator,
exemplar_of CAE class."}],"edges":[{"id":"eo1","source":"n_pea","target":"n_cae","type":"exemplar_of","note":"Endogenous prototype enhancer/TAAR1 ligand;
PMID:29941461."},{"id":"eo2","source":"n_deprenyl","target":"n_cae","type":"exemplar_of","note":"Reference synthetic enhancer, ~130× less potent than BPAP; PMID:10588928."}]}
## GRAPH1 catalog_check
{"identification":"confirmed","corrections":["Compound identity confirmed: (−)-BPAP HCl = R-(−)-1-(benzofuran-2-yl)-2-propylaminopentane hydrochloride, a
tryptamine-derived synthetic CAE/SAE 'enhancer substance' structurally unrelated to amphetamines.","TAAR1 involvement is a functional inference ('potential agonist'); no
direct BPAP–TAAR1 binding/affinity assay was found. Catalog stating definitive 'intracellular TAAR1 (Gs) activation' overstates the evidence.","Concentration window
10^-13–10^-11 M and bell-shaped DA/GABA release confirmed for rat striatum; enhancer effect is bimodal with a second (high, ~10^-6 M) peak.","TAAR1–D2 heterodimer
hypothesis for the declining phase confirmed as the authors' proposed (not proven) mechanism.","VMAT2 interaction confirmed as Knoll's proposed principal mechanism site;
however 'PKC phosphorylation of VMAT2' specifically was NOT verified in retrieved literature and is graded as inferred (E6).","Catalog OMITTED that (−)-BPAP is also a
potent DAT/NET reuptake inhibitor (IC50 ~16–52 nM) and weak SERT inhibitor (IC50 ~640 nM), and that it blocks tyramine-induced NE release.","Catalog understated the
serotonergic (SAE) enhancer action and additional effects: neurotrophic factor (NGF/BDNF/GDNF) synthesis, neuroprotection/cytoprotection, longevity, and
tumor-manifestation suppression.","'Without amphetamine-like efflux' confirmed — enhancer effect is distinct from uptake inhibition and MAO inhibition and from
carrier-mediated release."]}
## GRAPH1 warnings
"No verified PubChem/ChEBI CID was retrieved; compound.primary_id left null to avoid inventing an identifier."
"All evidence is preclinical (rodent, ex vivo, cell culture) or class-level pharmacology; no human clinical trial or PK/PET data for BPAP were found. Clinical/indication
nodes (PD, depression) are tentative/hypothesized."
"TAAR1 as the molecular target is inferred from functional/bell-shaped data and the trace-amine-receptor hypothesis of Knoll/Miklya; direct receptor binding of BPAP is
unconfirmed (mechanism_confidence low)."
"The PKC→VMAT2 phosphorylation edge (catalog claim) is an inferred link (E6, no citation); TAAR1→PKC and Gs→cAMP→PKA coupling are drawn from class-level TAAR1
pharmacology, not BPAP-specific signaling assays."
"G-protein subtype specificity (Gs vs Gq/Gi) is derived from TAAR1 structural/BRET studies of other ligands, not BPAP."
"Metabolites of BPAP were not characterized in retrieved sources; layer 1 omitted and BPAP treated as the active species."
"Adverse-effect profile is essentially unknown; the single adverse node is inferred and not evidence-based."
## GRAPH2 schema_version
{"$graph1":"schema_version"}
## GRAPH2 compound
{"$graph1":"compound"}
## GRAPH2 summary
{"$graph1":"summary"}
## GRAPH2 nodes
{"$graph1":"nodes/n_bpap"}
{"$graph1":"nodes/n_cae"}
{"$graph1":"nodes/n_route"}
{"$graph1":"nodes/n_taar1"}
{"$graph1":"nodes/n_vmat2"}
{"$graph1":"nodes/n_dat"}
{"$graph1":"nodes/n_net"}
{"$graph1":"nodes/n_sert"}
{"$graph1":"nodes/n_gs"}
{"$graph1":"nodes/n_d2"}
{"$graph1":"nodes/n_het"}
{"$graph1":"nodes/n_camp"}
{"$graph1":"nodes/n_da"}
{"$graph1":"nodes/n_na"}
{"$graph1":"nodes/n_5ht"}
{"$graph1":"nodes/n_gaba"}
{"$graph1":"nodes/n_pka"}
{"$graph1":"nodes/n_pkc"}
{"$graph1":"nodes/n_ngf"}
{"$graph1":"nodes/n_bdnf"}
{"$graph1":"nodes/n_gdnf"}
{"$graph1":"nodes/n_exo"}
{"$graph1":"nodes/n_neuroprot"}
{"$graph1":"nodes/n_nigro"}
{"$graph1":"nodes/n_lc"}
{"$graph1":"nodes/n_raphe"}
{"$graph1":"nodes/n_gabaN"}
{"$graph1":"nodes/n_astro"}
{"$graph1":"nodes/n_hippo"}
{"$graph1":"nodes/n_loco"}
{"$graph1":"nodes/n_learn"}
{"id":"n_mood","label":"Antidepressant-like / mood-elevating
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"low","notes":"Antidepressant/ant
ianxiety-like phenotype (preclinical). Caveat: PMID:31610214 (2020) states that antidepressant/antianxiety data for BPAP specifically 'are missing,' which is in tension
with the earlier PMID:18243357 mood-model citation used in the prior patch — the strength of the mood-model evidence for BPAP should be treated as uncertain pending
source verification.","_rev":[{"turn":"t2","field":"identity_status","from":"tentative","to":"verified","applied":true,"reason":"Antidepressant-/anxiolytic-like phenotype
directly demonstrated in two rodent mood models.","citations":[{"$citation":"C13"}]},{"turn":"t3","field":"notes","from":"Antidepressant-like effect inferred from
enhanced NA/5-HT transmission; preclinical.","to":"Antidepressant/antianxiety-like phenotype (preclinical). Caveat: PMID:31610214 (2020) states that
antidepressant/antianxiety data for BPAP specifically 'are missing,' which is in tension with the earlier PMID:18243357 mood-model citation used in the prior patch — the
strength of the mood-model evidence for BPAP should be treated as uncertain pending source verification.","applied":true,"reason":"A retrieved 2020 enhancer paper
explicitly frames BPAP antidepressant/antianxiety evidence as absent, casting doubt on the confidence of the earlier upgrade.","citations":[{"$citation":"C14"}]}]}
{"$graph1":"nodes/n_pd"}
{"$graph1":"nodes/n_dep"}
{"$graph1":"nodes/n_aging"}
{"id":"n_tumor","label":"Tumor-manifestation-suppressing
effect","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":{},"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Reduced
fibromyxosarcoma manifestation in rats via a brain-mediated 'enhancer regulation' — not a direct cytotoxic effect in that longevity study (PMID:28623006). NOTE: a
SEPARATE study reports a DIRECT inhibitory effect of BPAP on lung adenocarcinoma (PMID:30734151, now captured at pn_lungca), so 'not directly cytotoxic' applies
specifically to the fibromyxosarcoma/longevity finding, not to all tumor types.","_rev":[{"turn":"t3","field":"notes","from":"Reduced fibromyxosarcoma manifestation in
rats; not a direct cytotoxic effect.","to":"Reduced fibromyxosarcoma manifestation in rats via a brain-mediated 'enhancer regulation' — not a direct cytotoxic effect in
that longevity study (PMID:28623006). NOTE: a SEPARATE study reports a DIRECT inhibitory effect of BPAP on lung adenocarcinoma (PMID:30734151, now captured at pn_lungca),
so 'not directly cytotoxic' applies specifically to the fibromyxosarcoma/longevity finding, not to all tumor types.","applied":true,"reason":"New primary paper on lung
adenocarcinoma shows a direct antineoplastic action that the original note appeared to exclude in general terms.","citations":[{"$citation":"C15"}]}]}
{"$graph1":"nodes/n_tyr"}
{"$graph1":"nodes/n_adv"}
{"id":"pn_bcl2","label":"Bcl-2 (anti-apoptotic)","layer":6,"kind":"gene","primary_id":null,"xrefs":{"HGNC":"BCL2"},"identity_status":"verified","tier":"secondary","mechan
ism_confidence":"medium","notes":"Induced by R-(−)-BPAP in SH-SY5Y dopaminergic cells; mediates anti-apoptotic effect (PMID:15102525).","_p2":"t2"}
{"id":"pn_mito","label":"Mitochondrial membrane potential stabilization /
anti-apoptosis","layer":7,"kind":"cellular_process","primary_id":"GO:0051881","xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","
notes":"R-(−)-BPAP directly stabilizes ΔΨm and prevents mitochondrial permeability transition; stereoselective (dextrorotatory analogues prevented MPT, levorotatory did
not) (PMID:15102525).","_p2":"t2"}
{"id":"pn_sigma","label":"Sigma (σ) binding
site","layer":2,"kind":"target_protein","primary_id":null,"xrefs":{},"identity_status":"unverified","tier":"minor","mechanism_confidence":"low","notes":"Off-target
HYPOTHESIS by scaffold analogy: the parent 1-aryl-2-aminoalkane (−)PPAP is a high-affinity selective sigma ligand (IC50 24 nM); BPAP itself has NOT been tested at sigma.
Inferred only.","_p2":"t2"}
{"id":"pn_anxdep","label":"Improved social interaction / anxiety / sensorimotor gating (PPI) / fear
learning","layer":9,"kind":"phenotype","primary_id":null,"xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Chronic
(−)-BPAP ameliorated social-interaction deficit, prepulse inhibition and tone-cue fear learning in olfactory-bulbectomized rats; effect blocked by dopamine receptor
antagonists (PMID:18243357).","_p2":"t2"}
{"id":"pn_addiction","label":"Methamphetamine relapse / substance-use disorder
(investigational)","layer":10,"kind":"indication","primary_id":"MONDO:0005632","xrefs":{},"identity_status":"tentative","tier":"secondary","mechanism_confidence":"medium"
,"notes":"Candidate anti-relapse agent; preclinical only.","_p2":"t2"}
{"id":"pn_lowabuse","label":"Low intrinsic abuse/reinforcing
liability","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":{},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"(−)-B
PAP alone neither reinstated methamphetamine-seeking nor altered methamphetamine self-administration; consistent with activity-dependent (non-efflux) mechanism.","_p2":"t2"}
{"id":"pn_glu","label":"Glutamatergic
transmission","layer":4,"kind":"second_messenger","primary_id":"ChEBI:29987","xrefs":{},"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":
"Synthetic enhancer compounds reported to influence glutamate transmission in addition to biogenic amines (PMID:31610214); whether the effect is specifically attributable
to BPAP (vs sibling enhancers) and its direction are not resolvable from the abstract.","_p2":"t3"}
{"id":"pn_stress","label":"Altered stress-axis reactivity (HPA /
corticosterone)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":{},"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Enhancer-cla
ss effect on stress response reported (PMID:31610214); BPAP-specific attribution and direction uncertain from excerpt.","_p2":"t3"}
{"id":"pn_lungca","label":"Lung adenocarcinoma (direct antineoplastic,
investigational)","layer":10,"kind":"indication","primary_id":"MONDO:0005097","xrefs":{},"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes"
:"Direct inhibitory effect of (2R)-1-(1-benzofuran-2-yl)-N-propylpentan-2-amine on lung adenocarcinoma reported (PMID:30734151); this is a DIRECT antineoplastic action,
distinct from the brain-mediated tumor-manifestation-suppression captured at n_tumor. Study design not determinable from title.","_p2":"t3"}
## GRAPH2 edges
{"id":"e1","source":"n_route","target":"n_bpap","type":"delivers","sign":0,"quant":{"metric":"effective s.c. dose","value":"0.0001","unit":"mg/kg","assay":"in vivo
enhancer effect","species":"rat"},"selectivity":null,"condition":{"applies_when":"preclinical
dosing","route":"subcutaneous","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"in
vivo","citations":[{"$citation":"C1"}],"inferred":false},"tier":"primary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":null,"_tier0":"secondary"}
{"id":"e2","source":"n_bpap","target":"n_cae","type":"exemplar_of","sign":0,"quant":null,"selectivity":{"fold":"~130","vs":"(−)-deprenyl","note":"potency in shuttle-box
tetrabenazine antagonism"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"ex vivo/in
vivo","citations":[{"$citation":"C2"}],"inferred":false},"tier":"secondary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Most potent/selective known synthetic enhancer substance.","_tier0":"primary"}
{"$graph1":"edges/e3"}
{"$graph1":"edges/e4"}
{"$graph1":"edges/e5"}
{"$graph1":"edges/e6"}
{"$graph1":"edges/e7"}
{"id":"e8","source":"n_taar1","target":"n_gs","type":"upstream_activates","sign":1,"quant":null,"selectivity":{"fold":null,"vs":null,"note":"TAAR1 couples Gs, and Gq/G13
depending on ligand"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human/mouse","system":"BRET
G-protein activation assay","citations":[{"$citation":"C6"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"b
lend_emergent":false,"notes":"Canonical TAAR1 coupling; not BPAP-specific G-protein profiling.","_tier0":"primary"}
{"$graph1":"edges/e9"}
{"$graph1":"edges/e10"}
{"$graph1":"edges/e11"}
{"$graph1":"edges/e12"}
{"$graph1":"edges/e13"}
{"$graph1":"edges/e14"}
{"id":"e15","source":"n_pkc","target":"n_vmat2","type":"phosphorylates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":null,"evidence":{"grade":"E6","species":null,"system":null,"citations":[],"inferred":true},"tier":"minor","salience":0.35,"collapsed":false,"hidden_memb
ers":[],"feedback":true,"blend_emergent":false,"notes":"Remains unverified after deeper search — no primary study shows PKC phosphorylation of VMAT2 by (−)-BPAP. Edge
retained at E6/inferred. Note also that the enhancer mechanism is proven distinct from MAO-A/MAO-B inhibition and from uptake inhibition (PMID:12697274), so the release
effect is not MAO-mediated.","_rev":[{"turn":"t2","field":"notes","from":"Catalog claim (PKC phosphorylation increasing VMAT2 operation) not directly verified in
retrieved literature; inferred link between TAAR1-PKC signaling and VMAT2 modulation.","to":"Remains unverified after deeper search — no primary study shows PKC
phosphorylation of VMAT2 by (−)-BPAP. Edge retained at E6/inferred. Note also that the enhancer mechanism is proven distinct from MAO-A/MAO-B inhibition and from uptake
inhibition (PMID:12697274), so the release effect is not MAO-mediated.","applied":true,"reason":"Second-pass search confirmed the PKC→VMAT2 step is still unsupported and
clarified that MAO inhibition is not the mechanism.","citations":[{"$citation":"C9"}]}],"_tier0":"secondary"}
{"$graph1":"edges/e16"}
{"id":"e17","source":"n_vmat2","target":"n_na","type":"releases","sign":1,"quant":{"metric":"peak enhancer concentration (LC
noradrenaline)","value":"1e-13","unit":"mol/L","assay":"impulse-evoked [3H]NA release, locus
coeruleus","species":"rat"},"selectivity":null,"condition":{"applies_when":"low concentration range; second peak at ~1e-6
mol/L","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"locus coeruleus ex
vivo","citations":[{"$citation":"C8"}],"inferred":false},"tier":"secondary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Bimodal bell-shaped: peak ~1e-13 M (low range) and ~1e-6 M (high range).","_tier0":"primary"}
{"id":"e18","source":"n_vmat2","target":"n_5ht","type":"releases","sign":1,"quant":{"metric":"peak enhancer concentration (raphe
serotonin)","value":"1e-12","unit":"mol/L","assay":"impulse-evoked [3H]5-HT release, raphe","species":"rat"},"selectivity":null,"condition":{"applies_when":"low
concentration range (SAE effect)","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"raphe ex
vivo","citations":[{"$citation":"C8"}],"inferred":false},"tier":"secondary","salience":0.75,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":null,"_tier0":"primary"}
{"$graph1":"edges/e19"}
{"$graph1":"edges/e20"}
{"$graph1":"edges/e21"}
{"$graph1":"edges/e22"}
{"$graph1":"edges/e23"}
{"id":"e24","source":"n_na","target":"n_exo","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"ex
vivo","citations":[{"$citation":"C9"}],"inferred":false},"tier":"secondary","salience":0.65,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":null,"_tier0":"primary"}
{"$graph1":"edges/e25"}
{"$graph1":"edges/e26"}
{"$graph1":"edges/e27"}
{"$graph1":"edges/e28"}
{"$graph1":"edges/e29"}
{"$graph1":"edges/e30"}
{"id":"e31","source":"n_astro","target":"n_ngf","type":"expression_up","sign":1,"quant":{"metric":"minimum effective
concentration","value":"5e-5","unit":"mol/L","assay":"ELISA of conditioned medium; peak ~1e-4 M","species":"mouse"},"selectivity":null,"condition":{"applies_when":"high
concentration range","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"cultured
astrocytes","citations":[{"$citation":"C16"},{"$citation":"C17"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":fa
lse,"blend_emergent":false,"notes":null,"_rev":[{"turn":"t2","field":"evidence.citations","from":"[PMID:12679194]","to":[{"id":"PMID:12679194","title":null,"year":null},{
"id":"PMID:12147307","title":null,"year":null}],"applied":true,"reason":"Ohta 2002 adds transcription-level confirmation: (−)-BPAP raised NGF mRNA and secreted NGF up to
~120× at 0.35 mM, and actinomycin D blocked NGF induction, proving a transcriptional (not post-translational) mechanism.","citations":[{"$citation":"C18"}]}]}
{"$graph1":"edges/e32"}
{"id":"e33","source":"n_astro","target":"n_gdnf","type":"expression_up","sign":1,"quant":{"metric":"minimum effective
concentration","value":"1e-6","unit":"mol/L","assay":"ELISA; peak ~1e-4 M","species":"mouse"},"selectivity":null,"condition":{"applies_when":"high concentration
range","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"cultured
astrocytes","citations":[{"$citation":"C16"},{"$citation":"C17"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":fa
lse,"blend_emergent":false,"notes":null,"_rev":[{"turn":"t2","field":"evidence.citations","from":"[PMID:12679194]","to":[{"id":"PMID:12679194","title":null,"year":null},{
"id":"PMID:12147307","title":null,"year":null}],"applied":true,"reason":"GDNF secretion rose ~7× and GDNF induction was actinomycin-D-sensitive (transcriptional); BDNF
(~2×) mRNA also increased but was actinomycin-D-insensitive, indicating a partly post-transcriptional component for BDNF.","citations":[{"$citation":"C18"}]}]}
{"$graph1":"edges/e34"}
{"$graph1":"edges/e35"}
{"$graph1":"edges/e36"}
{"$graph1":"edges/e37"}
{"id":"e38","source":"n_nigro","target":"n_learn","type":"causes","sign":1,"quant":{"metric":"peak specific-enhancer
dose","value":"0.0001","unit":"mg/kg","assay":"shuttle-box anti-tetrabenazine learning; non-specific peak 0.05
mg/kg","species":"rat"},"selectivity":{"fold":"~130","vs":"(−)-deprenyl","note":null},"condition":{"applies_when":"low-dose specific enhancer
range","route":"s.c.","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"in vivo
learning","citations":[{"$citation":"C12"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":null,"_tier0":"secondary"}
{"id":"e39","source":"n_raphe","target":"n_mood","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"rodent mood models only (acute
forced-swim; chronic olfactory-bulbectomy / social-interaction); no human or clinical
data","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"inferred from enhanced NA/5-HT
transmission","citations":[{"$citation":"C13"},{"$citation":"C14"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":["n_lc"],"feedback"
:false,"blend_emergent":false,"notes":"Antidepressant-like effect inferred from SAE/CAE actions; no dedicated BPAP depression model
retrieved.","_rev":[{"turn":"t2","field":"evidence.grade","from":"E6","to":"E3","applied":true,"reason":"Antidepressant-like effect is no longer inferred: acute (−)-BPAP
reduced forced-swim immobility and chronic dosing reversed stress/OB-induced social-interaction deficits,
dopamine-antagonist-sensitive.","citations":[{"$citation":"C13"}]},{"turn":"t2","field":"evidence.inferred","from":true,"to":false,"applied":true,"reason":"Now supported
by a direct in vivo mood-model study.","citations":[{"$citation":"C13"}]},{"turn":"t4","field":"condition.applies_when","from":null,"to":"rodent mood models only (acute
forced-swim; chronic olfactory-bulbectomy / social-interaction); no human or clinical data","applied":true,"reason":"Reconciles the tension between PMID:18243357 (direct
rodent antidepressant/antianxiety evidence, E3) and PMID:31610214's statement that BPAP antidepressant/antianxiety data 'are missing' — the latter is best read as
referring to the broader/clinical evidence base. Scoping the edge to rodent models keeps the two consistent without altering the
grade.","citations":[{"$citation":"C13"},{"$citation":"C14"}]}],"_tier0":"secondary"}
{"$graph1":"edges/e40"}
{"$graph1":"edges/e41"}
{"id":"e42","source":"n_mood","target":"n_dep","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":nul
l},"via":null,"evidence":{"grade":"E3","species":null,"system":"hypothesized (class analogy to
selegiline)","citations":[{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Parent-class selegiline is FDA-approved for MDD; BPAP untested
clinically.","_rev":[{"turn":"t2","field":"evidence.grade","from":"E6","to":"E3","applied":true,"reason":"Depression as a candidate indication is now supported by direct
animal-model efficacy rather than only class analogy to
selegiline.","citations":[{"$citation":"C13"}]},{"turn":"t2","field":"evidence.inferred","from":true,"to":false,"applied":true,"reason":"Direct study now
available.","citations":[{"$citation":"C13"}]}],"_tier0":"secondary"}
{"id":"e43","source":"n_bpap","target":"n_aging","type":"ameliorates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"chronic low-dose
administration","route":"s.c.","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"longevity
study","citations":[{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Knoll 'enhancer regulation' anti-aging concept; rat data only.","_tier0":"secondary"}
{"id":"e44","source":"n_bpap","target":"n_tumor","type":"ameliorates","sign":1,"quant":{"metric":"fibromyxosarcoma manifestation","value":"7–8/40 vs 20/40
saline","unit":"incidence","assay":"rat longevity cohort","species":"rat"},"selectivity":null,"condition":{"applies_when":"chronic dosing 0.0001–0.05
mg/kg","route":"s.c.","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"in vivo longevity
cohort","citations":[{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Brain-mediated tumor-manifestation suppression; BPAP not directly cytotoxic to tumor cells.","_tier0":"minor"}
{"id":"e45","source":"n_bpap","target":"n_tyr","type":"ameliorates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold
":null},"via":"NET","evidence":{"grade":"E4","species":"rat","system":"brain synaptosome
superfusion","citations":[{"$citation":"C5"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Inhibits tyramine-induced NE release; lacks tyramine-like releasing action, potentially avoiding hypertensive crisis.","_tier0":"minor"}
{"$graph1":"edges/e46"}
{"id":"p1","source":"n_bpap","target":"pn_bcl2","type":"expression_up","sign":1,"quant":null,"selectivity":{"fold":null,"vs":null,"note":"propargyl/propyl substitution
and R-(−) configuration increase potency"},"condition":{"applies_when":"against NM(R)salsolinol-induced
apoptosis","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"SH-SY5Y dopaminergic
neuroblastoma","citations":[{"$citation":"C19"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emerge
nt":false,"notes":null,"_p2":"t2"}
{"id":"p2","source":"n_bpap","target":"pn_mito","type":"upstream_activates","sign":1,"quant":null,"selectivity":{"fold":null,"vs":null,"note":"stereoselective
mitochondrial stabilization"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"SH-SY5Y
cells","citations":[{"$citation":"C19"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Direct stabilization of ΔΨm, independent of neurotrophin induction.","_p2":"t2"}
{"id":"p3","source":"pn_bcl2","target":"pn_mito","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_
threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"SH-SY5Y
cells","citations":[{"$citation":"C19"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":null,"_p2":"t2"}
{"id":"p4","source":"pn_mito","target":"n_neuroprot","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"SH-SY5Y
cells","citations":[{"$citation":"C19"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":null,"_p2":"t2"}
{"id":"p5","source":"n_bpap","target":"n_neuroprot","type":"upstream_activates","sign":1,"quant":{"metric":"cytoprotective concentration range","value":"1e-15 to
1e-4","unit":"mol/L","assay":"propidium iodide / Alamar Blue after 1 h hypoxia +
reoxygenation","species":"human/rat"},"selectivity":null,"condition":{"applies_when":"hypoxia-reoxygenation
injury","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human/rat","system":"human brain capillary endothelial cells (HBEC) and PC12
cells","citations":[{"$citation":"C20"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Bimodal cytoprotection (fM–pM specific and µM–mM non-specific ranges); confirms the PMID:16624331 note left inferred in the first pass.","_p2":"t2"}
{"id":"p6","source":"n_bpap","target":"pn_sigma","type":"binds","sign":0,"quant":{"metric":"sigma IC50 of parent (−)PPAP (not
BPAP)","value":"24","unit":"nM","assay":"radioligand sigma binding","species":null},"selectivity":{"fold":">300","vs":"PCP/D1/D2 sites (for (−)PPAP)","note":"value is for
the scaffold analogue (−)PPAP, not BPAP"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E6","species":null,"system"
:"scaffold analogy only","citations":[{"$citation":"C21"}],"inferred":true},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_em
ergent":false,"notes":"Hypothesized off-target: the closely related 1-phenyl-2-propylaminopentane (−)PPAP is a selective sigma ligand; BPAP has not been assayed at sigma,
so this is inferred (E6) from structure, cited to the PPAP paper only.","_p2":"t2"}
{"id":"p7","source":"n_da","target":"pn_anxdep","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"chronic
administration","route":"systemic","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat/mouse","system":"olfactory-bulbectomized rat;
forced-swim/social-interaction models","citations":[{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback"
:false,"blend_emergent":false,"notes":"Ameliorating effect on social interaction blocked by dopamine receptor antagonists → dopaminergic mediation; also improved PPI,
fear learning and (trend) sexual dysfunction.","_p2":"t2","_tier0":"secondary"}
{"id":"p8","source":"pn_anxdep","target":"n_dep","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"comorbid anxiety/depression poorly
responsive to imipramine","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat/mouse","system":"mood-disorder animal
models","citations":[{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p9","source":"n_da","target":"pn_addiction","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"cue- and priming-induced
reinstatement of methamphetamine seeking","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"intravenous
self-administration / reinstatement
model","citations":[{"$citation":"C22"}],"inferred":false},"tier":"primary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Repeated and acute (−)-BPAP attenuated reinstatement; D1-like activation implicated but D1/D2 antagonists did not reverse BPAP's effect, so exact locus is
unresolved.","_p2":"t2","_tier0":"secondary"}
{"id":"p10","source":"n_bpap","target":"pn_lowabuse","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshol
d":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"methamphetamine
self-administration/reinstatement","citations":[{"$citation":"C22"}],"inferred":false},"tier":"primary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":fa
lse,"blend_emergent":false,"notes":"No self-reinstatement and no change in self-administration → distinct from amphetamine-type reinforcers, consistent with
activity-dependent (non-efflux) release enhancement.","_p2":"t2","_tier0":"secondary"}
{"id":"p11","source":"n_5ht","target":"n_adv","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"combined
dopaminergic/noradrenergic/serotonergic enhancement","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E6","species":null,"system":"inferred from
monoaminergic pharmacology","citations":[],"inferred":true},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Theoretical activation-type effects (insomnia/agitation/serotonergic overactivity); no BPAP-specific adverse dataset exists. Inferred only.","_p2":"t2"}
{"id":"p12","source":"n_bpap","target":"pn_glu","type":"increases_level","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"enhancer-class action
beyond biogenic amines","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"in vivo / behavioral neurochemistry (excerpt
only)","citations":[{"$citation":"C14"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Sign left 0: excerpt establishes that enhancers influence glutamate transmission but does not give BPAP-specific direction/magnitude.","_p2":"t3"}
{"id":"p13","source":"n_bpap","target":"pn_stress","type":"causes","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"enhancer-class action on stress
response","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"in vivo stress paradigm (excerpt
only)","citations":[{"$citation":"C14"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Direction of stress-axis modulation not specified in excerpt; attribution to BPAP specifically not confirmed.","_p2":"t3"}
{"id":"p14","source":"pn_glu","target":"pn_anxdep","type":"upstream_activates","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dos
e_threshold":null},"via":null,"evidence":{"grade":"E6","species":null,"system":"inferred link between glutamatergic modulation and mood/anxiety
phenotype","citations":[],"inferred":true},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Mechanist
ic hypothesis that enhancer-induced glutamatergic changes contribute to the antidepressant/antianxiety phenotype; no direct causal study.","_p2":"t3"}
{"id":"p15","source":"n_bpap","target":"pn_lungca","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"direct action on lung
adenocarcinoma cells/tumor","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":null,"system":"lung adenocarcinoma model (design not
determinable from title)","citations":[{"$citation":"C15"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":"Graded E4 as a conservative floor (in vitro assumed); would be E3 if in vivo. Establishes a DIRECT antineoplastic action, unlike the indirect
brain-mediated suppression at n_tumor.","_p2":"t3"}
## GRAPH2 overflow
{"nodes":[{"id":"n_pea","label":"β-phenylethylamine (endogenous CAE)","layer":0,"kind":"compound","note":"Endogenous enhancer/TAAR1 ligand; exemplar_of CAE
class."},{"id":"n_deprenyl","label":"(−)-deprenyl / selegiline (reference enhancer)","layer":0,"kind":"compound","note":"Clinically used PEA-derived enhancer; comparator,
exemplar_of CAE class."}],"edges":[{"id":"eo1","source":"n_pea","target":"n_cae","type":"exemplar_of","note":"Endogenous prototype enhancer/TAAR1 ligand;
PMID:29941461.","_tier0":null,"tier":"minor"},{"id":"eo2","source":"n_deprenyl","target":"n_cae","type":"exemplar_of","note":"Reference synthetic enhancer, ~130× less
potent than BPAP; PMID:10588928.","_tier0":null,"tier":"minor"}]}
## GRAPH2 catalog_check
{"$graph1":"catalog_check"}
## GRAPH2 warnings
{"$graph1":"warnings"}
## GRAPH2 pass2
{"turns":[{"turn":"t2","name":"audit","article_id":"<id>","truncated":false,"summary":"Upgraded the antidepressant/anxiolytic branch from
inferred (E6) to E3 and marked n_mood verified — Tsunekawa 2008 (PMID:18243357) directly shows dopamine-dependent efficacy in forced-swim and olfactory-bulbectomy models,
plus PPI, fear-learning and sexual-function benefits.\nAdded a substance-use/anti-relapse indication and an explicit low-abuse-liability node from Hiranita 2010
(PMID:19883738): BPAP attenuates methamphetamine reinstatement yet is itself non-reinforcing.\nAdded a concrete neuroprotection cascade (Bcl-2 induction → mitochondrial
ΔΨm stabilization → cytoprotection) from Maruyama 2004 (PMID:15102525), and confirmed the previously-inferred hypoxia/reoxygenation cytoprotection edge with Denes 2006
(PMID:16624331).\nDocumented a transcription-level mechanism for neurotrophin induction (actinomycin-D-sensitive NGF/GDNF mRNA up, Ohta 2002 PMID:12147307) and a
scaffold-based sigma off-target hypothesis (E6, from (−)PPAP, PMID:1965044).\nTwo key negatives clarified: BPAP's release effect is NOT MAO-mediated (PMID:12697274), and
recreational \"benzo fury\" toxicology involves different aminopropylbenzofurans and must not be attributed to
BPAP.","counts":{"add_nodes":6,"add_edges":11,"revise":8,"retract":0,"verdicts":0}},{"turn":"t3","name":"literature","article_id":"<id>","
truncated":false,"summary":"Only 2 of 15 papers are actually the enhancer compound; 10 are Bisphenol AP (an unrelated endocrine-disrupting bisphenol) and one is bilevel
positive-airway-pressure — a critical homonym trap now documented so none of their hormonal/inflammatory/genotoxic effects are wrongly attributed to (−)-BPAP.\n\nAdded a
DIRECT antineoplastic action against lung adenocarcinoma (PMID:30734151) and revised n_tumor, since the original graph implied BPAP was \"not directly cytotoxic\" — that
caveat now applies only to the fibromyxosarcoma/longevity finding.\n\nAdded weak, low-salience glutamate-transmission and stress-axis edges (PMID:31610214), explicitly
flagged because the excerpt neither confirms BPAP-specific attribution nor the direction of effect.\n\nFlagged a contradiction: PMID:31610214 (2020) states BPAP
antidepressant/antianxiety data \"are missing,\" which is in tension with the prior patch's E3 upgrade via PMID:18243357 — n_mood note updated and that earlier citation
should be re-verified.\n\nNo retractions; the bisphenol papers confirm rather than overturn the prior endocrine negative, because they concern a different
compound.","counts":{"add_nodes":3,"add_edges":4,"revise":2,"retract":0,"verdicts":15}},{"turn":"t4","name":"finalize","article_id":"<id>"
,"truncated":false,"summary":"Re-tiered to a readable core of 35 nodes / 42 edges (12 primary, 30 secondary), well under the 40-node / 60-edge caps; the remaining 19
edges (SERT branch, PKA/PKC-VMAT2 inferred steps, sigma, glutamate/stress, learning, hippocampal, lung-adenocarcinoma, and all E6 inferred/adverse edges) drop to
minor.\n\nPrimary spine = route→compound→VMAT2/TAAR1→dopamine release→activity-dependent exocytosis→nigrostriatal circuit→locomotion→Parkinson's, plus the
directly-evidenced clinical endpoints (longevity, tumor-manifestation suppression, anti-relapse, low abuse liability).\n\nMood/anxiety contradiction reconciled by scoping
e39 to rodent models only (no grade change), since item-1 validation confirms both the 2008 mood-model paper and the 2020 \"data are missing\" paper are real — the latter
read as referring to human/clinical evidence.\n\nTumor edges reconciled as non-contradictory: brain-mediated fibromyxosarcoma suppression (indirect) versus direct
lung-adenocarcinoma inhibition are different tumors and mechanisms.\n\nNo unverified citations, no schema problems, and no retractions were required this
pass.","counts":{"add_nodes":0,"add_edges":0,"revise":1,"retract":0,"verdicts":0,"retier":{"primary":12,"secondary":30,"changed":19,"unknown":0},"reconciled":3}}],"verdic
ts":[{"pmid":"39603224","used":false,"access":"excerpt_only","reason":"Bisphenol AP (environmental toxicant) in Drosophila, not the enhancer benzofuranylalkylamine.
Different compound; does not transfer.","turn":"t3"},{"pmid":"41820035","used":false,"access":"excerpt_only","reason":"BPAP = bilevel positive airway pressure (OSA
ventilation guideline). Not the compound.","turn":"t3"},{"pmid":"42385970","used":false,"access":"excerpt_only","reason":"Bisphenol AP hepatotoxicity in 3D HepG2.
Different compound.","turn":"t3"},{"pmid":"36696922","used":false,"access":"excerpt_only","reason":"Bisphenol AP microglial neuroinflammation in mice. Different
compound.","turn":"t3"},{"pmid":"39473470","used":false,"access":"excerpt_only","reason":"Bisphenol AP developmental toxicity/transcriptomics in zebrafish. Different
compound.","turn":"t3"},{"pmid":"37269611","used":false,"access":"excerpt_only","reason":"Bisphenol derivatives (incl. Bisphenol AP) neurotoxicity in Drosophila.
Different compound; estrogen-related receptor effect not transferable.","turn":"t3"},{"pmid":"31610214","used":true,"access":"excerpt_only","reason":"Genuinely the
enhancer (BPAP named by IUPAC). Supports low-confidence glutamate-transmission and stress-response edges (p12/p13); also flags that BPAP antidepressant/antianxiety data
are described as missing, prompting a caution revision to n_mood.","turn":"t3"},{"pmid":"33216475","used":false,"access":"excerpt_only","reason":"LINS01007, a distinct
benzofuranylmethyl-piperazine H4R antagonist. Different compound.","turn":"t3"},{"pmid":"36502987","used":false,"access":"excerpt_only","reason":"Bisphenol AP
GPER-dependent neurocytotoxicity. Different compound.","turn":"t3"},{"pmid":"37049848","used":false,"access":"excerpt_only","reason":"Bisphenol AP/BPC hepatotoxicity in
3D HepG2. Different compound.","turn":"t3"},{"pmid":"40107642","used":false,"access":"title_only","reason":"Hypericum meroterpenoids; unrelated to BPAP
entirely.","turn":"t3"},{"pmid":"30734151","used":true,"access":"title_only","reason":"Exact IUPAC name = the enhancer compound. Supports a new direct-antineoplastic
(lung adenocarcinoma) node/edge (pn_lungca/p15) and revision of n_tumor. Design not determinable from title, graded E4
conservatively.","turn":"t3"},{"pmid":"28591870","used":false,"access":"excerpt_only","reason":"Bisphenol A alternatives activating ERα in breast cancer cells. Different
compound class.","turn":"t3"},{"pmid":"27047331","used":false,"access":"excerpt_only","reason":"Estrogenic BPA analogs in zebrafish brain. Bisphenols, not the
enhancer.","turn":"t3"},{"pmid":"40987112","used":false,"access":"excerpt_only","reason":"Genotoxicity of BPA and alternatives in zebrafish hepatic cells. Bisphenols, not
the enhancer.","turn":"t3"}],"searched_not_found":[{"topic":"Direct MAO-A/MAO-B inhibition by BPAP","detail":"Searched MAO inhibition; found that the enhancer effect is
explicitly dissociated from MAO inhibition — neither clorgyline (MAO-A) nor lazabemide (MAO-B) reproduced the release enhancement (PMID:12697274). A related benzofuranyl
amine (bifemelane, PMID:3335842) inhibits MAO, but that is a different compound. No evidence BPAP is a clinically relevant MAO inhibitor; no MAO edge
added.","turn":"t2"},{"topic":"Hormone effects (prolactin, cortisol, thyroid, sex hormones)","detail":"Searched hormone/prolactin effects; no BPAP-specific endocrine data
found. A D2-heterodimer mechanism could theoretically alter prolactin, and the TAAR1 ligand 3-iodothyronamine has thyroid-related actions (PMID:17088868), but no direct
BPAP measurement exists. Only a non-quantified trend toward improved sexual function in OB rats was reported (PMID:18243357).","turn":"t2"},{"topic":"Human clinical
trials / PK / PET","detail":"Searched clinical, augmentation, and open-label use; no human trials of BPAP were found. All evidence remains preclinical. (Selegiline, the
parent-class agent, is the only CAE/SAE in clinical use.)","turn":"t2"},{"topic":"Chronic-dosing tolerance, receptor desensitization/downregulation,
withdrawal/rebound","detail":"Searched chronic administration and desensitization; no dedicated tolerance/withdrawal study found. The only concentration-dependent
'switch-off' described is the acute bell-shaped TAAR1→D2 heterodimerization mechanism (PMID:39903411), not chronic downregulation. Chronic efficacy without tolerance was
implied in mood models (PMID:18243357) but not formally tested.","turn":"t2"},{"topic":"Motor adverse effects (akathisia, EPS, dyskinesia)","detail":"Searched
EPS/dyskinesia; no BPAP data. Dopaminergic locomotor stimulation is D1-dependent and self-limiting/bell-shaped, and BPAP lacks amphetamine-like efflux, so classic
stimulant EPS/dyskinesia were neither reported nor tested. Left as inferred only.","turn":"t2"},{"topic":"Abuse liability / reward","detail":"Addressed positively rather
than negatively: BPAP itself was non-reinforcing (no self-reinstatement, no change in methamphetamine self-administration) and attenuated relapse (PMID:19883738). Note:
recreational 'benzo fury' toxicology (PMID:25345418, PMID:30723925, PMID:28714411) concerns 2-aminopropylbenzofurans (5-APB/6-APB), which are structurally distinct from
BPAP; those stimulant/serotonergic toxicities must NOT be attributed to BPAP.","turn":"t2"},{"topic":"Russian/Eastern-European bioregulator literature","detail":"Searched
translated Eastern-bloc gerontology/neurochemistry sources; no BPAP-specific entries retrieved. The longevity/tumor-suppression data (PMID:28623006) and
enhancer-regulation concept originate from Knoll's Hungarian group, already captured. No additional peptide-bioregulator crossover literature on BPAP
found.","turn":"t2"},{"topic":"Direct in-silico docking of BPAP at TAAR1/DAT/VMAT2","detail":"Searched computational docking; no published BPAP docking study found. TAAR1
structural/BRET data exist for other ligands (DOI:10.1038/s41586-023-06804-z) but not for BPAP. TAAR1 target assignment remains a functional
inference.","turn":"t2"},{"topic":"MAJOR HOMONYM WARNING — 'BPAP' = Bisphenol AP","detail":"The majority of the supplied hits (PMID:39603224, 42385970, 36696922,
39473470, 37269611, 36502987, 37049848, 28591870, 27047331, 40987112) concern BISPHENOL AP, an environmental endocrine-disrupting bisphenol (estrogenic/GPER activation,
microglial inflammation, developmental/genotoxic effects in Drosophila/zebrafish/HepG2). These are a chemically unrelated compound and DO NOT transfer to the enhancer
(2R)-1-(1-benzofuran-2-yl)-N-propylpentan-2-amine. No edges added from any of them.","turn":"t3"},{"topic":"MAJOR HOMONYM WARNING — 'BPAP' = bilevel positive airway
pressure","detail":"PMID:41820035 (OSA guideline) uses BPAP for the ventilation modality (with CPAP/APAP), not the drug.
Rejected.","turn":"t3"},{"topic":"Endocrine/hormone effects of the enhancer BPAP","detail":"The previous patch's negative (no BPAP-specific endocrine data) STANDS. The
hormone/estrogenic findings in this batch (e.g., PMID:37269611 estrogen-related receptor upregulation; PMID:36502987 GPER Ca2+; PMID:27047331, PMID:28591870 ERα) are all
Bisphenol AP or other bisphenols, not the enhancer, so they do not fill that gap.","turn":"t3"},{"topic":"Glutamate transmission and stress-axis effects of the enhancer
BPAP","detail":"Newly identified via PMID:31610214: enhancer compounds influence glutamate transmission and stress response. Added as low-salience edges (p12/p13);
however the excerpt does not confirm the effect is BPAP-specific (vs sibling enhancers) nor its direction. This partially fills the prior 'glutamate not searched' gap but
remains weak.","turn":"t3"},{"topic":"Antidepressant/antianxiety evidence for BPAP","detail":"CONTRADICTION flag: PMID:31610214 (2020) states BPAP
antidepressant/antianxiety data 'are missing,' which conflicts with the prior patch's upgrade of n_mood/e39/e42 to E3 via PMID:18243357 (2008). n_mood note updated to
reflect this uncertainty; the 2008 citation should be independently re-verified before treating the mood-model evidence as solid.","turn":"t3"},{"topic":"Direct
antineoplastic activity of the enhancer BPAP","detail":"Newly identified via PMID:30734151 (lung adenocarcinoma inhibition, exact IUPAC name matches). Added as
pn_lungca/p15 and used to revise n_tumor. This is genuinely our compound, unlike the bisphenol cancer papers (PMID:28591870, breast cancer ERα) which are Bisphenol A
alternatives.","turn":"t3"},{"topic":"H4R / histamine-receptor activity of BPAP","detail":"PMID:33216475 concerns LINS01007, a benzofuran-2-ylmethyl-piperazine H4R
antagonist — a different scaffold and compound. No H4R edge added for
BPAP.","turn":"t3"}],"conflicts":[],"unresolved":[],"reconciled":[{"edges":["e39","e42","p7","p8"],"resolution":"Mood/anxiety branch: PMID:18243357 (2008) provides direct
rodent mood-model evidence (E3) while PMID:31610214 (2020) states BPAP antidepressant/antianxiety data 'are missing'. Item-1 validation confirms both citations resolve as
real papers, so neither is retracted. Resolved by condition-scoping e39 to rodent models only; the 'missing' statement is read as pertaining to human/clinical evidence.
Grades for e39/e42/p7/p8 left at E3 since direct animal data outrank a passing framing statement; n_mood and pn_anxdep remain as last set, with the existing caution notes
retained. All four edges fall below the primary/secondary core (minor tier).","turn":"t4"},{"edges":["e44","p15"],"resolution":"Tumor effects: e44 (brain-mediated
'enhancer regulation' suppressing fibromyxosarcoma manifestation, explicitly NOT direct cytotoxicity; PMID:28623006) and p15 (DIRECT inhibition of lung adenocarcinoma;
PMID:30734151) are not contradictory — they are different tumor types and distinct mechanisms. Kept separate via n_tumor's revised note (turn 3); e44 stays primary (E3,
longevity cohort), p15 stays minor (E4 conservative floor, direct antineoplastic).","turn":"t4"},{"edges":["e46","p11"],"resolution":"Adverse-activation edges (locomotor
overstimulation and serotonergic/activation-type effects) target n_adv with the same sign; both are E6 inferred with no BPAP-specific adverse dataset. No conflict —
retained together at minor tier as clearly-labelled theoretical adverse effects.","turn":"t4"}]}
## GRAPH2 akathisia
{"$rawRecord":true}
## Historical v2 selections — challenge, not ground truth
{"id":"bpap","st":{"acute":{"anti":[{"s":"mech","i":3,"prov":"direct","why":"Counteracts VMAT2 depletion (tetrabenazine/reserpine) - opposes a class 'capable of inducing
akathisia/parkinsonism'"},{"s":"inv","i":1,"prov":"direct","why":"Animal: 'reverses reserpine-induced hypolocomotion', L-DOPA-sparing; parkinsonism models, not
BPAP-induced EPS"},{"s":"mech","i":4,"prov":"class","why":"Class: TAAR1 agonists 'do not induce catalepsy'; selective agonists 'reduce haloperidol-induced
catalepsy'"}],"pro":[],"ten":"Mechanism 5 itself: net direction 'untested and could be ameliorating or aggravating depending on tone' - deliberately
unresolved"},"tardive":{"anti":[],"pro":[],"ten":null},"withdrawal":{"anti":[],"pro":[],"ten":null},"chronic_persistent":{"anti":[],"pro":[],"ten":null}},"par":"Akathisia
record empty; anti anchors are depletion-reversal and class extrapolation, not akathisia data. Cross-record: selegiline 'worsened TD' vs placebo in 33 neuroleptic-TD
patients (akathisia unchanged) - monoamine potentiation can aggravate EPS."}
## Complete citation dictionary
C1: {"id":"PMID:11516435","title":"(-)-1-(Benzofuran-2-Yl)-2-Propylaminopentane Enhances Locomotor Activity in Rats Due to Its Ability to Induce Dopamine Release","year":2001}
C2: {"id":"PMID:10588928","title":"(-)1-(Benzofuran-2-Yl)-2-Propylaminopentane, [(-)BPAP], a Selective Enhancer of the Impulse Propagation Mediated Release of
Catecholamines and Serotonin in the Brain","year":1999}
C3: {"id":"PMID:39903411","title":"Regulation by Trace Amine-Associated Receptor 1 (TAAR1) of Dopaminergic-GABAergic Interaction in the Striatum: Effects of the Enhancer
Drug (-)BPAP","year":2025}
C4: {"id":"PMID:28623006","title":"A Longevity Study With Enhancer Substances (Selegiline, BPAP) Detected an Unknown Tumor-Manifestation-Suppressing Regulation in Rat
Brain","year":2017}
C5: {"id":"PMID:14659999","title":"Transporter-Mediated Actions of R-(-)-1-(Benzofuran-2-Yl)-2-Propylaminopentane","year":2003}
C6: {"id":"DOI:10.1038/s41586-023-06804-z","title":"Ligand recognition and G-protein coupling of trace amine receptor TAAR1","year":2023}
C7: {"id":"PMID:27092049","title":"Trace Amines and the Trace Amine-Associated Receptor 1: Pharmacology, Neurochemistry, and Clinical Implications","year":2016}
C8: {"id":"PMID:12204771","title":"Stimulation of the Catecholaminergic and Serotoninergic Neurons in the Rat Brain by R-(-)-1-(Benzofuran-2-Yl)-2-Propylaminopentane,
(-)-BPAP","year":2002}
C9: {"id":"PMID:12697274","title":"Analysis of the Effect of (-)-BPAP, a Selective Enhancer of the Impulse Propagation Mediated Release of Catecholamines and Serotonin in
the Brain","year":2003}
C10: {"id":"PMID:12679194","title":"Enhancer Substances: Selegiline and R-(-)-1-(Benzofuran-2-Yl)-2-Propylaminopentane [(-)-BPAP] Enhance the Neurotrophic Factor
Synthesis on Cultured Mouse Astrocytes","year":2003}
C11: {"id":"PMID:11377178","title":"Structure-Activity Studies Leading to (-)1-(Benzofuran-2-Yl)-2-Propylaminopentane, ((-)BPAP), a Highly Potent, Selective Enhancer of
the Impulse Propagation Mediated Release of Catecholamines and Serotonin in the Brain","year":2001}
C12: {"id":"DOI:10.1038/mp.2016.149","title":"The significance of selegiline/(−)-deprenyl after 50 years in research and therapy (1965–2015)","year":2016}
C13: {"id":"PMID:18243357","title":"Effects of (R)-(-)-1-(Benzofuran-2-Yl)-2-Propylaminopentane Hydrochloride [(-)-BPAP] in Animal Models of Mood Disorders","year":2008}
C14: {"id":"PMID:31610214","title":"Synthetic enhancer compounds, besides acting on biogenic amine system, influence the glutamate transmission and stress
response","year":2020}
C15: {"id":"PMID:30734151","title":"Inhibitory Effect of (2R)-1-(1-Benzofuran-2-yl)-N-propylpentan-2-amine on Lung Adenocarcinoma","year":2020}
C16: {"id":"PMID:12679194","title":null,"year":null}
C17: {"id":"PMID:12147307","title":null,"year":null}
C18: {"id":"PMID:12147307","title":"The Novel Catecholaminergic and Serotoninergic Activity Enhancer R-(-)-1-(Benzofuran-2-Yl)-2-Propylaminopentane Up-Regulates
Neurotrophic Factor Synthesis in Mouse Astrocytes","year":2002}
C19: {"id":"PMID:15102525","title":"Neuroprotective Function of R-(-)-1-(Benzofuran-2-Yl)-2-Propylaminopentane, [R-(-)-Bpap], Against Apoptosis Induced by
N-Methyl(R)salsolinol, an Endogenous Dopaminergic Neurotoxin, in Human Dopaminergic Neuroblastoma SH-SY5Y Cells","year":2004}
C20: {"id":"PMID:16624331","title":"Cytoprotective Effect of Two Synthetic Enhancer Substances, (-)-BPAP and (-)-Deprenyl, on Human Brain Capillary Endothelial Cells and
Rat PC12 Cells","year":2006}
C21: {"id":"PMID:1965044","title":"(-)PPAP: A New and Selective Ligand for Sigma Binding Sites","year":1990}
C22: {"id":"PMID:19883738","title":"A Tryptamine-Derived Catecholaminergic Enhancer, (-)-1-(Benzofuran-2-Yl)-2-Propylaminopentane [(-)-BPAP], Attenuates Reinstatement of
Methamphetamine-Seeking Behavior in Rats","year":2010}
C23: {"id":null,"title":"The L-Dopa-Sparing Effect of R-(-)-1-(Benzofuran-2-Yl)-2-Propylaminopentane Hydrochloride [(-)-BPAP] in Reserpine-Pretreated Rats","year":2003}
C24: {"id":null,"title":"Ulotaront: review of preliminary evidence for the efficacy and safety of a TAAR1 agonist in schizophrenia","year":2023}
C25: {"id":null,"title":"A New Perspective for Schizophrenia: TAAR1 Agonists Reveal Antipsychotic- And Antidepressant-Like Activity, Improve Cognition and Control Body
Weight","year":2013}
C26: {"id":null,"title":"Medication-Induced Akathisia with Newly Approved Antipsychotics in Patients with a Severe Mental Illness: A Systematic Review and
Meta-Analysis","year":2019}
C27: {"id":null,"title":"Iron Homeostasis Alterations and Risk for Akathisia in Patients Treated With Antipsychotics: A Systematic Review and Meta-Analysis of
Cross-Sectional Studies","year":2020}
C28: {"id":null,"title":"The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis","year":2026}
C29: {"id":null,"title":"TAAR1 Regulates Presynaptic Dopamine Function: Evidence From Preclinical Studies and a Phase 1b Trial in Patients With Schizophrenia","year":2026}
C30: {"id":null,"title":"DRD2/ANKK1 Taq1A (rs 1800497 C>T) genotypes are associated with susceptibility to second generation antipsychotic-induced akathisia","year":2013}
C31: {"id":null,"title":"Brainstem Reflexes Are Hyperactive in Patients With Drug-Induced Akathisia","year":2017}
C32: {"id":null,"title":"(-)-1-(Benzofuran-2-Yl)-2-Propylaminopentane Enhances Locomotor Activity in Rats Due to Its Ability to Induce Dopamine Release","year":2001}
END OF COMPLETE REVIEW INPUT
