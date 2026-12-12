#!/usr/bin/env node
// report.mjs — aggregate runs/ artifacts into a single console + file summary.
// Reads runs/scores.json, runs/gates-report.json (and blind equivalents), experiments/.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { commitStamp, writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = (p, d) => (fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : d);

const main = {
  scores: read(path.join(ROOT, "runs", "scores.json"), null),
  gates: read(path.join(ROOT, "runs", "gates-report.json"), null),
};
const blind = {
  scores: read(path.join(ROOT, "blind", "runs", "scores.json"), null),
  gates: read(path.join(ROOT, "blind", "runs", "gates-report.json"), null),
};
const experiments = fs.existsSync(path.join(ROOT, "experiments"))
  ? fs.readdirSync(path.join(ROOT, "experiments")).filter((f) => f.endsWith(".json")).map((f) =>
      JSON.parse(fs.readFileSync(path.join(ROOT, "experiments", f), "utf8")))
  : [];

const lines = [];
lines.push(`# akasynth run report — ${commitStamp(ROOT)}`);
lines.push("");
for (const [name, arm] of [["MAIN", main], ["BLIND (pre-2011)", blind]]) {
  lines.push(`## ${name} arm`);
  if (!arm.scores) { lines.push("no scores yet"); continue; }
  lines.push("");
  lines.push("| model | origin | net | ungrounded | violations | gates |");
  lines.push("|---|---|---|---|---|---|");
  for (const m of arm.scores.models) {
    const g = Object.entries(m.gates || {}).map(([k, v]) => `${k}:${v}`).join(" ");
    lines.push(`| ${m.slug} | ${m.origin} | ${m.net} | ${m.ungrounded} | ${m.blind_violations ?? 0} | ${g} |`);
  }
  lines.push("");
}
lines.push(`## Experiments (${experiments.length})`);
for (const e of experiments) {
  lines.push(`- **${e.slug}** (${e.targets ? e.targets.join(" vs ") : "?"}): ${e.one_line || e.observation || ""}`);
}
const out = lines.join("\n");
console.log(out);
writeIfChanged(path.join(ROOT, "runs", "REPORT.md"), out);
