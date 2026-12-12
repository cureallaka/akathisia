// metrics-tf.mjs -- G0 v3 metrics and verdict (discovery/schema/HANDOFF-2026-10-04.md §6 P6; T5 s1).
// Reads (no text): V3/calibration-tf-v1.jsonl, V3/runs/panel/verdicts.jsonl, V3/runs/panel/ledger.json,
// and the v2 staged edges. Writes V3/metrics.json (sorted keys, no wall-clock time; producing_commit is
// the last commit that changed V3/tools, "+dirty" when they have uncommitted changes) and
// V3/staged/tf.jsonl (one line per staged edge in staged order: {edge_id, tf_state, tf_problem}).
// TF4's kappa is computed by annotation/qa_panel/kappa.py (py -B) over seat files written to the
// gitignored work/g0/v3/kappa/.
//
//   TF1 sensitivity   TF_CLEARED among the scored POS (23)                       pass >= 0.80
//   TF2 specificity   not TF_CLEARED among the scored NEG (23)                   pass >= 0.90
//   TF3 catch per corruption type (scored), types below two thirds named        reported
//   TF4 kappa on the verdict, first vs repeat, per seat, the 48 POS+NEG items    J1 pass >= 0.70; J2 reported
//   TF5 abstentions (filtered) per seat and pass, and the final states of those items   reported
//   TF6 spend (v3 panel ledger, F5 prices)                                       pass <= $25
//   TF7 KNOWN items not TF_CLEARED                                               reported
//   TF8 staged edges by final state: all, wing 7, persistence                    reported
// Verdict: PASS only if TF1, TF2, TF4 (J1) and TF6 pass; else FAIL naming each failing metric.
// TF1/TF2 over all 48 items are reported beside them as a sensitivity (amendment 2), never the verdict.
//
// usage: node metrics-tf.mjs [--check]
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { ROOT, readJSONL, sortedJSON } from "./lib.mjs";
import { V3, WORK_V3, STAGED_V2, CALIBRATION, UNSCORED, THRESHOLDS_TF, TF_STATES, REGISTRATION_V3, tfItemId } from "./v2lib.mjs";

export const OUT_METRICS = path.join(V3, "metrics.json");
export const OUT_TF = path.join(V3, "staged", "tf.jsonl");
export const VERDICTS = path.join(V3, "runs", "panel", "verdicts.jsonl");
export const LEDGER = path.join(V3, "runs", "panel", "ledger.json");
const KAPPA_DIR = path.join(WORK_V3, "kappa");
const SEATS = ["j1", "j2", "arbiter"];
const T = THRESHOLDS_TF;

const r4 = (x) => (x == null || !Number.isFinite(x) ? null : Math.round(x * 1e4) / 1e4);
const frac = (num, den) => ({ n: den, k: num, value: den ? r4(num / den) : null });
const countBy = (rows, f) => { const o = {}; for (const r of rows) { const k = String(f(r)); o[k] = (o[k] ?? 0) + 1; } return o; };
const statesOf = (rows) => countBy(rows, (r) => r?.tf_state ?? "MISSING");

// Cohen's kappa through annotation/qa_panel/kappa.py. pairs: [[row_id, a, b], ...]
export function kappaPy(pairs, name, dir = KAPPA_DIR) {
  fs.mkdirSync(dir, { recursive: true });
  const fa = path.join(dir, `${name}-a.jsonl`), fb = path.join(dir, `${name}-b.jsonl`);
  fs.writeFileSync(fa, pairs.map(([id, a]) => JSON.stringify({ row_id: id, verdict: a })).join("\n") + "\n");
  fs.writeFileSync(fb, pairs.map(([id, , b]) => JSON.stringify({ row_id: id, verdict: b })).join("\n") + "\n");
  const out = execFileSync("py", ["-B", path.join(ROOT, "annotation", "qa_panel", "kappa.py"), "--a", fa, "--b", fb, "--fields", "verdict"], { encoding: "utf8" });
  const v = JSON.parse(out).verdict;
  return { n: v.n, agree: v.agree, kappa: r4(v.kappa) };
}

export function computeMetrics({ cal, verdicts, ledger, edges, kappaFn = kappaPy }) {
  const first = new Map(), repeat = new Map();
  for (const r of verdicts) {
    const m = r.pass === "first" ? first : r.pass === "repeat" ? repeat : null;
    if (!m) throw new Error(`unknown pass ${r.pass}`);
    if (m.has(r.item_id)) throw new Error(`duplicate ${r.pass} row ${r.item_id}`);
    m.set(r.item_id, r);
  }
  const pos = cal.filter((c) => c.set === "POS"), neg = cal.filter((c) => c.set === "NEG"), known = cal.filter((c) => c.set === "KNOWN");
  const unscored = new Set(UNSCORED);
  const st = (id) => first.get(id)?.tf_state ?? null;
  const cleared = (id) => st(id) === "TF_CLEARED";

  // Staged edges map to item ids by the P2 rule (POS and KNOWN calibration ids are the same ids).
  const stagedRows = edges.map((e) => ({ edge: e, row: first.get(tfItemId(e.edge_id)) ?? null }));
  const expectedFirst = edges.length + neg.length;
  const complete = first.size === expectedFirst && stagedRows.every((x) => x.row) && neg.every((c) => first.has(c.item_id))
    && [...pos, ...neg].every((c) => repeat.has(c.item_id));

  const posS = pos.filter((c) => !unscored.has(c.item_id)), negS = neg.filter((c) => !unscored.has(c.item_id));
  const m = { registration: REGISTRATION_V3, complete, items_first: first.size, items_first_expected: expectedFirst,
    items_repeat: repeat.size, items_repeat_expected: pos.length + neg.length, unscored: [...unscored].sort() };

  const tf1 = frac(posS.filter((c) => cleared(c.item_id)).length, posS.length);
  m.TF1 = { ...tf1, threshold: T.TF1, pass: tf1.value != null && tf1.value >= T.TF1,
    all_items: frac(pos.filter((c) => cleared(c.item_id)).length, pos.length) };
  const tf2 = frac(negS.filter((c) => !cleared(c.item_id)).length, negS.length);
  m.TF2 = { ...tf2, threshold: T.TF2, pass: tf2.value != null && tf2.value >= T.TF2,
    all_items: frac(neg.filter((c) => !cleared(c.item_id)).length, neg.length) };

  const types = [...new Set(neg.map((c) => c.type))].sort();
  m.TF3 = { min_fraction: r4(T.TF3_min_fraction), by_type: {}, below: [] };
  for (const t of types) {
    const s = negS.filter((c) => c.type === t);
    const f = frac(s.filter((c) => !cleared(c.item_id)).length, s.length);
    m.TF3.by_type[t] = { ...f, states: statesOf(s.map((c) => first.get(c.item_id))) };
    if (f.value == null || f.k / f.n < T.TF3_min_fraction) m.TF3.below.push(t);
  }

  const cal48 = [...pos, ...neg].map((c) => c.item_id).sort();
  const pairs = (seat) => cal48.filter((id) => first.get(id)?.[seat] && repeat.get(id)?.[seat])
    .map((id) => [id, first.get(id)[seat].verdict, repeat.get(id)[seat].verdict]);
  const j2Abst = cal48.filter((id) => first.get(id)?.j2?.filtered || repeat.get(id)?.j2?.filtered).length;
  const k1 = pairs("j1").length ? kappaFn(pairs("j1"), "j1") : { n: 0, agree: 0, kappa: null };
  const k2 = pairs("j2").length ? kappaFn(pairs("j2"), "j2") : { n: 0, agree: 0, kappa: null };
  m.TF4 = { items: cal48.length, threshold_j1: T.TF4_kappa_j1, j1: k1, j2: k2, pass: k1.kappa != null && k1.kappa >= T.TF4_kappa_j1,
    j2_abstained_items: j2Abst, j2_abstained_over_10: j2Abst > T.TF4_j2_abstain_note, tool: "py -B annotation/qa_panel/kappa.py --fields verdict" };

  m.TF5 = { abstentions: {}, transport_failed: {}, unparseable: {}, quote_invalid: {}, states_when_abstained: {} };
  for (const [pass, rows] of [["first", [...first.values()]], ["repeat", [...repeat.values()]]]) {
    for (const k of ["abstentions", "transport_failed", "unparseable", "quote_invalid"]) m.TF5[k][pass] = {};
    for (const seat of SEATS) {
      const has = rows.filter((r) => r[seat]);
      m.TF5.abstentions[pass][seat] = has.filter((r) => r[seat].filtered).length;
      m.TF5.transport_failed[pass][seat] = has.filter((r) => r[seat].transport_failed).length;
      m.TF5.unparseable[pass][seat] = has.filter((r) => r[seat].unparseable).length;
      m.TF5.quote_invalid[pass][seat] = has.filter((r) => r[seat].quote_invalid).length;
      if (pass === "first") m.TF5.states_when_abstained[seat] = statesOf(has.filter((r) => r[seat].filtered));
    }
  }
  const stagedJ2F = stagedRows.filter((x) => x.row?.j2?.filtered);
  m.TF5.staged_j2_filtered = stagedJ2F.length;
  m.TF5.staged_j2_filtered_not_cleared = stagedJ2F.filter((x) => x.row.tf_state !== "TF_CLEARED").length;

  const seatsSpend = Object.fromEntries(Object.entries(ledger?.seats ?? {}).sort().map(([k, v]) => [k, { requests: v.requests, input_tokens: v.inputTokens, output_tokens: v.outputTokens, cost_usd: r4(v.costUsd) }]));
  const spend = r4(ledger?.totalCostUsd ?? 0);
  m.TF6 = { spend_usd: spend, cap_usd: T.TF6_spend_usd, pass: spend <= T.TF6_spend_usd, by_seat: seatsSpend };

  m.TF7 = { n: known.length, not_cleared: known.filter((c) => !cleared(c.item_id)).length,
    items: known.map((c) => ({ item_id: c.item_id, edge_id: c.edge_id, tf_state: st(c.item_id), tf_problem: first.get(c.item_id)?.tf_problem ?? null, review_codes: c.review_codes ?? [] })) };

  const ppw = (e) => e.labels?.clinical_form === "PERSISTENT_POST_WITHDRAWAL";
  const ppwOe = (e) => e.oe_form === "PERSISTENT_POST_WITHDRAWAL";
  const persist = (e) => e.oe_stage === "PERSISTENCE";
  const group = (pred) => { const g = stagedRows.filter((x) => pred(x.edge)); return { edges: g.length, states: statesOf(g.map((x) => x.row)) }; };
  m.TF8 = {
    all: group(() => true),
    wing7: group((e) => (e.wings ?? []).map(String).includes("7")),
    persistence: { ...group((e) => ppw(e) || ppwOe(e) || persist(e)), rule: "labels.clinical_form or oe_form PERSISTENT_POST_WITHDRAWAL, or oe_stage PERSISTENCE",
      clinical_form_ppw: group(ppw), oe_form_ppw: group(ppwOe), oe_stage_persistence: group(persist) },
    by_claim_type: Object.fromEntries([...new Set(edges.map((e) => e.claim_type))].sort().map((ct) => [ct, group((e) => e.claim_type === ct)])),
    cleared_finding: stagedRows.filter((x) => x.row?.tf_state === "TF_CLEARED" && x.edge.claim_type === "FINDING").length,
  };

  m.states_by_set = { POS: statesOf(pos.map((c) => first.get(c.item_id))), NEG: statesOf(neg.map((c) => first.get(c.item_id))),
    KNOWN: statesOf(known.map((c) => first.get(c.item_id))), STAGED_ALL: statesOf(stagedRows.map((x) => x.row)) };
  m.arbiter_calls_first = [...first.values()].filter((r) => r.arbiter_called).length;
  m.tf_rejected_problems_staged = countBy(stagedRows.filter((x) => x.row?.tf_state === "TF_REJECTED"), (x) => x.row.tf_problem ?? "null");
  m.state_enum = TF_STATES;

  m.failing_metrics = [["TF1", m.TF1.pass], ["TF2", m.TF2.pass], ["TF4", m.TF4.pass], ["TF6", m.TF6.pass]].filter(([, p]) => !p).map(([k]) => k);
  m.verdict = !complete ? "INCOMPLETE" : m.failing_metrics.length ? "FAIL" : "PASS";
  const tf = stagedRows.map((x) => ({ edge_id: x.edge.edge_id, tf_state: x.row?.tf_state ?? null, tf_problem: x.row?.tf_problem ?? null }));
  return { metrics: m, tf };
}

function producingCommit() {
  const rel = path.relative(ROOT, path.join(V3, "tools")).replace(/\\/g, "/");
  const sha = execFileSync("git", ["-C", ROOT, "log", "-1", "--format=%h", "--", rel], { encoding: "utf8" }).trim();
  const dirty = execFileSync("git", ["-C", ROOT, "status", "--porcelain", "--", rel], { encoding: "utf8" }).trim();
  return (sha || "uncommitted") + (dirty ? "+dirty" : "");
}

async function main() {
  const cal = readJSONL(CALIBRATION);
  const verdicts = fs.existsSync(VERDICTS) ? readJSONL(VERDICTS) : [];
  const ledger = fs.existsSync(LEDGER) ? JSON.parse(fs.readFileSync(LEDGER, "utf8")) : null;
  const edges = readJSONL(path.join(STAGED_V2, "edges.jsonl"));
  const { metrics, tf } = computeMetrics({ cal, verdicts, ledger, edges });
  metrics.producing_commit = producingCommit();
  const outM = sortedJSON(metrics);
  const outT = tf.map((r) => JSON.stringify(r)).join("\n") + "\n";
  if (process.argv.includes("--check")) {
    const norm = (s) => s.replace(/\r\n/g, "\n");
    const cur = fs.existsSync(OUT_METRICS) ? JSON.parse(fs.readFileSync(OUT_METRICS, "utf8")) : null;
    const same = cur && sortedJSON({ ...cur, producing_commit: null }) === sortedJSON({ ...metrics, producing_commit: null })
      && fs.existsSync(OUT_TF) && norm(fs.readFileSync(OUT_TF, "utf8")) === outT;
    console.log(same ? "check OK" : "check FAILED: metrics.json or staged/tf.jsonl differs from a fresh build");
    process.exit(same ? 0 : 1);
  }
  fs.mkdirSync(path.dirname(OUT_TF), { recursive: true });
  fs.writeFileSync(OUT_METRICS, outM);
  fs.writeFileSync(OUT_TF, outT);
  console.log(JSON.stringify({ verdict: metrics.verdict, failing: metrics.failing_metrics, complete: metrics.complete,
    TF1: metrics.TF1.value, TF2: metrics.TF2.value, TF3_below: metrics.TF3.below, TF4: [metrics.TF4.j1.kappa, metrics.TF4.j2.kappa],
    TF6: metrics.TF6.spend_usd, producing_commit: metrics.producing_commit }));
}
if (process.argv[1] && path.resolve(process.argv[1]).toLowerCase().endsWith("metrics-tf.mjs")) await main();
