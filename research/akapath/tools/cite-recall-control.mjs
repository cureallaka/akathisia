// cite-recall-control - positive-control measurement of cite-backfill's recall.
//
// The backfill's "absence demonstrated" conclusion rests on 10k+ below_bar
// outcomes. below_bar means PubMed returned candidates and the gate rejected
// them - but cite-backfill feeds PROSE claims into a containment matcher built
// for claimed-title-vs-real-title comparison. A low hit rate there is the
// predicted behaviour of that mismatch, not necessarily a fact about the
// literature. This tool measures the matcher where ground truth exists.
//
// Positive controls: the corpus's own verified citations. Each is a claim that
// provably corresponds to an indexed paper whose PMID is already known. For
// each we run the REAL backfill path - queryFrom(claim) -> searchPMIDs ->
// fetchSummaries -> titleSimilarity -> gate - using the CLAIM text only, never
// the citation title (the title would make the match trivial, and uncited
// entries have none).
//
// Two numbers, because they fail for different reasons:
//   RECALL@k  - was the true PMID anywhere in the candidate set?
//               If no: the QUERY is wrong (queryFrom strips too much, or the
//               claim is too abstract to retrieve on).
//   GATE PASS - given retrieval, does the true paper clear the similarity bar?
//               If no: the THRESHOLD is wrong for claim-vs-title comparison.
//
// k in {8, 20, 50}, threshold in {0.40, 0.50, 0.65, 0.80}. Zero model requests;
// PubMed only; reuses runs/cite-backfill-cache.json and writes new search
// results back under suffixed keys so later sweeps do not re-spend.
// Read-only with respect to pathways/.
import fs from 'node:fs';
import path from 'node:path';
import { queryFrom, titleSimilarity, searchPMIDs, fetchSummaries } from './lib/pubmed.mjs';
import { DIRS } from './lib/core.mjs';

const KS = [8, 20, 50];
const THRESHOLDS = [0.4, 0.5, 0.65, 0.8];
const TITLE_TOKENS_MIN = 6; // cite-backfill's gate constant, mirrored faithfully

// --- collect positive controls -----------------------------------------
const controls = [];
for (const f of fs.readdirSync(DIRS.pathways).filter((x) => x.endsWith('.json'))) {
  let data;
  try { data = JSON.parse(fs.readFileSync(path.join(DIRS.pathways, f), 'utf8')); } catch { continue; }
  for (const [i, e] of (data.evidence || []).entries()) {
    for (const c of e.citations || []) {
      if (c.verification?.state !== 'verified' || !c.pmid) continue;
      if (!e.claim) continue;
      controls.push({
        slug: data.slug, entry: i, claim: e.claim,
        truePmid: String(c.pmid), citedTitle: c.title || '',
      });
    }
  }
}
// dedupe identical (slug, entry, pmid) triples; keep one
const seen = new Set();
const uniq = controls.filter((c) => {
  const key = `${c.slug}|${c.entry}|${c.truePmid}`;
  if (seen.has(key)) return false;
  seen.add(key);
  return true;
});
console.log(`positive controls: ${uniq.length} verified citation(s) with claims`);

// --- cache --------------------------------------------------------------
const CACHE_PATH = path.join(DIRS.runs, 'cite-backfill-cache.json');
const cache = JSON.parse(fs.readFileSync(CACHE_PATH, 'utf8'));

// search with per-k caching; suffixed keys never collide with backfill's bare keys
async function searchCached(term, k) {
  const bare = k === 8 ? term : `${term}|${k}`;
  if (cache.queries[bare]) return { ids: cache.queries[bare], cached: true };
  const ids = await searchPMIDs(term, k);
  cache.queries[bare] = ids;
  return { ids, cached: false };
}

const detail = [];
let freshSearches = 0;

for (const c of uniq) {
  const q = queryFrom(c.claim);
  const fb = q.split(' ').slice(0, 4).join(' ');
  const row = { ...c, query: q, fallback: fb, at: {} };

  if (!q) { row.at.error = 'empty_query'; detail.push(row); continue; }

  for (const k of KS) {
    const p = await searchCached(q, k); if (!p.cached) freshSearches++;
    const f = fb && fb !== q ? await searchCached(fb, k) : { ids: [] }; if (!f.cached && fb && fb !== q) freshSearches++;
    const rank = p.ids.findIndex((id) => String(id) === c.truePmid);
    const fbRank = f.ids.findIndex((id) => String(id) === c.truePmid);
    row.at[k] = {
      primary_n: p.ids.length,
      real_path_hit: rank !== -1 || (p.ids.length === 0 && fbRank !== -1),
      primary_hit: rank !== -1,
      primary_rank: rank === -1 ? null : rank + 1,
      fb_hit: fbRank !== -1,
      union_hit: rank !== -1 || fbRank !== -1,
    };
  }

  const trueSum = cache.summaries[c.truePmid];
  if (!trueSum) {
    const got = await fetchSummaries([c.truePmid]);
    const s = got.get(c.truePmid);
    if (s) cache.summaries[c.truePmid] = s;
  }
  const sum = cache.summaries[c.truePmid];
  if (sum && sum.title) {
    row.trueTitle = sum.title;
    row.sim_true = Number(titleSimilarity(c.claim, sum.title).toFixed(3));
    row.trueTitleTokens = sum.title.toLowerCase().replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter((w) => w.length > 2).length;
    row.token_gate_excluded = row.trueTitleTokens < TITLE_TOKENS_MIN;
  }
  detail.push(row);
}

fs.writeFileSync(CACHE_PATH, JSON.stringify(cache));
console.log(`fresh E-utilities searches: ${freshSearches} (rest from cache)`);

// --- aggregate -----------------------------------------------------------
const measurable = detail.filter((d) => !d.at.error);
const N = measurable.length;
const agg = {};
for (const k of KS) {
  const real = measurable.filter((d) => d.at[k].real_path_hit).length;
  const union = measurable.filter((d) => d.at[k].union_hit).length;
  agg[k] = { real_path: real, union_with_fallback: union };
}
const retrievedAt50 = measurable.filter((d) => d.at[50].real_path_hit || d.at[50].union_hit);
const withSim = detail.filter((d) => typeof d.sim_true === 'number');
const gateExcluded = withSim.filter((d) => d.token_gate_excluded);
const gateTable = THRESHOLDS.map((t) => {
  const pass = withSim.filter((d) => d.sim_true >= t && !d.token_gate_excluded).length;
  return { threshold: t, gate_pass: pass, of: withSim.length - gateExcluded.length };
});

console.log('\n=== RECALL (claim -> candidates, real backfill path) ===');
console.log('  k     real-path recall   +always-fallback (diagnostic)');
for (const k of KS) {
  console.log(`  ${String(k).padEnd(5)} ${agg[k].real_path}/${N} (${(100 * agg[k].real_path / N).toFixed(0)}%)        ${agg[k].union_with_fallback}/${N} (${(100 * agg[k].union_with_fallback / N).toFixed(0)}%)`);
}

console.log('\n=== GATE (claim vs TRUE title, containment similarity) ===');
for (const d of withSim) {
  console.log(`  sim=${d.sim_true.toFixed(2)}  tokens=${String(d.trueTitleTokens).padStart(3)}  ${d.token_gate_excluded ? '[killed by 6-token gate]' : ''}  ${d.slug} :: ${d.trueTitle.slice(0, 70)}`);
}
console.log('\n  threshold  gate pass (of token-gate survivors)');
for (const g of gateTable) console.log(`  ${g.threshold.toFixed(2)}        ${g.gate_pass}/${g.of}`);

console.log('\n=== PER-CONTROL RETRIEVAL DETAIL ===');
for (const d of detail) {
  if (d.at.error) { console.log(`  ${d.slug}: ${d.at.error}`); continue; }
  const r = (k) => `${d.at[k].real_path_hit ? 'HIT' : d.at[k].primary_hit ? 'pri' : d.at[k].fb_hit ? 'fb ' : 'miss'}${d.at[k].primary_rank ? '@' + d.at[k].primary_rank : ''}`;
  console.log(`  ${d.slug.slice(0, 52).padEnd(52)} k8:${r(8)}  k20:${r(20)}  k50:${r(50)}  sim=${d.sim_true ?? '?'}`);
}

console.log('\n=== VERDICT INPUTS ===');
console.log(`  n = ${N} (small; near-0 or near-N is decisive, the middle is not)`);
console.log(`  token-gate excluded the TRUE paper for ${gateExcluded.length}/${withSim.length} controls`);
const misses50 = measurable.filter((d) => !d.at[50].real_path_hit);
for (const d of misses50) console.log(`  unretrievable at k=50 (real path): ${d.slug} :: "${d.claim.slice(0, 90)}"`);

fs.writeFileSync(path.join(DIRS.runs, 'cite-recall-control-results.json'), JSON.stringify({ n: N, recall: agg, gate: gateTable, detail }, null, 2));
console.log('\nwrote runs/cite-recall-control-results.json');
