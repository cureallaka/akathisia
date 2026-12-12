#!/usr/bin/env node
// test_apply_oracle_results.mjs — offline tests for the T4 (2026-09-25) oracle-result
// consumer, on synthetic corpus-result/v1 lines (no real results exist yet).
//
//   node engine/tools/test_apply_oracle_results.mjs
import assert from "node:assert/strict";
import { plan, applyFlags, ledgerDoc, predictionIdOf } from "./apply_oracle_results.mjs";

const pred = (n, about, q = true) => ({ id: "PRED-akagen-" + String(n).padStart(5, "0"), about, corpus_query: q ? { schema: "corpus-query/v1" } : null });
const PREDS = [pred(1, ["fam_a"]), pred(2, ["fam_b"]), pred(3, ["fam_a"]), pred(4, ["fam_c"], false), pred(5, ["fam_zz"])];
const hyp = () => ({
  summary: { flags: { discriminated: 0 } },
  hypotheses: ["fam_a", "fam_b", "fam_c"].map((id) => ({ id, status: id === "fam_b" ? "contested" : "proposed", flags: { discriminated: false, grounded: true } })),
});
const res = (n, verdict, extra = {}) => ({ schema: "corpus-result/v1", query_id: "Q-akagen-P-" + String(n).padStart(5, "0"), evaluated_at_commit: "abc1234", verdict, power_lane: "UNDERPOWERED", lane: "HYPOTHESIS", ...extra });
const lines = (objs) => objs.map((obj, i) => ({ line: i + 1, obj }));

// 1. id mapping
assert.equal(predictionIdOf("Q-akagen-P-00042"), "PRED-akagen-00042");
assert.equal(predictionIdOf("Q-akagen-T-0042"), null);
assert.equal(predictionIdOf("Q-cure-PG-G4"), null);

// 2. Only SUPPORTED / CONTRADICTED raise the flag, at either power lane.
const H = hyp();
const p = plan(lines([
  res(1, "INCONCLUSIVE"), res(3, "SUPPORTED", { power_lane: "POWERED_BOUNDED" }), res(2, "INSUFFICIENT"),
  res(2, "CONSISTENT"), res(2, "NOT_EVALUABLE"), res(2, "DESCRIPTIVE"),
]), PREDS, H);
assert.deepEqual(p.flagChanges, ["fam_a"]);
assert.deepEqual(p.families.fam_a.by_verdict, { INCONCLUSIVE: 1, SUPPORTED: 1 });
assert.deepEqual(p.families.fam_b.by_verdict, { INSUFFICIENT: 1, CONSISTENT: 1, NOT_EVALUABLE: 1, DESCRIPTIVE: 1 });
assert.deepEqual(p.discriminated.families, { fam_a: ["Q-akagen-P-00003@abc1234"] });
const p2 = plan(lines([res(2, "CONTRADICTED")]), PREDS, hyp());
assert.deepEqual(p2.flagChanges, ["fam_b"], "CONTRADICTED discriminates too");

// 3. Skips: wrong schema, wrong lane, unknown verdict/power lane, foreign id,
//    unregistered id, a prediction registered without a query, unparsable line.
const p3 = plan([...lines([
  { ...res(1, "SUPPORTED"), schema: "corpus-result/v2" }, { ...res(1, "SUPPORTED"), lane: "PUBLIC" },
  res(1, "PROVEN"), { ...res(1, "SUPPORTED"), power_lane: "HUGE" }, { ...res(1, "SUPPORTED"), query_id: "Q-cure-PG-G4" },
  res(99, "SUPPORTED"), res(4, "SUPPORTED"),
]), { line: 8, obj: null }], PREDS, hyp());
assert.equal(p3.counts.applied, 0);
assert.equal(p3.counts.skipped, 8);
assert.deepEqual(p3.flagChanges, []);

// 4. Families absent from hypotheses.json are ledgered but never flagged.
const p4 = plan(lines([res(5, "SUPPORTED")]), PREDS, hyp());
assert.deepEqual(p4.unknownFamilies, ["fam_zz"]);
assert.deepEqual(p4.flagChanges, []);

// 5. Applying raises flags only: statuses and other flags untouched, summary recounted,
//    an already-raised flag is not re-listed, nothing is ever lowered.
const H5 = hyp();
const before = JSON.stringify(H5.hypotheses.map((h) => [h.id, h.status, h.flags.grounded]));
applyFlags(H5, p.flagChanges);
assert.equal(JSON.stringify(H5.hypotheses.map((h) => [h.id, h.status, h.flags.grounded])), before, "statuses never change");
assert.equal(H5.hypotheses.find((h) => h.id === "fam_a").flags.discriminated, true);
assert.equal(H5.summary.flags.discriminated, 1);
assert.deepEqual(plan(lines([res(3, "SUPPORTED")]), PREDS, H5).flagChanges, [], "already raised");
applyFlags(H5, []);
assert.equal(H5.hypotheses.find((h) => h.id === "fam_a").flags.discriminated, true, "never lowered");

// 6. The ledger document is deterministic and carries the discriminated map for build_hypotheses.
const d1 = JSON.stringify(ledgerDoc(p, "x.jsonl", "00"));
const d2 = JSON.stringify(ledgerDoc(plan(lines([
  res(1, "INCONCLUSIVE"), res(3, "SUPPORTED", { power_lane: "POWERED_BOUNDED" }), res(2, "INSUFFICIENT"),
  res(2, "CONSISTENT"), res(2, "NOT_EVALUABLE"), res(2, "DESCRIPTIVE"),
]), PREDS, hyp()), "x.jsonl", "00"));
assert.equal(d1, d2);
assert.deepEqual(JSON.parse(d1).discriminated, { families: { fam_a: ["Q-akagen-P-00003@abc1234"] } });
assert.ok(!/generated_at|T\d\d:\d\d/.test(d1), "no wall-clock timestamp");

console.log("ok — id mapping; SUPPORTED/CONTRADICTED only; 8 skip reasons; unknown families unflagged; statuses untouched; deterministic ledger");
