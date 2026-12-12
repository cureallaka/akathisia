#!/usr/bin/env node
// Pass C research harness (first run 2026-09-23). Three phases, callable separately so
// a killed session loses nothing:
//
//   node tools/falsify-search.mjs --batch 1-10
//       SEARCH phase for ranks A-B of runs/<run>/selection.json (--run <id>,
//       default falsify-2026-09-23; see tools/lib/falsify-run.mjs).
//       Generates failure-phrased queries from each record's interventions and
//       targets, runs them against PubMed E-utilities esearch (fallback Europe
//       PMC REST), esummary for titles/years/pubtypes, efetch for abstracts of
//       the top candidates. Everything cached under runs/<run>/
//       cache/ (gitignored); every request appended to search-log.jsonl.
//
//   node tools/falsify-search.mjs --abstract <rank> <pmid>
//       Print one cached abstract for the skeptic to read.
//
//   node tools/falsify-search.mjs --decide 1-10
//       DECIDE phase: merge the human-side (here: model-judgement) verdicts
//       from cache/decisions-manual.json into verdicts.json, validating every
//       finding's verbatim quote against the cached abstract BEFORE it lands.
//
// The judgement itself is made by the skeptic (GLM 5.3 Flash) reading cached
// abstracts; this tool never invents a verdict. Verdict semantics follow the
// skeptic contract v1 (cureallaka@367e3c840f1a agents/roles/skeptic.md):
// REFUTED / WEAKENED / SURVIVED_SEARCHED / INSUFFICIENT, never SUPPORTS.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, readJSON, nowISO, sleep, argFlag } from './lib/core.mjs';
import { designClassFor } from './pubtype-audit.mjs';
import { DEFAULT_RUN, runIdFromArgv, resolveFalsifyRun, maybePrintPaths } from './lib/falsify-run.mjs';

const RUN = resolveFalsifyRun(runIdFromArgv(process.argv));
maybePrintPaths(RUN);
const BASE = RUN.BASE;
const CACHE = RUN.CACHE;
const HTTP_CACHE = path.join(CACHE, 'http');
const ABS_CACHE = path.join(CACHE, 'abstracts');
const SELECTION = RUN.SELECTION;
const VERDICTS = RUN.VERDICTS;
const SEARCH_LOG = RUN.SEARCH_LOG;
const DECISIONS = path.join(CACHE, 'decisions-manual.json');

const EUTILS = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils';
const EUROPEPMC = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search';
const TOOL_PARAM = 'akathisia-research-program';
const MIN_INTERVAL_MS = 2500; // seven agents share this IP; COMMON RULES #4

for (const d of [CACHE, HTTP_CACHE, ABS_CACHE]) fs.mkdirSync(d, { recursive: true });

// ---------------------------------------------------------------------------
// Throttled fetch with on-disk cache and exponential backoff on 429/5xx.
// ---------------------------------------------------------------------------
let lastCall = 0;
const STAMP = path.join(CACHE, 'throttle.stamp');
// Cross-process throttle: separate node invocations (batch, custom, abstract)
// must respect the same 2.5 s spacing, so lastCall lives on disk.
async function throttleWait() {
  let last = 0;
  try { last = Number(fs.readFileSync(STAMP, 'utf8')) || 0; } catch { last = 0; }
  const wait = last + MIN_INTERVAL_MS - Date.now();
  if (wait > 0) await sleep(wait);
  fs.writeFileSync(STAMP, String(Date.now()), 'utf8');
}

// Per-run network budget (handoff 2026-09-25 §1.3). Every real request (cache
// misses only) is appended to cache/requests.jsonl; a request that would exceed
// the budget throws instead of being sent. The first run predates the budget.
const BUDGET = RUN.run === DEFAULT_RUN ? null : { eutils: 2500, europepmc: 1500 };
const REQUESTS = path.join(CACHE, 'requests.jsonl');
const hostOf = (url) => (url.startsWith(EUTILS) ? 'eutils' : url.startsWith(EUROPEPMC) ? 'europepmc' : 'other');
function requestCounts() {
  const c = { eutils: 0, europepmc: 0, other: 0 };
  try {
    for (const line of fs.readFileSync(REQUESTS, 'utf8').split('\n')) {
      if (line.trim()) c[JSON.parse(line).host] = (c[JSON.parse(line).host] || 0) + 1;
    }
  } catch { /* no requests yet */ }
  return c;
}

async function throttled(url) {
  const digest = (await import('node:crypto')).createHash('sha256').update(url).digest('hex');
  const cacheFile = path.join(HTTP_CACHE, digest + '.json');
  const errFile = path.join(HTTP_CACHE, digest + '.err.json');
  if (fs.existsSync(cacheFile)) {
    try { return fs.readFileSync(cacheFile, 'utf8'); } catch { /* refetch */ }
  }
  // A cached failure is replayed, not re-requested (COMMON RULES #4).
  if (BUDGET && fs.existsSync(errFile)) throw new Error(`cached failure: ${readJSON(errFile).error}`);
  const host = hostOf(url);
  const fail = (error, body = '') => {
    if (BUDGET) fs.writeFileSync(errFile, JSON.stringify({ url, error, body: String(body).slice(0, 4000) }) + '\n', 'utf8');
    return new Error(error);
  };
  let backoff = 3000;
  for (let attempt = 0; attempt < 4; attempt++) {
    if (BUDGET && requestCounts()[host] >= (BUDGET[host] ?? 0)) throw new Error(`request budget exhausted for ${host} (${BUDGET[host]})`);
    await throttleWait();
    if (BUDGET) fs.appendFileSync(REQUESTS, JSON.stringify({ host }) + '\n', 'utf8');
    const res = await fetch(url, { headers: { 'User-Agent': 'akapath/0.1 (research tooling)' } });
    if (res.ok) {
      const text = await res.text();
      fs.writeFileSync(cacheFile, text, 'utf8');
      return text;
    }
    if (res.status === 429 || res.status >= 500) {
      process.stderr.write(`  . HTTP ${res.status}, backing off ${backoff}ms\n`);
      await sleep(backoff);
      backoff *= 2;
      continue;
    }
    throw fail(`HTTP ${res.status} for ${url.slice(0, 120)}`, await res.text().catch(() => ''));
  }
  throw fail('exhausted retries');
}

function logSearch(entry) {
  fs.appendFileSync(SEARCH_LOG, JSON.stringify({ ts: nowISO(), ...entry }) + '\n', 'utf8');
}

// ---------------------------------------------------------------------------
// Resolvers. esearch -> pmids; esummary -> title/year/pubtypes; efetch -> abstracts.
// ---------------------------------------------------------------------------
const stripTags = (s) => String(s || '')
  .replace(/<[^>]+>/g, ' ')
  .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&')
  .replace(/&quot;/g, '"').replace(/&apos;/g, "'")
  .replace(/&#x([0-9a-fA-F]+);/g, (_, h) => String.fromCodePoint(parseInt(h, 16)))
  .replace(/&#([0-9]+);/g, (_, d) => String.fromCodePoint(Number(d)))
  .replace(/\s+/g, ' ').trim();

function parsePubmedArticlesXML(xml) {
  const out = new Map();
  for (const m of xml.matchAll(/<PubmedArticle>([\s\S]*?)<\/PubmedArticle>/g)) {
    const body = m[1];
    const pmid = (body.match(/<PMID[^>]*>(\d+)<\/PMID>/) || [])[1];
    if (!pmid) continue;
    const title = stripTags((body.match(/<ArticleTitle[^>]*>([\s\S]*?)<\/ArticleTitle>/) || [])[1]);
    const journal = stripTags((body.match(/<Journal>[\s\S]*?<Title>([\s\S]*?)<\/Title>/) || [])[1]);
    const year = Number((body.match(/<PubDate>[\s\S]*?<Year>(\d{4})<\/Year>/) || [])[1]) || null;
    const parts = [...body.matchAll(/<AbstractText[^>]*>([\s\S]*?)<\/AbstractText>/g)].map((a) => stripTags(a[1]));
    const labels = [...body.matchAll(/<AbstractText[^>]*Label="([^"]*)"[^>]*>/g)].map((a) => a[1]);
    const abstract = parts.map((p, i) => (labels[i] ? `${labels[i]}: ${p}` : p)).join(' ').trim();
    const types = [...body.matchAll(/<PublicationType[^>]*>([\s\S]*?)<\/PublicationType>/g)].map((t) => stripTags(t[1]));
    out.set(pmid, { pmid, title, journal, year, abstract, publication_types: types });
  }
  return out;
}

async function esearch(query, { logMeta }) {
  const url = `${EUTILS}/esearch.fcgi?db=pubmed&retmode=json&retmax=12&term=${encodeURIComponent(query)}&tool=${TOOL_PARAM}`;
  let json;
  try { json = JSON.parse(await throttled(url)); }
  catch (e) { logSearch({ host: 'eutils', kind: 'esearch', query, error: e.message, ...logMeta }); return { count: 0, pmids: [], error: e.message }; }
  const count = Number(json.esearchresult?.count ?? 0);
  const pmids = json.esearchresult?.idlist || [];
  logSearch({ host: 'eutils', kind: 'esearch', query, hits: count, screened: pmids.length, ...logMeta });
  return { count, pmids };
}

async function europepmcSearch(query, { logMeta }) {
  const url = `${EUROPEPMC}?query=${encodeURIComponent(query)}&format=json&pageSize=25`;
  let json;
  try { json = JSON.parse(await throttled(url)); }
  catch (e) { logSearch({ host: 'europepmc', kind: 'search', query, error: e.message, ...logMeta }); return { count: 0, pmids: [], error: e.message }; }
  const hits = json.hitCount ?? 0;
  const pmids = (json.resultList?.result || []).map((r) => r.pmid).filter(Boolean).slice(0, 12);
  logSearch({ host: 'europepmc', kind: 'search', query, hits, screened: pmids.length, ...logMeta });
  return { count: hits, pmids };
}

async function esummary(pmids, { logMeta }) {
  if (!pmids.length) return new Map();
  const url = `${EUTILS}/esummary.fcgi?db=pubmed&retmode=json&id=${pmids.join(',')}&tool=${TOOL_PARAM}`;
  const json = JSON.parse(await throttled(url));
  const out = new Map();
  for (const p of pmids) {
    const rec = json.result?.[String(p)];
    if (rec && !rec.error) {
      out.set(String(p), {
        pmid: String(p),
        title: rec.title || '',
        year: Number((rec.pubdate || '').slice(0, 4)) || null,
        pubtypes: rec.pubtype || [],
        journal: rec.fulljournalname || rec.source || '',
      });
    }
  }
  logSearch({ host: 'eutils', kind: 'esummary', ids: pmids.length, ...logMeta });
  return out;
}

async function efetchAbstracts(pmids, { logMeta }) {
  const need = [];
  for (const p of pmids) {
    const f = path.join(ABS_CACHE, `${p}.json`);
    if (!fs.existsSync(f)) need.push(p);
  }
  if (need.length) {
    for (let i = 0; i < need.length; i += 8) {
      const chunk = need.slice(i, i + 8);
      const url = `${EUTILS}/efetch.fcgi?db=pubmed&retmode=xml&tool=${TOOL_PARAM}&id=${chunk.join(',')}`;
      const xml = await throttled(url);
      const got = parsePubmedArticlesXML(xml);
      for (const [pmid, rec] of got) {
        fs.writeFileSync(path.join(ABS_CACHE, `${pmid}.json`), JSON.stringify(rec, null, 1) + '\n', 'utf8');
      }
      logSearch({ host: 'eutils', kind: 'efetch', ids: chunk.length, got: got.size, ...logMeta });
    }
  }
  const out = new Map();
  for (const p of pmids) {
    try { out.set(String(p), JSON.parse(fs.readFileSync(path.join(ABS_CACHE, `${p}.json`), 'utf8'))); } catch { out.set(String(p), null); }
  }
  return out;
}

// ---------------------------------------------------------------------------
// Query generation. Failure-phrased per the handoff; deterministic from the
// record's own interventions and targets.
// ---------------------------------------------------------------------------
const cleanName = (s) => String(s || '')
  .replace(/\(.*?\)/g, '')
  .replace(/\s+as\s+.*/i, '')
  .replace(/\s+arm\b.*$/i, '')
  .replace(/[^\p{L}\p{N}\s-]/gu, '')
  .trim();

function queriesFor(rec) {
  const drugs = [...new Set((rec.interventions || [])
    .map((i) => cleanName(i.name).toLowerCase())
    .filter((n) => n.length >= 3))]
    .slice(0, 4);
  const targets = [...new Set((rec.targets || [])
    .map((t) => t.symbol).filter(Boolean))].slice(0, 3);
  const qs = [];
  const ak = '(akathisia[tiab] OR "restless legs"[tiab] OR restlessness[tiab])';
  const neg = '(placebo[tiab] OR "no significant"[tiab] OR negative[tiab] OR "did not"[tiab] OR "failed to"[tiab] OR "no effect"[tiab])';
  for (const d of drugs.slice(0, 2)) {
    qs.push({ surface: 1, host: 'eutils', query: `"${d}"[tiab] AND ${ak} AND ${neg}` });
  }
  if (drugs.length) qs.push({ surface: 2, host: 'eutils', query: `"${drugs[0]}"[tiab] AND (akathisia[tiab] OR "antipsychotic-induced"[tiab]) AND (worsen[tiab] OR exacerbate[tiab] OR induce[tiab] OR "adverse effect"[tiab])` });
  else if (targets.length) qs.push({ surface: 2, host: 'eutils', query: `(${targets.map((t) => `${t}[tiab]`).join(' OR ')}) AND ${ak} AND (worsen[tiab] OR exacerbate[tiab] OR induce[tiab])` });
  if (drugs[1]) qs.push({ surface: 3, host: 'eutils', query: `"${drugs[1]}"[tiab] AND ${ak}` });
  else if (drugs[0]) qs.push({ surface: 3, host: 'eutils', query: `"${drugs[0]}"[tiab] AND ${ak}` });
  else if (targets[0]) qs.push({ surface: 3, host: 'eutils', query: `${targets[0]}[tiab] AND ${ak}` });
  // Surfaces 8 (drug-free persistence) and 9 (acute-framework transfer), added
  // for runs after the first (handoff 2026-09-25 T2): does the persistent /
  // tardive / post-withdrawal literature on this record's agents or targets
  // contradict it, or show the acute-state evidence failing to transfer?
  if (RUN.run !== DEFAULT_RUN) {
    const subj = drugs.length ? drugs.slice(0, 2).map((d) => `"${d}"[tiab]`) : targets.map((t) => `${t}[tiab]`);
    if (subj.length) {
      qs.push({ surface: 8, host: 'eutils', query: `(${subj.join(' OR ')}) AND (akathisia[tiab] OR restlessness[tiab]) AND (persistent[tiab] OR tardive[tiab] OR chronic[tiab] OR withdrawal[tiab] OR discontinuation[tiab])` });
    }
  }
  return { drugs, targets, qs };
}

// ---------------------------------------------------------------------------
// Modes
// ---------------------------------------------------------------------------
function loadVerdicts() {
  if (fs.existsSync(VERDICTS)) return readJSON(VERDICTS);
  const sel = readJSON(SELECTION);
  if (RUN.run !== DEFAULT_RUN) {
    return {
      generated_at: sel.generated_at, // selection's HEAD commit date, not the wall clock
      contract: 'skeptic contract_version 1 (cureallaka@df1fe12aa524 agents/roles/skeptic.md) + attack surfaces 8 (drug-free persistence) and 9 (acute-framework transfer) from runs/HANDOFF-2026-09-25.md T2',
      adjudicator: 'model judgement (Claude Opus 5)',
      adjudicator_caveat: 'one model seat, not a panel; a different model family from the corpus generators (z-ai/glm-5.3-flash; Ox Alpha, GLM-series); evidence identifiers and quotes are verified deterministically, relevance judgements are not',
      selection: { file: `${RUN.REL}/selection.json`, rule: sel.rule_id || null, pathways_sha: sel.selection.pathways_sha },
      items: [],
    };
  }
  return {
    generated_at: nowISO(),
    contract: 'skeptic contract_version 1 (cureallaka@367e3c840f1a agents/roles/skeptic.md)',
    adjudicator: 'model judgement - GLM 5.3 Flash (Max-Thinking)',
    adjudicator_caveat: 'same model family as the corpus generator (z-ai/glm-5.3-flash; Ox Alpha, GLM-series); evidence identifiers and quotes are verified deterministically, relevance judgements are not',
    selection: { file: `${RUN.REL}/selection.json`, pathways_sha: sel.selection.pathways_sha },
    items: [],
  };
}

function itemFor(vdoc, rank) {
  let it = vdoc.items.find((x) => x.rank === rank);
  if (!it) {
    const sel = readJSON(SELECTION);
    const s = sel.items.find((x) => x.rank === rank);
    if (!s) throw new Error(`rank ${rank} not in selection`);
    it = {
      rank, slug: s.slug, status: 'pending', core_claim: null, verdict: null,
      attack_surfaces_tried: [], queries: [], findings: [], supporting_noted: [], reason: null,
    };
    vdoc.items.push(it);
  }
  vdoc.items.sort((a, b) => a.rank - b.rank);
  return it;
}

function parseRange(arg) {
  const [a, b] = String(arg).split('-').map(Number);
  const lo = b === undefined ? a : a, hi = b === undefined ? a : b;
  const out = [];
  for (let i = lo; i <= hi; i++) out.push(i);
  return out;
}

async function doBatch(range) {
  const sel = readJSON(SELECTION);
  const items = loadVerdicts();
  const candidatesPath = path.join(CACHE, 'candidates.json');
  const candidates = fs.existsSync(candidatesPath) ? readJSON(candidatesPath) : {};
  for (const rank of range) {
    const s = sel.items.find((x) => x.rank === rank);
    if (!s) throw new Error(`rank ${rank} not in selection`);
    const rec = readJSON(path.join(DIRS.root, s.file));    const it = itemFor(items, rank);
    const { drugs, targets, qs } = queriesFor(rec);
    console.log(`\n=== #${rank} ${s.slug} (composite ${s.composite})`);
    console.log(`    one_line: ${(rec.one_line || '').slice(0, 140)}`);
    console.log(`    interventions: ${JSON.stringify(drugs)} | targets: ${JSON.stringify(targets)}`);
    const perQuery = [];
    const allPmids = new Set();
    for (const q of qs) {
      let r = await esearch(q.query, { logMeta: { rank, slug: s.slug, surface: q.surface } });
      let host = 'eutils';
      if (r.count === 0 && !r.error) {
        // esearch is strict about phrase+boolean quoting; give Europe PMC one try
        const eq = `${q.query.replace(/\[tiab\]/g, '')} AND (akathisia OR restlessness)`;
        const er = await europepmcSearch(eq, { logMeta: { rank, slug: s.slug, surface: q.surface } });
        host = 'europepmc';
        r = { count: er.count, pmids: er.pmids };
      }
      const screened = [];
      if (r.pmids.length) {
        const sums = await esummary(r.pmids.slice(0, 8), { logMeta: { rank, slug: s.slug } });
        for (const p of r.pmids.slice(0, 8)) {
          const m = sums.get(String(p));
          if (!m) continue;
          screened.push(p);
          allPmids.add(String(p));
          console.log(`    [s${q.surface} ${host}] ${p} (${m.year}) ${m.title.slice(0, 105)}`);
        }
      }
      perQuery.push({ host, query: q.query, hits: r.count, screened_pmids: screened, surface: q.surface });
      it.queries = it.queries.filter((x) => x.query !== q.query);
      it.queries.push({ host, query: q.query, hits: r.count, screened_pmids: screened });
    }
    // Cache abstracts for everything surfaced so the skeptic reads from disk.
    if (allPmids.size) await efetchAbstracts([...allPmids], { logMeta: { rank, slug: s.slug } });
    candidates[s.slug] = perQuery;
    fs.writeFileSync(candidatesPath, JSON.stringify(candidates, null, 1) + '\n');
    it.status = 'pending';
    fs.writeFileSync(VERDICTS, JSON.stringify(items, null, 2) + '\n');
  }
  console.log(`\nbatch done: ${range.length} record(s). Next: read abstracts (--abstract R PMID), write cache/decisions-manual.json, then --decide.`);
}

function doAbstract(rank, pmid) {
  const f = path.join(ABS_CACHE, `${pmid}.json`);
  if (!fs.existsSync(f)) { console.error(`no cached abstract for ${pmid}`); process.exit(1); }
  const a = JSON.parse(fs.readFileSync(f, 'utf8'));
  const dc = designClassFor(a.publication_types || []);
  console.log(`PMID ${a.pmid} (${a.year}) [${(a.publication_types || []).join('; ') || 'no pubtypes'}]`);
  console.log(`design_class: ${dc.design_class}`);
  console.log(`TITLE: ${a.title}`);
  console.log(`JOURNAL: ${a.journal}`);
  console.log(`\n${a.abstract || '(no abstract on PubMed)'}`);
}

function normaliseWs(s) { return String(s || '').replace(/\s+/g, ' ').trim(); }

function doDecide(range) {
  if (!fs.existsSync(DECISIONS)) { console.error(`no ${path.relative(DIRS.root, DECISIONS)}`); process.exit(1); }
  const decisions = readJSON(DECISIONS);
  const items = loadVerdicts();
  const allowed = ['REFUTED', 'WEAKENED', 'SURVIVED_SEARCHED', 'INSUFFICIENT'];
  let applied = 0, refused = 0;
  for (const rank of range) {
    const d = decisions[String(rank)] || decisions[rank];
    if (!d) { console.log(`  #${rank}: no decision in decisions-manual.json, skipped`); continue; }
    const it = itemFor(items, rank);
    if (!allowed.includes(d.verdict)) { console.log(`  #${rank}: bad verdict "${d.verdict}", skipped`); continue; }
    // Deterministic pre-check: every finding's quote must be a
    // whitespace-normalised substring of the cached abstract for its PMID.
    let okFindings = true;
    for (const fnd of d.findings || []) {
      const abs = path.join(ABS_CACHE, `${fnd.pmid}.json`);
      if (!fs.existsSync(abs)) { console.log(`  #${rank} REFUSED finding pmid ${fnd.pmid}: not in abstract cache`); okFindings = false; refused++; continue; }
      const a = JSON.parse(fs.readFileSync(abs, 'utf8'));
      if (!normaliseWs(a.abstract || '').includes(normaliseWs(fnd.quote))) {
        console.log(`  #${rank} REFUSED finding pmid ${fnd.pmid}: quote is not a verbatim substring of the cached abstract`);
        okFindings = false; refused++;
        continue;
      }
      const dc = designClassFor(a.publication_types || []);
      fnd.title = a.title; fnd.year = a.year; fnd.publication_types = a.publication_types || []; fnd.design_class = dc.design_class;
    }
    if (!okFindings && (d.verdict === 'REFUTED' || d.verdict === 'WEAKENED') && !(d.findings || []).length === false) {
      // A REFUTED/WEAKENED with all findings refused would be a kill with no
      // grounded identifier - the contract forbids it. Downgrade to pending.
      console.log(`  #${rank}: verdict ${d.verdict} has no surviving finding; left PENDING`);
      continue;
    }
    it.core_claim = d.core_claim || it.core_claim;
    it.verdict = d.verdict;
    it.attack_surfaces_tried = d.attack_surfaces_tried || it.attack_surfaces_tried;
    it.findings = d.findings || [];
    it.supporting_noted = d.supporting_noted || [];
    it.reason = d.reason || it.reason;
    it.status = 'done';
    applied++;
    console.log(`  #${rank} ${it.slug}: ${it.verdict} (${(it.findings || []).length} finding(s), ${(it.queries || []).length} queries)`);
  }
  fs.writeFileSync(VERDICTS, JSON.stringify(items, null, 2) + '\n');
  const counts = {};
  for (const x of items.items) counts[x.verdict || 'PENDING'] = (counts[x.verdict || 'PENDING'] || 0) + 1;
  console.log(`\ndecide done: ${applied} applied, ${refused} finding(s) refused. Tally: ${JSON.stringify(counts)}`);
}

function doList() {
  const items = loadVerdicts();
  const counts = {};
  for (const x of items.items) counts[x.verdict || 'PENDING'] = (counts[x.verdict || 'PENDING'] || 0) + 1;
  console.log(`verdicts: ${JSON.stringify(counts)}`);
  for (const x of items.items) console.log(`  #${String(x.rank).padStart(2)} ${x.verdict || 'PENDING '.padEnd(17)} ${x.slug}`);
}

const range = argFlag('batch', null);
if (range) { await doBatch(parseRange(range)); }
else if (argFlag('decide', null)) { doDecide(parseRange(argFlag('decide'))); }
else if (argFlag('list', false)) { doList(); }
else if (argFlag('custom', null)) {
  // form: --custom <rank> <surface> <query text with spaces>
  const ai = process.argv.indexOf('--custom');
  const rank = Number(process.argv[ai + 1]);
  const surface = Number(process.argv[ai + 2]);
  const query = process.argv.slice(ai + 3).join(' ').trim();
  const sel = readJSON(SELECTION);
  const s = sel.items.find((x) => x.rank === rank);
  if (!s) throw new Error(`rank ${rank} not in selection`);
  const items = loadVerdicts();
  const it = itemFor(items, rank);
  let r = await esearch(query, { logMeta: { rank, slug: s.slug, surface, custom: true } });
  let host = 'eutils';
  if (r.count === 0 && !r.error) {
    const er = await europepmcSearch(query, { logMeta: { rank, slug: s.slug, surface, custom: true } });
    host = 'europepmc';
    r = { count: er.count, pmids: er.pmids };
  }
  const screened = [];
  if (r.pmids.length) {
    const sums = await esummary(r.pmids.slice(0, 10), { logMeta: { rank, slug: s.slug, custom: true } });
    for (const p of r.pmids.slice(0, 10)) {
      const m = sums.get(String(p));
      if (!m) continue;
      console.log(`    [custom s${surface} ${host}] ${p} (${m.year}) ${m.title.slice(0, 110)}`);
      screened.push(p);
    }
    await efetchAbstracts(screened, { logMeta: { rank, slug: s.slug, custom: true } });
  }
  it.queries = it.queries.filter((x) => x.query !== query);
  it.queries.push({ host, query, hits: r.count, screened_pmids: screened });
  fs.writeFileSync(VERDICTS, JSON.stringify(items, null, 2) + '\n');
  console.log(`    logged: hits=${r.count} screened=${screened.length}`);
}
else if (argFlag('abstract', null)) {
  // form: --abstract <rank> <pmid>  (two separate argv entries)
  const ai2 = process.argv.indexOf('--abstract');
  doAbstract(Number(process.argv[ai2 + 1]), String(process.argv[ai2 + 2] || '').trim());
}
else {
  console.log('usage: --batch 1-10 | --decide 1-10 | --custom <rank> <surface> <query> | --abstract <rank> <pmid> | --list');
}
