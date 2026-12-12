#!/usr/bin/env node
// persistence-check.mjs — the persistence axis (T3 of runs/HANDOFF-2026-10-01.md).
// Every model in models/ must carry a `persistence` object stating whether the mechanism AS
// WRITTEN predicts the syndrome continues after the agent is withdrawn and cleared, which edges
// in that same record bear the claim, and where that support actually comes from.
//
// This is a judgement, not a score: nothing here is weighted, ranked or summed, and the checker
// enforces only grounding and enum discipline. The grounding rule is docs/EPISTEMICS.md §1 — a
// persistence claim with no carrying edge is UNGROUNDED and participates in nothing.
//
// Usage: node tools/persistence-check.mjs [--blind]
// Writes runs/persistence-report.json (churn-free) and prints counts by role and by provenance.
// Exit 1 if any model fails.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { commitStamp, writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BLIND = process.argv.includes("--blind");
const MODELS = BLIND ? path.join(ROOT, "blind", "models") : path.join(ROOT, "models");

const OUTLAST = ["yes", "no", "underdetermined"];
const ROLES = ["initiation-only", "maintenance-capable", "both", "underdetermined"];
const PROV_FIXED = ["DIRECT_HUMAN_AKATHISIA", "RODENT_ONLY", "NONE"];
const MAX_MECHANISM = 240;

/** PROV_FIXED, or EXTRAPOLATED_FROM:<domain> with a non-empty named domain. */
function provenanceOk(p) {
  if (typeof p !== "string") return false;
  if (PROV_FIXED.includes(p)) return true;
  const m = /^EXTRAPOLATED_FROM:(.+)$/.exec(p);
  return !!m && m[1].trim().length > 0;
}

function validate(m) {
  const problems = [];
  const p = m.persistence;
  if (!p || typeof p !== "object" || Array.isArray(p)) return ["persistence object missing"];

  if (!OUTLAST.includes(p.predicts_outlasting_drug)) problems.push(`predicts_outlasting_drug: "${p.predicts_outlasting_drug}" not in ${OUTLAST.join("|")}`);
  if (!ROLES.includes(p.role)) problems.push(`role: "${p.role}" not in ${ROLES.join("|")}`);
  if (!provenanceOk(p.provenance)) problems.push(`provenance: "${p.provenance}" must be DIRECT_HUMAN_AKATHISIA | EXTRAPOLATED_FROM:<domain> | RODENT_ONLY | NONE`);
  if (!p.falsifier || typeof p.falsifier !== "string" || p.falsifier.trim().length < 10) problems.push("falsifier missing or too short");

  if (!("mechanism_of_maintenance" in p)) problems.push("mechanism_of_maintenance missing (use null when predicts_outlasting_drug is \"no\")");
  else if (p.mechanism_of_maintenance !== null) {
    if (typeof p.mechanism_of_maintenance !== "string") problems.push("mechanism_of_maintenance must be a string or null");
    else if (p.mechanism_of_maintenance.length > MAX_MECHANISM) problems.push(`mechanism_of_maintenance is ${p.mechanism_of_maintenance.length} chars (max ${MAX_MECHANISM})`);
  }

  if (!Array.isArray(p.carrying_edges)) problems.push("carrying_edges must be an array");
  else {
    const own = new Set((m.edges || []).map((e) => e.evidence_id));
    for (const id of p.carrying_edges) if (!own.has(id)) problems.push(`carrying_edges: ${id} is not an evidence_id of any edge in this record`);
  }

  // The grounding rule, and the one consistency rule the brief fixes.
  if (p.predicts_outlasting_drug === "yes") {
    if (!Array.isArray(p.carrying_edges) || p.carrying_edges.length === 0) problems.push("predicts_outlasting_drug \"yes\" with no carrying_edges: UNGROUNDED, participates in nothing");
    if (p.provenance === "NONE") problems.push("predicts_outlasting_drug \"yes\" with provenance NONE: UNGROUNDED, participates in nothing");
  }
  if (p.predicts_outlasting_drug === "no" && p.mechanism_of_maintenance !== null) problems.push("mechanism_of_maintenance must be null when predicts_outlasting_drug is \"no\"");

  return problems;
}

function main() {
  if (!fs.existsSync(MODELS)) {
    console.log(`PERSISTENCE[${BLIND ? "blind" : "main"}]: no models directory — nothing to check.`);
    return;
  }
  const files = fs.readdirSync(MODELS).filter((f) => f.endsWith(".json")).sort();
  const report = { generated: commitStamp(ROOT), arm: BLIND ? "blind" : "main", models: [], failed: [], by_role: {}, by_provenance: {}, by_outlasting: {} };

  for (const f of files) {
    let m;
    try { m = JSON.parse(fs.readFileSync(path.join(MODELS, f), "utf8")); }
    catch (e) { report.failed.push({ file: f, problems: [`unparseable JSON: ${e.message}`] }); continue; }
    const problems = validate(m);
    const p = m.persistence || {};
    report.models.push({
      slug: m.slug || f,
      origin: m.origin,
      predicts_outlasting_drug: p.predicts_outlasting_drug ?? null,
      role: p.role ?? null,
      provenance: p.provenance ?? null,
      carrying_edges: p.carrying_edges ?? [],
      problems,
    });
    if (problems.length) report.failed.push({ file: f, problems });
    const bump = (o, k) => { if (k != null) o[k] = (o[k] || 0) + 1; };
    bump(report.by_role, p.role);
    bump(report.by_provenance, p.provenance);
    bump(report.by_outlasting, p.predicts_outlasting_drug);
  }

  const outDir = BLIND ? path.join(ROOT, "blind", "runs") : path.join(ROOT, "runs");
  fs.mkdirSync(outDir, { recursive: true });
  writeIfChanged(path.join(outDir, "persistence-report.json"), JSON.stringify(report, null, 2));

  for (const r of report.models) {
    const tag = r.problems.length ? "FAIL" : "ok  ";
    console.log(`${tag}   ${r.slug.padEnd(44)} outlasts:${String(r.predicts_outlasting_drug).padEnd(15)} role:${String(r.role).padEnd(20)} ${r.provenance}`);
    for (const p of r.problems) console.log(`         - ${p}`);
  }
  const fmt = (o) => Object.keys(o).sort().map((k) => `${k} ${o[k]}`).join(", ") || "(none)";
  console.log(`by role: ${fmt(report.by_role)}`);
  console.log(`by provenance: ${fmt(report.by_provenance)}`);
  console.log(`by predicts_outlasting_drug: ${fmt(report.by_outlasting)}`);
  console.log(`PERSISTENCE[${report.arm}]: ${report.models.length} model(s), ${report.failed.length} failure(s).`);
  if (report.failed.length) process.exit(1);
}

main();
