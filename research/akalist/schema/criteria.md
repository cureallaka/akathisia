# akalist criteria spec (frozen at register v2.1)

Source: oe-convos/convos/akathisia-topn-sackett thread, turns 1-14 (sackett
profile). The closing audit (turn 13, article `ae156ac2`) is part of this spec:
it withdrew the thread's numerical ranking and invariance claims and demoted
several instruments; the rules below incorporate those corrections. Any parameter
change after seeing results forces a spec bump (v2.2+) and a full recalibration
with both reports preserved.

## 1. Lexicographic structure

Ranking is computed in layers; lower layers gate higher ones.

1. **Intrinsic-validity floor.** An entry needs (a) a real mechanism claim and
   (b) at least one real discriminating experiment. Coverage never resurrects a
   dead entry. Entries failing the floor move to the kill ledger with their kind
   of death.
2. **Coverage score.** For each seated entry:
   `coverage(v) = sum over stage cells of sign(cell) * weight(cell, v)`
   where `v` is a pre-registered cell-value vector (v0 tardive-heavy / flat /
   acute-weighted, normalized) and sign in {+1, 0, -1}. Conditional signs are
   recorded as `(+cond)` and scored at their sign value with a flag; the flag
   must be visible in any output.
3. **Fused criterion.**
   `score(v) = coverage(v) * proxyW * existsW * matchW * provenanceW * axisD`
   - proxyW: Near / Moderate / Far (weights pre-registered, provisional).
   - existsW x matchW: the two-column data ledger; provenance sub-flag
     (RCT / open-label-switch / naturalistic / none) multiplies separately.
   - axisD: from DECLARED correlation links only (no inference). Same-axis
     same-direction: steep discount (0.5^partners). Same-axis opposite-direction:
     1.0 (complementary - a matched bidirectional probe). Partial overlap: 0.75
     per declared overlap. Unlisted pair: 1.0 and a lint warning.
4. **Protection with leash (post-audit form).** Channel-monopoly protection moves
   a protected entry at most ONE rank among already-eligible experiments, with
   same-channel proxy-transfer only. Protected entries are channel-development
   reserves, not efficacy-ranked winners. Validity gates are never bypassed.
5. **Output honesty.** Every output states: the vector used, protection on/off,
   and the coefficient set version. The engine emits `provisional-until-anchored`
   until the calibration pass (data/anchors.json) passes.

## 2. Field definitions (see schema/entry.schema.json)

- stage cells A/W/C/T with signs; **pole tag** (motor / subjective / both);
  **axis tag at receptor-subtype resolution** with within-axis sign; **proxy
  distance** naming the borrowed endophenotype; **two-column data ledger** with
  provenance sub-flag; **experiment** (single cheapest discriminating experiment,
  with feasibility floors - never presented as powered thresholds: ~175/arm for
  80% power at SMD ~0.3, two-sided 5%); **liability** (for sign-flip entries:
  P(bedside stage-misclassification) x wrong-stage harm, NOT the magnitude alone);
  **kill condition**; **protection status**; **provenance** (turns + article ids).

## 3. Standing interpretive rules

- **State-contingent signs.** Where an entry's sign flips with dopaminergic state
  (stable-blocked vs dopamine-replete/supersensitive windows), the ledger line is
  a TWO-STATE line. The dose-reduction state is where sign-flip liabilities land;
  testing there is registry-tractable only (clinically-ordered reductions,
  consent-in-advance, washout-before-window).
- **Stage hygiene.** "Tardive" does not certify drug clearance; the honest stage
  variable is exposure state. Withdrawal-emergent splits by a residual-occupancy
  third variable that has never been measured.
- **Channel/mixed responders.** States coexist in one patient; mixed responders
  are a pre-specified stratum classified by per-component dose-reduction sign,
  never pooled; the mixed-response ratio is a readout, not noise.
- **Pooled-class ratings banned.** "5-HT2 antagonist"-style pooling across
  receptor subtypes is prohibited (the 2A/2C collapse is the canonical failure).
- **Disease-modification filter.** Benefit outlasting the candidate's own
  clearance (washout-sustained design) is the only on-register design that can
  certify a maintenance-state change; washout is a loaded maneuver (readouts
  interpreted against known washout dynamics).
- **No silent collapse.** Every reduction (dimension-to-bin, class-to-agent,
  episode-to-state) is a recorded, auditable decision; instrument-clothing on
  unvalidated challenges is banned (the depleter trinary and reinstatement
  bifurcation are untested hypotheses, not diagnostics).
- **Measurement honesty.** The single shared infrastructure asset is a validated
  dual-readout (objective restlessness + subjective aversion) akathisia model;
  until it exists, every entry's proxy ceiling is Moderate at best.
