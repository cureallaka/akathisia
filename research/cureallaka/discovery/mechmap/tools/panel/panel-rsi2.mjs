// The RSI-2 readout panel driver (discovery/mechmap/HANDOFF-2026-10-13b T2 step 1; T3 only under box A-RSI2). Its run
// directory is runs/RSI-2 (RUNS_RSI2), not lib.mjs's RUNS: lib.mjs accepts only MM_RUN=P<n>[A-Z], so MM_RUN must be unset.
// The run is panel-p3e.mjs's readout-review-v5 rule, unchanged: task readout-review-v2 (registry/prompts/readout-review-v2.txt,
// read only), J1 on every item, J2 on J1's SAME_DIRECTION / OPPOSITE_DIRECTION answers, S on J2's content-filter
// abstentions (panel-p3b.mjs runReadout through panel-p3a.mjs runQueueP3a), over work/items/readout-review-rsi2.jsonl in
// its file order (brief P4: phrases by descending row count, ties by phrase), which must equal runs/RSI-2/review-items.jsonl.
// Session S1 has no box: only --dry-run exists. It builds every item's prompt exactly as the run would and prices the
// worst case of J1 and J2 on every item (SeatLedger.worstCase; J2 is in fact called only on J1's direction answers);
// seat S is not loaded, because registry/seats-v2.json stays closed (tools/panel/rsi2_guard.mjs) until the orchestrator
// rules on it for T3. Writes runs/RSI-2/panel-dry-run.json (no wall-clock). No model call, no network, no ledger write.
// The live run (T3) is added by the session that holds the ticked box; this file refuses it.
//
// Run from the cureallaka root, MM_RUN unset:
//   node discovery/mechmap/tools/panel/panel-rsi2.mjs --dry-run
import { noNetwork } from "./rsi2_guard.mjs";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { pathToFileURL } from "node:url";
import { ROOT, MM, ITEMS_DIR, readJSONL, sortedJSON } from "./lib.mjs";

export const RUNS_RSI2 = path.join(MM, "runs", "RSI-2");
import { loadSeats, seatConfig, TASKS, readPrompt, buildPrompt, SeatLedger } from "./v2lib.mjs";
import "./p3blib.mjs";   // registers task readout-review-v2 in TASKS (as panel-p3e.mjs's imports do)

export const RUN = "readout-review-rsi2";
export const SPEC = { task: "readout-review-v2", items: "readout-review-rsi2", mode: "readout", out: "readout-review" };
const sha = (s) => crypto.createHash("sha256").update(s).digest("hex");
const shaFileLf = (f) => sha(fs.readFileSync(f, "utf8").replace(/\r\n/g, "\n"));

export function dryRun() {
  noNetwork();
  const seats = loadSeats();
  const cfgs = { j1: seatConfig(seats, "j1"), j2: seatConfig(seats, "j2") };
  for (const c of Object.values(cfgs)) if (/fable/i.test(c.model)) throw new Error(`no model call may use Fable (${c.model})`);
  const itemsFile = path.join(ITEMS_DIR, `${SPEC.items}.jsonl`), trackedFile = path.join(RUNS_RSI2, "review-items.jsonl");
  const all = readJSONL(itemsFile), items = all.filter((it) => it.task === SPEC.task);
  const tracked = readJSONL(trackedFile);
  const same = tracked.length === items.length && tracked.every((t, i) => t.item_id === items[i].item_id
    && t.phrase === items[i].phrase && t.construct === items[i].construct);
  if (!same) throw new Error("work/items/readout-review-rsi2.jsonl and runs/RSI-2/review-items.jsonl differ (ids, phrases, constructs or order)");
  const tplFile = TASKS[SPEC.task].prompt, tpl = readPrompt(tplFile);
  let worst = { j1: 0, j2: 0 }, chars = 0;
  for (const it of items) {
    const p = buildPrompt(SPEC.task, it, tpl);
    chars += p.length;
    for (const [k, c] of Object.entries(cfgs)) worst[k] += SeatLedger.worstCase(c, p);
  }
  const r2 = (x) => Math.round(x * 100) / 100;
  return { schema: "mechmap/rsi2-panel-dry-run/v1", brief: "discovery/mechmap/HANDOFF-2026-10-13b.md T2 s1", dry_run: RUN,
    task: SPEC.task, rule: SPEC.mode, prompt: `registry/prompts/${tplFile}`, prompt_sha256: sha(tpl),
    items: items.length, items_skipped_other_task: all.length - items.length, items_file_sha256: shaFileLf(itemsFile),
    order_equals_review_items: same, first_item: items[0]?.item_id ?? null, last_item: items.at(-1)?.item_id ?? null,
    prompt_chars_total: chars, seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])),
    seat_s: "not loaded in S1: registry/seats-v2.json stays closed (rsi-v1.json evaluation layer) until the orchestrator rules for T3",
    worst_case_usd: { j1_every_item: r2(worst.j1), j2_every_item: r2(worst.j2), j1_and_j2_every_item: r2(worst.j1 + worst.j2) },
    worst_case_rule: "SeatLedger.worstCase: max(1000, prompt chars / 3) input tokens x price in + max_tokens x price out, per seat per item",
    model_calls: 0 };
}

async function main() {
  const argv = process.argv.slice(2);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (process.env.MM_RUN) { console.error("leave MM_RUN unset: this driver's run directory is runs/RSI-2"); process.exit(2); }
  if (!argv.includes("--dry-run")) { console.error("T3 needs box A-RSI2 (HANDOFF-2026-10-13b §1.3): only --dry-run exists in this file"); process.exit(2); }
  const doc = dryRun();
  fs.writeFileSync(path.join(RUNS_RSI2, "panel-dry-run.json"), sortedJSON(doc));
  console.log(JSON.stringify({ items: doc.items, seats: doc.seats, worst_case_usd: doc.worst_case_usd, order_equals_review_items: doc.order_equals_review_items }));
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
