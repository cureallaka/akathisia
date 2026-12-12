// cost.mjs — null-not-zero cost accounting for OpenRouter responses.
// Handoff T1 (2026-09-23): a response without usable `usage` has UNKNOWN cost,
// recorded as null — never 0, which silently folds into ledger totals as a real
// zero (the run5_gemini failure: usage absent → $0 recorded, total understated).
// Consumers: extract.mjs, agent.mjs, consolidate.mjs, normalize.mjs; and (2026-09-25
// T5) engine/tools/families_resolve.mjs, families_merge_pairs.mjs, build_family_language.mjs.

export function round4(x) {
  return Math.round(x * 10000) / 10000;
}

// Extract a usable usage object. Partial usage (one token count missing or
// non-numeric) is as unknown as no usage at all: pricing needs both.
export function usageOf(json) {
  const u = json && json.usage;
  const ok = u && typeof u === "object" &&
    Number.isFinite(u.prompt_tokens) && Number.isFinite(u.completion_tokens);
  return ok ? { prompt_tokens: u.prompt_tokens, completion_tokens: u.completion_tokens } : null;
}

// price: [usd_per_mtok_in, usd_per_mtok_out] or null for an unpriced model.
// Returns { usage, costUsd, usageMissing } — costUsd is null whenever the cost
// is unknown (usage unusable OR model unpriced), never 0-by-default.
export function costOf(json, price) {
  const usage = usageOf(json);
  if (!price) return { usage, costUsd: null, usageMissing: usage === null };
  if (!usage) return { usage: null, costUsd: null, usageMissing: true };
  const costUsd = round4(usage.prompt_tokens / 1e6 * price[0] + usage.completion_tokens / 1e6 * price[1]);
  return { usage, costUsd, usageMissing: false };
}

// Multi-round calls (engine/tools/families_resolve.mjs, handoff 2026-09-25 T5):
// summed usage is known only if EVERY round's usage is usable; one unusable
// round makes the total tokens and the cost null, never a partial sum.
export function costOfRounds(jsons, price) {
  const us = (jsons || []).map(usageOf);
  if (!us.length || us.some((u) => u === null)) return { usage: null, costUsd: null, usageMissing: true };
  const usage = us.reduce((a, u) => ({ prompt_tokens: a.prompt_tokens + u.prompt_tokens, completion_tokens: a.completion_tokens + u.completion_tokens }), { prompt_tokens: 0, completion_tokens: 0 });
  return costOf({ usage }, price);
}

// Ledger total: null costs are unknown, never 0. totalUsd is the priced floor
// (≥); unpricedCalls counts the entries whose cost is not a number.
export function ledgerTotal(runs) {
  let sum = 0, unpriced = 0;
  for (const r of runs || []) {
    if (r && typeof r.cost_usd === "number") sum += r.cost_usd;
    else unpriced++;
  }
  return { totalUsd: round4(sum), unpricedCalls: unpriced };
}

// Renders "≥ $X (N call(s) unpriced)" when any call is unpriced, else "$X".
export function formatLedgerTotal(t) {
  const total = t && typeof t.totalUsd === "number" ? t.totalUsd : 0;
  if (t && t.unpricedCalls) return "≥ $" + total.toFixed(4) + " (" + t.unpricedCalls + " call(s) unpriced)";
  return "$" + total.toFixed(4);
}
