# Problem Tree — the scaffold the swarm works (v1, 2026-11-28)

ROOT GOAL: A clean, hyper-selective target hierarchy for drug-induced akathisia's neural components.
Deliverable per sprint: Tier-1 (≤5, filter-clean) · Tier-2 (conditional, named caveats) · Blacklist (filter-killed, with reason) · direction matrix (subtype × target) · discriminating-experiment ladder.

## P1 — STATE MODEL (what is abnormal, where, which direction, in which subtype)
- **P1a** Consolidate the three striatal states: acute D2-blockade (iMSN over-drive/catalepsy axis), chronic/tardive (dorsal iMSN activation reduced — Nagaoka 2023), withdrawal/persistent (accumbens-core D2-MSN hyperexcitability — Kruyer 2021) + the shell adrenergic amplifier (Loonen–Stahl). One card each with the primary measurement per state.
- **P1b** Direction matrix: every candidate target × {acute, tardive, withdrawal} × {direction of change, direction of intervention} — flag every entry whose intervention direction is subtype-ambiguous (these are F3-flagged by definition).

## P2 — TARGET DRILLS (each produces a "surpass card": interface/residue map → tools → agent candidates → the ONE discriminating experiment → F1–F4 audit → what would surpass it)
- **P2a** α1B ICL3 (Lys240–His252, Arg254, Leu151)–Gq/11 coupling decoupler — the α1 program's molecular core.
- **P2b** D2–GluN2B complex — accumbal thalamic-input aversive branch; state-dependence during actual haloperidol exposure; LID-plasticity trade-off test design.
- **P2c** TRPV1/AM404 → ventral-striatal iMSN restoration node (acetaminophen direction; Nagaoka 2021/2023) — translation limits of AM404 formation, TRPV1 cell-type selectivity, surrogate activators.
- **P2d** M1–Gq→PLCβ1b(–Shank3) cholinergic-support decoupler — resolves the biperiden paradox (best SMD −1.01, worst filter class); the PLCβ1b–Shank3 peptide is the precedent-shaped tool.
- **P2e** 5-HT2A class pharmacology — best class estimate (−1.07); the pimavanserin-class inverse-agonist question; striatal 5-HT2A localization (ChIs, glutamate terminals); why PSD95-scaffold rejection ≠ class rejection.
- **P2f** nNOS–CAPON/NOS1AP amplifier — affective-burden axis; cognitive-mitigation design.
- **P2g** Persistence/kinase nodes — Kruyer machinery (CP-AMPAR exchange, impaired D2-Gi, astrocytic restoration), D2R supersensitization machinery, any kinase/RGS/epigenetic node with demonstrated state change (feeds from Snow ask A + kinase-hunt subagent).
- **P2h** Natural-product leads — geissoschizine methyl ether translational path; B6 mechanism-of-action identification; conantokin-GluN2B delivery problem.

## P3 — AUDITS (run after all drills)
- **P3a** F1–F4 re-audit of every nomination surfaced by P2 (independent auditor; kill anything that trips a filter).
- **P3b** Blacklist v2 — merge the blacklist-auditor subagent's output with P3a kills.
- **P3c** Surpass hunt — search for the NEXT highest target complex not yet nominated (e.g., CP-AMPAR trafficking in D2-MSNs, mGlu5, HCN, GIRK/Kir3 phosphorylation, cholinergic interneuron A2A, astrocytic α1A, 5-HT2C agonism, σ1R, iron/hepcidin? — only if state-dependent evidence exists).

## P4 — SYNTHESIS (one agent, reads everything)
Rank → Tier-1/Tier-2/blacklist hierarchy with direction matrix and experiment ladder → `02-hierarchy-v1.md`.

## Iteration rule (the "surpass" loop)
After each sprint: the top-ranked Tier-1 entry is drilled one level deeper in the next sprint (interface → molecule → assay → kill-test), and P3c's new nominations enter the drill pool. A target leaves Tier-1 the moment any filter is tripped by new evidence.
