// seatcal-a1.mjs -- the arbiter-seat gate re-run under amendment 1 (registry/seatcal-amendment-1.json; maintainer
// instruction 2026-10-04). It is panel-v2.mjs --mode seatcal with one change: the served check prices
// cache reads and cache writes (servedCheckA1). callSeat / judgeSeat / the seatcal item / the plain queue
// are copied from panel-v2.mjs unchanged apart from that call, so panel-v2.mjs and v2lib.mjs stay
// byte-identical and the SEATCAL and P0PANEL records keep verifying.
//
// Run from the cureallaka root (the router writes cwd/swarm/ledger.json):
//   node discovery/mechmap/tools/panel/seatcal-a1.mjs --candidate openai/gpt-6.1-sol [--concurrency 4] [--dry-run]
// Outputs: runs/P0/seatcal-a1/<slug>-verdicts.jsonl and <slug>-run.json (no text); raw answers in
// work/raw/seatcal-a1/<slug>/ (gitignored); seat-ledger phase "seatcal-a1:<model>".
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, REGISTRY, ROUTER_MJS, readJSON, readJSONL, appendJSONL, shuffle, sleep } from "./lib.mjs";
import { loadSeats, seatConfig, chatOptions, TASKS, readPrompt, buildSeatcalPrompt, sanitizeSeat, SeatLedger, quoteSha, candidateSlug, A2 } from "./v2lib.mjs";
import { StopRun, SEATCAL_SHUFFLE_SEED } from "./panel-v2.mjs";

export const AMENDMENT_FILE = path.join(REGISTRY, "seatcal-amendment-1.json");
export const GATE_DIR = path.join(RUNS, "seatcal-a1");
export const PHASE = (model) => `seatcal-a1:${model}`;
const reEsc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

// Amendment 1 served check: expected = uncached x in + cached x cache_read + cache_write x cache_write + out x out.
export function servedCheckA1(res, cfg, prices) {
  if (!cfg.sol) return { ok: true, checked: false };
  if (!prices || prices.cache_read == null || prices.cache_write == null) throw new Error(`${cfg.model}: amendment-1 cache prices missing`);
  const u = res?.usage || {};
  const P = u.prompt_tokens ?? 0, O = u.completion_tokens ?? 0;
  const R = u.prompt_tokens_details?.cached_tokens ?? 0, W = u.prompt_tokens_details?.cache_write_tokens ?? 0;
  const uncached = Math.max(0, P - R - W);
  const expected = (uncached * prices.in + R * prices.cache_read + W * prices.cache_write + O * prices.out) / 1e6;
  const cost = typeof u.cost === "number" ? u.cost : null;
  const providerOk = res?.servedProvider === "OpenAI";
  const modelOk = res?.servedModel === cfg.model || new RegExp(`^${reEsc(cfg.model)}-\\d{8}$`).test(String(res?.servedModel ?? ""));
  const costOk = cost != null && expected > 0 && Math.abs(cost - expected) <= 0.05 * expected;
  return { ok: providerOk && modelOk && costOk, checked: true, providerOk, modelOk, costOk, cost, expected, cached: R, cache_write: W };
}

// ---------------- copied from panel-v2.mjs (served check swapped for servedCheckA1) ----------------
export async function callSeatA1(ctx, cfg, prompt, rawFile) {
  const worst = SeatLedger.worstCase(cfg, prompt);
  for (;;) {
    if (ctx.ledger.spent(ctx.priorPhase) + ctx.ledger.spent(ctx.phase) + (ctx.ledger.reserved[ctx.phase] ?? 0) + worst <= ctx.cap + 1e-12) { ctx.ledger.reserve(ctx.phase, worst); break; }
    if (!ctx.ledger.inFlight(ctx.phase)) throw new StopRun("CAP_REACHED", `${ctx.phase} + ${ctx.priorPhase} spent $${(ctx.ledger.spent(ctx.phase) + ctx.ledger.spent(ctx.priorPhase)).toFixed(4)} + worst case $${worst.toFixed(4)} > cap $${ctx.cap}`);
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
    sc = servedCheckA1(res, cfg, ctx.prices);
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

export async function judgeArbiterA1(ctx, item, prompt) {
  const cfg = ctx.cfgs.arbiter;
  let s = null;
  const meta = { attempts: 0, filtered: false, served_model: null, served_provider: null, cost_usd: 0, last_kind: null };
  for (let attempt = 0; attempt < 2; attempt++) {
    const rawFile = path.join(ctx.rawBase, "arbiter", `${item.item_id}.json${attempt ? ".retry" : ""}`);
    const r = await callSeatA1(ctx, cfg, prompt, rawFile);
    meta.attempts = attempt + 1;
    meta.served_model = r.rec.served_model; meta.served_provider = r.rec.served_provider;
    meta.cost_usd += r.rec.cost_usd ?? 0;
    meta.last_kind = r.kind;
    if (r.kind === "filtered") { meta.filtered = true; s = { verdict: "CANNOT_DETERMINE", raw: null, quote: "", quote_invalid: false, unparseable: false }; break; }
    if (r.kind === "ok") {
      s = sanitizeSeat("seatcal", ctx.parseJsonLoose(r.res.message?.content ?? ""), item);
      if (!s.unparseable) break;
    } else {
      s = { verdict: "CANNOT_DETERMINE", raw: null, quote: "", quote_invalid: false, unparseable: true };
    }
  }
  return { s, meta };
}

const SEATCAL_STATE = { SUPPORTED: "FAITHFUL", NOT_SUPPORTED: "NOT_FAITHFUL", CANNOT_DETERMINE: "CANNOT_DETERMINE" };
export async function runSeatcalItemA1(ctx, item) {
  const { s, meta } = await judgeArbiterA1(ctx, item, buildSeatcalPrompt(item, ctx.tpl, ctx.seats));
  const arbiter = { verdict: s.verdict, raw: s.raw ?? null, quote_invalid: !!s.quote_invalid, unparseable: !!s.unparseable,
    filtered: !!meta.filtered, attempts: meta.attempts, served_model: meta.served_model, served_provider: meta.served_provider,
    cost_usd: Math.round(meta.cost_usd * 1e6) / 1e6, problem: s.problem ?? null };
  return { item_id: item.item_id, set: item.set, type: item.type ?? null, pmid: item.pmid, candidate: ctx.cfgs.arbiter.model, amendment: "SEATCAL-A1",
    arbiter, final_state: SEATCAL_STATE[s.verdict], quote_sha256: s.verdict !== "CANNOT_DETERMINE" ? quoteSha(s.quote) : null };
}

export async function runQueueA1(ctx, items, { concurrency = 4, onRow = () => {} } = {}) {
  const done = new Map();
  if (fs.existsSync(ctx.outPath)) for (const l of fs.readFileSync(ctx.outPath, "utf8").split(/\r?\n/)) { if (l.trim()) { const r = JSON.parse(l); done.set(r.item_id, r); } }
  let next = 0, failed = null;
  const worker = async () => {
    while (!failed && next < items.length) {
      const item = items[next++];
      if (done.has(item.item_id)) continue;
      let row;
      try { row = await runSeatcalItemA1(ctx, item); } catch (e) { failed = e; return; }
      appendJSONL(ctx.outPath, row);
      done.set(item.item_id, row);
      onRow(row);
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
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  const seats = loadSeats(), amend = readJSON(AMENDMENT_FILE);
  const cand = get("--candidate");
  if (!amend.rerun.candidates.includes(cand)) { console.error(`--candidate must be one of ${amend.rerun.candidates.join(", ")} (amendment 1)`); process.exit(2); }
  const slug = candidateSlug(cand);
  const ctx = { mode: "seatcal", task: "seatcal", seats, ledger: new SeatLedger(), phase: PHASE(cand), priorPhase: `seatcal:${cand}`,
    cap: A2[cand], prices: amend.prices_usd_per_mtok[cand], cfgs: { arbiter: seatConfig(seats, "arbiter", { candidate: cand }) },
    tpl: readPrompt(TASKS.seatcal.prompt), outPath: path.join(GATE_DIR, `${slug}-verdicts.jsonl`), rawBase: path.join(RAW_DIR, "seatcal-a1", slug) };
  const items = shuffle(readJSONL(path.join(ITEMS_DIR, "seatcal.jsonl")), SEATCAL_SHUFFLE_SEED);
  if (argv.includes("--dry-run")) {
    for (const it of items) buildSeatcalPrompt(it, ctx.tpl, seats);
    console.log(JSON.stringify({ dry_run: `seatcal-a1-${slug}`, items: items.length, candidate: cand, cap: ctx.cap, prior_spend: ctx.ledger.spent(ctx.priorPhase), phase_spend: ctx.ledger.spent(ctx.phase), prices: ctx.prices }));
    return;
  }
  process.env.TIER_CHEAP = seats.seats.j1.model; process.env.TIER_MID = seats.seats.j2.model; process.env.TIER_FRONTIER = cand;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.frontier.model !== cand) throw new Error("router frontier tier does not match the candidate");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  const runName = `seatcal-a1-${slug}`, pidFile = path.join(WORK, `${runName}.pid`), hbFile = path.join(WORK, `${runName}.heartbeat.json`);
  fs.mkdirSync(WORK, { recursive: true }); fs.writeFileSync(pidFile, String(process.pid));
  let n = 0;
  const beat = (last) => fs.writeFileSync(hbFile, JSON.stringify({ pid: process.pid, run: runName, rows_this_process: n, items: items.length, phase_spend_usd: ctx.ledger.spent(ctx.phase), cap: ctx.cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`seatcal-a1: ${runName} items=${items.length} phase=${ctx.phase} prior=$${ctx.ledger.spent(ctx.priorPhase).toFixed(4)} cap=$${ctx.cap}\n`);
  let status = { run: runName, amendment: "SEATCAL-A1", candidate: cand, items: items.length };
  try {
    const done = await runQueueA1(ctx, items, { concurrency: Math.max(1, Number(get("--concurrency", "4")) || 4),
      onRow: (row) => { n++; beat(row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state} phase=$${ctx.ledger.spent(ctx.phase).toFixed(4)}\n`); } });
    status = { ...status, status: "COMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`seatcal-a1: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  ctx.ledger.save();
  fs.mkdirSync(GATE_DIR, { recursive: true });
  fs.writeFileSync(path.join(GATE_DIR, `${slug}-run.json`), JSON.stringify(status, null, 2) + "\n");
  beat("END");
  try { fs.unlinkSync(pidFile); } catch { /* gone */ }
  process.stderr.write(`seatcal-a1: ${status.status} ${runName} phase spend $${ctx.ledger.spent(ctx.phase).toFixed(4)}\n`);
}
if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
