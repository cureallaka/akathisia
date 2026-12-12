#!/usr/bin/env node
// make_seeds.mjs — Phase 0 step 3 (brief §6): generate engine/ledger/seeds/akapath_top.json
// by READ-ONLY copy from ../akapath/census.json (one-way firewall, AGENTS.md rule 2).
// Copies slug, name, one_line, targets, discovery_value, composite for the top 20 by
// discovery_value, plus dangling_slugs and the census generated_at stamp. Writes only
// inside akagen/engine/. Run: node engine/tools/make_seeds.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", ".."); // akagen/
const CENSUS = path.resolve(WING, "..", "akapath", "census.json");
const OUT = path.join(WING, "engine", "ledger", "seeds", "akapath_top.json");

const census = JSON.parse(fs.readFileSync(CENSUS, "utf8"));
const fields = ["slug", "name", "one_line", "targets", "discovery_value", "composite"];
const top = [...census.entries]
  .filter((e) => typeof e.discovery_value === "number")
  .sort((a, b) => b.discovery_value - a.discovery_value)
  .slice(0, 20)
  .map((e) => ({ origin: "akapath", ...Object.fromEntries(fields.map((f) => [f, e[f] ?? null])) }));

const out = {
  version: "seeds/1.0",
  lane: "HYPOTHESIS WING — read-only seed copy from akapath census (model recall, never evidence; akasynth origin rule). Not treatment guidance.",
  origin: "akapath",
  akapath_census_generated_at: census.generated_at || null,
  akapath_census_count: census.count ?? null,
  generated_by: "engine/tools/make_seeds.mjs",
  generated_at_utc: new Date().toISOString(),
  dangling_slugs: census.dangling_slugs || [],
  seeds: top,
};
fs.mkdirSync(path.dirname(OUT), { recursive: true });
fs.writeFileSync(OUT, JSON.stringify(out, null, 2) + "\n");
console.log("wrote", OUT);
console.log("seeds:", top.length, "| top:", top.slice(0, 2).map((s) => s.slug + " (" + s.discovery_value + ")").join(", "));
console.log("dangling_slugs:", JSON.stringify(out.dangling_slugs));
