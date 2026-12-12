# Profile Atlas — derivation and viewer

Implements `docs/PROFILE_ATLAS_PLAN.md` phases P0 (derivation) and P1 (hero
viewer), plus the parts of P2 the schema can support. Hypothesis lane
throughout; nothing here is evidence, ranks anything, or promotes to `graph/`.

```
python pipeline/atlas/test_features.py                 # self-test: no free text leaves features.py
python pipeline/atlas/derive.py                        # -> data/processed/atlas/atlas_v1.json + PARAMS.md (~2 min CPU at the default 30 reps)
python pipeline/atlas/derive.py --bootstrap 5000        # the shipped build's setting (PARAMS.md: 5000 reps, 9-run matrix; 3447 s measured)
python pipeline/atlas/derive.py --quick                # same, no embedding / bootstraps (~15 s)
python pipeline/atlas/build_viewer.py                  # -> data/processed/atlas/atlas_local.html (owner-local, has user hashes)
python pipeline/atlas/build_viewer.py --public --clean-dir
python evaluation/gates/gate_privacy.py --target data/processed/atlas/public_build
```

Dependencies beyond the repo's stdlib baseline: `numpy`, `scipy`,
`scikit-learn`, `umap-learn` (local CPU only; no GPU, no network, no job on
akagrid — plan §7).

## Files

| file | role |
|---|---|
| `features.py` | profile → sparse feature row. The **only** module that reads profile JSON. Free text is reduced to documented keyword buckets (symptoms: `analysis2.SYMPTOM_BUCKETS`; predispositions: `PREDISPOSITION_BUCKETS` here) and dropped. Provenance fields are carried on the row but never become features. `PARAMS_VERSION` + `vocabulary_hash()` pin every rule that shapes a feature name. |
| `derive.py` | the run. Eight views in the OpenEvidence-revised order (plan §11): coverage → case series → matrix → constellation → descriptors → differential → temporal → itemsets. `PARAMS` holds every tunable and is hashed into the run record. |
| `build_viewer.py` | folds `atlas_v1.json` into `viewer_shell.html`. `--public` strips user hashes, per-user item counts and per-user confidence from the constellation points; the build dir must then pass the privacy gate. `--clean-dir` only ever empties a dedicated build directory below the atlas dir that holds nothing but `*.html`. |
| `viewer_shell.html` | self-contained viewer, no CDN, no network. Round 2 (plan §13.2): a “Start here” landing tab that states the findings in sentences; four visible tabs (Start here · Map · Treatments · Case ledger) with the researcher views under “Advanced”; a display dictionary that puts human wording first and keeps the formal token as a badge; `?` glossary tooltips; researcher columns behind a “show details” toggle; on-canvas group labels. Dark/light via `prefers-color-scheme`; akapath brainmap design language (find-box, `/` to focus, `1`–`9` reach every tab, `Esc` clears). |
| `PARAMS.md` | generated per run: parameters, library versions, git commit, run summary. Tracked. Counts only. |
| `test_features.py` | stdlib self-test. |
| `test_bias_probes.py` | conservation fixture (P1/P2) over the built atlas; rejects a synthetic broken atlas first. |
| `bias_probes.py` | P1–P6 aggregate cross-checks (conservation, tally gaps, tipping point, platform split, missingness) -> `BIAS_PROBES.json`. |
| `split_intervals.py` | platform fb-vs-rd per-row Wilson separation -> `SPLIT_INTERVALS.json`. |
| `row_robustness.py` | separated-row survival in the unconfounded cross runs + per-row denominator spans -> `ROW_ROBUSTNESS.json`. |
| `compare_bootstrap.py` | descriptor edge-stability diff between two atlas builds. |
| `atlas_checks.py` | one-command digest: runs the above, warns on stale artifacts. |

## What each view is, and what it refuses to be

- **Coverage (#8, built first).** Population, completeness histogram (31.5% of
  profiles are empty), per-field `not_stated` rates, anchor coverage,
  confidence, items-per-user, an MNAR statement plus the one measurable
  component (a verbosity-quintile probe), dual-arm replicate agreement,
  constraint-7 power prevalence with the open pooled-vs-bounded call, the
  negative-control exposure calibration, and the documented defect ledger.
- **Case series (#6, the scientific core).** Per agent, one count per named
  user: removal-type direction, reinstatement direction, positive rechallenge
  (removal→improved AND reinstatement→worsened on the same agent), its
  mirror, repeat-removal users (N-of-1 candidates), causative-linked share,
  platform split (Facebook direction is a low-agreement field), and a
  co-intervention proxy. Risk-window case-crossover is declared
  INSUFFICIENT: the schema has no event timestamps.
- **Matrix (#1, multi-run).** Intervention × stratum four-class denominators,
  run nine ways: all / dechallenge-unconfounded / confounded-only (the last
  non-rankable); platform splits (facebook / reddit) and reporter splits
  (self / caregiver); and platform × unconfounded cross runs
  (facebook/reddit with confounded reports removed) so a platform difference
  can be tested for survival after deconfounding. Split and cross runs inherit
  the row set selected in the `all` run. Cells carry Dirichlet-multinomial
  posterior means and 95% credible intervals (empirical-Bayes concentration
  toward the run's base rate), Wilson intervals as the plain companion, the
  25-stated-user floor with the shortfall stated, and both constraint-7 bars.
  Rows sort by denominator; there is no sort-by-outcome control.
- **Constellation (#2).** Jaccard over binary set features → UMAP 10-D →
  HDBSCAN (noise is cluster −1 and first-class) → a separate 2-D UMAP for
  display only. Seed stability (ARI), a dual-arm replicate check through the
  fitted reducer, log-odds descriptors per cluster with counts, colour-by
  provenance to expose artifacts. Profiles with zero features are not
  embedded and are shown as their own band.
- **Descriptors (#4).** Bucket prevalence, PMI pairs, and an Ising/eLasso
  conditional-dependence network (L1 logistic per node, EBIC-selected, AND
  rule) with bootstrap edge stability; unstable edges are drawn dashed, not
  hidden. Unbucketed-string shares are stated loudly.
- **Predispositions (#7, recast).** Within-case co-report association
  (Fisher + BH-FDR) of predisposition buckets against causative family,
  phenotype label and pattern. Risk / enrichment / causal language is banned
  on the panel: there is no akathisia-free comparator and the corpus is
  collider-conditioned.
- **Temporal (#3).** Horizon quantiles and at-risk-by-month per causative
  cohort. Severity-series archetypes and censoring-aware survival are
  INSUFFICIENT (101 users state a numeric severity; 22 state two).
- **Itemsets (#5).** Co-trial pairs with lift. Sequence mining is
  INSUFFICIENT: no cross-agent order or timestamps exist in the schema.

Not built, by design: the corpus→pathway bridge (#9) and the OpenEvidence
context lane (#10) are P3 and need the LLM-as-parser and egress decisions in
the plan first. A tier column (the belief-vs-evidence discordance meter) has
no source yet — `graph/` carries no grounded intervention edges — so the
viewer states that instead of inventing tiers (constraints 5, 11).

## The `atlas_v1.json` contract (for anyone building on it)

Top level: `meta` (run record), then one object per view keyed as above.
`constellation.points[]` is the only per-user surface: `h` user hash (local
build only), `x`,`y` display coordinates, `c` cluster (−1 noise), `p`
platform initial, `s` scope initial, `r` reporter initial, `e` extractor
(`g` glm / `o` ox), `k` completeness 0–7, `l` released label, `t` pattern,
`n` items (local only), `f` feature count, `q` confidence (local only). No
edges in v1 — adjacency is the matrix panels. Nothing anywhere in the file
is corpus text.

## Rules the viewer enforces (plan §5)

Four-class denominators on every intervention cell; UNDERPOWERED as a
distinct regime with ranking disabled; acute/tardive only from dechallenge
direction with UNCLASSIFIABLE/INSUFFICIENT hatched and loud; the confounded
flag carried; tier and frequency never merged; parameters logged per build;
both constraint-7 bars visible until the maintainer rules; aggregates only, no
corpus text, hashes only in the owner-local build.
