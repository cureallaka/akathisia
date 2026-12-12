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
const REMOVED = ["about", "help", "card", "what-it-is", "what-to-do", "clinicians", "free", "doctor-note", "calm"];
const REDIRECTS = [...REMOVED.flatMap((p) => [[`/${p}/`, "/"], [`/${p}`, "/"]]), ["/viewers/vendormap/", "/engine/"], ["/viewers/vendormap", "/engine/"], ["/lab/", "/engine/"], ["/lab", "/engine/"], ["/for-families/", "/"], ["/for-families", "/"]];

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

// The names people know a drug by (US first, then UK/EU where it differs). Public brand names only.
const BRANDS = {
  aripiprazole: "Abilify", lurasidone: "Latuda", quetiapine: "Seroquel", metoclopramide: "Reglan, Maxolon",
  sertraline: "Zoloft, Lustral", escitalopram: "Lexapro, Cipralex", prochlorperazine: "Compazine, Stemetil",
  olanzapine: "Zyprexa", clonazepam: "Klonopin, Rivotril", droperidol: "Inapsine", mirtazapine: "Remeron",
  risperidone: "Risperdal", venlafaxine: "Effexor", fluoxetine: "Prozac", lorazepam: "Ativan", haloperidol: "Haldol",
  cariprazine: "Vraylar, Reagila", gabapentin: "Neurontin", duloxetine: "Cymbalta", paliperidone: "Invega",
  diazepam: "Valium", citalopram: "Celexa, Cipramil", alprazolam: "Xanax", paroxetine: "Paxil, Seroxat",
  ziprasidone: "Geodon", pregabalin: "Lyrica", ciprofloxacin: "Cipro", lamotrigine: "Lamictal", trazodone: "Desyrel",
  promethazine: "Phenergan", bupropion: "Wellbutrin", amitriptyline: "Elavil", buspirone: "Buspar",
  propranolol: "Inderal", diphenhydramine: "Benadryl", benztropine: "Cogentin", hydroxyzine: "Vistaril, Atarax",
  clonidine: "Catapres", cyproheptadine: "Periactin", trihexyphenidyl: "Artane", zolpidem: "Ambien",
  biperiden: "Akineton", ropinirole: "Requip", amphetamine: "Adderall", procyclidine: "Kemadrin", naltrexone: "Revia",
  amantadine: "Symmetrel", guanfacine: "Intuniv, Tenex", pramipexole: "Mirapex", zopiclone: "Imovane",
  acetaminophen: "Tylenol", baclofen: "Lioresal", metoprolol: "Lopressor", valbenazine: "Ingrezza",
  eszopiclone: "Lunesta", oxycodone: "OxyContin", doxylamine: "Unisom", tizanidine: "Zanaflex",
  buprenorphine: "Subutex", famotidine: "Pepcid", hydromorphone: "Dilaudid",
};
const brandOf = (key) => BRANDS[key] || "";

// ---------- what people wrote: counts, their own words and timelines, read from the raw posts ----------
// data/corpus holds counts only (counts.json), and trimmed, anonymized excerpts and arcs in the writers' own
// words (voices.json). Nothing in it names a person, a place or a post.
const CORPUS_DIR = join(DATA, "corpus");
const corpusJson = (f) => JSON.parse(read(join(CORPUS_DIR, f)).replace(/^﻿/, ""));
const CORPUS = corpusJson("counts.json");
// The people's own words and the followed timelines are not on the site now; their blocks stay for later use.
const VOICES = existsSync(join(CORPUS_DIR, "voices.json")) ? corpusJson("voices.json") : { themes: [], arcs: [] };
const ARCS = VOICES.arcs || [];
const FOLLOWED = existsSync(join(CORPUS_DIR, "followed.json")) ? corpusJson("followed.json") : [];
function cval(key) {
  const v = CORPUS.themes && CORPUS.themes[key];
  if (!Number.isInteger(v)) fail(`data/corpus/counts.json: no count for ${key}`);
  return v;
}
const cn = (key) => Number(cval(key)).toLocaleString("en-US");
// A strict count: writers telling their own story, checked by hand on a sample. Some are floors ("at least").
// Shown as "at least" the 95% floor of the hand check, rounded down to tens.
function sval(key) {
  const s = CORPUS.strict && CORPUS.strict[key];
  if (!s || !Number.isInteger(s.floor_95)) fail(`data/corpus/counts.json: no checked count for ${key}`);
  return s;
}
const floorOf = (key) => { const f = sval(key).floor_95; return f >= 20 ? Math.floor(f / 10) * 10 : f; };
const sn = (key) => `at least ${floorOf(key).toLocaleString("en-US")}`;
// A "wrote about" count is shown only where 9 or 10 of 10 checked posts were about the theme.
const ln = (key) => { const s = sval(key); if (s.loose_true < 9) fail(`${key}: only ${s.loose_true} of ${s.loose_checked} checked fit, so show it as "at least"`); return cn(key); };
// Rows that calmed it for some and trapped others. Shown on every list and report page they appear on.
const TRAP_FAMILY = {
  benzodiazepine: () => "Can calm it for a while. Trouble came with longer use: tolerance, and withdrawal that brought it back.",
  antipsychotic: () => "Antipsychotics are the commonest cause of akathisia. Some found relief in a different one; others got worse.",
  opioid: () => "Habit-forming. Stopping can bring it back.",
};
const TRAP_KEY = {
  alcohol: "Short relief. Habit-forming, and the crash after can bring it back.",
  kratom: "Short relief. Habit-forming, and stopping can bring it back.",
  nicotine: "Short relief. Habit-forming.",
  amphetamine: "A stimulant. Habit-forming.",
};
function trapNote(t) {
  if (!t) return "";
  const s = TRAP_KEY[t.key] || (TRAP_FAMILY[t.family] && TRAP_FAMILY[t.family]());
  return s ? `<p class="trap">${esc(s)}</p>` : "";
}
const brandTag = (key) => (BRANDS[key] ? ` <span class="brand">${esc(BRANDS[key])}</span>` : "");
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
  const name = link ? `<a class="trow-name" href="${reportUrl(r.key)}">${esc(r.label)}${brandTag(r.key)}</a>` : `<span class="trow-name">${esc(r.label)}${brandTag(r.key)}</span>`;
  return `<li class="trow" data-key="${esc(r.key)}" data-kind="${esc(r.kind)}" data-k="${esc(k)}">` +
    `<div class="trow-head">${name}<span class="trow-n">${num(o.n, "n")}<span class="unit"> people</span></span></div>` +
    (main ? `<span class="trow-meta">Second spelling of ${esc(main.label)}. One person may be in both.</span>` : "") +
    bar(o, T_ORDER) + counts(o, T_ORDER) + trapNote(r) + `</li>`;
}
function familyRow(f) {
  const members = [...new Set((f.members || []).map((m) => TLABEL.get(m) || humanize(m)))].map(esc);
  const more = Number.isInteger(f.members_without_row) && f.members_without_row > 0 ? ` and ${f.members_without_row} more` : "";
  return `<li class="trow" data-key="${esc(f.key)}" id="fam-${esc(slugify(f.key))}">` +
    `<div class="trow-head"><span class="trow-name">${esc(f.label)}</span><span class="trow-n">${num(f.n, "n")}<span class="unit"> people</span></span></div>` +
    (members.length ? `<span class="trow-meta">${members.join(", ")}${more}</span>` : "") +
    bar(f, T_ORDER) + counts(f, T_ORDER) + (TRAP_FAMILY[f.key] ? `<p class="trap">${esc(TRAP_FAMILY[f.key]())}</p>` : "") + `</li>`;
}
function causeRow(r) {
  const s = r.stopped;
  let stop = "";
  // A whole stopped block is null when fewer than 10 people described stopping it ("hidden"),
  // or when it was not counted at all; only the first is worth a line.
  if (s && s.n !== null) stop = bar(s, S_ORDER) + counts(s, S_ORDER, "stopped.", `${num(s.n, "stopped.n")} stopped or lowered it:`);
  else if ((s && s.n === null) || r.stopped_status === "hidden") stop = `<p class="sub">Fewer than 10 described stopping it.</p>`;
  return `<li class="trow" data-key="${esc(r.key)}">` +
    `<div class="trow-head"><a class="trow-name" href="${reportUrl(r.key)}">${esc(r.label)}${brandTag(r.key)}</a><span class="trow-n">${num(r.n, "n")}<span class="unit"> named it as the cause</span></span></div>` +
    stop + `</li>`;
}

// ---------- the patient pages: blocks drawn from the community totals ----------
// What it felt like, from the AI summaries (out of everyone who described it).
function feltShouts(limit = 99) {
  const items = DROWS.slice(0, limit).map((d) => `<li>${num(d.n, "n")}<span class="what">${esc(d.label)}</span></li>`).join("");
  return dataRegion(`<ul class="shouts">${items}</ul><p class="out-of">Counted by AI, out of ${num(C.descriptors.universe_n, "universe_n")} people whose posts described how it felt.</p>`);
}
// Causes of some classes, each with what happened after stopping or lowering it.
function causeMini(r) {
  const s = r.stopped;
  const stop = s && s.n !== null ? bar(s, S_ORDER) + counts(s, S_ORDER, "stopped.", `${num(s.n, "stopped.n")} stopped or lowered it:`) : `<p class="sub">Too few described stopping it to count.</p>`;
  return `<li class="trow" data-key="${esc(r.key)}"><div class="trow-head"><a class="trow-name" href="${reportUrl(r.key)}">${esc(r.label)}${brandTag(r.key)}</a>` +
    `<span class="trow-n">${num(r.n, "n")}<span class="unit"> named it as the cause</span></span></div>${stop}</li>`;
}
function namedOf(classes, keys = []) {
  const rows = CROWS.filter((r) => classes.includes(r.class) || keys.includes(r.key));
  return dataRegion(`<ol class="tlist">${rows.map((r) => `<li class="trow" data-key="${esc(r.key)}"><div class="trow-head"><a class="trow-name" href="${reportUrl(r.key)}">${esc(r.label)}${brandTag(r.key)}</a>` +
    `<span class="trow-n">${num(r.n, "n")}<span class="unit"> named it as the cause</span></span></div></li>`).join("")}</ol>`);
}
function causesOf(classes, keys = []) {
  const rows = CROWS.filter((r) => classes.includes(r.class) || keys.includes(r.key));
  return dataRegion(`<ol class="tlist">${rows.map(causeMini).join("")}</ol>`);
}
// The split people keep describing: stopping an antipsychotic was mostly followed by better;
// stopping an antidepressant, a benzodiazepine or a gabapentinoid leaned worse.
function splitStop() {
  const withStop = (r) => r.stopped && r.stopped.n !== null;
  const left = CROWS.filter((r) => r.class === "antipsychotic" && withStop(r) && r.key !== "antipsychotic_class").slice(0, 6);
  const right = CROWS.filter((r) => ["ssri", "antidepressant"].includes(r.class)).filter(withStop).filter((r) => !/_class$/.test(r.key)).slice(0, 6);
  return `<div class="split"><div class="good"><h3>Antipsychotics</h3><p>Stopping or switching was more often followed by better than worse. Quetiapine, often taken for sleep, is the exception.</p>${dataRegion(`<ol class="tlist tlist-sm">${left.map(causeMini).join("")}</ol>`)}</div>` +
    `<div class="bad"><h3>Antidepressants</h3><p>Stopping, especially fast, leaned worse. Benzos and gabapentin are on the <a href="/started/stopping/">stopping page</a>.</p>${dataRegion(`<ol class="tlist tlist-sm">${right.map(causeMini).join("")}</ol>`)}</div></div>`;
}
// ---------- blocks drawn from the raw posts (data/corpus) ----------
const VOICE_THEMES = new Map((VOICES.themes || []).map((th) => [th.id, th]));
const SOURCE_WORD = { facebook: "Facebook group", reddit: "Reddit" };
function voicesBlock(id, n, tone = "") {
  const th = VOICE_THEMES.get(id);
  if (!th) fail(`voices.json has no theme ${id}`);
  return voiceList((th.excerpts || []).slice(0, n ? Number(n) : undefined), tone, id);
}
// Chosen excerpts, "theme.index,theme.index".
function pickBlock(spec, tone = "") {
  const list = spec.split(",").map((s) => {
    const [id, i] = s.trim().split(".");
    const x = VOICE_THEMES.get(id) && VOICE_THEMES.get(id).excerpts[Number(i)];
    if (!x) fail(`voices.json has no excerpt ${s}`);
    return x;
  });
  return voiceList(list, tone, spec);
}
function voiceList(list, tone, what) {
  if (!list.length) fail(`no excerpts for ${what}`);
  const li = list.map((x) => `<li><figure class="voice"><blockquote><p>${esc(x.text)}</p></blockquote>` +
    `<figcaption>${esc(SOURCE_WORD[x.source] || "")}${x.year ? `, ${esc(String(x.year))}` : ""}</figcaption></figure></li>`).join("");
  return `<!--voices--><ul class="voices${tone ? ` ${tone}` : ""}">${li}</ul><!--/voices-->`;
}
const svgBar = (frac, cls = "") => `<svg class="track${cls ? ` ${cls}` : ""}" viewBox="0 0 1000 10" preserveAspectRatio="none" aria-hidden="true" focusable="false"><rect width="${Math.max(frac * 1000, 4).toFixed(1)}" height="10"/></svg>`;
// What the people who got out said did it.
function creditedBlock(limit = 12) {
  const rows = (CORPUS.recovery && CORPUS.recovery.credited || []).slice(0, limit);
  if (!rows.length) fail("counts.json: recovery.credited is empty");
  const max = Math.max(...rows.map((r) => r.writers));
  return dataRegion(`<ul class="credit">${rows.map((r) => `<li${r.mixed ? ' class="mixed"' : ""}><span class="what">${esc(r.what)}</span><span class="n">${fmt(r.writers)}</span>${svgBar(r.writers / max)}</li>`).join("")}</ul>`);
}
// How long it lasted, for people who got out and said. Optionally for one way it started.
const startOf = (path) => (path ? (CORPUS.recovery.by_start || {})[path] : null);
// How long it lasted: times read by hand from recovery posts picked at random. A chart only for 20 or more.
function durChart(buckets) {
  const max = Math.max(...buckets.map((b) => b.n), 1);
  return `<ol class="dur">${buckets.map((b) => `<li><span class="n">${fmt(b.n)}</span>` +
    `<svg viewBox="0 0 10 100" preserveAspectRatio="none" aria-hidden="true" focusable="false"><rect x="0" y="${(100 - (b.n / max) * 100).toFixed(1)}" width="10" height="${((b.n / max) * 100).toFixed(1)}"/></svg>` +
    `<span class="when">${esc(b.bucket)}</span></li>`).join("")}</ol>`;
}
const under = (s, labels) => s.buckets.filter((b) => labels.includes(b.bucket)).reduce((a, b) => a + b.n, 0);
function durationBlock(path) {
  const s = path ? (CORPUS.recovery.by_start || {})[path] : CORPUS.recovery.duration_hand;
  if (!s || s.basis !== "hand") fail(`counts.json: no hand-read durations for ${path || "all"}`);
  const r = CORPUS.recovery;
  if (!path) return dataRegion(`${durChart(s.buckets)}<p class="out-of">${fmt(s.n)} people who got better and said how long. To get these, ${esc(r.duration_note)}</p>`);
  const three = under(s, ["Under 1 month", "1 to 3 months"]);
  const words = `We read ${fmt(s.labelled)} recovery posts from people who started this way, by hand. ${fmt(s.n)} said how long: ${fmt(three)} under three months, ${fmt(under(s, r.over_two_years))} over two years.`;
  if (!s.show || s.n < 20) return dataRegion(`<p class="plain">${words}</p>`);
  return dataRegion(`${durChart(s.buckets)}<p class="out-of">${words} Half were better within ${esc(String(s.median_months))} months.</p>`);
}
// One shot or pill: the single-dose stories, read by hand.
function singleDose() {
  const s = CORPUS.recovery.single_dose;
  const all = under(s, ["Under 1 month"]);
  if (all !== s.n) fail("single-dose wording assumes everyone who said how long was under a month");
  return dataRegion(`<p class="hope">Of ${fmt(s.labelled)} single-dose stories we read by hand, all ${fmt(s.n)} who said how long said the worst was over within a month. ` +
    `<span class="n">At least ${fmt(CORPUS.recovery.er_benadryl_cogentin_days_floor)}</span> said Benadryl or Cogentin ended it within days. ${fmt(s.came_back)} said it came back later.</p>`);
}
// The line on the first screen: of those who said how long, how many were out by six months, how many took over two years.
function hopeBlock() {
  const s = CORPUS.recovery.duration_hand;
  const early = under(s, CORPUS.recovery.within_six_months), late = under(s, CORPUS.recovery.over_two_years);
  return dataRegion(`<p class="hope">People get out. We read ${fmt(s.labelled)} recovery posts at random, by hand. Of the <span class="n">${fmt(s.n)}</span> that said how long, <span class="n">${fmt(early)}</span> were better within six months. ${fmt(late)} took more than two years.</p>`);
}
// Big numbers with what they count.
function shouts(items, hot = false) {
  const big = (k, mode) => (mode === "strict" ? sn(k).replace(/^at least /, `<span class="floor">at least</span> `) : ln(k));
  return dataRegion(`<ul class="shouts${hot ? " hot" : ""}">${items.map(([k, what, mode]) => `<li><span class="n">${big(k, mode)}</span><span class="what">${esc(what)}</span></li>`).join("")}</ul>` +
    `<p class="out-of">People, out of ${Number(CORPUS.writers_total).toLocaleString("en-US")} who wrote in the group and on Reddit.</p>`);
}
const FELT_SHOUTS = [["torture", "called it torture, hell, or worse than death", "loose"], ["terror_waking", "felt terror, dread or doom", "strict"],
  ["pacing", "wrote about pacing or rocking", "loose"], ["will_it_end", "asked whether it would ever end", "strict"]];
const WORSE_SHOUTS = [["cold_turkey", "wrote about stopping cold turkey or too fast", "loose"], ["raised", "had their own dose raised or drugs added; hundreds more warned others", "strict"],
  ["dismissed", "were told it was anxiety, panic, relapse, psychosis, or in their head", "strict"], ["benzo_trap", "wrote of their own benzo tolerance, dependence or withdrawal", "strict"]];
const LONG_SHOUTS = [["waves", "wrote about windows and waves", "loose"], ["sensitive_after", "wrote about being left sensitive to everything", "loose"], ["came_back", "said their own came back", "strict"], ["lives_lost", "wrote about lost jobs, partners, homes or years", "loose"]];
// After stopping: what the people who got out named, by how it started.
function creditFor(path) {
  const rows = (CORPUS.recovery.credit_by_start || {})[path];
  if (!rows) fail(`counts.json: no recovery.credit_by_start.${path}`);
  const get = (id) => { const r = rows.items.find((x) => x.id === id); if (!r) fail(`credit_by_start.${path} has no ${id}`); return r.writers; };
  return { n: rows.n, get };
}
function stopCredit() {
  const c = creditFor("stopping");
  const taper = c.get("slow_taper");
  return dataRegion(`<p class="hope">Of ${fmt(c.n)} who wrote that they got better after stopping, the most common thing named was getting off it and waiting: <span class="n">${fmt(c.get("off_and_wait"))}</span>. ` +
    `${fmt(c.get("back_on_switch_or_lower"))} went back on, switched or lowered a drug.${taper < 10 ? " A few named a slow taper." : ` ${fmt(taper)} named a slow taper.`} Many named nothing at all.</p>`);
}
function yearsCredit() {
  const y = CORPUS.recovery.years;
  if (!y || !Number.isInteger(y.n)) fail("counts.json: no recovery.years");
  const rows = y.credited.filter((r) => r.writers >= 10);
  const max = Math.max(...rows.map((r) => r.writers));
  return dataRegion(`<p class="hope">${fmt(y.n)} people here wrote that they got better after more than two years.</p><p class="out-of">The time named in the post, leaving out spans like “years ago”. About 1 in 5 such posts are not full recoveries.</p>` +
    `<p class="sub">What they named alongside their recovery:</p><ul class="credit">${rows.map((r) => `<li${r.mixed ? ' class="mixed"' : ""}><span class="what">${esc(r.what)}</span><span class="n">${fmt(r.writers)}</span>${svgBar(r.writers / max)}</li>`).join("")}</ul>`);
}
// Timelines: one writer's own words in time order. First, where 36 writers followed at random were at their last post.
const END_WORD = { out: "Got out", part: "Partly better", back: "It came back", in: "Still in it" };
function followedLine(path) {
  const list = path ? FOLLOWED.filter((a) => a.path === path) : FOLLOWED;
  if (!list.length) fail(`followed.json has no arcs for ${path}`);
  const by = (e) => list.filter((a) => a.end === e).length;
  const who = path ? `Of the writers we followed at random, ${list.length} started this way.` : `We followed ${list.length} writers, picked at random, post by post.`;
  return `<p class="hope hope-plain">${who} At their last post, <span class="n">${by("out")}</span> had got out, ${by("part")} ${by("part") === 1 ? "was" : "were"} partly better, and <span class="n bad">${by("in")}</span> ${by("in") === 1 ? "was" : "were"} still in it.</p>`;
}
// The 36 followed at random, paraphrased by us: no quotes, so they are data, not the writers' words.
function followedArcs(path) {
  // In the order they were drawn (the two draws interleaved), so no outcome comes first.
  const list = path ? FOLLOWED.filter((a) => a.path === path) : FOLLOWED;
  const li = list.map((a) => `<li><span class="arc-end ${esc(a.end)}">${esc(END_WORD[a.end])}</span> <span class="arc-what">${esc(a.drug_class || "")}</span>` +
    `<ol class="arc">${a.steps.map((s) => `<li><span class="m">${esc(s.m)}</span>${esc(s.t)}</li>`).join("")}</ol></li>`).join("");
  const ul = `<ul class="arcs">${li}</ul>`;
  return dataRegion(path ? `<details class="arcs-more"><summary>Read these ${list.length} timelines</summary>${ul}</details>` : ul);
}
const monthWord = (m) => (m === 0 ? "Start" : m < 12 ? `Month ${m}` : m % 12 === 0 ? `Year ${m / 12}` : `Month ${m}`);
function arcsBlock(path) {
  const rank = { in: 0, back: 1, part: 2, out: 3 };
  const list = (path === "all" ? ARCS : ARCS.filter((a) => a.path === path)).slice().sort((a, b) => rank[a.end] - rank[b.end]);
  if (!list.length) fail(`voices.json has no arcs for ${path}`);
  const li = list.map((a) => `<li><span class="arc-end ${esc(a.end)}">${esc(END_WORD[a.end] || a.end)}</span> <span class="arc-what">${esc(SOURCE_WORD[a.source] || "")}</span>` +
    `<ol class="arc">${a.steps.map((s) => `<li><span class="m">${monthWord(s.month)}</span>${esc(s.text)}</li>`).join("")}</ol></li>`).join("");
  return `<!--voices--><ul class="arcs">${li}</ul><!--/voices-->`;
}
// The hand checks behind every corpus number, for /method/.
function checksTable() {
  const L = CORPUS.theme_labels || {};
  const rows = Object.entries(CORPUS.strict || {}).map(([k, s]) => `<tr><th scope="row">${esc(L[k] || k)}</th><td>${fmt(s.loose)} <span class="out-of">(${s.loose_true} of ${s.loose_checked} right)</span></td>` +
    `<td>${fmt(s.strict)} <span class="out-of">(${s.true} of ${s.checked} right)</span></td><td>${s.loose_true >= 9 ? fmt(s.loose) : sn(k)}</td></tr>`).join("");
  if (!rows) fail("counts.json: no checked counts for the method table");
  return dataRegion(`<div class="tablewrap"><table class="checks"><thead><tr><th scope="col">Theme</th><th scope="col">Matched the words</th><th scope="col">Their own story</th><th scope="col">Shown as</th></tr></thead><tbody>${rows}</tbody></table></div>`);
}
// ---------- the hunt: the akalist register, as published in research/akalist ----------
const HUNT_DIR = join(DATA, "hunt");
const huntJson = (f) => JSON.parse(read(join(HUNT_DIR, f)).replace(/^﻿/, ""));
const REG = huntJson("register.json"), HSCORES = huntJson("scores.json"), PROG = huntJson("program.json");
const FORMS = [["A", "Acute", "starting a drug"], ["W", "Withdrawal", "stopping a drug"], ["C", "Chronic", "months on a drug"], ["T", "Tardive", "late, lasting"]];
const SIGN = { "+": ["plus", "Expected to help", "✓"], "+cond": ["cond", "Helps a subgroup", "◐"], "0": ["zero", "No call yet", "·"],
  "-": ["minus", "Expected to make it worse", "✕"], "-cond": ["mcond", "May make it worse in some states", "!"] };
const POLE = { motor: "Aims at the restless body", subjective: "Aims at the inner dread", both: "Aims at the body and the dread" };
const VEC = [["v0_tardive_heavy", "tardive-heavy"], ["flat", "even"], ["acute_weighted", "acute-heavy"]];
const SEATED = REG.entries.filter((e) => !e.excluded_from_scoring && !e.folded_into);
for (const e of SEATED) {
  if (!PROG.labels[e.id]) fail(`data/hunt/program.json: no label for ${e.id}`);
  if (!(PROG.names || {})[e.id]) fail(`data/hunt/program.json: no plain name for ${e.id}`);
  if (!POLE[e.pole]) fail(`register: ${e.id} has pole ${e.pole}`);
  for (const [k] of FORMS) { const c = e.stage_cells[k]; if (!c || !SIGN[c.sign]) fail(`register: ${e.id} form ${k} has sign ${c && c.sign}`); }
}
const fullOf = (e) => FORMS.filter(([k]) => e.stage_cells[k].sign === "+").length;
const partOf = (e) => FORMS.filter(([k]) => e.stage_cells[k].sign === "+cond").length;
const ranksOf = (id) => VEC.map(([v]) => {
  const r = (HSCORES.vectors[v] || { rows: [] }).rows.find((x) => x.id === id);
  if (!r) fail(`data/hunt/scores.json: no ${v} row for ${id}`);
  return r.rank_protected;
});
const HUNT = SEATED.slice().sort((a, b) => fullOf(b) - fullOf(a) || partOf(b) - partOf(a) || Math.max(...ranksOf(a.id)) - Math.max(...ranksOf(b.id)));
const BEST = Math.max(...SEATED.map(fullOf));
const shortName = (e) => e.name.replace(/\s*\(.*\)$/, "").replace(/^Maintenance axis - /, "Maintenance: ").replace("alpha2delta-1", "α2δ-1");
const plainName = (e) => PROG.names[e.id];
const candUrl = (e) => `/candidates/${e.id}/`;
const cellOf = (e, k) => { const [cls, text, glyph] = SIGN[e.stage_cells[k].sign]; return { cls, text, glyph }; };
function formChips(e) {
  return `<ul class="chips" aria-label="Which forms it should reach">${FORMS.map(([k, label]) => { const c = cellOf(e, k);
    return `<li class="s-${c.cls}"><span class="g" aria-hidden="true">${c.glyph}</span>${label}<span class="sr">: ${c.text}</span></li>`; }).join("")}</ul>`;
}
function huntGrid() {
  const head = FORMS.map(([, label, what]) => `<th scope="col"><span class="f">${label}</span><span class="fw">${esc(what)}</span></th>`).join("");
  const rows = HUNT.map((e) => `<tr${fullOf(e) === BEST ? ' class="top"' : ""}><th scope="row"><a href="${candUrl(e)}">${esc(plainName(e))}</a></th>` +
    FORMS.map(([k, label]) => { const c = cellOf(e, k); return `<td class="s s-${c.cls}"><span aria-hidden="true">${c.glyph}</span><span class="sr">${label}: ${c.text}</span></td>`; }).join("") +
    `<td class="cov"><b>${fullOf(e)}</b>/4</td></tr>`).join("");
  const legend = Object.values(SIGN).filter(([cls]) => HUNT.some((e) => FORMS.some(([k]) => cellOf(e, k).cls === cls)))
    .map(([cls, text, glyph]) => `<li class="s-${cls}"><span class="g" aria-hidden="true">${glyph}</span>${esc(text)}</li>`).join("");
  return dataRegion(`<div class="tablewrap"><table class="grid"><thead><tr><th scope="col">Idea</th>${head}<th scope="col">Forms</th></tr></thead><tbody>${rows}</tbody></table></div><ul class="legend">${legend}</ul>`);
}
function huntSplit() {
  const acute = SEATED.filter((e) => e.stage_cells.A.sign === "+"), tard = SEATED.filter((e) => e.stage_cells.T.sign === "+");
  if (acute.some((e) => tard.includes(e))) fail("the split line says nothing covers both acute and tardive, but the register now has one");
  return dataRegion(`<p class="split-line">Nothing yet covers both acute and tardive.</p>`);
}
function huntFacts() {
  return dataRegion(`<ul class="kpis"><li><b>${SEATED.length}</b><span>ideas in play</span></li><li><b>${BEST} of 4</b><span>forms, best so far</span></li>` +
    `<li><b>${fmt(REG.kill_ledger.length)}</b><span>ruled out</span></li></ul>`);
}
function candCard(e, extra = "") {
  return `<li class="cand"><a class="cand-name" href="${candUrl(e)}">${esc(plainName(e))}</a>${formChips(e)}${extra}</li>`;
}
function huntLeaders() {
  const top = HUNT.filter((e) => fullOf(e) === BEST);
  const steady = SEATED.slice().sort((a, b) => Math.max(...ranksOf(a.id)) - Math.max(...ranksOf(b.id)))[0];
  const sr = ranksOf(steady.id);
  return dataRegion(`<ul class="cands">${top.map((e) => candCard(e, e === steady ? `<p class="steady">Ranked in the top ${Math.max(...sr)} under all three scorings.</p>` : "")).join("")}</ul>` +
    (top.includes(steady) ? "" : `<p class="plain">Steadiest across the three scorings: <a href="${candUrl(steady)}">${esc(shortName(steady))}</a>, never below rank ${Math.max(...sr)}.</p>`));
}
function huntMaint() {
  const m = HUNT.filter((e) => /^maintenance/.test(e.axis && e.axis.name));
  if (m.length < 1) fail("register: no maintenance-axis entries");
  return dataRegion(`<ul class="cands">${m.map((e) => candCard(e)).join("")}</ul>`);
}
function huntNext(limit) {
  const seq = REG.experiment_sequence, plain = PROG.next_plain || [];
  if (plain.length !== seq.length) fail(`data/hunt/program.json: next_plain has ${plain.length} lines, the register queues ${seq.length}`);
  return dataRegion(`<ol class="next">${plain.slice(0, limit || plain.length).map((x) => `<li>${esc(x)}</li>`).join("")}</ol>`);
}
function huntDead() {
  return dataRegion(`<ul class="dead">${REG.kill_ledger.map((x) => `<li>${esc(x.object)}</li>`).join("")}</ul>` +
    `<p class="more"><a href="${esc(SITE.repo)}/tree/main/research/akalist" rel="noopener noreferrer">Reasons, in the register</a></p>`);
}
function huntGaps() {
  const plain = PROG.gaps_plain || {};
  return dataRegion(`<ul class="gaps">${REG.declared_gaps.map((g) => { if (!plain[g.id]) fail(`data/hunt/program.json: no plain name for gap ${g.id}`);
    return `<li><b>${esc(plain[g.id])}</b><span class="kind">${esc(g.status)}</span></li>`; }).join("")}</ul>`);
}
function huntWings() {
  return dataRegion(`<ol class="wings">${PROG.wings.map((w) => `<li><span class="wn">${esc(w.name)}</span><span class="ww">${esc(w.what)}</span>` +
    `<span class="wm">Since ${esc(new Date(w.since + "T12:00:00Z").toLocaleDateString("en-US", { month: "short", day: "numeric", timeZone: "UTC" }))}${w.commits ? ` · ${fmt(w.commits)} commits` : ""} · <a href="${esc(SITE.repo)}/tree/main/research/${esc(w.id)}" rel="noopener noreferrer">code</a></span></li>`).join("")}</ol>`);
}
function huntList() { return dataRegion(`<ul class="cands">${HUNT.map((e) => candCard(e)).join("")}</ul>`); }
function candBody(e) {
  const forms = FORMS.map(([k, label]) => { const c = cellOf(e, k);
    return `<li class="form s-${c.cls}"><span class="g" aria-hidden="true">${c.glyph}</span><b>${label}</b><span class="v">${esc(c.text)}</span></li>`; }).join("");
  const r = ranksOf(e.id), ex = e.experiment || {};
  const row = (k, v) => v ? `<dt>${k}</dt><dd>${esc(v)}</dd>` : "";
  return dataRegion(`<p class="crumb"><a href="/candidates/">Candidates</a></p><h1>${esc(plainName(e))}</h1>` +
    `<p class="intro">${esc(PROG.labels[e.id])}. An idea being tested, not a treatment.</p>` +
    `<section class="sec"><h2>Covers ${fullOf(e)} of 4</h2><ul class="forms">${forms}</ul></section>` +
    `<details class="techd"><summary>Technical details</summary><dl>${row("Register name", e.name)}${row("Mechanism", e.mechanism)}${row("Test", ex.name)}` +
    `${row("Probe", e.probe)}${row("Risk", e.liability)}${row("Ruled out if", e.kill_condition)}` +
    `${row("Rank", VEC.map(([, w], i) => `${r[i]} of ${SEATED.length} (${w})`).join(", "))}</dl></details>`);
}
function huntPages() {
  return HUNT.map((e) => ({ file: `candidates/${e.id}`, path: candUrl(e), title: `${plainName(e)}: an idea for treating akathisia`, class: "cand-page", scripts: "",
    description: `${plainName(e)}: ${PROG.labels[e.id]}. Which forms of akathisia it should reach, and how it would be tested.`, body: candBody(e) }));
}

// ---------- the top 10 lists (data/top10/lists.json, owner-approved) ----------
// One list of ten shows at a time; top-ten.js cycles them. Without JavaScript every
// list shows and the cycle buttons stay hidden. Every item opens something: a paper,
// a patent or a page of this site, or (community posts, which never link out) a
// short paraphrase in place.
const TOP10 = JSON.parse(read(join(DATA, "top10", "lists.json")).replace(/^﻿/, ""));
const T10_EXT = /^https:\/\/(pubmed\.ncbi\.nlm\.nih\.gov\/\d+\/|doi\.org\/10\.\d{4,}\/\S+|patents\.google\.com\/patent\/[A-Z]{2}\d+[A-Z]\d?\/en)$/;
for (const l of TOP10.lists) {
  if (!/^[a-z]+$/.test(l.id) || !l.title) fail(`data/top10/lists.json: bad list ${l.id}`);
  if (l.items.length !== 10) fail(`data/top10/lists.json: ${l.id} has ${l.items.length} items, not 10`);
  for (const it of l.items) {
    if (!it.t || !it.w) fail(`data/top10/lists.json: ${l.id} has an item without a title or reason`);
    if (!it.u === !it.d) fail(`data/top10/lists.json: ${l.id} "${it.t}" needs exactly one of a link (u) or a summary (d)`);
    if (it.u && !T10_EXT.test(it.u) && !/^\/candidates\/[a-z0-9-]+\/$/.test(it.u)) fail(`data/top10/lists.json: ${l.id} links outside PubMed, DOI, Google Patents or /candidates/: ${it.u}`);
    if (l.id === "posts" && it.u) fail("data/top10/lists.json: community posts never link to the post");
  }
}
function topTen() {
  const n = TOP10.lists.length;
  const nav = `<nav class="t10-nav" aria-label="Lists">${TOP10.lists.map((l) => `<a href="#${l.id}">${esc(l.title)}</a>`).join("")}</nav>`;
  const bar = (where) => `<div class="t10-bar t10-bar-${where}" hidden><button type="button" class="t10-step" data-step="-1"><span aria-hidden="true">←</span> <span class="t10-lab">Previous</span></button>` +
    `<span class="t10-pos"${where === "top" ? ' aria-live="polite"' : ""}>1 / ${n}</span>` +
    `<button type="button" class="t10-step" data-step="1"><span class="t10-lab">Next</span> <span aria-hidden="true">→</span></button></div>`;
  const row = (it, i) => {
    const inner = `<span class="t10-n">${i + 1}</span><span class="t10-b"><span class="t10-t">${esc(it.t)}</span>` +
      `${it.m ? `<span class="t10-m">${esc(it.m)}</span>` : ""}<span class="t10-w">${esc(it.w)}</span></span>`;
    if (it.d) return `<li><details class="t10-row"><summary>${inner}<span class="t10-i t10-more" aria-hidden="true"></span></summary><p class="t10-d">${esc(it.d)}</p></details></li>`;
    const ext = /^https:/.test(it.u);
    return `<li><a class="t10-row" href="${esc(it.u)}"${ext ? ' rel="noopener noreferrer"' : ""}>${inner}<span class="t10-i" aria-hidden="true">${ext ? "↗" : "→"}</span></a></li>`;
  };
  const lists = TOP10.lists.map((l) => `<section class="t10" id="${l.id}" aria-label="${esc(l.title)}"><h2 tabindex="-1">${esc(l.title)}</h2>${l.note ? `<p class="t10-note">${esc(l.note)}</p>` : ""}<ol>` +
    l.items.map(row).join("") + `</ol></section>`).join("");
  return dataRegion(`<div class="t10-wrap">${nav}${bar("top")}${lists}${bar("bottom")}</div>`);
}

// The research maps, on /engine/.
function labBlock() {
  const fig = (c) => { const s = ASSET.get(`shots/${c.key}.webp`); return s ? `<img src="${s}" alt="Part of the ${esc(c.title)}" loading="lazy" width="1280" height="800">` : ""; };
  return `<ul class="map-grid">${CARDS.map((c) => `<li><a class="map" href="${esc(c.href)}"><span class="map-fig">${fig(c)}</span>` +
    `<span class="map-name">${esc(c.title)}</span><span class="map-desc">${c.desc()}</span></a></li>`).join("")}</ul>`;
}
// What people with one kind of akathisia tried, most tried first.
function typedTop(type, limit = 8) {
  const rows = TROWS.filter((r) => !r.variant_of && typeRow(r, type)).sort((a, b) => typeRow(b, type).n - typeRow(a, type).n).slice(0, limit);
  return dataRegion(`<ol class="tlist">${rows.map((r) => treatmentRow(r, type)).join("")}</ol>`);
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
  evidence: "Evidence records" };
const VIEWER_HREF = { schema: "/viewers/schema/#src=both&v=map" };
const NAV = [["/candidates/", "Candidates"], ["/engine/", "How it works"], ["/research/", "Research"], ["/reports/", "Patient data"]];
const MORE = [["/treatments/", "What people tried"], ["/causes/", "What caused it"], ["/method/", "Method"]];
function chromeHeader(current, name) {
  const cur = (h) => (h === current ? ' aria-current="page"' : "");
  const links = NAV.map(([h, l]) => `<a href="${h}"${cur(h)}>${l}</a>`).join("");
  const more = MORE.map(([h, l]) => `<a href="${h}"${cur(h)}>${l}</a>`).join("");
  const maps = Object.entries(VIEWER_NAMES).map(([k, n]) => {
    const h = `/viewers/${k}/`;
    return `<a href="${esc(VIEWER_HREF[k] || h)}"${cur(h)}>${esc(n)}</a>`;
  }).join("");
  return `<header class="pt-head"><a class="pt-mark" href="/"><svg class="pt-glyph" viewBox="0 0 28 16" aria-hidden="true"><path d="M1 8.5c2 0 2.4-5 4.3-5s2.2 9 4.4 9 2.3-11 4.6-11 2.1 12 4.4 12 2.2-8 4.2-8 1.8 3 3.1 3"/></svg><span>akathisia.ai</span></a>` +
    (name ? `<span class="pt-sep" aria-hidden="true">/</span><span class="pt-name">${esc(name)}</span>` : "") +
    `<nav class="pt-nav" aria-label="Main">${links}<details class="pt-menu${String(current).startsWith("/viewers/") || MORE.some(([h]) => h === current) ? " pt-on" : ""}"><summary><span class="pt-wide">More</span><span class="pt-narrow">Menu</span></summary><div class="pt-pop">` +
    `<div class="pt-pages"><div class="pt-k">Pages</div>${links}</div>${more}` +
    (String(current).startsWith("/viewers/") || current === "/engine/" ? `<div class="pt-k">Research maps</div>${maps}` : "") + `</div></details></nav></header>`;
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

// ---------- the lab: one figure per research map. A figure is assets/shots/<key>.webp (1280x800). ----------
const CARDS = [
  { key: "brainmap", project: "akapath", title: "Brain map", href: "/viewers/brainmap/",
    desc: () => "1,225 pathways and 1,326 targets by body system." },
  { key: "engine", project: "akagen", title: "Mechanism map", href: "/viewers/engine/",
    desc: () => "AI-proposed mechanism families, wired to the symptoms each explains." },
  { key: "census", project: "akagen", title: "Target ideas", href: "/viewers/census/",
    desc: () => "Gene candidates by state, then the acute effect map." },
  { key: "schema", project: "cureallaka", title: "Schema map", href: "/viewers/schema/#src=both&v=map",
    desc: () => "Drugs, receptors, regions and symptoms around akathisia, colored by claim." },
  { key: "evidence", project: "vendor-analysis", title: "Evidence records", href: "/viewers/evidence/",
    desc: () => "241 compounds, with cited findings per state." },
];
for (const c of CARDS) {
  const m = c.href.match(/^\/viewers\/([a-z0-9-]+)\//);
  if (m && !VIEWER_KEYS.includes(m[1])) fail(`card ${c.key} points at a missing viewer: ${c.href}`);
}
for (const k of VIEWER_KEYS) if (!CARDS.some((c) => c.href.startsWith(`/viewers/${k}/`))) fail(`viewer ${k} has no card on /engine/`);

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
  if (FAMILIES.length) views.push({ view: "families", path: "/treatments/families/", title: "What people tried, by drug class", scripts: "",
    description: "Treatments grouped by drug class, such as beta blockers or benzodiazepines, with how many people tried each class and what they said happened." });
  views.push({ view: "worse", path: "/worse/", title: "What people said made it worse", scripts: "",
    description: "Treatments that people with akathisia said made it worse or could not tolerate, sorted by how many said so, with how many tried each one." });
  return views.map((v) => ({ ...page, ...v }));
}

// One line of views under the title.
function viewsBlock(current) {
  // Two groups: who (everyone, or one kind of akathisia), then how the list is arranged.
  const who = [["all", "/treatments/", "All"], ...VIEW_TYPES.map((t) => [t, `/treatments/${t}/`, TYPE_LABEL[t]])];
  const how = [["worse", "/worse/", "Worse first"]];
  if (FAMILIES.length) how.push(["families", "/treatments/families/", "Drug classes"]);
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
  if (view === "families") return `<p class="lead">A person counts once per class.</p>`;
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
  ["akathisia-families.csv", "Drug classes",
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
  out.push(`<h1>${esc(e.label)}${brandTag(e.key)}</h1>`);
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
      bar(t, T_ORDER) + counts(t, T_ORDER) + trapNote(t) +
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
    hope: hopeBlock,
    credited: () => creditedBlock(),
    durations: () => durationBlock(),
    splitstop: splitStop,
    felt: () => feltShouts(),
    feltcorpus: () => shouts(FELT_SHOUTS),
    longshouts: () => shouts(LONG_SHOUTS),
    stopcredit: stopCredit,
    yearscredit: yearsCredit,
    erfear: () => `${sn("er_fear").replace(/^./, (c) => c.toUpperCase())} people here wrote that they feared the ER, a hospital or a psych ward: being called anxious or psychotic, and given more of the drug.`,
    singledose: singleDose,
    topten: topTen, huntgrid: huntGrid, huntsplit: huntSplit, huntfacts: huntFacts, huntleaders: huntLeaders, huntmaint: huntMaint,
    huntnext: () => huntNext(), huntnextshort: () => huntNext(3), huntdead: () => huntDead(), huntdeadtop: () => huntDead(6), huntgaps: huntGaps, huntwings: huntWings, huntlist: huntList,
    huntcount: () => fmt(SEATED.length),
    creditline: () => { const rows = CORPUS.recovery.credited.filter((r) => !r.mixed).slice(0, 5);
      return dataRegion(`<p class="plain">What people who got out named most: ${rows.map((r) => `${esc(r.what.charAt(0).toLowerCase() + r.what.slice(1))} (${fmt(r.writers)})`).join(", ")}.</p>`); },
    checks: checksTable,
    durationhow: () => { const s = CORPUS.recovery.duration_note; if (!s) fail("counts.json: no recovery.duration_note"); return esc(s); },
    worsecorpus: () => shouts(WORSE_SHOUTS, true),
    lab: labBlock,
    writers: () => Number(CORPUS.writers_total).toLocaleString("en-US"),
    followed: () => followedLine(),
    followedarcs: () => followedArcs(),
    recovered: () => `${Number(CORPUS.recovery.real_low).toLocaleString("en-US")} to ${Number(CORPUS.recovery.real_high).toLocaleString("en-US")}`,
  };
  const argBlocks = {
    voices: (id, n) => voicesBlock(id, n),
    voicesout: (id, n) => voicesBlock(id, n, "out"),
    voicesdark: (id, n) => voicesBlock(id, n, "dark"),
    pick: (spec) => pickBlock(spec),
    pickout: (spec) => pickBlock(spec, "out"),
    pickdark: (spec) => pickBlock(spec, "dark"),
    corpus: (k) => cn(k),
    recovery: (k) => Number(CORPUS.recovery[k]).toLocaleString("en-US"),
    durations: (path) => durationBlock(path),
    arcs: (path) => arcsBlock(path),
    followed: (path) => followedLine(path),
    followedarcs: (path) => followedArcs(path),
    namedof: (classes, keys) => namedOf(classes.split(","), keys ? keys.split(",") : []),
    creditn: (label) => { const r = CORPUS.recovery.credited.find((x) => x.what === label); if (!r) fail(`no credit row ${label}`); return fmt(r.writers); },
    typed: (type) => typedTop(type),
    causesof: (classes, keys) => causesOf(classes.split(","), keys ? keys.split(",") : []),
  };
  return body.replace(/\{\{([a-z]+)(?::([^}|]+)(?:\|([^}]+))?)?\}\}/g, (all, name, arg, label) => {
    if (name === "pmid") return cite(arg, label);
    if (name === "nct") return citeTrial(arg, label);
    if (arg === undefined && blocks[name]) return blocks[name]();
    if (arg !== undefined && argBlocks[name]) return argBlocks[name](arg, label);
    fail(`${page.file}: unknown placeholder ${all}`);
  });
}

const ORDER = ["index.html", "candidates.html", "engine.html", "treatments.html", "causes.html", "reports.html", "method.html", "research.html", "404.html"];
const files = readdirSync(join(SRC, "pages")).filter((f) => f.endsWith(".html"));
for (const f of files) if (!ORDER.includes(f)) fail(`page ${f} is not in ORDER`);
const pages = [...ORDER.map(parsePage).flatMap((p) => (p.views === "treatments" ? treatmentViews(p) : [p])), ...reportPages(), ...huntPages()];
{
  const seen = new Set();
  for (const p of pages) { if (seen.has(p.path)) fail(`two pages at ${p.path}`); seen.add(p.path); }
  for (const r of REMOVED) if (seen.has(`/${r}/`)) fail(`/${r}/ is both a page and a redirect`);
}

export function words(html) {
  const text = html.replace(/<!--data-->[\s\S]*?<!--\/data-->/g, " ").replace(/<!--voices-->[\s\S]*?<!--\/voices-->/g, " ").replace(/<template[\s\S]*?<\/template>/g, " ")
    .replace(/<(script|style|svg)[\s\S]*?<\/\1>/g, " ").replace(/<[^>]+>/g, " ").replace(/&[a-z#0-9]+;/gi, " ");
  return (text.match(/[A-Za-z0-9À-ɏ][^\s]*/g) || []).length;
}

const navSection = (p) => (p.startsWith("/treatments/") ? "/treatments/" : p.startsWith("/reports/") ? "/reports/" : p.startsWith("/candidates/") ? "/candidates/" : p);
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
