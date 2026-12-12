#!/usr/bin/env node
// T3 (handoff 2026-09-25): consolidate every `biomarkers` string in the corpus
// into analyte clusters, then ask PubMed how often each cluster's terms and
// akathisia appear in the same abstracts.
//
//   node tools/biomarker-ledger.mjs --dry      cluster only, no network, print counts
//   node tools/biomarker-ledger.mjs            cluster + co-mention counts, write outputs
//   node tools/biomarker-ledger.mjs --check    exit 1 if docs/BIOMARKERS.md is stale
//
// A co-mention count is NOT validation: it says a term and akathisia occur in the
// same abstracts, nothing about whether either predicts the other. Every string
// here is model recall written by this corpus's generators, never patient text.
//
// Rules are deterministic and carry ids so a later run can be compared to this
// one. MODALITY rules are ordered; the FIRST whose pattern matches wins, and the
// specific term it matched becomes the cluster key (so `serum ferritin` and
// `ferritin level` land in one cluster). A string matching no rule keeps its own
// normalized text as its cluster, in the `other` modality.
import { execSync } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, readJSON, writeJSON, argFlag, sleep } from './lib/core.mjs';

const OUT_DIR = path.join(DIRS.runs, 'biomarkers-2026-09-25');
const LEDGER = path.join(OUT_DIR, 'ledger.json');
const DOC = path.join(DIRS.docs, 'BIOMARKERS.md');
const CACHE = path.join(DIRS.runs, '_handoff-2026-09-25', 'biomarker-cache'); // gitignored scratch (handoff §1.1 lists this path; the ledger itself is tracked)
const REQUESTS = path.join(CACHE, 'requests.jsonl');
const EUTILS = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils';
const TOOL_PARAM = 'akathisia-research-program';
const MIN_INTERVAL_MS = 2500;      // seven agents share one IP (COMMON RULES #4)
const REQUEST_BUDGET = 400;        // handoff T3 step 2

const DRY = !!argFlag('dry', false);
const CHECK = !!argFlag('check', false);

// --- modality + cluster rules ------------------------------------------------
// [rule id, modality, [terms...]] - terms are matched as whole words/substrings
// against the normalized string; the matched term is the cluster key.
const RULES = [
  ['m01', 'blood', ['serum ferritin', 'ferritin', 'transferrin saturation', 'transferrin', 'serum iron', 'hepcidin', 'hscrp', 'crp', 'c reactive protein', 'il 6', 'interleukin 6', 'il 1beta', 'il 1b', 'tnf alpha', 'tnf', 'cytokine', 'salivary cortisol', 'plasma cortisol', 'serum cortisol', 'hair cortisol', 'cortisol', 'acth', 'prolactin', 'bdnf', 'allopregnanolone', 'pregnenolone', 'dheas', 'dhea', 'progesterone', 'testosterone', 'estradiol', 'homocysteine', 'glutathione', 'malondialdehyde', 'kynurenine', 'quinolinic acid', 'tryptophan', 'vitamin d', 'vitamin b6', 'pyridoxal', 'magnesium', 'zinc', 'copper', 'thyroid', 'tsh', 'glucose', 'hba1c', 'lactate', 'uric acid', 'plasma drug level', 'plasma concentration', 'drug level', 'serum level', 'plasma level', 'blood level', 'serum', 'plasma']],
  ['m02', 'csf', ['csf', 'cerebrospinal fluid', 'lumbar puncture']],
  ['m03', 'genetic', ['cyp2d6', 'cyp1a2', 'cyp2c19', 'drd2', 'drd3', 'taq1a', 'rs6265', 'val66met', 'htr2a', 'htr2c', 'comt', 'ankk1', 'grin2b', 'slc6a4', 'fkbp5', 'nr3c1', 'mthfr', 'hla', 'polygenic', 'polymorphism', 'genotype', 'allele', 'gene expression', 'transcriptom', 'mrna', 'epigenetic', 'methylation', 'genetic variant', 'variant', 'gene']],
  ['m04', 'imaging', ['raclopride', 'fallypride', 'iodobenzamide', 'dat scan', 'datscan', 'dopamine transporter imaging', 'd2 receptor availability', 'd2 availability', 'd2 binding potential', 'binding potential', 'bpnd', 'tspo', 'pet', 'spect', 'mrs', 'magnetic resonance spectroscopy', 'glx', 'gaba mrs', 'qsm', 'quantitative susceptibility', 'r2 star', 'nigrosome', 'neuromelanin', 'fmri', 'functional mri', 'resting state', 'connectivity', 'dti', 'diffusion tensor', 'voxel based', 'cortical thickness', 'mri', 'ultrasound', 'near infrared', 'fnirs']],
  ['m05', 'electrophysiology', ['40 hz', 'gamma band', 'gamma power', 'beta rebound', 'beta power', 'mismatch negativity', 'p300', 'erp', 'eeg', 'meg', 'emg', 'cortical silent period', 'paired associative stimulation', 'motor evoked potential', 'tms', 'startle', 'blink reflex', 'sensory gating']],
  ['m06', 'actigraphy', ['actigraph', 'accelerometer', 'wearable', 'movement count', 'activity count', 'motion capture', 'gait analysis', 'sway', 'posturograph', 'fidget', 'step count']],
  ['m07', 'autonomic', ['hrv', 'heart rate variability', 'rmssd', 'pupillometry', 'pupil diameter', 'pupil', 'skin conductance', 'electrodermal', 'baroreflex', 'orthostatic', 'blood pressure', 'heart rate', 'catecholamine', 'noradrenaline', 'norepinephrine', 'mhpg', 'core temperature', 'skin temperature']],
  ['m08', 'sleep', ['polysomnograph', 'psg', 'sleep architecture', 'slow wave', 'n3', 'rem latency', 'rem density', 'rem', 'spindle', 'sleep efficiency', 'wake after sleep onset', 'waso', 'arousal index', 'periodic limb movement', 'plms', 'sleep fragmentation', 'sleep onset latency', 'dlmo', 'melatonin onset', 'melatonin', 'sleep diary', 'chronotype', 'social jetlag']],
  ['m09', 'challenge-test', ['flumazenil challenge', 'amphetamine challenge', 'apomorphine challenge', 'yohimbine challenge', 'dexamethasone suppression', 'clonidine challenge', 'challenge test', 'provocation', 'test dose', 'infusion test', 'challenge']],
  ['m10', 'clinical-scale', ['barnes akathisia rating scale', 'barnes akathisia', 'bars', 'aims', 'simpson angus', 'hillside akathisia', 'panss', 'madrs', 'hamilton', 'phq', 'psqi', 'epworth', 'irls', 'rating scale', 'questionnaire', 'visual analogue', 'likert', 'scale', 'score', 'diary', 'ecological momentary']],
];

const NORM = (s) => String(s || '')
  .normalize('NFKC')
  .toLowerCase()
  .replace(/[‐-―]/g, ' ')
  .replace(/[^a-z0-9\s]/g, ' ')
  .replace(/\s+/g, ' ')
  .trim();

function classify(norm) {
  for (const [id, modality, terms] of RULES) {
    for (const t of terms) {
      if (norm.includes(t)) return { rule: id, modality, cluster: t };
    }
  }
  return { rule: 'm99', modality: 'other', cluster: norm };
}

// --- cluster the corpus ------------------------------------------------------
const PH = ['withdrawal', 'chronic'];
const items = loadPathways().map((x) => x.data);
const isPersistent = (r) => r.status !== 'merged' && PH.every((p) => (r.phenotype_ratings?.[p]?.effect ?? 0) >= 2);

const clusters = new Map();
let mentions = 0;
for (const r of items) {
  for (const raw of r.biomarkers || []) {
    const norm = NORM(raw);
    if (!norm) continue;
    mentions++;
    const { rule, modality, cluster } = classify(norm);
    const key = `${modality}::${cluster}`;
    let c = clusters.get(key);
    if (!c) {
      c = { cluster, modality, rule, records: new Set(), persistent: new Set(), examples: [] };
      clusters.set(key, c);
    }
    c.records.add(r.slug);
    if (isPersistent(r)) c.persistent.add(r.slug);
    if (c.examples.length < 3 && !c.examples.includes(raw)) c.examples.push(raw);
  }
}

const rows = [...clusters.values()].map((c) => ({
  cluster: c.cluster,
  modality: c.modality,
  rule: c.rule,
  records: c.records.size,
  persistent_priority_records: c.persistent.size,
  slugs: [...c.records].sort(),
  examples: c.examples,
})).sort((a, b) => a.modality.localeCompare(b.modality) || a.cluster.localeCompare(b.cluster));

const modalityCounts = rows.reduce((m, r) => (m[r.modality] = (m[r.modality] || 0) + 1, m), {});

if (DRY) {
  console.log(`biomarker mentions: ${mentions}; clusters: ${rows.length}`);
  console.log(`modalities: ${Object.entries(modalityCounts).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(', ')}`);
  const queried = rows.filter((r) => r.records >= 3 || r.persistent_priority_records >= 2);
  console.log(`clusters that would be queried: ${queried.length} (=> ${queried.length * 2} requests)`);
  console.log(`largest: ${rows.slice().sort((a, b) => b.records - a.records).slice(0, 12).map((r) => `${r.cluster}(${r.records})`).join(', ')}`);
  process.exit(0);
}

// --- literature co-mention counts -------------------------------------------
fs.mkdirSync(CACHE, { recursive: true });
const countRequests = () => {
  try { return fs.readFileSync(REQUESTS, 'utf8').split('\n').filter((l) => l.trim()).length; } catch { return 0; }
};
let lastCall = 0;
async function esearchCount(term) {
  const url = `${EUTILS}/esearch.fcgi?db=pubmed&retmode=json&retmax=0&term=${encodeURIComponent(term)}&tool=${TOOL_PARAM}`;
  const digest = crypto.createHash('sha256').update(url).digest('hex');
  const file = path.join(CACHE, `${digest}.json`);
  if (fs.existsSync(file)) return Number(JSON.parse(fs.readFileSync(file, 'utf8')).esearchresult?.count ?? 0);
  if (countRequests() >= REQUEST_BUDGET) throw new Error(`request budget exhausted (${REQUEST_BUDGET})`);
  const wait = lastCall + MIN_INTERVAL_MS - Date.now();
  if (wait > 0) await sleep(wait);
  lastCall = Date.now();
  fs.appendFileSync(REQUESTS, JSON.stringify({ host: 'eutils' }) + '\n', 'utf8');
  const res = await fetch(url, { headers: { 'User-Agent': 'akapath/0.1 (research tooling)' } });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const text = await res.text();
  fs.writeFileSync(file, text, 'utf8');
  return Number(JSON.parse(text).esearchresult?.count ?? 0);
}

const termsFor = (cluster) => `"${cluster}"[tiab]`;
const QUERY_A = (c) => `${termsFor(c)} AND (akathisia[tiab] OR akathisia[mh])`;
const QUERY_B = (c) => `${termsFor(c)} AND ("restless legs"[tiab] OR tardive[tiab] OR "withdrawal syndrome"[tiab])`;

if (!CHECK) {
  const queried = rows.filter((r) => r.records >= 3 || r.persistent_priority_records >= 2);
  process.stderr.write(`querying ${queried.length} cluster(s) (2 counts each)\n`);
  for (const r of queried) {
    r.query_akathisia = QUERY_A(r.cluster);
    r.query_adjacent = QUERY_B(r.cluster);
    try {
      r.comentions_akathisia = await esearchCount(r.query_akathisia);
      r.comentions_adjacent = await esearchCount(r.query_adjacent);
    } catch (e) {
      r.comentions_error = e.message;
      process.stderr.write(`  ! ${r.cluster}: ${e.message}\n`);
      break;
    }
  }
}

// --- outputs -----------------------------------------------------------------
const git = (cmd) => execSync(cmd, { cwd: DIRS.root, encoding: 'utf8' }).trim();
const prev = fs.existsSync(LEDGER) ? readJSON(LEDGER) : null;
const merged = rows.map((r) => {
  if (r.comentions_akathisia !== undefined) return r;
  const old = prev?.clusters?.find((x) => x.cluster === r.cluster && x.modality === r.modality);
  return old && old.comentions_akathisia !== undefined
    ? { ...r, query_akathisia: old.query_akathisia, query_adjacent: old.query_adjacent, comentions_akathisia: old.comentions_akathisia, comentions_adjacent: old.comentions_adjacent }
    : r;
});

const ledger = {
  generated_at: git('git log -1 --format=%cI'),
  generated_at_note: 'HEAD commit date, not the wall clock, so an unchanged rerun is byte-identical',
  generated_by: 'tools/biomarker-ledger.mjs',
  caveat: 'Every string is model recall written by this corpus\'s generators. A co-mention count shows only that a term and akathisia occur in the same abstracts; it is not validation, and no biomarker here is established.',
  rules: RULES.map(([id, modality, terms]) => ({ id, modality, terms: terms.length })),
  totals: { records: items.length, biomarker_mentions: mentions, clusters: merged.length, modalities: modalityCounts, clusters_with_counts: merged.filter((r) => r.comentions_akathisia !== undefined).length, requests_used: countRequests() },
  clusters: merged,
};

const N = (v) => (v === undefined ? '—' : String(v));
const doc = `# Biomarker candidates (consolidated)

> **Model-recall candidates. A literature co-mention count shows that a term and akathisia appear in
> the same abstracts; it is not validation. No biomarker here is established. Research only; not for
> clinical use.**

Generated by \`node tools/biomarker-ledger.mjs\` from ${ledger.totals.biomarker_mentions} \`biomarkers\`
strings across ${ledger.totals.records} pathway records; \`--check\` exits non-zero when this file is stale.
Clusters are sorted by modality then cluster name — never by a count.

| Cluster | Modality | Records | Persistent-priority | Akathisia co-mentions | Adjacent co-mentions | Example slugs |
|---|---|---|---|---|---|---|
${merged.map((r) => `| ${r.cluster} | ${r.modality} | ${r.records} | ${r.persistent_priority_records} | ${N(r.comentions_akathisia)} | ${N(r.comentions_adjacent)} | ${r.slugs.slice(0, 3).map((s) => `\`${s}\``).join(', ')}${r.slugs.length > 3 ? ` +${r.slugs.length - 3}` : ''} |`).join('\n')}

_Modalities: ${Object.entries(modalityCounts).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(' · ')}._
`;

if (CHECK) {
  const current = fs.existsSync(DOC) ? fs.readFileSync(DOC, 'utf8') : '';
  if (current !== doc) { console.error('docs/BIOMARKERS.md is stale - rerun tools/biomarker-ledger.mjs'); process.exit(1); }
  console.log(`biomarker ledger fresh: ${merged.length} clusters, ${ledger.totals.clusters_with_counts} with co-mention counts`);
  process.exit(0);
}

fs.mkdirSync(OUT_DIR, { recursive: true });
writeJSON(LEDGER, ledger);
fs.writeFileSync(DOC, doc, 'utf8');
console.log(`wrote ${path.relative(DIRS.root, LEDGER)} and docs/BIOMARKERS.md: ${merged.length} clusters from ${mentions} mentions, ${ledger.totals.clusters_with_counts} with co-mention counts, ${countRequests()} request(s) used`);
