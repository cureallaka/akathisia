// panel-tf.mjs -- G0 v3 triple-check panel (discovery/schema/HANDOFF-2026-10-04.md §6 P4, P5; T1 s4).
// The V3 copy of cureallaka@39073ee discovery/schema/g0/tools/panel-v2.mjs (last changed dc84170), adapted
// (the unadapted copy was replaced by this file):
//   - prompts: V3/panel-tf-judge-v1.txt (Appendix A) and V3/panel-tf-arbiter-v1.txt (Appendix A + B);
//   - verdicts: FAITHFUL / NOT_FAITHFUL / CANNOT_DETERMINE with a problem code (sanitizeTF), combined by
//     P5 (combineTF): the arbiter decides every item the two judges did not answer alike with
//     FAITHFUL or NOT_FAITHFUL, and can never clear a load-bearing item;
//   - P4 quote rule: a verdict counts only if its quote is empty or verbatim (whitespace-collapsed) in
//     the title or abstract, else that seat is CANNOT_DETERMINE;
//   - P4 retries: a content_filter reply is an abstention (CANNOT_DETERMINE, filtered: true), never
//     retried; any other transport or parse failure gets exactly one retry (v2's five transport tries
//     are gone). A chat() exception that repeats on the retry, a seat answered by another model, or the
//     $25 cap stops the run with that item unjudged (no verdict row; a resumed run judges it afresh);
//   - seats, temperature 0 (sent to every seat; Astra ignores it) and maxTokens are F5's; the router's
//     tier models are pinned to the seats before the router loads (J2 is Opus 5.5, never Fable);
//   - spend: the v3 panel ledger at the F5 prices, with a worst-case reservation per call in flight,
//     so concurrent calls cannot pass the cap together;
//   - one panel driver at a time: work/g0/v3/panel.pid; before each pass, wait while the Mechanism
//     Map panel (discovery/mechmap/work/panel-p2.pid) is alive (amendment 2), holding no pid file while
//     waiting (registration amendment 1), so two drivers that each wait on the other cannot deadlock.
// Verdict rows (ids, enums, filtered, cost; no quotes): V3/runs/panel/verdicts.jsonl; ledger:
// V3/runs/panel/ledger.json. Prompts and raw answers: work/g0/v3/panel/raw/<pass>/<seat>/<item>.json[.retry].
//
// usage (from the repo root; the router writes cwd/swarm/ledger.json):
//   node discovery/schema/g0/v3/tools/panel-tf.mjs --pass first|repeat|both [--concurrency 4] [--limit N]
//   add --dry-run to build and check every prompt with no model call (counts and worst-case cost only)
import fs from "node:fs";
import path from "node:path";
import { ROOT, SEATS, SEAT_MAXTOK, readJSONL, appendJSONL, shuffle, sleep } from "./lib.mjs";
import {
  V3, WORK_V3, CAPS_V3, SHUFFLE_SEEDS_V3, REGISTRATION_V3, JUDGE_PROMPT, ARBITER_PROMPT,
  sanitizeTF, buildTFJudgePrompt, buildTFArbiterPrompt, unfilledSlots, needsArbiter, combineTF,
} from "./v2lib.mjs";

export const PATHS = {
  items: (pass) => path.join(WORK_V3, "panel", pass === "first" ? "items-first.jsonl" : "items-repeat.jsonl"),
  verdicts: path.join(V3, "runs", "panel", "verdicts.jsonl"),
  ledger: path.join(V3, "runs", "panel", "ledger.json"),
  raw: path.join(WORK_V3, "panel", "raw"),
  pid: path.join(WORK_V3, "panel.pid"),
  heartbeat: path.join(WORK_V3, "panel.heartbeat.json"),
  mechmapPid: path.join(ROOT, "discovery", "mechmap", "work", "panel-p2.pid"),
};
export const CALL_TIMEOUT_MS = 10 * 60000;
export const RETRY_DELAY_MS = 15000;

export class StopRun extends Error {
  constructor(code, message) { super(`${code}: ${message}`); this.code = code; }
}

// ---------------- spend: v3 ledger at F5 prices, worst-case reservation ----------------
export const newLedger = () => ({
  registration: REGISTRATION_V3,
  prices: Object.fromEntries(Object.entries(SEATS).map(([k, s]) => [k, { model: s.model, priceIn: s.priceIn, priceOut: s.priceOut }])),
  seats: {}, totalCostUsd: 0,
});
// v2's projection: a full-length answer plus an 8,000-token prompt.
export const worstCase = (seat) => (SEAT_MAXTOK[seat] * SEATS[seat].priceOut + 8000 * SEATS[seat].priceIn) / 1e6;
export function makeSpend(ledger, cap) {
  let reserved = 0;
  return {
    reserve(seat) {
      const w = worstCase(seat);
      if (ledger.totalCostUsd + reserved + w > cap)
        throw new StopRun("SPEND_CAP", `spent $${ledger.totalCostUsd.toFixed(4)} + in flight $${reserved.toFixed(4)} + worst case $${w.toFixed(4)} > $${cap}`);
      reserved += w;
      return w;
    },
    release(w) { reserved -= w; },
    settle(seat, w, usage) {
      reserved -= w;
      const s = SEATS[seat];
      const inTok = usage?.prompt_tokens ?? 0, outTok = usage?.completion_tokens ?? 0;
      const cost = (inTok / 1e6) * s.priceIn + (outTok / 1e6) * s.priceOut;
      const t = (ledger.seats[seat] ??= { requests: 0, inputTokens: 0, outputTokens: 0, costUsd: 0 });
      t.requests += 1; t.inputTokens += inTok; t.outputTokens += outTok; t.costUsd += cost;
      ledger.totalCostUsd = Object.values(ledger.seats).reduce((sum, x) => sum + x.costUsd, 0);
      return cost;
    },
    reserved: () => reserved,
  };
}

// The seat's model must be the one that answered: the router reports its tier model; OpenRouter's
// served model, when given, must be that slug or a dated/variant form of it.
export const servedOk = (seat, res) => {
  const m = SEATS[seat].model, s = res?.servedModel;
  return res?.model === m && (s == null || s === m || String(s).startsWith(m + "-") || String(s).startsWith(m + ":"));
};

// ---------------- one seat on one item (P4) ----------------
// ctx: {chat, parseJsonLoose, spend, pass, rawDir|null, log, retryDelayMs}
export async function judgeSeat(ctx, seat, prompt, item) {
  const meta = { attempts: 0, filtered: false, transport_failed: false, finish_reason: null, served_model: null, cost_usd: 0 };
  let s = null;
  for (let attempt = 0; attempt < 2; attempt++) {
    meta.attempts = attempt + 1;
    const w = ctx.spend.reserve(seat);
    let res;
    try {
      res = await ctx.chat({ tier: SEATS[seat].tier, temperature: 0, maxTokens: SEAT_MAXTOK[seat],
        messages: [{ role: "user", content: prompt }], signal: AbortSignal.timeout(ctx.timeoutMs ?? CALL_TIMEOUT_MS) });
    } catch (e) {
      ctx.spend.release(w);
      if (e instanceof StopRun) throw e;
      const msg = String(e?.message ?? e).slice(0, 200);
      if (attempt === 0) { ctx.log(`  [${seat}] ${item.item_id} transport exception, one retry: ${msg}`); await sleep(ctx.retryDelayMs ?? RETRY_DELAY_MS); continue; }
      throw new StopRun("TRANSPORT", `${seat} ${item.item_id}: exception on the retry: ${msg}`);
    }
    const cost = ctx.spend.settle(seat, w, res.usage);
    meta.cost_usd += cost;
    if (!servedOk(seat, res)) throw new StopRun("SEAT_MODEL", `${seat} ${item.item_id}: answered by ${res?.model} / served ${res?.servedModel}`);
    const content = String(res.message?.content ?? "");
    meta.finish_reason = res.finishReason ?? null;
    meta.served_model = res.servedModel ?? null;
    const filtered = res.finishReason === "content_filter";
    const empty = !filtered && !content.trim() && !res.usage;
    s = filtered
      ? { verdict: "CANNOT_DETERMINE", problem: null, quote: "", quote_invalid: false, unparseable: false }
      : sanitizeTF(ctx.parseJsonLoose(content), item.title, item.abstract);
    if (ctx.rawDir) {
      const f = path.join(ctx.rawDir, ctx.pass, seat, `${item.item_id}.json${attempt ? ".retry" : ""}`);
      fs.mkdirSync(path.dirname(f), { recursive: true });
      fs.writeFileSync(f, JSON.stringify({ item_id: item.item_id, seat, pass: ctx.pass, attempt: attempt + 1, model: res.model,
        served_model: res.servedModel ?? null, served_provider: res.servedProvider ?? null, prompt, content, sanitized: s,
        usage: res.usage ?? null, cost_usd: cost, finish_reason: res.finishReason ?? null, filtered, empty }, null, 2));
    }
    meta.transport_failed = empty;
    if (filtered) { meta.filtered = true; break; } // abstention: no retry
    if (!empty && !s.unparseable) break;          // a usable answer
    // empty transport response or parse failure: exactly one retry
  }
  return { ...s, ...meta };
}

const strip = (s) => ({
  verdict: s.verdict, problem: s.problem ?? null, filtered: !!s.filtered, quote_empty: !String(s.quote ?? "").trim(),
  quote_invalid: !!s.quote_invalid, unparseable: !!s.unparseable, transport_failed: !!s.transport_failed,
  attempts: s.attempts, finish_reason: s.finish_reason ?? null, served_model: s.served_model ?? null,
  cost_usd: Math.round((s.cost_usd ?? 0) * 1e6) / 1e6,
});

// ---------------- one item (P2, P5) ----------------
export async function runItem(ctx, item) {
  const base = { item_id: item.item_id, pass: ctx.pass, set: item.set, type: item.type ?? null, edge_id: item.edge_id,
    pmid: item.pmid, load_bearing: !!item.load_bearing, registration: REGISTRATION_V3 };
  if (!item.has_abstract) // P2: no model call
    return { ...base, j1: null, j2: null, arbiter: null, arbiter_called: false, tf_state: ctx.pass === "first" ? "TF_NO_ABSTRACT" : null, tf_problem: null, cost_usd: 0 };
  const jp = buildTFJudgePrompt(ctx.judgeTpl, item);
  const j1 = await judgeSeat(ctx, "j1", jp, item);
  const j2 = await judgeSeat(ctx, "j2", jp, item);
  let arb = null, comb = { tf_state: null, tf_problem: null, arbiter_called: false };
  if (ctx.pass === "first") { // the repeat pass runs J1 and J2 only
    if (needsArbiter(j1, j2)) arb = await judgeSeat(ctx, "arbiter", buildTFArbiterPrompt(ctx.arbiterTpl, item, j1, j2), item);
    comb = combineTF(j1, j2, arb, !!item.load_bearing);
  }
  const cost = (j1.cost_usd ?? 0) + (j2.cost_usd ?? 0) + (arb?.cost_usd ?? 0);
  return { ...base, j1: strip(j1), j2: strip(j2), arbiter: arb ? strip(arb) : null, arbiter_called: comb.arbiter_called,
    tf_state: comb.tf_state, tf_problem: comb.tf_problem, cost_usd: Math.round(cost * 1e6) / 1e6 };
}

// ---------------- driver ----------------
export const readTemplate = (f) => fs.readFileSync(f, "utf8").replace(/\r\n/g, "\n");
const readPid = (f) => { try { const m = /\d+/.exec(fs.readFileSync(f, "utf8")); return m ? Number(m[0]) : null; } catch { return null; } };
export const pidAlive = (pid) => { if (!pid) return false; try { process.kill(pid, 0); return true; } catch (e) { return e.code === "EPERM"; } };

function dryRun(passes, judgeTpl, arbiterTpl) {
  const out = { dry_run: true, passes: {}, worst_case_usd: 0, cap_usd: CAPS_V3.spendUsd };
  const fake = { verdict: "CANNOT_DETERMINE", problem: null, quote: "", quote_invalid: false, filtered: false };
  for (const pass of passes) {
    const items = readJSONL(PATHS.items(pass));
    let bad = 0, maxChars = 0, calls = 0, worst = 0;
    for (const it of items) {
      if (!it.has_abstract) continue;
      const jp = buildTFJudgePrompt(judgeTpl, it);
      const prompts = [jp];
      if (pass === "first") prompts.push(buildTFArbiterPrompt(arbiterTpl, it, fake, { ...fake, filtered: true }), buildTFArbiterPrompt(arbiterTpl, it, fake, fake));
      for (const p of prompts) { if (unfilledSlots(p).length || /—\w+→/.test(p) === false || p.includes(it.edge_id)) bad++; maxChars = Math.max(maxChars, p.length); }
      calls += 2; worst += worstCase("j1") + worstCase("j2");
      if (pass === "first") { calls += 1; worst += worstCase("arbiter"); }
    }
    out.passes[pass] = { items: items.length, no_abstract: items.filter((i) => !i.has_abstract).length, prompts_bad: bad, max_prompt_chars: maxChars, max_calls_without_retries: calls, worst_case_usd: Math.round(worst * 100) / 100 };
    out.worst_case_usd += worst;
  }
  out.worst_case_usd = Math.round(out.worst_case_usd * 100) / 100;
  console.log(JSON.stringify(out));
  return Object.values(out.passes).every((p) => p.prompts_bad === 0);
}

async function runPass(pass, ctxBase, concurrency, limit) {
  const done = new Set();
  if (fs.existsSync(PATHS.verdicts)) for (const l of fs.readFileSync(PATHS.verdicts, "utf8").split(/\r?\n/)) {
    if (!l.trim()) continue;
    const r = JSON.parse(l);
    if (r.pass === pass) done.add(r.item_id);
  }
  const seed = SHUFFLE_SEEDS_V3[pass];
  const queue = shuffle(readJSONL(PATHS.items(pass)), seed).slice(0, limit).filter((it) => !done.has(it.item_id));
  const ctx = { ...ctxBase, pass };
  ctx.log(`panel-tf: pass=${pass} seed=${seed} items=${queue.length} (skipped ${done.size}) concurrency=${concurrency} spend=$${ctx.ledger.totalCostUsd.toFixed(4)}`);
  let next = 0, failed = null, n = 0;
  const worker = async () => {
    while (!failed && next < queue.length) {
      const item = queue[next++];
      try {
        const row = await runItem(ctx, item);
        appendJSONL(PATHS.verdicts, row);
        fs.writeFileSync(PATHS.ledger, JSON.stringify(ctx.ledger, null, 2) + "\n");
        n++;
        fs.writeFileSync(PATHS.heartbeat, JSON.stringify({ pass, done_this_run: n, queued: queue.length, skipped: done.size, spend_usd: Math.round(ctx.ledger.totalCostUsd * 1e4) / 1e4, pid: process.pid }) + "\n");
        ctx.log(`  ${item.item_id} -> ${row.tf_state ?? "n/a(repeat)"} spend=$${ctx.ledger.totalCostUsd.toFixed(4)}`);
      } catch (e) { failed = e; }
    }
  };
  await Promise.all(Array.from({ length: concurrency }, worker));
  fs.writeFileSync(PATHS.ledger, JSON.stringify(ctx.ledger, null, 2) + "\n");
  if (failed) throw failed;
  ctx.log(`panel-tf: done pass=${pass} total=$${ctx.ledger.totalCostUsd.toFixed(4)}`);
}

// One panel at a time (registration amendment 1): this driver holds work/g0/v3/panel.pid only while it
// may call the router. Before each pass it takes its turn: if the Mechanism Map panel's pid file names
// a live process, it releases its own pid file (so a Mechanism Map driver waiting on it can run) and
// waits, logging every 30 minutes; otherwise it writes its pid file and re-checks once.
const writeOwnPid = () => { fs.mkdirSync(path.dirname(PATHS.pid), { recursive: true }); fs.writeFileSync(PATHS.pid, String(process.pid) + "\n"); };
const releaseOwnPid = () => { try { if (readPid(PATHS.pid) === process.pid) fs.unlinkSync(PATHS.pid); } catch { /* gone */ } };
async function takeTurn(log) {
  let lastLog = 0;
  for (;;) {
    if (!pidAlive(readPid(PATHS.mechmapPid))) {
      writeOwnPid();
      if (!pidAlive(readPid(PATHS.mechmapPid))) return;
    }
    releaseOwnPid();
    if (Date.now() - lastLog >= 30 * 60000) { log(`panel-tf: waiting -- Mechanism Map panel pid ${readPid(PATHS.mechmapPid)} is alive`); lastLog = Date.now(); }
    await sleep(60000);
  }
}

async function main() {
  const get = (flag, dflt) => { const i = process.argv.indexOf(flag); return i >= 0 ? process.argv[i + 1] : dflt; };
  const passArg = get("--pass", "first");
  const passes = passArg === "both" ? ["first", "repeat"] : [passArg];
  if (!passes.every((p) => SHUFFLE_SEEDS_V3[p])) { console.error(`unknown pass ${passArg}`); process.exit(2); }
  const limit = Number(get("--limit", "0")) || Infinity;
  const concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
  const judgeTpl = readTemplate(JUDGE_PROMPT), arbiterTpl = readTemplate(ARBITER_PROMPT);
  if (process.argv.includes("--dry-run")) process.exit(dryRun(passes, judgeTpl, arbiterTpl) ? 0 : 1);

  if (path.resolve(process.cwd()) !== path.resolve(ROOT)) { console.error("run from the repo root (the router writes cwd/swarm/ledger.json)"); process.exit(2); }
  const other = readPid(PATHS.pid);
  if (other && other !== process.pid && pidAlive(other)) { console.error(`panel-tf: another driver is running (pid ${other})`); process.exit(2); }
  process.on("exit", releaseOwnPid);

  // Pin the router's tiers to the F5 seats before it loads (never Fable).
  process.env.TIER_CHEAP = SEATS.j1.model;
  process.env.TIER_MID = SEATS.j2.model;
  process.env.TIER_FRONTIER = SEATS.arbiter.model;
  const { chat, parseJsonLoose } = await import("file:///" + path.join(ROOT, "swarm", "router.mjs").replace(/\\/g, "/"));
  fs.mkdirSync(path.dirname(PATHS.ledger), { recursive: true });
  const ledger = fs.existsSync(PATHS.ledger) ? JSON.parse(fs.readFileSync(PATHS.ledger, "utf8")) : newLedger();
  const log = (s) => process.stderr.write(`${new Date().toISOString().slice(0, 16)}Z ${s}\n`);
  const ctxBase = { chat, parseJsonLoose, ledger, spend: makeSpend(ledger, CAPS_V3.spendUsd), rawDir: PATHS.raw, log, judgeTpl, arbiterTpl };
  try {
    for (const pass of passes) {
      await takeTurn(log);
      await runPass(pass, ctxBase, concurrency, limit);
    }
  } catch (e) {
    log(`panel-tf: STOPPED: ${e.message}`);
    process.exit(1);
  }
}
if (process.argv[1] && path.resolve(process.argv[1]).toLowerCase().endsWith("panel-tf.mjs")) await main();
