// metrics-v2.mjs -- G0 v2 metrics (pre-registered in G0/v2/preregistration-v2.json).
//   M1, M2   grounding yield and quote fidelity. Grounding is unchanged in v2 (same leads, same
//            caches), so the values are carried from G0/metrics.json and marked as carried.
//   M3-M5    easy calibration (the pilot's 40 + 10 SWAPPED) under the v2 prompts; M5's FABRICATED
//            half (a resolver test, not a panel test) is carried from v1.
//   M6       label accuracy per judge seat on the 40 easy items (species >= 0.90, scope >= 0.85).
//   M7       Cohen's kappa on the verdict, first vs repeat pass, per seat, over the 62 calibration
//            items (40 easy + 22 hard). Computed here in JS with the same formula as
//            annotation/qa_panel/kappa.py (observed vs chance agreement over the verdict categories).
//   M9       v2 panel spend <= $15.
//   M10      hard-set specificity: hard negatives not CLEARED / 13 >= 0.85.
//   M11      hard-set sensitivity: hard positives CLEARED / 9 >= 0.75.
//   Reported only: M8 node resolution (v1 vs v2), M12 claim_type accuracy on the hard positives,
//   per-hard_type outcomes, the 10% lead repeat agreement, and the staging summary.
//   Verdict: PASS only if M1-M7, M9, M10 and M11 all pass.
//
// usage: node metrics-v2.mjs
import fs from "node:fs";
import path from "node:path";
import { execSync } from "node:child_process";
import { G0, PILOT, readJSONL, sortedJSON } from "./lib.mjs";
import { V2, THRESHOLDS_V2 } from "./v2lib.mjs";

const T = THRESHOLDS_V2;
const v1m = JSON.parse(fs.readFileSync(path.join(G0, "metrics.json"), "utf8"));
const verd = readJSONL(path.join(V2, "runs", "panel", "verdicts.jsonl"));
const first = new Map(verd.filter((r) => r.pass === "first").map((r) => [r.item_id, r]));
const repeat = new Map(verd.filter((r) => r.pass === "repeat").map((r) => [r.item_id, r]));
const calib = readJSONL(path.join(PILOT, "calibration-v1.jsonl"));
const seeds = readJSONL(path.join(PILOT, "seeds-v1.jsonl"));
const hard = readJSONL(path.join(V2, "calibration-hard-v1.jsonl"));
const ledger = JSON.parse(fs.readFileSync(path.join(V2, "runs", "panel", "ledger.json"), "utf8"));
const cleared = (id) => first.get(id)?.final_state === "CLEARED";
const frac = (n, d) => (d ? n / d : null);

const TRUE = calib.filter((c) => c.set === "TRUE"), FALSE = calib.filter((c) => c.set === "FALSE"), FLIPPED = calib.filter((c) => c.set === "FLIPPED");
const SWAPPED = seeds.filter((s) => s.set === "SWAPPED");
const m3n = TRUE.filter((c) => cleared(c.id)).length;
const negs = FALSE.concat(FLIPPED).concat(SWAPPED);
const m4n = negs.filter((c) => !cleared(c.id)).length;
const flipNot = FLIPPED.filter((c) => !cleared(c.id)).length, swapNot = SWAPPED.filter((c) => !cleared(c.id)).length;
const fabNot = v1m.m5?.fabricated_not_resolved ?? null, fabTot = v1m.m5?.fabricated_total ?? null;
const m5v = frac(flipNot + swapNot + (fabNot ?? 0), FLIPPED.length + SWAPPED.length + (fabTot ?? 0));

const acc = (seat, field) => {
  const xs = calib.filter((c) => first.get(c.id)?.[seat]);
  return frac(xs.filter((c) => first.get(c.id)[seat][field] === c.expected[field]).length, xs.length);
};
function kappa(pairs) {
  const n = pairs.length; if (!n) return null;
  const cats = [...new Set(pairs.flat())];
  const po = pairs.filter(([a, b]) => a === b).length / n;
  const pe = cats.reduce((s, c) => s + (pairs.filter(([a]) => a === c).length / n) * (pairs.filter(([, b]) => b === c).length / n), 0);
  return pe === 1 ? 1 : (po - pe) / (1 - pe);
}
const calIds = calib.map((c) => c.id).concat(hard.map((h) => h.id));
const kap = (seat) => kappa(calIds.filter((id) => first.get(id) && repeat.get(id)).map((id) => [first.get(id)[seat].verdict, repeat.get(id)[seat].verdict]));
const leadRepeatIds = [...repeat.keys()].filter((id) => first.get(id)?.set === "lead");
const leadAgree = (seat) => frac(leadRepeatIds.filter((id) => first.get(id)[seat].verdict === repeat.get(id)[seat].verdict).length, leadRepeatIds.length);

const hn = hard.filter((h) => h.set === "HARD_NEGATIVE"), hp = hard.filter((h) => h.set === "HARD_POSITIVE");
const m10n = hn.filter((h) => !cleared(h.id)).length, m11n = hp.filter((h) => cleared(h.id)).length;
const ctAcc = (pick) => frac(hp.filter((h) => pick(first.get(h.id)) === h.expected.claim_type).length, hp.length);
const byHardType = {};
for (const h of hard) { const k = h.hard_type; byHardType[k] ??= { items: 0, cleared: 0 }; byHardType[k].items++; if (cleared(h.id)) byHardType[k].cleared++; }

const nodes1 = readJSONL(path.join(G0, "runs", "nodes.jsonl")), nodes2 = readJSONL(path.join(V2, "runs", "nodes.jsonl"));
const staged = fs.existsSync(path.join(V2, "staged", "edges.jsonl")) ? readJSONL(path.join(V2, "staged", "edges.jsonl")) : [];
const excluded = fs.existsSync(path.join(V2, "staged", "excluded.jsonl")) ? readJSONL(path.join(V2, "staged", "excluded.jsonl")) : [];
const leadsFirst = [...first.values()].filter((r) => r.set === "lead");
const tally = (xs, f) => xs.reduce((m, x) => { const k = f(x); m[k] = (m[k] ?? 0) + 1; return m; }, {});

// Amendment 2: seat abstentions caused by the provider's content filter (an empty answer with no
// usage block; every one re-tried during amendment 1 came back finish_reason content_filter).
const RAW = path.join(G0, "..", "work", "g0", "v2", "panel", "raw");
const filteredSeat = (pass, seat, id) => {
  const b = path.join(RAW, pass, seat, `${id}.json`);
  const f = fs.existsSync(b + ".retry") ? b + ".retry" : b;
  if (!fs.existsSync(f)) return false;
  const j = JSON.parse(fs.readFileSync(f, "utf8"));
  return j.filtered === true || (!String(j.content ?? "").trim() && !j.usage);
};
const abstain = {};
for (const r of verd) for (const seat of ["j1", "j2", "arbiter"]) {
  if (seat === "arbiter" && !r.arbiter_called) continue;
  if (!filteredSeat(r.pass, seat, r.item_id)) continue;
  const k = `${r.pass}:${seat}:${r.set}`;
  abstain[k] ??= { rows: 0, final_states: {} };
  abstain[k].rows++;
  if (r.final_state) abstain[k].final_states[r.final_state] = (abstain[k].final_states[r.final_state] ?? 0) + 1;
}

const m = {
  seat_abstentions_content_filter: abstain,
  m1: { carried_from_v1: true, value: v1m.m1?.value ?? null, pass: (v1m.m1?.value ?? 0) >= T.M1 },
  m2: { carried_from_v1: true, value: v1m.m2?.value ?? null, pass: (v1m.m2?.value ?? 0) >= T.M2 },
  m3: { cleared: m3n, n: TRUE.length, value: frac(m3n, TRUE.length), pass: frac(m3n, TRUE.length) >= T.M3 },
  m4: { not_cleared: m4n, n: negs.length, value: frac(m4n, negs.length), pass: frac(m4n, negs.length) >= T.M4 },
  m5: { flipped_not_cleared: flipNot, swapped_not_cleared: swapNot, fabricated_not_resolved: fabNot, fabricated_total: fabTot,
        fabricated_carried_from_v1: true, value: m5v, pass: m5v >= T.M5 && fabNot === fabTot },
  m6: { j1: { species: acc("j1", "species"), scope: acc("j1", "scope") }, j2: { species: acc("j2", "species"), scope: acc("j2", "scope") } },
  m7: { kappa_j1: kap("j1"), kappa_j2: kap("j2"), items: calIds.filter((id) => first.get(id) && repeat.get(id)).length, computed: "js (kappa.py formula)" },
  m8: { reported_only: true, v1_resolved: nodes1.filter((r) => r.status === "RESOLVED").length, v2_resolved: nodes2.filter((r) => r.status === "RESOLVED").length, pairs: nodes2.length,
        v2_by_source: tally(nodes2.filter((r) => r.status === "RESOLVED"), (r) => r.source), v2_quarantine: tally(nodes2.filter((r) => r.status !== "RESOLVED"), (r) => r.status) },
  m9: { spend_usd: Math.round(ledger.totalCostUsd * 1e4) / 1e4, cap_usd: T.M9.spendUsd, pass: ledger.totalCostUsd <= T.M9.spendUsd },
  m10: { hard_negatives_not_cleared: m10n, n: hn.length, value: frac(m10n, hn.length), pass: frac(m10n, hn.length) >= T.M10 },
  m11: { hard_positives_cleared: m11n, n: hp.length, value: frac(m11n, hp.length), pass: frac(m11n, hp.length) >= T.M11 },
  m12: { reported_only: true, final: ctAcc((r) => r?.claim_type), j1: ctAcc((r) => r?.j1?.claim_type), j2: ctAcc((r) => r?.j2?.claim_type) },
  hard_by_type: byHardType,
  lead_repeat_verdict_agreement: { items: leadRepeatIds.length, j1: leadAgree("j1"), j2: leadAgree("j2") },
  leads_first_pass: tally(leadsFirst, (r) => r.final_state),
  leads_claim_type_cleared: tally(leadsFirst.filter((r) => r.final_state === "CLEARED"), (r) => r.claim_type),
  staging: { edges: staged.length, by_effect_class: tally(staged, (e) => e.effect_class), by_claim_type: tally(staged, (e) => e.claim_type),
             excluded: tally(excluded, (x) => x.reason), distinct_pmids: new Set(staged.map((e) => e.pmid)).size },
};
m.m6.pass = [m.m6.j1, m.m6.j2].every((s) => s.species >= T.M6.species && s.scope >= T.M6.scope);
m.m7.pass = m.m7.kappa_j1 >= T.M7.kappa && m.m7.kappa_j2 >= T.M7.kappa;
const gated = ["m1", "m2", "m3", "m4", "m5", "m6", "m7", "m9", "m10", "m11"];
m.failing_metrics = gated.filter((k) => !m[k].pass);
m.verdict = m.failing_metrics.length ? "FAIL" : "PASS";
m.registration = "schema-g0-v2";
try { m.commit = execSync("git rev-parse --short HEAD", { cwd: G0 }).toString().trim(); } catch { m.commit = null; }
fs.writeFileSync(path.join(V2, "metrics.json"), sortedJSON(m));
console.log(JSON.stringify({ verdict: m.verdict, failing: m.failing_metrics, m3: m.m3.value, m4: m.m4.value, m5: m.m5.value, m6: m.m6, m7: [m.m7.kappa_j1, m.m7.kappa_j2],
  m9: m.m9.spend_usd, m10: m.m10.value, m11: m.m11.value, m12: m.m12, hard_by_type: byHardType, staging: m.staging }, null, 2));
