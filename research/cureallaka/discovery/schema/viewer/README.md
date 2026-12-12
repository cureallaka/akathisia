# discovery/schema/viewer — the master-schema viewer

An internal Discovery Lab view of the master schema: nine wings over one shared node set. It
shows two kinds of content and labels which is which:

- **In graph/** means promoted, Gate-0-checked nodes and edges. That covers the wing-8 readouts
  pilot (E-000130–189) and the earlier seeding passes.
- **Staged** means the G0 v2 edges in `../g0/v2/staged/`. They are panel-cleared and
  human-unverified, and they are **not** in `graph/`, because box B1 is unticked.

This is not the public Observatory build (`product/observatory/`), which reads only `graph/`.

```bash
py -B discovery/schema/viewer/build_viewer.py          # regenerate data.js
py -B discovery/schema/viewer/build_viewer.py --check  # exit 1 if data.js is stale
```

Then open `index.readable.v2.html` directly (the plain map view, entry point since
2026-10-12; the registered research viewer `index.html` was retired from the tree that day
and is recoverable from git history), or serve the folder:
`python -m http.server 8772 --directory discovery/schema/viewer`.

**What the builder reads.** It reads `graph/` and the staged JSONL. For PubMed titles it also reads
any gitignored resolver caches that exist (`work/*ground-raw.jsonl`, `.cache/**/pmid`,
`swarm/.cache/resolver/pmid`).

**What it never does.** No network calls and no model calls. Staged edges carry only their triple,
labels, PMID and bibliographic metadata. No OpenEvidence prose enters `data.js`.

**Output.** Rebuilding gives byte-identical output. Re-run the builder after any `graph/` or
staging change.

**What the page shows.**
- A wing × clinical-form (or causal-stage) coverage matrix. Empty clinical-form and stage columns
  stay visible, so the persistence gap shows.
- A filterable edge table.
- Per-edge detail: paper, checks and panel state.
- A per-node neighbour graph.

Tier and epistemic status stay in separate fields (constraint 9). Nothing is ranked.

`index.readable.v2.html` is the plain map view over the same `data.js`: a radial map
(families own one ring each, links to Akathisia run straight inward, folded families show a
striped band instead of the hairball), the IN GRAPH/ vs STAGED split preserved (staged edges
dashed, staged-only nodes hollow), NULL_RESULT/CONTRADICTS edges in their own class, and a
details column per node. Nothing is ranked; tier and epistemic stay separate fields
(constraint 9).
