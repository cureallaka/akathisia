#!/usr/bin/env node
// Prints the folder population - the same view the generator agents receive.
//   node tools/census-cli.mjs [--prompt] [--json] [--sort composite|discovery|translational]
import { argFlag } from './lib/core.mjs';
import { buildCensus, saveCensus, renderCensusForPrompt } from './lib/census.mjs';
import { loadPathways } from './lib/core.mjs';

const census = saveCensus(buildCensus());

if (argFlag('json')) { console.log(JSON.stringify(census, null, 2)); process.exit(0); }
if (argFlag('prompt')) { console.log(renderCensusForPrompt(census)); process.exit(0); }

const sortKey = argFlag('sort', 'composite');
const rows = loadPathways().map(({ data: p }) => ({
  slug: p.slug,
  sig: p.scores?.signature || '',
  composite: p.scores?.composite ?? 0,
  discovery: p.scores?.discovery_value ?? 0,
  translational: p.scores?.translational_readiness ?? 0,
  evidence: p.scores?.best_evidence_tier || 'none',
  system: p.system,
  rev: p.provenance?.revision ?? 1,
}));
rows.sort((a, b) => (b[sortKey === 'discovery' ? 'discovery' : sortKey === 'translational' ? 'translational' : 'composite']) -
                    (a[sortKey === 'discovery' ? 'discovery' : sortKey === 'translational' ? 'translational' : 'composite']));

console.log(`\nakapath census - ${census.count} pathway(s), sorted by ${sortKey}\n`);
console.log('  comp  disc  tran  ratings              system                    rev  slug');
console.log('  ' + '-'.repeat(100));
for (const r of rows) {
  console.log(`  ${String(r.composite).padStart(4)}  ${String(r.discovery).padStart(4)}  ${String(r.translational).padStart(4)}  ${r.sig.padEnd(20)} ${r.system.padEnd(25)} ${String(r.rev).padStart(3)}  ${r.slug}`);
}
if (census.dangling_slugs.length) {
  console.log(`\n${census.dangling_slugs.length} dangling slug(s) - referenced but never written (next pathways worth adding):`);
  for (const s of census.dangling_slugs) console.log(`  - ${s}`);
}
const bySystem = {};
for (const r of rows) bySystem[r.system] = (bySystem[r.system] || 0) + 1;
console.log('\ncoverage by system:');
for (const [s, n] of Object.entries(bySystem).sort((a, b) => b[1] - a[1])) console.log(`  ${String(n).padStart(3)}  ${s}`);
