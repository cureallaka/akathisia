#!/usr/bin/env node
// pilot_citations.mjs — handoff T3 (2026-09-23): resolve every citation string
// in the pilot's claims (runs/2026-09-20_pilot/claims/*.json) against NCBI
// E-utilities / Crossref. REUSES the engine's resolution logic — imports
// euThrottled / norm / queryFrom from engine/tools/citation_pass.mjs (adapt
// input, do not re-implement) — and adds a strict parser for the pilot's
// citation shape ("Author et al., YEAR, Journal[ref]"). Rate limits per the
// 2026-09-23 COMMON RULES #4 (E-utilities >= 2.5 s; Crossref >= 1 s), cache
// every response under the gitignored scratch path so a re-run costs zero.
//
//   node engine/tools/pilot_citations.mjs            # resolve (cache-aware)
//   node engine/tools/pilot_citations.mjs --offline  # summarize from cache only
//
// Egress (AGENTS.md rule 3 + COMMON RULES #4): queries carry author/year/journal
// tokens ONLY — citation strings as they appeared in OE answers, no corpus text.
// `tool=akathisia-research-program` is sent to E-utilities; no email, no key.
// Zero OE asks; zero OpenRouter.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { euThrottled, queryFrom, norm } from "./citation_pass.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");
const PILOT = path.join(WING, "runs", "2026-09-20_pilot");
const CACHE = path.join(WING, "runs", "_handoff-scratch", "citation-cache");
const OUT = path.join(PILOT, "citations.resolved.json");
const CROSSREF = "https://api.crossref.org/works";
let lastCrossref = 0;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// ---- the pilot's citation-shape parser --------------------------------------
// Examples: "Adhikary et al., 2022, J Neurosci[179]",
//           "Balachandar 2026 Mov Disord[28]",
//           "Szota & Scheel-Krüger, 2020, Behav Pharmacol[44]",
//           "American Psychiatric Association, DSM-5-TR, 2022[4][33]",
//           "supported indirectly by Demireva et al., 2020, Mol Psychiatry[58] and Clemens et al., 2006, Neurology[39]"
export function parseCitation(raw) {
  const text = String(raw || "").trim();
  const refs = [...text.matchAll(/\[(\d+)\]/g)].map((m) => m[1]);
  // split compound strings on " and " ONLY where a new citation begins
  // (Author-token, YEAR) — never inside "Prog Neuropsychopharmacol Biol Psychiatry"
  const parts = text
    .replace(/\[\d+\]/g, "")
    .split(/ and (?=[A-Z][a-zA-ZÀ-ÿ'’-]+(?:\s+et al\.?)?(?:\s*&\s*[A-Z][a-zA-ZÀ-ÿ'’-]+(?:\s+et al\.?)?)?\s*,?\s*\(?(?:19|20)\d{2}|\d{4}\s+[A-Z])/)
    .map((s) => s.replace(/^supported indirectly by\s+/i, "").replace(/^supported by\s+/i, "").trim())
    .filter(Boolean);
  return parts.map((part) => {
    const year = (part.match(/\b(19|20)\d{2}\b/) || [])[0] || null;
    let firstAuthor = null, etAl = false, journal = null, parseable = false;
    if (year) {
      const before = part.slice(0, part.indexOf(year)).trim().replace(/[,\s]+$/, "");
      const after = part.slice(part.indexOf(year) + year.length).replace(/^[,\s]+/, "").trim();
      const authors = before.split(/\s*&\s*|\s+and\s+/i).map((s) => s.trim()).filter(Boolean);
      if (authors.length) {
        firstAuthor = authors[0].replace(/\s+et al\.?$/i, "").trim();
        etAl = /\bet al\b/i.test(before);
        parseable = true;
      }
      const jm = after.match(/^,?\s*([A-Z][A-Za-zÀ-ÿ0-9 &'’\-–]*[a-zÀ-ÿ])/);
      journal = jm ? jm[1].trim().replace(/[,\.]+$/, "") : null;
    }
    return { text: part, year, first_author: firstAuthor, et_al: etAl, journal, refs, parseable };
  });
}

// ---- resolution (existence only) --------------------------------------------
function cachePath(kind, key) {
  const h = Buffer.from(key, "utf8").toString("base64url").slice(0, 80);
  return path.join(CACHE, kind + "-" + h + ".json");
}
function readCache(kind, key) {
  try { return JSON.parse(fs.readFileSync(cachePath(kind, key), "utf8")); } catch { return null; }
}
function writeCache(kind, key, obj) {
  fs.mkdirSync(CACHE, { recursive: true });
  fs.writeFileSync(cachePath(kind, key), JSON.stringify(obj, null, 1) + "\n");
}

async function crossrefThrottled(url) {
  const wait = lastCrossref + 1000 - Date.now();
  if (wait > 0) await sleep(wait);
  lastCrossref = Date.now();
  let res;
  try { res = await fetch(url, { headers: { "User-Agent": "akagen-citation-existence/1.0 (research tooling)" } }); } // no email per COMMON RULES #4
  catch (e) { throw new Error("Crossref fetch failed: " + e.message); }
  if (res.status === 429 || res.status >= 500) {
    await sleep(3000);
    lastCrossref = Date.now();
    res = await fetch(url, { headers: { "User-Agent": "akagen-citation-existence/1.0 (research tooling)" } });
  }
  if (!res.ok) throw new Error("Crossref HTTP " + res.status);
  return res;
}

async function resolveOne(part) {
  if (!part.parseable) return { resolved: "unparseable" };
  const y = Number(part.year);
  // PubMed first: author + year (+ journal token when present)
  const terms = [];
  const au = part.first_author.replace(/[^A-Za-zÀ-ÿ'’-].*$/, "").trim();
  if (au) terms.push(au + "[Author]");
  if (y) terms.push(String(y) + "[DP]");
  const q = queryFrom(part.text);
  const pmKey = "pm:" + terms.join("|") + "|" + q;
  let pm = readCache("eutils", pmKey);
  if (!pm) {
    const url = `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=${encodeURIComponent(terms.join(" AND "))}&retmode=json&retmax=5&tool=akathisia-research-program`;
    const res = await euThrottled(url);
    const j = await res.json();
    pm = { ids: j?.esearchresult?.idlist || [], count: Number(j?.esearchresult?.count ?? 0) };
    writeCache("eutils", pmKey, pm);
  }
  if (pm.ids && pm.ids.length) {
    return { resolved: "yes", source: "pubmed", pmids: pm.ids.slice(0, 3), pmcount: pm.count };
  }
  // Crossref fallback: author + year (+ journal words), bibliographic query
  const crKey = "cr:" + part.text.slice(0, 120);
  let cr = readCache("crossref", crKey);
  if (!cr) {
    const crQ = [part.first_author, part.year, part.journal].filter(Boolean).join(" ");
    const url = `${CROSSREF}?query.bibliographic=${encodeURIComponent(crQ)}&rows=3&select=DOI,title,issued,author,container-title`;
    const res = await crossrefThrottled(url);
    const j = await res.json();
    const items = j?.message?.items || [];
    // accept only an item whose year matches exactly
    const hit = items.find((it) => {
      const iy = it?.issued?.["date-parts"]?.[0]?.[0];
      return iy === y;
    });
    cr = hit
      ? { doi: hit.DOI, title: (hit.title || [])[0] || null, year: hit?.issued?.["date-parts"]?.[0]?.[0], container: (hit["container-title"] || [])[0] || null }
      : { miss: true };
    writeCache("crossref", crKey, cr);
  }
  if (cr && !cr.miss) {
    return { resolved: "yes", source: "crossref", doi: cr.doi, matched_title: cr.title, year: cr.year, container: cr.container };
  }
  return { resolved: "no", source: "pubmed+crossref", pmcount: pm.count ?? null };
}

// ---- main --------------------------------------------------------------------
// ---- verification stage (T3, 2026-09-23): strict vs weak --------------------
// A PubMed esearch hit on author+year alone can match tens of thousands of
// records (measured: "Yu et al., 2026, Sci Rep" -> 40531 hits), so the raw
// hit list does NOT establish that the CITED paper exists. This stage fetches
// real records for the candidate PMIDs (batched ESummary) and grades a part
// STRICT only when a candidate record's year matches AND its journal
// token-overlaps the citation's stated journal (abbreviations folded).
export function journalTokensOverlap(a, b) {
  const toks = (s) => String(s || "").toLowerCase().replace(/[^a-z]+/g, " ").split(" ").filter((w) => w.length >= 4);
  const A = toks(a), B = toks(b);
  if (!A.length || !B.length) return false;
  for (const x of A) for (const y of B) {
    if (x === y) return true;
    if (x.length >= 4 && y.length >= 4 && (x.startsWith(y) || y.startsWith(x))) return true;
  }
  return false;
}
export function gradePart(part, records) {
  // records: [{pmid, pubdate, source, title}] for the part's candidate pmids
  if (part.resolved !== "yes") return part;
  if (part.source === "crossref") {
    const strict = part.year != null && journalTokensOverlap(part.container, part.journal);
    return { ...part, strength: strict ? "strict" : "weak" };
  }
  const cited = part.journal || "";
  const hit = (records || []).find((r) =>
    (String(r.pubdate || "").includes(String(part.year)) || String(r.epubdate || "").includes(String(part.year)))
    && journalTokensOverlap(r.source, cited));
  if (hit) return { ...part, strength: "strict", matched_pmid: hit.pmid, matched_title: hit.title, matched_journal: hit.source };
  return { ...part, strength: "weak" };
}

async function verifyStage(results) {
  const need = new Map(); // pmid -> null
  for (const s of results) for (const p of s.parts) {
    if (p.resolved === "yes" && p.source === "pubmed") for (const id of p.pmids || []) need.set(String(id), null);
  }
  const ids = [...need.keys()];
  const records = new Map();
  for (let i = 0; i < ids.length; i += 100) {
    const chunk = ids.slice(i, i + 100);
    const key = "esummary:" + chunk.join(",");
    let doc = readCache("eutils", key);
    if (!doc) {
      const url = `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id=${chunk.join(",")}&retmode=json&tool=akathisia-research-program`;
      const res = await euThrottled(url);
      doc = await res.json();
      writeCache("eutils", key, doc);
    }
    for (const id of chunk) {
      const r = doc?.result?.[id];
      if (r) records.set(id, { pmid: id, pubdate: r.pubdate || "", epubdate: r.epubdate || "", source: r.source || "", title: (r.title || "").slice(0, 200) });
    }
  }
  for (const s of results) for (const p of s.parts) {
    if (p.resolved === "yes" && p.source === "pubmed") {
      const recs = (p.pmids || []).map((id) => records.get(String(id))).filter(Boolean);
      Object.assign(p, gradePart(p, recs));
    } else if (p.resolved === "yes") {
      Object.assign(p, gradePart(p, null));
    }
  }
  return records.size;
}

async function main() {
  const offline = process.argv.includes("--offline");
  const claimsDir = path.join(PILOT, "claims");
  const files = fs.readdirSync(claimsDir).filter((f) => f.endsWith(".json")).sort();
  // one pass over the files: labels, salvaged flags, rollup rows
  const labelToFile = {};
  const fileSalvaged = {};
  const byClaimFile = {}; // per claim file: totals over its strings
  for (const f of files) {
    const j = JSON.parse(fs.readFileSync(path.join(claimsDir, f), "utf8"));
    labelToFile[j.label] = f;
    fileSalvaged[f] = (j.finish_reason != null && j.finish_reason !== "stop") || j.salvaged_from_reasoning === true;
    byClaimFile[f] = { label: j.label, salvaged_run: fileSalvaged[f], strings: 0, strict: 0, weak: 0, unresolved: 0, unparseable: 0 };
  }
  const strings = new Map(); // norm key -> {text, sources:Set, salvaged}
  for (const f of files) {
    const j = JSON.parse(fs.readFileSync(path.join(claimsDir, f), "utf8"));
    for (const c of j.claims) {
      for (const ev of c.key_evidence || []) {
        const t = String(ev || "").trim();
        if (!t) continue;
        const key = t.toLowerCase().replace(/\s+/g, " ").slice(0, 200);
        if (!strings.has(key)) strings.set(key, { text: t.slice(0, 300), sources: new Set(), salvaged_run: fileSalvaged[f] });
        strings.get(key).sources.add(j.label);
      }
    }
  }
  console.error(`[cite] ${strings.size} unique citation strings across ${files.length} claim files`);
  const results = [];
  let done = 0;
  for (const [key, rec] of strings) {
    const parts = parseCitation(rec.text);
    const isMarker = /^inference\b/i.test(rec.text);
    const per = [];
    if (isMarker) {
      per.push({ resolved: "unparseable", note: "inference marker, not a citation" });
    } else {
      // merge the PARSE context (year/journal/first_author) into the resolution
      // record — gradePart needs the cited tokens alongside the resolved hit
      for (const p of parts) per.push(offline ? { resolved: "unchecked" } : Object.assign({}, p, await resolveOne(p)));
    }
    results.push({ text: rec.text, sources: [...rec.sources].sort(), salvaged_run: rec.salvaged_run, class: null, parts: per });
    done++;
    if (done % 25 === 0) console.error(`[cite] ${done}/${strings.size} resolved`);
  }
  // verification stage: fetch real records for the candidate PMIDs (batched,
  // cached) and grade strict vs weak before any class is assigned
  if (!offline) {
    console.error("[cite] verification stage (esummary on candidate pmids)…");
    const nRecs = await verifyStage(results);
    console.error(`[cite] esummary records fetched: ${nRecs}`);
  }
  for (const s of results) {
    const per = s.parts;
    const strict_any = per.some((x) => x.strength === "strict");
    const resolved_any = per.some((x) => x.resolved === "yes");
    s.class = !resolved_any && per.some((x) => x.resolved === "unparseable")
      ? "unparseable"
      : strict_any ? "strict" : resolved_any ? "weak" : s.parts.some((x) => x.resolved === "unchecked") ? "unchecked" : "unresolved";
    // a string shared by several claim files counts once per such file
    const fileSet = [...new Set(s.sources.map((x) => labelToFile[x] || x))];
    for (const fname of fileSet) {
      const row = byClaimFile[fname];
      if (!row) continue;
      row.strings++;
      if (s.class === "strict") row.strict++;
      else if (s.class === "weak") row.weak++;
      else if (s.class === "unparseable") row.unparseable++;
      else if (s.class === "unresolved") row.unresolved++;
    }
  }
  const summary = {
    strings: results.length,
    strict: results.filter((r) => r.class === "strict").length,
    weak: results.filter((r) => r.class === "weak").length,
    unresolved: results.filter((r) => r.class === "unresolved").length,
    unparseable: results.filter((r) => r.class === "unparseable").length,
    unchecked: results.filter((r) => r.class === "unchecked").length,
    from_salvaged_run: results.filter((r) => r.salvaged_run).length,
  };
  const doc = {
    lane: "HYPOTHESIS WING - citation EXISTENCE pass over pilot citations. Existence is not support and not evidence (AGENTS.md 4, 5). 'strict' = a PubMed/Crossref record whose year AND journal match the cited tokens (existence-grade verification of the RECORD, never of the claim); 'weak' = a search hit on author/year tokens only (thousands of records can match; measured: 'Yu et al., 2026, Sci Rep' -> 40,531); 'unresolved' = nothing matched; 'unparseable' = not a citation string (the 4 'inference ...' markers).",
    note: "Salvaged-run citations: no citation string is unique to run5_gemini; run5_gemini's strings also appear in sibling runs' claims (sources list every claim file carrying the string).",
    inputs: { claim_files: files, rate_limits: "eutils >= 2.5s (tool=akathisia-research-program, no key/email); crossref >= 1s; cache runs/_handoff-scratch/citation-cache/ (gitignored) - re-run costs zero requests" },
    summary,
    by_claim_file: byClaimFile,
    strings: results,
  };
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, JSON.stringify(doc, null, 1) + "\n");
  console.log(JSON.stringify(summary));
  console.log("wrote", path.relative(WING, OUT));
}
const IS_MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (IS_MAIN) main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
