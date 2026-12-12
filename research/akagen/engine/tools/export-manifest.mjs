#!/usr/bin/env node
// export-manifest.mjs — handoff 2026-09-25 T5: EXPORT.json at the wing root, the
// `wing-export/v1` manifest (brief Appendix A.4). It lists the ONLY akagen files
// other wings may import next round, each with sha256, byte count and record
// count, so a consumer can verify an artifact at the pinned sha before use.
//
// sha256 and bytes are of the LF-normalized file content — the git blob under
// core.autocrlf — so `git show <sha>:<path> | sha256sum` reproduces them on any
// checkout. Records are counted by a stated rule per artifact (below). Every
// akagen artifact is HYPOTHESIS-lane: `model-recall` = generated hypotheses, not
// evidence; `registry` = registered questions, not results (AGENTS.md 1, 5).
// Deterministic; no wall-clock timestamp.
//
//   node engine/tools/export-manifest.mjs           # write EXPORT.json
//   node engine/tools/export-manifest.mjs --check   # exit 1 if stale
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { stable } from "./operationalize_tests.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");
const OUT = path.join(WING, "EXPORT.json");
const J = (s) => JSON.parse(s);

// id, path, schema, lane, records rule, consumers, description
export const ARTIFACTS = [
  ["families", "engine/ledger/families.json", (d) => J(d).version, "model-recall", (d) => J(d).families.length,
    ["cureallaka graph import (next round)"], "142 mechanism families pooled from the OE ensemble runs; model-consistency registry, not evidence"],
  ["hypotheses", "engine/ledger/hypotheses.json", (d) => J(d).version, "model-recall", (d) => J(d).hypotheses.length,
    ["cureallaka graph import (next round)"], "per-family lifecycle status (proposed/replicated/contested) + flags; model-consistency bookkeeping"],
  ["explananda", "engine/ledger/explananda.json", (d) => J(d).version, "design", (d) => J(d).explananda.length,
    ["cureallaka graph import (next round)"], "the 17 explananda (S-/P-/T-/X-) the ensemble was asked about; the question set, not findings"],
  ["kill-conditions", "engine/ledger/kill_conditions.json", () => "akagen-kill-conditions/1", "model-recall", (d) => Object.keys(J(d).families).length,
    ["cureallaka graph import: hypothesis-node kill conditions (next round)"], "per family, every verbatim source-stated falsification test with triage class and PRED id"],
  ["gated-mappings", "engine/ledger/gated_mappings.json", () => "akagen-gated-mappings/1", "model-recall", (d) => J(d).length,
    ["cureallaka consensus-vs-gated follow-up (next round)"], "family → gated-target mapping decisions used by the consensus-vs-gated test"],
  ["test-triage-2026-09-23", "runs/TEST-TRIAGE-2026-09-23.json", () => "akagen-test-triage/5", "model-recall", (d) => J(d).inputs.claims,
    ["cureallaka double-coding comparison (next round)"], "697 source-stated tests classified by keyword rules v5; 326 corpus-answerable"],
  ["predictions-2026-09-25", "runs/PREDICTIONS-2026-09-25/predictions.jsonl", () => "prediction/v1", "registry", (d) => d.split("\n").filter((l) => l.trim()).length,
    ["cureallaka oracle registration + evaluation (next round)", "cureallaka double-coding comparison (next round)"], "326 corpus-answerable tests registered as prediction/v1, each with a corpus-query/v1 or a reason code"],
  ["family-specificity-2026-09-25", "runs/FAMILY-SPECIFICITY-2026-09-25.json", () => "akagen-family-specificity/1", "model-recall", (d) => J(d).families.length,
    ["owner review; cureallaka graph import (next round)"], "per family breadth across explananda; persistent explananda first; model-consistency only"],
  ["consensus-vs-gated-2026-09-23", "runs/CONSENSUS-VS-GATED-2026-09-23.json", () => "akagen-consensus-vs-gated/1", "model-recall", (d) => J(d).per_family.length,
    ["owner review"], "model consensus vs gated literature targets (20/142 mapped; Fisher p 0.47, no power); not a discrimination"],
];

export function build() {
  const artifacts = ARTIFACTS.map(([id, p, schema, lane, records, consumers, description]) => {
    const text = fs.readFileSync(path.join(WING, p), "utf8").replace(/\r\n/g, "\n");
    const buf = Buffer.from(text, "utf8");
    return { id, path: p, schema: schema(text), sha256: crypto.createHash("sha256").update(buf).digest("hex"),
      bytes: buf.length, records: records(text), lane, consumers, description };
  });
  const doc = { schema: "wing-export/v1", wing: "akagen", generator: "engine/tools/export-manifest.mjs",
    check: "node engine/tools/export-manifest.mjs --check", artifacts };
  return JSON.stringify(JSON.parse(stable(doc)), null, 1) + "\n"; // sort_keys (Appendix A)
}

function main() {
  const out = build();
  if (process.argv.includes("--check")) {
    const cur = fs.existsSync(OUT) ? fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") : null;
    console.log(cur === out ? "up to date" : "STALE: EXPORT.json");
    process.exit(cur === out ? 0 : 1);
  }
  fs.writeFileSync(OUT, out);
  const d = JSON.parse(out);
  console.log(d.artifacts.map((a) => `${a.id} ${a.records} ${a.sha256.slice(0, 12)}`).join("\n"));
  console.log("wrote EXPORT.json");
}
const IS_MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (IS_MAIN) main();
