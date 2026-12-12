#!/usr/bin/env node
// sweep_r2_recovery.mjs — TWO PHASES, no questions:
//   PHASE A: re-extract the 80 answers already on disk (zero new OE asks).
//   PHASE B: fire a fresh runner on the 92 cells needing new OE asks (24x).
//   PHASE C: after both, re-stage all cells + run the post-r2 doctor.
// The recovery plan is read from engine/census/r2_recovery_plan.json (built
// from the ledger + answer files). Crash-safe: each phase skips what's done.
// ASCII only (5.1 executor).
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { WING, readJSON, writeJSON } from "../lib/ledger.mjs";

const plan = readJSON(path.join(WING, "engine", "census", "r2_recovery_plan.json"));
const RUN_DIR = path.join(WING, "engine", "runs", "2026-10-02_census_sweep_r2");
const LOG = path.join(WING, "engine", "census", "sweep_r2_recovery.log");
const log = (msg) => { try { fs.appendFileSync(LOG, JSON.stringify({ at: new Date().toISOString(), msg }) + "\n"); } catch {} console.log(msg); };

// PHASE A: re-extract from saved answers
log("PHASE A: re-extracting " + plan.extraction_recoverable.length + " answer(s) from disk");
for (const item of plan.extraction_recoverable) {
  const answerPath = path.join(WING, "engine", "runs", "2026-10-02_census_sweep_r2", "answers", item.id + ".md");
  if (!fs.existsSync(answerPath)) { log("A: answer missing for " + item.id + " — skipped"); continue; }
  const label = item.id + "_recover";
  log("A: re-extracting " + label);
  const ok = await new Promise((resolve) => {
    const p = spawn(process.execPath, ["pipeline/extract.mjs", "--run", "engine/runs/2026-10-02_census_sweep_r2", "--in", "engine/runs/2026-10-02_census_sweep_r2/answers/" + item.id + ".md", "--schema", "census-target", "--model", "google/gemini-3.8-flash", "--label", label], { cwd: WING, windowsHide: true });
    let err = "";
    p.stderr.on("data", (d) => (err += d));
    p.on("exit", (code) => resolve(code === 0));
    setTimeout(() => { try { p.kill(); } catch {}; resolve(false); }, 300000);
  });
  if (ok) {
    // stage into the cell
    const claimsPath = path.join(WING, "engine", "runs", "2026-10-02_census_sweep_r2", "claims", label + ".json");
    const doc = JSON.parse(fs.readFileSync(claimsPath, "utf8"));
    const c = doc.claims[0];
    if (c && c.target_id) {
      const gene = c.target_id.toUpperCase();
      const pert = String(c.perturbation || "?").split(/[\s(]/)[0].toLowerCase();
      const cdir = path.join(RUN_DIR, "cells", "T_" + gene + "_" + pert);
      fs.mkdirSync(path.join(cdir, "claims"), { recursive: true });
      fs.copyFileSync(claimsPath, path.join(cdir, "claims", label + ".json"));
      // rebuild target_record (last-wins)
      const seen = new Map();
      for (const f of fs.readdirSync(path.join(cdir, "claims")).sort()) {
        const dd = JSON.parse(fs.readFileSync(path.join(cdir, "claims", f), "utf8"));
        for (const cc of dd.claims || []) seen.set(String(cc.target_id).toLowerCase().replace(/[^a-z0-9]+/g, " ").trim(), cc);
      }
      fs.writeFileSync(path.join(cdir, "target_record.json"), JSON.stringify({ version: "census_target_record/1.0", lane: "HYPOTHESIS WING", records: [...seen.values()] }, null, 1));
    }
  } else { log("A: extraction FAILED for " + item.id); }
}
log("PHASE A complete");

// PHASE B: fresh-ask runner on the remaining cells (24x, no meter)
if (plan.needs_fresh_ask.length > 0) {
  log("PHASE B: firing fresh-ask runner for " + plan.needs_fresh_ask.length + " cell(s) at 24x");
  // write a mini-tranche with ONLY the fresh-need asks
  const full = readJSON(path.join(WING, "engine", "runs", "2026-10-02_census_sweep_r2", "tranche.json"));
  const freshIds = new Set(plan.needs_fresh_ask.map((x) => x.id));
  const mini = { ...full, asks: full.asks.filter((a) => freshIds.has(a.ask_id)), cap: plan.needs_fresh_ask.length };
  writeJSON(path.join(RUN_DIR, "recovery_tranche.json"), mini);
  log("B: recovery_tranche.json written (" + mini.asks.length + " asks)");
  const ok = await new Promise((resolve) => {
    const p = spawn(process.execPath, ["engine/run.mjs", "--tranche", "engine/runs/2026-10-02_census_sweep_r2/recovery_tranche.json", "--pace", "75", "--concurrency", "24", "--cap", String(mini.asks.length)], { cwd: WING, windowsHide: true, env: { ...process.env, AKAGEN_OE_MCP_SERVER: "<home>\\akathisia\\openevidence-mcp\\dist\\server.js", OPENROUTER_API_KEY: process.env.OPENROUTER_API_KEY || require("child_process").execSync("powershell -Command \"[Environment]::GetEnvironmentVariable('OPENROUTER_API_KEY','User')\"", { encoding: "utf8" }).trim() } });
    let err = "";
    p.stderr.on("data", (d) => (err += d));
    p.on("exit", (code) => resolve(code === 0));
    setTimeout(() => { try { p.kill(); } catch {}; resolve(false); }, 7200000); // 2 h
  });
  log("B: fresh-ask runner exit " + (ok ? "0" : "non-zero"));
} else log("B: no fresh asks needed");
log("PHASE B complete");

// PHASE C: doctor
log("PHASE C: post-r2 doctor");
const ok = await new Promise((resolve) => {
  const p = spawn(process.execPath, ["engine/check.mjs", "--run", "engine/runs/2026-10-02_census_sweep_r2"], { cwd: WING, windowsHide: true });
  let out = "";
  p.stdout.on("data", (d) => (out += d));
  p.on("exit", (code) => { log("C: doctor exit " + code + (code === 0 ? " GREEN" : " NOT GREEN")); resolve(code === 0); });
  setTimeout(() => { try { p.kill(); } catch {}; resolve(false); }, 600000);
});
log("RECOVERY " + (ok ? "COMPLETE" : "ENDED WITH FAILURES — state left for review"));
process.exit(ok ? 0 : 1);