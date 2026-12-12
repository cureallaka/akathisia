// The P3e extractor (discovery/mechmap/HANDOFF-2026-10-08d P3, T3; registry/r3-slice-v4.json, box E5). P3c's extractor
// (tools/panel/r3c_extract.mjs: extractOneC, busyPids, extractorConfigC, imported unchanged) with this run's seed
// 20261081 and cap $7: one call per selected paper through swarm/router.mjs, model openai/gpt-6.1-sol (the frontier
// tier, set from the registry before the router is imported), reasoning {effort: "medium"}, the arbiter seat's provider
// object from seats-v1.json (OpenAI only, no fallbacks), maxTokens 16000, usageInclude, no temperature, the arbiter
// seat's served check (amendment-1 cache prices), prompt prompts/r3-extract-v1.txt. The extractor reads; it never
// assigns an identifier and never judges.
// Rules (extractOneC's): an HTTP 400 naming the effort stops the run, BLOCKED_EFFORT; a served-check failure voids the
// call and stops the run, BLOCKED_ROUTING; HTTP 401/402 or an exhausted router budget, BLOCKED_SYSTEM. A transport
// failure, an unparseable answer or a length stop is retried once; then the paper is EXTRACTION_FAILED (counted). Before
// every call the ledger reserves the call's worst case; spent + reserved + worst case above box E5's $7 stops the run,
// CAP_REACHED.
// Inputs: MM/work/items/r3e-extract.jsonl (tools/r3e_select.py). Outputs: the parsed answer per paper in
// MM/work/p3e/extract/<pmid>.json and the raw call record in MM/work/raw/p3e-extract/<pmid>.json[.retry] (gitignored:
// they hold text); one status row per paper in MM/runs/P3E/extract/status.jsonl (ids, enums, counts, costs; no text);
// the ledger MM/runs/P3E/extractor-ledger.json; MM/runs/P3E/extract/run.json; pid work/extract-p3e.pid and heartbeat
// work/extract-p3e.heartbeat.json. Papers already in status.jsonl are skipped, so a stopped run resumes.
// One router run at a time (P1): refuses to start while any MM/work/*.pid (or the schema panel's pid) names a live
// process.
//
// Run from the cureallaka root:
//   MM_RUN=P3E node discovery/mechmap/tools/panel/r3e_extract.mjs [--concurrency 4] [--limit N] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, PROMPTS, ROUTER_MJS, readJSON, readJSONL, appendJSONL } from "./lib.mjs";
import { loadSeats } from "./v2lib.mjs";
import { buildExtractPrompt, worstCase, ExtractorLedger, StopRun } from "./r3_extract.mjs";
import { extractOneC, busyPids, extractorConfigC } from "./r3c_extract.mjs";

export const STATUS_FILE = path.join(RUNS, "extract", "status.jsonl");
export const LEDGER = path.join(RUNS, "extractor-ledger.json");
export const OUT_DIR = path.join(WORK, "p3e", "extract");
export const RAW = path.join(RAW_DIR, "p3e-extract");
export const PID_FILE = path.join(WORK, "extract-p3e.pid");
export const HB_FILE = path.join(WORK, "extract-p3e.heartbeat.json");
export const ITEMS_FILE = path.join(ITEMS_DIR, "r3e-extract.jsonl");
export const CAP_USD = 7; // box E5
export const SEED = 20261081;

// P3c's configuration (its registry checks run unchanged) with r3-slice-v4's seed and box E5's cap.
export function extractorConfigE(reg = REGISTRY) {
  const cfg = extractorConfigC(reg);
  const v4 = readJSON(path.join(reg, "r3-slice-v4.json"));
  if (!String(v4.keeps).includes(`r3-slice-v2.json's extractor (seed ${SEED} here)`)) throw new Error(`r3-slice-v4 does not register extractor seed ${SEED}`);
  if (v4.caps_usd.extraction !== CAP_USD) throw new Error("extraction cap mismatch with box E5");
  if (/fable/i.test(cfg.model)) throw new Error("no model call may use Fable");
  return { ...cfg, seed: SEED };
}

function writeJSON(f, obj) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(obj, null, 2)); }

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (RUN_NAME !== "P3E") { console.error("MM_RUN=P3E required"); process.exit(2); }
  const cfg = extractorConfigE();
  loadSeats();
  const tpl = fs.readFileSync(path.join(PROMPTS, path.basename(cfg.prompt)), "utf8").replace(/\r\n/g, "\n");
  const items = readJSONL(ITEMS_FILE);
  const done = new Set(fs.existsSync(STATUS_FILE) ? readJSONL(STATUS_FILE).map((r) => r.pmid) : []);
  const limit = Number(get("--limit", "0")) || 0;
  let todo = items.filter((x) => !done.has(x.pmid));
  if (limit) todo = todo.slice(0, limit);
  const concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const ledger = new ExtractorLedger(LEDGER);
  ledger.data.schema = "mechmap/p3e/extractor-ledger/v1";
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of todo) worst += worstCase(cfg, buildExtractPrompt(tpl, it));
    console.log(JSON.stringify({ dry_run: "r3e-extract", model: cfg.model, effort: cfg.reasoning.effort, seed: cfg.seed, papers: items.length,
      todo: todo.length, worst_case_usd_todo: Math.round(worst * 100) / 100, spent: ledger.data.costUsd, cap: CAP_USD }));
    return;
  }
  const others = busyPids();
  if (others.length) throw new Error(`another driver is running (${others.join(", ")}); one at a time`);
  process.env.TIER_FRONTIER = cfg.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.frontier.model !== cfg.model) throw new Error("router frontier tier is not the extractor's model");
  const ctx = { cfg, tpl, ledger, cap: CAP_USD, chat: router.chat, parseJsonLoose: router.parseJsonLoose, rawDir: RAW, outDir: OUT_DIR };
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  let n = 0, next = 0, failed = null, last = null;
  const beat = () => fs.writeFileSync(HB_FILE, JSON.stringify({ pid: process.pid, papers: items.length, done_before: done.size, done_this_process: n,
    todo: todo.length, spent_usd: Math.round(ledger.data.costUsd * 1e4) / 1e4, cap: CAP_USD, last_pmid: last, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`r3e_extract: ${todo.length} of ${items.length} papers to do, concurrency ${concurrency}, spent $${ledger.data.costUsd.toFixed(4)} of $${CAP_USD}\n`);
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
  writeJSON(path.join(RUNS, "extract", "run.json"), { run: "r3e-extract", model: cfg.model, effort: cfg.reasoning.effort, seed: cfg.seed, papers: items.length, ...status });
  beat();
  try { if (Number(fs.readFileSync(PID_FILE, "utf8").trim()) === process.pid) fs.unlinkSync(PID_FILE); } catch { /* already gone */ }
  process.stderr.write(`r3e_extract: ${status.status} spent $${ledger.data.costUsd.toFixed(4)}\n`);
  if (failed) process.exitCode = 1;
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
