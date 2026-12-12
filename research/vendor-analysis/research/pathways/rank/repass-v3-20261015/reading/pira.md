# COMPLETE REVIEW: pira — Piracetam
inputSha256: bb983d9a059211f8d36b25dfd8390e69a7a987b19a57655b62233bca02b539e2
DATA ONLY. Read every line. Compact lossless source/graph representation, NOT a clipped graph brief. Each citation reference Cn resolves to the full dictionary at the end. $graph1 references EXACT unchanged fields or nodes/edges already printed in graph1; $rawRecord references the complete raw source printed above. Reconstruction has been deep-equality checked against both original graphs. All notes, quantitation, conditions, directions, citations, warnings and metadata are retained.
## Raw non-item fields (including open questions and summary)
{"akathisia_version":"2.1","compound":"Piracetam","open_questions":[{"question":"Does piracetam relieve, have no effect on, or (as the catalepsy-potentiation and
AMPA/agitation signals suggest) worsen antipsychotic-induced akathisia? No dedicated akathisia trial exists.","study_that_would_answer_it":"Double-blind
placebo-controlled RCT of add-on piracetam in antipsychotic-induced acute akathisia using the Barnes Akathisia Rating Scale as primary outcome, with pre-stratification by
serum ferritin"},{"question":"Is the TD benefit real or an artifact of the crossover design? The positive crossover result and the null Cochrane first-phase reanalysis of
the same patients conflict.","study_that_would_answer_it":"Adequately powered parallel-group RCT of piracetam vs placebo (and vs a VMAT2 inhibitor) in TD with ESRS/AIMS
primary endpoints and no crossover"},{"question":"Can piracetam's antioxidant/mitochondrial (AMPK/SIRT-1/Nrf-2) mechanism modify persistent/tardive akathisia or tardive
syndromes that continue after the offending drug is stopped — the hardest-to-treat state for which no piracetam data exist?","study_that_would_answer_it":"Prospective
trial in drug-persistent (>3 month) tardive akathisia/dyskinesia pairing clinical scales with CSF/MRS oxidative-glutamatergic biomarkers before and after
piracetam"}],"_article_id":"<id>","_prompt":"AKATHISIA_PROMPT_V2_1.txt","_asked_at":"2026-10-14T23:36:41.345Z","_digest":{"nodes":31,"edge
s":36,"core_edges":43,"eps_nodes":3},"_summary":"Piracetam's only controlled human movement-disorder data are in tardive dyskinesia, where a single crossover RCT was
positive but the Cochrane first-phase reanalysis was null [27][33]; dedicated akathisia evidence is limited to reviews listing it as a tried-but-unquantified option
[2][6][8].\nFor akathisia specifically — especially withdrawal-emergent and persistent forms — no piracetam trial, biomarker linkage, or state-specific outcome was
located, so the record is essentially empty beyond mechanism and extrapolation [2][32].\nA notable counter-direction signal is that piracetam increased striatal dopamine
metabolites and potentiated haloperidol-induced catalepsy in rats, cautioning that its net extrapyramidal effect is not established as beneficial [48].\n\nWould it be
useful to examine the levetiracetam (SV2A) tardive-dyskinesia and myoclonus evidence as a mechanistic bridge, given its shared racetam backbone but distinct binding target?"}
## Raw state metadata
{"acute":{"evidence_status":"insufficient"},"tardive":{"evidence_status":"conflicting"},"withdrawal":{"evidence_status":"not_studied"},"chronic_persistent":{"evidence_sta
tus":"not_studied"}}
## ITEM acute/0 sourceSha256=caf08f9627e385ed54342b029a321784d5100fe39dc7afc75290aa3129e64227
COMPLETE ITEM:
{"finding":"Piracetam is listed among second-/third-line agents investigated for acute neuroleptic-induced akathisia, but no primary trial, dose, scale, or outcome for
piracetam in akathisia was retrieved; propranolol/beta-blockers, benzodiazepines, 5-HT2A antagonists and vitamin B6 are the agents with actual akathisia trial
data.","context":{"population":"antipsychotic-treated adults","scale":"not reported for
piracetam","latency":"","reversibility":"","phenomenology":"both"},"grade":"E1","citations":[{"$citation":"C94"},{"$citation":"C95"},{"$citation":"C96"}]}
## ITEM acute/1 sourceSha256=01b49700561fc8f55bcf31e665db91b87f146c1ea44c9af956c8322c833fbf68
COMPLETE ITEM:
{"finding":"Piracetam misusers anecdotally report psychomotor agitation, dysphoria and restlessness; piracetam-at-therapeutic-dose adverse effects listed include anxiety,
insomnia and agitation — restlessness phenomena that overlap with, but are not formally characterised as, akathisia.","context":{"population":"healthy users / supplement
consumers","scale":"anecdotal/pharmacovigilance","latency":"","reversibility":"","phenomenology":"subjective-only"},"grade":"E2","citations":[{"$citation":"C34"},{"$citat
ion":"C97"}]}
## ITEM tardive/0 sourceSha256=bb4edf59205acaa48e29dea103cda678ec4b3c031352e069343141724763032a
COMPLETE ITEM:
{"finding":"Crossover RCT (n=40, 4800 mg/day, add-on to ongoing antipsychotic) reported improvement in ESRS tardive dyskinesia and tardive parkinsonism subscales and
CGI.","context":{"population":"schizophrenia/schizoaffective with DSM-IV-TR TD","scale":"ESRS","latency":"4-week treatment
phase","reversibility":"","phenomenology":"objective"},"grade":"E1","citations":[{"$citation":"C98"}]}
## ITEM tardive/1 sourceSha256=0d70ed2b924e528e6161e1dda039daa2e5aac7f4f33adabe8fc099f62012f8fa
COMPLETE ITEM:
{"finding":"Cochrane review, using only the first-phase data of that same trial (35 people), found no difference from placebo on TD symptoms, parkinsonism, or global
state.","context":{"population":"antipsychotic-induced TD inpatients","scale":"ESRS/CGI","latency":"short
term","reversibility":"","phenomenology":"objective"},"grade":"E1","citations":[{"$citation":"C99"}]}
## ITEM tardive/2 sourceSha256=3928758157a442bf09036eef43731da69811274d266dcba9284b481632d57e57
COMPLETE ITEM:
{"finding":"Reviews note evidence on treatment of tardive akathisia specifically is unsatisfactory; no piracetam-specific tardive akathisia data
located.","context":{"population":"","scale":"","latency":"late onset","reversibility":"worse on dose
reduction","phenomenology":"both"},"grade":"E1","citations":[{"$citation":"C94"}]}
## ITEM mech/0 sourceSha256=419b94a7e805ce80cd0911e7e7103b1f89133df4ff2aa1f44d70f4fbc439d63f
COMPLETE ITEM:
{"chain":"Piracetam acts as a positive allosteric modulator/agonist at AMPA (GluA2/GluA3) receptors, increasing AMPA-gated Ca2+ influx and excitatory glutamatergic
signalling — direction ambiguous for movement disorders, since elevated striatal glutamatergic neurotransmission is itself implicated in TD
pathophysiology.","node_ids":["pcm","ampar","ca_in","racetam"],"states":["tardive"],"grade":"E4","citations":[{"$citation":"C34"},{"$citation":"C100"},{"$citation":"C101"}]}
## ITEM mech/1 sourceSha256=bca053ed8c6a85a3865797c95d9d91435e5db6cf13a21b3a139bee8000a87489
COMPLETE ITEM:
{"chain":"Piracetam raised striatal dopamine metabolites (HVA, DOPAC) and potentiated haloperidol-induced catalepsy in rats, a classic model of neuroleptic
parkinsonism/EPS — i.e. a dopaminergic mechanism pointing toward worsening rather than relief of D2-blockade motor
effects.","node_ids":["pcm"],"states":["acute"],"grade":"E3","citations":[{"$citation":"C102"}]}
## ITEM mech/2 sourceSha256=99deef9923f8d4ba36c4ff357f2377bd2a5cf4572eb385efa8edfd5e3fd76b3f
COMPLETE ITEM:
{"chain":"Piracetam reduces oxidative stress and preserves mitochondrial membrane potential/ATP (SOD up, lipid peroxidation down; AMPK/SIRT-1/Nrf-2 activation;
caspase-independent antiapoptotic effects) — relevant because oxidative stress and mitochondrial dysfunction are leading mechanisms of persistent TD and tardive
phenomena.","node_ids":["pcm","mito","memflu"],"states":["tardive"],"grade":"E3","citations":[{"$citation":"C29"},{"$citation":"C103"},{"$citation":"C101"}]}
## ITEM mech/3 sourceSha256=7473d9a4b915451659468e463c108c146c09e8084a4a85e96d616dfc6686f819
COMPLETE ITEM:
{"chain":"Piracetam binds membrane phospholipid headgroups and increases neuronal membrane fluidity (restored only in aged, not young, brain), the biophysical effect
proposed to underlie its receptor-coupling and plasticity actions.","node_ids":["pcm","plipid","memflu"],"states":[],"grade":"E3","citations":[{"$citation":"C104"}]}
## ITEM mech/4 sourceSha256=b49a6a94d9c041b411565bb844bb7bd67f2125a5fa659df65245bc397d2ba867
COMPLETE ITEM:
{"chain":"Under ischemic (OGD) stress piracetam decreased glutamate/aspartate (excitatory amino acid) release and downregulated P53/Bax — a mechanism that could, in
principle, counter the excitotoxic/glutamatergic component implicated in TD, in contrast to its AMPA-potentiating action in healthy
tissue.","node_ids":["pcm","ampar"],"states":["tardive"],"grade":"E4","citations":[{"$citation":"C105"}]}
## ITEM mech/5 sourceSha256=fcaaaf0a1434c63385b3daad665a4f20582067e0e698d3dcd73844f907bf19bb
COMPLETE ITEM:
{"chain":"Piracetam enhances high-affinity choline uptake and upregulates muscarinic receptor density, modulating septo-hippocampal/striatal cholinergic tone; cholinergic
(CHRM) × glutamatergic (GRIN2A) interactions in striatal interneurons are genetically and optogenetically linked to TD, making this a plausible but unproven route to
movement-disorder effects.","node_ids":["pcm","hacu","machr","chol"],"states":["tardive"],"grade":"E6","citations":[{"$citation":"C106"}],"inferred":true}
## ITEM bio/0 sourceSha256=b14210021f902c5d2e3c947ec2e0c25037213d93cd4d68ea9de58b985d8ceb8f
COMPLETE ITEM:
{"marker":"Serum iron / ferritin","measure":"Low serum iron and ferritin (meta-analytic SMD for iron ≈ -0.49 to -0.55; ferritin association weaker/inconsistent) in
akathisia vs non-akathisia patients; proposed via iron–D2 receptor interaction","rationale":"Candidate risk/state biomarker for akathisia generally; would be the natural
stratifier for any piracetam-in-akathisia study, though no piracetam data link to
it","grade":"E1","citations":[{"$citation":"C107"},{"$citation":"C108"},{"$citation":"C109"},{"$citation":"C110"}]}
## ITEM bio/1 sourceSha256=1f3f5d1a268338cf8eeb18c95c5a80da0cee624b23be5ccf918a344421b5b8f9
COMPLETE ITEM:
{"marker":"CSF glutamatergic + oxidative-stress markers","measure":"Elevated CSF N-acetylaspartate, N-acetylaspartylglutamate and aspartate; higher protein carbonyls and
lower superoxide dismutase activity, correlating with AIMS in TD","rationale":"Links TD severity to the exact glutamatergic and oxidative pathways piracetam modulates, so
is the mechanistically matched biomarker for a piracetam TD mechanism study","grade":"E2","citations":[{"$citation":"C101"}]}
## ITEM bio/2 sourceSha256=973bbd26cc10b5baa52efc2e110a952dcffb9bde41e7db6efaaa65219d26add4
COMPLETE ITEM:
{"marker":"Caudate total NAA (MR spectroscopy)","measure":"Reduced caudate tNAA in schizophrenia patients with TD, interpreted as impaired neuronal/mitochondrial
bioenergetic integrity","rationale":"Non-invasive index of striatal neuronal/mitochondrial health that could test piracetam's proposed bioenergetic/antioxidant mechanism
in tardive syndromes","grade":"E2","citations":[{"$citation":"C111"}]}
## ITEM bio/3 sourceSha256=87b088fe75b76ddd72c90d791e37e82d14f44fc7780459a49a862e9f110b5150
COMPLETE ITEM:
{"marker":"Genetic variants (dopaminergic/serotonergic/metabolic; CHRM2, GRIN2A)","measure":"Pooled OR ≈ 1.73 for akathisia with risk variants; CHRM2–GRIN2A two-locus
models predict TD susceptibility","rationale":"Pharmacogenetic stratifiers of susceptibility to akathisia and TD that could identify responders to a
cholinergic/glutamatergic-acting agent like piracetam","grade":"E2","citations":[{"$citation":"C110"},{"$citation":"C106"}]}
## ITEM human/0 sourceSha256=f5c9e6aaf2536b20d9d52677262d887f8ca557fddf7824dd0b0e16d7816c1abf
COMPLETE ITEM:
{"type":"RCT","finding":"Double-blind placebo-controlled crossover trial (n=40) of oral piracetam 4800 mg/day added to antipsychotic reported significant improvement in
ESRS tardive dyskinesia, tardive parkinsonism, and CGI subscales","citations":[{"$citation":"C98"}]}
## ITEM human/1 sourceSha256=9021e9c97d5198f68fb63196346daa62a96986678df629392444067451aaad92
COMPLETE ITEM:
{"type":"cohort","finding":"Cochrane systematic review concluded that, using first-phase data from the single eligible piracetam trial (35 people), there was no
difference from placebo in TD symptoms, parkinsonism, or global state — contradicting the crossover analysis","citations":[{"$citation":"C99"}]}
## ITEM human/2 sourceSha256=11f653c445edb3c29fdf17b01960485861536973226fcefb86086e7d3ccecaf2
COMPLETE ITEM:
{"type":"case_series","finding":"Narrative reviews report piracetam has been 'investigated/tried' for acute and refractory neuroleptic-induced akathisia, with no
quantified or state-specific outcome data presented","citations":[{"$citation":"C94"},{"$citation":"C95"},{"$citation":"C112"}]}
## ITEM human/3 sourceSha256=3bdbde9c5b03d7ac5a16d8fa7ede8d538a2e27082c5e7b5cb6132e0a90859ac6
COMPLETE ITEM:
{"type":"pharmacovigilance","finding":"Among piracetam/nootropic users, psychomotor agitation, dysphoria, anxiety, insomnia and restlessness are reported adverse effects;
post-stroke aphasia trials recorded restlessness/agitation but judged it not clearly drug-related","citations":[{"$citation":"C34"},{"$citation":"C31"}]}
## ITEM inv/0 sourceSha256=19f8a7898db70d3b1a0dcfc57d6e13879567b4c700314f1821fc98634bbbb352
COMPLETE ITEM:
{"condition":"Tardive dyskinesia (antipsychotic-induced)","what_is_documented":"Add-on oral piracetam 4800 mg/day reduced the ESRS tardive dyskinesia subscale (3.0-point
improvement vs placebo deterioration -0.2, p=.003) in a crossover RCT; open trials/case reports and reviews report benefit, but the Cochrane review, extracting only the
first (parallel) phase, found no difference (MD -0.70, 95% CI -4.30 to
2.90).","states":["tardive"],"grade":"E1","citations":[{"$citation":"C98"},{"$citation":"C99"},{"$citation":"C113"},{"$citation":"C100"}],"inferred":false}
## ITEM inv/1 sourceSha256=c0a51ed7669beade1fc24a463d4d75a97d941b3bc1493c02cfc8dbb3df68be52
COMPLETE ITEM:
{"condition":"Tardive parkinsonism","what_is_documented":"In the same crossover RCT the ESRS tardive parkinsonism subscale fell 8.7 points with piracetam vs 0.6 with
placebo (p=.001); the Cochrane first-phase analysis of the same trial found no significant effect on parkinsonism (MD 2.50, 95% CI -4.73 to
9.73).","states":["tardive"],"grade":"E1","citations":[{"$citation":"C98"},{"$citation":"C99"}],"inferred":false}
## ITEM inv/2 sourceSha256=fff410b0eb9dea0552265a0860c244fefe170199f2c598f6e7cbe4c1fda35612
COMPLETE ITEM:
{"condition":"Antipsychotic/neuroleptic-induced akathisia","what_is_documented":"Piracetam is named among agents that have been 'investigated' or 'tried' for acute and
treatment-refractory akathisia in narrative reviews; no dedicated piracetam akathisia trial, scale data, or state-specific (acute/tardive/withdrawal/persistent) outcome
was retrieved. Current akathisia network meta-analyses do not include piracetam as an analysed
arm.","states":["acute","tardive"],"grade":"E1","citations":[{"$citation":"C94"},{"$citation":"C95"},{"$citation":"C112"}],"inferred":false}
## ITEM inv/3 sourceSha256=eb0cd9b87639ad32ab6eeef354fb456f9a4d541cb3f0b8938a205f850b956694
COMPLETE ITEM:
{"condition":"Drug-induced parkinsonism / neuroleptic catalepsy (animal model)","what_is_documented":"Counter-direction signal: piracetam (1000 mg/kg i.p.) increased
haloperidol-induced catalepsy in rats and raised striatal dopamine metabolites (HVA, DOPAC) without changing dopamine content, suggesting a potential to potentiate — not
relieve — D2-blockade motor effects.","states":["acute"],"grade":"E3","citations":[{"$citation":"C102"}],"inferred":false}
## ITEM inv/4 sourceSha256=ce0566eb4f936223627e2df9d2b1cd336ed8148d8d2fe8edb61a54a2db7d6eae
COMPLETE ITEM:
{"condition":"Cortical myoclonus (distinct from drug-induced EPS)","what_is_documented":"Piracetam is an established add-on for cortical/myoclonus epilepsy; listed here
only to delimit scope — it is not an antipsychotic-induced extrapyramidal syndrome.","states":[],"grade":"E1","citations":[{"$citation":"C100"}],"inferred":false}
## GRAPH1 schema_version
"1.2"
## GRAPH1 compound
{"name":"Piracetam","primary_id":"PubChem:4843","xrefs":{"ChEBI":"CHEBI:7936","DrugBank":"DB09210","CAS":"7491-74-9"},"identity_status":"verified","class":"Racetam /
pyrrolidinone nootropic (cyclic GABA derivative)","modality":"small
molecule","aliases":["2-(2-oxopyrrolidin-1-yl)acetamide","Nootropil","UCB-6215","2-oxo-1-pyrrolidineacetamide"]}
## GRAPH1 summary
"Piracetam is a weak, pleiotropic pyrrolidinone whose best-defined action is low-occupation positive allosteric modulation of AMPA receptors and a physicochemical
interaction with phospholipid headgroups that raises membrane fluidity, an effect seen chiefly in aged/diseased membranes. Downstream this restores mitochondrial
function, cholinergic and glutamatergic receptor densities, and neuronal plasticity, while improving erythrocyte deformability and inhibiting platelet fibrinogen binding.
No single high-affinity target explains its clinical effects; the strongest clinical evidence is for cortical myoclonus, with mixed/hemorheologic and cognitive data
elsewhere."
## GRAPH1 nodes
{"id":"pcm","label":"Piracetam","layer":0,"kind":"compound","primary_id":"PubChem:4843","xrefs":{"ChEBI":"CHEBI:7936"},"identity_status":"verified","tier":"primary","mech
anism_confidence":"high","notes":"Parent is the pharmacologically active species; largely excreted unchanged renally with an additional partly-uncharacterized extrarenal
route."}
{"id":"oral","label":"Oral (tablet/syrup)","layer":0,"kind":"formulation","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confiden
ce":"high","notes":"Oral bioavailability ~100%; Tmax ~2.3 h, t1/2 ~4-5 h, not protein bound."}
{"id":"iv","label":"Intravenous infusion","layer":0,"kind":"formulation","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confide
nce":"high","notes":"Used for high-dose myoclonus/acute stroke (up to 12 g IV); AUC superimposable with oral."}
{"id":"racetam","label":"Racetam / AMPA-positive-modulator
class","layer":0,"kind":"mechanism_class","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Prototyp
ical racetam; catalog identification confirmed."}
{"id":"m1","label":"2-(2-oxopyrrolidin-1-yl)acetic acid
(M1)","layer":1,"kind":"metabolite","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Only Phase I
metabolite detected in human liver microsomes (amide hydrolysis); minor pathway, no known activity."}
{"id":"ampar","label":"AMPA receptor (GluA2/GluA3)","layer":2,"kind":"target_protein","primary_id":"UniProt:P42262","xrefs":{"GtoPdb_family":"AMPA
receptors","GluA3":"UniProt:P42263"},"identity_status":"verified","tier":"primary","mechanism_confidence":"medium","notes":"Low-occupation, multi-site binding at the LBD
dimer interface; little subunit specificity; no high-affinity Ki/EC50 reported."}
{"id":"plipid","label":"Membrane phospholipid headgroups
(bilayer)","layer":2,"kind":"target_protein","primary_id":null,"xrefs":{"ChEBI":"CHEBI:16247"},"identity_status":"verified","tier":"primary","mechanism_confidence":"mediu
m","notes":"Non-protein lipid 'target' (no lipid kind in schema); binds polar phosphate headgroups forming mobile drug-phospholipid complexes. Effect preferential in
aged/diseased/rigid membranes."}
{"id":"cav22","label":"CaV2.2 (N-type Ca2+
channel)","layer":2,"kind":"target_protein","primary_id":"UniProt:Q00975","xrefs":{"HGNC":"CACNA1B"},"identity_status":"verified","tier":"secondary","mechanism_confidence
":"medium","notes":"Direct, G-protein-independent inhibition (IC50 3.4 uM); in-vivo relevance uncertain vs. mM plasma levels."}
{"id":"sv2a","label":"SV2A (synaptic vesicle glycoprotein
2A)","layer":2,"kind":"target_protein","primary_id":"UniProt:Q7L0J3","xrefs":{"HGNC":"SV2A"},"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","no
tes":"Very weak binding (pKi ~300 uMol/L), near therapeutic plasma levels; functional relevance unresolved (primary target of levetiracetam/brivaracetam, not piracetam)."}
{"id":"kchan","label":"Slow-inactivating K+ channels (IK(Ca),
IKD)","layer":2,"kind":"target_protein","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Selective
suppression at 100 uM in molluscan neurons; fast IA current spared."}
{"id":"gp2b3a","label":"Platelet GPIIb/IIIa - fibrinogen
binding","layer":2,"kind":"target_protein","primary_id":"UniProt:P08514","xrefs":{"HGNC":"ITGB3","ITGA2B":"UniProt:P08514"},"identity_status":"verified","tier":"secondary
","mechanism_confidence":"medium","notes":"Prevents fibrinogen binding to activated platelets (final common aggregation pathway); in-vitro IC50 25-60 mM >> plasma."}
{"id":"ca_in","label":"AMPA-gated Ca2+
influx","layer":4,"kind":"ion","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"medium","notes":"Increased efficacy
(not potency) of AMPA-stimulated 45Ca2+ influx; nifedipine-insensitive."}
{"id":"memflu","label":"Increased membrane
fluidity","layer":4,"kind":"second_messenger","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"medium","notes":"Biophy
sical membrane state (proximal effector), not a classical second messenger; decreased DPH anisotropy at 0.1-1 mmol/L, aged/AD tissue only."}
{"id":"ca_n","label":"Reduced N-type Ca2+
current","layer":4,"kind":"ion","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes":"Decreased presynaptic
Ca2+ current; reduces EPSP frequency in hippocampal slices."}
{"id":"ampk","label":"AMPK","layer":5,"kind":"kinase","primary_id":"UniProt:Q13131","xrefs":{"HGNC":"PRKAA1"},"identity_status":"tentative","tier":"secondary","mechanism_
confidence":"low","notes":"Proposed AMPK/SIRT-1/Nrf-2 axis activation in vascular dementia models (SIRT-1 collapsed into overflow)."}
{"id":"hacu","label":"High-affinity choline uptake /
ChT","layer":5,"kind":"enzyme","primary_id":"UniProt:Q9GZV3","xrefs":{"HGNC":"SLC5A7"},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","no
tes":"Facilitation of hippocampal HACU raises ACh synthesis/turnover; represented as enzyme (no transporter kind)."}
{"id":"nrf2","label":"Nrf-2 (NFE2L2)","layer":6,"kind":"transcription_factor","primary_id":"UniProt:Q16236","xrefs":{"HGNC":"NFE2L2"},"identity_status":"tentative","tier"
:"secondary","mechanism_confidence":"low","notes":"Antioxidant transcriptional response downstream of proposed AMPK/SIRT-1 axis."}
{"id":"machr","label":"Muscarinic AChR density
up-regulation","layer":6,"kind":"gene","primary_id":null,"xrefs":{"HGNC":"CHRM1"},"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":
"Indirect 30-40% increase in mAChR Bmax in aged frontal cortex; no direct receptor binding (possibly via phospholipid synthesis)."}
{"id":"neuropl","label":"Synaptic plasticity / LTP-supporting
neuroplasticity","layer":7,"kind":"cellular_process","primary_id":"GO:0048167","xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"medium",
"notes":"Enhanced neurite/plasticity linked to improved mitochondrial dynamics."}
{"id":"mito","label":"Improved mitochondrial function (ATP,
MMP)","layer":7,"kind":"cellular_process","primary_id":"GO:0006119","xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"medium","notes":"En
hanced ATP synthesis, mitochondrial membrane potential and fusion; mPTP opening inhibited (mPTP node in overflow)."}
{"id":"antiox","label":"Antioxidant / anti-inflammatory / anti-apoptotic
response","layer":7,"kind":"cellular_process","primary_id":"GO:0006979","xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes"
:"Attenuation of LPS-induced oxidative stress, cytokines, caspase-independent apoptosis (AIF/EndoG/PARP-1)."}
{"id":"plt_agg","label":"Reduced platelet aggregation /
activation","layer":7,"kind":"cellular_process","primary_id":"GO:0070527","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","no
tes":"Broad agonist-independent inhibition via fibrinogen-binding block; also decreased TxB2 and beta-thromboglobulin; normalizes only hyperaggregable states."}
{"id":"rbc_def","label":"Improved erythrocyte deformability /
elasticity","layer":7,"kind":"cellular_process","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Re
stores deformability of rigid/sickle RBC; interferes with HbS polymerization and RBC-endothelial adherence."}
{"id":"hipp","label":"Hippocampal / cortical
neurons","layer":8,"kind":"cell_tissue","primary_id":"UBERON:0002421","xrefs":{"CL":"CL:0000540"},"identity_status":"verified","tier":"primary","mechanism_confidence":"me
dium","notes":"Principal circuit for memory/plasticity effects; NMDA-receptor density also restored in aged hippocampus (overflow)."}
{"id":"chol","label":"Cholinergic circuitry
(septo-hippocampal)","layer":8,"kind":"circuit","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"En
hanced ACh turnover and muscarinic signaling, synergistic with choline precursor."}
{"id":"rbc","label":"Erythrocyte","layer":8,"kind":"cell_tissue","primary_id":"CL:0000232","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confide
nce":"medium","notes":"Target cell for hemorheologic effect."}
{"id":"plt","label":"Platelet","layer":8,"kind":"cell_tissue","primary_id":"CL:0000233","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence
":"medium","notes":"In-vivo antithrombotic effect at plasma levels ~10x lower than in-vitro platelet-inhibitory levels."}
{"id":"cog","label":"Improved cognition / memory
consolidation","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"low","notes":"Preferentia
l effect in aged/impaired brain; convergent output of glutamatergic, cholinergic, mitochondrial and antioxidant branches."}
{"id":"myoc_red","label":"Reduced cortical
myoclonus","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"low","notes":"Robust clinical
phenotype but the underlying antimyoclonic molecular mechanism is not established."}
{"id":"viscosity","label":"Reduced whole-blood viscosity / improved
microcirculation","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Dri
ven mainly by RBC deformability rather than plasma viscosity or fibrinogen level."}
{"id":"antithromb","label":"Antithrombotic
state","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Reduced
platelet-rich thrombus formation in vivo; no effect on PT/aPTT."}
{"id":"tx_myo","label":"Treatment of cortical
myoclonus","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0002389","xrefs":{"ICD10":"G25.3"},"identity_status":"verified","tier":"primary","mechanism_confidence"
:"high","notes":"Licensed indication (UK/EU); first-line; doses 4.8-24 g/day (up to 45 g). Strongest RCT evidence."}
{"id":"tx_cog","label":"Cognitive impairment / dementia (mixed
evidence)","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0001627","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"low","not
es":"Global-impression benefit in meta-analyses but no consistent gain on specific cognitive measures; not FDA approved."}
{"id":"tx_vert","label":"Vertigo (central/peripheral)","layer":10,"kind":"clinical_effect","primary_id":"HP:0002321","xrefs":null,"identity_status":"verified","tier":"sec
ondary","mechanism_confidence":"low","notes":"RCTs show efficacy comparable to dimenhydrinate with fewer side effects; mechanism uncertain (hemorheologic/neuronal)."}
{"id":"tx_sick","label":"Sickle-cell painful crises
(investigational)","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0011382","xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"
low","notes":"Cochrane: conflicting small trials (one positive at 160 mg/kg/day, one negative)."}
{"id":"tx_aph","label":"Post-stroke aphasia
(adjunct)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Meta-
analysis of 7 RCTs: improved written language short-term; long-term benefit uncertain; PASS-II unpublished (publication-bias concern)."}
{"id":"ae_np","label":"Neuropsychiatric AE (anxiety, insomnia,
agitation)","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Als
o drowsiness, irritability, depression; generally mild."}
{"id":"ae_gi","label":"Gastrointestinal AE (nausea, diarrhea,
discomfort)","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"~1
/3 of high-dose myoclonus patients; osmotic, mitigated by gradual dose escalation."}
{"id":"ae_wd","label":"Withdrawal exacerbation of myoclonus /
seizures","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"Abrup
t withdrawal can severely worsen myoclonus and provoke seizures."}
## GRAPH1 edges
{"id":"e1","source":"oral","target":"pcm","type":"delivers","sign":0,"quant":{"metric":"oral bioavailability","value":"~100","unit":"%","assay":"IV vs oral AUC
comparison","species":"human"},"selectivity":null,"condition":{"applies_when":"oral
dosing","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"healthy volunteers
PK","citations":[{"$citation":"C1"},{"$citation":"C2"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_em
ergent":false,"notes":"Tmax ~2.3 h, Cmax ~14.5 ug/mL after 800 mg; t1/2 ~4-5 h; not protein bound."}
{"id":"e2","source":"iv","target":"pcm","type":"delivers","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"high-dose myoclonus or acute
stroke","route":"IV","dose_threshold":"up to 12
g"},"via":null,"evidence":{"grade":"E2","species":"human","system":"PK","citations":[{"$citation":"C1"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":f
alse,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"IV and oral AUC essentially superimposable."}
{"id":"e3","source":"pcm","target":"racetam","type":"exemplar_of","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":
null},"via":null,"evidence":{"grade":"E4","species":"n/a","system":"review/pharmacology","citations":[{"$citation":"C3"}],"inferred":false},"tier":"secondary","salience":
0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Prototypical racetam / AMPA positive modulator; catalog identification confirmed."}
{"id":"e4","source":"pcm","target":"m1","type":"metabolized_to","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"minor
pathway","route":null,"dose_threshold":null},"via":"amide hydrolysis (human liver microsomes;
CYP-characterized)","evidence":{"grade":"E4","species":"human","system":"human liver microsomes in
vitro","citations":[{"$citation":"C4"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Drug is largely excreted unchanged; no clinically active metabolite known."}
{"id":"e5","source":"pcm","target":"ampar","type":"pam","sign":1,"quant":{"metric":"binding occupancy","value":"low, multi-site (6
positions)","unit":"qualitative","assay":"X-ray crystallography GluA2/GluA3 LBD; 45Ca
influx","species":"rat/recombinant"},"selectivity":{"fold":null,"vs":"kainate/NMDA","note":"increases AMPA efficacy not potency; does not displace
[3H]aniracetam"},"condition":{"applies_when":"micromolar+","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat/recombinant","system":"c
erebellar granule cells; cortical membranes;
crystallography","citations":[{"$citation":"C5"},{"$citation":"C6"}],"inferred":false},"tier":"primary","salience":0.9,"collapsed":false,"hidden_members":[],"feedback":fa
lse,"blend_emergent":false,"notes":"Best-defined molecular action; still weak vs newer AMPAkines; no reported Ki/EC50."}
{"id":"e6","source":"pcm","target":"plipid","type":"binds","sign":1,"quant":{"metric":"effective concentration","value":"0.1-1.0","unit":"mmol/L","assay":"31P NMR
liposomes; DPH anisotropy brain membranes","species":"model lipid / mouse/rat/human"},"selectivity":{"fold":null,"vs":"young vs aged membranes","note":"effect largely
restricted to aged/AD/rigid membranes"},"condition":{"applies_when":"aged or diseased
membranes","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"model/human","system":"liposomes; ex vivo brain
membranes","citations":[{"$citation":"C7"},{"$citation":"C8"}],"inferred":false},"tier":"primary","salience":0.85,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":"Unifying physicochemical mechanism proposed to underlie both CNS and hemorheologic effects."}
{"id":"e7","source":"pcm","target":"cav22","type":"channel_block","sign":-1,"quant":{"metric":"IC50","value":"3.4","unit":"umol/L","assay":"native CaV2.2, superior
cervical ganglion neurons","species":"rat"},"selectivity":{"fold":null,"vs":"L-type Ca2+ channels","note":"no effect on L-type currents;
G-protein-independent"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"SCG neurons /
hippocampal slices","citations":[{"$citation":"C9"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_eme
rgent":false,"notes":"IC50 well below mM plasma levels; in-vivo significance uncertain."}
{"id":"e8","source":"pcm","target":"sv2a","type":"binds","sign":0,"quant":{"metric":"pKi","value":"~300","unit":"umol/L","assay":"SV2A binding","species":"in
vitro"},"selectivity":{"fold":null,"vs":"levetiracetam/brivaracetam","note":"orders of magnitude weaker than 2nd-generation racetams"},"condition":{"applies_when":"near
therapeutic plasma levels","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"in vitro","system":"binding/mitochondrial
studies","citations":[{"$citation":"C10"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Contribution at therapeutic levels cannot be excluded but is unresolved."}
{"id":"e9","source":"pcm","target":"kchan","type":"nam","sign":-1,"quant":{"metric":"effective concentration","value":"100","unit":"uM","assay":"voltage clamp, molluscan
neurons","species":"mollusc"},"selectivity":{"fold":null,"vs":"fast-inactivating IA","note":"IA current
spared"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"invertebrate","system":"molluscan
neurons","citations":[{"$citation":"C11"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Suppression of IK(Ca) and delayed rectifier."}
{"id":"e10","source":"pcm","target":"gp2b3a","type":"inhibits_enzyme","sign":-1,"quant":{"metric":"IC50 (platelet aggregation)","value":"25-60","unit":"mM","assay":"human
platelet aggregation, multiple agonists","species":"human"},"selectivity":{"fold":null,"vs":"normal vs hyperaggregable platelets","note":"normalizes only hyperaggregable
states"},"condition":{"applies_when":"in vitro high concentration; in vivo at ~10x lower
plasma","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human/animal","system":"platelet aggregometry; hamster/rat
thrombosis","citations":[{"$citation":"C12"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Prevents fibrinogen binding to activated GPIIb/IIIa; no effect on PT/aPTT."}
{"id":"e11","source":"ampar","target":"ca_in","type":"channel_open","sign":1,"quant":{"metric":"45Ca influx","value":"increased
efficacy","unit":"qualitative","assay":"cerebellar granule
cells","species":"rat"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","syste
m":"neuronal culture","citations":[{"$citation":"C6"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_eme
rgent":false,"notes":"Reduced desensitization/deactivation increases Ca2+ entry."}
{"id":"e12","source":"ca_in","target":"neuropl","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":null,"evidence":{"grade":"E4","species":"in vitro/rodent","system":"neuronal
plasticity","citations":[{"$citation":"C10"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":true,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Collapsed AMPA->Ca->CaMK/plasticity cascade."}
{"id":"e13","source":"neuropl","target":"hipp","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_th
reshold":null},"via":null,"evidence":{"grade":"E4","species":"rodent/in vitro","system":"hippocampal
neurons","citations":[{"$citation":"C10"}],"inferred":false},"tier":"primary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":null}
{"id":"e14","source":"hipp","target":"cog","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"aged/impaired
brain","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"aged rat
behavior/neurochemistry","citations":[{"$citation":"C13"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":null}
{"id":"e15","source":"cog","target":"tx_cog","type":"treats","sign":1,"quant":{"metric":"SMD memory","value":"0.75 (95% CI -0.19 to 1.69,
ns)","unit":"SMD","assay":"meta-analysis","species":"human"},"selectivity":null,"condition":{"applies_when":"dementia/cognitive
impairment","route":null,"dose_threshold":"2.4-4.8 g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCT
meta-analyses","citations":[{"$citation":"C14"},{"$citation":"C15"},{"$citation":"C16"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_mem
bers":[],"feedback":false,"blend_emergent":false,"notes":"Global-impression benefit but no consistent specific cognitive gain; not FDA approved."}
{"id":"e16","source":"plipid","target":"memflu","type":"increases_level","sign":1,"quant":{"metric":"DPH anisotropy","value":"decreased (aged/AD
only)","unit":"qualitative","assay":"fluorescence anisotropy","species":"mouse/rat/human"},"selectivity":{"fold":null,"vs":"young membranes","note":"no effect in
young/healthy membranes"},"condition":{"applies_when":"aged or Alzheimer membranes","route":null,"dose_threshold":"0.1-1
mmol/L"},"via":null,"evidence":{"grade":"E4","species":"human/rodent","system":"ex vivo brain
membranes","citations":[{"$citation":"C8"},{"$citation":"C17"}],"inferred":false},"tier":"primary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":null}
{"id":"e17","source":"memflu","target":"mito","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"aged/AD
mitochondria","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rodent/in vitro","system":"brain
mitochondria","citations":[{"$citation":"C18"},{"$citation":"C10"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":true,"hidden_members":["mptp"],"feedback
":false,"blend_emergent":false,"notes":"Includes mPTP-opening inhibition (mPTP node in overflow)."}
{"id":"e18","source":"mito","target":"neuropl","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_th
reshold":null},"via":null,"evidence":{"grade":"E4","species":"in vitro/rodent","system":"neuronal
plasticity","citations":[{"$citation":"C10"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Mitochondrial dynamics support plasticity."}
{"id":"e19","source":"memflu","target":"machr","type":"expression_up","sign":1,"quant":{"metric":"mAChR Bmax","value":"+30-40 (aged)","unit":"%","assay":"[3H]-antagonist
binding","species":"aged mouse/rat"},"selectivity":{"fold":null,"vs":"young animals","note":"little/no effect in young"},"condition":{"applies_when":"aged brain; chronic
dosing","route":"PO","dose_threshold":"500 mg/kg/day"},"via":null,"evidence":{"grade":"E3","species":"rodent","system":"aged frontal
cortex","citations":[{"$citation":"C19"},{"$citation":"C20"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":"Indirect up-regulation; no direct muscarinic binding."}
{"id":"e20","source":"machr","target":"chol","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"aged brain cholinergic
function","citations":[{"$citation":"C13"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":null}
{"id":"e21","source":"chol","target":"cog","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"aged; synergistic with
choline","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"aged rat
memory","citations":[{"$citation":"C21"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":null}
{"id":"e22","source":"pcm","target":"hacu","type":"activates_enzyme","sign":1,"quant":{"metric":"HACU rate","value":"increased","unit":"qualitative","assay":"hippocampal
high-affinity choline uptake","species":"rat"},"selectivity":null,"condition":{"applies_when":null,"route":"IP","dose_threshold":"300
mg/kg"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"hippocampus","citations":[{"$citation":"C22"}],"inferred":false},"tier":"secondary","salience":0.4,"
collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Raises ACh synthesis/turnover; shorter-lived than oxiracetam."}
{"id":"e23","source":"hacu","target":"chol","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"hippocampal cholinergic
transmission","citations":[{"$citation":"C22"}],"inferred":false},"tier":"secondary","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergen
t":false,"notes":"Represents increased ACh availability feeding cholinergic circuit."}
{"id":"e24","source":"cav22","target":"ca_n","type":"decreases_level","sign":-1,"quant":{"metric":"N-type Ca
current","value":"reduced","unit":"qualitative","assay":"voltage
clamp","species":"rat"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","syste
m":"SCG/hippocampal neurons","citations":[{"$citation":"C9"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blen
d_emergent":false,"notes":null}
{"id":"e25","source":"ca_n","target":"hipp","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"hippocampal
slices","citations":[{"$citation":"C9"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Reduced EPSP/action-potential frequency."}
{"id":"e26","source":"pcm","target":"myoc_red","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_th
reshold":null},"via":null,"evidence":{"grade":"E6","species":"n/a","system":"mechanism
inferred","citations":[],"inferred":true},"tier":"primary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Antimyocl
onic molecular mechanism is not established; edge is a placeholder linking drug to the well-documented clinical phenotype."}
{"id":"e27","source":"myoc_red","target":"tx_myo","type":"treats","sign":1,"quant":{"metric":"median total rating score
improvement","value":"~22","unit":"%","assay":"double-blind crossover RCT","species":"human"},"selectivity":null,"condition":{"applies_when":"cortical
myoclonus","route":"PO/IV","dose_threshold":"4.8-24 g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs and long-term
cohorts","citations":[{"$citation":"C23"},{"$citation":"C24"},{"$citation":"C25"}],"inferred":false},"tier":"primary","salience":0.9,"collapsed":false,"hidden_members":[]
,"feedback":false,"blend_emergent":false,"notes":"Licensed indication (UK/EU); first-line, well tolerated, non-sedating."}
{"id":"e28","source":"gp2b3a","target":"plt_agg","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"hyperaggregable
states","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"platelet
aggregometry","citations":[{"$citation":"C12"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent
":false,"notes":"Also reduced TxB2 and beta-thromboglobulin release."}
{"id":"e29","source":"plt_agg","target":"plt","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":null,"evidence":{"grade":"E4","species":"human/animal","system":"platelet
function","citations":[{"$citation":"C12"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":null}
{"id":"e30","source":"plt","target":"antithromb","type":"upstream_activates","sign":1,"quant":{"metric":"in vivo antithrombotic IC50","value":"68 +/- 8","unit":"mg/kg
(hamster)","assay":"platelet-rich venous thrombus
model","species":"hamster/rat"},"selectivity":null,"condition":{"applies_when":null,"route":"IV","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"ham
ster/rat","system":"in vivo thrombosis","citations":[{"$citation":"C12"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feed
back":false,"blend_emergent":false,"notes":"In vivo effect at plasma levels ~10x below in-vitro platelet-inhibitory levels; multifactorial."}
{"id":"e31","source":"memflu","target":"rbc_def","type":"upstream_activates","sign":1,"quant":null,"selectivity":{"fold":null,"vs":"normal RBC","note":"restores
rigid/sickle RBC deformability"},"condition":{"applies_when":"sickle/rigid erythrocytes","route":"PO","dose_threshold":"160
mg/kg/day"},"via":null,"evidence":{"grade":"E3","species":"human/in vitro","system":"microsieving of HbSS
erythrocytes","citations":[{"$citation":"C26"},{"$citation":"C27"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":f
alse,"blend_emergent":false,"notes":"Interferes with HbS polymerization; reduces RBC-endothelial adherence."}
{"id":"e32","source":"rbc_def","target":"rbc","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":null,"evidence":{"grade":"E3","species":"human","system":"erythrocyte
rheology","citations":[{"$citation":"C26"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":null}
{"id":"e33","source":"rbc","target":"viscosity","type":"decreases_level","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":null,"evidence":{"grade":"E4","species":"human/in vitro","system":"blood
rheology","citations":[{"$citation":"C28"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Driven by RBC deformability rather than plasma fibrinogen levels."}
{"id":"e34","source":"viscosity","target":"tx_sick","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"sickle cell
disease","route":"PO","dose_threshold":"160 mg/kg/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"small RCTs / Cochrane
review","citations":[{"$citation":"C28"}],"inferred":false},"tier":"secondary","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Conflicting trial results; efficacy not established."}
{"id":"e35","source":"antithromb","target":"tx_sick","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"vaso-occlusion","route":null,"d
ose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"human/animal","system":"hemorheology/thrombosis","citations":[{"$citation":"C12"}],"inferred":false},"
tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Antiplatelet/antithrombotic contribution to
microcirculatory benefit."}
{"id":"e36","source":"pcm","target":"ampk","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"vascular dementia
model","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"vascular dementia
model","citations":[{"$citation":"C29"}],"inferred":false},"tier":"secondary","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Proposed and likely indirect (secondary to metabolic/membrane effects)."}
{"id":"e37","source":"ampk","target":"nrf2","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":"SIRT-1","evidence":{"grade":"E3","species":"rat","system":"vascular dementia
model","citations":[{"$citation":"C29"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":true,"hidden_members":["sirt1"],"feedback":false,"blend_emergent"
:false,"notes":"SIRT-1 intermediate collapsed to overflow."}
{"id":"e38","source":"nrf2","target":"antiox","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshol
d":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"neurodegeneration
models","citations":[{"$citation":"C29"},{"$citation":"C30"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":null}
{"id":"e39","source":"antiox","target":"hipp","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":null,"evidence":{"grade":"E3","species":"rat/in
vitro","system":"neuroprotection","citations":[{"$citation":"C30"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":f
alse,"blend_emergent":false,"notes":"Attenuates caspase-independent apoptosis (AIF/EndoG/PARP-1)."}
{"id":"e40","source":"neuropl","target":"tx_aph","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"post-stroke aphasia, within ~12
weeks","route":null,"dose_threshold":"4.8 g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"SR/meta-analysis of 7
RCTs","citations":[{"$citation":"C31"}],"inferred":false},"tier":"secondary","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Improved written language short-term; PASS-II unpublished (publication bias)."}
{"id":"e41","source":"pcm","target":"tx_vert","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"central/peripheral
vertigo","route":"IV/PO","dose_threshold":"2.4-4.8 g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs vs
dimenhydrinate","citations":[{"$citation":"C32"},{"$citation":"C33"}],"inferred":false},"tier":"secondary","salience":0.35,"collapsed":false,"hidden_members":[],"feedback
":false,"blend_emergent":false,"notes":"Efficacy comparable to dimenhydrinate with fewer side effects; mechanism uncertain."}
{"id":"e42","source":"pcm","target":"ae_np","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"any dose, more with high
dose/misuse","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs/pharmacovigilance","citations":[{"$citation":"C34"},
{"$citation":"C25"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Anxiety,
insomnia, agitation, irritability; generally mild."}
{"id":"e43","source":"pcm","target":"ae_gi","type":"adverse_effect","sign":1,"quant":{"metric":"incidence at high dose","value":"~33","unit":"%","assay":"PME
cohort","species":"human"},"selectivity":null,"condition":{"applies_when":"high oral
doses","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"human","system":"long-term
cohort","citations":[{"$citation":"C25"}],"inferred":false},"tier":"secondary","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Osmotic GI effects; mitigated by gradual escalation."}
{"id":"e44","source":"pcm","target":"ae_wd","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"abrupt
discontinuation","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"clinical
observation","citations":[{"$citation":"C25"},{"$citation":"C35"}],"inferred":false},"tier":"secondary","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":f
alse,"blend_emergent":false,"notes":"Abrupt withdrawal can severely worsen myoclonus and provoke seizures."}
{"id":"e45","source":"sv2a","target":"mito","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"at therapeutic plasma
levels","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"in vitro","system":"mitochondrial
function","citations":[{"$citation":"C10"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Hypothesized weak contribution; functional relevance unresolved."}
{"id":"e46","source":"kchan","target":"hipp","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thre
shold":null},"via":null,"evidence":{"grade":"E4","species":"invertebrate","system":"molluscan
neurons","citations":[{"$citation":"C11"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Reduced K+ current would enhance neuronal excitability; relevance to mammalian cognition uncertain."}
## GRAPH1 overflow
{"nodes":[{"id":"sirt1","label":"SIRT-1","layer":5,"kind":"enzyme","primary_id":"UniProt:Q96EB6","xrefs":{"HGNC":"SIRT1"},"identity_status":"tentative","tier":"minor","me
chanism_confidence":"low","notes":"Intermediate in proposed AMPK/SIRT-1/Nrf-2 axis; collapsed into edge e37."},{"id":"nmdar_up","label":"NMDA receptor density
up-regulation","layer":6,"kind":"gene","primary_id":null,"xrefs":{"HGNC":"GRIN1"},"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes":"~20%
increased NMDA receptor density and normalized L-glutamate affinity in aged brain after chronic dosing; indirect, aged animals only."},{"id":"mptp","label":"Mitochondrial
permeability transition pore","layer":3,"kind":"transducer","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes
":"mPTP-opening inhibition by piracetam (Ca2+/atractyloside-induced), similar to cyclosporine; collapsed into e17."},{"id":"astro_gs","label":"Astrocyte glutamine
synthetase / EAAT normalization","layer":8,"kind":"cell_tissue","primary_id":"CL:0000127","xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence"
:"low","notes":"Long-term piracetam up-regulates GS and normalizes GFAP/ALDH1L1/EAAT1-2 in epileptic rat dentate gyrus."},{"id":"tx_dyslexia","label":"Developmental
dyslexia (reading speed)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","no
tes":"Modest, task-specific improvement in reading speed/written language across RCTs; not a major licensed indication."},{"id":"tx_stroke","label":"Acute ischemic stroke
(inconclusive)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Coch
rane: no conclusive benefit or harm; approved in some countries (e.g., India)."},{"id":"ae_weight","label":"Weight gain / dizziness /
drowsiness","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes":"Additional
reported adverse effects; generally mild."}],"edges":[{"id":"eo1","source":"plipid","target":"nmdar_up","type":"expression_up","sign":1,"quant":{"metric":"NMDA receptor
density","value":"+~20 (aged)","unit":"%","assay":"radioligand binding","species":"aged mouse/rat"},"selectivity":{"fold":null,"vs":"young","note":"aged animals
only"},"condition":{"applies_when":"aged brain; chronic dosing","route":"PO","dose_threshold":"300-500
mg/kg/day"},"via":null,"evidence":{"grade":"E3","species":"rodent","system":"aged
brain","citations":[{"$citation":"C36"},{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":"Indirect NMDA up-regulation contributing to cognition in aged
brain."},{"id":"eo2","source":"nmdar_up","target":"cog","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"aged
brain","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"aged rat
cognition","citations":[{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":null},{"id":"eo3","source":"neuropl","target":"tx_stroke","type":"treats","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"acute ischemic
stroke","route":"IV","dose_threshold":"12 g then 12
g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs/Cochrane","citations":[{"$citation":"C37"}],"inferred":false},"tier":"minor","salience":0.2,"
collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"No conclusive benefit or
harm."},{"id":"eo4","source":"neuropl","target":"tx_dyslexia","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"developmental
dyslexia","route":"PO","dose_threshold":"~3.3
g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs/review","citations":[{"$citation":"C38"},{"$citation":"C39"}],"inferred":false},"tier":"minor
","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Small effect size; reading speed/written
language."},{"id":"eo5","source":"pcm","target":"astro_gs","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"epilepsy model;
long-term","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"audiogenic-seizure-prone dentate
gyrus","citations":[{"$citation":"C40"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Astrocytic glutamine synthetase / EAAT
normalization."},{"id":"eo6","source":"pcm","target":"ae_weight","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route"
:null,"dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"human","system":"safety
reviews","citations":[{"$citation":"C34"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Weight gain, dizziness, drowsiness, headache."}]}
## GRAPH1 catalog_check
{"identification":"confirmed","corrections":["Catalog 'approved' status is region-specific: piracetam is approved in the EU and Japan and licensed in the UK specifically
for cortical myoclonus, but it has NO FDA-approved indication and is not permitted as a US dietary supplement.","'Mild glutamatergic/cholinergic modulation' confirmed but
should be qualified: the glutamatergic action is low-occupation positive allosteric modulation of AMPA receptors (no high-affinity Ki/EC50), and the cholinergic effect is
indirect (mAChR density up-regulation, increased choline uptake) with no direct receptor binding.","'Membrane-fluidity' mechanism confirmed but is preferential to
aged/diseased/rigid membranes, with little or no effect in young/healthy membranes.","'Anti-thrombotic use' confirmed mechanistically (hemorheologic: RBC deformability,
fibrinogen-binding inhibition) but is not a robustly evidence-based standalone clinical indication; stroke prophylaxis was not superior to aspirin overall."]}
## GRAPH1 warnings
"No high-affinity binding constant (Ki/EC50) has been reported for piracetam at AMPA receptors; crystallography shows low-occupation, multi-site binding, making it a weak
modulator."
"The overall mechanism of action remains 'enigmatic'; multiple parallel weak mechanisms are graded honestly and cognition-related phenotype nodes are marked
mechanism_confidence low."
"Most receptor-density (mAChR, NMDA) and membrane-fluidity effects are seen only in aged or pathological tissue, not young/healthy brain."
"The antimyoclonic molecular mechanism is not established; edge e26 (pcm -> reduced myoclonus) is an E6 inferred placeholder linking drug to the strongly evidenced
clinical phenotype (tx_myo, E1)."
"Target concentration mismatches: CaV2.2 IC50 (3.4 uM) lies far below mM plasma levels (in-vivo relevance uncertain), whereas in-vitro platelet-aggregation IC50 (25-60
mM) far exceeds achievable plasma levels (~5-6 mM), so the direct antiplatelet effect alone cannot explain in-vivo antithrombosis."
"SV2A binding is very weak (pKi ~300 umol/L, near therapeutic plasma levels) and its functional contribution is unresolved."
"Piracetam is largely excreted unchanged renally; only a single minor Phase I metabolite (M1) is identified and an additional extrarenal elimination route is only partly
characterized; dose reduction is required in renal impairment."
"Efficacy for dementia/cognitive impairment, sickle cell disease, post-stroke aphasia and acute stroke is mixed, conflicting, or inconclusive; PASS-II results were never
published (publication-bias concern)."
"Membrane phospholipid bilayer is a non-protein lipid target represented with kind 'target_protein' because the schema has no lipid kind."
"Citation IDs are given as null with exact paper titles and years because verified PMIDs/DOIs were not available from the retrieved sources; no identifiers were invented."
## GRAPH2 schema_version
{"$graph1":"schema_version"}
## GRAPH2 compound
{"$graph1":"compound"}
## GRAPH2 summary
{"$graph1":"summary"}
## GRAPH2 nodes
{"$graph1":"nodes/pcm"}
{"$graph1":"nodes/oral"}
{"$graph1":"nodes/iv"}
{"$graph1":"nodes/racetam"}
{"$graph1":"nodes/m1"}
{"$graph1":"nodes/ampar"}
{"$graph1":"nodes/plipid"}
{"$graph1":"nodes/cav22"}
{"$graph1":"nodes/sv2a"}
{"$graph1":"nodes/kchan"}
{"$graph1":"nodes/gp2b3a"}
{"$graph1":"nodes/ca_in"}
{"$graph1":"nodes/memflu"}
{"$graph1":"nodes/ca_n"}
{"$graph1":"nodes/ampk"}
{"$graph1":"nodes/hacu"}
{"$graph1":"nodes/nrf2"}
{"$graph1":"nodes/machr"}
{"$graph1":"nodes/neuropl"}
{"$graph1":"nodes/mito"}
{"$graph1":"nodes/antiox"}
{"$graph1":"nodes/plt_agg"}
{"$graph1":"nodes/rbc_def"}
{"$graph1":"nodes/hipp"}
{"$graph1":"nodes/chol"}
{"$graph1":"nodes/rbc"}
{"$graph1":"nodes/plt"}
{"$graph1":"nodes/cog"}
{"$graph1":"nodes/myoc_red"}
{"$graph1":"nodes/viscosity"}
{"$graph1":"nodes/antithromb"}
{"$graph1":"nodes/tx_myo"}
{"$graph1":"nodes/tx_cog"}
{"$graph1":"nodes/tx_vert"}
{"$graph1":"nodes/tx_sick"}
{"$graph1":"nodes/tx_aph"}
{"$graph1":"nodes/ae_np"}
{"$graph1":"nodes/ae_gi"}
{"$graph1":"nodes/ae_wd"}
{"id":"pn_cort","label":"Corticosterone / adrenal
steroids","layer":4,"kind":"second_messenger","primary_id":null,"xrefs":{"ChEBI":"CHEBI:16827"},"identity_status":"verified","tier":"primary","mechanism_confidence":"medi
um","notes":"Hormone (no hormone kind in schema). Piracetam's memory-enhancing effect is strictly adrenal-steroid dependent: adrenalectomy abolishes it across 1-3000
mg/kg and corticosterone/aldosterone replacement reinstates it.","_p2":"t2"}
{"id":"pn_mr","label":"Mineralocorticoid receptor (NR3C2) /
GR","layer":2,"kind":"target_protein","primary_id":"UniProt:P08235","xrefs":{"HGNC":"NR3C2"},"identity_status":"verified","tier":"primary","mechanism_confidence":"medium"
,"notes":"Permissive, not a direct piracetam target. MR blockade (epoxymexrenone) abolishes the memory effect even with corticosterone replacement; both MR (RU28318) and
GR (RU38486) antagonists block it.","_p2":"t2"}
{"id":"pn_ncam","label":"NCAM / L1 cell-adhesion
glycoproteins","layer":6,"kind":"gene","primary_id":"UniProt:P13591","xrefs":{"HGNC":"NCAM1"},"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low
","notes":"Corticosteroid-dependent synthesis of cell-adhesion molecules during a 5-8 h post-training window proposed to underlie long-term memory consolidation.","_p2":"t2"}
{"id":"pn_bdnf","label":"BDNF","layer":6,"kind":"gene","primary_id":"UniProt:P23560","xrefs":{"HGNC":"BDNF"},"identity_status":"verified","tier":"secondary","mechanism_co
nfidence":"medium","notes":"Piracetam reverses propofol-induced hippocampal BDNF/p-mTOR decreases; BDNF supplementation replicates piracetam's rescue of plasticity
proteins, LTP and memory.","_p2":"t2"}
{"id":"pn_synproteins","label":"Synaptic plasticity proteins (GAP43, PSD-95,
synaptophysin)","layer":6,"kind":"gene","primary_id":null,"xrefs":{"GAP43":"UniProt:P17677","PSD95":"UniProt:P78352","SYP":"UniProt:P08247"},"identity_status":"verified",
"tier":"secondary","mechanism_confidence":"medium","notes":"GAP43 up in PC12 (markedly under oxidative stress); PSD-95 and synaptophysin preserved in CCH/VaD
model.","_p2":"t2"}
{"id":"pn_gsk3b","label":"GSK-3beta","layer":5,"kind":"kinase","primary_id":"UniProt:P49841","xrefs":{"HGNC":"GSK3B"},"identity_status":"tentative","tier":"secondary","me
chanism_confidence":"low","notes":"Piracetam reduced pGSK3beta(Tyr216) and total GSK3beta in BCCAO VaD model; proposed upstream driver of AMPK/SIRT-1/Nrf-2
activation.","_p2":"t2"}
{"id":"pn_nfkb","label":"HMGB1/TLR4/NF-kB neuroinflammatory
axis","layer":6,"kind":"transcription_factor","primary_id":"UniProt:Q04206","xrefs":{"HGNC":"RELA"},"identity_status":"tentative","tier":"secondary","mechanism_confidence
":"low","notes":"Piracetam suppressed HMGB1, TLR4, p-NF-kB, TNF-alpha and A1-astrocyte/M1-microglia markers in VaD model.","_p2":"t2"}
{"id":"pn_gabaa","label":"GABA-A receptor-associated Cl-
ionophore","layer":2,"kind":"target_protein","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"No direct
GABA-A binding; functional interaction only. Synaptosomal depolarization by 1 mM piracetam blocked 84% by picrotoxin and 91% by bicarbonate withdrawal.","_p2":"t2"}
{"id":"pn_gabab","label":"GABA-B receptor","layer":2,"kind":"target_protein","primary_id":"UniProt:Q9UBS5","xrefs":{"HGNC":"GABBR1"},"identity_status":"tentative","tier":
"minor","mechanism_confidence":"low","notes":"Functional (behavioral) antagonism: piracetam 30 mg/kg selectively antagonized baclofen/bicuculline/picrotoxin
antinociception without affecting morphine/physostigmine. No binding affinity reported.","_p2":"t2"}
{"id":"pn_glut1","label":"Erythrocyte glucose transporter GLUT1
(SLC2A1)","layer":2,"kind":"target_protein","primary_id":"UniProt:P11166","xrefs":{"HGNC":"SLC2A1"},"identity_status":"verified","tier":"minor","mechanism_confidence":"lo
w","notes":"Competitively antagonizes diazepam/barbiturate/melatonin inhibition of D-glucose transport at a site with homology to the GABA-A benzodiazepine domain; not a
classical BZD receptor.","_p2":"t2"}
{"id":"pn_catechol","label":"Catecholamine turnover (DA/NE metabolites: HVA, DOPAC,
MHPG)","layer":4,"kind":"second_messenger","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Direction
disputed: acute high dose accelerates turnover (neuroleptic-like, with unchanged DA/NE content and raised prolactin); chronic oral decreases content/turnover. No direct
DA/NE receptor or transporter binding data exist.","_p2":"t2"}
{"id":"pn_5ht","label":"Cortical serotonin (5-HT)
turnover","layer":4,"kind":"second_messenger","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Reduced
cortical 5-HT turnover at anxiolytic doses; no direct 5-HT receptor/SERT binding data.","_p2":"t2"}
{"id":"pn_prl","label":"Serum prolactin","layer":4,"kind":"second_messenger","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confid
ence":"low","notes":"Raised by high-dose piracetam (consistent with CA-receptor blockade); separately attenuates stress-induced prolactin (U-shaped, max at 100
mg/kg).","_p2":"t2"}
{"id":"pn_purin","label":"Purinergic ectoenzymes (NTPDase, 5'-nucleotidase,
ADA)","layer":5,"kind":"enzyme","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes":"Piracetam prevented
scopolamine-induced decreases in hippocampal NTPDase/5'-NT/ADA activity; NO direct effect in vitro, so action is indirect/neuroprotective.","_p2":"t2"}
{"id":"pn_depol","label":"Synaptosomal plasma-membrane depolarization (Cl-
efflux)","layer":4,"kind":"ion","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Slow weak depolarization
via chloride efflux at 1 mM; partially (43-58%) blocked by AMPA/kainate antagonists.","_p2":"t2"}
{"id":"pn_a7nachr","label":"alpha7 nicotinic ACh
receptor","layer":2,"kind":"target_protein","primary_id":"UniProt:P36544","xrefs":{"HGNC":"CHRNA7"},"identity_status":"verified","tier":"minor","mechanism_confidence":"me
dium","notes":"Screened NEGATIVE: unlike nefiracetam, piracetam had no potentiating action on alpha7 nAChR currents in Xenopus oocytes.","_p2":"t2"}
{"id":"pn_anxiolytic","label":"Anxiolytic effect
(preclinical)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Chlordia
zepoxide-like profile in rat social interaction without sedation; no controlled human anxiety trials.","_p2":"t2"}
{"id":"pn_cns_stim","label":"CNS stimulation (agitation, aggression,
disinhibition)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"low","notes":"Paradoxi
cal stimulatory pole; dopaminergically mediated aggression in mice (blocked by haloperidol/pimozide). Prominent in children.","_p2":"t2"}
{"id":"pn_rem","label":"Enhanced paradoxical (REM)
sleep","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Dose-dependent in
cats: 300 mg/kg increases PS; larger doses reduce PS/total sleep. No human polysomnography data; human insomnia reported as AE.","_p2":"t2"}
{"id":"pn_tx_bhs","label":"Breath-holding spells
(pediatric)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"medium","notes":"Amo
ng the strongest 'minor' evidence bases: meta-analysis of 5 RCTs (n=437), RR 5.4 favorable response at 3 mo; GRADE moderate-high. Typically 40 mg/kg/day.","_p2":"t2"}
{"id":"pn_tx_td","label":"Tardive dyskinesia","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechani
sm_confidence":"low","notes":"Single crossover RCT (n=40) positive; Cochrane first-phase extraction non-significant. Tier-3 agent, mechanism unknown.","_p2":"t2"}
{"id":"pn_tx_scz","label":"Schizophrenia (adjunctive
augmentation)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"2
025 NMA: largest total-psychopathology SMD among glutamatergic augmenters (-0.94); driven by few small trials. Framed via glutamate/AMPA and anti-inflammatory
hypotheses.","_p2":"t2"}
{"id":"pn_tx_dep","label":"Treatment-resistant depression
(augmentation)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Rapi
d improvement in drug-resistant endogenous depression (n=15) correlated with rising ATP; no dedicated MDD RCTs.","_p2":"t2"}
{"id":"pn_tx_asd","label":"Autism spectrum disorder (adjunct to
risperidone)","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0005260","xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low",
"notes":"Single RCT (n=40): ABC-C total improved vs risperidone alone; not endorsed in ASD guidelines/NMAs.","_p2":"t2"}
{"id":"pn_tx_cabg","label":"Post-CABG cognitive
protection","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Most
consistent surgical-neuroprotection signal: 3 RCTs (n=64-120) positive at 3 days-6 weeks; no large confirmatory trial.","_p2":"t2"}
{"id":"pn_tx_dvt","label":"DVT / post-thrombotic syndrome (adjunct to
VKA)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"Piracetam+
buflomedil+VKA reduced post-thrombotic syndrome (RR 0.57) in a 600-patient RCT; Cochrane rated very low certainty.","_p2":"t2"}
{"id":"pn_tx_raynaud","label":"Raynaud's
phenomenon","layer":10,"kind":"clinical_effect","primary_id":"HP:0030880","xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"
Clinical improvement with normalized platelet aggregation in uncontrolled reports; no RCT; not in 2026 AHA statement.","_p2":"t2"}
{"id":"pn_tx_etoh","label":"Alcohol withdrawal / alcohol organic mental
disorder","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Comparable
to chlormethiazole in withdrawal (inferior for sleep); high-dose (24 g/day) modestly superior to placebo in organic mental disorder.","_p2":"t2"}
{"id":"pn_tx_ds","label":"Down syndrome cognition
(NEGATIVE)","layer":10,"kind":"clinical_effect","primary_id":"MONDO:0008608","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium",
"notes":"Definitive negative RCT (n=18): no cognitive benefit; 7/18 developed CNS stimulatory adverse effects.","_p2":"t2"}
{"id":"pn_tx_ect","label":"ECT-induced cognitive impairment
(prevention)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Mixed/
mostly negative: 2 RCTs, one positive for short-term memory, one negative; overall very-low-quality evidence.","_p2":"t2"}
{"id":"pn_ae_pedstim","label":"Pediatric CNS stimulation AE (aggression, agitation, sexual arousal,
insomnia)","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"7/18
children on piracetam vs 0 on placebo in Down-syndrome RCT; may be misread by caregivers as cognitive 'improvement'.","_p2":"t2"}
{"id":"pn_ae_chorea","label":"Worsening of chorea
(paradoxical)","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"IV
piracetam worsened choreic movements in Huntington's disease (small double-blind study, n=6) - contrasts with benefit in myoclonus.","_p2":"t2"}
{"id":"pn_ae_confusion","label":"Paradoxical confusion /
lethargy","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Single case
report: confusion/lethargy within 30 min of each 4 g IV dose in temporal-lobe epilepsy, resolving over 2 h; proposed GABAergic basis.","_p2":"t2"}
{"id":"pn_ae_halluc","label":"Hallucinations / mood alteration (high-dose
misuse)","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"unverified","tier":"minor","mechanism_confidence":"low","notes":"Reported
only in internet/forum/anecdotal misuse sources; no controlled data.","_p2":"t2"}
{"id":"pn_ae_hemtox","label":"Hematological abnormalities (high-dose
combinations)","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Observ
ed in >=2 patients on large-dose piracetam combined with other antimyoclonic drugs (Japanese open-label study).","_p2":"t2"}
{"id":"pn_tx_opm","label":"Pediatric opsoclonus-myoclonus
syndrome","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Controlled
pilot study in children with opsoclonus-myoclonus; symptomatic benefit for the myoclonic component, consistent with its established cortical-myoclonus action. Small pilot
(E2 ceiling).","_p2":"t3"}
{"id":"pn_tx_ataxia","label":"Autosomal dominant cerebellar ataxia (gait
ataxia)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Uncontrolle
d clinical observations: high-dose IV piracetam infusion reduced disability by improving gait ataxia in ADCA patients. No controlled trial; mechanism unknown. E2
ceiling.","_p2":"t3"}
{"id":"pn_tx_akathisia","label":"Akathisia
(antipsychotic-induced)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","not
es":"Single case report of improvement in both tardive dyskinesia and akathisia; directly answers the turn-2 EPS/akathisia audit gap. Case-report level only.","_p2":"t3"}
{"id":"pn_abeta_mem","label":"Amyloid-beta (Abeta29-42) membrane destabilization /
fusogenicity","layer":7,"kind":"cellular_process","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"medium","notes":"
Biophysical pathological process; piracetam concentration-dependently reduces the fusogenic/lipid-destabilizing action of the Abeta C-terminal fragment (fluorescence,
31P/2H NMR). Mechanistically links the membrane-fluidity branch to an AD-specific insult.","_p2":"t3"}
{"id":"pn_anticonv_stress","label":"Protection against electroshock/stress (reduced convulsions,
mortality)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Old comparison
study: piracetam reduced fighting scores, tonic-convulsion incidence and mortality after electroshock stress in mice. Weak, non-specific; contrasts with reports of
piracetam lowering seizure threshold in other settings.","_p2":"t3"}
{"id":"pn_tx_eps","label":"Neuroleptic-induced extrapyramidal side
effects","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"low","notes":"Double-b
lind, placebo-controlled crossover trial confirmed piracetam efficacy against neuroleptic-induced EPS. Converges with the TD (p29) and akathisia (p46, case report)
movement-disorder signals and raises them from anecdote to a controlled human result.","_p2":"t6"}
{"id":"pn_cpp","label":"Heroin-conditioned place preference
(reward/drug-seeking)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"
Directly addresses the turn-2 reward/motivation audit gap. Piracetam alone did NOT induce CPP but POTENTIATED heroin-induced CPP expression, i.e. enhanced opioid
reward/relapse-relevant behavior; mechanistically consistent with its glutamatergic/AMPA-facilitating plasticity actions.","_p2":"t6"}
{"id":"pn_bed","label":"Binge eating
behavior","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Piracetam
decreased binge-eating behavior and associated weight gain in a rat BED model with region-specific neurotransmitter regulation; a motivational/reward-related phenotype
complementing pn_cpp.","_p2":"t6"}
{"id":"pn_vegf","label":"Vascular endothelial growth factor (VEGF)
expression","layer":6,"kind":"gene","primary_id":"UniProt:P15692","xrefs":{"HGNC":"VEGFA"},"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","note
s":"Brain-region-specific DECREASE in VEGF expression in the rat BED model; single study, direction may be model-specific.","_p2":"t6"}
{"id":"pn_mono_uptake","label":"Synaptosomal monoamine (DA/NA/5-HT)
uptake","layer":2,"kind":"target_protein","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Piracetam
tested DIRECTLY on cortical/striatal synaptosomal DA, NA and 5-HT uptake in an aging study (partly correcting the prior 'no direct transporter data' negative). Effect
direction/magnitude not extractable from the excerpt, so logged at sign 0.","_p2":"t6"}
## GRAPH2 edges
{"$graph1":"edges/e1"}
{"id":"e2","source":"iv","target":"pcm","type":"delivers","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"high-dose myoclonus or acute
stroke","route":"IV","dose_threshold":"up to 12
g"},"via":null,"evidence":{"grade":"E2","species":"human","system":"PK","citations":[{"$citation":"C1"}],"inferred":false},"tier":"minor","salience":0.5,"collapsed":false
,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"IV and oral AUC essentially superimposable.","_tier0":"secondary"}
{"$graph1":"edges/e3"}
{"$graph1":"edges/e4"}
{"$graph1":"edges/e5"}
{"$graph1":"edges/e6"}
{"$graph1":"edges/e7"}
{"id":"e8","source":"pcm","target":"sv2a","type":"binds","sign":0,"quant":{"metric":"pKi","value":"~300","unit":"umol/L","assay":"SV2A binding","species":"in
vitro"},"selectivity":{"fold":null,"vs":"levetiracetam/brivaracetam","note":"orders of magnitude weaker than 2nd-generation racetams"},"condition":{"applies_when":"near
therapeutic plasma levels","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"in vitro","system":"binding/mitochondrial
studies","citations":[{"$citation":"C10"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Contribution at therapeutic levels cannot be excluded but is unresolved. The racetam binding pocket in SV2A is now structurally defined (cryo-EM/native
structures: Trp300-Trp666 sandwich); piracetam's small size explains its much lower affinity than
levetiracetam/brivaracetam.","_rev":[{"turn":"t2","field":"notes","from":"Contribution at therapeutic levels cannot be excluded but is unresolved.","to":"Contribution at
therapeutic levels cannot be excluded but is unresolved. The racetam binding pocket in SV2A is now structurally defined (cryo-EM/native structures: Trp300-Trp666
sandwich); piracetam's small size explains its much lower affinity than levetiracetam/brivaracetam.","applied":true,"reason":"New structural studies clarify (but do not
strengthen) the weak SV2A interaction.","citations":[{"$citation":"C41"},{"$citation":"C42"}]}]}
{"$graph1":"edges/e9"}
{"$graph1":"edges/e10"}
{"$graph1":"edges/e11"}
{"$graph1":"edges/e12"}
{"$graph1":"edges/e13"}
{"$graph1":"edges/e14"}
{"id":"e15","source":"cog","target":"tx_cog","type":"treats","sign":1,"quant":{"metric":"SMD memory","value":"0.75 (95% CI -0.19 to 1.69,
ns)","unit":"SMD","assay":"meta-analysis","species":"human"},"selectivity":null,"condition":{"applies_when":"dementia/cognitive
impairment","route":null,"dose_threshold":"2.4-4.8 g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCT
meta-analyses","citations":[{"$citation":"C14"},{"$citation":"C15"},{"$citation":"C16"}],"inferred":false},"tier":"primary","salience":0.5,"collapsed":false,"hidden_membe
rs":[],"feedback":false,"blend_emergent":false,"notes":"Global-impression benefit but no consistent specific cognitive gain; not FDA approved.","_tier0":"secondary"}
{"$graph1":"edges/e16"}
{"$graph1":"edges/e17"}
{"id":"e18","source":"mito","target":"neuropl","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_th
reshold":null},"via":null,"evidence":{"grade":"E4","species":"in vitro/rodent","system":"neuronal
plasticity","citations":[{"$citation":"C10"}],"inferred":false},"tier":"primary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Mitochondrial dynamics support plasticity.","_tier0":"secondary"}
{"id":"e19","source":"memflu","target":"machr","type":"expression_up","sign":1,"quant":{"metric":"mAChR Bmax","value":"+30-40 (aged)","unit":"%","assay":"[3H]-antagonist
binding","species":"aged mouse/rat"},"selectivity":{"fold":null,"vs":"young animals","note":"little/no effect in young"},"condition":{"applies_when":"aged brain; chronic
dosing","route":"PO","dose_threshold":"500 mg/kg/day"},"via":null,"evidence":{"grade":"E3","species":"rodent","system":"aged frontal
cortex","citations":[{"$citation":"C19"},{"$citation":"C20"}],"inferred":false},"tier":"primary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"bl
end_emergent":false,"notes":"Indirect up-regulation; no direct muscarinic binding.","_tier0":"secondary"}
{"$graph1":"edges/e20"}
{"$graph1":"edges/e21"}
{"id":"e22","source":"pcm","target":"hacu","type":"activates_enzyme","sign":1,"quant":{"metric":"HACU rate","value":"increased","unit":"qualitative","assay":"hippocampal
high-affinity choline uptake","species":"rat"},"selectivity":null,"condition":{"applies_when":null,"route":"IP","dose_threshold":"300
mg/kg"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"hippocampus","citations":[{"$citation":"C22"}],"inferred":false},"tier":"primary","salience":0.4,"co
llapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Raises ACh synthesis/turnover; shorter-lived than oxiracetam. CONFLICTING: Shih &
Pugsley found piracetam 100-500 mg/kg ineffective on synaptosomal HACU in vitro, so the effect is
route/protocol-dependent.","_rev":[{"turn":"t2","field":"notes","from":"Raises ACh synthesis/turnover; shorter-lived than oxiracetam.","to":"Raises ACh
synthesis/turnover; shorter-lived than oxiracetam. CONFLICTING: Shih & Pugsley found piracetam 100-500 mg/kg ineffective on synaptosomal HACU in vitro, so the effect is
route/protocol-dependent.","applied":true,"reason":"A primary in vitro study failed to reproduce HACU facilitation, warranting a downgrade in
certainty.","citations":[{"$citation":"C43"}]}],"_tier0":"secondary"}
{"$graph1":"edges/e23"}
{"$graph1":"edges/e24"}
{"$graph1":"edges/e25"}
{"$graph1":"edges/e26"}
{"id":"e27","source":"myoc_red","target":"tx_myo","type":"treats","sign":1,"quant":{"metric":"median total rating score
improvement","value":"~22","unit":"%","assay":"double-blind crossover RCT","species":"human"},"selectivity":null,"condition":{"applies_when":"cortical
myoclonus","route":"PO/IV","dose_threshold":"4.8-24 g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs and long-term
cohorts","citations":[{"$citation":"C23"},{"$citation":"C24"},{"$citation":"C25"},{"$citation":"C44"}],"inferred":false},"tier":"primary","salience":0.9,"collapsed":false
,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Licensed indication (UK/EU); first-line, well tolerated,
non-sedating.","_rev":[{"turn":"t3","field":"evidence.citations","from":"existing myoclonus RCT/cohort citations","to":[{"id":null,"title":"Effectiveness of piracetam in
cortical myoclonus","year":1993},{"id":null,"title":"Clinical Trial of Piracetam in Patients With Myoclonus: Nationwide Multiinstitution Study in Japan. The
Myoclonus/Piracetam Study Group","year":1996},{"id":null,"title":"Long-term Efficacy and Safety of Piracetam in the Treatment of Progressive Myoclonus
Epilepsy","year":2001},{"id":"PMID:9527146","title":"Piracetam relieves symptoms in progressive myoclonus epilepsy: a multicentre, randomised, double blind, crossover
study comparing the efficacy and safety of three dosages of oral piracetam with placebo","year":1998}],"applied":true,"reason":"Adds a landmark three-dose (vs placebo)
randomized crossover RCT showing dose-dependent efficacy in PME, strengthening the E1 basis of the primary myoclonus indication and documenting a dose-response
relationship.","citations":[{"$citation":"C44"}]}]}
{"$graph1":"edges/e28"}
{"$graph1":"edges/e29"}
{"$graph1":"edges/e30"}
{"$graph1":"edges/e31"}
{"$graph1":"edges/e32"}
{"$graph1":"edges/e33"}
{"id":"e34","source":"viscosity","target":"tx_sick","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"sickle cell
disease","route":"PO","dose_threshold":"160 mg/kg/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"small RCTs / Cochrane
review","citations":[{"$citation":"C28"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Conflicting trial results; efficacy not established.","_tier0":"secondary"}
{"$graph1":"edges/e35"}
{"id":"e36","source":"pcm","target":"ampk","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"vascular dementia
model","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"vascular dementia
model","citations":[{"$citation":"C29"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Proposed and likely indirect (secondary to metabolic/membrane effects).","_tier0":"secondary"}
{"id":"e37","source":"ampk","target":"nrf2","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":"SIRT-1","evidence":{"grade":"E3","species":"rat","system":"vascular dementia
model","citations":[{"$citation":"C29"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":true,"hidden_members":["sirt1"],"feedback":false,"blend_emergent":fal
se,"notes":"SIRT-1 intermediate collapsed to overflow.","_tier0":"secondary"}
{"id":"e38","source":"nrf2","target":"antiox","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshol
d":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"neurodegeneration
models","citations":[{"$citation":"C29"},{"$citation":"C30"},{"$citation":"C45"},{"$citation":"C46"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"h
idden_members":[],"feedback":false,"blend_emergent":false,"notes":null,"_rev":[{"turn":"t3","field":"evidence.citations","from":"VaD AMPK/SIRT-1/Nrf-2 + neurodegeneration
review citations","to":[{"id":null,"title":"Piracetam attenuates oxidative stress and inflammation-induced neuronal cell death in rats with vascular dementia potentially
via the activation of the AMPK/SIRT-1/Nrf-2 signaling pathway","year":2025},{"id":null,"title":"New Therapeutic Activity of Metabolic Enhancer Piracetam in Treatment of
Neurodegenerative Disease: Participation of Caspase Independent Death Factors, Oxidative Stress, Inflammatory Responses and
Apoptosis","year":2018},{"id":"PMID:31001898","title":"Neuroprotective effects of zafirlukast, piracetam and their combination on L-Methionine-induced vascular dementia
in rats","year":2019},{"id":"PMID:22325038","title":"Effect of piracetam and vitamin E on phosphamidon-induced impairment of memory and oxidative stress in
rats","year":2013}],"applied":true,"reason":"Two additional E3 animal studies (homocysteine/L-methionine VaD model; organophosphate phosphamidon model) independently show
piracetam attenuates oxidative stress and memory impairment, broadening the evidence base for the antioxidant/neuroprotective branch. Both have a piracetam-alone
arm.","citations":[{"$citation":"C45"},{"$citation":"C46"}]}],"_tier0":"secondary"}
{"id":"e39","source":"antiox","target":"hipp","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":null,"evidence":{"grade":"E3","species":"rat/in
vitro","system":"neuroprotection","citations":[{"$citation":"C30"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false
,"blend_emergent":false,"notes":"Attenuates caspase-independent apoptosis (AIF/EndoG/PARP-1).","_tier0":"secondary"}
{"id":"e40","source":"neuropl","target":"tx_aph","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"post-stroke aphasia, within ~12
weeks","route":null,"dose_threshold":"4.8 g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"SR/meta-analysis of 7
RCTs","citations":[{"$citation":"C31"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Improved written language short-term; PASS-II unpublished (publication bias).","_tier0":"secondary"}
{"id":"e41","source":"pcm","target":"tx_vert","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"central/peripheral
vertigo","route":"IV/PO","dose_threshold":"2.4-4.8 g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs vs
dimenhydrinate","citations":[{"$citation":"C32"},{"$citation":"C33"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":fa
lse,"blend_emergent":false,"notes":"Efficacy comparable to dimenhydrinate with fewer side effects; mechanism uncertain.","_tier0":"secondary"}
{"$graph1":"edges/e42"}
{"$graph1":"edges/e43"}
{"$graph1":"edges/e44"}
{"$graph1":"edges/e45"}
{"$graph1":"edges/e46"}
{"id":"p1","source":"pcm","target":"pn_cort","type":"increases_level","sign":1,"quant":{"metric":"plasma corticosterone","value":"increased within 5
min","unit":"qualitative","assay":"radioimmunoassay","species":"chick"},"selectivity":null,"condition":{"applies_when":"acute dosing","route":"IP","dose_threshold":"10-50
mg/kg"},"via":null,"evidence":{"grade":"E3","species":"chick","system":"passive
avoidance","citations":[{"$citation":"C47"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Adrenalectomy abolishes piracetam's memory effect; steroid replacement restores it.","_p2":"t2"}
{"id":"p2","source":"pn_cort","target":"pn_mr","type":"agonist","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":nu
ll},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"memory consolidation
pharmacology","citations":[{"$citation":"C48"}],"inferred":false},"tier":"primary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":true,"blend_emergent":
false,"notes":"Endocrine feed-forward of drug-induced corticosterone onto MR (L4->L2, feedback flagged).","_p2":"t2"}
{"id":"p3","source":"pn_mr","target":"cog","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"permissive
gate","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"memory
consolidation","citations":[{"$citation":"C49"},{"$citation":"C50"}],"inferred":false},"tier":"primary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":f
alse,"blend_emergent":false,"notes":"MR (and GR) blockade abolishes the memory effect; both elevated AND absent corticosteroids block it (inverted-U).","_p2":"t2"}
{"id":"p4","source":"pn_cort","target":"pn_ncam","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"5-8 h post-training
window","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"chick/rodent","system":"long-term memory
formation","citations":[{"$citation":"C51"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p5","source":"pn_ncam","target":"neuropl","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_
threshold":null},"via":null,"evidence":{"grade":"E3","species":"chick/rodent","system":"synaptic
consolidation","citations":[{"$citation":"C51"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p6","source":"pcm","target":"pn_bdnf","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"injury/insult
models","route":"IP","dose_threshold":"50-100 mg/kg"},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"postnatal propofol
neurotoxicity","citations":[{"$citation":"C52"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergen
t":false,"notes":"Reversed propofol-induced BDNF/p-mTOR fall; BDNF supplementation reproduced the rescue.","_p2":"t2"}
{"id":"p7","source":"pn_bdnf","target":"neuropl","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_
threshold":null},"via":"mTOR","evidence":{"grade":"E3","species":"mouse","system":"hippocampal
LTP/plasticity","citations":[{"$citation":"C52"}],"inferred":false},"tier":"secondary","salience":0.45,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emerg
ent":false,"notes":null,"_p2":"t2"}
{"id":"p8","source":"pcm","target":"pn_synproteins","type":"expression_up","sign":1,"quant":null,"selectivity":{"fold":null,"vs":"unstressed","note":"GAP43 induction much
larger under oxidative stress"},"condition":{"applies_when":"oxidative stress / CCH
injury","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat/in vitro","system":"PC12 cells; VaD
model","citations":[{"$citation":"C10"},{"$citation":"C29"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":"GAP43 up in PC12; PSD-95/synaptophysin preserved in CCH/VaD.","_p2":"t2","_tier0":"secondary"}
{"id":"p9","source":"pn_synproteins","target":"neuropl","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null
,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat/in vitro","system":"synaptic
integrity","citations":[{"$citation":"C10"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p10","source":"pcm","target":"pn_gsk3b","type":"decreases_level","sign":-1,"quant":{"metric":"p-GSK3beta(Tyr216) / total
GSK3beta","value":"reduced","unit":"qualitative","assay":"Western blot","species":"rat"},"selectivity":null,"condition":{"applies_when":"BCCAO vascular
dementia","route":"PO","dose_threshold":"600 mg/kg/day"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"VaD
model","citations":[{"$citation":"C29"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":null,"_p2":"t2","_tier0":"secondary"}
{"id":"p11","source":"pn_gsk3b","target":"ampk","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"VaD
model","citations":[{"$citation":"C29"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"GSK3beta suppression proposed upstream of AMPK/SIRT-1/Nrf-2 activation; piracetam's GSK3beta reduction disinhibits AMPK.","_p2":"t2","_tier0":"secondary"}
{"id":"p12","source":"pcm","target":"pn_nfkb","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"vascular dementia /
LPS","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"VaD / LPS
neuroinflammation","citations":[{"$citation":"C29"},{"$citation":"C30"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback"
:false,"blend_emergent":false,"notes":"Suppresses HMGB1/TLR4/NF-kB/TNF and A1-astrocyte/M1-microglia markers.","_p2":"t2","_tier0":"secondary"}
{"id":"p13","source":"pn_nfkb","target":"hipp","type":"worsens","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":nu
ll},"via":null,"evidence":{"grade":"E3","species":"rat","system":"neuroinflammatory
injury","citations":[{"$citation":"C29"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"NF-kB axis drives neuronal injury; piracetam is neuroprotective via inhibiting it (p12).","_p2":"t2","_tier0":"secondary"}
{"id":"p14","source":"pcm","target":"pn_gabaa","type":"binds","sign":0,"quant":{"metric":"effective concentration","value":"1","unit":"mM","assay":"synaptosome membrane
potential fluorescence","species":"rat"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","spec
ies":"rat","system":"brain synaptosomes","citations":[{"$citation":"C53"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedbac
k":false,"blend_emergent":false,"notes":"Functional (picrotoxin-sensitive) interaction with the GABA-A ionophore; not classical binding.","_p2":"t2"}
{"id":"p15","source":"pn_gabaa","target":"pn_depol","type":"channel_open","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"synaptosomes","citations":[{"$citation":"C53"}],"inferred":false},"tier":"minor","salience":0.
2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Depolarization 84% picrotoxin-sensitive, 91% bicarbonate-dependent (Cl-/HCO3-
efflux).","_p2":"t2"}
{"id":"p16","source":"pcm","target":"pn_gabab","type":"antagonist","sign":-1,"quant":null,"selectivity":{"fold":null,"vs":"morphine/physostigmine
antinociception","note":"selective for baclofen/GABAergic antinociception"},"condition":{"applies_when":null,"route":"IP","dose_threshold":"30
mg/kg"},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"antinociception
(hot-plate)","citations":[{"$citation":"C54"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Functional/behavioral antagonism only; no GABA-B binding affinity reported.","_p2":"t2"}
{"id":"p17","source":"pn_depol","target":"hipp","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"synaptosomes","citations":[{"$citation":"C53"}],"inferred":false},"tier":"minor","salience":
0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Weak depolarization may lower firing threshold; partly AMPA/kainate-dependent
(43-58%).","_p2":"t2"}
{"id":"p18","source":"pcm","target":"pn_glut1","type":"binds","sign":0,"quant":null,"selectivity":{"fold":null,"vs":null,"note":"competitive against
diazepam/barbiturate/melatonin inhibitors"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","sy
stem":"erythrocyte D-glucose transport","citations":[{"$citation":"C55"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback"
:false,"blend_emergent":false,"notes":"Interacts at a GLUT1 pocket homologous to the GABA-A BZD domain; may relate to improved glucose utilization.","_p2":"t2"}
{"id":"p19","source":"pcm","target":"pn_catechol","type":"increases_level","sign":1,"quant":{"metric":"striatal HVA/DOPAC,
MHPG","value":"increased","unit":"qualitative","assay":"neurochemistry","species":"rat"},"selectivity":null,"condition":{"applies_when":"acute high
dose","route":"IP","dose_threshold":"600-5000 mg/kg"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"brain monoamine
metabolism","citations":[{"$citation":"C56"},{"$citation":"C57"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":"Accelerated turnover with unchanged DA/NE content; potentiates haloperidol catalepsy (neuroleptic-like).","_p2":"t2","_tier0":"secondary"}
{"id":"p20","source":"pcm","target":"pn_catechol","type":"decreases_level","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"chronic oral
dosing","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"brain/urinary
monoamines","citations":[{"$citation":"C58"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Conflicting direction: chronic dosing lowered NE/DA/5-HT content and metabolites; disjoint condition from p19 (dose/chronicity).","_p2":"t2","_tier0":"secondary"}
{"id":"p21","source":"pn_catechol","target":"pn_cns_stim","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"high
dose","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"foot-shock
aggression","citations":[{"$citation":"C59"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Piracetam-induced aggressive excitation blocked by haloperidol/pimozide -> dopaminergic mediation.","_p2":"t2","_tier0":"secondary"}
{"id":"p22","source":"pcm","target":"pn_5ht","type":"decreases_level","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"anxiolytic
dose","route":"IP","dose_threshold":"100 mg/kg"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"cortical 5-HT turnover / social
interaction","citations":[{"$citation":"C60"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":null,"_p2":"t2"}
{"id":"p23","source":"pn_5ht","target":"pn_anxiolytic","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,
"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"social interaction
test","citations":[{"$citation":"C60"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Reduced 5-HT turnover accompanies chlordiazepoxide-like anxiolysis without sedation.","_p2":"t2"}
{"id":"p24","source":"pcm","target":"pn_prl","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"acute high
dose","route":"IP","dose_threshold":"5 g/kg"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"serum
prolactin","citations":[{"$citation":"C56"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Consistent with dopamine-receptor blockade; separately blunts stress-induced prolactin (U-shaped).","_p2":"t2"}
{"id":"p25","source":"pcm","target":"pn_purin","type":"activates_enzyme","sign":1,"quant":{"metric":"NTPDase/5'-NT/ADA
activity","value":"restored","unit":"qualitative","assay":"synaptosomal enzyme
assay","species":"rat"},"selectivity":null,"condition":{"applies_when":"scopolamine-impaired","route":"ICV","dose_threshold":"0.02
umol"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"hippocampal
synaptosomes","citations":[{"$citation":"C61"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Indirect only - no direct effect on these enzymes in vitro; reflects neuroprotection of purinergic signaling.","_p2":"t2"}
{"id":"p26","source":"pn_cns_stim","target":"pn_ae_pedstim","type":"causes","sign":1,"quant":{"metric":"incidence","value":"7/18","unit":"children","assay":"RCT
crossover","species":"human"},"selectivity":null,"condition":{"applies_when":"children","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":
"human","system":"Down-syndrome RCT","citations":[{"$citation":"C62"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":fa
lse,"blend_emergent":false,"notes":"Aggressiveness (n=4), agitation/irritability (n=2), sexual arousal (n=2), poor sleep, decreased appetite; none on
placebo.","_p2":"t2","_tier0":"secondary"}
{"id":"p27","source":"pcm","target":"pn_rem","type":"increases_level","sign":1,"quant":null,"selectivity":{"fold":null,"vs":null,"note":"inverted-U: higher doses reduce
PS and total sleep"},"condition":{"applies_when":"moderate dose","route":null,"dose_threshold":"300
mg/kg"},"via":null,"evidence":{"grade":"E3","species":"cat","system":"sleep-waking
EEG","citations":[{"$citation":"C63"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"note
s":"Also reduced hippocampal theta during PS; proposed link to memory enhancement. Human insomnia is a reported AE.","_p2":"t2"}
{"id":"p28","source":"pcm","target":"pn_tx_bhs","type":"treats","sign":1,"quant":{"metric":"RR favorable response at 3 mo","value":"5.4 (95% CI 3.4-8.5)","unit":"risk
ratio","assay":"meta-analysis of 5 RCTs","species":"human"},"selectivity":null,"condition":{"applies_when":"pediatric breath-holding
spells","route":"PO","dose_threshold":"40 mg/kg/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs +
meta-analysis","citations":[{"$citation":"C64"},{"$citation":"C65"},{"$citation":"C66"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_membe
rs":[],"feedback":false,"blend_emergent":false,"notes":"GRADE moderate-high; AEs comparable to placebo. One retrospective study found theophylline/iron superior.","_p2":"t2"}
{"id":"p29","source":"pcm","target":"pn_tx_td","type":"treats","sign":1,"quant":{"metric":"ESRS TD subscale change","value":"-3.0 vs -0.2 placebo
(p=0.003)","unit":"points","assay":"crossover RCT","species":"human"},"selectivity":null,"condition":{"applies_when":"antipsychotic-induced
TD","route":"PO","dose_threshold":"4800 mg/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCT + Cochrane
review","citations":[{"$citation":"C67"},{"$citation":"C68"},{"$citation":"C69"}],"inferred":false},"tier":"minor","salience":0.35,"collapsed":false,"hidden_members":[],"
feedback":false,"blend_emergent":false,"notes":"Positive in full crossover; Cochrane first-phase-only extraction non-significant. Mechanism
unknown.","_p2":"t2","_rev":[{"turn":"t3","field":"evidence.citations","from":"TD crossover RCT + Cochrane review citations","to":[{"id":null,"title":"Efficacy of
Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover
Study","year":2007},{"id":null,"title":"Miscellaneous Treatments for Antipsychotic-Induced Tardive Dyskinesia","year":2018},{"id":"PMID:11270931","title":"Piracetam in
the treatment of tardive dyskinesia and akathisia: a case report","year":2001}],"applied":true,"reason":"Case report provides convergent (lower-grade) human support for
the tardive-dyskinesia indication and extends it to akathisia (new node pn_tx_akathisia, p46).","citations":[{"$citation":"C69"}]}],"_tier0":"secondary"}
{"id":"p30","source":"ampar","target":"pn_tx_scz","type":"treats","sign":1,"quant":{"metric":"total psychopathology SMD","value":"-0.94 (95% CI -1.47 to
-0.41)","unit":"SMD","assay":"network meta-analysis","species":"human"},"selectivity":null,"condition":{"applies_when":"adjunct to
antipsychotic","route":"PO","dose_threshold":"2400-4800 mg/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs +
NMA","citations":[{"$citation":"C70"},{"$citation":"C71"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"ble
nd_emergent":false,"notes":"Largest effect among glutamatergic augmenters in NMA but few small trials; glutamate/AMPA rationale.","_p2":"t2"}
{"id":"p31","source":"neuropl","target":"pn_tx_dep","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"drug-resistant depression,
adjunct","route":null,"dose_threshold":"2400 mg/day"},"via":null,"evidence":{"grade":"E2","species":"human","system":"controlled
trial","citations":[{"$citation":"C72"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Rapid improvement correlated with rising ATP; no dedicated MDD RCT.","_p2":"t2"}
{"id":"p32","source":"pcm","target":"pn_tx_asd","type":"treats","sign":1,"quant":{"metric":"ABC-C total change","value":"-11.9 vs -5.2
(p=0.02)","unit":"points","assay":"RCT (adjunct to risperidone)","species":"human"},"selectivity":null,"condition":{"applies_when":"children, adjunct to
risperidone","route":"PO","dose_threshold":"up to 800 mg/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"single RCT
(n=40)","citations":[{"$citation":"C73"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Not endorsed by ASD guidelines/NMAs; single small trial.","_p2":"t2","_tier0":"secondary"}
{"id":"p33","source":"mito","target":"pn_tx_cabg","type":"treats","sign":1,"quant":{"metric":"postoperative cognitive z-score","value":"-0.46 vs -1.19 placebo
(p<0.001)","unit":"z-score","assay":"RCT","species":"human"},"selectivity":null,"condition":{"applies_when":"coronary bypass","route":"IV/PO","dose_threshold":"12 g
peri-op"},"via":null,"evidence":{"grade":"E1","species":"human","system":"3
RCTs","citations":[{"$citation":"C74"},{"$citation":"C75"},{"$citation":"C76"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],
"feedback":false,"blend_emergent":false,"notes":"Most consistent surgical-neuroprotection signal; no large confirmatory trial. Links via mitochondrial/membrane
neuroprotection.","_p2":"t2"}
{"id":"p34","source":"antithromb","target":"pn_tx_dvt","type":"treats","sign":1,"quant":{"metric":"RR post-thrombotic syndrome","value":"0.57 (95% CI
0.42-0.79)","unit":"risk ratio","assay":"RCT (adjunct to VKA)","species":"human"},"selectivity":null,"condition":{"applies_when":"severe/recurrent DVT with
VKA","route":"PO","dose_threshold":"9.6 g/day"},"via":null,"evidence":{"grade":"E6","species":"human","system":"RCT
(n=600)","citations":[],"inferred":true},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"DOWNGRADED
to E6/inferred: original adjunct-to-VKA DVT trial citation could not be verified in PubMed/Crossref. Link is now an inference from piracetam's documented antiplatelet
(GPIIb/IIIa-fibrinogen) and erythrocyte-deformability actions; no verifiable piracetam-specific DVT outcome source. Minor
tier.","_p2":"t2","_rev":[{"turn":"t4","field":"evidence.grade","from":"E1","to":"E6","applied":true,"reason":"The cited DVT trial could not be located in PubMed or
Crossref by ID or exact title, and no alternative real source was identifiable for a piracetam-specific DVT/post-thrombotic-syndrome outcome. Downgraded rather than
retained at E1.","citations":[]},{"turn":"t4","field":"evidence.inferred","from":false,"to":true,"applied":true,"reason":"With no verifiable primary source, the
antithrombotic->DVT-benefit link is retained only as an inferred mechanistic extension of the documented hemorheologic/antiplatelet
actions.","citations":[]},{"turn":"t4","field":"evidence.citations","from":[{"id":null,"title":"The Treatment of Severe or Recurrent Deep Venous Thrombosis. Beneficial
Effect of the Co-Administration of Antiplatelet Agents With or Without Rheological Effects, and Anticoagulants","year":1995}],"to":[],"applied":true,"reason":"Citation
unverifiable; removed. E6/inferred edge is valid with empty citations because notes explain the basis.","citations":[]},{"turn":"t4","field":"notes","from":"Benefit shown
for piracetam+buflomedil subgroup; Cochrane rated very low certainty.","to":"DOWNGRADED to E6/inferred: original adjunct-to-VKA DVT trial citation could not be verified
in PubMed/Crossref. Link is now an inference from piracetam's documented antiplatelet (GPIIb/IIIa-fibrinogen) and erythrocyte-deformability actions; no verifiable
piracetam-specific DVT outcome source. Minor tier.","applied":true,"reason":null,"citations":[]}],"_tier0":"secondary"}
{"id":"p35","source":"antithromb","target":"pn_tx_raynaud","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"Raynaud's
phenomenon","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"uncontrolled/review of platelet
data","citations":[{"$citation":"C77"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Normalized platelet aggregation with clinical improvement; no RCT.","_p2":"t2"}
{"id":"p36","source":"neuropl","target":"pn_tx_etoh","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"alcohol withdrawal / organic
mental disorder","route":"PO","dose_threshold":"up to 24
g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs","citations":[{"$citation":"C78"},{"$citation":"C79"}],"inferred":false},"tier":"minor","sali
ence":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Comparable to chlormethiazole (inferior for sleep); high-dose modestly >
placebo in organic mental disorder.","_p2":"t2"}
{"id":"p37","source":"pcm","target":"pn_tx_ds","type":"treats","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"Down syndrome
children","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"human","system":"crossover RCT
(n=18)","citations":[{"$citation":"C62"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Definitive NEGATIVE for cognition; harmful stimulatory AEs (see p26).","_p2":"t2","_tier0":"secondary"}
{"id":"p38","source":"cog","target":"pn_tx_ect","type":"treats","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"ECT
course","route":"PO","dose_threshold":"4.8-7.2 g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs +
SR","citations":[{"$citation":"C80"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes
":"Mixed/mostly negative; one small RCT positive for short-term memory, overall very low quality.","_p2":"t2"}
{"id":"p39","source":"pcm","target":"pn_ae_chorea","type":"worsens","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"Huntington's
chorea","route":"IV","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"small double-blind study
(n=6)","citations":[{"$citation":"C81"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Paradoxical worsening of chorea - opposite of its antimyoclonic benefit; movement-disorder specificity.","_p2":"t2"}
{"id":"p40","source":"pcm","target":"pn_ae_confusion","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"temporal lobe
epilepsy, per infusion","route":"IV","dose_threshold":"4 g"},"via":null,"evidence":{"grade":"E2","species":"human","system":"single case
report","citations":[{"$citation":"C82"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Single case; paradoxical sedation pole, proposed GABAergic mechanism.","_p2":"t2"}
{"id":"p41","source":"pcm","target":"pn_ae_halluc","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"high-dose
misuse","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E0","species":"human","system":"internet/forum/anecdotal misuse
reports","citations":[{"$citation":"C83"}],"inferred":true},"tier":"minor","salience":0.1,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Graded E0: only anecdotal/forum sources; no controlled or pharmacovigilance confirmation.","_p2":"t2"}
{"id":"p42","source":"pcm","target":"pn_ae_hemtox","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"high-dose with other
antimyoclonics","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"open-label myoclonus
study","citations":[{"$citation":"C24"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Hematological abnormalities in >=2 patients on large-dose combination therapy; otherwise organ toxicity not established.","_p2":"t2"}
{"id":"p43","source":"pcm","target":"pn_a7nachr","type":"binds","sign":0,"quant":{"metric":"alpha7 current
potentiation","value":"none","unit":"qualitative","assay":"Xenopus oocyte
electrophysiology","species":"recombinant"},"selectivity":{"fold":null,"vs":"nefiracetam","note":"nefiracetam potentiates; piracetam
inactive"},"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"recombinant","system":"oocyte
expression","citations":[{"$citation":"C84"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Documented NEGATIVE off-target screen - distinguishes piracetam from nefiracetam.","_p2":"t2"}
{"id":"p44","source":"pcm","target":"pn_tx_opm","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"pediatric
opsoclonus-myoclonus","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"controlled pilot study
(children)","citations":[{"$citation":"C85"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Benefit chiefly for the myoclonic component; shares the cortical-myoclonus mechanism (tx_myo). Small pilot.","_p2":"t3"}
{"id":"p45","source":"pcm","target":"pn_tx_ataxia","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"autosomal dominant cerebellar
ataxia","route":"IV","dose_threshold":"high-dose infusion"},"via":null,"evidence":{"grade":"E2","species":"human","system":"uncontrolled clinical
observation","citations":[{"$citation":"C86"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Improved gait ataxia/disability; no control group, so E2 ceiling. Distinct movement-disorder indication from myoclonus.","_p2":"t3"}
{"id":"p46","source":"pcm","target":"pn_tx_akathisia","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"antipsychotic-induced
akathisia","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"single case
report","citations":[{"$citation":"C69"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Fills the turn-2 akathisia/EPS audit gap; anecdotal single case, mechanism unknown.","_p2":"t3"}
{"id":"p47","source":"pcm","target":"pn_abeta_mem","type":"ameliorates","sign":-1,"quant":{"metric":"Abeta29-42 membrane destabilization","value":"concentration-dependent
decrease","unit":"qualitative","assay":"fluorescence; 31P and 2H NMR of model membranes","species":"model lipid"},"selectivity":null,"condition":{"applies_when":"presence
of Abeta C-terminal fragment","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"model lipid/in vitro","system":"liposomes/model
membranes","citations":[{"$citation":"C87"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Extends the membrane-phospholipid mechanism (e6/plipid, memflu) to a specific AD insult; supports preferential action in diseased membranes.","_p2":"t3"}
{"id":"p48","source":"pn_abeta_mem","target":"hipp","type":"worsens","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"Alzheimer
pathology","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"model lipid/in vitro","system":"model
membranes","citations":[{"$citation":"C87"}],"inferred":false},"tier":"secondary","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Abeta membrane destabilization injures neuronal membranes; piracetam counteracts it (p47), a membrane-protective neuroprotection
route.","_p2":"t3","_tier0":"minor"}
{"id":"p49","source":"pcm","target":"pn_anticonv_stress","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"electroshock stress
model","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"electroshock stress
paradigm","citations":[{"$citation":"C88"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Reduced fighting, tonic convulsions and mortality; weak, old, non-specific antistress signal (comparator study with ginseng). Piracetam arm only is
counted.","_p2":"t3"}
{"id":"p50","source":"pcm","target":"pn_tx_eps","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"neuroleptic-induced
EPS","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"human","system":"double-blind placebo-controlled crossover
trial","citations":[{"$citation":"C89"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Randomized crossover confirms benefit in neuroleptic-induced EPS; strongest human support in the movement-disorder (TD/akathisia/EPS) cluster.","_p2":"t6"}
{"id":"p51","source":"pcm","target":"pn_cpp","type":"worsens","sign":1,"quant":null,"selectivity":{"fold":null,"vs":"piracetam alone (no CPP)","note":"potentiation
specific to heroin-paired reward"},"condition":{"applies_when":"co-exposure with
heroin","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"conditioned place
preference","citations":[{"$citation":"C90"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Enhanced heroin reward/CPP while itself non-rewarding; a paradoxical pro-reward signal. Same study showed piracetam protected neurons from heroin-induced
apoptosis (neuroprotection dissociated from the reward effect).","_p2":"t6"}
{"id":"p52","source":"pcm","target":"pn_bed","type":"ameliorates","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"rat binge-eating
model","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"binge-eating disorder
model","citations":[{"$citation":"C91"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Reduced binge eating and weight gain with region-specific neurotransmitter regulation; motivational phenotype opposite in valence to the pro-reward CPP effect
(p51).","_p2":"t6"}
{"id":"p53","source":"pcm","target":"pn_vegf","type":"expression_down","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"rat binge-eating
model","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"binge-eating disorder
model","citations":[{"$citation":"C91"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Brain-region-specific VEGF decrease; single study, significance uncertain.","_p2":"t6"}
{"id":"p54","source":"pcm","target":"cog","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"scopolamine-impaired working
memory","route":"PO","dose_threshold":"chronic"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"delayed match-to-position working
memory","citations":[{"$citation":"C92"}],"inferred":false},"tier":"secondary","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"First demonstration of chronic piracetam reversing scopolamine-induced working-memory deficit AND reducing repetitive/perseverative errors - touches the
turn-2 compulsivity/perseveration gap. Converges with the anti-cholinergic-amnesia branch.","_p2":"t6"}
{"id":"p55","source":"pcm","target":"pn_mono_uptake","type":"transporter_inhibition","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"in vitro, aging
comparison","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"cortical/striatal
synaptosomes","citations":[{"$citation":"C93"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Direct ex vivo test of DA/NA/5-HT uptake; logged sign 0 because the excerpt does not report direction/magnitude. Partially corrects the earlier 'no direct
transporter assay' negative.","_p2":"t6"}
## GRAPH2 overflow
{"nodes":[{"id":"sirt1","label":"SIRT-1","layer":5,"kind":"enzyme","primary_id":"UniProt:Q96EB6","xrefs":{"HGNC":"SIRT1"},"identity_status":"tentative","tier":"minor","me
chanism_confidence":"low","notes":"Intermediate in proposed AMPK/SIRT-1/Nrf-2 axis; collapsed into edge e37."},{"id":"nmdar_up","label":"NMDA receptor density
up-regulation","layer":6,"kind":"gene","primary_id":null,"xrefs":{"HGNC":"GRIN1"},"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes":"~20%
increased NMDA receptor density and normalized L-glutamate affinity in aged brain after chronic dosing; indirect, aged animals only."},{"id":"mptp","label":"Mitochondrial
permeability transition pore","layer":3,"kind":"transducer","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes
":"mPTP-opening inhibition by piracetam (Ca2+/atractyloside-induced), similar to cyclosporine; collapsed into e17."},{"id":"astro_gs","label":"Astrocyte glutamine
synthetase / EAAT normalization","layer":8,"kind":"cell_tissue","primary_id":"CL:0000127","xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence"
:"low","notes":"Long-term piracetam up-regulates glutamine synthetase AND the transcription factor NFIA, increasing the proportion of astrocytes co-expressing both, and
up-regulates EAAT, normalizing abnormal astrocyte heterogeneity in audiogenic-seizure-prone dentate gyrus.","_rev":[{"turn":"t2","field":"notes","from":"Long-term
piracetam up-regulates GS and normalizes GFAP/ALDH1L1/EAAT1-2 in epileptic rat dentate gyrus.","to":"Long-term piracetam up-regulates glutamine synthetase AND the
transcription factor NFIA, increasing the proportion of astrocytes co-expressing both, and up-regulates EAAT, normalizing abnormal astrocyte heterogeneity in
audiogenic-seizure-prone dentate gyrus.","applied":true,"reason":"Add the NFIA transcription-factor and astrocyte-heterogeneity findings from the 2025 primary
study.","citations":[{"$citation":"C40"}]}]},{"id":"tx_dyslexia","label":"Developmental dyslexia (reading
speed)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Modest,
task-specific improvement in reading speed/written language across RCTs; not a major licensed indication."},{"id":"tx_stroke","label":"Acute ischemic stroke
(inconclusive)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Coch
rane: no conclusive benefit or harm; approved in some countries (e.g., India)."},{"id":"ae_weight","label":"Weight gain / dizziness /
drowsiness","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes":"Additional
reported adverse effects; generally mild."}],"edges":[{"id":"eo1","source":"plipid","target":"nmdar_up","type":"expression_up","sign":1,"quant":{"metric":"NMDA receptor
density","value":"+~20 (aged)","unit":"%","assay":"radioligand binding","species":"aged mouse/rat"},"selectivity":{"fold":null,"vs":"young","note":"aged animals
only"},"condition":{"applies_when":"aged brain; chronic dosing","route":"PO","dose_threshold":"300-500
mg/kg/day"},"via":null,"evidence":{"grade":"E3","species":"rodent","system":"aged
brain","citations":[{"$citation":"C36"},{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":"Indirect NMDA up-regulation contributing to cognition in aged
brain."},{"id":"eo2","source":"nmdar_up","target":"cog","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"aged
brain","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"aged rat
cognition","citations":[{"$citation":"C13"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":null},{"id":"eo3","source":"neuropl","target":"tx_stroke","type":"treats","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"acute ischemic
stroke","route":"IV","dose_threshold":"12 g then 12
g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs/Cochrane","citations":[{"$citation":"C37"}],"inferred":false},"tier":"minor","salience":0.2,"
collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"No conclusive benefit or
harm."},{"id":"eo4","source":"neuropl","target":"tx_dyslexia","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"developmental
dyslexia","route":"PO","dose_threshold":"~3.3
g/day"},"via":null,"evidence":{"grade":"E1","species":"human","system":"RCTs/review","citations":[{"$citation":"C38"},{"$citation":"C39"}],"inferred":false},"tier":"minor
","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Small effect size; reading speed/written
language."},{"id":"eo5","source":"pcm","target":"astro_gs","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"epilepsy model;
long-term","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"audiogenic-seizure-prone dentate
gyrus","citations":[{"$citation":"C40"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Astrocytic glutamine synthetase / EAAT
normalization."},{"id":"eo6","source":"pcm","target":"ae_weight","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route"
:null,"dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"human","system":"safety
reviews","citations":[{"$citation":"C34"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Weight gain, dizziness, drowsiness, headache."}]}
## GRAPH2 catalog_check
{"$graph1":"catalog_check"}
## GRAPH2 warnings
{"$graph1":"warnings"}
## GRAPH2 pass2
{"turns":[{"turn":"t2","name":"audit","article_id":"<id>","truncated":false,"summary":"Added an adrenal-steroid/MR-dependence branch
(adrenalectomy abolishes, MR/GR blockade abolishes the memory effect) — a major first-pass omission — plus BDNF/GAP43/PSD-95, GSK-3β and HMGB1/TLR4/NF-κB expression
branches.\n\nAdded off-targets with evidence: GABA-A ionophore (picrotoxin-sensitive Cl⁻ efflux/depolarization), functional GABA-B antagonism, GLUT1, purinergic
ectoenzymes, plus a documented-negative α7 nAChR screen.\n\nAdded monoamine turnover (conflicting acute-increase vs chronic-decrease as disjoint-condition edges),
prolactin, cortical 5-HT/anxiolysis, and dopaminergically-mediated CNS stimulation/aggression.\n\nAdded 11 clinical nodes (strongest: breath-holding spells, E1
meta-analysis; also schizophrenia/TD/autism augmentation, CABG, DVT, alcohol, negative Down-syndrome/ECT) and paradoxical/dose-dependent harms (pediatric stimulation,
chorea worsening, confusion, anecdotal hallucinations E0, hematologic).\n\nThree revisions downgrade/clarify HACU (conflicting Shih & Pugsley), SV2A (new structural
detail), and astrocyte GS/NFIA; no retractions were
warranted.","counts":{"add_nodes":35,"add_edges":43,"revise":3,"retract":0,"verdicts":0}},{"turn":"t3","name":"literature","article_id":"a5b6f5ea-ee78-4582-9a63-1a96c921d
cca","truncated":false,"summary":"Of 14 papers, 7 supported changes and 7 were rejected (5 acetamide/scaffold or unrelated-compound false positives, 1 comparator-only, 1
non-piracetam traditional medicine).\n\nStrengthened the primary myoclonus indication with the 1998 JNNP three-dose RCT (dose-dependent efficacy) added to e27.\n\nAdded
three new minor clinical nodes — pediatric opsoclonus-myoclonus (E2 pilot), ADCA gait ataxia (E2 uncontrolled), and akathisia (E2 case report) — the last two filling the
turn-2 EPS/akathisia audit gap, plus TD case-report support.\n\nExtended the membrane-fluidity mechanism with an E4 node showing piracetam counteracts Abeta-fragment
membrane destabilization (p47/p48), and reinforced the antioxidant branch (e38) with two independent E3 models.\n\nNo retractions; one weak non-specific
antistress/anticonvulsant animal signal added at minor tier with explicit
caveats.","counts":{"add_nodes":5,"add_edges":6,"revise":3,"retract":0,"verdicts":14}},{"turn":"t4","name":"finalize","article_id":"<id>",
"truncated":false,"summary":"Downgraded p34 (DVT) to E6/inferred with empty citations after its adjunct-to-VKA trial citation could not be verified in PubMed/Crossref; no
retractions were otherwise needed.\n\nRe-tiered to a readable core of 35 nodes / 40 edges: 19 primary edges tracing compound → AMPA/membrane-fluidity + adrenal-steroid/MR
paths → plasticity/cholinergic → cognition and myoclonus/breath-holding clinical endpoints.\n\n21 secondary edges cover off-targets (CaV2.2, GPIIb/IIIa),
hemorheology/antithrombotic and cholinergic branches, BDNF, Aβ-membrane protection, schizophrenia/CABG augmentation, and core adverse effects; all remaining edges fall to
minor.\n\nSix contradictions reconciled, chiefly by dose/route/species/model scoping: biphasic catecholamine turnover, anxiolysis vs activation, REM-sleep vs insomnia,
anticonvulsant vs withdrawal seizures, and myoclonus-benefit vs chorea-worsening.\n\nNo schema problems or unresolved carried-over revisions remained to
address.","counts":{"add_nodes":0,"add_edges":0,"revise":4,"retract":0,"verdicts":0,"retier":{"primary":19,"secondary":21,"changed":29,"unknown":0},"reconciled":6}},{"tur
n":"t6","name":"literature (round 2)","article_id":"<id>","truncated":false,"summary":"Of 10 papers, 6 supported changes and 4 were
rejected (3 multi-drug \"Cheung\" regimen OCD/hypochondriasis case reports where piracetam is not isolable, and 1 doping review; a TD review was also
non-primary).\n\nAdded the strongest movement-disorder evidence to date: a double-blind placebo-controlled crossover trial (PMID:6128331, E1) for neuroleptic-induced EPS
(pn_tx_eps, p50), raising the TD/akathisia cluster above anecdote.\n\nFilled the turn-2 reward/motivation gap with a paradoxical pro-reward signal — piracetam potentiates
heroin CPP while itself non-rewarding (pn_cpp, p51, E3) — plus an opposite-valence binge-eating attenuation with VEGF downregulation (p52/p53).\n\nAdded
working-memory/anti-perseveration support (scopolamine reversal, p54) touching the compulsivity gap, and a direct synaptosomal monoamine-uptake assay (p55, sign 0) that
partially corrects the earlier \"no direct transporter data\" negative.\n\nNo revisions or retractions of existing edges were warranted; two searched_not_found entries
document the corrected transporter negative and the non-isolable combination OCD
reports.","counts":{"add_nodes":5,"add_edges":6,"revise":0,"retract":0,"verdicts":10}}],"verdicts":[{"pmid":"9527146","used":true,"access":"excerpt_only","reason":"Three-
dose randomized double-blind crossover RCT in PME; E1, added as a citation to e27 and documents dose-dependent efficacy of the primary myoclonus
indication.","turn":"t3"},{"pmid":"35687099","used":false,"access":"excerpt_only","reason":"Synthetic cannabinoid CH-PIACA (indole-3-acetamide); not piracetam. Scaffold
false positive.","turn":"t3"},{"pmid":"11801811","used":true,"access":"excerpt_only","reason":"Controlled pilot of piracetam for pediatric opsoclonus-myoclonus; new minor
clinical node pn_tx_opm (p44), graded E2 as a small pilot.","turn":"t3"},{"pmid":"18315783","used":true,"access":"excerpt_only","reason":"Uncontrolled clinical
observation of high-dose IV piracetam improving gait ataxia in ADCA; new minor node pn_tx_ataxia (p45), E2
ceiling.","turn":"t3"},{"pmid":"31001898","used":true,"access":"excerpt_only","reason":"E3 rat L-methionine vascular-dementia study with a piracetam-alone arm; added as a
citation to the antioxidant branch (e38).","turn":"t3"},{"pmid":"6892267","used":true,"access":"excerpt_only","reason":"E3 mouse electroshock-stress study; piracetam
reduced convulsions/mortality/fighting. Weak, non-specific; new minor node pn_anticonv_stress
(p49).","turn":"t3"},{"pmid":"41489256","used":false,"access":"excerpt_only","reason":"Piracetam used only as a comparator for novel spirotriazoloquinazolines; results
are for other compounds and do not transfer.","turn":"t3"},{"pmid":"15521767","used":false,"access":"excerpt_only","reason":"Pulse-radiolysis chemistry of
methylthio-acetamide; unrelated to piracetam.","turn":"t3"},{"pmid":"12507755","used":true,"access":"excerpt_only","reason":"E4 biophysical study: piracetam
concentration-dependently inhibits Abeta C-terminal fragment membrane destabilization; new node pn_abeta_mem and edges p47/p48, extending the membrane-fluidity mechanism
to an AD insult.","turn":"t3"},{"pmid":"1376407","used":false,"access":"excerpt_only","reason":"Plant transgene silencing; 'indole-3-acetamide' is an auxin precursor, not
piracetam.","turn":"t3"},{"pmid":"15620194","used":false,"access":"title_only","reason":"Traditional-medicine King's Brain pills for MCI; no piracetam
content.","turn":"t3"},{"pmid":"11270931","used":true,"access":"excerpt_only","reason":"Human case report of piracetam improving tardive dyskinesia and akathisia; new
node pn_tx_akathisia (p46) and a supporting citation added to p29 (TD).","turn":"t3"},{"pmid":"23941044","used":false,"access":"title_only","reason":"Orexin-1 receptor
antagonist tetrahydroisoquinolines; unrelated to piracetam.","turn":"t3"},{"pmid":"22325038","used":true,"access":"excerpt_only","reason":"E3 rat organophosphate
(phosphamidon) study; piracetam attenuated memory deficit and oxidative stress; added as a citation to the antioxidant branch
(e38).","turn":"t3"},{"pmid":"29654794","used":true,"access":"excerpt_only","reason":"E3 rat BED study testing piracetam directly; new nodes pn_bed and pn_vegf with edges
p52 (binge-eating attenuation) and p53 (VEGF decrease).","turn":"t6"},{"pmid":"6128331","used":true,"access":"excerpt_only","reason":"Double-blind placebo-controlled
crossover trial of piracetam for neuroleptic-induced EPS; E1, new node pn_tx_eps and edge p50 - the strongest human evidence in the movement-disorder
cluster.","turn":"t6"},{"pmid":"42368238","used":false,"access":"excerpt_only","reason":"Multi-drug 'Cheung' regimen case report (dextromethorphan + CYP2D6 inhibition +
piracetam + L-glutamine) for contamination OCD; piracetam's contribution is not isolable from the combination, so no transferable
edge.","turn":"t6"},{"pmid":"42005166","used":false,"access":"excerpt_only","reason":"Case report of dextromethorphan + piracetam combination for hypochondriasis;
emergent combination effect, piracetam not isolated. Rejected.","turn":"t6"},{"pmid":"29625706","used":false,"access":"excerpt_only","reason":"Review of pharmaceutical
cognitive doping; not primary evidence and reports no new piracetam mechanism or
outcome.","turn":"t6"},{"pmid":"24310603","used":false,"access":"excerpt_only","reason":"Review of tardive dyskinesia therapeutics; reviews are not primary evidence and
the piracetam TD signal is already captured (p29).","turn":"t6"},{"pmid":"41783550","used":false,"access":"excerpt_only","reason":"Adolescent OCD case report using
dextromethorphan + piracetam + goldenseal; combination regimen, piracetam effect not isolable.
Rejected.","turn":"t6"},{"pmid":"25801591","used":true,"access":"excerpt_only","reason":"E3 rat study: piracetam potentiated heroin-induced CPP (new reward node pn_cpp,
edge p51) while itself non-rewarding and anti-apoptotic; fills the turn-2 reward/motivation
gap.","turn":"t6"},{"pmid":"9533177","used":true,"access":"excerpt_only","reason":"E3 rat delayed-match-to-position study; chronic piracetam reversed scopolamine-induced
working-memory deficit and perseverative errors; edge p54 (cognition/anti-perseveration).","turn":"t6"},{"pmid":"7835648","used":true,"access":"excerpt_only","reason":"E4
ex vivo direct test of synaptosomal DA/NA/5-HT uptake; new node pn_mono_uptake and edge p55 (sign 0, direction not in excerpt); partially corrects the earlier
no-direct-transporter-data negative.","turn":"t6"}],"searched_not_found":[{"topic":"Genome-wide transcriptomic signature","detail":"Searched for piracetam
microarray/RNA-seq and LINCS/CMap connectivity signatures; no genome-wide expression dataset was identified - only targeted protein/gene assays
exist.","turn":"t2"},{"topic":"Choline acetyltransferase (ChAT) modulation","detail":"Searched for piracetam effects on ChAT activity/expression; combined
piracetam+choline showed NO significant ChAT change - cholinergic action is at choline uptake/ACh utilization, not synthesis
enzyme.","turn":"t2"},{"topic":"Neurosteroidogenic enzymes / neurosteroids","detail":"Despite strong adrenal-steroid dependence, no data were found on piracetam
modulating 5-alpha-reductase, aromatase, P450scc, 3-alpha-HSD, or allopregnanolone/DHEA levels.","turn":"t2"},{"topic":"Monoamine receptor/transporter radioligand
panel","detail":"No PDSP/Eurofins-style binding panel found; no direct Ki at DA/5-HT/adrenergic/adenosine receptors or SERT/DAT/NET. Monoamine effects are inferred from
turnover/behavior only.","turn":"t2"},{"topic":"Thyroid hormone interaction","detail":"Searched for piracetam-levothyroxine/thyroid interaction; none identified, and
piracetam is absent from a comprehensive NEJM review of drugs affecting the thyroid.","turn":"t2"},{"topic":"Warfarin / anticoagulant interaction","detail":"No clinical
PK or outcome interaction documented; bleeding risk is only theoretical via antiplatelet activity. PASS trial (12 g/day) showed no excess bleeding vs
placebo.","turn":"t2"},{"topic":"ADHD and dyspraxia/DCD","detail":"No RCTs of piracetam for ADHD (only aniracetam preclinically) or for dyspraxia/developmental
coordination disorder were found; DCD intervention reviews do not mention piracetam.","turn":"t2"},{"topic":"Russian-language peptide-bioregulator
journals","detail":"Direct snippets from Bulletin of Experimental Biology and Medicine / Advances in Gerontology / Neuroscience and Behavioral Physiology were not
retrievable; Estonian (Rago) and Belarusian (Fedorovich) primary data were obtained as the closest Eastern-bloc
sources.","turn":"t2"},{"topic":"Acetamide/indole-acetamide scaffold false positives","detail":"PMID:35687099 (CH-PIACA synthetic cannabinoid), PMID:1376407 (petunia
indole-3-acetamide auxin), PMID:15521767 (methylthio-acetamide radiolysis), PMID:23941044 (orexin-1 tetrahydroisoquinolines) and PMID:15620194 (King's Brain pills) share
only lexical/scaffold terms and contain NO piracetam data; none support any edge.","turn":"t3"},{"topic":"Piracetam as comparator only","detail":"PMID:41489256
(spirotriazoloquinazolines) used piracetam solely as an anti-anxiety/cognition reference drug; the reported effects belong to the novel compounds, so no transferable
piracetam result (per class/member rule).","turn":"t3"},{"topic":"Controlled trial for cerebellar ataxia","detail":"Only uncontrolled clinical observation (PMID:18315783)
was found for piracetam in ADCA; no randomized or placebo-controlled ataxia trial located, hence E2 ceiling.","turn":"t3"},{"topic":"Direct monoamine transporter assay
(prior negative corrected)","detail":"The turn-2 searched_not_found entry 'no direct Ki at DA/5-HT/adrenergic transporters; monoamine effects inferred only' is partially
corrected by PMID:7835648, which directly measured synaptosomal DA/NA/5-HT uptake with piracetam; however the quantitative direction remains unavailable from the excerpt,
so no sign could be assigned.","turn":"t6"},{"topic":"Piracetam-isolable effect in combination OCD/hypochondriasis case reports","detail":"PMID:42368238, PMID:42005166
and PMID:41783550 report the multi-component 'Cheung' glutamatergic regimen (dextromethorphan + CYP2D6 inhibitor + piracetam +/- L-glutamine); no design isolates a
piracetam-specific effect, so none supports a piracetam edge despite addressing the psychiatric-augmentation audit
gap.","turn":"t6"}],"conflicts":[],"unresolved":[],"reconciled":[{"edges":["p19","p20"],"resolution":"Opposite signs on catecholamine turnover are real biphasic effects,
already disjoint by condition.applies_when: p19 (acute high-dose IP, 600-5000 mg/kg) ACCELERATES DA/NE turnover with unchanged content (neuroleptic-like); p20 (chronic
oral) LOWERS monoamine content/metabolites. Both retained at minor tier; no sign change needed.","turn":"t4"},{"edges":["p22","p23","e42"],"resolution":"Preclinical
anxiolysis (p22/p23: reduced cortical 5-HT turnover, chlordiazepoxide-like social-interaction effect at ~100 mg/kg in rats, E3) versus human neuropsychiatric activation
(e42: anxiety/insomnia/agitation, E1) are separated by species and dose: the anxiolytic signal is animal/moderate-dose, the activation signal is human/higher-dose. Both
retained; no contradiction once scoped. pn_anxiolytic branch kept minor.","turn":"t4"},{"edges":["p21","p22"],"resolution":"Dose-dependent biphasia on behavior: moderate
doses give an anxiolytic/calming profile (p22) while high doses produce dopaminergically-mediated CNS stimulation/aggression (p21, blocked by haloperidol/pimozide).
Scoped by dose_threshold; both minor.","turn":"t4"},{"edges":["p27","e42"],"resolution":"Sleep effects reconciled by dose/species: p27 (cat, ~300 mg/kg) INCREASES
paradoxical (REM) sleep on an inverted-U, higher doses reducing it; human reports list insomnia as an activation AE (within e42). Separated by species and dose; both
minor.","turn":"t4"},{"edges":["p49","e44"],"resolution":"Seizure-direction conflict scoped by condition: p49 (mouse electroshock-stress model) shows reduced tonic
convulsions/mortality, whereas e44 captures withdrawal-emergent myoclonus/seizures on abrupt discontinuation. Distinct states (acute protection vs withdrawal rebound);
both retained at minor, no sign change.","turn":"t4"},{"edges":["e27","p39"],"resolution":"Movement-disorder specificity reconciled: piracetam improves cortical myoclonus
(e27, E1) but paradoxically worsened chorea in Huntington's disease (p39, E2). Different hyperkinetic substrates, not a true contradiction; e27 primary, p39 minor with
explicit caveat.","turn":"t4"}]}
## GRAPH2 akathisia
{"$rawRecord":true}
## Historical v2 selections — challenge, not ground truth
{"id":"pira","st":{"acute":{"anti":[],"pro":[{"s":"mech","i":1,"prov":"direct","why":"rats: 'potentiated haloperidol-induced catalepsy', raised HVA/DOPAC - worsens
D2-blockade motor effects"},{"s":"inv","i":3,"prov":"direct","why":"1000 mg/kg i.p. 'increased haloperidol-induced catalepsy' - 'potential to potentiate' D2-blockade
motor effects"},{"s":"acute","i":1,"prov":"direct","why":"misuser/PV reports: agitation, insomnia, 'restlessness' listed as adverse effects (not formal
akathisia)"}],"ten":"i:0: listed among agents 'investigated' for acute akathisia with no primary trial data - no direction
assignable"},"tardive":{"anti":[{"s":"tardive","i":0,"prov":"direct","why":"crossover RCT: 'improvement in ESRS tardive dyskinesia and tardive parkinsonism subscales' and
CGI"},{"s":"inv","i":1,"prov":"direct","why":"same RCT: ESRS tardive parkinsonism 'fell 8.7 points' vs 0.6 placebo
(p=.001)"},{"s":"mech","i":4,"prov":"inferred","why":"OGD: 'could, in principle, counter the excitotoxic/glutamatergic component implicated in TD'"}],"pro":[],"ten":"same
trial splits: crossover anti (i:0) vs Cochrane first-phase null (i:1); AMPA-potentiating mech (i:0) cuts against one-way
benefit"},"withdrawal":{"anti":[],"pro":[],"ten":null},"chronic_persistent":{"anti":[],"pro":[],"ten":null}},"par":"Net EPS direction unresolved:
AMPA-potentiating/glutamatergic arm is TD-implicated while antioxidant/OGD arm counters it. Cross-record: Crocin/MOTS-C/PQQ siblings share the NRF2/HO-1 axis shown to
attenuate haloperidol VCMs - supports the protective arm."}
## Complete citation dictionary
C1: {"id":null,"title":"Double-Blind, Placebo-Controlled, Pharmacokinetic and -Dynamic Studies With 2 New Formulations of Piracetam (Infusion and Sirup) Under Hypoxia in
Man","year":1995}
C2: {"id":null,"title":"Development of a Simple Chromatographic Method for the Determination of Piracetam in Human Plasma and Its Pharmacokinetic Evaluation","year":2014}
C3: {"id":null,"title":"Piracetam and Piracetam-Like Drugs: From Basic Science to Novel Clinical Applications to CNS Disorders","year":2010}
C4: {"id":null,"title":"Chromatographic Separation of Piracetam and Its Metabolite in a Mixture of Microsomal Preparations, Followed by an MS/MS Analysis","year":2013}
C5: {"id":null,"title":"Piracetam Defines a New Binding Site for Allosteric Modulators of Alpha-Amino-3-Hydroxy-5-Methyl-4-Isoxazole-Propionic Acid (AMPA)
Receptors","year":2010}
C6: {"id":null,"title":"Nootropic Drugs Positively Modulate Alpha-Amino-3-Hydroxy-5-Methyl-4-Isoxazolepropionic Acid-Sensitive Glutamate Receptors in Neuronal
Cultures","year":1992}
C7: {"id":null,"title":"Piracetam-Induced Changes to Membrane Physical Properties. A Combined Approach by 31P Nuclear Magnetic Resonance and Conformational
Analysis","year":1995}
C8: {"id":null,"title":"Effects of Piracetam on Membrane Fluidity in the Aged Mouse, Rat, and Human Brain","year":1997}
C9: {"id":null,"title":"A Novel CaV2.2 Channel Inhibition by Piracetam in Peripheral and Central Neurons","year":2012}
C10: {"id":null,"title":"Enhanced Neuroplasticity by the Metabolic Enhancer Piracetam Associated with Improved Mitochondrial Dynamics and Altered Permeability Transition
Pore Function","year":2016}
C11: {"id":null,"title":"Selective Suppression of the Slow-Inactivating Potassium Currents by Nootropics in Molluscan Neurons","year":2002}
C12: {"id":null,"title":"Inhibitory Effect of Piracetam on Platelet-Rich Thrombus Formation in an Animal Model","year":1998}
C13: {"id":null,"title":"Piracetam Improves Cognitive Performance by Restoring Neurochemical Deficits of the Aged Rat Brain","year":1999}
C14: {"id":null,"title":"Clinical Efficacy of Piracetam in Cognitive Impairment: A Meta-Analysis","year":2002}
C15: {"id":null,"title":"Piracetam for Dementia or Cognitive Impairment","year":2001}
C16: {"id":null,"title":"Cognitive Effects of Piracetam in Adults With Memory Impairment: A Systematic Review and Meta-Analysis","year":2024}
C17: {"id":null,"title":"Piracetam Reverses Hippocampal Membrane Alterations in Alzheimer's Disease","year":2000}
C18: {"id":null,"title":"Improved Mitochondrial Function in Brain Aging and Alzheimer Disease - The New Mechanism of Action of the Old Metabolic Enhancer
Piracetam","year":2010}
C19: {"id":null,"title":"Piracetam Elevates Muscarinic Cholinergic Receptor Density in the Frontal Cortex of Aged but Not of Young Mice","year":1988}
C20: {"id":null,"title":"Age-Related Deficits of Central Muscarinic Cholinergic Receptor Function in the Mouse: Partial Restoration by Chronic Piracetam
Treatment","year":1992}
C21: {"id":null,"title":"Profound Effects of Combining Choline and Piracetam on Memory Enhancement and Cholinergic Function in Aged Rats","year":1981}
C22: {"id":null,"title":"Effect of Oxiracetam and Piracetam on Central Cholinergic Mechanisms and Active-Avoidance Acquisition","year":1986}
C23: {"id":null,"title":"Effectiveness of piracetam in cortical myoclonus","year":1993}
C24: {"id":null,"title":"Clinical Trial of Piracetam in Patients With Myoclonus: Nationwide Multiinstitution Study in Japan. The Myoclonus/Piracetam Study Group","year":1996}
C25: {"id":null,"title":"Long-term Efficacy and Safety of Piracetam in the Treatment of Progressive Myoclonus Epilepsy","year":2001}
C26: {"id":null,"title":"Use of Piracetam Improves Sickle Cell Deformability in Vitro and in Vivo","year":1987}
C27: {"id":null,"title":"Piracetam: Novelty in a Unique Mode of Action","year":1999}
C28: {"id":null,"title":"Piracetam for Reducing the Incidence of Painful Sickle Cell Disease Crises","year":2016}
C29: {"id":null,"title":"Piracetam attenuates oxidative stress and inflammation-induced neuronal cell death in rats with vascular dementia potentially via the activation
of the AMPK/SIRT-1/Nrf-2 signaling pathway","year":2025}
C30: {"id":null,"title":"New Therapeutic Activity of Metabolic Enhancer Piracetam in Treatment of Neurodegenerative Disease: Participation of Caspase Independent Death
Factors, Oxidative Stress, Inflammatory Responses and Apoptosis","year":2018}
C31: {"id":null,"title":"Piracetam for Aphasia in Post-stroke Patients: A Systematic Review and Meta-analysis of Randomized Controlled Trials","year":2016}
C32: {"id":null,"title":"Comparison of the Effectiveness of Intravenous Piracetam and Intravenous Dimenhydrinate in the Treatment of Acute Peripheral Vertigo in the
Emergency Department","year":2013}
C33: {"id":null,"title":"Comparison of the Therapeutic Efficacy of Intravenous Dimenhydrinate and Intravenous Piracetam in Patients With Vertigo: A Randomised Clinical
Trial","year":2015}
C34: {"id":null,"title":"Benefits and Harms of 'Smart Drugs' (Nootropics) in Healthy Individuals","year":2022}
C35: {"id":null,"title":"Advances in Management of Movement Disorders in Children","year":2016}
C36: {"id":null,"title":"Effects of Piracetam on N-Methyl-D-Aspartate Receptor Properties in the Aged Mouse Brain","year":1993}
C37: {"id":null,"title":"Piracetam for Acute Ischaemic Stroke","year":2000}
C38: {"id":null,"title":"Piracetam in Developmental Reading Disorders: A Review","year":1994}
C39: {"id":null,"title":"Piracetam and Dyslexia: Effects on Reading Tests","year":1987}
C40: {"id":null,"title":"Abnormal Astrocyte Heterogeneity in the Dentate Gyrus of Rats Prone to Audiogenic Seizures Can Be Corrected by the Nootropic Drug
Piracetam","year":2025}
C41: {"id":null,"title":"Structures of native SV2A reveal the binding mode for tetanus neurotoxin and anti-epileptic racetams","year":2025}
C42: {"id":null,"title":"Structural basis for antiepileptic drugs and botulinum neurotoxin recognition of SV2A","year":2024}
C43: {"id":null,"title":"The Effects of Various Cognition-Enhancing Drugs on in Vitro Rat Hippocampal Synaptosomal Sodium Dependent High Affinity Choline Uptake","year":1985}
C44: {"id":"PMID:9527146","title":"Piracetam relieves symptoms in progressive myoclonus epilepsy: a multicentre, randomised, double blind, crossover study comparing the
efficacy and safety of three dosages of oral piracetam with placebo","year":1998}
C45: {"id":"PMID:31001898","title":"Neuroprotective effects of zafirlukast, piracetam and their combination on L-Methionine-induced vascular dementia in rats","year":2019}
C46: {"id":"PMID:22325038","title":"Effect of piracetam and vitamin E on phosphamidon-induced impairment of memory and oxidative stress in rats","year":2013}
C47: {"id":null,"title":"Piracetam Facilitates Long-Term Memory for a Passive Avoidance Task in Chicks Through a Mechanism That Requires a Brain Corticosteroid
Action","year":1998}
C48: {"id":null,"title":"Aldosterone Receptors Are Involved in the Mediation of the Memory-Enhancing Effects of Piracetam","year":1990}
C49: {"id":null,"title":"Involvement of a Steroidal Component in the Mechanism of Action of Piracetam-Like Nootropics","year":1990}
C50: {"id":null,"title":"Blockade of the Nootropic Action of Piracetam-Like Nootropics by Adrenalectomy: An Effect of Dosage?","year":1989}
C51: {"id":null,"title":"Cell-Adhesion Molecules, Glucocorticoids and Long-Term-Memory Formation","year":1995}
C52: {"id":null,"title":"Piracetam Prevents Memory Deficit Induced by Postnatal Propofol Exposure in Mice","year":2016}
C53: {"id":null,"title":"Piracetam Induces Plasma Membrane Depolarization in Rat Brain Synaptosomes","year":2013}
C54: {"id":null,"title":"Piracetam and Aniracetam Antagonism of Centrally Active Drug-Induced Antinociception","year":1996}
C55: {"id":null,"title":"Piracetam and TRH Analogues Antagonise Inhibition by Barbiturates, Diazepam, Melatonin and Galanin of Human Erythrocyte D-Glucose
Transport","year":2004}
C56: {"id":null,"title":"Effects of Piracetam on Brain Monoamine Metabolism and Serum Prolactin Levels in the Rat","year":1979}
C57: {"id":null,"title":"Effects of Piracetam on the Central Dopaminergic Transmission","year":1981}
C58: {"id":null,"title":"Effects of Piracetam on Retention and Biogenic Amine Turnover in Albino Rats","year":1992}
C59: {"id":null,"title":"Dopaminergic Involvement in the Effects of Piracetam on Foot Shock Induced Aggression in Mice","year":1993}
C60: {"id":null,"title":"Evidence That Piracetam Has an Anxiolytic Action","year":1979}
C61: {"id":null,"title":"Piracetam Prevents Scopolamine-Induced Memory Impairment and Decrease of NTPDase, 5'-Nucleotidase and Adenosine Deaminase Activities","year":2013}
C62: {"id":null,"title":"Piracetam Therapy Does Not Enhance Cognitive Functioning in Children With Down Syndrome","year":2001}
C63: {"id":null,"title":"Influence of Vincamine and Piracetam on Sleep--Waking Pattern of the Cat","year":1978}
C64: {"id":null,"title":"Efficacy of piracetam in children with breath-holding spells: a systematic review and meta-analysis","year":2024}
C65: {"id":null,"title":"Clinical Efficacy of Piracetam in Treatment of Breath-Holding Spells","year":1998}
C66: {"id":null,"title":"Double-Blind, Placebo-Controlled Trial on the Effect of Piracetam on Breath-Holding Spells","year":2012}
C67: {"id":null,"title":"Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled Crossover
Study","year":2007}
C68: {"id":null,"title":"Miscellaneous Treatments for Antipsychotic-Induced Tardive Dyskinesia","year":2018}
C69: {"id":"PMID:11270931","title":"Piracetam in the treatment of tardive dyskinesia and akathisia: a case report","year":2001}
C70: {"id":null,"title":"Augmentation of Glutamatergic Modulators for Schizophrenia: A Network Meta-Analysis","year":2025}
C71: {"id":null,"title":"Piracetam in the Treatment of Schizophrenia: Implications for the Glutamate Hypothesis of Schizophrenia","year":1999}
C72: {"id":null,"title":"Biological Correlates of Piracetam Clinical Effects in Psychotic Patients","year":1979}
C73: {"id":null,"title":"A Double-Blind Placebo Controlled Trial of Piracetam Added to Risperidone in Patients With Autistic Disorder","year":2008}
C74: {"id":null,"title":"Effect of Piracetam on Cognitive Performance in Patients Undergoing Bypass Surgery","year":2003}
C75: {"id":null,"title":"Piracetam Prevents Cognitive Decline in Coronary Artery Bypass: A Randomized Trial Versus Placebo","year":2006}
C76: {"id":null,"title":"Cerebroprotective Effect of Piracetam in Patients Undergoing Coronary Bypass Burgery","year":2008}
C77: {"id":null,"title":"Piracetam and Platelets--a Review of Laboratory and Clinical Data","year":1999}
C78: {"id":null,"title":"Piracetam and Chlormethiazole in Acute Alcohol Withdrawal: A Controlled Clinical Trial","year":1978}
C79: {"id":null,"title":"High Versus Low-Dose Piracetam in Alcohol Organic Mental Disorder: A Placebo Controlled Study","year":1990}
C80: {"id":null,"title":"Pharmacological interventions to diminish cognitive side effects of electroconvulsive therapy: A systematic review and meta-analysis","year":2022}
C81: {"id":null,"title":"Effect of Piracetam in Huntington's Chorea","year":1984}
C82: {"id":null,"title":"Piracetam Causes Confusion in a Patient with Temporal Lobe Epilepsy","year":1985}
C83: {"id":null,"title":"The Diffusion of Performance and Image-Enhancing Drugs (PIEDs) on the Internet: The Abuse of the Cognitive Enhancer Piracetam","year":2014}
C84: {"id":null,"title":"Nefiracetam Facilitates Hippocampal Neurotransmission by a Mechanism Independent of the Piracetam and Aniracetam Action","year":2000}
C85: {"id":"PMID:11801811","title":"Controlled pilot study of piracetam for pediatric opsoclonus-myoclonus","year":2001}
C86: {"id":"PMID:18315783","title":"The effect of piracetam on ataxia: clinical observations in a group of autosomal dominant cerebellar ataxia patients","year":2008}
C87: {"id":"PMID:12507755","title":"Piracetam inhibits the lipid-destabilising effect of the amyloid peptide Abeta C-terminal fragment","year":2003}
C88: {"id":"PMID:6892267","title":"Antistress and antifatigue properties of Panax ginseng: comparison with piracetam","year":1982}
C89: {"id":"PMID:6128331","title":"Effect of piracetam on extrapyramidal side effects induced by neuroleptic drugs","year":1982}
C90: {"id":"PMID:25801591","title":"The effects of piracetam on heroin-induced CPP and neuronal apoptosis in rats","year":2015}
C91: {"id":"PMID:29654794","title":"Piracetam attenuates binge eating disorder related symptoms in rats","year":2018}
C92: {"id":"PMID:9533177","title":"Effects of piracetam on the performance of rats in a delayed match-to-position task","year":1998}
C93: {"id":"PMID:7835648","title":"Biogenic monoamine uptake by rat brain synaptosomes during aging. Effects of nootropic drugs","year":1994}
C94: {"id":"PMID:10647977","title":"Managing Antipsychotic-Induced Acute and Chronic Akathisia","year":2000}
C95: {"id":"PMID:1968470","title":"The Pharmacologic Treatment of Neuroleptic-Induced Akathisia","year":1990}
C96: {"id":"PMID:38869177","title":"Comparative Efficacy and Acceptability of Treatment Strategies for Antipsychotic-Induced Akathisia: A Systematic Review and Network
Meta-Analysis","year":2026}
C97: {"id":null,"title":"Presence of Piracetam in Cognitive Enhancement Dietary Supplements","year":2020}
C98: {"id":"PMID:17685739","title":"Efficacy of Piracetam in the Treatment of Tardive Dyskinesia in Schizophrenic Patients: A Randomized, Double-Blind, Placebo-Controlled
Crossover Study","year":2007}
C99: {"id":null,"title":"Miscellaneous treatments for antipsychotic-induced tardive dyskinesia","year":2018}
C100: {"id":"PMID:20166767","title":"Piracetam and Piracetam-Like Drugs: From Basic Science to Novel Clinical Applications to CNS Disorders","year":2010}
C101: {"id":"PMID:9734544","title":"Markers of Glutamatergic Neurotransmission and Oxidative Stress Associated With Tardive Dyskinesia","year":1998}
C102: {"id":"PMID:6276786","title":"Effects of Piracetam on the Central Dopaminergic Transmission","year":1981}
C103: {"id":"PMID:29551729","title":"New Therapeutic Activity of Metabolic Enhancer Piracetam in Treatment of Neurodegenerative Disease","year":2018}
C104: {"id":"PMID:9037245","title":"Effects of Piracetam on Membrane Fluidity in the Aged Mouse, Rat, and Human Brain","year":1997}
C105: {"id":"PMID:24570112","title":"Piracetam Ameliorated Oxygen and Glucose Deprivation-Induced Injury in Rat Cortical Neurons via Inhibition of Oxidative Stress,
Excitatory Amino Acids Release and P53/Bax","year":2014}
C106: {"id":null,"title":"CHRM2 and GRIN2A polymorphisms in tardive dyskinesia and cognitive impairments in Chinese Han schizophrenia","year":2026}
C107: {"id":"PMID:32444336","title":"Iron Homeostasis Alterations and Risk for Akathisia in Patients Treated With Antipsychotics: A Systematic Review and Meta-Analysis of
Cross-Sectional Studies","year":2020}
C108: {"id":"PMID:10760378","title":"Serum Iron and Ferritin in Acute Neuroleptic Akathisia","year":2000}
C109: {"id":"PMID:12650948","title":"Serum Iron Levels in Schizophrenic Patients With or Without Akathisia","year":2003}
C110: {"id":"PMID:42349828","title":"The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis","year":2026}
C111: {"id":null,"title":"Decreased N-acetylaspartate plus N-acetyl-aspartyl-glutamate levels in the caudate of schizophrenia patients with tardive dyskinesia","year":2026}
C112: {"id":"PMID:7972345","title":"Akathisia: A Comprehensive Review and Treatment Summary","year":1994}
C113: {"id":null,"title":"Drug-Induced Dyskinesia, Part 2: Treatment of Tardive Dyskinesia","year":2016}
END OF COMPLETE REVIEW INPUT
