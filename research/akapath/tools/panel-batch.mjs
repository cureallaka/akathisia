#!/usr/bin/env node
// T5 (handoff 2026-09-25): build BLINDED batch files for one seat of the
// cross-family QA panel, plus the hidden key files the judge never reads.
//
//   node tools/panel-batch.mjs --which calibration   -> calibration-390.json (+ -key.json)
//   node tools/panel-batch.mjs --which band          -> band-838.json        (+ -key.json)
//   node tools/panel-batch.mjs --which both
//
// Blinding rule, from the registration: the judge sees the evidence claim, the
// pathway one_line, the claimed tier, the candidate PMID, its title and abstract.
// It never sees the retrieval cosine, any prior choice, or any prior note - those
// live only in the key file.
//
// Abstracts come from caches already on disk (the Pass C runs and the akagrid
// backfill cache). Missing ones are fetched with batched efetch, 200 PMIDs per
// request, throttled and cached; pass --offline to skip fetching entirely.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, readJSON, writeJSON, argFlag, sleep } from './lib/core.mjs';

const OUT_DIR = path.join(DIRS.runs, 'adjudication-panel-2026-09-25');
const CACHE = path.join(OUT_DIR, 'cache');
const ABS_DIRS = [
  path.join(DIRS.runs, 'falsify-2026-09-25', 'cache', 'abstracts'),
  path.join(DIRS.runs, 'falsify-2026-09-23', 'cache', 'abstracts'),
  path.join(DIRS.runs, 'akagrid-backfill', 'abstracts-cache'),
  path.join(DIRS.runs, '_handoff-2026-09-25', 'panel-abstracts'),
];
const FETCH_DIR = path.join(DIRS.runs, '_handoff-2026-09-25', 'panel-abstracts');
const EUTILS = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils';
const TOOL_PARAM = 'akathisia-research-program';
const MIN_INTERVAL_MS = 2500;
const OFFLINE = !!argFlag('offline', false);
const WHICH = String(argFlag('which', 'both'));

const DECISIONS_390 = path.join(DIRS.runs, 'adjudication-kit-2026-09-23', 'model-review', 'threshold-extension', 'decisions-all-390.json');

// --- abstract lookup ---------------------------------------------------------
const abstractCache = new Map();
function cachedAbstract(pmid) {
  if (abstractCache.has(pmid)) return abstractCache.get(pmid);
  for (const dir of ABS_DIRS) {
    const f = path.join(dir, `${pmid}.json`);
    if (!fs.existsSync(f)) continue;
    try {
      const j = JSON.parse(fs.readFileSync(f, 'utf8'));
      const rec = { title: j.title || j.actual_title || '', abstract: j.abstract || '', year: j.year ?? null, publication_types: j.publication_types || [] };
      if (rec.abstract || rec.title) { abstractCache.set(pmid, rec); return rec; }
    } catch { /* next dir */ }
  }
  abstractCache.set(pmid, null);
  return null;
}

const stripTags = (s) => String(s || '').replace(/<[^>]+>/g, ' ')
  .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&')
  .replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/\s+/g, ' ').trim();

async function fetchAbstracts(pmids) {
  if (OFFLINE || !pmids.length) return;
  fs.mkdirSync(FETCH_DIR, { recursive: true });
  fs.mkdirSync(CACHE, { recursive: true });
  let last = 0;
  for (let i = 0; i < pmids.length; i += 200) {
    const chunk = pmids.slice(i, i + 200);
    const url = `${EUTILS}/efetch.fcgi?db=pubmed&retmode=xml&tool=${TOOL_PARAM}&id=${chunk.join(',')}`;
    const digest = crypto.createHash('sha256').update(url).digest('hex');
    const file = path.join(CACHE, `${digest}.xml`);
    let xml;
    if (fs.existsSync(file)) xml = fs.readFileSync(file, 'utf8');
    else {
      const wait = last + MIN_INTERVAL_MS - Date.now();
      if (wait > 0) await sleep(wait);
      last = Date.now();
      const res = await fetch(url, { headers: { 'User-Agent': 'akapath/0.1 (research tooling)' } });
      if (!res.ok) { process.stderr.write(`  ! efetch HTTP ${res.status} for chunk ${i / 200 + 1}\n`); continue; }
      xml = await res.text();
      fs.writeFileSync(file, xml, 'utf8');
    }
    for (const m of xml.matchAll(/<PubmedArticle>([\s\S]*?)<\/PubmedArticle>/g)) {
      const body = m[1];
      const pmid = (body.match(/<PMID[^>]*>(\d+)<\/PMID>/) || [])[1];
      if (!pmid) continue;
      const title = stripTags((body.match(/<ArticleTitle[^>]*>([\s\S]*?)<\/ArticleTitle>/) || [])[1]);
      const year = Number((body.match(/<PubDate>[\s\S]*?<Year>(\d{4})<\/Year>/) || [])[1]) || null;
      const parts = [...body.matchAll(/<AbstractText[^>]*>([\s\S]*?)<\/AbstractText>/g)].map((a) => stripTags(a[1]));
      const labels = [...body.matchAll(/<AbstractText[^>]*Label="([^"]*)"[^>]*>/g)].map((a) => a[1]);
      const abstract = parts.map((p, k) => (labels[k] ? `${labels[k]}: ${p}` : p)).join(' ').trim();
      const types = [...body.matchAll(/<PublicationType[^>]*>([\s\S]*?)<\/PublicationType>/g)].map((t) => stripTags(t[1]));
      fs.writeFileSync(path.join(FETCH_DIR, `${pmid}.json`), JSON.stringify({ pmid, title, year, abstract, publication_types: types }, null, 1) + '\n', 'utf8');
      abstractCache.delete(pmid);
    }
    process.stderr.write(`  fetched chunk ${i / 200 + 1}/${Math.ceil(pmids.length / 200)}\n`);
  }
}

// --- candidate inventory -----------------------------------------------------
const records = loadPathways().map((x) => x.data);
const isPersistent = (r) => r.status !== 'merged'
  && (r.phenotype_ratings?.withdrawal?.effect ?? 0) >= 2
  && (r.phenotype_ratings?.chronic?.effect ?? 0) >= 2;

// Every akagrid-origin backfilled citation, addressed as <slug>#<entry_index>.
const candidates = [];
for (const r of records) {
  (r.evidence || []).forEach((e, idx) => {
    for (const c of e.citations || []) {
      if (c.verification?.state !== 'backfilled') continue;
      if (c.verification?.retrieved_by !== 'akagrid-lit-index') continue;
      candidates.push({
        id: `${r.slug}#${idx}`,
        slug: r.slug,
        entry_index: idx,
        pmid: String(c.pmid),
        claimed_tier: e.tier,
        claim: e.claim,
        one_line: r.one_line,
        persistent_priority: isPersistent(r),
        cosine: c.verification?.cosine ?? null,   // KEY ONLY
      });
    }
  });
}

function buildBatch(list, name, extraKey = {}) {
  const items = list.map((c) => {
    const a = cachedAbstract(c.pmid);
    return {
      id: c.id,
      kind: 'backfill',
      claim: c.claim,
      pathway_one_line: c.one_line,
      claimed_tier: c.claimed_tier,
      pmid: c.pmid,
      title: a?.title || null,
      year: a?.year ?? null,
      publication_types: a?.publication_types || [],
      abstract: a?.abstract || null,
      abstract_available: !!(a && a.abstract),
    };
  });
  const key = list.map((c) => ({ id: c.id, slug: c.slug, entry_index: c.entry_index, pmid: c.pmid, cosine: c.cosine, persistent_priority: c.persistent_priority, ...(extraKey[c.id] || {}) }));
  const batch = {
    schema: 'akapath-panel-batch/1',
    batch: name,
    blinding: 'the judge sees claim, pathway one_line, claimed tier, PMID, title and abstract only - no cosine, no prior choice, no prior note',
    rubric: ['SUPPORTS', 'ON_TOPIC_NOT_SUPPORTING', 'OFF_TOPIC', 'UNSURE'],
    items,
  };
  writeJSON(path.join(OUT_DIR, `${name}.json`), batch);
  writeJSON(path.join(OUT_DIR, `${name}-key.json`), { schema: 'akapath-panel-key/1', batch: name, note: 'hidden keys - a judging seat must never read this file', items: key });
  const withAbs = items.filter((x) => x.abstract_available).length;
  console.log(`wrote ${name}.json: ${items.length} item(s), ${withAbs} with an abstract, ${items.length - withAbs} without`);
  return batch;
}

fs.mkdirSync(OUT_DIR, { recursive: true });

// calibration: the 390 already-decided ids (choices/notes go to the key only).
// These ids are resolved straight against the records, NOT against the current
// backfilled set: the 2026-09-23 panel's decisions were applied in August, so 389
// of the 390 citations are now `verified` or `rejected` rather than `backfilled`.
// A calibration seat must see exactly the rows the first panel saw.
if (WHICH === 'calibration' || WHICH === 'both') {
  const decided = readJSON(DECISIONS_390);
  const byId = new Map(decided.items.map((it) => [it.id, it]));
  const bySlug = new Map(records.map((r) => [r.slug, r]));
  const list = [];
  const missing = [];
  for (const [id, it] of byId) {
    const m = /^(.*)#(\d+)$/.exec(id);
    const r = m && bySlug.get(m[1]);
    const e = r && (r.evidence || [])[Number(m[2])];
    const c = e && (e.citations || []).find((x) => x.pmid);
    if (!c) { missing.push(id); continue; }
    list.push({
      id,
      slug: m[1],
      entry_index: Number(m[2]),
      pmid: String(c.pmid),
      claimed_tier: e.tier,
      claim: e.claim,
      one_line: r.one_line,
      persistent_priority: isPersistent(r),
      cosine: c.verification?.cosine ?? null,
      current_state: c.verification?.state ?? null,
    });
  }
  const extraKey = {};
  for (const c of list) extraKey[c.id] = { prior_choice: byId.get(c.id).choice, prior_note: byId.get(c.id).note ?? null, current_state: c.current_state };
  const need = [...new Set(list.filter((c) => !cachedAbstract(c.pmid)).map((c) => c.pmid))];
  if (need.length) { console.log(`calibration: fetching ${need.length} missing abstract(s)`); await fetchAbstracts(need); }
  buildBatch(list, 'calibration-390', extraKey);
  if (missing.length) console.log(`  note: ${missing.length} decided id(s) no longer resolve to a citation on disk`);
}

// band: every akagrid backfilled candidate that is NOT in the decided set
if (WHICH === 'band' || WHICH === 'both') {
  const decided = readJSON(DECISIONS_390);
  const decidedIds = new Set(decided.items.map((it) => it.id));
  const list = candidates.filter((c) => !decidedIds.has(c.id));
  const need = [...new Set(list.filter((c) => !cachedAbstract(c.pmid)).map((c) => c.pmid))];
  if (need.length) { console.log(`band: fetching ${need.length} missing abstract(s)`); await fetchAbstracts(need); }
  buildBatch(list, 'band-838');
}
