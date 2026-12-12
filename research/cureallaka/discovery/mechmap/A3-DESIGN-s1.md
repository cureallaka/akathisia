# A3-DESIGN-s1 — mechmap A3: the design for a rebuild of the RSI stores with pool U (sessions A3-D, A3-D2; no build, no chain run)

Brief: `discovery/mechmap/HANDOFF-2026-10-20b.md` (A3; D-081, D-106, D-107, D-111), T1. Scoping audit: the loop's `audits/a3-scope/PLAN.md`
(read whole once by A3-D; A3-D2 read lines 42-60 and 77-147 only; later sessions read only this file). Code read at HEAD 75e5267 (A3-D)
and 275275b (A3-D2: `git diff --stat 75e5267 275275b -- MM/tools MM/registry MM/store` lists only the B1 lane's new files, so every
file:line below holds) by `grep -n` and line ranges; counts from scratch scripts in `%TEMP%\a3-d\` and `%TEMP%\a3-d2\` (outside the
repo; they print counts and ids, never text). MM = `discovery/mechmap`, T = `MM/tools`. CHECKED = verified by a command or a code
read; HYPOTHESIS = not verified.

Status: DONE (A3-D2). §1-§5 complete; the orchestrator's rulings D-111 (a)-(d) are written in where they apply (§1, §2.2, §2.4,
§3.1). Next: T2 (A3-B1), sized in §5.

## 1. The compose chain from rsi6 to rsi10

The lineage of store/rsi10 is **rsi6 → rsi8b → rsi9 → rsi10**. store/rsi8 is a side branch: rsi8b's base is store/rsi6,
not store/rsi8, so store/rsi8 is not replayed for A3. CHECKED from the five `manifest.json` files (fields `tool`,
`base`, `brief`, `build`, `inputs_sha256*` only; scratch `%TEMP%\a3-d\manifests*.py`) and from the builders' source.

| store | builder (T/) | `tool` / version | base (read) | chain run? | predecessor constant | output constant |
|---|---|---|---|---|---|---|
| rsi6 | `rsi6_store.py` (`build` :382, `build_chain` :106-120, `compose_rsi6` :123-147) | `rsi6-store/v1.1` (:55) | the chain's own shape4; `store/rsi4` stmt_ids only, to label new rows (:124-125, `r4st.STORE_RSI4` = rsi4_store.py:44) | **yes** (:115, `r4st.rv6.build_rsi3` under `R.chain_scope()` :114, then `r4st.compose` under `R.chain_scope()` :118) | `r4st.STORE_RSI4` (rsi4_store.py:44, id set only); `RSI4_BUILD` (:53 = rsi4_store.py:43 `MM/work/rsi4/build`, its r3e/r3f `work/quarantine.jsonl` give the pair-list row keys) | `STORE_RSI6` :48 (passed to `build(base, store6, …)`; `build_chain(base)` writes under `base`) |
| rsi8 (side branch) | `rsi7c_store.py` | `rsi7c-store/v1.0` | `SRC` :37 = store/rsi6 | no (removal rule) | `SRC` :37 | `OUT` :38 |
| rsi8b | `rsi8b_store.py` (`docs` :269-327, `main` :405-429) | `rsi8b-store/v1.1` (:47) | `base: store/rsi6` (manifest) | **no**: rsi6's lines byte-identical minus `runs/RSI-8b/removals.json`'s 120 stmt_ids (`removal_set` :96-125, keep :278); entities.jsonl byte-copied (:284) | `STORE_RSI6` :37; `STORE_RSI4` :38 (M6 only); `RSI6_METRICS` :44 (M6 cross-check :261-264) | `STORE` :39; `RUNS` :40 (metrics.json) |
| rsi9 | `rsi9_labels.py` (`docs` :162-293, `main` :298) | `rsi9-labels/v1` (:49) | `base: store/rsi8b` | **no**: statements byte-identical; 13 entity lines relabelled (UBERON:0000955 from the cached obo :44, and its 12 VARIABLEs by the r3b_store.py:477 rule) | `BASE` :41 (read :164-165, :257) | `STORE` :42 (:287-289); `RUNS` :43 |
| rsi10 | `rsi10_store.py` (`build_chain` :376-399, `compose` :412-451, `entity_lines` :467-491, `build` :592-619, `verify` :633-663) | `rsi10-store/v1.0` (:50; manifest has `version`, no `tool`/`base`) | `STORE_RSI9` (manifest `rsi9_lines` 2125/797) | **yes** (:394 under `R6.chain_scope()` :393; `r4st.compose` under `R6.chain_scope()` :397); only records an RSI-10 fix touched are kept (:431-449) | `STORE_RSI9` :45, read at call time by `compose` :414, `entity_lines` :468, `write` :588, `build` :602, `verify` :637; `RSI9_LINES` :49 (constant 2125/797: `verify` :636-639 and manifest) | `STORE_RSI10` :46 (`build(base, store)` takes the store as an argument; `out_ok` :577 confines writes to it) |

Inside each chain run, four registered composes label rows against **committed** stores, by stmt_id membership only
(no line is carried from them): rsi1 `compose` vs `store/r3f` (rsi1_store.py:341), rsi3 `compose` vs `STORE_RSI1`
(rsi3_store.py:243), rsi4 `compose` vs `STORE_RSI3` (rsi4_store.py:79), rsi6 `compose_rsi6` vs `STORE_RSI4`
(rsi6_store.py:124). A3 keeps these references as they are (**D-111 (d): accepted**, like with like), so the first-RSI
marker of a statement means what it means in store/rsi10 and M3 compares markers like for like; a statement A3 gains
(an id in no committed store) gets the `rsi6` marker. The statements themselves are rebuilt from the extractions
(r3e_store.run :279-318, r3f_store.run), never carried from a drugs.json-era store; the only byte-carries in the
lineage are rsi8b (from A3-rsi6), rsi9 (from A3-rsi8b) and rsi10 (from A3-rsi9), all redirected (§2.4).

Registered inputs carried unchanged (method-layer artefacts built over drugs.json-era stores; outside both A3
variants, reported in the review): `runs/RSI-6/pairs-t1.json`, `runs/RSI-10/pairs-t1.json` (admission tables keyed by
`run:pmid:index`), the RSI-4 build's quarantine files `MM/work/rsi4/build/{r3e,r3f}/work/quarantine.jsonl` (row keys,
rsi6_store.py:97-102, rsi10_store.py:380-386; gitignored, present on disk, 4,306,369 and 217,284 bytes, CHECKED by ls),
`runs/RSI-8b/removals.json` + `marks.json` + `marks-check-verdicts.json` (rsi8b), `runs/RSI-6/metrics.json` (rsi8b's M6
cross-check) and the cached uberon obo + meta (rsi9; `MM/work/cache/rsi3/0576406318ebf38e_uberon-basic.obo`, present).
A rule keyed to a row or stmt_id that the A3 chain no longer produces simply does not fire; M3 counts it by origin.

## 2. Patch points

### 2.1 Pool router (D1, D2, D3) and pool U's records
- **D1** r3_store.py:369 (`load_pools`) and **D2** :381 (`entity_rows`) both call r3_store's module-global `read_json`
  (:338-342) on the P4 path. One patch covers both: `r3_store.read_json` → a router that, when
  `rsi1_guard._norm(p) == os.path.normcase(rsi5_guard.P4_CLOSED_FILES[0])` (rsi1_guard.py:26-27 normcase(abspath); the
  normalisation `rsi5_guard.closed` uses at :60-61; P4_CLOSED_FILES :48-49, index 0 = drugs.json), returns
  `{"drugs": U_RECORDS}` **without opening the path**, and otherwise calls the saved original. The path comes from the
  constant, never spelled in a3 code.
- Chain reach (CHECKED by grep): D1 through `rs.load_pools` at r3e_store.py:253 and r3f_store.py:144 (each module's
  `load_context`, called from rsi1_store.py:110 and :116); D2 through `rbs.entity_rows` at r3e_store.py:359 and
  r3f_store.py:226 (→ r3b_store.py:465/:468 → `rs.entity_rows`). The other `rs.read_json` calls of these modules
  (slice-ids-check, selection, cleared readouts) pass through the router unchanged.
- **D3** (r3_gate.py:78, `Render.__init__`) is not on the a3 call path: none of the chain modules (r3_store, r3b-r3f
  stores, r3_resolve, r3b/r3c_resolve, rsi1/rsi3/rsi4/rsi6/rsi10 stores, rsi4_resolve, rsi5_guard, rsi6_rules,
  rsi10_rules, rsi8b_store, rsi9_labels, p3d_places, passb, names, net, net_p3a-e) imports `r3_gate` or calls `Render(`
  (CHECKED by grep; net_p3b.py:13 names it in its docstring only). If it were reached, the same router answers it
  (it calls `rs.read_json`, looked up at call time). The router counts its calls by caller (the first stack frame whose
  file is under MM/tools, as `file:function`); expected callers `r3_store.py:load_pools` and `r3_store.py:entity_rows`
  only; any other caller is listed in the stage record.
- **U_RECORDS** (CHECKED, scratch u_shape.py/u_forms.py over `registry/drug-universe-v1.json`, 97,394 bytes, sha256
  c26d82f9d5706e11…): 242 drugs, each with keys `atc, chembl, first_approval, forms, label, max_phase,
  mechanism_targets, names`; `chembl` distinct and bare (`CHEMBL…`, no prefix), the form drugs.json's records are
  consumed in (`"chembl:" + d["chembl"]`, r3_store.py:370/:381); 1,099 names (at most 6 a drug), every label present.
  Record = `{"chembl": d["chembl"], "label": d["label"], "names": list(d["names"])}`, in U's file order (242 records).
  `forms` (316 ids: 192 drugs list their own parent id; 124 other form ids; none is another drug's parent; none sits
  under two parents) are **not** pool keys: every name maps to the parent, as r3b_resolve.drug_universe_index
  (:717-727) and r3c_resolve.universe_labels (:57-60) do. A mention U names resolves to U's parent and takes U's label
  (r3_store.py:395-396).
- Labels after the swap (r3_store.entity_rows :384-399, then r3b_store.entity_rows :460-475): store v3's label first
  (:389-390), then U's (:395), then the r2 small molecules' (:397); a `None` kind then takes a v2 lookup or verified-table
  kind and label (`res2.labels`, `rb.table_labels`), else the bare id. A DRUG id outside U and store v3 that drugs.json
  used to label takes a cached ChEMBL lookup label, else its id: M3 counts it as relabelled.

### 2.2 Guard
- `chain_scope` (rsi6_rules.py:86-92) sets `_P4["depth"]` to 0; `_p4_hook` (:66-71) raises
  `PermissionError("RSI5_GUARD evaluation layer: …")` on `open`/`os.listdir`/`os.scandir` of a path for which
  `rsi5_guard.closed` (rsi5_guard.py:55-67) names a rule, but only while depth > 0. It is looked up at call time as
  `R.chain_scope` (rsi6_store.py:114, :118; `R` = rsi6_rules, :36) and `R6.chain_scope` (rsi10_store.py:393, :397;
  `R6` = rsi10_rules.R6 = rsi6_rules, rsi10_rules.py:43 / rsi10_store.py:41). Replacement: patch
  `rsi6_rules.chain_scope` with `rsi6_rules.rsi5_scope` (:74-83: depth + 1, hook installed on first use), so P4 stays
  closed through both chain runs; each a3 stage also runs its whole body inside `rsi5_scope` as the registered `main`s do.
- **a3's own audit hook** (`a3_pool.install_hook(variant)`), installed first in every a3 process, after importing only
  `rsi5_guard` and `mmlib` and before any chain module: raises `PermissionError("A3 P1: " + rule)` on
  `open`/`os.listdir`/`os.scandir` of a path for which `rsi5_guard.closed(p)` starts with `"P4 "` (the two P4 files and
  P4's panel modules), at every depth, so P4 is closed for the whole process, imports included; and, in variant `a3-2`
  only, on an open of `os.path.join(mmlib.REG, "seeds-v1.json")` (mmlib.py:9, :12-14). **D-111 (a):** seeds-v1 is not in
  P4's closed list, so A3-2's wrapper adds this hook and P4's hook stays as it is; in `a3-1` seeds-v1 is read by the chain
  as today (r3_store.py:361), first order only.
- A `PermissionError` from either hook is a P1 failure, never a measurement: the stage exits 1 and the session stops
  `LOOP-STATUS: BLOCKED p1-open <rule>` (it falsifies a3-scope's HYPOTHESIS that under P4 the chain opens no other closed
  file, or the A3-2 entry analysis of §3).
- a3 code never spells a `CLOSED_NAMES` literal of rsi6_selftest.py:31-33 or rsi10_selftest.py:48-50 ("affinity-v1",
  "engagement/drugs.json", "bridge-v1", …); `seeds-v1.json` is in neither tuple (CHECKED) and may be spelled. Imports of
  `tools/panel/engagement.py` or `newdrugs.py` raise under the a3 hook (P4 panel modules).

### 2.3 Offline and cache misses
- Each stage sets `MM_NET_OFFLINE=1` in its environment before importing `net` (net.py:46 reads it at import) and calls
  `net.set_offline(True)` (:86); `net.request` raises `CacheMiss` when offline and the cache file is absent
  (:170-180), never fetches. rsi4_guard is installed with no URL (rsi6_rules.py:62). a3 adds a no-network audit hook as
  rsi9_labels.py:31-33 does (`socket.connect`, `socket.getaddrinfo` → PermissionError).
- Misses are counted by wrapping `net.CacheMiss.__init__` (every raise constructs one, whichever profile wrapper called
  `net.request`); key = the host parsed from the message's URL; recorded as counts by host only. `net.STATS` (cached hits)
  is snapshotted at the end of each chain stage.

### 2.4 Composes: stages, redirects and stops
Each stage is its own process (as each registered builder is) and reads its predecessor from disk. Outputs go to
`MM/work/a3/<variant>/run<k>/<store>/` (variant `a3-1` or `a3-2`, k = 1, 2; a refinement of brief P3's
`MM/work/a3/<variant>/<store>/` for P4's double build), chain bases to `…/run<k>/chain6/` and `…/run<k>/chain10/`, the
rsi8b/rsi9 run files to `…/run<k>/runs-rsi8b/` and `…/run<k>/runs-rsi9/`, and one stage record
`…/run<k>/<stage>.json` (counts and ids: router calls by caller, Pools counts §3.1, cache misses by host, stops,
`R.protected_digest()` before/after, a3 tool sha256s, seconds).

| stage | a3 calls | patched for the stage (module globals read at call time) | writes |
|---|---|---|---|
| rsi6 | `S6.build_chain(chain6)` + `S6.compose_rsi6(out, shape4, store)` (rsi6_store.py:106-147) | `rsi6_rules.chain_scope`; `r3_store.read_json`; a3-2: §3 | `rsi6/` statements-b, entities, quarantine-counts (compose_rsi6 :143-146) + a3 `manifest.json` |
| rsi8b | `rsi8b_store.docs()` (:269-327; writes nothing) | `STORE_RSI6` :37 → A3 rsi6; `STORE` :39 → A3 rsi8b; `RUNS` :40 → runs-rsi8b | every `out` entry (assert each path is under `MM/work/a3/<variant>/`) |
| rsi9 | `rsi9_labels.docs()` (:162-291) | `BASE` :41 → A3 rsi8b; `STORE` :42 → A3 rsi9; `RUNS` :43 → runs-rsi9 | every `out` entry (same assert) |
| rsi10 | `rsi10_store.build(chain10, store)` (:592-619), then `verify(store)` (:633-663) | `rsi6_rules.chain_scope`; `r3_store.read_json`; a3-2: §3; `STORE_RSI9` :45 → A3 rsi9; `RSI9_LINES` :49 → A3-rsi9's line counts | `rsi10/` statements-b, entities, manifest (`out_ok` :577-581) |

- rsi6: A3 does not call `build` (:382-416): its `build_r1cg` (store/r1cg, not on the lineage), `new_pairs`, `metrics`
  and manifest are not needed. CHECKED: rsi8b reads A3-rsi6's statements and entities as content and its
  quarantine-counts.json and manifest.json for sha256 only (rsi8b_store.py:272-289, :295-296), and RSI-6's metrics from the
  committed runs/RSI-6/metrics.json (:261-264); rsi9 and rsi10 never read rsi6. So a3 writes its own manifest for A3-rsi6
  (schema `mechmap/a3-store/v1`: variant, stage, statements_total, new_candidates, rsi4_rows, a3 tools' sha256), applies
  `R.guard_out` to each output dir (as :383-385) and records `R.protected_digest()` before and after (:386).
- **D-111 (b):** `rsi10_store.RSI9_LINES` (:49, 2125/797) is patched inside the wrapper to the line counts of A3-rsi9's
  `statements-b.jsonl` and `entities.jsonl`.
- **Stops (D-111 (c)):** the stops that rsi8b `docs()`, rsi9_labels `docs()` and rsi10 raise or `sys.exit` on changed
  data are recorded as counted measurements with their reasons (kind, code line, ids) in the stage record and in M3,
  never swallowed and never treated as a pass (M3 `status` is `COMPLETE` only with zero stops). Records keep the kind,
  the line and the ids (stmt_id or entity id) only, never message text (rsi10_store.py:490 and :657 print a label).
  - rsi8b `stop` (the `out` is still written: the rule is a dated data correction keyed to stmt_ids, :293-294; an id A3
    lacks is simply not removed): NOT_IN_RSI6 (:277), M3_REGRESSIONS (:291-292), M6_CROSS_CHECK (:264, against the
    committed RSI-6 metrics; expected whenever A3-rsi6 differs), REMOVAL_SET (:105, :108; unchanged inputs, not
    expected), STORE_SHAPE (:86, :276).
  - rsi9 `stop` (`out` written): ENTITY_LINES (:209-210, lines differing ≠ 13; expected when A3's VARIABLEs placed in
    UBERON:0000955 differ), RULE_NOT_REPRODUCED (:200), NO_TERM (:180), NO_LABEL (:194), ROUND_TRIP (:169), ID_REPEAT
    (:172), OBO_LICENCE (:125-129, :240, :243; not expected), STATEMENTS_DIFFER (:207-208; cannot fire).
  - rsi10 `sys.exit` (caught as SystemExit by the stage): PAIR_ROWS (:385, before the chain, keyed to the committed RSI-4
    build; not expected), PANEL_STATE (:448), NO_ENTITY_LINE (:478), NO_LABEL_PART (:484), UNREADABLE_LABEL (:490). Any
    of them leaves A3-rsi10 unbuilt: status `STOPPED_AT:rsi10`, and M3 then compares A3-rsi9 with store/rsi9 (like
    with like) beside the stop. `verify` errors are recorded by kind (RSI9_PREFIX, DUPLICATE, PROJECTION,
    LABEL_OR_PANEL, NO_ENTITY_LINE, NO_SHAPE, LABEL, IDENTITY_KEYS) with ids.
  - Stage exit codes: 0 no stop; 3 stops recorded, outputs written; 4 stage stopped (rsi10 SystemExit), no outputs;
    1 error or P1 PermissionError (BLOCKED).

## 3. The second-order variant A3-2 (= A3-1 plus the two removals below)

### 3.1 seeds-v1
- Entry (CHECKED by grep over the chain modules): only r3_store.py:361, `load_registry("seeds-v1.json")["rows"]`
  through r3_store's module-global `load_registry` (from mmlib, :62; mmlib.py:12-14 opens `REG/name`); r3_store.py:493
  and r3b_store.py:69-70 only name it in manifest `registry` lists (no open).
- Shape, from seeds.py's writer (:74-78, :246-252), never the file: doc `{schema "mechmap/seeds/v1", brief,
  famplex_commit, engaged_rule, rows}`; row `{seed_id, name, kind, id, source, r2_queries, signor_queries, check, …}`;
  sources SPEC_6_2 (the hand list), ENGAGED_TARGET (over affinity-v1 and drugs.json), A_SEED_DRUG, CIRCUIT (seeds.py:6-9).
  Pools takes OK rows of kind PROTEIN/FAMILY/COMPLEX into `seed_idx` (r3_resolve.py:132-135).
- Patch (a3-2): `r3_store.load_registry` → a router: name `seeds-v1.json` → `{"schema": "mechmap/seeds/v1", "rows": []}`
  without opening; any other name → the original. Plus the a3-2 hook of §2.2 (D-111 (a)).
- Filter: **all rows out.** Keeping the SPEC_6_2 hand-list rows would need the file opened, which P1 forbids; so A3-2
  also drops them: an over-removal, and A3-2 is an upper bound for the seeds part (recorded for the review).
- Count removed: not computable without opening the file. Measured instead inside the a3-1 build, which reads seeds-v1
  as today (D-111 (a)): both variants wrap `r3_resolve.Pools.__init__` (patched on the module, :129) to record, per
  Pools built, the counts of `seed_idx` keys and ids, `prot_idx`, `fam_idx` and `comp_idx` keys (counts only); a3-2
  must record seed counts 0.

### 3.2 store v3's R1-derived entities
- Entry (CHECKED): `rs.read_jsonl(MM/store/v3/entities.jsonl)` at r3e_store.py:248 and r3f_store.py:139 →
  `ctx["ents"]` → `nm.Names(ents, …)` (r3e_store.py:250), `rs.load_pools` (PROTEIN pool r3_store.py:362-364,
  FAMILY/COMPLEX :365) and `rbs.entity_rows` → `rs.entity_rows` labels, store v3 first (:389-390). No other consumer of
  `ctx["ents"]` in the chain modules (grep).
- Patch (a3-2): `r3_store.read_jsonl` → a router: when `rsi1_guard._norm(p)` equals the normcased store/v3
  entities path, the original's rows filtered to KEEP; any other path → the original.
- Direct opens of store v3 outside `rs.read_jsonl`: rsi1_store.m2 (:471-486; gzip statements + entities for the M2
  corroboration metric, not a pool or label) and rsi6_rules.entities (:564-577; callers rsi6_rules.build :812,
  rsi6_store.build_r1cg :152, rsi10_rules.ruling_fns :518 via `measure` :526-529, none called by an a3 stage per grep).
  In a3-2 a recording audit hook lists every open of `store/v3/entities.jsonl` or `statements-b.jsonl.gz` outside
  a3's own code by caller (`file:function`) in the stage record; the review checks each is a metric.
- **Filter:** KEEP = the ids of store/v3/entities.jsonl that occur in a store v3 statement whose `extraction.route` is
  not `"R1"`; a statement's ids are `subject.id`, `object.id`, the first two `|` parts of a `var:` id, the base protein
  of a protein-state id (`items_v2.STATE`, items_v2.py:40) and `context.region` / `context.cell_population`. Every
  other entity is out (R1-only, or in no statement at all).
- **Counts at HEAD** (CHECKED, scratch v3_filter.py; store/v3 manifest `admitted_by_route` R1 21,306, R2 131,939 = the
  routes of `statements-b.jsonl.gz`): entities 16,309 (PROTEIN 8316, PROTEIN_STATE 4061, SMALL_MOLECULE 1840, DRUG 905,
  GO_TERM 783, FAMILY 395, COMPLEX 9). KEEP 7,397 (PROTEIN 4763, SMALL_MOLECULE 1503, GO_TERM 778, FAMILY 351,
  PROTEIN_STATE 2). Removed 8,912 = R1-only 6,675 (PROTEIN_STATE 4058, PROTEIN 2305, SMALL_MOLECULE 232, DRUG 40,
  FAMILY 31, COMPLEX 9) + in no statement 2,237 (PROTEIN 1248, DRUG 865, SMALL_MOLECULE 105, FAMILY 13, GO_TERM 5,
  PROTEIN_STATE 1). Pools: PROTEIN 8316 → 4763 (−3553), FAMILY 395 → 351 (−44), COMPLEX 9 → 0 (−9). All 905 v3 DRUG
  entities are out (107 of them are U parents), so in a3-2 a DRUG label comes from U, else a lookup label, else the id.
  sha256 of the removed ids (sorted, `"\n"`-joined, UTF-8): `65b15da0d7a426d6b39c64b600849071a279d8690ad5c0c88e8c439b40b91a01`
  (a3_selftest recomputes it; the protein-state expansion changes no count).
- Outside A3-2 (for the review): seeds rows carry `r2_queries`/`signor_queries` (seeds.py:75-76), ENGAGED_TARGET rows
  included (:231). Whether store v3's R2 statements, which the filter keeps, were fetched by those queries is a
  HYPOTHESIS (not traced): a third-order derivation.

## 4. Expected counts and checks

### 4.1 Baselines (CHECKED by A3-D2 at 275275b, scratch f3.py and qc*.py; all equal brief F3)
`a3_m3.py baseline` (B2) must print exactly these; the definitions are the recipe:
- store/rsi10: 2172 statements (2172 distinct stmt_id), 830 entities.
- by `extraction.run_id`: P3A 1038, P3C 752, P3E 300, P5N 82.
- by first RSI marker (the first of the keys `rsi1, rsi3, rsi4, rsi6, rsi10` present on the statement, in that order;
  else `none`): rsi1 61, rsi3 42, rsi4 62, rsi6 18, rsi10 47, none 1942.
- DRUG entities (kind DRUG in store/rsi10/entities.jsonl): 169 = 42 U parents + 56 in store v3 not U + 71 neither; 0 U
  form ids.
- statements with a DRUG end (subject.id or object.id a DRUG entity id; none has two): 1517 = U 635 + v3-not-U 624
  (id in store/v3/entities.jsonl, any kind, unfiltered) + neither 258.
- `store/rsi6/quarantine-counts.json` `parts.r3e.mentions_by_kind_and_outcome` (parts.r3f has no such field; there is no
  LOOKUP_FAILED key): DRUG RESOLVED 3064, UNRESOLVED 1001, AMBIGUOUS 18; SMALL_MOLECULE RESOLVED 484, UNRESOLVED 258,
  AMBIGUOUS 37. `mentions_by_kind_outcome_lookup_class`, RESOLVED: DRUG CHEMBL 1604, V1 683, DRUG_UNIVERSE 519,
  RSI4_UNICHEM 147, RSI1_CHEMBL_SPELLING_VARIANT 57, V1_NORM 52, RSI1_CODE_FORM_VARIANT 2; SMALL_MOLECULE V1 385,
  V1_NORM 95, TRANSMITTER_ABBREVIATION 4.
- store/rsi10 has no quarantine-counts.json (rsi10_store.py:48): the rsi10 chain's counts have no committed baseline
  and M3 reports them with `"baseline": null` (Brief correction, §10 of the brief).

Expected ranges (for reading M3, not gates): only the DRUG mentions resolved at V1 or V1_NORM (683 + 52 = 735 in the
rsi6 chain) can turn under the swap; those whose name U carries resolve again at V1 (and some DRUG_UNIVERSE hits move
to V1, same id), the rest fall through DRUG_UNIVERSE (same U) to a ChEMBL search never cached for them (a3-scope §4) →
CacheMiss. Statements lost ≤ 882 (624 + 258 with a DRUG end outside U) plus new AMBIGUOUS from U names; a3-2 adds the
PROTEIN/FAMILY/COMPLEX mentions that resolved only through the removed pools.

### 4.2 M3 output (`a3_m3.py --variant <v> --out MM/runs/A3/m3-<1|2>.json`)
Counts and ids only; no key in the privacy gate's IDENTITY_KEYS (no `name`, `author`, `user`, `profile`), no label or
sentence text; JSON, sorted keys, indent 1, LF, final newline. Top-level keys:
- `schema` `mechmap/a3-m3/v1`; `brief` (the handoff path + task); `tool` `a3-m3/v1`; `variant`; `status`
  (`COMPLETE` | `COMPLETE_WITH_STOPS` | `STOPPED_AT:rsi10`); `measured` `{a3, against}` (A3-rsi10 vs store/rsi10, or
  A3-rsi9 vs store/rsi9 after a rsi10 stop).
- `determinism` `{files, identical, sha256: {relpath: hex}}` (P4, both runs).
- `statements` `{baseline, a3, identical, gained, lost, changed}`; gained/lost/changed each `{n, by_run_id,
  by_first_marker, ids}` (origin from store/rsi10's record for lost and changed, from A3's for gained); `changed` adds
  `by_field` (top-level keys whose values differ → count).
- `drug_entities` `{baseline, a3, gained: {n, ids}, lost: {n, ids}, relabelled: {n, ids}}`; `entities` `{baseline, a3,
  gained, lost, changed, by_kind}` (counts).
- `drug_end_by_pool` `{baseline: {U, v3-not-U, neither, total}, a3: {…}, lost: {…}, gained: {…}}` (§4.1 definitions,
  with A3's own DRUG ids).
- `quarantine` `{rsi6_chain: {baseline: "store/rsi6/quarantine-counts.json parts.r3e", DRUG: {outcome: [before, after,
  delta]}, SMALL_MOLECULE: {…}, lookup_class: {key: [before, after]}, resolved_lost: n}, rsi10_chain: {baseline: null,
  a3: {…}}}`; `resolved_lost` = RESOLVED before − after (net), with the UNRESOLVED / LOOKUP_FAILED / AMBIGUOUS deltas
  beside it = "resolved only through the derived pool" (net counts; per-mention pairing is not available).
- `cache_misses` `{rsi6: {total, by_host}, rsi10: {…}}`; `router` `{calls_by_caller, u_records: 242}`; `pools` (the
  Pools counts of §3.1 per stage); `v3_reads_outside_router` (a3-2); `stops` (list of `{stage, kind, line, n, ids}`);
  `protected_digest_unchanged` per chain stage; `tools_sha256` (a3 tools, equal at build and at M3);
  `inputs_sha256` (committed files the M3 tool read).

### 4.3 Self-test (`T/a3_selftest.py`; no chain run, seconds; every check named, exit 1 on any failure)
- S1 the a3 hook, called directly as `hook("open", (P4_CLOSED_FILES[i], "r", 0))` for i = 0, 1, raises PermissionError
  (no `open()` is ever called on a closed path); in a3-2 mode also for the seeds-v1 path; a non-closed path passes.
- S2 inside `rsi5_scope`, `rsi6_rules._p4_hook` called directly raises for both P4 files; with the a3 patch,
  `rsi6_rules.chain_scope` is the replacement and depth ≥ 1 inside it.
- S3 the router returns 242 records with the §2.1 keys, 1,099 names in all, ids = U's parents; a recording audit hook
  sees no open event for the P4 path during the call; any other path returns what the original returns.
- S4 the seeds router answers `{"schema": "mechmap/seeds/v1", "rows": []}` and opens nothing.
- S5 the v3 filter: KEEP 7,397, removed 8,912, removed-id sha256 = §3.2's.
- S6 `"engagement"` and `"newdrugs"` are not in `sys.modules` after the chain imports; `net.OFFLINE` is True.
- S7 no a3 source spells a CLOSED_NAMES literal (both tuples read by `ast` from the two self-test files, not imported).
- S8 no existing file changed: `git diff --name-only HEAD -- MM/tools MM/registry MM/store` is empty, and
  `git status --short` over the same folders shows only `?? …/a3_*.py`; `R.protected_digest()` unchanged.
- S9 the registered inputs of §1 present, with the sha256 store/rsi10's manifest `inputs_sha256` pins (RSI-4 build
  quarantine files, pairs) and the obo's meta sha256.

### 4.4 Determinism (P4)
`a3_store.py compare --variant <v>`: sha256 of every file under `run1/{rsi6,rsi8b,rsi9,rsi10,runs-rsi8b,runs-rsi9}/`
against `run2/` (same relative paths, same file set), plus each run's `chain6`/`chain10` `build-rsi4-shape/quarantine-counts.json`.
Any difference → `LOOP-STATUS: BLOCKED nondeterministic` (list the differing paths). Stage records (timings) are excluded.

## 5. Build plan for A3-B1 and A3-B2

Both sessions: CPU-heavy lane (a3-scope §3), $0, offline, no request. Each reads only this file's named sections and the
code ranges listed (≤ 60 lines a read), never whole modules.

### A3-B1 (T2): the wrapper, the self-test, a3-1 built twice
- **Reads:** s1.md §1 (table only), §2, §3, §4.3, §4.4, §5. Code: r3_store.py:338-342, :359-399; rsi1_guard.py:26-32;
  rsi5_guard.py:48-67; rsi6_rules.py:56-92; rsi6_store.py:30-58, :106-147, :382-388; rsi8b_store.py:30-50, :269-298,
  :299-327, :405-429; rsi9_labels.py:28-52, :162-216, :287-305; rsi10_store.py:30-50, :376-399, :577-619, :633-663;
  net.py:40-52, :86-90, :163-180; r3_resolve.py:125-140; mmlib.py:1-14; r3e_store.py:246-253; r3f_store.py:137-145;
  rsi1_store.py:471-486; items_v2.py:40 (about 620 lines).
- **Writes** (new files only, P2): `T/a3_pool.py` (U_RECORDS; the read_json, load_registry and read_jsonl routers; the
  v3 KEEP filter; the a3, no-network and recording hooks; the CacheMiss and Pools counters), `T/a3_store.py` (`stage
  <rsi6|rsi8b|rsi9|rsi10> --variant V --run K`; `build --variant V --run K` runs the four stages as subprocesses in
  order; `compare --variant V`), `T/a3_selftest.py` (§4.3). Both variants' code is written here, so B2 edits nothing;
  any later edit of an a3 file that a3-1 used requires rebuilding a3-1 twice in that session.
- **Commands:** (1) `py -B discovery/mechmap/tools/a3_selftest.py` → all pass; commit the three tools with the brief's
  board and LOG (`mechmap a3: wrapper and self-test (no build)`) — the fallback checkpoint if context runs short.
  (2) `py -B discovery/mechmap/tools/a3_store.py build --variant a3-1 --run 1` (2 chain runs), (3) the same `--run 2`,
  (4) `… compare --variant a3-1` (identical, or BLOCKED nondeterministic), (5) `git status --short --
  discovery/mechmap/tools discovery/mechmap/registry discovery/mechmap/store`, (6) `du -sh discovery/mechmap/work/a3`.
- **CPU:** 4 chain runs × 49 s ≈ 3.3 min, plus composes and the self-test ≈ 5 min. Each build in the foreground with
  timeout 600000 ms (or detached with a heartbeat if a run exceeds 10 min).
- **Ends:** board T2 DONE, LOG with the stage records' counts (stops by kind, cache misses, router callers, Pools
  counts), commit `mechmap a3: a3-1 built twice (identical; no store replaced)` (tools + brief only; MM/work is
  gitignored), `CHECKPOINT next=T3`.

### A3-B2 (T3): a3-2 built twice, M3 for both
- **Reads:** s1.md §3, §4 (whole), §5; B1's LOG lines; a3_store.py and a3_pool.py by `grep -n "a3-2\|^def "` plus ranges
  (no whole read); code: r3_store.py:359-399, r3e_store.py:246-253, rsi1_store.py:471-486; B1's stage records under
  `MM/work/a3/a3-1/run1/`.
- **Writes:** `T/a3_m3.py` (`baseline`; `--variant V --out P`), `MM/runs/A3/m3-1.json`, `MM/runs/A3/m3-2.json`.
- **Commands:** (1) `py -B …/a3_selftest.py` (must pass at HEAD), (2) `a3_store.py build --variant a3-2 --run 1`,
  (3) `--run 2`, (4) `compare --variant a3-2`, (5) `py -B …/a3_m3.py baseline` (must print §4.1 exactly), (6) `a3_m3.py
  --variant a3-1 --out discovery/mechmap/runs/A3/m3-1.json` and the same for a3-2, (7) an identity-key check of both
  files (none of IDENTITY_KEYS; ids and counts only), (8) the git status check of B1 (5).
- **CPU:** 4 chain runs × 49 s ≈ 3.3 min, plus M3 (seconds) ≈ 5 min.
- **Ends:** commit a3_m3.py, the two M3 files and the brief (`mechmap a3: a3-2 built twice (identical); M3 for both`),
  `CHECKPOINT next=T4`. A lost count near the 882 upper bound is flagged for the maintainer (brief §1).
