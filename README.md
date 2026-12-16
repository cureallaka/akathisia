# akathisia

Everything behind [akathisia.ai](https://akathisia.ai), in one folder. Code MIT, data CC0.

This is one person's search for a treatment for akathisia, done mostly with AI models. Every
candidate here is an idea being tested on paper, not a treatment. Nothing here is medical advice.
Don't start, stop or change a medicine because of anything in this repository.

| Folder | What |
|---|---|
| `site/` | The website and the viewers. `node build.mjs && node tools/check.mjs`. Totals: `site/data/community/`. |
| `research/cureallaka/` | Totals counted from posts in two akathisia forums. No posts, names or per-person records are published here. |
| `research/akagen/` | Ideas about what causes akathisia, from asking AI models the same questions many times. |
| `research/akapath/` | Ways akathisia might be relieved, each scored and checked against PubMed. |
| `research/akasynth/` | A draft paper on how drug-induced akathisia works. |
| `research/akatargets/` | About 50 drug targets, screened. None passes every filter yet. |
| `research/akalist/`, `research/akaprobe/` | The candidate list, what would rule each one out, and the ones already ruled out. |
| `research/akagrid/` | Jobs run on rented computers. |
| `research/vendor-analysis/` | How compounds sold as research chemicals act in the body, on paper. Not a sign that any is safe, legal or works. |
| `MANIFEST.json` | Every file with its SHA-256, and the duplicates that were folded. |

**Numbers:** totals only, never a count under 10 (`null`), one person counts once per row, sorted by
people, never by "helped".

**Not here:** posts, names, per-person records, keys, personal notes, copied papers, vendor pages,
outside AI answers. Scripts that need the raw corpus won't run, and some hash pins no longer match.
