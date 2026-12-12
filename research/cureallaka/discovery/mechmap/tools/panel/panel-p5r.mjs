// The P5R panel driver (discovery/mechmap/HANDOFF-2026-10-08g P1, T4; written before registration P5R). MM_RUN=P5R
// only. A copy of panel-p5s.mjs with P5R's run, items, pid file and box: one run, the on-demand judging, a phase of the
// seat ledger runs/P5R/ledger.json under box A13's cap (it must equal engine-x-v7.json cap_usd, $2.50):
//   judging       task statement-check-v5 on work/items/p5r-judging.jsonl (tools/panel/items_p5r.py: R2 judged against its
//                 own evidence sentence), J1, J2 and the arbiter on splits (G0's combine; gate-v2.json clearance for
//                 R1-SIGNOR and R2), through panel-v2.mjs's runItem, as P5Z, P5V, P5U and P5S (panel-p5v.mjs's runItemP5v and
//                 panel-p5z.mjs's runQueue, imported unchanged); each row adds stmt_id and route; $2.50
// Items are judged in file order (the queue's order), so a cap stop leaves the later ones; rows already in the table are
// kept (a resumed run judges the rest). Verdict tables (ids, enums, hashes, costs; no text): runs/P5R/judging/
// verdicts.jsonl and run.json. Raw answers: work/raw/p5r-judging/ (gitignored). pid work/panel-p5r.pid; refuses to
// start while any other MM/work/*.pid or the G0 v3 panel names a live process (one router run at a time, P1). No seat
// may be a Fable model.
//
// Run from the cureallaka root (the router writes cwd/swarm/ledger.json):
//   MM_RUN=P5R node discovery/mechmap/tools/panel/panel-p5r.mjs --name judging [--concurrency 4] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, ROUTER_MJS, readJSON, readJSONL } from "./lib.mjs";
import { loadSeats, seatConfig, TASKS, ADDENDUM, readPrompt, buildPrompt, buildArbiterPrompt, judgeJson, SeatLedger } from "./v2lib.mjs";
import { StopRun } from "./panel-v2.mjs";
import { runQueue } from "./panel-p5z.mjs";
import { runItemP5v, G0_PID } from "./panel-p5v.mjs";

// Box A13 (HANDOFF-2026-10-08g §1.4): on-demand judging $2.50.
export const BOX_A13 = { judging: 2.5 };
export const PID_FILE = path.join(WORK, "panel-p5r.pid");

export function runSpecs(reg = REGISTRY) {
  const v7 = readJSON(path.join(reg, "engine-x-v7.json"));
  const total = Object.values(BOX_A13).reduce((a, b) => a + b, 0);
  if (Math.abs(v7.cap_usd - total) > 1e-9) throw new Error(`cap mismatch: engine-x-v7.json cap_usd ${v7.cap_usd} vs box A13 $${total}`);
  return { judging: { task: "statement-check-v5", items: "p5r-judging", mode: "g0", rule: "g0-combine-arbiter-on-splits" } };
}

// J1, J2 and the arbiter; never a Fable model.
export function seatsOf(seats) {
  const cfgs = { j1: seatConfig(seats, "j1"), j2: seatConfig(seats, "j2"), arbiter: seatConfig(seats, "arbiter") };
  for (const c of Object.values(cfgs)) if (/fable/i.test(c.model)) throw new Error(`no model call may use Fable (${c.model})`);
  return cfgs;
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
  if (RUN_NAME !== "P5R") { console.error("MM_RUN=P5R required"); process.exit(2); }
  const specs = runSpecs();
  const name = get("--name");
  const spec = specs[name];
  if (!spec) { console.error(`--name one of ${Object.keys(specs).join(", ")}`); process.exit(2); }
  const seats = loadSeats();
  const cfgs = seatsOf(seats);
  const cap = BOX_A13[name], phase = name, concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const ctx = { mode: "panel", seats, ledger: new SeatLedger(), task: spec.task, phase, cap, cfgs, tpl: readPrompt(TASKS[spec.task].prompt),
    outPath: path.join(RUNS, name, "verdicts.jsonl"), rawBase: path.join(RAW_DIR, `p5r-${name}`), addendum: readPrompt(ADDENDUM) };
  const items = readJSONL(path.join(ITEMS_DIR, `${spec.items}.jsonl`)).filter((it) => it.task === spec.task).sort((a, b) => a.order - b.order);
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of items) {
      const p = buildPrompt(spec.task, it, ctx.tpl);
      for (const [k, c] of Object.entries(cfgs)) {
        worst += k === "arbiter" ? SeatLedger.worstCase(c, buildArbiterPrompt(spec.task, it, ctx.tpl, ctx.addendum,
          judgeJson(spec.task, { verdict: "SUPPORTED", problem: "NONE", quote: "" }), "ABSTAINED")) : SeatLedger.worstCase(c, p);
      }
    }
    console.log(JSON.stringify({ dry_run: name, task: spec.task, rule: spec.rule, items: items.length,
      by_route: items.reduce((m, it) => ({ ...m, [it.route]: (m[it.route] ?? 0) + 1 }), {}),
      seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])),
      worst_case_usd_all_seats_every_item: Math.round(worst * 100) / 100, spent_in_phase: ctx.ledger.spent(phase), cap,
      live_pid_files: livePids().map((f) => path.relative(ROOT, f)) }));
    return;
  }
  const busy = livePids();
  if (busy.length) throw new Error(`another router run is alive (${busy.map((f) => path.relative(ROOT, f)).join(", ")}); one at a time (P1)`);
  // P1: the router reads TIER_* at import; set them from the seat files first.
  process.env.TIER_CHEAP = seats.seats.j1.model;
  process.env.TIER_MID = seats.seats.j2.model;
  process.env.TIER_FRONTIER = seats.seats.arbiter.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.cheap.model !== seats.seats.j1.model || router.TIERS.mid.model !== seats.seats.j2.model
    || router.TIERS.frontier.model !== seats.seats.arbiter.model)
    throw new Error("router tiers do not match the seat files");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  const hbFile = path.join(WORK, `p5r-${name}.heartbeat.json`);
  let n = 0;
  const beat = (last) => fs.writeFileSync(hbFile, JSON.stringify({ pid: process.pid, run: name, rows_this_process: n, items: items.length,
    phase_spend_usd: Math.round(ctx.ledger.spent(phase) * 1e4) / 1e4, cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`panel-p5r: ${name} task=${spec.task} items=${items.length} concurrency=${concurrency} spent=$${ctx.ledger.spent(phase).toFixed(4)} cap=$${cap}\n`);
  let status = { run: name, task: spec.task, rule: spec.rule, seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])), items: items.length };
  try {
    const done = await runQueue(ctx, items, runItemP5v, { concurrency,
      onRow: (row) => { n++; beat(row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state} phase=$${ctx.ledger.spent(phase).toFixed(4)}\n`); } });
    status = { ...status, status: done.size === items.length ? "COMPLETE" : "INCOMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-p5r: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  ctx.ledger.save();
  fs.mkdirSync(path.join(RUNS, name), { recursive: true });
  fs.writeFileSync(path.join(RUNS, name, "run.json"), JSON.stringify(status, null, 2) + "\n");
  beat("END");
  try { if (Number(fs.readFileSync(PID_FILE, "utf8").trim()) === process.pid) fs.unlinkSync(PID_FILE); } catch { /* gone */ }
  process.stderr.write(`panel-p5r: ${status.status} ${name} phase spend $${ctx.ledger.spent(phase).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
