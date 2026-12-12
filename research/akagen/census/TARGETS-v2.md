# Target census v1 — the universe (Phase 3)

**HYPOTHESIS WING.** A row below means a public database links a molecule to a protein, or links one protein to another. It is **not** evidence about akathisia, **not** a ranking, and **not** treatment guidance. Nothing here is a reason for any person to start, stop or change a medication.

Generated `2026-10-02T14:07:59.282Z` by `census/build_census.mjs --rules rules_v2.json --targets targets-v2.json` from the pre-registered rules in `census/rules_v2.json`. No model and no OpenEvidence ask contributed any row. Built blind of akapath.

## Counts

| | n |
|---|---|
| targets total | 521 |
| Tier 1 (direct drug targets) | 132 |
| Tier 2 (one-step neighbours) | 389 |
| Tier 2 also matching a pre-registered family | 126 |
| with GTEx basal-ganglia expression | 513 |
| rated universe (universe_role=rated, universe v2) | 258 |
| null reservoir (universe_role=null_reservoir; 30 sampled per generation, fixed seed) | 263 |

## Inputs

- openFDA label generic-name terms: **112**
- PubMed MeSH-indexed substances: **300**
- molecules resolved to ChEMBL parents: **164**

## Tier 1 — direct drug targets

One row per human protein carrying a curated ChEMBL mechanism-of-action record for at least one input molecule. `roles` says whether the linked molecule entered as a trigger candidate (openFDA label mention) or a treatment candidate (NLM-indexed therapy literature); a molecule can be both, and that is recorded, not resolved.

| target | UniProt | action types | linked drug roles | GTEx caudate/putamen/NAc median TPM |
|---|---|---|---|---|
| ACHE | P22303 | INHIBITOR | treatment_candidate | 22.1 / 18.9 / 25.1 |
| ADORA1 | P30542 | ANTAGONIST | treatment_candidate | 29.3 / 30.8 / 27.1 |
| ADORA2A | P29274 | ANTAGONIST | treatment_candidate | 40.8 / 42.2 / 43.7 |
| ADORA2B | P29275 | ANTAGONIST | treatment_candidate | 6.6 / 5.4 / 8.2 |
| ADORA3 | P0DMS8 | ANTAGONIST | treatment_candidate | 2.5 / 1.7 / 2.2 |
| ADRA1A | P35348 | ANTAGONIST, AGONIST | treatment_candidate | 0.6 / 0.5 / 0.3 |
| ADRA1B | P35368 | ANTAGONIST, AGONIST | treatment_candidate | 1.9 / 1.1 / 1.6 |
| ADRA1D | P25100 | ANTAGONIST, AGONIST | treatment_candidate | 1.2 / 1.1 / 0.7 |
| ADRA2A | P08913 | ANTAGONIST, AGONIST | treatment_candidate, trigger_candidate | 0.6 / 0.3 / 0.5 |
| ADRA2B | P18089 | ANTAGONIST, AGONIST | treatment_candidate, trigger_candidate | 2.1 / 1.6 / 2.1 |
| ADRA2C | P18825 | ANTAGONIST, AGONIST | treatment_candidate, trigger_candidate | 27.8 / 23.7 / 17.7 |
| ADRB1 | P08588 | ANTAGONIST, AGONIST | treatment_candidate | 6.9 / 6.1 / 12.9 |
| ADRB2 | P07550 | ANTAGONIST, AGONIST | treatment_candidate | 0.9 / 0.8 / 0.9 |
| ADRB3 | P13945 | ANTAGONIST, AGONIST | treatment_candidate | 0.0 / 0.0 / 0.0 |
| ALDH5A1 | P51649 | INHIBITOR | treatment_candidate | 39.4 / 28.0 / 45.9 |
| CACNA1A | O00555 | MODULATOR | treatment_candidate | 13.7 / 10.6 / 15.2 |
| CACNA1B | Q00975 | BLOCKER, MODULATOR | treatment_candidate | 9.5 / 7.7 / 12.2 |
| CACNA1C | Q13936 | MODULATOR | treatment_candidate | 2.6 / 2.1 / 3.3 |
| CACNA1D | Q01668 | MODULATOR | treatment_candidate | 1.2 / 0.9 / 2.0 |
| CACNA1E | Q15878 | MODULATOR | treatment_candidate | 11.9 / 8.3 / 20.3 |
| CACNA1F | O60840 | MODULATOR | treatment_candidate | 0.4 / 0.3 / 0.4 |
| CACNA1G | O43497 | MODULATOR | treatment_candidate | 1.2 / 1.1 / 1.1 |
| CACNA1H | O95180 | MODULATOR | treatment_candidate | 18.8 / 16.6 / 18.9 |
| CACNA1I | Q9P0X4 | MODULATOR | treatment_candidate | 7.4 / 6.0 / 6.7 |
| CACNA1S | Q13698 | MODULATOR | treatment_candidate | 0.4 / 0.2 / 0.5 |
| CACNA2D1 | P54289 | MODULATOR | treatment_candidate | 8.4 / 6.0 / 10.5 |
| CACNA2D2 | Q9NY47 | MODULATOR | treatment_candidate | 9.1 / 6.4 / 11.4 |
| CACNA2D3 | Q8IZS8 | MODULATOR | treatment_candidate | 14.1 / 10.4 / 19.3 |
| CACNA2D4 | Q7Z3S7 | MODULATOR | treatment_candidate | 0.5 / 0.6 / 0.4 |
| CACNB1 | Q02641 | MODULATOR | treatment_candidate | 25.8 / 20.1 / 28.8 |
| CACNB2 | Q08289 | MODULATOR | treatment_candidate | 6.9 / 5.3 / 9.4 |
| CACNB3 | P54284 | MODULATOR | treatment_candidate | 22.3 / 15.1 / 21.7 |
| CACNB4 | O00305 | MODULATOR | treatment_candidate | 7.0 / 5.3 / 8.1 |
| CACNG1 | Q06432 | MODULATOR | treatment_candidate | 1.8 / 1.6 / 2.4 |
| CACNG2 | Q9Y698 | MODULATOR | treatment_candidate | 1.8 / 1.4 / 1.8 |
| CACNG3 | O60359 | MODULATOR | treatment_candidate | 28.9 / 18.1 / 33.5 |
| CACNG4 | Q9UBN1 | MODULATOR | treatment_candidate | 55.4 / 46.4 / 69.0 |
| CACNG5 | Q9UF02 | MODULATOR | treatment_candidate | 0.3 / 0.3 / 0.3 |
| CACNG6 | Q9BXT2 | MODULATOR | treatment_candidate | 0.2 / 0.2 / 0.2 |
| CACNG7 | P62955 | MODULATOR | treatment_candidate | 45.9 / 42.2 / 45.5 |
| CACNG8 | Q8WXS5 | MODULATOR | treatment_candidate | 12.2 / 9.8 / 19.6 |
| CALCA | P06881 | INHIBITOR | treatment_candidate | 0.0 / 0.0 / 0.0 |
| CALCB | P10092 | INHIBITOR | treatment_candidate | 0.1 / 0.1 / 0.1 |
| CHRM1 | P11229 | AGONIST, ANTAGONIST | treatment_candidate, trigger_candidate | 25.7 / 21.4 / 37.9 |
| CHRM2 | P08172 | ANTAGONIST | trigger_candidate | 0.4 / 0.4 / 0.2 |
| CHRM3 | P20309 | ANTAGONIST, AGONIST | treatment_candidate, trigger_candidate | 1.0 / 1.0 / 0.6 |
| CHRM4 | P08173 | AGONIST | trigger_candidate | 13.0 / 7.7 / 13.2 |
| CHRNA4 | P43681 | AGONIST | treatment_candidate | 2.0 / 1.4 / 2.3 |
| CHRNB2 | P17787 | AGONIST | treatment_candidate | 9.4 / 6.9 / 11.3 |
| CNR1 | P21554 | AGONIST | trigger_candidate | 12.9 / 12.0 / 7.5 |
| COMT | P21964 | INHIBITOR | treatment_candidate | 27.0 / 26.5 / 26.9 |
| DDC | P20711 | INHIBITOR | treatment_candidate | 0.8 / 0.6 / 1.4 |
| DRD1 | P21728 | ANTAGONIST | treatment_candidate, trigger_candidate | 29.5 / 22.5 / 31.5 |
| DRD2 | P14416 | ANTAGONIST, PARTIAL AGONIST, INVERSE AGONIST, AGONIST, MODULATOR | treatment_candidate, trigger_candidate | 40.7 / 45.7 / 51.9 |
| DRD3 | P35462 | ANTAGONIST, INVERSE AGONIST, AGONIST, MODULATOR | treatment_candidate, trigger_candidate | 0.5 / 0.4 / 2.9 |
| DRD4 | P21917 | ANTAGONIST, INVERSE AGONIST, AGONIST | treatment_candidate, trigger_candidate | 2.1 / 2.0 / 2.3 |
| DRD5 | P21918 | ANTAGONIST | treatment_candidate, trigger_candidate | 1.1 / 1.3 / 0.7 |
| FAAH | O00519 | INHIBITOR | treatment_candidate | 28.4 / 25.4 / 40.5 |
| GABBR1 | Q9UBS5 | AGONIST | treatment_candidate, trigger_candidate | 161.4 / 135.9 / 229.6 |
| GABBR2 | O75899 | AGONIST | treatment_candidate, trigger_candidate | 4.5 / 3.0 / 5.3 |
| GABRA1 | P14867 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 4.7 / 4.1 / 7.7 |
| GABRA2 | P47869 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 10.7 / 7.3 / 10.7 |
| GABRA3 | P34903 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 2.2 / 1.7 / 6.9 |
| GABRA4 | P48169 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 8.0 / 4.8 / 10.7 |
| GABRA5 | P31644 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 24.4 / 11.7 / 91.3 |
| GABRA6 | Q16445 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 0.2 / 0.1 / 0.3 |
| GABRB1 | P18505 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 2.8 / 1.7 / 2.9 |
| GABRB2 | P47870 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 8.3 / 5.5 / 8.7 |
| GABRB3 | P28472 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 10.1 / 6.9 / 15.1 |
| GABRD | O14764 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 41.4 / 30.6 / 54.4 |
| GABRE | P78334 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 0.7 / 0.9 / 0.9 |
| GABRG1 | Q8N1C3 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 21.0 / 13.3 / 21.2 |
| GABRG2 | P18507 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 3.5 / 2.4 / 7.7 |
| GABRG3 | Q99928 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 0.7 / 0.5 / 1.3 |
| GABRP | O00591 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 0.0 / 0.0 / 0.0 |
| GABRQ | Q9UN88 | POSITIVE ALLOSTERIC MODULATOR, ALLOSTERIC ANTAGONIST | treatment_candidate, trigger_candidate | 0.6 / 0.4 / 2.2 |
| GLRA1 | P23415 | POSITIVE MODULATOR | treatment_candidate | 0.1 / 0.1 / 0.0 |
| GLRB | P48167 | POSITIVE MODULATOR | treatment_candidate | 17.2 / 12.1 / 20.4 |
| GRIN1 | Q05586 | ANTAGONIST, NEGATIVE ALLOSTERIC MODULATOR | treatment_candidate | 95.4 / 74.0 / 119.2 |
| GRIN2A | Q12879 | ANTAGONIST, NEGATIVE ALLOSTERIC MODULATOR | treatment_candidate | 2.7 / 2.6 / 2.2 |
| GRIN2B | Q13224 | ANTAGONIST, NEGATIVE ALLOSTERIC MODULATOR | treatment_candidate | 4.0 / 2.3 / 5.6 |
| GRIN2C | Q14957 | ANTAGONIST, NEGATIVE ALLOSTERIC MODULATOR | treatment_candidate | 23.9 / 23.6 / 21.2 |
| GRIN2D | O15399 | ANTAGONIST, NEGATIVE ALLOSTERIC MODULATOR | treatment_candidate | 1.4 / 1.0 / 1.4 |
| GRIN3A | Q8TCU5 | ANTAGONIST, NEGATIVE ALLOSTERIC MODULATOR | treatment_candidate | 0.2 / 0.1 / 0.2 |
| GRIN3B | O60391 | ANTAGONIST, NEGATIVE ALLOSTERIC MODULATOR | treatment_candidate | 0.3 / 0.2 / 0.3 |
| GSK3A | P49840 | INHIBITOR | treatment_candidate | 39.5 / 34.9 / 43.2 |
| GSK3B | P49841 | INHIBITOR | treatment_candidate | 11.3 / 8.7 / 11.9 |
| HRH1 | P35367 | ANTAGONIST | treatment_candidate | 1.0 / 0.7 / 1.4 |
| HRH2 | P25021 | ANTAGONIST | treatment_candidate | 14.5 / 12.1 / 12.9 |
| HTR1A | P08908 | PARTIAL AGONIST | treatment_candidate, trigger_candidate | 0.2 / 0.0 / 0.1 |
| HTR1B | P28222 | AGONIST | treatment_candidate | 1.5 / 1.1 / 3.1 |
| HTR1D | P28221 | AGONIST | treatment_candidate | 4.9 / 3.6 / 8.9 |
| HTR2A | P28223 | ANTAGONIST | treatment_candidate, trigger_candidate | 1.2 / 0.3 / 1.6 |
| HTR2C | P28335 | ANTAGONIST | treatment_candidate, trigger_candidate | 13.8 / 6.4 / 31.8 |
| HTR3A | P46098 | ANTAGONIST | treatment_candidate, trigger_candidate | 2.4 / 0.9 / 1.2 |
| HTR4 | Q13639 | AGONIST | treatment_candidate, trigger_candidate | 0.8 / 0.3 / 1.2 |
| IL2RA | P01589 | AGONIST | treatment_candidate | 0.0 / 0.0 / 0.0 |
| IL2RB | P14784 | AGONIST | treatment_candidate | 0.2 / 0.2 / 0.1 |
| IL2RG | P31785 | AGONIST | treatment_candidate | 1.0 / 0.9 / 0.7 |
| IMPA1 | P29218 | INHIBITOR | treatment_candidate | 11.6 / 9.2 / 11.6 |
| KCNK10 | P57789 | OPENER | treatment_candidate | 1.4 / 2.2 / 1.0 |
| KCNK18 | Q7Z418 | OPENER | treatment_candidate | 0.2 / 0.0 / 0.2 |
| KCNK2 | O95069 | OPENER | treatment_candidate | 6.4 / 4.5 / 3.8 |
| KCNK3 | O14649 | OPENER | treatment_candidate | 2.0 / 1.1 / 2.9 |
| KCNK9 | Q9NPC2 | OPENER | treatment_candidate | 0.3 / 0.3 / 0.2 |
| MAOA | P21397 | INHIBITOR | treatment_candidate, trigger_candidate | 15.7 / 13.5 / 15.9 |
| MAOB | P27338 | INHIBITOR | treatment_candidate, trigger_candidate | 82.9 / 50.5 / 95.9 |
| NR3C1 | P04150 | AGONIST | treatment_candidate | 7.0 / 5.7 / 6.8 |
| OPRD1 | P41143 | PARTIAL AGONIST, ANTAGONIST | treatment_candidate, trigger_candidate | 1.2 / 1.3 / 1.1 |
| OPRK1 | P41145 | PARTIAL AGONIST, AGONIST, ANTAGONIST | treatment_candidate, trigger_candidate | 1.5 / 0.6 / 4.1 |
| OPRM1 | P35372 | AGONIST, ANTAGONIST | treatment_candidate, trigger_candidate | 0.0 / 0.0 / 0.1 |
| PGR | P06401 | AGONIST | treatment_candidate | 0.4 / 0.3 / 0.2 |
| PTGS1 | P23219 | INHIBITOR | treatment_candidate, trigger_candidate | 1.2 / 0.8 / 0.9 |
| PTGS2 | P35354 | INHIBITOR | treatment_candidate, trigger_candidate | 0.7 / 0.6 / 0.5 |
| SCN10A | Q9Y5Y9 | BLOCKER | treatment_candidate, trigger_candidate | 0.0 / 0.0 / 0.0 |
| SCN11A | Q9UI33 | BLOCKER | treatment_candidate, trigger_candidate | 0.4 / 0.3 / 0.5 |
| SCN1A | P35498 | BLOCKER | treatment_candidate, trigger_candidate | 4.8 / 3.6 / 4.6 |
| SCN2A | Q99250 | BLOCKER | treatment_candidate, trigger_candidate | 6.6 / 4.8 / 9.1 |
| SCN3A | Q9NY46 | BLOCKER | treatment_candidate, trigger_candidate | 5.1 / 3.4 / 8.5 |
| SCN4A | P35499 | BLOCKER | treatment_candidate, trigger_candidate | 0.2 / 0.2 / 0.1 |
| SCN5A | Q14524 | BLOCKER | treatment_candidate, trigger_candidate | 0.2 / 0.2 / 0.2 |
| SCN7A | Q01118 | BLOCKER | treatment_candidate, trigger_candidate | 0.5 / 0.3 / 0.5 |
| SCN8A | Q9UQD0 | BLOCKER | treatment_candidate, trigger_candidate | 5.3 / 4.2 / 6.6 |
| SCN9A | Q15858 | BLOCKER | treatment_candidate, trigger_candidate | 1.0 / 0.4 / 2.0 |
| SIGMAR1 | Q99720 | AGONIST | treatment_candidate | 23.9 / 20.0 / 26.6 |
| SLC18A2 | Q05940 | INHIBITOR | treatment_candidate, trigger_candidate | 0.0 / 0.0 / 0.0 |
| SLC6A2 | P23975 | INHIBITOR, RELEASING AGENT | treatment_candidate, trigger_candidate | 0.0 / 0.0 / 0.0 |
| SLC6A3 | Q01959 | INHIBITOR, RELEASING AGENT | treatment_candidate, trigger_candidate | 0.0 / 0.0 / 0.0 |
| SLC6A4 | P31645 | INHIBITOR | treatment_candidate, trigger_candidate | 0.1 / 0.1 / 0.1 |
| SV2A | Q7L0J3 | MODULATOR | treatment_candidate | 61.8 / 48.5 / 74.8 |
| TOP1 | P11387 | INHIBITOR | trigger_candidate | 21.7 / 16.4 / 21.5 |
| TRPV1 | Q8NER1 | OPENER | treatment_candidate | 5.9 / 4.7 / 5.2 |

## Tier 2 — one-step curated neighbours

Downstream of a Tier 1 protein by a directed, consensus, curated OmniPath edge. `route` shows how the row arrived: `omnipath_neighbor` alone, or also `preregistered_family` when it matches a family fixed before the run.

| target | UniProt | layer | route | upstream Tier 1 | GTEx c/p/n median TPM |
|---|---|---|---|---|---|
| ACLY | P53396 | unclassified_neighbour | omnipath_neighbor | GSK3B | 22.2 / 21.1 / 19.0 |
| ACO1 | P21399 | iron_axis | preregistered_family |  | 8.5 / 7.0 / 10.6 |
| ADCY1 | Q08828 | transducer | preregistered_family |  | 9.0 / 7.9 / 5.4 |
| ADCY10 | Q96PN6 | transducer | preregistered_family |  | 0.1 / 0.1 / 0.2 |
| ADCY2 | Q08462 | transducer | preregistered_family |  | 20.4 / 15.6 / 16.5 |
| ADCY3 | O60266 | transducer | preregistered_family |  | 16.1 / 11.1 / 16.3 |
| ADCY4 | Q8NFM4 | transducer | preregistered_family |  | 3.0 / 3.1 / 2.5 |
| ADCY5 | O95622 | transducer | preregistered_family |  | 66.1 / 54.6 / 73.2 |
| ADCY6 | O43306 | transducer | preregistered_family |  | 7.2 / 6.0 / 6.3 |
| ADCY7 | P51828 | transducer | preregistered_family |  | 0.8 / 0.5 / 0.6 |
| ADCY8 | P40145 | transducer | preregistered_family |  | 3.9 / 2.3 / 3.5 |
| ADCY9 | O60503 | transducer | preregistered_family |  | 7.2 / 5.2 / 7.2 |
| AHR | P35869 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.9 / 1.7 / 2.0 |
| AKAP11 | Q9UKA4 | unclassified_neighbour | omnipath_neighbor | GSK3B | 20.7 / 15.7 / 29.2 |
| ANAPC1 | Q9H1A4 | unclassified_neighbour | omnipath_neighbor | GSK3A | 2.3 / 1.9 / 2.3 |
| ANKRD28 | O15084 | unclassified_neighbour | omnipath_neighbor | GSK3A | 10.3 / 8.5 / 10.1 |
| APBB1 | O00213 | unclassified_neighbour | omnipath_neighbor | GSK3B | 70.3 / 66.0 / 82.7 |
| APC | P25054 | unclassified_neighbour | omnipath_neighbor | GSK3B | 17.5 / 12.7 / 17.9 |
| APC2 | O95996 | unclassified_neighbour | omnipath_neighbor | GSK3B | 30.6 / 25.2 / 26.8 |
| AR | P10275 | unclassified_neighbour | omnipath_neighbor | NR3C1, GSK3B | 0.5 / 0.5 / 0.5 |
| ARC | Q7LC44 | plasticity | preregistered_family |  | 6.5 / 7.9 / 6.3 |
| AREL1 | O15033 | unclassified_neighbour | omnipath_neighbor | GSK3B | 9.0 / 7.4 / 9.3 |
| ARHGAP31 | Q2M1Z3 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 4.4 / 3.7 / 4.5 |
| ATP2A2 | P16615 | unclassified_neighbour | omnipath_neighbor | GSK3B | 74.1 / 57.3 / 66.8 |
| ATXN3 | P54252 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.4 / 1.1 / 1.5 |
| AXIN1 | O15169 | unclassified_neighbour | omnipath_neighbor | GSK3B | 11.3 / 10.8 / 11.3 |
| BAX | Q07812 | unclassified_neighbour | omnipath_neighbor | GSK3B | 14.5 / 13.7 / 15.6 |
| BCL2 | P10415 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.2 / 3.2 / 4.5 |
| BCL2L12 | Q9HB09 | unclassified_neighbour | omnipath_neighbor | GSK3B | 2.0 / 1.9 / 1.8 |
| BCL3 | P20749 | unclassified_neighbour | omnipath_neighbor | GSK3A | 2.9 / 2.4 / 2.5 |
| BDNF | P23560 | plasticity | preregistered_family |  | 0.1 / 0.0 / 0.1 |
| BICD1 | Q96G01 | unclassified_neighbour | omnipath_neighbor | GSK3B | 2.3 / 1.7 / 2.2 |
| BLM | P54132 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.1 / 1.2 / 1.2 |
| BLOC1S1_BLOC1S2_BLOC1S3_BLOC1S4_BLOC1S5_BLOC1S6_DTNBP1_SNAPIN | COMPLEX:O95295_P78537_Q6QNY0_Q6QNY1_Q8TDH9_Q96EV8_Q9NUP1_Q9UL45 | unclassified_neighbour | omnipath_neighbor | SLC18A2 | – / – / – |
| BMAL1 | O00327 | unclassified_neighbour | omnipath_neighbor | GSK3B | – / – / – |
| BORA | Q6PGQ7 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.9 / 0.7 / 0.9 |
| CALCR | P30988 | unclassified_neighbour | omnipath_neighbor | CALCA, CALCB | 0.0 / 0.0 / 0.3 |
| CALCRL | Q16602 | unclassified_neighbour | omnipath_neighbor | CALCA, CALCB | 2.0 / 1.7 / 1.8 |
| CAMK2A | Q9UQM7 | plasticity | preregistered_family |  | 107.2 / 85.5 / 176.9 |
| CAMK2B | Q13554 | plasticity | preregistered_family |  | 91.0 / 76.0 / 93.9 |
| CAMK2D | Q13557 | plasticity | preregistered_family |  | 6.5 / 5.7 / 8.5 |
| CAMK2G | Q13555 | plasticity | preregistered_family |  | 24.5 / 22.2 / 27.9 |
| CAMKK2 | Q96RR4 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 45.4 / 34.1 / 32.4 |
| CAP1 | Q01518 | unclassified_neighbour | omnipath_neighbor | GSK3B | 77.0 / 62.6 / 65.1 |
| CAV1 | Q03135 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 6.4 / 6.8 / 4.8 |
| CCND1 | P24385 | unclassified_neighbour | omnipath_neighbor | GSK3B | 10.4 / 9.7 / 9.5 |
| CCND1_CDK4 | COMPLEX:P11802_P24385 | unclassified_neighbour | omnipath_neighbor | GSK3B | – / – / – |
| CCND2 | P30279 | unclassified_neighbour | omnipath_neighbor | GSK3B | 14.8 / 9.2 / 14.1 |
| CCND3 | P30281 | unclassified_neighbour | omnipath_neighbor | GSK3B | 19.4 / 19.0 / 23.1 |
| CCNE1 | P24864 | unclassified_neighbour | omnipath_neighbor | GSK3B | 2.9 / 2.4 / 3.0 |
| CD274 | Q9NZQ7 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A, SIGMAR1 | 0.9 / 0.7 / 1.1 |
| CDC25A | P30304 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.6 / 0.4 / 0.5 |
| CDH1 | P12830 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.1 / 1.1 / 0.6 |
| CDK1 | P06493 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.3 / 0.3 / 0.3 |
| CDKN1A | P38936 | unclassified_neighbour | omnipath_neighbor | GSK3B | 13.0 / 9.1 / 13.1 |
| CDKN1B | P46527 | unclassified_neighbour | omnipath_neighbor | GSK3B | 44.9 / 40.1 / 40.7 |
| CEBPA | P49715 | unclassified_neighbour | omnipath_neighbor | GSK3B | 6.5 / 4.6 / 6.1 |
| CEBPB | P17676 | unclassified_neighbour | omnipath_neighbor | GSK3B, NR3C1 | 22.1 / 18.7 / 18.2 |
| CEBPD | P49716 | unclassified_neighbour | omnipath_neighbor | GSK3B | 20.4 / 16.4 / 17.6 |
| CHRM5 | P08912 | receptor | preregistered_family |  | 0.2 / 0.1 / 0.3 |
| CHRNA1 | P02708 | receptor | preregistered_family |  | 0.1 / 0.1 / 0.1 |
| CHRNA10 | Q9GZZ6 | receptor | preregistered_family |  | 0.8 / 0.7 / 0.8 |
| CHRNA2 | Q15822 | receptor | preregistered_family |  | 0.1 / 0.1 / 0.0 |
| CHRNA3 | P32297 | receptor | preregistered_family |  | 1.3 / 0.7 / 0.8 |
| CHRNA5 | P30532 | receptor | preregistered_family |  | 0.2 / 0.2 / 0.2 |
| CHRNA6 | Q15825 | receptor | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| CHRNA7 | P36544 | receptor | preregistered_family |  | 0.1 / 0.1 / 0.1 |
| CHRNA9 | Q9UGM1 | receptor | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| CHRNB1 | P11230 | receptor | preregistered_family |  | 6.9 / 6.3 / 6.7 |
| CHRNB3 | Q05901 | receptor | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| CHRNB4 | P30926 | receptor | preregistered_family |  | 0.1 / 0.1 / 0.1 |
| CIITA | P33076 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.7 / 0.4 / 0.6 |
| CLASP2 | O75122 | unclassified_neighbour | omnipath_neighbor | GSK3B | 29.9 / 25.1 / 28.5 |
| CLOCK | O15516 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.0 / 3.2 / 4.0 |
| CREB1 | P16220 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 4.2 / 3.5 / 4.3 |
| CREB3L3 | Q68CJ9 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.2 / 0.1 / 0.1 |
| CRH | P06850 | receptor | preregistered_family |  | 2.5 / 1.5 / 2.6 |
| CRHR1 | P34998 | receptor | preregistered_family |  | 2.0 / 1.6 / 2.1 |
| CRMP1 | Q14194 | unclassified_neighbour | omnipath_neighbor | GSK3B | 29.3 / 23.1 / 39.7 |
| CTNNB1 | P35222 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 48.0 / 40.0 / 50.8 |
| CTNND2 | Q9UQB3 | unclassified_neighbour | omnipath_neighbor | GSK3B | 69.9 / 65.3 / 60.7 |
| CTPS1 | P17812 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.2 / 3.4 / 6.0 |
| CTTN | Q14247 | unclassified_neighbour | omnipath_neighbor | GSK3B | 56.2 / 51.5 / 57.9 |
| CYC1 | P08574 | unclassified_neighbour | omnipath_neighbor | GSK3B | 107.0 / 95.5 / 112.7 |
| CYCS | P99999 | unclassified_neighbour | omnipath_neighbor | GSK3B | 49.3 / 38.7 / 48.8 |
| DBH | P09172 | enzyme | preregistered_family |  | 0.3 / 0.2 / 0.3 |
| DCX | O43602 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.9 / 1.3 / 2.0 |
| DDIT4 | Q9NX09 | unclassified_neighbour | omnipath_neighbor | GSK3B | 42.5 / 36.0 / 36.8 |
| DEK | P35659 | unclassified_neighbour | omnipath_neighbor | GSK3B | 14.8 / 12.1 / 12.9 |
| DLG3 | Q92796 | unclassified_neighbour | omnipath_neighbor | GRIN2A | 10.9 / 7.9 / 16.6 |
| DLG4 | P78352 | plasticity | preregistered_family |  | 134.1 / 101.2 / 178.6 |
| DNM1L | O00429 | unclassified_neighbour | omnipath_neighbor | GSK3B | 33.4 / 26.2 / 38.1 |
| DPYSL2 | Q16555 | unclassified_neighbour | omnipath_neighbor | GSK3B | 105.4 / 102.0 / 96.3 |
| DPYSL3 | Q14195 | unclassified_neighbour | omnipath_neighbor | GSK3B | 48.5 / 33.8 / 48.5 |
| DPYSL5 | Q9BPU6 | unclassified_neighbour | omnipath_neighbor | GSK3B | 41.7 / 35.9 / 54.8 |
| DROSHA | Q9NRR4 | unclassified_neighbour | omnipath_neighbor | GSK3B | 12.6 / 9.5 / 13.7 |
| DUSP1 | P28562 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 69.9 / 61.5 / 52.0 |
| DZIP1 | Q86YF9 | unclassified_neighbour | omnipath_neighbor | GSK3B | 14.1 / 9.2 / 20.9 |
| EEF1A2 | Q05639 | unclassified_neighbour | omnipath_neighbor | CHRM4 | 260.9 / 198.9 / 293.6 |
| EIF2B1 | Q14232 | unclassified_neighbour | omnipath_neighbor | GSK3B | 20.6 / 17.5 / 21.0 |
| EIF2B2 | P49770 | unclassified_neighbour | omnipath_neighbor | GSK3B | 9.4 / 8.0 / 8.9 |
| EIF2B3 | Q9NR50 | unclassified_neighbour | omnipath_neighbor | GSK3B | 7.9 / 6.6 / 8.8 |
| EIF2B4 | Q9UI10 | unclassified_neighbour | omnipath_neighbor | GSK3B | 19.6 / 17.2 / 19.6 |
| EIF2B5 | Q13144 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 18.6 / 15.9 / 19.8 |
| EIF4EBP1 | Q13541 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.2 / 4.0 / 4.6 |
| ERG | P11308 | unclassified_neighbour | omnipath_neighbor | GSK3B | 2.1 / 2.1 / 1.4 |
| ESR1 | P03372 | unclassified_neighbour | omnipath_neighbor | PGR, GSK3B | 0.1 / 0.1 / 0.2 |
| ETS1 | P14921 | unclassified_neighbour | omnipath_neighbor | GSK3B | 5.1 / 4.9 / 3.4 |
| EZH2 | Q15910 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.8 / 0.7 / 0.8 |
| FAAP20 | Q6NZ36 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.4 / 4.2 / 4.8 |
| FBXL21P | Q9UKT6 | unclassified_neighbour | omnipath_neighbor | GSK3B | – / – / – |
| FBXO4 | Q9UKT5 | unclassified_neighbour | omnipath_neighbor | GSK3B | 2.5 / 2.2 / 2.9 |
| FCAR | P24071 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 0.1 / 0.1 / 0.1 |
| FGF14 | Q92915 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.6 / 3.3 / 5.5 |
| FOSL1 | P15407 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.5 / 0.4 / 0.5 |
| FOXM1 | Q08050 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.8 / 0.6 / 0.8 |
| FOXO1 | Q12778 | unclassified_neighbour | omnipath_neighbor | PGR | 9.9 / 7.5 / 12.2 |
| FOXP3 | Q9BZS1 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.6 / 0.5 / 0.6 |
| FTH1 | P02794 | iron_axis | preregistered_family |  | 737.9 / 691.4 / 833.9 |
| FTL | P02792 | iron_axis | preregistered_family |  | 2881.0 / 2732.6 / 2923.5 |
| GABRR1 | P24046 | receptor | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| GABRR2 | P28476 | receptor | preregistered_family |  | 0.1 / 0.1 / 0.1 |
| GABRR3 | A8MPY1 | receptor | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| GATA6 | Q92908 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 0.0 / 0.0 / 0.0 |
| GCM1 | Q9NP62 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.0 / 0.0 / 0.0 |
| GFI1 | Q99684 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.1 / 0.1 / 0.1 |
| GLI1 | P08151 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.3 / 0.1 / 1.3 |
| GLI2 | P10070 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.1 / 0.6 / 1.3 |
| GLI3 | P10071 | unclassified_neighbour | omnipath_neighbor | GSK3B | 3.6 / 3.0 / 2.4 |
| GLIS2 | Q9BZE0 | unclassified_neighbour | omnipath_neighbor | GSK3B | 6.8 / 5.6 / 6.2 |
| GNA11 | P29992 | unclassified_neighbour | omnipath_neighbor | ADRA1A, ADRA1B, CHRM1 | 27.2 / 25.6 / 32.1 |
| GNA12 | Q03113 | unclassified_neighbour | omnipath_neighbor | ADRA2B, CNR1, HTR2C | 34.4 / 30.2 / 40.2 |
| GNA13 | Q14344 | unclassified_neighbour | omnipath_neighbor | ADRA1A, CNR1 | 14.6 / 11.2 / 11.5 |
| GNA14 | O95837 | unclassified_neighbour | omnipath_neighbor | ADRA1B, ADORA2A, ADRA1A, ADRB1 +17 | 5.2 / 4.1 / 4.6 |
| GNA15 | P30679 | unclassified_neighbour | omnipath_neighbor | CHRM3, HTR2C | 1.1 / 0.9 / 1.0 |
| GNAI1 | P63096 | transducer | omnipath_neighbor+preregistered_family | ADORA2B, ADRA2A, ADRA2C, ADORA2A +24 | 12.9 / 14.0 / 16.9 |
| GNAI2 | P04899 | transducer | preregistered_family |  | 52.1 / 47.5 / 59.1 |
| GNAI3 | P08754 | transducer | omnipath_neighbor+preregistered_family | ADORA1, ADRA2A, ADRA2C, ADRA2B +24 | 2.3 / 1.9 / 2.3 |
| GNAL | P38405 | transducer | omnipath_neighbor+preregistered_family | ADRA1A, ADRA1D, ADORA2A, ADRA1B +9 | 28.9 / 21.7 / 45.6 |
| GNAO1 | P09471 | unclassified_neighbour | omnipath_neighbor | ADRA2A, ADORA2B, ADRA2B, ADORA2A +20 | 74.3 / 65.0 / 65.8 |
| GNAQ | P50148 | unclassified_neighbour | omnipath_neighbor | ADRA1A, ADORA2A, ADORA2B, ADRB2 +12 | 34.9 / 30.0 / 36.5 |
| GNAS | O95467 | transducer | omnipath_neighbor+preregistered_family | ADRB2, ADORA2A, ADORA2B, ADRB1 +9 | 123.0 / 111.7 / 143.2 |
| GNAS | P63092 | transducer | omnipath_neighbor+preregistered_family | ADRB2, ADORA2A, ADORA2B, ADRB1 +9 | 123.0 / 111.7 / 143.2 |
| GNAS | P84996 | transducer | omnipath_neighbor+preregistered_family | ADRB2, ADORA2A, ADORA2B, ADRB1 +9 | 123.0 / 111.7 / 143.2 |
| GNAS | Q5JWF2 | transducer | omnipath_neighbor+preregistered_family | ADRB2, ADORA2A, ADORA2B, ADRB1 +9 | 123.0 / 111.7 / 143.2 |
| GNAZ | P19086 | unclassified_neighbour | omnipath_neighbor | ADRA2B, ADRA2C, ADRA2A, ADORA1 +18 | 21.1 / 20.0 / 24.9 |
| GNB2 | P62879 | unclassified_neighbour | omnipath_neighbor | ADRA1A, ADRA2A, ADORA1, ADRB2 +15 | 122.2 / 102.1 / 131.1 |
| GNB5 | O14775 | unclassified_neighbour | omnipath_neighbor | DRD3, DRD2, DRD4 | 12.1 / 9.8 / 11.9 |
| GPHN | Q9NQX3 | unclassified_neighbour | omnipath_neighbor | GSK3B | 11.8 / 9.4 / 13.6 |
| GPSM3 | Q9Y4H4 | unclassified_neighbour | omnipath_neighbor | GSK3A | 5.4 / 4.7 / 4.8 |
| GRB14 | Q14449 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 1.5 / 1.8 / 1.0 |
| GRB2 | P62993 | unclassified_neighbour | omnipath_neighbor | DRD3 | 49.1 / 38.2 / 61.2 |
| GRIA1 | P42261 | plasticity | preregistered_family |  | 22.7 / 14.9 / 31.6 |
| GRIA2 | P42262 | plasticity | preregistered_family |  | 31.4 / 22.3 / 49.7 |
| GRIA3 | P42263 | plasticity | preregistered_family |  | 22.1 / 19.5 / 28.3 |
| GRIA4 | P48058 | plasticity | preregistered_family |  | 4.2 / 3.1 / 5.3 |
| GRM1 | Q13255 | plasticity | preregistered_family |  | 2.0 / 1.4 / 1.9 |
| GRM2 | Q14416 | plasticity | preregistered_family |  | 0.8 / 0.6 / 1.0 |
| GRM3 | Q14832 | plasticity | preregistered_family |  | 43.0 / 42.1 / 33.6 |
| GRM4 | Q14833 | plasticity | preregistered_family |  | 7.3 / 4.7 / 10.1 |
| GRM5 | P41594 | plasticity | preregistered_family |  | 0.8 / 0.4 / 1.4 |
| GRM6 | O15303 | plasticity | preregistered_family |  | 0.2 / 0.1 / 0.2 |
| GRM7 | Q14831 | plasticity | preregistered_family |  | 1.5 / 1.0 / 2.7 |
| GRM8 | O00222 | plasticity | preregistered_family |  | 1.3 / 1.1 / 0.7 |
| GYS1 | P13807 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 12.3 / 11.0 / 13.0 |
| H1-5 | P16401 | unclassified_neighbour | omnipath_neighbor | GSK3B | – / – / – |
| HAMP | P81172 | iron_axis | preregistered_family |  | 3.1 / 2.0 / 2.3 |
| HCRTR1 | O43613 | unclassified_neighbour | omnipath_neighbor | CNR1 | 0.1 / 0.1 / 0.1 |
| HDAC1 | Q13547 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 19.0 / 16.6 / 18.1 |
| HDAC3 | O15379 | unclassified_neighbour | omnipath_neighbor | GSK3B | 22.0 / 18.9 / 27.6 |
| HDAC4 | P56524 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.2 / 3.5 / 4.7 |
| HDAC6 | Q9UBN7 | unclassified_neighbour | omnipath_neighbor | GSK3B | 20.1 / 17.7 / 19.1 |
| HFE | Q30201 | iron_axis | preregistered_family |  | 0.9 / 0.7 / 0.9 |
| HIF1A | Q16665 | unclassified_neighbour | omnipath_neighbor | GSK3B | 26.5 / 20.0 / 22.3 |
| HNRNPD | Q14103 | unclassified_neighbour | omnipath_neighbor | GSK3B | 41.4 / 34.6 / 44.9 |
| HOMER1 | Q86YM7 | plasticity | preregistered_family |  | 6.2 / 5.0 / 9.0 |
| HSF1 | Q00613 | unclassified_neighbour | omnipath_neighbor | GSK3B | 32.4 / 27.8 / 38.2 |
| HTR1E | P28566 | receptor | preregistered_family |  | 2.1 / 1.5 / 2.7 |
| HTR1F | P30939 | receptor | preregistered_family |  | 0.1 / 0.1 / 0.1 |
| HTR2B | P41595 | receptor | preregistered_family |  | 0.1 / 0.1 / 0.1 |
| HTR3B | O95264 | receptor | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| HTR3C | Q8WXA8 | receptor | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| HTR3D | Q70Z44 | receptor | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| HTR3E | A5X5Y0 | receptor | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| HTR5A | P47898 | receptor | preregistered_family |  | 4.1 / 2.9 / 4.9 |
| HTR6 | P50406 | receptor | preregistered_family |  | 3.1 / 2.1 / 4.4 |
| HTR7 | P34969 | receptor | preregistered_family |  | 0.3 / 0.3 / 0.2 |
| IFNGR1 | P15260 | unclassified_neighbour | omnipath_neighbor | GSK3B | 28.7 / 25.4 / 25.1 |
| IKBKG | Q9Y6K9 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.6 / 1.4 / 1.7 |
| IL17RA | Q96F46 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 9.6 / 8.9 / 7.6 |
| IL4 | P05112 | unclassified_neighbour | omnipath_neighbor | PTGS2 | 0.0 / 0.0 / 0.0 |
| IREB2 | P48200 | iron_axis | preregistered_family |  | 4.4 / 3.3 / 4.8 |
| IRF3 | Q14653 | unclassified_neighbour | omnipath_neighbor | GSK3B | 17.9 / 16.1 / 18.3 |
| IRS1 | P35568 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.2 / 0.8 / 1.5 |
| JAK1 | P23458 | unclassified_neighbour | omnipath_neighbor | IL2RG | 23.3 / 18.9 / 21.2 |
| JAK3 | P52333 | unclassified_neighbour | omnipath_neighbor | IL2RG | 2.1 / 1.6 / 2.3 |
| JUN | P05412 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 39.5 / 33.5 / 33.2 |
| JUNB | P17275 | unclassified_neighbour | omnipath_neighbor | GSK3B | 55.5 / 47.5 / 57.8 |
| KAT2B | Q92831 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 29.3 / 27.0 / 30.1 |
| KAT5 | Q92993 | unclassified_neighbour | omnipath_neighbor | GSK3B | 17.2 / 14.1 / 18.3 |
| KCNJ1 | P48048 | effector_channel | preregistered_family |  | 0.8 / 1.5 / 2.6 |
| KCNJ10 | P78508 | effector_channel | preregistered_family |  | 61.6 / 56.0 / 49.1 |
| KCNJ11 | Q14654 | effector_channel | preregistered_family |  | 7.6 / 5.6 / 6.0 |
| KCNJ12 | Q14500 | effector_channel | preregistered_family |  | 2.1 / 1.9 / 1.9 |
| KCNJ13 | O60928 | effector_channel | preregistered_family |  | 0.1 / 0.0 / 0.1 |
| KCNJ14 | Q9UNX9 | effector_channel | preregistered_family |  | 2.2 / 2.9 / 1.1 |
| KCNJ15 | Q99712 | effector_channel | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| KCNJ16 | Q9NPI9 | effector_channel | preregistered_family |  | 1.7 / 1.4 / 2.3 |
| KCNJ18 | B7U540 | effector_channel | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| KCNJ2 | P63252 | effector_channel | preregistered_family |  | 4.4 / 4.2 / 4.1 |
| KCNJ3 | P48549 | effector_channel | preregistered_family |  | 1.4 / 0.7 / 0.9 |
| KCNJ4 | P48050 | effector_channel | preregistered_family |  | 43.8 / 32.5 / 61.2 |
| KCNJ5 | P48544 | effector_channel | preregistered_family |  | 0.3 / 0.3 / 0.4 |
| KCNJ6 | P48051 | effector_channel | preregistered_family |  | 0.1 / 0.1 / 0.3 |
| KCNJ8 | Q15842 | effector_channel | preregistered_family |  | 4.4 / 4.4 / 3.7 |
| KCNJ9 | Q92806 | effector_channel | preregistered_family |  | 28.5 / 32.8 / 38.1 |
| KDM1A | O60341 | unclassified_neighbour | omnipath_neighbor | GSK3B | 22.0 / 18.0 / 25.4 |
| KEAP1 | Q14145 | unclassified_neighbour | omnipath_neighbor | PTGS2 | 22.9 / 21.4 / 23.7 |
| KLC2 | Q9H0B6 | unclassified_neighbour | omnipath_neighbor | GSK3B | 30.1 / 24.3 / 34.4 |
| KLF5 | Q13887 | unclassified_neighbour | omnipath_neighbor | GSK3B | 5.8 / 3.5 / 11.5 |
| KLF6 | Q99612 | unclassified_neighbour | omnipath_neighbor | GSK3B | 7.3 / 6.2 / 5.4 |
| LCK | P06239 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 0.1 / 0.2 / 0.1 |
| LIG1 | P18858 | unclassified_neighbour | omnipath_neighbor | TOP1 | 5.0 / 3.8 / 5.3 |
| LIG3 | P49916 | unclassified_neighbour | omnipath_neighbor | TOP1 | 4.1 / 3.3 / 4.7 |
| LRP6 | O75581 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 5.7 / 5.1 / 4.9 |
| LTC4S | Q16873 | unclassified_neighbour | omnipath_neighbor | GSK3A | – / – / – |
| MACF1 | O94854 | unclassified_neighbour | omnipath_neighbor | GSK3B | 19.0 / 14.4 / 17.7 |
| MACF1 | Q9UPN3 | unclassified_neighbour | omnipath_neighbor | GSK3B | 19.0 / 14.4 / 17.7 |
| MAF | O75444 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 6.7 / 4.6 / 5.2 |
| MAFA | Q8NHW3 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 0.1 / 0.1 / 0.1 |
| MAFB | Q9Y5Q3 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 3.4 / 2.5 / 2.3 |
| MAML1 | Q92585 | unclassified_neighbour | omnipath_neighbor | GSK3B | 5.0 / 4.4 / 5.1 |
| MAP1B | P46821 | unclassified_neighbour | omnipath_neighbor | GSK3B | 50.4 / 41.3 / 52.3 |
| MAP3K1 | Q13233 | unclassified_neighbour | omnipath_neighbor | GSK3B | 2.4 / 2.0 / 2.5 |
| MAP3K11 | Q16584 | unclassified_neighbour | omnipath_neighbor | GSK3B | 18.1 / 19.5 / 15.0 |
| MAP3K4 | Q9Y6R4 | unclassified_neighbour | omnipath_neighbor | GSK3B | 6.8 / 5.7 / 7.3 |
| MAPT | P10636 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 69.2 / 60.0 / 73.9 |
| MARK2 | Q7KZI7 | unclassified_neighbour | omnipath_neighbor | GSK3B | 13.5 / 11.0 / 15.7 |
| MCL1 | Q07820 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 46.4 / 38.7 / 41.2 |
| MDM2 | Q00987 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.9 / 4.2 / 4.7 |
| MITF | O75030 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 1.8 / 1.9 / 1.6 |
| MNX1 | P50219 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.0 / 0.0 / 0.0 |
| MUC1 | P15941 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.4 / 1.0 / 1.5 |
| MYC | P01106 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 1.0 / 0.9 / 1.2 |
| MYCN | P04198 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.6 / 1.4 / 2.3 |
| MYO1C | O00159 | unclassified_neighbour | omnipath_neighbor | GSK3B | 5.4 / 5.2 / 4.1 |
| MYOCD | Q8IZQ8 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.2 / 0.2 / 0.1 |
| MYOD1 | P15172 | unclassified_neighbour | omnipath_neighbor | PTGS2 | 0.0 / 0.0 / 0.0 |
| NACA | Q13765 | unclassified_neighbour | omnipath_neighbor | GSK3B | 54.6 / 49.1 / 66.9 |
| NACA | E9PAV3 | unclassified_neighbour | omnipath_neighbor | GSK3B | 54.6 / 49.1 / 66.9 |
| NBR1 | Q14596 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 41.0 / 35.9 / 42.2 |
| NCOA3 | Q9Y6Q9 | unclassified_neighbour | omnipath_neighbor | GSK3A | 2.8 / 2.3 / 2.6 |
| NEB | P20929 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.6 / 0.5 / 0.4 |
| NEFH | P12036 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 15.2 / 16.5 / 16.6 |
| NEUROD1 | Q13562 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.0 / 0.0 / 0.0 |
| NFATC1 | O95644 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 1.5 / 1.2 / 1.5 |
| NFATC2 | Q13469 | unclassified_neighbour | omnipath_neighbor | GSK3B | 2.2 / 1.7 / 1.3 |
| NFATC3 | Q12968 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.8 / 1.5 / 1.5 |
| NFE2L1 | Q14494 | unclassified_neighbour | omnipath_neighbor | GSK3B | 52.1 / 46.7 / 55.7 |
| NFKB1 | P19838 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.1 / 3.6 / 4.0 |
| NFKB1_RELA | COMPLEX:P19838_Q04206 | unclassified_neighbour | omnipath_neighbor | GSK3B | – / – / – |
| NFKB2 | Q00653 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.0 / 3.3 / 3.4 |
| NIFK | Q9BYG3 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 15.4 / 12.8 / 16.9 |
| NOL3 | O60936 | unclassified_neighbour | omnipath_neighbor | GSK3A | 13.6 / 16.8 / 12.9 |
| NOTCH1 | P46531 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 10.0 / 9.1 / 8.4 |
| NOTCH2 | Q04721 | unclassified_neighbour | omnipath_neighbor | GSK3B | 8.5 / 5.9 / 6.1 |
| NR1D1 | P20393 | unclassified_neighbour | omnipath_neighbor | GSK3B | 29.8 / 25.9 / 32.6 |
| NR2F2 | P24468 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 5.0 / 3.4 / 2.6 |
| NR3C2 | P08235 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 5.3 / 4.2 / 5.4 |
| NR4A1 | P22736 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 12.9 / 10.0 / 10.7 |
| NR4A2 | P43354 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 2.7 / 2.0 / 1.6 |
| NR4A3 | Q92570 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 1.4 / 0.7 / 1.4 |
| NTRK2 | Q16620 | plasticity | preregistered_family |  | 73.0 / 58.1 / 66.6 |
| OGT | O15294 | unclassified_neighbour | omnipath_neighbor | GSK3B | 45.6 / 32.6 / 46.1 |
| OSBP2 | Q969R2 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 8.5 / 7.1 / 8.5 |
| OTUD7B | Q6GQQ9 | unclassified_neighbour | omnipath_neighbor | GSK3B | 7.6 / 7.9 / 5.4 |
| PAX3 | P23760 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.0 / 0.0 / 0.0 |
| PDE10A | Q9Y233 | transducer | preregistered_family |  | 11.8 / 11.0 / 7.5 |
| PDE1B | Q01064 | transducer | preregistered_family |  | 202.6 / 166.6 / 155.3 |
| PDE2A | O00408 | transducer | preregistered_family |  | 45.2 / 36.3 / 50.6 |
| PDE4A | P27815 | transducer | preregistered_family |  | 10.0 / 8.3 / 15.8 |
| PDE4B | Q07343 | transducer | preregistered_family |  | 14.8 / 13.5 / 16.4 |
| PDE4C | Q08493 | transducer | preregistered_family |  | 1.1 / 1.1 / 1.0 |
| PDE4D | Q08499 | transducer | preregistered_family |  | 1.4 / 1.0 / 2.0 |
| PDX1 | P52945 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.0 / 0.0 / 0.0 |
| PHLPP1 | O60346 | unclassified_neighbour | omnipath_neighbor | GSK3B | 21.2 / 20.4 / 18.8 |
| PIAS1 | O75925 | unclassified_neighbour | omnipath_neighbor | GSK3B | 5.3 / 3.8 / 5.7 |
| PIK3R1 | P27986 | unclassified_neighbour | omnipath_neighbor | IL2RG | 20.9 / 19.2 / 17.1 |
| PIK3R2 | O00459 | unclassified_neighbour | omnipath_neighbor | IL2RG | 36.5 / 28.1 / 46.5 |
| PLCG1 | P19174 | unclassified_neighbour | omnipath_neighbor | GRIN2A | 21.0 / 18.3 / 21.9 |
| PPARA | Q07869 | unclassified_neighbour | omnipath_neighbor | GSK3A | 4.8 / 3.8 / 4.4 |
| PPARG | P37231 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 1.0 / 0.7 / 1.5 |
| PPARGC1A | Q9UBK2 | unclassified_neighbour | omnipath_neighbor | GSK3B | 3.2 / 2.5 / 2.7 |
| PPIF | P30405 | unclassified_neighbour | omnipath_neighbor | GSK3B | 28.4 / 24.9 / 23.7 |
| PPP1R1B | Q9UD71 | transducer | preregistered_family |  | 1254.7 / 1054.6 / 903.7 |
| PPP1R2 | P41236 | unclassified_neighbour | omnipath_neighbor | GSK3B | 19.5 / 15.1 / 24.6 |
| PRKACA | P17612 | transducer | preregistered_family |  | 35.0 / 29.9 / 38.4 |
| PRKACB | P22694 | transducer | preregistered_family |  | 47.9 / 36.9 / 73.6 |
| PRKCE | Q02156 | unclassified_neighbour | omnipath_neighbor | GSK3B | 5.3 / 3.6 / 5.8 |
| PSEN1 | P49768 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 10.4 / 10.8 / 9.0 |
| PTEN | P60484 | unclassified_neighbour | omnipath_neighbor | GSK3B | 10.0 / 8.9 / 10.6 |
| PTGDR2 | Q9Y5Y4 | unclassified_neighbour | omnipath_neighbor | PTGS2 | 3.6 / 4.4 / 2.4 |
| PTPN1 | P18031 | unclassified_neighbour | omnipath_neighbor | GSK3B | 11.3 / 10.0 / 11.9 |
| PTTG1 | O95997 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.5 / 1.0 / 3.7 |
| RAMP1 | O60894 | unclassified_neighbour | omnipath_neighbor | CALCA, CALCB | 93.1 / 83.9 / 126.2 |
| RAMP2 | O60895 | unclassified_neighbour | omnipath_neighbor | CALCA, CALCB | 23.5 / 22.8 / 19.4 |
| RAMP3 | O60896 | unclassified_neighbour | omnipath_neighbor | CALCA, CALCB | 5.9 / 5.7 / 4.7 |
| RBM38 | Q9H0Z9 | unclassified_neighbour | omnipath_neighbor | GSK3B | 13.8 / 12.7 / 13.4 |
| RCAN1 | P53805 | unclassified_neighbour | omnipath_neighbor | GSK3B | 25.3 / 24.9 / 26.7 |
| RELA | Q04206 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 17.0 / 14.6 / 16.2 |
| RGS2 | P41220 | transducer | preregistered_family |  | 30.8 / 23.5 / 39.4 |
| RGS4 | P49798 | transducer | preregistered_family |  | 25.2 / 18.0 / 8.7 |
| RGS9 | O75916 | transducer | preregistered_family |  | 30.3 / 31.5 / 22.4 |
| RICTOR | Q6R327 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 4.5 / 3.8 / 4.4 |
| ROR2 | Q01974 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.2 / 0.1 / 0.2 |
| RXRA | P19793 | unclassified_neighbour | omnipath_neighbor | NR3C1, GSK3B | 12.5 / 10.1 / 12.0 |
| SERPINB2 | P05120 | unclassified_neighbour | omnipath_neighbor | GSK3A | 0.0 / 0.0 / 0.0 |
| SFPQ | P23246 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 44.5 / 36.3 / 49.6 |
| SHANK3 | Q9BYB0 | plasticity | preregistered_family |  | 38.7 / 31.6 / 46.5 |
| SHC1 | P29353 | unclassified_neighbour | omnipath_neighbor | IL2RB | 9.5 / 7.2 / 9.5 |
| SIGIRR | Q6IA17 | unclassified_neighbour | omnipath_neighbor | GSK3B | 13.4 / 13.6 / 13.5 |
| SIK1 | P57059 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.2 / 0.2 / 0.2 |
| SLC11A2 | P49281 | iron_axis | preregistered_family |  | 9.3 / 8.5 / 9.5 |
| SLC18A1 | P54219 | transporter | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| SLC18A3 | Q16572 | transporter | preregistered_family |  | 2.6 / 4.2 / 1.1 |
| SLC40A1 | Q9NP59 | iron_axis | preregistered_family |  | 7.7 / 5.6 / 8.0 |
| SLC6A1 | P30531 | transporter | preregistered_family |  | 105.3 / 86.1 / 90.0 |
| SLC6A11 | P48066 | transporter | preregistered_family |  | 6.2 / 3.4 / 16.1 |
| SLC6A12 | P48065 | transporter | preregistered_family |  | 17.4 / 19.7 / 9.4 |
| SLC6A13 | Q9NSD5 | transporter | preregistered_family |  | 5.4 / 6.0 / 3.4 |
| SLC6A14 | Q9UN76 | transporter | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| SLC6A15 | Q9H2J7 | transporter | preregistered_family |  | 3.8 / 3.5 / 3.8 |
| SLC6A16 | Q9GZN6 | transporter | preregistered_family |  | 0.9 / 0.5 / 0.7 |
| SLC6A17 | Q9H1V8 | transporter | preregistered_family |  | 16.5 / 11.6 / 22.4 |
| SLC6A18 | Q96N87 | transporter | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| SLC6A19 | Q695T7 | transporter | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| SLC6A20 | Q9NP91 | transporter | preregistered_family |  | 0.3 / 0.3 / 0.1 |
| SLC6A5 | Q9Y345 | transporter | preregistered_family |  | 0.0 / 0.0 / 0.0 |
| SLC6A6 | P31641 | transporter | preregistered_family |  | 8.1 / 8.1 / 6.3 |
| SLC6A7 | Q99884 | transporter | preregistered_family |  | 0.2 / 0.1 / 0.6 |
| SLC6A8 | P48029 | transporter | preregistered_family |  | 45.2 / 42.4 / 37.7 |
| SLC6A9 | P48067 | transporter | preregistered_family |  | 8.1 / 6.1 / 8.7 |
| SMAD1 | Q15797 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.4 / 3.0 / 5.4 |
| SMAD3 | P84022 | unclassified_neighbour | omnipath_neighbor | GSK3B, NR3C1 | 14.7 / 11.6 / 12.7 |
| SMAD4 | Q13485 | unclassified_neighbour | omnipath_neighbor | GSK3B | 7.4 / 5.9 / 8.1 |
| SMARCC2 | Q8TAQ2 | unclassified_neighbour | omnipath_neighbor | GSK3B | 44.3 / 35.4 / 46.7 |
| SMO | Q99835 | unclassified_neighbour | omnipath_neighbor | GSK3B | 6.2 / 4.7 / 6.3 |
| SNAI1 | O95863 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.9 / 1.7 / 2.0 |
| SNAI2 | O43623 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.7 / 0.6 / 0.7 |
| SNCAIP | Q9Y6H5 | unclassified_neighbour | omnipath_neighbor | GSK3B | 3.9 / 2.4 / 5.7 |
| SNRNP70 | P08621 | unclassified_neighbour | omnipath_neighbor | GSK3B | 136.0 / 125.2 / 145.1 |
| SOX10 | P56693 | unclassified_neighbour | omnipath_neighbor | GSK3B | – / – / – |
| SOX9 | P48436 | unclassified_neighbour | omnipath_neighbor | GSK3B | 47.5 / 35.9 / 42.4 |
| SPAG5 | Q96R06 | unclassified_neighbour | omnipath_neighbor | GSK3B | 5.9 / 4.1 / 7.1 |
| SPI1 | P17947 | unclassified_neighbour | omnipath_neighbor | GSK3B | 5.6 / 4.7 / 5.3 |
| SRC | P12931 | unclassified_neighbour | omnipath_neighbor | GSK3B | 8.8 / 6.8 / 11.6 |
| SREBF1 | P36956 | unclassified_neighbour | omnipath_neighbor | GSK3B | 35.4 / 29.0 / 35.4 |
| STAT2 | P52630 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 20.1 / 17.1 / 21.3 |
| STAT5A | P42229 | unclassified_neighbour | omnipath_neighbor | NR3C1 | 3.4 / 3.1 / 2.5 |
| STK38 | Q15208 | unclassified_neighbour | omnipath_neighbor | GSK3B | 10.1 / 9.1 / 9.1 |
| STMN3 | Q9NZ72 | unclassified_neighbour | omnipath_neighbor | GSK3B, GSK3A | 166.7 / 142.8 / 230.8 |
| SUFU | Q9UMX1 | unclassified_neighbour | omnipath_neighbor | GSK3B | 5.6 / 4.3 / 5.9 |
| SYT1 | P21579 | unclassified_neighbour | omnipath_neighbor | SV2A | 41.6 / 31.7 / 55.1 |
| TCAP | O15273 | unclassified_neighbour | omnipath_neighbor | GSK3B | 7.7 / 6.2 / 7.4 |
| TF | P02787 | iron_axis | preregistered_family |  | 118.0 / 157.6 / 76.5 |
| TFRC | P02786 | iron_axis | preregistered_family |  | 10.5 / 8.9 / 8.5 |
| TH | P07101 | enzyme | preregistered_family |  | 5.4 / 0.8 / 3.6 |
| TOP2A | P11388 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.1 / 0.0 / 0.1 |
| TP53 | P04637 | unclassified_neighbour | omnipath_neighbor | GSK3B | 4.0 / 3.3 / 3.4 |
| TP53BP1 | Q12888 | unclassified_neighbour | omnipath_neighbor | GSK3B | 10.1 / 7.4 / 13.0 |
| TRAF6 | Q9Y4K3 | unclassified_neighbour | omnipath_neighbor | GSK3B | 2.6 / 2.0 / 2.6 |
| TRPC1 | P48995 | unclassified_neighbour | omnipath_neighbor | DRD2 | 6.6 / 5.2 / 7.1 |
| TRPM8 | Q7Z2W7 | unclassified_neighbour | omnipath_neighbor | HTR1B, OPRM1 | 0.1 / 0.1 / 0.0 |
| TSC2 | P49815 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 20.2 / 16.2 / 21.1 |
| UBE2A | P49459 | unclassified_neighbour | omnipath_neighbor | GSK3B | 31.2 / 26.1 / 33.7 |
| UNG | P13051 | unclassified_neighbour | omnipath_neighbor | GSK3A, GSK3B | 19.3 / 13.8 / 20.1 |
| USF1 | P22415 | unclassified_neighbour | omnipath_neighbor | GSK3B | 35.8 / 30.5 / 40.2 |
| USF2 | Q15853 | unclassified_neighbour | omnipath_neighbor | GSK3B | 119.8 / 111.5 / 116.5 |
| VDAC1 | P21796 | unclassified_neighbour | omnipath_neighbor | GSK3B | 109.8 / 80.3 / 114.9 |
| WEE1 | P30291 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.8 / 0.6 / 0.6 |
| WT1 | P19544 | unclassified_neighbour | omnipath_neighbor | GSK3B | 0.7 / 0.4 / 0.6 |
| WWTR1 | Q9GZV5 | unclassified_neighbour | omnipath_neighbor | GSK3B | 7.6 / 6.1 / 6.4 |
| XIAP | P98170 | unclassified_neighbour | omnipath_neighbor | GSK3B | 8.7 / 7.0 / 9.7 |
| ZBTB16 | Q05516 | unclassified_neighbour | omnipath_neighbor | GSK3B | 3.6 / 2.8 / 2.7 |
| ZC3HAV1 | Q7Z2W4 | unclassified_neighbour | omnipath_neighbor | GSK3B | 3.7 / 2.8 / 3.3 |
| ZHX1 | Q9UKY1 | unclassified_neighbour | omnipath_neighbor | GSK3B | 12.5 / 9.2 / 11.8 |
| ZNF281 | Q9Y2X9 | unclassified_neighbour | omnipath_neighbor | GSK3B | 5.3 / 5.0 / 4.9 |
| ZNF322 | Q6U7Q0 | unclassified_neighbour | omnipath_neighbor | GSK3B | 1.4 / 1.2 / 1.3 |
| ZYX | Q15942 | unclassified_neighbour | omnipath_neighbor | GSK3B | 25.3 / 23.7 / 29.7 |

## Pre-registered family coverage

How many members of each pre-registered family the databases actually produced. A family with **0** members present is a gap: the census found none through either route, and Phase 4 must decide whether to add them by hand with database ids or leave the gap documented.

| family | layer | members present | symbols |
|---|---|---|---|
| `^ADCY[0-9]+$` | transducer | 10 | ADCY1, ADCY10, ADCY2, ADCY3, ADCY4, ADCY5, ADCY6, ADCY7, ADCY8, ADCY9 |
| `^PDE(10A|1B|4[A-D]|2A)$` | transducer | 7 | PDE10A, PDE1B, PDE2A, PDE4A, PDE4B, PDE4C, PDE4D |
| `^(RGS9|RGS4|RGS2)$` | transducer | 3 | RGS2, RGS4, RGS9 |
| `^(PPP1R1B|GNAL|GNAI[1-3]|GNAS|PRKACA|PRKACB)$` | transducer | 11 | GNAI1, GNAI2, GNAI3, GNAL, GNAS, GNAS, GNAS, GNAS, PPP1R1B, PRKACA, PRKACB |
| `^KCNJ[0-9]+$` | effector_channel | 16 | KCNJ1, KCNJ10, KCNJ11, KCNJ12, KCNJ13, KCNJ14, KCNJ15, KCNJ16, KCNJ18, KCNJ2, KCNJ3, KCNJ4, KCNJ5, KCNJ6, KCNJ8, KCNJ9 |
| `^CACNA1[A-Z]$` | effector_channel | 10 | CACNA1A, CACNA1B, CACNA1C, CACNA1D, CACNA1E, CACNA1F, CACNA1G, CACNA1H, CACNA1I, CACNA1S |
| `^CACN[AB][0-9].*$` | effector_channel | 8 | CACNA2D1, CACNA2D2, CACNA2D3, CACNA2D4, CACNB1, CACNB2, CACNB3, CACNB4 |
| `^GABR[A-Z][0-9]?$` | receptor | 19 | GABRA1, GABRA2, GABRA3, GABRA4, GABRA5, GABRA6, GABRB1, GABRB2, GABRB3, GABRD, GABRE, GABRG1, GABRG2, GABRG3, GABRP, GABRQ, GABRR1, GABRR2, GABRR3 |
| `^ADORA[0-9A-Z]+$` | receptor | 4 | ADORA1, ADORA2A, ADORA2B, ADORA3 |
| `^OPR[MDK]1$` | receptor | 3 | OPRD1, OPRK1, OPRM1 |
| `^HTR[0-9][A-Z]?$` | receptor | 17 | HTR1A, HTR1B, HTR1D, HTR1E, HTR1F, HTR2A, HTR2B, HTR2C, HTR3A, HTR3B, HTR3C, HTR3D, HTR3E, HTR4, HTR5A, HTR6, HTR7 |
| `^DRD[1-5]$` | receptor | 5 | DRD1, DRD2, DRD3, DRD4, DRD5 |
| `^CHRM[1-5]$` | receptor | 5 | CHRM1, CHRM2, CHRM3, CHRM4, CHRM5 |
| `^CHRN[AB][0-9]+$` | receptor | 13 | CHRNA1, CHRNA10, CHRNA2, CHRNA3, CHRNA4, CHRNA5, CHRNA6, CHRNA7, CHRNA9, CHRNB1, CHRNB2, CHRNB3, CHRNB4 |
| `^ADRB[1-3]$` | receptor | 3 | ADRB1, ADRB2, ADRB3 |
| `^ADRA[12][A-D]$` | receptor | 6 | ADRA1A, ADRA1B, ADRA1D, ADRA2A, ADRA2B, ADRA2C |
| `^SLC6A[0-9]+$` | transporter | 19 | SLC6A1, SLC6A11, SLC6A12, SLC6A13, SLC6A14, SLC6A15, SLC6A16, SLC6A17, SLC6A18, SLC6A19, SLC6A2, SLC6A20, SLC6A3, SLC6A4, SLC6A5, SLC6A6, SLC6A7, SLC6A8, SLC6A9 |
| `^SLC18A[0-9]$` | transporter | 3 | SLC18A1, SLC18A2, SLC18A3 |
| `^(TH|DDC|COMT|MAOA|MAOB|DBH)$` | enzyme | 6 | COMT, DBH, DDC, MAOA, MAOB, TH |
| `^(FTH1|FTL|TF|TFRC|SLC11A2|SLC40A1|ACO1|IREB2|HFE)$` | iron_axis | 9 | ACO1, FTH1, FTL, HFE, IREB2, SLC11A2, SLC40A1, TF, TFRC |
| `^GRIN[0-9][A-Z]?$` | plasticity | 7 | GRIN1, GRIN2A, GRIN2B, GRIN2C, GRIN2D, GRIN3A, GRIN3B |
| `^GRIA[1-4]$` | plasticity | 4 | GRIA1, GRIA2, GRIA3, GRIA4 |
| `^GRM[0-9]+$` | plasticity | 8 | GRM1, GRM2, GRM3, GRM4, GRM5, GRM6, GRM7, GRM8 |
| `^CAMK2[ABDG]$` | plasticity | 4 | CAMK2A, CAMK2B, CAMK2D, CAMK2G |
| `^(BDNF|NTRK2|ARC|HOMER1|DLG4|SHANK3)$` | plasticity | 6 | ARC, BDNF, DLG4, HOMER1, NTRK2, SHANK3 |
| `^HAMP$` | iron_axis | 1 | HAMP |
| `^CRH(R1)?$` | receptor | 2 | CRH, CRHR1 |

## What this file is not

- No phenotype ratings, no model-conditional effects, no persistence terms. Those are Phase 4 fields and no part of them is decided here.
- No evidence grading. Phase 3 produces the row list and its database provenance only.
- No treatment implication of any kind. A row in this file means a database links a molecule to a protein, nothing else.

*Research hypothesis-generation only. Nothing here is a reason to start, stop or change a medication.*
