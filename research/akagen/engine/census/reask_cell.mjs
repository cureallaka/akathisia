#!/usr/bin/env node
// reask_cell.mjs — emit a ONE-ASK tranche re-asking a single cell whose prior
// ask FAILED (measured: 2026-10-02_census_sweep_r1_114 died in the 403 abort).
// The re-ask renders the same template + vars with the canonical consultation
// suffix (consultation 2 of 2) — a NEW question hash and ask_id, so the ledger
// and the doctor stay consistent; the cell's failed record remains as history.
//
//   node engine/census/reask_cell.mjs --tranche <t> --ask-id <id> --commit --stamp <ts>
import fs from "node:fs";
import path from "node:path";
import {
  BANNER, WING, RUNS, readJSON, writeJSON, questionHash, depthSuffix, latestAsks,
} from "../lib/ledger.mjs";

const argVal = (k, d) => { const i = process.argv.indexOf(k); return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : d; };
const tranchePath = argVal("--tranche", null);
const askId = argVal("--ask-id", null);
const commit = process.argv.includes("--commit");
const stamp = argVal("--stamp", null);
const consult = Number(argVal("--consultation", 2));
const ofN = Number(argVal("--of", 2));
if (!tranchePath || !askId) { console.error("ERROR: --tranche <file> --ask-id <id> required"); process.exit(1); }

const tranche = readJSON(path.isAbsolute(tranchePath) ? tranchePath : path.join(WING, tranchePath));
const original = tranche.asks.find((a) => a.ask_id === askId);
if (!original) { console.error("ERROR: ask not found: " + askId); process.exit(1); }
const prior = [...latestAsks()].filter((r) => r.cell_id === original.cell_id);
console.log(`cell ${original.cell_id}: ${prior.length} prior ledger record(s), latest status ${prior[prior.length - 1]?.status}`);

// CRITICAL (doctor-caught 2026-10-03): the stored question is the ORIGINAL
// question (base + its own canonical suffix) WITH the new re-ask suffix
// appended — that concatenated text is what the wire carried and its hash is
// ledgered. The doctor's re-render reconstructs the stored question as
// renderTemplate(base) + depthSuffix(a.consultation, a.of) — which equals the
// stored CONCATENATED text only when (consultation, of) describe the FINAL
// (new) suffix. So: keep the concatenation, never strip the original suffix,
// and set the metadata to the new suffix's numbers. The four earlier re-ask
// tranches that broke the privacy scan carried the same concatenated question
// but metadata describing a SUFFIX THAT WAS NOT APPENDED (they re-rendered
// base+orig+new vs the scan's base+origOnly) — repaired in place by the
// repair_reask_metadata.mjs one-shot (2026-10-03).
const question = original.question + depthSuffix(consult, ofN);
const hash = questionHash(original.template_version, original.cell_id, question);
if (question.length > 6000) { console.error("FATAL: suffix-inclusive question > 6000"); process.exit(1); }
const newAskId = `${stamp || "reask"}_01`;
const ask = {
  ...original,
  ask_id: newAskId,
  question, question_sha256: hash, question_chars: question.length,
  kind: "depth", consultation: consult, of: ofN,
  why_now: `re-ask of ${original.cell_id}: the prior attempt failed (${(prior[prior.length - 1]?.error || "unknown").slice(0, 80)}) — the cell must be rated for the dataset to be complete`,
};
if (!commit) { console.log(JSON.stringify({ ask_id: newAskId, cell_id: ask.cell_id, hash: hash.slice(0, 16) + "…", chars: question.length }, null, 1)); process.exit(0); }
const runDir = path.join(RUNS, stamp);
fs.mkdirSync(runDir, { recursive: true });
writeJSON(path.join(runDir, "tranche.json"), {
  version: "tranche/1.0", lane: BANNER, mode: "census-reask-v1",
  created_at_utc: new Date().toISOString(), stamp, cap: 1, asks: [ask],
  census_pilot: { reask_of: askId, original_tranche: tranchePath },
});
console.log("COMMITTED: " + path.join(runDir, "tranche.json") + " (1 ask)");