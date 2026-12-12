# B32 independent first-pass review and reconciliation notes

## Saved outputs and validation

- Draft: `drafts/B32.json`.
- Immutable-hash materialized original review: `reviews/B32.json`.
- Materializer succeeded: 3 assigned records, 52 explicit item decisions, all source/graph bytes matched prereview hashes and every quote passed normalized-whitespace substring checking. No original review has been overwritten.
- Additional read-only audit: required claim fields, phenotype/relation/domain/kind enums, citation-index bounds, and state/kind/phenotype combinations passed with zero errors.
- Counts: ipam 13 items / 17 claims / 0 empty decisions; ma5 22 / 18 / 4; motsc 17 / 20 / 1. Total 52 items / 55 claims / 5 explicit substantive exclusions.
- Claim kinds: 16 mechanism, 12 unassessed, 22 context, 4 other-phenotype benefit, 1 other-phenotype/other-agent harm. Zero eligible observed human-akathisia or animal-akathisia-like benefit/harm/tolerability-null claims.
- Structured note counts: omissions 9, duplicate/overlap notes 14, cautions 14, disagreements 11. These are note entries, not omitted source items or independent studies.

## Actual reading scope

Read CONTRACT.md all133 lines and REVIEWER-INSTRUCTIONS.md all29. Read every line of reading/ipam.md (1160), reading/ma5.md (1059), reading/motsc.md (1294): 3513 assigned reading lines total. This includes complete raw non-item fields, all52 items, both graphs for each record (6 complete graph reconstructions), all unchanged $graph1 and $rawRecord references, graph overflow/quantitation/conditions/warnings/revisions/verdicts/search negatives/reconciliations, complete citation dictionaries and historical selections. No capped-output gaps, no unread assigned lines, no duplicated or omitted item decisions. This is one independent first pass, not a claim of dual item review or independent primary-paper verification.

## Scientific amendments for the parent's reconciliation ledger

The original materialized file is preserved as required. A final semantic self-audit identified three dimension refinements that should be applied openly in the parent's reconciled overlay, not by silently rewriting reviews/B32.json:

1. `ma5/inv/1`, only claim: prefer `relation: background` rather than saved `opposite`. The tested haloperidol complex-I toxicology is functionally opposed to ATP rescue, but MA-5 binds MIC60 and increases ATP independently of ETC I-IV; this is not an opposite ligand at the same target. The saved reason/context already explains this limitation.
2. `ma5/inv/2`, only claim: likewise prefer `relation: background` rather than saved `opposite`; keep `domain: assay`. Human-brain-cortex neuroleptic complex-I inhibition is ex-vivo background, not a clinically exposed population or an opposite MIC60 ligand.
3. `motsc/mech/2`, metformin/AMPK harm claim (third claim): prefer `domain: unspecified` rather than saved `animal`. The source says 6-OHDA toxicity/models and supplies a review, but does not identify the species/preparation for that particular adverse precedent. The saved context acknowledges missing species detail; do not infer animal from grade or model wording. Its relation remains target, not opposite: metformin is another AMPK-activation precedent, not opposite AMPK direction.

These changes do not affect eligible akathisia support (still zero), quotes, item coverage, or source provenance. They tighten mechanistic provenance/domain rather than reclassify any clinical event. No new research is needed to make them.

## Priority findings

- IPAM is the amide; IPA receptor/PPARalpha/AhR/PXR/HIF1alpha pharmacology is parent-acid precedent, not tested IPAM exposure. Hydrolysis and direct intact-amide receptor activity remain hypotheses. Ordinary AhR locomotion, PD neuroprotection and biochemical assays are not akathisia. FAERS nonappearance is unassessed, not a safety negative.
- MA-5 catalog S-ethyl ester is unverified; experiments use free-acid generally racemic MA-5. Raw no-motor/no-behavior statements are overbroad: complete graph2 includes MPTP mouse PD PMID36382486, C.elegans PD/DMD PMID36076995, VPA mouse behavior PMID37917568, ALS/Drosophila locomotion PMID42770300. These are actual non-akathisia endpoints. Sperm benefit at1nM and membrane/quality/ROS harm at10nM or>4h PMID40589524 coexist; neither is EPS.
- MOTS-c peptide is not native systemic exposure when engineered R13A/cell-penetrating analogues or central delivery were tested. Preserve VPA-rat social/repetitive benefit with anxiety/neocortical failures and unchanged BH4/BDNF PMID41706383; systemic-native Y-maze null; oral-native colitis inefficacy; nonsignificant lifespan; pain-model limited tolerance/no motor impairment (not akathisia safety). Human metabolic/OSA biomarkers have opposite directions and assay discordance.
- Stable study/overlap notes explicitly link repeated raw/graph representations, iron meta-analysis overlap across IPAM/MA-5, MA-5 null-ID and PMID31062359 same2019 neuronal study, MOTS-c repeated TD oxidative cohorts, and shared caudate NAA title/placeholder-like DOI. No bibliography bundle is advertised as an independent intervention count.

No original records, graphs, ratings-v2, snapshot, UI or builds were edited. No OpenEvidence, new literature requests, new research, subagents, or background jobs were used.
