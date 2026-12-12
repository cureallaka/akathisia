// REFERENCE ONLY (issuing session, 2026-10-02): the checker that verified the OE consultation citations.
// Adapt its search strategy into tools/ground.mjs. Raise every sleep to >= 1100 ms, cache by sha256(URL),
// and send every final PMID through swarm/lib/resolve.mjs resolveId(). Do not run this file as is.
// Verify {author, year, journal, title} references against PubMed by title.
// usage: node verify-refs.mjs refs.json > audit.json
// status: verified (title match >= .85, year within 1) | close (title .6-.85 or year off) | not_found
import fs from "node:fs";
const EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/";
const sleep = ms => new Promise(r => setTimeout(r, ms));
const strip = s => (s || "").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
const words = s => strip(s).toLowerCase().normalize("NFKD").replace(/[^a-z0-9 ]+/g, " ").split(" ").filter(w => w.length > 2);
const STOP = new Set(["the", "and", "for", "with", "from", "into", "its", "are", "was", "were", "this", "that", "their", "between", "after", "during"]);

function sim(a, b) {
  const A = new Set(words(a).filter(w => !STOP.has(w))), B = new Set(words(b).filter(w => !STOP.has(w)));
  if (!A.size || !B.size) return 0;
  let n = 0; for (const w of A) if (B.has(w)) n++;
  return n / Math.max(A.size, B.size);
}

async function get(url) {
  for (let i = 0; i < 4; i++) {
    try { const r = await fetch(url); if (r.status === 429) { await sleep(1500 * (i + 1)); continue; } if (r.ok) return await r.text(); }
    catch { }
    await sleep(800 * (i + 1));
  }
  return null;
}

async function search(term, max = 5) {
  const x = await get(`${EU}esearch.fcgi?db=pubmed&retmax=${max}&term=${encodeURIComponent(term)}`);
  await sleep(380);
  return x ? [...x.matchAll(/<Id>(\d+)<\/Id>/g)].map(m => m[1]) : [];
}

async function fetchMeta(ids) {
  if (!ids.length) return [];
  const x = await get(`${EU}efetch.fcgi?db=pubmed&retmode=xml&id=${ids.join(",")}`);
  await sleep(380);
  if (!x) return [];
  return x.split("<PubmedArticle>").slice(1).map(a => ({
    pmid: (a.match(/<PMID[^>]*>(\d+)<\/PMID>/) || [])[1],
    title: strip((a.match(/<ArticleTitle>([\s\S]*?)<\/ArticleTitle>/) || [])[1]),
    journal: strip((a.match(/<ISOAbbreviation>([\s\S]*?)<\/ISOAbbreviation>/) || [])[1]),
    year: +((a.match(/<PubDate>[\s\S]*?<Year>(\d{4})<\/Year>/) || a.match(/<MedlineDate>(\d{4})/) || [])[1] || 0),
    first: strip((a.match(/<LastName>([\s\S]*?)<\/LastName>/) || [])[1]),
  }));
}

const refs = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const out = [];
for (const r of refs) {
  const tw = words(r.title).filter(w => !STOP.has(w)).slice(0, 8);
  const cands = new Set();
  for (const term of [
    tw.map(w => w + "[ti]").join(" AND "),
    `${r.author}[au] AND ${r.year}[dp] AND ` + tw.slice(0, 4).map(w => w + "[ti]").join(" AND "),
    `${r.author}[au] AND ` + tw.slice(0, 3).map(w => w + "[ti]").join(" AND "),
  ]) {
    for (const id of await search(term)) cands.add(id);
    if (cands.size >= 3) break;
  }
  // fallback for typos in either title: every paper by that first author in that year
  for (const id of await search(`${r.author}[au] AND ${r.year - 1}:${r.year + 1}[dp]`, 25)) cands.add(id);
  const metas = await fetchMeta([...cands].slice(0, 30));
  let best = null;
  for (const m of metas) {
    const s = sim(r.title, m.title);
    if (!best || s > best.sim) best = { ...m, sim: +s.toFixed(2) };
  }
  let status = "not_found";
  if (best && best.sim >= 0.85 && Math.abs(best.year - r.year) <= 1) status = "verified";
  else {
    // Crossref fallback: catches PubMed records with typos/garbled authors, and non-PubMed journals
    const j = await get(`https://api.crossref.org/works?rows=3&query.bibliographic=${encodeURIComponent(`${r.title} ${r.author} ${r.year}`)}`);
    try {
      for (const it of JSON.parse(j).message.items) {
        const t = (it.title || [""])[0], y = ((it.issued || {})["date-parts"] || [[0]])[0][0];
        const s2 = sim(r.title, t);
        if (s2 >= 0.85 && Math.abs(y - r.year) <= 1 && (!best || s2 >= best.sim)) { best = { doi: it.DOI, title: t, journal: (it["container-title"] || [""])[0], year: y, sim: +s2.toFixed(2), via: "crossref" }; status = "verified"; break; }
      }
    } catch { }
    if (status !== "verified" && best && best.sim >= 0.6) status = "close";
  }
  out.push({ ...r, status, match: best });
  process.stderr.write(`${status.padEnd(9)} ${r.author} ${r.year} — ${r.title.slice(0, 70)}\n`);
}
console.log(JSON.stringify(out, null, 2));
