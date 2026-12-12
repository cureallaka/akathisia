#!/usr/bin/env node
/**
 * Browser-only regression checks for the offline akathisia ranking page.
 *
 * From pathways:
 *   node tools/test-rank-browser.mjs [http://127.0.0.1:8765]
 *   node tools/test-rank-browser.mjs --probe   # Chrome/CDP only; no HTTP page
 *
 * Start the static server separately, rooted at vendor-analysis. A full HTTP(S)
 * URL ending in .html is also accepted. No packages, server, interactive browser,
 * source data, or generated page files are created/changed by this test.
 * Its screenshot and validation JSON go to the OS temp directory unless --bank is
 * given; --bank overwrites the banked rank/tolerability-verification.png and
 * rank/tolerability-browser-validation.json (only for re-banking an accepted run;
 * added 2026-10-16 after a failing run overwrote both banked files).
 * CHROME_PATH (or EDGE_PATH) may override browser discovery.
 *
 * Contract: #tabs button[data-k], #fMode (all/direct), #fSort
 * (anti/pro/tolerability), #tb tr[data-id][data-status], one .score-<axis>
 * with numeric data-value per table row, #drH, .wrapT, #thm, #top5,
 * #nosig, .hyp, .derived, #pbox, and window.AKATHISIA_RANK.states.
 *
 * Empty-view fixtures modify ONLY this disposable browser's in-memory data and
 * are restored in finally. Risk baseline invariance and the clinical typing of
 * null observations require separate data/builder tests, not a browser oracle.
 */
import { spawn, spawnSync } from 'node:child_process';
import { access, mkdir, mkdtemp, open, readFile, rm, stat, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { setTimeout as delay } from 'node:timers/promises';
import { randomUUID } from 'node:crypto';

const PATHWAYS = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BANK = process.argv.includes('--bank');
const OUTDIR = BANK ? path.join(PATHWAYS, 'rank') : path.join(tmpdir(), 'vendor-analysis-rank-v2-check');
const SCREENSHOT = path.join(OUTDIR, 'tolerability-verification.png');
const REPORT = path.join(OUTDIR, 'tolerability-browser-validation.json');
const STATES = ['acute', 'tardive', 'withdrawal', 'chronic_persistent'];
const MODES = ['all', 'direct'];
const AXES = ['anti', 'pro', 'tolerability'];
const DEFAULT_BASE = 'http://127.0.0.1:8765';
const TIMEOUT = Number(process.env.RANK_BROWSER_TIMEOUT_MS || 15_000);
const VIEW_TIMEOUT = Math.min(TIMEOUT, 8_000);
const DESKTOP = { width: 2400, height: 1440, deviceScaleFactor: 1, mobile: false };
const abort = new AbortController();
const resources = {};
const started = Date.now();
const summary = {
  test: 'rank-browser', mode: 'regression', status: 'running', url: null, browser: null,
  assertions: 0, combinations: [], scenarios: [], screenshots: [],
  localLinksChecked: 0, externalLinksValidated: 0, disabledAntiRecords: 0,
  cleanup: { browserStopped: false, profileRemoved: false },
  limitations: [
    'UI scores are checked against supplied data, not a historical pro/risk baseline.',
    'Clinical classification of observed null versus missing assessment belongs in data/builder tests.',
  ],
};
const diagnostics = {
  exceptions: [], consoleErrors: [], logErrors: [], failedRequests: [],
  httpErrors: [], warnings: [],
};
let context = 'startup';
let interrupted = null;
let loadEvents = 0;
let pageLoaded = false;
let screenshotSaved = false;

function log(message) { console.log(`[rank-browser] ${message}`); }
function check(condition, message, detail) {
  if (!condition) {
    const suffix = detail === undefined ? '' : `\n${JSON.stringify(detail, null, 2)}`;
    throw new Error(`[${context}] ${message}${suffix}`);
  }
  summary.assertions++;
}
function normalize(value) {
  return String(value ?? '').normalize('NFKC').toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
}
function closeEnough(a, b) {
  return Math.abs(a - b) <= 1e-8 * Math.max(1, Math.abs(a), Math.abs(b));
}
function score(row, axis, mode) { return row[axis + (mode === 'direct' ? '_d' : '')]; }
function anyScore(row, mode) { return AXES.some(axis => score(row, axis, mode) > 0); }
function hashFor(view) { return `#${view.state}.${view.mode}.${view.axis}`; }
function viewName(view) { return `${view.state}/${view.mode}/${view.axis}`; }
function resolvePageURL(argument = DEFAULT_BASE) {
  const url = new URL(argument);
  if (!['http:', 'https:'].includes(url.protocol)) throw new Error('The target must be an HTTP(S) URL.');
  if (!/\.html?$/i.test(url.pathname)) {
    if (!url.pathname.endsWith('/')) url.pathname += '/';
    url.pathname += 'akathisia-rank.html';
  }
  url.hash = '';
  return url.href;
}
function parseArguments() {
  const args = process.argv.slice(2);
  const positional = args.filter(arg => !arg.startsWith('--'));
  const unknown = args.filter(arg => arg.startsWith('--') && !['--help', '--probe', '--bank'].includes(arg));
  if (unknown.length || positional.length > 1) throw new Error(`Unrecognized arguments: ${args.join(' ')}`);
  return { help: args.includes('--help'), probe: args.includes('--probe'), url: resolvePageURL(positional[0]) };
}
async function waitFor(label, predicate, timeout = TIMEOUT) {
  const deadline = Date.now() + timeout;
  let lastError;
  while (Date.now() < deadline) {
    abort.signal.throwIfAborted();
    try {
      const result = await predicate();
      if (result) return result;
    } catch (error) {
      // Execution contexts legitimately disappear during navigation/reload.
      lastError = error;
    }
    await delay(75, undefined, { signal: abort.signal });
  }
  throw new Error(`Timed out waiting for ${label}${lastError ? `: ${lastError.message}` : ''}`);
}
async function settlesWithin(promise, milliseconds) {
  let timer;
  try {
    return await Promise.race([
      promise.then(() => true, () => true),
      new Promise(resolve => { timer = setTimeout(() => resolve(false), milliseconds); }),
    ]);
  } finally { clearTimeout(timer); }
}

// The Node 24 WHATWG WebSocket talks directly to the browser CDP endpoint.
class CDP {
  constructor(socket) {
    this.socket = socket;
    this.nextID = 0;
    this.pending = new Map();
    this.listeners = new Map();
    this.closed = false;
    socket.binaryType = 'arraybuffer';
    socket.addEventListener('message', event => {
      let message;
      try {
        const text = typeof event.data === 'string' ? event.data : Buffer.from(event.data).toString('utf8');
        message = JSON.parse(text);
      } catch (error) { this.rejectPending(error); return; }
      if (message.id !== undefined) {
        const pending = this.pending.get(message.id);
        if (!pending) return;
        clearTimeout(pending.timer);
        this.pending.delete(message.id);
        if (message.error) pending.reject(new Error(`CDP ${pending.method}: ${message.error.message}`));
        else pending.resolve(message.result || {});
        return;
      }
      const key = `${message.sessionId || ''}:${message.method}`;
      for (const listener of this.listeners.get(key) || []) listener(message.params || {});
    });
    socket.addEventListener('close', () => {
      this.closed = true;
      this.rejectPending(new Error('Chrome CDP connection closed'));
    });
    socket.addEventListener('error', event => this.rejectPending(new Error(event.message || 'Chrome WebSocket error')));
  }
  static async connect(url) {
    const socket = new WebSocket(url);
    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => { socket.close(); reject(new Error('CDP WebSocket connection timed out')); }, TIMEOUT);
      const opened = () => { clearTimeout(timer); socket.removeEventListener('error', failed); resolve(); };
      const failed = event => { clearTimeout(timer); socket.removeEventListener('open', opened); reject(new Error(event.message || 'Cannot connect to Chrome')); };
      socket.addEventListener('open', opened, { once: true });
      socket.addEventListener('error', failed, { once: true });
    });
    return new CDP(socket);
  }
  send(method, params = {}, sessionId, timeout = TIMEOUT) {
    if (this.closed || this.socket.readyState !== WebSocket.OPEN) return Promise.reject(new Error(`CDP is closed (${method})`));
    const id = ++this.nextID;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`CDP ${method} timed out after ${timeout}ms`));
      }, timeout);
      this.pending.set(id, { resolve, reject, timer, method });
      try { this.socket.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); }
      catch (error) { clearTimeout(timer); this.pending.delete(id); reject(error); }
    });
  }
  on(method, callback, sessionId) {
    const key = `${sessionId || ''}:${method}`;
    if (!this.listeners.has(key)) this.listeners.set(key, new Set());
    this.listeners.get(key).add(callback);
  }
  session(sessionId) {
    return {
      send: (method, params, timeout) => this.send(method, params, sessionId, timeout),
      on: (method, callback) => this.on(method, callback, sessionId),
    };
  }
  rejectPending(error) {
    for (const pending of this.pending.values()) { clearTimeout(pending.timer); pending.reject(error); }
    this.pending.clear();
  }
  close() {
    this.rejectPending(new Error('Browser test finished'));
    try { this.socket.close(); } catch {}
  }
}

async function findBrowser() {
  const override = process.env.CHROME_PATH || process.env.EDGE_PATH;
  const candidates = override ? [override] : [
    process.env.PROGRAMFILES && path.join(process.env.PROGRAMFILES, 'Google', 'Chrome', 'Application', 'chrome.exe'),
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    process.env.LOCALAPPDATA && path.join(process.env.LOCALAPPDATA, 'Google', 'Chrome', 'Application', 'chrome.exe'),
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
    '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ];
  for (const candidate of [...new Set(candidates.filter(Boolean))]) {
    try { await access(candidate); if ((await stat(candidate)).isFile()) return candidate; } catch {}
  }
  throw new Error(`No Chrome/Edge executable found. Set CHROME_PATH to an existing executable.${override ? ` Override: ${override}` : ''}`);
}
async function startBrowser() {
  check(Number(process.versions.node.split('.')[0]) >= 24 && typeof WebSocket === 'function', 'Node v24+ with built-in WebSocket is required');
  check(Number.isFinite(TIMEOUT) && TIMEOUT >= 1_000 && TIMEOUT <= 120_000, 'RANK_BROWSER_TIMEOUT_MS must be between 1000 and 120000');
  const executable = await findBrowser();
  resources.profile = await mkdtemp(path.join(tmpdir(), 'rank-browser-'));
  resources.stderrPath = path.join(resources.profile, 'chrome-stderr.log');
  resources.stderr = await open(resources.stderrPath, 'a');
  const args = [
    '--headless=new', '--remote-debugging-port=0', '--remote-debugging-address=127.0.0.1',
    `--user-data-dir=${resources.profile}`, '--no-first-run', '--no-default-browser-check',
    '--disable-extensions', '--disable-background-networking', '--disable-component-update',
    '--disable-sync', '--disable-default-apps', '--disable-breakpad', '--disable-crash-reporter',
    '--metrics-recording-only', '--password-store=basic', '--use-mock-keychain', '--noerrdialogs',
    `--window-size=${DESKTOP.width},${DESKTOP.height}`, 'about:blank',
  ];
  resources.child = spawn(executable, args, {
    stdio: ['ignore', 'ignore', resources.stderr.fd], windowsHide: true,
    detached: process.platform !== 'win32',
  });
  resources.childDone = new Promise(resolve => {
    resources.child.once('error', error => { resources.spawnError = error; resolve(); });
    resources.child.once('exit', (code, signal) => { resources.exit = { code, signal }; resolve(); });
  });
  const activePort = await waitFor('Chrome DevToolsActivePort', async () => {
    if (resources.spawnError) throw resources.spawnError;
    if (resources.exit) throw new Error(`Chrome exited before CDP startup (${JSON.stringify(resources.exit)})`);
    let text;
    try { text = await readFile(path.join(resources.profile, 'DevToolsActivePort'), 'utf8'); }
    catch (error) { if (error.code === 'ENOENT') return false; throw error; }
    const [port, endpoint] = text.trim().split(/\r?\n/);
    return /^\d+$/.test(port) && /^\/devtools\/browser\//.test(endpoint || '') ? { port, endpoint } : false;
  });
  resources.cdp = await CDP.connect(`ws://127.0.0.1:${activePort.port}${activePort.endpoint}`);
  const version = await resources.cdp.send('Browser.getVersion');
  resources.browserPIDs = new Set([resources.child.pid]);
  await rememberBrowserProcesses();
  summary.browser = { executable, product: version.product, protocol: version.protocolVersion };
  const { targetId } = await resources.cdp.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await resources.cdp.send('Target.attachToTarget', { targetId, flatten: true });
  resources.page = resources.cdp.session(sessionId);
  installDiagnostics(resources.page);
  await resources.page.send('Page.enable');
  await resources.page.send('Runtime.enable');
  await resources.page.send('Network.enable');
  await resources.page.send('Log.enable');
  await resources.page.send('Network.setCacheDisabled', { cacheDisabled: true });
  await resources.page.send('Emulation.setDeviceMetricsOverride', DESKTOP);
  log(`Fresh ${version.product}; temporary profile; raw CDP connected`);
}
function optionalFavicon(entry) {
  try { return new URL(entry.url).pathname === '/favicon.ico' && (entry.status === 404 || /\b404\b/.test(entry.text || '')); }
  catch { return false; }
}
function recordDiagnostic(kind, entry) {
  const item = { context, ...entry };
  // Record, but do not fail on, Chrome's unsolicited missing default icon.
  if ((kind === 'httpErrors' || kind === 'logErrors') && optionalFavicon(item)) {
    item.ignored = 'optional unsolicited /favicon.ico 404';
  }
  diagnostics[kind].push(item);
}
function installDiagnostics(page) {
  const requests = new Map();
  page.on('Page.loadEventFired', () => { loadEvents++; });
  page.on('Runtime.exceptionThrown', ({ exceptionDetails: d }) => recordDiagnostic('exceptions', {
    text: d.exception?.description || d.exception?.value || d.text,
    url: d.url || d.stackTrace?.callFrames?.[0]?.url, line: (d.lineNumber ?? -1) + 1,
  }));
  page.on('Runtime.consoleAPICalled', event => {
    if (!['error', 'assert', 'warning', 'warn'].includes(event.type)) return;
    const text = (event.args || []).map(arg => typeof arg.value === 'string' ? arg.value :
      arg.value !== undefined ? JSON.stringify(arg.value) : arg.description || arg.type).join(' ');
    recordDiagnostic(['error', 'assert'].includes(event.type) ? 'consoleErrors' : 'warnings', {
      text, url: event.stackTrace?.callFrames?.[0]?.url,
    });
  });
  page.on('Log.entryAdded', ({ entry }) => {
    if (!['error', 'warning'].includes(entry.level)) return;
    recordDiagnostic(entry.level === 'error' ? 'logErrors' : 'warnings', {
      text: entry.text, url: entry.url, source: entry.source,
    });
  });
  page.on('Network.requestWillBeSent', event => requests.set(event.requestId, {
    url: event.request.url, method: event.request.method, type: event.type,
  }));
  page.on('Network.responseReceived', event => {
    if (event.response.status >= 400) recordDiagnostic('httpErrors', {
      url: event.response.url, status: event.response.status, type: event.type,
    });
  });
  page.on('Network.loadingFailed', event => {
    recordDiagnostic('failedRequests', {
      ...requests.get(event.requestId), text: event.errorText,
      canceled: !!event.canceled, blockedReason: event.blockedReason,
    });
    requests.delete(event.requestId);
  });
  page.on('Network.loadingFinished', event => requests.delete(event.requestId));
}
async function evaluate(fn, ...args) {
  abort.signal.throwIfAborted();
  const expression = typeof fn === 'function' ? `(${fn.toString()})(...${JSON.stringify(args)})` : fn;
  const result = await resources.page.send('Runtime.evaluate', {
    expression, returnByValue: true, awaitPromise: true,
  });
  if (result.exceptionDetails) throw new Error(`Page evaluation: ${result.exceptionDetails.exception?.description || result.exceptionDetails.text}`);
  return result.result?.value;
}
async function frames() {
  await evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
}
async function waitReady() {
  await waitFor('ranking data and controls', () => evaluate(() =>
    document.readyState === 'complete' && !!window.AKATHISIA_RANK &&
    !!document.querySelector('#tb') && document.querySelectorAll('#tabs button[data-k]').length === 4));
  pageLoaded = true;
  await frames();
}
async function loadAction(action) {
  const before = loadEvents;
  await action();
  await waitFor('HTTP document load', () => loadEvents > before);
  pageLoaded = true; // Also allow a useful failure PNG for a missing/broken data script.
  await waitReady();
}
async function navigate(url) {
  await loadAction(async () => {
    const result = await resources.page.send('Page.navigate', { url });
    if (result.errorText) throw new Error(`Navigation failed: ${result.errorText}`);
  });
}
async function reload() {
  await loadAction(() => resources.page.send('Page.reload', { ignoreCache: true }));
}
async function reloadAtHash(hash) {
  await evaluate(hash => history.replaceState(null, '', hash), hash);
  await reload();
}
async function click(selector) {
  const point = await evaluate(selector => {
    const el = document.querySelector(selector);
    if (!el) throw new Error(`Missing click target ${selector}`);
    el.scrollIntoView({ block: 'center', inline: 'center' });
    const rect = el.getBoundingClientRect();
    if (!rect.width || !rect.height) throw new Error(`Invisible click target ${selector}`);
    return { x: rect.left + rect.width / 2, y: rect.top + rect.height / 2 };
  }, selector);
  await resources.page.send('Input.dispatchMouseEvent', { type: 'mouseMoved', ...point });
  await resources.page.send('Input.dispatchMouseEvent', { type: 'mousePressed', ...point, button: 'left', clickCount: 1 });
  await resources.page.send('Input.dispatchMouseEvent', { type: 'mouseReleased', ...point, button: 'left', clickCount: 1 });
  await frames();
}
async function select(selector, value) {
  await evaluate((selector, value) => {
    const el = document.querySelector(selector);
    if (!(el instanceof HTMLSelectElement)) throw new Error(`Missing select ${selector}`);
    const option = Array.from(el.options).find(option => option.value === value);
    if (!option || option.disabled) throw new Error(`Unavailable option ${selector}=${value}`);
    if (el.value === value) return;
    el.value = value;
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
  }, selector, value);
  await frames();
}
async function waitView(view) {
  await waitFor(viewName(view), () => evaluate(view => {
    const active = Array.from(document.querySelectorAll('#tabs button[data-k]')).filter(button =>
      button.classList.contains('on') || button.classList.contains('active') || button.getAttribute('aria-selected') === 'true');
    return active.length === 1 && active[0].dataset.k === view.state &&
      document.querySelector('#fMode')?.value === view.mode && document.querySelector('#fSort')?.value === view.axis;
  }, view), VIEW_TIMEOUT);
  await frames();
}
async function uiView(view) {
  await click(`#tabs button[data-k="${view.state}"]`);
  await select('#fMode', view.mode);
  await select('#fSort', view.axis);
  await waitView(view);
}
async function hashView(view) {
  await evaluate(hash => { location.hash = hash; }, hashFor(view));
  await waitView(view);
}
async function readData() { return evaluate(() => window.AKATHISIA_RANK); }

// All DOM extraction stays in this one self-contained browser function.
async function snapshot() {
  return evaluate(() => {
    const $ = selector => document.querySelector(selector);
    const text = el => el?.textContent?.trim() || '';
    const norm = value => String(value ?? '').normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
    const visible = el => !!el && el.getClientRects().length > 0 &&
      getComputedStyle(el).visibility !== 'hidden' && getComputedStyle(el).display !== 'none';
    const link = el => {
      const url = new URL(el.getAttribute('href'), location.href);
      let id;
      try { id = decodeURIComponent(url.hash.slice(1)); } catch { id = null; }
      return { href: el.getAttribute('href'), url: url.href, id, text: text(el), target: el.target, rel: el.rel };
    };
    const header = $('#drH');
    const headerCells = Array.from(header?.parentElement?.cells || []);
    const rows = Array.from(document.querySelectorAll('#tb tr[data-id]')).map(row => {
      const compound = row.querySelector('td.nm') || row.cells[1];
      const compoundLink = compound?.querySelector('a[href]');
      const status = row.getAttribute('data-status');
      const statusNodes = Array.from(compound?.querySelectorAll('*') || []).filter(el =>
        el !== compoundLink && !el.contains(compoundLink) && norm(el.innerText).includes(norm(status)) &&
        !Array.from(el.children).some(child => norm(child.innerText).includes(norm(status))));
      const statusNode = statusNodes.find(visible);
      const driverCell = row.cells[header?.cellIndex ?? row.cells.length - 1];
      const driver = Array.from(driverCell?.querySelectorAll('.dr') || []).find(el =>
        visible(el) && !el.closest('details'));
      return {
        id: row.dataset.id, status, cellCount: row.cells.length,
        rank: text(row.querySelector('td.rk') || row.cells[0]),
        compoundLink: compoundLink ? link(compoundLink) : null,
        compoundText: compound?.innerText || '',
        statusVisible: !!statusNode,
        statusBelowName: !!statusNode && (!compoundLink || statusNode.getBoundingClientRect().top >= compoundLink.getBoundingClientRect().bottom - 3),
        scores: Object.fromEntries(['anti', 'pro', 'tolerability'].map(axis => {
          const matches = row.querySelectorAll(`.score-${axis}`), cell = matches[0];
          const rect = cell?.getBoundingClientRect();
          return [axis, {
            count: matches.length, value: cell?.getAttribute('data-value'),
            text: text(cell?.querySelector('.sc') || cell), visible: visible(cell),
            cellIndex: cell?.closest('td')?.cellIndex,
            left: rect?.left, right: rect?.right,
          }];
        })),
        driver: driver ? { text: text(driver), why: text(driver.querySelector('.w')), quote: text(driver.querySelector('.t')), provenance: text(driver.querySelector('.pv')) } : null,
      };
    });
    const nosig = $('#nosig'), top5 = $('#top5'), wrap = $('.wrapT');
    const empty = $('#tb .empty');
    const wrapStyle = wrap ? getComputedStyle(wrap) : null;
    return {
      url: location.href, hash: location.hash,
      tabs: Array.from(document.querySelectorAll('#tabs button[data-k]')).map(button => ({
        key: button.dataset.k, text: text(button), visible: visible(button),
        active: button.classList.contains('on') || button.classList.contains('active') || button.getAttribute('aria-selected') === 'true',
      })),
      mode: $('#fMode')?.value, axis: $('#fSort')?.value,
      modeOptions: Array.from($('#fMode')?.options || []).map(option => option.value),
      axisOptions: Array.from($('#fSort')?.options || []).map(option => option.value),
      headerText: text(header), headers: headerCells.map(text), rows,
      rawRowCount: document.querySelectorAll('#tb tr').length,
      empty: { visible: visible(empty), text: text(empty), colspan: empty?.colSpan },
      top5: { visible: visible(top5), text: top5?.innerText || '', links: Array.from(top5?.querySelectorAll('a[href]') || []).map(el => ({ ...link(el), score: text(el.querySelector('.sc')) })) },
      nosig: { exists: !!nosig, visible: visible(nosig), open: !!nosig?.open, text: text(nosig), innerText: nosig?.innerText || '', summary: text(nosig?.querySelector('summary')) },
      warnings: ['.hyp', '.derived'].map(selector => ({ selector, visible: visible($(selector)), text: text($(selector)) })),
      paradox: { exists: !!$('#pbox'), visible: visible($('#pbox')), text: text($('#pbox')), links: Array.from($('#pbox')?.querySelectorAll('a[href]') || []).map(link) },
      wrap: wrap ? { clientWidth: wrap.clientWidth, scrollWidth: wrap.scrollWidth, clientHeight: wrap.clientHeight, scrollHeight: wrap.scrollHeight, overflowX: wrapStyle.overflowX, overflowY: wrapStyle.overflowY, scrollLeft: wrap.scrollLeft, scrollTop: wrap.scrollTop } : null,
      theme: document.documentElement.dataset.theme, background: getComputedStyle(document.body).backgroundColor,
      links: Array.from(document.querySelectorAll('a[href]')).map(link),
    };
  });
}

function validateData(data) {
  check(data && typeof data === 'object' && data.states, 'window.AKATHISIA_RANK.states must exist');
  let disabled = 0;
  for (const state of STATES) {
    const st = data.states[state];
    check(st && Array.isArray(st.rows) && Array.isArray(st.nosig), `${state} must have separate rows and nosig arrays`);
    const ids = new Set();
    for (const [ranked, rows] of [[true, st.rows], [false, st.nosig]]) for (const row of rows) {
      check(typeof row.id === 'string' && row.id.length > 0 && !ids.has(row.id), `${state}: IDs must be nonempty and unique across rows/nosig`, row.id);
      ids.add(row.id);
      check(typeof row.status === 'string' && row.status.length > 0, `${state}/${row.id}: state status is required`);
      if (ranked) for (const axis of AXES) for (const suffix of ['', '_d']) {
        const value = row[axis + suffix];
        check(typeof value === 'number' && Number.isFinite(value) && value >= 0, `${state}/${row.id}: ${axis + suffix} must be a finite nonnegative number`, value);
        const drivers = row[`d_${axis}${suffix}`];
        check(Array.isArray(drivers), `${state}/${row.id}: d_${axis}${suffix} must be an array`);
        if (value > 0) check(drivers.length > 0, `${state}/${row.id}: a positive ${axis}${suffix} score has no driver`);
        if (suffix) check(drivers.every(driver => driver.prov === 'direct'), `${state}/${row.id}: direct driver list contains borrowed evidence`, axis);
        if (axis === 'tolerability') for (const driver of drivers) {
          // Use explicit metadata only; do not reclassify clinical prose here.
          const tags = ['at', 'kind', 'type', 'classification'].map(key => normalize(driver[key]));
          const missingTags = ['missing', 'missing assessment', 'unassessed', 'not assessed', 'never assessed', 'not tested'];
          check(!tags.some(tag => missingTags.includes(tag)), `${state}/${row.id}: a missing-assessment driver is explicitly tagged as scored tolerability`);
        }
      }
      if (ranked) check(anyScore(row, 'all'), `${state}/${row.id}: all-mode zero rows belong in nosig`);
      if (!['documented', 'conflicting'].includes(row.status)) {
        disabled++;
        for (const field of ['anti', 'anti_d']) if (ranked || row[field] !== undefined) {
          check(row[field] === 0, `${state}/${row.id}: anti score must be zero for status ${row.status}`, { field, value: row[field] });
        }
      }
    }
  }
  summary.disabledAntiRecords = disabled;
}
function assertCanonicalHash(hash, view) {
  let tokens;
  try { tokens = decodeURIComponent(hash.slice(1)).split('.'); }
  catch { check(false, 'Malformed URL hash', hash); }
  check(tokens[0] === view.state, 'Hash does not preserve selected state', { hash, view });
  check(!tokens.includes('benefit'), 'Canonical hash still writes removed benefit mode', hash);
  const mode = tokens.includes('direct') ? 'direct' : 'all';
  const axis = tokens.find(token => AXES.includes(token)) || 'anti';
  check(mode === view.mode && axis === view.axis, 'Hash does not preserve selected mode/axis', { hash, view });
}
function assertView(snap, data, view, { hash = true, fixture = false } = {}) {
  check(JSON.stringify(snap.tabs.map(tab => tab.key).sort()) === JSON.stringify([...STATES].sort()), 'Exactly four state tabs are required', snap.tabs);
  check(snap.tabs.every(tab => tab.visible && normalize(tab.text).includes(normalize(tab.key))), 'State tab labels must be visible');
  check(snap.tabs.filter(tab => tab.active).length === 1 && snap.tabs.find(tab => tab.active)?.key === view.state, 'Active tab is stale', snap.tabs);
  check(JSON.stringify(snap.modeOptions) === JSON.stringify(MODES), 'Evidence select must contain only all/direct', snap.modeOptions);
  check(JSON.stringify(snap.axisOptions) === JSON.stringify(AXES), 'Rank select must contain anti/pro/tolerability', snap.axisOptions);
  check(snap.mode === view.mode && snap.axis === view.axis, 'Select controls do not reflect current view', { mode: snap.mode, axis: snap.axis, view });
  if (hash) assertCanonicalHash(snap.hash, view);
  check(snap.headers.length === 9, 'Table must have nine columns including separate tolerability', snap.headers);
  const axisLabel = view.axis === 'anti' ? /anti/i : view.axis === 'pro' ? /risk|pro[ -]?(?:akathisia|signal)/i : /tolerab/i;
  check(axisLabel.test(snap.headerText), 'Top-driver heading is on the wrong axis', snap.headerText);
  check(snap.wrap && ['auto', 'scroll'].includes(snap.wrap.overflowX) && ['auto', 'scroll'].includes(snap.wrap.overflowY), '.wrapT must be a scroll area', snap.wrap);
  for (const warning of snap.warnings) check(warning.visible && warning.text.length > 25, `Warning ${warning.selector} is missing or hidden`);

  const st = data.states[view.state];
  const expected = st.rows.filter(row => view.mode === 'all' || anyScore(row, 'direct'));
  const byID = new Map(expected.map(row => [row.id, row]));
  check(snap.rows.length === expected.length && new Set(snap.rows.map(row => row.id)).size === expected.length && snap.rows.every(row => byID.has(row.id)), 'Rendered table IDs do not match this state/evidence filter', { expected: [...byID.keys()], actual: snap.rows.map(row => row.id) });
  check(snap.rawRowCount === (expected.length || 1), 'Unexpected extra or missing table rows', { raw: snap.rawRowCount, expected: expected.length });
  if (!expected.length) {
    check(snap.empty.visible && /no|empty|unavailable/i.test(snap.empty.text), 'Empty table must display a visible explanatory message', snap.empty);
    check(snap.empty.colspan === snap.headers.length, 'Empty message colspan must cover all nine columns', snap.empty);
  } else check(!snap.empty.visible, 'Nonempty table still displays the empty placeholder');

  let previous = Infinity, positiveRank = 0;
  for (const row of snap.rows) {
    const source = byID.get(row.id);
    check(row.cellCount === 9, `${row.id}: expected nine distinct table cells`, row.cellCount);
    check(row.status === source.status, `${row.id}: data-status differs from underlying record state`, { actual: row.status, expected: source.status });
    check(row.statusVisible && row.statusBelowName && normalize(row.compoundText).includes(normalize(source.status)), `${row.id}: state status must be visibly displayed under the compound`, { status: source.status, text: row.compoundText, below: row.statusBelowName });
    check(row.compoundLink?.id === row.id && /\/akathisia-v2\.html$/.test(new URL(row.compoundLink.url).pathname), `${row.id}: compound link must open its evidence record`, row.compoundLink);
    const indices = [];
    for (const axis of AXES) {
      const cell = row.scores[axis];
      const actual = Number(cell.value), wanted = score(source, axis, view.mode);
      check(cell.count === 1 && cell.value !== null && cell.value !== undefined && cell.value.trim() !== '' && Number.isFinite(actual), `${row.id}: .score-${axis} needs a numeric data-value`, cell);
      check(closeEnough(actual, wanted), `${row.id}: ${axis} cell disagrees with supplied ${axis + (view.mode === 'direct' ? '_d' : '')}`, { actual, expected: wanted });
      check(cell.visible, `${row.id}: ${axis} score is hidden`);
      indices.push(cell.cellIndex);
      const displayed = cell.text.replace(/,/g, '').match(/-?\d+(?:\.\d+)?/);
      check(wanted === 0 ? (!displayed || Number(displayed[0]) === 0) : !!displayed && Math.abs(Number(displayed[0]) - wanted) <= 0.500001, `${row.id}: ${axis} visible number is inconsistent with its value`, { text: cell.text, expected: wanted });
      if (axis === 'anti' && !['documented', 'conflicting'].includes(source.status)) check(actual === 0, `${row.id}: disabled anti state shows a positive score`);
    }
    check(new Set(indices).size === 3 && indices.every(Number.isInteger), `${row.id}: anti/pro/tolerability must occupy separate columns`, indices);
    const selected = score(source, view.axis, view.mode);
    check(selected <= previous || closeEnough(selected, previous), 'Rows are not sorted descending by the selected numeric axis', { id: row.id, axis: view.axis, previous, selected });
    previous = selected;
    if (selected > 0) {
      positiveRank++;
      check(Number(row.rank) === positiveRank, `${row.id}: positive selected-axis ranks must be consecutive`, row.rank);
    } else check(/^[—–-]$/.test(row.rank), `${row.id}: a zero selected-axis score must not get a numeric rank`, row.rank);
    const drivers = source[`d_${view.axis}${view.mode === 'direct' ? '_d' : ''}`] || [];
    const driver = selected > 0 ? drivers[0] : null;
    if (driver) {
      check(!!row.driver, `${row.id}: selected-axis top driver is missing`);
      if (driver.why) check(normalize(row.driver.why || row.driver.text).includes(normalize(driver.why)), `${row.id}: wrong top-driver explanation`, { axis: view.axis, expected: driver.why, actual: row.driver });
      if (driver.t) check(normalize(row.driver.quote || row.driver.text).includes(normalize(driver.t)), `${row.id}: wrong top-driver quote`, { axis: view.axis, expected: driver.t, actual: row.driver });
      if (view.mode === 'direct') check(normalize(row.driver.provenance) === 'direct', `${row.id}: direct-only view displays a borrowed top driver`, row.driver);
    } else check(!row.driver, `${row.id}: zero/no-driver selected axis displays a scored driver`, row.driver);
  }

  const positive = snap.rows.filter(row => score(byID.get(row.id), view.axis, view.mode) > 0).slice(0, 5);
  check(snap.top5.visible, '#top5 must remain visible even when there are no positive scores');
  check(JSON.stringify(snap.top5.links.map(link => link.id)) === JSON.stringify(positive.map(row => row.id)), 'Top-five strip must follow positive selected-axis table order', snap.top5);
  snap.top5.links.forEach((link, index) => {
    check(/\/akathisia-v2\.html$/.test(new URL(link.url).pathname), 'Top-five link points to the wrong page', link);
    const numeric = link.score.replace(/,/g, '').match(/\d+(?:\.\d+)?/);
    check(!!numeric && Math.abs(Number(numeric[0]) - score(byID.get(positive[index].id), view.axis, view.mode)) <= 0.500001, 'Top-five score is not on the selected axis', link);
  });
  if (!positive.length) check(/\b(no|none|empty)\b/i.test(snap.top5.text), 'Top-five empty state needs explicit text, not only a heading', snap.top5.text);

  const excluded = view.mode === 'direct' ? st.rows.filter(row => !anyScore(row, 'direct')) : [];
  const noScore = [...st.nosig, ...excluded];
  check(snap.nosig.exists, '#nosig must exist separately from the ranked table');
  if (noScore.length) {
    check(snap.nosig.visible && snap.nosig.summary.length > 0, 'No-scored-evidence list is missing', snap.nosig);
    check(/unranked|not ranked|no .*scor|no .*signal|no .*evidence/i.test(snap.nosig.summary), 'No-scored-evidence summary must clearly mark records unranked', snap.nosig.summary);
    const listText = normalize(snap.nosig.text);
    for (const row of noScore) {
      check(listText.includes(normalize(row.name || row.id)), `${row.id}: no-scored-evidence record disappeared from #nosig`);
      if (row.status) check(listText.includes(normalize(row.status)), `${row.id}: no-scored-evidence state status is missing`, row.status);
    }
  } else check(!snap.nosig.visible, 'Empty no-scored-evidence list should be hidden', snap.nosig);

  const paradox = data.paradox || [];
  check(snap.paradox.exists, '#pbox paradox watchlist must still exist');
  if (paradox.length) {
    check(snap.paradox.visible && /paradox|borrowed/i.test(snap.paradox.text), 'Paradox warning/watchlist is missing');
    for (const item of paradox) check(snap.paradox.links.some(link => link.id === item.id), `${item.id}: paradox watchlist record link is missing`);
  }
  if (!fixture && !summary.combinations.some(item => item.view === viewName(view))) {
    summary.combinations.push({ view: viewName(view), rows: expected.length, positive: snap.rows.filter(row => score(byID.get(row.id), view.axis, view.mode) > 0).length, unranked: noScore.length });
  }
  return snap;
}
async function verifyView(data, view, options) {
  context = viewName(view);
  await waitView(view);
  return assertView(await snapshot(), data, view, options);
}
async function checkAllCombinations(data) {
  for (const state of STATES) for (const mode of MODES) for (const axis of AXES) {
    const view = { state, mode, axis };
    context = viewName(view);
    await uiView(view);
    const snap = await verifyView(data, view);
    log(`PASS ${viewName(view)}: ${snap.rows.length} table rows, ${snap.top5.links.length} top links`);
  }
  check(summary.combinations.length === 24, 'All 4 × 2 × 3 state/filter/axis combinations must be exercised');
}
async function checkHashesAndHistory(data) {
  context = 'hash/history';
  const visits = [
    { state: 'acute', mode: 'all', axis: 'anti' },
    { state: 'tardive', mode: 'direct', axis: 'pro' },
    { state: 'withdrawal', mode: 'all', axis: 'tolerability' },
  ];
  for (const view of visits) { await hashView(view); await verifyView(data, view); }
  context = 'history.back';
  await evaluate(() => history.back());
  await verifyView(data, visits[1]);
  context = 'history.forward';
  await evaluate(() => history.forward());
  await verifyView(data, visits[2]);
  const reloadView = { state: 'chronic_persistent', mode: 'direct', axis: 'tolerability' };
  await uiView(reloadView);
  await verifyView(data, reloadView);
  context = 'canonical hash reload';
  await reload();
  await verifyView(data, reloadView);
  for (const state of STATES) {
    context = `legacy #${state}.benefit`;
    await reloadAtHash(`#${state}.benefit`);
    const view = { state, mode: 'all', axis: 'anti' };
    await verifyView(data, view, { hash: false });
    check(!((await snapshot()).modeOptions.includes('benefit')), 'Legacy benefit hash must not resurrect the removed option');
  }
  context = 'legacy benefit with explicit tolerability axis';
  await reloadAtHash('#withdrawal.benefit.tolerability');
  await verifyView(data, { state: 'withdrawal', mode: 'all', axis: 'tolerability' }, { hash: false });
  // A following real control change must write a valid, non-legacy hash.
  await select('#fSort', 'pro');
  await verifyView(data, { state: 'withdrawal', mode: 'all', axis: 'pro' });
  summary.scenarios.push('hashchange, native back/forward, canonical reload, four legacy benefit hashes');
  log('PASS hashes, back/forward, reload, and legacy benefit mapping');
}
async function checkTheme(data) {
  context = 'theme toggle';
  const view = { state: 'acute', mode: 'all', axis: 'tolerability' };
  await uiView(view);
  const before = await snapshot();
  check(['light', 'dark'].includes(before.theme), 'Theme must start in light or dark mode', before.theme);
  await click('#thm');
  const after = await snapshot();
  check(after.theme === (before.theme === 'dark' ? 'light' : 'dark') && after.background !== before.background, 'Theme toggle did not change both theme and rendered colors', { before: before.theme, after: after.theme });
  await reload();
  const persisted = await verifyView(data, view);
  check(persisted.theme === after.theme, 'Theme choice did not survive reload');
  await click('#thm');
  const restored = await snapshot();
  check(restored.theme === before.theme && restored.background === before.background, 'Second theme toggle did not restore the original appearance');
  summary.scenarios.push('theme toggles and fresh-profile localStorage persistence');
  log('PASS theme toggle and persistence');
}
async function checkScrollingAndLists(data) {
  context = 'scroll area and unranked list';
  let listView;
  for (const state of STATES) {
    if (data.states[state].nosig.length || data.states[state].rows.some(row => !anyScore(row, 'direct'))) {
      listView = { state, mode: 'direct', axis: 'tolerability' };
      break;
    }
  }
  const view = listView || { state: 'acute', mode: 'all', axis: 'tolerability' };
  await uiView(view);
  const before = await verifyView(data, view);
  const after = await evaluate(() => {
    const wrap = document.querySelector('.wrapT');
    wrap.scrollLeft = wrap.scrollWidth;
    wrap.scrollTop = wrap.scrollHeight;
    return { left: wrap.scrollLeft, top: wrap.scrollTop };
  });
  if (before.wrap.scrollWidth > before.wrap.clientWidth + 1) check(after.left > 0, 'Table cannot scroll horizontally');
  if (before.wrap.scrollHeight > before.wrap.clientHeight + 1) check(after.top > 0, 'Table cannot scroll vertically');
  await evaluate(() => { const wrap = document.querySelector('.wrapT'); wrap.scrollTop = 0; wrap.scrollLeft = 0; });
  if (listView) {
    const wasOpen = before.nosig.open;
    if (!wasOpen) await click('#nosig > summary');
    const expanded = await snapshot();
    check(expanded.nosig.open && expanded.nosig.innerText.length > expanded.nosig.summary.length, 'No-scored-evidence details do not expand into a visible list', expanded.nosig);
    if (!wasOpen) await click('#nosig > summary');
    check((await snapshot()).nosig.open === wasOpen, 'No-scored-evidence details do not collapse');
  }
  summary.scenarios.push('table scrolling and expandable no-scored-evidence list');
  log('PASS table scroll area and no-scored-evidence list');
}
async function withFixture(data, state, patch, run) {
  const key = `__rankBrowserFixture_${randomUUID().replaceAll('-', '')}`;
  const fixtureData = { ...data, states: { ...data.states, [state]: { ...data.states[state], ...patch } } };
  await evaluate((key, state, patch) => {
    if (Object.hasOwn(window, key)) throw new Error('Fixture backup name collision');
    window[key] = { state, original: window.AKATHISIA_RANK.states[state] };
    window.AKATHISIA_RANK.states[state] = { ...window[key].original, ...patch };
  }, key, state, patch);
  try { await run(fixtureData); }
  finally {
    await evaluate(key => {
      const backup = window[key];
      if (backup) window.AKATHISIA_RANK.states[backup.state] = backup.original;
      delete window[key];
    }, key);
    // Render from the restored object before leaving the fixture's finally.
    await click(`#tabs button[data-k="${state}"]`);
  }
}
async function checkEmptyRendering(data) {
  const state = 'acute';
  context = 'empty in-memory state fixture';
  await withFixture(data, state, { rows: [], nosig: [] }, async fixtureData => {
    const view = { state, mode: 'all', axis: 'anti' };
    await uiView(view);
    await verifyView(fixtureData, view, { fixture: true });
  });
  const source = STATES.flatMap(key => data.states[key].rows).find(row => row.pro > 0 || row.tolerability > 0);
  check(!!source, 'Need one existing non-anti scored record to exercise a zero selected-axis list');
  const zeroAnti = { ...source, anti: 0, anti_d: 0, d_anti: [], d_anti_d: [] };
  context = 'nonempty table with no positive selected-axis scores';
  await withFixture(data, state, { rows: [zeroAnti], nosig: [] }, async fixtureData => {
    const view = { state, mode: 'all', axis: 'anti' };
    await uiView(view);
    const snap = await verifyView(fixtureData, view, { fixture: true });
    check(snap.rows.length === 1 && snap.top5.links.length === 0, 'Zero-axis fixture must keep its other-axis evidence in the table');
  });
  const directZero = {
    ...source, anti_d: 0, pro_d: 0, tolerability_d: 0,
    d_anti_d: [], d_pro_d: [], d_tolerability_d: [],
  };
  context = 'direct-only empty table with dynamic unranked list';
  await withFixture(data, state, { rows: [directZero], nosig: [] }, async fixtureData => {
    const view = { state, mode: 'direct', axis: 'tolerability' };
    await uiView(view);
    const snap = await verifyView(fixtureData, view, { fixture: true });
    check(snap.rows.length === 0 && snap.nosig.visible, 'Direct-zero record must move to unranked details, not disappear');
    if (!snap.nosig.open) await click('#nosig > summary');
    check(normalize((await snapshot()).nosig.innerText).includes(normalize(source.name || source.id)), 'Dynamic direct-zero list record is not visible when expanded');
  });
  context = 'post-fixture real data reload';
  await reload();
  await uiView({ state, mode: 'all', axis: 'tolerability' });
  await verifyView(data, { state, mode: 'all', axis: 'tolerability' });
  summary.scenarios.push('restored in-memory fixtures: fully empty, zero selected axis, direct-zero unranked');
  log('PASS empty/list rendering; real data restored and reloaded');
}
async function checkLinks(snap, targetURL) {
  context = 'links';
  const origin = new URL(targetURL).origin;
  const local = new Set(), external = new Set();
  for (const link of snap.links) {
    check(!!link.href && !/^(?:javascript|data):/i.test(link.href), 'Link has an empty or unsafe href', link);
    const url = new URL(link.url);
    check(['http:', 'https:'].includes(url.protocol), 'Unexpected link protocol', link);
    check(!['undefined', 'null'].includes(link.id), 'Record link has an undefined/null hash', link);
    if (link.target === '_blank') check(/\bnoopener\b|\bnoreferrer\b/.test(link.rel), 'New-tab link lacks noopener/noreferrer', link);
    url.hash = '';
    if (url.origin === origin) local.add(url.href); else external.add(url.href);
  }
  for (const url of local) {
    let response = await fetch(url, { method: 'HEAD', redirect: 'manual', signal: AbortSignal.timeout(TIMEOUT) });
    if ([405, 501].includes(response.status)) {
      await response.body?.cancel();
      response = await fetch(url, { method: 'GET', redirect: 'manual', signal: AbortSignal.timeout(TIMEOUT) });
    }
    const status = response.status;
    await response.body?.cancel();
    check(status >= 200 && status < 300, 'Same-origin link target is not available (check static-server root)', { url, status });
    summary.localLinksChecked++;
  }
  summary.externalLinksValidated = external.size;
  summary.scenarios.push('record/top-five/watchlist hrefs and same-origin HTTP link targets');
  log(`PASS links: ${local.size} local targets fetched; ${external.size} external URLs validated without visiting`);
}
async function captureDesktop({ failure = false } = {}) {
  if (!resources.page || !pageLoaded) return;
  context = failure ? 'failure screenshot' : 'desktop tolerability screenshot';
  await evaluate(() => {
    window.scrollTo(0, 0);
    const wrap = document.querySelector('.wrapT');
    if (wrap) { wrap.scrollTop = 0; wrap.scrollLeft = 0; }
  });
  await frames();
  const { data } = await resources.page.send('Page.captureScreenshot', {
    format: 'png', fromSurface: true, captureBeyondViewport: false,
  });
  const png = Buffer.from(data, 'base64');
  check(png.subarray(0, 8).equals(Buffer.from([137, 80, 78, 71, 13, 10, 26, 10])), 'Chrome screenshot is not a PNG');
  await mkdir(path.dirname(SCREENSHOT), { recursive: true });
  await writeFile(SCREENSHOT, png);
  screenshotSaved = true;
  summary.screenshots.push({ path: SCREENSHOT, width: DESKTOP.width, height: DESKTOP.height, failure });
  log(`${failure ? 'Failure' : 'Desktop'} PNG: ${SCREENSHOT}`);
}
function assertNoBrowserErrors() {
  context = 'browser diagnostics';
  const fatal = Object.fromEntries(Object.entries(diagnostics).filter(([key]) => key !== 'warnings')
    .map(([key, entries]) => [key, entries.filter(entry => !entry.ignored)]));
  check(Object.values(fatal).every(entries => entries.length === 0), 'Browser reported JS/log/network errors', fatal);
}
async function rememberBrowserProcesses() {
  if (!resources.cdp || resources.cdp.closed) return false;
  // This browser-scoped CDP domain cannot enumerate the user's other Chrome.
  try {
    const { processInfo } = await resources.cdp.send('SystemInfo.getProcessInfo', {}, undefined, 2_000);
    const current = new Set();
    for (const item of processInfo || []) if (Number.isSafeInteger(item.id) && item.id > 0 && item.id !== process.pid) {
      current.add(item.id);
    }
    resources.browserPIDs = current; // Do not retain exited/recyclable PIDs from earlier snapshots.
    return true;
  } catch { return false; } // Root tree remains the fallback if CDP has crashed.
}
function processAlive(pid) {
  try { process.kill(pid, 0); return true; }
  catch (error) { return error.code !== 'ESRCH'; }
}
async function cleanup() {
  const errors = [];
  const freshProcessList = await rememberBrowserProcesses();
  if (!freshProcessList) resources.browserPIDs = new Set();
  let remainingChildren = [];
  if (resources.cdp && !resources.cdp.closed) {
    try { await resources.cdp.send('Browser.close', {}, undefined, 2_000); } catch {}
  }
  if (resources.childDone) await settlesWithin(resources.childDone, 2_500);
  const child = resources.child;
  if (child?.pid && child.exitCode === null && child.signalCode === null && !resources.spawnError) {
    if (process.platform === 'win32') {
      // PID-scoped tree only: never kill chrome.exe/msedge.exe by image name.
      const result = spawnSync('taskkill.exe', ['/PID', String(child.pid), '/T', '/F'], {
        stdio: 'ignore', windowsHide: true, timeout: 5_000,
      });
      if (result.error) errors.push(`Cannot stop launched browser tree: ${result.error.message}`);
    } else {
      try { process.kill(-child.pid, 'SIGTERM'); } catch (error) { if (error.code !== 'ESRCH') errors.push(error.message); }
    }
    if (resources.childDone) await settlesWithin(resources.childDone, 1_500);
    if (child.exitCode === null && child.signalCode === null) {
      try {
        if (process.platform === 'win32') child.kill('SIGKILL');
        else process.kill(-child.pid, 'SIGKILL');
      } catch (error) { if (error.code !== 'ESRCH') errors.push(error.message); }
      if (resources.childDone) await settlesWithin(resources.childDone, 1_500);
    }
  }
  // A crashed root can leave a renderer/utility behind. Only PIDs reported by
  // our private CDP browser instance are eligible; never target a process name.
  if (process.platform === 'win32') {
    const leftovers = [...(resources.browserPIDs || [])].filter(pid => pid !== child?.pid && processAlive(pid));
    if (leftovers.length) {
      const args = leftovers.flatMap(pid => ['/PID', String(pid)]);
      const result = spawnSync('taskkill.exe', [...args, '/T', '/F'], {
        stdio: 'ignore', windowsHide: true, timeout: 5_000,
      });
      if (result.error) errors.push(`Cannot stop private browser child processes: ${result.error.message}`);
      await delay(100);
      const remaining = leftovers.filter(processAlive);
      if (remaining.length) errors.push(`Private browser child PIDs did not exit: ${remaining.join(', ')}`);
    }
  } else if (child?.pid && [...(resources.browserPIDs || [])].some(processAlive)) {
    try { process.kill(-child.pid, 'SIGKILL'); } catch (error) { if (error.code !== 'ESRCH') errors.push(error.message); }
  }
  resources.cdp?.close();
  summary.cleanup.browserStopped = !child || !!resources.spawnError || child.exitCode !== null || child.signalCode !== null;
  if (!summary.cleanup.browserStopped) errors.push('Launched browser did not exit');
  try { await resources.stderr?.close(); } catch (error) { errors.push(`Cannot close browser log: ${error.message}`); }
  if (resources.profile) {
    try {
      await rm(resources.profile, { recursive: true, force: true, maxRetries: 12, retryDelay: 100 });
      summary.cleanup.profileRemoved = true;
    } catch (error) { errors.push(`Cannot remove temporary profile ${resources.profile}: ${error.message}`); }
  } else summary.cleanup.profileRemoved = true;
  return errors;
}

const signalHandlers = new Map();
for (const signal of ['SIGINT', 'SIGTERM', ...(process.platform === 'win32' ? ['SIGBREAK'] : [])]) {
  const handler = () => {
    if (interrupted) return;
    interrupted = signal;
    const error = new Error(`Interrupted by ${signal}`);
    abort.abort(error);
    resources.cdp?.rejectPending(error);
  };
  signalHandlers.set(signal, handler);
  process.on(signal, handler);
}

async function main() {
  let failure;
  try {
    const options = parseArguments();
    if (options.help) {
      console.log('Usage: node tools/test-rank-browser.mjs [http://127.0.0.1:8765 | full-page.html URL] [--probe]\n'
        + 'Start a static server rooted at vendor-analysis separately. --probe opens only about:blank.\n'
        + 'Requires Node v24+ and Chrome/Edge; set CHROME_PATH or EDGE_PATH if needed.\n'
        + 'Screenshot: ' + SCREENSHOT + '\nNo packages are installed and no interactive browser is reused.');
      return;
    }
    summary.url = options.probe ? 'about:blank' : options.url;
    await startBrowser();
    if (options.probe) {
      context = 'isolated about:blank probe';
      check(await evaluate(() => 6 * 7) === 42, 'Raw CDP Runtime.evaluate probe failed');
      summary.scenarios.push('isolated about:blank Chrome/CDP probe; no ranking page requested');
      log('PASS isolated about:blank probe (ranking page was not loaded)');
    } else {
      context = 'initial real HTTP page';
      await navigate(options.url);
      const data = await readData();
      summary.dataGenerated = data?.generated;
      summary.against = data?.against;
      validateData(data);
      assertView(await snapshot(), data, { state: 'acute', mode: 'all', axis: 'anti' }, { hash: false });
      await checkAllCombinations(data);
      await checkHashesAndHistory(data);
      await checkTheme(data);
      await checkScrollingAndLists(data);
      await checkEmptyRendering(data);
      const screenshotView = { state: 'acute', mode: 'all', axis: 'tolerability' };
      await uiView(screenshotView);
      const snap = await verifyView(data, screenshotView);
      if (snap.rows.length) for (const axis of AXES) {
        const cell = snap.rows[0].scores[axis];
        check(cell.left >= 0 && cell.right <= DESKTOP.width, `Desktop screenshot clips the ${axis} score column`, cell);
      }
      await checkLinks(snap, options.url);
      await captureDesktop();
      // Flush final events without navigating away or contacting external sites.
      await frames();
      assertNoBrowserErrors();
    }
    summary.status = 'passed';
  } catch (error) {
    failure = error;
    summary.status = interrupted ? 'interrupted' : 'failed';
    summary.error = error.message;
    console.error(`[rank-browser] FAIL ${error.stack || error}`);
    if (!screenshotSaved && pageLoaded && !interrupted) {
      try { await captureDesktop({ failure: true }); }
      catch (screenshotError) { summary.screenshotError = screenshotError.message; }
    }
    if (!pageLoaded && resources.stderrPath) {
      try {
        const stderr = (await readFile(resources.stderrPath, 'utf8')).trim().slice(-8_000);
        if (stderr) summary.browserStartupLog = stderr;
      } catch {}
    }
  } finally {
    const cleanupErrors = await cleanup();
    if (cleanupErrors.length) {
      summary.cleanup.errors = cleanupErrors;
      summary.status = 'failed';
      failure ||= new Error(cleanupErrors.join('; '));
      console.error(`[rank-browser] CLEANUP FAILED: ${cleanupErrors.join('; ')}`);
    }
    for (const [signal, handler] of signalHandlers) process.removeListener(signal, handler);
    // A help request has no started browser and needs no machine-summary noise.
    if (summary.url !== null) {
      summary.durationMs = Date.now() - started;
      summary.diagnostics = Object.fromEntries(Object.entries(diagnostics).map(([key, entries]) => [key, {
        total: entries.length, ignored: entries.filter(entry => entry.ignored).length,
        ...(entries.length ? { entries: entries.slice(0, 40), truncated: entries.length > 40 } : {}),
      }]));
      if (summary.url !== 'about:blank') {
        try {
          await mkdir(path.dirname(REPORT), { recursive: true });
          await writeFile(REPORT, JSON.stringify(summary, null, 2) + '\n');
          log(`Validation JSON: ${REPORT}`);
        } catch (error) {
          summary.status = 'failed'; summary.reportError = error.message;
          failure ||= error;
          console.error(`[rank-browser] Cannot write validation JSON: ${error.message}`);
        }
      }
      console.log(`RANK_BROWSER_SUMMARY ${JSON.stringify(summary)}`);
      log(`${summary.status.toUpperCase()}: ${summary.combinations.length}/24 combinations, ${summary.assertions} assertions, ${summary.durationMs}ms; browser/profile cleaned=${summary.cleanup.browserStopped && summary.cleanup.profileRemoved}`);
    }
    if (failure || interrupted) process.exitCode = interrupted === 'SIGINT' || interrupted === 'SIGBREAK' ? 130 : interrupted ? 143 : 1;
  }
}

await main();
