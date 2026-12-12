#!/usr/bin/env node
// Recomputes every score from the stored judgements. Run after any change to
// docs/SCORING.md or lib/score.mjs - scores are derived data, never authored.
import { loadPathways, writeJSON } from './lib/core.mjs';
import { applyScores, SCORER_VERSION } from './lib/score.mjs';
import { validatePathway } from './lib/validate.mjs';
import { buildCensus, saveCensus } from './lib/census.mjs';

const items = loadPathways();
let changed = 0, invalid = 0;

for (const { file, data } of items) {
  const before = JSON.stringify(data.scores || {});
  applyScores(data);
  if (JSON.stringify(data.scores) !== before) changed++;
  const errs = validatePathway(data);
  if (errs.length) { invalid++; console.log(`  ! ${data.slug}: ${errs[0]}`); }
  writeJSON(file, data);
}

const census = saveCensus(buildCensus());
console.log(`\nrescored ${items.length} pathway(s) with ${SCORER_VERSION}: ${changed} changed, ${invalid} invalid`);
if (census.count) {
  console.log('\ntop 10 by composite:');
  for (const e of census.entries.slice(0, 10)) {
    console.log(`  ${String(e.composite).padStart(5)}  ${e.signature.padEnd(20)}  ${e.slug}`);
  }
}
