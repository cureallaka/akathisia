// Offline self-test of the P2d panel changes (HANDOFF-2026-10-06 P1, T1): MM_RUN=P2D is accepted (run
// directory runs/P2D, seat ledger runs/P2D/ledger.json, task cap $5 = va-v4.json cap_usd); task
// statement-check-v4 fills TITLE, TEXT and STATEMENT from registry/prompts/statement-check-v4.txt with no slot
// left; prompt v4 is v3 plus its two rules (the quoted name the text uses; the modification-effect claim); a
// STATEMENT with quoted names and a SIGNOR source claim fills the slot; a seat's quote counts only when it passes
// the quote rule against the TEXT shown; problem enum as v3. No model call.
// Run with MM_RUN=P2D:  MM_RUN=P2D node discovery/mechmap/tools/panel/selftest-p2d.mjs
import fs from "node:fs";
import path from "node:path";
import { RUN_NAME, RUNS, REGISTRY, readJSON, unfilledSlots } from "./lib.mjs";
import { A2, TASKS, readPrompt, buildPrompt, sanitizeSeat, LEDGER_FILE } from "./v2lib.mjs";

let n = 0, bad = 0;
const check = (c, what) => { n++; if (!c) { bad++; console.log("FAIL:", what); } };

check(RUN_NAME === "P2D", "MM_RUN=P2D accepted");
check(path.basename(RUNS) === "P2D" && path.basename(path.dirname(LEDGER_FILE)) === "P2D", "run directory and seat ledger under runs/P2D");
check(A2.tasks === 5 && readJSON(path.join(REGISTRY, "va-v4.json")).cap_usd === A2.tasks, "P2D task cap $5 = va-v4.json cap_usd");
const t = TASKS["statement-check-v4"];
check(t && t.prompt === "statement-check-v4.txt" && t.quoteSlot === "TEXT" && t.loadBearing === false, "task statement-check-v4 registered (quote slot TEXT, not load-bearing)");
check(readJSON(path.join(REGISTRY, "va-v4.json")).prompt === "prompts/" + t.prompt, "va-v4.json names the task's prompt");
const tpl = readPrompt(t.prompt);
const v3 = readPrompt("statement-check-v3.txt");
check(["TITLE", "TEXT", "STATEMENT"].every((k) => tpl.includes(`{{${k}}}`)) && !tpl.includes("{{SENTENCE}}"), "prompt v4 slots are TITLE, TEXT, STATEMENT");
const added = tpl.split("\n").filter((l) => !v3.split("\n").includes(l));
check(v3.split("\n").every((l) => tpl.split("\n").includes(l)) && added.length === 2, "prompt v4 = prompt v3 plus two lines");
check(added.some((l) => l.includes("in quotes, by the name the text uses")) && added.some((l) => l.includes("more or less active")),
  "the two added rules: the quoted name, the modification-effect claim");
const item = { item_id: "X-FIXTURE", task: "statement-check-v4",
  slots: { TITLE: "FIXTURE title", TEXT: "FIXTURE: Gene-A phosphorylates GENEB at Thr32, which activates it | FIXTURE second part.",
    STATEMENT: "GENEA (\"Gene-A\") modifies GENEB at T34 (also T32 in mouse P00001), making GENEB more active" } };
const p = buildPrompt("statement-check-v4", item, tpl);
check(unfilledSlots(p).length === 0 && p.includes(item.slots.TEXT) && p.includes(item.slots.STATEMENT), "prompt fills with no slot left (quoted names, source claim)");
const ok = sanitizeSeat("statement-check-v4", { verdict: "SUPPORTED", problem: "NONE", quote: "gene-a phosphorylates geneb at thr32" }, item);
check(ok.verdict === "SUPPORTED" && !ok.quote_invalid, "a quote in the TEXT counts");
const off = sanitizeSeat("statement-check-v4", { verdict: "SUPPORTED", problem: "NONE", quote: "FIXTURE title" }, item);
check(off.verdict === "CANNOT_DETERMINE" && off.quote_invalid, "a quote only in the TITLE does not count");
const e1 = sanitizeSeat("statement-check-v4", { verdict: "NOT_SUPPORTED", problem: "WRONG_SITE", quote: "" }, item);
const e2 = sanitizeSeat("statement-check-v4", { verdict: "NOT_SUPPORTED", problem: "NOT_IN_SENTENCE", quote: "" }, item);
check(e1.problem === "WRONG_SITE" && e2.problem === null && e1.verdict === "NOT_SUPPORTED", "problem enum as v3 (WRONG_SITE valid, NOT_IN_SENTENCE not)");
check(TASKS["statement-check-v3"] && TASKS["statement-check-v3"].prompt === "statement-check-v3.txt", "task statement-check-v3 unchanged");
check(fs.existsSync(path.join(REGISTRY, "prompts", "statement-check-v4.txt")), "prompt file present");
console.log(`${n - bad} checks passed, ${bad} failed`);
console.log(bad ? "selftest FAIL" : "selftest PASS");
process.exitCode = bad ? 1 : 0;
