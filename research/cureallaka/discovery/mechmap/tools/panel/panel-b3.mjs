// The B3 re-judging panel driver (discovery/mechmap/HANDOFF-2026-10-20 T1; a copy of panel-p5n.mjs's r3f phase with B3's
// names and box). Box B3 (§1, D-081): at most $10 at seat prices, hard, measured by its own seat ledger runs/B3/ledger.json;
// the cap is box B3 minus every other phase of that ledger, and must equal the box (box = cap check). One phase, `judging`:
//   work/items/b3-judging.jsonl (tools/panel/items_b3.py; the judged rows of runs/B3/judging/items.jsonl, same order)
//     -> runs/B3/judging/verdicts.jsonl and run.json
// Task statement-check-v5, gate-v2's R3 rule, imported unchanged (P1): J1 and J2, seat S on J2's content-filter abstentions
// (CLEARED only when J1 and J2, or J1 and S in J2's place, return SUPPORTED), through panel-p3b.mjs's runBothS; no arbiter.
// Abstentions are counted, never retried. Items are judged in file order (P3); before an item starts, spent + reserved + the
// item's worst case (J1, J2 and S) must fit the cap, else the run stops (CAP_REACHED) and the later items stay unjudged;
// each seat call also reserves its own worst case (panel-v2.mjs).
// Brief corrections and rulings (§10): B5 (D-099) MM_RUN must be unset, because lib.mjs accepts only P<n>[A-Z]; the run
// directory is the constant runs/B3, as in panel-rsi2.mjs, and lib.mjs's RUNS (runs/P0) is never passed to anything.
// B3 (D-098) a 400 from any seat stops intake and ends the run BLOCKED_PARAMETER: after it every call is refused without a
// request, and the row of an item that met the 400 or a refusal is not written; the guard never changes or writes a
// verdict, and rows already recorded stay. B7 (D-099) work/b3/judging.heartbeat.json is rewritten at start and after every
// recorded row with "status":"RUNNING", and gets the final status at the end, after run.json is written (once).
// It never resumes (§5 T3: no resume after a stop without the maintainer): it refuses to start while runs/B3/ledger.json,
// runs/B3/judging/verdicts.jsonl or run.json exists. It also refuses: a cwd other than the root, MM_RUN set, --name other
// than judging, --concurrency other than the registered 4, a seat other than F3's or a Fable model in any seat or router
// tier, items that differ from the tracked judged rows, a live pid (MM/work/*.pid, MM/work/b3/*.pid, the G0 v3 panel) and,
// for the run (the dry run only lists it), registry/REGISTRATION-B3.json absent, not listing MUST_REGISTER, or any file it
// lists changed since (P4). A refusal writes nothing (no pid, no heartbeat). The dry run sends nothing and writes nothing;
// it prints its run directory and every refusal, and exits 1 when there is one.
// Verdict table (ids, enums, hashes, costs; no text). Raw answers: work/raw/b3/ (gitignored). pid work/panel-b3.pid. The
// router also writes cwd/swarm/ledger.json.
//
// Run from the cureallaka root, MM_RUN unset:
//   […]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, MM, WORK, ITEMS_DIR, RAW_DIR, REGISTRY, ROUTER_MJS, readJSONL, fileSha256 } from "./lib.mjs";
import { loadSeats, TASKS, readPrompt, buildPrompt, SeatLedger } from "./v2lib.mjs";
import { StopRun } from "./panel-v2.mjs";
import { runQueue, G0_PID } from "./panel-p5z.mjs";
import { runBothS } from "./panel-p3b.mjs";
import { loadSeats2 } from "./p3blib.mjs";
import { seatsFor } from "./panel-p3c.mjs";

// Box B3 (HANDOFF-2026-10-20 §1): the re-judging of the 657 store-precision statements, at most $10 in all.
export const BOX_B3 = 10;
export const CONCURRENCY = 4; // registered with the batch (§5 T2)
export const RUN = "judging";
export const TASK = "statement-check-v5";
export const RULE = "both-judges-s";
export const RUNS_B3 = path.join(MM, "runs", "B3");
export const OUT_DIR = path.join(RUNS_B3, RUN);
export const LEDGER_B3 = path.join(RUNS_B3, "ledger.json");
export const ITEMS_FILE = path.join(ITEMS_DIR, "b3-judging.jsonl");
export const TRACKED_FILE = path.join(OUT_DIR, "items.jsonl");
export const PID_FILE = path.join(WORK, "panel-b3.pid");
export const HB_FILE = path.join(WORK, "b3", `${RUN}.heartbeat.json`);
export const RAW_BASE = path.join(RAW_DIR, "b3");
export const REGISTRATION = path.join(REGISTRY, "REGISTRATION-B3.json");
// F3's seats (seat S is also panel-p3c.mjs's S_EXPECTED, read from runs/P3B/seat-gate.json).
export const SEATS_F3 = { j1: "z-ai/glm-5.3-flash", j2: "anthropic/claude-opus-5.5", s: "google/gemini-3.8-flash" };
// Files REGISTRATION-B3.json must list (all in T2's list), relative to the cureallaka root as register.py writes them.
export const MUST_REGISTER = ["registry/gate-v2.json", "registry/seats-v1.json", "registry/seats-v2.json",
  "registry/prompts/statement-check-v5.txt", "tools/panel/panel-b3.mjs", "runs/B3/judging/items.jsonl"].map((p) => `discovery/mechmap/${p}`);
const rel = (f) => path.relative(ROOT, f).split(path.sep).join("/");

// The phase's cap: box B3 minus every other phase of the B3 seat ledger.
export function capOf(ledger) {
  const others = Object.entries(ledger.data.phases).filter(([k]) => k !== RUN).reduce((s, [, p]) => s + (p.costUsd ?? 0), 0);
  return Math.max(0, BOX_B3 - others);
}

// J1 and J2 (seats-v1), seat S (seats-v2, P3b's selected candidate); exactly F3's models, never a Fable model.
export function seatsOf(seats, seats2) {
  const cfgs = seatsFor({ mode: "both-s" }, seats, seats2);
  for (const [k, c] of Object.entries(cfgs)) {
    if (/fable/i.test(c.model)) throw new Error(`no model call may use Fable (${c.model})`);
    if (c.model !== SEATS_F3[k]) throw new Error(`seat ${k} is ${c.model}, not F3's ${SEATS_F3[k]}`);
  }
  return cfgs;
}

export function itemWorst(ctx, item) {
  const p = buildPrompt(TASK, item, ctx.tpl);
  return SeatLedger.worstCase(ctx.cfgs.j1, p) + SeatLedger.worstCase(ctx.cfgs.j2, p) + SeatLedger.worstCase(ctx.cfgs.s, p);
}

// D-098's stop-only guard. A call that fails with HTTP 400 (the router's "OpenRouter 400 ..." error) sets `hit`; from then on
// every call is refused without a request. The refusal is an ordinary error, so the seat code records it as it records a
// transport failure; the item's row is then dropped by runItemB3. Each item wraps the router's chat with its own onHit.
export function makeGuard() {
  const guard = { hit: null };
  guard.wrap = (chat, onHit) => async (opts) => {
    if (guard.hit) { onHit(); throw new Error(`B3 guard: request refused after HTTP 400 (${guard.hit})`); }
    try { return await chat(opts); } catch (e) {
      if (/^OpenRouter 400\b/.test(String(e?.message ?? e))) { guard.hit ??= `tier ${opts?.tier ?? "?"}`; onHit(); }
      throw e;
    }
  };
  return guard;
}

// One item by R3's rule, after the 400 stop and the item-level cap check. An item that met a 400 or a refusal throws
// StopRun BLOCKED_PARAMETER instead of returning its row, so no verdict of it is written.
export async function runItemB3(ctx, item) {
  if (ctx.guard.hit) throw new StopRun("BLOCKED_PARAMETER", `HTTP 400 met (${ctx.guard.hit}); no item starts after it`);
  const worst = itemWorst(ctx, item);
  if (!ctx.ledger.canReserve(ctx.phase, ctx.cap, worst))
    throw new StopRun("CAP_REACHED", `${ctx.phase} spent $${ctx.ledger.spent(ctx.phase).toFixed(4)} + item worst case $${worst.toFixed(4)} > cap $${ctx.cap.toFixed(4)}`);
  let met = false;
  const itemCtx = { ...ctx, chat: ctx.guard.wrap(ctx.chat, () => { met = true; }) };
  let row;
  try { row = await runBothS(itemCtx, item); } catch (e) {
    if (met) throw new StopRun("BLOCKED_PARAMETER", `${item.item_id} met HTTP 400 (${ctx.guard.hit}): ${String(e?.message ?? e).slice(0, 200)}`);
    throw e;
  }
  if (met) throw new StopRun("BLOCKED_PARAMETER", `${item.item_id} met HTTP 400 or a refusal after it (${ctx.guard.hit}); its row is not written`);
  return { ...row, stmt_id: item.stmt_id, route: item.route, rule: RULE };
}

// The panel's items must be the tracked judged rows (runs/B3/judging/items.jsonl, judged true), in the same order.
export function itemsMismatch(items, tracked) {
  const judged = tracked.filter((t) => t.judged === true);
  if (judged.length !== items.length) return `${items.length} items vs ${judged.length} judged rows in ${rel(TRACKED_FILE)}`;
  for (let i = 0; i < items.length; i++) {
    const it = items[i], t = judged[i];
    if (it.task !== TASK || it.route !== "R3") return `${it.item_id}: task ${it.task}, route ${it.route}`;
    for (const k of ["item_id", "stmt_id", "order", "group", "pmid", "route"]) if (it[k] !== t[k]) return `row ${i}: ${k} differs`;
    if (it.slots?.STATEMENT !== t.statement) return `row ${i}: STATEMENT differs`;
    if (i && !(it.order > items[i - 1].order)) return `row ${i}: not in file order`;
  }
  return null;
}

// Every live pid file (MM/work/*.pid, MM/work/b3/*.pid and the G0 v3 panel), this panel's own included unless it names us.
export function livePids(work = WORK) {
  const alive = (f) => { try { const p = Number(fs.readFileSync(f, "utf8").trim()); if (!p || p === process.pid) return false; process.kill(p, 0); return true; } catch { return false; } };
  const ls = (d) => (fs.existsSync(d) ? fs.readdirSync(d) : []).filter((n) => n.endsWith(".pid")).map((n) => path.join(d, n));
  return [...ls(work), ...ls(path.join(work, "b3")), G0_PID].filter(alive);
}

// P4: REGISTRATION-B3.json exists, lists MUST_REGISTER, and every file it lists hashes as registered (LF, as register.py).
export function registrationProblems(file = REGISTRATION) {
  if (!fs.existsSync(file)) return [`${rel(file)} absent: register before any request (P4)`];
  const rec = JSON.parse(fs.readFileSync(file, "utf8")), files = rec.files ?? {};
  const out = rec.stage === "B3" ? [] : [`${rel(file)} stage is ${rec.stage}`];
  for (const p of MUST_REGISTER) if (!(p in files)) out.push(`${p} is not registered`);
  for (const [p, h] of Object.entries(files)) {
    const f = path.join(ROOT, p);
    if (!fs.existsSync(f) || fileSha256(f) !== h) out.push(`${p} changed since registration`);
  }
  return out;
}

// Every reason the run refuses to start, other than the registration's.
export function refusals(ctx, items, tracked, concurrency) {
  const out = [];
  const m = itemsMismatch(items, tracked);
  if (m) out.push(`items: ${m}`);
  if (concurrency !== CONCURRENCY) out.push(`--concurrency ${concurrency}: the registered concurrency is ${CONCURRENCY}`);
  if (Math.abs(ctx.cap - BOX_B3) > 1e-12) out.push(`cap $${ctx.cap} is not box B3's $${BOX_B3}`);
  for (const f of [LEDGER_B3, ctx.outPath, path.join(OUT_DIR, "run.json")])
    if (fs.existsSync(f)) out.push(`${rel(f)} exists: B3 never resumes after a stop without the maintainer`);
  const busy = livePids();
  if (busy.length) out.push(`another heavy process is alive (${busy.map(rel).join(", ")}); one at a time`);
  return out;
}

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (process.env.MM_RUN) { console.error("leave MM_RUN unset: this driver's run directory is runs/B3 (brief correction B5)"); process.exit(2); }
  if (get("--name", RUN) !== RUN) { console.error(`--name must be ${RUN}`); process.exit(2); }
  const concurrency = Number(get("--concurrency", String(CONCURRENCY)));
  const seats = loadSeats(), seats2 = loadSeats2();
  const cfgs = seatsOf(seats, seats2);
  const ledger = new SeatLedger(LEDGER_B3);
  const cap = capOf(ledger);
  const ctx = { mode: "panel", seats, ledger, task: TASK, phase: RUN, cap, cfgs, tpl: readPrompt(TASKS[TASK].prompt),
    outPath: path.join(OUT_DIR, "verdicts.jsonl"), rawBase: RAW_BASE, guard: makeGuard() };
  const items = readJSONL(ITEMS_FILE), tracked = readJSONL(TRACKED_FILE);
  const refuse = refusals(ctx, items, tracked, concurrency);
  const seatModels = Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model]));
  const count = (key) => items.reduce((m, it) => ({ ...m, [it[key]]: (m[it[key]] ?? 0) + 1 }), {});
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of items) worst += itemWorst(ctx, it);
    const reg = registrationProblems();
    console.log(JSON.stringify({ dry_run: RUN, run_dir: rel(RUNS_B3), task: TASK, items: items.length, tracked_rows: tracked.length,
      by_route: count("route"), by_group: count("group"), rule: RULE, seats: seatModels,
      worst_case_usd_all_seats_every_item: Math.round(worst * 100) / 100, spent_in_phase: ctx.ledger.spent(RUN),
      cap_for_phase: Math.round(cap * 1e4) / 1e4, box_b3: BOX_B3, concurrency,
      first_item: items[0]?.item_id ?? null, last_item: items.at(-1)?.item_id ?? null,
      ledger: rel(LEDGER_B3), verdicts: rel(ctx.outPath), heartbeat: rel(HB_FILE), pid_file: rel(PID_FILE), raw: rel(RAW_BASE),
      registration: reg.length ? reg : "OK", would_refuse: [...refuse, ...reg] }));
    if (refuse.length || reg.length) process.exitCode = 1;
    return;
  }
  if (refuse.length) throw new Error(`refusing to start: ${refuse.join("; ")}`);
  const reg = registrationProblems();
  if (reg.length) throw new Error(`refusing to start: ${reg.join("; ")}`);
  // The router reads TIER_* at import; set them from the seat files first ("expensive" carries seat S; the arbiter's
  // "frontier" is never called on R3, but is pinned so no inherited value reaches the router).
  const tiers = { cheap: cfgs.j1.model, mid: cfgs.j2.model, frontier: seats.seats.arbiter.model, expensive: cfgs.s.model };
  process.env.TIER_CHEAP = tiers.cheap;
  process.env.TIER_MID = tiers.mid;
  process.env.TIER_FRONTIER = tiers.frontier;
  process.env.TIER_EXPENSIVE = tiers.expensive;
  const router = await import(ROUTER_MJS);
  for (const [t, m] of Object.entries(tiers)) if (router.TIERS[t]?.model !== m) throw new Error("router tiers do not match the seat files");
  for (const c of Object.values(cfgs)) if (router.TIERS[c.tier]?.model !== c.model) throw new Error(`seat ${c.seat}: router tier ${c.tier} is not ${c.model}`);
  for (const [t, v] of Object.entries(router.TIERS)) if (/fable/i.test(v.model)) throw new Error(`router tier ${t} is a Fable model (${v.model})`);
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  fs.mkdirSync(path.dirname(HB_FILE), { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  let n = 0;
  const beat = (status, last) => fs.writeFileSync(HB_FILE, JSON.stringify({ pid: process.pid, run: RUN, status, rows_this_process: n,
    items: items.length, phase_spend_usd: Math.round(ctx.ledger.spent(RUN) * 1e4) / 1e4, cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat("RUNNING");
  process.stderr.write(`panel-b3: ${RUN} task=${TASK} items=${items.length} concurrency=${concurrency} spent=$${ctx.ledger.spent(RUN).toFixed(4)} cap=$${cap.toFixed(4)}\n`);
  let status = { run: RUN, task: TASK, rule: RULE, seats: seatModels, items: items.length, box_b3: BOX_B3, cap };
  try {
    const done = await runQueue(ctx, items, runItemB3, { concurrency,
      onRow: (row) => { n++; beat("RUNNING", row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state} phase=$${ctx.ledger.spent(RUN).toFixed(4)}\n`); } });
    status = { ...status, status: ctx.guard.hit ? "BLOCKED_PARAMETER" : done.size === items.length ? "COMPLETE" : "INCOMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: ctx.guard.hit ? "BLOCKED_PARAMETER" : e instanceof StopRun ? e.code : "ERROR",
      rows: fs.existsSync(ctx.outPath) ? readJSONL(ctx.outPath).length : 0, reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-b3: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  if (ctx.guard.hit) status.http_400 = ctx.guard.hit;
  ctx.ledger.save();
  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.writeFileSync(path.join(OUT_DIR, "run.json"), JSON.stringify(status, null, 2) + "\n");
  beat(status.status, "END");
  try { if (Number(fs.readFileSync(PID_FILE, "utf8").trim()) === process.pid) fs.unlinkSync(PID_FILE); } catch { /* gone */ }
  process.stderr.write(`panel-b3: ${status.status} ${RUN} phase spend $${ctx.ledger.spent(RUN).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
