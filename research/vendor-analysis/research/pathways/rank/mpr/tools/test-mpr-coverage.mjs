// Offline fixtures and banked-data checks. Does not invoke the model engines or read comparator reports.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { summarizeV3Coverage } from './build-mpr-data.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../..');
const states = ['acute', 'tardive', 'withdrawal', 'chronic_persistent', 'unspecified'];
const axes = ['benefit', 'harm', 'tolerability'];
const empty = () => ({ benefit: 0, harm: 0, tolerability: 0, drivers: { benefit: [], harm: [], tolerability: [] } });
const fixture = () => ({ version: 3, records: [{ id: 'fixture', views: Object.fromEntries(states.map(state => [state,
  Object.fromEntries(['human', 'animal', 'all'].map(domain => [domain, { direct: empty(), all: empty() }]))
])) }] });
function add(rank, { id, domain = 'human', axis = 'benefit', state = 'acute', provenance = 'direct' }) {
  const driver = { id, domain };
  for (const d of [domain, 'all']) for (const mode of provenance === 'direct' ? ['direct', 'all'] : ['all']) {
    const view = rank.records[0].views[state][d][mode];
    view.drivers[axis].push(driver);
    view[axis]++;
  }
}
const readPayload = file => { const raw = fs.readFileSync(path.join(root, file), 'utf8'); return JSON.parse(raw.slice(raw.indexOf('{')).replace(/;\s*$/, '')); };
const bankedRank = readPayload('akathisia-rank-data.js');
const built = readPayload('akathisia-mpr-data.js');
const page = fs.readFileSync(path.join(root, 'akathisia-mpr.html'), 'utf8');
test('source text is escaped before being inserted into the MPR page', () => {
  const line = page.split(/\r?\n/).find(line => line.startsWith('const esc ='));
  const escape = new Function(line + '\nreturn esc;')();
  assert.equal(escape('&<>"\''), '&amp;&lt;&gt;&quot;&#39;');
});
const rendererSource = page.slice(page.indexOf('const COVERAGE_AXES'), page.indexOf('function rows()'));
const coverageRenderer = (data = built) => new Function('R', 'esc', rendererSource + '\nreturn coverageHTML;')(data,
  value => String(value ?? '').replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[char])));

test('one human direct cluster survives four nested filter representations as one unit', () => {
  const rank = fixture();
  add(rank, { id: 'study-1', axis: 'tolerability', state: 'unspecified' });
  const summary = summarizeV3Coverage(rank);
  assert.equal(summary.counts.fixture, 1);
  assert.deepEqual(summary.details.fixture.axes, { benefit: 0, harm: 0, tolerability: 1 });
  assert.deepEqual(summary.details.fixture.groups, [{ axis: 'tolerability', domain: 'human', provenance: 'direct', n: 1, timings: { unspecified: 1 } }]);
});

test('human borrowed and animal direct clusters retain their distinct population/provenance', () => {
  const rank = fixture();
  add(rank, { id: 'class-study', provenance: 'borrowed' });
  add(rank, { id: 'animal-study', domain: 'animal', axis: 'harm' });
  const summary = summarizeV3Coverage(rank);
  assert.equal(summary.counts.fixture, 2);
  assert.deepEqual(summary.details.fixture.groups.map(g => [g.axis, g.domain, g.provenance, g.n]), [
    ['benefit', 'human', 'borrowed', 1], ['harm', 'animal', 'direct', 1]
  ]);
});

test('the same stable ID repeated across timing views is counted once with both traces', () => {
  const rank = fixture();
  add(rank, { id: 'same-cluster', state: 'acute' });
  add(rank, { id: 'same-cluster', state: 'chronic_persistent' });
  const summary = summarizeV3Coverage(rank);
  assert.equal(summary.counts.fixture, 1);
  assert.deepEqual(summary.details.fixture.groups[0].timings, { acute: 1, chronic_persistent: 1 });
});

test('invalid or missing rank data cannot become a zero-evidence summary', () => {
  assert.throws(() => summarizeV3Coverage(null), /unavailable/);
  const rank = fixture();
  delete rank.records[0].views.unspecified.all.all;
  assert.throws(() => summarizeV3Coverage(rank), /Missing/);
});

test('banked examples expose previous double/quadruple counting without changing score inputs', () => {
  const summary = summarizeV3Coverage(bankedRank);
  assert.equal(Object.keys(summary.counts).length, 119);
  assert.equal(summary.counts.ss31, 3); // Previously 12 from four copies of three clusters.
  assert.equal(summary.counts.tirz, 1); // Previously 2 from human/all views of one class null.
  assert.equal(summary.counts['5ht1a'], 5); // Previously 10.
  assert.equal(summary.details.kw6356.groups[0].domain, 'animal');
  assert.equal(summary.details.kw6356.groups[0].provenance, 'borrowed');
  assert.deepEqual(built.v3Coverage, summary.counts);
  assert.deepEqual(built.v3CoverageDetails, summary.details);
});

test('every rendered nonzero timing link resolves to the record and a positive real view', () => {
  const render = coverageRenderer();
  for (const record of bankedRank.records) {
    const html = render(record.id);
    for (const match of html.matchAll(/href="([^"]+)"/g)) {
      const url = new URL(match[1].replace(/&amp;/g, '&'), 'http://localhost/');
      assert.equal(url.searchParams.get('record'), record.id);
      const [state, domain, mode, axis] = url.hash.slice(1).split('.');
      assert.ok(record.views[state][domain][mode][axis] > 0, `${record.id}: ${url.hash}`);
    }
  }
  assert.match(render('ss31'), /record=ss31#unspecified\.human\.direct\.tolerability/);
  assert.match(render('tirz'), /record=tirz#unspecified\.human\.all\.tolerability/);
  assert.match(render('kw6356'), /record=kw6356#acute\.animal\.all\.benefit/);
});

test('the UI distinguishes an absent review and unavailable data from reviewed zero coverage', () => {
  const render = coverageRenderer();
  assert.match(render('not-reviewed'), /Outside the historical v3 review; not assessed/);
  const zero = Object.keys(built.v3Coverage).find(id => built.v3Coverage[id] === 0);
  assert.ok(zero);
  assert.match(render(zero), /0 eligible clusters across v3 views; unknown/);
  const unavailable = coverageRenderer({ v3CoverageStatus: { available: false } });
  assert.match(unavailable('ss31'), /unavailable; not a zero-evidence result/);
});
