#!/usr/bin/env node
// Deterministic corpus hygiene that needs no model judgement.
//
//   node tools/normalize.mjs [--apply] [--rename "old-slug=NEW_SLUG::New canonical name" ...]
//
// 1. Target-array collapse. Additive enrichment over many passes accumulates
//    duplicate target entries (same gene, varying name strings, so mergePatch's
//    array keys never matched - observed: one gene repeated ten times). Group by
//    symbol, keep the highest-confidence entry per symbol. Global, mechanical.
//
// 2. Slug renames for review-flagged identity drift. Only applied where the
//    reviewer explicitly named the correct mechanism, and always as an explicit
//    --rename argument so the mapping is auditable in the invocation itself.
//    A rename rewrites the file, the id, inbound edges across the corpus, and
//    keeps the old slug as an alias so future creates collide correctly.
import path from 'node:path';
import fs from 'node:fs';
import { DIRS, loadPathways, writeJSON, nowISO, newRunId, slugify, aliasKey } from './lib/core.mjs';
import { validatePathway } from './lib/validate.mjs';
import { applyScores } from './lib/score.mjs';
import { buildCensus, saveCensus } from './lib/census.mjs';

const APPLY = process.argv.includes('--apply');
const RENAMES = (() => {
  const out = [];
  const argv = process.argv.slice(2);
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] !== '--rename') continue;
    const spec = argv[i + 1] || '';
    const eq = spec.indexOf('=');
    const dc = spec.indexOf('::');
    if (eq < 1 || dc < eq) { console.error(`bad --rename spec: ${spec}`); process.exit(1); }
    out.push({
      old: argv[i + 1].slice(0, eq).trim(),
      slug: slugify(spec.slice(eq + 1, dc).trim()),
      name: spec.slice(dc + 2).trim(),
    });
    i++;
  }
  return out;
})();

const RUN_ID = `norm_${newRunId().slice(4)}`;

function collapseTargets(data) {
  const groups = new Map();
  for (const t of data.targets || []) {
    if (!t.symbol) continue;
    const k = t.symbol.toUpperCase();
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(t);
  }
  const kept = [];
  let dropped = 0;
  for (const [, arr] of groups) {
    arr.sort((a, b) => (b.confidence ?? 0) - (a.confidence ?? 0));
    kept.push(arr[0]);
    dropped += arr.length - 1;
  }
  return { targets: kept, dropped };
}

function renameRecord(data, ren) {
  data.slug = ren.slug;
  data.id = `pw_${ren.slug.replace(/-/g, '_')}`;
  data.aliases = [...new Set([...(data.aliases || []), ren.old])].filter(Boolean);
  data.review_notes = [...new Set([...(data.review_notes || []),
    `[${RUN_ID}] renamed from ${ren.old} per reviewer identity-drift finding; canonical_name set to reviewer-described mechanism`])];
  data.canonical_name = ren.name;
  return data;
}

function main() {
  const items = loadPathways();
  console.log(`\nakapath normalize: ${items.length} pathways, ${RENAMES.length} rename(s)`);

  // --- renames first (affects file paths + inbound edges) ---
  const slugMap = new Map(); // old slug -> new slug
  for (const ren of RENAMES) {
    const hit = items.find(({ data }) => data.slug === ren.old);
    if (!hit) { console.log(`  ! rename source missing: ${ren.old}`); continue; }
    slugMap.set(ren.old, ren.slug);
    const newPath = path.join(DIRS.pathways, `${ren.slug}.json`);
    if (fs.existsSync(newPath)) { console.log(`  ! rename target exists: ${ren.slug}`); slugMap.delete(ren.old); continue; }
    if (APPLY) {
      const data = renameRecord(hit.data, ren);
      applyScores(data);
      const errs = validatePathway(data);
      if (errs.length) { console.log(`  ! renamed record invalid: ${errs[0]}`); slugMap.delete(ren.old); continue; }
      writeJSON(newPath, data);
      fs.rmSync(hit.file);
      console.log(`  renamed ${ren.old} -> ${ren.slug}`);
    } else {
      console.log(`  [dry] would rename ${ren.old} -> ${ren.slug} :: ${ren.name}`);
    }
  }

  // --- retarget inbound edges for renamed slugs (all records) ---
  if (APPLY && slugMap.size) {
    for (const { file, data } of loadPathways()) {
      let dirty = false;
      for (const e of data.interactions || []) {
        if (slugMap.has(e.slug)) { e.slug = slugMap.get(e.slug); dirty = true; }
      }
      if (!dirty) continue;
      applyScores(data);
      if (validatePathway(data).length === 0) writeJSON(file, data);
    }
    console.log(`  retargeted inbound edges for ${slugMap.size} rename(s)`);
  }

  // --- resolve dead-name edges: an interaction slug that matches no record but
  // --- alias-resolves to one is a reference to a merged-away twin; rewrite it
  // --- to the survivor instead of leaving an edge nothing can ever resolve.
  // --- Resolution order: census aliases, then the merged-slugs manifest that
  // --- dedup maintains (backfilled here from "absorbed duplicate" notes).
  {
    const manifestPath = path.join(DIRS.runs, 'merged-slugs.json');
    const manifest = fs.existsSync(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath, 'utf8')) : {};
    // Backfill: every dedup keeper recorded which losers it absorbed.
    for (const { data } of loadPathways()) {
      for (const note of data.review_notes || []) {
        const m = String(note).match(/\[dedup_[0-9a-z_]+\] absorbed duplicate ([a-z0-9-]+)/);
        if (m && m[1] !== data.slug && !manifest[m[1]]) manifest[m[1]] = data.slug;
      }
    }
    if (APPLY) { fs.mkdirSync(DIRS.runs, { recursive: true }); fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2)); }

    const census = buildCensus();
    const present = new Set(loadPathways().map(({ data }) => data.slug));
    let retargeted = 0;
    for (const { file, data } of loadPathways()) {
      let dirty = false;
      for (const e of data.interactions || []) {
        if (!e.slug || present.has(e.slug)) continue;
        const keeper = census.by_alias[aliasKey(e.slug)] || manifest[e.slug];
        if (!keeper) continue;
        if (keeper === data.slug) {
          // Self-reference through a dead alias (the record absorbed its own
          // twin): an edge to itself is meaningless, drop it.
          data.interactions = data.interactions.filter((x) => x !== e);
          dirty = true; retargeted++;
          continue;
        }
        if (present.has(keeper)) { e.slug = keeper; dirty = true; retargeted++; }
      }
      if (!dirty) continue;
      applyScores(data);
      if (validatePathway(data).length === 0) writeJSON(file, data);
      else console.log(`  ! ${data.slug} invalid after edge-resolve, skipped`);
    }
    console.log(`  dead-name edges resolved to keepers: ${retargeted}`);
  }

  // --- target collapse (global) ---
  let totalDropped = 0;
  let touched = 0;
  for (const { file, data } of loadPathways()) {
    const { targets, dropped } = collapseTargets(data);
    if (!dropped) continue;
    totalDropped += dropped;
    data.targets = targets;
    data.provenance.updated_at = nowISO();
    data.provenance.enriched_by = [...new Set([...(data.provenance?.enriched_by || []), RUN_ID])];
    applyScores(data);
    if (APPLY) {
      const errs = validatePathway(data);
      if (errs.length) { console.log(`  ! ${data.slug} invalid after collapse, skipped: ${errs[0]}`); continue; }
      writeJSON(file, data);
    }
    touched++;
  }
  console.log(`\ntarget duplicates removed: ${totalDropped} across ${touched} record(s)${APPLY ? '' : ' [dry]'}`);
  if (APPLY) saveCensus(buildCensus());
  console.log(APPLY ? 'next: npm run verify && npm run brainmap && npm run report' : 'dry run only - rerun with --apply');
}

main();
