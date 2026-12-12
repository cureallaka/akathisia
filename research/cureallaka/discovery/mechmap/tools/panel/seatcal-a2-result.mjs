// seatcal-a2-result.mjs -- result of the gate under amendment 2 (registry/seatcal-amendment-2.json). Generated, never typed.
// Fresh runs (runs/P0/seatcal-a2/) are scored with metricsA2 on the corrected set; P5 order: the first candidate that
// passes is the arbiter; a later candidate counts only if it was run; with no PASS, openai/gpt-6-astra stays. The earlier
// complete runs re-scored on the corrected set are reported as a sensitivity check and never used for the decision.
// Writes runs/P0/seatcal-a2/metrics.json and the amendment file's "result"; touches registry/seats-v1.json only when the
// registered arbiter changes (seats.arbiter, calibration.results_amendment_2, status).
//   node discovery/mechmap/tools/panel/seatcal-a2-result.mjs [--check]
import fs from "node:fs";
import path from "node:path";
import { RUNS, readJSON, readJSONL, fileSha256 } from "./lib.mjs";
import { loadSeats, SEATS_FILE, LEDGER_FILE, candidateSlug } from "./v2lib.mjs";
import { OUT as CAL_V2 } from "./make-tf-calibration-v2.mjs";
import { metricsA2, AMENDMENT2_FILE, AMENDMENT1_FILE, GATE2_DIR, PHASE2 } from "./seatcal-a2.mjs";

const CHECK = process.argv.includes("--check");
const r4 = (x) => Math.round(x * 1e4) / 1e4;
const seats = loadSeats(), a1 = readJSON(AMENDMENT1_FILE);
const cal = readJSONL(CAL_V2), ledger = readJSON(LEDGER_FILE);
const order = seats.selection.order;
const fresh = {};
for (const m of order) {
  const slug = candidateSlug(m), rf = path.join(GATE2_DIR, `${slug}-run.json`), vf = path.join(GATE2_DIR, `${slug}-verdicts.jsonl`);
  if (!fs.existsSync(rf)) { fresh[m] = { verdict: "NOT_RUN" }; continue; }
  const ph = ledger.phases?.[PHASE2(m)] ?? {};
  fresh[m] = metricsA2(cal, fs.existsSync(vf) ? readJSONL(vf) : [], readJSON(rf),
    { seat_ledger: r4(ph.costUsd ?? 0), openrouter_reported: r4(ph.openrouter_cost_usd ?? 0), calls: ph.calls ?? 0, void_calls: ph.void_calls ?? 0 });
}
let chosen = null;
for (const m of order) {
  if (fresh[m].verdict === "PASS") { chosen = m; break; }
  if (fresh[m].verdict === "NOT_RUN") { console.error(`gate unfinished: ${m} has not run and no earlier candidate passed`); process.exit(2); }
}
const registered = chosen ?? seats.arbiter_incumbent.model;
const sensitivity = {
  "openai/gpt-6.1-sol (SEATCAL-A1 run)": metricsA2(cal, readJSONL(path.join(RUNS, "seatcal-a1", "sol-verdicts.jsonl")), readJSON(path.join(RUNS, "seatcal-a1", "sol-run.json")), null),
  "openai/gpt-6.1-sol-pro (SEATCAL run)": metricsA2(cal, readJSONL(path.join(RUNS, "seatcal", "sol-pro-verdicts.jsonl")), readJSON(path.join(RUNS, "seatcal", "sol-pro-run.json")), null),
};
const metrics = { schema: "mechmap/p0-seatcal-metrics/v1", amendment: "SEATCAL-A2", calibration_file: "runs/P0/seatcal/calibration-tf-v2.jsonl",
  calibration_sha256: fileSha256(CAL_V2), order, candidates: fresh, registered_arbiter: registered,
  sensitivity_earlier_runs_rescored: Object.fromEntries(Object.entries(sensitivity).map(([k, v]) => [k, { TF1: v.TF1, TF2: v.TF2, per_type: v.per_type, verdict_if_scored: v.verdict }])) };
const summary = Object.fromEntries(order.map((m) => [m, fresh[m].verdict === "NOT_RUN" ? { verdict: "NOT_RUN", reason: chosen ? `not run: ${chosen} passed first (P5)` : "not run" }
  : { TF1: fresh[m].TF1, TF2: fresh[m].TF2, per_type: fresh[m].per_type, final_states: fresh[m].final_states, spend_usd: fresh[m].spend_usd.seat_ledger, verdict: fresh[m].verdict }]));
const result = { registered_arbiter: registered, candidates: summary, metrics: "runs/P0/seatcal-a2/metrics.json" };
let atext = fs.readFileSync(AMENDMENT2_FILE, "utf8").replace(/\r\n/g, "\n");
const are = /\n  "result": (null|\{.*\})\n/;
if (!are.test(atext)) { console.error("amendment-2 file: result line not found"); process.exit(1); }
atext = atext.replace(are, () => `\n  "result": ${JSON.stringify(result)}\n`); JSON.parse(atext);
let stext = fs.readFileSync(SEATS_FILE, "utf8").replace(/\r\n/g, "\n"), seatsChanged = false;
if (registered !== seats.seats.arbiter.model) {
  const entry = { ...seats.arbiter_candidates.find((x) => x.model === registered), router_tier: "frontier",
    price_usd_per_mtok: a1.prices_usd_per_mtok[registered], served_check: "amendment 1 (registry/seatcal-amendment-1.json): cache reads and writes priced",
    selected_by: "calibration gate under amendment 2 (REGISTRATION-SEATCAL-A2; runs/P0/seatcal-a2/metrics.json)" };
  const reps = [[/\n    "arbiter": (null|\{.*\})\n/, `\n    "arbiter": ${JSON.stringify(entry)}\n`],
    [/\n  "status": "[^"\n]*",\n/, `\n  "status": "DRAFT: arbiter set by the calibration gate under amendment 2: ${registered}",\n`]];
  for (const [re, rep] of reps) { if (!re.test(stext)) { console.error(`seats-v1.json: pattern not found ${re}`); process.exit(1); } stext = stext.replace(re, () => rep); }
  if (!/"results_amendment_2"/.test(stext)) stext = stext.replace(/\n    "results": (\{.*\})\n/, (m0, r) => `\n    "results": ${r},\n    "results_amendment_2": ${JSON.stringify(summary)}\n`);
  if (!/"results_amendment_2"/.test(stext)) { console.error("seats-v1.json: results line not found"); process.exit(1); }
  if (JSON.parse(stext).seats.arbiter.model !== registered) { console.error("seats-v1.json edit failed"); process.exit(1); }
  seatsChanged = true;
}
const files = [[path.join(GATE2_DIR, "metrics.json"), JSON.stringify(metrics, null, 2) + "\n"], [AMENDMENT2_FILE, atext], ...(seatsChanged ? [[SEATS_FILE, stext]] : [])];
if (CHECK) {
  const stale = files.filter(([f, t]) => !fs.existsSync(f) || fs.readFileSync(f, "utf8").replace(/\r\n/g, "\n") !== t).map(([f]) => path.basename(f));
  console.log(stale.length ? `check FAILED: stale ${stale.join(", ")}` : "check OK"); process.exit(stale.length ? 1 : 0);
}
for (const [f, t] of files) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, t); }
console.log(JSON.stringify({ registered_arbiter: registered, seats_changed: seatsChanged, verdicts: Object.fromEntries(order.map((m) => [m, summary[m].verdict])) }));
