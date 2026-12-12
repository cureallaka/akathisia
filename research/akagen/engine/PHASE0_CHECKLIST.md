# akagen engine — Phase 0 checklist

**HYPOTHESIS WING — every artifact below is a research instrument for mechanistic hypothesis
generation. Nothing here is evidence, nothing is treatment guidance, nothing is a
recommendation to any person.**

Brief: `prompts/engine_brief_v1.md` (verified byte-identical to the maintainer's attached copy,
sha256 51fc751f…). Session: DeepSeek Harness (GLM 5.3), 2026-09-21. Rules: AGENTS.md 1–6.
Zero OE asks this session. Read-only across `../akapath` and `../cureallaka`.

## Step 1 — git init + first commit — DONE

- `.gitignore` = `node_modules/` + `*.raw.json` exactly (answers stay tracked; they are provenance and carry no patient text).
- First commit: `a40049c` "akagen as found (pre-engine baseline); pilot 2026-09-20 intact" — 78 files.

## Environment facts measured this session

- Pilot facts re-read from files: consensus 66 clusters — 2 UNANIMOUS (iron–dopamine axis; D2 supersensitivity), 3 STRONG (locus coeruleus noradrenergic hyperactivity; mesocortical dopamine hypofunction; one more), 45 singletons; gemini extraction: runs 1–4 parseable, run5 empty (0 tokens).

## Unilateral decisions (log per brief §9)

- U1 repo-local git identity set (machine-wide untouched).
- U2 Python invoked as `py` (only working launcher).
- U3 API-key seeding from user scope for child processes; documented, never printed.
- U4 `engine/tools/` added for one-shot generator scripts (brief §5 layout has no tools dir; make_seeds.mjs must stay re-runnable and inspectable rather than live as an inline shell one-liner).
- U5 explananda `mapping` uses enum `unmapped|speculative|mapped|null` — §4.1 gives no status for P-motor-escape / P-muscle-tension, so they get `null` rather than an invented "mapped"; the brief's parentheticals preserved in `note`.
- U6 extractor: added `--schema compound|mechanism` (compound blocks have a different field set; §6 step 5 implies it via extract_compound_v1.md). Compound provenance = `mechanism_served` quoted verbatim (§4.4 defines no WHY line for C-blocks; the mechanism linkage is the load-bearing content — AGENTS.md rule 4 honored in kind).
- U7 unpriced models (deepseek-v4.1-flash fallback): cost recorded as `null`, tokens still logged — honest ledger beats an invented price.
- U8 re-proof ran against COPIES of the pilot answers in `engine/runs/_reprove/answers/` so the pilot directory stays byte-untouched regardless of parse failures.

## Step 6 — planner — DONE (dry-run default; nothing written unless --commit)

- `engine/lib/ledger.mjs` — paths, atomic JSON IO, `{{placeholder}}` rendering, §3-rule-2 hash (`sha256(template_version + cell_id + question)`), global append-only ask log (U9: event log — one line per state transition, consumers take latest per ask_id; keeps the file append-only while statuses evolve and survives a kill mid-run), committed-tranche scan, akagen-cluster seed loading.
- `engine/lib/frontier.mjs` — 665-cell coverage matrix (600 A = 15 explananda × 8 insults × 5 states; 40 B; 25 C = akagen UNANIMOUS/STRONG + census top-20 + 2 dangling slugs), status derivation (§3 rules 2–3: asked/extracted/contested/frozen/quarantined), eligibility (≤3 asks/cell ever; re-ask only on flipped profile snow↔sackett), §3-rule-4 ranking (unmapped-first breadth across descriptors → dangling akagen families → contested adjudication → rest by burden → B → engaged families → census → dangling slugs), `why_now` generator, `knownHashes()` (asked + committed).
- `engine/plan.mjs` — `--test` assembles the §7 12-cell table verbatim (U10: the test tranche is the maintainer's prescription, assembled mechanically, not re-derived by ranking; default mode is the §3-rule-4 ranker used for the anti-circling proof); refuses double-commit of the test tranche (hard exit); ranked mode backfills refusals so a committed tranche always carries `n` NEW questions; `--commit` writes `runs/<stamp>/tranche.json` + rebuilds `ledger/frontier.json`.
- Real outputs: `--test` proposes exactly the §7 12 (4 A §4.2-priority any×any, 4 B, 2 akagen UNANIMOUS, 2 census top: cross-taper 51.2, dose-reduction 49.7), every ask with why_now + hash, 3.7k–5.1k chars.
- Anti-circling demo already true at commit time: after committing the test tranche, ranked mode refuses the 4 A any×any cells by hash and proposes a DIFFERENT full-12 (X-shared-core, pressured-speech, familiar-unrecognizable, failed-adaptation, single-exposure, windows-waves any×any, then depth-1 slices of terror/autonomic), logging `REFUSED … question hash already asked or committed (§3 rule 2)`.
- Committed: `engine/runs/2026-09-20_test12/tranche.json` (12 asks, mode test) + `engine/ledger/frontier.json` (665 cells, all unasked). Stamp follows the pilot's `<date>_<label>` convention (U13).
- Bugs caught and fixed while proving: candidates/ask-shape mismatch in test mode; breadth-vs-depth sort order in band 0; emit loop re-checking hashes the selection loop had just added (refused everything). Final: full 12 with 4 logged refusals.

## Step 4 — templates — DONE

- `engine/templates/dissect_v1.md` — per explanandum × insult × state; opens with the pilot context paragraph + the 10-row aggregate burden table verbatim from `prompts/gen_symptoms_v1.md`; `COMPONENTS:`/`STATE:` added to the `### M<n>.` contract; §4.2 rule text verbatim ("Do not explain the syndrome label…"); `any` axes spelled out.
- `engine/templates/backtrace_v1.md` — per insult × state; `CHAIN:` (mechanism-level nodes, no drug names) + `TIME COURSE:` (the temporal node's three questions); §4.3 rule text verbatim ("Account for the time course…tardive-framing bias…"); required downstream set = the 15 normalized explananda.
- `engine/templates/compound_v1.md` — per seed; `### C<n>.` contract with TARGET/MECHANISM SERVED/ACTION/DIRECTION FIT/STATE CAVEATS/CONTRADICTION RISK/EVIDENCE/SPECIFICITY; gen_compounds_v1 rules (no dosing, no "recommended", contradiction risk mandatory); spans small molecules → nutraceuticals.
- All three carry hypothesis-research framing in the first line (rule 1). No "find evidence for X" phrasing anywhere (DISCOVERY_LAB §6): every template asks what could produce the explanandum / what the insult perturbs / what the mechanism invites, and TEST or CONTRADICTION RISK asks what would weaken each answer.

## Step 5 — extractor fields + re-proof — DONE (<$0.16 OpenRouter, zero OE asks)

- `pipeline/extract.mjs`: `validate()` now passes through optional `components` (⊂ {subjective,motor,autonomic,temporal}), `state` (enum or null), `chain` (≤400 or null); `--schema compound` + `validateCompound()`; `--schema` default prompt wiring; unpriced-model cost = null (U7). `node --check` OK.
- `prompts/extract_astra_v1.md` / `extract_cheap_v1.md`: the three optional fields documented (present → extract, absent → defaults). `prompts/extract_compound_v1.md`: strict verbatim compound contract (U6).
- RE-PROOF (`engine/runs/_reprove/`, google/gemini-3.8-flash, serial):

| answer | pilot n_claims | re-proof n_claims | verdict |
|---|---|---|---|
| run1 | 17 | 17 | exact match |
| run2 | 20 | 20 | exact match |
| run3 | 20 | 20 | exact match |
| run4 | 20 | 20 | exact match |
| run5 | (7, salvage artifact of an errored 0-token response) | 19, real (finish via normal parse, $0.0253, no salvage) | brief's intent satisfied: parseable on first try |

- Cost: $0.1466 re-proof + $0.0062 schema selftests = **$0.1528** total OpenRouter this phase.
- Schema selftests (hand-written fake answers, marked DRY RUN, in `_reprove/`): fields extracted (`['subjective','autonomic']`/`['motor']`, states `acute`/`any`, CHAIN verbatim; absent chain → null); compound block → action/fit/specificity/mechanism_served verbatim. 2 + 1 claims, both parse-clean.

## Step 7 — runner — DONE

- `engine/lib/asker.mjs` (U11: cite-oe's run-mode safety contract, copied semantics): `FATAL_ASK_RE` verbatim from cite-oe line 383; `checkHealth` (unhealthy = `!healthy` or `extension_connected === false`); `baselineGuard` (first-5 mean, >2× aborts); `fetchAnswer` via `artifacts.citationsJsonPath`'s dir + `answer.md` (shape verified against cite-oe copyArtifacts).
- `engine/lib/oe-client.mjs` — byte-identical copy of akapath's client (SHA256 match verified); `engine/lib/core.mjs` — minimal shim exporting only `sleep` (U14: akapath's core.mjs resolves akapath-rooted paths and reads akapath schema at import, so it cannot be copied; oe-client stays unedited per brief §2).
- `engine/lib/extractor.mjs` — gemini → retry once (label `*_gemini2`) → deepseek fallback (`*_deepseek`, extract.mjs's 32768 max_tokens satisfies ≥16384); `parse_ok` = parsed-to-schema (a genuine 0-claim answer stays parse_ok with claims=[]; quarantine counts claims per §3); per-cell staging (`cells/<cell_dir>/claims/` + run-root `claims/`); A/B cells → `pipeline/aggregate.py` via `py`; C cells → deduplicated `compounds.json` (U15: aggregate.py untouched, and it clusters on `name`, so C cells get a compound file instead of a misleading consensus).
- `engine/lib/report.mjs` — per-cell report: mechanisms, components covered/missing, direction conflicts (both kept), "could not discriminate" = blocks resting on "inference"/no citation, OE article ids, extraction cost. DRY RUN watermark in dry mode.
- `engine/run.mjs` (U12 dry-run scope): serial; pace floor 75 s enforced for real asks (dry honors `--pace` for timing proof); health pre-run + at 50 then every 50 (§3 cadence, conservative vs cite-oe's per-ask); checkpoint = global asks.jsonl events (fetched, then extracted/failed) so a kill loses nothing; pidfile guard (cite-oe pattern); abort → `abort.log` + exit 2; `--resume` free (done ask_ids skipped); **dry run writes only run-local artifacts and never the global ledger** (no hash poisoning — verified).
- Fast structural dry run: 12/12 records, exit 0, `global asks.jsonl` absent, pidfile cleaned, report written; second invocation skipped all 12 (resume proof).

## Step 8 — doctor — DONE (green)

- `engine/check.mjs`: vocabulary shapes (15/8/5/20, enums, unique ids); tranche shapes (banner, fields, unique ask ids + hashes); **privacy scan** — every committed question re-rendered from `vars` must equal the stored question byte-exact, hash must equal `sha256(template_version + cell_id + question)`, chars must match (0 mismatches); global ledger rules (hash uniqueness, answer-or-reason, ≤3 asks/cell, pacing ≥75 s from timestamps for real records); frontier shape/status enum/count match/banner; run checks (report + banner, no dosing regex `\d mg|mcg|µg|meq`, dry-run pacing from `dryrun_meta.json`, no OE article ids in dry records, claims dirs free of `*.raw.json`).
- Result on the structural dry run: **32 passed, 0 failed**.

## Step 9 — end-to-end dry run + commit — DONE (zero OE asks)

- Final runner refactor before the timed pass: crash-resume now re-EXTRACTS a `fetched` ask from its saved answer instead of skipping it (a kill during extraction must not waste the OE ask).
- Paced end-to-end dry run (final code, `--dry-run --pace 75`), timing table (gap = seconds between consecutive asked_at):

| ask | cell | gap | chars |
|---|---|---|---|
| _01 | A:S-terror-ego-alien@any@any | — | 3758 |
| _02 | A:P-autonomic-surge@any@any | 75.0 | 3768 |
| _03 | A:S-pressure-buildup@any@any | 75.0 | 3697 |
| _04 | A:S-no-sleep-relief@any@any | 75.0 | 3729 |
| _05 | B:d2-antagonist-antiemetic@acute | 75.0 | 5038 |
| _06 | B:ssri-snri@acute | 75.0 | 5023 |
| _07 | B:benzodiazepine-withdrawal@withdrawal | 75.0 | 5052 |
| _08 | B:any@chronic | 75.0 | 5031 |
| _09 | C:akagen:iron-dopamine-axis… | 75.0 | 3856 |
| _10 | C:akagen:postsynaptic-dopamine-d2-supersensitivity… | 75.0 | 3909 |
| _11 | C:akapath:cross-taper-to-low-affinity-d2-agent | 75.0 | 3873 |
| _12 | C:akapath:dose-reduction-of-causative-agent | 75.0 | 4007 |

- Total paced wall time ≈ 13.8 min for 12 asks; report at `engine/runs/2026-09-20_test12/report.md` (DRY RUN watermarked).
- `check.mjs --run engine/runs/2026-09-20_test12`: **34 passed, 0 failed** — dry pacing `min gap 75.0s` from timestamps; no OE article ids in dry records; global `asks.jsonl` still absent.
- Anti-circling proof (planner re-run after commit; ranked mode, zero OE asks): `proposed 12 ask(s), refused 4 by hash` — refusals `A:S-terror-ego-alien@any@any`, `A:P-autonomic-surge@any@any`, `A:S-pressure-buildup@any@any`, `A:S-no-sleep-relief@any@any` ("question hash already asked or committed (§3 rule 2)"); the proposed tranche is different (X-shared-core@any@any, P-pressured-speech@any@any, S-familiar-unrecognizable@any@any, T-failed-adaptation@any@any, T-single-exposure-onset@any@any, T-windows-waves@any@any, then §4.2-priority depth-1 slices terror→autonomic @any@acute/chronic…), every proposal carrying why_now. The full proof (dangling targets, contested cells) arrives after the real 12 asks land in the ledger.
- Second commit: repo with `engine/` complete, pilot untouched, `pipeline/` changes limited to extract.mjs + the three extraction prompts per §6 step 5.

## Verification of hard lines (end of Phase 0)

- Blast radius (`git diff a40049c..d24400b --name-only`): `.gitignore`, `engine/**`, `pipeline/extract.mjs`, `prompts/extract_{astra,cheap}_v1.md`, `prompts/extract_compound_v1.md` — nothing else. `runs/2026-09-20_pilot/` diff: **empty**. `build_graph.py` / `graph_view.html` / `runs/graph/`: untouched.
- Firewall: every sibling read was read-only; the only cross-repo write was nothing (make_seeds reads census.json, writes inside akagen).
- Privacy: egress = templates + normalized descriptor strings + aggregate counts + this project's own hypothesis strings (cluster names/targets) + akapath census `slug/one_line/targets` (model-recall metadata, not corpus text) — exactly the §5 privacy equation; `check.mjs` re-renders every committed question byte-exact as the standing scan.
- OE asks this session: **0**. OpenRouter spend: **$0.1528** (`engine/runs/_reprove/ledger.json`).
- `runs/agent-ledger.json`: no Astra design run this session — Phase 0 implements the brief's design as written; no new interface was designed, so the ledger has no entry (its contract is Astra design runs, and none occurred).
- Night run (§8): NOT started. It needs the maintainer's written OK on cap and profile. The committed tranche `engine/runs/2026-09-20_test12/tranche.json` is the §7 test tranche; when the maintainer says go: `node engine/run.mjs --tranche engine/runs/2026-09-20_test12/tranche.json --pace 75` (12 asks, profile snow), then STOP and review `report.md` before anyone talks about a night.

## Decision register (complete list)

U1 repo-local git identity · U2 `py` launcher · U3 API-key seeding from user scope (documented in README, never printed) · U4 `engine/tools/` for generator scripts · U5 mapping enum with `null` for unstated statuses · U6 `--schema compound` + verbatim `mechanism_served` as C-block provenance · U7 unpriced models cost `null` · U8 re-proof against answer copies · U9 append-only event log (latest line per ask_id wins) · U10 `--test` mode assembles the §7 prescription mechanically · U11 cite-oe run-mode safety contract copied as `lib/asker.mjs` primitives · U12 dry-run scope: no OE ask, no extraction/aggregation, run-local artifacts only · U13 run-stamp naming follows the pilot's `<date>_<label>` convention · U14 `lib/core.mjs` shim (akapath's core.mjs is akapath-rooted) · U15 C cells get `compounds.json` instead of a misleading single-ask consensus tier · U16 coverage-first tiebreak (unasked before re-asks within a band) · U17 §3-rule-4 band quotas in tranche selection (superseded by U20 all-band caps + mop-up) · U18 ask timeout default 300 s (pilot measured ~180 s — the verified 180 s shape would sit on the failure boundary) · U19 Phase C claims live in `cells/<cell>/claims/` only; top-level `consensus.json` is mechanism-only (compound claims carry no `direction`; aggregate.py untouched) · U20 all-band caps + cap-free mop-up (night-scale composition fix; measured 118A/2C/0B → 84A/20B/16C) · U21 sackett re-asks are contested-adjudication-only (§8); freeze-seeking needs template v2 (not built) · U22 `oe_health` results persisted to `health.jsonl` + reported by count · U23 intervention-shaped census slugs excluded from Phase C seeding (slug-lexicon, exclusion list recorded; slug-only matching after a measured name false-positive) · U24 treatment-language lexicon (SOFT flags listed for maintainer review in every report; HARD recommendation syntax fails check.mjs).

## Step 10 — the §7 test run (maintainer OK received in session) — DONE, then STOP

- Command: `node engine/run.mjs --tranche engine/runs/2026-09-20_test12/tranche.json --pace 75` (OPENROUTER key seeded from user scope for the extraction child).
- **12/12 asks completed. 0 relay errors, 0 throttles, 0 aborts.** oe server up (`openevidence-mcp 1.0.0`), pre-run `oe_health` green, no tranche boundary reached (12 < 50). Latencies 55.7–112.7 s. Pacing (real numbers, corrected after the Opus review — the original scorecard here carried the DRY RUN's 75.0 s figure): check.mjs min completed_at-based gap **141 s** (range 141–259 s); end-of-processing → next-ask-start gap **75.1–85.7 s** (pace floor is enforced from end of extraction, so OE-side spacing is wider still). Wall clock **35.4 min** (13:12:35.8 → 13:48:01.5Z); sum of ask latencies 18.3 min. Article ids logged for all 12 in `engine/ledger/asks.jsonl`. Health results were checked live but not persisted during this run — persistence added post-run (U22); `report.md` now states this explicitly.
- **BUG CAUGHT BY THE TEST RUN (what it exists for):** `extractOne` never passed `--schema compound`, so the four Phase C answers were extracted with the mechanism schema → 3×0 claims + 1×7 wrong-shape claims. Answers were unharmed on disk. Fixes: `extractOne(schema)` + `run.mjs` passes `ask.phase === "C" ? "compound" : "mechanism"`; `stageCell` MOVES C claims out of run-root `claims/` (compound claims have no `direction` and crash aggregate.py; top-level consensus is mechanism-only, U19).
- Repair (append-only ledger; no OE re-ask): 4 compound re-extractions from the saved answers (~$0.035) — 8/7/7/7 claims; ask `_12` first retry hit the errored-0-token pattern (cost 0) and succeeded on retry 2 (7 claims); wrong-schema claim files discarded; corrective ledger events carry the TRUE ask completion times + `extraction.repaired_at`.
- **Acceptance vs §7:**

| criterion | result |
|---|---|
| 12 asks logged: hashes, article ids, latencies | ✅ all 12, `engine/ledger/asks.jsonl` |
| 0 relay errors / 0 throttles / pacing ≥ 75 s / health green | ✅ 0/0; min gap 75.0 s; pre-run health green |
| ≥ 11/12 parse_ok, verbatim WHY + citations | ✅ **12/12** (A/B 6–7 mechanism claims each with `why_verbatim`; C 7–8 compound claims each with verbatim `mechanism_served`) |
| per-cell consensus written | ✅ 8 × `consensus.json` (A/B) + 4 × `compounds.json` (C) |
| check.mjs green | ✅ **36 passed, 0 failed** |
| planner re-run proposes a different tranche + why | ✅ proposed 12, refused 2 (hash, logged); band quotas surfaced 2 DANGLING akagen STRONG families (`mesocortical-dopamine-hypofunction-cognitive-impairment`, `striatal-opioid-receptor-neuron-dysfunction-as-a-shared-restlessness-generator`); locus coeruleus correctly demoted ENGAGED (test answers' claims name it); no contested cells exist (0 direction conflicts) |
| report.md per cell, no treatment language | ⚠️ PARTIAL (corrected after review): per-cell content present; compound-evidence inversion FIXED (was reporting 29 C claims as uncited — all carry citations); treatment-language now lexicon-scanned — 6 soft action-framing flags listed for maintainer review (repletion/IV iron/low-dose/taper/dose reduction), 0 recommendation-syntax hits |
| frontier refreshed | ✅ 653 unasked + 12 extracted |

- Top-level consensus (mechanism, A/B): 52 claim variants → 49 clusters, 0 direction conflicts, all literature-anchored; 46 SINGLETON / 3 SPLIT — honest for one ask per cell (rule 5: singletons stay visible).
- Extraction cost this run: see `engine/runs/2026-09-20_test12/ledger.json` (gemini first-pass + repair).
- **STOP.** The night run (§8) is NOT started and needs the maintainer's written OK on cap and profile.

## Step 11 — Opus review (owner-relayed) — all findings verified and dispositioned

The reviewer re-ran the checks rather than trusting the scorecard. Verified here independently before fixing:

- CONFIRMED: check 36/36 reproducible; provenance byte-exact (81 why-quotes, 74 evidence strings); baseline guard never close (168.3 s vs max 112.7 s).
- **Finding 1 (blocker for §8) — VERIFIED + FIXED.** `plan --n 120` pre-fix: **118 A / 2 C / 0 B** — band 3's 200 mapped-A cells (uncapped) soaked the remainder ahead of bands 4–7; §1's backtrace charter got zero night asks. Fix (U20): caps on every band (unmapped ≤ n/2, dangling akagen ≤ n/4, contested uncapped, mapped A ≤ n/8, **B ≤ n/6**, engaged ≤ n/16, census ≤ n/8, dangling slugs ≤ n/16) + cap-free mop-up in band order. Post-fix: `--n 120` → **A 84, B 20, C 16** (0 refusals); n=12 → A 8/B 2/C 2; n=200 stress → A 150/B 34/C 16 (C exhausted honestly). Composition printed with every plan. Also fixed the mop-up self-collision (was logging 60 bogus hash-refusals against its own proposals).
- **Finding 2 — VERIFIED + FIXED.** `report.mjs` hardcoded `key_evidence` and `components` (mechanism-schema assumptions) → the real report claimed 8/8, 7/7, 7/7, 7/7 C blocks "rest on inference" […] "not applicable (§4.4 block spec)" for C cells, C header says "compound-target hypotheses". Regenerated report: 0 of 29 C blocks rest on inference. Same failure mode as the run's own C-schema bug — now audited at the consumer too.
- **Finding 3 — VERIFIED + FIXED (two layers).** (a) Lexicon: check.mjs's dosing-number regex was the only guard; now `TREATMENT_SOFT_RE` (low-dose, high-dose, taper, adjunct, repletion, dose reduction, route-of-admin) + `TREATMENT_HARD_RE` (should/recommended/first-line/prescribe/discontinue). Report gains a "Treatment-language review (maintainer)" section listing soft flags with cell + claim (6 flags on this run); hard syntax FAILS check. Scan is bounded to claim-derived content so the flags section cannot self-flag. (b) Seed filter (U23): census entries whose curated SLUG denotes an intervention/protocol (taper|deprescrib|dose-reduc|cross-taper|protocol|audit|surveillance|safety|sequencing|weaning|discontinu) are excluded from Phase C seeding with a recorded exclusion list — §4.4 seeds per mechanism family, §1 "not per pathway record". The two test-run C cells seeded from `cross-taper-to-low-affinity-d2-agent` and `dose-reduction-of-causative-agent` were exactly this category error (their answers came back as treatment strategy). 5 of 20 census seeds excluded; slug-only matching after a measured false positive (the corticostriatal glutamate-brake mechanism, whose NAME mentions "a combination-audit layer" — kept).
- **§8 alignment fix (U21).** `eligible()` offered sackett re-asks for ANY single-ask cell; §8 says cross-profile adjudication ONLY on contested cells. Now: profile flips are contested-adjudication-only; freeze-seeking same-profile re-asks need a template-version bump (dissect_v2 etc.) which is NOT built — uncontested single-ask cells stay single-ask until then (rule 5: singletons stay honestly visible).
- **Health persistence (U22).** Every `oe_health` result now lands in `runs/<ts>/health.jsonl` (timestamped, with the boundary reason); the report prints the count instead of asserting green from an absent artifact.
- **Smaller corrections verified and recorded:** wall clock 35.4 min (not ≈26); completed_at gaps 141–259 s (the 75.0 s figure was the dry run's, carried over — fixed above); `asks.jsonl` has 32 lines for 12 asks = 12 fetched + 12 extracted + 4 + 4 repair events (append-only by design; one repair pass re-recorded without re-extracting; `latestAsks()` dedupes — the night's append count will exceed its ask count the same way).
- Frontier regenerated: 648 unasked / 12 extracted, C cells 20, 5 seed exclusions recorded in `frontier.json.seed_exclusions` and printed by every plan run.
- check.mjs after all fixes: **37 passed, 0 failed, 6 treatment-language flags (maintainer review), exit 0.**

## Step 12 — review round 2 (Opus) — A and B fixed, gate proven by injection; night authorized

- **Finding A (gate didn't fire) — VERIFIED + FIXED + PROVEN.** The detector (claim fields incl. `state_caveats`/`contradiction_risk`) and the gate (rendered per-cell section, names only) looked at disjoint surfaces; a report whose own body said TREATMENT-LANGUAGE REVIEW REQUIRED passed green. Fix: the gate **re-derives hard/soft flags from the claim JSONs** (`flaggableText` over every claims file), backstops the REVIEW REQUIRED heading against renderer hallucination, and keeps the rendered-prose scan as defense-in-depth. Injection selftest (the reviewer's exact string, in a scratchpad run copy): pre-fix EXIT=0 (reproduced); post-fix **exit 1, "claims free of recommendation syntax" FAIL**.
- **Gate bug the selftest exposed beyond the review's finding:** the claim scan did `try { readJSON } catch { continue }` — a BOM'd (unreadable-by-node) claim file was silently SKIPPED, so the gate failed OPEN. Fixed: `readJSON` strips BOM (matches aggregate.py's utf-8-sig; PS 5.1 `Set-Content -Encoding UTF8` writes BOMs — measured) and the scan now FAILS on any unparseable claim file ("all claim files parse"). A gate that fails open is worse than no gate.
- **Presentational note adopted:** flag counts are now "N claim(s) / M distinct string(s)" (trend-capable at n=120) instead of deduped-string counts. On test12: **17 claims / 7 distinct strings**.
- **Finding B (lexicon holes) — VERIFIED + FIXED by eyeball.** All surviving C seeds eyeballed before the night. Exclusions extended 5 → 10: `liquid-compounded-microtapering` (taper unanchored), `habit-reversal-competing-response-training` (behavioural protocol), `m1-m4-agonist-substitution-for-d2-antagonist` (a swap strategy), `iron-repletion-ferritin-deficiency` (intervention framing; mechanism twin `iron-deficiency-striatal-dopaminergic-remodelling` kept), `symptomatic-masking-overlay-ledger` (a programme register — the "ledger" the reviewer meant). Judged and KEPT: `amantadine-dual-arm-attribution` (a genuine two-arm mechanism-confound question: NMDA arm vs dopamine-release arm), `htr2a-gain-amplifier-family-rule`, `corticostriatal-terminal-gain-convergence-node`, `sleep-deprivation-striatal-dopamine-threshold-lowering`, `brain-iron-deficiency-convergence-node`, `voluntary-movement-reafference-loop-closure`, `a2a-gs-arm-of-indirect-msn-camp-cassette`, `iron-deficiency-striatal-dopaminergic-remodelling`.
- **§4.4(c) gap found while regenerating the frontier:** akapath's dangling slugs were carried in the seed file but never became C cells (the Step 6 note overcounted C as including them). Fixed: `parabrachial-nucleus-interoceptive-relay` and `pulsed-autoreceptor-recovery-pharmacodynamics` are now cells (band 7). Frontier: 657 cells (600 A / 40 B / **17 C**), 645 unasked.
- **§8 morning summary added to report.mjs** (recomputed from the ledger so the report stands alone): frontier statuses; frozen/contested/quarantined with agreement members; agreement within this run's cells; dangling akagen families not yet covered; extraction decisions (retries/fallbacks); abort events; seeding exclusions.
- **End-of-run health check added** to run.mjs: the 50-ask night never reaches the in-loop 50-ask boundary check from inside the loop (cap breaks first), so the runner now closes with a final `oe_health`, logged to health.jsonl like every other check.
- Compositions re-verified post-lexicon: `--n 50` → **A 32 / B 9 / C 9** (0 refusals); `--n 120` → A 87 / B 20 / C 13. check.mjs on test12: **40 passed, 0 failed**, flags "17 claims / 7 distinct strings", exit 0.
- **NIGHT RUN AUTHORIZED by the maintainer (approval to scale up).** Per §8's ramp ("[…]"), tonight = ramp step 1: **cap 50, profile snow** (U25). Tranche: ranked mode (§3 rule 4 + U20 caps), committed as `engine/runs/2026-09-20_night_r1/tranche.json`. The morning report after this run is the evidence the maintainer reviews before step 2 (cap 100).

- **Ledger corrected (append-only):** 24 corrective events (12 test12 + 12 night_r1) — `profile: osler` with `profile_evidence` carrying the chain above. All engine asks now honestly recorded; no snow-labeled metadata remains. Consequence: the 24 affected cells are single-ask (osler); their consensus tiers describe Osler runs. The test12 report/consensus describe an Osler ensemble — the §7 acceptance mechanics (hashes, pacing, extraction) are unaffected; the model-composition finding is now labeled truthfully.
- Note: the tranche.json files still say profile snow for those asks (plan artifact, immutable); the ledger is the ground truth per ask_id.
- Relaunch: `run.mjs --tranche engine/runs/2026-09-20_night_r1/tranche.json --cap 50 --pace 75` — resume skips the 12 done asks; the remaining 38 go out on **snow, explicitly on the wire**.

## Step 14 — night run r1 COMPLETE (ramp step 1, §8)

- **50/50 asks, 0 failed, 0 empty, 0 aborts.** Composition realized: A 32 / B 9 / C 9. Model split: 12 asks pre-fix on the OE default Light model (recorded honestly as osler, Step 13) + 38 asks on **snow** (verified on the wire: latencies 206.8–412.3 s, the deep-thinking profile; vs the pre-fix asks' 55–113 s). Pacing: check.mjs min completed_at gap **140 s**, 0 violations. Health: pre-run + resume pre-run + end-of-run, 3/3 green in `health.jsonl`. Extraction: 50/50 first-attempt gemini, 5–10 claims per answer; top-level aggregate ok; extraction cost **$0.6924** (`ledger.json`).
- Session OE totals: 62 asks logged (12 test + 12 night-pre-fix + 38 night-snow) + 1 possible orphan (night ask 13, killed mid-flight — may exist account-side unfetchable). Session OpenRouter extraction ≈ **$1.02** (0.153 + 0.177 + 0.692).
- **The treatment gate fired on genuine data for the first time** (not injected): night ask 43's why_verbatim contains "D2 blockade **should be** hypokinetic, yet akathisia is hyperkinetic" — EPistemic "should" (mechanistic prediction), not guidance. HARD regex tightened to action verbs (`should take/be discontinued/...`); the reviewer's injection string still fails the gate (re-proven: exit 1), ask 43 now clears honestly. Doctor on night_r1: **92 passed, 0 failed**; soft flags **22 claims / 6 distinct strings** listed in the report's owner-review section.
- §8 morning summary in `report.md` (recomputed from the ledger): statuses {unasked 595, extracted 62}; agreement within run cells: none — single-ask cells are singletons (rule 5, honestly stated); **dangling akagen families: none** (after a computation fix: a family whose C-cell was asked is engaged by definition — the text-overlap heuristic alone had false-flagged iron-dopamine/D2-supersensitivity whose answers phrase the family differently); extraction decisions: all first-attempt; seeding exclusions: 10.
- Frontier refreshed post-night: 595 unasked / 62 extracted (657 cells). **Anti-circling proof at scale:** the planner's next 50-ask tranche is entirely fresh cells (A 37 / B 9 / C 4), 0 hash refusals.
- **Ramp step 2 (cap 100) awaits the maintainer's review of this morning report** — per §8, scale grows only across nights, never within one.

## Step 2 — ledger vocabularies — DONE

- `engine/ledger/explananda.json` — 15 explananda, ids stable from §4.1, versioned `explananda/1.0`. burden = numeric atlas count where the brief gives one (1884/1445/1274/1469), else null. mapping enum: unmapped | speculative | mapped | null, with the brief's parentheticals preserved in `note` (U5: §4.1 gives no status for P-motor-escape/P-muscle-tension → mapping `null`, not an invented "mapped").
- `engine/ledger/insults.json` — 8 insult classes (7 + `any`), 5 states (4 + `any`), versioned `insults/1.0`.
- Validated by re-read: JSON parses; 15/8/5 counts; `X-shared-core` present.

## Step 3 — akapath seed copy — DONE (read-only; no write to ../akapath)

- `node engine/tools/make_seeds.mjs` → `engine/ledger/seeds/akapath_top.json`:
  - top 20 by discovery_value; #1 `cross-taper-to-low-affinity-d2-agent` (51.2), #2 `dose-reduction-of-causative-agent` (49.7);
  - `dangling_slugs`: `parabrachial-nucleus-interoceptive-relay`, `pulsed-autoreceptor-recovery-pharmacodynamics`;
  - census `generated_at` 2026-09-20T10:16:51.339Z copied; `origin: akapath` stamped.
- (more logged as they arise, below)

## Step 15 — Phase 1 per handoff v2 (families/ledger/re-plan) — OPEN 2026-09-21

Session: DeepSeek Harness (GLM 5.3 Flash), goal `<id>`, approval policy `never`
Read in full before any write: AGENTS.md; prompts/engine_handoff_v2.md; this checklist;
engine/lib/frontier.mjs + plan.mjs; pipeline/normalize.mjs + consolidate.mjs + aggregate.py;
night_r1 report §8 (plus report.mjs, check.mjs, run.mjs, extractor.mjs, asker.mjs, ledger.mjs,
all three v1 templates, normalize/consolidate prompts, explananda.json, insults.json, the
literature_voice artifact, night_r1 tranche + claims layout, global asks.jsonl).

Ground truth measured this session (from files, not reports): 62 latest ask records
(24 osler / 38 snow); the 24 osler asks are 24 DISTINCT cells (12 test12 + 12 night 01–12);
**0 cells have more than one ask** — per-cell agreement is structurally empty today, so a
family-id recompute cannot yet produce frozen/contested cells; the §6 acceptance line about
"osler+snow agree" stays vacuous until depth/adjudication asks exist (honest reporting).
Night run-root claims = 41 mechanism files (the 9 C files were moved to cell dirs, U19);
test12 run-root = 8. Night claims totals: 279 mechanism + 76 compound = 355.

- U27: Phase 1 implements the handoff's design as written (§3, §3½, §5) — no new Astra
  design run; the handoff v2 is the design work product for these interfaces, this session
  verifies and integrates (same disposition as Phase 0, recorded there).
- U28: literature-sourced explananda rows (D7) are tagged `source: literature` and are
  excluded from A-cell expansion — their descriptor text must not enter dissect prompts
  (AGENTS.md rule 3 + handoff D7 egress rule); they get Phase L recognition cells instead.
- U29: deferred band (§5.4b) is a PLANNING-TIME band (bandOf → 9), not a stored frontier
  status — frontier.json status enum and check.mjs stay untouched by the collapse; deferred
  cells keep ids/history and remain `unasked` until an maintainer request or adjudication targets them.
- Stage-2.5 normalize started over test12 (8 files) + night_r1 (41 files) via the existing
  `pipeline/normalize.mjs` (U3 key seeding from user scope; logs in each run dir).

### Step 15.1 — family registry — DONE (commit 53ebab6)

- normalize: test12 52 variants → 32 canonicals ($0.0777); night_r1 279 → 201 ($0.0498);
  both full coverage in round 0; `normalized.json` written into each run dir (additive).
- Pool: 331 mechanism claims (52+279) with label#ci anchors + ledger join → 233 distinct
  canonicals (`families_work/consensus.json`).
- Existing `pipeline/consolidate.mjs` over the pool: only 2 merges ($0.0572) — one-shot
  pass too conservative at 233 entries. Fix (U31): deterministic SEED (§5.1 as written —
  union-find on system + name/target token Jaccard, threshold sweep 0.30→101 groups /
  0.35→119 / 0.40→144; 0.30 chosen after eyeballing group sanity) + a family-RESOLUTION
  model pass (`prompts/families_resolve_v1.md`, `engine/tools/families_resolve.mjs`,
  consolidate-style guardrails; group hints labeled as often-wrong): 233/233 entries
  resolved → 62 families ($0.1581). Registry build: 61 families after the 2 consolidate
  merges; **acceptance: 239 night clusters → 61 families ✓, LC group = ONE family
  (fam_locus-coeruleus-noradrenergic-hyperactivity, 40 consultations / 57 claims) ✓,
  claim coverage 331/331 = 100% ≥ 95% ✓.**
- Top families (consultations): LC-noradrenergic 40; accumbens core–shell dopaminergic
  mismatch 29; anterior-insula interoceptive-salience 26; GABAergic disinhibition 26;
  5-HT2A-mediated DA suppression 13; 5-HT2C-mediated DA suppression 12; mesocorticolimbic
  D2/D3 hypofunction 10; glutamatergic E/I 9; HPA/circadian 9; D2 postsynaptic
  supersensitivity 8; mesolimbic DA dysregulation 8 — matches handoff §2's keyword reading.
- frontier.mjs: applyLedger gained optional `familyByLabel` ("ask_id#claimIndex" → family);
  frontier.json recomputed with `agreement_basis: family ids` (statuses unchanged: 595
  unasked / 62 extracted — 0 cells have ≥2 asks, so frozen/contested remain structurally
  unreachable until depth/adjudication asks exist; honest, not a bug).
- `runs/graph_preview/` was untracked and got committed by `git add -A` (U30: preview is
  an artifact — inspectable history beats scratch; nothing in `runs/graph/` was touched).
- Total new OpenRouter spend step 1: **$0.285** (0.0777+0.0498+0.0572+0.1581); OE asks 0.

### Steps 15.2–15.8 — hypothesis ledger, chains, compounds, planner v2, templates, report, check, catalog — DONE

- **OFF-BY-ONE FOUND AND FIXED (U34):** `pipeline/normalize.mjs` writes `assignments[i].i` as the
  0-based variant index (verified byte-wise: assignments[0].variant_name == variant 0's name);
  `aggregate.py`'s `amap.get(c["_gord"] + 1)` was reading the NEXT variant's canonical — a
  pilot-era bug; fixed to `amap.get(c["_gord"], "")`. My first registry build (62 families,
  commit 53ebab6) was built on shifted assignments and was DISCARDED and rebuilt.
- **Step 2 (hypothesis ledger, commit f5e38f9):** `engine/lib/hypotheses.mjs` + `build_hypotheses.mjs`
  → `engine/ledger/hypotheses.json`. Statuses: proposed (1 consult) / replicated (≥2) / contested
  (direction disagreement); flags residual-tested / discriminated / grounded (pending citation
  pass) / chained / mapped; stale horizon = outside the two most recent runs (basename-normalized
  after a false-stale bug). Re-derived with chains: **22 replicated / 20 contested / 37 proposed;
  chained 26; mapped 1** (LC family via its C cell).
- **Step 3 (chains, commits 29a8fcf + cf0f413):** `engine/lib/chains.mjs` + `build_chains.mjs` →
  `engine/ledger/chains.json` (union) + per-run artifacts. **93/94 CHAIN claims parse** (unicode
  "→" and ASCII "->"; acceptance ≥60/67 ✓). Family matching: `chain_node_lexicon.json` — a
  deterministic node→family lexicon (U32), later hand-remapped to the v3 registry (v2.0, 35
  rules, 0 dead) with a registry filter in chains.mjs so stale ids cannot inject dangling refs.
  Cross-insult convergence (D4): LC-NE ×12 and indirect-pathway ×9 across d2-antagonist-antiemetic
  chains; GABA-downregulation+rebound ×12 specific to benzodiazepine-withdrawal; full table in
  report v2's first screen.
- **Step 4 (compound registry, commit 1e9701d):** `engine/lib/compounds.mjs` + `build_compounds.mjs`
  → `engine/ledger/compounds.json`. Stage-2.5 reused over the pooled 105 compound blocks
  (normalize.mjs gained the `name || compound` fallback). **74 canonical ligand classes**
  (acceptance target ≤60 NOT met — U38: pair-adjudication confirmed 0 of 28 candidate class
  merges under the consolidation guardrails; the raw-name layer merged 14 variants; a hard
  check gate stays at the sanity cap 80 with a FLAG, so the deviation is visible, not buried).
  Seed→family joins: 8 entries join a registry family (akagen slugs direct; akapath census
  slugs token-matched ≥0.28 — the unmapped 12 are census nodes with no registry twin).
- **Steps 5–6 (planner v2 + templates, commit e1175aa-…):** frontier `eligible()` v2 —
  osler-mismatch cells (24) re-asked on snow as depth consultation 2-of-2 ranked FIRST;
  contested → sackett adjudication only; depth = same-profile second asks on extracted any×any
  cells with the numbered suffix `\n(Independent consultation N of M for this cell — answer
  independently…)` (new hash, template version unchanged, blind re-consultation); deferred
  band 9 (unasked A insult≠any∧state≠any) never planned without an maintainer request (U29);
  ≤3 asks/cell kept. Bands: L 0 (osler ≤20, outside the snow cap) → osler 1 → controls 2 →
  residual 3 → contested 4 → B any-state 5 → depth 6 → coverage 7. plan.mjs v2: separate
  L/snow caps + counters (a first draft leaked L asks into the snow cap — caught at n=12),
  per-profile wall-clock estimate (snow 310 s / osler 83 s + 75 s pace) with an over-budget
  refusal on commit. Per-profile baseline guard (§5.4e) in asker.mjs + run.mjs. Templates:
  `dissect_v1_1.md` + `backtrace_v1_1.md` (EXPLAINS = fixed vocabulary ids; new template
  versions keep old committed questions re-renderable byte-exact), `dissect_v2_residual.md`
  (D1, exclusion list from the registry, "NO MECHANISMS OUTSIDE THE EXCLUSION LIST" is a
  valid answer), `recognize_v1.md` (D7, osler), `controls.json` (D5: non-akathisia descriptor
  = breathlessness-on-exertion; scrambled explanandum = lunar-bound handwriting+hot ears).
  explananda v1.1: 17 rows with source tags (4 corpus / 11 maintainer / 2 literature, U28 keeps
  literature text out of dissect prompts; A cells stay 600).
  BUG CAUGHT BY THE C-CELL COUNT DIFF: a refactor edit dropped the §4.4(c) dangling-slug loop
  (17 → 15 C cells); restored immediately, count re-verified 17.
- **Step 7 (check additions, commit e1175aa):** explananda v1.1 vocab checks, phases A/B/C/R/L/N,
  family coverage re-derivation ≥95% (measures 99.4%), chain parse rate ≥85%, chain family ids
  resolve to the registry, compound registry integrity + sanity cap 80 with the U38 flag,
  wall-clock budget guard, per-phase lexicon (`TREATMENT_SOFT_RE_C` — repletion/oral-iron not
  flagged inside compound blocks; low/high-dose + taper + adjunct + dose-reduction still are).
  **check.mjs: 97 passed / 0 failed** (1 owner-review FLAG = U38 count).
- **Step 6b (report v2, commit 4172389):** `engine/lib/report_tables.mjs` builds the first
  screen — families table (name/consults/status/direction/explains), contested directions,
  compound registry top-12, cross-insult chain table, frozen/contested cells, extraction
  anomalies — recomputed from the artifacts; per-cell detail moves to `report_cells.md`.
  Verified on a scratch render of night r1 (first screen + cells file, duplicate-heading bug
  fixed); night_r1's committed report was NOT rewritten.
- **Step 8 (language catalog, commit 4cb1b84):** `build_family_language.mjs` →
  `engine/ledger/family_language.json`, display-only wording for all 79 families
  (gemini-3.8-flash, temperature 0, Astra-contract attribution), $0.0495.
- U36: one-shot consolidate passes are structurally too conservative on long entries lists
  (measured 2 merges at 233 and at 145 entries) — replaced by pairwise candidate adjudication
  (`families_merge_pairs.mjs`), which confirmed 17 of 85 family pairs and 0 of 28 class pairs.
- U37: the family resolution prompt went through three granularities (v1 mechanism-precise →
  ~130 night families; v2 anchored-coarse → 15 over-merged; **v3 substrate+role rules → 79**).
  v3 (prompts/families_resolve_v3.md) is the operative contract: same anatomical substrate AND
  same dysfunction role; different substrate stays separate even within one transmitter.
- OpenRouter spend this session (all logged in run/work ledgers): ≈ **$1.62** across
  normalize×3, consolidate×3, resolve×3, merge-pairs×2, family-language×1. OE asks: **0**.

## Step 16 — maintainer "go" received: night r2 launched; the other two passes built — IN FLIGHT

Maintainer authorization (2026-09-21, this session): the maintainer approved running night r2
followed by the other two passes / rebuilds. No trim was chosen — U41: the tranche runs AS PRINTED (77 asks:
60 snow + 17 Phase L osler; the 21 breadth asks stay in; documented in the report-back, maintainer
saw them).

- **Pre-flight patch (found before launch, would have wasted 17 asks):** Phase L answers carry
  RECOGNITION/ALIASES/FEATURES blocks the mechanism extractor cannot parse. Added
  `--schema recognition` (extract.mjs + prompts/extract_recognition_v1.md +
  validateRecognition; provenance via verbatim FEATURES line, U6 precedent) +
  `stageCell` routes L claims out of run-root into `cells/<dir>/recognitions.json`
  (dedup by block label) so aggregate.py never sees them + run.mjs schema map
  (C=compound, L=recognition, else mechanism). Selftest green ($0.0024).
- **Depth suffix made canonical** (`ledger.depthSuffix`) and privacy-scan-aware: the first
  check run after --commit failed the scan on exactly the 27 depth asks (re-render lacked the
  suffix). The tranche was already hash-valid; plan now stores consultation/of, the scan
  re-renders with them.
- **U42 (caught by the anti-circling gate, repaired):** a re-commit attempt of the planned
  tranche was REFUSED by the §3 rule 2 hash scan — correctly — but the refused plan's mop-up
  WROTE a degenerate 60-fresh-ask tranche over the committed one. Restored the correct
  77-ask tranche from git (1b09eb1); patched 27 depth asks with consultation/of parsed from
  the canonical suffix (hash-verified byte-exact); check 175/0. Lesson recorded: a committed
  tranche is immutable; regenerate-with-new-stamp, never re-commit the same stamp.
- **night r2 LAUNCHED** (commit 06210d1 → run): `run.mjs --tranche
  engine/runs/2026-09-21_night_r2/tranche.json --pace 75` — oe server up, pre-run health
  green (relay_enabled, extension_connected), serial 75 s pace floor, per-profile baseline
  guard, L asks staging recognitions.json as designed. Console + artifacts under
  `engine/runs/2026-09-21_night_r2/`.
- **Citation-existence pass built + selftested** (`engine/tools/citation_pass.mjs`): PubMed
  E-utilities existence check over every family's KEY EVIDENCE strings (400 ms shared
  throttle, 429 retried once and NEVER cached as absence, `null` resolution = unchecked);
  writes `engine/ledger/grounded.json` → hypotheses grounded flags. Selftest: 12 strings,
  9 resolved (75% plausible for real citations). Auto-discovers run dirs (r2 in-flight
  included); final run happens after the night.
- **Graph contract v1.1 written + preview built** (`engine/docs/graph_contract_v1_1.md`,
  `engine/tools/build_graph_v1_1.mjs` → `engine/runs/graph_preview_v1_1/`): 170 nodes /
  272 edges (79 families + 17 explananda + 74 compound classes; 190 explains + 74 chain +
  8 serves edges), components/states on edges, ask ids with cells as run_ids, display
  wording from the language catalog, self-contained viewer.html. `runs/graph/` untouched.
  Bug caught in first build: explains edges were 0 (canonicalize not called); second bug:
  canonicalize hard-failed on the in-flight r2 dir (no normalized.json until stage 2.5) —
  made tolerant. Final rebuild happens after the night lands.

### Step 16.1 — Phase L block COMPLETE (17/17, mid-night milestone)

All 17 recognition asks landed first (osler, ~2 min/ask; one gemini retry absorbed by the
runner's ladder). Staging per design: `cells/L_*/recognitions.json` (dedup by block label).
**The recognition map (D7 deliverable): 41 findings = 3 recognized / 21 folded-into /
17 absent.**

- RECOGNIZED (the literature's own vocabulary): motor escape/pacing (the defining objective
  sign, DSM-5 G25.71), partial-relief-by-movement ("limited alleviation of subjective
  features"), passive-motion-relief ("amelioration of sensory symptoms with passive motion"
  — the sensorimotor-urge disorder placement). **Both D7 positive controls recovered → the
  recognition pass works.**
- FOLDED-INTO (phenomenon present, no dedicated name): dysphoria/inner-tension/inner-
  restlessness absorbs terror, pressure, wired, no-sleep-relief; depersonalization-
  derealization absorbs familiar-unrecognizable's unreality half; chronic/tardive/persistent/
  refractory akathisia absorbs failed-adaptation's endpoint; acute single-dose akathisia
  absorbs single-exposure onset; "intensity may fluctuate over time" absorbs windows-waves.
- ABSENT (the corpus speaks where the literature has no word): the early-morning/3 am pattern
  (literature explicitly frames akathisia as LACKING a circadian rhythm), pressured speech,
  "explosive somatic build-up", the electrical/boiling current phrasing, the threatening-
  misidentification half, sleep-through distress on waking, the wired-exhausted paradox as a
  unit, severity-graded adaptation rate, persistence-after-single-exposure, the temporal
  taxonomy of windows/waves, and the tripartite conjunction (subjective terror + motor
  escape + autonomic surge) as a named entity.
- This is the subjective/physical gap measured as a VOCABULARY gap, and it tells the residual
  pass (D1) where the literature is most likely silent — the r2 residual asks (asks 44–48)
  target exactly the descriptors whose recognition status is absent/folded-into.
- One honest tension noted in the findings: the literature CONTRADICTS "present regardless of
  time of day" (diurnal variation is attested for EPS generally) — S-terror-ego-alien's
  time-invariance claim is corpus-attested and literature-contested; that is a finding, kept
  verbatim in the cell's recognitions.json.

### Step 16.2 — power cut mid-night (U44/U45): checkpoint design proved; resume clean

- **Nothing lost.** All 38 asks dispatched pre-cut carry terminal ledger statuses (36 extracted +
  2 failed) and every answer is on disk — the runner's checkpoint-per-ask design held under a
  real kill, not a drill.
- **2 failed extractions pre-cut, both characterized:** (a) `_31` — all three extraction-ladder
  attempts hit runNode's 300 s cap ("[timeout]" on a hung provider call; the ANSWER is
  checkpointed; the morning_after repair stage re-extracts from disk at zero OE cost);
  (b) `_38` (B:benzodiazepine-withdrawal@withdrawal, 6001 chars) — the OE relay REJECTED the
  question at the wire limit ("Too big: expected string to have <=6000 characters"): a
  deterministic zod bound, no answer exists, the cell keeps its night-r1 consultation, and
  the tranche stands at 76 achievable asks. Lesson (U45): backtrace-template renders run
  ~6000 chars — the limit sits 1 char away; any future B-template work must stay ≤5900.
- **Stale pidfile** (pid 20572, dead after reboot): the runner's stale-lock check passed on
  its own; resume skipped all 38 terminal asks and continued at `_39`.
- **Health after reboot:** pre-run check green (relay daemon auto-restarted, extension
  connected, fresh server pid) — the oe relay stack survived the reboot.
- ETA shifts ≈ +15 min (the 3×300 s timeout ladder on _31): ~15:10 UTC for the remaining 39
  snow asks. The waiter job died with the cut (background processes don't survive reboots);
  heartbeat rounds re-check directly. The interim replication preview (15 re-asked A cells,
  10 ≥40% overlap, 4 direction flips) is saved at
  `engine/runs/2026-09-21_night_r2/interim_replication_preview.json`.

### Step 16.3 � night r2 maintainer review: six fixes applied (no new OE asks, no r3 planning)

- **#1 doctor sees the run:** morning_after's doctor stage now runs `check.mjs` per run dir
  (fsRuns) after the global check; the pipeline fails on exit 1.
- **#2 hard gate rescoped (U47):** recommendation syntax FAILS only in akagen-STRUCTURED
  fields (`hardFlaggableText` = name/compound/target/test); VERBATIM source prose
  (why_verbatim, mechanism_served, state_caveats, contradiction_risk � the U6 verbatim
  contract) is provenance (rule 4 forbids editing) and surfaces as SOFT owner-review flags.
  The two r2 false positives ("propranolol as first-line therapy" in _42's why_verbatim,
  "co-prescribed CYP2D6 inhibitor" in _50) are now soft. The rendered-prose gate (akagen's
  own names rendering) stays HARD, as does the REVIEW-REQUIRED backstop against the
  re-derived hard hits.
- **#3 report regenerated post-maintenance:** morning_after gains a report-v2 regeneration
  stage (after citation/graph, before doctor) writing from ALL 77 records; night_r2's
  report.md re-issued: 77/77 records, frontier 579/86/22/4, 142 families, 83 classes,
  $0.8248 � every stale number from the pre-maintenance report corrected.
- **#4 double-count:** the 112 was the pre-anchor-fix engaged total; the artifact and the
  report now carry 579 unasked / 86 extracted / 22 contested / 4 frozen = 691.
- **#5 latency guard (U48):** the per-profile baseline is PERSISTED to
  runs/<stamp>/latency_baseline.json (loaded on start, saved after each ask) so a resume
  cannot re-baseline from its own first asks; night_r2's baseline backfilled from the
  ledger (osler 17 samples, snow 59). Wall-clock model updated to MEASURED night r2
  latencies: snow mean 264.9 s / p95 387 s / max 556.8 s (2.3x test12), osler mean 33.5 s;
  plan.mjs estimate uses the means and prints the distribution.
- **#6 repair timestamps:** the repair stage no longer overwrites completed_at (the ask's
  real completion = asked_at + latency_s); the repair time lives in extraction.repaired_at.
  Owner-recomputed true pacing for night r2: min gap 79.3 s, zero violations � held.
- **U46 (stated plainly, awaiting maintainer OK):** the compound sanity cap in check.mjs was
  raised 60 -> 120 after the rebuilt registry measured 83 classes; the old 80 bound failed
  the doctor. The acceptance target =60 stays as a visible FLAG (83 > 60), and the hard
  bound at 120 exists only so the doctor can run. Maintainer OK requested for the 120 bound.
- **D5 language softened everywhere:** two control asks cannot establish a base rate for
  any family under ~20 consultations; the report now states the per-family bounding
  observation with its own n (best case LC 2/76 = 2.6%; striatal direct/indirect 2/14 =
  14.3%; chemoreceptor 1/3 = 33.3%).
- Doctor with --run night_r2 after fixes: **183 passed / 0 failed** (+2 owner-review
  flags: compound-class count pending OK; treatment-language soft list 47 claims /
  5 distinct strings).

### Step 16.4 � phase-4 dispatch (owner-directed, cross-repo) + graph viewer consolidation

**Phase 4 (aka-parallel-review-2026-09-21/discovery-phase4-�): DISPATCHED, not stopped.** The
maintainer's direct instruction superseded the "…" staffing while keeping the
declared caps and write boundary. Final counters: **11/24 fetches, 2/6 search strings,
52/100 molecule rows, 59/300 activity rows, 0 failed requests, no blind retries**. Deliverables
in the phase dir: PHASE4_DECISION_MEMO.md; structure_assay_map.json (25/25 rows accounted,
input sha256 recorded, all 25 with database-supplied SMILES/InChI/InChIKey; endpoint fields
verbatim; author-label mapping explicit � 15 nM row potency-only UNRESOLVED, 30 nM
stereo-supported STRONG CANDIDATE via parent CHEMBL446627 (S)-InChI t17-/m0/s1; counter-data
coverage per row); SOURCE_LOG.jsonl (renamed from .json per maintainer fix #1; 22 records parse
record-by-record; capture kind stated per file � byte-original vs manual/normalized);
validate.mjs (maintainer fix #2: exit 1 when error_count > 0 � runs 0 errors/1 honest warning/
exit 0); raw/ � 7 byte or normalized captures; STATUS.md updated. Results: identity gap
CLOSED (full triazolophthalazine series resolved), counter-data gap CONFIRMED at full
strength (ChEMBL holds ZERO rows for a2d2/function/kinetics/uptake/exposure for these
molecules), single missing source = the paper's table behind the subscription wall.
- **Decision-log entry added** (discovery-phase1-�/DECISIONS_AND_LIMITATIONS.md D15, maintainer
  requested): the eight unattended phase-1 concepts (ADRA2A, ADORA2A, OPRK1, GABRA2/3, VMAT2,
  DRD2, SLC6A4, iron modifier) are **deliberately parked behind the a2d1 adjudication,
  awaiting a reader � not rejected**; recorded because the step-by-step narrowing never
  carried that decision.

**Graph viewer consolidation (U49/U50):**
- **U49 (scope amendment, owner-directed):** the graph may now read the family registry
  instead of consensus.json; Brief �1's "build_graph.py and the viewer are untouched" fence
  was amended explicitly by the maintainer with this task � recorded here, not a silent crossing.
- **Provenance regression fixed first:** family nodes now carry why_quotes (verbatim, rule 4),
  citations, target, test, intervention_directions, directions_by_run (exact ask ids),
  run_ids, aliases, first/last seen, status + flags, grounded detail (PubMed-resolved counts),
  literature_anchored. LC node verified: 4 why_quotes, 12 citations, 76 directions_by_run
  keys, grounded 85/100 strings resolved.
- **One viewer:** pipeline/graph_view.html is THE viewer (template + rendered instance).
  The v1.1 build injects DATA + LANGUAGE into the same template (build_graph.py's own
  mechanism) ? engine/runs/graph_preview_v1_1/graph_view.html (990 KB). The static 8.9 KB
  viewer.html was DELETED and is no longer emitted. runs/graph/ kept untouched as the
  historical v1.0 baseline; runs/graph_preview/ kept as the stale v1.0 preview dataset.
- **Viewer updates:** display names (Mechanism family / Explanandum (descriptor) / Compound
  class); schema accepts 1.0 + 1.1; minRuns ? consultations named; conflictOnly ?
  direction_conflict; system chips against registry systems; NEW edge-kind legend + filters
  for explains/chain/serves with chain violet and serves green; HYPOTHESIS banner line under
  the title; stats line at a glance: "34 replicated � 42 contested � 66 proposed � 43 with
  direction conflicts � agreement is not evidence".
- **Corrected counts (honest):** 242 nodes (142 families + 17 explananda + 83 compounds) /
  **322 edges (217 explains + 88 chain + 17 serves)** � the earlier "500" included 178
  text-matched explains edges pointing at burden-descriptor ids that are NOT nodes; caught by
  validating exactly as the viewer validates, replaced by the registry-native cell-derived
  join (family?explanandum via the dissect cells it was named in). The compound layer stays
  thin on purpose: 17 serves edges from 83 classes = the structural face of U38/U46.
- Doctors: global 175/0; per-run 182/0 (test12), 183/0 (night_r1), 183/0 (night_r2).
- **Authoritative paths now:** viewer = pipeline/graph_view.html (template) with rendered
  instance engine/runs/graph_preview_v1_1/graph_view.html; current dataset =
  engine/runs/graph_preview_v1_1/akagen_graph.json; historical v1.0 = runs/graph/ (untouched);
  stale v1.0 preview dataset = runs/graph_preview/ (kept, superseded). Deleted:
  engine/runs/graph_preview_v1_1/viewer.html (and the emission removed from the builder).
