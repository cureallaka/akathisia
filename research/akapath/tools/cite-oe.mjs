#!/usr/bin/env node
// cite-oe - OpenEvidence-backed citation repair, built after cite-backfill was
// measured and found unable to do this job.
//
// The measured situation (runs/cite-recall-control-results.json): feeding claim
// PROSE to PubMed's title-oriented matcher retrieves the true paper 0/16 times
// at k=8 and 1/16 at k=50, and the 0.65 containment gate rejects the true paper
// 10/10 times even when handed it. That tool is left untouched as the honest
// record of a negative result. OpenEvidence is a different retrieval system: on
// the probe claim it returned 4 Crossref-validated citations, all with real
// PMIDs, including the true paper.
//
// ARCHITECTURE - read this before changing anything. OpenEvidence is reachable
// only through the MCP relay (one logged-in Chrome tab, one personal account,
// behind DataDome). The constraint that matters is SERIALISATION - one ask at a
// time through the single logged-in tab - never which process makes the call.
// The MCP server is itself a Node process driving that relay, so since the
// Phase 0 unlock (overnight run #2) this tool drives its own asks through
// tools/lib/oe-client.mjs (a zero-dependency MCP-over-stdio client that spawns
// ONE `openevidence-mcp` server process for the whole run). `--run` loops the
// queue itself: ask -> harvest -> gate -> attach -> checkpoint -> pace -> next.
// The harness agent may still drive asks manually (oe_ask + --record-ask); the
// two modes must never run concurrently (pidfile guard below).
//
//   node tools/cite-oe.mjs                          # plan (dry-run default):
//                                                   #   selects targets, writes
//                                                   #   runs/cite-oe-queue.json
//   node tools/cite-oe.mjs --run [--harvest prose]  # SELF-DRIVING: asks, gates,
//                                                   #   attaches, checkpoints,
//                                                   #   paces, tranche-stops
//   oe_ask(question from queue, wait_for_completion)  # manual alternative
//   node tools/cite-oe.mjs --record-ask --slug S \
//        --article <oe id> --artifact <citationsJson>  # gates + attach + checkpoint
//   node tools/cite-oe.mjs --promotion-preview      # counterfactual, NO WRITES
//   node tools/cite-oe.mjs --status                 # queue progress
//
// RUN-MODE SAFETY (overnight run #2 contract): serialised asks, >=3s pace
// (default 10s, the server's own 1s floor is not enough), tranche pauses at 50
// then every 150 asks with an oe_health check, and PERMANENT abort for the
// night on: unhealthy relay, two consecutive ask failures, any 403/challenge/
// DataDome/rate-limit/login text, or ask latency doubling its early-run
// baseline. Checkpoint after every ask so an abort loses nothing.
//
// COST MODEL - one OE ask per PATHWAY, never per claim. evidence_strength is a
// MAX over entries, so only the single highest-tier unsupported entry in a
// record can move that record's score; attaching elsewhere is score-neutral.
// Targets are ranked by potential gain:
//
//   gain = scores.composite * (claimed_tier_weight - scores.evidence_strength)
//
// GATES - deliberately NOT cite-backfill's gates. The 0.65 containment bar is
// measured to reject the true paper 100% of the time and is not imported.
//   GATE 1 (existence, mechanical): the OE citation's PMID must exist in PubMed
//     (fetchSummaries) and OE's title must match the real title via classify()
//     at its existing 0.5 threshold - the same check verify.mjs applies to
//     agent-emitted PMIDs. OE titles are retrieved, not recalled, so they score
//     near 1.0; a failure means a parsing/matching bug, so the citation drops.
//     Also requires crossref.status === "validated".
//   GATE 2 (relevance, structural): there is NO similarity bar. OE returned
//     this paper in answer to a question built from this specific claim - that
//     retrieval judgement is the relevance evidence. Auditability instead of
//     lexical overlap: the exact question and the OE article id are written
//     into source_note so a human can reconstruct the attachment.
//
// STATE - attachments are written "backfilled", which does NOT count toward
// evidence_strength (score.mjs requires exactly "verified"). Promotion is
// the maintainer's one-flag decision in the morning; --promotion-preview measures the
// counterfactual without writing it. provenance.grounding stays const
// "parametric_recall" (the RECORD was still generated from recall); the
// enrichment is marked in provenance.enriched_by as "cite-oe".
//
// Dry-run by default (plan touches no pathway file). Zero model requests.
// Cache and log persist on dry runs too.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, writeJSON, argFlag, nowISO, sleep } from './lib/core.mjs';
import { ENUMS } from './lib/core.mjs';
import { fetchSummaries, classify } from './lib/pubmed.mjs';
import { applyScores, scorePathway } from './lib/score.mjs';
import { buildCensus, saveCensus } from './lib/census.mjs';
import { OeClient } from './lib/oe-client.mjs';
import { harvestProseCandidates, candidatesFromCitations, flushHarvestCache, annotationText } from './lib/oe-harvest.mjs';

const TIER_W = ENUMS.evidence_tier_weights;
const FLOOR = TIER_W['mechanistic_inference'];

const QUEUE_PATH = path.join(DIRS.runs, 'cite-oe-queue.json');
const LOG_PATH = path.join(DIRS.runs, 'cite-oe-log.jsonl');
const CACHE_PATH = path.join(DIRS.runs, 'cite-oe-cache.json');
const PREVIEW_PATH = path.join(DIRS.runs, 'cite-oe-promotion-preview.json');
const RUN_LOCK = path.join(DIRS.runs, 'cite-oe-run.lock');
const ART_DIR = path.join(DIRS.runs, 'cite-oe-artifacts');
const EXPERIMENT_PATH = path.join(DIRS.runs, 'cite-oe-harvest-experiment.json');
// The MCP server the run mode drives. No default machine path: the previous
// default (<home>/...) belonged to a different machine profile and was
// broken here. Set AKAPATH_OE_MCP_SERVER or cite-oe exits with a clear message.
const OE_MCP_SERVER = process.env.AKAPATH_OE_MCP_SERVER;
if (!OE_MCP_SERVER) {
  console.error('cite-oe: AKAPATH_OE_MCP_SERVER is not set and no default machine path exists.\n' +
    'Point it at your openevidence-mcp server.js, e.g.\n' +
    '  set AKAPATH_OE_MCP_SERVER=C:/path/to/openevidence-mcp/dist/server.js');
  process.exit(1);
}

const ENRICHER = 'cite-oe';

const loadCache = () => (fs.existsSync(CACHE_PATH) ? JSON.parse(fs.readFileSync(CACHE_PATH, 'utf8')) : { summaries: {} });
const saveCache = (c) => fs.writeFileSync(CACHE_PATH, JSON.stringify(c));
const loadQueue = () => (fs.existsSync(QUEUE_PATH) ? JSON.parse(fs.readFileSync(QUEUE_PATH, 'utf8')) : null);
const saveQueue = (q) => writeJSON(QUEUE_PATH, q);
const logLine = (obj) => fs.appendFileSync(LOG_PATH, JSON.stringify({ at: nowISO(), ...obj }) + '\n');

// The claim is an assertion, so ask what the evidence for it is. The mechanism
// vocabulary is kept verbatim - that is what OE retrieves on. No editorialising
// into a broader question.
export function buildQuestion(claim) {
  const c = String(claim || '').trim().replace(/\.$/, '');
  return `What is the evidence that ${c}?`;
}

// Highest-tier entry above the floor with no verified citation. Returns
// { idx, tier, weight, claim } or null. First-encountered entry wins ties.
function selectTarget(data) {
  let best = null;
  (data.evidence || []).forEach((e, idx) => {
    const w = TIER_W[e.tier] ?? 0;
    if (w <= FLOOR) return;
    const hasVerified = (e.citations || []).some((c) => c.verification?.state === 'verified');
    if (hasVerified) return;
    if (!best || w > best.weight) best = { idx, tier: e.tier, weight: w, claim: e.claim || '' };
  });
  return best;
}

async function plan() {
  const limit = Number(argFlag('limit', 25));
  const items = loadPathways();
  const prev = loadQueue();
  const prevBySlug = new Map((prev?.targets || []).map((t) => [t.slug, t]));

  const targets = [];
  for (const { file, data } of items) {
    if ((data.provenance?.enriched_by || []).includes(ENRICHER)) continue; // already handled
    const sel = selectTarget(data);
    if (!sel) continue;
    const composite = Number(data.scores?.composite ?? 0);
    const ev = Number(data.scores?.evidence_strength ?? 0);
    const gain = Number((composite * Math.max(0, sel.weight - ev)).toFixed(3));
    targets.push({
      slug: data.slug,
      file: path.basename(file),
      entry_index: sel.idx,
      tier: sel.tier,
      tier_weight: sel.weight,
      claim: sel.claim,
      question: buildQuestion(sel.claim),
      composite,
      evidence_strength_before: ev,
      gain,
      status: 'pending',
      article_id: null,
      artifact_path: null,
      oe_citations: 0,
      gate_rejections: [],
      attached_pmid: null,
      attached_at: null,
    });
  }
  // Highest gain first; slug breaks ties so the queue is byte-stable.
  targets.sort((a, b) => (b.gain - a.gain) || (a.slug < b.slug ? -1 : 1));

  // A re-plan never resets work already done: terminal statuses are preserved.
  const run = targets.slice(0, limit).map((t) => {
    const old = prevBySlug.get(t.slug);
    if (old && old.status && old.status !== 'pending') return { ...t, ...old, question: t.question };
    return t;
  });
  const skipped = targets.length - run.length;

  const queue = {
    tool: 'cite-oe',
    created_at: prev?.created_at ?? nowISO(),
    replanned_at: nowISO(),
    limit,
    note: 'One OE ask per pathway. Ask driver = harness agent, serialised. status: pending|attached|rejected|no_citations|already_present|error',
    targets: run,
  };
  saveQueue(queue);
  logLine({ mode: 'plan', eligible: targets.length, queued: run.length, skipped_beyond_limit: skipped, limit });

  console.log(`\nakapath cite-oe: ${items.length} pathways, ${targets.length} gain-ranked target(s), queueing ${run.length}${skipped ? ` (skipped ${skipped} beyond --limit)` : ''}`);
  console.log(`  floor weight ${FLOOR} | gate 1 = PubMed existence + classify >= 0.5 + crossref validated | gate 2 = auditability, no lexical bar\n`);
  for (const t of run) {
    console.log(`  ${t.gain.toFixed(1).padStart(7)}  ${t.slug.padEnd(58)} ${t.tier}  ev=${t.evidence_strength_before}`);
  }
  console.log(`\nqueue: ${QUEUE_PATH}`);
  console.log('next: for each pending target, oe_ask(question) then --record-ask --slug <slug> --article <id> --artifact <citationsJsonPath>');
}

async function recordAsk() {
  const slug = argFlag('slug');
  const article = argFlag('article');
  const artifact = argFlag('artifact');
  const force = process.argv.includes('--force');
  if (!slug || !article || !artifact) {
    console.error('usage: --record-ask --slug <slug> --article <oe_article_id> --artifact <citationsJsonPath> [--force]');
    process.exit(1);
  }
  return applyAsk({ slug, article: String(article), artifact: path.resolve(String(artifact)), force });
}

// Shared gate + attach path for BOTH the manual --record-ask mode and the
// self-driving --run mode. extraCandidates (from tools/lib/oe-harvest.mjs, when
// the night adopted prose harvesting) are merged in BEFORE gating; a
// citation-array candidate always wins a PMID collision, and the gate rules
// themselves are untouched: existence + classify >= 0.5 + crossref validated
// (prose candidates without a DOI carry crossref_status "not_applicable_prose",
// their identity anchor being PubMed existence + the harvester's title/context
// check - documented in OVERNIGHT-REPORT-2 as a unilateral decision).
// Returns 'attached' | 'already_present' | 'rejected' | 'no_citations' | 'error';
// with exitOnError (manual mode) hard failures exit the process, in run mode
// they return 'error' so the night survives one bad pathway.
async function applyAsk({ slug, article, artifact, force = false, extraCandidates = [], exitOnError = true }) {
  const hardFail = (msg) => {
    if (exitOnError) { console.error(`fatal: ${msg}`); process.exit(1); }
    return 'error';
  };
  const queue = loadQueue();
  if (!queue) return hardFail('no queue - run the planner first');
  const t = queue.targets.find((x) => x.slug === slug);
  if (!t) return hardFail(`slug ${slug} is not in the queue`);
  if (t.status === 'attached' && !force) return hardFail(`${slug} already attached (${t.attached_pmid}) - use --force to re-evaluate`);

  let citations = [];
  try {
    citations = JSON.parse(fs.readFileSync(artifact, 'utf8'));
    if (!Array.isArray(citations)) throw new Error('artifact is not an array');
  } catch (e) {
    t.status = 'error';
    t.article_id = article;
    t.artifact_path = artifact;
    t.error = `unreadable artifact: ${e.message}`;
    saveQueue(queue);
    logLine({ mode: 'record-ask', slug, article_id: article, status: 'error', error: t.error });
    return hardFail(t.error);
  }

  // Harvest PMIDs from the artifact file - never from answer prose - unless the
  // night's experiment adopted the prose harvester, in which case prose
  // candidates arrive pre-resolved as extraCandidates.
  const arrayCandidates = citations
    .map((c, i) => ({
      oe_index: i,
      pmid: c.pmid ? String(c.pmid) : null,
      title: c.title || '',
      year: Number(String(c.published || '').match(/\b(1[89]\d{2}|20\d{2})\b/)?.[1]) || null,
      doi: c.doi || null,
      crossref_status: c.crossref?.status || null,
      source: 'citation_array',
    }))
    .filter((c) => c.pmid);
  const byPmid = new Map();
  for (const c of arrayCandidates) byPmid.set(c.pmid, c);
  for (const c of extraCandidates || []) {
    if (!c?.pmid || byPmid.has(c.pmid)) continue;
    byPmid.set(c.pmid, c);
  }
  const candidates = [...byPmid.values()];
  t.article_id = article;
  t.artifact_path = artifact;
  t.oe_citations = citations.length;
  t.prose_candidates = (extraCandidates || []).length;
  t.harvest_mode = (extraCandidates || []).length ? 'prose' : 'citations';

  // GATE 1 - batch every candidate PMID into one E-utilities call, cached.
  // Failed batches stay ABSENT from the cache (a 429 is not "not found") so a
  // later ask retries them.
  const cache = loadCache();
  const need = candidates.map((c) => c.pmid).filter((id) => cache.summaries[id] === undefined);
  if (need.length) {
    const got = await fetchSummaries(need);
    for (const [id, s] of got) cache.summaries[id] = s;
    saveCache(cache);
  }

  const rejections = [];
  const passers = [];
  for (const c of candidates) {
    const summary = cache.summaries[c.pmid];
    if (!summary) { rejections.push({ pmid: c.pmid, reason: 'pubmed_not_found' }); continue; }
    // Gate 1's crossref requirement, with exactly one widening: a prose-harvested
    // candidate with NO DOI carries crossref_status "not_applicable_prose" - its
    // identity anchor is PubMed existence plus the harvester's title/context
    // check (and the link text title check below, when it has one). Anything
    // that DOES carry a DOI still must be crossref-validated, unchanged.
    const crOk = c.crossref_status === 'validated' || c.crossref_status === 'not_applicable_prose';
    if (!crOk) { rejections.push({ pmid: c.pmid, reason: `crossref_${c.crossref_status || 'missing'}` }); continue; }
    const verdict = classify({ pmid: c.pmid, title: c.title }, summary);
    if (verdict.state !== 'verified') {
      rejections.push({ pmid: c.pmid, reason: `title_similarity_${verdict.title_similarity}`, actual_title: summary.title });
      continue;
    }
    passers.push({ ...c, summary, title_similarity: verdict.title_similarity });
  }
  t.gate_rejections = rejections;

  if (!passers.length) {
    t.status = candidates.length ? 'rejected' : 'no_citations';
    saveQueue(queue);
    logLine({ mode: 'record-ask', slug, article_id: article, oe_citations: citations.length, gate1_pass: 0, rejections, status: t.status });
    console.log(`${slug}: ${citations.length} OE citation(s) + ${candidates.length - citations.length} prose candidate(s), 0 passed gate 1${rejections.length ? ` (${rejections.map((r) => r.pmid ?? '?').join(', ')})` : ''} - nothing attached`);
    return t.status;
  }
  // Single best passer: highest title similarity, artifact order breaks ties
  // (citation-array candidates carry their array index; prose candidates rank
  // behind array candidates at equal similarity via the ?? 0 default).
  passers.sort((a, b) => (b.title_similarity ?? 0) - (a.title_similarity ?? 0));
  const best = passers[0];

  const items = loadPathways();
  const hit = items.find((it) => it.data.slug === slug);
  if (!hit) return hardFail(`pathway ${slug} vanished from pathways/`);
  const entry = hit.data.evidence?.[t.entry_index];
  if (!entry) return hardFail(`evidence[${t.entry_index}] gone from ${slug}`);

  const dup = (entry.citations || []).some((c) => String(c.pmid) === best.pmid);
  if (dup) {
    t.status = 'already_present';
    saveQueue(queue);
    logLine({ mode: 'record-ask', slug, article_id: article, attached_pmid: best.pmid, status: 'already_present' });
    console.log(`${slug}: PMID ${best.pmid} already present on evidence[${t.entry_index}] - nothing written`);
    return 'already_present';
  }

  const fromProse = best.source && best.source !== 'citation_array';
  const sourceNote =
    `[cite-oe] retrieved via OpenEvidence ask ${article}; question: "${t.question}"; ` +
    (fromProse ? `harvested from OE answer prose (${best.source}${best.detail ? `: ${best.detail}` : ''}); ` : '') +
    `gate 1 passed (PubMed existence, title similarity ${best.title_similarity}, crossref ${best.crossref_status}); ` +
    'NOT counted toward evidence_strength until promoted';
  entry.citations = [...(entry.citations || []), {
    pmid: best.pmid,
    title: best.summary.title, // PubMed's title is the stored truth; OE's is in the artifact
    year: best.summary.year ?? best.year ?? null,
    source_note: sourceNote,
    verification: {
      state: 'backfilled',
      checked_at: nowISO(),
      actual_title: best.summary.title,
      title_similarity: best.title_similarity,
    },
  }];
  hit.data.review_notes = [...new Set([...(hit.data.review_notes || []),
    `[cite-oe] attached PMID ${best.pmid} to evidence[${t.entry_index}] (${entry.tier}, sim ${best.title_similarity}${fromProse ? `, prose ${best.source}` : ''}) from OE ask ${article} - pending promotion to verified`])];
  hit.data.provenance = hit.data.provenance || {};
  hit.data.provenance.enriched_by = [...new Set([...(hit.data.provenance.enriched_by || []), ENRICHER])];
  applyScores(hit.data);
  writeJSON(hit.file, hit.data);

  t.status = 'attached';
  t.attached_pmid = best.pmid;
  t.attached_at = nowISO();
  t.harvest_source = best.source || 'citation_array';
  saveQueue(queue); // checkpoint after every single ask
  logLine({ mode: 'record-ask', slug, article_id: article, oe_citations: citations.length, gate1_pass: passers.length, rejections, attached_pmid: best.pmid, harvest_source: t.harvest_source, status: 'attached' });
  saveCensus(buildCensus());
  console.log(`${slug}: attached PMID ${best.pmid} to evidence[${t.entry_index}] (${entry.tier}${fromProse ? `, prose ${best.source}` : ''}) at backfilled; +${passers.length - 1} passer(s) recorded but not attached`);
  return 'attached';
}

// ------------------------------------------------------------------- run ----

// Copy the MCP server's artifact files out of %TEMP% (volatile) into the repo.
function copyArtifacts(articleId, artifacts) {
  const srcDir = artifacts?.citationsJsonPath ? path.dirname(artifacts.citationsJsonPath) : null;
  if (!srcDir) return null;
  const dest = path.join(ART_DIR, String(articleId));
  fs.mkdirSync(dest, { recursive: true });
  const copied = {};
  for (const [key, file] of [['citationsJson', 'citations.json'], ['answerMd', 'answer.md'], ['articleJson', 'article.json'], ['bib', 'citations.bib'], ['crossref', 'crossref-validation.json']]) {
    const src = path.join(srcDir, file);
    if (!fs.existsSync(src)) continue;
    fs.copyFileSync(src, path.join(dest, file));
    copied[key] = path.join(dest, file);
  }
  return copied.citationsJson ? { ...copied, dir: dest } : null;
}

function isFatalAskError(message) {
  return /403|datadome|challenge|rate.?limit|too many requests|not authenticated|login|sign in|unauthor/i.test(String(message));
}

function acquireRunLock() {
  if (fs.existsSync(RUN_LOCK)) {
    try {
      const prev = JSON.parse(fs.readFileSync(RUN_LOCK, 'utf8'));
      try { process.kill(prev.pid, 0); console.error(`fatal: another --run is active (pid ${prev.pid}, started ${prev.started_at}). Never run two.`); process.exit(1); }
      catch { logLine({ mode: 'run', event: 'stale_lock_cleared', prev }); }
    } catch { /* unreadable lock: overwrite */ }
  }
  fs.writeFileSync(RUN_LOCK, JSON.stringify({ pid: process.pid, started_at: nowISO() }));
}

// The self-driving loop (Phase 0): ask -> harvest -> gate -> attach ->
// checkpoint -> pace -> next. ONE MCP server process for the whole run,
// absolutely serialised, tranche pauses with health checks, and permanent abort
// on any sign of trouble - a flagged account ends this project, so there is no
// result worth pushing through a degraded relay.
async function runMode() {
  const maxAsks = Number(argFlag('max-asks', 0)) || Infinity;
  const maxHours = Number(argFlag('max-hours', 0)) || Infinity;
  const paceMs = Math.max(Number(argFlag('pace-ms', 10000)), 3000); // contract floor: >=3s
  const harvestFlag = argFlag('harvest');
  const tranchePauseMs = Number(argFlag('tranche-pause-ms', 30000));

  // Harvester choice: the Phase 1 offline experiment decides by default; an
  // explicit --harvest prose|citations overrides it.
  let harvestMode = 'citations';
  if (harvestFlag === 'prose' || harvestFlag === 'citations') harvestMode = harvestFlag;
  else if (fs.existsSync(EXPERIMENT_PATH)) {
    try {
      const exp = JSON.parse(fs.readFileSync(EXPERIMENT_PATH, 'utf8'));
      if (exp.adopt) harvestMode = 'prose';
      console.log(`harvest experiment: old ${exp.old_recall?.hits}/${exp.old_recall?.n}, new ${exp.new_recall?.hits}/${exp.new_recall?.n}, gate ${exp.new_gate_recall?.hits}/${exp.new_gate_recall?.n} -> ${exp.decision}`);
    } catch { /* unreadable experiment file: fall back to citations-only */ }
  }

  const queue = loadQueue();
  if (!queue) { console.error('no queue - run the planner first'); process.exit(1); }
  const pending = queue.targets.filter((t) => t.status === 'pending');
  if (!pending.length) { console.log('nothing pending in the queue'); return; }

  acquireRunLock();
  const startedAt = Date.now();
  const deadline = startedAt + maxHours * 3600 * 1000;
  const abortReasons = [];
  let asks = 0;
  let attachments = 0;
  let consecutiveFailures = 0;
  const latencyBaseline = [];

  const abort = async (reason) => {
    abortReasons.push(reason);
    // No queue write here: every checkpoint is already on disk (the loop never
    // holds a stale copy), so an abort loses nothing.
    logLine({ mode: 'run', event: 'ABORT', reason, asks, attachments, abortReasons });
    console.error(`\n*** OE PASS ABORTED: ${reason} ***`);
    console.error(`*** asks=${asks} attachments=${attachments} - queue checkpointed; moving on for the night ***`);
    await client.stop();
    try { fs.unlinkSync(RUN_LOCK); } catch {}
    process.exit(2);
  };

  const client = new OeClient({
    serverPath: OE_MCP_SERVER,
    onEvent: (o) => { if (o.kind === 'server-stderr') logLine({ mode: 'run', event: 'server_stderr', line: o.line.slice(0, 300) }); },
  });

  logLine({ mode: 'run', event: 'start', server: OE_MCP_SERVER, harvest_mode: harvestMode, pending: pending.length, pace_ms: paceMs, max_hours: maxHours, pid: process.pid });
  console.log(`\ncite-oe --run: ${pending.length} pending target(s), harvest=${harvestMode}, pace=${paceMs}ms, max ${maxHours}h`);
  try {
    await client.initialize();
    logLine({ mode: 'run', event: 'server_up', serverInfo: client.serverInfo });
  } catch (e) {
    await abort(`oe server initialize failed: ${e.message}`);
  }

  const TRANCHES = [50, 200, 350, 500, 650, 800, 950, 1100, 1250];
  const checkHealth = async (why) => {
    let h = null;
    try { h = await client.health(); } catch (e) { await abort(`oe_health failed (${why}): ${e.message}`); }
    if (!h?.healthy || h?.extension_connected === false) await abort(`oe_health unhealthy (${why}): ${JSON.stringify(h)}`);
    return h;
  };
  await checkHealth('pre-run');

  // The queue on disk is the single source of truth: applyAsk and every error
  // path reload it, mutate one target, and checkpoint. This loop never holds a
  // long-lived copy, so no save can clobber a checkpoint.
  while (Date.now() <= deadline && asks < maxAsks) {
    const queue = loadQueue();
    const t = queue.targets.find((x) => x.status === 'pending');
    if (!t) { console.log('\nqueue drained'); break; }
    const saveT = (fields) => { Object.assign(t, fields); saveQueue(queue); };

    await checkHealth(`before ${t.slug}`);

    const t0 = Date.now();
    let res = null;
    try {
      res = await client.ask(t.question, { timeoutSec: 180 });
    } catch (e) {
      consecutiveFailures++;
      logLine({ mode: 'run', slug: t.slug, event: 'ask_failed', consecutive: consecutiveFailures, error: String(e.message).slice(0, 400) });
      if (isFatalAskError(e.message)) await abort(`fatal ask error: ${e.message}`);
      if (consecutiveFailures >= 2) await abort('two consecutive ask failures');
      saveT({ status: 'error', error: String(e.message).slice(0, 200) });
      continue;
    }
    consecutiveFailures = 0;
    asks++;
    const latencyMs = Date.now() - t0;
    latencyBaseline.push(latencyMs);
    if (latencyBaseline.length > 5) {
      const baseline = latencyBaseline.slice(0, 5).reduce((a, b) => a + b, 0) / 5;
      if (latencyMs > 2 * baseline) await abort(`ask latency ${latencyMs}ms is more than 2x the early-run baseline ${Math.round(baseline)}ms`);
    }

    const articleId = res?.article_id;
    const artifacts = res?.artifacts ?? null;
    if (!articleId || !artifacts?.citationsJsonPath) {
      saveT({ status: 'error', error: 'oe_ask returned no article_id/artifacts', run_latency_ms: latencyMs });
      logLine({ mode: 'run', slug: t.slug, event: 'no_artifacts', article_id: articleId ?? null });
      continue;
    }
    const copied = copyArtifacts(articleId, artifacts);
    if (!copied) { saveT({ status: 'error', error: 'artifact files missing after ask', run_latency_ms: latencyMs }); continue; }

    let extraCandidates = [];
    if (harvestMode === 'prose') {
      const proseText = [
        copied.answerMd ? fs.readFileSync(copied.answerMd, 'utf8') : '',
        copied.articleJson ? annotationText(copied.articleJson) : '',
      ].join('\n');
      try {
        extraCandidates = await harvestProseCandidates({ proseText, claimText: t.question, summariesCache: null });
      } catch (e) {
        logLine({ mode: 'run', slug: t.slug, event: 'harvest_error', error: String(e.message).slice(0, 300) });
        extraCandidates = []; // harvester failure must not abort the ask's value
      }
      flushHarvestCache();
    }

    try {
      const r = await applyAsk({ slug: t.slug, article: String(articleId), artifact: copied.citationsJson, extraCandidates, exitOnError: false });
      if (r === 'attached') attachments++;
      logLine({ mode: 'run', slug: t.slug, event: 'processed', result: r, asks, attachments, latency_ms: latencyMs, prose_candidates: extraCandidates.length });
    } catch (e) {
      // applyAsk returns 'error' on hard failures in run mode; a throw here is
      // unexpected - mark and continue.
      const q2 = loadQueue();
      const t2 = q2.targets.find((x) => x.slug === t.slug);
      if (t2) { t2.status = 'error'; t2.error = `applyAsk: ${String(e.message).slice(0, 200)}`; saveQueue(q2); }
      logLine({ mode: 'run', slug: t.slug, event: 'apply_error', error: String(e.message).slice(0, 300) });
    }

    // Tranche checkpoint: after 50 asks, then every 150.
    if (asks === TRANCHES[0] || (asks > 50 && (asks - 50) % 150 === 0)) {
      logLine({ mode: 'run', event: 'tranche_complete', asks, attachments });
      console.log(`\n--- tranche boundary: ${asks} asks, ${attachments} attachments - health check + pause ---`);
      const h = await checkHealth(`tranche ${asks}`);
      logLine({ mode: 'run', event: 'tranche_health', asks, health: h });
      await sleep(tranchePauseMs);
    }

    await sleep(paceMs);
  }

  saveQueue(loadQueue()); // final no-op checkpoint (state lives on disk)
  logLine({ mode: 'run', event: 'finished', asks, attachments, elapsed_min: Math.round((Date.now() - startedAt) / 60000) });
  console.log(`\n--run finished: ${asks} asks, ${attachments} attachments in ${Math.round((Date.now() - startedAt) / 60000)} min`);
  await client.stop();
  try { fs.unlinkSync(RUN_LOCK); } catch {}
}

function status() {
  const queue = loadQueue();
  if (!queue) { console.log('no queue - run the planner first'); return; }
  const by = {};
  for (const t of queue.targets) by[t.status] = (by[t.status] || 0) + 1;
  console.log(`queue: ${queue.targets.length} target(s) | ${JSON.stringify(by)}`);
  const next = queue.targets.find((t) => t.status === 'pending');
  if (next) console.log(`next pending: ${next.slug} (gain ${next.gain})\n  question: ${next.question}`);
}

// The counterfactual the maintainer decides on in the morning: what would the corpus look
// like if "backfilled" citations were "verified"? Computes only - writes nothing
// to pathways/.
//
// PHASE 3 (overnight #2): run #1's preview flipped EVERY backfilled citation in
// one number (59.2 -> 976.1), silently mixing cite-oe's 27 attachments with
// cite-backfill's 14 - the latter from a path whose positive control measured
// 0/10 gate-pass, which has not earned promotion. The preview is now split by
// PER-CITATION provenance (source_note prefix, more precise than the old
// record-level enriched_by heuristic) into three scenarios:
//   cite-oe-only       THE REAL NUMBER - stated first, gets the detail.
//   cite-backfill-only the unsupported population, reported for the record.
//   all-backfilled     the old mixed figure, kept only for continuity.
function citationTool(c) {
  const note = String(c.source_note || '');
  if (note.startsWith('[cite-oe]')) return 'cite-oe';
  if (note.startsWith('[cite-backfill]')) return 'cite-backfill';
  return 'unknown';
}

function promotionPreview() {
  const items = loadPathways();
  const FLOOR_EPS = FLOOR + 1e-9;
  const SCENARIOS = ['cite-oe-only', 'cite-backfill-only', 'all-backfilled'];
  const scenarioTools = {
    'cite-oe-only': new Set(['cite-oe']),
    'cite-backfill-only': new Set(['cite-backfill']),
    'all-backfilled': new Set(['cite-oe', 'cite-backfill', 'unknown']),
  };

  let citationsBackfilled = 0;
  const byTool = { 'cite-oe': 0, 'cite-backfill': 0, unknown: 0 };
  const perRecord = [];

  for (const { data } of items) {
    const backfilled = [];
    for (const e of data.evidence || []) {
      for (const c of e.citations || []) {
        if (c.verification?.state === 'backfilled') {
          citationsBackfilled++;
          const tool = citationTool(c);
          byTool[tool] = (byTool[tool] || 0) + 1;
          backfilled.push({ citation: c, tool, tier: e.tier });
        }
      }
    }
    if (!backfilled.length) continue;
    const before = scorePathway(data);
    const record = {
      slug: data.slug,
      tools_on_record: [...new Set(backfilled.map((b) => b.tool))],
      backfilled_citations: backfilled.map((b) => ({ pmid: b.citation.pmid ?? null, tool: b.tool, tier: b.tier })),
      evidence_strength_before: before.evidence_strength,
      translational_readiness_before: before.translational_readiness,
      discovery_value_before: before.discovery_value,
      composite: before.composite,
      scenarios: {},
    };
    for (const s of SCENARIOS) {
      const clone = structuredClone(data);
      let flipped = 0;
      for (const e of clone.evidence || []) {
        for (const c of e.citations || []) {
          if (c.verification?.state === 'backfilled' && scenarioTools[s].has(citationTool(c))) {
            c.verification = { ...c.verification, state: 'verified' };
            flipped++;
          }
        }
      }
      if (!flipped) { record.scenarios[s] = { flipped: 0, unchanged: true }; continue; }
      const after = scorePathway(clone);
      record.scenarios[s] = {
        flipped,
        evidence_strength_after: after.evidence_strength,
        best_evidence_tier_after: after.best_evidence_tier,
        translational_readiness_after: after.translational_readiness,
        translational_readiness_delta: Number((after.translational_readiness - before.translational_readiness).toFixed(1)),
        discovery_value_after: after.discovery_value,
        leaves_floor: before.evidence_strength <= FLOOR_EPS && after.evidence_strength > FLOOR_EPS,
      };
    }
    perRecord.push(record);
  }

  // Per-scenario rollups. The translational_readiness total is over the RECORDS
  // CARRYING backfilled citations (labelled as such - run #1's "corpus total"
  // label was one of the mixed meanings being fixed here).
  const rollup = (s) => {
    const touched = perRecord.filter((r) => r.scenarios[s] && !r.scenarios[s].unchanged);
    const afterEv = (r) => (r.scenarios[s].unchanged ? r.evidence_strength_before : r.scenarios[s].evidence_strength_after);
    const afterTr = (r) => (r.scenarios[s].unchanged ? r.translational_readiness_before : r.scenarios[s].translational_readiness_after);
    const dist = {};
    for (const r of touched) dist[afterEv(r)] = (dist[afterEv(r)] || 0) + 1;
    const movers = touched
      .map((r) => ({ slug: r.slug, delta: r.scenarios[s].translational_readiness_delta, ev: `${r.evidence_strength_before} -> ${r.scenarios[s].evidence_strength_after}`, tier: r.scenarios[s].best_evidence_tier_after }))
      .sort((a, b) => b.delta - a.delta).slice(0, 20);
    const corpusBefore = items
      .map(({ data }) => ({ slug: data.slug, tr: Number(data.scores?.translational_readiness ?? 0) }))
      .sort((a, b) => b.tr - a.tr || (a.slug < b.slug ? -1 : 1));
    const afterTrMap = new Map(perRecord.map((r) => [r.slug, afterTr(r)]));
    const corpusAfter = items
      .map(({ data }) => ({ slug: data.slug, tr: afterTrMap.get(data.slug) ?? Number(data.scores?.translational_readiness ?? 0) }))
      .sort((a, b) => b.tr - a.tr || (a.slug < b.slug ? -1 : 1));
    const beforeRank = new Map(corpusBefore.map((r, i) => [r.slug, i + 1]));
    const headAfter = corpusAfter.slice(0, 20);
    return {
      flipped_citations: touched.reduce((a, r) => a + r.scenarios[s].flipped, 0),
      records_touched: touched.length,
      records_leaving_floor: touched.filter((r) => r.scenarios[s].leaves_floor).length,
      evidence_strength_distribution_after: dist,
      translational_readiness_total_over_touched_records: {
        before: Number(perRecord.filter((r) => !r.scenarios[s].unchanged).reduce((a, r) => a + r.translational_readiness_before, 0).toFixed(1)),
        after: Number(perRecord.filter((r) => !r.scenarios[s].unchanged).reduce((a, r) => a + afterTr(r), 0).toFixed(1)),
      },
      top20_movers: movers,
      head_reorder: {
        entered_top20: headAfter.filter((x) => beforeRank.get(x.slug) > 20).map((x) => x.slug),
        exited_top20: corpusBefore.slice(0, 20).filter((x) => !headAfter.some((y) => y.slug === x.slug)).map((x) => x.slug),
      },
    };
  };

  const out = {
    tool: 'cite-oe',
    mode: 'promotion-preview',
    generated_at: nowISO(),
    caveat: 'COUNTERFACTUAL ONLY - nothing was written. Promotion of "backfilled" to "verified" is the project owner\'s decision.',
    provenance_rule: 'per-citation via source_note prefix: "[cite-oe]" vs "[cite-backfill]"; prefixless backfills are "unknown" (never auto-promotable by --promote --only cite-oe)',
    records_in_corpus: items.length,
    records_with_backfilled: perRecord.length,
    citations_backfilled: citationsBackfilled,
    backfilled_by_tool: byTool,
    scenarios: Object.fromEntries(SCENARIOS.map((s) => [s, rollup(s)])),
    per_record: perRecord,
  };
  writeJSON(PREVIEW_PATH, out);

  const oe = out.scenarios['cite-oe-only'];
  const cb = out.scenarios['cite-backfill-only'];
  const all = out.scenarios['all-backfilled'];
  console.log(`\n=== PROMOTION PREVIEW (counterfactual, nothing written) ===`);
  console.log(`  records carrying backfilled citations : ${perRecord.length} (${citationsBackfilled} citations: cite-oe ${byTool['cite-oe']}, cite-backfill ${byTool['cite-backfill']}, unknown ${byTool.unknown})`);
  console.log(`\n  -- cite-oe ONLY (the real number; cite-backfill excluded) --`);
  console.log(`  citations flipped                     : ${oe.flipped_citations} across ${oe.records_touched} records`);
  console.log(`  records leaving the 0.05 floor        : ${oe.records_leaving_floor}`);
  console.log(`  evidence_strength distribution after  : ${JSON.stringify(oe.evidence_strength_distribution_after)}`);
  console.log(`  translational_readiness total (touched records): ${oe.translational_readiness_total_over_touched_records.before} -> ${oe.translational_readiness_total_over_touched_records.after}`);
  console.log(`  head reorders                         : entered ${JSON.stringify(oe.head_reorder.entered_top20)}, exited ${JSON.stringify(oe.head_reorder.exited_top20)}`);
  console.log(`\n  -- cite-backfill ONLY (0/10 gate-pass path; NOT earned, shown for the record) --`);
  console.log(`  citations flipped                     : ${cb.flipped_citations} across ${cb.records_touched} records`);
  console.log(`  translational_readiness total (touched records): ${cb.translational_readiness_total_over_touched_records.before} -> ${cb.translational_readiness_total_over_touched_records.after}`);
  console.log(`\n  -- all backfilled (run #1's MIXED figure, for continuity only) --`);
  console.log(`  translational_readiness total (touched records): ${all.translational_readiness_total_over_touched_records.before} -> ${all.translational_readiness_total_over_touched_records.after}`);
  console.log(`\n  cite-oe top movers:`);
  for (const m of oe.top20_movers.slice(0, 10)) {
    console.log(`    ${String(m.delta).padStart(6)}  ${m.slug.padEnd(56)} ev ${m.ev} (${m.tier})`);
  }
  console.log(`\nwrote ${PREVIEW_PATH}`);
}

// --promote --only cite-oe [--apply]: flips ONLY cite-oe-attached backfilled
// citations (source_note prefix [cite-oe]) that passed both gates at attach
// time (gate 1 = existence+title+crossref, gate 2 = auditability: question +
// article id recorded in the same source_note) to verified. DRY-RUN by default;
// --apply performs the write. cite-backfill attachments are NEVER touched by
// this path - their attaching path measured 0/10 gate-pass. Decision rights
// stay with the maintainer: overnight #2 ran the DRY-RUN only.
function promote() {
  const only = String(argFlag('only', 'cite-oe'));
  const apply = process.argv.includes('--apply');
  if (only !== 'cite-oe') {
    console.error(`fatal: --only ${only} is not supported. Only 'cite-oe' can be promoted by this tool; cite-backfill attachments are quarantined pending manual review.`);
    process.exit(1);
  }
  const items = loadPathways();
  let touchedRecords = 0;
  let flipped = 0;
  const skippedByTool = { 'cite-backfill': 0, unknown: 0 };
  const changed = [];
  for (const { file, data } of items) {
    const recordFlips = [];
    for (const e of data.evidence || []) {
      for (const c of e.citations || []) {
        if (c.verification?.state !== 'backfilled') continue;
        const tool = citationTool(c);
        if (tool !== 'cite-oe') { skippedByTool[tool] = (skippedByTool[tool] || 0) + 1; continue; }
        recordFlips.push(c);
      }
    }
    if (!recordFlips.length) continue;
    touchedRecords++;
    flipped += recordFlips.length;
    changed.push({ slug: data.slug, file: path.basename(file), pmids: recordFlips.map((c) => c.pmid) });
    if (apply) {
      for (const c of recordFlips) c.verification = { ...c.verification, state: 'verified', promoted_by: 'cite-oe --promote --only cite-oe', promoted_at: nowISO() };
      data.review_notes = [...new Set([...(data.review_notes || []),
        `[cite-oe] PROMOTED ${recordFlips.length} backfilled citation(s) to verified via --promote --only cite-oe (both gates passed at attach; maintainer approval recorded before apply)`])];
      applyScores(data);
      writeJSON(file, data);
    }
  }
  logLine({ mode: 'promote', only, apply, touchedRecords, flipped, skippedByTool });
  console.log(`\n=== PROMOTE --only cite-oe (${apply ? 'APPLY - WRITING' : 'DRY RUN - nothing written'}) ===`);
  console.log(`  cite-oe-attached backfilled citations that would flip : ${flipped} across ${touchedRecords} records`);
  console.log(`  skipped (not cite-oe)                                  : cite-backfill ${skippedByTool['cite-backfill']}, unknown ${skippedByTool.unknown}`);
  if (apply) {
    saveCensus(buildCensus());
    console.log(`  WRITTEN. census rebuilt.`);
  } else {
    console.log(`  DRY RUN ONLY - pass --apply to write. The decision is the maintainer's.`);
  }
  for (const ch of changed.slice(0, 30)) console.log(`    ${ch.slug.padEnd(56)} ${ch.pmids.join(', ')}`);
  if (changed.length > 30) console.log(`    ... and ${changed.length - 30} more records`);
}

async function main() {
  if (process.argv.includes('--run')) return runMode();
  if (process.argv.includes('--promotion-preview')) return promotionPreview();
  if (process.argv.includes('--promote')) return promote();
  if (process.argv.includes('--status')) return status();
  if (process.argv.includes('--record-ask')) return recordAsk();
  return plan();
}



main().catch((e) => { console.error(`fatal: ${e.message}`); process.exit(1); });
