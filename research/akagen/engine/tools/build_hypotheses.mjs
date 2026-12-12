#!/usr/bin/env node
// build_hypotheses.mjs — Phase 1 step 2 tool (handoff §3½): derive the
// hypothesis ledger from the family registry + whatever event artifacts exist
// (chains.json, compounds.json, grounded/residual/discriminator maps as they
// arrive). Pure code on top of the registry; re-run after each new artifact.
//
//   node engine/tools/build_hypotheses.mjs [--chains runs/<stamp>/chains.json]
//                                          [--compounds engine/ledger/compounds.json]
//
// Zero OE asks; zero model calls (status derivation is Pass F, pure code).
import fs from "node:fs";
import path from "node:path";
import { ENGINE, readJSON } from "../lib/ledger.mjs";
import { loadFamilies, WORK } from "../lib/families.mjs";
import { deriveHypotheses, saveHypotheses } from "../lib/hypotheses.mjs";

function arg(name, fallback = null) {
  const i = process.argv.indexOf(name);
  return i !== -1 ? process.argv[i + 1] : fallback;
}

const familiesDoc = loadFamilies();
let chainsDoc = null, compoundsDoc = null, groundedDoc = null;
const chainsArg = arg("--chains");
if (chainsArg) chainsDoc = readJSON(path.resolve(ENGINE, chainsArg.replace(/^engine[\\/]/, "")));
else {
  // prefer the persistent union (engine/ledger/chains.json); fall back to the
  // most recent per-run artifact
  const union = path.join(ENGINE, "ledger", "chains.json");
  if (fs.existsSync(union)) chainsDoc = readJSON(union);
  else {
    const runsDir = path.join(ENGINE, "runs");
    if (fs.existsSync(runsDir)) for (const d of fs.readdirSync(runsDir).sort().reverse()) {
      const p = path.join(runsDir, d, "chains.json");
      if (fs.existsSync(p)) { chainsDoc = readJSON(p); break; }
    }
  }
}
const compArg = arg("--compounds", "engine/ledger/compounds.json");
if (fs.existsSync(path.resolve(ENGINE, compArg.replace(/^engine[\\/]/, "")))) {
  compoundsDoc = readJSON(path.resolve(ENGINE, compArg.replace(/^engine[\\/]/, "")));
}
// grounded map (citation pass) lands at ledger/grounded.json when it runs
groundedDoc = fs.existsSync(path.join(ENGINE, "ledger", "grounded.json")) ? readJSON(path.join(ENGINE, "ledger", "grounded.json")) : null;

// corpus-oracle discriminations (apply_oracle_results.mjs, handoff 2026-09-25 T4):
// families with a SUPPORTED/CONTRADICTED corpus verdict keep flags.discriminated
const corpusTestsPath = path.join(ENGINE, "ledger", "corpus_tests.json");
const discriminatorDoc = fs.existsSync(corpusTestsPath) ? readJSON(corpusTestsPath).discriminated ?? null : null;

const doc = deriveHypotheses({ familiesDoc, chainsDoc, compoundsDoc, groundedDoc, discriminatorDoc });
saveHypotheses(doc);
console.log(JSON.stringify({
  hypotheses: doc.summary.hypotheses, statuses: doc.summary.statuses, flags: doc.summary.flags,
  chains_doc: chainsDoc ? (chainsDoc.stamp || "present") : "absent", compounds_doc: compoundsDoc ? "present" : "absent",
}, null, 1));
console.log("\nCONTESTED hypotheses:");
for (const h of doc.hypotheses.filter((x) => x.status === "contested").slice(0, 12))
  console.log(`- ${h.id} (${h.n_consultations} consults) — ${h.contested_evidence}`);
