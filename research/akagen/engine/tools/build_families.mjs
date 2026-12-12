#!/usr/bin/env node
// build_families.mjs — Phase 1 step 1 tool (handoff §5 step 1, F1). Two stages:
//
//   node engine/tools/build_families.mjs --stage pool
//     Pool every engine mechanism claim (test12 + night_r1), deduplicate the
//     stage-2.5 canonical names, and write ledger/families_work/consensus.json
//     shaped for the EXISTING pipeline/consolidate.mjs (reused verbatim).
//   node pipeline/consolidate.mjs --run engine/ledger/families_work
//     The cross-run conservative merge pass (model, temperature 0).
//   node engine/tools/build_families.mjs --stage build
//     Apply merges, build ledger/families.json (persistent registry), recompute
//     per-cell consensus + frontier statuses on FAMILY ids (frontier.applyLedger
//     with the claim→family anchor), and print the acceptance numbers.
//
// Zero OE asks; OpenRouter spend only inside consolidate.mjs (~$0.05).
import fs from "node:fs";
import path from "node:path";
import { ENGINE, readJSON, saveFrontier, loadExplananda, loadInsults, loadSeeds, loadAkagenClusters, latestAsks } from "../lib/ledger.mjs";
// (fs/path needed for run auto-discovery)
import { WORK, poolMechanismClaims, canonicalize, buildRegistry, registryDoc, slugify, tokenSet, jaccard } from "../lib/families.mjs";
import { buildCells, applyLedger } from "../lib/frontier.mjs";

const RUN_DIRS = (function () {
  // every committed run with a claims dir (excludes scratch dirs) — the
  // registry, chains and compounds are engine-wide artifacts; maintenance
  // after each night just runs the tools, no list editing (U43).
  const runs = [];
  const dir = path.join(ENGINE, "runs");
  for (const d of fs.readdirSync(dir).sort()) if (fs.existsSync(path.join(dir, d, "claims")) && !d.startsWith("_")) runs.push("engine/runs/" + d);
  return runs;
})();
const absRun = (r) => path.join(ENGINE, r.replace(/^engine[\\/]/, ""));

// deterministic SEED (handoff §5.1): union-find over the distinct stage-2.5
// canonicals — same system AND token overlap (name or target) ≥ threshold.
// Direction is deliberately NOT a seed gate: the registry keeps direction
// votes per family (contested directions are signal), and the model
// resolution pass re-adjudicates every group under the consolidate
// guardrails (no cross-direction / cross-state merges). Transitive chains
// are acceptable — groups are candidates, not final families.
function distinctCanonicals(pool) {
  const distinct = new Map();
  for (const c of pool) {
    const key = c.canonical.toLowerCase();
    let e = distinct.get(key);
    if (!e) { e = { name: c.canonical, systems: new Map(), targets: new Map(), dirs: new Map(), explains: new Set(), n: 0 }; distinct.set(key, e); }
    e.n++;
    e.systems.set(c.system, (e.systems.get(c.system) || 0) + 1);
    if (c.target) e.targets.set(c.target, (e.targets.get(c.target) || 0) + 1);
    e.dirs.set(c.direction, (e.dirs.get(c.direction) || 0) + 1);
    for (const t of c.explains) e.explains.add(t);
  }
  return [...distinct.values()].map((e) => {
    const top = (m) => [...m.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] ?? null;
    return { name: e.name, system: top(e.systems) || "other", target: top(e.targets) || "", direction: top(e.dirs) || "state-dependent", explains: [...e.explains], n: e.n };
  }).sort((a, b) => a.name.localeCompare(b.name));
}

function stageSeed(threshold) {
  const pool = poolMechanismClaims(RUN_DIRS);
  canonicalize(pool, RUN_DIRS);
  const entries = distinctCanonicals(pool);
  const tokens = entries.map((e) => ({ name: tokenSet(e.name), target: tokenSet(e.target) }));
  const parent = entries.map((_, i) => i);
  const find = (x) => { while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; };
  for (let i = 0; i < entries.length; i++) for (let j = i + 1; j < entries.length; j++) {
    if (entries[i].system !== entries[j].system) continue;
    const sim = Math.max(jaccard(tokens[i].name, tokens[j].name), jaccard(tokens[i].target, tokens[j].target));
    if (sim >= threshold) { const a = find(i), b = find(j); if (a !== b) parent[b] = a; }
  }
  const groups = new Map();
  entries.forEach((e, i) => {
    const r = find(i);
    if (!groups.has(r)) groups.set(r, []);
    groups.get(r).push(e);
  });
  const out = [...groups.values()].sort((a, b) => b.length - a.length).map((g) => ({
    system: g[0].system, members: g.map((e) => e.name), mentions: g.reduce((n, e) => n + e.n, 0),
    directions: [...new Set(g.map((e) => e.direction))],
  }));
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(path.join(WORK, "seed_groups.json"), JSON.stringify({ threshold, groups: out }, null, 1) + "\n");
  console.log(JSON.stringify({ stage: "seed", threshold, entries: entries.length, seed_groups: out.length }));
}

function stagePool() {
  const pool = poolMechanismClaims(RUN_DIRS);
  canonicalize(pool, RUN_DIRS);
  const clusters = distinctCanonicals(pool).map(({ n, ...rest }) => rest);
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(path.join(WORK, "consensus.json"), JSON.stringify({
    meta: { wing: "akagen", artifact: "family-pool/1.0 (input for pipeline/consolidate.mjs — mechanism families, not evidence)" },
    summary: { clusters: clusters.length, pool_claims: pool.length },
    clusters,
  }, null, 1) + "\n");
  console.log(JSON.stringify({ stage: "pool", pool_claims: pool.length, distinct_canonicals: clusters.length, out: "engine/ledger/families_work/consensus.json" }));
}

// Second consolidation round (U35): the family-resolution pass keeps many
// same-physiology families separate under its unsure-keep-split guardrail.
// This stage re-uses pipeline/consolidate.mjs over the RESOLVED families
// (each an entry with aggregated system/target/direction) in a separate work
// dir, then the build stage folds family-level merges on top of the
// canonical-level ones.
function stagePool2() {
  const pool = poolMechanismClaims(RUN_DIRS);
  canonicalize(pool, RUN_DIRS);
  const pooled = readJSON(path.join(WORK, "consensus.json"));
  const resolved = readJSON(path.join(WORK, "resolved.json"));
  const resolveMap = new Map();
  for (const a of resolved.assignments || []) {
    const e = pooled.clusters[a.i - 1];
    if (e && a.family) {
      const fam = String(a.family).trim();
      if (!resolveMap.has(fam.toLowerCase())) resolveMap.set(fam.toLowerCase(), { name: fam, systems: new Map(), targets: new Map(), dirs: new Map(), n: 0 });
      const g = resolveMap.get(fam.toLowerCase());
      g.n++;
      g.systems.set(e.system, (g.systems.get(e.system) || 0) + 1);
      if (e.target) g.targets.set(e.target, (g.targets.get(e.target) || 0) + 1);
      g.dirs.set(e.direction, (g.dirs.get(e.direction) || 0) + 1);
    }
  }
  const top = (m) => [...m.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] ?? "";
  const clusters = [...resolveMap.values()].map((g) => ({
    name: g.name, system: top(g.systems) || "other", target: top(g.targets) || "",
    direction: top(g.dirs) || "state-dependent", explains: [],
  })).sort((a, b) => a.name.localeCompare(b.name));
  const dir2 = path.join(WORK, "resolve_consolidate");
  fs.mkdirSync(dir2, { recursive: true });
  fs.writeFileSync(path.join(dir2, "consensus.json"), JSON.stringify({
    meta: { wing: "akagen", artifact: "resolved-family-pool/1.0 (input for a second pipeline/consolidate.mjs round over resolved families)" },
    summary: { clusters: clusters.length }, clusters,
  }, null, 1) + "\n");
  console.log(JSON.stringify({ stage: "pool2", resolved_families: clusters.length, out: dir2.replace(/\\/g, "/") }));
}

function stageBuild() {
  const pool = poolMechanismClaims(RUN_DIRS);
  canonicalize(pool, RUN_DIRS);
  let cons = null;
  try { cons = readJSON(path.join(WORK, "consolidated.json")); } catch { }
  if (!cons) { console.error("FATAL: families_work/consolidated.json missing — run pipeline/consolidate.mjs --run engine/ledger/families_work first"); process.exit(1); }
  // Family-resolution pass output (families_resolve.mjs over the seed groups):
  // assignments align with consensus.json's cluster order; a canonical name
  // without an assignment keeps its canonical name as the family.
  const pooled = readJSON(path.join(WORK, "consensus.json"));
  let resolved = null;
  try { resolved = readJSON(path.join(WORK, "resolved.json")); } catch { }
  const resolveMap = new Map(); // pooled entry name (lowercase) -> family name
  if (resolved) {
    for (const a of resolved.assignments || []) {
      const e = pooled.clusters[a.i - 1];
      if (e && a.family) resolveMap.set(e.name.toLowerCase(), String(a.family).trim());
    }
  }
  for (const c of pool) {
    const r = resolveMap.get(c.canonical.toLowerCase());
    if (r) c.canonical = r;
  }
  // family-level consolidation (U35): a second consolidate round over the
  // resolved families; merge chains fold a resolved family into its survivor.
  let famMerged = 0, pool2Merges = null;
  try {
    const famCons = readJSON(path.join(WORK, "resolve_consolidate", "consolidated.json"));
    const famNames = new Set([...resolveMap.values()].map((v) => v.name.toLowerCase()));
    const fEdges = new Map();
    for (const m of famCons.merges || []) {
      if (famNames.has(m.id.toLowerCase()) && famNames.has(m.merge_into.toLowerCase()) && m.id.toLowerCase() !== m.merge_into.toLowerCase()) {
        fEdges.set(m.id.toLowerCase(), m.merge_into);
      }
    }
    for (const c of pool) {
      let n = c.canonical, hops = 0;
      while (fEdges.has(n.toLowerCase()) && hops++ < 5) { n = fEdges.get(n.toLowerCase()); famMerged++; }
      c.canonical = n;
    }
    pool2Merges = { merges_valid: famCons.merges_valid ?? 0, applied: fEdges.size, claims_folded: famMerged, model: famCons.model ?? null };
  } catch { /* pool2 round optional */ }
  const byAsk = new Map(latestAsks().map((r) => [r.ask_id, r]));
  const { fams, famByClaim } = buildRegistry(pool, byAsk);
  const doc = registryDoc(fams, RUN_DIRS, {
    consolidated_merges: cons.merges_valid ?? 0, consolidate_model: cons.model ?? null,
    resolved_model: resolved?.model ?? null, resolved_entries: resolveMap.size,
    pool2_merges: pool2Merges,
    normalize_variants: pool.length, claim_anchor: "label#claimIndex (see families_claim_map note)",
  });
  // claims coverage: every pool claim must map into a family (≥95% acceptance)
  const covered = [...famByClaim.values()].filter(Boolean).length;
  doc.claim_coverage = Math.round((covered / pool.length) * 1000) / 1000;
  fs.writeFileSync(path.join(ENGINE, "ledger", "families.json"), JSON.stringify(doc, null, 1) + "\n");
  // frontier recompute on family ids (§5 step 1 final sentence)
  const built = buildCells({ explananda: loadExplananda(), insults: loadInsults(), seeds: loadSeeds(), clusters: loadAkagenClusters("runs/2026-09-20_pilot/consensus.json") });
  const cells = applyLedger(built.cells, famByClaim);
  const counts = {};
  for (const c of cells) counts[c.status] = (counts[c.status] || 0) + 1;
  saveFrontier({
    version: "frontier/1.0", lane: "HYPOTHESIS WING — coverage matrix, model-consistency only (AGENTS.md 5).",
    generated_at_utc: new Date().toISOString(), consensus_source: "runs/2026-09-20_pilot/consensus.json",
    cell_count: cells.length, seed_exclusions: built.seedExclusions, status_counts: counts,
    agreement_basis: "family ids (engine/ledger/families.json)", cells,
  });
  // acceptance prints
  console.log(JSON.stringify({
    stage: "build", pool_claims: pool.length, covered, coverage: doc.claim_coverage,
    merges_applied: cons.merges_valid ?? 0, families: fams.length, frontier_statuses: counts,
    cells_with_2plus_asks: cells.filter((c) => c.asks >= 2).length,
  }, null, 1));
  console.log("\nTOP 15 FAMILIES (n_consultations, descriptors explained):");
  for (const f of fams.slice(0, 15)) console.log(`- ${f.id} | ${f.n_consultations} consult(s), ${f.labels.length} claims | ${f.direction}${f.direction_conflict ? " CONFLICT" : ""} | explains: ${f.explains.join(", ") || "—"}`);
  const lc = fams.filter((f) => /locus coeruleus|noradrenerg/i.test(f.name + " " + f.aliases.join(" ")));
  console.log(`\nLC-family check: ${lc.length} family(ies) match locus-coeruleus/noradrenergic: ${lc.map((f) => f.id + " (" + f.n_consultations + ")").join("; ")}`);
  const unmapped = pool.filter((c) => !famByClaim.get(c.label + "#" + c.ci));
  if (unmapped.length) console.log(`UNMAPPED claims (${unmapped.length}): ` + unmapped.slice(0, 5).map((c) => c.label + "#" + c.ci + " [" + c.canonical + "]").join("; "));
}

const stage = process.argv[process.argv.indexOf("--stage") + 1] || "";
if (stage === "pool") stagePool();
else if (stage === "seed") stageSeed(Number(process.argv[process.argv.indexOf("--threshold") + 1]) || 0.35);
else if (stage === "pool2") stagePool2();
else if (stage === "build") stageBuild();
else { console.error("usage: build_families.mjs --stage pool|seed|pool2|build [--threshold 0.35]"); process.exit(1); }
