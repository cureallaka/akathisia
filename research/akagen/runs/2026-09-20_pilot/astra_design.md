<!-- akagen agent | openai/gpt-6-astra | 2026-09-20T08:29:17.508Z | tokens 42195 in / 8923 out | $0.87 | 204.9s | finish stop -->

## 1. **Graph model**

Replace the report with an explorable graph of **source-reported hypotheses and relationships**, not an inferred biological network. Proximity is a layout consequence, never evidence of causation.

**Node kinds**

| `kind` | Meaning and identity |
|---|---|
| `mechanism` | Existing aggregate cluster. Key: `akagen-mechanisms/v1:<cluster.id>`. |
| `symptom` | Normalized descriptor, including `core`. Key: `akagen-symptoms/v1:<symptom.id>`. |
| `compound` | Future compound entity. Prefer a supplied stable ontology identifier; otherwise source-namespaced ID. |
| `pathway-import` | An explicitly imported akapath pathway; retain its original ID and model-generated origin. Never silently merge it with a mechanism. |
| `corpus-evidence` | A future local aggregate annotation, such as a dechallenge/rechallenge signal. No patient narratives or user identifiers. Its kind does not certify a causal claim. |

**Edge kinds**

- `explains`: mechanism → symptom; means “proposed to explain.”
- `targets`: compound → mechanism or pathway-import.
- `synergizes-with`: compound ↔ compound; an explicitly reported hypothesis.
- `contradicts`: symmetric relationship between explicitly identified conflicting entities.
- `triangulates`: corpus-evidence → mechanism, compound, or pathway-import.

Only source-supplied relationships become edges. Do not manufacture mechanism–mechanism links from shared symptoms, system membership, text similarity, or proximity. A node’s direction conflict does **not** automatically create a `contradicts` edge.

**Appendable artifact**

Write `runs/graph/akagen_graph.json`, validated against `schemas/akagen_graph.schema.json`.

Notation below: `Timestamp` is an ISO-8601 UTC string; `JSON` means a JSON value. Listed fields are required unless marked nullable. Arrays may be empty; missing and empty must not be conflated.

Top level: `{meta, nodes, edges}`.

`meta`:

- `schema_version: "akagen-graph/1.0"`
- `graph_id: string` — stable identity of this accumulated graph.
- `lane: "HYPOTHESIS"`
- `disclaimer: string` — model consistency, not biological validity; citations unverified; not treatment guidance.
- `generated_at: Timestamp`
- `content_hash: string` — SHA-256 of canonical semantic content, excluding build timestamps.
- `layout: {version: "force/1", seed: integer}`
- `default_cohort_id: string`
- `cohorts: [{id: string, label: string, description: string}]`
- `sources: Source[]`
- `runs: Run[]`
- `diagnostics: [{code: string, entity_id: string|null, source_id: string|null, message: string}]`

`Source`:

- `id: string` — hash of origin namespace plus artifact checksum.
- `namespace: string` — persistent ensemble/import identity, not a folder basename.
- `kind: "consensus"|"graph-extra"`
- `path_hint: string` — informational, never fetched by the viewer.
- `sha256: string`
- `generated_at: Timestamp|null`
- `registered_at: Timestamp`
- `run_ids: string[]`

`Run`:

- `id: string` — `<ensemble_namespace>/<local_run_id>`.
- `local_id: string`, `source_ids: string[]`
- `cohort_id: string`
- `profile: string|null`, `prompt_sha256: string|null`
- `completed_at: Timestamp|null`

Only completed, successfully aggregated runs enter this registry. Failed/pending calls are not denominator members. A cohort explicitly identifies comparable generation tasks; compound-targeting runs must not dilute mechanism-generation agreement.

`Ref`:

- `source_id: string`
- `record_path: string` — JSON Pointer into the input artifact.
- `run_id: string|null`
- `extractor_id: string|null`
- `source_label: string|null` — original label, such as `run1_astra`.

`Quote` and `Citation` both have `{text: string, refs: Ref[]}`. Text is retained verbatim. Empty citation arrays mean no citations supplied, not negative literature evidence.

Every node contains:

- `id: string` — kind-prefixed canonical key.
- `kind: NodeKind`, `canonical_key: string`
- `label: string`, `aliases: string[]`, `systems: string[]`
- `run_ids: string[]` — distinct runs known to mention this entity.
- `source_ids: string[]`, `provenance: Ref[]`
- `first_seen: Timestamp`, `last_seen: Timestamp`
- `why_quotes: Quote[]`, `citations: Citation[]`
- `observations: NodeObservation[]`
- `properties: object` — namespaced, kind-specific JSON; not an untyped scoring field.

A `NodeObservation` preserves one source record:

- `ref: Ref`, `run_ids: string[]`
- `label: string`, `system: string|null`, `target: string|null`
- `directions: [{run_id: string, extractor_id: string|null, value: string}]`
- `direction_as_given: string|null`
- `direction_conflict_as_given: boolean|null`
- `intervention_directions: string[]`
- `extractor_confirmed_run_ids: string[]`
- `tier_as_given: string|null`
- `n_claim_variants: integer|null`
- `literature_anchored_as_given: boolean|null`
- `test: string|null`
- `properties: object`

Every edge contains:

- `id: string` — hash of kind, endpoints, and `context_key`.
- `kind: EdgeKind`, `source: node-id`, `target: node-id`
- `directed: boolean`, `context_key: string` — empty when unspecified.
- `run_ids: string[]|null`
- `source_ids: string[]`, `provenance: Ref[]`
- `first_seen: Timestamp`, `last_seen: Timestamp`
- `why_quotes: Quote[]`, `citations: Citation[]`
- `attribution: "run-specific"|"aggregate-only"|"import"`
- `properties: object`

Crucially, current `cluster.explains[]` supplies an aggregate relationship, **not proof that every mentioning run asserted that relationship**. Such edges have `run_ids: null` and `attribution: "aggregate-only"`. Their panel links to mechanism rationale without pretending it is edge-specific support.

**Merge rules**

- Match exact canonical keys only. Cross-source identity mappings live in versioned `runs/graph/entity_aliases.json`; no fuzzy or LLM-assisted merging.
- Canonical keys must share an explicitly declared clustering namespace before equal slugs merge.
- Union run IDs and provenance; two extractors of one answer remain **one run**.
- Deduplicate quotes by exact text, retaining all refs. Deduplicate citations within their run/source scope by exact text. Never globally resolve bracket numbers such as `[75]`.
- Preserve differing labels, targets, systems, directions, tests, and citation strings as observations. Choose the display label from the earliest observation, breaking ties by source ID.
- Canonicalize endpoint order only for symmetric edges. Different supplied contexts remain separate edges.
- `first_seen`/`last_seen` are minimum/maximum observation times: source generation time, or its persisted registration time if unavailable. Re-reading identical content does not advance them. These are graph-history dates, not discovery dates.

Compute agreement at runtime: `n = |node.run_ids ∩ selected_cohort_runs|`, `N = |selected_cohort_runs|`. Keep legacy tiers only as source metadata; “MAJORITY = 3+” must not become the rule for a 100-run corpus.

Conflict is true if any source reports it, or distinct known direction values disagree. Never replace the disagreement with a mode. Preserve unknown values rather than coercing them.

## 2. **Visual language**

Use a full-viewport charcoal canvas: background `#17191D`, foreground `#D8DCE3`, muted text `#9DA5B1`, edges `#626B79` at approximately 22% opacity. Dark reduces the paper/report association and makes local neighborhoods legible. Provide a light palette in the info/settings panel for accessibility; encodings remain identical.

Drop Google Fonts. `system-ui` and `ui-monospace` are sufficient, fully offline, and avoid font-loading layout changes.

**One agreement channel: angular coverage of an outer ring.**

All mechanism bodies have radius 5 world units; their ring has radius 8 and constant thickness. The filled arc covers `2π × n/N`, starting at twelve o’clock. Neither body size, opacity, color, edge width, nor physics depends on agreement. Hover and detail text state the exact `n/N — model consistency`.

- A singleton receives the same body treatment as other mechanisms; its ring shows `1/N`, and its tooltip/panel explicitly says “single run.”
- Symptoms and imported-only entities have no agreement ring unless actual eligible run mentions exist.
- `N=0` means no ring, not zero agreement.
- An entity mentioned only outside the selected cohort is labeled accordingly.

**Kinds:** mechanism circle; symptom diamond; compound square; pathway-import hexagon; corpus-evidence triangle. Give all comparable visual area. The `core` symptom is an ordinary diamond, not a privileged center.

**Independent markers:**

- Conflict: amber `≠` at the upper-right; at overview zoom, a small amber split mark. Every rendered conflicting node retains a marker, including singletons.
- Citation status: lower-right square—filled for citations supplied, hollow for none, `?` for unavailable detail. This is explicitly “as-given citations,” not verification. A reported `literature_anchored: true` cannot substitute for citation records.
- Selection: white corner brackets, not another agreement-like ring.

System membership uses restrained body tints from a fixed eight-color categorical palette; `other`, unknown, and multiple-system assignments are gray. Legend and textual system names live in the filter drawer. No bands, hulls, or background territories.

Edges have constant width. Future kinds use solid/dashed/dotted strokes; their full meaning appears on inspection. Draw arrowheads and relation labels only in the active neighborhood. Citation counts never affect edges.

Labels use screen-space 12px text with collision suppression. At zoom `<0.6`, show selection/hover labels only; fade ordinary labels in between `0.6–1.4`. Prioritize selected nodes, neighbors, symptoms, then stable ID order—not agreement. Cap ordinary labels at 120; never truncate the selected node’s panel title.

## 3. **Layout & physics**

Use an undirected force layout for positioning, regardless of semantic edge direction. Distance and coordinates have no scientific scale.

**Starting parameters**, in world units where zoom 1 equals one CSS pixel:

- Equal node mass and charge.
- Barnes–Hut repulsion: vector force `450 × displacement / (distance² + 36)`; opening angle `θ=0.8`.
- Springs: rest length 90; coefficient `0.025 / sqrt(max(1, degree(u), degree(v)))`. This prevents high-degree symptom hubs from collapsing the graph.
- Weak origin attraction: `−0.0008 × position`.
- Collision radius 12, additional gap 3; spatial-grid collision pass, two iterations.
- Velocity damping `0.82`; velocity cap 8 units/tick.
- Cooling: initial alpha 1, multiplied by `0.99` each tick; freeze after exactly 480 ticks.
- **No system attraction.** The sample’s system assignments are not reliable enough to turn into spatial claims. Topology, not taxonomy, drives placement.

Use one physical spring per unordered endpoint pair, even when several semantic edges connect it. Repetition and multiple edge types must not secretly strengthen layout attraction.

Initialize from a fixed seed and hash of each canonical node ID, uniformly within a disk of radius `35√nodeCount`. Sort IDs and edges before simulation; deterministic insertion and quadtree traversal matter. Break coincident-position ties with hashed directions, never `Math.random()`.

Determinism means the same topology and settings converge to the same final coordinates within ordinary browser floating-point tolerance. Viewport size only changes the camera.

Dragging temporarily fixes the node at the pointer’s world position. On release, unfix it, zero its velocity, and run 120 relaxation ticks starting at alpha `0.25`. No persistent pins in version one.

When loading an updated graph in the open viewer, retain existing coordinates. Seed new connected nodes around the barycenter of existing neighbors with hashed 25-unit jitter; place isolated additions in the outer disk. Run 180 relaxation ticks without resetting the camera. “Reset layout” restores the canonical seeded layout.

**Force-loop pseudocode**

> Initialize sorted topology and seeded coordinates.  
> For each scheduled fixed tick:  
> — Build pooled quadtree; clear force arrays.  
> — Accumulate Barnes–Hut repulsion, unique-pair springs, and centering.  
> — Apply cooled forces, damping, velocity cap, and drag constraints.  
> — Integrate positions; resolve grid-indexed collisions.  
> — Advance tick counter and cooling.  
> Publish positions periodically; stop at the prescribed tick count.

Put simulation in a Worker created from an embedded Blob; there is no network fetch. Use typed arrays and reusable quadtree storage. Publish at most 30 position snapshots/second; camera rendering remains on `requestAnimationFrame`. Provide a main-thread, one-tick-per-frame fallback.

Target 2,000 nodes and 20,000 edges: `O(V log V + E)` physics, viewport culling, batched Canvas strokes, capped labels, DPR capped at 2, and spatial-index hit testing. Sleep both simulation and rendering when settled and unchanged. Benchmark dense hubs, disconnected nodes, and concurrent dragging—not merely an empty canvas.

## 4. **Interaction set**

Keep four visible controls: search, filters, fit/reset, and a quiet **HYPOTHESIS ⓘ** corner badge. A small status line shows node/edge counts, selected agreement cohort, and source update time.

- **Pan/zoom:** background drag; wheel/pinch zoom about pointer; range `0.08–6`.
- **Hover:** highlight node and incident edges; compact tooltip with full name, kind, `n/N`, conflict, and citation status.
- **Click:** retain selection and open a 360px right detail panel; use a bottom sheet on narrow screens.
- **Search:** ANDed tokens across names, aliases, targets, and system labels; optional “include source text” searches quotes/citations. Keyboard-navigable results pan to the selected entity.
- **Filters:** kind, system, selected cohort, minimum mentioning runs, conflict-only, and citations-given-only. Defaults show everything, including singletons and isolated nodes. Filters change visibility, not coordinates; expose hidden counts. Agreement denominator remains the complete selected cohort.
- **Neighborhood focus:** `L` toggles a selected node’s one-hop local view; one button expands to two hops. Preserve global coordinates and camera history. Show “local view” plus omitted-node count.
- **Update:** “Open graph JSON” reads a local file and replaces the snapshot after validation, preserving coordinates by ID. No background filesystem polling or pretend real-time synchronization.

**Detail panel, in reading order**

1. Full name, kind, as-given system/target variants, and relevant integrity warnings.
2. `n/N — model consistency`, with cohort definition; direction-conflict statement and per-run direction table.
3. Verbatim why-quotes, grouped by run and extractor. Identical text may share a block with all provenance labels. Show the first group expanded; every quote remains accessible.
4. As-given citations with run/extractor attribution and “not re-verified.” Do not silently complete clipped source text or repair references.
5. Linked entities, grouped by relationship; identify aggregate-only edge attribution.
6. Supplied falsification tests and intervention directions, labeled as source hypotheses—not instructions.
7. Extractor-confirmed runs, source paths/pointers, first/last seen, legacy tiers, and source diagnostics.

Symptoms primarily show connected hypotheses. Future kinds get equivalent provenance-first panels, never recommendation rankings.

The info panel states: agreement can reflect shared bias; extractor agreement measures pipeline stability; citations are not verification; proximity is not biology; this is HYPOTHESIS, not treatment guidance.

Keyboard: `/` search; Escape exits focus/selection progressively; `F` fits visible nodes; `L` local view; `+/-` zoom; arrows pan when canvas-focused. Respect text inputs. Provide native buttons, visible focus, reduced-motion handling, and a paginated DOM node list as a non-Canvas navigation alternative.

Leave out minimaps, lasso selection, graph editing, persistent pinning, animated edge flow, pathfinding, and force sliders.

## 5. **Builder plan**

Add `pipeline/build_graph.py`, leaving `aggregate.py` unchanged.

Inputs:

- Repeatable `--run DIR`, each reading `DIR/consensus.json` and optional `asks.json`.
- Repeatable `--extra FILE`, accepting schema-validated graph fragments with source provenance.
- `--base FILE`, defaulting to an existing `runs/graph/akagen_graph.json`; `--fresh` disables accumulation.
- `--aliases FILE`, defaulting to `runs/graph/entity_aliases.json`.
- `--out-dir`, restricted to paths inside akagen.

Assign persistent ensemble namespaces through a new per-run-directory `graph_source.json` sidecar containing `namespace`, `cohort_id`, and local-to-global run ID mappings. Initialize legacy sidecars once; preserve them when moving/copying directories. Detect identical artifacts under conflicting namespaces and require explicit resolution rather than double-counting them.

Completed input artifacts are immutable by default. A changed checksum under an existing namespace fails with an explanation. Explicit `--replace-source NAMESPACE` archives the prior graph and replaces that namespace’s observations before recomputing summaries; it does not union stale claims forever.

Builder functions:

- `load_consensus()`, `load_source_manifest()`
- `normalize_consensus()`, `normalize_extra()`
- `resolve_entity_ids()`, `merge_graph()`
- `derive_diagnostics()`, `validate_graph()`
- `canonicalize_graph()`, `write_artifacts_atomic()`

Normalize full `consensus["clusters"]`, not the attached reduced shape document. Require run membership and source rationale for production mechanism claims. Reject missing provenance; do not synthesize it from counts. Keep reduced samples only as explicit test fixtures.

Create `explains` edges from cluster records; use `symptoms[].mechanisms` as a consistency cross-check. Report discrepancies instead of silently choosing whichever list is longer.

The supplied examples contain apparent name/system/target/rationale mismatches. Preserve those fields; do not “correct” the data using label heuristics. Structural disagreements produce diagnostics; semantic reconciliation is separate upstream work.

Outputs:

- `runs/graph/akagen_graph.json`
- `runs/graph/graph.html`
- `runs/graph/build_report.json`, also HYPOTHESIS-labeled.

`graph.html` embeds graph JSON, CSS, viewer JavaScript, and Worker source. It works directly under `file://`; no fetches, imports, CDN, or external fonts. Escape `<` and script-sensitive characters in embedded JSON; render source text with `textContent`.

A scheduled script may invoke this builder after successful aggregation. Overnight growth produces an updated snapshot; an already-open offline page updates through the local file picker or reopening the HTML.

Remove the hard-coded external atlas path. Future aggregate annotations enter only through explicit read-only adapters. Enforce the one-way firewall on all output paths.

Retire `build_map.py`’s renderer after migration; retain a short compatibility entry point that delegates to the new builder and prints the new artifact location.

## 6. **Implementation sketch**

Keep source files separate for maintainability; inline them during build:

| File / logical module | Functions | Approximate lines |
|---|---|---:|
| `pipeline/graph_view.html` and `.css` | Canvas, drawers, panel, responsive shells | 220 |
| `pipeline/graph_view.js`: data/index | `parseGraph`, `validateClientGraph`, `buildIndex`, `computeAgreement`, `deriveNodeStatus` | 220 |
| Same: simulation bridge | `createSimulation`, `updateTopology`, `setDragConstraint`, `acceptPositions` | 120 |
| `pipeline/graph_worker.js` | `seedPositions`, `buildQuadtree`, `applyRepulsion`, `applySprings`, `resolveCollisions`, `step` | 450 |
| Viewer: rendering | `renderFrame`, `drawEdges`, `drawNodes`, `drawMarkers`, `placeLabels`, `invalidate` | 300 |
| Viewer: interactions | `screenToWorld`, `hitTest`, `setCamera`, `applyFilters`, `searchNodes`, `setLocalFocus`, `loadSnapshot` | 300 |
| Viewer: panel/accessibility | `buildPanel`, `appendQuoteGroup`, `appendCitations`, `buildInfoPanel`, `renderNodeList` | 250 |

Use a classic inline script with closure-scoped modules; no runtime module imports. Index nodes by ID, retain adjacency lists, and precompute searchable strings. Separate immutable source records from mutable simulation arrays and view state.

**Panel-builder pseudocode**

> Resolve selected entity and derived status.  
> Create a document fragment using native elements and textContent.  
> Append identity, integrity warnings, agreement explanation, and direction table.  
> Group exact quote text while retaining every run/extractor ref.  
> Append expandable quote groups and scoped citation records.  
> Append relationship buttons, tests, intervention hypotheses, and provenance.  
> Replace panel contents; preserve focus and reset scroll only for a new selection.  
> Page long collections in batches of 20; never discard remaining records.

Add `tests/test_build_graph.py` for input-order independence, repeated-import idempotence, overlapping ensembles, source replacement, exact quote preservation, escaping, cohort denominators, unknown edge attribution, and conflict retention. A complete pilot fixture should yield 66 mechanism nodes plus 11 symptoms—not 66 total nodes.

Add `tests/graph_view_harness.html` with deterministic synthetic 2k-node/20k-edge fixtures. Record hardware and frame timings; target sub-20ms p95 interaction frames during pan/zoom. Test keyboard-only use and offline loading.

Main risks: hand-written Barnes–Hut correctness, large embedded quote payloads, ambiguous legacy run identities, and misleading upstream cluster assignments. Test these explicitly; do not conceal them with visual polish.

## 7. **Drop list**

- **Chart-paper grid, serif hero, tagline, summary strip, footer essay:** replace report framing with canvas and optional information.
- **System swimlanes and ranked grid placement:** imposed categories must not masquerade as discovered structure.
- **Symptom cards and fixed right column:** symptoms become ordinary graph nodes.
- **Large HYPOTHESIS banner:** retain the obligation through the persistent corner badge and info panel.
- **Agreement-weighted edge thickness, singleton fading, and fixed five-run sizing:** redundant, non-scalable encodings disappear.
- **Conflict-colored entire edge fans:** conflicts belong to nodes and their direction tables, not every associated relationship.
- **“Core only = 3+ runs” terminology:** an arbitrary pilot threshold is not biological centrality.
- **Three-quote truncation:** all supplied rationale becomes accessible.
- **Hard-coded paths, fonts, system positions, and pilot counts:** the artifact must keep growing without redesign.
