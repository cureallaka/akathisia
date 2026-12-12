// label-panel.mjs -- the label-incidence panel of registry/newdrugs-label-a1.json: panel-v2.mjs's queue and item logic
// (imported unchanged) with the incidence-check task rules (P10 classes, P2 incidence combination, P3) and the
// registered prompt registry/prompts/label-incidence-v1.txt. Seats from registry/seats-v1.json; phase "tasks" (box A2).
// Run from the cureallaka root:
//   node discovery/mechmap/tools/panel/label-panel.mjs [--concurrency 2] [--dry-run]
// Items: work/items/label-incidence.jsonl (label text, gitignored). Verdicts (no text): runs/P0/label-incidence/verdicts.jsonl.
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, ROUTER_MJS, readJSONL } from "./lib.mjs";
import { loadSeats, seatConfig, readPrompt, ADDENDUM, A2, SeatLedger, buildPrompt } from "./v2lib.mjs";
import { runQueue, StopRun } from "./panel-v2.mjs";

export const NAME = "label-incidence", PROMPT = "label-incidence-v1.txt";

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  const seats = loadSeats();
  const ctx = { mode: "panel", task: "incidence-check", seats, ledger: new SeatLedger(), phase: "tasks", cap: A2.tasks,
    cfgs: { j1: seatConfig(seats, "j1"), j2: seatConfig(seats, "j2"), arbiter: seatConfig(seats, "arbiter") },
    tpl: readPrompt(PROMPT), addendum: readPrompt(ADDENDUM),
    outPath: path.join(RUNS, NAME, "verdicts.jsonl"), rawBase: path.join(RAW_DIR, NAME) };
  const items = readJSONL(path.join(ITEMS_DIR, `${NAME}.jsonl`)).filter((it) => it.task === "incidence-check");
  if (argv.includes("--dry-run")) {
    let worst = 0;
    for (const it of items) { const p = buildPrompt(ctx.task, it, ctx.tpl); for (const c of Object.values(ctx.cfgs)) worst += SeatLedger.worstCase(c, p); }
    console.log(JSON.stringify({ dry_run: NAME, items: items.length, seats: Object.fromEntries(Object.entries(ctx.cfgs).map(([k, c]) => [k, c.model])),
      worst_case_usd_all_seats_every_item: Math.round(worst * 100) / 100, spent_in_phase: ctx.ledger.spent(ctx.phase), cap: ctx.cap }));
    return;
  }
  process.env.TIER_CHEAP = seats.seats.j1.model; process.env.TIER_MID = seats.seats.j2.model; process.env.TIER_FRONTIER = ctx.cfgs.arbiter.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.frontier.model !== ctx.cfgs.arbiter.model || router.TIERS.mid.model !== seats.seats.j2.model) throw new Error("router tiers do not match the seat file");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  const pidFile = path.join(WORK, `${NAME}.pid`);
  fs.mkdirSync(WORK, { recursive: true }); fs.writeFileSync(pidFile, String(process.pid));
  let status = { run: NAME, task: "incidence-check (label prompt)", prompt: `registry/prompts/${PROMPT}`, seats: Object.fromEntries(Object.entries(ctx.cfgs).map(([k, c]) => [k, c.model])), items: items.length };
  try {
    const done = await runQueue(ctx, items, { concurrency: Math.max(1, Number(get("--concurrency", "2")) || 2),
      onRow: (row) => process.stderr.write(`  ${row.item_id} -> ${row.final_state}${row.class ? "/" + row.class : ""} phase=$${ctx.ledger.spent(ctx.phase).toFixed(4)}\n`) });
    status = { ...status, status: "COMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`label-panel: STOPPED: ${e.message}\n`); process.exitCode = 1;
  }
  ctx.ledger.save();
  fs.mkdirSync(path.join(RUNS, NAME), { recursive: true });
  fs.writeFileSync(path.join(RUNS, NAME, "run.json"), JSON.stringify(status, null, 2) + "\n");
  try { fs.unlinkSync(pidFile); } catch { /* gone */ }
  process.stderr.write(`label-panel: ${status.status} phase spend $${ctx.ledger.spent(ctx.phase).toFixed(4)}\n`);
}
if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
