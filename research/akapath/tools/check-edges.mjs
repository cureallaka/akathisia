#!/usr/bin/env node
// Finds pairs of records that describe their relationship two incompatible ways.
//
//   node tools/check-edges.mjs
//   node tools/check-edges.mjs --check    # exit 1 if any flat contradiction remains
//   node tools/check-edges.mjs --loops    # also list mutual upstream/downstream pairs
//
// Every record lists its interactions with other records by type. Nothing stops one
// record emitting two edges to the same record with types that cannot both hold, and
// the brainmap and every downstream traversal read both. The reviewer caught one of
// these by eye (exercise-and-environmental-enrichment calls vmat2-inhibition both
// synergy and opposes_in_phenotype for the same phenotype); this finds all of them.
//
// Two edges naming different phenotypes are not a contradiction: a lever can help in
// one phenotype and oppose in another, which is the corpus's normal shape. Only edges
// that collide on the same phenotype, or that name no phenotype at all, are reported.
//
// Mutual upstream_of/downstream_of is listed separately under --loops, because a real
// feedback loop looks exactly like a mistake here and only a reader can tell them apart.
//
// Reports only. It never changes a record.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const pathwaysDir = path.join(here, "..", "pathways");

// Pairs of edge types that cannot both describe the same pair in the same phenotype.
const INCOMPATIBLE = [
  ["synergy", "antagonism"],
  ["synergy", "opposes_in_phenotype"],
  ["synergy", "contraindicated_with"],
  ["redundant_with", "opposes_in_phenotype"],
  ["redundant_with", "antagonism"],
  ["compensates_for", "antagonism"],
  ["prerequisite_for", "contraindicated_with"],
  ["same_final_common_path", "opposes_in_phenotype"],
];

function load() {
  const records = [];
  for (const name of fs.readdirSync(pathwaysDir)) {
    if (!name.endsWith(".json")) continue;
    try {
      const record = JSON.parse(fs.readFileSync(path.join(pathwaysDir, name), "utf8"));
      if (record?.slug) records.push(record);
    } catch {
      // a record that does not parse is check.mjs's problem, not this one's
    }
  }
  return records;
}

function main() {
  const showLoops = process.argv.includes("--loops");
  const strict = process.argv.includes("--check");

  const flat = [];
  const loops = [];
  let qualified = 0;

  for (const record of load()) {
    const byTarget = new Map();
    for (const edge of record.interactions ?? []) {
      if (!edge?.slug) continue;
      if (!byTarget.has(edge.slug)) byTarget.set(edge.slug, []);
      byTarget.get(edge.slug).push(edge);
    }

    for (const [target, edges] of byTarget) {
      const types = new Set(edges.map((e) => e.type));
      if (types.has("upstream_of") && types.has("downstream_of")) {
        loops.push({ from: record.slug, to: target });
      }
      for (const [a, b] of INCOMPATIBLE) {
        if (!types.has(a) || !types.has(b)) continue;
        const phenotypes = edges
          .filter((e) => e.type === a || e.type === b)
          .map((e) => e.phenotypes ?? []);
        const collides = phenotypes.some((p) => p.length === 0)
          || phenotypes.some((p, i) => phenotypes.slice(i + 1)
            .some((q) => p.some((x) => q.includes(x))));
        if (collides) flat.push({ from: record.slug, to: target, types: [a, b] });
        else qualified += 1;
      }
    }
  }

  console.log(`${flat.length} edge pairs contradict each other on the same phenotype, `
    + `across ${new Set(flat.map((f) => f.from)).size} records.`);
  console.log(`${qualified} name different phenotypes and are fine.`);
  console.log(`${loops.length} pairs are both upstream_of and downstream_of each other`
    + `${showLoops ? "" : " (--loops to list them)"}.`);

  const counts = new Map();
  for (const f of flat) {
    const key = f.types.join(" + ");
    counts.set(key, (counts.get(key) ?? 0) + 1);
  }
  for (const [key, n] of [...counts].sort((a, b) => b[1] - a[1])) {
    console.log(`\n${key}  (${n})`);
    for (const f of flat.filter((x) => x.types.join(" + ") === key)) {
      console.log(`  ${f.from} -> ${f.to}`);
    }
  }

  if (showLoops && loops.length) {
    console.log("\nmutual upstream_of / downstream_of");
    for (const l of loops) console.log(`  ${l.from} <-> ${l.to}`);
  }

  if (strict && flat.length) process.exit(1);
}

main();
