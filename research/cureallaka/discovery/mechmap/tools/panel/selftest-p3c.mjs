// Offline self-test for the P3c panel layer and extractor driver (discovery/mechmap/HANDOFF-2026-10-07b T1 s2).
// SYNTHETIC items only (fix names, PMIDs 93xxxx); no network: every model call goes to a fake chat. Run with MM_RUN=P3C:
//   MM_RUN=P3C node discovery/mechmap/tools/panel/selftest-p3c.mjs     # -> "selftest PASS"
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { loadSeats } from "./v2lib.mjs";
import { loadSeats2 } from "./p3blib.mjs";
import { runSOnly, runBothS, runReadout } from "./panel-p3b.mjs";
import { runSpecs, BOX_A6, S_EXPECTED, seatS, seatsFor, RUNNERS } from "./panel-p3c.mjs";
import { extractorConfigC, extractOneC, busyPids, CAP_USD, SEED } from "./r3c_extract.mjs";
import { chatOptions, ExtractorLedger } from "./r3_extract.mjs";

let n = 0;
const fails = [];
const ok = (cond, what) => { n++; if (!cond) { fails.push(what); console.log("FAIL:", what); } };
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "mm-selftest-p3c-"));
const parseJsonLoose = (t) => { try { return JSON.parse(String(t).trim()); } catch { return null; } };

// ---------------- runs and caps (box A6)
const specs = runSpecs();
ok(BOX_A6["readout-review-v3"] === 5 && BOX_A6["r3c-judging"] === 14 && BOX_A6["r3c-twelve"] === 0.5 && BOX_A6["s-audit"] === 1
  && BOX_A6["r3c-diagnostic"] === 1 && Object.values(BOX_A6).reduce((a, b) => a + b, 0) === 21.5,
  "box A6 sub-caps: readout review v3 5, R3c judging 14, the twelve 0.5, S audit 1, diagnostic 1 (21.5), checked against the registry");
ok(specs["readout-review-v3"].task === "readout-review-v2" && specs["readout-review-v3"].mode === "readout"
  && ["r3c-judging", "r3c-twelve", "r3c-diagnostic"].every((k) => specs[k].mode === "both-s" && specs[k].task === "statement-check-v5")
  && specs["s-audit"].mode === "s-only" && specs["s-audit"].task === "statement-check-v5", "tasks and rules per run (prompts unchanged)");
ok(RUNNERS["both-s"] === runBothS && RUNNERS.readout === runReadout && RUNNERS["s-only"] === runSOnly, "the per-item runners are P3b's, unchanged");

// ---------------- seats
const seats = loadSeats(), seats2 = loadSeats2();
const s = seatS(seats2);
ok(s.model === S_EXPECTED && s.model === "google/gemini-3.8-flash" && s.tier === "expensive" && s.seed === 20261061,
  "seat S is the candidate P3b's gate selected (runs/P3B/seat-gate.json), with its registered seed");
const fakeRuns = path.join(tmp, "P3B");
fs.mkdirSync(fakeRuns, { recursive: true });
fs.writeFileSync(path.join(fakeRuns, "seat-gate.json"), JSON.stringify({ selected: "deepseek/deepseek-v4-pro-0813" }));
let threw = false;
try { seatS(seats2, fakeRuns); } catch { threw = true; }
ok(threw, "any other selected seat stops the driver");
const both = seatsFor(specs["r3c-judging"], seats, seats2), only = seatsFor(specs["s-audit"], seats, seats2);
ok(Object.keys(both).join(",") === "j1,j2,s" && Object.keys(only).join(",") === "s", "S alone in the audit; J1, J2 and S elsewhere");
ok(![...Object.values(both), ...Object.values(only)].some((c) => /fable/i.test(c.model)), "no seat is a Fable model");
ok(both.j1.model.startsWith("z-ai/") && both.j2.model.startsWith("anthropic/") && !/^openai\//.test(s.model), "the extractor's family (openai) never judges R3");

// ---------------- one router run at a time (P1)
const work = path.join(tmp, "work");
fs.mkdirSync(work, { recursive: true });
fs.writeFileSync(path.join(work, "panel-p5y.pid"), String(process.ppid));
fs.writeFileSync(path.join(work, "panel-p3c.pid"), String(process.pid));
fs.writeFileSync(path.join(work, "extract-old.pid"), "999999999");
const busy = busyPids(work, []);
ok(busy.length === 1 && busy[0].endsWith("panel-p5y.pid"), "busy: any live MM/work/*.pid other than this process's; a stale pid is not busy");

// ---------------- the extractor
const cfg = extractorConfigC();
ok(cfg.model === "openai/gpt-6.1-sol" && cfg.seed === SEED && SEED === 20261071 && cfg.reasoning.effort === "medium" && cfg.maxTokens === 16000
  && CAP_USD === 13 && cfg.provider.only[0] === "openai" && cfg.prompt === "prompts/r3-extract-v1.txt",
  "extractor: r3-slice-v1's settings with seed 20261071, prompt r3-extract-v1, box E4 $13");
const co = chatOptions(cfg, "p");
ok(co.seed === 20261071 && !("temperature" in co) && co.reasoning.effort === "medium" && co.usageInclude && co.tier === "frontier", "extractor call options: seed, no temperature");
const tpl = "TITLE: {{TITLE}}\nABSTRACT: {{ABSTRACT}}";
const item = { pmid: "930001", title: "Fix title", abstract: "Fixadol increased fixamine." };
const usage = (pin = 1000, pout = 200) => ({ prompt_tokens: pin, completion_tokens: pout, prompt_tokens_details: { cached_tokens: 0 }, cost: (pin * 2 + pout * 10) / 1e6 });
const queue = [];
const fakeChat = async () => { const a = queue.shift(); if (a instanceof Error) throw a; return a; };
const good = (content) => ({ message: { content }, finishReason: "stop", usage: usage(), servedProvider: "OpenAI", servedModel: "openai/gpt-6.1-sol" });
const mk = (extra = {}) => ({ cfg, tpl, ledger: new ExtractorLedger(path.join(tmp, `xl-${Math.random()}.json`)), chat: fakeChat, parseJsonLoose,
  noSignal: true, waitMs: 5, outDir: path.join(tmp, "out"), rawDir: path.join(tmp, "raw"), ...extra });
queue.push(good(JSON.stringify({ statements: [{ a: 1 }, { b: 2 }] })));
let row = await extractOneC(mk(), item);
ok(row.status === "OK" && row.statements_raw === 2 && fs.existsSync(path.join(tmp, "out", "930001.json")), "an answer with a statements array is OK and written");
queue.push(good("not json"), good("still not"));
row = await extractOneC(mk(), item);
ok(row.status === "EXTRACTION_FAILED" && row.attempts === 2, "unparseable twice: EXTRACTION_FAILED after one retry");
queue.push({ ...good(JSON.stringify({ statements: [] })), servedProvider: "Azure" });
const code = async (fn) => { try { await fn(); return null; } catch (e) { return e.code ?? "OTHER"; } };
ok(await code(() => extractOneC(mk(), item)) === "BLOCKED_ROUTING", "a failed served check stops the run");
ok(await code(() => extractOneC(mk({ cap: 0.0001 }), item)) === "CAP_REACHED", "the box E4 cap stops the run before a call");
queue.push(new Error("OpenRouter 400 [x]: reasoning effort not supported"));
ok(await code(() => extractOneC(mk(), item)) === "BLOCKED_EFFORT", "HTTP 400 naming the effort: BLOCKED_EFFORT");

fs.rmSync(tmp, { recursive: true, force: true });
console.log(`${n} checks passed${fails.length ? `, ${fails.length} failed` : ""}`);
console.log(fails.length ? "selftest FAIL" : "selftest PASS");
process.exitCode = fails.length ? 1 : 0;
