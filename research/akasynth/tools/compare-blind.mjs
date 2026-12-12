#!/usr/bin/env node
// compare-blind.mjs — Phase-1 comparison harness. Run AFTER tools/freeze.mjs.
// Verifies blind/models/*.json hashes against blind/runs/FREEZE.json, then emits
// blind/runs/BLIND-COMPARISON.md: direction-keyword probe (blind models vs anchor),
// blind gate-verdict table, blind weakest links. Deterministic; writes no verdict —
// the knowing session writes the narrative verdict FROM this file.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { commitStamp, writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BM = path.join(ROOT, "blind", "models");
const FR = path.join(ROOT, "blind", "runs", "FREEZE.json");
const MM = path.join(ROOT, "models");
// CRLF is normalized to LF before hashing, for the reason documented in tools/freeze.mjs:
// a Windows checkout with core.autocrlf=true rewrites line endings, so a raw-byte hash of
// the working-tree file does not match a hash taken before the checkout even when the
// content is identical. Normalizing keeps every hash already recorded in FREEZE.json valid.
const sha = (p) => crypto.createHash("sha256").update(Buffer.from(fs.readFileSync(p, "utf8").replace(/\r\n/g, "\n"), "utf8")).digest("hex");

// 1. freeze integrity — report EVERY mismatch, then stop. Exiting on the first one hid the
// shape of the failure: whether one file drifted or all of them did is the whole diagnosis.
if (!fs.existsSync(FR)) { console.error("FATAL: no FREEZE.json — run tools/freeze.mjs first"); process.exit(1); }
const freeze = JSON.parse(fs.readFileSync(FR, "utf8"));
const frozen = freeze.blind_models || freeze.models || {};
let ok = 0;
const bad = [];
for (const [f, rec] of Object.entries(frozen)) {
  const p = path.join(BM, f);
  if (!fs.existsSync(p)) { bad.push(`FROZEN FILE MISSING: ${f}`); continue; }
  if (sha(p) !== rec.sha256) { bad.push(`HASH MISMATCH: ${f} — blind output changed after freeze`); continue; }
  ok++;
}
if (bad.length) {
  for (const b of bad) console.error(b);
  console.error(`FREEZE INTEGRITY FAILED: ${ok} verified, ${bad.length} of ${Object.keys(frozen).length} failed.`);
  process.exit(1);
}
console.log(`freeze verified: ${ok} file(s) unchanged since freeze at ${freeze.frozen_at || freeze.timestamp || "?"}`);

// 2. load models
const anchor = JSON.parse(fs.readFileSync(path.join(MM, "accumbens-core-shell-mismatch.json"), "utf8"));
const blindList = fs.readdirSync(BM).filter((f) => f.endsWith(".json"))
  .map((f) => JSON.parse(fs.readFileSync(path.join(BM, f), "utf8")));

// 3. direction keyword probe
const DIRECTION_TERMS = [
  "nucleus accumbens", "accumbens", "ventral striatum", "core", "shell",
  "noradrenaline", "norepinephrine", "noradrenergic", "beta",
  "indirect pathway", "direct pathway", "medium spiny",
  "sensorimotor", "sensory", "propriocept", "prediction", "interocept",
  "supersensitivity", "depletion", "iron", "serotonin", "gaba", "glutamate",
  "limbic", "motor",
];

const lines = [];
lines.push(`# Blind-arm comparison (deterministic; generated ${commitStamp(ROOT)})`);
lines.push("");
lines.push(`Freeze verified: ${ok} blind file(s), sha256 match. Freeze timestamp: ${freeze.frozen_at || freeze.timestamp || "n/a"}.`);
lines.push("");
lines.push(`Anchor: ${anchor.slug} (${anchor.edges.length} edges, origin ${anchor.origin}).`);
lines.push(`Blind models: ${blindList.map((m) => `${m.slug} (${m.edges.length} edges)`).join("; ")}.`);
lines.push("");
lines.push("## Direction keywords (occurrences across full model JSON)");
lines.push("");
const cols = ["construct", "ANCHOR", ...blindList.map((m) => m.slug)];
lines.push(`| ${cols.join(" | ")} |`);
lines.push(`|${cols.map(() => "---").join("|")}|`);
for (const term of DIRECTION_TERMS) {
  const re = new RegExp(term.replace(/[-/\\^$*+?.()|[\]{}]/g, "\\$&"), "gi");
  const cells = [term, String((JSON.stringify(anchor).match(new RegExp(term, "gi")) || []).length)];
  for (const m of blindList) cells.push(String((JSON.stringify(m).match(new RegExp(term, "gi")) || []).length));
  lines.push(`| ${cells.join(" | ")} |`);
}
lines.push("");
lines.push("## Gate verdicts");
lines.push("");
lines.push(["model", "G1", "G2", "G3", "G4", "G5"].join(" | "));
lines.push("|---|---|---|---|---|---|");
lines.push(`| ${anchor.slug} (anchor; knowing arm) | ${anchor.gate_assessments.map((g) => g.verdict).join(" | ")} |`);
for (const m of blindList) lines.push(`| ${m.slug} | ${m.gate_assessments.map((g) => g.verdict).join(" | ")} |`);
lines.push("");
lines.push("## Blind-arm weakest links (verbatim)");
lines.push("");
for (const m of blindList) lines.push(`- **${m.slug}**: ${m.weakest_link}`);
lines.push("");
lines.push("Discriminating experiments proposed by the blind arm:");
for (const m of blindList) {
  for (const e of m.discriminating_experiments || []) lines.push(`- ${m.slug}: ${e}`);
}
lines.push("");
lines.push("NOTE: keyword counts are a coarse direction probe, not the verdict. The narrative");
lines.push("verdict is written by the knowing session FROM this file plus the frozen blind scores.");

fs.mkdirSync(path.join(ROOT, "blind", "runs"), { recursive: true });
writeIfChanged(path.join(ROOT, "blind", "runs", "BLIND-COMPARISON.md"), lines.join("\n"));
console.log(`BLIND-COMPARISON written: ${blindList.length} blind model(s) vs anchor, ${DIRECTION_TERMS.length} direction probes`);
