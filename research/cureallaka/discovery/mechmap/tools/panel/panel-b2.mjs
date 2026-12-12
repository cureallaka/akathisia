// The B2 readout-review panel driver (discovery/mechmap/HANDOFF-2026-10-20d T2; a copy of panel-b1.mjs with B2's names, box
// and cap, running panel-p3e.mjs's readout mode in place of R3). Box B2 (§1, D-081): at most $10 at seat prices, hard,
// measured by its own seat ledger runs/B2/ledger.json; the cap is C = $10.00 = box (ruling 1, P7: registered), never more
// than box B2 minus every other phase of that ledger, and must equal C (cap = C check). No fit check: the box carries no
// "one batch" condition, so a cap stop leaves P3's tail (the single-row phrases) NOT_JUDGED:CAP. One phase, `review`:
//   work/items/readout-review-rsi2.jsonl (RSI-2's text twin; must equal runs/RSI-2/review-items.jsonl, P2)
//     -> runs/B2/review/verdicts.jsonl and run.json
// Task readout-review-v2 (registry/prompts/readout-review-v2.txt, read only), the unchanged readout rule (P1, readout_v5):
// J1 judges every item, J2 only J1's SAME_DIRECTION / OPPOSITE_DIRECTION answers, seat S only J2's content-filter
// abstentions, through panel-p3b.mjs's runReadout (p3blib.mjs's entry rule); no arbiter. Abstentions are counted, never
// retried. Items are judged in file order (P3); before an item starts, spent + reserved + the item's worst case (J1, J2
// and S) must fit the cap, else the run stops (CAP_REACHED) and the later items stay unjudged; each seat call also
// reserves its own worst case (panel-v2.mjs, p3blib.mjs).
// tools/panel/b2_guard.mjs is imported first (ruling 4): evaluation-layer paths closed, seats-v1/seats-v2, bridge-v1 and
// the prompt read-only; the dry run also closes the network.
// Carried from panel-b1.mjs: MM_RUN must be unset (lib.mjs accepts only P<n>[A-Z]); the run directory is the constant
// runs/B2 and lib.mjs's RUNS (runs/P0) is never passed to anything. D-098: a 400 from any seat stops intake and ends the run
// BLOCKED_PARAMETER: after it every call is refused without a request, and the row of an item that met the 400 or a
// refusal is not written; the guard never changes or writes a verdict, and rows already recorded stay. D-099:
// work/b2/review.heartbeat.json is rewritten at start and after every recorded row with "status":"RUNNING", and gets the
// final status at the end, after run.json is written (once). It never resumes (§5 T4: never after a stop without the
// maintainer): it refuses to start while runs/B2/ledger.json, runs/B2/review/verdicts.jsonl, run.json, the heartbeat or
// work/raw/b2/ exists. It also refuses: a cwd other than the root, MM_RUN set, --name other than review, an unknown
// argument, --concurrency other than the registered 4, a seat other than PLAN.md §2's or a Fable model in any seat or
// router tier, items that differ from the tracked set (count 3559, ids, phrases, constructs, order, task, slots), a cap
// other than C, a live pid (MM/work/*.pid, panel-b1.pid and panel-b3.pid among them, MM/work/b1|b2|b3/*.pid, the G0 v3
// panel) and, for the run (the dry run only lists it), registry/REGISTRATION-B2.json absent, not listing MUST_REGISTER,
// or any file it lists changed since (P4). A refusal writes nothing (no pid, no heartbeat). The dry run sends nothing and
// writes nothing; it prints its run directory, the worst case and every refusal (ids and counts, no slot text), and
// exits 1 when there is one.
// Verdict table (ids, enums, costs; no text). Raw answers: work/raw/b2/ (gitignored). pid work/panel-b2.pid. The router
// also writes cwd/swarm/ledger.json. Selftest (no network, no request): tools/panel/selftest-b2.mjs.
//
// Run from the cureallaka root, MM_RUN unset:
//   node discovery/mechmap/tools/panel/panel-b2.mjs --dry-run
//   node discovery/mechmap/tools/panel/panel-b2.mjs --name review --concurrency 4
import { noNetwork } from "./b2_guard.mjs";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, MM, WORK, ITEMS_DIR, RAW_DIR, REGISTRY, PROMPTS, ROUTER_MJS, readJSONL, fileSha256 } from "./lib.mjs";
import { loadSeats, TASKS, readPrompt, buildPrompt, SeatLedger } from "./v2lib.mjs";
import { StopRun } from "./panel-v2.mjs";
import { runQueue, G0_PID } from "./panel-p5z.mjs";
import { runReadout } from "./panel-p3b.mjs";
import { loadSeats2 } from "./p3blib.mjs"; // also registers task readout-review-v2 in TASKS
import { seatsFor } from "./panel-p3c.mjs";

// Box B2 (HANDOFF-2026-10-20d §1): the readout review of RSI-2's set, at most $10 in all.
export const BOX_B2 = 10;
// C (ruling 1, P7): = box B2, registered (T3's b2-readout-v1.json run block).
export const CAP = 10.00;
// Ruling 1's planning rate per judged item (readout-review-v3; PLAN.md §3). Printed by the dry run; never a check.
export const PLAN_RATE = 0.002290;
export const CONCURRENCY = 4; // registered (T3)
export const N_ITEMS = 3559; // F1, P2
export const RUN = "review";
export const TASK = "readout-review-v2";
export const RULE = "readout-v2";
export const RUNS_B2 = path.join(MM, "runs", "B2");
export const OUT_DIR = path.join(RUNS_B2, RUN);
export const LEDGER_B2 = path.join(RUNS_B2, "ledger.json");
export const ITEMS_FILE = path.join(ITEMS_DIR, "readout-review-rsi2.jsonl");
export const TRACKED_FILE = path.join(MM, "runs", "RSI-2", "review-items.jsonl");
export const PID_FILE = path.join(WORK, "panel-b2.pid");
export const HB_FILE = path.join(WORK, "b2", `${RUN}.heartbeat.json`);
export const RAW_BASE = path.join(RAW_DIR, "b2");
export const REGISTRATION = path.join(REGISTRY, "REGISTRATION-B2.json");
// The files whose existence means a run has started (no resume), and the folder the live-pid check reads.
export const PATHS = { ledger: LEDGER_B2, verdicts: path.join(OUT_DIR, "verdicts.jsonl"), runJson: path.join(OUT_DIR, "run.json"),
  heartbeat: HB_FILE, raw: RAW_BASE, work: WORK };
// PLAN.md §2's seats (seat S is also panel-p3c.mjs's S_EXPECTED, read from runs/P3B/seat-gate.json).
export const SEATS_F3 = { j1: "z-ai/glm-5.3-flash", j2: "anthropic/claude-opus-5.5", s: "google/gemini-3.8-flash" };
// Files REGISTRATION-B2.json must list (T3's list), relative to the cureallaka root as register.py writes them.
export const MUST_REGISTER = ["registry/seats-v1.json", "registry/seats-v2.json", "registry/bridge-v1.json",
  "registry/prompts/readout-review-v2.txt", "tools/readout_v5.py", "tools/readout_v3.py", "tools/rsi2_readout.py",
  "tools/panel/panel-b2.mjs", "tools/panel/preflight_b2.mjs", "tools/panel/b2_guard.mjs", "tools/b2_readout.py",
  "registry/b2-readout-v1.json", "runs/RSI-2/review-items.jsonl"].map((p) => `discovery/mechmap/${p}`);
const rel = (f) => path.relative(ROOT, f).split(path.sep).join("/");

// The phase's cap: C, never more than box B2 minus every other phase of the B2 seat ledger.
export function capOf(ledger) {
  const others = Object.entries(ledger.data.phases).filter(([k]) => k !== RUN).reduce((s, [, p]) => s + (p.costUsd ?? 0), 0);
  return Math.min(CAP, Math.max(0, BOX_B2 - others));
}

// J1, J2 and S each loaded, each exactly PLAN.md §2's model, none a Fable model.
export function seatProblems(cfgs) {
  const out = [];
  for (const k of Object.keys(SEATS_F3)) {
    const c = cfgs?.[k];
    if (!c) { out.push(`seat ${k} is not loaded`); continue; }
    if (/fable/i.test(c.model)) out.push(`no model call may use Fable (seat ${k}: ${c.model})`);
    else if (c.model !== SEATS_F3[k]) out.push(`seat ${k} is ${c.model}, not PLAN.md §2's ${SEATS_F3[k]}`);
  }
  for (const k of Object.keys(cfgs ?? {})) if (!(k in SEATS_F3)) out.push(`seat ${k} is not a B2 seat`);
  return out;
}

// J1 and J2 (seats-v1), seat S (seats-v2, P3b's selected candidate).
export function seatsOf(seats, seats2) {
  const cfgs = seatsFor({ mode: "readout" }, seats, seats2);
  const bad = seatProblems(cfgs);
  if (bad.length) throw new Error(bad.join("; "));
  return cfgs;
}

// The router tiers the run sets before importing the router ("expensive" carries seat S; the arbiter's "frontier" is never
// called by the readout rule, but is pinned so no inherited value reaches the router).
export function tiersOf(seats, cfgs) {
  return { cheap: cfgs.j1.model, mid: cfgs.j2.model, frontier: seats.seats.arbiter.model, expensive: cfgs.s.model };
}
export const tierProblems = (tiers) => Object.entries(tiers).filter(([, m]) => /fable/i.test(String(m))).map(([t, m]) => `router tier ${t} is a Fable model (${m})`);

// After the router's import: its tiers are the ones set, each seat's tier carries its model, and no tier is a Fable model.
export function routerProblems(router, tiers, cfgs) {
  const out = [];
  for (const [t, m] of Object.entries(tiers)) if (router.TIERS?.[t]?.model !== m) out.push(`router tier ${t} is not ${m}`);
  for (const c of Object.values(cfgs)) if (router.TIERS?.[c.tier]?.model !== c.model) out.push(`seat ${c.seat}: router tier ${c.tier} is not ${c.model}`);
  for (const [t, v] of Object.entries(router.TIERS ?? {})) if (/fable/i.test(String(v?.model))) out.push(`router tier ${t} is a Fable model (${v.model})`);
  return out;
}

export function itemWorst(ctx, item) {
  const p = buildPrompt(TASK, item, ctx.tpl);
  return SeatLedger.worstCase(ctx.cfgs.j1, p) + SeatLedger.worstCase(ctx.cfgs.j2, p) + SeatLedger.worstCase(ctx.cfgs.s, p);
}

// The items' worst case (all three seats on every item), its mean and its largest item; and ruling 1's planning figure.
export function worstOf(ctx, items) {
  let worst = 0, max = 0;
  for (const it of items) { const w = itemWorst(ctx, it); worst += w; max = Math.max(max, w); }
  return { worst, max, w: items.length ? worst / items.length : 0, planning: items.length * PLAN_RATE };
}

// D-098's stop-only guard. A call that fails with HTTP 400 (the router's "OpenRouter 400 ..." error) sets `hit`; from then on
// every call is refused without a request. The refusal is an ordinary error, so the seat code records it as it records a
// transport failure; the item's row is then dropped by runItemB2. Each item wraps the router's chat with its own onHit.
export function makeGuard() {
  const guard = { hit: null };
  guard.wrap = (chat, onHit) => async (opts) => {
    if (guard.hit) { onHit(); throw new Error(`B2 guard: request refused after HTTP 400 (${guard.hit})`); }
    try { return await chat(opts); } catch (e) {
      if (/^OpenRouter 400\b/.test(String(e?.message ?? e))) { guard.hit ??= `tier ${opts?.tier ?? "?"}`; onHit(); }
      throw e;
    }
  };
  return guard;
}

// One item by the readout rule, after the 400 stop and the item-level cap check. An item that met a 400 or a refusal throws
// StopRun BLOCKED_PARAMETER instead of returning its row, so no verdict of it is written.
export async function runItemB2(ctx, item) {
  if (ctx.guard.hit) throw new StopRun("BLOCKED_PARAMETER", `HTTP 400 met (${ctx.guard.hit}); no item starts after it`);
  const worst = itemWorst(ctx, item);
  if (!ctx.ledger.canReserve(ctx.phase, ctx.cap, worst))
    throw new StopRun("CAP_REACHED", `${ctx.phase} spent $${ctx.ledger.spent(ctx.phase).toFixed(4)} + item worst case $${worst.toFixed(4)} > cap $${ctx.cap.toFixed(4)}`);
  let met = false;
  const itemCtx = { ...ctx, chat: ctx.guard.wrap(ctx.chat, () => { met = true; }) };
  let row;
  try { row = await runReadout(itemCtx, item); } catch (e) {
    if (met) throw new StopRun("BLOCKED_PARAMETER", `${item.item_id} met HTTP 400 (${ctx.guard.hit}): ${String(e?.message ?? e).slice(0, 200)}`);
    throw e;
  }
  if (met) throw new StopRun("BLOCKED_PARAMETER", `${item.item_id} met HTTP 400 or a refusal after it (${ctx.guard.hit}); its row is not written`);
  return { ...row, rule: RULE };
}

// The panel's items must be the tracked set (runs/RSI-2/review-items.jsonl), the same ids, phrases and constructs in the
// same order (P3: a phrase's items together), all task readout-review-v2, with slots MEASURE = the phrase and one name
// and definition per construct. Messages name rows and ids only.
export function itemsMismatch(items, tracked) {
  if (items.length !== tracked.length) return `${items.length} items vs ${tracked.length} rows in ${rel(TRACKED_FILE)}`;
  if (items.length !== N_ITEMS) return `${items.length} items, not F1's ${N_ITEMS}`;
  const ids = new Set(), phrases = new Set(), constructs = new Map();
  for (let i = 0; i < items.length; i++) {
    const it = items[i], t = tracked[i];
    if (it.task !== TASK) return `${it.item_id}: task ${it.task}`;
    for (const k of ["item_id", "phrase", "construct"]) if (it[k] !== t[k]) return `row ${i}: ${k} differs`;
    if (ids.has(it.item_id)) return `row ${i}: ${it.item_id} repeated`;
    ids.add(it.item_id);
    const keys = Object.keys(it.slots ?? {}).sort().join(",");
    if (keys !== "CONSTRUCT_DEFINITION,CONSTRUCT_NAME,MEASURE") return `${it.item_id}: slots ${keys}`;
    if (it.slots.MEASURE !== it.phrase) return `${it.item_id}: slot MEASURE is not the phrase`;
    const c = JSON.stringify([it.slots.CONSTRUCT_NAME, it.slots.CONSTRUCT_DEFINITION]);
    if ((constructs.get(it.construct) ?? c) !== c) return `${it.item_id}: construct slots differ from the construct's other items`;
    constructs.set(it.construct, c);
    if (i && it.phrase !== items[i - 1].phrase) {
      if (phrases.has(it.phrase)) return `row ${i}: a phrase's items are not together (P3)`;
      phrases.add(items[i - 1].phrase);
    }
  }
  return null;
}

// Every live pid file (MM/work/*.pid with panel-b1.pid and panel-b3.pid, MM/work/b1|b2|b3/*.pid and the G0 v3 panel), this
// panel's own included unless it names us.
export function livePids(work = WORK) {
  const alive = (f) => { try { const p = Number(fs.readFileSync(f, "utf8").trim()); if (!p || p === process.pid) return false; process.kill(p, 0); return true; } catch { return false; } };
  const ls = (d) => (fs.existsSync(d) ? fs.readdirSync(d) : []).filter((n) => n.endsWith(".pid")).map((n) => path.join(d, n));
  return [...ls(work), ...ls(path.join(work, "b1")), ...ls(path.join(work, "b2")), ...ls(path.join(work, "b3")), G0_PID].filter(alive);
}

// P4: REGISTRATION-B2.json exists, lists MUST_REGISTER, and every file it lists hashes as registered (LF, as register.py).
export function registrationProblems(file = REGISTRATION, must = MUST_REGISTER) {
  if (!fs.existsSync(file)) return [`${rel(file)} absent: register before any request (P4)`];
  const rec = JSON.parse(fs.readFileSync(file, "utf8")), files = rec.files ?? {};
  const out = rec.stage === "B2" ? [] : [`${rel(file)} stage is ${rec.stage}`];
  for (const p of must) if (!(p in files)) out.push(`${p} is not registered`);
  for (const [p, h] of Object.entries(files)) {
    const f = path.join(ROOT, p);
    if (!fs.existsSync(f) || fileSha256(f) !== h) out.push(`${p} changed since registration`);
  }
  return out;
}

// The start-up checks (exit 2): cwd, MM_RUN, --name and the known arguments only.
export function startProblems(cwd, env, argv) {
  const out = [];
  if (path.resolve(cwd).toLowerCase() !== path.resolve(ROOT).toLowerCase()) out.push(`run from the cureallaka root (${ROOT})`);
  if (env.MM_RUN) out.push("leave MM_RUN unset: this driver's run directory is runs/B2 (panel-b1.mjs, brief correction B5)");
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--dry-run") continue;
    if (argv[i] === "--name" || argv[i] === "--concurrency") { i++; continue; }
    out.push(`unknown argument ${JSON.stringify(argv[i])}`);
  }
  const n = argv.indexOf("--name");
  if (n >= 0 && argv[n + 1] !== RUN) out.push(`--name must be ${RUN}`);
  return out;
}

// Every reason the run refuses to start, other than the start-up checks and the registration's.
export function refusals(ctx, items, tracked, concurrency, tiers, paths = PATHS) {
  const out = [];
  const m = itemsMismatch(items, tracked);
  if (m) out.push(`items: ${m}`);
  if (concurrency !== CONCURRENCY) out.push(`--concurrency ${concurrency}: the registered concurrency is ${CONCURRENCY}`);
  if (Math.abs(ctx.cap - CAP) > 1e-12) out.push(`cap $${ctx.cap} is not C $${CAP}`);
  if (CAP > BOX_B2) out.push(`C $${CAP} exceeds box B2's $${BOX_B2}`);
  out.push(...seatProblems(ctx.cfgs), ...tierProblems(tiers));
  for (const f of [paths.ledger, paths.verdicts, paths.runJson, paths.heartbeat, paths.raw])
    if (fs.existsSync(f)) out.push(`${rel(f)} exists: B2 never resumes after a stop without the maintainer`);
  const busy = livePids(paths.work);
  if (busy.length) out.push(`another heavy process is alive (${busy.map(rel).join(", ")}); one at a time`);
  return out;
}

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const dry = argv.includes("--dry-run");
  const start = startProblems(process.cwd(), process.env, argv);
  if (start.length) { console.error(start.join("; ")); process.exit(2); }
  if (dry) noNetwork();
  const concurrency = Number(get("--concurrency", String(CONCURRENCY)));
  const seats = loadSeats(), seats2 = loadSeats2();
  const cfgs = seatsOf(seats, seats2);
  const tiers = tiersOf(seats, cfgs);
  const ledger = new SeatLedger(LEDGER_B2);
  const cap = capOf(ledger);
  const ctx = { mode: "panel", seats, ledger, task: TASK, phase: RUN, cap, cfgs, tpl: readPrompt(TASKS[TASK].prompt),
    outPath: PATHS.verdicts, rawBase: RAW_BASE, guard: makeGuard() };
  const items = readJSONL(ITEMS_FILE), tracked = readJSONL(TRACKED_FILE);
  const refuse = refusals(ctx, items, tracked, concurrency, tiers);
  const seatModels = Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model]));
  if (dry) {
    const wc = worstOf(ctx, items);
    const reg = registrationProblems();
    console.log(JSON.stringify({ dry_run: RUN, run_dir: rel(RUNS_B2), task: TASK, rule: RULE,
      prompt: `registry/prompts/${TASKS[TASK].prompt}`, prompt_sha256: fileSha256(path.join(PROMPTS, TASKS[TASK].prompt)),
      items: items.length, tracked_rows: tracked.length, phrases: new Set(items.map((it) => it.phrase)).size,
      constructs: new Set(items.map((it) => it.construct)).size, seats: seatModels, tiers,
      worst_case_usd_all_seats_every_item: Math.round(wc.worst * 100) / 100,
      worst_case_usd_per_item: Math.round(wc.w * 1e4) / 1e4, worst_case_usd_max_item: Math.round(wc.max * 1e4) / 1e4,
      planning_usd_not_a_check: Math.round(wc.planning * 100) / 100, spent_in_phase: ctx.ledger.spent(RUN),
      cap_for_phase: Math.round(cap * 1e4) / 1e4, cap_c: CAP, box_b2: BOX_B2, concurrency,
      first_item: items[0]?.item_id ?? null, last_item: items.at(-1)?.item_id ?? null,
      ledger: rel(LEDGER_B2), verdicts: rel(ctx.outPath), heartbeat: rel(HB_FILE), pid_file: rel(PID_FILE), raw: rel(RAW_BASE),
      registration: reg.length ? reg : "OK", would_refuse: [...refuse, ...reg] }));
    if (refuse.length || reg.length) process.exitCode = 1;
    return;
  }
  if (refuse.length) throw new Error(`refusing to start: ${refuse.join("; ")}`);
  const reg = registrationProblems();
  if (reg.length) throw new Error(`refusing to start: ${reg.join("; ")}`);
  // The router reads TIER_* at import; set them from the seat files first.
  process.env.TIER_CHEAP = tiers.cheap;
  process.env.TIER_MID = tiers.mid;
  process.env.TIER_FRONTIER = tiers.frontier;
  process.env.TIER_EXPENSIVE = tiers.expensive;
  const router = await import(ROUTER_MJS);
  const rp = routerProblems(router, tiers, cfgs);
  if (rp.length) throw new Error(`refusing to start: ${rp.join("; ")}`);
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  fs.mkdirSync(path.dirname(HB_FILE), { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  let n = 0;
  const beat = (status, last) => fs.writeFileSync(HB_FILE, JSON.stringify({ pid: process.pid, run: RUN, status, rows_this_process: n,
    items: items.length, phase_spend_usd: Math.round(ctx.ledger.spent(RUN) * 1e4) / 1e4, cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat("RUNNING");
  process.stderr.write(`panel-b2: ${RUN} task=${TASK} items=${items.length} concurrency=${concurrency} spent=$${ctx.ledger.spent(RUN).toFixed(4)} cap=$${cap.toFixed(4)}\n`);
  let status = { run: RUN, task: TASK, rule: RULE, seats: seatModels, items: items.length, box_b2: BOX_B2, cap };
  try {
    const done = await runQueue(ctx, items, runItemB2, { concurrency,
      onRow: (row) => { n++; beat("RUNNING", row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state} phase=$${ctx.ledger.spent(RUN).toFixed(4)}\n`); } });
    status = { ...status, status: ctx.guard.hit ? "BLOCKED_PARAMETER" : done.size === items.length ? "COMPLETE" : "INCOMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: ctx.guard.hit ? "BLOCKED_PARAMETER" : e instanceof StopRun ? e.code : "ERROR",
      rows: fs.existsSync(ctx.outPath) ? readJSONL(ctx.outPath).length : 0, reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-b2: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  if (ctx.guard.hit) status.http_400 = ctx.guard.hit;
  ctx.ledger.save();
  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.writeFileSync(path.join(OUT_DIR, "run.json"), JSON.stringify(status, null, 2) + "\n");
  beat(status.status, "END");
  try { if (Number(fs.readFileSync(PID_FILE, "utf8").trim()) === process.pid) fs.unlinkSync(PID_FILE); } catch { /* gone */ }
  process.stderr.write(`panel-b2: ${status.status} ${RUN} phase spend $${ctx.ledger.spent(RUN).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
