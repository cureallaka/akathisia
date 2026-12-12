#!/usr/bin/env node
// render-models-table.mjs — emit the manuscript §4 competing-models table from
// runs/scores.json (deterministic Pass F output). Writes runs/MODELS-TABLE.md.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { commitStamp, writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const S = JSON.parse(fs.readFileSync(path.join(ROOT, "runs", "scores.json"), "utf8"));

const models = (S.models || []).slice().sort((a, b) => b.net - a.net);
const lines = [];
lines.push(`# Competing models (deterministic; generated ${commitStamp(ROOT)}; arm: ${S.arm})`);
lines.push("");
lines.push("| model | origin | edges (S/C) | net | net/edge | support | contradict | ungrounded | top profile |");
lines.push("|---|---|---|---|---|---|---|---|---|");
for (const m of models) {
  const tot = m.edge_counts ? m.edge_counts.total : "?";
  const npe = m.edge_counts && m.edge_counts.total ? (m.net / m.edge_counts.total).toFixed(3) : "?";
  const prof = typeof m.profile === "string" ? m.profile.split(",").slice(0, 2).join(", ").trim() : Array.isArray(m.profile) ? m.profile.slice(0, 2).join(", ") : "?";
  lines.push(`| ${m.slug} | ${m.origin} | ${tot} (${m.edge_counts ? m.edge_counts.supports + "/" + m.edge_counts.contradicts : "?"}) | ${m.net} | ${npe} | ${m.support} | ${m.contradict} | ${m.ungrounded} | ${prof} |`);
}
lines.push("");
lines.push("Gate verdicts (constraints, not score components):");
lines.push("");
lines.push("| model | G1 | G2 | G3 | G4 | G5 |");
lines.push("|---|---|---|---|---|---|");
for (const m of models) {
  const g = m.gates || {};
  lines.push(`| ${m.slug} | ${["G1", "G2", "G3", "G4", "G5"].map((x) => g[x] || "?").join(" | ")} |`);
}
lines.push("");
lines.push("Fairness note: raw net is edge-count-sensitive (anchor carries ~3x the edges of the");
lines.push("challengers); net/edge is reported beside it as a secondary lens. The formula is");
lines.push("unchanged — the asymmetry is disclosed, not engineered away.");

writeIfChanged(path.join(ROOT, "runs", "MODELS-TABLE.md"), lines.join("\n"));
console.log(`MODELS-TABLE written for ${models.length} models`);
