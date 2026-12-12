# Orchestration

How roles are scheduled, what they may write, and how work is prevented from being marked done by
whoever did it.

---

## 1. Separation of powers

The design constraint that everything else follows from:

> **No role may assert a claim, judge that claim, and record its confidence.**

Concretely:

| Capability | Who has it |
|---|---|
| Create nodes | Scientist, Librarian, Pharmacologist, Neuroscientist, Chemist |
| Create `SUPPORTS` edges | Librarian, Pharmacologist, Neuroscientist, Chemist |
| Create `CONTRADICTS` / `NULL_RESULT` edges | Skeptic, Replication, Statistician |
| Set `source_class`, `sponsor_conflict` | Grounder **only** |
| Set `tier` | Grounder proposes; Gate 0 caps |
| Set hypothesis scores | Arbiter **only** — and it is a pure function, not a model call |
| Mark a node reviewed | Any role *other than* the one in `asserted_by` |
| Write to `graph/` at all | Any role, but only via a Gate-0-validated commit |

`asserted_by` is on every edge for exactly this reason. A role cannot appear in both `asserted_by`
and `reviewed_by` on the same edge; Gate 0 rejects it.

---

## 2. Roles

Full contracts in `agents/roles/`. Each contract states mandate, allowed writes, forbidden actions,
required output schema, and — importantly — **what a good failure looks like**, since several roles
succeed by producing nothing.

| Role | Mandate | Succeeds by |
|---|---|---|
| **Scientist** | Generate competing mechanisms from a phenotype or anomaly | Producing *plural* incompatible hypotheses, not one good one |
| **Librarian** | Find primary literature for a proposed edge | Returning "no primary source exists" when that is true |
| **Grounder** | Resolve every identifier; classify the source; detect sponsor conflict and lab non-independence | Downgrading tiers |
| **Skeptic** | Falsify | Killing edges. Measured on kills that survive Replication |
| **Pharmacologist** | Receptor/ligand plausibility, selectivity, PK | Flagging class-effect confounds and missing selective probes |
| **Neuroscientist** | Circuit/cell-type/anatomical plausibility | Rejecting anatomically impossible chains |
| **Statistician** | Denominators, power, selection bias, independence | Refusing underpowered subgroups; catching support-group sampling bias |
| **Chemist** | Structure, scaffolds, tractability | Saying a mechanism has no tractable ligand |
| **Replication** | Independently re-derive a finding without seeing the original derivation | Failing to reproduce |
| **Historian** | Surface older and forgotten hypotheses; pre-1990 literature | Finding the thing already proposed in 1978 |
| **Editor** | Assemble memos from scored graph state | Reporting `INSUFFICIENT` |
| **Arbiter** | Compute scores | n/a — deterministic code, not a model |

The Replication role gets a deliberately **blinded prompt**: the claim, not the derivation. If it
reaches the same place by another route, `independent_sources` increments. If it cannot, that is
recorded on the edge. Showing it the original reasoning would make it a rubber stamp, which is the
default outcome for any "check this" agent that can see the answer.

---

## 3. Pass → role mapping

| Pass | Roles | Model tier |
|---|---|---|
| A Expand | Scientist, Historian | mid |
| B Ground | Grounder, Librarian | cheap + tools |
| C Falsify | Skeptic, Statistician, Pharmacologist, Neuroscientist | expensive |
| D Interact | Pharmacologist, Chemist, Statistician | expensive |
| E Discriminate | Scientist, Skeptic | expensive |
| F Arbitrate | Arbiter (code) | none |

Pass B is the highest-volume and should be the cheapest per call — it is mechanical: resolve an id,
read a record, classify a source. Passes C and E are low-volume and hard, and are where reasoning
budget belongs. Getting this backwards is the easiest way to spend a lot for a graph full of
confidently-wrong edges.

---

## 4. Triggers

Event-driven, per `DISCOVERY_LAB.md` §5. The orchestrator is a queue consumer, not a `while True`.

```
on new_corpus_batch(phenotype_ids)     -> enqueue A(phenotype_ids), then B
on literature_hit(watch_query)         -> enqueue B, C on edges citing that area
on edge_created(polarity=CONTRADICTS)  -> enqueue C, F on the affected hypothesis
on node_stale(last_review > horizon)   -> enqueue B
on manual_question(q)                  -> enqueue A..E scoped to q
```

Staleness horizons: edges 180d, hypotheses 90d, contested hypotheses 30d.

---

## 5. Budget and stop conditions

Every run declares a token ceiling before it starts. Hard stops, no exceptions:

- Pass A halts at N candidates; it does not run until it stops having ideas, because it never will.
- A hypothesis that has survived three consecutive Falsify passes with no new edges is **frozen**,
  not re-attacked. Re-litigating settled nodes is the main way this design would waste money.
- A node whose last three passes produced zero schema-valid edges is quarantined for human review.
  Repeated invalid output means the role contract or the prompt is broken, and more attempts will
  not fix it.

Log tokens per pass per node. Cost per surviving edge is the metric that matters; cost per run is
noise.

---

## 6. Provenance of the run itself

Every pass writes a run record to `agents/runs/` — model, prompt version, role contract version,
graph commit sha, tokens, edges created, edges killed.

Reason: when an edge is wrong, the question is *which model, under which contract version,
asserted it, and what else did that same run produce?* Without run records that question is
unanswerable and a systematic error cannot be swept out. With them, a bad run is one query and one
revert.

Prompts and role contracts are versioned files in git. A prompt changed in a console somewhere is
an unversioned parameter affecting reported output, which CLAUDE.md constraint 6 already forbids.
