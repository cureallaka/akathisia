// copied from cureallaka@51c36ed discovery/schema/g0/tools/panel-v2.mjs (last changed dc84170) and adapted for
// the Mechanism Map P0 panels (discovery/mechmap/HANDOFF-2026-10-04.md T1): seats from
// registry/seats-v1.json (P1); no temperature on Sol / Sol Pro calls; served check and seat ledger
// (P1); the P2 mapping and G0's combine(); the P3 quote, abstention and one-retry rules; box A2 caps.
// HANDOFF-2026-10-05 (P2 pilot): MM_RUN=P2 selects runs/P2 and the $20 cap; pid work/panel-p2.pid; refuses to
// start while the G0 v3 panel or another P2 panel is alive; task statement-check (v2lib.mjs).
//
// Run from the cureallaka root (the router writes cwd/swarm/ledger.json):
//   node discovery/mechmap/tools/panel/panel-v2.mjs --mode seatcal --candidate openai/gpt-6.1-sol [--concurrency 4]
//   node discovery/mechmap/tools/panel/panel-v2.mjs --mode panel --task <task> --name <run> [--concurrency 4] [--stop-at-first-cleared]
//   add --dry-run to build and check every prompt with no model call (counts and worst-case cost only)
// Items: MM/work/items/<run>.jsonl (seatcal: seatcal.jsonl). Verdict tables (ids, enums, hashes, costs;
// no text): MM/runs/P0/<run>/verdicts.jsonl (seatcal: MM/runs/P0/seatcal/sol-verdicts.jsonl, sol-pro-verdicts.jsonl).
// Raw answers: MM/work/raw/<run>/<seat>/<item_id>.json[.retry] (gitignored).
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, ROUTER_MJS, readJSON, readJSONL, appendJSONL, shuffle, combine, sleep } from "./lib.mjs";
import {
  loadSeats, seatConfig, chatOptions, TASKS, ADDENDUM, readPrompt, buildPrompt, buildArbiterPrompt, buildSeatcalPrompt,
  sanitizeSeat, judgeJson, incidenceClass, combineIncidence, servedCheck, SeatLedger, seatcalCap, A2, quoteSha, candidateSlug,
} from "./v2lib.mjs";

export const SEATCAL_SHUFFLE_SEED = 20261005; // the G0 v3 calibration seed; run order only
export class StopRun extends Error {
  constructor(code, message) { super(`${code}: ${message}`); this.code = code; }
}

// ---------------- one call, classified ----------------
// kind: ok | filtered | empty | length | transport. Throws StopRun for cap, effort, routing and
// account-level failures (never turned into a verdict).
export async function callSeat(ctx, cfg, prompt, rawFile) {
  const worst = SeatLedger.worstCase(cfg, prompt);
  for (;;) {
    if (ctx.ledger.canReserve(ctx.phase, ctx.cap, worst)) { ctx.ledger.reserve(ctx.phase, worst); break; }
    if (!ctx.ledger.inFlight(ctx.phase)) throw new StopRun("CAP_REACHED", `${ctx.phase} spent $${ctx.ledger.spent(ctx.phase).toFixed(4)} + worst case $${worst.toFixed(4)} > cap $${ctx.cap}`);
    await sleep(ctx.waitMs ?? 2000);
  }
  let res = null, err = null;
  const timeoutMs = cfg.sol ? (cfg.model.endsWith("-pro") ? 30 : 20) * 60000 : 10 * 60000;
  try {
    res = await ctx.chat(chatOptions(cfg, prompt, ctx.noSignal ? undefined : AbortSignal.timeout(timeoutMs)));
  } catch (e) { err = e; }
  ctx.ledger.release(ctx.phase, worst);
  const rec = { seat: cfg.seat, model: cfg.model, finish_reason: res?.finishReason ?? null, usage: res?.usage ?? null,
    served_model: res?.servedModel ?? null, served_provider: res?.servedProvider ?? null };
  if (err) {
    const msg = String(err?.message ?? err);
    rec.error = msg.slice(0, 600);
    writeRaw(rawFile, { ...rec, prompt, content: null });
    if (/^BUDGET EXHAUSTED/.test(msg)) throw new StopRun("BLOCKED_SYSTEM", "router budget exhausted");
    const m = /^OpenRouter (\d{3})/.exec(msg);
    const status = m ? Number(m[1]) : null;
    if (status === 401 || status === 402) throw new StopRun("BLOCKED_SYSTEM", `HTTP ${status} from OpenRouter`);
    if (status === 403 && /moderat|flagged/i.test(msg)) return { kind: "filtered", res: null, rec };
    if (cfg.sol && status && status >= 400 && status < 500) {
      if (status === 400 && /effort/i.test(msg)) throw new StopRun("BLOCKED_EFFORT", `${cfg.model} rejected reasoning effort max (HTTP 400)`);
      throw new StopRun("BLOCKED_ROUTING", `${cfg.model} request rejected (HTTP ${status})`);
    }
    return { kind: "transport", res: null, rec };
  }
  const content = String(res?.message?.content ?? "");
  const empty = !content.trim() && !res?.usage;
  let sc = { ok: true, checked: false };
  if (cfg.sol && !empty) {
    sc = servedCheck(res, cfg);
    rec.served_check = sc;
  }
  const cost = ctx.ledger.add(ctx.phase, cfg, res?.usage, { isVoid: !sc.ok });
  ctx.ledger.save();
  rec.cost_usd = cost;
  writeRaw(rawFile, { ...rec, prompt, content });
  if (!sc.ok) throw new StopRun("BLOCKED_ROUTING", `${cfg.model} served check failed (provider ${sc.providerOk}, model ${sc.modelOk}, cost ${sc.costOk}); call void`);
  if (res?.finishReason === "content_filter") return { kind: "filtered", res, rec };
  if (empty) return { kind: "empty", res, rec };
  if (res?.finishReason === "length") return { kind: "length", res, rec };
  return { kind: "ok", res, rec };
}

function writeRaw(f, obj) {
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f, JSON.stringify(obj, null, 2));
}

// ---------------- one seat, with P3 (one retry for transport/parse/length; filtered never retried) ----------------
export async function judgeSeat(ctx, seatName, item, prompt) {
  const cfg = ctx.cfgs[seatName];
  const task = ctx.task;
  let s = null, meta = { attempts: 0, filtered: false, served_model: null, served_provider: null, cost_usd: 0, last_kind: null };
  for (let attempt = 0; attempt < 2; attempt++) {
    const rawFile = path.join(ctx.rawBase, seatName, `${item.item_id}.json${attempt ? ".retry" : ""}`);
    const r = await callSeat(ctx, cfg, prompt, rawFile);
    meta.attempts = attempt + 1;
    meta.served_model = r.rec.served_model; meta.served_provider = r.rec.served_provider;
    meta.cost_usd += r.rec.cost_usd ?? 0;
    meta.last_kind = r.kind;
    if (r.kind === "filtered") { meta.filtered = true; s = { verdict: "CANNOT_DETERMINE", raw: null, quote: "", quote_invalid: false, unparseable: false }; break; }
    if (r.kind === "ok") {
      s = sanitizeSeat(task, ctx.parseJsonLoose(r.res.message?.content ?? ""), item);
      if (!s.unparseable) break;
    } else {
      s = { verdict: "CANNOT_DETERMINE", raw: null, quote: "", quote_invalid: false, unparseable: true };
    }
  }
  return { s, meta };
}

const seatRow = (task, x) => {
  if (!x) return null;
  const { s, meta } = x;
  const t = TASKS[task];
  const row = { verdict: s.verdict, raw: s.raw ?? null, quote_invalid: !!s.quote_invalid, unparseable: !!s.unparseable,
    filtered: !!meta.filtered, attempts: meta.attempts, served_model: meta.served_model, served_provider: meta.served_provider,
    cost_usd: Math.round(meta.cost_usd * 1e6) / 1e6 };
  for (const k of Object.keys(t.enums || {})) row[k] = s[k] ?? null;
  if (t.targets) row.targets = s.targets ?? [];
  if (t.classBased) row.class = incidenceClass(s);
  return row;
};
const SEATCAL_STATE = { SUPPORTED: "FAITHFUL", NOT_SUPPORTED: "NOT_FAITHFUL", CANNOT_DETERMINE: "CANNOT_DETERMINE" };

// ---------------- one item ----------------
export async function runItem(ctx, item) {
  const task = ctx.task;
  if (ctx.mode === "seatcal") {
    const a = await judgeSeat(ctx, "arbiter", item, buildSeatcalPrompt(item, ctx.tpl, ctx.seats));
    return {
      item_id: item.item_id, set: item.set, type: item.type ?? null, pmid: item.pmid, candidate: ctx.cfgs.arbiter.model,
      arbiter: seatRow(task, a), final_state: SEATCAL_STATE[a.s.verdict],
      quote_sha256: a.s.verdict !== "CANNOT_DETERMINE" ? quoteSha(a.s.quote) : null,
    };
  }
  const t = TASKS[task];
  const prompt = buildPrompt(task, item, ctx.tpl);
  const j1 = await judgeSeat(ctx, "j1", item, prompt);
  const j2 = await judgeSeat(ctx, "j2", item, prompt);
  const loadBearing = !!t.loadBearing;
  let arb = null, comb;
  const arbiterPrompt = () => buildArbiterPrompt(task, item, ctx.tpl, ctx.addendum, judgeJson(task, j1.s), j2.meta.filtered ? "ABSTAINED" : judgeJson(task, j2.s));
  if (t.classBased) {
    const c1 = incidenceClass(j1.s), c2 = incidenceClass(j2.s);
    const needArb = !(c1 === c2) && !(c1 === "CANNOT_DETERMINE" && c2 === "CANNOT_DETERMINE");
    if (needArb) arb = await judgeSeat(ctx, "arbiter", item, arbiterPrompt());
    comb = combineIncidence(c1, c2, arb ? incidenceClass(arb.s) : undefined);
  } else {
    const split = (j1.s.verdict === "SUPPORTED") !== (j2.s.verdict === "SUPPORTED");
    if (split) arb = await judgeSeat(ctx, "arbiter", item, arbiterPrompt());
    comb = combine(j1.s, j2.s, arb ? arb.s : null, loadBearing);
  }
  // The quote of record: a CLEARED item's first non-empty valid quote among the seats that cleared it.
  let quote_sha256 = null;
  if (comb.final_state === "CLEARED" && t.quote) {
    const order = comb.arbiter_called ? [arb, j1, j2] : [j1, j2];
    for (const x of order) {
      if (!x || x.s.quote_invalid) continue;
      const ok = t.classBased ? true : x.s.verdict === "SUPPORTED";
      if (ok && quoteSha(x.s.quote)) { quote_sha256 = quoteSha(x.s.quote); break; }
    }
  }
  const row = {
    item_id: item.item_id, task, group: item.group ?? null, order: item.order ?? null, pmid: item.pmid ?? null,
    j1: seatRow(task, j1), j2: seatRow(task, j2), arbiter: seatRow(task, arb), arbiter_called: !!comb.arbiter_called,
    load_bearing: loadBearing, final_state: comb.final_state, quote_sha256,
    cost_usd: Math.round(((j1.meta.cost_usd ?? 0) + (j2.meta.cost_usd ?? 0) + (arb?.meta.cost_usd ?? 0)) * 1e6) / 1e6,
  };
  if (t.classBased) {
    row.class = comb.class;
    const d1 = j1.s.design ?? null, d2 = j2.s.design ?? null;
    row.design = comb.final_state === "CLEARED" ? (d1 && d1 === d2 ? d1 : "DISAGREE") : null;
  }
  if (t.enums?.basis) row.basis = j1.s.basis && j1.s.basis === j2.s.basis ? j1.s.basis : (comb.arbiter_called && arb?.s.basis ? arb.s.basis : "DISAGREE");
  if (t.targets && comb.final_state === "CLEARED") {
    const src = comb.arbiter_called ? [arb] : [j1, j2];
    const seen = new Map();
    for (const x of src) for (const g of x?.s.targets ?? []) if (!seen.has(g.toLowerCase())) seen.set(g.toLowerCase(), g);
    row.targets = [...seen.values()].sort();
  }
  return row;
}

// ---------------- the queue ----------------
// Plain mode: every item once (seatcal in seeded shuffled order, panels in file order). Group mode
// (--stop-at-first-cleared): each group's items in `order`, stopping at the group's first CLEARED.
export async function runQueue(ctx, items, { concurrency = 4, stopAtFirstCleared = false, onRow = () => {} } = {}) {
  const done = new Map();
  if (fs.existsSync(ctx.outPath)) for (const l of fs.readFileSync(ctx.outPath, "utf8").split(/\r?\n/)) {
    if (!l.trim()) continue;
    const r = JSON.parse(l); done.set(r.item_id, r);
  }
  let units;
  if (stopAtFirstCleared) {
    const g = new Map();
    for (const it of items) { if (!g.has(it.group)) g.set(it.group, []); g.get(it.group).push(it); }
    units = [...g.values()].map((arr) => arr.slice().sort((a, b) => a.order - b.order));
  } else units = items.map((it) => [it]);
  let next = 0, failed = null;
  const worker = async () => {
    while (!failed && next < units.length) {
      const unit = units[next++];
      for (const item of unit) {
        if (failed) return;
        let row = done.get(item.item_id);
        if (!row) {
          try { row = await runItem(ctx, item); } catch (e) { failed = e; return; }
          appendJSONL(ctx.outPath, row);
          done.set(item.item_id, row);
          onRow(row);
        }
        if (stopAtFirstCleared && row.final_state === "CLEARED") break;
      }
    }
  };
  await Promise.all(Array.from({ length: Math.max(1, concurrency) }, worker));
  if (failed) throw failed;
  return done;
}

// ---------------- CLI ----------------
async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  const seats = loadSeats();
  const mode = get("--mode");
  const concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const ctx = { mode, seats, ledger: new SeatLedger() };
  let itemsPath, statusPath, runName;
  if (mode === "seatcal") {
    const cand = get("--candidate");
    if (!seats.selection.order.includes(cand)) { console.error(`--candidate must be one of ${seats.selection.order.join(", ")}`); process.exit(2); }
    const slug = candidateSlug(cand);
    runName = `seatcal-${slug}`;
    Object.assign(ctx, { task: "seatcal", phase: `seatcal:${cand}`, cap: seatcalCap(seats, cand),
      cfgs: { arbiter: seatConfig(seats, "arbiter", { candidate: cand }) },
      tpl: readPrompt(TASKS.seatcal.prompt), outPath: path.join(RUNS, "seatcal", `${slug}-verdicts.jsonl`),
      rawBase: path.join(RAW_DIR, "seatcal", slug) });
    itemsPath = path.join(ITEMS_DIR, "seatcal.jsonl");
    statusPath = path.join(RUNS, "seatcal", `${slug}-run.json`);
  } else if (mode === "panel") {
    const task = get("--task"), name = get("--name");
    if (!TASKS[task] || task === "seatcal" || !name || !/^[a-z0-9-]+$/.test(name)) { console.error("--task <task> --name <run> required"); process.exit(2); }
    runName = name;
    Object.assign(ctx, { task, phase: "tasks", cap: A2.tasks,
      cfgs: { j1: seatConfig(seats, "j1"), j2: seatConfig(seats, "j2"), arbiter: seatConfig(seats, "arbiter") },
      tpl: readPrompt(TASKS[task].prompt), addendum: readPrompt(ADDENDUM),
      outPath: path.join(RUNS, name, "verdicts.jsonl"), rawBase: path.join(RAW_DIR, name) });
    itemsPath = path.join(ITEMS_DIR, `${name}.jsonl`);
    statusPath = path.join(RUNS, name, "run.json");
    // HANDOFF-2026-10-05 P1: the P2 cap is box A2's $20, the registered va-v1.json cap_usd.
    if (!(A2.tasks > 0)) { console.error(`no task-panel cap for run directory ${RUN_NAME}`); process.exit(2); }
    if (RUN_NAME === "P2" && readJSON(path.join(REGISTRY, "va-v1.json")).cap_usd !== A2.tasks) throw new Error("P2 cap mismatch: va-v1.json cap_usd vs A2.tasks");
    // HANDOFF-2026-10-05b P1: the P2B cap is box A2's $10, the registered va-v2.json cap_usd.
    if (RUN_NAME === "P2B" && readJSON(path.join(REGISTRY, "va-v2.json")).cap_usd !== A2.tasks) throw new Error("P2B cap mismatch: va-v2.json cap_usd vs A2.tasks");
    // HANDOFF-2026-10-05c P1: the P2C cap is box A2's $5, the registered va-v3.json cap_usd.
    if (RUN_NAME === "P2C" && readJSON(path.join(REGISTRY, "va-v3.json")).cap_usd !== A2.tasks) throw new Error("P2C cap mismatch: va-v3.json cap_usd vs A2.tasks");
    // HANDOFF-2026-10-06 P1: the P2D cap is box A2's $5, the registered va-v4.json cap_usd.
    if (RUN_NAME === "P2D" && readJSON(path.join(REGISTRY, "va-v4.json")).cap_usd !== A2.tasks) throw new Error("P2D cap mismatch: va-v4.json cap_usd vs A2.tasks");
  } else { console.error("--mode seatcal|panel"); process.exit(2); }

  let items = readJSONL(itemsPath).filter((it) => ctx.mode === "seatcal" || it.task === ctx.task);
  if (ctx.mode === "seatcal") items = shuffle(items, SEATCAL_SHUFFLE_SEED);
  // dry run: build every prompt (throws on an unfilled slot), print counts and worst cases only
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of items) {
      const p = ctx.mode === "seatcal" ? buildSeatcalPrompt(it, ctx.tpl, seats) : buildPrompt(ctx.task, it, ctx.tpl);
      for (const c of Object.values(ctx.cfgs)) worst += SeatLedger.worstCase(c, p);
    }
    console.log(JSON.stringify({ dry_run: runName, items: items.length, seats: Object.fromEntries(Object.entries(ctx.cfgs).map(([k, c]) => [k, c.model])),
      worst_case_usd_all_seats_every_item: Math.round(worst * 100) / 100, spent_in_phase: ctx.ledger.spent(ctx.phase), cap: ctx.cap }));
    return;
  }
  // P1: the router reads TIER_* at import; set them from the seat file first.
  process.env.TIER_CHEAP = seats.seats.j1.model;
  process.env.TIER_MID = seats.seats.j2.model;
  process.env.TIER_FRONTIER = ctx.cfgs.arbiter.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.frontier.model !== ctx.cfgs.arbiter.model || router.TIERS.cheap.model !== seats.seats.j1.model || router.TIERS.mid.model !== seats.seats.j2.model)
    throw new Error("router tiers do not match the seat file");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;

  // HANDOFF-2026-10-05 P1: one panel at a time on this machine (the router rewrites swarm/ledger.json).
  const alive = (f) => { try { const p = Number(fs.readFileSync(f, "utf8").trim()); if (!p) return false; process.kill(p, 0); return true; } catch { return false; } };
  const otherPids = [path.join(ROOT, "discovery", "schema", "work", "g0", "v3", "panel.pid"), path.join(WORK, "panel-p2.pid"), path.join(WORK, "panel-p2b.pid"), path.join(WORK, "panel-p2c.pid"), path.join(WORK, "panel-p2d.pid")];
  for (const f of otherPids) if (alive(f)) throw new Error(`another panel is running (${path.relative(ROOT, f)}); one panel at a time`);
  const pidName = { P2: "panel-p2", P2B: "panel-p2b", P2C: "panel-p2c", P2D: "panel-p2d" }[RUN_NAME] ?? runName; // HANDOFF-2026-10-05b T7: work/panel-p2b.pid; 10-05c T6: work/panel-p2c.pid; 10-06 T4: work/panel-p2d.pid
  const pidFile = path.join(WORK, `${pidName}.pid`), hbFile = path.join(WORK, `${runName}.heartbeat.json`);
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(pidFile, String(process.pid));
  let n = 0;
  const beat = (last) => fs.writeFileSync(hbFile, JSON.stringify({ pid: process.pid, run: runName, rows_this_process: n, items: items.length,
    phase_spend_usd: Math.round(ctx.ledger.spent(ctx.phase) * 1e4) / 1e4, cap: ctx.cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`panel-v2: ${runName} task=${ctx.task} items=${items.length} concurrency=${concurrency} phase=${ctx.phase} spent=$${ctx.ledger.spent(ctx.phase).toFixed(4)} cap=$${ctx.cap}\n`);
  let status = { run: runName, task: ctx.task, seats: Object.fromEntries(Object.entries(ctx.cfgs).map(([k, c]) => [k, c.model])), items: items.length };
  try {
    const done = await runQueue(ctx, items, { concurrency, stopAtFirstCleared: has("--stop-at-first-cleared"),
      onRow: (row) => { n++; beat(row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state}${row.class ? "/" + row.class : ""} phase=$${ctx.ledger.spent(ctx.phase).toFixed(4)}\n`); } });
    status = { ...status, status: "COMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-v2: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  ctx.ledger.save();
  fs.mkdirSync(path.dirname(statusPath), { recursive: true });
  fs.writeFileSync(statusPath, JSON.stringify(status, null, 2) + "\n");
  beat("END");
  try { fs.unlinkSync(pidFile); } catch { /* already gone */ }
  process.stderr.write(`panel-v2: ${status.status} ${runName} phase spend $${ctx.ledger.spent(ctx.phase).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
