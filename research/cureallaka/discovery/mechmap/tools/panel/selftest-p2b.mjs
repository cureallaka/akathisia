// Offline self-test of the P2b panel changes (HANDOFF-2026-10-05b P1, T1): MM_RUN=P2B is accepted (run
// directory runs/P2B, task cap $10 = va-v2.json cap_usd); task statement-check-v2 fills TITLE, TEXT and STATEMENT
// from registry/prompts/statement-check-v2.txt with no slot left; a seat's quote counts only when it passes the
// quote rule against the TEXT shown; the problem enum is the v2 one (NOT_IN_TEXT; NOT_IN_SENTENCE is not a value).
// No model call. Run with MM_RUN=P2B:  MM_RUN=P2B node discovery/mechmap/tools/panel/selftest-p2b.mjs
import fs from "node:fs";
import path from "node:path";
import { RUN_NAME, RUNS, REGISTRY, readJSON, unfilledSlots } from "./lib.mjs";
import { A2, TASKS, readPrompt, buildPrompt, sanitizeSeat, LEDGER_FILE } from "./v2lib.mjs";

let n = 0, bad = 0;
const check = (c, what) => { n++; if (!c) { bad++; console.log("FAIL:", what); } };

check(RUN_NAME === "P2B", "MM_RUN=P2B accepted");
check(path.basename(RUNS) === "P2B" && path.basename(path.dirname(LEDGER_FILE)) === "P2B", "run directory and seat ledger under runs/P2B");
check(A2.tasks === 10 && readJSON(path.join(REGISTRY, "va-v2.json")).cap_usd === A2.tasks, "P2B task cap $10 = va-v2.json cap_usd");
const t = TASKS["statement-check-v2"];
check(t && t.prompt === "statement-check-v2.txt" && t.quoteSlot === "TEXT" && t.loadBearing === false, "task statement-check-v2 registered (quote slot TEXT, not load-bearing)");
const tpl = readPrompt(t.prompt);
check(["TITLE", "TEXT", "STATEMENT"].every((k) => tpl.includes(`{{${k}}}`)) && !tpl.includes("{{SENTENCE}}"), "prompt v2 slots are TITLE, TEXT, STATEMENT");
const item = { item_id: "X-FIXTURE", task: "statement-check-v2",
  slots: { TITLE: "FIXTURE title", TEXT: "FIXTURE: GENEA phosphorylates GENEB at Thr34 | FIXTURE second part.", STATEMENT: "GENEA —PHOSPHORYLATES→ GENEB; site T34 (threonine, human numbering)" } };
const p = buildPrompt("statement-check-v2", item, tpl);
check(unfilledSlots(p).length === 0 && p.includes(item.slots.TEXT), "prompt fills with no slot left");
const ok = sanitizeSeat("statement-check-v2", { verdict: "SUPPORTED", problem: "NONE", quote: "genea phosphorylates geneb at thr34" }, item);
check(ok.verdict === "SUPPORTED" && !ok.quote_invalid, "a quote in the TEXT counts");
const off = sanitizeSeat("statement-check-v2", { verdict: "SUPPORTED", problem: "NONE", quote: "FIXTURE title" }, item);
check(off.verdict === "CANNOT_DETERMINE" && off.quote_invalid, "a quote only in the TITLE does not count");
const e1 = sanitizeSeat("statement-check-v2", { verdict: "NOT_SUPPORTED", problem: "NOT_IN_TEXT", quote: "" }, item);
const e2 = sanitizeSeat("statement-check-v2", { verdict: "NOT_SUPPORTED", problem: "NOT_IN_SENTENCE", quote: "" }, item);
check(e1.problem === "NOT_IN_TEXT" && e2.problem === null && e1.verdict === "NOT_SUPPORTED", "problem enum v2 (NOT_IN_TEXT valid, NOT_IN_SENTENCE not)");
check(fs.existsSync(path.join(REGISTRY, "prompts", "statement-check-v2.txt")), "prompt file present");
console.log(`${n - bad} checks passed, ${bad} failed`);
console.log(bad ? "selftest FAIL" : "selftest PASS");
process.exitCode = bad ? 1 : 0;
