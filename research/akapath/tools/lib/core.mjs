// Shared paths, filesystem helpers and vocabulary loading.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
export const DIRS = {
  root: ROOT,
  pathways: path.join(ROOT, 'pathways'),
  schema: path.join(ROOT, 'schema'),
  docs: path.join(ROOT, 'docs'),
  frontier: path.join(ROOT, 'frontier'),
  graph: path.join(ROOT, 'graph'),
  runs: path.join(ROOT, 'runs'),
  raw: path.join(ROOT, 'runs', 'raw'),
  locks: path.join(ROOT, '.locks'),
};

export function ensureDirs() {
  for (const d of Object.values(DIRS)) fs.mkdirSync(d, { recursive: true });
}

export const readJSON = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
export const readText = (p) => fs.readFileSync(p, 'utf8');

// Write via a temp file + rename so a crash mid-write cannot leave a truncated
// pathway file behind. Parallel workers make this a real possibility, not a theoretical one.
export function writeJSON(p, obj) {
  const tmp = `${p}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(obj, null, 2) + '\n', 'utf8');
  fs.renameSync(tmp, p);
}

export const ENUMS = readJSON(path.join(DIRS.schema, 'enums.json'));
export const SCHEMA = readJSON(path.join(DIRS.schema, 'pathway.schema.json'));

export function slugify(s) {
  return String(s)
    .normalize('NFKD').replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 80);
}

export function listPathwayFiles() {
  if (!fs.existsSync(DIRS.pathways)) return [];
  return fs.readdirSync(DIRS.pathways).filter((f) => f.endsWith('.json')).sort()
    .map((f) => path.join(DIRS.pathways, f));
}

export function loadPathways() {
  const out = [];
  for (const f of listPathwayFiles()) {
    try { out.push({ file: f, data: readJSON(f) }); }
    catch (e) { console.error(`  ! unreadable ${path.basename(f)}: ${e.message}`); }
  }
  return out;
}

// Cooperative lock so two parallel workers cannot create the same slug.
// wx fails if the file exists, which makes the check-and-claim atomic.
export function claimSlug(slug, runId) {
  const p = path.join(DIRS.locks, `${slug}.lock`);
  try {
    fs.writeFileSync(p, JSON.stringify({ runId, pid: process.pid, at: new Date().toISOString() }), { flag: 'wx' });
    return true;
  } catch (e) {
    if (e.code === 'EEXIST') return false;
    throw e;
  }
}
export function releaseSlug(slug) {
  try { fs.unlinkSync(path.join(DIRS.locks, `${slug}.lock`)); } catch {}
}
export function clearStaleLocks(maxAgeMs = 30 * 60 * 1000) {
  if (!fs.existsSync(DIRS.locks)) return 0;
  let n = 0;
  for (const f of fs.readdirSync(DIRS.locks)) {
    const p = path.join(DIRS.locks, f);
    try {
      if (Date.now() - fs.statSync(p).mtimeMs > maxAgeMs) { fs.unlinkSync(p); n++; }
    } catch {}
  }
  return n;
}

export const nowISO = () => new Date().toISOString();
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Human-adjudication fields on a citation's verification block (written by
// tools/apply-adjudication.mjs) must survive any later re-verification pass,
// which otherwise replaces the whole verification object. Spread the existing
// adjudication fields over the new state.
export const ADJUDICATION_FIELDS = ['adjudicated_by', 'adjudicated_at', 'adjudication'];
export function preserveAdjudication(existing, next) {
  const keep = {};
  for (const k of ADJUDICATION_FIELDS) {
    if (existing?.verification?.[k] !== undefined) keep[k] = existing.verification[k];
  }
  return { ...next, ...keep };
}

export function newRunId() {
  return `run_${new Date().toISOString().replace(/[-:T]/g, '').slice(0, 15)}_${Math.random().toString(36).slice(2, 7)}`;
}

// Normalised key used to catch near-duplicate aliases across pathway files
// ("mGlu5 NAM" and "mGluR5 negative allosteric modulator" collapse to the same key).
export function aliasKey(s) {
  return String(s).toLowerCase()
    .replace(/receptors?/g, '').replace(/\breceptor\b/g, '')
    .replace(/negative allosteric modulat(or|ion)/g, 'nam')
    .replace(/positive allosteric modulat(or|ion)/g, 'pam')
    .replace(/antagonism|antagonist|blockade|blocker/g, 'antag')
    .replace(/agonism|agonist/g, 'agon')
    .replace(/inhibition|inhibitor/g, 'inhib')
    .replace(/[^a-z0-9]+/g, '');
}

export function fmtPct(n) { return `${(n * 100).toFixed(0)}%`; }

export function argFlag(name, dflt = undefined) {
  const i = process.argv.indexOf(`--${name}`);
  if (i === -1) return dflt;
  const next = process.argv[i + 1];
  if (next === undefined || next.startsWith('--')) return true;
  return next;
}
