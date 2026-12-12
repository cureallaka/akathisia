# Mechanism Map RSI-8b — report

Cycle RSI-8b (`../../HANDOFF-2026-10-19.md`; loop decisions D-043, D-045, D-051, D-052). Every number is in the generated
block below (`../../tools/rsi8b_store.py --report`); this prose types none (rule 8).

**A mark-keyed correction, not a general rule.** `../../store/rsi8b/` is store/rsi6 minus the statements the
store-precision audit itself marks as real errors (P5): the R-SUBTYPE-DROP statements marked REAL_SUBTYPE_LOST with a
named class or an activity-defined subset only, those marked OTHER_RESOLUTION_ERROR, and the R-SUBTYPE-PAREN statement.
It corrects those known statements once, on the audit as dated and pinned by sha256 in `marks.json`. It claims nothing
beyond them: no rule is inferred from it, and a future build is not covered by it. Its precision rests on the audit's
marks. A general rule was tried and failed (RSI-7, D-039), and RSI-8's word lists removed statements the audit judged
correct, which by method review #9's floor (R9-1) a general rule cannot separate (D-045).

**What was done.** T0 copied the marks into `marks.json` by script, ids and names only. T1 wrote the removal list
(`removals.json`) and the blind marks-check pairs (`marks-check-pairs.json`) before any verdict; the verdicts
(`marks-check-verdicts.json`, model judgement claude-opus-5-5, one reader) and the orchestrator's blind check found no
NOT_CONFIRMED pair (D-051), so the whole list is removed. T2 built the store with `../../tools/rsi8b_store.py`: kept
lines byte-identical and in order, `entities.jsonl` byte-identical, every removed statement quarantined with its reason
and mark and never re-resolved (P1). M3 explains every removal; M6 is reported, not a gate, under two definitions
(`metrics.json`). The orchestrator re-checked T2 with its own code (D-052). No API call, no network, $0.

**What it leaves.** Statements marked subregion only (D-038: a granularity limit of the registered slice) or
FALSE_POSITIVE stay in. store/rsi6's own RSI6_CANDIDATE rows were outside the audit's origins: unmarked, unaudited, kept.
`../../registry/targets.json` gives STORE_SUBTYPE_DROP and STORE_SUBTYPE_PAREN their realised yields (basis CYCLE, cycle
RSI-8b; an earlier AUDIT yield is kept as supersedes.AUDIT) by `../../tools/rsi8b_yields.py --check`. The store is inert
and unwired (P3); adoption and the `rsi-8b-final` tag are the orchestrator's.

<!-- rsi8b_store --report: generated, do not edit -->

Regenerate: `py -B discovery/mechmap/tools/rsi8b_store.py --report`; check: `... --report --check`. Source: `runs/RSI-8b/metrics.json` (rsi8b-store/v1).

| Number | Value |
|---|---|
| store/rsi6 statements (before) | 2245 |
| store/rsi8b statements (after) | 2125 |
| removed and quarantined | 120 |
| by reason: SUBTYPE_DROPPED_BY_MARK | 119 |
| by reason: SUBTYPE_PAREN | 1 |
| by mark: OTHER_RESOLUTION_ERROR | 17 |
| by mark: R-SUBTYPE-PAREN | 1 |
| by mark: REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | 91 |
| by mark: REAL_SUBTYPE_LOST / subset only | 11 |
| by origin: BASE | 113 |
| by origin: RSI1_CANDIDATE | 6 |
| by origin: RSI4_CANDIDATE | 1 |
| by marks check: NOT_IN_THE_CHECK | 73 |
| by marks check: OTHER CONFIRMED | 17 |
| by marks check: SAMPLE CONFIRMED | 30 |
| marks check OTHER: CONFIRMED | 17 |
| marks check OTHER: NOT_CONFIRMED | 0 |
| marks check OTHER: UNSURE | 0 |
| marks check SAMPLE: CONFIRMED | 30 |
| marks check SAMPLE: NOT_CONFIRMED | 0 |
| marks check SAMPLE: UNSURE | 0 |
| M3 explained | 120/120 |
| M3 unexplained | 0 |
| M3 removal ids still present | 0 |
| M3 extra or changed lines | 0 |
| M3 kept lines byte-identical, in order | 2125 |
| M3 entities.jsonl byte-identical | True |
| M6 end_entity cross-checks passed | 11/11 |

M6 (reported, not a gate; definitions in `metrics.json` M6):

| Measure | end_entity before | end_entity after | raw_ids before | raw_ids after |
|---|---|---|---|---|
| statements | 2245 | 2125 | 2245 | 2125 |
| entities | 372 | 368 | 710 | 686 |
| components | 4 | 4 | 19 | 20 |
| largest component | 363 | 359 | 665 | 640 |
| components split | | 0 | | 1 |
| components added by splits | | 0 | | 1 |
| components lost whole | | 0 | | 0 |
| entities lost | | 4 | | 24 |
| removed statements with both ends still known | | 116/120 | | 86/120 |
| RSI-6 candidates with both ends known | 15/18 | 15/18 | 11/18 | 11/18 |

Every removal, in store/rsi6 order:

| # | rsi6 line | stmt_id | origin | reason | mark | marks check |
|---|---|---|---|---|---|---|
| 1 | 3 | `S-003d57b44ad97063` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 2 | 18 | `S-01fb96813150eaa4:p2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 3 | 86 | `S-09a8a236e47ce836:c1` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 4 | 87 | `S-09a8a236e47ce836:c2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 5 | 129 | `S-0e66e57b2cafa166` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 6 | 136 | `S-0f56bbb5838f4b7f` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 7 | 149 | `S-10e86979cf0a12a8` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 8 | 161 | `S-11f1f26d097b8f19` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 9 | 187 | `S-1545bf3d54d03e94` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 10 | 198 | `S-1659be5de9c769e8` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 11 | 241 | `S-1b93127a9472d685` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 12 | 254 | `S-1d6f7c5c899fd0f2` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 13 | 273 | `S-1f7b5f431106204f` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 14 | 313 | `S-23f603f8f8a1c166` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 15 | 328 | `S-2529ab1f52d995fe` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 16 | 357 | `S-276c607163bb3ed8` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 17 | 443 | `S-2efc83c42ef3de18` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | SAMPLE CONFIRMED |
| 18 | 451 | `S-2ff575ea6d475e38` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 19 | 471 | `S-31ecb8f85d4be17a` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 20 | 492 | `S-33b05aaa238248e2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 21 | 493 | `S-33c533711b49fbfc` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 22 | 504 | `S-345a11ed198278e2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 23 | 515 | `S-3603747fe0c10b2b` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 24 | 529 | `S-37e9f53a6c2f1d7b:c1` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 25 | 530 | `S-37e9f53a6c2f1d7b:c2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 26 | 557 | `S-3a4edf71749e993c` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 27 | 601 | `S-3f261d4fa728adc0` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 28 | 607 | `S-3fecebaa568812f2` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 29 | 660 | `S-44621eb0cb215413` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 30 | 679 | `S-47cc4f56e2a15df4:c1` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 31 | 680 | `S-47cc4f56e2a15df4:c2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 32 | 715 | `S-4b5846e39bb06b40` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 33 | 723 | `S-4c6eb03203862f2a` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | SAMPLE CONFIRMED |
| 34 | 790 | `S-54474e5bb3cff9f9` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 35 | 793 | `S-5501704f7e2dcac5` | RSI1_CANDIDATE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 36 | 823 | `S-583630b74635817e` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 37 | 834 | `S-5901b4030e0e7f86` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | SAMPLE CONFIRMED |
| 38 | 841 | `S-59fa6b882e6918ff` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 39 | 944 | `S-68b307f3752f8725:c1` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 40 | 945 | `S-68b307f3752f8725:c2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 41 | 965 | `S-6b5f6b93bb9e9373` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 42 | 974 | `S-6c814b03311f475a` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 43 | 988 | `S-6d138ebd17186e11` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 44 | 996 | `S-6dcc20f456d5670f` | RSI4_CANDIDATE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 45 | 1030 | `S-7275d08f370a8342` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 46 | 1031 | `S-72abf9071ff3ebce` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 47 | 1088 | `S-78977c01b7e450d5` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 48 | 1089 | `S-78d9b34b3c2bf297` | RSI1_CANDIDATE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 49 | 1090 | `S-78fff85d6f1504b3` | RSI1_CANDIDATE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 50 | 1099 | `S-7a36690d0118dedf` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 51 | 1110 | `S-7b0e52ecb5330662` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 52 | 1113 | `S-7b874a9d57118cfd` | RSI1_CANDIDATE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 53 | 1164 | `S-801d635110d10153` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 54 | 1182 | `S-822974c4cb90332c` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 55 | 1228 | `S-883f23fdf136fb80` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 56 | 1233 | `S-88f8240e57a99fec` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 57 | 1243 | `S-8a1bb55155fbeb2c` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 58 | 1270 | `S-8ddd58f7cdabfd6a` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 59 | 1288 | `S-8fea837d5067794f` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 60 | 1322 | `S-92f95116c1223853` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | NOT_IN_THE_CHECK |
| 61 | 1330 | `S-942b6d65de95adb5:c1` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 62 | 1331 | `S-942b6d65de95adb5:c2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 63 | 1335 | `S-94c8bb6df32a82e9` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 64 | 1337 | `S-95394c18b87b6843` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 65 | 1375 | `S-9963c2d16ffe6daa` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 66 | 1391 | `S-9b76cc76a3949d9d` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 67 | 1430 | `S-a134372e1069bca5` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | SAMPLE CONFIRMED |
| 68 | 1472 | `S-a5e5644f60f494d7` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 69 | 1486 | `S-a7ddf7d11bb23c4c` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 70 | 1585 | `S-b16cad9cf22cfeae` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 71 | 1611 | `S-b4b6dd56d2674c90` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 72 | 1635 | `S-b75bd86b8c5449b5` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | NOT_IN_THE_CHECK |
| 73 | 1668 | `S-bc4c9bfb0c0995bf` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 74 | 1682 | `S-bdaec433d5c5fe49` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 75 | 1684 | `S-bdc11416632a9526` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 76 | 1722 | `S-c226fadf1414b8b6` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 77 | 1730 | `S-c2dee5b711234f27` | BASE | SUBTYPE_PAREN | R-SUBTYPE-PAREN | NOT_IN_THE_CHECK |
| 78 | 1735 | `S-c36ef132a883e637` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 79 | 1754 | `S-c5d38c6db4049065` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 80 | 1771 | `S-c7ee542e68c6c83d:c1` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 81 | 1772 | `S-c7ee542e68c6c83d:c2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 82 | 1781 | `S-c8b8b9155a12714a` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | SAMPLE CONFIRMED |
| 83 | 1783 | `S-c98280e5a82048b1` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 84 | 1790 | `S-cabd78dbd7e50e38` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 85 | 1797 | `S-cb57608369f065b0` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | SAMPLE CONFIRMED |
| 86 | 1799 | `S-cc1a84ecd0826cab` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 87 | 1809 | `S-cd5e2daf76395799` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 88 | 1814 | `S-cdc406c5e0856621` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 89 | 1815 | `S-cdfe95f70e7cd047` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 90 | 1818 | `S-ce4b099525d4ffc3` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 91 | 1825 | `S-cee1ff2e0a71fc47` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | NOT_IN_THE_CHECK |
| 92 | 1865 | `S-d42ac133b6417d00:p1` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 93 | 1876 | `S-d6046467814885ad` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 94 | 1879 | `S-d68094b0254bd1e0` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 95 | 1885 | `S-d8659ca65e660698` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 96 | 1926 | `S-dc7369e8544331aa` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 97 | 1935 | `S-dd54edd69d49152b` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 98 | 1936 | `S-dd923cd98d96f84c:c1` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 99 | 1937 | `S-dd923cd98d96f84c:c2` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 100 | 1938 | `S-dd923cd98d96f84c:c3` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 101 | 1949 | `S-deabb542e1ee16ea` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 102 | 1963 | `S-dfe0cd40d398a3fa` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 103 | 1980 | `S-e144f5a3d5830c27` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 104 | 2008 | `S-e38b3b3f33c25064` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 105 | 2014 | `S-e42a18f431efae1c` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 106 | 2040 | `S-e85aa456bc59bc3c` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 107 | 2068 | `S-eab2d3bd0a503bbc` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 108 | 2092 | `S-eda3e280b0a41dbf` | BASE | SUBTYPE_DROPPED_BY_MARK | OTHER_RESOLUTION_ERROR | OTHER CONFIRMED |
| 109 | 2100 | `S-ef40c4d8981c159f` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 110 | 2106 | `S-efdde7eef0031d37` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 111 | 2131 | `S-f2e0eed81ba3ed35` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | SAMPLE CONFIRMED |
| 112 | 2159 | `S-f60544bc4e1f6f60` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / subset only | SAMPLE CONFIRMED |
| 113 | 2168 | `S-f75bb7219814e78d` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 114 | 2175 | `S-f7f4938e90c09acb:c1` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | SAMPLE CONFIRMED |
| 115 | 2176 | `S-f7f4938e90c09acb:c2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 116 | 2190 | `S-fa369aa776f485e1` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 117 | 2208 | `S-fba516ad802fcec9` | RSI1_CANDIDATE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 118 | 2211 | `S-fbc7c9d09d2d26f2` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 119 | 2214 | `S-fc2d293b537f3611` | BASE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |
| 120 | 2241 | `S-ff08c1c51234e63a` | RSI1_CANDIDATE | SUBTYPE_DROPPED_BY_MARK | REAL_SUBTYPE_LOST / named class (patch/matrix, cell class, pathway, lesion state) | NOT_IN_THE_CHECK |

<!-- end of generated block -->
