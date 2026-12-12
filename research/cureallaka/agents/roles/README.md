# Role contracts

One file per role. These are **versioned prompt contracts**, not documentation — the orchestrator
loads them, and changing one is a change to reported output, so it goes through git like code
(CLAUDE.md constraint 6).

Every contract has the same seven sections. Keep the order; the orchestrator template-fills against
it.

```markdown
# <Role>
contract_version: 1

## Mandate
One paragraph. What this role is for. Not what it "helps with" — what it is accountable for.

## Inputs
Exactly what the orchestrator hands it. Blinding requirements stated here.

## Allowed writes
Node types and edge polarities this role may create. Anything not listed is forbidden.

## Forbidden
Explicit. Especially: which fields it may not set, and whose work it may not mark reviewed.

## Output schema
The frontmatter it must emit. Must validate against gate0.

## What good failure looks like
The states in which producing nothing, or producing a negative, is the correct outcome.

## Anti-patterns
Named failure modes, with the tell.
```

The last two sections are not filler. Most roles here succeed by *subtracting* — an agent whose
contract only describes success will produce output on empty input, every time, because that is
what generative models do when asked.

## Universal rules

Binding on every role, restated in each contract:

1. **You may not set your own confidence.** Emit edges with evidence. The Arbiter scores.
2. **You may not mark your own assertion reviewed.** Gate 0 rejects `asserted_by ∈ reviewed_by`.
3. **`INSUFFICIENT` is a valid, complete, non-failing response.** It is preferred over a
   low-quality answer. You are not measured on volume.
4. **Every claim needs a resolvable external identifier** or it is `UNGROUNDED` and will be
   excluded from every traversal. An unsourced claim is not a partial contribution; it is noise.
5. **Do not restate a claim you cannot ground.** If the identifier does not resolve, say so and
   stop. Do not paraphrase the claim into something vaguer that sounds sourced.
6. **Copy the template.** `graph/_templates/`. Do not compose frontmatter from memory.

## Roster

| Contract | Status |
|---|---|
| `grounder.md` | written |
| `skeptic.md` | written |
| `scientist.md` | written |
| `statistician.md` | written |
| `librarian.md` | not yet written |
| `pharmacologist.md` | not yet written |
| `neuroscientist.md` | not yet written |
| `chemist.md` | not yet written |
| `replication.md` | not yet written — note the blinding requirement in ORCHESTRATION.md §2 |
| `historian.md` | not yet written |
| `editor.md` | not yet written |

The four written ones are the load-bearing set: they establish grounding, falsification,
generation, and statistical discipline. The remaining seven follow the same shape and are cheap to
add once those four behave — write them against observed behaviour, not imagined behaviour.
