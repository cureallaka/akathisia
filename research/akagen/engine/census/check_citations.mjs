#!/usr/bin/env node
// check_citations.mjs — citation EXISTENCE pass over the census pilot's
// as-given citations (the 39 target records across P4-A/B/C). Existence only:
// a strict match says the cited RECORD exists (year + journal/title tokens
// match), never that it says what the claim says (AGENTS.md rule 5; "existence
// is not support").
//
//   node engine/census/check_citations.mjs             # resolve (cache-aware)
//   node engine/census/check_citations.mjs --offline   # summarize from cache only
//
// Census citation shapes handled (measured 2026-10-02: 285 entries, 282 distinct):
//   {"id":"PMID 12223546 (Lee et al., 2002, J Neurosci | AC5-null ...)", "title": "...", "year": 0}
//   {"id":"Ferrini et al., 2021, Mov Disord (ADCY5 striatal cAMP biology)", "year": 0}
//   {"id":"inference", ...}                                     -> marker
// Reuses engine/tools/pilot_citations.mjs's resolver/graders (parseCitation,
// journalTokensOverlap) and engine/tools/citation_pass.mjs's euThrottled —
// adapted inputs, never re-implemented. A PMID-given citation is verified by
// ESummary directly (the record exists by construction); its as-given TITLE is
// token-compared against the real record, and a mismatch is its own class —
// existence and agreement are different facts. Rate limits: E-utilities >= 2.5 s
// (tool=akathisia-research-program), Crossref >= 1 s; cache under the gitignored
// scratch path so re-runs cost zero. Zero OE asks, zero OpenRouter.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { euThrottled, queryFrom } from "../tools/citation_pass.mjs";
import { parseCitation, journalTokensOverlap } from "../tools/pilot_citations.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");
const RUN_DIRS = [
  "engine/runs/2026-10-02_census_p4a",
  "engine/runs/2026-10-02_census_p4b",
  "engine/runs/2026-10-02_census_p4c",
];
const OUT = path.join(WING, "engine", "census", "pilot_citations.resolved.json");
const CACHE = path.join(WING, "runs", "_handoff-scratch", "citation-cache");
const CROSSREF = "https://api.crossref.org/works";
let lastCrossref = 0;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const cachePath = (kind, key) => path.join(CACHE, kind + "-" + Buffer.from(key, "utf8").toString("base64url").slice(0, 90) + ".json");
const readCache = (k, key) => { try { return JSON.parse(fs.readFileSync(cachePath(k, key), "utf8")); } catch { return null; } };
const writeCache = (k, key, obj) => { fs.mkdirSync(CACHE, { recursive: true }); fs.writeFileSync(cachePath(k, key), JSON.stringify(obj, null, 1) + "\n"); };

const titleTokens = (s) => String(s || "").toLowerCase().replace(/[^a-z]+/g, " ").split(" ").filter((w) => w.length >= 4);
const titleOverlap = (a, b) => {
  const A = new Set(titleTokens(a)), B = new Set(titleTokens(b));
  let hit = 0;
  for (const t of A) if (B.has(t)) hit++;
  return { hit, of: A.size };
};

async function crossrefThrottled(url) {
  const wait = lastCrossref + 1000 - Date.now();
  if (wait > 0) await sleep(wait);
  lastCrossref = Date.now();
  let res = await fetch(url, { headers: { "User-Agent": "akagen-citation-existence/1.0 (research tooling)" } });
  if (res.status === 429 || res.status >= 500) { await sleep(3000); lastCrossref = Date.now(); res = await fetch(url, { headers: { "User-Agent": "akagen-citation-existence/1.0 (research tooling)" } }); }
  if (!res.ok) throw new Error("Crossref HTTP " + res.status);
  return res;
}

async function esummary(ids) {
  const key = "esum:" + ids.join(",");
  let doc = readCache("eutils", key);
  if (!doc) {
    const url = `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id=${ids.join(",")}&retmode=json&tool=akathisia-research-program`;
    const res = await euThrottled(url);
    doc = await res.json();
    writeCache("eutils", key, doc);
  }
  const out = new Map();
  for (const id of ids) {
    const r = doc?.result?.[id];
    // ESummary result records carry `uid`, not `id` (measured: the r.id gate
    // rejected every record and sent all PMID-path citations to unresolved).
    if (r) out.set(String(id), { pmid: String(id), pubdate: r.pubdate || "", epubdate: r.epubdate || "", source: r.source || "", title: String(r.title || "").replace(/<[^>]+>/g, "") });
  }
  return out;
}

async function esearch(terms) {
  const key = "es:" + terms.join("|");
  let pm = readCache("eutils", key);
  if (!pm) {
    const url = `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=${encodeURIComponent(terms.join(" AND "))}&retmode=json&retmax=5&tool=akathisia-research-program`;
    const res = await euThrottled(url);
    const j = await res.json();
    pm = { ids: j?.esearchresult?.idlist || [], count: Number(j?.esearchresult?.count ?? 0) };
    writeCache("eutils", key, pm);
  }
  return pm;
}

// Parse the census id string into {pmid} | {author, year, journal, title} | marker.
function parseCensusCitation(entry) {
  const id = String(entry?.id || "").trim();
  const givenTitle = String(entry?.title || "").trim();
  const givenYear = Number(entry?.year) || null;
  const pm = id.match(/^(?:PMID\s*:?\s*|pmid:?)(\d{4,8})\b/i) || id.match(/\(\s*(?:PMID\s*:?\s*)(\d{4,8})\s*\)/i) || id.match(/\b(?:PMID\s*:?\s*)(\d{4,8})\b/i);
  if (pm) return { kind: "pmid", pmid: pm[1], id, givenTitle, givenYear };
  if (/^inference\b/i.test(id)) return { kind: "marker", id, givenTitle };
  // author-year-journal (+ optional "(short title)" parenthesis)
  const body = id.replace(/\(([^)]*)\)\s*$/, " $1"); // pull the parenthetical in as searchable text
  const parts = parseCitation(body + (givenTitle ? " " + givenTitle : ""));
  const p = parts[0] || null;
  const year = givenYear || (p && p.year ? Number(p.year) : null);
  const journal = p && p.journal ? p.journal : null;
  const author = p && p.first_author ? p.first_author : null;
  if (author && year) return { kind: "author-year", id, givenTitle, givenYear, author, year, journal, etAl: p.et_al };
  return { kind: "unparseable", id, givenTitle };
}

async function resolveOne(entry) {
  const c = parseCensusCitation(entry);
  if (c.kind === "marker") return { ...c, class: "marker" };
  if (c.kind === "unparseable") return { ...c, class: "unparseable" };
  if (c.kind === "pmid") {
    const recs = await esummary([c.pmid]);
    const rec = recs.get(c.pmid);
    if (!rec) return { ...c, class: "unresolved", note: "PMID not found in PubMed" };
    const ov = titleOverlap(c.givenTitle, rec.title);
    const yearOk = !c.givenYear || String(rec.pubdate || "").includes(String(c.givenYear)) || String(rec.epubdate || "").includes(String(c.givenYear));
    return {
      ...c, class: ov.hit > 0 ? "strict" : "pmid-title-mismatch", matched_pmid: rec.pmid,
      matched_title: rec.title.slice(0, 200), matched_journal: rec.source, pubdate: rec.pubdate,
      title_tokens_hit: ov.hit, title_tokens_of: ov.of, year_field_ok: yearOk,
    };
  }
  // author-year path: PubMed esearch (author + year [+ journal words]) -> candidates
  const au = c.author.replace(/[^A-Za-zÀ-ÿ'’-].*$/, "").trim();
  const terms = [];
  if (au) terms.push(au + "[Author]");
  if (c.year) terms.push(String(c.year) + "[DP]");
  if (c.journal) terms.push(c.journal.split(/\s+/)[0] + "[Journal]");
  const q = queryFrom(c.id);
  const pm = await esearch(terms.length ? terms : [q]);
  if (pm.ids && pm.ids.length) {
    const recs = await esummary(pm.ids.slice(0, 5));
    const hit = [...recs.values()].find((r) =>
      String(r.pubdate || "").includes(String(c.year)) &&
      (journalTokensOverlap(r.source, c.journal) || (c.givenTitle && titleOverlap(c.givenTitle, r.title).hit > 0)));
    if (hit) {
      const ov = c.givenTitle ? titleOverlap(c.givenTitle, hit.title) : { hit: null, of: null };
      return { ...c, class: "strict", matched_pmid: hit.pmid, matched_title: hit.title.slice(0, 200), matched_journal: hit.source, title_tokens_hit: ov.hit, title_tokens_of: ov.of };
    }
    return { ...c, class: "weak", note: `PubMed search hit ${pm.count} record(s), none matching year+journal/title` , pmcount: pm.count };
  }
  // Crossref fallback
  const crKey = "cr:" + c.id.slice(0, 120);
  let cr = readCache("crossref", crKey);
  if (!cr) {
    const crQ = [c.author, c.year, c.journal].filter(Boolean).join(" ");
    const url = `${CROSSREF}?query.bibliographic=${encodeURIComponent(crQ)}&rows=3&select=DOI,title,issued,author,container-title`;
    try {
      const res = await crossrefThrottled(url);
      const j = await res.json();
      const items = j?.message?.items || [];
      const hit = items.find((it) => it?.issued?.["date-parts"]?.[0]?.[0] === c.year);
      cr = hit ? { doi: hit.DOI, title: (hit.title || [])[0] || null, container: (hit["container-title"] || [])[0] || null, year: c.year } : { miss: true };
    } catch (e) { cr = { error: String(e.message).slice(0, 120) }; }
    writeCache("crossref", crKey, cr);
  }
  if (cr && !cr.miss && !cr.error) {
    const ov = titleOverlap(c.givenTitle, cr.title);
    if (journalTokensOverlap(cr.container, c.journal) || ov.hit > 0) return { ...c, class: "strict", source: "crossref", doi: cr.doi, matched_title: cr.title, matched_journal: cr.container };
    return { ...c, class: "weak", source: "crossref", note: "crossref year-hit only" };
  }
  return { ...c, class: "unresolved" };
}

async function main() {
  const offline = process.argv.includes("--offline");
  // collect distinct citation entries across the three runs
  const entries = new Map(); // key -> {entry, sources:Set}
  for (const run of RUN_DIRS) {
    const cellsRoot = path.join(WING, run, "cells");
    for (const d of fs.readdirSync(cellsRoot).sort()) {
      const claimsDir = path.join(cellsRoot, d, "claims");
      for (const f of fs.readdirSync(claimsDir).sort()) {
        const doc = JSON.parse(fs.readFileSync(path.join(claimsDir, f), "utf8"));
        for (const c of doc.claims || []) {
          for (const x of c.citations || []) {
            const key = (String(x.id || "") + "||" + String(x.title || "")).toLowerCase().slice(0, 240);
            if (!entries.has(key)) entries.set(key, { entry: x, sources: new Set(), genes: new Set() });
            entries.get(key).sources.add(doc.label);
            const g = c.target_id; if (g) entries.get(key).genes.add(g);
          }
        }
      }
    }
  }
  console.error(`[cite] ${entries.size} distinct citation entr(ies) across ${RUN_DIRS.length} run(s)`);
  const results = [];
  let done = 0;
  for (const [key, rec] of entries) {
    const r = offline ? { ...parseCensusCitation(rec.entry), class: "unchecked" } : await resolveOne(rec.entry);
    results.push({ id: rec.entry.id, title: rec.entry.title, year: rec.entry.year, genes: [...rec.genes].sort(), sources: [...rec.sources].sort(), ...r });
    done++;
    if (done % 25 === 0) console.error(`[cite] ${done}/${entries.size} resolved`);
  }
  const counts = {};
  for (const r of results) counts[r.class] = (counts[r.class] || 0) + 1;
  const perGene = {};
  for (const r of results) for (const g of r.genes || []) {
    perGene[g] = perGene[g] || { strict: 0, weak: 0, "pmid-title-mismatch": 0, unresolved: 0, marker: 0, unparseable: 0, other: 0 };
    perGene[g][r.class] = (perGene[g][r.class] || 0) + 1;
  }
  const doc = {
    lane: "HYPOTHESIS WING — citation EXISTENCE pass over the census pilot's as-given citations. Existence is not support and not evidence (AGENTS.md rules 4, 5). 'strict' = the cited RECORD exists and year+journal-or-title tokens match; 'pmid-title-mismatch' = the PMID exists but its real title does not token-overlap the as-given title (existence and agreement are different facts); 'weak' = a search hit on author/year tokens only; 'unresolved' = nothing matched; 'marker' = the 'inference' provenance marker.",
    generated_utc: new Date().toISOString(),
    inputs: { runs: RUN_DIRS, rate_limits: "eutils >= 2.5s (tool=akathisia-research-program); crossref >= 1s; cache runs/_handoff-scratch/citation-cache/ (gitignored)" },
    summary: counts,
    per_gene: perGene,
    citations: results.sort((a, b) => (a.genes[0] || "").localeCompare(b.genes[0] || "") || (a.class || "").localeCompare(b.class || "")),
  };
  fs.writeFileSync(OUT, JSON.stringify(doc, null, 1) + "\n");
  console.log(JSON.stringify(counts));
  console.log("wrote", path.relative(WING, OUT));
}
main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });