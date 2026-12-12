#!/usr/bin/env node
// t2-mechanisms.mjs — literature search for the three mechanism families absent from the main
// arm (T2 of runs/HANDOFF-2026-10-01.md): striatal mu-opioid / striosomal signalling, adenosine
// A2A-D2 interaction incl. its iron dependence, and corticostriatal synaptic plasticity as a
// maintenance mechanism.
//
//   node tools/t2-mechanisms.mjs fetch    run every query (E-utilities + Europe PMC), efetch all
//                                         retrieved PMIDs, cache everything, write the title sheet
//   node tools/t2-mechanisms.mjs sheet    offline: write the abstract sheet for the PMIDs listed in
//                                         runs/_handoff-cache/t2/keep.json ({F1:[...],F2:[...]})
//
// This tool only retrieves and formats. It derives no verdict and writes nothing into models/ —
// every edge is authored by hand from the sheet and grounded separately by tools/ground.mjs.
// Cache (gitignored): runs/_handoff-cache/t2/<sha256(url)>.{body,meta.json}, search-log.jsonl,
// request-count.json. Rate limits per COMMON RULES v3.1 rule 4. No wall-clock time in any output.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CACHE = path.join(ROOT, "runs", "_handoff-cache", "t2");
const LOG = path.join(CACHE, "search-log.jsonl");
const COUNTER = path.join(CACHE, "request-count.json");
const TOOL = "akathisia-research-program";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// ---------------------------------------------------------------- queries ---
// Two per family are failure-phrased (they would surface a null or a reversal).
const FAMILIES = [
  {
    id: "F1",
    label: "striatal mu-opioid / striosomal signalling",
    queries: [
      "akathisia AND (opioid OR \"mu-opioid\")",
      "striosome AND striatum AND dopamine",
      "\"mu-opioid receptor\" AND striatum AND (restlessness OR locomotion)",
      "akathisia AND \"opioid withdrawal\" AND restlessness",
      "striosomal AND (movement disorder OR dystonia OR dyskinesia)",
      "\"restless legs\" AND opioid AND randomized",
      "akathisia AND (naloxone OR naltrexone)",
      "opioid antagonist AND striatum AND no effect AND locomotor",
    ],
  },
  {
    id: "F2",
    label: "adenosine A2A-D2 interaction and its iron dependence",
    queries: [
      "adenosine A2A receptor AND dopamine D2 receptor AND heteromer",
      "adenosine A2A antagonist AND (dyskinesia OR extrapyramidal)",
      "istradefylline AND (akathisia OR restlessness OR impulse)",
      "caffeine AND akathisia",
      "brain iron deficiency AND adenosine receptor AND striatum",
      "adenosine A2A receptor AND antipsychotic AND catalepsy",
      "adenosine A2A antagonist AND randomized AND no significant difference",
      "caffeine AND \"restless legs\" AND worsening",
    ],
  },
  {
    id: "F3",
    label: "corticostriatal synaptic plasticity as a maintenance mechanism",
    queries: [
      "corticostriatal AND \"long-term potentiation\" AND dopamine depletion",
      "synaptic plasticity AND tardive dyskinesia AND striatum",
      "antipsychotic AND corticostriatal AND synaptic plasticity",
      "CaMKII AND striatum AND (haloperidol OR antipsychotic)",
      "GluN2B AND striatum AND (dyskinesia OR plasticity)",
      "dendritic spine AND striatum AND antipsychotic AND withdrawal",
      "corticostriatal plasticity AND reversible AND withdrawal",
      "metaplasticity AND basal ganglia AND movement disorder",
    ],
  },
];

// ------------------------------------------------------------------ cache ---
fs.mkdirSync(CACHE, { recursive: true });
const key = (url) => crypto.createHash("sha256").update(url).digest("hex");
const counts = () => (fs.existsSync(COUNTER) ? JSON.parse(fs.readFileSync(COUNTER, "utf8")) : {});
const bump = (h) => {
  const c = counts();
  c[h] = (c[h] || 0) + 1;
  fs.writeFileSync(COUNTER, JSON.stringify(c, null, 2));
  return c[h];
};

async function get(url, pace) {
  const k = key(url);
  const bodyPath = path.join(CACHE, `${k}.body`);
  if (fs.existsSync(bodyPath)) return { body: fs.readFileSync(bodyPath, "utf8"), cached: true, status: 200 };
  const host = new URL(url).host;
  let status = 0, body = "", attempts = 0;
  for (let i = 0; i < 4; i++) {
    attempts++;
    await sleep(pace);
    bump(host);
    const r = await fetch(url, { headers: { "User-Agent": TOOL } });
    status = r.status;
    body = await r.text();
    if (status === 200) break;
    if (status !== 429 && status < 500) break;
    await sleep(pace * (i + 2));
  }
  fs.writeFileSync(bodyPath, body);
  fs.writeFileSync(path.join(CACHE, `${k}.meta.json`), JSON.stringify({ url, host, status, attempts }, null, 2));
  return { body, cached: false, status };
}

const EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils";
const pubmed = (term) => `${EUTILS}/esearch.fcgi?db=pubmed&retmode=json&retmax=40&tool=${TOOL}&term=${encodeURIComponent(term)}`;
const europepmc = (term) => `https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=40&query=${encodeURIComponent(term)}`;
const efetch = (ids) => `${EUTILS}/efetch.fcgi?db=pubmed&retmode=xml&tool=${TOOL}&id=${ids.join(",")}`;

// ----------------------------------------------------------------- parsing ---
const ENT = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", "#39": "'", nbsp: " " };
// Numeric entities come in decimal (&#8217;) and hex (&#x2019;) forms; a decoder that assumes
// decimal turns every hex entity into NUL, which silently corrupts titles and abstracts.
const decode = (s) => String(s).replace(/&(#?[xX]?\w+);/g, (m, e) => {
  if (ENT[e] !== undefined) return ENT[e];
  if (e[0] !== "#") return m;
  const n = /^#[xX]/.test(e) ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
  return Number.isFinite(n) && n > 0 ? String.fromCodePoint(n) : m;
});
const pick = (b, tag) => { const m = b.match(new RegExp(`<${tag}[^>]*>([\\s\\S]*?)</${tag}>`)); return m ? m[1] : ""; };
const strip = (s) => decode(String(s).replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim());

function parseArticles(xml) {
  const out = {};
  for (const m of xml.matchAll(/<PubmedArticle>([\s\S]*?)<\/PubmedArticle>/g)) {
    const b = m[1];
    const pmid = pick(b, "PMID").replace(/<[^>]+>/g, "").trim();
    if (!pmid) continue;
    const ym = b.match(/<PubDate>[\s\S]*?<Year>(\d{4})<\/Year>/) || b.match(/<ArticleDate[^>]*>[\s\S]*?<Year>(\d{4})<\/Year>/);
    const abs = [...b.matchAll(/<AbstractText[^>]*>([\s\S]*?)<\/AbstractText>/g)].map((x) => x[1]);
    out[pmid] = {
      pmid,
      title: strip(pick(b, "ArticleTitle")),
      year: ym ? Number(ym[1]) : null,
      abstract: strip(abs.join(" ")),
      pubtypes: [...b.matchAll(/<PublicationType[^>]*>([\s\S]*?)<\/PublicationType>/g)].map((x) => strip(x[1])),
    };
  }
  return out;
}

// -------------------------------------------------------------------- run ---
async function fetchAll() {
  const log = [], perFamily = {};
  for (const f of FAMILIES) {
    const ids = new Set();
    for (const q of f.queries) {
      const a = await get(pubmed(q), 2600);
      let pm = [];
      try { pm = JSON.parse(a.body).esearchresult?.idlist ?? []; } catch { pm = []; }
      pm.forEach((p) => ids.add(String(p)));
      log.push({ family: f.id, host: "eutils", query: q, status: a.status, hits: pm.length, cached: a.cached });

      const b = await get(europepmc(q), 1100);
      let ep = [];
      try { ep = (JSON.parse(b.body).resultList?.result ?? []).filter((r) => r.pmid).map((r) => String(r.pmid)); } catch { ep = []; }
      ep.forEach((p) => ids.add(p));
      log.push({ family: f.id, host: "europepmc", query: q, status: b.status, hits: ep.length, cached: b.cached });
    }
    perFamily[f.id] = [...ids].sort((x, y) => Number(x) - Number(y));
  }

  const all = [...new Set(Object.values(perFamily).flat())];
  const recs = {};
  for (let i = 0; i < all.length; i += 200) {
    const r = await get(efetch(all.slice(i, i + 200)), 2600);
    Object.assign(recs, parseArticles(r.body));
  }

  fs.writeFileSync(LOG, log.map((x) => JSON.stringify(x)).join("\n") + "\n");
  fs.writeFileSync(path.join(CACHE, "retrieved.json"), JSON.stringify(perFamily, null, 2));
  fs.writeFileSync(path.join(CACHE, "records.json"), JSON.stringify(recs, null, 2));

  const L = [];
  for (const f of FAMILIES) {
    L.push(`##### ${f.id} — ${f.label} (${perFamily[f.id].length} retrieved)`);
    for (const p of perFamily[f.id]) {
      const r = recs[p] || {};
      L.push(`${p} | ${r.year ?? "?"} | ${r.abstract ? "A" : "-"} | ${r.title ?? "(no record)"}`);
    }
    L.push("");
  }
  fs.writeFileSync(path.join(CACHE, "title-sheet.txt"), L.join("\n"));
  console.log(`fetch: ${log.length} searches; ${all.length} distinct records; per family ${JSON.stringify(Object.fromEntries(Object.entries(perFamily).map(([k, v]) => [k, v.length])))}; counter ${JSON.stringify(counts())}`);
}

function sheet() {
  const recs = JSON.parse(fs.readFileSync(path.join(CACHE, "records.json"), "utf8"));
  const keep = JSON.parse(fs.readFileSync(path.join(CACHE, "keep.json"), "utf8"));
  const L = [];
  let n = 0;
  for (const f of FAMILIES) {
    const ids = (keep[f.id] ?? []).map(String);
    L.push(`##### ${f.id} — ${f.label} (${ids.length} kept)`);
    for (const p of ids) {
      const r = recs[p] || {};
      L.push(`=== ${f.id} PMID ${p} | ${r.year ?? "?"} | ${(r.pubtypes || []).join("; ")} | ${r.title ?? "(no record)"}`, r.abstract || "(no abstract)", "");
      n++;
    }
  }
  fs.writeFileSync(path.join(CACHE, "abstract-sheet.txt"), L.join("\n"));
  console.log(`sheet: ${n} records written to runs/_handoff-cache/t2/abstract-sheet.txt`);
}

const cmd = process.argv[2];
if (cmd === "fetch") await fetchAll();
else if (cmd === "sheet") sheet();
else { console.error("usage: node tools/t2-mechanisms.mjs fetch|sheet"); process.exit(1); }
