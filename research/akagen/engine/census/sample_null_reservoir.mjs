#!/usr/bin/env node
// sample_null_reservoir.mjs — the deterministic embedded-negative-control
// sampler (universe v2 rule: each generation rates a random sample of 30 null-
// reservoir rows, fixed seed). Determinism without a PRNG: rows are ordered by
// sha256("<seed>:<target_id>") and the first n are taken — the same seed and
// freeze always produce the same sample, on any machine, with no library.
//
//   node engine/census/sample_null_reservoir.mjs --seed 20261002 --n 30 \
//        [--freeze census/FREEZE-2026-10-02.v2.json] [--out <file>]
//
// The sample never removes a row from the reservoir; unsampled rows are rated
// in no generation unless sampled. Offline, deterministic.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { WING, readJSON } from "../lib/ledger.mjs";

function argVal(flag, dflt) {
  const i = process.argv.indexOf(flag);
  return i !== -1 && i + 1 < process.argv.length ? process.argv[i + 1] : dflt;
}
const seed = argVal("--seed", null);
const n = Number(argVal("--n", 30));
const freezePath = argVal("--freeze", "census/FREEZE-2026-10-02.v2.json");
const out = argVal("--out", null);
if (!seed) { console.error("ERROR: --seed <int> required (registered before the generation that uses it)"); process.exit(1); }

const freeze = readJSON(path.join(WING, freezePath));
const universe = readJSON(path.join(WING, freeze.targets_file));
// verify the freeze still describes the universe
const crypto2 = crypto;
const actual = crypto2.createHash("sha256").update(fs.readFileSync(path.join(WING, freeze.targets_file))).digest("hex");
if (actual !== freeze.targets_sha256) { console.error("FATAL: " + freeze.targets_file + " sha256 differs from " + freezePath + " — refusing to sample"); process.exit(1); }

const reservoir = universe.targets.filter((r) => r.universe_role === "null_reservoir");
const ranked = reservoir
  .map((r) => ({ target_id: r.target_id, layer: r.layer, k: crypto2.createHash("sha256").update(`${seed}:${r.target_id}`).digest("hex") }))
  .sort((a, b) => (a.k < b.k ? -1 : a.k > b.k ? 1 : 0));
const sample = ranked.slice(0, n);

const doc = {
  schema: "akagen-census-null-reservoir-sample/v1",
  generated_utc: new Date().toISOString(),
  lane: "HYPOTHESIS WING — the generation's embedded negative-control sample from the null reservoir. These rows exist to expose a model's prior, not to generate hypotheses; their ratings are reported, never surfaced. Not evidence, not treatment guidance.",
  seed: Number(seed) || seed,
  n,
  freeze_file: freezePath,
  freeze_targets_sha256: freeze.targets_sha256,
  reservoir_size: reservoir.length,
  rule: "rows ordered by sha256('<seed>:<target_id>'); first n taken — deterministic, library-free, reproducible on any machine",
  sampled: sample.map((s) => ({ target_id: s.target_id, layer: s.layer })),
};
const text = JSON.stringify(doc, null, 1);
if (out) {
  const p = path.isAbsolute(out) ? out : path.join(WING, out);
  fs.writeFileSync(p, text + "\n");
  console.log("wrote", path.relative(WING, p));
}
console.log(`seed ${seed}: ${sample.length} of ${reservoir.length} reservoir rows -> ${sample.map((s) => s.target_id).join(", ")}`);