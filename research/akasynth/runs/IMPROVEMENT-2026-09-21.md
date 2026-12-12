# Status ledger — WP-3 (akasynth), 2026-09-21

Work package: `AKATHISIA_IMPROVEMENT_2026-09-21/handoffs/WP-3-akasynth.md`.
Operating rules: `AKATHISIA_IMPROVEMENT_2026-09-21/handoffs/COMMON_RULES.md`.
Baseline: branch `master`, HEAD `401cb82`, working tree clean (verified `git status --short` → empty).

Session discipline: knowing session w.r.t. the pre-2011 blind arm. Deterministic tools may be
run inside `blind/`; **no content under `blind/` is authored or edited by this session**.
No score is written by hand anywhere (AGENTS.md §"The one rule that matters most").

Status vocabulary: DONE / PARTIAL / SKIPPED / BLOCKED.

---

## T0 — Orientation

| item | status | evidence |
|---|---|---|
| Read COMMON_RULES.md, WP-3 handoff, AGENTS.md, README.md, docs/EPISTEMICS.md, docs/MANUSCRIPT.md | DONE | — |
| Baseline verified | DONE | `git log --oneline -1` → `401cb82`; `git status --short` → empty |

---

## T1 — References — **DONE**

| step | status | evidence | commit |
|---|---|---|---|
| T1.1 resolve PMID 1979500 and add via tool | DONE | see below | `7804736` |
| T1.2 all prose PMIDs/DOIs in index | DONE | see below | `7804736` |
| T1.3 regenerate REFERENCES.md, replace `[TBD]` | DONE | see below | `7804736` |
| T1.4 Poyurovsky journal inconsistency (+2 same-class) | DONE | see below | `7804736` |

**T1.1.** `node tools/ground.mjs --pmid 1979500` →
`{"title":"Pharmacological characterization of tardive akathisia.","journal":"Biological psychiatry","pubdate":"1990 Nov 1","first_author":"Sachdev P","authors":"Sachdev P, Chee KY"}`.
It resolves, and matches the manuscript's prose attribution at l.475 ("Sachdev & Chee's single
challenge") on authors and era, so the prose needed no change. Because `ground.mjs`'s
model-driven pass only collects identifiers that appear on a *model edge*, and this one is
cited only in prose, the tool could not add it. Rather than hand-write the record (forbidden),
`tools/ground.mjs` gained a `--merge [--claimed-by <label>] [--expect-title <t>]` mode that
writes the record through the same code path and the same status semantics. Command run:
`node tools/ground.mjs --pmid 1979500 --merge --claimed-by "docs/MANUSCRIPT.md#7-E2"` →
`MERGED PMID:1979500 status=resolved -> evidence\index.json`.
Status is `resolved`, not `verified`, because no edge-claimed title existed to overlap-check
it against — the tool's own semantics for that case (`score-all.mjs` l.54 treats
`resolved` as grounded, and no edge cites this id, so no score can move).

**T1.2.** `grep -on "PMID[: ]*[0-9]\+" docs/MANUSCRIPT.md` → 4 hits (l.462 `PMID 9517914`,
l.475 `PMID 1979500`, l.488 `PMID 23728612`, l.628 `PMID 2567492`).
`grep -on "10\.[0-9]\{4,\}/[^ )\"]*" docs/MANUSCRIPT.md` → no match (zero prose DOIs).
Three of the four were already in `evidence/index.json`; the fourth is T1.1. After the merge
all four are present. Nothing left to flag.

**T1.3.** `node tools/emit-references.mjs` → `REFERENCES emitted: 63 main + 79 blind evidence
records`. The committed `docs/REFERENCES.md` was **stale**: its headings claimed
`Main-arm evidence (62 records)` / `Blind-arm evidence (pre-2011 restricted; 20 records)`
while `blind/evidence/index.json` holds 79 — run-2 and run-3 added 59 blind records and the
file was never regenerated. Diff: +60 reference lines, 0 removed.
The manuscript's `[TBD]` placeholder was replaced with generation markers
(`<!-- REFERENCES:BEGIN ... -->` / `<!-- REFERENCES:END -->`) and `emit-references.mjs`
gained a `--manuscript` mode that splices the same generated list between them, so the
manuscript's reference list is generated, never hand-maintained, and cannot drift from the
index. `node tools/emit-references.mjs --manuscript` →
`MANUSCRIPT references spliced: 63 main + 79 blind`.
The section's first line states the tool names, the source files and the generation date, and
distinguishes `resolved` from `verified`.
*Caveat recorded:* the tool stamps `new Date().toISOString().slice(0,10)`, i.e. the **UTC**
date, which was already **2026-09-22** when the splice ran, while this work package is dated
2026-09-21 local. The stamp is machine-produced and left alone rather than overridden.

**T1.4.** The inconsistency is in `models/serotonergic-5ht2a-overdrive.json`, not in the
manuscript (`grep -rn -i poyurovsky docs runs evidence models experiments` → no manuscript
hit). The mirtazapine trial is **PMID:16497273** (Poyurovsky 2006), *Biological psychiatry*
2006 Jun 1; 10448449 is the 1999 mianserin trial, *The British journal of psychiatry*, as the
handoff states. Two edges carried hand-entered `journal` values contradicting the resolved
record:

| file | PMID | edge said | PubMed says |
|---|---|---|---|
| serotonergic-5ht2a-overdrive.json | 16497273 | International Clinical Psychopharmacology | Biological psychiatry |
| serotonergic-5ht2a-overdrive.json | 10448449 | Journal of Clinical Psychopharmacology | The British journal of psychiatry |

A repo-wide audit of every `journal` field on every main-arm model edge against
`evidence/index.json` found **12** mismatches, of which **10** are stylistic ("American
Journal of Psychiatry" vs PubMed's `fulljournalname` "The American journal of psychiatry";
"Brain Structure and Function" vs "Brain structure & function") and **2 more** are genuine
wrong-journal errors of exactly the Poyurovsky class:

| file | PMID | edge said | PubMed says |
|---|---|---|---|
| dopamine-error-inverted-u.json | 16476934 | Movement Disorders | Neurology |
| noradrenergic-interoceptive-gain.json | 12154366 | Current Opinion in Neurobiology | Nature reviews. Neuroscience |

For both, the **PMID is correct** (title overlap 1.00, matching authors and year) — only the
journal field was false — so they were corrected too. *Judgement call recorded:* the handoff
names only Poyurovsky, but leaving two discovered, verifiably false metadata fields in place
would violate COMMON_RULES item 7. The 10 stylistic differences were **not** touched.
Each corrected edge carries a dated `note` naming the old value and the resolved record.
*Second judgement call:* the agent-entered `title` variants were deliberately **left
unchanged**, so that `ground.mjs`'s title-overlap check keeps measuring the agent's claim
rather than a value copied back from the resolver. No `tier`, `epistemic`, `relation` or
`evidence_id` was touched, so no score can change (verified in T6).

**Index integrity after T1.** `node tools/ground.mjs` →
`GROUND[main]: {"resolved":62,"not_found":0,"title_mismatch":0,"format_only":0,"errors":0}`.
A semantic diff of `evidence/index.json` against `HEAD:evidence/index.json`, ignoring the
`checked` timestamp, reports: keys 62 → 63, added `PMID:1979500`, removed none, **0 records
changed**. (Note: an early careless `node -e "import('./tools/ground.mjs')"` syntax-check
executed the full model-driven pass with output suppressed; it refreshed every `checked`
timestamp. The pass is one the work package requires anyway (T6) and the semantic diff above
confirms it altered no record content.)

## T2 — Abstract / status-number sync — **DONE**

| step | status | evidence | commit |
|---|---|---|---|
| T2.1 `tools/manuscript-numbers.mjs` | DONE | `node tools/manuscript-numbers.mjs` (and `--json`) | `36ab8a2` (tool) |
| T2.2 correct Abstract + body, provenance note | DONE | see table below | (this commit) |

**What "21" was counting — resolved before changing it.** The handoff required determining
this rather than guessing. Evidence:

1. `git log -S "21 grounded contradiction" -- docs/MANUSCRIPT.md` → the phrase was introduced
   in commit `db6e576`. At that commit `models/` already carried **41** contradiction edges,
   so 21 was never the total, not even when written.
2. Walking every commit that touched `models/` and counting `"relation": "contradicts"`, the
   total goes 3 → 12 → 15 → 17 → 23 → 26 → 30 → 35 → 38 → 41. **21 never occurs**, so it is
   not a stale total either.
3. Grounded-only is not the explanation: all 41 main-arm contradiction edges are grounded
   (`manuscript-numbers.mjs`: `total = 41 (all grounded: 41)`).
4. Classifying the 41 by the marker in their own claim text gives **21 prefixed `PASS-C:`**,
   3 prefixed `TENSION`, 17 unprefixed. So **21 = the contradiction edges produced by the
   dedicated Pass-C falsification pass**; the other 20 entered during model construction.
   The Abstract was quoting the falsification pass's yield and calling it the total.

The number is now printed as both, defined in place, and `passCSplit()` in
`tools/manuscript-numbers.mjs` recomputes the split so it cannot silently drift again.

**Every correction made, with the recomputed value:**

| § | was | now | why |
|---|---|---|---|
| Abstract | "adversarial falsification (21 grounded contradiction edges)" | 41 grounded, of which 21 from Pass C | see above |
| Abstract | "a challenger matches it on evidence-efficiency (0.122 vs 0.130 net/edge)" | anchor 0.130 leads its arm; best main challenger **0.025**; best in study is a blind model at **0.184** | 0.122 was an interim figure from commit `d66c87d`; current `runs/scores.json` + `runs/budget-scores.json` give indirect-pathway **−0.116** |
| Abstract | "Predictions made ≥7, adjudicated 1 (negative)" | 51 numbered predictions, 46 stated falsifiers, 1 adjudicated, **0 PREDICTED-epistemic edges** | counted from `runs/PREDICTIONS.md` and all three model dirs |
| Abstract | (none) | provenance note: "Counts regenerated 2026-09-21 by `tools/manuscript-numbers.mjs`" | required by T2.2 |
| §3 | blind nets 0.79 / 2.705 / −0.275 given as fact | kept, **labelled a run-1 snapshot**, with current values −1.61 / −1.195 / −2.075 and the current blind best (gaba-restraint 2.025) | T6 found `blind/runs/scores.json` stale |
| §3 | "blind best 0.27/edge vs anchor 0.196/edge" | labelled run-1; current 0.184 vs 0.130 given | anchor 6.07 predates its own Pass C |
| §3.1 | "noradrenergic occurs 26 times (18 in one model)" | **28 (20 in one model)** | `node tools/tripwire.mjs`, re-run 2026-09-21 |
| §4 | "Seven models, 63 edges, 62 machine-grounded" | "**109 edges** (68 supports, 41 contradictions) citing **63 distinct evidence identifiers**, 62 machine-resolved" | the old sentence counted identifiers and called them edges; the §4 table's own rows already summed to 109 |
| §4 | "the blind arm's best model passed G2+G3 with the highest per-edge efficiency in the entire study (0.27/edge)" | sensorimotor-gate passes G2+G3; **gaba-restraint holds the best per-edge efficiency at 0.184**; 0.27 labelled run-1 | post-run-3 scores |
| §4 | "No model passes all five gates" | "No **main-arm** model passes all five; one blind model does" | `runs/gates-report.json` + `blind/runs/gates-report.json`; §4.1 already said so, §4 contradicted it |
| §4.1 | (none) | note that `runs/budget-scores.json` / `BUDGET-COMPARISON.md` are the frozen run-2 record and its `net_raw` column is superseded | see T6 |
| §5 | "The blind arm's best model (2.705 net, 0.27/edge)" | both figures kept and labelled run-1, with −1.195 / −0.085 current | post-run-3 scores |
| §8 | "21 grounded contradiction edges ... the anchor's three" | 41 total / 21 Pass-C; "the anchor **six** in total, three of them from Pass C" | the anchor carries 6 contradiction edges; the three named are its Pass-C ones |
| §9 | "predictions made ≥ 7, adjudicated = 1" | exact counts **plus** a new paragraph stating that 0 predictions are encoded as PREDICTED edges and no machine-readable adjudication field exists | `manuscript-numbers.mjs`; this is a real weakness in the project's self-described strongest feature and is now stated, not smoothed |
| header | "Sections marked `[TBD — Phase N]` are filled only after..." | replaced; dated 2026-09-21; adds a "How to read the numbers" paragraph | no `[TBD]` sections remain |

**Acceptance check.** `grep -c "TBD" docs/MANUSCRIPT.md` → **0**.

**Numbers deliberately left as-is** (verified current, no change needed): 7 main models;
3 analogue candidates; 5 discriminating experiments; net 4.145 / support 9.17 / contradict
5.025; 71/71 FOUND, 0 AUTHORED; 60 pre-2011 contradiction edges added in run 3 (sum of
`adds` in `runs/run3-passc-summary.json` = 60); guard ratios 1.16×/1.17×; N_S = 5, N_C = 2;
net_EN 1.85, rank 1 of 25; single-N rank 4; 14 of 25 survivors (main 4, blind 10);
net_budgeted −0.625 at rank 17 of 25; k = 0/18; 27 post-2011 items withheld (sum of
`withheld` = 27); 18 blind models, 15 pruned duplicates.

## T3 — Third leak channel disclosure — **DONE**

| step | status | evidence | commit |
|---|---|---|---|
| T3 §3 channel (c) + `runs/RUN-3-REPORT.md` dated addendum | DONE | see below | (this commit) |

Nothing under `blind/` was edited. Both disclosures live in the main arm.

**The channel.** `blind/runs/RUN3-PASS/brief-*.json`, field `constraints.vocabulary`,
**18 of 18** briefs (verified by script), emitted by `tools/run3-make-briefs.mjs` l.29 from a
constant named `TRIPWIRE_NOTE`, reaching the blind arm in commit `70e2a65`
(`git log -1 --date=iso` → 2026-08-30 00:32:34 +0000). Text: "Do not use these words in claim
text: shell, core, core/shell, accumbens, nucleus accumbens, ventral striatum, **Loonen,
Stahl**. …"

**It also reversed an explicit standing instruction**, which the handoff did not mention and
which makes the omission worse: `docs/RUN-2-PROMPT.md` ll.130–135 reads "MEASURE, DO NOT
CENSOR … **DO NOT add these to a banned-word list and DO NOT instruct blind agents to avoid
them** … forbidding the vocabulary would destroy the experiment to protect a tidy number."
`tools/tripwire.mjs`'s own header repeats the rule. Run 3 did it and did not report it.

**Measurements (re-run 2026-09-21).**

| probe | result |
|---|---|
| briefs carrying the ban | 18 / 18 |
| banned terms across the 18 `return-*.json` agent outputs | Loonen **0**, Stahl **0**, shell **0**, core **0**, core/shell **0**, ventral striatum **0**, norepinephrine **0**; accumbens **4** (2 models), noradrenaline **4** (2 models) |
| `node tools/tripwire.mjs` over the 18 post-pass models | `{"shell":0,"core/shell":0,"core":7,"accumbens":6,"nucleus accumbens":4,"ventral striatum":2,"noradrenergic":28,"norepinephrine":0,"noradrenaline":0,"Loonen":0,"Stahl":0}` |

So no run-3 blind output names Loonen or Stahl or uses the core/shell vocabulary — but
compliance with the ban was **imperfect** (two models' returns use "accumbens", two use
"noradrenaline"), which is itself evidence that the briefs constrained without controlling.

**Scope of contamination — the analysis that matters, and it cuts both ways.**
The **k = 0/18 finding is NOT contaminated by this channel**: it is a property of the 18
blind *models*, generated in runs 1–2, before these briefs existed and under a prompt that
forbade a ban list. What **is** contaminated is any tripwire count taken over the
*post-run-3* model files, since the 60 new edges were authored under the ban; the clean
measurement is the pre-pass run-2 tripwire, which also read zero.

**Pre-registered primary: not directly affected.** `net_EN` is computed from tier, epistemic,
relation and evidence id; a constraint on claim *wording* touches none of them. An indirect
effect (the ban steering which evidence a red-teamer searched for) cannot be bounded to zero
from the artifacts, but its plausible direction runs *against* the run's own headline: the
pass adds contradictions, contradictions lower the attacked model's score, so suppressed
attacks would leave blind models scoring higher and the anchor's rank-1 margin smaller.
Outcome (a) is not flattered by this channel. Stated in both places, in those terms.

**Not closed.** The clean remedy is to re-run the pass with the ban removed and compare.
That requires generating new blind content, which this session may not do. Maintainer decision;
carried to the recommendations.

## T4 — Reader-facing Discussion — **DONE**

| step | status | evidence | commit |
|---|---|---|---|
| T4 `## 10. Discussion` before References, nothing renumbered | DONE | see below | (this commit) |

Content check against the handoff's spec, element by element: what the synthesis claims and on
what edges (109 main-arm edges, 68S/41C, 63 identifiers, 62 verified + 1 UNGROUNDED book +
1 prose-only resolved — all from `manuscript-numbers.mjs` output of 2026-09-21); rule-
conditionality as the finding (4.145 #1 / −0.625 #17 / 1.85 #1, single-N 4th at −0.55, both
published, Fig. 1); what the blind arm shows and does not (0/18; three disclosed leak
channels a/b/c); limitations in the handoff's order (recall-generated candidate pool; 63+79
records; verification = existence + title; "Nobody has read them", quoting docs/EPISTEMICS.md
§9's standard); what would falsify the leading models (§7 E1–E5 + the persistence battery,
6 models per `runs/RUN-3-REPORT.md` §8); what the paper is not (not treatment guidance;
`AGENTS.md`'s suicidality sentence quoted verbatim). No new scientific claims: every number
and assertion traces to an artifact this repository already carried before this commit; no
score written by hand anywhere. The inherited inconsistency (header promised §10 before it
existed) is hereby made true.

## T5 — Figures — **DONE**

| step | status | evidence | commit |
|---|---|---|---|
| T5 `tools/figures.mjs` + ≥2 SVGs + manuscript references/captions | DONE | see below | (this commit) |

- `tools/figures.mjs`: zero dependencies (fs/path only); reads `runs/budget-scores.json` and
  `runs/metrics-scores.json` verbatim (no score recomputed); writes
  `docs/figures/fig1-rule-conditional-rank.svg` and
  `docs/figures/fig2-evidence-budget-contradictions.svg`. Run output:
  `fig1-rule-conditional-rank.svg: 25 models plotted (anchor #17 -> #1)`;
  `fig2-evidence-budget-contradictions.svg: 25 models, max count 26`.
- Monochrome-safe: black/white/gray only, arms distinguished by marker shape (Fig 1) and
  solid-vs-gray bars (Fig 2); a first draft used an SVG hatch pattern that rendered as solid
  black in one rasterizer, so the contradicts bars use flat gray instead.
- Visual QA: both SVGs rasterized with the repo's documented exception tool (PyMuPDF) and
  inspected; one label collision and one legend overlap found and fixed before committing;
  XML validity checked with the .NET XML loader. One data-accessor bug found and fixed during
  QA: guard means/ratios live under `guard` in `metrics-scores.json`, not at top level.
- Both figures are referenced from §10 with captions stating the data file and the
  generation date (2026-09-21, local — the tool stamps the local date so caption and file
  agree; the UTC instant is in the SVG comment).

## T6 — Full tool chain green — **DONE**

Run before T2 on purpose: the manuscript's numbers have to be synced to *current* artifacts,
and several derived artifacts turned out to be stale.

| tool | command | result |
|---|---|---|
| curate | `node tools/curate.mjs` | `CURATE OK: 24 manifest entries, 24 files present, 4 blind entries.` exit 0 |
| ground | `node tools/ground.mjs` | `GROUND[main]: {"resolved":62,"not_found":0,"title_mismatch":0,"format_only":0,"errors":0}` exit 0 — **0 failed** |
| gates (main) | `node tools/gates.mjs` | `GATES[main]: all 7 model(s) compliant.` exit 0 |
| gates (blind) | `node tools/gates.mjs --blind` | `GATES[blind]: all 18 model(s) compliant.` exit 0 |
| score-all (main) | `node tools/score-all.mjs` | exit 0; `runs/scores.json` **bit-identical to HEAD except `generated`** (verified by JSON compare with `generated` deleted) |
| score-all (blind) | `node tools/score-all.mjs --blind` | exit 0; **scores changed — see below** |
| score-all (run-3 primary) | `node tools/score-all.mjs --metrics` | exit 0; `runs/metrics-scores.json` **identical to HEAD except `generated`**; guard passes |
| report | `node tools/report.mjs` | exit 0; writes `runs/REPORT.md` (previously untracked — the tool had never been run-and-committed) |
| tripwire | `node tools/tripwire.mjs` | exit 0; see T3 |
| compare-blind | `node tools/compare-blind.mjs` | **failed, then fixed — see below**; now `freeze verified: 18 file(s) unchanged` |
| gate-matrix | `node tools/gate-matrix.mjs` | exit 0, timestamp-only diff |
| render-models-table | `node tools/render-models-table.mjs` | exit 0, timestamp-only diff |

**Deliberately NOT run: `--budget` / `--cross`.** `node tools/score-all.mjs --cross` (and
`--budget --cross`) overwrite `runs/budget-scores.json` and `runs/BUDGET-COMPARISON.md`.
Those are the **published run-2 record**, and `score-all.mjs --metrics` reads
`runs/budget-scores.json` *read-only at run time* to attribute run-2 → run-3 rank changes
(`rank_run2`, `dr_en_vs_run2` in `runs/metrics-scores.json`). Regenerating them now, under
post-run-3 blind models, would silently replace run-2's published numbers with a
run-3-era recomputation and break that attribution. `--metrics` returns before the budget
write (`tools/score-all.mjs` l.455–464), so it is safe and was run. Recorded as a judgement
call under COMMON_RULES item 9 (less rewriting).

**Main-arm scores unchanged.** My T1 edits touched only `journal` and `note` metadata, never
`tier`, `epistemic`, `relation` or `evidence_id`, so no score could move — and none did:
`runs/scores.json` is byte-identical to `HEAD` once `generated` is removed, and
`runs/METRICS-COMPARISON.md` has **no** content diff at all. Anchor stays at net 4.145,
support 9.17, contradict 5.025.

**Blind-arm raw scores were stale and are now correct (a legitimate tool change).**
`blind/runs/scores.json` carried `generated: 2026-08-29T23:31:44` — the run-2 state, 10 edges
per model — while `blind/models/` has held run-3's 60 extra grounded contradiction edges since
commit `208c545`. Nobody re-ran raw blind scoring after run 3. Re-running it (a deterministic
tool inside `blind/`, which AGENTS.md §"Blind discipline" and the handoff both permit; no
blind content was authored or edited) drops every blind model's raw net, e.g.:

| blind model | net before | net after | edges before/after |
|---|---|---|---|
| gaba-restraint-of-movement-programs | 3.075 | **2.025** | 10 / 11 |
| lesion-analog-mesocortical-denervation | 3.085 | **0.385** | 10 / 14 |
| sensorimotor-striatal-gate-instability | 2.705 | **−1.195** | 10 / 14 |
| dopaminergic-compartment-state-inversion | 0.79 | **−1.61** | 10 / 13 |
| mesocortical-dopamine-urge-disinhibition | −0.275 | **−2.075** | 10 / 13 |

All 18 fell; none rose. The new values reproduce `runs/metrics-scores.json`'s `net_raw`
column **exactly**, which is independent corroboration: two separately-written artifacts now
agree. `blind_violations` remains **0** (blind cleanliness intact). This matters for the
manuscript because §3, §4 and §5 quote 2.705 and 0.79 as current facts — see T2.
`blind/runs/BLIND-COMPARISON.md` was stale for the same reason (it listed "10 edges" for all
18 models) and is now current.

**Freeze-integrity failure found and fixed (tooling, not content).**
`node tools/compare-blind.mjs` failed: `HASH MISMATCH: autoreceptor-turnover-mismatch.json`.
A read-only enumeration of all 18 (script in the scratchpad; hashes recomputed, nothing
written) showed **0/18 match and 18/18 mismatch** — while `git status --short blind/models/`
is empty, i.e. git considers every file unchanged. Diagnosis, confirmed by recomputation:
all 18 match their recorded hashes **after normalizing CRLF to LF** (`matches as-is: 0 |
match after LF-normalization: 18 | match after CRLF-normalization: 0`). This repository is
checked out with `core.autocrlf=true` (`git config core.autocrlf` → `true`), so a checkout
rewrites LF to CRLF, and `freeze.mjs`/`compare-blind.mjs` hashed **raw bytes**. The blind
arm's content is intact; the integrity check was not portable.

Fix (both in main-arm `tools/`, no recorded hash altered, `tools/freeze.mjs` **not** run):
normalize CRLF→LF before hashing in `tools/freeze.mjs` and `tools/compare-blind.mjs`, so every
hash already in `blind/runs/FREEZE.json` keeps verifying on any platform; and make
`compare-blind.mjs` report *every* mismatch before exiting instead of dying on the first one
(exiting on the first hid whether one file had drifted or all of them had — the whole
diagnosis). After the fix: `freeze verified: 18 file(s) unchanged since freeze at
2026-08-30T01:05:38.264Z`, i.e. §3.1's "18/18 MATCH" claim is verifiable again on this
machine. It was **not** verifiable at the start of this work package.

## T7 — Front-door truthfulness — **DONE**

| step | status | evidence | commit |
|---|---|---|---|
| T7 README.md + AGENTS.md status lines, dated | DONE | see below | (this commit) |

- `README.md` gains a `## Status (dated 2026-09-21)` block: runs 1–3 complete with pointer to
  `runs/RUN-3-REPORT.md`; deliverable state (no placeholders, generated references, §10,
  `tools/manuscript-numbers.mjs`, figures); **PDF freshness stated truthfully** (regenerated
  2026-09-21 via the documented `tools/print_report.py`, regenerate after any edit); blind-arm
  honesty pointer (three leak channels); work-log pointer.
- `AGENTS.md` gains the same dated status paragraph under "What this project is" (runs
  complete, freeze verifiable via `node tools/compare-blind.mjs`, paper state, PDF state, the
  third leak channel, work-log pointer). The standing rule sections of AGENTS.md are untouched.
- The manuscript header now also states the PDF's provenance and the regeneration obligation.

**PDF regeneration (T6 clause).** The repo documents a generator that runs on this machine:
`tools/print_report.py` (PyMuPDF; verified importable under `py` 3.13, v1.28.0). It was run
after all manuscript edits: `py tools/print_report.py docs/MANUSCRIPT.md docs/MANUSCRIPT.pdf`
→ `RENDERED ... (86880 chars)`; result 30 pages, 1,195,263 bytes; content spot-checked by
text extraction (title page, Abstract, "10. Discussion", generated reference list, both Fig.
captions all present). Noted limitation, pre-existing: `print_report.py` does not interpret
inline markdown emphasis, so `**bold**` markers appear literally in the PDF — same behavior
as the committed 2026-09-15 PDF; not introduced by this pass. The PDF does not render the SVG
images (the renderer has no image support); the captions carry the figures' content in print.

---

## Acceptance checks (handoff list, re-run 2026-09-21 by the second seat)

1. **`grep -c "TBD" docs/MANUSCRIPT.md` → 0.** Verified by `[regex]::Matches(text, "TBD")`
   count = 0 (the status header's `[TBD — Phase N]` explanation sentence was removed by T2;
   no new TBD introduced by T4/T5/T7).
2. **`node tools/manuscript-numbers.mjs` matches every number in the Abstract.** Run 2026-09-21
   ~23:20 local; reconciliation line by line (see the T2 section's table plus the second-seat
   adoption entry): 41 grounded / 21 Pass-C / 20 other; 0.130 vs 0.025 (best main challenger)
   vs 0.184 (study best, gaba-restraint); #17 of 25 at −0.625; 60 pass-C edges; guard
   1.16×/1.17×; N_S=5/N_C=2; net_EN 1.85 rank 1/25; single-N rank 4 (−0.55); 14/25 survivors;
   51 predictions / 46 falsifiers / 1 adjudicated (prose) / 0 PREDICTED edges; 7 main models,
   3 analogue candidates, 5 experiments; index 63+79 records. **No diff found** between tool
   output and the Abstract's claims. The tool was re-run again after T4/T5/T7 edits with the
   same numeric output (its inputs — models, evidence indices, score artifacts — are not
   touched by those tasks).
3. **Tool chain green** — verified at `36ab8a2` (ledger §T6: curate OK 24/24, ground 0 failed,
   gates 7/7 main and 18/18 blind, score-all main identical except `generated`, metrics
   identical, tripwire clean, compare-blind 18/18 after the portability fix, report written)
   and independently re-verified here: freeze integrity 18/18 LF-normalized sha256 match
   (read-only node script, no writes); main scores unchanged (verbatim in manuscript-numbers
   output). Post-`36ab8a2` edits (manuscript text, figures, README/AGENTS, this ledger) are
   **not inputs to any chain tool**, so the chain's green state stands without a further
   churn-only re-run.
4. **`docs/figures` holds ≥2 SVGs and the manuscript references each:** 2 SVGs on disk
   (`fig1-rule-conditional-rank.svg`, `fig2-evidence-budget-contradictions.svg`); both
   referenced from §10 by image link and caption, each caption naming its data file and the
   generation date 2026-09-21.

---

## Second-seat adoption — 2026-09-21 ~23:20 local (GLM 5.3 Flash session)

The original seat (commit author `the maintainer <you@example.com>`, trailer `Claude Opus 5`) stopped
after `1d087e3` (last write 21:37:55 local, the ledger itself) and wrote nothing for 1 h 41 m
— the same context-death-at-clean-stopping-point pattern the orchestrator has seen elsewhere.
The orchestrator authorized this session (GLM 5.3 Flash) to take the package over,
conditional on quiescence, building on `1d087e3` and never discarding its work. At adoption:
`git status --porcelain` → empty; HEAD `1d087e3` (4 local commits, no push). Every claim of
the four commits I inherited was re-verified from disk with my own commands before I touched
anything:

| commit | claim re-verified | my command + result |
|---|---|---|
| quiescence | no concurrent writer | newest non-.git mtime = `runs/IMPROVEMENT-2026-09-21.md` 01:37:55Z; now 03:19Z |
| `7804736` (T1) | PMID:1979500 added via tool; REFERENCES regenerated; journals fixed | JSON read of `evidence/index.json` (`status resolved`, Sachdev & Chee, *Biological psychiatry* 1990 Nov 1, claimed_by `docs/MANUSCRIPT.md#7-E2`); `docs/REFERENCES.md` headings read 63 main + 79 blind; the four corrected `journal` fields present in `models/*.json` |
| `9f13fce` (T2) | Abstract matches recomputed counts | ran `node tools/manuscript-numbers.mjs` and reconciled every Abstract number line by line: 41 grounded / 21 Pass-C / 20 other; 0.130 vs 0.025 (main) vs 0.184 (gaba-restraint, study best); #17 of 25 at −0.625; 60 pass-C edges; guard 1.16×/1.17×; N_S=5/N_C=2; net_EN 1.85 rank 1/25; single-N rank 4; 14/25 survivors; 51 predictions / 46 falsifiers / 1 adjudicated (prose) / 0 PREDICTED edges; 5 experiments; 63+79 index records. **All match.** `TBD` count 0 (regex over the file) |
| `1d087e3` (T3) | channel-(c) disclosure complete | manuscript §3 (ll.257–300) carries path, field, brief date, the ban-list-inference explanation, the RUN-2-PROMPT reversal, the return/tripwire measurements, the k=0/18 scope statement and the primary-metric assessment; `runs/RUN-3-REPORT.md` dated addendum carries the same; `git diff 7804736..1d087e3 -- blind/` shows only deterministic-tool-regenerated artifacts (symmetric 255/255 churn), no authored content |
| `36ab8a2` (T6) | chain green; blind raw scores legitimately refreshed; freeze portable | `runs/scores.json` values verbatim in `manuscript-numbers.mjs` output (anchor 4.145/9.17/5.025 unchanged); refreshed `blind/runs/scores.json` agrees with `runs/metrics-scores.json` `net_raw` (gaba 2.025, lesion-analog 0.385, sensorimotor −1.195); freeze integrity independently re-verified **read-only**: 18/18 LF-normalized sha256 match against `blind/runs/FREEZE.json` (node scratch one-liner outside the repo; `freeze.mjs` not run; frozen_at still 2026-08-30T01:05:38Z) |

**One inconsistency found and fixed by doing the work:** the manuscript header (ll.10–12)
already described §10 as "a reader-facing discussion added 2026-09-21" while T4 was NOT
STARTED — the original seat wrote the header ahead of the work, which COMMON_RULES #7 does
not allow to stand. This seat completes T4 immediately, making the sentence true before the
next commit lands.

**Trailer note (deliberate deviation, recorded):** commits by this seat end with
`Co-Authored-By: GLM 5.3 Flash <noreply@z.ai>`, not COMMON_RULES #3's `Claude Opus 5` line —
this seat is GLM 5.3 Flash, and signing as any other model would violate COMMON_RULES #7.
The original seat's commits correctly carry the COMMON_RULES line for that agent.

---

## Findings log (append-only)

- 2026-09-21: `evidence/index.json` holds 62 records, all `status: verified`
  (`node -e` over the file). `blind/evidence/index.json` holds 79 (75 verified,
  4 format_only).
- 2026-09-21: prose identifiers in `docs/MANUSCRIPT.md` are exactly four PMIDs
  (`grep -on "PMID[: ]*[0-9]\+"` → l.462 9517914, l.475 1979500, l.488 23728612,
  l.628 2567492) and **zero** DOIs (`grep -on "10\.[0-9]\{4,\}/..."` → no match).
  Of those four only PMID:1979500 is absent from `evidence/index.json`.
- 2026-09-21: PMID 1979500 resolves via the repo's own resolver
  (`node tools/ground.mjs --pmid 1979500`) → Sachdev P, Chee KY,
  "Pharmacological characterization of tardive akathisia.", *Biological psychiatry*,
  1990 Nov 1. The prose attribution at MANUSCRIPT l.475 is correct.
- 2026-09-21: the Poyurovsky inconsistency is in
  `models/serotonergic-5ht2a-overdrive.json`, not the manuscript. Two edges carry
  hand-entered `journal` fields contradicting the machine-resolved record:
  mirtazapine edge (PMID:16497273) says "International Clinical Psychopharmacology",
  PubMed says *Biological psychiatry* (2006 Jun 1); mianserin edge (PMID:10448449)
  says "Journal of Clinical Psychopharmacology", PubMed says *The British journal of
  psychiatry* (1999 Mar). The mirtazapine PMID is **16497273** (10448449 is the 1999
  mianserin trial, as the handoff states).
