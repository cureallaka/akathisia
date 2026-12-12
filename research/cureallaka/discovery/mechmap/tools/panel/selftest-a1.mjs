// selftest-a1.mjs -- offline self-test of amendment 1 (seatcal-a1.mjs), stub router, temp dir only.
// Covers the amended served check (cache reads and writes priced; flex, fast, wrong provider, wrong model,
// missing cost still fail), the call options of a Sol re-run call (reasoning max, provider, seed, maxTokens
// 64000, usageInclude, no temperature), the served-check stop, the cumulative cap, and the P3 retry rule.
//   node discovery/mechmap/tools/panel/selftest-a1.mjs   -> "selftest PASS"
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { ROUTER_MJS, readJSON } from "./lib.mjs";
import { loadSeats, seatConfig, SeatLedger, TASKS, readPrompt } from "./v2lib.mjs";
import { servedCheckA1, runSeatcalItemA1, AMENDMENT_FILE } from "./seatcal-a1.mjs";

const { parseJsonLoose } = await import(ROUTER_MJS);
let fails = 0, passes = 0;
const ok = (c, label) => { if (c) passes++; else { fails++; console.log("FAIL:", label); } };
const eq = (a, b, label) => ok(JSON.stringify(a) === JSON.stringify(b), `${label}: got ${JSON.stringify(a)} want ${JSON.stringify(b)}`);
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "mm-a1-selftest-"));
const seats = loadSeats(), amend = readJSON(AMENDMENT_FILE);
const sol = seatConfig(seats, "arbiter", { candidate: "openai/gpt-6.1-sol" });
const prices = amend.prices_usd_per_mtok["openai/gpt-6.1-sol"];
eq([prices.in, prices.out, prices.cache_read, prices.cache_write], [2, 10, 0.1, 2.5], "amendment prices");
eq(amend.rerun.candidates, ["openai/gpt-6.1-sol"], "re-run scope");

const U = (P, O, R, W, cost) => ({ prompt_tokens: P, completion_tokens: O, cost, prompt_tokens_details: { cached_tokens: R, cache_write_tokens: W } });
const S = (u, prov = "OpenAI", model = "openai/gpt-6.1-sol") => ({ servedProvider: prov, servedModel: model, usage: u });
// the SEATCAL call that was voided: 1,361 prompt tokens of which 1,358 cache writes, 856 completion, cost 0.011961
eq(servedCheckA1(S(U(1361, 856, 0, 1358, 0.011961)), sol, prices).ok, true, "cache-write call passes");
eq(servedCheckA1(S(U(6980, 1703, 2716, 0, 0.0258296), "OpenAI", "openai/gpt-6.1-sol"), sol, prices).ok, true, "cache-read call passes");
eq(servedCheckA1(S(U(6476, 1166, 1355, 1355, 0.022715)), sol, prices).ok, true, "read + write call passes");
eq(servedCheckA1(S(U(946, 436, 0, 0, 0.006252)), sol, prices).ok, true, "uncached call passes");
eq(servedCheckA1(S(U(946, 436, 0, 0, 0.006252 / 2)), sol, prices).ok, false, "flex price fails");
eq(servedCheckA1(S(U(946, 436, 0, 0, 0.006252 * 2)), sol, prices).ok, false, "fast price fails");
eq(servedCheckA1(S(U(1361, 856, 0, 1358, 0.011961 * 1.1)), sol, prices).ok, false, "10% over the priced cost fails");
eq(servedCheckA1(S(U(946, 436, 0, 0, 0.006252), "Azure"), sol, prices).ok, false, "other provider fails");
eq(servedCheckA1(S(U(946, 436, 0, 0, 0.006252), "OpenAI", "openai/gpt-6.1-sol-pro"), sol, prices).ok, false, "Sol Pro served for Sol fails");
eq(servedCheckA1(S({ prompt_tokens: 946, completion_tokens: 436 }), sol, prices).ok, false, "missing usage.cost fails");
let threw = false; try { servedCheckA1(S(U(1, 1, 0, 0, 0)), sol, { in: 2, out: 10 }); } catch { threw = true; }
ok(threw, "missing cache prices throw");

// a re-run item through the stub router
const item = { item_id: "X-t", task: "seatcal", set: "POS", type: null, pmid: "1", title: "A title.", abstract: "We saw it in three of ten patients.",
  slots: { EDGE: "a —CAUSES→ b", POLARITY: "SUPPORTS", PERTURBATION: "DRUG_GIVEN", SPECIES: "HUMAN", FORM: "ACUTE" } };
const mk = (script) => { const calls = []; return { calls, chat: async (o) => { calls.push(o); const r = script(calls.length); if (r instanceof Error) throw r; return r; } }; };
const ctxFor = (chat, cap = 15, priorSpend = 0) => {
  const ledger = new SeatLedger(path.join(tmp, `l-${Math.random()}.json`));
  if (priorSpend) ledger.add("seatcal:openai/gpt-6.1-sol", sol, { prompt_tokens: 0, completion_tokens: priorSpend * 1e5 });
  return { mode: "seatcal", task: "seatcal", seats, ledger, phase: "seatcal-a1:openai/gpt-6.1-sol", priorPhase: "seatcal:openai/gpt-6.1-sol", cap, prices,
    cfgs: { arbiter: sol }, tpl: readPrompt(TASKS.seatcal.prompt), rawBase: path.join(tmp, "raw"), chat, parseJsonLoose, noSignal: true, waitMs: 5 };
};
const good = { message: { content: JSON.stringify({ verdict: "FAITHFUL", problem: "NONE", quote: "" }) }, finishReason: "stop", servedProvider: "OpenAI",
  servedModel: "openai/gpt-6.1-sol", usage: U(1361, 856, 0, 1358, 0.011961) };
let st = mk(() => good);
let r = await runSeatcalItemA1(ctxFor(st.chat), item);
const c0 = st.calls[0];
eq([r.final_state, r.amendment, c0.tier, c0.maxTokens, c0.reasoning?.effort, c0.seed, c0.usageInclude, "temperature" in c0, c0.provider?.only],
  ["FAITHFUL", "SEATCAL-A1", "frontier", 64000, "max", 20261007, true, false, ["openai"]], "Sol re-run call options and cache-write acceptance");
st = mk(() => ({ ...good, usage: U(946, 436, 0, 0, 0.003126) }));
let ctx = ctxFor(st.chat), code = null;
try { await runSeatcalItemA1(ctx, item); } catch (e) { code = e.code; }
eq([code, ctx.ledger.phase("seatcal-a1:openai/gpt-6.1-sol").void_calls], ["BLOCKED_ROUTING", 1], "flex-priced call stops the run (void)");
st = mk(() => good);
ctx = ctxFor(st.chat, 15, 14.5); code = null;
try { await runSeatcalItemA1(ctx, item); } catch (e) { code = e.code; }
eq([code, st.calls.length], ["CAP_REACHED", 0], "cumulative cap: prior SEATCAL spend counts");
st = mk((n) => (n === 1 ? { ...good, message: { content: "not json" } } : good));
r = await runSeatcalItemA1(ctxFor(st.chat), item);
eq([r.final_state, r.arbiter.attempts, st.calls.length], ["FAITHFUL", 2, 2], "parse failure retried once");
st = mk(() => ({ ...good, message: { content: "" }, finishReason: "content_filter" }));
r = await runSeatcalItemA1(ctxFor(st.chat), item);
eq([r.final_state, r.arbiter.filtered, st.calls.length], ["CANNOT_DETERMINE", true, 1], "content_filter: abstention, no retry");

fs.rmSync(tmp, { recursive: true, force: true });
console.log(`${passes} checks passed, ${fails} failed`);
console.log(fails ? `selftest FAIL (${fails})` : "selftest PASS");
process.exit(fails ? 1 : 0);
