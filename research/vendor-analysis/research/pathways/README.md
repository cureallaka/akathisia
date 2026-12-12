# pathways — per-compound mechanism graphs

One OpenEvidence **Snow** extraction per vendor-map item (242: 212 compounds + 30 Vendor A pipeline
mechanism classes), rendered one compound at a time in [`../pathways.html`](../pathways.html).
Bulk reagents, supplies and merchandise are out of scope.

> **Watchlist compounds** (`watchlist/`, 2026-10-23): the 40 compounds of the vendor map's "Not on the map"
> watchlist went through the same four turns with the same prompts, in their own data folder so no catalog
> file or count changes. The pipeline tools take that folder from `PATHWAYS_ROOT` (`tools/pathways-root.mjs`;
> unset, they work on `pathways/` as before). Viewer: the "Watchlist" list mode. Details: `watchlist/README.md`.

> **EPS condition graphs** (`conditions/`, schema `conditions/SCHEMA.md` cond-1.0) live alongside the
> compound graphs and are viewed in the same page's `k:` items — six condition graphs (akathisia
> umbrella, tardive dyskinesia, drug-induced parkinsonism, drug-induced dystonia, the EPS family
> relation graph, restless legs as the differential), each asked twice in independent runs (r1, r2)
> with the union shown and agreement labeled model-consistency. `tools/build-conditions.mjs` writes
> `conditions/<id>.json` (base run), `conditions2/<id>.json` (base ∪ replicate) and `data/k/<id>.js`.
> **Joins** (2026-10-16 fix): every node with an ontology CURIE is matched against all compound
> graphs in the same kind family (`_join`), and L0 drug nodes are matched to vendor-map items by
> normalized name, whole-phrase member names and PubChem id → `xrefs.vendor_map`. In this corpus the
> vendor-map join is legitimately empty — the catalog's research chemicals are not the approved drugs
> the condition graphs name (haloperidol, valbenazine, metoclopramide…) — while the CURIE join is the
> real bridge (per condition, e.g. akathisia: DRD2 shared by 18 compounds, SERT 24, HTR2A 21; the
> per-view totals differ because base and merged carry their own joins). The condition overview
> renders both honestly, including "no vendor-map item named among the drugs".

**Target browser** ([`../targets.html`](../targets.html), built 2026-10-16 by `tools/build-targets.mjs` →
`data/targets.js`, zero asks): the reverse index IDEAS.md §3 called for — pick DRD2, SERT, BDNF,
GSK-3β… and see every compound whose graph touches it, with each graph's own edge sign, grade, tier,
via/quant text and citation count, carried as-is. Merge key is kind family + first normalized CURIE
(gene never joins protein; UniProt isoform suffixes stripped); nodes with no usable CURIE stay in a
separate label-only list (grouped for browsing, never identity-joined). `Direct evidence` shows only
compounds with an E1–E3 edge to the target; `ak` marks compounds carrying an akathisia record (v2.1 or v2.2;
`data/targets.js` and `data/dashboard.js` were rebuilt 2026-10-16 after the 122 v2.2 records were attached).
Counts (978 merged targets over 3,741 target-ish node instances; 230 compounds covered; 1,212
label-only nodes in 885 groups) are recomputed from `graphs2` on every build. The three data oddities
the first build flagged (a DRD3 accession inside DRD2's xref union from a combined D2/D3 node; the
retracted hp3 edge carrying the t2 placeholder type `superseded_by_p9_p10`; the all-tied GRIN1 group
displaying the lexically-smallest member label) were pinned to record/node ids, root-caused and
left as-is with measured consumer impact in `TARGET-ODDITIES-2026-10-16.md` — including the 195
all-tie groups / 103-label-reshuffle cost of any label tie-break change (maintainer decision) and the
MPR lane's superseded-source pointer.

**Condition roll-up** (`tools/condition-concepts.mjs` + `tools/build-condition-rollup.mjs` → `data/condition-rollup.js`/`.json`, zero asks; viewer: the "Condition roll-up" mode in `../pathways.html`): 39 curated condition concepts — the 11 EPS buckets copied **verbatim** from `eps-rollup.mjs` (identical ids, so the builder's parity check reproduces every banked bucket count exactly) plus 28 curated concepts over 7 further themes — matched against indication / adverse_effect / clinical_effect / phenotype node labels in all 241 merged graphs (overflow included), each hit carrying its best edge grade (the viewer's GRANK, over all edges touching the node) and when-only hits from edge `condition.applies_when`. Mechanical role per (concept, compound): **T** treats (human E1–E2/O) · **Tp** treats preclinical · **Tv** vendor-claim (E0) · **A** adverse-side · **P** phenotype-only · **W** when-only — the treater-vs-pathway-treater derivation IDEAS §4A asked for. Matching is a hint, not a verdict; polarity lives in the node kind, never in the regex. Self-checks run on every build: graphs2 count, EPS parity vs `data/eps-rollup.json` (mirroring its all-node-kind rule; the kind-filtered payload's only delta is `pram`'s cellular_process-layer parkinsonism text, which still surfaces via its edge condition), structural role consistency, byte-level determinism. Browser checks: `tools/test-condition-rollup-browser.mjs` — roll-up rendering + parity, pick-to-graph highlighting (including the overflow-tier fallback), the `#id?q=term` deep link, the embed overlay's search handoff from the vendor map, and the c/k-mode regression, all at zero console errors. `data/condition-rollup.json` also feeds the evidence dashboard's condition × mechanism matrix.

**Evidence dashboard** ([`../dashboard.html`](../dashboard.html), built by `tools/build-dashboard.mjs` → `data/dashboard.js`, zero asks): the catalog-wide view the per-compound panels can't give — grade distribution and identity mix over all graphs, citation-check totals from `citations-audit2.json` (the first-pass `citations-audit.json` and the akathisia-attachment audits are deliberately excluded and stated as such), a sortable per-compound table, a safety & provenance cross-tab whose qualitative rows quote the vendor `review.md` files verbatim (file:line), the **condition × mechanism matrix** (39 concepts × 18 families aggregated from `data/condition-rollup.json` in the build step; two-family compounds count in each column; a per-concept Σ0 column and the EPS-silent strip — Melanocortin system and Regeneration & tissue repair, robust under both family-membership readings — answer IDEAS §3's EPS-silence question), and the vendor overlap fingerprint (Jaccard over items and families, exclusivity counts). Verified by `tools/test-dashboard-browser.mjs` (own throwaway server; asserts every request stays local; matrix cells are re-derived independently inside the check — 499 nonzero cells agree).

## How the structure was chosen
Before any compound was run, OpenEvidence was asked how to structure a single-compound
biopharmacology graph that a script can parse. Its full answer is in
[`oe-structure-answer.md`](oe-structure-answer.md). Adopted from it:

- **Fixed layers L0–L10**: compound/route → metabolites → targets → transducers → second messengers/ions →
  kinases/effectors → transcription → cellular process → cell/tissue/circuit → phenotype → clinical & adverse.
- **Closed edge vocabulary** with a sign (+1 / −1 / 0); potency, selectivity and dose/route conditions live on edges.
  Dose- or route-dependent target switching = parallel edges with disjoint `condition.applies_when`.
- **Evidence grade on every edge**: E1 human RCT/meta-analysis · E2 human mechanistic · E3 in vivo animal ·
  E4 in vitro · E5 computational · E6 inferred · E0 unverified vendor claim. E1–E4 require a citation.
- Ontology-anchored IDs (PubChem/ChEBI, UniProt/HGNC/GtoPdb, GO, UBERON/CL, HPO, MONDO, MedDRA).
- Special cases: blends (`component_of`), prodrugs (edges start at the active species), mechanism classes
  (`exemplar_of`), vendor-only names (one E0 edge to a `no_verified_mechanism` placeholder).
- Legibility caps: ≤ 8 nodes per layer, ≤ 40 nodes, ≤ 60 edges; the rest goes to `overflow` (kept; the viewer draws it faded under "All tiers", since after the finalize pass it is all minor detail).

Changed from Snow's proposal: `delivers` (formulation → compound), `increases_level`/`decreases_level`,
metabolizing enzymes in the edge's `via` field instead of as backward "feedback" nodes, a `catalog_check`
block (Snow audits the vendor-map note), and — from schema 1.2 — citations as `{id, title, year}`.

## Why citations are verified separately
Snow's own worked example cited six PMIDs; three resolved to unrelated papers (a TB immunoassay, a
lamotrigine study, an SIV paper). The pilot confirmed the pattern: the model often knows the paper but not
its identifier. So `tools/resolve-cites.mjs` checks every citation against PubMed/Crossref:

| status | meaning | graph |
|---|---|---|
| verified | ID resolves and its title matches the claimed title | normal |
| repaired | claimed ID wrong/missing, claimed title found → ID replaced | normal |
| relevant / on_topic | (schema 1.1 string cites) resolves and shares terms with the edge / the compound | normal |
| label | regulatory label reference | normal |
| mismatch / not_found / no_overlap / unresolved | failed | edge drawn amber-dotted as unverified |

`retrieved` additionally marks citations that are in OpenEvidence's own reference list for that answer.
The pilot items (selegiline, BPC-157, Declozindol, GLOW stack, CXXC5–DVL inhibitor) ran on schema 1.1
(string citations, heuristic relevance check); everything else on 1.2.

## Second pass (gap audit + literature check)
A test on five items found the first pass is clean but incomplete. OpenEvidence, asked blind to audit its own
graph, is good at tightening: it caught mis-attributed citations and over-graded edges, and it adds
mechanism-level inferences. It misses much of the small and non-English literature, though. Pinealon's
serotonin paper names the peptide only as "Glu-Asp-Arg". Given the papers, it judges them well. So each item
gets two more turns in its own OpenEvidence thread (`tools/pass2.mjs`, state in `pass2-state.json`):

1. **Blind audit** (`AUDIT_PROMPT.txt`): search deeper and return only a patch (add_nodes, add_edges, revise,
   retract, searched_not_found). It lists no specific gaps, so nothing is suggested to it.
2. **PubMed sweep** (`tools/sweep.mjs`): search by name, aliases and sequence (for classes and blends, their member
   compounds), drop anything already cited, and rank the rest. Novel topics count most (neuropsychiatric,
   molecular or adverse topics the graph does not mention yet). Large literatures are searched in three topic
   slices. Excerpts are the abstract sentences that name the compound.
3. **Literature turn** (`LITERATURE_PROMPT.txt`): the uncited papers as a follow-up, with a verdict required for
   each (used / rejected, and why). It is skipped when nothing uncited turns up.

Patches (`patches/<id>.t2.json`, `.t3.json`) never modify `graphs/`. `tools/apply-patches.mjs` layers them onto
a copy in `graphs2/`, marking additions (`_p2`), revisions (`_rev`, with old and new value, reason and
citations) and retractions (`_retracted`; kept and drawn struck through). Citations from patches are verified
like the rest (`citations-audit2.json`). The viewer's pass selector shows the first pass, both passes, or the
second-pass changes alone. Raw answers are in `audit/raw/`, sweeps (with the exact prompt sent) in `audit/sweeps/`.

```
cmd /c "node tools\supervise.mjs --job pass2 [--wait-pid <runner pid>] >> supervise.log 2>&1"
node tools/pass2.mjs --status          # remaining / waiting / finished counts
```

## Third pass (finalize + akathisia relevance)
`tools/pass3.mjs` (state in `pass3-state.json`, log `pass3.log`) continues each thread twice more. All
finalize turns run before any akathisia turn.

- **t4 finalize** (`FINALIZE_PROMPT.txt`, filled per item with that item's own loose ends):
  - E1–E4 edges whose citations all fail the check;
  - revisions that could not be applied;
  - schema errors;
  - a re-tier into a readable core (primary + secondary of at most 40 nodes and 60 edges; unlisted edges become minor);
  - reconciled contradictions between turns.

  `apply-patches.mjs` applies it like the other patches. The re-tier sets `tier` and keeps the old one in
  `_tier0`; a core edge left in overflow moves into the graph. A finalized compound opens at
  "Primary + secondary" unless the viewer picked a tier.
- **t5 akathisia relevance** (`AKATHISIA_PROMPT.txt`), following the finalize answer. It assesses, aimed at
  persistent and post-withdrawal akathisia (not "drugs that cause less akathisia"):
  - relation, persistent and acute role;
  - mechanisms tied to graph node ids;
  - biomarkers;
  - a repurposing verdict with the study that would test it;
  - human reports.

  It is saved to `akathisia/<id>.json`, attached to the merged graph, and citation-checked like everything
  else (keys `ak~...`). It appears in the viewer's overview and in the cross-compound table `../akathisia.html`.

  **Status: the akathisia turn was dropped on 2026-10-03** — its fixed categories
  (`treats | causes | worsens | none_known`) force a direction on every compound, and an open, neutral question
  would be needed instead. 38 answers had been collected before that and are archived in
  `audit/akathisia-archived/` (never citation-checked). `tools/build-akathisia.mjs` turns them into
  `../akathisia-data.js`, which the restored cross-compound table `../akathisia.html` displays as a clearly
  labeled archive. `pass3.mjs` still supports `--turns t4,t5` if the pass is ever redesigned and re-run.

  2026-10-14 update: the 38 archived answers **are now citation-checked**
  (`citations-akathisia-archive.json`, `EPS-AKATHISIA-CITECHECK-2026-10-14.md`; 762 uses — verified 434,
  repaired 296, label 17, mismatch 4, not_found 11; existence is not support) and
  `tools/build-akathisia.mjs` carries per-record cite stats when that file exists. The redesigned
  **schema v2 is pre-registered** (`AKATHISIA_SCHEMA_V2_REGISTRATION.md` + `AKATHISIA_PROMPT_V2.txt`;
  runner: `node tools/pass3.mjs --turns t5 --t5-prompt AKATHISIA_PROMPT_V2.txt` — v1 stays the default
  prompt), with the hints-first candidate list in `EPS-ROLLUP-2026-10-14.md` / `data/eps-rollup.json`
  (118 EPS-touched compounds of 241 with graphs). Execution handoff:
  `../HANDOFF-EPS-OPUS-2026-10-14.md`.

  2026-10-16 update (consumer note, zero asks): the banked v2.1 corpus holds 203 `not_studied` states
  that actually carry negative-existence findings (163 cited / 40 uncited; `tools/negexist-audit.mjs` →
  `NEGEXIST-AUDIT-2026-10-16.md`). `../akathisia-v2.html` now renders a **⌀ absence-evidence** marker on
  exactly those state cells (Amendment v2.2's consumer note: cited ones read as negative-existence
  documented, uncited ones as the weakest form). The flags are derived **client-side in the page** with
  the audit's rule; `tools/test-akathisia-v2-browser.mjs` verifies the page's derivation against an
  independent Node-side re-derivation.

  2026-10-16 later (runbook executed — see `SESSION-REPORT-2026-10-16.md` Addendum 7): after the maintainer
  connected the OE-2 relay, the v2.2 probe passed full acceptance (side-car) and the **122 never-asked
  ids were asked under schema v2.2** and attached — the cross-compound table now carries **241 records**
  (119 banked v2.1 kept byte-identical, verified against the frozen handoff bundle; 122 v2.2, whose
  `not_studied` states have empty findings arrays, `studied_not_found` states all carry cited
  null-findings, 138 findings flag `absence:true`; one residual, `selank/withdrawal`, is documented in
  the session report, not repaired). `akathisia-v2-data.js` was therefore regenerated (241 rows) — the
  sealed v3 rank build's live-inventory pin now refuses (`rank-akathisia-v3.mjs --check`), the same
  documented post-v3-evolution class as `test-rank-v3-build.mjs`; re-sealing v3 against the 241-record
  corpus is a maintainer decision. The byte-pin that mattered earlier (no derived fields emitted into the
  export) remains in force as a builder rule.

```
cmd /c "node tools\supervise.mjs --job pass3 [--wait-pid <runner pid>] >> supervise.log 2>&1"
node tools/pass3.mjs --status
node tools/pass3.mjs --preview --only seleg     # print the finalize prompt an item would get
```
Regulatory labels count as valid sources in any of Snow's spellings (`LABEL:x`, `DOI:x-label`,
"... [US FDA label]").

## Adding items later
New vendor-map entries get the same four turns in one thread: t1 graph, t2 audit, PubMed sweep + t3 literature,
t4 finalize. They need no t6, because the sweep was already fixed when they ran, so their t3 uses the corrected
search. The akathisia turn stays dropped. The 9 Vendor C additions of 2026-10-03 (`nrp2945`, `pt00114`,
`cbt101`, `hdap2`, `ariacf3`, `ma5`, `crocin`, `breti`, `sana`) ran this way.
```
node tools/build-manifest.mjs                          # after adding the entries to ../vendor-map.html
node tools/batch.mjs --only id1,id2                    # t1
node tools/pass2.mjs --only id1,id2                    # t2, sweep, t3
node tools/apply-patches.mjs && node tools/resolve-cites.mjs
node tools/pass3.mjs --only id1,id2                    # t4 (reads graphs2/ and citations-audit2.json)
node tools/apply-patches.mjs && node tools/resolve-cites.mjs && node tools/build-data.mjs
```
Every runner counts only its own asks toward the hourly budget; the ask log is shared.

Check each new item's sweep terms before its literature turn (`sweepTerms` in `tools/sweep.mjs`; the terms are also
logged in `pass2-state.json`). Some names search badly:
- a chemical name in parentheses is dropped as a note ("CBT101 (dodecyl creatine ester)");
- Snow reorders words ("creatine dodecyl ester", 0 hits);
- an acronym is ambiguous ("SANA", 683 hits; "MA-5", 387).

`sweep-terms.json` fixes them per item id with `add`, `drop` and, for an ambiguous acronym, a full PubMed `query`.
On 2026-10-03 it corrected cbt101, sana, ma5, ariacf3 and breti. MA-5's first literature turn had used the faulty
list. It is kept in `pass2-state.json` under `history` and was re-asked on the corrected list.

## Files
- `items.json` — the 242 items with vendor-map context (`tools/build-manifest.mjs`)
- `PROMPT_TEMPLATE.txt` — the per-item Snow prompt (≤ 6,000 chars with context)
- `raw/<id>.md` — Snow's answer; `raw/<id>.citations.json` — OE's retrieved references
- `graphs/<id>.json` — the parsed graph; `state.json` — batch state (article ids, timings)
- `citations-audit.json`, `cite-cache.json` — citation verification
- `data/index.js` + `data/c/<id>.js` — the viewer's data: a small index plus one file per compound (first pass and
  merged second pass), loaded when opened (`tools/build-data.mjs`)
- `data/terms.js` — per-compound condition/effect labels (indications, adverse effects, clinical effects,
  phenotypes); the vendor map's condition deep search reads it
- `data/condition-rollup.js` + `data/condition-rollup.json` — the condition roll-up payload (39 concepts ×
  2,429 compound links with roles and best grades; `tools/condition-concepts.mjs` + `tools/build-condition-rollup.mjs`)
- `data/dashboard.js` — the evidence dashboard's payload (catalog evidence mix, per-compound rows, safety
  cross-tab, vendor fingerprint; `tools/build-dashboard.mjs`)
- `data/pipeline.js` — the pipeline kanban's payload: the 30 Vendor A mechanism-class cards with stage,
  families (map colors, both theme variants), vendors and map notes, grabbed from `vendor-map.html`'s own
  `P` array (`tools/build-pipeline.mjs`; deterministic)
- `data/sweeps.js` — the sweep-mined topics payload: 336 canonical sweeps over 240 compounds with excerpts and
  citations as stored, 40 curated regex topics, and the graph-absence cross-check (`tools/build-sweeps.mjs`;
  deterministic)

## Re-running
Check scripts that used to overwrite banked acceptance records now write to the OS temp dir unless given
`--bank` (2026-10-16): `test-rank-browser.mjs`, `test-rank-v3-browser.mjs`, `test-rank-v3-build.mjs`,
`verify-rank-v3-preservation.mjs`. `eps-rollup.mjs` writes a new dated `EPS-ROLLUP-<date>.md` on every run.
```
node tools/batch.mjs --concurrency 6 --gap 45     # resumable; skips items already done
node tools/resolve-cites.mjs
node tools/build-data.mjs
node tools/build-condition-rollup.mjs             # after any graphs2 change: refreshes the roll-up panel + dashboard matrix input
node tools/build-dashboard.mjs                    # refreshes the evidence dashboard (reads graphs2 + citations-audit2 + the rollup)
node tools/build-pipeline.mjs                     # after any vendor-map pipeline-card change: refreshes pipeline.html
node tools/build-sweeps.mjs                       # after any audit/sweeps change: refreshes sweeps.html (deterministic)
```
`batch.mjs --only id1,id2` re-runs chosen items (delete their `state.json` entries first).
OpenEvidence throttles an account at ~50 asks per rolling hour (HTTP 429 `throttled`), shared with every other
session on the account. The batch reads the live all-session count from the MCP's `ask_log`
(`~/.openevidence-mcp/db/oe.sqlite`) and asks only while it is under `--hour-budget` (default 42, leaving room for
other sessions). On a 429 it backs off at least 3 min and retries the same item; it halts only after 12 throttles
in a row or on any other ask error.

Unattended (survives a closed chat): run the supervisor detached. It refreshes `data.js` every 15 min
(`reparse` → `resolve-cites` → `build-data`) and restarts the batch after it stops: 60+ min after a pool
refusal, 5 min after other ask errors. It quits after 4 runs in a row that ask nothing. Logs: `supervise.log`.
```
cmd /c "node tools\supervise.mjs [--wait-pid <running batch pid>] >> supervise.log 2>&1"
node tools/reparse.mjs            # re-parse every raw/*.md with the current parser (safe while the batch runs)
```

Answer defects the parser now handles:
- **Dropped closing quote** (`"value": ">=10, "unit"`): repaired in place.
- **Answer cut off mid-JSON**: OpenEvidence sometimes stops streaming at ~28 KB and still reports `success`
  with no reference list, and a forced re-fetch returns the same text. The graph is recovered up to the last
  complete element and flagged `_truncated` (amber dot in the viewer). The item gets status `truncated` and is
  re-asked on the next batch run.
- **Note-only overflow edges** (`{id, note}`): moved to `overflow.notes`, shown as "Left out of the graph by Snow".

Each item is asked at most 3 times by default (`attempts` in `state.json`; `--only` ignores the cap). A re-ask
never overwrites the previous answer: it moves to `raw/first-attempt/`.

*Mechanism research only — the graphs are not dosing or medical guidance, and every OpenEvidence claim is
graded, cited and verified rather than taken as fact.*
