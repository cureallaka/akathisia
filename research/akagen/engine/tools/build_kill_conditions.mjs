#!/usr/bin/env node
// build_kill_conditions.mjs — handoff 2026-09-25 T2: a verbatim kill condition for
// every mechanism family. A graph hypothesis node must state what would falsify
// it (cureallaka Gate 0 errors without a `## Kill condition`); akagen's families
// carried their tests only inside claims. This collects, per family id in
// engine/ledger/families.json, every source-stated `test` of the claims assigned
// to it — verbatim, full length — with ask id, claim index, label, run, triage
// class and the PRED-akagen-… id where the test was registered (T1).
//
// Joins, all reused, none re-decided: the claim pool is poolMechanismClaims over
// the triage run dirs; claim → family is operationalize_tests.familyByClaim (the
// exact replica of build_graph_v1_1.mjs); triage class is
// triage_tests.classifyTest (rules v5) on the full test; a PRED id exists where
// the claim is the i-th corpus-answerable triage row (PRED-akagen-<i+1>).
// `no_kill_condition: true` marks a family none of whose claims states a test.
// Deterministic, offline, $0; no wall-clock timestamp. HYPOTHESIS WING: the
// tests are model-stated (OE answers), not evidence (AGENTS.md 1, 5).
//
//   node engine/tools/build_kill_conditions.mjs           # write engine/ledger/kill_conditions.json
//   node engine/tools/build_kill_conditions.mjs --check   # exit 1 if stale
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { poolMechanismClaims, FAMILIES_PATH } from "../lib/families.mjs";
import { classifyTest } from "./triage_tests.mjs";
import { familyByClaim, stable } from "./operationalize_tests.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");
const TRIAGE = "runs/TEST-TRIAGE-2026-09-23.json";
const OUT = path.join(WING, "engine", "ledger", "kill_conditions.json");
const CLASSES = ["corpus-answerable", "experiment-only", "literature-answerable", "unclassified"];

export function build() {
  const triage = JSON.parse(fs.readFileSync(path.join(WING, TRIAGE), "utf8"));
  const runDirs = JSON.parse(triage.inputs.claim_pool.replace(/^poolMechanismClaims over /, ""));
  const pool = poolMechanismClaims(runDirs);
  const fam = familyByClaim(runDirs);
  const predId = new Map(triage.corpus_answerable.map((r, i) => [`${r.run}|${r.label}|${r.claim_index}`, "PRED-akagen-" + String(i + 1).padStart(5, "0")]));
  const famIds = JSON.parse(fs.readFileSync(FAMILIES_PATH, "utf8")).families.map((f) => f.id);
  const byFam = new Map(famIds.map((id) => [id, []]));
  let unjoined = 0;
  const classCount = {};
  for (const c of pool) {
    const k = `${c.run}|${c.label}|${c.ci}`;
    const id = fam.get(k);
    const test = c.test && String(c.test).trim() ? String(c.test) : null;
    const cls = classifyTest(c.test);
    classCount[cls] = (classCount[cls] || 0) + 1;
    if (!id || !byFam.has(id)) { unjoined++; continue; }
    if (!test) continue;
    byFam.get(id).push({ ask_id: c.ask_id, claim_index: c.ci, label: c.label, run: c.run, triage_class: cls, prediction_id: predId.get(k) ?? null, test });
  }
  const families = {};
  for (const id of [...byFam.keys()].sort()) {
    const tests = byFam.get(id).sort((a, b) => a.run.localeCompare(b.run) || a.label.localeCompare(b.label) || a.claim_index - b.claim_index);
    const by_class = Object.fromEntries(CLASSES.map((k) => [k, tests.filter((t) => t.triage_class === k).length]));
    families[id] = { n_tests: tests.length, by_class, no_kill_condition: tests.length === 0, tests };
  }
  const vals = Object.values(families);
  const doc = {
    lane: "HYPOTHESIS WING — verbatim source-stated falsification tests grouped by mechanism family; model-stated kill conditions, not evidence (AGENTS.md 1, 5). A test's presence says what would count against a family, never that anything does.",
    generated_by: "node engine/tools/build_kill_conditions.mjs",
    inputs: { claim_pool: triage.inputs.claim_pool, families: "engine/ledger/families.json", triage_rules: "engine/tools/triage_tests.mjs classifyTest (rules v5)", predictions: "runs/PREDICTIONS-2026-09-25/predictions.jsonl (id = PRED-akagen-<triage index + 1>)" },
    counts: {
      families: vals.length,
      with_kill_condition: vals.filter((f) => !f.no_kill_condition).length,
      with_corpus_answerable: vals.filter((f) => f.by_class["corpus-answerable"] > 0).length,
      no_kill_condition: vals.filter((f) => f.no_kill_condition).length,
      tests: vals.reduce((a, f) => a + f.n_tests, 0),
      claims_pooled: pool.length, claims_unjoined: unjoined,
      tests_by_class: Object.fromEntries(CLASSES.map((k) => [k, classCount[k] || 0])),
      tests_with_prediction_id: vals.reduce((a, f) => a + f.tests.filter((t) => t.prediction_id).length, 0),
    },
    families,
  };
  return JSON.stringify(JSON.parse(stable(doc)), null, 1) + "\n";
}

function main() {
  const out = build();
  if (process.argv.includes("--check")) {
    const cur = fs.existsSync(OUT) ? fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") : null;
    console.log(cur === out ? "up to date" : "STALE: engine/ledger/kill_conditions.json");
    process.exit(cur === out ? 0 : 1);
  }
  fs.writeFileSync(OUT, out);
  console.log(JSON.stringify(JSON.parse(out).counts));
  console.log("wrote", path.relative(WING, OUT));
}
const IS_MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (IS_MAIN) main();
