# B10 independent first-pass completion and reconciliation notes

## Saved deliverables and validation

- Draft: `rank/repass-v3-20261015/drafts/B10.json`.
- Immutable first materialization: `rank/repass-v3-20261015/reviews/B10.json`.
- This supplement: `rank/repass-v3-20261015/reviews/B10-notes.md`.
- Ran from `vendor-analysis/pathways`: `node tools/materialize-rank-v3-review.mjs rank/repass-v3-20261015/drafts/B10.json B10`.
- Helper passed on first attempt and saved 3 records / 61 explicit item decisions; attached immutable prereview record/item hashes. No original inputs, graphs, historical ratings, snapshot, implementation or UI were edited. No new literature/OpenEvidence requests, build or browser work performed.

| Record | Items reviewed | Authored claims | Claims-empty items with explicit disposition | Eligible observed akathisia / named animal akathisia-like claims |
|---|---:|---:|---|---:|
| cgl | 20 | 37 | none | 0 |
| vip | 22 | 33 | inv/2: non-VIP TD neurochemistry/peptide-review omission | 0 |
| semax | 19 | 31 | inv/3: raw verification limitation vs graph-only PD assertions | 0 |
| **Total** | **61** | **101** | **2, neither unreviewed** | **0** |

The review has 19 omission/misreading notes, 20 duplicate/overlap notes, 17 cautions and 13 disagreements. These are narrative-note counts, not counts of omitted source decisions or independent studies. Every assigned item has exactly one decision. All state arrays are empty because there is no eligible observed akathisia result; non-akathisia outcomes and mechanism/unassessed/context/efficacy-null claims are deliberately not assigned akathisia states. Zero eligible support means unknown, not safety or absence of risk.

Claim-kind totals: cgl benefit 8, harm 2, efficacy_null 7, mechanism 16, context 1, unassessed 3; vip benefit 3, mechanism 10, context 14, unassessed 6; semax benefit 2, mechanism 13, context 10, unassessed 6. None of the benefit/harm/efficacy-null outcomes is an eligible akathisia observation.

## Complete-reading audit

Read all of CONTRACT.md (133 lines) and REVIEWER-INSTRUCTIONS.md (29 lines), then every line of the complete lossless packets:

- cgl: lines 1–784 inclusive.
- vip: lines 1–1349 inclusive.
- semax: lines 1–1021 inclusive.

Total assigned packet lines: 3154. All chunk responses were continued at the actual next line. This includes all raw source and non-item fields, every sourceitem, both full graph versions per record (6 graphs total), every `$graph1` reference to already-read content, `$rawRecord` reference, complete dictionaries, overflow, revisions, pass2 audit/verdict/search-negative/reconciliation material, and historical selections. This is one independent first pass; no claim of independently retrieving the underlying papers or dual review.

## Main omissions and disagreements

1. **CLG:** Historical acute beta-binding/hypomotility inference and tardive D2 supersensitivity/stereotypy/climbing/VCM/MIF dyskinesia selections are not observed akathisia. Preserve beneficial regimens, high-dose/daily failures, single-dose striatal sensitization versus hypothalamic subsensitivity, denervation-model failure and human/marmoset MIF efficacy-null counter-evidence. PLG tolerance-to-catalepsy blockade is not demonstrated catalepsy relief. No CLG or MIF akathisia endpoint was studied.
2. **VIP:** Rat hypermotility is not an explicitly named akathisia-like endpoint or proof of anti-akathisia benefit. Native VIP PD models and separate selective-agonist neuroprotection are not drug-induced parkinsonism/akathisia; LID cAMP/PKA convergence is inference only. Endogenous VIP CSF/serum comparisons are biomarkers, not exposed-drug tolerability results. VIP-expressing interneuron manipulations are not VIP-ligand interventions.
3. **Semax:** Anti-inflammatory overlap, trophic/BDNF/TrkB, MMP9 and monoamines remain mechanisms, not akathisia efficacy. Retain no dopamine change alone versus amphetamine potentiation, and low-BDNF TD rationale versus opposing excessive-TrkB/stereotypy rationale. The latter clause, high-ferritin TD clause and Semax MMP9 lowering have incomplete raw citation allocation and are explicitly flagged.
4. **Semax raw/graph discrepancy:** inv/3 says no primary Semax PD/MPTP source retrieved, but graph2 p22 supplies PMID:28702721, PMID:15341218 and PMID:12587264 with rodent PD-model assertions. Retain these as banked graph-only non-akathisia findings; no primary verification or invented raw key. Graph2 p7 (PMID:34201112) also updates the first-graph/copy-forward no-direct-CREB warning, only for measured active CREB after ischemia.
5. **Shared receptor warnings are never observed drug events.** Graph Semax overstimulation/stereotypy and CLG dyskinesia-liability nodes are inferred, not AE reports. Semax 'no side effects', missing case reports or VIP gene/peptide omissions are unassessed, not tolerability_null.
6. **Provenance convention requiring family standardization:** I used class for structurally related scaffold-parent MIF-1/PLG or ACTH/Org2766 precedents, not component, because they are separate peptide experiments rather than constituents/metabolites of the row compound. The contract's broad parent/component wording could choose component instead. Tested subjects remain explicit and all such outcomes here are non-akathisia, so this cannot change eligible counts.

## Conservative study-identity reconciliation

The review retains stable exact PMID/DOI labels for identified experiments and explicitly named pooled-family labels where the raw paragraph does not allocate endpoints by paper. **A pooled family label is not a new study, nor proof that the cited publications share a cohort.** Repeated representations must be linked through the citation identities below before any future non-akathisia count. Relevant unresolved bundle/single-paper overlaps are explicitly disclosed rather than represented as independent replication:

- **CLG haloperidol supersensitivity family:** PMID:8115415, 7443732 and 6145116 recur across tardive/0, mech/0, mech/1, bio/0 and inv/0. The shared family label is conservative because endpoint-to-paper allocation is incomplete. Climbing PMID:2274115 also appears in mech/1/inv/1/graph p9; radio-frequency stereotypy PMID:3809231 is separately identified. PMID:6231532 is the same regional experiment across tardive/1, mech/3, bio/1 and e12/e13. PMID:1653844 (mech/4,bio/2) and 6146157 (mech/5,bio/3) must not multiply. Human MIF positive review1979968 may overlap primary human PD trials later discussed by DOI:10.1002/mds.21344; primary cohort identities unresolved.
- **VIP native-PD family:** mech/4's native VIP PMID:12626429 is represented again inside inv/3's native-VIP series label together with PMID:22544516. Link the repeated12626429 representation, do not count the series label as a third experiment. The separate selective-agonist family26674871/31619964 recurs in mech/4/inv/3; per-agent motor/histology allocation is unresolved. Endogenous CSF6473166 repeats in bio/0,human/0,inv/1; serum34566619 repeats in bio/1,human/1,inv/3. TD neurochemistry2466490/6085032/6200172 and general biomarker review42349828 are background, not VIP studies.
- **Semax BDNF/TD family:** mech/2's background PMID:15722005 is repeated inside bio/1 and inv/1's pooled BDNF-TD family with PMID:24994553 (also tardive/0). Link15722005 representations rather than counting a single-PMID claim plus its bundle as independent. Actual Semax trophic papers16996037/16635254 are distinct from those human observational papers. Monoamine16362768 and the more specific amphetamine15188751 may be summary/primary repetitions, not established independent replication. MMP9 schizophrenia33491066 repeats across mech/3,bio/3 and is distinct from Semax ischemia34201112 (graph p4–p7, one study with multiple endpoints).
- **Cross-record background:** VIP and Semax both cite42349828; Semax iron meta-analysis32444336 may include12650948/10760378 and may overlap the later42349828 review. Meta-analysis plus component papers and cross-row totals are never independent-study counts.
- **Graph-only repeats:** VIP TESICO37348524 supplies multiple efficacy/safety endpoints, not multiple studies. Semax p25/p26 both use MND18379501. Semax p22's MPTP15341218/12587264 overlap is unresolved without primary cohort review; the 6-OHDA28702721 paper includes Semax and Selank, so actual treatment arms must remain distinct in any future primary verification.

No unresolved overlap above affects the current eligible-akathisia count (zero for all three), but it remains important for honest record-detail presentation and later reconciliation.
