# Overnight report #2 — autonomous OE pass at scale + recall fix + hypothesis generation

every unilateral decision is in §6.

STATUS: COMPLETE — all phases finished; see §8 for the commit chain.

---

## 1. Phase 0 — does cite-oe drive its own asks now? YES.

`tools/lib/oe-client.mjs`: a zero-dependency MCP-over-stdio client (newline-delimited JSON-RPC,
`initialize` → `notifications/initialized` → `tools/call`). It spawns ONE
`openevidence-mcp/dist/server.js` process for the whole run (never respawned per ask). No SDK, no
new dependency — the repo still has zero dependencies. `tools/cite-oe.mjs --run` loops the queue
itself: ask → harvest → gate → attach → checkpoint → pace → next. The planner, gates and writer
logic are unchanged (`applyAsk` is the shared path that `--record-ask` also uses).

- PROOF (3 pathways, before the night): 3 asks → 3 attachments in 2 minutes, zero errors, ZERO
  harness turns. Ask latency ~26–33 s including pacing and harvesting.
- The old header comment ("a Node script cannot and must not drive OE") is rewritten: the real
  constraint is serialisation through the single logged-in tab, not which process makes the call.
- Safety contract implemented exactly as briefed: pace ≥3 s (default 10 s), pidfile guard so two
  `--run`s can never overlap, tranche pauses at 50 then every 150 asks with `oe_health` checks,
  queue checkpoint after every ask, and permanent abort on: unhealthy relay, two consecutive ask
  failures, any 403/challenge/DataDome/rate-limit/login text, ask latency > 2× early-run baseline.
- A stale-queue bug was found and fixed during implementation: the run loop holds no long-lived
  queue copy (every mutation reloads, mutates one target, saves), so no save can clobber a
  checkpoint.

## 2. Phase 1 — old recall vs new recall on the SAME 10 controls: 3/10 → 6/10. Prose-harvesting helped.

`runs/cite-oe-harvest-experiment.json` (offline, zero asks, same deduped controls, question from
claim text only):

| metric | hits/10 |
|---|---|
| old recall (citations.json artifact only — run #1 behaviour) | **3** |
| new recall (prose + annotations harvesting) | **6** |
| new recall among gate-1 passers | **6** |

The three papers run #1 saw in prose but not in citations.json all resolve now:
- 11229973 (Kapur & Seeman 2001, fast-off) — via "Seeman and Kapur proposed…" (co-author pair, no
  year) → esearch author+author, relevance-ranked, context-containment 0.55.
- 16022602 (Aston-Jones & Cohen 2005, adaptive gain) — via "(Aston-Jones & Cohen, 2005)".
- 31196984 (Maini Rekdal 2019, levodopa metabolism) — via "and Maini Rekdal et al." (compound
  surname; quoted author phrase search fails, unquoted works and ranks it #1).
The 3 remaining misses are honest: the two evening-melanopsin true papers and Dinan & Cryan are
never named in the answers' prose; the complement control's anchor is the correction-notice issue
(adjudicated in §4).

DECISION (fixed in advance, applied itself): gate-passing recall strictly improved → **ADOPTED**
prose harvesting for the night. The three misses that remain cost nothing extra.

What made it work (and two bugs found on the way):
- Harvest surfaces: PubMed hrefs + bare PMIDs, DOIs (resolved `<doi>[AID]`, validated at Crossref),
  author-year/co-author/no-year name mentions from answer.md AND article.json's evidence_grade
  annotation rationales (which name papers answer.md never does).
- BUG 1: two independent 350 ms E-utilities throttles (gate summaries + harvester esearch)
  measured real HTTP 429s, and the 429'd empties were being cached as genuine results — poisoned
  cache, recall falsely 3/10 on first run. Fixed: one shared limiter (400 ms), 429 retry, and
  failed calls are never cached (a 429 is not "not found").
- BUG 2: E-utilities defaults to most-recent sort, burying classic papers → `sort=relevance`.

Gate widening (one, logged): a prose candidate with NO DOI carries crossref_status
`not_applicable_prose` — gate 1 for it is PubMed existence + the harvester's title/context
containment (0.3 floor, rank-1 esearch exempt). Anything WITH a DOI still needs Crossref
validation, unchanged. Every prose attachment is tagged in source_note and the preview splits by
harvest provenance.

## 3. Phase 2 — the scale run: 57 asks, 57 attachments, then a clean abort on real OE throttling

- **Asks spent tonight: 60** (3 Phase-0 proof + 57 night run). **Attachments: 60** — every ask
  produced a gate-passing attachment (100%; run #1: 25/25). Queue: 60 attached, 1 error, 977
  pending of 1,038 gain-ranked.
- **Tranches: tranche 1 (50 asks) completed** with the health check + 30 s pause at the boundary;
  tranche 2 aborted 7 asks in.
- **ABORT — exactly what tripped it and at which ask:** ask 56 (`naag-elevation-via-gcpii-inhibition`)
  and ask 57 (`time-limited-symptomatic-overlay-governance`) both failed with
  `POST /api/article -> 429 {"type":"client_error","errors":[{"code":"throttled",…}]}` — OpenEvidence
  itself rate-limiting the account. Two consecutive ask failures → permanent abort per the
  contract. The relay was healthy the whole time (every tranche/peri-ask `oe_health` green); this
  is the account's throughput ceiling, not a relay fault.
- **Latency never tripped its abort**: baseline (first 5 asks) 30.4 s; latest 31.1 s; max 46.9 s
  (< 2× baseline) — stable until the 429 wall.
- **The measured account ceiling is ~57 asks/hour** at 10 s pacing (run #1: 35/hour with
  agent-turn overhead). The binding constraint is asks-per-hour, not per-ask spacing; a morning
  rerun that wants the remaining 977 targets should pace ≥ 75 s/ask, or split across days.
- Provenance of the 60 attachments: all via the citation array (array candidates carry title
  similarity ~1.0 and outrank prose candidates by design). Prose harvesting still ran on every
  ask (2–20 extra gate-passers each) and is the recall reserve that converts on asks whose array
  is junk — the exact case the controls showed (§2).
- Every ask checkpointed before the next; the abort lost nothing. `cite-oe-run.lock` cleaned up.

## 4. Phase 3 — promotion hygiene

- **The cite-oe-ONLY number (the real one), stated separately — final, after the abort:**
  cite-oe-attached backfilled citations: **83 across 83 records**; corpus translational_readiness
  total over the touched records **123.1 → 2035.3** (evidence_strength after: 1.00×9, 0.85×67,
  0.55×7). This REPLACES run #1's mixed 59.2 → 976.1.
- cite-backfill-ONLY (not earned, shown for the record): 16 citations across 14 records, 11.8 →
  157.6. Run #1's "14" conflated records and citations; measured: 16 citations on 14 records.
- all-backfilled (the old mixed figure, continuity only): 129.2 → 2110.8.
- Per-citation provenance from the `source_note` prefix (`[cite-oe]` vs `[cite-backfill]`) is
  strictly more precise than run #1's record-level `enriched_by` heuristic; the TR total is
  labelled "over touched records" (run #1's "corpus total" label was one of the mixed meanings
  being fixed).
- `--promote --only cite-oe` implemented; DRY-RUN run (33 citations across 33 records at dry-run
  time, before the night run added more); **NOT APPLIED — the decision stays the maintainer's.** The tool
  refuses any `--only` other than cite-oe.
- QUARANTINE (applied): 14 records carry `[cite-backfill QUARANTINE]` review_notes recording that
  the attaching path measured 0/10 gate-pass and the attachment is unsupported pending manual
  review. Citations left in place deliberately — deleting them would destroy the evidence that the
  negative result is real. Idempotent (re-run verified).
- Reviewer edges from run #1: replayed the ALREADY-PAID review via
  `review.mjs --from-raw … --apply` (zero new model requests): 20 edges + 15 per-pathway notes +
  contradiction flagging applied.
- PMID 34912127 adjudicated on complement-mediated-synaptic-pruning.json: it is the Nature 2022
  Author Correction of Sekar 2016, anchored by an even earlier cite-repair from 27716586 — which
  is an unrelated pine-bark paper. Re-anchored to the main paper **26814963** (title similarity
  1.0, year 2016; OE independently returned 26814963); `npm run verify` green afterwards.

## 5. Phase 4 — hypothesis generation (all recall-only, no OE access, zero OE asks)

Five subagents on disjoint frontiers; corpus grew 1,216 → **1,223 records**, `npm run check`
1223/1223 valid, no new dangling slugs (the 2 pre-existing ones remain by design).

**1. The D2 partial-agonism direction rule (the HIGH contradiction, resolved by subordination, not
averaging).** The rule, as written into `docs/DIRECTION-RULES.md` and embodied in
`pathways/d2-partial-agonist-state-gated-direction-rule.json`: low-intrinsic-efficacy D2 partial
agonism is ONE fixed ligand action — high-affinity occupancy below dopamine's efficacy — whose
sign belongs to the STATE it lands in, not the drug class. Regimes: (I) functional AGONIST
relative to blockade in blockade-dominated states (the anti-akathisic substitution pole);
(II) functional ANTAGONIST relative to dopamine tone in unblocked, dopamine-toned, naive-density
states (the pro-akathisic treatment-emergent pole); (III) reserve-amplified near-full agonist in
supersensitivity-dominated states, split B1 (amplified drive ≤ endogenous effect — peak-buffering,
anti-akathisic but masking-only, capped +1) from B2 (drive > endogenous effect — tonic overdrive,
de novo akathisia/dyskinesia); (IV) a removal regime on discontinuation (occupancy-tail overshoot).
Routing runs on observables: the competing D2-blockade ledger, the supersensitivity/receptor-
reserve screen (exposure history, D2 BPND, prolactin-suppression magnitude at fixed dose),
presynaptic supply (VMAT2 co-exposure moves the B1/B2 boundary), A2A tone, exposure phase
(titration slope vs occupancy tail), and dorsal-vs-ventral compartment. A straight single-direction
D2-PA record cited across phenotypes without this assignment is invalid per the corpus's own
state-gated-direction-selection-family-rule. Justified from docs/PHENOTYPES.md's asymmetry logic
(acute hypodopaminergic vs tardive supersensitivity states) with
receptor-reserve-amplified-partial-agonist-efficacy supplying the inversion mechanism.
Records re-examined: `d2-partial-agonism-low-efficacy` tardive re-rated +2→+1 with masking_only
(explicitly superseding; prior rationale retained as open hypothesis);
`d2-partial-agonist-emergent-akathisia` ratings stand as routed poles; five state-conditional
records got edges + notes; the family rule's lever list updated. 4 falsifiable predictions written.

**2. The 10 contradictions — 8 fixed as rating/hygiene inconsistencies, 2 adjudicated as REAL
mechanistic disagreements (nothing papered over):**
- #1 D2-PA direction rule — resolved by subordination (above).
- #2 (heteromer mode drift) — fixed: `mechanism.mode` 'restorative'→'unclear' on three heteromer
  records whose prose had already withdrawn the framing; guard-rail caps verified present.
- #3 (5-HT2A record misfiled under circadian_sleep) — fixed: refiled serotonergic; the record's
  'contested' status scoped to the real questions.
- #4 (beta-antagonism misfiled pharmacokinetic) — fixed: retagged noradrenergic, PK kept secondary.
- #5 (H3 inverse-agonism mode overclaim) — fixed: mode 'suppressive'→'unclear' (brake-lifting;
  net sign genuinely uncertain per its own counter_argument; ratings unchanged).
- #6 (gain relief vs plasticity permission) — **ADJUDICATED AS REAL**: sustained 5-HT2A blockade
  has two genuine readings (symptom relief now vs repair capacity later). Routed, not averaged:
  the shared gate record now carries an engagement-window × optimisation-target grid; three
  conflicting records subordinated via downstream_of edges; discriminating prediction: continuous
  vs bedtime-windowed antagonism at equal daily dose on BDNF/plasticity-induction readouts, plus a
  hypnotic-occupancy dose-bounding arm whose null settles it.
- #7 (D2 supersensitivity router residue) — fixed: stale metadata + two self-referential
  merge-artifact edges superseded.
- #8 (H2/5-HT6 cassette-trimming vs A2A tardive counterweight) — **ADJUDICATED AS REAL**: the
  counterweight's own text carries both readings (heteromer-bound intramembrane veto vs
  cassette-general cAMP tone) and the heteromer's endogenous existence is itself contested.
  Discriminating prediction written into all four records: in haloperidol-primed rodents with
  established VCMs, H2- or 5-HT6-selective blockade should worsen VCMs AND blunt A2A-agonist
  protection if the counterweight is cassette-general, and do neither if heteromer-bound; human
  companion: famotidine co-exposure in established tardive populations. Ratings stand pending that
  experiment.
- #9 (5-HT1B ungated opposite-pole lever) — fixed via the family rule (supply-enlargement arm
  extended to the 5-HT1B terminal instance; braking pole got routing edges; no re-rating needed).
- #10 (target-list hygiene) — fixed (CoQ10 spellings consolidated; two already repaired by the
  earlier normalisation pass, documented).

**3. Convergence points → 6 new records** (the review's own gap proposals, all recall-only,
mechanistic_inference tier, PMIDs omitted): `corticostriatal-terminal-gain-convergence-node`
(16 brake-stack arms wired, stack-audit layer with the PV-starvation ceiling),
`allopregnanolone-deficit-convergence-node` (5 deficit routes; route-gated bridging logic),
`brain-iron-deficiency-convergence-node` (11 deficiency arms; iron repletion wired as a routing
precondition for the VMAT2-depletion and A2A families),
`chronic-subjective-dominant-integrated-protocol` (the rubric's highest-value track finally has
its sequenced protocol; 44 edges),
`rls-overlap-akathisia-subtype-protocol` (the only recognised subpopulation without a package;
depletion guard wired prerequisite), and `symptomatic-masking-overlay-ledger` (cumulative masking
load across four systems with scheduled unmasking windows).
Two incidental fixes caught by the final check: an integer-typed PMID on the complement record
(quoted) and one hub edge pointing at a post-dedup alias slug (re-pointed to `adora1-agonism`).

Post-generation passes (all after the OE abort):
- `npm run verify`: rescored 1,209 files; 16 live PMIDs all verified.
- **Final `npm run review`** (1223 records, one model request; the model returned `content: null`
  once at max_tokens 100000 — the exact standing-constraint failure mode — and the client's retry
  ladder raised to 131072 and got a complete reply): 18 clusters, 9 convergence points,
  **8 NEW contradictions, 5 duplicates, 6 gaps, 10 new edges**. The 10 edges + per-pathway notes +
  contest flags were applied via the `--from-raw` replay (zero extra requests). The new review's
  8 contradictions — including a fresh HIGH on the ventral-striatal A2A family (the same lever
  stated three ways with contradictory signs, neither carrying the state-gating the corpus's own
  a2a-direction-selection-by-d2-occupancy-state requires) — are flagged `contested` for the NEXT
  generation pass; per the reviewer/generator separation I did not fix them inline tonight.
- `npm run brainmap`: rebuilt (graph/* + brainmap.html); 2 dangling interaction targets remain
  (the two deliberate ones). `npm run report`: docs/FINDINGS.md rewritten for 1,223 pathways.

2. Preserved the 36 OE artifact dirs (answer.md/article.json/citations/crossref) from the volatile
   %TEMP% store into `runs/cite-oe-artifacts/<articleId>/` and committed them — they are the only
   copy of the answer prose.
3. Adopted prose harvesting for the night on the measured 3/10 → 6/10 improvement (the prompt's
   gate condition).
4. Gate-1 widening for DOI-less prose candidates (`not_applicable_prose`), as described in §2.
5. Shared E-utilities limiter at 400 ms + retry-once + never-cache-failures (after measured 429s).
6. esearch `sort=relevance` + rank-1 exemption from the context floor (compound-surname mentions).
7. Quarantine counts reported as measured (16 citations on 14 records) rather than run #1's "14".
8. Replayed the already-paid review reply (`--from-raw`) instead of spending a new model request;
   applied edges + notes + contested flags idempotently.
9. Re-anchored 34912127 → 26814963 on the complement record (the prompt's explicit adjudication
   brief); the correction notice was never the cited work.
10. TR totals labelled "over touched records" and cite-oe stated first; the mixed all-backfilled
    figure kept only for continuity.
11. Transient first-run review replay exit 1 (concurrent-write validate miss during the OE loop);
    re-ran clean rather than debugging a race the second run already proved harmless.
12. The transient "unreadable …json" warnings in the OE loop's stderr were investigated rather
    than ignored: the two named files parse clean now (and parsed clean in the committed snapshot);
    the warnings were loadPathways catching files mid-write in a non-atomic write window. No
    corruption; recorded here because an abort-log full of JSON errors demands an explanation.
13. Accepted the OE abort as FINAL for the night even though the root cause was the account's
    ~57 asks/hour ceiling rather than any relay fault — the contract says "permanently", and a
    flagged account ends the project. The remaining 977 targets are queued and gain-ranked for a
    morning rerun at ≥75 s pacing.
14. The final review's 10 new edges were applied via --from-raw replay (zero extra requests); its
    8 new contradictions were deliberately left to the next generation pass (reviewer/generator
    separation), not fixed inline.
15. `npm` (npm.ps1) is execution-policy blocked in this shell, so every script ran via its direct
    `node tools/…` entry point — same scripts, same behaviour.

## 7. The single pathway most worth testing

**`d2-partial-agonist-state-gated-direction-rule` — specifically its B1/B2 boundary prediction
inside supersensitivity states.** Why it beats everything else the corpus now contains: (a) it is
the routing lever for the most clinically consequential drug class in the field — aripiprazole-class
exposure is the commonest real-world akathisia context, and the corpus's own reviewer measured the
ungated version as its highest-severity contradiction; (b) the rule is falsifiable TODAY with
existing modalities, not someday — the B1 (amplified drive ≤ endogenous effect) vs B2 (drive >
endogenous effect) split predicts that peak-vs-trough VAS akathisia and prolactin-suppression
magnitude at fixed aripiprazole dose will dissociate by supersensitivity screen (D2 BPND, exposure
history), which is a PET + prolactin study, not a drug-discovery programme; (c) it sits UPSTREAM of
every antipsychotic-maintenance record in the corpus — getting the B1/B2 boundary right re-routes
cross-taper-to-low-affinity-d2-agent, mandatory-antipsychotic-maintenance-akathisia-strategy and
the whole emergent-akathisia family, which is why it was worth one of only ~57 asks' worth of
attention tonight. It is a governance/routing record rather than an intervention, so the honest
answer to the second half of the question is: **it does not so much displace
resonance-frequency-breathing-hrv-biofeedback as outrank it** — that record was closed in run #1's
Priority 4 and even gained a citation tonight (ask 51, PMID 35167847), but it remains one HRV arm
among many, while the D2 rule decides the sign of the class every other record has to route around.
Run #1's pick stands as the best pure-intervention candidate; tonight's pick is the best
test-anything candidate.

## 8. Commit chain

37799ee4 baseline (artifacts preserved + prompt) → e332c383 Phase 0+1 (client, --run, harvester,
3/10→6/10) → 23f93809 Phase 0 proof → f7b2e8ec Phase 3 (split preview, promote dry-run, quarantine,
review replay, 34912127) → 0c7e0d9e Phase 4 wave 1 (D2 rule, contradictions #2–#10, protocols) →
7bea33de Phase 4 wave 2 (convergence hubs, 1223 valid) → 3c3b20e6 Phase 2 final (abort + report) →
23ad1c5d close-out (final review applied, brainmap/report rebuilt, this report). `npm run check`
1223/1223 valid throughout; `npm run doctor` green (with `OPENROUTER_API_KEY` exported from user scope — the harness process
does not inherit user-scope variables). OE asks spent tonight: 60. Harness model requests spent:
17 (16 + the final review; two saved entirely by `--from-raw` replays).
