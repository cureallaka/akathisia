# B19 completion and reconciliation notes

Independent GPT-latest first-pass review of **idra, pira, pram**. Not dual review or clinical primary verification.

## Saved outputs and coverage

- Manual draft: `<work>\<archive>\vendor-analysis\pathways\rank\repass-v3-20261015\drafts\B19.json`
- Materialized immutable first-pass review: `<work>\<archive>\vendor-analysis\pathways\rank\repass-v3-20261015\reviews\B19.json`
- Read CONTRACT.md 133/133 lines, REVIEWER-INSTRUCTIONS.md 29/29 lines, GRAPH-ADDENDUM.md 11/11 lines.
- Read every line of complete reading packets: idra 684/684; pira 1,412/1,412; pram 864/864; **2,960 packet lines**, including complete raw text, all six complete graph versions, all references/reconstructions, all overflow/revision/retraction/pass2 history, all three complete citation dictionaries and historical selections.
- idra: **20 raw item decisions, 13 claims**, 7 explicitly reasoned claim-empty decisions.
- pira: **24 raw item decisions, 32 raw claims**, 5 claim-empty decisions; **3 supplemental graph decisions, 3 claims**.
- pram: **25 raw item decisions, 27 claims**, 6 claim-empty decisions.
- Total: **69/69 raw item decisions**, **72 raw claims**, **3 graph item decisions / 3 graph claims**, **75 total claim representations**. These are representations, not independent study counts.
- Only specifically named akathisia claim representations: two graph representations of **one** piracetam human case, benefit, **timing unspecified**. No eligible raw-item akathisia observations in this batch. No explicitly akathisia-like animal model identified.

## Validation and unchanged inputs

Ran successfully from vendor-analysis/pathways:

`node tools/materialize-rank-v3-review.mjs rank/repass-v3-20261015/drafts/B19.json B19`

Result: saved reviews/B19.json, 3 records, 69 explicit raw item decisions. Updated helper validated all assigned records/items, raw and both graph immutable file hashes, exact raw/graph quote substrings, citation indices, graph-object hashes, claim enums and state-kind combinations before saving. No builder, UI, ratings-v2, source record, graph, snapshot or original citation/grade edits; no OE or new-literature request.

## Important omitted findings and disagreements

1. **Piracetam graph-only akathisia:** graphs2/nodes/pn_tx_akathisia and graphs2/edges/p46 assert single-case improvement, PMID:11270931 (2001). Both supplemental decisions share canonical `PMID:11270931|piracetam-TD-akathisia-case-2001`. The edge supplies oral exposure and antipsychotic-induced akathisia but no latency, dose, BARS, akathisia subtype or duration. Coexisting **tardive dyskinesia does not establish tardive akathisia**. Response is **BANKED GRAPH-ONLY**, not independently confirmed by abstract/fullpaper. Parent checked bibliographic identity only. Neither omission because raw says none nor primary-confirmed-response language is justified.
2. **Piracetam graph-only EPS trial:** graphs2/edges/p50, PMID:6128331 (1982), asserts benefit in a placebo-controlled crossover. It is **EPS unspecified**, not controlled akathisia efficacy. Graph prose claiming it upgrades the akathisia cluster above anecdote is rejected absent a supplied specific endpoint. This is a distinct study from the 2007 TD crossover.
3. **Piracetam actual failed efficacy:** PMID:17685739 (2007), n=40 full crossover positive TD/parkinsonism/CGI versus Cochrane first-phase n=35 null. Preserve both benefit and efficacy_null endpoints, same cohort; null efficacy is neither tolerability-null nor harm. Repeated across pira tardive/human/inventory and pram class sections; later NMA not assumed independent.
4. **Historical phenotype leakage:** pira rat haloperidol-catalepsy worsening (mech/1, inv/3), activation/restlessness (acute/1, human/3), TD, parkinsonism and OGD protection are not acute/tardive akathisia support. Class TD/parkinsonism/AIMS benefit in pram likewise is not tardive akathisia.
5. **IDRA-21 mechanisms:** AMPA/LID/TD aggravation is untested inference. Preserve potentially protective GluN2B branch; graph2 retracts graph1 NMDA enhancement, retaining directly measured **negative** NMDA/GluN2B modulation. No clinical akathisia or explicit akathisia-like animal observation. PF-4778574 tremor and cyclothiazide shakes/convulsant context are named **class** results, not IDRA-21 harm.
6. **Pramiracetam identity:** row is HCl; pivotal human studies parent/sulfate. Own clinical summaries are component/unassessed, not directly tested HCl targeted motor negatives. Piracetam is a structural **class** precedent, not a chemical parent/metabolite component of pramiracetam. Levetiracetam is another class member with distinct SV2A pharmacology.
7. **Pramiracetam mechanism overstatements:** raw AMPA engagement is weaker in both graphs (unproven class inference); MR/NR3C2 is permissive steroid dependency, not established direct agonism/binding. Graph2 p14 rat NOS activity/mRNA is genuinely parent-agent-specific, but clinical TD/akathisia direction remains untested/bidirectional. Graph2 p16 rat DA/HVA no-change is biomarker context, not motor safety. Raw mech/3 local citations name piracetam; pramiracetam-specific PMID:3035858 is supplied in the graph, so no misleading local citation was selected for that negative biomarker claim.
8. **No movement events reported** in pramiracetam cognition/PK study summaries, and absence from drug-causation lists, do not demonstrate targeted akathisia tolerability. Rat/primate markers and serum iron/ferritin/genetic associations are background, not racetam intervention outcomes.
9. **Comparator-sign wording disagreement:** the same 2007 TD trial appears with -0.2/deterioration language in pira and +0.2 in pram; conventions/source representations differ. Exact source quotes preserved without inventing a corrected magnitude.

## Duplicate clusters

- 2007 piracetam TD crossover and its Cochrane subset across pira tardive/0–1, human/0–1, inv/0–1; pram tardive/1–2, human/1, inv/1–2; graph p29/p9. Distinct TD, parkinsonism and global endpoints retained within one study identity.
- 2001 piracetam case graph node + p46 = one case. p29 repeats the same case for TD, a different endpoint in the same patient.
- 1981 piracetam catalepsy mech/1 + inv/3 + pram mech/3 = one known study; graph's 1979/1981 bibliography overlap not advertised as separate catalepsy experiments.
- 2008 levetiracetam TD parallel RCT human/2 + inv/1 in pram = one trial.
- PF-4778574 PMID:23899905 idra mech/4 + inv/1 + graph p11 = one motor safety study; cyclothiazide PMID:9423927 idra mech/5 + inv/2 = one study.
- Piracetam attempted-treatment review mentions are not response studies. Nootropic activation reviews overlap acute/human/class representations; post-stroke aphasia events are a separate population with unresolved individual-trial overlap.
- TD CSF PMID:9734544 and iron/genetic syntheses repeat across rows; no totals across rows imply independent evidence. Meta-analyses overlap included cohorts.

## Minor immutable-first-pass metadata correction for parent reconciliation

After materialization, read-only count inspection found an incidental numeric typo in **idra.graphReview.graphs**: it says **24 nodes/22 edges**; original graph1 actually has **21 main nodes/22 edges** and empty overflow. This is a narrative count typo only, not an unread-input gap or changed item/claim decision. Preserve original reviews/B19.json and correct that wording in the reconciled overlay/ledger; do not silently rewrite the independent original review. Full graph1 content was read in packet lines 121–326. All required coverage/counts above are correct.
