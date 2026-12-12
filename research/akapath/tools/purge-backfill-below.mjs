#!/usr/bin/env node
// Reject still-unreviewed backfill candidates below a cosine floor.
//
//   node tools/purge-backfill-below.mjs --below 0.64            dry-run
//   node tools/purge-backfill-below.mjs --below 0.64 --apply    write
//
// Maintainer decision 2026-09-24, from akagrid's threshold curve
// (jobs/lit_index/threshold_curve.py over 185 model-reviewed candidates): the
// 0.60-0.64 stratum had 0/25 supported. Touches only citations still in state
// 'backfilled' with a numeric verification.cosine below the floor, and records
// adjudicated_by 'rule:cosine-below-<floor>' + adjudication
// 'BELOW_COSINE_THRESHOLD', so a rule rejection is never mistaken for a reviewed
// one. Reviewed (verified/rejected) citations are never touched. Rescore after.
import { loadPathways, writeJSON, argFlag } from './lib/core.mjs';
import { validatePathway } from './lib/validate.mjs';

const floor = Number(argFlag('below', NaN));
const APPLY = argFlag('apply', false) === true;
if (!(floor > 0 && floor < 1)) {
  console.error('usage: node tools/purge-backfill-below.mjs --below <cosine in (0,1)> [--apply]');
  process.exit(1);
}

const stamp = { adjudicated_by: `rule:cosine-below-${floor}`, adjudicated_at: new Date().toISOString().slice(0, 10), adjudication: 'BELOW_COSINE_THRESHOLD' };
let hits = 0;
let kept = 0;
let touched = 0;
const bad = [];
for (const item of loadPathways()) {
  let dirty = false;
  for (const e of item.data.evidence || []) {
    for (const c of e.citations || []) {
      const v = c.verification;
      if (v?.state !== 'backfilled' || typeof v.cosine !== 'number') continue;
      if (v.cosine < floor) {
        hits++;
        if (APPLY) { c.verification = { ...v, state: 'rejected', ...stamp }; dirty = true; }
      } else kept++;
    }
  }
  if (!dirty) continue;
  const errs = validatePathway(item.data);
  if (errs.length) { bad.push(`${item.data.slug}: ${errs[0]}`); continue; }
  writeJSON(item.file, item.data);
  touched++;
}
console.log(`purge-backfill-below ${APPLY ? '--apply' : '(dry-run)'} floor ${floor}: ${hits} backfilled candidate(s) below, ${kept} at or above left for review`);
if (bad.length) { console.log(`  ! ${bad.length} record(s) failed validation and were NOT written:`); bad.slice(0, 10).forEach((b) => console.log(`    ${b}`)); process.exitCode = 1; }
if (APPLY) console.log(`wrote ${touched} record(s). Now run: npm run score && npm run report && npm run brainmap`);
else console.log('dry run only - rerun with --apply to write');
