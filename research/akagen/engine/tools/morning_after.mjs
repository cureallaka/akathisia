#!/usr/bin/env node
// morning_after.mjs — the post-night pipeline (goal: "run the other two passes
// / rebuilds afterwards"): registry maintenance over ALL runs (auto-discovered),
// chains, compound registry, hypotheses, the citation-existence pass, the graph
// v1.1 rebuild, and the doctor. Each stage logs; failures stop the pipeline.
// Model passes (normalize/consolidate/resolve) cost OpenRouter (~$0.5 total);
// citation pass is free E-utilities; zero OE asks.
//
//   OPENROUTER_API_KEY=... node engine/tools/morning_after.mjs [--skip-cite] [--skip-graph]
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { ENGINE, WING, readJSON, latestAsks, appendAsk } from "../lib/ledger.mjs";
import { extractOne, stageCell } from "../lib/extractor.mjs";

const stages = [
  ["repair failed extractions (answers on disk; no OE ask)", async () => {
    // The runner's extraction ladder can fail on a hung provider call
    // (runNode 300s cap × 3 attempts). The ANSWER is checkpointed before
    // extraction, so a repair re-runs the ladder against the saved file and
    // appends corrective ledger events — the test12 compound-repair pattern.
    // Runs FIRST so repaired claims join the registry pool.
    const ti = process.argv.indexOf("--tranche");
    const tranchePath = ti !== -1 ? process.argv[ti + 1] : null;
    let failed = [];
    if (!tranchePath) { console.log("  repair: no --tranche given — no repair candidates"); return; }
    {
      const t = readJSON(path.resolve(tranchePath));
      const byAsk = new Map(latestAsks().map((r) => [r.ask_id, r]));
      failed = t.asks.filter((a) => (byAsk.get(a.ask_id)?.status === "failed")).map((a) => ({ ...a, rec: byAsk.get(a.ask_id) }));
    }
    console.log(`  repair: ${failed.length} failed extraction(s)`);
    for (const ask of failed) {
      if (!ask.rec || !ask.rec.answer_path) { console.log(`  repair: ${ask.ask_id} has no saved answer (ask never landed) — skip`); continue; }
      const answerAbs = path.join(WING, ask.rec.answer_path);
      if (!fs.existsSync(answerAbs)) { console.log(`  repair: ${ask.ask_id} answer missing — skip`); continue; }
      const runDir = path.dirname(path.resolve(tranchePath));
      const runDirRel = path.relative(WING, runDir).replace(/\\/g, "/");
      const schema = ask.phase === "C" ? "compound" : ask.phase === "L" ? "recognition" : "mechanism";
      const ex = await extractOne({ runDirRel, answerAbs, askId: ask.ask_id, schema, extractModel: "google/gemini-3.8-flash", fallbackModel: "deepseek/deepseek-v4.1-flash" });
      // r2 review #6: the ORIGINAL completed_at is the ask's real completion
      // (asked_at + latency); overwriting it with the repair time corrupted
      // the pacing check's input. The repair timestamp lives in repaired_at.
      const rec = { ...ask.rec, status: ex.ok ? "extracted" : "failed", extraction: { model: ex.model, claims_path: ex.claims_path, parse_ok: ex.ok, claims: ex.claims, error: ex.error || null, repaired_at: new Date().toISOString() } };
      if (!rec.completed_at) rec.completed_at = new Date().toISOString();
      appendAsk(rec);
      console.log(`  repair: ${ask.ask_id} -> ${ex.ok ? ex.claims.length + " claim(s) (" + ex.model + ")" : "STILL FAILED"}`);
      if (ex.ok) {
        try { await stageCell({ runDir, runDirRel, cellId: ask.cell_id, phase: ask.phase, claimsAbsPath: path.join(WING, ex.claims_path), label: ex.label }); } catch (e) { console.log("  repair: stage error " + e.message); }
      }
    }
  }],
  ["normalize (stage 2.5 over each run dir)", async () => {
    const runs = fsRuns();
    for (const r of runs) {
      if (hasFile(r)) { console.log(`  normalize: ${r} already has normalized.json — skip`); continue; }
      if (!(await claimsExist(r))) { console.log(`  normalize: ${r} has no claims dir — skip`); continue; }
      await run(["pipeline/normalize.mjs", "--run", r]);
    }
  }],
  ["consolidate (pooled canonicals)", async () => {
    await run(["engine/tools/build_families.mjs", "--stage", "pool"]);
    await run(["pipeline/consolidate.mjs", "--run", "engine/ledger/families_work"]);
  }],
  ["seed + resolve (family registry maintenance)", async () => {
    await run(["engine/tools/build_families.mjs", "--stage", "seed", "--threshold", "0.30"]);
    await run(["engine/tools/families_resolve.mjs"]);
    await run(["engine/tools/build_families.mjs", "--stage", "build"]);
  }],
  ["chains (rebuild on all runs)", async () => {
    await run(["engine/tools/build_chains.mjs"]);
  }],
  ["compound registry (rebuild on all runs)", async () => {
    await run(["engine/tools/build_compounds.mjs", "--stage", "pool"]);
    await run(["pipeline/normalize.mjs", "--run", "engine/ledger/families_work/compound_pool"]);
    await run(["pipeline/consolidate.mjs", "--run", "engine/ledger/families_work/compound_pool"]);
    await run(["engine/tools/build_compounds.mjs", "--stage", "classes"]);
    await run(["engine/tools/families_merge_pairs.mjs", "--dir", "engine/ledger/families_work/compound_classes", "--threshold", "0.25"]);
    await run(["engine/tools/build_compounds.mjs", "--stage", "build"]);
  }],
  ["hypotheses (re-derive with chains+compounds+grounded)", async () => {
    await run(["engine/tools/build_hypotheses.mjs"]);
  }],
  ["citation pass (PubMed E-utilities, free)", async () => {
    await run(["engine/tools/citation_pass.mjs"]);
    await run(["engine/tools/build_hypotheses.mjs"]);
  }],
  ["graph v1.1 rebuild", async () => {
    await run(["engine/tools/build_graph_v1_1.mjs"]);
  }],
  ["report v2 regeneration (post-maintenance, all records)", async () => {
    // The runner's report.md is written before maintenance — regenerate it
    // from the CURRENT ledger (all tranche records, recomputed statuses) so
    // the first screen never contradicts the morning artifacts (r2 review #3).
    const { writeReport } = await import("../lib/report.mjs");
    const { readJSON, latestAsks } = await import("../lib/ledger.mjs");
    const tranchePath = process.argv[process.argv.indexOf("--tranche") + 1];
    if (!tranchePath) { console.log("  report: no --tranche given — skip"); return; }
    const tranche = readJSON(path.resolve(tranchePath));
    const runDir = path.dirname(path.resolve(tranchePath));
    const ids = new Set(tranche.asks.map((a) => a.ask_id));
    const records = latestAsks().filter((r) => ids.has(r.ask_id) && ["extracted", "failed", "empty"].includes(r.status));
    const out = writeReport(runDir, tranche, records, { dryRun: false });
    console.log(`  report regenerated: ${out} (${records.length}/${tranche.asks.length} records)`);
  }],
  ["doctor (global + per-run)", async () => {
    await run(["engine/check.mjs"]);
    // review #1: the doctor must see each RUN too — run-local pacing, claim
    // hygiene, treatment gates live in checkRun; pipeline fails on exit 1.
    for (const r of fsRuns()) await run(["engine/check.mjs", "--run", r]);
  }],
];

const skip = new Set(process.argv.slice(2).flatMap((a, i, arr) => (a === "--skip-cite" && "citation pass (PubMed E-utilities, free)") || (a === "--skip-graph" && "graph v1.1 rebuild") || []));
function fsRuns() {
  const dir = path.join(WING, "engine", "runs");
  return fs.readdirSync(dir).sort().filter((d) => !d.startsWith("_") && fs.existsSync(path.join(dir, d, "claims"))).map((d) => "engine/runs/" + d);
}
function hasFile(r) { try { fs.accessSync(path.join(WING, r, "normalized.json")); return true; } catch { return false; } }
function claimsExist(r) { try { return fs.readdirSync(path.join(WING, r, "claims")).some((f) => f.endsWith(".json")); } catch { return false; } }
function run(args) {
  return new Promise((resolve, reject) => {
    const p = spawn(process.execPath, args, { cwd: path.join(ENGINE, ".."), windowsHide: true, env: process.env });
    let out = "", err = "";
    p.stdout.on("data", (d) => { out += d; process.stdout.write(d); });
    p.stderr.on("data", (d) => { err += d; process.stderr.write(d); });
    p.on("exit", (code) => (code === 0 ? resolve() : reject(new Error(`stage failed (${args.join(" ")}): exit ${code}\n${err.slice(-600)}`))));
  });
}

(async () => {
  const t0 = Date.now();
  for (const [name, fn] of stages) {
    if (skip.has(name)) { console.log(`== SKIP ${name}`); continue; }
    console.log(`\n== ${name} — ${new Date().toISOString()}`);
    await fn();
  }
  console.log(`\nmorning_after DONE in ${Math.round((Date.now() - t0) / 60000)} min`);
})().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
