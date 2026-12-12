// Offline self-test for the P3b panel layer (discovery/mechmap/HANDOFF-2026-10-06d T1 s2). SYNTHETIC items only (fix
// names, PMIDs 92xxxx); no network: every model call goes to a fake chat. Run with MM_RUN=P3B:
//   MM_RUN=P3B node discovery/mechmap/tools/panel/selftest-p3b.mjs     # -> "selftest PASS"
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { readPrompt, buildPrompt, sanitizeSeat, TASKS, SeatLedger, loadSeats, seatConfig } from "./v2lib.mjs";
import { StopRun } from "./panel-v2.mjs";
import { loadSeats2, seatSConfig, chatOptionsS, servedCheckS, callSeatS, bothJudgesS, enteredDirection, PROVIDER_NAMES } from "./p3blib.mjs";
import { runSpecs, BOX_A3, runBothS, runReadout, runS28, runSOnly } from "./panel-p3b.mjs";

let n = 0;
const fails = [];
const ok = (cond, what) => { n++; if (!cond) { fails.push(what); console.log("FAIL:", what); } };
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "mm-selftest-p3b-"));
const parseJsonLoose = (t) => { try { return JSON.parse(String(t).trim()); } catch { const m = /\{[\s\S]*\}/.exec(String(t)); try { return m ? JSON.parse(m[0]) : null; } catch { return null; } } };

// ---------------- runs and caps (box A3)
const specs = runSpecs();
ok(BOX_A3["seat-gate"] === 4 && BOX_A3["readout-review-v2"] === 3 && BOX_A3.r3b === 15 && BOX_A3["r3b-diagnostic"] === 1,
  "box A3 sub-caps: seat gate 4, readout review v2 3, R3b judging 15 (S and the 28 included), diagnostic 1");
ok(specs["r3-s28"].box === "r3b" && specs["r3b-judging"].box === "r3b" && specs["r3-s28"].sharedPhases[0] === "r3b-judging",
  "the 28 and the R3b judging share one $15 sub-cap");
ok(specs["seat-gate"].mode === "s-only" && specs["readout-review-v2"].mode === "readout" && specs["r3b-diagnostic"].mode === "both-s", "modes per run");

// ---------------- the readout-review-v2 task
const tr = TASKS["readout-review-v2"];
ok(tr && !tr.quote && tr.verdicts.includes("OPPOSITE_DIRECTION") && tr.prompt === "readout-review-v2.txt", "readout-review-v2 is a task");
const itemR = { item_id: "RR2-fix", task: "readout-review-v2", slots: { MEASURE: "fix crawling", CONSTRUCT_NAME: "fix hyperactivity", CONSTRUCT_DEFINITION: "more fix movement" } };
const pR = buildPrompt("readout-review-v2", itemR, readPrompt(tr.prompt));
ok(pR.includes("MEASURE: fix crawling") && pR.includes("CONSTRUCT: fix hyperactivity: more fix movement") && !/\{\{/.test(pR), "readout-review-v2 fills its slots");
const so = sanitizeSeat("readout-review-v2", { verdict: "OPPOSITE_DIRECTION", problem: "NONE" }, itemR);
ok(so.raw === "OPPOSITE_DIRECTION" && !so.unparseable && sanitizeSeat("readout-review-v2", { verdict: "MAYBE" }, itemR).unparseable,
  "readout-review-v2 answers: raw kept, unknown verdicts unparseable");

// ---------------- seat S
const seats = loadSeats(), seats2 = loadSeats2();
const gem = seatSConfig(seats2, "google/gemini-3.8-flash"), ds = seatSConfig(seats2, "deepseek/deepseek-v4-pro-0813");
ok(gem.tier === "expensive" && gem.seed === 20261061 && gem.providerName === PROVIDER_NAMES["google-ai-studio"] && gem.priceCacheRead === 0.075
  && ds.seed === null && ds.providerName === "DeepSeek", "seat S configs from seats-v2.json (seed only where registered)");
let threw = false;
try { seatSConfig({ substitute: { candidates: [{ model: "fixlab/fable-fix", family: "fixlab", provider: { only: ["deepseek"] }, params: {}, listed_prices_usd_per_mtok: {} }] } }, "fixlab/fable-fix"); } catch { threw = true; }
ok(threw, "no seat may be a Fable model");
const oG = chatOptionsS(gem, "p"), oD = chatOptionsS(ds, "p");
ok(oG.seed === 20261061 && !("seed" in oD) && oG.temperature === 0 && oG.reasoning.effort === "medium" && oG.usageInclude && oG.provider.only[0] === "google-ai-studio"
  && oG.maxTokens === 16384, "S call options: provider, temperature 0, seed when registered, reasoning medium, usage");
const res = (o = {}) => ({ servedProvider: "Google AI Studio", servedModel: "google/gemini-3.8-flash", finishReason: "stop",
  usage: { prompt_tokens: 1000, completion_tokens: 200, prompt_tokens_details: { cached_tokens: 0 }, cost: (1000 * 0.75 + 200 * 3.75) / 1e6 }, ...o });
ok(servedCheckS(res(), gem).ok, "served check: provider, model and cost at the listed prices");
ok(!servedCheckS(res({ servedProvider: "Google" }), gem).ok && !servedCheckS(res({ servedModel: "google/gemini-3.8-pro" }), gem).ok,
  "served check: another provider or model fails");
ok(servedCheckS(res({ servedModel: "google/gemini-3.8-flash-20261001" }), gem).ok, "served check: a dated version of the id passes");
ok(!servedCheckS(res({ usage: { prompt_tokens: 1000, completion_tokens: 200, cost: 0.5 * (1000 * 0.75 + 200 * 3.75) / 1e6 } }), gem).ok,
  "served check: a flex-priced call (half the listed rate) fails");
ok(servedCheckS(res({ usage: { prompt_tokens: 1000, completion_tokens: 200, prompt_tokens_details: { cached_tokens: 800 }, cost: (200 * 0.75 + 800 * 0.075 + 200 * 3.75) / 1e6 } }), gem).ok,
  "served check: cache-read tokens priced at cache_read");
ok(servedCheckS(res({ finishReason: "content_filter", usage: { prompt_tokens: 1000, completion_tokens: 0, cost: 0 } }), gem, { filtered: true }).ok,
  "served check: a filtered answer is checked for provider and model only");

// ---------------- the fake panel
const answers = { cheap: [], mid: [], expensive: [] };
const seen = [];
const fakeChat = async (o) => {
  seen.push({ tier: o.tier, prompt: o.messages[0].content, seed: o.seed, provider: o.provider });
  const a = answers[o.tier].shift();
  if (a instanceof Error) throw a;
  const usage = { prompt_tokens: 100, completion_tokens: 10, prompt_tokens_details: { cached_tokens: 0 } };
  const cfg = o.tier === "expensive" ? gem : { priceIn: 0, priceOut: 0 };
  usage.cost = (100 * (cfg.priceIn ?? 0) + 10 * (cfg.priceOut ?? 0)) / 1e6;
  if (a === "FILTER") return { message: { content: "" }, finishReason: "content_filter", usage, servedProvider: "Google AI Studio", servedModel: "google/gemini-3.8-flash" };
  return { message: { content: JSON.stringify(a) }, finishReason: "stop", usage, servedProvider: o.tier === "expensive" ? (a?.__provider ?? "Google AI Studio") : "X",
    servedModel: o.tier === "expensive" ? "google/gemini-3.8-flash" : "x" };
};
const mkctx = (task) => ({ task, tpl: readPrompt(TASKS[task].prompt), ledger: new SeatLedger(path.join(tmp, `ledger-${task}.json`)), phase: "t",
  cap: 10, cfgs: { j1: seatConfig(seats, "j1"), j2: seatConfig(seats, "j2"), s: gem }, chat: fakeChat, parseJsonLoose, rawBase: path.join(tmp, "raw"), noSignal: true });
const item5 = { item_id: "R3B-fix", task: "statement-check-v5", stmt_id: "S-fix", pmid: "920501",
  slots: { TITLE: "Fix title", TEXT: "Fixadol increased fixamine release.", STATEMENT: "FIXADOL —INCREASES_AMOUNT→ fixamine" } };
const SUP = { verdict: "SUPPORTED", problem: "NONE", quote: "increased fixamine release" };
const NS = { verdict: "NOT_SUPPORTED", problem: "WRONG_SIGN", quote: "" };

answers.cheap.push(SUP); answers.mid.push(SUP);
let n0 = seen.length;
let row = await runBothS(mkctx("statement-check-v5"), item5);
ok(row.final_state === "CLEARED" && !row.s_called && !seen.slice(n0).some((x) => x.tier === "expensive"), "J2 answered: S is never called");
answers.cheap.push(SUP); answers.mid.push(NS);
n0 = seen.length;
row = await runBothS(mkctx("statement-check-v5"), item5);
ok(row.final_state === "NOT_CLEARED" && !row.s_called, "J2 NOT_SUPPORTED: NOT_CLEARED, no S");
answers.cheap.push(SUP); answers.mid.push(new Error("OpenRouter 403 [x]: flagged by moderation")); answers.expensive.push(SUP);
n0 = seen.length;
row = await runBothS(mkctx("statement-check-v5"), item5);
const sCall = seen.slice(n0).find((x) => x.tier === "expensive");
ok(row.final_state === "CLEARED" && row.s_called && row.j2.filtered && sCall && sCall.prompt === seen.slice(n0)[0].prompt && sCall.seed === 20261061,
  "J2 filtered: S judges the same prompt; J1 and S SUPPORTED clear");
ok(seen.slice(n0).filter((x) => x.tier === "mid").length === 1, "a filtered J2 call is never retried");
answers.cheap.push(NS); answers.mid.push(new Error("OpenRouter 403 [x]: flagged by moderation")); answers.expensive.push(SUP);
row = await runBothS(mkctx("statement-check-v5"), item5);
ok(row.final_state === "NOT_CLEARED", "J1 not SUPPORTED: S cannot clear alone");
ok(bothJudgesS({ verdict: "SUPPORTED" }, { meta: { filtered: true }, s: {} }, null) === "NOT_CLEARED"
  && bothJudgesS({ verdict: "SUPPORTED" }, { meta: { filtered: false }, s: { verdict: "SUPPORTED" } }, { verdict: "NOT_SUPPORTED" }) === "CLEARED",
  "bothJudgesS: S counts only in J2's filtered place");

// readout review v2: J1 -> J2 -> S
answers.cheap.push({ verdict: "NOT_A_MEASURE", problem: "TOO_BROAD" });
n0 = seen.length;
row = await runReadout(mkctx("readout-review-v2"), itemR);
ok(row.final_state === "NOT_ENTERED" && row.j2 === null && !seen.slice(n0).some((x) => x.tier !== "cheap"), "J1 not a direction: J2 is not called");
answers.cheap.push({ verdict: "OPPOSITE_DIRECTION", problem: "NONE" }); answers.mid.push({ verdict: "OPPOSITE_DIRECTION", problem: "NONE" });
row = await runReadout(mkctx("readout-review-v2"), itemR);
ok(row.final_state === "ENTERED" && row.direction === "OPPOSITE_DIRECTION" && row.s === null, "J1 and J2 agree on a direction: entered");
answers.cheap.push({ verdict: "SAME_DIRECTION", problem: "NONE" }); answers.mid.push({ verdict: "OPPOSITE_DIRECTION", problem: "NONE" });
row = await runReadout(mkctx("readout-review-v2"), itemR);
ok(row.final_state === "NOT_ENTERED" && row.s === null, "J1 and J2 disagree: not entered, no S");
answers.cheap.push({ verdict: "SAME_DIRECTION", problem: "NONE" }); answers.mid.push(new Error("OpenRouter 403 [x]: flagged by moderation")); answers.expensive.push({ verdict: "SAME_DIRECTION", problem: "NONE" });
row = await runReadout(mkctx("readout-review-v2"), itemR);
ok(row.final_state === "ENTERED" && row.direction === "SAME_DIRECTION" && row.s?.raw === "SAME_DIRECTION", "J2 filtered: S in J2's place");
ok(enteredDirection({ raw: "SAME_DIRECTION" }, { meta: { filtered: true }, s: {} }, { raw: "OPPOSITE_DIRECTION" }) === null, "S must give J1's direction");

// the 28 and the seat gate rows
answers.expensive.push(SUP);
row = await runS28(mkctx("statement-check-v5"), { ...item5, j1_recorded: "SUPPORTED" });
ok(row.final_state === "CLEARED" && row.j1_recorded === "SUPPORTED", "the 28: J1's recorded verdict and S's");
answers.expensive.push(SUP);
row = await runS28(mkctx("statement-check-v5"), { ...item5, j1_recorded: "CANNOT_DETERMINE" });
ok(row.final_state === "NOT_CLEARED", "the 28: J1 CANNOT_DETERMINE never clears");
answers.expensive.push("FILTER");
row = await runSOnly(mkctx("statement-check-v5"), { ...item5, set: "calibration_v5" });
ok(row.abstained && row.s.filtered && row.set === "calibration_v5", "seat gate: a filtered S answer is an abstention");
answers.expensive.push("garbage", "garbage");
row = await runSOnly(mkctx("statement-check-v5"), item5);
ok(row.abstained && row.s.unparseable && row.s.attempts === 2, "seat gate: unparseable after the second attempt is an abstention");

// BLOCKED rules
const stopCode = async (fn) => { try { await fn(); return null; } catch (e) { return e instanceof StopRun ? e.code : "OTHER"; } };
answers.expensive.push(new Error("OpenRouter 400 [x]: seed is not supported"));
ok(await stopCode(() => callSeatS(mkctx("statement-check-v5"), gem, "p", path.join(tmp, "r1.json"))) === "BLOCKED_PARAMETER", "HTTP 400 naming a parameter: BLOCKED_PARAMETER");
answers.expensive.push(new Error("OpenRouter 404 [x]: no endpoints"));
ok(await stopCode(() => callSeatS(mkctx("statement-check-v5"), gem, "p", path.join(tmp, "r2.json"))) === "BLOCKED_ROUTING", "another 4xx: BLOCKED_ROUTING");
answers.expensive.push({ ...SUP, __provider: "Google" });
const c3 = mkctx("statement-check-v5");
ok(await stopCode(() => callSeatS(c3, gem, "p", path.join(tmp, "r3.json"))) === "BLOCKED_ROUTING" && c3.ledger.phase("t").void_calls === 1,
  "a failed served check voids the call and stops the run");
const c4 = { ...mkctx("statement-check-v5"), cap: 0.00001 };
ok(await stopCode(() => callSeatS(c4, gem, "p", path.join(tmp, "r4.json"))) === "CAP_REACHED", "the phase cap stops S");

fs.rmSync(tmp, { recursive: true, force: true });
console.log(`${n} checks passed${fails.length ? `, ${fails.length} failed` : ""}`);
console.log(fails.length ? "selftest FAIL" : "selftest PASS");
process.exitCode = fails.length ? 1 : 0;
