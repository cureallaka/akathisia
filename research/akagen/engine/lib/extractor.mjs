// extractor.mjs — extraction + aggregation staging for run.mjs (brief §6
// step 7): serial `pipeline/extract.mjs` calls (gemini, retry once on failure,
// deepseek fallback), per-cell claim staging, per-cell consensus via
// `pipeline/aggregate.py` (A/B) or compounds.json (C), top-level consensus.
// Deterministic script invocations only (AGENTS.md rule 6).
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { WING, PIPELINE, readJSON, writeJSON, BANNER } from "./ledger.mjs";

export const norm = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
export const cellDirName = (cell_id) => cell_id.replace(/[^A-Za-z0-9._-]/g, "_");

// `py` is the only working Python launcher on this machine (U2); aggregate.py
// is invoked through it. A future machine overrides here.
const PYTHON = "py";

export function runNode(args, timeoutMs = 300000) {
  return new Promise((resolve) => {
    const p = spawn(process.execPath, args, { cwd: WING, windowsHide: true });
    let out = "", err = "";
    const timer = setTimeout(() => { try { p.kill(); } catch {} resolve({ code: 124, out, err: err + "\n[timeout]" }); }, timeoutMs);
    p.stdout.on("data", (d) => (out += d));
    p.stderr.on("data", (d) => (err += d));
    p.on("exit", (code) => { clearTimeout(timer); resolve({ code: code ?? 1, out, err }); });
  });
}

// gemini -> retry once -> deepseek fallback (brief §6 step 7; extract.mjs's
// fixed max_tokens 32768 satisfies the ≥16384 fallback contract). parse_ok
// means "parsed to the schema" — a genuine 0-claim answer stays parse_ok=true
// with claims=[]; quarantine logic (§3 rule 3) counts claims, not parse flags.
// schema MUST match the phase: C answers carry ### C<n>. compound blocks and
// are extracted with --schema compound (bug caught by the 2026-09-20 test run:
// mechanism schema on C answers yielded 0/wrong-shape claims).
export async function extractOne({ runDirRel, answerAbs, askId, schema = "mechanism", extractModel, fallbackModel }) {
  const attempts = [
    { model: extractModel, tag: "gemini" },
    { model: extractModel, tag: "gemini2" },
    { model: fallbackModel, tag: "deepseek" },
  ];
  let lastErr = "";
  for (const a of attempts) {
    const label = `${askId}_${a.tag}`;
    const r = await runNode([path.join(PIPELINE, "extract.mjs"), "--run", runDirRel, "--in", answerAbs, "--schema", schema, "--model", a.model, "--label", label]);
    const claimsPath = path.join(WING, runDirRel, "claims", label + ".json");
    if (r.code === 0 && fs.existsSync(claimsPath)) {
      const doc = readJSON(claimsPath);
      return { ok: true, model: doc.model, claims: doc.claims, claims_path: path.relative(WING, claimsPath), label, attempts: attempts.indexOf(a) + 1 };
    }
    lastErr = (r.err || r.out || "").trim().split("\n").slice(-2).join(" | ").slice(0, 300);
  }
  return { ok: false, model: fallbackModel, claims: [], claims_path: null, error: lastErr, attempts: attempts.length };
}

export async function aggregate(runDirRel) {
  return new Promise((resolve) => {
    const p = spawn(PYTHON, [path.join(PIPELINE, "aggregate.py"), "--run", runDirRel], { cwd: WING, windowsHide: true });
    let out = "", err = "";
    p.stdout.on("data", (d) => (out += d));
    p.stderr.on("data", (d) => (err += d));
    p.on("error", (e) => resolve({ ok: false, err: String(e.message) }));
    p.on("exit", (code) => resolve({ ok: code === 0, out: out.slice(0, 400), err: err.slice(0, 400) }));
  });
}

// Per-cell staging: copy the claim file into cells/<dir>/claims/ (and, for
// A/B/R/N, the run-root claims/ for top-level mechanism consensus), then
// aggregate (A/B/R/N) or build a per-cell registry file (C compounds, L
// recognitions). C/L claim files must NOT stay in the run-root claims/ —
// extract.mjs always writes there first, so staging MOVES them into the cell
// (top-level consensus is mechanism-only; compound claims carry no direction
// and recognition claims are not mechanisms, so aggregate.py must not see
// either).
export async function stageCell({ runDir, runDirRel, cellId, phase, claimsAbsPath, label }) {
  const cdir = path.join(runDir, "cells", cellDirName(cellId));
  fs.mkdirSync(path.join(cdir, "claims"), { recursive: true });
  fs.mkdirSync(path.join(runDir, "claims"), { recursive: true });
  const cellClaimsPath = path.join(cdir, "claims", label + ".json");
  fs.copyFileSync(claimsAbsPath, cellClaimsPath);
  if (phase === "C") {
    try { fs.rmSync(path.join(runDir, "claims", label + ".json")); } catch {}
    buildCompounds(cdir, cellId);
    return { cell: cdir, kind: "compounds.json", ok: true, claims_path: path.relative(WING, cellClaimsPath).replace(/\\/g, "/") };
  }
  if (phase === "L") {
    try { fs.rmSync(path.join(runDir, "claims", label + ".json")); } catch {}
    buildRecognitions(cdir, cellId);
    return { cell: cdir, kind: "recognitions.json", ok: true, claims_path: path.relative(WING, cellClaimsPath).replace(/\\/g, "/") };
  }
  if (phase === "T") {
    // Census pilot cells: the top-level mechanism consensus must never see a
    // target-matrix record. Move the claim out of the run-root claims/ (same
    // discipline as C/L) and build the per-cell target record.
    try { fs.rmSync(path.join(runDir, "claims", label + ".json")); } catch {}
    buildTargetRecord(cdir, cellId);
    return { cell: cdir, kind: "target_record.json", ok: true, claims_path: path.relative(WING, cellClaimsPath).replace(/\\/g, "/") };
  }
  fs.copyFileSync(claimsAbsPath, path.join(runDir, "claims", label + ".json"));
  const agg = await aggregate([runDirRel, "cells", cellDirName(cellId)].join("/"));
  return { cell: cdir, kind: "consensus.json", ok: agg.ok, err: agg.err, claims_path: path.relative(WING, cellClaimsPath).replace(/\\/g, "/") };
}

export function buildCompounds(cdir, cellId) {
  const seen = new Map();
  for (const f of fs.readdirSync(path.join(cdir, "claims")).sort()) {
    const doc = readJSON(path.join(cdir, "claims", f));
    for (const c of doc.claims || []) {
      const key = norm(c.compound);
      if (!key || seen.has(key)) continue;
      seen.set(key, c);
    }
  }
  writeJSON(path.join(cdir, "compounds.json"), {
    version: "compounds/1.0", lane: BANNER, cell_id: cellId,
    note: "HYPOTHESIS WING — deduplicated compound-target hypotheses from the cell's answers. Not evidence, not treatment guidance; no dosing anywhere.",
    compounds: [...seen.values()],
  });
}

// Phase T per-cell registry (census pilot): ONE target record per cell — the
// deduplication key is the census gene symbol. Multiple extractions of the
// same answer (gemini + fallback) would collide only on the same target_id;
// the first claim file in sorted order wins, same discipline as compounds.
export function buildTargetRecord(cdir, cellId) {
  const seen = new Map();
  for (const f of fs.readdirSync(path.join(cdir, "claims")).sort()) {
    const doc = readJSON(path.join(cdir, "claims", f));
    for (const c of doc.claims || []) {
      const key = norm(c.target_id);
      if (!key) continue;
      // LAST wins: a later extraction of the same answer (a re-extract after an
      // extractor miss — measured 2026-10-02 on step-0 ask 20) supersedes the
      // earlier partial one; the earlier file stays as provenance.
      seen.set(key, c);
    }
  }
  writeJSON(path.join(cdir, "target_record.json"), {
    version: "census_target_record/1.0", lane: BANNER, cell_id: cellId,
    note: "HYPOTHESIS WING — model-conditional target ratings extracted from ONE OpenEvidence answer. Model-consistency data, never evidence, never treatment guidance.",
    records: [...seen.values()],
  });
}

// Phase L per-cell registry file: deduplicated recognition findings (by the
// block label) from the cell's answers. Same shape discipline as
// buildCompounds; recognition statuses are literature-mapping hypotheses.
export function buildRecognitions(cdir, cellId) {
  const seen = new Map();
  for (const f of fs.readdirSync(path.join(cdir, "claims")).sort()) {
    const doc = readJSON(path.join(cdir, "claims", f));
    for (const c of doc.claims || []) {
      const key = norm(c.label);
      if (!key || seen.has(key)) continue;
      seen.set(key, c);
    }
  }
  writeJSON(path.join(cdir, "recognitions.json"), {
    version: "recognitions/1.0", lane: BANNER, cell_id: cellId,
    note: "HYPOTHESIS WING — literature-recognition findings (Phase L, D7): which descriptors the literature has words for, and under which aliases. Display and context; not evidence, not treatment guidance.",
    recognitions: [...seen.values()],
  });
}
