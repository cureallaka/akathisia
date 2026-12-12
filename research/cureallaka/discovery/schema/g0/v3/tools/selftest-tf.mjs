// selftest-tf.mjs -- G0 v3 offline self-test (discovery/schema/HANDOFF-2026-10-04.md T1 s5). No network, no
// model call (the panel runs against a mock chat), no tracked file written (scratch output goes to the
// gitignored work/g0/v3/selftest/). Prints counts and PASS/FAIL lines only, never abstract text.
// Covers: P1 rendering (incl. DISAGREE), P2 items, P3 on its fixed seed (counts, types, sha256, rules),
// the prompts (verbatim from the brief), P4 quote validation and seat handling (abstention, retries,
// stops), every branch of P5 (incl. abstentions and load-bearing items), kappa on a synthetic file
// through annotation/qa_panel/kappa.py, and the P6 metrics / verdict on synthetic verdicts.
//
// usage: node selftest-tf.mjs   -> "selftest PASS" (exit 0) or the failing checks (exit 1)
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { ROOT, SEATS, SEAT_MAXTOK, readJSONL, sha256 } from "./lib.mjs";
import {
  WORK_V3, STAGED_V2, CALIBRATION, CALIBRATION_SHA256, UNSCORED, JUDGE_PROMPT, ARBITER_PROMPT,
  tfItemId, loadAbstracts, makeLabeler, renderForm, renderSlots, buildTFJudgePrompt, buildTFArbiterPrompt,
  unfilledSlots, quoteValid, sanitizeTF, needsArbiter, combineTF,
} from "./v2lib.mjs";
import { buildCalibration, loadInputs, serialise } from "./make-tf-calibration.mjs";
import { renderItems } from "./build-tf-items.mjs";
import { buildPrompts, BRIEF_COMMIT, BRIEF_PATH } from "./make-prompts.mjs";
import { judgeSeat, runItem, makeSpend, newLedger, StopRun, readTemplate } from "./panel-tf.mjs";
import { computeMetrics, kappaPy } from "./metrics-tf.mjs";
import { renderBlock } from "./render-tf.mjs";

const SCRATCH = path.join(WORK_V3, "selftest");
fs.mkdirSync(SCRATCH, { recursive: true });
let fails = 0, checks = 0;
const ok = (cond, name) => { checks++; if (!cond) { fails++; console.log(`FAIL ${name}`); } };
const eq = (a, b, name) => ok(JSON.stringify(a) === JSON.stringify(b), `${name}: got ${JSON.stringify(a)}, want ${JSON.stringify(b)}`);
const throwsCode = async (fn, code, name) => {
  try { await fn(); ok(false, `${name}: no throw`); } catch (e) { ok(e instanceof StopRun && e.code === code, `${name}: got ${e.code ?? e.message}`); }
};

// ---------------- P1 rendering ----------------
eq(renderForm("DISAGREE"), "UNCLASSIFIABLE", "P1 DISAGREE -> UNCLASSIFIABLE");
for (const f of ["ACUTE", "TARDIVE", "UNCLASSIFIABLE", "PERSISTENT_POST_WITHDRAWAL", "MIXED"]) eq(renderForm(f), f, `P1 form ${f} unchanged`);
{
  const nodes = [{ id: "a", label: "Alpha", names_seen: ["alpha x"] }, { id: "b", label: "", names_seen: ["beta y", "beta z"] }, { id: "c", names_seen: [] }];
  const lab = makeLabeler(nodes, (id) => (id === "compound/d" || id === "c" ? `title of ${id}` : null));
  eq(lab("a"), "Alpha", "P1 label first");
  eq(lab("b"), "beta y", "P1 first names_seen second");
  eq(lab("c"), "title of c", "P1 graph title third");
  eq(lab("compound/d"), "title of compound/d", "P1 graph-only node");
  let threw = false; try { lab("missing"); } catch { threw = true; }
  ok(threw, "P1 no label throws");
  const s = renderSlots({ from_id: "a", to_id: "b", relation: "CONTRIBUTES_TO", polarity: "SUPPORTS", perturbation: "DRUG_GIVEN",
    labels: { species: "HUMAN", clinical_form: "DISAGREE" } }, lab);
  eq(s, { EDGE: "Alpha —CONTRIBUTES_TO→ beta y", POLARITY: "SUPPORTS", PERTURBATION: "DRUG_GIVEN", SPECIES: "HUMAN", FORM: "UNCLASSIFIABLE" }, "P1 slots");
}

// ---------------- P3 calibration on its fixed seed ----------------
const inputs = loadInputs();
const calA = buildCalibration(inputs), calB = buildCalibration(loadInputs());
eq(calA.counts, { POS: 24, NEG: 24, KNOWN: 7, pool: 92, pos_and_known: 0 }, "P3 counts");
eq(Object.fromEntries(["DIR", "ENT", "REL", "POL"].map((t) => [t, calA.rows.filter((r) => r.type === t).length])), { DIR: 6, ENT: 6, REL: 6, POL: 6 }, "P3 types");
eq(calA.shortfall, {}, "P3 no shortfall");
eq(sha256(serialise(calA.rows)), CALIBRATION_SHA256, "P3 sha256 = P3 reuse");
ok(serialise(calA.rows) === serialise(calB.rows), "P3 deterministic");
ok(fs.readFileSync(CALIBRATION, "utf8").replace(/\r\n/g, "\n") === serialise(calA.rows), "P3 file on disk = fresh build");
{
  const E = new Map(inputs.edges.map((e) => [e.edge_id, e])), N = new Map(inputs.nodes.map((n) => [n.id, n]));
  const neg = calA.rows.filter((r) => r.set === "NEG"), special = new Set(calA.rows.filter((r) => r.set !== "NEG").map((r) => r.edge_id));
  ok(new Set(neg.map((r) => r.edge_id)).size === 24, "P3 NEG sources distinct");
  ok(neg.every((r) => E.get(r.edge_id).claim_type === "FINDING" && E.get(r.edge_id).polarity === "SUPPORTS" && !special.has(r.edge_id)), "P3 NEG sources FINDING/SUPPORTS, not POS/KNOWN");
  ok(neg.filter((r) => r.type === "DIR").every((r) => E.get(r.edge_id).relation !== "CO_OCCURS_WITH" && r.corrupted.from_id[1] === E.get(r.edge_id).to_id), "P3 DIR rule");
  ok(neg.filter((r) => r.type === "REL").every((r) => ["CO_OCCURS_WITH", "PREDISPOSES_TO", "CONTRIBUTES_TO"].includes(r.corrupted.relation[0]) && r.corrupted.relation[1] === "CAUSES"), "P3 REL rule");
  ok(neg.filter((r) => r.type === "POL").every((r) => r.corrupted.polarity[1] === "CONTRADICTS"), "P3 POL rule");
  ok(neg.filter((r) => r.type === "ENT").every((r) => {
    const [field] = Object.keys(r.corrupted), [was, now] = r.corrupted[field], e = E.get(r.edge_id);
    const t = inputs.text.get(String(e.pmid)), hay = `${t.title} ${t.abstract}`.toLowerCase();
    return field === (e.to_id === "phenotype/akathisia" ? "from_id" : "to_id") && N.get(now).kind === N.get(was).kind
      && !(N.get(now).names_seen ?? []).some((nm) => nm && hay.includes(String(nm).toLowerCase()));
  }), "P3 ENT rule");
  ok(neg.every((r) => r.load_bearing === !!E.get(r.edge_id).load_bearing), "P5 NEG copies load_bearing");
  ok(UNSCORED.every((id) => calA.rows.some((r) => r.item_id === id)), "P3 unscored ids present");
}

// ---------------- P2 items and the prompts ----------------
const edges = readJSONL(path.join(STAGED_V2, "edges.jsonl")), nodes = readJSONL(path.join(STAGED_V2, "nodes.jsonl"));
const text = loadAbstracts();
const { first, repeat } = renderItems(calA.rows, edges, nodes, text);
eq([first.length, repeat.length], [208, 48], "P2 item counts");
ok(first.every((i) => /^X-[0-9a-f]{10}$/.test(i.item_id)), "P2 id format");
ok(edges.every((e) => first.some((i) => i.item_id === tfItemId(e.edge_id) && i.edge_id === e.edge_id)), "P2 one item per staged edge");
eq(first.filter((i) => i.slots.FORM === "DISAGREE").length, 0, "P1 no DISAGREE form shown");
eq(first.filter((i, k) => k < edges.length && edges[k].labels?.clinical_form === "DISAGREE" && i.slots.FORM === "UNCLASSIFIABLE").length, 12, "P1 12 DISAGREE shown as UNCLASSIFIABLE");
{
  const brief = execFileSync("git", ["-C", ROOT, "show", `${BRIEF_COMMIT}:${BRIEF_PATH}`], { encoding: "utf8" });
  const p = buildPrompts(brief);
  ok(readTemplate(JUDGE_PROMPT) === p.judge, "prompts: judge = Appendix A verbatim");
  ok(readTemplate(ARBITER_PROMPT) === p.arbiter, "prompts: arbiter = Appendix A + B verbatim");
  const jt = readTemplate(JUDGE_PROMPT), at = readTemplate(ARBITER_PROMPT);
  const fake = { verdict: "NOT_FAITHFUL", problem: "WRONG_ENTITY", quote: "zz", quote_invalid: true };
  let bad = 0;
  for (const it of first) {
    const jp = buildTFJudgePrompt(jt, it), ap = buildTFArbiterPrompt(at, it, fake, { ...fake, filtered: true });
    if (unfilledSlots(jp).length || unfilledSlots(ap).length || jp.includes(it.edge_id) || jp.includes(it.item_id) || ap.includes(it.edge_id)) bad++;
    if (!jp.includes(`EDGE: ${it.slots.EDGE}\n`) || !jp.includes(`clinical_form=${it.slots.FORM}`)) bad++;
    if (!ap.includes("JUDGE 2: ABSTAINED") || !ap.includes('JUDGE 1: {"verdict":"NOT_FAITHFUL","problem":"WRONG_ENTITY","quote":""}')) bad++;
  }
  eq(bad, 0, "prompts filled, no ids, arbiter shows ABSTAINED and blanks an invalid quote");
}

// ---------------- P4 quote validation ----------------
const TITLE = "Akathisia after drug X: a cohort study", ABS = "We studied 40 patients.  Akathisia rose\nwith dose. No effect of Y was found.";
ok(quoteValid("", TITLE, ABS) && quoteValid(null, TITLE, ABS) && quoteValid(undefined, TITLE, ABS) && quoteValid("   ", TITLE, ABS), "P4 empty quote valid");
ok(quoteValid("Akathisia rose with dose.", TITLE, ABS), "P4 whitespace-collapsed match");
ok(quoteValid("a cohort study", TITLE, ABS), "P4 quote in title");
ok(!quoteValid("akathisia rose with dose.", TITLE, ABS), "P4 case-sensitive");
ok(!quoteValid("a cohort study We studied", TITLE, ABS), "P4 no match across title and abstract");
ok(!quoteValid("Akathisia fell with dose.", TITLE, ABS), "P4 absent quote invalid");
ok(!quoteValid(["We studied 40 patients."], TITLE, ABS), "P4 non-string quote invalid");
eq(sanitizeTF({ verdict: "FAITHFUL", problem: "NONE", quote: "Akathisia rose with dose." }, TITLE, ABS).verdict, "FAITHFUL", "P4 valid quote keeps verdict");
eq(sanitizeTF({ verdict: "FAITHFUL", problem: "NONE", quote: "" }, TITLE, ABS).verdict, "FAITHFUL", "P4 empty quote keeps verdict");
{ const s = sanitizeTF({ verdict: "NOT_FAITHFUL", problem: "WRONG_DIRECTION", quote: "invented sentence here" }, TITLE, ABS);
  eq([s.verdict, s.problem, s.quote_invalid], ["CANNOT_DETERMINE", null, true], "P4 invalid quote -> CANNOT_DETERMINE"); }
eq(sanitizeTF(null, TITLE, ABS).unparseable, true, "P4 null unparseable");
eq(sanitizeTF({ verdict: "SUPPORTED" }, TITLE, ABS).unparseable, true, "P4 verdict outside enum unparseable");
eq(sanitizeTF({ verdict: "NOT_FAITHFUL", problem: "MADE_UP", quote: "" }, TITLE, ABS).problem, null, "P4 problem outside enum -> null");

// ---------------- P5 combination, every branch ----------------
const J = (verdict, problem = null, extra = {}) => ({ verdict, problem, ...extra });
const F = J("FAITHFUL", "NONE"), NF1 = J("NOT_FAITHFUL", "WRONG_DIRECTION"), NF2 = J("NOT_FAITHFUL", "POLARITY_WRONG"), CD = J("CANNOT_DETERMINE"), AB = J("CANNOT_DETERMINE", null, { filtered: true });
const all = [F, NF1, CD, AB];
for (const a of all) for (const b of all) {
  const unanimous = (a.verdict === "FAITHFUL" && b.verdict === "FAITHFUL") || (a.verdict === "NOT_FAITHFUL" && b.verdict === "NOT_FAITHFUL");
  ok(needsArbiter(a, b) === !unanimous, `P5 needsArbiter ${a.verdict}/${b.verdict}`);
}
eq(combineTF(F, F, null, true), { tf_state: "TF_CLEARED", tf_problem: null, arbiter_called: false }, "P5 F+F cleared (even load-bearing)");
eq(combineTF(NF1, NF2, null, false), { tf_state: "TF_REJECTED", tf_problem: "WRONG_DIRECTION", arbiter_called: false }, "P5 NF+NF rejected with J1's problem");
for (const [a, b, tag] of [[F, NF1, "F/NF"], [NF1, F, "NF/F"], [F, CD, "F/CD"], [F, AB, "F/abstain"], [CD, CD, "CD/CD"], [AB, NF1, "abstain/NF"], [CD, AB, "CD/abstain"]]) {
  eq(combineTF(a, b, F, false).tf_state, "TF_CLEARED", `P5 ${tag} arbiter F -> cleared`);
  eq(combineTF(a, b, F, true).tf_state, "TF_INSUFFICIENT", `P5 ${tag} arbiter F, load-bearing -> insufficient`);
  eq(combineTF(a, b, NF2, true), { tf_state: "TF_REJECTED", tf_problem: "POLARITY_WRONG", arbiter_called: true }, `P5 ${tag} arbiter NF -> rejected with arbiter's problem`);
  eq(combineTF(a, b, CD, false).tf_state, "TF_INSUFFICIENT", `P5 ${tag} arbiter CD -> insufficient`);
  eq(combineTF(a, b, AB, false).tf_state, "TF_INSUFFICIENT", `P5 ${tag} arbiter abstained -> insufficient`);
}
{ let threw = false; try { combineTF(F, NF1, null, false); } catch { threw = true; } ok(threw, "P5 split without arbiter throws"); }

// ---------------- P4/P5 through the panel code, against a mock chat ----------------
const item = { item_id: "X-0000000000", set: "STAGED", type: null, edge_id: "E2-test", pmid: "1", load_bearing: false, has_abstract: true,
  title: TITLE, abstract: ABS, slots: { EDGE: "A —CAUSES→ B", POLARITY: "SUPPORTS", PERTURBATION: "DRUG_GIVEN", SPECIES: "HUMAN", FORM: "UNCLASSIFIABLE" } };
const tpl = { judgeTpl: readTemplate(JUDGE_PROMPT), arbiterTpl: readTemplate(ARBITER_PROMPT) };
const SEAT_OF = { cheap: "j1", mid: "j2", frontier: "arbiter" };
const reply = (content, extra = {}) => ({ content, finish: "stop", usage: { prompt_tokens: 1000, completion_tokens: 100 }, ...extra });
const ans = (verdict, problem = "NONE", quote = "") => reply(JSON.stringify({ verdict, problem, quote }));
// script: {j1: [replies...], j2: [...], arbiter: [...]}; a reply may be an Error (thrown) or {model} override.
function mockCtx(script, { pass = "first", cap = 25 } = {}) {
  const calls = [], ledger = newLedger(), q = Object.fromEntries(Object.entries(script).map(([k, v]) => [k, v.slice()]));
  const chat = async (o) => {
    const seat = SEAT_OF[o.tier];
    calls.push({ seat, temperature: o.temperature, maxTokens: o.maxTokens, prompt: o.messages[0].content });
    const r = q[seat].shift();
    if (r === undefined) throw new Error(`mock: no scripted reply for ${seat}`);
    if (r instanceof Error) throw r;
    return { message: { content: r.content }, finishReason: r.finish, usage: r.usage, model: r.model ?? SEATS[seat].model, servedModel: r.served ?? SEATS[seat].model };
  };
  const parseJsonLoose = (t) => { try { return JSON.parse(t); } catch { return null; } };
  return { ctx: { chat, parseJsonLoose, ledger, spend: makeSpend(ledger, cap), rawDir: null, log: () => {}, retryDelayMs: 0, pass, ...tpl }, calls, q };
}
const Q = "Akathisia rose with dose.";
{ // F + F
  const { ctx, calls } = mockCtx({ j1: [ans("FAITHFUL", "NONE", Q)], j2: [ans("FAITHFUL")], arbiter: [] });
  const r = await runItem(ctx, item);
  eq([r.tf_state, r.arbiter_called, calls.length], ["TF_CLEARED", false, 2], "panel F+F");
  ok(calls.every((c) => c.temperature === 0 && c.maxTokens === SEAT_MAXTOK[c.seat]), "panel temperature 0, F5 maxTokens");
  ok(!JSON.stringify(r).includes(Q), "panel verdict row carries no quote");
}
{ // J2 content_filter: abstention, no retry; the arbiter sees ABSTAINED and decides
  const { ctx, calls } = mockCtx({ j1: [ans("FAITHFUL", "NONE", Q)], j2: [reply("", { finish: "content_filter", usage: undefined })], arbiter: [ans("FAITHFUL", "NONE", Q)] });
  const r = await runItem(ctx, item);
  eq([r.j2.filtered, r.j2.attempts, r.j2.verdict, r.arbiter_called, r.tf_state], [true, 1, "CANNOT_DETERMINE", true, "TF_CLEARED"], "panel J2 filtered -> arbiter clears");
  ok(calls.filter((c) => c.seat === "j2").length === 1 && calls.find((c) => c.seat === "arbiter").prompt.includes("JUDGE 2: ABSTAINED"), "panel filtered never retried, arbiter told ABSTAINED");
}
{ // same, load-bearing: the arbiter cannot clear
  const { ctx } = mockCtx({ j1: [ans("FAITHFUL", "NONE", Q)], j2: [reply("", { finish: "content_filter", usage: undefined })], arbiter: [ans("FAITHFUL", "NONE", Q)] });
  eq((await runItem(ctx, { ...item, load_bearing: true })).tf_state, "TF_INSUFFICIENT", "panel J2 filtered, load-bearing -> insufficient");
}
{ // content_filter with partial content is still an abstention
  const { ctx, calls } = mockCtx({ j1: [reply('{"verdict":"FAITH', { finish: "content_filter" })], j2: [ans("NOT_FAITHFUL", "WRONG_ENTITY")], arbiter: [ans("NOT_FAITHFUL", "WRONG_ENTITY")] });
  const r = await runItem(ctx, item);
  eq([r.j1.filtered, r.j1.attempts, r.tf_state, r.tf_problem, calls.length], [true, 1, "TF_REJECTED", "WRONG_ENTITY", 3], "panel J1 filtered -> arbiter rejects");
}
{ // empty transport reply then an answer: one retry
  const { ctx } = mockCtx({ j1: [reply("", { usage: undefined }), ans("NOT_FAITHFUL", "POLARITY_WRONG")], j2: [ans("NOT_FAITHFUL", "WRONG_DIRECTION")], arbiter: [] });
  const r = await runItem(ctx, item);
  eq([r.j1.attempts, r.j1.transport_failed, r.tf_state, r.tf_problem], [2, false, "TF_REJECTED", "POLARITY_WRONG"], "panel empty reply retried once");
}
{ // two empty replies: CANNOT_DETERMINE, transport_failed
  const { ctx } = mockCtx({ j1: [reply("", { usage: undefined }), reply("", { usage: undefined })], j2: [ans("FAITHFUL")], arbiter: [ans("CANNOT_DETERMINE", "NONE")] });
  const r = await runItem(ctx, item);
  eq([r.j1.attempts, r.j1.transport_failed, r.j1.verdict, r.tf_state], [2, true, "CANNOT_DETERMINE", "TF_INSUFFICIENT"], "panel two empty replies -> CD");
}
{ // parse failure twice: CANNOT_DETERMINE (unparseable), exactly two calls
  const { ctx, calls } = mockCtx({ j1: [reply("not json"), reply("{verdict: maybe}")], j2: [ans("FAITHFUL")], arbiter: [ans("NOT_FAITHFUL", "OTHER")] });
  const r = await runItem(ctx, item);
  eq([r.j1.attempts, r.j1.unparseable, calls.filter((c) => c.seat === "j1").length, r.tf_state, r.tf_problem], [2, true, 2, "TF_REJECTED", "OTHER"], "panel parse failure retried once");
}
{ // invalid quote: that seat is CANNOT_DETERMINE (not retried)
  const { ctx, calls } = mockCtx({ j1: [ans("FAITHFUL", "NONE", "a sentence that is not there")], j2: [ans("FAITHFUL")], arbiter: [ans("FAITHFUL")] });
  const r = await runItem(ctx, item);
  eq([r.j1.quote_invalid, r.j1.verdict, r.j1.attempts, r.arbiter_called, r.tf_state, calls.length], [true, "CANNOT_DETERMINE", 1, true, "TF_CLEARED", 3], "panel invalid quote -> CD -> arbiter");
}
{ // exception then answer: one retry
  const { ctx } = mockCtx({ j1: [new Error("socket hang up"), ans("FAITHFUL")], j2: [ans("FAITHFUL")], arbiter: [] });
  const r = await runItem(ctx, item);
  eq([r.j1.attempts, r.tf_state], [2, "TF_CLEARED"], "panel exception retried once");
}
{ const { ctx } = mockCtx({ j1: [new Error("402"), new Error("402")], j2: [], arbiter: [] });
  await throwsCode(() => runItem(ctx, item), "TRANSPORT", "panel exception on the retry stops the run"); }
{ const { ctx } = mockCtx({ j1: [ans("FAITHFUL")], j2: [{ ...ans("FAITHFUL"), served: "anthropic/claude-fable-5.1" }], arbiter: [] });
  await throwsCode(() => runItem(ctx, item), "SEAT_MODEL", "panel wrong served model stops the run"); }
{ const { ctx } = mockCtx({ j1: [ans("FAITHFUL")], j2: [{ ...ans("FAITHFUL"), served: "anthropic/claude-opus-5.5-20260901" }], arbiter: [] });
  eq((await runItem(ctx, item)).tf_state, "TF_CLEARED", "panel dated served model accepted"); }
{ const { ctx, calls } = mockCtx({ j1: [ans("FAITHFUL")], j2: [ans("FAITHFUL")], arbiter: [] }, { cap: 0.05 });
  await throwsCode(() => runItem(ctx, item), "SPEND_CAP", "panel stops at the cap");
  eq(calls.length, 1, "panel cap checked before each call"); }
{ // repeat pass: J1 and J2 only, no final state
  const { ctx, calls } = mockCtx({ j1: [ans("FAITHFUL")], j2: [ans("NOT_FAITHFUL", "OTHER")], arbiter: [] }, { pass: "repeat" });
  const r = await runItem(ctx, item);
  eq([r.tf_state, r.arbiter_called, calls.length], [null, false, 2], "panel repeat pass has no arbiter");
}
{ // no abstract: TF_NO_ABSTRACT, no call
  const { ctx, calls } = mockCtx({ j1: [], j2: [], arbiter: [] });
  const r = await runItem(ctx, { ...item, has_abstract: false, title: "", abstract: "" });
  eq([r.tf_state, calls.length], ["TF_NO_ABSTRACT", 0], "P2 no abstract -> TF_NO_ABSTRACT, no call");
}
{ // spend: ledger at F5 prices
  const { ctx } = mockCtx({ j1: [ans("FAITHFUL")], j2: [ans("FAITHFUL")], arbiter: [] });
  await runItem(ctx, item);
  const want = (1000 * 0.15 + 100 * 0.5) / 1e6 + (1000 * 4 + 100 * 20) / 1e6;
  ok(Math.abs(ctx.ledger.totalCostUsd - want) < 1e-12, "panel ledger at F5 prices");
}

// ---------------- kappa on a synthetic file (annotation/qa_panel/kappa.py) ----------------
{
  const pairs = [["r1", "FAITHFUL", "FAITHFUL"], ["r2", "FAITHFUL", "FAITHFUL"], ["r3", "FAITHFUL", "NOT_FAITHFUL"],
    ["r4", "NOT_FAITHFUL", "NOT_FAITHFUL"], ["r5", "NOT_FAITHFUL", "NOT_FAITHFUL"], ["r6", "CANNOT_DETERMINE", "CANNOT_DETERMINE"]];
  const k = kappaPy(pairs, "synthetic", SCRATCH);
  eq([k.n, k.agree, k.kappa], [6, 5, 0.7391], "kappa.py on a synthetic file = 17/23");
  eq(kappaPy([["a", "FAITHFUL", "FAITHFUL"], ["b", "FAITHFUL", "FAITHFUL"]], "constant", SCRATCH).kappa, null, "kappa undefined when one category");
}

// ---------------- P6 metrics and verdict on synthetic verdicts ----------------
{
  const cal = calA.rows, pos = cal.filter((r) => r.set === "POS"), neg = cal.filter((r) => r.set === "NEG"), known = new Set(cal.filter((r) => r.set === "KNOWN").map((r) => r.item_id));
  const seat = (verdict, filtered = false) => ({ verdict, problem: verdict === "NOT_FAITHFUL" ? "OTHER" : null, filtered });
  const row = (item_id, pass, tf_state, j2f = false) => ({ item_id, pass, tf_state, tf_problem: tf_state === "TF_REJECTED" ? "OTHER" : null,
    j1: seat(tf_state === "TF_CLEARED" ? "FAITHFUL" : "NOT_FAITHFUL"), j2: j2f ? seat("CANNOT_DETERMINE", true) : seat(tf_state === "TF_CLEARED" ? "FAITHFUL" : "NOT_FAITHFUL"),
    arbiter: null, arbiter_called: false });
  const posOther = pos.find((r) => !UNSCORED.includes(r.item_id)).item_id, negDir = neg.find((r) => r.type === "DIR").item_id;
  const state = (id) => (id === UNSCORED[0] ? "TF_REJECTED" : id === posOther ? "TF_INSUFFICIENT" : id === negDir ? "TF_CLEARED"
    : neg.some((r) => r.item_id === id) || known.has(id) ? "TF_REJECTED" : "TF_CLEARED");
  const firstRows = edges.map((e) => row(tfItemId(e.edge_id), "first", state(tfItemId(e.edge_id)))).concat(neg.map((r) => row(r.item_id, "first", state(r.item_id))));
  const repRows = [...pos, ...neg].map((r) => row(r.item_id, "repeat", state(r.item_id), r.item_id === posOther));
  const ledger = { totalCostUsd: 1.23, seats: { j1: { requests: 1, inputTokens: 1, outputTokens: 1, costUsd: 0.23 }, j2: { requests: 1, inputTokens: 1, outputTokens: 1, costUsd: 1 } } };
  const kfn = (p, n) => kappaPy(p, `m-${n}`, SCRATCH);
  const { metrics: m, tf } = computeMetrics({ cal, verdicts: firstRows.concat(repRows), ledger, edges, kappaFn: kfn });
  eq([m.complete, m.TF1.k, m.TF1.n, m.TF1.all_items.k, m.TF2.k, m.TF2.n, m.TF2.all_items.k], [true, 22, 23, 22, 22, 23, 23], "P6 TF1/TF2 scored and all-item values");
  eq([m.TF3.by_type.DIR.k, m.TF3.by_type.DIR.n, m.TF3.by_type.ENT.n, m.TF3.below], [5, 6, 5, []], "P6 TF3 scored per type");
  eq([m.TF4.j1.kappa, m.TF4.pass, m.TF4.j2_abstained_items], [1, true, 1], "P6 TF4");
  eq([m.TF6.pass, m.TF7.not_cleared, m.TF8.all.edges, m.TF8.wing7.edges, m.TF8.persistence.edges], [true, 7, 184, 41, 10], "P6 TF6/TF7/TF8 shapes");
  eq([m.verdict, m.failing_metrics], ["PASS", []], "P6 verdict PASS");
  eq(tf.length, 184, "P6 tf.jsonl one line per staged edge");
  const fail = computeMetrics({ cal, verdicts: firstRows.concat(repRows), ledger: { ...ledger, totalCostUsd: 25.01 }, edges, kappaFn: kfn }).metrics;
  eq([fail.verdict, fail.failing_metrics], ["FAIL", ["TF6"]], "P6 verdict FAIL names TF6");
  const neg2 = firstRows.map((r) => (neg.some((n) => n.item_id === r.item_id) ? { ...r, tf_state: "TF_CLEARED" } : r));
  const fail2 = computeMetrics({ cal, verdicts: neg2.concat(repRows), ledger, edges, kappaFn: kfn }).metrics;
  eq([fail2.failing_metrics, fail2.TF3.below], [["TF2"], ["DIR", "ENT", "POL", "REL"]], "P6 TF2 fail and TF3 types named");
  eq(computeMetrics({ cal, verdicts: firstRows.slice(1).concat(repRows), ledger, edges, kappaFn: kfn }).metrics.verdict, "INCOMPLETE", "P6 incomplete run");
  const block = renderBlock({ ...m, producing_commit: "selftest" });
  ok(block.includes("**Verdict: PASS**") && !/undefined|NaN/.test(block), "render block");
}

console.log(`selftest ${fails ? "FAIL" : "PASS"} (${checks - fails}/${checks} checks)`);
process.exit(fails ? 1 : 0);
