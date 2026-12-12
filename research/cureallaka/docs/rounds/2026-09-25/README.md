# Akathisia program — handoffs of 2026-09-25 (round 3, re-issue r3b): review + dispatch index

Seven self-contained briefs for **GLM 5.3 Flash** agents, one per program folder,
written by the 2026-09-25 orchestration pass (Claude Opus 5.5) after reading all seven wings and
re-checking every fact against disk. Each brief carries the same COMMON RULES v3.1 (§2), program
context (§3) and shared schemas (Appendix A); then its wing's verified facts, tasks with
acceptance commands, out-of-scope list, maintainer decisions and an append-only LOG.

**Nothing in the repositories was changed** except one untracked handoff file added to each
(paths in §3). To undo this pass: delete those seven files and this folder. Frozen "as issued"
copies are in `issued\` here.

**r3b (re-issued 2026-09-25 late, corrected 2026-09-26).** The first dispatch (r3a) stalled.
Nothing in any repository changed: no file, tracked or ignored, was written after dispatch, so
nothing needed restoring. The cause was DSH's setup: reasoning effort `high`, with the model's
thinking counted against each reply's output-token limit. Every agent ran out of tokens
mid-thought, and every "continue" did it again. The briefs made it worse. Before its first write,
r3a asked each agent to read the whole brief (807–1,421 lines), then 5–15 repository files, then
re-check 7–25 facts, all in one long think.

r3b keeps every task and changes the working method:
- a reading map with exact line numbers, so an agent reads about 270–300 lines up front;
- the brief committed as the first action;
- one LOG line after every step;
- a stall protocol: a relaunched session retries a stuck step once, then skips it.

§4 step 1 fixes the DSH settings. `status.py` shows which agents are alive (§5a).

## 1. The review, in one page

**What is strong — keep it.** The epistemic engineering is real and enforced: two-axis tiers,
the weakest-link rule, Gate 0 and the privacy gate in CI, deterministic scoring (no agent scores
its own work), pre-registration before results, quote-verified falsification, negative results
kept (Gates 2/3 failing, the within-user machinery's 30/35 INSUFFICIENT), front doors generated
rather than typed. The 2026-09-23 round delivered what it promised (Observatory built, aka folded
and frozen, direction-aware scorer, Pass C on 50 records, conflict tests, predictions as data).

**What holds it back — the three findings this round is built on.**

1. **Architecture: seven repositories, no interfaces.** Cross-wing numbers are typed by hand —
   the WP-1 fingerprint (akafp, created the day after the "stop splitting" recommendation) rests
   on eight four-class rows and seventeen user counts copied from a review brief into source code;
   scripts carry absolute paths into sibling repos; three tier vocabularies don't translate; there
   is no machine-readable map of who owns what. And the "one substrate", cureallaka's `graph/`,
   holds 70 edges while the program's grounded outputs sit elsewhere: 24 quote-verified
   refutations (akapath), a ChEMBL binding join for the corpus's own drugs (akafp), seven
   literature-grounded competing hypotheses and five registered experiments (akasynth).
2. **Design: the machinery is aimed at the wrong population.** Its calibration (Gates 2/3) is
   acute, on-drug doctrine. the program's priority is akathisia that **persists after the drug is
   stopped**. By the extraction's own course-after-stopping anchor that population is **689 named
   users (persisted > 6 months) to 1,522 (persisting or ongoing)** — not the 57-user WITHDRAWAL
   label or 186-user PERSISTENT_PATTERN the classifier reports — with a natural comparison group
   of ~430 whose akathisia resolved after stopping. That contrast has never been computed.
   (Measured 2026-09-25 by the orchestrator, counts only, through the sanctioned text-free reader;
   hypothesis-lane.) The same probe reproduced the hand-typed C5 user counts exactly.
3. **Progress: the program generates far faster than anything tests.** 5,476 testable
   predictions (akapath), 697 source-stated falsification tests (akagen; 326 corpus-answerable),
   51 predictions + 12 conflicts (akasynth) — in five formats, with **no evaluator**: the loop the
   Lab design calls "the only mechanism by which this system can ever be shown to work" (PREDICTED
   claims scored hit or miss against the corpus) does not exist. Falsification covers 50 of 1,225
   pathway records, chosen by model-belief rank; 48 of the 218 records that rate the persistent
   phenotypes highly. 6,124 biomarker mentions were never read by any tool. The verifiers the
   program built — FAERS arithmetic, ChEMBL checks — sit idle. KarXT-style repurposing (the
   maintainer's stated goal) has never been attempted mechanically.

Plus one operational risk that outranks all of it: **135 unpushed commits across four repos and
three repos with no remote at all, on a disk that filled up mid-run on 2026-09-24.**

## 2. What this round changes

**Architecture — four interfaces, three rules** (Appendix A of every brief): `PROGRAM.json`
(machine-readable program map, checked by code); `EXPORT.json` in every wing (the only surface
others may import, sha256-pinned); `corpus-query/v1` → `corpus-result/v1` (a counts-only
**oracle**: any wing asks, only cureallaka's code reads the corpus); `prediction/v1` (one registry
format). Only cureallaka writes the graph (via deterministic importers under Gate 0); only
cureallaka code reads profiles; every wing exports. akafp folds into cureallaka next round; aka
retires verifiably now.

**Design — aimed at persistence.** A pre-registered calibration gate for the persistent subgroup
(the discovery review's WP-5), then the persistence-versus-resolution contrast (abrupt vs tapered
stopping, causative class, sensitization symptoms, "windows and waves") and the first
intervention table for that population — all counts-only, hypothesis-lane, pre-registered, with
a completeness-sensitivity twin for every test.

**Progress — discovery-shaped deliverables.** Pass C on all 170 remaining persistent-priority
pathway records (+2 persistence-specific attack surfaces); a biomarker ledger with literature
co-mention counts; ~5,850 predictions registered in one format (326 of them as oracle queries);
a ChEMBL-grounded pharmacology layer in the graph; the program's first hypothesis nodes and
experiment-to-hypothesis links; a **KarXT-style repurposing ledger** (targets from the persistence
hypotheses → approved/clinical molecules acting in the proposed direction → CNS desirability →
peripheral-partner candidates → FAERS akathisia signal; nothing ranked); the α2δ-1 chemical series
rebuilt from ChEMBL's curation; VMAT2 and A2A trial archaeology; the synthesis's best experiment
(the post-withdrawal persistence battery) registered with its literature status; a $0
literature-based-discovery pass over a new persistence-oriented literature corpus.

**KPIs (baseline → target; re-measure with §6):**

| KPI | Baseline | Target |
|---|---|---|
| Graph edges / nodes (Gate 0, 0 errors) | 70 / 55 | ≥ 120 / ≥ 90 |
| Graph hypothesis / experiment nodes | 0 / 1 | ≥ 7 / ≥ 6 |
| ChEMBL-grounded BINDS edges | 0 | ≥ 25 |
| Pre-registered corpus queries evaluated by generated code | 0 | ≥ 20 (gate 11 + contrast 43 + smoke 2 + sample 12) |
| Persistent-priority pathway records falsified | 48 / 218 | 218 / 218 |
| Predictions in one registry format | 0 | ≥ 5,800 |
| Wing export manifests | 0 | 6 |
| Hand-typed corpus numbers left unreconciled | 8 rows + 17 counts | 0 |
| Grounded repurposing-ledger rows | 0 | ≥ 100 |
| Biomarker clusters with literature counts | 0 | ≥ 50 |

## 3. What to hand to which agent

| # | Folder (agent's working directory) | Brief (working copy — the agent appends here) | Core deliverable | Maintainer boxes (§1.4 of the brief) |
|---|---|---|---|---|
| 1 | `<work>\cureallaka` | `docs\HANDOFF-2026-09-25.md` | corpus oracle · C5 reconciliation · persistent-subgroup gate + persistence-vs-resolution contrast · PROGRAM.json + crosswalk · three graph importers · Observatory v0.2 | A1 ✓ (model-QA panel tooling, $0) · A2 ✓ but cap and models blank → $0 |
| 2 | `<work>\akapath` | `runs\HANDOFF-2026-09-25.md` | Pass C on the 170 persistent-priority records · biomarker ledger · 5,476 predictions exported · one GLM panel seat (calibrated on 390, then the 838 band; nothing applied) | none |
| 3 | `<work>\akasynth` | `runs\HANDOFF-2026-09-25.md` | VMAT2 / A2A trial archaeology · persistence battery registered + literature status · predictions export · churn-free tools | A1 ✓ (dated manuscript note + PDF) |
| 4 | `<work>\akagen` | `runs\HANDOFF-2026-09-25.md` | 326 tests → registered oracle queries · kill conditions for 142 families · family specificity (persistent explananda) · oracle-result consumer | A1 ✗ (no OE asks) |
| 5 | `<work>\akagrid` | `runs\HANDOFF-2026-09-25.md` | persistence literature corpus · Swanson A–B–C discovery at $0 · GEO withdrawal-window search | A1 ✓ (Modal ≤ $0.50) |
| 6 | `<work>\aka` | `lab\HANDOFF-2026-09-25.md` | machine retirement check · single-file bundle · tombstone — about one hour, then stop | none |
| 7 | `<work>\akafp` | `HANDOFF-2026-09-25.md` | portability · **KarXT-style repurposing ledger** · FAERS arithmetic · α2δ-1 series (WP-2) · fold-in manifest | none |

## 4. Before you launch (10 minutes)


   New sessions pick both up. In a session that is already open, set the chip next to the model
   name to Low.
2. **Back up first** (strongly recommended; agents never push): push cureallaka (32 unpushed),
   aka (32), akapath (56), akasynth (15); create private remotes for akagen, akagrid, akafp and
   push. (`<archive>` also holds the copy you took just before r3a.)
3. **The boxes are already set from your ticks.** You ticked them in `issued\`, which agents
   never read, so r3a's agents would have seen them unticked. r3b carries the ticks into the
   working copies: cureallaka A1 ✓ A2 ✓, akasynth A1 ✓, akagrid A1 ✓, akagen A1 ✗.
   **cureallaka A2 still has a blank cap and no named models**, so its agent treats the cap as $0
   (build and dry-run only). To let it spend, write both into §1.4 of
   `cureallaka\docs\HANDOFF-2026-09-25.md` any time before its T12 starts: each box is read from
   disk when its task starts.
4. **Launch.** Concurrency was not the cause, so all seven can run at once. To watch fewer at a
   time, start them in this order: cureallaka, akapath, aka, akafp, akagen, akasynth, akagrid.
   No wing waits on another this round (all cross-wing reads are pinned to the pre-round shas).

## 5. Launch prompts (paste as is — the same prompt also resumes a wing)

Template: `<WING>`, `<FOLDER>` and `<BRIEF>` filled from §3.

```
You are the GLM 5.3 Flash agent for the <WING> wing of the akathisia research programme. Your working directory is <FOLDER>. Your brief is the file <BRIEF>. Do not read the whole brief: read its §0 (about the first 80 lines, which include a reading map with exact line ranges), then only what the map marks "now". Your first actions are T0 steps 1-3: read your contract file, commit the brief exactly as issued, write your first LOG line. After that, work one small step at a time: decide the next single action, do it, append one line to the brief's §10 LOG, move on. Every command and decision rule you need is in the brief, so look it up instead of reasoning it out; if you catch yourself re-deciding something, take the conservative option, log it, and make your next tool call. Do not ask questions. Never push, publish, or write outside the brief's §1.1 scope. If §10 already shows progress, you are resuming: follow COMMON RULES rule 18 first.
```

The seven filled prompts are in `PROMPTS.md` next to this file (one block per wing, ready to paste).

## 5a. Watching and relaunching

Run `py -B <work>\akathisia-handoffs-2026-09-25\status.py` (add `--watch 5` to
refresh every five minutes). Agents write a LOG line after every step, so the brief's modification
time is a heartbeat:

- **WORKING** or **BETWEEN TASKS**: fine.
- **STALLED?**: a task is in progress but nothing has been written for 30 minutes. Look at the
  session. If it shows "Output token limit reached", type `continue`. If it stops again at the
  same step, or is repeating itself, stop it and paste the same prompt into a new session. The new
  session retries the stuck step once, in smaller pieces, and marks it BLOCKED if it stalls again,
  so relaunching cannot loop forever.
- **IDLE**: the session ended between tasks. Relaunch with the same prompt.
- **FINISHED**: done. If you are running fewer than seven at once, start the next wing in the order above.

Shared resource: NCBI E-utilities (3 requests/s per IP; each brief caps its agent at 1 per 2.5 s). If
several LOGs show HTTP 429s, pause akapath (the heaviest).

## 6. After the agents finish — a 20-minute verification sweep

Recompute rather than trust. For each repo read the STATUS BOARD, then run:

| Repo | Commands | Expect |
|---|---|---|
| cureallaka | `py -B evaluation/gates/gate0_schema.py --graph graph` · `py -B pipeline/oracle/test_oracle.py` · `py -B pipeline/oracle/render.py` · `py -B pipeline/aggregate/post_withdrawal.py --check` · `py -B tools/program_check.py` · `py -B tools/check_no_user_hashes.py exports` · `git log --oneline df1fe12..HEAD` | 0 errors, ≥ 120 edges · OK · exit 0 · exit 0 · exit 0 · 0 found · every "pre-registration" commit before its results commit |
| akapath | `npm.cmd run doctor` · `node -e "const v=require('./runs/falsify-2026-09-25/verdicts.json');const c={};for(const i of v.items)c[i.verdict||i.status]=(c[i.verdict||i.status]||0)+1;console.log(c)"` · `node tools/biomarker-ledger.mjs --check` · `node tools/predictions-export.mjs --check` | green · 170 items · exit 0 · exit 0 |
| akasynth | `git diff --stat 22054be -- blind` · `node tools/preflight.mjs` · `node tools/archaeology-verify.mjs` | empty · 0 BLOCKING(fix) · OK |
| akagen | `node engine/tools/check-firewall.mjs` · `(Get-Content runs/PREDICTIONS-2026-09-25/predictions.jsonl).Count` · `(Get-Content engine/ledger/asks.jsonl).Count` | exit 0 · 326 · 310 (unless A1) |
| akagrid | sum `cost_actual_usd` over `runs/*/record.json` · the LBD memo's stop-the-line line · `py -B jobs/lbd_persistent/test_lbd.py` | ≤ $0.63 · stated · OK |
| aka | `node lab/retirement-check.mjs` · `git bundle verify .lab/aka-2026-09-25.bundle` | exit 0 · OK |
| akafp | `git diff --stat 7c9dfd6 -- predictions.md stats_counts.json` · `node repurposing/build_ledger.mjs --check` | empty · exit 0 |

## 7. Decisions only you can make (consolidated)

1. Push / create remotes (§4.1) — do this first.
2. cureallaka A2's cap and cross-family models, if you want the first panel batch to spend (§4.2).
3. The v0.7 timing-anchor unlock (adds the ordering field the within-user machinery lacks and
   timing strata for the persistence contrast; your own draft exists).
4. Ratify the tier crosswalk (cureallaka `docs/TIER-CROSSWALK.json`) as canonical.
5. Whether calibrated persistent-subgroup outputs may leave the internal lane (cohort level clears
   constraint 7's 500-user bar; per-intervention cells do not) and how GATES consequence #1 applies.
6. Run the second-family seat and third-family arbiter over akapath's 838-item band, then apply.
7. Publish Observatory v0.2; the four owner-only preprint items in akasynth.
8. Approve akafp's fold-in into cureallaka next round.
9. The one step no agent can take — the discovery review's first obstacle: an external confirming
   instrument (a dual-scale trial reanalysis, a collaborator cohort, or an imaging group for the
   persistence battery).

## 8. Left for the next round (each needs this round's output)

- cureallaka evaluates the queries other wings registered (akagen 326, akapath/akasynth
  corpus-answerable predictions) and compares its 12 double-coded tests with akagen's.
- cureallaka imports akapath's 2026-09-25 Pass C refutations, akasynth's persistence battery,
  akafp's ledger (fold-in), and validates every `EXPORT.json` with `program_check.py`.
- akagen's consumer applies the oracle's results; akagrid's LBD candidates go to akafp's ledger
  and akapath's generators under panel review.
