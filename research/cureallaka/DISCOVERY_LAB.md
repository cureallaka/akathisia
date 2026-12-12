# Discovery Lab (Product B)

The Observatory asks *what do we know?* The Lab asks *what might we be missing?*

This document covers the Lab's design and, more importantly, the seam between the two — because
the seam is where the value is and it is the part most likely to be built wrong.

---

## 1. One repo, two products

An earlier version of this plan had the Lab as a separate repository. That was wrong, and the
argument that overturned it is worth writing down because it will come up again:

> The Observatory's extraction pipeline is the only thing that can populate the predisposition
> layer. The Lab's hypotheses are only testable against corpus-derived phenotypes. If they live in
> separate repos, the interface between them becomes a data export, exports go stale, and within a
> month the two systems disagree about what the graph says.

The concrete case: *why does a connective-tissue disorder appear to predispose to akathisia?* No
literature answers it. The corpus might. The Lab's job is to propose mechanisms that would explain
a corpus signal — which requires reading the corpus signal *live*, not a quarterly CSV.

So: **one repo, one `graph/`.** The public/private split people reach for is real but it is a
**publication-surface** concern, not a repo-boundary concern. The Observatory site is a *build* over
a filtered view of the graph (`status: active`, `epistemic: OBSERVED|INFERRED`, tier ≥ T4,
de-identified). The Lab's speculative layer simply is not in that build. One substrate, two
renderers. This also means there is exactly one place where a privacy pass has to be correct.

---

## 2. The cooperation loop

```
   corpus ──extract──▶ observations ──┐
                                      ├──▶  graph/  ◀──┐
   literature ──ingest──▶ observations ┘               │
                                                       │
                            hypotheses + predicted edges
                                       ▲               │
                                       └──── Lab passes ┘

   graph/ ──filtered build──▶ Observatory site (public)
   graph/ ──full view───────▶ Lab memos (private)
```

Both directions matter. The Lab writes `PREDICTED` edges back into the graph. When a later
extraction run turns up corpus data bearing on a prediction, that is a scored hit or miss — which
is the only mechanism by which this system can ever be shown to work rather than asserted to.

---

## 3. Passes

Not "pass 1, 2, 3" as a one-time sequence. These are **standing operations** that run against
different slices of the graph on different triggers. A node carries `last_review`; anything past
its staleness horizon is eligible again.

**Pass A — Expand.** Given an unexplained observation or a phenotype node, generate candidate
mechanisms and the compounds that perturb them. Writes nodes and `SPECULATIVE` edges. Cheap, wide,
deliberately over-produces.

**Pass B — Ground.** Every edge from Pass A gets attacked on provenance: does the identifier
resolve, is the source class what was claimed, is the quantitative value right, is the source
sponsor-conflicted, are the "three supporting papers" actually one lab. Most of Pass A's output
dies here. That is the design working.

**Pass C — Falsify.** Surviving edges get attacked on substance: contradictory findings, negative
trials, incompatible receptor distributions, drugs that should produce the effect and don't,
species/model mismatches. Produces `CONTRADICTS` and `NULL_RESULT` edges.

**Pass D — Interact.** Only on the survivors, because it is the expensive one. Pairwise and
higher-order: shared downstream nodes, receptor-occupancy conflicts, PK interactions, timing.
This is where `kinetic_class` earns its place — an acute agent plus a neuromodulatory agent is a
different object from either alone, and gets its own `combination` node with its own edges.

**Pass E — Discriminate.** For each pair of competing hypotheses, ask: *what observation would most
efficiently tell them apart?* Writes `experiments/` nodes and `PREDICTED` edges. This is the actual
deliverable. A ranked list of discriminating experiments is publishable; a ranked list of compounds
is a wish.

**Pass F — Arbitrate.** Computes hypothesis scores from edges (`docs/EPISTEMICS.md` §6). No agent
participates. Pure function of the graph.

---

## 4. Output target

The working target is a set of compounds — order 10–30 — each carrying a multi-hop mechanism web,
an explicit weakest link, a `kinetic_class`, taper-context and predisposition-subgroup caveats,
proposed combination partners, and the experiment that would most efficiently confirm or kill it.

**A fixed number is a planning figure, not a goal.** If eight survive Passes B and C, the answer is
eight. A target of exactly twenty creates pressure to pad to twenty, and the padding will be the
weakest twelve. The number that matters is *how many survived falsification*, and that number
should be reported alongside how many entered.

The honest framing of the ceiling, adapted from the levels-of-discovery distinction:

- **Level 1 — literature connection.** "These papers have not been read together." Achievable now.
- **Level 2 — mechanistic synthesis.** "These separate findings form a coherent model." Plausible;
  this is what the system is actually optimised for.
- **Level 3 — novel biology.** Do not promise it. Build so that it is not excluded.

---

## 5. Why not 24/7

A continuously running loop re-derives the same graph nightly and bills for it. Wall-clock time is
not the input that produces insight — new evidence is. The loop is therefore **event-driven**:

| Trigger | Wakes |
|---|---|
| New corpus extraction batch | Pass A on affected phenotypes/predispositions, then B |
| New literature match on a watch query | Pass B, C on edges citing that area |
| A `CONTRADICTS` edge lands on a scored hypothesis | Pass C, F on that hypothesis |
| Node past staleness horizon | Pass B |
| Manual: a question is asked | Pass A–E scoped to it |

A nightly cron that finds no trigger should cost approximately nothing. If the bill is flat
regardless of whether new evidence arrived, the loop is misconfigured.

Cost control is a first-class design constraint here, not an afterthought: cheap models for
extraction and grounding (high volume, mechanical), expensive models only for Pass C and E (low
volume, hard reasoning). Batch API where latency does not matter.

---

## 6. Anchoring hazard

The system must not be told to find support for any existing hypothesis, including the well-known
circuit-level accounts of akathisia. Prompting a generative system to "find evidence for X" builds
a confirmation-bias engine that will succeed, because a plausible receptor-level story can be
constructed for nearly any pair of nodes.

Existing published hypotheses enter the graph as `hypotheses/` nodes with the same status field and
the same scoring as anything the system generates. They start with the advantage of real citations
and no other advantage. Acceptable outcomes include *"still the best-supported model,"* *"correct in
direction, wrong in the specific variable,"* and *"the evidence cannot currently discriminate."*
The third is a real finding and must be reportable without embarrassment.

The phenotype-first framing is the structural defence: start from *what biological system could
produce this combination of subjective, motor, and temporal features* rather than from *what else
resembles the drugs we already use*. The second framing can only ever return neighbours of the
current answer.

---

## 7. What has to exist before Pass A is worth running

In dependency order. The Lab is not blocked on being clever; it is blocked on plumbing.

1. `graph/` populated with the phenotype layer — the thing being explained. Hand-authored.
2. Gate 0 green in CI. Agents cannot write to an unvalidated schema.
3. Corpus extraction producing `observations/` with denominators (Track A, `PROJECT_PLAN.md` §7).
4. Grounding resolvers — PubMed/ChEMBL/PubChem lookups the Ground pass calls. Without these,
   Pass B is an LLM asserting that an identifier resolves, which is the failure mode this whole
   design exists to prevent.
5. Role contracts (`agents/roles/`) and the orchestrator (`agents/ORCHESTRATION.md`).

Status (2026-08-19): item 2 is done. Item 1 is seeded, not done — the phenotype
decomposition exists as three component nodes (subjective / motor / temporal); the
predisposition layer stays empty until extraction feeds it. Item 3 is specified
(`docs/EXTRACTION.md`) but not built. Item 4 does not exist yet, is the one most likely to
be skipped under time pressure, and is the one that must not be. Item 5 has four of eleven
contracts written.

Status (2026-09-21): item 4 now exists — `swarm/lib/resolve.mjs`, ported from the sibling
aka repo (`aka@5e8afbe lab/resolve.mjs`) in commit `77a742b`, with live PubMed/UniProt/
ChEMBL/PubChem/NCT resolution, a publication-type classifier and a 1 request/s/host
throttle; the standalone re-grounding tool (`swarm/tools/reground.mjs`) is the deterministic
use of it. Item 2 is green and schema v2 (`b97e58c`). Items 1/3/5 are as the 2026-08-19
note states — the phenotype layer is still three nodes plus `akathisia`, and extraction has
not fed `observations/`.

---

## 8. As built (2026-09-21)

What the Lab's only completed run (2026-09-17/18, `swarm/`) actually did, stated plainly:

- **It violated this document's own one-repo argument (§1).** The passes read their
  pathway records from `../akapath/pathways/` (`swarm/orchestrator.mjs:52`) and their role
  contracts from `../aka/agents/roles/` (`swarm/passes/ground.mjs:10` grounder,
  `swarm/passes/falsify.mjs:9` skeptic) — both sibling repos outside this one. §1's
  argument was that the interface becomes a stale export; in the direction that actually
  ran, the *inputs* are the exports, and they are pinned only by the git shas of other
  people's trees. See the reconciliation options below.
- **Its output lived untracked in `swarm/` until 2026-09-21** (commit `a1557b3`: 2,483
  files — Pass B/C/synthesis, 1,223 per-pathway records — tracked after the privacy gate's
  27 blockers were adjudicated as false positives and the gate's own three defects were
  fixed, `44a1a10`).
- **The grounding resolver §7 item 4 forbade skipping did not exist in the swarm** until
  2026-09-21. Pass B's verdicts — including `GROUNDED` itself — were produced by an LLM
  call with no identifier resolution of any kind (`swarm/passes/ground.mjs` accepts a
  resolver cache argument and never uses it). The design's failure mode ran in full.
- **What was salvaged deterministically from that run:** the re-grounding pass
  (`swarm/tools/reground.mjs`, T3) re-resolved every claimed identifier of the 57 GROUNDED
  Pass B edges against live registries: 15 CONFIRMED, 21 TIER_MISMATCH (tier demoted to the
  design-class cap), 4 JOURNAL_MISMATCH (including the review's PMID 30292574 case —
  *Addictive Behaviors* mislabelled in Pass B prose), 7 UNRESOLVED, 10
  CLAIM_NOT_IN_ABSTRACT. The graph population pass (`swarm/tools/populate-graph.mjs`, T5)
  moved the 36 CONFIRMED/TIER_MISMATCH edges and 28 Pass C CONTRADICTS edges (from 16 of
  the 20 FALSIFIED pathways with resolvable identifiers) into `graph/` under Gate 0
  (`8122ef2`): 53 nodes, 66 edges, tier and source-class caps enforced, provenance in every
  edge body.
- **What remains only in `swarm/`:** the remaining Pass B verdict classes (UNRESOLVED /
  JOURNAL_MISMATCH / CLAIM_NOT_IN_ABSTRACT / MISREPRESENTED / UNGROUNDED), the 4 FALSIFIED
  pathways whose contradiction challenges carried no resolvable identifier, the synthesis
  clusters and held-out predictions, and all of Pass D/E/F — none of which has ever run.
- **What would reconcile the design (maintainer decision):** either vendor akapath's pathway
  records into this repo as `graph/hypotheses/` nodes with `origin: akapath` provenance and
  copy the two needed role contracts into `agents/roles/` — making §1 true again at the
  cost of a real sync question — or amend §1 to name akapath and aka as pinned upstream
  dependencies with sha-pinned reads. The 2026-09-21 work package chose neither (not its
  scope); it pinned the reads it made (`akapath@dab886b2`, `aka@5e8afbe`) and documented
  them. The one-repo argument itself is not deleted and may still be right for
  extraction→phenotype flow; it is simply not what the Lab's first run did.

**2026-09-23 (handoff round):** the confinement harness now lives here as `lab/`
(copied from aka@8f0f42e; grounding lock + Gate 0 on every write + harness-set
`asserted_by`), pointed at the one resolver (`swarm/lib/resolve.mjs`) — so §1 holds
again for the harness: one repo, one graph, one resolver. aka itself is frozen by its
own agent this round. `lab/ox.mjs`'s free model is gone (no default; `LAB_MODEL`
required); nothing has been run since the fold-in. Whether akapath stays a sha-pinned
upstream for pathway records, or is vendored into `graph/hypotheses/`, remains a maintainer
decision (§8's reconciliation options above).

2026-09-30 (owner-approved): the sha-pinned-upstream option is now what the code does.
`swarm/orchestrator.mjs` reads akapath's pathway records only at `PROGRAM.json`'s
`pins.akapath`, through `git ls-tree` + `git cat-file`, never akapath's working tree.
Each run's metadata records that pin. The Ground and Falsify passes read cureallaka's own
`agents/roles/{grounder,skeptic}.md`, which are byte-identical to the frozen aka copies. §1
therefore holds for the Lab's inputs, with akapath as a pinned upstream rather than
vendored. The `_probe_*.mjs` diagnostics still read `../akapath` directly. They are left
untouched as the 2026-09-17 run's audit record (`swarm/RUN-REPORT-2026-09-18.md`) and are
not to be re-run.
