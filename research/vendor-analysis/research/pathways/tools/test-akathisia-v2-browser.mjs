// Raw-CDP verification of akathisia-v2.html — mirrors tools/test-sweeps-browser.mjs.
// Self-contained: spawns a private headless Chrome/Edge (own temp profile) AND its own throwaway
// static server (plain node:http on a free port) for the vendor-analysis root — no running server
// needed, no OpenEvidence asks, no network fetches by the page:
//
//   node tools/test-akathisia-v2-browser.mjs   # serves the project root, opens /akathisia-v2.html
//
// Checks: HYPOTHESIS banner; the table renders exactly the builder's row count (data read back from
// disk in this process); the coverage strip's four state cards carry the per-state documented counts;
// the v2.2 consumer-note absence flags — the #absNote paragraph shows the data file's absex totals,
// the table shows exactly one ⌀ marker per not_studied-with-findings state cell (total == absex
// cited+uncited), a known compound's cited vs uncited cells carry the right tooltip/class, an
// unflagged not_studied cell carries no ⌀, the strip badge shows the per-state ⌀ count, and the
// drawer repeats the marker; row click opens the drawer; deep link #<id> opens the drawer; state-card
// sort reorders documented-first; the text filter narrows the table; theme toggle flips data-theme.
// ZERO console errors/exceptions; ZERO requests to non-local origins. Prints PASS/FAIL per assertion,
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

// ---------- builder output read back from disk (source of truth for expected counts) ----------
const raw = fs.readFileSync(path.join(ROOT, 'akathisia-v2-data.js'), 'utf8');
const A = JSON.parse(raw.replace(/^window\.AKATHISIA_V2=/, '').replace(/;\s*$/, ''));
const SK = ['acute', 'tardive', 'withdrawal', 'chronic_persistent'];
const byId = new Map(A.rows.map(r => [r.id, r]));
// v2.2 consumer-note rule, derived independently in THIS process from the data file's rows (the page
// derives the same flags client-side; akathisia-v2-data.js itself carries no absex fields — its bytes
// are pinned by the sealed v3 rank build). Same rule as pathways/tools/negexist-audit.mjs.
const absOf = (r, k) => {
  const s = r.states?.[k]; if (!s || s.status !== 'not_studied' || !(s.n || (s.findings || []).length)) return null;
  return (s.findings || []).some(f => f.ci && f.ci.length) ? 'cited' : 'uncited';
};
// fixture: acipimox — the NEGEXIST audit lists its acute state as cited absence evidence and its
// chronic_persistent state as the uncited weakest form (and all four of its states are not_studied).
const FIX = 'acip';
if (!byId.get(FIX)) throw new Error(`fixture compound ${FIX} missing from akathisia-v2-data.js`);
if (absOf(byId.get(FIX), 'acute') !== 'cited' || absOf(byId.get(FIX), 'chronic_persistent') !== 'uncited')
  throw new Error(`fixture ${FIX} no longer matches the audit shape (acute cited / chronic uncited)`);
const expectAbsex = A.rows.reduce((m, r) => { for (const k of SK) { const a = absOf(r, k); if (a) m[a] = (m[a] || 0) + 1; } return m; }, {});
const perStateAbs = k => A.rows.reduce((m, r) => { const a = absOf(r, k); if (a) m[a] = (m[a] || 0) + 1; return m; }, {});
const perStateDoc = k => A.rows.filter(r => (r.states?.[k]?.status || 'not_studied') === 'documented').length;
const unflaggedNs = A.rows.find(r => SK.some(k => (r.states?.[k]?.status || 'not_studied') === 'not_studied' && !absOf(r, k)));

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

// ---------- CDP plumbing (same shape as test-sweeps-browser.mjs) ----------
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
const profile = await fsp.mkdtemp(path.join(os.tmpdir(), 'va-ak2-check-'));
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
  await page.send('Page.navigate', { url: `${BASE}/akathisia-v2.html` });
  await until('akathisia data loaded', () => evaluate(page, () => !!(window.AKATHISIA_V2 && window.AKATHISIA_V2.rows && window.AKATHISIA_V2.rows.length)));
  await until('table rendered', () => evaluate(page, n => document.querySelectorAll('#tb tr[data-id]').length === n, A.rows.length));

  check(typeof BASE === 'string' && /^http:\/\/127\.0\.0\.1:\d+$/.test(BASE), 'throwaway static server up on a free port', { base: BASE });

  // 1) HYPOTHESIS banner
  const banner = await evaluate(page, () => document.querySelector('.hyp')?.textContent || '');
  check(/HYPOTHESIS LANE/.test(banner) && /not evidence and not treatment guidance/.test(banner), 'HYPOTHESIS banner present with required wording');

  // 2) the table renders exactly the builder's row count
  const boot = await evaluate(page, () => ({ rows: document.querySelectorAll('#tb tr[data-id]').length, hdr: document.querySelector('#hdr')?.textContent || '' }));
  check(boot.rows === A.rows.length && boot.hdr.includes(`${A.n} records · ${A.candidates} EPS-touched candidates`),
    `table renders all ${A.rows.length} records (header: "${boot.hdr.slice(0, 60)}…")`, boot);

  // 3) coverage strip: four state cards with the per-state documented counts
  const strip = await evaluate(page, () => [...document.querySelectorAll('.scard')].map(c => ({ k: c.dataset.k, n: c.querySelector('.n')?.textContent || '', txt: c.querySelector('.c')?.textContent || '' })));
  check(strip.length === 4 && SK.every((k, i) => strip[i]?.k === k && strip[i].n.startsWith(String(perStateDoc(k)) + '/' + A.rows.length)),
    `coverage strip: 4 state cards, documented counts match the data (${SK.map(k => `${k} ${perStateDoc(k)}/${A.rows.length}`).join(', ')})`, strip);

  // 4) v2.2 consumer note — the #absNote paragraph carries the data file's absex totals
  const absNote = await evaluate(page, () => { const e = document.querySelector('#absNote'); return { hidden: e.hidden, text: e.textContent }; });
  check(!absNote.hidden && absNote.text.includes(String(expectAbsex.cited + expectAbsex.uncited)) &&
    absNote.text.includes(String(expectAbsex.cited)) && absNote.text.includes(String(expectAbsex.uncited)) &&
    /negative-existence/.test(absNote.text) && /negexist-audit\.mjs/.test(absNote.text),
    `#absNote paragraph visible with the derived absence totals (${expectAbsex.cited} cited + ${expectAbsex.uncited} uncited) and the audit/registration pointers`, absNote);

  // 5) the table shows exactly one ⌀ marker per flagged state cell, none elsewhere
  const marks = await evaluate(page, () => [...document.querySelectorAll('#tb .absx')].map(x => ({ cell: x.closest('td').cellIndex, cls: x.className, title: x.title })));
  const expTotal = expectAbsex.cited + expectAbsex.uncited;
  check(marks.length === expTotal, `table carries exactly ${expTotal} ⌀ markers (one per not_studied-with-findings state cell)`, { got: marks.length });
  check(marks.every(m => m.cell >= 1 && m.cell <= 4), 'every ⌀ marker sits in a state column (1–4)', marks.filter(m => m.cell < 1 || m.cell > 4).slice(0, 3));
  check(marks.every(m => /negative-existence documented \(v2\.1 wording\)|absence asserted without any citation|schema v2\.2 inconsistency/.test(m.title)),
    'every ⌀ tooltip explains the historical wording or the v2.2 schema exception', marks.filter(m => !/negative-existence|absence asserted|inconsistency/.test(m.title)).slice(0, 2));

  // 6) fixture row: acute cell = cited marker, chronic cell = uncited marker
  const fixCells = await evaluate(page, id => {
    const tr = document.querySelector(`#tb tr[data-id="${id}"]`);
    return [...tr.children].slice(1, 5).map((td, i) => {
      const ax = td.querySelector('.absx');
      return ax ? { i, cls: ax.className, tip: ax.title.slice(0, 40), st: td.querySelector('.st').className } : null;
    });
  }, FIX);
  check(fixCells[0] && /negative-existence documented/.test(fixCells[0].tip) && !/uncited/.test(fixCells[0].cls),
    'fixture acute cell: ⌀ with the cited (negative-existence-documented) tooltip', fixCells[0]);
  check(fixCells[3] && fixCells[3].cls.includes('uncited') && /absence asserted without any citation/.test(fixCells[3].tip),
    'fixture chronic cell: ⌀ with the uncited (weakest-form) tooltip and class', fixCells[3]);

  // 7) an unflagged not_studied cell carries no ⌀
  const plain = await evaluate(page, id => {
    const r = window.AKATHISIA_V2.rows.find(x => x.id === id);
    const k = ['acute', 'tardive', 'withdrawal', 'chronic_persistent'].find(k => (r.states[k].status || 'not_studied') === 'not_studied' && !r.states[k].absex);
    if (!k) return null;
    const tr = document.querySelector(`#tb tr[data-id="${id}"]`);
    const td = tr.children[1 + ['acute', 'tardive', 'withdrawal', 'chronic_persistent'].indexOf(k)];
    return { id, k, hasMark: !!td.querySelector('.absx'), label: td.querySelector('.st').textContent.trim() };
  }, unflaggedNs.id);
  check(plain && !plain.hasMark, `unflagged not_studied cell (${plain.id} · ${plain.k}) carries no ⌀`, plain);

  // 8) strip badge: the state cards show their per-state ⌀ counts
  const stripAx = await evaluate(page, () => [...document.querySelectorAll('.scard')].map(c => ({ k: c.dataset.k, badge: c.querySelector('.n .absx')?.textContent || null })));
  const expectStrip = SK.map(k => { const p = perStateAbs(k); return { k, n: (p.cited || 0) + (p.uncited || 0) }; });
  check(JSON.stringify(stripAx.map(s => Number((s.badge || '').replace('⌀', '') || 0))) === JSON.stringify(expectStrip.map(e => e.n)),
    `strip ⌀ badges match the per-state absence counts (${expectStrip.map(e => `${e.k}:${e.n}`).join(', ')})`, { stripAx, expectStrip });

  // 9) drawer: row click opens the record; the flagged states repeat the ⌀ marker
  await evaluate(page, id => document.querySelector(`#tb tr[data-id="${id}"]`).click(), FIX);
  const drawer = await until('drawer open', () => evaluate(page, id => {
    const d = document.querySelector('#drawer');
    if (!d.classList.contains('open')) return null;
    const marks = [...d.querySelectorAll('.subq .absx')];
    return { h2: d.querySelector('#dh h2')?.textContent || '', marks: marks.length, uncitedCls: marks.filter(m => m.className.includes('uncited')).length, findings: d.querySelectorAll('.fin').length };
  }, FIX));
  check(drawer && drawer.h2 === byId.get(FIX).name && drawer.marks === 4 && drawer.uncitedCls === 1 && drawer.findings > 0,
    `drawer for ${FIX} opens with all four state headers carrying ⌀ (1 uncited) and its findings rendered`, drawer);
  await evaluate(page, () => document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })));
  await until('drawer closed', () => evaluate(page, () => !document.querySelector('#drawer').classList.contains('open')));

  // 10) deep link #<id> opens the drawer (cache-bust: a hash-only navigate would be same-document
  // and the deep-link block only runs on load)
  await page.send('Page.navigate', { url: `${BASE}/akathisia-v2.html?v=${Date.now()}#${FIX}` });
  await until('deep-linked drawer', () => evaluate(page, () => document.querySelector('#drawer').classList.contains('open') && document.querySelector('#dh h2')?.textContent));
  check(await evaluate(page, id => document.querySelector('#dh h2')?.textContent === window.AKATHISIA_V2.rows.find(r => r.id === id).name, FIX),
    `deep link #${FIX} opens that record's drawer on load`);
  await evaluate(page, () => document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })));
  await until('drawer closed again', () => evaluate(page, () => !document.querySelector('#drawer').classList.contains('open')));

  // 11) state-card sort reorders documented-first
  await page.send('Page.navigate', { url: `${BASE}/akathisia-v2.html` });
  await until('table rendered again', () => evaluate(page, n => document.querySelectorAll('#tb tr[data-id]').length === n, A.rows.length));
  await evaluate(page, () => document.querySelector('.scard[data-k="acute"]').click());
  await until('acute sort applied', () => evaluate(page, () => {
    const th = document.querySelector('th[data-k="acute"]');
    const first = document.querySelector('#tb tr[data-id]');
    return th.getAttribute('aria-sort') && first ? { sort: th.getAttribute('aria-sort'), id: first.dataset.id } : null;
  }));
  const sortedTop = await evaluate(page, () => {
    const first = document.querySelector('#tb tr[data-id]').dataset.id;
    const r = window.AKATHISIA_V2.rows.find(x => x.id === first);
    return { id: first, status: r.states.acute.status };
  });
  check(sortedTop.status === 'documented', `acute card sort puts a documented-acute row first (${sortedTop.id}: ${sortedTop.status})`, sortedTop);

  // 12) the text filter narrows the table
  await evaluate(page, () => { const q = document.querySelector('#q'); q.value = 'selegiline'; q.dispatchEvent(new Event('input', { bubbles: true })); });
  const filtered = await evaluate(page, () => ({ rows: document.querySelectorAll('#tb tr[data-id]').length, hdr: document.querySelector('#hdr')?.textContent || '' }));
  check(filtered.rows > 0 && filtered.rows < A.rows.length && /showing /.test(filtered.hdr),
    `filter "selegiline" narrows the table to ${filtered.rows} rows with a "showing N of" header`, filtered);
  await evaluate(page, () => { const q = document.querySelector('#q'); q.value = ''; q.dispatchEvent(new Event('input', { bubbles: true })); });

  // 13) theme toggle flips data-theme
  const before = await evaluate(page, () => document.documentElement.dataset.theme);
  await evaluate(page, () => document.querySelector('#thm').click());
  const mid = await evaluate(page, () => document.documentElement.dataset.theme);
  await evaluate(page, () => document.querySelector('#thm').click());
  const after = await evaluate(page, () => document.documentElement.dataset.theme);
  check(before !== mid && mid !== after && before === after, `theme toggle works: ${before} → ${mid} → ${after}`, { before, mid, after });

  // Schema filtering must also update the coverage denominators, including empty searches.
  for (const ver of ['2.1', '2.2']) {
    const view = await evaluate(page, ver => {
      const select = document.querySelector('#fSchema'); select.value = ver; select.dispatchEvent(new Event('change'));
      return { ids: [...document.querySelectorAll('#tb tr[data-id]')].map(r => r.dataset.id), cards: [...document.querySelectorAll('.scard .n')].map(n => n.textContent) };
    }, ver);
    const expected = A.rows.filter(r => r.ver === ver);
    check(JSON.stringify(view.ids.slice().sort()) === JSON.stringify(expected.map(r => r.id).sort()) && view.cards.every(c => c.includes(`/${expected.length} documented`)),
      `schema v${ver} filter shows only its records and coverage denominators`, view);
  }
  await evaluate(page, () => { const q = document.querySelector('#q'); q.value = 'no-such-compound-927041'; q.dispatchEvent(new Event('input')); });
  check(await evaluate(page, () => [...document.querySelectorAll('.scard .n')].every(n => n.textContent === '0/0 documented')),
    'empty filtered view has zero coverage and no stale totals');
  await evaluate(page, () => { document.querySelector('#q').value = ''; const s = document.querySelector('#fSchema'); s.value = ''; s.dispatchEvent(new Event('change')); });
  const absenceFixture = A.rows.find(r => SK.some(k => r.states[k].findings.some(f => f.absence === true)));
  await evaluate(page, id => document.querySelector(`#tb tr[data-id="${id}"]`).click(), absenceFixture.id);
  const marked = await until('source-marked absence rendered', () => evaluate(page, () => [...document.querySelectorAll('#dbody .fin .cx span')].filter(s => s.textContent === 'Source-marked absence').length));
  const expectedMarks = SK.flatMap(k => absenceFixture.states[k].findings).filter(f => f.absence === true).length;
  check(marked === expectedMarks, 'drawer preserves explicit source absence flags as annotations', { marked, expectedMarks });

  // 14) zero console errors / exceptions
  check(diags.exceptions.length === 0 && diags.consoleErrors.length === 0, 'zero console errors/exceptions across all loads', diags);

  // 15) zero requests to non-local origins
  const nonLocal = requests.filter(u => {
    try { const x = new URL(u); if (['data:', 'blob:', 'about:'].includes(x.protocol)) return false; return !(x.protocol === 'http:' && x.hostname === '127.0.0.1' && x.port === String(PORT)); } catch { return true; }
  });
  check(nonLocal.length === 0, `all ${requests.length} logged requests are local (${BASE}) — zero non-local origins`, nonLocal.slice(0, 5));

  console.log(results.every(r => r.ok) ? 'ALL AKATHISIA-V2 CHECKS PASSED' : 'SOME CHECKS FAILED');
  await cdp.send('Browser.close').catch(() => {});
  process.exitCode = results.every(r => r.ok) ? 0 : 1;
} finally {
  try { if (child) child.kill(); } catch { }
  server.close();
  await fsp.rm(profile, { recursive: true, force: true }).catch(() => {});
}
