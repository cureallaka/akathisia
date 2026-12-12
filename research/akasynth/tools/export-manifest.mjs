#!/usr/bin/env node
// export-manifest.mjs — akasynth's EXPORT.json (schema wing-export/v1, Appendix A.4 of
// runs/HANDOFF-2026-09-25.md): the only akasynth files other wings may import next round.
//   node tools/export-manifest.mjs          write EXPORT.json
//   node tools/export-manifest.mjs --check  exit 1 if EXPORT.json is stale or a listed file is missing
// sha256 and bytes are computed over LF-normalised bytes for text files (.json/.jsonl/.md), so they
// equal the git blob at the pinned sha whatever the checkout's core.autocrlf; raw bytes for the PDF.
// records: models/experiments = 1 per file; registry/predictions.jsonl = lines; runs/predictions.json
// = ledger predictions + conflicts; conflict check = conflicts; trial archaeology = Question-A
// studies; persistence literature = arms; evidence/index.json = entries; manuscript = null.
// Regenerate after any listed file changes (e.g. a manuscript edit + PDF rebuild).
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT = path.join(ROOT, "EXPORT.json");
const NEXT = ["cureallaka graph import (next round)"];

const bytesOf = (p) => { const b = fs.readFileSync(path.join(ROOT, p)); return /\.(json|jsonl|md)$/.test(p) ? Buffer.from(b.toString("utf8").replace(/\r\n/g, "\n"), "utf8") : b; };
const json = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), "utf8"));
const list = (dir) => fs.readdirSync(path.join(ROOT, dir)).filter((f) => f.endsWith(".json")).sort().map((f) => `${dir}/${f}`);
const slug = (p) => path.basename(p, path.extname(p));

function artifacts() {
  const A = [];
  const add = (id, p, schema, records, lane, consumers, description) => {
    const b = bytesOf(p);
    A.push({ id, path: p, schema, sha256: crypto.createHash("sha256").update(b).digest("hex"), bytes: b.length, records, lane, consumers, description });
  };
  for (const p of list("models")) add(`model-${slug(p)}`, p, "akasynth/model", 1, "literature", NEXT, `main-arm mechanism model: ${json(p).label ?? slug(p)}`);
  for (const p of list("blind/models")) add(`blind-model-${slug(p)}`, p, "akasynth/model", 1, "literature", NEXT, "frozen pre-2011 blind arm — never modify");
  for (const p of list("experiments")) add(`experiment-${slug(p)}`, p, "akasynth/experiment", 1, "design", NEXT, "discriminating experiment counted by the manuscript");
  for (const p of list("registry/experiments")) add(`registry-experiment-${slug(p)}`, p, "akasynth/experiment+provenance", 1, "design", NEXT, "post-manuscript experiment registration (verbatim fields; not in the manuscript's experiment count)");
  const nPred = fs.readFileSync(path.join(ROOT, "registry/predictions.jsonl"), "utf8").trimEnd().split("\n").length;
  add("predictions-v1", "registry/predictions.jsonl", "prediction/v1", nPred, "registry", NEXT, "ledger predictions, conflicts X1-X12 and the persistence battery as prediction/v1 lines (tools/predictions-export.mjs)");
  const led = json("runs/predictions.json");
  add("predictions-ledger", "runs/predictions.json", "akasynth/predictions-ledger", led.survivors.reduce((a, s) => a + s.predictions.length, 0) + led.anchor.predictions.length + led.conflicts.length, "registry", ["reference"], "machine-readable predictions ledger (survivors, anchor, conflicts with literature verdicts)");
  add("conflict-literature-check-2026-09-23", "runs/CONFLICT-LITERATURE-CHECK-2026-09-23.json", "akasynth/conflict-literature-check", json("runs/CONFLICT-LITERATURE-CHECK-2026-09-23.json").conflicts.length, "literature", ["reference"], "X1-X12 tested against post-2011 literature (verbatim quotes)");
  add("trial-archaeology-2026-09-25", "runs/TRIAL-ARCHAEOLOGY-2026-09-25.json", "akasynth/trial-archaeology/v1", json("runs/TRIAL-ARCHAEOLOGY-2026-09-25.json").A.studies.length, "literature", NEXT, "WP-6: VMAT2-inhibitor registry AE proxy test, preladenant akathisia records, akathisia-condition registry");
  add("persistence-battery-literature-2026-09-25", "runs/PERSISTENCE-BATTERY-LITERATURE-2026-09-25.json", "akasynth/persistence-literature/v1", json("runs/PERSISTENCE-BATTERY-LITERATURE-2026-09-25.json").arms.length, "literature", NEXT, "literature status of the post-withdrawal persistence battery (three arms, verbatim quotes)");
  add("evidence-index", "evidence/index.json", "akasynth/evidence-index", Object.keys(json("evidence/index.json")).length, "literature", ["reference"], "main-arm evidence records (resolvable identifiers)");
  // Round 4 (runs/HANDOFF-2026-10-01.md T5): the widened gate list and the persistence axis, so a
  // consuming wing can import the controls and the initiation-versus-maintenance field, not just
  // the models that carry them.
  add("phenotype-gates", "docs/PHENOTYPE-GATES.md", "markdown", 11, "literature", NEXT, "the phenotype gates G1-G11 (G7 carries epistemic PREDICTED, weight 0): claim, what it discriminates, grounding citation, falsifier");
  add("persistence-gates-2026-10-01", "runs/PERSISTENCE-GATES-2026-10-01.json", "akasynth/persistence-gates/v1", json("runs/PERSISTENCE-GATES-2026-10-01.json").arms.length, "literature", NEXT, "pre-registered screen of persistence-gate candidates C6-C12 with verbatim quotes and per-candidate verdicts");
  add("persistence-report", "runs/persistence-report.json", "akasynth/persistence-report/v1", json("runs/persistence-report.json").models.length, "registry", NEXT, "per-model persistence axis: predicts_outlasting_drug, role, provenance, carrying edges (tools/persistence-check.mjs)");
  add("models-freeze-2026-10-01", "runs/MODELS-FREEZE-2026-10-01.json", "akasynth/models-freeze/v1", Object.keys(json("runs/MODELS-FREEZE-2026-10-01.json").models).length, "registry", ["reference"], "sha256 freeze of the main model set, models-analogue and the gates doc at the end of run 4");
  add("manuscript-md", "docs/MANUSCRIPT.md", "markdown", null, "literature", ["reference"], "the paper (source)");
  add("manuscript-pdf", "docs/MANUSCRIPT.pdf", "pdf", null, "literature", ["reference"], "the paper (rendered by tools/print_report.py)");
  return A;
}

const sortKeys = (v) => Array.isArray(v) ? v.map(sortKeys) : v && typeof v === "object"
  ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortKeys(v[k])])) : v;

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  let text;
  try {
    text = JSON.stringify(sortKeys({ schema: "wing-export/v1", wing: "akasynth", generator: "tools/export-manifest.mjs",
      check: "node tools/export-manifest.mjs --check", artifacts: artifacts() }), null, 2) + "\n";
  } catch (e) { console.error(`EXPORT-MANIFEST: FAIL (${e.message})`); process.exit(1); }
  if (process.argv.includes("--check")) {
    const cur = fs.existsSync(OUT) ? fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") : "";
    if (cur !== text) { console.error("EXPORT-MANIFEST: STALE (run: node tools/export-manifest.mjs)"); process.exit(1); }
    console.log(`EXPORT-MANIFEST: OK (${JSON.parse(text).artifacts.length} artifacts, sha256 current)`);
  } else { fs.writeFileSync(OUT, text); console.log(`wrote EXPORT.json (${JSON.parse(text).artifacts.length} artifacts)`); }
}
