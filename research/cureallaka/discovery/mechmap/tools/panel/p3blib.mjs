// The P3b panel layer (discovery/mechmap/HANDOFF-2026-10-06d P1, P4, P5, P7, P8): the task readout-review-v2 and the
// substitute seat S (registry/seats-v2.json). A new file: v2lib.mjs, panel-v2.mjs and panel-p3a.mjs are imported
// unchanged (P5x's registration hashes them, and its panel may be running).
//
// Seat S: called for an item only when J2's answer for it is a content-filter abstention (judgeSeat meta.filtered),
// with the same prompt; J2's call is never retried and the item never reworded. One call per attempt through
// swarm/router.mjs on the router's "expensive" tier (set to S's model before import): the candidate's provider object,
// temperature 0, its seed when registered, reasoning {effort: "medium"}, max_tokens 16384, usage accounting.
// Served check on every S call (seats-v2 served_check): servedProvider the pinned provider's name; servedModel the
// registered id or a dated version of it (-YYYYMMDD or -YYYY-MM-DD); usage.cost within 5% of (uncached prompt tokens x
// in + cache-read tokens x cache_read + completion tokens x out) / 1e6 at the listed prices. A content-filter answer is
// checked for provider and model only (a filtered answer need not be billed at the listed rate). A failed check voids
// the call and stops the run (BLOCKED_ROUTING); an HTTP 400 naming a parameter stops it (BLOCKED_PARAMETER); any other
// 4xx stops it (BLOCKED_ROUTING); nothing is substituted. P3's one retry for transport, empty, parse and length.
// An S answer that is filtered, or unparseable after the second attempt, is an abstention.
import fs from "node:fs";
import path from "node:path";
import { REGISTRY, readJSON, sleep } from "./lib.mjs";
import { TASKS, SeatLedger, sanitizeSeat } from "./v2lib.mjs";
import { StopRun } from "./panel-v2.mjs";

export const SEATS2_FILE = path.join(REGISTRY, "seats-v2.json");
export const loadSeats2 = () => readJSON(SEATS2_FILE);

// HANDOFF-2026-10-06d P1, P5: prompt readout-review-v2.txt (registry/r3-readouts-v2.json extension); slots MEASURE,
// CONSTRUCT_NAME, CONSTRUCT_DEFINITION; no quote; no arbiter. `raw` carries the verdict the entry rule reads;
// `verdict` maps SAME_DIRECTION -> SUPPORTED and NOT_A_MEASURE -> NOT_SUPPORTED (unused by the entry rule).
if (!TASKS["readout-review-v2"]) {
  TASKS["readout-review-v2"] = { prompt: "readout-review-v2.txt",
    verdicts: ["SAME_DIRECTION", "OPPOSITE_DIRECTION", "NOT_A_MEASURE", "CANNOT_DETERMINE"], positive: "SAME_DIRECTION",
    negative: "NOT_A_MEASURE", quote: false, text: false, loadBearing: false,
    enums: { problem: ["NONE", "TOO_BROAD", "DIFFERENT_PHENOMENON", "OTHER"] } };
}
export const DIRECTIONS = ["SAME_DIRECTION", "OPPOSITE_DIRECTION"];

// The provider names OpenRouter reports for the two pinned endpoints (provider_name in the endpoint lists read at T0,
// cached under MM/work/cache/http-p3b/).
export const PROVIDER_NAMES = { "google-ai-studio": "Google AI Studio", deepseek: "DeepSeek" };

export function seatSConfig(seats2, model) {
  const c = seats2.substitute.candidates.find((x) => x.model === model);
  if (!c) throw new Error(`${model} is not a seats-v2.json candidate`);
  if (/fable/i.test(model)) throw new Error(`no model call may use Fable (${model})`);
  if (["z-ai", "anthropic", "openai"].includes(c.family)) throw new Error(`${model}: family ${c.family} is not allowed for S`);
  const p = c.params, pr = c.listed_prices_usd_per_mtok;
  const providerName = PROVIDER_NAMES[(c.provider.only || [])[0]];
  if (!providerName) throw new Error(`${model}: no provider name for ${JSON.stringify(c.provider.only)}`);
  return { seat: "s", model, tier: "expensive", family: c.family, priceIn: pr.in, priceOut: pr.out, priceCacheRead: pr.cache_read,
    maxTokens: p.max_tokens, temperature: p.temperature, reasoning: p.reasoning, seed: p.seed ?? null, provider: c.provider,
    providerName, sol: false };
}

export function chatOptionsS(cfg, prompt, signal) {
  const o = { tier: cfg.tier, maxTokens: cfg.maxTokens, temperature: cfg.temperature, reasoning: cfg.reasoning,
    provider: cfg.provider, usageInclude: true, messages: [{ role: "user", content: prompt }] };
  if (cfg.seed != null) o.seed = cfg.seed;
  if (signal) o.signal = signal;
  return o;
}

const reEsc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
export function servedCheckS(res, cfg, { filtered = false } = {}) {
  const u = res?.usage || {};
  const pin = u.prompt_tokens ?? 0, pout = u.completion_tokens ?? 0;
  const cached = u.prompt_tokens_details?.cached_tokens ?? 0;
  const priced = (Math.max(0, pin - cached) * cfg.priceIn + cached * cfg.priceCacheRead + pout * cfg.priceOut) / 1e6;
  const cost = typeof u.cost === "number" ? u.cost : null;
  const providerOk = res?.servedProvider === cfg.providerName;
  const sm = String(res?.servedModel ?? "");
  const modelOk = sm === cfg.model || new RegExp(`^${reEsc(cfg.model)}-(\\d{8}|\\d{4}-\\d{2}-\\d{2})$`).test(sm);
  const costOk = filtered ? true : cost != null && priced > 0 && Math.abs(cost - priced) <= 0.05 * priced;
  return { ok: providerOk && modelOk && costOk, providerOk, modelOk, costOk, cost, expected: priced, cached, filtered };
}

function writeRaw(f, obj) {
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f, JSON.stringify(obj, null, 2));
}

// One S call, classified as panel-v2's callSeat classifies (ok | filtered | empty | length | transport).
export async function callSeatS(ctx, cfg, prompt, rawFile) {
  const worst = SeatLedger.worstCase(cfg, prompt);
  for (;;) {
    if (ctx.ledger.canReserve(ctx.phase, ctx.cap, worst)) { ctx.ledger.reserve(ctx.phase, worst); break; }
    if (!ctx.ledger.inFlight(ctx.phase)) throw new StopRun("CAP_REACHED", `${ctx.phase} spent $${ctx.ledger.spent(ctx.phase).toFixed(4)} + worst case $${worst.toFixed(4)} > cap $${ctx.cap}`);
    await sleep(ctx.waitMs ?? 2000);
  }
  let res = null, err = null;
  try {
    res = await ctx.chat(chatOptionsS(cfg, prompt, ctx.noSignal ? undefined : AbortSignal.timeout(10 * 60000)));
  } catch (e) { err = e; }
  ctx.ledger.release(ctx.phase, worst);
  const rec = { seat: "s", model: cfg.model, finish_reason: res?.finishReason ?? null, usage: res?.usage ?? null,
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
    if (status === 400 && /param|seed|temperature|reasoning|effort|max_tokens|provider/i.test(msg)) throw new StopRun("BLOCKED_PARAMETER", `${cfg.model} rejected a parameter (HTTP 400)`);
    if (status && status >= 400 && status < 500) throw new StopRun("BLOCKED_ROUTING", `${cfg.model} request rejected (HTTP ${status})`);
    return { kind: "transport", res: null, rec };
  }
  const content = String(res?.message?.content ?? "");
  const empty = !content.trim() && !res?.usage;
  let sc = { ok: true, checked: false };
  if (!empty) {
    sc = servedCheckS(res, cfg, { filtered: res?.finishReason === "content_filter" });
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

// Seat S on one item: panel-v2's judgeSeat rules (one retry for transport/parse/length/empty; filtered never retried).
export async function judgeSeatS(ctx, item, prompt) {
  const cfg = ctx.cfgs.s;
  let s = null;
  const meta = { attempts: 0, filtered: false, served_model: null, served_provider: null, cost_usd: 0, last_kind: null };
  for (let attempt = 0; attempt < 2; attempt++) {
    const rawFile = path.join(ctx.rawBase, "s", `${item.item_id}.json${attempt ? ".retry" : ""}`);
    const r = await callSeatS(ctx, cfg, prompt, rawFile);
    meta.attempts = attempt + 1;
    meta.served_model = r.rec.served_model; meta.served_provider = r.rec.served_provider;
    meta.cost_usd += r.rec.cost_usd ?? 0;
    meta.last_kind = r.kind;
    if (r.kind === "filtered") { meta.filtered = true; s = { verdict: "CANNOT_DETERMINE", raw: null, quote: "", quote_invalid: false, unparseable: false }; break; }
    if (r.kind === "ok") {
      s = sanitizeSeat(ctx.task, ctx.parseJsonLoose(r.res.message?.content ?? ""), item);
      if (!s.unparseable) break;
    } else {
      s = { verdict: "CANNOT_DETERMINE", raw: null, quote: "", quote_invalid: false, unparseable: true };
    }
  }
  return { s, meta };
}

export function seatRow(task, x) {
  if (!x) return null;
  const { s, meta } = x;
  const t = TASKS[task];
  const row = { verdict: s.verdict, raw: s.raw ?? null, quote_invalid: !!s.quote_invalid, unparseable: !!s.unparseable,
    filtered: !!meta.filtered, attempts: meta.attempts, served_model: meta.served_model, served_provider: meta.served_provider,
    cost_usd: Math.round(meta.cost_usd * 1e6) / 1e6 };
  for (const k of Object.keys(t.enums || {})) row[k] = s[k] ?? null;
  return row;
}
export const abstainedS = (x) => !!x && (x.meta.filtered || x.s.unparseable);

// gate-v2 R3 clearance with seat S (pure): CLEARED only when J1 is SUPPORTED and J2 is SUPPORTED, or J2's answer was a
// content-filter abstention and S is SUPPORTED.
export function bothJudgesS(j1s, j2, sS) {
  if (j1s?.verdict !== "SUPPORTED") return "NOT_CLEARED";
  if (j2?.meta?.filtered) return sS?.verdict === "SUPPORTED" ? "CLEARED" : "NOT_CLEARED";
  return j2?.s?.verdict === "SUPPORTED" ? "CLEARED" : "NOT_CLEARED";
}

// readout-review-v2's entry rule (pure): the direction an item enters with, or null.
export function enteredDirection(j1s, j2, sS) {
  const d = j1s?.raw;
  if (!DIRECTIONS.includes(d)) return null;
  if (!j2) return null;
  if (j2.meta?.filtered) return sS?.raw === d ? d : null;
  return j2.s?.raw === d ? d : null;
}
