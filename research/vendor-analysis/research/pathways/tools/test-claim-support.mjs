// Offline checks of the claim-support run. Never rebuilds or modifies project artifacts.
// node --test pathways/tools/test-claim-support.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import { PW, ROOT, DEFAULT_RUN, LEVELS, buildPackets, packetsFile, makePairs, mergeRun, pagePayload } from './claim-support.mjs';

const RUN = path.join(PW, DEFAULT_RUN);
const json = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const batchFiles = fs.readdirSync(path.join(RUN, 'batches')).filter(f => f.endsWith('.json')).sort();
const batches = Object.fromEntries(batchFiles.map(f => [f.slice(0, -5), json(path.join(RUN, 'batches', f))]));
const rank = s => LEVELS.indexOf(s);
const norm = x => JSON.parse(JSON.stringify(x)); // what the banked JSON holds (undefined fields dropped)

test('packets are exactly the banked withdrawal / chronic-persistent claims with their audited citation kinds', () => {
  assert.deepEqual(json(path.join(RUN, 'packets.json')), norm(packetsFile(buildPackets())));
});

test('every judge input is the banked claim plus the cached abstract, nothing added or dropped', () => {
  const sections = [...new Set(Object.values(batches).flat().map(p => p.section))];
  const expected = makePairs(buildPackets({ withAbstract: true }), sections);
  const given = Object.values(batches).flat();
  assert.equal(new Set(given.map(p => p.pair)).size, given.length, 'a pair appears in two batches');
  const byId = new Map(expected.map(p => [p.pair, p]));
  for (const p of given) assert.deepEqual(p, norm(byId.get(p.pair)), p.pair);
  for (const s of sections) assert.equal(given.filter(p => p.section === s).length, expected.filter(p => p.section === s).length, s);
});

test('each seat output covers its batch exactly once with the fixed vocabulary; abstentions have no output', () => {
  const seatDir = path.join(RUN, 'seats');
  const abst = json(path.join(seatDir, 'ABSTENTIONS.json'));
  for (const a of abst) assert.ok(!fs.existsSync(path.join(seatDir, a.seat, a.batch + '.json')), `${a.seat}/${a.batch} has both output and abstention`);
  for (const b of Object.keys(batches)) {
    const seats = fs.readdirSync(seatDir, { withFileTypes: true }).filter(d => d.isDirectory() && fs.existsSync(path.join(seatDir, d.name, b + '.json')));
    assert.ok(seats.length || abst.some(a => a.batch === b), `batch ${b} has no seat`);
  }
  mergeRun(RUN); // throws on unknown/duplicate/missing pairs or out-of-vocabulary support levels
});

test('banked merge output and page payload are a deterministic re-merge of the seat files', () => {
  const { outJson, page } = mergeRun(RUN);
  assert.deepEqual(json(path.join(RUN, 'claim-support.json')), norm(outJson));
  assert.equal(fs.readFileSync(path.join(ROOT, 'claim-support-data.js'), 'utf8'), pagePayload(page));
});

test('readings are conservative: a pair takes the lower seat, a claim its best-supported paper', () => {
  const { outJson } = mergeRun(RUN);
  for (const c of outJson.claims) {
    const judged = c.cites.filter(x => x.level);
    for (const x of judged) {
      const lv = Object.values(x.seats).filter(v => v && typeof v === 'object').map(v => v.support);
      assert.equal(x.level, lv.reduce((a, b) => (rank(b) < rank(a) ? b : a)), c.pid);
      assert.equal(x.single, lv.length === 1, c.pid);
    }
    assert.equal(c.level, judged.length ? judged.reduce((a, x) => (rank(x.level) > rank(a.level) ? x : a)).level : null, c.pid);
    if (c.state_unshown) assert.ok(judged.every(x => x.flags_all.includes('state')), c.pid);
  }
});

test('the page shows only sections that were sent to seats, and labels every abstention', () => {
  const text = fs.readFileSync(path.join(ROOT, 'claim-support-data.js'), 'utf8');
  const page = JSON.parse(text.slice(text.indexOf('=') + 1).replace(/;\s*$/, ''));
  for (const c of page.claims) assert.ok(page.batched_sections.includes(c.section), c.pid);
  const abst = page.summary.abstentions;
  for (const c of page.claims) for (const x of c.cites) if (x.seats) for (const [s, v] of Object.entries(x.seats))
    assert.equal(v === 'abstained', abst.some(a => a.seat === s && a.batch === x.batch), `${c.pid} ${s}`);
});
