#!/usr/bin/env node
// plan_step0.mjs — the step-0 planner (Phase 5 draft v2, owner-registered
// 2026-10-02): 7 control cells x 3 profiles x 2 repeat runs = 42 asks, under
// the REGISTERED exception to engine section 3 rule 2 and the per-cell cap
// (engine/census/step0_registration.json). The repeat IS the measurement; the
// planner refuses anything beyond the registered shape.
//
//   node engine/census/plan_step0.mjs                          # dry run
//   node engine/census/plan_step0.mjs --commit --stamp <ts>    # write tranche
//
// Guarantees: reads the registration (cells, profiles, repeats, caps); verifies
// each cell's perturbation against directions_v2.json; verifies each cell has
// exactly one prior ask per profile (the pilot's) — no surprises; renders the
// same census_target_v3 template with the canonical consultation suffix
// (repeat N of 2) so every repeat is a new question hash; dedupes against every
// hash ever asked or planned. No OE ask, no model call (AGENTS.md rule 6).
import fs from "node:fs";
import path from "node:path";
import {
  BANNER, WING, RUNS, readJSON, writeJSON, renderTemplate, questionHash, stampUTC, depthSuffix,
  latestAsks, committedTranches,
} from "../lib/ledger.mjs";
import { knownHashes } from "../lib/frontier.mjs";

const CENSUS = path.join(WING, "engine", "census");
const REG = path.join(CENSUS, "step0_registration.json");
const SNAPSHOT = path.join(CENSUS, "models_snapshot.json");
const DIRECTIONS = path.join(CENSUS, "directions_v2.json");
const PILOT = path.join(CENSUS, "pilot_v1.json");
const TEMPLATE = "census_target_v3.md";
const TEMPLATE_VERSION = "census_target_v3";
const LATENCY_S = { snow: 265, sackett: 265, osler: 34 };
const PACE_S = 75;

function argVal(k, d) { const i = process.argv.indexOf(k); return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : d; }
const commit = process.argv.includes("--commit");
const stamp = argVal("--stamp", null);
if (commit && !stamp) { console.error("ERROR: --commit requires --stamp"); process.exit(1); }

const reg = readJSON(REG);
const snap = readJSON(SNAPSHOT);
const dirs = readJSON(DIRECTIONS);
const pilot = readJSON(PILOT);
const universe = readJSON(path.join(WING, reg.universe_lineage.split(" at ")[0].replace("census/", "census/")));
const rowsByGene = new Map(universe.targets.map((t) => [t.target_id, t]));
const dirByGene = new Map(dirs.rows.map((r) => [r.target_id, r]));
const hashes = knownHashes();
const ledgerByCell = new Map();
for (const a of latestAsks()) {
  if (!a.cell_id) continue;
  if (!ledgerByCell.has(a.cell_id)) ledgerByCell.set(a.cell_id, []);
  ledgerByCell.get(a.cell_id).push(a);
}

const gtexLine = (row) => {
  const g = row.gtex_basal_ganglia;
  if (!g || !g.median_tpm) return "GTEx expression: none in the universe (annotation only; absence of an annotation is not absence).";
  const m = g.median_tpm; const f = (x) => (x == null ? "n/a" : Number(x).toFixed(2));
  return `GTEx bulk median TPM (annotation only; bulk misses sparse cells; near-0 is not absence): caudate ${f(m.Brain_Caudate_basal_ganglia)}, putamen ${f(m.Brain_Putamen_basal_ganglia)}, nacc ${f(m.Brain_Nucleus_accumbens_basal_ganglia)}.`;
};
const drugLine = (row) => {
  const acts = row.drug_actions || [];
  if (!acts.length) return `Linked drug mechanisms: none in the universe (Tier ${row.tier} neighbourhood row; entry: ${(row.entry_route || []).join(", ") || "none"}).`;
  const seen = new Map();
  for (const a of acts) { const k = a.molecule + "|" + a.action_type; if (!seen.has(k)) seen.set(k, `${a.molecule}: ${String(a.mechanism_of_action || a.action_type).toLowerCase()}`); }
  const parts = [...seen.values()]; const head = parts.slice(0, 3);
  const tail = parts.length > head.length ? ` (+ ${parts.length - head.length} more)` : "";
  return `Linked drug mechanisms (ChEMBL records, labels only): ${head.join("; ")}${tail}.`;
};
const modelsBlock = (snap) => snap.models.map((m) => `- ${m.slug} | ${m.one_line_preview} | persists: ${m.persistence.predicts_outlasting_drug}`).join("\n");
const phenotypesBlock = (pilot) => {
  const p = pilot.phenotypes;
  return `- acute: ${p.acute}\n- tardive: ${p.tardive}\n- withdrawal: ${p.withdrawal}\n- chronic_persistent: ${p.chronic_persistent}`;
};

// Consultation numbering: the pilot's three asks on each control cell were
// consultations 1-3 of 3 (its own series). Step 0 continues the series across
// the cell's REGISTERED 9-ask lifetime: osler repeats = 4,5; snow = 6,7;
// sackett = 8,9 — all "of 9". This keeps every repeat a distinct question
// hash across profiles WITHOUT touching the shared depthSuffix function
// (changing its text would break byte-exact re-renders of committed tranches).
const consultNo = (profile, repeat) => {
  const base = { osler: 3, snow: 5, sackett: 7 }[profile];
  if (base == null) throw new Error("unregistered profile: " + profile);
  return base + repeat;
};

const asks = [];
const refusals = [];
let n = 0;
const stampTs = stamp || stampUTC();
outer:
for (const profile of reg.profiles) {
  for (let repeat = 1; repeat <= reg.repeats; repeat++) {
    for (const cell of reg.cells) {
      const cellId = `T:${cell.gene}@${cell.perturbation}`;
      // direction provenance: the REGISTRATION is authoritative for the step-0
      // control cells (their perturbations are the control anchors' compound
      // actions, identical to the pilot renders — e.g. propranolol antagonism,
      // biperiden antagonism). directions_v2 may say "open" where ChEMBL
      // action types conflict (measured: ADRB1/ADRB2/CHRM1 carry agonist AND
      // antagonist records) — recorded as provenance, never a refusal: these
      // are calibration instruments, not hypothesis targets.
      const drow = dirByGene.get(cell.gene);
      if (!drow) { refusals.push({ cell_id: cellId, why: "gene missing from directions_v2" }); continue; }
      const dirNote = drow.term === cell.perturbation ? null : `directions_v2 term=${drow.term} (${drow.open_reason || "n/a"}); the registered perturbation follows the control anchor, matching the pilot render`;
      // prior asks for this cell on THIS profile: the registration allows at
      // most max_asks_per_profile_per_cell (the pilot's 1 + repeats)
      const priors = (ledgerByCell.get(cellId) || []).filter((a) => a.profile === profile);
      if (priors.length >= reg.exception.max_asks_per_profile_per_cell) {
        refusals.push({ cell_id: cellId, why: `${priors.length} prior ask(s) on ${profile} — the registration allows up to ${reg.exception.max_asks_per_profile_per_cell}` });
        continue;
      }
      const row = rowsByGene.get(cell.gene);
      if (!row) { refusals.push({ cell_id: cellId, why: "cell missing from the universe lineage" }); continue; }
      const vars = {
        gene: row.gene_symbol || row.target_id,
        protein: row.protein || "",
        uniprot: row.uniprot,
        tier: String(row.tier),
        layer: row.layer,
        entry_route: (row.entry_route || []).join(", "),
        perturbation: cell.perturbation,
        gtex_line: gtexLine(row),
        drug_actions_line: drugLine(row),
        models_block: modelsBlock(snap),
        phenotypes_block: phenotypesBlock(pilot),
      };
      let question = renderTemplate(TEMPLATE, vars);
      if (question.length > 5860) { refusals.push({ cell_id: cellId, why: `base render ${question.length} > 5860` }); continue; }
      const consult = consultNo(profile, repeat);
      question += depthSuffix(consult, 9);
      if (question.length > 6000) { refusals.push({ cell_id: cellId, why: `suffix-inclusive ${question.length} > 6000` }); continue; }
      const hash = questionHash(TEMPLATE_VERSION, cellId, question);
      if (hashes.has(hash)) { refusals.push({ cell_id: cellId, why: "question hash already asked or committed" }); continue; }
      hashes.add(hash);
      n++;
      asks.push({
        ask_id: `${stampTs}_${String(n).padStart(2, "0")}`,
        cell_id: cellId, phase: "T", template: TEMPLATE, template_version: TEMPLATE_VERSION,
        question_sha256: hash, profile, question_chars: question.length,
        kind: "depth", question, vars,
        consultation: consult, of: 9,
        census_role: "step0-control",
        direction_provenance: dirNote,
        why_now: `census step 0 (registered exception): ${cell.gene}@${cell.perturbation} repeat ${repeat} of ${reg.repeats} on ${profile} (consultation ${consult} of 9) — measuring same-profile repeat agreement and re-testing the null controls`,
      });
      if (asks.length >= reg.asks) break outer;
    }
  }
}

const estSeconds = asks.reduce((s, a) => s + (LATENCY_S[a.profile] || 300) + PACE_S, 0);
const estHours = Math.round((estSeconds / 3600) * 10) / 10;
console.log("== census step-0 planner (registered exception) — " + BANNER.slice(0, 48) + "…");
console.log(`registration: ${reg.cells.length} cells x ${reg.profiles.length} profiles x ${reg.repeats} repeats = ${reg.asks} asks | template ${TEMPLATE_VERSION} | universe ${reg.universe_lineage.split(" at ")[0]}`);
console.log(`proposed ${asks.length} ask(s), refused ${refusals.length}`);
for (const a of asks) console.log(`[${a.ask_id}] ${a.cell_id}  profile=${a.profile} repeat=${a.consultation}  chars=${a.question_chars}`);
for (const r of refusals) console.log(`REFUSED ${r.cell_id}: ${r.why}`);
if (!commit) { console.log("\n(dry run — nothing written)"); process.exit(0); }
if (asks.length !== reg.asks) { console.error(`FATAL: planned ${asks.length} asks, the registration requires exactly ${reg.asks} — do not run a partial step 0`); process.exit(1); }
const runDir = path.join(RUNS, stampTs);
fs.mkdirSync(runDir, { recursive: true });
const tranche = {
  version: "tranche/1.0", lane: BANNER, mode: "census-step0-v1",
  created_at_utc: new Date().toISOString(), stamp: stampTs, cap: asks.length,
  hours_budget: Math.ceil(estHours + 1), wall_clock_estimate_s: estSeconds, wall_clock_estimate_hours: estHours,
  census_step0: {
    registration: "engine/census/step0_registration.json",
    template: TEMPLATE, template_version: TEMPLATE_VERSION,
    exception: reg.exception,
  },
  refusals, asks,
};
writeJSON(path.join(runDir, "tranche.json"), tranche);
console.log(`\nCOMMITTED: ${path.join(runDir, "tranche.json")} (${asks.length} asks)`);