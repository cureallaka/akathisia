// The P5V panel driver (discovery/mechmap/HANDOFF-2026-10-08c P1, T2, T4; written before registration P5V). MM_RUN=P5V
// only. Two runs, one at a time, each a phase of the seat ledger runs/P5V/ledger.json, under box A9's sub-caps (their
// sum must equal engine-x-v4.json cap_usd, $5.50):
//   proxy-review  task readout-review-v2 on work/items/p5v-proxy-review.jsonl (tools/panel/proxy_p5v.py), combined as
//                 r3-readouts-v2.json combines the readout review: J1 on every item, J2 on J1's SAME_DIRECTION /
//                 OPPOSITE_DIRECTION answers, S on a J2 content-filter abstention (panel-p3b.mjs's runReadout and
//                 panel-p3c.mjs's seats, imported unchanged; S is the seat P3b's gate selected); $0.50
//   judging       task statement-check-v5 on work/items/p5v-judging.jsonl (tools/panel/items_p5v.py: R2 judged against its
//                 own evidence sentence), J1, J2 and the arbiter on splits (G0's combine; gate-v2.json clearance for
//                 R1-SIGNOR and R2), through panel-v2.mjs's runItem, as P5Z; each row adds stmt_id and route; $5
// Items are judged in file order (the queue's order for judging), so a cap stop leaves the later ones; rows already in
// the table are kept (a resumed run judges the rest). Verdict tables (ids, enums, hashes, costs; no text):
// runs/P5V/<run>/verdicts.jsonl and run.json. Raw answers: work/raw/p5v-<run>/ (gitignored). pid work/panel-p5v.pid;
// refuses to start while any other MM/work/*.pid or the G0 v3 panel names a live process (one router run at a time,
// P1). No seat may be a Fable model.
//
// Run from the cureallaka root (the router writes cwd/swarm/ledger.json):
//   MM_RUN=P5V node discovery/mechmap/tools/panel/panel-p5v.mjs --name proxy-review|judging [--concurrency 4] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, ROUTER_MJS, readJSON, readJSONL } from "./lib.mjs";
import { loadSeats, seatConfig, TASKS, ADDENDUM, readPrompt, buildPrompt, buildArbiterPrompt, judgeJson, SeatLedger } from "./v2lib.mjs";
import { runItem, StopRun } from "./panel-v2.mjs";
import { runReadout } from "./panel-p3b.mjs";
import { loadSeats2 } from "./p3blib.mjs";
import { seatsFor } from "./panel-p3c.mjs";
import { runQueue } from "./panel-p5z.mjs";

// Box A9 (HANDOFF-2026-10-08c §1.4): the proxy review $0.50, on-demand judging $5.
export const BOX_A9 = { "proxy-review": 0.5, judging: 5 };
export const PID_FILE = path.join(WORK, "panel-p5v.pid");
export const G0_PID = path.join(ROOT, "discovery", "schema", "work", "g0", "v3", "panel.pid");

export function runSpecs(reg = REGISTRY) {
  const v4 = readJSON(path.join(reg, "engine-x-v4.json"));
  const total = Object.values(BOX_A9).reduce((a, b) => a + b, 0);
  if (Math.abs(v4.cap_usd - total) > 1e-9) throw new Error(`cap mismatch: engine-x-v4.json cap_usd ${v4.cap_usd} vs box A9 $${total}`);
  if (!/cap \$0\.5\b/.test(v4.bridges.ACTIVITY_MARKER.proxy_review)) throw new Error("proxy review cap: engine-x-v4.json vs box A9");
  return {
    "proxy-review": { task: "readout-review-v2", items: "p5v-proxy-review", mode: "readout", rule: "readout-v2" },
    judging: { task: "statement-check-v5", items: "p5v-judging", mode: "g0", rule: "g0-combine-arbiter-on-splits" },
  };
}

// The seats a run uses: J1, J2 and S for the proxy review (panel-p3c.mjs seatsFor); J1, J2 and the arbiter for judging.
export function seatsOf(spec, seats, seats2) {
  const cfgs = spec.mode === "readout" ? seatsFor({ mode: "readout" }, seats, seats2)
    : { j1: seatConfig(seats, "j1"), j2: seatConfig(seats, "j2"), arbiter: seatConfig(seats, "arbiter") };
  for (const c of Object.values(cfgs)) if (/fable/i.test(c.model)) throw new Error(`no model call may use Fable (${c.model})`);
  return cfgs;
}

// One judging item: J1, J2, the arbiter on a split (G0's combine); the row adds stmt_id and route.
export async function runItemP5v(ctx, item) {
  const row = await runItem(ctx, item);
  return { ...row, stmt_id: item.stmt_id, route: item.route, rule: "g0-combine-arbiter-on-splits" };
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
  if (RUN_NAME !== "P5V") { console.error("MM_RUN=P5V required"); process.exit(2); }
  const specs = runSpecs();
  const name = get("--name");
  const spec = specs[name];
  if (!spec) { console.error(`--name one of ${Object.keys(specs).join(", ")}`); process.exit(2); }
  const seats = loadSeats(), seats2 = loadSeats2();
  const cfgs = seatsOf(spec, seats, seats2);
  const cap = BOX_A9[name], phase = name, concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const ctx = { mode: "panel", seats, ledger: new SeatLedger(), task: spec.task, phase, cap, cfgs, tpl: readPrompt(TASKS[spec.task].prompt),
    outPath: path.join(RUNS, name, "verdicts.jsonl"), rawBase: path.join(RAW_DIR, `p5v-${name}`) };
  if (spec.mode === "g0") ctx.addendum = readPrompt(ADDENDUM);
  const items = readJSONL(path.join(ITEMS_DIR, `${spec.items}.jsonl`)).filter((it) => it.task === spec.task).sort((a, b) => a.order - b.order);
  const fn = spec.mode === "readout" ? runReadout : runItemP5v;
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
      by_route: items.reduce((m, it) => ({ ...m, [it.route ?? it.gene]: (m[it.route ?? it.gene] ?? 0) + 1 }), {}),
      seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])),
      worst_case_usd_all_seats_every_item: Math.round(worst * 100) / 100, spent_in_phase: ctx.ledger.spent(phase), cap,
      live_pid_files: livePids().map((f) => path.relative(ROOT, f)) }));
    return;
  }
  const busy = livePids();
  if (busy.length) throw new Error(`another router run is alive (${busy.map((f) => path.relative(ROOT, f)).join(", ")}); one at a time (P1)`);
  // P1: the router reads TIER_* at import; set them from the seat files first ("expensive" carries seat S).
  process.env.TIER_CHEAP = seats.seats.j1.model;
  process.env.TIER_MID = seats.seats.j2.model;
  process.env.TIER_FRONTIER = seats.seats.arbiter.model;
  if (cfgs.s) process.env.TIER_EXPENSIVE = cfgs.s.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.cheap.model !== seats.seats.j1.model || router.TIERS.mid.model !== seats.seats.j2.model
    || router.TIERS.frontier.model !== seats.seats.arbiter.model || (cfgs.s && router.TIERS.expensive.model !== cfgs.s.model))
    throw new Error("router tiers do not match the seat files");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  const hbFile = path.join(WORK, `p5v-${name}.heartbeat.json`);
  let n = 0;
  const beat = (last) => fs.writeFileSync(hbFile, JSON.stringify({ pid: process.pid, run: name, rows_this_process: n, items: items.length,
    phase_spend_usd: Math.round(ctx.ledger.spent(phase) * 1e4) / 1e4, cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`panel-p5v: ${name} task=${spec.task} items=${items.length} concurrency=${concurrency} spent=$${ctx.ledger.spent(phase).toFixed(4)} cap=$${cap}\n`);
  let status = { run: name, task: spec.task, rule: spec.rule, seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])), items: items.length };
  try {
    const done = await runQueue(ctx, items, fn, { concurrency,
      onRow: (row) => { n++; beat(row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state} phase=$${ctx.ledger.spent(phase).toFixed(4)}\n`); } });
    status = { ...status, status: done.size === items.length ? "COMPLETE" : "INCOMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-p5v: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  ctx.ledger.save();
  fs.mkdirSync(path.join(RUNS, name), { recursive: true });
  fs.writeFileSync(path.join(RUNS, name, "run.json"), JSON.stringify(status, null, 2) + "\n");
  beat("END");
  try { if (Number(fs.readFileSync(PID_FILE, "utf8").trim()) === process.pid) fs.unlinkSync(PID_FILE); } catch { /* gone */ }
  process.stderr.write(`panel-p5v: ${status.status} ${name} phase spend $${ctx.ledger.spent(phase).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
