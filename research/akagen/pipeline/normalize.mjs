#!/usr/bin/env node
// normalize.mjs — akagen stage 2.5: canonical-name assignment across runs.
// Different runs phrase the same mechanism differently; this pass assigns one
// canonical name per distinct mechanism so the deterministic aggregator can
// collapse them. Chosen per AGENTS.md: a false SPLIT is recoverable, a false
// MERGE poisons the consensus — the prompt tells the model to keep unsure
// variants separate.
//
//   node pipeline/normalize.mjs --run runs/<ts>_pilot [--model google/gemini-3.8-flash]
//
// Output: runs/<ts>/normalized.json  (assignments aligned with claims order)

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { round4 } from "./lib/cost.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..");
const URL = "https://openrouter.ai/api/v1/chat/completions";
const PRICING = { "google/gemini-3.8-flash": [0.75, 3.75], "openai/gpt-6-astra": [10.0, 50.0] };

function parseArgs() {
  const a = process.argv.slice(2);
  const o = { model: "google/gemini-3.8-flash", debug: false };
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--run") o.run = a[++i];
    else if (a[i] === "--model") o.model = a[++i];
    else if (a[i] === "--debug") o.debug = true;
  }
  if (!o.run) { console.error("ERROR: --run required"); process.exit(1); }
  return o;
}

function salvageObjects(text) {
  const objs = [];
  let depth = 0, start = -1, inStr = false, esc = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (inStr) {
      if (esc) esc = false;
      else if (ch === "\\") esc = true;
      else if (ch === '"') inStr = false;
      continue;
    }
    if (ch === '"') { inStr = true; continue; }
    if (ch === "{") { if (depth === 0) start = i; depth++; }
    else if (ch === "}") {
      depth--;
      if (depth === 0 && start !== -1) {
        try { objs.push(JSON.parse(text.slice(start, i + 1))); } catch {}
        start = -1;
      }
    }
  }
  return objs;
}

async function main() {
  const opts = parseArgs();
  const key = process.env.OPENROUTER_API_KEY;
  if (!key) { console.error("ERROR: OPENROUTER_API_KEY not set"); process.exit(1); }
  const runDir = path.join(WING, opts.run);
  const prompt = fs.readFileSync(path.join(WING, "prompts", "normalize_v1.md"), "utf8").trim();

  const files = fs.readdirSync(path.join(runDir, "claims")).filter(f => f.endsWith(".json")).sort();
  const variants = [];
  for (const f of files) {
    const payload = JSON.parse(fs.readFileSync(path.join(runDir, "claims", f), "utf8").replace(/^\uFEFF/, ""));
    for (const c of payload.claims) {
      variants.push({ label: payload.label, name: c.name || c.compound || "", target: c.target || "", system: c.system || c.action || "", direction: c.direction || c.direction_fit || "" });
    }
  }
  const listing = variants.map((v, i) =>
    (i + 1) + " | " + v.label + " | " + v.name + " | target: " + v.target + " | " + v.system + " | " + v.direction
  ).join("\n");

  const body = { model: opts.model, max_tokens: 32768, temperature: 0, messages: [
    { role: "system", content: prompt },
    { role: "user", content: "VARIANTS (" + variants.length + "):\n\n" + listing },
  ] };

  console.error("[normalize] " + variants.length + " variants -> " + opts.model);
  const t0 = Date.now();

  async function callModel(userContent) {
    const res = await fetch(URL, {
      method: "POST",
      headers: { Authorization: "Bearer " + key, "Content-Type": "application/json",
        "HTTP-Referer": "https://localhost/akagen", "X-Title": "akagen-normalize" },
      body: JSON.stringify({ ...body, messages: [
        { role: "system", content: prompt },
        { role: "user", content: userContent },
      ] }),
    });
    if (!res.ok) {
      console.error("[normalize] ERROR " + res.status + ": " + (await res.text().catch(() => "")).slice(0, 400));
      process.exit(1);
    }
    return res.json();
  }

  function extractAssigns(json) {
    const choice = json?.choices?.[0];
    let content = choice?.message?.content || "";
    if (!content.trim() && choice?.message?.reasoning) content = String(choice.message.reasoning);
    let assigns = null;
    let t = content.trim().replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "");
    const first = t.indexOf("["), last = t.lastIndexOf("]");
    if (first !== -1 && last > first) {
      try { assigns = JSON.parse(t.slice(first, last + 1)); } catch {}
    }
    if (!Array.isArray(assigns) || !assigns.length) {
      assigns = salvageObjects(content).filter(o => o && typeof o.i === "number" && o.canonical);
    }
    return { assigns: Array.isArray(assigns) ? assigns : [], finish: choice?.finish_reason || null, usage: json.usage ?? null };
  }

  // Round 1, then up to 3 continuation rounds for uncovered variants — some
  // models stop early mid-list; a false gap is repaired by re-asking only the
  // missing numbers.
  const byIdx = new Map();
  // Null-not-zero (handoff T1, 2026-09-23): token counts accumulate only from
  // rounds that reported usable usage; any unpriced round makes the whole cost
  // unknown (null), never a partial 0.
  let usage = { prompt_tokens: 0, completion_tokens: 0 }, unpricedRounds = 0, finish = null, firstJson = null;
  let pending = variants.map((_, i) => i + 1);
  for (let round = 0; round < 4 && pending.length; round++) {
    const lines = pending.map(i => {
      const v = variants[i - 1];
      return i + " | " + v.label + " | " + v.name + " | target: " + v.target + " | " + v.system + " | " + v.direction;
    }).join("\n");
    const msg = round === 0
      ? "VARIANTS (" + variants.length + "):\n\n" + listing
      : "Continue assigning. These variant numbers are still missing from your previous answer:\n\n" + lines;    const j = await callModel(msg);
    if (!firstJson) firstJson = j;
    const { assigns, finish: fr, usage: u } = extractAssigns(j);
    finish = fr;
    if (u && Number.isFinite(u.prompt_tokens) && Number.isFinite(u.completion_tokens)) {
      usage.prompt_tokens += u.prompt_tokens;
      usage.completion_tokens += u.completion_tokens;
    } else unpricedRounds++;
    for (const a of assigns) {
      if (typeof a.i === "number" && a.canonical && !byIdx.has(a.i)) byIdx.set(a.i, String(a.canonical).trim());
    }
    pending = pending.filter(i => !byIdx.has(i));
    console.error("[normalize] round " + round + ": covered " + byIdx.size + "/" + variants.length);
  }
  let covered = 0;
  const out = [];
  for (let i = 0; i < variants.length; i++) {
    const v = variants[i];
    const canonical = (byIdx.get(i + 1) || v.name || "").trim();
    if (byIdx.has(i + 1)) covered++;
    out.push({ i, label: v.label, variant_name: v.name, canonical });
  }
  const price = PRICING[opts.model] || [1, 5];
  const costUsd = unpricedRounds
    ? null // some round(s) unpriced -> total unknown, not a partial sum
    : round4(usage.prompt_tokens / 1e6 * price[0] + usage.completion_tokens / 1e6 * price[1]);
  const doc = {
    model: (firstJson && firstJson.model) || opts.model,
    created_at_utc: new Date().toISOString(),
    variants: variants.length,
    covered: covered,
    coverage: Math.round(covered / variants.length * 1000) / 1000,
    finish_reason: finish,
    cost_usd: costUsd,
    ...(unpricedRounds ? { usage_missing: true, unpriced_calls: unpricedRounds } : {}),
    assignments: out,
  };
  fs.writeFileSync(path.join(runDir, "normalized.json"), JSON.stringify(doc, null, 2) + "\n");
  const distinct = new Set(out.map(o => o.canonical.toLowerCase())).size;
  console.log(JSON.stringify({ variants: variants.length, covered, distinct_canonical: distinct, cost_usd: doc.cost_usd, out: path.join(runDir, "normalized.json") }));
}

main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
