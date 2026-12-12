#!/usr/bin/env node
// predictions-check.mjs — T2 of the 2026-09-23 handoff. Validates runs/predictions.json
// against the markdown ledger runs/PREDICTIONS.md and the model directories:
//   1. every survivor/anchor/conflict slug resolves in models/, blind/models/ or
//      blind/models-pruned/ (read-only for the knowing session);
//   2. every prediction_code referenced by a conflict exists in the JSON's own prediction set;
//   3. every conflict has two sides with >= 1 model each;
//   4. survivor and anchor predictions are verbatim transcriptions of the markdown bullets;
//   5. the block between <!-- CONFLICTS:BEGIN --> / <!-- CONFLICTS:END --> matches the table
//      rendered from this JSON, with the "Literature (2026-09-23)" column filled from T1.
// --write regenerates the marked block from runs/predictions.json; without it, check only.
// Exit 0 iff all checks pass. Running --write twice yields an identical file.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const MD = path.join(ROOT, "runs", "PREDICTIONS.md");
const JSON_PATH = path.join(ROOT, "runs", "predictions.json");
const CONFLICT_CHECK = path.join(ROOT, "runs", "CONFLICT-LITERATURE-CHECK-2026-09-23.json");
const MODEL_DIRS = ["models", "blind/models", "blind/models-pruned"];
const BEGIN = "<!-- CONFLICTS:BEGIN -->";
const END = "<!-- CONFLICTS:END -->";

const write = process.argv.includes("--write");
const norm = (s) => String(s).replace(/\s+/g, " ").trim();

const md = fs.readFileSync(MD, "utf8");
const data = JSON.parse(fs.readFileSync(JSON_PATH, "utf8"));
const checkData = JSON.parse(fs.readFileSync(CONFLICT_CHECK, "utf8"));

// --- slug universe ---
const slugs = new Set();
for (const dir of MODEL_DIRS) {
  const p = path.join(ROOT, dir);
  if (!fs.existsSync(p)) continue;
  for (const f of fs.readdirSync(p).filter((f) => f.endsWith(".json"))) {
    try {
      const m = JSON.parse(fs.readFileSync(path.join(p, f), "utf8"));
      if (m.slug) slugs.add(m.slug);
    } catch { /* non-model file */ }
  }
}

const problems = [];
const anchorSlugFrom = (text) => (/^## Anchor — ([a-z0-9-]+) \(/m.exec(text) || [])[1];

// --- parse markdown bullets per section ---
function parseMarkdownLedger(text) {
  const bySlug = {};
  let current = null;
  for (const line of text.split("\n")) {
    const surv = /^## (\d+)\. ([a-z0-9-]+) —/.exec(line);
    const anchor = /^## Anchor — ([a-z0-9-]+) \(/.exec(line);
    if (surv) current = surv[2];
    else if (anchor) current = anchor[1];
    if (current) (bySlug[current] ??= []).push(line);
  }
  return bySlug;
}
const bySlug = parseMarkdownLedger(md);

// --- 1+4: survivors and anchor verbatim vs markdown ---
for (const s of data.survivors) {
  if (!slugs.has(s.slug)) problems.push(`survivor slug not found in model dirs: ${s.slug}`);
  if (s.arm !== "blind") problems.push(`survivor ${s.slug}: arm "${s.arm}" != "blind"`);
  const lines = bySlug[s.slug] ?? [];
  if (!lines.length) problems.push(`no markdown section found for survivor ${s.slug}`);
  for (const p of s.predictions) {
    const bullet = lines.find((l) => l.includes(`**${p.code} (${p.modality}).**`));
    if (!bullet) { problems.push(`${s.slug}/${p.code}: markdown bullet not found`); continue; }
    const expected = `- **${p.code} (${p.modality}).** ${p.statement}${p.falsifier ? ` Falsifier${p.falsifier_connector ?? ":"} ${p.falsifier}` : ""}`;
    if (norm(bullet) !== norm(expected)) {
      problems.push(`${s.slug}/${p.code}: transcription drift vs markdown`);
      problems.push(`  md:   ${norm(bullet).slice(0, 140)}`);
      problems.push(`  json: ${norm(expected).slice(0, 140)}`);
    }
  }
}
// anchor
if (!data.anchor?.slug || !slugs.has(data.anchor.slug)) problems.push(`anchor slug not found in model dirs: ${data.anchor?.slug}`);
if (anchorSlugFrom(md) !== data.anchor?.slug) problems.push("anchor slug mismatch vs markdown Anchor heading");
const anchorLines = bySlug[data.anchor?.slug] ?? [];
for (const p of data.anchor?.predictions ?? []) {
  const bullet = anchorLines.find((l) => l.includes(`**${p.code} (${p.modality}).**`));
  if (!bullet) { problems.push(`${p.code}: markdown bullet not found in anchor section`); continue; }
  if (p.falsifier != null) problems.push(`${p.code}: anchor predictions carry no falsifier in the ledger`);
  const expected = `- **${p.code} (${p.modality}).** ${p.statement}`;
  if (norm(bullet) !== norm(expected)) {
    problems.push(`${p.code}: anchor transcription drift`);
    problems.push(`  md:   ${norm(bullet).slice(0, 140)}`);
    problems.push(`  json: ${norm(expected).slice(0, 140)}`);
  }
}

// --- conflicts: codes, sides, verdict consistency ---
const allCodes = new Set(data.survivors.flatMap((s) => s.predictions.map((p) => p.code)));
for (const p of data.anchor?.predictions ?? []) allCodes.add(p.code);
const verdictByConflict = Object.fromEntries((checkData.conflicts ?? []).map((c) => [c.id, c.verdict]));
for (const c of data.conflicts) {
  for (const code of c.prediction_codes ?? []) {
    if (!allCodes.has(code)) problems.push(`${c.id}: prediction code ${code} not found in predictions`);
  }
  for (const side of ["side_a", "side_b"]) {
    if (!Array.isArray(c[side].models) || c[side].models.length < 1) {
      problems.push(`${c.id}: ${side} has no model`);
    }
    for (const slug of c[side].models ?? []) {
      if (!slugs.has(slug)) problems.push(`${c.id}/${side}: unknown model slug ${slug}`);
    }
  }
  if (verdictByConflict[c.id] !== c.literature_verdict) {
    problems.push(`${c.id}: literature_verdict ${c.literature_verdict} != T1 verdict ${verdictByConflict[c.id]}`);
  }
}

// --- conflicts table rendering ---
function renderTable(d) {
  const L = [];
  L.push("| # | Manipulation | Model A predicts | Model B predicts | Decisive between | Literature (2026-09-23) |");
  L.push("|---|---|---|---|---|---|");
  for (const c of d.conflicts) {
    L.push(`| ${c.id} | ${c.manipulation} | ${c.side_a.predicts} | ${c.side_b.predicts} | ${c.decisive_between} | ${c.literature_verdict} |`);
  }
  return L.join("\n");
}

const beginIdx = md.indexOf(BEGIN);
const endIdx = md.indexOf(END);
if (beginIdx === -1 || endIdx === -1) {
  problems.push(`PREDICTIONS.md lacks ${BEGIN}/${END} markers around the conflicts table`);
} else if (!write) {
  const block = md.slice(beginIdx + BEGIN.length, endIdx).replace(/^\n+/, "").replace(/\n+$/, "");
  if (block !== renderTable(data)) {
    problems.push("conflicts table block does not match the rendering from predictions.json (run --write)");
  }
} else {
  const next = md.slice(0, beginIdx + BEGIN.length) + "\n" + renderTable(data) + "\n" + md.slice(endIdx);
  fs.writeFileSync(MD, next);
  console.log("PREDICTIONS.md conflicts table regenerated from predictions.json");
}

// summary
console.log(`slugs resolved: ${slugs.size} across ${MODEL_DIRS.join(", ")}`);
console.log(`survivors: ${data.survivors.length} (predictions ${data.survivors.reduce((a, s) => a + s.predictions.length, 0)})`);
console.log(`conflicts: ${data.conflicts.length}, anchor predictions: ${data.anchor?.predictions?.length ?? 0}`);
if (problems.length) {
  console.log("\nPROBLEMS:");
  for (const p of problems) console.log(`- ${p}`);
  console.log("PREDICTIONS-CHECK: FAIL");
  process.exit(1);
}
console.log("PREDICTIONS-CHECK: OK");
