// The P3a panel driver (discovery/mechmap/HANDOFF-2026-10-06b P1, P3, P7, P8). MM_RUN=P3A only. Seats from
// registry/seats-v1.json; one call per seat through panel-v2.mjs's judgeSeat (P3 quote, abstention and one-retry
// rules, served check, seat ledger); panel-v2.mjs and v2lib.mjs supply everything else unchanged.
// Runs (box A2 sub-caps; each run is its own phase of the seat ledger runs/P3A/ledger.json):
//   sc-calibration-v5  task statement-check-v5  J1, J2, the arbiter on splits (G0's combine)  cap va-v5.json cap_usd
//   readout-review     task readout-review      J1, J2, the arbiter on splits (not load-bearing)
//                                                cap r3-slice-v1.json caps_usd.readout_review
//   r3-judging         task statement-check-v5  J1 and J2 only: CLEARED when both return SUPPORTED, else NOT_CLEARED
//                                                (gate-v2.json clearance R3; no arbiter call)  cap caps_usd.r3_judging
//   r3-diagnostic      task statement-check-v5  as r3-judging                     cap caps_usd.r3_specificity_diagnostic
// Items: MM/work/items/<run>.jsonl, judged in file order (r3-judging's file is written in P7's order, so a cap stop
// leaves the later items unjudged). Verdict tables (ids, enums, hashes, costs; no text): MM/runs/P3A/<run>/verdicts.jsonl
// and run.json. Raw answers: MM/work/raw/<run>/<seat>/<item_id>.json[.retry] (gitignored). pid work/panel-p3a.pid;
// refuses to start while another mechmap panel or the P3a extractor is alive. No seat may be a Fable model.
//
// Run from the cureallaka root:
//   MM_RUN=P3A node discovery/mechmap/tools/panel/panel-p3a.mjs --name <run> [--concurrency 4] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, ROUTER_MJS, readJSON, readJSONL, appendJSONL, combine } from "./lib.mjs";
import { loadSeats, seatConfig, TASKS, ADDENDUM, readPrompt, buildPrompt, buildArbiterPrompt, judgeJson, SeatLedger, quoteSha } from "./v2lib.mjs";
import { judgeSeat, runItem, StopRun } from "./panel-v2.mjs";

export function runSpecs(reg = REGISTRY) {
  const va5 = readJSON(path.join(reg, "va-v5.json")), sl = readJSON(path.join(reg, "r3-slice-v1.json"));
  const caps = sl.caps_usd;
  const specs = {
    "sc-calibration-v5": { task: "statement-check-v5", mode: "arbiter", cap: va5.cap_usd },
    "readout-review": { task: "readout-review", mode: "arbiter", cap: caps.readout_review },
    "r3-judging": { task: "statement-check-v5", mode: "both-judges", cap: caps.r3_judging },
    "r3-diagnostic": { task: "statement-check-v5", mode: "both-judges", cap: caps.r3_specificity_diagnostic },
  };
  // Box A2: calibration v5 $5, readout review $1, R3 judging $15, the diagnostic $1 (at most $22).
  const box = { "sc-calibration-v5": 5, "readout-review": 1, "r3-judging": 15, "r3-diagnostic": 1 };
  for (const [k, v] of Object.entries(specs)) if (v.cap !== box[k]) throw new Error(`cap mismatch for ${k}: registry ${v.cap} vs box A2 ${box[k]}`);
  return specs;
}

const seatRow = (task, x) => {
  if (!x) return null;
  const { s, meta } = x;
  const t = TASKS[task];
  const row = { verdict: s.verdict, raw: s.raw ?? null, quote_invalid: !!s.quote_invalid, unparseable: !!s.unparseable,
    filtered: !!meta.filtered, attempts: meta.attempts, served_model: meta.served_model, served_provider: meta.served_provider,
    cost_usd: Math.round(meta.cost_usd * 1e6) / 1e6 };
  for (const k of Object.keys(t.enums || {})) row[k] = s[k] ?? null;
  return row;
};

// gate-v2.json clearance R3 (pure; selftest-p3a covers it): CLEARED only when both judges return SUPPORTED.
export function bothJudges(s1, s2) {
  return s1?.verdict === "SUPPORTED" && s2?.verdict === "SUPPORTED" ? "CLEARED" : "NOT_CLEARED";
}

// One R3 item: J1 and J2, never the arbiter.
export async function runBoth(ctx, item) {
  const task = ctx.task;
  const prompt = buildPrompt(task, item, ctx.tpl);
  const j1 = await judgeSeat(ctx, "j1", item, prompt);
  const j2 = await judgeSeat(ctx, "j2", item, prompt);
  const final_state = bothJudges(j1.s, j2.s);
  let quote_sha256 = null;
  if (final_state === "CLEARED") for (const x of [j1, j2]) if (!x.s.quote_invalid && quoteSha(x.s.quote)) { quote_sha256 = quoteSha(x.s.quote); break; }
  return {
    item_id: item.item_id, task, stmt_id: item.stmt_id ?? null, pmid: item.pmid ?? null, group: item.group ?? null,
    j1: seatRow(task, j1), j2: seatRow(task, j2), arbiter: null, arbiter_called: false, rule: "both-judges",
    final_state, problems: [j1.s.problem ?? null, j2.s.problem ?? null], quote_sha256,
    cost_usd: Math.round(((j1.meta.cost_usd ?? 0) + (j2.meta.cost_usd ?? 0)) * 1e6) / 1e6,
  };
}

// Every item once, dispatched in file order; rows already in the table are kept (a resumed run judges the rest).
export async function runQueueP3a(ctx, items, fn, { concurrency = 4, onRow = () => {} } = {}) {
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

export const PID_FILE = path.join(WORK, "panel-p3a.pid");
export const OTHER_PIDS = [path.join(ROOT, "discovery", "schema", "work", "g0", "v3", "panel.pid"),
  ...["panel-p2", "panel-p2b", "panel-p2c", "panel-p2d", "extract-p3a"].map((n) => path.join(WORK, `${n}.pid`))];

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (RUN_NAME !== "P3A") { console.error("MM_RUN=P3A required"); process.exit(2); }
  const specs = runSpecs();
  const name = get("--name");
  const spec = specs[name];
  if (!spec) { console.error(`--name one of ${Object.keys(specs).join(", ")}`); process.exit(2); }
  const seats = loadSeats();
  const concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const cfgs = { j1: seatConfig(seats, "j1"), j2: seatConfig(seats, "j2") };
  if (spec.mode === "arbiter") cfgs.arbiter = seatConfig(seats, "arbiter");
  for (const c of Object.values(cfgs)) if (/fable/i.test(c.model)) throw new Error(`no model call may use Fable (${c.model})`);
  const ctx = { mode: "panel", seats, ledger: new SeatLedger(), task: spec.task, phase: name, cap: spec.cap, cfgs,
    tpl: readPrompt(TASKS[spec.task].prompt), addendum: readPrompt(ADDENDUM),
    outPath: path.join(RUNS, name, "verdicts.jsonl"), rawBase: path.join(RAW_DIR, name) };
  const items = readJSONL(path.join(ITEMS_DIR, `${name}.jsonl`)).filter((it) => it.task === ctx.task);
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of items) {
      const p = buildPrompt(ctx.task, it, ctx.tpl);
      for (const c of Object.values(cfgs)) worst += SeatLedger.worstCase(c, p);
    }
    console.log(JSON.stringify({ dry_run: name, task: ctx.task, rule: spec.mode, items: items.length,
      seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])),
      worst_case_usd_all_seats_every_item: Math.round(worst * 100) / 100, spent_in_phase: ctx.ledger.spent(ctx.phase), cap: ctx.cap }));
    return;
  }
  // P1: the router reads TIER_* at import; set them from the seat file first.
  process.env.TIER_CHEAP = seats.seats.j1.model;
  process.env.TIER_MID = seats.seats.j2.model;
  process.env.TIER_FRONTIER = seats.seats.arbiter.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.frontier.model !== seats.seats.arbiter.model || router.TIERS.cheap.model !== seats.seats.j1.model || router.TIERS.mid.model !== seats.seats.j2.model)
    throw new Error("router tiers do not match the seat file");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  const alive = (f) => { try { const p = Number(fs.readFileSync(f, "utf8").trim()); if (!p) return false; process.kill(p, 0); return true; } catch { return false; } };
  for (const f of [PID_FILE, ...OTHER_PIDS]) if (alive(f)) throw new Error(`another panel or the extractor is running (${path.relative(ROOT, f)}); one at a time`);
  const hbFile = path.join(WORK, `${name}.heartbeat.json`);
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  let n = 0;
  const beat = (last) => fs.writeFileSync(hbFile, JSON.stringify({ pid: process.pid, run: name, rows_this_process: n, items: items.length,
    phase_spend_usd: Math.round(ctx.ledger.spent(ctx.phase) * 1e4) / 1e4, cap: ctx.cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`panel-p3a: ${name} task=${ctx.task} rule=${spec.mode} items=${items.length} concurrency=${concurrency} spent=$${ctx.ledger.spent(ctx.phase).toFixed(4)} cap=$${ctx.cap}\n`);
  let status = { run: name, task: ctx.task, rule: spec.mode, seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])), items: items.length };
  try {
    const fn = spec.mode === "both-judges" ? runBoth : runItem;
    const done = await runQueueP3a(ctx, items, fn, { concurrency,
      onRow: (row) => { n++; beat(row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state} phase=$${ctx.ledger.spent(ctx.phase).toFixed(4)}\n`); } });
    status = { ...status, status: done.size === items.length ? "COMPLETE" : "INCOMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-p3a: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  ctx.ledger.save();
  fs.mkdirSync(path.join(RUNS, name), { recursive: true });
  fs.writeFileSync(path.join(RUNS, name, "run.json"), JSON.stringify(status, null, 2) + "\n");
  beat("END");
  try { fs.unlinkSync(PID_FILE); } catch { /* already gone */ }
  process.stderr.write(`panel-p3a: ${status.status} ${name} phase spend $${ctx.ledger.spent(ctx.phase).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
