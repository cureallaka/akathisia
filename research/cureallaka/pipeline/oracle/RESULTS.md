# Corpus oracle results

Every `corpus-result/v1` the oracle has produced, one row per query (contract: `SCHEMA.md`).
HYPOTHESIS LANE: counts from the Ox/GLM v0.6.0 working set, never evidence, never a graph edge,
never public, never a ranking, never an effect size. `UNDERPOWERED` rows carry no signal language.
The table is generated — do not edit it by hand. Regenerate after any batch run:
`py -B pipeline/oracle/render.py --write`; check with `py -B pipeline/oracle/render.py`.
Source of truth: `data/processed/oracle/results/` (gitignored); the same rows ship as
`exports/oracle-results.jsonl`.

<!-- BEGIN oracle results -->
| batch | query_id | verdict | power lane | cohort A | cohort B | units A | statistic | A | n A | B | n B | comparator | p |
|---|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 2026-09-25-akagen-sample | Q-cure-AG-08 | INSUFFICIENT | UNDERPOWERED | 190 |  | 42 | share_positive | 0.7917 | 24 |  |  | 0.5000 |  |
| 2026-09-25-persistent-gate | Q-cure-PG-00a | DESCRIPTIVE | POWERED_BOUNDED | 689 |  | 689 |  |  |  |  |  |  |  |
| 2026-09-25-persistent-gate | Q-cure-PG-00b | DESCRIPTIVE | POWERED_BOUNDED | 1,522 |  | 1,522 |  |  |  |  |  |  |  |
| 2026-09-25-persistent-gate | Q-cure-PG-00c | DESCRIPTIVE | UNDERPOWERED | 380 |  | 380 |  |  |  |  |  |  |  |
| 2026-09-25-persistent-gate | Q-cure-PG-00d | DESCRIPTIVE | UNDERPOWERED | 52 |  | 52 |  |  |  |  |  |  |  |
| 2026-09-25-persistent-gate | Q-cure-PG-00e | DESCRIPTIVE | POWERED_BOUNDED | 2,355 |  | 2,355 |  |  |  |  |  |  |  |
| 2026-09-25-persistent-gate | Q-cure-PG-B1 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 2,251 | share_worsened | 0.9004 | 1,335 |  |  |  |  |
| 2026-09-25-persistent-gate | Q-cure-PG-G1 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.1582 | 689 | 0.5921 | 380 |  | 7.63e-48 |
| 2026-09-25-persistent-gate | Q-cure-PG-G2 | CONSISTENT | UNDERPOWERED | 1,522 |  | 106 | share_positive | 0.6275 | 51 |  |  | 0.7844 | 0.997 |
| 2026-09-25-persistent-gate | Q-cure-PG-G2base | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 6,663 | share_positive | 0.7844 | 3,762 |  |  |  |  |
| 2026-09-25-persistent-gate | Q-cure-PG-G3 | DESCRIPTIVE | POWERED_BOUNDED | 1,902 |  | 1,902 |  |  |  |  |  |  |  |
| 2026-09-25-persistent-gate | Q-cure-PG-G4 | SUPPORTED | UNDERPOWERED | 689 |  | 963 | share_worsened | 0.6643 | 566 |  |  | 0.5000 | 2.13e-15 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-01 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.3062 | 689 | 0.2211 | 380 |  | 0.00334 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-01s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.3119 | 670 | 0.2351 | 353 |  | 0.0108 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-02 | CONTRADICTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.2540 | 689 | 0.1632 | 380 |  | 0.00069 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-02s | CONTRADICTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.2582 | 670 | 0.1728 | 353 |  | 0.00221 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-03 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.2496 | 689 | 0.0816 | 380 |  | 2.2e-12 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-03s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.2507 | 670 | 0.0850 | 353 |  | 2.64e-11 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-04 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.4253 | 689 | 0.2000 | 380 |  | 3.66e-14 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-04s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.4313 | 670 | 0.2153 | 353 |  | 3.06e-12 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-05 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.4020 | 689 | 0.7289 | 380 |  | 4.35e-25 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-05s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.4015 | 670 | 0.7422 | 353 |  | 7.31e-26 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-06 | INCONCLUSIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.1030 | 689 | 0.0868 | 380 |  | 0.451 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-06s | INCONCLUSIVE | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.1060 | 670 | 0.0935 | 353 |  | 0.587 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-07 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.3396 | 689 | 0.1868 | 380 |  | 9.64e-08 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-07s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.3493 | 670 | 0.2011 | 353 |  | 6.43e-07 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-08 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.4644 | 689 | 0.1974 | 380 |  | 1.07e-18 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-08s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.4776 | 670 | 0.2096 | 353 |  | 1.47e-17 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-09 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.2046 | 689 | 0.0605 | 380 |  | 4.58e-11 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-09s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.2104 | 670 | 0.0652 | 353 |  | 3.18e-10 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-10 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.1843 | 689 | 0.0711 | 380 |  | 1.63e-07 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-10s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.1881 | 670 | 0.0765 | 353 |  | 8.36e-07 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-11 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.2235 | 689 | 0.0789 | 380 |  | 4.05e-10 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-11s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.2299 | 670 | 0.0850 | 353 |  | 2.34e-09 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-12 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.1640 | 689 | 0.0316 | 380 |  | 3.53e-12 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-12s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.1687 | 670 | 0.0340 | 353 |  | 1.96e-11 |
| 2026-09-25-persistence-contrast | Q-cure-PVR-C1 | DESCRIPTIVE | POWERED_BOUNDED | 670 |  | 670 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-C2 | DESCRIPTIVE | UNDERPOWERED | 353 |  | 353 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T01 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 29 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T02 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 42 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T03 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 49 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T04 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 79 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T05 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 66 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T06 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 30 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T07 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 50 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T08 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 98 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T09 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 62 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T10 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 39 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T11 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 72 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T12 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 45 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T13 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 74 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T14 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 31 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T15 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 193 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T16 | INSUFFICIENT | UNDERPOWERED | 1,522 |  | 23 |  |  |  |  |  |  |  |
| 2026-09-25-persistence-contrast | Q-cure-PVR-T17 | DESCRIPTIVE | UNDERPOWERED | 1,522 |  | 31 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-all-both | DESCRIPTIVE | UNDERPOWERED | 166 |  | 166 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-all-disc | DESCRIPTIVE | POWERED_BOUNDED | 932 |  | 932 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-all-disconly | DESCRIPTIVE | POWERED_BOUNDED | 766 |  | 766 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-all-during | DESCRIPTIVE | POWERED_BOUNDED | 595 |  | 595 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-all-init | DESCRIPTIVE | POWERED_BOUNDED | 1,510 |  | 1,510 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-all-initonly | DESCRIPTIVE | POWERED_BOUNDED | 1,344 |  | 1,344 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-all-pattern | DESCRIPTIVE | POWERED_BOUNDED | 1,319 |  | 1,319 | prevalence | 0.5072 | 1,319 |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-all-share | CONTRADICTED | POWERED_BOUNDED | 2,668 |  | 2,668 | prevalence | 0.3493 | 2,668 |  |  | 0.5000 | 1 |
| 2026-10-16-side-fold | Q-cure-SF-A-all-stated | DESCRIPTIVE | POWERED_BOUNDED | 2,668 |  | 2,668 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-fb-both | DESCRIPTIVE | UNDERPOWERED | 98 |  | 98 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-fb-disc | DESCRIPTIVE | POWERED_BOUNDED | 519 |  | 519 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-fb-disconly | DESCRIPTIVE | UNDERPOWERED | 421 |  | 421 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-fb-during | DESCRIPTIVE | UNDERPOWERED | 234 |  | 234 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-fb-init | DESCRIPTIVE | POWERED_BOUNDED | 547 |  | 547 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-fb-initonly | DESCRIPTIVE | UNDERPOWERED | 449 |  | 449 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-fb-pattern | DESCRIPTIVE | POWERED_BOUNDED | 595 |  | 595 | prevalence | 0.6252 | 595 |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-fb-share | CONTRADICTED | POWERED_BOUNDED | 1,110 |  | 1,110 | prevalence | 0.4676 | 1,110 |  |  | 0.5000 | 0.986 |
| 2026-10-16-side-fold | Q-cure-SF-A-fb-stated | DESCRIPTIVE | POWERED_BOUNDED | 1,110 |  | 1,110 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-rd-both | DESCRIPTIVE | UNDERPOWERED | 68 |  | 68 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-rd-disc | DESCRIPTIVE | UNDERPOWERED | 413 |  | 413 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-rd-disconly | DESCRIPTIVE | UNDERPOWERED | 345 |  | 345 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-rd-during | DESCRIPTIVE | UNDERPOWERED | 361 |  | 361 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-rd-init | DESCRIPTIVE | POWERED_BOUNDED | 963 |  | 963 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-rd-initonly | DESCRIPTIVE | POWERED_BOUNDED | 895 |  | 895 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-rd-pattern | DESCRIPTIVE | POWERED_BOUNDED | 724 |  | 724 | prevalence | 0.4102 | 724 |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-A-rd-share | CONTRADICTED | POWERED_BOUNDED | 1,558 |  | 1,558 | prevalence | 0.2651 | 1,558 |  |  | 0.5000 | 1 |
| 2026-10-16-side-fold | Q-cure-SF-A-rd-stated | DESCRIPTIVE | POWERED_BOUNDED | 1,558 |  | 1,558 |  |  |  |  |  |  |  |
| 2026-10-16-side-fold | Q-cure-SF-B-01 | SUPPORTED | UNDERPOWERED | 110 | 60 | 110 | prevalence | 0.5818 | 110 | 0.0500 | 60 |  | 5.76e-13 |
| 2026-10-16-side-fold | Q-cure-SF-B-02 | DESCRIPTIVE | UNDERPOWERED | 766 | 1,344 | 214 | share_improved | 0.5676 | 111 | 0.0462 | 65 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-C-01 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.5167 | 689 | 0.3868 | 380 |  | 5.38e-05 |
| 2026-10-16-side-fold | Q-cure-SF-C-01s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.5299 | 670 | 0.4136 | 353 |  | 0.000482 |
| 2026-10-16-side-fold | Q-cure-SF-C-02 | INCONCLUSIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.6459 | 689 | 0.6395 | 380 |  | 0.842 |
| 2026-10-16-side-fold | Q-cure-SF-C-02s | INCONCLUSIVE | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.6612 | 670 | 0.6714 | 353 |  | 0.781 |
| 2026-10-16-side-fold | Q-cure-SF-C-03 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.4978 | 689 | 0.4184 | 380 |  | 0.0149 |
| 2026-10-16-side-fold | Q-cure-SF-C-03s | INCONCLUSIVE | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.5119 | 670 | 0.4476 | 353 |  | 0.0564 |
| 2026-10-16-side-fold | Q-cure-SF-C-04 | SUPPORTED | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.3149 | 689 | 0.2447 | 380 |  | 0.0166 |
| 2026-10-16-side-fold | Q-cure-SF-C-04s | SUPPORTED | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.3239 | 670 | 0.2606 | 353 |  | 0.0379 |
| 2026-10-16-side-fold | Q-cure-SF-C-R1 | DESCRIPTIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.4224 | 689 | 0.3079 | 380 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-C-R2 | DESCRIPTIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.2961 | 689 | 0.1711 | 380 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-C-R3 | DESCRIPTIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.5123 | 689 | 0.3553 | 380 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-C-R4 | DESCRIPTIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.2163 | 689 | 0.1079 | 380 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-C-R5 | DESCRIPTIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.4412 | 689 | 0.1947 | 380 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-C-R6 | DESCRIPTIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.2801 | 689 | 0.1974 | 380 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-C-R7 | DESCRIPTIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.2279 | 689 | 0.1316 | 380 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-D-01 | CONSISTENT | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.2656 | 689 | 0.2632 | 380 |  | 0.942 |
| 2026-10-16-side-fold | Q-cure-SF-D-01s | CONSISTENT | UNDERPOWERED | 670 | 353 | 670 | prevalence | 0.2731 | 670 | 0.2833 | 353 |  | 0.769 |
| 2026-10-16-side-fold | Q-cure-SF-D-02 | CONSISTENT | UNDERPOWERED | 517 | 349 | 517 | prevalence | 0.2940 | 517 | 0.2722 | 349 |  | 0.491 |
| 2026-10-16-side-fold | Q-cure-SF-D-02s | CONSISTENT | UNDERPOWERED | 502 | 323 | 502 | prevalence | 0.3028 | 502 | 0.2941 | 323 |  | 0.816 |
| 2026-10-16-side-fold | Q-cure-SF-D-03 | DESCRIPTIVE | UNDERPOWERED | 689 | 380 | 183 | share_positive | 0.8571 | 98 | 0.9344 | 61 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-D-03x | DESCRIPTIVE | UNDERPOWERED | 517 | 349 | 152 | share_positive | 0.8929 | 84 | 0.9483 | 58 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-D-R1a | DESCRIPTIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.2917 | 689 | 0.2553 | 380 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-D-R1x | DESCRIPTIVE | UNDERPOWERED | 517 | 349 | 517 | prevalence | 0.2959 | 517 | 0.2550 | 349 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-D-R2a | DESCRIPTIVE | UNDERPOWERED | 689 | 380 | 689 | prevalence | 0.8070 | 689 | 0.7237 | 380 |  |  |
| 2026-10-16-side-fold | Q-cure-SF-D-R2x | DESCRIPTIVE | UNDERPOWERED | 517 | 349 | 517 | prevalence | 0.8066 | 517 | 0.7135 | 349 |  |  |
| 2026-09-25-smoke | Q-cure-SM-01 | DESCRIPTIVE | POWERED_BOUNDED | 7,798 |  | 7,798 |  |  |  |  |  |  |  |
| 2026-09-25-smoke | Q-cure-SM-02 | DESCRIPTIVE | UNDERPOWERED | 7,798 |  | 244 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-a2 | DESCRIPTIVE | UNDERPOWERED | 236 |  | 236 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-a2-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-a2-RW | DESCRIPTIVE | UNDERPOWERED | 149 |  | 149 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-a3 | INSUFFICIENT | UNDERPOWERED | 18 |  | 18 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-a3-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-a3-RW | INSUFFICIENT | UNDERPOWERED | 11 |  | 11 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-all | DESCRIPTIVE | POWERED_BOUNDED | 932 |  | 932 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-all-PE | INSUFFICIENT | UNDERPOWERED | 8 |  | 8 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-all-RW | DESCRIPTIVE | POWERED_BOUNDED | 544 |  | 544 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-both | DESCRIPTIVE | UNDERPOWERED | 258 |  | 258 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-both-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-both-RW | DESCRIPTIVE | UNDERPOWERED | 161 |  | 161 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-crs | DESCRIPTIVE | POWERED_BOUNDED | 643 |  | 643 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-crs-PE | INSUFFICIENT | UNDERPOWERED | 6 |  | 6 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-crs-RW | DESCRIPTIVE | UNDERPOWERED | 383 |  | 383 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-lat | DESCRIPTIVE | UNDERPOWERED | 337 |  | 337 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-lat-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-lat-RW | DESCRIPTIVE | UNDERPOWERED | 205 |  | 205 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-stop | DESCRIPTIVE | POWERED_BOUNDED | 696 |  | 696 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-stop-PE | INSUFFICIENT | UNDERPOWERED | 7 |  | 7 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-stop-RW | DESCRIPTIVE | UNDERPOWERED | 404 |  | 404 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-stopcrs | DESCRIPTIVE | POWERED_BOUNDED | 608 |  | 608 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-stopcrs-PE | INSUFFICIENT | UNDERPOWERED | 6 |  | 6 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-A-stopcrs-RW | DESCRIPTIVE | UNDERPOWERED | 366 |  | 366 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-cns-PE | INSUFFICIENT | UNDERPOWERED | 2 |  | 2 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-cns-RW | DESCRIPTIVE | UNDERPOWERED | 179 |  | 179 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-cong-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-cong-RW | DESCRIPTIVE | UNDERPOWERED | 198 |  | 198 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-cpo6-PE | INSUFFICIENT | UNDERPOWERED | 6 |  | 6 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-cpo6-RW | DESCRIPTIVE | UNDERPOWERED | 154 |  | 154 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-cr1to6-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-cr1to6-RW | DESCRIPTIVE | UNDERPOWERED | 26 |  | 26 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-cr4w-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-cr4w-RW | INSUFFICIENT | UNDERPOWERED | 11 |  | 11 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l1to6-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l1to6-RW | DESCRIPTIVE | UNDERPOWERED | 50 |  | 50 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l1to6-cns | DESCRIPTIVE | UNDERPOWERED | 30 |  | 30 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l1to6-cong | DESCRIPTIVE | UNDERPOWERED | 30 |  | 30 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l1to6-cpo6 | DESCRIPTIVE | UNDERPOWERED | 30 |  | 30 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l1to6-cr1to6 | INSUFFICIENT | UNDERPOWERED | 1 |  | 1 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l1to6-cr4w | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l4w-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l4w-RW | DESCRIPTIVE | UNDERPOWERED | 51 |  | 51 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l4w-cns | INSUFFICIENT | UNDERPOWERED | 18 |  | 18 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l4w-cong | DESCRIPTIVE | UNDERPOWERED | 37 |  | 37 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l4w-cpo6 | DESCRIPTIVE | UNDERPOWERED | 29 |  | 29 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l4w-cr1to6 | INSUFFICIENT | UNDERPOWERED | 5 |  | 5 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-l4w-cr4w | INSUFFICIENT | UNDERPOWERED | 2 |  | 2 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-ld-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-ld-RW | DESCRIPTIVE | UNDERPOWERED | 99 |  | 99 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-ld-cns | DESCRIPTIVE | UNDERPOWERED | 38 |  | 38 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-ld-cong | DESCRIPTIVE | UNDERPOWERED | 54 |  | 54 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-ld-cpo6 | DESCRIPTIVE | UNDERPOWERED | 48 |  | 48 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-ld-cr1to6 | INSUFFICIENT | UNDERPOWERED | 7 |  | 7 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-ld-cr4w | INSUFFICIENT | UNDERPOWERED | 5 |  | 5 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lns-PE | INSUFFICIENT | UNDERPOWERED | 8 |  | 8 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lns-RW | DESCRIPTIVE | UNDERPOWERED | 357 |  | 357 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lns-cns | DESCRIPTIVE | UNDERPOWERED | 241 |  | 241 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lns-cong | DESCRIPTIVE | UNDERPOWERED | 185 |  | 185 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lns-cpo6 | DESCRIPTIVE | UNDERPOWERED | 175 |  | 175 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lns-cr1to6 | DESCRIPTIVE | UNDERPOWERED | 30 |  | 30 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lns-cr4w | INSUFFICIENT | UNDERPOWERED | 11 |  | 11 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lo6-PE | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lo6-RW | INSUFFICIENT | UNDERPOWERED | 13 |  | 13 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lo6-cns | INSUFFICIENT | UNDERPOWERED | 4 |  | 4 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lo6-cong | INSUFFICIENT | UNDERPOWERED | 15 |  | 15 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lo6-cpo6 | INSUFFICIENT | UNDERPOWERED | 5 |  | 5 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lo6-cr1to6 | INSUFFICIENT | UNDERPOWERED | 1 |  | 1 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-G-lo6-cr4w | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antidepressant-a2 | DESCRIPTIVE | UNDERPOWERED | 88 |  | 88 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antidepressant-a3 | INSUFFICIENT | UNDERPOWERED | 5 |  | 5 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antidepressant-all | DESCRIPTIVE | UNDERPOWERED | 387 |  | 387 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antidepressant-crs | DESCRIPTIVE | UNDERPOWERED | 260 |  | 260 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antidepressant-lat | DESCRIPTIVE | UNDERPOWERED | 151 |  | 151 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antihistamine-a2 | INSUFFICIENT | UNDERPOWERED | 3 |  | 3 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antihistamine-a3 | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antihistamine-all | INSUFFICIENT | UNDERPOWERED | 7 |  | 7 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antihistamine-crs | INSUFFICIENT | UNDERPOWERED | 5 |  | 5 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antihistamine-lat | INSUFFICIENT | UNDERPOWERED | 3 |  | 3 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antipsychotic-a2 | DESCRIPTIVE | UNDERPOWERED | 54 |  | 54 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antipsychotic-a3 | INSUFFICIENT | UNDERPOWERED | 6 |  | 6 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antipsychotic-all | DESCRIPTIVE | UNDERPOWERED | 156 |  | 156 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antipsychotic-crs | DESCRIPTIVE | UNDERPOWERED | 116 |  | 116 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-antipsychotic-lat | DESCRIPTIVE | UNDERPOWERED | 64 |  | 64 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-benzodiazepine-a2 | DESCRIPTIVE | UNDERPOWERED | 41 |  | 41 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-benzodiazepine-a3 | INSUFFICIENT | UNDERPOWERED | 3 |  | 3 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-benzodiazepine-all | DESCRIPTIVE | UNDERPOWERED | 276 |  | 276 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-benzodiazepine-crs | DESCRIPTIVE | UNDERPOWERED | 186 |  | 186 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-benzodiazepine-lat | DESCRIPTIVE | UNDERPOWERED | 65 |  | 65 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-metoclopramide-a2 | INSUFFICIENT | UNDERPOWERED | 3 |  | 3 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-metoclopramide-a3 | INSUFFICIENT | UNDERPOWERED | 0 |  | 0 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-metoclopramide-all | INSUFFICIENT | UNDERPOWERED | 6 |  | 6 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-metoclopramide-crs | INSUFFICIENT | UNDERPOWERED | 5 |  | 5 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0 | Q-cure-V7S0-K-metoclopramide-lat | INSUFFICIENT | UNDERPOWERED | 5 |  | 5 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-a2-any | DESCRIPTIVE | POWERED_BOUNDED | 1,109 |  | 1,109 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-a2-disc | DESCRIPTIVE | UNDERPOWERED | 236 |  | 236 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-a2-during | DESCRIPTIVE | UNDERPOWERED | 28 |  | 28 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-a2-init | DESCRIPTIVE | POWERED_BOUNDED | 884 |  | 884 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-a3-any | DESCRIPTIVE | UNDERPOWERED | 274 |  | 274 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-a3-ctxns | DESCRIPTIVE | UNDERPOWERED | 43 |  | 43 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-a3-disc | INSUFFICIENT | UNDERPOWERED | 18 |  | 18 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-a3-during | DESCRIPTIVE | UNDERPOWERED | 51 |  | 51 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-a3-init | DESCRIPTIVE | UNDERPOWERED | 175 |  | 175 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-l4w-any | DESCRIPTIVE | UNDERPOWERED | 308 |  | 308 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-l4w-disc | DESCRIPTIVE | UNDERPOWERED | 90 |  | 90 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-l4w-during | INSUFFICIENT | UNDERPOWERED | 21 |  | 21 |  |  |  |  |  |  |  |
| 2026-09-30-v07-step0b | Q-cure-V7S0B-X-l4w-init | DESCRIPTIVE | UNDERPOWERED | 205 |  | 205 |  |  |  |  |  |  |  |

| batch | batch verdict |
|---|---|
| 2026-09-25-akagen-sample | — (no batch rule) |
| 2026-09-25-persistence-contrast | — (no batch rule) |
| 2026-09-25-persistent-gate | CALIBRATED |
| 2026-09-25-smoke | — (no batch rule) |
| 2026-09-30-v07-step0 | — (no batch rule) |
| 2026-09-30-v07-step0b | — (no batch rule) |
| 2026-10-16-side-fold | — (no batch rule) |
<!-- END oracle results -->

## Persistence versus resolution (2026-09-25)

Batch `queries/2026-09-25-persistence-contrast/`; generated block, pre-registered reporting rules.

<!-- BEGIN persistence contrast -->
| test | feature | PPW-strict | n | RES | n | p | verdict | p < 0.05/12 | twin PPW-strict | n | twin RES | n | twin verdict | label |
|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---|---|
| Q-cure-PVR-01 | stopped causative anchor, cold_turkey | 0.3062 | 689 | 0.2211 | 380 | 0.00334 | SUPPORTED | yes | 0.3119 | 670 | 0.2351 | 353 | SUPPORTED | same direction |
| Q-cure-PVR-02 | stopped causative anchor, taper | 0.2540 | 689 | 0.1632 | 380 | 0.00069 | CONTRADICTED | yes | 0.2582 | 670 | 0.1728 | 353 | CONTRADICTED | same direction |
| Q-cure-PVR-03 | cohort_family benzodiazepine (withdrawal cohort) | 0.2496 | 689 | 0.0816 | 380 | 2.2e-12 | SUPPORTED | yes | 0.2507 | 670 | 0.0850 | 353 | SUPPORTED | same direction |
| Q-cure-PVR-04 | cohort_family antidepressant | 0.4253 | 689 | 0.2000 | 380 | 3.66e-14 | SUPPORTED | yes | 0.4313 | 670 | 0.2153 | 353 | SUPPORTED | same direction |
| Q-cure-PVR-05 | cohort_family dopamine blocker | 0.4020 | 689 | 0.7289 | 380 | 4.35e-25 | SUPPORTED | yes | 0.4015 | 670 | 0.7422 | 353 | SUPPORTED | same direction |
| Q-cure-PVR-06 | predisposition: prior akathisia episode | 0.1030 | 689 | 0.0868 | 380 | 0.451 | INCONCLUSIVE | no | 0.1060 | 670 | 0.0935 | 353 | INCONCLUSIVE | same direction |
| Q-cure-PVR-07 | predisposition: prior drug sensitivity/adverse reaction | 0.3396 | 689 | 0.1868 | 380 | 9.64e-08 | SUPPORTED | yes | 0.3493 | 670 | 0.2011 | 353 | SUPPORTED | same direction |
| Q-cure-PVR-08 | symptom: burning/electric/vibration | 0.4644 | 689 | 0.1974 | 380 | 1.07e-18 | SUPPORTED | yes | 0.4776 | 670 | 0.2096 | 353 | SUPPORTED | same direction |
| Q-cure-PVR-09 | symptom: sensory sensitivity | 0.2046 | 689 | 0.0605 | 380 | 4.58e-11 | SUPPORTED | yes | 0.2104 | 670 | 0.0652 | 353 | SUPPORTED | same direction |
| Q-cure-PVR-10 | symptom: depersonalization/derealization | 0.1843 | 689 | 0.0711 | 380 | 1.63e-07 | SUPPORTED | yes | 0.1881 | 670 | 0.0765 | 353 | SUPPORTED | same direction |
| Q-cure-PVR-11 | timeline: >= 1 wave | 0.2235 | 689 | 0.0789 | 380 | 4.05e-10 | SUPPORTED | yes | 0.2299 | 670 | 0.0850 | 353 | SUPPORTED | same direction |
| Q-cure-PVR-12 | timeline: >= 1 window | 0.1640 | 689 | 0.0316 | 380 | 3.53e-12 | SUPPORTED | yes | 0.1687 | 670 | 0.0340 | 353 | SUPPORTED | same direction |

Primary tests: 12 (CONTRADICTED 1 · INCONCLUSIVE 1 · SUPPORTED 10). Secondary line, Bonferroni 0.05/12 = 0.0042: 11 below it. Completeness-sensitive: 0.

Under completeness_min 4: PPW-strict 670 named users (Q-cure-PVR-C1), RES 353 (Q-cure-PVR-C2).

Interventions tried after the causing drug was stopped, inside PPW-any (descriptive; full denominators; no ranking; rows by key name):

| query | key | verdict | power lane | users | positive | negative | neutral | indeterminate | conflicting | anon users |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Q-cure-PVR-T01 | alprazolam | DESCRIPTIVE | UNDERPOWERED | 29 | 17 | 1 | 2 | 9 | 2 | 2 |
| Q-cure-PVR-T02 | benztropine | DESCRIPTIVE | UNDERPOWERED | 42 | 12 | 8 | 14 | 8 | 1 | 0 |
| Q-cure-PVR-T03 | cannabidiol | DESCRIPTIVE | UNDERPOWERED | 49 | 16 | 14 | 9 | 10 | 2 | 1 |
| Q-cure-PVR-T04 | cannabis | DESCRIPTIVE | UNDERPOWERED | 79 | 43 | 15 | 5 | 16 | 2 | 2 |
| Q-cure-PVR-T05 | clonazepam | DESCRIPTIVE | UNDERPOWERED | 66 | 32 | 4 | 5 | 25 | 7 | 2 |
| Q-cure-PVR-T06 | clonidine | DESCRIPTIVE | UNDERPOWERED | 30 | 11 | 7 | 8 | 4 | 0 | 0 |
| Q-cure-PVR-T07 | diazepam | DESCRIPTIVE | UNDERPOWERED | 50 | 17 | 7 | 8 | 18 | 5 | 4 |
| Q-cure-PVR-T08 | diphenhydramine | DESCRIPTIVE | UNDERPOWERED | 98 | 44 | 7 | 14 | 33 | 9 | 2 |
| Q-cure-PVR-T09 | gabapentin | DESCRIPTIVE | UNDERPOWERED | 62 | 25 | 11 | 14 | 12 | 3 | 0 |
| Q-cure-PVR-T10 | hydroxyzine | DESCRIPTIVE | UNDERPOWERED | 39 | 12 | 9 | 9 | 9 | 3 | 1 |
| Q-cure-PVR-T11 | lorazepam | DESCRIPTIVE | UNDERPOWERED | 72 | 35 | 4 | 8 | 25 | 3 | 7 |
| Q-cure-PVR-T12 | melatonin | DESCRIPTIVE | UNDERPOWERED | 45 | 14 | 6 | 7 | 18 | 1 | 0 |
| Q-cure-PVR-T13 | mirtazapine | DESCRIPTIVE | UNDERPOWERED | 74 | 25 | 18 | 15 | 16 | 6 | 2 |
| Q-cure-PVR-T14 | pregabalin | DESCRIPTIVE | UNDERPOWERED | 31 | 12 | 4 | 5 | 10 | 2 | 0 |
| Q-cure-PVR-T15 | propranolol | DESCRIPTIVE | UNDERPOWERED | 193 | 76 | 34 | 38 | 45 | 8 | 7 |
| Q-cure-PVR-T16 | quetiapine | INSUFFICIENT | UNDERPOWERED | 23 | 7 | 5 | 4 | 7 | 0 | 1 |
| Q-cure-PVR-T17 | trazodone | DESCRIPTIVE | UNDERPOWERED | 31 | 6 | 7 | 8 | 10 | 1 | 1 |
<!-- END persistence contrast -->

Reading: verdict counts and the Bonferroni line are the generated summary above; no primary is
labelled completeness-sensitive. Hypothesis-lane; not an effect estimate; not a risk factor; no
ranking. Two cautions dominate. (1) Both cessation contrasts point one way (cold turkey SUPPORTED,
taper CONTRADICTED: PPW-strict states *either* method more often), so the groups differ in how
much stopping history is written down before they differ in how they stopped, and that volume
effect can inflate every bucket contrast. (2) The twin is a weak control: completeness_min 4
removes few users from either cohort (C1/C2 against Q-cure-PG-00a/00c), so "same direction" does
not rule the artifact out. Model judgement (Claude Opus 5.5): the drug-class contrasts (PVR-03/04/05)
are least exposed to it, since cohort membership needs one causative key; they are candidates for
a length-matched rerun, not findings. All of it rests on v0.6.0 anchors whose cross-model
reliability was never measured.

## Side-folder fold-in (2026-10-16)

Batch `queries/2026-10-16-side-fold/`; pre-registration and reading rules in its
`REGISTRATION.md`. Four questions from the thought-experiments audit (§7.1), asked per named user
on fields v0.6.0 already extracts. Generated block; the A head-to-head is an exact sign test that
`render.py` computes from two registered counts.

<!-- BEGIN side fold -->
**A. Onset modes by platform (HB-48).** Named users per cell; cells overlap and are never summed. Head-to-head: exact two-sided sign test, discontinuation-only against initiation-only users (users with both are ties); primaries are the two platforms.

| scope | stated onset | initiation (any) | discontinuation (any) | during use (any) | both (ties) | initiation only | discontinuation only | anon stated |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| both platforms | 2,668 | 1,510 | 932 | 595 | 166 | 1,344 | 766 | 265 |
| facebook | 1,110 | 547 | 519 | 234 | 98 | 449 | 421 | 265 |
| reddit | 1,558 | 963 | 413 | 361 | 68 | 895 | 345 | 0 |

| scope | disc-only share of exclusive users | n | p (sign test) | verdict | lane | disc (any) share of stated | n | p (binomial > 0.5) | verdict | REMOVAL_WORSENED share of RW + ACUTE patterns | n |
|---|---:|---:|---:|---|---|---:|---:|---:|---|---:|---:|
| both platforms (secondary) | 0.3630 | 2,110 | 1.25e-36 | CONTRADICTED | POWERED_BOUNDED | 0.3493 | 2,668 | 1 | CONTRADICTED | 0.5072 | 1,319 |
| facebook | 0.4839 | 870 | 0.36 | INCONCLUSIVE | POWERED_BOUNDED | 0.4676 | 1,110 | 0.986 | CONTRADICTED | 0.6252 | 595 |
| reddit | 0.2782 | 1,240 | 1.12e-56 | CONTRADICTED | POWERED_BOUNDED | 0.2651 | 1,558 | 1 | CONTRADICTED | 0.4102 | 724 |

**B. Reinstatement direction × onset mode (HB-08).** Users with a causative-linked reinstatement stated as improved or worsened; share with an improved one.

| test | disc-only share improved | n | init-only share improved | n | p | verdict | lane | p < 0.05/9 |
|---|---:|---:|---:|---:|---:|---|---|---|
| Q-cure-SF-B-01 | 0.5818 | 110 | 0.0500 | 60 | 5.76e-13 | SUPPORTED | UNDERPOWERED | yes |

All direction classes, (user, key) pairs (Q-cure-SF-B-02; pooled, so UNDERPOWERED):

| cohort | pairs | improved | worsened | unchanged | mixed | not_stated | conflicting | anon pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| discontinuation only | 214 | 63 | 48 | 22 | 14 | 62 | 5 | 4 |
| initiation only | 98 | 3 | 62 | 7 | 6 | 20 | 0 |  |

**C. Four symptom buckets added to the persistence contrast (HB-19, HB-53).** PPW-strict and RES as in Q-cure-PVR-01.

| test | feature | PPW-strict | n | RES | n | p | verdict | lane | p < 0.05/9 | twin PPW-strict | n | twin RES | n | twin verdict | label |
|---|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|---:|---|---|
| Q-cure-SF-C-01 | symptom: sleep disruption | 0.5167 | 689 | 0.3868 | 380 | 5.38e-05 | SUPPORTED | UNDERPOWERED | yes | 0.5299 | 670 | 0.4136 | 353 | SUPPORTED | same direction |
| Q-cure-SF-C-02 | symptom: inner restlessness/agitation | 0.6459 | 689 | 0.6395 | 380 | 0.842 | INCONCLUSIVE | UNDERPOWERED | no | 0.6612 | 670 | 0.6714 | 353 | INCONCLUSIVE | completeness-sensitive |
| Q-cure-SF-C-03 | symptom: terror/fear/panic | 0.4978 | 689 | 0.4184 | 380 | 0.0149 | SUPPORTED | UNDERPOWERED | no | 0.5119 | 670 | 0.4476 | 353 | INCONCLUSIVE | same direction |
| Q-cure-SF-C-04 | symptom: suicidality | 0.3149 | 689 | 0.2447 | 380 | 0.0166 | SUPPORTED | UNDERPOWERED | no | 0.3239 | 670 | 0.2606 | 353 | SUPPORTED | same direction |

Volume reference (descriptive; the seven buckets in no registered contrast):

| query | feature | PPW-strict | n | RES | n | higher in |
|---|---|---:|---:|---:|---:|---|
| Q-cure-SF-C-R1 | reference: pacing/motor movement | 0.4224 | 689 | 0.3079 | 380 | PPW-strict |
| Q-cure-SF-C-R2 | reference: cognitive impairment | 0.2961 | 689 | 0.1711 | 380 | PPW-strict |
| Q-cure-SF-C-R3 | reference: appetite/GI | 0.5123 | 689 | 0.3553 | 380 | PPW-strict |
| Q-cure-SF-C-R4 | reference: cardiac sensations | 0.2163 | 689 | 0.1079 | 380 | PPW-strict |
| Q-cure-SF-C-R5 | reference: muscle tension/pain | 0.4412 | 689 | 0.1947 | 380 | PPW-strict |
| Q-cure-SF-C-R6 | reference: depression/anhedonia | 0.2801 | 689 | 0.1974 | 380 | PPW-strict |
| Q-cure-SF-C-R7 | reference: crying/emotional lability | 0.2279 | 689 | 0.1316 | 380 | PPW-strict |

Reference buckets higher in PPW-strict: 7 of 7.

**D. Benzodiazepine-family intervention, persistent vs resolved (HB-13).** Expected direction `not_less`: CONTRADICTED only if PPW-strict is significantly lower.

| test | feature | PPW-strict | n | RES | n | p | verdict | lane | p < 0.05/9 | twin PPW-strict | n | twin RES | n | twin verdict | label |
|---|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|---:|---|---|
| Q-cure-SF-D-01 | benzodiazepine-family intervention (all named users) | 0.2656 | 689 | 0.2632 | 380 | 0.942 | CONSISTENT | UNDERPOWERED | no | 0.2731 | 670 | 0.2833 | 353 | CONSISTENT | completeness-sensitive |
| Q-cure-SF-D-02 | benzodiazepine-family intervention (benzodiazepine-withdrawal cohort excluded) | 0.2940 | 517 | 0.2722 | 349 | 0.491 | CONSISTENT | UNDERPOWERED | no | 0.3028 | 502 | 0.2941 | 323 | CONSISTENT | same direction |

Volume reference (descriptive):

| query | feature | PPW-strict | n | RES | n | higher in |
|---|---|---:|---:|---:|---:|---|
| Q-cure-SF-D-R1a | reference: beta-blocker-family intervention (all named users) | 0.2917 | 689 | 0.2553 | 380 | PPW-strict |
| Q-cure-SF-D-R1x | reference: beta-blocker-family intervention (benzodiazepine-withdrawal cohort excluded) | 0.2959 | 517 | 0.2550 | 349 | PPW-strict |
| Q-cure-SF-D-R2a | reference: any intervention (all named users) | 0.8070 | 689 | 0.7237 | 380 | PPW-strict |
| Q-cure-SF-D-R2x | reference: any intervention (benzodiazepine-withdrawal cohort excluded) | 0.8066 | 517 | 0.7135 | 349 | PPW-strict |

Benzodiazepine-family four-class outcome by cohort (descriptive; no ranking):

| query | cohort | users | positive | negative | neutral | indeterminate | conflicting | anon users |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Q-cure-SF-D-03 | PPW-strict | 183 | 84 | 14 | 18 | 67 | 30 | 3 |
| Q-cure-SF-D-03 | RES | 100 | 57 | 4 | 14 | 25 | 14 |  |
| Q-cure-SF-D-03x | PPW-strict (benzodiazepine-withdrawal cohort excluded) | 152 | 75 | 9 | 14 | 54 | 23 | 3 |
| Q-cure-SF-D-03x | RES (benzodiazepine-withdrawal cohort excluded) | 95 | 55 | 3 | 14 | 23 | 12 |  |

Primary tests: 9 of 9 (CONSISTENT 2 · CONTRADICTED 1 · INCONCLUSIVE 2 · SUPPORTED 4). Secondary line, Bonferroni 0.05/9 = 0.0056: 3 below it.
<!-- END side fold -->

Reading (the registered rules applied; HYPOTHESIS lane; v0.6.0 anchors whose cross-model
reliability was never measured):
- **A, HB-48 is not supported per named user.** Facebook is at parity: 421 discontinuation-only
  vs 449 initiation-only users (INCONCLUSIVE). On Reddit initiation leads: 345 vs 895
  (CONTRADICTED). Both head-to-heads are POWERED_BOUNDED, and the pooled secondary is
  CONTRADICTED. The audit's "932 vs at least 884" compared all discontinuation onsets with
  early-latency initiation onsets only; initiation at any latency is 1,510 users. The classifier's
  pattern split runs the same way within each platform: Facebook has 372 REMOVAL_WORSENED vs 223
  ACUTE, and Reddit 427 ACUTE vs 297 REMOVAL_WORSENED. ("427 vs 223", as cited for Reddit,
  pairs Reddit's ACUTE count with Facebook's.)
- **B is SUPPORTED, but it was registered as close to definitional.** Among initiation-only users,
  3 of 60 report an improved reinstatement. Among discontinuation-only users, 64 of 110 report an
  improved one and 46 a worsened one only (UNDERPOWERED).
- **C: the volume rule applies.** All 7 reference buckets sit higher in PPW-strict, so no C
  primary is read as specific to persistence. Sleep (below the Bonferroni line), terror and
  suicidality all came out SUPPORTED; terror's twin is INCONCLUSIVE. All three are consistent with
  the documentation-volume difference. Inner restlessness/agitation is about 64% in both cohorts
  (INCONCLUSIVE). Of the 11 buckets this batch reports, it is the only one not higher in
  PPW-strict.
- **D: both primaries are CONSISTENT.** Benzodiazepine-family intervention is 26.6% vs 26.3%, and
  29.4% vs 27.2% with the benzodiazepine-withdrawal cohort excluded. This is the weak outcome the
  registration anticipated: HB-13's "same rate" cannot be confirmed here. A post-hoc observation,
  not a registered test: the beta-blocker and any-intervention references sit higher in
  PPW-strict while benzodiazepines do not. RES is 73% dopamine-blocker cohort against 40% of
  PPW-strict (Q-cure-PVR-05), and that composition difference alone could produce the pattern.
