#!/usr/bin/env node
// Merges reviewer-identified duplicate pathway records onto one keeper slug.
//
//   node tools/dedup.mjs [--apply] [--from graph/review.json]
//
// Without --apply it prints what it would do. The reviewer names duplicate
// clusters but never merges them itself - merging deletes records, which is a
// destructive act that deserves its own auditable tool run.
//
// What is absorbed into the keeper is deliberately narrow:
//   - aliases                     (so future creates collide INTO the keeper)
//   - interaction edges           (retargeted verbatim)
//   - biomarkers / predictions / open questions   (additive by nature)
//   - evidence entries            (ONLY if they contain >=1 VERIFIED citation -
//                                  otherwise a merge would launder an unverifiable
//                                  human-tier claim into a surviving record)
//   - review_notes                (history must survive record deletion)
// Ratings, mechanisms, targets and risks are NOT merged: two records flagged as
// duplicates may still disagree about exactly those fields, and silently unioning
// contradictory ratings is how chimera records happen (see AGENTS.md history).
import path from 'node:path';
import fs from 'node:fs';
import { DIRS, loadPathways, readJSON, writeJSON, nowISO, newRunId } from './lib/core.mjs';
import { validatePathway } from './lib/validate.mjs';
import { applyScores } from './lib/score.mjs';
import { buildCensus, saveCensus } from './lib/census.mjs';

const APPLY = process.argv.includes('--apply');
const FROM = (() => {
  const i = process.argv.indexOf('--from');
  return i > -1 ? process.argv[i + 1] : path.join(DIRS.graph, 'review.json');
})();

const RUN_ID = `dedup_${newRunId().slice(4)}`;

function loadReviewDuplicates() {
  if (!fs.existsSync(FROM)) { console.error(`no review file at ${FROM}`); process.exit(1); }
  const r = readJSON(FROM);
  const dups = r.duplicates || [];
  console.log(`review ${r.run_id || '?'} (${r.at || '?'}) -> ${dups.length} duplicate cluster(s)`);
  return dups;
}

function pickKeeper(slugs) {
  const bySlug = new Map(loadPathways().map(({ data }) => [data.slug, data]));
  // Most-developed survivor wins when the reviewer expressed no preference.
  const alive = slugs.filter((s) => bySlug.has(s));
  if (!alive.length) return null;
  return alive.sort((a, b) => {
    const A = bySlug.get(a), B = bySlug.get(b);
    return (B.provenance?.revision || 1) - (A.provenance?.revision || 1)
        || (B.scores?.composite || 0) - (A.scores?.composite || 0);
  })[0];
}

const uniqBy = (arr, key) => {
  const seen = new Set();
  return (arr || []).filter((x) => {
    const k = key(x);
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
};
const edgeKey = (e) => `${e.slug}|${e.type}`;

function absorbIntoKeeper(keeper, loser) {
  keeper.aliases = [...new Set([...(keeper.aliases || []), ...(loser.aliases || []), loser.slug])].filter(Boolean);
  if (!keeper.one_line && loser.one_line) keeper.one_line = loser.one_line;

  keeper.interactions = uniqBy(
    [...(keeper.interactions || []), ...(loser.interactions || []).filter((e) => e.slug !== keeper.slug)],
    edgeKey
  );
  for (const key of ['biomarkers', 'testable_predictions', 'open_questions']) {
    keeper[key] = [...new Set([...(keeper[key] || []), ...(loser[key] || [])])];
  }

  const supportedEvidence = (loser.evidence || []).filter((e) =>
    (e.citations || []).some((c) => c.verification?.state === 'verified'));
  if (supportedEvidence.length) {
    const claimKey = (e) => `${e.tier}|${(e.claim || '').slice(0, 80)}`;
    keeper.evidence = uniqBy([...(keeper.evidence || []), ...supportedEvidence], claimKey);
  }

  keeper.review_notes = [
    ...new Set([
      ...(keeper.review_notes || []),
      ...(loser.review_notes || []),
      `[${RUN_ID}] absorbed duplicate ${loser.slug} (ratings/mechanism discarded, cited evidence carried)`]),
  ];

  keeper.provenance.enriched_by = [...new Set([...(keeper.provenance?.enriched_by || []), RUN_ID])];
}

function retargetInboundEdge(lossers, keeper) {
  let n = 0;
  const lossSet = new Set(lossers);
  for (const { file, data } of loadPathways()) {
    if (lossSet.has(data.slug)) continue;
    let dirty = false;
    for (const e of data.interactions || []) {
      if (lossSet.has(e.slug)) { e.slug = keeper; dirty = true; }
    }
    if (!dirty) continue;
    applyScores(data);
    if (validatePathway(data).length === 0) { writeJSON(file, data); n++; }
  }
  return n;
}

function main() {
  const dups = loadReviewDuplicates();
  const bySlug = new Map(loadPathways().map(({ data }) => [data.slug, data]));
  const plan = [];
  const touchedLossers = new Set();

  for (const d of dups) {
    const keeperSlug = d.keep && bySlug.has(d.keep) ? d.keep : pickKeeper([d.keep, ...d.slugs].filter(Boolean));
    if (!keeperSlug) { console.log(`  skip: none of [${(d.slugs || []).join(', ')}] exist`); continue; }
    // Compute the keeper FIRST and exclude it from the lossers: clusters without
    // an explicit `keep` would otherwise absorb the keeper into itself.
    const lossers = (d.slugs || []).filter((s) => s !== keeperSlug && !touchedLossers.has(s));
    for (const l of lossers) if (bySlug.has(l)) touchedLossers.add(l);

    plan.push({
      keeper: keeperSlug,
      lossers: lossers.filter((l) => bySlug.has(l)),
      reason: d.reason || '',
      merge_notes: d.merge_notes || '',
    });
  }

  console.log(`\n${plan.length} merge operation(s):\n`);
  for (const op of plan) {
    console.log(`  keep  ${op.keeper}`);
    for (const l of op.lossers) console.log(`    <-  ${l}`);
    if (op.reason) console.log(`      why: ${op.reason.slice(0, 110)}`);
  }

  if (!APPLY) { console.log('\ndry run only - rerun with --apply to execute'); return; }

  console.log('\napplying...');
  let edgesRetargeted = 0;
  for (const op of plan) {
    if (!op.lossers.length) continue;
    const kFile = path.join(DIRS.pathways, `${op.keeper}.json`);
    if (!fs.existsSync(kFile)) { console.log(`  ! keeper vanished: ${op.keeper}`); continue; }
    const keeper = JSON.parse(fs.readFileSync(kFile, 'utf8'));

    for (const loserSlug of op.lossers) {
      const lFile = path.join(DIRS.pathways, `${loserSlug}.json`);
      if (!fs.existsSync(lFile)) continue;
      const loser = JSON.parse(fs.readFileSync(lFile, 'utf8'));
      absorbIntoKeeper(keeper, loser);
      fs.rmSync(lFile);
      edgesRetargeted += retargetInboundEdge(op.lossers, op.keeper);
      console.log(`  merged ${loserSlug} -> ${op.keeper}`);
    }

    keeper.provenance.updated_at = nowISO();
    keeper.provenance.revision = (keeper.provenance.revision || 1) + 1;
    applyScores(keeper);
    const errs = validatePathway(keeper);
    if (errs.length) {
      console.log(`  ! keeper ${op.keeper} failed validation after merge: ${errs[0]}`);
      continue;
    }
    writeJSON(kFile, keeper);
  }

  saveCensus(buildCensus());

  // Persist the merge mapping: edges written after a merge reference the dead
  // twin's slug, and normalize's edge-resolution needs the loser->keeper map
  // to retarget them (census aliases alone lag behind until reabsorbed).
  const manifestPath = path.join(DIRS.runs, 'merged-slugs.json');
  const manifest = fs.existsSync(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath, 'utf8')) : {};
  for (const op of plan) for (const l of op.lossers) if (l !== op.keeper) manifest[l] = op.keeper;
  fs.mkdirSync(DIRS.runs, { recursive: true });
  fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2));

  console.log(`\nedges retargeted: ${edgesRetargeted}`);
  console.log('next: npm run verify && npm run brainmap && npm run report');
}

main();
