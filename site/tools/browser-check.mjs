// Headless browser sweep over the built site, served by tools/serve.mjs with dist/_headers.
//   node tools/browser-check.mjs [--port 8811] [--shots]
// Starts its own server and a headless Chrome (or Edge), drives it over the DevTools
// Protocol (Node's built-in WebSocket; no npm packages) and checks, for every page at
// 320, 390x844 and 1280x800, in light and dark: no console errors, no CSP violations,
// no failed requests, no horizontal scroll, the one dark background. Then: the home gallery
// (cards without JavaScript, the preview window, its Live frame of a viewer, keys), each viewer
// as served (no console errors that the same file does not also log when opened straight from
// disk, no CSP violations, no failed requests), the treatments and research filters (with and
// without JavaScript), no sound API used anywhere, the headers as served, and the removed pages
// redirecting home. Writes screenshots to tools/out/ with --shots (git-ignored). Exit 1 on any failure.

import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, existsSync, rmSync, mkdtempSync } from "node:fs";
import { join, dirname } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath, pathToFileURL } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const OUT = join(ROOT, "tools", "out");
const argv = process.argv.slice(2);
const opt = (n, d) => { const i = argv.indexOf(n); return i >= 0 ? argv[i + 1] : d; };
const PORT = Number(opt("--port", 8811));
const DBG = Number(opt("--debug-port", 9341));
const SHOTS = argv.includes("--shots");
const ORIGIN = `http://127.0.0.1:${PORT}`;
const CHROME = [
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
  "/usr/bin/google-chrome", "/usr/bin/chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
].find((p) => existsSync(p));
if (!CHROME) { console.error("No Chrome or Edge found."); process.exit(1); }

const exists = (p) => existsSync(join(ROOT, "dist", p, "index.html"));
const PAGES = ["/", "/treatments/", ...["acute", "chronic", "withdrawal", "tardive", "families"].map((v) => `/treatments/${v}/`).filter(exists),
  "/worse/", "/causes/", "/reports/", ...["/reports/mirtazapine/", "/reports/aripiprazole/", "/reports/gaba/"].filter(exists),
  "/method/", "/research/", "/no-such-page/"];
const VIEWERS = ["/viewers/brainmap/", "/viewers/engine/", "/viewers/census/", "/viewers/schema/#src=both&v=map", "/viewers/vendormap/", "/viewers/evidence/"];
const REMOVED = ["about", "help", "card", "for-families", "what-it-is", "what-to-do", "clinicians", "free", "doctor-note", "calm"];
const VIEWS = [{ w: 320, h: 720, mobile: true }, { w: 390, h: 844, mobile: true }, { w: 1280, h: 800, mobile: false }];
const SCHEMES = ["light", "dark"]; // the site has one (dark) scheme: both must render it
const BG = "rgb(13, 15, 20)";

const failures = [];
const fail = (m) => { failures.push(m); console.log("  FAIL " + m); };
// Messages that are expected, listed once at the end, and not failures. The Permissions-Policy
// names two features current Chrome no longer knows (FLoC and Topics are gone), so Chrome logs
// an error for each on every page. See README, "Known console messages".
const KNOWN = [/Error with Permissions-Policy header: Unrecognized feature: '(interest-cohort|browsing-topics)'/];
const known = new Map();
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
mkdirSync(OUT, { recursive: true });

// ---------- processes ----------
const server = spawn(process.execPath, [join(ROOT, "tools", "serve.mjs"), String(PORT)], { stdio: "ignore" });
const profile = mkdtempSync(join(tmpdir(), "aka-chrome-"));
const chrome = spawn(CHROME, ["--headless=new", `--remote-debugging-port=${DBG}`, `--user-data-dir=${profile}`,
  "--no-first-run", "--no-default-browser-check", "--disable-extensions", "--mute-audio", "--allow-file-access-from-files", "about:blank"], { stdio: "ignore" });
function cleanup() {
  try { chrome.kill(); } catch { /* gone */ }
  try { server.kill(); } catch { /* gone */ }
  setTimeout(() => { try { rmSync(profile, { recursive: true, force: true }); } catch { /* locked */ } }, 500);
}
process.on("exit", cleanup);

async function waitFor(url, tries = 60) {
  for (let i = 0; i < tries; i++) {
    try { const r = await fetch(url); if (r.ok) return r; } catch { /* not yet */ }
    await sleep(200);
  }
  throw new Error(`timed out waiting for ${url}`);
}

// ---------- CDP ----------
let ws, nextId = 1;
const pending = new Map();
const listeners = [];
function send(method, params = {}, sessionId) {
  const id = nextId++;
  ws.send(JSON.stringify({ id, method, params, sessionId }));
  return new Promise((resolve, reject) => {
    pending.set(id, { resolve, reject, method });
    setTimeout(() => { if (pending.has(id)) { pending.delete(id); reject(new Error(`timeout: ${method}`)); } }, 60000);
  });
}
function on(fn) { listeners.push(fn); }
function once(pred, ms = 60000) {
  return new Promise((resolve, reject) => {
    const fn = (m) => { if (pred(m)) { listeners.splice(listeners.indexOf(fn), 1); resolve(m); } };
    listeners.push(fn);
    setTimeout(() => { const i = listeners.indexOf(fn); if (i >= 0) { listeners.splice(i, 1); reject(new Error("event timeout")); } }, ms);
  });
}

async function main() {
  await waitFor(`${ORIGIN}/`);
  const ver = await (await waitFor(`http://127.0.0.1:${DBG}/json/version`)).json();
  ws = new WebSocket(ver.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const p = pending.get(m.id); pending.delete(m.id);
      m.error ? p.reject(new Error(`${p.method}: ${m.error.message}`)) : p.resolve(m.result);
    } else for (const fn of [...listeners]) fn(m);
  };

  const { targetId } = await send("Target.createTarget", { url: "about:blank" });
  const { sessionId: S } = await send("Target.attachToTarget", { targetId, flatten: true });
  const s = (method, params) => send(method, params, S);
  await s("Page.enable"); await s("Runtime.enable"); await s("Log.enable"); await s("Network.enable");

  // Record problems the page reports (and frames inside it: same session).
  let problems = [];
  let local = false; // true while a viewer is opened straight from disk (the baseline)
  on((m) => {
    if (m.sessionId !== S) return;
    if (m.method === "Runtime.exceptionThrown") problems.push("exception: " + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
    if (m.method === "Runtime.consoleAPICalled" && (m.params.type === "error" || m.params.type === "warning")) problems.push(`console.${m.params.type}: ` + m.params.args.map((a) => a.value ?? a.description).join(" "));
    if (m.method === "Log.entryAdded" && (m.params.entry.level === "error" || m.params.entry.source === "security")) {
      const t = m.params.entry.text || "";
      // The viewers name no icon, so Chrome asks for /favicon.ico, which the site does not have.
      if (!/favicon\.ico/.test(t + (m.params.entry.url || "")) && !(m.params.entry.url || "").endsWith("/no-such-page/")) problems.push(`log(${m.params.entry.source}): ${t}`);
    }
    if (m.method === "Network.loadingFailed" && !m.params.canceled) problems.push("request failed: " + m.params.errorText);
    if (m.method === "Network.responseReceived" && !local) {
      const u = m.params.response.url;
      if (!u.startsWith(ORIGIN) && !u.startsWith("data:")) problems.push("third-party request: " + u);
      if (m.params.response.status >= 400 && !u.endsWith("/no-such-page/") && !u.endsWith("/favicon.ico")) problems.push(`HTTP ${m.params.response.status}: ${u}`);
    }
  });
  // CSP violations, seen from inside the page (CDP-injected, so not itself subject to the CSP).
  await s("Page.addScriptToEvaluateOnNewDocument", { source:
    "window.__csp=[];document.addEventListener('securitypolicyviolation',function(e){window.__csp.push(e.violatedDirective+' '+e.blockedURI)});" +
    "(function(){var A=window.AudioContext;if(!A)return;window.__ac=[];window.__osc=0;window.AudioContext=function(o){var c=new A(o);window.__ac.push(c);var co=c.createOscillator.bind(c);c.createOscillator=function(){window.__osc++;return co()};return c};})();" });

  const evaluate = async (expr) => {
    const r = await s("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error("evaluate: " + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
    return r.result.value;
  };
  const go = async (url, settle = 250) => {
    problems = [];
    await s("Page.navigate", { url: "about:blank" });
    const loaded = once((m) => m.sessionId === S && m.method === "Page.loadEventFired");
    await s("Page.navigate", { url: url.startsWith("/") ? ORIGIN + url : url });
    await loaded;
    await sleep(settle);
  };
  const view = async (v, scheme, extra = []) => {
    await s("Emulation.setDeviceMetricsOverride", { width: v.w, height: v.h, deviceScaleFactor: 1, mobile: v.mobile });
    await s("Emulation.setEmulatedMedia", { media: "", features: [{ name: "prefers-color-scheme", value: scheme }, ...extra] });
  };
  const shot = async (name, full = true) => {
    const r = await s("Page.captureScreenshot", { format: "png", captureBeyondViewport: full });
    writeFileSync(join(OUT, name), Buffer.from(r.data, "base64"));
  };
  const collect = async () => {
    const csp = await evaluate("window.__csp || []").catch(() => []);
    const out = [...problems, ...csp.map((c) => "CSP violation: " + c)];
    problems = [];
    return out;
  };
  const flush = async (label) => {
    for (const p of await collect()) {
      if (KNOWN.some((re) => re.test(p))) { known.set(p, (known.get(p) || 0) + 1); continue; }
      fail(`${label}: ${p}`);
    }
  };
  const key = async (k, code = k, vk = 0) => {
    await s("Input.dispatchKeyEvent", { type: "keyDown", key: k, code, windowsVirtualKeyCode: vk, text: k.length === 1 ? k : undefined });
    await s("Input.dispatchKeyEvent", { type: "keyUp", key: k, code, windowsVirtualKeyCode: vk });
  };

  // ---------- 1. every page, every width, both schemes ----------
  console.log("Pages x widths x schemes");
  for (const scheme of SCHEMES) for (const v of VIEWS) {
    await view(v, scheme);
    for (const path of PAGES) {
      await go(path);
      const label = `${path} ${v.w}px ${scheme}`;
      const m = await evaluate(`(() => {
        const de = document.documentElement;
        const wide = [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > innerWidth + 1 && !e.closest('[hidden]'); }).slice(0, 3).map(e => e.tagName + '.' + e.className);
        return { overflow: de.scrollWidth - de.clientWidth, wide, bg: getComputedStyle(document.body).backgroundColor, h1: document.querySelectorAll('h1').length };
      })()`);
      if (m.overflow > 0) fail(`${label}: horizontal scroll ${m.overflow}px (${m.wide.join(", ")})`);
      if (m.bg !== BG) fail(`${label}: background ${m.bg}, expected the one dark scheme ${BG}`);
      if (m.h1 !== 1) fail(`${label}: ${m.h1} h1 elements`);
      await flush(label);
      if (SHOTS && (v.w !== 320)) await shot(`page-${(path.replace(/\//g, "") || "home")}-${v.w}-${scheme}.png`);
    }
  }

  // 200% zoom at 1280 wide is a 640px layout viewport.
  await view({ w: 640, h: 400, mobile: false }, "dark");
  for (const path of PAGES) {
    await go(path);
    const o = await evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth");
    if (o > 0) fail(`${path} at 200% zoom: horizontal scroll ${o}px`);
    await flush(`${path} 200% zoom`);
  }

  // ---------- 2. the home gallery ----------
  console.log("Gallery");
  await view({ w: 1280, h: 800, mobile: false }, "dark");
  await s("Emulation.setScriptExecutionDisabled", { value: true });
  await go("/");
  const nojs = await evaluate(`({ cards: [...document.querySelectorAll('.card')].map(c => c.dataset.title),
    links: [...document.querySelectorAll('.card .shot')].map(a => a.getAttribute('href')),
    live: [...document.querySelectorAll('.card button[data-live]')].filter(b => b.offsetParent !== null).length,
    hints: [...document.querySelectorAll('.card .hint')].filter(h => h.offsetParent !== null).length,
    lb: getComputedStyle(document.getElementById('lb')).display })`);
  console.log(`  without JS: ${nojs.cards.join(", ")}`);
  if (nojs.cards.join("|") !== "Patient reports|Brainmap|Engine map|Census viewer|Schema viewer|Vendor map|Evidence records") fail(`gallery cards: ${nojs.cards.join(", ")}`);
  if (nojs.links.join("|") !== ["/reports/", ...VIEWERS].join("|")) fail(`gallery links: ${nojs.links.join(", ")}`);
  if (nojs.live || nojs.hints || nojs.lb !== "none") fail(`gallery without JS shows controls that need it: ${JSON.stringify(nojs)}`);
  await s("Emulation.setScriptExecutionDisabled", { value: false });
  await go("/");
  // Every screenshot loads at 1440x900 (scrolled into view, since the lower ones load lazily).
  const imgs = await evaluate(`(async () => {
    const out = [];
    for (const img of document.querySelectorAll('.card img')) {
      img.scrollIntoView();
      if (!img.complete || !img.naturalWidth) await new Promise(r => { img.addEventListener('load', r, { once: true }); img.addEventListener('error', r, { once: true }); setTimeout(r, 5000); });
      out.push([img.alt, img.naturalWidth, img.naturalHeight]);
    }
    scrollTo(0, 0);
    return out;
  })()`);
  for (const [alt, w, h] of imgs) if (w !== 1440 || h !== 900) fail(`gallery screenshot "${alt}" is ${w}x${h}`);
  // Open the Brainmap screenshot, then the live frame.
  await evaluate("document.querySelectorAll('.card .shot')[1].focus(); document.querySelectorAll('.card .shot')[1].click(); true");
  await sleep(200);
  const g1 = await evaluate("({ open: !document.getElementById('lb').hidden, title: document.getElementById('lb-title').textContent, img: !!document.querySelector('#lb-frame img'), focus: document.activeElement.id, scroll: getComputedStyle(document.documentElement).overflow })");
  if (!g1.open || g1.title !== "Brainmap" || !g1.img || g1.focus !== "lb-close" || g1.scroll !== "hidden") fail(`gallery: preview window after a click: ${JSON.stringify(g1)}`);
  await key("l", "KeyL", 76);
  const liveLoad = await evaluate(`new Promise(r => { const f = document.querySelector('#lb-frame iframe'); if (!f) return r(null);
    const done = () => { let doc = null; try { doc = f.contentDocument; } catch (e) { /* cross-origin */ }
      r({ src: f.getAttribute('src'), title: doc ? doc.title : null, drawn: doc ? doc.querySelectorAll('canvas, svg').length : -1, shown: !f.classList.contains('is-loading') }); };
    f.addEventListener('load', () => setTimeout(done, 1500), { once: true }); setTimeout(done, 15000); })`);
  console.log(`  live frame: ${JSON.stringify(liveLoad)}`);
  if (!liveLoad || liveLoad.src !== "/viewers/brainmap/" || !liveLoad.title || liveLoad.drawn < 1 || !liveLoad.shown) fail(`gallery: the live Brainmap did not load in the frame: ${JSON.stringify(liveLoad)}`);
  await key("ArrowRight", "ArrowRight", 39);
  await sleep(300);
  const g2 = await evaluate("({ title: document.getElementById('lb-title').textContent, src: (document.querySelector('#lb-frame iframe') || {}).getAttribute ? document.querySelector('#lb-frame iframe').getAttribute('src') : null })");
  if (g2.title !== "Engine map" || g2.src !== "/viewers/engine/") fail(`gallery: ArrowRight in live mode: ${JSON.stringify(g2)}`);
  for (let i = 0; i < 5; i++) await key("ArrowRight", "ArrowRight", 39); // Engine map -> wraps to the first card
  await sleep(300);
  const g3 = await evaluate("({ title: document.getElementById('lb-title').textContent, img: !!document.querySelector('#lb-frame img'), frame: !!document.querySelector('#lb-frame iframe'), liveOff: document.querySelector('.seg [data-mode=live]').disabled })");
  if (g3.title !== "Patient reports" || !g3.img || g3.frame || !g3.liveOff) fail(`gallery: the patient-report card should show its screenshot only: ${JSON.stringify(g3)}`);
  await key("s", "KeyS", 83);
  await key("ArrowLeft", "ArrowLeft", 37);
  const g4 = await evaluate("({ title: document.getElementById('lb-title').textContent, img: !!document.querySelector('#lb-frame img') })");
  if (g4.title !== "Evidence records" || !g4.img) fail(`gallery: S then ArrowLeft: ${JSON.stringify(g4)}`);
  await key("Escape", "Escape", 27);
  const g5 = await evaluate("({ open: !document.getElementById('lb').hidden, frame: document.getElementById('lb-frame').childElementCount, focus: document.activeElement.className, scroll: getComputedStyle(document.documentElement).overflow })");
  if (g5.open || g5.frame || g5.focus !== "shot" || g5.scroll === "hidden") fail(`gallery: Escape: ${JSON.stringify(g5)}`);
  // The Live button on a card opens straight into the live frame.
  await evaluate("document.querySelectorAll('.card button[data-live]')[2].click(); true");
  await sleep(300);
  const g6 = await evaluate("({ title: document.getElementById('lb-title').textContent, src: document.querySelector('#lb-frame iframe') && document.querySelector('#lb-frame iframe').getAttribute('src') })");
  if (g6.title !== "Census viewer" || g6.src !== "/viewers/census/") fail(`gallery: a card's Live button: ${JSON.stringify(g6)}`);
  await sleep(3000);
  await key("Escape", "Escape", 27);
  if (SHOTS) await shot("gallery-1280.png", false);
  await flush("gallery");

  // ---------- 3. the viewers, as served ----------
  console.log("Viewers");
  for (const v of [{ w: 1440, h: 900, mobile: false }, { w: 390, h: 844, mobile: true }]) {
    await view(v, "dark");
    for (const path of VIEWERS) {
      // Baseline: the same file opened straight from disk, without this site's headers.
      local = true;
      await go(pathToFileURL(join(ROOT, "dist", path.split("#")[0], "index.html")).href + (path.includes("#") ? "#" + path.split("#")[1] : ""), 3000);
      const base = new Set((await collect()).map((p) => p.replace(/(file|https?):\/\/[^\s)'"]+/g, "<url>")));
      local = false;
      await go(path, 3000);
      const m = await evaluate("({ title: document.title, drawn: document.querySelectorAll('canvas, svg, tbody tr').length, overflowY: document.documentElement.scrollHeight })");
      if (!m.title || m.drawn < 1) fail(`${path} ${v.w}px: nothing drawn (${JSON.stringify(m)})`);
      const got = await collect();
      for (const p of got) {
        if (KNOWN.some((re) => re.test(p))) { known.set(p, (known.get(p) || 0) + 1); continue; }
        if (base.has(p.replace(/(file|https?):\/\/[^\s)'"]+/g, "<url>")) && !/CSP|third-party|HTTP \d|request failed/.test(p)) { known.set(`(also from disk) ${p}`, (known.get(`(also from disk) ${p}`) || 0) + 1); continue; }
        fail(`${path} ${v.w}px: ${p}`);
      }
      if (SHOTS) await shot(`viewer-${path.split("/")[2]}-${v.w}.png`, false);
    }
  }

  // ---------- 4. treatments filter ----------
  console.log("Treatments filter");
  await view({ w: 390, h: 844, mobile: true }, "dark");
  await s("Emulation.setScriptExecutionDisabled", { value: true });
  await go("/treatments/");
  const tn = await evaluate("({ total: document.querySelectorAll('li.trow').length, shown: [...document.querySelectorAll('li.trow')].filter(l => l.offsetParent !== null).length, filter: getComputedStyle(document.getElementById('tfilter')).display })");
  console.log(`  without JS: ${JSON.stringify(tn)}`);
  if (tn.total < 10 || tn.shown !== tn.total || tn.filter !== "none") fail(`treatments without JS: ${JSON.stringify(tn)}`);
  await s("Emulation.setScriptExecutionDisabled", { value: false });
  await go("/treatments/");
  const kinds = await evaluate(`(() => {
    const rows = [...document.querySelectorAll('li.trow')];
    const out = {};
    for (const b of document.querySelectorAll('#tfilter button[data-kind]')) {
      b.click();
      const k = b.dataset.kind;
      const vis = rows.filter(r => !r.hidden);
      out[k || 'all'] = { shown: vis.length, ok: vis.every(r => !k || r.dataset.kind === k), want: rows.filter(r => !k || r.dataset.kind === k).length, pressed: b.getAttribute('aria-pressed') };
    }
    document.querySelector('#tfilter button[data-kind=""]').click();
    return out;
  })()`);
  console.log(`  kinds: ${Object.entries(kinds).map(([k, v]) => `${k} ${v.shown}`).join(", ")}`);
  for (const [k, v] of Object.entries(kinds)) if (!v.ok || v.shown !== v.want || v.pressed !== "true") fail(`treatments kind "${k}": ${JSON.stringify(v)}`);
  await evaluate("document.getElementById('tsearch').focus()");
  await s("Input.insertText", { text: "propranolol" });
  await sleep(400);
  const ts = await evaluate("({ shown: [...document.querySelectorAll('li.trow')].filter(l => !l.hidden).map(l => l.dataset.key), status: document.getElementById('tstatus').textContent })");
  console.log(`  search "propranolol": ${JSON.stringify(ts)}`);
  if (!ts.shown.includes("propranolol") || ts.shown.length > 3 || !/^Showing \d+ of \d+\.$/.test(ts.status)) fail(`treatments search: ${JSON.stringify(ts)}`);
  await key("Escape", "Escape", 27);
  const te = await evaluate("({ shown: [...document.querySelectorAll('li.trow')].filter(l => !l.hidden).length, total: document.querySelectorAll('li.trow').length, v: document.getElementById('tsearch').value })");
  if (te.shown !== te.total || te.v !== "") fail(`treatments search: Escape did not clear (${JSON.stringify(te)})`);
  await flush("treatments filter");

  // ---------- 5. look-up ----------
  console.log("Look-up");
  await go("/reports/");
  await evaluate("document.getElementById('find-q').focus()");
  await s("Input.insertText", { text: "mirtaz" });
  await sleep(300);
  const lu = await evaluate("[...document.querySelectorAll('#find-list li')].filter(l => !l.hidden).map(l => l.querySelector('a').getAttribute('href'))");
  if (!lu.includes("/reports/mirtazapine/") || lu.length > 3) fail(`look-up "mirtaz": ${JSON.stringify(lu)}`);
  await flush("look-up");

  // ---------- no sound anywhere ----------
  for (const path of PAGES) {
    await go(path);
    const ac = await evaluate("(window.__ac || []).length + document.querySelectorAll('audio, video').length");
    if (ac) fail(`${path}: an AudioContext, audio or video element exists`);
    await flush(`${path} sound`);
  }

  // ---------- 6. research ----------
  console.log("Research");
  await s("Emulation.setScriptExecutionDisabled", { value: true });
  await go("/research/");
  const rn = await evaluate("({ total: document.querySelectorAll('li[data-k]').length, shown: [...document.querySelectorAll('li[data-k]')].filter(l => l.offsetParent !== null).length, filter: getComputedStyle(document.getElementById('filter-box')).display })");
  console.log(`  without JS: ${JSON.stringify(rn)}`);
  if (rn.total < 200 || rn.shown !== rn.total || rn.filter !== "none") fail(`research without JS: ${JSON.stringify(rn)}`);
  await s("Emulation.setScriptExecutionDisabled", { value: false });
  await go("/research/");
  await evaluate("document.getElementById('filter').focus()");
  await s("Input.insertText", { text: "propranolol" });
  await sleep(400);
  const f1 = await evaluate("({ shown: [...document.querySelectorAll('li[data-k]')].filter(l => !l.hidden).length, status: document.getElementById('filter-status').textContent })");
  console.log(`  filter "propranolol": ${JSON.stringify(f1)}`);
  if (!(f1.shown > 5 && f1.shown < 60) || !/match/.test(f1.status)) fail(`research filter: ${JSON.stringify(f1)}`);
  await evaluate("document.getElementById('filter').value = ''");
  await s("Input.insertText", { text: "zzzqqq" });
  await sleep(400);
  const f2 = await evaluate("({ shown: [...document.querySelectorAll('li[data-k]')].filter(l => !l.hidden).length, status: document.getElementById('filter-status').textContent, sections: [...document.querySelectorAll('.rlist-section')].filter(x => !x.hidden).length })");
  if (f2.shown !== 0 || f2.sections !== 0 || f2.status !== "No matches.") fail(`research filter, no match: ${JSON.stringify(f2)}`);
  await flush("research filter");

  // ---------- 7. response headers as served, and the removed pages ----------
  console.log("Headers and redirects");
  const head = async (p) => (await fetch(ORIGIN + p)).headers;
  const site = await head("/");
  if (!/frame-src 'self'/.test(site.get("content-security-policy") || "") || !/frame-ancestors 'none'/.test(site.get("content-security-policy") || "") || site.get("x-frame-options") !== "DENY")
    fail(`/ headers: CSP "${site.get("content-security-policy")}", X-Frame-Options ${site.get("x-frame-options")}`);
  for (const p of ["/viewers/brainmap/", "/viewers/census/data.js", "/viewers/schema/"]) {
    const h = await head(p);
    const csp = h.get("content-security-policy") || "";
    if (!/^default-src 'none'; script-src 'self' 'unsafe-inline'/.test(csp) || /,/.test(csp) || !/frame-ancestors 'self'/.test(csp) || h.get("x-frame-options") !== "SAMEORIGIN")
      fail(`${p} headers: CSP "${csp}", X-Frame-Options ${h.get("x-frame-options")}`);
    if (h.get("cache-control") !== "public, max-age=0, must-revalidate") fail(`${p} Cache-Control: ${h.get("cache-control")}`);
  }
  for (const p of REMOVED) for (const from of [`/${p}/`, `/${p}`]) {
    const r = await fetch(ORIGIN + from, { redirect: "manual" });
    if (r.status !== 301 || r.headers.get("location") !== "/") fail(`${from}: ${r.status} to ${r.headers.get("location")}, expected 301 to /`);
  }

  if (known.size) {
    console.log("\nKnown messages (not failures):");
    for (const [m, n] of known) console.log(`  ${n}x ${m}`);
  }
  console.log(failures.length ? `\n${failures.length} failure(s).` : "\nBrowser checks passed.");
  ws.close();
  cleanup();
  process.exit(failures.length ? 1 : 0);
}

main().catch((e) => { console.error(e); cleanup(); process.exit(1); });
