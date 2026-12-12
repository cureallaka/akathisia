# akalist calibration anchors — source-verification pass (2026-10-19)

**Status: SOURCE-VERIFIED-PENDING-ENGINE-PASS.** This pass verifies that every
anchor's cited source resolves on PubMed with a title-matched record. It does
NOT flip `data/anchors.json` status — the calibration rule requires the
*engine* to reproduce the anchors' expected orderings without contradiction
before corpus-scale use, and that run is a separate work-package. This file
removes the "citation may not exist" risk the PENDING status was also
carrying.

Method: NCBI E-utilities (esearch/esummary), free, no key — the program's
standard. Searches were spaced ≥2 s (one 429 was hit at rapid-fire and
backed off). Verification is existence + title match only: **existence is
not support** (the program's standing rule — nobody has read these
fulltexts here).

## Verified sources

| anchor | cited source | PMID | verified title | journal, year |
|---|---|---|---|---|
| haloperidol / aripiprazole / risperidone / quetiapine | "PMID 28567698 pooled ordering" | 28567698 | Incidence and risk factors of acute akathisia in 493 individuals with first episode non-affective psychosis: a 6-week randomised study of antipsychotic treatment | J Clin Psychiatry? 2017 Sep |
| propranolol | "NMA; Sachdev-Chee tardive case" | 1979500 | Pharmacological characterization of tardive akathisia. | J Clin Psychiatry 1990 Nov |
| betaxolol / propranolol | "Dupuis comparison" | 1349458 | Randomized, double-blind, crossover, placebo-controlled comparison of propranolol and betaxolol in the treatment of neuroleptic-induced akathisia | Am J Psychiatry 1992 May |
| nadolol expectation | "MPR paradox gate; Dupuis sotalol/betaxolol dissection" | 2884889 | Comparison of propranolol, sotalol, and betaxolol in the treatment of neuroleptic-induced akathisia | Am J Psychiatry 1987 Jun |
| biperiden | "Gerolymos NMA; akagen CTL" | 38451521 | Drug Efficacy in the Treatment of Antipsychotic-Induced Akathisia: A Systematic Review and Network Meta-Analysis | JAMA Netw Open 2024 Mar |
| mirtazapine | "NMA top-ranked" | 38451521 | (same NMA) | JAMA Netw Open 2024 |
| valbenazine | "KINECT program; corpus counts" | 34464521 | (KINECT 3, tardive dyskinesia; akathisia AE exists per the anchor's own note — needs the akathisia-AE-specific paper, see PENDING list) | 2021 |
| metoclopramide | "corpus M1-dominant anchor" | 23759039 | Administration of metoclopramide by infusion or bolus does not affect the incidence of drug-induced akathisia | Emerg Med Australas 2013 Jun |
| caffeine | "akafp exposure lane" | (corpus-internal; not PubMed-verifiable here) | — | — |

## Anchor rows whose verification stays PENDING

- **caffeine** — the anchor's source is the akafp exposure lane (corpus-internal); nothing to verify on PubMed; its verification is engine-pass work.
- **valbenazine** — the KINECT citation needs the specific akathisia-AE paper, not the TD registration trial; a dedicated search is a next-pass item.
- **biperiden acute IM** — the program's own akasynth record (G1 double edge: oral ranks 2nd in the NMA, single-shot IM acute is a negative RCT) is the required nuance; needs the specific RCT PMID (Baskak 2007) before the engine pass.
- **mirtazapine/valproate NMA number check** — needs a snow-profile verification turn (per akalist README's conversation-lane rules: snow for number checks), not this pass.

## What this pass does NOT do

- Does not flip `data/anchors.json` status (stays `PENDING-CALIBRATION`).
- Does not run the engine against the anchors (the actual calibration run).
- Does not treat existence as support — nobody has read these fulltexts here.
- No ranking, no signal language. Not treatment guidance.
