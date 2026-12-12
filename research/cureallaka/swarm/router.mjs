// router.mjs -- multi-model OpenRouter client with tiered routing.
//
// Replaces aka/lab/ox.mjs's single-model binding. Each pass declares a tier,
// the tier maps to a model, and the router handles rate limits, retries, and
// cost tracking per tier. The ledger is the single source of truth for spend.

import fs from "node:fs";
import path from "node:path";

// ======================== MODEL TIERS ========================
// Tier assignment per ORCHESTRATION.md §3:
//   Pass B (Ground)     -> cheap:  high volume, mechanical
//   Pass C (Falsify)    -> mid:    adversarial reasoning
//   Pass D (Interact)   -> mid:    cross-pathway reasoning
//   Pass E (Discriminate) -> expensive: deep synthesis
//   Synthesis           -> frontier: final consolidation
//
// Override any tier with env vars: TIER_CHEAP=model-id, etc.
const TIERS = {
  cheap: {
    model: process.env.TIER_CHEAP || "z-ai/glm-5.3-flash",
    maxTokens: 16384, // raised from 4096: reasoning-heavy cheap models (deepseek-v4.1-flash) truncated Pass B JSON mid-array at 4096; real cost impact <$1 for the ~106 id-bearing pathways
    rpmCap: 30,
    costPerMInput: 0.15,   // maintainer ruling 2026-10-02 (close-out): GLM 5.3 Flash is not free on OpenRouter — $0.15 in / $0.50 out per Mtok
    costPerMOutput: 0.50,
  },
  mid: {
    model: process.env.TIER_MID || "anthropic/claude-opus-5.5",
    maxTokens: 8192,
    rpmCap: 15,
    costPerMInput: 4.0,    // maintainer ruling 2026-10-02 (close-out): "…" is program-wide — mid is Opus 5.5 at $4 in / $20 out per Mtok
    costPerMOutput: 20.0,
  },
  expensive: {
    model: process.env.TIER_EXPENSIVE || "openai/gpt-6-astra",
    maxTokens: 8192,
    rpmCap: 10,
    costPerMInput: 10.0,
    costPerMOutput: 50.0,
  },
  frontier: {
    model: process.env.TIER_FRONTIER || "openai/gpt-6-astra",
    maxTokens: 16384,
    rpmCap: 5,
    costPerMInput: 10.0,
    costPerMOutput: 50.0,
  },
};

const URL = "https://openrouter.ai/api/v1/chat/completions";
const LEDGER_PATH = path.join(process.cwd(), "swarm", "ledger.json");

// ======================== LEDGER ========================

const today = () => new Date().toISOString().slice(0, 10);

function readLedger() {
  try {
    const l = JSON.parse(fs.readFileSync(LEDGER_PATH, "utf8"));
    if (l.day === today()) return l;
  } catch { /* absent or stale */ }
  return { day: today(), tiers: {}, totalCostUsd: 0 };
}

function writeLedger(l) {
  fs.mkdirSync(path.dirname(LEDGER_PATH), { recursive: true });
  fs.writeFileSync(LEDGER_PATH, JSON.stringify(l, null, 2) + "\n");
}

function recordUsage(tier, usage) {
  const l = readLedger();
  if (!l.tiers[tier]) l.tiers[tier] = { requests: 0, inputTokens: 0, outputTokens: 0, costUsd: 0 };
  const t = l.tiers[tier];
  const cfg = TIERS[tier] || TIERS.mid;
  const inTok = usage?.prompt_tokens || 0;
  const outTok = usage?.completion_tokens || 0;
  const cost = (inTok / 1e6) * cfg.costPerMInput + (outTok / 1e6) * cfg.costPerMOutput;
  t.requests += 1;
  t.inputTokens += inTok;
  t.outputTokens += outTok;
  t.costUsd += cost;
  l.totalCostUsd = Object.values(l.tiers).reduce((s, x) => s + x.costUsd, 0);
  writeLedger(l);
  return { cost, totalCost: l.totalCostUsd };
}

export function getLedger() { return readLedger(); }

// ======================== RATE LIMITING ========================

const lastHits = new Map();
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function throttle(tier) {
  const cfg = TIERS[tier] || TIERS.mid;
  const gap = Math.ceil(60000 / cfg.rpmCap);
  const prev = lastHits.get(tier) || 0;
  const wait = prev + gap - Date.now();
  if (wait > 0) {
    process.stderr.write(`  [router/${tier}] RPM throttle, sleeping ${Math.ceil(wait / 1000)}s\n`);
    await sleep(wait);
  }
  lastHits.set(tier, Date.now());
}

// ======================== BUDGET CAP ========================

const MAX_COST_USD = Number(process.env.SWARM_BUDGET_USD || 500);

function checkBudget() {
  const l = readLedger();
  if (l.totalCostUsd >= MAX_COST_USD) {
    throw new Error(
      `BUDGET EXHAUSTED: $${l.totalCostUsd.toFixed(2)} / $${MAX_COST_USD}. ` +
      `Set SWARM_BUDGET_USD higher to continue.`
    );
  }
}

// ======================== CHAT ========================

export async function chat(opts = {}) {
  const { messages, tier = "mid", tools, toolChoice, maxTokens, temperature, signal, responseFormat,
          reasoning, provider, seed, usageInclude } = opts;
  const key = process.env.OPENROUTER_API_KEY;
  if (!key) throw new Error("OPENROUTER_API_KEY is not set.");

  const cfg = TIERS[tier] || TIERS.mid;
  checkBudget();

  const body = {
    model: cfg.model,
    max_tokens: maxTokens || cfg.maxTokens,
    messages,
    ...(tools ? { tools, tool_choice: toolChoice || "auto" } : {}),
    ...(temperature != null ? { temperature } : {}),
    ...(responseFormat ? { response_format: responseFormat } : {}),
    // Optional pass-throughs (2026-10-04, for registered panel seats: reasoning effort, provider
    // pinning, seed, OpenRouter usage accounting). When a caller passes none of them the request
    // body is byte-identical to before (swarm/test-router-passthrough.mjs checks this).
    ...(reasoning ? { reasoning } : {}),
    ...(provider ? { provider } : {}),
    ...(seed != null ? { seed } : {}),
    ...(usageInclude ? { usage: { include: true } } : {}),
  };

  for (let attempt = 0; attempt < 5; attempt++) {
    await throttle(tier);

    const res = await fetch(URL, {
      method: "POST",
      signal,
      headers: {
        Authorization: "Bearer " + key,
        "Content-Type": "application/json",
        "HTTP-Referer": "https://localhost/akathisia-swarm",
        "X-Title": "akathisia-swarm-orchestrator",
      },
      body: JSON.stringify(body),
    });

    if (res.status === 429 || res.status >= 500) {
      const ra = Number(res.headers.get("retry-after"));
      const backoff = Number.isFinite(ra) && ra > 0 ? ra * 1000 : Math.min(30000, 2 ** attempt * 1500);
      process.stderr.write(`  [router/${tier}] ${res.status}, retrying in ${Math.ceil(backoff / 1000)}s (attempt ${attempt + 1}/5)\n`);
      await sleep(backoff);
      continue;
    }

    const json = await res.json().catch(() => null);
    if (!res.ok) {
      throw new Error(`OpenRouter ${res.status} [${cfg.model}]: ${String(JSON.stringify(json)).slice(0, 400)}`);
    }

    const choice = json?.choices?.[0];
    if (!choice) throw new Error("No choice in response: " + String(JSON.stringify(json)).slice(0, 300));

    const billing = recordUsage(tier, json.usage);
    return {
      message: choice.message,
      finishReason: choice.finish_reason,
      usage: json.usage,
      cost: billing.cost,
      totalCost: billing.totalCost,
      model: cfg.model,
      tier,
      servedModel: json.model ?? null,       // what OpenRouter says actually answered
      servedProvider: json.provider ?? null, // which provider endpoint served the call
    };
  }
  throw new Error("OpenRouter: retries exhausted for tier " + tier);
}

export function parseJsonLoose(text) {
  if (typeof text !== "string" || !text.trim()) return null;
  const fenced = /```(?:json)?\s*([\s\S]*?)```/i.exec(text);
  const candidates = [fenced?.[1], text].filter(Boolean);
  for (const c of candidates) {
    try { return JSON.parse(c.trim()); } catch { /* try next */ }
    const span = /[{[][\s\S]*[}\]]/.exec(c);
    if (span) { try { return JSON.parse(span[0]); } catch { /* fall through */ } }
  }
  return null;
}

export { TIERS };
