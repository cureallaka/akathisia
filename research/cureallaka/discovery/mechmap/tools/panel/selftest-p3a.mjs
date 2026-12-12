// Offline self-test for the P3a panel driver and the R3 extractor (discovery/mechmap/HANDOFF-2026-10-06b T1 s2).
// SYNTHETIC items only (FIX names, PMIDs 91xxxx); no network: every model call goes to a fake chat. Run with MM_RUN=P3A:
//   MM_RUN=P3A node discovery/mechmap/tools/panel/selftest-p3a.mjs     # -> "selftest PASS"
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { PROMPTS } from "./lib.mjs";
import { readPrompt, buildPrompt, sanitizeSeat, mapVerdict, TASKS, SeatLedger, loadSeats, seatConfig } from "./v2lib.mjs";
import { runSpecs, bothJudges, runBoth, runQueueP3a } from "./panel-p3a.mjs";
import { extractorConfig, priceCall, answerOk, buildExtractPrompt, worstCase, extractOne, ExtractorLedger, StopRun } from "./r3_extract.mjs";

let n = 0;
const fails = [];
const ok = (cond, what) => { n++; if (!cond) { fails.push(what); console.log("FAIL:", what); } };
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "mm-selftest-p3a-"));

// ---------------- runs and caps (box A2)
const specs = runSpecs();
ok(specs["sc-calibration-v5"].cap === 5 && specs["readout-review"].cap === 1 && specs["r3-judging"].cap === 15 && specs["r3-diagnostic"].cap === 1,
  "box A2 sub-caps from the registry: 5, 1, 15, 1");
ok(specs["r3-judging"].mode === "both-judges" && specs["r3-diagnostic"].mode === "both-judges" && specs["sc-calibration-v5"].mode === "arbiter"
  && specs["readout-review"].mode === "arbiter", "R3 runs judge with both judges only; calibration and readouts use the arbiter on splits");
ok(specs["sc-calibration-v5"].task === "statement-check-v5" && specs["readout-review"].task === "readout-review", "tasks per run");

// ---------------- the two tasks
const t5 = TASKS["statement-check-v5"];
ok(t5 && t5.quoteSlot === "TEXT" && t5.enums.problem.includes("WRONG_PLACE_OR_MEASURE") && t5.enums.problem.includes("WRONG_STATE")
  && !t5.loadBearing, "statement-check-v5: quote against TEXT, two new problem codes, not load-bearing");
const item5 = { item_id: "R3-fix", task: "statement-check-v5", slots: { TITLE: "Fix title", TEXT: "Fixadol increased fixamine release.", STATEMENT: "FIXADOL —INCREASES_AMOUNT→ fixamine" } };
const p5 = buildPrompt("statement-check-v5", item5, readPrompt(t5.prompt));
ok(p5.includes("TEXT: Fixadol increased fixamine release.") && p5.includes("STATEMENT: FIXADOL") && !/\{\{/.test(p5), "statement-check-v5 fills TITLE, TEXT, STATEMENT");
const s5 = sanitizeSeat("statement-check-v5", { verdict: "SUPPORTED", problem: "NONE", quote: "increased fixamine release" }, item5);
const s5bad = sanitizeSeat("statement-check-v5", { verdict: "SUPPORTED", problem: "NONE", quote: "decreased fixamine" }, item5);
ok(s5.verdict === "SUPPORTED" && !s5.quote_invalid && s5bad.verdict === "CANNOT_DETERMINE" && s5bad.quote_invalid, "the quote rule against TEXT");
ok(sanitizeSeat("statement-check-v5", { verdict: "NOT_SUPPORTED", problem: "WRONG_STATE", quote: "" }, item5).problem === "WRONG_STATE", "WRONG_STATE is a problem code");
const tr = TASKS["readout-review"];
const itemR = { item_id: "RR-fix", task: "readout-review", slots: { MEASURE: "fixomotion", CONSTRUCT_NAME: "fix hyperactivity", CONSTRUCT_DEFINITION: "more fix movement" } };
const pR = buildPrompt("readout-review", itemR, readPrompt(tr.prompt));
ok(pR.includes("MEASURE: fixomotion") && pR.includes("CONSTRUCT: fix hyperactivity: more fix movement") && !/\{\{/.test(pR), "readout-review fills its slots");
const sR = sanitizeSeat("readout-review", { verdict: "DEFENSIBLE", problem: "NONE" }, itemR);
ok(sR.verdict === "SUPPORTED" && mapVerdict("readout-review", "NOT_DEFENSIBLE") === "NOT_SUPPORTED" && !tr.quote && !tr.loadBearing,
  "readout-review: DEFENSIBLE maps to SUPPORTED; no quote; not load-bearing");
ok(sanitizeSeat("readout-review", { verdict: "MAYBE" }, itemR).unparseable, "an unknown verdict is unparseable");

// ---------------- both judges, no arbiter
ok(bothJudges({ verdict: "SUPPORTED" }, { verdict: "SUPPORTED" }) === "CLEARED", "both SUPPORTED -> CLEARED");
for (const [a, b] of [["SUPPORTED", "NOT_SUPPORTED"], ["NOT_SUPPORTED", "SUPPORTED"], ["SUPPORTED", "CANNOT_DETERMINE"], ["CANNOT_DETERMINE", "CANNOT_DETERMINE"]])
  ok(bothJudges({ verdict: a }, { verdict: b }) === "NOT_CLEARED", `${a}/${b} -> NOT_CLEARED`);
const seats = loadSeats();
const calls = [];
const fakeChat = (answers) => async (o) => {
  const model = o.tier === "cheap" ? seats.seats.j1.model : o.tier === "mid" ? seats.seats.j2.model : seats.seats.arbiter.model;
  calls.push(o.tier);
  return { message: { content: JSON.stringify(answers[o.tier]) }, finishReason: "stop", usage: { prompt_tokens: 100, completion_tokens: 20 },
    servedModel: model, servedProvider: "Fixture" };
};
const parseJsonLoose = (t) => { try { return JSON.parse(t); } catch { return null; } };
const mkctx = (answers, phase) => ({ mode: "panel", seats, task: "statement-check-v5", phase, cap: 15,
  ledger: new SeatLedger(path.join(tmp, `ledger-${phase}.json`)), cfgs: { j1: seatConfig(seats, "j1"), j2: seatConfig(seats, "j2") },
  tpl: readPrompt(t5.prompt), rawBase: path.join(tmp, "raw", phase), chat: fakeChat(answers), parseJsonLoose, noSignal: true,
  outPath: path.join(tmp, phase, "verdicts.jsonl") });
const yes = { verdict: "SUPPORTED", problem: "NONE", quote: "increased fixamine release" };
const no = { verdict: "NOT_SUPPORTED", problem: "WRONG_PLACE_OR_MEASURE", quote: "" };
let row = await runBoth(mkctx({ cheap: yes, mid: yes }, "a"), item5);
ok(row.final_state === "CLEARED" && row.arbiter === null && !row.arbiter_called && row.problems.join() === "NONE,NONE" && row.quote_sha256,
  "runBoth: both SUPPORTED clears, with no arbiter call");
calls.length = 0;
row = await runBoth(mkctx({ cheap: yes, mid: no }, "b"), item5);
ok(row.final_state === "NOT_CLEARED" && row.problems[1] === "WRONG_PLACE_OR_MEASURE" && !calls.includes("frontier") && calls.length === 2,
  "runBoth: a split is NOT_CLEARED with the problem codes, and the arbiter is never called");
const ctxq = mkctx({ cheap: yes, mid: yes }, "q");
const its = ["R3-1", "R3-2", "R3-3"].map((id) => ({ ...item5, item_id: id }));
const order = [];
await runQueueP3a(ctxq, its, async (c, it) => { order.push(it.item_id); return { item_id: it.item_id, final_state: "CLEARED" }; }, { concurrency: 1 });
ok(order.join() === "R3-1,R3-2,R3-3", "items are judged in file order");
const again = [];
await runQueueP3a(ctxq, its, async (c, it) => { again.push(it.item_id); return { item_id: it.item_id, final_state: "CLEARED" }; }, { concurrency: 1 });
ok(again.length === 0, "a resumed run skips the rows already in the table");

// ---------------- the extractor (box E2)
const cfg = extractorConfig();
ok(cfg.model === "openai/gpt-6.1-sol" && cfg.reasoning.effort === "medium" && cfg.maxTokens === 16000 && cfg.seed === 20261051
  && cfg.provider.only.join() === "openai" && cfg.provider.allow_fallbacks === false && cfg.tier === "frontier", "the registered extractor configuration");
ok(Math.abs(priceCall(cfg, { prompt_tokens: 1000, completion_tokens: 500, prompt_tokens_details: { cached_tokens: 200, cache_write_tokens: 100 } })
  - (700 * 2 + 200 * 0.1 + 100 * 2.5 + 500 * 10) / 1e6) < 1e-12, "amendment-1 pricing: cache reads and writes at their prices");
ok(answerOk({ statements: [] }) && !answerOk({ statement: [] }) && !answerOk([]) && !answerOk(null), "a parsed answer needs a statements array");
const tplX = fs.readFileSync(path.join(PROMPTS, "r3-extract-v1.txt"), "utf8").replace(/\r\n/g, "\n");
const pX = buildExtractPrompt(tplX, { pmid: "910001", title: "Fix title", abstract: "Fix abstract." });
ok(pX.includes("TITLE: Fix title") && pX.includes("ABSTRACT: Fix abstract.") && !/\{\{/.test(pX), "the extraction prompt fills TITLE and ABSTRACT");
ok(worstCase(cfg, pX) > 0.16, "the worst case reserves maxTokens of output");
const usage = { prompt_tokens: 1000, completion_tokens: 500, cost: (1000 * 2 + 500 * 10) / 1e6 };
const sol = (content, extra = {}) => ({ message: { content }, finishReason: "stop", usage, servedModel: cfg.model, servedProvider: "OpenAI", ...extra });
const xctx = (seq) => { let i = 0; return { cfg, tpl: tplX, ledger: new ExtractorLedger(path.join(tmp, `xl-${Math.random()}.json`)), noSignal: true,
  parseJsonLoose, outDir: path.join(tmp, "extract"), rawDir: path.join(tmp, "xraw"),
  chat: async () => { const r = seq[i++]; if (r instanceof Error) throw r; return r; } }; };
const paper = { pmid: "910001", title: "Fix title", abstract: "Fix abstract." };
let xr = await extractOne(xctx([sol('{"statements": [{"x": 1}]}')]), paper);
ok(xr.status === "OK" && xr.statements_raw === 1 && xr.attempts === 1 && fs.existsSync(path.join(tmp, "extract", "910001.json")), "one call, parsed, written");
xr = await extractOne(xctx([sol("not json"), sol('{"statements": []}')]), paper);
ok(xr.status === "OK" && xr.attempts === 2, "a parse failure is retried once");
xr = await extractOne(xctx([sol("not json"), sol("still not")]), paper);
ok(xr.status === "EXTRACTION_FAILED" && xr.attempts === 2, "two failures -> EXTRACTION_FAILED");
xr = await extractOne(xctx([new Error("fetch failed"), sol('{"statements": []}')]), paper);
ok(xr.status === "OK" && xr.attempts === 2, "a transport failure is retried once");
const stop = async (seq) => { try { await extractOne(xctx(seq), paper); return null; } catch (e) { return e instanceof StopRun ? e.code : "OTHER"; } };
ok(await stop([new Error('OpenRouter 400 [openai/gpt-6.1-sol]: {"error":"reasoning effort medium is not supported"}')]) === "BLOCKED_EFFORT",
  "an HTTP 400 naming the effort stops the run, BLOCKED_EFFORT");
ok(await stop([sol('{"statements": []}', { servedProvider: "Azure" })]) === "BLOCKED_ROUTING", "a served-check failure stops the run");
ok(await stop([new Error("OpenRouter 402 [x]: no credit")]) === "BLOCKED_SYSTEM", "HTTP 402 stops the run");
const full = xctx([sol('{"statements": []}')]);
full.ledger.data.costUsd = 14.9;
ok(await (async () => { try { await extractOne(full, paper); return null; } catch (e) { return e.code; } })() === "CAP_REACHED", "the $15 cap stops the run");

fs.rmSync(tmp, { recursive: true, force: true });
console.log(`${n - fails.length} checks passed, ${fails.length} failed`);
console.log(fails.length ? `selftest FAIL (${fails.length})` : "selftest PASS");
process.exitCode = fails.length ? 1 : 0;
