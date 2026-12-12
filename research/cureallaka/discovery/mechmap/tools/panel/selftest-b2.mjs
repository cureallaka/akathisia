// Selftest of panel-b2.mjs, preflight_b2.mjs and b2_guard.mjs (discovery/mechmap/HANDOFF-2026-10-20d T2): a refusal for every
// protection of b2-plan PLAN.md §2's table, every closure of the guard, the preflight's checks, and the in-run stops through
// a stubbed router (HTTP 400 -> BLOCKED_PARAMETER with no request after it; 401/402/BUDGET -> BLOCKED_SYSTEM; S's served
// check -> BLOCKED_ROUTING; the item-level cap -> CAP_REACHED). No network (b2_guard noNetwork; the router is never
// imported), no request, no spend. Writes only under a fresh os.tmpdir() folder, removed at the end; write refusals are
// tried only where the call would fail harmlessly without the guard (an existing target with an exclusive flag, or a
// missing source), and the sealed paths are tested through closedWhy alone, so a broken guard opens nothing sealed.
// Uses the real seats, the RSI-2 items (twin and tracked) and the prompt read-only; prints names, counts and ids only,
// never an item's slot text. Exit 0 when every check passes.
//
//   node discovery/mechmap/tools/panel/selftest-b2.mjs
import { noNetwork, closedWhy } from "./b2_guard.mjs";
import fs, { readFileSync as namedReadFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { ROOT, MM, WORK, readJSONL, fileSha256 } from "./lib.mjs";
import { loadSeats, TASKS, readPrompt, SeatLedger } from "./v2lib.mjs";
import { StopRun } from "./panel-v2.mjs";
import { loadSeats2 } from "./p3blib.mjs";
import { runQueue } from "./panel-p5z.mjs";
import * as B2 from "./panel-b2.mjs";
import * as PF from "./preflight_b2.mjs";

noNetwork();
const REG = path.join(MM, "registry"), RUNS = path.join(MM, "runs");
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), "b2-selftest-"));
let pass = 0, fail = 0;
const failed = [];
async function t(name, fn) {
  try { await fn(); pass++; } catch (e) { fail++; failed.push(name); console.log(`FAIL ${name}: ${String(e?.message ?? e).slice(0, 300)}`); }
}
const ok = (c, msg) => { if (!c) throw new Error(msg ?? "assertion failed"); };
const throwsLike = async (fn, rx, msg) => {
  let err = null;
  try { await fn(); } catch (e) { err = e; }
  ok(err, `${msg ?? "call"}: did not throw`);
  ok(rx.test(String(err.message ?? err)), `${msg ?? "call"}: threw ${String(err.message ?? err).slice(0, 120)}`);
};
const guardErr = /^B2_GUARD evaluation layer: /;
const clone = (o) => JSON.parse(JSON.stringify(o));

// ---------------- A. b2_guard.mjs (ruling 4)
const SEATS1 = path.join(REG, "seats-v1.json"), SEATS2 = path.join(REG, "seats-v2.json"), BRIDGE = path.join(REG, "bridge-v1.json");
const PROMPT = path.join(REG, "prompts", "readout-review-v2.txt");
const ABSENT_SRC = path.join(TMP, "absent-source");
// Each write attempt fails without the guard too (EEXIST on an existing target, or ENOENT on a missing source).
const harmlessWrites = (f) => [
  ["writeFileSync wx", () => fs.writeFileSync(f, "", { flag: "wx" })],
  ["appendFileSync ax", () => fs.appendFileSync(f, "", { flag: "ax" })],
  ["openSync wx", () => fs.openSync(f, "wx")],
  ["openSync O_WRONLY|O_CREAT|O_EXCL", () => fs.openSync(f, fs.constants.O_WRONLY | fs.constants.O_CREAT | fs.constants.O_EXCL)],
  ["mkdirSync", () => fs.mkdirSync(f)],
  ["renameSync onto it", () => fs.renameSync(ABSENT_SRC, f)],
  ["copyFileSync onto it", () => fs.copyFileSync(ABSENT_SRC, f)],
  ["cpSync onto it", () => fs.cpSync(ABSENT_SRC, f)],
  ["linkSync onto it", () => fs.linkSync(ABSENT_SRC, f)],
  ["symlinkSync onto it", () => fs.symlinkSync(ABSENT_SRC, f)],
  ["promises.writeFile wx", () => fs.promises.writeFile(f, "", { flag: "wx" })],
  ["promises.copyFile onto it", () => fs.promises.copyFile(ABSENT_SRC, f)],
];
for (const [label, f] of [["seats-v2.json", SEATS2], ["seats-v1.json", SEATS1], ["bridge-v1.json", BRIDGE], ["prompts/readout-review-v2.txt", PROMPT]]) {
  await t(`guard: ${label} readable (read-only input)`, () => {
    ok(closedWhy(f) === null, "closedWhy says closed");
    ok(fs.readFileSync(f).length > 0, "empty read");
  });
  await t(`guard: ${label} write refused (closedWhy)`, () => ok(/^read-only input /.test(closedWhy(f, true) ?? ""), "not read-only"));
  for (const [how, fn] of harmlessWrites(f)) await t(`guard: ${label} write refused (${how})`, () => throwsLike(fn, guardErr, how));
}
// Every other closure, by closedWhy alone (no fs call on a sealed path).
const CLOSED = [
  ...["vb-v1.json", "vb-v2.json", "controls-v1.json", "c-facts-v1.json", "cutoffs-v1.json", "heldout-rule-v1.json", "newdrugs-v1.json",
    "nulls-v1.json", "thresholds-v1.json", "gate-v2.json", "affinity-v1.jsonl", "seeds-v1.json"].map((n) => path.join(REG, n)),
  path.join(REG, "prompts"), path.join(REG, "prompts", "statement-check-v5.txt"),
  path.join(RUNS, "P5O"), path.join(RUNS, "P5O", "x.json"), path.join(RUNS, "P6", "x.json"), path.join(RUNS, "P0"), path.join(RUNS, "P0", "ledger.json"),
  path.join(RUNS, "P5N", "vb.json"), path.join(RUNS, "B2", "vb.json"), "<work>\\runs\\p6\\x.json",
  "<work>\\x.txt", path.join(ROOT, "data"), path.join(ROOT, "data", "raw", "x.json"),
  path.join(ROOT, "work", "x", "live-1", "account-3.json"), path.join(MM, "work", "live", "account-1.json"),
];
for (const f of CLOSED) await t(`guard: closed ${path.relative(ROOT, f) || f} (read and write)`, () => {
  ok(closedWhy(f) !== null, "read not closed");
  ok(closedWhy(f, true) !== null, "write not closed");
});
const OPEN = [path.join(RUNS, "B2", "ledger.json"), path.join(RUNS, "B2", "review", "verdicts.jsonl"), path.join(REG, "REGISTRATION-B2.json"),
  path.join(RUNS, "RSI-2", "review-items.jsonl"), path.join(WORK, "items", "readout-review-rsi2.jsonl"), path.join(WORK, "b2", "review.heartbeat.json"),
  path.join(WORK, "raw", "b2", "j1", "x.json"), path.join(RUNS, "P3B", "seat-gate.json"), path.join(ROOT, "swarm", "ledger.json")];
for (const f of OPEN) await t(`guard: open ${path.relative(ROOT, f)} (the run's own paths)`, () => ok(closedWhy(f) === null && closedWhy(f, true) === null, "closed"));
// The fs wrappers on closed names that do not exist (without the guard each call is a plain ENOENT).
const ABSENT_CLOSED = [path.join(REG, "c-facts-b2-selftest-absent.json"), path.join(REG, "newdrugs-b2-selftest-absent.json"),
  path.join(REG, "gate-v2-b2-selftest-absent.json"), path.join(REG, "prompts", "b2-selftest-absent.txt")];
for (const f of ABSENT_CLOSED) {
  const n = path.relative(MM, f);
  await t(`guard: readFileSync ${n} refused`, () => throwsLike(() => fs.readFileSync(f), guardErr));
  await t(`guard: existsSync ${n} refused`, () => throwsLike(() => fs.existsSync(f), guardErr));
  await t(`guard: statSync ${n} refused`, () => throwsLike(() => fs.statSync(f), guardErr));
  await t(`guard: createReadStream ${n} refused`, () => throwsLike(() => fs.createReadStream(f), guardErr));
  await t(`guard: promises.readFile ${n} refused`, () => throwsLike(() => fs.promises.readFile(f), guardErr));
  await t(`guard: named-import readFileSync ${n} refused`, () => throwsLike(() => namedReadFileSync(f), guardErr));
}
await t("guard: noNetwork (fetch throws, no request)", () => throwsLike(() => fetch("https://openrouter.ai/api/v1/key"), /^B2_GUARD network$/));

// ---------------- B. start-up checks (cwd, MM_RUN, --name, unknown arguments)
await t("start: root cwd, no MM_RUN, --name review --concurrency 4 accepted", () => ok(B2.startProblems(ROOT, {}, ["--name", "review", "--concurrency", "4"]).length === 0));
await t("start: --dry-run alone accepted", () => ok(B2.startProblems(ROOT, {}, ["--dry-run"]).length === 0));
await t("start: cwd other than the root refused", () => ok(B2.startProblems(MM, {}, ["--dry-run"]).some((s) => /run from the cureallaka root/.test(s))));
await t("start: MM_RUN set refused", () => ok(B2.startProblems(ROOT, { MM_RUN: "P3E" }, ["--dry-run"]).some((s) => /leave MM_RUN unset/.test(s))));
await t("start: --name judging refused", () => ok(B2.startProblems(ROOT, {}, ["--name", "judging"]).some((s) => /--name must be review/.test(s))));
await t("start: --name without a value refused", () => ok(B2.startProblems(ROOT, {}, ["--name"]).some((s) => /--name must be review/.test(s))));
await t("start: unknown argument (--dryrun) refused", () => ok(B2.startProblems(ROOT, {}, ["--dryrun"]).some((s) => /unknown argument/.test(s))));

// ---------------- C. seats (J1, J2, S from seats-v1/seats-v2 read-only; no Fable anywhere)
const seats = loadSeats(), seats2 = loadSeats2();
const cfgs = B2.seatsOf(seats, seats2);
const tiers = B2.tiersOf(seats, cfgs);
await t("seats: J1, J2 and S loaded as PLAN.md §2 names them", () => {
  for (const k of ["j1", "j2", "s"]) ok(cfgs[k]?.model === B2.SEATS_F3[k], `seat ${k}`);
  ok(Object.keys(cfgs).length === 3, "extra seat");
  ok(cfgs.s.tier === "expensive" && !!cfgs.s.providerName, "seat S config");
  ok(new Set(Object.values(cfgs).map((c) => c.tier)).size === 3, "seat tiers not distinct");
});
for (const k of ["j1", "j2", "s"]) {
  await t(`seats: Fable in seat ${k} refused`, () => { const c = clone(cfgs); c[k].model = "x/fable-5-1"; ok(B2.seatProblems(c).some((s) => /Fable/.test(s))); });
  await t(`seats: another model in seat ${k} refused`, () => { const c = clone(cfgs); c[k].model = "x/other"; ok(B2.seatProblems(c).some((s) => /not PLAN\.md/.test(s))); });
  await t(`seats: seat ${k} not loaded refused`, () => { const c = clone(cfgs); delete c[k]; ok(B2.seatProblems(c).some((s) => /not loaded/.test(s))); });
}
await t("seats: an extra seat refused", () => { const c = clone(cfgs); c.arbiter = { model: "openai/x" }; ok(B2.seatProblems(c).some((s) => /not a B2 seat/.test(s))); });
await t("seats: seatsOf throws on a Fable J1 in seats-v1", () => throwsLike(() => { const s = clone(seats); s.seats.j1.model = "z-ai/fable-x"; B2.seatsOf(s, seats2); }, /Fable/));
await t("seats: seatsOf throws on another J2 in seats-v1", () => throwsLike(() => { const s = clone(seats); s.seats.j2.model = "anthropic/other"; B2.seatsOf(s, seats2); }, /not PLAN\.md/));
await t("seats: seatsOf throws when seats-v2 lacks S", () => throwsLike(() => { const s2 = clone(seats2); s2.substitute.candidates = []; B2.seatsOf(seats, s2); }, /not a seats-v2\.json candidate/));
await t("tiers: cheap = J1, mid = J2, expensive = S, no Fable", () => {
  ok(tiers.cheap === cfgs.j1.model && tiers.mid === cfgs.j2.model && tiers.expensive === cfgs.s.model, "tier map");
  ok(B2.tierProblems(tiers).length === 0, "Fable tier");
});
for (const tier of ["cheap", "mid", "frontier", "expensive"])
  await t(`tiers: Fable in router tier ${tier} refused`, () => ok(B2.tierProblems({ ...tiers, [tier]: "anthropic/fable-x" }).length === 1));
const fakeRouter = (over = {}) => ({ TIERS: { ...Object.fromEntries(Object.entries(tiers).map(([k, m]) => [k, { model: m }])), ...over } });
await t("router: tiers as set accepted (each seat's tier carries its model)", () => ok(B2.routerProblems(fakeRouter(), tiers, cfgs).length === 0));
await t("router: a tier other than the one set refused", () => ok(B2.routerProblems(fakeRouter({ mid: { model: "x/y" } }), tiers, cfgs).length >= 1));
await t("router: a Fable tier in the router refused", () => ok(B2.routerProblems(fakeRouter({ extra: { model: "x/fable-y" } }), tiers, cfgs).some((s) => /Fable/.test(s))));

// ---------------- D. items (the tracked set, P2 and P3)
const items = readJSONL(B2.ITEMS_FILE), tracked = readJSONL(B2.TRACKED_FILE);
await t("items: the twin equals runs/RSI-2/review-items.jsonl (3559, order, task, slots)", () => ok(B2.itemsMismatch(items, tracked) === null, B2.itemsMismatch(items, tracked)));
const mutate = (fn) => { const a = items.map((x) => ({ ...x, slots: { ...x.slots } })), b = tracked.map((x) => ({ ...x })); fn(a, b); return B2.itemsMismatch(a, b); };
const firstPhraseChange = items.findIndex((x, i) => i && x.phrase !== items[i - 1].phrase);
const MUTATIONS = [
  ["one item dropped", (a) => a.pop(), /items vs/],
  ["one item dropped from both", (a, b) => { a.pop(); b.pop(); }, /not F1's 3559/],
  ["two items swapped", (a) => { [a[firstPhraseChange - 1], a[firstPhraseChange]] = [a[firstPhraseChange], a[firstPhraseChange - 1]]; }, /differs/],
  ["an id changed", (a) => { a[7].item_id += "x"; }, /item_id differs/],
  ["a construct changed", (a) => { a[7].construct += "x"; }, /construct differs/],
  ["a task changed", (a) => { a[7].task = "statement-check-v5"; }, /task/],
  ["slot MEASURE changed", (a) => { a[7].slots.MEASURE += "x"; }, /MEASURE is not the phrase/],
  ["a construct's slots changed", (a) => { a[7].slots.CONSTRUCT_DEFINITION += "x"; }, /construct slots differ/],
  ["an extra slot", (a) => { a[7].slots.EXTRA = "x"; }, /slots /],
  ["an id repeated", (a, b) => { a[8].item_id = a[7].item_id; b[8].item_id = b[7].item_id; }, /repeated/],
  ["a phrase's items not together", (a, b) => { const p = a[0].phrase, L = a.length - 1; a[L].phrase = p; a[L].slots.MEASURE = p; b[L].phrase = p; }, /not together/],
];
for (const [label, fn, rx] of MUTATIONS) await t(`items: ${label} refused`, () => { const m = mutate(fn); ok(m && rx.test(m), `got ${m}`); });

// ---------------- E. refusals (cap = C, concurrency, no resume, live pids), on temp paths
const tpl = readPrompt(TASKS[B2.TASK].prompt);
const pathsIn = (dir) => ({ ledger: path.join(dir, "runs", "ledger.json"), verdicts: path.join(dir, "runs", "review", "verdicts.jsonl"),
  runJson: path.join(dir, "runs", "review", "run.json"), heartbeat: path.join(dir, "work", "b2", "review.heartbeat.json"), raw: path.join(dir, "work", "raw", "b2"),
  work: path.join(dir, "work") });
let nDir = 0;
const freshDir = () => { const d = path.join(TMP, `d${nDir++}`); fs.mkdirSync(path.join(d, "work"), { recursive: true }); return d; };
const realCtx = (ledgerFile) => { const ledger = new SeatLedger(ledgerFile); return { seats, ledger, task: B2.TASK, phase: B2.RUN, cap: B2.capOf(ledger), cfgs, tpl }; };
await t("refusals: none on a clean state (items, seats, tiers, cap = C, concurrency 4)", () => {
  const d = freshDir(), P = pathsIn(d), r = B2.refusals(realCtx(P.ledger), items, tracked, 4, tiers, P);
  ok(r.length === 0, r.join(" | "));
});
for (const c of [3, 8, NaN]) await t(`refusals: --concurrency ${c} refused`, () => {
  const d = freshDir(), P = pathsIn(d);
  ok(B2.refusals(realCtx(P.ledger), items, tracked, c, tiers, P).some((s) => /registered concurrency is 4/.test(s)));
});
await t("cap: capOf = C on an empty B2 ledger; box minus other phases otherwise", () => {
  const l = new SeatLedger(path.join(TMP, "cap-ledger.json"));
  ok(B2.capOf(l) === 10, "empty");
  l.phase("other").costUsd = 1;
  ok(Math.abs(B2.capOf(l) - 9) < 1e-12, "9");
  l.phase("other").costUsd = 12;
  ok(B2.capOf(l) === 0, "0");
  l.data.phases = { review: { costUsd: 4 } };
  ok(B2.capOf(l) === 10, "own phase does not lower the cap");
});
await t("cap: a cap other than C refused (box B2 minus another phase)", () => {
  const d = freshDir(), P = pathsIn(d), ctx = realCtx(P.ledger);
  ctx.ledger.phase("other").costUsd = 1; ctx.cap = B2.capOf(ctx.ledger);
  ok(B2.refusals(ctx, items, tracked, 4, tiers, P).some((s) => /is not C \$10/.test(s)));
});
await t("cap: C = box B2 = $10 and the preflight's threshold is C", () => ok(B2.CAP === 10 && B2.BOX_B2 === 10 && PF.CAP_USD === B2.CAP));
for (const k of ["ledger", "verdicts", "runJson", "heartbeat", "raw"]) await t(`no resume: ${k} existing refused`, () => {
  const d = freshDir(), P = pathsIn(d);
  if (k === "raw") fs.mkdirSync(P.raw, { recursive: true });
  else { fs.mkdirSync(path.dirname(P[k]), { recursive: true }); fs.writeFileSync(P[k], "{}\n"); }
  const ctx = realCtx(path.join(d, "unused-ledger.json"));
  ok(B2.refusals(ctx, items, tracked, 4, tiers, P).some((s) => /never resumes after a stop without the owner/.test(s)));
});
const alivePid = process.ppid, deadPid = 4194303;
for (const where of ["panel-b1.pid", "panel-b3.pid", "panel-b2.pid", "b1/judging.pid", "b2/x.pid", "b3/x.pid"]) await t(`live pid: ${where} naming a live process refused`, () => {
  const d = freshDir(), P = pathsIn(d), f = path.join(P.work, where);
  fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, String(alivePid));
  ok(B2.refusals(realCtx(P.ledger), items, tracked, 4, tiers, P).some((s) => /another heavy process is alive/.test(s)));
});
await t("live pid: a dead pid or this process's own pid is not a refusal", () => {
  const d = freshDir(), P = pathsIn(d);
  fs.writeFileSync(path.join(P.work, "dead.pid"), String(deadPid)); fs.writeFileSync(path.join(P.work, "self.pid"), String(process.pid));
  ok(B2.livePids(P.work).length === 0, "counted");
});
await t("refusals: a seat or tier problem in the context refused", () => {
  const d = freshDir(), P = pathsIn(d), ctx = realCtx(P.ledger);
  ctx.cfgs = { ...cfgs, s: { ...cfgs.s, model: "google/fable-x" } };
  ok(B2.refusals(ctx, items, tracked, 4, { ...tiers, expensive: "google/fable-x" }, P).filter((s) => /Fable/.test(s)).length === 2);
});
await t("refusals: an item mismatch refused", () => {
  const d = freshDir(), P = pathsIn(d);
  ok(B2.refusals(realCtx(P.ledger), items.slice(1), tracked, 4, tiers, P).some((s) => /^items: /.test(s)));
});
await t("refusals: the real run paths (PATHS) give none today (no B2 ledger, verdicts, run.json, heartbeat, raw; no live pid)", () => {
  const r = B2.refusals(realCtx(path.join(TMP, "unused.json")), items, tracked, 4, tiers);
  ok(r.length === 0, r.join(" | "));
});

// ---------------- F. registration (P4), on temp records (the real REGISTRATION-B2.json is T3's)
const regFile = (rec) => { const f = path.join(TMP, `reg${nDir++}.json`); fs.writeFileSync(f, JSON.stringify(rec)); return f; };
const present = B2.MUST_REGISTER.filter((p) => fs.existsSync(path.join(ROOT, p)));
const hashes = Object.fromEntries(present.map((p) => [p, fileSha256(path.join(ROOT, p))]));
await t("registration: absent refused", () => ok(/absent: register before any request/.test(B2.registrationProblems(path.join(TMP, "absent.json"))[0] ?? "")));
await t("registration: another stage refused", () => ok(B2.registrationProblems(regFile({ stage: "B1", files: hashes }), present).some((s) => /stage is B1/.test(s))));
await t("registration: every MUST_REGISTER file required", () => ok(B2.registrationProblems(regFile({ stage: "B2", files: {} })).filter((s) => /is not registered/.test(s)).length === B2.MUST_REGISTER.length));
await t("registration: a file changed since registration refused", () => {
  const p = "discovery/mechmap/registry/seats-v1.json";
  ok(B2.registrationProblems(regFile({ stage: "B2", files: { ...hashes, [p]: "0".repeat(64) } }), present).some((s) => s === `${p} changed since registration`));
});
await t("registration: a listed file missing refused", () => ok(B2.registrationProblems(regFile({ stage: "B2", files: { ...hashes, "discovery/mechmap/tools/absent-b2.py": "0".repeat(64) } }), present).some((s) => /absent-b2\.py changed since registration/.test(s))));
await t("registration: a record of the present files, unchanged, accepted", () => { const r = B2.registrationProblems(regFile({ stage: "B2", files: hashes }), present); ok(r.length === 0, r.join(" | ")); });
await t("registration: today only T3's two files are missing from MUST_REGISTER (b2_readout.py, b2-readout-v1.json)", () => {
  const missing = B2.MUST_REGISTER.filter((p) => !present.includes(p)).map((p) => path.basename(p)).sort().join(",");
  ok(missing === "b2-readout-v1.json,b2_readout.py", `missing ${missing}`);
});

// ---------------- G. the stubbed router (no network): the readout rule, D-098's 400 stop and the other in-run stops
const TPL = "{{MEASURE}}{{CONSTRUCT_NAME}}|{{CONSTRUCT_DEFINITION}}";
const syn = (i) => { const id = `B2T-${String(i).padStart(2, "0")}`; return { item_id: id, task: B2.TASK, phrase: `p${i}`, construct: "c1", slots: { MEASURE: `ITEM:${id}|`, CONSTRUCT_NAME: "n", CONSTRUCT_DEFINITION: "d" } }; };
const seatOfTier = Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [c.tier, k]));
const priced = (c) => (100 * c.priceIn + 10 * c.priceOut) / 1e6;
const answer = (seat, verdict, over = {}) => ({ message: { content: JSON.stringify({ verdict, problem: "NONE" }) }, finishReason: "stop",
  usage: { prompt_tokens: 100, completion_tokens: 10, cost: priced(cfgs[seat]) }, servedModel: cfgs[seat].model, servedProvider: cfgs[seat].providerName ?? "stub", ...over });
const filtered = (seat) => ({ message: { content: "" }, finishReason: "content_filter", usage: { prompt_tokens: 100, completion_tokens: 0, cost: 0 },
  servedModel: cfgs[seat].model, servedProvider: cfgs[seat].providerName ?? "stub" });
const parseJsonLoose = (s) => { try { return JSON.parse(s); } catch { return null; } };
let nCtx = 0;
function stubCtx(plan) {
  const dir = path.join(TMP, `stub${nCtx++}`);
  fs.mkdirSync(path.join(dir, "out"), { recursive: true });
  const ctx = { mode: "panel", seats, ledger: new SeatLedger(path.join(dir, "ledger.json")), task: B2.TASK, phase: B2.RUN, cap: B2.CAP, cfgs,
    tpl: TPL, outPath: path.join(dir, "out", "verdicts.jsonl"), rawBase: path.join(dir, "raw"), guard: B2.makeGuard(), parseJsonLoose, noSignal: true };
  const st = { calls: [], afterHit: 0 };
  ctx.chat = async (opts) => {
    if (ctx.guard.hit) st.afterHit++;
    const m = /ITEM:([^|]+)\|/.exec(opts.messages?.[0]?.content ?? "");
    const id = m ? m[1] : "?", seat = seatOfTier[opts.tier] ?? "?";
    st.calls.push({ id, seat });
    await new Promise((r) => setImmediate(r));
    const a = plan(id, seat);
    if (a instanceof Error) throw a;
    return a;
  };
  const rows = () => (fs.existsSync(ctx.outPath) ? readJSONL(ctx.outPath) : []);
  return { ctx, st, rows };
}
const callsOf = (st, id, seat) => st.calls.filter((c) => c.id === id && (!seat || c.seat === seat)).length;

await t("stub: the readout rule (J1 all; J2 on J1's direction answers; S on J2's content-filter abstentions)", async () => {
  const want = { "B2T-00": ["SAME_DIRECTION", "SAME_DIRECTION"], "B2T-01": ["NOT_A_MEASURE"], "B2T-02": ["OPPOSITE_DIRECTION", "FILTER", "OPPOSITE_DIRECTION"],
    "B2T-03": ["OPPOSITE_DIRECTION", "SAME_DIRECTION"], "B2T-04": ["CANNOT_DETERMINE"], "B2T-05": ["SAME_DIRECTION", "FILTER", "SAME_DIRECTION"] };
  const { ctx, st, rows } = stubCtx((id, seat) => {
    const v = want[id][{ j1: 0, j2: 1, s: 2 }[seat]];
    return v === "FILTER" ? filtered(seat) : answer(seat, v);
  });
  await runQueue(ctx, [0, 1, 2, 3, 4, 5].map(syn), B2.runItemB2, { concurrency: 1 });
  const r = rows();
  ok(r.map((x) => x.final_state).join(",") === "ENTERED,NOT_ENTERED,ENTERED,NOT_ENTERED,NOT_ENTERED,ENTERED", r.map((x) => x.final_state).join(","));
  ok(r.map((x) => x.direction ?? "-").join(",") === "SAME_DIRECTION,-,OPPOSITE_DIRECTION,-,-,SAME_DIRECTION", "directions");
  ok(r.every((x) => x.rule === B2.RULE && x.task === B2.TASK), "rule/task");
  ok(callsOf(st, "B2T-01", "j2") === 0 && callsOf(st, "B2T-04", "j2") === 0, "J2 called on a non-direction answer");
  ok(callsOf(st, "B2T-00", "s") === 0 && callsOf(st, "B2T-03", "s") === 0, "S called without a J2 filter");
  ok(callsOf(st, "B2T-02", "s") === 1 && callsOf(st, "B2T-05", "s") === 1, "S not called on J2's filter");
  ok(st.calls.length === 12 && ctx.ledger.phase(B2.RUN).calls === 12, `calls ${st.calls.length}`);
  ok(ctx.ledger.spent(B2.RUN) > 0 && ctx.ledger.spent(B2.RUN) <= B2.CAP, "spend");
  ok(r.every((x) => !("phrase" in x) && !("slots" in x)), "a verdict row carries item text");
});
await t("stub 400 (J1, concurrency 1): BLOCKED_PARAMETER, the retry refused without a request, its row and later items not written", async () => {
  const { ctx, st, rows } = stubCtx((id, seat) => (id === "B2T-02" ? new Error("OpenRouter 400 invalid request") : answer(seat, "NOT_A_MEASURE")));
  await throwsLike(() => runQueue(ctx, [0, 1, 2, 3, 4].map(syn), B2.runItemB2, { concurrency: 1 }), /^BLOCKED_PARAMETER: /);
  ok(rows().map((x) => x.item_id).join(",") === "B2T-00,B2T-01", rows().map((x) => x.item_id).join(","));
  ok(callsOf(st, "B2T-02") === 1 && callsOf(st, "B2T-03") === 0 && callsOf(st, "B2T-04") === 0 && st.afterHit === 0, "a request after the 400");
  ok(ctx.guard.hit === `tier ${cfgs.j1.tier}`, `hit ${ctx.guard.hit}`);
});
await t("stub 400 (J2): BLOCKED_PARAMETER, no row, J2 called once", async () => {
  const { ctx, st, rows } = stubCtx((id, seat) => (seat === "j2" ? new Error("OpenRouter 400 bad max_tokens") : answer(seat, "SAME_DIRECTION")));
  await throwsLike(() => B2.runItemB2(ctx, syn(0)), /^BLOCKED_PARAMETER: /);
  ok(rows().length === 0 && callsOf(st, "B2T-00", "j2") === 1 && st.afterHit === 0);
});
await t("stub 400 (S, no parameter named): BLOCKED_PARAMETER, not ROUTING; no row", async () => {
  const { ctx, st, rows } = stubCtx((id, seat) => (seat === "s" ? new Error("OpenRouter 400 bad request") : seat === "j2" ? filtered(seat) : answer(seat, "SAME_DIRECTION")));
  await throwsLike(() => B2.runItemB2(ctx, syn(0)), /^BLOCKED_PARAMETER: /);
  ok(rows().length === 0 && callsOf(st, "B2T-00", "s") === 1 && st.afterHit === 0);
});
await t("stub 400 (concurrency 4): BLOCKED_PARAMETER, no request after the guard knows, no row of the item that met it", async () => {
  const { ctx, st, rows } = stubCtx((id, seat) => (id === "B2T-03" ? new Error("OpenRouter 400 x") : answer(seat, "SAME_DIRECTION")));
  await throwsLike(() => runQueue(ctx, [0, 1, 2, 3, 4, 5, 6, 7].map(syn), B2.runItemB2, { concurrency: 4 }), /^BLOCKED_PARAMETER: /);
  const r = rows();
  ok(st.afterHit === 0, `${st.afterHit} requests after the hit`);
  ok(!r.some((x) => x.item_id === "B2T-03"), "the 400 item has a row");
  ok(r.every((x) => callsOf(st, x.item_id, "j1") === 1 && callsOf(st, x.item_id, "j2") === 1), "a written row with a refused call");
  ok(r.length < 8, "all rows written");
});
await t("stub 400: after it, a new item starts no request (BLOCKED_PARAMETER at once)", async () => {
  const { ctx, st } = stubCtx(() => new Error("OpenRouter 400 x"));
  await throwsLike(() => B2.runItemB2(ctx, syn(0)), /^BLOCKED_PARAMETER: /);
  const n = st.calls.length;
  await throwsLike(() => B2.runItemB2(ctx, syn(1)), /^BLOCKED_PARAMETER: HTTP 400 met/);
  ok(st.calls.length === n && n === 1, `calls ${n} -> ${st.calls.length}`);
});
for (const [label, msg] of [["402", "OpenRouter 402 Payment Required"], ["401", "OpenRouter 401 Unauthorized"], ["BUDGET EXHAUSTED", "BUDGET EXHAUSTED: tier mid"]])
  await t(`stub ${label} (J1): BLOCKED_SYSTEM, no retry, no row`, async () => {
    const { ctx, st, rows } = stubCtx(() => new Error(msg));
    await throwsLike(() => runQueue(ctx, [0, 1].map(syn), B2.runItemB2, { concurrency: 1 }), /^BLOCKED_SYSTEM: /);
    ok(rows().length === 0 && st.calls.length === 1 && !ctx.guard.hit);
  });
await t("stub S served check failed (provider): BLOCKED_ROUTING, call void, no row", async () => {
  const { ctx, rows } = stubCtx((id, seat) => (seat === "s" ? answer(seat, "SAME_DIRECTION", { servedProvider: "Other" }) : seat === "j2" ? filtered(seat) : answer(seat, "SAME_DIRECTION")));
  await throwsLike(() => B2.runItemB2(ctx, syn(0)), /^BLOCKED_ROUTING: .*served check failed/);
  ok(rows().length === 0 && ctx.ledger.phase(B2.RUN).void_calls === 1);
});
await t("stub S served check failed (model): BLOCKED_ROUTING", async () => {
  const { ctx } = stubCtx((id, seat) => (seat === "s" ? answer(seat, "SAME_DIRECTION", { servedModel: "google/other" }) : seat === "j2" ? filtered(seat) : answer(seat, "SAME_DIRECTION")));
  await throwsLike(() => B2.runItemB2(ctx, syn(0)), /^BLOCKED_ROUTING: /);
});
await t("item-level cap: spent + the item's worst case above C stops intake (CAP_REACHED) before any request", async () => {
  const { ctx, st } = stubCtx((id, seat) => answer(seat, "SAME_DIRECTION"));
  ctx.ledger.phase(B2.RUN).costUsd = B2.CAP - B2.itemWorst(ctx, syn(0)) + 1e-6;
  await throwsLike(() => B2.runItemB2(ctx, syn(0)), /^CAP_REACHED: /);
  ok(st.calls.length === 0, "a request was sent");
});
await t("item-level cap: exactly at C - worst case the item starts", async () => {
  const { ctx, st } = stubCtx((id, seat) => answer(seat, "NOT_A_MEASURE"));
  ctx.ledger.phase(B2.RUN).costUsd = B2.CAP - B2.itemWorst(ctx, syn(0));
  const row = await B2.runItemB2(ctx, syn(0));
  ok(row.final_state === "NOT_ENTERED" && st.calls.length === 1);
});

// ---------------- H. preflight_b2.mjs's checks (pure; main is never run here)
const K = (status, data) => ({ status, json: data === undefined ? null : { data } });
const PRE = [
  ["key 200, limit null", PF.checkKey(K(200, { limit_remaining: null })), null],
  ["key 200, limit = C", PF.checkKey(K(200, { limit_remaining: 10 })), null],
  ["key 200, limit below C", PF.checkKey(K(200, { limit_remaining: 9.99 })), "key"],
  ["key 401", PF.checkKey(K(401)), "key"], ["key 403", PF.checkKey(K(403)), "key"], ["key 402", PF.checkKey(K(402)), "credits"],
  ["key 500", PF.checkKey(K(500)), "key"], ["key no answer", PF.checkKey(K(0)), "key"],
  ["key field missing", PF.checkKey(K(200, {})), "key"], ["key limit not a number", PF.checkKey(K(200, { limit_remaining: "10" })), "key"],
  ["credits remaining = C", PF.checkCredits(K(200, { total_credits: 20, total_usage: 10 })), null],
  ["credits remaining below C", PF.checkCredits(K(200, { total_credits: 20, total_usage: 10.01 })), "credits"],
  ["credits 401", PF.checkCredits(K(401)), "key"], ["credits 403", PF.checkCredits(K(403)), "key"], ["credits 402", PF.checkCredits(K(402)), "credits"],
  ["credits 500", PF.checkCredits(K(500)), "credits"], ["credits fields missing", PF.checkCredits(K(200, { total_credits: 20 })), "credits"],
];
for (const [label, got, want] of PRE) await t(`preflight: ${label} -> ${want ?? "OK"}`, () => ok((got?.[0] ?? null) === want, `got ${got?.[0] ?? null}`));
await t("preflight: exit codes key 3, credits 4; endpoints are the two GETs", () => ok(PF.EXIT.key === 3 && PF.EXIT.credits === 4 && Object.keys(PF.ENDPOINTS).join(",") === "key,credits"));

// ---------------- I. what T4's dry run will price (numbers only; no registration read)
const ctxI = { cfgs, tpl };
const wc = B2.worstOf(ctxI, items);
console.log(JSON.stringify({ items: items.length, phrases: new Set(items.map((x) => x.phrase)).size, constructs: new Set(items.map((x) => x.construct)).size,
  first_item: items[0].item_id, last_item: items.at(-1).item_id, seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])),
  prompt_sha256: fileSha256(PROMPT), worst_case_usd_all_seats_every_item: Math.round(wc.worst * 100) / 100,
  worst_case_usd_per_item: Math.round(wc.w * 1e4) / 1e4, worst_case_usd_max_item: Math.round(wc.max * 1e4) / 1e4,
  planning_usd_not_a_check: Math.round(wc.planning * 100) / 100, cap_c: B2.CAP }));

fs.rmSync(TMP, { recursive: true, force: true });
console.log(`SELFTEST b2: ${pass}/${pass + fail} PASS${fail ? `; FAILED: ${failed.join(" | ")}` : ""}`);
process.exitCode = fail ? 1 : 0;
