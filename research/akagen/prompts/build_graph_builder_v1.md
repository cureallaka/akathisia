You are the implementation subagent for akagen's graph BUILDER. The approved design doc is attached (section 1 defines the graph model and merge rules; section 5 the builder plan). Implement PASS B: `build_graph.py`, a Python 3.13 stdlib-only script.

## What it does

Reads one or MANY run directories (appendable — this is the whole point: future overnight ensemble runs add more), merges their `consensus.json` artifacts into a persistent, accumulative graph artifact per the design's merge rules, and folds the result into the viewer HTML.

## CLI

```
python pipeline/build_graph.py --run runs/2026-09-20_pilot [--run runs/<other>] [--fresh] [--out-dir runs/graph]
```

- `--run` repeatable. Each dir must contain `consensus.json`; optional `asks.json` (fields: profile, asks[{run, article_id, status, answer_chars}]).
- `--fresh`: ignore any existing accumulated artifact. Default behavior: if `<out-dir>/akagen_graph.json` exists, MERGE into it (accumulate) — union semantics, never drop old nodes/edges.
- `--out-dir` default `runs/graph`. Outputs (all HYPOTHESIS-labeled):
  - `akagen_graph.json` — the accumulated graph (design §1; v1 subset below)
  - `graph.html` — reads `pipeline/graph_view.html` (sibling file, produced by another pass) and replaces the exact marker `/*__GRAPH_DATA__*/null` with the compact JSON payload; escape `</` as `<\\/` inside the payload. If the template or marker is missing, fail loudly.
  - `build_report.json` — counts, sources, diagnostics, lane label.

## consensus.json structure (what a run dir contains)

```json
{ "meta": {"lane","generated_at","consensus_definition",...},
  "summary": {"runs":["run1",...],"n_runs","extractors",...},
  "clusters": [{
     "id","name","slug","system","target","direction","direction_conflict",
     "runs":["run1",...],"n_runs","tier","n_claim_variants","extractors",
     "extractor_confirmed_runs":[...],
     "directions": {"run1":"overactive",...},
     "intervention_directions":[...],
     "explains":["inner_restlessness","core",...],
     "why_quotes":[{"source":"run1_astra","text":"..."}],
     "citations":[{"text":"...","sources":["run1_astra"]}],
     "literature_anchored":bool,"test":"..." }],
  "symptoms": [{"id","label","mechanisms":[{"id","name","tier","n_runs","system","direction","direction_conflict"}]}] }
```

A `graph_source.json` sidecar in a run dir MAY override `{namespace}` (default `"akagen-ensemble"`); run ids in the graph become `"<namespace>/<local run id>"`. Cohort concept: v1 has exactly one implicit cohort = all runs in the graph; `runs_count` = number of distinct run ids.

## Node/edge construction (v1 subset of design §1 — follow it exactly)

- Node id: `"akagen-mechanisms/v1:" + cluster.id` / `"akagen-symptoms/v1:" + symptom.id`. kind: mechanism/symptom.
- Node fields (the viewer contract): id, kind, label, systems (array; cluster.system or []), run_ids (cluster.runs, prefixed), direction, direction_conflict, directions_by_run (cluster.directions), target, intervention_directions, tier_as_given (cluster.tier), literature_anchored, extractor_confirmed_run_ids (prefixed), test, why_quotes (cluster.why_quotes mapped to {text, refs:[{label: source}]}), citations ({text, refs:[{label}]} from citations[].text × sources).
- Merge by exact node id across run dirs and the existing base: union run_ids (dedupe, sort), union systems, keep earliest source's label but record all as aliases when labels differ, merge why_quotes deduped by exact text (union refs), merge citations by exact text (union refs), directions_by_run per-run union — recompute direction_conflict as (any source flag) OR (>=2 distinct direction values across runs). first_seen/last_seen = min/max of source `meta.generated_at` (ISO strings compare lexicographically). Track source_ids per node.
- Edges: one `explains` edge per (cluster → symptom id) from cluster.explains, `attribution: "aggregate-only"`, `run_ids: null`, directed: false, deduped by (source,target). Cross-check against symptoms[].mechanisms lists; any mismatch (in one list, not the other) becomes a diagnostics entry — never silently pick one side.
- `meta`: schema_version "akagen-graph/1.0", graph_id "akagen-primary", lane "HYPOTHESIS", a fixed disclaimer string (write a complete, honest one: model consistency not biological validity; citations as-given unverified; proximity is not causation; not treatment guidance), generated_at (now, UTC), runs_count, runs[] ({id, profile, completed_at, source_id}), sources[] ({id: sha256 of file bytes, namespace, path_hint, generated_at, runs: n}), diagnostics[] ({code, entity_id, message}), content_hash = sha256 over a stable canonical JSON dump of {"nodes":…, "edges":…} (sort_keys, no timestamps).
- Failure discipline: missing consensus.json in a --run dir → hard exit with message. Corrupt JSON → hard exit. Existing base with schema_version mismatch → hard exit asking for --fresh.

## Style

- Deterministic: sort nodes and edges by id everywhere before writing; no dict-order dependence.
- Pure stdlib (json, hashlib, argparse, pathlib, datetime, collections). No downloads, no network.
- Functions named per design §5 (load_consensus, merge_graph, normalize_consensus, validate_graph, canonicalize_graph, write_artifacts_atomic — adapt as needed but keep clear separation).
- Print a JSON summary at the end: {nodes, edges, sources, runs, diagnostics, out_dir}.

## Output format

Return ONLY the complete Python file content. No commentary, no fences.
