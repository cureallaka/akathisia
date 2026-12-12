// Raw-CDP verification of sweeps.html — mirrors tools/test-dashboard-browser.mjs.
// Self-contained: spawns a private headless Chrome/Edge (own temp profile) AND its own throwaway
// static server (plain node:http on a free port) for the vendor-analysis root — no running server
// needed, no OpenEvidence asks, no network fetches by the page:
//
//   node tools/test-sweeps-browser.mjs          # serves the project root, opens /sweeps.html
//
// Checks: HYPOTHESIS banner; both hash-routed views (#topics default, #compounds) render; rendered
// compound count equals the builder's data file (counts.compounds, read back from disk in this
// process); selecting a compound renders its digest with EVERY stored excerpt byte-identical as DOM
// text (proving HTML-escaping: stored PubMed entities like &#x3b1; stay literal) and zero raw-tag
// element injection inside excerpt bodies; a known topic card shows its compound count; the
// absent-from-all-graphs strip renders the builder's absent list; topic → compound-list and
// compound → digest click-throughs work; search filters with visible <mark> highlighting in both
// views; theme toggle flips data-theme. ZERO console errors/exceptions; ZERO requests to non-local
// origins (every request URL logged via CDP Network.requestWillBeSent and asserted local-only).
// Prints PASS/FAIL per assertion, exits non-zero on any failure.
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
const raw = fs.readFileSync(path.join(ROOT, 'pathways', 'data', 'sweeps.js'), 'utf8');
const SWEEPS = JSON.parse(raw.replace(/^window\.SWEEPS=/, '').replace(/;\s*$/, ''));
const byId = new Map(SWEEPS.compounds.map(c => [c.id, c]));
// a compound that has both a raw-tag risk (entities) and a known topic example: 5ht2c (akathisia excerpt)
const CHECK_ID = '5ht2c';
if (!byId.get(CHECK_ID)) throw new Error(`fixture compound ${CHECK_ID} missing from data/sweeps.js`);
const expectExcerpts = c => c.sweeps.slice().sort((a, b) => a.round - b.round)
  .flatMap(sw => sw.candidates.map(p => p.excerpt && p.excerpt.trim() ? p.excerpt : 'title-only record — no excerpt stored'));
const expectedTexts = expectExcerpts(byId.get(CHECK_ID));
const withEntity = expectedTexts.find(t => /&#x?[0-9a-f]+;/i.test(t));
const topicAk = SWEEPS.topics.find(t => t.id === 'akathisia');
const absentLabels = SWEEPS.absent.map(id => (SWEEPS.topics.find(t => t.id === id) || {}).label).filter(Boolean);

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
const profile = await fsp.mkdtemp(path.join(os.tmpdir(), 'va-sweeps-check-'));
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
  await page.send('Page.navigate', { url: `${BASE}/sweeps.html` });
  await until('sweeps data loaded', () => evaluate(page, () => !!(window.SWEEPS && window.SWEEPS.compounds && window.SWEEPS.compounds.length)));
  await until('topics view rendered', () => evaluate(page, () => {
    const v = document.querySelector('.view[data-v="topics"]');
    return v && v.classList.contains('on') && v.querySelectorAll('.tcard').length ? { cards: v.querySelectorAll('.tcard').length } : null;
  }));

  check(typeof BASE === 'string' && /^http:\/\/127\.0\.0\.1:\d+$/.test(BASE), 'throwaway static server up on a free port', { base: BASE });

  // 1) HYPOTHESIS banner
  const banner = await evaluate(page, () => { const b = document.querySelector('#banner'); return b ? b.textContent : ''; });
  check(/HYPOTHESIS LANE/.test(banner) && /not evidence, not treatment guidance/.test(banner), 'HYPOTHESIS banner present with required wording');

  // 2) default view is #topics, hash-routed, both views registered
  const boot = await evaluate(page, () => ({ hash: location.hash, on: document.querySelector('.view.on')?.dataset.v, cards: document.querySelectorAll('.tcard').length }));
  check(boot.on === 'topics' && boot.hash === '#topics' && boot.cards === SWEEPS.counts.topics,
    `default view #topics renders all ${SWEEPS.counts.topics} topic cards`, boot);
  await evaluate(page, () => { location.hash = '#compounds'; });
  const cmpOn = await until('compounds view on', () => evaluate(page, () => {
    const v = document.querySelector('.view[data-v="compounds"]');
    return v && v.classList.contains('on') ? { rows: v.querySelectorAll('#clist .cit').length, count: v.querySelector('#ccount')?.textContent || '' } : null;
  }));
  const N = SWEEPS.counts.compounds;
  check(cmpOn && cmpOn.rows === N && new RegExp(N + ' of ' + N + ' compounds').test(cmpOn.count),
    `compounds view renders exactly the builder's count: ${N} of ${N} (rows ${cmpOn?.rows})`, cmpOn);

  // 3) selecting a compound renders its digest with escaped excerpts (byte-identical DOM text)
  await evaluate(page, id => document.querySelector(`#clist .cit[data-c="${id}"]`).click(), CHECK_ID);
  const digest = await until('digest rendered', () => evaluate(page, id => {
    const d = document.querySelector('#digest');
    const rows = [...d.querySelectorAll('.ex .tx')].map(x => x.textContent);
    return rows.length && d.querySelector('h2') ? { rows, name: d.querySelector('h2').textContent, secs: d.querySelectorAll('.swsec').length } : null;
  }, CHECK_ID));
  check(digest && digest.secs === byId.get(CHECK_ID).sweeps.length,
    `digest renders ${digest?.secs} sweep sections for ${CHECK_ID} (expected ${byId.get(CHECK_ID).sweeps.length})`, digest);
  const textsEqual = digest.rows.length === expectedTexts.length && digest.rows.every((t, i) => t === expectedTexts[i]);
  check(textsEqual, `all ${expectedTexts.length} stored excerpts render byte-identical as DOM text (escape proof: PubMed entities stay literal)`,
    { first: expectedTexts[0]?.slice(0, 80), dom: digest.rows[0]?.slice(0, 80), entityExcerptFound: !!withEntity });
  const injection = await evaluate(page, () => ({
    bad: [...document.querySelectorAll('#digest script,#digest img,#digest iframe,#digest style,#digest svg,#digest object,#digest embed')].length,
    // the only element allowed inside an excerpt body is the page's own title-only marker span
    txChildren: [...document.querySelectorAll('#digest .ex .tx')].flatMap(x => [...x.children]).filter(el => !el.matches('span.small')).length,
  }));
  check(injection.bad === 0 && injection.txChildren === 0,
    'no raw < tags leak into the DOM as elements inside excerpt bodies (0 disallowed tags, 0 unexpected element children per excerpt)', injection);

  // 4) a known topic shows its compound count; topic → compound list → digest click-through
  await evaluate(page, () => { location.hash = '#topics'; });
  const ak = await until('akathisia card', () => evaluate(page, n => {
    const card = [...document.querySelectorAll('.tcard')].find(x => x.dataset.t === 'akathisia');
    return card && card.textContent.includes(n + ' compounds') ? { cnt: card.querySelector('.cnt')?.textContent || '', cardOk: true } : null;
  }, String(topicAk.nCompounds)));
  check(!!ak, `known topic akathisia card shows its compound count (${topicAk.nCompounds})`, ak);
  await evaluate(page, () => { [...document.querySelectorAll('[data-go="topics/akathisia"]')][0]?.click(); });
  const tdetail = await until('topic detail', () => evaluate(page, () => {
    const rows = [...document.querySelectorAll('.trow')];
    return rows.length ? { n: rows.length, hash: location.hash, btns: rows.filter(r => r.querySelector('button[data-go^="compounds/"]')).length } : null;
  }));
  check(tdetail && tdetail.n === topicAk.nCompounds && tdetail.btns === topicAk.nCompounds && tdetail.hash === '#topics/akathisia',
    `topic detail lists akathisia's ${topicAk.nCompounds} compounds with digest links (hash ${tdetail?.hash})`, tdetail);
  await evaluate(page, () => { document.querySelector('.trow button[data-go^="compounds/"]').click(); });
  const jumped = await until('compound via topic click', () => evaluate(page, () => {
    const v = document.querySelector('.view[data-v="compounds"]');
    return v && v.classList.contains('on') && v.querySelector('#digest h2') ? { name: v.querySelector('#digest h2').textContent, hash: location.hash } : null;
  }));
  check(!!jumped && /^#compounds\//.test(jumped.hash), `topic compound click jumps to its digest view (${jumped?.hash}, "${jumped?.name}")`, jumped);

  // 5) absent-from-all-graphs strip renders the builder's absent list
  await evaluate(page, () => { location.hash = '#topics'; });
  await until('topics view back on', () => evaluate(page, () => document.querySelector('.view[data-v="topics"]')?.classList.contains('on')));
  const strip = await evaluate(page, () => {
    const s = document.querySelector('#absentstrip');
    return s ? { text: s.textContent, chips: [...s.querySelectorAll('.abt')].map(x => x.textContent) } : null;
  });
  check(!!strip && /Absent from all graphs/.test(strip.text) &&
    strip.text.includes(`${absentLabels.length} of ${SWEEPS.counts.topics} topics`) &&
    absentLabels.every(l => strip.chips.includes(l) || strip.text.includes(l)),
    `absent-from-graphs strip renders: ${absentLabels.length} of ${SWEEPS.counts.topics} topics — [${absentLabels.join(', ')}]`, strip);

  // 6) search filters with visible <mark> highlights in both views
  await evaluate(page, () => { const q = document.querySelector('#q'); q.value = 'anxiety'; q.dispatchEvent(new Event('input', { bubbles: true })); });
  const tMark = await until('topics mark', () => evaluate(page, () => {
    const marks = document.querySelectorAll('.tcard mark');
    const cnt = document.querySelector('#tcount')?.textContent || '';
    return marks.length && [...marks].every(m => m.offsetParent !== null) ? { marks: marks.length, cnt } : null;
  }));
  check(!!tMark && /1 of /.test(tMark.cnt), `topics search "anxiety": ${tMark?.marks} visible <mark> highlights, count line narrowed (${tMark?.cnt.slice(0, 40)}…)`, tMark);
  await evaluate(page, () => { const q = document.querySelector('#q'); q.value = ''; q.dispatchEvent(new Event('input', { bubbles: true })); });
  await evaluate(page, id => { location.hash = `#compounds/${id}`; }, CHECK_ID);
  await until('digest open again', () => evaluate(page, () => !!document.querySelector('#digest .ex .tx')));
  await evaluate(page, () => { const q = document.querySelector('#cq'); q.value = 'akathisia'; q.dispatchEvent(new Event('input', { bubbles: true })); });
  const cMark = await until('compound marks', () => evaluate(page, () => {
    const marks = document.querySelectorAll('#digest .ex .tx mark, #clist mark');
    const rows = document.querySelectorAll('#clist .cit').length;
    return marks.length && [...marks].every(m => m.offsetParent !== null) ? { marks: marks.length, rows } : null;
  }));
  check(!!cMark && cMark.rows < N, `compound search "akathisia": ${cMark?.marks} visible <mark> highlights in the digest/list, ${cMark?.rows} rows (< ${N})`, cMark);
  await evaluate(page, () => { const q = document.querySelector('#cq'); q.value = ''; q.dispatchEvent(new Event('input', { bubbles: true })); });
  await delay(120);

  // 7) theme toggle flips data-theme
  const before = await evaluate(page, () => document.documentElement.dataset.theme);
  await evaluate(page, () => document.querySelector('#thm').click());
  const mid = await evaluate(page, () => document.documentElement.dataset.theme);
  await evaluate(page, () => document.querySelector('#thm').click());
  const after = await evaluate(page, () => document.documentElement.dataset.theme);
  check(before !== mid && mid !== after && before === after, `theme toggle works: ${before} → ${mid} → ${after}`, { before, mid, after });

  // 8) zero console errors / exceptions
  check(diags.exceptions.length === 0 && diags.consoleErrors.length === 0, 'zero console errors/exceptions across all loads', diags);

  // 9) zero requests to non-local origins (every logged request URL must be local)
  const nonLocal = requests.filter(u => {
    try { const x = new URL(u); if (['data:', 'blob:', 'about:'].includes(x.protocol)) return false; return !(x.protocol === 'http:' && x.hostname === '127.0.0.1' && x.port === String(PORT)); } catch { return true; }
  });
  check(nonLocal.length === 0, `all ${requests.length} logged requests are local (${BASE}) — zero non-local origins`, nonLocal.slice(0, 5));

  console.log(results.every(r => r.ok) ? 'ALL SWEEPS CHECKS PASSED' : 'SOME CHECKS FAILED');
  await cdp.send('Browser.close').catch(() => {});
  process.exitCode = results.every(r => r.ok) ? 0 : 1;
} finally {
  try { if (child) child.kill(); } catch { }
  server.close();
  await fsp.rm(profile, { recursive: true, force: true }).catch(() => {});
}
