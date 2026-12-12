// The P3b panel driver (discovery/mechmap/HANDOFF-2026-10-06d P1, P4, P5, P7, P8). MM_RUN=P3B only. J1 and J2 from
// registry/seats-v1.json through panel-v2.mjs's judgeSeat (unchanged); seat S from registry/seats-v2.json through
// p3blib.mjs. Seat ledger runs/P3B/ledger.json, one phase per run; box A3 sub-caps:
//   seat-gate --candidate <model>  S only, on P3a's 60 calibration v5 + 24 R3 diagnostic items (work/items/seat-gate.jsonl,
//                                  prompts and slots unchanged); phase seat-gate:<model>; both candidates together $4
//   readout-review-v2              J1 on every item; J2 on J1's SAME_DIRECTION / OPPOSITE_DIRECTION answers; S on J2's
//                                  content-filter abstentions; $3
//   r3-s28                         S only, on P3a's 28 J2-filtered R3 items (P3a item ids and slots); CLEARED when J1's
//                                  recorded verdict and S's are SUPPORTED; shares $15 with r3b-judging
//   r3b-judging                    J1 and J2, S on J2's abstentions (CLEARED only when J1 and J2, or J1 and S in J2's
//                                  place, return SUPPORTED); items in P7's order, so a cap stop leaves the later ones; $15
//   r3b-diagnostic                 as r3b-judging; $1
// S is runs/P3B/seat-gate.json `selected`; when it is NONE, J2's abstentions stay NOT_CLEARED and r3-s28 does not run.
// Verdict tables (ids, enums, hashes, costs; no text) under runs/P3B/; raw answers under work/raw/p3b-<run>/ (gitignored).
// One panel at a time: refuses to start while work/panel-p5x.pid, work/panel-p3a.pid or another mechmap panel pid is
// alive; while running it writes its pid to work/panel-p3b.pid and work/panel-p3a.pid (P5x checks only the latter) and
// removes both at the end. No seat may be a Fable model.
//
// Run from the cureallaka root:
//   MM_RUN=P3B node discovery/mechmap/tools/panel/panel-p3b.mjs --name <run> [--candidate <model>] [--concurrency 4] [--dry-run]
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { ROOT, WORK, ITEMS_DIR, RAW_DIR, RUNS, RUN_NAME, REGISTRY, ROUTER_MJS, readJSON, readJSONL } from "./lib.mjs";
import { loadSeats, seatConfig, TASKS, readPrompt, buildPrompt, SeatLedger, quoteSha } from "./v2lib.mjs";
import { judgeSeat, StopRun } from "./panel-v2.mjs";
import { runQueueP3a } from "./panel-p3a.mjs";
import { loadSeats2, seatSConfig, judgeSeatS, seatRow, abstainedS, bothJudgesS, enteredDirection } from "./p3blib.mjs";

// Box A3 (HANDOFF-2026-10-06d §1.4); each cap is checked against the registry where the registry states one.
export const BOX_A3 = { "seat-gate": 4, "readout-review-v2": 3, r3b: 15, "r3b-diagnostic": 1 };

export function runSpecs(reg = REGISTRY) {
  const s2 = readJSON(path.join(reg, "seats-v2.json")), rd2 = readJSON(path.join(reg, "r3-readouts-v2.json"));
  const va6 = readJSON(path.join(reg, "va-v6.json")), sl = readJSON(path.join(reg, "r3-slice-v1.json"));
  if (s2.substitute.gate.cap_usd !== BOX_A3["seat-gate"]) throw new Error("seat-gate cap: seats-v2.json vs box A3");
  if (rd2.extension.cap_usd !== BOX_A3["readout-review-v2"]) throw new Error("readout-review-v2 cap: r3-readouts-v2.json vs box A3");
  if (va6.r3_specificity_diagnostic.cap_usd !== BOX_A3["r3b-diagnostic"]) throw new Error("diagnostic cap: va-v6.json vs box A3");
  if (sl.caps_usd.r3_judging !== BOX_A3.r3b) throw new Error("R3 judging cap: r3-slice-v1.json vs box A3");
  return {
    "seat-gate": { task: "statement-check-v5", items: "seat-gate", mode: "s-only", box: "seat-gate", shared: (m, c) => c.filter((x) => x !== m).map((x) => `seat-gate:${x}`) },
    "readout-review-v2": { task: "readout-review-v2", items: "readout-review-v2", mode: "readout", box: "readout-review-v2", out: "readout-review" },
    "r3-s28": { task: "statement-check-v5", items: "r3-s28", mode: "s28", box: "r3b", sharedPhases: ["r3b-judging"], out: "r3-s28" },
    "r3b-judging": { task: "statement-check-v5", items: "r3b-judging", mode: "both-s", box: "r3b", sharedPhases: ["r3-s28"], out: "r3-judging" },
    "r3b-diagnostic": { task: "statement-check-v5", items: "r3b-diagnostic", mode: "both-s", box: "r3b-diagnostic", out: "r3-diagnostic" },
  };
}

const round6 = (x) => Math.round((x ?? 0) * 1e6) / 1e6;

// ---------------- one item per mode
export async function runSOnly(ctx, item) {
  const prompt = buildPrompt(ctx.task, item, ctx.tpl);
  const s = await judgeSeatS(ctx, item, prompt);
  return { item_id: item.item_id, task: ctx.task, set: item.set ?? null, s: seatRow(ctx.task, s), abstained: abstainedS(s),
    cost_usd: round6(s.meta.cost_usd) };
}

export async function runS28(ctx, item) {
  const prompt = buildPrompt(ctx.task, item, ctx.tpl);
  const s = await judgeSeatS(ctx, item, prompt);
  const final_state = item.j1_recorded === "SUPPORTED" && s.s.verdict === "SUPPORTED" ? "CLEARED" : "NOT_CLEARED";
  return { item_id: item.item_id, task: ctx.task, stmt_id: item.stmt_id ?? null, pmid: item.pmid ?? null,
    j1_recorded: item.j1_recorded ?? null, s: seatRow(ctx.task, s), abstained: abstainedS(s), rule: "j1-recorded-and-s",
    final_state, problems: [item.j1_problem ?? null, s.s.problem ?? null], cost_usd: round6(s.meta.cost_usd) };
}

export async function runBothS(ctx, item) {
  const prompt = buildPrompt(ctx.task, item, ctx.tpl);
  const j1 = await judgeSeat(ctx, "j1", item, prompt);
  const j2 = await judgeSeat(ctx, "j2", item, prompt);
  const s = j2.meta.filtered && ctx.cfgs.s ? await judgeSeatS(ctx, item, prompt) : null;
  const final_state = bothJudgesS(j1.s, j2, s?.s);
  let quote_sha256 = null;
  if (final_state === "CLEARED") for (const x of [j1, j2, s]) if (x && !x.s.quote_invalid && quoteSha(x.s.quote)) { quote_sha256 = quoteSha(x.s.quote); break; }
  return { item_id: item.item_id, task: ctx.task, stmt_id: item.stmt_id ?? null, pmid: item.pmid ?? null, group: item.group ?? null,
    type: item.type ?? null, j1: seatRow(ctx.task, j1), j2: seatRow(ctx.task, j2), s: seatRow(ctx.task, s), s_called: !!s,
    rule: "both-judges-s", final_state, problems: [j1.s.problem ?? null, (s ? s.s.problem : j2.s.problem) ?? null], quote_sha256,
    cost_usd: round6((j1.meta.cost_usd ?? 0) + (j2.meta.cost_usd ?? 0) + (s?.meta.cost_usd ?? 0)) };
}

export async function runReadout(ctx, item) {
  const prompt = buildPrompt(ctx.task, item, ctx.tpl);
  const j1 = await judgeSeat(ctx, "j1", item, prompt);
  const j2 = ["SAME_DIRECTION", "OPPOSITE_DIRECTION"].includes(j1.s.raw) ? await judgeSeat(ctx, "j2", item, prompt) : null;
  const s = j2 && j2.meta.filtered && ctx.cfgs.s ? await judgeSeatS(ctx, item, prompt) : null;
  const direction = enteredDirection(j1.s, j2, s?.s);
  return { item_id: item.item_id, task: ctx.task, j1: seatRow(ctx.task, j1), j2: seatRow(ctx.task, j2), s: seatRow(ctx.task, s),
    rule: "readout-v2", final_state: direction ? "ENTERED" : "NOT_ENTERED", direction,
    cost_usd: round6((j1.meta.cost_usd ?? 0) + (j2?.meta.cost_usd ?? 0) + (s?.meta.cost_usd ?? 0)) };
}

export const PID_FILES = [path.join(WORK, "panel-p3b.pid"), path.join(WORK, "panel-p3a.pid")];
export const OTHER_PIDS = [path.join(WORK, "panel-p5x.pid"), path.join(WORK, "panel-p3a.pid"), path.join(WORK, "panel-p3b.pid"),
  path.join(ROOT, "discovery", "schema", "work", "g0", "v3", "panel.pid"),
  ...["panel-p2", "panel-p2b", "panel-p2c", "panel-p2d", "extract-p3a"].map((n) => path.join(WORK, `${n}.pid`))];
const alive = (f) => { try { const p = Number(fs.readFileSync(f, "utf8").trim()); if (!p || p === process.pid) return false; process.kill(p, 0); return true; } catch { return false; } };
export const busy = () => OTHER_PIDS.filter(alive).map((f) => path.relative(ROOT, f));

export function selectedS(seats2) {
  const f = path.join(RUNS, "seat-gate.json");
  if (!fs.existsSync(f)) return null;
  const sel = readJSON(f).selected;
  return sel && sel !== "NONE" ? seatSConfig(seats2, sel) : null;
}

async function main() {
  const argv = process.argv.slice(2);
  const get = (flag, dflt) => { const i = argv.indexOf(flag); return i >= 0 ? argv[i + 1] : dflt; };
  const has = (flag) => argv.includes(flag);
  if (path.resolve(process.cwd()).toLowerCase() !== path.resolve(ROOT).toLowerCase()) { console.error(`run from the cureallaka root (${ROOT})`); process.exit(2); }
  if (RUN_NAME !== "P3B") { console.error("MM_RUN=P3B required"); process.exit(2); }
  const specs = runSpecs();
  const name = get("--name");
  const spec = specs[name];
  if (!spec) { console.error(`--name one of ${Object.keys(specs).join(", ")}`); process.exit(2); }
  const seats = loadSeats(), seats2 = loadSeats2();
  const ledger = new SeatLedger();
  const cfgs = {};
  let phase, outDir, rawName, cap;
  if (spec.mode === "s-only") {
    const cand = get("--candidate");
    const models = seats2.substitute.candidates.map((c) => c.model);
    if (!models.includes(cand)) { console.error(`--candidate one of ${models.join(", ")}`); process.exit(2); }
    cfgs.s = seatSConfig(seats2, cand);
    phase = `seat-gate:${cand}`;
    outDir = path.join(RUNS, "seat-gate", cand.split("/")[1]);
    rawName = `p3b-seat-gate-${cand.split("/")[1]}`;
    cap = BOX_A3["seat-gate"] - spec.shared(cand, models).reduce((a, p) => a + ledger.spent(p), 0);
  } else {
    phase = name;
    outDir = path.join(RUNS, spec.out);
    rawName = `p3b-${name}`;
    cap = BOX_A3[spec.box] - (spec.sharedPhases || []).reduce((a, p) => a + ledger.spent(p), 0);
    if (spec.mode !== "s28") { cfgs.j1 = seatConfig(seats, "j1"); cfgs.j2 = seatConfig(seats, "j2"); }
    const s = selectedS(seats2);
    if (s) cfgs.s = s;
    if (spec.mode === "s28" && !s) { console.error("r3-s28 needs a selected seat S (runs/P3B/seat-gate.json)"); process.exit(2); }
  }
  for (const c of Object.values(cfgs)) if (/fable/i.test(c.model)) throw new Error(`no model call may use Fable (${c.model})`);
  const items = readJSONL(path.join(ITEMS_DIR, `${spec.items}.jsonl`)).filter((it) => it.task === spec.task);
  const ctx = { mode: "panel", seats, ledger, task: spec.task, phase, cap, cfgs, tpl: readPrompt(TASKS[spec.task].prompt),
    outPath: path.join(outDir, "verdicts.jsonl"), rawBase: path.join(RAW_DIR, rawName) };
  if (has("--dry-run")) {
    let worst = 0;
    for (const it of items) {
      const p = buildPrompt(ctx.task, it, ctx.tpl);
      for (const c of Object.values(cfgs)) worst += SeatLedger.worstCase(c, p);
    }
    console.log(JSON.stringify({ dry_run: name, phase, task: ctx.task, rule: spec.mode, items: items.length,
      seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])),
      worst_case_usd_all_seats_every_item: Math.round(worst * 100) / 100, spent_in_phase: ledger.spent(phase), cap: Math.round(cap * 1e6) / 1e6 }));
    return;
  }
  // P1: the router reads TIER_* at import; set them from the seat files first ("expensive" carries seat S).
  process.env.TIER_CHEAP = seats.seats.j1.model;
  process.env.TIER_MID = seats.seats.j2.model;
  process.env.TIER_FRONTIER = seats.seats.arbiter.model;
  if (cfgs.s) process.env.TIER_EXPENSIVE = cfgs.s.model;
  const router = await import(ROUTER_MJS);
  if (router.TIERS.cheap.model !== seats.seats.j1.model || router.TIERS.mid.model !== seats.seats.j2.model
    || (cfgs.s && router.TIERS.expensive.model !== cfgs.s.model)) throw new Error("router tiers do not match the seat files");
  ctx.chat = router.chat; ctx.parseJsonLoose = router.parseJsonLoose;
  const others = busy();
  if (others.length) throw new Error(`another panel or the extractor is running (${others.join(", ")}); one at a time`);
  fs.mkdirSync(WORK, { recursive: true });
  for (const f of PID_FILES) fs.writeFileSync(f, String(process.pid));
  const hbFile = path.join(WORK, `${rawName}.heartbeat.json`);
  let n = 0;
  const beat = (last) => fs.writeFileSync(hbFile, JSON.stringify({ pid: process.pid, run: name, phase, rows_this_process: n, items: items.length,
    phase_spend_usd: Math.round(ledger.spent(phase) * 1e4) / 1e4, cap, last_item: last ?? null, at: new Date().toISOString() }));
  beat();
  process.stderr.write(`panel-p3b: ${name} phase=${phase} task=${ctx.task} rule=${spec.mode} items=${items.length} spent=$${ledger.spent(phase).toFixed(4)} cap=$${cap.toFixed(4)}\n`);
  let status = { run: name, phase, task: ctx.task, rule: spec.mode, seats: Object.fromEntries(Object.entries(cfgs).map(([k, c]) => [k, c.model])), items: items.length };
  const fn = { "s-only": runSOnly, s28: runS28, "both-s": runBothS, readout: runReadout }[spec.mode];
  try {
    const done = await runQueueP3a(ctx, items, fn, { concurrency: Math.max(1, Number(get("--concurrency", "4")) || 4),
      onRow: (row) => { n++; beat(row.item_id); process.stderr.write(`  ${row.item_id} -> ${row.final_state ?? (row.abstained ? "ABSTAINED" : row.s?.verdict)} phase=$${ledger.spent(phase).toFixed(4)}\n`); } });
    status = { ...status, status: done.size === items.length ? "COMPLETE" : "INCOMPLETE", rows: done.size };
  } catch (e) {
    status = { ...status, status: e instanceof StopRun ? e.code : "ERROR", reason: String(e.message).slice(0, 300) };
    process.stderr.write(`panel-p3b: STOPPED: ${e.message}\n`);
    process.exitCode = 1;
  }
  ledger.save();
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, "run.json"), JSON.stringify(status, null, 2) + "\n");
  beat("END");
  for (const f of PID_FILES) { try { if (Number(fs.readFileSync(f, "utf8").trim()) === process.pid) fs.unlinkSync(f); } catch { /* gone */ } }
  process.stderr.write(`panel-p3b: ${status.status} ${name} phase spend $${ledger.spent(phase).toFixed(4)}\n`);
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
