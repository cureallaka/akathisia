#!/usr/bin/env node
// build_compounds.mjs — Phase 1 step 4 tool (handoff §5 step 3, F6). Stages:
//
//   node engine/tools/build_compounds.mjs --stage pool
//     Pool every compound-schema claim from the run cell dirs; write a single
//     claims file for pipeline/normalize.mjs (reused, with the compound-field
//     fallback) + a consensus.json for pipeline/consolidate.mjs.
//   node pipeline/normalize.mjs --run engine/ledger/families_work/compound_pool
//   node pipeline/consolidate.mjs --run engine/ledger/families_work/compound_pool
//   node engine/tools/build_compounds.mjs --stage build
//     Build engine/ledger/compounds.json keyed by canonical ligand class,
//     joined to seeds and family ids; print registry stats + per-seed joins.
//
// Zero OE asks; OpenRouter spend only inside the two pipeline passes (~$0.10).
import fs from "node:fs";
import path from "node:path";
import { ENGINE, readJSON, writeJSON } from "../lib/ledger.mjs";
import { loadFamilies } from "../lib/families.mjs";
import { COMPOUND_POOL, poolCompoundClaims, buildCompoundRegistry } from "../lib/compounds.mjs";

const RUN_DIRS = (function () { const runs = []; const dir = path.join(ENGINE, 'runs'); for (const d of fs.readdirSync(dir).sort()) if (fs.existsSync(path.join(dir, d, 'claims')) && !d.startsWith('_')) runs.push('engine/runs/' + d); return runs; })(); // auto-discovered (U43)

function stagePool() {
  const pool = poolCompoundClaims(RUN_DIRS);
  fs.mkdirSync(path.join(COMPOUND_POOL, "claims"), { recursive: true });
  // one sorted claims file = stable variant order for normalize.mjs alignment
  const payload = {
    label: "compound_pool", schema: "compound", model: "pooled", source_answer: "pooled from run cell dirs",
    extracted_at_utc: new Date().toISOString(), n_claims: pool.length,
    claims: pool.map((c) => ({
      compound: c.compound, target: c.target, action: c.action, direction_fit: c.direction_fit,
      state_caveats: c.state_caveats, contradiction_risk: c.contradiction_risk, evidence: c.evidence,
      specificity: c.specificity, mechanism_served: c.mechanism_served,
    })),
  };
  fs.writeFileSync(path.join(COMPOUND_POOL, "claims", "000_pool.json"), JSON.stringify(payload, null, 1) + "\n");
  // consensus.json for consolidate.mjs: distinct compound names as entries
  const distinct = new Map();
  for (const c of pool) {
    const k = c.compound.toLowerCase();
    if (!distinct.has(k)) distinct.set(k, { name: c.compound, system: c.action || "other", target: c.target, direction: c.direction_fit || "state-dependent", explains: [] });
  }
  const clusters = [...distinct.values()].sort((a, b) => a.name.localeCompare(b.name));
  fs.writeFileSync(path.join(COMPOUND_POOL, "consensus.json"), JSON.stringify({
    meta: { wing: "akagen", artifact: "compound-pool/1.0 (input for pipeline/consolidate.mjs — ligand-class families, not evidence)" },
    summary: { clusters: clusters.length, pool_claims: pool.length }, clusters,
  }, null, 1) + "\n");
  console.log(JSON.stringify({ stage: "pool", compound_claims: pool.length, distinct_names: clusters.length, out: COMPOUND_POOL.replace(/\\/g, "/") }));
}

// --stage classes: the CANONICAL classes as entries for the pair-adjudication
// merge round (families_merge_pairs.mjs --dir .../compound_classes)
function stageClasses() {
  const pool = poolCompoundClaims(RUN_DIRS);
  const famDoc = loadFamilies();
  let normDoc = null;
  try { normDoc = readJSON(path.join(COMPOUND_POOL, "normalized.json")); } catch { }
  if (!normDoc) { console.error("FATAL: compound_pool/normalized.json missing — run normalize first"); process.exit(1); }
  const canonByIndex = new Map();
  for (const a of normDoc.assignments || []) if (a.canonical) canonByIndex.set(a.i, String(a.canonical).trim());
  const entries = new Map();
  for (const c of pool) {
    const canon = canonByIndex.get(c.gi) || c.compound;
    const k = canon.toLowerCase();
    if (!entries.has(k)) entries.set(k, { name: canon, system: c.action || "other", target: c.target, direction: c.direction_fit || "state-dependent", explains: [] });
  }
  const clusters = [...entries.values()].sort((a, b) => a.name.localeCompare(b.name));
  const dir = path.join(ENGINE, "ledger", "families_work", "compound_classes");
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, "consensus.json"), JSON.stringify({
    meta: { wing: "akagen", artifact: "compound-classes/1.0 (canonical ligand classes for pair-adjudication merging)" },
    summary: { clusters: clusters.length }, clusters,
  }, null, 1) + "\n");
  console.log(JSON.stringify({ stage: "classes", canonical_classes: clusters.length, out: dir.replace(/\\/g, "/") }));
}

function stageBuild() {
  const pool = poolCompoundClaims(RUN_DIRS);
  const famDoc = loadFamilies();
  let normDoc = null, consDoc = null, classCons = null;
  try { normDoc = readJSON(path.join(COMPOUND_POOL, "normalized.json")); } catch { }
  try { consDoc = readJSON(path.join(COMPOUND_POOL, "consolidated.json")); } catch { }
  // optional second merge round over the CANONICAL classes (pair adjudication,
  // U38): families_merge_pairs.mjs --dir engine/ledger/families_work/compound_classes
  try { classCons = readJSON(path.join(ENGINE, "ledger", "families_work", "compound_classes", "consolidated.json")); } catch { }
  if (!normDoc) { console.error("FATAL: compound_pool/normalized.json missing — run pipeline/normalize.mjs --run engine/ledger/families_work/compound_pool first"); process.exit(1); }
  const entries = buildCompoundRegistry(pool, famDoc.families || [], { normalizedDoc: normDoc, consolidatedDoc: consDoc, classConsolidatedDoc: classCons });
  const doc = {
    version: "compounds_registry/1.0",
    lane: "HYPOTHESIS WING — compound-registry entries are ligand-class hypotheses joined to model-consensus families. Nothing here is treatment guidance; no dosing anywhere (AGENTS.md rules 1, 2, 5).",
    generated_at_utc: new Date().toISOString(), source_runs: RUN_DIRS,
    source_normalizer: "pipeline/normalize.mjs + pipeline/consolidate.mjs (stage 2.5, reused; compound-field fallback)",
    normalize: { variants: pool.length, covered: normDoc.covered, cost_usd: normDoc.cost_usd },
    consolidated_merges: consDoc?.merges_valid ?? 0,
    class_count: entries.length, block_count: pool.length,
    compounds: entries,
  };
  writeJSON(path.join(ENGINE, "ledger", "compounds.json"), doc);
  const withFamily = entries.filter((e) => e.seeds_served.some((s) => s.family_id));
  console.log(JSON.stringify({
    registry_classes: entries.length, blocks: pool.length,
    entries_serving_a_family: withFamily.length, unjoined_seeds: entries.flatMap((e) => e.seeds_served).filter((s) => !s.family_id).map((s) => s.origin + ":" + s.seed),
  }, null, 1));
  console.log("\nTOP 15 CANONICAL CLASSES (blocks, direction fit, seeds served):");
  for (const e of entries.slice(0, 15)) console.log(`- ${e.id} | ${e.n_blocks} block(s), ${e.n_consultations} consult(s) | fit ${e.direction_fit} | actions ${e.actions.join("/") || "?"} | seeds: ${e.seeds_served.map((s) => s.seed.slice(0, 40)).join("; ") || "—"}`);
}

const stage = process.argv[process.argv.indexOf("--stage") + 1] || "";
if (stage === "pool") stagePool();
else if (stage === "classes") stageClasses();
else if (stage === "build") stageBuild();
else { console.error("usage: build_compounds.mjs --stage pool|classes|build"); process.exit(1); }
