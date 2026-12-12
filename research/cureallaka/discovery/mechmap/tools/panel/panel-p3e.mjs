// The P3e panel driver (discovery/mechmap/HANDOFF-2026-10-08d P1, P5, P6, P7). MM_RUN=P3E only. P3d's driver
// (tools/panel/panel-p3d.mjs) with box A10's runs: J1 and J2 from registry/seats-v1.json through panel-v2.mjs's
// judgeSeat; seat S from registry/seats-v2.json, the candidate P3b's seat gate selected (runs/P3B/seat-gate.json
// `selected`), through p3blib.mjs; the per-item runners are panel-p3b.mjs's and the queue, seat checks and runners
// panel-p3c.mjs's, all imported unchanged. Seat ledger runs/P3E/ledger.json, one phase per run; box A10 sub-caps:
//   readout-review-v5   task readout-review-v2: J1 on every item; J2 on J1's SAME_DIRECTION / OPPOSITE_DIRECTION answers;
//                       S on J2's content-filter abstentions; $2
//   r3e-judging         task statement-check-v5: J1 and J2, S on J2's abstentions (CLEARED only when J1 and J2, or J1
//                       and S in J2's place, return SUPPORTED); the new statements, then the re-rendered ones, in P6's
//                       order, so a cap stop leaves the later ones; $6
//   s-audit             S alone, on the 60 drawn items with the prompt and slots J2 received; clears nothing; $0.5
//   r3e-diagnostic      as r3e-judging; $0.5
// Verdict tables (ids, enums, hashes, costs; no text) under runs/P3E/; raw answers under work/raw/p3e-<run>/ (gitignored).
// One router run at a time (P1): refuses to start while any MM/work/*.pid (or the schema panel's pid) names a live
// process; while running it writes its pid to work/panel-p3e.pid and removes it at the end. No seat may be a Fable model.
//
// Run from the cureallaka root:
//   MM_RUN=P3E node discovery/mechmap/tools/panel/panel-p3e.mjs --name <run> [--concurrency 4] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, MM, ROUTER_MJS, readJSON, readJSONL } from "./lib.mjs";
import { loadSeats, seatConfig, TASKS, readPrompt, buildPrompt, SeatLedger } from "./v2lib.mjs";
import { StopRun } from "./panel-v2.mjs";
import { runQueueP3a } from "./panel-p3a.mjs";
import { runSOnly, runBothS, runReadout } from "./panel-p3b.mjs";
import { loadSeats2, seatSConfig } from "./p3blib.mjs";
import { busyPids } from "./r3c_extract.mjs";
import { seatsFor, RUNNERS } from "./panel-p3c.mjs";

// Box A10 (HANDOFF-2026-10-08d §1.4); each cap is checked against the registry.
export const BOX_A10 = { "readout-review-v5": 2, "r3e-judging": 6, "s-audit": 0.5, "r3e-diagnostic": 0.5 };
export const BOX_A10_TOTAL = 9;
export const PID_FILE = path.join(WORK, "panel-p3e.pid");

export function runSpecs(reg = REGISTRY) {
  const sl = readJSON(path.join(reg, "r3-slice-v4.json"));
  const c = sl.caps_usd;
  if (c.readout_review !== BOX_A10["readout-review-v5"] || !String(sl.readout_review).includes("cap $2")) throw new Error("readout-review-v5 cap: registry vs box A10");
  if (c.r3_judging_and_rerender !== BOX_A10["r3e-judging"] || sl.gate.cap_usd !== BOX_A10["r3e-judging"]) throw new Error("R3 judging cap: r3-slice-v4.json vs box A10");
  if (c.seat_s_audit !== BOX_A10["s-audit"]) throw new Error("S audit cap: r3-slice-v4.json vs box A10");
  if (c.diagnostic !== BOX_A10["r3e-diagnostic"]) throw new Error("diagnostic cap: r3-slice-v4.json vs box A10");
  if (Object.values(BOX_A10).reduce((a, b) => a + b, 0) > BOX_A10_TOTAL) throw new Error("box A10 sub-caps exceed $9");
  return {
    "readout-review-v5": { task: "readout-review-v2", items: "readout-review-v5", mode: "readout", out: "readout-review" },
    "r3e-judging": { task: "statement-check-v5", items: "r3e-judging", mode: "both-s", out: "r3-judging" },
    "s-audit": { task: "statement-check-v5", items: "s-audit-p3e", mode: "s-only", out: "s-audit" },
    "r3e-diagnostic": { task: "statement-check-v5", items: "r3e-diagnostic", mode: "both-s", out: "r3-diagnostic" },
  };
}

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (RUN_NAME !== "P3E") { console.error("MM_RUN=P3E required"); process.exit(2); }
  const specs = runSpecs();
  const name = get("--name");
  const spec = specs[name];
  if (!spec) { console.error(`--name one of ${Object.keys(specs).join(", ")}`); process.exit(2); }
  const seats = loadSeats(), seats2 = loadSeats2();
  const ledger = new SeatLedger();
  const cfgs = seatsFor(spec, seats, seats2);
  const phase = name, outDir = path.join(RUNS, spec.out), rawName = `p3e-${name}`, cap = BOX_A10[name];
  const items = readJSONL(path.join(ITEMS_DIR, `${spec.items}.jsonl`)).filter((it) => it.task === spec.task);
  const ctx = { mode: "panel", seats, ledger, task: spec.task, phase, cap, cfgs, tpl: readPrompt(TASKS[spec.task].prompt),
    outPath: path.join(outDir, "verdicts.jsonl"), rawBase: path.join(RAW_DIR, rawName) };
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of items) {
      const p = buildPrompt(ctx.task, it, ctx.tpl);
      for (const c of Object.values(cfgs)) worst += SeatLedger.worstCase(c, p);
    }
    console.log(JSON.stringify({ dry_run: name, phase, task: ctx.task, rule: spec.mode, items: items.length,
      seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])),
      worst_case_usd_all_seats_every_item: Math.round(worst * 100) / 100, spent_in_phase: ledger.spent(phase), cap }));
    return;
  }
  // P1: the router reads TIER_* at import; set them from the seat files first ("expensive" carries seat S).
  process.env.TIER_CHEAP = seats.seats.j1.model;
  process.env.TIER_MID = seats.seats.j2.model;
  process.env.TIER_FRONTIER = seats.seats.arbiter.model;
  process.env.TIER_EXPENSIVE = cfgs.s.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.cheap.model !== seats.seats.j1.model || router.TIERS.mid.model !== seats.seats.j2.model
    || router.TIERS.expensive.model !== cfgs.s.model) throw new Error("router tiers do not match the seat files");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  const others = busyPids();
  if (others.length) throw new Error(`another panel or the extractor is running (${others.join(", ")}); one at a time`);
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  const hbFile = path.join(WORK, `${rawName}.heartbeat.json`);
  let n = 0;
  const beat = (last) => fs.writeFileSync(hbFile, JSON.stringify({ pid: process.pid, run: name, phase, rows_this_process: n, items: items.length,
    phase_spend_usd: Math.round(ledger.spent(phase) * 1e4) / 1e4, cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`panel-p3e: ${name} task=${ctx.task} rule=${spec.mode} items=${items.length} spent=$${ledger.spent(phase).toFixed(4)} cap=$${cap}\n`);
  let status = { run: name, phase, task: ctx.task, rule: spec.mode, seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])), items: items.length };
  try {
    const done = await runQueueP3a(ctx, items, RUNNERS[spec.mode], { concurrency: Math.max(1, Number(get("--concurrency", "4")) || 4),
      onRow: (row) => { n++; beat(row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state ?? (row.abstained ? "ABSTAINED" : row.s?.verdict)} phase=$${ledger.spent(phase).toFixed(4)}\n`); } });
    status = { ...status, status: done.size === items.length ? "COMPLETE" : "INCOMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-p3e: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  ledger.save();
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, "run.json"), JSON.stringify(status, null, 2) + "\n");
  beat("END");
  try { if (Number(fs.readFileSync(PID_FILE, "utf8").trim()) === process.pid) fs.unlinkSync(PID_FILE); } catch { /* gone */ }
  process.stderr.write(`panel-p3e: ${status.status} ${name} phase spend $${ledger.spent(phase).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
