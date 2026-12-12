#!/usr/bin/env node
// models-freeze.mjs — freeze the MAIN model set at the end of a round (T5 of
// runs/HANDOFF-2026-10-01.md), in the shape of blind/runs/FREEZE.json: per-file sha256 over
// models/, models-analogue/ and docs/PHENOTYPE-GATES.md, plus the HEAD commit, so any reader can
// verify afterwards that the frozen set was not edited.
//
//   node tools/models-freeze.mjs <out.json>            write the freeze
//   node tools/models-freeze.mjs <out.json> --verify    recompute and exit 1 on any mismatch
//
// Hashing matches tools/freeze.mjs and tools/compare-blind.mjs exactly: CRLF is normalised to LF
// before hashing, because this repository is cloned on Windows with core.autocrlf=true and a raw
// byte hash would stop matching after a checkout while nothing had actually changed. `bytes` is the
// normalised length for the same reason. No wall-clock timestamp is written (COMMON RULES v3.1
// rule 8): the stamp is the HEAD commit, so an unchanged tree refreezes byte-identically.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const normalized = (p) => Buffer.from(fs.readFileSync(p, "utf8").replace(/\r\n/g, "\n"), "utf8");
const sha = (p) => crypto.createHash("sha256").update(normalized(p)).digest("hex");

function hashDir(rel) {
  const dir = path.join(ROOT, rel);
  if (!fs.existsSync(dir)) return {};
  const out = {};
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith(".json") || f.endsWith(".md")).sort()) {
    const p = path.join(dir, f);
    if (fs.statSync(p).isFile()) out[f] = { sha256: sha(p), bytes: normalized(p).length };
  }
  return out;
}

function hashFile(rel) {
  const p = path.join(ROOT, rel);
  if (!fs.existsSync(p)) return {};
  return { [path.basename(rel)]: { sha256: sha(p), bytes: normalized(p).length } };
}

function head() {
  try {
    return {
      sha: execFileSync("git", ["rev-parse", "HEAD"], { cwd: ROOT, encoding: "utf8" }).trim(),
      committed: execFileSync("git", ["log", "-1", "--format=%cI"], { cwd: ROOT, encoding: "utf8" }).trim(),
    };
  } catch { return { sha: "uncommitted", committed: "uncommitted" }; }
}

function build() {
  return {
    schema: "akasynth/models-freeze/v1",
    frozen_at_commit: head(),
    note: "sha256 over LF-normalised content, matching tools/freeze.mjs and tools/compare-blind.mjs. No wall-clock stamp: refreezing an unchanged tree is byte-identical.",
    models: hashDir("models"),
    models_analogue: hashDir("models-analogue"),
    gates_doc: hashFile("docs/PHENOTYPE-GATES.md"),
  };
}

const out = process.argv[2];
if (!out || out.startsWith("--")) {
  console.error("usage: node tools/models-freeze.mjs <out.json> [--verify]");
  process.exit(1);
}
const outPath = path.isAbsolute(out) ? out : path.join(ROOT, out);
const fresh = build();

if (process.argv.includes("--verify")) {
  const prev = JSON.parse(fs.readFileSync(outPath, "utf8"));
  const bad = [];
  let ok = 0;
  for (const section of ["models", "models_analogue", "gates_doc"]) {
    const a = prev[section] || {}, b = fresh[section] || {};
    for (const f of Object.keys(a)) {
      if (!b[f]) { bad.push(`${section}/${f}: file is gone`); continue; }
      if (a[f].sha256 !== b[f].sha256) { bad.push(`${section}/${f}: HASH MISMATCH — changed since the freeze`); continue; }
      ok++;
    }
    for (const f of Object.keys(b)) if (!a[f]) bad.push(`${section}/${f}: present now, absent from the freeze`);
  }
  const headNow = head().sha;
  console.log(`freeze HEAD ${prev.frozen_at_commit?.sha ?? "n/a"}; HEAD now ${headNow}`);
  for (const b of bad) console.error(`  ${b}`);
  console.log(`MODELS-FREEZE verify: ${ok} file(s) match, ${bad.length} problem(s).`);
  if (bad.length) process.exit(1);
} else {
  writeIfChanged(outPath, JSON.stringify(fresh, null, 2));
  const n = Object.keys(fresh.models).length, a = Object.keys(fresh.models_analogue).length;
  console.log(`MODELS-FREEZE: ${n} main model file(s), ${a} analogue file(s), ${Object.keys(fresh.gates_doc).length} gates doc, at HEAD ${fresh.frozen_at_commit.sha}`);
}
