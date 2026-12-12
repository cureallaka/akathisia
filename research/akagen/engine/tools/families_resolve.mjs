#!/usr/bin/env node
// families_resolve.mjs — the family-resolution model pass (Phase 1 step 1,
// handoff §5.1: deterministic seed → model refinement). Reads the seed groups
// + pooled canonicals produced by build_families.mjs, asks the resolver to
// assign every canonical entry to a mechanism family (guardrails in
// prompts/families_resolve_v1.md), and writes ledger/families_work/resolved.json.
// Deterministic script invoking one temperature-0 model call with continuation
// rounds for uncovered entries (same pattern as pipeline/normalize.mjs).
//
//   node engine/tools/families_resolve.mjs [--model google/gemini-3.8-flash]
//
// Zero OE asks; OpenRouter spend logged below (handoff budget: < $0.50 total).
import fs from "node:fs";
import path from "node:path";
import { WORK } from "../lib/families.mjs";
import { costOfRounds } from "../../pipeline/lib/cost.mjs";

const URL = "https://openrouter.ai/api/v1/chat/completions";
const PRICING = { "google/gemini-3.8-flash": [0.75, 3.75] };

function salvageObjects(text) {
  const objs = [];
  let depth = 0, start = -1, inStr = false, esc = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (inStr) { if (esc) esc = false; else if (ch === "\\") esc = true; else if (ch === '"') inStr = false; continue; }
    if (ch === '"') { inStr = true; continue; }
    if (ch === "{") { if (depth === 0) start = i; depth++; }
    else if (ch === "}") { depth--; if (depth === 0 && start !== -1) { try { objs.push(JSON.parse(text.slice(start, i + 1))); } catch { } start = -1; } }
  }
  return objs;
}

function extractAssigns(content) {
  let assigns = null;
  const t = content.trim().replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "");
  const first = t.indexOf("["), last = t.lastIndexOf("]");
  if (first !== -1 && last > first) { try { assigns = JSON.parse(t.slice(first, last + 1)); } catch { } }
  if (!Array.isArray(assigns) || !assigns.length) assigns = salvageObjects(content).filter((o) => o && typeof o.i === "number" && o.family);
  return Array.isArray(assigns) ? assigns : [];
}

async function main() {
  const model = process.argv.includes("--model") ? process.argv[process.argv.indexOf("--model") + 1] : "google/gemini-3.8-flash";
  const key = process.env.OPENROUTER_API_KEY;
  if (!key) { console.error("ERROR: OPENROUTER_API_KEY not set"); process.exit(1); }
  const prompt = fs.readFileSync(path.join(WORK, "..", "..", "..", "prompts", "families_resolve_v3.md"), "utf8").trim();
  const poolDoc = JSON.parse(fs.readFileSync(path.join(WORK, "consensus.json"), "utf8").replace(/^\uFEFF/, ""));
  const seedDoc = JSON.parse(fs.readFileSync(path.join(WORK, "seed_groups.json"), "utf8").replace(/^\uFEFF/, ""));
  const entries = poolDoc.clusters;
  // listing: entries numbered globally; seed-group membership shown as a hint
  const groupOf = new Map();
  seedDoc.groups.forEach((g, gi) => { for (const m of g.members) groupOf.set(m.toLowerCase(), gi + 1); });
  const lines = entries.map((e, i) => `${i + 1} | system ${e.system} | direction ${e.direction} | target: ${e.target || "none"} | group hint g${groupOf.get(e.name.toLowerCase()) ?? "-"} | ${e.name}`);
  const listing = lines.join("\n");

  const call = async (userContent) => {
    const res = await fetch(URL, {
      method: "POST",
      headers: { Authorization: "Bearer " + key, "Content-Type": "application/json", "HTTP-Referer": "https://localhost/akagen", "X-Title": "akagen-families-resolve" },
      body: JSON.stringify({ model, max_tokens: 32768, temperature: 0, messages: [
        { role: "system", content: prompt },
        { role: "user", content: userContent },
      ] }),
    });
    if (!res.ok) { console.error("[resolve] ERROR " + res.status + ": " + (await res.text().catch(() => "")).slice(0, 400)); process.exit(1); }
    return res.json();
  };

  const byIdx = new Map();
  const responses = []; // every round's response, for null-not-zero cost (pipeline/lib/cost.mjs)
  let finish = null, firstModel = null;
  let pending = entries.map((_, i) => i + 1);
  for (let round = 0; round < 4 && pending.length; round++) {
    const msg = round === 0
      ? `ENTRIES (${entries.length}) — numbered; group hints g<n> are name-similarity pre-clusters, often wrong:\n\n${listing}`
      : `Continue assigning. These entry numbers are still missing from your previous answer:\n\n${pending.map((i) => lines[i - 1]).join("\n")}`;
    const j = await call(msg);
    if (!firstModel) firstModel = j.model || model;
    finish = j.choices?.[0]?.finish_reason ?? finish;
    responses.push(j);
    for (const a of extractAssigns(j.choices?.[0]?.message?.content || j.choices?.[0]?.message?.reasoning || "")) {
      if (typeof a.i === "number" && a.family && !byIdx.has(a.i)) byIdx.set(a.i, String(a.family).trim());
    }
    pending = pending.filter((i) => !byIdx.has(i));
    console.error(`[resolve] round ${round}: covered ${byIdx.size}/${entries.length}`);
  }
  const assignments = entries.map((e, i) => ({ i: i + 1, entry: e.name, family: byIdx.get(i + 1) || "" }));
  const covered = assignments.filter((a) => a.family).length;
  const distinct = new Set(assignments.filter((a) => a.family).map((a) => a.family.toLowerCase())).size;
  const price = PRICING[model] || [1, 5];
  const { costUsd, usageMissing } = costOfRounds(responses, price); // null when any round lacks usage
  const doc = {
    model: firstModel || model, created_at_utc: new Date().toISOString(), entries: entries.length,
    covered, coverage: Math.round((covered / entries.length) * 1000) / 1000, distinct_families: distinct,
    finish_reason: finish, cost_usd: costUsd, usage_missing: usageMissing, assignments,
  };
  fs.writeFileSync(path.join(WORK, "resolved.json"), JSON.stringify(doc, null, 1) + "\n");
  console.log(JSON.stringify({ entries: entries.length, covered, distinct_families: distinct, cost_usd: doc.cost_usd, out: "engine/ledger/families_work/resolved.json" }));
}
main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
