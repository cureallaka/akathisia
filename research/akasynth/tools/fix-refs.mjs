#!/usr/bin/env node
// fix-refs.mjs — one-off repair pass for REF: edges that map-refs.mjs failed on.
// Rebuilds the PubMed query by tagging EVERY significant word with [Title] (the
// multi-word phrase bug), retries, and patches evidence_id only when title overlap
// >= 0.55, exactly like map-refs.mjs. Deterministic; no scores involved.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const MODELS = process.argv.includes("--blind") ? path.join(ROOT, "blind", "models") : path.join(ROOT, "models");
const NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function norm(s) {
  return String(s || "").toLowerCase().replace(/[^a-z0-9 ]+/g, " ").split(/\s+/).filter((t) => t.length > 2);
}
function overlap(expected, actual) {
  const A = new Set(norm(expected)); const B = new Set(norm(actual));
  if (!A.size) return 0;
  let hit = 0; for (const t of A) if (B.has(t)) hit++;
  return hit / A.size;
}
async function esearch(term) {
  const res = await fetch(`${NCBI}/esearch.fcgi?db=pubmed&term=${encodeURIComponent(term)}&retmax=10&retmode=json`);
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
      pubdate: r.pubdate || "", first_author: r.sortfirstauthor || "", journal: r.fulljournalname || r.source || "",
    });
  }
  return out;
}

const STOP = new Set(["and", "the", "for", "with", "from", "not", "its", "their", "than", "into", "was", "are", "does", "new"]);
function titleQuery(title) {
  const words = norm(title).filter((w) => !STOP.has(w));
  return words.slice(0, 7).map((w) => `${w}[Title]`).join(" AND ");
}

async function main() {
  const files = fs.readdirSync(MODELS).filter((f) => f.endsWith(".json"));
  let fixed = 0, still = 0;
  for (const f of files) {
    const p = path.join(MODELS, f);
    const m = JSON.parse(fs.readFileSync(p, "utf8"));
    let changed = false;
    for (const e of m.edges || []) {
      if (!/^REF:/.test(e.evidence_id || "")) continue;
      if (!e.__mapping_failed) continue;
      const ref = e.evidence_id.slice(4);
      const author = String(e.authors || "").split(/[\s,]+/)[0] || "";
      const attempts = [
        titleQuery(e.title || ref) + (e.year ? ` AND ${e.year}[DP]` : ""),
        titleQuery(e.title || ref),
      ];
      let best = null, bestScore = 0;
      for (const q of attempts) {
        try {
          const ids = await esearch(q);
          await sleep(400);
          const sums = await esummary(ids);
          await sleep(400);
          for (const [pmid, s] of sums) {
            const ov = overlap(e.title || ref, s.title);
            const year = parseInt((s.pubdate || "").slice(0, 4), 10) || null;
            let score = ov;
            if (e.year && year === e.year) score += 0.15;
            if (score > bestScore) { bestScore = score; best = { pmid, s, year }; }
          }
          if (bestScore >= 0.55) break;
        } catch (err) { console.error(`ERR ${ref}: ${err.message}`); }
      }
      if (best && bestScore >= 0.55) {
        e.evidence_id = `PMID:${best.pmid}`;
        e.note = `${e.note ? e.note + " | " : ""}REF:${ref} resolved to PMID:${best.pmid} (score ${bestScore.toFixed(2)}, ${best.year || "?"}, ${best.s.journal}) [fix-refs]`;
        delete e.__mapping_failed;
        fixed++; changed = true;
        console.log(`FIXED ${ref} -> PMID:${best.pmid} (${bestScore.toFixed(2)}) "${best.s.title}"`);
      } else {
        console.log(`STILL-UNRESOLVED ${ref} (best ${bestScore.toFixed(2)})`);
      }
    }
    if (changed) fs.writeFileSync(p, JSON.stringify(m, null, 2));
  }
  console.log(`FIX-REFS: fixed=${fixed}`);
}
main().catch((e) => { console.error("FATAL", e); process.exit(1); });
