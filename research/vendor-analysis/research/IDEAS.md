# IDEAS — what the vendor-analysis data can already do, and what each next step costs

> **Status 2026-10-16 (audit pass; the text below is the 10-13/10-14 original).** §3 is fully built
> (roll-up, matrix, dashboard, target browser, watchlist, pipeline board, exports, sweep topics, both
> small mechanics). §4A's treater-vs-pathway-treater split is done offline (roll-up roles); its redesigned
> ask and §4C "finish t5 as-is" are superseded by the v2.1/v2.2 records (all 241 compounds). §4B: the six
> EPS condition graphs exist; `disease-map.html` and non-EPS conditions were not built (off-mission per
> the 10-14 review). §4C's one-ask catalog verdict stays unbuilt (it would force a direction). Numbers in
> §1 are 10-13 values; current counts: 39 unverified items, 241 merged graphs, 241 akathisia records.
> See `README.md` and `AUDIT-2026-10-16.md`.

*Written 2026-10-13, after wiring up search highlighting and the akathisia archive. This file is the
"remember what we can do" list: every idea below is grounded in what is already on disk.*

**Where things live:** the whole project is at `<home>\akathisia\vendor-analysis\` (moved there with the
other wings on 2026-12-11; on the Desktop from 2026-10-21, when it came back from `<archive>`; it had
been moved off the Desktop into <archive>, and the map was still edited on the Desktop on 10-07). Moving the folder keeps everything working: it is all relative paths.

---

## 1. What exists on disk right now (the raw material)

| Asset | Size / numbers |
|---|---|
| Vendor map (`vendor-map.html`) | 6 vendors, 18 mechanism families, 242 items (212 compounds + 30 pipeline mechanism classes), 40 with an unverified flag, hand-written pharmacodynamic text on every item |
| Merged pathway graphs (`pathways/graphs2/`, 242/242 ready) | **14,181 nodes (+773 in overflow) · 18,007 edges (+404)** — every edge typed, signed, tiered, dose/route-conditioned where relevant |
| Evidence grades on edges | E1 1,440 · E2 1,653 · E3 7,302 · E4 5,900 · E5 59 · E6 1,482 · E0 108 — i.e. **10,345 edges are human/animal-lit-backed (E1–E3 = 10,395)** |
| Citation verification (2nd pass) | 23,543 checks: 11,344 verified, **11,176 repaired** (claimed ID wrong/missing, title found → ID replaced), 465 label, 335 relevant/on-topic, **223 failed** (0.9%) — the resolve-cites pipeline is itself an asset |
| Condition vocabulary | 5,385 condition/effect/phenotype labels in main graphs: 997 indications · 1,516 adverse effects · 877 clinical effects · 1,995 phenotypes (plus overflow), all indexed per compound in `pathways/data/terms.js` |
| Second-pass provenance | 339 PubMed sweeps with compound-naming abstract excerpts (`audit/sweeps/`), per-turn patch counts, "papers judged used/rejected", "searched but not found" lists |
| Akathisia pass archive | 38 answers (7 worsens · 8 both · 7 may_treat · 16 none_known), collected before the pass was dropped 2026-10-03; 204 compounds never asked |
| Vendor site captures | 5 captured storefronts + Telegram list: products.csv, review.md, raw HAR HTML |
| Watchlist | the comment block in `vendor-map.html`: 40+ unmapped compounds, live retail leads, 8 audited candidate vendors |

## 2. Shipped today (2026-10-13)

1. **Search now shows where a term matched — in both apps.**
   - `pathways.html`: the left filter is a real search. Matching nodes get an amber ring in the graph, matching
     edges a dashed amber ring at their midpoint, every occurrence in the right detail panel is `<mark>`ed
     (summaries, notes, mechanism chains, akathisia text, second-pass notes), the matches are listed at the top
     of the panel with **click-to-jump** (it centers the graph on the node), and hits in the compound list are
     marked. Search "dyskinesia" on selegiline and you land on the dyskinesia nodes. Matches are computed over
     the whole record including overflow, so they survive tier/evidence/pass switches; hidden matches are counted.
   - `vendor-map.html`: named matches (name/mechanism text) keep their dots lit and get an amber dashed ring on
     the map; sidebar rows show the matched snippet under the name; the compound card marks the matches.
2. **Condition deep search on the map.** Searching a condition that appears nowhere by name — dyskinesia,
   akathisia, schizophrenia — used to return "No matches". Now a second sidebar group, **"In their pathway
   graphs"**, lists the compounds whose extracted graph mentions the term in a condition/effect node (from
   `pathways/data/terms.js`), each with the matching labels as a snippet. The map lights those compounds too.
   Hard numbers: dyskinesia 43 compounds, akathisia 13, dystonia 8, tardive 10, parkinson 73, schizophrenia 48,
   anxiety 121, depression 194, insomnia 59, seizure 56, obesity 36.
3. **`akathisia.html` restored** — the cross-compound akathisia table, built from the 38 archived t5 answers by
   the new `pathways/tools/build-akathisia.mjs` (no OpenEvidence asks). Clearly labeled as an archived pass:
   the turn was dropped 2026-10-03 because its fixed categories force a direction on every compound. The dead
   `akathisia.html` link in the pathway viewer now resolves, and the viewer's footer links to the table.

## 3. Implementable from existing data — no OpenEvidence asks needed

Sorted roughly by payoff per effort. **S** ≈ an hour, **M** ≈ an evening, **L** ≈ a project.

- **[M] Condition roll-up panel.** A toggleable left-panel mode in `pathways.html` that groups compounds by the
  conditions in their graphs instead of by family: pick "Dyskinesia" → 43 compounds, each row showing the exact
  node (indication vs adverse effect vs phenotype) and the evidence grade of the edges that mention it. All of
  it derives from `terms.js` + the graphs; no asks. This is the poor-man's disease pass and it exists today.
- **[S] EPS as its own category — now.** Extrapyramidal syndromes are a *condition* family, so it belongs on the
  condition axis, not the mechanism axis. But a first slice is free: a curated term list (akathisia, dystonia,
  dyskinesia, tardive dyskinesia, parkinsonism, bradykinesia, tremor, rigidity, rabbit syndrome…) rolled up
  across all 242 graphs into one "EPS & motor side-effects" view with per-compound EPS exposure. The akathisia
  archive (38 records) slots straight into it.
- **[M] Condition × mechanism matrix.** Every condition label crossed with the 18 mechanism families — "which
  pharmacologies touch dyskinesia at all", "which families never mention EPS". Pure aggregation; would already
  answer 'is there a mechanism family that is EPS-silent'.
- **[L] Compound–condition edge join.** Compound graphs end at condition nodes (L9/L10); a condition graph (see
  §4) starts at the condition. Matching condition nodes by label/ontology ID (HPO/MONDO are already requested in
  prompts) would let a compound's clinical layer attach to a condition's phenotype layer — the structural basis
  for "actual condition treater vs pathway treater" *without* asking Snow again.

### Cross-compound roll-ups (the map only shows one compound at a time today)
- **[M] Target browser.** 1,172 target_protein nodes with GtoPdb/UniProt IDs → a reverse index: pick DRD2,
  HTR2A, TAAR1, OX2R, TrkA… → every compound whose graph touches it, with edge sign and evidence grade. The
  single most useful view that doesn't exist yet.
- **[M] Evidence-quality dashboard.** Per compound and catalog-wide: E1–E6/E0 mix (bars already exist per
  compound in the viewer — aggregate them), citation repair rate, E0/vendor-claim edges, unverified-identity
  nodes (292 unverified + 103 unknown). Would quantify "how solid is this gray-market catalog really".
- **[S] Safety cross-tab.** Withdrawn/toxic + flagged + E0 edges + interaction-relevant co-listings (the MAOI
  adjacency problem Vendor F's review already calls out) as one sortable table.
- **[M] Vendor overlap & fingerprint.** Compounds sold by N vendors is already computed; add vendor×vendor
  Jaccard over items and over families, and a "which vendor sells what no one else does" list.
- **[S] Watchlist panel.** The comment block already reads like a data file: unmapped compounds (Navacaprant,
  Zelquistinel, SB-206553…), live retail leads (unlisted store, unlisted store), candidate vendors. Promote it to a real
  sidebar section ("Not on the map") instead of a comment only the code reads.
- **[S] Pipeline kanban.** The 30 Vendor A mechanism classes carry stage (Synthesis→Optimization→Funding→Release);
  one small swim-lane view.
- **[S] Export buttons.** The map and viewer already hold structured state; "export current view as CSV/JSON"
  is trivial and makes every roll-up above shareable.
- **[M] Sweep-mined topics.** `audit/sweeps/` holds 339 PubMed sweeps whose excerpts name each compound — a
  "what the literature we already found says" digest per compound, and a cross-compound topic index (which
  neuropsychiatric topics recur across compounds but are absent from graphs).

### Small mechanics
- **[S] Deep search in the embedded overlay**: the right-click pathway overlay inherits the map's search term
  (one `postMessage` field) so a condition search lands pre-highlighted inside the graph.
- **[S] Highlight-on-load from the URL**: `pathways.html#seleg?q=dyskinesia` → open selegiline with matches
  pre-computed (the machinery now exists).

## 4. OpenEvidence passes — the decision menu

What any pass costs: ~50 asks/hour shared across sessions (the batch leaves headroom at 42), Snow answers in
5–15 min, ~242 items = roughly a supervised day for a full per-compound pass. Passes are resumable and the
supervisor (`tools/supervise.mjs`) survives a closed chat.

The distinction is already **derivable** for conditions with vocabulary in the graphs: a compound is an
*actual treater* of condition C when C appears at its clinical layer with E1–E2 support (indication/clinical
effect nodes), a *pathway treater* when C appears only via mechanism/phenotype nodes or E3–E6 edges. That's a
build-data aggregation, not an ask — worth building first, because it tells you **which compounds a pass would
actually change the verdict for**.

- open question form: *"list the conditions this compound is documented to treat, cause or worsen, with grade
  and citations; empty list if none"* — a neutral inventory instead of a forced verdict on one preset condition;
- or keep per-condition but make the pass **two-sided and sparse**: ask only about conditions the graph already
  hints at (its own indication/adverse nodes), so `none_known` answers mostly never get asked;
- and drop the per-compound habit: a single ask naming 10 compounds per condition is often enough for a
  triage table (cheaper, less precise, fine for a first sort).

This is the highest-ceiling idea on the list, and it composes with everything above. Shape:
- **One OE ask per condition** (not per compound): "produce the graph for condition X" with the same closed
  vocabulary and citation rules the compound pass uses — the parser, citation checker, patch layering and
  viewer all already exist and are condition-agnostic.
- **Layer inversion**: condition graphs read top-down from the condition — L0 condition → L1 phenotype domains →
  L2 circuits/cell types → L3 cellular process → L4 transcription → L5 effectors → L6 messengers → L7 targets →
  L8 endogenous ligands → L9 drugs/classes (approved · repurposing candidates · gray-market items from the map)
  → L10 biomarkers/clinical measures. That is exactly the compound schema mirrored, so **compound graphs and
  condition graphs share layers 2–10** and can be joined at matching ontology IDs (HPO/MONDO/HP codes are
  already requested in the compound prompts).
- **Starter set (10–15 asks for a first slice)**: Akathisia (the umbrella), Tardive dyskinesia, Dystonia,
  Drug-induced parkinsonism, Schizophrenia, Major depressive disorder, Bipolar disorder, Generalized anxiety,
  Insomnia disorder, Narcolepsy, Obesity/T2D, MASH, ALS. Cancer is not one condition — slice by tumor type when
  you get there. DSM-5-TR anchoring for the psychiatric ones (criteria domains as L1 nodes), MONDO/HPO IDs for
  the rest.
- **Viewer integration**: a second dataset directory (`conditions/`), the left panel gets a
  **Compounds ▾ / Conditions ▾** toggle (it's the same list/detail/graph machinery — the schema is identical),
  and `disease-map.html` clones the vendor-map ring: condition families around the rim (EPS, Psychosis, Mood,
  Anxiety, Sleep, Metabolic, Neurodegenerative…), individual conditions as points, and the **compounds placed
  by the §3 join** — so the EPS ring slice shows every mapped compound with an EPS edge, colored by whether the
  link is causal (causes/worsens) or therapeutic. "EPS is its own category" falls out of that ring naturally —
  as a condition family, which is where it belongs.
- **What it adds over the free roll-up**: causal structure (the *why* of each compound–condition link, graded
  and cited), comorbidity/etiology edges between conditions, and biomarkers — none of which live in compound
  graphs. If the disease map is the goal, the pass is justified; if the goal is "sort the catalog by condition",
  §3 + §4A does 80% of it for free.

### C. Cheap top-ups (any order, independent)
- **[~204 asks, a day] Finish the t5 pass as-is** for the never-asked 204 — only worth it if you accept the
  forced-direction caveat; the archive page would flip to full coverage.
- **[~1 ask] A "catalog verdict" ask**: give Snow the 242-item list with families and ask for a treaters-vs-
  probes sort per condition of interest — a triage table for the price of one ask, refine later.
- **[0 asks] Citation-check the 38 archived akathisia answers** — resolve-cites already supports the `ak~` keys;
  they were simply never run. An evening of CPU, no OE load, upgrades the archive page from "unverified
  citations" to checked ones.

## 5. If I were picking the order

1. **Build the condition roll-up + treater/probe classification from existing graphs** (§3 first two bullets +
   §4A derivation) — free, and it reshapes how the whole catalog can be browsed. It also produces the evidence
   for whether a condition pass (B) would pay for itself, which compounds it would change, and which conditions
   the vocabulary already covers.
2. **Target browser + evidence dashboard** (§3) — the other two views the data is visibly aching to support.
3. **Then decide the disease pass with numbers in hand** — my bet: a 12-condition starter pass (§4B) is the
   first OE spend that's clearly worth ~15 asks, because it buys structure the roll-ups can't approximate, and
   it reuses every tool you already built. Run it *after* 1, so the join targets the conditions the free data
   under-covers (EPS umbrella first).
4. Citation-check the akathisia archive (§4C) whenever there's idle time — it makes the restored table trustworthy.

*Everything in §2–§3 is file-local and works from disk; nothing in this list requires touching the OE account
except §4.*

---

## 6. Decision record — 2026-10-14 (prep session, zero OpenEvidence asks)

- Prep built offline (zero asks): `pathways/tools/eps-rollup.mjs` → `pathways/EPS-ROLLUP-2026-10-14.md`
  + `pathways/data/eps-rollup.json` — **118 EPS-touched (99 clinical-layer) / 123 EPS-silent**, and
  `astr2959` has no graph at all; `pathways/tools/cite-akathisia-archive.mjs` → the 38 archived t5
  answers citation-checked (762 uses: verified 434 · repaired 296 · label 17 · mismatch 4 ·
  not_found 11) with `tools/build-akathisia.mjs` now carrying per-record cite stats;
  `pathways/AKATHISIA_SCHEMA_V2_REGISTRATION.md` + `pathways/AKATHISIA_PROMPT_V2.txt` pre-registered
  (probe trio: seleg / ara290 / 5ht2c, five acceptance criteria); `pass3.mjs` gained an additive
  `--t5-prompt` argument (the dropped v1 prompt stays the default).
- Execution handoff: `HANDOFF-EPS-OPUS-2026-10-14.md`.