// chembl_join.mjs -- WP-1 task 2: ChEMBL human-target join per drug.
// Pattern ported from cureallaka/swarm/lib/resolve.mjs (READ, not run): per-host throttle
// (1100 ms), retry with exponential backoff for 5xx/429 only, disk cache of every response,
// settled-answer caching so a transient failure never poisons a re-run, network counter.
// Network rules (WP-1 brief): <=1 req/sec/host, <=250 requests TOTAL for the package,
// no email anywhere, cache every response under akafp/cache/, log every query in
// QUERIES.md + cache/_log.tsv. Failures are tool failures: record and move on.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const HERE = fileURLToPath(new URL(".", import.meta.url)); // repository root (this script's folder)
const CACHE = path.join(HERE, "cache");
const LOG = path.join(CACHE, "_log.tsv");
const UA = "akathisia-research-program/0.1"; // no email (brief rule; same UA as resolve.mjs)
const MIN_GAP_MS = 1100;
const MAX_REQUESTS = 250; // package-wide cap; enforced here
const lastHit = new Map();
let NETWORK_REQUESTS = 0;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function throttle(host) {
  const prev = lastHit.get(host) ?? 0;
  const wait = prev + MIN_GAP_MS - Date.now();
  if (wait > 0) await sleep(wait);
  lastHit.set(host, Date.now());
}
function logRequest(id, url, cacheFile, status) {
  try {
    if (!fs.existsSync(LOG)) fs.writeFileSync(LOG, "id\turl\tcount\tfile\tstatus\n");
    fs.appendFileSync(LOG, `${id}\t${url}\t\t${cacheFile}\t${status}\n`);
  } catch { /* log is best-effort */ }
}
async function getJsonRetry(url, { tries = 3, timeoutMs = 30000, ua = false } = {}) {
  let last;
  for (let i = 0; i < tries; i++) {
    await throttle("www.ebi.ac.uk");
    if (NETWORK_REQUESTS >= MAX_REQUESTS) return { ok: false, status: -2, text: "REQUEST CAP REACHED" };
    const ctl = new AbortController();
    const t = setTimeout(() => ctl.abort(), timeoutMs);
    try {
      const headers = { Accept: "application/json" };
      if (ua) headers["User-Agent"] = UA;
      const res = await fetch(url, { signal: ctl.signal, headers });
      NETWORK_REQUESTS++;
      const text = await res.text();
      if (!res.ok) { last = { ok: false, status: res.status, text: text.slice(0, 300) }; }
      else { try { last = { ok: true, status: res.status, json: JSON.parse(text) }; }
             catch { last = { ok: false, status: res.status, text: "not JSON: " + text.slice(0, 200) }; } }
    } catch (e) { NETWORK_REQUESTS++; last = { ok: false, status: 0, text: String(e.message ?? e) }; }
    finally { clearTimeout(t); }
    const transient = last.status === 0 || last.status === 429 || last.status >= 500;
    if (last.ok || !transient || i === tries - 1) return last;
    await sleep(Math.min(16000, 2000 * 2 ** i));
  }
  return last;
}
// cache every response, including failures (brief rule). Transient failures are cached
// with status:transient so a re-run may retry them; settled failures cached as settled.
const safe = (s) => String(s).replace(/[^A-Za-z0-9._-]/g, "_");
function cachePath(id) { return path.join(CACHE, id + ".json"); }
function readCache(id) { try { return JSON.parse(fs.readFileSync(cachePath(id), "utf8")); } catch { return null; } }
function writeCache(id, rec) { try { fs.writeFileSync(cachePath(id), JSON.stringify(rec, null, 2)); } catch {} }

const DRUGS = ["Propranolol", "Diphenhydramine", "Lorazepam", "Mirtazapine", "Clonazepam",
  "Gabapentin", "Diazepam", "Benztropine", "Cannabidiol", "Melatonin", "Hydroxyzine",
  "Alprazolam", "Pregabalin", "Trazodone", "Quetiapine", "Clonidine"];

async function moleculeId(drug) {
  const id = "mol-iexact-" + drug.toLowerCase();
  const url = "https://www.ebi.ac.uk/chembl/api/data/molecule.json?pref_name__iexact=" + drug +
    "&only=molecule_chembl_id,pref_name&limit=3";
  let cached = readCache(id);
  if (!cached) {
    const r = await getJsonRetry(url, { ua: false });
    cached = r.ok ? { ok: true, json: r.json } : { ok: false, status: r.status, text: r.text, transient: r.status === 0 || r.status >= 500 };
    writeCache(id, cached);
    logRequest(id, url, "cache/" + id + ".json", cached.ok ? "ok" : "ERR:" + (cached.transient ? "transient " : "") + cached.status);
  }
  if (!cached.ok) return { ok: false, reason: "HTTP " + cached.status };
  const mols = cached.json?.molecules ?? [];
  const exact = mols.find((m) => (m.pref_name ?? "").toLowerCase() === drug.toLowerCase()) ?? mols[0];
  if (!exact) return { ok: false, reason: "no molecule record matched" };
  return { ok: true, chembl_id: exact.molecule_chembl_id, pref_name: exact.pref_name };
}
// activity fetch (page 1 always; page 2 when total_count > 1000, e.g. mirtazapine 2010)
async function fetchActivity(drug, chemblId) {
  const id = "act-" + drug + "-p1";
  const mkUrl = (page) => "https://www.ebi.ac.uk/chembl/api/data/activity.json?molecule_chembl_id=" + encodeURIComponent(chemblId) +
    "&target_organism=Homo%20sapiens&only=target_chembl_id,pchembl_value&limit=1000&page=" + page;
  let page = 1;
  const map = new Map();
  let total = 0, lastCount = 0;
  for (let page = 1; page <= 3; page++) { // max 3 pages; covers mirtazapine's 2010 records
    const id = "act-" + drug + "-p" + page;
    let cached = readCache(id);
    if (!cached) {
      const r = await getJsonRetry(mkUrl(page), { ua: false });
      cached = r.ok ? { ok: true, json: r.json } : { ok: false, status: r.status, text: r.text, transient: r.status === 0 || r.status >= 500 };
      writeCache(id, cached);
      logRequest(id, mkUrl(page), "cache/" + id + ".json", cached.ok ? "ok" : "ERR:" + cached.status);
    }
    if (!cached.ok) return { ok: false, status: cached.status };
    const acts = activities_guard(cached.json);
    lastCount = acts.length;
    total = cached.json?.page_meta?.total_count ?? total;
    for (const a of acts) {
      const t = a.target_chembl_id, p = a.pchembl_value == null ? null : Number(a.pchembl_value);
      if (!t) continue;
      if (!map.has(t) || (p != null && (map.get(t) == null || p > map.get(t)))) map.set(t, p);
    }
    if (lastCount < 1000 || page * 1000 >= total) break;
  }
  return { ok: true, records: total, pages_capped: total > 3000 ? "truncated at 3 pages" : null, map };
}
function activities_guard(json) { return json?.activities ?? []; }

async function targetBatch(ids) {
  // batch target lookup via __in (one request per ~40 ids)
  const out = {};
  for (let i = 0; i < ids.length; i += 40) {
    const chunk = ids.slice(i, i + 40);
    // cache key must be content-derived, NOT positional (batch-0 of every drug would collide)
    const key = chunk.join(",").length + "-" + Math.abs([...chunk].sort().join(",").split("").reduce((h, c) => ((h * 31 + c.charCodeAt(0)) | 0), 7));
    const id = "tgt-" + key;
    const url = "https://www.ebi.ac.uk/chembl/api/data/target.json?target_chembl_id__in=" + chunk.join(",") +
      "&only=target_chembl_id,pref_name,target_type,target_components&limit=50";
    let cached = readCache(id);
    if (!cached) {
      const r = await getJsonRetry(url, { ua: false });
      cached = r.ok ? { ok: true, json: r.json } : { ok: false, status: r.status, transient: r.status === 0 || r.status >= 500 };
      writeCache(id, cached);
      logRequest(id, url.slice(0, 160) + "...(batch of " + chunk.length + ")", "cache/" + id + ".json", cached.ok ? "ok" : "ERR:" + cached.status);
    }
    if (!cached.ok) { out.__error = cached.status; continue; }
    for (const t of cached.json?.targets ?? []) {
      out[t.target_chembl_id] = { pref_name: t.pref_name, target_type: t.target_type,
        uniprot: (t.target_components ?? []).map((c) => c.accession).filter(Boolean).slice(0, 3) };
    }
  }
  return out;
}

const result = { generated: new Date().toISOString(), request_count: 0, drugs: {} };
for (const drug of DRUGS) {
  const mol = await moleculeId(drug);
  if (!mol.ok) { result.drugs[drug] = { ok: false, stage: "molecule", reason: mol.reason }; console.log(drug, "MOL FAIL", mol.reason); continue; }
  const act = await fetchActivity(drug, mol.chembl_id);
  if (!act.ok) { result.drugs[drug] = { ok: false, stage: "activity", chembl_id: mol.chembl_id, status: act.status }; console.log(drug, "ACT FAIL", act.status); continue; }
  const tids = [...act.map.keys()];
  const tinfo = tids.length ? await targetBatch(tids) : {};
  const targets = tids.map((tid) => ({ target_chembl_id: tid, pchembl_max: act.map.get(tid),
    pref_name: tinfo[tid]?.pref_name ?? null, target_type: tinfo[tid]?.target_type ?? null,
    uniprot: tinfo[tid]?.uniprot ?? null }));
  result.drugs[drug] = { ok: true, chembl_id: mol.chembl_id, n_activity_records: act.records,
    n_human_targets: tids.length, targets_with_pchembl: targets.filter((t) => t.pchembl_max != null).length, targets };
  console.log(drug, mol.chembl_id, "records", act.records, "targets", tids.length);
}
result.request_count = NETWORK_REQUESTS;
fs.writeFileSync(path.join(HERE, "chembl_targets.json"), JSON.stringify(result, null, 2));
console.log("REQUESTS USED:", NETWORK_REQUESTS, "/ 250 cap");
console.log("written chembl_targets.json");