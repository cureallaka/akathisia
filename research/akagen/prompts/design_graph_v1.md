You are the design subagent for akagen, an experimental hypothesis-generation wing. Your task today: DESIGN (not yet implement) the replacement of the wing's visualization. Your design doc will be handed to an implementation pass (possibly you) verbatim, so it must be concrete enough to build from: name files, functions, data shapes, and algorithms.


Translation, as requirements:
1. The current map (chart-paper editorial style, swimlane bands, HTML-drawn symptom cards, big banners, report-like framing) feels ARTIFICIAL and STATIC. Replace with a neutral, live, force-directed GRAPH VIEW in the spirit of Obsidian.md's graph view — the structure itself does the talking.
2. The view must be APPENDABLE: designed to grow as more ensemble runs happen (potentially unattended overnight OpenEvidence runs), plus future node kinds (compounds, akapath pathway imports, corpus-triangulation annotations). The data model and viewer must not assume "one pilot run, 66 nodes, done".
3. Keep every honesty mechanic, but DEMOTE the chrome: the HYPOTHESIS labeling and the consensus-is-not-truth disclaimer move to a corner badge + an info panel. Neutral canvas; informative defaults.

## Hard constraints (wing contract)

- Self-contained single HTML file, no CDN JavaScript, no network. Google-Fonts link is allowed with system fallbacks (or drop fonts — your call, argue briefly).
- Vanilla JS + Canvas (recommended for Obsidian-like physics at scale) — no libraries.
- Determinism where cheap: seed the layout; same data → same picture modulo live dragging.
- Honest encodings: run-agreement (how many of N runs mention a mechanism) is a MODEL-CONSISTENCY axis — size/ring — never merged with literature-grounding (citations given) or with anything resembling truth. Direction conflicts across runs must stay visible as a per-node marker, never averaged. Verbatim why-quotes + as-given citations appear on click (detail panel).
- HYPOTHESIS labeling present (corner badge + info panel), but quiet.
- Performance: must stay fluid to ~2,000 nodes (overnight runs will grow the corpus).

## What exists today (context documents attached)

- `build_map.py` — the current generator (Python) that folds `consensus.json` into a static SVG map. You are replacing its visualization half; its data pipeline (aggregate.py upstream) stays.
- `consensus_shape.json` — the data shape: meta/summary, all 66 clusters (id, name, system, tier UNANIMOUS/STRONG/MAJORITY/SPLIT/SINGLETON, n_runs, direction, direction_conflict, explains[], intervention_directions), symptoms[] (10 descriptors + core, each with linked mechanism ids), 3 full sample clusters showing why_quotes[] (verbatim per run×extractor) and citations[] (as given).
- `DESIGN.md` / `AGENTS.md` — the wing's rules.

## Your deliverable — a design doc with EXACTLY these sections

1. **Graph model** — node kinds (mechanism, symptom, and the future kinds: compound, pathway-import, corpus-evidence), edge kinds (explains, future: targets/synergizes-with/contradicts/triangulates), and the appendable data contract: propose `runs/graph/akagen_graph.json` with {meta{sources[]}, nodes[], edges[]} that a builder merges from any number of run dirs (dedupe rules, run-provenance arrays, first_seen/last_seen). Define it precisely (field names, types).
2. **Visual language** — neutral palette (dark default like Obsidian, argue light/dark), node size/shape/ring encodings and WHICH single channel carries run-agreement; how conflicts, literature-anchoring, singletons, and system groups are shown without clutter; label rules (zoom-dependent fade like Obsidian).
3. **Layout & physics** — concrete force model (repulsion, springs, centering, group attraction for systems?) with parameter starting values, seeded initialization, node dragging, and the scaling plan to 2k nodes.
4. **Interaction set** — pan/zoom/hover/click/search/filters, the detail panel contents (order the fields: what a researcher reads first), keyboard, and any Obsidian-specific affordances worth copying (neighborhood focus, local graph?) — keep the set small and name what you deliberately leave out.
5. **Builder plan** — what `build_graph.py` reads (one or MANY `--run` dirs + future extra sources), how it merges, what `graph.html` embeds; note what changes vs today's build_map.py and what gets deleted (the editorial chrome).
6. **Implementation sketch** — the JS module structure inside the single HTML (data → index → forces → render loop → interactions → panel), function names, and rough line budget; flag anything risky.
7. **Drop list** — what you are consciously removing from the current map and why (be specific; the maintainer approved killing the report chrome).

Be opinionated and concrete. No code yet — but pseudocode the force loop and the panel-builder. Keep the doc under ~4,000 words.
