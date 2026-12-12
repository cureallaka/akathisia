// Verifies every citation in graphs/*.json against PubMed / Crossref.
// Status per citation use:
//   verified   – the ID resolves and its title matches the title Snow claimed (schema 1.2)
//   repaired   – the claimed ID was wrong or missing, but the claimed title was found; ID replaced
//   relevant   – (1.1 string cites) resolves; title/abstract share a term with this edge's nodes
//   on_topic   – (1.1 string cites) resolves; shares a term with the compound's graph, not this edge
//   label      – a regulatory label reference (not machine-checkable, accepted)
//   mismatch   – ID resolves to a different paper and the claimed title could not be found
//   not_found  – no usable ID and the claimed title is not in PubMed/Crossref
//   no_overlap – (1.1) resolves to a paper unrelated to anything in the graph
//   unresolved – the ID does not exist and there is no title to search
// `retrieved` flags citations that are in OE's own reference list for that answer.
// Output: citations-audit.json + cite-cache.json (metadata/search cache).
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { citeOf } from "./parse.mjs";
import { ROOT } from "./pathways-root.mjs";

const cacheFile = path.join(ROOT, "cite-cache.json");
const cache = fs.existsSync(cacheFile) ? JSON.parse(fs.readFileSync(cacheFile, "utf8")) : {};
const state = fs.existsSync(path.join(ROOT, "state.json")) ? JSON.parse(fs.readFileSync(path.join(ROOT, "state.json"), "utf8")) : {};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/";
const MAILTO = "vendor-pathways@example.invalid";
export const OK = new Set(["verified", "repaired", "relevant", "on_topic", "label"]);

async function getText(url) {
  for (let i = 0; i < 4; i++) {
    try { const r = await fetch(url); if (r.status === 429) { await sleep(1500 * (i + 1)); continue; } return r.ok ? await r.text() : null; }
    catch { await sleep(1000 * (i + 1)); }
  }
  return null;
}
const strip = s => (s || "").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();

async function fetchPmids(ids) {
  ids = ids.filter(id => !cache["PMID:" + id]);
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
  // Crossref rarely carries abstracts; borrow PubMed's when the DOI is indexed there
  if (rec.ok && !rec.abstract) {
    const x = await getText(`${EU}esearch.fcgi?db=pubmed&retmode=json&term=${encodeURIComponent('"' + doi + '"[doi]')}`);
    const pmid = x ? JSON.parse(x).esearchresult?.idlist?.[0] : null;
    if (pmid) { await fetchPmids([pmid]); const p = cache["PMID:" + pmid]; if (p?.ok) { rec.abstract = p.abstract; rec.pmid = pmid; } }
    await sleep(350);
  }
  cache[key] = rec;
  return rec;
}

const tok = s => new Set(String(s || "").toLowerCase().normalize("NFKD").replace(/[^a-z0-9]+/g, " ").split(" ").filter(t => t.length >= 3));
// containment: how much of the shorter title appears in the longer (for checking a given ID)
function titleSim(claimed, actual) {
  const a = tok(claimed), b = tok(actual);
  if (!a.size || !b.size) return 0;
  let hit = 0; for (const t of a) if (b.has(t)) hit++;
  return hit / Math.min(a.size, b.size);
}
// symmetric: both titles must cover each other (for picking a search hit, so "Review of <title>" does not win)
function titleSimStrict(claimed, actual) {
  const a = tok(claimed), b = tok(actual);
  if (!a.size || !b.size) return 0;
  let hit = 0; for (const t of a) if (b.has(t)) hit++;
  return Math.min(hit / a.size, hit / b.size);
}

async function searchTitle(title) {
  const key = "TITLE:" + title.toLowerCase();
  if (cache[key]) return cache[key];
  let best = null;
  const q = title.replace(/[^\w\s-]/g, " ").replace(/\s+/g, " ").trim();
  const x = await getText(`${EU}esearch.fcgi?db=pubmed&retmode=json&retmax=5&term=${encodeURIComponent(q + "[ti]")}`);
  const ids = x ? (JSON.parse(x).esearchresult?.idlist || []) : [];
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

const STOP = new Set("with from that this into their other level levels effect effects increase increased decrease decreased activity activation inhibition receptor receptors cell cells human mouse rat signaling pathway release expression function and the for via".split(" "));
function terms(...labels) {
  const out = new Set();
  for (const l of labels) {
    if (!l) continue;
    const s = String(l).toLowerCase();
    for (const t of s.split(/[^a-z0-9α-ωβγδκμ\-]+/)) if (t.length >= 4 && !STOP.has(t)) out.add(t);
    for (const t of s.match(/\b[a-z0-9]{2,}-?[0-9a-z]*\b/g) || []) if (/\d/.test(t) && t.length >= 3) out.add(t);
  }
  return out;
}
const meta = id => id?.startsWith("PMID:") ? cache[id] : id?.startsWith("DOI:") ? cache["DOI:" + id.slice(4).toLowerCase()] : null;

// ---- collect citation uses ----
// set "base": graphs/ (first pass) -> citations-audit.json
// set "merged": graphs2/ (first pass + second-pass patches) -> citations-audit2.json, including the citations
//   given for revisions ("<id>~rev<k>") and retractions ("<id>~ret")
const uses = [];
let nGraphs = 0;
function collect(dir, set) {
  if (!fs.existsSync(path.join(ROOT, dir))) return;
  for (const f of fs.readdirSync(path.join(ROOT, dir)).filter(f => f.endsWith(".json"))) {
    nGraphs++;
    const item = f.replace(/\.json$/, "");
    const g = JSON.parse(fs.readFileSync(path.join(ROOT, dir, f), "utf8"));
    const nodes = new Map([...(g.nodes || []), ...(g.overflow?.nodes || [])].map(n => [n.id, n]));
    const base = [g.compound?.name, ...(g.compound?.aliases || [])];
    const graphTerms = terms(...base, g.compound?.class, ...[...nodes.values()].map(n => n.label));
    // OE's own reference lists (copied into raw/ and audit/raw/ so they survive temp cleanup)
    const rawRefs = path.join(ROOT, "raw", `${item}.citations.json`);
    const tmpRefs = state[item]?.article_id ? path.join(os.tmpdir(), "openevidence-mcp", state[item].article_id, "citations.json") : null;
    if (tmpRefs && fs.existsSync(tmpRefs) && (!fs.existsSync(rawRefs) || fs.statSync(tmpRefs).mtimeMs > fs.statSync(rawRefs).mtimeMs)) fs.copyFileSync(tmpRefs, rawRefs);
    const refFiles = [rawRefs, ...(set === "merged" ? ["t2", "t3", "t4", "t5", "t6"].map(t => path.join(ROOT, "audit", "raw", `${item}.${t}.citations.json`)) : [])];
    const oe = { ids: new Set(), titles: [] };
    for (const rf of refFiles) if (fs.existsSync(rf)) for (const r of JSON.parse(fs.readFileSync(rf, "utf8")) || []) {
      if (r.pmid) oe.ids.add("PMID:" + r.pmid);
      if (r.doi) oe.ids.add("DOI:" + String(r.doi).toLowerCase());
      if (r.title) oe.titles.push(r.title);
    }
    const push = (key, raws, edgeTerms) => {
      for (const raw of Array.isArray(raws) ? raws : raws ? [raws] : []) {
        const c = citeOf(raw);
        if (c.id || c.title) uses.push({ set, item, edge: key, c, edgeTerms, graphTerms, oe });
      }
    };
    for (const e of [...(g.edges || []), ...(g.overflow?.edges || [])]) {
      const edgeTerms = terms(...base, nodes.get(e.source)?.label, nodes.get(e.target)?.label);
      push(e.id, e.evidence?.citations, edgeTerms);
      if (set === "merged") {
        (e._rev || []).forEach((r, k) => push(`${e.id}~rev${k}`, r.citations, edgeTerms));
        if (e._retracted) push(`${e.id}~ret`, e._retracted.citations, edgeTerms);
      }
    }
    // akathisia-relevance record (pass3 t5): keys ak~persistent, ak~acute, ak~mech<k>, ak~bio<k>, ak~hum<k>
    const ak = set === "merged" ? g.akathisia : null;
    if (ak) {
      const at = terms(...base, "akathisia", "restlessness");
      push("ak~persistent", ak.persistent?.citations, at); push("ak~acute", ak.acute?.citations, at);
      (ak.mechanisms || []).forEach((x, k) => push(`ak~mech${k}`, x?.citations, at));
      (ak.biomarkers || []).forEach((x, k) => push(`ak~bio${k}`, x?.citations, at));
      (ak.human_reports || []).forEach((x, k) => push(`ak~hum${k}`, x?.citations, at));
    }
    if (set === "merged") for (const n of nodes.values()) {
      (n._rev || []).forEach((r, k) => push(`${n.id}~rev${k}`, r.citations, terms(...base, n.label)));
      if (n._retracted) push(`${n.id}~ret`, n._retracted.citations, terms(...base, n.label));
    }
  }
}
collect("graphs", "base");
collect("graphs2", "merged");

// ---- resolve ----
const pmids = [...new Set(uses.map(u => u.c.id).filter(id => id?.startsWith("PMID:")).map(id => id.slice(5)))];
const dois = [...new Set(uses.map(u => u.c.id).filter(id => id?.startsWith("DOI:") && /^DOI:10\.\d+\/\S+$/.test(id)).map(id => id.slice(4)))];
console.log(`${uses.length} citation uses in ${nGraphs} graphs (first pass + merged second pass); ${pmids.length} PMIDs, ${dois.length} DOIs`);
await fetchPmids(pmids);
for (const d of dois) { if (!cache["DOI:" + d.toLowerCase()]) { await fetchDoi(d); await sleep(120); } }
fs.writeFileSync(cacheFile, JSON.stringify(cache));

const audits = { base: {}, merged: {} }, tally = {};
let n = 0;
for (const u of uses) {
  const { c } = u;
  let status, id = c.id, m = meta(id);
  // regulatory labels in any of Snow's spellings: LABEL:x, DOI:selegiline-label, "EMSAM [US FDA label]"
  if (id?.startsWith("LABEL:") || /^DOI:[a-z0-9-]*label$/i.test(id || "") ||
    (!/^(PMID|DOI):\d/i.test(id || "") && /\b(FDA|EMA|US) label\b|\[[^\]]*label\]|prescribing information|package insert|\bSmPC\b|summary of product characteristics|DailyMed/i.test(c.title || ""))) status = "label";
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
    status = [...u.edgeTerms].some(t => hay.includes(t)) ? "relevant" : [...u.graphTerms].some(t => hay.includes(t)) ? "on_topic" : "no_overlap";
  }
  const retrieved = !!id && u.oe.ids.has(id.startsWith("DOI:") ? "DOI:" + id.slice(4).toLowerCase() : id) || (m?.pmid && u.oe.ids.has("PMID:" + m.pmid)) || (m?.doi && u.oe.ids.has("DOI:" + m.doi)) ||
    (!!c.title && u.oe.titles.some(t => titleSim(c.title, t) >= .8));
  tally[status] = (tally[status] || 0) + 1;
  if (retrieved) tally.retrieved = (tally.retrieved || 0) + 1;
  ((audits[u.set][u.item] ||= {})[u.edge] ||= []).push({
    cite: c.id || null, id: id || null, claimed_title: c.title || null, status, retrieved: !!retrieved,
    title: m?.title || null, journal: m?.journal || null, year: m?.year || c.year || null,
  });
  if (++n % 100 === 0) { fs.writeFileSync(cacheFile, JSON.stringify(cache)); console.log(`  ${n}/${uses.length}`); }
}
fs.writeFileSync(cacheFile, JSON.stringify(cache));
fs.writeFileSync(path.join(ROOT, "citations-audit.json"), JSON.stringify(audits.base, null, 1));
fs.writeFileSync(path.join(ROOT, "citations-audit2.json"), JSON.stringify(audits.merged, null, 1));
console.log("citation status:", tally);
