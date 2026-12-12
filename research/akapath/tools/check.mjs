#!/usr/bin/env node
// Validates and scores every file in pathways/. This is the feedback loop for an
// agent writing records by hand: write a file, run `npm run check`, fix what it
// names, repeat. Exits non-zero while anything is wrong.
import path from 'node:path';
import { DIRS, loadPathways, writeJSON, slugify } from './lib/core.mjs';
import { validatePathway } from './lib/validate.mjs';
import { applyScores } from './lib/score.mjs';
import { buildCensus, saveCensus, findCollision } from './lib/census.mjs';

const items = loadPathways();
if (!items.length) { console.log('pathways/ is empty - nothing to check'); process.exit(0); }

let bad = 0;
const seen = new Map();

for (const { file, data } of items) {
  const base = path.basename(file, '.json');
  const errs = [];

  // Filename must equal slug, or the census and the brain map disagree with disk.
  if (data.slug !== base) errs.push(`slug "${data.slug}" does not match filename "${base}.json"`);
  if (data.slug && slugify(data.slug) !== data.slug) errs.push(`slug "${data.slug}" is not valid kebab-case`);
  if (data.id && data.slug && data.id !== `pw_${data.slug.replace(/-/g, '_')}`) {
    errs.push(`id should be "pw_${data.slug.replace(/-/g, '_')}"`);
  }

  // Fill in the machine-owned fields rather than complaining about them.
  data.schema_version = '1.0.0';
  if (data.slug) data.id = `pw_${data.slug.replace(/-/g, '_')}`;
  data.status = data.status || 'draft';
  data.provenance = data.provenance || {};
  data.provenance.created_at = data.provenance.created_at || new Date().toISOString();
  data.provenance.model = data.provenance.model || 'unknown';
  data.provenance.run_id = data.provenance.run_id || 'manual';
  data.provenance.revision = data.provenance.revision || 1;
  data.provenance.grounding = 'parametric_recall';
  applyScores(data);

  errs.push(...validatePathway(data));

  for (const a of [data.canonical_name, ...(data.aliases || [])]) {
    if (!a) continue;
    const k = String(a).toLowerCase().replace(/[^a-z0-9]/g, '');
    if (seen.has(k) && seen.get(k) !== data.slug) errs.push(`alias "${a}" collides with ${seen.get(k)}`);
    seen.set(k, data.slug);
  }

  if (errs.length) {
    bad++;
    console.log(`\n  \x1b[31mFAIL\x1b[0m ${base}.json`);
    for (const e of errs.slice(0, 10)) console.log(`       - ${e}`);
    if (errs.length > 10) console.log(`       ... ${errs.length - 10} more`);
  } else {
    writeJSON(file, data);
    console.log(`  \x1b[32mOK\x1b[0m   ${base}.json   ${data.scores.signature}  composite=${data.scores.composite} discovery=${data.scores.discovery_value}`);
  }
}

const census = saveCensus(buildCensus());
console.log(`\n${items.length - bad}/${items.length} valid${bad ? `, \x1b[31m${bad} need fixing\x1b[0m` : ''}`);
if (census.dangling_slugs.length) {
  console.log(`${census.dangling_slugs.length} dangling slug(s) - referenced but not yet written: ${census.dangling_slugs.slice(0, 10).join(', ')}`);
}
if (!bad) console.log('\nnext: npm run verify');
process.exit(bad ? 1 : 0);
