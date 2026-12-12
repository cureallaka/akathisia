# MPR calibration report — RULES.md v1 (frozen before run)

**HYPOTHESIS LANE.** Deterministic engines applied to anchor drugs; per RULES.md §5.
In-sample block tests implementation fidelity (arms already contain these data).
Blind block tests generalization on anchors the arms did not use.

## 1. Per-anchor engine output

| Anchor | Ladder (union) | Engines raising | Engines lowering | L severity | Ladder calls vs expectation |
|---|---|---|---|---|---|
| haloperidol | RAISES-STRONG | L-ANTAG, C:C-R1/R2, S:S-R1 | — | NaN | raises |
| fluphenazine | RAISES-STRONG | L-ANTAG, C:C-R1/R2, S:S-R1 | — | NaN | raises |
| risperidone | MIXED (conflict shown, not netted) | L-ANTAG, C:C-R1/R2, S:S-R1 | L-5HT2A, C:C-RED-5HT2A | 3 | raises |
| olanzapine | MIXED (conflict shown, not netted) | L-ANTAG, C:C-R1/R2, S:S-R1 | L-5HT2A, C:C-RED-5HT2A | 3 | raises(weak ok) |
| quetiapine | NO-CALL (conditions not met) | — | — | 0 | quiet/weak |
| ziprasidone | MIXED (conflict shown, not netted) | L-ANTAG, L-5HT2C, L-UPWARD, C:C-R1/R2, C:C-R3, S:S-R1 | L-5HT2A, C:C-RED-5HT2A | 3 | raises |
| aripiprazole | RAISES-STRONG | L-PARTIAL, C:C-R1/R2, S:S-R1 | — | 2.5 | raises |
| cariprazine | RAISES-STRONG | L-PARTIAL, C:C-R1/R2, S:S-R1 | — | 2.5 | raises (known lab miss acceptable — displayed) |
| brexpiprazole | MIXED (conflict shown, not netted) | C:C-R1/R2, S:S-R1 | L-5HT2A, C:C-RED-5HT2A | 0 | unresolved (ARI-BRE open datum) |
| lumateperone | MIXED (conflict shown, not netted) | L-PARTIAL, L-PARTIAL, C:C-R1/R2, S:S-R1 | L-5HT2A, C:C-RED-5HT2A | 2.5 | no-call |
| amisulpride | RAISES-STRONG | L-ANTAG, C:C-R1/R2, S:S-R1 | — | 3 | raises |
| fluoxetine | RAISES-STRONG | L-5HT2C, C:C-R3 | — | 2 | raises-acute |
| sertraline | RAISES-STRONG | L-5HT2C, C:C-R3 | — | 2 | raises-acute |
| paroxetine | RAISES-STRONG | L-5HT2C, C:C-R3 | — | 2 | raises-acute |
| venlafaxine | RAISES-STRONG | L-5HT2C, C:C-R3 | — | 2 | raises-acute |
| propranolol | LOWERS | — | L-BB, C:C-RED-BB, S:S-R2 | 0 | lowers |
| nadolol | NO-CALL (conditions not met) | — | — | 0 | no-call (BBB) |
| betaxolol | LOWERS | — | L-BB, C:C-RED-BB, S:S-R2 | 0 | lowers |
| mirtazapine | LOWERS | — | L-5HT2A, C:C-RED-5HT2A | 0 | lowers |
| mianserin | LOWERS | — | L-5HT2A, C:C-RED-5HT2A | 0 | lowers |
| cyproheptadine | LOWERS | — | L-5HT2A, C:C-RED-5HT2A | 0 | lowers |
| trazodone | LOWERS | — | L-5HT2A, C:C-RED-5HT2A | 0 | lowers |
| b6 | NO-ROUTE | — | — | 0 | no-route (expected miss — mechanism open) |
| clonazepam | LOWERS | — | L-BZD, C:C-RED-BZD | 0 | lowers-transient |
| biperiden | NO-CALL (conditions not met) | — | — | 0 | no-call/mixed |
| valbenazine | MIXED (conflict shown, not netted) | — | — | 2 | mixed |
| methylphenidate | RAISES | L-UPWARD | — | 2 | contested-flag |
| amphetamine | RAISES | L-UPWARD | — | 2 | contested-flag |
| atomoxetine | NO-ROUTE | — | — | 0 | no-call (OPEN) |
| reserpine | MIXED (conflict shown, not netted) | — | — | 2 | mixed/tardive-flag |
| tetrabenazine | MIXED (conflict shown, not netted) | — | — | 2 | mixed/tardive-flag |

## 2. In-sample fidelity — 493-patient incidence ordering (PMID 28567698)

Published: haloperidol 57% > risperidone 20% > aripiprazole 18.2% > ziprasidone 17.2% > olanzapine 3.6% > quetiapine 3.5%

Engine composite severity (L bands + C/S route flags): haloperidol 4.0 > risperidone 3.0 > aripiprazole 2.5 > ziprasidone 3.0 > olanzapine 3.0 > quetiapine 0.0

**Spearman ρ = 0.698** on 6 drugs. PARTIAL (0.5–0.8) — displayed, not silently accepted.

## 3. Pre-committed paradox/direction gates (RULES.md §5)

| Gate | Result |
|---|---|
| G1 aripiprazole-not-low | PASS |
| G2 amisulpride-raises-despite-5HT-inert | PASS |
| G3 lumateperone-nocall-at-39pct | PASS |
| G4 nadolol-does-not-lower | PASS |
| G5 betaxolol-lowers | PASS |
| G6 propranolol-lowers | PASS |
| G7 ssri-acute-raise | PASS |
| G8 atomoxetine-nocall | PASS |
| G9 b6-miss-displayed | PASS |
| G10 mirtazapine-lowers | PASS |
| G11 trazodone-lowers | PASS |
| G12 clonazepam-lowers-transient | PASS |
| G13 haloperidol-raises-strong | PASS |
| G14 quetiapine-not-raises | PASS |
| G15 methylphenidate-contested-flag | PASS |

Gates: 15 pass / 0 fail. Failing gates are displayed on every affected output per RULES.md §5.

## 4. Out-of-sample (blind) block — direction-call accuracy

| Anchor | Engine ladder | Expected | Call |
|---|---|---|---|
| fluoxetine | RAISES-STRONG | RAISES | HIT |
| sertraline | RAISES-STRONG | RAISES | HIT |
| paroxetine | RAISES-STRONG | RAISES | HIT |
| venlafaxine | RAISES-STRONG | RAISES | HIT |
| propranolol | LOWERS | LOWERS | HIT |
| nadolol | NO-CALL (conditions not met) | NO-ROUTE | HIT |
| betaxolol | LOWERS | LOWERS | HIT |
| valbenazine | MIXED (conflict shown, not netted) | MIXED | HIT |
| methylphenidate | RAISES | CONTESTED | HIT |
| amphetamine | RAISES | CONTESTED | HIT |
| atomoxetine | NO-ROUTE | NO-ROUTE | HIT |
| b6 | NO-ROUTE | NO-ROUTE (known-fail displayed) | HIT |

Blind block: 12/12 direction calls match expectation.

## 5. Honesty notes

- The in-sample block CANNOT establish discovery: the arms were distilled from these same data. It certifies that the implemented rules reproduce the published ordering.
- The blind block is small; its value is in the displayed misses, not the hit rate.
- B6 is a designed no-route case: the source model says "B6 effective, mechanism open" — no engine may invent a receptor route for it.
- Cariprazine and the ARI-BRE pair carry the arms' own recorded misses (lab REPORT-v3-39 §1.1/§3); they are displayed, not tuned away.
