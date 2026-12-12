#!/usr/bin/env node
// cite-oe-control - positive-control measurement of the cite-oe retrieval path,
// on the model of cite-recall-control.mjs (which measured cite-backfill at
// 0/16 recall at k=8 and 1/16 at k=50 against the corpus's own verified
// citations, and whose 0.65 gate rejected the true paper 10/10).
//
// Controls are THE SAME population: the corpus's own verified citations, where
// the true PMID is already known. Controls are read from
// runs/cite-recall-control-results.json (detail) so the head-to-head is exact;
// dedup by truePmid keeps one claim per distinct true paper (16 controls -> 10
// distinct papers). For each, ONE OE ask is built from the CLAIM TEXT ONLY -
// never the citation title, which would make the match trivial - and we
// measure whether the true PMID comes back in OE's citation list.
//
// ARCHITECTURE - same as cite-oe: the OE relay is reachable only through the
// MCP tools, so this script is the PLANNER and EVALUATOR and the harness agent
// is the ASK DRIVER (serialised, one at a time, never fanned out):
//
//   node tools/cite-oe-control.mjs                 # plan: write control queue
//   oe_ask(question, wait_for_completion)          # agent, ONE AT A TIME
//   node tools/cite-oe-control.mjs --record-ask \
//        --pmid <truePmid> --article <id> --artifact <citationsJson>
//                                                  # evaluate + checkpoint
//
// Results roll up into runs/cite-oe-control-results.json after every ask, so a
// rate-limit wall costs nothing already measured. Each OE ask costs real
// budget: cap with --limit (default 10) and run AFTER production work.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, writeJSON, argFlag, nowISO } from './lib/core.mjs';
import { fetchSummaries, classify } from './lib/pubmed.mjs';

const CONTROL_SRC = path.join(DIRS.runs, 'cite-recall-control-results.json');
const QUEUE_PATH = path.join(DIRS.runs, 'cite-oe-control-queue.json');
const RESULTS_PATH = path.join(DIRS.runs, 'cite-oe-control-results.json');
const LOG_PATH = path.join(DIRS.runs, 'cite-oe-control-log.jsonl');

const buildQuestion = (claim) => {
  const c = String(claim || '').trim().replace(/\.$/, '');
  return `What is the evidence that ${c}?`;
};

function collectControls() {
  const src = JSON.parse(fs.readFileSync(CONTROL_SRC, 'utf8'));
  const seen = new Set();
  const uniq = [];
  for (const d of src.detail || []) {
    if (!d.truePmid || !d.claim) continue;
    if (seen.has(d.truePmid)) continue;
    seen.add(d.truePmid);
    const ref = (src.detail || []).find((x) => x.truePmid === d.truePmid);
    uniq.push({
      slug: d.slug, entry: d.entry, claim: d.claim,
      truePmid: String(d.truePmid), citedTitle: d.citedTitle || '',
      trueTitle: d.trueTitle || '',
      pubmed_real_path: {
        k8: !!ref?.at?.[8]?.real_path_hit,
        k50: !!ref?.at?.[50]?.real_path_hit,
      },
    });
  }
  return { nOriginal: src.detail?.length || 0, controls: uniq };
}

function plan() {
  const limit = Number(argFlag('limit', 10));
  const { nOriginal, controls } = collectControls();
  const run = controls.slice(0, limit).map((c) => ({
    ...c,
    question: buildQuestion(c.claim),
    status: 'pending',
    article_id: null,
    artifact_path: null,
    oe_citations: 0,
    hit: null,
    rank: null,
    true_paper_crossref: null,
    true_paper_gate1: null,
  }));
  writeJSON(QUEUE_PATH, {
    tool: 'cite-oe-control',
    created_at: nowISO(),
    note: 'Question built from CLAIM TEXT ONLY (never the citation title). Ask driver = harness agent, serialised.',
    source_controls: nOriginal,
    deduped_controls: controls.length,
    targets: run,
  });
  fs.appendFileSync(LOG_PATH, JSON.stringify({ at: nowISO(), mode: 'plan', source: nOriginal, deduped: controls.length, queued: run.length }) + '\n');
  console.log(`controls: ${nOriginal} in recall-control detail -> ${controls.length} distinct true papers -> queueing ${run.length} (limit ${limit})`);
  for (const t of run) console.log(`  ${t.truePmid.padEnd(10)} ${t.slug.padEnd(52)} pubmed k8=${t.pubmed_real_path.k8 ? 'HIT' : 'miss'} k50=${t.pubmed_real_path.k50 ? 'HIT' : 'miss'}`);
  console.log(`queue: ${QUEUE_PATH}`);
  console.log('next: for each pending target, oe_ask(question) then --record-ask --pmid <truePmid> --article <id> --artifact <citationsJsonPath>');
}

function summarize(queue) {
  const done = queue.targets.filter((t) => t.status === 'asked');
  const hits = done.filter((t) => t.hit);
  const ranks = hits.map((t) => t.rank).filter((r) => r != null);
  return {
    n: done.length,
    hits: hits.length,
    recall: done.length ? Number((hits.length / done.length).toFixed(3)) : null,
    oe_citations_total: done.reduce((a, t) => a + t.oe_citations, 0),
    mean_oe_citations: done.length ? Number((done.reduce((a, t) => a + t.oe_citations, 0) / done.length).toFixed(1)) : 0,
    true_paper_crossref_validated: done.filter((t) => t.true_paper_crossref === 'validated').length,
    true_paper_gate1_would_pass: done.filter((t) => t.true_paper_gate1 === true).length,
    hit_ranks: ranks,
  };
}

function saveResults(queue) {
  const { nOriginal, controls } = collectControls();
  const pubmedK8 = controls.slice(0, queue.targets.length).filter((c) => c.pubmed_real_path.k8).length;
  const pubmedK50 = controls.slice(0, queue.targets.length).filter((c) => c.pubmed_real_path.k50).length;
  const out = {
    tool: 'cite-oe-control',
    generated_at: nowISO(),
    head_to_head: {
      note: 'Same population as cite-recall-control (deduped to distinct true papers); PubMed numbers are the real_path recall of the original control on this subset.',
      pubmed_query_path: { n: queue.targets.length, hits_k8: pubmedK8, hits_k50: pubmedK50 },
      oe_ask_path: summarize(queue),
      recorded_context: 'full original control: 0/16 at k=8, 1/16 at k=50; 0.65 gate rejected the true paper 10/10',
    },
    targets: queue.targets,
  };
  writeJSON(RESULTS_PATH, out);
  return out;
}

async function recordAsk() {
  const truePmid = String(argFlag('pmid') || '');
  const article = argFlag('article');
  const artifact = argFlag('artifact');
  if (!truePmid || !article || !artifact) {
    console.error('usage: --record-ask --pmid <truePmid> --article <oe_article_id> --artifact <citationsJsonPath>');
    process.exit(1);
  }
  const queue = JSON.parse(fs.readFileSync(QUEUE_PATH, 'utf8'));
  const t = queue.targets.find((x) => x.truePmid === truePmid);
  if (!t) { console.error(`pmid ${truePmid} is not in the control queue`); process.exit(1); }

  let citations = [];
  try {
    citations = JSON.parse(fs.readFileSync(path.resolve(artifact), 'utf8'));
    if (!Array.isArray(citations)) throw new Error('artifact is not an array');
  } catch (e) {
    t.status = 'error'; t.article_id = article; t.error = e.message;
    writeJSON(QUEUE_PATH, queue); saveResults(queue);
    console.error(`fatal: ${e.message}`); process.exit(1);
  }

  const pmids = citations.map((c, i) => ({ i, pmid: c.pmid ? String(c.pmid) : null, crossref: c.crossref?.status || null }));
  const withPmid = pmids.filter((x) => x.pmid);
  const hitAt = withPmid.find((x) => x.pmid === t.truePmid);

  t.article_id = article;
  t.artifact_path = path.resolve(artifact);
  t.oe_citations = citations.length;
  t.status = 'asked';
  t.hit = !!hitAt;
  t.rank = hitAt ? withPmid.indexOf(hitAt) + 1 : null;
  t.true_paper_crossref = hitAt ? hitAt.crossref : null;

  // Diagnostic: would the true paper itself clear gate 1 (existence + title match)?
  // Only meaningful when OE returned it; existence check runs regardless.
  const trueCite = citations.find((c) => c.pmid && String(c.pmid) === t.truePmid);
  if (trueCite) {
    const summaries = await fetchSummaries([t.truePmid]);
    const summary = summaries.get(t.truePmid);
    const verdict = summary ? classify({ pmid: t.truePmid, title: trueCite.title || '' }, summary) : null;
    t.true_paper_gate1 = !!(verdict && verdict.state === 'verified' && trueCite.crossref?.status === 'validated');
    t.true_paper_title_similarity = verdict?.title_similarity ?? null;
  }

  writeJSON(QUEUE_PATH, queue);
  const results = saveResults(queue);
  fs.appendFileSync(LOG_PATH, JSON.stringify({ at: nowISO(), mode: 'record-ask', truePmid, article_id: article, oe_citations: citations.length, hit: t.hit, rank: t.rank }) + '\n');

  const s = results.head_to_head.oe_ask_path;
  console.log(`${t.truePmid}: OE returned ${citations.length} citation(s); true paper ${t.hit ? `HIT at rank ${t.rank}` : 'MISS'}`);
  console.log(`  running total: ${s.hits}/${s.n} recall (${(s.recall * 100).toFixed(0)}%) | PubMed path on same subset: ${results.head_to_head.pubmed_query_path.hits_k8}/${s.n} @k8, ${results.head_to_head.pubmed_query_path.hits_k50}/${s.n} @k50`);
}

async function main() {
  if (process.argv.includes('--record-ask')) return recordAsk();
  if (process.argv.includes('--status')) {
    const queue = JSON.parse(fs.readFileSync(QUEUE_PATH, 'utf8'));
    console.log(JSON.stringify(summarize(queue)));
    const next = queue.targets.find((t) => t.status === 'pending');
    if (next) console.log(`next pending: ${next.truePmid} (${next.slug})\n  Q: ${next.question}`);
    return;
  }
  return plan();
}

main().catch((e) => { console.error(`fatal: ${e.message}`); process.exit(1); });
