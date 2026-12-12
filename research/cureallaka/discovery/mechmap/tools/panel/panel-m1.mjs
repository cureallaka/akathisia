// The M1 gate driver (discovery/mechmap/HANDOFF-2026-10-27 T3; a copy of panel-b3.mjs with M1's names, box and guard).
// Box A (§1.1, D-244): at most $33 at seat prices, hard, measured by its own seat ledger runs/M1/ledger.json and split as
// §4.1 says: phase `gate` $25 (T7) and V-A $8 (T9). A phase's cap is box A minus every other phase of that ledger (V-A
// counted at its $8 share, or its spend when larger), and must equal the phase's share (box = cap check). One phase, `gate`:
//   work/items/m1-gate.jsonl (tools/panel/items_m1.py; the judged rows of runs/M1/gate/items.jsonl, same order)
//     -> runs/M1/gate/verdicts.jsonl and run.json
// The place for a phase `va` ($8) is marked below (V-A, R5); T6 fills it only if it names this driver for V-A.
// Task statement-check-v5, gate-v2's R3 rule, imported unchanged (as panel-b3.mjs): J1 and J2, seat S on J2's content-filter
// abstentions (CLEARED only when J1 and J2, or J1 and S in J2's place, return SUPPORTED), through panel-p3b.mjs's runBothS;
// no arbiter. Abstentions are counted, never retried. Items are judged in file order; before an item starts, spent +
// reserved + the item's worst case (J1, J2 and S) must fit the cap, else the run stops (CAP_REACHED) and the later items
// stay unjudged (NOT_JUDGED:CAP; an unjudged or abstained line counts as not CLEARED, §4.1); each seat call also reserves
// its own worst case (panel-v2.mjs).
// tools/panel/m1_guard.mjs is imported first: before any key, registry file or request is read, it stops this driver
// (exit 5) unless registry/REGISTRATION-M1.json is committed at HEAD and `register.py verify M1` exits 0; then it closes
// the evaluation-layer paths the gate never reads and keeps the gate's inputs read-only. The dry run also closes the network.
// Carried from panel-b3.mjs: MM_RUN must be unset (B5, D-099; lib.mjs's RUNS, runs/P0, is never passed to anything). A 400
// from any seat stops intake and ends the run BLOCKED_PARAMETER (D-098): after it every call is refused without a request,
// and the row of an item that met the 400 or a refusal is not written; the guard never changes or writes a verdict, and
// rows already recorded stay. Changed from panel-b3.mjs: runs/M1/gate/run.json is the heartbeat (§0 rule 3, §4.1): written
// at start and after every recorded row with "status":"RUNNING", and once more at the end with the final status, DONE when
// every item has a row (panel-b3.mjs's COMPLETE), else INCOMPLETE, CAP_REACHED, BLOCKED_PARAMETER or ERROR; there is no
// work/ heartbeat. It never resumes after a stop without the maintainer: it refuses to start while the ledger holds phase gate,
// or runs/M1/gate/verdicts.jsonl, run.json or work/raw/m1/gate/ exists. It also refuses: a cwd other than the root, MM_RUN
// set, not exactly one of --dry-run and --run, an unknown argument, --name other than gate, --concurrency other than the
// registered 4, a seat other than F3's (listed, so the dry run records every seat's model id for R7) or a Fable model in
// any seat or router tier (thrown), items that differ from the tracked judged rows (ids, order, blocks and each slot's
// sha256), a live pid (MM/work/*.pid, MM/work/m1/*.pid, the G0 v3 panel) and registry/REGISTRATION-M1.json not of stage
// M1, not listing MUST_REGISTER, or a MUST_REGISTER file changed since (P4; every other file it lists is register.py
// verify's, in the guard, so this process never opens a closed file). A refusal writes nothing (no pid, no heartbeat).
// The dry run sends nothing and writes nothing; it prints its run directory and every refusal, and exits 1 when there is one.
// Verdict table (ids, enums, hashes, costs; no text). Raw answers: work/raw/m1/gate/ (gitignored). pid work/panel-m1.pid.
// The router also writes cwd/swarm/ledger.json.
//
// Run from the cureallaka root, MM_RUN unset, only after T6's registration (T7: preflight, verify, dry run, gate run):
//   node discovery/mechmap/tools/panel/preflight_m1.mjs
//   py -B discovery/mechmap/tools/register.py verify M1
//   node discovery/mechmap/tools/panel/panel-m1.mjs --dry-run
//   node discovery/mechmap/tools/panel/panel-m1.mjs --run --name gate --concurrency 4
import { noNetwork } from "./m1_guard.mjs"; // FIRST: its body (the registration gate) runs before any other module body
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, MM, WORK, ITEMS_DIR, RAW_DIR, REGISTRY, ROUTER_MJS, readJSONL, fileSha256, sha256 } from "./lib.mjs";
import { loadSeats, TASKS, readPrompt, buildPrompt, SeatLedger } from "./v2lib.mjs";
import { StopRun } from "./panel-v2.mjs";
import { runQueue, G0_PID } from "./panel-p5z.mjs";
import { runBothS } from "./panel-p3b.mjs";
import { loadSeats2 } from "./p3blib.mjs";
import { seatsFor } from "./panel-p3c.mjs";

// Box A (HANDOFF-2026-10-27 §1.1, §4.1): the gate and V-A, at most $33 in all; each share is its phase's cap.
export const BOX_A = 33;
export const SHARES = { gate: 25, va: 8 };
if (Object.values(SHARES).reduce((s, v) => s + v, 0) !== BOX_A) throw new Error("box A's shares do not add up to box A");
export const CONCURRENCY = 4; // as panel-b3.mjs
export const RUN = "gate";
export const TASK = "statement-check-v5";
export const RULE = "both-judges-s";
export const RUNS_M1 = path.join(MM, "runs", "M1");
export const OUT_DIR = path.join(RUNS_M1, RUN);
export const LEDGER_M1 = path.join(RUNS_M1, "ledger.json");
export const ITEMS_FILE = path.join(ITEMS_DIR, "m1-gate.jsonl");
export const TRACKED_FILE = path.join(OUT_DIR, "items.jsonl");
export const RUN_JSON = path.join(OUT_DIR, "run.json"); // also the heartbeat
export const PID_FILE = path.join(WORK, "panel-m1.pid");
export const RAW_BASE = path.join(RAW_DIR, "m1", RUN);
export const REGISTRATION = path.join(REGISTRY, "REGISTRATION-M1.json");
// F3's seats, as panel-b3.mjs (seat S is also panel-p3c.mjs's S_EXPECTED, read from runs/P3B/seat-gate.json).
export const SEATS_F3 = { j1: "z-ai/glm-5.3-flash", j2: "anthropic/claude-opus-5.5", s: "google/gemini-3.8-flash" };
// Files REGISTRATION-M1.json must list, relative to the cureallaka root as register.py writes them.
export const MUST_REGISTER = ["registry/gate-v2.json", "registry/seats-v1.json", "registry/seats-v2.json",
  "registry/prompts/statement-check-v5.txt", "tools/panel/panel-m1.mjs", "tools/panel/m1_guard.mjs", "tools/panel/preflight_m1.mjs",
  "runs/M1/gate/items.jsonl"].map((p) => `discovery/mechmap/${p}`);
const rel = (f) => path.relative(ROOT, f).split(path.sep).join("/");

// ---------------- V-A (R5): the place for phase `va` ($8, SHARES.va) --------------------------------------------------
// Empty. T6 fills it only if it names this driver for V-A: V-A's task, rule, items, tracked rows, outputs and runner, a
// `--name va` branch in main() and its prompt in m1_guard.mjs's READ_ONLY. Until then `--name va` is refused, and V-A's $8
// stays held back from the gate's cap whichever driver runs V-A (§0 rule 11: both phases in runs/M1/ledger.json).
// ----------------------------------------------------------------------------------------------------------------------

// The phase's cap: box A minus every other phase of the M1 seat ledger, a share's phase counted at its share or its spend.
export function capOf(ledger, phase = RUN) {
  const phases = ledger.data.phases ?? {};
  const others = [...new Set([...Object.keys(SHARES), ...Object.keys(phases)])].filter((k) => k !== phase);
  return Math.max(0, BOX_A - others.reduce((s, k) => s + Math.max(SHARES[k] ?? 0, phases[k]?.costUsd ?? 0), 0));
}

// J1 and J2 (seats-v1), seat S (seats-v2, P3b's selected candidate); never a Fable model (thrown).
export function seatsOf(seats, seats2) {
  const cfgs = seatsFor({ mode: "both-s" }, seats, seats2);
  for (const c of Object.values(cfgs)) if (/fable/i.test(c.model)) throw new Error(`no model call may use Fable (${c.model})`);
  return cfgs;
}

// Every seat whose model is not F3's (R7: the dry run records each seat's model id; box C is the orchestrator's ruling).
export const seatChanges = (cfgs) => Object.entries(SEATS_F3).filter(([k, m]) => cfgs[k]?.model !== m)
  .map(([k, m]) => `seat ${k} is ${cfgs[k]?.model ?? "absent"}, not F3's ${m}`);

export function itemWorst(ctx, item) {
  const p = buildPrompt(TASK, item, ctx.tpl);
  return SeatLedger.worstCase(ctx.cfgs.j1, p) + SeatLedger.worstCase(ctx.cfgs.j2, p) + SeatLedger.worstCase(ctx.cfgs.s, p);
}

// D-098's stop-only guard. A call that fails with HTTP 400 (the router's "OpenRouter 400 ..." error) sets `hit`; from then on
// every call is refused without a request. The refusal is an ordinary error, so the seat code records it as it records a
// transport failure; the item's row is then dropped by runItemM1. Each item wraps the router's chat with its own onHit.
export function makeGuard() {
  const guard = { hit: null };
  guard.wrap = (chat, onHit) => async (opts) => {
    if (guard.hit) { onHit(); throw new Error(`M1 400 stop: request refused after HTTP 400 (${guard.hit})`); }
    try { return await chat(opts); } catch (e) {
      if (/^OpenRouter 400\b/.test(String(e?.message ?? e))) { guard.hit ??= `tier ${opts?.tier ?? "?"}`; onHit(); }
      throw e;
    }
  };
  return guard;
}

// One item by R3's rule, after the 400 stop and the item-level cap check. An item that met a 400 or a refusal throws
// StopRun BLOCKED_PARAMETER instead of returning its row, so no verdict of it is written.
export async function runItemM1(ctx, item) {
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

// The panel's items must be the tracked judged rows (runs/M1/gate/items.jsonl, judged true), in the same order. The tracked
// rows hold no slot text, only its sha256 (items_m1.py sha_text: of the UTF-8 text, null when empty), which lib.mjs's
// sha256 reproduces.
const shaText = (t) => (t ? sha256(t) : null);
const SLOT_SHA = [["STATEMENT", "statement_sha256"], ["TITLE", "title_sha256"], ["TEXT", "text_sha256"]];
export function itemsMismatch(items, tracked) {
  const judged = tracked.filter((t) => t.judged === true);
  if (judged.length !== items.length) return `${items.length} items vs ${judged.length} judged rows in ${rel(TRACKED_FILE)}`;
  for (let i = 0; i < items.length; i++) {
    const it = items[i], t = judged[i];
    if (it.task !== TASK || it.route !== "R3") return `${it.item_id}: task ${it.task}, route ${it.route}`;
    for (const k of ["item_id", "stmt_id", "order", "group", "pmid", "route"]) if (it[k] !== t[k]) return `row ${i}: ${k} differs`;
    if (JSON.stringify(it.blocks) !== JSON.stringify(t.blocks)) return `row ${i}: blocks differ`;
    for (const [slot, k] of SLOT_SHA) if (shaText(it.slots?.[slot]) !== t[k]) return `row ${i}: ${slot} sha256 differs`;
    if (i && !(it.order > items[i - 1].order)) return `row ${i}: not in file order`;
  }
  return null;
}

// Every live pid file (MM/work/*.pid, MM/work/m1/*.pid and the G0 v3 panel), this panel's own included unless it names us.
export function livePids(work = WORK) {
  const alive = (f) => { try { const p = Number(fs.readFileSync(f, "utf8").trim()); if (!p || p === process.pid) return false; process.kill(p, 0); return true; } catch { return false; } };
  const ls = (d) => (fs.existsSync(d) ? fs.readdirSync(d) : []).filter((n) => n.endsWith(".pid")).map((n) => path.join(d, n));
  return [...ls(work), ...ls(path.join(work, "m1")), G0_PID].filter(alive);
}

// P4: REGISTRATION-M1.json is of stage M1, lists MUST_REGISTER, and every MUST_REGISTER file hashes as registered (LF, as
// register.py). The other files it lists are not opened here: m1_guard.mjs ran `register.py verify M1` on all of them.
export function registrationProblems(file = REGISTRATION) {
  if (!fs.existsSync(file)) return [`${rel(file)} absent: register before any request (P4)`];
  const rec = JSON.parse(fs.readFileSync(file, "utf8")), files = rec.files ?? {};
  const out = rec.stage === "M1" ? [] : [`${rel(file)} stage is ${rec.stage}`];
  for (const p of MUST_REGISTER) {
    if (!(p in files)) { out.push(`${p} is not registered`); continue; }
    const f = path.join(ROOT, p);
    if (!fs.existsSync(f) || fileSha256(f) !== files[p]) out.push(`${p} changed since registration`);
  }
  return out;
}

// Not exactly one of --dry-run and --run, an unknown argument, or a flag without its value.
export function argumentProblem(argv) {
  if (argv.filter((a) => a === "--run" || a === "--dry-run").length !== 1) return "give exactly one of --dry-run and --run";
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--name" || argv[i] === "--concurrency") { if (i + 1 >= argv.length) return `${argv[i]} needs a value`; i++; continue; }
    if (argv[i] !== "--run" && argv[i] !== "--dry-run") return `unknown argument ${argv[i]}`;
  }
  return null;
}

// Every reason the run refuses to start, other than the registration's.
export function refusals(ctx, items, tracked, concurrency) {
  const out = [];
  const m = itemsMismatch(items, tracked);
  if (m) out.push(`items: ${m}`);
  if (concurrency !== CONCURRENCY) out.push(`--concurrency ${concurrency}: the registered concurrency is ${CONCURRENCY}`);
  out.push(...seatChanges(ctx.cfgs));
  if (Math.abs(ctx.cap - SHARES[RUN]) > 1e-12) out.push(`cap $${ctx.cap} is not phase ${RUN}'s share $${SHARES[RUN]} of box A`);
  if (ctx.ledger.data.phases?.[RUN]) out.push(`${rel(LEDGER_M1)} holds phase ${RUN}: M1 never resumes after a stop without the maintainer`);
  for (const f of [ctx.outPath, RUN_JSON, RAW_BASE])
    if (fs.existsSync(f)) out.push(`${rel(f)} exists: M1 never resumes after a stop without the maintainer`);
  const busy = livePids();
  if (busy.length) out.push(`another heavy process is alive (${busy.map(rel).join(", ")}); one at a time`);
  return out;
}

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (process.env.MM_RUN) { console.error("leave MM_RUN unset: this driver's run directory is runs/M1 (as panel-b3.mjs, B5)"); process.exit(2); }
  const bad = argumentProblem(argv);
  if (bad) { console.error(bad); process.exit(2); }
  if (get("--name", RUN) !== RUN) { console.error(`--name must be ${RUN} (a phase va is T6's, R5)`); process.exit(2); }
  const dry = has("--dry-run");
  if (dry) noNetwork();
  const concurrency = Number(get("--concurrency", String(CONCURRENCY)));
  const seats = loadSeats(), seats2 = loadSeats2();
  const cfgs = seatsOf(seats, seats2);
  const ledger = new SeatLedger(LEDGER_M1);
  const cap = capOf(ledger);
  const ctx = { mode: "panel", seats, ledger, task: TASK, phase: RUN, cap, cfgs, tpl: readPrompt(TASKS[TASK].prompt),
    outPath: path.join(OUT_DIR, "verdicts.jsonl"), rawBase: RAW_BASE, guard: makeGuard() };
  const items = readJSONL(ITEMS_FILE), tracked = readJSONL(TRACKED_FILE);
  const refuse = refusals(ctx, items, tracked, concurrency);
  const seatModels = Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model]));
  const count = (key) => items.reduce((m, it) => ({ ...m, [it[key]]: (m[it[key]] ?? 0) + 1 }), {});
  if (dry) {
    let worst = 0;
    for (const it of items) worst += itemWorst(ctx, it);
    const reg = registrationProblems();
    console.log(JSON.stringify({ dry_run: RUN, run_dir: rel(RUNS_M1), task: TASK, items: items.length, tracked_rows: tracked.length,
      not_judged_rows: tracked.filter((t) => t.judged !== true).length, by_route: count("route"), by_group: count("group"), rule: RULE,
      seats: seatModels, worst_case_usd_all_seats_every_item: Math.round(worst * 100) / 100, spent_in_phase: ctx.ledger.spent(RUN),
      cap_for_phase: Math.round(cap * 1e4) / 1e4, box_a: BOX_A, shares: SHARES, concurrency,
      first_item: items[0]?.item_id ?? null, last_item: items.at(-1)?.item_id ?? null,
      ledger: rel(LEDGER_M1), verdicts: rel(ctx.outPath), heartbeat: rel(RUN_JSON), pid_file: rel(PID_FILE), raw: rel(RAW_BASE),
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
  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  let n = 0;
  let status = { run: RUN, task: TASK, rule: RULE, seats: seatModels, items: items.length, box_a: BOX_A, cap };
  const write = (s) => fs.writeFileSync(RUN_JSON, JSON.stringify(s, null, 2) + "\n");
  const beat = (last) => write({ ...status, status: "RUNNING", rows: n, phase_spend_usd: Math.round(ctx.ledger.spent(RUN) * 1e4) / 1e4,
    last_item: last ?? null });
  beat();
  process.stderr.write(`panel-m1: ${RUN} task=${TASK} items=${items.length} concurrency=${concurrency} spent=$${ctx.ledger.spent(RUN).toFixed(4)} cap=$${cap.toFixed(4)}\n`);
  try {
    const done = await runQueue(ctx, items, runItemM1, { concurrency,
      onRow: (row) => { n++; beat(row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state} phase=$${ctx.ledger.spent(RUN).toFixed(4)}\n`); } });
    status = { ...status, status: ctx.guard.hit ? "BLOCKED_PARAMETER" : done.size === items.length ? "DONE" : "INCOMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: ctx.guard.hit ? "BLOCKED_PARAMETER" : e instanceof StopRun ? e.code : "ERROR",
      rows: fs.existsSync(ctx.outPath) ? readJSONL(ctx.outPath).length : 0, reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-m1: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  if (ctx.guard.hit) status.http_400 = ctx.guard.hit;
  ctx.ledger.save();
  write(status); // the final status, once, after the ledger is saved
  try { if (Number(fs.readFileSync(PID_FILE, "utf8").trim()) === process.pid) fs.unlinkSync(PID_FILE); } catch { /* gone */ }
  process.stderr.write(`panel-m1: ${status.status} ${RUN} phase spend $${ctx.ledger.spent(RUN).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
