#!/usr/bin/env node
// build_family_language.mjs — Phase 1 step 8 (handoff §5.8): plain-words label
// and one-line summary per family, generated with gemini-3.8-flash under the
// same display-only contract as pipeline/graph_language.json (Astra UI wording
// only, based on existing names/targets/rationales; no new claims, no evidence,
// no treatment guidance). Writes engine/ledger/family_language.json keyed by
// family id. Display-only: consumed by reports and any future graph rebuild.
//
//   node engine/tools/build_family_language.mjs
//
// Zero OE asks; one OpenRouter call (~$0.05-0.10 for 79 families).
import fs from "node:fs";
import path from "node:path";
import { ENGINE } from "../lib/ledger.mjs";
import { loadFamilies } from "../lib/families.mjs";
import { costOf } from "../../pipeline/lib/cost.mjs";

const URL = "https://openrouter.ai/api/v1/chat/completions";
const MODEL = "google/gemini-3.8-flash";
const PRICING = [0.75, 3.75];
const OUT = path.join(ENGINE, "ledger", "family_language.json");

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

async function main() {
  const key = process.env.OPENROUTER_API_KEY;
  if (!key) { console.error("ERROR: OPENROUTER_API_KEY not set"); process.exit(1); }
  const famDoc = loadFamilies();
  const prompt = `You are writing DISPLAY WORDING for a research map of mechanistic hypotheses about
drug-induced akathisia. Input: model-consensus mechanism families (a family = one brain system
failing in one role). For each family write:
- "label": a plain-words label a non-specialist can parse (<= 8 words, no jargon without a plain anchor)
- "summary": ONE sentence saying what the family proposes, in hypothesis language
  ("This family proposes that ..."), with no treatment advice, no "should", no dosing.
Rules: you ADD no mechanisms, no citations, no numbers; you only re-word what the input says.
When unsure, mirror the input's own phrasing. Output ONLY a JSON array, one object per input
family, in the same order:
[{"i": <family number>, "label": "...", "summary": "..."}]`;
  const lines = famDoc.families.map((f, i) => `${i + 1} | ${f.name} | system ${f.system} | direction ${f.direction}${f.direction_conflict ? " (direction contested across consultations)" : ""} | explains: ${(f.explains || []).join(", ") || "n/a"} | targets: ${(f.targets || [])[0] ? String(f.targets[0]).slice(0, 140) : "none"}`);
  const res = await fetch(URL, {
    method: "POST",
    headers: { Authorization: "Bearer " + key, "Content-Type": "application/json", "HTTP-Referer": "https://localhost/akagen", "X-Title": "akagen-family-language" },
    body: JSON.stringify({ model: MODEL, max_tokens: 32768, temperature: 0, messages: [
      { role: "system", content: prompt },
      { role: "user", content: `FAMILIES (${famDoc.families.length}):\n\n${lines.join("\n")}` },
    ] }),
  });
  if (!res.ok) { console.error("[family-language] ERROR " + res.status + ": " + (await res.text().catch(() => "")).slice(0, 400)); process.exit(1); }
  const json = await res.json();
  const choice = json.choices?.[0];
  let content = choice?.message?.content || choice?.message?.reasoning || "";
  let arr = null;
  const t = content.trim().replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "");
  const first = t.indexOf("["), last = t.lastIndexOf("]");
  if (first !== -1 && last > first) { try { arr = JSON.parse(t.slice(first, last + 1)); } catch { } }
  if (!Array.isArray(arr)) arr = salvageObjects(content).filter((o) => o && typeof o.i === "number" && o.label);
  const byIdx = new Map((arr || []).map((o) => [Number(o.i), o]));
  const nodes = {};
  let covered = 0;
  famDoc.families.forEach((f, i) => {
    const o = byIdx.get(i + 1);
    if (o?.label) covered++;
    nodes[f.id] = { name: f.name, label: String(o?.label || f.name), summary: String(o?.summary || f.name) };
  });
  const { costUsd, usageMissing } = costOf(json, PRICING); // null (never 0/NaN) when usage is unusable
  const doc = {
    schema_version: "akagen-family-language/1.0", lane: "HYPOTHESIS",
    attribution: "HYPOTHESIS — display wording only, re-worded from the family registry; not added claims, evidence, or treatment guidance. Model agreement is not evidence (AGENTS.md rules 1, 5).",
    model: json.model || MODEL, generated_at_utc: new Date().toISOString(),
    families: famDoc.families.length, covered, cost_usd: costUsd, usage_missing: usageMissing, nodes,
  };
  fs.writeFileSync(OUT, JSON.stringify(doc, null, 1) + "\n");
  console.log(JSON.stringify({ families: doc.families, covered, cost_usd: doc.cost_usd, out: "engine/ledger/family_language.json" }));
  const sample = famDoc.families[0];
  console.log("sample:", JSON.stringify(nodes[sample.id]));
}
main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
