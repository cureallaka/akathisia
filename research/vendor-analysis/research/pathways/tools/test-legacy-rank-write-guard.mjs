// Offline subprocess regressions: real legacy entry points must reject before writes/deletions/spawns.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { assertLegacyRankWritable } from './legacy-rank-write-guard.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const STATES = ['acute', 'tardive', 'withdrawal', 'chronic_persistent'];
const legacyData = () => ({ n: 1, rated: 1,
  states: Object.fromEntries(STATES.map(state => [state, { rows: [], nosig: [] }])) });
const assignment = data => 'window.AKATHISIA_RANK=' + JSON.stringify(data) + ';\n';
const entryPoints = [
  ['rank-akathisia.mjs', ['ratings-v2', 'rank/RUBRIC-v2.md']],
  ['rank-build2.mjs', []],
  ['rank-chunks.mjs', []],
  ['test-rank-build.mjs', ['fixture-baseline', '--rebuild']],
];
const hash = value => createHash('sha256').update(value).digest('hex');
function snapshot(root) {
  const files = {};
  function visit(dir) {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const filename = path.join(dir, entry.name);
      if (entry.isDirectory()) visit(filename);
      else files[path.relative(root, filename)] = hash(fs.readFileSync(filename));
    }
  }
  visit(root);
  return files;
}
function fixture(fn) {
  const tempRoot = fs.realpathSync(os.tmpdir());
  const root = fs.mkdtempSync(path.join(tempRoot, 'legacy-rank-guard-'));
  const put = (relative, content) => {
    const filename = path.join(root, relative);
    fs.mkdirSync(path.dirname(filename), { recursive: true });
    fs.writeFileSync(filename, content);
  };
  try {
    for (const name of [...entryPoints.map(([name]) => name), 'rank-evidence.mjs', 'legacy-rank-write-guard.mjs'])
      put('pathways/tools/' + name, fs.readFileSync(path.join(HERE, name)));
    const row = { id: 'fixture', name: 'Fixture', states: Object.fromEntries(
      STATES.map(state => [state, { status: 'not_studied', findings: [] }])) };
    put('akathisia-v2-data.js', 'window.AKATHISIA_V2=' + JSON.stringify({ generated: 'fixture', rows: [row] }) + ';\n');
    put('pathways/rank/graph-briefs.json', '{}');
    put('pathways/rank/tolerability-audit.json', '{"previous":"audit must survive rejection"}\n');
    put('pathways/rank/tolerability-validation.json', 'previous accepted validation\n');
    for (const dir of ['chunks', 'chunks-v2']) {
      put(`pathways/rank/${dir}/chunk-01.json`, JSON.stringify({ records: [{ id: 'fixture' }] }));
      put(`pathways/rank/${dir}/preserve.bin`, 'banked chunk directory sentinel\n');
    }
    put('pathways/rank/ratings-v2/ratings-01.json', JSON.stringify([{ id: 'fixture', st: {} }]));
    put('pathways/rank/anchor-types-v2.json', JSON.stringify({ version: 1, decisions: [],
      expectedKindCounts: {}, anchorCount: 0, inputSha256: hash('[]') }));
    // Patching builtins in the child catches even attempted transient mutations, not just final drift.
    put('write-probe.mjs', `import fs from 'node:fs';
import childProcess from 'node:child_process';
import { syncBuiltinESMExports } from 'node:module';
for (const name of ['mkdirSync', 'writeFileSync', 'appendFileSync', 'unlinkSync', 'rmSync', 'renameSync', 'copyFileSync', 'cpSync'])
  fs[name] = () => { throw Error('UNEXPECTED FILESYSTEM MUTATION: ' + name); };
childProcess.spawnSync = () => { throw Error('UNEXPECTED CHILD PROCESS'); };
syncBuiltinESMExports();\n`);
    return fn({ root, put });
  } finally {
    const resolved = fs.realpathSync(root);
    assert.equal(path.dirname(resolved), tempRoot, 'fixture cleanup stays within the intended temp directory');
    assert.ok(path.basename(resolved).startsWith('legacy-rank-guard-'));
    fs.rmSync(resolved, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 });
  }
}
function run(root, name, args, probe = false) {
  const result = spawnSync(process.execPath,
    [...(probe ? ['--import', pathToFileURL(path.join(root, 'write-probe.mjs')).href] : []), 'tools/' + name, ...args],
    { cwd: path.join(root, 'pathways'), encoding: 'utf8', windowsHide: true, timeout: 15000 });
  if (result.error) throw result.error;
  return result;
}

const blockedPayloads = [
  ['sealed v3', assignment({ version: 3, records: [] }), /canonical rank is v3/],
  ['large sealed v3', assignment({ version: 3, records: [{ text: 'x'.repeat(2 * 1024 * 1024) }] }), /canonical rank is v3/],
  ['future version', assignment({ version: 4 }), /canonical rank is v4/],
  ['broken JSON', 'window.AKATHISIA_RANK={"version":3;', /malformed or unrecognized/],
  ['unrecognized object', assignment({}), /malformed or unrecognized/],
  ['invalid version type', assignment({ ...legacyData(), version: '3' }), /malformed version/],
  ['wrong assignment', 'window.OTHER=' + JSON.stringify(legacyData()) + ';', /malformed or unrecognized/],
  ['executable payload', 'window.AKATHISIA_RANK=(()=>({version:2}))();', /malformed or unrecognized/],
  ['trailing executable text', assignment(legacyData()) + 'throw Error("must never execute");', /malformed or unrecognized/],
];
for (const [label, script, reason] of blockedPayloads) {
  test(`all legacy writers preserve every fixture byte and attempt no mutation for ${label}`, () => fixture(({ root, put }) => {
    put('akathisia-rank-data.js', script);
    const before = snapshot(root);
    for (const [name, args] of entryPoints) {
      const result = run(root, name, args, true);
      assert.notEqual(result.status, 0, name + ' must reject');
      assert.match(result.stderr, /refused:/, name);
      assert.match(result.stderr, reason, name);
      assert.doesNotMatch(result.stderr, /UNEXPECTED FILESYSTEM MUTATION|UNEXPECTED CHILD PROCESS/, name);
      assert.deepEqual(snapshot(root), before, name + ' must preserve canonical data, audits and both chunk directories');
    }
  }));
}

test('missing output and recognized historical v1/v2 payloads remain available to legacy projects', () => fixture(({ root, put }) => {
  assert.doesNotThrow(() => assertLegacyRankWritable(root));
  for (const version of [undefined, 1, 2]) {
    const data = legacyData();
    if (version !== undefined) data.version = version;
    put('akathisia-rank-data.js', '\uFEFF  ' + assignment(data));
    assert.doesNotThrow(() => assertLegacyRankWritable(root));
  }
}));

test('recognized legacy data allows the real builder to reach its write stage', () => fixture(({ root, put }) => {
  put('akathisia-rank-data.js', assignment(legacyData()));
  const before = snapshot(root);
  const result = run(root, 'rank-akathisia.mjs', ['ratings-v2', 'rank/RUBRIC-v2.md'], true);
  assert.notEqual(result.status, 0, 'the fixture probe deliberately stops the first output write');
  assert.match(result.stderr, /UNEXPECTED FILESYSTEM MUTATION: writeFileSync/);
  assert.doesNotMatch(result.stderr, /refused:/);
  assert.deepEqual(snapshot(root), before);
}));

for (const name of ['rank-build2.mjs', 'rank-chunks.mjs']) {
  test(`${name} can still generate chunks in an isolated legacy fixture`, () => fixture(({ root, put }) => {
    put('akathisia-rank-data.js', assignment(legacyData()));
    const result = run(root, name, []);
    assert.equal(result.status, 0, result.stderr);
    const dir = path.join(root, 'pathways/rank', name === 'rank-build2.mjs' ? 'chunks-v2' : 'chunks');
    const chunks = fs.readdirSync(dir).map(file => JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8')));
    assert.equal(chunks.flatMap(chunk => chunk.records).filter(row => row.id === 'fixture').length, 1);
  }));
}

test('legacy validation without --rebuild is not blocked by the write guard', () => fixture(({ root, put }) => {
  put('akathisia-rank-data.js', assignment({ version: 3, records: [] }));
  const before = snapshot(root);
  const result = run(root, 'test-rank-build.mjs', ['fixture-baseline'], true);
  assert.notEqual(result.status, 0, 'incomplete historical fixture must fail its normal input validation');
  assert.match(result.stderr, /ENOENT/);
  assert.doesNotMatch(result.stderr, /refused:|UNEXPECTED FILESYSTEM MUTATION|UNEXPECTED CHILD PROCESS/);
  assert.deepEqual(snapshot(root), before);
}));
