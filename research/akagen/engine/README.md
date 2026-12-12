# akagen engine — question ledger, planner, serial runner

**HYPOTHESIS WING.** Everything under this directory is an instrument for mechanistic
hypothesis generation about akathisia. Nothing here is evidence, nothing is treatment
guidance, and no output is a reason for any person to start, stop, or change a medication
(AGENTS.md rules 1 and 5). Designed by `prompts/engine_brief_v1.md` (maintainer directive
2026-09-20); built in Phase 0; **nothing is built around the graph** — `pipeline/build_graph.py`
consumes a `consensus.json` last, through the existing `--run` interface, when a run is worth
showing.

## The four rules (brief §3, enforced by code, not judgment)

1. **Coverage matrix.** A cell = explanandum × insult × state (`any` legal). Every cell carries
   `status ∈ {unasked, asked, extracted, contested, frozen, quarantined}`, ask count, agreement
   (mechanisms shared by ≥2 asks), conflicts (direction disagreements). `engine/lib/frontier.mjs`.
2. **Question-hash dedupe.** Every ask is `sha256(template_version + cell_id + rendered
   question)`. A hash already asked — or already committed to any tranche — is never asked or
   re-planned. Re-asking a cell requires a different OE profile (snow ↔ sackett), ≤3 asks per
   cell, ever.
3. **Freeze and adjudicate.** Two asks agreeing without direction conflict freeze a cell. A
   direction conflict gets exactly one adjudication ask on the other profile, then the cell
   freezes as `contested` with both directions kept — never averaged. Two consecutive
   unparseable asks quarantine a cell for the owner.
4. **The next tranche is aimed by the last one.** Unmapped descriptors first, then cells whose
   extracted mechanisms name a family no cell covers yet (dangling targets), then contested
   cells, then the rest by corpus descriptor burden. Every emitted ask carries `why_now`.

Plus the health contract (§3, adapted from akapath's `cite-oe.mjs` run mode): serial asks,
pace ≥ 75 s, `oe_health` pre-run and at 50 then every 50, checkpoint after every ask, and
**permanent abort** on: unhealthy relay, two consecutive failures, any
403/challenge/DataDome/rate-limit/login text, or ask latency > 2× the first-five baseline.

## How to run a tranche

```
node engine/tools/check-firewall.mjs                # pre-run gate (T4, 2026-09-21 package): one-way
                                                    # firewall + patient-text path scan; must exit 0
node engine/plan.mjs --test --commit --stamp <ts>   # the §7 12-ask test tranche (or: default ranking)
node engine/run.mjs --tranche engine/runs/<ts>/tranche.json --pace 75 [--cap 120] [--dry-run]
node engine/check.mjs --run engine/runs/<ts>        # must be green before anyone talks about a night
```

The firewall gate runs first, before every tranche: it scans every script under
`pipeline/` and `engine/` for write operations whose resolved path escapes akagen
(AGENTS.md rule 2) and for any read of patient text paths (COMMON_RULES #5), and
exits non-zero on an unwaived violation. Its one known waived finding (retired
`build_map.py`'s atlas read) and its one sanctioned cross-repo read
(`make_seeds.mjs` ← `../akapath/census.json`) are printed every run, never silent.

- `plan.mjs` is **dry-run by default**; `--commit` writes `runs/<ts>/tranche.json` and rebuilds
  `ledger/frontier.json`.
- `run.mjs --dry-run` makes **no OE ask** and no extraction; it proves loop mechanics and pacing.
- Environment: `OPENROUTER_API_KEY` must be in the process env (on this machine it lives at
  Windows *User* registry scope and loads in normal shells). The openevidence-mcp relay path
  has **no default** (T4, 2026-09-23): set `AKAGEN_OE_MCP_SERVER` (→ `dist/server.js`, used by
  `engine/run.mjs` via `lib/asker.mjs`) and `OE_MCP_DIST` (→ the `dist/` folder, used by
  `pipeline/oe_ensemble.mjs`) as env vars, or put both in a gitignored `akagen.config.json`
  (`{"akagen_oe_mcp_server": "...", "oe_mcp_dist": "..."}`). Scripts fail with the exact setup
  text when unset; offline tools need neither. `AKAGEN_EUTILS_MIN_INTERVAL_MS` (≥2500) overrides
  the E-utilities throttle upward only.
- Extraction: `google/gemini-3.8-flash` (~$0.03/answer), retry once, then
  `deepseek/deepseek-v4.1-flash` fallback. **Never** `z-ai/glm-5.3-flash` (measured: empty
  completions) and **never** route adversarial payloads to `anthropic/claude-fable-5-1`.

## Cost model
written OK on cap and profile — scale is a ramp (50 → 100 → 120), never a jump.

## Hard lines

- Scripts run the pipeline (AGENTS.md rule 6). No agent loop ever asks OE from inside a model turn.
- Read-only across `../akapath` and `../cureallaka`; write only inside `akagen/` (rule 2).
- Prompts carry normalized labels, enum values, aggregate counts, and this project's own
  hypothesis strings — never corpus text, never quotes, never user hashes (rule 3).
- No "find evidence for X" prompts (anchoring hazard, DISCOVERY_LAB §6).
- `lib/oe-client.mjs` is a byte-identical copy of akapath's client (do not edit); `lib/core.mjs`
  is the minimal shim it imports.
