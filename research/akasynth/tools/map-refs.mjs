#!/usr/bin/env node
// map-refs.mjs — deterministic REF->PMID mapper for model edges.
// Reads models/*.json (or blind/models/*.json with --blind), finds edges whose
// evidence_id starts with "REF:", resolves each via PubMed esearch/esummary using the
// edge's title/authors/year, and rewrites the edge's evidence_id to PMID:... when the
// title overlap is convincing. Unresolved REFs are left untouched (they score as
// UNGROUNDED). No LLM involved.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BLIND = process.argv.includes("--blind");
const MODELS = BLIND ? path.join(ROOT, "blind", "models") : path.join(ROOT, "models");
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
async function esearch(term) {
  const res = await fetch(`${NCBI}/esearch.fcgi?db=pubmed&term=${encodeURIComponent(term)}&retmax=8&retmode=json`);
  if (!res.ok) throw new Error(`esearch HTTP ${res.status}`);
  const j = await res.json();
  return (j.esearchresult && j.esearchresult.idlist) || [];
}
async function esummary(pmids) {
  if (!pmids.length) return new Map();
  const res = await fetch(`${NCBI}/esummary.fcgi?db=pubmed&id=${pmids.join(",")}&retmode=json`);
  if (!res.ok) throw new Error(`esummary HTTP ${res.status}`);
  const j = await res.json();
  const out = new Map();
  for (const p of pmids) {
    const r = (j.result || {})[p];
    if (!r || r.error) continue;
    out.set(p, {
      title: Array.isArray(r.title) ? r.title.join(" ") : r.title,
      pubdate: r.pubdate || "",
      first_author: r.sortfirstauthor || "",
      journal: r.fulljournalname || r.source || "",
    });
  }
  return out;
}

async function main() {
  const files = fs.readdirSync(MODELS).filter((f) => f.endsWith(".json"));
  let mapped = 0, unresolved = 0;
  for (const f of files) {
    const p = path.join(MODELS, f);
    const m = JSON.parse(fs.readFileSync(p, "utf8"));
    let changed = false;
    for (const e of m.edges || []) {
      if (!/^REF:/.test(e.evidence_id || "")) continue;
      const ref = e.evidence_id.slice(4);
      if (e.__mapping_failed) { unresolved++; continue; }
      // build query: distinctive title words, optionally author/year constrained
      const tWords = norm(e.title || ref).slice(0, 8).join(" ");
      const author = String(e.authors || "").split(/[\s,]+/)[0] || "";
      let query = `${tWords}[Title]`;
      if (author) query += ` AND ${author}[Author]`;
      if (e.year) query += ` AND ${e.year}[DP]`;
      try {
        const ids = await esearch(query);
        await sleep(400);
        // retry once without the year constraint (citation years are sometimes off by one)
        let sums = await esummary(ids);
        await sleep(400);
        if (!sums.size && e.year) {
          const ids2 = await esearch(`${tWords}[Title]${author ? ` AND ${author}[Author]` : ""}`);
          await sleep(400);
          sums = await esummary(ids2);
          await sleep(400);
        }
        let best = null, bestScore = 0;
        for (const [pmid, s] of sums) {
          const ov = overlap(e.title || ref, s.title);
          const year = parseInt((s.pubdate || "").slice(0, 4), 10) || null;
          let score = ov;
          if (e.year && year === e.year) score += 0.15;
          if (score > bestScore) { bestScore = score; best = { pmid, s, year }; }
        }
        if (best && bestScore >= 0.55) {
          e.__ref_original = ref;
          e.evidence_id = `PMID:${best.pmid}`;
          e.note = `${e.note ? e.note + " | " : ""}REF:${ref} resolved to PMID:${best.pmid} (score ${bestScore.toFixed(2)}, ${best.year || "?"}, ${best.s.journal})`;
          mapped++;
          changed = true;
        } else {
          e.__mapping_failed = true;
          e.note = `${e.note ? e.note + " | " : ""}REF:${ref} UNRESOLVED (best score ${bestScore.toFixed(2)})`;
          unresolved++;
          changed = true;
        }
      } catch (err) {
        console.error(`ERR ${f} ${ref}: ${err.message}`);
        unresolved++;
      }
    }
    if (changed) fs.writeFileSync(p, JSON.stringify(m, null, 2));
  }
  console.log(`MAP-REFS[${BLIND ? "blind" : "main"}]: mapped=${mapped} unresolved=${unresolved}`);
}
main().catch((e) => { console.error("FATAL", e); process.exit(1); });
