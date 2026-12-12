#!/usr/bin/env node
// test_cost_null.mjs — synthetic, OFFLINE (no network) proof of the
// null-not-zero cost rule (handoff T1, 2026-09-23, against the run5_gemini
// failure where absent `usage` was recorded as $0 and folded into totals).
//
//   node pipeline/test_cost_null.mjs
//
// Run: node pipeline/test_cost_null.mjs
import assert from "node:assert/strict";
import { costOf, costOfRounds, ledgerTotal, formatLedgerTotal } from "./lib/cost.mjs";

// 1. Missing usage -> tokens/cost null (never 0), usage_missing true.
const r1 = costOf({ choices: [{ message: { content: "[]" } }] }, [0.75, 3.75]);
assert.equal(r1.usage, null);
assert.equal(r1.costUsd, null);
assert.equal(r1.usageMissing, true);

// 2. Usage present -> priced normally.
const r2 = costOf({ usage: { prompt_tokens: 1_000_000, completion_tokens: 1_000_000 } }, [1, 1]);
assert.equal(r2.costUsd, 2);
assert.equal(r2.usageMissing, false);

// 3. Partial usage (completion count missing) -> unknown, not a partial 0.
const r3 = costOf({ usage: { prompt_tokens: 100 } }, [1, 1]);
assert.equal(r3.costUsd, null);
assert.equal(r3.usageMissing, true);

// 4. Unpriced model WITH usage -> cost null (tokens known, price unknown).
const r4 = costOf({ usage: { prompt_tokens: 10, completion_tokens: 10 } }, null);
assert.equal(r4.costUsd, null);
assert.equal(r4.usageMissing, false);

// 5. Ledger total folds nothing: a null cost is unknown, total prints a floor.
const t = ledgerTotal([{ cost_usd: 3.8492 }, { cost_usd: null }]);
assert.equal(t.totalUsd, 3.8492);
assert.equal(t.unpricedCalls, 1);
assert.equal(formatLedgerTotal(t), "≥ $3.8492 (1 call(s) unpriced)");
assert.equal(formatLedgerTotal(ledgerTotal([{ cost_usd: 2 }])), "$2.0000");

// 6. extract.mjs's salvaged-partial labelling rule (mirrored logic): a run is
//    status "salvaged_partial" iff claims were salvaged AND finish != "stop".
const salvagedPartial = (salvaged, finish) => salvaged && finish !== "stop";
assert.equal(salvagedPartial(true, "error"), true);   // the run5_gemini shape
assert.equal(salvagedPartial(true, "stop"), false);   // clean parse after reasoning fallback
assert.equal(salvagedPartial(false, "error"), false); // not salvaged -> no label

// 7-9. The three engine tools routed through cost.mjs on 2026-09-25 (T5), one
//    case per code path, called exactly as each tool calls it.
// 7. engine/tools/families_resolve.mjs: costOfRounds(responses, PRICING[model] || [1, 5])
//    over up to 4 rounds. Before: `j.usage?.prompt_tokens || 0` made a missing
//    round cost $0. Now one usage-less round makes the whole total unknown.
const ok = { usage: { prompt_tokens: 1_000_000, completion_tokens: 0 } };
assert.equal(costOfRounds([ok, ok], [0.75, 3.75]).costUsd, 1.5);
const r7 = costOfRounds([ok, { choices: [] }], [0.75, 3.75]);
assert.equal(r7.costUsd, null);
assert.equal(r7.usage, null);
assert.equal(r7.usageMissing, true);
assert.equal(costOfRounds([], [0.75, 3.75]).costUsd, null, "no responses: unknown, not $0");
// 8. engine/tools/families_merge_pairs.mjs: costOf(json, [0.75, 3.75]). Before:
//    `(json.usage || {}).prompt_tokens / 1e6 * …` gave NaN, serialized as null by accident.
const r8 = costOf({ model: "m", choices: [{ message: { content: "[]" } }] }, [0.75, 3.75]);
assert.equal(r8.costUsd, null);
assert.ok(!Number.isNaN(r8.costUsd));
// 9. engine/tools/build_family_language.mjs: costOf(json, [0.75, 3.75]) with partial
//    usage (the NaN path again) -> null, never a half-priced number.
const r9 = costOf({ usage: { completion_tokens: 500 } }, [0.75, 3.75]);
assert.equal(r9.costUsd, null);
assert.equal(r9.usageMissing, true);
assert.equal(JSON.stringify({ cost_usd: r9.costUsd }), '{"cost_usd":null}');

console.log("ok — 9 assertion groups: missing usage -> null cost/tokens (never 0); total prints 'unpriced'; salvaged_partial iff salvaged && finish != stop; families_resolve / merge_pairs / family_language paths null-not-zero");
