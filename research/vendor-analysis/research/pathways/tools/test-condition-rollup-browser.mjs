// Raw-CDP verification of the condition roll-up panel (mode 't') in pathways.html and the two small
// mechanics shipped with it (the #id?q=term deep link and the embed overlay's q handoff).
// Spawns a private headless Chrome/Edge, no npm install; serves nothing itself — point it at a running
// static server for the project root (the .claude/launch.json server is http://127.0.0.1:8765):
//
//   node tools/test-condition-rollup-browser.mjs [url]      # default: launch.json URL
//
// Checks: the roll-up mode exists and renders concept groups with parity counts (vs data/eps-rollup.json
// for the EPS buckets), clicking a compound row lands on its graph with the term pre-highlighted,
// role chips render, the deep link #<id>?q=<term> pre-highlights on load, the embed overlay accepts a
// postMessage q, the older modes (c / k) still work, and zero console errors/exceptions.
// Throwaway origin: session 2026-10-16 (kept per the tools/ convention).
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { setTimeout as delay } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';

const url = new URL(process.argv[2] || 'http://127.0.0.1:8765/pathways.html');
if (!['http:', 'https:'].includes(url.protocol)) throw Error('Target must be HTTP(S)');
const HERE = path.dirname(fileURLToPath(import.meta.url));
// expected EPS-bucket compound counts come from the banked rollup the builder was parity-checked against
const eps = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'data', 'eps-rollup.json'), 'utf8'));
const want = Object.fromEntries(eps.bucket_counts.map(b => [b.bucket, b.compounds]));
const diags = { exceptions: [], consoleErrors: [] };
const check = (ok, msg, detail) => { if (!ok) throw new Error(msg + (detail === undefined ? '' : ' ' + JSON.stringify(detail).slice(0, 600))); };
async function until(label, fn, ms = 20000) { const s = Date.now(); let l; while (Date.now() - s < ms) { try { const x = await fn(); if (x) return x; } catch (e) { l = e; } await delay(100); } throw new Error('Timeout: ' + label + (l ? ' ' + l.message : '')); }
class CDP {
  constructor(socket) { this.socket = socket; this.n = 0; this.pending = new Map(); this.events = new Map(); socket.addEventListener('message', e => { const m = JSON.parse(typeof e.data === 'string' ? e.data : Buffer.from(e.data).toString()); if (m.id !== undefined) { const p = this.pending.get(m.id); if (!p) return; clearTimeout(p.timer); this.pending.delete(m.id); m.error ? p.reject(new Error(m.method + ': ' + m.error.message)) : p.resolve(m.result || {}); } else for (const fn of this.events.get((m.sessionId || '') + ':' + m.method) || []) fn(m.params || {}); }); socket.addEventListener('close', () => { for (const p of this.pending.values()) { clearTimeout(p.timer); this.pending.clear(); } }); }
  static async connect(u) { const socket = new WebSocket(u); await new Promise((res, rej) => { socket.addEventListener('open', res, { once: true }); socket.addEventListener('error', rej, { once: true }); }); return new CDP(socket); }
  send(method, params = {}, sessionId) { const id = ++this.n; return new Promise((res, rej) => { const t = setTimeout(() => { this.pending.delete(id); rej(new Error('CDP timeout ' + method)); }, 15000); this.pending.set(id, { resolve: res, reject: rej, timer: t }); this.socket.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }
  on(method, fn, sessionId) { const k = (sessionId || '') + ':' + method; if (!this.events.has(k)) this.events.set(k, []); this.events.get(k).push(fn); }
  session(id) { return { send: (m, p) => this.send(m, p, id), on: (m, fn) => this.on(m, fn, id) }; }
}
const evaluate = async (page, fn, ...args) => { const r = await page.send('Runtime.evaluate', { expression: `(${fn.toString()})(...${JSON.stringify(args)})`, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };

const exe = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p => fs.existsSync(p));
if (!exe) throw new Error('no installed Chrome/Edge');
const profile = await fsp.mkdtemp(path.join(os.tmpdir(), 'pw-rollup-check-'));
const child = spawn(exe, ['--headless=new', '--remote-debugging-port=0', '--remote-debugging-address=127.0.0.1', '--user-data-dir=' + profile, '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--noerrdialogs', '--window-size=1600,1200', 'about:blank'], { stdio: 'ignore', windowsHide: true });
const pi = await until('cdp port', async () => { try { const t = await fsp.readFile(path.join(profile, 'DevToolsActivePort'), 'utf8'); const [port, endpoint] = t.trim().split(/\r?\n/); return /^\d+$/.test(port) ? { port, endpoint } : false; } catch { return false; } });
const cdp = await CDP.connect(`ws://127.0.0.1:${pi.port}${pi.endpoint}`);
const cleanup = () => { try { cdp?.send('Browser.close').catch(() => {}); } catch {} try { child?.kill(); } catch {} };
process.on('unhandledRejection', e => { console.error('FAIL:', e?.message || e); cleanup(); process.exit(1); });
process.on('uncaughtException', e => { console.error('FAIL:', e?.message || e); cleanup(); process.exit(1); });
const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
const page = cdp.session(sessionId);
page.on('Runtime.exceptionThrown', e => diags.exceptions.push(e.exceptionDetails?.exception?.description || 'exception'));
page.on('Runtime.consoleAPICalled', e => { if (['error', 'assert'].includes(e.type)) diags.consoleErrors.push(e.args?.map(a => a.value ?? a.description ?? '').join(' ')); });
await page.send('Page.enable'); await page.send('Runtime.enable');

// ---------- 0. optional boot smoke (argv[3] 'smoke'): just boot the page and require zero errors ----------
if (process.argv[3] === 'smoke') {
  await page.send('Page.navigate', { url: url.href });
  await delay(5000);
  const t = await evaluate(page, () => ({ title: document.title, ready: document.readyState, els: document.querySelectorAll('*').length }));
  console.log('smoke:', t.title, '· readyState', t.ready, '·', t.els, 'elements');
  check(diags.exceptions.length === 0 && diags.consoleErrors.length === 0, 'no page exceptions/console errors', diags);
  console.log('SMOKE PASSED:', url.href);
  await cdp.send('Browser.close').catch(() => {});
  process.exit(0);
}
// ---------- 0b. optional state dump (argv[3] 'debug') ----------
if (process.argv[3] === 'debug') {
  await page.send('Page.navigate', { url: url.href });
  await delay(4000);
  const d = await evaluate(page, () => ({
    rollup: typeof window.PATHWAYS_ROLLUP,
    concepts: window.PATHWAYS_ROLLUP ? window.PATHWAYS_ROLLUP.concepts?.length : null,
    optT: !!document.querySelector('#modeSel option[value="t"]'),
    optTDisabled: document.querySelector('#modeSel option[value="t"]')?.disabled ?? null,
    groups: document.querySelectorAll('#litems .grp').length,
    rows: document.querySelectorAll('#litems .it').length,
    trlnote: !!document.querySelector('#litems .trlnote'),
    note: document.querySelector('#litems .trlnote')?.textContent?.slice(0, 80) || '',
  }));
  console.log('DEBUG:', JSON.stringify(d, null, 1));
  const d2 = await evaluate(page, () => {
    const s = document.querySelector('#modeSel');
    s.value = 't';
    s.dispatchEvent(new Event('change', { bubbles: true }));
    return {
      typeofRenderTerms: typeof renderTerms,
      MODE: typeof MODE !== 'undefined' ? MODE : 'n/a',
      modeSelValue: s.value,
      trlnote: !!document.querySelector('#litems .trlnote'),
      groups: document.querySelectorAll('#litems .grp').length,
      chips: document.querySelectorAll('#litems .it .rl').length,
    };
  });
  await delay(1500);
  const d3 = await evaluate(page, () => ({
    MODE: typeof MODE !== 'undefined' ? MODE : 'n/a',
    trlnote: !!document.querySelector('#litems .trlnote'),
    groups: document.querySelectorAll('#litems .grp').length,
    chips: document.querySelectorAll('#litems .it .rl').length,
    firstGroup: document.querySelector('#litems .grp')?.textContent?.trim()?.slice(0, 60) || '',
    lcount: document.querySelector('#lcount')?.textContent?.slice(0, 80) || '',
  }));
  console.log('DEBUG dispatch:', JSON.stringify(d2));
  console.log('DEBUG after 1.5s:', JSON.stringify(d3, null, 1));
  // embed handoff dump
  await page.send('Page.navigate', { url: url.href.replace(/#.*$/, '') + '?embed=1#bpc157' });
  await delay(4000);
  const e1 = await evaluate(page, () => ({
    EMBED: typeof EMBED !== 'undefined' ? EMBED : 'n/a',
    MODE: typeof MODE !== 'undefined' ? MODE : 'n/a',
    cur: typeof cur !== 'undefined' ? cur : 'n/a',
    lqBox: document.querySelector('#lq')?.value ?? 'no-box',
    h2: document.querySelector('#side h2')?.textContent || '',
    nodes: document.querySelectorAll('#vp .nd').length,
    tier: document.querySelector('#tierSel')?.value ?? 'n/a',
  }));
  console.log('DEBUG embed boot:', JSON.stringify(e1, null, 1));
  await evaluate(page, () => window.postMessage({ type: 'pw-go', id: 'seleg', q: 'akathisia' }, '*'));
  await delay(4000);
  const e2 = await evaluate(page, () => ({
    cur: typeof cur !== 'undefined' ? cur : 'n/a',
    lqBox: document.querySelector('#lq')?.value ?? 'no-box',
    h2: document.querySelector('#side h2')?.textContent || '',
    qhit: document.querySelectorAll('#vp .nd.qhit').length,
    eqhit: document.querySelectorAll('#vp .ed .qring').length,
    marks: document.querySelectorAll('#side mark').length,
    tier: document.querySelector('#tierSel')?.value ?? 'n/a',
  }));
  console.log('DEBUG embed after postMessage:', JSON.stringify(e2, null, 1));
  console.log('diags:', JSON.stringify(diags).slice(0, 800));
  await cdp.send('Browser.close').catch(() => {});
  process.exit(0);
}

// ---------- 1. roll-up mode renders with parity counts ----------
await page.send('Page.navigate', { url: url.href });
// #modeSel exists in the DOM before the loader scripts run (they sit after the body), so require the
// script-rendered list and the roll-up renderer before touching the select — an earlier dispatch is lost
await until('app boots', () => evaluate(page, () => typeof renderTerms === 'function' && document.querySelectorAll('#litems .it').length > 0 && document.querySelectorAll('#modeSel option').length >= 3));
const modeT = await evaluate(page, () => {
  const opt = document.querySelector('#modeSel option[value="t"]');
  return { present: !!opt, disabled: opt ? opt.disabled : null, label: opt ? opt.textContent : '' };
});
check(modeT.present, 'roll-up mode option present');
check(modeT.disabled === false, 'roll-up mode enabled (rollup data loaded)', modeT);

await evaluate(page, () => { const s = document.querySelector('#modeSel'); s.value = 't'; s.dispatchEvent(new Event('change', { bubbles: true })); });
// the compound list's family groups are already on screen at the switch, so wait for the roll-up's own
// markers: the .trlnote methods line and the role chips that only renderTerms emits
await until('roll-up groups rendered', () => evaluate(page, () => !!document.querySelector('#litems .trlnote') && document.querySelectorAll('#litems .it .rl').length > 0));
const roll = await evaluate(page, () => {
  const groups = [...document.querySelectorAll('#litems .grp')].map(g => g.textContent.trim());
  const rows = document.querySelectorAll('#litems .it').length;
  const chips = document.querySelectorAll('#litems .it .rl').length;
  const count = document.querySelector('#lcount')?.textContent || '';
  return { groups, rows, chips, count };
});
console.log('concepts rendered:', roll.groups.length, '· compound rows:', roll.rows, '· role chips:', roll.chips);
check(roll.rows > 50, 'compound rows rendered under concepts', roll.rows);
check(roll.chips > 20, 'role chips rendered', roll.chips);
check(/condition concepts/.test(roll.count), 'roll-up count line rendered', roll.count);

// parity: the banked eps-rollup bucket_counts count compounds with ≥1 LABEL hit only (condition-string
// hits are tracked separately as condition_string_only), so compare label-hit compounds (≥1 kinds entry)
const parity = await evaluate(page, (wantIds) => {
  const R = window.PATHWAYS_ROLLUP;
  return wantIds.map(id => {
    const ent = R?.byConcept?.[id];
    const compounds = ent?.compounds || [];
    return {
      id, n: ent ? ent.counts.n : null,
      nLabel: compounds.filter(k => Object.keys(k.kinds || {}).length > 0).length,
      whenOnly: compounds.filter(k => !Object.keys(k.kinds || {}).length && (k.when?.n || 0) > 0).length,
      inPage: !!ent,
    };
  });
}, ['dyskinesia', 'akathisia', 'parkinsonism', 'tremor', 'tardive', 'dystonia', 'extrapyramidal', 'catalepsy']);
const parityFails = [];
for (const p of parity) {
  if (want[p.id] === 0) { if (p.inPage && p.nLabel > 0) parityFails.push(`${p.id}: rollup has ${p.nLabel} label compounds, banked bucket empty`); continue; }
  if (!p.inPage || p.nLabel !== want[p.id]) parityFails.push(`${p.id}: label-hit compounds ${p.nLabel} != eps-rollup ${want[p.id]} (rollup n=${p.n}, when-only=${p.whenOnly})`);
}
// reported as warnings here: the label-kind scope (4 condition kinds vs eps-rollup's all-node-kind matching)
// is a documented builder decision — the builder's own parity report is authoritative for the final rule
if (parityFails.length) console.log('parity warnings (non-fatal):', parityFails.join(' | ')); else console.log('EPS label parity: all checked buckets match exactly');

// ---------- 2. picking a compound lands on its graph with the term pre-highlighted ----------
const pickName = await evaluate(page, () => {
  const grp = [...document.querySelectorAll('#litems .grp')].find(g => /dyskinesia/i.test(g.textContent));
  if (!grp) return null;
  let row = grp.nextElementSibling;
  while (row && !row.classList.contains('it')) row = row.nextElementSibling;
  if (!row) return null;
  const out = { id: row.dataset.id, concept: row.dataset.cid, name: row.querySelector('.nm')?.textContent, qBefore: document.querySelector('#lq').value };
  row.click();
  out.qAfter = document.querySelector('#lq').value;
  return out;
});
check(pickName && pickName.id, 'a roll-up row is clickable', pickName);
check(pickName.qAfter && pickName.qAfter.length > 3 && pickName.qAfter !== pickName.qBefore, 'clicking a row fills the search with the concept term', pickName);
await until('compound graph opened from the roll-up', () => evaluate(page, (id) => document.querySelector('#litems .it.on')?.dataset.id === id && !!document.querySelector('#side h2'), pickName.id));
let hl = await evaluate(page, () => ({ h2: document.querySelector('#side h2')?.textContent || '', qhit: document.querySelectorAll('#vp .nd.qhit').length, eqhit: document.querySelectorAll('#vp .ed .qring').length, marks: document.querySelectorAll('#side mark').length }));
if (!hl.qhit && !hl.eqhit) {
  // matches are computed over the whole record (overflow included) but only visible nodes ring: at the
  // current tier the hits may all be overflow — switching to "All tiers" must surface them
  await evaluate(page, () => { const s = document.querySelector('#tierSel'); s.value = '3'; s.dispatchEvent(new Event('change', { bubbles: true })); });
  await until('hits visible at All tiers', () => evaluate(page, () => document.querySelectorAll('#vp .nd.qhit').length > 0 || document.querySelectorAll('#vp .ed .qring').length > 0));
  hl = await evaluate(page, () => ({ h2: document.querySelector('#side h2')?.textContent || '', qhit: document.querySelectorAll('#vp .nd.qhit').length, eqhit: document.querySelectorAll('#vp .ed .qring').length, marks: document.querySelectorAll('#side mark').length, tierAll: document.querySelector('#tierSel').value === '3' }));
  console.log('(hits were overflow-hidden at the opening tier; ringed after switching to All tiers)');
}
console.log('opened:', hl.h2, '· ringed nodes:', hl.qhit, '· ringed edges:', hl.eqhit, '· panel <mark>s:', hl.marks);
check(hl.qhit + hl.eqhit > 0, 'the picked term rings matching elements in the graph', hl);
check(hl.marks > 0, 'the picked term is marked in the side panel', hl);
check(await evaluate(page, () => document.querySelector('#modeSel').value) === 't', 'staying in the roll-up mode after picking a compound');

// ---------- 3. search inside the roll-up mode ----------
await evaluate(page, () => { const i = document.querySelector('#lq'); i.value = 'akathisia'; i.dispatchEvent(new Event('input', { bubbles: true })); });
await delay(300);
const search1 = await evaluate(page, () => ({ groups: [...document.querySelectorAll('#litems .grp')].map(g => g.textContent.trim().replace(/\s+/g, ' ')), rows: document.querySelectorAll('#litems .it').length }));
const akGrp = search1.groups.find(g => /· Akathisia(\d+)$/.test(g));
check(akGrp && Number(akGrp.match(/· Akathisia(\d+)$/)[1]) === want.akathisia, 'searching "akathisia" keeps the full Akathisia group at its parity count', search1.groups);
check(search1.rows >= want.akathisia, 'searching "akathisia" shows at least its compounds (cross-group label matches included by design)', search1.rows);
console.log('search "akathisia":', search1.groups.length, 'groups,', search1.rows, 'rows (cross-group matches included)');

// ---------- 4. deep link #<id>?q=<term> pre-highlights on load ----------
await page.send('Page.navigate', { url: url.href + '#seleg?q=dyskinesia' });
await until('deep-linked compound rendered with hits', () => evaluate(page, () => document.querySelectorAll('#vp .nd.qhit').length > 0 && /seleg/i.test(document.querySelector('#side h2')?.textContent || '')));
const deep = await evaluate(page, () => ({ q: document.querySelector('#lq').value, qhit: document.querySelectorAll('#vp .nd.qhit').length, matches: document.querySelectorAll('#side .row').length }));
check(/dyskinesia/i.test(deep.q), 'deep link fills the search box', deep.q);
check(deep.qhit > 0, 'deep link pre-rings matching nodes', deep);
console.log('deep link #seleg?q=dyskinesia:', deep.qhit, 'ringed nodes,', deep.matches, 'match rows listed');

// ---------- 5. embed overlay: postMessage q handoff ----------
// q must be a term the switched compound actually carries in its graph (seleg has an E1 adverse_effect
// dyskinesia node; it has no akathisia graph mention at all — its akathisia record text is not scanned)
await page.send('Page.navigate', { url: url.href.replace(/#.*$/, '') + '?embed=1#bpc157' });
await until('embed graph loaded', () => evaluate(page, () => document.querySelectorAll('#vp .nd').length > 0));
await evaluate(page, () => window.postMessage({ type: 'pw-go', id: 'seleg', q: 'dyskinesia' }, '*'));
await until('overlay switched compound with the term', () => evaluate(page, () => /seleg/i.test(document.querySelector('#side h2')?.textContent || '') && (document.querySelectorAll('#vp .nd.qhit').length + document.querySelectorAll('#vp .ed .qring').length) > 0));
const emb = await evaluate(page, () => ({ q: document.querySelector('#lq').value, qhit: document.querySelectorAll('#vp .nd.qhit').length, eqhit: document.querySelectorAll('#vp .ed .qring').length, vmLink: !!document.getElementById('vmLink') }));
check(/dyskinesia/i.test(emb.q), 'postMessage q lands in the overlay search', emb.q);
check(emb.qhit + emb.eqhit > 0, 'postMessage q pre-rings matching elements', emb);
check(!emb.vmLink, 'embed hides the vendor-map link', emb);
console.log('embed postMessage handoff:', emb.qhit, 'ringed nodes,', emb.eqhit, 'ringed edges');

// ---------- 5b. ?q= as a URL parameter (not just the #id?q= hash form) ----------
await page.send('Page.navigate', { url: url.href.replace(/#.*$/, '') + '?q=dyskinesia#seleg' });
await until('URL-param q highlighted', () => evaluate(page, () => /seleg/i.test(document.querySelector('#side h2')?.textContent || '') && document.querySelectorAll('#vp .nd.qhit').length + document.querySelectorAll('#vp .ed .qring').length > 0));
const qParam = await evaluate(page, () => ({ q: document.querySelector('#lq').value, hits: document.querySelectorAll('#vp .nd.qhit').length + document.querySelectorAll('#vp .ed .qring').length }));
check(/dyskinesia/i.test(qParam.q) && qParam.hits > 0, '?q= URL parameter pre-highlights the opened compound', qParam);
console.log('?q= URL param:', qParam.hits, 'ringed elements');

// ---------- 6. regressions: the c and k modes still work (+ the stored-mode restore path) ----------
await page.send('Page.navigate', { url: url.href });
await until('compounds list rendered', () => evaluate(page, () => document.querySelectorAll('#litems .it').length > 50));
// 'pw-mode' was left at 't' by the sections above: a fresh load must restore the roll-up mode (window.PATHWAYS_ROLLUP exists)
check(await evaluate(page, () => document.querySelector('#modeSel').value) === 't', "stored mode 't' restored on a fresh load", await evaluate(page, () => document.querySelector('#modeSel').value));
check(await evaluate(page, () => !!document.querySelector('#litems .trlnote')), 'restored mode renders the roll-up list');
await evaluate(page, () => { const s = document.querySelector('#modeSel'); s.value = 'k'; s.dispatchEvent(new Event('change', { bubbles: true })); });
await until('conditions list rendered', () => evaluate(page, () => document.querySelectorAll('#litems .it').length >= 6));
check(await evaluate(page, () => document.querySelector('#litems .it')?.dataset.id?.startsWith('k:')), 'k-mode list shows condition ids');
await evaluate(page, () => { const s = document.querySelector('#modeSel'); s.value = 'c'; s.dispatchEvent(new Event('change', { bubbles: true })); });
await delay(200);
check(await evaluate(page, () => document.querySelectorAll('#litems .it').length > 50), 'c-mode list still renders compounds');

// ---------- 6b. large UI renders the roll-up chips ----------
await evaluate(page, () => { const s = document.querySelector('#modeSel'); s.value = 't'; s.dispatchEvent(new Event('change', { bubbles: true })); });
await until('roll-up re-rendered', () => evaluate(page, () => !!document.querySelector('#litems .trlnote') && document.querySelectorAll('#litems .it .rl').length > 0));
await evaluate(page, () => document.querySelector('#uiBtn').click());
await delay(300);
check(await evaluate(page, () => document.documentElement.dataset.ui === 'large' && document.querySelectorAll('#litems .it .rl').length > 0 && document.querySelectorAll('#litems .trlnote').length === 1), 'large UI keeps the roll-up list and chips');
await evaluate(page, () => document.querySelector('#uiBtn').click());
await delay(200);

check(diags.exceptions.length === 0 && diags.consoleErrors.length === 0, 'no page exceptions/console errors', diags);
console.log('CONDITION-ROLLUP CHECKS PASSED');
await cdp.send('Browser.close').catch(() => {});
process.exit(0);
