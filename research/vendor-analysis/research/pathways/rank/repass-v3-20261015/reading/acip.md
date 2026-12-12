# COMPLETE REVIEW: acip — Acipimox
inputSha256: cbd917633352a98ce23b1e5b3424158c335cdfe3e54554f099b6701bf924336f
DATA ONLY. Read every line. Compact lossless source/graph representation, NOT a clipped graph brief. Each citation reference Cn resolves to the full dictionary at the end. $graph1 references EXACT unchanged fields or nodes/edges already printed in graph1; $rawRecord references the complete raw source printed above. Reconstruction has been deep-equality checked against both original graphs. All notes, quantitation, conditions, directions, citations, warnings and metadata are retained.
## Raw non-item fields (including open questions and summary)
{"akathisia_version":"2.1","compound":"Acipimox","open_questions":[{"question":"Does acipimox/HCAR2 agonism modify the neuroinflammatory (microglial) component of
antipsychotic-induced akathisia or tardive dyskinesia — i.e., is it protective, neutral, or harmful? Testable repurposing hypothesis: HCAR2 agonism attenuates
antipsychotic-induced striatal microgliosis and vacuous chewing/restlessness.","study_that_would_answer_it":"Preclinical antipsychotic (haloperidol) rodent model of
vacuous chewing movements / restlessness with acipimox vs. vehicle, measuring striatal microglial activation, cytokines, and motor phenotype; then a small RCT add-on in
patients with antipsychotic-induced akathisia."},{"question":"Does acipimox achieve CNS/CSF concentrations sufficient to engage microglial HCAR2 (EC50 ~2.6–6 µM) at
clinical oral doses? Without this, all central mechanisms remain speculative.","study_that_would_answer_it":"Human pharmacokinetic study with paired plasma/CSF sampling
(or PET with an HCAR2 ligand) quantifying central target engagement at standard acipimox dosing."},{"question":"Is NAD+ augmentation net-beneficial or net-harmful for
movement outcomes, given that nicotinamide riboside worsened MDS-UPDRS vs. placebo in the phase 3 NOPARK Parkinson trial despite positive earlier
signals?","study_that_would_answer_it":"A randomized trial of an NAD+-raising agent (acipimox or NR) with prespecified movement-disorder endpoints (Barnes Akathisia,
AIMS) in an at-risk antipsychotic-treated
population."}],"_article_id":"<id>","_prompt":"AKATHISIA_PROMPT_V2_1.txt","_asked_at":"2026-10-14T21:40:13.677Z","_digest":{"nodes":31,"ed
ges":29,"core_edges":40,"eps_nodes":1},"_summary":"No source links acipimox, its niacin/HCAR2 class, or NAD+ augmentation to causing, worsening, or persisting akathisia
or any drug-induced movement disorder — the record is empty, and acipimox is absent from FAERS movement-disorder signals.\n\nThe only documented CNS-motor directionality
for the class runs opposite: microglial HCAR2 agonism and NAD+/mitochondrial support are dopaminergic-neuroprotective in Parkinson models, making any akathisia mechanism
inferential, not observed.\n\nAkathisia's reproducible biomarkers (low iron/ferritin, pathway risk alleles) sit in dopaminergic/serotonergic/iron biology untested against
acipimox; the one human caution is the negative NOPARK NAD+ trial, which argues against assuming NAD+ boosting helps motor outcomes.\n\nWould it help to explore whether
HCAR2 agonism alters striatal microglial activation in an antipsychotic (haloperidol) model of vacuous chewing movements as a testable repurposing lead?"}
## Raw state metadata
{"acute":{"evidence_status":"not_studied"},"tardive":{"evidence_status":"not_studied"},"withdrawal":{"evidence_status":"not_studied"},"chronic_persistent":{"evidence_stat
us":"not_studied"}}
## ITEM acute/0 sourceSha256=c2d7094f7428a34a173cd41e5574025dec52488006cceaafc3dedb697a7c4174
COMPLETE ITEM:
{"finding":"No acipimox-associated acute akathisia is reported; acipimox is absent from the FAERS drug-induced-movement-disorder signal list (2004–2024), where the
flagged agents are dopamine-blocking drugs and levodopa.","context":{"population":"FAERS spontaneous reports, all
ages","phenomenology":"objective"},"grade":"E2","citations":[{"$citation":"C54"}],"inferred":false}
## ITEM acute/1 sourceSha256=d110dd7231158ca86ab5caff24153f661caddd0200cfd6800966e86bed712acd
COMPLETE ITEM:
{"finding":"Acipimox RCTs reported an excellent safety profile with gastrointestinal upset and flushing as principal adverse effects and no movement-disorder adverse
events described; one 2-week crossover RCT in type 2 diabetes documented only metabolic effects (FFA rebound, insulin sensitivity, muscle mitochondrial
changes).","context":{"population":"adults with type 2 diabetes / mitochondrial myopathy","latency":"2
weeks","phenomenology":"objective"},"grade":"E1","citations":[{"$citation":"C55"},{"$citation":"C56"}],"inferred":false}
## ITEM tardive/0 sourceSha256=b5ca5547a259e3038323ec54b6a4632e5aff75972e81737c96598a16ffa40189
COMPLETE ITEM:
{"finding":"No source examines acipimox (or any niacin-class HCAR2 agonist / NAD+ precursor) for tardive dyskinesia or tardive akathisia; the class is absent from TD
treatment reviews and network meta-analyses.","context":{},"grade":"E1","citations":[{"$citation":"C57"},{"$citation":"C58"}],"inferred":false}
## ITEM withdrawal/0 sourceSha256=3ec7d98aa5c4b7262322b7aad4679fcebc345db4172372efc60079f5ba88f7c9
COMPLETE ITEM:
{"finding":"No data located on withdrawal-emergent or discontinuation-related movement phenomena after stopping acipimox. The only characterized withdrawal phenomenon for
acipimox is metabolic — a free-fatty-acid rebound (tachyphylaxis), which has no documented motor
correlate.","context":{},"grade":"E1","citations":[{"$citation":"C55"}],"inferred":false}
## ITEM chronic_persistent/0 sourceSha256=c8a5398abd867c2d39f1700fde1e59d493126a324e38b50ee63f7fe0e2441af7
COMPLETE ITEM:
{"finding":"No source addresses persistent (>3 month) movement disorder attributable to acipimox or persisting after its
discontinuation.","context":{},"grade":"","citations":[],"inferred":false}
## ITEM mech/0 sourceSha256=2ec6551848311d0ff7a12e65db58ee21e7e75558da3674decc3294536f182f57
COMPLETE ITEM:
{"chain":"Acipimox agonizes microglial HCAR2/GPR109A, driving an M1→M2 (AKT/PPARγ up, NF-κB down) anti-inflammatory switch that preserves nigral dopaminergic neurons and
striatal dopamine in animal models; because akathisia/EPS involve basal-ganglia neuroinflammation and dopaminergic hypofunction, this mechanism points toward protection
rather than causation (direction inferred, not stated for
akathisia).","node_ids":["n_acipimox","n_hcar2","n_gi","pn_microglia","pn_pd_neuro"],"states":["acute","tardive"],"grade":"E6","citations":[{"$citation":"C59"},{"$citatio
n":"C60"},{"$citation":"C61"}],"inferred":true}
## ITEM mech/1 sourceSha256=3dabc4d70ca0c67205fa6560e9f5486d233eec652ef8ba70fe33ac8b26f2ad76
COMPLETE ITEM:
{"chain":"HCAR2 couples to Gi/o, inhibiting adenylyl cyclase and lowering cAMP/PKA — the same inhibitory cascade used by striatal D2 receptors. If HCAR2 were expressed on
striatal medium spiny neurons (not demonstrated; brain HCAR2 appears predominantly microglial), this could in principle mimic D2-like inhibitory tone; this is a
speculative, unsupported pro-EPS direction.","node_ids":["n_hcar2","n_gi","n_ac","n_camp","n_pka"],"states":["acute"],"grade":"E6","citations":[{"$citation":"C62"},{"$cit
ation":"C63"}],"inferred":true}
## ITEM mech/2 sourceSha256=be2ee9fb36525931d7f2330b32d8a584499ef1a5913a350d78f3d4a2c080be36
COMPLETE ITEM:
{"chain":"Acipimox raises NAD+ (shown directly in human skeletal muscle and myotubes); NAD(H) is an obligate cofactor for tetrahydrobiopterin regeneration/tyrosine
hydroxylase (dopamine synthesis) and for aldehyde dehydrogenase detoxification of the neurotoxic dopamine metabolite DOPAL — a biochemical link between acipimox and
dopaminergic handling, but with no movement-disorder outcome
tested.","node_ids":["n_acipimox","pn_nadplus"],"states":[],"grade":"E2","citations":[{"$citation":"C55"},{"$citation":"C61"}],"inferred":false}
## ITEM mech/3 sourceSha256=3a2065bca8373d7c1dd3dcb2892f550624e9fe83ec3b5dd4ded47f483a255af8
COMPLETE ITEM:
{"chain":"In the only CNS study of acipimox itself, chronic dosing in high-fat-diet rats reduced oxidative stress/neuroinflammation and modulated serotonin metabolism and
5-HT1A receptor expression in midbrain and cerebral cortex; serotonergic tone (5-HT2A antagonism treats akathisia) is mechanistically relevant to akathisia, though no
motor endpoint was measured.","node_ids":["n_acipimox","n_hcar2"],"states":["acute"],"grade":"E3","citations":[{"$citation":"C42"}],"inferred":false}
## ITEM mech/4 sourceSha256=480a17ae81e320944a659fd4e19158f537c26598839e8816a80aac9cd6426459
COMPLETE ITEM:
{"chain":"Via NAD+ elevation, acipimox fuels SIRT1 and PGC-1α, enhancing mitochondrial biogenesis and muscle mitochondrial respiration (human mechanistic data); tardive
dyskinesia pathophysiology features basal-ganglia oxidative stress and mitochondrial dysfunction, so NAD+/SIRT1/PGC-1α augmentation is a theoretically relevant but
untested axis.","node_ids":["n_acipimox","pn_nadplus","pn_pgc1a","pn_mito_biog","pn_mito_func"],"states":["tardive"],"grade":"E6","citations":[{"$citation":"C56"},{"$cita
tion":"C64"}],"inferred":true}
## ITEM bio/0 sourceSha256=a6fd58ac7a3a5e09b5c0987457b1bb0153c0530dda9e11efaa9f5b72d4e651df
COMPLETE ITEM:
{"marker":"Serum iron","measure":"Low serum iron","rationale":"Meta-analysis and case-control studies show lower serum iron in antipsychotic-treated patients with
akathisia (incl. chronic akathisia) vs. without; iron interacts with D2 receptor function. This is an akathisia-pathophysiology biomarker, not
acipimox-specific.","grade":"E1","citations":[{"$citation":"C65"},{"$citation":"C66"}]}
## ITEM bio/1 sourceSha256=170ae2d98450fc95a83f21e624bdc7c8512a59ead4eaee1ec3ebc92a6630f7e6
COMPLETE ITEM:
{"marker":"Serum ferritin","measure":"Low serum ferritin","rationale":"Lower ferritin associates with akathisia across studies (meta-analytic SMD ≈ −0.59; significant in
fixed-effect models); findings are replication-dependent and partly within normal range in acute
akathisia.","grade":"E1","citations":[{"$citation":"C67"},{"$citation":"C68"}]}
## ITEM bio/2 sourceSha256=c841ef7624929342d5c72657415f90ef465d6de7ac81cdb563b9e29f0076b24c
COMPLETE ITEM:
{"marker":"Pharmacogenetic variants (dopaminergic, serotonergic, metabolic pathways)","measure":"Risk alleles (pooled OR ≈ 1.73, 95% CI 1.20–2.49)","rationale":"Genetic
variation across neurotransmitter pathways increases antipsychotic-induced akathisia risk, supporting a multifactorial susceptibility; not evaluated with respect to
acipimox.","grade":"E1","citations":[{"$citation":"C67"}]}
## ITEM bio/3 sourceSha256=1b4d35dc4e064ae0750233009ab5e04c4081bbde4ebbe8f9aaba5f63ce2862f2
COMPLETE ITEM:
{"marker":"Striatal/caudate N-acetylaspartate (NAA)","measure":"Decreased caudate NAA + NAAG","rationale":"Reduced NAA in the caudate of tardive-dyskinesia patients
indexes impaired neuronal mitochondrial bioenergetics — the pathway acipimox's NAD+/mitochondrial actions theoretically engage; proposed as a mechanistic bridge, not
validated for acipimox.","grade":"E2","citations":[{"$citation":"C64"}]}
## ITEM human/0 sourceSha256=a5e0989f3e408fcc2c3af1ce799921d955521feb1ec74fcbe9bd84423deaa200
COMPLETE ITEM:
{"type":"RCT","finding":"Randomized crossover trial of acipimox 250 mg three times daily for 2 weeks in 21 type 2 diabetics: metabolic/mitochondrial effects (NAD+ rise,
increased muscle mitochondrial respiration, FFA rebound, reduced insulin sensitivity); no akathisia or movement-disorder adverse events
described.","citations":[{"$citation":"C55"}]}
## ITEM human/1 sourceSha256=20cc1fc795e81c62563d78ec3aade50060812d4508fc21ef1bccf26e0eec2a5b
COMPLETE ITEM:
{"type":"RCT","finding":"AIMM randomized placebo-controlled trial protocol in adult mitochondrial myopathy notes acipimox has 'consistently been reported to have an
excellent safety profile'; no movement-disorder signal cited.","citations":[{"$citation":"C56"}]}
## ITEM human/2 sourceSha256=42dc1e4ca44483d8166332a7702555bb3a0d5fc70824ea924249e90b9ebb4327
COMPLETE ITEM:
{"type":"pharmacovigilance","finding":"FAERS disproportionality analysis (2004–2024) of drug-induced movement disorders identified 148 associated drugs / 62
independent-risk drugs; acipimox was not among them (signals were dopamine-blocking agents and levodopa/carbidopa).","citations":[{"$citation":"C54"}]}
## ITEM human/3 sourceSha256=93aa681749bce7593adcddceafbf708866b64d189ca1f9511c2e51b298ca8d4e
COMPLETE ITEM:
{"type":"case_report","finding":"No case report of acipimox-induced akathisia, tardive syndrome, drug-induced parkinsonism, dystonia or persistent movement disorder was
located in the literature searched.","citations":[]}
## ITEM inv/0 sourceSha256=108cfb747298f1f2d40406ddf762fe1ab6c96472e4aef0f87e145ec89b592894
COMPLETE ITEM:
{"condition":"Akathisia (medication-induced acute akathisia, DSM-5 G25.71)","what_is_documented":"No source links acipimox to akathisia. Acipimox was not among the 148
drugs (or 62 independent-risk drugs) flagged in a 2004–2024 FAERS disproportionality analysis of drug-induced movement disorders; the signals were dopamine receptor
blockers (metoclopramide, aripiprazole, risperidone, quetiapine) and levodopa/carbidopa. Acute akathisia is canonically tied to dopamine-blocking and serotonergic agents,
not to niacin-class lipid drugs.","states":["acute"],"grade":"E2","citations":[{"$citation":"C69"},{"$citation":"C70"}],"inferred":false}
## ITEM inv/1 sourceSha256=56b56c1339b6c3f71553e8d055260254627c821fa125513a9de98efd4080166b
COMPLETE ITEM:
{"condition":"Tardive dyskinesia / tardive akathisia","what_is_documented":"No acipimox report located. Systematic reviews and the Cochrane 'miscellaneous treatments'
review of tardive dyskinesia therapies do not include niacin, nicotinamide, or acipimox among agents studied; niacin-class compounds are absent from the TD treatment
literature.","states":["tardive"],"grade":"E1","citations":[{"$citation":"C57"},{"$citation":"C71"}],"inferred":false}
## ITEM inv/2 sourceSha256=9a6dece7a217e10e886fcd2728bb097bc47d421070bb145a6be1ed67e0bd7dfb
COMPLETE ITEM:
{"condition":"Drug-induced parkinsonism","what_is_documented":"No acipimox report located. The only CNS-motor–adjacent signal for the niacin class points the opposite
way: niacin/HCAR2 agonism is neuroprotective for dopaminergic neurons in LPS, rotenone and MPTP models and has been trialed in idiopathic Parkinson
disease.","states":[],"grade":"E3","citations":[{"$citation":"C59"},{"$citation":"C61"}],"inferred":false}
## ITEM inv/3 sourceSha256=4c6b71a4877633b90888cd8889dfa7b3608c7d5e74a77a9a9433d045955fb6a2
COMPLETE ITEM:
{"condition":"Dystonia / other dyskinesias","what_is_documented":"No acipimox-specific report located in the literature
searched.","states":[],"grade":"","citations":[],"inferred":false}
## GRAPH1 schema_version
"1.2"
## GRAPH1 compound
{"name":"Acipimox","primary_id":"PubChem:1990","xrefs":{"ChEBI":"ChEBI:74545","DrugBank":"DB13723","IUPAC":"5-methylpyrazine-2-carboxylic acid
4-oxide","brand":"Olbetam","MW":"154.1 Da"},"identity_status":"verified","class":"Nicotinic acid (niacin) analogue; HCA2/GPR109A agonist
(antilipolytic)","modality":"small molecule","aliases":["5-methylpyrazine-2-carboxylic acid 4-oxide","Olbetam","K 9321"]}
## GRAPH1 summary
"Acipimox is a niacin analogue that acts as a moderate-potency agonist of the Gi/o-coupled hydroxycarboxylic acid receptor 2 (HCA2/GPR109A; also weakly HCA3) on
adipocytes, inhibiting adenylate cyclase, lowering cAMP and PKA activity, and thereby suppressing hormone-sensitive-lipase-mediated lipolysis. The resulting fall in
plasma free fatty acids reduces hepatic VLDL/triglyceride synthesis, lowers TG and LDL-C, raises HDL-C, and improves insulin sensitivity, while on-target GPR109A
activation in skin Langerhans cells/keratinocytes drives COX/prostaglandin-mediated flushing. The antilipolytic effect is transient because of counter-regulatory growth
hormone release and FFA rebound."
## GRAPH1 nodes
{"id":"n_acipimox","label":"Acipimox","layer":0,"kind":"compound","primary_id":"PubChem:1990","xrefs":{"ChEBI":"ChEBI:74545"},"identity_status":"verified","tier":"primary
","mechanism_confidence":"high","notes":"Excreted ~90% unchanged in urine; no active metabolite identified (t1/2 ~2 h)."}
{"id":"n_oral","label":"Oral tablet (250
mg)","layer":0,"kind":"formulation","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Rapidly and almost
completely absorbed; food does not impair bioavailability."}
{"id":"n_hcar2","label":"HCA2 / GPR109A (HCAR2,
HM74A/PUMA-G)","layer":2,"kind":"target_protein","primary_id":"UniProt:Q8TDS4","xrefs":{"HGNC":"HGNC:24827","GtoPdb":"312"},"identity_status":"verified","tier":"primary",
"mechanism_confidence":"high","notes":"Primary receptor; class A GPCR; salt bridge to R111(3.36), H-bond to Y284(7.43)."}
{"id":"n_hcar3","label":"HCA3 / GPR109B
(HCAR3)","layer":2,"kind":"target_protein","primary_id":"UniProt:P49019","xrefs":{"HGNC":"HGNC:16824"},"identity_status":"tentative","tier":"minor","mechanism_confidence"
:"low","notes":"Weak/off-target: acipimox activates both HCA2 and HCA3 but prefers HCA2."}
{"id":"n_gi","label":"Gi/o protein (Gαi1/Gαo)","layer":3,"kind":"transducer","primary_id":"UniProt:P63096","xrefs":null,"identity_status":"verified","tier":"primary","mec
hanism_confidence":"high","notes":"Pertussis-toxin-sensitive coupling."}
{"id":"n_gbg","label":"Gβγ subunit","layer":3,"kind":"transducer","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"m
oderate","notes":"Released on Gi activation; drives ERK1/2 and Ca2+ responses."}
{"id":"n_camp","label":"cyclic AMP (cAMP)","layer":4,"kind":"second_messenger","primary_id":"ChEBI:17489","xrefs":null,"identity_status":"verified","tier":"primary","mech
anism_confidence":"high","notes":"Decreased in stimulated adipocytes."}
{"id":"n_ca","label":"Intracellular
Ca2+","layer":4,"kind":"ion","primary_id":"ChEBI:29108","xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"GPR109A reported
to induce intracellular Ca2+ release."}
{"id":"n_ac","label":"Adenylate cyclase","layer":5,"kind":"enzyme","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"hi
gh","notes":"Inhibited via Gαi."}
{"id":"n_pka","label":"Protein kinase A
(PKA)","layer":5,"kind":"kinase","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"cAMP-dependent;
activity ratio reduced by acipimox."}
{"id":"n_hsl","label":"Hormone-sensitive lipase (HSL) /
ATGL","layer":5,"kind":"enzyme","primary_id":"UniProt:Q05469","xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Dephosphor
ylated/less active; redistributes away from lipid droplet."}
{"id":"n_erk","label":"ERK1/2 MAP kinase","layer":5,"kind":"kinase","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":
"moderate","notes":"Activated via Gβγ/PKC and MMP-EGFR transactivation; linked to flushing/internalization arm."}
{"id":"n_cox","label":"COX-1 / COX-2
(cyclooxygenase)","layer":5,"kind":"enzyme","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":"COX-1 in
Langerhans cells (early flush), COX-2 in keratinocytes (late flush)."}
{"id":"n_lipolysis","label":"Adipocyte lipolysis (TG
hydrolysis)","layer":7,"kind":"cellular_process","primary_id":"GO:0016042","xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes
":"Suppressed toward basal at ~10 µmol/l acipimox in vitro."}
{"id":"n_pg_synth","label":"Prostaglandin (PGD2/PGE2)
synthesis","layer":7,"kind":"cellular_process","primary_id":"GO:0001516","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes
":"Cutaneous prostanoid release driving vasodilation/flush."}
{"id":"n_adipo_secr","label":"Adiponectin
secretion","layer":7,"kind":"cellular_process","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"GPR10
9A-dependent for niacin; acipimox data conflict (chronic increase vs acute decrease)."}
{"id":"n_adipocyte","label":"Adipocyte
(white/brown)","layer":8,"kind":"cell_tissue","primary_id":"CL:0000136","xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"
Main site of antilipolytic effect."}
{"id":"n_langerhans","label":"Epidermal Langerhans
cell","layer":8,"kind":"cell_tissue","primary_id":"CL:0000453","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"high","notes":"Early-p
hase flush via COX-1/PGD2."}
{"id":"n_keratinocyte","label":"Keratinocyte","layer":8,"kind":"cell_tissue","primary_id":"CL:0000312","xrefs":null,"identity_status":"verified","tier":"secondary","mecha
nism_confidence":"high","notes":"Late-phase flush via COX-2/PGE2."}
{"id":"n_ffa_down","label":"↓ Plasma free fatty
acids","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"Fall of 60-70%
acutely; central hub for downstream effects."}
{"id":"n_vldl_down","label":"↓ Hepatic VLDL/triglyceride
synthesis","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"moderate","notes":"Reduced
FFA substrate to liver; also ↑VLDL-TG clearance in primate data."}
{"id":"n_insulin_sens","label":"↑ Insulin sensitivity / glucose
tolerance","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"moderate","notes":"Acute FFA
lowering doubles clamp glucose uptake; chronic effect on clamp uptake not seen."}
{"id":"n_glp1_up","label":"↑ GLP-1","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"l
ow","notes":"Indirect (FFA-mediated); L-cells did not consistently express receptor."}
{"id":"n_gh_up","label":"↑ Growth hormone
secretion","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"moderate","notes":"FFA
depression per se stimulates GH and potentiates GHRH response."}
{"id":"n_adipo_up","label":"↑ Adiponectin
(chronic)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"6-month trial
+668 ng/mL; conflicts with acute-decrease study."}
{"id":"n_ffa_rebound","label":"FFA rebound /
tachyphylaxis","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"moderate","notes":"Coun
ter-regulatory GH-driven rebound reverses antilipolysis within ~1-6 h."}
{"id":"n_parasymp_down","label":"↓ Cardiac parasympathetic (vagal)
tone","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Reduced HRV
parameters; reversed by hyperinsulinaemia."}
{"id":"n_treat_htg","label":"↓ Serum triglycerides (hypertriglyceridemia
treatment)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"high","notes":"~43%
TG fall; approved for dyslipidemia (EU/UK)."}
{"id":"n_hdl_up","label":"↑ HDL-cholesterol","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism
_confidence":"moderate","notes":"~15% HDL-C rise."}
{"id":"n_ldl_down","label":"↓ LDL-cholesterol / total
cholesterol","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"moderate","notes":
"~18% total cholesterol reduction."}
{"id":"n_flushing","label":"Cutaneous
flushing","layer":10,"kind":"adverse_effect","primary_id":"MedDRA:10016825","xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"high","note
s":"On-target GPR109A effect; dose-related (>62.5 mg); less frequent than niacin."}
{"id":"n_gi_ae","label":"Gastrointestinal
disturbance","layer":10,"kind":"adverse_effect","primary_id":"MedDRA:10017944","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"modera
te","notes":"Gastric pain, dyspepsia."}
{"id":"n_myopathy","label":"Myopathy","layer":10,"kind":"adverse_effect","primary_id":"MedDRA:10028356","xrefs":null,"identity_status":"tentative","tier":"minor","mechani
sm_confidence":"low","notes":"Class-attributed (shared with niacin); limited acipimox-specific data."}
{"id":"n_pruritus","label":"Pruritus /
rash","layer":10,"kind":"adverse_effect","primary_id":"MedDRA:10037087","xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Cl
ass-attributed cutaneous effect."}
{"id":"n_palpitation","label":"Palpitations","layer":10,"kind":"adverse_effect","primary_id":"MedDRA:10033557","xrefs":null,"identity_status":"tentative","tier":"minor","
mechanism_confidence":"low","notes":"Class-attributed."}
## GRAPH1 edges
{"id":"e1","source":"n_oral","target":"n_acipimox","type":"delivers","sign":0,"quant":{"metric":"oral bioavailability","value":"~high; ~90% recovered unchanged in
urine","unit":null,"assay":"RIA/HPLC PK","species":"human"},"selectivity":null,"condition":{"applies_when":"oral administration","route":"PO","dose_threshold":"150-400
mg"},"via":null,"evidence":{"grade":"E2","species":"human","system":"healthy volunteer
PK","citations":[{"$citation":"C1"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"note
s":"t1/2 ~2 h; excreted essentially unchanged renally."}
{"id":"e2","source":"n_acipimox","target":"n_hcar2","type":"agonist","sign":1,"quant":{"metric":"EC50","value":"2.6-6","unit":"µM","assay":"Gi1 activation / cAMP / GTP
turnover","species":"human"},"selectivity":{"fold":"~10-40x","vs":"niacin (EC50 0.06-0.25 µM)","note":"Full agonist but lower potency than niacin in G-protein, cAMP and
βarrestin assays."},"condition":{"applies_when":"all
routes","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"recombinant HCAR2 / cryo-EM
complex","citations":[{"$citation":"C2"},{"$citation":"C3"}],"inferred":false},"tier":"primary","salience":1,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":"Primary molecular target; binds orthosteric pocket via salt bridge to R111(3.36), H-bond to Y284(7.43)."}
{"id":"e3","source":"n_acipimox","target":"n_hcar3","type":"agonist","sign":1,"quant":null,"selectivity":{"fold":null,"vs":"HCA2","note":"Activates both HCA2 and HCA3 but
preferentially HCA2."},"condition":{"applies_when":"supratherapeutic/in
vitro","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"GTP turnover
assay","citations":[{"$citation":"C2"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Off-target; no distinct downstream phenotype mapped for acipimox."}
{"id":"e4","source":"n_hcar2","target":"n_gi","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"recombinant + native adipocyte
membranes","citations":[{"$citation":"C4"},{"$citation":"C5"}],"inferred":false},"tier":"primary","salience":0.95,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":"Pertussis-toxin-sensitive Gi/o coupling."}
{"id":"e5","source":"n_hcar2","target":"n_adipocyte","type":"component_of","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_th
reshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"expression
profiling","citations":[{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Receptor expressed on white/brown adipocytes; site of antilipolysis."}
{"id":"e6","source":"n_hcar2","target":"n_langerhans","type":"component_of","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_t
hreshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"immunocytochemistry /
hLC-L","citations":[{"$citation":"C6"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Epidermal Langerhans cells; early flush."}
{"id":"e7","source":"n_hcar2","target":"n_keratinocyte","type":"component_of","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose
_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"transgenic cell-type-specific GPR109A
expression","citations":[{"$citation":"C7"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Keratinocyte GPR109A mediates late flush phase."}
{"id":"e8","source":"n_gi","target":"n_ac","type":"inhibits_enzyme","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshol
d":null},"via":null,"evidence":{"grade":"E4","species":"rat/human","system":"fat cell
membranes","citations":[{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":0.9,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Pertussis-toxin-abolished inhibition of adenylate cyclase."}
{"id":"e9","source":"n_gi","target":"n_gbg","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"CHO-K1 / A431
cells","citations":[{"$citation":"C5"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Gβγ dissociation drives ERK1/2 and Ca2+ responses."}
{"id":"e10","source":"n_ac","target":"n_camp","type":"decreases_level","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"isolated
adipocytes","citations":[{"$citation":"C8"}],"inferred":false},"tier":"primary","salience":0.9,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Acipimox reduces isoproterenol-stimulated cAMP concentration-dependently."}
{"id":"e11","source":"n_camp","target":"n_pka","type":"upstream_activates","sign":1,"quant":{"metric":"PKA activity ratio reduction
threshold","value":"≥0.5","unit":"µmol/l acipimox","assay":"PKA activity
ratio","species":"rat"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","syste
m":"isolated adipocytes","citations":[{"$citation":"C8"}],"inferred":false},"tier":"primary","salience":0.85,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":"Falling cAMP lowers cAMP-dependent PKA activity."}
{"id":"e12","source":"n_pka","target":"n_hsl","type":"phosphorylates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thresho
ld":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"isolated
adipocytes","citations":[{"$citation":"C8"}],"inferred":false},"tier":"primary","salience":0.85,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Reduced PKA phosphorylation redistributes HSL from lipid droplet back to cytosol."}
{"id":"e13","source":"n_hsl","target":"n_lipolysis","type":"activates_enzyme","sign":1,"quant":{"metric":"near-basal lipolysis","value":"~10","unit":"µmol/l
acipimox","assay":"glycerol release","species":"rat"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grad
e":"E4","species":"rat","system":"isolated
adipocytes","citations":[{"$citation":"C8"}],"inferred":false},"tier":"primary","salience":0.9,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Reduced HSL association with triacylglycerol substrate suppresses lipolysis."}
{"id":"e14","source":"n_lipolysis","target":"n_ffa_down","type":"decreases_level","sign":1,"quant":{"metric":"fasting FFA
reduction","value":"60-70","unit":"%","assay":"plasma FFA","species":"human"},"selectivity":null,"condition":{"applies_when":"acute
dosing","route":"PO","dose_threshold":"250 mg"},"via":null,"evidence":{"grade":"E1","species":"human","system":"randomized crossover clamp
studies","citations":[{"$citation":"C9"},{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":1,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":"Central mechanistic hub; sign=1 because reduced lipolysis lowers FFA."}
{"id":"e15","source":"n_gbg","target":"n_erk","type":"upstream_activates","sign":1,"quant":{"metric":"ERK1/2
peak","value":"~5","unit":"min","assay":"phospho-ERK","species":"human"},"selectivity":null,"condition":{"applies_when":"skin/immune
cells","route":null,"dose_threshold":null},"via":"PKC and MMP/EGFR transactivation","evidence":{"grade":"E4","species":"human","system":"CHO-K1/A431
cells","citations":[{"$citation":"C5"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"ERK/internalization arm associated with flushing, distinct from antilipolysis."}
{"id":"e16","source":"n_gbg","target":"n_ca","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thresho
ld":null},"via":null,"evidence":{"grade":"E4","species":"human/mouse","system":"review of GPR109A
signaling","citations":[{"$citation":"C10"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"GPR109A induces intracellular Ca2+ release; role for acipimox unquantified."}
{"id":"e17","source":"n_hcar2","target":"n_cox","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"epidermis; COX-1 early
(Langerhans), COX-2 late (keratinocyte)","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"Gpr109a-/- and COX inhibitor
studies","citations":[{"$citation":"C7"},{"$citation":"C11"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":"On-target skin arm; class effect for HCA2 agonists including acipimox."}
{"id":"e18","source":"n_cox","target":"n_pg_synth","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dos
e_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse/human","system":"isolated keratinocytes/Langerhans
cells","citations":[{"$citation":"C12"},{"$citation":"C7"}],"inferred":false},"tier":"secondary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"b
lend_emergent":false,"notes":"COX generates PGD2 (Langerhans) and PGE2 (keratinocytes)."}
{"id":"e19","source":"n_pg_synth","target":"n_flushing","type":"causes","sign":1,"quant":{"metric":"flush threshold
dose","value":">62.5","unit":"mg","assay":"thermographic/subjective
flush","species":"human"},"selectivity":null,"condition":{"applies_when":"dose-related","route":"PO","dose_threshold":">62.5
mg"},"via":null,"evidence":{"grade":"E1","species":"human","system":"randomized crossover flush
study","citations":[{"$citation":"C13"},{"$citation":"C11"}],"inferred":false},"tier":"primary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"ble
nd_emergent":false,"notes":"Prostaglandin-mediated vasodilation; defining on-target adverse effect."}
{"id":"e20","source":"n_erk","target":"n_flushing","type":"worsens","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"arrestin/internalization-associa
ted signaling","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human/mouse","system":"receptor signaling
review","citations":[{"$citation":"C14"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Flushing proposed to associate with ERK1/2/internalization arm; basis for biased-agonist non-flushing drugs."}
{"id":"e21","source":"n_ffa_down","target":"n_vldl_down","type":"decreases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"reduced substrate
delivery to liver","route":null,"dose_threshold":null},"via":"hepatocyte","evidence":{"grade":"E3","species":"primate/human","system":"VLDL-TG kinetic and clinical
studies","citations":[{"$citation":"C15"},{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":0.8,"collapsed":false,"hidden_members":[],"feedback":false,"bl
end_emergent":false,"notes":"Reduced FFA substrate lowers hepatic VLDL/TG synthesis; primate data also show increased VLDL-TG clearance."}
{"id":"e22","source":"n_vldl_down","target":"n_treat_htg","type":"treats","sign":1,"quant":{"metric":"triglyceride reduction","value":"~43","unit":"%","assay":"serum
TG","species":"human"},"selectivity":null,"condition":{"applies_when":"chronic dosing 500-750
mg/day","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"human","system":"clinical trials (type II/IV/V
hyperlipoproteinemia)","citations":[{"$citation":"C16"},{"$citation":"C17"}],"inferred":false},"tier":"primary","salience":0.9,"collapsed":false,"hidden_members":[],"feed
back":false,"blend_emergent":false,"notes":"Approved indication; comparable to niacin in TG lowering with fewer side effects."}
{"id":"e23","source":"n_vldl_down","target":"n_ldl_down","type":"decreases_level","sign":1,"quant":{"metric":"total cholesterol
reduction","value":"~18","unit":"%","assay":"serum
cholesterol","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"hum
an","system":"clinical trials","citations":[{"$citation":"C16"},{"$citation":"C18"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members
":[],"feedback":false,"blend_emergent":false,"notes":"Modest indirect LDL-C/total cholesterol reduction."}
{"id":"e24","source":"n_vldl_down","target":"n_hdl_up","type":"increases_level","sign":1,"quant":{"metric":"HDL-C
increase","value":"~15","unit":"%","assay":"HDL-C","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"
evidence":{"grade":"E1","species":"human","system":"clinical
trials","citations":[{"$citation":"C16"},{"$citation":"C19"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"
blend_emergent":false,"notes":"HDL-C rise associated with reduced VLDL/TG flux."}
{"id":"e25","source":"n_ffa_down","target":"n_insulin_sens","type":"causes","sign":1,"quant":{"metric":"insulin-stimulated glucose
uptake","value":">2-fold","unit":"clamp","assay":"euglycemic-hyperinsulinemic clamp","species":"human"},"selectivity":null,"condition":{"applies_when":"acute/overnight
dosing","route":"PO","dose_threshold":"250 mg"},"via":null,"evidence":{"grade":"E1","species":"human","system":"randomized clamp
studies","citations":[{"$citation":"C9"},{"$citation":"C20"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"bl
end_emergent":false,"notes":"Acute FFA lowering improves clamp glucose uptake; a 6-month trial found improved fasting glucose but no change in clamp uptake."}
{"id":"e26","source":"n_ffa_down","target":"n_glp1_up","type":"causes","sign":1,"quant":{"metric":"GLP-1 AUC increase","value":">2-fold (obese); ~40%
(hypopituitary)","unit":null,"assay":"plasma GLP-1","species":"human"},"selectivity":null,"condition":{"applies_when":"acute dosing","route":"PO","dose_threshold":"250
mg"},"via":null,"evidence":{"grade":"E2","species":"human","system":"randomized crossover + ex vivo rat
intestine","citations":[{"$citation":"C21"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Indirect: L-cells did not consistently express the receptor, so effect is FFA-mediated not direct."}
{"id":"e27","source":"n_ffa_down","target":"n_gh_up","type":"causes","sign":1,"quant":{"metric":"GH AUC","value":"up to ~7-fold vs placebo (GH
alone)","unit":null,"assay":"serum GH","species":"human"},"selectivity":null,"condition":{"applies_when":"acute dosing","route":"PO","dose_threshold":"250
mg"},"via":null,"evidence":{"grade":"E2","species":"human","system":"GHRH/secretagogue provocation
studies","citations":[{"$citation":"C22"},{"$citation":"C23"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,
"blend_emergent":false,"notes":"FFA depression relieves FFA-mediated inhibition of somatotrophs."}
{"id":"e28","source":"n_hcar2","target":"n_adipo_secr","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,
"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse/human","system":"PUMA-G knockout
adipocytes","citations":[{"$citation":"C4"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"GPR109A-dependent adiponectin secretion (shown for niacin); acipimox data conflicting."}
{"id":"e29","source":"n_adipo_secr","target":"n_adipo_up","type":"increases_level","sign":1,"quant":{"metric":"adiponectin change","value":"+668","unit":"ng/mL
(6-month)","assay":"plasma adiponectin","species":"human"},"selectivity":null,"condition":{"applies_when":"chronic dosing","route":"PO","dose_threshold":"250 mg TID x 6
mo"},"via":null,"evidence":{"grade":"E1","species":"human","system":"6-month RCT in
obesity","citations":[{"$citation":"C24"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"CONFLICT: acute lipolysis inhibition instead reduced adiponectin (PMID:23811808)."}
{"id":"e30","source":"n_ffa_down","target":"n_parasymp_down","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"short-term dosing,
basal state","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"HRV in hypopituitary men,
crossover","citations":[{"$citation":"C25"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"Reduced HRV; reversed by hyperinsulinaemia."}
{"id":"e31","source":"n_gh_up","target":"n_ffa_rebound","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"sustained/repeated
dosing","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"human","system":"mechanistic FFA/GH
studies","citations":[{"$citation":"C25"},{"$citation":"C26"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":true,"
blend_emergent":false,"notes":"Counter-regulatory GH surge is lipolytic and reverses acipimox antilipolysis (tachyphylaxis/FFA rebound)."}
{"id":"e32","source":"n_acipimox","target":"n_gi_ae","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":"PO","dose_
threshold":null},"via":null,"evidence":{"grade":"E1","species":"human","system":"phase IV safety
(n=3009)","citations":[{"$citation":"C16"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Transient gastric pain/dyspepsia; overall ADE rate ~8.8%."}
{"id":"e33","source":"n_acipimox","target":"n_myopathy","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":"PO","do
se_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"narrative/observational
review","citations":[{"$citation":"C27"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Class-attributed (shared with niacin); acipimox-specific incidence not well quantified."}
{"id":"e34","source":"n_acipimox","target":"n_pruritus","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":"PO","do
se_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"narrative/observational
review","citations":[{"$citation":"C27"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Cutaneous class effect; likely prostaglandin/HCA2-related."}
{"id":"e35","source":"n_acipimox","target":"n_palpitation","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":"PO",
"dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"narrative/observational
review","citations":[{"$citation":"C27"}],"inferred":false},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Class-attributed."}
## GRAPH1 overflow
{"nodes":[{"id":"n_grk2","label":"GRK2 / arrestin3 (receptor
internalization)","layer":5,"kind":"kinase","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"moderate","notes":"GPR109A
internalizes via clathrin pits, regulated by GRK2/arrestin3, PTX-sensitive; recycles after agonist removal
(PMID:20460384)."},{"id":"n_hepatocyte","label":"Hepatocyte","layer":8,"kind":"cell_tissue","primary_id":"CL:0000182","xrefs":null,"identity_status":"verified","tier":"se
condary","mechanism_confidence":"moderate","notes":"Downstream target of reduced FFA flux; site of VLDL/TG
synthesis."}],"edges":[{"id":"e_of1","source":"n_hcar2","target":"n_grk2","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when"
:"agonist stimulation"},"via":null,"evidence":{"grade":"E4","species":"human","system":"HEK-293
GPR109A-EGFP","citations":[{"$citation":"C28"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Desensitization/internalization arm."}]}
## GRAPH1 catalog_check
{"identification":"confirmed","corrections":["Core identity confirmed: acipimox is 5-methylpyrazine-2-carboxylic acid 4-oxide (PubChem CID 1990), a nicotinic-acid
analogue and HCA2/GPR109A agonist with anti-lipolytic action.","'Potent' overstates potency: acipimox is a full but MODERATE-potency agonist (EC50 ~2.6-6 µM), roughly
10-40x less potent than niacin (EC50 ~0.06-0.25 µM).","Not exclusively HCA2: acipimox also weakly activates HCA3/GPR109B, though it prefers HCA2.","'Resetting lipid flux'
is vague marketing language; the documented mechanism is Gi-mediated inhibition of adenylate cyclase → ↓cAMP → ↓PKA → ↓HSL → ↓lipolysis → ↓FFA → ↓hepatic VLDL/TG.","The
catalog omits that flushing is an ON-TARGET GPR109A effect (skin Langerhans cells/keratinocytes via COX/prostaglandins), and that antilipolysis is transient due to
GH-driven FFA rebound."]}
## GRAPH1 warnings
"Regulatory status caveat: acipimox is marketed as Olbetam in the EU/UK; one structural review states FDA approval in 2003, but it is not a commonly marketed US product
and the EMA later restricted its use to adjunct/alternative treatment for hypertriglyceridemia after HPS2-THRIVE. Catalog 'approved' is accepted but US status is uncertain."
"No active metabolite: acipimox is excreted ~90% unchanged in urine (t1/2 ~2 h), so layer 1 (metabolites/active species) is empty and the parent compound is the active
species."
"Conflicting adiponectin data: a 6-month RCT reported increased adiponectin (PMID:26691888), whereas acute inhibition of lipolysis reduced adiponectin and IL-18
(PMID:23811808). Both branches graded honestly; node confidence low."
"GLP-1 effect is indirect/FFA-mediated: intestinal L-cells did not consistently express the receptor and rat intestine showed no direct acipimox effect (PMID:30726969)."
"Myopathy, pruritus/rash, palpitation and liver injury are largely CLASS-attributed (shared with niacin) from a narrative review with limited acipimox-specific
quantification; graded conservatively."
"Tachyphylaxis/FFA rebound: counter-regulatory growth hormone release reverses the antilipolytic effect, limiting durable FFA suppression (feedback edge e31)."
"Endothelial function was NOT improved by short-term acipimox despite FFA lowering (PMID:31571412); mechanism-to-vascular-phenotype link is weak and not included as a
positive edge."
"Several structural/mechanistic downstream steps (e.g., Gβγ→ERK, Ca2+, COX activation) are demonstrated primarily with niacin at GPR109A and extrapolated to acipimox as a
same-receptor agonist; graded E3/E4 accordingly."
## GRAPH2 schema_version
{"$graph1":"schema_version"}
## GRAPH2 compound
{"$graph1":"compound"}
## GRAPH2 summary
{"$graph1":"summary"}
## GRAPH2 nodes
{"$graph1":"nodes/n_acipimox"}
{"$graph1":"nodes/n_oral"}
{"$graph1":"nodes/n_hcar2"}
{"id":"n_hcar3","label":"HCA3 / GPR109B
(HCAR3)","layer":2,"kind":"target_protein","primary_id":"UniProt:P49019","xrefs":{"HGNC":"HGNC:16824"},"identity_status":"verified","tier":"minor","mechanism_confidence":
"low","notes":"Weak/off-target: acipimox activates both HCA2 and HCA3 but prefers
HCA2.","_rev":[{"turn":"t2","field":"identity_status","from":"tentative","to":"verified","applied":true,"reason":"Multiple structural/pharmacology sources confirm
acipimox activates both HCA2 and HCA3 (~95% identical), preferring HCA2.","citations":[{"$citation":"C2"}]}]}
{"$graph1":"nodes/n_gi"}
{"$graph1":"nodes/n_gbg"}
{"$graph1":"nodes/n_camp"}
{"$graph1":"nodes/n_ca"}
{"$graph1":"nodes/n_ac"}
{"$graph1":"nodes/n_pka"}
{"$graph1":"nodes/n_hsl"}
{"$graph1":"nodes/n_erk"}
{"$graph1":"nodes/n_cox"}
{"$graph1":"nodes/n_lipolysis"}
{"$graph1":"nodes/n_pg_synth"}
{"$graph1":"nodes/n_adipo_secr"}
{"$graph1":"nodes/n_adipocyte"}
{"$graph1":"nodes/n_langerhans"}
{"$graph1":"nodes/n_keratinocyte"}
{"$graph1":"nodes/n_ffa_down"}
{"$graph1":"nodes/n_vldl_down"}
{"$graph1":"nodes/n_insulin_sens"}
{"$graph1":"nodes/n_glp1_up"}
{"$graph1":"nodes/n_gh_up"}
{"$graph1":"nodes/n_adipo_up"}
{"$graph1":"nodes/n_ffa_rebound"}
{"$graph1":"nodes/n_parasymp_down"}
{"$graph1":"nodes/n_treat_htg"}
{"$graph1":"nodes/n_hdl_up"}
{"$graph1":"nodes/n_ldl_down"}
{"$graph1":"nodes/n_flushing"}
{"$graph1":"nodes/n_gi_ae"}
{"$graph1":"nodes/n_myopathy"}
{"$graph1":"nodes/n_pruritus"}
{"$graph1":"nodes/n_palpitation"}
{"id":"pn_nadplus","label":"NAD+ (nicotinamide adenine
dinucleotide)","layer":4,"kind":"second_messenger","primary_id":"ChEBI:15846","xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"moderate"
,"notes":"Acipimox raises NAD+ in C2C12 myotubes (van de Weijer 2015); a GPR109A-independent NAD+-precursor arm. Human skeletal-muscle NAD+ was NOT raised in sarcopenia
(McDonald 2025) — conflicting.","_p2":"t2"}
{"id":"pn_sirt1","label":"SIRT1 (NAD+-dependent
deacetylase)","layer":5,"kind":"enzyme","primary_id":"UniProt:Q96EB6","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"low","notes":"P
roposed NAD+ -> SIRT1 activation step; inferred for acipimox from AIMM rationale, not directly demonstrated with acipimox.","_p2":"t2"}
{"id":"pn_pgc1a","label":"PGC-1alpha
(PPARGC1A)","layer":6,"kind":"transcription_factor","primary_id":"UniProt:Q9UBK2","xrefs":{"HGNC":"HGNC:9237"},"identity_status":"verified","tier":"secondary","mechanism_
confidence":"low","notes":"Bidirectional/context-dependent: up with 2-wk acipimox + NEFA rebound (van de Weijer); paradoxically DOWN with sustained FFA lowering (Bajaj
2007).","_p2":"t2"}
{"id":"pn_mito_biog","label":"Mitochondrial biogenesis / nuclear-encoded mito gene
transcription","layer":7,"kind":"cellular_process","primary_id":"GO:0007005","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"moderate
","notes":"Up-regulated nuclear-encoded mito gene sets, ETC complex I/II protein, Hsp60, mitonuclear imbalance (possible UPRmt).","_p2":"t2"}
{"id":"pn_mito_func","label":"↑ Skeletal-muscle mitochondrial respiration / ATP
synthesis","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"primary","mechanism_confidence":"moderate","notes":"Short-term
(2 wk) ↑ respiration/ATP; but null at 6 mo (Makimura) and in sarcopenia (McDonald). Time/population dependent.","_p2":"t2"}
{"id":"pn_ecm_genes","label":"Extracellular-matrix genes (collagen I/III, CTGF,
TGF-β1)","layer":6,"kind":"gene","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"moderate","notes":"Markedly
up-regulated in muscle with sustained FFA lowering (collagen I 82×, III 21×, CTGF 2.5×, TGF-β1 2.95×); potential pro-fibrotic signal.","_p2":"t2"}
{"id":"pn_mito_myopathy","label":"Mitochondrial myopathy (investigational
treatment)","layer":10,"kind":"indication","primary_id":"MONDO:0004553","xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes"
:"AIMM trial (250 mg TID × 12 wk, primary outcome muscle ATP); results not yet published. Investigational only.","_p2":"t2"}
{"id":"pn_ca","label":"Carbonic anhydrase (hCA
I-XIV)","layer":2,"kind":"enzyme","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"moderate","notes":"Newly
characterized off-target: carboxylate coordinates active-site Zn2+, N-oxide H-bonds proton-shuttle His.","_p2":"t2"}
{"id":"pn_microglia","label":"Microglia / Ly-6C-low
monocyte-macrophage","layer":8,"kind":"cell_tissue","primary_id":"CL:0000129","xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"moderat
e","notes":"HCA2/GPR109A in brain is expressed selectively by microglia (and infiltrating monocytes); site of CNS class effects.","_p2":"t2"}
{"id":"pn_m2_shift","label":"Microglial M1→M2 (pro- to anti-inflammatory)
polarization","layer":7,"kind":"cellular_process","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"moderate","notes"
:"Via AKT/PPARγ activation and NF-κB inhibition; shown for niacin/BHB at HCA2.","_p2":"t2"}
{"id":"pn_nfkb","label":"NF-κB","layer":6,"kind":"transcription_factor","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confiden
ce":"moderate","notes":"GPR109A activation inhibits NF-κB in microglia (BHB effect abolished by GPR109A knockdown).","_p2":"t2"}
{"id":"pn_neuroinflam","label":"↓ Neuroinflammation / oxidative stress
(brain)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"moderate","notes":"Direct
acipimox data in high-fat-diet rats; class-consistent with niacin/HCA2.","_p2":"t2"}
{"id":"pn_5ht","label":"Brain serotonin (5-HT) tone /
metabolism","layer":4,"kind":"second_messenger","primary_id":"ChEBI:28790","xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":
"Acipimox restored 5-HT metabolism in hypothalamus, midbrain, cortex in HFD rats (single group).","_p2":"t2"}
{"id":"pn_5ht1a","label":"5-HT1A receptor
expression","layer":6,"kind":"gene","primary_id":"HGNC:5286","xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Restored/norm
alized 5-HT1A receptor expression in HFD rat brain (Manzoor & Samad 2025).","_p2":"t2"}
{"id":"pn_ache","label":"Acetylcholinesterase
(AChE)","layer":5,"kind":"enzyme","primary_id":"UniProt:P22303","xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Acipimox
normalized (restored) AChE activity in HFD-fed rat brain; direction of net effect context-dependent.","_p2":"t2"}
{"id":"pn_antidep","label":"Antidepressant-like / mood
effect","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Reduced
immobility in FST/TST in HFD rats; a single research group, suprapharmacological doses, unreplicated.","_p2":"t2"}
{"id":"pn_cognition","label":"Improved spatial memory /
cognition","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Morris
water maze/Y-maze improvement in HFD rats; preclinical only.","_p2":"t2"}
{"id":"pn_pd_neuro","label":"Dopaminergic neuroprotection (Parkinson's,
hypothesized)","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"unverified","tier":"minor","mechanism_confidence":"low","notes":"No
direct acipimox study; inferred from niacin/HCA2 microglial neuroprotection (M1→M2, DA-neuron sparing).","_p2":"t2"}
{"id":"pn_sleep","label":"Sleep disturbance / vivid dreams
(nightmares)","layer":10,"kind":"adverse_effect","primary_id":"MedDRA:10022437","xrefs":null,"identity_status":"unverified","tier":"minor","mechanism_confidence":"low","n
otes":"Class effect: niacin label lists insomnia; PD niacin report cites nightmares. No direct acipimox report found.","_p2":"t2"}
{"id":"pn_dili","label":"Severe drug-induced liver
injury","layer":10,"kind":"adverse_effect","primary_id":"MedDRA:10072268","xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"
Single case report: acipimox + telmisartan co-administration; resolved on withdrawal. Trials generally showed no LFT changes.","_p2":"t2"}
{"id":"pn_hypo_vaso","label":"Hypoglycemia with vasovagal response
(T1DM)","layer":10,"kind":"adverse_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"secondary","mechanism_confidence":"low","notes":"A 7-day
T1DM trial was terminated early after a severe hypoglycemia/vasovagal SAE; concern re: reduced FFA substrate during hypoglycemia.","_p2":"t2"}
{"id":"pn_glucagon","label":"↑ Basal
glucagon","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"low","notes":"Elevated basal
serum glucagon in hypopituitary patients; a counter-regulatory response.","_p2":"t2"}
{"id":"pn_rct_down","label":"↓ Reverse cholesterol transport (cholesterol efflux, pre-β HDL,
PLTP)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"moderate","notes":"Short-term
acipimox decreased plasma cholesterol efflux capacity, pre-β HDL and PLTP activity — potentially adverse despite HDL-C rise.","_p2":"t2"}
{"id":"pn_neutrophil_inflam","label":"↓ Insulin-associated neutrophilic
inflammation","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Acipimox
lowered circulating insulin and neutrophilic inflammation in metabolic syndrome; not a direct neutrophil-GPR109A effect (receptor present but non-functional to acipimox
in vitro).","_p2":"t2"}
{"id":"pn_fat_ox_down","label":"↓ Whole-body fat oxidation / shift to carbohydrate oxidation
(exercise)","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"moderate","notes":"In NIDDM,
acipimox-induced NEFA lowering reduces lipid oxidation and shifts substrate use toward carbohydrate during moderate exercise; a direct metabolic consequence of the FFA
fall.","_p2":"t3"}
{"id":"pn_ldl_affinity","label":"↑ LDL-receptor affinity / larger, less-dense LDL
particles","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"minor","mechanism_confidence":"moderate","notes":"After
acipimox in type IV hyperlipidemia, LDL particles are larger/less dense and bind their receptor with higher affinity — a qualitative lipoprotein change beyond the
quantitative LDL-C fall.","_p2":"t3"}
{"id":"pn_antioxidant","label":"↓ Lipid peroxidation / ↑ antioxidant system / ↓ endogenous
intoxication","layer":9,"kind":"phenotype","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"One-month
olbetam course improved LPO, antioxidant-system and endogenous-intoxication parameters in peripheral-artery atherosclerosis obliterans (small uncontrolled Ukrainian
study).","_p2":"t3"}
{"id":"pn_atheroprotect","label":"↓ Atherosclerosis / ↑ plaque
stability","layer":10,"kind":"clinical_effect","primary_id":null,"xrefs":null,"identity_status":"tentative","tier":"minor","mechanism_confidence":"low","notes":"Acipimox
attenuated atherosclerotic lesion burden and enhanced plaque stability in ApoE-deficient mice on a palmitate-rich diet; preclinical only.","_p2":"t3"}
{"id":"pn_fdg_pet","label":"FDG-PET myocardial viability imaging optimization (clinical
use)","layer":10,"kind":"indication","primary_id":null,"xrefs":null,"identity_status":"verified","tier":"secondary","mechanism_confidence":"moderate","notes":"Acipimox
lowers plasma NEFA, forcing myocardial glucose uptake and improving 18F-FDG image quality; used alone or with insulin clamp for cardiac PET viability studies.","_p2":"t3"}
## GRAPH2 edges
{"$graph1":"edges/e1"}
{"id":"e2","source":"n_acipimox","target":"n_hcar2","type":"agonist","sign":1,"quant":{"metric":"EC50","value":"2.6-6","unit":"µM","assay":"Gi1 activation / cAMP / GTP
turnover","species":"human"},"selectivity":{"fold":"~10-40x","vs":"niacin (EC50 0.06-0.25 µM)","note":"Full agonist but lower potency than niacin in G-protein, cAMP and
βarrestin assays."},"condition":{"applies_when":"all
routes","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"recombinant HCAR2 / cryo-EM
complex","citations":[{"$citation":"C2"},{"$citation":"C3"}],"inferred":false},"tier":"secondary","salience":1,"collapsed":false,"hidden_members":[],"feedback":false,"ble
nd_emergent":false,"notes":"Primary molecular target; binds orthosteric pocket via salt bridge to R111(3.36), H-bond to Y284(7.43).","_tier0":"primary"}
{"id":"e3","source":"n_acipimox","target":"n_hcar3","type":"agonist","sign":1,"quant":null,"selectivity":{"fold":null,"vs":"HCA2","note":"Activates both HCA2 and HCA3 but
preferentially HCA2."},"condition":{"applies_when":"supratherapeutic/in
vitro","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"GTP turnover
assay","citations":[{"$citation":"C2"}],"inferred":false},"tier":"secondary","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Off-target; no distinct downstream phenotype mapped for acipimox.","_tier0":"minor"}
{"id":"e4","source":"n_hcar2","target":"n_gi","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thr
eshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"recombinant + native adipocyte
membranes","citations":[{"$citation":"C4"},{"$citation":"C5"}],"inferred":false},"tier":"secondary","salience":0.95,"collapsed":false,"hidden_members":[],"feedback":false
,"blend_emergent":false,"notes":"Pertussis-toxin-sensitive Gi/o coupling.","_tier0":"primary"}
{"id":"e5","source":"n_hcar2","target":"n_adipocyte","type":"component_of","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_th
reshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"expression
profiling","citations":[{"$citation":"C4"}],"inferred":false},"tier":"secondary","salience":0.7,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Receptor expressed on white/brown adipocytes; site of antilipolysis.","_tier0":"primary"}
{"$graph1":"edges/e6"}
{"$graph1":"edges/e7"}
{"id":"e8","source":"n_gi","target":"n_ac","type":"inhibits_enzyme","sign":-1,"quant":{"metric":"half-maximal adenylate cyclase
inhibition","value":"~10","unit":"µmol/l","assay":"adenylate cyclase / high-affinity GTPase,
Na+-amplified","species":"rat"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat
/human","system":"fat cell membranes","citations":[{"$citation":"C29"},{"$citation":"C4"}],"inferred":false},"tier":"secondary","salience":0.9,"collapsed":false,"hidden_m
embers":[],"feedback":false,"blend_emergent":false,"notes":"Pertussis-toxin-abolished inhibition of adenylate
cyclase.","_rev":[{"turn":"t3","field":"quant","from":null,"to":{"metric":"half-maximal adenylate cyclase inhibition","value":"~10","unit":"µmol/l","assay":"adenylate
cyclase / high-affinity GTPase, Na+-amplified","species":"rat"},"applied":true,"reason":"Primary biochemical study directly quantifies acipimox inhibition of adenylate
cyclase via a GTP-dependent (Gi) process, replacing reliance on a
review.","citations":[{"$citation":"C29"}]},{"turn":"t3","field":"evidence.citations","from":[{"id":null,"title":"Future of GPR109A agonists in the treatment of
dyslipidaemia","year":2011}],"to":[{"id":"PMID:6140925","title":"Inhibition of adenylate cyclase and stimulation of a high affinity GTPase by the antilipolytic agents,
nicotinic acid, acipimox and various related compounds","year":1983},{"id":null,"title":"Future of GPR109A agonists in the treatment of
dyslipidaemia","year":2011}],"applied":true,"reason":"Add the primary source that demonstrated GTP-dependent adenylate cyclase inhibition and GTPase stimulation by
acipimox itself.","citations":[{"$citation":"C29"}]}],"_tier0":"primary"}
{"id":"e9","source":"n_gi","target":"n_gbg","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"CHO-K1 / A431
cells","citations":[{"$citation":"C5"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"Gβγ dissociation drives ERK1/2 and Ca2+ responses.","_tier0":"secondary"}
{"id":"e10","source":"n_ac","target":"n_camp","type":"decreases_level","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thres
hold":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"isolated
adipocytes","citations":[{"$citation":"C8"}],"inferred":false},"tier":"secondary","salience":0.9,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Acipimox reduces isoproterenol-stimulated cAMP concentration-dependently.","_tier0":"primary"}
{"id":"e11","source":"n_camp","target":"n_pka","type":"upstream_activates","sign":1,"quant":{"metric":"PKA activity ratio reduction
threshold","value":"≥0.5","unit":"µmol/l acipimox","assay":"PKA activity
ratio","species":"rat"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"rat","syste
m":"isolated adipocytes","citations":[{"$citation":"C8"}],"inferred":false},"tier":"secondary","salience":0.85,"collapsed":false,"hidden_members":[],"feedback":false,"ble
nd_emergent":false,"notes":"Falling cAMP lowers cAMP-dependent PKA activity.","_tier0":"primary"}
{"id":"e12","source":"n_pka","target":"n_hsl","type":"phosphorylates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_thresho
ld":null},"via":null,"evidence":{"grade":"E4","species":"rat","system":"isolated
adipocytes","citations":[{"$citation":"C8"}],"inferred":false},"tier":"secondary","salience":0.85,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Reduced PKA phosphorylation redistributes HSL from lipid droplet back to cytosol.","_tier0":"primary"}
{"id":"e13","source":"n_hsl","target":"n_lipolysis","type":"activates_enzyme","sign":1,"quant":{"metric":"near-basal lipolysis","value":"~10","unit":"µmol/l
acipimox","assay":"glycerol release","species":"rat"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grad
e":"E4","species":"rat","system":"isolated
adipocytes","citations":[{"$citation":"C8"}],"inferred":false},"tier":"secondary","salience":0.9,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Reduced HSL association with triacylglycerol substrate suppresses lipolysis.","_tier0":"primary"}
{"id":"e14","source":"n_lipolysis","target":"n_ffa_down","type":"decreases_level","sign":1,"quant":{"metric":"fasting FFA
reduction","value":"60-70","unit":"%","assay":"plasma FFA","species":"human"},"selectivity":null,"condition":{"applies_when":"acute
dosing","route":"PO","dose_threshold":"250 mg"},"via":null,"evidence":{"grade":"E1","species":"human","system":"randomized crossover clamp
studies","citations":[{"$citation":"C9"},{"$citation":"C4"}],"inferred":false},"tier":"primary","salience":1,"collapsed":false,"hidden_members":[],"feedback":false,"blend
_emergent":false,"notes":"Central mechanistic hub. Note paradoxical NEFA RISE/rebound in type 1 diabetes and after single doses; sign refers to the intended antilipolytic
direction only.","_rev":[{"turn":"t2","field":"notes","from":"Central mechanistic hub; sign=1 because reduced lipolysis lowers FFA.","to":"Central mechanistic hub. Note
paradoxical NEFA RISE/rebound in type 1 diabetes and after single doses; sign refers to the intended antilipolytic direction only.","applied":true,"reason":"Direct T1DM
data show a paradoxical NEFA rise, not the expected fall.","citations":[{"$citation":"C30"}]}]}
{"id":"e15","source":"n_gbg","target":"n_erk","type":"upstream_activates","sign":1,"quant":{"metric":"ERK1/2
peak","value":"~5","unit":"min","assay":"phospho-ERK","species":"human"},"selectivity":null,"condition":{"applies_when":"skin/immune
cells","route":null,"dose_threshold":null},"via":"PKC and MMP/EGFR transactivation","evidence":{"grade":"E4","species":"human","system":"CHO-K1/A431
cells","citations":[{"$citation":"C5"}],"inferred":false},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"not
es":"ERK/internalization arm associated with flushing, distinct from antilipolysis.","_tier0":"secondary"}
{"$graph1":"edges/e16"}
{"id":"e17","source":"n_hcar2","target":"n_cox","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"epidermis; COX-1 early
(Langerhans), COX-2 late (keratinocyte)","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"Gpr109a-/- and COX inhibitor
studies","citations":[{"$citation":"C7"},{"$citation":"C11"}],"inferred":false},"tier":"primary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"bl
end_emergent":false,"notes":"On-target skin arm; class effect for HCA2 agonists including acipimox.","_tier0":"secondary"}
{"id":"e18","source":"n_cox","target":"n_pg_synth","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dos
e_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse/human","system":"isolated keratinocytes/Langerhans
cells","citations":[{"$citation":"C12"},{"$citation":"C7"}],"inferred":false},"tier":"primary","salience":0.55,"collapsed":false,"hidden_members":[],"feedback":false,"ble
nd_emergent":false,"notes":"COX generates PGD2 (Langerhans) and PGE2 (keratinocytes).","_tier0":"secondary"}
{"$graph1":"edges/e19"}
{"$graph1":"edges/e20"}
{"$graph1":"edges/e21"}
{"id":"e22","source":"n_vldl_down","target":"n_treat_htg","type":"treats","sign":1,"quant":{"metric":"triglyceride reduction","value":"~43","unit":"%","assay":"serum
TG","species":"human"},"selectivity":null,"condition":{"applies_when":"chronic dosing 500-750
mg/day","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"human","system":"clinical trials (type II/IV/V
hyperlipoproteinemia)","citations":[{"$citation":"C16"},{"$citation":"C17"},{"$citation":"C31"},{"$citation":"C32"}],"inferred":false},"tier":"primary","salience":0.9,"co
llapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Approved indication; comparable to niacin in TG lowering with fewer side
effects.","_rev":[{"turn":"t3","field":"evidence.citations","from":[{"id":"PMID:2676653","title":"Results of a Phase IV Study Carried Out With Acipimox in Type II
Diabetic Patients With Concomitant Hyperlipoproteinaemia","year":1989},{"id":"PMID:1940776","title":"A Comparison Between Nicotinic Acid and Acipimox in
Hypertriglyceridaemia--Effects on Serum Lipids, Lipoproteins, Glucose Tolerance and Tolerability","year":1991}],"to":[{"id":"PMID:2676653","title":"Results of a Phase IV
Study Carried Out With Acipimox in Type II Diabetic Patients With Concomitant Hyperlipoproteinaemia","year":1989},{"id":"PMID:1940776","title":"A Comparison Between
Nicotinic Acid and Acipimox in Hypertriglyceridaemia--Effects on Serum Lipids, Lipoproteins, Glucose Tolerance and
Tolerability","year":1991},{"id":"PMID:3281679","title":"Plasma lipid lowering activity of acipimox in patients with type II and type IV hyperlipoproteinemia. Results of
a multicenter trial","year":1988},{"id":"PMID:9147709","title":"Comparative study of acipimox and pravastatin in patients with combined
hyperlipidemia","year":1997}],"applied":true,"reason":"Add two further multicenter/comparative trials confirming TG reduction (type IV ~34%; combined hyperlipidemia)
without glucose worsening.","citations":[{"$citation":"C31"},{"$citation":"C32"}]}]}
{"id":"e23","source":"n_vldl_down","target":"n_ldl_down","type":"decreases_level","sign":1,"quant":{"metric":"total cholesterol
reduction","value":"~18","unit":"%","assay":"serum
cholesterol","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E1","species":"hum
an","system":"clinical trials","citations":[{"$citation":"C16"},{"$citation":"C18"}],"inferred":false},"tier":"primary","salience":0.5,"collapsed":false,"hidden_members":
[],"feedback":false,"blend_emergent":false,"notes":"Modest indirect LDL-C/total cholesterol reduction.","_tier0":"secondary"}
{"id":"e24","source":"n_vldl_down","target":"n_hdl_up","type":"increases_level","sign":1,"quant":{"metric":"HDL-C
increase","value":"~15","unit":"%","assay":"HDL-C","species":"human"},"selectivity":null,"condition":{"applies_when":null,"route":null,"dose_threshold":null},"via":null,"
evidence":{"grade":"E1","species":"human","system":"clinical
trials","citations":[{"$citation":"C16"},{"$citation":"C19"}],"inferred":false},"tier":"primary","salience":0.5,"collapsed":false,"hidden_members":[],"feedback":false,"bl
end_emergent":false,"notes":"HDL-C rise associated with reduced VLDL/TG flux.","_tier0":"secondary"}
{"id":"e25","source":"n_ffa_down","target":"n_insulin_sens","type":"causes","sign":1,"quant":{"metric":"insulin-stimulated glucose
uptake","value":">2-fold","unit":"clamp","assay":"euglycemic-hyperinsulinemic clamp","species":"human"},"selectivity":null,"condition":{"applies_when":"acute/overnight
dosing","route":"PO","dose_threshold":"250 mg"},"via":null,"evidence":{"grade":"E1","species":"human","system":"randomized clamp
studies","citations":[{"$citation":"C9"},{"$citation":"C20"},{"$citation":"C33"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":false,"hidden_members":[],
"feedback":false,"blend_emergent":false,"notes":"Acute FFA lowering improves clamp glucose uptake; a 6-month trial found improved fasting glucose but no change in clamp
uptake.","_rev":[{"turn":"t3","field":"evidence.citations","from":[{"id":"PMID:10480616","title":"Overnight Lowering of Free Fatty Acids With Acipimox Improves Insulin
Resistance and Glucose Tolerance in Obese Diabetic and Nondiabetic Subjects","year":1999},{"id":"PMID:24353180","title":"Chronic Reduction of Plasma Free Fatty Acid
Improves Mitochondrial Function and Whole-Body Insulin Sensitivity in Obese and Type 2 Diabetic Individuals","year":2014}],"to":[{"id":"PMID:10480616","title":"Overnight
Lowering of Free Fatty Acids With Acipimox Improves Insulin Resistance and Glucose Tolerance in Obese Diabetic and Nondiabetic
Subjects","year":1999},{"id":"PMID:24353180","title":"Chronic Reduction of Plasma Free Fatty Acid Improves Mitochondrial Function and Whole-Body Insulin Sensitivity in
Obese and Type 2 Diabetic Individuals","year":2014},{"id":"PMID:16940448","title":"Improved triglycerides and insulin sensitivity with 3 months of acipimox in human
immunodeficiency virus-infected patients with hypertriglyceridemia","year":2006}],"applied":true,"reason":"Placebo-controlled 3-month trial in HIV-associated
hypertriglyceridemia shows improved insulin sensitivity, extending the FFA↓→insulin-sensitivity edge to a chronic-dosing, distinct
population.","citations":[{"$citation":"C33"}]}]}
{"$graph1":"edges/e26"}
{"id":"e27","source":"n_ffa_down","target":"n_gh_up","type":"causes","sign":1,"quant":{"metric":"GH AUC","value":"up to ~7-fold vs placebo (GH
alone)","unit":null,"assay":"serum GH","species":"human"},"selectivity":null,"condition":{"applies_when":"acute dosing","route":"PO","dose_threshold":"250
mg"},"via":null,"evidence":{"grade":"E2","species":"human","system":"GHRH/secretagogue provocation
studies","citations":[{"$citation":"C22"},{"$citation":"C34"},{"$citation":"C23"}],"inferred":false},"tier":"secondary","salience":0.5,"collapsed":false,"hidden_members":
[],"feedback":false,"blend_emergent":false,"notes":"FFA depression relieves FFA-mediated inhibition of
somatotrophs.","_rev":[{"turn":"t3","field":"evidence.citations","from":[{"id":"PMID:8772549","title":"Acipimox-Mediated Plasma Free Fatty Acid Depression Per Se
Stimulates Growth Hormone (GH) Secretion in Normal Subjects and Potentiates the Response to Other GH-releasing
Stimuli","year":1996},{"id":"PMID:8923850","title":"Restoration of Growth Hormone (GH) Response to GH-releasing Hormone in Elderly and Obese Subjects by Acute
Pharmacological Reduction of Plasma Free Fatty Acids","year":1996}],"to":[{"id":"PMID:8772549","title":"Acipimox-Mediated Plasma Free Fatty Acid Depression Per Se
Stimulates Growth Hormone (GH) Secretion in Normal Subjects and Potentiates the Response to Other GH-releasing
Stimuli","year":1996},{"id":"PMID:8772550","title":"Impaired growth hormone secretion in obese subjects is partially reversed by acipimox-mediated plasma free fatty acid
depression","year":1996},{"id":"PMID:8923850","title":"Restoration of Growth Hormone (GH) Response to GH-releasing Hormone in Elderly and Obese Subjects by Acute
Pharmacological Reduction of Plasma Free Fatty Acids","year":1996}],"applied":true,"reason":"Add obese-subject trial showing FFA depression by acipimox partially reverses
the impaired GH secretion of obesity, strengthening the FFA↓→GH↑ edge in a distinct population.","citations":[{"$citation":"C34"}]}]}
{"$graph1":"edges/e28"}
{"id":"e29","source":"n_adipo_secr","target":"n_adipo_up","type":"increases_level","sign":1,"quant":{"metric":"adiponectin change","value":"+668","unit":"ng/mL
(6-month)","assay":"plasma adiponectin","species":"human"},"selectivity":null,"condition":{"applies_when":"chronic dosing","route":"PO","dose_threshold":"250 mg TID x 6
mo"},"via":null,"evidence":{"grade":"E1","species":"human","system":"6-month RCT in
obesity","citations":[{"$citation":"C24"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"CONFLICT: acute lipolysis inhibition instead reduced adiponectin (PMID:23811808).","_tier0":"minor"}
{"$graph1":"edges/e30"}
{"$graph1":"edges/e31"}
{"$graph1":"edges/e32"}
{"id":"e33","source":"n_acipimox","target":"n_myopathy","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":"PO","do
se_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"narrative/observational
review","citations":[{"$citation":"C27"}],"inferred":false},"tier":"secondary","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Class-attributed (shared with niacin), risk increased with concomitant statins/fibrates; acipimox-specific incidence not well quantified. Distinct from the
NAD+/mitochondrial benefit being tested for mitochondrial MYOPATHY (AIMM), which is a therapeutic, not toxic, muscle
effect.","_rev":[{"turn":"t2","field":"notes","from":"Class-attributed (shared with niacin); acipimox-specific incidence not well quantified.","to":"Class-attributed
(shared with niacin), risk increased with concomitant statins/fibrates; acipimox-specific incidence not well quantified. Distinct from the NAD+/mitochondrial benefit
being tested for mitochondrial MYOPATHY (AIMM), which is a therapeutic, not toxic, muscle effect.","applied":true,"reason":"Disambiguate class myopathy adverse effect
from the investigational mitochondrial-myopathy benefit now added.","citations":[{"$citation":"C35"}]}],"_tier0":"minor"}
{"$graph1":"edges/e34"}
{"$graph1":"edges/e35"}
{"id":"p1","source":"n_acipimox","target":"pn_nadplus","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"GPR109A-independent
NAD+-precursor arm","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human/mouse","system":"C2C12
myotubes","citations":[{"$citation":"C36"}],"inferred":false},"tier":"secondary","salience":0.6,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Human skeletal-muscle NAD+ NOT increased in sarcopenia (McDonald 2025) — conflicting.","_p2":"t2","_tier0":"primary"}
{"id":"p2","source":"pn_nadplus","target":"pn_sirt1","type":"activates_enzyme","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dos
e_threshold":null},"via":null,"evidence":{"grade":"E6","species":"human","system":"proposed pathway (AIMM
rationale)","citations":[{"$citation":"C35"}],"inferred":true},"tier":"minor","salience":0.3,"collapsed":true,"hidden_members":["pn_sirt1"],"feedback":false,"blend_emerge
nt":false,"notes":"Inferred NAD+->SIRT1 step; not demonstrated with acipimox directly.","_p2":"t2","_tier0":"secondary"}
{"id":"p3","source":"pn_sirt1","target":"pn_pgc1a","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,"dos
e_threshold":null},"via":"deacetylation","evidence":{"grade":"E6","species":"human","system":"proposed
pathway","citations":[{"$citation":"C35"}],"inferred":true},"tier":"minor","salience":0.3,"collapsed":true,"hidden_members":["pn_pgc1a"],"feedback":false,"blend_emergent"
:false,"notes":"Inferred SIRT1->PGC-1α deacetylation step.","_p2":"t2","_tier0":"secondary"}
{"id":"p4","source":"pn_pgc1a","target":"pn_mito_biog","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":null,
"dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"T2DM muscle biopsy
transcriptomics","citations":[{"$citation":"C36"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emerg
ent":false,"notes":"Up-regulated nuclear-encoded mito gene sets and ETC complex protein.","_p2":"t2"}
{"id":"p5","source":"n_acipimox","target":"pn_mito_func","type":"causes","sign":1,"quant":{"metric":"mito ATP synthesis
increase","value":">50","unit":"%","assay":"31P-MRS / ex vivo respirometry","species":"human"},"selectivity":null,"condition":{"applies_when":"short-term (12 d - 2 wk),
T2DM/obese","route":"PO","dose_threshold":"250 mg TID"},"via":"NAD+/SIRT1/PGC-1α (collapsed)","evidence":{"grade":"E1","species":"human","system":"randomized crossover
trials","citations":[{"$citation":"C36"},{"$citation":"C20"}],"inferred":false},"tier":"primary","salience":0.7,"collapsed":true,"hidden_members":["pn_sirt1","pn_pgc1a"],
"feedback":false,"blend_emergent":false,"notes":"Positive short-term; NULL at 6 mo (Makimura PMID:26691888) and in sarcopenia (McDonald 2025) — time/population
dependent.","_p2":"t2"}
{"id":"p6","source":"pn_mito_func","target":"pn_mito_myopathy","type":"treats","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"investigational;
efficacy unproven","route":"PO","dose_threshold":"250 mg TID"},"via":null,"evidence":{"grade":"E6","species":"human","system":"ongoing RCT (AIMM), results
pending","citations":[{"$citation":"C35"}],"inferred":true},"tier":"minor","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"No efficacy data yet; graded E6 as hypothesis under test.","_p2":"t2","_tier0":"secondary"}
{"id":"p7","source":"n_acipimox","target":"pn_pgc1a","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"2-wk dosing with NEFA
rebound (T2DM)","route":"PO","dose_threshold":"250 mg TID"},"via":null,"evidence":{"grade":"E2","species":"human","system":"T2DM muscle
biopsy","citations":[{"$citation":"C36"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Paradox arm A: increased nuclear-encoded mito genes.","_p2":"t2","_tier0":"minor"}
{"id":"p8","source":"n_acipimox","target":"pn_pgc1a","type":"expression_down","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"sustained FFA
lowering (insulin-resistant, FH+ T2DM)","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"muscle biopsy
microarray","citations":[{"$citation":"C37"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":
false,"notes":"Paradox arm B: PGC-1α and nuclear-encoded mito genes DECREASED — disjoint condition from p7.","_p2":"t2","_tier0":"minor"}
{"id":"p9","source":"n_acipimox","target":"pn_ecm_genes","type":"expression_up","sign":1,"quant":{"metric":"collagen I / III / CTGF / TGF-β1","value":"82 / 21 / 2.5 /
2.95","unit":"fold","assay":"muscle microarray/qPCR","species":"human"},"selectivity":null,"condition":{"applies_when":"sustained FFA
lowering","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"muscle
biopsy","citations":[{"$citation":"C37"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Potential pro-fibrotic ECM signature.","_p2":"t2"}
{"id":"p10","source":"n_acipimox","target":"pn_ca","type":"inhibits_enzyme","sign":-1,"quant":{"metric":"Ki","value":"low-micromolar","unit":"µM","assay":"stopped-flow
CO2 hydration; hCA I-XIV","species":"human"},"selectivity":{"fold":null,"vs":"isoform-dependent","note":"Carboxylate coordinates Zn2+; N-oxide H-bonds proton
shuttle."},"condition":{"applies_when":"off-target, in
vitro","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E4","species":"human","system":"recombinant carbonic anhydrase
isoforms","citations":[{"$citation":"C38"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fa
lse,"notes":"Newly described off-target; clinical relevance unknown.","_p2":"t2","_tier0":"minor"}
{"id":"p11","source":"n_hcar2","target":"pn_microglia","type":"component_of","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"CNS; up-regulated by
inflammation","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"BAC-transgenic reporter,
scRNA-seq","citations":[{"$citation":"C39"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"Brain HCA2 is microglia-selective; basis for CNS class effects.","_p2":"t2"}
{"id":"p12","source":"n_hcar2","target":"pn_m2_shift","type":"upstream_activates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"microglia","route"
:null,"dose_threshold":null},"via":"AKT/PPARγ","evidence":{"grade":"E3","species":"mouse","system":"LPS PD model, microglia-specific HCA2
cKO","citations":[{"$citation":"C40"}],"inferred":false},"tier":"secondary","salience":0.35,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,
"notes":"Demonstrated with niacin at HCA2; extrapolated to acipimox as same-receptor full agonist.","_p2":"t2"}
{"id":"p13","source":"n_hcar2","target":"pn_nfkb","type":"upstream_inhibits","sign":-1,"quant":null,"selectivity":null,"condition":{"applies_when":"microglia","route":nul
l,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"rat","system":"primary microglia, GPR109A
knockdown","citations":[{"$citation":"C41"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":f
alse,"notes":"GPR109A knockdown abolished NF-κB suppression.","_p2":"t2"}
{"id":"p14","source":"pn_m2_shift","target":"pn_neuroinflam","type":"decreases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":null,"route":nu
ll,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"LPS neurodegeneration
model","citations":[{"$citation":"C40"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false
,"notes":"M2 shift lowers pro-inflammatory cytokines/iNOS.","_p2":"t2"}
{"id":"p15","source":"n_acipimox","target":"pn_neuroinflam","type":"decreases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"high-fat-diet
rats","route":"PO","dose_threshold":"25-50 mg/kg"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"HFD
model","citations":[{"$citation":"C42"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Direct acipimox data; single group, suprapharmacological dose, unreplicated.","_p2":"t2"}
{"id":"p16","source":"n_acipimox","target":"pn_5ht","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"HFD
rats","route":"PO","dose_threshold":"25-50
mg/kg"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"hypothalamus/midbrain/cortex","citations":[{"$citation":"C43"}],"inferred":false},"tier":"minor","sa
lience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Restored 5-HT metabolism.","_p2":"t2"}
{"id":"p17","source":"n_acipimox","target":"pn_5ht1a","type":"expression_up","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"HFD
rats","route":"PO","dose_threshold":"25-50 mg/kg"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"brain
immunoassay","citations":[{"$citation":"C42"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fal
se,"notes":"Normalized 5-HT1A receptor expression.","_p2":"t2"}
{"id":"p18","source":"n_acipimox","target":"pn_ache","type":"inhibits_enzyme","sign":0,"quant":null,"selectivity":null,"condition":{"applies_when":"HFD
rats","route":"PO","dose_threshold":"25-50 mg/kg"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"brain
homogenate","citations":[{"$citation":"C42"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":fals
e,"notes":"Restored/normalized AChE activity; net direction context-dependent (sign 0).","_p2":"t2"}
{"id":"p19","source":"n_acipimox","target":"pn_antidep","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"HFD
rats","route":"PO","dose_threshold":"25-50
mg/kg"},"via":"pn_5ht","evidence":{"grade":"E3","species":"rat","system":"FST/TST","citations":[{"$citation":"C43"}],"inferred":false},"tier":"minor","salience":0.25,"col
lapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"notes":"Preclinical antidepressant-like effect; not established clinically.","_p2":"t2"}
{"id":"p20","source":"n_acipimox","target":"pn_cognition","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"HFD
rats","route":"PO","dose_threshold":"25-50 mg/kg"},"via":null,"evidence":{"grade":"E3","species":"rat","system":"Morris water maze /
Y-maze","citations":[{"$citation":"C42"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Preclinical only.","_p2":"t2"}
{"id":"p21","source":"n_acipimox","target":"pn_pd_neuro","type":"ameliorates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"hypothesized from
niacin/HCA2 class","route":null,"dose_threshold":null},"via":"pn_microglia","evidence":{"grade":"E6","species":"human","system":"extrapolation from niacin/HCA2 microglial
neuroprotection","citations":[{"$citation":"C40"}],"inferred":true},"tier":"minor","salience":0.15,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent"
:false,"notes":"No direct acipimox PD study; mechanistic basis = shared microglial HCA2 agonism (niacin improves UPDRS-III in an open trial).","_p2":"t2"}
{"id":"p22","source":"n_acipimox","target":"pn_sleep","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"hypothesized class
effect","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E6","species":"human","system":"niacin class (label + PD case
report)","citations":[{"$citation":"C44"}],"inferred":true},"tier":"minor","salience":0.1,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Niacin label lists insomnia; nightmares reported with niacin in PD. No acipimox-specific report found — inferred class effect.","_p2":"t2"}
{"id":"p23","source":"n_acipimox","target":"pn_dili","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"with telmisartan
co-administration","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"single case
report","citations":[{"$citation":"C45"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Single case; trials generally reported no LFT changes.","_p2":"t2"}
{"id":"p24","source":"n_acipimox","target":"pn_hypo_vaso","type":"adverse_effect","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"type 1
diabetes","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"T1DM RCT terminated early for
SAE","citations":[{"$citation":"C30"}],"inferred":false},"tier":"secondary","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Severe hypoglycemia/vasovagal SAE; concern re: reduced FFA substrate for myocardium during hypoglycemia.","_p2":"t2"}
{"id":"p25","source":"n_ffa_down","target":"pn_glucagon","type":"increases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"hypopituitary
patients, basal state","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"crossover metabolic
study","citations":[{"$citation":"C46"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Counter-regulatory glucagon rise.","_p2":"t2"}
{"id":"p26","source":"n_acipimox","target":"pn_rct_down","type":"worsens","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"short-term (24 h)
dosing","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"T2DM + healthy, cholesterol efflux
assay","citations":[{"$citation":"C47"}],"inferred":false},"tier":"minor","salience":0.25,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Decreased efflux capacity, pre-β HDL and PLTP — offsets the HDL-C rise; potentially adverse.","_p2":"t2"}
{"id":"p27","source":"n_acipimox","target":"pn_neutrophil_inflam","type":"decreases_level","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"metabolic
syndrome","route":"PO","dose_threshold":null},"via":"lowered circulating insulin","evidence":{"grade":"E2","species":"human","system":"metabolic syndrome cohort + in
vitro neutrophils","citations":[{"$citation":"C48"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergen
t":false,"notes":"Indirect (via insulin lowering); neutrophil GPR109A present but non-functional to acipimox 5-500 µM in vitro.","_p2":"t2"}
{"id":"p28","source":"n_ffa_down","target":"pn_fat_ox_down","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"moderate exercise,
NIDDM","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"indirect calorimetry + intermediary metabolites, randomized
crossover (n=10)","citations":[{"$citation":"C49"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent
":false,"notes":"Lowering NEFA reduces fat oxidation and shifts substrate toward carbohydrate; mechanistically the inverse of the antilipolytic hub.","_p2":"t3"}
{"id":"p29","source":"n_vldl_down","target":"pn_ldl_affinity","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"type IV
hyperlipidemia","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"LDL receptor-binding assay, before/after treatment
(n=11)","citations":[{"$citation":"C50"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"n
otes":"Reduced VLDL/TG flux yields larger, less-dense LDL with higher receptor affinity — a qualitative particle change.","_p2":"t3"}
{"id":"p30","source":"n_acipimox","target":"pn_antioxidant","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"atherosclerosis
obliterans, 1-month course","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"small uncontrolled clinical study (Lik
Sprava)","citations":[{"$citation":"C51"}],"inferred":false},"tier":"minor","salience":0.2,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Eastern-European (Ukrainian) primary human study; small and uncontrolled, capped at E2. Consistent with rat antioxidant findings (p15).","_p2":"t3"}
{"id":"p31","source":"n_acipimox","target":"pn_atheroprotect","type":"ameliorates","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"ApoE-/- mice,
palmitate-rich diet","route":null,"dose_threshold":null},"via":null,"evidence":{"grade":"E3","species":"mouse","system":"ApoE-deficient atherosclerosis
model","citations":[{"$citation":"C52"}],"inferred":false},"tier":"minor","salience":0.3,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"no
tes":"Title-level evidence; direct anti-atherosclerotic/plaque-stabilizing effect in animals, not yet a proven human outcome.","_p2":"t3"}
{"id":"p32","source":"n_ffa_down","target":"pn_fdg_pet","type":"causes","sign":1,"quant":null,"selectivity":null,"condition":{"applies_when":"cardiac PET viability
imaging","route":"PO","dose_threshold":null},"via":null,"evidence":{"grade":"E2","species":"human","system":"comparative clamp vs oral acipimox for 18F-FDG gated cardiac
PET","citations":[{"$citation":"C53"}],"inferred":false},"tier":"secondary","salience":0.4,"collapsed":false,"hidden_members":[],"feedback":false,"blend_emergent":false,"
notes":"Established practical clinical USE: NEFA suppression drives myocardial glucose/FDG uptake, improving image quality — distinct from the dyslipidemia
indication.","_p2":"t3"}
## GRAPH2 overflow
{"$graph1":"overflow"}
## GRAPH2 catalog_check
{"$graph1":"catalog_check"}
## GRAPH2 warnings
{"$graph1":"warnings"}
## GRAPH2 pass2
{"turns":[{"turn":"t2","name":"audit","article_id":"<id>","truncated":false,"summary":"Most important changes: added a full NAD+ → SIRT1 →
PGC-1α → mitochondrial-biogenesis arm (GPR109A-independent) with the investigational AIMM mitochondrial-myopathy indication, and flagged the paradoxical bidirectional
PGC-1α/ECM gene response.\nAdded a CNS/neuroinflammation branch: microglial HCA2 expression, M1→M2 polarization via AKT/PPARγ and NF-κB inhibition, plus direct rat data
(5-HT/5-HT1A/AChE, antidepressant-like and pro-cognitive effects) and an inferred (E6) dopaminergic-neuroprotection edge.\nAdded off-target carbonic anhydrase inhibition
(hCA I–XIV, low-µM) and new adverse signals: DILI (acipimox+telmisartan case), early-terminated T1DM hypoglycemia/vasovagal SAE, impaired reverse cholesterol transport,
↑glucagon, and inferred sleep/nightmare class effect.\nRevised e14 (paradoxical NEFA rise/rebound in T1DM), e33 (disambiguated class myopathy from the
mitochondrial-myopathy benefit), and upgraded n_hcar3 to verified.\nDocumented tested-and-negative findings (uric acid, thyroid, FMD, digoxin) and true gaps
(Eastern-European literature, ion channels, reward/compulsivity, receptor downregulation) so negatives are distinguishable from
unsearched.","counts":{"add_nodes":24,"add_edges":27,"revise":3,"retract":0,"verdicts":0}},{"turn":"t3","name":"literature","article_id":"55ada74e-d07e-4b5a-832e-3bad598f
86a4","truncated":false,"summary":"Added a mechanistically documented clinical use missing from the graph: acipimox NEFA suppression to optimize myocardial 18F-FDG
cardiac PET viability imaging (p32, PMID:10581593).\n\nStrengthened the core Gi/adenylate-cyclase step (e8) with the actual primary biochemical source and its
quantitative value (half-maximal inhibition ~10 µmol/l; PMID:6140925), replacing reliance on a review.\n\nNew human mechanistic phenotypes added: reduced exercise fat
oxidation (p28), larger/higher-affinity LDL particles (p29), and an antioxidant/anti-lipid-peroxidation effect (p30); plus a preclinical
anti-atherosclerotic/plaque-stabilizing edge (p31).\n\nReinforced existing edges with population-specific trials — GH secretion in obesity (e27, PMID:8772550) and insulin
sensitivity in HIV over 3 months (e25, PMID:16940448) — and added two lipid trials to e22.\n\nCorrected the prior Eastern-European \"not found\" entry: a genuine
Ukrainian acipimox/olbetam study (Lik Sprava, PMID:16786659) does exist; two papers (10645516, 8404433) were rejected as
redundant.","counts":{"add_nodes":5,"add_edges":5,"revise":5,"retract":0,"verdicts":12}},{"turn":"t4","name":"finalize","article_id":"<id>
","truncated":false,"summary":"Re-tiered to a readable core of exactly 40 nodes and 40 edges: 11 primary (the E1–E3 causal path from compound → FFA lowering → VLDL/TG,
LDL, HDL, insulin sensitivity and mitochondrial function, plus the flushing path COX→PG→flush and the oral route) and 29 secondary (the E4 molecular cascade
HCA2→Gi→AC→cAMP→PKA→HSL, hormonal/adipokine branches, the NAD+/PGC-1α/mito arm, the microglial CNS branch, off-targets HCA3 and carbonic anhydrase, key adverse effects
and the FDG-PET use).\n\nAll remaining 27 edges (minor second messengers, ERK/Ca²⁺, parasympathetic, pruritus/palpitation, GRK2, E6 inferred steps,
ECM/5-HT/AChE/behavioral rat edges, glucagon, reverse-cholesterol-transport, fat-oxidation, LDL-affinity, antioxidant, atheroprotection, DILI) drop to minor.\n\nNo
unverified-citation fixes, field-type revisions, or schema repairs were required, so revise/retract are empty.\n\nFive contradictions reconciled by disjoint conditions
rather than deletion: bidirectional PGC-1α (p7 up vs p8 down), time-dependent mitochondrial benefit (p5), acute-vs-chronic insulin sensitivity (e25), chronic-vs-acute
adiponectin (e29), and the intended FFA fall vs the T1DM paradoxical NEFA rise (e14/p24).\n\nNo sign, grade, or citation corrections were needed; every contradiction
resolved through condition.applies_when scoping with both edges
retained.","counts":{"add_nodes":0,"add_edges":0,"revise":0,"retract":0,"verdicts":0,"retier":{"primary":11,"secondary":29,"changed":24,"unknown":0},"reconciled":5}}],"ve
rdicts":[{"pmid":"8772550","used":true,"access":"excerpt_only","reason":"Human trial: acipimox-mediated FFA depression partially reverses impaired GH secretion in
obesity. Strengthens existing FFA↓→GH↑ edge (e27) in a distinct population; added as citation. Small mechanistic trial,
E2.","turn":"t3"},{"pmid":"16786659","used":true,"access":"excerpt_only","reason":"Small uncontrolled human study (Ukrainian) showing improved lipid
peroxidation/antioxidant/endogenous-intoxication parameters; supports new antioxidant phenotype (p30, E2) and corrects the Eastern-European searched_not_found
entry.","turn":"t3"},{"pmid":"8487664","used":true,"access":"excerpt_only","reason":"Human crossover using acipimox to manipulate NEFA shows reduced fat oxidation /
carbohydrate shift during exercise in NIDDM; supports new metabolic phenotype edge (p28,
E2).","turn":"t3"},{"pmid":"3281679","used":true,"access":"excerpt_only","reason":"Multicenter lipid-lowering trial (type II/IV); TG fell ~34% in type IV. Redundant
mechanism but adds supporting citation to e22.","turn":"t3"},{"pmid":"16940448","used":true,"access":"excerpt_only","reason":"Placebo-controlled 3-month trial in HIV
hypertriglyceridemia: improved TG and insulin sensitivity; added as citation to e25, extending the insulin-sensitivity edge to a chronic, distinct
population.","turn":"t3"},{"pmid":"9147709","used":true,"access":"excerpt_only","reason":"Comparative trial vs pravastatin confirming TG/LDL-C reduction and HDL-C rise
without glucose change; added as supporting citation to e22.","turn":"t3"},{"pmid":"2044643","used":true,"access":"excerpt_only","reason":"Human mechanistic study (n=11)
showing larger, less-dense LDL with increased LDL-receptor affinity after acipimox; supports new qualitative-LDL phenotype edge (p29,
E2).","turn":"t3"},{"pmid":"10645516","used":false,"access":"excerpt_only","reason":"Policosanol vs acipimox comparator RCT; confirms cholesterol lowering already
captured by e23. No new mechanism; rejected as redundant.","turn":"t3"},{"pmid":"8404433","used":false,"access":"excerpt_only","reason":"Multicenter tolerability/efficacy
trial in type II diabetes; improved lipoprotein composition already represented by existing lipid edges (e22–e24). Redundant, no distinct new
mechanism.","turn":"t3"},{"pmid":"6140925","used":true,"access":"excerpt_only","reason":"Primary biochemical study: acipimox inhibits adenylate cyclase via a
GTP-dependent (Gi) process, half-maximal ~10 µmol/l, with high-affinity GTPase stimulation. Directly upgrades e8 with a primary citation and quantitative value
(E4).","turn":"t3"},{"pmid":"23058919","used":true,"access":"title_only","reason":"Animal study (ApoE-/- mice) of anti-atherosclerotic/plaque-stabilizing effect; supports
new clinical-effect node and edge (p31, E3).","turn":"t3"},{"pmid":"10581593","used":true,"access":"excerpt_only","reason":"Human study using oral acipimox (±insulin
clamp) to optimize myocardial 18F-FDG cardiac PET; documents an established practical clinical USE via NEFA suppression driving myocardial glucose uptake (p32,
E2).","turn":"t3"}],"searched_not_found":[{"topic":"Uric acid / hyperuricemia","detail":"Searched head-to-head niacin-vs-acipimox and multiple acipimox trials: acipimox
was TESTED and showed NO uric-acid elevation (unlike niacin) — a found negative and a key class differentiator, not an untested gap. Not added as an edge because it is an
absence of effect.","turn":"t2"},{"topic":"Thyroid hormones / TSH","detail":"Searched thyroid-axis effects: acipimox TESTED in healthy volunteers with no change in fT4,
T3 or TSH despite altered NEFA; found negative, not added as an edge.","turn":"t2"},{"topic":"Endothelial function (FMD)","detail":"Searched vascular/endothelial
outcomes: randomized crossover TESTED acipimox and found NO improvement in flow-mediated dilation in metabolic syndrome or controls; already flagged in prior warnings,
confirmed negative.","turn":"t2"},{"topic":"Digoxin / P-gp drug interaction","detail":"Formal PK study TESTED acipimox + digoxin in elderly patients and found no
interaction; found negative.","turn":"t2"},{"topic":"Russian / Eastern-European (Bulletin of Experimental Biology and Medicine, Advances in Gerontology, Neuroscience and
Behavioral Physiology) literature","detail":"Searched for acipimox in peptide-bioregulator / Eastern-bloc gerontology sources; no acipimox-specific records retrieved.
Acipimox is an Italian (Farmitalia) compound, so this literature appears genuinely sparse rather than merely unsearched.","turn":"t2"},{"topic":"Ion channels (Kv, Ca2+,
hERG, KATP)","detail":"Searched for direct channel activity; none reported for acipimox. Only intracellular Ca2+ release downstream of GPR109A (already in graph) was
found — no direct channel binding.","turn":"t2"},{"topic":"Monoamine transporters / MAO / COMT / dopamine synthesis enzymes","detail":"Searched neurotransmitter
synthesis/degradation enzymes: only downstream 5-HT metabolism, 5-HT1A expression and AChE normalization (now added, rat HFD) were found; no direct
MAO/COMT/tyrosine-hydroxylase binding data for acipimox.","turn":"t2"},{"topic":"Reward / motivation / anhedonia / compulsivity / akathisia / EPS /
dyskinesia","detail":"Searched explicitly for these neuropsychiatric/motor domains: no direct acipimox data. Only class-level microglial/PD-motor findings (niacin) and
HFD-rat mood/cognition data were found; PD motor benefit added as an inferred (E6) edge, other reward/compulsivity domains genuinely
unstudied.","turn":"t2"},{"topic":"Chronic desensitization / receptor downregulation of GPR109A by acipimox","detail":"Searched for tolerance at the receptor level;
documented GPR109A internalization via Gi/GRK2/arrestin3 (already in overflow) and functional tachyphylaxis via GH-driven FFA rebound (already edge e31), but no
acipimox-specific receptor-downregulation expression study was found.","turn":"t2"},{"topic":"Russian / Eastern-European literature (CORRECTION)","detail":"Previous patch
stated no acipimox-specific Eastern-European records were retrievable. PMID:16786659 (Lik Sprava, 2000, Ukrainian) contradicts this: it is a genuine acipimox/olbetam
human study on lipid peroxidation, antioxidant system and endogenous intoxication. Now added as p30. The peptide-bioregulator/gerontology journals named earlier still
returned nothing, but a Ukrainian clinical record does exist.","turn":"t3"},{"topic":"Neuropsychiatric domains (reward, compulsivity, akathisia, EPS,
dyskinesia)","detail":"None of the 12 new papers address these; the prior gap stands. No direct acipimox data found.","turn":"t3"},{"topic":"Direct receptor/transporter
binding beyond GPR109A/HCA3, carbonic anhydrase","detail":"None of the 12 papers report new off-target receptor/channel/transporter affinity. PMID:6140925 concerns the
on-target Gi/adenylate-cyclase pathway, not a new target.","turn":"t3"},{"topic":"GPR109A chronic receptor downregulation/desensitization by acipimox","detail":"No new
paper here addresses receptor-level expression/downregulation; prior gap
unchanged.","turn":"t3"}],"conflicts":[],"unresolved":[],"reconciled":[{"edges":["p7","p8"],"resolution":"PGC-1α moves in opposite directions and both edges are retained
because their conditions are disjoint: p7 (expression_up, sign +1) applies to 2-week acipimox dosing accompanied by NEFA rebound in T2DM muscle (PMID:25918235); p8
(expression_down, sign −1) applies to SUSTAINED FFA lowering in insulin-resistant/FH+ subjects (PMID:17327454). Both graded E2; no sign correction needed, contradiction
resolved by condition.applies_when.","turn":"t4"},{"edges":["p5"],"resolution":"Mitochondrial-function benefit is time/population dependent. p5 is kept as primary but
restricted by condition.applies_when to short-term (12 d–2 wk) dosing in T2DM/obese, where ↑respiration/ATP is reproducible (PMID:25918235, PMID:24353180). The 6-month
null (Makimura, PMID:26691888) and the sarcopenia null (McDonald 2025) are negative results, not opposing edges, and remain documented in the node/edge notes rather than
as contradicting edges.","turn":"t4"},{"edges":["e25"],"resolution":"Insulin-sensitivity gain is acute-dominant: e25 is restricted to acute/overnight FFA lowering
(improved clamp uptake); the 6-month trial showing improved fasting glucose but no change in clamp uptake is a conditioned caveat in the edge notes, not an opposite-sign
edge. No sign change.","turn":"t4"},{"edges":["e29"],"resolution":"Adiponectin discrepancy reconciled by time course: e29 (increases_level, sign +1) is confined to
CHRONIC dosing (6-month RCT, +668 ng/mL, PMID:26691888). The acute decrease in adiponectin after acute lipolysis inhibition (PMID:23811808) is a disjoint acute condition
and was deliberately not drawn as a competing edge; flagged in notes/warnings. e29 retained as secondary.","turn":"t4"},{"edges":["e14","p24"],"resolution":"The intended
antilipolytic FFA fall (e14, sign refers to intended direction) is reconciled with the paradoxical NEFA rise/early-terminated hypoglycemia SAE in type 1 diabetes (p24) by
population: e14 reflects the normal/insulin-sufficient response, whereas the T1DM paradox is captured as a distinct conditioned adverse edge (p24) rather than by flipping
e14's sign. e14 notes already carry the T1DM caveat added in turn 3.","turn":"t4"}]}
## GRAPH2 akathisia
{"$rawRecord":true}
## Historical v2 selections — challenge, not ground truth
{"id":"acip","st":{"acute":{"anti":[{"s":"inv","i":0,"prov":"direct","why":"FAERS 2004-2024 DMD analysis: acipimox absent among 148 flagged
drugs"},{"s":"human","i":0,"prov":"direct","why":"2-week crossover RCT: no movement-disorder adverse events described"},{"s":"mech","i":0,"prov":"inferred","why":"HCAR2
agonism preserves nigral DA; record says 'points toward protection rather than causation'"},{"s":"inv","i":2,"prov":"class","why":"only CNS-motor signal is opposite:
'niacin/HCAR2 agonism is neuroprotective for dopaminergic neurons'"}],"pro":[{"s":"mech","i":1,"prov":"inferred","why":"record itself labels it 'a speculative,
unsupported pro-EPS direction'"}],"ten":"mech 3's serotonin/5-HT1A shift has no stated motor direction; cross-record: 5-HT1A-agonist sibling lines move DA down and NA up
- undecidable here"},"tardive":{"anti":[{"s":"mech","i":0,"prov":"inferred","why":"HCAR2 anti-inflammatory switch preserves nigral DA; 'points toward protection rather
than causation'"}],"pro":[],"ten":null},"withdrawal":{"anti":[],"pro":[],"ten":null},"chronic_persistent":{"anti":[],"pro":[],"ten":null}},"par":"Rests on E6-inferred
protective chains plus a FAERS absence; no akathisia-specific study. Cross-record: AOD-9604 sibling FAERS mining likewise found no akathisia signal (supportive). The
HCAR2-as-D2-mimic pro chain is record-flagged speculative."}
## Complete citation dictionary
C1: {"id":"PMID:7028536","title":"Bioavailability and Pharmacokinetics in Man of Acipimox, a New Antilipolytic and Hypolipemic Agent","year":1981}
C2: {"id":null,"title":"Structural insights into ligand recognition and selectivity of the human hydroxycarboxylic acid receptor HCAR2","year":2023}
C3: {"id":null,"title":"Structure-guided engineering of biased-agonism in the human niacin receptor via single amino acid substitution","year":2024}
C4: {"id":null,"title":"Future of GPR109A agonists in the treatment of dyslipidaemia","year":2011}
C5: {"id":"PMID:21768093","title":"Distinct Kinetic and Spatial Patterns of Protein Kinase C (PKC)- And Epidermal Growth Factor Receptor (EGFR)-dependent Activation of
Extracellular Signal-Regulated Kinases 1 and 2 by Human Nicotinic Acid Receptor GPR109A","year":2011}
C6: {"id":"PMID:17008871","title":"Langerhans Cells Release Prostaglandin D2 in Response to Nicotinic Acid","year":2006}
C7: {"id":"PMID:20664170","title":"Nicotinic Acid- And Monomethyl Fumarate-Induced Flushing Involves GPR109A Expressed by Keratinocytes and COX-2-dependent Prostanoid
Formation in Mice","year":2010}
C8: {"id":"PMID:8720602","title":"Mechanism of Anti-Lipolytic Action of Acipimox in Isolated Rat Adipocytes","year":1996}
C9: {"id":"PMID:10480616","title":"Overnight Lowering of Free Fatty Acids With Acipimox Improves Insulin Resistance and Glucose Tolerance in Obese Diabetic and
Nondiabetic Subjects","year":1999}
C10: {"id":null,"title":"The nutrition-gut microbiome-physiology axis and allergic diseases","year":2017}
C11: {"id":"PMID:16322797","title":"GPR109A (PUMA-G/HM74A) Mediates Nicotinic Acid-Induced Flushing","year":2005}
C12: {"id":"PMID:22743741","title":"Role of HCA2 (GPR109A) in Nicotinic Acid and Fumaric Acid Ester-Induced Effects on the Skin","year":2012}
C13: {"id":"PMID:1425871","title":"Acipimox-Induced Facial Skin Flush: Frequency, Thermographic Evaluation and Relationship to Plasma Acipimox Level","year":1992}
C14: {"id":null,"title":"Multiple recent HCAR2 structures demonstrate a highly dynamic ligand binding and G protein activation mode","year":2024}
C15: {"id":"PMID:8750769","title":"Effects of Acipimox on the Metabolism of Free Fatty Acids and Very Low Lipoprotein Triglyceride","year":1995}
C16: {"id":"PMID:2676653","title":"Results of a Phase IV Study Carried Out With Acipimox in Type II Diabetic Patients With Concomitant Hyperlipoproteinaemia","year":1989}
C17: {"id":"PMID:1940776","title":"A Comparison Between Nicotinic Acid and Acipimox in Hypertriglyceridaemia--Effects on Serum Lipids, Lipoproteins, Glucose Tolerance and
Tolerability","year":1991}
C18: {"id":"PMID:3924065","title":"A Comparative Study of the Effects of Acipimox and Clofibrate in Type III and Type IV Hyperlipoproteinemia","year":1985}
C19: {"id":"PMID:3279968","title":"Effects of Acipimox on Serum Lipids, Lipoproteins and Lipolytic Enzymes in Hypertriglyceridemia","year":1988}
C20: {"id":"PMID:24353180","title":"Chronic Reduction of Plasma Free Fatty Acid Improves Mitochondrial Function and Whole-Body Insulin Sensitivity in Obese and Type 2
Diabetic Individuals","year":2014}
C21: {"id":"PMID:30726969","title":"Acipimox Acutely Increases GLP-1 Concentrations in Overweight Subjects and Hypopituitary Patients","year":2019}
C22: {"id":"PMID:8772549","title":"Acipimox-Mediated Plasma Free Fatty Acid Depression Per Se Stimulates Growth Hormone (GH) Secretion in Normal Subjects and Potentiates
the Response to Other GH-releasing Stimuli","year":1996}
C23: {"id":"PMID:8923850","title":"Restoration of Growth Hormone (GH) Response to GH-releasing Hormone in Elderly and Obese Subjects by Acute Pharmacological Reduction of
Plasma Free Fatty Acids","year":1996}
C24: {"id":"PMID:26691888","title":"Metabolic Effects of Long-Term Reduction in Free Fatty Acids With Acipimox in Obesity: A Randomized Trial","year":2016}
C25: {"id":"PMID:28736944","title":"Short-Term Acipimox Treatment Is Associated With Decreased Cardiac Parasympathetic Modulation","year":2017}
C26: {"id":null,"title":"The effects of growth hormone on adipose tissue: old observations, new mechanisms","year":2020}
C27: {"id":null,"title":"Current Treatment of Dyslipidemia: Evolving Roles of Non-Statin and Newer Drugs","year":2015}
C28: {"id":"PMID:20460384","title":"Internalization of the Human Nicotinic Acid Receptor GPR109A Is Regulated by G(i), GRK2, and Arrestin3","year":2010}
C29: {"id":"PMID:6140925","title":"Inhibition of adenylate cyclase and stimulation of a high affinity GTPase by the antilipolytic agents, nicotinic acid, acipimox and
various related compounds","year":1983}
C30: {"id":null,"title":"Advancing Type 1 Diabetes Management: Integrating Novel Therapies, Technologies, and Adjunctive Approaches","year":2026}
C31: {"id":"PMID:3281679","title":"Plasma lipid lowering activity of acipimox in patients with type II and type IV hyperlipoproteinemia. Results of a multicenter
trial","year":1988}
C32: {"id":"PMID:9147709","title":"Comparative study of acipimox and pravastatin in patients with combined hyperlipidemia","year":1997}
C33: {"id":"PMID:16940448","title":"Improved triglycerides and insulin sensitivity with 3 months of acipimox in human immunodeficiency virus-infected patients with
hypertriglyceridemia","year":2006}
C34: {"id":"PMID:8772550","title":"Impaired growth hormone secretion in obese subjects is partially reversed by acipimox-mediated plasma free fatty acid
depression","year":1996}
C35: {"id":"PMID:36127727","title":"Acipimox in Mitochondrial Myopathy (AIMM): Study Protocol for a Randomised, Double-Blinded, Placebo-Controlled, Adaptive Design Trial
of the Efficacy of Acipimox in Adult Patients With Mitochondrial Myopathy","year":2022}
C36: {"id":"PMID:25918235","title":"Evidence for a Direct Effect of the NAD+ Precursor Acipimox on Muscle Mitochondrial Function in Humans","year":2015}
C37: {"id":"PMID:17327454","title":"Paradoxical Changes in Muscle Gene Expression in Insulin-Resistant Subjects After Sustained Reduction in Plasma Free Fatty Acid
Concentration","year":2007}
C38: {"id":"PMID:35768931","title":"Acipimox Inhibits Human Carbonic Anhydrases","year":2022}
C39: {"id":"PMID:24736312","title":"The β-hydroxybutyrate receptor HCA2 activates a neuroprotective subset of macrophages","year":2014}
C40: {"id":"PMID:37817160","title":"Activation of HCA2 regulates microglial responses to alleviate neurodegeneration in LPS-induced in vivo and in vitro models","year":2023}
C41: {"id":"PMID:26264536","title":"Anti-inflammatory effects of BHBA in both in vivo and in vitro Parkinson's disease models are mediated by GPR109A-dependent
mechanisms","year":2015}
C42: {"id":null,"title":"Acipimox as a potential antioxidant and neuromodulator mitigates high fat diet induced cognitive dysfunction","year":2025}
C43: {"id":null,"title":"Acipimox Mitigates Depression Like Behavior Following High Fat Rich Diet in Rats","year":2025}
C44: {"id":null,"title":"Niacin (nicotinic acid) US FDA prescribing information","year":2023}
C45: {"id":null,"title":"Severe Drug-Induced Liver Injury From Acipimox and Telmisartan Co-Administration: A Case Report and Review of Literature","year":2025}
C46: {"id":null,"title":"Insulin resistance induced by growth hormone is linked to lipolysis and associated with suppressed pyruvate dehydrogenase activity in skeletal
muscle: a 2 × 2 factorial, randomised, crossover study","year":2020}
C47: {"id":null,"title":"Short-Term Acipimox Decreases the Ability of Plasma From Type 2 Diabetic Patients and Healthy Subjects to Stimulate Cellular Cholesterol Efflux:
A Potentially Adverse Effect on Reverse Cholesterol Transport","year":2001}
C48: {"id":null,"title":"Acipimox Reduces Circulating Levels of Insulin and Associated Neutrophilic Inflammation in Metabolic Syndrome","year":2011}
C49: {"id":"PMID:8487664","title":"The effects of changes in plasma nonesterified fatty acid levels on oxidative metabolism during moderate exercise in patients with
non-insulin-dependent diabetes mellitus","year":1993}
C50: {"id":"PMID:2044643","title":"Increased affinity of LDL for their receptors after acipimox treatment in hypertriglyceridemia","year":1991}
C51: {"id":"PMID:16786659","title":"Effects of olbetam on lipid peroxidation, the antioxidant system and endogenous intoxication in patients with atherosclerosis
obliterans of arteries of the lower extremities","year":2000}
C52: {"id":"PMID:23058919","title":"Acipimox attenuates atherosclerosis and enhances plaque stability in ApoE-deficient mice fed a palmitate-rich diet","year":2012}
C53: {"id":"PMID:10581593","title":"Combined hyperinsulinaemic glucose clamp and oral acipimox for optimizing metabolic conditions during 18F-fluorodeoxyglucose gated PET
cardiac imaging: comparative results","year":1998}
C54: {"id":null,"title":"Drug-induced movement disorder: A disproportionality analysis using the FDA adverse event reporting system (FAERS) from 2004 to 2024","year":2025}
C55: {"id":"PMID:25352640","title":"Evidence for a Direct Effect of the NAD+ Precursor Acipimox on Muscle Mitochondrial Function in Humans","year":2015}
C56: {"id":null,"title":"Acipimox in Mitochondrial Myopathy (AIMM): study protocol for a randomised, double-blinded, placebo-controlled, adaptive design trial of the
efficacy of acipimox in adult patients with mitochondrial myopathy","year":2022}
C57: {"id":null,"title":"Miscellaneous treatments for antipsychotic-induced tardive dyskinesia","year":2018}
C58: {"id":null,"title":"Efficacy and acceptability of pharmacological interventions for tardive dyskinesia in people with schizophrenia or mood disorders: a systematic
review and network meta-analysis","year":2025}
C59: {"id":null,"title":"Activation of HCA2 regulates microglial responses to alleviate neurodegeneration in LPS-induced in vivo and in vitro models","year":2023}
C60: {"id":null,"title":"Anti-inflammatory effects of BHBA in both in vivo and in vitro Parkinson's disease models are mediated by GPR109A-dependent mechanisms","year":2015}
C61: {"id":"PMID:25455298","title":"A Novel Treatment Target for Parkinson's Disease","year":2014}
C62: {"id":null,"title":"Internalization of the Human Nicotinic Acid Receptor GPR109A Is Regulated by Gi, GRK2, and Arrestin3","year":2010}
C63: {"id":null,"title":"Activation of microglial GPR109A alleviates thermal hyperalgesia in female lupus mice by suppressing IL-18 and glutamatergic synaptic
activity","year":2022}
C64: {"id":null,"title":"Decreased N-acetylaspartate plus N-acetyl-aspartyl-glutamate levels in the caudate of schizophrenia patients with tardive dyskinesia","year":2026}
C65: {"id":"PMID:32444336","title":"Iron Homeostasis Alterations and Risk for Akathisia in Patients Treated With Antipsychotics: A Systematic Review and Meta-Analysis of
Cross-Sectional Studies","year":2020}
C66: {"id":"PMID:12650948","title":"Serum Iron Levels in Schizophrenic Patients With or Without Akathisia","year":2003}
C67: {"id":"PMID:42349828","title":"The Role of Genetic Variants and Iron Homeostasis in Antipsychotic-Induced Akathisia: A Systematic Review and Meta-Analysis","year":2026}
C68: {"id":"PMID:10760378","title":"Serum Iron and Ferritin in Acute Neuroleptic Akathisia","year":2000}
C69: {"id":"PMID:40YY","title":"Drug-induced movement disorder: A disproportionality analysis using the FDA adverse event reporting system (FAERS) from 2004 to
2024","year":2025}
C70: {"id":null,"title":"Diagnostic and Statistical Manual of Mental Disorders, G25.71 Medication-Induced Acute Akathisia","year":2022}
C71: {"id":null,"title":"Drug-Induced Dyskinesia, Part 2: Treatment of Tardive Dyskinesia","year":2016}
END OF COMPLETE REVIEW INPUT
