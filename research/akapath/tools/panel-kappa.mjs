#!/usr/bin/env node
// T5 (handoff 2026-09-25): agreement of one panel seat against the 2026-09-23
// Claude panel's 390 decisions - Cohen's kappa with a bootstrap 95% CI and the
// full 4x4 confusion table.
//
//   node tools/panel-kappa.mjs [--decisions <file>] [--boot 2000]
//
// Reads the seat's decisions and the hidden key (which holds the prior choice),
// intersects on id, and reports only over items the seat actually judged. Items
// the seat did not reach are counted and reported as pending, never imputed.
//
// The seat here is Claude Opus 5 and the reference panel was Claude, so this
// number is WITHIN-FAMILY reproducibility, not cross-family agreement. The
// registration says so; this tool repeats it in its output so a number lifted
// out of context carries the caveat with it.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, readJSON, writeJSON, argFlag } from './lib/core.mjs';

const D = path.join(DIRS.runs, 'adjudication-panel-2026-09-25');
const DEC = String(argFlag('decisions', path.join(D, 'decisions-opus-seat-calibration.json')));
const KEY = path.join(D, 'calibration-390-key.json');
const OUT = path.join(D, 'calibration-vs-390.json');
const BOOT = Number(argFlag('boot', 2000));
const CHOICES = ['SUPPORTS', 'ON_TOPIC_NOT_SUPPORTING', 'OFF_TOPIC', 'UNSURE'];

const seat = readJSON(DEC);
const key = readJSON(KEY);
const prior = new Map(key.items.map((k) => [k.id, k.prior_choice]));
const pairs = [];
for (const it of seat.items || []) {
  const p = prior.get(it.id);
  if (!p || !it.choice) continue;
  pairs.push([p, it.choice]);
}
if (!pairs.length) { console.error('no overlapping judged items'); process.exit(1); }

function kappa(rows) {
  const n = rows.length;
  const idx = (c) => CHOICES.indexOf(c);
  const m = CHOICES.map(() => CHOICES.map(() => 0));
  for (const [a, b] of rows) { const i = idx(a), j = idx(b); if (i >= 0 && j >= 0) m[i][j]++; }
  let agree = 0;
  for (let i = 0; i < CHOICES.length; i++) agree += m[i][i];
  const po = agree / n;
  const rowSum = m.map((r) => r.reduce((s, v) => s + v, 0));
  const colSum = CHOICES.map((_, j) => m.reduce((s, r) => s + r[j], 0));
  const pe = CHOICES.reduce((s, _, i) => s + (rowSum[i] / n) * (colSum[i] / n), 0);
  return { k: pe === 1 ? 1 : (po - pe) / (1 - pe), po, pe, matrix: m, n };
}

const point = kappa(pairs);
// bootstrap CI (deterministic seed so a rerun reproduces the interval)
let seed = 20260925;
const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const boots = [];
for (let b = 0; b < BOOT; b++) {
  const sample = Array.from({ length: pairs.length }, () => pairs[Math.floor(rnd() * pairs.length)]);
  const kb = kappa(sample).k;
  if (Number.isFinite(kb)) boots.push(kb);
}
boots.sort((a, b) => a - b);
const ci = [boots[Math.floor(0.025 * boots.length)], boots[Math.ceil(0.975 * boots.length) - 1]];

// "apply-equivalent" agreement: ON_TOPIC_NOT_SUPPORTING and OFF_TOPIC both mark
// a citation rejected, so they are the same action. The 2026-09-23 panel's own
// arbiter treated its disagreements this way.
const collapse = (c) => (c === 'OFF_TOPIC' ? 'ON_TOPIC_NOT_SUPPORTING' : c);
const collapsed = kappa(pairs.map(([a, b]) => [collapse(a), collapse(b)]));

const out = {
  schema: 'akapath-panel-calibration/1',
  seat: seat.annotator,
  reference: 'model:claude-consensus panels, runs/adjudication-kit-2026-09-23/model-review/threshold-extension/decisions-all-390.json',
  caveat: 'WITHIN-FAMILY reproducibility, not cross-family agreement: the seat and the reference panel are both Claude. This number does not satisfy the maintainer ruling that at least two model families judge the same rows.',
  judged: pairs.length,
  in_batch: key.items.length,
  pending: key.items.length - pairs.length,
  raw_agreement: Number(point.po.toFixed(4)),
  cohens_kappa: Number(point.k.toFixed(4)),
  kappa_ci95_bootstrap: ci.map((x) => Number(x.toFixed(4))),
  bootstrap_resamples: BOOT,
  apply_equivalent: {
    note: 'ON_TOPIC_NOT_SUPPORTING and OFF_TOPIC produce the same corpus write (reject), so this collapses them',
    raw_agreement: Number(collapsed.po.toFixed(4)),
    cohens_kappa: Number(collapsed.k.toFixed(4)),
  },
  choices: CHOICES,
  confusion_rows_prior_cols_seat: point.matrix,
};
writeJSON(OUT, out);
console.log(`seat ${out.seat}: judged ${out.judged}/${out.in_batch} (pending ${out.pending})`);
console.log(`raw agreement ${out.raw_agreement}, Cohen's kappa ${out.cohens_kappa} (bootstrap 95% CI ${ci[0].toFixed(3)}-${ci[1].toFixed(3)})`);
console.log(`apply-equivalent (reject classes collapsed): raw ${out.apply_equivalent.raw_agreement}, kappa ${out.apply_equivalent.cohens_kappa}`);
console.log(`confusion (rows = 2026-09-23 panel, cols = seat), order ${CHOICES.join(' / ')}:`);
for (let i = 0; i < CHOICES.length; i++) console.log(`  ${CHOICES[i].padEnd(24)} ${point.matrix[i].map((v) => String(v).padStart(4)).join('')}`);
console.log(`\n${out.caveat}`);
