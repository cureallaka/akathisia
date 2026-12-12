# vendor-analysis — research-chemical vendor catalogs, mechanism graphs, akathisia evidence lane

Six research-chemical vendor catalogs were captured and reviewed, every catalog item got a per-compound
mechanism graph from OpenEvidence with PubMed-checked citations, and an akathisia evidence lane was
built on top of those graphs. **HYPOTHESIS LANE — mechanism research only; not evidence, not treatment
guidance.** A checked citation exists; it does not prove the claim it is attached to.

Almost everything here was produced by LLM sessions (GLM 5.3 Flash on DeepSeek Harness, Opus 5.5, and a
GPT-latest review route for the v3 rank). The 2026-10-16 audit (`AUDIT-2026-10-16.md`) re-ran every test
and builder and checked 277 doc claims against the data; corrections are folded into this file.

The follow-up refinement pass fixes lost absence flags, duplicated MPR evidence counts, physiologic
“depression” matches, and legacy overwrite hazards. See `REFINEMENTS-2026-10-16.md` for changes,
validation, and the backup location. The evidence table now filters by source schema; the rank page
explicitly discloses its 119-of-241 coverage and supports links to individual reviewed records.

Run the current offline checks from this folder:

```
node pathways/tools/check-project.mjs
node pathways/tools/check-project.mjs --browser
```

The browser option uses private local servers and an installed Chrome/Edge, verifies four viewer
suites, and leaves browser reports in temporary storage. It does not rebuild or re-seal the ranking.
Historical v2 tests and the sealed 119-input rebuild checks remain separate from these current checks.

## Start here

Open **`index.html`** — a start page that links every viewer with its status. Every viewer's header also
has a **Pages ▾** menu with the same entries and status chips. The menu is one byte-identical block per page;
`pathways/tools/test-page-nav.mjs`, run by `check-project.mjs`, fails if a copy drifts or falls out of step
with `index.html`, so a new or re-statused page goes into `index.html` and all twelve menus together.
Light/dark is one preference for every page. Pages open dark unless the reader chose light on any page.
The choice is stored once as `va-theme` by a shared block in each page's head, so the first paint is already
in that theme. A page's own key from before 2026-10-17 is still read when no shared choice exists yet.
`test-page-theme.mjs` checks the block and that no page keeps a key of its own.
The pages load local data files only, so serve the folder rather than opening files directly:

```
python -m http.server 8766 --bind 127.0.0.1 --directory <home>/akathisia/vendor-analysis
```
(the local preview configuration entry `vendor-analysis-archive` runs exactly this and keeps its old
name; the `vendor-analysis` entry serves the same folder on 8765, the port `serve-rank-v3-preview.mjs`
also uses.) That serves the wing root, which holds only two shortcuts: its `index.html` and
`vendor-map.html` forward to the real pages in `research/`, so every page is at `/research/<page>.html`.

| Page | Status | What it is |
|---|---|---|
| `vendor-map.html` | current | 6 vendors, 242 items (212 compounds + 30 Vendor A pipeline classes), 18 mechanism families |
| `pathways.html` | current | one compound's L0–L10 mechanism graph at a time; EPS condition graphs; condition roll-up; the 40 watchlist compounds |
| `targets.html` | current | reverse index: target → every compound whose graph touches it |
| `dashboard.html` | current | catalog-wide evidence mix, citation checks, condition × family matrix, vendor overlap |
| `sweeps.html` | current | topics in the second-pass PubMed sweep excerpts |
| `pipeline.html` | current | the 30 Vendor A R&D cards as lanes |
| `akathisia-v2.html` | current | 241 akathisia evidence records (119 schema v2.1 + 122 v2.2), per state; each row shows its schema |
| `claim-support.html` | current, **partial** | does the cited abstract state the claim? — every withdrawal / chronic-persistent finding (two seats, incl. a cross-family fill for the abstained batch) and mechanism chain (two seats, cross-family); all 679 sent pairs double-read |
| `akathisia-rank.html` | current, **partial** | v3 evidence-coverage rank — sealed on the 119 v2.1 records; the 122 v2.2 records are not ranked |
| `akathisia-mpr.html` | hypothesis | mechanistic prior rank; two of its three engines come from the sealed mechmap comparator reports |
| `akathisia-rank-v2.html` | superseded | rubric-v2 rank; scored "no akathisia seen" as anti-akathisia (known-wrong, kept for lineage) |
| `akathisia.html` | archived | the 38 fifth-turn answers collected before that pass was dropped on 2026-10-03 |

## Open decisions (maintainer)

1. **v3 rank vs the 241-record corpus.** The 122 v2.2 records are unranked; extending or re-sealing v3
   needs the paid GPT-latest review route. Its `--check` refuses on the live inventory until then.
   (Its acceptance records were restored 2026-10-16 from a sandbox reproduction; see the v3 section.)
2. **MPR lane and the sealed comparator.** `pathways/rank/mpr/` used `SEALED-mechmap-comparator-2026-10-04`
   (`cleanslate/deliverable/REPORT-v8.md`, `lab/deliverable/REPORT-v3-39.md` + notes) as scoring engines.
   The comparator is spent (mechmap P6, 2026-10-12), but the read is not logged in cureallaka
   `registry/sealed-exposures.json`, and the MPR outputs must stay out of cureallaka mechmap cycles, where
   the comparator is held-out evaluation input. Options: log + keep as a labelled hypothesis page,
   re-extract from the accepted versions (lab v3.40, cleanslate v11), or retire the lane.
3. **OpenEvidence saved chats** from the 10-14 to 10-16 runs are listed in
   `pathways/akathisia-v2-forget-queue.tsv` (241 threads) and `pathways/akathisia-v22-forget-queue.tsv`
   (3 probe threads); deleting them in the OE UI frees the account's saved-chat cap.
4. ~~v2-era rank tests~~ — **decided 2026-10-16: kept in place as lineage, not current checks.**
   `test-rank-evidence.mjs` (22/23: the live rank file is now v3), `test-rank-build.mjs` (its pinned
   `akathisia-v2-data.js` was rebuilt at 241 rows) and `test-rank-browser.mjs` (the archived v2 data has no
   per-state status field) are named by path in the banked v3 reproduction logs and `rank/TOLERABILITY.md`,
   so they are neither moved nor edited. `check-project.mjs` does not run them; their failures are expected.
5. Carried over: memantine / amantadine / magnesium records; the designed-but-unauthorized OE calibration
   pass; the GRIN1-class label tie-break, the mixed-node xref annotation and the hp3 type cleanup
   (`pathways/TARGET-ODDITIES-2026-10-16.md`).
6. ~~**Governance**: this folder sits outside every repo rule and is not under git (whole-program review
   2026-10-16, item 5) — fold it into a repo or close it.~~ — **done 2026-10-16 (GLM 5.3 Flash on DSH,
   repo pass)**: the folder is now a standalone local git repository (branch `main`). Byte-safe local
   config (`core.autocrlf=false`, `core.longpaths=true`); every artifact is tracked except OS junk —
   `.gitignore` documents why. Commit after each verified pass; no history rewrite.
7. **Claim-support follow-ups** (`pathways/audit/claim-support-2026-10-16/`) — **first two done 2026-10-16 (GLM pass)**:
    the abstained `t1-01` batch was filled by seat C (GLM 5.3 Flash on DSH, cross-family; A–C agree 24/41) and the
    mechanism chains gained a second seat (seat C; A–C agree 475/517 = 92%), so all 679 sent pairs are double-read.
    Still open: the **529 condition-inventory pairs are not checked**. Banked records are not corrected — the wrong
    Selank citation (PMID 27464742, a different peptide) and the five mechanism chains with a contradicting source
    (CBT-101, 9-MBC, vorinostat, semax, 5-AMQ) are recorded on the page and in the run `REPORT.md` only.

## Methodology (vendor captures)
1. Parse HAR (`ConvertFrom-Json`), enumerate entries/pages, extract HTML documents (including 304-cached bodies — some captures return the body under a 304 status).
2. Strip to visible text; parse WooCommerce product `<li>` cards (title, price, categories, product ID, URL) into `products.csv`.
3. Identify every compound against indexed literature (PubMed/Europe PMC, KEGG, journals, trial registries); flag vendor-only names explicitly.
4. Write per-site mechanism review (receptor/coupling/downstream level), organized by the vendor's own category taxonomy.

## Sites reviewed

### 1. Vendor A (2 captures: homepage + /pipeline/)
- 24 products, mechanism-first storefront; plus a 30-card R&D pipeline board.
- Files: `Vendor A/page.html`, `Vendor A/pipeline.html`, `Vendor A/pipeline.txt`, `Vendor A/review.md`
- Headlines: PA-915 (PAC1R antagonist, Mol Psychiatry 2026), THN102 (modafinil+flecainide), 522-054 (dual α7 PAM/α5-GABA-A NAM), DHED (brain-selective E2 prodrug), (-)-BPAP (TAAR1 enhancer), TwinF/FP802 (NMDAR-TRPM4 PPI inhibitor) on the pipeline.

### 2. Vendor B (1 capture: storefront)
- ~74 distinct compounds / 83 SKUs across 11 pharmacology-themed categories (nootropics, thymoleptics, anxiolytics, ergogenics, myogenics, geroprotectors, longevity, peptides, endogenous-compound, experimental-cognitive-enhancers). The map carries 76 Vendor B items.
- Files: `Vendor B/homepage.html`, `Vendor B/homepage.txt`, `Vendor B/products.csv` (325 rows: title/price/category/ID/URL), `Vendor B/review.md`
- Headlines: Usmarapride (5-HT4 PA, SUVN-D4010), KW-6356 (A2A antagonist), ASP-4345 (D1 PAM, Astellas), ACD856 (Trk enhancer, AlzeCure), ATX-304 (AMPK activator), SLU-PP-332 (ERRα/γ exercise mimetic), BPN14770 (PDE4D), TAK-653 (AMPA PAM), Aticaprant (κOR), Seltorexant (OX2), GB-115 (CCK4 retro-dipeptide), ORG-43902 (Organon gonadotropin-receptor thienopyrimidine), AF710B (M1/σ1), ART27.13 (endocannabinoid/FABP5).
- Unconfirmed vendor-only items: 3HP, PP30, JXL082 (PP405-family topical gels), LGD4.

### 3. Vendor C
- Vendor-supplied list (15 compounds): GDNF/CDNF dopamine-neuron peptides (DNSP-5/11, HER-096), NAD⁺ boosters (NMNH, KL1333, SRT2104), stimulant family (pemoline/thozalinone), psychoplastogens (AAZ-A-154), muscimol, 2-BFI, betahistine, D21, cyclo(Gly-Leu).
- Added 2026-10-03 (9, names only): NRP-2945, PT00114 (synthetic TCAP-1), CBT101 (intranasal dodecyl creatine ester), HDAP2, Ariadne-CF3 (presumed 4C-TFM; flagged), S-MA-5 ethyl ester, crocin, bretisilocin (GM-2505), MVD1/SANA. 24 compounds in all.
- Files: `Vendor C/review.md`
- Headlines: HER-096 = clinical-stage CDNF peptidomimetic (Herantis; FDA clearance 2026); Pemoline = withdrawn drug (hepatotoxicity) sold without warnings; D21/AAZ-A-154/thozalinone = community-documented, flagged.

### 4. Vendor F (1 capture: 20 shop pages, popularity sort)
- Hybrid catalog: 239 SKUs — 97 nootropics (≈60 entities, incl. spray/solution/nasal formats + "preordered" items) + 142 others: 139 bulk basic-chemicals/building-blocks ("price on enquiry"), 2 rows in a category labelled "15", 1 equipment row. Popularity sort puts Bromantane Spray first, then Bromantane, Cyclazodone, PH94B, ITPP, NSI-189.
- Files: `Vendor F/shop.html` + `shop-page-2..20.html` (raw shop pages), `Vendor F/page.txt`, `Vendor F/products.csv` (239 rows, capture/popularity order), `Vendor F/review.md`
- Headlines: deep dopaminergic/MAO axis (bromantane incl. N-acetyl/spray, selegiline DL solution, 4-fluoroselegiline, TZ-650 "nor-selegiline", CE-123, BPAP, bifemelane); ampakine/ISR stack (TAK-653, IDRA-21, sunifiram, trans-ISRIB + A17, Sephin1); GABA tools (muscimol, imidazenil, MTEP, FGIN-1-27); clinical oddities (ulotaront, NV-5138, obefazimod, dapansutrile, fosigotifator *intermediate*, CAD031); research-tool dark corner (nor-BNI nasal sprays, 4-AP, fenclonine, 9-MBC). Vendor-only/in-house analogs flagged: cyclazodone family (2-chloro, propargyl-), Astra2959, PGL-36, CE-158, HBT-1, TZ-650, N-acetyl bromantane. Safety note: MAOI, serotonergic and stimulant SKUs sit one cart apart with no interaction warnings.

### 5. Vendor D (1 capture: shop page, 2026-09-25)
- 70 SKUs (54 distinct product titles, 5 of them reconstitution supplies — 49 products without them), WooCommerce (Astra) storefront — **the incretin/GLP-1 wing of the vendor series**: clinical metabolic molecules sold in gray-market shorthand — "GLP-1-Sm" = semaglutide, "GLP/GIP-Tz" = tirzepatide, "GLP/GIP/GLC-Rt" = retatrutide (phase 3), "CAGRI" = cagrilintide, CagriSema / CagriTirz blends, "Mazdu" = mazdutide, "Survo" = survodutide (both phase 3) — plus a semaglutide+BPC-157 vial blend with no clinical precedent.
- Around that core: regenerative peptides (BPC-157 Arg-salt capsules, TB-500, GHK-Cu, Snap-8, GLOW Protocol), GH/secretagogue axis (CJC-1295 ± DAC, CJC/Ipamorelin, ipamorelin, tesamorelin, sermorelin, encapsulated MK-677), immune peptides (thymalin, thymosin α-1), melanocortins (melanotan-I/II, PT-141), dermorphin, DSIP, kisspeptin, VIP, NAD⁺, 5-Amino-1MQ, tesofensine, epithalon, KLOW (klotho-fragment shorthand).
- Files: `Vendor D/page.html`, `Vendor D/page.txt`, `Vendor D/products.csv` (70 rows incl. supplies), `Vendor D/review.md`
- Map: opened three new mechanism families — **Incretins & metabolic mimetics**, **Regeneration & tissue repair**, **Melanocortin system**; vendor-branded blends (CagriTirz, GLP-1-Sm/BPC-157, LIPO-C, IGF-1 LR3, KLOW) flagged as unverified.

### 6. Vendor E (1 capture: homepage, 2026-09-25)
- 24 SKUs, WooCommerce behind a Cloudflare Turnstile challenge. Codename oral-peptide capsules ("Oral Peptide Blowout" line: BP-ONE-S / BP-TWO-T / BP-THREE-R — presumed semaglutide / tirzepatide / retatrutide content, compositions unverified → flagged, sold at several dose tiers incl. a 10 mL vial); the regenerative stack shared with Vendor D (BPC-157 USA, TB-500 USA, GHK-Cu, "Glow 70" with printed per-unit masses); a longevity cluster (SS-31/elamipretide, MOTS-C, NMN+resveratrol fixed capsule, 5-Amino-1MQ, SLU-PP-332); GH axis (CJC-1295 no-DAC, tesamorelin); reconstitution supplies and one branded quarter zip (excluded from the map).
- Files: `Vendor E/page.html`, `Vendor E/page.txt`, `Vendor E/products.csv` (24 rows), `Vendor E/review.md`
- Map: most items are shared nodes (they appear once either vendor is toggled visible); batch-lot "lot numbers" on every SKU are transparency branding, not COA verification.

### Cross-vendor trend
Mechanism-first merchandising ("the category is the pharmacology"), age-gated WooCommerce storefronts, mixture of (a) approved drugs, (b) clinical-stage or tool compounds with discontinued/failed programs (undisclosed), (c) endogenous metabolites, and (d) vendor-proprietary names with no indexed literature. Overlapping mechanism themes: NAD⁺/mitochondrial axis, Trk/BDNF cognition, peptide bioregulators, TAAR1 "enhancer" family, selective GABA-A PAMs, AMPA PAMs, orexin/arousal pharmacology, hair/skin targeted prodrugs.

### Adding a vendor
Drop the `.har` files on the Desktop or paste a vendor list; they are parsed into `vendor-analysis/<vendor>/` with `review.md` and `products.csv` (when a shop page is present), added to the map's `P` array, and new items get the four-turn graph pipeline in `pathways/README.md` ("Adding items later"). No `.har` is staged as of 2026-10-16.

## Catalog viewers

### Vendor map (`vendor-map.html`)
- Self-contained interactive map (no network dependencies): 6 vendor hubs (all shown by default; toggle under Vendors ▾), 18 mechanism families labeled around a ring, 242 compound/pipeline points clustered by family. Opens in the dark theme unless the reader chose light (the shared light/dark preference, see Start here).
- **Aa** button (here and in `pathways.html`): compact UI (the original and default) or large UI — wider side panels, bigger text, and hovering a side-panel row highlights that vendor, family or compound. The choice is remembered (`va-ui` in localStorage) and shared by both pages.
- Dots are colored by mechanism family; the "Color" control switches them to vendor colors (split dot = sold by several vendors). Hollow dot = vendor-only/unverified identification. Hovering a vendor draws rays to everything it sells. Compound names appear as you zoom in.
- Click any point → pharmacodynamic card (status, pipeline stage, vendors, families, mechanism text). Search (names/targets/mechanism text), vendor toggles, type filter (products / pipeline / unverified), pan & zoom, dark/light.
- The address names the open card: `vendor-map.html#<id>` (the ids of `pathways.html#<id>`) opens and centers that item. The card links to its pathway graph, its sweep digest (`sweeps.html#compounds/<id>`) and, for pipeline cards, its lane on `pipeline.html`.
- **Search highlights where a term matched**: named matches keep their dots lit with an amber dashed ring and show a snippet in the sidebar. A term that matches nothing by name (*dyskinesia*, *akathisia*, *schizophrenia*) falls back to **"In their pathway graphs"**: compounds whose graph mentions it in a condition/effect node (`pathways/data/terms.js`, rebuilt by `pathways/tools/build-data.mjs`).
- Right-click a compound → its pathway graph opens over the dimmed map (`pathways.html?embed=1`, inheriting the map's search term). Esc or a click outside returns to the map. A link to another page inside the overlay (pipeline lane, sweep digest, akathisia tables) opens in the whole window, not inside the overlay.
- **"Not on the map"** — collapsible sidebar section with the former comment-only watchlist as structured data (`const WATCHLIST`, after the `P` array and outside the slice `tools/build-manifest.mjs` evals): alias crosswalk (6), unmapped group-buy compounds (27), live retail leads (4), candidate vendors (8), compound-status watchlist (9), third watchlist — clinical-stage compounds from the 2026-10-22 program-wide name scan (1) — 55 entries.
  Its 40 compounds have mechanism graphs (the section's "Watchlist pathway graphs →" link, `pathways.html#w`).
  Five entries corrected from their graphs' note checks show a "Corrected … was … graph →" line with the sources.
- **Export ▾** — CSV/JSON of exactly what the map currently renders (vendor toggles, type filter, active search).
- Inspired by the UI of `<home>\akathisia\akapath\graph\brainmap.html`; new code and data.

### Pathway viewer (`pathways.html`)
- One compound graph at a time (pipeline and schema: `pathways/README.md`). The left filter is a full-record search: `<mark>` highlights in the detail panel, amber rings on matching nodes and edges, a click-to-jump match list. Deep link with a pre-set search: `pathways.html#seleg?q=dyskinesia`.
- **Condition roll-up** (third list mode): compounds grouped by 39 curated condition concepts (`pathways/tools/condition-concepts.mjs`: the 11 EPS buckets copied verbatim from `eps-rollup.mjs`, plus 28 more across 7 further themes), each row with role chips — **T** treats with human evidence (E1–E2/O) · **Tp** preclinical only · **Tv** vendor claim only · **A** adverse-side · **P** phenotype-only · **W** when-only. Built by `pathways/tools/build-condition-rollup.mjs` → `pathways/data/condition-rollup.js` (+ `.json`). String matching is a hint, not a verdict; polarity lives in the node kind.
- **Watchlist** (fourth list mode, `w-` items, `pathways.html#w`): the 40 compounds of the map's "Not on the map"
  watchlist, run through the same four Snow turns in their own folder, `pathways/watchlist/` (README there). They are
  not map items; since 2026-10-23 each carries its own schema v2.2 akathisia record (`watchlist/akathisia/`,
  outside the banked 241-record corpus). Targets, dashboard, roll-up and sweeps pages still cover catalog items only.
- **EPS condition graphs** (`k:` items): akathisia, tardive dyskinesia, drug-induced parkinsonism, drug-induced dystonia, the EPS family, restless legs (differential); each asked twice (r1, r2), union shown. Their L0 drugs are approved drugs, none of them a vendor-map item, so the vendor join is legitimately empty; the ontology-ID join to compound graphs is the bridge.
- **Export ▾** — "Record (JSON)" (the loaded record as-is) and "Visible edges (CSV)" (after tier/pass/evidence/diff filters).

### Target browser (`targets.html`)
- Reverse index built by `pathways/tools/build-targets.mjs` → `pathways/data/targets.js` from the 241 merged graphs, zero asks: 978 merged targets over 3,741 target-ish node instances; 230 compounds carry at least one identified target. Each compound row carries that graph's own edge type, sign, grade, tier, via/quant text and citation count, unaltered.
- Merge key: kind family + first normalized ontology CURIE (gene never joins protein; UniProt isoform suffixes stripped). Nodes without a usable CURIE (1,212, grouped as 885 label-only entries) are listed separately and never identity-joined.
- `ak` marks compounds whose merged graph carries an akathisia record (v2.1 or v2.2); the record table is `akathisia-v2.html` (Pages ▾ → Akathisia evidence records). Data oddities are documented in `pathways/TARGET-ODDITIES-2026-10-16.md`.

### Evidence dashboard (`dashboard.html`)
- Built by `pathways/tools/build-dashboard.mjs` → `pathways/data/dashboard.js`, zero asks: grade distribution over 18,007 edges, identity mix, citation-check totals from `citations-audit2.json` (23,320 OK / 223 failed ≈ 0.95%), a sortable per-compound table, a safety & provenance cross-tab (vendor `review.md` statements quoted with file:line), the condition × mechanism matrix (39 concepts × 18 families; Melanocortin system and Regeneration & tissue repair are EPS-silent), and the vendor overlap fingerprint. Hash-routed views `#catalog`, `#compounds`, `#safety`, `#matrix`, `#vendors`.

### Pipeline board (`pipeline.html`)
- `pathways/tools/build-pipeline.mjs` → `pathways/data/pipeline.js` (deterministic, single-sourced from the map's `P` array): the 30 Vendor A mechanism-class cards in lanes **Synthesis 13 · Optimization 7 · Funding 6 · Release 4**. Status chips: 18 preclinical · 9 clinical · 2 vendor-only/unverified · 1 approved (the A2A antagonist class card, approved via istradefylline). Lane order is a presentation choice. A card opens its own item on the map (`vendor-map.html#<id>`, new tab); the map card and the pathway viewer link back to the lane.

### Sweep topics (`sweeps.html`)
- `pathways/tools/build-sweeps.mjs` → `pathways/data/sweeps.js` (deterministic, zero asks) from `pathways/audit/sweeps/`: 336 canonical sweeps over 240 compounds (round-1 and the 96 redo sweeps kept as separate records; the 3 superseded sweeps excluded; `pine` and `astr2959` have no sweep file), 8,106 candidates. 40 curated regex topics; the only topic absent from every graph's condition vocabulary is orexin/hypocretin. `#compounds` gives the per-compound excerpt digest; `#compounds/<id>` is linked from the map card and from the pathway viewer's second-pass section, and each digest links back to the graph and map card.

## Akathisia lane

### Evidence records (`akathisia-v2.html`)
- One OpenEvidence record per compound in a fresh thread with a digest of its graph, per state (acute, tardive, withdrawal, chronic-persistent): what the sources document plus an evidence status. No verdict or direction fields in either schema.
- **Two schemas, read differently.** 119 records on v2.1 (asked 2026-10-14) and 122 on v2.2 (asked 2026-10-16, 131 asks in all with the probe and eps_family r2). In v2.1, 203 `not_studied` states still carry findings, usually cited nulls (marked ⌀; `pathways/NEGEXIST-AUDIT-2026-10-16.md`); v2.2 moved cited nulls to `studied_not_found` and leaves `not_studied` empty (one residual: selank/withdrawal). Each row shows its schema; the data export carries `ver` per row.
- Registration and amendments: `pathways/AKATHISIA_SCHEMA_V2_REGISTRATION.md`; prompts `pathways/AKATHISIA_PROMPT_V2_1.txt`, `..._V2_2.txt`; builder `pathways/tools/build-akathisia-v2.mjs`.

### v3 evidence-coverage rank (`akathisia-rank.html`) — partial
- The corpus-wide re-pass the maintainer requested 2026-10-15 after the A2A-class-vs-KW-6356 inconsistency, run 2026-10-15 13:52–19:33 from the frozen handoff bundle `<work>\akathisia-rank-gpt-latest-handoff-20261015\` through the `openrouter / ~openai/gpt-latest` route: 39 first-pass batches, 17 family reconciliations, 10 global audits, parent adjudication, a 119-record accepted ledger (`reconciled.json`, SHA256 `3f8838ed…b361`). Coverage: 2,650 raw items + 238 graph files (119 records × 2 graph versions); the 775 old anchor references (691 unique items) were all reconsidered.
- Contract: phenotypes separated (akathisia vs akathisia-like animal vs dyskinesia/parkinsonism/tremor); provenance separated (named agent / constituent / class / target / opposite / inference); benefit, harm and tolerability-null kept apart and never netted; units are deduplicated study clusters, no grade weights. **Zero means no eligible evidence in view, never safe.** This fixes the rubric-v2 flaw (nulls counted as anti).
- The A2A question: the class record's acute 200 was human dyskinesia, not akathisia; a2a / kw6356 / istra have zero eligible human akathisia units (unknown, not safe). Bonaventura 2015 tested caffeine, SCH58261 and KW-6002/istradefylline, not KW-6356.
- **State after the seal.** At seal time the report records an evidence suite 32/32, build suite 10,710 numeric + 10,710 driver checks, 90/90 browser views (88,561 assertions) and 444/446 source files preserved. On 2026-10-16 the corpus grew to 241 records and several pinned inputs were edited, so `rank-akathisia-v3.mjs --check`, `test-rank-v3-build.mjs` and `verify-rank-v3-preservation.mjs` now refuse at load — and post-seal re-runs (00:53 and 01:36 that day) **overwrote the banked passing `SOURCE-PRESERVATION.json` and `build-validation.json` with failed records**; no backup holds the originals. The browser suite still passes on the live page (90 views, 88,561 assertions, 2026-10-16). All four check scripts now write to the OS temp dir unless given `--bank`. **Reproduced 2026-10-16:** with the original inputs restored in a sandbox (pre-re-pass backup overlaid, the 122 v2.2 records removed), `--check`, the preservation check (444/446, 0 unexpected) and the build suite (10,710 + 10,710 checks, 90 maxima) all pass, and the builder regenerates `akathisia-rank-data.js` byte-identical to the live file — see `pathways/rank/v3-reproduction-2026-10-16/`. At the maintainer's request those passing records now stand in `repass-v3-20261015/` as `build-validation.json` and `SOURCE-PRESERVATION.json` (byte copies of `run3-…`/`run2-…`); the failed 10-16 files are in `_archive/2026-10-16-cleanup/pathways/rank/repass-v3-20261015/`.
- Artifacts: `pathways/rank/repass-v3-20261015/` (`REPORT.md`, `README-RESULTS.md`, `CONTRACT.md`, `reconciled.json`, `reconciliation/final-accepted-ledger.json`, `primary-verification.md`). Preview server: `node pathways/tools/serve-rank-v3-preview.mjs` (loopback 8765; serves the whole folder, `/` = the rank page).

### Mechanistic prior rank (`akathisia-mpr.html`) — hypothesis
- Built 2026-10-15 evening (local time): three akathisia mechanism models (Stahl–Loonen 2011; the cleanslate and lab reports from `SEALED-mechmap-comparator-2026-10-04`, at `cleanslate/deliverable/REPORT-v8.md` and `lab/deliverable/REPORT-v3-39.md` + its notes) applied as deterministic engines to each compound's graph pharmacology. Zero OE asks. Spec: `pathways/rank/mpr/RULES.md`; calibration: `CALIBRATION.md` (ordering fidelity shown as PARTIAL).
- Output per compound: a direction ladder per route, never netted, with driver edges and caveats. No route ≠ safe.
- **Caveats:** sealed-comparator content (open decision 2); the spec cites superseded report versions (accepted: lab v3.40, cleanslate v11); `CALIBRATION.md` is titled "RULES v1" but reports the v2 run, and the audit found three unresolved inconsistencies between `RULES.md` and `CALIBRATION.md` (see `AUDIT-2026-10-16.md`).

### Superseded and archived
- `akathisia-rank-v2.html` + `akathisia-rank-v2-data.js`: the rubric-v2 rank restored side by side 2026-10-16 from `pathways/rank/backup-pre-tolerability-20261015-123315/` (data file byte-identical; the html differs in its data-script name and an added SUPERSEDED banner). Its data has no per-state `status` field, so the v2-era browser test refuses it.
- `akathisia.html` + `akathisia-data.js`: the 38 archived fifth-turn answers (`pathways/audit/akathisia-archived/`), citation-checked 2026-10-14. The pass was dropped because its fixed categories forced a direction on every compound.

## Housekeeping log
- **2026-10-23 (GLM 5.3 Flash on DSH, watchlist akathisia pass)** — the akathisia pass the
  catalog compounds have, run for **all 40 watchlist compounds** under schema v2.2 by the registered
  fresh-thread route: `tools/ak2.mjs` and `tools/check-cites.mjs` gained the `PATHWAYS_ROOT` data-folder
  override (prompts still come from `pathways/`), the records live in `pathways/watchlist/akathisia/`
  attached to the watchlist graphs, and the banked 241-record corpus, `akathisia-v2.html`, `EXPORT.json`,
  akalist and the v3 rank are untouched (corpus incorporation stays a maintainer decision). 42 asks: 39
  first-try records, one truncation auto-retry (`w-lak301`), one re-ask after OpenEvidence never generated
  the first attempt (`w-gpab2pmpa`; the dead chat `<id>` is documented for manual deletion), and one
  gatekeeper-dialog chain (`w-nacghk`: Snow asked twice which molecule to anchor — etomidate vs the modified
  GHK peptide — answered per the alias crosswalk as the amidated peptide with empty node_ids; the
  site-format follow-up re-gated, a direct instruction completed it). Records: 40, shape-checked by the
  runner, node anchoring 719 ids / 0 unresolved, citations 1,272 uses / 1,259 ok / 13 not_found (1.02%).
  The pathway viewer's footnote no longer claims watchlist compounds lack records (it branches on the
  record's presence). `check-project.mjs` and the watchlist browser suite green.
- **2026-10-23 (GLM 5.3 Flash on DSH, watchlist add)** — **Pimavanserin** joined the watchlist's
  compound-status group (ninth entry, 40 items): an approved drug (Nuplazid, Parkinson's-disease psychosis,
  5-HT2A-preferring inverse agonist, D2 Ki > 300 nM), fully unmapped here, added for the akathisia program's
  5-HT2A axis. Full four-turn Snow pass in one new thread (4 asks): t1 40 nodes / 58 edges; t2 +37/+53 with
  11 revisions, 1 retraction; sweep 404 PubMed hits, 15 listed → t3 +13/+19, 15 verdicts; t4 29 revisions,
  re-tier 5+47. Merged graph **91 nodes / 131 edges**, identity verified. `catalog_check` corrected the ask's
  absolute claims (bounded "label D2 Ki > 300 nM", "no average motor worsening in controlled PDP studies")
  and added 5-HT2C, weak sigma-1, the AC-279 metabolite and QT prolongation; the akathisia hook is E6/inferred
  (review-level claims, no dedicated primary akathisia dataset verified). The map entry was corrected the same
  day on the established detail/asked/checked pattern (verified PMIDs 24183563, 38427485, 42208178, 16469866),
  so `items.json` keeps the asked wording. Same-pair rows max 5 (`pim→htr2a`), per-condition style as
  documented above. `check-project.mjs`, its browser suites and the watchlist browser suite green.
- **2026-10-23 (GLM 5.3 Flash on DSH, watchlist re-aim)** — the maintainer judged the "m16" suffix
  of watchlist entry LCGA-17m16 uninterpretable and the entity without separate indexed existence, so the
  entry became the published peptide **LCGA-17** (`vendor-map.html` `WATCHLIST` detail now names its two
  papers, PMID 34421525 / 35455459, and records the listing-name history) and `w-lcga17` went through the
  full four-turn Snow pipeline again with that detail as the ask context: 3 asks (t1 14 nodes / 18 edges;
  t2 +11/+18; t4 re-tier 12+6; no t3 — the sweep's 2 PubMed hits were already cited), merged graph 25 nodes /
  36 edges, identity `tentative` (abstract-level retrieval; α2δ and GABA-A as unresolved-composition targets,
  gabapentinoid affinity explicitly not transferred), `catalog_check` confirmed with m16 excluded from
  aliases. The first ask (placeholder graph, sweep 0 hits) is preserved in
  `pathways/watchlist/_archive/lcga17m16-first-ask-2026-10-23/` with its thread ids. Same-pair rows stay at
  the catalog-era norm (max 4, species-disjoint). `items.json`, the three state files and
  `forget-queue.tsv` rebuilt; `check-project.mjs` and the watchlist browser suite green.
- **2026-10-23 (Opus 5.5, watchlist corrections)** — five `WATCHLIST` descriptions that the watchlist
  graphs' note checks found wrong now say what the graph supports: Navacaprant (KOR antagonist; the MK-6134 code is
  uncorroborated), Aramisulpride (5-HT7-preferring R-enantiomer, not simply a D2/D3 antagonist), D-deprenyl (inhibits
  MAO-B), ZZL-7 (SERT–nNOS disruptor, not HDAC3) and RO61-8048 (KMO inhibitor, not 5-HT2B). Each keeps its old wording
  in `asked` and its graph id and verified PMIDs in `checked`; the map shows them. `build-watchlist-items.mjs` reads
  `asked` first, so `pathways/watchlist/items.json` is unchanged. `test-watchlist-browser.mjs` now checks the
  correction lines.
- **2026-10-23 (Opus 5.5, watchlist graph pass)** — the 39 compounds of the map's "…"
  watchlist (four of its six groups; Seltorexant and NV-5138 are already map items) went through the catalog's four
  Snow turns with the unchanged prompts: 147 asks in 39 threads, all finalized, nothing truncated. They live in
  `pathways/watchlist/` (README there: items, sweep-term fixes, pacing, results), so no catalog file, count, audit
  or check changed. The pipeline tools gained a `PATHWAYS_ROOT` data-folder override (`pathways/tools/pathways-root.mjs`);
  unset, a catalog `build-data.mjs` rebuild is byte-identical apart from its timestamp. `pathways.html` has a fourth
  list mode, Watchlist; the map's watchlist section links to it. Snow's note check corrected several watchlist
  descriptions (RO61-8048, ZZL-7, D-deprenyl, aramisulpride); the WATCHLIST text itself is unedited. No akathisia
  records were asked. `check-project.mjs --browser` passed (74 tests + browser suites), as did the watchlist,
  sweeps, pipeline, condition-rollup and condition-join suites (the last two given the page's
  `/research/pathways.html` URL — their default URL predates the 2026-10-22 layout move).
- **2026-10-22 (Opus 5.5, declutter the wing root)** — the maintainer wanted the folder to show
  only the start page and the vendor map. Everything except `AGENTS.md`, `EXPORT.json`, `.gitignore` and
  `.claude/` moved with `git mv` into `research/` (this file included), layout unchanged inside it, so every
  relative path and every tool's self-resolved root still hold. The wing root gained two redirect shortcuts,
  `index.html` and `vendor-map.html` (the latter keeps its `#item` hash). Nothing was deleted. EXPORT.json
  stays at the wing root: `pathways/tools/export-manifest.mjs` now writes it there with `research/`-prefixed
  paths (hashes unchanged; cureallaka's program_check reads it at the pin, so the pinned eca7411 is
  unaffected until the pin moves). Live references outside the repo were repointed: akalist's
  `ingest-vendor-v2.mjs` fallback (register and viewer regenerated, differing only by that path; akalist
  tests and export check pass), `a private side project/oe-run-ledger.build.mjs` and the bulk-operations list. The
  local preview configuration entries still serve the wing root. Banked artifacts that record older paths
  keep them, as before.
- **2026-10-21 (Opus 5.5, move back to the Desktop + draft wing export)** — moved the folder from
  `<archive>\vendor-analysis` to `<work>\vendor-analysis`, the first step toward registering
  it as a program wing in `cureallaka/PROGRAM.json` (not done yet). The move edited nothing in the tree.
  Banked artifacts that record the old absolute path (`pathways/rank/repass-v3-20261015/input-manifest.json`
  and its reviews, the validation reports, `_archive/`) keep it on purpose: they are records, the input
  manifest's sha256 is pinned by the reviews, and no code reads those strings (every tool resolves the
  folder from its own location). Live references outside the repo were repointed: the local
  preview configuration entry; `a private side project/oe-run-ledger.build.mjs`, which had silently dropped the vendor
  runs once the old path was gone, and the bulk-operations list; akalist's `ingest-vendor-v2.mjs` fallback,
  whose register and viewer were regenerated and differ only by that path. Added `EXPORT.json`
  (wing-export/v1, **draft**) and its generator `pathways/tools/export-manifest.mjs` (`--check`): the live
  241-record corpus, the frozen 119-record v2.1 batch akalist reads, and the schema registration. MPR, the
  v3 rank and claim support are withheld, with reasons in the file. `check-project.mjs` passed 74/74 before
  and after the move. `rank-akathisia-v3.mjs --check` and `verify-rank-v3-preservation.mjs` fail the same
  way before and after: `<work>\akathisia-backup-pre-repass-v3-20261015` is not on disk. The 2026-10-16
  snapshot `..\vendor-analysis-snapshot-2026-10-16-pre-opus.tgz` (Opus audit pass, below) was already gone
  from `<archive>` before the move.
- **2026-10-17 (Opus UI review, pass 4)** — removed the duplicate HYPOTHESIS banners: the dashboard's
  copy in each view and the one in the targets intro (each page keeps its own banner). Corrected the
  targets `ak` note (v2.1 or v2.2). The pathway viewer's per-compound footnote now links the current
  record table instead of the archived t5 pass. A pipeline card is now an `<article>` with one stretched
  name link, so the more/less button is no longer nested in a link; `test-pipeline-browser.mjs` follows
  the new structure and adds link and hit-test checks. All four planned passes are done; see
  `UI-REVIEW-2026-10-17.md` for what was left on purpose. `check-project.mjs --browser` and the sweeps,
  pipeline, watchlist, condition-rollup and condition-join suites all passed.
- **2026-10-17 (Opus UI review, pass 3)** — one light/dark preference (`va-theme`) for all 13 pages,
  replacing six per-page keys and the two pages that never remembered. It is resolved in the head, so
  there is no first-paint flash, and each page's old key is kept as a fallback. The Start page and claim
  support use the same ◐ control as the rest. `akathisia.html` no longer follows the OS setting.
  `test-page-theme.mjs` was added. `check-project.mjs --browser` passed (74 tests), as did the sweeps,
  pipeline, watchlist, condition-rollup and condition-join suites.
- **2026-10-17 (Opus UI review, pass 2)** — every viewer's header has the same **Pages ▾** menu. It
  replaces the ad-hoc nav buttons, nested `<a><button>` controls and the pipeline footer links. A new offline
  test, `test-page-nav.mjs`, keeps the twelve copies identical and in step with `index.html`.
  `check-project.mjs --browser` passed (69 tests), as did the sweeps, pipeline, watchlist, condition-rollup
  and condition-join suites.
- **2026-10-17 (Opus UI review, pass 1)** — `UI-REVIEW-2026-10-17.md`: a full UI/UX review of every page and a
  four-pass plan, carried out one pass at a time. Pass 1 links `sweeps.html` and `pipeline.html`, which
  previously only `index.html` reached, into the map, the pathway viewer and each other. It adds the
  `vendor-map.html#<id>` deep link, and links clicked inside the map overlay now open in the whole window.
  Presentation only: no data, builder, record or rank changes. `check-project.mjs --browser` and the
  sweeps, pipeline, watchlist, condition-rollup and condition-join suites all passed.
- **2026-10-16 (GLM repo pass)** — folded the folder into a standalone local git repository (README
  open decision 6, the "fold it into a repo or close it" call): `git init -b main`, byte-safe local
  config (`core.autocrlf=false` — no file bytes converted or rewritten; `core.longpaths=true`),
  repo-local identity, and a `.gitignore` limited to OS junk so every artifact stays tracked per
  `AGENTS.md`. The initial commit (`f6d4f4b`) is the whole 6,435-file / 517 MB tree exactly as the
  2026-10-16 audit, refinement and claim-support passes left it — `check-project.mjs` was 65/65
  green immediately before init and re-checked after this doc update. Nothing moved, nothing deleted;
  this entry is the second commit.
- **2026-10-16 (GLM claim-support completion pass)** — finished the claim-support audit the Opus session left
  mid-flight: re-banked the merge with the two seat-A mechanism outputs that landed at 18:32 after the last
  merge; filled the abstained `t1-01` batch with seat C (GLM 5.3 Flash on DSH — cross-family; harness:
  8–19-pair slices judged by fresh subagents, assembled in pair order; the first attempt's 37 clean verdicts
  were kept, 4 pairs re-judged); added the mechanism second seat (seat C judged all 517 pairs; 92% cross-family
  agreement). Every quote in every seat file (A, B, C) verified verbatim against its cached abstract — 0
  failures after the `t1-01` fix. `REPORT.md` §2 filled (five mechanism chains with a contradicting source;
  PMID 31065941 read silent by both seats on all 8 mechanism uses). Docs synced (run README / REPORT /
  SEATS.json, page method text, index card, this file). `check-project.mjs` green; banked records untouched.
- **2026-10-16 (Opus audit pass)** — snapshot before any change: `..\vendor-analysis-snapshot-2026-10-16-pre-opus.tgz` (110 MB, 6,329 files). Added `index.html` and `AUDIT-2026-10-16.md`. Moved 10 unreferenced backups to `_archive/2026-10-16-cleanup/` (`MANIFEST.tsv` has original paths and SHA-256; nothing deleted). Rebuilt the stale `pathways/data/dashboard.js` and `targets.js` (they predated the 122 v2.2 records). Repointed the "Akathisia table" links and `ak` labels in `dashboard.html` / `targets.html` from the archived `akathisia.html` to `akathisia-v2.html`. `akathisia-v2.html` and its builder now carry the schema per row. Four check scripts gained the `--bank` guard. Errata appended to `pathways/SESSION-REPORT-2026-10-16.md` and `pathways/TARGET-ODDITIES-2026-10-16.md`; status banner on `IDEAS.md`. Details: `AUDIT-2026-10-16.md`.
- Earlier session logs: `pathways/SESSION-REPORT-2026-10-16.md` (GLM, condition joins → v2.2 run), `pathways/EPS-PROGRAM-REPORT-2026-10-15.md`, `HANDOFF-EPS-OPUS-2026-10-14.md`, `IDEAS.md`.
