// Curated condition-concept table for the condition roll-up (IDEAS.md §3 "condition dimension"
// + §4A condition-treater vs pathway-treater sorting) — ZERO OpenEvidence asks.
// Companion to tools/eps-rollup.mjs: the 11 EPS bucket matchers below are copied VERBATIM from
// eps-rollup.mjs (its BUCKETS table, lines 24–34) so EPS counts stay cross-checkable against
// data/eps-rollup.json. Mechanism research only — not evidence, not dosing or medical guidance.
//
// Matcher policy (deliberate):
// - Regexes are case-insensitive and tested against node LABEL text only (never notes/via).
// - Matchers are direction-agnostic ON PURPOSE: /anxi/ catches "anxiolytic-like" AND "anxiogenic";
//   that is correct here because the rollup reports node kind + edge grade/sign downstream —
//   polarity is carried by node kind (indication/clinical_effect vs adverse_effect) + grade,
//   never by the matcher.
// - Concepts are independent string flags and OVERLAP BY DESIGN: "tardive dyskinesia" hits both
//   `tardive` and `dyskinesia`; "Parkinson's disease" (the indication) hits both `parkinsonism`
//   (EPS bucket, kept verbatim for parity — the bucket deliberately lumps the indication with the
//   parkinsonism sign) and `parkinsons_disease` (separate concept); "obstructive sleep apnea" hits
//   both `insomnia_sleep` and `cough_airway`. Kinds/roles disambiguate downstream.
// - Stems are kept conservative (no bare high-collision stems where a near-miss would mislead,
//   e.g. `urination_urinary` uses \bbladder so "gallbladder" cannot match; `major_depression`
//   lookbehind-guards "respiratory/CNS depression" away from the mood concept).

export const THEMES = [
  "EPS & motor",
  "Psychosis & mood",
  "Anxiety & sleep",
  "Metabolic & endocrine",
  "Neurodegenerative & cognition",
  "Pain",
  "Addiction",
  "Somatic & safety",
];

export const CONCEPTS = [
  // ---- EPS & motor — the 11 bucket matchers copied VERBATIM from tools/eps-rollup.mjs ----
  // (ids identical to the eps-rollup bucket ids so counts cross-check against data/eps-rollup.json;
  //  buckets are independent — "tardive dyskinesia" hits both `tardive` and `dyskinesia`.)
  { id: "akathisia", label: "Akathisia", theme: "EPS & motor", re: /akathisi/i },
  { id: "tardive", label: "Tardive dyskinesia", theme: "EPS & motor", re: /tardive/i },
  { id: "dyskinesia", label: "Dyskinesia", theme: "EPS & motor", re: /dyskinesi/i },
  { id: "dystonia", label: "Dystonia", theme: "EPS & motor", re: /dystoni/i },
  { id: "parkinsonism", label: "Parkinsonism", theme: "EPS & motor", re: /parkinson/i },
  { id: "bradykinesia", label: "Bradykinesia", theme: "EPS & motor", re: /bradykinesi/i },
  { id: "rigidity", label: "Rigidity / cogwheel", theme: "EPS & motor", re: /\brigidity|cogwheel/i },
  { id: "tremor", label: "Tremor", theme: "EPS & motor", re: /\btremor/i },
  { id: "rabbit_syndrome", label: "Rabbit syndrome", theme: "EPS & motor", re: /rabbit syndrome/i },
  { id: "extrapyramidal", label: "Extrapyramidal (EPS)", theme: "EPS & motor", re: /extrapyramidal|\beps\b/i },
  { id: "catalepsy", label: "Catalepsy", theme: "EPS & motor", re: /cataleps/i },

  // ---- Psychosis & mood ----
  { id: "schizophrenia_psychosis", label: "Schizophrenia & psychosis", theme: "Psychosis & mood",
    // "Schizophrenia — cognitive impairment / negative symptoms (investigational)";
    // "Hallucinations / psychosis (adverse)". Also catches antipsychotic-named nodes
    // ("Antipsychotic-induced weight gain / metabolic syndrome") — kind carries the reading.
    re: /schizophren|psychosi|psychotic|antipsychotic/i },
  { id: "major_depression", label: "Major depression", theme: "Psychosis & mood",
    // "Major depressive disorder (treatment)"; "Anhedonia / reward deficit improvement".
    // Exclude physiologic suppression (including marrow and motor depression), without excluding
    // a separate mood term elsewhere in the same label. Grade alone cannot disambiguate the label.
    re: /(?<!(?:respiratory|CNS|central nervous system|ha?ematopoietic|bone[ -]marrow|motor|IV|synaptic|cortical[ -]spreading|long[ -]term|short[ -]term)[\s-]+)\bdepress(?!ant|ed neuromuscular)|\bMDD\b|anhedoni/i },
  { id: "mania_bipolar", label: "Mania & bipolar", theme: "Psychosis & mood",
    // "Bipolar depression (hypothesized class indication)";
    // "Treatment-emergent mania / hypomania (adverse)".
    re: /\bmani(?:a|c)\b|hypoman|bipolar/i },

  // ---- Anxiety & sleep ----
  { id: "anxiety", label: "Anxiety", theme: "Anxiety & sleep",
    // "Anxiolytic effect (preclinical)"; "Anxiety-like behavior (anxiogenic)". Both polarities
    // intentionally match — polarity rides on node kind + grade, not the matcher.
    re: /\banxi/i },
  { id: "insomnia_sleep", label: "Insomnia & sleep", theme: "Anxiety & sleep",
    // "Insomnia / sleep-onset insomnia (treated)";
    // "Improved total sleep time / reduced WASO (treats insomnia)". Also narcolepsy/hypersomnia,
    // somnolence AEs, circadian sleep-wake disorders, and OSA ("Obstructive sleep apnea (approved)").
    re: /\binsomni|\bsleep|somnolen|narcolep|hypersomn|circadian|\bWASO\b/i },

  // ---- Metabolic & endocrine ----
  { id: "obesity_weight", label: "Obesity & weight", theme: "Metabolic & endocrine",
    // "Weight gain (adverse)"; "Obesity / type 2 diabetes (indication, preclinical)".
    // Both weight GAIN (AE) and weight LOSS (AE or intended effect) match — kind + grade carry direction.
    re: /obesit|overweight|\bweight|\bBMI\b|adipos|body[- ]weight/i },
  { id: "diabetes_glycemic", label: "Type-2 diabetes & glycemic", theme: "Metabolic & endocrine",
    // "Type 2 diabetes mellitus (candidate indication)"; "HbA1c reduction / glycemic control".
    // Also catches insulin-resistance/glucose phenotypes ("Improved insulin sensitivity") and
    // hyperglycemia AEs ("GH-driven hyperglycemia / insulin resistance") — kind carries polarity.
    re: /diabet|glycemi|insulin|\bHbA1c\b|hyperglycem|hypoglycem|glucose|\bT2D\b|\bT2DM\b/i },
  { id: "masld_nafld", label: "MASLD / NAFLD / MASH", theme: "Metabolic & endocrine",
    // "MASLD / MASH (proposed indication)"; "Hepatic steatosis & fibrosis" (phenotype).
    re: /MASLD|NAFLD|\bNASH\b|\bMASH\b|steatohepat|steatos|fatty liver|hepatic fat|liver fat/i },

  // ---- Neurodegenerative & cognition ----
  { id: "alzheimers_cognition", label: "Alzheimer's & cognition", theme: "Neurodegenerative & cognition",
    // "Alzheimer's disease / cognitive impairment (indication)";
    // "Vascular cognitive impairment / dementia". Deliberately broad over cognition vocabulary
    // (cognit/memory/amnesia/MCI) so the theme's cognition half is covered; disease vs generic
    // cognition is separable downstream by label text.
    re: /alzheimer|dementia|\bMCI\b|\bcognit|\bmemory|\bamnes/i },
  { id: "parkinsons_disease", label: "Parkinson's disease (indication)", theme: "Neurodegenerative & cognition",
    // "Parkinson's disease (treatment)"; "Parkinson disease OFF time (indication)".
    // SAME regex as the `parkinsonism` EPS bucket BY DESIGN (verbatim parity requirement): the
    // bucket lumps the indication with the parkinsonism sign; kinds shown downstream disambiguate.
    re: /parkinson/i },
  { id: "neuroprotection", label: "Neuroprotection", theme: "Neurodegenerative & cognition",
    // "Neuroprotection (PD / AD models)"; "Retinal neuroprotection (preclinical)".
    re: /neuroprotect/i },
  { id: "stroke", label: "Stroke", theme: "Neurodegenerative & cognition",
    // "Ischemic stroke (MCAO/reperfusion)"; "Post-stroke cognitive impairment (prospective)".
    // Also cerebrovascular labels ("chronic cerebral ischemia", "cerebrovascular insufficiency").
    re: /stroke|cerebral ischem|cerebrovascular|\bMCAO\b/i },
  { id: "adhd", label: "ADHD", theme: "Neurodegenerative & cognition",
    // "ADHD (investigational; pediatric benefit)"; "Attention-deficit / hyperactivity disorder".
    // Theme assignment is a curation call: attention/cognition disorder, closest available theme
    // (not neurodegenerative). "hyperactivity" is only matched inside "hyperactivity disorder" to
    // avoid sweeping locomotor-hyperactivity phenotypes.
    re: /\bADHD\b|attention[- ]deficit|hyperactivity disorder/i },

  // ---- Pain ----
  { id: "pain_analgesia", label: "Pain & analgesia", theme: "Pain",
    // "Neuropathic pain (investigational)"; "Analgesia / antinociception". Also allodynia,
    // hyperalgesia, neuralgia, and headache ("Withdrawal / rebound headache").
    re: /\bpain|analgesi|antinocicept|nocicept|hyperalgesi|allodyni|neuralgia|headache/i },
  { id: "migraine", label: "Migraine", theme: "Pain",
    // "Migraine prophylaxis"; "Vestibular migraine (attempted use)".
    re: /migraine/i },

  // ---- Addiction ----
  { id: "addiction_sud", label: "Substance use & addiction", theme: "Addiction",
    // "Alcohol use disorder (treatment)"; "Precipitated opioid withdrawal (adverse)". Also
    // craving/dependence/relapse vocabulary, specific drugs (nicotine/cocaine/methamphetamine/
    // cannabis), and self-administration/reinstatement phenotypes. Deliberately does NOT use bare
    // /reward/ (that would sweep every motivational phenotype); abuse-liability phenotypes are
    // still covered via addict/dependence/self-administration stems.
    re: /addict|use disorder|substance|withdrawal|craving|dependence|relapse|\bnicotine\b|cocaine|methamphetamine|cannabis|\bAUD\b|\bSUD\b|self-administration|reinstate/i },

  // ---- Somatic & safety ----
  { id: "seizure_epilepsy", label: "Seizure & epilepsy", theme: "Somatic & safety",
    // "Dravet syndrome seizure control"; "Seizures / proconvulsant effect (theoretical)".
    // Spans the epilepsy condition and proconvulsant safety signals; theme assignment is a curation
    // call — kinds/roles carry the reading.
    re: /seizure|epilep|convuls|anticonvulsant|epileptiform|ictogenesis/i },
  { id: "inflammation", label: "Inflammation", theme: "Somatic & safety",
    // "Anti-inflammatory effect (acute lung injury / COPD models)";
    // "Reduced systemic inflammation (CRP, IL-6)". Also neuroinflammation ("neuroinflamm…").
    re: /inflammat|anti-inflammatory|\bCRP\b|\bIL-?6\b|cytokine/i },
  { id: "cardiotoxicity", label: "Cardiotoxicity", theme: "Somatic & safety",
    // "Doxorubicin-induced cardiotoxicity"; "QT prolongation / Torsades de Pointes (adverse)".
    // Also arrhythmia vocabulary — "Antihypertensive / antiarrhythmic effect" matches too; the
    // protective reading is carried by node kind, not the matcher.
    re: /cardiotox|cardiomyopath|myocarditis|QT[cs]? ?prolong|torsades|hERG|arrhythmi/i },
  { id: "hepatotoxicity", label: "Hepatotoxicity", theme: "Somatic & safety",
    // "Hepatotoxicity / transaminase elevation"; "Drug-induced liver injury (hepatotoxicity)".
    // Also ALT/AST/LFT vocabulary; "Hepatoprotection (reduced liver injury/fibrosis)" matches via
    // "liver injury" — protective direction rides on kind + grade.
    re: /hepatotox|liver injury|transaminas|\bALT\b|\bAST\b|hepatic failure|liver failure|fulminant/i },
  { id: "nausea_gi", label: "Nausea & GI", theme: "Somatic & safety",
    // "Nausea / vomiting (and GI intolerance)"; "Ileus / bowel obstruction / severe constipation".
    // Also gastroparesis / delayed gastric emptying.
    re: /nausea|vomit|emesis|gastrointest|\bGI\b|constipat|diarrhe|dyspepsi|gastropares|gastric emptying/i },
  { id: "sexual_dysfunction", label: "Sexual dysfunction", theme: "Somatic & safety",
    // "SSRI-induced sexual dysfunction"; "Erectile dysfunction (investigational indication)".
    // Also libido/priapism/HSDD/FSAD vocabulary.
    re: /sexual|erectile|libido|priapism|\bHSDD\b|\bFSAD\b/i },
  { id: "hair_growth", label: "Hair growth", theme: "Somatic & safety",
    // "Treatment of androgenetic alopecia"; "Hair loss (telogen effluvium)". Hair GROWTH
    // (indication) and hair LOSS (adverse) both match — kind carries polarity; hypertrichosis
    // (off-target hair growth AE) included.
    re: /hair|alopecia|hypertrichos|\banagen\b|\btelogen\b/i },
  { id: "skin_derm", label: "Skin & dermatologic", theme: "Somatic & safety",
    // "Atopic dermatitis / cutaneous inflammation"; "Pruritus / rash". Also psoriasis/eczema/acne,
    // urticaria, wound healing.
    re: /\bskin\b|dermat|cutaneous|psorias|eczema|\bacne\b|pruritus|\bitch|urticaria|wound healing|\brash\b/i },
  { id: "cough_airway", label: "Cough & airway", theme: "Somatic & safety",
    // "Asthma / COPD"; "Respiratory depression / apnea". Also bronch* vocabulary, ARDS, pneumonia/
    // pneumonitis, and "Nasopharyngitis / cough (adverse effect)".
    re: /cough|bronch|asthma|airway|\bCOPD\b|respiratory depression|\bARDS\b|\bapnea\b|pneumon/i },
  { id: "anticoag_bleeding", label: "Anticoagulation & bleeding", theme: "Somatic & safety",
    // "Bleeding risk / anticoagulant interaction"; "Venous thromboembolism (PE/DVT) (adverse effect)".
    // Also antiplatelet, coagulation, hemorrhage. (Does NOT match "thrombocytopenia" — different stem.)
    re: /anticoagul|antiplatelet|bleed|\bDVT\b|\bVTE\b|thrombos|coagul|hemorrhag/i },
  { id: "hypotension_bp", label: "Blood pressure & hypotension", theme: "Somatic & safety",
    // "Orthostatic hypotension (adverse)"; "Reduced systolic blood pressure". Direction-agnostic
    // on purpose: BP-elevation AEs and antihypertensive effects both match; kind + grade carry polarity.
    re: /hypotens|hypertens|blood pressure|\bBP\b|orthostatic|antihypertens|vasodilat/i },
  { id: "urination_urinary", label: "Urination & urinary", theme: "Somatic & safety",
    // "Urinary retention"; "Overactive bladder (approved indication)". Also polyuria/diuresis/
    // micturition/LUTS. \bbladder keeps "gallbladder" labels out of this concept.
    re: /urinar|micturit|polyuria|diuresis|urination|\bbladder\b|nocturia|\bLUTS\b/i },
];
