#!/usr/bin/env node
// agreement_stratify.mjs — T2 of the 2026-09-21 improvement package: the
// agreement denominators pool OE model profiles (osler + snow), so the pooled
// "agreement" number measures cross-profile consistency more than ensemble
// spread. This tool recomputes agreement TWO ways over the SAME data:
//
//   pooled        — as computed today: engine/lib/frontier.mjs applyLedger
//                   (per cell) and engine/lib/hypotheses.mjs deriveHypotheses
//                   (per family) count distinct ask ids regardless of profile.
//   stratified    — the same joins re-keyed by profile: per-cell "agreement"
//                   counts a family only when ≥2 asks ON THE SAME PROFILE in
//                   that cell name it; cross-profile mentions (one osler ask +
//                   one snow ask) are reported separately as their own class,
//                   not folded into either side.
//
// The join is an exact replay of build_families --stage build (poolMechanismClaims
// → canonicalize → resolveMap → family fold → slug), so the POOLED column is a
// calibration check: it must reproduce engine/ledger/frontier.json's stored
// agreement/conflict arrays exactly before the stratified columns mean anything.
// Prints a JSON report to stdout; writes nothing; zero network, zero asks.
//
//   node engine/tools/agreement_stratify.mjs
import path from "node:path";
import { ENGINE, readJSON, loadExplananda, loadInsults, loadSeeds, loadAkagenClusters, latestAsks } from "../lib/ledger.mjs";
import { WORK, poolMechanismClaims, canonicalize, slugify } from "../lib/families.mjs";

// same run discovery as build_families.mjs / build_graph_v1_1.mjs
const RUN_DIRS = (function () {
  const runs = [];
  const dir = path.join(ENGINE, "runs");
  for (const d of fs.readdirSync(dir).sort()) if (fs.existsSync(path.join(dir, d, "claims")) && !d.startsWith("_")) runs.push("engine/runs/" + d);
  return runs;
})();
import fs from "node:fs";

// ---- the registry join, replicated exactly from build_families --stage build
function joinedPool() {
  const famDoc = readJSON(path.join(ENGINE, "ledger", "families.json"));
  const famIds = new Set((famDoc.families || []).map((f) => f.id));
  const pool = poolMechanismClaims(RUN_DIRS);
  canonicalize(pool, RUN_DIRS);
  const resolved = readJSON(path.join(WORK, "resolved.json"));
  const pooledC = readJSON(path.join(WORK, "consensus.json"));
  const resolveMap = new Map();
  for (const a of resolved?.assignments || []) {
    const e = pooledC?.clusters[a.i - 1];
    if (e && a.family) resolveMap.set(e.name.toLowerCase(), String(a.family).trim());
  }
  for (const c of pool) {
    const r = resolveMap.get(String(c.canonical || "").toLowerCase());
    if (r) c.canonical = r;
  }
  let famCons = null;
  try { famCons = readJSON(path.join(WORK, "resolve_consolidate", "consolidated.json")); } catch { }
  if (famCons) {
    const famNames = new Set([...resolveMap.values()].map((v) => v.toLowerCase()));
    const fEdges = new Map();
    for (const m of famCons.merges || []) {
      if (famNames.has(m.id.toLowerCase()) && famNames.has(m.merge_into.toLowerCase()) && m.id.toLowerCase() !== m.merge_into.toLowerCase()) {
        fEdges.set(m.id.toLowerCase(), m.merge_into);
      }
    }
    for (const c of pool) {
      let n = c.canonical, hops = 0;
      while (fEdges.has(String(n).toLowerCase()) && hops++ < 5) n = fEdges.get(n.toLowerCase());
      c.canonical = n;
    }
  }
  for (const c of pool) {
    const id = "fam_" + String(c.canonical || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/-+/g, "-").replace(/^-|-$/g, "").slice(0, 72);
    c.family_id = famIds.has(id) ? id : null;
  }
  return { famDoc, pool };
}

// ---- accumulators -----------------------------------------------------------
// key: family → { asks:Set, byProfile:{profile:Set(askId)}, dirs:Set, dirsByProfile:{profile:Set(dir)} }
const famAcc = () => ({ asks: new Set(), byProfile: new Map(), dirs: new Set(), dirsByProfile: new Map() });
const bump = (acc, fam, ask, profile, dir) => {
  if (!fam) return;
  let f = acc.get(fam);
  if (!f) { f = famAcc(); acc.set(fam, f); }
  f.asks.add(ask);
  if (!f.byProfile.has(profile)) f.byProfile.set(profile, new Set());
  f.byProfile.get(profile).add(ask);
  f.dirs.add(dir);
  if (!f.dirsByProfile.has(profile)) f.dirsByProfile.set(profile, new Set());
  f.dirsByProfile.get(profile).add(dir);
};
const stratOf = (f) => {
  const sameProfileAgree = [...f.byProfile.values()].some((s) => s.size >= 2);
  const profileDirSets = [...f.dirsByProfile.entries()]; // [profile, Set(directions)]
  // A direction disagreement can sit in three places; the stratified columns
  // never mix them:
  //   multi-ask same-profile — ≥2 asks of ONE profile disagree (ensemble spread)
  //   single-ask internal    — ONE ask's own claims already disagree (self-contradiction)
  //   cross-profile only     — each ask is internally consistent but profiles differ
  const multiAskInternal = profileDirSets.some(([p, s]) => s.size > 1 && f.byProfile.get(p).size >= 2);
  const singleAskInternal = profileDirSets.some(([p, s]) => s.size > 1 && f.byProfile.get(p).size === 1);
  const pooledAgree = f.asks.size >= 2;
  const conflict = f.dirs.size > 1;
  return {
    pooled_agreement: pooledAgree,
    same_profile_agreement: sameProfileAgree,
    cross_profile_only_agreement: pooledAgree && !sameProfileAgree,
    pooled_conflict: conflict,
    same_profile_conflict_multi_ask: multiAskInternal,
    single_ask_internal_conflict: singleAskInternal,
    cross_profile_only_conflict: conflict && !multiAskInternal && !singleAskInternal,
  };
};
const countBy = (rows, k) => rows.reduce((m, r) => ((m[k(r)] = (m[k(r)] || 0) + 1), m), {});
const sortedEntries = (m) => Object.entries(m).sort((a, b) => b[1] - a[1] || String(a[0]).localeCompare(String(b[0])));

export function stratify() {
  const latest = latestAsks();
  const executed = latest.filter((r) => !r.dry_run);
  const productive = new Set(executed.filter((r) => r.extraction && r.extraction.parse_ok && (r.extraction.claims || []).length > 0).map((r) => r.ask_id));

  // per-ask profile/extractor inventory (T2.1: "exactly which asks come from
  // which profile and extractor")
  const consultations = {
    distinct_ask_ids: latest.length,
    executed: executed.length,
    by_profile: countBy(executed, (r) => r.profile),
    by_phase: countBy(executed, (r) => r.phase),
    by_extractor: countBy(executed.filter((r) => r.extraction?.model), (r) => r.extraction.model),
    failed_or_empty: countBy(executed.filter((r) => r.status !== "extracted"), (r) => r.status + ":" + r.profile),
  };

  // per-cell ask composition (the denominators the pooled number hides)
  const cellAsks = new Map();
  for (const r of executed) {
    if (!cellAsks.has(r.cell_id)) cellAsks.set(r.cell_id, []);
    cellAsks.get(r.cell_id).push({ ask_id: r.ask_id, profile: r.profile, productive: productive.has(r.ask_id), status: r.status });
  }
  const multi = [...cellAsks.entries()].filter(([, v]) => v.length >= 2);
  const perCellComposition = multi.map(([cell, asks]) => ({
    cell_id: cell,
    asks: asks.length,
    profiles: countBy(asks, (a) => a.profile),
    productive_profiles: countBy(asks.filter((a) => a.productive), (a) => a.profile),
  }));

  // ---- agreement/conflicts from the claim pool (calibrated join) -------------
  const { famDoc, pool } = joinedPool();
  const cellAcc = new Map(), globAcc = new Map();
  for (const c of pool) {
    if (!productive.has(c.ask_id)) continue; // applyLedger counts productive asks only
    bump(cellAcc, c.cell_id + "|" + c.family_id, c.ask_id, c.profile, c.direction);
    bump(globAcc, c.family_id, c.ask_id, c.profile, c.direction);
  }
  const perCell = new Map();
  for (const [k, f] of cellAcc) {
    const [cell] = k.split("|");
    if (!perCell.has(cell)) perCell.set(cell, new Map());
    perCell.get(cell).set(k.split("|")[1], f);
  }
  const cellsOut = [...perCell.entries()].map(([cell, fams]) => {
    const strat = [...fams.values()].map(stratOf);
    return {
      cell_id: cell,
      families_named: fams.size,
      pooled_agreement_cells: strat.some((s) => s.pooled_agreement),
      same_profile_agreement_cells: strat.some((s) => s.same_profile_agreement),
      cross_profile_only_agreement_cells: strat.some((s) => s.cross_profile_only_agreement),
      pooled_conflict_cells: strat.some((s) => s.pooled_conflict),
      same_profile_conflict_cells: strat.some((s) => s.same_profile_conflict_multi_ask),
      single_ask_conflict_cells: strat.some((s) => s.single_ask_internal_conflict),
      cross_profile_only_conflict_cells: strat.some((s) => s.cross_profile_only_conflict),
      pooled_agreement_families: strat.filter((s) => s.pooled_agreement).length,
      same_profile_agreement_families: strat.filter((s) => s.same_profile_agreement).length,
      pooled_conflict_families: strat.filter((s) => s.pooled_conflict).length,
    };
  });
  const sum = (rows, k) => rows.reduce((n, r) => n + (r[k] || 0), 0);
  const cellsSummary = {
    cells_with_2plus_asks: multi.length,
    cells_with_any_agreement_pooled: cellsOut.filter((c) => c.pooled_agreement_cells).length,
    cells_with_same_profile_agreement: cellsOut.filter((c) => c.same_profile_agreement_cells).length,
    agreement_family_mentions_pooled: sum(cellsOut, "pooled_agreement_families"),
    agreement_family_mentions_same_profile: sum(cellsOut, "same_profile_agreement_families"),
    cells_with_any_conflict_pooled: cellsOut.filter((c) => c.pooled_conflict_cells).length,
    cells_with_same_profile_conflict: cellsOut.filter((c) => c.same_profile_conflict_cells).length,
    cells_with_single_ask_conflict: cellsOut.filter((c) => c.single_ask_conflict_cells).length,
    cells_with_cross_profile_only_conflict: cellsOut.filter((c) => c.cross_profile_only_conflict_cells).length,
    conflict_family_mentions_pooled: sum(cellsOut, "pooled_conflict_families"),
  };

  // ---- family level (the "replicated" statuses derive from n_consultations) --
  const famOut = [...globAcc.entries()].map(([fam, f]) => ({ family_id: fam, n_consultations: f.asks.size, ...stratOf(f) }));
  const famSummary = {
    families_named: famOut.length,
    replicated_pooled: famOut.filter((f) => f.pooled_agreement).length,
    replicated_same_profile: famOut.filter((f) => f.same_profile_agreement).length,
    replicated_cross_profile_only: famOut.filter((f) => f.cross_profile_only_agreement).length,
    direction_conflict_pooled: famOut.filter((f) => f.pooled_conflict).length,
    direction_conflict_same_profile_multi_ask: famOut.filter((f) => f.same_profile_conflict_multi_ask).length,
    direction_conflict_single_ask_internal: famOut.filter((f) => f.single_ask_internal_conflict).length,
    direction_conflict_cross_profile_only: famOut.filter((f) => f.cross_profile_only_conflict).length,
  };

  // ---- calibration vs the stored frontier (must match exactly) ---------------
  const frontier = readJSON(path.join(ENGINE, "ledger", "frontier.json"));
  const diffs = [];
  let compared = 0;
  for (const c of frontier.cells) {
    const mine = perCell.get(c.cell_id);
    if (!mine && c.agreement.length === 0 && c.conflicts.length === 0) continue;
    compared++;
    const agr = mine ? [...new Set([...mine.entries()].filter(([, f]) => f.asks.size >= 2).map(([f]) => f))].sort() : [];
    const con = mine ? [...new Set([...mine.entries()].filter(([, f]) => f.dirs.size > 1).map(([f]) => f))].sort() : [];
    const aDiff = JSON.stringify(agr) !== JSON.stringify([...c.agreement].sort());
    const cDiff = JSON.stringify(con) !== JSON.stringify([...c.conflicts].sort());
    if (aDiff || cDiff) diffs.push({ cell_id: c.cell_id, stored_agreement: c.agreement, recomputed: agr, stored_conflicts: c.conflicts, recomputed_conflicts: con });
  }
  // profile attribution of the contested/frozen cell statuses (rule-3 mechanics)
  const statusByProfileComposition = countBy(frontier.cells.filter((c) => c.asks > 0), (c) => c.status + " | profiles " + (c.profiles || []).sort().join("+"));

  return {
    generated_at_utc: new Date().toISOString(),
    lane: "HYPOTHESIS WING — agreement is model consistency, never evidence (AGENTS.md rules 1, 5).",
    method: {
      pooled_definition: "a family counts as agreed in a scope when ≥2 distinct ask ids name it (any profile); conflicts when its directions differ across those asks (engine/lib/frontier.mjs applyLedger, engine/lib/hypotheses.mjs deriveHypotheses)",
      stratified_definition: "identical joins re-keyed by OE profile (engine/ledger/asks.jsonl latest record per ask id): same-profile agreement needs ≥2 asks of ONE profile; cross-profile mentions are counted as their own class, never folded into either",
      join: "exact replay of engine/tools/build_families.mjs --stage build (poolMechanismClaims → canonicalize → resolveMap → family fold → fam_<slug>) over " + JSON.stringify(RUN_DIRS),
      calibration: { cells_compared: compared, exact_matches: compared - diffs.length, diffs: diffs.slice(0, 10) },
    },
    consultations,
    per_cell_ask_composition: perCellComposition,
    cells_summary: cellsSummary,
    cells_detail: cellsOut.sort((a, b) => b.pooled_agreement_families - a.pooled_agreement_families || a.cell_id.localeCompare(b.cell_id)),
    families_summary: famSummary,
    frontier_status_by_profile_composition: sortedEntries(statusByProfileComposition).map(([k, v]) => ({ composition: k, cells: v })),
    registry_direction_conflict_flag: (famDoc?.families || []).filter((f) => f.direction_conflict === true).length,
    registry_replicated_n_consultations_ge2: (famDoc?.families || []).filter((f) => (f.n_consultations || 0) >= 2).length,
  };
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1"))) {
  console.log(JSON.stringify(stratify(), null, 1));
}
