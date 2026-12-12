// Raw-CDP verification of the "Export ▾" controls added to vendor-map.html and pathways.html — mirrors
// tools/test-dashboard-browser.mjs. Self-contained: spawns a private headless Chrome/Edge AND its own
// throwaway static server (plain node:http on a free port) for the vendor-analysis root — no running server
// needed:
//
//   node tools/test-export-browser.mjs
//
// Checks, vendor-map.html: the new HYPOTHESIS LANE banner renders with the exact project wording; the Export
// menu offers "Export view (CSV)" / "Export view (JSON)"; after a filter state (vendor "vendor c"
// hidden via the toggle, type filter "Products only", search "parkinson") the page-global payload builder
// window.vmExportPayload() returns exactly the expected filtered set — derived independently in this test from
// the page's own state objects (visibleV/typeF/searchQ read back from the page, applied to the P / VENDORS /
// CATS arrays and the pathways/data/terms.js condition labels grabbed out of the sources); counts.rendered /
// counts.exported match; a full row is field-compared; CSV equals an independently built RFC 4180 string and a
// quote+comma note round-trips through a real CSV parse; both menu buttons trigger real downloads
// (Browser.setDownloadBehavior into a temp dir) whose files equal the builder outputs. pathways.html#seleg:
// the export control appears enabled with "Record (JSON)" / "Visible edges (CSV)"; window.pwExportRecord()
// deep-equals the record the page fetched (pathways/data/c/seleg.js, eval'd from disk) and carries the current
// filters; window.pwExportEdgesCsv() has one row per visible edge (VIS.E) with correct fields (spot-checked
// against the record); toggling the tier filter changes the CSV row count accordingly; the control is disabled
// when no record is open (simulated: the viewer always auto-opens the first ready compound with the banked
// data, so the genuinely empty state is reached through the sync function that owns the disabled state).
// ZERO console errors/exceptions; ZERO requests to non-local origins. Prints PASS/FAIL per assertion, exits
// non-zero on any failure.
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

// ---------- expected data, derived from the page sources (same slice-and-eval trick as the other tests) ----------
const grab = (src, name) => { const a = src.indexOf(`const ${name}=[`); const b = src.indexOf("\n];", a); return eval(src.slice(a + name.length + 7, b + 2)); };
const mapSrc = fs.readFileSync(path.join(ROOT, 'vendor-map.html'), 'utf8');
const P = grab(mapSrc, 'P'), VENDORS = grab(mapSrc, 'VENDORS'), CATS = grab(mapSrc, 'CATS');
const termsSrc = fs.readFileSync(path.join(ROOT, 'pathways', 'data', 'terms.js'), 'utf8');
globalThis.window = globalThis;
(0, eval)(termsSrc);
const TERMS = globalThis.window.PATHWAYS_TERMS || {};
const vn = Object.fromEntries(VENDORS.map(v => [v.id, v.n]));
const cn = Object.fromEntries(CATS.map(c => [c.id, c.n]));
const hayOf = p => (p.n + ' ' + (p.m || '')).toLowerCase();
const rowOf = p => ({
  id: p.id, name: p.n,
  kind: p.st ? 'mechanism-class' : 'compound',
  status: p.s,
  pipelineStage: p.st || null,
  unverified: !!p.fl, vendorDesigned: !!p.dg,
  vendors: p.v.split(' ').map(v => vn[v]),
  families: p.c.split(' ').map(c => cn[c]),
  mapNote: p.m || ''
});
// the export rules, re-derived here from the documented semantics (NOT by calling the page's builder):
// visible = vendor intersect + type filter; with a search term the export keeps only named matches
// (name/mechanism text) plus the "In their pathway graphs" group (terms.js condition labels)
function derive(visIds, type, term) {
  const on = new Set(visIds);
  const rendered = P.filter(p => p.v.split(' ').some(v => on.has(v))
    && !(type === 'pipe' && !p.st) && !(type === 'prod' && !!p.st) && !(type === 'flag' && !p.fl));
  const named = p => !!term && hayOf(p).includes(term);
  const deep = p => !!term && !named(p) && typeof TERMS[p.id] === 'string' && TERMS[p.id].split(' | ').some(l => l.includes(term));
  const exported = rendered.filter(p => !term || named(p) || deep(p));
  return { rendered, exported };
}
const cell = v => { const s = String(v == null ? '' : v); return /[",\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
const buildCsv = rows => ['id,name,kind,status,pipeline_stage,unverified,vendor_designed,vendors,families,map_note']
  .concat(rows.map(r => [r.id, r.name, r.kind, r.status, r.pipelineStage || '', r.unverified, r.vendorDesigned, r.vendors.join(';'), r.families.join(';'), r.mapNote].map(cell).join(',')))
  .join('\r\n');
// small RFC 4180 parser (quoted cells, "" escapes, embedded newlines) for the round-trip check
function parseCsv(text) {
  const rows = []; let row = [], cur = '', inQ = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (inQ) { if (c === '"') { if (text[i + 1] === '"') { cur += '"'; i++; } else inQ = false; } else cur += c; }
    else if (c === '"') inQ = true;
    else if (c === ',') { row.push(cur); cur = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(cur); cur = ''; rows.push(row); row = []; }
    else cur += c;
  }
  if (cur !== '' || row.length) { row.push(cur); rows.push(row); }
  return rows;
}
const deepEqual = (a, b) => firstDiff(a, b) === null;
// diagnostic: the first path where two structures differ (for FAIL details)
function firstDiff(a, b, p = '$') {
  if (a === b) return null;
  if (a === null || b === null || typeof a !== 'object' || typeof b !== 'object') return p + ': ' + String(JSON.stringify(a)).slice(0, 80) + ' !== ' + String(JSON.stringify(b)).slice(0, 80);
  if (Array.isArray(a) !== Array.isArray(b)) return p + ': array vs non-array';
  const ka = Object.keys(a), kb = Object.keys(b);
  for (const k of ka) if (!Object.prototype.hasOwnProperty.call(b, k)) return p + '.' + k + ': key only on one side';
  for (const k of kb) if (!Object.prototype.hasOwnProperty.call(a, k)) return p + '.' + k + ': key only on one side';
  for (const k of ka) { const d = firstDiff(a[k], b[k], p + '.' + k); if (d) return d; }
  return null;
}
function evalRecordFile(file) {
  (0, eval)(fs.readFileSync(file, 'utf8'));
  const rec = globalThis.window.PATHWAYS_G && globalThis.window.PATHWAYS_G[path.basename(file, '.js')];
  if (!rec) throw new Error('no record found in ' + file);
  return rec;
}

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
const waitForFile = async (file, ms = 15000) => { const s = Date.now(); while (Date.now() - s < ms) { try { const st = await fsp.stat(file); if (st.size > 0) return true; } catch { } await delay(150); } return false; };

// ---------- browser ----------
const exe = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p => fs.existsSync(p));
if (!exe) throw new Error('no installed Chrome/Edge');
const profile = await fsp.mkdtemp(path.join(os.tmpdir(), 'va-export-check-'));
const dlDir = await fsp.mkdtemp(path.join(os.tmpdir(), 'va-export-dl-'));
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
  await cdp.send('Browser.setDownloadBehavior', { behavior: 'allow', downloadPath: dlDir });

  check(typeof BASE === 'string' && /^http:\/\/127\.0\.0\.1:\d+$/.test(BASE), 'throwaway static server up on a free port', { base: BASE });

  /* ================= vendor-map.html ================= */
  await page.send('Page.navigate', { url: `${BASE}/vendor-map.html` });
  await until('vendor map rendered', () => evaluate(page, () => document.querySelectorAll('#side .row').length >= 6 && !!window.vmExportPayload && !!window.vmExportCsv));

  // 1) HYPOTHESIS banner, exact project wording, one line above the title
  const banner = await evaluate(page, () => { const b = document.querySelector('header .hyp'); return b ? { text: b.textContent, visible: !!(b.offsetWidth || b.getClientRects().length) } : null; });
  check(!!banner && banner.text === 'HYPOTHESIS LANE · literature-derived mechanism map · not evidence, not treatment guidance' && banner.visible,
    'vendor-map HYPOTHESIS banner renders with the exact project wording (pathways.html wording, unaltered)', banner);

  // 2) the Export menu exists with the two options
  const menu = await evaluate(page, () => {
    const b = document.getElementById('expBtn'), p = document.getElementById('expPanel');
    if (!b || !p) return null;
    b.click();
    return { open: p.classList.contains('open'), opts: [...p.querySelectorAll('button')].map(x => x.textContent) };
  });
  check(!!menu && menu.open && menu.opts[0] === 'Export view (CSV)' && menu.opts[1] === 'Export view (JSON)', 'Export menu opens with "Export view (CSV)" and "Export view (JSON)" options', menu);
  await evaluate(page, () => document.getElementById('expBtn').click()); // close it again

  // 3) filter state, driven through the real controls: hide vendor "tg", products-only, search "parkinson"
  await evaluate(page, () => document.getElementById('vendBtn').click());
  await until('vendor panel open', () => evaluate(page, () => document.getElementById('vendPanel').classList.contains('open')));
  await evaluate(page, () => document.querySelector('#vendPanel input[data-vend="tg"]').click());
  await until('vendor tg toggled off', () => evaluate(page, () => visibleV.tg === false));
  await evaluate(page, () => document.getElementById('vendBtn').click());
  await evaluate(page, () => { const s = document.getElementById('typeSel'); s.value = 'prod'; s.dispatchEvent(new Event('change', { bubbles: true })); });
  await evaluate(page, () => { const q = document.getElementById('q'); q.value = 'parkinson'; q.dispatchEvent(new Event('input', { bubbles: true })); });
  const searchOn = await until('search results rendered', () => evaluate(page, () => {
    const k = document.querySelector('#side .k');
    return k && /named match/.test(k.textContent) ? { head: k.textContent } : null;
  }));
  const st = await evaluate(page, () => ({ vis: VENDORS.map(v => !!visibleV[v.id]), type: typeF, search: searchQ }));
  check(st.vis.filter(Boolean).length === VENDORS.length - 1 && st.type === 'prod' && st.search === 'parkinson',
    `filter state applied via the real controls (${searchOn.head}; type ${st.type}; search "${st.search}")`, st);

  // 4) expected set derived INDEPENDENTLY from the page's own state objects + source data
  const visIds = VENDORS.filter((v, i) => st.vis[i]).map(v => v.id);
  const { rendered, exported } = derive(visIds, st.type, st.search);
  const payload = await evaluate(page, () => window.vmExportPayload());
  check(!!payload && payload.exported_from === 'vendor-map.html', 'payload builder exposed as a page global (window.vmExportPayload) and carries exported_from', payload && payload.exported_from);
  check(JSON.stringify(payload.items.map(r => r.id)) === JSON.stringify(exported.map(rowOf).map(r => r.id)),
    `exported row set equals the independently derived filtered set (${payload.items.length} items, P order preserved)`,
    { want: exported.map(p => p.id).length, got: payload.items.map(r => r.id).length });
  check(deepEqual(payload.items, exported.map(rowOf)), 'every exported row deep-equals the independently derived row (manifest field names, display names, full notes)');
  check(deepEqual(payload.filters.vendors_visible, visIds) && payload.filters.type === st.type && payload.filters.search === st.search,
    'JSON meta filters equal the live filter state (vendors_visible ids, type, search term)', payload.filters);
  check(payload.filters.counts.rendered === rendered.length && payload.filters.counts.exported === exported.length,
    `JSON meta counts correct: rendered ${payload.filters.counts.rendered} (vendor+type visible), exported ${payload.filters.counts.exported}`, payload.filters.counts);
  check(!payload.items.some(r => r.id === 'her096' || r.id === 'cbt101'),
    'vendor filter composes with the search set: the two tg-only "parkinson" named matches are excluded while hidden');
  const selegWant = rowOf(P.find(p => p.id === 'seleg'));
  const selegGot = payload.items.find(r => r.id === 'seleg');
  check(deepEqual(selegGot, selegWant), 'seleg row field-complete: name, kind, status, stage, flags, vendor/family display names, full note (quotes intact)', selegGot);

  // 5) CSV: equals an independently built RFC 4180 string; a quote+comma note round-trips through a real parse
  const pageCsv = await evaluate(page, () => window.vmExportCsv());
  check(pageCsv === buildCsv(exported.map(rowOf)), 'page CSV string equals the independently built expected CSV (header + all rows, RFC 4180 quoting)');
  const parsed = parseCsv(pageCsv);
  check(parsed[0].length === 10 && parsed[0][0] === 'id' && parsed[0][9] === 'map_note' && parsed.length - 1 === exported.length,
    `parsed CSV: ${parsed.length - 1} data rows with the 10 expected columns`, parsed[0]);
  const sRow = parsed.find(r => r[0] === 'seleg');
  check(!!sRow && sRow[9] === selegWant.mapNote && /["]/.test(sRow[9]) && sRow[9].includes(','),
    'CSV escaping round-trips: seleg\u2019s note (contains double quotes AND commas) survives parse byte-identical', sRow && sRow[9].slice(0, 80));

  // 6) downloads: both menu buttons materialize real files (Browser.setDownloadBehavior into a temp dir)
  await evaluate(page, () => { window.__dl = { created: 0, revoked: 0 }; const o = URL.createObjectURL.bind(URL), r = URL.revokeObjectURL.bind(URL); URL.createObjectURL = b => { window.__dl.created++; return o(b); }; URL.revokeObjectURL = u => { window.__dl.revoked++; return r(u); }; });
  await evaluate(page, () => document.getElementById('expBtn').click());
  await until('export panel open again', () => evaluate(page, () => document.getElementById('expPanel').classList.contains('open')));
  await evaluate(page, () => document.getElementById('expCsvBtn').click());
  const csvFile = path.join(dlDir, 'vendor-map-view.csv');
  check(await waitForFile(csvFile), 'clicking "Export view (CSV)" triggered a real download (vendor-map-view.csv materialized)');
  if (fs.existsSync(csvFile)) check((await fsp.readFile(csvFile, 'utf8')) === pageCsv, 'downloaded CSV file content equals the page\u2019s own CSV string');
  const createdAfterCsv = await evaluate(page, () => window.__dl.created);
  check(createdAfterCsv === 1, 'Blob/object-URL path exercised exactly once for the CSV (stubbed URL.createObjectURL, pass-through)', createdAfterCsv);
  await evaluate(page, () => document.getElementById('expBtn').click());
  await evaluate(page, () => document.getElementById('expJsonBtn').click());
  const jsonFile = path.join(dlDir, 'vendor-map-view.json');
  check(await waitForFile(jsonFile), 'clicking "Export view (JSON)" triggered a real download (vendor-map-view.json materialized)');
  if (fs.existsSync(jsonFile)) check(deepEqual(JSON.parse(await fsp.readFile(jsonFile, 'utf8')), payload), 'downloaded JSON file deep-equals the payload builder\u2019s output');

  /* ================= pathways.html ================= */
  // 7) no compound explicitly requested: the viewer auto-opens the first ready compound (its long-standing
  //    behavior), so the control is ENABLED; the genuinely record-less state is simulated on the sync function
  await page.send('Page.navigate', { url: `${BASE}/pathways.html` });
  await until('first compound auto-opened', () => evaluate(page, () => !!window.pwExportRecord && !!REC && !!VIS));
  const auto = await evaluate(page, () => ({ open: cur, disabled: document.getElementById('expBtn').disabled, opts: [...document.querySelectorAll('#expPanel button')].map(x => x.textContent) }));
  check(auto && auto.disabled === false && auto.opts[0] === 'Record (JSON)' && auto.opts[1] === 'Visible edges (CSV)',
    `pathways export control appears with both options, enabled (viewer auto-opened "${auto && auto.open}")`, auto);
  await evaluate(page, () => { window.__recSave = REC; REC = null; window.pwSyncExport(); });
  const disWhenEmpty = await evaluate(page, () => document.getElementById('expBtn').disabled);
  await evaluate(page, () => { REC = window.__recSave; window.pwSyncExport(); });
  const enAfterRestore = await evaluate(page, () => document.getElementById('expBtn').disabled);
  check(disWhenEmpty === true && enAfterRestore === false, 'export control is disabled while no record is open, re-enabled when one is (syncExport)', { empty: disWhenEmpty, restored: enAfterRestore });

  // 8) #seleg: record payload deep-equals the record the page fetched (eval'd from disk, overflow included).
  //    Wait for the record to be SETTLED — go() updates cur before the async record load, so an eager poll can
  //    catch the previous compound's record; anchor on the disk record's own compound.primary_id.
  await page.send('Page.navigate', { url: `${BASE}/pathways.html#seleg` });
  const recDisk = evalRecordFile(path.join(ROOT, 'pathways', 'data', 'c', 'seleg.js'));
  const wantId = recDisk.merged.compound.primary_id;
  const vis0 = await until('seleg graph open + settled', () => evaluate(page, pid => window.pwExportRecord && cur === 'seleg' && REC && REC.merged && REC.merged.compound && REC.merged.compound.primary_id === pid && VIS && VIS.E.length > 0 ? { edges: VIS.E.length, nodes: VIS.N.length } : null, wantId));
  const recPayload = await evaluate(page, () => window.pwExportRecord());
  check(recPayload.exported_from === 'pathways.html' && recPayload.compound === 'seleg', 'record payload wrapper: exported_from + compound id', { from: recPayload.exported_from, compound: recPayload.compound });
  check(deepEqual(recPayload.record, recDisk), `record payload deep-equals the loaded record (${Object.keys(recDisk).join('+')} — base/merged, overflow included, nothing re-derived)`);
  const fst = await evaluate(page, () => ({ tier: opts.tier, pass: PASS, ev: opts.ev, dir: DIR, lq: LQ }));
  check(deepEqual(recPayload.filters, { tier: fst.tier, pass: fst.pass, evidence: fst.ev, direction: fst.dir, search: fst.lq || null }), 'record payload filters equal the currently set tier/pass/evidence/direction/search', { want: recPayload.filters, got: fst });

  // 9) visible-edges CSV: read the CSV and the VIS edge count atomically (one evaluate), then verify every
  //    row against the visible edges fetched from the page, and one endpoint against the loaded record
  const es = await evaluate(page, () => ({ csv: window.pwExportEdgesCsv(), n: VIS.E.length, edges: VIS.E.map(e => { const s = VIS.byId.get(e.source), t = VIS.byId.get(e.target); return { source: e.source, sLabel: s.label, sLayer: s.layer, sKind: s.kind, target: e.target, tLabel: t.label, tLayer: t.layer, tKind: t.kind, type: e.type, sign: e.sign, grade: (e.evidence || {}).grade, tier: e.tier || '', via: e.via == null ? null : e.via, quant: e.quant || null, condition: e.condition || null }; }) }));
  const eRows = parseCsv(es.csv);
  check(eRows[0].join(',') === 'source_id,source_label,source_layer,source_kind,target_id,target_label,target_layer,target_kind,type,sign,grade,tier,via_or_quant,conditions', 'edges CSV header matches the spec columns', eRows[0]);
  check(eRows.length - 1 === es.n, `edges CSV row count (${eRows.length - 1}) equals the visible edge count from the page\u2019s own VIS state (${es.n})`);
  const viaOrQuant = e => e.via != null && e.via !== '' && !(Array.isArray(e.via) && !e.via.length)
    ? (Array.isArray(e.via) ? e.via.join(', ') : String(e.via))
    : (e.quant && Object.values(e.quant).some(v => v != null) ? [e.quant.metric, e.quant.value, e.quant.unit].filter(v => v != null).join(' ') : '');
  const conditionsOf = e => { const cd = e.condition; if (!cd || !Object.values(cd).some(v => v != null)) return ''; return [cd.applies_when, cd.route ? 'route: ' + cd.route : '', cd.dose_threshold ? 'dose threshold: ' + cd.dose_threshold : '', cd.dose ? 'dose: ' + (typeof cd.dose === 'object' ? JSON.stringify(cd.dose) : cd.dose) : '', cd.duration ? 'duration: ' + cd.duration : '', cd.population ? 'population: ' + cd.population : ''].filter(Boolean).join(' \u00b7 '); };
  const expRows = es.edges.map(e => [e.source, e.sLabel, String(e.sLayer), e.sKind, e.target, e.tLabel, String(e.tLayer), e.tKind, e.type,
    e.sign == null || e.sign === '' ? 'not stated' : String(e.sign), e.grade ? String(e.grade) : 'not stated', e.tier, viaOrQuant(e), conditionsOf(e)]);
  let badRow = -1;
  for (let i = 0; i < expRows.length; i++) if (eRows[i + 1].join('\u0000') !== expRows[i].join('\u0000')) { badRow = i; break; }
  check(badRow < 0, `all ${expRows.length} CSV data rows equal the rows derived from the page\u2019s own VIS edges (labels/layers/kinds/type/sign/grade/tier/via-or-quant/conditions, "not stated" fallbacks)`, badRow < 0 ? undefined : { i: badRow, want: expRows[badRow], got: eRows[badRow + 1] });
  const findNode = (rec, id) => [...(rec.merged.nodes || []), ...(rec.merged.overflow?.nodes || []), ...(rec.base.nodes || [])].find(n => n.id === id);
  const recNode = findNode(recDisk, es.edges[0].source);
  check(!!recNode && recNode.label === es.edges[0].sLabel && recNode.layer === es.edges[0].sLayer && recNode.kind === es.edges[0].sKind,
    'the spot-checked edge\u2019s endpoint exists in the loaded record with the same label/layer/kind', recNode && { label: recNode.label, layer: recNode.layer, kind: recNode.kind });

  // 10) tier toggle changes the visible-edge set, and the CSV follows
  await evaluate(page, () => { const s = document.querySelector('#tierSel'); s.value = '1'; s.dispatchEvent(new Event('change', { bubbles: true })); });
  const vis1 = await until('tier-1 graph rebuilt', () => evaluate(page, n => VIS && VIS.E.length < n && opts.tier === 1 ? { edges: VIS.E.length } : null, es.n));
  const es1 = await evaluate(page, () => ({ csv: window.pwExportEdgesCsv(), n: VIS.E.length }));
  const rows1 = parseCsv(es1.csv);
  check(rows1.length - 1 === es1.n && es1.n < es.n, `tier toggle (All tiers → Primary only): CSV rows drop ${es.n} → ${rows1.length - 1}, matching the recomputed VIS (${es1.n})`, { before: es.n, after: es1.n });
  check(rows1.slice(1).every(r => r[11] === 'primary'), 'every tier-1 CSV row is a primary edge');
  const rec2 = await evaluate(page, () => window.pwExportRecord());
  check(deepEqual(rec2.record, recDisk) && rec2.filters.tier === 1, 'after the tier toggle the record payload still deep-equals the loaded record and reports tier 1');

  // 11) download smoke on this page too
  await evaluate(page, () => { window.__dl2 = { created: 0 }; const o = URL.createObjectURL.bind(URL); URL.createObjectURL = b => { window.__dl2.created++; return o(b); }; });
  await evaluate(page, () => document.getElementById('expBtn').click());
  await evaluate(page, () => document.getElementById('expEdgesBtn').click());
  const edgesFile = path.join(dlDir, 'pathways-seleg-edges.csv');
  check(await waitForFile(edgesFile), 'clicking "Visible edges (CSV)" triggered a real download (pathways-seleg-edges.csv materialized)');
  if (fs.existsSync(edgesFile)) check((await fsp.readFile(edgesFile, 'utf8')) === es1.csv, 'downloaded edges CSV equals the page\u2019s own CSV string');

  // 12) zero console errors / exceptions across all loads
  check(diags.exceptions.length === 0 && diags.consoleErrors.length === 0, 'zero console errors/exceptions across both pages', diags);

  // 13) zero requests to non-local origins (every logged request URL must be local)
  const nonLocal = requests.filter(u => {
    try { const x = new URL(u); if (['data:', 'blob:', 'about:'].includes(x.protocol)) return false; return !(x.protocol === 'http:' && x.hostname === '127.0.0.1' && x.port === String(PORT)); } catch { return true; }
  });
  check(nonLocal.length === 0, `all ${requests.length} logged requests are local (${BASE}) — zero non-local origins`, nonLocal.slice(0, 5));

  console.log(results.every(r => r.ok) ? 'ALL EXPORT CHECKS PASSED' : 'SOME CHECKS FAILED');
  await cdp.send('Browser.close').catch(() => {});
  process.exitCode = results.every(r => r.ok) ? 0 : 1;
} finally {
  try { if (child) child.kill(); } catch { }
  server.close();
  await fsp.rm(profile, { recursive: true, force: true }).catch(() => {});
  await fsp.rm(dlDir, { recursive: true, force: true }).catch(() => {});
}
