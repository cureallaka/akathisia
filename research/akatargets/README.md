# AKATARGETS — Akathisia Mechanistic-Target Hierarchy Program

**Status: v3 complete (2026-11-28).** Three swarm sprints, 5 OE Snow/Sackett adjudications, 30+ verification agents. Every claim in the final document is either carried from the two prior OE chats, sourced in the community corpus, or PubMed-verified in-session.

---

## What this program produced

**The deliverable:** `02-hierarchy-v3.md` — the final consolidated hierarchy. Start there. Earlier versions (`02-hierarchy-v1.md`, `02-hierarchy-v2.md`) are retained for the change trail.

**The headline result:** after screening ~50 candidate targets through four exclusion filters (F1 side-effect liability · F2 evidentiary caveats · F3 phenotype trade-offs/direction conflicts · F4 direction-unstable allostery), **no candidate passes all four filters today.** The Tier-1 tier is therefore published as **conditionally occupied** — five slots, each one pre-registered experiment from clean status:

1. **5-HT2A inverse agonism** (pimavanserin-class) — the clinical anchor (class SMD −1.07); retained by clinical proximity, not mechanistic completeness. The "pure 2A" framing is retired (pimavanserin's 2C arm is label-real).
2. **α1B ICL3–Gq/11 interface decoupler** — the adrenergic-amplifier interface; a receptor-directed decoy (not global Gq inhibition). Selectivity counter-screen is the cheapest prior gate.
3. **Arrestin/desensitization-recycling restoration (GRK6/ARRB2)** — RE-LABELED in v3 after the sign-error adjudication; RESOLVED by the dedicated sign adjudication (`05-grk6-sign-adjudication.md`): GRK6 restrains proximal D2 coupling (GRK6 loss → enhanced coupling, Gainetdinov 2003), so acute overexpression reduces D2–Gi output; the recycling-restoration interpretation is the only viable path and requires the specified paired current-recovery/recycling experiment (no such striatal current measurement exists anywhere); UNC9994 is NOT a clean arrestin-only probe (81.6–98% of dopamine's Gi/o efficacy in independent assays, no operational bias).
4. **D2–GluN2B interface (tool-first)** — the generator-axis adjudication target; carries the acute-state occlusion question.
5. **nNOS–CAPON uncoupling** — the amplifier-affective add-on; carries a construct-specific cognitive-liability caveat and a prodrug-metabolite assay as its first datum.

**Blacklist: 41 entries**, each with the specific filter that killed it and citations (`cards/P3b-blacklist-v2.md` + v2/v3 §5). Notable kills: the entire A2A axis (direction conflict between subtypes + heteromer negative cooperativity), global Gq/p38/NMDAR, D2 blockade, VMAT2, anticholinergics, 5-HT2A PAMs, AC5-via-vidarabine, heteromer-disrupting peptides, trace lithium, high-dose mirtazapine forcing, GME (10³ exposure gap), and more.

**The central structural finding (direction bifurcation):** "the iMSN/D2 system" is not one target — acute D2-blockade (iMSN over-drive), chronic/tardive (dorsal iMSN activation reduced), and withdrawal (accumbens-core D2-MSN hyperexcitability) carry OPPOSITE activity signs. Any single-drug-for-all-subtypes claim is foreclosed at current evidence; every target is annotated subtype × region × direction. (Caveat added in v3: the bifurcation is proxy-level until the same-instrument longitudinal actometry contrast runs.)

**The second central finding (LC falsification):** mirtazapine raises LC firing yet relieves akathisia — any strategy premised on lowering norepinephrine output is dead; amplifier entries must act postsynaptically.

**The third central finding (maintenance mechanism):** the supersensitivity state is LOSS of D2→Gi function with CP-AMPAR recruitment — NOT receptor upregulation (Kruyer 2021; D2-high story dead).

---

## The experiment ladder (cheapest-first)

0. **Gate-0** — Teicher activation-WITHOUT-ambulation validation of the haloperidol-DSP rat (with the human keystone test: does a non-ambulatory actometric signature discriminate BARS-positive patients?).
0h. **Human low-burden ladder** (`cards/W3-human-ladder.md`) — the 12-week within-person dissociation protocol a patient community can run observation-only (urge/terror/autonomic/movement/sleep layers + passive-motion probe + CARE-lite case-report format). Hypothesis-grade instrument, never a gate.
1. nNOS–CAPON coupling-PLA state-change + orthogonal perturbation (G5 spec).
2. SEA test — α1B interface state-change (G2 spec; selectivity counter-screen first).
3. D2–GluN2B haloperidol-state study (G4 spec; occlusion factorial).
4. Three-arm persistence rescue under Gate-0 (G3 spec; GRK6 sign-adjudication first).
5. **G1 RCT** — pimavanserin 34 mg three-arm add-on with mirtazapine-15 comparator; the program's only human-contingent gate; runs in parallel from day 0.

All five gate specs (G1–G5) are execution-ready pre-registerable protocols in `cards/`.

---

## Honest state (do not oversell)

- No validated akathisia rodent model exists; every rodent endpoint is a proxy until Gate-0 passes.
- Cross-sensitization is not akathisia; the strongest causal rescue on record used the wrong phenotype.
- The generator and persistence axes have **zero human pharmacology**; the withdrawal subtype has **zero controlled treatment evidence of any kind** (OE-2).
- The subjective-urge layer is not covered by the five targets — three candidate accounts exist (sensory–action integration/passive-motion relief; SCAN–AMN network; MOR-striatal neurons + serum iron SMD −0.55) and none is proven.
- Every Tier-1C occupant is one failed gate from demotion. The blacklist is as much a deliverable as the tier.

---

## File map

| File | Content |
|---|---|
| `02-hierarchy-v3.md` | FINAL hierarchy (start here) |
| `02-hierarchy-v2.md`, `02-hierarchy-v1.md` | change trail |
| `00-context-and-brief.md` | program rules, filters, disease model, corpus summary |
| `01-evidence-snapshot.md`, `03-inputs-collected.md`, `04-sprint3-oe.md`, `05-grk6-sign-adjudication.md` | evidence inputs by sprint |
| `02-problem-tree.md` | the scaffold the swarm executed |
| `cards/` | 30+ drill/audit/verification/protocol cards (P1a–P3c, G1–G5, N1–N3, V1–V2, W1–W4, A2–A3) |
| `oe-transcripts/` | **verbatim OE archive**: all 12 program-relevant threads with full reference lists (INDEX.md) |
| `90-`/`91-`/`92-blind-replication-*.md` | the blinded Opus 5.5 replication: sealed rubric, R3 scorecard, final convergence report |

*Agent-Model: z-ai/glm-5.3-flash · Handoff: akatargets program, sprints 1–3 close-out*
