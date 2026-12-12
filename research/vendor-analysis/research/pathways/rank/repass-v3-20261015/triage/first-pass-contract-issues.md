# Preserved first-pass contract issues — MUST reconcile before acceptance

These are not silently normalized or counted as accepted scientific annotations. Original reviews remain unchanged; final records must satisfy every strict contract check.

## para/acute/1#1

{
  "record": "para",
  "key": "acute/1",
  "claimIndex": 1,
  "message": "V3 validation: para/acute/1#1: invalid phenotype/domain/kind/state combination; no output written.",
  "claim": {
    "quote": "akathisia was not identified as a signal",
    "phenotype": "akathisia",
    "subject": "istradefylline",
    "relation": "class",
    "domain": "human",
    "kind": "unassessed",
    "states": [
      "unspecified"
    ],
    "timingBasis": "No akathisia onset/duration supplied.",
    "context": "No signal highlighted, but event counts, surveillance sensitivity and an akathisia-specific negative endpoint are not supplied; not evidence of absence.",
    "study": "Istradefylline PD safety RCT/FAERS bundle 2024-2026",
    "citationIndices": [
      0,
      1
    ]
  },
  "reason": "Split istradefylline dyskinesia signal from non-identification of an akathisia signal. Signal non-detection in a FAERS/RCT summary is not a targeted
zero-event or comparative akathisia result; no protective akathisia count.",
  "fullSource": {
    "finding": "In istradefylline (selective A2A antagonist) pharmacovigilance and pooled RCT safety data, dyskinesia, hallucination and freezing were signals but
akathisia was not identified as a signal; i.e., a clinically used A2A antagonist did not surface akathisia.",
    "context": {
      "population": "PD patients on adjunct istradefylline (FAERS + pooled RCTs)",
      "scale": "FAERS disproportionality / TEAE reporting",
      "latency": "",
      "reversibility": "",
      "phenomenology": "objective"
    },
    "grade": "E1",
    "citations": [
      {
        "id": null,
        "title": "Analysis of post-market adverse events of istradefylline: a real-world study based on FAERS database",
        "year": 2024
      },
      {
        "id": null,
        "title": "Safety Profile of Istradefylline in Parkinson's Disease: A Meta-Analysis of Randomized Controlled Trials and Disproportionality Analysis Using FAERS",
        "year": 2026
      }
    ],
    "inferred": false
  }
}

## para/human/0#1

{
  "record": "para",
  "key": "human/0",
  "claimIndex": 1,
  "message": "V3 validation: para/human/0#1: invalid phenotype/domain/kind/state combination; no output written.",
  "claim": {
    "quote": "akathisia was not identified as a signal",
    "phenotype": "akathisia",
    "subject": "istradefylline",
    "relation": "class",
    "domain": "human",
    "kind": "unassessed",
    "states": [
      "unspecified"
    ],
    "timingBasis": "No onset or duration supplied.",
    "context": "Summary of signal detection without akathisia counts/ascertainment; not demonstrated tolerability-null.",
    "study": "Istradefylline FAERS post-market analysis 2024",
    "citationIndices": [
      0
    ]
  },
  "reason": "Ungraded FAERS representation does not earn an invented grade/weight. Retain class dyskinesia association and qualify akathisia signal omission as
unassessed, not anti-akathisia.",
  "fullSource": {
    "type": "pharmacovigilance",
    "finding": "In FAERS analyses of the selective A2A antagonist istradefylline, dyskinesia (and hallucination, freezing) were disproportionality signals; akathisia
was not identified as a signal.",
    "citations": [
      {
        "id": null,
        "title": "Analysis of post-market adverse events of istradefylline: a real-world study based on FAERS database",
        "year": 2024
      }
    ]
  }
}

## para/human/1#1

{
  "record": "para",
  "key": "human/1",
  "claimIndex": 1,
  "message": "V3 validation: para/human/1#1: invalid phenotype/domain/kind/state combination; no output written.",
  "claim": {
    "quote": "no akathisia signal reported",
    "phenotype": "akathisia",
    "subject": "istradefylline",
    "relation": "class",
    "domain": "human",
    "kind": "unassessed",
    "states": [
      "unspecified"
    ],
    "timingBasis": "No akathisia onset/duration supplied.",
    "context": "No granular akathisia endpoint/result supplied by this report; not zero events.",
    "study": "Istradefylline PD safety RCT/FAERS bundle 2024-2026",
    "citationIndices": [
      0
    ]
  },
  "reason": "Do not convert dyskinesia excess or OFF-time benefit into akathisia axes. Retain dyskinesia harm despite increased ON time without troublesome
dyskinesia; no reported akathisia signal is not a measured negative.",
  "fullSource": {
    "type": "RCT",
    "finding": "Pooled/meta-analyzed RCTs show istradefylline (A2A antagonist) increases dyskinesia as the most frequent adverse event (~15-18% vs ~8-10% placebo; OR
~1.77) while reducing OFF time and increasing ON time without troublesome dyskinesia; no akathisia signal reported.",
    "citations": [
      {
        "id": null,
        "title": "Safety Profile of Istradefylline in Parkinson's Disease: A Meta-Analysis of Randomized Controlled Trials and Disproportionality Analysis Using FAERS",
        "year": 2026
      }
    ]
  }
}

## dicaf/human/0#1

{
  "record": "dicaf",
  "key": "human/0",
  "claimIndex": 1,
  "message": "V3 validation: dicaf/human/0#1: invalid phenotype/domain/kind/state combination; no output written.",
  "claim": {
    "quote": "akathisia was not reported as a notable signal",
    "phenotype": "akathisia",
    "subject": "istradefylline",
    "relation": "class",
    "domain": "human",
    "kind": "unassessed",
    "states": [
      "unspecified"
    ],
    "timingBasis": "No akathisia onset/duration supplied.",
    "context": "Signal-summary omission/non-detection, not demonstrated absence or targeted assessment; no positive anti-akathisia support.",
    "study": "Istradefylline PD safety RCT/FAERS bundle 2024-2026",
    "citationIndices": [
      0
    ]
  },
  "reason": "Clinical class dyskinesia signal retained as such; 'not a notable signal' supplies no akathisia-specific zero-event or comparative negative. Ungraded
human report is metadata, not a weight.",
  "fullSource": {
    "type": "pharmacovigilance",
    "finding": "Across istradefylline (selective A2A antagonist) RCTs and FAERS analyses, dyskinesia was the most frequent adverse event (OR ~1.77 vs placebo) with
hallucinations and nausea; akathisia was not reported as a notable signal — no human data showing a selective A2A antagonist causes akathisia.",
    "citations": [
      {
        "id": null,
        "title": "Safety Profile of Istradefylline in Parkinson's Disease: A Meta-Analysis of Randomized Controlled Trials and Disproportionality Analysis Using FAERS",
        "year": 2026
      }
    ]
  }
}

## thn102/acute/0#0

{
  "record": "thn102",
  "key": "acute/0",
  "claimIndex": 0,
  "message": "V3 validation: thn102/acute/0#0: invalid phenotype/domain/kind/state combination; no output written.",
  "claim": {
    "quote": "TEAE table (≥2 subjects) listed no dyskinesia, hyperkinesia, tremor, akathisia, restlessness or any extrapyramidal term",
    "phenotype": "akathisia",
    "subject": "THN102 (modafinil + low-dose flecainide)",
    "relation": "direct",
    "domain": "human",
    "kind": "unassessed",
    "states": [
      "unspecified"
    ],
    "timingBasis": "Two-week treatment periods do not give akathisia onset or an event-specific result.",
    "context": "PD with EDS, N=75 crossover, 82% dopamine agonists/high antiparkinsonian load. Thresholded AE list omission does not exclude single events; no
supplied BARS result or targeted akathisia enumeration.",
    "study": "PMID:34709684 THN102 PD EDS phase2a crossover 2022",
    "citationIndices": [
      0
    ]
  },
  "reason": "Named THN102 mixture was tested, but an AE table limited to events in >=2 subjects cannot establish zero akathisia events. MDS-UPDRS unchanged is a
motor-score negative, not an akathisia assessment. Preserve observed muscle spasms separately, without relabeling EPS.",
  "fullSource": {
    "finding": "THN102 Phase 2a crossover in Parkinson's disease (N=75, 2-week periods): MDS-UPDRS did not differ across treatment periods and the TEAE table (≥2
subjects) listed no dyskinesia, hyperkinesia, tremor, akathisia, restlessness or any extrapyramidal term; only musculoskeletal 'muscle spasms' (2 subjects, 200/2 arm)",
    "context": {
      "population": "Parkinson's disease with EDS, high antiparkinsonian load (82% on dopamine agonists)",
      "scale": "MDS-UPDRS; TEAE table",
      "latency": "within 2-week exposure",
      "reversibility": "",
      "phenomenology": "both"
    },
    "grade": "E1",
    "citations": [
      {
        "id": "PMID:34709684",
        "title": "THN 102 for Excessive Daytime Sleepiness Associated With Parkinson's Disease: A Phase 2a Trial",
        "year": 2022
      }
    ],
    "inferred": false
  }
}

## thn102/acute/3#0

{
  "record": "thn102",
  "key": "acute/3",
  "claimIndex": 0,
  "message": "V3 validation: thn102/acute/3#0: invalid phenotype/domain/kind/state combination; no output written.",
  "claim": {
    "quote": "the Barnes Akathisia Rating Scale was applied but no akathisia outcome was reported",
    "phenotype": "akathisia",
    "subject": "modafinil",
    "relation": "component",
    "domain": "human",
    "kind": "unassessed",
    "states": [
      "unspecified"
    ],
    "timingBasis": "No reported BARS outcome, onset or duration.",
    "context": "Schizophrenia RCTs summarized by 2019 Cochrane; assessment recorded but result unavailable. No negative value may be invented, and no trial-length
transfer to persistent akathisia.",
    "study": "Modafinil schizophrenia RCTs Cochrane 2019 unreported BARS",
    "citationIndices": [
      0
    ]
  },
  "reason": "BARS applied but no outcome reported is unassessed, not null. No THN102 akathisia report and FAERS failure to list modafinil among dyskinesia risk
factors cannot establish akathisia protection or symptom efficacy.",
  "fullSource": {
    "finding": "Akathisia specifically: not reported with THN102; in modafinil schizophrenia RCTs the Barnes Akathisia Rating Scale was applied but no akathisia
outcome was reported; a FAERS disproportionality analysis did not identify modafinil among drugs that are independent risk factors for drug-induced dyskinesia",
    "context": {
      "population": "",
      "scale": "Barnes Akathisia Rating Scale; FAERS 2004-2024",
      "latency": "",
      "reversibility": "",
      "phenomenology": ""
    },
    "grade": "E2",
    "citations": [
      {
        "id": null,
        "title": "Modafinil for people with schizophrenia or related disorders",
        "year": 2019
      },
      {
        "id": null,
        "title": "Drug-induced movement disorder: A disproportionality analysis using the FDA adverse event reporting system (FAERS) from 2004 to 2024",
        "year": 2025
      }
    ],
    "inferred": false
  }
}

## thn102/human/0#0

{
  "record": "thn102",
  "key": "human/0",
  "claimIndex": 0,
  "message": "V3 validation: thn102/human/0#0: invalid phenotype/domain/kind/state combination; no output written.",
  "claim": {
    "quote": "no dyskinesia, hyperkinesia, tremor, akathisia or extrapyramidal TEAE",
    "phenotype": "akathisia",
    "subject": "THN102 (modafinil + low-dose flecainide)",
    "relation": "direct",
    "domain": "human",
    "kind": "unassessed",
    "states": [
      "unspecified"
    ],
    "timingBasis": "No akathisia-specific onset/duration or complete event counts.",
    "context": "Same N=75 PD crossover; detailed source acute/0 specifies >=2-subject AE listing, so this shorter statement must not overrule missing granular
assessment. No fabricated report grade/weight.",
    "study": "PMID:34709684 THN102 PD EDS phase2a crossover 2022",
    "citationIndices": [
      0
    ]
  },
  "reason": "Categorical ungraded paraphrase 'no akathisia TEAE' is bounded by the detailed acute/0 thresholded >=2-subject table; treat akathisia as unassessed, not
null. Motor-score unchanged and muscle spasms remain distinct endpoints in same trial.",
  "fullSource": {
    "type": "RCT",
    "finding": "THN102 Phase 2a in Parkinson's disease (N=75): no dyskinesia, hyperkinesia, tremor, akathisia or extrapyramidal TEAE; MDS-UPDRS unchanged across
periods; only 'muscle spasms' in 2 subjects",
    "citations": [
      {
        "id": "PMID:34709684",
        "title": "THN 102 for Excessive Daytime Sleepiness Associated With Parkinson's Disease: A Phase 2a Trial",
        "year": 2022
      }
    ]
  }
}

## thn102/inv/0#0

{
  "record": "thn102",
  "key": "inv/0",
  "claimIndex": 0,
  "message": "V3 validation: thn102/inv/0#0: invalid phenotype/domain/kind/state combination; no output written.",
  "claim": {
    "quote": "No akathisia reported in any THN102 trial",
    "phenotype": "akathisia",
    "subject": "THN102 (modafinil + low-dose flecainide)",
    "relation": "direct",
    "domain": "human",
    "kind": "unassessed",
    "states": [
      "unspecified"
    ],
    "timingBasis": "No event-specific akathisia timing; short trials cannot establish late/withdrawal/persistent negatives.",
    "context": "Primary detailed PD AE table is thresholded >=2 subjects; no adequate enumeration/validated akathisia result supplied. Absent report is unknown, not
zero events.",
    "study": "PMID:34709684 THN102 PD EDS phase2a crossover 2022",
    "citationIndices": [
      0
    ]
  },
  "reason": "Mixed inventory: no THN102 report is not granular negative, modafinil BARS is unreported not null, and dopamine-hypofunction argument is inference. Do
not copy all four source tags into scored states.",
  "fullSource": {
    "condition": "Akathisia / motor restlessness",
    "what_is_documented": "No akathisia reported in any THN102 trial; the modafinil-for-schizophrenia RCTs recorded the Barnes Akathisia Rating Scale but reported no
akathisia outcome; mechanistically, modafinil raises dopamine, the opposite of the D2-hypofunction model of akathisia, so a causal signal is neither documented nor
mechanistically predicted",
    "states": [
      "acute",
      "tardive",
      "withdrawal",
      "chronic_persistent"
    ],
    "grade": "E2",
    "citations": [
      {
        "id": "PMID:34709684",
        "title": "THN 102 for Excessive Daytime Sleepiness Associated With Parkinson's Disease: A Phase 2a Trial",
        "year": 2022
      },
      {
        "id": null,
        "title": "Modafinil for people with schizophrenia or related disorders",
        "year": 2019
      },
      {
        "id": null,
        "title": "The Mechanism of Drug-Induced Akathisia",
        "year": 2011
      }
    ],
    "inferred": false
  }
}

## thn102/inv/0#1

{
  "record": "thn102",
  "key": "inv/0",
  "claimIndex": 1,
  "message": "V3 validation: thn102/inv/0#1: invalid phenotype/domain/kind/state combination; no output written.",
  "claim": {
    "quote": "recorded the Barnes Akathisia Rating Scale but reported no akathisia outcome",
    "phenotype": "akathisia",
    "subject": "modafinil",
    "relation": "component",
    "domain": "human",
    "kind": "unassessed",
    "states": [
      "unspecified"
    ],
    "timingBasis": "BARS collected, result/onset/duration absent.",
    "context": "Schizophrenia RCTs Cochrane2019; missing outcome cannot be tolerability_null or efficacy_null and is not mixture exposure.",
    "study": "Modafinil schizophrenia RCTs Cochrane 2019 unreported BARS",
    "citationIndices": [
      1
    ]
  },
  "reason": "Mixed inventory: no THN102 report is not granular negative, modafinil BARS is unreported not null, and dopamine-hypofunction argument is inference. Do
not copy all four source tags into scored states.",
  "fullSource": {
    "condition": "Akathisia / motor restlessness",
    "what_is_documented": "No akathisia reported in any THN102 trial; the modafinil-for-schizophrenia RCTs recorded the Barnes Akathisia Rating Scale but reported no
akathisia outcome; mechanistically, modafinil raises dopamine, the opposite of the D2-hypofunction model of akathisia, so a causal signal is neither documented nor
mechanistically predicted",
    "states": [
      "acute",
      "tardive",
      "withdrawal",
      "chronic_persistent"
    ],
    "grade": "E2",
    "citations": [
      {
        "id": "PMID:34709684",
        "title": "THN 102 for Excessive Daytime Sleepiness Associated With Parkinson's Disease: A Phase 2a Trial",
        "year": 2022
      },
      {
        "id": null,
        "title": "Modafinil for people with schizophrenia or related disorders",
        "year": 2019
      },
      {
        "id": null,
        "title": "The Mechanism of Drug-Induced Akathisia",
        "year": 2011
      }
    ],
    "inferred": false
  }
}
