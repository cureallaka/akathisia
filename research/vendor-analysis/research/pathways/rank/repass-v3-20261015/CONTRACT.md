# Akathisia evidence contract v3 — full-corpus re-pass

Status: prereview contract, 2026-10-15. New derived overlay only. Banked records, graphs, citations, source grades and ratings-v2 remain unchanged. This is research evidence organization, not a clinical risk model, incidence estimate, treatment ranking or medical advice.

## Frozen inputs and coverage

- The handoff VERIFY.mjs and --live both passed: all 446 captured live files match the frozen snapshot. The snapshot is never edited.
- Before any project edits, all 446 files were copied and hash-verified to <work>/akathisia-backup-pre-repass-v3-20261015. Its BACKUP-MANIFEST.json records zero captured-input differences. The handoff is curated, not the complete website; unrelated extra live files are not captured drift.
- Review all 119 raw akathisia records and BOTH complete mechanism graph versions, not the old 775 selected references or graph briefs.
- Full source packets contain the complete raw JSON content, every source item with its immutable key/hash, complete graph content, and historical selections. Source strings are line-wrapped for reading, never excerpted.
- Each state finding and every mechanisms, biomarkers, human_reports and eps_inventory element needs an explicit decision, including exclusions, gaps and zero-evidence records. Open questions, summaries and graph content are reviewed as context; graph-only hypotheses must not become observed outcomes.
- Review manifests pin raw and graph bytes before reviewers start. Changed inputs require a new actual review, not a refreshed fingerprint.

## Reviewer output

Each assigned batch writes a NEW JSON file under reviews/ and an optional notes Markdown file. No implementation or source edits by reviewers. JSON root:

```
{
  "version": 3,
  "batch": "B01",
  "reviewerRoute": "openrouter/~openai/gpt-latest",
  "records": [{
    "id": "...",
    "inputSha256": "copy record manifest value",
    "items": [{
      "key": "acute/0",
      "sourceSha256": "copy item manifest value",
      "reason": "A specific full-text disposition, including omissions/mixed results",
      "claims": [{
        "quote": "short exact contiguous substring of this item's source text",
        "phenotype": "akathisia",
        "subject": "actual tested named ligand(s), not just current record",
        "relation": "direct",
        "domain": "human",
        "kind": "benefit",
        "states": ["acute"],
        "timingBasis": "specific source wording supporting this state; otherwise unspecified",
        "context": "population/species, co-medication, comparator, ascertainment and limits",
        "study": "stable bibliographic/cohort identity, reused across repeated representations",
        "citationIndices": [0]
      }]
    }],
    "graphReview": {"graphs": "full-content findings/cautions", "graphs2": "full-content findings/cautions"},
    "omissions": ["old selected evidence missed or misread; exact item keys"],
    "duplicates": ["repeated study/claim keys and rationale; overlap uncertainty"],
    "cautions": ["record-specific uncertainty/shared-target hypothesis, never an observed event"],
    "disagreements": ["historical rating or contract ambiguity to reconcile"]
  }]
}
```

Every item appears ONCE, in any order, with its exact key/hash. A reviewed item with no usable claim has claims:[] and a substantive reason, NOT a fabricated null. Split genuinely mixed paragraphs into separate qualified claims. Keep both observed benefit and harm/null/failed-endpoint contexts. Do not net them away. Do not list a single paragraph as one vague mixed-direction claim. Multiple item representations of the same claim are retained for traceability and clustered before counting.

### Source item keys and exact quote text

- acute/N, tardive/N, withdrawal/N, chronic_persistent/N: raw states[state].findings[N].
- mech/N: raw mechanisms[N]; bio/N: raw biomarkers[N]; human/N: raw human_reports[N]; inv/N: raw eps_inventory[N].
- N is zero-based.
- Packet manifest item text is the complete concatenation of raw substantive text fields, also supplied verbatim per item. quote must be an exact substring of this text (ordinary whitespace can be normalized only by a documented validator; do not paraphrase inside quote).
- Original source grade, inference flag, context, citations (including null IDs) and paths are carried from the source by the builder, not rewritten by a reviewer. A mixed paragraph's grade cannot upgrade its inferred clause or change species.
- citationIndices selects the relevant original citations, zero-based; empty if none. It does not mean the cited paper has been independently verified. Preserve all original citations in the source trace as well.

## Required dimensions (no implicit upgrades)

phenotype (one per atomic claim):
- akathisia: explicitly identified human akathisia/BARS or unambiguously described diagnosed akathisia.
- akathisia_like: explicitly identified animal model of akathisia-like behavior; not ordinary locomotion alone.
- dyskinesia; tardive_dyskinesia; parkinsonism_catalepsy; dystonia; tremor; restlessness_other; eps_unspecified; biomarker; receptor_signaling; other.

Restlessness, agitation, RLS, insomnia, stereotypy, hyperlocomotion, VCM, catalepsy, UPDRS/SAS, AIMS, biochemistry and receptor assays are not diagnosed human akathisia. Label the actual endpoint even if a banked section is titled acute akathisia. Do not relabel a dyskinesia observation to fit an akathisia state. A composite EPS null without an akathisia-specific result is eps_unspecified.

relation (relative to current row):
- direct: this named agent itself tested. A class row's member experiment is class, not direct. A mixture's component alone is component, not direct evidence for the mixture; a mixture tested as a mixture can be direct for the mixture.
- component: a named component/parent rather than the current compound/combination.
- class: another named agent/class-member precedent (retain its name).
- target: target/receptor result not tied to this agent.
- opposite: opposite ligand direction; not automatically evidence for the current agent.
- inferred: extrapolation or untested chain for the current agent.
- background: biomarker, general disease biology or context not establishing agent causation.

The record's name/full/compound can mix agent and class. State explicitly which meaning is being used; do not use this ambiguity to call class evidence direct. Shared-target warnings may be carried consistently in cautions but are NEVER copied as observed adverse events to every ligand.

domain: human | animal | assay | computational | unspecified.
Determine from actual population/experiment, NOT grade alone. Keep named species and cell/assay conditions in context. Mixed species/agents/outcomes require separate claims.

kind:
- benefit: actual measured symptom/model improvement (not a mechanism promising benefit).
- harm: actual measured/reported adverse outcome/association; keep causality limitations. A favorable adjective does not erase a comparator-relative increase.
- tolerability_null: explicitly assessed/reported negative or comparative safety endpoint in an exposed dataset, with ascertainment limitations. Non-significance is not equivalence. Events at placebo-level are not zero events. No dose-response is not no events. Use only the actual phenotype assessed.
- efficacy_null: therapeutic endpoint failed/no demonstrated symptom benefit. Not tolerability and not positive benefit.
- unassessed: no study, no published outcome, common/top-N AE list omission, not mentioned/highlighted, missing BARS result, or insufficient state follow-up. No numeric support.
- mechanism: receptor/circuit hypothesis or causal chain, including plausible drug-specific extrapolation. No numeric observed-outcome support.
- context: other relevant biology/limitations/opposite-ligand tensions that do not make an eligible observed claim for this row.

A safety report merely not listing akathisia or saying 'well tolerated' with no granular enumeration is unassessed, not a proven negative. An explicitly reported targeted negative or meaningful AE-surveillance negative may be tolerability_null, clearly qualified; reviewers must explain the ascertainment rather than automatically inheriting old classifications. Observed events without significant excess can coexist with comparative-null claims if both are actually supplied; not every event proves causal worsening.

## Timing and states

states is a nonempty subset of acute | tardive | withdrawal | chronic_persistent | unspecified for eligible akathisia or explicitly akathisia-like observations; use ["unspecified"] when source timing does not support a specific state. For other phenotypes/mechanisms/context use [] (their own duration still belongs in context). Never assign other motor outcomes to akathisia-state scores.

- acute: explicit acute/drug-induced-onset or short-latency akathisia/model induction linked to initiation/escalation, not 'under an acute section' alone.
- tardive: explicitly identified tardive akathisia or appropriately described delayed/paradoxical-dose-change pattern; TD/VCM alone is not tardive akathisia.
- withdrawal: akathisia emergence after reduction/stopping, usually within about two weeks; stopping a drug to resolve an AE is NOT withdrawal-emergent akathisia.
- chronic_persistent: documented akathisia lasting >3 months, on or off the causative drug. Chronic dosing, long trials, neuroplasticity or the word chronic in a model is insufficient.
- unspecified: akathisia observation/null with inadequate onset/duration information; do not silently put it in acute or persistent.

Source record evidence_status is preserved as historical epistemic context, NOT proof of named-agent, phenotype, timing or direction and NOT an automatic gate overriding reviewed claims. Specific reviewed observations determine eligibility consistently for benefit and harm. An old documented status can accompany no eligible human findings; an insufficient status can contain a valid sparse case report.

## Evidence units, overlap and scoring (new method)

No legacy weights, provenance multipliers, arbitrary ungraded weight 8, top-five cap, or all-direct asymmetry are carried into v3.

If numeric support is displayed, its unit is ONE deduplicated study/claim cluster per row, phenotype/domain/state/kind, with all source representations linked. It is derived evidence support/coverage, not incidence, probability, magnitude, certainty, independent-study count, treatment superiority, a safety verdict or a validated cross-compound comparison.

Only observed benefit/harm/tolerability_null for akathisia (human) or explicitly akathisia_like (animal) are eligible, with direct/component/class provenance. Human and animal are visibly separated by a domain filter (default human); direct-only default never inherits class outcomes. All-evidence view includes component/class claims with conspicuous tested-subject labels, not clinical transfer. target/opposite/inferred/background and assay/computational/unspecified domain do not score.

All/direct use identical cluster aggregation; direct is a true subset. Benefit, harm and tolerability counts are independent; conflicts are shown, never subtracted. Unspecified timing has its own tab and is not copied into four state tabs. Other phenotypes and mechanisms remain visible in record details/context lanes, not hidden or converted to akathisia support.

Review study identity using citations AND actual cohort/model/endpoint context. Label/trial/mechanism paraphrases are not independent. Meta-analyses overlapping their trials are conservatively clustered when identity is known; ambiguous overlap is flagged, not advertised as independent studies. A bibliography bundle is not automatically one new study. Different endpoints/context/benefit and harm remain distinct even within a cluster. Family reconciliation records canonical identity mappings and exclusions. Global audits show cross-record overlaps; count totals across rows cannot be interpreted as independent evidence.

Zero/dash ALWAYS means 'no eligible evidence scored in this view; unknown', never absence of real-world risk. Every one of 119 records remains discoverable, including zero-evidence records and evidence excluded by domain/provenance filters.

## Required reconciliation and acceptance

- Independent GPT-latest bounded first-pass reviewers, then cross-family/adversarial review and a written reconciliation ledger. Do not claim dual review of every item unless actually done.
- Review A2A/KW-6356/istradefylline phenotype, timing, mixed marmoset adjunct result, class provenance and overlapping label studies explicitly. Never copy class 200 into KW-6356.
- Separately verify accessible primary Bonaventura 2015 full text, tested ligands/conditions/endpoints and KW extrapolation; primary verification is NOT a silent banked-corpus edit. Mark abstract-only or inaccessible details unverified.
- Validation must reject missing/duplicate records or item decisions, stale raw/graph hashes, invalid references/quotes/enum/state combinations and unreviewed reconciliation inputs before writing data.
- Save new reviews and reconciled version separately; pin hashes of exactly accepted review files only after their actual reconciliation. Preserve old ratings-v2 and historical tests. Old 'risk unchanged' assertions are not v3 acceptance criteria.
- Semantic regressions for A2A and newly found failures; full source/record/driver/citation/cluster/maxima coverage; deterministic rebuild and fail-closed invalid-input tests.
- Rebuild and verify the actual served URL in installed Chrome/Edge, with all state/domain/provenance/axis combinations, empty/unknown cases, source details, other-phenotype and mechanism lanes and diagnostics.
- Final report: exact corpus/item/graph coverage, old selected vs newly reviewed/omitted findings, meaningful before/after differences, reviewer disagreements and resolutions, tests/browser results, accessible-primary limitations, and remaining corpus/model uncertainty.
