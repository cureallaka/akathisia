# graph/ — the shared substrate

One file per node, one file per edge, markdown + YAML frontmatter. Schema:
`docs/GRAPH_SCHEMA.md`. Rules about what may be claimed: `docs/EPISTEMICS.md`.

**Schema status (2026-09-21): schema v2 is live.** `schema_version: 2` (ported from
aka@5e8afbe) adds the `SILENT` polarity and `reasoning_grounding` — the reasoning step is a
link, so an unevidenced inference caps its edge at T5 (the INFERRED-inherits-tier hole is
closed; `docs/EPISTEMICS.md` §3). v1 edges remain valid; the v2 rules bind v1 edges too. The
edge template `graph/_templates/edge.md` is now the v2 template — copy it, do not compose
frontmatter from memory. The UniProt grounding pattern was fixed the same day (official
accession grammar; previously every O/P/Q accession was rejected and malformed strings were
accepted). Current population: 4 nodes, 2 edges (see the dated status notes below as the
graph fills).

**Status (2026-09-21, T5 seeding):** the substrate now holds 53 nodes and 66 edges. The 64 new
edges (E-000003–E-000066) and 49 new nodes were rendered by `swarm/tools/populate-graph.mjs`
from (a) the 2026-09-21 publication-type re-grounding of the Lab's Pass B GROUNDED verdicts
(`swarm/runs/reground-2026-09-21.json`: 15 CONFIRMED + 21 TIER_MISMATCH edges, each tiered at
the weaker of its claim and its source's design-class cap — every demotion carries its
old→new basis in the edge body), and (b) the Pass C adversarial pass: CONTRADICTS edges for
the falsifying challenges of 16 of the 20 FALSIFIED pathways whose evidence carries a
resolvable identifier (28 edges; asserted_by `roles/skeptic`), vs `roles/grounder` for the
Pass B edges. What remains only in `swarm/`: the remaining Pass B verdict classes
(7 UNRESOLVED — 6 of which claim no identifier at all and were refused under constraint 11;
4 JOURNAL_MISMATCH; 10 CLAIM_NOT_IN_ABSTRACT), the 4 FALSIFIED pathways whose CONTRADICTS
challenges carried no resolvable identifier, all Pass B MISREPRESENTED/UNGROUNDED verdicts,
the synthesis clusters, and the held-out predictions. 20 of the 28 CONTRADICTS edges carry a
conservative T3 cap pending record-level design classification (their PubMed/Crossref
metadata states no study design; each body records this). Idempotency: a second emitter run
writes 0 files and costs 0 network requests (disk caches).

Both products read and write here. The Observatory site is a filtered *build* over this vault
(active, grounded, tier ≥ T4, de-identified); the Discovery Lab sees all of it. There is no second
copy and no export step — see `DISCOVERY_LAB.md` §1 for why that matters.

## Rules of thumb

- **Edge and node ids are allocated only in this repository.** The aka arm is frozen as of
  2026-09-23; its four unique edges were imported under reserved ids `E-000067`–`E-000070`
  (aka `E-000003`–`E-000006` mean different edges here) — see T1 of
  `docs/HANDOFF-2026-09-23.md`.
- **If it is not an edge, it is not in the graph.** Node bodies are a reading surface for humans.
  Nothing traverses them. A claim written only in prose is invisible to every query and every score.
- **Copy the template.** `_templates/`. Do not compose frontmatter from memory — that is where
  drift starts.
- **Ids are permanent.** To retire a node, set `status: merged` and add a `SUPERSEDES` edge.
  Renaming breaks every edge pointing at it.
- **Ungrounded is allowed, and inert.** An edge with no resolvable identifier can exist as scratch
  but is excluded from every confidence-propagating traversal and cannot appear in a memo.

## Checking your work

```bash
python evaluation/gates/gate0_schema.py --graph graph
```

Gate 0 runs in CI and blocks merge.

## Viewing it as a graph

The vault is Obsidian-compatible as-is: open `graph/` as a vault and the local-graph view works
without configuration. Quartz will publish it. Neither is required — nothing in the pipeline
depends on a viewer.
