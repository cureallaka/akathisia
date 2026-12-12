# FOUNDING REPORT — akasynth mechanistic synthesis engine, founding run

**Status: SKELETON — result sections fill as their phases freeze.** Structure fixed now;
numbers marked TBD are filled from deterministic tool output only. Companion document:
`docs/MANUSCRIPT.md` (the paper). This report is the founding-run audit trail.

Date: 2026-08-29 · Engine: zero-dependency Node ES modules (`tools/`) · Model provider:
z-ai/glm-5.3-flash via DSH · Literature access: NCBI E-utilities + Crossref (free), OpenEvidence
MCP (serial, paced, 5 asks used at time of writing, ledger §9).

---

## 1. Curation

`[Filled — see docs/CURATION-LOG.md for the full log; summary to be finalized at report time]`

- Included at scaffold time: 14 items (Loonen-Stahl 2011 fulltext + 8 further fulltexts,
  patent landscape runs 1-2 → `sources/patents.json` as 35 T5 nodes, 3 pre-2011 blind fulltexts,
  ADHD-Experience-Survey demoted to vocabulary/citation-mining only).
- Excluded: Facebook/Reddit patient corpus (hard scope boundary — never opened);
  akapath records as evidence (imported only as origin-tagged T5 hypothesis pool,
  1,223/1,224 records, `sources/akapath-pool.json`); RLS and opioid-withdrawal corpora
  (adjacent-domain only); any post-2011 item from the blind arm.
- Manifest-verified at every commit by `tools/curate.mjs` (24 main + 4 blind entries, exit 0).

## 2. Phase 1 — held-out pre-2011 validation (RESULT FIRST)

**[Filled — blind arm frozen 2026-08-29 20:55:45 UTC (`blind/runs/FREEZE.json`, sha256 over 3
model files + blind runs + blind evidence index). Comparison:
`blind/runs/BLIND-COMPARISON.md` (deterministic).]**

**Direction: partially reproduced. Specific formulation: NOT reproduced.**

- **Blind arm output (3 models, 10 edges each, 20/20 grounded, 30/30 citations ≤2010):**
  sensorimotor-striatal-gate-instability **net 2.705** (G2 pass, G3 pass);
  dopaminergic-compartment-state-inversion 0.79 (G2/G3/G4 pass); mesocortical-dopamine-urge-disinhibition
  −0.275 (G1/G4 pass). All three gate-compliant; two deliberate disagreement pairs preserved
  (Van Putten IM-biperiden reversal vs Fleischhacker non-response; Walters opioid
  responsiveness vs Burke's short-lived codeine response).
- **Direction reproduced:** dopaminergic *compartmentalization* + acute/tardive state
  inversion re-derived independently, and a mesocortical-urge account emerged (a close cousin
  of Stahl & Lonnen's co-2011 companion paper — re-derived from pre-2011 data). The blind arm
  independently converged on an AMPT-challenge/PET double-dissociation experiment matching
  the knowing arm's Pass-E proposal.
- **The specific formulation did NOT reproduce:** "shell" 0 occurrences across blind models
  vs 29 in the anchor; noradrenaline/norepinephrine 0. No blind model imported the
  compulsion/impulsivity literature. Blind best (2.705, sensorimotor-striatal-gate) beats the
  anchor on per-edge efficiency (0.27 vs 0.196).
- **Leak channels (disclosed):** (a) gates doc given to blind agents contained the 2024
  treatment-calibration revision — modern treatment *facts* visible, no post-2011 citation
  entered any edge (deterministic scan); (b) parametric LLM knowledge cannot be removed —
  we claim process discipline, not cognitive blinding. Verdict rests on deterministic
  outputs: year scans, freeze hashes, score zeroing (blind_violations = 0).
- **Phase-1 verdict: outcome (b)-shaped** — the compartmentalized-dopaminergic direction
  reproduces from pre-2011 data (including the G3 reversal), the specific core/shell +
  noradrenergic-shell-overdrive formulation does not, and the blind arm's best model is a
  different mechanism class (sensorimotor-striatal-gate, 2.705 net, 0.27/edge vs anchor's
  0.196/edge).

## 3. Competing models (Phase 2)

**[Filled — final Pass F after Pass C; deterministic table in `runs/MODELS-TABLE.md`,
generated from runs/scores.json.]**

Seven models, 63 edges (62 grounded; one deliberate book-UNGROUNDED), every model carrying
≥3 grounded self-contradiction edges from Pass C (21 total + 2 open_questions). Final
standing:

| model | origin | edges (S/C) | net | net/edge |
|---|---|---|---|---|
| accumbens-core-shell-mismatch | loonen-stahl-2011 | 32 (26/6) | **4.145** | 0.130 |
| serotonergic-5ht2a-overdrive | phase2-literature | 16 (10/6) | 0.4 | 0.025 |
| indirect-pathway-msn-imbalance | phase2-literature | 11 (6/5) | −1.275 | −0.116 |
| sensorimotor-prediction-mismatch | phase2-literature | 15 (9/6) | −2.325 | −0.155 |
| striatal-iron-d2-coupling | phase2-literature | 11 (5/6) | −2.625 | −0.239 |
| noradrenergic-interoceptive-gain | phase2-literature | 12 (7/5) | −3.165 | −0.264 |
| dopamine-error-inverted-u | phase2-literature | 12 (5/7) | −4.275 | −0.356 |

Notable: the blind arm's best (sensorimotor-striatal-gate, 2.705, 0.27/edge) beats every
knowing-arm model on evidence-efficiency; the anchor's raw-net lead rests on 15 years of
accumulated citation mass; the inverted-U finishes last (−4.275) after limb-assignment and
class-ranking attacks. Full narrative: MANUSCRIPT §4-5.

## 4. The analogise pass (Phase 3 counts)

**[Filled — Phase 3 complete 2026-08-29.]** Candidates produced: **3** (pass criterion:
production with discipline, not plausibility). Source domains: receptor-oligomerization
pharmacology (D1-D2 heteromer switch → G3), tonic/phasic dopamine noise-band theory (G5,
partial-agonist hole), interoceptive-ownership inference (G4). All origin-tagged
`phase3-analogise`, all edges SPECULATIVE-labeled, none raises another model's score, each
names the conservative account it must beat on its gate and the observation that kills it
(`models-analogue/`, manuscript §6). Gate coverage: G3, G4, G5 — the three gates where the
conservative accounts declare failure or placeholders. akapath pool was available to this
pass per the anchoring rule; no candidate originated from it (all three imports came from
the documented adjacent-domain input pack).

## 5. Verdict on Loonen & Stahl (2011): outcome (a), (b), or (c)

**[Filled — outcome (b), with (c) as the honest residue.]** The direction (compartmentalized
dopaminergic dysregulation + acute/tardive state inversion) re-derives blind from pre-2011
data; the specific formulation (core/shell + noradrenergic shell overdrive) does not (0/30
blind edges mention "shell"; no compulsion-literature import). The anchor remains #1 on raw
net (4.145) — outcome (a) is technically true on citation mass — but its specific variable
is where its evidence is thinnest (3 direct contradiction edges; no direct test since 2011;
propranolol NMA sensitivity failure), and the blind arm's best model is a different mechanism
class that out-scores it per edge and passes the gates it fails. Verdict written as (b) with
(c) residue: the five queued experiments exist precisely because current evidence cannot
discriminate the leading accounts. Full reasoning: MANUSCRIPT §8.

## 6. Unilateral decisions (no user was consulted; each logged)

Decisions this founding run took unilaterally, with reasons:

1. **Known-positive calibration revised against the founding brief.** The brief's
   known-positive set (propranolol, mirtazapine/mianserin, benzodiazepines, vitamin B6) was
   scored as presence-of-efficacy, not rank. The 2024 treatment NMA (Gerolymos, PMID 38451521;
   15 RCTs/492 participants) shows: **biperiden ranks second**; **propranolol FAILS its
   sensitivity analysis**; clonazepam is NOT significant; trazodone is effective. The gates doc
   carries this divergence explicitly (`docs/PHENOTYPE-GATES.md` calibration section); G1 is
   scored against both edges (IM acute negative Baskak 2007 vs oral chronic NMA-positive).
   *Reason: a falsifiability engine calibrated to a brief that contradicts T1 evidence would
   inherit the brief's errors.*
2. **ADXS tertiary corpus demoted to negligible input.** Only 6 unique PubMed links and 5
   akathisia mentions in a ~50k-line document; "RLS (akathisia)" conflation throughout.
   Used for vocabulary and citation mining only (CURATION-LOG appendix).
3. **PyMuPDF allowed as the single documented zero-dependency exception** (Python 3.13,
   PDF text extraction for the 9 on-disk fulltexts). Everything else: no npm dependencies.
4. **Comparator-fairness lens added to Pass F reporting** (not the formula): the anchor model
   carries 28 edges vs 7-12 for challengers, so raw net is edge-count-inflated; report net/edge
   beside net. Formula unchanged — the unfairness is reported, not engineered away.
5. **akapath imported as a 1,223-record hypothesis pool** (`sources/akapath-pool.json`),
   origin-tagged, scores ignored, T5, never evidence; available to Phase 3 only under the
   anchoring rule. The keyword filter matched 1,223/1,224 — effectively unfiltered, honestly
   labeled as such.
6. **Blind rescue protocol.** The first blind agent ran out of context composing instead of
   writing; it was interrupted and re-dispatched with write-first discipline. Its replacement
   (fab7fb7a lineage → 48078bc6) reads only `blind/` + gates doc. Leak checks on each written
   blind model: year fields all ≤2010, origin=phase1-blind, no post-2011 vocabulary.
   *(Any compromise would be disclosed in §2 — none found so far.)*
7. **Sachdev 1995 monograph stays UNGROUNDED** (book, no PMID) — counts against the
   sensorimotor model by design; an auto-resolver match to a 2023 review was caught and
   reverted.

## 7. The single best discriminating experiment

**[Filled — chosen from the five Pass-E experiments.]**

**The passive-motion kinematics/urge dissociation test**
(`experiments/passive-motion-kinematics-urge-dissociation.json`). A robotic manipulandum
reproduces each patient's own spontaneous akathisic movement kinematics as passive motion,
against self-generated movement and rest, with real-time urge ratings. Chosen over the
β-blocker PK dissociation (the seed candidate, kept as E5) because: (i) it occupies
territory *no* study has ever touched — OE ask5 established the syndrome's most distinctive
sign has exactly one published direct observation (Smith 1998, PMID 9517914, a single case)
and no controlled replication; (ii) it is the only experiment that engages the gate the
winning-class models are built around (G2) while simultaneously dissociating three model
families (sensorimotor-prediction vs efference-copy vs receptor-level) in one afternoon of
robotic kinematics with no drug arm; (iii) it directly follows the blind arm's strongest
contribution (sensorimotor-striatal-gate, 2.705) — the founding run's most novel result —
rather than the anchor's weakest link. It is also the experiment the 2011 account's own
logic predicts it cannot win.

## 8. Predictions made / predictions adjudicated

**[Filled — ledger in `runs/PREDICTIONS.md`.]** Made ≥7, adjudicated 1 (negative): Burke
1989's valproate challenge (open since 1989) is negative by 2024 NMA (SMD −0.18, CI −1.05
to 0.69) + Cochrane (RR 1.06). No prediction of this founding run is yet adjudicated
positive — every forward claim is queued in `experiments/` with a stated kill condition.

## 9. Reproducibility ledger

- OE asks: **8/8 successful**, serial, ≥75s pacing, zero 403/challenge/throttle (ask1
  imaging, ask2 core/shell direct tests, ask3 β-blockers, ask4 acute-vs-tardive, ask5
  passive-motion, ask6 VMAT2/depleters, ask7 mirtazapine mechanism, ask8 partial agonists;
  all archived under runs/oe/ with citations + Crossref validation).
- Grounding: 62/63 main-arm edges + 20/20 blind-arm edges carry PMIDs/DOIs verified via
  E-utilities/Crossref (0 not-found; the 1 exception is the Sachdev 1995 monograph — a book,
  UNGROUNDED by design).
- Blind freeze: `blind/runs/FREEZE.json` sha256 manifest — **complete** (2026-08-29
  20:55:45 UTC; 3 models + blind runs + evidence index; verified at comparison time).
- Mapping corrections on record: Micheli 1989→1987 (resolver), Patel 2014 = 24331796 not
  23407782 (Phase-3 agent catch, curator-verified), Barnes & Braude title variant (agent
  paraphrase, curator-verified to PMID 2864031), one wrong auto-fix (2023 review for the
  Sachdev monograph) reverted.
- Agent ledger: 9 subagents total — 3 v1 generators (interrupted after ~2h of
  compose-without-writing; failure mode documented), 3 v2 generators (write-first discipline;
  all succeeded), Pass C, Pass E, Pass A-prime (all complete). Knowing session never authored
  blind/ content; deterministic tooling only.
- Commits: logical chunks throughout; `git log` for the full trail.
