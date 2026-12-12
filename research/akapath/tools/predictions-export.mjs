#!/usr/bin/env node
// T4 (handoff 2026-09-25): export every `testable_predictions` string in the
// corpus as one `prediction/v1` JSONL line (Appendix A.5), so cureallaka's oracle
// and the model-QA panel can read tests this wing has only ever written down.
//
//   node tools/predictions-export.mjs            write runs/predictions-2026-09-25/predictions.jsonl
//   node tools/predictions-export.mjs --check    validate the file against the corpus, exit 1 on drift
//   node tools/predictions-export.mjs --sample   print the deterministic stride sample (every 273rd)
//
// Nothing here is a judgement about whether a prediction is true. `answerable_by`
// is assigned by the deterministic keyword rules below, each with an id that lands
// in `classification_basis`, so a later run can be compared to this one.
//
// ROUTING RULES (ordered; first match wins)
//   e01 experiment  imaging, radioligand, PET/SPECT/MRI/MRS/EEG/TMS, histology,
//                   biopsy, postmortem, knockout/transgenic/rodent/in-vitro work,
//                   plasma/serum/CSF assays, genotype stratification, occupancy
//   c01 corpus      self-reported response to an intervention, dechallenge or
//                   rechallenge, onset/latency timing against exposure changes,
//                   taper method or speed, symptom pattern or co-occurrence, and
//                   subgroup incidence statements about people
//   l01 literature  trial, randomised comparison, meta-analysis, registry or
//                   published-rate statements, guideline or label claims
//   u01 unclassified  everything else
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, argFlag } from './lib/core.mjs';

const OUT_DIR = path.join(DIRS.runs, 'predictions-2026-09-25');
const OUT = path.join(OUT_DIR, 'predictions.jsonl');
const CHECK = !!argFlag('check', false);
const SAMPLE = !!argFlag('sample', false);
const PHENOTYPES = ['acute', 'tardive', 'withdrawal', 'chronic'];

// Patterns use a LEADING word boundary and open-ended endings, because the terms
// are stems: an earlier revision wrapped stems in \b...\b, so `discontinu` could
// never match "discontinuation" and `genotyp` could never match "genotype". That
// bug put roughly half the corpus in `unclassified`; the stride sample in step 3
// of the handoff is what surfaced it.
const RULES = [
  ['e01', 'experiment', [
    /\b(pet\b|spect\b|mri|fmri|mrs\b|spectroscop|radioligand|raclopride|fallypride|tspo|qsm\b|dti\b|neuroimag|imaging|scan\b)/,
    /\b(eeg|meg\b|emg\b|tms\b|erp\b|n100|n400|p300|evoked potential|paired associative|electrophysiolog|polysomnograph|actigraph|pupillometr|microdialys)/,
    /\b(knockout|knock-out|conditional deletion|transgenic|rodent|mice|mouse|rats?\b|in vitro|cell culture|slice recording|histolog|postmortem|post-mortem|biops|autops|immunohisto|immunostain)/,
    /\b(plasma|serum|csf\b|cerebrospinal|assay|concentration|blood level|hair cortisol|salivary|urinary|dhea|ferritin|cytokine|interleukin|isoprostane|8-ohdg|succinate|metabolomic)/,
    /\b(genotyp|polymorphism|allele|carriers?\b|snp\b|sequencing|expression level|mrna|methylation|transcriptom)/,
    /\b(occupancy|binding potential|bpnd|receptor density|microdialys|tonic current|release measur|glutamate release|firing rate|patch-clamp)/,
  ]],
  ['c01', 'corpus', [
    /\b(report|describe|self-report|patients? who|people who|users? who|subgroup|cohort of patients|case series)/,
    /\b(dechallenge|rechallenge|reinstat|re-exposure|resumption|stopping|discontinu|withdraw|taper|cross-taper|dose reduction|deprescrib)/,
    /\b(onset|latency|time course|timing|emerge|persist|duration|resolve|resolution|weeks after|days after|months after|conversion (rate|of))/,
    /\b(co-occur|comorbid|accompan|pattern of symptoms|symptom pattern|responders?\b|non-responders?\b|escalation events)/,
    /\b(incidence|prevalence|proportion of (patients|people|users)|rate of akathisia|rates than)/,
  ]],
  ['l01', 'literature', [
    /\b(randomi[sz]|placebo|double-blind|trial|rct\b|meta-analys|systematic review|network meta|registry|published|literature|guideline|label claim|pharmacovigilance|faers)/,
    /\b(compared with placebo|superior to|non-inferior|versus placebo)/,
  ]],
];

function route(statement) {
  const s = String(statement || '').toLowerCase();
  for (const [id, cls, patterns] of RULES) {
    for (const re of patterns) if (re.test(s)) return { id, cls };
  }
  return { id: 'u01', cls: 'unclassified' };
}

const git = (cmd) => execSync(cmd, { cwd: DIRS.root, encoding: 'utf8' }).trim();
const shaCache = new Map();
function shaFor(rel) {
  if (!shaCache.has(rel)) {
    let sha = '';
    try { sha = git(`git log -1 --format=%H -- "${rel}"`); } catch { sha = ''; }
    shaCache.set(rel, sha || git('git rev-parse HEAD'));
  }
  return shaCache.get(rel);
}

const isPersistent = (r) => r.status !== 'merged'
  && (r.phenotype_ratings?.withdrawal?.effect ?? 0) >= 2
  && (r.phenotype_ratings?.chronic?.effect ?? 0) >= 2;

const records = loadPathways().map((x) => x.data).sort((a, b) => String(a.slug).localeCompare(String(b.slug)));
const lines = [];
let n = 0;
for (const r of records) {
  const rel = `pathways/${r.slug}.json`;
  (r.testable_predictions || []).forEach((statement, i) => {
    const { id: ruleId, cls } = route(statement);
    const scope = PHENOTYPES.filter((p) => (r.phenotype_ratings?.[p]?.effect ?? 0) >= 2);
    if (isPersistent(r)) scope.push('persistent');
    lines.push({
      schema: 'prediction/v1',
      id: `PRED-akapath-${String(++n).padStart(5, '0')}`,
      wing: 'akapath',
      source_ref: `${rel}#testable_predictions[${i}]`,
      source_sha: shaFor(rel),
      statement,
      about: [r.slug],
      phenotype_scope: scope.length ? scope : ['unspecified'],
      answerable_by: cls,
      classification_basis: `rule:${ruleId}`,
      corpus_query: null,
      not_operationalizable_reason: 'not operationalized by akapath; eligible for oracle registration next round',
      prior_tests: [],
      status: 'registered',
    });
  });
}

const serialise = (rows) => rows.map((x) => JSON.stringify(x)).join('\n') + '\n';
const byClass = (rows) => rows.reduce((m, x) => (m[x.answerable_by] = (m[x.answerable_by] || 0) + 1, m), {});
const persistentSlugs = new Set(records.filter(isPersistent).map((r) => r.slug));
const inP4 = lines.filter((x) => persistentSlugs.has(x.about[0]));

if (SAMPLE) {
  for (let i = 0; i < lines.length; i += 273) {
    const x = lines[i];
    console.log(`${x.id} [${x.answerable_by} ${x.classification_basis}] ${x.about[0]}`);
    console.log(`   ${x.statement}`);
  }
  process.exit(0);
}

if (CHECK) {
  if (!fs.existsSync(OUT)) { console.error(`missing ${path.relative(DIRS.root, OUT)}`); process.exit(1); }
  const onDisk = fs.readFileSync(OUT, 'utf8').trim().split('\n').map((l) => JSON.parse(l));
  const problems = [];
  if (onDisk.length !== lines.length) problems.push(`line count ${onDisk.length} != corpus ${lines.length}`);
  const ids = new Set();
  const required = ['schema', 'id', 'wing', 'source_ref', 'source_sha', 'statement', 'about', 'phenotype_scope', 'answerable_by', 'classification_basis', 'corpus_query', 'not_operationalizable_reason', 'prior_tests', 'status'];
  onDisk.forEach((x, i) => {
    for (const k of required) if (!(k in x)) problems.push(`${x.id || i}: missing ${k}`);
    if (ids.has(x.id)) problems.push(`duplicate id ${x.id}`);
    ids.add(x.id);
    const want = lines[i];
    if (want && x.statement !== want.statement) problems.push(`${x.id}: statement differs from the record`);
    if (want && x.source_ref !== want.source_ref) problems.push(`${x.id}: source_ref differs`);
  });
  if (problems.length) { console.error(`predictions --check failed:\n  ${problems.slice(0, 10).join('\n  ')}`); process.exit(1); }
  console.log(`predictions fresh: ${onDisk.length} lines, ids unique, statements byte-identical; by answerable_by ${JSON.stringify(byClass(onDisk))}`);
  process.exit(0);
}

fs.mkdirSync(OUT_DIR, { recursive: true });
fs.writeFileSync(OUT, serialise(lines), 'utf8');
console.log(`wrote ${path.relative(DIRS.root, OUT)}: ${lines.length} prediction/v1 lines from ${records.length} records`);
console.log(`by answerable_by: ${JSON.stringify(byClass(lines))}`);
console.log(`within the persistent-priority set (${persistentSlugs.size} records, ${inP4.length} predictions): ${JSON.stringify(byClass(inP4))}`);
