// RUN-3 Pass C, Step 3 helper: build curated.json from the 18 red-team return files.
// Converts {slug, candidates:[...]} -> [{slug, add:[...], remove:[]}] expected by
// tools/run3-apply-contradictions.mjs. Curation rules applied here (logged for the report):
//   C1. All candidates accepted as ADD edges with provenance "run3-passC" (set by the applier).
//   C2. Removals: none (all agents reported curated discipline; no edges deleted).
//   C3. Tier standardization: PMID:1534178 (Farde 1992, PET-verified selective D1/D2 blockade
//       challenge in humans) assigned T2 (controlled human experimental challenge) wherever
//       an agent returned T3.
// No scores are written; this file touches edges only.
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';

const dir = new URL('../blind/runs/RUN3-PASS/', import.meta.url);
const files = readdirSync(dir).filter(n => /^return-.*\.json$/.test(n)).sort();
const curated = [];
let total = 0;
const TIER_NORMALIZE = { 'PMID:1534178': 'T2' }; // C3: Farde 1992 standardized to T2

for (const name of files) {
  const path = new URL(name, dir);
  const raw = JSON.parse(readFileSync(path, 'utf8'));
  if (!raw.slug || !Array.isArray(raw.candidates)) {
    console.error(`SKIP (bad shape): ${path}`);
    continue;
  }
  const add = raw.candidates.map(c => {
    const tier = TIER_NORMALIZE[c.pmid] ?? c.tier;
    return { ...c, tier };
  });
  curated.push({ slug: raw.slug, add, remove: [] });
  total += add.length;
}
writeFileSync(new URL('curated.json', dir), JSON.stringify({ note: 'run-3 Pass C curated applications; built from return-*.json by tools/run3-build-curated.mjs', applications: curated }, null, 2) + '\n');
console.log(`Wrote curated.json: ${curated.length} models, ${total} candidate ADD edges, 0 removals`);
for (const c of curated) console.log(`  ${c.slug}: ${c.add.length}`);
