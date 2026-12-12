// The P5O V-A panel driver (discovery/mechmap/HANDOFF-2026-10-11b P3, T3 s2; written before registration P5O). MM_RUN=P5O
// only. One run, V-A judging, phase "va" of the seat ledger runs/P5O/ledger.json under box A15's cap ($8; it must equal
// validation-v1.json va.cap_usd), on work/items/p5o-va.jsonl (tools/panel/items_p5o.py), task statement-check-v5:
//   R1-SIGNOR and R2  J1, J2 and the arbiter on splits (G0's combine; a J2 content-filter abstention goes to the arbiter,
//                     seats-v2.json substitute.clearance), through panel-p5v.mjs's runItemP5v (panel-v2.mjs's runItem)
//   R3                J1 and J2, seat S on J2's content-filter abstentions (the both-judges rule: CLEARED only when J1 and
//                     J2, or J1 and S in J2's place, return SUPPORTED), through panel-p3b.mjs's runBothS
// all imported unchanged. Abstentions are counted, never retried. Items are judged in file order (R1-SIGNOR, R2, R3);
// before an item starts, spent + reserved + the item's worst case (every seat it may call) must fit the cap, else the
// run stops (CAP_REACHED) and the later items stay unjudged; each seat call also reserves its own worst case
// (panel-v2.mjs). Rows already in the table are kept (a resumed run judges the rest). Verdict table (ids, enums, hashes,
// costs; no text): runs/P5O/va-panel/verdicts.jsonl and run.json. Raw answers: work/raw/p5o-va/ (gitignored). pid
// work/panel-p5o.pid; refuses to start while any other MM/work/*.pid, MM/work/p5o/*.pid or the G0 v3 panel names a live
// process (one heavy process at a time). No seat may be a Fable model.
//
// Run from the cureallaka root (the router writes cwd/swarm/ledger.json):
//   MM_RUN=P5O node discovery/mechmap/tools/panel/panel-p5o.mjs [--concurrency 4] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, ROUTER_MJS, readJSON, readJSONL } from "./lib.mjs";
import { loadSeats, seatConfig, TASKS, ADDENDUM, readPrompt, buildPrompt, buildArbiterPrompt, judgeJson, SeatLedger } from "./v2lib.mjs";
import { StopRun } from "./panel-v2.mjs";
import { runQueue } from "./panel-p5z.mjs";
import { runItemP5v, G0_PID } from "./panel-p5v.mjs";
import { runBothS } from "./panel-p3b.mjs";
import { loadSeats2 } from "./p3blib.mjs";
import { seatsFor } from "./panel-p3c.mjs";

// Box A15 (HANDOFF-2026-10-11b §1.4): V-A judging $8.
export const BOX_A15 = { va: 8 };
export const PID_FILE = path.join(WORK, "panel-p5o.pid");
export const TASK = "statement-check-v5";
const G0_ROUTES = new Set(["R1-SIGNOR", "R2"]);

export function capOf(reg = REGISTRY) {
  const v = readJSON(path.join(reg, "validation-v1.json"));
  if (Math.abs(v.va.cap_usd - BOX_A15.va) > 1e-9) throw new Error(`cap mismatch: validation-v1.json va.cap_usd ${v.va.cap_usd} vs box A15 $${BOX_A15.va}`);
  return BOX_A15.va;
}

// J1, J2 and the arbiter (seats-v1), seat S (seats-v2, P3b's selected candidate); never a Fable model.
export function seatsOf(seats, seats2) {
  const cfgs = { ...seatsFor({ mode: "both-s" }, seats, seats2), arbiter: seatConfig(seats, "arbiter") };
  for (const c of Object.values(cfgs)) if (/fable/i.test(c.model)) throw new Error(`no model call may use Fable (${c.model})`);
  return cfgs;
}

export function itemWorst(ctx, item) {
  const p = buildPrompt(TASK, item, ctx.tpl);
  const w = SeatLedger.worstCase(ctx.cfgs.j1, p) + SeatLedger.worstCase(ctx.cfgs.j2, p);
  if (G0_ROUTES.has(item.route)) return w + SeatLedger.worstCase(ctx.cfgs.arbiter, buildArbiterPrompt(TASK, item, ctx.tpl,
    ctx.addendum, judgeJson(TASK, { verdict: "SUPPORTED", problem: "NONE", quote: "" }), "ABSTAINED"));
  return w + SeatLedger.worstCase(ctx.cfgs.s, p);
}

// One V-A item by its route's rule, after the item-level cap check.
export async function runItemP5o(ctx, item) {
  const worst = itemWorst(ctx, item);
  if (!ctx.ledger.canReserve(ctx.phase, ctx.cap, worst))
    throw new StopRun("CAP_REACHED", `${ctx.phase} spent $${ctx.ledger.spent(ctx.phase).toFixed(4)} + item worst case $${worst.toFixed(4)} > cap $${ctx.cap}`);
  const row = G0_ROUTES.has(item.route) ? await runItemP5v(ctx, item) : await runBothS(ctx, item);
  return { ...row, stmt_id: item.stmt_id, route: item.route, rule: G0_ROUTES.has(item.route) ? "g0-combine-arbiter-on-splits" : "both-judges-s" };
}

// Every live pid file other than this panel's (MM/work/*.pid, MM/work/p5o/*.pid and the G0 v3 panel).
export function livePids(work = WORK) {
  const alive = (f) => { try { const p = Number(fs.readFileSync(f, "utf8").trim()); if (!p) return false; process.kill(p, 0); return true; } catch { return false; } };
  const ls = (d) => (fs.existsSync(d) ? fs.readdirSync(d) : []).filter((n) => n.endsWith(".pid")).map((n) => path.join(d, n));
  return [...ls(work), ...ls(path.join(work, "p5o")), G0_PID].filter((f) => path.resolve(f) !== path.resolve(PID_FILE) && alive(f));
}

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (RUN_NAME !== "P5O") { console.error("MM_RUN=P5O required"); process.exit(2); }
  const cap = capOf();
  const seats = loadSeats(), seats2 = loadSeats2();
  const cfgs = seatsOf(seats, seats2);
  const phase = "va", concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const outDir = path.join(RUNS, "va-panel");
  const ctx = { mode: "panel", seats, ledger: new SeatLedger(), task: TASK, phase, cap, cfgs, tpl: readPrompt(TASKS[TASK].prompt),
    addendum: readPrompt(ADDENDUM), outPath: path.join(outDir, "verdicts.jsonl"), rawBase: path.join(RAW_DIR, "p5o-va") };
  const items = readJSONL(path.join(ITEMS_DIR, "p5o-va.jsonl")).filter((it) => it.task === TASK).sort((a, b) => a.order - b.order);
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of items) worst += itemWorst(ctx, it);
    console.log(JSON.stringify({ dry_run: "va", task: TASK, items: items.length,
      by_route: items.reduce((m, it) => ({ ...m, [it.route]: (m[it.route] ?? 0) + 1 }), {}),
      rules: { "R1-SIGNOR": "g0-combine-arbiter-on-splits", R2: "g0-combine-arbiter-on-splits", R3: "both-judges-s" },
      seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])),
      worst_case_usd_all_seats_every_item: Math.round(worst * 100) / 100, spent_in_phase: ctx.ledger.spent(phase), cap,
      ledger: path.relative(ROOT, path.join(RUNS, "ledger.json")), pid_file: path.relative(ROOT, PID_FILE),
      live_pid_files: livePids().map((f) => path.relative(ROOT, f)) }));
    return;
  }
  const busy = livePids();
  if (busy.length) throw new Error(`another heavy process is alive (${busy.map((f) => path.relative(ROOT, f)).join(", ")}); one at a time`);
  // The router reads TIER_* at import; set them from the seat files first ("expensive" carries seat S).
  process.env.TIER_CHEAP = seats.seats.j1.model;
  process.env.TIER_MID = seats.seats.j2.model;
  process.env.TIER_FRONTIER = seats.seats.arbiter.model;
  process.env.TIER_EXPENSIVE = cfgs.s.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.cheap.model !== seats.seats.j1.model || router.TIERS.mid.model !== seats.seats.j2.model
    || router.TIERS.frontier.model !== seats.seats.arbiter.model || router.TIERS.expensive.model !== cfgs.s.model)
    throw new Error("router tiers do not match the seat files");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  const hbFile = path.join(WORK, "p5o-va.heartbeat.json");
  let n = 0;
  const beat = (last) => fs.writeFileSync(hbFile, JSON.stringify({ pid: process.pid, run: "va", rows_this_process: n, items: items.length,
    phase_spend_usd: Math.round(ctx.ledger.spent(phase) * 1e4) / 1e4, cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`panel-p5o: va task=${TASK} items=${items.length} concurrency=${concurrency} spent=$${ctx.ledger.spent(phase).toFixed(4)} cap=$${cap}\n`);
  let status = { run: "va", task: TASK, rules: { "R1-SIGNOR": "g0-combine-arbiter-on-splits", R2: "g0-combine-arbiter-on-splits", R3: "both-judges-s" },
    seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])), items: items.length };
  try {
    const done = await runQueue(ctx, items, runItemP5o, { concurrency,
      onRow: (row) => { n++; beat(row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state} phase=$${ctx.ledger.spent(phase).toFixed(4)}\n`); } });
    status = { ...status, status: done.size === items.length ? "COMPLETE" : "INCOMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-p5o: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  ctx.ledger.save();
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, "run.json"), JSON.stringify(status, null, 2) + "\n");
  beat("END");
  try { if (Number(fs.readFileSync(PID_FILE, "utf8").trim()) === process.pid) fs.unlinkSync(PID_FILE); } catch { /* gone */ }
  process.stderr.write(`panel-p5o: ${status.status} va phase spend $${ctx.ledger.spent(phase).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
