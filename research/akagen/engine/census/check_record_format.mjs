#!/usr/bin/env node
// check_record_format.mjs — the census pilot's FORMAT GATE (pre-registered in
// engine/census/pilot_v1.json -> acceptance.format_gate). Validates the
// census-target records extracted from one run's answers:
//
//   node engine/census/check_record_format.mjs --run engine/runs/<ts>
//
// Per record: target_id present and equal to the ask's census gene; all ten
// frozen model slugs present; every model x phenotype cell numeric
// (effect -5..+5, confidence 0..1) — a null cell is tolerated ONLY when the
// model's why line records the abstention; persistence relation/species enums;
// falsifier non-empty; species_system enum; exactly one record per ask.
// Citations are COUNTED, never gated (the wing separates cited from inferred;
// grading comes later, deterministically, in Phase 5).
//
// Offline, deterministic, no network, no model call. Exit 1 on any format
// failure; exit 0 green. This gate is what stands between the template and the
// 13 real pilot cells: the probe must pass it before P4-A is committed.
import fs from "node:fs";
import path from "node:path";
import { WING, readJSON, latestAsks } from "../lib/ledger.mjs";

const CENSUS_DIR = path.join(WING, "engine", "census");
const PHENOTYPES = ["acute", "tardive", "withdrawal", "chronic_persistent"];
const RELATIONS = ["drives", "reverses", "neutral", "underdetermined"];
const SPECIES = ["human", "primate", "rodent", "in-vitro", "in-silico", "not-stated"];

function parseArgs() {
  const o = {};
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) if (a[i] === "--run") o.run = a[++i];
  if (!o.run) { console.error("ERROR: --run <engine/runs/<ts>> required"); process.exit(1); }
  o.runDir = path.isAbsolute(o.run) ? o.run : path.join(WING, o.run);
  if (!fs.existsSync(o.runDir)) { console.error("ERROR: run dir not found: " + o.runDir); process.exit(1); }
  return o;
}

function askGeneByAskId(runDir) {
  const tranchePath = path.join(runDir, "tranche.json");
  const map = new Map();
  if (fs.existsSync(tranchePath)) {
    const t = readJSON(tranchePath);
    for (const a of t.asks || []) map.set(a.ask_id, a);
  }
  return map;
}

function collectRecords(runDir) {
  const cellsRoot = path.join(runDir, "cells");
  const out = [];
  if (!fs.existsSync(cellsRoot)) return out;
  const byAsk = new Map(); // askId -> record; LAST extraction wins (re-extract
  // after an extractor miss supersedes the earlier partial; the earlier file
  // stays on disk as provenance — measured 2026-10-02, step-0 ask 20).
  for (const d of fs.readdirSync(cellsRoot).sort()) {
    const claimsDir = path.join(cellsRoot, d, "claims");
    if (!fs.existsSync(claimsDir)) continue;
    for (const f of fs.readdirSync(claimsDir).sort()) {
      if (!f.endsWith(".json") || f.endsWith(".raw.json")) continue;
      const doc = readJSON(path.join(claimsDir, f));
      const label = String(path.basename(f, ".json"));
      const askId = label.replace(/_(gemini2?|deepseek|cblock2?)$/, "");
      for (const c of doc.claims || []) byAsk.set(askId, { cellDir: d, file: f, doc, claim: c });
    }
  }
  out.push(...byAsk.values());
  return out;
}

function main() {
  const opts = parseArgs();
  const snap = readJSON(path.join(CENSUS_DIR, "models_snapshot.json"));
  const expectedSlugs = snap.models.map((m) => m.slug);
  const askMap = askGeneByAskId(opts.runDir);
  const trancheCellAskCount = new Map();
  {
    const tranchePath = path.join(opts.runDir, "tranche.json");
    if (fs.existsSync(tranchePath)) {
      const tr = readJSON(tranchePath);
      for (const a of tr.asks || []) {
        const gene = String(a.cell_id).split(":")[1]?.split("@")[0];
        if (gene) trancheCellAskCount.set(gene, (trancheCellAskCount.get(gene) || 0) + 1);
      }
    }
  }
  const records = collectRecords(opts.runDir);
  const FAILS = [], OKS = [], NOTES = [];
  const ok = (name, cond, detail = "") => (cond ? OKS : FAILS).push(`${cond ? "ok  " : "FAIL"} ${name}${detail ? " — " + detail : ""}`);

  if (!records.length) { console.error("FAIL no census records found under " + path.join(opts.runDir, "cells")); process.exit(1); }

  const perGene = new Map(); // gene -> {records, cells40: {n, nNull, nullsWithoutWhy}}
  for (const { cellDir, file, claim } of records) {
    // records: LAST extraction per ask wins (re-extract after an extractor
    // miss supersedes the earlier partial; earlier file stays as provenance)
    const label = String(path.basename(file, ".json"));
    const askId = label.replace(/_(gemini2?|deepseek|cblock2?)$/, "");
    const ask = askMap.get(askId);
    const expectedGene = ask ? String(ask.cell_id).split(":")[1].split("@")[0] : null;
    const g = claim.target_id;
    ok(`${cellDir}/${file}: target_id present`, Boolean(g));
    if (expectedGene && g) ok(`${cellDir}: target matches the asked cell (${expectedGene})`, g.toUpperCase() === expectedGene.toUpperCase(), `record ${g}`);
    // Amendment 3: the record's perturbation must be the ask's pre-registered
    // perturbation string, copied exactly through the answer's meta echo — the
    // conditionality guard (v2's missing perturbation line is why this exists).
    if (ask) {
      const askedPert = String(ask.vars?.perturbation ?? "");
      const recPert = String(claim.perturbation ?? "");
      ok(`${g || "?"}: perturbation matches the pre-registered ask perturbation`, recPert === askedPert, `ask "${askedPert}" vs record "${recPert.slice(0, 80)}"`);
    }
    ok(`${g || "?"}: extraction schema census-target`, claim.models != null && typeof claim.models === "object");
    // model slugs are identifiers — compare case-insensitively (measured
    // 2026-10-02: a re-extraction emitted dopamine-error-inverted-U with a
    // capital U; a case-sensitive compare mis-reported it as a missing model,
    // and a case-variant key would double-count in every aggregation).
    const modelByKey = {};
    for (const [k, v] of Object.entries(claim.models || {})) modelByKey[String(k).toLowerCase()] = v;
    const slugs = Object.keys(modelByKey);
    const missing = expectedSlugs.filter((s) => !slugs.includes(s));
    const unexpected = slugs.filter((s) => !expectedSlugs.includes(s));
    ok(`${g || "?"}: all 10 frozen model slugs present (${cellDir}/${file})`, missing.length === 0, missing.length ? "missing: " + missing.join(", ") : "");
    if (unexpected.length) NOTES.push(`NOTE ${g}: unexpected model keys (kept as extracted): ${unexpected.join(", ")}`);
    let nNull = 0, nullNoWhy = 0, nCells = 0, nBad = 0;
    for (const slug of expectedSlugs) {
      const m = modelByKey[slug];
      for (const ph of PHENOTYPES) {
        nCells++;
        const cell = m?.[ph];
        if (cell == null || cell.effect == null || cell.conf == null) {
          nNull++;
          if (!m?.why) nullNoWhy++;
          continue;
        }
        const eOk = Number.isFinite(cell.effect) && cell.effect >= -5 && cell.effect <= 5;
        const cOk = Number.isFinite(cell.conf) && cell.conf >= 0 && cell.conf <= 1;
        if (!eOk || !cOk) nBad++;
      }
    }
    ok(`${g || "?"}: ${nCells} cells numeric (effect -5..+5, conf 0..1)`, nBad === 0, nBad ? `${nBad} out-of-range cell(s)` : "");
    ok(`${g || "?"}: null cells carry an abstention why`, nullNoWhy === 0, `${nNull} null cell(s), ${nullNoWhy} without a model why`);
    const rel = claim.persistence_term?.relation;
    const sp = claim.persistence_term?.species;
    ok(`${g || "?"}: persistence relation enum`, RELATIONS.includes(rel), String(rel));
    ok(`${g || "?"}: persistence species enum`, SPECIES.includes(sp), String(sp));
    ok(`${g || "?"}: falsifier non-empty`, typeof claim.falsifier === "string" && claim.falsifier.trim().length > 0);
    ok(`${g || "?"}: species_system enum`, SPECIES.includes(claim.species_system), String(claim.species_system));
    const nCites = (claim.citations || []).length;
    const nInference = (claim.citations || []).filter((c) => /inference/i.test(String(c.id || ""))).length;
    NOTES.push(`NOTE ${g}: citations as-given ${nCites} (inference-marked ${nInference}); existence-verification happens later, deterministically`);
    const agg = perGene.get(g) || { records: 0, cells40: { n: 0, nNull, nullNoWhy } };
    agg.records++;
    perGene.set(g, agg);
  }

  for (const [g, agg] of perGene) {
    // Expected records per cell come from THE RUN'S OWN TRANCHE (pilot runs
    // planned 1 ask per cell; step 0 registered 6 = 2 repeats x 3 profiles) —
    // a fixed "exactly one" was a pilot-era assumption that mis-failed step 0.
    const expected = trancheCellAskCount.get(g) ?? 1;
    ok(`${g}: ${expected} record(s) per cell in this run (from the tranche)`, agg.records === expected, String(agg.records));
  }

  console.log("== census pilot record-format gate — " + opts.runDir);
  for (const l of OKS) console.log(l);
  for (const l of NOTES) console.log(l);
  for (const l of FAILS) console.log(l);
  console.log(`\n${OKS.length} passed, ${FAILS.length} failed, ${NOTES.length} note(s)`);
  process.exit(FAILS.length ? 1 : 0);
}

try { main(); } catch (e) { console.error("FATAL: " + (e && (e.message || e.stack) || String(e))); process.exit(1); }
