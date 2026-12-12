// Offline checks of the shared light/dark preference (UI-REVIEW-2026-10-17.md, pass 3). Reads the pages only.
// node --test pathways/tools/test-page-theme.mjs
// Every page (index.html and the twelve viewers it lists) carries the same marked block in its <head>. The block
// resolves the theme before first paint and defines vaSetTheme(), which every toggle calls to store the choice.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const START = '<!-- va-theme:start', END = '<!-- va-theme:end -->';
// storage access to a theme key, in every form the pages used before (comments naming the key are fine)
const KEYS = /(?:(?:get|set|remove)Item|store\.(?:get|set))\(\s*['"][a-z0-9]+-theme['"]|=\s*['"][a-z0-9]+-theme['"]/;

const index = read('index.html');
const pages = ['index.html', ...[...index.matchAll(/<a class="card" href="([^"]+)">/g)].map(m => m[1])];
const pageBlock = p => {
  const s = read(p), i = s.indexOf(START), j = s.indexOf(END, i);
  assert.ok(i >= 0 && j > i && s.indexOf(START, i + 1) < 0, `${p}: exactly one theme block`);
  return { s, block: s.slice(i, j + END.length), rest: s.slice(0, i) + s.slice(j + END.length), at: i };
};
const script = pageBlock('index.html').block.match(/<script>([^]*)<\/script>/)[1];

// runs the block as a page named `file` would, against a fake localStorage
function run(file, stored = {}, { throws = false } = {}) {
  const store = { ...stored }, el = { dataset: {} };
  const localStorage = {
    getItem: k => { if (throws) throw Error('blocked'); return k in store ? store[k] : null; },
    setItem: (k, v) => { if (throws) throw Error('blocked'); store[k] = String(v); },
  };
  const ctx = { location: { pathname: '/' + file }, localStorage, document: { documentElement: el } };
  ctx.window = ctx;
  vm.runInNewContext(script, ctx);
  return { theme: el.dataset.theme, set: ctx.vaSetTheme, store, el };
}

test('index.html and its twelve viewers each carry one identical theme block in the head, before the styles', () => {
  assert.equal(pages.length, 13);
  const first = pageBlock(pages[0]).block;
  for (const p of pages) {
    const { s, block, at } = pageBlock(p);
    assert.equal(block, first, `${p}: theme block differs from index.html`);
    assert.ok(at < s.indexOf('</head>') && at < s.indexOf('<style'), `${p}: block must run in the head before the page styles`);
  }
});

test('no page reads or writes a theme key of its own; every toggle stores through vaSetTheme', () => {
  for (const p of pages) {
    const { rest } = pageBlock(p);
    assert.doesNotMatch(rest, KEYS, `${p}: theme storage key outside the shared block`);
    assert.match(rest, /vaSetTheme\(/, `${p}: its toggle does not call vaSetTheme`);
  }
});

test('the earlier per-page keys the block falls back to belong to pages that exist', () => {
  const OLD = vm.runInNewContext('(' + script.match(/const OLD = (\{[^}]*\})/)[1] + ')');
  for (const [page, key] of Object.entries(OLD)) {
    assert.ok(pages.includes(page), page);
    assert.match(key, /^(pw|ak2|akr|mpr)-theme$/, page);
  }
});

test('dark unless chosen; the shared choice wins; an earlier per-page choice is kept until then', () => {
  assert.equal(run('vendor-map.html').theme, 'dark');
  assert.equal(run('', {}).theme, 'dark');                                    // "/" is index.html
  assert.equal(run('pathways.html', { 'va-theme': 'light' }).theme, 'light');
  assert.equal(run('akathisia-v2.html', { 'ak2-theme': 'light' }).theme, 'light');
  assert.equal(run('akathisia-v2.html', { 'ak2-theme': 'light', 'va-theme': 'dark' }).theme, 'dark');
  assert.equal(run('targets.html', { 'ak2-theme': 'light' }).theme, 'dark'); // another page's old key is not read
  assert.equal(run('akathisia-rank.html', { 'va-theme': 'blue', 'akr-theme': 'light' }).theme, 'light');
  assert.equal(run('dashboard.html', { 'va-theme': 'light' }, { throws: true }).theme, 'dark'); // storage blocked
});

test('vaSetTheme applies and stores one valid theme under the shared key only', () => {
  const r = run('sweeps.html', { 'pw-theme': 'light' });
  r.set('dark');
  assert.equal(r.el.dataset.theme, 'dark');
  assert.deepEqual(r.store, { 'pw-theme': 'light', 'va-theme': 'dark' });
  r.set('purple');
  assert.equal(r.el.dataset.theme, 'dark');
  assert.equal(r.store['va-theme'], 'dark');
  const blocked = run('index.html', {}, { throws: true });
  blocked.set('light');                                                       // still applies, never throws
  assert.equal(blocked.el.dataset.theme, 'light');
});
