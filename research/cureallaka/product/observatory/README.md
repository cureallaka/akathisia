# Observatory — the public build over `graph/`

One command:

```bash
python product/observatory/build.py --lane public
```

Writes `product/build/public/` (`index.html`, `observatory.json`, `BUILD_INFO.json`),
tracked in git so the build is inspectable and CI-gated. `--out DIR` overrides the
output directory; `--graph DIR` overrides the graph root (the tests use the gate fixtures).

**Two lanes.** `--lane public` reads **only** `graph/` — never `data/` — and renders the
filter from `DISCOVERY_LAB.md` §1 (active nodes; OBSERVED/INFERRED; tier T1–T4; a
well-formed non-corpus identifier per edge; `corpus_counts` and `corpus_ref` never
rendered). `--lane internal` additionally renders the four-class denominator table from
`data/processed/aggregates/interventions_by_class.json` into `product/build/internal/` —
gitignored, never committed: counts only, but working-set-derived, HYPOTHESIS-LANE.

**What the maintainer must do to publish:**

1. Read `product/build/public/index.html` in full — a clean privacy gate is a
   precondition, not a sign-off (`evaluation/gates/README.md`).
2. `python -B evaluation/gates/gate_privacy.py --target product/build/public --corpus data/raw --strict`
3. Decide the hosting. This repository ships no server and never deploys; publishing is
   a maintainer decision.

Tests: `python product/observatory/test_build.py` (fixtures, HTML contract, no-`data/`
guarantee, byte-identical rebuilds). Tier and polarity stay separate columns; no merged
score; no ranking — GATES.md consequence #1 stands. 0 signals are promoted to public.
