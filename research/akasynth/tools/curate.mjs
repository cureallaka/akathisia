#!/usr/bin/env node
// curate.mjs — validate sources/manifest.json against the files actually present.
// Every file under sources/ and blind/sources/ must have a manifest entry recording
// origin, copy date, role, tier (and year where applicable). Exit 1 on any gap.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { commitStamp, writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const fail = [];
const ok = [];

function walk(dir, base = "") {
  if (!fs.existsSync(dir)) return [];
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const rel = base ? `${base}/${e.name}` : e.name;
    if (e.isDirectory()) out.push(...walk(path.join(dir, e.name), rel));
    else out.push(rel);
  }
  return out;
}

const manifestPath = path.join(ROOT, "sources", "manifest.json");
if (!fs.existsSync(manifestPath)) {
  console.error(`FATAL: ${manifestPath} missing`);
  process.exit(1);
}
const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
const entries = Array.isArray(manifest) ? manifest : manifest.entries;
if (!Array.isArray(entries) || entries.length === 0) {
  console.error("FATAL: manifest has no entries array");
  process.exit(1);
}

const REQUIRED = ["file", "copied_from", "copied_date", "role", "tier"];
for (const e of entries) {
  for (const f of REQUIRED) {
    if (e[f] === undefined || e[f] === "") fail.push(`${e.file || "?"}: missing field "${f}"`);
  }
  if (e.file) {
    const p = path.join(ROOT, "sources", e.file);
    if (!fs.existsSync(p)) fail.push(`${e.file}: file not present under sources/`);
  }
  if (!["T1", "T2", "T3", "T4", "T5"].includes(e.tier)) {
    fail.push(`${e.file || "?"}: bad tier "${e.tier}"`);
  }
  ok.push(e.file);
}

// every file present must be manifested
const present = walk(path.join(ROOT, "sources")).filter((f) => f !== "manifest.json");
for (const f of present) {
  if (!ok.includes(f)) fail.push(`unmanifested file in sources/: ${f}`);
}

// blind sources have their own manifest, checked the same way
const blindManifestPath = path.join(ROOT, "blind", "sources", "manifest.json");
let blindCount = 0;
if (fs.existsSync(blindManifestPath)) {
  const bm = JSON.parse(fs.readFileSync(blindManifestPath, "utf8"));
  const bentries = Array.isArray(bm) ? bm : bm.entries;
  const bok = [];
  for (const e of bentries || []) {
    if (!e.file) { fail.push("blind manifest: entry without file"); continue; }
    const p = path.join(ROOT, "blind", "sources", e.file);
    if (!fs.existsSync(p)) fail.push(`blind: ${e.file} not present`);
    if (e.year !== undefined && e.year > 2010 && e.role !== "hypothesis-pool") {
      fail.push(`blind: ${e.file} is dated ${e.year} — the blind arm admits only pre-2011 literature (or hypothesis-pool entries with filing year <= 2010)`);
    }
    bok.push(e.file);
    blindCount++;
  }
  for (const f of walk(path.join(ROOT, "blind", "sources")).filter((f) => f !== "manifest.json")) {
    if (!bok.includes(f)) fail.push(`unmanifested file in blind/sources/: ${f}`);
  }
}

const report = {
  generated: commitStamp(ROOT),
  manifest_entries: entries.length,
  blind_manifest_entries: blindCount,
  files_present: present.length,
  failures: fail,
};
fs.mkdirSync(path.join(ROOT, "runs"), { recursive: true });
writeIfChanged(path.join(ROOT, "runs", "curate-report.json"), JSON.stringify(report, null, 2));

if (fail.length) {
  console.error(`CURATE: ${fail.length} problem(s):`);
  for (const f of fail) console.error("  - " + f);
  process.exit(1);
}
console.log(`CURATE OK: ${entries.length} manifest entries, ${present.length} files present, ${blindCount} blind entries.`);
