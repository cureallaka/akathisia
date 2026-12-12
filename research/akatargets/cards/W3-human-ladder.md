# W3 — HUMAN LOW-BURDEN MEASUREMENT LADDER (patient-community, observation-only)

**Task W3 · sprint 3 · session akatargets · 2026-11-28 · inputs: `02-hierarchy-v2.md`, `00-context-and-brief.md`, `cards/P1a-state-model.md`, `cards/P1b-direction-matrix.md`, `cards/G1-pimavanserin-protocol.md`, corpus extraction (`<hash>_extraction.md`).**
**Purpose:** the cheapest within-person measurement protocol a patient community could actually run — **no drug changes, observation only** — that tests the direction predictions the Tier-1C axes make on the corpus's own phenomenology (windows-and-waves, evening peak, terror/dysphoria, autonomic broadcast, unrelievable urge, insomnia; 00 §2c). Design decisions are asserted here; every NEW factual claim is verified in §9. This card is not a treatment protocol and never advises any medication action (§6).

---

## 0. Position in the program

The hierarchy's experiment ladder (02 §7) is rodent-heavy (Gate-0 → G5 → G2 → G4 → G3) plus one human RCT (G1) in an antipsychotic-treated schizophrenia-spectrum population — which explicitly does **not** test the corpus cohort (02 §8.9). W3 adds the missing rung: a within-person, patient-run, zero-intervention measurement layer that (a) generates the human dissociation data the direction matrix needs on the population where the S4 amplifier layer is behaviorally strongest (P1a State 4 = human-rich/animal-poor), (b) timestamps the corpus's informal caffeine/stress/sleep practice into a direction test, and (c) converts anecdote-grade treatment reports into adjudication-grade structured cases. It is the human analogue of Gate-0's AIW-index: within-person, pre-registered thresholds, **measurement without manipulation** (Teicher-criterion logic: activation-without-ambulation becomes *urge-without-ambulation* at the within-person level).

**Population:** the corpus cohort itself — severe, persistent, withdrawal-SNRI/benzo-triggered akathisia with poly-drug stacking exposure history (00 §2c), self-anchored to subtype by exposure timeline (§1.3). Subtype × region × direction discipline: subtype is self-reportable (timeline-anchored); **region is not measurable in humans here** — W3 dissociates at the AXIS level (generator / amplifier / persistence), never claims region attribution (honest limit, §7).

---

## 1. Design skeleton (the cheapest within-person protocol)

**Design class:** single-person intensive longitudinal time series (community-pooled n-of-1; method anchor: Gabler 2011 systematic review — n-of-1 designs, individual treatment effects, aggregation logic, PMID 21478771 — NEW-verified, §9.5).

**1.1 Duration:** 12 weeks continuous (minimum 8), **guaranteeing ≥2 waves**: a *wave* is pre-registered as urge ≥ +1 SD from personal 14-day baseline for ≥3 consecutive days (onset → peak → recovery); a *window* is the inter-wave steady state. Participants with only 1 wave contribute window-level data only (flagged, no wave-contrast claims).

**1.2 Two daily windows** (anchored, not invented — Poyurovsky 2000 verified the daytime windows that discriminate neuroleptic-induced akathisia: 11:30–14:15 and 18:00–21:00, with NO nocturnal difference, PMID 10793319, program-verified in G1 §13.2):
- **W1 midday 12:00–14:00** — inside the first discriminating window; low-evening-confound reference.
- **W2 evening 18:00–21:00** — the corpus's peak period, exactly Poyurovsky's second window.

Each window = one survey, **≤5 minutes total** (burden cap, §6). Missed prompts may be completed ≤24 h late with a retrospective flag (bias-prone, analyzed separately).

**1.3 Per-window subjective battery (5 items, 0–10 each, anchored to corpus language):**
1. **L1 Urge intensity** — "…" (corpus: movement gives seconds of escape).
2. **L2 Terror/dysphoria** — two 0–10 items (terror; dysphoria/misery), kept separate from anxiety language.
3. **L3b Reported autonomic broadcast** — adrenaline dump / racing-heart sensation / sweats, plus the **burning-"…" skin sub-item** (corpus n=653, 662; the interoceptive sub-layer).
4. **Relief constant** — seconds of relief per movement episode (one number; the Teicher-criterion human analogue).
5. **Context covariates** — caffeine servings + times today, perceived stress (0–10), any medication/supplement event (expected: none — but log any change, it conditions the whole case file), self-label window/wave/neither (flagged bias-prone; objective definitions override, §2).

**1.4 Passive objective streams (no daily effort):**
- **Heart rate via wearable (PPG)** — continuous day+night; window-mean HR, HR-elevation events. Validity anchor: consumer PPG HR agreement with ECG is good but device- and condition-variable (rc 0.67–0.94 during exercise; chest strap best — Gillinov 2017, PMID 28709155 — NEW-verified, §9.3). Mitigation: same device throughout, within-person trend analysis only, never clinical telemetry (§6).
- **Sleep** — from the same wearable: duration, efficiency, wake-after-sleep-onset. Validity anchor: wearable sleep technology performs research-grade sleep estimation with known device-specific limits and needs standardized handling (de Zambotti 2019, PMID 30789439 — NEW-verified, §9.4).
- **Objective movement — wrist AND ankle actigraphy.** Wrist = the wearable itself (window motor-activity counts). Ankle = optional second identical low-cost band worn at the ankle during waking + sleep (cost ≈ $30–60). Rationale: the program's human-translatable rodent anchor is **ankle** rest-activity fragmentation without increased locomotor distance (Gardos/Teicher 1992, PMID 1348369; Janno 2008 actometric discrimination of neuroleptic-induced akathisia, PMID 18419829 — both program-verified in G3 §1.4-7); the corpus's pacing is leg-dominant, so ankle placement captures the target behavior wrist placement misses.

**1.5 Derived within-person composites:** personal 14-day baseline z-scores per layer; **UWA-index** (urge z high while window actigraphy z not proportionally high — the human activation-without-ambulation analogue); evening ratio (W2/W1 per layer); lagged cross-correlations (§3).

**1.6 Cost:** one consumer wearable (most participants already own), optional second band, free forms. Marginal cost ≈ **$0–60/person** — the cheapest instrument in the program's ladder (cheaper than G5's rodent study; 02 §7).

---

## 2. The dissociation battery — what "dissociation" means here

Layers: **L1** urge · **L2** terror/dysphoria · **L3a** objective autonomic (PPG HR) · **L3b** reported autonomic broadcast (+ lava-skin sub-item) · **L4** objective movement (wrist/ankle counts, relief constant) · **L5** sleep.

**Pre-registered dissociation test (per person):** cross-correlate layer pairs at lags −2…+2 days within the daily series; dissociation = the L1↔L3a correlation differs from the L2↔L3a correlation (bootstrap CI on the Fisher-z difference), or one layer tracks a covariate (§4) while the other does not. **Pre-registered co-movement null:** if all layer pairs co-move at |r| ≥ 0.7 at all lags, report *no dissociation signal* — itself an honest datum (the axes may not be behaviorally dissociable in this cohort; §8). Windows-and-waves structure is tested by: wave count, wave duration, autocorrelation half-life of L1, and evening-ratio stability between windows and waves.

---

## 3. Direction predictions per Tier-1C axis (the core adjudication table)

Each row states: the axis's mechanism (program-registered), the dissociation signature that would SUPPORT it as the operative lever on this cohort, and the signature that would FALSIFY it. These are pre-registered hypotheses, not verified facts; the task's framing examples (shell amplifier ↔ terror; 5-HT2A-ChI ↔ evening dynamics) are carried as the row anchors.

| Axis (Tier-1C slot) | Mechanism (program) | SUPPORTING dissociation signature | FALSIFYING signature |
|---|---|---|---|
| **T1-1 · 5-HT2A-ChI generator lever** (↓5-HT2A; ChI SK-AHP suppression + layer-V corticostriatal facilitation — T1-1 one-liner, 02 §3) | Striatal ChIs + corticostriatal 5-HT2A drive = the generator's cholinergic-5HT arm | **Urge co-moves with evening cholinergic-5HT dynamics**: W2/W1 ratio elevated for L1 disproportionately to L3a/L3b; sleep-loss → next-day L1 ↑ without autonomic change; 5-HT2A-active agent reports (mirtazapine 15, trazodone) = urge-layer preferential benefit (§5) | L1 flat across days/circadian structure while L2/L3 track everything |
| **T1-2 · α1B–Gq shell amplifier** (S4; postsynaptic α1-Gq in shell/BNST/amygdala; A2/NTS NE; LC-faucet falsified — P1a §4) | Amplifier gain on aversive + autonomic components, not the urge generator | **Autonomic broadcast leads or co-moves with terror but dissociates from urge**: L3a↔L2 tight at lag 0/−1; L3a↔L1 near zero; propranolol reports show HR↓ with terror/urge unchanged (corpus failure pattern becomes positive attribution data, §5) | L3a↔L1 tight (urge is β/α1-effector-carried); or L2 and L1 never dissociate |
| **T1-3 · GRK6/ARRB2 persistence** (desensitization-restoration; anti-supersensitivity anchors — T1-3, 02 §3) | Plasticity-maintained state; slow dynamics | **Slow/hysteretic dynamics**: wave autocorrelation half-life days-to-weeks; caffeine/stress/sleep-debt effects outlast their PK by ≥1 day (challenge hysteresis); benefits that outlast exposure (short-course B6 pattern) = persistence-layer signature | All dynamics same-day, no hysteresis, windows-and-waves absent (steady state) |
| **T1-4 · D2–GluN2B interface (tool-first)** (mThal-input-specific, mvNAc D2-MSNs; aversive-learning load-bearing — T1-4, 02 §3) | Generator-axis adjudication target; human reach is thinnest | **Event-locked coupling + stable relief constant**: L1 waves entered/troughed by aversive-salience events rather than circadian time; relief-constant (§1.3) stable across waves | **Role = the structured null-comparison arm**: L1 variation fully explained by L2/L3a/L5 covariates or by slow persistence dynamics — i.e., no event-locked residual. (Honest status: this signature is a residual-category inference, weakest of the five; say so in analysis, §7) |
| **T1-5 · nNOS–CAPON amplifier-affective** (NO gain on aversive interoception; mPFC/vHipp/shell; NOT the motor urge — T1-5, 02 §3) | Chronic-stress-like plasticity on the aversive interoceptive component | **Terror + lava-skin co-move and lag stress by days** (plasticity-like), evening-weighted, dissociated from beat-to-beat HR; L3b(lava) ↔ L2 tight, L3a(loose) | Lava-skin/terror track HR beat-for-beat (pure effector-level autonomic) or track L1 exclusively |

**Subtype annotation discipline:** every within-person series is self-anchored acute/tardive/withdrawal by exposure timeline (onset ≤3 mo after trigger = acute; ≥3 mo persistent = tardive-analog; emergence after cessation = withdrawal-emergent — the corpus cohort is overwhelmingly the latter, 00 §2c). Direction predictions above are the withdrawal-cohort instantiation; acute/tardive participants (if recruited from antipsychotic-exposed communities) test the same signatures per subtype — the F3 test at the measurement level (does the dissociation profile survive across subtypes, or is it subtype-specific?).

---

## 4. Caffeine / stress / sleep-sensitivity mapping — the corpus's informal practice, formalized as a direction test

**4.1 What the corpus already does.** Multi-year coffee abstinence is an established self-management practice (extraction n=291: "…"); stress is universally described as wave-precipitating; sleep loss is a daily battle (00 §2c: insomnia, evening/night peak; extraction n=479 "…"). The community has been running an uncontrolled, unrecorded sensitivity map for years. W3 does not initiate anything — **it timestamps and layer-resolves what is already happening.**

**4.2 Rules (binding):** naturalistic covariation ONLY. No deliberate caffeine challenge, no sleep restriction, no stressor induction, no drug changes of any kind (§6). Caffeine days and abstinence days are compared *as they occur*.

**4.3 Pharmacology anchor (NEW-verified, §9.1–9.2):** caffeine is the classic non-selective adenosine receptor antagonist at dietary exposure (the core claim of Fredholm 1999, PMID 10049999), with linear pharmacokinetics and an elimination rate constant 0.098–0.163 h⁻¹ at 50–750 mg oral (Newton 1981, PMID 7333346) ⇒ **plasma half-life ≈ 4.3–7.1 h** in healthy adults — so morning caffeine effects on the W2 evening window are pharmacodynamically live, and evening caffeine effects cross midnight. Lag-structure prediction: caffeine→same-day evening layers; sleep→next-day layers; stress→same- or next-day by axis.

**4.4 Pre-registered prediction grid (the direction test).** The *same* physiological perturbation is read through all layers; the differential pattern — not any single correlation — is the adjudicator:

| Perturbation | Generator-dominant profile (T1-1) | Amplifier-dominant profile (T1-2/T1-5) | Persistence-dominant profile (T1-3) |
|---|---|---|---|
| **Caffeine day** (vs abstinence day) | L1 ↑ (evening), L2/L3b relatively flat — or L1 unchanged if the acute-A2A-compatable lever is not engaged; the key test is whether **urge** moves with the adenosine lever at all | L3a/L3b ↑ (peripheral HR/sweat reliably rises in everyone); L1 flat ⇒ autonomic broadcast is effector-level, not the generator | L1/L2 ↑ with ≥1-day hysteresis; caffeine clusters → wave initiation |
| **Stress day** (stress 0–10) | L1 ↑ next-day (corticostriatal drive) | L2/L3 ↑ same-day; L1 co-moves weakly | stress clusters → wave onset at multi-day lag |
| **Poor sleep night** (efficiency tertile) | L1 ↑ next day, L3a unchanged | L2/L3 ↑ next day with L1 flat | bidirectional loop: symptoms → worse sleep → symptoms (LC-NE–sleep feedback, P1a axis 3) |

Interpretation discipline: a single person's pattern is a hypothesis-grade observation; the community-pooled matrix (§7) is the adjudication unit. If caffeine moves L3a/L3b in every person but moves L1 in nobody, the "…" reading is dead in this cohort — that is exactly the class of dissociation the direction matrix needs and no drug trial will ever provide for free.

---

## 5. Structured community treatment reports — minimal case format for direction-matrix adjudication

**5.1 Why.** The corpus's treatment signals are direction-relevant but anecdote-grade: propranolol "…" (n=231/258/342/358/372/386/442); mirtazapine 45–90 mg failures confounded by **simultaneous Cymbalta cessation** (n=592–603 — the corpus's biggest confound is co-timed medication changes); "…" (n=661); cyproheptadine = corpus-unknown; B6 = informal interest (n=529). A structured form converts these into the layer-resolved, dose-resolved, confound-flagged records the direction matrix can consume.

**5.2 Format anchor (NEW-verified, §9.6):** CARE case-report guidelines (Gagnier 2013, PMID 24078847) — a 13-item consensus checklist (patient info, clinical findings, **timeline**, **therapeutic interventions**, **follow-up and outcomes**, patient perspective, informed consent). W3 adapts it to a **12-field community "CARE-lite" form** (fits one phone screen; ≤10 min):

| # | Field | Content |
|---|---|---|
| 1 | Trigger exposure | Agent, class, dose, duration; onset latency of akathisia |
| 2 | Subtype anchor | Acute (≤3 mo) / tardive-analog (≥3 mo) / withdrawal-emergent; still-on vs off trigger |
| 3 | Intervention under report | Agent, **exact dose** (15 vs 45–90 mg!), route, duration, concurrent meds (the poly-stack) |
| 4 | Concurrent-change field | ANY other medication/supplement change in ±14 days (mandatory — kills the n=592-class confound) |
| 5 | Layer-resolved outcome (day 7 and day 30) | urge / terror / autonomic(+lava) / sleep / movement, each 0–10 before→after |
| 6 | Sedation anchor | Sedation yes/no + timing relative to benefit (mandatory for attribution) |
| 7 | Latency | Hours/days from first dose to first layer change |
| 8 | Dose dependence | Response at each dose level tried |
| 9 | Off-transition | What happened on stopping (paradoxical-induction check) |
| 10 | Wave context | Reported during window or wave (self-label; bias flag — §2 objective definitions preferred) |
| 11 | Objective layer if available | Wearable HR/actigraphy around the report (retrospective sync permitted) |
| 12 | Provenance | Source post id, date, verifier initials |

**5.3 Adjudication map — which matrix cell each family resolves:**

| Report family | Direction-matrix row | Layer profile that adjudicates |
|---|---|---|
| **Propranolol** (failures n=231/258/342/358/372/386/442) | Row 20 (β/Gs effector; direction-clean, comparator-only) | **HR↓ + terror/urge unchanged** = β not in the operative loop → amplifier attribution shifts to α1-Gq/NO (strengthens T1-2/T1-5 rows). HR↓ + terror↓ + urge flat = β carries the autonomic layer only. Urge↓ = β in the urge loop (unexpected; falsifies amplifier-only reading). Negative reports are collected with equal weight — they are the attribution data. |
| **Mirtazapine 15 vs 45–90 mg** (row 22 / blacklist #15 dose-conflict) | 5-HT2A(/2C) at ≤15 mg; 45–90 = H1/sedation regime | 15 mg **urge-layer** benefit with sedation anchor controlled = 5-HT2A-arm signal (the G1 kill-1 corollary testable outside the RCT). Benefit only at 45–90 = sleep-only (H1 carryover). Worsening at any dose = paradoxical-induction flag (Gulsun 2008 class; label ADR; bundle MD-ledger 10 cases PMID 33163376 — program-registered). |
| **Cyproheptadine** (corpus-unknown; RCT ARR 0.52 NNT≈2 — program-registered; blacklist #32 F1) | 5-HT2A direction-carrier only | Sedation anchor is decisive: benefit **without** sedation = 5-HT2A direction signal (never Tier-1-promoting — F1 polyvalency stands); benefit with sedation = unattributable. |
| **B6** (row 28 borderline; mechanism-unmapped; PLP did not predict response — PMID 11532741, program-registered) | Empirical symptom-down, nothing to conflict | Layer-resolved response profile (urge vs terror vs lava vs sleep) + optional PLP/prolactin values from existing labs = the cheapest mechanism-localization probe in the program (echoes the 02 §4a promotion gate). **The form records past reports only; it never recommends dosing** (short-course-only neuropathy caveat stands). |

**5.4 Method note:** per-person single-agent, layer-resolved reports are the community-scale analogue of the n-of-1 design's treatment-decision aggregation (Gabler 2011: 108 n-of-1 trials, 2154 participants, individual-effects reporting as the aggregation bottleneck — PMID 21478771) — pooled across participants, they meta-analyze into direction-matrix evidence.

---

## 6. Ethics and burden notes (binding)

1. **No provocation.** No deliberate caffeine challenge, no sleep manipulation, no stressor induction, no symptom-provocation of any kind. §4 compares naturally occurring days; nothing is initiated.
2. **No drug changes; no re-exposure recommendations.** The ladder measures; it never advises. It explicitly does NOT recommend reinstating, increasing, or tapering the causative drug — the corpus documents the hazard graphically (accidental re-taper spirals, n=587/603; "fast taper" lava-skin reports n=645/653). Reports of past re-exposure are recorded only as events already experienced (field 9's off-transition), never solicited.
3. **Crisis safety.** The corpus's suffering includes suicidal distress (00 §2c; n=489, n=310). Mandatory escalation: terror/dysphoria item ≥9 twice consecutively, or any self-harm mention → automatic crisis-resource prompt (988/warm-lines/local equivalent) at the next survey load; the protocol is never a substitute for care.
4. **Burden caps.** ≤5 min/day subjective (two ≤2.5-min windows); passive wearable auto-sync; catch-up ≤24 h with retrospective flag; ankle band optional, never required.
5. **Privacy/data minimization.** Pseudonymized community register; participant-owned raw data, deletable anytime; no location data; HR + counts + self-report only; no diagnosis claims (actometric pattern ≠ clinical assessment — Janno 2008 anchors discrimination, not diagnosis).
6. **Expectancy honesty.** Measurement-only framing, no therapeutic promise; the self-label field is flagged bias-prone; negative treatment reports are as valuable as positive ones (§5.3); community moderators trained on the confound list (co-timed changes, wave-context, sedation).
7. **Device honesty.** PPG HR is within-person trend instrumentation, not medical telemetry (Gillinov 2017: device-dependent rc 0.67–0.94; chest strap optional upgrade) — never used for individual medical decisions.

---

## 7. What W3 can and cannot adjudicate (honest limits)

- **Cannot:** promote/demote any Tier-1 slot (no intervention, no control); attribute region or cell type (human protocol — axis-level dissociation only); verify subtype by anything but exposure timeline; deliver wave-contrast power from a single person (the power is the pooled community matrix).
- **Can:** produce the first within-person dissociation matrix across urge/terror/autonomic/movement/sleep; timestamp the caffeine/stress/sleep map as a direction test; convert treatment anecdotes into CARE-lite adjudication records; pre-register wave definitions so windows-and-waves becomes a countable, analyzable structure; supply G1-independent evidence on the sedation-mediation question at the community level.
- **Analysis shape:** per-person layer×lag estimates → community-level pooling (random-intercept mixed models / meta-analysis of within-person effects); pre-registered dissociation thresholds (§2); negative results published in the register (§8's null is reportable).

## 8. Kill conditions for the ladder itself (pre-registered)

1. **Feasibility kill:** <30% of enrolled participants deliver ≥8 weeks with ≥2 waves → the battery exceeds community capacity; report and descale to wearable-only.
2. **Instrument kill:** wearable HR unusable for within-person trend (device churn/unverifiable firmware changes — the de Zambotti caveat) → drop L3a, keep L3b subjective.
3. **Dissociation null:** all layers co-move (|r| ≥ 0.7 all pairs, all lags) in ≥80% of completers → the three-axis behavioral dissociation is not achievable in this cohort at this resolution; report as a program-level negative (the hierarchy's axes would then be rodent/adjudicable but not human-behaviorally separable here).

## 9. Verification log (NEW claims introduced by this card — all verified this session)

1. **Fredholm BB, Bättig K, Holmén J, Nehlig A, Zvartau EE. "Actions of caffeine in the brain with special reference to factors that contribute to its widespread use." Pharmacol Rev 1999;51(1):83-133, PMID 10049999** — the caffeine/adenosine-antagonist pharmacology anchor for §4.3. *(Hygiene note: first PMID guess 10049996 resolved to Stitzel's "Fifty years of Pharmacological Reviews" — caught by E-utilities fetch; correct record is 10049999.)*
2. **Newton R, Broughton LJ, Lind MJ, Morrison PJ, Rogers HJ, Bradbrook ID. "Plasma and salivary pharmacokinetics of caffeine in man." Eur J Clin Pharmacol 1981;21(1):45-52, PMID 7333346** — linear caffeine PK; elimination rate constant 0.098–0.163 h⁻¹ across 50–750 mg oral ⇒ half-life ≈ 4.3–7.1 h (derived from the verified k values; abstract-verified numbers). Grounds §4.3's lag-structure prediction.
3. **Gillinov S, Etiwy M, Wang R, et al. "Variable Accuracy of Wearable Heart Rate Monitors during Aerobic Exercise." Med Sci Sports Exerc 2017;49(8):1697-1703, PMID 28709155** — PPG wrist HR vs ECG agreement rc 0.67–0.94, condition- and device-dependent; chest strap best. Grounds §1.4/§6.7 device honesty.
4. **de Zambotti M, Cellini N, Goldstone A, Colrain IM, Baker FC. "Wearable Sleep Technology in Clinical and Research Settings." Med Sci Sports Exerc 2019;51(7):1538-1557, PMID 30789439** — consumer wearables capture HR/HRV, activity, and sleep with device-specific validity limits and firmware-update caveats. Grounds §1.4 sleep stream and §8 kill 2.
5. **Gabler NB, Duan N, Vohra S, Kravitz RL. "N-of-1 trials in the medical literature: a systematic review." Med Care 2011;49(8):761-8, PMID 21478771** — 108 n-of-1 trials, 2154 participants; individual-effects reporting as the aggregation bottleneck. *(Hygiene note: journal is Medical Care, not JAMA as first assumed from memory — caught during verification.)* Grounds §1.1 design class and §5.4 aggregation logic.
6. **Gagnier JJ, Riley D, Altman DG, Moher D, Sox H, Kienle G; CARE Group. "The CARE guidelines: consensus-based clinical case reporting guideline development." Dtsch Arztebl Int 2013;110(37):603-8, PMID 24078847** — 13-item consensus case-report checklist (timeline, therapeutic interventions, follow-up/outcomes, patient perspective, informed consent). Grounds §5.2 CARE-lite adaptation.

Program facts reused as registered (no re-verification): BARS (PMID 2574607); Poyurovsky 2000 actigraphy windows 11:30–14:15 / 18:00–21:00, no nocturnal difference (PMID 10793319); Gardos/Teicher 1992 ankle actigraphy (PMID 1348369); Janno 2008 actometric discrimination (PMID 18419829); Teicher 1995 AIW criterion (PMID 8868211); class NMAs (5-HT2A −1.07; β-blockade −0.46; B6 −0.92/−0.99; mirtazapine-15 −1.20); cyproheptadine RCT ARR 0.52/NNT≈2; B6 PLP non-prediction (PMID 11532741); mirtazapine paradoxical/label ADR + bundle MD-ledger 10 cases (PMID 33163376); Sharp 2007 α1 upregulation (PMID 17448072); P1a State-4 layer mapping; corpus phenomenology and n-numbers (00 §2c + extraction n=291, 479, 529, 536, 587, 592–603, 603, 645, 653, 661, 662); Loonen–Stahl 2011; T1-1–T1-5 mechanism one-liners and filter audits (02 §3).

---

## 10. Summary (~200 words)

W3 specifies the cheapest human rung of the akathisia target-hierarchy ladder: a patient-community, observation-only, within-person protocol. Twelve weeks of two daily windows (midday + evening, anchored to Poyurovsky's discriminating actigraphy windows) sample five layers — urge, terror/dysphoria, autonomic broadcast (PPG heart rate), wrist+ankle actigraphy, sleep — spanning ≥2 pre-registered waves. Each Tier-1C axis gets a dissociation signature: 5-HT2A-ChI = urge co-moving with evening cholinergic-5HT dynamics; α1B-shell amplifier = autonomic leading/co-moving with terror while dissociating from urge; GRK6/ARRB2 persistence = hysteretic, multi-day dynamics; D2–GluN2B = event-locked coupling (the structured null-comparison arm); nNOS–CAPON = terror+lava-skin lagging stress by days. The corpus's informal caffeine/stress/sleep practice is formalized as a naturalistic direction test (never a challenge). A 12-field CARE-lite case form (CARE guidelines adapted; sedation anchor; concurrent-change field; dose fields) converts propranolol failures, mirtazapine 15-vs-45–90 responses, cyproheptadine unknowns and B6 reports into direction-matrix adjudication records. Ethics: no provocation, no drug changes, no re-exposure recommendations, crisis escalation, ≤5 min/day. Pre-registered feasibility, instrument, and dissociation-null kills. All NEW claims PubMed-verified (§9).

---

*Agent-Model: z-ai/glm-5.3-flash · Handoff: sprint-3 task W3 (human low-burden measurement ladder → cards/W3-human-ladder.md) — file write only, no commit.*
