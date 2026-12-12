# Profile Atlas — extraction & visualization plan for the ~11,800-profile working set

*Drafted 2026-09-19 by the DSH/GLM session (`z-ai/glm-5.3-flash`) from the maintainer's queue.
OpenEvidence consult (model profile `snow`) submitted in the same session: article
`<id>` via the local `openevidence-mcp` relay. This file is
aggregate-only — no patient content, no corpus text, no user hashes.*

---


## 2. What exists today (verified this session)

| artifact | location | state |
|---|---|---|
| Step-0 user documents (raw item timelines) | `data/processed/user_docs/` (8,257 FB) + `data/processed/reddit/user_docs/` (3,538 RD) | complete, doc format 2 |
| Extracted profiles (working set v2, prompt v0.6.0, schema v0.5) | `data/processed/profiles_calibration/` + `data/processed/reddit/profiles_calibration/` — primary arm `stealth_ox-alpha` 8,257 FB + 3,538 RD = **11,795**; second arm `z-ai_glm-5.3-flash` on 1,956 overlapping users (superseded by precedence) | complete 2026-08-27 |
| Four-class intervention denominators | `data/processed/aggregates/interventions.json` / `.md`, `interventions_by_class.json` / `.md` | complete; 1 POWERED_BOUNDED key (propranolol n=841); 4 POWERED_BOUNDED families (beta blocker 893, benzodiazepine 802, antidepressant 521, antihistamine 517) |
| Phenotype strata (intervention × stratum, `min_stated_per_cell: 25`) | `data/processed/aggregates/phenotype_strata.json` | complete, HYPOTHESIS lane |
| Dechallenge/rechallenge aggregates | `data/processed/aggregates/dechallenge.json` | complete |
| Exposure reports | `data/processed/aggregates/exposures.json` | complete |
| Phenotype classifier output | `data/processed/phenotype/user_patterns.json` | 943 of 7,798 named users labeled (CHRONIC 682, ACUTE 190, WITHDRAWAL 57, TARDIVE 9, TARDIVE+CHRONIC 5); **6,855 UNCLASSIFIABLE**; NO_ANCHOR 5,922, REMOVAL_WORSENED 669, ACUTE_PATTERN 650, CONFLICTING 371, PERSISTENT 186 |
| Population split | `data/processed/user_index.json` + step-0 records | 7,798 durable (4,260 FB named + 3,538 RD) + 3,997 thread-scoped anonymous = 11,795 |
| Data-quality counters | `load_profiles.py` counters in every aggregate `meta` | 1,205 unnormalized entries (10.2%), 65 comma-joined names, 46 dropped keys, 2 coerced enums |

Load-bearing honesty facts the viewer must surface, not hide:

- **87.9% of linkable users are UNCLASSIFIABLE** on the current rule set. Insufficiency is
  not an edge case; it is the majority state (constraint 8: emit `INSUFFICIENT`, never guess).
- **Only propranolol and 4 drug families clear the ≥500-user bounded bar** (constraint 7).
  Everything else ships in the UNDERPOWERED lane: full four-class denominators, no ranking.
- The pooled-vs-bounded bar call (5,000 vs 500 for all-comers tables) is an **open maintainer
  decision** recorded in `dechallenge.json` meta — the atlas must render both readings
  until the maintainer rules.

## 3. Folder decision

**Home: `cureallaka/pipeline/atlas/` (derivation code) + `data/processed/atlas/`
(gitignored intermediates) + a privacy-gated build target for any shipped HTML.**

Why not the alternatives:

- **Not akapath** — akapath is the pathway wing; its brainmap is a curated hypothesis graph
  with its own contracts and no patient-data gates. The atlas visualizes patient-derived
  aggregates and must live where the privacy gate, the constraint-7 lane rules, and the
- **Not akagrid** — akagrid is the compute wing with a no-LLM and strict-egress contract.
  The atlas is cheap local CPU (§7); putting it there would invert the wing's purpose.
- **Why `pipeline/atlas/` and not `product/`** — the atlas is a *derivation* over profiles
  with versioned parameters (constraint 6), regenerable when profiles are added or prompts
  change. The public-facing artifact (if ever shipped) is its *output*, gated at build time.

```
pipeline/atlas/
  features.py        # profile -> sparse feature row (versioned, PARAMS_VERSION const)
  derive.py          # runs: constellation coords, clusters, co-occurrence, sequences
  oe_bridge.py       # optional OE/RAG context per powered cell (annotation-only)
  build_viewer.py    # folds atlas JSON + viewer shell into one self-contained HTML
  PARAMS.md          # locked parameter record per run (constraint 6)
data/processed/atlas/   # gitignored intermediates (coords, clusters, matrices)
atlas_public/           # ONLY after gate_privacy.py passes on the build dir
```

## 4. Top 10 extraction/visualization use cases

Priority order = value ÷ (risk × effort). Every view is aggregate-only; every count is
user-deduplicated; every intervention report keeps its four-class denominator; tier and
frequency never merge (CLAUDE.md 1–8).

| # | view | question it answers | method stack | data source |
|---|---|---|---|---|
| 1 | **Treatment × phenotype denominator matrix** | What do people report trying, within which phenotype stratum, and with what four-class outcome? | classical ML/statistics only: deterministic rollup, Wilson intervals, Fisher + BH-FDR enrichment vs corpus base rate; *no* composite score | `interventions.json`, `interventions_by_class.json`, `phenotype_strata.json` |
| 2 | **Profile constellation** (hero view) | What archetypal patient groups exist across all 11,795 profiles? | UL: sparse set features (agents, symptoms, predispositions, interventions, timeline stats) → PaCMAP or UMAP 2D → HDBSCAN; cluster labels via log-odds descriptors; bootstrap stability + per-arm replicate check (1,956 dual-arm users) | all profiles via `load_profiles.py` |
| 3 | **Recovery-trajectory archetypes** | Which month-anchored recovery shapes recur (fast-resolve, waxing-waning, protracted-static)? | UL: feature-based clustering (window frequency, wave count, slope, volatility) + DTW k-medoids on aligned severity series; no SL labels exist | profile `timeline[]` |
| 4 | **Descriptor / symptom atlas** | What are the most common descriptors, and which co-occur? | classical: PMI co-occurrence network, Louvain descriptor clusters; LLM optional later for grouping vernacular synonyms (annotation-only) | `key_symptoms`, `predisposition_mentions` |
| 5 | **Temporal sequence mining** | What do people try, in what order, after which dechallenge direction? | classical: PrefixSpan/SPADE on per-user event sequences, durable-identity only; support/frequency vs four-class outcome at sequence end | `dechallenge_events` + `interventions_tried` + timeline anchors |
| 6 | **Dechallenge / rechallenge dashboard** | What happens on stopping/tapering/reinstating each agent — the constraint-3 discriminator made visible | deterministic: direction distributions per agent, reinstatement outcomes, `CONFOUNDED_BY_DECHALLENGE` rates, UNCLASSIFIABLE share as a first-class state | `dechallenge.json` |
| 7 | **Predisposition / trigger atlas** | Which predispositions and incidental exposures cluster with which causative classes? | classical: bipartite graph + Fisher enrichment; `exposure_reports` (incl. tolerated) as the sensitivity layer | `predisposition_mentions`, `exposure_reports.json` |
| 8 | **Coverage / honesty dashboard** | What can this dataset actually support right now? | deterministic: per-field `not_stated` rates, identity-scope mix, confidence histogram, arm-agreement stats, UNDERPOWERED prevalence, dropped-key counters | aggregate `meta` blocks + per-profile scan |
| 9 | **Corpus → pathway bridge** | Do corpus symptom clusters sit on curated mechanism pathways? | LLM-as-parser (never a trained model): descriptor-cluster → akapath pathway-slug mapping, shipped as *annotation* overlay with corpus counts; tier separation absolute (constraint 1) | atlas clusters × `akapath/graph/nodes.json` |
| 10 | **RAG / evidence-context lane** | What does published literature say about a powered cell? | LLM/RAG: OpenEvidence per powered cell (snow = deep, sackett = evidence-first, osler = clinical), citations kept as BibTeX; strictly a context panel — never upgrades tier or rank (constraint 1) | OE MCP (`oe_ask` / follow-ups in-thread) |

**Where RL genuinely fits: nowhere in v1.** There is no sequential decision environment, no
reward signal, and nothing an agent should learn to act on inside patient-derived counts.
The closest legitimate neighbor is information-gain *prioritization* of QA/annotation work
(bandit-flavored scheduling), which is a future lab-side tool, not an atlas view. Stated in
the OE consult for independent confirmation.

## 5. Non-negotiable viewer rules (constraint mapping)

1. Four-class denominators visible on every intervention cell — never a bare "helped" count.
2. `UNDERPOWERED` lane rendered as a distinct regime: denominators shown, ranking disabled.
3. Acute/tardive covariate only from dechallenge direction; `UNCLASSIFIABLE`/`INSUFFICIENT`
   is a first-class visual state (6,855 users — likely the default color of the atlas).
4. `CONFOUNDED_BY_DECHALLENGE` flag carried on every cell that has it.
5. Tier (source) and community frequency always two separate encodings, never one score.
6. Run parameters versioned and logged per atlas build (`PARAMS.md`); nothing moves silently.
7. ≥500 / ≥5,000 gates applied exactly as in the aggregates; the open pooled-vs-bounded call
   stays visible until the maintainer rules.
8. Privacy: aggregates only in any shipped HTML; `gate_privacy.py --target <build dir>` is a
   hard precondition; tooltips never carry corpus text (hashes + counts + refs at most, and
   only in owner-local builds).

## 6. Relationship to akapath's brainmap

**What the brainmap is** (verified from `akapath/tools/brainmap.mjs`, 857 lines): a Node
generator that folds ~1,216 pathway + target + locus nodes and ~18,046 edges into one
self-contained `graph/brainmap.html` — canvas force-directed, deterministic precomputed
layout (settled in Node, two layouts: flat + system-grouped disc via golden-angle anchors),
find-box with ANDed tokens, kind filter, phenotype filter, edge-mode and label-mode selects,
click side-panel, zero CDN. It is a curated *hypothesis graph*, human-built upstream.

**Decision: a sibling, not an integration.** The atlas is a 11,795-point high-dimensional
*point cloud* — a different data shape, interaction model (brushing/lensing, cluster
selection), and honesty regime. Sharing the design language only: self-contained HTML, no
CDN, precomputed layout, dark theme, find-box discipline. Brainmap's generator is untouched.
The §4-#9 bridge later links the two (shared slugs, URL params or a link-out panel) without
importing one build into the other.

## 7. Compute & cost posture

- Feature derivation + UMAP/PaCMAP + HDBSCAN + co-occurrence + sequence mining on 11,795
  sparse rows: **minutes on local CPU** (pandas / scikit-learn / umap-learn / hdbscan /
  PrefixSpan-style). No Modal job, no GPU, **expected cost $0** — far under the $100 flag
  line. akagrid stays idle for this task.
- The only future GPU-shaped case is embedding free-text descriptors at scale — that is
  LLM-shaped (OpenRouter's lane, pennies) or an akagrid-lit-style embedding job, and it
  requires an explicit egress decision first (`docs/DATA_EGRESS.md`). Default: not needed;
  normalized structured fields carry the signal.

## 8. Build phases

- **P0 — derivation** (needs write access): `features.py` + `derive.py`; emits
  `data/processed/atlas/atlas_v1.json` (coords, clusters, co-occurrence matrices, sequence
  stats, coverage stats) + `PARAMS.md`. No viewer yet.
- **P1 — hero viewer**: constellation + matrix + honesty dashboard in one self-contained
  HTML (`build_viewer.py`), UNDERPOWERED/POWERED regimes, privacy gate run before anything
  leaves the machine.
- **P2 — temporal layer**: trajectory archetypes + dechallenge dashboard + sequence mining
  views.
- **P3 — bridge & context**: descriptor→pathway mapping (LLM-as-parser), OE context lane on
  powered cells only.

## 9. Fable 5.1 handoff (when needed)

Fable is needed at P1, after write access + P0 outputs exist. Its brief = this document +
the `atlas_v1.json` contract (nodes: `user_hash`, `x`, `y`, `cluster`, `identity_scope`,
`platform`, `n_items`, descriptor counts; edges: none in v1 — adjacency is matrix panels).
Viewer requirements it must respect: §5 rules, no external network (self-contained), no
verbatim corpus text anywhere, INSUFFICIENT as a first-class state, denominators on every
intervention surface, UNDERPOWERED regime switch, keyboard/search parity with the akapath
feel. Fable builds the shell + interactions; the data pipeline stays in this repo.

## 10. OpenEvidence consult

Submitted this session, fire-and-forget → `<id>`
(profile `snow`; sackett/osler available for follow-ups in the same thread). The prompt
described the schema, the measured UNCLASSIFIABLE reality, all eight epistemic constraints,
and all ten planned views, and asked for: best method stack per view, named techniques,
parameter guidance for N≈12k sparse categorical data, bias/duplicate-voice/confounding
validation, citations, where RL does/does not fit, which views are indefensible as drawn,
uncertainty-display practice, and what the ten views miss. Answer retrieved this session
(status success, 17.9k chars); incorporated below (aggregate-level only; no patient text
was sent — the prompt contains methodology and counts from the public-safe manifest only).

## 11. OpenEvidence answer (snow) — incorporated findings

OE's verdict: the suite's governing scientific problem is **not visualization technique**
but four bias threats — confounding by indication/severity, selection/negativity bias of
support communities, informative censoring, and collider (Berkson) bias from conditioning
the whole corpus on "has akathisia". Our existing invariants (four-class denominators, no
bare helped counts, UNDERPOWERED lane, insufficiency as first-class state, tier ≠
frequency) were endorsed verbatim as non-negotiable. **RL confirmed: fits nowhere** — no
agent, no exploration, unconfounded action coverage absent; offline-RL "treatment policy"
mining of view-5 sequences would launder observational associations into prescriptions.
Only legitimate adjacent use: active learning to prioritize re-parsing for phenotype
anchors (annotation efficiency, not policy).

Adopted changes, per view:

- **#6 promoted** from "dashboard" to the **scientific core**: within-person
  case-crossover / self-controlled case series per agent; positive rechallenge (recurrence
  on reintroduction) is the strongest single causality signal in pharmacovigilance and the
  tardive-vs-acute discriminator; restricted to co-intervention-clean events; protopathic
  bias watch. Repeated stop/reinstate cycles per user = N-of-1 replication → its own
  analytic pillar, not a subsection.
- **#1 fixed for circularity**: phenotype is defined by dechallenge while outcomes are
  confounded by dechallenge → run the matrix **twice** (all reports vs
  dechallenge-unconfounded; confounded stratum separate, non-rankable); Bayesian
  hierarchical **Dirichlet-multinomial partial pooling** (posterior credible intervals,
  never point proportions; user as random effect); evidence-tier column rendered beside
  frequency.
- **#2 fixed for the 2-D artifact**: never cluster on the display embedding — MCA /
  latent-class reduction, or UMAP on precomputed **Jaccard/Dice** distance; cluster in
  **10–50-D**; HDBSCAN `min_cluster_size` 100–200, `n_neighbors` 30–50, `min_dist` 0;
  2-D map for display only; mandatory **color-by completeness / identity_scope /
  reporter_type / platform** to expose provenance artifacts; HDBSCAN noise rendered
  first-class (6,855 UNCLASSIFIABLE users will land there, correctly).
- **#3 fixed for censoring**: prefer **GBTM / latent-class growth** over DTW (or
  feature-based clustering / DTW k-medoids with Sakoe-Chiba band as fallback); explicit
  t₀ anchor (drug start ≠ onset ≠ join date); at-risk n shown per timepoint;
  censoring-aware Kaplan-Meier with left truncation — recovered people stop posting, which
  biases naive archetypes toward chronicity.
- **#4 upgraded**: raw co-occurrence confounded by completeness → **Ising/eLasso
  conditional-dependence network** + bootnet edge-stability; suppress unstable edges.
- **#5 guarded**: PrefixSpan/cSPADE + permutation tests vs chance; durable-identity only;
  posting order ≠ event order (immortal-time bias: late-chain interventions report only
  survivors).
- **#7 recast — was indefensible as drawn**: no akathisia-free comparator + collider
  conditioning → **within-case differential association** (hypergeometric + FDR), framed
  "among people with akathisia, predisposition A co-reports with cause X more than cause
  Y"; risk/enrichment/causal language banned; external population base rates required
  before any risk claim.
- **#8 built FIRST**: coverage/missingness gatekeeper incl. missingness-mechanism layer
  (MCAR/MAR/MNAR — almost certainly MNAR here: people report what is salient/negative);
  every other view links back to it.
- **#9 guarded**: annotation-only, visually distinct read-only lane; every corpus→pathway
  edge labeled "hypothesized"; forbidden from feeding rankings or the RAG layer.
- **#10 guarded**: RAG over computed aggregates only, citation-locked, numeric guardrails
  (may quote only denominators/intervals that exist in the store), automated
  faithfulness/groundedness checks.
- **Display rules**: small multiples per stratum/agent; Okabe-Ito categorical for the four
  outcome classes; diverging palette centered on "unchanged"; sequential palettes only for
  ordered magnitude; encode magnitude by position/length; strip plots below n≈20 (no
  implied densities); **hatched/greyed "insufficient data" glyphs — insufficiency visually
  LOUDER, not quieter**; value-suppressing uncertainty palettes; suppress any ranking when
  intervals overlap.
- **Six additions beyond the ten**: (a) self-controlled case-series pillar (above);
  (b) **negative-control exposures** — `exposure_reports` with no akathisia response as a
  built-in calibration set quantifying reporting/negativity bias; (c) censoring-aware
  natural-history survival modeling (left truncation, competing risks); (d)
  **community-belief-vs-evidence discordance meter** — corpus frequency vs RCT evidence
  tier as an explicit deliverable (operationalizes the tier≠frequency invariant);
  (e) cross-platform duplicate-voice entity resolution via structured drug-timeline
  fingerprints (not stylometry); (f) self-vs-caregiver concordance + polypharmacy
  co-exposure interaction signals.

OE offered a same-thread follow-up on case-crossover risk-window definition and the
co-intervention (simultaneous taper-plus-treatment) problem — available on request
(sackett or snow, same article thread).

**Revised build priority**: #8 coverage dashboard → #6 case-series pillar → #1 matrix
(dual-run) → #2 constellation (10-D corrected) → #3/#4/#5 → #7 recast → #9/#10 lanes.

## 12. Build status — 2026-09-19 (Fable 5.1 session, P0 + P1 delivered)

Treated as direct initiative. Everything below is in `pipeline/atlas/` (tracked) and
`data/processed/atlas/` (gitignored); `pipeline/atlas/README.md` is the handoff and the
`atlas_v1.json` contract. Run record: `pipeline/atlas/PARAMS.md`.

**Delivered, in the §11 priority order.** #8 coverage dashboard (first); #6 case-series
pillar (per-agent within-person ledger with positive-rechallenge / mirror / repeat-removal
counts and a co-intervention proxy); #1 matrix run three ways (all / unconfounded /
confounded-only) with Dirichlet-multinomial partial pooling and credible intervals, label
and pattern-layer strata, both constraint-7 bars on every cell; #2 constellation (Jaccard →
UMAP 10-D → HDBSCAN, 2-D display only, seed stability, dual-arm replicate check, log-odds
descriptors, zero-feature profiles as a first-class band); #4 descriptor atlas (buckets,
PMI, eLasso network with bootstrap stability); #7 recast as within-case co-report
association (Fisher + BH-FDR, no risk language); #3 and #5 to the extent the schema
supports them, with the rest declared INSUFFICIENT in the panel. Viewer: one self-contained
HTML (no CDN), local build with hashes and a public build without; the public build passes
`gate_privacy.py` mechanically (0 blockers, 0 warnings).

**Not built (P3, by design):** #9 corpus→pathway bridge and #10 OE context lane. The
tier column for the belief-vs-evidence meter has no source yet (`graph/` carries no
grounded intervention edges) and the viewer says so rather than inventing tiers.

**Findings the maintainer should read first.**

- 31.5% of profiles are empty and 4,174 of 11,795 (35.4%) carry no feature at all; the
  constellation renders them as a band, not as points.
- The eight archetypes are dominated by *what kind of content a profile has* (timeline-only,
  symptom-only, predisposition-only, causative-stated-but-anchors-unstated, dechallenge of
  an unnamed drug, the beta-blocker-tried group) plus one 3,975-profile anchored core. That
  is the provenance artifact the OE review predicted, made visible rather than hidden —
  colour the map by completeness to see it. Stability is real (ARI 0.93 across seeds;
  82.9% of dual-arm stale profiles land in the same cluster).
- Positive rechallenge (removal→improved AND reinstatement→worsened on one agent) exists
  for 36 named users across all agents; its mirror for 81. The N-of-1 pillar is therefore
  a small-numbers object on this corpus.
- Exposure negative controls: 56.5% of stated exposure responses are "worsened", 35.2%
  "tolerated" — the reporting/negativity calibration the atlas carries on every view.

**Maintainer decisions still open (rendered on every affected surface until ruled):** the
pooled-vs-bounded bar for all-comers tables; whether an identifier-free per-user point
cloud satisfies "aggregates only" for any public build.

## 13. Round-2 revision spec — legibility pass (owner-approved 2026-09-20)

a redesign of the epistemics**: every mechanic in plan §5 (four-class denominators, the
UNDERPOWERED regime, hatched INSUFFICIENT states, the confounded run, both power bars, the
banned-language boxes, no sort-by-outcome control) must survive unchanged. The GLM review
verified the derivation reconciles exactly with the standing aggregates (propranolol
841/341/109/194; 36 positive / 81 mirror / 384 repeat-removal; 3,714 empty; 7,621
embedded / 4,174 excluded; gate_privacy 0/0 on `public_build/`).

### 13.1 Code fixes that land with the re-skin

1. `build_viewer.py --clean-dir` must only ever empty a **dedicated build directory**
   (e.g. `public_build/`). Today it rmtree's the *parent* of `--out`, guarded by an
   "is under the atlas dir" check — with a custom `--out` directly in the atlas dir it
   would delete `atlas_v1.json` and the local build.
2. Case-series `totals`: `*_any_agent` figures are per-agent sums and double-count users
   positive on two agents. Report **distinct users** (or relabel as per-agent sums).
3. The 2 `disconnected_vertices` are counted but then silently absent from the canvas and
   from the not-embedded band; fold them into the band text so 11,795 reconciles.
4. Remove the stray `pipeline/atlas/__pycache__/` before commit.
5. README runtime line: measured 108 s, not "~10 min".
6. Matrix panel: one sentence noting rows are selected in the `all` run, so a key powered
   only by confounded reports cannot appear in the unconfounded run.

### 13.2 Legibility requirements (the work order)

Diagnosis of round 1 (why akapath reads and this does not): the landing tab is a
compliance report (11 tiles + ~14 charts + 4 dense tables); jargon is the interface
(Dirichlet κ, CrI, PMI, log-odds, eLasso, MNAR, raw snake_case enums as row labels); one
matrix row shows the same fact four ways across 14 columns at 12.5 px; the viewer never
states its own findings in sentences; the one visual view (constellation) is tab 4 and its
side panel leads with log-odds tables, its canvas paints no labels.

Requirements, all in `viewer_shell.html` (derivation untouched except §13.1):

- **R1 — "Start here" landing tab, default.** Five plain sentences, one number each, each
  linking to its tab. Must include: 1-in-3 profiles are empty (and that the band is real,
  not an error); only propranolol + 4 families clear the 500-person bar; 87.9% of named
  users can't be timed (so most strata are greyed on purpose); what the case-series 36/81
  mean in words; where the open maintainer calls live.
- **R2 — display dictionary.** Every visible label gets human wording; the formal token
  stays visible as secondary (tooltip/badge). Minimum set: UNCLASSIFIABLE ("no usable
  timing info"), UNDERPOWERED ("too few people to say anything — under 500"), INSUFFICIENT,
  confounded_by_dechallenge ("person was also coming off the causative drug at the time"),
  posterior mean [95% CrI] ("best guess and the range honesty allows"), κ/PMI/log-odds,
  eLasso, MNAR ("missing-ness follows what people choose to tell"), dual-arm, durable /
  thread-scoped, `on_initiation_or_increase`-class enums ("began right as the drug
  started/increased"), pattern names, the four outcome classes.
- **R3 — progressive disclosure.** Researcher columns (posterior CrI, stated, conflicting,
  anon, confounded reports) behind a "show details" toggle. Default matrix columns:
  intervention / named users / four-class bar / status badge.
- **R4 — tab structure.** Four visible tabs: Start here · Map · Treatments · Case ledger.
  Descriptors, Predispositions, Temporal, Itemsets, Coverage, Params collapse under an
  "Advanced" group. Keyboard 1–9 still reaches everything.
- **R5 — glossary.** One shared `?` tooltip component, ~15 terms, one line each, used
  everywhere a term first appears.
- **R6 — constellation.** Paint the top 1–2 descriptor words per cluster as on-canvas
  labels (humanized per R2), the way brainmap paints hub labels. Side panel leads with a
  one-line plain description per cluster; log-odds behind an expander. Keep the
  not-embedded band and every color-by axis.
- **R7 — type scale.** Tables at 14 px, row height ≥ 32 px, fewer columns per screen,
  no uppercase micro-headers as the primary hierarchy.
- **R8 — per-tab first line.** Each tab opens with one plain question it answers
  ("What can this dataset support right now?" / "What do people report trying, with what
  outcome?" / "What happens when they stop the causative drug?").

**Acceptance:** the maintainer reads Start-here cold and can say in their own words (a) what
the corpus can and cannot support, (b) what the map shows, (c) what the one powered
treatment row says. All §5 rules still pass: gate_privacy 0/0 on `public_build/`, no
sort-by-outcome control, denominators everywhere. Rebuild both targets after §13.1's
B2/B3 (regenerate `atlas_v1.json`) and re-run the gate.

**Commit gate (maintainer decision 2026-09-20): commit only after this round lands** —
`git add pipeline/atlas docs/PROFILE_ATLAS_PLAN.md CLAUDE.md` (excluding `__pycache__`).

### 13.3 Round-2 delivery note (2026-09-20, Fable 5.1) — awaiting maintainer eyeball

All of §13.1 landed (`--clean-dir` now refuses anything but a dedicated `*.html`-only
directory below the atlas dir; distinct-user totals; plotted / disconnected / not-embedded
reconciliation carried in `constellation.reconciliation` and printed in the band; no
`__pycache__`; README runtime; matrix row-selection sentence) and all of §13.2 R1–R8 in
`viewer_shell.html` only. `atlas_v1.json`, both builds and `PARAMS.md` were regenerated;
`gate_privacy.py` on `public_build/` is 0 blockers / 0 warnings.

One number changed meaning, in the honest direction. The "36 positive / 81 mirror / 384
repeat-removal" figures in §12–§13 were per-agent sums over the 39 drugs above the
25-person floor, so they *under*-counted people on drugs below the floor (and could in
principle double-count a person on two drugs). Distinct named people across every drug are
**49 positive rechallenge, 99 mirror, 401 repeat removal**; the per-agent sums are kept
only as the table's column totals and labelled as such. Start-here uses the distinct
counts. In this run `disconnected_vertices` is 0 and the reconciliation flag is `true`
(7,621 drawn + 0 + 4,174 not embedded = 11,795).

Not committed: the maintainer reads Start-here cold first (§13 acceptance), then
`git add pipeline/atlas docs/PROFILE_ATLAS_PLAN.md CLAUDE.md`.
