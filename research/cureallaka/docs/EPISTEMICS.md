# Epistemics

This is the load-bearing document. Everything else in the repo is plumbing; this is the part that
decides whether the output is science or an expensive hallucination.

The design problem: an LLM given a graph and 24 hours will produce a large, internally consistent,
confidently-stated structure whether or not any of it is true. "Ground every edge externally" is a
slogan. This file turns it into a set of rules a script can enforce.

---

## 1. Two axes, never merged

Every claim in the graph carries **two independent labels**. Collapsing them into one score is the
single most common way systems like this fail.

### Axis 1 — `tier`: how strong is the *source*

| Tier | Meaning |
|------|---------|
| **T1** | Randomised controlled trial, systematic review of RCTs, or direct experimental measurement (binding assay, knockout) |
| **T2** | Controlled observational study, prospective cohort, well-powered pharmacovigilance signal |
| **T3** | Case series, uncontrolled open-label, narrative review, preprint |
| **T4** | Single case report, structured patient-corpus signal with denominator, trial registry entry without results |
| **T5** | Mechanistic plausibility, patent, sponsor material, in-silico prediction, expert opinion |

### Axis 2 — `epistemic`: how far is the claim *from the data*

| Label | Meaning |
|-------|---------|
| **OBSERVED** | Someone measured this. Directly reported in the cited source. |
| **INFERRED** | Follows from ≥2 observed claims plus a reasoning step. The reasoning step is stated. |
| **SPECULATIVE** | Coherent, unfalsified, but no path of observed claims connects it. |
| **PREDICTED** | A testable consequence of a hypothesis that has *not yet been looked for*. |

These are orthogonal. A T1 RCT yields an OBSERVED claim. That same T1 RCT plus one reasoning step
yields an INFERRED claim — and the inferred claim **is no longer T1**. See rule 3.

**A `PREDICTED` claim that is later looked for and found does not become `OBSERVED`.** A new,
separate edge is created citing the new source. The prediction node keeps its status and gains an
`outcome` field. Otherwise you lose the record of what the system got right, which is the only
honest way to ever measure whether it works.

---

## 2. Grounding: an edge without a resolvable external identifier does not exist

Every edge must carry at least one identifier that resolves to something outside this repo:

`pmid` · `doi` · `arxiv` · `chembl` · `pubchem_cid` · `uniprot` · `nct` · `patent` · `url` ·
`corpus_ref` (an ID into our own patient corpus)

An edge with none of these is **`UNGROUNDED`**. Ungrounded edges may exist in the vault — they are
often how a line of reasoning starts — but they are **excluded from every confidence-propagating
traversal**, cannot appear in any output memo, and cannot support a hypothesis's score. They are
scratch, and the validator marks them as such.

This is checkable by script. It is checked by `evaluation/gates/gate0_schema.py`.

---

## 3. The weakest-link rule

> **A derived claim's tier is the minimum tier of every edge in its derivation path.**

```
tier(claim)      = min( tier(e) for e in derivation_path + [reasoning_link] )
epistemic(claim) = OBSERVED     if len(path) == 1 and path[0].epistemic == OBSERVED
                   SPECULATIVE  if any(e.epistemic == SPECULATIVE for e in path)
                   INFERRED     otherwise

where reasoning_link = T5           if reasoning_grounding is empty
                       (ordinary)   otherwise
```

**The reasoning step is a link.** Added 2026-08-26 (schema_version 2) after a run produced a
schema-valid edge that §1 says should be impossible: a T1 RCT plus the step *"assume receptor R
mediates it"* computed to `min(T1) = T1`, because the reasoning step is not an edge and so
contributed nothing to the minimum. §1 already said the inferred claim "is no longer T1"; the
formula could not see the link that made it so.

An unevidenced reasoning step is mechanistic plausibility, which the §1 table tiers **T5**. It is
therefore the weakest link, and an `INFERRED` edge with no `reasoning_grounding` caps at T5.

`reasoning_grounding` is a separate list of resolvable identifiers evidencing *the inference*, as
distinct from `grounding`, which evidences *the observation*. Declaring it lifts the cap and
restores the ordinary computation. The distinction it draws is the one that matters: between
"these two facts are connected because it is plausible" and "these two facts are connected, and
here is the work showing they are."

*Ported to this repo 2026-09-21 from aka@5e8afbe (schema v2; enforced by
`evaluation/gates/gate0_schema.py`, which also enforces the SILENT polarity rules).*

This is the mechanised form of the project's oldest constraint — *mechanism never upgrades an
empirical signal*. A five-hop chain that runs

```
compound --T1--> receptor --T1--> cell type --T5--> circuit --T3--> phenotype
```

is a **T5** claim. Not T1. Not "T1-ish with some uncertainty." T5, because one link is
mechanistic plausibility and the chain is only as good as that link.

The practical consequence is the useful one: the system can be asked *"what is the weakest link in
this chain, and what experiment would upgrade it?"* — which is the question that generates
research value. That query is only possible because edges carry their own evidence (§5).

---

## 4. Source-class ceilings

Resolvability is not sufficient. A patent resolves. A company's own website resolves. A
mini-review written by the developing company's managing director resolves. All three are cited in
the wild as though they were primary evidence.

Every edge declares a `source_class`, which **caps** its tier regardless of how confident the
prose sounds:

| `source_class` | Tier ceiling | Notes |
|---|---|---|
| `PRIMARY_PEER_REVIEWED` | T1 | Actual ceiling set by study design, not by venue |
| `SECONDARY_REVIEW` | T3 | Including meta-analyses *of* primary work — cite the primaries instead where possible |
| `PREPRINT` | T3 | Re-tier if it later passes peer review; record both |
| `REGISTRY` | T4 | Trial registered, results unpublished |
| `CORPUS` | T4 | Our patient data. **Requires a denominator** — see CLAUDE.md constraint 2 |
| `PATENT` | T5 | Contains data, but unrefereed, and often abandoned |
| `SPONSOR_MATERIAL` | T5 | Company site, press release, investor deck, conference abstract |
| `NONE` | — | `UNGROUNDED`, not traversable |

Additional modifier: **`sponsor_conflict: true` lowers the ceiling by one tier.** A
company-funded trial with company co-authors reporting its own compound is not the same evidence as
an independent replication, even in the same journal.

**Independence counts separately.** Three papers from one lab is `independent_sources: 1`. This is
tracked because "37 supporting observations" means nothing if they descend from one 2006 result.

---

## 5. Evidence polarity lives on the edge, not the node

An edge is a **file**, not a node attribute. This is a deliberate structural choice and it is what
makes the rest work.

If support/contradiction is stored on nodes, you can ask "is this compound well supported?" but you
cannot ask "which specific link in this mechanism is load-bearing and unproven?" — and the second
question is the entire point of the system.

Every edge carries `polarity`: `SUPPORTS` · `CONTRADICTS` · `NULL_RESULT` · `MIXED`

**`NULL_RESULT` is a first-class citizen.** A well-powered trial that found nothing is evidence,
and a system that only records positive findings will reliably reinvent every dead end in the
field. The Skeptic role (see `agents/roles/`) is measured partly on how many `CONTRADICTS` and
`NULL_RESULT` edges it lands.

---

## 6. Confidence is computed, never asserted

No agent writes a confidence number for its own claim. Not the Scientist, not the Pharmacologist,
not the Editor.

Agents write **edges with evidence**. A separate arbiter pass computes hypothesis-level scores from
those edges. The scoring dimensions are stored, never collapsed into a single number:

| Dimension | Derived from |
|---|---|
| Evidence volume | count of `SUPPORTS` edges |
| Contradiction load | count of `CONTRADICTS` + `NULL_RESULT` edges |
| Independence | distinct `independent_sources` across supporting edges |
| Weakest link | `min(tier)` over the derivation path (§3) |
| Corpus consistency | agreement with patient-corpus signal, where a denominator exists |
| Testability | does a `PREDICTED` edge exist with a proposed discriminating experiment |
| Staleness | days since `last_review` |

There is deliberately **no single "overall confidence" field**. Anything that produces one
becomes the number everyone reads and the seven columns get ignored.

---

## 7. Failure modes this is built to catch

Recorded because each one is real and was hit while designing this, not hypothetically.

1. **Laundering a sponsor claim into fact.** A mechanism claim traced through a review, to a
   mini-review by the developing company's own managing director, to two abandoned patents — with
   no binding study anywhere in the chain. Every link resolved. → caught by `source_class` ceilings
   + `sponsor_conflict`.
2. **Confusing recapitulation with discovery.** A system reproducing a finding whose paper was
   already written and under review is not the same as finding it first. → `derivation_path` must
   record retrieval date vs. source publication date.
3. **Citing a real system for a claim it did not make.** → `grounding` must point at the specific
   result, not the paper in general; quantitative claims carry `measure`/`value`/`unit`.
4. **Selectivity inflation.** A compound described as "~40× selective" where the binding data say
   ~5× (the 40× being a functional, not affinity, figure). → quantitative fields are mandatory on
   `BINDS`/`ANTAGONIZES`/`AGONIZES` edges.
5. **Class-effect attribution.** Inferring a receptor mechanism from a set of drugs that all share
   that receptor *and four others*. → `confound_note` required when the supporting agents are
   non-selective; a selective probe is flagged as the missing experiment.
6. **Coherent hallucinated chains.** The classic 24/7-loop failure. → weakest-link rule means a
   chain cannot score above its worst edge no matter how long or elegant it is.

---

## 8. What this does not do

It does not make claims true. It makes the *basis* of every claim inspectable, and it makes
overclaiming mechanically difficult rather than merely discouraged. A determined agent can still
mislabel a `source_class`. The defence against that is the Skeptic and Replication roles plus
`last_review` staleness — not this document.
