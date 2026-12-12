// Raw-CDP verification of vendor-map.html — mirrors tools/test-dashboard-browser.mjs.
// Self-contained: spawns a private headless Chrome/Edge AND its own throwaway static server (plain node:http on a
// free port) for the vendor-analysis root — no running server needed:
//
//   node tools/test-watchlist-browser.mjs     # serves the project root, opens /vendor-map.html
//
// Checks: the map page renders (canvas painted with real node colors; the vendor toggle opens its 6-row panel);
// the "Not on the map" watchlist section exists with all five groups and entry counts derived from the WATCHLIST
// data eval'd out of the page source (same slice-and-eval trick as build-manifest.mjs); collapsed by default with a
// count badge, expands in place (and collapses again); an alias-crosswalk row shows its "alias → resolves to" text;
// every WATCHLIST label/detail/resolution/note string renders (a corrected entry also its replaced wording, sources
// and graph link); theme toggle flips without erroring and the expanded section survives the sidebar re-render; ZERO console errors/exceptions; ZERO requests to non-local origins (every
// request URL logged via CDP Network.requestWillBeSent and asserted local-only). Prints PASS/FAIL per assertion,
// exits non-zero on any failure.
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

// ---------- expected values, derived from the page's own WATCHLIST data ----------
const src = fs.readFileSync(path.join(ROOT, 'vendor-map.html'), 'utf8');
const grab = name => { const a = src.indexOf(`const ${name}=[`); const b = src.indexOf("\n];", a); return eval(src.slice(a + name.length + 7, b + 2)); };
const WATCHLIST = grab('WATCHLIST');
const GROUPS = WATCHLIST;
const TOTAL = GROUPS.reduce((n, g) => n + g.entries.length, 0);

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
const profile = await fsp.mkdtemp(path.join(os.tmpdir(), 'va-watchlist-check-'));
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
  await page.send('Page.navigate', { url: `${BASE}/vendor-map.html` });
  await until('vendor map sidebar rendered', () => evaluate(page, () => document.querySelectorAll('#side .row').length >= 6));

  check(typeof BASE === 'string' && /^http:\/\/127\.0\.0\.1:\d+$/.test(BASE), 'throwaway static server up on a free port', { base: BASE });

  // 1) the map itself still renders: a canvas with real painted content (>= 8 distinct sampled colors — a bare
  //    background would be 1–2), plus the vendor toggle opening its panel with one row per vendor
  const paint = await until('map canvas painted', () => evaluate(page, () => {
    const cv = document.getElementById('cv');
    if (!cv || cv.width < 400 || cv.height < 400) return null;
    try {
      const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
      const seen = new Set();
      for (let p = 0; p < cv.width * cv.height; p += 89) { const i = p * 4; seen.add(d[i] + ',' + d[i + 1] + ',' + d[i + 2]); }
      return seen.size > 8 ? { colors: seen.size, w: cv.width, h: cv.height } : null;
    } catch (e) { return null; }
  }));
  check(!!paint, `map canvas renders real content (${paint && paint.colors} distinct sampled colors at ${paint && paint.w}x${paint && paint.h})`, paint);

  await evaluate(page, () => document.getElementById('vendBtn').click());
  const vp = await until('vendor panel open', () => evaluate(page, () => {
    const p = document.getElementById('vendPanel');
    return p && p.classList.contains('open') ? { rows: p.querySelectorAll('.vrow').length } : null;
  }));
  check(vp && vp.rows === 6, 'vendor toggle opens its panel with all 6 vendor rows', vp && vp.rows);
  await evaluate(page, () => document.getElementById('vendBtn').click());   // close it again

  // 2) watchlist section exists, collapsed by default, badge carries the derived entry total. "Hidden" is judged
  //    mechanically: the closed <details> is summary-only short and its rows report as not rendered.
  const wl0 = await until('watchlist section present', () => evaluate(page, () => {
    const w = document.getElementById('wl');
    if (!w) return null;
    return {
      tag: w.tagName, open: w.open,
      title: (w.querySelector('.wlT') || {}).textContent || '',
      badge: (w.querySelector('.wlBadge') || {}).textContent || '',
      groups: w.querySelectorAll('.wlG').length,
      rows: w.querySelectorAll('.wlr').length,
      hiddenRows: [...w.querySelectorAll('.wlr')].every(r => r.checkVisibility ? !r.checkVisibility() : r.getClientRects().length === 0),
      h: Math.round(w.getBoundingClientRect().height),
    };
  }));
  check(wl0 && wl0.tag === 'DETAILS' && wl0.open === false, 'watchlist section exists and is collapsed by default', wl0);
  check(wl0 && wl0.title === 'Not on the map', 'watchlist summary is titled "Not on the map"', wl0 && wl0.title);
  check(wl0 && wl0.badge === String(TOTAL), `collapsed count badge shows all ${TOTAL} entries across ${GROUPS.length} groups`, wl0 && wl0.badge);
  check(wl0 && wl0.groups === GROUPS.length && wl0.rows === TOTAL && wl0.hiddenRows && wl0.h < 100, `collapsed: all ${GROUPS.length} groups / ${TOTAL} rows present in the DOM but not rendered (closed section is ${wl0 && wl0.h}px tall)`, wl0);

  // 3) expands in place; group headers carry entry counts matching WATCHLIST; alias row shows its resolution
  await evaluate(page, () => document.querySelector('#wl summary').click());
  const wl1 = await until('watchlist expanded', () => evaluate(page, () => {
    const w = document.getElementById('wl');
    return w && w.open ? { h: Math.round(w.getBoundingClientRect().height) } : null;
  }));
  check(wl1 && wl1.h > 300, `watchlist expands in place on click (section grows to ${wl1 && wl1.h}px)`, wl1);

  const got = await evaluate(page, () => {
    const vis = r => r.checkVisibility ? r.checkVisibility() : r.getClientRects().length > 0;
    return [...document.querySelectorAll('#wl .wlG')].map(g => ({
      head: (g.querySelector('.k') || {}).textContent || '',
      rows: g.querySelectorAll('.wlr').length,
      visible: [...g.querySelectorAll('.wlr')].every(vis),
    }));
  });
  const want = GROUPS.map(g => ({ label: g.label, n: g.entries.length }));
  const bad = want.map((w, i) => ({ w, g: got[i] })).filter(x => !x.g || x.g.rows !== x.w.n || !x.g.head.includes(x.w.label) || !x.g.head.includes('· ' + x.w.n) || !x.g.visible);
  check(bad.length === 0, `all ${want.length} group headers render label + entry count matching WATCHLIST (${want.map(w => w.n).join(' + ')} = ${TOTAL}) with every row visible`, bad.map(x => ({ want: x.w, got: x.g })).slice(0, 3));

  const alias = await evaluate(page, () => {
    const r = [...document.querySelectorAll('#wl .wlr')].find(x => x.textContent.includes('TZ-650'));
    return r ? { text: r.textContent.replace(/\s+/g, ' ').trim() } : null;
  });
  check(alias && alias.text.includes('→') && alias.text.includes('desmethylselegiline'), `alias crosswalk row shows its resolution ("${alias && alias.text}")`, alias);

  // 3b) completeness: every label / detail / resolvesTo / note string from WATCHLIST appears in the rendered section
  const missing = await evaluate(page, wl => {
    const text = document.getElementById('wl').textContent;
    const miss = [];
    for (const g of wl) {
      if (!text.includes(g.label)) miss.push('group header: ' + g.label);
      for (const e of g.entries) {
        const name = e.alias != null ? e.alias : e.label;
        if (!text.includes(name)) miss.push(name);
        const rest = e.alias != null ? (e.resolvesTo || '') : (e.detail || '');
        if (rest && !text.includes(rest)) miss.push(rest);
        if (e.note && !text.includes(e.note)) miss.push(e.note);
        // a corrected entry also shows the wording it replaced, its sources and a link to its graph
        if (e.checked) {
          if (!text.includes(e.asked)) miss.push('was: ' + e.asked);
          for (const c of e.checked.cites) if (!text.includes(c)) miss.push(name + ' source ' + c);
          if (!document.querySelector('#wl a[href="pathways.html#' + encodeURIComponent(e.checked.graph) + '"]')) miss.push(name + ' graph link');
        }
      }
      if (g.note && !text.includes(g.note)) miss.push('group note: ' + g.note);
    }
    return miss;
  }, WATCHLIST);
  check(missing.length === 0, `every WATCHLIST string renders — nothing dropped (${TOTAL} entries checked, ${WATCHLIST.flatMap(g => g.entries).filter(e => e.checked).length} with correction lines)`, missing.slice(0, 6));

  // 4) theme toggle works and the expanded section survives the sidebar re-render
  const th0 = await evaluate(page, () => document.documentElement.dataset.theme);
  await evaluate(page, () => document.getElementById('thmBtn').click());
  await delay(150);
  const th1 = await evaluate(page, () => document.documentElement.dataset.theme);
  check(th0 === 'dark' && th1 === 'light', 'theme toggle flips dark → light without erroring', { before: th0, after: th1 });
  const wl2 = await evaluate(page, () => {
    const w = document.getElementById('wl');
    return w ? { open: w.open, rows: w.querySelectorAll('.wlr').length, groups: w.querySelectorAll('.wlG').length, badge: (w.querySelector('.wlBadge') || {}).textContent || '' } : null;
  });
  check(wl2 && wl2.open && wl2.rows === TOTAL && wl2.groups === GROUPS.length && wl2.badge === String(TOTAL), 'expanded watchlist survives the theme-toggle sidebar re-render intact', wl2);
  await evaluate(page, () => document.getElementById('thmBtn').click());
  await delay(150);
  const th2 = await evaluate(page, () => document.documentElement.dataset.theme);
  check(th2 === 'dark', 'theme toggles back to dark', { after: th2 });

  // 4b) large-UI density: the :root[data-ui="large"] overrides apply to the watchlist (rows 14.5px), then compact returns
  await evaluate(page, () => document.getElementById('uiBtn').click());
  await delay(120);
  const ui = await evaluate(page, () => ({
    large: document.documentElement.dataset.ui === 'large',
    rowPx: getComputedStyle(document.querySelector('#wl .wln')).fontSize,
    subPx: getComputedStyle(document.querySelector('#wl .wlSub')).fontSize,
    rows: document.querySelectorAll('#wl .wlr').length,
  }));
  check(ui && ui.large && ui.rowPx === '14.5px' && ui.subPx === '13px' && ui.rows === TOTAL, `large-UI density applies to the watchlist (row font ${ui && ui.rowPx}, subtitle ${ui && ui.subPx}, all ${TOTAL} rows intact)`, ui);
  await evaluate(page, () => document.getElementById('uiBtn').click());
  await delay(120);
  const uiBack = await evaluate(page, () => ({ large: document.documentElement.dataset.ui === 'large', rowPx: getComputedStyle(document.querySelector('#wl .wln')).fontSize }));
  check(uiBack && !uiBack.large && uiBack.rowPx === '13px', 'compact density restored (row font back to 13px)', uiBack);

  // 5) collapses again
  await evaluate(page, () => document.querySelector('#wl summary').click());
  await delay(80);
  const closed = await evaluate(page, () => { const w = document.getElementById('wl'); return w ? { open: w.open } : null; });
  check(closed && closed.open === false, 'watchlist collapses again on a second click', closed);

  // 6) zero console errors / exceptions
  check(diags.exceptions.length === 0 && diags.consoleErrors.length === 0, 'zero console errors/exceptions across the whole session', diags);

  // 7) zero requests to non-local origins (every logged request URL must be local)
  const nonLocal = requests.filter(u => {
    try { const x = new URL(u); if (['data:', 'blob:', 'about:'].includes(x.protocol)) return false; return !(x.protocol === 'http:' && x.hostname === '127.0.0.1' && x.port === String(PORT)); } catch { return true; }
  });
  check(nonLocal.length === 0, `all ${requests.length} logged requests are local (${BASE}) — zero non-local origins`, nonLocal.slice(0, 5));

  console.log(results.every(r => r.ok) ? 'ALL WATCHLIST CHECKS PASSED' : 'SOME CHECKS FAILED');
  await cdp.send('Browser.close').catch(() => {});
  process.exitCode = results.every(r => r.ok) ? 0 : 1;
} finally {
  try { if (child) child.kill(); } catch { }
  server.close();
  await fsp.rm(profile, { recursive: true, force: true }).catch(() => {});
}
