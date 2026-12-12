// Tiny static server for dist/, for local testing only.
//   node tools/serve.mjs [port]      (default 8810; binds to 127.0.0.1 only)
// Applies dist/_headers to every response with Cloudflare's rules (splats, :placeholders,
// rules in file order, a header set twice joined with ", ", "! Name" removes what earlier rules
// set before the rule adds its own), serves clean
// URLs (/about/ -> about/index.html, /about -> 308 /about/), dist/_redirects (exact paths only)
// and dist/404.html with status 404,
// so CSP and caching problems show up here before they show up on Cloudflare.

import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { join, resolve, sep, extname, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const DIST = resolve(dirname(fileURLToPath(import.meta.url)), "..", "dist");
const PORT = Number(process.argv[2] || 8810);
const HOST = "127.0.0.1";

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".svg": "image/svg+xml",
  ".woff2": "font/woff2",
  ".txt": "text/plain; charset=utf-8",
  ".xml": "application/xml; charset=utf-8",
  ".webp": "image/webp",
  ".jpg": "image/jpeg",
  ".png": "image/png",
  ".csv": "text/csv; charset=utf-8",
  ".json": "application/json; charset=utf-8",
};

export function parseHeaders(text) {
  const rules = [];
  let cur = null;
  for (const raw of text.split(/\r?\n/)) {
    if (!raw.trim() || raw.trim().startsWith("#")) continue;
    if (!/^\s/.test(raw)) {
      cur = { pattern: raw.trim(), set: [], detach: [] };
      rules.push(cur);
      continue;
    }
    if (!cur) continue;
    const line = raw.trim();
    if (line.startsWith("!")) { cur.detach.push(line.slice(1).trim().toLowerCase()); continue; }
    const i = line.indexOf(":");
    if (i > 0) cur.set.push([line.slice(0, i).trim(), line.slice(i + 1).trim()]);
  }
  return rules;
}

function patternToRegex(pattern) {
  let re = "";
  for (let i = 0; i < pattern.length; i++) {
    const c = pattern[i];
    if (c === "*") { re += "(.*)"; continue; }
    if (c === ":" && /[A-Za-z]/.test(pattern[i + 1] || "")) {
      let j = i + 1;
      while (j < pattern.length && /\w/.test(pattern[j])) j++;
      re += "([^/]+)";
      i = j - 1;
      continue;
    }
    re += c.replace(/[.+?^${}()|[\]\\/]/g, "\\$&");
  }
  return new RegExp(`^${re}$`);
}

export function headersFor(rules, pathname) {
  const out = new Map(); // lower-case name -> [name, value]
  for (const r of rules) {
    if (/^https?:\/\//.test(r.pattern)) continue; // host rules never match 127.0.0.1
    if (!patternToRegex(r.pattern).test(pathname)) continue;
    // "! Name" removes what earlier rules set; then this rule's own headers are added.
    for (const k of r.detach) out.delete(k);
    for (const [name, value] of r.set) {
      const k = name.toLowerCase();
      out.set(k, out.has(k) ? [out.get(k)[0], `${out.get(k)[1]}, ${value}`] : [name, value]);
    }
  }
  return [...out.values()];
}

// dist/_redirects, exact source paths only: "<from> <to> [status]".
export function parseRedirects(text) {
  const out = new Map();
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    const [from, to, code] = line.split(/\s+/);
    if (from && to) out.set(from, { to, status: Number(code) || 302 });
  }
  return out;
}

async function isFile(p) { try { return (await stat(p)).isFile(); } catch { return false; } }
async function isDir(p) { try { return (await stat(p)).isDirectory(); } catch { return false; } }

async function handle(req, res) {
  const send = async (status, file, extra = {}, pathname = "/") => {
    const rules = parseHeaders(await readFile(join(DIST, "_headers"), "utf8").catch(() => ""));
    for (const [n, v] of headersFor(rules, pathname)) res.setHeader(n, v);
    for (const [n, v] of Object.entries(extra)) res.setHeader(n, v);
    if (!file) { res.writeHead(status); res.end(); return; }
    const body = await readFile(file);
    res.setHeader("Content-Type", TYPES[extname(file)] || "application/octet-stream");
    res.setHeader("Content-Length", body.length);
    res.writeHead(status);
    res.end(req.method === "HEAD" ? undefined : body);
  };

  if (req.method !== "GET" && req.method !== "HEAD") return send(405, null, { Allow: "GET, HEAD" });

  let pathname;
  try {
    pathname = decodeURIComponent(new URL(req.url, `http://${HOST}`).pathname);
  } catch {
    return send(400, null);
  }
  if (pathname.includes("\0") || pathname.includes("\\")) return send(400, null);

  const redirects = parseRedirects(await readFile(join(DIST, "_redirects"), "utf8").catch(() => ""));
  if (redirects.has(pathname)) {
    const r = redirects.get(pathname);
    res.writeHead(r.status, { Location: r.to, "Content-Length": 0 });
    res.end();
    return;
  }
  const notFound = () => send(404, join(DIST, "404.html"), {}, pathname);
  const target = resolve(DIST, "." + pathname);
  if (target !== DIST && !target.startsWith(DIST + sep)) return notFound();
  if (pathname === "/_headers" || pathname === "/_redirects") return notFound();

  // Clean URLs, as Cloudflare serves them.
  if (pathname.endsWith("/index.html")) return send(308, null, { Location: pathname.slice(0, -"index.html".length) }, pathname);
  if (pathname.endsWith("/")) {
    const file = join(target, "index.html");
    return (await isFile(file)) ? send(200, file, {}, pathname) : notFound();
  }
  if (await isDir(target)) {
    return (await isFile(join(target, "index.html"))) ? send(308, null, { Location: pathname + "/" }, pathname) : notFound();
  }
  if (await isFile(target)) return send(200, target, {}, pathname);
  return notFound();
}

createServer((req, res) => {
  handle(req, res).catch((err) => {
    console.error(err);
    if (!res.headersSent) res.writeHead(500);
    res.end();
  });
}).listen(PORT, HOST, () => {
  console.log(`Serving ${DIST} at http://${HOST}:${PORT}/ with dist/_headers applied`);
});
