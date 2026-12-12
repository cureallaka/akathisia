// seatcal-a2.mjs -- the arbiter-seat gate under amendment 2 (registry/seatcal-amendment-2.json; maintainer instruction
// 2026-10-05): fresh runs on the audited, corrected set runs/P0/seatcal/calibration-tf-v2.jsonl, with amendment 1's call
// path (judgeArbiterA1: cache-priced served check, P3) imported unchanged. Also exports metricsA2 (the amendment-2 bars).
// Run from the cureallaka root:
//   node discovery/mechmap/tools/panel/seatcal-a2.mjs --candidate openai/gpt-6.1-sol [--concurrency 4] [--dry-run]
// Outputs: runs/P0/seatcal-a2/<slug>-verdicts.jsonl and <slug>-run.json (no text); seat-ledger phase seatcal-a2:<model>.
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, REGISTRY, ROUTER_MJS, readJSON, readJSONL, appendJSONL, shuffle } from "./lib.mjs";
import { loadSeats, seatConfig, TASKS, readPrompt, buildSeatcalPrompt, SeatLedger, quoteSha, candidateSlug, A2 } from "./v2lib.mjs";
import { StopRun, SEATCAL_SHUFFLE_SEED } from "./panel-v2.mjs";
import { judgeArbiterA1 } from "./seatcal-a1.mjs";
import { OUT as CAL_V2 } from "./make-tf-calibration-v2.mjs";

export const AMENDMENT2_FILE = path.join(REGISTRY, "seatcal-amendment-2.json");
export const AMENDMENT1_FILE = path.join(REGISTRY, "seatcal-amendment-1.json");
export const GATE2_DIR = path.join(RUNS, "seatcal-a2");
export const PHASE2 = (model) => `seatcal-a2:${model}`;
export const TYPES = ["DIR", "ENT", "REL", "POL"];
const r4 = (x) => Math.round(x * 1e4) / 1e4;

// Amendment-2 bars: TF1 >= 0.80 over kept POS; TF2 >= 0.90 over kept NEG; each type caught in >= 2/3 of its kept items.
export function metricsA2(cal, rows, run, spend) {
  const byId = new Map(rows.map((r) => [r.item_id, r]));
  const st = (id) => byId.get(id)?.final_state ?? null;
  const pos = cal.filter((c) => c.set === "POS"), neg = cal.filter((c) => c.set === "NEG");
  const posF = pos.filter((c) => st(c.item_id) === "FAITHFUL").length;
  const negC = neg.filter((c) => st(c.item_id) && st(c.item_id) !== "FAITHFUL").length;
  const per = Object.fromEntries(TYPES.map((t) => { const its = neg.filter((c) => c.type === t);
    return [t, { caught: its.filter((c) => st(c.item_id) && st(c.item_id) !== "FAITHFUL").length, of: its.length }]; }));
  const finalStates = [...pos, ...neg].filter((c) => st(c.item_id)).length;
  const TF1 = r4(posF / pos.length), TF2 = r4(negC / neg.length);
  const bars_met = { TF1: TF1 >= 0.8, TF2: TF2 >= 0.9, per_type: TYPES.every((t) => per[t].caught * 3 >= per[t].of * 2) };
  let verdict;
  if (run?.status === "BLOCKED_EFFORT") verdict = "BLOCKED (effort)";
  else if (run?.status === "BLOCKED_ROUTING") verdict = "BLOCKED (routing)";
  else verdict = run?.status === "COMPLETE" && finalStates === cal.length && bars_met.TF1 && bars_met.TF2 && bars_met.per_type ? "PASS" : "FAIL";
  return { TF1, TF2, pos: pos.length, neg: neg.length, pos_faithful: posF, neg_not_faithful: negC, per_type: per, final_states: finalStates,
    run_status: run?.status ?? "NOT_RUN", bars_met, verdict,
    states: ["FAITHFUL", "NOT_FAITHFUL", "CANNOT_DETERMINE"].reduce((o, s) => ((o[s] = rows.filter((r) => r.final_state === s && cal.some((c) => c.item_id === r.item_id)).length), o), {}),
    filtered: rows.filter((r) => r.arbiter?.filtered).length, quote_invalid: rows.filter((r) => r.arbiter?.quote_invalid).length,
    spend_usd: spend };
}

async function runItemA2(ctx, item) {
  const { s, meta } = await judgeArbiterA1(ctx, item, buildSeatcalPrompt(item, ctx.tpl, ctx.seats));
  const state = { SUPPORTED: "FAITHFUL", NOT_SUPPORTED: "NOT_FAITHFUL", CANNOT_DETERMINE: "CANNOT_DETERMINE" }[s.verdict];
  return { item_id: item.item_id, set: item.set, type: item.type ?? null, pmid: item.pmid, candidate: ctx.cfgs.arbiter.model, amendment: "SEATCAL-A2",
    arbiter: { verdict: s.verdict, raw: s.raw ?? null, quote_invalid: !!s.quote_invalid, unparseable: !!s.unparseable, filtered: !!meta.filtered,
      attempts: meta.attempts, served_model: meta.served_model, served_provider: meta.served_provider, cost_usd: Math.round(meta.cost_usd * 1e6) / 1e6, problem: s.problem ?? null },
    final_state: state, quote_sha256: s.verdict !== "CANNOT_DETERMINE" ? quoteSha(s.quote) : null };
}

async function runQueueA2(ctx, items, concurrency, onRow) {
  const done = new Map();
  if (fs.existsSync(ctx.outPath)) for (const l of fs.readFileSync(ctx.outPath, "utf8").split(/\r?\n/)) { if (l.trim()) { const r = JSON.parse(l); done.set(r.item_id, r); } }
  let next = 0, failed = null;
  const worker = async () => {
    while (!failed && next < items.length) {
      const item = items[next++];
      if (done.has(item.item_id)) continue;
      let row;
      try { row = await runItemA2(ctx, item); } catch (e) { failed = e; return; }
      appendJSONL(ctx.outPath, row); done.set(item.item_id, row); onRow(row);
    }
  };
  await Promise.all(Array.from({ length: Math.max(1, concurrency) }, worker));
  if (failed) throw failed;
  return done;
}

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  const seats = loadSeats(), a1 = readJSON(AMENDMENT1_FILE);
  const cand = get("--candidate");
  if (!seats.selection.order.includes(cand)) { console.error(`--candidate must be one of ${seats.selection.order.join(", ")}`); process.exit(2); }
  const slug = candidateSlug(cand), ledger = new SeatLedger();
  const keep = new Set(readJSONL(CAL_V2).map((c) => c.item_id));
  const items = shuffle(readJSONL(path.join(ITEMS_DIR, "seatcal.jsonl")).filter((it) => keep.has(it.item_id)), SEATCAL_SHUFFLE_SEED);
  const ctx = { mode: "seatcal", task: "seatcal", seats, ledger, phase: PHASE2(cand), priorPhase: `seatcal-a1:${cand}`,
    cap: A2[cand] - ledger.spent(`seatcal:${cand}`), prices: a1.prices_usd_per_mtok[cand], cfgs: { arbiter: seatConfig(seats, "arbiter", { candidate: cand }) },
    tpl: readPrompt(TASKS.seatcal.prompt), outPath: path.join(GATE2_DIR, `${slug}-verdicts.jsonl`), rawBase: path.join(RAW_DIR, "seatcal-a2", slug) };
  if (argv.includes("--dry-run")) {
    for (const it of items) buildSeatcalPrompt(it, ctx.tpl, seats);
    console.log(JSON.stringify({ dry_run: `seatcal-a2-${slug}`, items: items.length, candidate: cand, cap_remaining: r4(ctx.cap - ledger.spent(ctx.priorPhase)), prices: ctx.prices }));
    return;
  }
  if (items.length !== keep.size) throw new Error("corrected set and items disagree");
  process.env.TIER_CHEAP = seats.seats.j1.model; process.env.TIER_MID = seats.seats.j2.model; process.env.TIER_FRONTIER = cand;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.frontier.model !== cand) throw new Error("router frontier tier does not match the candidate");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  const runName = `seatcal-a2-${slug}`, pidFile = path.join(WORK, `${runName}.pid`);
  fs.mkdirSync(WORK, { recursive: true }); fs.writeFileSync(pidFile, String(process.pid));
  process.stderr.write(`seatcal-a2: ${runName} items=${items.length} phase=${ctx.phase}\n`);
  let status = { run: runName, amendment: "SEATCAL-A2", candidate: cand, items: items.length };
  try {
    const done = await runQueueA2(ctx, items, Math.max(1, Number(get("--concurrency", "4")) || 4),
      (row) => process.stderr.write(`  ${row.item_id} -> ${row.final_state} phase=$${ledger.spent(ctx.phase).toFixed(4)}\n`));
    status = { ...status, status: "COMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`seatcal-a2: STOPPED: ${e.message}\n`); process.exitCode = 1;
  }
  ledger.save();
  fs.mkdirSync(GATE2_DIR, { recursive: true });
  fs.writeFileSync(path.join(GATE2_DIR, `${slug}-run.json`), JSON.stringify(status, null, 2) + "\n");
  try { fs.unlinkSync(pidFile); } catch { /* gone */ }
  process.stderr.write(`seatcal-a2: ${status.status} ${runName} phase spend $${ledger.spent(ctx.phase).toFixed(4)}\n`);
}
if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
