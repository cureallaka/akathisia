#!/usr/bin/env node
// registry-check.mjs — deterministic checker for post-manuscript registrations under registry/
// (T2 of runs/HANDOFF-2026-09-25.md). For every registry/experiments/*.json:
//   1. the experiments/*.json shape is present, plus `registered` and `provenance`;
//   2. every provenance entry's value (or its `match` string) is a whitespace-normalised
//      substring of the cited source file's line range — the record copies text, never writes it;
//   3. every string field has a provenance entry, except the listed label/metadata keys;
//   4. every target is a known model slug (models/, blind/models/, or a runs/predictions.json
//      survivor) — read-only listing, nothing under blind/ is written;
//   5. registry records stay out of experiments/ (the manuscript's experiment count is unchanged).
// Exits non-zero on any failure.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const DIR = path.join(ROOT, "registry", "experiments");
const SHAPE = ["slug", "one_line", "targets", "observation", "prior_evidence", "why_most_worth_running", "feasibility", "origin", "created", "registered", "provenance"];
const LABELS = new Set(["slug", "origin", "created", "registered", "notes", "arms/*/arm", "predictions/*/code", "conflict/id"]);
const norm = (s) => String(s).replace(/\s+/g, " ").trim();

const slugs = new Set([
  ...fs.readdirSync(path.join(ROOT, "models")).filter((f) => f.endsWith(".json")).map((f) => f.slice(0, -5)),
  ...fs.readdirSync(path.join(ROOT, "blind", "models")).filter((f) => f.endsWith(".json")).map((f) => f.slice(0, -5)),
  ...JSON.parse(fs.readFileSync(path.join(ROOT, "runs", "predictions.json"), "utf8")).survivors.map((s) => s.slug),
]);
const fileLines = {};
const src = (f) => (fileLines[f] ??= fs.readFileSync(path.join(ROOT, f), "utf8").split("\n"));

function leaves(o, p = "") {
  if (typeof o === "string") return [[p, o]];
  if (Array.isArray(o)) return o.flatMap((x, i) => leaves(x, p ? `${p}/${i}` : `${i}`));
  if (o && typeof o === "object") return Object.entries(o).flatMap(([k, v]) => (k === "provenance" ? [] : leaves(v, p ? `${p}/${k}` : k)));
  return [];
}
const get = (o, p) => p.split("/").reduce((x, k) => (x == null ? undefined : x[k]), o);
const isLabel = (p) => LABELS.has(p) || LABELS.has(p.replace(/\/\d+\//g, "/*/"));

let failures = 0, checked = 0;
const problems = [];
const files = fs.existsSync(DIR) ? fs.readdirSync(DIR).filter((f) => f.endsWith(".json")).sort() : [];
for (const f of files) {
  const rec = JSON.parse(fs.readFileSync(path.join(DIR, f), "utf8"));
  const fail = (m) => { failures++; problems.push(`${f}: ${m}`); };
  for (const k of SHAPE) if (!(k in rec)) fail(`missing field ${k}`);
  if (rec.slug + ".json" !== f) fail("slug does not match file name");
  if (fs.existsSync(path.join(ROOT, "experiments", f))) fail("also present under experiments/ (would change the manuscript count)");
  const covered = new Set();
  for (const pr of rec.provenance || []) {
    checked++;
    const val = get(rec, pr.field);
    const [a, b] = String(pr.lines).split("-").map(Number);
    if (val === undefined) { fail(`provenance names absent field ${pr.field}`); continue; }
    if (!fs.existsSync(path.join(ROOT, pr.source))) { fail(`source missing ${pr.source}`); continue; }
    const text = norm(src(pr.source).slice(a - 1, b).join("\n"));
    const needle = norm(pr.match ?? val);
    if (!needle || !text.includes(needle)) fail(`${pr.field} is not verbatim in ${pr.source}:${pr.lines}`);
    covered.add(pr.field);
  }
  for (const [p] of leaves(rec)) if (!isLabel(p) && !covered.has(p)) fail(`string field ${p} has no provenance`);
  for (const t of rec.targets || []) if (!slugs.has(t)) fail(`unknown target slug ${t}`);
}
if (!files.length) { console.error("REGISTRY-CHECK: no registry/experiments/*.json"); process.exit(1); }
if (failures) { console.error(problems.join("\n")); console.error(`REGISTRY-CHECK: FAIL (${failures} failure(s))`); process.exit(1); }
console.log(`REGISTRY-CHECK: OK (${files.length} record(s), ${checked} provenance entries verbatim)`);
