#!/usr/bin/env node
// build_chains.mjs — Phase 1 step 3 tool (handoff §5 step 2, F7): parse every
// B-phase CHAIN claim across the engine runs; write the persistent union
// (engine/ledger/chains.json) plus the handoff-specified per-run artifact
// (runs/2026-09-20_night_r1/chains.json). Prints the parse rate and the
// cross-insult table for the report. Zero OE asks; zero model calls.
import fs from "node:fs";
import path from "node:path";
import { ENGINE, readJSON, writeJSON } from "../lib/ledger.mjs";
import { loadFamilies, tokenSet, jaccard } from "../lib/families.mjs";
import { buildChains } from "../lib/chains.mjs";

const RUN_DIRS = (function () { const runs = []; const dir = path.join(ENGINE, 'runs'); for (const d of fs.readdirSync(dir).sort()) if (fs.existsSync(path.join(dir, d, 'claims')) && !d.startsWith('_')) runs.push('engine/runs/' + d); return runs; })(); // auto-discovered (U43)

// --remap-lexicon: the node lexicon's fam_* ids were written against the first
// registry generation; when the registry re-resolves (different family labels,
// same nodes), remap each rule to the current registry by exact id, then by
// token overlap ≥0.4 of the family label; rules with no confident target keep
// their original id (dead but harmless — a rule matching nothing). Rewrites
// chain_node_lexicon.json in place and prints the report.
function remapLexicon() {
  const lexPath = path.join(ENGINE, "ledger", "chain_node_lexicon.json");
  const lex = readJSON(lexPath);
  const fams = loadFamilies().families || [];
  const sigs = fams.map((f) => ({ id: f.id, toks: tokenSet(f.name) }));
  let remapped = 0, kept = 0, dead = 0;
  const report = [];
  for (const r of lex.rules) {
    if (sigs.some((s) => s.id === r.family)) { kept++; continue; }
    const rt = tokenSet(r.family.replace(/^fam_/, "").replace(/-/g, " "));
    let best = null, bestScore = 0;
    for (const s of sigs) { const sc = jaccard(rt, s.toks); if (sc > bestScore) { bestScore = sc; best = s.id; } }
    if (best && bestScore >= 0.4) { report.push(`${r.family} -> ${best} (${bestScore.toFixed(2)})`); r.family = best; remapped++; }
    else { dead++; report.push(`${r.family} -> DEAD (no target ≥0.4)`); }
  }
  writeJSON(lexPath, lex);
  console.log(JSON.stringify({ remapped, kept, dead, rules: lex.rules.length }));
  for (const line of report) console.log("  " + line);
  return;
}
if (process.argv.includes("--remap-lexicon")) { remapLexicon(); process.exit(0); }
const famDoc = loadFamilies();
const doc = buildChains(RUN_DIRS, famDoc);

writeJSON(path.join(ENGINE, "ledger", "chains.json"), doc);
// per-run artifact for the night the handoff names (chains observed in that run)
const byRun = {};
for (const ch of doc.chains) (byRun[ch.run] = byRun[ch.run] || []).push(ch);
for (const [run, list] of Object.entries(byRun)) {
  writeJSON(path.join(ENGINE, "runs", run, "chains.json"), {
    ...doc, generated_at_utc: new Date().toISOString(), source_runs: [run],
    summary: { ...doc.summary, chain_claims: list.length, cross_insult: doc.cross_insult.filter((x) => list.some((c) => c.insult === x.insult)) },
    cross_insult: doc.cross_insult.filter((x) => list.some((c) => c.insult === x.insult)),
    chains: list,
  });
}
console.log(JSON.stringify(doc.summary, null, 1));
console.log("\nCROSS-INSULT CONVERGENCE (chains, top families, top terminal nodes):");
for (const ci of doc.cross_insult) {
  console.log(`\n- ${ci.insult} — ${ci.chains} chain(s)`);
  console.log(`  families: ${ci.families.map((f) => f.id.replace(/^fam_/, "") + "×" + f.n).join(", ") || "none matched"}`);
  console.log(`  terminals: ${ci.terminals.slice(0, 3).map((t) => `"${t.text}"×${t.n}`).join(" | ")}`);
}
const noFam = doc.chains.filter((c) => c.family_ids.length === 0);
console.log(`\nchains with NO family match at all: ${noFam.length} (kept raw; e.g. ${noFam.slice(0, 2).map((c) => c.chain_id).join(", ") || "none"})`);
