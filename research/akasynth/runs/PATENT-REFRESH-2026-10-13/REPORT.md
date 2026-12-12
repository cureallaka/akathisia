# Patent refresh, 2026-10-13

On 2026-10-13 the maintainer tested PatSnap Eureka with three queries:

1. akathisia, DBH and ADCY5 patents;
2. the Loonen–Stahl 2011 shell/core model;
3. a "Disease Investigation" run on ventral-striatum dopamine models.

They then asked whether patent finding should enter the program. The decision taken:

- **Patents keep the slot they already have.** They are T5 hypothesis nodes in `sources/patents.json`, never evidence (`docs/EPISTEMICS.md`).
- **This refresh adds what the tests found.** It takes only the patent numbers from PatSnap. Every recorded field is read from Google Patents.
- **No standing patent lane is opened.**

## How

| Step | Tool | Output |
|---|---|---|
| Numbers | by hand from the three answers, plus the 35 existing nodes | `sources/patents-refresh-2026-10-13.list` (88) |
| Fetch | `tools/patent-registry.py fetch` (paced 2.5 s, cache gitignored) | `runs/_patent-cache/` (86 pages, 2 × 404) |
| Extract | `tools/patent-registry.py parse` | `sources/patents-registry-2026-10-13.json` (sha256 per page) |
| Build | `runs/PATENT-REFRESH-2026-10-13/build.py` (idempotent) | `sources/patents.json`, `sources/patents-targets.json`, `buckets.json` |

The build rules are in the docstring of `build.py`. In short:

- New numbers are grouped by Google Patents family ID.
- A family whose ID matches an existing node is attached to that node, never duplicated.
- A family enters `patents.json` if the word akathisia appears anywhere in its text.
- Otherwise it enters `patents-targets.json` if DBH or ADCY5 is in its title, abstract or an independent claim. Items in an isoform list ("ADCY1, ADCY2, … ADCY10") don't count.
- Everything else is excluded with a reason.

## Results: the 53 new numbers

| Bucket | Families | Numbers |
|---|---|---|
| New akathisia nodes in `patents.json` | 2 | 7 |
| Attached to existing GlyTech nodes | 2 | 4 |
| `patents-targets.json` (DBH 10, ADCY5 2) | 12 | 34 |
| Excluded | 3 | 6 |
| Not on Google Patents (IL296788A0, AU2001020957A1) | | 2 |

**The two new akathisia families:**

- **Trapidil for extrapyramidal syndrome** (Sinopia Biosciences, 5 members; representative US20230201205A1, active, anticipated expiry 2037-04-23).
  - Akathisia is in dependent claims only.
  - WO/EP/CA claim 8 reads "the akathisia is acute akathisia, chronic akathisia, pseudoakathisia, or withdrawal or 'rebound' akathisia".
  - It is the only patent in the set that names the post-withdrawal state.
- **Computer-based diagnosis of akathisia** (McLean Hospital, Teicher; EP1573440B1 + US20040002636A1, both expired).
  - Akathisia is in independent claim 1.
  - It is a measurement and biomarker-adjacent filing, not a treatment.
  - It was filed in 2003, but it does **not** enter `blind/sources/patents-pre2011.json`. The blind corpus has been frozen since run 2 (CURATION-LOG run-2 decision 2).

**Excluded:**

- **DalCor / Montreal Heart Institute WO2020178443A1 family.** It is an ADCY9 patent. ADCY5 appears only inside isoform lists (claims 5, 11, 19).
- **Two "adenylate cyclase type IV" filings.** One has no fetched text.

## Results: registry check of the 35 original nodes

These nodes came from the June PatSnap landscape runs. The original fields are untouched, and each node gained a `registry` block.

- **Families:** the 35 nodes are 27 families. Six families hold 14 nodes, for example family 49914491 holds US9486453B2, US9737531B2 and US20170312275A1. Nothing was merged, because apply-refs matches by number.
- **Akathisia in claims:** 5 nodes in an independent claim, 10 in dependent claims only, 19 not in any claim, and 1 with no claims text (ZA202000193B).
- **The word appears nowhere in the English text in 10 nodes.**
  - For five of them the original wording already said so (iron/RLS, D1, ferritin, α7 nodes).
  - The original wording implies akathisia for two:
    - CA2367015A1: "akathisia among movement-disorder symptoms to treat";
    - WO2017119936A1: "LAI design rationale aligns with reducing akathisia risk".
  - Three are generic: WO2002039988A2, WO2012027825A1, US8318749B2.
- **JP2008115172A** has only a machine translation from Japanese, so its zero count is weak.
- **US6281207B1** (mirtazapine) was recorded as "primary claim". Its registry shows akathisia in dependent claim 3 only.

## What this says about PatSnap as a source

All of these were checked against the registry text:

- **The same family flipped between runs.** Query 1 called the GlyTech family akathisia-primary but unconfirmed. Query 3 excluded it as depression-and-psychosis. Claim 1 of US9486453B2 is "A method for reducing akathisia caused by lurasidone treatment…".
- **It misfiled two patents.**
  - DalCor (ADCY9) was listed as ADCY5-primary.
  - CN109715633A was listed inside the Yahong/Asieris DBH family, but its assignee is Bial Portela.
- **Recall per run is low and varies.** The June runs reported a sparse, complete-looking akathisia space but missed both families added here. Only 3 of the 56 numbers in the three answers were already in `patents.json`.

So PatSnap is useful for surfacing numbers. Its classifications need the registry check this tool performs.

## Unchanged

- No model, edge, score, gate, freeze or manuscript file changed.
- `node tools/preflight.mjs` gives 16 PASS, 4 BLOCKING(maintainer), 0 BLOCKING(fix), the same as before.
- `node tools/curate.mjs` passes with 27 entries.
- `tools/apply-refs.mjs` sees two more pool entries (US20230201205A1, EP1573440B1). No model cites a patent today.
- `patents-targets.json` is not read by any tool.
- PatSnap's prose is not stored anywhere: only the numbers are, per the 2026-09-25 rule against chat-derived content.

## Deferred

**Per-target patent lookups for the KarXT-style drug lane.** These cover what chemical matter exists for a target and who holds it. They wait until the target census has a shortlist. `patents-targets.json` is the pattern for that: DBH and ADCY5 were done now only because the maintainer asked about them by name.
