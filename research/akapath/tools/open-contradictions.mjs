#!/usr/bin/env node
// Lists the contradictions the corpus's own reviewer raised and nobody has closed.
//
//   node tools/open-contradictions.mjs                 # the ranked list
//   node tools/open-contradictions.mjs --severity high
//   node tools/open-contradictions.mjs --slug endogenous-adenosine-tone-elevation
//
// review.mjs writes a CONTRADICTION note into a record's review_notes when two
// records describe the same lever and rate it opposite ways. Nothing tracks
// whether the note was ever acted on, so the notes pile up: a reader opening one
// record cannot tell a live contradiction from one that was settled months ago by
// a direction rule somewhere else.
//
// This reads every pathway record and calls a contradiction CLOSED when the lever
// it names is governed by a direction-selection or family rule — the corpus's own
// way of settling a sign that flips with state (see docs/DIRECTION-RULES.md). The
// rest are OPEN, ranked by severity and then by how many times the reviewer raised
// the same one, because a contradiction raised five times on five different nights
// is one the generator keeps walking into.
//
// Reports only. It never changes a record, a rating or a score.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const pathwaysDir = path.join(here, "..", "pathways");
const RULE = /direction-selection|family-rule|direction-rule/;
const NOTE = /CONTRADICTION \((high|medium|low)\)[:\s]*([\s\S]*)/;
const RANK = { high: 0, medium: 1, low: 2 };

function load() {
  const records = new Map();
  for (const name of fs.readdirSync(pathwaysDir)) {
    if (!name.endsWith(".json")) continue;
    let record;
    try {
      record = JSON.parse(fs.readFileSync(path.join(pathwaysDir, name), "utf8"));
    } catch {
      continue;
    }
    if (record?.slug) records.set(record.slug, record);
  }
  return records;
}

// A lever counts as governed when its own slug is a rule, or a rule record links to it.
function governed(records) {
  const covered = new Set();
  for (const [slug, record] of records) {
    if (!RULE.test(slug)) continue;
    covered.add(slug);
    for (const link of record.interactions ?? []) {
      if (records.has(link.slug)) covered.add(link.slug);
    }
  }
  return covered;
}

function main() {
  const args = process.argv.slice(2);
  const wanted = args.includes("--severity") ? args[args.indexOf("--severity") + 1] : null;
  const only = args.includes("--slug") ? args[args.indexOf("--slug") + 1] : null;

  const records = load();
  const covered = governed(records);
  const open = new Map();
  let closed = 0;

  for (const [slug, record] of records) {
    for (const note of record.review_notes ?? []) {
      const found = NOTE.exec(note);
      if (!found) continue;
      const [, severity, body] = found;
      if (covered.has(slug)) {
        closed += 1;
        continue;
      }
      if (!open.has(slug)) open.set(slug, { slug, severity, notes: [] });
      const entry = open.get(slug);
      if (RANK[severity] < RANK[entry.severity]) entry.severity = severity;
      entry.notes.push(body.trim().replace(/\s+/g, " "));
    }
  }

  let list = [...open.values()].sort(
    (a, b) => RANK[a.severity] - RANK[b.severity] || b.notes.length - a.notes.length
      || a.slug.localeCompare(b.slug),
  );
  if (wanted) list = list.filter((e) => e.severity === wanted);
  if (only) list = list.filter((e) => e.slug === only);

  const counts = { high: 0, medium: 0, low: 0 };
  for (const entry of list) counts[entry.severity] += 1;
  console.log(`${records.size} records. Open contradictions: ${list.length} `
    + `(${counts.high} high, ${counts.medium} medium, ${counts.low} low). `
    + `${closed} settled by a direction or family rule.`);

  for (const entry of list) {
    console.log(`\n${entry.severity.toUpperCase()}  ${entry.slug}`
      + (entry.notes.length > 1 ? `  (raised ${entry.notes.length} times)` : ""));
    for (const note of only ? entry.notes : entry.notes.slice(0, 1)) {
      console.log(`  ${note.slice(0, only ? 2000 : 300)}`);
    }
    if (!only && entry.notes.length > 1) {
      console.log(`  (--slug ${entry.slug} for the other ${entry.notes.length - 1})`);
    }
  }
}

main();
