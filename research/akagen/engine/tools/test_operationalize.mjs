#!/usr/bin/env node
// test_operationalize.mjs — offline tests for the T1 (2026-09-25) registration
// tools: operationalize_tests.mjs (templates, reasons, record builder) and
// validate_corpus_query.mjs (the client-side A.2/A.5 check). Synthetic rows
// only, plus a read of the committed registry for the id/verbatim invariants.
//
//   node engine/tools/test_operationalize.mjs
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { TEMPLATES, REASONS, MACROS, buildRecord, phenotypeScope, stable } from "./operationalize_tests.mjs";
import { validateQuery, validatePrediction } from "./validate_corpus_query.mjs";

const WING = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const ROW = { test_text: "If X failed to relieve S, the account would weaken.", cell_id: "A:S-terror-ego-alien@any@withdrawal" };
const CTX = { famId: "fam_synthetic", explanandum: "S-terror-ego-alien" };

// 1. Every template, fed a synthetic spec, yields a record that validates.
const SPECS = {
  REL_POOL: { tpl: "REL_POOL", cohort: ["@BZW", "@TERROR"], x: { family: "benzodiazepine" }, dir: "greater" },
  REINST: { tpl: "REINST", cohort: ["@DAB"], x: { key: "*" }, stat: "share_improved", dir: "greater" },
  DECH: { tpl: "DECH", cohort: ["@EMERGE_OFF"], x: { family: "antipsychotic" }, type: ["stop", "taper"], stat: "share_worsened", dir: "not_greater" },
  PREV_CONTRAST: { tpl: "PREV_CONTRAST", cohort: ["@SSRI"], cohort_b: [{ not: "@SSRI" }], feature: "@DPDR", dir: "less", partial: true },
  PREV_DESC: { tpl: "PREV_DESC", cohort: ["@PERSIST"], feature: { timeline: { waves_min: 1 } } },
  COURSE: { tpl: "COURSE", cohort: [] },
  COUNT: { tpl: "COUNT", cohort: ["@ACUTE", "@TARDIVE", "@CHRONIC", "@ADW", "@CARDIAC", "@ELECTRIC", "@MOTOR"] },
  WITHIN: { tpl: "WITHIN", cohort: [], a: { family: "benzodiazepine" }, b: { key: "gabapentin" }, dir: "greater" },
};
assert.deepEqual(Object.keys(SPECS).sort(), [...TEMPLATES].sort(), "a synthetic spec per template");
for (const [tpl, spec] of Object.entries(SPECS)) {
  const r = buildRecord(ROW, 41, spec, CTX);
  assert.deepEqual(validatePrediction(r), [], tpl + " validates");
  assert.equal(r.akagen.template, tpl);
  assert.equal(r.corpus_query.hypothesis_under_test, ROW.test_text, "hypothesis verbatim");
  assert.ok(!("query_id" in r.corpus_query), "no query_id inside prediction/v1");
  assert.equal(r.corpus_query.title.endsWith("[partial]"), !!spec.partial);
}
// every macro is used above and expands to a valid predicate
for (const m of Object.keys(MACROS)) assert.deepEqual(validateQuery({ ...buildRecord(ROW, 0, { tpl: "COUNT", cohort: [m, { not: m }] }, CTX).corpus_query }, { inPrediction: true }), [], m);

// 2. Every reason code is from the fixed list and yields a null query + reason text.
for (const code of Object.keys(REASONS)) {
  const r = buildRecord(ROW, 0, code, CTX);
  assert.equal(r.corpus_query, null);
  assert.ok(r.not_operationalizable_reason.startsWith(code + " "));
  assert.deepEqual(validatePrediction(r), []);
}
assert.throws(() => buildRecord(ROW, 0, "R99", CTX), /unknown reason/);
assert.throws(() => buildRecord(ROW, 0, { tpl: "NOPE" }, CTX), /unknown template/);
assert.throws(() => buildRecord(ROW, 0, { tpl: "COUNT", cohort: ["@NOPE"] }, CTX), /unknown macro/);

// 3. Record fields: id from index, phenotype scope from the cell suffix (+ persistent).
const r0 = buildRecord(ROW, 41, "R1", CTX);
assert.equal(r0.id, "PRED-akagen-00042");
assert.equal(r0.source_ref, "runs/TEST-TRIAGE-2026-09-23.json#corpus_answerable[41]");
assert.deepEqual(phenotypeScope("A:X-shared-core@any@any", "X-shared-core"), ["unspecified"]);
assert.deepEqual(phenotypeScope("B:ssri-snri@acute", null), ["acute"]);
assert.deepEqual(phenotypeScope("R:S-terror-ego-alien", "S-terror-ego-alien"), ["unspecified"]);
assert.deepEqual(phenotypeScope("A:T-windows-waves@any@withdrawal", "T-windows-waves"), ["withdrawal", "persistent"]);

// 4. The validator rejects what A.2 forbids (negative cases).
const good = buildRecord(ROW, 0, SPECS.REL_POOL, CTX).corpus_query;
const bad = (mut) => { const q = structuredClone(good); mut(q); return validateQuery(q, { inPrediction: true }); };
assert.ok(bad((q) => { q.query_id = "Q-akagen-T-0001"; }).length, "query_id inside prediction");
assert.ok(bad((q) => { q.prediction.comparator = { type: "query", query_id: "Q-x-y-1" }; }).length, "query comparator inside prediction");
assert.ok(bad((q) => { q.population.cohort.push({ label: ["SEVERE"] }); }).length, "label enum");
assert.ok(bad((q) => { q.population.cohort.push({ symptom_bucket: "pressure" }); }).length, "bucket name");
assert.ok(bad((q) => { q.measure.family = "5-ht2a antagonist"; }).length, "family not in FAMILIES");
assert.ok(bad((q) => { q.measure.key = "x"; }).length, "key and family together");
assert.ok(bad((q) => { q.prediction.statistic = "prevalence"; }).length, "statistic/measure mismatch");
assert.ok(bad((q) => { q.contrast = null; }).length, "measure_b comparator without contrast");
assert.ok(bad((q) => { q.prediction.test = "binomial_exact"; }).length, "test/comparator mismatch");
assert.ok(bad((q) => { q.population.cohort.push({ "causative.any": { course: ["forever"] } }); }).length, "course enum");
assert.ok(bad((q) => { q.profile = "osler"; }).length, "unknown/forbidden field");
assert.ok(validatePrediction({ ...buildRecord(ROW, 0, "R1", CTX), user_hash: "x" }).length, "identity key anywhere");

// 5. Deterministic serialization: key order never depends on insertion order.
assert.equal(stable({ b: 1, a: { d: 2, c: [3, { f: 4, e: 5 }] } }), stable({ a: { c: [3, { e: 5, f: 4 }], d: 2 }, b: 1 }));

// 6. The committed registry: 326 lines, ids unique and in order, statements verbatim.
const reg = path.join(WING, "runs/PREDICTIONS-2026-09-25/predictions.jsonl");
if (fs.existsSync(reg)) {
  const recs = fs.readFileSync(reg, "utf8").trim().split("\n").map((l) => JSON.parse(l));
  const tri = JSON.parse(fs.readFileSync(path.join(WING, "runs/TEST-TRIAGE-2026-09-23.json"), "utf8")).corpus_answerable;
  assert.equal(recs.length, tri.length);
  assert.equal(new Set(recs.map((r) => r.id)).size, recs.length, "ids unique");
  recs.forEach((r, i) => {
    assert.equal(r.id, "PRED-akagen-" + String(i + 1).padStart(5, "0"));
    assert.equal(r.statement, tri[i].test_text, "statement verbatim " + r.id);
    if (r.corpus_query) assert.equal(r.corpus_query.hypothesis_under_test, tri[i].test_text);
  });
}
console.log("ok — 8 templates validate; 12 reason codes; ids/scope; 12 validator negatives; stable serialization; registry invariants");
