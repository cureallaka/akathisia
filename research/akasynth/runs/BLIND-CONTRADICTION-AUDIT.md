# RUN 3 CONTRADICTION AUDIT — FOUND vs AUTHORED, both arms

Audit date: 2026-08-30. Pre-registration: `docs/RUN3-PREREGISTRATION.md`
(sha256 `fbe264ad062446a2e89667715399fe3579f24967bb7218a8fa13c5e72f818d43`); the rule applied
below is that document's §2, applied exactly as pre-registered — **no edge was redefined
mid-run**. Mechanical screens are deterministic tool output
(`tools/run3-audit-screens.mjs --json blind/runs/RUN3-audit-screens.json`); the FOUND/AUTHORED
verdicts and the one-line datum notes are the auditor's judgment calls under the pre-registered
rule, and every one is written out so a reader can re-derive or dispute it.

Scope: every grounded `contradicts` edge in both arms — 30 blind + 41 main = 71.

## 1. Result in one line

**Blind arm: 30 FOUND / 0 AUTHORED. Main arm: 41 FOUND / 0 AUTHORED.** Neither arm is SOFT by
the pre-registered ≥ 50% threshold (0% both arms), so pre-registered override I0(i) does **not**
fire, and the run proceeds to the adversarial pass and verdict. **But** the audit's mechanical
screens confirm the brief's process finding in a narrower form: the blind arm's asymmetry is in
COUNT, COVERAGE and PROVENANCE, not in the authenticity of the individual data (§4). The
pre-registered replacement mandate ("AUTHORED edges must be replaced") therefore has **no
targets under the pre-registered rule**; Step 2 proceeds as an additive, symmetric-effort Pass C
on all 18 blind models. This reading is logged as unilateral decision U1 in the run-3 report.

## 2. Mechanical screens (deterministic; `tools/run3-audit-screens.mjs`)

| screen | blind | main |
|---|---|---|
| models | 18 | 7 |
| grounded contradiction edges | 30 | 41 |
| mean grounded contradicts per model | **1.67** | **5.86** |
| distinct sources used for contradictions | 13 | 23 |
| top source reuse | Burke 1989 (PMID:2567492) ×9; Fleischhacker 1990 (PMID:1968470) ×7; Ball 1985 (PMID:2864445) ×3 | 2024 NMA (PMID:38451521) ×10; Farde 1992 (PMID:1534178) ×5 |
| edges whose 3 top sources cover | 19/30 | 15/41 |
| dual-duty edges (same evidence_id also cited as SUPPORT in the same model) | 9/30 | 17/41 |
| contrad-PMIDs reused by ≥ 3 models | 3 | 2 |

Grounding: 71/71 resolve (30/30 blind, 41/41 main). Year: every blind edge's source is
pre-2011 (1961–2002); the main arm carries post-2010 sources (2001–2026), which its rules allow.

## 3. Per-edge verdicts

Verdicts apply pre-registration §2: FOUND = specific, direction-carrying datum against a
specific load-bearing claim; AUTHORED = A1 (restated self-conceded limitation with no
independent datum) / A2 (vague hedge, no datum) / A3 (edge-writer's inference, source contains
no such datum). "DD" = dual-duty. Conflict-preservation note (pre-registered §2): a real
tension with a datum is FOUND even when the source also does support duty or the model concedes
it in `weakest_link`.

### 3.1 Blind arm (30 edges, 18 models)

- **autoreceptor-turnover-mismatch**
  - PMID:2864445 Ball 1985 T4 OBS (DD): **FOUND** — depleters themselves induce akathisia (reserpine 0.5–8%) and amphetamine ameliorates it: opposite sign to a depleter-paradox/turnover model's transmission-level prediction.
  - PMID:1968470 Fleischhacker 1990 T1 OBS: **FOUND** — controlled-trial review finds no demonstrated anticholinergic effect, against any account treating the syndrome as parkinsonian striatal imbalance.
- **axial-afference-postural-comparator**
  - PMID:1968470 Fleischhacker 1990 T1 INFERRED: **FOUND** — the controlled-review null contradicts the model's claim that reversing the parkinsonian (cholinergic–dopaminergic) imbalance component helps.
- **catecholamine-store-biphasic-urgency-gate**
  - PMID:2864445 Ball 1985 T4 OBS (DD): **FOUND** — amphetamine (catecholamine releaser) ameliorates akathisia: opposite sign to the model's high-signal-state prediction.
  - PMID:1968470 Fleischhacker 1990 T1 INFERRED: **FOUND** — review null denies any general muscarinic-dominance responder subset.
- **dopaminergic-compartment-state-inversion**
  - PMID:2567492 Burke 1989 T3 OBS (DD): **FOUND** — 34% of persistent cases began within 1 year (one at 2 weeks): datum against a years-long-adaptation requirement.
  - PMID:2549018 Lipinski 1989 T4 OBS: **FOUND** — fluoxetine induces an indistinguishable syndrome without D2 antagonism: against compartment-inversion-via-antagonism-only.
- **fear-dysphoric-aversion-circuit**
  - PMID:1968470 Fleischhacker 1990 T1 OBS: **FOUND** — null on anticholinergics while propranolol/benzodiazepines show benefit: differential pharmacology a pure aversion-drive account must absorb.
  - PMID:2864031 Barnes & Braude 1985 T3 OBS: **FOUND** — pseudoakathisia (movement without subjective distress) exists as a classified variant: datum against aversive-affect primacy.
- **gaba-restraint-of-movement-programs**
  - PMID:2904116 1986 T3 INFERRED: **FOUND** — opioid-challenge responsiveness: relief via a non-GABAergic route a restraint-only model does not predict.
- **iron-modulated-dopaminergic-reserve**
  - PMID:2567492 Burke 1989 T3 OBS: **FOUND** — tardive akathisia explicitly distinguished from RLS on three clinical points: datum against iron/RLS continuity.
  - PMID:13685365 Ayd 1961 T4 OBS: **FOUND** — 3,775-patient survey, 21.2% akathisia, no age/sex predisposition: negative result against a strong constitutional-reserve moderator.
- **lesion-analog-mesocortical-denervation**
  - PMID:6103814 Clow 1980 T4 OBS: **FOUND** — rodent dopamine function normalizes within months of withdrawal after a full year of neuroleptics: datum against the functional→structural conversion step (the model concedes this in `weakest_link`; datum-bearing tension per pre-registered rule ⇒ FOUND).
- **mesocortical-dopamine-urge-disinhibition**
  - PMID:2567492 Burke 1989 T3 OBS: **FOUND** — depleters improve tardive akathisia (reserpine 87%, tetrabenazine 58%) and L-dopa aggravates 8/10: pharmacology opposite to an urge-disinhibition (hypofrontal) reading.
  - PMID:1968470 Fleischhacker 1990 T1 OBS: **FOUND** — controlled null against acute-cohort biperiden-reversal observations.
- **muscarinic-striatal-amplifier-state-gating**
  - PMID:1968470 Fleischhacker 1990 T4 OBS: **FOUND** — no demonstrated anticholinergic effect with propranolol/benzodiazepine benefit: direct attack on the amplifier's muscarinic lever.
  - PMID:2567492 Burke 1989 T3 OBS (DD): **FOUND** — of 10 anticholinergic-treated tardive patients, 3 worsened, 1 improved, rest unchanged.
- **nmda-corticostriatal-gain-control**
  - PMID:1968470 Fleischhacker 1990 T1 INFERRED: **FOUND** — no consistently demonstrated efficacy for any agent, including the anticholinergic route the gain-control account leans on.
  - PMID:2567492 Burke 1989 T3 OBS (DD): **FOUND** — 8/9 symptomatic tardive patients most comfortable lying down vs acute standing-relief: posture dependence dissociates from the model's acute gate dynamics.
- **noradrenergic-arousal-gating**
  - PMID:2567492 Burke 1989 T3 OBS (DD): **FOUND** — propranolol, clonidine, phenoxybenzamine all without benefit in tardive series while dose decrease worsened: against noradrenergic-reduction as the operative variable.
  - PMID:2864445 Ball 1985 T4 OBS: **FOUND** — the propranolol remission series was uncontrolled and acute akathisia improves with dose reduction: attribution confound named with its datum.
- **opioid-buffer-failure**
  - PMID:2567492 Burke 1989 T3 OBS (DD): **FOUND** — opioid responses short-lived, methadone 0/1, no patient continued opiates: against a tonic endogenous-buffer load-bearing claim.
  - PMID:5065530 1972 T4 OBS: **FOUND** — morphine produces catalepsy linked to striatal dopamine metabolism: opioid agonism generating hypokinetic states, opposite direction to buffer-relief.
- **sensorimotor-striatal-gate-instability**
  - PMID:2864031 Barnes & Braude 1985 T4 OBS: **FOUND** — continuous restless movement without subjective restlessness plus frequent TD coexistence: dissociation a gate-instability story must absorb.
- **serotonergic-dopaminergic-gain-shift**
  - PMID:626903 Tassin 1978 T4 OBS: **FOUND** — post-VTA-lesion hyperactivity correlates with fronto-cortical dopamine destruction, not 5-HT level: serotonergic dissociation datum.
  - PMID:6142657 Lipinski 1984 T3 OBS: **FOUND** — propranolol relieves with no established serotonergic or dopaminergic action: the gain-shift's 5-HT lever is bypassed.
- **stereotypy-striatal-program-release**
  - PMID:234073 Van Putten 1975 T4 OBS: **FOUND** — akathisia "refers … to a subjective need or desire to move", not a movement pattern: the classical definition against a motor-program account.
- **supersensitivity-adaptation-timecourse**
  - PMID:2567492 Burke 1989 T3 OBS (DD): **FOUND** — persistence mean 2.7y (0.3–7) after discontinuation while rodent receptor-binding changes reverse far faster: timecourse mismatch datum.
  - PMID:12363115 Kane 2002 T2 OBS: **FOUND** — akathisia arises under a D2 partial agonist at rates above placebo: against blockade-supersensitivity as the required trigger.
- **temporal-gradient-threshold-kinetics**
  - PMID:2567492 Burke 1989 T3 OBS (DD): **FOUND** — syndrome persists with the exposure variable fully removed: against a threshold maintained by ongoing exposure kinetics.

### 3.2 Main arm (41 edges, 7 models)

- **accumbens-core-shell-mismatch** (6/6 FOUND)
  - PMID:17805218 (DD, TENSION-carried label): **FOUND** — loose-D2 binders producing akathisia: datum against D2-hypofunction-as-sufficient-cause (tension carried per §7 conflict preservation).
  - PMID:17502777: **FOUND** — double-blind IM biperiden benefit in acute akathisia: datum against the strict Gate-1 non-response reading.
  - PMID:2567492 (TENSION-carried): **FOUND** — depleters improve tardive akathisia (87%/58%) while D2 blockade triggers acute: datum a hypodopaminergia story must reconcile.
  - PMID:1534178 Farde 1992: **FOUND** — selective D1 blockade induces akathisia at 45–59% D1 occupancy with D2 unblocked: the model's stated trigger requirement is not necessary.
  - PMID:9748542 Ohashi 1998: **FOUND** — propranolol attenuates haloperidol-induced Fos in cingulate/piriform/parietal cortex but NOT in nucleus accumbens: the model's named substrate is not where the β-blocker acts in this paradigm.
  - PMID:38451521 2024 NMA: **FOUND** — propranolol fails the sensitivity analysis while non-noradrenergic agents stay significant: datum against shell-β-overdrive as the treatment-relevant variable.
- **dopamine-error-inverted-u** (7/7 FOUND): PMID:38451521 ×2 (biperiden NMA-significant — cholinergic auxiliary required; supported acute-treatment set contains no dopaminergic drug) **FOUND** ×2; PMID:16476934 (tetrabenazine induces akathisia dose-relatedly) **FOUND**; PMID:2567492 ×2 (years-long persistence vs reversible-inverted-U; depleter "push E toward optimum" vs limited improvement in the same cited data) **FOUND** ×2; PMID:37537284 (no non-monotonic dose–response; early-plateau OR data) **FOUND**; PMID:32246399 (intrinsic-activity ranking internally contradictory: brexpiprazole < aripiprazole akathisia rates) **FOUND**.
- **indirect-pathway-msn-imbalance** (5/5 FOUND): PMID:17187000 ×2 (FDG-PET shows REDUCED thalamus/cerebellum metabolism in acute akathisia, recovering after discontinuation; the G2 readout rests on one incidental olanzapine case with no controls) **FOUND** ×2; PMID:37075639 (sertindole/quetiapine negligible akathisia across doses while effective) **FOUND**; DOI:10.1016/j.jphs.2022.10.006 (DD; the model's tardive substrate shows an ACTIVITY change, not structural loss, per its own source) **FOUND**; PMID:38451521 (DD; clonazepam — the most direct MSN-dampening route — is not NMA-significant) **FOUND**.
- **noradrenergic-interoceptive-gain** (5/5 FOUND): PMID:29796037 (B6 equals propranolol in a 3-arm double-blind trial — non-adrenergic parity) **FOUND**; PMID:38451521 (propranolol fails NMA sensitivity; B6/mirtazapine/biperiden/trazodone significant) **FOUND**; PMID:2884889 (DD; sotalol failed inside the same series that validated betaxolol) **FOUND**; PMID:38869177 (2026 NMA: β-blocker class effect smallest of the significant classes) **FOUND**; PMID:38451521 (biperiden, no adrenergic action, outranks propranolol) **FOUND**.
- **sensorimotor-prediction-mismatch** (6/6 FOUND): PMID:34566725 ×2 (DD; propranolol no improvement over 8 months in the chronic case; the human SPECT half is a single uncontrolled case with active depression confound) **FOUND** ×2; PMID:38451521 ×2 (clonazepam not significant; oral biperiden ranks 2nd — no muscarinic-free comparator accounts for it) **FOUND** ×2; PMID:9748542 (DD; vehicle injection alone increased Fos in two of the model's own regions — internal-control problem) **FOUND**; PMID:1534178 (D1-only blockade induces akathisia: trigger class outside the model's named perturbation variables) **FOUND**.
- **serotonergic-5ht2a-overdrive** (6/6 FOUND): PMID:38451521 ×2 (DD ×1; every 5-HT2A signal comes from pharmacologically dirty drugs; top treatment evidence not ordered by serotonergic action) **FOUND** ×2; PMID:11607047 (mirtazapine increases extracellular serotonin yet treats akathisia) **FOUND**; PMID:23728612 (at the efficacious dose the only selectively measured target is H1, 80–90% occupancy) **FOUND**; PMID:1534178 (D1-only blockade passes through neither the 5-HT-excess route nor 5-HT2A) **FOUND**; PMID:2549018 (DD; fluoxetine-induced syndrome relieved by propranolol and dose reduction — non-serotonergic relief) **FOUND**.
- **striatal-iron-d2-coupling** (6/6 FOUND): PMID:32444336 (DD; ferritin significant only fixed-effect, no moderator/mediator) **FOUND**; PMID:7559375 (neuroleptics promote iron DEPOSITION in basal ganglia; excess linked to movement disorder: direction opposite to the deficiency arm) **FOUND**; PMID:1534178 ×2 (D1 and D2 blockade induce akathisia in iron-unselected healthy subjects — syndrome inducible with no iron dysregulation present or screened) **FOUND** ×2; PMID:10762522 (DD; in RLS, CSF ferritin/transferrin abnormal even where the model treats the proxy as substrate-linked) **FOUND**; PMID:42349828 (DD; 2026 T1 pools dopaminergic/serotonergic/metabolic variants into one OR — not attributable to the model's pathway) **FOUND**.

## 4. Findings (what the audit establishes)

1. **Both arms pass the datum test.** All 71 grounded contradiction edges cite specific,
   direction-carrying data from resolvable sources; none is a pure hedge (A2) or a source-less
   inference (A3). The main arm's are the sharpest (aimed at load-bearing claims with named
   confounders and internal controls); the blind arm's are datum-bearing but generic-in-pool.
2. **The asymmetry the brief targets is real but quantitative, not authenticity-level.** Mean
   grounded contradicts: blind 1.67 vs main 5.86 (3.5×, far beyond the 1.5× guard). Blind
   coverage rests on 13 sources with 19/30 edges from three; blind generators drew self- and
   cross-model refutations from one small corpus (blind index: 41 entries; Clow PMID:6103814
   claimed by 15 blind models overall). That is a generation template signature — confirmed.
3. **Provenance caveat (both arms, disclosed):** every contradiction edge in this repository was
   authored by the same session that authored its model — self-refutation by construction.
   The datum test is the strongest standard the corpus supports; a genuinely independent red
   team exists nowhere in runs 1–2. Run 3's adversarial pass (Step 2) is an external-literature
   Pass C against the blind arm under a fixed protocol, but it is still executed inside the
   knowing project — the report says so.
4. **Dual-duty is high in both arms** (9/30 blind; 17/41 main): for those edges the model was
   already transacting with the source on the support side, i.e. the tension was visible to its
   own author and carried both ways per EPISTEMICS §7. Datum-bearing ⇒ FOUND, but the report
   presents this count beside the verdicts.
5. **Consequence for Step 2 (pre-registered):** no AUTHORED targets ⇒ nothing is removed or
   replaced; the pass is additive with symmetric effort, and the arm-level contradiction
   asymmetry is closed by adding genuine pre-2011 edges, not by trimming the main arm.
