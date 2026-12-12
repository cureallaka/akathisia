#!/usr/bin/env node
// One-shot parallel generator. For unattended multi-pass runs use tools/overnight.mjs.
//
//   node tools/generate.mjs [--domain <id>] [--priority 1] [--per-domain 8]
//                           [--concurrency 3] [--limit 5] [--no-repair]
import path from 'node:path';
import {
  DIRS, ensureDirs, readJSON, writeJSON, nowISO, newRunId, clearStaleLocks, argFlag,
} from './lib/core.mjs';
import { buildCensus, saveCensus, renderCensusForPrompt } from './lib/census.mjs';
import { pool, LIMITS, MODEL, ledgerStatus } from './lib/llm.mjs';
import { runDomain, repairRejected, emptyStats } from './lib/generator.mjs';

export function selectDomains() {
  const all = readJSON(path.join(DIRS.frontier, 'domains.json')).domains;
  let domains = all;
  const only = argFlag('domain');
  const prio = argFlag('priority');
  if (typeof only === 'string') domains = domains.filter((d) => d.id === only);
  if (prio && prio !== true) domains = domains.filter((d) => String(d.priority) === String(prio));
  domains = [...domains].sort((a, b) => (a.priority || 9) - (b.priority || 9));
  const limit = argFlag('limit');
  if (limit && limit !== true) domains = domains.slice(0, Number(limit));
  return domains;
}

async function main() {
  ensureDirs();
  const cleared = clearStaleLocks();
  if (cleared) console.log(`cleared ${cleared} stale lock(s)`);

  const RUN_ID = newRunId();
  const PER_DOMAIN = Number(argFlag('per-domain', 8));
  const CONCURRENCY = Number(argFlag('concurrency', LIMITS.concurrency));
  const REPAIR = !argFlag('no-repair', false);

  const domains = selectDomains();
  if (!domains.length) { console.error('no domains matched'); process.exit(1); }

  const census = saveCensus(buildCensus());
  const censusText = renderCensusForPrompt(census);

  console.log(`\nakapath generate  run=${RUN_ID}  model=${MODEL}`);
  console.log(`domains=${domains.length}  concurrency=${CONCURRENCY}  per-domain=${PER_DOMAIN}`);
  console.log(`census=${census.count} pathways, ${census.dangling_slugs.length} dangling slugs`);
  console.log(`ledger: ${ledgerStatus().used} requests used today\n`);

  const stats = emptyStats();
  const started = Date.now();
  const log = (m) => console.log(m);

  const results = await pool(domains, CONCURRENCY, (d) =>
    runDomain({ domain: d, censusText, census, stats, runId: RUN_ID, perDomain: PER_DOMAIN, log }));
  for (const [i, r] of results.entries()) if (!r.ok) stats.errors.push(`${domains[i].id}: ${r.error.message}`);

  if (REPAIR && stats.rejected.some((r) => r.record)) {
    console.log(`\nrepairing ${stats.rejected.length} rejected record(s)...`);
    await repairRejected({ stats, census, runId: RUN_ID, log });
  }

  saveCensus(buildCensus());

  const record = {
    run_id: RUN_ID, at: nowISO(), model: MODEL,
    domains: domains.map((d) => d.id),
    elapsed_s: Math.round((Date.now() - started) / 1000),
    created: stats.created, enriched: stats.enriched, repaired: stats.repaired,
    collisions: stats.collisions, noop: stats.noop, errors: stats.errors,
    rejected: stats.rejected.map((r) => ({ slug: r.slug, errors: r.errors.slice(0, 6) })),
    ledger_after: ledgerStatus(),
  };
  writeJSON(path.join(DIRS.runs, `${RUN_ID}.json`), record);

  console.log(`\n--- run ${RUN_ID} complete in ${record.elapsed_s}s ---`);
  console.log(`created   ${stats.created.length}`);
  console.log(`enriched  ${stats.enriched.length}`);
  console.log(`repaired  ${stats.repaired.length}`);
  console.log(`skipped   ${stats.collisions.length} duplicate(s), ${stats.noop.length} no-op enrich(es)`);
  console.log(`rejected  ${stats.rejected.length}`);
  for (const r of stats.rejected.slice(0, 6)) console.log(`   x ${r.slug}: ${r.errors.slice(0, 3).join(' | ')}`);
  if (stats.errors.length) {
    console.log(`errors    ${stats.errors.length}`);
    for (const e of stats.errors.slice(0, 6)) console.log(`   ! ${e}`);
  }
  const after = ledgerStatus();
  console.log(`\nrequests used today: ${after.used} (${after.remaining} left)`);
  console.log(`next: npm run verify`);
}

main().catch((e) => { console.error(`\nfatal: ${e.message}`); process.exit(1); });
