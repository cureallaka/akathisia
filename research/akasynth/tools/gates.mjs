#!/usr/bin/env node
// gates.mjs — phenotype-gate compliance check (the project's known-answer controls).
// Every model must carry gate_assessments for G1..G5 with a verdict and a non-empty
// explanation. A model that quietly ignores a gate is REJECTED here.
// Usage: node tools/gates.mjs [--blind]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { commitStamp, writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BLIND = process.argv.includes("--blind");
const MODELS = BLIND ? path.join(ROOT, "blind", "models") : path.join(ROOT, "models");
const GATES = ["G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10", "G11"];
// Gates carrying epistemic PREDICTED (docs/PHENOTYPE-GATES.md; maintainer box B2 of
// runs/HANDOFF-2026-10-01.md): weight 0, and a FAILED verdict is reported as "flagged", never as a
// rejection — a prediction is not a control. A MISSING assessment is still a rejection: a model
// that quietly ignores a gate is rejected whether the gate is a control or a prediction.
const PREDICTED_GATES = ["G7"];
const VERDICTS = ["pass", "partial", "fail"];
const ORIGINS = ["loonen-stahl-2011", "phase1-blind", "phase2-literature", "phase3-analogical", "phase4-literature", "akapath", "patent", "modern-literature", "adjacent-domain"];

function validate(file, m) {
  const problems = [];
  if (!m.slug || !/^[a-z0-9-]+$/.test(m.slug)) problems.push("missing/bad slug");
  if (!m.label) problems.push("missing label");
  if (!ORIGINS.includes(m.origin)) problems.push(`bad origin "${m.origin}"`);
  if (!m.one_line) problems.push("missing one_line");
  if (!m.weakest_link || typeof m.weakest_link !== "string") problems.push("weakest_link required (weakest-link capping is queryable or it does not exist)");
  if (!Array.isArray(m.edges) || m.edges.length === 0) problems.push("edges[] empty");
  for (const [i, e] of (m.edges || []).entries()) {
    if (!e.claim) problems.push(`edge[${i}]: missing claim`);
    if (!e.evidence_id) problems.push(`edge[${i}]: missing evidence_id (UNGROUNDED edges must still name what they would resolve to)`);
    if (!["OBSERVED", "INFERRED", "SPECULATIVE", "PREDICTED"].includes(e.epistemic)) problems.push(`edge[${i}]: bad epistemic`);
    if (!["supports", "contradicts"].includes(e.relation)) problems.push(`edge[${i}]: relation must be supports|contradicts`);
  }
  const ga = m.gate_assessments || [];
  const byGate = new Map(ga.map((g) => [g.gate, g]));
  for (const g of GATES) {
    const a = byGate.get(g);
    if (!a) { problems.push(`gate ${g}: MISSING assessment (model rejected)`); continue; }
    if (!VERDICTS.includes(a.verdict)) problems.push(`gate ${g}: bad verdict`);
    if (!a.explanation || a.explanation.length < 10) problems.push(`gate ${g}: explanation too short/empty`);
  }
  if (!m.gate_assessments) problems.unshift("gate_assessments[] missing entirely");
  return problems;
}

function main() {
  if (!fs.existsSync(MODELS)) {
    console.log(`GATES[${BLIND ? "blind" : "main"}]: no models directory yet — nothing to check.`);
    return;
  }
  const files = fs.readdirSync(MODELS).filter((f) => f.endsWith(".json"));
  const report = { generated: commitStamp(ROOT), predicted_gates: PREDICTED_GATES, models: [], rejected: [], flagged: [] };
  for (const f of files) {
    let m;
    try {
      m = JSON.parse(fs.readFileSync(path.join(MODELS, f), "utf8"));
    } catch (e) {
      report.rejected.push({ file: f, problems: [`unparseable JSON: ${e.message}`] });
      continue;
    }
    const problems = validate(f, m);
    const entry = {
      slug: m.slug || f,
      origin: m.origin,
      gates: Object.fromEntries(GATES.map((g) => {
        const a = (m.gate_assessments || []).find((x) => x.gate === g);
        return [g, a ? a.verdict : "MISSING"];
      })),
      problems,
    };
    report.models.push(entry);
    if (problems.length) report.rejected.push({ file: f, problems });
    for (const g of PREDICTED_GATES) if (entry.gates[g] === "fail") report.flagged.push({ slug: entry.slug, gate: g });
  }
  const outDir = BLIND ? path.join(ROOT, "blind", "runs") : path.join(ROOT, "runs");
  fs.mkdirSync(outDir, { recursive: true });
  writeIfChanged(path.join(outDir, "gates-report.json"), JSON.stringify(report, null, 2));
  for (const m of report.models) {
    const gs = GATES.map((g) => `${g}:${m.gates[g]}`).join(" ");
    console.log(`${m.problems.length ? "REJECT" : "ok    "} ${m.slug.padEnd(44)} ${gs}`);
  }
  if (report.flagged.length) {
    console.log(`
flagged (PREDICTED gate failed — reported, not a rejection):`);
    for (const f of report.flagged) console.log(`  ${f.slug} ${f.gate}:fail`);
  }
  if (report.rejected.length) {
    console.error(`\nGATES: ${report.rejected.length} model(s) rejected:`);
    for (const r of report.rejected) for (const p of r.problems) console.error(`  ${r.file}: ${p}`);
    process.exit(1);
  }
  console.log(`GATES[${BLIND ? "blind" : "main"}]: all ${report.models.length} model(s) compliant.`);
}
main();
