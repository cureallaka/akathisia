// oe-harvest - candidate-reference extraction from OpenEvidence answers, for
// cite-oe. Run #1 measured (runs/cite-oe-control-results.json + OVERNIGHT-REPORT
// section 4) that OE's ANSWER PROSE discussed true papers its citations.json
// artifact did not contain (Kapur & Seeman 2001 / 11229973, Maini Rekdal 2019 /
// 31196984, Aston-Jones & Cohen 2005 / 16022602): the citation list is a LOSSY
// view of what OE actually used. Harvesting only citations.json throws away
// recall on asks that have already been paid for.
//
// This module extracts candidates from BOTH sources:
//   1. the citations array (the existing cite-oe behaviour, byte-identical);
//   2. the answer prose (answer.md) plus article.json's annotation rationales:
//      - PubMed hrefs and bare PMIDs (title carried in the link text),
//      - DOIs (resolved to PMIDs via PubMed esearch term=<doi>[AID]),
//      - author-year mentions ("Aston-Jones & Cohen, 2005", "Sykes et al.
//        (2017)", "Seeman and Kapur proposed...", "Maini Rekdal et al.")
//        resolved via PubMed esearch author searches, ranked by title-vs-context
//        containment.
//
// GATE 1 semantics are unchanged and still live in cite-oe.mjs: existence in
// PubMed + title classify() >= 0.5 + Crossref validated. Prose candidates carry
// crossref_status "validated" when their DOI validates at Crossref, or
// "not_applicable_prose" when they have no DOI (their identity anchor is the
// PubMed existence + title/context check instead). That widening is logged as a
// unilateral decision in OVERNIGHT-REPORT-2 and the promotion preview splits
// harvest_source so the maintainer can see exactly which attachments came from prose.
//
// All network calls are E-utilities (free) and api.crossref.org (free), both
// throttled. E-utilities ceiling is 3 req/s; 350ms spacing keeps us under it.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, sleep } from './core.mjs';
import { fetchSummaries, titleSimilarity, euThrottled } from './pubmed.mjs';

const EUTILS = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils';
const CROSSREF = 'https://api.crossref.org';
const MIN_INTERVAL_MS = 350;
let lastCr = 0;

async function throttledFetch(url, kind = 'eu') {
  if (kind === 'eu') return euThrottled(url); // shared E-utilities limiter
  const wait = lastCr + MIN_INTERVAL_MS - Date.now();
  if (wait > 0) await sleep(wait);
  lastCr = Date.now();
  const res = await fetch(url, { headers: { 'User-Agent': 'akapath/0.1 (research tooling; mailto:cite-oe@akapath.local)' } });
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
  return res;
}

// Persistent esearch cache so repeated offline experiment runs cost nothing.
const SEARCH_CACHE_PATH = path.join(DIRS.runs, 'cite-oe-harvest-cache.json');
const searchCache = (fs.existsSync(SEARCH_CACHE_PATH) ? JSON.parse(fs.readFileSync(SEARCH_CACHE_PATH, 'utf8')) : { esearch: {}, crossref: {} });
const saveSearchCache = () => { try { fs.writeFileSync(SEARCH_CACHE_PATH, JSON.stringify(searchCache)); } catch {} };

export function flushHarvestCache() { saveSearchCache(); }

async function esearch(term, retmax = 5) {
  const key = `${term}||${retmax}`;
  if (searchCache.esearch[key]) return searchCache.esearch[key];
  // sort=relevance: E-utilities defaults to most-recent, which buries the
  // classic papers author-year mentions are usually about.
  const url = `${EUTILS}/esearch.fcgi?db=pubmed&retmode=json&retmax=${retmax}&sort=relevance&term=${encodeURIComponent(term)}`;
  let out = [];
  let ok = false;
  for (let attempt = 0; attempt < 2; attempt++) {
    try {
      const res = await throttledFetch(url);
      const json = await res.json();
      out = json.esearchresult?.idlist || [];
      ok = true; // a genuine empty result is cacheable; a 429's empty one is NOT
      break;
    } catch (e) {
      if (attempt === 0 && /429/.test(e.message)) { await sleep(1200); continue; }
      out = [];
      break;
    }
  }
  if (ok) {
    searchCache.esearch[key] = out;
    saveSearchCache();
  }
  return out;
}

const STOPWORDS = new Set(['about', 'above', 'after', 'again', 'against', 'their', 'there', 'these', 'those', 'through', 'under', 'until', 'very', 'which', 'while', 'with', 'without', 'within', 'would', 'could', 'should', 'where', 'between', 'because', 'before', 'being', 'been', 'both', 'each', 'from', 'have', 'more', 'most', 'only', 'over', 'same', 'some', 'such', 'than', 'that', 'this', 'when', 'also', 'into']);

async function crossrefByDoi(doi) {
  if (!doi) return null;
  const key = String(doi).toLowerCase();
  if (key in searchCache.crossref) return searchCache.crossref[key];
  let out = null;
  try {
    const res = await throttledFetch(`${CROSSREF}/works/${encodeURIComponent(key)}`, 'cr');
    if (res.status === 404) out = { status: 'not_found' };
    else {
      const json = await res.json();
      const w = json?.message ?? null;
      out = w ? { status: 'validated', doi: w.DOI, title: (w.title || [])[0] || null } : { status: 'not_found' };
    }
  } catch (e) { out = { status: 'error', message: e.message }; }
  searchCache.crossref[key] = out;
  saveSearchCache();
  return out;
}

// DOI -> PMID via E-utilities; <doi>[AID] resolves cleanly for journal articles.
async function pmidFromDoi(doi) {
  const ids = await esearch(`${doi}[AID]`, 3);
  return ids[0] || null;
}

// ---------------------------------------------------------------- mentions --

// Surname-ish token: capitalised, may be hyphenated or compound ("Maini Rekdal").
const NAME = String.raw`[A-Z][A-Za-z'\u2019-]+(?:\s+[A-Z][A-Za-z'\u2019-]+)?`;

// Mentions of the forms:
//   M1 pair+year   "Aston-Jones & Cohen, 2005" / "Kapur and Seeman (2001)"
//   M2 etal+year   "Sykes et al. (2017)" / "Sekar et al. 2016"
//   M3 pair        "Seeman and Kapur proposed" (no year)
//   M4 etal        "Maini Rekdal et al." (no year)
export function extractMentions(text) {
  const out = [];
  const sentences = [];
  {
    // Sentence boundaries for context scoping (naive but adequate).
    let s = 0;
    const re = /[.!?]\s/g;
    let m;
    while ((m = re.exec(text))) { sentences.push([s, m.index + 1]); s = m.index + 1; }
    sentences.push([s, text.length]);
  }
  const sentenceAt = (idx) => {
    for (const [a, b] of sentences) if (idx >= a && idx < b) return text.slice(a, b);
    return text.slice(idx, idx + 300);
  };
  const push = (m, names, year, kind) => {
    const ctx = sentenceAt(m.index || 0).replace(/\s+/g, ' ');
    out.push({ kind, names, year: year ? Number(year) : null, context: ctx });
  };
  const rePairYear = new RegExp(`\\b(${NAME})\\s*(?:and|&|,)\\s*(${NAME})[^.\\n]{0,12}?\\(?((?:19|20)\\d{2})\\)?`, 'g');
  for (const m of text.matchAll(rePairYear)) push(m, [m[1], m[2]], m[3], 'pair_year');
  const reEtAlYear = new RegExp(`\\b(${NAME})\\s+et\\s+al\\.?\\s*[,;\\s]*\\(?((?:19|20)\\d{2})\\)?`, 'g');
  for (const m of text.matchAll(reEtAlYear)) push(m, [m[1]], m[2], 'etal_year');
  const rePairNoYear = new RegExp(`\\b(${NAME})\\s+(?:and|&)\\s+(${NAME})\\s+(?=proposed|argued|described|introduced|hypothesised|hypothesized|showed|demonstrated|found|reported|suggested|developed|formulated|reviewed)`, 'g');
  for (const m of text.matchAll(rePairNoYear)) push(m, [m[1], m[2]], null, 'pair_no_year');
  const reEtAlNoYear = new RegExp(`\\b(${NAME})\\s+et\\s+al\\.?(?=\\s+(?:used|showed|found|reported|demonstrated|directly|measured|concluded|noted|argued)|\\s*\\([^)\\d])`, 'g');
  for (const m of text.matchAll(reEtAlNoYear)) push(m, [m[1]], null, 'etal_no_year');
  // Dedupe identical (names,year) keeping the first (earliest context).
  const seen = new Set();
  return out.filter((r) => {
    const k = `${r.names.join('|').toLowerCase()}@${r.year ?? ''}`;
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
}

// ----------------------------------------------------------------- harvest --

function yearFrom(s) {
  const y = Number(String(s || '').match(/\b(1[89]\d{2}|20\d{2})\b/)?.[1]);
  return Number.isFinite(y) ? y : null;
}

// Candidate: { pmid, title(OE-side claimed title or ''), year, doi,
//              crossref_status, source, detail }
export function candidatesFromCitations(citations) {
  return (Array.isArray(citations) ? citations : [])
    .map((c, i) => ({
      pmid: c.pmid ? String(c.pmid) : null,
      title: c.title || '',
      year: yearFrom(c.published) || null,
      doi: c.doi || null,
      crossref_status: c.crossref?.status || null,
      source: 'citation_array',
      detail: `array[${i}]`,
    }))
    .filter((c) => c.pmid);
}

// Harvest prose candidates. `articleText` = answer.md + article.json annotation
// text. Resolutions hit E-utilities (author/DOI searches) + Crossref (DOI
// validation). Returns candidates WITHOUT pmids resolved yet flagged as
// unresolved (kept for reporting), and never includes an entry without a pmid.
export async function harvestProseCandidates({ proseText, claimText = '', summariesCache }) {
  const candidates = [];
  const text = String(proseText || '');
  if (!text) return candidates;
  // Context floor for mention-derived candidates: the resolved title must look
  // like what the sentence is about (containment denominator is the title, so
  // even a terse sentence clears this when it is the right topic). href/doi
  // candidates keep everything - the gate title check applies to them instead.
  // Rank-1 esearch results are exempt (see the mention loop below).
  const CONTEXT_FLOOR = 0.3;

  // 1. PubMed hrefs / bare PMIDs - the link text is the claimed title.
  const seenPmid = new Set();
  const reHref = /\[([^\]]{10,300})\]\((?:https?:\/\/)?(?:www\.)?pubmed\.ncbi\.nlm\.nih\.gov\/(\d{6,9})/g;
  for (const m of text.matchAll(reHref)) {
    const pmid = m[2];
    if (seenPmid.has(pmid)) continue;
    seenPmid.add(pmid);
    candidates.push({ pmid, title: m[1].trim(), year: yearFrom(m[1]) || yearFrom(text.slice(Math.max(0, m.index - 100), m.index + 200)), doi: null, crossref_status: 'not_applicable_prose', source: 'pubmed_href', detail: `href "${m[1].slice(0, 60)}"` });
  }
  const reBarePmid = /\bPMID[:\s]*(\d{6,9})\b/g;
  for (const m of text.matchAll(reBarePmid)) {
    const pmid = m[1];
    if (seenPmid.has(pmid)) continue;
    seenPmid.add(pmid);
    candidates.push({ pmid, title: '', year: null, doi: null, crossref_status: 'not_applicable_prose', source: 'bare_pmid', detail: 'bare PMID in prose' });
  }

  // 2. DOIs in prose (skip ones already inside a pubmed href).
  const reDoi = /\b(10\.\d{4,9}\/[-._;()/:A-Za-z0-9]+)/g;
  const seenDoi = new Set();
  for (const m of text.matchAll(reDoi)) {
    const doi = m[1].replace(/[.);,\s]+$/, '').toLowerCase();
    if (seenDoi.has(doi)) continue;
    seenDoi.add(doi);
    const cr = await crossrefByDoi(doi);
    if (!cr || cr.status !== 'validated') {
      candidates.push({ pmid: null, title: '', year: null, doi, crossref_status: cr?.status || 'error', source: 'doi', detail: `crossref ${cr?.status}` });
      continue;
    }
    const pmid = await pmidFromDoi(doi);
    candidates.push(pmid
      ? { pmid, title: cr.title || '', year: null, doi, crossref_status: 'validated', source: 'doi', detail: `doi->pmid` }
      : { pmid: null, title: cr.title || '', year: null, doi, crossref_status: 'validated', source: 'doi', detail: 'doi validated, no PMID via AID' });
  }

  // 3. Author-year / name mentions -> esearch, ranked by title-vs-context.
  const claimTokens = new Set(String(claimText).toLowerCase().split(/[^a-z0-9]+/).filter((w) => w.length > 3));
  const mentions = extractMentions(text);
  for (const men of mentions) {
    const terms = [];
    const [a, b] = men.names;
    // Context tokens (up to 5) from the mention's context + the claim, used as
    // a last-resort term conjunction when the bare author search is empty.
    const ctxTok = [...new Set(`${men.context} ${claimText}`.toLowerCase().split(/[^a-z0-9]+/).filter((w) => w.length > 4 && !STOPWORDS.has(w)))].slice(0, 5);
    if (a && b) {
      if (men.year) terms.push(`${a}[Author] AND ${b}[Author] AND ${men.year}[DP]`);
      terms.push(`${a}[Author] AND ${b}[Author]`);
      if (ctxTok.length >= 2) terms.push(`${a}[Author] AND ${b}[Author] AND ${ctxTok.join(' AND ')}`);
    } else if (a) {
      // UNQUOTED: quoted author phrases fail on compound surnames ("Maini
      // Rekdal" measures [] quoted, but unquoted relevance-sorts the true
      // paper to rank 1).
      if (men.year) terms.push(`${a}[Author] AND ${men.year}[DP]`);
      terms.push(`${a}[Author]`);
      // Compound surnames may also be indexed under the last token alone.
      const last = a.split(/\s+/).pop();
      if (last && last !== a && ctxTok.length >= 2) terms.push(`${last}[Author] AND ${ctxTok.join(' AND ')}`);
    }
    let ids = [];
    for (const t of terms) {
      ids = await esearch(t, 5);
      if (ids.length) break;
    }
    if (!ids.length) continue;
    const summaries = summariesCache ? await summariesCache(ids) : await fetchSummaries(ids);
    for (const [rank, pmid] of ids.entries()) {
      const s = summaries.get(pmid);
      if (!s) continue;
      const contextText = `${men.context} ${claimText}`;
      const sim = titleSimilarity(s.title, contextText);
      // Rank 1 of an author query is PubMed's own best match for that name and
      // is kept regardless of the context floor (a compound surname's paper can
      // share no title token with a terse fragment like "(...) and Maini Rekdal
      // et al."); ranks 2+ must clear the floor.
      if (rank > 0 && sim < CONTEXT_FLOOR) continue;
      candidates.push({
        pmid, title: '', year: s.year, doi: null, crossref_status: 'not_applicable_prose',
        source: `mention_${men.kind}`, detail: `${men.names.join(' & ')}${men.year ? ` ${men.year}` : ''} -> ${pmid} (ctx_sim ${sim.toFixed(2)}, esearch rank ${rank + 1})`,
        context_similarity: Number(sim.toFixed(2)),
        esearch_rank: rank + 1,
      });
    }
  }

  const kept = candidates.filter((c) => {
    if (!c.pmid) return false;
    if (c.source.startsWith('mention_')) {
      if (c.esearch_rank === 1) return true;
      return (c.context_similarity ?? 0) >= CONTEXT_FLOOR;
    }
    return true;
  });

  // Dedupe by PMID: citation_array > pubmed_href > doi > mention_*.
  const rank = (s) => (s === 'citation_array' ? 0 : s === 'pubmed_href' ? 1 : s === 'doi' ? 2 : 3);
  const byPmid = new Map();
  for (const c of kept) {
    const prev = byPmid.get(c.pmid);
    if (!prev || rank(c.source) < rank(prev.source)) byPmid.set(c.pmid, c);
  }
  return [...byPmid.values()];
}

export function harvestStats(candidates) {
  const bySource = {};
  for (const c of candidates) bySource[c.source] = (bySource[c.source] || 0) + 1;
  return { total: candidates.length, by_source: bySource, with_pmid: candidates.filter((c) => c.pmid).length };
}

// The evidence_grade annotations in article.json name papers ("Fyfe et al.
// 2019 structure-kinetic study") that never appear in answer.md; their
// rationales are part of the harvestable prose surface.
export function annotationText(articleJsonPath) {
  try {
    const a = JSON.parse(fs.readFileSync(articleJsonPath, 'utf8'));
    const ann = a.output?.structured_article?.annotations ?? {};
    const grade = ann.evidence_grade?.grade ?? {};
    const parts = [
      grade.rationale, grade.long_rationale, grade.starting_point,
      ...(grade.upgrades_triggered || []).map((u) => `${u.label} ${u.reason}`),
      ...(grade.downgrades_triggered || []).map((u) => `${u.label} ${u.reason}`),
    ];
    return parts.filter(Boolean).join('\n');
  } catch { return ''; }
}
