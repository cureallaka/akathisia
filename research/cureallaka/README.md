# cure

Akathisia treatment-discovery project. Two cooperating products over one shared substrate.

- **Observatory** — *what do we know?* Structured treatment signals extracted from patient
  narrative data and the literature, with denominators and confounders. Public-facing.
- **Discovery Lab** — *what might we be missing?* Adversarial multi-agent passes that generate,
  ground, falsify and score mechanistic hypotheses, and propose the experiments that would tell
  them apart. Private.

They share `graph/` and live in one repo deliberately — see `DISCOVERY_LAB.md` §1.

## Start here

| File | What it is |
|---|---|
| **`PROGRAM.json`** | The machine-readable program manifest: wings, pins, interfaces and maintainer decisions (`tools/program_check.py` validates it). |
| **`discovery/mechmap/README.md`** | The Mechanism Map, with a dated status block; per-run state is in its `registry/STATUS.md`. |
| **`DISCOVERY_LAB.md`** | The Lab: passes, cooperation loop, output target, why not 24/7. |
| **`docs/EPISTEMICS.md`** | **The load-bearing document.** What may be claimed and on what basis. |
| **`docs/EXTRACTION.md`** | How the corpus becomes observations. **User-level, not post-level.** |
| **`docs/GRAPH_SCHEMA.md`** | Node and edge format, controlled vocabulary. |
| **`agents/ORCHESTRATION.md`** | Role separation of powers, scheduling, budget stops. |
| **`program/README.md`** | Final resolved claim validation and the supervised loop into three project outputs. |
| **`CLAUDE.md`** | The 12 non-negotiable constraints. Auto-loaded by Claude Code. |
| `docs/LESSONS.md` | What was already tried and how it failed. Read before reopening a settled decision. |
| `docs/VERNACULAR.md` | Community vocabulary: symptom descriptors, obfuscated drug names, terms of art. |
| `docs/BACKLOG.md` | Seed candidates awaiting passes. Not part of the graph, not citable. |
| `data/manifest.md` | Corpus inventory, schemas, parsing gotchas, statistics. |
| `docs/akathisia_project_full_spec.md` | Original system spec, evidence tiers, Gates 1–7. |
| `PROJECT_PLAN.md` | The original tooling plan (drafted 2026-08-18, last edited 2026-08-21): Track A fast path, timeline, risks. Historical: it predates `PROGRAM.json`, the wings, the oracle, `program/` and `discovery/mechmap/`. Its repo tree (`evidence_tiers/`, `signals_public/`, `website/`, `deferred/`) and its next actions do not match the repo today. |

## The substrate

`graph/` is markdown + YAML frontmatter, one file per node, one file per **edge**. Edges are files,
not node attributes — that is what makes "which link in this chain is load-bearing and unproven?"
a queryable question, and that question is the point of the system.

Two labels on every claim, never merged: `tier` (T1–T5, strength of the *source*) and `epistemic`
(OBSERVED / INFERRED / SPECULATIVE / PREDICTED, distance from *data*). A derived claim is capped at
the weakest link in its derivation path. An edge with no resolvable external identifier is
`UNGROUNDED` and participates in nothing.

The vault opens in Obsidian as-is if you want a graph view; nothing depends on that.

## Checking your work

```bash
pip install -r requirements.txt
python evaluation/gates/gate0_schema.py --graph graph      # validate the graph
python -B tools/check_outputs.py                          # saved outputs match source
python -B tools/test_check_outputs.py                     # stale-output regression checks
python -B tools/test_final_claims.py                      # final meaning and engine admission
python -B tools/test_review_registry.py                   # pre-call review provenance
python -B tools/test_program_loop.py                      # propagation into three outputs
bash evaluation/gates/test_gate0.sh                        # prove the rules still fire
python evaluation/gates/gate_privacy.py --target <dir>     # before anything ships
bash evaluation/gates/test_gate_privacy.sh
```

The graph, privacy and output-freshness checks run in CI
(`.github/workflows/gate0.yml`) and block merge. `tools/program_check.py` separately checks
integrity at the program's deliberate upstream pins. A valid hash of an old export does
not establish freshness; `tools/check_outputs.py` rebuilds and compares the current graph
index, export manifest and all three saved Observatory files. Unrelated later commits
are allowed, but changed source inputs invalidate the build's recorded provenance.

## Data

Raw patient data lives in `data/raw/facebook/` and `data/raw/reddit/` — **local only,
gitignored**, and untouched. `data/manifest.md` documents what is in them, how to parse them
(the Facebook JSON carries a UTF-8 BOM; the Reddit files are NDJSON), and the corpus
statistics the pipeline design rests on.

The unit of analysis is the **user**, not the post: one profile per pseudonymous user built
from their whole history, with community numbers as aggregations over profiles that always
carry denominators (`docs/EXTRACTION.md`). Pseudonymization happens as the corpus is parsed,
not at publication. Nothing patient-derived reaches a public build without passing the privacy
gate — and the gate is a precondition, not a sign-off.
