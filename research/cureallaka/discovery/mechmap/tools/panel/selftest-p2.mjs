// selftest-p2.mjs -- offline checks of the P2 panel changes (HANDOFF-2026-10-05 T1 s4): task statement-check
// (verdict mapping, prompt slots, quote checked against the SENTENCE with the vocab-v2 quote rule, not
// load-bearing), the run-dependent cap, and quote-rule parity with tools/passb.py on the cases in <cases.json>
// (written by tools/selftest_p2.py with Python's answers). No model call, no network.
//   MM_RUN=P2 node discovery/mechmap/tools/panel/selftest-p2.mjs <cases.json>
import fs from "node:fs";
import { combine } from "./lib.mjs";
import { TASKS, A2, mapVerdict, sanitizeSeat, buildPrompt, readPrompt, quoteRulePasses } from "./v2lib.mjs";

let pass = 0, fail = 0;
const ok = (cond, what) => { if (cond) pass++; else { fail++; console.log("FAIL: " + what); } };

const t = TASKS["statement-check"];
ok(t && t.prompt === "statement-check-v1.txt" && t.loadBearing === false && t.quoteSlot === "SENTENCE", "statement-check task row");
ok(mapVerdict("statement-check", "SUPPORTED") === "SUPPORTED" && mapVerdict("statement-check", "NOT_SUPPORTED") === "NOT_SUPPORTED"
  && mapVerdict("statement-check", "CANNOT_DETERMINE") === "CANNOT_DETERMINE", "verdict mapping");
ok(process.env.MM_RUN !== "P2" || A2.tasks === 20, "P2 task cap is $20");

const item = { item_id: "X-fixture", task: "statement-check",
  slots: { TITLE: "FIXTURE title about GENEA", SENTENCE: "FIXTURE: GENEA activates GENEC in rat striatum.", STATEMENT: "GENEA —ACTIVATES→ GENEC" } };
const tpl = readPrompt(t.prompt);
const p = buildPrompt("statement-check", item, tpl);
ok(p.includes(item.slots.SENTENCE) && p.includes(item.slots.STATEMENT) && p.includes(item.slots.TITLE) && !/\{\{/.test(p), "prompt slots filled");

const good = sanitizeSeat("statement-check", { verdict: "SUPPORTED", problem: "NONE", quote: "genea ACTIVATES genec" }, item);
ok(good.verdict === "SUPPORTED" && !good.quote_invalid && good.problem === "NONE", "quote from the SENTENCE (quote rule) counts");
const titleOnly = sanitizeSeat("statement-check", { verdict: "SUPPORTED", problem: "NONE", quote: "title about GENEA" }, item);
ok(titleOnly.quote_invalid && titleOnly.verdict === "CANNOT_DETERMINE", "a quote found only in the TITLE is invalid");
const empty = sanitizeSeat("statement-check", { verdict: "NOT_SUPPORTED", problem: "WRONG_SIGN", quote: "" }, item);
ok(empty.verdict === "NOT_SUPPORTED" && !empty.quote_invalid && empty.problem === "WRONG_SIGN", "an empty quote is allowed");
const badEnum = sanitizeSeat("statement-check", { verdict: "NOT_SUPPORTED", problem: "MADE_UP", quote: "" }, item);
ok(badEnum.problem === null, "an unknown problem code is recorded as null");
const garbage = sanitizeSeat("statement-check", { verdict: "MAYBE" }, item);
ok(garbage.unparseable && garbage.verdict === "CANNOT_DETERMINE", "an unknown verdict is unparseable");
// not load-bearing: the arbiter may clear a split
ok(combine({ verdict: "SUPPORTED" }, { verdict: "NOT_SUPPORTED" }, { verdict: "SUPPORTED" }, false).final_state === "CLEARED", "arbiter clears a split");
ok(combine({ verdict: "SUPPORTED" }, { verdict: "NOT_SUPPORTED" }, { verdict: "NOT_SUPPORTED" }, false).final_state === "REJECTED", "arbiter rejects a split");
ok(combine({ verdict: "CANNOT_DETERMINE" }, { verdict: "CANNOT_DETERMINE" }, null, false).final_state === "INSUFFICIENT", "two abstentions are INSUFFICIENT");

const casesFile = process.argv[2];
if (casesFile) {
  const cases = JSON.parse(fs.readFileSync(casesFile, "utf8"));
  for (const c of cases) ok(quoteRulePasses(c.quote, c.target) === c.python, `quote-rule parity: ${JSON.stringify(c.quote).slice(0, 40)}`);
}
console.log(`${pass} checks passed, ${fail} failed`);
console.log(fail ? "selftest FAIL" : "selftest PASS");
process.exitCode = fail ? 1 : 0;
