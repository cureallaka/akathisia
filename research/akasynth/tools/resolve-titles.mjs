#!/usr/bin/env node
// resolve-titles.mjs — deterministic bibliographic resolution (Pass B helper).
// Input: a JSON file containing an array of { query, expect_title?, expect_year? }.
// For each entry: PubMed esearch (title-fielded) -> esummary of up to 5 candidates ->
// best candidate by title-token overlap. Writes a JSON report next to the input
// (<input>.resolved.json) and prints it. No LLM involved; results are candidates for
// a human/agent to accept, never auto-cited into evidence/.
import fs from "node:fs";
import path from "node:path";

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
  const url = `${NCBI}/esearch.fcgi?db=pubmed&term=${encodeURIComponent(term)}&retmax=5&retmode=json`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`esearch HTTP ${res.status}`);
  const j = await res.json();
  return (j.esearchresult && j.esearchresult.idlist) || [];
}
async function esummary(pmids) {
  if (!pmids.length) return new Map();
  const url = `${NCBI}/esummary.fcgi?db=pubmed&id=${pmids.join(",")}&retmode=json`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`esummary HTTP ${res.status}`);
  const j = await res.json();
  const out = new Map();
  const result = j.result || {};
  for (const p of pmids) {
    const r = result[p];
    if (!r || r.error) continue;
    out.set(p, {
      title: Array.isArray(r.title) ? r.title.join(" ") : r.title,
      journal: r.fulljournalname || r.source || "",
      pubdate: r.pubdate || "",
      first_author: r.sortfirstauthor || "",
      pubtype: r.pubtype || [],
    });
  }
  return out;
}

async function main() {
  const inPath = process.argv[2];
  if (!inPath || !fs.existsSync(inPath)) {
    console.error("usage: node tools/resolve-titles.mjs <refs.json>  (array of {query, expect_title?, expect_year?})");
    process.exit(1);
  }
  const refs = JSON.parse(fs.readFileSync(inPath, "utf8"));
  const results = [];
  for (const r of refs) {
    // if the query already carries field tags (e.g. "word[Title] AND smith[Author]"),
    // use it verbatim; otherwise constrain the whole query to the title field.
    const q = /\[\w+\]/.test(r.query) ? r.query : `${r.query}[Title]`;
    let candidates = [];
    try {
      const ids = await esearch(q);
      await sleep(400);
      const sums = await esummary(ids);
      await sleep(400);
      candidates = [...sums.entries()].map(([pmid, s]) => {
        const ov = overlap(r.expect_title || r.query, s.title);
        const year = parseInt((s.pubdate || "").slice(0, 4), 10) || null;
        const yearBonus = r.expect_year && year === r.expect_year ? 0.15 : 0;
        return { pmid: `PMID:${pmid}`, title: s.title, journal: s.journal, pubdate: s.pubdate, first_author: s.first_author, score: Number((ov + yearBonus).toFixed(2)) };
      }).sort((a, b) => b.score - a.score);
    } catch (e) {
      candidates = [{ error: e.message }];
    }
    results.push({ query: r.query, expect_title: r.expect_title || null, expect_year: r.expect_year || null, best: candidates[0] || null, candidates });
    console.log(`${candidates[0] && candidates[0].pmid ? "OK " : "MISS"} [${(candidates[0] && candidates[0].score) || 0}] ${r.query} -> ${candidates[0] ? `${candidates[0].pmid} ${candidates[0].title}` : "(none)"}`);
  }
  const outPath = inPath.replace(/\.json$/i, "") + ".resolved.json";
  fs.writeFileSync(outPath, JSON.stringify(results, null, 2));
  console.log(`\nwrote ${outPath} (${results.filter((r) => r.best && r.best.pmid).length}/${results.length} resolved)`);
}
main().catch((e) => { console.error("FATAL", e); process.exit(1); });
