// Citation-check the 38 archived t5 akathisia answers (audit/akathisia-archived/*.json) — ZERO OE asks.
// resolve-cites.mjs handles the `ak~` keys only when a record is merged into graphs2/ as `akathisia`;
// the archived answers never were, and were never checked (IDEAS.md §4C). This tool reuses the same
// verify core and the same cite-cache.json (read + write; safe when run serially with resolve-cites)
// but reads ONLY the archive, so it cannot touch citations-audit.json / citations-audit2.json.
// Output: citations-akathisia-archive.json (per item per key) + EPS-AKATHISIA-CITECHECK-<date>.md.
// Statuses identical to resolve-cites.mjs. Mechanism research only — existence checks, not support.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { citeOf } from "./parse.mjs";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const DATE = new Date().toISOString().slice(0, 10);
// --dir audit/akathisia-archived (default, the 38 archived v1 answers) | --dir akathisia (v2 records as they land)
const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const DIRSPEC = arg("dir", "audit/akathisia-archived");
const OUTBASE = DIRSPEC === "audit/akathisia-archived" ? "akathisia-archive" : "akathisia-" + path.basename(DIRSPEC);
const OUTJSON = `citations-${OUTBASE}.json`;
const OUTMD = `EPS-AKATHISIA-CITECHECK-${DATE}${OUTBASE === "akathisia-archive" ? "" : "-" + path.basename(DIRSPEC)}.md`;
const cacheFile = path.join(PW, "cite-cache.json");
const cache = fs.existsSync(cacheFile) ? JSON.parse(fs.readFileSync(cacheFile, "utf8")) : {};
const state = fs.existsSync(path.join(PW, "state.json")) ? JSON.parse(fs.readFileSync(path.join(PW, "state.json"), "utf8")) : {};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/";
const MAILTO = "vendor-pathways@example.invalid";
export const OK = new Set(["verified", "repaired", "relevant", "on_topic", "label"]);
const writeAtomic = (f, s) => { fs.writeFileSync(f + ".tmp", s); fs.renameSync(f + ".tmp", f); };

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
function titleSim(claimed, actual) {
  const a = tok(claimed), b = tok(actual);
  if (!a.size || !b.size) return 0;
  let hit = 0; for (const t of a) if (b.has(t)) hit++;
  return hit / Math.min(a.size, b.size);
}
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
        if (w.type === "peer-review" || String(w.DOI).startsWith("10.3410/")) continue;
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

// ---- collect uses from the archive only ----
const uses = [];
const ARCH = path.join(PW, ...DIRSPEC.split("/"));
const files = fs.existsSync(ARCH) ? fs.readdirSync(ARCH).filter(f => f.endsWith(".json") && f !== "akathisia.html").sort() : [];
for (const f of files) {
  const id = f.replace(/\.json$/, "");
  let j;
  try { j = JSON.parse(fs.readFileSync(path.join(ARCH, f), "utf8")); } catch { continue; }
  const name = j.compound || id;
  // graph terms from the item's merged graph when it exists (same basis as resolve-cites' merged set)
  const gPath = path.join(PW, "graphs2", `${id}.json`);
  const at = terms(name, "akathisia", "restlessness");
  let graphTerms = at;
  if (fs.existsSync(gPath)) {
    const g = JSON.parse(fs.readFileSync(gPath, "utf8"));
    const nodes = [...(g.nodes || []), ...(g.overflow?.nodes || [])];
    graphTerms = terms(g.compound?.name, ...(g.compound?.aliases || []), g.compound?.class, ...nodes.map(n => n.label));
  }
  // OE's own reference list for the t5 answer (missing for a few late-collected answers)
  const refFile = path.join(PW, "audit", "raw", `${id}.t5.citations.json`);
  const oe = { ids: new Set(), titles: [] };
  if (fs.existsSync(refFile)) {
    for (const r of JSON.parse(fs.readFileSync(refFile, "utf8")) || []) {
      if (r.pmid) oe.ids.add("PMID:" + r.pmid);
      if (r.doi) oe.ids.add("DOI:" + String(r.doi).toLowerCase());
      if (r.title) oe.titles.push(r.title);
    }
  }
  const push = (key, raws) => {
    for (const raw of Array.isArray(raws) ? raws : raws ? [raws] : []) {
      const c = citeOf(raw);
      if (c.id || c.title) uses.push({ item: id, name, edge: key, c, edgeTerms: at, graphTerms, oe, has_refs: fs.existsSync(refFile) });
    }
  };
  push("ak~persistent", j.persistent?.citations); push("ak~acute", j.acute?.citations);
  (j.mechanisms || []).forEach((x, k) => push(`ak~mech${k}`, x?.citations));
  (j.biomarkers || []).forEach((x, k) => push(`ak~bio${k}`, x?.citations));
  (j.human_reports || []).forEach((x, k) => push(`ak~hum${k}`, x?.citations));
}

// ---- resolve ----
const pmids = [...new Set(uses.map(u => u.c.id).filter(id => id?.startsWith("PMID:")).map(id => id.slice(5)))];
const dois = [...new Set(uses.map(u => u.c.id).filter(id => id?.startsWith("DOI:") && /^DOI:10\.\d+\/\S+$/.test(id)).map(id => id.slice(4)))];
console.log(`${uses.length} citation uses in ${files.length} archived akathisia answers; ${pmids.length} PMIDs, ${dois.length} DOIs`);
await fetchPmids(pmids);
for (const d of dois) { if (!cache["DOI:" + d.toLowerCase()]) { await fetchDoi(d); await sleep(120); } }
writeAtomic(cacheFile, JSON.stringify(cache));

const audits = {}, perItem = {};
let n = 0;
for (const u of uses) {
  const { c } = u;
  let status, id = c.id, m = meta(id);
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
  ((audits[u.item] ||= {})[u.edge] ||= []).push({
    cite: c.id || null, id: id || null, claimed_title: c.title || null, status, retrieved: !!retrieved,
    title: m?.title || null, journal: m?.journal || null, year: m?.year || c.year || null,
  });
  const p = (perItem[u.item] ||= { name: u.name, uses: 0, ok: 0, failed: 0, retrieved: 0, by_status: {}, has_oe_refs: u.has_refs });
  p.uses++; p.by_status[status] = (p.by_status[status] || 0) + 1;
  if (OK.has(status)) p.ok++; else p.failed++;
  if (retrieved) p.retrieved++;
  if (++n % 100 === 0) { writeAtomic(cacheFile, JSON.stringify(cache)); console.log(`  ${n}/${uses.length}`); }
}
writeAtomic(cacheFile, JSON.stringify(cache));
writeAtomic(path.join(PW, OUTJSON), JSON.stringify({ generated: new Date().toISOString(), source: `${DIRSPEC} (${files.length} records)`, tally: Object.fromEntries(Object.entries(perItem).map(([k, v]) => [k, { uses: v.uses, ok: v.ok, failed: v.failed, retrieved: v.retrieved }])), audits }, null, 1));

// ---- md summary ----
const tally = {};
for (const p of Object.values(perItem)) for (const [s, c] of Object.entries(p.by_status)) tally[s] = (tally[s] || 0) + c;
const items = Object.entries(perItem).sort((a, b) => b[1].uses - a[1].uses);
const md = [];
md.push(`# Archived akathisia answers — citation check — ${DATE}`);
md.push("");
md.push("*Zero OpenEvidence asks. Every citation use in the 38 archived t5 answers checked against PubMed/Crossref with the same core as `resolve-cites.mjs` (shared `cite-cache.json`). Existence is not support: a `verified` match says the cited record exists and the title matches — never that the paper says what the answer claims.*");
md.push("");
md.push(`**${uses.length} citation uses in ${items.length} answers.** Statuses: ${Object.entries(tally).map(([s, c]) => `${s} ${c}`).join(" · ")}.`);
md.push("");
md.push("| item | uses | ok (verified/repaired/relevant/on_topic/label) | failed | retrieved (in OE's own ref list) | statuses |");
md.push("|---|---|---|---|---|---|");
for (const [id, p] of items) {
  const st = Object.entries(p.by_status).map(([s, c]) => `${s}:${c}`).join(" ");
  md.push(`| ${id} | ${p.uses} | ${p.ok} | ${p.failed} | ${p.retrieved} | ${st} |`);
}
const missingRefs = [...new Set(fs.readdirSync(ARCH).filter(f => f.endsWith(".json")).map(f => f.replace(/\.json$/, "")))].filter(id => !fs.existsSync(path.join(PW, "audit", "raw", `${id}.t5.citations.json`)));
if (missingRefs.length) {
  md.push("");
  md.push(`No OE reference list survived for: ${missingRefs.join(", ")} (their retrieved flags are false even when the cite resolves — collected late, before the pass was dropped).`);
}
md.push("");
md.push(`Machine-readable: \`${OUTJSON}\`. The archive page builder (\`tools/build-akathisia.mjs\`) consumes the default (archive) file when present.`);
writeAtomic(path.join(PW, OUTMD), md.join("\n") + "\n");

console.log("citation status:", tally);
console.log(`-> ${OUTJSON} + ${OUTMD} (${items.length} items)`);
