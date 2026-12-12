#!/usr/bin/env node
// plan_sweep.mjs — the Phase 5 GENERATION-1 SWEEP planner, per the registered
// configuration (engine/census/phase5_registration.json). Produces ONE tranche
// per repeat run on the registered profile (osler). DRY-RUN BY DEFAULT.
//
//   node engine/census/plan_sweep.mjs --repeat 1                     # dry run
//   node engine/census/plan_sweep.mjs --repeat 1 --commit --stamp <ts>
//   node engine/census/plan_sweep.mjs --repeat 2 --commit --stamp <ts>
//
// Grid rows (all computed from files, nothing typed):
//   - rated universe (universe_role=rated in targets-v2.json at the v2 freeze):
//     chosen-direction rows (term != open) -> 1 row at the ChEMBL term;
//     OPEN rows -> 2 rows at the registered activity pair (decrease / increase).
//   - the null reservoir sample (n = registration.reservoir_sample.n, seed
//     registered) -> 2 rows each (both directions), embedded negative controls.
//   - the 7 step-0 control cells are REFUSED: they sit at their registered
//     9-ask lifetime; step 0 IS their measurement.
// Every repeat is a separate tranche; repeats share cells, so each ask carries
// the canonical consultation suffix (repeat N of R) — a new question hash per
// repeat, within the engine's own <=3-asks-per-cell cap for fresh cells.
// Freeze-verified at plan time (targets-v2 + rules_v2 sha256). No OE ask, no
// model call (AGENTS.md rule 6); run.mjs spends them.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {
  BANNER, WING, RUNS, readJSON, writeJSON, renderTemplate, questionHash, stampUTC, depthSuffix,
  latestAsks, committedTranches,
} from "../lib/ledger.mjs";
import { knownHashes } from "../lib/frontier.mjs";

const CENSUS = path.join(WING, "engine", "census");
const REG = readJSON(path.join(CENSUS, "phase5_registration.json"));
const SNAPSHOT = readJSON(path.join(CENSUS, "models_snapshot.json"));
const PILOT = readJSON(path.join(CENSUS, "pilot_v1.json"));
const TEMPLATE = "census_target_v3.md";
const TEMPLATE_VERSION = "census_target_v3";
const LATENCY_S = { snow: 265, sackett: 265, osler: 34 };
const PACE_S = 75;
const QUESTION_CAP = 5860;

function argVal(k, d) { const i = process.argv.indexOf(k); return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : d; }
const repeat = Number(argVal("--repeat", 0));
const commit = process.argv.includes("--commit");
const stamp = argVal("--stamp", null);
const profile = argVal("--profile", REG.sweep.profile);
if (!repeat || repeat < 1 || repeat > 3) { console.error("ERROR: --repeat 1|2|3 required"); process.exit(1); }
if (repeat > REG.sweep.repeat_max && REG.sweep.repeat_max) { console.error(`ERROR: repeat ${repeat} exceeds the registered maximum ${REG.sweep.repeat_max}`); process.exit(1); }
if (commit && !stamp) { console.error("ERROR: --commit requires --stamp"); process.exit(1); }

// freeze verification (targets-v2 + rules_v2 against the v2 freeze file)
const freeze = readJSON(path.join(WING, REG.universe.freeze_file));
const sha = (p) => crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");
const verify = (rel, expected) => {
  const p = path.join(WING, rel);
  if (!fs.existsSync(p)) throw new Error(rel + " missing");
  const got = sha(p);
  if (got !== expected) throw new Error(rel + " sha256 " + got.slice(0, 12) + "… != freeze " + expected.slice(0, 12) + "… — refusing");
};
verify(REG.universe.targets_file, freeze.targets_sha256);
verify(REG.universe.rules_file, freeze.rules_sha256);

const universe = readJSON(path.join(WING, REG.universe.targets_file));
const dirs = readJSON(path.join(WING, REG.directions.file));
const dirByGene = new Map(dirs.rows.map((r) => [r.target_id, r]));
const rated = universe.targets.filter((t) => t.universe_role === "rated");
const reservoir = universe.targets.filter((t) => t.universe_role === "null_reservoir");

// Gene-level collapse (data-shape fact, computed from files): several UniProt
// entries can share one gene symbol (measured: GNAS x4 — splice isoforms as
// separate ChEMBL targets). The grid rates the GENE: duplicates collapse into
// one cell with their drug-action records merged; the collapse is recorded on
// the tranche, never silently dropped.
const collapsed = [];
const ratedByGene = new Map();
for (const t of [...rated].sort((a, b) => String(a.uniprot).localeCompare(String(b.uniprot)))) {
  if (!ratedByGene.has(t.target_id)) { ratedByGene.set(t.target_id, t); continue; }
  const kept = ratedByGene.get(t.target_id);
  collapsed.push({ gene: t.target_id, uniprot: t.uniprot, merged_into_uniprot: kept.uniprot });
  kept.drug_actions = [...(kept.drug_actions || []), ...(t.drug_actions || [])];
}

// deterministic reservoir sample (same rule as sample_null_reservoir.mjs)
const seed = REG.universe.reservoir_sample.seed;
const sampleN = REG.universe.reservoir_sample.n;
const sample = reservoir
  .map((r) => ({ t: r, k: crypto.createHash("sha256").update(`${seed}:${r.target_id}`).digest("hex") }))
  .sort((a, b) => (a.k < b.k ? -1 : a.k > b.k ? 1 : 0))
  .slice(0, sampleN)
  .map((x) => x.t);

// step-0 control cells are at their registered lifetime — excluded BY GENE
// (ADRB1/ADRB2/CHRM1 are OPEN in directions_v2; a direction-keyed exclusion
// would have missed them and double-rated control cells — caught by the first
// dry run's row count).
const step0 = readJSON(path.join(CENSUS, "step0_registration.json"));
const excludedGenes = new Set(step0.cells.map((c) => c.gene));

// build the grid rows: [gene, perturbation-text, pertKey, provenance]
const OPEN_PAIR = REG.directions.open_direction_pair;
// the ask renders the SHORT leading form; it must stay a prefix of the
// registered definition (a registration edit that breaks this stops the planner)
const OPEN_SHORT = REG.directions.open_direction_pair.ask_short_form;
for (const [k, v] of Object.entries(OPEN_SHORT)) {
  if (!OPEN_PAIR[k].startsWith(v)) {
    throw new Error("ask_short_form '" + k + "' is not a prefix of the registered definition — reconcile");
  }
}
const gridRows = [];
for (const t of ratedByGene.values()) {
  const d = dirByGene.get(t.target_id);
  if (!d) throw new Error("no direction row for rated target " + t.target_id);
  if (excludedGenes.has(t.target_id)) continue;
  if (d.term !== "open") {
    gridRows.push({ gene: t.target_id, perturbation: d.term, key: String(d.term).split(/[\s(]/)[0].toLowerCase(), source: d.source, single: true });
  } else {
    gridRows.push({ gene: t.target_id, perturbation: OPEN_SHORT.decrease, key: "decrease", source: "open (both directions)", single: false });
    gridRows.push({ gene: t.target_id, perturbation: OPEN_SHORT.increase, key: "increase", source: "open (both directions)", single: false });
  }
}
for (const t of sample) {
  gridRows.push({ gene: t.target_id, perturbation: OPEN_SHORT.decrease, key: "decrease", source: "null_reservoir (embedded negative control)", single: false });
  gridRows.push({ gene: t.target_id, perturbation: OPEN_SHORT.increase, key: "increase", source: "null_reservoir (embedded negative control)", single: false });
}

const gtexLine = (row) => {
  const g = row.gtex_basal_ganglia;
  if (!g || !g.median_tpm) return "GTEx expression: none in the universe (annotation only; absence of an annotation is not absence).";
  const m = g.median_tpm; const f = (x) => (x == null ? "n/a" : Number(x).toFixed(2));
  return `GTEx bulk TPM (annotation; bulk misses sparse cells; near-0 is not absence): caudate ${f(m.Brain_Caudate_basal_ganglia)}, putamen ${f(m.Brain_Putamen_basal_ganglia)}, nacc ${f(m.Brain_Nucleus_accumbens_basal_ganglia)}.`;
};
const drugLine = (row) => {
  const acts = row.drug_actions || [];
  if (!acts.length) return `Linked drug mechanisms: none in the universe (Tier ${row.tier} neighbourhood row; entry: ${(row.entry_route || []).join(", ") || "none"}).`;
  const seen = new Map();
  for (const a of acts) { const k = a.molecule + "|" + a.action_type; if (!seen.has(k)) seen.set(k, `${a.molecule}: ${String(a.mechanism_of_action || a.action_type).toLowerCase()}`); }
  const parts = [...seen.values()]; const head = parts.slice(0, 2);
  const tail = parts.length > head.length ? ` (+ ${parts.length - head.length} more)` : "";
  return `Linked drug mechanisms (labels): ${head.join("; ")}${tail}.`;
};
const modelsBlock = snap => snap.models.map((m) => `- ${m.slug} | ${m.one_line_preview} | persists: ${m.persistence.predicts_outlasting_drug}`).join("\n");
const phenotypesBlock = pilot => {
  const p = pilot.phenotypes;
  return `- acute: ${p.acute}\n- tardive: ${p.tardive}\n- withdrawal: ${p.withdrawal}\n- chronic_persistent: ${p.chronic_persistent}`;
};

const hashes = knownHashes();
const priorByCell = new Map();
for (const a of latestAsks()) {
  if (!a.cell_id) continue;
  if (!priorByCell.has(a.cell_id)) priorByCell.set(a.cell_id, []);
  priorByCell.get(a.cell_id).push(a);
}

const asks = [];
const refusals = [];
let n = 0;
for (const g of gridRows) {
  const cellId = `T:${g.gene}@${g.key}`;
  const row = universe.targets.find((t) => t.target_id === g.gene);
  const vars = {
    gene: row.gene_symbol || row.target_id,
    protein: row.protein || "",
    uniprot: row.uniprot,
    tier: String(row.tier),
    layer: row.layer,
    entry_route: (row.entry_route || []).join(", "),
    perturbation: g.perturbation,
    gtex_line: gtexLine(row),
    drug_actions_line: drugLine(row),
    models_block: modelsBlock(SNAPSHOT),
    phenotypes_block: phenotypesBlock(PILOT),
  };
  let question = renderTemplate(TEMPLATE, vars);
  if (question.length > 5860) { refusals.push({ cell_id: cellId, why: `base render ${question.length} > 5860` }); continue; }
  question += depthSuffix(repeat, REG.sweep.repeat_max || 3);
  if (question.length > 6000) { refusals.push({ cell_id: cellId, why: `suffix-inclusive ${question.length} > 6000` }); continue; }
  const hash = questionHash(TEMPLATE_VERSION, cellId, question);
  if (hashes.has(hash)) { refusals.push({ cell_id: cellId, why: "question hash already asked or committed" }); continue; }
  hashes.add(hash);
  n++;
  asks.push({
    ask_id: `${stamp || stampUTC()}_${String(n).padStart(2, "0")}`,
    cell_id: cellId, phase: "T", template: TEMPLATE, template_version: TEMPLATE_VERSION,
    question_sha256: hash, profile, question_chars: question.length,
    kind: "depth", question, vars,
    consultation: repeat, of: REG.sweep.repeat_max || 3,
    census_role: g.source.startsWith("null_reservoir") ? "null-reservoir-control" : "rated",
    direction_source: g.source,
    why_now: `census generation-1 sweep: ${g.gene}@${g.key} (${g.source}), repeat ${repeat} of ${REG.sweep.repeat_max || 3} on ${profile} — screening shortlist measurement, never a surfacing claim`,
  });
}

const estSeconds = asks.reduce((s, a) => s + (LATENCY_S[a.profile] || 300) + PACE_S, 0);
const estHours = Math.round((estSeconds / 3600) * 10) / 10;
console.log("== census generation-1 sweep planner — repeat " + repeat + " on " + profile + " — " + BANNER.slice(0, 40) + "…");
console.log(`freeze verified: targets ${freeze.targets_sha256.slice(0, 12)}… rules ${freeze.rules_sha256.slice(0, 12)}… | rated 258, reservoir sample ${sample.length} (seed ${seed}) | control genes excluded: ${excludedGenes.size}`);
if (collapsed.length) console.log(`gene-level collapse (UniProt isoforms sharing a symbol): ${collapsed.map((c) => c.gene).join(", ")} — merged, recorded on the tranche`);
console.log(`grid rows this repeat: ${gridRows.length} | proposed ${asks.length} ask(s), refused ${refusals.length} | wall-clock ≈ ${estHours} h at pace`);
for (const r of refusals.slice(0, 10)) console.log(`REFUSED ${r.cell_id}: ${r.why}`);
if (!commit) { console.log("\n(dry run — nothing written)"); process.exit(0); }
const runDir = path.join(RUNS, stamp);
fs.mkdirSync(runDir, { recursive: true });
const tranche = {
  version: "tranche/1.0", lane: BANNER, mode: "census-gen1-sweep-v1",
  created_at_utc: new Date().toISOString(), stamp: stamp, cap: asks.length,
  hours_budget: Math.ceil(estHours + 1), wall_clock_estimate_s: estSeconds, wall_clock_estimate_hours: estHours,
  census_pilot: {
    registration: "engine/census/phase5_registration.json",
    repeat, profile, template: TEMPLATE, template_version: TEMPLATE_VERSION,
    targets_file: REG.universe.targets_file, targets_sha256: freeze.targets_sha256,
    rules_file: REG.universe.rules_file, rules_sha256: freeze.rules_sha256,
    collapsed_gene_rows: collapsed,
    reservoir_sample: sample.map((t) => t.target_id),
  },
  refusals, asks,
};
writeJSON(path.join(runDir, "tranche.json"), tranche);
console.log(`\nCOMMITTED: ${path.join(runDir, "tranche.json")} (${asks.length} asks)`);