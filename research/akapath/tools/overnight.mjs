#!/usr/bin/env node
// Autonomous overnight orchestrator. Start it and walk away.
//
//   node tools/overnight.mjs [--hours 8] [--passes 8] [--concurrency 3]
//                            [--per-domain 8] [--review-every 1] [--fresh]
//
// It runs every role itself, in a loop, until the time or request budget runs out:
//
//   generate  -> parallel workers across disjoint domains
//   repair    -> failed records go back to the model with their validator errors
//   verify    -> every PMID checked against PubMed (free, no request)
//   review    -> one big pass over the whole corpus: clusters, contradictions, gaps
//   plan      -> the reviewer's gaps and the corpus's dangling slugs become the NEXT
//                pass's work list, so each cycle is aimed by the last one
//   publish   -> brain map + findings rebuilt after every pass
//
// Nothing here needs a human. Phases are individually fault-isolated: a failure in
// one is logged and the loop continues, because the expensive failure mode overnight
// is a run that dies at 2am, not one that skips a step.
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import {
  DIRS, ensureDirs, readJSON, writeJSON, nowISO, newRunId,
  clearStaleLocks, argFlag, loadPathways,
} from './lib/core.mjs';
import { buildCensus, saveCensus, renderCensusForPrompt } from './lib/census.mjs';
import { pool, LIMITS, MODEL, ledgerStatus } from './lib/llm.mjs';
import { runDomain, repairRejected, emptyStats } from './lib/generator.mjs';
import { buildWorkList as assembleWorkList } from './lib/worklist.mjs';

const HOURS = Number(argFlag('hours', 8));
const MAX_PASSES = Number(argFlag('passes', 8));
const CONCURRENCY = Number(argFlag('concurrency', LIMITS.concurrency));
const PER_DOMAIN = Number(argFlag('per-domain', 8));
const REVIEW_EVERY = Number(argFlag('review-every', 1));
const FRESH = !!argFlag('fresh', false);
const RESERVE_REQUESTS = 20; // leave room for the closing review + repair

const STATE = path.join(DIRS.runs, 'overnight.state.json');
const LOGFILE = path.join(DIRS.runs, 'overnight.log');
const DEADLINE = Date.now() + HOURS * 3600_000;

let stopping = false;
let state;

function log(msg) {
  const line = `[${new Date().toISOString().slice(11, 19)}] ${msg}`;
  console.log(line);
  try { fs.appendFileSync(LOGFILE, line + '\n'); } catch {}
}

function loadState() {
  if (!FRESH && fs.existsSync(STATE)) {
    try {
      const s = readJSON(STATE);
      log(`resuming session ${s.session_id} from pass ${s.pass}`);
      return s;
    } catch {}
  }
  return {
    session_id: newRunId(), started_at: nowISO(), pass: 1,
    passes: [], totals: { created: 0, enriched: 0, repaired: 0, rejected: 0 },
  };
}
function checkpoint() {
  state.updated_at = nowISO();
  state.deadline = new Date(DEADLINE).toISOString();
  state.ledger = ledgerStatus();
  try { writeJSON(STATE, state); } catch (e) { log(`! checkpoint failed: ${e.message}`); }
}

// Run one of the standalone CLI steps as a subprocess. Isolating them means a
// crash in verify or brainmap cannot take the orchestrator down with it.
function runStep(script, args = []) {
  return new Promise((resolve) => {
    const child = spawn(process.execPath, [path.join(DIRS.root, 'tools', script), ...args], {
      cwd: DIRS.root, stdio: ['ignore', 'pipe', 'pipe'],
    });
    let out = '';
    child.stdout.on('data', (d) => { out += d; });
    child.stderr.on('data', (d) => { out += d; });
    child.on('close', (code) => {
      for (const line of out.trim().split('\n').slice(-6)) if (line.trim()) log(`    ${line.trim()}`);
      resolve({ code, out });
    });
    child.on('error', (e) => { log(`    ! ${script} failed to start: ${e.message}`); resolve({ code: -1, out: '' }); });
  });
}

const budgetLeft = () => Date.now() < DEADLINE && ledgerStatus().remaining > RESERVE_REQUESTS && !stopping;

// Pass 1 sweeps the frontier. Later passes are assembled by lib/worklist.mjs:
// reviewer gaps, contested contradiction repairs, dangling slugs, thin slices.
function buildWorkList(pass, census) {
  return assembleWorkList({
    pass,
    census,
    frontierPath: path.join(DIRS.frontier, 'domains.json'),
    reviewPath: path.join(DIRS.graph, 'review.json'),
    contestOnly: !!process.env.AKAPATH_CONTEST_ONLY,
  });
}

async function runPass(pass) {
  const census = saveCensus(buildCensus());
  const work = buildWorkList(pass, census);
  if (!work.length) { log(`pass ${pass}: nothing to do`); return null; }

  const censusText = renderCensusForPrompt(census);
  const runId = `${state.session_id}_p${pass}`;
  const stats = emptyStats();
  const started = Date.now();

  log(`\n=== PASS ${pass}/${MAX_PASSES} === ${work.length} work item(s), corpus=${census.count}, ${ledgerStatus().remaining} requests left`);

  // --- generate ---------------------------------------------------------
  const live = work.filter(() => budgetLeft());
  const results = await pool(live, CONCURRENCY, async (d) => {
    if (!budgetLeft()) return;
    return runDomain({ domain: d, censusText, census, stats, runId, perDomain: PER_DOMAIN, log });
  });
  for (const [i, r] of results.entries()) {
    if (r && !r.ok) { stats.errors.push(`${live[i].id}: ${r.error.message}`); log(`  ! ${live[i].id}: ${r.error.message}`); }
  }

  // --- repair -----------------------------------------------------------
  if (stats.rejected.some((r) => r.record) && budgetLeft()) {
    log(`  repairing ${stats.rejected.length} rejected record(s)`);
    try { await repairRejected({ stats, census, runId, log }); }
    catch (e) { log(`  ! repair failed: ${e.message}`); }
  }

  saveCensus(buildCensus());

  // --- verify (free) ----------------------------------------------------
  log('  verify (PubMed, no request cost)');
  await runStep('verify.mjs', ['--quiet']);

  // --- review (one big request) ----------------------------------------
  if (pass % REVIEW_EVERY === 0 && ledgerStatus().remaining > 5 && !stopping) {
    log('  review (whole corpus, 1 request)');
    await runStep('review.mjs', ['--apply']);
  }

  // --- publish (free) ---------------------------------------------------
  await runStep('brainmap.mjs');
  await runStep('report.mjs');

  const summary = {
    pass, run_id: runId, at: nowISO(),
    elapsed_s: Math.round((Date.now() - started) / 1000),
    work: work.map((w) => w.id),
    created: stats.created.length, enriched: stats.enriched.length,
    repaired: stats.repaired.length, rejected: stats.rejected.length,
    collisions: stats.collisions.length, errors: stats.errors.slice(0, 10),
    corpus_after: buildCensus().count,
  };
  state.passes.push(summary);
  state.totals.created += summary.created;
  state.totals.enriched += summary.enriched;
  state.totals.repaired += summary.repaired;
  state.totals.rejected += summary.rejected;

  log(`--- pass ${pass} done in ${summary.elapsed_s}s: +${summary.created} created, ${summary.enriched} enriched, ${summary.repaired} repaired, ${summary.rejected} still bad, corpus=${summary.corpus_after}`);
  return summary;
}

async function main() {
  ensureDirs();
  clearStaleLocks();
  state = loadState();

  for (const sig of ['SIGINT', 'SIGTERM']) {
    process.on(sig, () => {
      if (stopping) process.exit(1);
      stopping = true;
      log(`\n${sig} received - finishing current work then checkpointing. Press again to force quit.`);
    });
  }

  log(`\n${'='.repeat(64)}`);
  log(`akapath overnight  session=${state.session_id}  model=${MODEL}`);
  log(`budget: ${HOURS}h (until ${new Date(DEADLINE).toLocaleTimeString()}), ${MAX_PASSES} passes max, ${ledgerStatus().remaining} requests left`);
  log(`concurrency=${CONCURRENCY} per-domain=${PER_DOMAIN} review-every=${REVIEW_EVERY}`);
  log(`resume with:  node tools/overnight.mjs   (state in runs/overnight.state.json)`);
  log('='.repeat(64));

  while (state.pass <= MAX_PASSES && budgetLeft()) {
    try {
      const s = await runPass(state.pass);
      if (s && s.created === 0 && s.enriched === 0 && s.repaired === 0) {
        if (s.errors?.length) {
          // Items that never delivered are NOT evidence of convergence. The
          // ox-alpha retirement and the B.AI activity-cost limit both looked
          // exactly like this; reading exhaustion as convergence caused a
          // premature stop once already.
          log(`pass ${state.pass} delivered nothing: ${s.errors.length} work item(s) failed (provider trouble, not convergence) - continuing`);
          state.pass++;
          checkpoint();
          continue;
        }
        log(`pass ${state.pass} produced nothing new - corpus has converged, stopping early`);
        state.pass++;
        checkpoint();
        break;
      }
    } catch (e) {
      // Never let one pass kill the night.
      log(`! pass ${state.pass} threw: ${e.message}`);
      state.passes.push({ pass: state.pass, error: e.message, at: nowISO() });
    }
    state.pass++;
    checkpoint();
  }

  checkpoint();
  const led = ledgerStatus();
  const reason = stopping ? 'interrupted' : Date.now() >= DEADLINE ? 'time budget reached'
    : led.remaining <= RESERVE_REQUESTS ? 'request budget reached' : 'passes complete';

  log(`\n${'='.repeat(64)}`);
  log(`session ${state.session_id} finished: ${reason}`);
  log(`passes run       ${state.passes.length}`);
  log(`created          ${state.totals.created}`);
  log(`enriched         ${state.totals.enriched}`);
  log(`repaired         ${state.totals.repaired}`);
  log(`still rejected   ${state.totals.rejected}`);
  log(`corpus size      ${buildCensus().count}`);
  log(`requests used    ${led.used} (${led.remaining} left today)`);
  log(`\nread:  docs/FINDINGS.md   docs/BRAINMAP.md   graph/brainmap.html`);
  log('='.repeat(64));
}

main().catch((e) => { log(`fatal: ${e.message}`); checkpoint(); process.exit(1); });
