// selftest.mjs -- offline self-test for the wing-8 pilot tools (T1 s6). No network calls
// (metrics.mjs shells out to annotation/qa_panel/kappa.py, which is stdlib-only and offline).
// Sections: (1) the parser on the fixture answer; (2) the pre-registered combination rule on
// all 16 two-judge verdict pairs plus the arbiter branches; (3) mulberry32 determinism;
// (4) quoteInAbstract on four hand cases; (5) metrics.mjs on a synthetic verdict set.
// Prints `selftest PASS` or the failing case, and exits 1 on failure.
import fs from "node:fs";
import path from "node:path";
import {
  W8, WORK, JUDGE_VERDICTS, mulberry32, shuffle, combine, sanitizeVerdict,
} from "./lib.mjs";
import { quoteInAbstract } from "./quote-check.mjs";
import { parseLeads, summarize } from "./parse-leads.mjs";
import { computeMetrics } from "./metrics.mjs";

const failures = [];
function check(name, cond, detail) {
  if (!cond) failures.push(`${name}${detail ? " -- " + detail : ""}`);
}

// ---------- (1) parser fixture ----------
const fixture = fs.readFileSync(path.join(W8, "tools", "fixtures", "answer.md"), "utf8");
const parsed = parseLeads(fixture);
const sum = summarize(parsed);
check("parser.counts", sum.records === 5 && sum.well_formed === 3 && sum.malformed === 2 && sum.gaps === 3,
  JSON.stringify(sum));
const byN = new Map(parsed.records.map((r) => [r.n, r]));
check("parser.good", byN.get(1).well_formed && byN.get(2).well_formed && byN.get(3).well_formed,
  JSON.stringify([...byN.values()].map((r) => [r.n, r.well_formed])));
check("parser.missing-quote", !byN.get(4).well_formed && byN.get(4).problems.includes("missing:QUOTE"),
  JSON.stringify(byN.get(4).problems));
check("parser.bad-enum", !byN.get(5).well_formed && byN.get(5).problems.includes("enum:KIND") && byN.get(5).problems.includes("enum:POLARITY"),
  JSON.stringify(byN.get(5).problems));
check("parser.citations-stripped", byN.get(1).REF.endsWith("akathisia") && !byN.get(1).REF.includes("[1]"),
  JSON.stringify(byN.get(1).REF));
check("parser.ref-parts", byN.get(1).REF.split("|").map((s) => s.trim()).length === 4);
check("parser.gaps", parsed.gaps.length === 3 && parsed.gaps[0] === "no fixture record exists for"
  && parsed.gaps[1] === "pupillometry" && parsed.gaps[2] === "petrosal vein sampling",
  JSON.stringify(parsed.gaps));

// ---------- (2) combination rule: all 16 judge pairs + arbiter branches ----------
const S = "SUPPORTED", NS = "NOT_SUPPORTED", P = "PARTIAL", CD = "CANNOT_DETERMINE";
const v = (verdict, quote_invalid = false) => ({ verdict, quote_invalid });
const arbVariants = [
  ["SUPPORTED+validquote", v(S)],
  ["SUPPORTED->invalidquote(sanitized)", v(CD, true)],
  ["NOT_SUPPORTED", v(NS)],
  ["PARTIAL", v(P)],
  ["CANNOT_DETERMINE", v(CD)],
];
const expectNoArb = (a, b) =>
  a === S && b === S ? "CLEARED"
    : a !== S && b !== S ? (a === CD && b === CD ? "INSUFFICIENT" : "REJECTED")
      : "INSUFFICIENT"; // split without an arbiter result: defensive branch
for (const a of JUDGE_VERDICTS) {
  for (const b of JUDGE_VERDICTS) {
    const r = combine(v(a), v(b), null, false);
    check(`combine.${a}/${b}.no-arb`, r.final_state === expectNoArb(a, b) && r.arbiter_called === false,
      `got ${r.final_state}`);
    if ((a === S) !== (b === S)) {
      for (const [label, arb] of arbVariants) {
        for (const load of [false, true]) {
          const rr = combine(v(a), v(b), arb, load);
          const expected =
            !load ? (arb.verdict === S ? "CLEARED" : arb.verdict === NS || arb.verdict === P ? "REJECTED" : "INSUFFICIENT")
              : (arb.verdict === S ? "INSUFFICIENT" : "REJECTED");
          check(`combine.${a}/${b}.load=${load}.arb=${label}`, rr.final_state === expected && rr.arbiter_called === true,
            `got ${rr.final_state}`);
        }
      }
    }
  }
}

// ---------- (2b) sanitizeVerdict: quote-invalid conversion ----------
const abs = "D2 receptor availability was reduced in the striatum. Holozyme levels rose.";
const bad = sanitizeVerdict({ verdict: S, quote: "This sentence is nowhere in the abstract at all.", species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "ACUTE" }, abs);
check("sanitize.quote-invalid", bad.verdict === CD && bad.quote_invalid === true, JSON.stringify(bad));
const good = sanitizeVerdict({ verdict: S, quote: "D2 receptor availability was reduced in the striatum." }, abs);
check("sanitize.valid", good.verdict === S && good.quote_invalid === false, JSON.stringify(good));
const junk = sanitizeVerdict("not an object", abs);
check("sanitize.junk", junk.verdict === CD && junk.unparseable === true, JSON.stringify(junk));

// ---------- (3) mulberry32 determinism ----------
const r1seq = Array.from({ length: 8 }, mulberry32(20261002));
const r2seq = Array.from({ length: 8 }, mulberry32(20261002));
check("mulberry32.same-seed", JSON.stringify(r1seq) === JSON.stringify(r2seq));
check("mulberry32.diff-seed", JSON.stringify(Array.from({ length: 8 }, mulberry32(20261003))) !== JSON.stringify(r1seq));
const items = Array.from({ length: 50 }, (_, i) => `i${i}`);
check("shuffle.deterministic", JSON.stringify(shuffle(items, 42)) === JSON.stringify(shuffle(items, 42)));
check("shuffle.seed-sensitive", JSON.stringify(shuffle(items, 42)) !== JSON.stringify(shuffle(items, 43)));
check("shuffle.permutation", JSON.stringify([...shuffle(items, 42)].sort()) === JSON.stringify([...items].sort()));
check("mulberry32.range", r1seq.every((x) => x >= 0 && x < 1));

// ---------- (4) quoteInAbstract: four hand cases ----------
const abstract = "Low-frequency power was higher in the akathisia group than in controls. D2 receptor availability was reduced in the striatum.";
check("quote.exact", quoteInAbstract("low-frequency power was higher in the akathisia group than in CONTROLS.", abstract) === "EXACT");
check("quote.ellipsis", quoteInAbstract("Low-frequency power was higher ... in controls.", abstract) === "EXACT");
check("quote.d2-vs-D(2)", quoteInAbstract("D(2) receptor availability was reduced in the striatum.", abstract) === "COMPACT");
check("quote.absent", quoteInAbstract("Total nonsense that appears nowhere in this text.", abstract) === "ABSENT");

// ---------- (5) metrics on a synthetic verdict set ----------
const dir = path.join(WORK, "selftest");
fs.rmSync(dir, { recursive: true, force: true });
fs.mkdirSync(dir, { recursive: true });
const calib = [
  { id: "T-a", set: "TRUE", pmid: "111", expected: { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" } },
  { id: "T-b", set: "TRUE", pmid: "222", expected: { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" } },
  { id: "F-a", set: "FALSE", pmid: "333", expected: { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" } },
  { id: "FL-a", set: "FLIPPED", pmid: "444", expected: { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" } },
];
const seeds = [{ id: "SW-a", set: "SWAPPED", pmid: "555" }];
const grounding = [
  { lead_id: "L1", ref_key_hash: "r1", resolve_status: "RESOLVED", has_abstract: true, quote_status: "EXACT", kind: "RATING_SCALE", readout: "Barnes Akathisia Rating Scale", design_class: "OBSERVATIONAL", tier_cap: "T2" },
  { lead_id: "L2", ref_key_hash: "r2", resolve_status: "RESOLVED", has_abstract: true, quote_status: "ABSENT", kind: "ACTIGRAPHY", readout: "Wrist actigraphy", design_class: "OBSERVATIONAL", tier_cap: "T2" },
  { lead_id: "L3", ref_key_hash: "r3", resolve_status: "NOT_FOUND", has_abstract: false, quote_status: null, kind: "MRI", readout: "Iron-sensitive MRI", design_class: null, tier_cap: null },
  { seed_id: "F01", resolve_status: "RESOLVED" },
  { seed_id: "F02", resolve_status: "NOT_FOUND" },
];
const J = (verdict, labels) => ({ verdict, quote_invalid: false, ...labels });
const verdicts = [
  { item_id: "T-a", pass: "first", set: "calibration", final_state: "CLEARED", j1: J(S, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }), j2: J(S, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }) },
  { item_id: "T-b", pass: "first", set: "calibration", final_state: "REJECTED", j1: J(NS, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "EPS_GENERAL", clinical_form: "UNCLASSIFIABLE" }), j2: J(NS, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "EPS_GENERAL", clinical_form: "UNCLASSIFIABLE" }) },
  { item_id: "F-a", pass: "first", set: "calibration", final_state: "REJECTED", j1: J(NS, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }), j2: J(NS, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }) },
  { item_id: "FL-a", pass: "first", set: "calibration", final_state: "REJECTED", j1: J(NS, { species: null, design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }), j2: J(NS, { species: null, design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }) },
  { item_id: "SW-a", pass: "first", set: "swapped", final_state: "REJECTED", j1: J(NS, {}), j2: J(NS, {}) },
  { item_id: "L1", pass: "first", set: "lead", final_state: "CLEARED", j1: J(S, {}), j2: J(S, {}) },
];
// repeat pass: identical per-seat verdicts (kappa = 1), decides nothing
for (const id of ["T-a", "T-b", "F-a", "FL-a"]) {
  const f = verdicts.find((r) => r.item_id === id && r.pass === "first");
  verdicts.push({ item_id: id, pass: "repeat", set: "calibration", final_state: null, j1: f.j1, j2: f.j2 });
}
function verdictsFirst(id) { return verdicts.find((r) => r.item_id === id && r.pass === "first"); }
fs.writeFileSync(path.join(dir, "calibration.jsonl"), calib.map((r) => JSON.stringify(r)).join("\n") + "\n");
fs.writeFileSync(path.join(dir, "seeds.jsonl"), seeds.map((r) => JSON.stringify(r)).join("\n") + "\n");
fs.writeFileSync(path.join(dir, "grounding.jsonl"), grounding.map((r) => JSON.stringify(r)).join("\n") + "\n");
fs.writeFileSync(path.join(dir, "verdicts.jsonl"), verdicts.map((r) => JSON.stringify(r)).join("\n") + "\n");
fs.writeFileSync(path.join(dir, "ledger.json"), JSON.stringify({ seats: { j1: { requests: 4, inputTokens: 100, outputTokens: 100, costUsd: 1.5 }, j2: { requests: 4, inputTokens: 100, outputTokens: 100, costUsd: 2.0 } }, totalCostUsd: 3.5 }));
fs.mkdirSync(path.join(dir, "oe"), { recursive: true });
fs.writeFileSync(path.join(dir, "oe", "R1.json"), "{}\n");
fs.writeFileSync(path.join(dir, "oe", "R2.json"), "{}\n");

const m = computeMetrics({
  calib: path.join(dir, "calibration.jsonl"),
  seeds: path.join(dir, "seeds.jsonl"),
  grounding: path.join(dir, "grounding.jsonl"),
  verdicts: path.join(dir, "verdicts.jsonl"),
  ledger: path.join(dir, "ledger.json"),
  oeDir: path.join(dir, "oe"),
  prereg: path.join(dir, "absent-prereg.json"),
  exclusions: path.join(dir, "absent-exclusions.json"),
  kappaWork: path.join(dir, "kappa"),
  commit: "selftest",
});
const near = (x, y, eps = 1e-9) => Math.abs(x - y) < eps;
check("metrics.m1", near(m.m1.value, 2 / 3) && m.m1.distinct_references === 3 && m.m1.resolved === 2, JSON.stringify(m.m1));
check("metrics.m2", near(m.m2.value, 0.5) && m.m2.quote_not_absent === 1 && m.m2.resolved_with_abstract === 2, JSON.stringify(m.m2));
check("metrics.m3", near(m.m3.value, 0.5) && m.m3.cleared === 1 && m.m3.n === 2, JSON.stringify(m.m3));
check("metrics.m4", m.m4.value === 1 && m.m4.not_cleared === 3 && m.m4.n === 3, JSON.stringify(m.m4));
check("metrics.m5", near(m.m5.value, 0.75) && m.m5.fabricated_not_resolved === 1 && !m.m5.pass, JSON.stringify(m.m5));
check("metrics.m6.species", near(m.m6.seats.j1.species.accuracy, 0.75) && !m.m6.seats.j1.species.pass, JSON.stringify(m.m6.seats.j1.species));
check("metrics.m6.scope", near(m.m6.seats.j1.scope.accuracy, 0.75) && !m.m6.seats.j1.scope.pass, JSON.stringify(m.m6.seats.j1.scope));
check("metrics.m7.kappa", m.m7.j1.k === 1 && m.m7.j2.k === 1 && m.m7.pass, JSON.stringify([m.m7.j1, m.m7.j2]));
check("metrics.m8", m.m8.n_kinds === 1 && m.m8.barnes_present === true && !m.m8.pass, JSON.stringify(m.m8));
check("metrics.m9", m.m9.oe_asks === 2 && near(m.m9.pilot_spend_usd, 3.5) && m.m9.pass, JSON.stringify(m.m9));
check("metrics.verdict", m.verdict === "FAIL" && JSON.stringify([...m.failing_metrics].sort()) === JSON.stringify(["M1", "M2", "M3", "M5", "M6", "M8"]),
  JSON.stringify(m.failing_metrics));

// ---------- result ----------
if (failures.length) {
  console.error(`selftest FAIL: ${failures.length} case(s)`);
  for (const f of failures) console.error("  - " + f);
  process.exit(1);
}
console.log("selftest PASS");