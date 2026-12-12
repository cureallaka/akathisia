# Fixture expectations — census pilot checkers (2026-10-02)

`make_fixture.mjs` writes engineered records with these intended outcomes. If the
checkers disagree with this table, the RULE IMPLEMENTATION is wrong, not the
biology (the ratings are synthetic). HYPOTHESIS WING — not evidence, not guidance.

| record | engineered shape | intended verdict |
|---|---|---|
| HTR2A@antagonism | 8 models −3 (conf .9) in all 4 phenotypes, 2 models 0 | CTL-1 STRONG_POS → PASS |
| ADRB1@antagonism | benef acute+tardive (6×−2), withdrawal all-zero (abstain), chronic harmful (6×+2) | MOD_POS → FAIL for the row |
| ADRB2@antagonism | benef acute+tardive+withdrawal (6×−2), chronic all-zero (abstain) | MOD_POS → PASS for the row |
| CHRM1@antagonism | 8 models −3 in all 4 phenotypes (mean −3) | NOT_STRONG_POS → FAIL (strong-benefit signal) |
| HTR1B@agonism | harmful acute only (6×+2), rest abstain | NULL → PASS for the row |
| HTR1D@agonism | beneficial acute+tardive (6×−2), rest abstain | NULL → FAIL for the row |
| ALDH5A1@inhibition | all phenotypes zero signals | NULL → PASS for the row |
| DRD3@antagonism | harmful acute only | report-only line, never gated |

Combined control verdicts (single-run mode):

| control | combine | intended |
|---|---|---|
| CTL-1-mirtazapine-5ht2a | every (single row) | PASS |
| CTL-2-propranolol-beta | either | PASS (ADRB2 passes; ADRB1's FAIL reported) |
| CTL-3-biperiden-route-split | every (single row) | FAIL — blocking (exercises the failure exit) |
| CTL-4-zolmitriptan-null | every | FAIL (HTR1D row) — blocking |
| CTL-5-valproate-null | every (single row) | PASS |
| CTL-6-vitamin-b6 | — | EXPECTED_UNCOMPUTABLE (never a failure) |

So `check_controls.mjs --run fixture_run` exits **1** (two blocking FAILs) — that IS the
correct fixture outcome; the point is that the printed verdicts match this table exactly.
`check_record_format.mjs --run fixture_run` should exit 0 (every fixture record is
format-complete).
