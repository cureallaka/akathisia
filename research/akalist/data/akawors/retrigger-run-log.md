# akawors re-trigger extraction pass — run log

Maintainer authorization: 2026-10-18, "…"
(memo `memo-akawors-worsening-list.md`, next-action 2), which authorized §7.1
(dry run) and, contingent on its pass, §7.2/§7.3. §7.4 remains owner-gated and
NOT run. Every deviation from the spec is listed here; nothing below is silent.

## 2026-10-19 · §7.1 dry run · DONE

- Tool: `tools/extract-episodes-pilot.mjs --dry-run` (deterministic,
  zero-dependency, fail-loud; `--check` idempotence verified byte-identical).
- Scope: n=30 kratom-class candidates only, no aggregate output published
  beyond `data/akawors/retrigger/dryrun/`.
- Result: 30 episode records from 30 candidates; 0 unresolved tokens; all 8
  gates pass; defect list written (`dryrun/defect-list.md`).
- Extractor deviation (recorded on every record): the spec anticipated an
  extraction LLM as parser; this session's extractor is a CONSERVATIVE
  DETERMINISTIC LEXER instead. Reason: the program's own backfill audit
  measured model recall at 22.5% strict precision, and no LLM lane is wired
  behind the one-way firewall here; a lexer favors specificity over recall and
  keeps uncertainty as data (`unspecified`/`unclassifiable`/null defaults).

## 2026-10-19 · §7.2 pilot extraction · DONE

- Tool: `tools/extract-episodes-pilot.mjs --pilot`.
- Candidate pool: 144 = the retrigger pilot ledger's 46 episode candidates
  (pilot-scope agents) + the recon sweep's 98 class-B docs whose tokens are
  pilot-scope (the §7.2 "agent-sweep expansion" named in the spec; the sweep is
  labeled `recon-not-register` and supplies doc-id candidates only).
- Output: 141 episode records (`episodes-pilot.jsonl`; 4 unresolved-token
  candidates routed to `lexicon_gaps` per gate 3), `counts-pilot.json`
  (per-agent author-deduped counts + class distribution + within-person pairs),
  `run-summary-pilot.md`, `glp1-contagion.json` (gate 7: earliest-narrative
  2026-02-?; declared label-arrival approximations carried, not recomputed).
- Headline author-deduped counts (UNDERPOWERED lane; no ranking):
  kratom-low-dose-pain 18 authors / 83 doc-episodes (39 explicit attributions);
  alcohol-as-agent 34 / 40 (disputed token); hormone-therapy 12 / 13;
  glp1-ra 4 / 4; snri (pristiq) 1 / 1.
- Gates: privacy (≤12-word excerpts enforced), schema (episode.schema.json
  validated per record, fail-loud), lexicon (declared ALIASES only), role
  (`reported_suspicion` const), dedup (author-level headline), threshold
  (UNDERPOWERED), contagion (GLP-1 dates recorded), no-ranking.

## 2026-10-19 · §7.3 prediction test · DONE (as far as §7.4 allows)

- Tool output: `contrast-pilot.json`.
- The re-trigger-side class marginal: class-S 100/101 classifiable episodes
  (0.99, Wilson 95% [0.97, 0.97]); class-T 1/101. BUT the pilot's candidate
  selection is class-B re-trigger narratives about pilot-scope (class-S-heavy)
  agents — the marginal is dominated by selection, and the spec's §10 anticipates
  exactly this. AW-P1 is therefore recorded UNTESTED, not failed: the
  incident-trigger arm (§7.4) is the control and remains owner-gated.
- Within-person pair structure: 74 pairs across 36 platform-scoped authors; 72
  same-agent pairs; 2 cross-class pairs. Descriptive only.

## 2026-10-19 · §7.4 incident-trigger arm · DONE (proxy strength only)

- Tool: `tools/extract-episodes-incident.mjs --run` (deterministic, zero-dependency, fail-loud; `--check` byte-identical).
- Maintainer authorization: 2026-10-19, direct instruction "…" (memo next-action 2 lineage — the §7.4 maintainer gate this run closes).
- Scope: the recon sweep's class-a (worsened-existing) + class-c (dose-change/reinstatement) lines over a declared incident alias table; 5,680 incident-side lines → 7,035 episode records (860 unresolved-token bindings routed to lexicon_gaps; 702 treatment-context bindings excluded — magnesium/melatonin/B6/B12/iron/caffeine are treatment levers in the corpus, never counted as triggers).
- **Formal privacy gate PASSED (0 blockers, 1 warning)** — the first gate pass on any akawors extraction output. The warning is 70 first-person-phrasing markers inside sweep excerpts; inherent to carrying the sweep's own `matched_sentence_excerpt`, flagged not silenced, and the gate's own docstring caveat stands: a clean run is a precondition, not a sign-off.
- AW-P1 direction read (PROXY ONLY — the arm is co-occurrence-based, carrying the A4 ascertainment ceiling; NOT a clean control; DUAL READ):
  - Read 1 (all agents): incident-side S share **0.044** (304/6,897) vs pilot re-trigger-side **0.99** (100/101) — direction consistent with the sensitized-substrate prediction.
  - Read 2 (treatment-capable excluded: benzodiazepine/z-drug/mirtazapine — 2,340 bindings whose class-a mentions may be intervention-negative narratives rather than incident triggers): incident-side S share **0.067** — the direction SURVIVES the treatment-confound defense.
  - Status stays **direction-read-only, not a verdict**: the spec's §10 anticipated exactly this proxy limitation; a clean AW-P1 test still needs the §9 OE grading or a narrated-causation extraction pass.
- New deviations recorded (all in the run record): onset mode coded from ~150-char sweep excerpts only (M1/M2 are floors); episode ordering by doc-hash, not narrated date; sweep excerpts may be mojibake-degraded, carried as-is.

## 2026-10-19 · formal privacy gate on the pilot outputs · DEVIATION 4 CLOSED (with findings)

- Command: `py evaluation/gates/gate_privacy.py --target data/akawors/retrigger` (run from cureallaka).
- **Result: 3 BLOCKERS on the pilot outputs** — `fb_numeric_id` matches in `episodes-pilot.jsonl` (1,120 hits) and `episodes-dryrun.jsonl` (1,000 hits): the pilot's `author_ref`/`episode_id`/`doc_ids` embed **raw Facebook 16-digit profile ids and raw Reddit usernames**. The pilot's structural 12-word excerpt rule held; the id scheme did not. This is precisely what recorded deviation 4 existed to catch — the pilot's own privacy gate line ("no raw ids beyond opaque refs") was **wrong**, and the formal gate's verdict supersedes it.
- Handling: **pilot outputs are NOT rewritten** (they are the honest record of what ran, and `--check` idempotence binds them to the tool). The fix lands in the §7.4 tool: ALL refs are `HMAC-SHA256(cureallaka's pseudonym_secret, "platform:raw") hex[:16]` — the same canonical scheme as step0 (akagrid rule 7, reuse never re-implement) — and the gate passes on the new outputs.
- **Carry-forward consequences (recorded, not silently absorbed):**
  1. The re-trigger pilot's 141 episode records cannot ship or be quoted with refs until regenerated under the opaque scheme (a `--regen-pilot` decision is the maintainer's; the records' *content* is unaffected — author keys resolve one-to-one inside cureallaka).
  2. The pilot's author-dedup counts were computed on raw-id keys and are **unaffected numerically** (keyed equality, not id shape).
  3. The latent id-collision defect stands as recorded below: 141 records / 135 distinct episode ids (doc-scoped ids collide when one doc contributes multiple agent bindings); no analysis in the pilot consumed episode_id, and the §7.4 tool uses a collision-free scheme (`docHash_agentToken`).

## Standing deviations (all recorded in run records)

1. Deterministic lexer in place of an extraction LLM (specificity over recall; the substitution is itself a finding about what this session can support).
2. `episode_index_within_author` is candidate-set-scoped, not corpus-history scoped.
3. Cross-platform author merge NOT attempted (per spec gate 5); author counts are platform-scoped.
4. ~~The formal privacy gate has not run on these outputs~~ — **RAN 2026-10-19 on the §7.4 incident outputs (pass, 0 blockers) and on the pilot outputs (3 blockers — see the incident section); the blocker finding supersedes the pilot's own privacy gate line.** Structural privacy rules remain enforced in all tools (≤12-word excerpts, opaque refs now HMAC-canonical); a clean gate run remains a precondition for any public shipping.
5. ~~§7.4 (incident-trigger arm) NOT run — owner-gated.~~ **RAN 2026-10-19** (see above) at PROXY strength: co-occurrence attribution, A4 ceiling carried; AW-P1 read is direction-only, not a verdict. Without a narrated-causation pass or the §9 OE grading, no re-trigger-vs-incident *contrast* is claimed anywhere.

## What is NOT claimed

- No causation, no direction, no verdict, no ranking. Every count is
  hypothesis-lane, narrative-tier, UNDERPOWERED (all counts are 1-2 orders of
  magnitude below the 500/5,000 power bars).
- The culprit register's status is unchanged: `gated-substrate-pending-calibration`
  (`data/anchors.json` remains 12/12 PENDING).
- Akathisia carries a documented suicidality association; nothing here is
  treatment guidance.

## Known latent defects (recorded; owner-promotion decisions attached)

1. **Pilot id scheme (2026-10-19, found by the formal privacy gate).** Pilot
   `author_ref`/`doc_ids`/`episode_id` embed raw platform ids (FB 16-digit
   profile ids; Reddit usernames). Blocked by the gate; fixed going forward in
   the §7.4 tool (HMAC-canonical opaque refs). Pilot outputs intentionally
   NOT rewritten — they are the honest record; regeneration is a maintainer
   decision.
2. **Pilot episode_id collisions.** 141 records / 135 distinct ids
   (doc-scoped ids collide when one doc contributes multiple agent
   bindings). No pilot analysis consumed episode_id; the §7.4 tool uses
   `docHash_agentToken` ids (collision-free by construction).
3. **Spec-vs-implementation mismatch on privacy (the gate's own lesson).**
   The pilot's gates block self-certified "privacy: pass" although the id
   layer was not opaque. Future passes MUST run the formal gate as part of
   the run, not after it.
