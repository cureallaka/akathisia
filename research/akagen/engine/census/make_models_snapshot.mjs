#!/usr/bin/env node
// make_models_snapshot.mjs — carry the FROZEN akasynth model set (target-census
// Phase 1) into akagen as a verified snapshot for the Phase 4 census pilot.
//
// WHAT THIS IS. The census pilot asks OpenEvidence to rate census targets
// conditionally under each of the ten frozen mechanism models. The ask template
// renders each model's label, one-line mechanism and persistence property from
// THIS snapshot, so the pilot never reads akasynth at ask time and cannot be
// changed by anything that happens there after the freeze.
//
// FIREWALL. This is the program's sanctioned Phase-1 -> Phase-4 hand-carry
// (target-census PLANS 2026-10-01, §5 phase table; akasynth AGENTS.md scope 2:
// akapath records are not evidence, and this tool copies model DEFINITIONS,
// not ratings, not scores, not akapath output). It reads exactly two things
// under ../akasynth — models/*.json and runs/MODELS-FREEZE-2026-10-01.json —
// both non-patient, both published artifacts of the frozen model layer. It
// writes only inside akagen/. Reads of the sibling repo are reported by
// engine/tools/check-firewall.mjs as observations every run, never silent.
//
// INTEGRITY. Every copied model file is sha256-verified against the freeze
// record BEFORE anything is written; a mismatch or a count != 10 aborts with no
// output file. models-analogue/ is deliberately NOT copied: the census rates
// under the ten main-arm models; the analogue arm stays a held-out set.
//
//   node engine/census/make_models_snapshot.mjs           # build + verify + write
//   node engine/census/make_models_snapshot.mjs --check   # offline re-verification only
//
// --check recomputes every hash from akasynth and byte-compares every copied
// field against the snapshot; exit 0 means the snapshot still describes the
// frozen set exactly. No network, no model calls (AGENTS.md rule 6).
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");            // akagen/
const AKASYNTH = path.resolve(WING, "..", "akasynth");  // sibling wing ../akasynth
const MODELS_DIR = path.join(AKASYNTH, "models");
const FREEZE_PATH = path.join(AKASYNTH, "runs", "MODELS-FREEZE-2026-10-01.json");
const OUT_PATH = path.join(WING, "engine", "census", "models_snapshot.json");

const BANNER =
  "HYPOTHESIS WING — a verified snapshot of the frozen akasynth model layer for the " +
  "target-census pilot. Model definitions, not evidence, not ratings, not treatment " +
  "guidance; no entry is a reason for any person to start, stop, or change a medication " +
  "(AGENTS.md rules 1, 5).";

// The freeze note (MODELS-FREEZE-2026-10-01.json): "sha256 over LF-normalised
// content, matching tools/freeze.mjs" — hashes are taken after CRLF -> LF
// normalisation so a Windows checkout cannot break them. This tool normalises
// identically (akasynth/tools/freeze.mjs line 23), or every verification fails.
const lfNormalised = (p) => Buffer.from(fs.readFileSync(p, "utf8").replace(/\r\n/g, "\n"), "utf8");
const sha256 = (buf) => crypto.createHash("sha256").update(buf).digest("hex");

// The relay's oe_ask validates question <= 6000 characters (measured 2026-10-02:
// PROBE-1 was rejected server-side at 10,791 chars). The ten full one-liners
// total ~4.8k, so the ask renders a DETERMINISTIC PREVIEW of each one-liner —
// word-boundary cut, ellipsis marker, same cap for every model, no selection of
// what is kept. The full one_line stays in this snapshot; the preview is
// re-derived and verified in --check so it can never drift from the frozen text.
export const PREVIEW_CHARS = 180;
export function previewOneLine(text) {
  const s = String(text ?? "");
  if (s.length <= PREVIEW_CHARS) return s;
  const cut = s.slice(0, PREVIEW_CHARS);
  const space = cut.lastIndexOf(" ");
  return (space > PREVIEW_CHARS * 0.6 ? cut.slice(0, space) : cut).replace(/[,;:]$/, "") + "…";
}
const readJSON = (p) => JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));

function buildSnapshot() {
  const freeze = readJSON(FREEZE_PATH);
  const frozenFiles = Object.keys(freeze.models || {});
  if (frozenFiles.length !== 10) {
    throw new Error(`freeze records ${frozenFiles.length} main-arm models, expected 10 — refusing to snapshot`);
  }
  if (!frozenFiles.every((f) => fs.existsSync(path.join(MODELS_DIR, f)))) {
    throw new Error("freeze names a model file that is not on disk under akasynth/models/ — refusing");
  }
  const models = [];
  for (const file of frozenFiles.sort()) {
    const buf = lfNormalised(path.join(MODELS_DIR, file));
    const digest = sha256(buf);
    const expected = freeze.models[file].sha256;
    if (digest !== expected) {
      throw new Error(`model ${file} sha256 ${digest} != frozen ${expected} — the model layer moved after the freeze; refusing to snapshot`);
    }
    const m = JSON.parse(buf.toString("utf8"));
    const gates = {};
    for (const g of m.gate_assessments || []) gates[g.gate] = g.verdict;
    models.push({
      file,
      sha256: digest,
      slug: m.slug,
      label: m.label,
      origin: m.origin,
      one_line: m.one_line,
      one_line_preview: previewOneLine(m.one_line),
      persistence: {
        predicts_outlasting_drug: m.persistence?.predicts_outlasting_drug ?? null,
        role: m.persistence?.role ?? null,
        provenance: m.persistence?.provenance ?? null,
      },
      gates,
      n_edges: Array.isArray(m.edges) ? m.edges.length : null,
    });
  }
  return {
    schema: "akagen-census-models-snapshot/v2",
    generated_utc: new Date().toISOString(),
    lane: BANNER,
    why: "The census pilot renders asks from this snapshot, never from akasynth live — the ask interface cannot drift with the model layer after the freeze.",
    source_freeze: {
      file: "akasynth/runs/MODELS-FREEZE-2026-10-01.json",
      sha256: sha256(fs.readFileSync(FREEZE_PATH)),
      frozen_at_commit: freeze.frozen_at_commit,
      note: freeze.note,
    },
    n_models: models.length,
    models,
  };
}

function diff(a, b) {
  return JSON.stringify(a) !== JSON.stringify(b);
}

function checkSnapshot(snap) {
  const problems = [];
  if (snap.schema !== "akagen-census-models-snapshot/v2") problems.push("snapshot schema is not v2 (rebuild: run without --check)");
  const freeze = readJSON(FREEZE_PATH);
  if (sha256(lfNormalised(FREEZE_PATH)) !== snap.source_freeze.sha256) {
    problems.push("akasynth freeze file sha256 no longer matches the snapshot's recorded source_freeze.sha256");
  }
  if (snap.n_models !== 10 || snap.models.length !== 10) problems.push(`snapshot holds ${snap.models?.length} models, expected 10`);
  for (const m of snap.models) {
    const p = path.join(MODELS_DIR, m.file);
    if (!fs.existsSync(p)) { problems.push(`${m.file}: missing on disk`); continue; }
    if (sha256(lfNormalised(p)) !== m.sha256) problems.push(`${m.file}: sha256 drift since snapshot`);
    if (freeze.models?.[m.file]?.sha256 !== m.sha256) problems.push(`${m.file}: snapshot hash != freeze record`);
    const live = JSON.parse(fs.readFileSync(p, "utf8"));
    for (const key of ["slug", "label", "origin", "one_line"]) {
      if (diff(m[key], live[key])) problems.push(`${m.file}: field ${key} drifted`);
    }
    if (diff(m.one_line_preview, previewOneLine(live.one_line))) problems.push(`${m.file}: one_line_preview does not match the deterministic preview of the live one_line`);
    const livePers = {
      predicts_outlasting_drug: live.persistence?.predicts_outlasting_drug ?? null,
      role: live.persistence?.role ?? null,
      provenance: live.persistence?.provenance ?? null,
    };
    if (diff(m.persistence, livePers)) problems.push(`${m.file}: persistence drifted`);
    const gates = {};
    for (const g of live.gate_assessments || []) gates[g.gate] = g.verdict;
    if (diff(m.gates, gates)) problems.push(`${m.file}: gate verdicts drifted`);
  }
  return problems;
}

const checkOnly = process.argv.includes("--check");
if (checkOnly) {
  if (!fs.existsSync(OUT_PATH)) { console.error("FATAL: no snapshot at " + OUT_PATH + " — run without --check first"); process.exit(1); }
  const problems = checkSnapshot(readJSON(OUT_PATH));
  if (problems.length) {
    console.error("SNAPSHOT CHECK FAILED (" + problems.length + "):");
    for (const p of problems) console.error("  - " + p);
    process.exit(1);
  }
  console.log("SNAPSHOT CHECK OK: 10 models, every sha256 and copied field matches the frozen akasynth layer.");
} else {
  const snap = buildSnapshot();
  fs.mkdirSync(path.dirname(OUT_PATH), { recursive: true });
  const tmp = OUT_PATH + "." + process.pid + ".tmp";
  fs.writeFileSync(tmp, JSON.stringify(snap, null, 2) + "\n", "utf8");
  fs.renameSync(tmp, OUT_PATH);
  console.log("WROTE " + path.relative(WING, OUT_PATH) + " (" + snap.n_models + " models, every file sha256-verified against MODELS-FREEZE-2026-10-01.json)");
}
