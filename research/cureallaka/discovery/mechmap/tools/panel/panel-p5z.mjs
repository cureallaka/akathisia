// The P5Z panel driver: on-demand judging of the GATED statements engine v3's pass 1 queued (discovery/mechmap/
// HANDOFF-2026-10-08b P1, P4, T4; written before registration P5Z). A copy of panel-p5z.mjs (unchanged) with P5Z's
// names, items, pid file and cap. MM_RUN=P5Z only. Seats from registry/seats-v1.json (J1, J2 and the arbiter); one run,
// `judging`: task statement-check-v5, G0's combine() with the registered arbiter on splits (gate-v2.json clearance for
// R1-SIGNOR and R2: CLEARED only), through panel-v2.mjs's runItem (P3 quote, abstention and one-retry rules, served
// check, seat ledger), imported unchanged. Each verdict row adds the item's stmt_id and route (engine v3 reads them).
// Cap: engine-x-v3.json cap_usd, which must equal box A8 ($5), measured by the seat ledger runs/P5Z/ledger.json (phase
// `judging`).
// Items: MM/work/items/p5z-judging.jsonl (tools/panel/items_p5z.py: R2 judged against its own evidence sentence), judged
// in file order, which is the queue's order (P4), so a cap stop leaves the later items unjudged; rows already in the
// table are kept (a resumed run judges the rest). Verdict table (ids, enums, hashes, costs; no text):
// MM/runs/P5Z/judging/verdicts.jsonl and run.json. Raw answers: MM/work/raw/p5z-judging/<seat>/<item_id>.json[.retry]
// (gitignored). pid work/panel-p5z.pid; refuses to start while any other MM/work/*.pid or the G0 v3 panel names a live
// process (one router run at a time, P1). No seat may be a Fable model.
//
// Run from the cureallaka root (the router writes cwd/swarm/ledger.json):
//   MM_RUN=P5Z node discovery/mechmap/tools/panel/panel-p5z.mjs [--concurrency 4] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, ROUTER_MJS, readJSON, readJSONL, appendJSONL } from "./lib.mjs";
import { loadSeats, seatConfig, TASKS, ADDENDUM, readPrompt, buildPrompt, buildArbiterPrompt, judgeJson, SeatLedger } from "./v2lib.mjs";
import { runItem, StopRun } from "./panel-v2.mjs";

export const RUN = "judging";
export const TASK = "statement-check-v5";
export const BOX_A8_USD = 5;
export const ITEMS_FILE = path.join(ITEMS_DIR, "p5z-judging.jsonl");
export const PID_FILE = path.join(WORK, "panel-p5z.pid");
export const G0_PID = path.join(ROOT, "discovery", "schema", "work", "g0", "v3", "panel.pid");

export function capUsd(reg = REGISTRY) {
  const cap = readJSON(path.join(reg, "engine-x-v3.json")).cap_usd;
  if (cap !== BOX_A8_USD) throw new Error(`cap mismatch: engine-x-v3.json cap_usd ${cap} vs box A8 $${BOX_A8_USD}`);
  return cap;
}

// One item: J1, J2, the arbiter on a split (G0's combine); the row adds stmt_id and route.
export async function runItemP5z(ctx, item) {
  const row = await runItem(ctx, item);
  return { ...row, stmt_id: item.stmt_id, route: item.route, rule: "g0-combine-arbiter-on-splits" };
}

// Every item once, dispatched in file order; rows already in the table are kept.
export async function runQueue(ctx, items, fn, { concurrency = 4, onRow = () => {} } = {}) {
  const done = new Map();
  if (fs.existsSync(ctx.outPath)) for (const l of fs.readFileSync(ctx.outPath, "utf8").split(/\r?\n/)) {
    if (!l.trim()) continue;
    const r = JSON.parse(l); done.set(r.item_id, r);
  }
  let next = 0, failed = null;
  const worker = async () => {
    while (!failed && next < items.length) {
      const item = items[next++];
      if (done.has(item.item_id)) continue;
      let row;
      try { row = await fn(ctx, item); } catch (e) { failed = failed ?? e; return; }
      appendJSONL(ctx.outPath, row);
      done.set(item.item_id, row);
      onRow(row);
    }
  };
  await Promise.all(Array.from({ length: Math.max(1, concurrency) }, worker));
  if (failed) throw failed;
  return done;
}

// Every live pid file other than this panel's (MM/work/*.pid and the G0 v3 panel).
export function livePids(work = WORK) {
  const alive = (f) => { try { const p = Number(fs.readFileSync(f, "utf8").trim()); if (!p) return false; process.kill(p, 0); return true; } catch { return false; } };
  const files = (fs.existsSync(work) ? fs.readdirSync(work) : []).filter((n) => n.endsWith(".pid")).map((n) => path.join(work, n));
  return [...files, G0_PID].filter((f) => path.resolve(f) !== path.resolve(PID_FILE) && alive(f));
}

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (RUN_NAME !== "P5Z") { console.error("MM_RUN=P5Z required"); process.exit(2); }
  const cap = capUsd();
  const seats = loadSeats();
  const concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const cfgs = { j1: seatConfig(seats, "j1"), j2: seatConfig(seats, "j2"), arbiter: seatConfig(seats, "arbiter") };
  for (const c of Object.values(cfgs)) if (/fable/i.test(c.model)) throw new Error(`no model call may use Fable (${c.model})`);
  const ctx = { mode: "panel", seats, ledger: new SeatLedger(), task: TASK, phase: RUN, cap, cfgs,
    tpl: readPrompt(TASKS[TASK].prompt), addendum: readPrompt(ADDENDUM),
    outPath: path.join(RUNS, RUN, "verdicts.jsonl"), rawBase: path.join(RAW_DIR, "p5z-judging") };
  const items = readJSONL(ITEMS_FILE).filter((it) => it.task === TASK).sort((a, b) => a.order - b.order);
  if (has("--dry-run")) {
    let worstJudges = 0, worstAll = 0;
    for (const it of items) {
      const p = buildPrompt(TASK, it, ctx.tpl);
      const pa = buildArbiterPrompt(TASK, it, ctx.tpl, ctx.addendum, judgeJson(TASK, { verdict: "SUPPORTED", problem: "NONE", quote: "" }), "ABSTAINED");
      const w = SeatLedger.worstCase(cfgs.j1, p) + SeatLedger.worstCase(cfgs.j2, p);
      worstJudges += w;
      worstAll += w + SeatLedger.worstCase(cfgs.arbiter, pa);
    }
    console.log(JSON.stringify({ dry_run: RUN, task: TASK, rule: "g0-combine-arbiter-on-splits", items: items.length,
      by_route: items.reduce((m, it) => ({ ...m, [it.route]: (m[it.route] ?? 0) + 1 }), {}),
      seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])),
      worst_case_usd_j1_j2_every_item: Math.round(worstJudges * 100) / 100,
      worst_case_usd_with_arbiter_every_item: Math.round(worstAll * 100) / 100,
      spent_in_phase: ctx.ledger.spent(ctx.phase), cap, live_pid_files: livePids().map((f) => path.relative(ROOT, f)) }));
    return;
  }
  const busy = livePids();
  if (busy.length) throw new Error(`another router run is alive (${busy.map((f) => path.relative(ROOT, f)).join(", ")}); one at a time (P1)`);
  // P1: the router reads TIER_* at import; set them from the seat file first.
  process.env.TIER_CHEAP = seats.seats.j1.model;
  process.env.TIER_MID = seats.seats.j2.model;
  process.env.TIER_FRONTIER = seats.seats.arbiter.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.frontier.model !== seats.seats.arbiter.model || router.TIERS.cheap.model !== seats.seats.j1.model || router.TIERS.mid.model !== seats.seats.j2.model)
    throw new Error("router tiers do not match the seat file");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  const hbFile = path.join(WORK, "p5z-judging.heartbeat.json");
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  let n = 0;
  const beat = (last) => fs.writeFileSync(hbFile, JSON.stringify({ pid: process.pid, run: RUN, rows_this_process: n, items: items.length,
    phase_spend_usd: Math.round(ctx.ledger.spent(ctx.phase) * 1e4) / 1e4, cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`panel-p5z: ${RUN} task=${TASK} items=${items.length} concurrency=${concurrency} spent=$${ctx.ledger.spent(ctx.phase).toFixed(4)} cap=$${cap}\n`);
  let status = { run: RUN, task: TASK, rule: "g0-combine-arbiter-on-splits", seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])), items: items.length };
  try {
    const done = await runQueue(ctx, items, runItemP5z, { concurrency,
      onRow: (row) => { n++; beat(row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state} phase=$${ctx.ledger.spent(ctx.phase).toFixed(4)}\n`); } });
    status = { ...status, status: done.size === items.length ? "COMPLETE" : "INCOMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-p5z: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  ctx.ledger.save();
  fs.mkdirSync(path.join(RUNS, RUN), { recursive: true });
  fs.writeFileSync(path.join(RUNS, RUN, "run.json"), JSON.stringify(status, null, 2) + "\n");
  beat("END");
  try { fs.unlinkSync(PID_FILE); } catch { /* already gone */ }
  process.stderr.write(`panel-p5z: ${status.status} ${RUN} phase spend $${ctx.ledger.spent(ctx.phase).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
