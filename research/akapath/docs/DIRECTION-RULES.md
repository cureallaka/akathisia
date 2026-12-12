# DIRECTION RULES — D2 Partial Agonism, State-Gated

**Status: agent-generated direction rule (overnight-2-d2-direction-rule, revision 1).** This
document is additive corpus infrastructure, not treatment guidance — nothing here is a
recommendation to any person, and no score should be read as a reason to start, stop, or change
a medication. It is subordinate to [PHENOTYPES.md](PHENOTYPES.md) (the rating rubric, human-owned
and unmodified here) and implements [SCORING.md](SCORING.md)'s contract that agents never write
scores. The machine-readable instance of this rule is
`pathways/d2-partial-agonist-state-gated-direction-rule.json`.

---

## 1. The contradiction this rule resolves

The corpus's own reviewer flagged the D2 partial-agonism lever as the highest-severity
contradiction in the corpus:

- `d2-partial-agonism-low-efficacy` frames the class **amelioratively** — it "eases
  indirect-pathway overdrive without adding a second complete blockade" — and rates it
  `A+2 T+2 W+2 C+1`.
- `d2-partial-agonist-emergent-akathisia` frames the same class **causatively** — aripiprazole-class
  agents "produce akathisia at rates comparable to full antagonists" — and rates it
  `A−3 T−1 W−1 C+0`.
- `receptor-reserve-amplified-partial-agonist-efficacy` proves the sign inversion is *mechanistic*,
  not a scoring accident: in supersensitive (upregulated, high-reserve) D2 states the same ligand
  that is functionally antagonistic at naive receptor density behaves as a near-full agonist.

`state-gated-direction-selection-family-rule` already states the governance consequence: **a
receptor lever whose two poles have opposite signs across D2-occupancy states must be rated
per-pole and routed by assigned state, and a straight single-direction record that omits the
gating is invalid for cross-phenotype use.** The D2 partial agonist is exactly such a lever, and
until now it had no direction-selection record — unlike A2A
(`a2a-direction-selection-by-d2-occupancy-state`) and 5-HT2C
(`htr2c-direction-selection-by-d2-occupancy-state`). This document and its pathway record are
that missing instance.

---

## 2. The rule

**The lever.** One ligand action, fixed: high-affinity D2 occupancy by a ligand whose intrinsic
efficacy sits below dopamine's (roughly 20–30% of it for aripiprazole, lower for brexpiprazole).
Because the action is fixed and the corpus rates it both ways, **the sign is a property of the
state the ligand lands in, not of the drug class**. The lever has three state-dependent
expressions plus a removal transient. Each is a separate scoring unit.

**Regime I — blockade-dominated (anti-akathisic: the substitution pole).**
State: a full D2 antagonist is on board (or its occupancy is still decaying), receptor density is
naive. The reference point for net signalling is the blocked zero. The partial agonist's
occupancy floor sits **above** that zero: D2-mediated inhibition of indirect-pathway MSNs is
partially restored, mesocortical/mesolimbic loops retain partial signalling. The ligand is a
*functional agonist relative to blockade*. Routed sign: **anti-akathisic, modest, and only as a
substitution** — stacking it on a full antagonist, or escalating its dose, re-creates the harm by
raising occupancy without changing the reference.

**Regime II — unblocked, dopamine-toned, naive density (pro-akathisic: the emergence pole).**
State: no significant competing blockade; ambient dopamine tone — including its phasic component
— defines the reference. The same occupancy floor now sits **below** ambient tone: net D2
signalling falls, reproducing the full blockade cascade (dorsal indirect-pathway overdrive;
ventral/mesocortical functional deficiency where the shortfall bites hardest), deepened by
presynaptic D2S autoreceptor agonism suppressing firing and TH activity. The ligand is a
*functional antagonist relative to dopamine*. Routed sign: **pro-akathisic** — the
treatment-emergent akathisia mechanism, characteristically titration-slope-locked and
subjective-heavy. **Regimes I and II are the same ligand action with opposite signs; the
discriminating variable is the competing-blockade ledger.**

**Regime III — supersensitivity-dominated (the near-full-agonist pole; split B1/B2).**
State: chronic antagonist exposure has upregulated receptor density and coupling reserve. By the
operational model, the amplifier converts the ligand's fixed intrinsic efficacy into apparent
efficacy approaching full-agonist equivalence. Route by where amplified drive sits relative to
endogenous dopamine's effect on the sensitised population:

- **B1 — amplified drive ≤ endogenous effect:** the constant near-maximal partial drive *caps the
  peaks* of the supersensitive signal. Routed sign: anti-akathisic **but masking only** — relief
  is re-occupancy of the supersensitive driver, caps at `+1` with `masking_only: true` per the
  rubric's re-occupation rule.
- **B2 — amplified drive > endogenous effect:** the amplified constant drive exceeds what
  endogenous dopamine was delivering: tonic overactivation. Routed sign: **pro-akathisic de novo**
  (emergent akathisia or dyskinesia in a patient maintained on a "better-tolerated" agent).

**Regime IV — removal (the clamp-removal transient).**
State: discontinuation or taper of the partial agonist itself. The occupancy floor decays along
the long elimination tail (aripiprazole ~75 h parent plus active metabolite; cariprazine a
multi-week tail), and endogenous dopamine transiently overshoots the set-point the receptors
calibrated to the clamp. Routed sign: **pro-akathisic transient**, the class's own
withdrawal-emergent restlessness generator (`d2-partial-agonist-clamp-removal-transient`), paced
by the occupancy tail rather than the stop date, and never an indication for re-escalation.

**Governance clause.** A straight single-direction D2-PA record that omits this gating is invalid
for cross-phenotype citation (`state-gated-direction-selection-family-rule`). The corpus's two
straight records are therefore **subordinate pole records, not rivals**: neither rating is the
lever's global sign.

---

## 3. Per-phenotype direction table

| Phenotype | Dominant state | Routed pole | Net direction for akathisia | Pole record carrying the rating |
|---|---|---|---|---|
| Acute — on / reducing a full antagonist, naive density | Regime I | Substitution (functional agonist vs blockade) | **Anti-akathisic**, modest, slope- and dose-limited | `d2-partial-agonism-low-efficacy` A+2 |
| Acute — de novo initiation, unblocked, dopamine-toned | Regime II | Emergence (functional antagonist vs tone) | **Pro-akathisic** | `d2-partial-agonist-emergent-akathisia` A−3 |
| Tardive — supersensitive, amplified drive ≤ endogenous effect | Regime III, B1 | Peak-buffering | **Anti-akathisic, MASKING ONLY (cap +1)** | `receptor-reserve-amplified-partial-agonist-efficacy` T+1 `masking_only` |
| Tardive — supersensitive, amplified drive > endogenous effect | Regime III, B2 | Tonic overdrive | **Pro-akathisic de novo** | `d2-partial-agonist-emergent-akathisia` T−1 (B2 arm) |
| Withdrawal — partial-agonist taper after long exposure | Regime IV | Removal transient | **Pro-akathisic transient**, tail-paced | `d2-partial-agonist-clamp-removal-transient` W+3 |
| Withdrawal — full-antagonist taper bridged by a partial agonist | Regime I → III descent | Bridge | **Anti-akathisic** as descent-smoothing; exit hazard routed by Regime IV | `d2-partial-agonism-low-efficacy` W+2 |
| Chronic — mixed, often subjective-dominant | Regime III ± compartment split | B1 masking or B2 overshoot | **Masking flag; B2 hazard**; subjective-dominant cases not addressable by occupancy at all | `d2-partial-agonism-low-efficacy` C+1 `masking_only`; `receptor-reserve-amplified-partial-agonist-efficacy` C+1 |

---

## 4. State variables that route pole selection (observables)

1. **Competing D2 blockade load** (the ledger: current agents, dose, affinity, estimated
   occupancy, time-since-change, cross-taper phase). Selects Regime I versus Regime II — the
   acute sign flip.
2. **Supersensitivity / receptor reserve** (cumulative antagonist exposure history, washout
   interval since last high-affinity D2 exposure, tardive and dyskinesia signs, striatal D2
   BPND by PET where feasible, prolactin-suppression magnitude at fixed partial-agonist dose).
   Selects naive-density regimes versus Regime III, and B1 versus B2 within it.
3. **Presynaptic dopamine supply** (VMAT2 co-exposure, TH/synthesis capacity, iron status).
   Competition removal shifts net signalling toward the ligand's intrinsic efficacy
   (`depletion-partial-agonist-occupancy-interaction`): it deepens the Regime-II antagonist
   expression and moves the B1/B2 boundary toward B1 dampening in supersensitive states, with
   an undershoot (parkinsonism/apathy) cost when the floor is crossed.
4. **A2A tone** (allosterically suppresses D2 partial-agonist efficacy at constant occupancy —
   `a2a-tone-suppression-of-d2-partial-agonist-efficacy`): high A2A tone deepens the Regime-II
   expression; A2A relief amplifies efficacy toward the B2 pole. Its own helpful direction is
   state-gated by the same family rule.
5. **Exposure phase** (titration slope, steady state, occupancy-tail position). Emergence in
   Regime II tracks the plasma-level slope; the Regime-IV transient tracks the occupancy tail,
   not the stop date.
6. **Compartment** (dorsal motor versus ventral subjective; D3-preferring upregulation engages
   the ventral compartment preferentially). The second axis required in chronic and
   subjective-dominant states, inherited from `d2-compartment-attribution-family-rule`.

---

## 5. What changes for the corpus's existing D2-PA records

All edits are additive; no rating or rationale is deleted — superseded ratings say so explicitly.

- **`d2-partial-agonism-low-efficacy`** — tardive re-rated `+2 → +1` with `masking_only: true`
  (superseding rationale names this rule and the B1 pole; the prior renormalisation argument is
  retained as the open restorative hypothesis and as the caveat, resolving the record's
  outstanding reviewer contradiction). All four rationales now carry pole-routing clauses.
  `downstream_of` edge added to the rule record. Ratings for acute, withdrawal, chronic stand as
  Regime-I / bridge / B1-pole ratings.
- **`d2-partial-agonist-emergent-akathisia`** — ratings stand as pole ratings: `A−3` is Regime II,
  `T−1` is the B2 arm (the B1 arm lives in the reserve record), `W−1` is the Regime-IV handover.
  Routing clauses and a B2-arm caveat added; `downstream_of` edge added. The
  highest-severity contradiction with the low-efficacy record is resolved **by subordination**
  (both are poles of one state-gated lever), not by re-rating either side to match the other.
- **`receptor-reserve-amplified-partial-agonist-efficacy`** — stands unchanged as the B-regime
  amplifier record (its `T+1 masking_only` already encodes the cap); wired to the rule as the
  mechanism the B-pole assignment consumes.
- **`a2a-tone-suppression-of-d2-partial-agonist-efficacy`** — stands unchanged; annotated as the
  rule's A2A-tone input (already state-conditional).
- **`depletion-partial-agonist-occupancy-interaction`** — stands unchanged; annotated as the
  rule's supply-side input (competition removal moves the B1/B2 boundary).
- **`htr2a-antagonism-under-d2-partial-agonist-clamp`** — stands unchanged; this rule supplies
  the state assignment its tardive rationale explicitly said was missing (the clamp compresses
  magnitude, not sign; the tardive sign follows B1/B2 routing).
- **`d2-partial-agonist-clamp-removal-transient`** — stands unchanged; this record *is* Regime IV.
- **`state-gated-direction-selection-family-rule`** — read-only reference; a review note points
  at this instance. Its open 5-HT2A and 5-HT1B contradictions are separate and remain.

---

## 6. Falsifiable predictions

1. **Competing-blockade crossover.** At matched dose and occupancy, partial-agonist initiation
   produces more emergent akathisia in currently unblocked, dopamine-toned patients than in
   patients carrying residual full-antagonist blockade (a cross-taper order effect in switch
   cohorts). The acute sign flips with the competing-blockade ledger, not with dose.
2. **One readout separates the two failure modes.** At fixed partial-agonist dose, large
   prolactin-suppression magnitude (high apparent efficacy) identifies the B2/overshoot group
   (emergent akathisia with dyskinesia co-occurrence); small suppression identifies the
   Regime-II functional-antagonist group (titration-locked, subjective-heavy emergence). If the
   two failure modes are not separable by an apparent-efficacy readout, the B1/B2 split is wrong.
3. **Competition-removal signature.** Adding a VMAT2 inhibitor to stable partial-agonist
   maintenance attenuates B2-pole events (peak-buffering consolidates) while raising
   parkinsonian/undershoot events, because net signalling converges on intrinsic efficacy.
4. **Corpus-level.** Records re-rated under this rule show fewer cross-phenotype sign
   contradictions than their ungated versions, instantiating the family rule's prediction for
   the D2-PA family.

---

## 7. Cross-references

Governance: `state-gated-direction-selection-family-rule` (family rule; this is its D2-PA
instance), `d2-compartment-attribution-family-rule` (second axis).
Mechanism of the inversion: `receptor-reserve-amplified-partial-agonist-efficacy`.
Pole records: `d2-partial-agonism-low-efficacy` (Regime I / bridge / B1),
`d2-partial-agonist-emergent-akathisia` (Regime II / B2),
`d2-partial-agonist-clamp-removal-transient` (Regime IV).
Modulating inputs: `a2a-tone-suppression-of-d2-partial-agonist-efficacy`,
`depletion-partial-agonist-occupancy-interaction`,
`htr2a-antagonism-under-d2-partial-agonist-clamp`,
`postsynaptic-d2-supersensitivity-tardive`, `long-half-life-occupancy-tail`.
Parallel instances of the family rule: `a2a-direction-selection-by-d2-occupancy-state`,
`htr2c-direction-selection-by-d2-occupancy-state`.
