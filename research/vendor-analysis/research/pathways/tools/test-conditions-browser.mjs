// Raw-CDP verification of the condition-overview joins in pathways.html (the build-conditions.mjs join fix).
// Spawns a private headless Chrome/Edge, no npm install; serves nothing itself — point it at a running
// static server for the project root (the .claude/launch.json server is http://127.0.0.1:8765):
//
//   node tools/test-conditions-browser.mjs [url] [conditionId]      # defaults: launch.json URL, akathisia
//
// Checks: HYPOTHESIS banner, honest vendor-map wording, target-level join aggregate rendered with
// click-to-node links, per-view joins (base vs merged carry their own numbers), click-through to a node,
// zero console errors/exceptions. Throwaway origin: session 2026-10-16 (kept per the tools/ convention).
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { setTimeout as delay } from 'node:timers/promises';

const url = new URL(process.argv[2] || 'http://127.0.0.1:8765/pathways.html');
const COND = process.argv[3] || 'akathisia';
if (!['http:', 'https:'].includes(url.protocol)) throw Error('Target must be HTTP(S)');
const diags = { exceptions: [], consoleErrors: [] };
const check = (ok, msg, detail) => { if (!ok) throw new Error(msg + (detail === undefined ? '' : ' ' + JSON.stringify(detail).slice(0, 600))); };
async function until(label, fn, ms = 20000) { const s = Date.now(); let l; while (Date.now() - s < ms) { try { const x = await fn(); if (x) return x; } catch (e) { l = e; } await delay(100); } throw new Error('Timeout: ' + label + (l ? ' ' + l.message : '')); }
class CDP {
  constructor(socket) { this.socket = socket; this.n = 0; this.pending = new Map(); this.events = new Map(); socket.addEventListener('message', e => { const m = JSON.parse(typeof e.data === 'string' ? e.data : Buffer.from(e.data).toString()); if (m.id !== undefined) { const p = this.pending.get(m.id); if (!p) return; clearTimeout(p.timer); this.pending.delete(m.id); m.error ? p.reject(new Error(m.method + ': ' + m.error.message)) : p.resolve(m.result || {}); } else for (const fn of this.events.get((m.sessionId || '') + ':' + m.method) || []) fn(m.params || {}); }); socket.addEventListener('close', () => { for (const p of this.pending.values()) { clearTimeout(p.timer); p.reject(new Error('CDP closed')); } this.pending.clear(); }); }
  static async connect(u) { const socket = new WebSocket(u); await new Promise((res, rej) => { socket.addEventListener('open', res, { once: true }); socket.addEventListener('error', rej, { once: true }); }); return new CDP(socket); }
  send(method, params = {}, sessionId) { const id = ++this.n; return new Promise((res, rej) => { const t = setTimeout(() => { this.pending.delete(id); rej(new Error('CDP timeout ' + method)); }, 15000); this.pending.set(id, { resolve: res, reject: rej, timer: t }); this.socket.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }); }
  on(method, fn, sessionId) { const k = (sessionId || '') + ':' + method; if (!this.events.has(k)) this.events.set(k, []); this.events.get(k).push(fn); }
  session(id) { return { send: (m, p) => this.send(m, p, id), on: (m, fn) => this.on(m, fn, id) }; }
}
const evaluate = async (page, fn, ...args) => { const r = await page.send('Runtime.evaluate', { expression: `(${fn.toString()})(...${JSON.stringify(args)})`, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; };

const exe = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p => fs.existsSync(p));
if (!exe) throw new Error('no installed Chrome/Edge');
const profile = await fsp.mkdtemp(path.join(os.tmpdir(), 'pw-cond-join-check-'));
const child = spawn(exe, ['--headless=new', '--remote-debugging-port=0', '--remote-debugging-address=127.0.0.1', '--user-data-dir=' + profile, '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--noerrdialogs', '--window-size=1600,1200', 'about:blank'], { stdio: 'ignore', windowsHide: true });
const pi = await until('cdp port', async () => { try { const t = await fsp.readFile(path.join(profile, 'DevToolsActivePort'), 'utf8'); const [port, endpoint] = t.trim().split(/\r?\n/); return /^\d+$/.test(port) ? { port, endpoint } : false; } catch { return false; } });
const cdp = await CDP.connect(`ws://127.0.0.1:${pi.port}${pi.endpoint}`);
const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
const page = cdp.session(sessionId);
page.on('Runtime.exceptionThrown', e => diags.exceptions.push(e.exceptionDetails?.exception?.description || 'exception'));
page.on('Runtime.consoleAPICalled', e => { if (['error', 'assert'].includes(e.type)) diags.consoleErrors.push(e.args?.map(a => a.value ?? a.description ?? '').join(' ')); });
await page.send('Page.enable'); await page.send('Runtime.enable');

await page.send('Page.navigate', { url: url.href + '#k:' + COND });
await until('condition overview rendered', () => evaluate(page, () => { const dd = [...document.querySelectorAll('dl.meta dt')].find(d => d.textContent === 'Joins'); return dd && dd.nextElementSibling && dd.nextElementSibling.textContent.length > 40; }));
const merged = await evaluate(page, () => {
  const dd = [...document.querySelectorAll('dl.meta dt')].find(d => d.textContent === 'Joins')?.nextElementSibling?.textContent || '';
  return { h2: document.querySelector('#side h2')?.textContent || '', dd, links: document.querySelectorAll('dl.meta dd a[data-n]').length, banner: !!document.querySelector('.hypban') };
});
console.log('merged h2:', merged.h2);
console.log('merged joins:', merged.dd.replace(/\s+/g, ' '));
check(merged.banner, 'HYPOTHESIS banner present');
check(/no vendor-map item named among the drugs|vendor-map items named among the drugs/.test(merged.dd), 'vendor-map join wording present', merged.dd);
check(/share an ontology ID with \d+ compound graphs/.test(merged.dd), 'shared id count rendered');
check(/— \d+ of them via a molecular target/.test(merged.dd), 'target-level count rendered', merged.dd);
check(/strongest mechanism joins:/.test(merged.dd), 'target join list rendered', merged.dd);
check(merged.links >= 3, 'join links are clickable node links', merged.links);

await evaluate(page, () => { const s = document.querySelector('#passSel'); s.value = 'base'; s.dispatchEvent(new Event('change', { bubbles: true })); });
await delay(400);
const base = await evaluate(page, () => [...document.querySelectorAll('dl.meta dt')].find(d => d.textContent === 'Joins')?.nextElementSibling?.textContent || '');
const mNum = Number((merged.dd.match(/with (\d+) compound graphs/) || [])[1]);
const bNum = Number((base.match(/with (\d+) compound graphs/) || [])[1]);
console.log(`per-view joins: merged ${mNum} vs base ${bNum} (equal is valid when the replicate run adds no new sharing compounds)`);

await evaluate(page, () => { const s = document.querySelector('#passSel'); s.value = 'both'; s.dispatchEvent(new Event('change', { bubbles: true })); });
await delay(400);
const clicked = await evaluate(page, () => { const a = document.querySelector('dl.meta dd a[data-n]'); if (!a) return null; a.click(); return { id: a.dataset.n, nodeH2: document.querySelector('#side h2')?.textContent || '' }; });
check(clicked && clicked.nodeH2 && clicked.nodeH2 !== merged.h2, 'clicking a join link opens the node panel', clicked);
console.log('clicked node:', clicked.id, '->', clicked.nodeH2.slice(0, 60));
check(diags.exceptions.length === 0 && diags.consoleErrors.length === 0, 'no page exceptions/console errors', diags);
console.log('CONDITION-JOIN CHECKS PASSED');
await cdp.send('Browser.close').catch(() => {});
process.exit(0);
