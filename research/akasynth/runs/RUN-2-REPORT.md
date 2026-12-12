# RUN 2 REPORT — re-deciding the Loonen–Stahl verdict under equal evidence budgets

Generated 2026-08-29 by the akasynth run-2 pipeline. Companion artifacts: `runs/BUDGET-COMPARISON.md`
(full 25-model budgeted table), `runs/budget-scores.json`, `blind/runs/DEDUP.json`,
`blind/runs/TRIPWIRE.md`, `blind/runs/FREEZE.json`, `runs/GATE-COVERAGE.md`, `runs/PREDICTIONS.md`,
`runs/GATES-DIFF.md`, `docs/PHENOTYPE-GATES-PRE2011.md`. Every number below is deterministic
tool output; no agent wrote a score.

## 1. Budgeted comparison (primary: net_budgeted)

Tool: `tools/score-all.mjs --budget --cross`. Rule: top-N grounded SUPPORTING edges by
contribution (N = 5, auto = minimum grounded-support count across compared models) + ALL
grounded contradicting edges at 1.5× (never trimmed). Compared: 7 main (knowing) + 18 blind
(pre-2011) models.

| rank (net_budgeted) | model | arm | net_raw | net_budgeted | eff |
|---|---|---|---|---|---|
| 1 | lesion-analog-mesocortical-denervation | blind | 3.085 | 2.275 | 0.308 |
| 2 | sensorimotor-striatal-gate-instability | blind | 2.705 | 2.275 | 0.271 |
| 3 | gaba-restraint-of-movement-programs | blind | 3.075 | 2.265 | 0.307 |
| 4 | stereotypy-striatal-program-release | blind | 2.025 | 1.575 | 0.202 |
| 5 | noradrenergic-arousal-gating | blind | 1.95 | 1.55 | 0.195 |
| 6 | serotonergic-dopaminergic-gain-shift | blind | 2.15 | 1.4 | 0.215 |
| 7 | temporal-gradient-threshold-kinetics | blind | 2.375 | 1.375 | 0.237 |
| 8 | axial-afference-postural-comparator | blind | 1.81 | 1.2 | 0.181 |
| 9 | iron-modulated-dopaminergic-reserve | blind | 1.25 | 1.0 | 0.125 |
| 10 | catecholamine-store-biphasic-urgency-gate | blind | 1.575 | 0.825 | 0.158 |
| 11 | opioid-buffer-failure | blind | 1.36 | 0.8 | 0.136 |
| 12 | dopaminergic-compartment-state-inversion | blind | 0.79 | 0.61 | 0.079 |
| 13 | muscarinic-striatal-amplifier-state-gating | blind | 0.85 | 0.4 | 0.085 |
| 14 | supersensitivity-adaptation-timecourse | blind | 0.875 | 0.325 | 0.087 |
| 15 | autoreceptor-turnover-mismatch | blind | 0.775 | 0.225 | 0.077 |
| 16 | nmda-corticostriatal-gain-control | blind | 0.295 | 0.175 | 0.029 |
| **17** | **accumbens-core-shell-mismatch (anchor)** | main | **4.145** | **−0.625** | 0.130 |
| 18 | fear-dysphoric-aversion-circuit | blind | −0.175 | −0.725 | −0.017 |
| 19 | mesocortical-dopamine-urge-disinhibition | blind | −0.275 | −0.725 | −0.028 |
| 20 | serotonergic-5ht2a-overdrive | main | 0.4 | −0.8 | 0.025 |
| 21 | indirect-pathway-msn-imbalance | main | −1.275 | −1.525 | −0.116 |
| 22 | striatal-iron-d2-coupling | main | −2.625 | −2.625 | −0.239 |
| 23 | sensorimotor-prediction-mismatch | main | −2.325 | −2.825 | −0.155 |
| 24 | noradrenergic-interoceptive-gain | main | −3.165 | −3.475 | −0.264 |
| 25 | dopamine-error-inverted-u | main | −4.275 | −4.275 | −0.356 |

Headline: **the anchor falls #1 → #17 at equal budgets** (net_budgeted −0.625: its five
strongest supports lose to its six retained contradictions) while 16 blind pre-2011 models
post positive budgeted net from 10 edges each. Under the raw-accumulation rule the anchor
still leads (4.145); both rankings are reported, neither engineered away.

## 2. Stability of the ranking

- **Across budget rules.** Primary (supports capped, contradicts all retained) vs sensitivity
  (budget-total: both sides capped at top-5): identical order for ranks 1–17; only ranks 18–21
  reshuffle (fear/mesocortical/5ht2a swap within ±1). The anchor's demotion is rule-robust.
- **No starvation artifact.** BUDGET-STARVED (fewer grounded supports than N): none at N = 5 —
  the minimum support count across all 25 models is exactly 5 (striatal-iron-d2-coupling and
  dopamine-error-inverted-u are AT-BUDGET). Small models are limited, not starved.
- **Cross-rule agreement at the top.** net_budgeted, net_budgeted(total-cap), and efficiency
  rank agree on the top-3 set {lesion-analog, sensorimotor-gate, gaba-restraint} in all three
  orderings; the anchor's efficiency rank (11/25) in run 1 already foreshadowed its position.

## 3. Blind arm: n, tripwire, k-of-n, gates-diff leak size

- **n = 18** (3 run-1 + 15 run-2 models, one per pre-registered mechanism seed after
  deterministic dedup; 15 duplicate-family models preserved in `blind/models-pruned/`).
  180 edges in the kept arm: 177 PMID-grounded, 2 PATENT (T5 format-only), 1 unresolved REF
  (weighs zero). Freeze: 18/18 hashes MATCH (`blind/runs/FREEZE.json`).
- **Tripwire** (`blind/runs/TRIPWIRE.md`, measurement-only, prose hits across all 18 models):
  shell **0**, core/shell **0**, Loonen **0**, Stahl **0**, norepinephrine **0**,
  noradrenaline **0**. "core" 7 (all the ordinary English word: "the model's core", etc.).
  "noradrenergic" 26 (18 in the one model whose seed was noradrenergic arousal — blind agents
  generate noradrenergic accounts freely; the term is not the 2011 formulation).
  "accumbens"/"nucleus accumbens" in 5 models, "ventral striatum" in 2 — every occurrence is
  the whole-region Mogenson limbic→motor relay (accumbens → ventral pallidum → PPN), never
  core-vs-shell as distinct compartments.
- **k-of-n adjudication** (pre-registered rubric: (i) accumbal/ventral-striatal subregions
  named as distinct compartments AND (ii) different functions/states assigned with a mismatch
  claim AND (iii) phenotype assigned to one subregion specifically with compensatory
  modulation): **k = 0/18.** The 2011 leap is not re-derivable from the blind corpus even
  with a 6× larger blind arm. Run-1's k = 0/3 stands unmodified.
- **Gates-diff leak size** (`runs/GATES-DIFF.md`, mechanical diff of
  `docs/PHENOTYPE-GATES.md` vs `docs/PHENOTYPE-GATES-PRE2011.md`): the blind gates doc drops
  the post-2011-in-time support for G2's passive-motion clause (Smith 1998 — not in the blind
  corpus), the G5 TCA clause, and all 2024 treatment-calibration (mirtazapine/trazodone/B6,
  biperiden-NMA nuance), replacing the G1 calibration with corpus-native Van Putten
  biperiden-reversal tension. No new blind sources were added. Leak channel (a) — the gates
  document — is closed at the constraint level; leak channel (b) — parametric knowledge —
  remains open and disclosed: we claim process discipline, not cognitive blinding.

## 4. Verdict (re-derived, with evidence-rule qualifier)

**Outcome (b): correct in direction, wrong-or-unproven in the specific variable — now with
the demotion quantified.** (a) is closed: at equal budgets the anchor is #17/25, below 16
independent blind models, and the inversion is stable across both budget rules with no
starving artifact. (b): the direction-level reproduction from §3/§3.1 stands, and the blind
arm now supplies 16 positive-budget alternative mechanisms — three of which (lesion-analog,
gaba-restraint, catecholamine-store-biphasic) pass the gates the anchor fails; the specific
core/shell + noradrenergic-shell variable is both un-re-derived (k = 0/18) and the anchor's
competitive weakness. (c) survives as residue only between the leading blind models
themselves (ranks 1–3 span 0.01).

**Evidence-rule qualifier (mandatory).** This verdict is conditional on the pre-registered
rule set: net = Σ w(tier)·m(epistemic) over grounded edges; contradicts ×1.5; primary
ranking = top-5 supports by contribution with all contradicts retained; sensitivity = both
sides capped top-5; SPECULATIVE/PREDICTED excluded. Uncapped accumulation re-ranks the
anchor #1; the raw column is retained in every table so any reader can re-apply their own
rule. Survivor rule (net_budgeted > 0): 16 survivors, all blind; the anchor is a
non-survivor at this budget.

## 5. Gate-coverage matrix and the Gate-2 source test

- **Matrix** (`runs/GATE-COVERAGE.md`, deterministic over 25 models): the anchor is the only
  main-arm model failing both G2 and G3. Blind arm: G2 failed by 2 models (both declared,
  with the failure reasoned — the models had no position-dependence machinery), G3 failed by
  3 (iron, serotonergic-5ht, opioid — declared), G1 failed by none, G5 by none. One blind
  model passes all five gates (catecholamine-store-biphasic-urgency-gate, rank #10).
- **Gate-2 source test (read what the anchor actually says).** Re-verified from
  `sources/fulltext/Loonen-Stahl-2011.txt`, not from the model file: the 2011 fulltext
  contains **zero** passive-motion/proprioception/sensory content, and asserts: *"akathisia is
  primarily a psychological symptom and not just a movement disorder; patients experience the
  urge to move, and motor and behavioral symptoms result from this phenomenon."* The anchor's
  G2 "fail" is therefore a **faithful encoding of its source** — the 2011 account's silence on
  the syndrome's most distinctive sign is a property of the 2011 paper, not of our scoring.
  The blind-arm gates doc (G2 restated from Van Putten 1975 / Burke 1989 position-dependence
  data) is what makes the 16 blind G2-pass/fail verdicts meaningful at all.

## 6. Divergent falsifiable predictions

`runs/PREDICTIONS.md`: 16 survivor models × 2–3 predictions each (48 predictions), each tied
to the model's own discriminating experiments, plus a **12-row cross-model conflict table**
(X1–X12) where two survivors make opposite predictions about the same manipulation
(flumazenil reversal, propranolol-vs-atenolol, naloxone polarity, post-withdrawal imaging,
biphasic depleter titration, repertoire quantification, tryptophan depletion, orthostatic
unloading, AMPT direction, ferritin interaction). Anchor entries are carried from run-1
regardless of non-survivor status, per the pre-registered instruction; the anchor's sharpest
run-3 test is P-Anchor-3 (shell-weighted ventral-striatal activity in acute-off vs tardive-off
windows) — no blind model can generate that prediction, which is exactly what would make it
decisive evidence for the 2011 leap.

## 7. Unilateral decisions (nobody was available to answer)

1. **Rescue protocol for stalled blind generators.** The five original generator subagents
   produced zero files for an extended period despite queued reminders and interrupts; the
   direct flush protocol (interrupt + explicit "write now" message) recovered generator A,
   and the remaining four completed after the same message. In parallel, 15 fresh
   single-seed rescue subagents were dispatched with the corpus facts **inlined** (no file
   reads), since message-based recovery was unreliable. Cost: seed-family duplicates
   (originals + rescues both landed). Remedy: decision 2.
2. **Deterministic family dedup instead of judgment-based pruning.** Pre-registered rule:
   per seed family, keep the model with the most grounded supporting edges; tie → earliest
   mtime (the original generator's fuller-corpus draw). Applied mechanically
   (`blind/runs/DEDUP.json`); 15 duplicates moved to `blind/models-pruned/` (auditable, out
   of scoring scope), never deleted. Final n = 18 ≤ 20 (brief's cap).
3. **apply-refs freeze incident (earlier in run).** A dry-run perturbed frozen blind files
   (trailing-newline reformat) — caught by design (freeze hash MISMATCH ×3), restored via
   `git -c core.autocrlf=false checkout`, tool patched to write only dirty files; verified
   3/3 MATCH then, 18/18 now.
4. **Patent-REF normalization in apply-refs.** Two blind agents cited patents as `REF:`
   slugs; apply-refs now converts a REF whose slug uniquely matches a patent-pool entry to
   `PATENT:<pn>` (mechanical format fix, T5/format_only; 2 conversions).
5. **Five citations left permanently ungrounded** rather than hand-resolved (carlsson-
   lindqvist-1963; youdim-green-1978; davis-1992-amygdala-fear matched a 2022 record;
   nordlander-1953 and ekbom-1960 matched 2026-dated junk records). The year cap and the
   0.70 title-overlap threshold did their job; unresolved edges weigh zero. The kept arm
   carries exactly one such edge (iron model, youdim-green-1978).
6. **Seed→corpus-anchor table** (each blind seed anchored only in pre-2011 corpus material):

| seed family | corpus anchor (all ≤2010, on disk or resolved) |
|---|---|
| autoreceptor- | Ball 1985 pathophysiology §(Carlsson 1977; DiChiara 1976; Strömbom 1976) + depleter paradox |
| supersensitivity- | Klawans 1973 + Clow 1980 + Burke 1989 persistence |
| temporal-gradient- | Ayd 1961 + Schilkrut 1978 + Braude 1983 (via Ball 1985) |
| muscarinic- | Van Putten 1975 biperiden test + Ball physostigmine null + Burke anticholinergic outcomes |
| gaba- | Gagrat 1978 diazepam trial (via Ball) + Burke lorazepam + Burke valproate proposal |
| nmda- | patent pool (CA2367015A1 2000) + Albin 1989 architecture |
| serotonergic- | Lipinski 1989 fluoxetine cases + Tassin 1978 5-HT null |
| noradrenergic- | Lipinski 1984 propranolol + Adler 1987 (title via Burke's ref list) + Burke tardive null |
| opioid- | Walters 1986 + Burke codeine/propoxyphene/methadone outcomes |
| axial-afference- | Van Putten posture relief + Burke 9-patient posture interview |
| fear- | Bing/Hodge quotes (via Ball/Van Putten) + Raskin 1972 + Kumar 1979 |
| lesion- | Ball postencephalitic/PD contrast + Tassin 1978 + Thierry 1973 + Clow boundary |
| stereotypy- | Burke 1989 movement repertoire + Graybiel 1990 + Marsden 1982 |
| iron- | Ball RLS differential (Ekbom) + patent pool + Earley 2000/Nelson 1997 (REF-resolved) |
| catecholamine-store- | Ball reserpine 0.5–8%/amphetamine + Burke depleter 87%/58% + L-dopa 8/10 |

7. **Brief-coverage decision.** The brief allowed n = 10–20; the dedup landed at 18. Rather
   than discard two more models to hit an arbitrary interior target, the arm keeps maximal
   seed diversity at compliant size.

## 8. Single best experiment (run-2 judgment, vs run-1's E1/E5)

**The post-withdrawal persistence battery** (X5 in `runs/PREDICTIONS.md`; P-L1 + P-SS1
combined): [18F]-dopa PET or DAT/VMAT2 SPECT **plus** [11C]N-methylspiperone in the same
tardive-akathisia patients ≥ 1 year off all dopamine antagonists, versus matched
drug-exposed recovered controls. Why it beats E1 and E5 as the single best:

- It adjudicates the **top-3 blind cluster's core disagreement** (ranks 1–3 span 0.01):
  persistent mesocortical presynaptic deficit → lesion-analog (#1) wins; receptor
  normalization with behavioral persistence → a non-receptor consolidation process (#14's
  declared weakest link) wins; everything normalizes → the whole tardive-persistence family
  collapses toward reversible-adaptation accounts (#15, #12).
- It simultaneously tests the **anchor's tardive arm** (the shell-state the 2011 account
  requires to persist after withdrawal) — the same scan session carries the anchor's fate.
- It uses only existing modalities, needs no drug challenge, and its three outcomes are
  unambiguous in advance.

E1 (passive-motion kinematics) remains the best **G2-specific** experiment — it tests the one
gate the anchor fails and no study has touched since Smith 1998 — and E5 (β-blocker CNS
penetration) remains the best **treatment-mechanism** experiment (convergent with P-N2/P-N3
and the anchor's P-Anchor-2). The persistence battery is the single experiment whose outcome
re-ranks the most models at once, which is the currency this run was about.

---

*Run-2 pipeline: `tools/score-all.mjs --budget [--cross]`, `tools/apply-refs.mjs --blind`,
`tools/ground.mjs --blind`, `tools/gates.mjs --blind`, `tools/freeze.mjs`,
`tools/tripwire.mjs`, `tools/compare-blind.mjs`, `tools/gate-matrix.mjs`. All deterministic;
re-runnable end to end.*
