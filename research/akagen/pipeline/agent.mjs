#!/usr/bin/env node
// agent.mjs — akagen's subagent runner. Delegates a design/implementation task
// to GPT-6 Astra via OpenRouter with full context files, ledgered like every
// other model call in this wing (AGENTS.md rule 6: scripts invoke models; the
// human or a harness session integrates their output).
//
//   node pipeline/agent.mjs --prompt prompts/design_graph_v1.md \
//        --file pipeline/build_map.py --file runs/2026-09-20_pilot/consensus.json \
//        --out runs/2026-09-20_pilot/astra_design.md
//
// The prompt file is the system message; --file contents are appended as named
// documents. effort: high; max output 32k tokens.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
// cost.mjs factored out of the extract/agent paths (2bb1de3); agent.mjs's own
// import was lost in that move and the next agent run crashed on it
// (measured 2026-10-02: "ReferenceError: costOf is not defined") — restored.
import { costOf, ledgerTotal, formatLedgerTotal } from "./lib/cost.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..");
const URL = "https://openrouter.ai/api/v1/chat/completions";
const MODEL = process.env.AKAGEN_AGENT_MODEL || "openai/gpt-6-astra";
const PRICING = { "openai/gpt-6-astra": [10.0, 50.0], "google/gemini-3.8-flash": [0.75, 3.75] };

function parseArgs() {
  const a = process.argv.slice(2);
  const o = { files: [], max: 32768 };
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--prompt") o.prompt = a[++i];
    else if (a[i] === "--file") o.files.push(a[++i]);
    else if (a[i] === "--out") o.out = a[++i];
    else if (a[i] === "--max") o.max = parseInt(a[++i], 10);
    else if (a[i] === "--debug") o.debug = true;
  }
  if (!o.prompt) { console.error("ERROR: --prompt required"); process.exit(1); }
  return o;
}

async function main() {
  const opts = parseArgs();
  const key = process.env.OPENROUTER_API_KEY;
  if (!key) { console.error("ERROR: OPENROUTER_API_KEY not set"); process.exit(1); }

  const system = fs.readFileSync(path.resolve(opts.prompt), "utf8").trim();
  let user = "";
  for (const f of opts.files) {
    const p = path.resolve(f);
    const text = fs.readFileSync(p, "utf8").replace(/^\uFEFF/, "");
    user += '<document name="' + path.basename(p) + '">\n' + text + "\n</document>\n\n";
    console.error("[agent] context: " + path.basename(p) + " (" + (text.length / 1024).toFixed(0) + " KB)");
  }
  user += user ? "Work on the document(s) above according to your instructions." : "Proceed according to your instructions.";

  const body = {
    model: MODEL, max_tokens: opts.max, messages: [
      { role: "system", content: system },
      { role: "user", content: user },
    ],
    reasoning_effort: "high", provider: { order: ["OpenAI"], require_parameters: true },
  };

  console.error("[agent] " + MODEL + " | prompt " + system.length + " chars | ctx " + user.length + " chars | max_out " + opts.max);
  const t0 = Date.now();
  const res = await fetch(URL, {
    method: "POST",
    headers: { Authorization: "Bearer " + key, "Content-Type": "application/json",
      "HTTP-Referer": "https://localhost/akagen", "X-Title": "akagen-agent" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    console.error("[agent] ERROR " + res.status + ": " + (await res.text().catch(() => "")).slice(0, 600));
    process.exit(1);
  }
  const json = await res.json();
  if (opts.debug) fs.writeFileSync(path.resolve((opts.out || "agent-out.md") + ".raw.json"), JSON.stringify(json, null, 2));
  const choice = json?.choices?.[0];
  const text = choice?.message?.content || "";
  const price = PRICING[MODEL] || [10, 50];
  // Null-not-zero (handoff T1, 2026-09-23): no usable `usage` -> unknown cost.
  const { usage, costUsd, usageMissing } = costOf(json, price);
  const elapsed = ((Date.now() - t0) / 1000).toFixed(1);

  const outPath = path.resolve(opts.out || ("agent-" + new Date().toISOString().replace(/[:.]/g, "-").slice(0, 19) + ".md"));
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  const header = "<!-- akagen agent | " + (json.model || MODEL) + " | " + new Date().toISOString() +
    " | tokens " + (usage ? usage.prompt_tokens + " in / " + usage.completion_tokens + " out" : "unknown (usage_missing)") +
    " | " + (costUsd == null ? "unpriced" : "$" + costUsd.toFixed(2)) +
    " | " + elapsed + "s | finish " + choice?.finish_reason + " -->\n\n";
  fs.writeFileSync(outPath, header + text + "\n");

  const ledgerPath = path.join(WING, "runs", "agent-ledger.json");
  let ledger = { runs: [], total_cost_usd: 0 };
  try { ledger = JSON.parse(fs.readFileSync(ledgerPath, "utf8")); } catch {}
  ledger.runs.push({ ts: new Date().toISOString(), task: path.basename(opts.prompt), model: json.model || MODEL, cost_usd: costUsd, ...(usageMissing ? { usage_missing: true } : {}), out: path.basename(outPath) });
  const total = ledgerTotal(ledger.runs); // null costs stay unknown: total is a floor (≥)
  ledger.total_cost_usd = total.totalUsd;
  if (total.unpricedCalls) ledger.unpriced_calls = total.unpricedCalls;
  else delete ledger.unpriced_calls;
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2) + "\n");

  console.log(JSON.stringify({ out: outPath, chars: text.length, finish: choice?.finish_reason, cost_usd: costUsd, ledger_total: formatLedgerTotal(total), elapsed_sec: +elapsed }));
}

main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
