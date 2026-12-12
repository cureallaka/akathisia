# EPS roll-up across the compound graphs — 2026-10-14

*HYPOTHESIS-ADJACENT ROLL-UP — deterministic label/condition-text aggregation over graphs2/; zero OpenEvidence asks. Mechanism research only, not evidence, not dosing or medical guidance.*

Source: `graphs2/` merged graphs, **241 of 242 items scanned** (label text + edge conditions only; node notes not searched).

## Bucket counts

| bucket | compounds with ≥1 hit | of which clinical-layer | phenotype | mechanism-layer only | condition-string only |
|---|---|---|---|---|---|
| akathisia | 13 | 13 | 0 | 0 | 5 |
| tardive | 10 | 10 | 0 | 0 | 4 |
| dyskinesia | 43 | 39 | 4 | 0 | 11 |
| dystonia | 9 | 8 | 1 | 0 | 2 |
| parkinsonism | 73 | 69 | 4 | 0 | 34 |
| bradykinesia | 0 | 0 | 0 | 0 | 0 |
| rigidity | 0 | 0 | 0 | 0 | 0 |
| tremor | 17 | 16 | 1 | 0 | 2 |
| rabbit_syndrome | 0 | 0 | 0 | 0 | 0 |
| extrapyramidal | 19 | 17 | 2 | 0 | 2 |
| catalepsy | 9 | 7 | 2 | 0 | 3 |

**Hints-first candidate list (any EPS label hit): 118 compounds** — the sparse asking set for the redesigned akathisia pass. Exposure classes: clinical = the graph itself carries EPS at its indication/adverse/clinical layer; pathway = EPS appears only on phenotype/mechanism nodes; condition_only = EPS exists only in an edge condition.

## Candidates (sorted by name)

| id | name | exposure | role hints | buckets | top hits |
|---|---|---|---|---|---|
| bpap | (−)-BPAP HCl | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (symptomatic candidate) |
| fencl | (S)-Fenclonine (pCPA) | pathway | — | tremor | [tremor] Attenuation of cholinomimetic-induced tremor (tremulous jaw movements) |
| cclz | 2-Chlorocyclazodone | clinical | causal | dyskinesia | [dyskinesia] Choreoathetoid movements / chorea / dyskinesia |
| ap4 | 4-Aminopyridine | clinical | therapeutic | parkinsonism, tremor | [parkinsonism] Parkinson's disease (investigational: motor symptoms / nigral dopaminergic neuro; [tremor] Tremor / excitability |
| fphenibut | 4-Fluorophenibut HCl | clinical | causal | dyskinesia, dystonia, tremor | [dyskinesia] Dyskinesia / dystonia / tremor (movement disorder); [dystonia] Dyskinesia / dystonia / tremor (movement disorder) |
| 5ht1a | 5-HT1A agonist | clinical | causal+therapeutic | tardive, dyskinesia, parkinsonism | [tardive] Tardive dyskinesia (tested treatment); [dyskinesia] Levodopa-induced dyskinesia (treatment) |
| 5ht2c | 5-HT2C antagonist | condition_only | — |  |  |
| 5ht5a | 5-HT5A antagonist | clinical | therapeutic | catalepsy | [catalepsy] Favorable tolerability (no sedation, catalepsy, or prolactin rise) |
| m9bc | 9-methyl-β-carboline (9-MBC) | clinical | causal+therapeutic | parkinsonism, tremor | [parkinsonism] Anti-parkinsonian therapeutic potential (preclinical); [tremor] Action tremor / tremorgenic effect |
| abt089 | ABT-089 HCl | pathway | — | dyskinesia | [dyskinesia] Reduced levodopa-induced dyskinesia |
| acip | Acipimox | clinical | therapeutic | parkinsonism | [parkinsonism] Dopaminergic neuroprotection (Parkinson's, hypothesized) |
| a2a | Adenosine A2A antagonist | clinical | causal+therapeutic | akathisia, dyskinesia, parkinsonism, tremor, extrapyramidal | [dyskinesia] Increased ON time without troublesome dyskinesia; [dyskinesia] Dyskinesia |
| agma | Agmatine Sulfate | clinical | causal+therapeutic | tremor, extrapyramidal, catalepsy | [tremor] Essential tremor — investigational; [extrapyramidal] Catalepsy / EPS (low liability, conditional) |
| aod | AOD-9604 | clinical | causal | tremor | [tremor] Tremor / anxiety / restlessness (theoretical sympathomimetic) |
| ariacf3 | Ariadne-CF3 (Aria-CF3 / CF3) | clinical | causal+therapeutic | akathisia, parkinsonism, extrapyramidal | [akathisia] Extrapyramidal symptoms / akathisia (predicted); [parkinsonism] Anti-parkinsonian therapeutic potential |
| art27 | ART27.13 | clinical | causal | catalepsy | [catalepsy] Hypolocomotion / catalepsy (motor) |
| asp4345 | ASP-4345 | clinical | causal+therapeutic | dyskinesia, parkinsonism | [dyskinesia] Dyskinesia / abnormal involuntary movements; [parkinsonism] Parkinson disease (motor symptoms) |
| beta | Betahistine | clinical | causal | tardive, dystonia | [tardive] Tardive oromandibular dystonia; [dystonia] Tardive oromandibular dystonia |
| bifem | Bifemelane HCl | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinsonism (investigational benefit) |
| bptwo | BP-TWO-T (oral blend) | condition_only | — |  |  |
| breti | Bretisilocin (GM-2505) | clinical | causal | akathisia | [akathisia] Akathisia / motor restlessness |
| broma | Bromantane | clinical | causal | akathisia, dyskinesia, extrapyramidal | [akathisia] Dopaminergic motor effects (akathisia/EPS/dyskinesia) — hypothesized; [dyskinesia] Dopaminergic motor effects (akathisia/EPS/dyskinesia) — hypothesized |
| cagritirz | CagriTirz (cagrilintide+tirzepatide) | condition_only | — |  |  |
| carno | Carnosic Acid | clinical | therapeutic | dyskinesia, parkinsonism | [dyskinesia] Neuropsychiatric/cognitive therapeutic potential (depression, PD/dyskinesia, cog; [dyskinesia] Reduced levodopa-induced dyskinesia / anti-parkinsonian motor benefit |
| cbt101 | CBT101 (dodecyl creatine ester) | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease / neurodegeneration (preclinical) |
| ce123 | CE-123 | clinical | causal | dyskinesia | [dyskinesia] Dyskinesia / stereotypy (class-inferred, CE-123-negative) |
| cereb | Cerebrolysin | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (preclinical) |
| citic | Citicoline (CDP-Choline) | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease adjunct (treatment); [parkinsonism] Motor function (Parkinsonian) |
| csppar | CNS-selective PPAR agonist | clinical | causal+therapeutic | parkinsonism | [parkinsonism] Parkinson's disease — disease modification (investigational, negative); [parkinsonism] Possible impairment of L-DOPA anti-parkinsonian efficacy (preclinical) |
| cordy | Cordycepin | pathway | — | parkinsonism | [parkinsonism] Parkinson's disease neuroprotection (preclinical) |
| crocin | Crocin | clinical | therapeutic | tardive, dyskinesia, parkinsonism | [tardive] Antipsychotic-induced tardive / orofacial dyskinesia (protection); [dyskinesia] Antipsychotic-induced tardive / orofacial dyskinesia (protection) |
| cuta | Cutamesine (SA4503) | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (preclinical) |
| cycl | Cyclazodone | clinical | causal | dyskinesia | [dyskinesia] Dyskinesia / movement disorder (dopamine-receptor hypersensitivity) |
| cgl | Cyclo(Gly-Leu) | clinical | causal+therapeutic | tardive, dyskinesia, parkinsonism | [tardive] Potential therapeutic: tardive dyskinesia / neuroleptic supersensitivity (precli; [tardive] Tardive dyskinesia (candidate indication) |
| dapan | Dapansutrile (OLT1174) | pathway | — | parkinsonism | [parkinsonism] Parkinsonism / motor dysfunction (preclinical) |
| derm | Dermorphin | pathway | — | catalepsy | [catalepsy] Catalepsy |
| dhed | DHED | clinical | therapeutic | parkinsonism | [parkinsonism] Neuroprotection (stroke, Parkinson's, glaucoma, exercise injury) |
| dicaf | Dicaffeine malate | clinical | causal+therapeutic | parkinsonism, tremor | [parkinsonism] Parkinson disease OFF time (indication); [tremor] Tremor |
| dihexa | Dihexa (PNB-0408) | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (candidate indication) |
| dnsp11 | DNSP-11 | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (preclinical indication) |
| dnsp5 | DNSP-5 | clinical | causal+therapeutic | dyskinesia, parkinsonism | [dyskinesia] Off-state dyskinesia (class, human); [parkinsonism] Parkinson's disease (candidate indication) |
| dsip | DSIP | clinical | causal | extrapyramidal | [extrapyramidal] Hypokinesia / extrapyramidal-type motor effect — hypothesized |
| h1a | Dual 5-HT2A/H1 antagonist | clinical | causal+therapeutic | akathisia, dyskinesia | [akathisia] Antipsychotic-induced akathisia (treatment use); [akathisia] Akathisia (paradoxical, drug-induced) |
| ecdy | Ecdysterone | condition_only | — |  |  |
| edara | Edaravone | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (investigational) |
| erbeta | ER-β agonist | clinical | causal | dyskinesia, extrapyramidal, catalepsy | [dyskinesia] L-DOPA-induced dyskinesia (modulation); [extrapyramidal] Catalepsy / neuroleptic EPS potentiation |
| esmir | Esmirtazapine | clinical | causal+therapeutic | akathisia, dyskinesia, dystonia | [akathisia] Treatment of antipsychotic-induced akathisia; [akathisia] Akathisia (adverse) |
| fenfl | Fenfluramine fumarate | pathway | — | extrapyramidal, catalepsy | [extrapyramidal] Reversal of neuroleptic-induced catalepsy (anti-EPS motor effect); [catalepsy] Reversal of neuroleptic-induced catalepsy (anti-EPS motor effect) |
| fgin27 | FGIN-1-27 (analogue) | clinical | causal | extrapyramidal, catalepsy | [extrapyramidal] Catalepsy (EPS-like motor effect); [catalepsy] Catalepsy (EPS-like motor effect) |
| flec | Flecainide | clinical | causal+therapeutic | parkinsonism, tremor | [parkinsonism] Parkinson's disease EDS (THN102 200/2); [tremor] CNS adverse effects (dizziness, visual disturbance, tremor, paresthesia) |
| a23pam | GABA-A α2/α3 PAM | clinical | therapeutic | tremor | [tremor] Essential tremor (negative clinical result) |
| gala | Galantamine HBr | clinical | causal+therapeutic | tardive, dyskinesia, parkinsonism, tremor, extrapyramidal | [tardive] Tardive dyskinesia (investigational — negative); [dyskinesia] Tardive dyskinesia (investigational — negative) |
| gcp2 | GCP2 inhibitor | pathway | — | extrapyramidal | [extrapyramidal] Low extrapyramidal / motor side-effect liability |
| glp1sm | GLP-1-Sm (semaglutide) | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (investigational, mixed/negative) |
| tirz | GLP/GIP-Tz (tirzepatide) | clinical | therapeutic | parkinsonism | [parkinsonism] Neuroprotection / Alzheimer's & Parkinson's models (investigational) |
| glun2 | GluN2A/B/C PAM | clinical | causal | dyskinesia, extrapyramidal | [dyskinesia] Dyskinesia / extrapyramidal motor effects (adverse); [extrapyramidal] Dyskinesia / extrapyramidal motor effects (adverse) |
| hbt1 | HBT-1 | clinical | causal | akathisia, tremor | [akathisia] Akathisia / motor restlessness; [tremor] Tremor / motor incoordination |
| her096 | HER-096 | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (disease modification) |
| idra | IDRA-21 | clinical | causal | tremor | [tremor] Tremor / motor incoordination (class adverse effect) |
| ipam | Indolepropionamide | condition_only | — |  |  |
| istra | Istradefylline | clinical | causal+therapeutic | dyskinesia, dystonia, parkinsonism | [dyskinesia] Increased ON time without troublesome dyskinesia; [dyskinesia] Dyskinesia (exacerbation) |
| jxl | JXL082 | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (investigational neuroprotection) |
| keradiol | Keradiol | pathway | — | dyskinesia | [dyskinesia] Levodopa-induced dyskinesia / motor fluctuation modulation |
| klotho | Klotho inducer | pathway | — | parkinsonism | [parkinsonism] Motor function / Parkinsonian resistance |
| klow | KLOW (klotho fragment) | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease / α-synucleinopathy |
| kw6356 | KW-6356 | clinical | causal+therapeutic | dyskinesia, parkinsonism | [dyskinesia] Dyskinesia (low risk); [parkinsonism] Parkinson's disease (treatment) |
| maoa | MAO-A reversible inhibitor | clinical | causal+therapeutic | akathisia, tardive, parkinsonism, tremor | [akathisia] Tardive akathisia; [tardive] Tardive akathisia |
| mlt | Melatonin (powder / MLTBS / nasal) | clinical | causal+therapeutic | tardive, dyskinesia, parkinsonism | [tardive] Tardive dyskinesia; [dyskinesia] Tardive dyskinesia |
| mblue | Methylene blue (solution) | clinical | therapeutic | dyskinesia, parkinsonism, extrapyramidal, catalepsy | [dyskinesia] Reduction of L-DOPA-induced dyskinesia; [parkinsonism] Parkinson's disease (investigational, preclinical) |
| mglu3 | mGluR3 PAM | clinical | therapeutic | dyskinesia, parkinsonism | [parkinsonism] Parkinson's disease (disease modification); [dyskinesia] Reduced L-DOPA-induced dyskinesia (anti-dyskinetic) |
| mglu5 | mGluR5 NAM | pathway | — | dyskinesia | [dyskinesia] Levodopa-induced dyskinesia (behavioral) |
| mk677 | MK-677 (Ibutamoren) | pathway | — | dystonia | [dystonia] Dopaminergic motor effects (dystonic posturing) |
| motsc | MOTS-C | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (preclinical) |
| mtep | MTEP | clinical | therapeutic | dyskinesia, parkinsonism | [dyskinesia] Parkinson's disease / levodopa-induced dyskinesia (clinical use of class); [parkinsonism] Parkinson's disease / levodopa-induced dyskinesia (clinical use of class) |
| m1pam | Muscarinic M1 PAM | clinical | causal+therapeutic | parkinsonism, tremor | [parkinsonism] Cognitive improvement in Parkinson disease cognitive impairment (clinical); [tremor] Tremor / gait disturbance / muscle spasms (adverse effect) |
| musci | Muscimol HCl | pathway | — | dyskinesia | [dyskinesia] Hyperkinesia / dyskinesia / ballismus |
| nad+ | NAD⁺ | clinical | causal+therapeutic | akathisia, dyskinesia, parkinsonism | [akathisia] Potential dopaminergic motor effects (dyskinesia/akathisia-type); [dyskinesia] Potential dopaminergic motor effects (dyskinesia/akathisia-type) |
| nebo | Neboglamine | clinical | causal | extrapyramidal | [extrapyramidal] Extrapyramidal symptoms (predicted low risk) |
| nipec | Nipecotic acid (+ butyl ester) | clinical | causal | dystonia, tremor | [dystonia] Overdose toxidrome (coma, respiratory depression, dystonia/involuntary movements; [tremor] CNS depressant adverse effects (dizziness, somnolence, asthenia, tremor, ataxia, |
| nmnres | NMN + Resveratrol | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease / dopaminergic neuroprotection |
| noop | Noopept | pathway | — | parkinsonism | [parkinsonism] Motor function restoration (anti-parkinsonian) |
| nrh | NRH (dihydronicotinamide riboside) | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (investigational) |
| oea | Oleoylethanolamide | clinical | therapeutic | dyskinesia, parkinsonism | [parkinsonism] Parkinson's disease neuroprotection; [dyskinesia] Reduced L-DOPA-induced dyskinesia (LID) |
| pea | Palmitoylethanolamide | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (adjuvant) |
| para | Paraxanthine | clinical | causal+therapeutic | akathisia, dyskinesia, parkinsonism, extrapyramidal | [akathisia] Anti-akathisia / anti-extrapyramidal effect; [dyskinesia] Dyskinesia (A2A-antagonist class, with levodopa) |
| phenyl | Phenylpiracetam | clinical | therapeutic | tardive, dyskinesia | [tardive] Adjunctive use in myoclonic epilepsy / tardive dyskinesia (class); [dyskinesia] Adjunctive use in myoclonic epilepsy / tardive dyskinesia (class) |
| pira | Piracetam | clinical | therapeutic | akathisia, tardive, dyskinesia, extrapyramidal | [akathisia] Akathisia (antipsychotic-induced); [tardive] Tardive dyskinesia |
| pp30 | PP30 | clinical | causal+therapeutic | dyskinesia, parkinsonism | [dyskinesia] Dyskinesia / motor fluctuations (hypothesized adverse); [parkinsonism] Parkinson disease (investigational neuroprotection) |
| pqq | PQQ Disodium | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease neuroprotection (investigational) |
| pram | Pramiracetam HCl | clinical | therapeutic | tardive, dyskinesia, parkinsonism | [tardive] Tardive dyskinesia improvement (class, conflicting); [dyskinesia] Tardive dyskinesia improvement (class, conflicting) |
| prpg | Propargylazodone | clinical | causal | dyskinesia | [dyskinesia] Chorea / choreoathetosis / dyskinesia |
| roxa | Roxadustat | condition_only | — |  |  |
| ma5 | S-Mitochonic Acid-5 Ethyl Ester (MA-5) | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (candidate treatment) |
| sarco | Sarcosine | clinical | therapeutic | dyskinesia, parkinsonism | [dyskinesia] Parkinsonism / L-DOPA-induced dyskinesia (investigational, class); [parkinsonism] Parkinsonism / L-DOPA-induced dyskinesia (investigational, class) |
| seleg | Selegiline HCl | clinical | causal+therapeutic | dyskinesia, parkinsonism | [dyskinesia] Dopaminergic adverse effects (dyskinesia, hallucinations, orthostatic hypotensio; [parkinsonism] Parkinson's disease (delayed levodopa need; symptomatic adjunct) |
| semax | Semax | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (preclinical neuroprotection) |
| seph1 | Sephin1 (acetate) | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (α-synucleinopathy) |
| skq1 | SkQ1 Bromide | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinsonism / Parkinson's disease (animal) |
| slupp | SLU-PP-332 | clinical | causal | akathisia, dyskinesia | [akathisia] Neuropsychiatric effects (reward dysregulation/compulsivity, anxiety, dyskinesia; [dyskinesia] Neuropsychiatric effects (reward dysregulation/compulsivity, anxiety, dyskinesia |
| pba | Sodium 4-phenylbutyrate (4-PBA) | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (investigational) |
| solri | Solriamfetol HCl | clinical | therapeutic | parkinsonism | [parkinsonism] EDS in Parkinson's disease — investigational (mixed) |
| sperm | Spermidine 3HCl | clinical | causal+therapeutic | parkinsonism, extrapyramidal, catalepsy | [parkinsonism] Parkinson's disease (neuroprotection / non-motor symptoms); [extrapyramidal] Catalepsy / extrapyramidal-like effect at high dose |
| sr9009 | SR9009 | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease neuroprotection / motor improvement (preclinical) |
| srt2104 | SRT2104 | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (preclinical) |
| ss31 | SS-31 (elamipretide) | clinical | therapeutic | parkinsonism | [parkinsonism] Neurodegenerative disease (Alzheimer's, Parkinson's, neuroprotection) |
| tesof | Tesofensine | clinical | causal+therapeutic | dyskinesia, parkinsonism | [dyskinesia] Dyskinesia / oro-facial stereotypy; [parkinsonism] Parkinson's disease (investigational, failed) |
| thn102 | THN102 | clinical | causal+therapeutic | dyskinesia, parkinsonism, tremor | [dyskinesia] Motor effects (dyskinesia, hyperkinesia, tremor); [parkinsonism] Improved excessive daytime sleepiness in Parkinson's disease |
| isrib | trans-ISRIB | clinical | causal | dystonia | [dystonia] dystonia-like motor circuit perturbation (theoretical) |
| isrba17 | trans-ISRIB-A17 | clinical | causal | dystonia | [dystonia] corticostriatal plasticity shift / dystonia-relevant motor risk |
| tropi | Tropisetron HCl | clinical | causal | extrapyramidal | [extrapyramidal] Extrapyramidal symptoms (rare) |
| tudca | TUDCA | clinical | therapeutic | dystonia, parkinsonism | [dystonia] DYT1 (TOR1A) torsion dystonia; [parkinsonism] Parkinson's disease |
| tz650 | TZ-650 (nor-selegiline) HCl | clinical | causal+therapeutic | dyskinesia, parkinsonism | [dyskinesia] Dyskinesia (levodopa-induced, potentiated); [parkinsonism] Parkinson's disease (symptomatic adjunct) |
| ulot | Ulotaront HCl | clinical | therapeutic | parkinsonism, extrapyramidal | [parkinsonism] Parkinson disease psychosis [investigational]; [extrapyramidal] Absence of EPS, metabolic, and prolactin adverse effects |
| urob | Urolithin B | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (indication, preclinical) |
| vgx1027 | VGX-1027 (milesmidine) | clinical | therapeutic | parkinsonism | [parkinsonism] Neuroinflammatory disorders (autism, Parkinson's) |
| vip | VIP | clinical | therapeutic | parkinsonism | [parkinsonism] Parkinson's disease (neuroprotection, investigational) |
| vmat2 | VMAT2 upregulator | clinical | causal+therapeutic | dyskinesia, parkinsonism | [dyskinesia] Hyperdopaminergia / dyskinesia risk; [parkinsonism] Parkinson's disease (neuroprotection, preclinical) |
| vori | Vorinostat (SAHA) | clinical | causal | akathisia, dyskinesia, extrapyramidal | [akathisia] Motor effects (akathisia/EPS/dyskinesia) - hypothesized only; [dyskinesia] Motor effects (akathisia/EPS/dyskinesia) - hypothesized only |

## EPS-silent: 123 compounds

No EPS term in any node label or edge condition. Full list in `data/eps-rollup.json` (`eps_silent`). First 30:

a3 (Adenosine A3 agonist) · aaz (AAZ-A-154) · abbvint (Fosigotifator (ABBV-CLS-7262) Intermediate 11) · acd856 (ACD856) · adipo (Adipotide (FTPP)) · af710 ((RAC)-AF710B) · am1mq (5-Amino-1MQ) · androst (Androstadienone) · anir (Aniracetam) · ara290 (ARA-290 (cibinetide)) · atic (Aticaprant) · atx304 (ATX-304) · bfi (2-BFI) · bpc157 (BPC-157) · bpn (BPN14770) · bpone (BP-ONE-S (oral blend)) · bpthree (BP-THREE-R (oral blend)) · c054 (522-054) · ca2 (CA2-binding steroid derivatives) · cad031 (CAD031) · cagri (CAGRI (cagrilintide)) · cagrisema (Cagri/GLP-1-Sm (CagriSema)) · ce158 (CE-158 (sulfate)) · cjc1295 (CJC-1295 (±DAC / no-DAC)) · clorg (Clorgyline) · colu (Coluracetam) · cpb33 (3,3-Diphenylcyclobutanamine HCl) · creat (Creatine-dependent thermogenic) · cxxc5 (CXXC5-DVL inhibitor) · cyp26 (CYP26B1 inhibitor) — and 93 more

Restless-legs-only flags (RLS matched but no EPS bucket): 2.

## Caveats

- Label-text matching is a **hint**, not a verdict: a compound can be EPS-relevant with no label carrying the term, and a 'treats parkinsonism' indication is the opposite polarity of an 'extrapyramidal adverse effect'. The `role_hints` column only separates causal (adverse_effect) from therapeutic (indication/clinical_effect) signals; phenotype/mechanism hits are neither.
- Buckets are independent string flags — 'tardive dyskinesia' counts in both `tardive` and `dyskinesia`; no clinical knowledge is implied by any bucket.
- Node notes and edge `via`/quant fields are not searched; ontology IDs (`primary_id`) ride along on every hit in the JSON for the condition-graph join.
- Zero OpenEvidence asks were made to produce this file.
