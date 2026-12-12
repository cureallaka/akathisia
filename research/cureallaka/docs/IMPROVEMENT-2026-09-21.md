# Improvement pass — 2026-09-21 (WP-1, cureallaka)

Status ledger for work package WP-1 of the 2026-09-21 coordinated improvement program,
prompted by the independent program review of the same date (`AKATHISIA_PROGRAM_REVIEW.md`,
outside this repo). Handoff: `AKATHISIA_IMPROVEMENT_2026-09-21/handoffs/WP-1-cureallaka.md`.

**Baseline at start:** branch `main`, HEAD `822a610`, tracked tree clean, five untracked
entries (`.claude/`, `personal-file.md`, `context/`, `hostprobe/`,
`swarm/`). Verified with `git status --porcelain` and `git rev-parse HEAD`.

Every number below was recomputed from disk by the command shown beside it. Where a step is
partial, skipped or blocked, it says so plainly. Nothing here describes planned work as done.

**Provenance of this ledger (recorded 2026-09-21).** Two agents were dispatched to WP-1 by
mistake and overlapped. The first wrote commits `95730f7`, `a1557b3`, `77a742b` (T0, T1, T2)
and the sections above `## T1 addendum`; it is co-authored `GLM 5.3 Flash`. The second (Claude
Opus 5) took over from `77a742b` and wrote everything from `## T1 addendum` onward. History was
not rewritten. The orchestrator's hand-over message stated the first agent had made only one
commit and that the `.gitignore` edits had been reverted; **both statements are contradicted by
disk** — `git log --oneline 822a610..HEAD` shows three commits and
`git diff 822a610 HEAD -- .gitignore` shows the four added rules still present. The second agent
re-verified the load-bearing T1/T2 claims rather than inheriting them; results in the addendum.
A third seat (GLM 5.3 Flash, executing) took over from `44a1a10` on the orchestrator's
authorization after the second went silent for 31+ minutes mid-T3 with uncommitted T3
artifacts on disk; it verified those artifacts from disk, committed them, and wrote the ledger
from `## T3` onward. History was not rewritten.

---

## Task status

| Task | Title | Status | Commit |
|---|---|---|---|
| T0 | Ledger created | DONE | 95730f7 |
| T1 | Track the Lab output and clean the tree | DONE | a1557b3 + T1-addendum below |
| T2 | Port the grounding resolver | DONE | 77a742b |
| T3 | Re-ground the swarm's GROUNDED edges | DONE | fa2b4d4 |
| T4 | Port schema v2 and the two gate fixes | DONE | b97e58c |
| T5 | Populate the graph from re-grounded edges | DONE | 8122ef2 |
| T6 | `DISCOVERY_LAB.md` "as built" | DONE | (this commit) |
| T7 | Stale documentation | DONE | (this commit) |
| T8 | Provider-governance reconciliation note | DONE | (this commit) |
| T9 | Adjudicate held-out predictions | DONE | (this commit) |
| T10 | Privacy residual: measure and document | DONE | (this commit) |
| T11 | Annotation scaffold | DONE | (this commit) |

---

## T1 — Track the Lab output and clean the tree

**Status: DONE.** Commit: (this commit — sha recorded in the task table above once created).

1. **Secrets scan — DONE, clean.** `Select-String` over all 2,484 swarm files for `sk-or-`,
   `OPENROUTER_API_KEY`, `Bearer `, `api_key`, `token`, `user_hash`, `data/raw`,
   `data/processed`: no live secret *values* (node regex sweep for `sk-or-v1-…`/`sk-…` 20+ chars,
   `Bearer <20+ char token>`, 32+ char hex across every file: 0 hits). `OPENROUTER_API_KEY`/
   `api_key` appear in 10 files as environment-variable references (`process.env.…`), not key
   material. `user_hash`, `data/raw`, `data/processed`: 0 files.
2. **Privacy gate — DONE, adjudicated.** Commands and results:
   - `py evaluation/gates/gate_privacy.py --target swarm` (with default `--corpus data/raw`,
     verbatim check included) — killed after ~40 min with zero output: the verbatim check is
     O(files × corpus texts) in pure Python and does not complete over 2,484 files on this
     machine. **Not a partial result; a time-boxed tooling substitution, documented here.**
   - `py evaluation/gates/gate_privacy.py --target swarm --corpus __corpus_skipped__` — official
     gate, full structural + pattern coverage, verbatim step skipped (2468 text files scanned,
     16 `.mjs`/`.ps1` files listed unreviewable because the gate's TEXT_SUFFIXES has no `.mjs`/
     `.ps1`; those 16 were covered by the secrets scan and the verbatim scan below instead).
     Result: **27 blocker(s), 0 warning(s)**, exit 1. Blocks by file:
     `AKATHISIA_MECHANISTIC_MODEL_COMPLETE.md` (fb_numeric_id ×3); `runs/C/dose-reduction-…`,
     `gonadal-steroid-…`, `mitochondrial-toxic-…`, `neurosteroid-tone-…`,
     `neurosteroidogenic-…`, `pdh-pdk-…` .json (fb_numeric_id and one phone_us, all inside
     `challenges[].evidence_id` / top-level `raw`); `runs/synthesis/synthesis.json`
     ("identity field present", key `result.clusters[].name` ×15).
   - **Adjudication (human review, digit-masked shape checks; no values or text printed into
     any tracked file):** every block is a false positive. (a) The three markdown hits are
     DOI suffixes of the form `10.<four digits>/S<16 digits>` (verified: each match is
     preceded by `/S` and begins `10`) — the gate's own README documents the DOI digit-run
     false-positive class; its lookbehind excludes `[\d./-]` but not a letter-prefixed DOI
     tail. (b) All C-file hits sit inside `DOI:`/bare-DOI literature citations held in
     `evidence_id` fields (e.g. masked shapes `DOI:##.####/NEJM###############`,
     `##.####/AAC.##.#.###-###.####`) and inside a top-level `raw` field that is a model
     response payload — checked: 0 scrape-schema identity keys (`author`/`name`/`profile`/
     `permalink`/`username`/`title`) quoted anywhere in those raw blobs. (c) The synthesis
     blocks are key-name collisions: the gate's IDENTITY_KEYS include `name`, and the 16
     non-empty `name` keys in `synthesis.json` are all `result.clusters[N].name` —
     mechanistic cluster titles (2–9 words each; 0 contain URLs, `@`, or 15–17-digit
     numbers; none is a person's name on inspection). **Decision:** no file is excluded; the
     whole swarm tree is tracked. Rationale: excluding the Lab's core deliverables over
     verified false positives would hide the very output this task exists to track; the
     true-positive blocking class the handoff calls out (verbatim-overlap hits) is empty.
     **Verbatim-overlap check (the blocking class): 0 files.** Equivalent fast implementation
     (node, same 12-word rule, same corpus loader semantics — sorted walk, 4,000-text cap,
     146,555 unique shingles; scans all files regardless of suffix): 0 of 2,484 files share
     any 12-word span with the corpus sample. Two honest limits recorded: the corpus sample
     covers the first 4,000 texts of 11,795 docs (gate's own design), and the node scanner's
     `\w` approximates Python's Unicode-aware `\w` with `[\p{L}\p{N}_]`. Scripts kept in
     quarantine scratch (`_quarantine-2026-09-21\cureallaka\_scratch\`), not committed.
3. **Scratch-script classification — DONE (left in place).** All nine scratch scripts
   (`_probe_*.mjs` ×6, `_inspect.mjs`, `_monitor_fullrun.ps1`, `_preflight_model_check.mjs`)
   are referenced by `swarm/RUN-REPORT-2026-09-18.md` lines 135–137 ("Diagnostic probes (kept
   for audit)"), so per the handoff they stay at `swarm/` top level.
   repo safety — same status as `junk/`), `/.claude/` (session launch config), `/swarm/.cache/`
   (resolver response cache, gitignored per COMMON_RULES #4), `/swarm/_scratch-ps/` (PowerShell
   scratch, never committed).
5. **Quarantine — DONE.** Moved with `Move-Item` (nothing deleted):
   `personal-file.md` and `hostprobe\` (99 files, counted after the move)
   → `<work>\_quarantine-2026-09-21\cureallaka\`. Manifest at
   `_quarantine-2026-09-21\MOVED-from-cureallaka.md`. Contents read beyond `ls`: never.
6. **Acceptance** — `git status --porcelain` after the swarm commit: only ignored paths may
   remain untracked (`.claude/`, `context/`, and pre-existing `junk/`, `private/`, `data/`,
   `literature/` rules). Note: `swarm/runs/monitor.log` stays untracked via the pre-existing
   repo-wide `*.log` ignore rule (runner console log — its own .gitignore comment states that
   policy); `swarm/RUN-REPORT-2026-09-18.md` references it, so its absence from git is
   recorded here.

---

## T2 — Port the grounding resolver (DISCOVERY_LAB.md §7 item 4)

**Status: DONE.** Commit: `77a742b`.

1. **Source and diff.** `git -C <work>\aka diff e3335ab 5e8afbe -- lab/resolve.mjs`
   → **empty** (both pinned versions byte-identical, 619 lines each — rechecked with
   `Compare-Object`: IDENTICAL). Ported from `5e8afbe` as the handoff's pinned sha.
2. **Ported file: `swarm/lib/resolve.mjs` (709 lines).** Port changes, all in the header
   comment and this ledger:
   - User-Agent personal email stripped; UA = `akathisia-research-program/0.1`, no address
     anywhere in the repo (verified: `Select-String` for the removed address over swarm/lib
     → 0 hits).
   - E-utilities URLs carry `tool=akathisia-research-program`; no email parameter anywhere.
   - Cache is repo-relative: `swarm/.cache/resolver/` (gitignored via the T1 `.gitignore`
     line `/swarm/.cache/`).
   - Throttling raised from the original's 350 ms (eutils) / 120 ms (others) to **1,100 ms on
     every host**: COMMON_RULES #4 allows 1 req/s/host shared with five sibling work
     packages on this IP; the original's rate would have exceeded the shared budget.
   - **openFDA section NOT ported** (faers_signal / faers_top_drugs / faersCount — the ROR +
     Woolf CI code): `api.fda.gov` is not on the program's allowed-host list. Deliberate
     omission, noted in the module header.
   - arXiv resolver kept (arxiv is in gate0's GROUNDING_KEYS and EPISTEMICS §2) but NOT
     exercised: export.arxiv.org is not named in COMMON_RULES #4's allowed-resolver list.
     Zero arXiv requests were made. Flagged as an owner-level reconciliation item.
3. **Publication-type step (T2.2).** Added to the same module: `classifyPubTypes` (MeSH
   PublicationTypeList → design_class, precedence table in `swarm/lib/README.md`; includes
   the handoff's explicit rule: title ending "A new hypothesis" + pubtype Review → REVIEW)
   and `designClassTierCap` (design_class → tier cap reusing docs/EPISTEMICS.md §1/§4 only —
   no new scale). esummary is the primary pubtype source; when it lacks pubtype, the module
   efetches the record XML and reads PublicationTypeList + MeSH descriptors (feeds the
   ANIMAL_OR_INVITRO branch). `swarm/lib/README.md` documents the full mapping table with
   rationale.
4. **`swarm/passes/ground.mjs` finding (T2.3).** Read in full: it accepts a `resolverCache`
   argument and **never uses it**; it performs **no identifier resolution of any kind** — not
   even string-shape checks. Verdicts (GROUNDED/UNGROUND/MISREPRESENTED, source_class,
   tier_ceiling) come entirely from an LLM call (`chat({ tier: "cheap" …})`). Per the
   handoff's fallback ("if it performs none, say so in the ledger and do not force a
   refactor"), **no refactor was made**: re-running Pass B requires an LLM API, which
   COMMON_RULES #4 forbids, so any refactor could not be tested here; T3's standalone
   deterministic re-ground tool is the load-bearing deliverable. Recorded as the
   review's "resolver the design says must not be skipped does not exist" finding, now
   fixed at the tool layer.
5. **Self-test (`swarm/lib/selftest-resolve.mjs`, 9 checks).**
   - Run 1 (fresh cache): `node swarm/lib/selftest-resolve.mjs` → **all 9 checks PASS**,
     4 network requests (esummary ×3 PMIDs, UniProt ×1), exit 0.
   - Run 2 (immediately after): **all 9 checks PASS, 0 network requests** (disk cache),
     exit 0. Cache after both runs: 4 files under `swarm/.cache/resolver/`.
   - Checks covered: PMID 11229973 exact title; fabricated well-formed 9-digit PMID
     (999999999) refused; 11229973 design_class REVIEW with tier_cap T3/SECONDARY_REVIEW;
     UniProt P28223 resolves as HTR2A; PMID 30292574 journal = "Addictive Behaviors"
     (the Pass B mislabel the review found).

---

## T1 addendum — the privacy gate's own defects (2026-09-21)

**Status: DONE.** Commit: `44a1a10`.

T1 as handed off said anything failing the privacy gate must be excluded with a `.gitignore`
line. The orchestrator retracted that instruction on 2026-09-21 after all 27 blockers over
`swarm/` were adjudicated as false positives. Exclusion is correct only for a genuine privacy
or secret failure, and none was found. The remaining problem was that the gate itself was
wrong in three ways, and `.github/workflows/gate0.yml` runs it over the whole tracked tree —
so tracking `swarm/` turned CI red. Fixed here rather than deferred.

**Re-verified independently before changing anything** (Claude Opus 5, from disk):

| Check | Command | Result |
|---|---|---|
| Blockers over `swarm/` | `python evaluation/gates/gate_privacy.py --target swarm` | 27 blockers, 0 warnings, 2,468 files scanned, 1m52s wall |
| Verbatim corpus overlap (the blocking class) | same run, `--corpus data/raw` default, 12-word rule | **0 files** — the official gate did complete on this run |
| Corpus markers | `grep -rIl 'user_hash\|data/raw\|data/processed' swarm/` | 0 files |
| Live secret values | `grep -rInoE '(sk-[A-Za-z0-9_-]{16,}\|AIza…\|ghp_…)' swarm/` | 0 (the 6 `sk-*` hits are the SK-channel slug `sk-calcium-activated-potassium-channel-potentiation`) |
| Blockers over the tracked tree, modelling CI | `git archive HEAD \| tar -x -C <tmp>` then the CI command | 30 blockers before the fixes, **0 after** |

**Defect 1 — `fb_numeric_id` fired on DOIs.** Its lookbehind `(?<![\d./-])` excluded a
preceding digit, dot, slash or dash but **not a preceding letter**, so letter-prefixed DOI
tails matched: `10.1017/S1092852912000107`, `10.1056/NEJM199801223380401`. The rule's own
comment claimed it kept DOI digit runs out, so this was a defect against stated intent, not a
design choice. Widened to `(?<![\w./-])`. A real profile id follows `=`, `:`, a quote or a
space, never a word character — the `publish_bad/page.html` fixture (`id=100012345678901`)
still fires, proved by the self-test.

**Defect 2 — `phone_us` fired on DOI page ranges.** `10.1128/AAC.46.3.716-723.2002` ends in a
run shaped exactly like a US number. Added a second lookbehind `(?<!\d\.)`, which excludes only
a *digit*-then-dot prefix; `Tel.555-010-0199` still fires, and the fixture `(555) 010-0199`
still fires.

**Defect 3 — the Lab's entire source was never scanned.** `TEXT_SUFFIXES` had no `.mjs`, so all
16 tracked `.mjs` files and the 1 `.ps1` (`git ls-files '*.mjs' | wc -l` → 16; `'*.ps1'` → 1)
were reported "unreviewable" and skipped. Added `.mjs`, `.cjs`, `.ps1`. **`.sh` deliberately
not added**: the only shell files here are the gates' own self-tests, which must quote fixture
identifiers verbatim to assert they get redacted — adding `.sh` made
`evaluation/gates/test_gate_privacy.sh` block on its own fixtures. Comment in the source says so.
With `.mjs` scanned for the first time: **0 blockers** across all 16 files.

**Fixtures (the repo's rule: a gate rule without a fixture is invisible to the self-test).**
- `fixtures/publish_good/literature_refs.md` — new. Pins the six real-world DOI shapes that
  must never block, including the two that broke. If either lookbehind is widened again this
  file blocks and the self-test's "a clean aggregate export should pass" arm fails.
- `fixtures/publish_bad/leak.mjs` — new. Fires `reddit_user_url` and `fb_story_or_post_url`,
  which fire in **no other** `publish_bad/` fixture, and both are now listed in
  `expected_privacy_bad.txt`. Drop `.mjs` from `TEXT_SUFFIXES` again and the self-test fails
  instead of going silently blind. Also closes a pre-existing gap: those two rules had no
  fixture at all.

**CI.** `.github/workflows/gate0.yml` gains one narrowly scoped, commented exclusion:
`--exclude swarm/runs/synthesis/synthesis.json`. **`IDENTITY_KEYS` was deliberately NOT
narrowed** — see OQ-1. One file, not the tree; every other swarm file stays under the gate.

**Verification after the change:**

```
bash evaluation/gates/test_gate_privacy.sh                    -> privacy gate self-test PASSED
bash evaluation/gates/test_gate0.sh                           -> gate0 self-test PASSED
python evaluation/gates/gate0_schema.py --graph graph         -> exit 0; 4 nodes, 2 edges,
                                                                 1 ungrounded, 0 errors, 1 warning
python evaluation/gates/gate_privacy.py --target <git-archive of HEAD> \
    --corpus data/raw --exclude evaluation/gates/fixtures \
    --exclude swarm/runs/synthesis/synthesis.json             -> exit 0; 2,604 files scanned,
                                                                 0 blockers, 2 warnings
```

The 2 warnings are pre-existing and non-blocking (`docs/HANDOFF_CALIBRATION_RUNNER.md`,
`pipeline/extract/select_calibration.py` — first-person narrative phrasing in prose written by
the project, not corpus text). CI does not pass `--strict`, so they do not fail the build.

---

## T3 — Re-ground the swarm's GROUNDED edges with publication-type checks

**Status: DONE.** Commit: `fa2b4d4`.

Tool: `swarm/tools/reground.mjs` (385 lines), authored by the second seat and left unrun at its
death (this ledger said NOT STARTED; no outputs existed on disk). The third seat read it in full,
verified it end-to-end (its imports match `swarm/lib/resolve.mjs`'s exports `resolveId` /
`networkRequestCount`; JSON output is append-only across runs; Pass B originals untouched), then
executed it. Every number below is recomputed from disk.

1. **Preparation (verified, not redone).** The tool reads pre-extracted akapath pathway records
   from `swarm/.cache/reground/pathways/<slug>.json` (gitignored; node child_process cannot
   capture piped output in this harness sandbox, so the records were extracted with `git show`
   under pwsh — the workaround the tool's header documents). Cache coverage check run by this
   seat: 50 records on disk vs the 50 slugs carrying ≥1 GROUNDED edge across `swarm/runs/B/`
   (Get-ChildItem walk + ConvertFrom-Json verdict filter) → **0 missing**. Record source:
   `git -C <work>\akapath show dab886b2:pathways/<slug>.json` (pinned sha,
   read-only sibling access, COMMON_RULES #1).
2. **Execution + idempotency.** `node swarm/tools/reground.mjs` run twice.
   `swarm/runs/reground-2026-09-21.json` holds both runs (append-only): run 1
   `2026-09-22T01:38:28.695Z` — **67 network requests**; run 2 `2026-09-22T01:38:35.537Z` —
   **0 network requests**, identical counts (idempotent; the second run costs zero because the
   resolver, abstract and pathway caches are disk-persistent under `swarm/.cache/`). Both runs:
   `files_walked=1223` (equals `Get-ChildItem swarm\runs\B -Filter *.json | Measure-Object` →
   1223), `grounded_edges_seen=57`. Verdict counts (identical in both runs): **CONFIRMED 15,
   TIER_MISMATCH 21, JOURNAL_MISMATCH 4, UNRESOLVED 7, CLAIM_NOT_IN_ABSTRACT 10**. Method note
   carried from the tool: the abstract check is lexical distinctive-token overlap (threshold
   0.30), not a semantic judgment; verdict precedence TIER_MISMATCH > JOURNAL_MISMATCH >
   CLAIM_NOT_IN_ABSTRACT > CONFIRMED. Full summary: `swarm/runs/REGROUND-2026-09-21.md`.
3. **Tier demotions.** All 21 TIER_MISMATCH edges carried a claimed tier ceiling stronger than
   the design-class cap of their resolved identifier: 10 capped by
   META_ANALYSIS_OR_SYSTEMATIC_REVIEW, 10 by REVIEW, 1 by CLINICAL_TRIAL_OTHER (full old→new
   table in the MD; e.g. `propranolol-dual-arm-attribution` e0 claimed T1 → T3 via
   pmid:38451521). These enter the graph in T5 **at their demoted tier**, per the handoff.
4. **The PMID 30292574 case** (the live grounding failure the 2026-09-21 review found):
   `abrupt-serotonergic-cessation-guard-rail` e0 → **JOURNAL_MISMATCH**; registry journal
   "Addictive behaviors" vs Pass B prose "Affect Disord"; claimed tier T3 (within cap). Caught
   deterministically by the new publication-type/journal step.
5. **Second real journal catch (verified from the resolver cache on disk):**
   `melatonin-mtnr1a-mtnr1b-agonism` e0 claims "Arch Gen Psychiatry" for pmid:40359364, whose
   cached esummary record reads "Melatonin for neuropathic pain: a double-blind,
   placebo-controlled, randomized, crossover trial", journal *Pain* — the Pass B prose is wrong
   about the source.
6. **Quality observations recorded for T5 (third seat).**
   (a) **Six GROUNDED edges claim no identifier at all** (neither prose nor pathway citations):
   `cross-taper-to-low-affinity-d2-agent` e2, `faah-inhibition-anandamide-elevation` e1,
   `hyperbolic-proportional-dose-tapering` e4, `pgc1a-mitochondrial-biogenesis` e1,
   `structured-aerobic-exercise` e2, `structured-aerobic-exercise` e14. A seventh
   (`sleep-deprivation-striatal-dopamine-threshold-lowering` e0) claims pmid:18716203, which did
   not resolve. Per constraint 11 the six are not groundable: **T5 refuses them** (entered /
   written / refused counts below will show it).
   (b) **Two of the four JOURNAL_MISMATCH rows are likely extractor false positives:**
   `microbial-gaba-central-tone` e0/e3 "prose names 'Bravo'" — Bravo is the first author of the
   PNAS paper, captured by the journal-claim heuristic, not a journal claim. The conservative
   direction holds (the whole JOURNAL_MISMATCH class is withheld from T5 this round, so nothing
   unsound enters the graph; these two edges are merely not promoted), but the heuristic
   over-captures. Flagged for the owner.
7. **Originals untouched.** `git status --porcelain` before this commit shows only the tool and
   the two output files as new — no Pass B file modified (constraint 6: derived corrections live
   beside the originals, dated).

---

## T4 — Port schema v2 and the two gate fixes (aka@5e8afbe)

**Status: DONE.** Commit: `b97e58c`.

1. **Source verification (no divergence to reconcile).** `git diff --no-index` between
   cureallaka's `evaluation/gates/gate0_schema.py` and aka's pre-v2 gate at `a220e78` →
   **byte-identical** (empty --stat, exit 0). The port is a clean v2 adoption: aka's v2 file
   (565 lines) copied into place, plus two deliberate local edits (provenance comment; the
   UniProt fix below). Fixtures `E-900007`–`E-900009` and `graph/_templates/edge.md` copied
   byte-exact from `5e8afbe` (via `git -C aka show`, cmd redirection for byte fidelity).
   aka's `lab/` harness NOT brought over (handoff).
2. **What v2 adds here.** `SCHEMA_VERSIONS = {1, 2}`; `POLARITIES` gains `SILENT`; grounding
   validation factored into shared `_check_grounding_list` (so `reasoning_grounding` is held
   to the same standard as `grounding`); the reasoning-step-is-a-link rule (**INFERRED with
   empty `reasoning_grounding` caps at T5**); `reasoning_step` may not be the literal string
   `"null"`; SILENT requires a resolvable grounding id + `scope_note` + `epistemic:
   OBSERVED`; a `derivation_path` may not reference a SILENT edge. v2 rules bind v1 edges
   too (they are corrections, not new freedoms).
3. **UniProt regex — fixed in this repo (both directions), because 5e8afbe still ships the
   bug.** The aka package's second-arm pass (`aka@8f0f42e lab/runs-evidence-2026-09-21.md`,
   its §(c4) table) proved the v1 pattern `^[A-NR-Z0-9][A-Z0-9]{5,9}$` is **too strict**
   (rejects every O/P/Q accession: P28223 5-HT2A, P14416 D2, P08908 5-HT1A, Q13639 5-HT4)
   **and too loose** (accepts malformed 6-char strings like `Z99999`), and that the bug
   survives the v2 migration. Replaced with the official anchored grammar
   `[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2}`. Recomputed
   check (py one-liner, 12 cases: the four O/P/Q accessions, A0A087X1C5 control, P0DTC2,
   O14763, Q9, Z99999, P2822, 123456, P2822333): **all 12 pass**.
4. **New fixtures (the repo's rule: a rule without a fixture is invisible to the self-test).**
   - `graph_bad/edges/E-900010.md` — grounds on `uniprot: Z99999`; the old pattern ACCEPTED
     it, the official grammar rejects it; expected_bad.txt gains the line `uniprot value
     'Z99999' is not a well-formed identifier` (pins the too-loose direction closing).
   - `graph_good/` — new good-graph fixture set (receptors/5ht2a.md, phenotypes/akathisia.md,
     edges/E-910001.md grounding `uniprot: P28223`, tier T4 = REGISTRY ceiling): the
     positive half of the fix. `test_gate0.sh` gained a third arm for it, per the handoff
     (there was no good-graph fixture set before — graph/ itself was the only clean vault).
5. **INFERRED-inherits-tier hole — verified closed by the ported rule.** The ported file
   errors on an INFERRED edge with empty `reasoning_grounding` unless tier is T5 ("INFERRED
   edge with no reasoning_grounding is capped at T5"), and fixture E-900009 (tier T3, no
   reasoning_grounding) provably fires it — confirmed by self-test arm 2's line check.
6. **Docs hunks applied by hand** (from `git -C aka diff a220e78 5e8afbe -- docs
   graph/README.md`): `docs/EPISTEMICS.md` §3 (the formula's `reasoning_link` term + the
   three explanation paragraphs); `docs/GRAPH_SCHEMA.md` §3 (example bumped to
   `schema_version: 2`, SILENT in the polarity comment, `reasoning_grounding` +
   `scope_note` fields) and the gate-rules list (five new bullets + the UniProt-fix
   bullet); both doc contexts matched aka's hunks exactly — no merge conflicts. Each
   touched file carries a dated note. `graph/README.md` gained the dated schema-status
   paragraph.
7. **Self-test — executed as a pwsh mirror, step-for-step** (Git Bash is broken on this
   machine — cygwin crashes; same substitution the aka package documented). `test_gate0.sh`
   itself is updated in place for CI (which runs it under bash on ubuntu); locally its
   three arms were re-implemented as pwsh equivalents with identical logic (temp files →
   captured output; per-line CRLF strip + comment/blank skip identical to the .sh):
   - arm 1 `gate0 --graph graph` → **exit 0** (4 nodes, 2 edges, 1 ungrounded, 0 errors,
     1 pre-existing warning);
   - arm 2 `gate0 --graph evaluation/gates/fixtures/graph_bad` → **nonzero exit**, and all
     **22** expected_bad.txt content lines fire (15 original + 6 v2 + 1 Z99999);
   - arm 3 `gate0 --graph evaluation/gates/fixtures/graph_good` → **exit 0** (2 nodes,
     1 edge, 0 errors, 0 warnings).
   All three: `gate0 self-test MIRROR PASSED, mirror exit 0` (recomputed 2026-09-21).

---

## T5 — Populate the graph from the re-grounded edges

**Status: DONE.** Commit: (this commit). Tool: `swarm/tools/populate-graph.mjs` — deterministic
renderer; the per-edge subject/endpoint/relation/model_system/scope decisions are a
hand-authored table inside it (made while reading all 36 Pass B claims), so a rerun reproduces
the same files byte-for-byte and judges nothing. Endpoint convention follows aka@5e8afbe's
worked example (E-000004): the claim's subject entity → the phenotype; pathway-level subjects
become `mechanism/<akapath-slug>` nodes (GRAPH_SCHEMA §1: mechanisms/ = "named causal chains").
Epistemic policy: every emitted edge is OBSERVED for its own factual core, with an explicit
Scope line in the body wherever the source reports a pathway arm rather than the akathisia
endpoint itself — the akathisia attribution stays visibly the pathway's claim, not the edge's.
No INFERRED edges this round (v2 requires a real derivation edge; the graph has none yet).

**Entered / written / refused (all recomputed from the emitter's own summary, run 3 + rerun):**

| Class | Entered | Written | Refused / reason |
|---|---|---|---|
| Pass B CONFIRMED | 15 | 15 | 0 |
| Pass B TIER_MISMATCH (at demoted tier) | 21 | 21 | 0 |
| Pass C CONTRADICTS challenges, FALSIFIED pathways, resolvable evidence_id | 29 (16 of 20 falsified pathways) | 28 | 1 — `grin2c-grin2d-…`: DOI `10.1523/JNEUROSCI.23-05-01916.2003` → Europe PMC matched PMID 12629196, which PubMed rejects; refused under constraint 11 rather than mis-grounded |
| **Totals** | **65** | **64 edges** (E-000003–E-000066) + 49 nodes | **1** |

Not entered (T3 verdict classes, standing refusals): 21 Pass B edges — 7 UNRESOLVED
(**6 claim no identifier at all** — constraint-11 refusals, exactly as the T3 ledger warned:
cross-taper-to-low-affinity-d2-agent e2, faah-inhibition-anandamide-elevation e1,
hyperbolic-proportional-dose-tapering e4, pgc1a-mitochondrial-biogenesis e1,
structured-aerobic-exercise e2, structured-aerobic-exercise e14; the 7th claims
pmid:18716203, which does not resolve), 4 JOURNAL_MISMATCH (incl. the 2 likely 'Bravo'
extractor false positives), 10 CLAIM_NOT_IN_ABSTRACT; plus 4 of the 20 FALSIFIED pathways
(cyp3a4-vmat2-inhibitor-exposure-correction, glutathione-redox-buffering,
switch-window-occupancy-transients, temporal-interference-deep-neuromodulation) whose
CONTRADICTS challenges carry no resolvable evidence_id.

Constraint 11/12 handling: grounding = the resolved identifier(s) only (shape-checked by
gate0); tier = weaker of claimed ceiling and design-class cap (all 21 demotions applied);
`source_class` from the resolver's design-class mapping (SECONDARY_REVIEW for review/meta
sources, PRIMARY_PEER_REVIEWED otherwise); asserted_by `roles/grounder` (Pass B) /
`roles/skeptic` (Pass C), `reviewed_by: []` everywhere, no confidence field.

Tier provenance among the 28 CONTRADICTS edges: 7 at a genuine review-source T3 cap, 1 at T1
(randomised pharmacokinetics trial, verified: Jetter et al., Bone 2014, PMID 24516879), and
20 at a **conservative T3 pending record-level design classification** — their MEDLINE/Crossref
metadata states no study design, so per the resolver's own rule ("classify from the record
itself; do not default upward") the edge takes the conservative ceiling and its body says so.
DOIs were chained to PMIDs via Europe PMC REST (allowed host, 1,100 ms throttle, cached under
`swarm/.cache/reground/doi-pmid/`), then classified through `swarm/lib/resolve.mjs`.

Gate 0 before commit: `py evaluation/gates/gate0_schema.py --graph graph` → **exit 0; 53
nodes, 66 edges, 1 ungrounded (the pre-existing seed E-000002 warning), 0 errors, 1
warning**. Emitter idempotency proven: second run → 0 nodes written, 0 edges written, 0
network requests. Emitter fixes made during the run (first run's outputs deleted and
regenerated before commit, so no committed id was ever rewritten): YAML block-scalar colon
(`confound_note: >`), MODULATES_POSITIVELY→CONTRIBUTES_TO on the TMN→LC edge (the quantitative
rule binds), and a no-clobber guard on edge files.

---

## T6 — `DISCOVERY_LAB.md` "as built"

**Status: DONE.** Commit: (this commit). §1 untouched. Appended `## 8. As built
(2026-09-21)` and a `Status (2026-09-21)` paragraph under §7 beside the 2026-08-19 one.
Cross-repo reads re-verified from disk before writing: `swarm/orchestrator.mjs:52` reads
`../akapath/pathways/`; `swarm/passes/ground.mjs:10` and `swarm/passes/falsify.mjs:9` read
`../aka/agents/roles/{grounder,skeptic}.md`; `ground.mjs` accepts a resolver cache and never
uses it (verdicts from an LLM call). The as-built section states the §1 violation, the
untracked-until-`a1557b3` outputs, the until-`77a742b`-missing resolver, exactly what T3/T5
moved into `graph/` and what remains only in `swarm/`, and the two reconciliation options
(vendor akapath records as `hypotheses/` with `origin: akapath`, or amend §1) — neither
taken here.

---

## T7 — Stale documentation

**Status: DONE.** Commit: (this commit).

1. `pipeline/extract/OX_WORKING_SET.md`: the mid-extraction 94.1%/58.4% coverage figures
   (written 2026-08-26, pre-completion) are now marked **SUPERSEDED** with a dated blockquote
   citing `fce001a` (working set v2 COMPLETE 11,795/11,795 at prompt v0.6.0; zero anchorless
   causative-agent users; extractor split 9,839 ox / 1,956 glm-5.3-flash — all recomputed
   from `git show fce001a -s --format=%B` this session). Historical text kept.
2. `CLAUDE.md` "Where things live", checked line-by-line against disk:
   `phenotype_classifier/` was marked *(planned)* but exists with `classify.py` and evidence
   of execution (fresh `__pycache__`) — **fixed**; `swarm/` was absent entirely although it
   is the Lab's home — **added**, with the untracked-until-2026-09-21 note. Everything else
   verified present (`agents/runs/`, `data/manifest.md`, `pipeline/aggregate/`,
   `pipeline/atlas/features.py`, `mcp_servers/` and `product/` correctly still *(planned)* —
   neither exists). The `annotation/` *(planned)* line stays until T11 creates the directory,
   which also updates it.
3. `README.md` — checked claim-by-claim: all 13 "Start here" files exist; all four gate
   commands and `requirements.txt` exist; the CI claim matches `.github/workflows/gate0.yml`;
   the substrate/data descriptions carry no status numbers. **No false claims found; no
   edits made.**
4. `docs/LESSONS.md` gains §8: status numbers in READMEs must be generated or dated; cites
   the review's six-stale-artifacts finding and the two concrete in-repo instances above.

---

## T8 — Provider-governance reconciliation note

**Status: DONE.** Commit: (this commit). `docs/LESSONS.md` gains a section titled exactly
`## 2026-09-21 — Provider route of the working set` (verified byte-exact — the aka package's
own 2026-09-21 note in `aka/lab/README.md` points at this heading and could not publish
until it existed). Citations recomputed this session: the aka policy statement introduced at
`aka@b934911` (2026-08-26), unchanged at `aka@61fd83d`; the maintainer decision + Ox Alpha record
in `pipeline/extract/OX_WORKING_SET.md`; `akagrid/AGENTS.md` rule 10 read at pinned
`64b1e71`. One finding the review's brief did not name: the policy statement postdates the
maintainer decision by one day, which the section records as a temporal wrinkle on the tension.
No policy stated or changed; the open question (whether the 2026-08-25 decision was taken
with the data-handling constraint in view) is left to the owner.

---

## T9 — Adjudicate held-out predictions

**Status: DONE.** Commit: (this commit). Output:
`swarm/runs/PREDICTIONS-ADJUDICATION-2026-09-21.md`. All 16 predictions in
`swarm/runs/synthesis/synthesis.json` (counted from `result.held_out_predictions`) get a
row: the corpus-derived quantity that would test it, whether existing aggregates compute it,
and a verdict. **2 HIT / 0 MISS / 14 INSUFFICIENT.** The HITs (corpus-side only, constraint-1
caveat attached): [2] aripiprazole counterexample (456 named users blame it — the most-blamed
agent; existence test, no threshold needed); [6] propranolol benefit-in-some-patients
(beta-blocker clean lane n=628 ≥ 500: 253+/76−/155/144, replicated FB 127+/63− / RD 234+/49−;
the ACUTE-stratum split stays INSUFFICIENT — fce001a records it 15 stated reports short of
the constraint-7 floor). Constraint 7 applied where the cell IS computed: [4]
anticholinergic 244 < 500, [5] antidepressant 350 < 500. Every number quoted from committed
aggregate write-ups (ANALYSIS.md / ANALYSIS2.md / GATES.md) and `fce001a` — zero patient
text touched, zero new aggregates run. MISS count is 0 because no prediction contradicts an
existing aggregate; the corpus-side method and its limits are stated in the document itself.

---

## T10 — Privacy residual: measure, document, prepare — no data rewritten

**Status: DONE.** Commit: (this commit). `pipeline/privacy_bystanders.py` (counts only —
COMMON_RULES #5) scanned all 8,257 step-0 user docs with the pseudonym maps' display names
(map schema re-derived from the files' entry keys only: user_hash →
{author_id, display_name} FB, {username} RD; 6,954 of 11,795 records carry a name to
match). Recomputed counts (`py pipeline/privacy_bystanders.py --plan`): **3,216 docs with
≥1 bystander display name in verbatim text (39.0%), 53 of them in the author's own
top-level post, 41,845 item texts with a bystander mention, 1,452 distinct bystander names
(counted, never printed)**. Honest limit: capitalised n-gram matching — a floor, not a
ceiling (undercounts lowercase/partial/nickname mentions). `docs/PRIVACY_RESIDUALS.md`
carries the design explanation (step 0 hashes authors, not bystanders quoted in thread
text), the risk statement (paraphrased bystander mentions would not mechanically block the
privacy gate), remedy options, and the `--plan`/`--apply` contract. `--apply` is
IMPLEMENTED and **has never been executed** (verified: run without the two guard keys →
refusal, exit 2, nothing modified; no `user_docs_bystander_rewrite/` or
`bystander_rewrite_log.json` exists). No file under `data/` was modified by any command
this session.

---

## T11 — Annotation scaffold

**Status: DONE.** Commit: (this commit). `annotation/` created (CLAUDE.md's *(planned)*
line updated): `GUIDELINES.md` (fragile-field procedure: `outcome_class`,
`causative_agent_status_at_time`, `confounded_by_dechallenge`, dechallenge `direction`;
four-class denominator rule; ≥5-word verbatim rule binding quotes to private annotation
sheets only; the ≥500/≥5,000 floors); `gold_sample.csv` — **50 user_hashes, hashes only,
no text** — stratified by platform (facebook 24 / reddit 26) and classifier stratum (ACUTE
10 / TARDIVE 6 / UNCLASSIFIABLE 34; TARDIVE deliberately over-weighted vs its 14-of-7,798
prevalence); generated by the committed deterministic `annotation/make_gold_sample.py` with
**seed 20260921** (re-run reproduces the file byte-for-byte; sha256 prefix 7b3aa3b6fc2e4c6c;
label distribution recomputed from `data/processed/phenotype/user_patterns.json`: 6,855 /
682 / 190 / 9 / 5 / 57 over 7,798). `adjudication_template.csv` blank; `README.md` states
no adjudication has been performed and IAA needs two humans. **No adjudication performed**
(handoff rule; constraint 12).

---

## Acceptance checks (2026-09-21, recomputed at close)

| Check | Command | Result |
|---|---|---|
| Working tree | `git status --porcelain` | **empty** — only gitignored paths remain untracked |
| Gate 0 on graph | `py evaluation/gates/gate0_schema.py --graph graph` | **exit 0**; 53 nodes, 66 edges, 1 ungrounded (seed E-000002 warning), 0 errors, 1 warning |
| Gate 0 self-test | `test_gate0.sh` mirrored arm-by-arm in pwsh (bash broken on this machine — cygwin crashes; CI runs the real .sh on ubuntu) | **MIRROR PASSED, exit 0**: graph/ exit 0; graph_bad nonzero with **22/22** expected_bad.txt content lines firing; graph_good exit 0 (2 nodes, 1 edge, 0 errors, 0 warnings) |
| Privacy gate self-test | `test_gate_privacy.sh` mirrored arm-by-arm in pwsh | **MIRROR PASSED (exit 0)**: clean export passes; publish_bad blocked with all **10** expected_privacy_bad.txt lines firing (incl. the two `.mjs` fixture lines); no full identifier echoed |
| Resolver self-test | `node swarm/lib/selftest-resolve.mjs` twice | **ALL CHECKS PASS both runs**; 0 network requests both runs (disk cache warm; the original fresh-cache run was recorded in T2 — 4 requests) |
| Graph population | `Get-ChildItem graph\edges -Filter *.md` | **66 edge files** (2 seed + 64 new, E-000003–E-000066); **53 nodes** total |
| Emitter idempotency | `node swarm/tools/populate-graph.mjs` reruns | second run: 0 nodes written, 0 edges written, 0 network requests |
| Dated notes | review of every touched document | every touched doc carries a 2026-09-21 date beside the change (DISCOVERY_LAB §7/§8, EPISTEMICS §3, GRAPH_SCHEMA, graph/README, OX_WORKING_SET blockquote, LESSONS §8 + provider note, CLAUDE.md three lines, PRIVACY_RESIDUALS, PREDICTIONS-ADJUDICATION, annotation/*, ledger) |

**Session commit chain (this ledger's tasks):** `fa2b4d4` T3 · `b97e58c` T4 · `8122ef2` T5 ·
`4da52f5` T6 · `9df573d` T7 · `d0b9ebd` T8 · `2515011` T9 · `79efcd8` T10 · `256a563` T11 ·
(this commit closes the ledger). Baseline at takeover: `44a1a10`.

---

## Open questions for the maintainer

**OQ-1 — should the JSON key `name` keep blocking the privacy gate?**
`IDENTITY_KEYS` in `evaluation/gates/gate_privacy.py` contains `name`, drawn from the raw
scrape schema. `swarm/runs/synthesis/synthesis.json` holds 16 `result.clusters[].name` values
that are mechanism labels — read and adjudicated on 2026-09-21, e.g. "Adenosine-D2-cAMP
integration", "Dopamine signaling state and compartment-dependent direction". Zero are
person-shaped. Two ways to resolve this permanently, both maintainer calls:
(a) keep the key list as is and accept a per-file exclusion whenever a scientific artifact uses
`name` structurally — the route taken today, which does not scale; or
(b) make the check schema-aware (fire on `name` only when it co-occurs with sibling scrape
fields such as `permalink` or `author_flair_text`), which is a real weakening and needs a
deliberate decision plus its own fixture.
**No change was made to what the gate considers identifying.** Until this is decided, any new
JSON artifact using a `name` key will block CI and will need the same one-file exclusion.

---

## Constraint conflicts

**C-1 — `swarm/_monitor_fullrun.ps1` is a committed PowerShell script** (tracked by `a1557b3`,
part of the historical Lab run). COMMON_RULES #13 says not to commit PowerShell-only scripts.
Recorded, not reverted: the rule governs scripts this work package authors, the file is a
2026-09-17 run artifact referenced by `swarm/RUN-REPORT-2026-09-18.md`, and deleting tracked
history is the less conservative option. Flagged for the owner.
