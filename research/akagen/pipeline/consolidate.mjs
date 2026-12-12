#!/usr/bin/env node
// consolidate.mjs — akagen stage 2.5b: conservative merge of canonical mechanism
// entries that are clearly the same mechanism under different names. Guardrails
// in prompts/consolidate_v1.md: no cross-state merges, no cross-direction merges,
// merge_into must be an existing entry name.
//
//   node pipeline/consolidate.mjs --run runs/<ts>_pilot [--model google/gemini-3.8-flash]
//
// Output: runs/<ts>/consolidated.json — {merges: [{id, merge_into}]}
// aggregate.py applies it after normalized.json.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { costOf } from "./lib/cost.mjs";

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
  const consensus = JSON.parse(fs.readFileSync(path.join(runDir, "consensus.json"), "utf8").replace(/^\uFEFF/, ""));
  const prompt = fs.readFileSync(path.join(WING, "prompts", "consolidate_v1.md"), "utf8").trim();

  const entries = consensus.clusters.map(c => ({
    id: c.name, system: c.system, target: c.target || "",
    direction: c.direction || "", explains: (c.explains || []).join("; "),
  }));
  const listing = entries.map((e, i) =>
    (i + 1) + ". " + e.id + "\n   system: " + e.system + " | direction: " + e.direction + " | target: " + e.target + " | explains: " + e.explains
  ).join("\n");

  const res = await fetch(URL, {
    method: "POST",
    headers: { Authorization: "Bearer " + key, "Content-Type": "application/json",
      "HTTP-Referer": "https://localhost/akagen", "X-Title": "akagen-consolidate" },
    body: JSON.stringify({ model: opts.model, max_tokens: 16384, temperature: 0, messages: [
      { role: "system", content: prompt },
      { role: "user", content: "ENTRIES (" + entries.length + "):\n\n" + listing },
    ] }),
  });
  if (!res.ok) {
    console.error("[consolidate] ERROR " + res.status + ": " + (await res.text().catch(() => "")).slice(0, 400));
    process.exit(1);
  }
  const json = await res.json();
  if (opts.debug) fs.writeFileSync(path.join(runDir, "consolidated.raw.json"), JSON.stringify(json, null, 2));
  const choice = json?.choices?.[0];
  let content = choice?.message?.content || "";
  if (!content.trim() && choice?.message?.reasoning) content = String(choice.message.reasoning);

  let merges = null;
  let t = content.trim().replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "");
  const first = t.indexOf("["), last = t.lastIndexOf("]");
  if (first !== -1 && last > first) {
    try { merges = JSON.parse(t.slice(first, last + 1)); } catch {}
  }
  if (!Array.isArray(merges)) merges = salvageObjects(content).filter(o => o && o.id && o.merge_into);

  const names = new Set(entries.map(e => e.id));
  const valid = (Array.isArray(merges) ? merges : []).filter(m =>
    typeof m.id === "string" && typeof m.merge_into === "string" &&
    names.has(m.id) && names.has(m.merge_into) && m.id !== m.merge_into);

  const price = PRICING[opts.model] || [1, 5];
  // Null-not-zero (handoff T1, 2026-09-23): no usable `usage` -> unknown cost.
  const { costUsd, usageMissing } = costOf(json, price);
  const doc = {
    model: json.model || opts.model,
    created_at_utc: new Date().toISOString(),
    entries: entries.length,
    merges_proposed: Array.isArray(merges) ? merges.length : 0,
    merges_valid: valid.length,
    cost_usd: costUsd,
    ...(usageMissing ? { usage_missing: true } : {}),
    merges: valid,
  };
  fs.writeFileSync(path.join(runDir, "consolidated.json"), JSON.stringify(doc, null, 2) + "\n");
  console.log(JSON.stringify({ entries: doc.entries, merges_proposed: doc.merges_proposed, merges_valid: doc.merges_valid, cost_usd: doc.cost_usd }));
}

main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
