// selftest.mjs -- offline self-test of the Mechanism Map P0 panel tools (HANDOFF-2026-10-04 T1 s3), stub router,
// no network, writes only to a temp dir. Covers: the P2 mapping and every combine() branch (abstentions,
// load-bearing); P3 quotes, abstentions and retries; the P10 classes and drug aggregate; the incidence
// combination; the served check passing and failing; the cap check; that a Sol / Sol Pro call carries
// reasoning, provider, seed and maxTokens and no temperature, and that J1 / J2 / Astra calls carry
// temperature 0 and nothing else; effort and routing stops; stop-at-first-cleared groups.
//   node discovery/mechmap/tools/panel/selftest.mjs   -> "selftest PASS"
import fs from "node:fs";
import os from "node:os";
import crypto from "node:crypto";
import path from "node:path";
import { combine, fillTemplate, shuffle, mulberry32, fileSha256, ROUTER_MJS } from "./lib.mjs";
import {
  loadSeats, seatConfig, chatOptions, TASKS, mapVerdict, quoteValid, sanitizeSeat, incidenceClass, combineIncidence,
  aggregateDrug, servedCheck, SeatLedger, seatcalCap, A2, readPrompt, buildPrompt, buildArbiterPrompt, buildSeatcalPrompt, judgeJson,
} from "./v2lib.mjs";
import { callSeat, judgeSeat, runItem, runQueue, StopRun } from "./panel-v2.mjs";
import { buildCalibration, loadInputs } from "./make-tf-calibration.mjs";

const { parseJsonLoose } = await import(ROUTER_MJS);
let fails = 0, passes = 0;
const ok = (cond, label) => { if (cond) passes++; else { fails++; console.log("FAIL:", label); } };
const eq = (a, b, label) => ok(JSON.stringify(a) === JSON.stringify(b), `${label}: got ${JSON.stringify(a)} want ${JSON.stringify(b)}`);
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "mm-panel-selftest-"));
const seats = loadSeats();

// ---------- P2 mapping ----------
eq(mapVerdict("fact-check", "REPORTS"), "SUPPORTED", "fact-check REPORTS");
eq(mapVerdict("fact-check", "DOES_NOT_REPORT"), "NOT_SUPPORTED", "fact-check DOES_NOT_REPORT");
eq(mapVerdict("fact-check", "CANNOT_DETERMINE"), "CANNOT_DETERMINE", "fact-check CD");
eq(mapVerdict("occupancy", "REPORTS"), "SUPPORTED", "occupancy REPORTS");
eq(mapVerdict("occupancy", "NOT_REPORTED"), "NOT_SUPPORTED", "occupancy NOT_REPORTED");
eq(mapVerdict("construct-source", "ESTABLISHES"), "SUPPORTED", "construct ESTABLISHES");
eq(mapVerdict("construct-source", "DOES_NOT"), "NOT_SUPPORTED", "construct DOES_NOT");
eq(mapVerdict("mapping-review", "DEFENSIBLE"), "SUPPORTED", "mapping DEFENSIBLE");
eq(mapVerdict("mapping-review", "NOT_DEFENSIBLE"), "NOT_SUPPORTED", "mapping NOT_DEFENSIBLE");
eq(mapVerdict("seatcal", "FAITHFUL"), "SUPPORTED", "seatcal FAITHFUL");
eq([TASKS["fact-check"].loadBearing, TASKS["incidence-check"].loadBearing, TASKS["mapping-review"].loadBearing, TASKS["construct-source"].loadBearing, TASKS.occupancy.loadBearing],
  [true, true, true, false, false], "load-bearing tasks (P2)");

// ---------- combine(), every branch ----------
const S = { verdict: "SUPPORTED" }, N = { verdict: "NOT_SUPPORTED" }, C = { verdict: "CANNOT_DETERMINE" };
eq(combine(S, S, null, true), { final_state: "CLEARED", arbiter_called: false }, "both supported");
eq(combine(N, N, null, false), { final_state: "REJECTED", arbiter_called: false }, "both not supported");
eq(combine(N, C, null, false), { final_state: "REJECTED", arbiter_called: false }, "not supported + abstention");
eq(combine(C, C, null, false), { final_state: "INSUFFICIENT", arbiter_called: false }, "both CD (e.g. two abstentions)");
eq(combine(S, C, null, false).final_state, "INSUFFICIENT", "split without arbiter (defensive)");
eq(combine(S, C, S, false), { final_state: "CLEARED", arbiter_called: true }, "split (J2 abstained), arbiter clears, not load-bearing");
eq(combine(S, N, N, false), { final_state: "REJECTED", arbiter_called: true }, "split, arbiter rejects, not load-bearing");
eq(combine(N, S, C, false), { final_state: "INSUFFICIENT", arbiter_called: true }, "split, arbiter CD, not load-bearing");
eq(combine(S, C, S, true), { final_state: "INSUFFICIENT", arbiter_called: true }, "load-bearing: arbiter can never clear");
eq(combine(S, N, N, true), { final_state: "REJECTED", arbiter_called: true }, "load-bearing: arbiter rejects");
eq(combine(S, N, C, true), { final_state: "REJECTED", arbiter_called: true }, "load-bearing: arbiter CD");

// ---------- P3 quotes ----------
const item = { item_id: "T-1", task: "fact-check", title: "Akathisia   after drug X.", abstract: "We saw  akathisia\nin 3 of 10 patients. It resolved." };
ok(quoteValid("", item), "empty quote counts");
ok(quoteValid("We saw akathisia in 3 of 10 patients.", item), "whitespace-collapsed quote counts");
ok(quoteValid("Akathisia after drug X.", item), "title quote counts");
ok(!quoteValid("we saw akathisia in 3 of 10 patients.", item), "case differs: not verbatim");
ok(!quoteValid("We saw akathisia in 4 of 10 patients.", item), "altered quote rejected");
ok(!quoteValid("drug X. We saw akathisia", item), "quote across title and abstract rejected");
let s = sanitizeSeat("fact-check", { verdict: "REPORTS", basis: "RCT", quote: "not in the text at all" }, item);
eq([s.verdict, s.quote_invalid, s.raw], ["CANNOT_DETERMINE", true, "REPORTS"], "invalid quote -> CANNOT_DETERMINE");
s = sanitizeSeat("fact-check", { verdict: "REPORTS", basis: "RCT", quote: "" }, item);
eq([s.verdict, s.basis], ["SUPPORTED", "RCT"], "empty quote keeps the verdict");
s = sanitizeSeat("fact-check", { verdict: "MAYBE" }, item);
eq([s.verdict, s.unparseable], ["CANNOT_DETERMINE", true], "unknown verdict -> unparseable");
s = sanitizeSeat("mapping-review", { verdict: "DEFENSIBLE", problem: "NONE", quote: "anything" }, { item_id: "M", task: "mapping-review" });
eq(s.verdict, "SUPPORTED", "mapping-review has no quote rule");
s = sanitizeSeat("incidence-check", { reported: true, drug_rate_percent: 20, placebo_rate_percent: 5, significance: "NOT_TESTED_OR_NOT_STATED", design: "RCT", quote: "made up" }, item);
eq(incidenceClass(s), "CANNOT_DETERMINE", "incidence invalid quote -> CD class");
s = sanitizeSeat("incidence-check", { reported: "yes" }, item);
eq(s.unparseable, true, "incidence reported must be boolean");

// ---------- P10 classes ----------
const inc = (o) => incidenceClass({ verdict: "ANSWERED", unparseable: false, reported: true, significance: "NOT_TESTED_OR_NOT_STATED", drug_rate_percent: null, placebo_rate_percent: null, ...o });
eq(inc({ reported: false }), "NOT_REPORTED", "P10 not reported");
eq(inc({ significance: "SIGNIFICANTLY_HIGHER_WITH_DRUG" }), "HIGHER", "P10 significant");
eq(inc({ drug_rate_percent: 10, placebo_rate_percent: 5 }), "HIGHER", "P10 2x and 5 points");
eq(inc({ drug_rate_percent: 9, placebo_rate_percent: 5 }), "INDETERMINATE", "P10 under 2x");
eq(inc({ drug_rate_percent: 6, placebo_rate_percent: 2 }), "INDETERMINATE", "P10 3x but 4 points");
eq(inc({ drug_rate_percent: 5, placebo_rate_percent: 0 }), "HIGHER", "P10 5 vs 0");
eq(inc({ significance: "NOT_SIGNIFICANT", drug_rate_percent: 30, placebo_rate_percent: 5 }), "NOT_HIGHER", "P10 not significant");
eq(inc({ drug_rate_percent: 7, placebo_rate_percent: 5 }), "NOT_HIGHER", "P10 within 2 points");
eq(inc({ drug_rate_percent: 7.5, placebo_rate_percent: 5 }), "INDETERMINATE", "P10 2.5 points");
eq(inc({ drug_rate_percent: 10 }), "INDETERMINATE", "P10 one rate missing");
eq(combineIncidence("HIGHER", "HIGHER"), { final_state: "CLEARED", class: "HIGHER", arbiter_called: false }, "incidence equal classes clear");
eq(combineIncidence("HIGHER", "NOT_HIGHER", "HIGHER"), { final_state: "INSUFFICIENT", class: "HIGHER", arbiter_called: true }, "incidence unequal -> arbiter class, never cleared");
eq(combineIncidence("CANNOT_DETERMINE", "CANNOT_DETERMINE"), { final_state: "INSUFFICIENT", class: null, arbiter_called: false }, "incidence both CD");
eq(combineIncidence("NOT_REPORTED", "CANNOT_DETERMINE", "CANNOT_DETERMINE"), { final_state: "INSUFFICIENT", class: null, arbiter_called: true }, "incidence abstention -> arbiter CD");
const P = (design, cls, st = "CLEARED") => ({ final_state: st, class: cls, design });
eq(aggregateDrug([P("META_ANALYSIS", "HIGHER")]), "ELEVATED", "agg: one MA higher");
eq(aggregateDrug([P("POOLED_RCTS", "HIGHER")]), "ELEVATED", "agg: pooled higher");
eq(aggregateDrug([P("RCT", "HIGHER"), P("RCT", "HIGHER")]), "ELEVATED", "agg: two RCTs higher");
eq(aggregateDrug([P("RCT", "HIGHER")]), "MIXED", "agg: one RCT higher only");
eq(aggregateDrug([P("META_ANALYSIS", "HIGHER"), P("META_ANALYSIS", "NOT_HIGHER")]), "MIXED", "agg: MA higher + MA not higher");
eq(aggregateDrug([P("META_ANALYSIS", "NOT_HIGHER")]), "NOT_ELEVATED", "agg: MA not higher");
eq(aggregateDrug([P("RCT", "NOT_HIGHER"), P("RCT", "NOT_HIGHER"), P("OTHER", "INDETERMINATE")]), "NOT_ELEVATED", "agg: two RCTs not higher");
eq(aggregateDrug([P("RCT", "NOT_HIGHER"), P("RCT", "NOT_HIGHER"), P("OTHER", "HIGHER")]), "MIXED", "agg: any higher blocks NOT_ELEVATED");
eq(aggregateDrug([P("META_ANALYSIS", "HIGHER", "INSUFFICIENT"), P("RCT", "NOT_HIGHER"), P("RCT", "NOT_HIGHER")]), "NOT_ELEVATED", "agg: only CLEARED papers count");
eq(aggregateDrug([P("DISAGREE", "HIGHER")]), "MIXED", "agg: DISAGREE design counts as neither");
eq(aggregateDrug([]), "MIXED", "agg: no papers");

// ---------- seat configs and call options (P1) ----------
const j1 = seatConfig(seats, "j1"), j2 = seatConfig(seats, "j2");
const sol = seatConfig(seats, "arbiter", { candidate: "openai/gpt-6.1-sol" }), solPro = seatConfig(seats, "arbiter", { candidate: "openai/gpt-6.1-sol-pro" });
const astra = seatConfig(seats, "arbiter", { candidate: "openai/gpt-6-astra" });
const oSol = chatOptions(sol, "p");
eq([oSol.tier, oSol.maxTokens, oSol.reasoning, oSol.provider, oSol.seed, oSol.usageInclude, "temperature" in oSol],
  ["frontier", 64000, { effort: "max" }, { only: ["openai"], allow_fallbacks: false, require_parameters: true }, 20261007, true, false], "Sol call options");
const oPro = chatOptions(solPro, "p");
eq([oPro.maxTokens, oPro.reasoning?.effort, !!oPro.provider, oPro.seed, oPro.usageInclude, "temperature" in oPro], [64000, "max", true, 20261007, true, false], "Sol Pro call options");
const oA = chatOptions(astra, "p");
eq([oA.tier, oA.maxTokens, oA.temperature, "reasoning" in oA, "provider" in oA, "seed" in oA, "usageInclude" in oA], ["frontier", 4096, 0, false, false, false, false], "Astra call as G0 makes it");
eq([chatOptions(j1, "p").tier, chatOptions(j1, "p").temperature, chatOptions(j1, "p").maxTokens, "reasoning" in chatOptions(j1, "p")], ["cheap", 0, 16384, false], "J1 call options");
eq([chatOptions(j2, "p").tier, chatOptions(j2, "p").temperature, chatOptions(j2, "p").maxTokens], ["mid", 0, 4096], "J2 call options");
eq([seatcalCap(seats, "openai/gpt-6.1-sol"), seatcalCap(seats, "openai/gpt-6.1-sol-pro"), A2.tasks], [15, 20, 35], "A2 caps");
let threw = false; try { seatConfig({ ...seats, seats: { ...seats.seats, arbiter: null } }, "arbiter"); } catch { threw = true; }
ok(threw, "task panels refuse an unregistered arbiter");

// ---------- served check ----------
const usage = (pin, pout, cost, cached = 0) => ({ prompt_tokens: pin, completion_tokens: pout, cost, prompt_tokens_details: { cached_tokens: cached } });
const exp = (pin, pout) => (pin * 2 + pout * 10) / 1e6;
eq(servedCheck({ servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol-20260929", usage: usage(1000, 5000, exp(1000, 5000)) }, sol).ok, true, "served check passes");
eq(servedCheck({ servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol", usage: usage(1000, 5000, exp(1000, 5000) * 1.04) }, sol).ok, true, "served check within 5%");
eq(servedCheck({ servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol", usage: usage(1000, 5000, exp(1000, 5000) / 2) }, sol).ok, false, "flex price fails");
eq(servedCheck({ servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol", usage: usage(1000, 5000, exp(1000, 5000) * 2) }, sol).ok, false, "fast price fails");
eq(servedCheck({ servedProvider: "Azure", servedModel: "openai/gpt-6.1-sol", usage: usage(1000, 5000, exp(1000, 5000)) }, sol).ok, false, "other provider fails");
eq(servedCheck({ servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol-pro-20260929", usage: usage(1000, 5000, exp(1000, 5000)) }, sol).ok, false, "Sol Pro served for Sol fails");
eq(servedCheck({ servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol", usage: { prompt_tokens: 1000, completion_tokens: 5000 } }, sol).ok, false, "missing usage.cost fails");
eq(servedCheck({ servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol", usage: usage(20000, 300, exp(20000, 300) - 18000 * 1.8 / 1e6, 18000) }, sol).ok, true, "cached prompt discount is the same price class (C4)");
eq(servedCheck({ servedProvider: "Anything", usage: {} }, j2).checked, false, "J2 is not served-checked");
// a seat registered with cache prices (seats.arbiter after the amendment-2 gate) uses the cache-priced check
const solCache = { ...sol, priceCacheRead: 0.1, priceCacheWrite: 2.5 };
const UW = (P, O, R, W, cost) => ({ prompt_tokens: P, completion_tokens: O, cost, prompt_tokens_details: { cached_tokens: R, cache_write_tokens: W } });
eq(servedCheck({ servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol", usage: UW(1361, 856, 0, 1358, 0.011961) }, solCache).ok, true, "cache-priced seat: cache-write call passes");
eq(servedCheck({ servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol", usage: UW(946, 436, 0, 0, 0.006252 / 2) }, solCache).ok, false, "cache-priced seat: flex price fails");
if (seats.seats.arbiter?.price_usd_per_mtok?.cache_write != null) {
  const reg = seatConfig(seats, "arbiter");
  eq([reg.priceCacheRead, reg.priceCacheWrite, reg.sol], [0.1, 2.5, true], "registered arbiter carries the amendment-1 cache prices");
}

// ---------- stub router ----------
function stub(script) {
  const calls = [];
  const chat = async (opts) => {
    calls.push(opts);
    const r = typeof script === "function" ? script(opts, calls.length) : script[Math.min(calls.length - 1, script.length - 1)];
    if (r instanceof Error) throw r;
    return { model: "stub", finishReason: "stop", usage: { prompt_tokens: 100, completion_tokens: 50 }, servedProvider: null, servedModel: null, ...r };
  };
  return { chat, calls };
}
const ctxFor = (over) => ({ seats, parseJsonLoose, ledger: new SeatLedger(path.join(tmp, `ledger-${Math.random()}.json`)), rawBase: path.join(tmp, "raw"),
  phase: "tasks", cap: 35, noSignal: true, waitMs: 5, ...over });
const msg = (o) => ({ message: { content: JSON.stringify(o) } });
const solOk = (o, pin = 1000, pout = 2000) => ({ ...msg(o), servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol-20260929", usage: usage(pin, pout, exp(pin, pout)) });

// P3: content_filter is an abstention, never retried
let st = stub([{ message: { content: "" }, finishReason: "content_filter", usage: null }]);
let ctx = ctxFor({ chat: st.chat, task: "fact-check", cfgs: { j1, j2, arbiter: astra } });
let r = await judgeSeat(ctx, "j2", item, "prompt");
eq([r.s.verdict, r.meta.filtered, st.calls.length], ["CANNOT_DETERMINE", true, 1], "content_filter: abstention, no retry");
// P3: parse failure -> one retry
st = stub([{ message: { content: "not json" } }, msg({ verdict: "REPORTS", basis: "RCT", quote: "" })]);
ctx = ctxFor({ chat: st.chat, task: "fact-check", cfgs: { j1, j2, arbiter: astra } });
r = await judgeSeat(ctx, "j1", item, "prompt");
eq([r.s.verdict, r.meta.attempts, st.calls.length], ["SUPPORTED", 2, 2], "parse failure retried once");
st = stub([{ message: { content: "x" } }, { message: { content: "y" } }, msg({ verdict: "REPORTS" })]);
ctx = ctxFor({ chat: st.chat, task: "fact-check", cfgs: { j1, j2, arbiter: astra } });
r = await judgeSeat(ctx, "j1", item, "prompt");
eq([r.s.verdict, st.calls.length], ["CANNOT_DETERMINE", 2], "second failure -> CANNOT_DETERMINE, no third call");
// P3: finish_reason length -> one retry; transport failure -> one retry
st = stub([{ ...msg({ verdict: "REPORTS", quote: "" }), finishReason: "length" }, { ...msg({ verdict: "DOES_NOT_REPORT", quote: "" }) }]);
ctx = ctxFor({ chat: st.chat, task: "fact-check", cfgs: { j1, j2, arbiter: astra } });
r = await judgeSeat(ctx, "j1", item, "prompt");
eq([r.s.verdict, st.calls.length], ["NOT_SUPPORTED", 2], "length retried once");
st = stub([new Error("fetch failed"), { message: { content: "" }, usage: null }]);
ctx = ctxFor({ chat: st.chat, task: "fact-check", cfgs: { j1, j2, arbiter: astra } });
r = await judgeSeat(ctx, "j1", item, "prompt");
eq([r.s.verdict, r.s.unparseable, st.calls.length], ["CANNOT_DETERMINE", true, 2], "transport then empty -> CD after one retry");

// Sol call through callSeat: options as P1, served check, ledger at seat prices
st = stub(() => solOk({ verdict: "FAITHFUL", problem: "NONE", quote: "" }, 1000, 3000));
ctx = ctxFor({ chat: st.chat, task: "seatcal", mode: "seatcal", phase: "seatcal:openai/gpt-6.1-sol", cap: 15, cfgs: { arbiter: sol } });
const calItem = { item_id: "X-1", task: "seatcal", set: "POS", type: null, pmid: "1", title: item.title, abstract: item.abstract,
  slots: { EDGE: "a —CAUSES→ b", POLARITY: "SUPPORTS", PERTURBATION: "DRUG_GIVEN", SPECIES: "HUMAN", FORM: "ACUTE" } };
ctx.tpl = readPrompt(TASKS.seatcal.prompt);
r = await runItem(ctx, calItem);
const c0 = st.calls[0];
eq([r.final_state, c0.maxTokens, c0.reasoning?.effort, c0.seed, c0.usageInclude, "temperature" in c0, c0.tier], ["FAITHFUL", 64000, "max", 20261007, true, false, "frontier"], "seatcal Sol call");
ok(c0.messages[0].content.includes('JUDGE 1: {"verdict": "CANNOT_DETERMINE", "problem": "OTHER", "quote": ""}') && !/\{\{/.test(c0.messages[0].content), "seatcal judge slots from the seats-v1.json stub");
eq(Math.round(ctx.ledger.spent("seatcal:openai/gpt-6.1-sol") * 1e6), Math.round(exp(1000, 3000) * 1e6), "seat ledger priced at seats-v1.json rates");
// served check failure stops the run (call void)
st = stub(() => ({ ...solOk({ verdict: "FAITHFUL", quote: "" }), servedProvider: "Azure" }));
ctx = ctxFor({ chat: st.chat, task: "seatcal", mode: "seatcal", phase: "seatcal:openai/gpt-6.1-sol", cap: 15, cfgs: { arbiter: sol }, tpl: readPrompt(TASKS.seatcal.prompt) });
let code = null; try { await runItem(ctx, calItem); } catch (e) { code = e instanceof StopRun ? e.code : "OTHER"; }
eq([code, ctx.ledger.phase("seatcal:openai/gpt-6.1-sol").void_calls], ["BLOCKED_ROUTING", 1], "served check failure -> BLOCKED (routing), void call logged");
// effort probe: HTTP 400 naming the effort -> BLOCKED (effort), no substitution
st = stub(() => new Error('OpenRouter 400 [openai/gpt-6.1-sol]: {"error":{"message":"Unsupported value for reasoning.effort: max"}}'));
ctx = ctxFor({ chat: st.chat, task: "seatcal", mode: "seatcal", phase: "seatcal:openai/gpt-6.1-sol", cap: 15, cfgs: { arbiter: sol }, tpl: readPrompt(TASKS.seatcal.prompt) });
code = null; try { await runItem(ctx, calItem); } catch (e) { code = e.code; }
eq([code, st.calls.length], ["BLOCKED_EFFORT", 1], "effort 400 -> BLOCKED (effort), one call");

// cap check: the next call's worst case must fit; otherwise CAP_REACHED, no call made
st = stub(() => solOk({ verdict: "FAITHFUL", quote: "" }));
ctx = ctxFor({ chat: st.chat, task: "seatcal", mode: "seatcal", phase: "seatcal:openai/gpt-6.1-sol", cap: 0.5, cfgs: { arbiter: sol }, tpl: readPrompt(TASKS.seatcal.prompt) });
code = null; try { await runItem(ctx, calItem); } catch (e) { code = e.code; }
eq([code, st.calls.length], ["CAP_REACHED", 0], "cap: worst case 0.64 > cap 0.5 -> stop before the call");
const L = new SeatLedger(path.join(tmp, "cap.json"));
ok(L.canReserve("tasks", 1, 0.6) && (L.reserve("tasks", 0.6), !L.canReserve("tasks", 1, 0.6)) && L.inFlight("tasks"), "reservations count toward the cap");
L.release("tasks", 0.6); L.add("tasks", j2, { prompt_tokens: 1e6, completion_tokens: 0 });
eq([L.spent("tasks"), L.canReserve("tasks", 4.5, 0.6), L.canReserve("tasks", 4.5, 0.4)], [4, false, true], "spent + worst case <= cap");

// panel item: J1 + J2 agree -> CLEARED, no arbiter; J2 filtered -> arbiter called with ABSTAINED; load-bearing
const fItem = { item_id: "AN-1", task: "fact-check", group: "CF-1", order: 1, pmid: "9", title: item.title, abstract: item.abstract, slots: { FINDING: "x reduced akathisia" } };
const ftpl = readPrompt(TASKS["fact-check"].prompt), addendum = readPrompt("arbiter-addendum-v1.txt");
st = stub((o) => msg({ verdict: "REPORTS", basis: "RCT", quote: "We saw akathisia in 3 of 10 patients." }));
ctx = ctxFor({ chat: st.chat, task: "fact-check", mode: "panel", cfgs: { j1, j2, arbiter: astra }, tpl: ftpl, addendum });
r = await runItem(ctx, fItem);
eq([r.final_state, r.arbiter_called, r.basis, st.calls.length, typeof r.quote_sha256], ["CLEARED", false, "RCT", 2, "string"], "fact-check cleared by both judges");
st = stub((o) => (o.tier === "mid" ? { message: { content: "" }, finishReason: "content_filter", usage: null } : msg({ verdict: "REPORTS", basis: "RCT", quote: "" })));
ctx = ctxFor({ chat: st.chat, task: "fact-check", mode: "panel", cfgs: { j1, j2, arbiter: astra }, tpl: ftpl, addendum });
r = await runItem(ctx, fItem);
const arbCall = st.calls.find((c) => c.tier === "frontier");
eq([r.final_state, r.arbiter_called, r.j2.filtered, st.calls.length], ["INSUFFICIENT", true, true, 3], "load-bearing: J2 abstains, arbiter supports -> INSUFFICIENT");
ok(arbCall && arbCall.messages[0].content.includes("JUDGE 2: ABSTAINED") && arbCall.messages[0].content.includes("FINDING TO CHECK: x reduced akathisia"), "arbiter prompt = task prompt + addendum, J2 ABSTAINED");
eq([arbCall.temperature, arbCall.maxTokens, "reasoning" in arbCall], [0, 4096, false], "Astra arbiter call as G0");
// non-load-bearing occupancy: arbiter (Sol) clears a split
const oItem = { item_id: "OC-1", task: "occupancy", group: "CHEMBL1", order: 1, pmid: "7", title: item.title, abstract: item.abstract, slots: { DRUG: "x" } };
st = stub((o) => (o.tier === "frontier" ? solOk({ verdict: "REPORTS", targets: ["D2"], quote: "" })
  : o.tier === "cheap" ? msg({ verdict: "REPORTS", targets: ["D2 receptor"], quote: "" }) : msg({ verdict: "NOT_REPORTED", targets: [], quote: "" })));
ctx = ctxFor({ chat: st.chat, task: "occupancy", mode: "panel", cfgs: { j1, j2, arbiter: sol }, tpl: readPrompt(TASKS.occupancy.prompt), addendum });
r = await runItem(ctx, oItem);
const sc = st.calls.find((c) => c.tier === "frontier");
eq([r.final_state, r.arbiter_called, r.targets, "temperature" in sc, sc.reasoning?.effort, sc.maxTokens], ["CLEARED", true, ["D2"], false, "max", 64000], "occupancy: Sol arbiter clears a split; no temperature");
// incidence: equal classes clear; unequal -> arbiter class, INSUFFICIENT
const iItem = { item_id: "IN-1", task: "incidence-check", group: "CHEMBL2", order: 1, pmid: "8", title: item.title, abstract: item.abstract, slots: { DRUG: "x" } };
st = stub(() => msg({ reported: true, drug_rate_percent: 30, placebo_rate_percent: 3, significance: "NOT_TESTED_OR_NOT_STATED", design: "RCT", quote: "" }));
ctx = ctxFor({ chat: st.chat, task: "incidence-check", mode: "panel", cfgs: { j1, j2, arbiter: astra }, tpl: readPrompt(TASKS["incidence-check"].prompt), addendum });
r = await runItem(ctx, iItem);
eq([r.final_state, r.class, r.design, st.calls.length], ["CLEARED", "HIGHER", "RCT", 2], "incidence equal classes");
ok(st.calls[0].messages[0].content.includes("between x and placebo"), "incidence prompt fills every DRUG slot");
st = stub((o) => (o.tier === "cheap" ? msg({ reported: true, drug_rate_percent: 30, placebo_rate_percent: 3, significance: "NOT_TESTED_OR_NOT_STATED", design: "RCT", quote: "" })
  : o.tier === "mid" ? msg({ reported: false, drug_rate_percent: null, placebo_rate_percent: null, significance: "NOT_TESTED_OR_NOT_STATED", design: null, quote: "" })
    : msg({ reported: true, drug_rate_percent: 30, placebo_rate_percent: 3, significance: "SIGNIFICANTLY_HIGHER_WITH_DRUG", design: "RCT", quote: "" })));
ctx = ctxFor({ chat: st.chat, task: "incidence-check", mode: "panel", cfgs: { j1, j2, arbiter: astra }, tpl: readPrompt(TASKS["incidence-check"].prompt), addendum });
r = await runItem(ctx, iItem);
eq([r.final_state, r.class, r.arbiter_called, r.quote_sha256], ["INSUFFICIENT", "HIGHER", true, null], "incidence unequal -> arbiter class, not cleared");

// stop at first CLEARED within a group; groups resume from disk
const groupItems = [1, 2, 3].map((k) => ({ ...fItem, item_id: `AN-g${k}`, order: k }));
st = stub((o) => msg({ verdict: o.messages[0].content.includes("SECOND") ? "REPORTS" : "DOES_NOT_REPORT", basis: "OTHER", quote: "" }));
groupItems[1].title = "SECOND paper";
ctx = ctxFor({ chat: st.chat, task: "fact-check", mode: "panel", cfgs: { j1, j2, arbiter: astra }, tpl: ftpl, addendum, outPath: path.join(tmp, "g", "verdicts.jsonl") });
let done = await runQueue(ctx, groupItems, { concurrency: 2, stopAtFirstCleared: true });
eq([done.size, done.get("AN-g2").final_state, done.has("AN-g3"), st.calls.length], [2, "CLEARED", false, 4], "stop at the first CLEARED");
st = stub(() => { throw new Error("must not be called"); });
ctx.chat = st.chat;
done = await runQueue(ctx, groupItems, { concurrency: 2, stopAtFirstCleared: true });
eq([done.size, st.calls.length], [2, 0], "resume: finished groups make no call");

// prompts: every registered prompt fills completely
const fill = (task, slots) => buildPrompt(task, { item_id: "Z", task, title: "t", abstract: "a", slots }, readPrompt(TASKS[task].prompt));
ok(!/\{\{/.test(fill("construct-source", { CONSTRUCT_NAME: "n", CONSTRUCT_DEFINITION: "d" })), "construct-source fills");
ok(!/\{\{/.test(fill("mapping-review", { FEATURE_DEFINITION: "f", CONSTRUCT_NAME: "n", CONSTRUCT_DEFINITION: "d" })), "mapping-review fills");
threw = false; try { fill("fact-check", {}); } catch { threw = true; }
ok(threw, "an unfilled slot throws");

// determinism and the calibration builder (offline inputs)
eq(shuffle([1, 2, 3, 4, 5], 7), shuffle([1, 2, 3, 4, 5], 7), "seeded shuffle is deterministic");
ok(mulberry32(1)() !== mulberry32(2)(), "seeds differ");
const cal = buildCalibration(loadInputs());
eq([cal.counts.POS, cal.counts.NEG, cal.counts.KNOWN, cal.shortfall], [24, 24, 7, {}], "calibration set: 24 POS, 24 NEG (6 per type), 7 KNOWN");
ok(cal.rows.filter((r) => r.set === "NEG").every((r) => r.load_bearing === r.load_bearing && r.corrupted), "NEG rows carry the corrupted fields");
const f = path.join(tmp, "crlf.txt"); fs.writeFileSync(f, "a\r\nbé\n");
eq(fileSha256(f), crypto.createHash("sha256").update(Buffer.from("a\nbé\n", "utf8")).digest("hex"), "file hash is LF-normalised like register.py");

fs.rmSync(tmp, { recursive: true, force: true });
console.log(`${passes} checks passed, ${fails} failed`);
console.log(fails ? `selftest FAIL (${fails})` : "selftest PASS");
process.exit(fails ? 1 : 0);
