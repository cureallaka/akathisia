# Agreement, pooled vs stratified per OE profile — 2026-09-21

**HYPOTHESIS WING.** Agreement here is model consistency only — the ensemble's mode, never
biological validity (AGENTS.md rules 1, 5). Nothing in this file is evidence or treatment
guidance.

## Where the agreement number lives

- **Per-cell agreement/conflicts:** `engine/lib/frontier.mjs`, `applyLedger()` — a family
  counts as agreed within a cell when ≥2 distinct ask ids name it, *regardless of which OE
  profile those asks ran on*; a family is a conflict when its directions differ. Statuses
  (`frozen`, `contested`) derive from these arrays (engine §3 rules 2–3).
- **Family-level replication:** `engine/lib/hypotheses.mjs`, `deriveHypotheses()` —
  `replicated` = `n_consultations ≥ 2` where `n_consultations` counts distinct ask ids from
  `engine/ledger/families.json` labels, again *regardless of profile*.
- **Pilot stage** (`pipeline/aggregate.py`): tiers count distinct *runs* of the 5-run pilot,
  which was single-profile (snow), so the pilot's denominators do not pool profiles; the
  pooling problem is engine-side.

## Which asks come from which profile and extractor (T2.1)

Recomputed from `engine/ledger/asks.jsonl` (latest record per ask id), 2026-09-22:

| run | osler | snow | extractor(s) |
|---|---|---|---|
| `engine/runs/2026-09-20_test12` | 12 | 0 | `google/gemini-3.8-flash` |
| `engine/runs/2026-09-20_night_r1` | 12 | 38 | `google/gemini-3.8-flash` |
| `engine/runs/2026-09-21_night_r2` | 17 | 60 (1 failed) | `google/gemini-3.8-flash` |
| **total executed consultations** | **41** | **98** | 1 distinct extractor, 138 extracted + 1 failed |

The osler asks are the 24 profile-mismatch asks re-labelled `osler` after the night-r1 profile
bug (`profile_evidence`/`corrected_at` on the ledger records), plus the **17** osler Phase L
recognition asks of night r2 — `24 + 17 = 41`, matching the table above. (Corrected from "29",
which contradicted this file's own r2 row; recomputed 2026-09-22 from
`latestAsks()`: total osler 41, records carrying `corrected_at`/`profile_evidence` 24, r2 osler 17.)
**Pooled denominator = 139 consultations over 2 OE profiles.** (The family registry and the
graph pool a subset: 104 consultations produced mechanism claims — A 76, B 21, N 2, R 5 —
excluding the 17 C-phase compound-schema asks, the 17 Phase L recognition asks and the 1
failed snow ask, which contribute no mechanism claims; `poolMechanismClaims` skips
compound-schema files by design. Per-profile in the registry pool: osler 20, snow 84.)

## Method (T2.2)

`node engine/tools/agreement_stratify.mjs` (committed with this package) replays the exact
registry join used by `build_families --stage build` (pool → canonicalize → resolveMap →
family fold → slug) and then counts every family three ways:

- **pooled** — as computed today: ≥2 distinct ask ids name it (any profile);
- **same-profile** — ≥2 distinct ask ids of *one* profile name it;
- **cross-profile-only** — ≥2 asks name it, but each profile contributes at most one ask.

Direction conflicts are likewise split into: multi-ask same-profile (≥2 asks of one profile
disagree), single-ask internal (one ask's own claims disagree), cross-profile-only.

**Calibration:** the pooled column reproduces `engine/ledger/frontier.json`'s stored
per-cell agreement/conflict arrays exactly — 82/82 cells compared, 0 diffs — before the
stratified columns are read. Command:
`node engine/tools/agreement_stratify.mjs` (see `method.calibration` in its output).

## The two recounts, with denominators (T2.2)

### Per cell (only 27 cells carry ≥2 asks: 24 are single osler+snow pairs, 3 are snow+snow depth pairs)

| measure | pooled (as reported today) | stratified: same-profile | cross-profile only |
|---|---|---|---|
| cells carrying agreement | **22** | **3** | 19 |
| agreement family mentions | **64** | **9** | 55 |
| cells carrying a direction conflict | **22** | 2 (multi-ask same-profile) | 15 |
| conflict family mentions | **32** | — (classes overlap within a cell) | — |

The 3 same-profile cells are the depth cells `A:S-current-flooding@any@any` (2 families),
`A:P-early-morning-surge@any@any` (4), `A:S-wired-exhausted@any@any` (3). Of the 64 pooled
agreement mentions, **55 (86%) exist only because an osler ask and a snow ask were summed**;
19 of 22 "agreeing" cells agree only in that cross-profile sense. Note 7 additional cells
carry a *single-ask internal* direction conflict (one answer contradicts itself) — pooled
with cross-profile disagreement in today's number.

### Per family (what `replicated`/`contested` statuses sit on)

| measure | pooled | same-profile | cross-profile-only |
|---|---|---|---|
| families named by ≥2 consultations (`replicated` + `contested` statuses) | **76** | **74** | 2 |
| families with any direction disagreement | **60** | 55 (multi-ask same-profile) | 4 |
| registry `direction_conflict` flag (stricter ≥half-of-modal threshold) | 43 | — | — |
| hypotheses `contested` (flag ∧ n≥2) | 42 | — | — |

Family-level replication is barely affected by pooling (74/76) because most replication comes
from the same family recurring across *different* cells on snow night runs. Per-cell agreement
is where pooling does the work: it is the number the map and the status block headline.

## The difference, stated plainly

The pooled per-cell "agreement" is **overstated as ensemble evidence by a factor of ~7**
(64 pooled family-mentions vs 9 same-profile): it mostly measures osler-and-snow
consistency — cross-profile recitation — which is a *different* (and weaker) claim than
"independent consultations converged". The 4 frozen cells inherit this: 3 froze on
osler+snow pairs (cross-profile agreement, by engine §3 rule-3 design — that freeze rule is
itself a cross-profile construct, not an ensemble measurement), 1 froze on a snow+snow pair.

## Default metric decision (T2.3)

**The computation is left as-is; the label is made honest instead.** Reasons:

1. The freeze/adjudicate rule (engine §3 rule 3) *wants* the cross-profile pair — an
   adjudication ask on the other profile is exactly how a contested cell resolves. Making the
   per-cell default same-profile-only would un-freeze 3 of 4 frozen cells, re-derive
   `contested`/`frozen` statuses, and silently rewrite derived ledgers (`frontier.json`,
   `hypotheses.json`, reports, graph) — history rewriting in the wing's derived state for a
   metric that is *measurable in only 3 cells*.
2. The graph builder (`engine/tools/build_graph_v1_1.mjs`) sizes family nodes by
   `n_consultations` (pooled) and the viewer's denominator is `runs_count`; both would need
   re-keying, and the stratified per-cell number cannot be carried per node.

Honest labeling carried out: the generated status block (`README.md` between
`<!-- STATUS:BEGIN/END -->`, from `engine/tools/status.mjs`) states "The denominator pools OE
profiles" and points here; the graph build (`engine/tools/build_graph_v1_1.mjs`) now writes
each consultation's OE profile into `meta.runs` (the viewer registry showed "profile not
supplied" before), plus `consultations_by_profile` and an `agreement_denominator` sentence;
the viewer legend (About panel and the registered-consultations note in
`pipeline/graph_view.html`, rebuilt into `engine/runs/graph_preview_v1_1/`) states the
pooling and its size for the registry denominator (osler 20 + snow 84 = 104), with a graceful
fallback for builds without profile data. The stratified recount itself stays recomputable by
`node engine/tools/agreement_stratify.mjs`; `families.json` entries are deliberately
unchanged (registry regeneration is out of scope for this package).

## Reproduction

```
node engine/tools/agreement_stratify.mjs          # full JSON (calibration included)
node engine/tools/status.mjs                      # the front-door block that links here
```
Offline and deterministic; zero OE asks; zero OpenRouter calls; reads only
`engine/ledger/*` and `engine/runs/*` claim files.
