#!/usr/bin/env node
// validate_corpus_query.mjs — handoff 2026-09-25 T1 step 3: a CLIENT-SIDE check of
// `corpus-query/v1` objects (brief Appendix A.2) and the `prediction/v1` records
// that carry them (Appendix A.5). cureallaka's Python validator in
// pipeline/oracle/ is the authority next round; this file only stops akagen from
// registering a query that is malformed by the letter of A.2.
//
// Checked: every field name (unknown keys are errors), every enum value, the
// predicate forms, measure kinds and their fields, contrast shapes, the
// statistic <-> measure pairing, the comparator <-> contrast <-> test rules, the
// `test: "none"` rule, the ban on `query` comparators and on `query_id` inside
// prediction/v1, and the identity-shaped keys A preamble forbids anywhere.
// Not checked: whether a drug key exists in the data (the oracle answers
// NOT_EVALUABLE for that) — keys are only required to be non-empty lowercase.
//
// Vocabularies: A.2 text, plus the names A.2 points at, read-only at
// cureallaka@df1fe12 (pipeline/aggregate/class_map.py FAMILIES,
// pipeline/aggregate/analysis2.py COHORTS + SYMPTOM_BUCKETS,
// pipeline/atlas/features.py PREDISPOSITION_BUCKETS,
// phenotype_classifier/classify.py LABELS + PATTERNS).
//
//   node engine/tools/validate_corpus_query.mjs [predictions.jsonl]
//   (default runs/PREDICTIONS-2026-09-25/predictions.jsonl; exit 1 on any error)
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");

export const FORBIDDEN_KEYS = new Set(["name", "user", "username", "author", "author_name", "authorname",
  "profile", "avatar", "display_name", "permalink", "user_hash"]);
export const FAMILIES = new Set(["benzodiazepine", "beta blocker", "antihistamine", "ssri", "antidepressant",
  "antipsychotic", "opioid", "anticholinergic (antiparkinsonian)", "antibiotic", "proton pump inhibitor",
  "b vitamin", "vitamin b6 (all forms)", "magnesium (all forms)"]);
export const COHORTS = new Set(["dopamine blocker (antipsychotic/antiemetic)", "benzodiazepine (withdrawal cohort)", "antidepressant"]);
export const SYMPTOM_BUCKETS = new Set(["inner restlessness/agitation", "pacing/motor movement", "terror/fear/panic",
  "suicidality", "sleep disruption", "burning/electric/vibration", "depersonalization/derealization",
  "sensory sensitivity", "cognitive impairment", "appetite/GI", "cardiac sensations", "muscle tension/pain",
  "depression/anhedonia", "crying/emotional lability"]);
export const PREDISPOSITION_BUCKETS = new Set(["anxiety/panic disorder", "depression/bipolar/mood", "ocd", "ptsd/trauma",
  "adhd/autism/neurodevelopmental", "psychosis/schizophrenia", "prior drug sensitivity/adverse reaction",
  "prior akathisia episode", "benzodiazepine/withdrawal history", "antidepressant/antipsychotic history",
  "thyroid/endocrine", "iron/vitamin/mineral deficiency", "mast cell/histamine/allergy", "infection/lyme/covid/mold",
  "autoimmune/inflammatory", "dysautonomia/pots/cardiac", "genetic/pharmacogenomic", "migraine/headache",
  "chronic pain/fibromyalgia", "neurological/brain injury", "sleep disorder/insomnia", "restless legs",
  "family history", "substance use history", "hypermobility/eds/connective tissue", "gi/gut/microbiome",
  "hormonal/reproductive", "prior eps/tardive/movement reaction"]);
export const LABELS = new Set(["UNCLASSIFIABLE", "CHRONIC", "ACUTE", "WITHDRAWAL", "TARDIVE", "TARDIVE+CHRONIC"]);
export const PATTERNS = new Set(["NO_ANCHOR", "ACUTE_PATTERN", "REMOVAL_WORSENED_PATTERN", "PERSISTENT_PATTERN", "CONFLICTING"]);
const E = {
  platform: ["facebook", "reddit"],
  status_current: ["ongoing", "tapering", "stopped", "unknown"],
  course: ["resolved_within_4_weeks", "resolved_1_to_6_months", "persisted_over_6_months", "ongoing_at_last_report", "not_stated"],
  cessation_method: ["cold_turkey", "taper", "not_stated"],
  onset_context: ["on_initiation_or_increase", "during_ongoing_use", "on_or_after_discontinuation", "not_stated"],
  latency: ["within_days", "within_4_weeks", "one_to_6_months", "over_6_months", "not_stated"],
  status_at_time: ["ongoing", "tapering", "stopped", "unknown", "not_stated"],
  four: ["positive", "negative", "neutral", "indeterminate"],
  response: ["improved", "worsened", "tolerated", "unclear", "not_stated"],
  type: ["stop", "taper", "dose_reduction", "switch", "reinstatement", "not_stated"],
  direction: ["improved", "worsened", "unchanged", "mixed", "not_stated"],
};
const STATISTIC_FOR = { four_class: ["share_positive"], exposure_response: ["share_worsened", "share_improved"],
  dechallenge_direction: ["share_worsened", "share_improved"], prevalence: ["prevalence"], within_user: ["a_better_share"],
  cohort_size: [], anchor_course: [] };
const DIRECTIONS = ["greater", "less", "not_greater", "not_less", "none"];
const TESTS = ["binomial_exact", "fisher_exact", "sign_test", "none"];

const isObj = (x) => x !== null && typeof x === "object" && !Array.isArray(x);
const isKey = (k) => typeof k === "string" && k.length > 0 && k === k.toLowerCase().trim();

function unknownKeys(o, allowed, where, errs) {
  for (const k of Object.keys(o)) if (!allowed.includes(k)) errs.push(`${where}: unknown field "${k}"`);
}
function enumList(v, allowed, where, errs) {
  if (!Array.isArray(v) || v.length === 0) { errs.push(`${where}: must be a non-empty list`); return; }
  for (const x of v) if (!allowed.includes(x)) errs.push(`${where}: "${x}" not in the A.2 vocabulary`);
}
// key / family: mutually exclusive; `allowStar` for measures that accept "*"
function keyOrFamily(o, where, errs, { required, allowStar }) {
  const hasK = "key" in o, hasF = "family" in o;
  if (hasK && hasF) errs.push(`${where}: key and family are mutually exclusive`);
  if (required && !hasK && !hasF) errs.push(`${where}: needs key or family`);
  if (hasK && !(isKey(o.key) || (allowStar && o.key === "*"))) errs.push(`${where}: key must be a non-empty lowercase string${allowStar ? " or \"*\"" : ""}`);
  if (hasF && !FAMILIES.has(o.family)) errs.push(`${where}: family "${o.family}" not in class_map.FAMILIES`);
}

export function validatePredicate(p, where, errs) {
  if (!isObj(p)) { errs.push(`${where}: predicate must be an object`); return; }
  const ks = Object.keys(p);
  if (ks.length !== 1) { errs.push(`${where}: predicate must have exactly one key, has ${ks.length}`); return; }
  const k = ks[0], v = p[k], w = `${where}.${k}`;
  switch (k) {
    case "platform": enumList(v, E.platform, w, errs); break;
    case "label": enumList(v, [...LABELS], w, errs); break;
    case "pattern": enumList(v, [...PATTERNS], w, errs); break;
    case "cohort_family": enumList(v, [...COHORTS], w, errs); break;
    case "symptom_bucket": if (!SYMPTOM_BUCKETS.has(v)) errs.push(`${w}: "${v}" not in analysis2.SYMPTOM_BUCKETS`); break;
    case "predisposition_bucket": if (!PREDISPOSITION_BUCKETS.has(v)) errs.push(`${w}: "${v}" not in features.PREDISPOSITION_BUCKETS`); break;
    case "completeness_min": if (!Number.isInteger(v) || v < 0 || v > 7) errs.push(`${w}: integer 0-7`); break;
    case "not": validatePredicate(v, w, errs); break;
    case "timeline": {
      if (!isObj(v) || !Object.keys(v).length) { errs.push(`${w}: non-empty object`); break; }
      unknownKeys(v, ["waves_min", "windows_min", "horizon_months_min"], w, errs);
      for (const [kk, n] of Object.entries(v)) if (typeof n !== "number" || n < 0) errs.push(`${w}.${kk}: non-negative number`);
      break;
    }
    case "causative.any": case "intervention.any": case "exposure.any": case "dechallenge.any": {
      if (!isObj(v) || !Object.keys(v).length) { errs.push(`${w}: non-empty object`); break; }
      const sub = { "causative.any": ["status_current", "course", "cessation_method", "onset_context", "latency"],
        "intervention.any": ["status_at_time", "four", "confounded"], "exposure.any": ["response"],
        "dechallenge.any": ["type", "direction", "causative_linked"] }[k];
      unknownKeys(v, ["key", "family", ...sub], w, errs);
      keyOrFamily(v, w, errs, { required: false, allowStar: false });
      for (const f of sub) {
        if (!(f in v)) continue;
        if (f === "confounded" || f === "causative_linked") { if (typeof v[f] !== "boolean") errs.push(`${w}.${f}: boolean`); }
        else enumList(v[f], E[f], `${w}.${f}`, errs);
      }
      break;
    }
    default: errs.push(`${where}: unknown predicate "${k}"`);
  }
}

function validateMeasure(m, where, errs) {
  if (!isObj(m)) { errs.push(`${where}: object`); return null; }
  const kind = m.kind;
  const fields = { cohort_size: [], anchor_course: [],
    four_class: ["key", "family", "status_at_time", "exclude_confounded"],
    exposure_response: ["key", "family", "count_mode"],
    dechallenge_direction: ["key", "family", "type", "causative_linked", "count_mode"],
    prevalence: ["feature"], within_user: ["a", "b", "status_at_time"] }[kind];
  if (!fields) { errs.push(`${where}.kind: "${kind}" is not an A.2 measure`); return null; }
  unknownKeys(m, ["kind", ...fields], where, errs);
  if (["four_class", "exposure_response", "dechallenge_direction"].includes(kind)) keyOrFamily(m, where, errs, { required: true, allowStar: true });
  if ("status_at_time" in m) enumList(m.status_at_time, E.status_at_time, `${where}.status_at_time`, errs);
  if ("exclude_confounded" in m && typeof m.exclude_confounded !== "boolean") errs.push(`${where}.exclude_confounded: boolean`);
  if ("count_mode" in m && !["collapse", "any"].includes(m.count_mode)) errs.push(`${where}.count_mode: collapse|any`);
  if ("causative_linked" in m && typeof m.causative_linked !== "boolean") errs.push(`${where}.causative_linked: boolean`);
  if (kind === "dechallenge_direction" && "type" in m) enumList(m.type, E.type, `${where}.type`, errs);
  if (kind === "prevalence") { if (!("feature" in m)) errs.push(`${where}: prevalence needs feature`); else validatePredicate(m.feature, `${where}.feature`, errs); }
  if (kind === "within_user") for (const s of ["a", "b"]) {
    if (!isObj(m[s])) { errs.push(`${where}.${s}: needs {key} or {family}`); continue; }
    unknownKeys(m[s], ["key", "family"], `${where}.${s}`, errs);
    keyOrFamily(m[s], `${where}.${s}`, errs, { required: true, allowStar: false });
  }
  return kind;
}

// opts.inPrediction: the object sits inside a prediction/v1 record (no query_id,
// no `query` comparator — A.2 "Comparator" + A.5).
export function validateQuery(q, { inPrediction = false, where = "corpus_query" } = {}) {
  const errs = [];
  if (!isObj(q)) return [`${where}: must be an object`];
  unknownKeys(q, ["schema", "query_id", "title", "source", "hypothesis_under_test", "population", "measure", "contrast", "prediction"], where, errs);
  if (q.schema !== "corpus-query/v1") errs.push(`${where}.schema: must be "corpus-query/v1"`);
  if (inPrediction && "query_id" in q) errs.push(`${where}.query_id: not allowed inside prediction/v1 (cureallaka assigns it)`);
  if (!inPrediction && !/^Q-[a-z0-9]+-[A-Za-z0-9]+-\d+$/.test(q.query_id || "")) errs.push(`${where}.query_id: Q-<wing>-<tag>-<nn>`);
  for (const f of ["title", "hypothesis_under_test"]) if (typeof q[f] !== "string" || !q[f].trim()) errs.push(`${where}.${f}: non-empty string`);
  if (!isObj(q.source)) errs.push(`${where}.source: object`);
  else { unknownKeys(q.source, ["wing", "ref", "sha"], `${where}.source`, errs);
    for (const f of ["wing", "ref", "sha"]) if (typeof q.source[f] !== "string" || !q.source[f]) errs.push(`${where}.source.${f}: non-empty string`); }
  if (!isObj(q.population)) errs.push(`${where}.population: object`);
  else { unknownKeys(q.population, ["cohort"], `${where}.population`, errs);
    if (!Array.isArray(q.population.cohort)) errs.push(`${where}.population.cohort: list ([] = all named users)`);
    else q.population.cohort.forEach((p, i) => validatePredicate(p, `${where}.population.cohort[${i}]`, errs)); }
  const kind = validateMeasure(q.measure, `${where}.measure`, errs);
  // contrast
  let contrastKind = null;
  if (!("contrast" in q)) errs.push(`${where}.contrast: required (null when absent)`);
  else if (q.contrast !== null) {
    if (!isObj(q.contrast) || Object.keys(q.contrast).length !== 1) errs.push(`${where}.contrast: null, {cohort_b} or {measure_b}`);
    else if ("cohort_b" in q.contrast) {
      contrastKind = "cohort_b";
      if (!Array.isArray(q.contrast.cohort_b)) errs.push(`${where}.contrast.cohort_b: list`);
      else q.contrast.cohort_b.forEach((p, i) => validatePredicate(p, `${where}.contrast.cohort_b[${i}]`, errs));
    } else if ("measure_b" in q.contrast) {
      contrastKind = "measure_b";
      const kb = validateMeasure(q.contrast.measure_b, `${where}.contrast.measure_b`, errs);
      if (kind && kb && kb !== kind) errs.push(`${where}.contrast.measure_b: must be the same kind as measure (${kind})`);
    } else errs.push(`${where}.contrast: unknown form "${Object.keys(q.contrast)[0]}"`);
  }
  // prediction
  const p = q.prediction, w = `${where}.prediction`;
  if (!isObj(p)) { errs.push(`${w}: object`); return errs; }
  unknownKeys(p, ["statistic", "comparator", "expected_direction", "test", "alpha", "min_n"], w, errs);
  if (!TESTS.includes(p.test)) errs.push(`${w}.test: one of ${TESTS.join("|")}`);
  if (kind && "statistic" in p && !(STATISTIC_FOR[kind] || []).includes(p.statistic)) errs.push(`${w}.statistic: "${p.statistic}" does not fit measure ${kind}`);
  if ("min_n" in p && (!Number.isInteger(p.min_n) || p.min_n < 1)) errs.push(`${w}.min_n: positive integer`);
  if (kind === "cohort_size" || kind === "anchor_course") { if (p.test !== "none") errs.push(`${w}.test: ${kind} has no statistic, test must be "none"`); }
  if (p.test === "none") return errs;
  for (const f of ["statistic", "comparator", "expected_direction", "alpha", "min_n"]) if (!(f in p)) errs.push(`${w}.${f}: required when test != "none"`);
  if ("expected_direction" in p && !DIRECTIONS.includes(p.expected_direction)) errs.push(`${w}.expected_direction: one of ${DIRECTIONS.join("|")}`);
  if ("alpha" in p && !(typeof p.alpha === "number" && p.alpha > 0 && p.alpha < 1)) errs.push(`${w}.alpha: number in (0,1)`);
  const c = p.comparator;
  if (isObj(c)) {
    if (c.type === "value") { unknownKeys(c, ["type", "value"], `${w}.comparator`, errs);
      if (!(typeof c.value === "number" && c.value >= 0 && c.value <= 1)) errs.push(`${w}.comparator.value: number in [0,1]`); }
    else if (c.type === "cohort_b" || c.type === "measure_b") { unknownKeys(c, ["type"], `${w}.comparator`, errs);
      if (contrastKind !== c.type) errs.push(`${w}.comparator: type ${c.type} needs contrast.${c.type}`); }
    else if (c.type === "query") { unknownKeys(c, ["type", "query_id"], `${w}.comparator`, errs);
      if (inPrediction) errs.push(`${w}.comparator: "query" comparators are not allowed inside prediction/v1`); }
    else errs.push(`${w}.comparator.type: value|cohort_b|measure_b|query`);
    const need = { binomial_exact: ["value", "query"], fisher_exact: ["cohort_b", "measure_b"], sign_test: ["value"] }[p.test];
    if (need && !need.includes(c.type)) errs.push(`${w}: test ${p.test} does not take a ${c.type} comparator`);
  } else if ("comparator" in p) errs.push(`${w}.comparator: object`);
  if (p.test === "sign_test" && kind !== "within_user") errs.push(`${w}.test: sign_test is for within_user`);
  if (kind === "within_user" && p.test !== "sign_test") errs.push(`${w}.test: within_user uses sign_test`);
  return errs;
}

export function forbiddenKeys(x, where = "$", out = []) {
  if (Array.isArray(x)) x.forEach((v, i) => forbiddenKeys(v, `${where}[${i}]`, out));
  else if (isObj(x)) for (const [k, v] of Object.entries(x)) {
    if (FORBIDDEN_KEYS.has(k)) out.push(`${where}.${k}: identity-shaped key forbidden (Appendix A)`);
    forbiddenKeys(v, `${where}.${k}`, out);
  }
  return out;
}

const PHENO = ["acute", "tardive", "withdrawal", "chronic", "persistent", "unspecified"];
export function validatePrediction(r, where = "record") {
  const errs = forbiddenKeys(r, where);
  if (!isObj(r)) return [`${where}: object`];
  unknownKeys(r, ["schema", "id", "wing", "source_ref", "source_sha", "statement", "about", "phenotype_scope", "answerable_by",
    "classification_basis", "corpus_query", "not_operationalizable_reason", "prior_tests", "status", "akagen"], where, errs);
  if (r.schema !== "prediction/v1") errs.push(`${where}.schema: "prediction/v1"`);
  if (!/^PRED-akagen-\d{5}$/.test(r.id || "")) errs.push(`${where}.id: PRED-akagen-nnnnn`);
  if (r.wing !== "akagen") errs.push(`${where}.wing: "akagen"`);
  for (const f of ["source_ref", "source_sha", "statement"]) if (typeof r[f] !== "string" || !r[f]) errs.push(`${where}.${f}: non-empty string`);
  if (!Array.isArray(r.about)) errs.push(`${where}.about: list`);
  if (!Array.isArray(r.phenotype_scope) || !r.phenotype_scope.length) errs.push(`${where}.phenotype_scope: non-empty list`);
  else for (const s of r.phenotype_scope) if (!PHENO.includes(s)) errs.push(`${where}.phenotype_scope: "${s}"`);
  if (!["corpus", "literature", "experiment", "unclassified"].includes(r.answerable_by)) errs.push(`${where}.answerable_by`);
  if (!/^rule:\S+$/.test(r.classification_basis || "") && !/^model judgement \(.+\)$/.test(r.classification_basis || "")) errs.push(`${where}.classification_basis`);
  if (r.corpus_query === null) {
    if (typeof r.not_operationalizable_reason !== "string" || !r.not_operationalizable_reason) errs.push(`${where}: corpus_query null needs not_operationalizable_reason`);
  } else {
    if (r.answerable_by !== "corpus") errs.push(`${where}.corpus_query: only when answerable_by == corpus`);
    if (r.not_operationalizable_reason !== null) errs.push(`${where}.not_operationalizable_reason: null when corpus_query is present`);
    errs.push(...validateQuery(r.corpus_query, { inPrediction: true, where: `${where}.corpus_query` }));
  }
  if (!Array.isArray(r.prior_tests)) errs.push(`${where}.prior_tests: list`);
  if (r.status !== "registered") errs.push(`${where}.status: "registered"`);
  return errs;
}

function main() {
  const file = path.resolve(WING, process.argv[2] || "runs/PREDICTIONS-2026-09-25/predictions.jsonl");
  const lines = fs.readFileSync(file, "utf8").split("\n").filter((l) => l.trim());
  const errs = [], ids = new Set();
  let queries = 0;
  lines.forEach((l, i) => {
    let r;
    try { r = JSON.parse(l); } catch (e) { errs.push(`line ${i + 1}: not JSON`); return; }
    if (ids.has(r.id)) errs.push(`line ${i + 1}: duplicate id ${r.id}`);
    ids.add(r.id);
    if (r.corpus_query) queries++;
    errs.push(...validatePrediction(r, `line ${i + 1}`));
  });
  for (const e of errs.slice(0, 50)) console.log(e);
  console.log(`${lines.length} records, ${queries} corpus_query objects, ${errs.length} error(s)`);
  process.exit(errs.length ? 1 : 0);
}
const IS_MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (IS_MAIN) main();
