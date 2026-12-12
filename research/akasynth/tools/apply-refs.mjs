#!/usr/bin/env node
// apply-refs.mjs — deterministic REF resolution for model edges (Pass B helper, run-2).
// Models may cite literature as "REF:<short-slug>" edges carrying title/authors/year.
// This tool resolves each unique REF against PubMed (title-fielded esearch + esummary),
// and MECHANICALLY applies the best candidate when BOTH hold:
//   (a) title-token overlap >= 0.70, and
//   (b) the resolved PubMed pubdate is <= 2010 for blind models (--blind; the blind arm
//       may not acquire post-2010 evidence even from a mis-remembered citation).
// Applied edges get evidence_id -> PMID:<n>, plus __ref_original and a note in the same
// format run 1 used. Non-applied REFs stay REF: and remain UNGROUNDED (weight 0) — an
// honest outcome, reported. No LLM involved; no score is computed here.
// Usage: node tools/apply-refs.mjs [--blind]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BLIND = process.argv.includes("--blind");
const MODELS = BLIND ? path.join(ROOT, "blind", "models") : path.join(ROOT, "models");
const YEAR_CAP = BLIND ? 2010 : Infinity;
const NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function norm(s) {
  return String(s || "").toLowerCase().replace(/[^a-z0-9 ]+/g, " ").split(/\s+/).filter((t) => t.length > 2);
}
function overlap(expected, actual) {
  const A = new Set(norm(expected));
  const B = new Set(norm(actual));
  if (!A.size) return 0;
  let hit = 0;
  for (const t of A) if (B.has(t)) hit++;
  return hit / A.size;
}
function titleQuery(title) {
  const words = String(title || "").replace(/[^A-Za-z0-9 \-]+/g, " ").split(/\s+/).filter((t) => t.length > 2).slice(0, 12);
  return words.join(" ");
}

async function esearch(term) {
  const url = `${NCBI}/esearch.fcgi?db=pubmed&term=${encodeURIComponent(term)}&retmax=5&retmode=json`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`esearch HTTP ${res.status}`);
  const j = await res.json();
  return (j.esearchresult && j.esearchresult.idlist) || [];
}
async function esummary(pmids) {
  if (!pmids.length) return [];
  const url = `${NCBI}/esummary.fcgi?db=pubmed&id=${pmids.join(",")}&retmode=json`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`esummary HTTP ${res.status}`);
  const j = await res.json();
  const result = j.result || {};
  return pmids.map((p) => {
    const r = result[p];
    if (!r || r.error) return null;
    return {
      pmid: `PMID:${p}`,
      title: Array.isArray(r.title) ? r.title.join(" ") : r.title,
      journal: r.fulljournalname || r.source || "",
      pubdate: r.pubdate || "",
      first_author: r.sortfirstauthor || "",
    };
  }).filter(Boolean);
}

const files = fs.readdirSync(MODELS).filter((f) => f.endsWith(".json"));
// Patent-number normalization: an agent may cite a patent as "REF:<slug>". If the slug
// contains a patent-number token that UNIQUELY matches an entry in the arm's patent pool
// (blind: blind/sources/patents-pre2011.json), convert evidence_id to PATENT:<pn> — a
// mechanical format fix, not a citation judgment. The pool supplies the pn; T5/format_only
// handling then happens in ground.mjs and score-all.mjs exactly as for direct PATENT: ids.
let patentPool = [];
const poolPath = BLIND ? path.join(ROOT, "blind", "sources", "patents-pre2011.json") : path.join(ROOT, "sources", "patents.json");
try { const pool = JSON.parse(fs.readFileSync(poolPath, "utf8")); patentPool = pool.nodes || pool.patents || []; } catch { /* pool optional */ }
function normalizePatentRef(slug) {
  const m = String(slug).match(/(WO|US|EP|CA|JP|CN)[\d]{4,}/i);
  if (!m) return null;
  const token = m[0].toUpperCase();
  const hits = patentPool.filter((p) => String(p.pn || "").toUpperCase().startsWith(token));
  return hits.length === 1 ? hits[0] : null;
}
const refMap = new Map(); // refSlug -> { expectTitle, expectYear, edges: [{file, edge}] }
const models = new Map(); // file -> parsed model
const dirty = new Set(); // only files whose edges actually change get written back
for (const f of files) {
  const m = JSON.parse(fs.readFileSync(path.join(MODELS, f), "utf8"));
  models.set(f, m);
  for (const e of m.edges || []) {
    if (typeof e.evidence_id === "string" && e.evidence_id.startsWith("REF:")) {
      const slug = e.evidence_id.slice(4);
      if (!refMap.has(slug)) refMap.set(slug, { expectTitle: e.title || "", expectYear: e.year || null, edges: [] });
      if (!refMap.get(slug).expectTitle && e.title) refMap.get(slug).expectTitle = e.title;
      refMap.get(slug).edges.push({ file: f, edge: e });
    }
  }
}

console.log(`APPLY-REFS[${BLIND ? "blind" : "main"}]: ${refMap.size} unique REF slug(s) across ${models.size} model file(s); year cap = ${YEAR_CAP === Infinity ? "none" : YEAR_CAP}`);
const log = [];
let applied = 0, rejected = 0, failed = 0, patents = 0;

// Pass 0: mechanical patent-REF normalization (no network, unique pool match required).
for (const [slug, rec] of refMap) {
  const poolHit = normalizePatentRef(slug);
  if (!poolHit) continue;
  for (const { file, edge } of rec.edges) {
    dirty.add(file);
    edge.__ref_original = edge.evidence_id;
    edge.evidence_id = `PATENT:${poolHit.pn}`;
    edge.note = `REF:${slug} normalized to PATENT:${poolHit.pn} (unique match in ${BLIND ? "blind" : "main"} patent pool, filed ${poolHit.filed}; T5 hypothesis node, never efficacy evidence)`;
    edge.year = poolHit.filed || edge.year;
  }
  patents++;
  log.push({ ref: slug, status: "normalized_patent", pn: poolHit.pn, filed: poolHit.filed });
  console.log(`PAT  REF:${slug} -> PATENT:${poolHit.pn} (pool ${poolHit.filed})`);
}
// Remove normalized patents from the PubMed resolution set.
for (const [slug, rec] of [...refMap]) {
  if (normalizePatentRef(slug)) refMap.delete(slug);
}

for (const [slug, rec] of refMap) {
  const q = titleQuery(rec.expectTitle);
  let candidates = [];
  try {
    const ids = await esearch(`${q}[Title]`);
    await sleep(400);
    candidates = await esummary(ids);
    await sleep(400);
  } catch (e) {
    console.error(`ERR ${slug}: ${e.message}`);
    log.push({ ref: slug, status: "error", error: e.message });
    failed++;
    continue;
  }
  const scored = candidates.map((c) => ({ ...c, score: overlap(rec.expectTitle, c.title) }))
    .sort((a, b) => b.score - a.score || a.pmid.localeCompare(b.pmid));
  const best = scored[0] || null;
  const pubYear = best ? parseInt((best.pubdate || "").slice(0, 4), 10) : NaN;
  const ok = best && best.score >= 0.70 && Number.isFinite(pubYear) && pubYear <= YEAR_CAP;
  if (ok) {
    for (const { file, edge } of rec.edges) {
      dirty.add(file);
      edge.__ref_original = edge.evidence_id;
      edge.evidence_id = best.pmid;
      const yearNote = pubYear !== rec.expectYear ? `; year corrected to match resolved record (${best.pubdate})` : "";
      edge.note = `REF:${slug} resolved to ${best.pmid} (score ${best.score.toFixed(2)}, ${best.pubdate}, ${best.journal})${yearNote}`;
      edge.year = pubYear;
      edge.journal = best.journal || edge.journal;
      edge.authors = edge.authors || best.first_author;
    }
    applied++;
    log.push({ ref: slug, status: "applied", pmid: best.pmid, score: Number(best.score.toFixed(2)), pubdate: best.pubdate, title: best.title });
    console.log(`OK   [${best.score.toFixed(2)}] REF:${slug} -> ${best.pmid} (${best.pubdate}) ${best.title}`);
  } else {
    rejected++;
    const why = !best ? "no candidate" : best.score < 0.70 ? `score ${best.score.toFixed(2)} < 0.70` : `pubdate ${best.pubdate} > year cap`;
    log.push({ ref: slug, status: "not_applied", reason: why, expectTitle: rec.expectTitle, best: best ? { pmid: best.pmid, title: best.title, score: Number(best.score.toFixed(2)), pubdate: best.pubdate } : null });
    console.log(`MISS [${best ? best.score.toFixed(2) : "0.00"}] REF:${slug} -> not applied (${why})`);
  }
}

// Write back ONLY files whose edges changed — untouched files keep their exact bytes
// (freeze-hash discipline: blind output must not be perturbed by a dry run).
for (const f of [...dirty].sort()) {
  const m = models.get(f);
  fs.writeFileSync(path.join(MODELS, f), JSON.stringify(m, null, 2) + "\n");
}

const outDir = BLIND ? path.join(ROOT, "blind", "runs") : path.join(ROOT, "runs");
fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(path.join(outDir, "apply-refs-log.json"), JSON.stringify({ generated: new Date().toISOString(), blind: BLIND, unique_refs: refMap.size + patents, applied, patent_normalized: patents, not_applied: rejected, errors: failed, log }, null, 2));
console.log(`\nAPPLY-REFS: applied ${applied}, patent-normalized ${patents}, not applied ${rejected} (stay UNGROUNDED), errors ${failed}. Log: ${path.join(outDir, "apply-refs-log.json")}`);
