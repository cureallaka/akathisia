// ground.mjs -- resolve {author, year, journal, title} references (or bare {pmid}) to a PubMed
// record + abstract. T1 s2. Search strategy adapted from tools/vendor/verify-refs.reference.mjs
// (title words tagged [ti]; then author + year + title words; then all papers by that first
// author within ±1 year; then a Crossref query). Candidates are screened with one batched
// esummary call per stage (≤ 30 ids). The chosen PMID or DOI then goes through
// swarm/lib/resolve.mjs resolveId(), whose record gives the title, design_class and publication
// date. RESOLVED = title similarity >= 0.85 and year within ±1; CLOSE = best similarity >= 0.6
// (not resolved); else NOT_FOUND. Similarity = shared words (length >= 3, stop-words removed)
// divided by the larger word set (titleSim in lib.mjs).
//
// Every HTTP response body is cached under discovery/schema/.cache/http/ keyed by sha256 of the
// full URL (§1.3); resolveId's own cache is pointed at discovery/schema/.cache/resolver via
// AKA_RESOLVER_CACHE (set before the dynamic import of resolve.mjs) so nothing is written
// under swarm/.
//
// usage: node ground.mjs <refs.jsonl> [--out <out.jsonl>]
//        rows: {author,year,journal,title} or {pmid}; passthrough fields are preserved;
//        resolved rows are appended to --out, keys already present are skipped (resumable).
import fs from "node:fs";
import path from "node:path";
import { G0, ROOT, RESOLVER_CACHE, RESOLVE_MJS, cachedGetText, EU, EUTILS_TOOL, sha256, words, STOP, titleSim } from "./lib.mjs";

process.env.AKA_RESOLVER_CACHE ??= RESOLVER_CACHE;
const { resolveId } = await import(RESOLVE_MJS); // after the env var is set

const REF_KEYS = ["author", "year", "journal", "title"];
const inputKey = (r) => sha256(REF_KEYS.map((k) => String(r[k] ?? "")).join("|") + "|pmid:" + String(r.pmid ?? ""));
const strip = (s) => String(s ?? "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
const round2 = (x) => Math.round(x * 100) / 100;
const safeParse = (s) => { try { return JSON.parse(s); } catch { return null; } };

async function esearch(term, retmax) {
  const url = `${EU}esearch.fcgi?db=pubmed&retmax=${retmax}&term=${encodeURIComponent(term)}&${EUTILS_TOOL}`;
  const r = await cachedGetText(url);
  if (!r || r.status !== 200) return [];
  return [...r.body.matchAll(/<Id>(\d+)<\/Id>/g)].map((m) => m[1]);
}

async function esummary(ids) {
  if (!ids.length) return [];
  const url = `${EU}esummary.fcgi?db=pubmed&retmode=json&id=${ids.join(",")}&${EUTILS_TOOL}`;
  const r = await cachedGetText(url);
  if (!r || r.status !== 200) return [];
  const result = safeParse(r.body)?.result;
  if (!result) return [];
  return ids.map((id) => result[id]).filter(Boolean).map((doc) => ({
    pmid: String(doc.uid ?? ""),
    title: strip(doc.title ?? ""),
    journal: strip(doc.fulljournalname || doc.source || ""),
    year: Number(String(doc.pubdate ?? "").slice(0, 4)) || 0,
    first_author: strip(doc.authors?.[0]?.name ?? ""),
  }));
}

export async function efetchAbstract(pmid) {
  const url = `${EU}efetch.fcgi?db=pubmed&retmode=xml&id=${pmid}&${EUTILS_TOOL}`;
  const r = await cachedGetText(url);
  if (!r || r.status !== 200) return "";
  return [...r.body.matchAll(/<AbstractText([^>]*)>([\s\S]*?)<\/AbstractText>/g)]
    .map((m) => {
      const label = /Label="([^"]+)"/.exec(m[1] || "")?.[1];
      const text = strip(m[2]);
      return text ? (label ? `${label}: ${text}` : text) : "";
    })
    .filter(Boolean)
    .join(" ");
}

async function crossref(ref) {
  const url = "https://api.crossref.org/works?rows=5&query.bibliographic=" +
    encodeURIComponent(`${ref.title} ${ref.author} ${ref.year}`);
  const r = await cachedGetText(url);
  if (!r || r.status !== 200) return [];
  return (safeParse(r.body)?.message?.items ?? []).map((it) => ({
    doi: it.DOI,
    title: strip((it.title || [""])[0]),
    journal: strip((it["container-title"] || [""])[0]),
    year: ((it.issued || {})["date-parts"] || [[0]])[0][0],
  }));
}

const bestOf = (list, refTitle) => {
  let best = null;
  for (const m of list) {
    const s = titleSim(refTitle, m.title);
    if (!best || s > best.sim) best = { ...m, sim: round2(s) };
  }
  return best;
};

export async function groundRef(ref) {
  const tw = words(ref.title).filter((w) => !STOP.has(w)).slice(0, 8);
  const cands = new Set();
  const screen = async (ids) => {
    for (const id of ids.slice(0, Math.max(0, 30 - cands.size))) cands.add(id);
    const metas = await esummary([...cands].slice(0, 30));
    return bestOf(metas, ref.title);
  };

  // Stage A: title words tagged [ti] (early-stop on >= 3 candidates, like the reference script).
  let best = null;
  if (tw.length) {
    const a = await esearch(tw.map((w) => w + "[ti]").join(" AND "), 10);
    best = await screen(a);
    if (a.length >= 3 && best && best.sim >= 0.85) return finish({ best });
  }
  // Stage B: author + year + title words; author + title words; author within ±1 year.
  const bTerms = [
    tw.length ? `${ref.author}[au] AND ${ref.year}[dp] AND ` + tw.slice(0, 4).map((w) => w + "[ti]").join(" AND ") : null,
    tw.length ? `${ref.author}[au] AND ` + tw.slice(0, 3).map((w) => w + "[ti]").join(" AND ") : null,
    `${ref.author}[au] AND ${Number(ref.year) - 1}:${Number(ref.year) + 1}[dp]`,
  ].filter(Boolean);
  for (const term of bTerms) {
    const s = await esearch(term, term.includes("[ti]") ? 10 : 25);
    const b = await screen(s);
    if (b) best = b;
    if (best && best.sim >= 0.85) return finish({ best });
  }
  // Stage C: Crossref — catches garbled PubMed records and non-PubMed journals.
  const xItems = await crossref(ref);
  let xBest = null;
  for (const it of xItems) {
    const s = titleSim(ref.title, it.title);
    if (!xBest || s > xBest.sim) xBest = { ...it, sim: round2(s) };
  }
  if (xBest && xBest.sim >= 0.85 && (!best || xBest.sim >= best.sim)) return finish({ xBest });
  if (best && best.sim >= 0.6) return finish({ best }); // CLOSE
  return finish({});                                    // NOT_FOUND

  async function finish({ best = null, xBest = null } = {}) {
    const out = {
      key: inputKey(ref),
      author: ref.author ?? "", year: ref.year ?? "", journal: ref.journal ?? "", title: ref.title ?? "",
      pmid: null, doi: null, resolve_status: "NOT_FOUND", title_sim: 0,
      record: null, abstract: "", via: null,
    };
    if (xBest) { // Crossref-resolved
      out.doi = xBest.doi; out.via = "crossref";
      const rr = await resolveId("doi", xBest.doi);
      if (rr.ok) {
        out.record = rr.record;
        out.title_sim = round2(titleSim(ref.title, rr.record.title));
        const ry = Number(String(rr.record.source_published ?? "").slice(0, 4)) || Number(xBest.year);
        out.resolve_status = out.title_sim >= 0.85 && Math.abs(ry - Number(ref.year)) <= 1 ? "RESOLVED" : "CLOSE";
      } else {
        out.resolve_status = "CLOSE"; out.title_sim = xBest.sim;
        out.note = "crossref hit, resolveId failed: " + rr.reason;
      }
      return out;
    }
    if (best && best.pmid) {
      out.pmid = best.pmid; out.via = "pubmed";
      const rr = await resolveId("pmid", best.pmid);
      if (rr.ok) {
        out.record = rr.record;
        out.title_sim = round2(titleSim(ref.title, rr.record.title));
        const ry = Number(String(rr.record.source_published ?? "").slice(0, 4)) || best.year;
        out.resolve_status = out.title_sim >= 0.85 && Math.abs(ry - Number(ref.year)) <= 1 ? "RESOLVED" : "CLOSE";
      } else {
        out.resolve_status = "CLOSE"; out.title_sim = best.sim;
        out.note = "pubmed hit, resolveId failed: " + rr.reason;
      }
      if (out.resolve_status === "RESOLVED") out.abstract = await efetchAbstract(out.pmid);
    }
    return out;
  }
}

// pmid-direct path (T2 calibration abstracts): resolveId + efetch, no search.
export async function groundPmid(ref) {
  const out = {
    key: inputKey(ref), author: ref.author ?? "", year: ref.year ?? "", journal: ref.journal ?? "",
    title: ref.title ?? "", pmid: String(ref.pmid), doi: null, resolve_status: "NOT_FOUND",
    title_sim: null, record: null, abstract: "", via: "pmid-direct",
  };
  const rr = await resolveId("pmid", String(ref.pmid));
  if (rr.ok) {
    out.record = rr.record;
    out.resolve_status = "RESOLVED";
    out.title = rr.record.title; // the authoritative title
    out.abstract = await efetchAbstract(out.pmid);
  } else out.note = rr.reason;
  return out;
}

// ---------------- CLI ----------------
const isMain = !!process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop());
if (isMain) {
  const inPath = process.argv[2];
  const outIdx = process.argv.indexOf("--out");
  const outPath = outIdx >= 0 ? process.argv[outIdx + 1] : null;
  if (!inPath) { console.error("usage: node ground.mjs <refs.jsonl> [--out <out.jsonl>]"); process.exit(2); }
  const done = new Set();
  if (outPath && fs.existsSync(outPath)) {
    for (const line of fs.readFileSync(outPath, "utf8").split(/\r?\n/)) {
      if (!line.trim()) continue;
      try { done.add(JSON.parse(line).key); } catch { /* ignore partial line */ }
    }
  }
  const rows = fs.readFileSync(inPath, "utf8").split(/\r?\n/).filter((l) => l.trim()).map((l) => JSON.parse(l));
  for (const ref of rows) {
    if (done.has(inputKey(ref))) { process.stderr.write(`skip (done) ${ref.pmid ?? ref.author} ${ref.year}\n`); continue; }
    const out = ref.pmid ? await groundPmid(ref) : await groundRef(ref);
    for (const [k, v] of Object.entries(ref)) if (!(k in out)) out[k] = v; // passthrough
    process.stderr.write(`${out.resolve_status.padEnd(9)} ${ref.pmid ?? ref.author} ${ref.year} sim=${out.title_sim}\n`);
    if (outPath) {
      fs.mkdirSync(path.dirname(outPath), { recursive: true });
      fs.appendFileSync(outPath, JSON.stringify(out) + "\n");
    } else {
      console.log(JSON.stringify(out));
    }
  }
  if (outPath) process.stderr.write(`ground: ${rows.length - done.size} new row(s) -> ${outPath}\n`);
}