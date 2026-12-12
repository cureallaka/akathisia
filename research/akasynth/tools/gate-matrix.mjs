#!/usr/bin/env node
// gate-matrix.mjs — deterministic gate-coverage matrix (run 2, Step 6 helper).
// Reads every model's gate_assessments (agent-authored verdicts; gate verdicts are
// constraints and are reported, never added to any score) across the main arm and the
// blind arm and emits runs/GATE-COVERAGE.md: which model explains which gate (pass),
// partially explains it, declares failure, or is silent (missing assessment — rejected
// by gates.mjs before this tool ever sees a compliant tree).
// Usage: node tools/gate-matrix.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { commitStamp, writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const GATES = ["G1", "G2", "G3", "G4", "G5"];
const ARMS = [
  { tag: "main", dir: path.join(ROOT, "models"), label: "main (knowing arm)" },
  { tag: "blind", dir: path.join(ROOT, "blind", "models"), label: "blind (pre-2011 arm)" },
];

const L = [];
L.push(`# Gate-coverage matrix (deterministic; generated ${commitStamp(ROOT)})`);
L.push("");
L.push("Output of `tools/gate-matrix.mjs`. Cells are the models' own gate_assessments verdicts");
L.push("(pass / partial / fail / SILENT for a missing assessment). No score is computed here —");
L.push("gate verdicts are constraints and are reported, never added to net.");
L.push("");
for (const arm of ARMS) {
  if (!fs.existsSync(arm.dir)) continue;
  const files = fs.readdirSync(arm.dir).filter((f) => f.endsWith(".json")).sort();
  const models = files.map((f) => JSON.parse(fs.readFileSync(path.join(arm.dir, f), "utf8")));
  L.push(`## ${arm.label} (${models.length} models)`);
  L.push("");
  L.push(`| model | ${GATES.join(" | ")} | pass/partial/fail |`);
  L.push(`|---|${GATES.map(() => "---").join("|")}|---|`);
  for (const m of models) {
    const v = Object.fromEntries(GATES.map((g) => {
      const a = (m.gate_assessments || []).find((x) => x.gate === g);
      return [g, a ? a.verdict.toUpperCase() : "SILENT"];
    }));
    const p = GATES.filter((g) => v[g] === "PASS").length;
    const pa = GATES.filter((g) => v[g] === "PARTIAL").length;
    const f = GATES.filter((g) => v[g] === "FAIL").length;
    L.push(`| ${m.slug} | ${GATES.map((g) => v[g]).join(" | ")} | ${p}/${pa}/${f} |`);
  }
  L.push("");
  const perGate = Object.fromEntries(GATES.map((g) => [g, {
    pass: models.filter((m) => ((m.gate_assessments || []).find((x) => x.gate === g) || {}).verdict === "pass").length,
    partial: models.filter((m) => ((m.gate_assessments || []).find((x) => x.gate === g) || {}).verdict === "partial").length,
    fail: models.filter((m) => ((m.gate_assessments || []).find((x) => x.gate === g) || {}).verdict === "fail").length,
    silent: models.filter((m) => !(m.gate_assessments || []).find((x) => x.gate === g)).length,
  }]));
  L.push(`Per-gate totals (${arm.label}):`);
  L.push("");
  L.push(`| gate | pass | partial | fail | silent |`);
  L.push(`|---|---|---|---|---|`);
  for (const g of GATES) L.push(`| ${g} | ${perGate[g].pass} | ${perGate[g].partial} | ${perGate[g].fail} | ${perGate[g].silent} |`);
  L.push("");
}
fs.mkdirSync(path.join(ROOT, "runs"), { recursive: true });
writeIfChanged(path.join(ROOT, "runs", "GATE-COVERAGE.md"), L.join("\n"));
console.log(`GATE-COVERAGE written for ${ARMS.filter((a) => fs.existsSync(a.dir)).length} arm(s).`);
