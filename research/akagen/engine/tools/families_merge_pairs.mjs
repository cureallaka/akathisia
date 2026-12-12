#!/usr/bin/env node
// families_merge_pairs.mjs — Phase 1 step 1 refinement (U36): the one-shot
// consolidate passes are structurally too conservative on long entries lists
// (measured: 2 merges at 233 entries; 2 merges at 145). This tool instead
// adjudicates DETERMINISTIC CANDIDATE PAIRS: same-system resolved families
// whose name/target tokens overlap (Jaccard ≥ 0.30) are put to the model one
// pair at a time ("same physiology? merge or keep?"), and only pairs it
// confirms become merges. Output: resolve_consolidate/consolidated.json in the
// merges list shape build_families.mjs already consumes.
//
//   node engine/tools/families_merge_pairs.mjs [--threshold 0.30]
//
// Zero OE asks; one OpenRouter call (temperature 0, logged in the output doc).
import fs from "node:fs";
import path from "node:path";
import { ENGINE } from "../lib/ledger.mjs";
import { WORK, tokenSet, jaccard } from "../lib/families.mjs";
import { costOf } from "../../pipeline/lib/cost.mjs";

const DIR = path.join(WORK, "resolve_consolidate");
const URL = "https://openrouter.ai/api/v1/chat/completions";
const MODEL = "google/gemini-3.8-flash";
const PRICING = [0.75, 3.75];

function salvageArray(text) {
  const t = text.trim().replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "");
  const first = t.indexOf("["), last = t.lastIndexOf("]");
  if (first !== -1 && last > first) { try { return JSON.parse(t.slice(first, last + 1)); } catch { } }
  return null;
}

async function main() {
  const key = process.env.OPENROUTER_API_KEY;
  if (!key) { console.error("ERROR: OPENROUTER_API_KEY not set"); process.exit(1); }
  const threshold = Number(process.argv[process.argv.indexOf("--threshold") + 1]) || 0.3;
  const dirArg = process.argv.includes("--dir") ? process.argv[process.argv.indexOf("--dir") + 1] : null;
  const DIR2 = dirArg ? path.isAbsolute(dirArg) ? dirArg : path.join(ENGINE, dirArg.replace(/^engine[\\/]/, "")) : DIR;
  const doc = JSON.parse(fs.readFileSync(path.join(DIR2, "consensus.json"), "utf8").replace(/^\uFEFF/, ""));
  const entries = doc.clusters;
  const toks = entries.map((e) => ({ name: tokenSet(e.name), target: tokenSet(e.target) }));
  const pairs = [];
  for (let i = 0; i < entries.length; i++) for (let j = i + 1; j < entries.length; j++) {
    if (entries[i].system !== entries[j].system) continue;
    const sim = Math.max(jaccard(toks[i].name, toks[j].name), jaccard(toks[i].target, toks[j].target));
    if (sim >= threshold) pairs.push({ a: i + 1, b: j + 1, sim: Math.round(sim * 100) / 100 });
  }
  if (!pairs.length) { console.log(JSON.stringify({ pairs: 0, note: "no candidates at threshold" })); return; }
  const listing = pairs.map((p) => `PAIR ${p.a} vs ${p.b} (similarity ${p.sim}):\n  A: ${entries[p.a - 1].name} — system ${entries[p.a - 1].system}, direction ${entries[p.a - 1].direction}, target: ${entries[p.a - 1].target || "none"}\n  B: ${entries[p.b - 1].name} — system ${entries[p.b - 1].system}, direction ${entries[p.b - 1].direction}, target: ${entries[p.b - 1].target || "none"}`).join("\n\n");
  const prompt = fs.readFileSync(path.join(ENGINE, "..", "prompts", "consolidate_v1.md"), "utf8").trim();
  const res = await fetch(URL, {
    method: "POST",
    headers: { Authorization: "Bearer " + key, "Content-Type": "application/json", "HTTP-Referer": "https://localhost/akagen", "X-Title": "akagen-family-merge-pairs" },
    body: JSON.stringify({ model: MODEL, max_tokens: 32768, temperature: 0, messages: [
      { role: "system", content: prompt },
      { role: "user", content: `For EACH pair below decide with the consolidation rules: is A the SAME mechanism family as B? Answer ONLY a JSON array, one object per pair, in order:\n[{"a": <A number>, "b": <B number>, "merge": true|false, "why": "<short rule citation>"}]\n\n${listing}` },
    ] }),
  });
  if (!res.ok) { console.error("[merge-pairs] ERROR " + res.status + ": " + (await res.text().catch(() => "")).slice(0, 400)); process.exit(1); }
  const json = await res.json();
  const choice = json.choices?.[0];
  let content = choice?.message?.content || choice?.message?.reasoning || "";
  let verdicts = salvageArray(content);
  if (!Array.isArray(verdicts)) verdicts = [];
  const merges = verdicts.filter((v) => v && v.merge === true && entries[v.a - 1] && entries[v.b - 1])
    .map((v) => ({ id: entries[v.a - 1].name, merge_into: entries[v.b - 1].name, why: String(v.why || "").slice(0, 200) }));
  const { costUsd, usageMissing } = costOf(json, PRICING); // null (never 0/NaN) when usage is unusable
  // consolidated.json shape build_families.mjs already consumes (merges list)
  const prior = (() => { try { return JSON.parse(fs.readFileSync(path.join(DIR2, "consolidated.json"), "utf8").replace(/^\uFEFF/, "")); } catch { return null; } })();
  const out = {
    model: json.model || MODEL, created_at_utc: new Date().toISOString(), mode: "pair-adjudication",
    entries: entries.length, candidate_pairs: pairs.length, verdicts: verdicts.length,
    merges_proposed: verdicts.filter((v) => v && v.merge === true).length, merges_valid: merges.length,
    cost_usd: costUsd, usage_missing: usageMissing, verdicts, merges,
    prior_one_shot_merges: prior?.merges_valid ?? 0,
  };
  fs.writeFileSync(path.join(DIR2, "consolidated.json"), JSON.stringify(out, null, 1) + "\n");
  console.log(JSON.stringify({ entries: entries.length, candidate_pairs: pairs.length, merges: merges.length, cost_usd: out.cost_usd }));
  for (const m of merges) console.log(`  MERGE: "${m.id}" -> "${m.merge_into}" (${m.why})`);
}
main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
