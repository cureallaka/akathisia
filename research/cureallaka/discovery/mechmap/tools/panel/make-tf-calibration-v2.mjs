// make-tf-calibration-v2.mjs -- the corrected seat-gate set of amendment 2 (registry/seatcal-amendment-2.json): every POS and
// NEG row of runs/P0/seatcal/calibration-tf-v1.jsonl whose audit decision (runs/P0/seatcal/audit-v1.jsonl) is KEEP.
// Excluded rows are dropped, never relabelled. Generated, never typed; no text.
//   node discovery/mechmap/tools/panel/make-tf-calibration-v2.mjs [--check]   -> runs/P0/seatcal/calibration-tf-v2.jsonl
import fs from "node:fs";
import path from "node:path";
import { RUNS, ROOT, readJSONL, sha256 } from "./lib.mjs";
import { OUT as CAL_V1 } from "./make-tf-calibration.mjs";

export const AUDIT = path.join(RUNS, "seatcal", "audit-v1.jsonl");
export const OUT = path.join(RUNS, "seatcal", "calibration-tf-v2.jsonl");

export function buildV2(cal, audit) {
  const a = new Map(audit.map((r) => [r.item_id, r]));
  const rows = cal.filter((c) => c.set === "POS" || c.set === "NEG");
  for (const c of rows) if (!a.has(c.item_id)) throw new Error(`no audit row for ${c.item_id}`);
  return rows.filter((c) => a.get(c.item_id).decision === "KEEP").map((c) => ({ ...c, audit: "KEEP" }));
}

function main() {
  const v2 = buildV2(readJSONL(CAL_V1), readJSONL(AUDIT));
  const text = v2.map((r) => JSON.stringify(r)).join("\n") + "\n";
  if (process.argv.includes("--check")) {
    const ok = fs.existsSync(OUT) && fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") === text;
    console.log(ok ? "check OK" : "check FAILED: calibration-tf-v2.jsonl differs from a fresh build"); process.exit(ok ? 0 : 1);
  }
  fs.writeFileSync(OUT, text);
  const by = v2.reduce((o, r) => { const k = r.set + (r.type ? ":" + r.type : ""); o[k] = (o[k] ?? 0) + 1; return o; }, {});
  console.log(JSON.stringify({ wrote: path.relative(ROOT, OUT).replace(/\\/g, "/"), rows: v2.length, by_set_type: by, sha256: sha256(text) }));
}
if (process.argv[1] && path.resolve(process.argv[1]).toLowerCase().endsWith("make-tf-calibration-v2.mjs")) main();
