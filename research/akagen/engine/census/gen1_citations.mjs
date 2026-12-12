#!/usr/bin/env node
// gen1_citations.mjs — census generation 1 citation EXISTENCE pass (T5 of
// runs/HANDOFF-2026-10-03.md; maintainer box N1). Takes the citations of the USED
// records (both repeats) of every shortlisted row in scores.json and resolves
// them for EXISTENCE ONLY, with the resolver functions imported (never
// re-implemented): parseCitation + journalTokensOverlap from
// engine/tools/pilot_citations.mjs, euThrottled (+ queryFrom) from
// engine/tools/citation_pass.mjs.
//
// Rates/caps (brief §1.3): NCBI E-utilities <= 1500 requests at >= 2.5 s apart
// (enforced by euThrottled; tool=akathisia-research-program, no key/email);
// Crossref <= 300 at >= 1 s apart. EVERY response (failures included) is cached
// under runs/_handoff-scratch/gen1-citation-cache/ keyed by sha256 of the full
// URL, so a re-run costs zero requests. No other host. Zero OE asks, zero
// OpenRouter calls.
//
// Output engine/census/gen1/citations.json carries COUNTS ONLY (per row and
// summary) — no citation titles, no answer text (brief §8). At a cap the run
// stops and marks T5 PARTIAL. A small local title-token-overlap helper mirrors
// engine/census/check_citations.mjs's titleOverlap (glue only; the resolvers
// named in F14 are imported). Existence is not support (AGENTS.md rule 5).

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { parseCitation, journalTokensOverlap } from "../tools/pilot_citations.mjs";
import { euThrottled, queryFrom } from "../tools/citation_pass.mjs";

const EUTILS_CAP = 1500;
const CROSSREF_CAP = 300;
const CACHE = path.join("runs", "_handoff-scratch", "gen1-citation-cache");
const CROSSREF = "https://api.crossref.org/works";
let lastCrossref = 0;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function parseArgs() {
  const o = { scores: "engine/census/gen1/scores.json", inventory: "engine/census/gen1/inventory.json", out: "engine/census/gen1/citations.json" };
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--scores") o.scores = a[++i];
    else if (a[i] === "--inventory") o.inventory = a[++i];
    else if (a[i] === "--out") o.out = a[++i];
  }
  return o;
}
const readJSON = (p) => JSON.parse(fs.readFileSync(p, "utf8"));
const cachePath = (kind, url) => path.join(CACHE, kind + "-" + crypto.createHash("sha256").update(url).digest("hex") + ".json");
function readCache(kind, url) { try { return JSON.parse(fs.readFileSync(cachePath(kind, url), "utf8")); } catch { return null; } }
function writeCache(kind, url, obj) { fs.mkdirSync(CACHE, { recursive: true }); fs.writeFileSync(cachePath(kind, url), JSON.stringify(obj, null, 1) + "\n"); }

const args = parseArgs();
const offline = process.argv.includes("--offline");
const scores = readJSON(args.scores);
const inventory = readJSON(args.inventory);

// ---- collect shortlisted rows and their citations -----------------------------
const shortlisted = new Set();
for (const ph of Object.keys(scores.phenotypes)) {
  for (const e of [...scores.phenotypes[ph].relief, ...scores.phenotypes[ph].worsen]) shortlisted.add(e.cell_id);
}
const rowCells = [...shortlisted].sort();
const rowCitationKeys = new Map(); // cell_id -> Set of entry keys (order-stable)
const entries = new Map(); // key -> { entry, rows:Set }
for (const cellId of rowCells) {
  const row = inventory.rows.find((r) => r.cell_id === cellId);
  if (!row) continue;
  const keys = new Set();
  for (const rep of [1, 2]) {
    const e = row["repeat" + rep];
    if (!e || e.status !== "USED" || !e.claims_file) continue;
    const doc = readJSON(e.claims_file);
    for (const rec of doc.claims || []) {
      for (const x of rec.citations || []) {
        const key = (String(x.id || "") + "||" + String(x.title || "")).toLowerCase().slice(0, 240);
        keys.add(key);
        if (!entries.has(key)) entries.set(key, { entry: x, rows: new Set() });
        entries.get(key).rows.add(cellId);
      }
    }
  }
  rowCitationKeys.set(cellId, keys);
}
const entryKeys = [...entries.keys()].sort();

// ---- local glue: title token overlap (mirrors check_citations.mjs) ------------
function titleOverlap(a, b) {
  const toks = (s) => String(s || "").toLowerCase().replace(/<[^>]+>/g, " ").replace(/[^a-z]+/g, " ").split(" ").filter((w) => w.length >= 4);
  const A = toks(a), B = new Set(toks(b));
  let hit = 0;
  for (const t of A) if (B.has(t)) hit++;
  return { hit, of: A.size };
}

// ---- parse (census shape, mirrors check_citations.mjs using imported parseCitation)
function parseCensusCitation(entry) {
  const id = String(entry?.id || "").trim();
  const givenTitle = String(entry?.title || "").trim();
  const givenYear = Number(entry?.year) || null;
  const pm = id.match(/^(?:PMID\s*:?\s*|pmid:?)(\d{4,8})\b/i) || id.match(/\(\s*(?:PMID\s*:?\s*)(\d{4,8})\s*\)/i) || id.match(/\b(?:PMID\s*:?\s*)(\d{4,8})\b/i);
  if (pm) return { kind: "pmid", pmid: pm[1], id, givenTitle, givenYear };
  if (/^inference\b/i.test(id)) return { kind: "marker", id, givenTitle };
  const body = id.replace(/\(([^)]*)\)\s*$/, " $1");
  const parts = parseCitation(body + (givenTitle ? " " + givenTitle : ""));
  const p = parts[0] || null;
  const year = givenYear || (p && p.year ? Number(p.year) : null);
  const journal = p && p.journal ? p.journal : null;
  const author = p && p.first_author ? p.first_author : null;
  if (author && year) return { kind: "author-year", id, givenTitle, givenYear, author, year, journal, etAl: p.et_al };
  return { kind: "unparseable", id, givenTitle };
}

// ---- throttled fetchers with caps and sha256-keyed cache -----------------------
// Request accounting: each DISTINCT url counts once (first encounter), in both
// live and offline-replay modes — so an offline replay of the same entry order
// reproduces the online run's request positions exactly, including any cap stop.
// Offline mode makes ZERO live requests: a cache miss on first encounter stops
// the run (capped='offline_cache_miss_<kind>'), leaving later entries unchecked.
let eutilsReq = 0, crossrefReq = 0, capped = null;
const seenEs = new Set(), seenEsu = new Set(), seenCr = new Set();
async function crossrefThrottled(url) {
  const wait = lastCrossref + 1000 - Date.now();
  if (wait > 0) await sleep(wait);
  lastCrossref = Date.now();
  let res = await fetch(url, { headers: { "User-Agent": "akagen-citation-existence/1.0 (research tooling)" } });
  if (res.status === 429 || res.status >= 500) { await sleep(3000); lastCrossref = Date.now(); res = await fetch(url, { headers: { "User-Agent": "akagen-citation-existence/1.0 (research tooling)" } }); }
  if (!res.ok) throw new Error("Crossref HTTP " + res.status);
  return res;
}
async function esearch(terms) {
  const url = `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=${encodeURIComponent(terms.join(" AND "))}&retmode=json&retmax=5&tool=akathisia-research-program`;
  let pm = readCache("esearch", url);
  if (seenEs.has(url)) return pm; // repeat encounter: cache read only, never counted
  seenEs.add(url);
  if (pm) { eutilsReq++; return pm; } // offline replay (or repeat in live mode): counted once
  if (offline) { capped = capped || "offline_cache_miss_esearch"; return null; }
  if (eutilsReq >= EUTILS_CAP) { capped = capped || "eutils_cap"; return null; }
  eutilsReq++;
  const res = await euThrottled(url);
  const j = await res.json();
  pm = { ids: j?.esearchresult?.idlist || [], count: Number(j?.esearchresult?.count ?? 0) };
  writeCache("esearch", url, pm);
  return pm;
}
async function esummaryChunks(ids) {
  // batched, cached; returns Map pmid -> record
  const out = new Map();
  const chunks = [];
  for (let i = 0; i < ids.length; i += 100) chunks.push(ids.slice(i, i + 100));
  for (const chunk of chunks) {
    const url = `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id=${chunk.join(",")}&retmode=json&tool=akathisia-research-program`;
    let doc = readCache("esummary", url);
    if (seenEsu.has(url)) { /* repeat: cache only */ }
    else {
      seenEsu.add(url);
      if (doc) eutilsReq++;
      else if (offline) { capped = capped || "offline_cache_miss_esummary"; continue; }
      else if (eutilsReq >= EUTILS_CAP) { capped = capped || "eutils_cap"; break; }
      else {
        eutilsReq++;
        const res = await euThrottled(url);
        doc = await res.json();
        writeCache("esummary", url, doc);
      }
    }
    for (const id of chunk) {
      const r = doc?.result?.[id];
      if (r) out.set(String(id), { pmid: String(id), pubdate: r.pubdate || "", epubdate: r.epubdate || "", source: r.source || "", title: String(r.title || "").replace(/<[^>]+>/g, "") });
    }
  }
  return out;
}
async function crossrefHit(c) {
  const crQ = [c.author, c.year, c.journal].filter(Boolean).join(" ");
  const url = `${CROSSREF}?query.bibliographic=${encodeURIComponent(crQ)}&rows=3&select=DOI,title,issued,author,container-title`;
  let cr = readCache("crossref", url);
  if (seenCr.has(url)) return cr; // repeat encounter: cache read only, never counted, no cap check
  seenCr.add(url);
  if (crossrefReq >= CROSSREF_CAP) { capped = capped || "crossref_cap"; return { capped: true }; } // mirrors the live cap position
  if (cr) { crossrefReq++; return cr; } // offline replay: counted once
  if (offline) { capped = capped || "offline_cache_miss_crossref"; return { capped: true }; }
  crossrefReq++;
  try {
    const res = await crossrefThrottled(url);
    const j = await res.json();
    const items = j?.message?.items || [];
    const hit = items.find((it) => it?.issued?.["date-parts"]?.[0]?.[0] === c.year);
    cr = hit ? { doi: hit.DOI, container: (hit["container-title"] || [])[0] || null, year: c.year } : { miss: true };
  } catch (e) { cr = { error: String(e.message).slice(0, 120) }; }
  writeCache("crossref", url, cr);
  return cr;
}

// ---- resolve every distinct entry ------------------------------------------------
const parsed = new Map(); // key -> parse result
for (const key of entryKeys) parsed.set(key, parseCensusCitation(entries.get(key).entry));

// PMID-path and author-year candidates -> batched esummary
const pmidNeeds = new Set();
for (const key of entryKeys) {
  const c = parsed.get(key);
  if (c.kind === "pmid") pmidNeeds.add(c.pmid);
}
if (!offline) console.error(`[cite] entries=${entryKeys.length} rows=${rowCells.length} pmid_direct=${pmidNeeds.size}`);
const records = new Map(); // pmid -> record (filled after esearch stage too)

// pass 1: author-year esearch (cached) to collect candidate pmids
const esearchResult = new Map(); // key -> pm result
for (const key of entryKeys) {
  const c = parsed.get(key);
  if (c.kind !== "author-year") continue;
  const au = c.author.replace(/[^A-Za-zÀ-ÿ'’-].*$/, "").trim();
  const terms = [];
  if (au) terms.push(au + "[Author]");
  if (c.year) terms.push(String(c.year) + "[DP]");
  if (c.journal) terms.push(c.journal.split(/\s+/)[0] + "[Journal]");
  const pm = await esearch(terms.length ? terms : [queryFrom(c.id)]);
  esearchResult.set(key, pm);
  if (pm && pm.ids) for (const id of pm.ids.slice(0, 5)) pmidNeeds.add(String(id));
  if (capped) break;
}
// pass 2: batched esummary for all candidate pmids (self-guarded by cap/offline)
const recs = await esummaryChunks([...pmidNeeds].sort());
for (const [k, v] of recs) records.set(k, v);
// pass 3: grade
function grade(key) {
  const c = parsed.get(key);
  if (c.kind === "marker") return { cls: "marker" };
  if (c.kind === "unparseable") return { cls: "unparseable" };
  if (capped) return { cls: "unchecked" };
  if (c.kind === "pmid") {
    const rec = records.get(c.pmid);
    if (!rec) return { cls: "unresolved", note: "PMID not found in PubMed" };
    const ov = titleOverlap(c.givenTitle, rec.title);
    return { cls: ov.hit > 0 ? "strict" : "pmid-title-mismatch", matched_pmid: rec.pmid, pubdate: rec.pubdate };
  }
  const pm = esearchResult.get(key);
  if (pm && pm.ids && pm.ids.length) {
    const cands = pm.ids.slice(0, 5).map((id) => records.get(String(id))).filter(Boolean);
    const hit = cands.find((r) => String(r.pubdate || "").includes(String(c.year)) && (journalTokensOverlap(r.source, c.journal) || (c.givenTitle && titleOverlap(c.givenTitle, r.title).hit > 0)));
    if (hit) return { cls: "strict", matched_pmid: hit.pmid };
    return { cls: "weak", pmcount: pm.count };
  }
  if (capped) return { cls: "unchecked" };
  return null; // caller falls through to crossref
}
const classes = new Map(); // key -> {cls, ...}
for (const key of entryKeys) {
  const c = parsed.get(key);
  if (c.kind === "marker" || c.kind === "unparseable") { classes.set(key, grade(key)); continue; }
  if (capped) { classes.set(key, { cls: "unchecked" }); continue; }
  let g = grade(key);
  if (g === null) {
    const cr = await crossrefHit(c);
    if (cr.capped) { capped = capped || "crossref_cap"; g = { cls: "unchecked" }; }
    else if (cr.miss || cr.error) g = { cls: "unresolved" };
    else {
      const ov = titleOverlap(c.givenTitle, cr.doi ? cr.title || "" : "");
      if (journalTokensOverlap(cr.container, c.journal) || ov.hit > 0) g = { cls: "strict", source: "crossref", doi: cr.doi };
      else g = { cls: "weak", source: "crossref" };
    }
  }
  classes.set(key, g);
  if (capped) break;
}
// any entries not yet classified (cap hit mid-loop) -> unchecked
for (const key of entryKeys) if (!classes.has(key)) classes.set(key, { cls: "unchecked" });

// ---- per-row and summary counts ---------------------------------------------------
const bucket = (cls) => ({
  given: 1,
  pmid_given: cls.kind === "pmid" ? 1 : 0,
  resolved_strict: cls.cls === "strict" ? 1 : 0,
  title_mismatch: cls.cls === "pmid-title-mismatch" ? 1 : 0,
  weak: cls.cls === "weak" ? 1 : 0,
  unresolvable: cls.cls === "unresolved" ? 1 : 0,
  unparseable: cls.cls === "unparseable" ? 1 : 0,
  inference_markers: cls.cls === "marker" ? 1 : 0,
  unchecked: cls.cls === "unchecked" ? 1 : 0,
});
const rowsOut = {};
for (const cellId of rowCells) {
  const keys = rowCitationKeys.get(cellId) || new Set();
  const acc = { given: 0, pmid_given: 0, resolved_strict: 0, title_mismatch: 0, weak: 0, unresolvable: 0, unparseable: 0, inference_markers: 0, unchecked: 0 };
  for (const key of keys) {
    const g = bucket(classes.get(key) || { cls: "unchecked" });
    for (const k of Object.keys(acc)) acc[k] += g[k];
  }
  rowsOut[cellId] = acc;
}
const summary = { entries: entryKeys.length, given: 0, pmid_given: 0, resolved_strict: 0, title_mismatch: 0, weak: 0, unresolvable: 0, unparseable: 0, inference_markers: 0, unchecked: 0 };
const classCounts = {};
for (const key of entryKeys) {
  const cls = (classes.get(key) || {}).cls || "unchecked";
  classCounts[cls] = (classCounts[cls] || 0) + 1;
  const g = bucket(classes.get(key) || { cls: "unchecked" });
  for (const k of Object.keys(summary)) if (k !== "entries") summary[k] += g[k];
}
const out = {
  banner: "HYPOTHESIS WING — citation EXISTENCE pass over the shortlisted rows' citations (T5, owner box N1). Existence of a cited RECORD is not support and not evidence (AGENTS.md rules 4, 5). Counts only; no citation titles.",
  artifact: args.out,
  generated_by: "engine/census/gen1_citations.mjs",
  inputs: { scores: args.scores, inventory: args.inventory, shortlisted_rows: rowCells.length, distinct_entries: entryKeys.length },
  resolvers: "imported: parseCitation + journalTokensOverlap (engine/tools/pilot_citations.mjs), euThrottled + queryFrom (engine/tools/citation_pass.mjs); local glue: title-token overlap (mirrors check_citations.mjs)",
  rate_limits: `eutils <= ${EUTILS_CAP} at >= 2.5s (tool=akathisia-research-program); crossref <= ${CROSSREF_CAP} at >= 1s; cache runs/_handoff-scratch/gen1-citation-cache/ keyed by sha256(url) — re-run costs zero requests`,
  request_counts: { eutils: eutilsReq, crossref: crossrefReq },
  offline: offline,
  partial: Boolean(capped) || entryKeys.some((k) => (classes.get(k) || {}).cls === "unchecked"),
  partial_reason: capped || (offline ? "offline mode: uncached entries are unchecked" : null),
  class_counts: classCounts,
  summary,
  rows: rowsOut,
};
fs.mkdirSync(path.dirname(args.out), { recursive: true });
fs.writeFileSync(args.out, JSON.stringify(out, null, 2) + "\n");
console.log(JSON.stringify({ entries: entryKeys.length, rows: rowCells.length, eutils: eutilsReq, crossref: crossrefReq, class_counts: classCounts, partial: out.partial, partial_reason: out.partial_reason }));
console.log("wrote", args.out);