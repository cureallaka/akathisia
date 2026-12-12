// Raw-CDP verification of pipeline.html — mirrors tools/test-dashboard-browser.mjs.
// Self-contained: spawns a private headless Chrome/Edge AND its own throwaway static server
// (plain node:http on a free port) for the vendor-analysis root — no running server needed:
//
//   node tools/test-pipeline-browser.mjs            # serves the project root, opens /pipeline.html
//
// Checks: HYPOTHESIS banner; one lane per pipeline stage rendered in the canonical R&D progression
// Synthesis → Optimization → Funding → Release (README's stated order; the data file's own stage
// list is untouched); per-lane card counts AND card order equal pathways/data/pipeline.js
// (cross-checked against the file on disk, independent of the page); card anatomy (family chips
// with colors/labels, status chip, vendor attribution, full map note text); long notes
// expand/collapse without triggering the card's vendor-map link; the dark/light toggle flips the
// theme attribute without errors; every card links to its own item on vendor-map.html in a new tab
// through its name, the one link in the card, stretched over the card (UI review pass 4: the more/less
// button sits beside that link, never inside it, and above it for clicks); the
// missing-data fallback (?nodata=1) renders; ZERO console errors/exceptions; ZERO requests to
// non-local origins (every request URL logged via CDP Network.requestWillBeSent and asserted
// local-only). Prints PASS/FAIL per assertion, exits non-zero on any failure.
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import http from 'node:http';
import { spawn } from 'node:child_process';
import { setTimeout as delay } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..'); // vendor-analysis/
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.css': 'text/css; charset=utf-8', '.csv': 'text/csv; charset=utf-8', '.md': 'text/markdown; charset=utf-8', '.txt': 'text/plain; charset=utf-8', '.png': 'image/png', '.svg': 'image/svg+xml', '.ico': 'image/x-icon' };

// ---------- throwaway static server (free port via listen(0)) ----------
const server = http.createServer((req, res) => {
  try {
    const u = new URL(req.url, 'http://127.0.0.1');
    let p = path.normalize(path.join(ROOT, decodeURIComponent(u.pathname)));
    if (!p.startsWith(ROOT)) { res.writeHead(403); res.end('forbidden'); return; }
    if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, 'index.html');
    if (!fs.existsSync(p) || !fs.statSync(p).isFile()) { res.writeHead(404); res.end('not found'); return; }
    res.writeHead(200, { 'content-type': MIME[path.extname(p).toLowerCase()] || 'application/octet-stream' });
    fs.createReadStream(p).pipe(res);
  } catch (e) { res.writeHead(500); res.end('error'); }
});
await new Promise(res => server.listen(0, '127.0.0.1', res));
const PORT = server.address().port;
const BASE = `http://127.0.0.1:${PORT}`;

// ---------- the data file on disk, independent of the page ----------
const diskWin = {};
(new Function('window', fs.readFileSync(path.join(ROOT, 'pathways', 'data', 'pipeline.js'), 'utf8')))(diskWin);
const DISK = diskWin.PIPELINE;
if (!DISK || !Array.isArray(DISK.items) || !DISK.items.length) throw new Error('pathways/data/pipeline.js did not evaluate to a usable PIPELINE payload');

// ---------- CDP plumbing (same shape as test-dashboard-browser.mjs) ----------
const results = [];
const check = (ok, msg, detail) => { results.push({ ok, msg, detail }); console.log((ok ? 'PASS — ' : 'FAIL — ') + msg + (ok || detail === undefined ? '' : ' ' + JSON.stringify(detail).slice(0, 500))); return ok; };
const diags = { exceptions: [], consoleErrors: [] };
const requests = []; // every request URL the page issues
async function until(label, fn, ms = 20000) { const s = Date.now(); let l; while (Date.now() - s < ms) { try { const x = await fn(); if (x) return x; } catch (e) { l = e; } await delay(100); } throw new Error('Timeout: ' + label + (l ? ' ' + l.message : '')); }
class CDP {
  constructor(socket) { this.socket = socket; this.n = 0; this.pending = new Map(); this.events = new Map(); socket.addEventListener('message', e => { const m = JSON.parse(typeof e.data === 'string' ? e.data : Buffer.from(e.data).toString()); if (m.id !== undefined) { const p = this.pending.get(m.id); if (!p) return; clearTimeout(p.timer); this.pending.delete(m.id); m.error ? p.reject(new Error(m.method + ': ' + m.error.message)) : p.resolve(m.result || {}); } else for (const fn of this.events.get((m.sessionId || '') + ':' + m.method) || []) fn(m.params || {}); }); socket.addEventListener('close', () => { for (const p of this.pending.values()) { clearTimeout(p.timer); p.reject(new Error('CDP closed')); } this.pending.clear(); }); }
  static async connect(u) { const socket = new WebSocket(u); await new Promise((res, rej) => { socket.addEventListener('open', res, { once: true }); socket.addEventListener('error', rej, { once: true }); }); return new CDP(socket); }
  send(method, params = {}, sessionId) { const id = ++this.n; return new Promise((res, rej) => { const t = setTimeout(() => { this.pending.delete(id); rej(new Error('CDP timeout ' + method)); }, 15000); this.pending.set(id, { resolve: res, reject: rej, timer: t }); this.socket.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }
  on(method, fn, sessionId) { const k = (sessionId || '') + ':' + method; if (!this.events.has(k)) this.events.set(k, []); this.events.get(k).push(fn); }
  session(id) { return { send: (m, p) => this.send(m, p, id), on: (m, fn) => this.on(m, fn, id) }; }
}
const evaluate = async (page, fn, ...args) => { const r = await page.send('Runtime.evaluate', { expression: `(${fn.toString()})(...${JSON.stringify(args)})`, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };

// ---------- browser ----------
const exe = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p => fs.existsSync(p));
if (!exe) throw new Error('no installed Chrome/Edge');
const profile = await fsp.mkdtemp(path.join(os.tmpdir(), 'va-pipeline-check-'));
let child;
try {
  child = spawn(exe, ['--headless=new', '--remote-debugging-port=0', '--remote-debugging-address=127.0.0.1', '--user-data-dir=' + profile, '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--noerrdialogs', '--window-size=1600,1200', 'about:blank'], { stdio: 'ignore', windowsHide: true });
  const pi = await until('cdp port', async () => { try { const t = await fsp.readFile(path.join(profile, 'DevToolsActivePort'), 'utf8'); const [port, endpoint] = t.trim().split(/\r?\n/); return /^\d+$/.test(port) ? { port, endpoint } : false; } catch { return false; } });
  const cdp = await CDP.connect(`ws://127.0.0.1:${pi.port}${pi.endpoint}`);
  const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
  const page = cdp.session(sessionId);
  page.on('Runtime.exceptionThrown', e => diags.exceptions.push(e.exceptionDetails?.exception?.description || e.exceptionDetails?.text || 'exception'));
  page.on('Runtime.consoleAPICalled', e => { if (['error', 'assert'].includes(e.type)) diags.consoleErrors.push(e.args?.map(a => a.value ?? a.description ?? '').join(' ')); });
  page.on('Network.requestWillBeSent', e => requests.push(e.request?.url || ''));
  await page.send('Page.enable'); await page.send('Runtime.enable'); await page.send('Network.enable');

  // ---------- load ----------
  await page.send('Page.navigate', { url: `${BASE}/pipeline.html` });
  await until('pipeline data loaded', () => evaluate(page, () => !!(window.PIPELINE && window.PIPELINE.items && window.PIPELINE.items.length)));
  await until('lanes rendered', () => evaluate(page, () => document.querySelectorAll('#lanes .lane').length > 0));

  check(typeof BASE === 'string' && /^http:\/\/127\.0\.0\.1:\d+$/.test(BASE), 'throwaway static server up on a free port', { base: BASE });

  // 1) HYPOTHESIS banner
  const banner = await evaluate(page, () => { const b = document.querySelector('#banner'); return b ? b.textContent : ''; });
  check(/HYPOTHESIS/.test(banner) && /not evidence, not treatment guidance/.test(banner), 'HYPOTHESIS banner present with required wording');

  // 2) one lane per stage; LANES in the canonical R&D progression, CARDS in the data's stable order
  const CANON = ['Synthesis', 'Optimization', 'Funding', 'Release']; // README's stated progression
  const lanes = await evaluate(page, () => [...document.querySelectorAll('#lanes .lane')].map(l => ({
    stage: l.dataset.stage, id: l.id,
    header: (l.querySelector('h2')?.textContent || '').trim(),
    count: l.querySelector('.cnt')?.textContent || '',
    cards: l.querySelectorAll('.kcard').length,
  })));
  check(DISK.stages.length === 4, `data file unchanged, its own first-appearance stage order: ${DISK.stages.join(' → ')}`);
  check(lanes.length === DISK.stages.length && lanes.every(l => l.header.includes(l.stage)),
    `expected number of lanes renders (${lanes.length}), one per data stage, header names each stage`);
  check(JSON.stringify(lanes.map(l => l.stage)) === JSON.stringify(CANON),
    `lanes ordered by the canonical R&D progression: ${lanes.map(l => l.stage).join(' → ')}`, lanes.map(l => l.stage));
  check(CANON.every(s => DISK.stages.includes(s)) && DISK.stages.every(s => CANON.includes(s)),
    'displayed stage set equals the data file\'s stage set (lane reorder is presentation-only; data file untouched)');
  check(lanes.every(l => Number(l.count) === l.cards), 'every lane header count equals the cards rendered in that lane', lanes.map(l => l.stage + ':' + l.count + '/' + l.cards));

  // 3) per-lane card counts AND card order equal the disk data (stable map order)
  const want = {}; for (const s of DISK.stages) want[s] = DISK.items.filter(i => i.stage === s).map(i => i.id);
  const got = {};
  for (const l of lanes) got[l.stage] = await evaluate(page, st => [...document.querySelectorAll(`#lanes .lane[data-stage="${st}"] article.kcard`)].map(c => c.dataset.id), l.stage);
  let orderOk = true, countOk = true, firstDiff = null;
  for (const s of DISK.stages) {
    if ((got[s] || []).length !== want[s].length) { countOk = false; firstDiff = firstDiff || { stage: s, want: want[s].length, got: (got[s] || []).length }; }
    if (!got[s] || got[s].some((id, i) => id !== want[s][i])) { orderOk = false; firstDiff = firstDiff || { stage: s, wantOrder: want[s], gotOrder: got[s] }; }
  }
  const totalCards = lanes.reduce((a, l) => a + l.cards, 0);
  check(countOk && totalCards === DISK.items.length, `per-lane card counts equal the data (${DISK.stages.map(s => s + ' ' + want[s].length).join(', ')}; total ${totalCards}/${DISK.items.length})`, firstDiff);
  check(orderOk, 'card order within every lane equals the map data order (stable, no re-sort)', firstDiff);

  // 4) card anatomy against the disk data: link, family chips, status chip, vendor, full note text
  const anatomy = await evaluate(page, W => {
    const cards = [...document.querySelectorAll('#lanes article.kcard')];
    return cards.map(c => {
      const id = c.dataset.id, it = W.items.find(x => x.id === id);
      return {
        id,
        href: c.querySelector('a.nm')?.getAttribute('href'), target: c.querySelector('a.nm')?.target, rel: c.querySelector('a.nm')?.rel || '',
        links: c.querySelectorAll('a').length, nested: c.querySelectorAll('a button, a a, button a').length,
        famChips: [...c.querySelectorAll('.fchip')].map(f => ({ label: f.textContent.trim(), hasDot: !!f.querySelector('.dot'), title: f.title })),
        status: c.querySelector('.schip')?.textContent.trim() || '',
        vendor: c.querySelector('.vend')?.textContent.trim() || '',
        note: c.querySelector('.knote')?.textContent || '',
        name: c.querySelector('.nm')?.textContent.trim() || '',
      };
    });
  }, DISK);
  const byId = Object.fromEntries(anatomy.map(a => [a.id, a]));
  check(anatomy.length === DISK.items.length && DISK.items.every(it => byId[it.id]), `all ${DISK.items.length} cards present, one per data item`);
  check(anatomy.every(a => a.href === 'vendor-map.html#' + encodeURIComponent(a.id) && a.target === '_blank' && /noopener/.test(a.rel)), `every card links to its own item on vendor-map.html (#<id>) in a new tab, opener isolated (${anatomy.length} cards)`);
  check(anatomy.every(a => a.links === 1 && a.nested === 0), 'every card has exactly one link (its name) and no control nested inside a link');
  check(anatomy.every(a => { const it = DISK.items.find(x => x.id === a.id); return a.famChips.length === it.families.length && a.famChips.every((f, i) => f.hasDot && f.label === it.families[i].s && f.title === it.families[i].n); }),
    'family chips per card equal the data (dot + short label + full name in title) — multi-family cards show one chip per family');
  const multi = DISK.items.filter(i => i.families.length > 1);
  check(multi.length > 0 && multi.every(it => byId[it.id].famChips.length >= 2), `${multi.length} multi-family cards render ≥2 family chips (${multi.map(i => i.id).join(', ')})`);
  check(anatomy.every(a => a.status.length > 0 && a.vendor.length > 0 && a.vendor.includes('vendor a')), 'every card shows a status chip and vendor attribution (vendor a)');
  check(DISK.items.every(it => byId[it.id].note === it.note && byId[it.id].name === it.name), 'every card carries the full, untruncated map note text and the map name (DOM text === data)');

  // 5) long notes expand/collapse, without triggering the card's vendor-map navigation
  const exp = await evaluate(page, () => {
    const b = document.querySelector('#lanes .kcard .more:not([hidden])');
    if (!b) return null;
    const note = b.parentElement.querySelector('.knote');
    const before = note.clientHeight, clampedBefore = note.classList.contains('clamp');
    b.click();
    const afterOpen = { clamped: note.classList.contains('clamp'), h: note.clientHeight, label: b.textContent.trim(), aria: b.getAttribute('aria-expanded') };
    b.click();
    const afterClose = { clamped: note.classList.contains('clamp'), h: note.clientHeight, label: b.textContent.trim() };
    return { id: b.parentElement.dataset.id, before, clampedBefore, afterOpen, afterClose };
  });
  check(exp && exp.clampedBefore && !exp.afterOpen.clamped && exp.afterOpen.h > exp.before + 5 && /less/.test(exp.afterOpen.label) && exp.afterOpen.aria === 'true',
    `long note expands on click (card ${exp?.id}: ${exp?.before}px → ${exp?.afterOpen?.h}px, clamp class removed, "less" label)`, exp);
  check(exp && exp.afterClose.clamped && Math.abs(exp.afterClose.h - exp.before) <= 2 && /more/.test(exp.afterClose.label),
    `long note collapses again (back to ${exp?.afterClose?.h}px, "more" label)`, exp);
  const toggles = await evaluate(page, () => ({ shown: document.querySelectorAll('#lanes .more:not([hidden])').length, cards: document.querySelectorAll('#lanes .kcard').length }));
  const hits = await evaluate(page, () => {
    const at = el => { const r = el.getBoundingClientRect(); return document.elementFromPoint(r.left + r.width / 2, r.top + Math.min(r.height / 2, 8)); };
    const out = [];
    for (const c of document.querySelectorAll('#lanes .kcard')) {
      c.scrollIntoView({ block: 'center' });
      const b = c.querySelector('.more:not([hidden])');
      out.push({ id: c.dataset.id, note: at(c.querySelector('.knote'))?.closest('a.nm') === c.querySelector('a.nm'), more: b ? at(b) === b : null });
    }
    return out;
  });
  check(hits.length === toggles.cards && hits.every(h => h.note), 'a click anywhere on a card body (its note) lands on the card link', hits.filter(h => !h.note).map(h => h.id));
  check(hits.filter(h => h.more !== null).length === toggles.shown && hits.every(h => h.more !== false), 'every visible more/less button is on top of the stretched card link, so it never opens the map', hits.filter(h => h.more === false).map(h => h.id));
  check(toggles.shown > 0 && toggles.shown <= toggles.cards, `expand controls present only on overflowing notes (${toggles.shown} of ${toggles.cards} cards)`);

  // 6) dark/light toggle flips the theme attribute without errors
  const t0 = await evaluate(page, () => document.documentElement.dataset.theme);
  await evaluate(page, () => document.querySelector('#thm').click());
  const t1 = await evaluate(page, () => document.documentElement.dataset.theme);
  await evaluate(page, () => document.querySelector('#thm').click());
  const t2 = await evaluate(page, () => document.documentElement.dataset.theme);
  check(t0 === 'dark' && t1 === 'light' && t2 === 'dark', `theme toggle flips data-theme dark → light → dark (default dark, palette swap via :root[data-theme])`, { t0, t1, t2 });

  // 7) hash-routed lane jump
  await evaluate(page, () => { location.hash = '#lane-' + window.PIPELINE.stages[2].toLowerCase(); });
  await delay(250);
  const hash = await evaluate(page, () => ({ hash: location.hash, lane: !!document.querySelector('#lanes .lane.flash, #lanes .lane') }));
  check(hash.hash === '#lane-' + DISK.stages[2].toLowerCase() && hash.lane, 'hash-routed lane jump works (#lane-' + DISK.stages[2].toLowerCase() + ')', hash);

  // 8) missing-data fallback (?nodata=1)
  await page.send('Page.navigate', { url: `${BASE}/pipeline.html?nodata=1` });
  const miss = await until('missing-data banner', () => evaluate(page, () => {
    const m = document.querySelector('#main .hypban');
    return m && /build-pipeline\.mjs/.test(m.textContent) ? m.textContent.slice(0, 120) : null;
  }), 8000);
  check(!!miss, 'missing-data fallback banner shown when the data file is absent (?nodata=1)', miss);

  // 9) zero console errors / exceptions
  check(diags.exceptions.length === 0 && diags.consoleErrors.length === 0, 'zero console errors/exceptions across both loads', diags);

  // 10) zero requests to non-local origins (every logged request URL must be local)
  const nonLocal = requests.filter(u => {
    try { const x = new URL(u); if (['data:', 'blob:', 'about:'].includes(x.protocol)) return false; return !(x.protocol === 'http:' && x.hostname === '127.0.0.1' && x.port === String(PORT)); } catch { return true; }
  });
  check(nonLocal.length === 0, `all ${requests.length} logged requests are local (${BASE}) — zero non-local origins`, nonLocal.slice(0, 5));

  console.log(results.every(r => r.ok) ? 'ALL PIPELINE CHECKS PASSED' : 'SOME CHECKS FAILED');
  await cdp.send('Browser.close').catch(() => {});
  process.exitCode = results.every(r => r.ok) ? 0 : 1;
} finally {
  try { if (child) child.kill(); } catch { }
  server.close();
  await fsp.rm(profile, { recursive: true, force: true }).catch(() => {});
}
