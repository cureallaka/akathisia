// Offline checks of the shared "Pages ▾" menu (UI-REVIEW-2026-10-17.md, pass 2). Reads the pages only.
// node --test pathways/tools/test-page-nav.mjs
// Each viewer carries the same menu as two marked blocks (CSS in its <style>, markup + script in its
// header). This keeps the copies byte-identical and keeps the menu in step with index.html, so a page that
// is added, renamed or re-statused on the Start page fails here until every menu is updated with it.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const between = (s, a, b) => { const i = s.indexOf(a), j = s.indexOf(b, i); return i < 0 || j < 0 || s.indexOf(a, i + 1) >= 0 ? null : s.slice(i, j + b.length); };
const text = s => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();

// the Start page's cards: href, name and status chip class (s-cur, s-part, s-hyp, s-sup, s-arch)
const index = read('index.html');
const cards = [...index.matchAll(/<a class="card" href="([^"]+)">\s*<div class="top"><span class="nm">([^<]+)<\/span><span class="chip (s-[a-z]+)">/g)]
  .map(([, href, name, chip]) => ({ href, name: text(name), chip }));
const pages = cards.map(c => c.href);
const blocks = Object.fromEntries(pages.map(p => {
  const s = read(p);
  return [p, { s, css: between(s, '/* va-pages:start', '/* va-pages:end */'), html: between(s, '<!-- va-pages:start', '<!-- va-pages:end -->') }];
}));

test('the Start page lists the twelve viewers the menu mirrors', () => {
  assert.equal(cards.length, 12);
  for (const p of pages) assert.ok(fs.existsSync(path.join(ROOT, p)), p);
});

test('every viewer carries exactly one menu block, byte-identical to the others', () => {
  const [first] = pages;
  for (const p of pages) {
    assert.ok(blocks[p].css, `${p}: one CSS block`);
    assert.ok(blocks[p].html, `${p}: one markup block`);
    assert.equal(blocks[p].css, blocks[first].css, `${p}: CSS block differs from ${first}`);
    assert.equal(blocks[p].html, blocks[first].html, `${p}: markup block differs from ${first}`);
    assert.ok(blocks[p].s.indexOf(blocks[p].css) < blocks[p].s.indexOf('</head>'), `${p}: CSS sits in the head`);
    const header = between(blocks[p].s, '<header', '</header>');
    assert.ok(header && header.includes(blocks[p].html), `${p}: the menu sits in the page header`);
  }
});

test('the menu lists the Start page and then every card, in order, with its name and status', () => {
  const html = blocks[pages[0]].html;
  const links = [...html.matchAll(/<a href="([^"]+)">(.*?)<\/a>/g)].map(([, href, inner]) => {
    const chip = inner.match(/<span class="pg-c pg-([a-z]+)">([^<]+)<\/span>/);
    return { href, name: text(inner.replace(/<span class="pg-c[^]*?<\/span>/, '')), chip: chip ? 's-' + chip[1] : 's-cur', label: chip ? chip[2] : null };
  });
  assert.deepEqual(links[0], { href: 'index.html', name: 'Start page', chip: 's-cur', label: null });
  assert.deepEqual(links.slice(1).map(({ href, name, chip }) => ({ href, name, chip })), cards);
  // chip words are the Start page's legend words for the same classes
  for (const l of links.filter(l => l.label)) assert.ok(new RegExp(`<span class="chip ${l.chip}">${l.label}</span>`).test(index), l.href);
});

test('headers no longer nest a button inside a link', () => {
  for (const p of pages) assert.doesNotMatch(between(blocks[p].s, '<header', '</header>'), /<a [^>]*>\s*<button/, p);
});
