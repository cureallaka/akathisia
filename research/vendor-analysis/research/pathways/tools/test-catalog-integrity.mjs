// Offline checks of source-to-viewer integrity. Never rebuilds or modifies project artifacts.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';
import { CONCEPTS } from './condition-concepts.mjs';

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = path.dirname(PW);
const json = relative => JSON.parse(fs.readFileSync(path.join(ROOT, relative), 'utf8'));
const payload = (relative, prefix) => {
  const text = fs.readFileSync(path.join(ROOT, relative), 'utf8');
  assert.ok(text.startsWith(prefix));
  return JSON.parse(text.slice(prefix.length).replace(/;\s*$/, ''));
};
const A = payload('akathisia-v2-data.js', 'window.AKATHISIA_V2=');
const STATES = ['acute', 'tardive', 'withdrawal', 'chronic_persistent'];

test('evidence export covers exactly the raw v2 records with their source schemas', () => {
  const source = fs.readdirSync(path.join(PW, 'akathisia')).filter(f => f.endsWith('.json'))
    .map(f => ({ id: f.slice(0, -5), record: json(`pathways/akathisia/${f}`) }))
    .filter(({ record }) => String(record.akathisia_version).startsWith('2.'));
  assert.equal(A.n, A.rows.length);
  assert.equal(new Set(A.rows.map(r => r.id)).size, A.rows.length);
  assert.deepEqual(A.rows.map(r => r.id).sort(), source.map(r => r.id).sort());
  for (const { id, record } of source) {
    const row = A.rows.find(r => r.id === id);
    assert.equal(row.ver, record.akathisia_version, id);
    for (const state of STATES) {
      assert.equal(row.states[state].status, record.states[state].evidence_status, `${id}/${state}`);
      assert.deepEqual(row.states[state].findings.map(f => f.f), record.states[state].findings.map(f => f.finding), `${id}/${state}`);
    }
  }
});

test('all explicit absence flags survive export, including false and missing values', () => {
  let positive = 0, negative = 0, missing = 0;
  for (const row of A.rows) {
    const source = json(`pathways/akathisia/${row.id}.json`);
    for (const state of STATES) source.states[state].findings.forEach((finding, index) => {
      const exported = row.states[state].findings[index];
      assert.equal(exported.absence, finding.absence, `${row.id}/${state}/${index}`);
      if (finding.absence === true) positive++;
      else if (finding.absence === false) negative++;
      else { missing++; assert.equal(Object.hasOwn(exported, 'absence'), false); }
    });
  }
  assert.ok(positive > 0 && negative > 0 && missing > 0, 'exercise all three source shapes');
});

test('mood matcher rejects physiologic depression and preserves independent mood terms', () => {
  const mood = CONCEPTS.find(c => c.id === 'major_depression').re;
  for (const label of [
    'Radiation-induced immunodeficiency & hematopoietic depression',
    'Sickness behavior (fever, motor depression)', 'Bone-marrow depression',
    'Respiratory depression / coma', 'CNS  depression / sedation',
    'Central nervous system depression', 'Synaptic long-term depression (LTD)', 'Cortical spreading depression (suppressed)',
    'Biphasic locomotor effect (ICV stimulation vs IV depression)',
    'Depressed neuromuscular transmission / muscle relaxation',
  ]) assert.equal(mood.test(label), false, label);
  for (const label of ['Major depressive disorder', 'Depressed mood', 'Anhedonia', 'MDD',
    'Respiratory depression and major depression', 'Motor depression / anhedonia']) {
    assert.equal(mood.test(label), true, label);
  }
});

test('rebuilt condition roll-up removes the marrow/motor false association', () => {
  const rollup = json('pathways/data/condition-rollup.json');
  const depression = rollup.byConcept.major_depression.compounds;
  assert.equal(depression.some(r => r.id === 'thymal'), false);
  assert.equal(depression.some(r => r.id === 'agma'), true, 'keep an actual mood-labelled source');
});

test('rank remains the accepted subset of the evidence corpus', () => {
  const R = payload('akathisia-rank-data.js', 'window.AKATHISIA_RANK=');
  assert.equal(R.version, 3);
  assert.equal(R.records.length, 119);
  const byId = new Map(A.rows.map(r => [r.id, r]));
  for (const record of R.records) assert.equal(byId.get(record.id)?.ver, '2.1', record.id);
  assert.equal(A.rows.filter(r => !R.records.some(x => x.id === r.id)).length, 122);
});
