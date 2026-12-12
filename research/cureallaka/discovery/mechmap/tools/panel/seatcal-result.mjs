// seatcal-result.mjs -- write the arbiter-seat gate result into registry/seats-v1.json (HANDOFF-2026-10-04 P5, T2 s6).
// Generated from runs/P0/seatcal/metrics.json, never typed. P5 order: the first candidate in
// seats.selection.order whose verdict is PASS becomes seats.arbiter (its candidate entry copied, plus
// router_tier "frontier"); later candidates run only if earlier ones fail; with no PASS the incumbent
// (openai/gpt-6-astra) stays. calibration.results gets TF1, TF2, per-type catches, spend and verdict per
// candidate. Targeted text edits keep the file's layout; the result is re-parsed and checked.
//   node discovery/mechmap/tools/panel/seatcal-result.mjs [--check]
import fs from "node:fs";
import path from "node:path";
import { RUNS, readJSON } from "./lib.mjs";
import { SEATS_FILE } from "./v2lib.mjs";

// --root <dir>: test hook -- read <dir>/runs/P0/seatcal/metrics.json and edit <dir>/registry/seats-v1.json
const rootArg = (() => { const i = process.argv.indexOf("--root"); return i >= 0 ? path.resolve(process.argv[i + 1]) : null; })();
const SEATS = rootArg ? path.join(rootArg, "registry", "seats-v1.json") : SEATS_FILE;
const metrics = readJSON(path.join(rootArg ? path.join(rootArg, "runs", "P0") : RUNS, "seatcal", "metrics.json"));
let text = fs.readFileSync(SEATS, "utf8").replace(/\r\n/g, "\n");
const seats = JSON.parse(text);
const order = seats.selection.order;
let chosen = null;
for (const m of order) {
  const v = metrics.candidates[m]?.verdict ?? "NOT_RUN";
  if (v === "PASS") { chosen = m; break; }
  if (v === "NOT_RUN") { console.error(`gate unfinished: ${m} has not run and no earlier candidate passed`); process.exit(2); }
}
const results = {};
for (const m of order) {
  const c = metrics.candidates[m];
  results[m] = !c || c.verdict === "NOT_RUN"
    ? { verdict: "NOT_RUN", reason: chosen && order.indexOf(m) > order.indexOf(chosen) ? `not run: ${chosen} passed first (P5)` : "not run" }
    : { TF1: c.TF1, TF2: c.TF2, per_type_caught: c.per_type_caught, final_states: c.final_states, spend_usd: c.spend_usd.seat_ledger, verdict: c.verdict };
}
const entry = chosen
  ? { ...seats.arbiter_candidates.find((x) => x.model === chosen), router_tier: "frontier", selected_by: "calibration gate, HANDOFF-2026-10-04 T2 (runs/P0/seatcal/metrics.json)" }
  : { ...seats.arbiter_incumbent, selected_by: "incumbent: no candidate passed the calibration gate (P5 step 3)" };
const registered = chosen ?? seats.arbiter_incumbent.model;
const reps = [
  [/\n    "arbiter": (null|\{.*\})\n/, `\n    "arbiter": ${JSON.stringify(entry)}\n`],
  [/\n    "results": (null|\{.*\})\n/, `\n    "results": ${JSON.stringify(results)}\n`],
  [/\n  "status": "[^"\n]*",\n/, `\n  "status": "DRAFT: arbiter set by the calibration gate (HANDOFF-2026-10-04 T2): ${registered}",\n`],
];
for (const [re, rep] of reps) {
  if (!re.test(text)) { console.error(`seats-v1.json: pattern not found ${re}`); process.exit(1); }
  text = text.replace(re, () => rep);
}
const after = JSON.parse(text);
if (after.seats.arbiter?.model !== registered || !after.calibration.results) { console.error("seats-v1.json edit failed"); process.exit(1); }
if (process.argv.includes("--check")) {
  const ok = fs.readFileSync(SEATS, "utf8").replace(/\r\n/g, "\n") === text;
  console.log(ok ? "check OK" : "check FAILED: seats-v1.json result is stale"); process.exit(ok ? 0 : 1);
}
fs.writeFileSync(SEATS, text);
console.log(JSON.stringify({ registered_arbiter: registered, results: Object.fromEntries(Object.entries(results).map(([m, r]) => [m, r.verdict])) }));
