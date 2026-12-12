# akagen graph data contract v1.1 (F4, D6)

**HYPOTHESIS WING** — a model-consistency map of mechanism-family hypotheses. Nothing in a
graph built on this contract is evidence, and nothing is treatment guidance; node size is a
count of independent consultations (the ensemble's mode), never support (AGENTS.md rules 1, 5).

This contract governs `runs/graph_preview_v1_1/` (built by `engine/tools/build_graph_v1_1.mjs`).
The canonical `runs/graph/` stays as it is until the maintainer accepts the v1.1 shape.

## Nodes (three kinds)

| kind | id | size (visual) | payload |
|---|---|---|---|
| `family` | `fam_<slug>` (registry id) | `n_consultations` (independent consultations naming the family) | name, system, direction, direction_conflict, status + flags from hypotheses.json, display label/summary from family_language.json |
| `explanandum` | `akagen-explananda/v1:<id>` | aggregate burden (users) or 1 | descriptor, component, mapping, source (corpus/owner/literature) |
| `compound` | `cmp_<slug>` (registry id) | `n_blocks` | canonical class, actions, direction_fit, seeds served |

## Edges (three kinds)

| kind | source → target | payload |
|---|---|---|
| `explains` | family → explanandum | `components` (union over the family's claims), `states`, `n` (claims), `ask_ids` (≤8 shown, all cells listed) |
| `chain` | family → family (consecutive matched steps of one parsed CHAIN) | `insult`, `state`, `profile`, `n` (chains sharing the pair), `ask_ids` |
| `serves` | compound → family (seed join) | `n` (blocks), `cells` |

`run_ids` are ASK ids, each carrying its `cell_id` — the old "N runs" denominator pooled asks
across different questions; v1.1 never does. Agreement denominators are per cell and shown as
"independent consultations".

## What v1.1 fixes (from the night-r1 review)

- nodes are FAMILIES (61→79 registry), not 287 raw mechanism names;
- the 15 explananda (+2 literature rows) are first-class symptom-kind nodes — 26 previously
  unmapped claims now have a target node;
- `components` and `state` survive to the edges (dropped by the old builder);
- compounds and chains are edge kinds, not prose;
- display wording comes from `family_language.json` (display-only contract).

## Viewer wording changes (F10)

- "Runs" filter → "Independent consultations (asks, per cell)";
- size legend "runs" → "consultations";
- agreement axis stays a MODEL-CONFIDENCE axis, visually separate from literature grounding.
