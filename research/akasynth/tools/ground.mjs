#!/usr/bin/env node
// ground.mjs — Pass B deterministic helper. Resolves the evidence ids referenced by
// models/*.json (or blind/models/*.json with --blind), verifies each against
// PubMed E-utilities / Crossref, and merges results into evidence/index.json
// (or blind/evidence/index.json). Zero dependencies; Node >= 20 global fetch.
//
// An edge whose id does not resolve is UNGROUNDED and participates in nothing.
// Verified = "the cited paper exists and its title roughly matches what was claimed".
// It does NOT mean anyone has read the fulltext (see docs/EPISTEMICS.md §9).
//
// Modes:
//   node tools/ground.mjs [--blind]        resolve ids referenced by models
//   node tools/ground.mjs --pmid 123456    resolve one PMID (print only)
//   node tools/ground.mjs --doi 10.x/y/z   resolve one DOI (print only)
//
// --merge (with --pmid/--doi) also writes the resolved record into the index, using the
// same record shape and the same status semantics as the model-driven pass. Needed for
// identifiers cited in the manuscript's prose rather than on a model edge: those are never
// collected by collectIds() and so could otherwise only be added by hand, which this repo
// does not permit. Optional flags:
//   --claimed-by <label>    appended to claimed_by (e.g. "docs/MANUSCRIPT.md#7-E2")
//   --expect-title "<t>"    title-overlap check exactly as the model-driven pass does;
//                           >= 0.55 -> "verified", below -> "title_mismatch" (exit 2).
//                           Omitted -> status "resolved" (identifier resolves; no claimed
//                           title existed to check it against).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BLIND = process.argv.includes("--blind");
const MODELS = BLIND ? path.join(ROOT, "blind", "models") : path.join(ROOT, "models");
const EVID = BLIND ? path.join(ROOT, "blind", "evidence") : path.join(ROOT, "evidence");
const NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils";
const MAILTO = "akasynth@example.org"; // Crossref polite pool

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function readJson(p, dflt) {
  try {
    return JSON.parse(fs.readFileSync(p, "utf8"));
  } catch {
    return dflt;
  }
}

function collectIds(modelsDir) {
  const ids = new Map(); // id -> [{model, claim, title?}]
  if (!fs.existsSync(modelsDir)) return ids;
  for (const f of fs.readdirSync(modelsDir).filter((f) => f.endsWith(".json"))) {
    const m = readJson(path.join(modelsDir, f), null);
    if (!m || !Array.isArray(m.edges)) continue;
    for (const e of m.edges) {
      const id = e.evidence_id || (e.evidence && e.evidence.id);
      if (!id) continue;
      if (!ids.has(id)) ids.set(id, []);
      ids.get(id).push({ model: m.slug || f, claim: e.claim || "", title: e.title || "" });
    }
  }
  return ids;
}

function norm(s) {
  return String(s || "")
    .toLowerCase()
    .replace(/[^a-z0-9 ]+/g, " ")
    .split(/\s+/)
    .filter((t) => t.length > 2);
}
function overlap(expected, actual) {
  const A = new Set(norm(expected));
  const B = new Set(norm(actual));
  if (A.size === 0) return null; // nothing to check
  let hit = 0;
  for (const t of A) if (B.has(t)) hit++;
  return hit / A.size;
}

async function pubmedSummary(pmids) {
  // batch esummary; returns map id -> {title, source, pubdate, authors}
  const out = new Map();
  for (let i = 0; i < pmids.length; i += 50) {
    const batch = pmids.slice(i, i + 50);
    const url = `${NCBI}/esummary.fcgi?db=pubmed&id=${batch.join(",")}&retmode=json`;
    const res = await fetch(url);
    if (!res.ok) throw new Error(`esummary HTTP ${res.status}`);
    const j = await res.json();
    const result = j.result || {};
    for (const pmid of batch) {
      const r = result[pmid];
      if (!r || r.error) { out.set(pmid, null); continue; }
      out.set(pmid, {
        title: Array.isArray(r.title) ? r.title.join(" ") : r.title,
        journal: r.fulljournalname || r.source || "",
        pubdate: r.pubdate || "",
        first_author: (r.sortfirstauthor || "") + "",
        authors: (r.authors || []).map((a) => a.name).slice(0, 6).join(", "),
      });
    }
    await sleep(400); // <=3 req/s without API key
  }
  return out;
}

async function pubmedSearch(term) {
  const url = `${NCBI}/esearch.fcgi?db=pubmed&term=${encodeURIComponent(term)}&retmax=5&retmode=json`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`esearch HTTP ${res.status}`);
  const j = await res.json();
  return (j.esearchresult && j.esearchresult.idlist) || [];
  // caller sleeps
}

async function crossref(doi) {
  const url = `https://api.crossref.org/works/${encodeURIComponent(doi)}?mailto=${MAILTO}`;
  const res = await fetch(url);
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`crossref HTTP ${res.status}`);
  const j = await res.json();
  const m = (j.message && j.message) || {};
  return {
    title: Array.isArray(m.title) ? m.title[0] : m.title,
    journal: (m["container-title"] || [])[0] || "",
    year: (m.issued && m.issued["date-parts"] && m.issued["date-parts"][0] && m.issued["date-parts"][0][0]) || null,
    first_author: m.author && m.author[0] ? `${m.author[0].family}, ${m.author[0].given}` : "",
  };
}

async function main() {
  const singlePmid = (() => { const i = process.argv.indexOf("--pmid"); return i > -1 ? process.argv[i + 1] : null; })();
  const singleDoi = (() => { const i = process.argv.indexOf("--doi"); return i > -1 ? process.argv[i + 1] : null; })();
  const MERGE = process.argv.includes("--merge");
  const claimedBy = (() => { const i = process.argv.indexOf("--claimed-by"); return i > -1 ? process.argv[i + 1] : null; })();
  const expectTitle = (() => { const i = process.argv.indexOf("--expect-title"); return i > -1 ? process.argv[i + 1] : null; })();

  fs.mkdirSync(EVID, { recursive: true });
  const indexPath = path.join(EVID, "index.json");
  const index = readJson(indexPath, {});

  const save = () => fs.writeFileSync(indexPath, JSON.stringify(index, null, 2));

  if (singlePmid || singleDoi) {
    let id, rec;
    if (singlePmid) {
      id = `PMID:${singlePmid}`;
      const s = await pubmedSummary([singlePmid]);
      const r = s.get(singlePmid);
      console.log(JSON.stringify(r, null, 2));
      if (r) rec = { title: r.title, journal: r.journal, pubdate: r.pubdate, authors: r.authors, first_author: r.first_author };
    } else {
      id = `DOI:${singleDoi}`;
      const r = await crossref(singleDoi);
      console.log(JSON.stringify(r, null, 2));
      if (r) rec = { title: r.title, journal: r.journal, year: r.year, first_author: r.first_author };
    }
    if (!MERGE) return;
    if (!rec) { console.error(`MERGE refused: ${id} did not resolve`); process.exit(2); }
    const ov = expectTitle ? overlap(expectTitle, rec.title || "") : null;
    const status = ov === null ? "resolved" : ov >= 0.55 ? "verified" : "title_mismatch";
    const prev = index[id] || {};
    index[id] = {
      ...prev,
      id,
      status,
      overlap: ov === null ? undefined : Number(ov.toFixed(2)),
      ...rec,
      claimed_by: (prev.claimed_by || []).concat(claimedBy ? [claimedBy] : []).filter((v, i, a) => a.indexOf(v) === i),
      checked: new Date().toISOString(),
    };
    save();
    console.log(`MERGED ${id} status=${status} -> ${path.relative(ROOT, indexPath)}`);
    if (status === "title_mismatch") process.exit(2);
    return;
  }

  const ids = collectIds(MODELS);
  const pmids = [...ids.keys()].filter((id) => /^PMID:\d+$/.test(id)).map((id) => id.slice(5));
  const dois = [...ids.keys()].filter((id) => /^DOI:/.test(id)).map((id) => id.slice(4));
  const stats = { resolved: 0, not_found: 0, title_mismatch: 0, format_only: 0, errors: 0 };

  // PMID resolution (batched)
  if (pmids.length) {
    const summaries = await pubmedSummary(pmids);
    for (const pmid of pmids) {
      const id = `PMID:${pmid}`;
      const s = summaries.get(pmid);
      const refs = ids.get(id);
      const prev = index[id] || {};
      const expected = refs.map((r) => r.title).find(Boolean) || "";
      if (!s) {
        stats.not_found++;
        index[id] = { ...prev, id, status: "not_found", checked: new Date().toISOString() };
        continue;
      }
      const ov = expected ? overlap(expected, s.title || "") : null;
      const status = ov === null ? "resolved" : ov >= 0.55 ? "verified" : "title_mismatch";
      if (status === "title_mismatch") stats.title_mismatch++; else stats.resolved++;
      index[id] = {
        ...prev,
        id,
        status,
        overlap: ov === null ? undefined : Number(ov.toFixed(2)),
        title: s.title,
        journal: s.journal,
        pubdate: s.pubdate,
        authors: s.authors,
        claimed_by: (prev.claimed_by || []).concat(refs.map((r) => r.model)).filter((v, i, a) => a.indexOf(v) === i),
        checked: new Date().toISOString(),
      };
    }
  }

  // DOI resolution via Crossref
  for (const doi of dois) {
    const id = `DOI:${doi}`;
    const refs = ids.get(id);
    const prev = index[id] || {};
    const expected = refs.map((r) => r.title).find(Boolean) || "";
    try {
      const s = await crossref(doi);
      await sleep(300);
      if (!s) {
        stats.not_found++;
        index[id] = { ...prev, id, status: "not_found", checked: new Date().toISOString() };
        continue;
      }
      const ov = expected ? overlap(expected, s.title || "") : null;
      const status = ov === null ? "resolved" : ov >= 0.55 ? "verified" : "title_mismatch";
      if (status === "title_mismatch") stats.title_mismatch++; else stats.resolved++;
      index[id] = {
        ...prev,
        id,
        status,
        overlap: ov === null ? undefined : Number(ov.toFixed(2)),
        title: s.title,
        journal: s.journal,
        year: s.year,
        first_author: s.first_author,
        claimed_by: (prev.claimed_by || []).concat(refs.map((r) => r.model)).filter((v, i, a) => a.indexOf(v) === i),
        checked: new Date().toISOString(),
      };
    } catch (e) {
      stats.errors++;
      console.error(`ERR ${id}: ${e.message}`);
    }
  }

  // Patent / ADXS / file ids: resolvable by format, tier T5, never network-checked
  for (const id of ids.keys()) {
    if (index[id]) continue;
    if (/^PATENT:[A-Z]{2}[0-9A-Za-z]+$/.test(id) || /^ADXS:/.test(id) || /^WU2023:$/.test(id)) {
      stats.format_only++;
      index[id] = { id, status: "format_only", tier: "T5", note: "resolvable by format; T5 hypothesis-node material, never efficacy evidence" };
    }
  }

  save();
  console.log(`GROUND[${BLIND ? "blind" : "main"}]: ${JSON.stringify(stats)} -> ${path.relative(ROOT, indexPath)}`);
  if (stats.title_mismatch > 0 || stats.errors > 0) process.exit(2);
}
main().catch((e) => { console.error("FATAL", e); process.exit(1); });
