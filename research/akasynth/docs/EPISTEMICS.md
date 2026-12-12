# Epistemics

The load-bearing document: what may be claimed and on what basis. Adapted for akasynth from the
house vocabulary established in `aka/DISCOVERY_LAB.md`.

---

## 1. Two labels on every claim, never merged

**TIER** — strength of the *source*:

| Tier | Source class | Weight w(tier) |
|---|---|---|
| T1 | Systematic review / meta-analysis / network meta-analysis / Cochrane | 1.00 |
| T2 | Randomized controlled trial; controlled experimental challenge study | 0.70 |
| T3 | Open trial; case-control; cohort; PET/imagery case series with controls | 0.45 |
| T4 | Case report / case series; mechanistic animal or in-vitro study | 0.25 |
| T5 | Tertiary or editorial source (ADXS scrape); patent filings; unsourced expert opinion | 0.10 |

**EPISTEMIC** — distance from *data*:

| Label | Meaning | Multiplier m(epistemic) |
|---|---|---|
| OBSERVED | A result the source directly reports | 1.00 |
| INFERRED | An interpretation the source authors draw from their own data | 0.60 |
| SPECULATIVE | Conjecture — analogical imports, hypothesis nodes, model-level claims | 0.00 |
| PREDICTED | A falsifiable prediction this project stakes out for future adjudication | 0.00 |

Why two labels: the field contains **high-tier sources reporting low-certainty conclusions** —
a network meta-analysis that rates its own findings low-certainty is a strong source with a weak
conclusion. Collapsing that into one number misrepresents it in both directions.

**Weakest-link capping.** A derived claim is capped at the weakest edge in its derivation path.
Every model must expose its weakest load-bearing link as a first-class field, so that "which
link here is load-bearing and unproven?" is a queryable property, not a footnote.

**Grounding rule.** An edge must carry an evidence id that resolves (PMID via E-utilities, DOI
via Crossref, or a patent number). An edge with no resolvable identifier is `UNGROUNDED`, gets
weight 0 in every computation, and participates in nothing. Grounding verifies that the cited
paper exists and is roughly what it was claimed to be — **it does not verify that the paper says
what the claim says.** Say so wherever grounding is presented.

---

## 2. Tier x epistemic of the fixed inputs

- **ADXS scrape** (`adxs_clean.md`, `adxs_combined.md`): T5, single editorial voice, ADHD-framed,
  non-peer-reviewed, thesis ("ADHD is a chronic stress disorder") is a position, not consensus.
  Used for exactly two things: (1) mining its **cited primary sources** — the actual asset,
  resolved and verified, carrying their own weight; (2) **vocabulary** for decomposing
  akathisia's subjective axis, where clinical scales are weak. Never itself citable evidence.
  Importing ADHD constructs wholesale would smuggle in an ADHD-shaped prior.
- **Patent landscape** (run1, run2): T5. Aspirational, often unvalidated, sponsor-conflicted by
  construction. A patented mechanism is a **HYPOTHESIS NODE**, never evidence of efficacy. Their
  unique value: recording what has been proposed and tried, including directions never published
  because they failed.
- **akapath records**: not literature. Candidate hypothesis pool only, under the anchoring rule;
  origin-tagged so the two populations stay distinguishable. Ask nothing of their scores.
- **Loonen-Stahl 2011**: enters as a scored hypothesis node (see §Anchoring).

---

## 3. Passes (standing operations, from the established vocabulary)

- **Pass A — Expand.** Candidate mechanisms. Cheap, wide, SPECULATIVE by default.
- **Pass B — Ground.** Attack every edge on provenance: does the identifier resolve? sponsor
  conflict? are the "three supporting papers" one lab? UNGROUNDED participates in nothing.
- **Pass C — Falsify.** Attack survivors on substance: contradictions, negatives, failed
  replications, confounds. Produces `contradicts` edges.
- **Pass E — Discriminate.** For each pair of competing models: what observation would most
  efficiently tell them apart? Writes `experiments/` and PREDICTED edges. The actual deliverable.
- **Pass F — Arbitrate.** Deterministic scoring from edges (formula below). No agent writes a
  score. No agent participates.
- **Pass A-prime — Analogise.** Phase 3's cross-domain import pass, hard-labelled SPECULATIVE,
  scored in its own lane. See §Analogise.

---

## 4. Pass F — the scoring formula (deterministic; tools/score-all.mjs)

For a model M with edge set E(M), where each edge e = {relation, evidence_id, tier, epistemic}:

```
grounded(e)     = evidence_id resolves AND epistemic(e) in {OBSERVED, INFERRED}
support(M)      = SUM over e in E(M) with relation="supports"    and grounded(e):  w(tier) * m(epistemic)
contradict(M)   = SUM over e in E(M) with relation="contradicts" and grounded(e):  w(tier) * m(epistemic) * 1.5
net(M)          = support(M) - contradict(M)
profile(M)      = tier x epistemic of the strongest grounded supporting edges (reported, not collapsed)
speculative(M)  = COUNT of SPECULATIVE edges (reported separately, never added to net)
```

- `relation="contradicts"` edges carry a 1.5x multiplier: surviving genuine attack is worth more
  than uncited support.
- SPECULATIVE and PREDICTED edges never change `net(M)`. An analogical import can never raise
  its own or another model's score by existing; it competes only through gate coverage and
  discriminating power, which are reported, not scored.
- UNGROUNDED edges are excluded and counted. A model whose support is mostly UNGROUNDED shows
  that in its numbers.
- **Gate verdicts are constraints, not bonuses.** `tools/gates.mjs` rejects any model missing a
  verdict or explanation on any gate; verdicts are reported alongside net(M) and never added to it.

What the score does NOT measure: truth. It measures *how much verified, appropriately-labelled
support and opposition the literature actually carries for a model as stated.* A high score with
a T4 weakest link is a fragile high score, and the report must present it that way.

---

## 5. Anchoring

Loonen-Stahl 2011 is a scored hypothesis node. It starts with the advantage of real citations
and **no other advantage**. Equally writable outcomes: (a) still the best-supported model;
(b) correct in direction, wrong in the specific variable; (c) the evidence cannot currently
discriminate. The third is a real finding and must be reportable without embarrassment.

Structural defence against anchoring: the phenotype-first framing — start from *what biological
system could produce this combination of subjective, motor and temporal features*, not from
*what else resembles the drugs we already use*. The second framing can only ever return
neighbours of the answer we already have.

---

## 6. Analogise (Pass A-prime) discipline

The conservative pipeline converges on well-supported mesolimbic dopamine and stops, because
that is what grounding discipline rewards. The contribution worth reproducing was a cross-domain
analogical jump. Rules:

1. **It must produce candidates.** A pass that returns nothing has failed, not succeeded at
   being careful. Most candidates will be bad; that is the design.
2. Every output is hard-labelled SPECULATIVE, scored in its own lane, never promoted into the
   grounded synthesis by any automatic path, never raises another model's score.
3. Each candidate states: (i) source domain and the specific finding imported; (ii) what makes
   the mapping more than superficial resemblance; (iii) **which phenotype gate it explains that
   the conservative account does not** — the real test; (iv) at least one observation that
   would kill it.

---

## 7. Conflict preservation

Where sources conflict, carry both forward as competing edges. Never merge them into one number:
harmonizing conflicting effect sizes manufactures confidence that does not exist. Signals that
reversed under sensitivity analysis are recorded as both edges, each with its source.

## 8. Predictions

A PREDICTED edge stakes out a falsifiable claim with a stated observation that would kill it.
Predictions made / predictions adjudicated is a first-class metric, reported honestly even when
adjudication count is zero. The PREDICTED-edge design is this project's strongest epistemic
feature and its slowest.

## 9. What grounding does not buy you

Verified citation = the paper exists and is roughly what was claimed. It does **not** mean anyone
has read it in full, that the paper says what the claim says, or that the mechanism is correct.
Fulltext exists only for the 9 on-disk PDFs; every other edge rests on abstract + title, and the
record says so via `verified_via` and any `fulltext: true` flag on PDF-derived records.

## 10. The persistence axis (initiation vs maintenance)

Every record in `models/` carries a `persistence` object, checked by `tools/persistence-check.mjs`:
`predicts_outlasting_drug` (yes|no|underdetermined) — does the mechanism **as written in that record** entail
the syndrome continuing after the agent is withdrawn and cleared; `role` (initiation-only|maintenance-capable|
both|underdetermined), reporting what that record's **edges** demonstrate, not what its prose hopes;
`mechanism_of_maintenance` (<= 240 chars, `null` when the answer is no); `carrying_edges`, which must be
`evidence_id`s of edges **in the same record**; `provenance`, the domain of the strongest carrying edge
(`DIRECT_HUMAN_AKATHISIA` | `EXTRAPOLATED_FROM:<named domain>` | `RODENT_ONLY` | `NONE`); and a `falsifier`.
It is **not a score, not a rank and not a phenotype rating** and nothing in it enters Pass F. §1 binds it:
`yes` with no carrying edge or `provenance: NONE` is UNGROUNDED and fails; silence is `underdetermined`/`NONE`.
