You are the design subagent for akagen, the program's hypothesis wing (AGENTS.md attached). Under the maintainer directive of 2026-09-20, you own the design of this wing's interfaces and visualizations. A harness session verifies your output and integrates it, patching only the integration seams. Today's task is to **review and finish the census generation-1 viewer**. A harness session drafted it so the maintainer could see the results; you decide what it should be.

## What the maintainer asked for (2026-10-04, verbatim fragments)

> "…" … "…"

The maintainer calls it a "…". The registration forbids ranking:

> "…"

So the viewer must make the screening results easy to read **without ordering targets by any effect value**. That is the central design problem, and your doc should say plainly how you resolve it. the program's priority population is akathisia that persists after the drug is stopped (chronic_persistent), so it comes first everywhere.

## What generation 1 is (facts; do not restate them as findings)

- 502 rows (D1: tranche cell_ids). Each row is a target × perturbation, for example ARC@decrease. 442 are rated and 60 are a random null reservoir.
- Each row was rated by OpenEvidence (osler profile) twice (repeats r1 and r2). Each answer rated the perturbation under each of 10 frozen mechanism models, for 4 phenotypes (acute, tardive, withdrawal, chronic_persistent), with effects from −5 to +5 (negative = relieves).
- The scoring rules are D5–D9. For each phenotype, the floor T is the 95th percentile of |M| over the reservoir. RELIEF and WORSEN are the stable rows with |M| > T and a matching sign. Counts: chronic_persistent 5 / 40, withdrawal 5 / 65, tardive 4 / 49, acute 23 / 70.
- Key caveat from the 2026-10-04 review: the zolmitriptan weak-null control cells (HTR1B and HTR1D agonism) clear the floor more often than the positive controls (5 of 8 phenotype cells against 5 of 16). A RELIEF listing therefore does **not** show that a target beats the relevance prior. The viewer must keep this visible.
- Citations: an existence check ran on shortlisted rows only, and was partial (929 of 1,493 unchecked). Existence is not support.
- Families and boards come from a DRAFT lens that was never registered.

## Hard constraints

- One self-contained `index.html` beside a generated `data.js` (`window.CENSUS_GEN1`, shape in `data_sample.json`). No CDN, no network, no libraries; vanilla JS. Opening it from file:// must work.
- **Never sort or rank rows by M, by any model value, or by any derived score.** Alphabetical by gene, or grouping by a categorical field (layer, census tier, list membership), is allowed. A visual position that encodes M (for example a scatter of M against something) would be a ranking by another name: argue for it explicitly or avoid it.
- AGENTS rule 5: model consistency (repeat stability, family support) must stay visually separate from literature grounding (CITES). Singletons and abstentions stay visible.
- The HYPOTHESIS labeling stays present. It can be quiet, but it may not be removed.
- Keep the draft's colour semantics unless you argue otherwise: diverging blue (relieves) ↔ grey ↔ red (worsens), saturating at |effect| = 3. The four phenotypes are tabs. Dark default with a light toggle.
- It must work at phone width (no horizontal page scroll; wide tables scroll inside their own container) and stay fluid at 502 rows × 10 model cells.
- Plain language in labels where possible. This is an internal tool, but the maintainer reads it.

## Attached documents

- `index.html`: the current draft. It works; it was built quickly by a harness session.
- `gen1_viewer.mjs`: the builder that writes `data.js`. If you need a field that is not in data.js, name it, and the harness will add it to the builder.
- `data_sample.json`: data.js with 4 of 502 rows (every row has this shape), plus all phenotype summaries, the 10 models, the DRAFT families and the registered definitions.
- `AGENTS.md`: the wing's rules.

## Your deliverable

A design review of at most 1,000 words, in two parts:

1. **Verdict and the "rank without ranking" resolution:** what the draft gets right, what is wrong or missing, and how the viewer should let the strongest screening results stand out without ordering rows by any effect value.
2. **An exact change list** that the harness session will implement: numbered and concrete. Name the element, the field, the encoding and the wording. If a change needs a data field that is not in data.js, name the field and its source file. Mark each change MUST or SHOULD. List anything you would remove.

Do not write the HTML; the harness implements your list and you can review the result in a later pass. Be concrete and opinionated. Prefer a smaller, clearer interface over more features.
