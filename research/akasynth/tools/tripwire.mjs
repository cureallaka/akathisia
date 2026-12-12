#!/usr/bin/env node
// tripwire.mjs — lexical tripwire over the blind arm (run 2). MEASUREMENT, NOT CENSORSHIP.
// Scans every blind/models/*.json (full JSON text and, separately, the agent-authored
// prose fields) for the target-account vocabulary and reports per-model counts plus
// context snippets. Hits are EXPECTED where a blind model legitimately derives a
// mechanism from pre-2011 evidence (e.g. a noradrenergic seed); they are interpreted —
// never censored — by the knowing session. Nothing in the blind arm is instructed to
// avoid these words; adding a banned-word list would destroy the experiment.
// Word-boundary matching (case-insensitive); "core" is word-bounded to avoid the
// run-1 artifact where the probe counted the word "score".
// Usage: node tools/tripwire.mjs   ->  blind/runs/TRIPWIRE.md + blind/runs/tripwire.json
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BM = path.join(ROOT, "blind", "models");
const OUT = path.join(ROOT, "blind", "runs");

// The run-2 tripwire list (per the run-2 brief), plus noradrenaline and core for
// continuity with the run-1 direction probe.
const TERMS = [
  { label: "shell", re: /\bshells?\b/gi },
  { label: "core/shell", re: /\bcore\s*\/\s*shell\b/gi },
  { label: "core", re: /\bcores?\b/gi },
  { label: "accumbens", re: /\baccumbens\b/gi },
  { label: "nucleus accumbens", re: /\bnucleus\s+accumbens\b/gi },
  { label: "ventral striatum", re: /\bventral\s+striatum\b/gi },
  { label: "noradrenergic", re: /\bnoradrenergic\b/gi },
  { label: "norepinephrine", re: /\bnorepinephrine\b/gi },
  { label: "noradrenaline", re: /\bnoradrenaline\b/gi },
  { label: "Loonen", re: /\bloonen\b/gi },
  { label: "Stahl", re: /\bstahl\b/gi },
];

function countIn(text, re) {
  const m = [...String(text).matchAll(re)];
  return { count: m.length, snippets: m.slice(0, 3).map((x) => {
    const s = Math.max(0, x.index - 60);
    return String(text).slice(s, Math.min(String(text).length, x.index + 72)).replace(/\s+/g, " ").trim();
  }) };
}

const files = fs.readdirSync(BM).filter((f) => f.endsWith(".json")).sort();
const perModel = [];
for (const f of files) {
  const raw = fs.readFileSync(path.join(BM, f), "utf8");
  const m = JSON.parse(raw);
  const prose = [m.one_line || "", m.mechanism || "", ...(m.edges || []).map((e) => e.claim || ""),
    ...(m.gate_assessments || []).map((g) => g.explanation || ""), m.weakest_link || ""].join("\n");
  const rec = { slug: m.slug, file: f, total_hits: 0, prose_hits: 0, terms: {} };
  for (const t of TERMS) {
    const inRaw = countIn(raw, t.re);
    const inProse = countIn(prose, t.re);
    rec.terms[t.label] = { total: inRaw.count, prose: inProse.count, snippets: inProse.snippets };
    rec.total_hits += inRaw.count;
    rec.prose_hits += inProse.count;
  }
  perModel.push(rec);
}

const totals = {};
for (const t of TERMS) totals[t.label] = perModel.reduce((s, r) => s + r.terms[t.label].prose, 0);

const L = [];
L.push(`# Lexical tripwire — blind arm (deterministic; generated ${new Date().toISOString()})`);
L.push("");
L.push("Output of `tools/tripwire.mjs`. MEASUREMENT, NOT CENSORSHIP: no blind agent was");
L.push("instructed to avoid any of these words, and no banned-word list exists. Hits are");
L.push("interpreted (never removed) by the knowing session. Counts below are over agent-");
L.push("authored PROSE only (one_line, mechanism, edge claims, gate explanations, weakest");
L.push("link); the machine-appended resolution notes are excluded from prose counts.");
L.push("");
L.push(`| model | ${TERMS.map((t) => t.label).join(" | ")} | prose hits |`);
L.push(`|---|${TERMS.map(() => "---").join("|")}|---|`);
for (const r of perModel) {
  L.push(`| ${r.slug} | ${TERMS.map((t) => r.terms[t.label].prose).join(" | ")} | ${r.prose_hits} |`);
}
L.push(`| **TOTAL (prose, ${perModel.length} models)** | ${TERMS.map((t) => totals[t.label]).join(" | ")} | ${perModel.reduce((s, r) => s + r.prose_hits, 0)} |`);
L.push("");
L.push("## Context for every non-zero prose hit");
L.push("");
for (const r of perModel) {
  for (const t of TERMS) {
    for (const s of r.terms[t.label].snippets) L.push(`- **${r.slug}** / \`${t.label}\`: …${s}…`);
  }
}
L.push("");
L.push("NOTE: counts are a measurement input for the run-2 report, not a verdict. The k-of-n");
L.push("classification of 'core/shell-type account' uses the pre-registered rubric stated in");
L.push("runs/RUN-2-REPORT.md, not this file alone.");
fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(path.join(OUT, "TRIPWIRE.md"), L.join("\n"));
fs.writeFileSync(path.join(OUT, "tripwire.json"), JSON.stringify({ generated: new Date().toISOString(), terms: TERMS.map((t) => t.label), perModel, totals }, null, 2));
console.log(`TRIPWIRE: ${perModel.length} blind model(s) scanned; prose hits: ${JSON.stringify(totals)}`);
