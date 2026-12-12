// panel-v2.mjs -- G0 v2 cross-family panel. v1's procedure (panel.mjs) with the v2 prompts
// (G0/v2/panel-judge-v2.txt, panel-arbiter-v2.txt), the two new labels (claim_type, perturbation),
// v2 seeds, a v2-only ledger and cap ($15), and up to 4 items in flight at once. Seats, temperature 0,
// maxTokens, the one-retry rule, quote validation, the load-bearing rule and the combination rule
// are v1's, unchanged. J2 is Opus 5.5 via TIER_MID (never Fable).
//
// usage: node panel-v2.mjs --pass first|repeat [--limit N] [--concurrency 4]
import fs from "node:fs";
import path from "node:path";
import { ROOT, SEATS, SEAT_MAXTOK, readJSONL, appendJSONL, shuffle, combine } from "./lib.mjs";
import {
  V2, WORK_V2, CAPS_V2, SHUFFLE_SEEDS_V2, REGISTRATION_V2,
  sanitizeVerdictV2, buildJudgePromptV2, buildArbiterPromptV2, pickLabel, claimTypeFinal,
} from "./v2lib.mjs";

process.env.TIER_MID ??= SEATS.j2.model;
const { chat, parseJsonLoose } = await import("file:///" + path.join(ROOT, "swarm", "router.mjs").replace(/\\/g, "/"));

const get = (flag, dflt) => { const i = process.argv.indexOf(flag); return i >= 0 ? process.argv[i + 1] : dflt; };
const pass = get("--pass", "first");
const limit = Number(get("--limit", "0")) || Infinity;
const concurrency = Math.max(1, Number(get("--concurrency", "4")) || 4);
const seed = SHUFFLE_SEEDS_V2[pass];
if (!seed) { console.error(`unknown pass ${pass}`); process.exit(2); }
const itemsPath = path.join(WORK_V2, "panel", pass === "first" ? "items-first.jsonl" : "items-repeat.jsonl");
const outPath = path.join(V2, "runs", "panel", "verdicts.jsonl");
const ledgerPath = path.join(V2, "runs", "panel", "ledger.json");
const rawDir = path.join(WORK_V2, "panel", "raw");
const judgeTpl = fs.readFileSync(path.join(V2, "panel-judge-v2.txt"), "utf8");
const arbiterTpl = fs.readFileSync(path.join(V2, "panel-arbiter-v2.txt"), "utf8");

const ledger = fs.existsSync(ledgerPath) ? JSON.parse(fs.readFileSync(ledgerPath, "utf8")) : {
  registration: REGISTRATION_V2,
  prices: Object.fromEntries(Object.entries(SEATS).map(([k, s]) => [k, { model: s.model, priceIn: s.priceIn, priceOut: s.priceOut }])),
  seats: {}, totalCostUsd: 0,
};
const spendGuard = (seat) => {
  const s = SEATS[seat];
  const projected = (SEAT_MAXTOK[seat] * s.priceOut + 8000 * s.priceIn) / 1e6;
  if (ledger.totalCostUsd + projected > CAPS_V2.spendUsd)
    throw new Error(`SPEND-CAP-BLOCKED: v2 spend $${ledger.totalCostUsd.toFixed(4)} + projected $${projected.toFixed(4)} > $${CAPS_V2.spendUsd}`);
};
const addCost = (seat, usage) => {
  const s = SEATS[seat];
  const inTok = usage?.prompt_tokens ?? 0, outTok = usage?.completion_tokens ?? 0;
  const cost = (inTok / 1e6) * s.priceIn + (outTok / 1e6) * s.priceOut;
  const t = (ledger.seats[seat] ??= { requests: 0, inputTokens: 0, outputTokens: 0, costUsd: 0 });
  t.requests += 1; t.inputTokens += inTok; t.outputTokens += outTok; t.costUsd += cost;
  ledger.totalCostUsd = Object.values(ledger.seats).reduce((sum, x) => sum + x.costUsd, 0);
  return cost;
};

// Amendment 1 (2026-10-04, before any v2 metric was computed): OpenRouter sometimes answers HTTP
// 200 with an empty message and no usage block (a provider-side failure the router passes
// through). That is a transport failure, not a verdict: retry it up to 5 times with back-off,
// without spending the one parse retry. Only a non-empty answer reaches the parser.
const TRANSPORT_TRIES = 5;
async function chatWithTransportRetry(seat, prompt) {
  let res = null;
  for (let t = 0; t < TRANSPORT_TRIES; t++) {
    spendGuard(seat);
    res = await chat({ tier: SEATS[seat].tier, temperature: 0, maxTokens: SEAT_MAXTOK[seat], messages: [{ role: "user", content: prompt }] });
    const empty = !String(res.message?.content ?? "").trim() && !res.usage;
    if (!empty) return { res, transportRetries: t };
    // Amendment 2: finish_reason content_filter is the provider's safety filter refusing the
    // call. Retrying is futile and must not be used to get around it: the seat abstains
    // (CANNOT_DETERMINE through the registered parse rule) and the row records filtered: true.
    if (res.finishReason === "content_filter") return { res, transportRetries: t, transportFailed: true, filtered: true };
    process.stderr.write(`  [panel-v2/${seat}] empty transport response (finish ${res.finishReason ?? "none"}), retry ${t + 1}/${TRANSPORT_TRIES - 1}\n`);
    await new Promise((r) => setTimeout(r, 10000 * (t + 1)));
  }
  return { res, transportRetries: TRANSPORT_TRIES, transportFailed: true };
}

async function judge(seat, item, haystack, j1, j2) {
  const prompt = seat === "arbiter" ? buildArbiterPromptV2(arbiterTpl, item, j1, j2) : buildJudgePromptV2(judgeTpl, item);
  let sanitized = null;
  for (let attempt = 0; attempt < 2; attempt++) {
    const { res, transportRetries, transportFailed, filtered } = await chatWithTransportRetry(seat, prompt);
    const raw = res.message?.content ?? "";
    sanitized = sanitizeVerdictV2(parseJsonLoose(raw), haystack);
    const cost = addCost(seat, res.usage);
    const f = path.join(rawDir, pass, seat, `${item.item_id}.json${attempt ? ".retry" : ""}`);
    fs.mkdirSync(path.dirname(f), { recursive: true });
    fs.writeFileSync(f, JSON.stringify({ item_id: item.item_id, seat, pass, model: res.model, prompt, content: raw, sanitized, usage: res.usage, cost_usd: cost,
      finish_reason: res.finishReason ?? null, transport_retries: transportRetries, transport_failed: !!transportFailed, filtered: !!filtered }, null, 2));
    if (!sanitized.unparseable || filtered) break;
  }
  if (sanitized.unparseable) sanitized = { ...sanitized, verdict: "CANNOT_DETERMINE" };
  return sanitized;
}

const strip = (s) => ({ verdict: s.verdict, quote_invalid: !!s.quote_invalid, unparseable: !!s.unparseable,
  species: s.species, design: s.design, scope: s.scope, clinical_form: s.clinical_form, claim_type: s.claim_type, perturbation: s.perturbation });

async function runItem(item) {
  const spendBefore = ledger.totalCostUsd;
  const haystack = `${item.title ?? ""} ${item.abstract ?? ""}`;
  const j1 = await judge("j1", item, haystack);
  const j2 = await judge("j2", item, haystack);
  const base = item.tier_cap === "T1" || item.tier_cap === "T2";
  const loadBearing = base || j1.scope === "OTHER_CONDITION" || j2.scope === "OTHER_CONDITION";
  let arb = null, arbCalled = false, final_state = null;
  if (pass === "first") {
    const split = ((j1.verdict === "SUPPORTED") ? 1 : 0) + ((j2.verdict === "SUPPORTED") ? 1 : 0) === 1;
    if (split) { arb = await judge("arbiter", item, haystack, j1, j2); arbCalled = true; }
    const comb = combine(j1, j2, arb, loadBearing);
    final_state = comb.final_state; arbCalled = comb.arbiter_called;
  }
  const fields = ["species", "design", "scope", "clinical_form", "perturbation"];
  appendJSONL(outPath, {
    item_id: item.item_id, pass, set: item.set, pmid: item.pmid,
    j1: strip(j1), j2: strip(j2), arbiter: arb ? strip(arb) : null, arbiter_called: arbCalled,
    load_bearing_base: base, load_bearing: loadBearing, final_state,
    labels: Object.fromEntries(fields.map((f) => [f, pickLabel(f, j1, j2, arb, arbCalled)])),
    claim_type: claimTypeFinal(j1, j2, arb, arbCalled),
    cost_usd: Math.round((ledger.totalCostUsd - spendBefore) * 1e6) / 1e6,
  });
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2) + "\n");
  process.stderr.write(`  ${item.item_id} -> ${final_state ?? "n/a(repeat)"} spend=$${ledger.totalCostUsd.toFixed(4)}\n`);
}

// --redo-empty (amendment 1): a verdict row is discarded and its item re-judged in full when any
// seat's final raw answer for this pass was an empty transport response (content "" and no
// usage). The criterion reads only transport metadata, never a verdict. Discarded rows are kept
// in verdicts-discarded.jsonl.
const seatFinalEmpty = (itemId, seat) => {
  const base = path.join(rawDir, pass, seat, `${itemId}.json`);
  const f = fs.existsSync(base + ".retry") ? base + ".retry" : base;
  if (!fs.existsSync(f)) return false;
  const j = JSON.parse(fs.readFileSync(f, "utf8"));
  return !String(j.content ?? "").trim() && !j.usage;
};
if (process.argv.includes("--redo-empty") && fs.existsSync(outPath)) {
  const keep = [], drop = [];
  for (const l of fs.readFileSync(outPath, "utf8").split(/\r?\n/)) {
    if (!l.trim()) continue;
    const r = JSON.parse(l);
    const affected = r.pass === pass && ["j1", "j2"].concat(r.arbiter_called ? ["arbiter"] : []).some((s) => seatFinalEmpty(r.item_id, s));
    (affected ? drop : keep).push(l);
  }
  if (drop.length) {
    fs.appendFileSync(path.join(V2, "runs", "panel", "verdicts-discarded.jsonl"), drop.map((l) => JSON.stringify({ ...JSON.parse(l), discarded_by: "amendment-1 empty transport response" })).join("\n") + "\n");
    fs.writeFileSync(outPath, keep.join("\n") + (keep.length ? "\n" : ""));
    for (const l of drop) { const id = JSON.parse(l).item_id; for (const s of ["j1", "j2", "arbiter"]) for (const ext of ["", ".retry"]) { const f = path.join(rawDir, pass, s, `${id}.json${ext}`); if (fs.existsSync(f)) fs.renameSync(f, f + ".discarded"); } }
  }
  process.stderr.write(`panel-v2: --redo-empty discarded ${drop.length} ${pass}-pass row(s)\n`);
}
const done = new Set();
if (fs.existsSync(outPath)) for (const l of fs.readFileSync(outPath, "utf8").split(/\r?\n/)) { if (!l.trim()) continue; try { const r = JSON.parse(l); if (r.pass === pass) done.add(r.item_id); } catch { /* skip */ } }
const queue = shuffle(readJSONL(itemsPath), seed).slice(0, limit).filter((it) => !done.has(it.item_id));
fs.mkdirSync(path.dirname(outPath), { recursive: true });
process.stderr.write(`panel-v2: pass=${pass} seed=${seed} items=${queue.length} (skipped ${done.size}) concurrency=${concurrency} spend=$${ledger.totalCostUsd.toFixed(4)}\n`);
let next = 0, failed = null;
async function worker() {
  while (!failed && next < queue.length) {
    const item = queue[next++];
    try { await runItem(item); } catch (e) { failed = e; }
  }
}
await Promise.all(Array.from({ length: concurrency }, worker));
if (failed) { process.stderr.write(`panel-v2: STOPPED: ${failed.message}\n`); process.exit(1); }
process.stderr.write(`panel-v2: done pass=${pass} total=$${ledger.totalCostUsd.toFixed(4)}\n`);
