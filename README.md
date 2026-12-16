# akathisia

Everything behind [akathisia.ai](https://akathisia.ai), in one folder. Code MIT, data CC0.

| Folder | What |
|---|---|
| `site/` | The website and the viewers. `node build.mjs && node tools/check.mjs`. Totals: `site/data/community/`. |
| `research/cureallaka/` | Forum reports → one summary per person → counted totals. |
| `research/akagen/` | Mechanism hypotheses from repeated model runs. |
| `research/akapath/` | Relief pathways, scored and citation-checked. |
| `research/akasynth/` | Mechanism synthesis toward a paper. |
| `research/akatargets/` | Ranked mechanistic targets. |
| `research/akalist/`, `research/akaprobe/` | Candidate list and the probes that test it. |
| `research/akagrid/` | Jobs for rented hardware. |
| `research/vendor-analysis/` | Mechanism graphs for research-chemical compounds. |
| `MANIFEST.json` | Every file with its SHA-256, and the duplicates that were folded. |

**Numbers:** totals only, never a count under 10 (`null`), one person counts once per row, sorted by
people, never by "helped".

**Not here:** posts, names, per-person records, keys, personal notes, copied papers, vendor pages,
outside AI answers. Scripts that need the raw corpus won't run, and some hash pins no longer match.
[`research/CHECKS.md`](research/CHECKS.md) lists the checks that do run in a fresh clone.
