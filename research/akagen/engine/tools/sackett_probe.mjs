#!/usr/bin/env node
// sackett_probe.mjs — handoff T5 (owner-authorized A1, 2026-09-23): build the
// ONE-ask tranche for the first sackett consultation in the wing's history, on
// adjudication-plan item #1 (A:S-current-flooding@any@any,
// runs/DISCRIMINATION-STATUS-2026-09-21.md), using ONLY the engine's own
// machinery: frontier cells + renderTemplate + depthSuffix + questionHash +
// knownHashes (§3 rule 2). The tool writes the tranche and does NOTHING else —
// engine/run.mjs is the asker (its full safety contract applies: pre-run
// oe_health, permanent abort on 403/challenge/throttle, no retry).
//
//   node engine/tools/sackett_probe.mjs            # dry: build + print + verify
//   node engine/tools/sackett_probe.mjs --commit   # write engine/runs/<stamp>/tranche.json
//
// Profile note (logged deviation): eligible() offers this cell a depth-3 ask on
// its OWN profile (snow); A1 authorizes the probe on SACKETT (the memo's
// adjudication profile, never run by this wing), so the profile is overridden
// to sackett here and the consultation numbering (3 of 3, within the ≤3-asks-
// per-cell rule) comes from eligible()'s own computation.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  BANNER, RUNS, readJSON, writeJSON, renderTemplate, questionHash, stampUTC, depthSuffix,
} from "../lib/ledger.mjs";
import { buildCells, applyLedger, eligible, whyNow, knownHashes } from "../lib/frontier.mjs";
import { loadExplananda, loadInsults, loadSeeds, loadAkagenClusters } from "../lib/ledger.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2).filter((a) => !a.startsWith("--"));
const CELL = args[0] || "A:S-current-flooding@any@any";
const PROFILE = "sackett"; // A1: the probe exists to see this profile for the first time

const explananda = loadExplananda();
const insults = loadInsults();
const seeds = loadSeeds();
const clusters = loadAkagenClusters("runs/2026-09-20_pilot/consensus.json");
const built = buildCells({ explananda, insults, seeds, clusters });
const cells = applyLedger(built.cells);
const cell = cells.find((c) => c.cell_id === CELL);
if (!cell) { console.error("FATAL: cell not in frontier: " + CELL); process.exit(1); }

const elig = eligible(cell);
console.log("cell:", cell.cell_id, "| status:", cell.status, "| asks:", cell.asks, "| profiles:", JSON.stringify(cell.profiles));
console.log("eligible() (engine's own next step):", JSON.stringify(elig));
if (!elig || elig.kind !== "depth") {
  console.error("FATAL: the engine does not offer a depth consultation for this cell (offered: " + JSON.stringify(elig) + ") — refusing to invent one");
  process.exit(1);
}
const consultation = elig.consultation, of = elig.of;
let question = renderTemplate(cell.template, cell.vars);
question += depthSuffix(consultation, of);
const hash = questionHash(cell.template_version, cell.cell_id, question);
if (knownHashes().has(hash)) { console.error("FATAL: question hash already asked/committed (§3 rule 2)"); process.exit(1); }

const stamp = stampUTC() + "_sackett_probe";
const ask = {
  ask_id: `${stamp}_01`,
  cell_id: cell.cell_id, phase: cell.phase, template: cell.template,
  template_version: cell.template_version, question_sha256: hash,
  profile: PROFILE, question_chars: question.length,
  kind: "depth", question, vars: cell.vars,
  consultation, of,
  why_now: whyNow(cell, PROFILE, "depth") + " | T5 A1-authorized sackett probe (first sackett ask in the wing's history) on adjudication-plan item #1; profile overridden from the engine's depth suggestion per owner box A1, 2026-09-23",
};
const tranche = {
  version: "tranche/1.0", lane: BANNER, mode: "sackett-probe",
  created_at_utc: new Date().toISOString(), stamp, cap: 1,
  snow_cap: 0, l_cap: 0, hours_budget: 1,
  wall_clock_estimate_s: 340, wall_clock_estimate_hours: 0.1,
  consensus_source: "runs/2026-09-20_pilot/consensus.json", seed_exclusions: [], refusals: [],
  note: "T5 (owner A1): exactly ONE ask, sackett profile, plan item #1. Abort contract of engine/run.mjs applies verbatim; no retry on any failure.",
  asks: [ask],
};

console.log(`[${ask.ask_id}] ${ask.phase} ${ask.cell_id} profile=${ask.profile} chars=${ask.question_chars} kind=${ask.kind} consultation=${consultation} of=${of}`);
console.log("  hash=" + hash.slice(0, 16) + "…");
console.log("  why_now: " + ask.why_now);

if (!process.argv.includes("--commit")) { console.log("\n(dry — nothing written; --commit writes the tranche only)"); process.exit(0); }
const runDir = path.join(RUNS, stamp);
fs.mkdirSync(runDir, { recursive: true });
writeJSON(path.join(runDir, "tranche.json"), tranche);
console.log("COMMITTED: " + path.join(runDir, "tranche.json") + " (1 ask, profile " + PROFILE + ")");
