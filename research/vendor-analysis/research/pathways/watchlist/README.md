# watchlist — mechanism graphs for the vendor map's "Not on the map" compounds

The vendor map keeps a watchlist of compounds that are not map items (`const WATCHLIST` in
[`../../vendor-map.html`](../../vendor-map.html), shown in the map sidebar as **Not on the map**). This folder
runs those compounds through the same pipeline every map item went through — one OpenEvidence **Snow** thread
per compound with four turns, the same prompts, the same parser, patcher and citation check — and keeps
everything apart from the catalog's 242 items so no catalog file, count or check changes.

**HYPOTHESIS LANE — mechanism research only; not evidence, not treatment guidance.** A checked citation exists;
it does not prove the claim it is attached to.

Viewer: [`../../pathways.html#w`](../../pathways.html#w) — the list's mode menu has a fourth entry,
**Watchlist (not on the map)**, grouped by watchlist group. The map sidebar's watchlist section links there.

## Items (`items.json`, `tools/build-watchlist-items.mjs`)

39 compounds from four of the six watchlist groups — 40 items since the 2026-10-23 Pimavanserin add. The builder evals `WATCHLIST` out of the page the way
`build-manifest.mjs` grabs `P`, and stops on any entry it has no id for, so a new watchlist entry needs a
deliberate id. For an entry corrected after its graph was asked it uses the `asked` wording, not the current
`detail`.

| group | entries | items | notes |
|---|---|---|---|
| `unmapped` — group-buy compounds with no mapped vendor | 27 | 27 | |
| `leads` — live retail leads | 4 | 4 | "Piribedil and Rapastinel" is split in two; Seltorexant is skipped (already mapped as `selto`) |
| `status` — compound-status check | 9 | 8 | NV-5138 is skipped (already mapped as `nv5138`) |
| `clinical` — clinical-stage name scan | 1 | 1 | Solangepras / CVN-424 |
| `alias` — alias crosswalk | 6 | 0 | names that resolve to mapped items |
| `vendors` — candidate vendors | 8 | 0 | sites, not compounds |

Ids carry a `w-` prefix (no catalog id has a dash), so the viewer can hold both sets in one list. The item shape
is `items.json`'s, with empty `vendors` and `families` (no vendor listing was captured, no mechanism family
assigned) and a `watchlist` block naming the source group. The prompt's catalog fields are filled from the
watchlist: *Catalog identification* is `[Watchlist entry, not a vendor-map item; group: <group label>.]` followed
by the entry's detail text (or "No identification given (name only)."), and *Catalog status* is
`watchlist (no catalog status assigned)`. Snow is told to verify that identification and record corrections in
`catalog_check`, exactly as for vendor notes. The prompt template itself is unchanged; it still calls the
context "a research-chemical vendor listing". Solangepras's note is longer than the prompt's room and is cut at
the end, the same rule `batch.mjs` applies to long vendor notes.

## How it ran

The pipeline tools take their data folder from `PATHWAYS_ROOT` (`tools/pathways-root.mjs`; unset, they use
`pathways/` as before) and always read the prompts from `pathways/`. From `research/`:

```
node pathways/tools/build-watchlist-items.mjs
cd pathways
export PATHWAYS_ROOT=watchlist                  # PowerShell: $env:PATHWAYS_ROOT = 'watchlist'
node tools/batch.mjs --concurrency 6 --gap 45   # t1 graph
node tools/resolve-cites.mjs
node tools/pass2.mjs                            # t2 blind audit, PubMed sweep, t3 literature
node tools/apply-patches.mjs && node tools/resolve-cites.mjs
node tools/pass3.mjs                            # t4 finalize
node tools/apply-patches.mjs && node tools/resolve-cites.mjs && node tools/build-data.mjs
```

Before pass 2, check each item's sweep terms (`sweepTerms` in `tools/sweep.mjs`) and fix bad ones in this folder's
`sweep-terms.json`, as `pathways/README.md` describes for new catalog items. `supervise.mjs` is not root-aware (it
spawns `tools/…` from `pathways/`); run the steps directly.
`build-data.mjs` writes `data/index.js` as `window.PATHWAYS_WATCHLIST` (the catalog's stays `window.PATHWAYS`)
and no `terms.js`, so the vendor map's condition deep search still covers catalog items only.

## Run record (2026-10-23, Opus 5.5, OE-2 install)

- **Asks:** 147 in 39 threads: t1 39, t2 41 (P21 and ZZL-7 answered without JSON once and were re-asked), t3 28
  (11 sweeps found nothing uncited, so no third turn, by design), t4 39. No answer was truncated.
- **Pacing (maintainer's call for this run):** t1 started at concurrency 6 with the usual 42-asks/hour budget and was
  restarted at concurrency 18 (in-flight answers resumed from `state.json`; nothing re-asked). Pass 2 and pass 3 ran
  at concurrency 24 with the hourly budget off (`--hour-budget 1000000`); OpenEvidence throttled twice in pass 2 and
  the runner's back-off handled it.
- **Sweep-term fixes** (`sweep-terms.json`): MIF-1 (macrophage MIF excluded), methylphenylpiracetam (code E1R),
  aramisulpride (the racemate matched through "(+)-amisulpride"), clavulanic acid, CVN-424, and two note fragments.
- **Graphs:** 39/39 merged and finalized; 1,869 nodes and 2,882 edges in the merged graphs (overflow excluded).
  Identity: 29 verified, 5 tentative, 5 unverified — LCGA-17m16, propargyl pemoline, D-Ac-EAARRAQE, Adalank and
  N-acetyl GHK amidate keep only the `no_verified_mechanism` placeholder or a hedged branch.
- **Watchlist-note check** (`catalog_check`): 14 confirmed, 11 corrected, 14 unconfirmed. Corrections that change
  what the entry says: RO61-8048 is a kynurenine 3-monooxygenase inhibitor, not a 5-HT2B antagonist; ZZL-7 is a
  SERT–nNOS interaction disruptor, not an HDAC3 inhibitor; D-deprenyl does inhibit MAO-B; aramisulpride is the
  5-HT7-preferring R-enantiomer with weaker D2 binding; navacaprant's "MK-6134" code was not corroborated; the
  strain entries are organisms, not compounds. The first five are corrected in `vendor-map.html`'s `WATCHLIST`
  (same day): each entry's `detail` now says what its graph supports, `asked` keeps the wording the
  graph was asked with (the item builder reads it first, so `items.json` rebuilds byte-identical), and `checked`
  names the graph and the verified PMIDs behind the correction. The map sidebar shows a "Corrected … was … graph →"
  line under each, and `test-watchlist-browser.mjs` checks those lines.
- **Citations:** merged-graph audit (`citations-audit2.json`) 4,553 uses — verified 3,958, repaired 551, label 33,
  not found 11. Existence is not support.
- `forget-queue.tsv` lists the 39 finished threads.

### Re-aimed item (2026-10-23, later the same day)

The maintainer judged the `m16` suffix of "LCGA-17m16" uninterpretable and the specific entity without separate
indexed existence, so the watchlist entry became the **published peptide LCGA-17** (Front Neurosci 2021,
PMID 34421525; Pharmaceuticals 2022, PMID 35455459 — the two papers the first ask kept retrieving) and
`w-lcga17` was re-asked through the full four-turn pipeline with the rebuilt entry detail as its catalog
identification. The first ask (placeholder graph, 2 nodes / 1 E0 edge, sweep 0 hits for the listing name) is
preserved whole in `_archive/lcga17m16-first-ask-2026-10-23/` with its thread ids, so nothing was overwritten.

- **Asks:** 3 in one new thread (t1 14 nodes / 18 edges; t2 audit +11/+18 with 7 revisions; sweep 2 PubMed
  hits, both already cited, so no t3 turn by design; t4 finalize re-tiered 12 primary + 6 secondary, 0 bad
  citations, 0 unapplied revisions, 10 reconciliations). Merged graph: 25 nodes / 36 edges, no overflow.
- **Identity:** `tentative` — the two publications verify bibliographic identity, but the exact sequence,
  stereochemistry and terminal modifications were not confirmable from the retrieved abstracts; the graph
  keeps α2δ (E5 docking + E4 radioligand competition) and GABA-A (bicuculline-sensitive behavior) as
  unresolved-composition targets and declines to transfer gabapentinoid affinity values.
- **catalog_check:** `confirmed` — the PMIDs in the entry detail check out; LCGA-17m16 is explicitly
  excluded from aliases ("no retrieved indexed publication defined LCGA-17m16").
- Same-pair rows stay at the catalog-era norm (max 4: `lcga17→anxiety_like_behavior` — zebrafish screen /
  mouse / mouse+bicuculline / rat EPM; and 3 for forced-swim: mouse 2021 / rat acute / rat chronic-CUS).

### Added item (2026-10-23, later the same day)

**Pimavanserin** (`w-pimav`) joined the `status` group as its ninth entry — an approved drug, not a vendor
item — and went through the full four-turn pipeline with the entry detail as its catalog identification:

- **Asks:** 4 in one new thread: t1 40 nodes / 58 edges; t2 audit +37/+53 with 11 revisions and 1 retraction;
  PubMed sweep 404 hits (focused), 85 uncited on-topic, 15 listed → t3 +13/+19 with 6 revisions and 15
  verdicts; t4 finalize 29 revisions, re-tier 5 primary + 47 secondary, 24 reconciliations. Merged graph:
  **91 nodes / 131 edges** (+7 overflow), identity **verified**.
- **catalog_check:** `corrected` — the approval facts are confirmed, but the ask wording's absolute claims
  were bounded: "no D2 affinity" → label Ki > 300 nM (a bounded negative, not proof of zero affinity);
  "no parkinsonism/EPS liability" → no average motor worsening in controlled PDP studies; and the graph adds
  5-HT2C activity, weak sigma-1 binding, the active metabolite AC-279 and clinically relevant QT prolongation.
  The akathisia/EPS hook is recorded as a research rationale (its graph edge is E6/inferred, minor): no
  dedicated primary akathisia efficacy dataset was verified. The map entry was corrected the same day on the
  established pattern (`detail` says what the graph supports, `asked` keeps the ask wording, `checked` names
  the graph and verified PMIDs), so `items.json` rebuilds with the asked wording unchanged.
- Targets: 5-HT2A (primary), 5-HT2C, sigma-1, hERG (QT), CACNA1C, SCN5A, D2 as the negative-selectivity
  control, KIF11 (computational). Same-pair rows: max 5 (`pim→htr2a`), consistent with this run's
  per-condition style documented above.

### Akathisia pass (2026-10-23 evening — all 40 compounds)

The maintainer asked for the akathisia pass the catalog compounds have, on the whole watchlist. Run by the
registered schema v2.2 route: `tools/ak2.mjs --prompt AKATHISIA_PROMPT_V2_2.txt` with
`PATHWAYS_ROOT=watchlist` (the runner and `check-cites.mjs` gained the root override this day; prompts still
come from `pathways/`), one fresh Snow thread per compound carrying the merged-graph digest
(`tools/graph-digest.mjs`).

- **Asks:** 42 in all — 40 records plus overhead. 39 first-try successes; `w-lak301` truncated once and was
  auto-retried; `w-gpab2pmpa`'s first ask never generated on OpenEvidence's side (0 bytes after ~80 minutes,
  the runner was stopped, the attempt cleared and re-asked fresh → done); `w-nacghk` gated twice on Snow's
  identity gatekeeper (etomidate vs the modified GHK peptide): answered in the site's own follow-up format
  (anchor on N-acetyl-Gly-His-Lys-amide, empty node_ids — the placeholder graph has no mechanism nodes),
  which re-gated once, then a direct instruction completed the record.
- **Records:** 40 in `akathisia/` (+ raws `audit/raw/<id>.ak2.md`), attached to every merged graph
  (`apply-patches.mjs` reads `akathisia/<id>.json`) and rendered by the pathway viewer's v2 section; state in
  `akathisia-v2-state.json`.
- **Checks:** shape via the runner (all four states, evidence_status enum); node anchoring — 719 `node_ids`
  across 40 records, 0 unresolved (zero-anchor mechanisms only in the two placeholder-graph compounds
  `w-nacghk`/`w-proppemo`, where there is nothing to anchor to); citations `check-cites.mjs --dir akathisia`
  → 1,272 uses, 1,259 ok, 13 not_found (1.02%; the v2.1 acceptance baseline allows ≤ 2.0%).
- **Shape of the findings:** documented findings concentrate in `w-piribe` (acute + tardive +
  chronic_persistent), `w-enx102` (tardive + chronic_persistent documented, acute conflicting), `w-aramis`
  (acute + tardive), `w-6bdma` (acute/withdrawal/chronic_persistent), `w-s32212`, `w-jwh133`, `w-zzl7`,
  `w-lr6475`, `w-ggc` and `w-dac21`; 20 compounds came back all-`not_studied` (empty state arrays — the
  explicit, allowed answer under v2.2), including both placeholder-graph peptides and `w-adalank`'s fully
  empty record.
- **Chats:** `akathisia-v2-forget-queue.tsv` lists all 40 threads (w-nacghk's row carries its 4-article
  dialog chain). The dead first attempt of `w-gpab2pmpa` (article `<id>`,
  never generated) is in no queue — delete that chat manually.

## Not done here

- **No akathisia evidence record in the banked corpus.** The 2026-10-23 owner-requested akathisia pass asked
  all 40 compounds under schema v2.2 by the registered fresh-thread runner (`tools/ak2.mjs`, digest-carrying),
  but the records live in THIS folder (`akathisia/`, state `akathisia-v2-state.json`, citation audit
  `citations-akathisia.json`, chat queue `akathisia-v2-forget-queue.tsv`) and attach only to these graphs.
  The banked corpus stays 241 records — `akathisia-v2.html`, `EXPORT.json`, akalist and the v3 rank coverage
  note are unchanged; folding the watchlist records into that corpus is a separate maintainer decision.
- Not joined into `targets.html`, `dashboard.html`, the condition roll-up or `sweeps.html` — those builders read
  the catalog's `graphs2/` only. The sweep record behind each literature turn is linked from the viewer as JSON.

## Files

Same layout as `pathways/`: `items.json`; `state.json`, `pass2-state.json`, `pass3-state.json` (run state and
article ids); `raw/<id>.md` + `raw/<id>.citations.json` (t1 answers and OE's reference lists); `graphs/` (t1),
`patches/<id>.t2|t3|t4.json`, `graphs2/` (merged); `audit/raw/` (t2–t4 answers), `audit/sweeps/` (each sweep
with the exact t3 prompt sent); `sweep-terms.json` (search-term corrections for this set);
`citations-audit.json`, `citations-audit2.json`, `cite-cache.json`; `forget-queue.tsv` (finished threads whose
chats the maintainer may delete in OpenEvidence; nothing here deletes them); `data/` (viewer payload); `*.log`.
Plus the akathisia lane (2026-10-23): `akathisia/<id>.json` (schema v2.2 records),
`audit/raw/<id>.ak2.md` + `.ak2.citations.json` (raw answers + OE refs), `akathisia-v2-state.json`
(run state), `citations-akathisia.json` (citation audit), `akathisia-v2-forget-queue.tsv` (the 40 akathisia
chats), and `_archive/` (preserved superseded asks).
