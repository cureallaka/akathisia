// seatcal-a1-result.mjs -- metrics and P5 result of the gate re-run under amendment 1 (registry/seatcal-amendment-1.json).
// Generated, never typed. The re-run candidate (openai/gpt-6.1-sol) is scored from runs/P0/seatcal-a1/; openai/gpt-6.1-sol-pro
// keeps its complete SEATCAL result (runs/P0/seatcal/metrics.json), as the amendment states. P5 order: the first candidate
// with verdict PASS is the arbiter; with none, openai/gpt-6-astra stays.
// Writes runs/P0/seatcal-a1/metrics.json and the amendment file's "result"; touches registry/seats-v1.json only when
// the registered arbiter changes (seats.arbiter, calibration.results_amendment_1).
//   node discovery/mechmap/tools/panel/seatcal-a1-result.mjs [--check]
import fs from "node:fs";
import path from "node:path";
import { RUNS, readJSON, readJSONL, fileSha256 } from "./lib.mjs";
import { loadSeats, SEATS_FILE, LEDGER_FILE, candidateSlug } from "./v2lib.mjs";
import { OUT as CAL } from "./make-tf-calibration.mjs";
import { candidateMetrics } from "./seatcal-metrics.mjs";
import { AMENDMENT_FILE, GATE_DIR, PHASE } from "./seatcal-a1.mjs";

const CHECK = process.argv.includes("--check");
const r4 = (x) => Math.round(x * 1e4) / 1e4;
const seats = loadSeats(), amend = readJSON(AMENDMENT_FILE);
const cal = readJSONL(CAL).filter((c) => c.set === "POS" || c.set === "NEG");
const ledger = readJSON(LEDGER_FILE);
const first = readJSON(path.join(RUNS, "seatcal", "metrics.json"));

const candidates = {};
for (const model of seats.selection.order) {
  if (amend.rerun.candidates.includes(model)) {
    const slug = candidateSlug(model);
    const vf = path.join(GATE_DIR, `${slug}-verdicts.jsonl`), rf = path.join(GATE_DIR, `${slug}-run.json`);
    if (!fs.existsSync(rf)) { console.error(`re-run of ${model} has not finished (${path.basename(rf)} missing)`); process.exit(2); }
    const ph = ledger.phases?.[PHASE(model)] ?? {}, prior = ledger.phases?.[`seatcal:${model}`] ?? {};
    candidates[model] = { source: "SEATCAL-A1 re-run", ...candidateMetrics(cal, fs.existsSync(vf) ? readJSONL(vf) : [], readJSON(rf), seats.calibration.bars,
      { seat_ledger: r4(ph.costUsd ?? 0), openrouter_reported: r4(ph.openrouter_cost_usd ?? 0), calls: ph.calls ?? 0, void_calls: ph.void_calls ?? 0,
        prior_seatcal_spend: r4(prior.costUsd ?? 0), cap_cumulative: seats.calibration.spend_cap_usd[model] }) };
  } else {
    const c = first.candidates[model];
    candidates[model] = { source: "SEATCAL (standing; not re-run under amendment 1)", ...c };
  }
}
let chosen = null;
for (const m of seats.selection.order) { if (candidates[m]?.verdict === "PASS") { chosen = m; break; } }
const registered = chosen ?? seats.arbiter_incumbent.model;
const metrics = { schema: "mechmap/p0-seatcal-metrics/v1", amendment: "SEATCAL-A1", calibration_file: "runs/P0/seatcal/calibration-tf-v1.jsonl",
  calibration_sha256: fileSha256(CAL), bars: seats.calibration.bars, order: seats.selection.order, candidates, registered_arbiter: registered };
const metricsText = JSON.stringify(metrics, null, 2) + "\n";
const summary = Object.fromEntries(Object.entries(candidates).map(([m, c]) => [m, { source: c.source, TF1: c.TF1, TF2: c.TF2,
  per_type_caught: c.per_type_caught, final_states: c.final_states, spend_usd: c.spend_usd?.seat_ledger, verdict: c.verdict }]));
const result = { registered_arbiter: registered, candidates: summary, metrics: "runs/P0/seatcal-a1/metrics.json" };

// amendment file: replace the "result" line in place (layout kept)
let atext = fs.readFileSync(AMENDMENT_FILE, "utf8").replace(/\r\n/g, "\n");
const are = /\n  "result": (null|\{.*\})\n/;
if (!are.test(atext)) { console.error("amendment file: result line not found"); process.exit(1); }
atext = atext.replace(are, () => `\n  "result": ${JSON.stringify(result)}\n`);
JSON.parse(atext);

// seats-v1.json only when the arbiter changes
let stext = fs.readFileSync(SEATS_FILE, "utf8").replace(/\r\n/g, "\n"), seatsChanged = false;
if (registered !== seats.seats.arbiter.model) {
  const entry = { ...seats.arbiter_candidates.find((x) => x.model === registered), router_tier: "frontier",
    price_usd_per_mtok: amend.prices_usd_per_mtok[registered],
    served_check: "amendment 1 (registry/seatcal-amendment-1.json): cache reads and writes priced",
    selected_by: "calibration gate re-run under amendment 1 (REGISTRATION-SEATCAL-A1; runs/P0/seatcal-a1/metrics.json)" };
  const reps = [
    [/\n    "arbiter": (null|\{.*\})\n/, `\n    "arbiter": ${JSON.stringify(entry)}\n`],
    [/\n  "status": "[^"\n]*",\n/, `\n  "status": "DRAFT: arbiter set by the calibration gate re-run under amendment 1: ${registered}",\n`],
  ];
  for (const [re, rep] of reps) { if (!re.test(stext)) { console.error(`seats-v1.json: pattern not found ${re}`); process.exit(1); } stext = stext.replace(re, () => rep); }
  if (!/"results_amendment_1"/.test(stext)) stext = stext.replace(/\n    "results": (\{.*\})\n/, (m0, r) => `\n    "results": ${r},\n    "results_amendment_1": ${JSON.stringify(summary)}\n`);
  if (JSON.parse(stext).seats.arbiter.model !== registered) { console.error("seats-v1.json edit failed"); process.exit(1); }
  seatsChanged = true;
}
const files = [[path.join(GATE_DIR, "metrics.json"), metricsText], [AMENDMENT_FILE, atext], ...(seatsChanged ? [[SEATS_FILE, stext]] : [])];
if (CHECK) {
  const stale = files.filter(([f, t]) => !fs.existsSync(f) || fs.readFileSync(f, "utf8").replace(/\r\n/g, "\n") !== t).map(([f]) => path.basename(f));
  console.log(stale.length ? `check FAILED: stale ${stale.join(", ")}` : "check OK"); process.exit(stale.length ? 1 : 0);
}
for (const [f, t] of files) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, t); }
console.log(JSON.stringify({ registered_arbiter: registered, seats_changed: seatsChanged, verdicts: Object.fromEntries(Object.entries(summary).map(([m, c]) => [m, `${c.verdict} (${c.source.split(" ")[0]})`])) }));
