// The P5n extractor (discovery/mechmap/HANDOFF-2026-10-12 P2, T2; registry/r3f-slice-v1.json, box A16). A copy of
// r3e_extract.mjs with P5N's names: P3c's extractor (tools/panel/r3c_extract.mjs: extractOneC, busyPids,
// extractorConfigC, imported unchanged) with P3e's seed 20261081 (r3f-slice-v1 `keeps`): one call per selected paper
// through swarm/router.mjs, model openai/gpt-6.1-sol (the frontier tier, set from the registry before the router is
// imported), reasoning {effort: "medium"}, the arbiter seat's provider object from seats-v1.json (OpenAI only, no
// fallbacks), maxTokens 16000, usageInclude, no temperature, the arbiter seat's served check, prompt
// prompts/r3-extract-v1.txt. The extractor reads; it never assigns an identifier and never judges.
// Rules (extractOneC's): an HTTP 400 naming the effort stops the run, BLOCKED_EFFORT; a served-check failure voids the
// call and stops the run, BLOCKED_ROUTING; HTTP 401/402 or an exhausted router budget, BLOCKED_SYSTEM. A transport
// failure, an unparseable answer or a length stop is retried once; then the paper is EXTRACTION_FAILED (counted).
// Cap: box A16's $5 for the whole V-B repair minus what the seat ledger runs/P5N/ledger.json has spent (T1's judging and
// any T2 judging); before every call the extractor ledger reserves the call's worst case and stops at the cap,
// CAP_REACHED.
// Inputs: MM/work/items/r3f-extract.jsonl (tools/r3f_select.py). Outputs: the parsed answer per paper in
// MM/work/p5n/r3f/extract/<pmid>.json and the raw call record in MM/work/raw/p5n-r3f-extract/<pmid>.json[.retry]
// (gitignored: they hold text); one status row per paper in MM/runs/P5N/r3f/extract/status.jsonl (ids, enums, counts,
// costs; no text); the ledger MM/runs/P5N/extractor-ledger.json; MM/runs/P5N/r3f/extract/run.json; pid
// work/extract-p5n.pid and heartbeat work/extract-p5n.heartbeat.json. Papers already in status.jsonl are skipped, so a
// stopped run resumes. One router run at a time: refuses to start while any MM/work/*.pid names a live process.
//
// Run from the cureallaka root:
//   MM_RUN=P5N node discovery/mechmap/tools/panel/r3f_extract.mjs [--concurrency 4] [--limit N] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, PROMPTS, ROUTER_MJS, readJSON, readJSONL, appendJSONL } from "./lib.mjs";
import { loadSeats, SeatLedger } from "./v2lib.mjs";
import { buildExtractPrompt, worstCase, ExtractorLedger, StopRun } from "./r3_extract.mjs";
import { extractOneC, busyPids, extractorConfigC } from "./r3c_extract.mjs";

export const STATUS_FILE = path.join(RUNS, "r3f", "extract", "status.jsonl");
export const LEDGER = path.join(RUNS, "extractor-ledger.json");
export const OUT_DIR = path.join(WORK, "p5n", "r3f", "extract");
export const RAW = path.join(RAW_DIR, "p5n-r3f-extract");
export const PID_FILE = path.join(WORK, "extract-p5n.pid");
export const HB_FILE = path.join(WORK, "extract-p5n.heartbeat.json");
export const ITEMS_FILE = path.join(ITEMS_DIR, "r3f-extract.jsonl");
export const BOX_A16 = 5;
export const SEED = 20261081;

// P3c's configuration (its registry checks run unchanged) with r3f-slice-v1's seed (P3e's).
export function extractorConfigF(reg = REGISTRY) {
  const cfg = extractorConfigC(reg);
  const f = readJSON(path.join(reg, "r3f-slice-v1.json"));
  if (!String(f.keeps).includes(`seed ${SEED}`) || !String(f.keeps).includes(cfg.model)) throw new Error(`r3f-slice-v1 does not register extractor ${cfg.model} with seed ${SEED}`);
  if (/fable/i.test(cfg.model)) throw new Error("no model call may use Fable");
  return { ...cfg, seed: SEED };
}

// Box A16 minus the seat ledger's spend (every phase).
export function capOf() {
  const seat = new SeatLedger();
  const spent = Object.values(seat.data.phases).reduce((s, p) => s + (p.costUsd ?? 0), 0);
  return Math.max(0, BOX_A16 - spent);
}

function writeJSON(f, obj) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(obj, null, 2)); }

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (RUN_NAME !== "P5N") { console.error("MM_RUN=P5N required"); process.exit(2); }
  const cfg = extractorConfigF();
  loadSeats();
  const cap = capOf();
  const tpl = fs.readFileSync(path.join(PROMPTS, path.basename(cfg.prompt)), "utf8").replace(/\r\n/g, "\n");
  const items = readJSONL(ITEMS_FILE);
  const done = new Set(fs.existsSync(STATUS_FILE) ? readJSONL(STATUS_FILE).map((r) => r.pmid) : []);
  const limit = Number(get("--limit", "0")) || 0;
  let todo = items.filter((x) => !done.has(x.pmid));
  if (limit) todo = todo.slice(0, limit);
  const concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const ledger = new ExtractorLedger(LEDGER);
  ledger.data.schema = "mechmap/p5n/extractor-ledger/v1";
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of todo) worst += worstCase(cfg, buildExtractPrompt(tpl, it));
    console.log(JSON.stringify({ dry_run: "r3f-extract", model: cfg.model, effort: cfg.reasoning.effort, seed: cfg.seed, papers: items.length,
      todo: todo.length, worst_case_usd_todo: Math.round(worst * 100) / 100, spent: ledger.data.costUsd, cap: Math.round(cap * 1e4) / 1e4,
      live_pid_files: busyPids() }));
    return;
  }
  const others = busyPids();
  if (others.length) throw new Error(`another driver is running (${others.join(", ")}); one at a time`);
  process.env.TIER_FRONTIER = cfg.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.frontier.model !== cfg.model) throw new Error("router frontier tier is not the extractor's model");
  const ctx = { cfg, tpl, ledger, cap, chat: router.chat, parseJsonLoose: router.parseJsonLoose, rawDir: RAW, outDir: OUT_DIR };
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  let n = 0, next = 0, failed = null, last = null;
  const beat = () => fs.writeFileSync(HB_FILE, JSON.stringify({ pid: process.pid, papers: items.length, done_before: done.size, done_this_process: n,
    todo: todo.length, spent_usd: Math.round(ledger.data.costUsd * 1e4) / 1e4, cap, last_pmid: last, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`r3f_extract: ${todo.length} of ${items.length} papers to do, concurrency ${concurrency}, spent $${ledger.data.costUsd.toFixed(4)}, cap $${cap.toFixed(4)}\n`);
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
  writeJSON(path.join(RUNS, "r3f", "extract", "run.json"), { run: "r3f-extract", model: cfg.model, effort: cfg.reasoning.effort, seed: cfg.seed, papers: items.length, ...status });
  beat();
  try { if (Number(fs.readFileSync(PID_FILE, "utf8").trim()) === process.pid) fs.unlinkSync(PID_FILE); } catch { /* already gone */ }
  process.stderr.write(`r3f_extract: ${status.status} spent $${ledger.data.costUsd.toFixed(4)}\n`);
  if (failed) process.exitCode = 1;
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
