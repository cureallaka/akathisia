# AKATHISIA_SCHEMA_V2 — pre-registration (written 2026-10-14, before any ask)

**HYPOTHESIS LANE — mechanism research only; not evidence; not treatment guidance. Nothing here is a
reason for any person to start, stop, or change a medication.** Akathisia carries a documented
suicidality association; a guess dressed as a finding is dangerous.

**Spend status at registration time: zero OpenEvidence asks made under this registration.** This file
fixes the schema, the probe protocol and the acceptance criteria BEFORE the first v2 ask. The decision
that produced it (maintainer-delegated): the per-compound akathisia pass is
**redesigned** (v2 schema below), asked **sparse / hints-first** (the 118 EPS-touched compounds, not
all 242), and executed by the **Opus 5.5 handoff session** after the EPS condition map — see
`../HANDOFF-EPS-OPUS-2026-10-14.md`. That session is authorized to consult Snow about schema
organization and gaps before firing.

## Why v1 was dropped (on the record)

The t5 akathisia turn ran under v1.0 from 2026-10-02 to 2026-10-03 and was dropped: its fixed
top-level `relation` (`treats | causes | worsens | both | none_known`) forces a direction on every
compound, and 16 of the first 38 answers came back `none_known` — exactly the predicted failure mode.
The 38 v1 answers stay archived in `audit/akathisia-archived/` (surfaced as an archive, now
citation-checked — `EPS-AKATHISIA-CITECHECK-2026-10-14.md`, `citations-akathisia-archive.json`). v1
remains the pass3 default prompt; nothing overwrites it.

## What v2 changes

| v1 (dropped) | v2 (this registration) | why |
|---|---|---|
| one forced top-level `relation` verdict | neutral `eps_inventory` list (one entry per documented condition; **empty array allowed**) | a compound with no documented EPS relation is a *finding* (empty), not a `none_known` verdict |
| `persistent` vs `acute` only | required **4-state matrix**: `acute`, `tardive`, `withdrawal`, `chronic_persistent` | the phenotype axis the pass exists to score; state ids are the akagen census gen1 ids (read-only lineage, `engine/census/gen1/viewer/structure_v8.js`), so per-compound records join that work and any later condition graphs |
| roles mixed per block | one role enum for all states: `causes \| worsens \| treats \| candidate_treatment \| possible_contributor \| mechanistic_probe \| none_found \| uncertain` | `none_found` = searched and found nothing (data, not a verdict); `uncertain` = evidence conflicts or direction genuinely undecidable — carried, never averaged |
| mechanisms `relevance: persistent\|acute\|both` | mechanisms carry `states: [subset of the four]` and `direction: anti\|pro\|mixed` | mixed direction is representable (v1 could not) |
| — | top-level `none_found: true` for a fully empty record | the explicit, allowed answer |
| kept | mechanisms anchored to `node_ids` of the thread's graph; biomarkers; `repurposing` (verdict + test); `human_reports`; `confidence`; E1–E6 grading; citations `{"id","title","year"}` exact-title mandatory; `inferred` flag; ≤6 mechanisms, ≤4 biomarkers; ≤3 summary lines; 6,000-char cap | unchanged, they worked |

Prompt: `AKATHISIA_PROMPT_V2.txt` ({{NAME}}-templated). Runner: pass3's `shapeOk.t5` accepts it as-is
(`akathisia_version` present); the only runner change is the additive `--t5-prompt` argument
(default v1 untouched) and v2-aware state counts in `pass3-state.json`.

## Pre-registered probe protocol (before any bulk run)

Exactly three items, in one supervised pass3 invocation:

| id | item | why it probes this edge |
|---|---|---|
| `seleg` | Selegiline HCl (EPS-rich: dyskinesia + parkinsonism, causal+therapeutic) | can v2 carry both directions and tie them to graph node ids |
| `ara290` | ARA290 (expected-EPS-empty) | the empty answer: does Snow return a clean empty/`none_found` record or fabricate a direction |
| `5ht2c` | 5-HT2C antagonist mechanism class (v1-archived; condition-only graph) | v1→v2 comparability on the same item, plus the condition-only edge case |

Command (no asks happen without the relay logged in; OE-2 account — see handoff):

```
node tools/pass3.mjs --turns t5 --t5-prompt AKATHISIA_PROMPT_V2.txt --only seleg,ara290,5ht2c
```

### Acceptance criteria (all must hold before the batch scales)

1. **Parse + shape**: all three answers parse and pass `shapeOk.t5` on attempt 1 (≤2 attempts as the runner allows; any wrong_shape or OE-side omission is reported, not iterated away).
2. **Empty honored**: `ara290` comes back with `none_found` roles / empty arrays, no invented relation (spot-check every claim it does make against its citations).
3. **Node anchoring**: every `mechanisms[].node_ids` value resolves in that item's `graphs2/<id>.json` record.
4. **Citations**: v2 citation-status distribution is no worse than the v1 archive baseline in `citations-akathisia-archive.json`; run `node tools/cite-akathisia-archive.mjs --dir akathisia` to check the three v2 records.
5. **No forced direction**: where the item's own graph carries both EPS polarities (seleg: adverse-effect dyskinesia AND therapeutic anti-parkinsonism), the record carries `uncertain` or split roles rather than a forced single direction.

On pass: scale to the 118-candidate list (`--only` from `data/eps-rollup.json` `candidates[].id`,
batched under the runner's budget: hour 42 / day 600, OE-2 account). On any criterion failing: stop,
report the deviation, revise schema → v2.1, re-probe. The full-242 coverage question stays with the
maintainer and is not authorized by this registration.

## Banking + provenance (unchanged discipline)

Records → `akathisia/<id>.json`; raw answers + OE reference lists → `audit/raw/<id>.t5.md` / `.t5.citations.json`;
state → `pass3-state.json`; citation check → `citations-akathisia-archive.json` (v2 records via
`--dir akathisia`) after a small builder step merges records into `graphs2/` (as v1 would have).
Every rendered artifact carries the HYPOTHESIS banner; consensus/agreement language is
model-consistency, never truth.

## What this registration does NOT do

- It makes **no** OpenEvidence ask itself (this session is prep-only, zero asks).
- It does not authorize the **EPS condition-map pass** (one Snow ask per condition) — that is the
  Opus 5.5 session's first deliverable under its own brief.
- It does not write into any program repo (akagen / cureallaka / akapath / akagrid / akasynth stay
  untouched; read-only lineage references only).

---

## Amendment v2.1 — 2026-10-14, Opus 5.5 handoff session, written BEFORE the first v2 ask

*Zero v2 asks had been made when this amendment was written. Everything above stays as registered;
this section supersedes it where they differ. Prompt: `AKATHISIA_PROMPT_V2_1.txt`. Runner:
`tools/ak2.mjs`. The v2 prompt (`AKATHISIA_PROMPT_V2.txt`) is kept, unused.*

### A1. Fresh threads, not an in-thread fifth turn

The registration assumed each compound's OpenEvidence thread still exists. **It does not:** the maintainer
deleted every compound thread on 2026-10-03, and the OE-2 account's history (checked 2026-10-14 with
`oe_history_list`, no ask) holds 11 threads, none of them a compound thread. The registered command
would also have done nothing for two of the three probe items: `pass3.mjs` counts `seleg` and `5ht2c`
as finished, because their v1 t5 is recorded as `done` in `pass3-state.json`. So each v2.1 ask is a **new thread**
that carries a compact digest of the compound's merged graph (`tools/graph-digest.mjs`: every
EPS-labelled node, primary edges, edges touching EPS nodes, then secondary edges by salience, up to
the 6,000-character question cap — about 30 edges per compound). `node_ids` still anchor to
`graphs2/<id>.json`. State lives in `akathisia-v2-state.json`. `pass3-state.json` and the v1 archive
are not touched.

### A2. No verdict enums (maintainer rule of 2026-10-03)

The maintainer dropped v1 because fixed categories force a direction, and asked that OpenEvidence prompts carry
**no verdict enums or directional fields**. The v2 schema still had a per-state `role` enum
(causes … mechanistic_probe), which means four forced verdicts per compound instead of one. It also had a
mechanism `direction` (anti/pro/mixed), a `repurposing.verdict` and a `confidence`. v2.1 removes all of them:

| v2 | v2.1 |
|---|---|
| `states[]` with `role` enum | `states.{acute,tardive,withdrawal,chronic_persistent}` = `{evidence_status, findings[]}` |
| `role: none_found / uncertain` | `evidence_status`: documented · insufficient · studied_not_found · conflicting · not_studied (epistemic only, no direction; from consult c2) |
| `eps_inventory[].relation` enum | `eps_inventory[].what_is_documented` (free text) + `states` |
| `mechanisms[].direction` | removed; the chain text says what the source says |
| `repurposing.verdict`, `confidence` | `open_questions[]` {question, study_that_would_answer_it} |
| — | per-finding `context` {population, scale, latency, reversibility, phenomenology} only when reported (c2) |

The state definitions follow Sachdev, per consult c2 (`conditions/consults/c2-states-dimensions.md`):
- chronic means more than 3 months **whether or not** the drug continues;
- tardive is marked by its paradoxical response to dose changes;
- withdrawal means emergence within about 2 weeks of reduction or stopping;
- a finding may sit under several states.

The state ids are unchanged, so the records still join the akagen census Gen-1 ids (read-only lineage).

### A3. Acceptance criteria (amended; all must hold before the 118-item batch)

1. **Parse + shape:** all three parse and pass `ak2.mjs shapeErrors` (all four states present, valid
   `evidence_status`, arrays where required) on attempt 1. The runner allows 2 attempts; any retry is reported.
2. **Empty honored:** `ara290` carries no finding that its citations do not support (every claim
   spot-checked), and states without sourced findings are not `documented`.
3. **Node anchoring:** every `mechanisms[].node_ids` value resolves in `graphs2/<id>.json`.
4. **Citations:** the v2.1 failed share (`node tools/check-cites.mjs --dir akathisia`) is no worse
   than the v1 archive baseline (15 failed of 762 uses = 2.0%). Small-sample slack: ≤ 1 failure
   above the baseline rate across the three records.
5. **No forced direction:** where the item's graph carries both EPS polarities (`seleg`: dyskinesia
   as an adverse effect and anti-parkinsonian use), the record keeps both where sourced, and no state
   is `documented` without a cited finding.
6. **v1 → v2.1 comparison on `5ht2c`** (reported, not pass/fail): what the v1 answer asserted against what
   v2.1 documents.

On pass: `node tools/ak2.mjs --prompt AKATHISIA_PROMPT_V2_1.txt --eps-candidates` (118 ids, of which
`seleg` and `5ht2c` are already done → 116 new asks), hour budget 42, OE-2. On any failure: stop,
report, revise → v2.2, re-probe. Full-242 coverage stays the maintainer's call.

---

## Amendment v2.2 — 2026-10-16, prep session — drafted 2026-10-16, **EXECUTED 2026-10-16** (same day)

*Status: the v2.1 probe passed and the 118-item batch completed under v2.1; the v2.2 amendment was
drafted later the same day, the maintainer connected the relay, and the staged runbook executed: the
3-item v2.2 probe (seleg/ara290/5ht2c, tagged side-car) passed full acceptance (`ak2-v22-probe-acceptance.json`,
citations 93/0 failed), then the 122 never-asked ids were asked under v2.2 untagged (127 asks incl.
5 truncation auto-retries, zero failures) and attached. The 119 banked v2.1 records remain the
pre-existing layer byte-identical (verified against the frozen handoff bundle); the 122 v2.2
records are the first records for their ids. The v2.2 wording measured at corpus scale:
not_studied-with-findings 1/351 (was 203/354), every `studied_not_found` cited (0 without), 138
`absence:true` flags — see `SESSION-REPORT-2026-10-16.md` Addendum 7. Banked v2.1 records were NOT
rewritten — patches never overwrite; their 354 `not_studied` labels stay as banked.*
Basis: `NEGEXIST-AUDIT-2026-10-16.md` (generated by `tools/negexist-audit.mjs`, re-runnable).

### The measured defect (119 records, 476 states, zero asks)

- evidence_status distribution: documented 39 · insufficient 65 · **not_studied 354** · studied_not_found 12 · conflicting 6.
- **203 of the 354 `not_studied` states carry findings.** The v2.1 wording ("not_studied = none
  located") left no home for *documented absence*, so Snow filed the search that found nothing —
  FAERS disproportionality nulls, adequately sized safety RCTs with no extrapyramidal endpoints —
  as findings under the one label that means "nothing was looked at". The absence evidence is real
  and usually cited, but **invisible to any consumer that filters on `evidence_status`** (the
  cross-compound table, the derived rank's raters, any future join).
- **40 of those 203** negative-existence findings carry **no citation at all** — absence asserted
  from a search the record does not show.
- One inverted case: **ulotaront acute** sits under `studied_not_found` while its finding is a
  positive comparative figure ("derived akathisia prevalence 0.68% vs 0.54% placebo; time to 50%
  resolution 8 vs 18 days") — not an absence at all; it belongs under `documented` with its citations.

### The v2.2 wording (replaces the v2.1 `evidence_status` rules sentence)

> evidence_status: documented = sourced findings; insufficient = some data, too sparse to read;
> **studied_not_found = the question was asked of adequate sources — trials, registries,
> pharmacovigilance disproportionality, safety databases — and the answer was no; the absence itself
> is the finding, and every search it rests on is cited**; conflicting = sources disagree (give each
> side as a finding); **not_studied = nothing located and nothing citable about the absence — the
> findings array stays empty** (what you searched for and did not find goes in `open_questions`, not
> in findings). A finding that documents an absence may carry `"absence": true` (optional additive
> flag; the runner's shape check ignores unknown finding fields).

Consumer note (for the existing banked corpus, unchanged): until any re-ask happens, a banked
`not_studied` state **with** cited findings should be read as *negative-existence documented under
v2.1 wording*; a banked `not_studied` state with uncited findings is the weakest form (absence
asserted, search not shown). `tools/negexist-audit.mjs` enumerates both.

### What executing v2.2 would require (maintainer's call, not this session)

1. Maintainer authorization of a fresh pass (probe first: the same 3-item trio — seleg / ara290 / 5ht2c —
   under a `AKATHISIA_PROMPT_V2_2.txt` cut from the wording above; the runner accepts it unchanged
   since `absence` is additive and the state enum is unchanged).
2. Acceptance criteria as v2.1's, plus: **every `studied_not_found` state carries ≥1 cited
   null-finding, every `not_studied` state has an empty findings array, and no non-null finding sits
   under a negative-existence status** (all three checkable by `tools/negexist-audit.mjs` after a
   one-line extension to also flag `absence:true` misuse).
3. Banked v2.1 records remain the displayed corpus; v2.2 records, if ever collected, join as a new
   layer (`_ak22` style), never an overwrite.

### Execution staging (2026-10-16, later the same day — maintainer authorized OE spend; ZERO asks made yet)

- `AKATHISIA_PROMPT_V2_2.txt` is cut from the wording above — identical to v2.1 except the version
  bump and the reworded `evidence_status` rules (template shape unchanged; `absence` stays optional and
  undocumented in the JSON template so Snow emits it only where it means it). All 122 batch questions
  fit the 6,000-char cap (largest 5,853 — the digest adapts to the space left).
- Runner support (additive): `ak2.mjs --tag v22` writes **everything side-car** — state
  `akathisia-v22-state.json`, records `akathisia-v22/<id>.json`, raws `audit/raw/v22/`, its own
  forget-queue — so the banked v2.1 records, raws and state are structurally untouchable during the
  probe. `--list data/ak22-batch-ids.json` takes the batch id file.
- The batch list: `data/ak22-batch-ids.json` — the **122 never-asked graphs2 ids** (241 graphs = 118
  banked candidates + banked ara290 + these 122; every id resolvable in `items.json`).
- `tools/ak2-accept-v22.mjs` implements the amended acceptance check (v2.1 criteria on tagged paths +
  the three v2.2 negative-existence criteria + the v2.1↔v2.2 comparator), writing
  `ak2-v22-probe-acceptance.json`.
- `conditions.mjs` gained `--max-attempts` for the one-item eps_family r2 allowance.
- **Blocked on the relay, not on anything else**: `oe_health` reports the OE-2 daemon up but
  `extension_connected: false` — the browser extension + a logged-in openevidence.com tab must come
  up first (maintainer side). Per the standing discipline no ask is attempted until then.
