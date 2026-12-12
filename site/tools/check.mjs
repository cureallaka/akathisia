// Static checks over dist/ (run `node build.mjs` first):  node tools/check.mjs [--fixture]
// Exits 1 on any failure. Node built-ins only. Without --fixture, dist/ must have been built
// from the real data in data/community/ (a fixture build fails here, so it cannot be deployed).
//
// Site pages fail on: inline scripts or styles, style attributes, on* handlers, javascript: URLs,
// http:// or third-party URLs in src/href (except plain links to PubMed, ClinicalTrials.gov and
// GitHub), external links without rel="noopener noreferrer", broken internal links and
// #fragments, missing or duplicate titles and meta descriptions, not exactly one h1, images
// without alt, unlabelled form fields, scripts on pages that should have none, storage /
// network / eval APIs in the site's JS, crisis or helpline text, exclamation marks or "draft" /
// "coming soon", pages over their word budget, and, for the patient-report data: a count under
// 10 in the data or on any page, any shown number that differs from the data, a hidden count
// that can be worked out, a "%" or ranking words or quotation marks on the data pages.
// The home page and /candidates/: the hunt grid, row by row and cell by cell, against data/hunt/register.json; the
// the three headline counts; a page per candidate. /engine/: the five research maps in order, each with a 1280x800 figure.
// The viewers (/viewers/<name>/) are exempt from the page rules (inline code, word budgets) but
// may hold only .html and .js files, load nothing from other hosts and use no network APIs.
// Everywhere: _headers that differ from the two policies, files that must not ship or are over
// 25 MiB, sitemap gaps, redirects, and text contrast under WCAG AA.

import { readFileSync, readdirSync, statSync, existsSync } from "node:fs";
import { join, dirname, relative, extname, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { communitySource, loadCommunity, checkCommunity, CATS, STOP_CATS, TYPES, fmt } from "./community-data.mjs";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const DIST = join(ROOT, "dist");
const ORIGIN = "https://akathisia.ai";

const failures = [];
const notes = [];
const fail = (where, msg) => failures.push(`${where}: ${msg}`);

if (!existsSync(DIST)) { console.error("dist/ not found: run `node build.mjs` first."); process.exit(1); }

function walk(dir) {
  return readdirSync(dir).flatMap((n) => {
    const p = join(dir, n);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}
const files = walk(DIST);
const rel = (p) => "/" + relative(DIST, p).split(sep).join("/");
const isViewer = (r) => r.startsWith("/viewers/");

// ---------- what may ship ----------
const ALLOWED_EXT = new Set([".html", ".css", ".js", ".svg", ".txt", ".xml"]);
const MAX_FILE = 25 * 1024 * 1024; // Cloudflare's per-file limit
for (const f of files) {
  const r = rel(f);
  const size = statSync(f).size;
  if (size >= MAX_FILE) fail(r, `${size} bytes, over the 25 MiB per-file limit`);
  if (r === "/_headers" || r === "/_redirects") continue;
  if (isViewer(r)) {
    if (!/^\/viewers\/[a-z0-9-]+\/[A-Za-z0-9_.-]+\.(html|js)$/.test(r)) fail(r, "viewers may hold only .html and .js files, one folder deep");
    continue;
  }
  const isDownload = /^\/download\/akathisia-[a-z]+\.(csv|json)$/.test(r); // totals checked below
  const isShot = /^\/assets\/[a-z0-9-]+\.[0-9a-f]{10}\.(webp|jpg|png)$/.test(r);
  if (!ALLOWED_EXT.has(extname(f)) && !isDownload && !isShot) fail(r, "file type must not ship");
  if (/\.map$|\.md$|\/tools\/|\/src\/|\/data\/|\.mjs$|content-sources/i.test(r)) fail(r, "private or build file in dist/");
}

// ---------- the policies ----------
const COMMON = {
  "Strict-Transport-Security": "max-age=63072000; includeSubDomains",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "no-referrer",
  "Permissions-Policy": "accelerometer=(), camera=(), geolocation=(), gyroscope=(), magnetometer=(), microphone=(), payment=(), usb=(), interest-cohort=(), browsing-topics=()",
  "Cross-Origin-Opener-Policy": "same-origin",
  "Cross-Origin-Resource-Policy": "same-origin",
};
const EXPECTED_ALL = {
  "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; manifest-src 'self'; connect-src 'none'; media-src 'none'; object-src 'none'; frame-src 'none'; worker-src 'none'; form-action 'none'; frame-ancestors 'none'; base-uri 'none'; upgrade-insecure-requests",
  ...COMMON,
  "X-Frame-Options": "DENY",
};
const EXPECTED_VIEWER = {
  ...EXPECTED_ALL,
  "Content-Security-Policy": "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
};
const HTML_CACHE = "public, max-age=0, must-revalidate";
const ASSET_CACHE = "public, max-age=31536000, immutable";

function parseHeaders(text) {
  const rules = [];
  let cur = null;
  for (const raw of text.split(/\r?\n/)) {
    if (!raw.trim() || raw.trim().startsWith("#")) continue;
    if (!/^\s/.test(raw)) { cur = { pattern: raw.trim(), set: [], detach: [] }; rules.push(cur); continue; }
    const line = raw.trim();
    if (line.length > 2000) fail("/_headers", "a line over Cloudflare's 2,000-character limit");
    if (line.startsWith("!")) { cur.detach.push(line.slice(1).trim().toLowerCase()); continue; }
    const i = line.indexOf(":");
    if (i <= 0) { fail("/_headers", `cannot parse line "${line}"`); continue; }
    cur.set.push([line.slice(0, i).trim(), line.slice(i + 1).trim()]);
  }
  if (rules.length > 100) fail("/_headers", `${rules.length} rules, Cloudflare allows 100`);
  return rules;
}
function matcher(pattern) {
  let re = "";
  for (let i = 0; i < pattern.length; i++) {
    const c = pattern[i];
    if (c === "*") { re += "(.*)"; continue; }
    if (c === ":" && /[A-Za-z]/.test(pattern[i + 1] || "")) {
      let j = i + 1;
      while (j < pattern.length && /\w/.test(pattern[j])) j++;
      re += "([^/]+)"; i = j - 1; continue;
    }
    re += c.replace(/[.+?^${}()|[\]\\/]/g, "\\$&");
  }
  return new RegExp(`^${re}$`);
}
// Cloudflare's rules: in file order; "! Name" removes what earlier rules set, then the rule's
// own headers are added; a header set twice is joined with ", ".
function headersFor(rules, path) {
  const out = new Map();
  for (const r of rules) {
    if (!matcher(r.pattern).test(path)) continue;
    for (const k of r.detach) out.delete(k);
    for (const [n, v] of r.set) {
      const k = n.toLowerCase();
      out.set(k, out.has(k) ? `${out.get(k)}, ${v}` : v);
    }
  }
  return out;
}

const headersText = existsSync(join(DIST, "_headers")) ? readFileSync(join(DIST, "_headers"), "utf8") : "";
if (!headersText) fail("/_headers", "missing");
const rules = parseHeaders(headersText);
const all = rules.find((r) => r.pattern === "/*");
if (!all) fail("/_headers", "no /* rule");
else {
  const got = new Map(all.set.map(([n, v]) => [n, v]));
  for (const [n, v] of Object.entries(EXPECTED_ALL)) {
    if (!got.has(n)) fail("/_headers", `/* is missing ${n}`);
    else if (got.get(n) !== v) fail("/_headers", `/* ${n} is "${got.get(n)}", expected "${v}"`);
  }
  for (const n of got.keys()) if (!(n in EXPECTED_ALL)) fail("/_headers", `/* sets an unexpected header ${n}`);
}
const pageOf = (f) => rel(f).replace(/index\.html$/, "");
const servedPaths = files.map(rel).filter((r) => r !== "/_headers" && r !== "/_redirects").map((r) => r.replace(/index\.html$/, ""));
for (const p of servedPaths) {
  const h = headersFor(rules, p);
  const want = isViewer(p) ? EXPECTED_VIEWER : EXPECTED_ALL;
  for (const [n, v] of Object.entries(want)) if (h.get(n.toLowerCase()) !== v) fail("/_headers", `${p} gets ${n}: ${h.get(n.toLowerCase())}`);
  if (p.startsWith("/download/")) { if (h.has("cache-control")) fail("/_headers", `${p} gets a Cache-Control`); continue; }
  if (p === "/sitemap.xml" || p === "/robots.txt" || p === "/favicon.svg") continue;
  const cache = p.startsWith("/assets/") ? ASSET_CACHE : HTML_CACHE;
  if (h.get("cache-control") !== cache) fail("/_headers", `${p} gets Cache-Control "${h.get("cache-control")}", expected "${cache}"`);
}
const assetPaths = files.map(rel).filter((r) => r.startsWith("/assets/"));
if (!assetPaths.every((p) => /\.[0-9a-f]{10}\.[a-z0-9]+$/.test(p))) fail("/assets", "every file under /assets/ must be fingerprinted");

// ---------- redirects: internal targets that exist, no page shadowed, every removed page covered ----------
const REMOVED = ["about", "help", "card", "what-it-is", "what-to-do", "clinicians", "free", "doctor-note", "calm"];
const redirectsText = existsSync(join(DIST, "_redirects")) ? readFileSync(join(DIST, "_redirects"), "utf8") : "";
const redirected = new Map();
for (const raw of redirectsText.split(/\r?\n/)) {
  const line = raw.trim();
  if (!line || line.startsWith("#")) continue;
  const [from, to, code, extra] = line.split(/\s+/);
  if (extra || !from || !to || !/^(301|302|307|308)$/.test(code || "")) { fail("/_redirects", `malformed line "${line}"`); continue; }
  if (!/^\/[a-z0-9/-]*$/.test(from) || !/^\/[a-z0-9/-]*$/.test(to)) fail("/_redirects", `only plain internal paths allowed: "${line}"`);
  if (!existsSync(to.endsWith("/") ? join(DIST, to, "index.html") : join(DIST, to))) fail("/_redirects", `target does not exist: ${to}`);
  if (from.endsWith("/") && existsSync(join(DIST, from, "index.html"))) fail("/_redirects", `shadows a real page: ${from}`);
  redirected.set(from, to);
}
for (const p of REMOVED) for (const from of [`/${p}/`, `/${p}`]) if (redirected.get(from) !== "/") fail("/_redirects", `${from} should go to /`);

// ---------- HTML ----------
const scriptPage = (p) => p === "/" || p === "/reports/" || p === "/research/" || /^\/treatments\/([a-z]+\/)?$/.test(p);
const EXTERNAL_HOSTS = new Set(["pubmed.ncbi.nlm.nih.gov", "clinicaltrials.gov", "github.com", "patents.google.com", "doi.org"]);
// Prose only: generated data lists (between <!--data--> markers) are not counted. Half of the
// budgets before the 2026-12-12 rebuild.
// /method/ carries the hand checks behind every corpus number, so it gets a little more.
const BUDGET = { "/": 150, "/method/": 420, "/worse/": 60, "/causes/": 45, "/reports/": 30, "/research/": 30, "/404.html": 60,
  "/candidates/": 60, "/engine/": 80 };
const budgetFor = (p) => BUDGET[p] ?? (p.startsWith("/treatments/") ? 60 : p.startsWith("/reports/") ? 45 : p.startsWith("/candidates/") ? 20 : undefined);
// The patient-report pages. The hunt pages (/, /candidates/) rank candidates on purpose, by the register's own scores.
const DATA_PAGE = (p) => p.startsWith("/treatments/") || p.startsWith("/reports/") || p === "/worse/" || p === "/causes/";
// No helpline or crisis-line copy. Counting what people wrote (wanting to die among it) is data, not crisis copy.
const CRISIS = /\b(988|crisis|helplines?|hotlines?|samaritans|lifeline|help now|call now|text now)\b/i;

const htmlFiles = files.filter((f) => f.endsWith(".html") && !isViewer(rel(f)));
const viewerHtml = files.filter((f) => f.endsWith(".html") && isViewer(rel(f)));
const idsByPage = new Map();
for (const f of htmlFiles) {
  const html = readFileSync(f, "utf8");
  idsByPage.set(pageOf(f), new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1])));
}
const unesc = (s) => s.replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");

function resolveInternal(path) {
  if (path.endsWith("/")) return join(DIST, path, "index.html");
  return join(DIST, path);
}

const attrRe = /\s(src|href|action|formaction|srcset|poster|data|xlink:href)\s*=\s*"([^"]*)"/gi;
// Generated data and the people's own words (anonymized excerpts) are not the site's copy: word budgets and
// voice rules apply to what the site itself says.
const stripVoices = (html) => html.replace(/<!--voices-->[\s\S]*?<!--\/voices-->/g, " ");
const stripData = (html) => stripVoices(html.replace(/<!--data-->[\s\S]*?<!--\/data-->/g, " "));
const words = (html) => (stripData(html).replace(/<template[\s\S]*?<\/template>/g, " ").replace(/<(script|style|svg)[\s\S]*?<\/\1>/g, " ")
  .replace(/<[^>]+>/g, " ").replace(/&[a-z#0-9]+;/gi, " ").match(/[A-Za-z0-9À-ɏ][^\s]*/g) || []).length;

const wordReport = [];
for (const f of htmlFiles) {
  const page = pageOf(f);
  const html = readFileSync(f, "utf8");
  const where = page;

  if (!/^<!doctype html>/i.test(html)) fail(where, "no <!doctype html>");
  if (!/<html lang="en">/.test(html)) fail(where, 'missing <html lang="en">');
  const titles = [...html.matchAll(/<title>([^<]*)<\/title>/g)];
  if (titles.length !== 1 || !titles[0][1].trim()) fail(where, "needs exactly one non-empty <title>");
  const descs = [...html.matchAll(/<meta name="description" content="([^"]*)">/g)];
  if (descs.length !== 1 || descs[0][1].trim().length < 40) fail(where, "needs exactly one meta description (40+ characters)");
  const h1s = (html.match(/<h1[\s>]/g) || []).length;
  if (h1s !== 1) fail(where, `has ${h1s} h1 elements`);
  if (!/<main id="main"/.test(html) || !/href="#main"/.test(html)) fail(where, "missing main landmark or skip link");
  if (!/<header[\s>]/.test(html) || !/<footer[\s>]/.test(html) || !/<nav[\s>]/.test(html)) fail(where, "missing header, nav or footer");

  // Scripts: external, deferred, own files, and only on the pages that need them.
  const scripts = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)];
  for (const [, attrs, body] of scripts) {
    if (body.trim()) fail(where, "inline script content");
    const src = (attrs.match(/\ssrc="([^"]+)"/) || [])[1];
    if (!src) fail(where, "script without src");
    else if (!/^\/assets\/[a-z-]+\.[0-9a-f]{10}\.js$/.test(src)) fail(where, `script src not an own fingerprinted file: ${src}`);
    if (!/\sdefer(\s|$|=)/.test(attrs)) fail(where, `script without defer: ${src}`);
  }
  if (scripts.length && !scriptPage(page)) fail(where, "content pages must ship no JavaScript");
  if (/<script\b/i.test(html.replace(/<script\b[^>]*\ssrc="[^"]+"[^>]*><\/script>/gi, ""))) fail(where, "stray <script> tag");

  if (/<style[\s>]/i.test(html)) fail(where, "<style> element");
  for (const m of html.matchAll(/<[a-z][^>]*>/gi)) {
    const tag = m[0];
    if (/\sstyle\s*=/i.test(tag)) fail(where, `style attribute: ${tag.slice(0, 80)}`);
    if (/\son[a-z]+\s*=/i.test(tag)) fail(where, `inline event handler: ${tag.slice(0, 80)}`);
    if (/javascript:/i.test(tag)) fail(where, `javascript: URL: ${tag.slice(0, 80)}`);
  }
  // Nothing on the site frames anything.
  if (/<(iframe|object|embed|frame|base)[\s>]/i.test(html)) fail(where, "iframe/object/embed/frame/base element");
  for (const m of html.matchAll(/<form\b[^>]*>/gi)) if (/\saction\s*=/.test(m[0])) fail(where, "form with an action");
  for (const m of html.matchAll(/<img\b[^>]*>/gi)) if (!/\salt="[^"]+"/.test(m[0])) fail(where, "image without alt");
  for (const m of html.matchAll(/<svg\b[^>]*>/gi)) {
    if (!/aria-hidden="true"/.test(m[0]) && !(/role="img"/.test(m[0]) && /aria-label="[^"]+"/.test(m[0]))) fail(where, "inline svg needs aria-hidden or role=img with a label");
  }

  // Unique ids, and every field labelled.
  const idList = [...html.matchAll(/\sid="([^"]+)"/g)].map((x) => x[1]);
  const dup = idList.filter((x, i) => idList.indexOf(x) !== i);
  if (dup.length) fail(where, `duplicate ids: ${[...new Set(dup)].join(", ")}`);
  const fors = new Set([...html.matchAll(/\sfor="([^"]+)"/g)].map((x) => x[1]));
  for (const m of html.matchAll(/<(input|textarea|select)\b[^>]*>/gi)) {
    const tag = m[0];
    if (/type="hidden"/.test(tag)) continue;
    const id = (tag.match(/\sid="([^"]+)"/) || [])[1];
    if (id && fors.has(id)) continue;
    if (/aria-label="[^"]+"/.test(tag)) continue;
    const before = html.slice(0, m.index);
    if (before.lastIndexOf("<label") > before.lastIndexOf("</label>")) continue;
    fail(where, `unlabelled field: ${tag.slice(0, 80)}`);
  }
  for (const id of fors) if (!idList.includes(id)) fail(where, `label for="${id}" has no field`);

  // URLs.
  for (const m of html.matchAll(attrRe)) {
    const [, attr] = m;
    const url = unesc(m[2]);
    const tagStart = html.lastIndexOf("<", m.index);
    const tag = html.slice(tagStart, html.indexOf(">", m.index) + 1);
    const isA = /^<a\s/i.test(tag) && attr.toLowerCase() === "href";
    if (!url) { fail(where, `empty ${attr}`); continue; }
    if (/^http:/i.test(url)) { fail(where, `http:// URL: ${url}`); continue; }
    if (url.startsWith("//")) { fail(where, `protocol-relative URL: ${url}`); continue; }
    if (/^https:/i.test(url)) {
      let u;
      try { u = new URL(url); } catch { fail(where, `bad URL ${url}`); continue; }
      if (/^<link\s[^>]*rel="canonical"/i.test(tag)) {
        if (u.origin !== ORIGIN || url !== ORIGIN + page) fail(where, `canonical should be ${ORIGIN + page}, is ${url}`);
        continue;
      }
      if (!isA) { fail(where, `third-party resource: <${tag.slice(1, 30)} ${attr}="${url}">`); continue; }
      if (!EXTERNAL_HOSTS.has(u.host)) { fail(where, `link to a host not on the allow list: ${url}`); continue; }
      if (u.host === "pubmed.ncbi.nlm.nih.gov" && !/^\/\d+\/$/.test(u.pathname + u.search)) fail(where, `PubMed link not of the form /<digits>/: ${url}`);
      if (u.host === "clinicaltrials.gov" && !/^\/study\/NCT\d{8}$/.test(u.pathname + u.search)) fail(where, `ClinicalTrials.gov link not of the form /study/NCT<digits>: ${url}`);
      if (u.host === "patents.google.com" && !/^\/patent\/[A-Z]{2}\d+[A-Z]\d?\/en$/.test(u.pathname + u.search)) fail(where, `Google Patents link not of the form /patent/<number>/en: ${url}`);
      if (u.host === "doi.org" && !/^\/10\.\d{4,}\/\S+$/.test(u.pathname + u.search)) fail(where, `DOI link not of the form /10.<prefix>/<suffix>: ${url}`);
      const relAttr = (tag.match(/\srel="([^"]*)"/) || [])[1] || "";
      if (!/\bnoopener\b/.test(relAttr) || !/\bnoreferrer\b/.test(relAttr)) fail(where, `external link without rel="noopener noreferrer": ${url}`);
      if (/\starget=/.test(tag)) fail(where, `external link opens a new window: ${url}`);
      continue;
    }
    if (/^[a-z][a-z0-9+.-]*:/i.test(url)) { fail(where, `URL scheme not allowed: ${url}`); continue; }
    if (url.startsWith("#")) {
      if (url.length > 1 && !idsByPage.get(page).has(url.slice(1))) fail(where, `fragment ${url} has no target`);
      continue;
    }
    if (!url.startsWith("/")) { fail(where, `relative URL (use a root-relative one): ${url}`); continue; }
    if (/\starget="_blank"/.test(tag) && !/\srel="[^"]*\bnoopener\b/.test(tag)) fail(where, `target=_blank without rel=noopener: ${url}`);
    const [path, frag] = url.split("#");
    const target = resolveInternal(path.split("?")[0]);
    if (!existsSync(target)) { fail(where, `broken internal link: ${url}`); continue; }
    if (frag && !isViewer(path)) { // a viewer's #fragment is its own state (e.g. #src=both&v=map), not an id
      const ids = idsByPage.get(path);
      if (!ids || !ids.has(frag)) fail(where, `broken fragment: ${url}`);
    }
  }

  // Voice.
  const main = html.slice(html.indexOf("<main"), html.indexOf("</main>"));
  const text = stripVoices(main).replace(/<[^>]+>/g, " ").replace(/&amp;/g, "&");
  if (/!/.test(text)) fail(where, "exclamation mark in page text");
  if (/\bdraft\b|coming soon/i.test(text)) fail(where, '"draft" or "coming soon" in page text');
  const bodyText = stripData(html.slice(html.indexOf("<body"))).replace(/<[^>]+>/g, " ");
  const crisis = bodyText.match(CRISIS);
  if (crisis) fail(where, `crisis or helpline text ("${crisis[0]}"): the site carries none`);
  const n = words(main);
  wordReport.push([page, n]);
  if (budgetFor(page) && n > budgetFor(page) * 1.1) fail(where, `${n} words, budget about ${budgetFor(page)}`);

  // The people's own words: anonymized excerpts only. No links, handles, emails or phone numbers.
  for (const m of html.matchAll(/<!--voices-->([\s\S]*?)<!--\/voices-->/g)) {
    const v = m[1].replace(/<[^>]+>/g, " ");
    const bad = v.match(/https?:|www\.|\.com\b|@[A-Za-z0-9_]|[\w.+-]+@[\w-]+\.[\w.]+|\+?\d[\d ()-]{8,}\d|\bu\/[A-Za-z0-9_-]{3,}/i);
    if (bad) fail(where, `the people's words contain "${bad[0]}": links, handles, emails and numbers stay out`);
  }

  // Patient-report numbers: never a count under 10, anywhere.
  for (const m of main.matchAll(/<span class="n" data-f="[^"]*">([^<]*)<\/span>/g)) {
    const v = Number(m[1].replace(/,/g, ""));
    if (!Number.isInteger(v) || v < 10) fail(where, `shown count "${m[1]}" is not a whole number of 10 or more`);
  }
  for (const m of text.matchAll(/(?<![\d.,]|\bin )(\d[\d,]*)\s+(people|person|persons)\b/gi)) {
    if (Number(m[1].replace(/,/g, "")) < 10) fail(where, `"${m[0]}": a count under 10 people`);
  }
  if (DATA_PAGE(page)) {
    if (/%/.test(text)) fail(where, "a percentage on a data page");
    if (/\b(top|best|ranked|ranking|winners?|most effective)\b|[★☆⭐]/i.test(text)) fail(where, "ranking words on a data page");
    if (/[“”„«»]/.test(text) || /<(q|blockquote)[\s>]/i.test(stripVoices(main))) fail(where, "quotation marks or quotes outside the people's own words");
  }
  if (/fixture-banner/.test(html) && !process.argv.includes("--fixture")) fail(where, "built from the FAKE fixture data");
}

// ---------- the home page ----------
// The research maps, on /engine/. The vendor map was taken off the site on 2026-12-12.
const CARDS = [["Brain map", "akapath", "/viewers/brainmap/"], ["Mechanism map", "akagen", "/viewers/engine/"],
  ["Target ideas", "akagen", "/viewers/census/"], ["Schema map", "cureallaka", "/viewers/schema/#src=both&v=map"],
  ["Evidence records", "vendor-analysis", "/viewers/evidence/"]];
function imageSize(buf) { // WebP (VP8, VP8L, VP8X) and PNG
  if (buf.toString("latin1", 0, 4) === "RIFF" && buf.toString("latin1", 8, 12) === "WEBP") {
    const kind = buf.toString("latin1", 12, 16);
    if (kind === "VP8 ") return [buf.readUInt16LE(26) & 0x3fff, buf.readUInt16LE(28) & 0x3fff];
    if (kind === "VP8L") { const b = buf.readUInt32LE(21); return [(b & 0x3fff) + 1, ((b >> 14) & 0x3fff) + 1]; }
    if (kind === "VP8X") return [buf.readUIntLE(24, 3) + 1, buf.readUIntLE(27, 3) + 1];
  }
  if (buf.readUInt32BE(0) === 0x89504e47) return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
  return null;
}
{
  const home = existsSync(join(DIST, "index.html")) ? readFileSync(join(DIST, "index.html"), "utf8") : "";
  const read1 = (p) => { const f = join(DIST, p, "index.html"); return existsSync(f) ? readFileSync(f, "utf8") : ""; };
  // The hunt: every grid row and cell against the register, a page per seated candidate, and the first-screen numbers.
  const REGd = JSON.parse(readFileSync(join(ROOT, "data", "hunt", "register.json"), "utf8").replace(/^﻿/, ""));
  const seated = REGd.entries.filter((e) => !e.excluded_from_scoring && !e.folded_into);
  const SIGNS = { "+": "plus", "+cond": "cond", "0": "zero", "-": "minus", "-cond": "mcond" };
  for (const [where, html] of [["/candidates/", read1("candidates")]]) {
    const rows = [...html.matchAll(/<tr(?: class="top")?><th scope="row"><a href="\/candidates\/([^/"]+)\/">[\s\S]*?<\/tr>/g)];
    if (rows.length !== seated.length) fail(where, `the grid has ${rows.length} rows, the register seats ${seated.length}`);
    for (const m of rows) {
      const e = seated.find((x) => x.id === m[1]);
      if (!e) { fail(where, `grid row ${m[1]} is not a seated candidate`); continue; }
      const cells = [...m[0].matchAll(/<td class="s s-([a-z]+)">/g)].map((c) => c[1]);
      const want = ["A", "W", "C", "T"].map((k) => SIGNS[e.stage_cells[k].sign]);
      if (cells.join() !== want.join()) fail(where, `grid row ${e.id} shows ${cells.join()}, the register says ${want.join()}`);
      if (!read1(`candidates/${e.id}`)) fail(where, `no page for ${e.id}`);
    }
  }
  const full = seated.map((e) => ["A", "W", "C", "T"].filter((k) => e.stage_cells[k].sign === "+").length);
  const best = Math.max(...full);
  for (const [where, html] of [["/candidates/", read1("candidates")]]) {
    const k = ((html.match(/<ul class="kpis">([\s\S]*?)<\/ul>/) || [])[1] || "").match(/<b>[^<]*<\/b>/g) || [];
    if (k.join("|") !== [`<b>${seated.length}</b>`, `<b>${best} of 4</b>`, `<b>${REGd.kill_ledger.length.toLocaleString("en-US")}</b>`].join("|")) fail(where, `the headline counts ${k.join(" ")} do not match the register`);
  }
  if (!/<p class="split-line">/.test(read1("candidates"))) fail("/candidates/", "the acute/tardive split line is missing");
  // The top 10 lists on /: every approved list, ten items each, in the data's order.
  const T10 = JSON.parse(readFileSync(join(ROOT, "data", "top10", "lists.json"), "utf8").replace(/^\uFEFF/, ""));
  const secs = [...home.matchAll(/<section class="t10" id="([a-z]+)"[^>]*>[\s\S]*?<\/section>/g)];
  if (secs.map((s) => s[1]).join() !== T10.lists.map((l) => l.id).join()) fail("/", `top 10 lists are ${secs.map((s) => s[1]).join()}, the data has ${T10.lists.map((l) => l.id).join()}`);
  for (const s of secs) { const n = (s[0].match(/<li>/g) || []).length; if (n !== 10) fail("/", `top 10 list ${s[1]} shows ${n} items`); }
  // Every row opens something: a link, or (community posts) a summary in place. Posts never link out.
  for (const s of secs) for (const li of s[0].match(/<li>[\s\S]*?<\/li>/g) || []) {
    if (!/^<li><a class="t10-row" href="[^"]+"/.test(li) && !/^<li><details class="t10-row"><summary>[\s\S]*<\/summary><p class="t10-d">[^<]{40,}<\/p><\/details><\/li>$/.test(li)) fail("/", `top 10 list ${s[1]}: a row opens nothing: ${li.slice(0, 120)}`);
    if (s[1] === "posts" && /<a\s/.test(li)) fail("/", "a community post links out");
  }
  if (!/<div class="t10-bar t10-bar-top" hidden>/.test(home) || !/<div class="t10-bar t10-bar-bottom" hidden>/.test(home)) fail("/", "the top 10 cycle buttons are missing, or shown without JavaScript");
  const lab = read1("engine");
  const maps = [...lab.matchAll(/<li><a class="map" href="([^"]*)"><span class="map-fig">(<img [^>]*>)?<\/span><span class="map-name">([^<]*)<\/span>/g)];
  const want = CARDS;
  if (maps.map((m) => m[3]).join("|") !== want.map((c) => c[0]).join("|")) fail("/engine/", `maps are ${maps.map((m) => m[3]).join(", ")}, expected ${want.map((c) => c[0]).join(", ")}`);
  maps.forEach((m, i) => {
    if (!want[i]) return;
    if (unesc(m[1]) !== want[i][2]) fail("/engine/", `map ${m[3]} links to ${unesc(m[1])}, expected ${want[i][2]}`);
    const img = ((m[2] || "").match(/src="([^"]+)"/) || [])[1];
    if (!img) { fail("/engine/", `map ${m[3]} has no figure`); return; }
    const f = join(DIST, img);
    if (!existsSync(f)) { fail("/engine/", `map ${m[3]}: ${img} missing`); return; }
    const buf = readFileSync(f);
    const dim = imageSize(buf);
    if (!dim || dim[0] !== 1280 || dim[1] !== 800) fail(img, `figure is ${dim ? dim.join("x") : "of unknown size"}, expected 1280x800`);
    if (buf.length > 400 * 1024) fail(img, `figure is ${Math.round(buf.length / 1024)} KB, keep it under 400 KB`);
    notes.push(`figure ${img}: ${dim ? dim.join("x") : "?"}, ${Math.round(buf.length / 1024)} KB`);
  });
}

// ---------- the viewers ----------
const VIEWER_BANNED = [/<(iframe|object|embed|base|frame)\b/i, /<meta[^>]+http-equiv/i, /\b(src|href|action|poster|srcset)\s*=\s*["']?(https?:)?\/\/(?![^"'\s>]*\b(doi\.org|pubmed\.ncbi\.nlm\.nih\.gov|www\.uniprot\.org|www\.ebi\.ac\.uk)\b)/i,
  /<(script|img|link|source|video|audio|track)\b[^>]*\s(src|href)\s*=\s*["']?(https?:)?\/\//i, /@import/i, /url\(\s*["']?(https?:)?\/\//i,
  /\bfetch\s*\(/, /XMLHttpRequest/, /WebSocket/, /EventSource/, /sendBeacon/, /new\s+Worker/, /importScripts/, /document\.cookie/,
  /file:\/\/\/[A-Za-z]/i, /[A-Z]:\\\\?(Users|Documents)/, /user_hash/];
const viewerKeys = [...new Set(files.map(rel).filter(isViewer).map((r) => r.split("/")[2]))];
for (const k of viewerKeys) {
  if (!existsSync(join(DIST, "viewers", k, "index.html"))) fail(`/viewers/${k}/`, "no index.html");
  for (const f of files.filter((f) => rel(f).startsWith(`/viewers/${k}/`))) {
    const txt = readFileSync(f, "utf8");
    for (const re of VIEWER_BANNED) { const m = txt.match(re); if (m) fail(rel(f), `not allowed in a viewer: ${m[0].slice(0, 80)}`); }
    // Every file a viewer loads must ship beside it.
    if (f.endsWith(".html")) for (const m of txt.matchAll(/<script\b[^>]*\ssrc="([^"]+)"/gi)) {
      if (!/^[A-Za-z0-9_.-]+\.js$/.test(m[1]) || !existsSync(join(dirname(f), m[1]))) fail(rel(f), `loads ${m[1]}, which is not a file beside it`);
    }
  }
}
notes.push(`viewers checked: ${viewerKeys.map((k) => `/viewers/${k}/`).join(", ")}`);

// ---------- research data: escaped, and only checked records ----------
const records = new Map([...JSON.parse(readFileSync(join(ROOT, "data", "papers.json"), "utf8")),
  ...JSON.parse(readFileSync(join(ROOT, "data", "grounding.json"), "utf8")),
  ...JSON.parse(readFileSync(join(ROOT, "data", "top10", "checked.json"), "utf8"))].map((r) => [String(r.pmid), r]));
const trialIds = new Set(JSON.parse(readFileSync(join(ROOT, "data", "compounds.json"), "utf8")).map((t) => t.nct));
for (const f of htmlFiles) {
  const html = readFileSync(f, "utf8");
  for (const m of html.matchAll(/https:\/\/pubmed\.ncbi\.nlm\.nih\.gov\/(\d+)\//g)) if (!records.has(m[1])) fail(pageOf(f), `PMID ${m[1]} is not in the checked records`);
  for (const m of html.matchAll(/https:\/\/clinicaltrials\.gov\/study\/(NCT\d+)/g)) if (!trialIds.has(m[1])) fail(pageOf(f), `${m[1]} is not in the checked records`);
}
const researchHtml = existsSync(join(DIST, "research", "index.html")) ? readFileSync(join(DIST, "research", "index.html"), "utf8") : "";
const escText = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
let escapedChecked = 0;
for (const r of records.values()) {
  if (r.scope === "background") continue;
  const title = r.title.replace(/\.$/, "");
  if (!/[&<>"']/.test(title)) continue;
  escapedChecked++;
  if (!researchHtml.includes(escText(title))) fail("/research/", `title not escaped as expected: PMID ${r.pmid}`);
}
notes.push(`research titles containing & < > " ' checked for escaping: ${escapedChecked}`);

// ---------- CSS and the site's JS ----------
for (const f of files.filter((f) => f.endsWith(".css"))) {
  const css = readFileSync(f, "utf8");
  if (/@import/i.test(css)) fail(rel(f), "@import");
  if (/url\(\s*["']?(https?:|\/\/|data:)/i.test(css)) fail(rel(f), "external or data URL in CSS");
  if (/expression\s*\(/i.test(css)) fail(rel(f), "CSS expression");
}
const BANNED_JS = [/localStorage/, /sessionStorage/, /indexedDB/, /document\.cookie/, /\bfetch\s*\(/, /XMLHttpRequest/, /WebSocket/,
  /EventSource/, /sendBeacon/, /\beval\s*\(/, /new\s+Function/, /innerHTML/, /outerHTML/, /insertAdjacentHTML/, /document\.write/,
  /importScripts/, /new\s+Worker/, /setAttribute\(\s*["']style/, /https?:\/\//, /\.submit\s*\(/];
for (const f of files.filter((f) => f.endsWith(".js") && !isViewer(rel(f)))) {
  const js = readFileSync(f, "utf8");
  for (const re of BANNED_JS) if (re.test(js)) fail(rel(f), `uses ${re}`);
}

// ---------- sitemap and robots ----------
const pagePaths = [...htmlFiles, ...viewerHtml].map(pageOf);
const sitemap = existsSync(join(DIST, "sitemap.xml")) ? readFileSync(join(DIST, "sitemap.xml"), "utf8") : "";
const locs = new Set([...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]));
for (const p of pagePaths) {
  if (p === "/404.html") { if (locs.has(ORIGIN + p)) fail("/sitemap.xml", "lists the 404 page"); continue; }
  if (!locs.has(ORIGIN + p)) fail("/sitemap.xml", `missing ${ORIGIN + p}`);
}
for (const l of locs) if (!l.startsWith(ORIGIN + "/") || !pagePaths.includes(l.slice(ORIGIN.length))) fail("/sitemap.xml", `lists ${l}, which is not a page`);
const robots = existsSync(join(DIST, "robots.txt")) ? readFileSync(join(DIST, "robots.txt"), "utf8") : "";
if (!/User-agent: \*\nAllow: \//.test(robots) || !robots.includes(`Sitemap: ${ORIGIN}/sitemap.xml`)) fail("/robots.txt", "should allow all and name the sitemap");
if (!existsSync(join(DIST, "404.html"))) fail("/404.html", "missing");

// ---------- contrast (WCAG 2.x) ----------
// One colour scheme (dark). The tokens are the :root block that follows the "Tokens." comment.
const css = readFileSync(join(ROOT, "assets", "css", "site.css"), "utf8");
const block = (re) => { const m = css.match(re); return m ? Object.fromEntries([...m[1].matchAll(/--([\w-]+):\s*(#[0-9a-fA-F]{6})\b/g)].map((x) => [x[1], x[2]])) : null; };
const tokens = block(/\/\* Tokens\.[\s\S]*?\*\/\s*:root\s*\{([\s\S]*?)\}/);
if (/prefers-color-scheme/.test(css)) fail("site.css", "a second colour scheme: tools/check.mjs checks only the one set of tokens");
const lum = (hex) => {
  const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
};
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
const TEXT = [["text", "bg"], ["text", "panel"], ["text", "panel-2"], ["text", "primary"], ["text-2", "bg"], ["text-2", "panel"], ["text-2", "panel-2"],
  ["text-2", "primary"], ["text-3", "bg"], ["text-3", "panel"], ["text-3", "panel-2"], ["text-3", "win"], ["text-3", "win-bar"], ["accent", "bg"], ["accent", "panel"],
  ["accent", "panel-2"]];
const UI = [["field", "bg"], ["field", "panel-2"], ["accent", "bg"], ["o-good", "panel"], ["o-bad", "panel"], ["o-none", "panel"], ["o-good", "o-track"],
  ["o-bad", "o-track"], ["o-good", "bg"], ["o-bad", "bg"]]; // field borders, focus ring, bars
const contrastLines = [];
if (!tokens) fail("site.css", "could not read the colour tokens");
else {
  for (const [fg, bg] of TEXT) {
    if (!tokens[fg] || !tokens[bg]) { fail("site.css", `missing token --${tokens[fg] ? bg : fg}`); continue; }
    const r = ratio(tokens[fg], tokens[bg]);
    contrastLines.push(`${fg.padEnd(10)} on ${bg.padEnd(11)} ${r.toFixed(2)}`);
    if (r < 4.5) fail("site.css", `--${fg} on --${bg} is ${r.toFixed(2)}:1, needs 4.5:1`);
  }
  for (const [fg, bg] of UI) {
    if (!tokens[fg] || !tokens[bg]) { fail("site.css", `missing token --${tokens[fg] ? bg : fg}`); continue; }
    const r = ratio(tokens[fg], tokens[bg]);
    if (r < 3) fail("site.css", `--${fg} on --${bg} is ${r.toFixed(2)}:1, needs 3:1 for UI`);
  }
}

// ---------- patient-report data: the rules, and every shown number against the data ----------
// A hidden count (null) must have no number on the page at all; every shown count must equal the data.
const SOURCE = communitySource(ROOT, { fixture: process.argv.includes("--fixture") });
if (SOURCE.isFixture && !process.argv.includes("--fixture")) fail("data/community", `no real data (${SOURCE.reason})`);
const C = loadCommunity(SOURCE.dir);
for (const p of checkCommunity(C)) fail(SOURCE.isFixture ? "fixture data" : "data/community", p);
const pageHtml = (p) => { const f = p.endsWith("/") ? join(DIST, p, "index.html") : join(DIST, p); return existsSync(f) ? readFileSync(f, "utf8") : null; };
const spans = (html) => Object.fromEntries([...html.matchAll(/<span class="n" data-f="([^"]+)">([^<]*)<\/span>/g)].map((m) => [m[1], m[2]]));
if (htmlFiles.some((f) => /class="n n-low"|>not shown</.test(readFileSync(f, "utf8")))) fail("dist", `a "not shown" placeholder: hidden counts must simply be left out`);
function rowsIn(p, html) { // data-key -> { field: shown text }
  const out = new Map();
  for (const part of html.split('<li class="trow" ').slice(1)) {
    const key = unesc((part.match(/^data-key="([^"]*)"/) || [])[1] || "");
    const body = part.slice(0, part.indexOf("</li>") >= 0 ? part.indexOf("</li>") : part.length);
    if (out.has(key)) fail(p, `row ${key} appears twice`);
    out.set(key, spans(body));
  }
  return out;
}
const shownRows = (p) => {
  const html = pageHtml(p);
  if (html === null) { fail(p, "page missing"); return new Map(); }
  return rowsIn(p, html);
};
// Every field in exp must be shown with that value when the data has a number, and absent when the
// data hides it; nothing else may be shown.
function matchFields(where, got, exp) {
  for (const [field, v] of Object.entries(exp)) {
    if (v === null || v === undefined) { if (field in got) fail(where, `${field} shows "${got[field]}", but the data hides it`); continue; }
    if (!(field in got)) { fail(where, `${field} not shown`); continue; }
    if (got[field] !== fmt(v)) fail(where, `${field} shows "${got[field]}", data says ${v}`);
  }
  for (const field of Object.keys(got)) if (!(field in exp)) fail(where, `shows ${field}, which is not expected here`);
}
function compare(p, rows, keyOf, expected) {
  const shown = shownRows(p);
  const want = new Map(rows.map((r) => [keyOf(r), r]));
  for (const k of want.keys()) if (!shown.has(k)) fail(p, `row ${k} is missing`);
  for (const [k, got] of shown) {
    if (!want.has(k)) { fail(p, `row ${k} is not in the data`); continue; }
    matchFields(`${p} row ${k}`, got, expected(want.get(k)));
  }
  return shown.size;
}
const outcomes = (o, cats, pre = "") => Object.fromEntries([[pre + "n", o.n], ...cats.map((c) => [pre + c, o[c]])]);
const rowsN = C.treatments.rows.filter((r) => r.n !== null);
const causesN = C.causes.rows.filter((r) => r.n !== null);
const causeExp = (r) => ({ n: r.n, ...(r.stopped && r.stopped.n !== null ? outcomes(r.stopped, STOP_CATS, "stopped.") : {}) });
let compared = 0;
compared += compare("/treatments/", rowsN, (r) => r.key, (r) => outcomes(r, CATS));
for (const t of TYPES) {
  const rows = rowsN.filter((r) => r.by_type && r.by_type[t] && r.by_type[t].n !== null);
  if (!rows.length) { if (pageHtml(`/treatments/${t}/`) !== null) fail(`/treatments/${t}/`, "a view with no data"); continue; }
  compared += compare(`/treatments/${t}/`, rows, (r) => r.key, (r) => outcomes(r.by_type[t], CATS));
}
const fams = (C.treatments.families || []).filter((f) => f.n !== null);
if (fams.length) compared += compare("/treatments/families/", fams, (f) => f.key, (f) => outcomes(f, CATS));
compared += compare("/worse/", rowsN.filter((r) => r.worse !== null), (r) => r.key, (r) => outcomes(r, CATS));
compared += compare("/causes/", causesN, (r) => r.key, causeExp);

// ---------- the downloads: the same totals, nothing under 10 ----------
{
  const dl = files.map(rel).filter((r) => r.startsWith("/download/"));
  if (dl.length !== 5) fail("/download/", `expected 5 files, found ${dl.length}`);
  for (const r of dl) {
    const txt = readFileSync(join(DIST, r), "utf8");
    const nums = [];
    if (r.endsWith(".json")) {
      const j = JSON.parse(txt);
      const walkNums = (o, k = "") => { if (typeof o === "number" && /^(n|helped|worse|no_change|unclear|better|unchanged|mixed_or_unclear|changed_other_things|universe_n)$/.test(k)) nums.push([k, o]); else if (o && typeof o === "object") for (const [kk, v] of Object.entries(o)) walkNums(v, Array.isArray(o) ? k : kk); };
      walkNums({ treatments: j.treatments, causes: j.causes, descriptors: j.descriptors });
      if (JSON.stringify(j).match(/user_hash|"quote|"text"/)) fail(r, "per-person or quoted text in the download");
    } else {
      const [head, ...rows] = txt.trim().split("\n").map((l) => l.split(","));
      for (const row of rows) row.forEach((v, i) => { if (/^\d+$/.test(v) && head[i] !== "out_of") nums.push([head[i], Number(v)]); });
    }
    const low = nums.filter(([, v]) => v < 10);
    if (low.length) fail(r, `${low.length} counts under 10, e.g. ${low[0][0]}=${low[0][1]}`);
    if (!nums.length) fail(r, "no counts found");
  }
}
const home = pageHtml("/") || "";
compared++;

// The look-up pages: one per treatment or cause row, each block checked against the data.
const reportKeys = new Map(); // path -> label, from the A to Z page
const azHtml = pageHtml("/reports/") || "";
for (const m of azHtml.matchAll(/<li data-k="[^"]*"(?: id="[^"]*")?><a href="(\/reports\/[a-z0-9-]+\/)">([^<]*)<\/a>/g)) reportKeys.set(m[1], unesc(m[2]));
const entryKeys = new Set([...rowsN.map((r) => r.key), ...causesN.map((r) => r.key)]);
if (reportKeys.size !== entryKeys.size) fail("/reports/", `lists ${reportKeys.size} entries, the data has ${entryKeys.size}`);
const reportFiles = htmlFiles.map(pageOf).filter((p) => /^\/reports\/[^/]+\/$/.test(p));
if (reportFiles.length !== entryKeys.size) fail("/reports/", `${reportFiles.length} look-up pages, the data has ${entryKeys.size} entries`);
const tByKey = new Map(rowsN.map((r) => [r.key, r]));
const cByKey = new Map(causesN.map((r) => [r.key, r]));
const famByKey = new Map(fams.map((f) => [f.key, f]));
const seenKeys = new Set();
for (const p of reportFiles) {
  const html = pageHtml(p);
  const main = html.slice(html.indexOf("<main"), html.indexOf("</main>"));
  const blocks = new Map();
  for (const part of main.split('<section class="blk').slice(1)) {
    const b = (part.match(/^[^>]*data-b="([a-z]+)"/) || [])[1];
    blocks.set(b, part.slice(0, part.indexOf("</section>")));
  }
  const key = unesc((main.match(/<p class="kicker" data-entry="([^"]*)">/) || [])[1] || "");
  if (!entryKeys.has(key)) { fail(p, `no entry key, or one not in the data: "${key}"`); continue; }
  if (seenKeys.has(key)) fail(p, `a second page for ${key}`);
  seenKeys.add(key);
  const t = tByKey.get(key), c = cByKey.get(key);
  compared++;
  if (c) {
    matchFields(`${p} named`, spans(blocks.get("named") || ""), { n: c.n });
    if (c.stopped && c.stopped.n !== null) matchFields(`${p} stopped`, spans(blocks.get("stopped") || ""), outcomes(c.stopped, STOP_CATS));
    else if (blocks.has("stopped")) fail(p, "a stopped block the data does not have");
  } else if (blocks.has("named") || blocks.has("stopped")) fail(p, "cause blocks for something nobody named as a cause");
  if (t) {
    matchFields(`${p} tried`, spans(blocks.get("tried") || ""), { ...outcomes(t, CATS), changed_other_things: Number.isInteger(t.changed_other_things) ? t.changed_other_things : null });
    const typed = TYPES.filter((ty) => t.by_type && t.by_type[ty] && t.by_type[ty].n !== null);
    if (typed.length) {
      const got = rowsIn(p, blocks.get("types") || "");
      for (const ty of typed) { if (!got.has(ty)) fail(p, `timing type ${ty} missing`); else matchFields(`${p} ${ty}`, got.get(ty), outcomes(t.by_type[ty], CATS)); }
      for (const k of got.keys()) if (!typed.includes(k)) fail(p, `timing type ${k} is not in the data`);
    } else if (blocks.has("types")) fail(p, "timing types the data does not have");
    const fam = t.family && famByKey.get(t.family);
    const famShown = (main.match(/data-f="family\.n">([^<]*)</) || [])[1];
    if (fam && famShown !== fmt(fam.n)) fail(p, `family shows "${famShown}", data says ${fam.n}`);
    if (!fam && famShown !== undefined) fail(p, "a family count the data does not have");
  } else if (blocks.has("tried") || blocks.has("types")) fail(p, "treatment blocks for something nobody tried");
}
for (const k of entryKeys) if (!seenKeys.has(k)) fail("/reports/", `no look-up page for ${k}`);

// The worse list must be sorted by how many said worse, every other list by n.
const order = (p, field) => [...shownRows(p).values()].map((f) => Number(String(f[field]).replace(/,/g, "")));
for (const [p, field] of [["/worse/", "worse"], ["/causes/", "n"], ["/treatments/families/", "n"]]) {
  const v = order(p, field);
  if (v.some((x, i) => i && x > v[i - 1])) fail(p, `not sorted by ${field}, largest first`);
}
notes.push(`patient-report rows and blocks compared with ${SOURCE.isFixture ? "the FAKE fixture" : "data/community"}: ${compared}`);

// ---------- report ----------
console.log("Words in <main> (data lists not counted):");
for (const [p, n] of wordReport) if (!/^\/reports\/[^/]+\/$/.test(p)) console.log(`  ${p.padEnd(24)} ${String(n).padStart(5)}${budgetFor(p) ? `  (budget about ${budgetFor(p)})` : ""}`);
const rw = wordReport.filter(([p]) => /^\/reports\/[^/]+\/$/.test(p)).map(([, n]) => n);
if (rw.length) console.log(`  /reports/<entry>/ x${rw.length}  ${Math.min(...rw)} to ${Math.max(...rw)}  (budget about 45)`);
console.log("Text contrast:");
for (const l of contrastLines) console.log("  " + l);
for (const n of notes) console.log(n);
console.log(`Checked ${htmlFiles.length} pages, ${viewerHtml.length} viewers, ${files.length} files.`);
if (failures.length) {
  console.error(`\n${failures.length} failure(s):`);
  for (const f of failures) console.error("  - " + f);
  process.exit(1);
}
console.log("All checks passed.");
