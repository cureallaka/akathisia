// copied from cureallaka@51c36ed discovery/schema/g0/tools/v2lib.mjs (last changed e30c431) and rewritten as
// the Mechanism Map P0 seat layer (discovery/mechmap/HANDOFF-2026-10-04.md T1): seats only from
// registry/seats-v1.json (P1), box A2 caps, the P2 verdict mapping, the P3 quote rule, the P10
// incidence classes and drug aggregate, the served check and the seat ledger. G0 v2's two extra
// labels (claim_type, perturbation) and its relation normaliser are not used here and are dropped.
import fs from "node:fs";
import path from "node:path";
import { REGISTRY, PROMPTS, RUNS, RUN_NAME, readJSON, sha256, fillTemplate, unfilledSlots } from "./lib.mjs";

// ---------------- seats (P1) ----------------
export const SEATS_FILE = path.join(REGISTRY, "seats-v1.json");
export const loadSeats = () => readJSON(SEATS_FILE);
export const SOL_MODELS = new Set(["openai/gpt-6.1-sol", "openai/gpt-6.1-sol-pro"]);
export const INCUMBENT = "openai/gpt-6-astra";
// File slug of a candidate (brief T2 s3: runs/P0/seatcal/sol-verdicts.jsonl): openai/gpt-6.1-sol -> sol, -sol-pro -> sol-pro.
export const candidateSlug = (model) => model.split("/")[1].replace(/^gpt-6\.1-/, "");

// Box A2 (brief §1.4): seat-ledger USD caps. The calibration caps are also data in seats-v1.json;
// seatcalCap() refuses to run if the two disagree. The task-panel cap depends on the run directory
// (HANDOFF-2026-10-05 P1): P0 $35 (HANDOFF-2026-10-04 box A2), P2 $20 (HANDOFF-2026-10-05 box A2,
// registry/va-v1.json cap_usd; panel-v2.mjs refuses to run if the two disagree). Other runs: no cap, no panel.
// HANDOFF-2026-10-05b P1: P2B $10 (box A2, registry/va-v2.json cap_usd).
// HANDOFF-2026-10-05c P1: P2C $5 (box A2, registry/va-v3.json cap_usd).
// HANDOFF-2026-10-06 P1: P2D $5 (box A2, registry/va-v4.json cap_usd).
export const RUN_TASK_CAPS = { P0: 35, P2: 20, P2B: 10, P2C: 5, P2D: 5 };
export const A2 = { "openai/gpt-6.1-sol": 15, "openai/gpt-6.1-sol-pro": 20, tasks: RUN_TASK_CAPS[RUN_NAME] ?? 0 };
export function seatcalCap(seats, model) {
  const fromFile = seats.calibration?.spend_cap_usd?.[model];
  if (A2[model] == null || fromFile !== A2[model]) throw new Error(`cap mismatch for ${model}: A2 ${A2[model]} vs seats-v1.json ${fromFile}`);
  return A2[model];
}

// An arbiter entry (a candidate, the incumbent, or seats.arbiter once registered) -> seat config.
function arbiterConfig(a) {
  if (!a || !a.model) throw new Error("no arbiter entry");
  const sol = SOL_MODELS.has(a.model);
  const cfg = {
    seat: "arbiter", model: a.model, tier: "frontier",
    priceIn: a.price_usd_per_mtok.in, priceOut: a.price_usd_per_mtok.out, sol,
  };
  if (sol) {
    // P1: reasoning {effort: "max"}, the candidate's provider object, seed, maxTokens 64000,
    // usageInclude true, and no temperature (F6: the endpoint does not list it).
    if (a.reasoning?.effort !== "max") throw new Error(`${a.model}: registered effort is not max`);
    if (a.max_tokens !== 64000) throw new Error(`${a.model}: registered max_tokens is not 64000`);
    if (!a.provider || a.seed == null) throw new Error(`${a.model}: provider or seed missing`);
    Object.assign(cfg, { maxTokens: 64000, reasoning: a.reasoning, provider: a.provider, seed: a.seed });
    // A seat registered with cache prices (seatcal amendment 1) gets the cache-priced served check.
    if (a.price_usd_per_mtok.cache_read != null && a.price_usd_per_mtok.cache_write != null)
      Object.assign(cfg, { priceCacheRead: a.price_usd_per_mtok.cache_read, priceCacheWrite: a.price_usd_per_mtok.cache_write });
  } else {
    // An Astra call is made exactly as G0 makes it: temperature 0, maxTokens 4096, nothing else.
    Object.assign(cfg, { maxTokens: a.max_tokens, temperature: 0 });
  }
  return cfg;
}

// seat = "j1" | "j2" | "arbiter". For the arbiter: opts.candidate (seat gate) or the registered
// seats.arbiter (task panels; it must exist, i.e. after T2).
export function seatConfig(seats, seat, opts = {}) {
  if (seat === "j1" || seat === "j2") {
    const s = seats.seats[seat];
    return { seat, model: s.model, tier: s.router_tier, priceIn: s.price_usd_per_mtok.in, priceOut: s.price_usd_per_mtok.out,
      maxTokens: s.max_tokens, temperature: s.temperature, sol: false };
  }
  if (seat !== "arbiter") throw new Error(`unknown seat ${seat}`);
  if (opts.candidate) {
    const a = opts.candidate === INCUMBENT ? seats.arbiter_incumbent : seats.arbiter_candidates.find((c) => c.model === opts.candidate);
    return arbiterConfig(a);
  }
  if (!seats.seats.arbiter) throw new Error("seats.arbiter is not registered yet (T2 writes it)");
  return arbiterConfig(seats.seats.arbiter);
}

// The router options for one call of a seat (temperature only when the seat has one).
export function chatOptions(cfg, prompt, signal) {
  const o = { tier: cfg.tier, maxTokens: cfg.maxTokens, messages: [{ role: "user", content: prompt }] };
  if (cfg.sol) Object.assign(o, { reasoning: cfg.reasoning, provider: cfg.provider, seed: cfg.seed, usageInclude: true });
  else o.temperature = cfg.temperature;
  if (signal) o.signal = signal;
  return o;
}

// ---------------- tasks, prompts and the P2 mapping ----------------
// positive -> SUPPORTED, negative -> NOT_SUPPORTED, CANNOT_DETERMINE stays (P2).
// loadBearing: the arbiter can never clear (P2): fact-check, incidence-check, mapping-review.
export const TASKS = {
  seatcal: { prompt: "arbiter-calibration-v1.txt", verdicts: ["FAITHFUL", "NOT_FAITHFUL", "CANNOT_DETERMINE"], positive: "FAITHFUL", negative: "NOT_FAITHFUL",
    quote: true, text: true, enums: { problem: ["NONE", "WRONG_DIRECTION", "WRONG_ENTITY", "RELATION_TOO_STRONG", "POLARITY_WRONG", "PERTURBATION_LOST", "SPECIES_WRONG", "FORM_WRONG", "NOT_IN_ABSTRACT", "OTHER"] } },
  "fact-check": { prompt: "fact-check-v1.txt", verdicts: ["REPORTS", "DOES_NOT_REPORT", "CANNOT_DETERMINE"], positive: "REPORTS", negative: "DOES_NOT_REPORT",
    quote: true, text: true, loadBearing: true, enums: { basis: ["RCT", "CONTROLLED_STUDY", "OBSERVATIONAL", "CASE_REPORT_OR_SERIES", "REVIEW_OR_COMMENTARY", "ANIMAL_OR_LAB", "OTHER"] } },
  "incidence-check": { prompt: "incidence-check-v1.txt", classBased: true, quote: true, text: true, loadBearing: true,
    enums: { significance: ["SIGNIFICANTLY_HIGHER_WITH_DRUG", "NOT_SIGNIFICANT", "NOT_TESTED_OR_NOT_STATED"], design: ["RCT", "POOLED_RCTS", "META_ANALYSIS", "OTHER"] } },
  "construct-source": { prompt: "construct-source-v1.txt", verdicts: ["ESTABLISHES", "DOES_NOT", "CANNOT_DETERMINE"], positive: "ESTABLISHES", negative: "DOES_NOT",
    quote: true, text: true, loadBearing: false, enums: { species: ["HUMAN", "ANIMAL", "BOTH", "NONE"] } },
  "mapping-review": { prompt: "mapping-review-v1.txt", verdicts: ["DEFENSIBLE", "NOT_DEFENSIBLE", "CANNOT_DETERMINE"], positive: "DEFENSIBLE", negative: "NOT_DEFENSIBLE",
    quote: false, text: false, loadBearing: true, enums: { problem: ["NONE", "TOO_BROAD", "TOO_NARROW", "DIFFERENT_PHENOMENON", "NOT_MEASURABLE", "OTHER"] } },
  occupancy: { prompt: "occupancy-v1.txt", verdicts: ["REPORTS", "NOT_REPORTED", "CANNOT_DETERMINE"], positive: "REPORTS", negative: "NOT_REPORTED",
    quote: true, text: true, loadBearing: false, enums: {}, targets: true },
  // HANDOFF-2026-10-05 P2/P3: slots TITLE, SENTENCE, STATEMENT come from item.slots; not load-bearing (the
  // arbiter may clear); a quote counts only if empty or passing the vocab-v2 quote rule against the SENTENCE shown.
  "statement-check": { prompt: "statement-check-v1.txt", verdicts: ["SUPPORTED", "NOT_SUPPORTED", "CANNOT_DETERMINE"], positive: "SUPPORTED", negative: "NOT_SUPPORTED",
    quote: true, text: false, loadBearing: false, quoteSlot: "SENTENCE",
    enums: { problem: ["NONE", "NOT_IN_SENTENCE", "WRONG_ENTITY", "WRONG_DIRECTION", "WRONG_SIGN", "WRONG_SITE", "RELATION_TOO_STRONG", "NEGATED_OR_PROPOSED", "OTHER"] } },
  // HANDOFF-2026-10-05b P1: slots TITLE, TEXT, STATEMENT (registry/va-v2.json text_slot); the quote rule is checked
  // against the TEXT shown; otherwise as statement-check.
  "statement-check-v2": { prompt: "statement-check-v2.txt", verdicts: ["SUPPORTED", "NOT_SUPPORTED", "CANNOT_DETERMINE"], positive: "SUPPORTED", negative: "NOT_SUPPORTED",
    quote: true, text: false, loadBearing: false, quoteSlot: "TEXT",
    enums: { problem: ["NONE", "NOT_IN_TEXT", "WRONG_ENTITY", "WRONG_DIRECTION", "WRONG_SIGN", "WRONG_SITE", "RELATION_TOO_STRONG", "NEGATED_OR_PROPOSED", "OTHER"] } },
  // HANDOFF-2026-10-05c P1: prompt statement-check-v3.txt (only the site rule changes; registry/va-v3.json);
  // slots, enums and the quote rule against TEXT as statement-check-v2.
  "statement-check-v3": { prompt: "statement-check-v3.txt", verdicts: ["SUPPORTED", "NOT_SUPPORTED", "CANNOT_DETERMINE"], positive: "SUPPORTED", negative: "NOT_SUPPORTED",
    quote: true, text: false, loadBearing: false, quoteSlot: "TEXT",
    enums: { problem: ["NONE", "NOT_IN_TEXT", "WRONG_ENTITY", "WRONG_DIRECTION", "WRONG_SIGN", "WRONG_SITE", "RELATION_TOO_STRONG", "NEGATED_OR_PROPOSED", "OTHER"] } },
  // HANDOFF-2026-10-06 P1: prompt statement-check-v4.txt (v3 plus two rules: the quoted name the text uses, and the
  // modification-effect claim; registry/va-v4.json); slots, enums and the quote rule against TEXT as statement-check-v3.
  "statement-check-v4": { prompt: "statement-check-v4.txt", verdicts: ["SUPPORTED", "NOT_SUPPORTED", "CANNOT_DETERMINE"], positive: "SUPPORTED", negative: "NOT_SUPPORTED",
    quote: true, text: false, loadBearing: false, quoteSlot: "TEXT",
    enums: { problem: ["NONE", "NOT_IN_TEXT", "WRONG_ENTITY", "WRONG_DIRECTION", "WRONG_SIGN", "WRONG_SITE", "RELATION_TOO_STRONG", "NEGATED_OR_PROPOSED", "OTHER"] } },
  // HANDOFF-2026-10-06b P1: prompt statement-check-v5.txt (registry/va-v5.json, gate-v2.json): slots and the quote
  // rule against TEXT as statement-check-v4; two more problem codes, WRONG_PLACE_OR_MEASURE and WRONG_STATE.
  "statement-check-v5": { prompt: "statement-check-v5.txt", verdicts: ["SUPPORTED", "NOT_SUPPORTED", "CANNOT_DETERMINE"], positive: "SUPPORTED", negative: "NOT_SUPPORTED",
    quote: true, text: false, loadBearing: false, quoteSlot: "TEXT",
    enums: { problem: ["NONE", "NOT_IN_TEXT", "WRONG_ENTITY", "WRONG_DIRECTION", "WRONG_SIGN", "WRONG_SITE", "WRONG_PLACE_OR_MEASURE", "WRONG_STATE", "RELATION_TOO_STRONG", "NEGATED_OR_PROPOSED", "OTHER"] } },
  // HANDOFF-2026-10-06b P1, P3: prompt readout-review-v1.txt (registry/r3-readouts-v1.json review): slots MEASURE,
  // CONSTRUCT_NAME, CONSTRUCT_DEFINITION; no quote; not load-bearing (G0's combine() with the arbiter on splits).
  "readout-review": { prompt: "readout-review-v1.txt", verdicts: ["DEFENSIBLE", "NOT_DEFENSIBLE", "CANNOT_DETERMINE"], positive: "DEFENSIBLE", negative: "NOT_DEFENSIBLE",
    quote: false, text: false, loadBearing: false, enums: { problem: ["NONE", "OPPOSITE_DIRECTION", "TOO_BROAD", "DIFFERENT_PHENOMENON", "OTHER"] } },
};
export const ADDENDUM = "arbiter-addendum-v1.txt";
export const readPrompt = (file) => fs.readFileSync(path.join(PROMPTS, file), "utf8").replace(/\r\n/g, "\n");

export function mapVerdict(task, raw) {
  const t = TASKS[task];
  if (raw === t.positive) return "SUPPORTED";
  if (raw === t.negative) return "NOT_SUPPORTED";
  return "CANNOT_DETERMINE";
}

// Slots shown to a seat: TITLE/ABSTRACT for text tasks plus the item's own slots.
export function itemSlots(item) {
  const m = { ...(item.slots || {}) };
  if (TASKS[item.task]?.text) { m.TITLE = item.title ?? ""; m.ABSTRACT = item.abstract ?? ""; }
  return m;
}
export function buildPrompt(task, item, tpl) {
  const p = fillTemplate(tpl, itemSlots(item));
  const left = unfilledSlots(p);
  if (left.length) throw new Error(`${item.item_id}: unfilled slots ${left.join(",")}`);
  return p;
}
// Task-panel arbiter prompt = the task prompt plus arbiter-addendum-v1.txt (P2). The seat gate
// uses arbiter-calibration-v1.txt (Appendix A + B) with both judge slots from the seats-v1.json stub.
export function buildArbiterPrompt(task, item, tpl, addendum, j1Json, j2JsonOrAbstained) {
  const left = buildPrompt(task, item, tpl);
  const add = fillTemplate(addendum, { J1_JSON: j1Json, J2_JSON_OR_ABSTAINED: j2JsonOrAbstained });
  const p = left.replace(/\n*$/, "\n") + add;
  const rest = unfilledSlots(p);
  if (rest.length) throw new Error(`${item.item_id}: unfilled slots ${rest.join(",")}`);
  return p;
}
export function buildSeatcalPrompt(item, tpl, seats) {
  const js = seats.calibration.judge_slots;
  const p = fillTemplate(tpl, { ...itemSlots(item), J1_JSON: js.J1_JSON, J2_JSON_OR_ABSTAINED: js.J2_JSON_OR_ABSTAINED });
  const left = unfilledSlots(p);
  if (left.length) throw new Error(`${item.item_id}: unfilled slots ${left.join(",")}`);
  return p;
}

// ---------------- P3 quotes ----------------
export const collapse = (s) => String(s ?? "").replace(/\s+/g, " ").trim();
// A quote counts if it is empty or appears verbatim (whitespace-collapsed) in the title or the abstract shown.
// A task with a quoteSlot (statement-check) instead applies the vocab-v2 quote rule against that slot only.
export function quoteValid(quote, item, task) {
  const q = collapse(quote);
  if (!q) return true;
  const slot = task ? TASKS[task]?.quoteSlot : null;
  if (slot) return quoteRulePasses(quote, item.slots?.[slot] ?? "");
  return [item.title, item.abstract].some((t) => collapse(t).includes(q));
}
// vocab-v2 quote_rule (the same rule as tools/passb.py quote_passes): NFKC, lower case, maximal [a-z0-9]+
// runs; the quote passes when its run sequence occurs contiguously in the target's run sequence.
export const quoteRuns = (s) => String(s ?? "").normalize("NFKC").toLowerCase().match(/[a-z0-9]+/g) ?? [];
export function quoteRulePasses(quote, target) {
  const q = quoteRuns(quote), t = quoteRuns(target);
  if (!q.length) return false;
  return (" " + t.join(" ") + " ").includes(" " + q.join(" ") + " ");
}
export const quoteSha = (q) => (collapse(q) ? sha256(collapse(q)) : null);

// parsed = parseJsonLoose output (may be garbage). Returns the sanitised seat answer:
// {verdict (mapped), raw, quote, quote_invalid, unparseable, <enum fields>, [targets], [incidence fields]}.
export function sanitizeSeat(task, parsed, item) {
  const t = TASKS[task];
  const bad = { verdict: "CANNOT_DETERMINE", raw: null, quote: "", quote_invalid: false, unparseable: true };
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return bad;
  const out = { quote: t.quote && typeof parsed.quote === "string" ? parsed.quote : "", quote_invalid: false, unparseable: false };
  for (const [k, vals] of Object.entries(t.enums || {})) out[k] = vals.includes(parsed[k]) ? parsed[k] : null;
  if (t.classBased) {
    if (typeof parsed.reported !== "boolean") return bad;
    const num = (v) => (typeof v === "number" && Number.isFinite(v) ? v : null);
    out.reported = parsed.reported;
    out.drug_rate_percent = num(parsed.drug_rate_percent);
    out.placebo_rate_percent = num(parsed.placebo_rate_percent);
    if (out.reported && !out.significance) return bad; // a reported comparison needs a significance enum
    if (!out.reported && !out.significance) out.significance = "NOT_TESTED_OR_NOT_STATED";
    out.raw = out.reported ? "REPORTED" : "NOT_REPORTED";
    out.verdict = "ANSWERED";
  } else {
    const v = String(parsed.verdict ?? "");
    if (!t.verdicts.includes(v)) return bad;
    out.raw = v;
    out.verdict = mapVerdict(task, v);
    if (t.targets) out.targets = Array.isArray(parsed.targets) ? parsed.targets.filter((x) => typeof x === "string").map((x) => collapse(x).slice(0, 60)).filter(Boolean) : [];
  }
  if (t.quote && !quoteValid(out.quote, item, task)) {
    out.quote_invalid = true;
    out.verdict = "CANNOT_DETERMINE"; // P3: the verdict no longer counts
  }
  return out;
}

// The judge JSON shown to an arbiter (G0's judgeCore pattern: an invalid quote is blanked).
export function judgeJson(task, s) {
  const t = TASKS[task];
  const core = {};
  if (t.classBased) {
    if (s.unparseable) core.reported = null;
    else Object.assign(core, { reported: s.reported, drug_rate_percent: s.drug_rate_percent, placebo_rate_percent: s.placebo_rate_percent });
    core.significance = s.significance ?? null; core.design = s.design ?? null;
  } else {
    core.verdict = s.unparseable || s.quote_invalid || !s.raw ? "CANNOT_DETERMINE" : s.raw;
    for (const k of Object.keys(t.enums || {})) core[k] = s[k] ?? null;
    if (t.targets) core.targets = s.targets ?? [];
  }
  if (t.quote) core.quote = s.quote_invalid ? "" : (s.quote ?? "");
  return JSON.stringify(core);
}

// ---------------- P10 incidence classes and drug aggregate ----------------
export const isNum = (v) => typeof v === "number" && Number.isFinite(v);
export function incidenceClass(s) {
  if (!s || s.unparseable || s.verdict === "CANNOT_DETERMINE") return "CANNOT_DETERMINE";
  if (s.reported === false) return "NOT_REPORTED";
  const sig = s.significance, d = s.drug_rate_percent, p = s.placebo_rate_percent, both = isNum(d) && isNum(p);
  if (sig === "SIGNIFICANTLY_HIGHER_WITH_DRUG") return "HIGHER";
  if (sig === "NOT_TESTED_OR_NOT_STATED" && both && d >= 2 * p && d - p >= 5) return "HIGHER";
  if (sig === "NOT_SIGNIFICANT") return "NOT_HIGHER";
  if (sig === "NOT_TESTED_OR_NOT_STATED" && both && d - p <= 2) return "NOT_HIGHER";
  return "INDETERMINATE";
}
// P2 for incidence-check: equal classes clear with that class; unequal classes go to the arbiter's
// class. The item is load-bearing, so an arbiter-decided class never clears (INSUFFICIENT). Two
// CANNOT_DETERMINE seats are INSUFFICIENT with no arbiter (G0's both-CD branch).
export function combineIncidence(c1, c2, cArb) {
  if (c1 === "CANNOT_DETERMINE" && c2 === "CANNOT_DETERMINE") return { final_state: "INSUFFICIENT", class: null, arbiter_called: false };
  if (c1 === c2) return { final_state: "CLEARED", class: c1, arbiter_called: false };
  if (cArb === undefined) return { final_state: "INSUFFICIENT", class: null, arbiter_called: false, note: "unequal, no arbiter result" };
  return { final_state: "INSUFFICIENT", class: cArb === "CANNOT_DETERMINE" ? null : cArb, arbiter_called: true };
}
// papers: [{final_state, class, design}] -> ELEVATED | NOT_ELEVATED | MIXED (over CLEARED papers only).
export function aggregateDrug(papers) {
  const c = papers.filter((p) => p.final_state === "CLEARED");
  const n = (designs, cls) => c.filter((p) => designs.includes(p.design) && p.class === cls).length;
  const higherMetaPooled = n(["META_ANALYSIS", "POOLED_RCTS"], "HIGHER"), higherRct = n(["RCT"], "HIGHER");
  const notHigherMeta = n(["META_ANALYSIS"], "NOT_HIGHER"), notHigherRct = n(["RCT"], "NOT_HIGHER");
  const anyHigher = c.some((p) => p.class === "HIGHER");
  if ((higherMetaPooled >= 1 || higherRct >= 2) && notHigherMeta === 0) return "ELEVATED";
  if ((notHigherMeta >= 1 || notHigherRct >= 2) && !anyHigher) return "NOT_ELEVATED";
  return "MIXED";
}

// ---------------- served check (P1) ----------------
// Sol / Sol Pro only: servedProvider OpenAI, served model the registered id (or its dated version),
// and usage.cost within 5% of prompt x in + completion x out per Mtok. A shortfall wholly explained
// by provider-cached prompt tokens (at most cached x in) is the same price class, not flex/fast
// (brief correction C4). Anything else voids the call and stops the run: BLOCKED (routing).
const reEsc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
export function servedCheck(res, cfg) {
  if (!cfg.sol) return { ok: true, checked: false };
  const u = res?.usage || {};
  const pin = u.prompt_tokens ?? 0, pout = u.completion_tokens ?? 0;
  const cached = u.prompt_tokens_details?.cached_tokens ?? 0;
  const expected = (pin * cfg.priceIn + pout * cfg.priceOut) / 1e6;
  const cost = typeof u.cost === "number" ? u.cost : null;
  const providerOk = res?.servedProvider === "OpenAI";
  const modelOk = res?.servedModel === cfg.model || new RegExp(`^${reEsc(cfg.model)}-\\d{8}$`).test(String(res?.servedModel ?? ""));
  let costOk = false;
  if (cost != null && cfg.priceCacheRead != null && cfg.priceCacheWrite != null) {
    // seatcal amendment 1 (registry/seatcal-amendment-1.json): cache reads and writes priced, 5% band
    const W = u.prompt_tokens_details?.cache_write_tokens ?? 0;
    const priced = (Math.max(0, pin - cached - W) * cfg.priceIn + cached * cfg.priceCacheRead + W * cfg.priceCacheWrite + pout * cfg.priceOut) / 1e6;
    costOk = priced > 0 && Math.abs(cost - priced) <= 0.05 * priced;
    return { ok: providerOk && modelOk && costOk, checked: true, providerOk, modelOk, costOk, cost, expected: priced, cached, cache_write: W, rule: "amendment-1" };
  }
  if (cost != null) {
    if (Math.abs(cost - expected) <= 0.05 * expected) costOk = true;
    else if (cached > 0 && cost <= expected * 1.05 && cost >= expected - (cached * cfg.priceIn) / 1e6 - 0.05 * expected) costOk = true;
  }
  return { ok: providerOk && modelOk && costOk, checked: true, providerOk, modelOk, costOk, cost, expected, cached };
}

// ---------------- seat ledger (P1, box A2) ----------------
// MM/runs/P0/ledger.json, priced at seats-v1.json rates; phases "seatcal:<model>" and "tasks".
// Before every call: spent + reserved + this call's worst case <= the phase cap, else wait for
// in-flight calls; with none in flight the cap is reached (the caller stops).
export const LEDGER_FILE = path.join(RUNS, "ledger.json");
export class SeatLedger {
  constructor(file = LEDGER_FILE) {
    this.file = file;
    this.data = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8"))
      : { schema: "mechmap/seat-ledger/v1", priced_at: "registry/seats-v1.json rates", phases: {} };
    this.reserved = {};
  }
  phase(name) { return (this.data.phases[name] ??= { calls: 0, inputTokens: 0, outputTokens: 0, costUsd: 0, by_seat: {}, void_calls: 0, openrouter_cost_usd: 0 }); }
  spent(name) { return this.phase(name).costUsd; }
  static worstCase(cfg, prompt) {
    const inTok = Math.max(1000, Math.ceil(String(prompt).length / 3));
    return (inTok * cfg.priceIn + cfg.maxTokens * cfg.priceOut) / 1e6;
  }
  canReserve(name, cap, amount) { return this.spent(name) + (this.reserved[name] ?? 0) + amount <= cap + 1e-12; }
  reserve(name, amount) { this.reserved[name] = (this.reserved[name] ?? 0) + amount; }
  release(name, amount) { this.reserved[name] = Math.max(0, (this.reserved[name] ?? 0) - amount); }
  inFlight(name) { return (this.reserved[name] ?? 0) > 1e-12; }
  add(name, cfg, usage, { isVoid = false } = {}) {
    const inTok = usage?.prompt_tokens ?? 0, outTok = usage?.completion_tokens ?? 0;
    const cost = (inTok * cfg.priceIn + outTok * cfg.priceOut) / 1e6;
    const p = this.phase(name);
    p.calls += 1; p.inputTokens += inTok; p.outputTokens += outTok; p.costUsd += cost;
    if (typeof usage?.cost === "number") p.openrouter_cost_usd += usage.cost;
    if (isVoid) p.void_calls += 1;
    const s = (p.by_seat[`${cfg.seat}:${cfg.model}`] ??= { calls: 0, inputTokens: 0, outputTokens: 0, costUsd: 0 });
    s.calls += 1; s.inputTokens += inTok; s.outputTokens += outTok; s.costUsd += cost;
    return cost;
  }
  save() {
    fs.mkdirSync(path.dirname(this.file), { recursive: true });
    const round = (o) => JSON.parse(JSON.stringify(o, (k, v) => (typeof v === "number" && !Number.isInteger(v) ? Math.round(v * 1e6) / 1e6 : v)));
    fs.writeFileSync(this.file, JSON.stringify(round(this.data), null, 2) + "\n");
  }
}
