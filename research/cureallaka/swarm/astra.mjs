#!/usr/bin/env node
// astra.mjs — Send the akathisia refinement (+ optional extra files) to
// GPT-6 Astra Max Effort via OpenRouter.  Saves the full response.
//
// Usage:
//   node swarm/astra.mjs                              # default: analyze the assembled paper
//   node swarm/astra.mjs --prompt "Your task here"     # custom task
//   node swarm/astra.mjs --prompt @file.txt            # read prompt from file
//   node swarm/astra.mjs --files paper1.pdf paper2.md  # ingest extra files (text only)
//   node swarm/astra.mjs --mode prompt-for-oe          # generate an OpenEvidence prompt
//   node swarm/astra.mjs --mode edit-sections          # directly edit/improve sections
//   node swarm/astra.mjs --mode adversarial            # adversarial stress-test
//   node swarm/astra.mjs --out custom-name.md          # custom output filename

import fs from "node:fs";
import path from "node:path";

const SWARM = path.join(process.cwd(), "swarm");
const PAPER = path.join(SWARM, "AKATHISIA_MECHANISTIC_REFINEMENT_COMPLETE.md");
const URL = "https://openrouter.ai/api/v1/chat/completions";
const LEDGER_PATH = path.join(SWARM, "ledger-astra.json");

const MODEL = "openai/gpt-6-astra";
const MAX_TOKENS = 32768;

// ───────────────── args ─────────────────

function parseArgs() {
  const args = process.argv.slice(2);
  const opts = { prompt: null, files: [], mode: "analyze", out: null };
  let i = 0;
  while (i < args.length) {
    if (args[i] === "--prompt" && args[i + 1]) {
      const val = args[++i];
      opts.prompt = val.startsWith("@")
        ? fs.readFileSync(val.slice(1), "utf8")
        : val;
    } else if (args[i] === "--files") {
      i++;
      while (i < args.length && !args[i].startsWith("--")) {
        opts.files.push(args[i++]);
      }
      continue;
    } else if (args[i] === "--mode" && args[i + 1]) {
      opts.mode = args[++i];
    } else if (args[i] === "--out" && args[i + 1]) {
      opts.out = args[++i];
    }
    i++;
  }
  return opts;
}

// ───────────────── built-in mode prompts ─────────────────

const MODES = {
  analyze: `You are reviewing a comprehensive mechanistic refinement of the Loonen & Stahl (2011) model of drug-induced akathisia. The document uses an evidence tier system: T1 = direct akathisia evidence, T2 = borrowed from adjacent conditions (RLS/PD/TD/DIP), T3 = mechanistic inference with no akathisia endpoint, INSUFFICIENT = genuine evidence gap.

Your task: Provide a deep, adversarial analysis. For each of the 8 layers and the 11 discriminating experiments:
1. What is the strongest objection a skeptical reviewer would raise?
2. Are any cited papers mischaracterized, or is there contradictory evidence the document doesn't address?
3. What is the single most important experiment or data point that would strengthen or refute each layer?
4. Where does the document's own evidence-tier assignment seem generous (e.g., T2 claims presented with T1 confidence)?

Be specific. Cite papers by author/year/journal. If you cannot verify a citation, say CANNOT VERIFY. Use the T1/T2/T3 system throughout your response. Do not be polite — be precise.`,

  "prompt-for-oe": `You are reviewing a comprehensive mechanistic refinement of the Loonen & Stahl (2011) model of drug-induced akathisia. Your job is NOT to evaluate it yourself, but to craft the single best prompt that could be given to another AI system (OpenEvidence Snow, a medical reasoning model with deep literature access and 5+ minute thinking time) to push this document further.

The prompt should:
1. Be self-contained — Snow will have the paper uploaded but no other context
2. Target the document's weakest joints (identify them yourself)
3. Ask Snow to do something this document hasn't already done (don't repeat the existing adversarial audit)
4. Focus on areas where Snow's literature access gives it an advantage (recent clinical data, trial registries, pharmacovigilance signals)
5. Be specific enough that Snow can't give a generic review

Output the prompt as a ready-to-paste block, preceded by a 2-paragraph explanation of your strategy.`,

  "edit-sections": `You are reviewing a comprehensive mechanistic refinement of the Loonen & Stahl (2011) model of drug-induced akathisia. Your task is to identify and directly rewrite the weakest sections.

Rules:
1. Only rewrite sections that have a concrete, fixable problem — don't touch what's working
2. For each rewrite, state what was wrong and why your version is better
3. Maintain the T1/T2/T3 evidence tier system and the INSUFFICIENT discipline
4. Maintain the acute/tardive/withdrawal/chronic distinction
5. Every citation needs author, journal, year, and DOI/PMID where you can provide them
6. Mark any new claims with their correct evidence tier
7. Format as drop-in replacement text with clear section markers

Output: a list of sections to fix (with one-line rationale each), then the rewritten text for each.`,

  adversarial: `You are the most hostile reviewer this document will face. Your job is to find the argument that, if true, would collapse the most load-bearing parts of the 8-layer model simultaneously.

For each attack vector you identify:
1. State the claim you are attacking
2. State the evidence or logic that undermines it
3. State what would happen to the rest of the model if this attack succeeds
4. Rate your confidence in the attack (HIGH / MEDIUM / LOW) with justification

Focus on:
- Assumptions shared across multiple layers (if one falls, several fall)
- The weakest cited evidence that supports the strongest claims
- Internal contradictions between layers
- Claims that are unfalsifiable as stated
- The gap between what the tier system promises and what the prose delivers

Do not attack straw men. Attack the strongest version of each claim, then show it still fails.`,
};

// ───────────────── ledger ─────────────────

function readLedger() {
  try {
    return JSON.parse(fs.readFileSync(LEDGER_PATH, "utf8"));
  } catch {
    return { runs: [], totalCostUsd: 0 };
  }
}

function writeLedger(l) {
  fs.writeFileSync(LEDGER_PATH, JSON.stringify(l, null, 2) + "\n");
}

function recordRun(run) {
  const l = readLedger();
  l.runs.push(run);
  l.totalCostUsd = l.runs.reduce((s, r) => s + (r.costUsd || 0), 0);
  writeLedger(l);
  return l;
}

// ───────────────── main ─────────────────

async function main() {
  const key = process.env.OPENROUTER_API_KEY;
  if (!key) {
    console.error("ERROR: OPENROUTER_API_KEY not set.");
    process.exit(1);
  }

  const opts = parseArgs();
  const systemPrompt = opts.prompt || MODES[opts.mode] || MODES.analyze;

  // Build the user message with the paper + any extra files
  let userContent = "";

  if (fs.existsSync(PAPER)) {
    const paperText = fs.readFileSync(PAPER, "utf8");
    userContent += `<document name="akathisia-mechanistic-refinement-complete">\n${paperText}\n</document>\n\n`;
    console.error(`[astra] Loaded paper: ${(paperText.length / 1024).toFixed(0)} KB`);
  } else {
    console.error(`[astra] WARNING: ${PAPER} not found. Proceeding with extra files only.`);
  }

  for (const f of opts.files) {
    const p = path.resolve(f);
    if (!fs.existsSync(p)) {
      console.error(`[astra] WARNING: ${f} not found, skipping.`);
      continue;
    }
    const text = fs.readFileSync(p, "utf8");
    const name = path.basename(f);
    userContent += `<document name="${name}">\n${text}\n</document>\n\n`;
    console.error(`[astra] Loaded extra file: ${name} (${(text.length / 1024).toFixed(0)} KB)`);
  }

  if (!userContent.trim()) {
    console.error("ERROR: No content to send.");
    process.exit(1);
  }

  userContent += "Analyze the above document(s) according to your instructions.";

  const messages = [
    { role: "system", content: systemPrompt },
    { role: "user", content: userContent },
  ];

  const body = {
    model: MODEL,
    max_tokens: MAX_TOKENS,
    messages,
    reasoning_effort: "high",
    provider: {
      order: ["OpenAI"],
      require_parameters: true,
    },
  };

  console.error(`[astra] Sending to ${MODEL} (max effort)...`);
  console.error(`[astra] Mode: ${opts.prompt ? "custom prompt" : opts.mode}`);
  console.error(`[astra] This may take several minutes with max reasoning.\n`);

  const start = Date.now();

  const res = await fetch(URL, {
    method: "POST",
    headers: {
      Authorization: "Bearer " + key,
      "Content-Type": "application/json",
      "HTTP-Referer": "https://localhost/akathisia-astra",
      "X-Title": "akathisia-astra-max-effort",
    },
    body: JSON.stringify(body),
  });

  const elapsed = ((Date.now() - start) / 1000).toFixed(1);

  if (!res.ok) {
    const errText = await res.text().catch(() => "");
    console.error(`[astra] ERROR ${res.status}: ${errText.slice(0, 500)}`);
    process.exit(1);
  }

  const json = await res.json();
  const choice = json?.choices?.[0];
  if (!choice) {
    console.error("[astra] ERROR: No choice in response.");
    console.error(JSON.stringify(json, null, 2).slice(0, 500));
    process.exit(1);
  }

  const text = choice.message?.content || "";
  const usage = json.usage || {};
  const inTok = usage.prompt_tokens || 0;
  const outTok = usage.completion_tokens || 0;
  const costUsd = (inTok / 1e6) * 10.0 + (outTok / 1e6) * 50.0;

  // Save output
  const ts = new Date().toISOString().replace(/[:.]/g, "-").slice(0, 19);
  const outName = opts.out || `astra-${opts.mode}-${ts}.md`;
  const outPath = path.join(SWARM, outName);
  const header = [
    `<!-- GPT-6 Astra Max Effort — ${new Date().toISOString()} -->`,
    `<!-- Mode: ${opts.prompt ? "custom" : opts.mode} | Tokens: ${inTok} in / ${outTok} out | Cost: $${costUsd.toFixed(2)} | Time: ${elapsed}s -->`,
    `<!-- Model: ${json.model || MODEL} | Finish: ${choice.finish_reason} -->`,
    "",
  ].join("\n");

  fs.writeFileSync(outPath, header + text + "\n");

  // Record in ledger
  const ledger = recordRun({
    ts: new Date().toISOString(),
    mode: opts.prompt ? "custom" : opts.mode,
    model: json.model || MODEL,
    inputTokens: inTok,
    outputTokens: outTok,
    costUsd,
    elapsedSec: parseFloat(elapsed),
    outFile: outName,
    finishReason: choice.finish_reason,
  });

  console.error(`\n[astra] Done in ${elapsed}s`);
  console.error(`[astra] Tokens: ${inTok.toLocaleString()} in / ${outTok.toLocaleString()} out`);
  console.error(`[astra] Cost: $${costUsd.toFixed(2)} (session total: $${ledger.totalCostUsd.toFixed(2)})`);
  console.error(`[astra] Output: ${outPath}`);

  // Also print to stdout for piping
  process.stdout.write(text);
}

main().catch((e) => {
  console.error("[astra] FATAL:", e.message);
  process.exit(1);
});
