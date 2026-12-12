// The home page's map figures: 1280x800, WebP, from the built site.
//   node build.mjs && node tools/screenshots.mjs [--port 8812] [--quality 72] && node build.mjs
// Serves dist/ with tools/serve.mjs (so the real headers and CSP apply), opens each card's page in
// headless Chrome (or Edge), waits for it to settle, and writes the map area (the canvas, fitted,
// without its zoom buttons) as assets/shots/<key>.webp. Build again afterwards: the build fingerprints the new files.
// Node built-ins only; drives Chrome over the DevTools Protocol like tools/browser-check.mjs.

import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, existsSync, rmSync, mkdtempSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const OUT = join(ROOT, "assets", "shots");
const argv = process.argv.slice(2);
const opt = (n, d) => { const i = argv.indexOf(n); return i >= 0 ? argv[i + 1] : d; };
const PORT = Number(opt("--port", 8812));
const DBG = Number(opt("--debug-port", 9342));
const QUALITY = Number(opt("--quality", 72));
const ORIGIN = `http://127.0.0.1:${PORT}`;
const CHROME = [
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
  "/usr/bin/google-chrome", "/usr/bin/chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
].find((p) => existsSync(p));
if (!CHROME) { console.error("No Chrome or Edge found."); process.exit(1); }
if (!existsSync(join(ROOT, "dist", "index.html"))) { console.error("dist/ not built: run node build.mjs first."); process.exit(1); }

// key -> page, and how long to let it settle (the graph viewers lay themselves out after load).
const TARGETS = [
  ["brainmap", "/viewers/brainmap/", 6000],
  ["engine", "/viewers/engine/", 4000],
  ["census", "/viewers/census/", 4000],
  ["schema", "/viewers/schema/#src=both&v=map", 4000],
  ["vendormap", "/viewers/vendormap/", 6000],
  ["evidence", "/viewers/evidence/", 3000],
];

// The window is sized so each viewer's map area comes out close to 16:10; the figure is the biggest
// 16:10 box in the middle of it (the top-left of the evidence table). The page is laid out at 1280x660 CSS pixels and drawn at 2x.
const VW = 1280, VH = 660, DPR = 2;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const server = spawn(process.execPath, [join(ROOT, "tools", "serve.mjs"), String(PORT)], { stdio: "ignore" });
const profile = mkdtempSync(join(tmpdir(), "aka-shots-"));
const chrome = spawn(CHROME, ["--headless=new", `--remote-debugging-port=${DBG}`, `--user-data-dir=${profile}`, "--hide-scrollbars",
  "--no-first-run", "--no-default-browser-check", "--disable-extensions", "--mute-audio", "about:blank"], { stdio: "ignore" });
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
  await s("Page.enable");
  // A 1152x720 page at 1.25x makes the 1440x900 shot, so the card's small copy is easier to read.
  // pt-framed hides the site header, which the card already sits under.
  await s("Emulation.setDeviceMetricsOverride", { width: VW, height: VH, deviceScaleFactor: DPR, mobile: false });
  await s("Page.addScriptToEvaluateOnNewDocument", { source:
    "(function(){var f=function(){var d=document.documentElement;if(d){d.classList.add('pt-framed');return true}};" +
    "if(!f())new MutationObserver(function(m,o){if(f())o.disconnect()}).observe(document,{childList:true})})();" });
  await s("Emulation.setEmulatedMedia", { media: "", features: [{ name: "prefers-color-scheme", value: "light" }, { name: "prefers-reduced-motion", value: "reduce" }] });
  mkdirSync(OUT, { recursive: true });
  for (const [key, path, settle] of TARGETS) {
    await s("Page.navigate", { url: "about:blank" });
    const loaded = once((m) => m.sessionId === S && m.method === "Page.loadEventFired");
    await s("Page.navigate", { url: ORIGIN + path });
    await loaded;
    await sleep(settle);
    // The map area: the biggest canvas or svg on the page (the table, for the evidence records).
    const box = JSON.parse((await s("Runtime.evaluate", { returnByValue: true, expression: `(() => {
      for (const id of ["zfit", "zFit", "fit"]) { const b = document.getElementById(id); if (b && b.parentElement) b.parentElement.style.visibility = "hidden"; }
      let best = null, area = 0;
      for (const el of document.querySelectorAll("canvas, svg, table")) {
        const r = el.getBoundingClientRect(); const x = Math.max(r.left, 0), y = Math.max(r.top, 0);
        const w = Math.min(r.right, innerWidth) - x, h = Math.min(r.bottom, innerHeight) - y;
        if (w > 0 && h > 0 && w * h > area) { area = w * h; best = { x, y, w, h }; }
      }
      return JSON.stringify(best);
    })()` })).result.value);
    if (!box) throw new Error(`${key}: no map area found`);
    // The whole fitted map, so no label is cut at the frame.
    const w = Math.min(box.w, box.h * 1.6), h = w / 1.6;
    const clip = { x: key === "evidence" ? box.x : box.x + (box.w - w) / 2, y: key === "evidence" ? box.y : box.y + (box.h - h) / 2, width: w, height: h, scale: 640 / w };
    const r = await s("Page.captureScreenshot", { format: "webp", quality: QUALITY, clip });
    const file = join(OUT, `${key}.webp`);
    writeFileSync(file, Buffer.from(r.data, "base64"));
    console.log(`  ${key.padEnd(9)} ${path.padEnd(34)} ${Math.round(statSync(file).size / 1024)} KB`);
  }
  ws.close();
  cleanup();
  process.exit(0);
}
main().catch((e) => { console.error(e); cleanup(); process.exit(1); });
