// The R3 extractor (discovery/mechmap/HANDOFF-2026-10-06b P5, T4; registry/r3-slice-v1.json `extractor`, box E2).
// One call per selected paper through swarm/router.mjs: model openai/gpt-6.1-sol (the frontier tier, set from the
// registry before the router is imported), reasoning {effort: "medium"}, the arbiter seat's provider object from
// seats-v1.json (OpenAI only, no fallbacks), seed 20261051, maxTokens 16000, usageInclude, no temperature, and the
// arbiter seat's served check (seatcal amendment 1: cache reads and writes priced). The extractor reads; it never
// assigns an identifier and never judges.
// Rules: an HTTP 400 that names the effort stops the run, BLOCKED_EFFORT (never substituted); a served-check failure
// voids the call and stops the run, BLOCKED_ROUTING; HTTP 401/402 or an exhausted router budget, BLOCKED_SYSTEM. A
// transport failure, an unparseable answer (router parseJsonLoose must give an object with a `statements` array) or a
// length stop is retried once; then the paper is EXTRACTION_FAILED (counted). Before every call the ledger reserves
// the call's worst case; spent + reserved + worst case above the $15 cap stops the run, CAP_REACHED.
// Inputs: MM/work/items/r3-extract.jsonl (pmid, title, abstract; tools/r3_select.py). Outputs: the parsed answer per
// paper in MM/work/p3a/extract/<pmid>.json and the raw call record in MM/work/raw/p3a-extract/<pmid>.json[.retry]
// (both gitignored: they hold text); per paper one status row in MM/runs/P3A/extract/status.jsonl (ids, enums,
// counts, costs; no text); the ledger MM/runs/P3A/extractor-ledger.json; pid work/extract-p3a.pid and heartbeat
// work/extract-p3a.heartbeat.json. Papers already in status.jsonl are skipped, so a stopped run resumes.
//
// Run from the cureallaka root:
//   MM_RUN=P3A node discovery/mechmap/tools/panel/r3_extract.mjs [--concurrency 4] [--limit N] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, PROMPTS, ROUTER_MJS, readJSON, readJSONL, appendJSONL, fillTemplate, unfilledSlots, sleep } from "./lib.mjs";
import { loadSeats, servedCheck } from "./v2lib.mjs";

export const STATUS_FILE = path.join(RUNS, "extract", "status.jsonl");
export const LEDGER = path.join(RUNS, "extractor-ledger.json");
export const OUT_DIR = path.join(WORK, "p3a", "extract");
export const RAW = path.join(RAW_DIR, "p3a-extract");
export const PID_FILE = path.join(WORK, "extract-p3a.pid");
export const HB_FILE = path.join(WORK, "extract-p3a.heartbeat.json");
export const CAP_USD = 15; // box E2

// The extractor's configuration from the registry (r3-slice-v1 extractor) and the seat file (provider, prices).
export function extractorConfig(reg = REGISTRY) {
  const sl = readJSON(path.join(reg, "r3-slice-v1.json")).extractor;
  const seats = readJSON(path.join(reg, "seats-v1.json"));
  const a = seats.seats.arbiter;
  if (sl.model !== a.model) throw new Error(`extractor model ${sl.model} is not the arbiter seat's ${a.model}`);
  if (/fable/i.test(sl.model)) throw new Error("no model call may use Fable");
  if (sl.reasoning?.effort !== "medium" || sl.max_tokens !== 16000 || sl.seed !== 20261051) throw new Error("extractor registry values changed");
  if (readJSON(path.join(reg, "r3-slice-v1.json")).caps_usd.extraction !== CAP_USD) throw new Error("extraction cap mismatch with box E2");
  return { seat: "extractor", model: sl.model, tier: "frontier", sol: true, reasoning: sl.reasoning, maxTokens: sl.max_tokens,
    seed: sl.seed, provider: a.provider, priceIn: a.price_usd_per_mtok.in, priceOut: a.price_usd_per_mtok.out,
    priceCacheRead: a.price_usd_per_mtok.cache_read, priceCacheWrite: a.price_usd_per_mtok.cache_write, prompt: sl.prompt };
}

export const chatOptions = (cfg, prompt, signal) => ({ tier: cfg.tier, maxTokens: cfg.maxTokens, messages: [{ role: "user", content: prompt }],
  reasoning: cfg.reasoning, provider: cfg.provider, seed: cfg.seed, usageInclude: true, ...(signal ? { signal } : {}) });

export function buildExtractPrompt(tpl, item) {
  const p = fillTemplate(tpl, { TITLE: item.title ?? "", ABSTRACT: item.abstract ?? "" });
  const left = unfilledSlots(p);
  if (left.length) throw new Error(`${item.pmid}: unfilled slots ${left.join(",")}`);
  return p;
}

// Amendment-1 pricing of one call (box E2's measure): uncached input at the input price, cache reads and writes at
// theirs, output (reasoning included) at the output price.
export function priceCall(cfg, usage) {
  const pin = usage?.prompt_tokens ?? 0, pout = usage?.completion_tokens ?? 0;
  const cached = usage?.prompt_tokens_details?.cached_tokens ?? 0, W = usage?.prompt_tokens_details?.cache_write_tokens ?? 0;
  return (Math.max(0, pin - cached - W) * cfg.priceIn + cached * cfg.priceCacheRead + W * cfg.priceCacheWrite + pout * cfg.priceOut) / 1e6;
}
export const worstCase = (cfg, prompt) => (Math.max(1000, Math.ceil(String(prompt).length / 3)) * cfg.priceIn + cfg.maxTokens * cfg.priceOut) / 1e6;

// A parsed answer counts when it is an object with a `statements` array (P5; statements are checked by r3_store.py).
export const answerOk = (parsed) => !!parsed && typeof parsed === "object" && !Array.isArray(parsed) && Array.isArray(parsed.statements);

export class ExtractorLedger {
  constructor(file = LEDGER) {
    this.file = file;
    this.data = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8"))
      : { schema: "mechmap/p3a/extractor-ledger/v1", priced_at: "registry/seats-v1.json openai/gpt-6.1-sol in/out with the amendment-1 cache prices",
        calls: 0, inputTokens: 0, cachedTokens: 0, cacheWriteTokens: 0, outputTokens: 0, costUsd: 0, openrouter_cost_usd: 0, void_calls: 0 };
    this.reserved = 0;
  }
  canReserve(cap, amount) { return this.data.costUsd + this.reserved + amount <= cap + 1e-12; }
  add(cfg, usage, isVoid = false) {
    const c = priceCall(cfg, usage), d = this.data;
    d.calls += 1; d.inputTokens += usage?.prompt_tokens ?? 0; d.outputTokens += usage?.completion_tokens ?? 0;
    d.cachedTokens += usage?.prompt_tokens_details?.cached_tokens ?? 0; d.cacheWriteTokens += usage?.prompt_tokens_details?.cache_write_tokens ?? 0;
    d.costUsd += c;
    if (typeof usage?.cost === "number") d.openrouter_cost_usd += usage.cost;
    if (isVoid) d.void_calls += 1;
    return c;
  }
  save() {
    fs.mkdirSync(path.dirname(this.file), { recursive: true });
    const round = (o) => JSON.parse(JSON.stringify(o, (k, v) => (typeof v === "number" && !Number.isInteger(v) ? Math.round(v * 1e6) / 1e6 : v)));
    fs.writeFileSync(this.file, JSON.stringify(round(this.data), null, 2) + "\n");
  }
}

export class StopRun extends Error { constructor(code, message) { super(`${code}: ${message}`); this.code = code; } }

function writeJSON(f, obj) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(obj, null, 2)); }

// One paper: at most two calls (P5's one retry). Returns its status row; throws StopRun for the run-stopping cases.
export async function extractOne(ctx, item) {
  const prompt = buildExtractPrompt(ctx.tpl, item);
  const row = { pmid: item.pmid, status: null, attempts: 0, finish_reason: null, statements_raw: null, cost_usd: 0, served_model: null, served_provider: null };
  for (let attempt = 0; attempt < 2; attempt++) {
    const worst = worstCase(ctx.cfg, prompt);
    for (;;) {
      if (ctx.ledger.canReserve(CAP_USD, worst)) { ctx.ledger.reserved += worst; break; }
      if (ctx.ledger.reserved <= 1e-12) throw new StopRun("CAP_REACHED", `spent $${ctx.ledger.data.costUsd.toFixed(4)} + worst case $${worst.toFixed(4)} > cap $${CAP_USD}`);
      await sleep(2000);
    }
    let res = null, err = null;
    try { res = await ctx.chat(chatOptions(ctx.cfg, prompt, ctx.noSignal ? undefined : AbortSignal.timeout(20 * 60000))); } catch (e) { err = e; }
    ctx.ledger.reserved = Math.max(0, ctx.ledger.reserved - worst);
    row.attempts = attempt + 1;
    const rawFile = path.join(ctx.rawDir ?? RAW, `${item.pmid}.json${attempt ? ".retry" : ""}`);
    if (err) {
      const msg = String(err?.message ?? err);
      writeJSON(rawFile, { pmid: item.pmid, error: msg.slice(0, 600), content: null });
      if (/^BUDGET EXHAUSTED/.test(msg)) throw new StopRun("BLOCKED_SYSTEM", "router budget exhausted");
      const m = /^OpenRouter (\d{3})/.exec(msg), status = m ? Number(m[1]) : null;
      if (status === 401 || status === 402) throw new StopRun("BLOCKED_SYSTEM", `HTTP ${status} from OpenRouter`);
      if (status === 400 && /effort/i.test(msg)) throw new StopRun("BLOCKED_EFFORT", `${ctx.cfg.model} rejected reasoning effort medium (HTTP 400)`);
      if (status && status >= 400 && status < 500) throw new StopRun("BLOCKED_ROUTING", `${ctx.cfg.model} request rejected (HTTP ${status})`);
      row.status = "TRANSPORT_FAILED";
      continue;
    }
    const sc = servedCheck(res, ctx.cfg);
    const cost = ctx.ledger.add(ctx.cfg, res?.usage, !sc.ok);
    ctx.ledger.save();
    row.cost_usd = Math.round((row.cost_usd + cost) * 1e6) / 1e6;
    row.finish_reason = res?.finishReason ?? null; row.served_model = res?.servedModel ?? null; row.served_provider = res?.servedProvider ?? null;
    const content = String(res?.message?.content ?? "");
    writeJSON(rawFile, { pmid: item.pmid, usage: res?.usage ?? null, served_check: sc, finish_reason: row.finish_reason, content });
    if (!sc.ok) throw new StopRun("BLOCKED_ROUTING", `${ctx.cfg.model} served check failed (provider ${sc.providerOk}, model ${sc.modelOk}, cost ${sc.costOk}); call void`);
    if (res?.finishReason === "length") { row.status = "LENGTH"; continue; }
    const parsed = ctx.parseJsonLoose(content);
    if (!answerOk(parsed)) { row.status = "PARSE_FAILED"; continue; }
    writeJSON(path.join(ctx.outDir ?? OUT_DIR, `${item.pmid}.json`), parsed);
    row.status = "OK";
    row.statements_raw = parsed.statements.length;
    return row;
  }
  row.status = "EXTRACTION_FAILED";
  return row;
}

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (RUN_NAME !== "P3A") { console.error("MM_RUN=P3A required"); process.exit(2); }
  const cfg = extractorConfig();
  const tpl = fs.readFileSync(path.join(PROMPTS, path.basename(cfg.prompt)), "utf8").replace(/\r\n/g, "\n");
  let items = readJSONL(path.join(ITEMS_DIR, "r3-extract.jsonl"));
  const done = new Set(fs.existsSync(STATUS_FILE) ? readJSONL(STATUS_FILE).map((r) => r.pmid) : []);
  const limit = Number(get("--limit", "0")) || 0;
  let todo = items.filter((x) => !done.has(x.pmid));
  if (limit) todo = todo.slice(0, limit);
  const concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const ledger = new ExtractorLedger();
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of todo) worst += worstCase(cfg, buildExtractPrompt(tpl, it));
    console.log(JSON.stringify({ dry_run: "r3-extract", model: cfg.model, effort: cfg.reasoning.effort, papers: items.length, todo: todo.length,
      worst_case_usd_todo: Math.round(worst * 100) / 100, spent: ledger.data.costUsd, cap: CAP_USD }));
    return;
  }
  const alive = (f) => { try { const p = Number(fs.readFileSync(f, "utf8").trim()); if (!p) return false; process.kill(p, 0); return true; } catch { return false; } };
  const others = [PID_FILE, ...["panel-p3a", "panel-p2", "panel-p2b", "panel-p2c", "panel-p2d"].map((n) => path.join(WORK, `${n}.pid`))];
  for (const f of others) if (alive(f)) throw new Error(`another driver is running (${path.relative(ROOT, f)}); one at a time`);
  process.env.TIER_FRONTIER = cfg.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.frontier.model !== cfg.model) throw new Error("router frontier tier is not the extractor's model");
  const ctx = { cfg, tpl, ledger, chat: router.chat, parseJsonLoose: router.parseJsonLoose };
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  let n = 0, next = 0, failed = null, last = null;
  const beat = () => fs.writeFileSync(HB_FILE, JSON.stringify({ pid: process.pid, papers: items.length, done_before: done.size, done_this_process: n,
    todo: todo.length, spent_usd: Math.round(ledger.data.costUsd * 1e4) / 1e4, cap: CAP_USD, last_pmid: last, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`r3_extract: ${todo.length} of ${items.length} papers to do, concurrency ${concurrency}, spent $${ledger.data.costUsd.toFixed(4)} of $${CAP_USD}\n`);
  const worker = async () => {
    while (!failed && next < todo.length) {
      const item = todo[next++];
      let row;
      try { row = await extractOne(ctx, item); } catch (e) { failed = failed ?? e; return; }
      appendJSONL(STATUS_FILE, row);
      n++; last = item.pmid; beat();
      process.stderr.write(`  ${item.pmid} -> ${row.status} ${row.statements_raw ?? "-"} $${ledger.data.costUsd.toFixed(4)}\n`);
    }
  };
  await Promise.all(Array.from({ length: concurrency }, worker));
  ledger.save();
  const status = failed ? { status: failed instanceof StopRun ? failed.code : "ERROR", reason: String(failed.message).slice(0, 300) } : { status: "COMPLETE" };
  writeJSON(path.join(RUNS, "extract", "run.json"), { run: "r3-extract", model: cfg.model, effort: cfg.reasoning.effort, papers: items.length, ...status });
  beat();
  try { fs.unlinkSync(PID_FILE); } catch { /* already gone */ }
  process.stderr.write(`r3_extract: ${status.status} spent $${ledger.data.costUsd.toFixed(4)}\n`);
  if (failed) process.exitCode = 1;
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
