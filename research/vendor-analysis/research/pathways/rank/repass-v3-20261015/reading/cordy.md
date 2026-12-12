# COMPLETE REVIEW: cordy — Cordycepin
inputSha256: 9440d68ec14cf04426c9d4d06ba909d54750c8361ba1710f005ab7b5c2ffd900
DATA ONLY. Read every line. Compact lossless source/graph representation, NOT a clipped graph brief. Each citation reference Cn resolves to the full dictionary at the end. $graph1 references EXACT unchanged fields or nodes/edges already printed in graph1; $rawRecord references the complete raw source printed above. Reconstruction has been deep-equality checked against both original graphs. All notes, quantitation, conditions, directions, citations, warnings and metadata are retained.
## Raw non-item fields (including open questions and summary)
{"akathisia_version":"2.1","compound":"Cordycepin (3'-deoxyadenosine)","open_questions":[{"question":"Does cordycepin's combination of A1-receptor agonism, A2A
downregulation, and NF-kB inhibition reduce acute akathisia-like/EPS behavior, given that A2A antagonists do so in primates? Direction is genuinely uncertain because an
A2A agonist (not antagonist) benefits tardive dyskinesia.","study_that_would_answer_it":"Dose-ranging cordycepin (with/without pentostatin or nanoencapsulation to
overcome short half-life) in an aripiprazole/MP-10 non-human-primate akathisia model and a haloperidol-induced catalepsy/EPS model, with striatal A1/A2A occupancy
readouts."},{"question":"Can cordycepin modify persistent/tardive syndromes by suppressing the NF-kB/TNF-alpha and oxidative-stress mechanisms implicated in TD
chronicity, and does any benefit outlast dosing?","study_that_would_answer_it":"Chronic haloperidol vacuous-chewing-movement rat model with cordycepin co-treatment and a
post-withdrawal follow-up period, measuring VCMs plus striatal TNF-alpha/NF-kB p65, SOD/MDA, and A2A expression."},{"question":"Does cordycepin-induced poly(A) polymerase
inhibition / polyadenylation change alter expression of synaptic-plasticity and inflammatory transcripts in basal-ganglia circuits relevant to drug-induced movement
disorders?","study_that_would_answer_it":"3'-end/APA sequencing of striatum from antipsychotic-exposed animals treated with cordycepin, correlating poly(A)-tail and APA
shifts in candidate genes with dyskinesia/akathisia-like
behavior."}],"_article_id":"<id>","_prompt":"AKATHISIA_PROMPT_V2_1.txt","_asked_at":"2026-10-14T22:10:34.224Z","_digest":{"nodes":28,"edge
s":25,"core_edges":45,"eps_nodes":1},"_summary":"Three plain summary lines:\n- **Cordycepin has no documented relationship—causal, protective, or therapeutic—with
akathisia or any other drug-induced movement disorder; the direct record is empty at every Sachdev state (acute, tardive, withdrawal, chronic/persistent).**[2][5]\n-
**What is documented is adjacent, not on-target:** cordycepin is a dopaminergic neuroprotectant in idiopathic PD toxin models and an adenosine analog that activates A1
receptors, lowers A2A receptor levels, inhibits NF-κB, and activates AMPK/inhibits mTOR—targets that overlap the known pathophysiology of akathisia and tardive
dyskinesia, but every link to those syndromes is inferred.[6][15][18][31991096][72]\n- **The repurposing hypothesis is testable but unresolved in direction,** since A2A
*antagonism* relieves acute akathisia/EPS whereas A2A *agonism* relieves tardive dyskinesia, and cordycepin's net basal-ganglia effect has never been
measured.[3][24]\n\nWould it help to look specifically at how adenosine A2A-targeting agents have performed in the few human trials for drug-induced movement disorders,
to gauge whether a cordycepin repurposing program has clinical precedent?"}
## Raw state metadata
{"acute":{"evidence_status":"not_studied"},"tardive":{"evidence_status":"not_studied"},"withdrawal":{"evidence_status":"not_studied"},"chronic_persistent":{"evidence_stat
us":"not_studied"}}
## ITEM acute/0 sourceSha256=0b4f43cba72ed2c2f8361014e95c5d1cfe70763e0202ffeb49d013b023ae4133
COMPLETE ITEM:
{"finding":"No cordycepin data on acute akathisia or acute drug-induced motor restlessness were located.","context":{},"grade":"","citations":[],"inferred":false}
## ITEM tardive/0 sourceSha256=8a3bb9432832d559862be74e3d6a8d35aef75d252122f26b0fe13da586355acb
COMPLETE ITEM:
{"finding":"No cordycepin data on tardive akathisia located. Adjacent (non-cordycepin) evidence shows the adenosine A2A pathway cordycepin modulates is active in tardive
dyskinesia models, so the state is mechanistically adjacent but untested with this compound.","context":{"population":"rodent haloperidol VCM
model","phenomenology":"objective"},"grade":"E3","citations":[{"$citation":"C65"}],"inferred":true}
## ITEM withdrawal/0 sourceSha256=e25066cdeb275dae43d4674ea8f5f5ee2985809a5f8123da1407b0ce5f9e7120
COMPLETE ITEM:
{"finding":"No cordycepin data on withdrawal-emergent akathisia or dyskinesia located.","context":{},"grade":"","citations":[],"inferred":false}
## ITEM chronic_persistent/0 sourceSha256=a5e3e30b2573ba1f6ee5ea67c4dc475264c8358c79629ae792d5d8ea47d86971
COMPLETE ITEM:
{"finding":"No cordycepin data on akathisia persisting beyond three months or after drug cessation located.","context":{},"grade":"","citations":[],"inferred":false}
## ITEM mech/0 sourceSha256=5aa17906e1c04543ed0b3338b573939fe167f4b1ef226d44fb2639b20a5d3bbb
COMPLETE ITEM:
{"chain":"Cordycepin enters neurons via adenosine transporters and, in rat hippocampal CA1, activates the A1 adenosine receptor (DPCPX-sensitive), presynaptically
reducing both glutamate and GABA release and lowering AMPA-receptor-mediated field responses without changing AMPAR amplitude; this is an indirect, presynaptic dampening
of excitatory transmission rather than direct GluA1 binding. Enhanced glutamatergic/AMPA transmission is a documented driver of dyskinesia, so A1-mediated suppression is
a plausible but untested counter-mechanism.","node_ids":["n_cordycepin","pn_AMPAR","pn_PFC_neuron"],"states":["tardive","chronic_persistent"],"grade":"E4","citations":[{"
$citation":"C66"},{"$citation":"C67"}],"inferred":false}
## ITEM mech/1 sourceSha256=287eeb17c9d89ef1384531a79b3d5397e8548e648d76a37d80e1e08809861946
COMPLETE ITEM:
{"chain":"Cordycepin lowers A2A-receptor protein levels in hippocampus and reverses injury-induced A2A upregulation (A1 unchanged), and docks to all four adenosine
receptors. Because selective A2A antagonists (SCH 412348, preladenant, istradefylline) attenuate aripiprazole/MP-10 akathisia-like behavior and haloperidol-induced EPS in
primates, and chronic neuroleptics upregulate striatal A2A, a cordycepin-driven reduction of A2A tone is an inferred anti-akathisia bridge — but cordycepin has not been
tested in the basal ganglia or any EPS model, and in TD an A2A agonist is instead beneficial, so direction is
unresolved.","node_ids":["n_cordycepin"],"states":["acute","tardive"],"grade":"E6","citations":[{"$citation":"C68"},{"$citation":"C69"}],"inferred":true}
## ITEM mech/2 sourceSha256=508fb78c1850b6bee4fc9fbd7d45af188773e2449abffaa90f0affaefcc9c71b
COMPLETE ITEM:
{"chain":"Cordycepin inhibits NF-kB (RelA/p65) and downstream inflammatory gene induction (TNF-alpha, IL-6, IL-1beta, iNOS) and shifts microglia toward an
anti-inflammatory phenotype. Chronic haloperidol raises striatal TNF-alpha and NF-kB p65 in parallel with orofacial dyskinesia, and neuroinflammation is proposed to help
maintain the persistent pathological state in tardive syndromes; cordycepin's NF-kB suppression is therefore an inferred disease-modifying mechanism for persistence,
untested in a drug-induced model.","node_ids":["n_cordycepin","n_NFkB","n_inflam_genes","n_macrophage"],"states":["tardive","chronic_persistent"],"grade":"E6","citations"
:[{"$citation":"C70"},{"$citation":"C71"}],"inferred":true}
## ITEM mech/3 sourceSha256=51899a7743708af7744a82564c9d23546f2c286f0f8e07443da54818952907e3
COMPLETE ITEM:
{"chain":"Cordycepin monophosphate mimics AMP to activate AMPK (alpha1), which inhibits mTORC1; in PD models this promotes autophagy, mitochondrial biogenesis and
suppression of NF-kB-driven neuroinflammation. Oxidative stress and mitochondrial dysfunction are among the best-supported mechanisms of persistent tardive syndromes, so
AMPK activation/mTOR inhibition is an inferred protective axis — but note AMPK activation can be either protective or degenerative depending on context, and none of this
has been tested in akathisia or TD.","node_ids":["n_cordycepin","n_3dAMP","n_AMPK","n_mTOR"],"states":["tardive","chronic_persistent"],"grade":"E6","citations":[{"$citati
on":"C1"},{"$citation":"C72"}],"inferred":true}
## ITEM mech/4 sourceSha256=3ce2d6955327868e2784aa3618c1bcc96ea96a4940440495aaf5dd73217059be
COMPLETE ITEM:
{"chain":"Cordycepin preserves tyrosine-hydroxylase-positive nigral neurons, striatal dopamine and metabolites, and motor function in MPTP/rotenone/6-OHDA models via
anti-apoptotic (Bax/Bcl-2, caspase-3, cytochrome c), autophagic (alpha-synuclein clearance via CacyBP/SIP) and anti-inflammatory actions. Drug-induced parkinsonism and
the ventral-striatal dopamine hypofunction hypothesized in akathisia reflect dopaminergic deficit, so dopaminergic neuroprotection is a mechanistically relevant but
condition-mismatched finding (idiopathic, not antagonist-induced,
models).","node_ids":["n_cordycepin","pn_DA_neuron","pn_pd_neuroprotect"],"states":[],"grade":"E3","citations":[{"$citation":"C73"},{"$citation":"C74"}],"inferred":false}
## ITEM mech/5 sourceSha256=f8a441b77fd50d6f378fc607c87c6b705cac6d0bbf8d73394e25f84a47e6296d
COMPLETE ITEM:
{"chain":"Cordycepin triphosphate inhibits poly(A) polymerase and shortens mRNA poly(A) tails, altering polyadenylation. Alternative-polyadenylation dysregulation (e.g.,
SNCA 3'-UTR usage, TDP-43-dependent site selection) is an emerging feature of neurodegeneration and regulates synaptic-plasticity and inflammatory transcripts central to
tardive pathophysiology; a poly(A)-based effect of cordycepin on movement-disorder gene expression is biologically plausible but entirely
unexplored.","node_ids":["n_cordycepin","n_3dATP","n_PAP","n_polyA","n_inflam_genes"],"states":["tardive","chronic_persistent"],"grade":"E6","citations":[{"$citation":"C7
5"},{"$citation":"C76"}],"inferred":true}
## ITEM bio/0 sourceSha256=585f4dc4cff7b74d4923c430e553945671a6581cd2bc0856012a9e3ccdc0bca6
COMPLETE ITEM:
{"marker":"Serum iron / ferritin","measure":"Peripheral iron indices (standardized mean difference lower in akathisia)","rationale":"Low iron is a replicated correlate of
antipsychotic-induced akathisia (iron is a tyrosine-hydroxylase cofactor and modulates D2 function); relevant as a stratifier for any cordycepin akathisia study, though
cordycepin does not act on this axis.","grade":"E1","citations":[{"$citation":"C77"}]}
## ITEM bio/1 sourceSha256=b0ee8365e77c49fdb930f7194d084cdf222772ea4ae0de0271b689947463c533
COMPLETE ITEM:
{"marker":"Adenosine A2A receptor (ADORA2A) expression and rs5751876 genotype","measure":"Striatal/peripheral A2A protein or mRNA; pharmacogenomic
variant","rationale":"Chronic neuroleptics upregulate striatal A2A; ADORA2A rs5751876 associates with akathisia and A2A expression rises with antipsychotic exposure.
Directly overlaps cordycepin's documented A2A-lowering effect, making A2A a candidate target-engagement/readout
biomarker.","grade":"E2","citations":[{"$citation":"C69"},{"$citation":"C78"}]}
## ITEM bio/2 sourceSha256=47e5421316d6dd39d1950383dbd17da901f0debc655d52b97dc415f05c65ee29
COMPLETE ITEM:
{"marker":"Oxidative-stress panel (SOD, glutathione peroxidase, catalase, malondialdehyde; MnSOD Ala-9Val)","measure":"Plasma antioxidant enzyme activity and
lipid-peroxidation product; MnSOD polymorphism","rationale":"TD patients show lower SOD/GPx/catalase and higher MDA (MDA correlates with AIMS); MnSOD variant associates
with TD susceptibility. Overlaps cordycepin's AMPK-linked antioxidant/mitochondrial actions, so could index both disease severity and cordycepin
effect.","grade":"E2","citations":[{"$citation":"C79"},{"$citation":"C80"}]}
## ITEM bio/3 sourceSha256=298a925bcf35a427e994b708e2fd0d6fd0422665503431c984b781a0a61faf1d
COMPLETE ITEM:
{"marker":"Striatal TNF-alpha and NF-kB p65","measure":"Tissue cytokine / transcription-factor levels in haloperidol dyskinesia models","rationale":"Rise in parallel with
orofacial dyskinesia under chronic typical neuroleptics; this is the exact node (NF-kB/inflammatory genes) cordycepin inhibits, making it the most direct candidate
pharmacodynamic readout for a cordycepin-in-TD experiment.","grade":"E3","citations":[{"$citation":"C70"}]}
## ITEM human/0 sourceSha256=a3dceb6f0ccbef8918df6757ae4e1220c529e13a5c95b158473b475740155184
COMPLETE ITEM:
{"type":"pharmacovigilance","finding":"No human case report, case series, cohort, trial, or pharmacovigilance signal associating cordycepin (or Cordyceps militaris) with
akathisia or any drug-induced movement disorder was located; cordycepin has no human movement-disorder data of any kind.","citations":[]}
## ITEM human/1 sourceSha256=49348bbe852bb3be66673f5b3d31b8cc2035d843ebe0278fa25b97975b682442
COMPLETE ITEM:
{"type":"cohort","finding":"Human evidence on the overlapping targets exists independently of cordycepin: ADORA2A rs5751876 associates with akathisia and antipsychotic
treatment upregulates ADORA2A expression in schizophrenia patients.","citations":[{"$citation":"C78"}]}
## ITEM human/2 sourceSha256=60a12fd5c3879598f56c0587e07b8cd36df1c8062caed05ad68b944e3c3519bf
COMPLETE ITEM:
{"type":"case_series","finding":"Human characterization of persistent/tardive akathisia (not involving cordycepin): mean duration ~2.7 years after dopamine-antagonist
discontinuation with only ~33% complete remission, establishing the persistence phenotype any repurposing hypothesis would target.","citations":[{"$citation":"C81"}]}
## ITEM inv/0 sourceSha256=bc04ef1c94d4cd55c703b3e6bedac731a9979cd8e06e435de44458002793942e
COMPLETE ITEM:
{"condition":"Akathisia (acute, tardive, withdrawal, or chronic)","what_is_documented":"No study located testing cordycepin as a cause of, protectant against, or
treatment for akathisia or motor restlessness in any population or
model.","states":["acute","tardive","withdrawal","chronic_persistent"],"grade":"","citations":[],"inferred":false}
## ITEM inv/1 sourceSha256=21b7dbde6de0bf02b116afcbfe255b4b445d850dda6f3beb36f67b4862658188
COMPLETE ITEM:
{"condition":"Tardive dyskinesia / drug-induced orofacial dyskinesia","what_is_documented":"Not studied with cordycepin. The adenosinergic system cordycepin engages is
implicated in TD models (A2A agonist CGS 21680A reduces haloperidol vacuous chewing movements via iMSN beta-arrestin signaling; adenosine and adenosine reuptake
inhibitors reduce haloperidol orofacial dyskinesia), but none of this work used
cordycepin.","states":["tardive"],"grade":"E3","citations":[{"$citation":"C65"},{"$citation":"C82"},{"$citation":"C83"}],"inferred":true}
## ITEM inv/2 sourceSha256=50edfdea062d310cc04a1f16912f180339e7b4725a3efb96096d0f284bd3222f
COMPLETE ITEM:
{"condition":"Drug-induced / antipsychotic-induced parkinsonism","what_is_documented":"Not studied with cordycepin. Cordycepin preserves nigrostriatal dopaminergic
neurons and striatal dopamine in MPTP/rotenone/6-OHDA models of idiopathic parkinsonism, which is mechanistically opposite to the dopaminergic hypofunction underlying
drug-induced parkinsonism, but it has never been tested against a dopamine-antagonist-induced
model.","states":[],"grade":"E3","citations":[{"$citation":"C72"},{"$citation":"C71"},{"$citation":"C73"}],"inferred":true}
## ITEM inv/3 sourceSha256=31dd14bc53b576fe662b1a046f8fbceecc711159607cc4e9943198af89d596d2
COMPLETE ITEM:
{"condition":"Dystonia","what_is_documented":"No source located on cordycepin and drug-induced or idiopathic dystonia.","states":[],"grade":"","citations":[],"inferred":false}
## ITEM inv/4 sourceSha256=3b16d06e45243356c5f38db132326be9233a69024786ac336c30202f057b9632
COMPLETE ITEM:
{"condition":"Tardive / withdrawal-emergent dyskinesia after drug cessation","what_is_documented":"No source located on cordycepin and withdrawal-emergent or persistent
dyskinesia.","states":["withdrawal","chronic_persistent"],"grade":"","citations":[],"inferred":false}
## GRAPH1 schema_version
"1.2"
## GRAPH1 compound
{"name":"Cordycepin","primary_id":"PubChem:6303","xrefs":["ChEBI:475808","CAS:73-03-0","DrugBank:DB12581"],"identity_status":"verified","class":"Adenosine nucleoside
analogue (3'-deoxyadenosine)","modality":"small-molecule natural product / nucleoside
prodrug","aliases":["3'-deoxyadenosine","3'-dA","9-(3-deoxy-β-D-ribofuranosyl)adenine","Cordyceps nucleoside"]}
## GRAPH1 summary
"Cordycepin is a naturally occurring 3'-deoxyadenosine that enters cells via equilibrative nucleoside transporters and is a prodrug: adenosine kinase phosphorylates it to
the active mono-, di- and triphosphate, while adenosine deaminase rapidly deaminates it to inactive 3'-deoxyinosine (short half-life). The triphosphate (3'-dATP)
competitively inhibits poly(A) polymerase (chain termination / poly(A) shortening) and RNA synthesis, the monophosphate (3'-dAMP) is an AMP-mimetic that activates AMPK,
and the parent nucleoside behaves as an adenosine-receptor (A1/A2A/A2B/A3) ligand. Downstream this converges on AMPK→mTOR inhibition, GSK-3β/β-catenin, CDK2/p53
cell-cycle arrest, NF-κB/polyadenylation-dependent anti-inflammatory effects, apoptosis of tumour cells and metabolic (browning, MASLD) benefit; clinical use is limited
by ADA-driven degradation and by combination toxicity with the ADA inhibitor pentostatin, motivating the ProTide NUC-7738."
## GRAPH1 nodes
{"id":"n_cordycepin","label":"Cordycepin
(3'-deoxyadenosine)","layer":0,"kind":"compound","primary_id":"PubChem:6303","xrefs":["ChEBI:475808"],"identity_status":"verified","tier":"primary","mechanism_confidence"
:"high","notes":"Parent nucleoside; taken up by ENT1/ENT2 (SLC29A1/2); acts directly as adenosine-receptor ligand and as prodrug for phosphorylated active species."}
{"id":"n_nuc7738","label":"NUC-7738 (3'-dAMP
ProTide)","layer":0,"kind":"formulation","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Phosphoramidate
ProTide of 3'-dAMP; ADA-resistant, hENT1/ADK-independent; cleaved by HINT1 to release 3'-dAMP. In first-in-human phase I for advanced solid tumours."}
{"id":"n_pentostatin","label":"Pentostatin (2'-deoxycoformycin)
co-administration","layer":0,"kind":"formulation","primary_id":"PubChem:439693","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","
notes":"ADA inhibitor co-given to block cordycepin deamination and raise exposure; potentiates efficacy but drives combination toxicity."}
{"id":"n_3dAMP","label":"Cordycepin monophosphate
(3'-dAMP)","layer":1,"kind":"active_species","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"AMP
analogue; AMPK-activating active species (Hawley 2020)."}
{"id":"n_3dATP","label":"Cordycepin triphosphate
(3'-dATP)","layer":1,"kind":"active_species","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"ATP
analogue lacking 3'-OH; competitive PAP inhibitor and RNA chain terminator."}
{"id":"n_3dInosine","label":"3'-deoxyinosine","layer":1,"kind":"metabolite","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confid
ence":"high","notes":"Deamination product; classically inactive, though an oral 'nucleoside rescue' pathway may re-aminate it to 3'-dAMP intracellularly."}
{"id":"n_PAP","label":"Poly(A) polymerase
(PAPOLA)","layer":2,"kind":"enzyme","primary_id":"UniProt:P51003","xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"3'-dATP
competitively inhibits, terminating poly(A) tail; higher 3'-dATP also inhibits RNA Pol I/II."}
{"id":"n_A1R","label":"Adenosine A1 receptor
(ADORA1)","layer":2,"kind":"target_protein","primary_id":"UniProt:P30542","xrefs":["GtoPdb:18","HGNC:262"],"identity_status":"verified","tier":"secondary","mechanism_conf
idence":"medium","notes":"Functional A1R activation suppresses CA1 synaptic transmission (DPCPX-reversible); docking binding energy -2.31 kcal/mol."}
{"id":"n_A2AR","label":"Adenosine A2A receptor
(ADORA2A)","layer":2,"kind":"target_protein","primary_id":"UniProt:P29274","xrefs":["GtoPdb:19"],"identity_status":"verified","tier":"secondary","mechanism_confidence":"l
ow","notes":"Docking + functional (cognition, sperm) evidence; no radioligand Ki available; docking -2.25 kcal/mol."}
{"id":"n_A3R","label":"Adenosine A3 receptor
(ADORA3)","layer":2,"kind":"target_protein","primary_id":"UniProt:P0DMS8","xrefs":["GtoPdb:21"],"identity_status":"verified","tier":"secondary","mechanism_confidence":"me
dium","notes":"Proposed anticancer receptor; Gi coupling → ↓cAMP → GSK-3β active → ↓β-catenin/cyclin D1; docking -1.58 kcal/mol."}
{"id":"n_CDK2","label":"Cyclin-dependent kinase 2
(CDK2)","layer":2,"kind":"kinase","primary_id":"UniProt:P24941","xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"medium","notes":"Direct
binding target (docking + CETSA); downregulated, driving S / G2-M arrest via CDK2/E2F2."}
{"id":"n_Gi","label":"Gi/o protein","layer":3,"kind":"transducer","primary_id":"UniProt:P63096","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_conf
idence":"medium","notes":"Couples A1R and A3R; inhibits adenylyl cyclase."}
{"id":"n_Gs","label":"Gs protein","layer":3,"kind":"transducer","primary_id":"UniProt:P63092","xrefs":[],"identity_status":"verified","tier":"minor","mechanism_confidence
":"low","notes":"Couples A2A/A2B; stimulates adenylyl cyclase."}
{"id":"n_cAMP","label":"cAMP","layer":4,"kind":"second_messenger","primary_id":"ChEBI:17489","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confide
nce":"medium","notes":"Bidirectional depending on receptor subtype engaged."}
{"id":"n_AMPK","label":"AMPK (PRKAA1, α1
catalytic)","layer":5,"kind":"kinase","primary_id":"UniProt:Q13131","xrefs":["HGNC:9376"],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","not
es":"Activated by 3'-dAMP as AMP-mimetic at γ-subunit (Hawley); direct α1/γ1 binding also proposed (Wang)."}
{"id":"n_mTOR","label":"mTOR (mTORC1)","layer":5,"kind":"kinase","primary_id":"UniProt:P42345","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confi
dence":"high","notes":"Inhibited downstream of AMPK / reduced Akt; ↓S6, ↓protein synthesis, ↑autophagy."}
{"id":"n_Akt","label":"Akt (PKB)","layer":5,"kind":"kinase","primary_id":"UniProt:P31749","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence
":"medium","notes":"Reduced phosphorylation/activity across tumour models."}
{"id":"n_GSK3b","label":"GSK-3β","layer":5,"kind":"kinase","primary_id":"UniProt:P49841","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence"
:"medium","notes":"Activated (relieved from Akt/PKA inhibition), promoting β-catenin degradation."}
{"id":"n_ERK","label":"ERK1/2 (MAPK)","layer":5,"kind":"kinase","primary_id":"UniProt:P28482","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confid
ence":"medium","notes":"Phosphorylation reduced, sensitising apoptosis in leukemia/HCC."}
{"id":"n_NFkB","label":"NF-κB (RelA/p65)","layer":6,"kind":"transcription_factor","primary_id":"UniProt:Q04206","xrefs":[],"identity_status":"verified","tier":"secondary"
,"mechanism_confidence":"medium","notes":"p65 phosphorylation/DNA-binding suppressed; central to anti-inflammatory and NUC-7738 effects."}
{"id":"n_bcatenin","label":"β-catenin
(CTNNB1)","layer":6,"kind":"transcription_factor","primary_id":"UniProt:P35222","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium"
,"notes":"Proteasomal degradation enhanced, nuclear translocation blocked (selective in leukemia)."}
{"id":"n_p53","label":"p53 (TP53)","layer":6,"kind":"transcription_factor","primary_id":"UniProt:P04637","xrefs":[],"identity_status":"verified","tier":"secondary","mecha
nism_confidence":"medium","notes":"Upregulated with DNA damage response; some effects (p21/CDK2) are p53-independent."}
{"id":"n_polyA","label":"mRNA polyadenylation / poly(A)-tail
length","layer":6,"kind":"cellular_process","primary_id":"GO:0006378","xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"PAP
inhibition shortens poly(A) tails and destabilises abundantly transcribed (e.g. inflammatory) mRNAs."}
{"id":"n_apoptosis","label":"Apoptosis
(intrinsic/caspase)","layer":7,"kind":"cellular_process","primary_id":"GO:0006915","xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high",
"notes":"Cytochrome c release, caspase-9/-3, cleaved PARP; also DR3/caspase-8 extrinsic route reported."}
{"id":"n_cellcycle_arrest","label":"Cell-cycle arrest (S /
G2-M)","layer":7,"kind":"cellular_process","primary_id":"GO:0007050","xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"↓CDK2
/cyclin A2/E1, ↑p21, Chk2-Cdc25A; phase varies by tumour type."}
{"id":"n_autophagy","label":"Autophagy /
mitophagy","layer":7,"kind":"cellular_process","primary_id":"GO:0006914","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes
":"AMPK-dependent (Compound C blocks); Parkin-mediated mitophagy in hepatocytes."}
{"id":"n_protsynth","label":"Protein synthesis /
translation","layer":7,"kind":"cellular_process","primary_id":"GO:0006412","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","not
es":"Inhibited via mTOR/4E-BP1 dephosphorylation; effect abolished in 4E-BP knockout."}
{"id":"n_inflam_genes","label":"Inflammatory gene induction
(TNFα/IL-6/IL-1β/iNOS/COX-2)","layer":7,"kind":"cellular_process","primary_id":"GO:0006954","xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence
":"high","notes":"Selectively reduced via polyadenylation block + NF-κB suppression; housekeeping mRNAs spared."}
{"id":"n_cancercell","label":"Tumour cells (leukemia, HCC, colon, cervical, pancreatic,
breast)","layer":8,"kind":"cell_tissue","primary_id":"CL:0001064","xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Converge
nt target cell of apoptosis/arrest; in vitro IC50 typically ~100–200 µM for parent cordycepin."}
{"id":"n_macrophage","label":"Macrophages
(M1→M2)","layer":8,"kind":"cell_tissue","primary_id":"CL:0000235","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"M2
polarization, ↑Arg-1/CD206/IL-10/TGF-β; also microglia, T cells, neutrophils."}
{"id":"n_neuron","label":"Hippocampal CA1 pyramidal
neurons","layer":8,"kind":"cell_tissue","primary_id":"CL:0000598","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Pres
ynaptic suppression of glutamatergic and GABAergic transmission via A1R."}
{"id":"n_WAT","label":"White adipose tissue / brown-like
adipocytes","layer":8,"kind":"cell_tissue","primary_id":"UBERON:0001013","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes
":"AMPK-dependent browning, ↑UCP1/thermogenic genes."}
{"id":"n_antitumor","label":"Antitumour / antiproliferative / antimetastatic
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"In vitro/in vivo
antitumour and anti-metastatic (↓MMP-2/9) activity; no positive stand-alone clinical trial of parent."}
{"id":"n_antiinflam","label":"Anti-inflammatory / immunomodulatory
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Robust preclinical
anti-inflammatory phenotype across sepsis, colitis, airway models."}
{"id":"n_metabolic","label":"Metabolic benefit (anti-obesity, glucose tolerance, energy
expenditure)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Weight-ga
in resistance, improved glucose tolerance in diet-induced obese mice."}
{"id":"n_neuromod","label":"Neuromodulation / cognitive
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Cognitive
improvement reported (A1/A2A-dependent); human data lacking."}
{"id":"n_anticancer_clin","label":"Clinical anticancer activity (NUC-7738 phase
I)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"medium","notes":"First-in-human
phase I: favorable safety, low-grade AEs, disease stabilization in immunotherapy-resistant tumours."}
{"id":"n_masld","label":"Improvement of MASLD / metabolic liver
disease","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0100550","xrefs":[],"identity_status":"tentative","tier":"secondary","mechanism_confidence":"medium","not
es":"Preclinical only (rodent MASLD): ↓TC/TG/AST via AMPK–Parkin mitophagy."}
{"id":"n_GItox","label":"Severe gastrointestinal
toxicity","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Emesis,
diarrhea, GI-tract necrosis — seen with cordycepin+pentostatin, dose-limiting; cordycepin alone was non-toxic in dogs."}
{"id":"n_bmtox","label":"Bone-marrow / lymphoid toxicity
(myelosuppression)","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"L
ymphopenia, thrombocytopenia, hematopoietic depletion with cordycepin+pentostatin; NUC-7738 caused bone-marrow/liver changes at 20 mg/kg/day."}
## GRAPH1 edges
{"id":"e1","source":"n_cordycepin","target":"n_3dAMP","type":"metabolized_to","sign":1,"quant":{"metric":"Km (adenosine kinase,
adenosine)","value":1,"unit":"µM","assay":"phosphotransferase","species":"human/mammalian"},"selectivity":null,"condition":{"applies_when":"intracellular after ENT1/ENT2
uptake","route":null,"dose_threshold":null},"via":"adenosine kinase (ADK, EC 2.7.1.20)","evidence":{"grade":"E4","species":"human","system":"cell lines,
LC-MS","citations":[{"$citation":"C1"},{"$citation":"C2"}],"inferred":false},"tier":"primary","salience":0.95,"collapsed":false,"hidden_members":[],"feedback":false,"blen
d_emergent":false,"notes":"Rate-limiting activation step; ADK is the initial phosphorylase."}
{"id":"e2","source":"n_cordycepin","target":"n_3dInosine","type":"metabolized_to","sign":0,"quant":{"metric":"Km (ADA1)","value":41,"unit":"µM","assay":"deamination
(human erythrocyte ADA)","species":"human"},"selectivity":{"fold":null,"vs":"adenosine (Km 25 µM)","note":"Vmax comparable to adenosine; HEK293-ADA1 Km 54.9
µM"},"condition":{"applies_when":"circulating / tissue ADA present","route":null,"dose_threshold":null},"via":"adenosine deaminase
(ADA1)","evidence":{"grade":"E4","species":"human","system":"erythrocyte / HEK293-ADA1
kinetics","citations":[{"$citation":"C2"},{"$citation":"C3"}],"inferred":false},"tier":"secondary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":"Dominant in-vivo route; drives ~1.6 min plasma half-life and poor bioavailability."}
{"id":"e3","source":"n_3dAMP","target":"n_3dATP","type":"metabolized_to","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"intracellular","route":null
,"dose_threshold":null},"via":"adenylate/nucleoside-diphosphate kinases; mitochondrial ANT/ATP synthase","evidence":{"grade":"E4","species":"human","system":"leukemic
cell lines, HPLC/LC-MS","citations":[{"$citation":"C1"},{"$citation":"C2"}],"inferred":false},"tier":"primary","salience":0.85,"collapsed":true,"hidden_members":["n_3dADP
"],"feedback":false,"blend_emergent":false,"notes":"Collapses the 3'-dADP intermediate (in overflow); 3'-dATP accumulates even at low cordycepin concentrations."}
{"id":"e4","source":"n_nuc7738","target":"n_3dAMP","type":"delivers","sign":1,"quant":null,"selectivity":{"fold":7,"vs":"parent 3'-dA (range 7–40x more
potent)","note":"ADA-resistant, ADK- and hENT1-independent"},"condition":{"applies_when":"intracellular ProTide
cleavage","route":"IV","dose_threshold":null},"via":"histidine triad nucleotide-binding protein 1 (HINT1)
cleavage","evidence":{"grade":"E2","species":"human","system":"cancer cell lines + phase I
PK","citations":[{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"note
s":"Engineered to bypass the three resistance mechanisms limiting parent cordycepin."}
{"id":"e5","source":"n_pentostatin","target":"n_3dInosine","type":"decreases_level","sign":-1,"quant":{"metric":"Ki (ADA, human
erythrocyte)","value":2.5e-12,"unit":"M","assay":"ADA inhibition","species":"human"},"selectivity":{"fold":null,"vs":null,"note":"irreversible non-selective ADA1/ADA2
inhibitor"},"condition":{"applies_when":"co-administered with cordycepin","route":null,"dose_threshold":null},"via":"adenosine deaminase
inhibition","evidence":{"grade":"E4","species":"human","system":"erythrocyte/leukemia ADA
kinetics","citations":[{"$citation":"C2"}],"inferred":false},"tier":"secondary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Blocks deamination, potentiating cordycepin exposure and RNA-synthesis inhibition (also potentiates toxicity)."}
{"id":"e6","source":"n_3dATP","target":"n_PAP","type":"inhibits_enzyme","sign":-1,"quant":{"metric":"mechanism","value":null,"unit":"competitive vs
ATP","assay":"chromatin-associated poly(A) synthesis in vitro","species":"rat/human"},"selectivity":{"fold":null,"vs":"RNA polymerase I/II","note":"selective for initial
polyadenylation at low 3'-dATP; higher levels inhibit RNA Pol
I>II"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"isolated nuclei / in vitro
PAP","citations":[{"$citation":"C5"}],"inferred":false},"tier":"primary","salience":0.9,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Chain terminator: lacks 3'-OH so incorporation stops elongation."}
{"id":"e7","source":"n_cordycepin","target":"n_A1R","type":"agonist","sign":1,"quant":{"metric":"docking binding
energy","value":-2.31,"unit":"kcal/mol","assay":"molecular docking","species":"human"},"selectivity":{"fold":null,"vs":null,"note":"functional A1R action confirmed by
DPCPX reversal"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"hippocampal CA1
whole-cell patch clamp (ex vivo)","citations":[{"$citation":"C6"}],"inferred":false},"tier":"secondary","salience":0.65,"collapsed":false,"hidden_members":[],"feedback":f
alse,"blend_emergent":false,"notes":"Effect blocked by DPCPX but not A2A/A2B/A3 antagonists."}
{"id":"e8","source":"n_cordycepin","target":"n_A2AR","type":"agonist","sign":1,"quant":{"metric":"docking binding
energy","value":-2.25,"unit":"kcal/mol","assay":"molecular
docking","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human",
"system":"docking + sperm functional assays; mouse
cognition","citations":[{"$citation":"C7"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"No radioligand Ki available; agonist role inferred from antagonist-reversal + docking."}
{"id":"e9","source":"n_cordycepin","target":"n_A3R","type":"agonist","sign":1,"quant":{"metric":"docking binding
energy","value":-1.58,"unit":"kcal/mol","assay":"molecular
docking","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human",
"system":"docking + cancer cell functional
studies","citations":[{"$citation":"C8"},{"$citation":"C9"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"b
lend_emergent":false,"notes":"A3R→Gi→↓cAMP→GSK-3β/↓β-catenin/↓cyclin D1/c-myc proposed anticancer axis."}
{"id":"e10","source":"n_cordycepin","target":"n_CDK2","type":"inhibits_enzyme","sign":-1,"quant":{"metric":"target engagement","value":null,"unit":null,"assay":"docking +
CETSA, qPCR/WB downregulation","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"
E4","species":"human","system":"cervical / pancreatic cancer
cells","citations":[{"$citation":"C10"},{"$citation":"C11"}],"inferred":false},"tier":"primary","salience":0.75,"collapsed":false,"hidden_members":[],"feedback":false,"bl
end_emergent":false,"notes":"CDK2 validated as direct target; suppresses CDK2/E2F2→TNNI2."}
{"id":"e11","source":"n_A1R","target":"n_Gi","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"GPCR pharmacology
(review)","citations":[{"$citation":"C7"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"A1R couples Gi/Go (inhibitory)."}
{"id":"e12","source":"n_A3R","target":"n_Gi","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"A3AR signaling
review","citations":[{"$citation":"C12"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"A3R–Gi inhibits adenylyl cyclase; also couples Gq/Go."}
{"id":"e13","source":"n_A2AR","target":"n_Gs","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"GPCR pharmacology
(review)","citations":[{"$citation":"C7"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"A2A/A2B couple Gs (stimulatory)."}
{"id":"e14","source":"n_Gi","target":"n_cAMP","type":"decreases_level","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":"adenylyl cyclase inhibition","evidence":{"grade":"E4","species":"human","system":"receptor signaling
review","citations":[{"$citation":"C12"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"↓cAMP→↓PKA→GSK-3β active."}
{"id":"e15","source":"n_Gs","target":"n_cAMP","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"A2A/A2B engagement (e.g.
sperm capacitation)","route":null,"dose_threshold":null},"via":"adenylyl cyclase stimulation","evidence":{"grade":"E4","species":"human","system":"sperm functional
study","citations":[{"$citation":"C7"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Opposite cAMP direction; context-dependent, hence low salience."}
{"id":"e16","source":"n_3dAMP","target":"n_AMPK","type":"activates_enzyme","sign":1,"quant":{"metric":"mechanism","value":null,"unit":null,"assay":"cell-free AMPK;
γ-subunit mutant","species":"human"},"selectivity":{"fold":null,"vs":"other cordycepin/adenine nucleotides","note":"activation correlates with 3'-dAMP content, mimics all
3 AMP effects"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"intact cells +
cell-free AMPK","citations":[{"$citation":"C1"}],"inferred":false},"tier":"primary","salience":0.9,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent"
:false,"notes":"Prodrug mechanism: 3'-dAMP is AMP-mimetic at γ-subunit; blocked by AMP-insensitive γ-mutant."}
{"id":"e17","source":"n_cordycepin","target":"n_AMPK","type":"activates_enzyme","sign":1,"quant":{"metric":"docking","value":null,"unit":null,"assay":"molecular docking
α1/γ1 near AID","species":"human/mouse"},"selectivity":{"fold":null,"vs":"α2/β2/γ2/β3/β1","note":"binds α1 and γ1 only; no change in AMP/ATP ratio, LKB1 or
CaMKK2"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"fibroblasts/HaCaT + docking
(radiation-ulcer model)","citations":[{"$citation":"C13"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"bl
end_emergent":false,"notes":"Parallel/competing mechanism to e16 (direct binding vs. 3'-dAMP prodrug); confidence low, graded honestly."}
{"id":"e18","source":"n_cordycepin","target":"n_GSK3b","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"leukemia cells
(selective vs solid tumours)","route":null,"dose_threshold":null},"via":"A3R/Gi–↓cAMP–↓Akt","evidence":{"grade":"E4","species":"human","system":"U937/K562/THP1 leukemia
cells","citations":[{"$citation":"C14"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"GSK-3β inhibitor restores β-catenin, confirming GSK-3β-mediated degradation."}
{"id":"e19","source":"n_cordycepin","target":"n_Akt","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"multiple tumour cell
lines","citations":[{"$citation":"C15"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Reduced Akt phosphorylation contributes to mTOR inhibition and GSK-3β activation."}
{"id":"e20","source":"n_Akt","target":"n_GSK3b","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"leukemia
cells","citations":[{"$citation":"C14"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Akt normally inactivates GSK-3β; loss of Akt disinhibits it."}
{"id":"e21","source":"n_Akt","target":"n_mTOR","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_th
reshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"tumour cell
signaling","citations":[{"$citation":"C15"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Akt inhibition therefore contributes to reduced mTOR activity."}
{"id":"e22","source":"n_AMPK","target":"n_mTOR","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"hepatocytes/fibroblasts in
vivo+vitro","citations":[{"$citation":"C15"},{"$citation":"C13"}],"inferred":false},"tier":"primary","salience":0.75,"collapsed":false,"hidden_members":[],"feedback":fals
e,"blend_emergent":false,"notes":"AMPK→↓mTOR (↓S6/4E-BP1); Compound C reverses."}
{"id":"e23","source":"n_cordycepin","target":"n_ERK","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"NB-4/U937 leukemia;
HCC","citations":[{"$citation":"C16"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"↓ERK1/2 phosphorylation sensitises apoptosis (opposite JNK1 activation route in overflow)."}
{"id":"e24","source":"n_mTOR","target":"n_protsynth","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":"4E-BP1","evidence":{"grade":"E4","species":"human/mouse","system":"fibroblasts; 4E-BP
knockout","citations":[{"$citation":"C15"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"mTOR promotes translation; cordycepin’s mTOR inhibition reduces protein synthesis (abolished in 4E-BP KO)."}
{"id":"e25","source":"n_AMPK","target":"n_autophagy","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":"mTOR inhibition / ULK1","evidence":{"grade":"E3","species":"mouse","system":"fibroblasts, hepatocytes
(MASLD)","citations":[{"$citation":"C17"},{"$citation":"C13"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,
"blend_emergent":false,"notes":"Compound C and AMPK siRNA block autophagy/mitophagy."}
{"id":"e26","source":"n_GSK3b","target":"n_bcatenin","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":"proteasomal degradation","evidence":{"grade":"E4","species":"human","system":"leukemia
cells","citations":[{"$citation":"C14"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Active GSK-3β promotes β-catenin degradation; ↓β-catenin→↓cyclin D1/c-myc."}
{"id":"e27","source":"n_cordycepin","target":"n_p53","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"DNA-damage-competent
cells","route":null,"dose_threshold":null},"via":"DNA damage response","evidence":{"grade":"E4","species":"human","system":"NB-4/U937 leukemia; Leydig
tumour","citations":[{"$citation":"C16"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"p53 up; however p21/CDK2 effects are partly p53-independent (JNK1/TGF-β routes)."}
{"id":"e28","source":"n_cordycepin","target":"n_NFkB","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"
dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"sepsis/colitis macrophage
models","citations":[{"$citation":"C18"}],"inferred":false},"tier":"secondary","salience":0.65,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Suppresses p65 phosphorylation/DNA-binding; NUC-7738 also hits NF-κB in patient tumours."}
{"id":"e29","source":"n_PAP","target":"n_polyA","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"airway smooth muscle / in vitro
polyadenylation","citations":[{"$citation":"C19"}],"inferred":false},"tier":"primary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergen
t":false,"notes":"PAP builds poly(A); its inhibition by 3'-dATP shortens tails (see e6)."}
{"id":"e30","source":"n_polyA","target":"n_inflam_genes","type":"upstream_activates","sign":1,"quant":null,"selectivity":{"fold":null,"vs":"housekeeping
mRNAs","note":"inflammatory mRNAs preferentially
poly(A)-dependent"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"cytokine-stimulat
ed airway smooth muscle","citations":[{"$citation":"C19"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":"Poly(A) shortening selectively reduces induction of CCL2/CXCL1/IL8 without affecting controls."}
{"id":"e31","source":"n_NFkB","target":"n_inflam_genes","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null
,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"in vivo inflammation
models","citations":[{"$citation":"C18"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Parallel NF-κB and polyadenylation routes both lower TNFα/IL-6/IL-1β/iNOS/COX-2."}
{"id":"e32","source":"n_CDK2","target":"n_cellcycle_arrest","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":
null,"dose_threshold":null},"via":"cyclin A2/E1/Cdc25A degradation","evidence":{"grade":"E4","species":"human","system":"cervical/leukemia
cells","citations":[{"$citation":"C10"},{"$citation":"C16"}],"inferred":false},"tier":"primary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"ble
nd_emergent":false,"notes":"Loss of CDK2 activity produces S / G2-M arrest (phase varies by tumour)."}
{"id":"e33","source":"n_p53","target":"n_cellcycle_arrest","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":n
ull,"dose_threshold":null},"via":"p21WAF1","evidence":{"grade":"E4","species":"human","system":"leukemia / Leydig tumour
cells","citations":[{"$citation":"C16"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"p53→p21; JNK1 provides a p53-independent p21 route (overflow)."}
{"id":"e34","source":"n_p53","target":"n_apoptosis","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"do
se_threshold":null},"via":"cytochrome c / caspase-9,-3","evidence":{"grade":"E4","species":"human","system":"NB-4/U937 leukemia
cells","citations":[{"$citation":"C16"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Intrinsic mitochondrial apoptosis; extrinsic DR3/caspase-8 route also reported (overflow)."}
{"id":"e35","source":"n_bcatenin","target":"n_cancercell","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"leukemia /
Wnt-driven cells","route":null,"dose_threshold":null},"via":"cyclin D1 / c-myc","evidence":{"grade":"E4","species":"human","system":"leukemia stem
cells","citations":[{"$citation":"C14"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"β-catenin supports proliferation/survival; its cordycepin-driven loss reduces LSC colony formation."}
{"id":"e36","source":"n_ERK","target":"n_cancercell","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"HCC/leukemia
cells","citations":[{"$citation":"C16"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"ERK supports survival/proliferation; its inhibition contributes to tumour cell death."}
{"id":"e37","source":"n_protsynth","target":"n_cancercell","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":n
ull,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"fibroblasts/tumour
cells","citations":[{"$citation":"C15"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Translation supports proliferation; its inhibition slows tumour growth and reduces adhesion."}
{"id":"e38","source":"n_apoptosis","target":"n_cancercell","type":"causes","sign":1,"quant":{"metric":"apoptosis rate","value":40,"unit":"% at 400 µM/24 h","assay":"flow
cytometry","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human
","system":"multiple tumour cell lines","citations":[{"$citation":"C20"}],"inferred":false},"tier":"primary","salience":0.8,"collapsed":false,"hidden_members":[],"feedbac
k":false,"blend_emergent":false,"notes":"Apoptosis executes tumour-cell death across leukemia, HCC, colon, cervical, pancreatic models."}
{"id":"e39","source":"n_cellcycle_arrest","target":"n_cancercell","type":"causes","sign":1,"quant":{"metric":"growth-inhibition
IC50","value":200,"unit":"µM","assay":"cell viability
(colon/cervical)","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species"
:"human","system":"HCT116 colon / cervical
cells","citations":[{"$citation":"C21"}],"inferred":false},"tier":"primary","salience":0.75,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Growth arrest reduces tumour-cell proliferation."}
{"id":"e40","source":"n_inflam_genes","target":"n_macrophage","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route
":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"CLP/LPS sepsis; Western-diet
colitis","citations":[{"$citation":"C22"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Reducing inflammatory-gene program shifts macrophages M1→M2 (↑Arg-1/CD206/IL-10)."}
{"id":"e41","source":"n_A1R","target":"n_neuron","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":{"fold":null,"vs":"A2A/A2B/A3","note":"effect blocked
only by DPCPX"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":"presynaptic release
suppression","evidence":{"grade":"E3","species":"rat","system":"CA1 patch-clamp ex
vivo","citations":[{"$citation":"C6"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Decreases sEPSC/sIPSC frequency (presynaptic), amplitude unchanged."}
{"id":"e42","source":"n_AMPK","target":"n_WAT","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":"oral/IP","do
se_threshold":null},"via":"UCP1 / thermogenic gene program","evidence":{"grade":"E3","species":"mouse","system":"diet-induced obesity; 3T3-L1
adipocytes","citations":[{"$citation":"C23"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Induces brown-like adipocytes; AMPK required."}
{"id":"e43","source":"n_cancercell","target":"n_antitumor","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":n
ull,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"xenograft/in vivo tumour
models","citations":[{"$citation":"C20"}],"inferred":false},"tier":"primary","salience":0.75,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Tumour-cell death/arrest yields antitumour + antimetastatic phenotype (↓MMP-2/9, ↑TIMP)."}
{"id":"e44","source":"n_macrophage","target":"n_antiinflam","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":
null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"sepsis/colitis in
vivo","citations":[{"$citation":"C22"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"M2 shift + ↓pro-inflammatory cytokines yields anti-inflammatory phenotype."}
{"id":"e45","source":"n_neuron","target":"n_neuromod","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"
dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"hippocampal
electrophysiology","citations":[{"$citation":"C6"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_eme
rgent":false,"notes":"Synaptic modulation underlies reported cognitive/neuroprotective effects; human data absent."}
{"id":"e46","source":"n_WAT","target":"n_metabolic","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"do
se_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"normal and HFD-fed
mice","citations":[{"$citation":"C23"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"↑Energy expenditure, weight-gain resistance, improved glucose tolerance."}
{"id":"e47","source":"n_antitumor","target":"n_anticancer_clin","type":"treats","sign":1,"quant":{"metric":"phase I HNSTD
(NUC-7738)","value":10,"unit":"mg/kg/day","assay":"toxicokinetics","species":"human/preclinical"},"selectivity":null,"condition":{"applies_when":"delivered as NUC-7738
ProTide","route":"IV","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"first-in-human phase I (advanced solid
tumours)","citations":[{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Favorable safety, low-grade AEs, disease stabilization in immunotherapy-resistant tumours; parent cordycepin has no positive stand-alone trial."}
{"id":"e48","source":"n_metabolic","target":"n_masld","type":"ameliorates","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":"oral 15–45
mg/kg","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"HFD+STZ MASLD
model","citations":[{"$citation":"C17"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"↓TC/TG/AST, ↓steatosis; preclinical only."}
{"id":"e49","source":"n_autophagy","target":"n_masld","type":"ameliorates","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":"Parkin-mediated mitophagy","evidence":{"grade":"E3","species":"mouse","system":"MASLD model + L02 cells (Atg7/Parkin
siRNA)","citations":[{"$citation":"C17"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Mitophagy/mitochondrial homeostasis lowers oxidative stress in liver."}
{"id":"e50","source":"n_pentostatin","target":"n_GItox","type":"adverse_effect","sign":1,"quant":{"metric":"cordycepin MTD with dCF","value":8,"unit":"mg/kg/day ×3
days","assay":"beagle dog toxicology","species":"dog"},"selectivity":null,"condition":{"applies_when":"cordycepin co-administered with
pentostatin","route":"IV","dose_threshold":">8 mg/kg/day cordycepin"},"via":null,"evidence":{"grade":"E3","species":"dog","system":"beagle dog toxicity
study","citations":[{"$citation":"C24"}],"inferred":false},"tier":"primary","salience":0.75,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":true,"
notes":"Emergent combination toxicity: cordycepin alone caused no drug-related toxicity; dose-limiting GI necrosis emerges only with ADA blockade."}
{"id":"e51","source":"n_pentostatin","target":"n_bmtox","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"cordycepin
co-administered with pentostatin","route":"IV","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"dog","system":"beagle dog toxicity
study","citations":[{"$citation":"C24"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":true,"n
otes":"Lymphopenia, thrombocytopenia, hematopoietic depletion; largely reversible by day 30. NUC-7738 also caused marrow/liver changes at 20 mg/kg/day."}
## GRAPH1 overflow
{"nodes":[{"id":"n_3dADP","label":"Cordycepin diphosphate
(3'-dADP)","layer":1,"kind":"metabolite","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"minor","mechanism_confidence":"medium","notes":"Intermediate
collapsed into e3; accumulates only at high cordycepin concentrations."},{"id":"n_RNAPII","label":"RNA polymerase
I/II","layer":2,"kind":"enzyme","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":"3'-dATP inhibits
rRNA/mRNA synthesis and terminates growing RNA (Siev/Penman 1969)."},{"id":"n_A2BR","label":"Adenosine A2B receptor
(ADORA2B)","layer":2,"kind":"target_protein","primary_id":"UniProt:P29275","xrefs":["GtoPdb:20"],"identity_status":"verified","tier":"minor","mechanism_confidence":"low",
"notes":"Docking -2.14 kcal/mol; functional role in sperm capacitation."},{"id":"n_PKA","label":"Protein kinase A
(PKA)","layer":5,"kind":"kinase","primary_id":"UniProt:P17612","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"cAMP-de
pendent; direction depends on receptor subtype (↑ in A2A-driven sperm capacitation; ↓ in A1/A3 tumour signaling)."},{"id":"n_JNK1","label":"JNK1
(MAPK8)","layer":5,"kind":"kinase","primary_id":"UniProt:P45983","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Requi
red for p53-independent p21WAF1 induction and G2/M arrest in colon cancer."},{"id":"n_ACC","label":"Acetyl-CoA carboxylase
(ACC)","layer":5,"kind":"enzyme","primary_id":"UniProt:Q13085","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":"Canonical
AMPK substrate; phosphorylation confirms AMPK activation."},{"id":"n_NRF2","label":"NRF2
(NFE2L2)","layer":6,"kind":"transcription_factor","primary_id":"UniProt:Q16236","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium"
,"notes":"AMPK→NRF2 (Keap1 degradation) antioxidant response prevents senescence."},{"id":"n_p21","label":"p21WAF1
(CDKN1A)","layer":6,"kind":"gene","primary_id":"UniProt:P38936","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":"Upregula
ted (p53-dependent and JNK1/TGF-β-dependent routes)."},{"id":"n_ROS","label":"Reactive oxygen
species","layer":7,"kind":"cellular_process","primary_id":"GO:0006979","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":
"↑ROS drives apoptosis in tumour cells; ↓oxidative stress in normal tissue (context-dependent)."},{"id":"n_senescence","label":"Cellular
senescence","layer":7,"kind":"cellular_process","primary_id":"GO:0090398","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","note
s":"Inhibited via AMPK/NRF2; basis for radiation-ulcer prevention and geroprotection
claim."},{"id":"n_hepatocyte","label":"Hepatocytes","layer":8,"kind":"cell_tissue","primary_id":"CL:0000182","xrefs":[],"identity_status":"verified","tier":"secondary","m
echanism_confidence":"medium","notes":"MASLD target tissue; AMPK/mitophagy site."},{"id":"n_geroprotect","label":"Geroprotective / radioprotective
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Vendor claim;
supported indirectly by AMPK/NRF2 senescence inhibition in rodents; no human data."},{"id":"n_ergogenic","label":"Ergogenic / performance
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"unverified","tier":"minor","mechanism_confidence":"low","notes":"Vendor claim; no
verified human ergogenic trial retrieved."},{"id":"n_hepatorenal","label":"Hepatic / renal
toxicity","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Reporte
d with cordycepin+pentostatin combination in trypanosomiasis mouse model and clinical combos."},{"id":"n_pk_limit","label":"Short half-life / poor oral
bioavailability","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Pla
sma t½ ~1.6 min due to ADA; parent not usable as systemic drug (motivates ProTide/ADA-inhibitor
strategies)."}],"edges":[{"id":"e52","source":"n_3dATP","target":"n_RNAPII","type":"inhibits_enzyme","sign":-1,"quant":null,"selectivity":{"fold":null,"vs":null,"note":"R
NA Pol I (rRNA) more sensitive than Pol II in vitro"},"condition":{"applies_when":"higher intracellular
3'-dATP","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"HeLa nucleolar RNA
synthesis","citations":[{"$citation":"C25"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Chain termination of rRNA/mRNA at higher
exposure."},{"id":"e53","source":"n_cordycepin","target":"n_A2BR","type":"agonist","sign":1,"quant":{"metric":"docking binding
energy","value":-2.14,"unit":"kcal/mol","assay":"molecular
docking","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human",
"system":"docking + sperm functional
assay","citations":[{"$citation":"C7"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"A2B involvement in sperm capacitation; low
affinity."},{"id":"e54","source":"n_cAMP","target":"n_PKA","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"A2A/A2B
(↑cAMP)","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"sperm
capacitation","citations":[{"$citation":"C7"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent"
:false,"notes":"cAMP/PKA drives tyrosine phosphorylation in capacitation; opposite in Gi-coupled tumour
context."},{"id":"e55","source":"n_cordycepin","target":"n_JNK1","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"colon
cancer cells","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"HCT116 (SP600125 / JNK1
siRNA)","citations":[{"$citation":"C21"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"JNK1→p21WAF1→G2/M arrest,
p53-independent."},{"id":"e56","source":"n_JNK1","target":"n_p21","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route"
:null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"HCT116 colon
cancer","citations":[{"$citation":"C21"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"p21 also induced by p53 (e33
pathway)."},{"id":"e57","source":"n_AMPK","target":"n_ACC","type":"phosphorylates","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null
,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"fibroblasts (radiation
model)","citations":[{"$citation":"C13"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"p-ACC confirms AMPK activation; inhibits fatty-acid
synthesis."},{"id":"e58","source":"n_AMPK","target":"n_NRF2","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null
,"dose_threshold":null},"via":"Keap1 degradation / GSK-3β
inhibition","evidence":{"grade":"E3","species":"mouse","system":"fibroblasts/HaCaT","citations":[{"$citation":"C13"}],"inferred":false},"tier":"secondary","salience":0.5,
"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Antioxidant ARE
program."},{"id":"e59","source":"n_NRF2","target":"n_senescence","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"ro
ute":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"irradiated fibroblasts
(p16/p21)","citations":[{"$citation":"C13"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Senescence inhibition prevents radiation
ulcer."},{"id":"e60","source":"n_senescence","target":"n_geroprotect","type":"ameliorates","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"rou
te":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"radiation-ulcer rodent
model","citations":[{"$citation":"C13"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Mechanistic support for geroprotector/radioprotector claim; human evidence
lacking."},{"id":"e61","source":"n_cordycepin","target":"n_ergogenic","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":nu
ll,"dose_threshold":null},"via":null,"evidence":{"grade":"E0","species":"human","system":"vendor claim / no controlled human trial
retrieved","citations":[],"inferred":true},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Unverifie
d vendor ergogenic claim; retained as E0 with no supporting citation per
rules."},{"id":"e62","source":"n_cordycepin","target":"n_pk_limit","type":"causes","sign":1,"quant":{"metric":"plasma
half-life","value":1.6,"unit":"minutes","assay":"PK","species":"human"},"selectivity":null,"condition":{"applies_when":"systemic dosing without ADA
inhibitor/ProTide","route":"IV/oral","dose_threshold":null},"via":"ADA deamination + poor hENT1 uptake","evidence":{"grade":"E2","species":"human","system":"PK (review +
NUC-7738 program)","citations":[{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":0.65,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emerg
ent":false,"notes":"Central PK limitation that undermines all in-vivo efficacy of parent
cordycepin."},{"id":"e63","source":"n_pentostatin","target":"n_hepatorenal","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"
cordycepin co-administered with pentostatin","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"T. evansi infection
model","citations":[{"$citation":"C2"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":true,"
notes":"Combination liver/kidney damage and hematologic
reductions."},{"id":"e64","source":"n_autophagy","target":"n_hepatocyte","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":
null,"route":null,"dose_threshold":null},"via":"Parkin mitophagy","evidence":{"grade":"E3","species":"mouse","system":"MASLD
hepatocytes/L02","citations":[{"$citation":"C17"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emer
gent":false,"notes":"Restores mitochondrial homeostasis in hepatocytes."}]}
## GRAPH1 catalog_check
{"identification":"confirmed","corrections":["Identity confirmed: cordycepin = 3'-deoxyadenosine (C10H13N5O3, PubChem 6303), from Cordyceps
militaris/sinensis.","Poly(A)-polymerase inhibition confirmed but is mediated by the metabolite cordycepin-5'-triphosphate (3'-dATP) acting as a competitive
inhibitor/chain terminator, not by the parent nucleoside directly.","AMPK activation confirmed but is chiefly indirect: cordycepin is a prodrug converted to the
AMP-mimetic cordycepin monophosphate (3'-dAMP), which activates AMPK (Hawley 2020); a separate direct α1/γ1-binding mechanism is docking-based (Wang
2019).","Adenosine-receptor 'actions' confirmed as plausible but supported mainly by molecular docking and functional antagonist-reversal experiments (agonist-like at
A1/A2A/A2B/A3); no quantitative radioligand Ki/EC50 values were retrieved.","Ergogenic and geroprotector ('geroprotector') claims are only partially substantiated:
geroprotection/radioprotection has indirect rodent mechanistic support (AMPK/NRF2 senescence inhibition), while the ergogenic claim could not be verified in controlled
human studies."]}
## GRAPH1 warnings
"No quantitative affinity (Ki/IC50/EC50) for any adenosine receptor subtype was found; only in-silico docking binding energies (A1 -2.31, A2A -2.25, A2B -2.14, A3 -1.58
kcal/mol) are available, so receptor 'agonist' edges are graded E3/E4 and flagged low/medium confidence."
"Two competing mechanisms exist for AMPK activation (prodrug 3'-dAMP as AMP-mimetic vs. direct cordycepin binding to α1/γ1); both retained as parallel branches (e16, e17)
and graded honestly."
"Parent cordycepin has essentially no systemic activity in vivo (plasma t½ ~1.6 min) because of ADA-mediated deamination and poor hENT1 uptake; almost all
target-engagement data are in vitro/ex vivo (E4) or animal (E3)."
"Human clinical anticancer evidence pertains to the engineered ProTide NUC-7738 (first-in-human phase I: safe, disease stabilization), NOT to parent cordycepin, which has
no successful stand-alone clinical trial."
"Serious toxicities (GI necrosis, myelosuppression, hepatic/renal damage) are emergent combination effects of cordycepin + the ADA inhibitor pentostatin/deoxycoformycin;
cordycepin alone produced no drug-related toxicity in beagle dogs (blend_emergent flagged)."
"MASLD improvement, adipose browning, and neuromodulation are rodent/ex-vivo findings only; no human efficacy data were retrieved."
"The ergogenic vendor claim is retained only as an E0 unverified edge (e61) with no supporting citation, as required when a claim cannot be substantiated."
"3'-deoxyinosine is labeled 'inactive,' but an oral 'nucleoside rescue' pathway (Lee 2019) may re-aminate it to 3'-dAMP intracellularly; this nuance is noted but not
fully mapped due to node caps."
"Node/edge caps required trimming: several validated nodes (RNA Pol I/II, A2B receptor, PKA, JNK1, ACC, NRF2, p21, ROS, senescence, hepatocytes, geroprotector/ergogenic
phenotypes, hepatorenal toxicity, PK limitation) and their edges were moved to overflow, not omitted."
## GRAPH2 schema_version
{"$graph1":"schema_version"}
## GRAPH2 compound
{"$graph1":"compound"}
## GRAPH2 summary
{"$graph1":"summary"}
## GRAPH2 nodes
{"$graph1":"nodes/n_cordycepin"}
{"$graph1":"nodes/n_nuc7738"}
{"$graph1":"nodes/n_pentostatin"}
{"$graph1":"nodes/n_3dAMP"}
{"$graph1":"nodes/n_3dATP"}
{"$graph1":"nodes/n_3dInosine"}
{"$graph1":"nodes/n_PAP"}
{"$graph1":"nodes/n_A1R"}
{"id":"n_A2AR","label":"Adenosine A2A receptor
(ADORA2A)","layer":2,"kind":"target_protein","primary_id":"UniProt:P29274","xrefs":["GtoPdb:19"],"identity_status":"verified","tier":"secondary","mechanism_confidence":"m
edium","notes":"Docking + functional (cognition, sperm) evidence; no radioligand Ki available; docking -2.25
kcal/mol.","_rev":[{"turn":"t2","field":"mechanism_confidence","from":"low","to":"medium","applied":true,"reason":"Corroborated by functional cognition data, A2AR density
downregulation, and sleep/hypothalamic expression changes across multiple in vivo studies.","citations":[{"$citation":"C26"}]}]}
{"$graph1":"nodes/n_A3R"}
{"$graph1":"nodes/n_CDK2"}
{"$graph1":"nodes/n_Gi"}
{"$graph1":"nodes/n_Gs"}
{"$graph1":"nodes/n_cAMP"}
{"$graph1":"nodes/n_AMPK"}
{"$graph1":"nodes/n_mTOR"}
{"$graph1":"nodes/n_Akt"}
{"$graph1":"nodes/n_GSK3b"}
{"$graph1":"nodes/n_ERK"}
{"$graph1":"nodes/n_NFkB"}
{"$graph1":"nodes/n_bcatenin"}
{"$graph1":"nodes/n_p53"}
{"$graph1":"nodes/n_polyA"}
{"$graph1":"nodes/n_apoptosis"}
{"$graph1":"nodes/n_cellcycle_arrest"}
{"$graph1":"nodes/n_autophagy"}
{"$graph1":"nodes/n_protsynth"}
{"$graph1":"nodes/n_inflam_genes"}
{"$graph1":"nodes/n_cancercell"}
{"$graph1":"nodes/n_macrophage"}
{"$graph1":"nodes/n_neuron"}
{"$graph1":"nodes/n_WAT"}
{"$graph1":"nodes/n_antitumor"}
{"$graph1":"nodes/n_antiinflam"}
{"$graph1":"nodes/n_metabolic"}
{"$graph1":"nodes/n_neuromod"}
{"$graph1":"nodes/n_anticancer_clin"}
{"$graph1":"nodes/n_masld"}
{"$graph1":"nodes/n_GItox"}
{"$graph1":"nodes/n_bmtox"}
{"id":"pn_AMPAR","label":"AMPA receptor
(GluA1/GluR1)","layer":2,"kind":"target_protein","primary_id":"UniProt:P42261","xrefs":["HGNC:4571"],"identity_status":"verified","tier":"primary","mechanism_confidence":
"medium","notes":"Not a direct binding target; cordycepin increases GluR1 Ser845 phosphorylation and synaptic GluR1 (not GluR2) in PFC/hippocampus. GYKI 52466 abolishes
the rapid antidepressant effect, placing cordycepin among ketamine-like GluA1-convergent rapid antidepressants.","_p2":"t2"}
{"id":"pn_5HT2A","label":"Serotonin 5-HT2A receptor
(HTR2A)","layer":2,"kind":"target_protein","primary_id":"UniProt:P28223","xrefs":["GtoPdb:6"],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medi
um","notes":"Hippocampal 5-HT2AR protein downregulated in CUMS depression model (expression, not direct binding).","_p2":"t2"}
{"id":"pn_AChE","label":"Acetylcholinesterase
(AChE)","layer":2,"kind":"enzyme","primary_id":"UniProt:P22303","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Aβ-
and glutamate-induced AChE activation inhibited by cordycepin, partly A1R-dependent (in vitro hippocampal neurons).","_p2":"t2"}
{"id":"pn_TH","label":"Tyrosine hydroxylase
(TH)","layer":5,"kind":"enzyme","primary_id":"UniProt:P07101","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Bidirect
ional: preserved/increased in nigrostriatal neurons in PD models but suppressed when nicotine-induced (mesolimbic) — opposite directions in different circuits.","_p2":"t2"}
{"id":"pn_Hsp90","label":"Heat shock protein 90
(Hsp90)","layer":2,"kind":"target_protein","primary_id":"UniProt:P07900","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes
":"Cordycepin competes with ATP at the Hsp90 N-terminal ATP pocket, impairing oncogenic client processing; effect is ADA-dependent (low-ADA tumours sensitive).","_p2":"t2"}
{"id":"pn_EGFR","label":"Epidermal growth factor receptor
(EGFR)","layer":2,"kind":"target_protein","primary_id":"UniProt:P00533","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes"
:"3'-dATP interferes with ATP binding to EGFR, blocking autophosphorylation; network-pharmacology-validated in oral cancer and CTX-immunosuppression models.","_p2":"t2"}
{"id":"pn_TdT","label":"Terminal deoxynucleotidyl transferase
(TdT/DNTT)","layer":2,"kind":"enzyme","primary_id":"UniProt:P04053","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Td
T positivity confers sub-micromolar cordycepin sensitivity in leukemia (with ADA inhibition); 3'-dAMP→PKA phosphorylates TdT augmenting endonuclease/apoptotic DNA
laddering. 3'-dATP alone insufficient without TdT.","_p2":"t2"}
{"id":"pn_death_receptors","label":"Death receptors
(DR3/DR5/Fas)","layer":2,"kind":"target_protein","primary_id":"UniProt:Q93038","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium",
"notes":"Cordycepin upregulates/activates DR3 (colon), Fas+DR5 (prostate, tBid) and DR4 (HCC), engaging extrinsic caspase-8 apoptosis.","_p2":"t2"}
{"id":"pn_RUVBL2","label":"RUVBL2 (AAA+
ATPase)","layer":2,"kind":"target_protein","primary_id":"UniProt:Q9Y230","xrefs":[],"identity_status":"verified","tier":"minor","mechanism_confidence":"medium","notes":"C
rystal structure of RUVBL2-cordycepin metabolite solved; disassembles the RUVBL2-BMAL1 circadian super-complex, producing a rapid type-0 12-h clock phase shift.","_p2":"t2"}
{"id":"pn_ENT1","label":"Equilibrative nucleoside transporters ENT1/ENT2
(SLC29A1/2)","layer":2,"kind":"target_protein","primary_id":"UniProt:Q99808","xrefs":["HGNC:11003"],"identity_status":"verified","tier":"secondary","mechanism_confidence"
:"high","notes":"Mediates cordycepin cellular uptake; ENT1-dependent transport required for AMPK-mTOR-autophagy antitumour effect. NUC-7738 bypasses this
dependence.","_p2":"t2"}
{"id":"pn_PRPP_AT","label":"Phosphoribosyl-pyrophosphate amidotransferase
(PPAT)","layer":2,"kind":"enzyme","primary_id":"UniProt:Q06203","xrefs":[],"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"3'-dAMP
inhibits this de novo purine biosynthesis feedback enzyme; proposed basis of antibacterial growth arrest.","_p2":"t2"}
{"id":"pn_SARSCoV2_RdRp","label":"SARS-CoV-2 RdRp / Mpro (viral
targets)","layer":2,"kind":"target_protein","primary_id":null,"xrefs":[],"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Computational
+ in vitro: cordycepin/3'-dATP RNA chain termination and Mpro inhibition (IC50 ~29 µM); EC50 ~2 µM antiviral in vitro.","_p2":"t2"}
{"id":"pn_monoamines","label":"Brain monoamine levels (5-HT/NE/DA,
5-HIAA)","layer":4,"kind":"second_messenger","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Normali
zes CUMS-reduced hippocampal 5-HT/NE, reduces 5-HIAA turnover, restores striatal DA in PD models; measured by HPLC.","_p2":"t2"}
{"id":"pn_corticosterone","label":"Corticosterone / HPA axis output
(CRF)","layer":4,"kind":"second_messenger","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Lowers
serum corticosterone and PVN CRF/c-fos in stress/menopause/PTSD models; note older data show Cordyceps can STIMULATE corticosterone in unstressed animals
(context-dependent).","_p2":"t2"}
{"id":"pn_testosterone","label":"Testosterone / progesterone (gonadal
steroids)","layer":4,"kind":"second_messenger","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Incre
ased plasma/testicular testosterone in vivo; dose/time-dependent Leydig steroidogenesis stimulation.","_p2":"t2"}
{"id":"pn_IL4","label":"Interleukin-4
(IL-4)","layer":6,"kind":"gene","primary_id":"UniProt:P05112","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Upregula
ted in PFC neurons; IL-4-specific inhibitor RIL-4Rα abolishes anxiolytic effect.","_p2":"t2"}
{"id":"pn_BDNF","label":"BDNF / TrkB","layer":6,"kind":"gene","primary_id":"UniProt:P23560","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confiden
ce":"medium","notes":"Convergent upregulation across CUMS, OVX+IMO, anisomycin-memory, exercise-fatigue and nicotine models; mediates antidepressant + procognitive
effects.","_p2":"t2"}
{"id":"pn_SP1","label":"Transcription factor
SP1","layer":6,"kind":"transcription_factor","primary_id":"UniProt:P08047","xrefs":[],"identity_status":"verified","tier":"minor","mechanism_confidence":"medium","notes":
"Downregulated (ERK1/2-dependent, AR-mediated) in granulosa-lutein cells, reducing StAR; increases SP1/SP3 binding in monocytes (context-specific).","_p2":"t2"}
{"id":"pn_StAR","label":"Steroidogenic acute regulatory protein
(StAR)","layer":6,"kind":"gene","primary_id":"UniProt:P49675","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Cell-typ
e-divergent: upregulated in primary Leydig cells (cAMP-PKA), NOT induced in MA-10 tumour cells, downregulated in granulosa-lutein cells (via SP1).","_p2":"t2"}
{"id":"pn_HO1","label":"Heme oxygenase-1 (HO-1) /
NQO1","layer":6,"kind":"gene","primary_id":"UniProt:P09601","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"NRF2-drive
n antioxidant effectors upregulated; HO-1 induction (c-Src/NADPH oxidase/ROS/Nrf2) drives anti-inflammatory/cytoprotective phenotype.","_p2":"t2"}
{"id":"pn_CD47","label":"CD47 (phagocytosis
checkpoint)","layer":6,"kind":"gene","primary_id":"UniProt:Q08722","xrefs":[],"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes":"Downregula
ted in colon cancer, enhancing macrophage phagocytosis / antitumour immunity.","_p2":"t2"}
{"id":"pn_PDL1","label":"PD-L1 (CD274)","layer":6,"kind":"gene","primary_id":"UniProt:Q9NZQ7","xrefs":[],"identity_status":"verified","tier":"minor","mechanism_confidence
":"low","notes":"Cordycepin/3'-dATP downregulate tumour PD-L1 while increasing IFN-γ/TNF-α from splenocytes; supports immunotherapy sensitization.","_p2":"t2"}
{"id":"pn_steroidogenesis","label":"Gonadal
steroidogenesis","layer":7,"kind":"cellular_process","primary_id":"GO:0006694","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium",
"notes":"cAMP-PKA-StAR (primary Leydig) and PLC/PKC-ERK/JNK (MA-10) routes.","_p2":"t2"}
{"id":"pn_eryptosis","label":"Eryptosis (erythrocyte suicidal
death)","layer":7,"kind":"cellular_process","primary_id":"GO:0097202","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"
Ca2+-dependent, caspase-3-INDEPENDENT via µ-calpain; erythrotoxic at leukemia IC50 range in vitro.","_p2":"t2"}
{"id":"pn_erythroid_diff","label":"Erythroid differentiation / heme
synthesis","layer":7,"kind":"cellular_process","primary_id":"GO:0030218","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes
":"AMPK activation suppresses Hba/Hbb/Gata-1/Alas-2 and mitochondrial potential, impairing erythropoiesis.","_p2":"t2"}
{"id":"pn_platelet_inhib","label":"Platelet aggregation
(inhibited)","layer":7,"kind":"cellular_process","primary_id":"GO:0030168","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","not
es":"Human platelets: ↑cAMP/cGMP, ↓[Ca2+]i (up to 74%), ↓TXA2, IP3R(Ser1756)/VASP(Ser157) phosphorylation blocking fibrinogen-αIIbβ3 binding.","_p2":"t2"}
{"id":"pn_Tcell_suppression","label":"T-cell proliferation / Th1-Th2
activity","layer":7,"kind":"cellular_process","primary_id":"GO:0042110","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes"
:"Context-dependent suppression via NF-κB/NFAT (↓IL-2/IFN-γ/IL-4/IL-6, ↓CD4/CD8) vs restoration in CTX-immunosuppressed hosts.","_p2":"t2"}
{"id":"pn_mesolimbic","label":"Mesolimbic dopaminergic circuit
(VTA/NAc)","layer":8,"kind":"circuit","primary_id":"UBERON:0002420","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Co
rdycepin blocks nicotine-induced NF-κB translocation, TH and DA rises in VTA/NAc, reducing behavioral sensitization.","_p2":"t2"}
{"id":"pn_DA_neuron","label":"Nigrostriatal dopaminergic
neurons","layer":8,"kind":"cell_tissue","primary_id":"CL:0000700","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Prot
ected in MPTP/rotenone/6-OHDA PD models (TLR/NF-κB, AMPK/Drp1, PI3K/AKT/mTOR).","_p2":"t2"}
{"id":"pn_Leydig","label":"Testicular Leydig cells /
testis","layer":8,"kind":"cell_tissue","primary_id":"CL:0000178","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Stero
idogenesis stimulation at ≤100 µM; apoptosis/cytotoxicity at 500–1000 µM (tumour MA-10 more sensitive).","_p2":"t2"}
{"id":"pn_erythrocyte","label":"Erythrocytes / erythroid
precursors","layer":8,"kind":"cell_tissue","primary_id":"CL:0000232","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"T
arget of eryptosis and AMPK-mediated differentiation block.","_p2":"t2"}
{"id":"pn_platelet","label":"Platelets","layer":8,"kind":"cell_tissue","primary_id":"CL:0000233","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_con
fidence":"medium","notes":"Human platelet aggregation target.","_p2":"t2"}
{"id":"pn_PFC_neuron","label":"Prefrontal cortex / hippocampal
neurons","layer":8,"kind":"cell_tissue","primary_id":"UBERON:0000451","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"
Site of AMPA/GluA1 and IL-4-mediated antidepressant/anxiolytic action.","_p2":"t2"}
{"id":"pn_antidepressant","label":"Antidepressant-like / anti-anhedonia
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"medium","notes":"Rapid (≤45 min)
and chronic efficacy in TST/FST/SPT across CUMS, OVX+IMO, PTSD models; no hyperlocomotion. No human RCT of purified cordycepin.","_p2":"t2"}
{"id":"pn_anxiolytic","label":"Anxiolytic
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"EPM/LDB in
mice, IL-4-dependent; rodent only.","_p2":"t2"}
{"id":"pn_sleep","label":"NREM sleep
promotion","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"↑NREM
duration/theta power, ↓sleep latency via hypothalamic adenosine receptor upregulation.","_p2":"t2"}
{"id":"pn_circadian_shift","label":"Circadian phase shift / jet-lag
recovery","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"minor","mechanism_confidence":"medium","notes":"BBB-penetrant
rapid type-0 clock resetting via RUVBL2-BMAL1 disruption (mouse jet-lag model).","_p2":"t2"}
{"id":"pn_procognitive","label":"Procognitive / memory / LTP
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Improved Y-maze,
behavioral-LTP, dendritic spine density; A2AR downregulation + BDNF/TrkB. Human data absent.","_p2":"t2"}
{"id":"pn_reward_sensitization","label":"Reduced drug-reward behavioral
sensitization","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Suppresses
nicotine locomotor sensitization; no CPP/self-administration/abuse-liability data exist.","_p2":"t2"}
{"id":"pn_male_fertility","label":"Improved male fertility /
spermatogenesis","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"↑sperm
motility/spermatogenesis in aged/diabetic/BPA rodent models.","_p2":"t2"}
{"id":"pn_depression_indication","label":"Depression / anxiety
(investigational)","layer":10,"kind":"indication","primary_id":"MONDO:0002050","xrefs":[],"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","n
otes":"Preclinical only; a C. militaris adjuvant-to-duloxetine RCT was safe but did NOT improve sleep symptoms.","_p2":"t2"}
{"id":"pn_insomnia_tx","label":"Primary insomnia
(clinical)","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0004979","xrefs":[],"identity_status":"tentative","tier":"secondary","mechanism_confidence":"medium","
notes":"RCT of C. sinensis fermentation broth improved PSQI vs placebo — multi-component preparation, not purified cordycepin.","_p2":"t2"}
{"id":"pn_OA_tx","label":"Osteoarthritis pain/joint pathology
(preclinical)","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0005178","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium"
,"notes":"Oral cordycepin reduced pain, synovitis, cartilage/subchondral damage in MIA and DMM rodent OA via polyadenylation inhibition.","_p2":"t2"}
{"id":"pn_covid_tx","label":"Antiviral use (SARS-CoV-2, HSV,
others)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":[],"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"In
vitro/computational; a C. militaris capsule COVID trial showed non-significant RT-PCR trend.","_p2":"t2"}
{"id":"pn_BPH_tx","label":"Benign prostatic hyperplasia (open
pilot)","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0005147","xrefs":[],"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Unc
ontrolled 62-patient pilot: ↓IPSS, ↑Qmax, ↓prostate size, ↑IIEF.","_p2":"t2"}
{"id":"pn_anemia","label":"Anemia /
erythrotoxicity","layer":10,"kind":"adverse_effect","primary_id":"HP:0001903","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","
notes":"Exacerbates 5-FU-induced anemia and delays reticulocyte recovery (AMPK); eryptosis in vitro.","_p2":"t2"}
{"id":"pn_bleeding_risk","label":"Bleeding / antiplatelet risk
(theoretical)","layer":10,"kind":"adverse_effect","primary_id":"HP:0001892","xrefs":[],"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"
Robust in vitro human antiplatelet activity; no clinical bleeding events reported.","_p2":"t2"}
{"id":"pn_AKI","label":"Acute kidney injury (pharmacovigilance
signal)","layer":10,"kind":"adverse_effect","primary_id":"HP:0001919","xrefs":[],"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"11
AKI cases linked to C. militaris products in Thailand; causality confounded by arsenic/mycotoxin contamination and corticosteroid adulteration. Cordycepin models are
otherwise renoprotective.","_p2":"t2"}
{"id":"pn_immunosuppression_ae","label":"Immunosuppression / infection
risk","layer":10,"kind":"adverse_effect","primary_id":"HP:0002721","xrefs":[],"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"T-cell/Th
1-Th2 suppression in some models; clinical infection risk uncharacterized (bidirectional immune effects).","_p2":"t2"}
{"id":"pn_insulin_dysreg","label":"Insulin secretion
(bidirectional)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":[],"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Enhan
ces insulin synthesis/secretion via PDX-1/GLUT1/Akt (INS-1) BUT older data show suppression of glucose-induced secretion via adenylate cyclase inhibition —
dose/model-dependent.","_p2":"t2"}
{"id":"pn_gut_microbiota","label":"Gut microbiota
composition","layer":8,"kind":"cell_tissue","primary_id":"UBERON:0004907","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","note
s":"Cordycepin (and C. militaris ethanol extract) remodels gut microbial composition in type-2-diabetic/hyperlipidaemic mice, with associated bile-acid metabolic
shifts.","_p2":"t3"}
{"id":"pn_bile_acids","label":"Bile-acid pool / bile-acid
signalling","layer":4,"kind":"second_messenger","primary_id":"ChEBI:3098","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","note
s":"Bile-acid-related metabolite changes accompany the glucose/lipid-lowering effect of cordycepin; putative microbiota-bile-acid axis (mechanistic link associative, not
proven causal).","_p2":"t3"}
{"id":"pn_Notch1","label":"Notch1 signalling","layer":2,"kind":"target_protein","primary_id":"UniProt:P46531","xrefs":["HGNC:7881"],"identity_status":"verified","tier":"s
econdary","mechanism_confidence":"medium","notes":"Cordycepin regulates (suppresses) Notch1 signalling in microglia to limit ischaemic neuroinflammation; direction
inferred as inhibition of pro-inflammatory Notch1 activation.","_p2":"t3"}
{"id":"pn_microglia","label":"Microglia (activated /
neuroinflammatory)","layer":8,"kind":"cell_tissue","primary_id":"CL:0000129","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","n
otes":"Cordycepin suppresses microglia-driven neuroinflammation after cerebral ischaemia (distinct from peripheral macrophage node n_macrophage).","_p2":"t3"}
{"id":"pn_stroke_tx","label":"Ischaemic brain injury / stroke
(preclinical)","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0004975","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium"
,"notes":"Cordycepin reduced ischaemic brain injury in rodents via Notch1-dependent suppression of microglial neuroinflammation; no human data.","_p2":"t3"}
{"id":"pn_T2D_tx","label":"Type-2 diabetes / hyperlipidaemia
(preclinical)","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0005148","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium"
,"notes":"Cordycepin 50 mg/kg lowered fasting glucose, improved OGTT, reduced serum lipids and transaminases in T2D/hyperlipidaemic mice; animal only.","_p2":"t3"}
{"id":"pn_pd_neuroprotect","label":"Parkinson's disease neuroprotection
(preclinical)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"minor","mechanism_confidence":"medium","notes":"Dopaminergic
-neuron preservation and motor improvement in MPTP/rotenone/6-OHDA models; added to resolve the dangling target of edge p22. Animal only.","_p2":"t4"}
{"id":"n_pk_limit","label":"Short half-life / poor oral
bioavailability","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Pla
sma t½ ~1.6 min due to ADA; parent not usable as systemic drug (motivates ProTide/ADA-inhibitor strategies)."}
## GRAPH2 edges
{"$graph1":"edges/e1"}
{"id":"e2","source":"n_cordycepin","target":"n_3dInosine","type":"metabolized_to","sign":0,"quant":{"metric":"Km (ADA1)","value":41,"unit":"µM","assay":"deamination
(human erythrocyte ADA)","species":"human"},"selectivity":{"fold":null,"vs":"adenosine (Km 25 µM)","note":"Vmax comparable to adenosine; HEK293-ADA1 Km 54.9
µM"},"condition":{"applies_when":"circulating / tissue ADA present","route":null,"dose_threshold":null},"via":"adenosine deaminase
(ADA1)","evidence":{"grade":"E4","species":"human","system":"erythrocyte / HEK293-ADA1
kinetics","citations":[{"$citation":"C2"},{"$citation":"C3"}],"inferred":false},"tier":"secondary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":"Dominant in-vivo route; drives ~1.6 min plasma half-life and poor bioavailability. Note: 3'-deoxyinosine is not wholly inert — a nucleoside
rescue pathway (Lee 2019) can re-aminate/rephosphorylate it to active 3'-dATP intracellularly, partly explaining oral efficacy despite
deamination.","_rev":[{"turn":"t2","field":"notes","from":"Dominant in-vivo route; drives ~1.6 min plasma half-life and poor bioavailability.","to":"Dominant in-vivo
route; drives ~1.6 min plasma half-life and poor bioavailability. Note: 3'-deoxyinosine is not wholly inert — a nucleoside rescue pathway (Lee 2019) can
re-aminate/rephosphorylate it to active 3'-dATP intracellularly, partly explaining oral efficacy despite deamination.","applied":true,"reason":"Clarify metabolite is not
fully inactive.","citations":[{"$citation":"C27"}]}]}
{"$graph1":"edges/e3"}
{"id":"e4","source":"n_nuc7738","target":"n_3dAMP","type":"delivers","sign":1,"quant":null,"selectivity":{"fold":7,"vs":"parent 3'-dA (range 7–40x more
potent)","note":"ADA-resistant, ADK- and hENT1-independent"},"condition":{"applies_when":"intracellular ProTide
cleavage","route":"IV","dose_threshold":null},"via":"histidine triad nucleotide-binding protein 1 (HINT1)
cleavage","evidence":{"grade":"E2","species":"human","system":"cancer cell lines + phase I
PK","citations":[{"$citation":"C4"}],"inferred":false},"tier":"secondary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Engineered to bypass the three resistance mechanisms limiting parent cordycepin.","_tier0":"primary"}
{"$graph1":"edges/e5"}
{"$graph1":"edges/e6"}
{"$graph1":"edges/e7"}
{"id":"e8","source":"n_cordycepin","target":"n_A2AR","type":"agonist","sign":1,"quant":{"metric":"docking binding
energy","value":-2.25,"unit":"kcal/mol","assay":"molecular docking","species":"human"},"selectivity":null,"condition":{"applies_when":"acute / single-dose
exposure","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"docking + sperm functional assays; mouse
cognition","citations":[{"$citation":"C7"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Acute agonist-like action supported by docking + antagonist reversal, BUT chronic dosing DOWNREGULATES hippocampal A2AR density (see p14); the procognitive
effect is attributed to reduced A2AR, not agonism. Two distinct, condition-dependent A2AR interactions.","_rev":[{"turn":"t2","field":"notes","from":"No radioligand Ki
available; agonist role inferred from antagonist-reversal + docking.","to":"Acute agonist-like action supported by docking + antagonist reversal, BUT chronic dosing
DOWNREGULATES hippocampal A2AR density (see p14); the procognitive effect is attributed to reduced A2AR, not agonism. Two distinct, condition-dependent A2AR
interactions.","applied":true,"reason":"New evidence shows chronic A2AR expression downregulation mediating cognition, distinct from acute
agonism.","citations":[{"$citation":"C28"}]},{"turn":"t4","field":"condition.applies_when","from":null,"to":"acute / single-dose
exposure","applied":true,"reason":"Separate acute A2AR agonism (e8) from chronic A2AR expression downregulation (p14), which are time/dosing-dependent and otherwise
appear contradictory.","citations":[{"$citation":"C28"}]}],"_tier0":"secondary"}
{"$graph1":"edges/e9"}
{"id":"e10","source":"n_cordycepin","target":"n_CDK2","type":"inhibits_enzyme","sign":-1,"quant":{"metric":"target engagement","value":null,"unit":null,"assay":"docking +
CETSA, qPCR/WB downregulation","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"
E4","species":"human","system":"cervical / pancreatic cancer
cells","citations":[{"$citation":"C10"},{"$citation":"C11"}],"inferred":false},"tier":"secondary","salience":0.75,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":"CDK2 validated as direct target; suppresses CDK2/E2F2→TNNI2.","_tier0":"primary"}
{"id":"e11","source":"n_A1R","target":"n_Gi","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"GPCR pharmacology
(review)","citations":[{"$citation":"C7"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"A1R couples Gi/Go (inhibitory).","_tier0":"secondary"}
{"id":"e12","source":"n_A3R","target":"n_Gi","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"A3AR signaling
review","citations":[{"$citation":"C12"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"A3R–Gi inhibits adenylyl cyclase; also couples Gq/Go.","_tier0":"secondary"}
{"$graph1":"edges/e13"}
{"id":"e14","source":"n_Gi","target":"n_cAMP","type":"decreases_level","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"Gi-coupled receptor
engagement (A1/A3), tumour and neuronal context","route":null,"dose_threshold":null},"via":"adenylyl cyclase
inhibition","evidence":{"grade":"E4","species":"human","system":"receptor signaling
review","citations":[{"$citation":"C12"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"↓cAMP→↓PKA→GSK-3β active.","_rev":[{"turn":"t4","field":"condition.applies_when","from":null,"to":"Gi-coupled receptor engagement (A1/A3), tumour and neuronal
context","applied":true,"reason":"Make disjoint from e15 (Gs-coupled, cAMP increase) so the opposite cAMP signs are condition-separated rather than
contradictory.","citations":[{"$citation":"C12"}]}],"_tier0":"secondary"}
{"$graph1":"edges/e15"}
{"$graph1":"edges/e16"}
{"id":"e17","source":"n_cordycepin","target":"n_AMPK","type":"activates_enzyme","sign":1,"quant":{"metric":"docking","value":null,"unit":null,"assay":"molecular docking
α1/γ1 near AID","species":"human/mouse"},"selectivity":{"fold":null,"vs":"α2/β2/γ2/β3/β1","note":"binds α1 and γ1 only; no change in AMP/ATP ratio, LKB1 or
CaMKK2"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"fibroblasts/HaCaT + docking
(radiation-ulcer model)","citations":[{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_
emergent":false,"notes":"Parallel/competing mechanism to e16 (direct binding vs. 3'-dAMP prodrug); confidence low, graded honestly.","_tier0":"secondary"}
{"id":"e18","source":"n_cordycepin","target":"n_GSK3b","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"leukemia cells
(selective vs solid tumours)","route":null,"dose_threshold":null},"via":"A3R/Gi–↓cAMP–↓Akt","evidence":{"grade":"E4","species":"human","system":"U937/K562/THP1 leukemia
cells","citations":[{"$citation":"C14"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"GSK-3β inhibitor restores β-catenin, confirming GSK-3β-mediated degradation.","_tier0":"secondary"}
{"id":"e19","source":"n_cordycepin","target":"n_Akt","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"multiple tumour cell
lines","citations":[{"$citation":"C15"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Reduced Akt phosphorylation contributes to mTOR inhibition and GSK-3β activation.","_tier0":"secondary"}
{"id":"e20","source":"n_Akt","target":"n_GSK3b","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"leukemia
cells","citations":[{"$citation":"C14"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Akt normally inactivates GSK-3β; loss of Akt disinhibits it.","_tier0":"secondary"}
{"id":"e21","source":"n_Akt","target":"n_mTOR","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_th
reshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"tumour cell
signaling","citations":[{"$citation":"C15"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Akt inhibition therefore contributes to reduced mTOR activity.","_tier0":"secondary"}
{"$graph1":"edges/e22"}
{"id":"e23","source":"n_cordycepin","target":"n_ERK","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"NB-4/U937 leukemia;
HCC","citations":[{"$citation":"C16"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"note
s":"↓ERK1/2 phosphorylation sensitises apoptosis (opposite JNK1 activation route in overflow).","_tier0":"secondary"}
{"id":"e24","source":"n_mTOR","target":"n_protsynth","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":"4E-BP1","evidence":{"grade":"E4","species":"human/mouse","system":"fibroblasts; 4E-BP
knockout","citations":[{"$citation":"C15"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"mTOR promotes translation; cordycepin’s mTOR inhibition reduces protein synthesis (abolished in 4E-BP KO).","_tier0":"secondary"}
{"$graph1":"edges/e25"}
{"id":"e26","source":"n_GSK3b","target":"n_bcatenin","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":"proteasomal degradation","evidence":{"grade":"E4","species":"human","system":"leukemia
cells","citations":[{"$citation":"C14"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Active GSK-3β promotes β-catenin degradation; ↓β-catenin→↓cyclin D1/c-myc.","_tier0":"secondary"}
{"$graph1":"edges/e27"}
{"id":"e28","source":"n_cordycepin","target":"n_NFkB","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"
dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"sepsis/colitis macrophage
models","citations":[{"$citation":"C18"}],"inferred":false},"tier":"primary","salience":0.65,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Suppresses p65 phosphorylation/DNA-binding; NUC-7738 also hits NF-κB in patient tumours.","_tier0":"secondary"}
{"$graph1":"edges/e29"}
{"$graph1":"edges/e30"}
{"id":"e31","source":"n_NFkB","target":"n_inflam_genes","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null
,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"in vivo inflammation
models","citations":[{"$citation":"C18"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Parallel NF-κB and polyadenylation routes both lower TNFα/IL-6/IL-1β/iNOS/COX-2.","_tier0":"secondary"}
{"$graph1":"edges/e32"}
{"$graph1":"edges/e33"}
{"$graph1":"edges/e34"}
{"id":"e35","source":"n_bcatenin","target":"n_cancercell","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"leukemia /
Wnt-driven cells","route":null,"dose_threshold":null},"via":"cyclin D1 / c-myc","evidence":{"grade":"E4","species":"human","system":"leukemia stem
cells","citations":[{"$citation":"C14"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"β-catenin supports proliferation/survival; its cordycepin-driven loss reduces LSC colony formation.","_tier0":"secondary"}
{"id":"e36","source":"n_ERK","target":"n_cancercell","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"HCC/leukemia
cells","citations":[{"$citation":"C16"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"ERK supports survival/proliferation; its inhibition contributes to tumour cell death.","_tier0":"secondary"}
{"$graph1":"edges/e37"}
{"$graph1":"edges/e38"}
{"$graph1":"edges/e39"}
{"id":"e40","source":"n_inflam_genes","target":"n_macrophage","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route
":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"CLP/LPS sepsis; Western-diet
colitis","citations":[{"$citation":"C22"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Reducing inflammatory-gene program shifts macrophages M1→M2 (↑Arg-1/CD206/IL-10).","_tier0":"secondary"}
{"id":"e41","source":"n_A1R","target":"n_neuron","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":{"fold":null,"vs":"A2A/A2B/A3","note":"effect blocked
only by DPCPX"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":"presynaptic release
suppression","evidence":{"grade":"E3","species":"rat","system":"CA1 patch-clamp ex
vivo","citations":[{"$citation":"C6"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Decreases sEPSC/sIPSC frequency (presynaptic), amplitude unchanged.","_tier0":"secondary"}
{"id":"e42","source":"n_AMPK","target":"n_WAT","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":"oral/IP","do
se_threshold":null},"via":"UCP1 / thermogenic gene program","evidence":{"grade":"E3","species":"mouse","system":"diet-induced obesity; 3T3-L1
adipocytes","citations":[{"$citation":"C23"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Induces brown-like adipocytes; AMPK required.","_tier0":"secondary"}
{"$graph1":"edges/e43"}
{"id":"e44","source":"n_macrophage","target":"n_antiinflam","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":
null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"sepsis/colitis in
vivo","citations":[{"$citation":"C22"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"M2 shift + ↓pro-inflammatory cytokines yields anti-inflammatory phenotype.","_tier0":"secondary"}
{"id":"e45","source":"n_neuron","target":"n_neuromod","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"
dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"hippocampal
electrophysiology","citations":[{"$citation":"C6"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergen
t":false,"notes":"Synaptic modulation underlies reported cognitive/neuroprotective effects; human data absent.","_tier0":"secondary"}
{"id":"e46","source":"n_WAT","target":"n_metabolic","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"do
se_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"normal and HFD-fed
mice","citations":[{"$citation":"C23"}],"inferred":false},"tier":"primary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"↑Energy expenditure, weight-gain resistance, improved glucose tolerance.","_tier0":"secondary"}
{"$graph1":"edges/e47"}
{"$graph1":"edges/e48"}
{"$graph1":"edges/e49"}
{"$graph1":"edges/e50"}
{"id":"e51","source":"n_pentostatin","target":"n_bmtox","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"cordycepin
co-administered with pentostatin","route":"IV","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"dog","system":"beagle dog toxicity
study","citations":[{"$citation":"C24"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":true,"n
otes":"Lymphopenia, thrombocytopenia, hematopoietic depletion; largely reversible by day 30. Independent of the pentostatin combination, cordycepin ALONE is also
erythrotoxic — it induces eryptosis and worsens 5-FU anemia via AMPK-mediated suppression of erythroid differentiation (see
p45-p48).","_rev":[{"turn":"t2","field":"notes","from":"Lymphopenia, thrombocytopenia, hematopoietic depletion; largely reversible by day 30. NUC-7738 also caused
marrow/liver changes at 20 mg/kg/day.","to":"Lymphopenia, thrombocytopenia, hematopoietic depletion; largely reversible by day 30. Independent of the pentostatin
combination, cordycepin ALONE is also erythrotoxic — it induces eryptosis and worsens 5-FU anemia via AMPK-mediated suppression of erythroid differentiation (see
p45-p48).","applied":true,"reason":"New standalone hematologic toxicity mechanism identified.","citations":[{"$citation":"C29"}]}]}
{"id":"p1","source":"n_cordycepin","target":"pn_AMPAR","type":"upstream_activates","sign":1,"quant":null,"selectivity":{"fold":null,"vs":"GluR2","note":"increases
synaptic GluR1 not GluR2"},"condition":{"applies_when":"single dose, rapid onset","route":"i.p.","dose_threshold":null},"via":"GluR1 Ser845
phosphorylation","evidence":{"grade":"E3","species":"mouse","system":"CD-1 mice PFC/hippocampus,
TST/FST","citations":[{"$citation":"C30"}],"inferred":false},"tier":"primary","salience":0.75,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"GYKI 52466 abolishes effect.","_p2":"t2"}
{"id":"p2","source":"pn_AMPAR","target":"pn_PFC_neuron","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null
,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"PFC/hippocampus","citations":[{"$citation":"C30"}],"inferred":false},"tier":"prima
ry","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p3","source":"pn_PFC_neuron","target":"pn_antidepressant","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"TST/FST/SPT","citations":[{"$citation":"C30"}],"inferred":false},"tier":"primary","sa
lience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":null,"_p2":"t2"}
{"id":"p4","source":"n_cordycepin","target":"pn_IL4","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"acute +
5-day","route":"i.p.","dose_threshold":"3-12.5 mg/kg"},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"CD-1 mice PFC,
EPM/LDB","citations":[{"$citation":"C31"}],"inferred":false},"tier":"minor","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"RIL-4Rα blocks anxiolytic effect.","_p2":"t2","_tier0":"secondary"}
{"id":"p5","source":"pn_IL4","target":"pn_anxiolytic","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thresho
ld":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"EPM/light-dark
box","citations":[{"$citation":"C31"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p6","source":"n_cordycepin","target":"pn_BDNF","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_
threshold":null},"via":null,"evidence":{"grade":"E3","species":"rodent","system":"CUMS/OVX-IMO/memory models,
hippocampus","citations":[{"$citation":"C32"},{"$citation":"C33"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":fa
lse,"blend_emergent":false,"notes":"Convergent effector for antidepressant + procognitive effects.","_p2":"t2"}
{"id":"p7","source":"pn_BDNF","target":"pn_antidepressant","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":n
ull,"dose_threshold":null},"via":"TrkB","evidence":{"grade":"E3","species":"rodent","system":"CUMS/OVX-IMO","citations":[{"$citation":"C32"}],"inferred":false},"tier":"se
condary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":null,"_p2":"t2"}
{"id":"p8","source":"pn_BDNF","target":"pn_procognitive","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":nul
l,"dose_threshold":null},"via":"TrkB","evidence":{"grade":"E3","species":"rat","system":"fear memory /
LTP","citations":[{"$citation":"C33"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"note
s":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p9","source":"n_cordycepin","target":"pn_5HT2A","type":"expression_down","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"CUMS
depression","route":null,"dose_threshold":"20-40 mg/kg"},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"hippocampus, Western
blot","citations":[{"$citation":"C32"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p10","source":"n_cordycepin","target":"pn_monoamines","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"depression/PD
models","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rodent","system":"HPLC
hippocampus/striatum","citations":[{"$citation":"C32"},{"$citation":"C34"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedba
ck":false,"blend_emergent":false,"notes":"5-HT/NE normalized, striatal DA restored; 5-HIAA turnover reduced.","_p2":"t2","_tier0":"secondary"}
{"id":"p11","source":"pn_monoamines","target":"pn_antidepressant","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"r
oute":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"CUMS","citations":[{"$citation":"C32"}],"inferred":false},"tier":"minor"
,"salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p12","source":"n_cordycepin","target":"pn_corticosterone","type":"decreases_level","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"chronic
stress models","route":"i.p.","dose_threshold":null},"via":"↓PVN CRF/c-fos","evidence":{"grade":"E3","species":"rat","system":"OVX+IMO /
PTSD","citations":[{"$citation":"C35"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Opposite direction reported in unstressed animals (Cordyceps stimulates corticosterone) — context-dependent.","_p2":"t2","_tier0":"secondary"}
{"id":"p13","source":"n_cordycepin","target":"pn_sleep","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":"oral/i.p.","dos
e_threshold":null},"via":"hypothalamic A1/A2A/A2B receptor upregulation","evidence":{"grade":"E3","species":"rat","system":"EEG sleep
architecture","citations":[{"$citation":"C36"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"↑NREM duration + theta power; also ↑hypothalamic melatonin in OVX+IMO.","_p2":"t2","_tier0":"secondary"}
{"id":"p14","source":"n_cordycepin","target":"n_A2AR","type":"expression_down","sign":-1,"quant":null,"selectivity":{"fold":null,"vs":"A1R (largely
unchanged)","note":null},"condition":{"applies_when":"chronic oral 5-10 mg/kg 3 weeks,
hippocampus","route":"oral","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"hippocampal receptor
density","citations":[{"$citation":"C28"},{"$citation":"C26"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"ble
nd_emergent":false,"notes":"Distinct from acute A2AR agonism (e8): chronic dosing downregulates A2AR density, linked to procognitive effect.","_p2":"t2","_tier0":"secondary"}
{"id":"p15","source":"n_A2AR","target":"pn_procognitive","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":nul
l,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"Y-maze/LTP","citations":[{"$citation":"C26"}],"inferred":false},"tier":"minor","sal
ience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Reduced A2AR density improves LTP/spontaneous alternation.","_p2":"t2"}
{"id":"p16","source":"n_cordycepin","target":"pn_RUVBL2","type":"binds","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"human/mouse","system":"crystal structure + cell/tissue clock
reporters","citations":[{"$citation":"C37"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Disassembles RUVBL2-BMAL1 super-complex at E-boxes.","_p2":"t2"}
{"id":"p17","source":"pn_RUVBL2","target":"pn_circadian_shift","type":"causes","sign":1,"quant":{"metric":"phase shift","value":12,"unit":"hours (type-0)","assay":"in
vivo bioluminescence","species":"mouse"},"selectivity":null,"condition":{"applies_when":null,"route":"peripheral
injection","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"jet-lag
model","citations":[{"$citation":"C37"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"BBB-penetrant rapid entrainment.","_p2":"t2"}
{"id":"p18","source":"n_NFkB","target":"pn_mesolimbic","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"nicotine
sensitization","route":"i.p.","dose_threshold":"1-5 mg/kg"},"via":"↓NF-κB translocation → ↓TH/DA in VTA/NAc","evidence":{"grade":"E3","species":"rat","system":"behavioral
sensitization","citations":[{"$citation":"C38"}],"inferred":false},"tier":"minor","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p19","source":"pn_mesolimbic","target":"pn_reward_sensitization","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":
null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"locomotor
sensitization","citations":[{"$citation":"C38"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"No CPP/self-administration data; abuse liability unstudied.","_p2":"t2"}
{"id":"p20","source":"n_cordycepin","target":"pn_TH","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"nigrostriatal, PD
models","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rodent","system":"MPTP/rotenone
SNpc","citations":[{"$citation":"C34"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Neuroprotective preservation of TH+ neurons.","_p2":"t2","_tier0":"secondary"}
{"id":"p21","source":"n_cordycepin","target":"pn_TH","type":"expression_down","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"nicotine-induced
elevation, mesolimbic","route":"i.p.","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"VTA/NAc","citations":[{"$citation":"C38"}],"inf
erred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Opposite-direction TH effect vs p20
(disjoint condition/circuit).","_p2":"t2","_tier0":"secondary"}
{"id":"p22","source":"pn_DA_neuron","target":"pn_pd_neuroprotect","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"
dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"MPTP
PD","citations":[{"$citation":"C34"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes
":null,"_p2":"t2","_tier0":"secondary"}
{"id":"pn_pd_edge_placeholder_fix","source":"pn_DA_neuron","target":"pn_procognitive","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"a
pplies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"MPTP
cognition","citations":[{"$citation":"C39"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":null,"_p2":"t2"}
{"id":"p23","source":"n_cordycepin","target":"pn_AChE","type":"inhibits_enzyme","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"Aβ/glutamate
toxicity","route":null,"dose_threshold":null},"via":"adenosine A1 receptor","evidence":{"grade":"E4","species":"rat","system":"primary hippocampal
neurons","citations":[{"$citation":"C40"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Inhibits toxin-induced AChE activation; A1R-dependent.","_p2":"t2","_tier0":"secondary"}
{"id":"p24","source":"n_PKA","target":"pn_StAR","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"primary Leydig
cells","route":null,"dose_threshold":null},"via":"cAMP-PKA (adenosine receptor)","evidence":{"grade":"E4","species":"mouse","system":"primary Leydig
cells","citations":[{"$citation":"C41"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"H89 blocks; StAR NOT induced in MA-10 tumour cells (uses PLC/PKC there).","_p2":"t2","_tier0":"secondary"}
{"id":"p25","source":"n_cordycepin","target":"pn_SP1","type":"expression_down","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"granulosa-lutein
cells","route":null,"dose_threshold":null},"via":"ERK1/2, adenosine receptors A1/A2A/A3","evidence":{"grade":"E4","species":"human","system":"hGL / KGN
cells","citations":[{"$citation":"C42"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":null,"_p2":"t2"}
{"id":"p26","source":"pn_SP1","target":"pn_StAR","type":"expression_down","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"granulosa-lutein
cells","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"hGL/KGN","citations":[{"$citation":"C42"}],"inferred":false},"t
ier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Cell-type-opposite to Leydig StAR induction
(p24).","_p2":"t2"}
{"id":"p27","source":"pn_StAR","target":"pn_steroidogenesis","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route"
:null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"Leydig
cells","citations":[{"$citation":"C41"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p28","source":"pn_steroidogenesis","target":"pn_testosterone","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"r
oute":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse/rat","system":"in vivo
testosterone","citations":[{"$citation":"C41"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p29","source":"pn_testosterone","target":"pn_male_fertility","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,
"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"aged/diabetic/BPA
testis","citations":[{"$citation":"C43"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p30","source":"n_cordycepin","target":"pn_Hsp90","type":"inhibits_enzyme","sign":-1,"quant":null,"selectivity":{"fold":null,"vs":null,"note":"ADA-dependent;
low-ADA tumours sensitive"},"condition":{"applies_when":"low ADA activity","route":null,"dose_threshold":null},"via":"ATP-competitive N-terminal
binding","evidence":{"grade":"E4","species":"human","system":"melanoma/retinoblastoma/ATRT/DMG cells +
xenograft","citations":[{"$citation":"C44"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Impairs oncogenic client processing.","_p2":"t2"}
{"id":"p31","source":"n_3dATP","target":"pn_EGFR","type":"inhibits_enzyme","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":"ATP-competitive, blocks autophosphorylation","evidence":{"grade":"E4","species":"mouse/human","system":"oral cancer / CTX
model","citations":[{"$citation":"C45"},{"$citation":"C46"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p32","source":"n_3dATP","target":"pn_TdT","type":"activates_enzyme","sign":1,"quant":{"metric":"IC50 (TdT+ leukemia + ADA
inhibition)","value":0.5,"unit":"µM","assay":"cytotoxicity","species":"human"},"selectivity":{"fold":10,"vs":"TdT- cells (10-100x resistant)","note":"3'-dATP alone
insufficient without TdT"},"condition":{"applies_when":"TdT+ leukemic cells, ADA inhibited","route":null,"dose_threshold":null},"via":"3'-dAMP→PKA phosphorylation of
TdT","evidence":{"grade":"E4","species":"human","system":"TdT+ leukemia cell
lines","citations":[{"$citation":"C47"},{"$citation":"C48"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":"Augmented TdT endonuclease activity → DNA laddering/apoptosis.","_p2":"t2","_tier0":"secondary"}
{"id":"p33","source":"pn_TdT","target":"n_apoptosis","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"TdT+
leukemia","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"leukemia
cells","citations":[{"$citation":"C48"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":null,"_p2":"t2"}
{"id":"p34","source":"n_cordycepin","target":"pn_death_receptors","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route"
:null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"colon/prostate/gastric/HCC
cells","citations":[{"$citation":"C49"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"DR3/DR5/Fas → caspase-8 extrinsic apoptosis (adds to intrinsic route in graph).","_p2":"t2","_tier0":"secondary"}
{"id":"p35","source":"pn_death_receptors","target":"n_apoptosis","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"ro
ute":null,"dose_threshold":null},"via":"caspase-8 / tBid","evidence":{"grade":"E4","species":"human","system":"tumour
cells","citations":[{"$citation":"C49"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p36","source":"n_cordycepin","target":"pn_ENT1","type":"transporter_substrate","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"cellular
uptake","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"ovarian cancer / AMPK
studies","citations":[{"$citation":"C50"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"ENT1 required for uptake; NUC-7738 bypasses this.","_p2":"t2"}
{"id":"p37","source":"pn_ENT1","target":"n_3dAMP","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose
_threshold":null},"via":"enables intracellular ADK phosphorylation","evidence":{"grade":"E4","species":"human","system":"cell
lines","citations":[{"$citation":"C51"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Uptake is prerequisite for active metabolite formation.","_p2":"t2","_tier0":"minor"}
{"id":"p38","source":"n_cordycepin","target":"pn_CD47","type":"expression_down","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"colon
cancer","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human/mouse","system":"colon
cancer","citations":[{"$citation":"C2"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Enhances macrophage phagocytosis.","_p2":"t2"}
{"id":"p39","source":"n_cordycepin","target":"pn_PDL1","type":"expression_down","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"d
ose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human/mouse","system":"tumour cells +
splenocytes","citations":[{"$citation":"C45"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Supports antitumour immunity.","_p2":"t2"}
{"id":"p40","source":"n_NRF2","target":"pn_HO1","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thresh
old":null},"via":null,"evidence":{"grade":"E4","species":"mouse/cell","system":"macrophages/ALI","citations":[{"$citation":"C52"}],"inferred":false},"tier":"minor","salie
nce":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p41","source":"pn_HO1","target":"n_antiinflam","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"
dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"LPS-induced
ALI","citations":[{"$citation":"C53"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p42","source":"n_3dAMP","target":"pn_PRPP_AT","type":"inhibits_enzyme","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"antibacterial","route
":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"bacteria","system":"B.
subtilis","citations":[{"$citation":"C2"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"De novo purine biosynthesis feedback inhibition.","_p2":"t2"}
{"id":"p43","source":"n_cordycepin","target":"pn_SARSCoV2_RdRp","type":"inhibits_enzyme","sign":-1,"quant":{"metric":"EC50 (antiviral)","value":2,"unit":"µM","assay":"in
vitro replication","species":"virus"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":"RNA chain termination + Mpro
binding","evidence":{"grade":"E4","species":"in vitro/computational","system":"SARS-CoV-2 assays +
docking","citations":[{"$citation":"C54"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":null,"_p2":"t2"}
{"id":"p44","source":"pn_SARSCoV2_RdRp","target":"pn_covid_tx","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dos
e_threshold":null},"via":null,"evidence":{"grade":"E4","species":"in
vitro","system":"antiviral","citations":[{"$citation":"C54"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blen
d_emergent":false,"notes":"No cordycepin-monotherapy clinical trial.","_p2":"t2"}
{"id":"p45","source":"n_cordycepin","target":"pn_eryptosis","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"leukemia IC50
range","route":null,"dose_threshold":null},"via":"Ca2+/µ-calpain (caspase-3-independent)","evidence":{"grade":"E4","species":"mouse","system":"erythrocytes in
vitro","citations":[{"$citation":"C55"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p46","source":"n_AMPK","target":"pn_erythroid_diff","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":n
ull,"dose_threshold":null},"via":"↓Hba/Hbb/Gata-1/Alas-2","evidence":{"grade":"E3","species":"mouse","system":"5-FU anemia
model","citations":[{"$citation":"C29"}],"inferred":false},"tier":"primary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p47","source":"pn_erythroid_diff","target":"pn_anemia","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"chemotherapy
setting","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"5-FU
anemia","citations":[{"$citation":"C29"}],"inferred":false},"tier":"primary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Delayed reticulocyte recovery; worsens anemia.","_p2":"t2","_tier0":"secondary"}
{"id":"p48","source":"pn_eryptosis","target":"pn_anemia","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"mouse","system":"erythrocytes","citations":[{"$citation":"C55"}],"inferred":false},"tier":"minor","salience":0
.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":null,"_p2":"t2"}
{"id":"p49","source":"n_cordycepin","target":"pn_platelet_inhib","type":"causes","sign":1,"quant":{"metric":"IC50 (ADP,
WIB801C)","value":18.5,"unit":"µg/mL","assay":"aggregometry","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"v
ia":"↑cAMP/cGMP, ↓[Ca2+]i, ↓TXA2, VASP/IP3R phosphorylation","evidence":{"grade":"E4","species":"human","system":"platelets in
vitro","citations":[{"$citation":"C56"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p50","source":"pn_platelet_inhib","target":"pn_bleeding_risk","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"co-use with
antiplatelet/anticoagulant","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E6","species":"human","system":"extrapolation from in vitro antiplatelet
activity","citations":[],"inferred":true},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Theoretical
bleeding risk inferred from robust in vitro antiplatelet mechanism; no clinical bleeding events reported.","_p2":"t2"}
{"id":"p51","source":"n_cordycepin","target":"pn_Tcell_suppression","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"mitogen-stimulat
ed lymphocytes","route":null,"dose_threshold":null},"via":"NF-κB / NFAT
inhibition","evidence":{"grade":"E4","species":"human/mouse","system":"PBMC/splenocytes","citations":[{"$citation":"C57"}],"inferred":false},"tier":"minor","salience":0.4
5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Bidirectional: restores immunity in CTX-immunosuppressed
hosts.","_p2":"t2","_tier0":"secondary"}
{"id":"p52","source":"pn_Tcell_suppression","target":"pn_immunosuppression_ae","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"
route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"EAE/asthma
models","citations":[{"$citation":"C57"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Clinical infection risk uncharacterized.","_p2":"t2"}
{"id":"p53","source":"n_cordycepin","target":"pn_AKI","type":"adverse_effect","sign":1,"quant":{"metric":"cases","value":11,"unit":"reports
(Thailand)","assay":"pharmacovigilance","species":"human"},"selectivity":null,"condition":{"applies_when":"commercial C. militaris
products","route":"oral","dose_threshold":null},"via":"possible COX-2-mediated renal vasoconstriction / dehydration; confounded by
contaminants","evidence":{"grade":"E2","species":"human","system":"post-marketing
surveillance","citations":[{"$citation":"C58"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Causality UNCERTAIN — arsenic/mycotoxin contamination and corticosteroid adulteration are major confounders; cordycepin is renoprotective in controlled
models.","_p2":"t2","_tier0":"secondary"}
{"id":"p54","source":"n_cordycepin","target":"pn_insulin_dysreg","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"normal/oxi
dative-damaged β-cells","route":null,"dose_threshold":null},"via":"PDX-1/GLUT1/Akt upregulation","evidence":{"grade":"E4","species":"rat","system":"INS-1
β-cells","citations":[{"$citation":"C59"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":null,"_p2":"t2"}
{"id":"p55","source":"n_cordycepin","target":"pn_insulin_dysreg","type":"decreases_level","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"glucose-s
timulated isolated islets","route":null,"dose_threshold":null},"via":"adenylate cyclase inhibition","evidence":{"grade":"E4","species":"rat","system":"isolated pancreatic
islets","citations":[{"$citation":"C60"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Opposite direction to p54 (disjoint condition); dose/model-dependent.","_p2":"t2"}
{"id":"p56","source":"n_polyA","target":"pn_OA_tx","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"MIA/DMM rodent
OA","route":"oral","dose_threshold":"8-16 mg/kg"},"via":"polyadenylation inhibition, CPSF4/WDR33 cytoplasmic sequestration in
macrophages","evidence":{"grade":"E3","species":"rodent","system":"OA
models","citations":[{"$citation":"C61"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p57","source":"pn_antidepressant","target":"pn_depression_indication","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"preclin
ical","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rodent","system":"depression/anxiety
models","citations":[{"$citation":"C30"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"No human RCT of purified cordycepin; adjuvant C. militaris trial did not improve sleep.","_p2":"t2","_tier0":"secondary"}
{"id":"p58","source":"pn_sleep","target":"pn_insomnia_tx","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"C. sinensis fermentation
broth","route":"oral","dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCT, primary insomnia,
PSQI","citations":[{"$citation":"C62"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Multi-component preparation, NOT purified cordycepin — attribution to cordycepin is indirect.","_p2":"t2","_tier0":"secondary"}
{"id":"p59","source":"n_cordycepin","target":"pn_BPH_tx","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"open-label
pilot","route":"oral","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"uncontrolled 62-patient
pilot","citations":[{"$citation":"C57"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"↓IPSS, ↑Qmax, ↓prostate size, ↑IIEF; no control group.","_p2":"t2"}
{"id":"p60","source":"n_cordycepin","target":"pn_gut_microbiota","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"type-2 diabetes /
hyperlipidaemia model","route":"oral","dose_threshold":"50 mg/kg"},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"T2D + hyperlipidaemia mice,
16S/metabolomics","citations":[{"$citation":"C63"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent
":false,"notes":"Microbiota remodelling associated with metabolic improvement.","_p2":"t3","_tier0":"secondary"}
{"id":"p61","source":"pn_gut_microbiota","target":"pn_bile_acids","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"
dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"T2D/hyperlipidaemia mice, bile-acid
profiling","citations":[{"$citation":"C63"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Association only; causal microbiota→bile-acid link not formally demonstrated.","_p2":"t3","_tier0":"secondary"}
{"id":"p62","source":"pn_bile_acids","target":"n_metabolic","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":
null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"T2D/hyperlipidaemia
mice","citations":[{"$citation":"C63"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Bile-acid axis proposed as one contributor to glucose/lipid lowering.","_p2":"t3","_tier0":"secondary"}
{"id":"p63","source":"n_metabolic","target":"pn_T2D_tx","type":"treats","sign":1,"quant":{"metric":"cordycepin dose","value":50,"unit":"mg/kg","assay":"fasting glucose /
OGTT / serum lipids / transaminases","species":"mouse"},"selectivity":null,"condition":{"applies_when":"preclinical","route":"oral","dose_threshold":null},"via":null,"evi
dence":{"grade":"E3","species":"mouse","system":"T2D + hyperlipidaemia
model","citations":[{"$citation":"C63"}],"inferred":false},"tier":"primary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Purified cordycepin (not just extract) lowered glucose, lipids and transaminases; no human data. Complements MASLD node n_masld.","_p2":"t3","_tier0":"secondary"}
{"id":"p64","source":"n_cordycepin","target":"pn_Notch1","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"cerebral
ischaemia","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rodent","system":"ischaemic stroke model +
microglia","citations":[{"$citation":"C64"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Direction (inhibition of pro-inflammatory Notch1 activation) inferred from anti-neuroinflammatory readout; exact sign of Notch1 modulation not fully
resolvable from title/abstract.","_p2":"t3"}
{"id":"p65","source":"pn_Notch1","target":"pn_microglia","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"cerebral
ischaemia","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rodent","system":"ischaemic brain /
microglia","citations":[{"$citation":"C64"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Notch1 signalling drives microglial neuroinflammatory activation; cordycepin suppresses this axis.","_p2":"t3","_tier0":"secondary"}
{"id":"p66","source":"pn_microglia","target":"pn_stroke_tx","type":"worsens","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"cerebral
ischaemia","route":null,"dose_threshold":null},"via":"neuroinflammation","evidence":{"grade":"E3","species":"rodent","system":"ischaemic stroke
model","citations":[{"$citation":"C64"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Microglial neuroinflammation aggravates ischaemic injury; cordycepin's suppression of it is neuroprotective (net cordycepin effect =
amelioration).","_p2":"t3","_tier0":"secondary"}
{"id":"e62","source":"n_cordycepin","target":"n_pk_limit","type":"causes","sign":1,"quant":{"metric":"plasma
half-life","value":1.6,"unit":"minutes","assay":"PK","species":"human"},"selectivity":null,"condition":{"applies_when":"systemic dosing without ADA
inhibitor/ProTide","route":"IV/oral","dose_threshold":null},"via":"ADA deamination + poor hENT1 uptake","evidence":{"grade":"E2","species":"human","system":"PK (review +
NUC-7738 program)","citations":[{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":0.65,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emerg
ent":false,"notes":"Central PK limitation that undermines all in-vivo efficacy of parent cordycepin."}
## GRAPH2 overflow
{"nodes":[{"id":"n_3dADP","label":"Cordycepin diphosphate
(3'-dADP)","layer":1,"kind":"metabolite","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"minor","mechanism_confidence":"medium","notes":"Intermediate
collapsed into e3; accumulates only at high cordycepin concentrations."},{"id":"n_RNAPII","label":"RNA polymerase
I/II","layer":2,"kind":"enzyme","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":"3'-dATP inhibits
rRNA/mRNA synthesis and terminates growing RNA (Siev/Penman 1969)."},{"id":"n_A2BR","label":"Adenosine A2B receptor
(ADORA2B)","layer":2,"kind":"target_protein","primary_id":"UniProt:P29275","xrefs":["GtoPdb:20"],"identity_status":"verified","tier":"minor","mechanism_confidence":"low",
"notes":"Docking -2.14 kcal/mol; functional role in sperm capacitation."},{"id":"n_PKA","label":"Protein kinase A
(PKA)","layer":5,"kind":"kinase","primary_id":"UniProt:P17612","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"cAMP-de
pendent; direction depends on receptor subtype (↑ in A2A-driven sperm capacitation; ↓ in A1/A3 tumour signaling)."},{"id":"n_JNK1","label":"JNK1
(MAPK8)","layer":5,"kind":"kinase","primary_id":"UniProt:P45983","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Requi
red for p53-independent p21WAF1 induction and G2/M arrest in colon cancer."},{"id":"n_ACC","label":"Acetyl-CoA carboxylase
(ACC)","layer":5,"kind":"enzyme","primary_id":"UniProt:Q13085","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":"Canonical
AMPK substrate; phosphorylation confirms AMPK activation."},{"id":"n_NRF2","label":"NRF2
(NFE2L2)","layer":6,"kind":"transcription_factor","primary_id":"UniProt:Q16236","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium"
,"notes":"AMPK→NRF2 (Keap1 degradation) antioxidant response prevents senescence."},{"id":"n_p21","label":"p21WAF1
(CDKN1A)","layer":6,"kind":"gene","primary_id":"UniProt:P38936","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":"Upregula
ted (p53-dependent and JNK1/TGF-β-dependent routes)."},{"id":"n_ROS","label":"Reactive oxygen
species","layer":7,"kind":"cellular_process","primary_id":"GO:0006979","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":
"↑ROS drives apoptosis in tumour cells; ↓oxidative stress in normal tissue (context-dependent)."},{"id":"n_senescence","label":"Cellular
senescence","layer":7,"kind":"cellular_process","primary_id":"GO:0090398","xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","note
s":"Inhibited via AMPK/NRF2; basis for radiation-ulcer prevention and geroprotection
claim."},{"id":"n_hepatocyte","label":"Hepatocytes","layer":8,"kind":"cell_tissue","primary_id":"CL:0000182","xrefs":[],"identity_status":"verified","tier":"secondary","m
echanism_confidence":"medium","notes":"MASLD target tissue; AMPK/mitophagy site."},{"id":"n_geroprotect","label":"Geroprotective / radioprotective
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Vendor claim;
supported indirectly by AMPK/NRF2 senescence inhibition in rodents; no human data."},{"id":"n_ergogenic","label":"Ergogenic / performance
effect","layer":9,"kind":"phenotype","primary_id":null,"xrefs":[],"identity_status":"unverified","tier":"minor","mechanism_confidence":"low","notes":"Vendor claim; no
verified human ergogenic trial retrieved."},{"id":"n_hepatorenal","label":"Hepatic / renal
toxicity","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":[],"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Reporte
d with cordycepin+pentostatin combination in trypanosomiasis mouse model and clinical
combos."}],"edges":[{"id":"e52","source":"n_3dATP","target":"n_RNAPII","type":"inhibits_enzyme","sign":-1,"quant":null,"selectivity":{"fold":null,"vs":null,"note":"RNA
Pol I (rRNA) more sensitive than Pol II in vitro"},"condition":{"applies_when":"higher intracellular
3'-dATP","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"HeLa nucleolar RNA
synthesis","citations":[{"$citation":"C25"}],"inferred":false},"tier":"minor","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Chain termination of rRNA/mRNA at higher
exposure.","_tier0":"secondary"},{"id":"e53","source":"n_cordycepin","target":"n_A2BR","type":"agonist","sign":1,"quant":{"metric":"docking binding
energy","value":-2.14,"unit":"kcal/mol","assay":"molecular
docking","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human",
"system":"docking + sperm functional
assay","citations":[{"$citation":"C7"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"A2B involvement in sperm capacitation; low
affinity."},{"id":"e54","source":"n_cAMP","target":"n_PKA","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"A2A/A2B
(↑cAMP)","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"sperm
capacitation","citations":[{"$citation":"C7"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"cAMP/PKA drives tyrosine phosphorylation in capacitation; opposite in Gi-coupled tumour
context.","_tier0":"secondary"},{"id":"e55","source":"n_cordycepin","target":"n_JNK1","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"a
pplies_when":"colon cancer cells","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"HCT116 (SP600125 / JNK1
siRNA)","citations":[{"$citation":"C21"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"JNK1→p21WAF1→G2/M arrest, p53-independent.","_tier0":"secondary"},{"id":"e56","source":"n_JNK1","target":"n_p21","type":"expression_up","sign":1,"quant":null,"sele
ctivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"HCT116 colon
cancer","citations":[{"$citation":"C21"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"p21 also induced by p53 (e33
pathway).","_tier0":"secondary"},{"id":"e57","source":"n_AMPK","target":"n_ACC","type":"phosphorylates","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_wh
en":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"fibroblasts (radiation
model)","citations":[{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"p-ACC confirms AMPK activation; inhibits fatty-acid
synthesis.","_tier0":"secondary"},{"id":"e58","source":"n_AMPK","target":"n_NRF2","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_wh
en":null,"route":null,"dose_threshold":null},"via":"Keap1 degradation / GSK-3β
inhibition","evidence":{"grade":"E3","species":"mouse","system":"fibroblasts/HaCaT","citations":[{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.5,"col
lapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Antioxidant ARE
program.","_tier0":"secondary"},{"id":"e59","source":"n_NRF2","target":"n_senescence","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"a
pplies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"irradiated fibroblasts
(p16/p21)","citations":[{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Senescence inhibition prevents radiation
ulcer.","_tier0":"secondary"},{"id":"e60","source":"n_senescence","target":"n_geroprotect","type":"ameliorates","sign":-1,"quant":null,"selectivity":null,"condition":{"ap
plies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"radiation-ulcer rodent
model","citations":[{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Mechanistic support for geroprotector/radioprotector claim; human evidence
lacking.","_tier0":"secondary"},{"id":"e61","source":"n_cordycepin","target":"n_ergogenic","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_
when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E0","species":"human","system":"vendor claim / no controlled human trial
retrieved","citations":[],"inferred":true},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Unverifie
d vendor ergogenic claim; retained as E0 with no supporting citation per
rules."},{"id":"e63","source":"n_pentostatin","target":"n_hepatorenal","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"cordy
cepin co-administered with pentostatin","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"T. evansi infection
model","citations":[{"$citation":"C2"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":true,"note
s":"Combination liver/kidney damage and hematologic
reductions.","_tier0":"secondary"},{"id":"e64","source":"n_autophagy","target":"n_hepatocyte","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condit
ion":{"applies_when":null,"route":null,"dose_threshold":null},"via":"Parkin mitophagy","evidence":{"grade":"E3","species":"mouse","system":"MASLD
hepatocytes/L02","citations":[{"$citation":"C17"}],"inferred":false},"tier":"minor","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent
":false,"notes":"Restores mitochondrial homeostasis in hepatocytes.","_tier0":"secondary"}]}
## GRAPH2 catalog_check
{"$graph1":"catalog_check"}
## GRAPH2 warnings
{"$graph1":"warnings"}
## GRAPH2 pass2
{"turns":[{"turn":"t2","name":"audit","article_id":"<id>","truncated":false,"summary":"Most important changes: added a large
neuropsychiatric branch the first pass missed — rapid AMPA/GluA1-dependent antidepressant action, IL-4-dependent anxiolysis, BDNF/TrkB, monoamine and 5-HT2A regulation,
HPA-axis/corticosterone lowering, NREM-sleep promotion, and RUVBL2-mediated circadian phase-shifting.\nAdded major off-targets with reported activity: Hsp90
(ATP-competitive, ADA-dependent), EGFR, TdT, death receptors (DR3/DR5/Fas), ENT1/ENT2 uptake, CD47/PD-L1 immune checkpoints, and PRPP amidotransferase.\nAdded
cell-type-divergent steroidogenesis (StAR up in Leydig via PKA vs down in granulosa via SP1) and a bidirectional TH and insulin story as explicit condition-split
edges.\nAdded adverse effects the first pass lacked: standalone eryptosis/AMPK-driven anemia, in vitro human antiplatelet activity (theoretical bleeding, E6), a
confounded Thai AKI pharmacovigilance signal, and immunosuppression.\nReported clear negatives — no MAO inhibition, no Russian-language sources, no mammalian
RNR/m6A-writer targeting, and no reward/CPP, EPS, or dependence data — so gaps are distinguishable from unsearched
areas.","counts":{"add_nodes":50,"add_edges":60,"revise":4,"retract":0,"verdicts":0}},{"turn":"t3","name":"literature","article_id":"<id>"
,"truncated":false,"summary":"Two of the fourteen papers were usable; both are primary rodent (E3) studies of purified cordycepin and each opened a branch the earlier
passes lacked.\n\nPMID:42695401 adds a gut-microbiota → bile-acid → metabolic axis with a preclinical type-2-diabetes/hyperlipidaemia indication (cordycepin 50 mg/kg
lowering glucose, lipids and transaminases).\n\nPMID:41913462 adds a CNS microglia/Notch1 branch and a preclinical ischaemic-stroke neuroprotection node, distinct from
the existing peripheral macrophage M1→M2 edge.\n\nThe other twelve are lexical \"adenine\" matches — genomic N6-methyladenine epigenetics (bacteria, fungi, human brain),
vidarabine, DOT1L quinazoline analogs, or ecto-nucleotidase biology — none involving cordycepin, so all were rejected with no transferable evidence.\n\nNo prior edges
required revision or retraction; the negatives added clarify that the \"adenine-methylation\" literature is not a hidden cordycepin
target.","counts":{"add_nodes":6,"add_edges":7,"revise":0,"retract":0,"verdicts":14}},{"turn":"t4","name":"finalize","article_id":"<id>","
truncated":false,"summary":"Fixed the schema error by adding node `pn_pd_neuroprotect`, giving edge p22 a valid target; no unverified citations or unfit revisions
remained from earlier turns.\n\nRe-tiered to a readable core of exactly 40 nodes and 45 edges (28 primary + 17 secondary); all other edges fall to minor.\n\nThe primary
spine traces compound → active metabolites (3'-dAMP/3'-dATP) → the three defining mechanisms (PAP/polyadenylation, AMPK→mTOR, NF-κB) → cellular effects →
antitumour/anti-inflammatory/metabolic/antidepressant phenotypes → clinical and adverse endpoints.\n\nSecondary tier carries the key supporting branches and off-targets
(ADA deamination, NUC-7738 ProTide, ENT1 uptake, A1/A3 receptors, Hsp90, autophagy/MASLD, BDNF, Notch1).\n\nReconciled five opposite-sign conflicts (cAMP, A2AR
acute-vs-chronic, TH, StAR, insulin) by scoping each to disjoint condition/receptor/cell-type/time-course rather than deleting either
edge.","counts":{"add_nodes":1,"add_edges":0,"revise":2,"retract":0,"verdicts":0,"retier":{"primary":28,"secondary":17,"changed":75,"unknown":0},"reconciled":5}}],"verdic
ts":[{"pmid":"35042054","used":false,"access":"excerpt_only","reason":"Bacterial (D. radiodurans) genomic N6-adenine DNA methylation; unrelated to cordycepin. Lexical
'adenine' match only.","turn":"t3"},{"pmid":"25494783","used":false,"access":"excerpt_only","reason":"MD-simulation hydration study of methylated DNA (DpnI/BDNF
promoter); no cordycepin. The BDNF mention is a DNA sequence, not the neurotrophin
pathway.","turn":"t3"},{"pmid":"42695401","used":true,"access":"excerpt_only","reason":"Primary animal study of purified cordycepin (50 mg/kg) in T2D/hyperlipidaemic mice
showing lower glucose/lipids/transaminases with gut microbial and bile-acid shifts. E3; supports new metabolic/microbiota
branch.","turn":"t3"},{"pmid":"28546576","used":false,"access":"excerpt_only","reason":"Fungal genomic N6-methyladenine biology; not cordycepin pharmacology despite
Cordyceps being a fungus. No mechanistic edge.","turn":"t3"},{"pmid":"2050997","used":false,"access":"excerpt_only","reason":"RCT of adenine-arabinoside (vidarabine) in
hepatitis B — a different compound; results do not transfer to cordycepin.","turn":"t3"},{"pmid":"18396448","used":false,"access":"excerpt_only","reason":"Review of
bacterial gene regulation by DNA adenine methylation; not primary evidence and unrelated to
cordycepin.","turn":"t3"},{"pmid":"41867823","used":false,"access":"excerpt_only","reason":"Human brain N6-adenine DNA methylation aging clock; genomic epigenetics, no
cordycepin involvement.","turn":"t3"},{"pmid":"16018583","used":false,"access":"excerpt_only","reason":"Adenine-nucleotide ecto-nucleotidase hydrolysis after
quinolinic-acid seizures; concerns endogenous adenine nucleotides, not cordycepin.","turn":"t3"},{"pmid":"41575996","used":false,"access":"excerpt_only","reason":"Adenine
deaminase enzymology for wort purine removal; not cordycepin (enzyme acts on free adenine, not 3'-deoxyadenosine
pharmacology).","turn":"t3"},{"pmid":"35332778","used":false,"access":"excerpt_only","reason":"Quinazoline-adenine analog DOT1L inhibitor; a distinct synthetic compound,
does not transfer to cordycepin.","turn":"t3"},{"pmid":"16959970","used":false,"access":"title_only","reason":"Review of bacterial epigenetic gene regulation; not primary
evidence, no cordycepin content.","turn":"t3"},{"pmid":"21278417","used":false,"access":"title_only","reason":"Fluorescent adenine analog for DNA base-mimicking; a
different probe molecule, irrelevant to cordycepin.","turn":"t3"},{"pmid":"41913462","used":true,"access":"excerpt_only","reason":"Primary rodent study: cordycepin
alleviates ischaemic brain injury by suppressing microglial neuroinflammation via Notch1. E3; supports new microglia/Notch1/stroke
branch.","turn":"t3"},{"pmid":"31216025","used":false,"access":"excerpt_only","reason":"Salmonella std fimbrial operon regulation by DNA adenine methylation; bacterial
genetics, unrelated to cordycepin.","turn":"t3"}],"searched_not_found":[{"topic":"Monoamine oxidase (MAO-A/B) inhibition","detail":"Searched neurotransmitter-degrading
enzymes; cordycepin raises monoamine levels but NO direct evidence of MAO enzyme inhibition or expression change was found — the monoamine changes appear
indirect.","turn":"t2"},{"topic":"Russian / Eastern European primary literature","detail":"Explicitly searched for Bulletin of Experimental Biology and Medicine, Advances
in Gerontology, and Neuroscience & Behavioral Physiology sources; none retrieved. The cordycepin literature is overwhelmingly Chinese, Korean, Taiwanese, and
Western.","turn":"t2"},{"topic":"Direct mammalian ribonucleotide reductase (RNR) inhibition","detail":"RNR was investigated only as a biosynthetic enzyme in C. militaris
(ADP→2'-deoxyADP); no evidence cordycepin is a mammalian RNR inhibitor.","turn":"t2"},{"topic":"m6A methyltransferase/demethylase (METTL3/14, FTO, ALKBH5)
modulation","detail":"Cordycepin appears in m6A literature only as a transcription-halting tool compound for mRNA decay assays, not as a direct writer/eraser/reader
modulator.","turn":"t2"},{"topic":"Dopamine, serotonin, GABA receptor EXPRESSION modulation (beyond 5-HT2A and adenosine receptors)","detail":"Searched
receptor/transporter expression; only 5-HT2A downregulation and adenosine-receptor expression changes documented. No direct D1/D2/DAT/SERT expression data
found.","turn":"t2"},{"topic":"Reward assays — conditioned place preference, self-administration, intracranial self-stimulation, abuse liability","detail":"Only sucrose
preference (anhedonia proxy) and nicotine locomotor sensitization were found; no operant reward, CPP, or dependence/withdrawal studies
exist.","turn":"t2"},{"topic":"Motor adverse effects — akathisia, EPS, tardive dyskinesia, tremor","detail":"Searched motor pharmacology; cordycepin did NOT induce
hyperlocomotion and improved motor scores in PD models. No EPS/akathisia/dyskinesia signals reported (negative finding).","turn":"t2"},{"topic":"Compulsivity / OCD-like
behavior and mania/psychosis signals","detail":"No behavioral studies of compulsivity, perseveration, or psychotomimetic effects were identified for
cordycepin.","turn":"t2"},{"topic":"Chronic-dosing tolerance, receptor desensitization, rebound/withdrawal","detail":"Antidepressant/anxiolytic effects persisted over
5-21 days without reported tolerance, but no dedicated desensitization, rebound-insomnia, or discontinuation studies were found.","turn":"t2"},{"topic":"Ion channel
activity (hERG, Nav, Cav, TRP) and cardiac electrophysiology safety","detail":"Searched channel targets; only indirect platelet Ca2+ mobilization and reported
antiarrhythmic/coronary vasodilator effects noted — no direct hERG or ion-channel binding data retrieved.","turn":"t2"},{"topic":"Human pharmacovigilance beyond Thai AKI
cluster (FAERS/WHO VigiBase)","detail":"Only the Thai C. militaris AKI post-marketing series was found; no structured FAERS/VigiBase disproportionality analysis for
cordycepin was retrieved.","turn":"t2"},{"topic":"Gut microbiota / bile-acid axis (previous patch gap)","detail":"The first two passes did not represent the
microbiota–bile-acid contribution to cordycepin's metabolic effect; PMID:42695401 now fills this and is added (p60-p63).","turn":"t3"},{"topic":"Microglial
neuroinflammation and Notch1 signalling (previous patch gap)","detail":"Prior passes captured peripheral macrophage M1→M2 shift but not CNS microglia or Notch1;
PMID:41913462 adds a microglia/Notch1 ischaemic-stroke branch (p64-p66).","turn":"t3"},{"topic":"DNA N6-adenine methylation as a cordycepin target","detail":"Multiple
retrieved hits (PMID:35042054, 28546576, 41867823, 18396448, 16959970, 31216025, 25494783) concern genomic N6-methyladenine biology in bacteria/fungi/brain; none involve
cordycepin or 3'-deoxyadenosine pharmacology — the term match is purely lexical ('adenine'). No edge
supported.","turn":"t3"}],"conflicts":[],"unresolved":[],"reconciled":[{"edges":["e14","e15"],"resolution":"Opposite cAMP direction reconciled by receptor coupling: e14
(decrease) now scoped to Gi-coupled A1/A3 engagement, e15 (increase) to Gs-coupled A2A/A2B engagement (e.g. sperm capacitation). Both retained with disjoint
condition.applies_when.","turn":"t4"},{"edges":["e8","p14"],"resolution":"A2AR interaction is biphasic: e8 (acute agonism) scoped to single-dose exposure; p14
(expression_down of hippocampal A2AR density, procognitive) scoped to chronic 3-week dosing. Separated by time course rather than treated as a sign conflict; both
kept.","turn":"t4"},{"edges":["p20","p21"],"resolution":"Opposite tyrosine-hydroxylase effects reconciled by circuit/model: p20 (up) in nigrostriatal neurons under
neurotoxin PD models (neuroprotective preservation); p21 (down) of nicotine-elevated TH in the mesolimbic VTA/NAc (anti-sensitization). Disjoint condition.applies_when
already present; no sign change needed.","turn":"t4"},{"edges":["p24","p27","p26"],"resolution":"Cell-type-divergent StAR regulation: in primary Leydig cells cAMP-PKA
raises StAR (p24/p27, steroidogenesis up); in human granulosa-lutein cells reduced SP1 lowers StAR (p26). Separated by cell type; both retained as
minor.","turn":"t4"},{"edges":["p54","p55"],"resolution":"Bidirectional insulin effect reconciled by model: p54 (increase, PDX-1/GLUT1/Akt) in normal/oxidative-damaged
INS-1 beta-cells; p55 (decrease, adenylate-cyclase inhibition) in glucose-stimulated isolated islets. Disjoint condition.applies_when; both kept as minor,
dose/model-dependent.","turn":"t4"}]}
## GRAPH2 akathisia
{"$rawRecord":true}
## Historical v2 selections — challenge, not ground truth
{"id":"cordy","st":{"acute":{"anti":[{"s":"mech","i":1,"prov":"inferred","why":"inf bridge: 'A2A antagonists attenuate aripiprazole/MP-10 akathisia-like behavior';
cordycepin lowers A2A tone"}],"pro":[],"ten":"A2A-lowering is hippocampal; basal-ganglia A2A effect of cordycepin unmeasured - anti-akathisia bridge is borrowed-region
inference"},"tardive":{"anti":[{"s":"mech","i":0,"prov":"direct","why":"A1 activation 'presynaptically reducing both glutamate and GABA release'; glutamate drive is a
dyskinesia driver"},{"s":"mech","i":2,"prov":"inferred","why":"inf: NF-kB suppression is 'an inferred disease-modifying mechanism for persistence' at the striatal p65
node"},{"s":"mech","i":3,"prov":"inferred","why":"inf: AMPK/mTOR axis is 'an inferred protective axis' - but 'either protective or degenerative depending on
context'"}],"pro":[],"ten":"record: 'in TD an A2A agonist is instead beneficial, so direction is unresolved' - cordycepin lowers A2A, opposite manipulation at the shared
node"},"withdrawal":{"anti":[],"pro":[],"ten":null},"chronic_persistent":{"anti":[{"s":"mech","i":2,"prov":"inferred","why":"inf: NF-kB suppression is 'an inferred
disease-modifying mechanism for persistence'"},{"s":"mech","i":3,"prov":"inferred","why":"inf: AMPK/mTOR axis is 'an inferred protective axis', untested in akathisia or
TD"},{"s":"mech","i":0,"prov":"direct","why":"A1 activation 'presynaptically reducing both glutamate and GABA release' - plausible
counter-mechanism"}],"pro":[],"ten":null}},"par":"Direction is inferential: A2A lowering is hippocampal; A2A antagonism aids acute EPS but agonism aids TD. Cross-record:
Urolithin B claims protection via AMPK inhibition - opposite manipulation at cordycepin's protective AMPK/mTORC1 node."}
## Complete citation dictionary
C1: {"id":"PMID:31991096","title":"Mechanism of Activation of AMPK by Cordycepin","year":2020}
C2: {"id":null,"title":"Cordycepin: A review of strategies to improve the bioavailability and efficacy","year":2023}
C3: {"id":"PMID:31953681","title":"Exploring the binding modes of cordycepin to human adenosine deaminase 1 (ADA1) compared to adenosine and 2'-deoxyadenosine","year":2020}
C4: {"id":"PMID:34497073","title":"The Novel Nucleoside Analogue ProTide NUC-7738 Overcomes Cancer Resistance Mechanisms in Vitro and in a First-in-Human Phase I Clinical
Trial","year":2021}
C5: {"id":"PMID:16073440","title":"Specific inhibition of chromatin-associated poly(A) synthesis in vitro by cordycepin 5'-triphosphate","year":1977}
C6: {"id":"PMID:34808556","title":"Cordycepin suppresses glutamatergic and GABAergic synaptic transmission through activation of A1 adenosine receptor in rat hippocampal
CA1 pyramidal neurons","year":2022}
C7: {"id":null,"title":"Cordycepin improves hyperactivation and acrosome reaction through adenosine receptors during human sperm capacitation in vitro","year":2024}
C8: {"id":"PMID:26622539","title":"Apoptosis and inhibition of proliferation of cancer cells induced by cordycepin","year":2015}
C9: {"id":null,"title":"Research Progress on the Role of Natural Active Substances in Regulating Adenosine Pathway in Tumor Therapy","year":2026}
C10: {"id":"PMID:30182857","title":"Cordycepin downregulates CDK-2 to interfere with cell cycle and increases apoptosis by generating ROS in cervical cancer cells: in
vitro and in silico study","year":2018}
C11: {"id":"PMID:42526773","title":"Cordycepin inhibits pancreatic cancer progression and enhances gemcitabine sensitivity by targeting the CDK2/E2F2 axis to modulate
TNNI2 expression","year":2026}
C12: {"id":null,"title":"Cancer biology and molecular genetics of A3 adenosine receptor","year":2022}
C13: {"id":null,"title":"Cordycepin prevents radiation ulcer by inhibiting cell senescence via NRF2 and AMPK in rodents","year":2019}
C14: {"id":"PMID:24086728","title":"Cordycepin regulates GSK-3β/β-catenin signaling in human leukemia cells","year":2013}
C15: {"id":"PMID:19940154","title":"Cordycepin inhibits protein synthesis and cell adhesion through effects on signal transduction","year":2010}
C16: {"id":"PMID:25590866","title":"Cordycepin induces cell cycle arrest and apoptosis by inducing DNA damage and up-regulation of p53 in leukemia cells","year":2015}
C17: {"id":"PMID:39793718","title":"Cordycepin alleviates metabolic dysfunction-associated liver disease by restoring mitochondrial homeostasis and reducing oxidative
stress via Parkin-mediated mitophagy","year":2025}
C18: {"id":"PMID:42057256","title":"Research progress on the molecular mechanisms of cordycepin in modulating inflammation","year":2026}
C19: {"id":"PMID:23118416","title":"Inhibition of polyadenylation reduces inflammatory gene induction","year":2012}
C20: {"id":"PMID:30277143","title":"Cordycepin in anticancer research: molecular mechanism of therapeutic effects","year":2018}
C21: {"id":"PMID:19833164","title":"c-Jun N-terminal kinase 1 is required for cordycepin-mediated induction of G2/M cell-cycle arrest via p21WAF1 expression in human
colon cancer cells","year":2010}
C22: {"id":null,"title":"An immunomodulatory mushroom, Cordyceps militaris, and its constituents: a review of in vitro/in vivo studies and clinical trials","year":2026}
C23: {"id":"PMID:30766785","title":"Cordycepin promotes browning of white adipose tissue through an AMP-activated protein kinase (AMPK)-dependent pathway","year":2019}
C24: {"id":"PMID:9356305","title":"Toxicity of cordycepin in combination with the adenosine deaminase inhibitor 2'-deoxycoformycin in beagle dogs","year":1997}
C25: {"id":"PMID:5783871","title":"The selective interruption of nucleolar RNA synthesis in HeLa cells by cordycepin","year":1969}
C26: {"id":null,"title":"Cordycepin Improves Behavioral-LTP and Dendritic Structure in Hippocampal CA1 Area of Rats","year":2019}
C27: {"id":null,"title":"A novel nucleoside rescue metabolic pathway may be responsible for therapeutic effect of orally administered cordycepin","year":2019}
C28: {"id":null,"title":"Effects of Cordycepin on Spontaneous Alternation Behavior and Adenosine Receptors Expression in Hippocampus","year":2018}
C29: {"id":null,"title":"Cordycepin Deteriorates 5' Fluorouracil-Induced Anaemia by AMPK Activation","year":2025}
C30: {"id":null,"title":"3'-Deoxyadenosine (Cordycepin) Produces a Rapid and Robust Antidepressant Effect via Enhancing Prefrontal AMPA Receptor Signaling
Pathway","year":2016}
C31: {"id":null,"title":"Interleukin-4 Signalling Pathway Underlies the Anxiolytic Effect Induced by 3-Deoxyadenosine","year":2019}
C32: {"id":null,"title":"Antidepressant-Like Effects of Cordycepin in a Mice Model of Chronic Unpredictable Mild Stress","year":2015}
C33: {"id":null,"title":"Cordycepin Buffers Anisomycin-Induced Fear Memory Deficit by Restoring Hippocampal BDNF","year":2023}
C34: {"id":null,"title":"Neuroprotective Effects of Cordycepin on MPTP-induced Parkinson's Disease Mice via Suppressing PI3K/AKT/mTOR and MAPK-mediated
Neuroinflammation","year":2024}
C35: {"id":null,"title":"Evaluation of Antidepressant and Sleep-Promoting Effects of Cordycepin in a Menopause-Like Stress Model","year":2025}
C36: {"id":null,"title":"Cordycepin Increases Nonrapid Eye Movement Sleep via Adenosine Receptors in Rats","year":2013}
C37: {"id":null,"title":"Chemical Perturbations Reveal That RUVBL2 Regulates the Circadian Phase in Mammals","year":2020}
C38: {"id":null,"title":"Cordycepin Attenuates Nicotine-Induced Behavioral Sensitization Through Inhibition of NF-κB Signaling in Rats","year":2026}
C39: {"id":null,"title":"Cordycepin Improved the Cognitive Function Through Regulating Adenosine a Receptors in MPTP Induced Parkinson's Disease Mice Model","year":2023}
C40: {"id":null,"title":"Neuroprotective Effects of Cordycepin Inhibit Aβ-Induced Apoptosis in Hippocampal Neurons","year":2018}
C41: {"id":null,"title":"The in Vivo and in Vitro Stimulatory Effects of Cordycepin on Mouse Leydig Cell Steroidogenesis","year":2011}
C42: {"id":null,"title":"Cordycepin Suppresses Steroidogenic Acute Regulatory Protein Expression by Reducing SP1 in Human Granulosa-Lutein Cells","year":2024}
C43: {"id":null,"title":"Effect of Long-Term Administration of Cordycepin From Cordyceps Militaris on Testicular Function in Middle-Aged Rats","year":2012}
C44: {"id":null,"title":"Cordycepin (3'-Deoxyadenosine) Suppresses Heat Shock Protein 90 Function and Targets Tumor Growth in an Adenosine Deaminase-Dependent
Manner","year":2022}
C45: {"id":null,"title":"Cordycepin and a Preparation From Cordyceps militaris Inhibit Malignant Transformation and Proliferation by Decreasing EGFR and IL-17RA Signaling
in a Murine Oral Cancer Model","year":2017}
C46: {"id":null,"title":"Cordycepin Attenuated Cyclophosphamide (CTX)-induced Immunosuppression in Mice via EGFR/Nrf2 Antioxidant Signaling Pathway","year":2025}
C47: {"id":null,"title":"Antileukemic Activity and Mechanism of Action of Cordycepin Against Terminal Deoxynucleotidyl Transferase-Positive (TdT+) Leukemic Cells","year":2000}
C48: {"id":null,"title":"Induction of Apoptosis by Cordycepin in ADA-inhibited TdT-positive Leukemia Cells","year":1996}
C49: {"id":null,"title":"Anti-Cancer Effect and Apoptosis Induction of Cordycepin Through DR3 Pathway in the Human Colonic Cancer Cell HT-29","year":2013}
C50: {"id":null,"title":"Adenosine Derivatives From Cordyceps Exert Antitumor Effects Against Ovarian Cancer Cells Through ENT1-mediated Transport, Induction of AMPK
Signaling, and Consequent Autophagic Cell Death","year":2022}
C51: {"id":null,"title":"Mechanism of Activation of AMPK by Cordycepin","year":2020}
C52: {"id":null,"title":"Cordycepin Negatively Modulates Lipopolysaccharide-Induced Cytokine Production by Up-Regulation of Heme Oxygenase-1","year":2017}
C53: {"id":null,"title":"Cordycepin Alleviates Lipopolysaccharide-Induced Acute Lung Injury via Nrf2/Ho-1 Pathway","year":2018}
C54: {"id":null,"title":"Potent Inhibitory Activities of the Adenosine Analogue Cordycepin on SARS-CoV-2 Replication","year":2022}
C55: {"id":null,"title":"Cordycepin Induced Eryptosis in Mouse Erythrocytes Through a Ca2+-Dependent Pathway Without Caspase-3 Activation","year":2007}
C56: {"id":null,"title":"Cordycepin (3'-Deoxyadenosine) Inhibits Human Platelet Aggregation in a Cyclic AMP- And Cyclic GMP-dependent Manner","year":2007}
C57: {"id":null,"title":"An Immunomodulatory Mushroom, Cordyceps militaris, and Its Constituents: A Review of In Vitro/In Vivo Studies and Clinical Trials","year":2026}
C58: {"id":null,"title":"Post-marketing surveillance of cordyceps products online: identifying falsified products and regulatory challenges","year":2026}
C59: {"id":null,"title":"Improving Effect of Cordycepin on Insulin Synthesis and Secretion in Normal and Oxidative-Damaged INS-1 cells","year":2022}
C60: {"id":null,"title":"The potential application of Cordyceps in metabolic-related disorders","year":2020}
C61: {"id":null,"title":"The polyadenylation inhibitor cordycepin reduces pain, inflammation and joint pathology in rodent models of osteoarthritis","year":2019}
C62: {"id":null,"title":"Effectiveness of Fermentation Broth of Cordyceps Sinensis for Primary Insomnia: A Randomized Clinical Trial With Digital Health Tool","year":2025}
C63: {"id":"PMID:42695401","title":"Metabolic effects of Cordyceps militaris ethanol extract and cordycepin in mice with type 2 diabetes and hyperlipidaemia: gut
microbial and bile acid-related changes","year":2026}
C64: {"id":"PMID:41913462","title":"Cordycepin alleviates ischaemic brain injury by suppressing microglia-induced neuroinflammation via regulating the Notch1 signalling
pathway","year":2026}
C65: {"id":"PMID:36760795","title":"Enhancement of Adenosine A2A Signaling Improves Dopamine D2 Receptor Antagonist-Induced Dyskinesia via Beta-Arrestin
Signaling","year":2023}
C66: {"id":"PMID:34808556","title":"Cordycepin Suppresses Glutamatergic and GABAergic Synaptic Transmission Through Activation of A1 Adenosine Receptor in Rat Hippocampal
CA1 Pyramidal Neurons","year":2022}
C67: {"id":"PMID:23575576","title":"Cordycepin Suppresses Excitatory Synaptic Transmission in Rat Hippocampal Slices Via a Presynaptic Mechanism","year":2013}
C68: {"id":"PMID:24525240","title":"Antagonism of the Adenosine A2A Receptor Attenuates Akathisia-Like Behavior Induced With MP-10 or Aripiprazole in a Novel Non-Human
Primate Model","year":2014}
C69: {"id":"PMID:7891072","title":"Neuroleptics Up-Regulate Adenosine A2a Receptors in Rat Striatum: Implications for the Mechanism and the Treatment of Tardive
Dyskinesia","year":1995}
C70: {"id":"PMID:18538910","title":"Differential Striatal Levels of TNF-alpha, NFkappaB P65 Subunit and Dopamine With Chronic Typical and Atypical Neuroleptic Treatment:
Role in Orofacial Dyskinesia","year":2008}
C71: {"id":"PMID:30790609","title":"Cordycepin Mitigates MPTP-induced Parkinson's Disease Through Inhibiting TLR/NF-kB Signaling Pathway","year":2019}
C72: {"id":"PMID:38479634","title":"Neuroprotective Effects of Cordycepin on MPTP-induced Parkinson's Disease Mice via Suppressing PI3K/AKT/mTOR and MAPK-mediated
Neuroinflammation","year":2024}
C73: {"id":"PMID:31486758","title":"Cordycepin Exerts Neuroprotective Effects via an Anti-Apoptotic Mechanism Based on the Mitochondrial Pathway in a Rotenone-Induced
Parkinsonism Rat Model","year":2019}
C74: {"id":"PMID:40639630","title":"Cordycepin Promotes Autophagic Degradation of Alpha-Synuclein via CacyBP/SIP Activation for Ameliorating Olfactory Dysfunction Against
Parkinson's Disease","year":2025}
C75: {"id":"PMID:20018843","title":"Cordycepin Inhibits Protein Synthesis and Cell Adhesion Through Effects on Signal Transduction","year":2010}
C76: {"id":"DOI:10.1038/s41467-023-39647-3","title":"Alternative polyadenylation transcriptome-wide association study identifies APA-linked susceptibility genes in brain
disorders","year":2023}
C77: {"id":"PMID:32127245","title":"Iron Homeostasis Alterations and Risk for Akathisia in Patients Treated With Antipsychotics: A Systematic Review and Meta-Analysis of
Cross-Sectional Studies","year":2020}
C78: {"id":"PMID:27028786","title":"Adenosine Hypothesis of Antipsychotic Drugs Revisited: Pharmacogenomics Variation in Nonacute Schizophrenia","year":2016}
C79: {"id":"PMID:17284127","title":"Disrupted Antioxidant Enzyme Activity and Elevated Lipid Peroxidation Products in Schizophrenic Patients With Tardive
Dyskinesia","year":2007}
C80: {"id":"PMID:36187335","title":"Tardive Dyskinesia Development, Superoxide Dismutase Levels, and Relevant Genetic Polymorphisms","year":2022}
C81: {"id":"PMID:2574019","title":"Tardive Akathisia: An Analysis of Clinical Features and Response to Open Therapeutic Trials","year":1989}
C82: {"id":"PMID:17064683","title":"Involvement of Adenosinergic Receptor System in an Animal Model of Tardive Dyskinesia and Associated Behavioural, Biochemical and
Neurochemical Changes","year":2006}
C83: {"id":"PMID:17377417","title":"Protective Effect of Adenosine Reuptake Inhibitors in Haloperidol-Induced Orofacial Dyskinesia and Associated Behavioural, Biochemical
and Neurochemical Changes","year":2007}
END OF COMPLETE REVIEW INPUT
