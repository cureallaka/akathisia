# RUN 3 PRE-REGISTRATION

Committed **before** any model file is touched and before any new number is computed.
This file is not amended. If the run reveals it was wrong, the run-3 report says so and this
document stands as written (a visibly wrong pre-registration is worth more than a silently
revised one). Recorded in its own commit message as `PREREG sha256=<hash of this file>`.

Date: 2026-08-30. Scope: `docs/RUN3-PREREGISTRATION.md`, `runs/BLIND-CONTRADICTION-AUDIT.md`,
blind-arm contradiction edges + their sidecar, `blind/runs/FREEZE.json` (re-freeze with old/new
hashes), `tools/score-all.mjs` (guard + metrics), scoring outputs, `runs/RUN-3-REPORT.md`,
`docs/MANUSCRIPT.md`.

---

## 1. What changes in the data (declared in advance)

- **Blind arm only:** every existing blind `contradicts` edge classified AUTHORED at the Step-1
  audit is **replaced** (removed from the scoring set, preserved verbatim in a sidecar with its
  reason; never deleted) and the adversarial pass (§3) may add FOUND edges. AUTHORED edges are
  replaced, not merely supplemented, so the arm keeps no soft floor.
- **Main arm is NOT edited.** The 41 main-arm contradiction edges are audited and reported, but
  run 3 performs no post-hoc evidence surgery on the arm whose scores drive the verdict. If the
  audit finds the main arm mostly AUTHORED, the honest headline is that neither arm has been
  adversarially tested (§6, override I0); fixing the main arm would be run-4 work under its own
  pre-registration. [Unilateral-decision rule, pre-declared because nobody is available to ask.]
- No model is deleted; no support edge of either arm is touched; `blind/models-pruned/` stays
  out of scoring scope exactly as in run 2.
- Run-2 results that do not depend on the budgeting confound are **cited, not re-run**: k = 0/18
  core/shell with clean tripwire; the Gate-2 source test on the 2011 fulltext; leak (a) closed
  at the constraint level (gates diff published).

## 2. FOUND vs AUTHORED (pre-declared judgment rule for the audit)

An edge is **FOUND** if the cited source reports a specific, direction-carrying datum (a result,
trial outcome, observation count, or negative finding) that runs **against a specific
load-bearing claim** of the model, and the datum is the source's own (or its cited) result —
a model would need to add machinery to answer it.

An edge is **AUTHORED** if any of:
- (A1) it re-states a limitation, scope condition, or caveat that the model itself already
  concedes (in `mechanism`, gate explanations, or `weakest_link`) without adding an independent
  contrary datum;
- (A2) it carries no specific contrary datum — vague hedging ("heterogeneity", "evidence is
  limited", "mixed response") dressed as contradiction;
- (A3) its contradiction is an inference of the edge-writer about the source, rather than a
  datum the source reports (the source does not itself contain the contrary result).

Note (decided before the audit, to keep conflict-preservation intact): a real tension between
two specific findings — even when both ride on one source the model also cites as support, or
when the model's `weakest_link` concedes it — is FOUND if it carries a specific datum (test:
would the model need new machinery to answer it?). A tension with no datum is AUTHORED.

Every grounded contradiction edge in both arms (30 blind + 41 main) is classified and the
per-edge verdict, with a one-line justification, is published in
`runs/BLIND-CONTRADICTION-AUDIT.md`. Mechanical screens (grounding status; year; whether the
same evidence_id already does support duty in the same model) are computed deterministically
and reported beside the judgment.

**Softness threshold (pre-declared):** an arm is SOFT if ≥ 50% of its grounded contradiction
edges classify AUTHORED. This threshold drives override I0 in §6 — nothing else.

## 3. The adversarial pass (blind arm)

Protocol = Pass C (docs/EPISTEMICS.md §3): "Attack survivors on substance: contradictions,
negatives, failed replications, confounds." Applied to all 18 blind models. If the main arm's
original run-1 pass was never scripted, the protocol is scripted now and applied verbatim; the
report will state that the main arm's original pass was **reconstructed rather than replayed**
if so.

Hard constraints (from the run-3 brief, restated as commitments):
1. **Pre-2011 only.** Every new blind edge's source must have pubdate ≤ 2010-12-31. The
   deterministic year-scan runs after grounding; **blind_violations = 0** is a hard success
   criterion. A contradiction supportable only post-2010 is **withheld**, logged
   `withheld: post-2011 only`, and the withheld count is reported as a finding.
2. **Symmetric effort, not quota.** No contradiction-count target. Each model is attacked on
   its merits with equal effort; a model with genuinely few pre-2011 refutations keeps a low
   count. Effort is logged per model: searches run (query strings), sources examined
   (titles considered), candidates proposed, accepted, withheld, rejected-unresolvable.
3. **Blind discipline.** New edge claims must not contain the tripwire terms (shell, core,
   core/shell, accumbens, nucleus accumbens, ventral striatum, Loonen, Stahl; noradrenergic
   family only where the model's own seed vocabulary already uses it). The tripwire is re-run
   after the pass and must stay clean of prose hits as in run 2.
4. **Freeze.** Old and new sha256 hashes are recorded side by side in `blind/runs/FREEZE.json`
   (`previous_hashes` block added by the re-freeze), and the pre-edit file contents live in
   git history plus an explicit per-model sidecar of every removed edge.

Edge format and labels: same two-label rule as the corpus (`tier` T1–T5 per docs/EPISTEMICS.md
§1; `epistemic` OBSERVED for a result the source directly reports, INFERRED for the authors' own
interpretation). Every new edge carries a resolvable PMID (E-utilities verification, title
overlap ≥ 0.55 as enforced by `tools/ground.mjs`).

## 4. Scoring rules (fixed before any new number is computed)

Formula base (unchanged, docs/EPISTEMICS.md §Pass F): grounded edge contribution =
w(tier)·m(epistemic); contradict edges ×1.5; SPECULATIVE/PREDICTED weigh 0; ungrounded weigh 0;
blind-arm edges dated > 2010 weigh 0. Ties in all top-N selections break deterministically by
claim text (existing `byContrib`), then slug.

Three metrics, all reported side by side in the run-3 tables:

1. **ACCUMULATED** (`net_raw`) — Σ over ALL grounded edges, supports − 1.5·contradicts.
   Measures total evidence assembled; confounded by curation effort. (This is run 1's headline
   rule; kept so its bias remains visible.)
2. **EFFORT-NEUTRAL (PRIMARY)** — top-N_S grounded supports by contribution, plus top-N_C
   grounded contradicts by contribution at 1.5×, **caps applied per side**:
   N_S = min grounded-support count across the compared models,
   N_C = min grounded-contradict count across the compared models.
   Measures best-evidence-per-model with both curation channels capped.
   Rationale (declared before seeing numbers): the brief's single-N reading ("N = minimum across
   compared models", one N for both sides) degenerates if the thinnest contradiction count is 0
   or 1 — the metric would go content-free for all 25 models. Per-side minimums preserve both
   dimensions symmetrically. The literal single-N rule is retained as the pre-registered
   **sensitivity** variant (N = min over all support AND contradict counts, both sides capped at
   N); if the two variants reorder anything above the survivor cut, the primary ranking is
   reported as unstable and no verdict is derived from it alone.
3. **TOP-SUPPORT QUALITY** — mean w·m over each model's top-5 grounded supporting edges;
   denominator = min(5, grounded-support count), so a model with fewer supports is scored on its
   best available (its count is printed beside the mean). Measures the strength of a model's
   best evidence, independent of how much of it there is.

Compared set: all 25 models (7 main + 18 blind). No agent writes a score; every number comes
from `tools/score-all.mjs` (or its stated extension) and the report names the tool and command.

## 5. Survivor criterion and the asymmetry guard (fixed now)

- **Survivor:** EFFORT-NEUTRAL net > 0.
- **Guard (in `tools/score-all.mjs`, added this run):** a cross-arm ranking is refused — with
  the offending asymmetry, both arms' means, and a one-line suppression reason printed instead —
  whenever mean grounded-contradiction count per arm differs by more than 1.5×, or mean
  grounded-support count per arm differs by more than 1.5×. `--force-cross-arm` overrides and
  stamps a loud warning into every emitted artifact. Both run-1 (support-count) and run-2
  (contradiction-count) artifacts would have been caught by this guard.

## 6. Outcome criteria (decided in advance; precedence top to bottom)

- **I0 — "still not interpretable" (override):** either (i) BOTH arms classify SOFT at the
  Step-1 audit (§2 threshold), or (ii) the cross-arm guard cannot pass after the pass without
  `--force-cross-arm`. In either case the ranking is reported but no (a)/(b)/(c) verdict is
  derived from it; the report leads with the process finding.
- **(a)** the anchor (accumbens-core-shell-mismatch) ranks #1 of 25 on EFFORT-NEUTRAL.
- **(b)** correct in direction, wrong-or-unproven in the specific variable: the direction-level
  reproduction from pre-2011 evidence stands (run-2 §3, cited), k = 0/18 stands (cited), the
  anchor is NOT #1 on EFFORT-NEUTRAL, and at least one blind model outranks the anchor on
  EFFORT-NEUTRAL.
- **(c)** the evidence cannot currently discriminate: the top two models on EFFORT-NEUTRAL
  differ by < 0.15 (one mid-grade edge ≈ T4×INFERRED = 0.15). (c) is co-reportable as residue
  inside any (a)/(b) outcome, exactly as run 2 did; if the top-two gap blocks a clean call
  between the leader and the anchor specifically, the verdict is stated as (c) between those
  models.
- Precedence: I0 → then (a) / (b) / (c) as stated; every verdict carries the evidence-rule
  qualifier: "Under equalized adversarial treatment with effort-neutral budgets, X".

## 7. What would make this run say "still not interpretable"

Pre-declared: (i) both arms SOFT at audit (≥ 50% AUTHORED each); (ii) guard un-passable without
override; (iii) primary vs sensitivity (single-N) reordering above the survivor cut — then the
effort-neutral verdict is suspended and the report says exactly which comparisons are rule-
fragile. A blind model legitimately keeping few/zero FOUND pre-2011 contradictions is **not**
(i)-type uninterpretability; it is a finding about pre-2011 refutation availability.

## 8. Adherence

Any deviation from this document is disclosed in `runs/RUN-3-REPORT.md` §1 with the reason; the
original text and its hash stand. Conservative-option rule applies throughout (unattended run):
when a choice is genuinely undetermined here, take the more conservative option, log it as a
unilateral decision, continue.
