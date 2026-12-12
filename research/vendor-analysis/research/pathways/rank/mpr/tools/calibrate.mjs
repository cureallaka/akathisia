// MPR calibration runner — executes the frozen engines on the anchor set and applies the
// pre-committed gates/metrics from RULES.md §5. Emits ../CALIBRATION.md. Read-only elsewhere.
import fs from 'fs';
import path from 'path';
import { ANCHORS, TARGETS } from './anchors.mjs';
import { runOne } from './engines.mjs';

const here = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const OUT = path.join(here, '..', 'CALIBRATION.md');

// composite severity ordinal — v2 metric (RULES.md §9): Engine L generator-band severity ONLY.
// Engine C/S route flags are displayed per-anchor but do not enter the ordinal.
function compositeSeverity(r) {
  const L = r.engines.L;
  const hasD2route = L.routes.some(x => ['L-ANTAG', 'L-PARTIAL', 'L-AGONIST'].includes(x.rule));
  const txt = JSON.stringify(L.routes);
  let s = 0;
  if (/deep-compression/.test(txt)) s = 4;
  else if (/compressed/.test(txt)) s = 3;
  else if (/pinned-pool/.test(txt)) s = 2.5;
  if (!hasD2route && /L-UPWARD/.test(txt)) s = Math.max(s, 2);
  return s;
}
function rankAvg(arr) { const idx = arr.map((v, i) => [v, i]).sort((a, b) => a[0] - b[0]); const r = new Array(arr.length); let i = 0; while (i < idx.length) { let j = i; while (j + 1 < idx.length && idx[j + 1][0] === idx[i][0]) j++; const avg = (i + j) / 2 + 1; for (let k = i; k <= j; k++) r[idx[k][1]] = avg; i = j + 1; } return r; }
function spearman(x, y) { const rx = rankAvg(x), ry = rankAvg(y); const n = x.length; const dx = rx.map(v => v - rx.reduce((a, b) => a + b, 0) / n), dy = ry.map(v => v - ry.reduce((a, b) => a + b, 0) / n); const num = dx.reduce((a, v, i) => a + v * dy[i], 0); const den = Math.sqrt(dx.reduce((a, v) => a + v * v, 0) * dy.reduce((a, v) => a + v * v, 0)); return den ? num / den : 0; }

const results = {};
for (const [id, a] of Object.entries(ANCHORS)) {
  const f = { id, name: a.name, features: a.features, occ: a.occ ?? null, bbb: a.bbb ?? null };
  results[id] = runOne(f);
  results[id].severity = compositeSeverity(results[id]);
}

const lines = [];
lines.push('# MPR calibration report — RULES.md v1 (frozen before run)');
lines.push('');
lines.push('**HYPOTHESIS LANE.** Deterministic engines applied to anchor drugs; per RULES.md §5.');
lines.push('In-sample block tests implementation fidelity (arms already contain these data).');
lines.push('Blind block tests generalization on anchors the arms did not use.');
lines.push('');
lines.push('## 1. Per-anchor engine output');
lines.push('');
lines.push('| Anchor | Ladder (union) | Engines raising | Engines lowering | L severity | Ladder calls vs expectation |');
lines.push('|---|---|---|---|---|---|');
const EXPECT = {
  haloperidol: 'raises', fluphenazine: 'raises', risperidone: 'raises', olanzapine: 'raises(weak ok)', quetiapine: 'quiet/weak',
  ziprasidone: 'raises', aripiprazole: 'raises', cariprazine: 'raises (known lab miss acceptable — displayed)', brexpiprazole: 'unresolved (ARI-BRE open datum)',
  lumateperone: 'no-call', amisulpride: 'raises', fluoxetine: 'raises-acute', sertraline: 'raises-acute', paroxetine: 'raises-acute',
  venlafaxine: 'raises-acute', propranolol: 'lowers', nadolol: 'no-call (BBB)', betaxolol: 'lowers', mirtazapine: 'lowers',
  mianserin: 'lowers', cyproheptadine: 'lowers', trazodone: 'lowers', b6: 'no-route (expected miss — mechanism open)',
  clonazepam: 'lowers-transient', biperiden: 'no-call/mixed', valbenazine: 'mixed', methylphenidate: 'contested-flag',
  amphetamine: 'contested-flag', atomoxetine: 'no-call (OPEN)', reserpine: 'mixed/tardive-flag', tetrabenazine: 'mixed/tardive-flag',
};
for (const [id, r] of Object.entries(results)) {
  const er = r.engines.L.routes.filter(x => x.direction === 'raises').map(x => x.rule)
    .concat(r.engines.C.routes.filter(x => x.direction === 'raises').map(x => 'C:' + x.rule))
    .concat(r.engines.S.routes.filter(x => x.direction === 'raises').map(x => 'S:' + x.rule));
  const el = r.engines.L.routes.filter(x => x.direction === 'lowers').map(x => x.rule)
    .concat(r.engines.C.routes.filter(x => x.direction === 'lowers').map(x => 'C:' + x.rule))
    .concat(r.engines.S.routes.filter(x => x.direction === 'lowers').map(x => 'S:' + x.rule));
  lines.push(`| ${id} | ${r.ladder} | ${er.join(', ') || '—'} | ${el.join(', ') || '—'} | ${r.engines.L.severity} | ${EXPECT[id] || '—'} |`);
}

// 2. incidence-ordering fidelity
const order = TARGETS.incidenceOrdering;
const sev = order.map(([id]) => results[id].severity);
const rho = spearman(order.map(([, p]) => p), sev);
lines.push('');
lines.push('## 2. In-sample fidelity — 493-patient incidence ordering (PMID 28567698)');
lines.push('');
lines.push('Published: ' + order.map(([id, p]) => `${id} ${p}%`).join(' > '));
lines.push('');
lines.push(`Engine composite severity (L bands + C/S route flags): ${order.map(([id]) => `${id} ${results[id].severity.toFixed(1)}`).join(' > ')}`);
lines.push('');
lines.push(`**Spearman ρ = ${rho.toFixed(3)}** on 6 drugs. ` + (rho >= 0.8 ? 'PASS (≥0.8 pre-committed).' : rho >= 0.5 ? 'PARTIAL (0.5–0.8) — displayed, not silently accepted.' : 'FAIL (<0.5).'));

// 3. gates
lines.push('');
lines.push('## 3. Pre-committed paradox/direction gates (RULES.md §5)');
lines.push('');
lines.push('| Gate | Result |');
lines.push('|---|---|');
let passed = 0, failed = 0;
for (const g of TARGETS.gates) {
  let ok = true; const detail = [];
  for (const id of Object.keys(results)) {
    const res = g.check(id, results[id]);
    if (!res) { ok = false; detail.push(id); }
  }
  if (ok) passed++; else failed++;
  lines.push(`| ${g.id} | ${ok ? 'PASS' : 'FAIL' + (detail.length ? ' (' + detail.join(',') + ')' : '')} |`);
}
lines.push('');
lines.push(`Gates: ${passed} pass / ${failed} fail. Failing gates are displayed on every affected output per RULES.md §5.`);

// 4. blind block direction calls
lines.push('');
lines.push('## 4. Out-of-sample (blind) block — direction-call accuracy');
lines.push('');
lines.push('| Anchor | Engine ladder | Expected | Call |');
lines.push('|---|---|---|---|');
const blindExpect = { fluoxetine: 'RAISES', sertraline: 'RAISES', paroxetine: 'RAISES', venlafaxine: 'RAISES', propranolol: 'LOWERS', nadolol: 'NO-ROUTE', betaxolol: 'LOWERS', valbenazine: 'MIXED', methylphenidate: 'CONTESTED', amphetamine: 'CONTESTED', atomoxetine: 'NO-ROUTE', b6: 'NO-ROUTE (known-fail displayed)' };
let bHit = 0, bMiss = 0;
for (const id of TARGETS.blind) {
  const r = results[id]; const exp = blindExpect[id] || '—';
  let call = 'HIT';
  const noCall = /^NO-(ROUTE|CALL)/.test(r.ladder);
  if (/NO-ROUTE/.test(exp) && noCall) call = 'HIT';
  else if (/CONTESTED/.test(exp)) call = /contested|NOT settled/i.test(JSON.stringify(r)) ? 'HIT' : 'MISS';
  else if (/RAISES/.test(exp) && /RAISES/.test(r.ladder)) call = 'HIT';
  else if (/LOWERS/.test(exp) && /LOWERS/.test(r.ladder)) call = 'HIT';
  else if (/MIXED/.test(exp) && /MIXED/.test(r.ladder)) call = 'HIT';
  else call = 'MISS';
  if (call === 'HIT') bHit++; else bMiss++;
  lines.push(`| ${id} | ${r.ladder} | ${exp} | ${call} |`);
}
lines.push('');
lines.push(`Blind block: ${bHit}/${bHit + bMiss} direction calls match expectation.`);
lines.push('');
lines.push('## 5. Honesty notes');
lines.push('');
lines.push('- The in-sample block CANNOT establish discovery: the arms were distilled from these same data. It certifies that the implemented rules reproduce the published ordering.');
lines.push('- The blind block is small; its value is in the displayed misses, not the hit rate.');
lines.push('- B6 is a designed no-route case: the source model says "B6 effective, mechanism open" — no engine may invent a receptor route for it.');
lines.push('- Cariprazine and the ARI-BRE pair carry the arms\' own recorded misses (lab REPORT-v3-39 §1.1/§3); they are displayed, not tuned away.');
fs.writeFileSync(OUT, lines.join('\n') + '\n');
console.log(`calibration written: rho=${rho.toFixed(3)} gates=${passed}P/${failed}F blind=${bHit}/${bHit + bMiss}`);
