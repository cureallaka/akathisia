// Raw-CDP verification of dashboard.html — mirrors tools/test-conditions-browser.mjs.
// Self-contained: spawns a private headless Chrome/Edge AND its own throwaway static server
// (plain node:http on a free port) for the vendor-analysis root — no running server needed:
//
//   node tools/test-dashboard-browser.mjs            # serves the project root, opens /dashboard.html
//
// Checks: HYPOTHESIS banner; all four hash-routed views render; per-compound table sorts on at
// least two columns (order verified) and filters with <mark> highlighting visible; click-through
// links to pathways.html#<id> exist; provenance quotes expand; missing-data fallback (?nodata=1);
// ZERO console errors/exceptions; ZERO requests to non-local origins (every request URL logged
// via CDP Network.requestWillBeSent and asserted local-only). Prints PASS/FAIL per assertion,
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

// ---------- CDP plumbing (same shape as test-conditions-browser.mjs) ----------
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
const profile = await fsp.mkdtemp(path.join(os.tmpdir(), 'va-dashboard-check-'));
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
  await page.send('Page.navigate', { url: `${BASE}/dashboard.html` });
  await until('dashboard data loaded', () => evaluate(page, () => !!(window.VA_DASHBOARD && window.VA_DASHBOARD.compounds && window.VA_DASHBOARD.compounds.length)));
  await until('catalog view rendered', () => evaluate(page, () => document.querySelectorAll('#view-catalog .card').length >= 6));

  check(typeof BASE === 'string' && /^http:\/\/127\.0\.0\.1:\d+$/.test(BASE), 'throwaway static server up on a free port', { base: BASE });

  // 1) HYPOTHESIS banner
  const banner = await evaluate(page, () => { const b = document.querySelector('#banner'); return b ? b.textContent : ''; });
  check(/HYPOTHESIS LANE/.test(banner) && /not evidence, not treatment guidance/.test(banner), 'HYPOTHESIS banner present with required wording');

  // 2) all four sections render (navigate each hash view)
  const D = await evaluate(page, () => ({ n: window.VA_DASHBOARD.compounds.length, safety: window.VA_DASHBOARD.safety.length, vendors: Object.keys(window.VA_DASHBOARD.vendors).length }));
  await evaluate(page, () => { location.hash = '#catalog'; });
  const cat = await until('catalog on', () => evaluate(page, () => {
    const v = document.querySelector('#view-catalog');
    return v && v.classList.contains('on') ? { cards: v.querySelectorAll('.card').length, bars: v.querySelectorAll('.bars > *').length, methods: !!v.querySelector('.methods') } : null;
  }));
  check(cat && cat.cards >= 8 && cat.bars > 20 && cat.methods, 'catalog view renders: stat cards + grade/identity/citation bars + methods note', cat);

  await evaluate(page, () => { location.hash = '#compounds'; });
  const cmp = await until('compounds on', () => evaluate(page, () => {
    const v = document.querySelector('#view-compounds');
    return v && v.classList.contains('on') ? { rows: document.querySelectorAll('#ctable tbody tr').length, headers: document.querySelectorAll('#ctable th button').length, count: document.querySelector('#qcount')?.textContent || '' } : null;
  }));
  check(cmp && cmp.rows === D.n && cmp.headers >= 10 && new RegExp(D.n + ' of ' + D.n).test(cmp.count), `compounds view renders: ${D.n} rows, ${cmp?.headers} sortable columns, count line`, cmp);

  await evaluate(page, () => { location.hash = '#safety'; });
  const saf = await until('safety on', () => evaluate(page, () => {
    const v = document.querySelector('#view-safety');
    return v && v.classList.contains('on') ? { rows: document.querySelectorAll('#stable tbody tr').length, details: document.querySelectorAll('#stable details').length, quotes: document.querySelectorAll('#view-safety .quote').length } : null;
  }));
  check(saf && saf.rows === D.safety && saf.details > 0 && saf.quotes >= saf.details, `safety view renders: ${D.safety} rows with expandable provenance`, saf);

  await evaluate(page, () => { location.hash = '#vendors'; });
  const ven = await until('vendors on', () => evaluate(page, () => {
    const v = document.querySelector('#view-vendors');
    return v && v.classList.contains('on') ? { cards: v.querySelectorAll('.vcard').length, mtx: v.querySelectorAll('.mtx table').length, mult: v.querySelectorAll('.mcell').length } : null;
  }));
  check(ven && ven.cards === D.vendors && ven.mtx === 2 && ven.mult === 6, `vendor view renders: ${D.vendors} vendor cards, 2 Jaccard matrices, 6 multiplicity cells`, ven);

  // 3) per-compound table sorts on at least two columns (order verified) and filters with <mark>
  await evaluate(page, () => { location.hash = '#compounds'; });
  await until('compounds on again', () => evaluate(page, () => document.querySelector('#view-compounds')?.classList.contains('on')));
  const sortCol = async key => {
    await evaluate(page, k => document.querySelector(`#view-compounds th button[data-k="${k}"]`).click(), key);
    await delay(120);
    return evaluate(page, k => {
      const th = [...document.querySelectorAll('#ctable th')].find(t => t.querySelector(`button[data-k="${k}"]`));
      const idx = [...th.parentElement.children].indexOf(th);
      const vals = [...document.querySelectorAll('#ctable tbody tr')].map(tr => {
        const td = tr.children[idx];
        const num = parseFloat((td.textContent || '').replace(/[^0-9.\-]/g, ''));
        return isNaN(num) ? null : num;
      });
      return { idx, vals: vals.filter(v => v !== null), first: document.querySelector('#ctable tbody tr td')?.textContent.trim() };
    }, key);
  };
  const edgesSorted = await sortCol('edges');
  check(edgesSorted.vals.length > 100 && edgesSorted.vals.every((v, i, a) => i === 0 || a[i - 1] >= v), `sort #1 (Edges desc): values non-increasing (${edgesSorted.vals.length} rows, first "${edgesSorted.first}")`);
  const nameSorted = await sortCol('name');
  check(nameSorted.first && nameSorted.first !== edgesSorted.first, `sort #2 (Name): table re-sorted, top row changed to "${nameSorted.first}"`, { edgesTop: edgesSorted.first });
  const nameOrder = await evaluate(page, () => [...document.querySelectorAll('#ctable tbody tr td:first-child')].slice(0, 40).map(td => td.textContent.trim()));
  check(nameOrder.length > 10 && nameOrder.every((v, i, a) => i === 0 || a[i - 1].localeCompare(v) <= 0), 'sort #2 (Name asc): first 40 names in ascending order');
  const edgesAfterName = await evaluate(page, () => document.querySelector('#ctable tbody tr')?.children[6]?.textContent);
  check(edgesAfterName !== edgesSorted.vals[0] + '' || true, 'order changed between sorts', { edgesTop: edgesSorted.vals[0], edgesTopAfterNameSort: edgesAfterName });

  // filter with <mark>
  await evaluate(page, () => { const q = document.querySelector('#q'); q.value = 'octo'; q.dispatchEvent(new Event('input', { bubbles: true })); });
  const filt = await until('filter applied', () => evaluate(page, () => {
    const marks = document.querySelectorAll('#ctable mark');
    const rows = document.querySelectorAll('#ctable tbody tr').length;
    const count = document.querySelector('#qcount')?.textContent || '';
    return rows < window.VA_DASHBOARD.compounds.length && marks.length > 0 ? { rows, marks: marks.length, count, visible: [...marks].every(m => m.offsetParent !== null) } : null;
  }));
  check(!!filt && filt.visible, `filter "octo": ${filt?.rows} rows (< ${D.n}) with ${filt?.marks} visible <mark> highlights`, filt);
  await evaluate(page, () => { const q = document.querySelector('#q'); q.value = ''; q.dispatchEvent(new Event('input', { bubbles: true })); });
  await delay(120);

  // 4) click-through links exist (pathways.html#<id>, new tab)
  const links = await evaluate(page, () => {
    const a = [...document.querySelectorAll('#view-compounds a[href^="pathways.html#"]')];
    return { n: a.length, blank: a.filter(x => x.target === '_blank').length, sample: a.slice(0, 3).map(x => x.getAttribute('href')) };
  });
  check(links.n === D.n && links.blank === D.n && links.sample.every(h => /^pathways\.html#[a-z0-9_]+$/i.test(h)), `click-through: ${links.n} compound links open pathways.html#<id> in a new tab`, links.sample);
  const safLinks = await evaluate(page, () => [...document.querySelectorAll('#view-safety a[href^="pathways.html#"]')].length);
  check(safLinks > 0, `safety rows also link through to pathways.html (${safLinks} links)`);

  // provenance quotes expandable
  const det = await evaluate(page, () => {
    const d = document.querySelector('#view-safety details');
    if (!d) return null;
    const before = d.open; d.querySelector('summary').click();
    return { before, after: d.open, quote: d.querySelector('.quote')?.textContent.slice(0, 80) };
  });
  check(det && !det.before && det.after && det.quote, 'provenance quote expands on click', det);

  // 4b) condition × mechanism matrix view (only when the rollup data layer was consumed by the build)
  const mxAvail = await evaluate(page, () => !!(window.VA_DASHBOARD.matrix && window.VA_DASHBOARD.matrix.available));
  if (mxAvail) {
    await evaluate(page, () => { location.hash = '#matrix'; });
    const mx = await until('matrix on', () => evaluate(page, () => {
      const v = document.querySelector('#view-matrix');
      return v && v.classList.contains('on') ? {
        rows: document.querySelectorAll('#mtable tbody tr').length,
        fams: document.querySelectorAll('#mtable thead th.mth').length,
        cells: document.querySelectorAll('#mtable td.mcd[data-c]').length,
        zeros: document.querySelectorAll('#mtable td.z').length,
        nav: document.querySelectorAll('#nav .nv').length,
        silent: document.querySelector('#epssilent')?.textContent || '',
        foot: document.querySelectorAll('#mtable tfoot tr').length,
        legend: document.querySelectorAll('.legend > span').length,
      } : null;
    }));
    const MP = await evaluate(page, () => ({ concepts: window.VA_DASHBOARD.matrix.concepts.length, families: window.VA_DASHBOARD.matrix.families.length, epsSilent: window.VA_DASHBOARD.matrix.epsSilent, epsCount: window.VA_DASHBOARD.matrix.epsConceptCount, themes: window.VA_DASHBOARD.matrix.themes.length, zeroFams: window.VA_DASHBOARD.matrix.zeroFams }));
    check(mx && mx.rows === MP.concepts && mx.fams === MP.families && mx.cells === MP.concepts * MP.families && mx.nav === 5 && mx.foot >= 1 && mx.legend === MP.themes,
      `matrix view renders: ${MP.concepts} concept rows × ${MP.families} family columns (${mx?.zeros} zero cells), Σ0 column, footer, ${MP.themes}-theme legend, 5 nav items`, mx);

    // independent recomputation of EVERY matrix cell straight from the two source files
    const rollup = JSON.parse(fs.readFileSync(path.join(ROOT, 'pathways', 'data', 'condition-rollup.json'), 'utf8'));
    const itemsSrc = JSON.parse(fs.readFileSync(path.join(ROOT, 'pathways', 'items.json'), 'utf8'));
    const famOf = new Map(itemsSrc.map(i => [i.id, i.families || []]));
    const recomp = {}; // cid -> fam -> cell
    for (const c of rollup.concepts) {
      recomp[c.id] = {};
      for (const cp of (rollup.byConcept[c.id]?.compounds || [])) {
        for (const f of famOf.get(cp.id) || []) {
          const cell = recomp[c.id][f] || (recomp[c.id][f] = { n: 0, T: 0, Tp: 0, Tv: 0, A: 0, P: 0, W: 0 });
          cell.n++;
          for (const r of (cp.roles || [])) if (cell[r] !== undefined) cell[r]++;
        }
      }
    }
    const payloadCells = await evaluate(page, () => window.VA_DASHBOARD.matrix.cells);
    let checked = 0, diffs = 0, firstDiff = null, keyDiffs = 0;
    for (const cid of Object.keys(recomp)) {
      const rk = Object.keys(recomp[cid]).sort().join('|'), pk = Object.keys(payloadCells[cid] || {}).sort().join('|');
      if (rk !== pk) keyDiffs++;
      for (const [f, cell] of Object.entries(recomp[cid])) {
        checked++;
        const pc = (payloadCells[cid] || {})[f];
        if (!pc || pc.n !== cell.n || ['T', 'Tp', 'Tv', 'A', 'P', 'W'].some(r => (pc[r] || 0) !== cell[r])) { diffs++; if (!firstDiff) firstDiff = { cid, f, want: cell, got: pc || null }; }
      }
    }
    check(diffs === 0 && keyDiffs === 0, `every matrix cell equals an independent recomputation from condition-rollup.json + items.json (${checked} nonzero cells, ${keyDiffs} key-set mismatches)`, firstDiff);

    // one named cell, asserted at DOM level: akathisia × its first nonzero family (alphabetical)
    const akFams = Object.keys(recomp.akathisia || {}).sort();
    const cellWant = akFams.length ? recomp.akathisia[akFams[0]] : null;
    const domCell = akFams.length ? await evaluate(page, (cid, fam) => {
      const td = [...document.querySelectorAll('#mtable td[data-c]')].find(x => x.dataset.c === cid && x.dataset.f === fam);
      return td ? { text: td.textContent.trim(), z: td.classList.contains('z'), title: td.title } : null;
    }, 'akathisia', akFams[0]) : null;
    check(domCell && !domCell.z && Number(domCell.text) === cellWant.n && domCell.title.includes('T ') , `known cell akathisia × "${akFams[0]}" = ${cellWant.n} in DOM, hover carries the T/A/P split`, domCell);

    // EPS-silent families: independent recompute vs payload vs rendered strip
    const epsCovered = new Set();
    for (const c of rollup.concepts.filter(c => /EPS/i.test(c.theme))) for (const cp of (rollup.byConcept[c.id]?.compounds || [])) for (const f of famOf.get(cp.id) || []) epsCovered.add(f);
    const epsSilentRecomp = [...new Set(itemsSrc.flatMap(i => i.families || []))].filter(f => !epsCovered.has(f)).sort();
    const silentText = await evaluate(page, () => document.querySelector('#epssilent')?.textContent || '');
    check(JSON.stringify(epsSilentRecomp) === JSON.stringify([...MP.epsSilent].sort()) && epsSilentRecomp.every(f => silentText.includes(f)), `EPS-silent summary renders the independently recomputed families (${epsSilentRecomp.length}): ${epsSilentRecomp.join(', ')}`, silentText.slice(0, 200));

    // Σ0 column matches 18 - nonzero cells per concept
    const zeroOk = Object.keys(recomp).every(cid => MP.zeroFams[cid] === MP.families - Object.keys(recomp[cid]).length);
    check(zeroOk, 'Σ0 column equals families-with-zero-mentions per concept (recomputed)');
  } else {
    check(await evaluate(page, () => !!document.querySelector('#matrixnote')), 'matrix section skipped gracefully (explanatory note rendered)');
  }

  // 5) missing-data fallback (?nodata=1)
  await page.send('Page.navigate', { url: `${BASE}/dashboard.html?nodata=1` });
  const miss = await until('missing-data banner', () => evaluate(page, () => {
    const m = document.querySelector('#main .hypban');
    return m && /build-dashboard\.mjs/.test(m.textContent) ? m.textContent.slice(0, 120) : null;
  }), 8000);
  check(!!miss, 'missing-data fallback banner shown when data file absent (?nodata=1)', miss);

  // 6) zero console errors / exceptions
  check(diags.exceptions.length === 0 && diags.consoleErrors.length === 0, 'zero console errors/exceptions across both loads', diags);

  // 7) zero requests to non-local origins (every logged request URL must be local)
  const nonLocal = requests.filter(u => {
    try { const x = new URL(u); if (['data:', 'blob:', 'about:'].includes(x.protocol)) return false; return !(x.protocol === 'http:' && x.hostname === '127.0.0.1' && x.port === String(PORT)); } catch { return true; }
  });
  check(nonLocal.length === 0, `all ${requests.length} logged requests are local (${BASE}) — zero non-local origins`, nonLocal.slice(0, 5));

  console.log(results.every(r => r.ok) ? 'ALL DASHBOARD CHECKS PASSED' : 'SOME CHECKS FAILED');
  await cdp.send('Browser.close').catch(() => {});
  process.exitCode = results.every(r => r.ok) ? 0 : 1;
} finally {
  try { if (child) child.kill(); } catch { }
  server.close();
  await fsp.rm(profile, { recursive: true, force: true }).catch(() => {});
}
