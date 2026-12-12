#!/usr/bin/env node
// freeze.mjs — freeze the blind arm's output before the knowing session looks at it.
// Records sha256 hashes + sizes + a timestamp of every file in blind/models/ and
// blind/runs/ into blind/runs/FREEZE.json. The comparison against the historical
// account may only proceed after a freeze exists, and the freeze hash lets any reader
// verify the blind output was not edited afterwards.
//
// Line endings (2026-09-21). These are text files and this repository is cloned on Windows
// with core.autocrlf=true, so a checkout rewrites LF to CRLF and a raw-byte hash of the
// working-tree file stops matching a hash taken before the checkout. That is a property of
// the checkout, not of the blind arm's content, and it made every recorded hash fail to
// verify while nothing had actually changed. The hash is therefore taken over the content
// with CRLF normalized to LF, which is what git stores and what these files were originally
// written as — so every hash already recorded in FREEZE.json keeps verifying, on any
// platform. tools/compare-blind.mjs normalizes identically. `bytes` is the normalized length
// for the same reason.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const normalized = (p) => Buffer.from(fs.readFileSync(p, "utf8").replace(/\r\n/g, "\n"), "utf8");
const sha = (p) => crypto.createHash("sha256").update(normalized(p)).digest("hex");

function hashDir(dir) {
  if (!fs.existsSync(dir)) return {};
  const out = {};
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith(".json") || f.endsWith(".md"))) {
    const p = path.join(dir, f);
    if (fs.statSync(p).isFile()) out[f] = { sha256: sha(p), bytes: normalized(p).length };
  }
  return out;
}

const freeze = {
  frozen_at: new Date().toISOString(),
  blind_models: hashDir(path.join(ROOT, "blind", "models")),
  blind_runs: hashDir(path.join(ROOT, "blind", "runs")),
  blind_evidence: hashDir(path.join(ROOT, "blind", "evidence")),
};
// Run-3 discipline: adding edges legitimately breaks freeze hashes; preserve the previous
// hashes side by side so every change is explainable and an unexplained change remains
// distinguishable from tampering (docs/RUN3-PREREGISTRATION.md §3.4).
const prevPath = path.join(ROOT, "blind", "runs", "FREEZE.json");
const prev = (() => { try { return JSON.parse(fs.readFileSync(prevPath, "utf8")); } catch { return null; } })();
if (prev && prev.blind_models) {
  freeze.previous_hashes = {
    frozen_at: prev.frozen_at,
    blind_models: Object.fromEntries(Object.entries(prev.blind_models).map(([f, v]) => [f, v.sha256])),
    changed: Object.keys(freeze.blind_models)
      .filter((f) => !prev.blind_models[f] || prev.blind_models[f].sha256 !== freeze.blind_models[f].sha256)
      .sort(),
  };
}
fs.mkdirSync(path.join(ROOT, "blind", "runs"), { recursive: true });
fs.writeFileSync(prevPath, JSON.stringify(freeze, null, 2));
const count = Object.keys(freeze.blind_models).length;
const changed = freeze.previous_hashes ? freeze.previous_hashes.changed.length : 0;
console.log(`FREEZE: ${count} blind model file(s) frozen at ${freeze.frozen_at}` + (freeze.previous_hashes ? ` (${changed} changed since ${freeze.previous_hashes.frozen_at}; previous hashes preserved side by side)` : ""));
