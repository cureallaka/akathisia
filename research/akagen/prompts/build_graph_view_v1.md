You are the implementation subagent for akagen's graph viewer. A design doc (attached: the design) is approved. Implement PASS A: the complete viewer HTML.

## Deliverable

ONE complete HTML file, `graph_view.html`, containing the entire viewer: markup, CSS, and JavaScript (single inline <script>, classic closure-scoped style, no modules, no imports, no CDN, no network, no external fonts — system-ui / ui-monospace only). It must run from file://.

The data arrives via two placeholders that a Python builder replaces at build time — include them EXACTLY as written:

    const DATA = /*__GRAPH_DATA__*/null;
    // (single placeholder; META fields are inside DATA.meta)

DATA shape (what the builder embeds):

{
  meta: {
    schema_version: "akagen-graph/1.0",
    lane: "HYPOTHESIS",
    disclaimer: string,            // full honesty text for the info panel
    generated_at: string,
    runs_count: number,            // the agreement denominator N
    runs: [{id, profile, completed_at}],   // for the status line
    sources_count: number,
    diagnostics_count: number
  },
  nodes: [{
    id, kind,                      // mechanism | symptom | compound | pathway-import | corpus-evidence
    label, systems: [string],      // >=0 entries; empty/unknown -> gray
    run_ids: [string],             // n = |run_ids|; N = meta.runs_count
    direction: string|null,        // as-given modal direction
    direction_conflict: boolean,
    directions_by_run: {runId: value},
    target: string|null,
    intervention_directions: [string],
    tier_as_given: string|null,    // legacy tier, source metadata only
    literature_anchored: boolean,
    extractor_confirmed_run_ids: [string],
    test: string|null,
    why_quotes: [{text, refs: [{label}]}],      // verbatim, ALL of them
    citations: [{text, refs: [{label}]}]        // as given, unverified
  }],
  edges: [{id, kind, source, target, directed, attribution}]  // v1: only kind "explains", attribution "aggregate-only"
}

## Scope decisions for this pass (binding)

- Main-thread simulation (requestAnimationFrame loop), NOT a Worker, NOT Barnes-Hut. Plain O(n²) all-pairs repulsion is acceptable; still implement the design's force parameters: repulsion vector 450*d/(d²+36); springs rest 90, coefficient 0.025/sqrt(max(1,deg(u),deg(v))) with ONE spring per unordered node pair; centering -0.0008*pos; collision radius 12 + gap 3 (grid or sort-by-x sweep); damping 0.82; velocity cap 8; alpha 1 → ×0.99/tick, freeze at 480 ticks. Deterministic seeding: hash each node id → position in disk radius 35*sqrt(nodeCount); no Math.random anywhere; sort nodes/edges by id before simulation.
- Drag: pointerdown on node fixes it to pointer world position; release unfixed, zero velocity, 120 relaxation ticks at alpha 0.25. Background drag = pan. Wheel = zoom about pointer, range 0.08–6. Pinch optional.
- Agreement ring: mechanism-family nodes get body r=5 world units, ring r=8, constant 1.5px thickness; filled arc 2π·(n/N) starting at 12 o'clock, color = body color. Singletons show 1/N and the panel/tooltip say "single run". Symptom/other kinds: no ring (unless they carry run_ids — then same rule). NEVER encode agreement in body size, opacity, or edge width.
- Kind shapes: mechanism circle, symptom diamond, compound square, pathway-import hexagon, corpus-evidence triangle — comparable visual area. Gray body for empty/unknown/multi systems; otherwise the 8-color categorical palette (define it: colorblind-safe, muted on charcoal #17191D).
- Markers: amber ≠ chip upper-right when direction_conflict (any zoom); citation marker lower-right square (filled = citations supplied, hollow = none); selection = white corner brackets. Edges: constant width, #626B79 at ~22% opacity; hover/selection raise opacity locally; arrowheads only in active neighborhood (v1: explains is undirected-drawn).
- Labels: screen-space 12px, collision-approximate (priority order: selected > neighbors > symptoms > stable id order; cap 120 ordinary labels); fade rules vs zoom (ordinary labels fade in 0.6–1.4, below 0.6 only selection/hover). Never truncate the panel title.
- Controls (quiet, top-left overlay + right panel): search input (ANDed tokens across label/target/systems/quotes/citations text), filter chips (kind, system, min-mentioning-runs, conflict-only, cited-only), "fit" button (F), "local view" toggle (L, one-hop; button expands two hops), reset layout button, HYPOTHESIS ⓘ corner badge opening an info panel with meta.disclaimer + the standard honesty sentences (agreement = shared-bias-prone model consistency; extractor agreement = pipeline stability; citations not verification; proximity is not biology; not treatment guidance). Status line: node/edge counts, "N runs (profiles)", sources updated time.
- Detail panel (right, 360px; bottom sheet under 700px), reading order per design: identity+variants → n/N model-consistency line + cohort line + per-run direction table (conflict statement) → why-quotes grouped by exact text with all refs, first group expanded, rest collapsible → as-given citations with refs and "not re-verified" → linked entities grouped by kind (click to navigate) → falsification test + intervention directions labeled "source hypotheses" → extractor-confirmed runs, legacy tier, first/last seen. Build DOM with textContent only (no innerHTML for data). Escape nothing by hand; never inject data via innerHTML.
- Keyboard: / focuses search, Esc progressive (panel → focus → filters), F fit, L local view, +/- zoom, arrows pan when canvas focused. Buttons are real <button>s with visible focus. prefers-reduced-motion: skip simulation animation, jump to settled layout.
- Performance guards: viewport culling, batched path strokes, DPR cap 2, stop the loop when settled and nothing changed (no requestAnimationFrame churn), spatial or sorted-array hit testing. Target: fluid at 2,000 nodes/20,000 edges on a modern laptop; document any shortcut you take.
- The page must render correctly when DATA is null: show a quiet "no graph embedded — build one" message instead of crashing.

## Output format

Return ONLY the complete file content, starting with <!doctype html>. No commentary before or after. No markdown fences. If you must note a decision, put it in an HTML comment at the top.
