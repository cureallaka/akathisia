// akathisia.ai build: `node build.mjs [--fixture]` writes dist/.
// Node built-ins only. No network. Fails loudly on anything it can't vouch for:
// an unknown {{placeholder}}, a PMID or NCT id that is not in the checked records,
// a record whose link is not the canonical PubMed / ClinicalTrials.gov URL, community
// data that breaks the publishing rules (a count under 10, a suppressed count that can be
// worked out from the others; see tools/community-data.mjs), or a viewer file of the wrong
// type or over the 25 MiB Cloudflare limit.
//
// The home page: the patient reports with real rows, then the six maps as figures. The viewers
// are copied as they are from viewers/<name>/ to dist/viewers/<name>/ and get their own headers
// (see HEADERS). The map figures live in assets/shots/ (tools/screenshots.mjs makes them).

import { readFileSync, writeFileSync, mkdirSync, rmSync, readdirSync, copyFileSync, statSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";
import { join, dirname, extname, basename } from "node:path";
import { fileURLToPath } from "node:url";
import { communitySource, loadCommunity, checkCommunity, CATS, STOP_CATS, TYPES, KINDS, fmt } from "./tools/community-data.mjs";

const ROOT = dirname(fileURLToPath(import.meta.url));
const SRC = join(ROOT, "src");
const ASSETS = join(ROOT, "assets");
const DATA = join(ROOT, "data");
const VIEWERS = join(ROOT, "viewers");
const DIST = join(ROOT, "dist");

export const SITE = {
  origin: "https://akathisia.ai",
  updated: "2026-12-12",
  // Where the open code and data live.
  repo: "https://github.com/cureallaka/akathisia",
};

// The security headers. tools/check.mjs holds its own copy of both policies and compares.
const CSP = [
  "default-src 'none'", "script-src 'self'", "style-src 'self'", "img-src 'self'", "font-src 'self'",
  "manifest-src 'self'", "connect-src 'none'", "media-src 'none'", "object-src 'none'", "frame-src 'none'",
  "worker-src 'none'", "form-action 'none'", "frame-ancestors 'none'", "base-uri 'none'", "upgrade-insecure-requests",
].join("; ");
// The viewers are single files with inline scripts and styles. Still nothing from other hosts.
const VIEWER_CSP = [
  "default-src 'none'", "script-src 'self' 'unsafe-inline'", "style-src 'self' 'unsafe-inline'", "img-src 'self' data:",
  "font-src 'self' data:", "connect-src 'self'", "frame-ancestors 'none'", "base-uri 'none'", "form-action 'none'",
].join("; ");
const HEADERS = `# Cloudflare static-assets response headers for akathisia.ai (written by build.mjs).
# Rules apply in order. A header set by two matching rules is joined with a comma, and
# "! Name" removes only what earlier rules set, so a rule that replaces a header detaches it
# first and then sets its own. Cache-Control is set only on paths no other Cache-Control rule matches.

/*
  Content-Security-Policy: ${CSP}
  Strict-Transport-Security: max-age=63072000; includeSubDomains
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
  Permissions-Policy: accelerometer=(), camera=(), geolocation=(), gyroscope=(), magnetometer=(), microphone=(), payment=(), usb=(), interest-cohort=(), browsing-topics=()
  Cross-Origin-Opener-Policy: same-origin
  Cross-Origin-Resource-Policy: same-origin
  X-Frame-Options: DENY

# The viewers: their own policy (inline code allowed). Nothing may frame them.
/viewers/*
  ! Content-Security-Policy
  Content-Security-Policy: ${VIEWER_CSP}

# Pages: the browser may keep a copy but checks for a new one on every visit (ETag).
/
  Cache-Control: public, max-age=0, must-revalidate
/:page/
  Cache-Control: public, max-age=0, must-revalidate
/:section/:page/
  Cache-Control: public, max-age=0, must-revalidate
/404.html
  Cache-Control: public, max-age=0, must-revalidate
# Viewer data files are not fingerprinted: checked on every visit too.
/viewers/:viewer/:file
  Cache-Control: public, max-age=0, must-revalidate

# Fingerprinted files: the name changes when the content does.
/assets/*
  Cache-Control: public, max-age=31536000, immutable
`;

// Old addresses: pages that were removed, and the first version's, all land on the home page.
const REMOVED = ["about", "help", "card", "for-families", "what-it-is", "what-to-do", "clinicians", "free", "doctor-note", "calm"];
const REDIRECTS = REMOVED.flatMap((p) => [[`/${p}/`, "/"], [`/${p}`, "/"]]);

// ---------- helpers ----------
const read = (p) => readFileSync(p, "utf8");
const sha = (buf) => createHash("sha256").update(buf).digest("hex").slice(0, 10);
const fail = (msg) => { throw new Error(msg); };

export function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

const PUBMED = /^https:\/\/pubmed\.ncbi\.nlm\.nih\.gov\/(\d{1,9})\/$/;
const CTGOV = /^https:\/\/clinicaltrials\.gov\/study\/(NCT\d{8})$/;

function pubmedUrl(pmid) {
  if (!/^\d{1,9}$/.test(String(pmid))) fail(`bad PMID: ${pmid}`);
  const u = `https://pubmed.ncbi.nlm.nih.gov/${pmid}/`;
  if (!PUBMED.test(u)) fail(`bad PubMed URL for ${pmid}`);
  return u;
}
function ctgovUrl(nct) {
  if (!/^NCT\d{8}$/.test(String(nct))) fail(`bad NCT id: ${nct}`);
  const u = `https://clinicaltrials.gov/study/${nct}`;
  if (!CTGOV.test(u)) fail(`bad ClinicalTrials.gov URL for ${nct}`);
  return u;
}

// Generated data lists sit between these markers; word budgets count only the prose around them.
const DATA_OPEN = "<!--data-->";
const DATA_CLOSE = "<!--/data-->";
const dataRegion = (html) => `${DATA_OPEN}\n${html}\n${DATA_CLOSE}`;

// ---------- records ----------
const papers = JSON.parse(read(join(DATA, "papers.json")));
const grounding = JSON.parse(read(join(DATA, "grounding.json")));
const trials = JSON.parse(read(join(DATA, "compounds.json")));

const RECORDS = new Map();
for (const r of [...papers, ...grounding]) {
  if (RECORDS.has(r.pmid)) fail(`duplicate PMID ${r.pmid}`);
  if (r.url !== pubmedUrl(r.pmid)) fail(`record ${r.pmid} has a non-canonical url: ${r.url}`);
  RECORDS.set(r.pmid, r);
}
const TRIALS = new Map();
for (const t of trials) {
  if (TRIALS.has(t.nct)) fail(`duplicate trial ${t.nct}`);
  if (t.url !== ctgovUrl(t.nct)) fail(`trial ${t.nct} has a non-canonical url: ${t.url}`);
  TRIALS.set(t.nct, t);
}

// ---------- community data ----------
const SOURCE = communitySource(ROOT, { fixture: process.argv.includes("--fixture") });
const C = loadCommunity(SOURCE.dir);
const problems = checkCommunity(C);
if (problems.length) fail(`community data (${SOURCE.dir}) breaks the publishing rules:\n  ${problems.join("\n  ")}`);
if (SOURCE.isFixture) console.warn(`WARNING: built from the FAKE fixture (${SOURCE.reason}). tools/check.mjs will fail this build. Do not deploy.`);

const byN = (get) => (a, b) => (get(b) - get(a)) || String(a.label).localeCompare(String(b.label));
// Rows the export filed under two spellings of one thing stay separate (one person may be in
// both), but a variant row is listed right after its main row.
function withVariants(sorted) {
  const keys = new Set(sorted.map((r) => r.key));
  const isVariant = (r) => r.variant_of && keys.has(r.variant_of);
  return sorted.filter((r) => !isVariant(r)).flatMap((r) => [r, ...sorted.filter((v) => isVariant(v) && v.variant_of === r.key)]);
}
const TROWS = withVariants(C.treatments.rows.filter((r) => r.n !== null).sort(byN((r) => r.n)));
const FAMILIES = (C.treatments.families || []).filter((f) => f.n !== null).sort(byN((f) => f.n));
const FAMILY = new Map((C.treatments.families || []).map((f) => [f.key, f]));
const TLABEL = new Map(C.treatments.rows.map((r) => [r.key, r.label]));
const CROWS = C.causes.rows.filter((r) => r.n !== null).sort(byN((r) => r.n));
const DROWS = (C.descriptors.rows || []).filter((d) => d.n !== null).sort(byN((d) => d.n));
const typeRow = (r, t) => (r.by_type && r.by_type[t] && r.by_type[t].n !== null ? r.by_type[t] : null);
// Shown in one order on every page and viewer: acute, tardive, withdrawal, chronic.
const TYPE_ORDER = ["acute", "tardive", "withdrawal", "chronic"];
const SHOWN_TYPES = [...TYPES].sort((a, b) => TYPE_ORDER.indexOf(a) - TYPE_ORDER.indexOf(b));
const VIEW_TYPES = SHOWN_TYPES.filter((t) => TROWS.some((r) => typeRow(r, t)));

const KIND_LABEL = { medicine: "Medicine", supplement: "Supplement", "non-drug": "Non-drug", other: "Other" };
const KIND_CHIP = { medicine: "Medicines", supplement: "Supplements", "non-drug": "Non-drug", other: "Other" };
const TYPE_LABEL = { acute: "Acute", chronic: "Chronic", withdrawal: "Withdrawal", tardive: "Tardive" };
// Short words for the counts line. Treatment "worse" also counts people who stopped it for side
// effects (meta.definitions.worse); /method/ says so.
const T_WORD = { worse: "worse", helped: "helped", no_change: "no change", unclear: "unclear" };
const S_WORD = { worse: "worse", better: "better", unchanged: "no change", mixed_or_unclear: "unclear" };
const OUT_CLASS = { helped: "o-good", no_change: "o-none", unclear: "o-unclear", worse: "o-bad",
  better: "o-good", unchanged: "o-none", mixed_or_unclear: "o-unclear" };
const CLASS_LABEL = { antipsychotic: "Antipsychotic", benzodiazepine: "Benzodiazepine", antiemetic: "Anti-sickness medicine",
  ssri: "SSRI antidepressant", antidepressant: "Antidepressant", antihistamine: "Antihistamine" };
const TREAT_PEOPLE = C.meta.people_reporting_treatments ?? C.meta.people_counted;
const humanize = (k) => { const s = String(k).replace(/[-_]+/g, " ").trim(); return s.charAt(0).toUpperCase() + s.slice(1); };

// A count of people. data-f names the field, so tools/check.mjs can compare every shown number
// with the data. A hidden count (null: under 10, or hidden to protect one under 10) is never
// printed and never used in arithmetic: it simply has no number on the page.
function num(v, field) {
  if (v === null || v === undefined) fail(`num() called with a hidden ${field}`);
  return `<span class="n" data-f="${esc(field)}">${esc(fmt(v))}</span>`;
}

// ---------- one entry per treatment or cause: the look-up pages at /reports/<slug>/ ----------
const slugify = (k) => String(k).toLowerCase().normalize("NFKD").replace(/[̀-ͯ]/g, "").replace(/['’]/g, "")
  .replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
const ENTRY = new Map(); // key -> { key, label, kind, t, c, slug }
for (const r of TROWS) ENTRY.set(r.key, { key: r.key, label: r.label, kind: r.kind, t: r, c: null });
for (const r of CROWS) {
  const e = ENTRY.get(r.key);
  if (e) e.c = r;
  else ENTRY.set(r.key, { key: r.key, label: r.label, kind: "medicine", t: null, c: r });
}
{
  const taken = new Set();
  const size = (e) => Math.max(e.t ? e.t.n : 0, e.c ? e.c.n : 0);
  const order = [...ENTRY.values()].sort((a, b) => (!!(a.t && a.t.variant_of) - !!(b.t && b.t.variant_of)) || (size(b) - size(a)) || a.key.localeCompare(b.key));
  for (const e of order) {
    let s = slugify(e.key) || "entry";
    if (taken.has(s)) { let i = 2; while (taken.has(`${s}-${i}`)) i++; s = `${s}-${i}`; }
    taken.add(s);
    e.slug = s;
  }
}
const reportUrl = (key) => `/reports/${ENTRY.get(key).slug}/`;
const azKey = (e) => e.label.replace(/^(an?|the)\s+/i, "");
const azLabel = (e) => { const s = azKey(e); return s.charAt(0).toUpperCase() + s.slice(1); };
const ENTRIES_AZ = [...ENTRY.values()].sort((a, b) => azKey(a).localeCompare(azKey(b), "en", { sensitivity: "base" }));

// The stacked bar: an SVG whose geometry is in attributes (no inline style), widths in thousandths
// of the row's n. "Worse" is always first, so it starts at the same left edge on every row and is
// easy to compare down a list: reports of things getting worse are the most informative part.
// Hidden cells are not split out: their combined size (n minus the shown cells, which anyone can
// work out from the page, and which the export keeps at 10 or more) is one dashed "rest" segment
// at the end. aria-hidden: the counts line under the bar carries the same information as text.
const T_ORDER = ["worse", "helped", "no_change", "unclear"];
const S_ORDER = ["worse", "better", "unchanged", "mixed_or_unclear"];
if (T_ORDER.slice().sort().join() !== CATS.slice().sort().join() || S_ORDER.slice().sort().join() !== STOP_CATS.slice().sort().join()) throw new Error("display orders out of step with the data categories");
const hasHidden = (o, cats) => cats.some((c) => o[c] === null);
function bar(o, cats) {
  const W = 1000, GAP = 5;
  const parts = [];
  let shown = 0;
  for (const c of cats) if (Number.isInteger(o[c]) && o[c] > 0) { parts.push({ cls: OUT_CLASS[c], w: (o[c] / o.n) * W }); shown += o[c]; }
  if (hasHidden(o, cats) && o.n - shown > 0) parts.push({ cls: "o-rest", w: ((o.n - shown) / o.n) * W });
  if (!shown) return "";
  let x = 0;
  const rects = parts.map((p, i) => {
    const w = i < parts.length - 1 ? Math.max(p.w - GAP, 0.5) : p.w;
    const r = `<rect class="${p.cls}" x="${x.toFixed(1)}" y="0" width="${w.toFixed(1)}" height="10"/>`;
    x += p.w;
    return r;
  }).join("");
  return `<svg class="bar" viewBox="0 0 ${W} 10" preserveAspectRatio="none" aria-hidden="true" focusable="false">${rects}</svg>`;
}
// The counts line: "109 worse · 341 helped · 197 no change · 194 unclear". Hidden cells are left
// out, and "rest not broken down" stands for them (the dashed segment).
function counts(o, cats, prefix = "", lead = "") {
  const W = cats === S_ORDER ? S_WORD : T_WORD;
  const items = cats.filter((c) => o[c] !== null && o[c] !== undefined)
    .map((c) => `<span class="c"><i class="sw ${OUT_CLASS[c]}" aria-hidden="true"></i>${num(o[c], prefix + c)} ${W[c]}</span>`);
  if (hasHidden(o, cats)) items.push(`<span class="c c-rest"><i class="sw o-rest" aria-hidden="true"></i>${items.length ? "rest not broken down" : "too few to break down"}</span>`);
  return `<p class="counts">${lead ? `<span class="c c-lead">${lead}</span> ` : ""}${items.join(" ")}</p>`;
}
// The one caveat every data page carries, with the link to the rest.
const CAVEAT = `<p class="caveat">Counted by AI from people’s own reports. Not a trial: nearly everything helped about half who tried it. <a href="/method/">How it was counted</a></p>`;

function treatmentRow(r, view, { link = true } = {}) {
  const o = view === "all" ? r : typeRow(r, view);
  const fam = r.family && FAMILY.get(r.family) ? FAMILY.get(r.family).label : "";
  const main = r.variant_of && TROWS.find((x) => x.key === r.variant_of);
  const k = [r.label, KIND_LABEL[r.kind], fam].join(" ").toLowerCase();
  const name = link ? `<a class="trow-name" href="${reportUrl(r.key)}">${esc(r.label)}</a>` : `<span class="trow-name">${esc(r.label)}</span>`;
  return `<li class="trow" data-key="${esc(r.key)}" data-kind="${esc(r.kind)}" data-k="${esc(k)}">` +
    `<div class="trow-head">${name}<span class="trow-n">${num(o.n, "n")}<span class="unit"> people</span></span></div>` +
    (main ? `<span class="trow-meta">Second spelling of ${esc(main.label)}. One person may be in both.</span>` : "") +
    bar(o, T_ORDER) + counts(o, T_ORDER) + `</li>`;
}
function familyRow(f) {
  const members = [...new Set((f.members || []).map((m) => TLABEL.get(m) || humanize(m)))].map(esc);
  const more = Number.isInteger(f.members_without_row) && f.members_without_row > 0 ? ` and ${f.members_without_row} more` : "";
  return `<li class="trow" data-key="${esc(f.key)}" id="fam-${esc(slugify(f.key))}">` +
    `<div class="trow-head"><span class="trow-name">${esc(f.label)}</span><span class="trow-n">${num(f.n, "n")}<span class="unit"> people</span></span></div>` +
    (members.length ? `<span class="trow-meta">${members.join(", ")}${more}</span>` : "") +
    bar(f, T_ORDER) + counts(f, T_ORDER) + `</li>`;
}
function causeRow(r) {
  const s = r.stopped;
  let stop = "";
  // A whole stopped block is null when fewer than 10 people described stopping it ("hidden"),
  // or when it was not counted at all; only the first is worth a line.
  if (s && s.n !== null) stop = bar(s, S_ORDER) + counts(s, S_ORDER, "stopped.", `${num(s.n, "stopped.n")} stopped or lowered it:`);
  else if ((s && s.n === null) || r.stopped_status === "hidden") stop = `<p class="sub">Fewer than 10 described stopping it.</p>`;
  return `<li class="trow" data-key="${esc(r.key)}">` +
    `<div class="trow-head"><a class="trow-name" href="${reportUrl(r.key)}">${esc(r.label)}</a><span class="trow-n">${num(r.n, "n")}<span class="unit"> named it</span></span></div>` +
    stop + `</li>`;
}

// ---------- assets ----------
rmSync(DIST, { recursive: true, force: true });
mkdirSync(join(DIST, "assets"), { recursive: true });

const ASSET = new Map(); // "css/site.css" -> "/assets/site.<hash>.css"
function emit(rel, buf) {
  const ext = extname(rel);
  const name = `${basename(rel, ext)}.${sha(buf)}${ext}`;
  writeFileSync(join(DIST, "assets", name), buf);
  ASSET.set(rel, `/assets/${name}`);
}

// chrome.css (tokens, header, notice) is shared: in front of site.css for the pages, and with
// viewers.css as pointer.css, the one stylesheet the build adds to every viewer.
const cssFile = (n) => {
  const t = read(join(ASSETS, "css", n));
  if (/url\(/.test(t)) fail(`${n}: no url() expected (system fonts only)`);
  return t.replace(/\/\*[\s\S]*?\*\//g, "").replace(/\n\s*\n+/g, "\n");
};
const CHROME_CSS = cssFile("chrome.css");
emit("css/site.css", Buffer.from(CHROME_CSS + cssFile("site.css")));
emit("css/pointer.css", Buffer.from(CHROME_CSS + cssFile("viewers.css")));
for (const f of readdirSync(join(ASSETS, "js")).filter((f) => f.endsWith(".js")).sort()) {
  emit(`js/${f}`, readFileSync(join(ASSETS, "js", f)));
}
emit("favicon.svg", readFileSync(join(ASSETS, "favicon.svg")));
const SHOTS = join(ASSETS, "shots");
if (existsSync(SHOTS)) for (const f of readdirSync(SHOTS).filter((f) => /\.(webp|jpg|png)$/.test(f)).sort()) {
  emit(`shots/${f}`, readFileSync(join(SHOTS, f)));
}

// ---------- the shared header ----------
// One bar on every page and every viewer: the wordmark, the four page links, and a Maps menu.
const VIEWER_NAMES = { brainmap: "Brain map", engine: "Mechanism map", census: "Target ideas", schema: "Schema map",
  vendormap: "Vendor map", evidence: "Evidence records" };
const VIEWER_HREF = { schema: "/viewers/schema/#src=both&v=map" };
const NAV = [["/reports/", "A to Z"], ["/treatments/", "Tried"], ["/causes/", "Causes"], ["/research/", "Research"], ["/method/", "Method"]];
function chromeHeader(current, name) {
  const cur = (h) => (h === current ? ' aria-current="page"' : "");
  const links = NAV.map(([h, l]) => `<a href="${h}"${cur(h)}>${l}</a>`).join("");
  const maps = Object.entries(VIEWER_NAMES).map(([k, n]) => {
    const h = `/viewers/${k}/`;
    return `<a href="${esc(VIEWER_HREF[k] || h)}"${cur(h)}>${esc(n)}</a>`;
  }).join("");
  return `<header class="pt-head"><a class="pt-mark" href="/"><svg class="pt-glyph" viewBox="0 0 28 16" aria-hidden="true"><path d="M1 8.5c2 0 2.4-5 4.3-5s2.2 9 4.4 9 2.3-11 4.6-11 2.1 12 4.4 12 2.2-8 4.2-8 1.8 3 3.1 3"/></svg><span>akathisia.ai</span></a>` +
    (name ? `<span class="pt-sep" aria-hidden="true">/</span><span class="pt-name">${esc(name)}</span>` : "") +
    `<nav class="pt-nav" aria-label="Main">${links}<details class="pt-menu${String(current).startsWith("/viewers/") ? " pt-on" : ""}"><summary><span class="pt-wide">Maps</span><span class="pt-narrow">Menu</span></summary><div class="pt-pop">` +
    `<div class="pt-pages"><div class="pt-k">Pages</div>${links}</div><div class="pt-k">Maps</div>` +
    `<a href="/"${cur("/")}>All, side by side</a>${maps}</div></details></nav></header>`;
}

// ---------- the viewers: copied, then given the site's header and colours ----------
// Each viewer is a single file from its own project. The build adds four things and changes nothing
// else: data-pointer/data-theme on <html>, pointer.css after the viewer's own styles, a one-line
// script that hides the header when the home page previews the viewer in a frame, and the header.
function skinViewer(k, html) {
  if (!VIEWER_NAMES[k]) fail(`viewer ${k} has no name in VIEWER_NAMES`);
  const link = `<link rel="stylesheet" href="${ASSET.get("css/pointer.css")}">` +
    `<script>if (self !== top) document.documentElement.classList.add("pt-framed");</script>`;
  const head = chromeHeader(`/viewers/${k}/`, VIEWER_NAMES[k]);
  if (/<html\b/i.test(html)) {
    html = html.replace(/<html\b([^>]*)>/i, (m, a) => `<html${a.replace(/\sdata-theme="[^"]*"/i, "")} data-pointer="${k}" data-theme="dark">`);
  } else {
    html = `<!doctype html><html lang="en" data-pointer="${k}" data-theme="dark"><meta charset="utf-8">` +
      `<meta name="viewport" content="width=device-width, initial-scale=1">` + html;
  }
  if (/<\/head>/i.test(html)) html = html.replace(/<\/head>/i, `${link}</head>`);
  else { const i = html.lastIndexOf("</style>"); if (i < 0) fail(`viewer ${k}: no </head> or </style>`); html = html.slice(0, i + 8) + link + html.slice(i + 8); }
  if (/<body\b[^>]*>/i.test(html)) html = html.replace(/<body\b[^>]*>/i, (m) => m + head);
  else { const i = html.indexOf(link) + link.length; html = html.slice(0, i) + head + html.slice(i); }
  return html;
}
const MAX_FILE = 25 * 1024 * 1024; // Cloudflare's per-file limit is 25 MiB
const VIEWER_KEYS = existsSync(VIEWERS) ? readdirSync(VIEWERS).filter((d) => statSync(join(VIEWERS, d)).isDirectory()).sort() : [];
for (const k of VIEWER_KEYS) {
  if (!/^[a-z0-9-]+$/.test(k)) fail(`viewer folder name not allowed: ${k}`);
  const files = readdirSync(join(VIEWERS, k));
  if (!files.includes("index.html")) fail(`viewer ${k} has no index.html`);
  mkdirSync(join(DIST, "viewers", k), { recursive: true });
  for (const f of files) {
    const p = join(VIEWERS, k, f);
    const st = statSync(p);
    if (!st.isFile()) fail(`viewer ${k}: ${f} is not a plain file`);
    if (![".html", ".js"].includes(extname(f)) || !/^[A-Za-z0-9_.-]+$/.test(f)) fail(`viewer ${k}: file not allowed: ${f}`);
    if (st.size >= MAX_FILE) fail(`viewer ${k}: ${f} is ${st.size} bytes, over the 25 MiB limit`);
    if (f === "index.html") writeFileSync(join(DIST, "viewers", k, f), skinViewer(k, readFileSync(p, "utf8")));
    else copyFileSync(p, join(DIST, "viewers", k, f));
  }
}

// ---------- partials ----------
const partial = (n) => read(join(SRC, "partials", n)).trim();
const LAYOUT = partial("layout.html");
const FOOTER = partial("footer.html").replace("{{repo}}", esc(SITE.repo));
const BANNER = SOURCE.isFixture ? `<p class="fixture-banner">Test build. The patient-report numbers on this site are fake.</p>` : "";

// ---------- the home page ----------
// The patient reports, then one figure per map, in this order. A figure is assets/shots/<key>.webp (1280x800).
const CARDS = [
  { key: "reports", project: "cureallaka", title: "Patient reports", href: "/reports/",
    desc: () => `What ${num(C.meta.people_counted, "people_counted")} people said caused it, helped, or made it worse.` },
  { key: "brainmap", project: "akapath", title: "Brain map", href: "/viewers/brainmap/",
    desc: () => "1,225 pathways and 1,326 targets by body system." },
  { key: "engine", project: "akagen", title: "Mechanism map", href: "/viewers/engine/",
    desc: () => "AI-proposed mechanism families, wired to the symptoms each explains." },
  { key: "census", project: "akagen", title: "Target ideas", href: "/viewers/census/",
    desc: () => "Gene candidates by state, then the acute effect map." },
  { key: "schema", project: "cureallaka", title: "Schema map", href: "/viewers/schema/#src=both&v=map",
    desc: () => "Drugs, receptors, regions and symptoms around akathisia, colored by claim." },
  { key: "vendormap", project: "vendor-analysis", title: "Vendor map", href: "/viewers/vendormap/",
    desc: () => "242 research-chemical items on 18 mechanism families. Store names withheld; not a buying guide." },
  { key: "evidence", project: "vendor-analysis", title: "Evidence records", href: "/viewers/evidence/",
    desc: () => "241 compounds, with cited findings per state." },
];
for (const c of CARDS) {
  const m = c.href.match(/^\/viewers\/([a-z0-9-]+)\//);
  if (m && !VIEWER_KEYS.includes(m[1])) fail(`card ${c.key} points at a missing viewer: ${c.href}`);
}
for (const k of VIEWER_KEYS) if (!CARDS.some((c) => c.href.startsWith(`/viewers/${k}/`))) fail(`viewer ${k} has no card on the home page`);

function homeBlock() {
  const rep = CARDS[0];
  const mrow = (r, o, cats, n = o.n) => `<li class="mrow"><div class="mrow-head"><a class="mrow-name" href="${reportUrl(r.key)}">${esc(r.label)}</a>` +
    `<span class="mrow-n">${num(n, "n")}</span></div>${bar(o, cats)}</li>`;
  const tried = TROWS.filter((r) => !r.variant_of).slice(0, 6).map((r) => mrow(r, r, T_ORDER)).join("");
  const caused = CROWS.filter((r) => r.stopped && r.stopped.n !== null).slice(0, 6).map((r) => mrow(r, r.stopped, S_ORDER, r.n)).join("");
  const sw = (c, w) => `<span class="c"><i class="sw ${c}" aria-hidden="true"></i>${w}</span>`;
  const hero = `<section class="hero" aria-labelledby="h-rep"><div class="hero-intro"><div><h2 id="h-rep" class="hero-title"><a href="${rep.href}">${esc(rep.title)}</a></h2>` +
    `<p class="hero-desc">${rep.desc()}</p></div><p class="mlegend">${sw("o-bad", "worse")}${sw("o-good", "helped or better")}${sw("o-none", "no change")}${sw("o-unclear", "unclear")}${sw("o-rest", "not broken down")}</p>` +
    `</div>` +
    `<div class="hero-col"><h3 class="mhead">Most tried <span>people</span></h3><p class="msub">Bars: after trying it.</p>${DATA_OPEN}<ol class="mini">${tried}</ol>${DATA_CLOSE}<p class="more"><a href="/treatments/">All ${TROWS.length}</a> · <a href="/worse/">What made it worse</a></p></div>` +
    `<div class="hero-col"><h3 class="mhead">Named as the cause <span>people</span></h3><p class="msub">Bars: how they were after stopping it.</p>${DATA_OPEN}<ol class="mini">${caused}</ol>${DATA_CLOSE}<p class="more"><a href="/causes/">All ${CROWS.length}</a></p></div></section>`;
  const fig = (c) => { const s = ASSET.get(`shots/${c.key}.webp`); return s ? `<img src="${s}" alt="Part of the ${esc(c.title)}" loading="lazy" width="1280" height="800">` : ""; };
  const maps = CARDS.slice(1).map((c) => `<li><a class="map" href="${esc(c.href)}"><span class="map-fig">${fig(c)}</span>` +
    `<span class="map-name">${esc(c.title)}</span><span class="map-desc">${c.desc()}</span></a></li>`).join("");
  return hero + `<section class="maps" aria-labelledby="h-maps"><div class="maps-head"><h2 id="h-maps">Maps</h2><span class="pt-note">Hypothesis · not medical advice</span></div><ul class="map-grid">${maps}</ul></section>`;
}
// ---------- research page ----------
function cite(pmid, label) {
  if (!RECORDS.has(pmid)) fail(`PMID ${pmid} is not in the checked records`);
  return `<a href="${pubmedUrl(pmid)}" rel="noopener noreferrer">${esc(label ?? pmid)}</a>`;
}
function citeTrial(nct, label) {
  if (!TRIALS.has(nct)) fail(`${nct} is not in the checked records`);
  return `<a href="${ctgovUrl(nct)}" rel="noopener noreferrer">${esc(label ?? nct)}</a>`;
}
const DESIGN = {
  "RCT": "Randomized trial", "controlled trial": "Controlled trial", "uncontrolled trial": "Uncontrolled trial",
  "RCT secondary analysis": "Analysis within a randomized trial", "meta-analysis": "Meta-analysis",
  "systematic review": "Systematic review", "guideline": "Guideline", "review": "Review", "cohort": "Cohort study",
  "case-control": "Case-control study", "cross-sectional": "Cross-sectional study", "observational": "Observational study",
  "case series": "Case series", "case report": "Case report", "measurement study": "Rating scale study",
  "experimental": "Experimental study", "clinical report": null,
};
function paperItem(r) {
  if (!(r.type in DESIGN)) fail(`unknown design "${r.type}" on ${r.pmid}`);
  const title = String(r.title).replace(/\.$/, "");
  const design = DESIGN[r.type];
  const meta = [r.year, design, r.journalAbbrev].filter(Boolean).map(esc).join(" · ");
  const key = [title, r.authors, r.journalAbbrev, r.year, design || "", r.pmid, (r.topics || []).join(" ")].join(" ").toLowerCase();
  return `<li data-k="${esc(key)}"><a href="${pubmedUrl(r.pmid)}" rel="noopener noreferrer">${esc(title)}</a>` +
    `<span class="rmeta">${meta} · <span class="pmid">PMID ${esc(r.pmid)}</span></span></li>`;
}
function trialItem(t) {
  const year = (t.start || "").slice(0, 4);
  const meta = [year ? `Started ${year}` : "", t.phase && t.phase !== "Not applicable" ? t.phase : "", t.status].filter(Boolean).map(esc).join(" · ");
  const key = [t.title, t.name, t.codes, t.phase, t.status, t.sponsor, year, t.nct].join(" ").toLowerCase();
  return `<li data-k="${esc(key)}"><a href="${ctgovUrl(t.nct)}" rel="noopener noreferrer">${esc(t.title)}</a>` +
    `<span class="rmeta">${esc(t.name)} · ${meta} · <span class="pmid">${esc(t.nct)}</span></span></li>`;
}
function section(id, title, items) {
  return `<section class="rlist-section" aria-labelledby="${id}"><h2 id="${id}">${esc(title)}</h2>` +
    `<ul class="rlist">\n${items.join("\n")}\n</ul></section>`;
}
function researchBlock() {
  const about = [...RECORDS.values()].filter((r) => r.scope !== "background");
  const byNewest = (a, b) => (Number(b.year) - Number(a.year)) || a.title.localeCompare(b.title);
  const isTrial = (r) => ["RCT", "controlled trial", "uncontrolled trial"].includes(r.type);
  const isTreat = (r) => (r.topics || []).some((t) => t === "treatment" || t === "prevention");
  const isReview = (r) => ["meta-analysis", "systematic review", "guideline", "review"].includes(r.type);
  const treatTrials = about.filter((r) => isTrial(r) && isTreat(r)).sort(byNewest);
  const reviews = about.filter((r) => isReview(r)).sort(byNewest);
  const other = about.filter((r) => !(isTrial(r) && isTreat(r)) && !isReview(r)).sort(byNewest);
  const tByNewest = (a, b) => (b.start || "").localeCompare(a.start || "") || a.nct.localeCompare(b.nct);
  const regTreat = trials.filter((t) => t.focus === "akathisia-treatment").sort(tByNewest);
  const regSafety = trials.filter((t) => t.focus !== "akathisia-treatment").sort(tByNewest);
  if (treatTrials.length + reviews.length + other.length !== about.length) fail("research sections lost a record");
  return dataRegion([
    section("treatment-trials", "Treatment and prevention trials", treatTrials.map(paperItem)),
    section("registered-treatment", "Registered treatment and prevention studies", regTreat.map(trialItem)),
    section("reviews", "Reviews, meta-analyses and guidelines", reviews.map(paperItem)),
    section("other-studies", "Other studies", other.map(paperItem)),
    section("registered-safety", "Registered studies with akathisia as a side effect", regSafety.map(trialItem)),
  ].join("\n\n"));
}

// ---------- the method page ----------
const PLATFORM_LABEL = { facebook: "A large Facebook akathisia support group", reddit: "r/Akathisia" };
function longDate(iso) {
  const m = String(iso || "").match(/^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?/);
  if (!m) return String(iso || "");
  const months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const [, y, mo, d] = m;
  if (!mo) return y;
  return d ? `${Number(d)} ${months[Number(mo) - 1]} ${y}` : `${months[Number(mo) - 1]} ${y}`;
}
function platformsBlock() {
  const p = C.meta.platforms || {};
  const items = Object.entries(p).map(([k, v]) => {
    const label = (C.meta.sources && C.meta.sources[k]) || PLATFORM_LABEL[k] || humanize(k);
    const who = esc(label.charAt(0).toUpperCase() + label.slice(1));
    if (typeof v === "number") return `<li>${who}: ${num(v, `platforms.${k}`)} people</li>`;
    return `<li>${who}</li>`;
  });
  return items.length ? `<ul>${items.join("")}</ul>` : "";
}

// ---------- pages ----------
function parsePage(file) {
  const raw = read(join(SRC, "pages", file));
  const m = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/);
  if (!m) fail(`${file}: missing front matter`);
  const meta = {};
  for (const line of m[1].split(/\r?\n/)) {
    const i = line.indexOf(":");
    if (i > 0) meta[line.slice(0, i).trim()] = line.slice(i + 1).trim();
  }
  for (const k of ["path", "title", "description"]) if (!meta[k]) fail(`${file}: front matter needs ${k}`);
  return { file, ...meta, body: m[2] };
}

// /treatments/ is written once per view: everyone, each timing type with data, and drug families.
function treatmentViews(page) {
  const views = [{ view: "all", path: "/treatments/", title: "What people tried",
    description: `What ${fmt(TREAT_PEOPLE)} people with akathisia reported about each treatment they tried: how many tried it, and how many said it helped, changed nothing, was unclear, or made it worse.` }];
  for (const t of VIEW_TYPES) views.push({ view: t, path: `/treatments/${t}/`, title: `What people with ${t} akathisia tried`,
    description: `Treatments tried by people whose akathisia could be called ${t}, with how many said each one helped, changed nothing, was unclear, or made it worse.` });
  if (FAMILIES.length) views.push({ view: "families", path: "/treatments/families/", title: "What people tried, by drug family", scripts: "",
    description: "Treatments grouped by drug family, such as beta blockers or benzodiazepines, with how many people tried each family and what they said happened." });
  views.push({ view: "worse", path: "/worse/", title: "What people said made it worse", scripts: "",
    description: "Treatments that people with akathisia said made it worse or could not tolerate, sorted by how many said so, with how many tried each one." });
  return views.map((v) => ({ ...page, ...v }));
}

// One line of views under the title.
function viewsBlock(current) {
  // Two groups: who (everyone, or one kind of akathisia), then how the list is arranged.
  const who = [["all", "/treatments/", "All"], ...VIEW_TYPES.map((t) => [t, `/treatments/${t}/`, TYPE_LABEL[t]])];
  const how = [["worse", "/worse/", "Worse first"]];
  if (FAMILIES.length) how.push(["families", "/treatments/families/", "Families"]);
  const ul = (items, label) => `<ul aria-label="${label}">${items.map(([k, href, l]) =>
    `<li><a href="${href}"${k === current ? ' aria-current="page"' : ""}>${esc(l)}</a></li>`).join("")}</ul>`;
  return `<nav class="views" aria-label="Views of this list">${ul(who, "Who")}${ul(how, "Arranged")}</nav>`;
}
function filterBlock(rows) {
  const kinds = KINDS.filter((k) => rows.some((r) => r.kind === k));
  const chips = kinds.length > 1 ? `<div class="chips" role="group" aria-label="Kind of treatment">` +
    `<button type="button" class="chip" data-kind="" aria-pressed="true">All kinds</button>` +
    kinds.map((k) => `<button type="button" class="chip" data-kind="${k}" aria-pressed="false">${KIND_CHIP[k]}</button>`).join("") + `</div>` : "";
  return `<div class="tfilter" id="tfilter" hidden>` +
    `<label class="sr" for="tsearch">Find a treatment</label>` +
    `<input type="search" id="tsearch" class="search" placeholder="Find a treatment" autocomplete="off" spellcheck="false">${chips}` +
    `<p class="filter-status" id="tstatus" role="status" aria-live="polite"></p></div>`;
}
function viewIntro(view) {
  if (view === "all") return `<p class="lead">What ${num(TREAT_PEOPLE, "people_reporting_treatments")} people tried, and what happened. Sorted by how many tried each.</p>`;
  if (view === "worse") return `<p class="lead">Sorted by how many said it made them worse, or stopped it for side effects.</p>`;
  if (view === "families") return `<p class="lead">A person counts once per family.</p>`;
  return `<p class="lead">Only people typed as ${esc(view)}, about 1 in 8. The rules miss some acute and withdrawal cases.</p>`;
}
function treatmentsList(view) {
  if (view === "families") return dataRegion(`<ol class="tlist">\n${FAMILIES.map(familyRow).join("\n")}\n</ol>`);
  if (view === "worse") return dataRegion(`<ol class="tlist">\n${WORSE_ROWS.map((r) => treatmentRow(r, "all")).join("\n")}\n</ol>`);
  const rows = view === "all" ? TROWS : TROWS.filter((r) => typeRow(r, view)).sort(byN((r) => typeRow(r, view).n));
  return filterBlock(rows) + "\n" + dataRegion(`<ol class="tlist">\n${rows.map((r) => treatmentRow(r, view)).join("\n")}\n</ol>`);
}

// Sorted by how many said it made their akathisia worse (the /worse/ view).
const WORSE_ROWS = TROWS.filter((r) => r.worse !== null).sort((a, b) => (b.worse - a.worse) || (b.n - a.n) || a.label.localeCompare(b.label));

// ---------- downloads: every published number, free to take (CC0) ----------
// The same counts the pages show, nothing more: a hidden cell (fewer than 10 people) is blank.
const csvCell = (v) => (v === null || v === undefined ? "" : /[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v));
const csv = (head, rows) => [head.join(","), ...rows.map((r) => r.map(csvCell).join(","))].join("\n") + "\n";
const FAM_LABEL = (k) => (k && FAMILY.get(k) ? FAMILY.get(k).label : "");
const DOWNLOADS = [
  ["akathisia-treatments.csv", "What people tried",
    () => csv(["key", "name", "kind", "family", "people", "worse", "helped", "no_change", "unclear",
      ...TYPES.flatMap((t) => ["n", ...CATS].map((c) => `${t}_${c}`)), "second_spelling_of"],
    TROWS.map((r) => [r.key, r.label, r.kind, FAM_LABEL(r.family), r.n, r.worse, r.helped, r.no_change, r.unclear,
      ...TYPES.flatMap((t) => ["n", ...CATS].map((c) => (r.by_type && r.by_type[t] ? r.by_type[t][c] : null))), r.variant_of || ""]))],
  ["akathisia-causes.csv", "What caused it",
    () => csv(["key", "name", "class", "people_named_it", "stopped_or_lowered", ...STOP_CATS.map((c) => `after_stopping_${c}`)],
      CROWS.map((r) => [r.key, r.label, r.class || "", r.n, r.stopped ? r.stopped.n : null, ...STOP_CATS.map((c) => (r.stopped ? r.stopped[c] : null))]))],
  ["akathisia-families.csv", "Drug families",
    () => csv(["key", "name", "people", "worse", "helped", "no_change", "unclear"],
      FAMILIES.map((f) => [f.key, f.label, f.n, f.worse, f.helped, f.no_change, f.unclear]))],
  ["akathisia-feelings.csv", "How it felt",
    () => csv(["feeling", "people", "out_of"], DROWS.map((d) => [d.label, d.n, C.descriptors.universe_n]))],
  ["akathisia-counts.json", "All of it",
    () => JSON.stringify({ licence: "CC0 1.0: public domain, no permission needed", site: SITE.origin,
      rule: "Totals only. Any count under 10 people is null (left out).",
      meta: Object.fromEntries(Object.entries(C.meta).filter(([k]) => !["lineage", "source_commit"].includes(k))),
      treatments: { rows: C.treatments.rows.filter((r) => r.n !== null), families: (C.treatments.families || []).filter((f) => f.n !== null) },
      causes: { rows: C.causes.rows.filter((r) => r.n !== null) },
      descriptors: { universe_n: C.descriptors.universe_n, rows: (C.descriptors.rows || []).filter((d) => d.n !== null) } }, null, 1) + "\n"],
];
function downloadsBlock() {
  return `<ul class="dl">${DOWNLOADS.map(([f, name]) => `<li><a href="/download/${f}" download>${esc(name)}</a> <span class="what">${f.endsWith(".json") ? "JSON" : "CSV"}</span></li>`).join("")}</ul>` +
    `<p class="small">Public domain (CC0). A blank cell is hidden to protect a group under 10.</p>`;
}

// ---------- the look-up page for one entry ----------
function stopNote(e) {
  if (e.t) return `<p class="note">Many took it for other reasons, so worse after stopping often means withdrawal.</p>`;
  return `<p class="note">Includes people who took it for other reasons.</p>`;
}
function reportBody(e) {
  const out = [];
  const t = e.t, c = e.c;
  const fam = t && t.family && FAMILY.get(t.family) && FAMILY.get(t.family).n !== null ? FAMILY.get(t.family) : null;
  const metaBits = [t ? KIND_LABEL[t.kind] : (c && c.class ? (CLASS_LABEL[c.class] || humanize(c.class)) : "Medicine"), fam ? fam.label : ""].filter(Boolean);
  out.push(`<p class="kicker" data-entry="${esc(e.key)}">${metaBits.map(esc).join(" · ")}</p>`);
  out.push(`<h1>${esc(e.label)}</h1>`);
  out.push(CAVEAT);
  out.push(DATA_OPEN);
  if (c) {
    out.push(`<section class="blk" data-b="named" id="named"><h2><span class="big">${num(c.n, "n")}</span> named it as the cause</h2></section>`);
    const s = c.stopped;
    if (s && s.n !== null) {
      out.push(`<section class="blk" data-b="stopped" id="stopped"><h2><span class="big">${num(s.n, "n")}</span> stopped or lowered it</h2>` +
        bar(s, S_ORDER) + counts(s, S_ORDER) + (s.n > c.n || e.t ? stopNote(e) : "") + `</section>`);
    } else if ((s && s.n === null) || c.stopped_status === "hidden") {
      out.push(`<p class="note">Fewer than 10 described stopping it.</p>`);
    }
  }
  if (t) {
    out.push(`<section class="blk" data-b="tried" id="tried"><h2><span class="big">${num(t.n, "n")}</span> tried it for akathisia</h2>` +
      bar(t, T_ORDER) + counts(t, T_ORDER) +
      (Number.isInteger(t.changed_other_things) ? `<p class="note">${num(t.changed_other_things, "changed_other_things")} were also coming off the drug that caused it.</p>` : "") +
      `</section>`);
    const typed = SHOWN_TYPES.filter((ty) => typeRow(t, ty));
    if (typed.length) {
      out.push(`<section class="blk blk-sub" data-b="types"><h3>By timing type</h3><ol class="tlist tlist-sm">` +
        typed.map((ty) => { const o = typeRow(t, ty); return `<li class="trow" data-key="${ty}"><div class="trow-head"><a class="trow-name" href="/treatments/${ty}/">${TYPE_LABEL[ty]}</a><span class="trow-n">${num(o.n, "n")}<span class="unit"> people</span></span></div>${bar(o, T_ORDER)}${counts(o, T_ORDER)}</li>`; }).join("") +
        `</ol><p class="note">Not everyone said enough to tell the type, so these add up to less.</p></section>`);
    }
    if (t.variant_of && ENTRY.has(t.variant_of)) out.push(`<p class="note">Also filed as <a href="${reportUrl(t.variant_of)}">${esc(ENTRY.get(t.variant_of).label)}</a>. One person may be in both.</p>`);
    const variants = TROWS.filter((v) => v.variant_of === t.key);
    for (const v of variants) out.push(`<p class="note">Also filed as <a href="${reportUrl(v.key)}">${esc(v.label)}</a>. One person may be in both.</p>`);
    if (fam) out.push(`<p class="note"><a href="/treatments/families/#fam-${esc(slugify(fam.key))}">${esc(fam.label)}</a>: ${num(fam.n, "family.n")} people tried at least one.</p>`);
  }
  out.push(DATA_CLOSE);
  out.push(`<p class="next"><a href="/reports/">Look up another</a></p>`);
  return out.join("\n");
}
function reportPages() {
  return ENTRIES_AZ.map((e) => {
    const bits = [];
    if (e.c) bits.push(`${fmt(e.c.n)} people named it as the cause`);
    if (e.t) bits.push(`${fmt(e.t.n)} tried it for their akathisia`);
    return { file: `reports/${e.slug}`, path: `/reports/${e.slug}/`, title: `${e.label} and akathisia`, class: "report-page", scripts: "",
      description: `${e.label} and akathisia, from people’s own reports: ${bits.join("; ")}, and what happened.`, entry: e, body: "{{report}}" };
  });
}

// The A to Z list on /reports/, filtered by find.js.
function azList(id) {
  const seen = new Set();
  const items = ENTRIES_AZ.map((e) => {
    const k = [e.label, e.key.replace(/_/g, " "), e.t ? KIND_LABEL[e.t.kind] : "", e.c && e.c.class ? CLASS_LABEL[e.c.class] || "" : ""].join(" ").toLowerCase();
    const what = [e.c ? "cause" : "", e.t ? (e.t.kind === "medicine" ? "treatment" : KIND_LABEL[e.t.kind].toLowerCase()) : ""].filter(Boolean).join(", ");
    const n = [e.t ? `${num(e.t.n, "t.n")} tried` : "", e.c ? `${num(e.c.n, "c.n")} named it` : ""].filter(Boolean).join(" · ");
    const L = azKey(e).charAt(0).toUpperCase();
    const first = /[A-Z]/.test(L) && !seen.has(L) ? (seen.add(L), ` id="${id}-${L}"`) : "";
    return `<li data-k="${esc(k)}"${first}><a href="/reports/${e.slug}/">${esc(azLabel(e))}</a><span class="az-what">${esc(what)}</span><span class="az-n">${n}</span></li>`;
  });
  const index = `<nav class="az-index" aria-label="Jump to a letter">${[..."ABCDEFGHIJKLMNOPQRSTUVWXYZ"].map((L) => seen.has(L) ? `<a href="#${id}-${L}">${L}</a>` : `<span aria-hidden="true">${L}</span>`).join("")}</nav>`;
  return `${index}<ul class="az" id="${id}">\n${items.join("\n")}\n</ul>`;
}
function findBlock() {
  return `<div class="find" id="find" data-mode="all" hidden>` +
    `<label class="sr" for="find-q">Look up a medicine, supplement or remedy</label>` +
    `<input type="search" id="find-q" class="search" placeholder="Look up a drug or remedy" autocomplete="off" spellcheck="false" aria-describedby="find-status">` +
    `<p class="filter-status" id="find-status" role="status" aria-live="polite"></p></div>`;
}

function renderBody(page, body) {
  const blocks = {
    research: researchBlock,
    repo: () => esc(SITE.repo),
    home: homeBlock,
    people: () => num(C.meta.people_counted, "people_counted"),
    viewtitle: () => esc(page.title),
    viewintro: () => viewIntro(page.view),
    views: () => viewsBlock(page.view),
    treatments: () => treatmentsList(page.view),
    caveat: () => CAVEAT,
    causes: () => dataRegion(`<ol class="tlist">\n${CROWS.map(causeRow).join("\n")}\n</ol>`),
    report: () => reportBody(page.entry),
    findall: findBlock,
    az: () => dataRegion(azList("find-list")),
    downloads: downloadsBlock,
    platforms: platformsBlock,
    daterange: () => `${esc(longDate(C.meta.date_range && C.meta.date_range.from))} to ${esc(longDate(C.meta.date_range && C.meta.date_range.to))}`,
    dataversion: () => `Data exported ${esc(longDate(C.meta.generated_utc))}, version ${esc(String(C.meta.source_commit).slice(0, 12))}.`,
  };
  return body.replace(/\{\{([a-z]+)(?::([^}|]+)(?:\|([^}]+))?)?\}\}/g, (all, name, arg, label) => {
    if (name === "pmid") return cite(arg, label);
    if (name === "nct") return citeTrial(arg, label);
    if (arg === undefined && blocks[name]) return blocks[name]();
    fail(`${page.file}: unknown placeholder ${all}`);
  });
}

const ORDER = ["index.html", "treatments.html", "causes.html", "reports.html", "method.html", "research.html", "404.html"];
const files = readdirSync(join(SRC, "pages")).filter((f) => f.endsWith(".html"));
for (const f of files) if (!ORDER.includes(f)) fail(`page ${f} is not in ORDER`);
const pages = [...ORDER.map(parsePage).flatMap((p) => (p.views === "treatments" ? treatmentViews(p) : [p])), ...reportPages()];
{
  const seen = new Set();
  for (const p of pages) { if (seen.has(p.path)) fail(`two pages at ${p.path}`); seen.add(p.path); }
  for (const r of REMOVED) if (seen.has(`/${r}/`)) fail(`/${r}/ is both a page and a redirect`);
}

export function words(html) {
  const text = html.replace(/<!--data-->[\s\S]*?<!--\/data-->/g, " ").replace(/<template[\s\S]*?<\/template>/g, " ")
    .replace(/<(script|style|svg)[\s\S]*?<\/\1>/g, " ").replace(/<[^>]+>/g, " ").replace(/&[a-z#0-9]+;/gi, " ");
  return (text.match(/[A-Za-z0-9À-ɏ][^\s]*/g) || []).length;
}

const navSection = (p) => (p.startsWith("/treatments/") ? "/treatments/" : p.startsWith("/reports/") ? "/reports/" : p);
const report = [];
for (const page of pages) {
  const [main, after = ""] = page.body.split("<!--after-->");
  const body = renderBody(page, main);
  const afterHtml = after.trim() ? renderBody(page, after) : "";
  const scripts = (page.scripts || "").split(",").map((s) => s.trim()).filter(Boolean).map((s) => {
    const rel = `js/${s}`;
    if (!ASSET.has(rel)) fail(`${page.file}: script ${s} not found in assets/js`);
    return `<script src="${ASSET.get(rel)}" defer></script>`;
  }).join("\n");
  const isHome = page.path === "/";
  const is404 = page.path === "/404.html";
  const sec = navSection(page.path);
  const header = chromeHeader(isHome ? "/" : sec, "");
  const footer = FOOTER.replace(`<a href="${page.path}">`, `<a href="${page.path}" aria-current="page">`);
  let html = LAYOUT
    .replace("{{title}}", esc(isHome ? page.title : `${page.title} · akathisia.ai`))
    .replace("{{description}}", esc(page.description))
    .replace('<link rel="canonical" href="{{canonical}}">', is404 ? '<meta name="robots" content="noindex">' : `<link rel="canonical" href="${SITE.origin}${page.path}">`)
    .replace("{{scripts}}", scripts)
    .replace("{{bodyClass}}", esc(page.class || ""))
    .replace("{{banner}}", BANNER)
    .replace("{{header}}", header)
    .replace("{{after}}", afterHtml.trim())
    .replace("{{footer}}", footer)
    .replace("{{content}}", body.trim());
  html = html.replace(/\{\{asset:([^}]+)\}\}/g, (_, rel) => ASSET.get(rel) ?? fail(`${page.file}: unknown asset ${rel}`));
  html = html.replace('<body class="">', "<body>");
  const left = html.match(/\{\{[^}]*\}\}/);
  if (left) fail(`${page.file}: unrendered ${left[0]}`);
  const out = is404 ? join(DIST, "404.html") : join(DIST, page.path, "index.html");
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(out, html.replace(/\n{3,}/g, "\n\n"));
  const mainHtml = html.slice(html.indexOf("<main"), html.indexOf("</main>"));
  report.push([page.path, words(mainHtml)]);
}

// ---------- site files ----------
const live = [...pages.filter((p) => p.path !== "/404.html").map((p) => p.path), ...VIEWER_KEYS.map((k) => `/viewers/${k}/`)];
writeFileSync(join(DIST, "sitemap.xml"),
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
  live.map((p) => `  <url><loc>${SITE.origin}${p}</loc><lastmod>${SITE.updated}</lastmod></url>`).join("\n") +
  `\n</urlset>\n`);
writeFileSync(join(DIST, "robots.txt"), `User-agent: *\nAllow: /\n\nSitemap: ${SITE.origin}/sitemap.xml\n`);
writeFileSync(join(DIST, "_headers"), HEADERS);
writeFileSync(join(DIST, "_redirects"), `# Removed pages and old addresses (written by build.mjs).\n${REDIRECTS.map(([a, b]) => `${a} ${b} 301`).join("\n")}\n`);
copyFileSync(join(ASSETS, "favicon.svg"), join(DIST, "favicon.svg"));
mkdirSync(join(DIST, "download"), { recursive: true });
for (const [f, , make] of DOWNLOADS) writeFileSync(join(DIST, "download", f), make());

console.log(`Built dist/ from ${SOURCE.isFixture ? "the FAKE fixture" : "data/community"} (words of prose in <main>, data lists not counted):`);
for (const [p, n] of report) if (!/^\/reports\/[^/]+\/$/.test(p)) console.log(`  ${p.padEnd(24)} ${n}`);
const rp = report.filter(([p]) => /^\/reports\/[^/]+\/$/.test(p)).map(([, n]) => n);
console.log(`  /reports/<entry>/ x${rp.length}  ${Math.min(...rp)} to ${Math.max(...rp)}`);
console.log(`Viewers: ${VIEWER_KEYS.map((k) => `/viewers/${k}/`).join(", ")}`);
