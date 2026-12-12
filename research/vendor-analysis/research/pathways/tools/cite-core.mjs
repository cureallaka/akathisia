// The citation-verification core shared by check-cites.mjs (any records directory). Same statuses, thresholds
// and cache as resolve-cites.mjs / cite-akathisia-archive.mjs, which keep their own copies untouched:
//   verified | repaired | relevant | on_topic | label   (ok)
//   mismatch | not_found | no_overlap | unresolved        (failed)
// Existence is not support: "verified" says the record exists and the title matches, never that the paper
// says what the claim says.
import fs from "node:fs";
import { citeOf } from "./parse.mjs";

export const OK = new Set(["verified", "repaired", "relevant", "on_topic", "label"]);
const EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/";
const MAILTO = "vendor-pathways@example.invalid";
const sleep = ms => new Promise(r => setTimeout(r, ms));
const strip = s => (s || "").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
const tok = s => new Set(String(s || "").toLowerCase().normalize("NFKD").replace(/[^a-z0-9]+/g, " ").split(" ").filter(t => t.length >= 3));
// containment: how much of the shorter title appears in the longer (for checking a given ID)
export function titleSim(claimed, actual) {
  const a = tok(claimed), b = tok(actual);
  if (!a.size || !b.size) return 0;
  let hit = 0; for (const t of a) if (b.has(t)) hit++;
  return hit / Math.min(a.size, b.size);
}
// symmetric: both titles must cover each other (for picking a search hit)
export function titleSimStrict(claimed, actual) {
  const a = tok(claimed), b = tok(actual);
  if (!a.size || !b.size) return 0;
  let hit = 0; for (const t of a) if (b.has(t)) hit++;
  return Math.min(hit / a.size, hit / b.size);
}
const STOP = new Set("with from that this into their other level levels effect effects increase increased decrease decreased activity activation inhibition receptor receptors cell cells human mouse rat signaling pathway release expression function and the for via".split(" "));
export function terms(...labels) {
  const out = new Set();
  for (const l of labels) {
    if (!l) continue;
    const s = String(l).toLowerCase();
    for (const t of s.split(/[^a-z0-9α-ωβγδκμ\-]+/)) if (t.length >= 4 && !STOP.has(t)) out.add(t);
    for (const t of s.match(/\b[a-z0-9]{2,}-?[0-9a-z]*\b/g) || []) if (/\d/.test(t) && t.length >= 3) out.add(t);
  }
  return out;
}
export const isLabel = (id, title) => id?.startsWith("LABEL:") || /^DOI:[a-z0-9-]*label$/i.test(id || "") ||
  (!/^(PMID|DOI):\d/i.test(id || "") && /\b(FDA|EMA|US) label\b|\[[^\]]*label\]|prescribing information|package insert|\bSmPC\b|summary of product characteristics|DailyMed/i.test(title || ""));

export function makeCore(cacheFile) {
  const cache = fs.existsSync(cacheFile) ? JSON.parse(fs.readFileSync(cacheFile, "utf8")) : {};
  const save = () => { fs.writeFileSync(cacheFile + ".tmp", JSON.stringify(cache)); fs.renameSync(cacheFile + ".tmp", cacheFile); };
  async function getText(url) {
    for (let i = 0; i < 4; i++) {
      try { const r = await fetch(url); if (r.status === 429) { await sleep(1500 * (i + 1)); continue; } return r.ok ? await r.text() : null; }
      catch { await sleep(1000 * (i + 1)); }
    }
    return null;
  }
  async function fetchPmids(ids) {
    ids = [...new Set(ids)].filter(id => !cache["PMID:" + id]);
    for (let i = 0; i < ids.length; i += 150) {
      const chunk = ids.slice(i, i + 150);
      const xml = await getText(`${EU}efetch.fcgi?db=pubmed&retmode=xml&id=${chunk.join(",")}`);
      if (xml == null) continue;
      const found = new Set();
      for (const art of xml.split("<PubmedArticle>").slice(1)) {
        const pmid = (art.match(/<PMID[^>]*>(\d+)<\/PMID>/) || [])[1];
        if (!pmid) continue;
        found.add(pmid);
        cache["PMID:" + pmid] = {
          ok: true,
          title: strip((art.match(/<ArticleTitle>([\s\S]*?)<\/ArticleTitle>/) || [])[1]),
          abstract: strip([...art.matchAll(/<AbstractText[^>]*>([\s\S]*?)<\/AbstractText>/g)].map(m => m[1]).join(" ")).slice(0, 4000),
          journal: strip((art.match(/<ISOAbbreviation>([\s\S]*?)<\/ISOAbbreviation>/) || [])[1]),
          year: (art.match(/<PubDate>[\s\S]*?<Year>(\d{4})<\/Year>/) || art.match(/<MedlineDate>(\d{4})/) || [])[1] || null,
          doi: ((art.match(/<ArticleId IdType="doi">([^<]+)<\/ArticleId>/) || [])[1] || "").toLowerCase() || null,
          pmid,
        };
      }
      for (const id of chunk) if (!found.has(id)) cache["PMID:" + id] = { ok: false };
      await sleep(400);
    }
  }
  async function fetchDoi(doi) {
    const key = "DOI:" + doi.toLowerCase();
    if (cache[key]) return cache[key];
    let rec = { ok: false };
    const txt = await getText(`https://api.crossref.org/works/${encodeURIComponent(doi)}?mailto=${MAILTO}`);
    if (txt) {
      try {
        const w = JSON.parse(txt).message;
        rec = { ok: true, title: strip((w.title || [])[0] || ""), abstract: strip(w.abstract || "").slice(0, 4000), journal: (w["container-title"] || [])[0] || "", year: w.issued?.["date-parts"]?.[0]?.[0] || null, doi: doi.toLowerCase() };
      } catch { }
    }
    if (rec.ok && !rec.abstract) {
      const x = await getText(`${EU}esearch.fcgi?db=pubmed&retmode=json&term=${encodeURIComponent('"' + doi + '"[doi]')}`);
      const pmid = x ? JSON.parse(x).esearchresult?.idlist?.[0] : null;
      if (pmid) { await fetchPmids([pmid]); const p = cache["PMID:" + pmid]; if (p?.ok) { rec.abstract = p.abstract; rec.pmid = pmid; } }
      await sleep(350);
    }
    cache[key] = rec;
    return rec;
  }
  async function searchTitle(title) {
    const key = "TITLE:" + title.toLowerCase();
    if (cache[key]) return cache[key];
    let best = null;
    const q = title.replace(/[^\w\s-]/g, " ").replace(/\s+/g, " ").trim();
    const x = await getText(`${EU}esearch.fcgi?db=pubmed&retmode=json&retmax=5&term=${encodeURIComponent(q + "[ti]")}`);
    let ids = [];
    try { ids = x ? (JSON.parse(x).esearchresult?.idlist || []) : []; } catch { }
    await sleep(350);
    if (ids.length) {
      await fetchPmids(ids);
      for (const id of ids) { const m = cache["PMID:" + id]; const s = m?.ok ? titleSimStrict(title, m.title) : 0; if (s >= .8 && (!best || s > best.sim)) best = { id: "PMID:" + id, sim: s }; }
    }
    if (!best) {
      const c = await getText(`https://api.crossref.org/works?rows=5&query.bibliographic=${encodeURIComponent(q)}&mailto=${MAILTO}`);
      try {
        for (const w of JSON.parse(c).message.items || []) {
          if (w.type === "peer-review" || String(w.DOI).startsWith("10.3410/")) continue; // Faculty Opinions / review records
          const t = (w.title || [])[0] || ""; const s = titleSimStrict(title, t);
          if (s >= .85 && (!best || s > best.sim)) best = { id: "DOI:" + String(w.DOI).toLowerCase(), sim: s };
        }
      } catch { }
      if (best) await fetchDoi(best.id.slice(4));
    }
    cache[key] = best || { id: null };
    return cache[key];
  }
  const meta = id => id?.startsWith("PMID:") ? cache[id] : id?.startsWith("DOI:") ? cache["DOI:" + id.slice(4).toLowerCase()] : null;

  // one citation use -> audit row. u = { c: citeOf(raw), edgeTerms, graphTerms, oe: {ids:Set, titles:[]} }
  async function check(u) {
    const { c } = u;
    let status, id = c.id, m = meta(id);
    if (isLabel(id, c.title)) status = "label";
    else if (c.title) {
      if (m?.ok && titleSim(c.title, m.title) >= .7) status = "verified";
      else {
        const hit = await searchTitle(c.title);
        if (hit.id) { status = "repaired"; id = hit.id; m = meta(id); }
        else status = m?.ok ? "mismatch" : "not_found";
      }
    } else if (!m?.ok) status = "unresolved";
    else {
      const hay = (m.title + " " + (m.abstract || "")).toLowerCase();
      status = [...(u.edgeTerms || [])].some(t => hay.includes(t)) ? "relevant" : [...(u.graphTerms || [])].some(t => hay.includes(t)) ? "on_topic" : "no_overlap";
    }
    const oe = u.oe || { ids: new Set(), titles: [] };
    const retrieved = !!id && oe.ids.has(id.startsWith("DOI:") ? "DOI:" + id.slice(4).toLowerCase() : id) || (m?.pmid && oe.ids.has("PMID:" + m.pmid)) || (m?.doi && oe.ids.has("DOI:" + m.doi)) ||
      (!!c.title && oe.titles.some(t => titleSim(c.title, t) >= .8));
    return { cite: c.id || null, id: id || null, claimed_title: c.title || null, status, retrieved: !!retrieved,
      title: m?.title || null, journal: m?.journal || null, year: m?.year || c.year || null };
  }
  // prefetch every claimed PMID/DOI in one sweep (fewer requests than checking one by one)
  async function prefetch(cites) {
    const ids = cites.map(c => c.id).filter(Boolean);
    await fetchPmids(ids.filter(id => id.startsWith("PMID:")).map(id => id.slice(5)));
    for (const d of [...new Set(ids.filter(id => /^DOI:10\.\d+\/\S+$/.test(id)).map(id => id.slice(4)))]) if (!cache["DOI:" + d.toLowerCase()]) { await fetchDoi(d); await sleep(120); }
    save();
  }
  return { cache, save, check, prefetch, citeOf };
}

// OE's own reference list(s) for an answer -> {ids, titles}
export function oeRefs(files) {
  const oe = { ids: new Set(), titles: [] };
  for (const rf of files) if (rf && fs.existsSync(rf)) for (const r of JSON.parse(fs.readFileSync(rf, "utf8")) || []) {
    if (r.pmid) oe.ids.add("PMID:" + r.pmid);
    if (r.doi) oe.ids.add("DOI:" + String(r.doi).toLowerCase());
    if (r.title) oe.titles.push(r.title);
  }
  return oe;
}
