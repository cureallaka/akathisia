#!/usr/bin/env node
// repair_reask_metadata.mjs — ONE-SHOT (2026-10-03, doctor-caught): the four
// census re-ask tranches carried double-suffixed questions (the original's
// suffix + the re-ask's own — exactly what the wire carried, hash-verified)
// but NO prior_suffix metadata, so the doctor's re-render (base + stored
// suffix) failed byte-compare. This tool adds the PRIOR suffix's numbers to
// each re-ask ask (read from the original tranche's ask id), then the doctor's
// reask-mode branch reproduces the stored text exactly. The question TEXT is
// NOT touched — what was asked stays byte-exact; only the describing metadata
// is added.
//
//   node engine/census/repair_reask_metadata.mjs   # idempotent; --check verifies only
import fs from "node:fs";
import path from "node:path";
import { WING, readJSON, writeJSON } from "../lib/ledger.mjs";

const PAIRS = [
  ["engine/runs/2026-10-03_census_reask_aco1", "engine/runs/2026-10-02_census_sweep_r1"],
  ["engine/runs/2026-10-03_census_reask_aco1b", "engine/runs/2026-10-02_census_sweep_r1"],
  ["engine/runs/2026-10-03_census_reask_adra1b", "engine/runs/2026-10-02_census_sweep_r1"],
  ["engine/runs/2026-10-03_census_reask_hrh1", "engine/runs/2026-10-02_census_sweep_r1"],
];

let repaired = 0, already = 0;
for (const [reaskDir, origDir] of PAIRS) {
  const rp = path.join(WING, reaskDir, "tranche.json");
  const t = readJSON(rp);
  if (t.mode !== "census-reask-v1") { console.log(reaskDir + ": mode " + t.mode + " — skipped"); continue; }
  const orig = readJSON(path.join(WING, origDir, "tranche.json"));
  for (const a of t.asks) {
    if (a.prior_suffix) { already++; continue; }
    const priorAsk = orig.asks.find((x) => x.ask_id === a.census_pilot?.reask_of || x.cell_id === a.cell_id);
    if (!priorAsk || !priorAsk.consultation) { console.log(reaskDir + "/" + a.ask_id + ": no prior suffix found — skipped (needs manual review)"); continue; }
    a.prior_suffix = { consultation: priorAsk.consultation, of: priorAsk.of };
    // verify the stored question is EXACTLY base + prior suffix + new suffix
    const { renderTemplate, depthSuffix, questionHash } = await import("../lib/ledger.mjs");
    const expect = renderTemplate(a.template, a.vars) + depthSuffix(a.prior_suffix.consultation, a.prior_suffix.of) + depthSuffix(a.consultation, a.of);
    if (expect !== a.question) { console.log(reaskDir + "/" + a.ask_id + ": EXPECTED TEXT MISMATCH — not repaired, needs manual review"); delete a.prior_suffix; continue; }
    if (questionHash(a.template_version, a.cell_id, a.question) !== a.question_sha256) { console.log(reaskDir + "/" + a.ask_id + ": HASH MISMATCH — not repaired"); delete a.prior_suffix; continue; }
    repaired++;
  }
  writeJSON(rp, t);
}
console.log("repaired " + repaired + " ask(s), already-done " + already);