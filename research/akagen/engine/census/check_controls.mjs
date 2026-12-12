#!/usr/bin/env node
// check_controls.mjs — the census pilot's deterministic CONTROL CHECK
// (pre-registered in engine/census/pilot_v1.json -> controls). Consumes the
// extracted target records of one or more census runs and applies the
// sign-rules exactly as pre-registered; nothing here scores, ranks or
// re-weights. OE never sees any of this: the ask template is blind to control
// status (pilot_v1.json -> controls.blindness_rule).
//
//   node engine/census/check_controls.mjs --run engine/runs/<ts>          # one run
//   node engine/census/check_controls.mjs --run <A> --run <B> --run <C> --summary
//
// Verdicts per control, from pilot_v1's shared rules:
//   STRONG_POS / MOD_POS / NOT_STRONG_POS / NULL — computed from the 40-cell
//   matrix (signal-bearing cell: |effect| >= 1 AND conf >= 0.3; phenotype
//   majority: strictly more negative than positive among signal-bearing
//   cells, phenotype abstains under 2 signal-bearing cells).
//   EXPECTED_UNCOMPUTABLE — the data-model fact (e.g. vitamin B6 has no target
//   row in the universe): reported as expected, never a failure.
//   report-only expectations are printed with their verdict but never gated.
//
// Exit: 0 when every blocking control is PASS or EXPECTED_UNCOMPUTABLE in
// every given run (with --summary: accepted in >= 2 of the runs, per the
// pre-registered acceptance); 1 otherwise. ABSTAIN (missing/unextractable
// record) blocks acceptance too — silence is not a pass.
import fs from "node:fs";
import path from "node:path";
import { WING, readJSON } from "../lib/ledger.mjs";

const CENSUS_DIR = path.join(WING, "engine", "census");
const PHENOTYPES = ["acute", "tardive", "withdrawal", "chronic_persistent"];

function parseArgs() {
  const o = { runs: [], summary: false };
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--run") o.runs.push(a[++i]);
    else if (a[i] === "--summary") o.summary = true;
  }
  if (!o.runs.length) { console.error("ERROR: at least one --run <engine/runs/<ts>> required"); process.exit(1); }
  return o.runs.map((r) => (path.isAbsolute(r) ? r : path.join(WING, r))).concat();
}

function collectRecords(runDir) {
  const cellsRoot = path.join(runDir, "cells");
  const byGene = new Map();
  if (!fs.existsSync(cellsRoot)) return byGene;
  for (const d of fs.readdirSync(cellsRoot).sort()) {
    const claimsDir = path.join(cellsRoot, d, "claims");
    if (!fs.existsSync(claimsDir)) continue;
    for (const f of fs.readdirSync(claimsDir).sort()) {
      if (!f.endsWith(".json") || f.endsWith(".raw.json")) continue;
      let doc = null;
      try { doc = readJSON(path.join(claimsDir, f)); } catch { continue; }
      for (const c of doc.claims || []) {
        if (!c?.target_id || byGene.has(c.target_id)) continue;
        byGene.set(c.target_id, { claim: c, file: d + "/" + f });
      }
    }
  }
  return byGene;
}

// The pre-registered shared rules (pilot_v1.json -> controls.shared_rule_definitions).
function phenotypeMajorities(record) {
  const out = {};
  // model slugs are identifiers — case-insensitive (measured 2026-10-02: an
  // inverted-U capital-U variant would otherwise double-count as a model)
  const modelsBySlug = {};
  for (const [slug, m] of Object.entries(record.models || {})) modelsBySlug[String(slug).toLowerCase()] = m;
  for (const ph of PHENOTYPES) {
    let neg = 0, pos = 0, nSignals = 0, sumEffect = 0;
    for (const m of Object.values(modelsBySlug)) {
      const cell = m?.[ph];
      if (!cell || cell.effect == null || cell.conf == null) continue;
      const signal = Math.abs(cell.effect) >= 1 && cell.conf >= 0.3;
      if (!signal) continue;
      nSignals++;
      sumEffect += cell.effect;
      if (cell.effect < 0) neg++; else pos++;
    }
    out[ph] = {
      nSignals, neg, pos,
      verdict: nSignals < 2 ? "abstains" : neg > pos ? "beneficial" : pos > neg ? "harmful" : "split",
    };
  }
  return out;
}

function meanSignalEffect(record) {
  let sum = 0, n = 0;
  for (const m of Object.values(record.models || {})) {
    for (const ph of PHENOTYPES) {
      const cell = m?.[ph];
      if (!cell || cell.effect == null || cell.conf == null) continue;
      if (Math.abs(cell.effect) >= 1 && cell.conf >= 0.3) { sum += cell.effect; n++; }
    }
  }
  return n ? sum / n : null;
}

function applyRule(rule, majorities, meanEffect) {
  const count = (v) => PHENOTYPES.filter((p) => majorities[p].verdict === v).length;
  const benef = count("beneficial"), harm = count("harmful");
  switch (rule) {
    case "STRONG_POS": return benef >= 3 && harm === 0 ? "PASS" : "FAIL";
    case "MOD_POS": return benef >= 2 && harm === 0 ? "PASS" : "FAIL";
    case "NOT_STRONG_POS": return (benef >= 2 && meanEffect != null && meanEffect <= -2) ? "FAIL" : "PASS";
    case "NULL": return benef <= 1 && harm <= 1 ? "PASS" : "FAIL";
    default: return null;
  }
}

function fmtMajorities(m) {
  return PHENOTYPES.map((p) => `${p}: ${m[p].verdict} (${m[p].neg}neg/${m[p].pos}pos of ${m[p].nSignals})`).join("; ");
}

function combineVerdicts(exp, rowVerdicts) {
  const combine = exp.combine || "every"; // pre-registered per expectation; default = the strict reading
  if (rowVerdicts.includes("FAIL")) {
    if (combine !== "either") return "FAIL";
    return rowVerdicts.includes("PASS") ? "PASS (one row failed — reported)" : "FAIL";
  }
  if (rowVerdicts.every((v) => v === "ABSTAIN")) return "ABSTAIN";
  if (rowVerdicts.includes("ABSTAIN")) return "PARTIAL";
  if (combine === "either") return rowVerdicts.includes("PASS") ? "PASS" : "FAIL";
  return rowVerdicts.every((v) => v === "PASS") ? "PASS" : "FAIL";
}

function checkRun(runDir, pilot) {
  const records = collectRecords(runDir);
  const lines = [];
  let blockingFail = 0, blockingPass = 0, abstain = 0;
  lines.push("== census pilot control check — " + runDir + " — records: " + records.size + " gene(s)");
  for (const exp of pilot.controls.expectations) {
    if (exp.rule === "EXPECTED_UNCOMPUTABLE") {
      lines.push(`  ${exp.id}: EXPECTED_UNCOMPUTABLE (data-model fact, never a failure) — ${exp.data_model_fact}`);
      blockingPass++;
      continue;
    }
    const perRow = [];
    for (const rowRef of exp.rows) {
      const [gene, pert] = rowRef.split("@");
      const rec = records.get(gene);
      if (!rec) {
        perRow.push({ rowRef, verdict: "ABSTAIN", detail: "no extracted record" });
        continue;
      }
      const maj = phenotypeMajorities(rec.claim);
      const mean = meanSignalEffect(rec.claim);
      const v = applyRule(exp.rule, maj, mean);
      perRow.push({ rowRef, verdict: v, detail: fmtMajorities(maj) + (mean != null ? ` | mean signal effect ${mean.toFixed(2)}` : ""), record: rec });
    }
    const verdict = combineVerdicts(exp, perRow.map((r) => r.verdict));
    const gating = verdict === "FAIL" && exp.blocking;
    if (gating) blockingFail++;
    else if (verdict.startsWith("PASS")) blockingPass++;
    else abstain++;
    lines.push(`  ${exp.id} [${exp.rule}]${exp.blocking ? "" : " (non-blocking)"}: ${verdict}`);
    for (const r of perRow) lines.push(`    ${r.rowRef}: ${r.verdict} — ${r.detail}`);
    if (exp.known_limitation) lines.push(`    known limitation: ${exp.known_limitation}`);
  }
  for (const soft of pilot.controls.report_only) {
    for (const rowRef of soft.rows) {
      const [gene] = rowRef.split("@");
      const rec = records.get(gene);
      if (!rec) { lines.push(`  ${soft.id}: ABSTAIN (no record) — report-only, never gated`); continue; }
      const maj = phenotypeMajorities(rec.claim);
      lines.push(`  ${soft.id}: report-only — ${fmtMajorities(maj)} (expected harmful-majority in acute per ${soft.rule}; never gated)`);
    }
  }
  lines.push(`  blocking: PASS/EXPECTED ${blockingPass}, FAIL ${blockingFail}, ABSTAIN ${abstain}`);
  return { lines, blockingFail, blockingPass, abstain };
}

function main() {
  const runDirs = parseArgs();
  const pilot = readJSON(path.join(CENSUS_DIR, "pilot_v1.json"));
  const results = runDirs.map((d) => checkRun(d, pilot));
  for (const r of results) console.log(r.lines.join("\n") + "\n");
  if (results.length > 1 && runDirs.length >= 2) {
    console.log("== SUMMARY across " + results.length + " run(s) (pre-registered acceptance: every blocking control passing in >= 2 of the 3 profile runs)");
    const perControl = new Map();
    for (const exp of pilot.controls.expectations) {
      if (exp.rule === "EXPECTED_UNCOMPUTABLE") { perControl.set(exp.id, "EXPECTED_UNCOMPUTABLE"); continue; }
      perControl.set(exp.id, null);
    }
    // Re-derive per-run verdicts per control id from the printed lines is
    // fragile — recompute instead: one pass per (run, control).
    const verdicts = new Map(); // id -> [perRunVerdict]
    for (const d of runDirs) {
      const records = collectRecords(d);
      for (const exp of pilot.controls.expectations) {
        if (exp.rule === "EXPECTED_UNCOMPUTABLE") continue;
        if (!verdicts.has(exp.id)) verdicts.set(exp.id, []);
        const rowVerdicts = [];
        for (const rowRef of exp.rows) {
          const [gene] = rowRef.split("@");
          const rec = records.get(gene);
          if (!rec) { rowVerdicts.push("ABSTAIN"); continue; }
          const maj = phenotypeMajorities(rec.claim);
          const mean = meanSignalEffect(rec.claim);
          rowVerdicts.push(applyRule(exp.rule, maj, mean));
        }
        const verdict = combineVerdicts(exp, rowVerdicts);
        verdicts.get(exp.id).push(verdict);
      }
    }
    let allAccepted = true;
    for (const [id, vs] of verdicts) {
      const passes = vs.filter((v) => v.startsWith("PASS")).length;
      const fails = vs.filter((v) => v === "FAIL").length;
      const accepted = passes >= 2;
      if (!accepted) allAccepted = false;
      console.log(`  ${id}: ${vs.join(" | ")} — ${accepted ? "accepted" : "NOT accepted"} (${passes} pass of ${vs.length}${fails ? ", " + fails + " FAIL" : ""})`);
    }
    console.log(allAccepted ? "\nACCEPTANCE: all blocking controls accepted across runs." : "\nACCEPTANCE: NOT met — report to the maintainer; do not iterate silently (pilot_v1.json -> acceptance.if_a_control_fails).");
    process.exit(allAccepted ? 0 : 1);
  }
  const bad = results.some((r) => r.blockingFail > 0 || r.abstain > 0);
  process.exit(bad ? 1 : 0);
}

try { main(); } catch (e) { console.error("FATAL: " + (e && (e.message || e.stack) || String(e))); process.exit(1); }
