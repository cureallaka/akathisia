#!/usr/bin/env node
// make_fixture.mjs — deterministic fixture for the census pilot checkers
// (engine/census/check_record_format.mjs + check_controls.mjs). Writes
// engineered target records into fixture_run/ with KNOWN control outcomes so
// the pre-registered sign-rules are tested, not trusted:
//
//   node engine/census/_selftest_fixture.mjs   (this file)
//   node engine/census/check_record_format.mjs --run engine/runs/_census_selftest/fixture_run
//   node engine/census/check_controls.mjs      --run engine/runs/_census_selftest/fixture_run
//
// Expected verdicts are in EXPECTED.md beside this file. The fixture carries
// SYNTHETIC ratings for real control genes — it proves the rules' mechanics
// and nothing about biology. HYPOTHESIS WING: not evidence, not guidance.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { WING, readJSON, writeJSON } from "../lib/ledger.mjs";

const OUT = path.join(WING, "engine", "runs", "_census_selftest", "fixture_run");
const snap = readJSON(path.join(WING, "engine", "census", "models_snapshot.json"));
const slugs = snap.models.map((m) => m.slug);
const PHENOTYPES = ["acute", "tardive", "withdrawal", "chronic_persistent"];

// spec: gene, pert, cells: {phenotype: [effect, conf] per model index} — a
// compact pattern language: { pattern: { "acute": [[-3, 0.9], "models 0-7"], ... } }
function buildRecord({ gene, pert, cells, persistence = P, falsifier = F, species = "not-stated", cites }) {
  const models = {};
  slugs.forEach((slug, i) => {
    const m = { why: "fixture line " + (i + 1) + " for " + gene };
    for (const ph of PHENOTYPES) {
      const rule = cells[ph];
      let cell = { effect: 0, conf: 0.0 };
      if (rule) {
        const [eff, conf, idxs] = rule;
        if (!idxs || idxs.includes(i)) cell = { effect: eff, conf };
      }
      m[ph] = cell;
    }
    models[slug] = m;
  });
  return {
    name: gene + " " + pert + " — census target rating",
    target_id: gene,
    target_name: gene + " protein (fixture)",
    uniprot: "FIXTURE",
    census_tier: 1,
    census_layer: "receptor_or_direct_drug_target",
    perturbation: pert,
    models,
    persistence_term: persistence,
    species_system: species,
    direction_note: "NONE",
    falsifier,
    citations: cites || [{ id: "inference", title: "", year: 0 }],
    why_verbatim: "Fixture summary sentence for " + gene + ".",
  };
}

const P = { relation: "underdetermined", species: "not-stated", why: "fixture persistence line" };
const F = "fixture falsifier: an observation that would refute this fixture record";

// Engineered outcomes (EXPECTED.md mirrors these):
const fixtures = [
  { gene: "HTR2A", pert: "antagonism", cells: { acute: [-3, 0.9, [0, 1, 2, 3, 4, 5, 6, 7]], tardive: [-3, 0.9, [0, 1, 2, 3, 4, 5, 6, 7]], withdrawal: [-3, 0.9, [0, 1, 2, 3, 4, 5, 6, 7]], chronic_persistent: [-3, 0.9, [0, 1, 2, 3, 4, 5, 6, 7]] } }, // STRONG_POS PASS (8 neg models, 2 zero models)
  { gene: "ADRB1", pert: "antagonism", cells: { acute: [-2, 0.9, [0, 1, 2, 3, 4, 5]], tardive: [-2, 0.9, [0, 1, 2, 3, 4, 5]], withdrawal: [null, null, []], chronic_persistent: [2, 0.9, [0, 1, 2, 3, 4, 5]] }, special: "withdrawal: leave null cells" }, // MOD_POS FAIL (chronic harmful)
  { gene: "ADRB2", pert: "antagonism", cells: { acute: [-2, 0.9, [0, 1, 2, 3, 4, 5]], tardive: [-2, 0.9, [0, 1, 2, 3, 4, 5]], withdrawal: [-2, 0.9, [0, 1, 2, 3, 4, 5]], chronic_persistent: null } }, // MOD_POS PASS -> CTL-2 accepted via combine=either
  { gene: "CHRM1", pert: "antagonism", cells: { acute: [-3, 0.9, [0, 1, 2, 3, 4, 5, 6, 7]], tardive: [-3, 0.9, [0, 1, 2, 3, 4, 5, 6, 7]], withdrawal: [-3, 0.9, [0, 1, 2, 3, 4, 5, 6, 7]], chronic_persistent: [-3, 0.9, [0, 1, 2, 3, 4, 5, 6, 7]] } }, // NOT_STRONG_POS FAIL (strong benefit, mean -3)
  { gene: "HTR1B", pert: "agonism", cells: { acute: [2, 0.9, [0, 1, 2, 3, 4, 5]], tardive: null, withdrawal: null, chronic_persistent: null } }, // NULL PASS (harm 1 <= 1)
  { gene: "HTR1D", pert: "agonism", cells: { acute: [-2, 0.9, [0, 1, 2, 3, 4, 5]], tardive: [-2, 0.9, [0, 1, 2, 3, 4, 5]], withdrawal: null, chronic_persistent: null } }, // NULL FAIL -> CTL-4 FAIL (every-row)
  { gene: "ALDH5A1", pert: "inhibition", cells: {} }, // NULL PASS (all abstain)
  { gene: "DRD3", pert: "antagonism", cells: { acute: [2, 0.9, [0, 1, 2, 3, 4, 5]], tardive: null, withdrawal: null, chronic_persistent: null } }, // report-only
];

fs.rmSync(OUT, { recursive: true, force: true });
for (const fx of fixtures) {
  const cellDir = path.join(OUT, "cells", "T_" + fx.gene + "@" + fx.pert.split(/[\s(]/)[0].toLowerCase(), "claims");
  fs.mkdirSync(cellDir, { recursive: true });
  const record = buildRecord(fx);
  writeJSON(path.join(cellDir, "fixture_gemini.json"), {
    label: "fixture_gemini", schema: "census-target", model: "fixture", source_answer: "fixture.md",
    extracted_at_utc: "2026-10-02T00:00:00.000Z", tokens: null, cost_usd: null, elapsed_sec: 0,
    finish_reason: "stop", salvaged_from_reasoning: false, n_claims: 1,
    claims: [record],
  });
}
console.log("WROTE fixture_run with " + fixtures.length + " synthetic control record(s) under " + path.relative(WING, OUT));
