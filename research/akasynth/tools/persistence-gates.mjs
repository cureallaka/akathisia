#!/usr/bin/env node
// persistence-gates.mjs — pre-registered grounding of the candidate persistence gates C6-C12
// (T1 of runs/HANDOFF-2026-10-01.md). Pre-registration:
// runs/PERSISTENCE-GATES-2026-10-01.prereg.json (committed with this file, before the first request).
//   node tools/persistence-gates.mjs fetch    run every registered query (E-utilities + Europe PMC);
//                                             write the search log and the stage-1 title sheet
//   node tools/persistence-gates.mjs efetch   fetch abstracts of the stage-1 survivors listed in
//                                             runs/persistence-gates-screen.json (title_kept) into
//                                             runs/_handoff-cache/persistence-gates/all-abstracts.xml
//                                             and write the stage-2 abstract sheet
//   node tools/persistence-gates.mjs build    offline: write runs/PERSISTENCE-GATES-2026-10-01.json
//                                             from the screen file + caches; derive each verdict
//                                             by the registered rule (never typed)
// Cache (gitignored): runs/_handoff-cache/persistence-gates/<sha256(url)>.{body,meta.json}.
// The abstract cache the verifier reads is built from all-abstracts.xml by the copied
// build-abstract-cache.mjs beside it. Outputs carry no wall-clock time.
// Network discipline as tools/persistence-literature.mjs (same pacing, back-off and cache keying).
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CACHE = path.join(ROOT, "runs", "_handoff-cache", "persistence-gates");
const PREREG_PATH = "runs/PERSISTENCE-GATES-2026-10-01.prereg.json";
const SCREEN = path.join(ROOT, "runs", "persistence-gates-screen.json");
const LOG = path.join(ROOT, "runs", "persistence-gates-search-log.jsonl");
const OUT = path.join(ROOT, "runs", "PERSISTENCE-GATES-2026-10-01.json");
const prereg = JSON.parse(fs.readFileSync(path.join(ROOT, PREREG_PATH), "utf8"));
const BUDGET = prereg.hosts.budget;
const GAP_MS = { "eutils.ncbi.nlm.nih.gov": 2500, "www.ebi.ac.uk": 1000 };
const TOOL = "akathisia-research-program";

const TIERS = new Set(["T1", "T2", "T3", "T4", "T5"]);
const EPIS = new Set(["OBSERVED", "INFERRED", "SPECULATIVE", "PREDICTED"]);
const RELS = new Set(["supports", "contradicts"]);
const ANALOGUE = new Set(["tardive-dyskinesia", "restless-legs", "opioid-withdrawal", "ssri-discontinuation"]);
const DOMAINS = new Set(["akathisia", ...ANALOGUE, "other"]);
const HIGH = new Set(["T1", "T2", "T3"]);

const qs = (o) => new URLSearchParams(o).toString();
const EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils";
const urls = {
  esearch: (term) => `${EU}/esearch.fcgi?${qs({ db: "pubmed", term, sort: "relevance", retmax: "40", retmode: "json", tool: TOOL })}`,
  efetch: (ids) => `${EU}/efetch.fcgi?${qs({ db: "pubmed", id: ids.join(","), rettype: "abstract", retmode: "xml", tool: TOOL })}`,
  epmc: (query) => `https://www.ebi.ac.uk/europepmc/webservices/rest/search?${qs({ query, format: "json", resultType: "lite", pageSize: "25" })}`,
};

// ---------- cache + network ----------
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
  if (OFFLINE) throw new Error(`not cached (run fetch/efetch first): ${url.slice(0, 120)}`);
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

// ---------- stage 0: the registered searches ----------
async function search() {
  const arms = [], log = [];
  for (const [id, c] of Object.entries(prereg.candidates)) {
    const queries = [], titles = new Map();
    for (const { q, failure_phrased } of c.queries) {
      const r = await get(urls.esearch(q)); const j = JSON.parse(r.body);
      const ids = j.esearchresult?.idlist ?? [];
      const row = { host: "pubmed", query: q, failure_phrased, count: Number(j.esearchresult?.count ?? 0), returned: ids.length, cache_key: r.key };
      queries.push({ ...row, ids }); log.push({ candidate: id, ...row });
      for (const p of ids) if (!titles.has(p)) titles.set(p, { via: "pubmed" });
    }
    const pub = new Set(titles.keys());
    for (const { q, failure_phrased } of c.queries) {
      const r = await get(urls.epmc(q)); const j = JSON.parse(r.body);
      const res = j.resultList?.result ?? [];
      const extra = res.filter((x) => x.pmid && !pub.has(x.pmid));
      const row = { host: "europepmc", query: q, failure_phrased, count: j.hitCount ?? null, returned: res.length, cache_key: r.key };
      queries.push({ ...row, ids: extra.map((x) => x.pmid) }); log.push({ candidate: id, ...row });
      for (const x of extra) if (!titles.has(x.pmid)) titles.set(x.pmid, { via: "europepmc", title: x.title ?? null, year: x.pubYear ? Number(x.pubYear) : null });
    }
    arms.push({ id, queries, retrieved: [...titles.keys()].sort((a, b) => a - b), titles });
  }
  return { arms, log };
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

// ---------- stage 1 needs titles: efetch every retrieved record (batches of <= 200, cached) ----------
async function titleRecords(w) {
  const need = [...new Set(w.arms.flatMap((a) => a.retrieved))].sort((a, b) => a - b);
  const recs = {}; const fetches = [];
  for (let i = 0; i < need.length; i += 200) {
    const r = await get(urls.efetch(need.slice(i, i + 200)));
    Object.assign(recs, parsePubmed(r.body)); fetches.push({ n: Math.min(200, need.length - i), cache_key: r.key });
  }
  return { recs, fetches, need };
}

function titleSheet(w, recs) {
  const L = [];
  for (const a of w.arms) {
    L.push(`##### ${a.id} — ${prereg.candidates[a.id].claim} (${a.retrieved.length} retrieved)`);
    for (const p of a.retrieved) {
      const r = recs[p] || a.titles.get(p) || {};
      L.push(`${p} | ${r.year ?? "?"} | ${r.abstract ? "A" : "-"} | ${r.title ?? "(no record)"}`);
    }
    L.push("");
  }
  return L.join("\n");
}

function abstractSheet(w, recs, screen) {
  const L = [];
  for (const a of w.arms) {
    const kept = (screen.title_kept?.[a.id] ?? []).map(String);
    L.push(`##### ${a.id} — ${prereg.candidates[a.id].claim} (${kept.length} kept)`);
    for (const p of kept) {
      const r = recs[p] || {};
      L.push(`=== ${a.id} PMID ${p} | ${r.year ?? "?"} | ${(r.pubtypes || []).join("; ")} | ${r.title ?? "(no record)"}`, r.abstract || "(no abstract)", "");
    }
  }
  return L.join("\n");
}

// ---------- build ----------
function build(w, recs, screen) {
  const blind = new Set(Object.keys(JSON.parse(fs.readFileSync(path.join(ROOT, "blind", "evidence", "index.json"), "utf8"))));
  const norm = (s) => String(s).replace(/\s+/g, " ").trim();
  const problems = [];
  const dist = {};
  const arms = w.arms.map((a) => {
    const c = prereg.candidates[a.id];
    const kept = (screen.title_kept?.[a.id] ?? []).map(String);
    for (const p of kept) if (!a.retrieved.includes(p)) problems.push(`${a.id}: title_kept ${p} was not retrieved by ${a.id}'s queries`);
    const studies = (screen.studies?.[a.id] ?? []).map((s) => {
      const p = String(s.pmid).replace(/^PMID:/, ""); const r = recs[p] || {};
      if (!kept.includes(p)) problems.push(`${a.id}/${p}: study not in the stage-2 screened set`);
      if (!TIERS.has(s.tier) || !EPIS.has(s.epistemic) || !RELS.has(s.relation) || !DOMAINS.has(s.domain)) problems.push(`${a.id}/${p}: enum out of range`);
      if (!s.claim) problems.push(`${a.id}/${p}: empty claim`);
      if (s.quote == null || !r.abstract || !norm(r.abstract).includes(norm(s.quote))) problems.push(`${a.id}/${p}: quote missing or not verbatim in the abstract`);
      return { pmid: `PMID:${p}`, pre2011: r.year == null ? null : r.year < 2011, in_blind_corpus: blind.has(`PMID:${p}`),
        claim: s.claim, evidence_id: `PMID:${p}`, tier: s.tier, epistemic: s.epistemic, relation: s.relation, domain: s.domain,
        title: r.title ?? null, year: r.year ?? null, quote: s.quote ?? null, ...(s.note ? { note: s.note } : {}) };
    });
    const sup = studies.filter((s) => s.relation === "supports" && HIGH.has(s.tier) && s.epistemic === "OBSERVED");
    const promoting = sup.filter((s) => s.domain === "akathisia");
    const analogue = sup.filter((s) => ANALOGUE.has(s.domain));
    const falsifier = screen.falsifiers?.[a.id] ?? null;
    let verdict;
    if (promoting.length && falsifier) verdict = "PROMOTED";
    else if (analogue.length) verdict = "ANALOGUE_ONLY";
    else verdict = "UNGROUNDED";
    if (promoting.length && !falsifier) problems.push(`${a.id}: promoting edge but no falsifier stated`);
    dist[verdict] = (dist[verdict] || 0) + 1;
    return { id: a.id, claim: c.claim, must_distinguish: c.must_distinguish, verdict,
      promoting_edges: promoting.map((s) => s.evidence_id),
      analogue_domains: verdict === "ANALOGUE_ONLY" ? [...new Set(analogue.map((s) => s.domain))].sort() : [],
      contradicting_edges: studies.filter((s) => s.relation === "contradicts").map((s) => s.evidence_id),
      queries: a.queries.map(({ ids, ...q }) => q),
      retrieved: a.retrieved.length, title_screen_kept: kept.length,
      screened: kept.map((p) => `PMID:${p}`), falsifier, studies };
  });
  return { out: { schema: "akasynth/persistence-gates/v1", prereg: PREREG_PATH,
    screener: prereg.screening.who, promotion_rule_verbatim: prereg.promotion_rule_verbatim,
    rule_operationalised: prereg.rule_operationalised,
    requests: { pubmed_esearch: w.log.filter((x) => x.host === "pubmed").length, europepmc_search: w.log.filter((x) => x.host === "europepmc").length },
    distinct_records_retrieved: new Set(w.arms.flatMap((a) => a.retrieved)).size,
    distinct_records_screened: new Set(arms.flatMap((a) => a.screened)).size,
    arms, verdict_distribution: dist }, problems };
}

const mode = process.argv[2];
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  fs.mkdirSync(CACHE, { recursive: true });
  if (!["fetch", "efetch", "build"].includes(mode)) { console.error("usage: node tools/persistence-gates.mjs fetch|efetch|build"); process.exit(2); }
  OFFLINE = mode === "build";
  const w = await search();
  writeIfChanged(LOG, w.log.map((x) => JSON.stringify(x)).join("\n") + "\n");
  const { recs, fetches, need } = await titleRecords(w);
  if (mode === "fetch") {
    fs.writeFileSync(path.join(CACHE, "title-sheet.txt"), titleSheet(w, recs));
    console.log(`fetch: ${w.log.length} searches; ${need.length} distinct records retrieved; ${fetches.length} efetch batch(es); counter ${JSON.stringify(counts())}`);
    for (const a of w.arms) console.log(`  ${a.id}: retrieved ${a.retrieved.length}`);
  } else {
    const screen = JSON.parse(fs.readFileSync(SCREEN, "utf8"));
    if (mode === "efetch") {
      // stage-2 abstracts: the stage-1 efetch bodies already hold every retrieved record; the
      // survivors' records are re-serialised from those cached bodies into one all-abstracts.xml
      const kept = new Set(Object.values(screen.title_kept ?? {}).flat().map(String));
      const bodies = fetches.map((f) => fs.readFileSync(path.join(CACHE, `${f.cache_key}.body`), "utf8"));
      const arts = bodies.flatMap((b) => b.split(/<PubmedArticle>/).slice(1).map((x) => x.split(/<\/PubmedArticle>/)[0]))
        .filter((x) => kept.has((x.match(/<PMID[^>]*>(\d+)<\/PMID>/) || [])[1]));
      fs.writeFileSync(path.join(CACHE, "all-abstracts.xml"), `<?xml version="1.0" ?>\n<PubmedArticleSet>\n${arts.map((x) => `<PubmedArticle>${x}</PubmedArticle>`).join("\n")}\n</PubmedArticleSet>\n`);
      fs.writeFileSync(path.join(CACHE, "abstract-sheet.txt"), abstractSheet(w, recs, screen));
      console.log(`efetch: ${kept.size} distinct survivors; ${arts.length} records -> all-abstracts.xml; abstract-sheet.txt written`);
    }
    if (mode === "build") {
      const { out, problems } = build(w, recs, screen);
      const wrote = writeIfChanged(OUT, JSON.stringify(out, null, 2) + "\n");
      console.log(`build${wrote ? "" : " (unchanged)"}: ${out.arms.map((a) => `${a.id} ${a.verdict} (kept ${a.title_screen_kept}/${a.retrieved}, studies ${a.studies.length})`).join("; ")}`);
      console.log(`verdict_distribution: ${JSON.stringify(out.verdict_distribution)}`);
      if (problems.length) { console.log("PROBLEMS:"); for (const p of problems) console.log(`- ${p}`); process.exit(1); }
    }
  }
}
