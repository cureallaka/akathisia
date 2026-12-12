#!/usr/bin/env node
// persistence-literature.mjs — literature status of the post-withdrawal persistence battery
// (T2 of runs/HANDOFF-2026-09-25.md). Pre-registration:
// runs/PERSISTENCE-BATTERY-LITERATURE-2026-09-25.prereg.json (committed with this file, before
// the first request).
//   node tools/persistence-literature.mjs fetch    run every registered query (E-utilities +
//                                                  Europe PMC), efetch the screen set; cache all
//   node tools/persistence-literature.mjs sheet    write the screen sheet (titles + abstracts) to
//                                                  runs/_handoff-cache/persistence/screen-sheet.txt
//   node tools/persistence-literature.mjs build    offline: (re)write the results JSON, keeping any
//                                                  screening labels/quotes already in it, and
//                                                  derive each arm's verdict by the registered rule
// Cache (gitignored): runs/_handoff-cache/persistence/<sha256(url)>.{body,meta.json},
// abstract-cache.json (keyed by bare PMID, the shape tools/conflict-check-verify.mjs reads) and
// search-log.jsonl. The output carries no wall-clock time.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CACHE = path.join(ROOT, "runs", "_handoff-cache", "persistence");
const PREREG_PATH = "runs/PERSISTENCE-BATTERY-LITERATURE-2026-09-25.prereg.json";
const OUT = path.join(ROOT, "runs", "PERSISTENCE-BATTERY-LITERATURE-2026-09-25.json");
const prereg = JSON.parse(fs.readFileSync(path.join(ROOT, PREREG_PATH), "utf8"));
const BUDGET = prereg.hosts.budget;
const GAP_MS = { "eutils.ncbi.nlm.nih.gov": 2500, "www.ebi.ac.uk": 1000 };
const TOOL = "akathisia-research-program";
const EPMC_IMG = /PET|SPECT|tomograph|imaging|raclopride|DOPA|spiperone|fallypride|transporter|receptor/i;
const EPMC_POP = /akathisia|tardive|withdrawal|dyskinesia/i;
const LABELS = new Set(["IN_TARGET", "ACUTE_AKATHISIA_IMAGING", "ANALOGUE", "OFF_TOPIC"]);

const qs = (o) => new URLSearchParams(o).toString();
const EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils";
const urls = {
  esearch: (term) => `${EU}/esearch.fcgi?${qs({ db: "pubmed", term, retmax: "200", retmode: "json", tool: TOOL })}`,
  efetch: (ids) => `${EU}/efetch.fcgi?${qs({ db: "pubmed", id: ids.join(","), rettype: "abstract", retmode: "xml", tool: TOOL })}`,
  epmc: (query) => `https://www.ebi.ac.uk/europepmc/webservices/rest/search?${qs({ query, format: "json", resultType: "lite", pageSize: "100" })}`,
};

// ---------- cache + network (same discipline as tools/archaeology.mjs) ----------
const keyOf = (url) => crypto.createHash("sha256").update(url).digest("hex");
function readCached(url) {
  const k = keyOf(url), bp = path.join(CACHE, `${k}.body`), mp = path.join(CACHE, `${k}.meta.json`);
  if (!fs.existsSync(bp) || !fs.existsSync(mp)) return null;
  return { key: k, body: fs.readFileSync(bp, "utf8"), meta: JSON.parse(fs.readFileSync(mp, "utf8")) };
}
const COUNTER = path.join(CACHE, "request-count.json");
const counts = () => (fs.existsSync(COUNTER) ? JSON.parse(fs.readFileSync(COUNTER, "utf8")) : {});
const bump = (h) => { const c = counts(); c[h] = (c[h] || 0) + 1; fs.writeFileSync(COUNTER, JSON.stringify(c, null, 2)); return c[h]; };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const lastAt = {};
let OFFLINE = true;
async function get(url) {
  const hit = readCached(url);
  if (hit) return hit;
  if (OFFLINE) throw new Error(`not cached (run fetch first): ${url.slice(0, 120)}`);
  const host = new URL(url).host;
  let status = 0, body = "", attempts = 0;
  for (let i = 0; i <= 4; i++) {
    if ((counts()[host] || 0) >= BUDGET[host]) throw new Error(`request budget exhausted for ${host} (${BUDGET[host]})`);
    const wait = (lastAt[host] || 0) + GAP_MS[host] - Date.now();
    if (wait > 0) await sleep(wait);
    lastAt[host] = Date.now(); attempts++;
    const n = bump(host);
    try { const r = await fetch(url, { headers: { "User-Agent": `${TOOL} (research; no PII)` } }); status = r.status; body = await r.text(); }
    catch (e) { status = -1; body = String(e); }
    console.log(`  [${host} #${n}] ${status} ${url.slice(0, 110)}`);
    if ((status === 429 || status >= 500 || status === -1) && i < 4) { await sleep(2000 * 2 ** i); continue; }
    break;
  }
  const k = keyOf(url);
  fs.writeFileSync(path.join(CACHE, `${k}.body`), body);
  fs.writeFileSync(path.join(CACHE, `${k}.meta.json`), JSON.stringify({ url, host, status, attempts }, null, 2));
  return { key: k, body, meta: { url, host, status, attempts } };
}

// ---------- PubMed XML (parsing as in runs/_handoff-cache/build-abstract-cache.mjs) ----------
function pick(block, tag) {
  const m = block.match(new RegExp(`<${tag}>[\\s\\S]*?</${tag}>`));
  return m ? m[0].replace(new RegExp(`<${tag}>|</${tag}>`, "g"), "").trim() : "";
}
function decodeEntities(s) {
  return s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&nbsp;/g, " ")
    .replace(/&#x([0-9a-fA-F]+);/g, (_, h) => String.fromCodePoint(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(Number(d))).replace(/&amp;/g, "&");
}
function parsePubmed(xml) {
  const out = {};
  for (const b of xml.split(/<PubmedArticle>/).slice(1)) {
    const pmid = (b.match(/<PMID[^>]*>(\d+)<\/PMID>/) || [])[1] ?? "";
    const title = decodeEntities(pick(b, "ArticleTitle").replace(/<[^>]+>/g, ""));
    const ym = b.match(/<PubDate>[\s\S]*?<Year>(\d{4})<\/Year>/) || b.match(/<PubDate>\s*<MedlineDate>[^]*?(\d{4})/);
    const abs = [...b.matchAll(/<AbstractText([^>]*)>([\s\S]*?)<\/AbstractText>/g)].map((m) => m[2]);
    out[pmid] = { pmid, title, year: ym ? Number(ym[1]) : null,
      abstract: decodeEntities(abs.join(" ").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim()),
      pubtypes: [...b.matchAll(/<PublicationType[^>]*>([\s\S]*?)<\/PublicationType>/g)].map((m) => m[1].replace(/<[^>]+>/g, "").trim()) };
  }
  return out;
}

// ---------- the walk ----------
async function walk() {
  const arms = [], log = [];
  for (const [id, arm] of Object.entries(prereg.arms)) {
    const queries = [];
    for (const q of arm.queries) {
      const r = await get(urls.esearch(q)); const j = JSON.parse(r.body);
      const ids = j.esearchresult?.idlist ?? [];
      queries.push({ host: "pubmed", query: q, count: Number(j.esearchresult?.count ?? 0), returned: ids.length, ids, cache_key: r.key });
      log.push({ arm: id, host: "pubmed", query: q, count: Number(j.esearchresult?.count ?? 0), returned: ids.length, cache_key: r.key });
    }
    for (const q of arm.queries) {
      const r = await get(urls.epmc(q)); const j = JSON.parse(r.body);
      const res = j.resultList?.result ?? [];
      const extra = res.filter((x) => x.pmid && EPMC_IMG.test(x.title || "") && EPMC_POP.test(x.title || "")).map((x) => x.pmid);
      queries.push({ host: "europepmc", query: q, count: j.hitCount ?? null, returned: res.length, title_filter_pmids: extra, cache_key: r.key });
      log.push({ arm: id, host: "europepmc", query: q, count: j.hitCount ?? null, returned: res.length, cache_key: r.key });
    }
    const pub = new Set(queries.filter((q) => q.host === "pubmed").flatMap((q) => q.ids));
    const epmcExtra = [...new Set(queries.filter((q) => q.host === "europepmc").flatMap((q) => q.title_filter_pmids))].filter((p) => !pub.has(p));
    arms.push({ id, label: arm.label, queries, pmids: [...pub, ...epmcExtra].sort((a, b) => a - b), epmc_extra: epmcExtra.sort((a, b) => a - b) });
  }
  const all = [...new Set(arms.flatMap((a) => a.pmids))].sort((a, b) => a - b);
  const abstracts = {}; const fetches = [];
  for (let i = 0; i < all.length; i += 200) {
    const r = await get(urls.efetch(all.slice(i, i + 200)));
    Object.assign(abstracts, parsePubmed(r.body)); fetches.push({ n: Math.min(200, all.length - i), cache_key: r.key });
  }
  return { arms, log, abstracts, all, fetches };
}

function sheet(w) {
  const L = [];
  for (const pmid of w.all) {
    const r = w.abstracts[pmid] || {};
    const inArms = w.arms.filter((a) => a.pmids.includes(pmid)).map((a) => a.id).join("");
    L.push(`=== PMID ${pmid} [arms ${inArms}] ${r.year ?? "?"} | ${r.title ?? "(no record)"}`, r.abstract || "(no abstract)", "");
  }
  return L.join("\n");
}

function build(w) {
  const blind = new Set(Object.keys(JSON.parse(fs.readFileSync(path.join(ROOT, "blind", "evidence", "index.json"), "utf8"))));
  const prev = fs.existsSync(OUT) ? JSON.parse(fs.readFileSync(OUT, "utf8")) : null;
  const prevLab = new Map((prev?.arms || []).flatMap((a) => a.studies.map((s) => [`${a.id}:${s.pmid}`, s])));
  const dist = {};
  const arms = w.arms.map((a) => {
    const studies = a.pmids.map((p) => {
      const r = w.abstracts[p] || {}; const old = prevLab.get(`${a.id}:PMID:${p}`) || {};
      return { pmid: `PMID:${p}`, title: r.title ?? null, year: r.year ?? null, has_abstract: !!r.abstract,
        pre2011: r.year == null ? null : r.year < 2011, in_blind_corpus: blind.has(`PMID:${p}`),
        via: a.epmc_extra.includes(p) ? "europepmc-title-filter" : "pubmed",
        label: old.label ?? null, quote: old.quote ?? null, note: old.note ?? null };
    });
    const bad = studies.filter((s) => s.label !== null && !LABELS.has(s.label));
    if (bad.length) throw new Error(`arm ${a.id}: invalid labels ${bad.map((s) => s.pmid).join(",")}`);
    const unscreened = studies.filter((s) => s.label === null).length;
    const n = (l) => studies.filter((s) => s.label === l).length;
    const verdict = unscreened ? "PENDING_SCREEN" : n("IN_TARGET") ? "TESTED" : n("ACUTE_AKATHISIA_IMAGING") + n("ANALOGUE") ? "ANALOGUE_ONLY" : "UNTESTED";
    dist[verdict] = (dist[verdict] || 0) + 1;
    return { id: a.id, label: a.label, verdict, queries: a.queries.map(({ ids, ...q }) => q),
      screened: studies.length - unscreened, unscreened,
      label_counts: Object.fromEntries([...LABELS].map((l) => [l, n(l)])), studies };
  });
  return { schema: "akasynth/persistence-literature/v1", prereg: PREREG_PATH,
    experiment: "registry/experiments/post-withdrawal-persistence-battery.json",
    screener: prereg.screening.who, decision_rule: prereg.decision_rule,
    requests: { pubmed_esearch: w.arms.reduce((s, a) => s + a.queries.filter((q) => q.host === "pubmed").length, 0),
      europepmc_search: w.arms.reduce((s, a) => s + a.queries.filter((q) => q.host === "europepmc").length, 0), efetch: w.fetches.length },
    distinct_records_screened: w.all.length, arms, verdict_distribution: dist };
}

const mode = process.argv[2];
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  fs.mkdirSync(CACHE, { recursive: true });
  if (!["fetch", "sheet", "build"].includes(mode)) { console.error("usage: node tools/persistence-literature.mjs fetch|sheet|build"); process.exit(2); }
  OFFLINE = mode !== "fetch";
  const w = await walk();
  fs.writeFileSync(path.join(CACHE, "abstract-cache.json"), JSON.stringify(w.abstracts, null, 2));
  fs.writeFileSync(path.join(CACHE, "search-log.jsonl"), w.log.map((x) => JSON.stringify(x)).join("\n") + "\n");
  if (mode === "fetch") console.log(`fetch complete: ${w.all.length} distinct PMIDs; counter ${JSON.stringify(counts())}`);
  if (mode === "sheet") { fs.writeFileSync(path.join(CACHE, "screen-sheet.txt"), sheet(w)); console.log(`sheet: ${w.all.length} records -> runs/_handoff-cache/persistence/screen-sheet.txt`); }
  if (mode === "build") {
    const out = build(w);
    fs.writeFileSync(OUT, JSON.stringify(out, null, 2) + "\n");
    console.log(`build: ${out.arms.map((a) => `arm ${a.id} ${a.verdict} (screened ${a.screened}/${a.studies.length})`).join("; ")}`);
  }
}
