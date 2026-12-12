// The P3c extractor (discovery/mechmap/HANDOFF-2026-10-07b P3, T3; registry/r3-slice-v2.json `extractor`, box E4).
// r3-slice-v1.json's extractor unchanged except the seed: one call per selected paper through swarm/router.mjs, model
// openai/gpt-6.1-sol (the frontier tier, set from the registry before the router is imported), reasoning
// {effort: "medium"}, the arbiter seat's provider object from seats-v1.json (OpenAI only, no fallbacks), seed 20261071,
// maxTokens 16000, usageInclude, no temperature, the arbiter seat's served check (amendment-1 cache prices), prompt
// prompts/r3-extract-v1.txt. The extractor reads; it never assigns an identifier and never judges.
// Rules (as tools/panel/r3_extract.mjs, whose helpers are imported unchanged): an HTTP 400 naming the effort stops the
// run, BLOCKED_EFFORT; a served-check failure voids the call and stops the run, BLOCKED_ROUTING; HTTP 401/402 or an
// exhausted router budget, BLOCKED_SYSTEM. A transport failure, an unparseable answer or a length stop is retried once;
// then the paper is EXTRACTION_FAILED (counted). Before every call the ledger reserves the call's worst case;
// spent + reserved + worst case above box E4's $13 stops the run, CAP_REACHED.
// Inputs: MM/work/items/r3c-extract.jsonl (tools/r3c_select.py). Outputs: the parsed answer per paper in
// MM/work/p3c/extract/<pmid>.json and the raw call record in MM/work/raw/p3c-extract/<pmid>.json[.retry] (gitignored:
// they hold text); one status row per paper in MM/runs/P3C/extract/status.jsonl (ids, enums, counts, costs; no text);
// the ledger MM/runs/P3C/extractor-ledger.json; MM/runs/P3C/extract/run.json; pid work/extract-p3c.pid and heartbeat
// work/extract-p3c.heartbeat.json. Papers already in status.jsonl are skipped, so a stopped run resumes.
// One router run at a time (P1): refuses to start while any MM/work/*.pid (or the schema panel's pid) names a live
// process.
//
// Run from the cureallaka root:
//   MM_RUN=P3C node discovery/mechmap/tools/panel/r3c_extract.mjs [--concurrency 4] [--limit N] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, PROMPTS, ROUTER_MJS, readJSON, readJSONL, appendJSONL, sleep } from "./lib.mjs";
import { loadSeats, servedCheck } from "./v2lib.mjs";
import { buildExtractPrompt, chatOptions, worstCase, answerOk, ExtractorLedger, StopRun } from "./r3_extract.mjs";

export const STATUS_FILE = path.join(RUNS, "extract", "status.jsonl");
export const LEDGER = path.join(RUNS, "extractor-ledger.json");
export const OUT_DIR = path.join(WORK, "p3c", "extract");
export const RAW = path.join(RAW_DIR, "p3c-extract");
export const PID_FILE = path.join(WORK, "extract-p3c.pid");
export const HB_FILE = path.join(WORK, "extract-p3c.heartbeat.json");
export const ITEMS_FILE = path.join(ITEMS_DIR, "r3c-extract.jsonl");
export const CAP_USD = 13; // box E4
export const SEED = 20261071;
export const SCHEMA_PID = path.join(ROOT, "discovery", "schema", "work", "g0", "v3", "panel.pid");

// The extractor's configuration: r3-slice-v1's extractor with r3-slice-v2's seed, and the arbiter seat's provider and
// prices (seats-v1.json).
export function extractorConfigC(reg = REGISTRY) {
  const v1 = readJSON(path.join(reg, "r3-slice-v1.json")).extractor;
  const v2 = readJSON(path.join(reg, "r3-slice-v2.json"));
  const a = readJSON(path.join(reg, "seats-v1.json")).seats.arbiter;
  if (v1.model !== a.model) throw new Error(`extractor model ${v1.model} is not the arbiter seat's ${a.model}`);
  if (/fable/i.test(v1.model)) throw new Error("no model call may use Fable");
  if (v1.reasoning?.effort !== "medium" || v1.max_tokens !== 16000) throw new Error("extractor registry values changed");
  if (v2.extractor.seed !== SEED) throw new Error(`r3-slice-v2 extractor seed ${v2.extractor.seed} is not ${SEED}`);
  if (!String(v2.extractor.prompt).startsWith(v1.prompt)) throw new Error("r3-slice-v2's prompt is not r3-slice-v1's");
  if (v2.caps_usd.extraction !== CAP_USD) throw new Error("extraction cap mismatch with box E4");
  return { seat: "extractor", model: v1.model, tier: "frontier", sol: true, reasoning: v1.reasoning, maxTokens: v1.max_tokens,
    seed: SEED, provider: a.provider, priceIn: a.price_usd_per_mtok.in, priceOut: a.price_usd_per_mtok.out,
    priceCacheRead: a.price_usd_per_mtok.cache_read, priceCacheWrite: a.price_usd_per_mtok.cache_write, prompt: v1.prompt };
}

function writeJSON(f, obj) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(obj, null, 2)); }

// One paper: at most two calls (one retry). Returns its status row; throws StopRun for the run-stopping cases.
export async function extractOneC(ctx, item) {
  const cap = ctx.cap ?? CAP_USD;
  const prompt = buildExtractPrompt(ctx.tpl, item);
  const row = { pmid: item.pmid, status: null, attempts: 0, finish_reason: null, statements_raw: null, cost_usd: 0, served_model: null, served_provider: null };
  for (let attempt = 0; attempt < 2; attempt++) {
    const worst = worstCase(ctx.cfg, prompt);
    for (;;) {
      if (ctx.ledger.canReserve(cap, worst)) { ctx.ledger.reserved += worst; break; }
      if (ctx.ledger.reserved <= 1e-12) throw new StopRun("CAP_REACHED", `spent $${ctx.ledger.data.costUsd.toFixed(4)} + worst case $${worst.toFixed(4)} > cap $${cap}`);
      await sleep(ctx.waitMs ?? 2000);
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

// P1: every MM/work/*.pid (and the schema panel's) that names a live process other than this one.
export function busyPids(work = WORK, extra = [SCHEMA_PID]) {
  const alive = (f) => { try { const p = Number(fs.readFileSync(f, "utf8").trim()); if (!p || p === process.pid) return false; process.kill(p, 0); return true; } catch { return false; } };
  const files = fs.existsSync(work) ? fs.readdirSync(work).filter((n) => n.endsWith(".pid")).map((n) => path.join(work, n)) : [];
  return [...files, ...extra].filter(alive).map((f) => path.relative(ROOT, f));
}

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (RUN_NAME !== "P3C") { console.error("MM_RUN=P3C required"); process.exit(2); }
  const cfg = extractorConfigC();
  loadSeats(); // the seat file parses (the arbiter seat's provider object is read above)
  const tpl = fs.readFileSync(path.join(PROMPTS, path.basename(cfg.prompt)), "utf8").replace(/\r\n/g, "\n");
  const items = readJSONL(ITEMS_FILE);
  const done = new Set(fs.existsSync(STATUS_FILE) ? readJSONL(STATUS_FILE).map((r) => r.pmid) : []);
  const limit = Number(get("--limit", "0")) || 0;
  let todo = items.filter((x) => !done.has(x.pmid));
  if (limit) todo = todo.slice(0, limit);
  const concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const ledger = new ExtractorLedger(LEDGER);
  ledger.data.schema = "mechmap/p3c/extractor-ledger/v1";
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of todo) worst += worstCase(cfg, buildExtractPrompt(tpl, it));
    console.log(JSON.stringify({ dry_run: "r3c-extract", model: cfg.model, effort: cfg.reasoning.effort, seed: cfg.seed, papers: items.length,
      todo: todo.length, worst_case_usd_todo: Math.round(worst * 100) / 100, spent: ledger.data.costUsd, cap: CAP_USD }));
    return;
  }
  const others = busyPids();
  if (others.length) throw new Error(`another driver is running (${others.join(", ")}); one at a time`);
  process.env.TIER_FRONTIER = cfg.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.frontier.model !== cfg.model) throw new Error("router frontier tier is not the extractor's model");
  const ctx = { cfg, tpl, ledger, cap: CAP_USD, chat: router.chat, parseJsonLoose: router.parseJsonLoose };
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  let n = 0, next = 0, failed = null, last = null;
  const beat = () => fs.writeFileSync(HB_FILE, JSON.stringify({ pid: process.pid, papers: items.length, done_before: done.size, done_this_process: n,
    todo: todo.length, spent_usd: Math.round(ledger.data.costUsd * 1e4) / 1e4, cap: CAP_USD, last_pmid: last, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`r3c_extract: ${todo.length} of ${items.length} papers to do, concurrency ${concurrency}, spent $${ledger.data.costUsd.toFixed(4)} of $${CAP_USD}\n`);
  const worker = async () => {
    while (!failed && next < todo.length) {
      const item = todo[next++];
      let row;
      try { row = await extractOneC(ctx, item); } catch (e) { failed = failed ?? e; return; }
      appendJSONL(STATUS_FILE, row);
      n++; last = item.pmid; beat();
      process.stderr.write(`  ${item.pmid} -> ${row.status} ${row.statements_raw ?? "-"} $${ledger.data.costUsd.toFixed(4)}\n`);
    }
  };
  await Promise.all(Array.from({ length: concurrency }, worker));
  ledger.save();
  const status = failed ? { status: failed instanceof StopRun ? failed.code : "ERROR", reason: String(failed.message).slice(0, 300) } : { status: "COMPLETE" };
  writeJSON(path.join(RUNS, "extract", "run.json"), { run: "r3c-extract", model: cfg.model, effort: cfg.reasoning.effort, seed: cfg.seed, papers: items.length, ...status });
  beat();
  try { if (Number(fs.readFileSync(PID_FILE, "utf8").trim()) === process.pid) fs.unlinkSync(PID_FILE); } catch { /* already gone */ }
  process.stderr.write(`r3c_extract: ${status.status} spent $${ledger.data.costUsd.toFixed(4)}\n`);
  if (failed) process.exitCode = 1;
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
