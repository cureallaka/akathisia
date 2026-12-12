#!/usr/bin/env node
// akalist wing export - writes EXPORT.json, the wing-export/v1 manifest: the only surface other
// program wings may import from akalist. DRAFT (2026-10-21): the wing is not yet registered in
// cureallaka/PROGRAM.json.
//
//   node tools/export-manifest.mjs           write EXPORT.json
//   node tools/export-manifest.mjs --check   exit 1 if EXPORT.json is stale
//
// Every artifact carries the sha256 of its bytes so a consumer can verify it at the pinned sha
// (cureallaka tools/program_check.py hashes the git blob). This repo is byte-safe
// (core.autocrlf=false), so the working-tree bytes are the blob bytes. A listed artifact that is
// missing gets "present": false and no hash. Nothing under data/akawors/ is exported.

import { createHash } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");
const outPath = join(root, "EXPORT.json");
const flags = process.argv.slice(2);
if (flags.some((f) => f !== "--check")) throw new Error("Usage: node tools/export-manifest.mjs [--check]");
const checkMode = flags.includes("--check");

const ARTIFACTS = [
  { id: "register-v2.1", path: "data/register-v2.1.json", schema: "akalist-register/v2.1", lane: "model-recall",
    consumers: ["human review (promotion of any entry into a registry is a human-only call)"],
    description: "The frozen v2.1 research register seeded from the closed OpenEvidence thread akathisia-topn-sackett: entries (seated and folded) with stage signs, axis discounts and kill conditions, plus declared gaps, instruments, the experiment sequence, the kill ledger, flags, misses and update triggers. An audit-corrected research register, not a validated ranked portfolio; every entry carries turn and article-id provenance." },
  { id: "criteria-v2.1", path: "schema/criteria.md", schema: "markdown", lane: "design",
    consumers: ["any wing reading the register"],
    description: "The frozen v2.1 criteria machinery that tools/score.mjs implements: what each column means and how a score is computed." },
  { id: "entry-schema", path: "schema/entry.schema.json", schema: "json-schema", lane: "code",
    consumers: ["any wing reading the register"],
    description: "The per-entry record format, including the worsening_mirror field." },
  { id: "params", path: "data/params.json", schema: "akalist-params/v1", lane: "design",
    consumers: ["any wing reading the register"],
    description: "Pre-registered coefficients, every one a provisional placeholder until the calibration gate (data/anchors.json) passes." },
];

const manifest = {
  schema: "wing-export/v1",
  wing: "akalist",
  generator: "tools/export-manifest.mjs",
  check: "node tools/export-manifest.mjs --check",
  status: "draft (2026-10-21): not yet registered in cureallaka/PROGRAM.json; no consumer may rely on it until a pin exists there",
  caveat: "HYPOTHESIS LANE: hypothesis-generation for research, not treatment guidance; akathisia carries a documented suicidality association. The register is OpenEvidence model output with citations (model-recall, model consistency, not truth); its coefficients are provisional until anchored, and nothing here is a recommendation.",
  withheld: [
    { path: "data/scores.json", reason: "Computed by tools/score.mjs from provisional coefficients while data/anchors.json is PENDING-CALIBRATION; an ordering, not an import surface." },
    { path: "data/akawors/", reason: "The worsening lane is a gated substrate pending calibration; its re-trigger side is owner-gated and UNDERPOWERED, and its episode outputs are patient-derived and never leave this machine." },
  ],
  artifacts: ARTIFACTS.map((a) => {
    const abs = join(root, a.path);
    if (!existsSync(abs)) return { ...a, present: false };
    const buf = readFileSync(abs);
    const out = { ...a, present: true, sha256: createHash("sha256").update(buf).digest("hex"), bytes: buf.length };
    // `records` where the artifact has a natural row count: the register's seated entries.
    if (a.id === "register-v2.1") out.records = JSON.parse(buf.toString("utf8")).entries.length;
    return out;
  }),
};

const serialized = JSON.stringify(manifest, null, 2) + "\n";
if (checkMode) {
  const existing = existsSync(outPath) ? readFileSync(outPath, "utf8") : null;
  if (existing !== serialized) {
    console.error("[export] EXPORT.json is stale or missing (run node tools/export-manifest.mjs)");
    process.exit(1);
  }
  console.log(`[export] --check: EXPORT.json is current (${manifest.artifacts.length} artifacts)`);
} else {
  writeFileSync(outPath, serialized, "utf8");
  console.log(`[export] wrote EXPORT.json (${manifest.artifacts.length} artifacts)`);
}
