// Offline self-test of the P2c panel changes (HANDOFF-2026-10-05c P1, T1): MM_RUN=P2C is accepted (run
// directory runs/P2C, seat ledger runs/P2C/ledger.json, task cap $5 = va-v3.json cap_usd); task
// statement-check-v3 fills TITLE, TEXT and STATEMENT from registry/prompts/statement-check-v3.txt with no slot
// left, its site rule is the v3 one (listed positions), a site rendered with its equivalents fills the STATEMENT
// slot; a seat's quote counts only when it passes the quote rule against the TEXT shown; problem enum as v2.
// No model call. Run with MM_RUN=P2C:  MM_RUN=P2C node discovery/mechmap/tools/panel/selftest-p2c.mjs
import fs from "node:fs";
import path from "node:path";
import { RUN_NAME, RUNS, REGISTRY, readJSON, unfilledSlots } from "./lib.mjs";
import { A2, TASKS, readPrompt, buildPrompt, sanitizeSeat, LEDGER_FILE } from "./v2lib.mjs";

let n = 0, bad = 0;
const check = (c, what) => { n++; if (!c) { bad++; console.log("FAIL:", what); } };

check(RUN_NAME === "P2C", "MM_RUN=P2C accepted");
check(path.basename(RUNS) === "P2C" && path.basename(path.dirname(LEDGER_FILE)) === "P2C", "run directory and seat ledger under runs/P2C");
check(A2.tasks === 5 && readJSON(path.join(REGISTRY, "va-v3.json")).cap_usd === A2.tasks, "P2C task cap $5 = va-v3.json cap_usd");
const t = TASKS["statement-check-v3"];
check(t && t.prompt === "statement-check-v3.txt" && t.quoteSlot === "TEXT" && t.loadBearing === false, "task statement-check-v3 registered (quote slot TEXT, not load-bearing)");
check(readJSON(path.join(REGISTRY, "va-v3.json")).prompt === "prompts/" + t.prompt, "va-v3.json names the task's prompt");
const tpl = readPrompt(t.prompt);
check(["TITLE", "TEXT", "STATEMENT"].every((k) => tpl.includes(`{{${k}}}`)) && !tpl.includes("{{SENTENCE}}"), "prompt v3 slots are TITLE, TEXT, STATEMENT");
check(tpl.includes("one of the listed positions") && !tpl.includes("human numbering"), "prompt v3 site rule (listed positions, no 'human numbering')");
const item = { item_id: "X-FIXTURE", task: "statement-check-v3",
  slots: { TITLE: "FIXTURE title", TEXT: "FIXTURE: GENEA phosphorylates GENEB at Thr32 | FIXTURE second part.",
    STATEMENT: "GENEA —PHOSPHORYLATES→ GENEB; site T34 (also T32 in mouse P00001, T32 in rat P00002)" } };
const p = buildPrompt("statement-check-v3", item, tpl);
check(unfilledSlots(p).length === 0 && p.includes(item.slots.TEXT) && p.includes(item.slots.STATEMENT), "prompt fills with no slot left");
const ok = sanitizeSeat("statement-check-v3", { verdict: "SUPPORTED", problem: "NONE", quote: "genea phosphorylates geneb at thr32" }, item);
check(ok.verdict === "SUPPORTED" && !ok.quote_invalid, "a quote in the TEXT counts");
const off = sanitizeSeat("statement-check-v3", { verdict: "SUPPORTED", problem: "NONE", quote: "FIXTURE title" }, item);
check(off.verdict === "CANNOT_DETERMINE" && off.quote_invalid, "a quote only in the TITLE does not count");
const e1 = sanitizeSeat("statement-check-v3", { verdict: "NOT_SUPPORTED", problem: "WRONG_SITE", quote: "" }, item);
const e2 = sanitizeSeat("statement-check-v3", { verdict: "NOT_SUPPORTED", problem: "NOT_IN_SENTENCE", quote: "" }, item);
check(e1.problem === "WRONG_SITE" && e2.problem === null && e1.verdict === "NOT_SUPPORTED", "problem enum v2 (WRONG_SITE valid, NOT_IN_SENTENCE not)");
check(TASKS["statement-check-v2"] && TASKS["statement-check-v2"].prompt === "statement-check-v2.txt", "task statement-check-v2 unchanged");
check(fs.existsSync(path.join(REGISTRY, "prompts", "statement-check-v3.txt")), "prompt file present");
console.log(`${n - bad} checks passed, ${bad} failed`);
console.log(bad ? "selftest FAIL" : "selftest PASS");
process.exitCode = bad ? 1 : 0;
