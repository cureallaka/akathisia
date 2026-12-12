#!/usr/bin/env node
// operationalize_tests.mjs — handoff 2026-09-25 T1 (discovery review WP-4): register
// each of the 326 corpus-answerable source-stated tests in
// runs/TEST-TRIAGE-2026-09-23.json as one `prediction/v1` record (brief Appendix
// A.5), carrying either an A.2 `corpus_query` (no query_id; comparators value /
// cohort_b / measure_b only) or `corpus_query: null` + a reason from the fixed
// list below. Nothing reads the corpus: this is the PRE-REGISTRATION. Verdicts
// come from cureallaka's oracle next round; only it writes outcomes.
//
// The mapping of a test to a template (or a reason) is MODEL JUDGEMENT, not a
// rule: it lives in runs/PREDICTIONS-2026-09-25/operationalization.json (one
// entry per triage index, with the decision rules and the judge named in the
// file). This tool is the deterministic part: it expands those entries into
// full A.2 objects, resolves each row's family through the engine's own claim
// join, and writes sort_keys JSONL with no wall-clock timestamp.
//
// Per-record fields (A.5): id PRED-akagen-00001… in triage-array order;
// source_ref runs/TEST-TRIAGE-2026-09-23.json#corpus_answerable[i]; source_sha
// e39316f; statement = the verbatim `test_text` (16 rows carry the triage
// tool's 300-char cap — verbatim as registered, never re-joined); about = the
// family id of the row's claim, joined exactly as engine/tools/build_graph_v1_1.mjs
// does (poolMechanismClaims → canonicalize → families_work/resolved.json →
// resolve_consolidate fold → slugify), families.mjs unchanged; phenotype_scope
// from the cell_id's last "@" segment (any / none → unspecified) plus
// "persistent" when the cell's explanandum (frontier.json) is one of the four
// persistent-specific explananda; answerable_by "corpus"; classification_basis
// "rule:triage-v5". One extension object `akagen` per record carries the
// HYPOTHESIS lane, the template id (or reason code), `partial`, and the judge.
//
// TEMPLATES (the small named library; statistic / test fixed per template)
//   REL_POOL       "X (fails to) relieve S": four_class of X (family or key) in
//                  cohort S vs measure_b = pooled four_class of every
//                  intervention (key "*") in the same cohort; share_positive;
//                  fisher_exact (approximate: users may sit in both arms)
//   REINST         reinstating X: dechallenge_direction, type [reinstatement],
//                  causative_linked; share_improved|share_worsened vs 0.5;
//                  binomial_exact
//   DECH           removing X: dechallenge_direction with the stated removal
//                  types, causative_linked; share_* vs 0.5; binomial_exact
//   PREV_CONTRAST  prevalence of a feature in cohort A vs cohort_b; fisher_exact
//   PREV_DESC      prevalence of a feature in one cohort; test none (descriptive)
//   COURSE         anchor_course in a cohort; test none (descriptive)
//   COUNT          cohort_size (does the case class exist at all); test none
//   WITHIN         within_user a vs b; a_better_share vs 0.5; sign_test
// Every template uses alpha 0.05 and min_n 25 (A.2 defaults; no floor lowered).
//
// REASONS (fixed list; a null corpus_query carries exactly one)
export const REASONS = {
  R1: "per-symptom or per-feature outcome not recorded (the test needs one symptom relieved while another is unchanged, or an intervention's effect on one feature)",
  R2: "dose not recorded",
  R3: "order or timing of interventions relative to the insult not recorded",
  R4: "severity not recorded",
  R5: "imaging, lab, physiological, genetic or animal-model measure",
  R6: "time-of-day or sleep-stage pattern not recorded",
  R7: "drug class not in class_map.FAMILIES and no key named",
  R8: "conditional on an unobserved mechanism (a manipulation defined by its circuit or receptor effect)",
  R9: "needs a comparison population the corpus lacks (placebo or trial arm, unexposed or unaffected people, non-akathisia states)",
  R10: "the symptom or state has no bucket, label or pattern in the schema",
  R11: "needs a property-defined drug grouping (predicates take one key or one FAMILIES family)",
  R12: "circular: the outcome is the classifier's own label-defining rule",
};
// Cohort macros used by the judgement table (expanded recursively, incl. inside "not").
export const MACROS = {
  "@ACUTE": { label: ["ACUTE"] },
  "@TARDIVE": { label: ["TARDIVE", "TARDIVE+CHRONIC"] },
  "@CHRONIC": { label: ["CHRONIC", "TARDIVE+CHRONIC"] },
  "@PERSIST": { "causative.any": { status_current: ["stopped"], course: ["persisted_over_6_months"] } },
  "@BZW": { cohort_family: ["benzodiazepine (withdrawal cohort)"] },
  "@DAB": { cohort_family: ["dopamine blocker (antipsychotic/antiemetic)"] },
  "@ADW": { cohort_family: ["antidepressant"] },
  "@SSRI": { "causative.any": { family: "ssri" } },
  "@EMERGE_OFF": { "causative.any": { onset_context: ["on_or_after_discontinuation"] } },
  "@TERROR": { symptom_bucket: "terror/fear/panic" },
  "@CARDIAC": { symptom_bucket: "cardiac sensations" },
  "@DPDR": { symptom_bucket: "depersonalization/derealization" },
  "@ELECTRIC": { symptom_bucket: "burning/electric/vibration" },
  "@MOTOR": { symptom_bucket: "pacing/motor movement" },
};
export const PERSISTENT_EXPLANANDA = ["T-windows-waves", "T-failed-adaptation", "T-single-exposure-onset", "S-no-sleep-relief"];
export const TEMPLATES = ["REL_POOL", "REINST", "DECH", "PREV_CONTRAST", "PREV_DESC", "COURSE", "COUNT", "WITHIN"];
export const JUDGE = "model judgement (Claude Opus 5.5)";
export const LANE = "HYPOTHESIS WING — a registered question, not a finding; never treatment guidance (AGENTS.md 1)";
//
//   node engine/tools/operationalize_tests.mjs           # write predictions.jsonl + summary.json
//   node engine/tools/operationalize_tests.mjs --check   # exit 1 if either file is stale
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { poolMechanismClaims, canonicalize, slugify, WORK, FAMILIES_PATH } from "../lib/families.mjs";
import { validatePrediction } from "./validate_corpus_query.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");
const TRIAGE = "runs/TEST-TRIAGE-2026-09-23.json";
const TABLE = "runs/PREDICTIONS-2026-09-25/operationalization.json";
const OUT_DIR = "runs/PREDICTIONS-2026-09-25";
const SOURCE_SHA = "e39316f";
const readJSON = (p) => JSON.parse(fs.readFileSync(path.resolve(WING, p), "utf8"));

// deterministic serialization (sort_keys, no timestamps)
export function stable(x) {
  if (Array.isArray(x)) return "[" + x.map(stable).join(",") + "]";
  if (x && typeof x === "object") return "{" + Object.keys(x).sort().map((k) => JSON.stringify(k) + ":" + stable(x[k])).join(",") + "}";
  return JSON.stringify(x);
}

export function expand(p) {
  if (typeof p === "string") {
    if (!(p in MACROS)) throw new Error("unknown macro " + p);
    return structuredClone(MACROS[p]);
  }
  if (p && typeof p === "object" && "not" in p) return { not: expand(p.not) };
  return structuredClone(p);
}
const MACRO_TITLE = {
  "@ACUTE": "ACUTE label", "@TARDIVE": "TARDIVE labels", "@CHRONIC": "CHRONIC labels",
  "@PERSIST": "persisted >6 months after stopping", "@BZW": "benzodiazepine-withdrawal cohort",
  "@DAB": "dopamine-blocker cohort", "@ADW": "antidepressant cohort", "@SSRI": "SSRI-caused",
  "@EMERGE_OFF": "onset on/after discontinuation", "@TERROR": "terror bucket", "@CARDIAC": "cardiac bucket",
  "@DPDR": "depersonalization bucket", "@ELECTRIC": "electric bucket", "@MOTOR": "pacing bucket",
};
const predTitle = (p) => (typeof p === "string" ? MACRO_TITLE[p] : "not" in p ? "not " + predTitle(p.not) : stable(p).replace(/"/g, ""));
const cohortLabel = (c) => (c.length ? c.map(predTitle).join(" + ") : "all named users");
const xLabel = (x) => (x.family ? x.family : x.key === "*" ? "any causative agent" : x.key);

const PRED = (extra) => ({ alpha: 0.05, min_n: 25, ...extra });
// spec (one judgement-table entry) → A.2 object minus the per-row source fields
export function buildQuery(spec) {
  if (!TEMPLATES.includes(spec.tpl)) throw new Error("unknown template " + spec.tpl);
  const cohort = (spec.cohort || []).map(expand);
  const q = { population: { cohort }, contrast: null };
  const c = cohortLabel(spec.cohort || []);
  switch (spec.tpl) {
    case "REL_POOL":
      q.measure = { kind: "four_class", ...spec.x };
      q.contrast = { measure_b: { kind: "four_class", key: "*" } };
      q.prediction = PRED({ statistic: "share_positive", comparator: { type: "measure_b" }, expected_direction: spec.dir, test: "fisher_exact" });
      q.title = `${xLabel(spec.x)}: share positive vs pooled interventions, in ${c}`;
      break;
    case "REINST": case "DECH":
      q.measure = { kind: "dechallenge_direction", ...spec.x, type: spec.tpl === "REINST" ? ["reinstatement"] : spec.type, causative_linked: true, count_mode: "collapse" };
      q.prediction = PRED({ statistic: spec.stat, comparator: { type: "value", value: 0.5 }, expected_direction: spec.dir, test: "binomial_exact" });
      q.title = `${spec.tpl === "REINST" ? "reinstating" : "removing"} ${xLabel(spec.x)}: ${spec.stat} vs 0.5, in ${c}`;
      break;
    case "PREV_CONTRAST":
      q.measure = { kind: "prevalence", feature: expand(spec.feature) };
      q.contrast = { cohort_b: spec.cohort_b.map(expand) };
      q.prediction = PRED({ statistic: "prevalence", comparator: { type: "cohort_b" }, expected_direction: spec.dir, test: "fisher_exact" });
      q.title = `prevalence of ${cohortLabel([spec.feature])}: ${c} vs ${cohortLabel(spec.cohort_b)}`;
      break;
    case "PREV_DESC":
      q.measure = { kind: "prevalence", feature: expand(spec.feature) };
      q.prediction = { statistic: "prevalence", test: "none", min_n: 25 };
      q.title = `prevalence of ${cohortLabel([spec.feature])} in ${c} (descriptive)`;
      break;
    case "COURSE":
      q.measure = { kind: "anchor_course" };
      q.prediction = { test: "none", min_n: 25 };
      q.title = `course after stopping, in ${c} (descriptive)`;
      break;
    case "COUNT":
      q.measure = { kind: "cohort_size" };
      q.prediction = { test: "none", min_n: 25 };
      q.title = `how many named users: ${c} (descriptive)`;
      break;
    case "WITHIN":
      q.measure = { kind: "within_user", a: spec.a, b: spec.b };
      q.prediction = PRED({ statistic: "a_better_share", comparator: { type: "value", value: 0.5 }, expected_direction: spec.dir, test: "sign_test" });
      q.title = `${xLabel(spec.a)} vs ${xLabel(spec.b)} within the same users, in ${c}`;
      break;
  }
  if (spec.partial) q.title += " [partial]";
  return q;
}

// exact replica of engine/tools/build_graph_v1_1.mjs:48-84 (claim → family id)
export function familyByClaim(runDirs) {
  const famIds = new Set(readJSON(path.relative(WING, FAMILIES_PATH)).families.map((f) => f.id));
  const pool = poolMechanismClaims(runDirs);
  canonicalize(pool, runDirs);
  const resolved = JSON.parse(fs.readFileSync(path.join(WORK, "resolved.json"), "utf8"));
  const pooledC = JSON.parse(fs.readFileSync(path.join(WORK, "consensus.json"), "utf8"));
  const resolveMap = new Map();
  for (const a of resolved?.assignments || []) {
    const e = pooledC?.clusters[a.i - 1];
    if (e && a.family) resolveMap.set(e.name.toLowerCase(), String(a.family).trim());
  }
  for (const c of pool) { const r = resolveMap.get(String(c.canonical || "").toLowerCase()); if (r) c.canonical = r; }
  let famCons = null;
  try { famCons = JSON.parse(fs.readFileSync(path.join(WORK, "resolve_consolidate", "consolidated.json"), "utf8")); } catch { }
  if (famCons) {
    const famNames = new Set([...resolveMap.values()].map((v) => v.toLowerCase()));
    const fEdges = new Map();
    for (const m of famCons.merges || []) {
      if (famNames.has(m.id.toLowerCase()) && famNames.has(m.merge_into.toLowerCase()) && m.id.toLowerCase() !== m.merge_into.toLowerCase()) fEdges.set(m.id.toLowerCase(), m.merge_into);
    }
    for (const c of pool) { let n = c.canonical, hops = 0; while (fEdges.has(String(n).toLowerCase()) && hops++ < 5) n = fEdges.get(String(n).toLowerCase()); c.canonical = n; }
  }
  const out = new Map(); // "run|label|ci" → family id | null
  for (const c of pool) {
    const id = "fam_" + slugify(c.canonical || "");
    out.set(`${c.run}|${c.label}|${c.ci}`, famIds.has(id) ? id : null);
  }
  return out;
}

export function phenotypeScope(cellId, explanandum) {
  const seg = cellId.includes("@") ? cellId.split("@").pop() : "any";
  const s = ["acute", "tardive", "withdrawal", "chronic"].includes(seg) ? [seg] : ["unspecified"];
  if (PERSISTENT_EXPLANANDA.includes(explanandum)) s.push("persistent");
  return s;
}

export function buildRecord(row, i, entry, { famId, explanandum }) {
  const ref = `${TRIAGE}#corpus_answerable[${i}]`;
  const rec = {
    schema: "prediction/v1", id: "PRED-akagen-" + String(i + 1).padStart(5, "0"), wing: "akagen",
    source_ref: ref, source_sha: SOURCE_SHA, statement: row.test_text,
    about: famId ? [famId] : [], phenotype_scope: phenotypeScope(row.cell_id, explanandum),
    answerable_by: "corpus", classification_basis: "rule:triage-v5",
    corpus_query: null, not_operationalizable_reason: null, prior_tests: [], status: "registered",
    akagen: { lane: LANE, operationalized_by: JUDGE, template: null, reason_code: null, partial: false, cell_id: row.cell_id },
  };
  if (typeof entry === "string") {
    if (!(entry in REASONS)) throw new Error(`row ${i}: unknown reason ${entry}`);
    rec.not_operationalizable_reason = `${entry} ${REASONS[entry]}`;
    rec.akagen.reason_code = entry;
  } else {
    const q = buildQuery(entry);
    rec.corpus_query = { schema: "corpus-query/v1", title: q.title, source: { wing: "akagen", ref, sha: SOURCE_SHA },
      hypothesis_under_test: row.test_text, population: q.population, measure: q.measure, contrast: q.contrast, prediction: q.prediction };
    rec.akagen.template = entry.tpl;
    rec.akagen.partial = !!entry.partial;
  }
  return rec;
}

function build() {
  const triage = readJSON(TRIAGE);
  const rows = triage.corpus_answerable;
  const table = readJSON(TABLE).rows;
  const runDirs = JSON.parse(triage.inputs.claim_pool.replace(/^poolMechanismClaims over /, ""));
  const fam = familyByClaim(runDirs);
  const frontier = new Map(readJSON("engine/ledger/frontier.json").cells.map((c) => [c.cell_id, c]));
  const recs = rows.map((row, i) => {
    const entry = table[String(i)];
    if (entry === undefined) throw new Error("no judgement-table entry for row " + i);
    const famId = fam.get(`${row.run}|${row.label}|${row.claim_index}`) ?? null;
    return buildRecord(row, i, entry, { famId, explanandum: frontier.get(row.cell_id)?.explanandum_id ?? null });
  });
  const count = (f) => recs.reduce((m, r) => { const k = f(r); if (k != null) m[k] = (m[k] || 0) + 1; return m; }, {});
  const summary = {
    lane: "HYPOTHESIS WING — registry summary for runs/PREDICTIONS-2026-09-25/predictions.jsonl; counts of registered questions, not findings (AGENTS.md 1, 5).",
    generated_by: "node engine/tools/operationalize_tests.mjs", inputs: [TRIAGE, TABLE, "engine/ledger/frontier.json", "engine/ledger/families.json"],
    operationalized_by: JUDGE, reasons: REASONS,
    records: recs.length,
    operationalized: recs.filter((r) => r.corpus_query).length,
    with_reason: recs.filter((r) => !r.corpus_query).length,
    partial: recs.filter((r) => r.akagen.partial).length,
    per_template: count((r) => r.akagen.template),
    per_reason: count((r) => r.akagen.reason_code),
    persistent: recs.filter((r) => r.phenotype_scope.includes("persistent")).length,
    persistent_operationalized: recs.filter((r) => r.phenotype_scope.includes("persistent") && r.corpus_query).length,
    about_resolved: recs.filter((r) => r.about.length).length,
    statements_at_triage_cap: recs.filter((r) => r.statement.length >= 300).length,
  };
  return { jsonl: recs.map(stable).join("\n") + "\n", summary: JSON.stringify(JSON.parse(stable(summary)), null, 1) + "\n", recs };
}

function main() {
  const { jsonl, summary, recs } = build();
  const errs = recs.flatMap((r) => validatePrediction(r, r.id));
  if (errs.length) { for (const e of errs.slice(0, 30)) console.error(e); console.error(errs.length + " validation error(s); nothing written"); process.exit(1); }
  const pj = path.join(WING, OUT_DIR, "predictions.jsonl"), ps = path.join(WING, OUT_DIR, "summary.json");
  if (process.argv.includes("--check")) {
    const stale = [[pj, jsonl], [ps, summary]].filter(([p, s]) => !fs.existsSync(p) || fs.readFileSync(p, "utf8").replace(/\r\n/g, "\n") !== s).map(([p]) => path.relative(WING, p));
    console.log(stale.length ? "STALE: " + stale.join(", ") : "up to date");
    process.exit(stale.length ? 1 : 0);
  }
  fs.mkdirSync(path.dirname(pj), { recursive: true });
  fs.writeFileSync(pj, jsonl);
  fs.writeFileSync(ps, summary);
  const s = JSON.parse(summary);
  console.log(JSON.stringify({ records: s.records, operationalized: s.operationalized, with_reason: s.with_reason, partial: s.partial, persistent: s.persistent, about_resolved: s.about_resolved }));
  console.log("wrote", path.relative(WING, pj), "and", path.relative(WING, ps));
}
const IS_MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (IS_MAIN) main();
