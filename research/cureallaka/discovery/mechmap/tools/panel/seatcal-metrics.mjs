// seatcal-metrics.mjs -- the arbiter-seat gate metrics (HANDOFF-2026-10-04 P5, T2 s4). Generated, never typed.
// For each candidate that has a run (runs/P0/seatcal/<slug>-verdicts.jsonl + <slug>-run.json; slug sol | sol-pro):
//   TF1 = FAITHFUL among the 24 POS (bar >= 0.80); TF2 = not FAITHFUL among the 24 NEG (bar >= 0.90);
//   caught per corruption type (DIR, ENT, REL, POL; bar >= 4 of 6). An item with no final state (the run
//   stopped) counts against both. Verdict PASS only with 48 final states, a COMPLETE run and every bar
//   met; a run stopped by effort or routing is BLOCKED; anything else FAIL.
// Spend = the seat ledger (runs/P0/ledger.json) phase "seatcal:<model>" at seats-v1.json prices.
//   node discovery/mechmap/tools/panel/seatcal-metrics.mjs [--check]   -> runs/P0/seatcal/metrics.json
import fs from "node:fs";
import path from "node:path";
import { RUNS, readJSONL, readJSON, fileSha256 } from "./lib.mjs";
import { loadSeats, LEDGER_FILE, candidateSlug } from "./v2lib.mjs";
import { OUT as CAL, TYPES, PER_TYPE } from "./make-tf-calibration.mjs";

// --root <dir>: test hook -- read <dir>/runs/P0/seatcal and <dir>/runs/P0/ledger.json, write metrics there
const rootArg = (() => { const i = process.argv.indexOf("--root"); return i >= 0 ? path.resolve(process.argv[i + 1]) : null; })();
const DIR = path.join(rootArg ? path.join(rootArg, "runs", "P0") : RUNS, "seatcal");
const LEDGER = rootArg ? path.join(rootArg, "runs", "P0", "ledger.json") : LEDGER_FILE;
const OUT = path.join(DIR, "metrics.json");
const r4 = (x) => Math.round(x * 1e4) / 1e4;

export function candidateMetrics(cal, rows, run, bars, spend) {
  const byId = new Map(rows.map((r) => [r.item_id, r]));
  const state = (id) => byId.get(id)?.final_state ?? null;
  const pos = cal.filter((c) => c.set === "POS"), neg = cal.filter((c) => c.set === "NEG");
  const posFaithful = pos.filter((c) => state(c.item_id) === "FAITHFUL").length;
  const negCaught = neg.filter((c) => state(c.item_id) && state(c.item_id) !== "FAITHFUL").length;
  const perType = Object.fromEntries(TYPES.map((t) => [t, neg.filter((c) => c.type === t && state(c.item_id) && state(c.item_id) !== "FAITHFUL").length]));
  const finalStates = [...pos, ...neg].filter((c) => state(c.item_id)).length;
  const TF1 = r4(posFaithful / pos.length), TF2 = r4(negCaught / neg.length);
  const bars_met = { TF1: TF1 >= bars.TF1_pos_faithful_min, TF2: TF2 >= bars.TF2_neg_not_faithful_min,
    per_type: TYPES.every((t) => perType[t] >= bars.per_type_caught_min_of_6) };
  const count = (pred) => rows.filter(pred).length;
  let verdict;
  if (run?.status === "BLOCKED_EFFORT") verdict = "BLOCKED (effort)";
  else if (run?.status === "BLOCKED_ROUTING") verdict = "BLOCKED (routing)";
  else verdict = run?.status === "COMPLETE" && finalStates === pos.length + neg.length && bars_met.TF1 && bars_met.TF2 && bars_met.per_type ? "PASS" : "FAIL";
  return {
    TF1, TF2, per_type_caught: perType, per_type_of: PER_TYPE, pos: pos.length, neg: neg.length, pos_faithful: posFaithful, neg_not_faithful: negCaught,
    final_states: finalStates, run_status: run?.status ?? "NOT_RUN", bars_met, verdict,
    states: ["FAITHFUL", "NOT_FAITHFUL", "CANNOT_DETERMINE"].reduce((o, s) => ((o[s] = count((r) => r.final_state === s)), o), {}),
    filtered: count((r) => r.arbiter?.filtered), quote_invalid: count((r) => r.arbiter?.quote_invalid), unparseable: count((r) => r.arbiter?.unparseable),
    retried: count((r) => (r.arbiter?.attempts ?? 1) > 1),
    served_models: [...new Set(rows.map((r) => r.arbiter?.served_model).filter(Boolean))].sort(),
    served_providers: [...new Set(rows.map((r) => r.arbiter?.served_provider).filter(Boolean))].sort(),
    spend_usd: spend,
  };
}

function main() {
  const seats = loadSeats();
  const cal = readJSONL(CAL).filter((c) => c.set === "POS" || c.set === "NEG");
  const ledger = fs.existsSync(LEDGER) ? readJSON(LEDGER) : { phases: {} };
  const out = { schema: "mechmap/p0-seatcal-metrics/v1", calibration_file: "runs/P0/seatcal/calibration-tf-v1.jsonl", calibration_sha256: fileSha256(CAL),
    bars: seats.calibration.bars, order: seats.selection.order, candidates: {} };
  for (const model of seats.selection.order) {
    const slug = candidateSlug(model);
    const vf = path.join(DIR, `${slug}-verdicts.jsonl`), rf = path.join(DIR, `${slug}-run.json`);
    if (!fs.existsSync(rf) && !fs.existsSync(vf)) { out.candidates[model] = { verdict: "NOT_RUN" }; continue; }
    const rows = fs.existsSync(vf) ? readJSONL(vf) : [];
    const run = fs.existsSync(rf) ? readJSON(rf) : null;
    const ph = ledger.phases?.[`seatcal:${model}`] ?? {};
    out.candidates[model] = candidateMetrics(cal, rows, run, seats.calibration.bars,
      { seat_ledger: r4(ph.costUsd ?? 0), openrouter_reported: r4(ph.openrouter_cost_usd ?? 0), calls: ph.calls ?? 0, void_calls: ph.void_calls ?? 0,
        cap: seats.calibration.spend_cap_usd[model] });
  }
  const text = JSON.stringify(out, null, 2) + "\n";
  if (process.argv.includes("--check")) {
    const ok = fs.existsSync(OUT) && fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") === text;
    console.log(ok ? "check OK" : "check FAILED: metrics.json is stale"); process.exit(ok ? 0 : 1);
  }
  fs.writeFileSync(OUT, text);
  console.log(JSON.stringify(Object.fromEntries(Object.entries(out.candidates).map(([m, c]) => [m, c.verdict === "NOT_RUN" ? "NOT_RUN" :
    { TF1: c.TF1, TF2: c.TF2, per_type: c.per_type_caught, final_states: c.final_states, spend: c.spend_usd.seat_ledger, verdict: c.verdict }]))));
}
if (process.argv[1] && path.resolve(process.argv[1]).toLowerCase().endsWith("seatcal-metrics.mjs")) main();
