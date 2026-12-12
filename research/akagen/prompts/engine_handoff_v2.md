# akagen engine — review after night r1 and handoff for the next session

*Written 2026-09-21 by the harness (Fable 5.1) session after reading every artifact the DeepSeek
Harness (GLM 5.3 Flash) session produced: nine commits, `engine/`, both run directories, the
global ledger, the preview graph, and the checklist's decision register U1–U26. Numbers below
were recomputed from the files, not taken from the reports. HYPOTHESIS WING: nothing here is
evidence or treatment guidance; agreement is model consistency only (AGENTS.md rules 1, 5).*

on permission and sandbox, `approval/policy ask`. Goal line: `Build the hypothesis ledger on
resolved mechanism families and re-plan from hypothesis state; no OE asks until §6 Phase 1 is
green and the maintainer has seen the night-r2 tranche.`
Paste the block in §8.

---

## 1. State, verified from files

| Item | Measured |
|---|---|
| Git | 9 commits from `a40049c` (baseline) to `4d81aa2`; working tree clean except `runs/graph_preview/` (untracked) |
| OE asks | 62 logged (12 test + 50 night); 24 went out on OE's default Light model (recorded honestly as `osler` after the maintainer's mid-run catch), 38 on `snow` with the profile on the wire; 0 failures, 0 throttles, 0 aborts; one possible orphan (night ask 13, killed in flight) |
| Pacing / health | minimum gap between asks 140 s; `oe_health` green pre-run, on resume, end of run |
| Extraction | 62/62 first-attempt gemini-3.8-flash; OpenRouter total for the whole session **$1.02** |
| Throughput | snow latency median 310 s (osler 83 s); 38 snow asks took 4 h 14 min, about 9 asks/hour |
| Frontier | 657 cells (600 A / 40 B / 17 C); 62 `extracted`, 595 `unasked`, **0 frozen, 0 contested, 0 quarantined** |
| Consensus (night) | 279 claim variants → 239 clusters: 7 MAJORITY, 8 SPLIT, **224 singletons**, 7 direction conflicts |
| Phase C | 13 cells, 105 compound blocks; fit: 51 matches / 39 state-dependent / 15 opposes; specificity high only 12 |
| Phase B | 67 claims carry a parseable `CHAIN` ("→"-separated); nothing consumes them |
| Preview graph | `runs/graph_preview/`: 298 nodes (287 mechanisms, the old 11 symptoms), 627 edges, "49 runs" (asks pooled as runs), 28 isolated mechanisms, 210 nodes without plain-language titles; canonical `runs/graph/` untouched, as the brief required |

What the session did well, so it is not relitigated: the four ledger rules are enforced by code;
the run contract (serial, paced, checkpointed, pidfile, fatal-text abort, health logged) matches
the brief; the profile bug was fixed fail-closed with 24 append-only ledger corrections rather
than a rewrite; intervention-shaped census seeds were excluded with reasons; every unilateral
decision is logged; the privacy scan re-renders each question and compares hashes.

---

## 2. What the night actually found (the reading the 81 KB report does not give)

Across 36 dissect asks on different descriptors, the same handful of mechanism families keep
appearing. Counting by keyword over the night's 239 clusters:

| Family (keyword group) | clusters | ask-mentions |
|---|---|---|
| locus coeruleus / noradrenergic hyperactivity | 22 | 43 |
| accumbens core–shell mismatch / mesolimbic DA hypofunction | 29 | 39 |
| GABAergic disinhibition / hypofunction | 30 | 34 |
| 5-HT2A/2C serotonergic suppression of dopamine | 26 | 28 |
| insula / interoceptive / salience misattribution | 25 | 28 |
| amygdala / CRH / BNST threat circuits | 22 | 22 |
| glutamate / astroglial GLT-1 / NMDA | 19 | 19 |
| HPA / cortisol / orexin / circadian | 18 | 19 |
| D2 supersensitivity | 14 | 14 |
| D2 blockade / indirect pathway | 14 | 14 |
| (everything else) | 42 | — |

Two readings, and the engine cannot yet tell them apart: (a) a **shared downstream funnel**
(noradrenergic surge + ventral-striatal drive-without-discharge + interoceptive misattribution)
through which every descriptor is routed, with descriptor-specific residue on top (insula/
salience for ego-alien terror and unrecognizable familiars; HPA/orexin/circadian for no relief on
waking and the pre-dawn surge; astroglial GLT-1 retraction, D2 supersensitivity and microglial
priming for failed adaptation; somatosensory GABA gating for current-flooding); or (b) the
**retrieval model's prior**, returned regardless of the question. §4 D5 is the control that
decides. Until it runs, "agreement" between cells is not a finding.

---

## 3. Findings, ranked by how much they block the next night

**F1 — Agreement is an artifact of name variance; the freeze rule is dead.** 224 of 239 clusters
are singletons because `aggregate.py` clusters by token overlap and the frontier's `ident()` is
the raw name: "GABAergic disinhibition/hypofunction" is 30 clusters for 34 mentions. The pilot's
stage 2.5 (`pipeline/normalize.mjs`, `consolidate.mjs`) was never run on engine claims (no
`normalized.json` in any engine run). Consequence: no cell can ever reach `frozen` or `contested`,
the graph shows 287 mechanism nodes for perhaps 40–70 real families, and cross-cell convergence
(§2) is invisible in every summary. **Fix: a persistent family registry (§5 step 1).**

**F2 — Breadth-first over 600 A cells means no depth for ten nights.** `eligible()` allows a
second ask only for adjudication on a contested cell; contested requires two asks. With 595
unasked cells and ~55 asks a night, the planner will spend ~10 nights asking every insult × state
slice once. The night's own data says the state axis is largely redundant: the four terror@state
asks each returned the same six families with `STATE:` tags inside the blocks. **Fix: ensemble
depth N=2 per cell before state expansion, and collapse the A matrix (§5 step 4).** Depth is the
pilot's own design (N independent runs of one prompt, `disable_caching: true`); a second ask
under the same template with the suffix "(independent consultation 2 of 2)" is a new hash by
the brief's own rule and stays within the 3-ask cap.

**F3 — 24 cells are "extracted" on the Light model and can never be re-asked.** The osler asks
returned 6 claims per answer versus snow's 7, in a quarter of the time, and are now pooled with
snow answers in both consensus files. **Fix: profile mismatch is an eligibility reason** (a snow
re-ask counts as the cell's depth ask). These 24 cells are the highest-priority descriptors, so
this is also where depth is most wanted.

**F4 — The graph loses everything the engine adds.** `EXPLAINS` strings are free text ("#1 inner
restlessness", "the explanandum (S-pressure-buildup)"); 26 claims map to no symptom and 28
mechanisms are isolated; the 15 explananda are not nodes; `components`, `state` and `chain` are
dropped by `build_graph.py`; agreement denominators pool asks across different questions
("mentioned by 17 of 49 runs"); `meta.runs[].profile` is null; the plain-language catalog covers
only the 77 pilot nodes. **Do not rebuild the graph before F1.** Then a data-contract v1.1: nodes
are families, explananda are symptom-kind nodes with ids `akagen-explananda/v1:<id>`, edges carry
`components` and `state`, `run_ids` are ask ids with the cell recorded, and the language catalog
is generated per family (§5 step 8).

**F5 — No shared-bias control exists.** AGENTS.md rule 5 says the funnel in §2 may be the
ensemble's own mode. Three cheap controls: a negative-control cell each night (a normalized
descriptor that is not akathisia-related, and a scrambled explanandum) to measure how often the
funnel families appear regardless of question; cross-profile asks (`sackett`) on the top three
families only; and a citation-existence pass over `KEY EVIDENCE` strings using akapath's
`tools/lib/pubmed.mjs` pattern (free E-utilities, ≥ 400 ms throttle, 429 never cached) so
"literature_anchored: 239/239" stops meaning "a string was present".

**F6 — Phase C is orphaned.** 105 compound blocks live in 13 `compounds.json` files and the
report; nothing accumulates across cells, and the same ligand class appears under five phrasings
("5-HT2A/2C antagonists", "5-HT2A receptor antagonists / inverse agonists", "non-selective
5-HT2A-antagonist antidepressants"). The treatment-language lexicon over-fires on C cells: 17 of
22 flags are the word "repletion", which in a compound block *is* the mechanism. **Fix: a
compound registry keyed by canonical ligand class, joined to the seeds it serves, and a
per-phase lexicon.**

**F7 — Chains are unparsed.** 67 `CHAIN` strings are well-formed
(`insult → first perturbed node → intermediate → downstream`). They are the backtrace product
the maintainer asked for and nobody reads them. **Fix: a chain parser and a cross-insult chain table
(§5 step 2).**

**F8 — The morning report buries the result.** 800 lines of per-cell dumps, then a §8 summary
that says "agreement: none". The maintainer needs, on the first screen: families table with mention
counts and which descriptors each explains, families new tonight, contested directions, the
compound table, the chain table, cells frozen, cost, anomalies. Per-cell detail goes to an
appendix file.

**F9 — Throughput math.** The binding constraint for snow is wall-clock (about 9 asks/hour with
310 s latency plus 75 s pacing), not the 57/hour account ceiling. A night is 60–70 snow asks; the
cap of 120 is unreachable and should not be planned for. The latency-baseline guard must be per
profile: an osler baseline would abort the first snow ask.

**F10 — Small correctness items.** `EXPLAINS` must be ids from a fixed vocabulary (10 descriptor
ids + 15 explananda ids + `core`). Write `profile` into the engine consensus `summary.runs` so the
graph registry stops showing "profile not supplied". `tranche.json` still says `snow` for the 24
osler asks (immutable plan artifact; the ledger is truth; say so in the report). Decide whether
`runs/graph_preview/` is scratch (add to `.gitignore`) or an artifact (commit it). The viewer's
"Runs" filter and "size = runs" wording are wrong for engine data until denominators are per cell
and the unit is "independent consultations".

---

## 3½. The structural fault under F1, F2, F5 and F7: the engine is question-centric

F1–F7 are symptoms of one design choice in the brief that the session implemented faithfully:
**the engine's state is a ledger of questions, and progress is defined as cells covered.**
"Every corner" was encoded as a fixed 657-cell matrix. That is the wrong shape for a research
engine, for three reasons the night's own data shows:

- The matrix multiplies axes the answers already carry (every block came back with its own
  `STATE:` tag), so most cells buy nothing new (F2).
- It has no notion of a hypothesis's life cycle. It cannot express the one sentence that matters
  after night r1: "locus coeruleus–noradrenergic hyperactivity was named in 43 consultations
  across 30 descriptor cells, is contested on direction in 3, has never been falsified, and has
  never been discriminated from insula–salience misattribution for the terror descriptor" (F1).
- It cannot tell replication from recitation, because the unit of agreement is the cell, not
  the hypothesis, and there is no control cell (F5).

**The foundation to build instead: a hypothesis ledger as primary state, with the coverage
matrix demoted to an index.** Each family (§5 step 1) carries a status derived, like
`applyLedger` today, from events:

| status | derived from |
|---|---|
| `proposed` | named in one consultation |
| `replicated` | named in ≥ 2 independent consultations (same or different cells) |
| `contested` | direction or component disagreement across consultations |
| `residual-tested` | a residual ask (D1) on its descriptor either re-found it or did not |
| `discriminated` | a discriminating observation exists for it against a rival (D2) |
| `grounded` | its `KEY EVIDENCE` strings resolve to real papers (F5, free) |
| `chained` | at least one parsed chain links an insult class to it (F7) |
| `mapped` | at least one compound-registry entry serves it (F6) |
| `frozen` / `stale` | no transition in N nights / past a staleness horizon |

The planner then derives the next tranche from **hypothesis state, not cell coverage**: families
that are proposed-but-unreplicated (depth), contested (adjudicate on the other profile),
competing for one descriptor (discriminate), descriptors whose only families are the funnel
(residual), families with no chain (backtrace), families with no compounds (Phase C). The four
ledger rules survive unchanged (hash dedupe, ≤ 3 asks per question, freeze, aim-by-last-tranche);
they are re-targeted at hypotheses. The coverage matrix remains as the record of *under which
descriptor × insult × state* each family has been observed, which is what "every corner" should
have meant: the corners of hypothesis space, not of a question grid.

This is the Discovery Lab's event-driven loop (`cureallaka/DISCOVERY_LAB.md` §3, §5;
`agents/ORCHESTRATION.md` §4) instantiated inside akagen with OpenEvidence as the generator:
dissect/backtrace are Pass A, the citation-resolve pass is Pass B, residual and contradiction
asks are Pass C, the discriminator asks are Pass E, and the status derivation is Pass F (pure
code, no model). Families are also the join key when a hypothesis graduates by hand into
cureallaka's backlog. Cost of the change: the family registry is the prerequisite either way;
the hypothesis ledger is `families.json` plus one status-derivation function; the planner
rewrite is one file. The report's first screen becomes the hypothesis table, which is the
morning read the maintainer has been missing.

---

## 4. Creative directions, ranked by value ÷ cost

**D1 — The residual pass.** Once families exist, the most-repeated families become an *exclusion
list* for a second template (`dissect_v2_residual`): "mechanisms other than the following, which
sibling consultations already named: …". This is the inverse of the anchoring hazard (it forbids
re-finding, it does not ask for support) and the strongest anti-circling move available. If a
descriptor returns nothing outside the funnel, that is a finding worth a line in the report.

**D2 — The discriminator pass (the Lab's Pass E).** For each descriptor with two competing
families (ego-alien terror: LC-noradrenergic surge vs insula-salience misattribution), one ask:
"what observation or measurement would most efficiently tell these two apart?" Output is a list
of discriminating experiments, which `DISCOVERY_LAB.md` §4 names as the real deliverable.

**D3 — The time-resolved chain.** For `T-failed-adaptation` and `T-single-exposure-onset`, a
template that demands timescales per chain step (hours / days / weeks / months) and a reversibility
judgement per step. That is the maintainer's question about the window after the insult in which
adaptation can still be reversed, asked in a form that produces a testable timeline.

**D4 — Cross-insult chain comparison.** With chains parsed, tabulate which downstream nodes every
insult class converges on and which upstream steps are insult-specific. That is the "all causes,
all cases" view, and it falls out of F7 for free.

**D5 — Negative controls as a standing line item.** Two asks per night, forever, reported as the
base rate of each family. A family that appears in controls as often as in real cells is the
model's prior, not a signal.

**D7 — Descriptor provenance and the literature-recognition gap (Phase L).** The 15 explananda
are hand-written paraphrases. The maintainer tested OE `osler` with one open question about how people with akathisia
describe the condition in their own words (2026-09-21, no prior context;
saved at `engine/ledger/literature_voice/2026-09-21_osler_community_voice.md`). The answer is
good and revealing in two ways. It is the *literature's* rendering of the patient voice (DSM-5,
CNS Drugs and Lancet Neurology reviews), and it stays inside the classic vocabulary: inner
restlessness, urge to move, legs, dysphoria, partial relief by movement. It does not contain
pressure/explosive build-up, ego-alien terror, no relief on waking, unrecognizable familiars,
current-flooding or windows/waves, which `cureallaka/docs/VERNACULAR.md` §1 records as the
corpus's dominant and unmapped descriptors. So OE cannot be the *writer* of the community
descriptors: the literature can only return neighbours of its own vocabulary, and feeding its
phrasing into dissect prompts would pull every answer back toward the funnel (the anchoring
hazard in a second form). It did surface literature-attested features the list lacks: relief by
passive motion (riding as a passenger), which places the urge among sensorimotor urge disorders
and discriminates mechanisms; partial and temporary relief by movement; the legs-to-whole-body
severity gradient; and the misread-as-anxiety → dose-increase cascade.

The foundation this implies: **three provenance-tagged descriptor sources, kept separate.**
`source: corpus` (normalized descriptor types with aggregate user counts, the real community
voice, which lives only in cureallaka and reaches prompts as labels and counts, never text),
`source: maintainer` (the paraphrases now in `explananda.json`), and `source: literature` (OE-derived
terms with the article id and references as given). Three changes:

1. Add the two literature-sourced explananda `P-passive-motion-relief` and
   `P-partial-relief-by-movement`, tagged `source: literature`, as positive controls: an engine
   that cannot recover the known sensorimotor-urge account for them is broken.
2. **Phase L, on `osler`, about 20 asks, one per explanandum**: "Is this descriptor recognized
   in the literature on akathisia? Under which names? Which features? Cite." Output per
   explanandum: recognition status (recognized / folded into a broader term / absent), literature
   aliases, cited features. Osler is the right profile for a synthesis question (85 s, 6 blocks;
   the maintainer's test answered well); snow stays for mechanism asks. The result is a
   **recognition map**: which community descriptors the literature has no word for. That map is
   the subjective/physical gap measured as a vocabulary gap, it costs one osler night, and it
   tells the residual pass (D1) where the literature is most likely to be silent.
3. Ask cureallaka's side for a **descriptor inventory with user counts** beyond the top ten
   (aggregate only, ≥ the constraint-7 floor per row; profile symptom features exist, no
   aggregate file does — verified 2026-09-21). That is the rounding-out the maintainer asked for,
   from the honest source. Until it exists, the corpus rows in `explananda.json` stay at 15 with
   VERNACULAR §1 as their citation.

Literature-derived text may appear in the ledger and the report as display and context, tagged;
it does not enter a dissect or backtrace prompt except as an alias list, and never in a form
that names a mechanism.

**D6 — The graph as families, last.** Nodes = families sized by independent consultations,
explananda as the ring, chain edges as a second edge kind, compounds as a third node kind, and
per-cell agreement. The viewer needs only a wording change and the v1.1 contract.

---

## 5. Ordered work plan (Phase 1 needs zero OE asks)

1. **Family registry.** `engine/lib/families.mjs` + `engine/ledger/families.json` (persistent
   across nights; each family: id, canonical name, aliases, system, canonical targets, direction
   votes, first_seen). Seed deterministically (system + target tokens + direction signature), then
   run the existing `pipeline/normalize.mjs` and `consolidate.mjs` over all engine claims (cost
   under $0.50), then map every claim to a `family_id`. Recompute per-cell consensus and frontier
   agreement/conflicts on family ids. Acceptance: night-r1 239 clusters → ≤ 70 families; the
   locus coeruleus group is one family; `check.mjs` reports family coverage of claims ≥ 95%.
2. **Chains.** `engine/lib/chains.mjs` → `runs/<stamp>/chains.json` (steps split on "→",
   normalized to family ids where matched, raw otherwise) and a cross-insult table in the report.
3. **Compound registry.** `engine/ledger/compounds.json` keyed by canonical ligand class (same
   normalize pass), with seeds served, direction fit, state caveats, contradiction risks, mention
   counts. Scope `TREATMENT_SOFT_RE` per phase so "repletion" does not flag C cells.
4. **Planner v2 (§3½).** Tranches derive from hypothesis status; the coverage bands become
   tiebreakers. Within that: (a) depth: eligibility for a second same-profile ask with the numbered
   consultation suffix, capped at 3 per cell; (b) collapse: A cells with insult ≠ any *and*
   state ≠ any move to a `deferred` band reachable only by adjudication or explicit maintainer
   request (keep ids and history); (c) osler-mismatch cells are eligible for a snow re-ask and
   rank first; (d) B phase: one `any`-state ask per insult class before depth (vmat2-depleter,
   opioid-withdrawal, polypharmacy-stack are entirely unasked); (e) per-profile latency
   baseline; (f) night cap expressed in asks *and* hours.
5. **Templates v1.1.** `EXPLAINS` as ids from the fixed vocabulary; everything else unchanged;
   new `template_version` strings so hashes stay honest. Prepare `dissect_v2_residual` (D1), the
   negative-control cells (D5) and the Phase L `recognize_v1` template on `osler` (D7) but do
   not ask. Add `source` to every explananda row and the two literature-sourced rows (D7).
6. **Report v2.** First screen = tables (families, new families, contested, compounds, chains,
   frozen cells, cost, anomalies); per-cell dump to `report_cells.md`.
7. **Doctor.** `check.mjs` gains: family coverage, chain parse rate, compound registry integrity,
   per-phase lexicon, and a refusal to plan a night whose tranche exceeds the wall-clock budget.
8. **Language catalog for families** (needed before any graph rebuild): plain-words label and
   one-line summary per family, generated with gemini-3.8-flash under the same display-only
   contract as `pipeline/graph_language.json` (Astra if the maintainer prefers; about $1). Then the
   graph contract v1.1 (F4) and a rebuilt preview. The canonical `runs/graph/` stays as it is.

Only after steps 1–7 are green and the maintainer has seen the tranche: **night r2**, cap 60 snow
asks plus up to 20 Phase L asks on osler (D7; cheap, run first), in this order: the 24 osler cells re-asked on snow (they double as depth), 2 negative
controls, 5 residual asks on the five §4.2 priority descriptors, 5 backtrace asks (one per
unasked insult class at `any`), and the remainder as second asks on unmapped any × any cells.
Then stop. Night r3 is decided by the r2 report.

---

## 6. Acceptance criteria before night r2

- Families: ≤ 70 for night r1; every claim carries `family_id`; frontier recomputed shows at
  least the cells whose two osler+snow asks agree as `frozen` or `contested`.
- Chains: ≥ 60 of 67 parse; cross-insult table renders.
- Compounds: registry has ≤ 60 canonical classes for the 105 blocks; C-cell lexicon flags fall
  from 17 to the genuine ones.
- Planner dry run: prints the r2 tranche above with `why_now` per ask; 0 hash refusals; the
  wall-clock estimate is under 8 hours.
- `check.mjs` green; git committed; report v2 first screen fits on one page.

---

## 7. Do-not list

- Do not run night r2 before F1. More asks on top of unresolved names deepen the artifact.
- Do not rebuild or replace `runs/graph/` until families and the v1.1 contract exist; the preview
  directory is for looking, not for shipping.
- Do not raise the cap past 60 or the pace under 75 s; the rate-limit rule stands.
- Do not delete or rewrite ledger history; corrections are append-only events, as done for the
  profile bug.
- Do not use `z-ai/glm-5.3-flash` as an extractor or normalizer, and do not route adversarial or
  falsification payloads to `anthropic/claude-fable-5-1`.

---

## 8. Paste block for the DeepSeek Harness window

```
GOAL: Resolve mechanism families, chains and compounds from the engine's 62 asks; re-plan
the engine for depth before breadth; then stop. Zero OpenEvidence asks this session unless
the maintainer writes "go" after seeing the night-r2 tranche. Work in

READ IN FULL, IN THIS ORDER:
  AGENTS.md                              the six rules
  prompts/engine_handoff_v2.md           this review: §3 findings, §5 plan, §6 acceptance
  engine/PHASE0_CHECKLIST.md             your own decision register U1–U26; keep appending
  engine/lib/frontier.mjs, plan.mjs      what you are changing (eligibility, bands, depth)
  pipeline/normalize.mjs, consolidate.mjs, aggregate.py   the stage-2.5 you will reuse
  engine/runs/2026-09-20_night_r1/report.md §8   what the last night reported

WORKING RULES (unchanged): you orchestrate and script; you are never the extractor or
normalizer arm; one file per turn under ~150 lines; run it, read the real output, record
it in the checklist; read-only across ../akapath and ../cureallaka; write only inside
akagen/; conservative option when ambiguous, logged, keep going; check.mjs stays green.

PHASE 1 (handoff §5 steps 1–8, zero asks): family registry with normalize/consolidate over
all engine claims → hypothesis ledger with status derivation (handoff §3½: proposed /
replicated / contested / residual-tested / discriminated / grounded / chained / mapped /
frozen) → per-cell consensus and frontier agreement on family ids → chains.json → compound
registry → planner v2 driven by hypothesis status (depth suffix, deferred band, osler
re-ask, B any-state first, per-profile latency baseline, wall-clock cap) → templates v1.1 (EXPLAINS ids)
plus dissect_v2_residual, negative-control cells and the Phase L recognize_v1 template
(osler) prepared; explananda rows tagged with source → report v2 → check.mjs
additions → family language catalog. Commit after each step.

THEN: dry-run the night-r2 tranche exactly as §5 describes (cap 60) and REPORT BACK with:
pwd; git log --oneline; the families table for night r1 (count, top 15 with mentions and
descriptors explained); the chain cross-insult table; the compound registry size; the
planner's r2 tranche with why_now and the wall-clock estimate; check.mjs output; every
unilateral decision. Do not start night r2.
```
