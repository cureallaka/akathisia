#!/usr/bin/env node
// Citation backfill: the other half of the reference problem.
//
// cite-repair fixes PMIDs that were emitted and FAILED. This tool addresses the
// 99% that never emitted one at all: ~1,100 human-tier evidence claims carrying
// no citation, which pins evidence_strength at the mechanistic_inference floor
// for nearly the whole corpus and makes "two rankings" collapse into one.
//
// For each uncited claim at a tier above mechanistic_inference it searches
// PubMed (free E-utilities, throttled to 3 req/s, cached) and evaluates the
// candidates. The trap this tool refuses to fall into: a claim is PROSE, not a
// recalled title, so claim-vs-title similarity is low almost everywhere. The
// attach bar therefore stays at 0.65 containment (same as cite-repair, stricter
// than verify's 0.5 existence check) — lowering it would manufacture false
// evidence, which is strictly worse than the honest no_pmid, and would feed
// doctor's tier-support invariant laundered "support".
//
// Attachments get verification.state "backfilled", which by design does NOT
// count toward evidence_strength (score.mjs requires exactly "verified").
// Promotion to verified is a separate, deliberate review of the actual paper.
// Both outcomes are findings:
//   attached   - the claim demonstrably references real work (title terms
//                contained in the claim prose)
//   no match   - the tier claim was never supportable from recall, and that is
//                now DEMONSTRATED, not assumed. Logged, never hidden.
//
// Dry-run by default. --apply writes. Zero model requests.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, writeJSON, argFlag } from './lib/core.mjs';
import { searchPMIDs, fetchSummaries, titleSimilarity, queryFrom } from './lib/pubmed.mjs';

// Two-stage retrieval: a 9-token AND query over dense mechanistic prose usually
// matches nothing (every term must appear in the paper's indexing), which would
// make "absence" claims vacuous. If the primary query returns zero results,
// retry with the first 4 significant tokens. This broadens the SEARCH only -
// the attach bar (0.65 claim-title containment) is untouched, so no extra
// candidate can attach that the strict query would have rejected.
const fallbackFrom = (s) => queryFrom(s).split(' ').slice(0, 4).join(' ');

// Containment divides by the SMALLER token set, so a two-token review title
// ("Mu Receptors.", "Anti-NMDAR Encephalitis.") scores 1.0 whenever the claim
// prose happens to contain both words - pure denominator pathology, observed
// live in the first dry run. A short title cannot demonstrably contain a
// mechanistic claim: require the candidate title to carry enough content.
const TITLE_TOKENS_MIN = 6;
const SIG_STOP = new Set(['a', 'an', 'the', 'of', 'in', 'on', 'for', 'and', 'or', 'to', 'with', 'by', 'from', 'at', 'as', 'is', 'are', 'study', 'trial']);
const titleTokens = (s) => String(s || '').toLowerCase().replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter((w) => w.length > 2 && !SIG_STOP.has(w)).length;
import { ENUMS } from './lib/core.mjs';
import { applyScores } from './lib/score.mjs';
import { buildCensus, saveCensus } from './lib/census.mjs';

const APPLY = process.argv.includes('--apply');
const ATTACH_SIM = 0.65; // containment of candidate title inside claim prose

const TIER_W = ENUMS.evidence_tier_weights;
const FLOOR = TIER_W['mechanistic_inference'];

const CACHE_PATH = path.join(DIRS.runs, 'cite-backfill-cache.json');
const LOG_PATH = path.join(DIRS.runs, 'cite-backfill-log.jsonl');

const loadCache = () => (fs.existsSync(CACHE_PATH) ? JSON.parse(fs.readFileSync(CACHE_PATH, 'utf8')) : { queries: {}, summaries: {} });
const saveCache = (c) => fs.writeFileSync(CACHE_PATH, JSON.stringify(c));

async function main() {
  const items = loadPathways();

  // Eligible: strongest-tier claim above the floor with no PMID anywhere in the entry.
  const eligible = [];
  for (const { file, data } of items) {
    (data.evidence || []).forEach((e, i) => {
      const w = TIER_W[e.tier] ?? 0;
      if (w <= FLOOR) return;
      const hasPmid = (e.citations || []).some((c) => c.pmid);
      if (hasPmid) return;
      eligible.push({ file, data, entry: e, idx: i });
    });
  }

  const cache = loadCache();
  const limit = argFlag('limit', 0);
  const run = limit ? eligible.slice(0, limit) : eligible;
  console.log(`\nakapath cite-backfill: ${items.length} pathways, ${run.length} uncited claim(s) above mechanistic_inference${limit ? ` (limit ${limit} of ${eligible.length})` : ''}`);

  // Phase 1: unique queries (many claims share vocabulary - cache amortizes).
  const queries = new Map(); // claim key -> query
  for (const el of run) {
    const q = queryFrom(el.entry.claim);
    queries.set(el, q);
  }
  const uniqueQueries = [...new Set([...queries.values()].filter(Boolean))];
  console.log(`  unique queries: ${uniqueQueries.length} (cache hits will skip E-utilities)`);

  // Phase 2: searches (throttled ~350ms each inside searchPMIDs). Zero-result
  // primary queries get the broad fallback; both attempts are logged.
  const searchResults = new Map();
  let searched = 0, fallbacks = 0;
  const primaryQueries = new Set();
  for (const el of run) {
    const q = queries.get(el);
    if (q) primaryQueries.add(q);
  }
  for (const q of uniqueQueries) {
    if (cache.queries[q]) { searchResults.set(q, cache.queries[q]); continue; }
    const ids = await searchPMIDs(q, 8);
    cache.queries[q] = ids;
    searchResults.set(q, ids);
    searched++;
  }
  const needFallback = new Set();
  for (const el of run) {
    const q = queries.get(el);
    if (!q || (searchResults.get(q) || []).length) continue;
    const fb = fallbackFrom(el.entry.claim);
    if (fb && fb !== q) needFallback.add(fb);
  }
  for (const fb of needFallback) {
    if (cache.queries[fb]) { searchResults.set(fb, cache.queries[fb]); continue; }
    const ids = await searchPMIDs(fb, 8);
    cache.queries[fb] = ids;
    searchResults.set(fb, ids);
    fallbacks++;
  }
  console.log(`  esearch calls issued: ${searched} primary + ${fallbacks} fallback`);

  // Phase 3: summaries for the union of candidates, batched 150/request.
  const candidateIds = new Set();
  for (const ids of searchResults.values()) for (const id of ids) candidateIds.add(String(id));
  const need = [...candidateIds].filter((id) => !cache.summaries[id]);
  console.log(`  candidate PMIDs: ${candidateIds.size} unique, ${need.length} needing esummary`);
  const fetched = await fetchSummaries(need);
  for (const [id, s] of fetched) if (s) cache.summaries[id] = s;
  for (const id of candidateIds) if (!cache.summaries[id]) cache.summaries[id] = null;

  // Phase 4: evaluate and (dry) report.
  const tally = { attached: 0, no_match: 0, no_candidates: 0, below_bar: 0 };
  const logLines = [];
  const attachedPerRecord = new Map(); // file -> count
  const absentPerRecord = new Map(); // file -> {n, below}

  for (const el of run) {
    const claim = el.entry.claim || '';
    const q = queries.get(el);
    let ids = (q ? searchResults.get(q) : []) || [];
    let usedQuery = q;
    if (q && !ids.length) {
      const fb = fallbackFrom(claim);
      if (fb && fb !== q) { ids = searchResults.get(fb) || []; usedQuery = `${fb} (fallback)`; }
    }
    let best = null;
    for (const id of ids) {
      const s = cache.summaries[String(id)];
      if (!s || !s.title) continue;
      if (titleTokens(s.title) < TITLE_TOKENS_MIN) continue;
      const sim = titleSimilarity(claim, s.title);
      if (!best || sim > best.sim) best = { pmid: String(id), title: s.title, sim };
    }
    const outcome = !ids.length ? 'no_candidates' : best && best.sim >= ATTACH_SIM ? 'attached' : best ? 'below_bar' : 'no_match';
    tally[outcome]++;
    logLines.push(JSON.stringify({
      slug: el.data.slug, entry: el.idx, tier: el.entry.tier, query: usedQuery,
      candidate_count: ids.length,
      best: best ? { pmid: best.pmid, title: best.title.slice(0, 120), sim: Number(best.sim.toFixed(2)) } : null,
      outcome,
    }));

    if (outcome !== 'attached') {
      const rec = absentPerRecord.get(el.file) || { n: 0, below: 0 };
      rec.n++;
      if (outcome === 'below_bar') rec.below++;
      absentPerRecord.set(el.file, rec);
      continue;
    }

    // Attach. State "backfilled" NEVER satisfies entryTierWeight - promotion is
    // a separate deliberate review of the actual paper.
    const dup = (el.entry.citations || []).some((c) => String(c.pmid) === best.pmid);
    if (!dup) {
      el.entry.citations = [...(el.entry.citations || []), {
        pmid: best.pmid,
        title: best.title,
        year: cache.summaries[best.pmid]?.year ?? null,
        source_note: `[cite-backfill] attached by orchestrator; claim-title containment ${best.sim.toFixed(2)}; NOT counted toward evidence_strength until promoted`,
        verification: {
          state: 'backfilled',
          checked_at: new Date().toISOString(),
          actual_title: best.title,
          title_similarity: Number(best.sim.toFixed(2)),
        },
      }];
      el.data.review_notes = [...new Set([...(el.data.review_notes || []),
        `[cite-backfill] attached PMID ${best.pmid} to evidence[${el.idx}] (${el.entry.tier}, containment ${best.sim.toFixed(2)}) - pending promotion to verified`])];
      attachedPerRecord.set(el.file, (attachedPerRecord.get(el.file) || 0) + 1);
    }
  }

  console.log(`\n  attached (backfilled state)   ${tally.attached}`);
  console.log(`  no candidates found           ${tally.no_candidates}`);
  console.log(`  candidates, best < ${ATTACH_SIM}     ${tally.below_bar}`);
  console.log(`  searched, zero results        ${tally.no_match}`);

  // Cache and log persist on dry runs too: they are pure artifacts, and the
  // point of the cache is that --apply never re-spends the E-utilities calls.
  fs.mkdirSync(DIRS.runs, { recursive: true });
  fs.appendFileSync(LOG_PATH, logLines.join('\n') + (logLines.length ? '\n' : ''));
  saveCache(cache);

  if (APPLY) {
    const dirty = new Set([...attachedPerRecord.keys()]);
    for (const [file, { n, below }] of absentPerRecord) {
      const hit = items.find((it) => it.file === file);
      if (!hit) continue;
      hit.data.review_notes = [...new Set([...(hit.data.review_notes || []),
        `[cite-backfill] ${n} human-tier claim(s) searched against PubMed; no defensible title match at the 0.65 claim-title containment bar. NOT evidence of literature absence - the positive control (runs/cite-recall-control-results.json) measured 6% recall for this claim-as-query path, so most true papers are never retrieved (runs/cite-backfill-log.jsonl)`])];
      dirty.add(file);
    }
    let written = 0;
    for (const file of dirty) {
      const hit = items.find((it) => it.file === file);
      if (!hit) continue;
      applyScores(hit.data);
      writeJSON(file, hit.data);
      written++;
    }
    saveCensus(buildCensus());
    console.log(`  files written: ${written}; log: ${LOG_PATH}`);
    console.log('next: npm run verify && npm run doctor && npm run brainmap && npm run report');
  } else {
    console.log('dry run only - rerun with --apply (search cache retained, no E-utilities re-spend)');
  }
}

main().catch((e) => { console.error(`fatal: ${e.message}`); process.exit(1); });
