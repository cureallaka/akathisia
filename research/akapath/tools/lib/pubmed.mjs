// PubMed E-utilities: free, no key, no account. This is the whole reason the
// project can survive without the harness's web_search (which is dead on this
// machine - the DeepSeek account returns "Insufficient Balance").
//
// Generators write from parametric recall, which means confident, well-formatted,
// entirely fictional PMIDs are the single most likely way this corpus rots. Every
// emitted PMID is checked here against the real record: does it exist, and does
// its title resemble what the agent claimed it was?
import { sleep } from './core.mjs';

const EUTILS = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils';
// 3 req/s is the documented unauthenticated ceiling; this limiter is SHARED by
// every E-utilities caller in the process (verify gates, harvest esearch,
// summaries) - two independent 350ms streams measured HTTP 429s during the
// harvest experiment. 400ms (2.5 req/s) plus one retry keeps headroom.
const MIN_INTERVAL_MS = 400;
let lastCall = 0;

export async function euThrottled(url) {
  const wait = lastCall + MIN_INTERVAL_MS - Date.now();
  if (wait > 0) await sleep(wait);
  lastCall = Date.now();
  const res = await fetch(url, { headers: { 'User-Agent': 'akapath/0.1 (research tooling)' } });
  if (!res.ok) throw new Error(`E-utilities HTTP ${res.status}`);
  return res;
}

async function throttled(url) {
  return euThrottled(url);
}

const STOP = new Set(['a', 'an', 'the', 'of', 'in', 'on', 'for', 'and', 'or', 'to', 'with', 'by', 'from', 'at', 'as', 'is', 'are', 'study', 'trial']);
const norm = (s) => String(s || '').toLowerCase().replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter((w) => w.length > 2 && !STOP.has(w));

// Search-query builder for prose text (claim or recalled title): the first nine
// significant tokens, ANDed by E-utilities' default. Shared by cite-repair and
// cite-backfill; cite-repair predates this export and keeps its local copy.
export function queryFrom(s) {
  return norm(s).slice(0, 9).join(' ');
}

// Containment rather than symmetric Jaccard: a recalled title is often a
// shortened form of the real one, and that should still count as a match.
export function titleSimilarity(claimed, actual) {
  const a = new Set(norm(claimed));
  const b = new Set(norm(actual));
  if (!a.size || !b.size) return 0;
  let shared = 0;
  for (const w of a) if (b.has(w)) shared++;
  return shared / Math.min(a.size, b.size);
}

// esummary accepts a comma-separated id list; 150 at a time is comfortable.
// A failed batch is retried once after a pause; ids that still fail are left
// ABSENT from the returned map (the caller must not cache that as "not found" -
// a 429 is not evidence a PMID doesn't exist).
export async function fetchSummaries(pmids) {
  const out = new Map();
  const ids = [...new Set(pmids.filter(Boolean))];
  for (let i = 0; i < ids.length; i += 150) {
    const batch = ids.slice(i, i + 150);
    const url = `${EUTILS}/esummary.fcgi?db=pubmed&retmode=json&id=${batch.join(',')}`;
    let json = null;
    for (let attempt = 0; attempt < 2 && !json; attempt++) {
      try {
        const res = await throttled(url);
        json = await res.json();
      } catch (e) {
        if (attempt === 0) { await sleep(1200); continue; }
        process.stderr.write(`  ! PubMed batch failed (${e.message}) - leaving ${batch.length} citations unchecked\n`);
      }
    }
    if (!json) continue;
    const result = json.result || {};
    for (const id of batch) {
      const rec = result[id];
      if (!rec || rec.error) { out.set(id, null); continue; }
      out.set(id, {
        title: rec.title || '',
        year: Number((rec.pubdate || '').slice(0, 4)) || null,
        journal: rec.fulljournalname || rec.source || '',
        type: (rec.pubtype || [])[0] || '',
        // The FULL publication-type list, not just the first entry. A paper
        // indexed as ["Journal Article", "Review"] is an argument, not data,
        // and `type` alone would report only "Journal Article" and hide that.
        // tools/verify.mjs maps this to a design_class - see docs/SCORING.md.
        pubtypes: rec.pubtype || [],
      });
    }
  }
  return out;
}

export const TITLE_MATCH_THRESHOLD = 0.5;

export function classify(citation, summary) {
  if (!citation.pmid) return { state: 'no_pmid', checked_at: new Date().toISOString(), actual_title: null, title_similarity: null };
  if (!summary) return { state: 'not_found', checked_at: new Date().toISOString(), actual_title: null, title_similarity: null };
  // No claimed title to compare against: existence is all we can confirm.
  if (!citation.title) {
    return { state: 'verified', checked_at: new Date().toISOString(), actual_title: summary.title, title_similarity: null };
  }
  const sim = titleSimilarity(citation.title, summary.title);
  return {
    state: sim >= TITLE_MATCH_THRESHOLD ? 'verified' : 'title_mismatch',
    checked_at: new Date().toISOString(),
    actual_title: summary.title,
    title_similarity: Number(sim.toFixed(2)),
  };
}

// Frontier seeding: how much literature actually exists for a term pairing.
// Used by tools/seed.mjs to tell generators where the evidence is thin, which
// is exactly where discovery_value is highest.
export async function countHits(term) {
  const url = `${EUTILS}/esearch.fcgi?db=pubmed&retmode=json&retmax=0&term=${encodeURIComponent(term)}`;
  try {
    const res = await throttled(url);
    const json = await res.json();
    return Number(json.esearchresult?.count ?? 0);
  } catch { return null; }
}

export async function searchPMIDs(term, retmax = 8) {
  const url = `${EUTILS}/esearch.fcgi?db=pubmed&retmode=json&retmax=${retmax}&term=${encodeURIComponent(term)}`;
  try {
    const res = await throttled(url);
    const json = await res.json();
    return json.esearchresult?.idlist || [];
  } catch { return []; }
}
