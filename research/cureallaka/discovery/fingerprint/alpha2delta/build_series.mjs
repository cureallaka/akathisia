// build_series.mjs -- T4 / WP-2: rebuild the alpha2delta-1 chemical series from public data.
//
// The series stalled on an "author-label crosswalk" believed to exist only in a paywalled table.
// ChEMBL curates papers compound by compound and stores the label each paper used
// (compound_record.compound_key) with every activity and its assay description. This script asks
// whether that curation contains the crosswalk.
//
// Hosts: NCBI E-utilities (<= 1 request / 2.5 s, tool=akathisia-research-program, no email) and
// ChEMBL (<= 1 request / s). Every response body is cached under the gitignored .cache/ keyed by a
// sha256 of the full URL, so a re-run costs zero requests. Budget for this task: <= 60 requests.
//
// Usage:
//   node alpha2delta/build_series.mjs            fetch what is missing, then write series-v1.json
//   node alpha2delta/build_series.mjs --check    re-find every author label and assay description
//                                                in a cached response; exit 1 on any miss
// Output carries no wall-clock timestamp (COMMON RULES rule 8).
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(fileURLToPath(new URL(".", import.meta.url)), "..");
const CACHE = path.join(ROOT, ".cache/http");
const OUT = path.join(ROOT, "alpha2delta/series-v1.json");
const CHECK = process.argv.includes("--check");
const UA = "akathisia-research-program/0.1";
const EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils";
const CHEMBL = "https://www.ebi.ac.uk/chembl/api/data";
const TOOL = "tool=akathisia-research-program";
const GAP = { "eutils.ncbi.nlm.nih.gov": 2500, "www.ebi.ac.uk": 1000 };
const BUDGET = 60;

fs.mkdirSync(CACHE, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const cachePath = (url) => path.join(CACHE, crypto.createHash("sha256").update(url).digest("hex") + ".json");
const lastHit = new Map();
let requests = 0;
const failures = [];

async function get(url, { json = true } = {}) {
  const cp = cachePath(url);
  if (fs.existsSync(cp)) {
    const rec = JSON.parse(fs.readFileSync(cp, "utf8"));
    return rec.ok ? rec.body : null;
  }
  if (CHECK) throw new Error("--check must not reach the network; missing cached response for " + url);
  const host = new URL(url).host;
  if (!(host in GAP)) throw new Error("host not allowed here: " + host);
  if (requests >= BUDGET) throw new Error("task request budget (" + BUDGET + ") exhausted");
  for (let attempt = 0; ; attempt++) {
    const prev = lastHit.get(host) ?? 0;
    const wait = prev + GAP[host] - Date.now();
    if (wait > 0) await sleep(wait);
    lastHit.set(host, Date.now());
    requests++;
    let status = 0, body = null, err = null;
    try {
      const res = await fetch(url, { headers: { "User-Agent": UA } });
      status = res.status;
      const text = await res.text();
      if (res.ok) body = json ? JSON.parse(text) : text;
    } catch (e) { err = String(e.message ?? e); }
    if (body !== null) { fs.writeFileSync(cp, JSON.stringify({ url, status, ok: true, body })); return body; }
    if ((status === 429 || status >= 500 || err) && attempt < 4 && requests < BUDGET) { await sleep(GAP[host] * 2 ** attempt); continue; }
    fs.writeFileSync(cp, JSON.stringify({ url, status, ok: false, error: err }));
    failures.push({ url, status, error: err });
    return null;
  }
}

// ---- step 1: E-utilities -----------------------------------------------------------------
const QUERIES = {
  author_year: "Lebsack[au] AND 2004[dp]",
  subject: '(alpha2delta OR "alpha 2 delta" OR "alpha-2-delta") AND (triazolophthalazine OR "triazolo[3,4-a]phthalazine")',
};
const searches = {};
for (const [k, term] of Object.entries(QUERIES)) {
  const r = await get(`${EUTILS}/esearch.fcgi?db=pubmed&retmode=json&${TOOL}&term=${encodeURIComponent(term)}`);
  searches[k] = { term, count: r?.esearchresult?.count ?? null, pmids: r?.esearchresult?.idlist ?? [] };
}
const pmids = [...new Set(Object.values(searches).flatMap((s) => s.pmids))].sort();
const papers = [];
for (const pmid of pmids) {
  const r = await get(`${EUTILS}/esummary.fcgi?db=pubmed&retmode=json&${TOOL}&id=${pmid}`);
  const d = r?.result?.[pmid];
  papers.push({ pmid, title: d?.title ?? null, journal: d?.fulljournalname ?? null,
    volume: d?.volume ?? null, pages: d?.pages ?? null, pubdate: d?.pubdate ?? null,
    authors: (d?.authors ?? []).map((a) => a.name) });
}

// ---- step 2: ChEMBL's curation of those documents ----------------------------------------
const documents = [];
for (const p of papers) {
  const d = await get(`${CHEMBL}/document.json?pubmed_id=${p.pmid}`);
  const docs = (d?.documents ?? []).map((x) => ({ document_chembl_id: x.document_chembl_id,
    title: x.title ?? null, journal: x.journal ?? null, year: x.year ?? null, doi: x.doi ?? null }));
  documents.push({ pmid: p.pmid, in_chembl: docs.length > 0, documents: docs });
}
const docIds = [...new Set(documents.flatMap((d) => d.documents.map((x) => x.document_chembl_id)))].sort();

const compounds = new Map(); // molecule_chembl_id -> { author_labels:Set, document_chembl_ids:Set }
for (const D of docIds) {
  const r = await get(`${CHEMBL}/compound_record.json?document_chembl_id=${D}&limit=1000`);
  for (const rec of r?.compound_records ?? []) {
    const id = rec.molecule_chembl_id;
    if (!id) continue;
    if (!compounds.has(id)) compounds.set(id, { author_labels: new Set(), document_chembl_ids: new Set() });
    if (rec.compound_key) compounds.get(id).author_labels.add(rec.compound_key);
    compounds.get(id).document_chembl_ids.add(D);
  }
}

const activitiesByMol = new Map();
const assayDescriptions = new Set();
async function collectActivities(url, tag) {
  let next = url;
  while (next) {
    const r = await get(next);
    if (!r) break;
    for (const a of r.activities ?? []) {
      const id = a.molecule_chembl_id;
      if (!id) continue;
      if (!activitiesByMol.has(id)) activitiesByMol.set(id, []);
      activitiesByMol.get(id).push({ source: tag,
        standard_type: a.standard_type ?? null, standard_relation: a.standard_relation ?? null,
        standard_value: a.standard_value ?? null, standard_units: a.standard_units ?? null,
        pchembl_value: a.pchembl_value ?? null, target_chembl_id: a.target_chembl_id ?? null,
        target_label: a.target_pref_name ?? null, assay_chembl_id: a.assay_chembl_id ?? null,
        assay_description: a.assay_description ?? null, assay_type: a.assay_type ?? null,
        document_chembl_id: a.document_chembl_id ?? null });
      if (a.assay_description) assayDescriptions.add(a.assay_description);
    }
    const nxt = r.page_meta?.next;
    next = nxt ? "https://www.ebi.ac.uk" + nxt : null;
  }
}
for (const D of docIds) await collectActivities(`${CHEMBL}/activity.json?document_chembl_id=${D}&limit=1000`, "same_document");

// Counter-data census: every other ChEMBL activity for these molecules (alpha2delta-2, functional,
// kinetic), fetched in <= 50-id batches.
const molIds = [...compounds.keys()].sort();
for (let i = 0; i < molIds.length; i += 50) {
  const batch = molIds.slice(i, i + 50);
  await collectActivities(`${CHEMBL}/activity.json?molecule_chembl_id__in=${batch.join(",")}&limit=1000`, "elsewhere_in_chembl");
}

// ---- step 3: the series file --------------------------------------------------------------
const A2D1 = /alpha.?2.?delta.?1|cacna2d1|calcium channel subunit alpha2delta.?1/i;
const A2D2 = /alpha.?2.?delta.?2|cacna2d2|calcium channel subunit alpha2delta.?2/i;
const FUNCTIONAL = /\b(functional|current|patch.?clamp|electrophysiolog|calcium flux|Ca2\+ flux|depolaris|depolariz|release)\b/i;
const KINETIC = /\b(kinetic|koff|kon|association rate|dissociation rate|residence time|Kd determination by|on.?rate|off.?rate)\b/i;

const series = molIds.map((id) => {
  const c = compounds.get(id);
  const acts = (activitiesByMol.get(id) ?? []).filter((a, i, arr) =>
    arr.findIndex((b) => b.assay_chembl_id === a.assay_chembl_id && b.standard_type === a.standard_type
      && b.standard_value === a.standard_value && b.target_chembl_id === a.target_chembl_id) === i);
  const txt = (a) => `${a.target_label ?? ""} ${a.assay_description ?? ""}`;
  return { molecule_chembl_id: id,
    author_labels: [...c.author_labels].sort(),
    document_chembl_ids: [...c.document_chembl_ids].sort(),
    n_activities: acts.length,
    targets: [...new Set(acts.map((a) => a.target_chembl_id).filter(Boolean))].sort(),
    target_labels: [...new Set(acts.map((a) => a.target_label).filter(Boolean))].sort(),
    assay_descriptions: [...new Set(acts.map((a) => a.assay_description).filter(Boolean))].sort(),
    activities: acts,
    counter_data: {
      alpha2delta1_assays: acts.filter((a) => A2D1.test(txt(a))).length,
      alpha2delta2_assays: acts.filter((a) => A2D2.test(txt(a))).length,
      // Functional/kinetic counts are reported twice: any such assay for this molecule anywhere in
      // ChEMBL, and only those whose target or assay text is alpha2delta. The α2δ-restricted count
      // is the one that answers "is the counter-data present"; the unrestricted count picks up
      // unrelated screens (these molecules also appear in antimalarial panels).
      functional_assays_any_target: acts.filter((a) => a.assay_type === "F" || FUNCTIONAL.test(txt(a))).length,
      functional_assays_alpha2delta: acts.filter((a) => (a.assay_type === "F" || FUNCTIONAL.test(txt(a))) && (A2D1.test(txt(a)) || A2D2.test(txt(a)))).length,
      kinetic_assays_any_target: acts.filter((a) => KINETIC.test(txt(a))).length,
      kinetic_assays_alpha2delta: acts.filter((a) => KINETIC.test(txt(a)) && (A2D1.test(txt(a)) || A2D2.test(txt(a)))).length,
    } };
});

const withLabel = series.filter((s) => s.author_labels.length > 0);
const withAssayDesc = series.filter((s) => s.assay_descriptions.length > 0);
const census = {
  structures: series.length,
  review_reported_structures: 25,
  structure_count_matches_review: series.length === 25,
  compounds_with_author_label: withLabel.length,
  compounds_with_assay_description: withAssayDesc.length,
  alpha2delta1_assays: series.reduce((n, s) => n + s.counter_data.alpha2delta1_assays, 0),
  alpha2delta2_assays: series.reduce((n, s) => n + s.counter_data.alpha2delta2_assays, 0),
  functional_assays_alpha2delta: series.reduce((n, s) => n + s.counter_data.functional_assays_alpha2delta, 0),
  functional_assays_any_target: series.reduce((n, s) => n + s.counter_data.functional_assays_any_target, 0),
  kinetic_assays_alpha2delta: series.reduce((n, s) => n + s.counter_data.kinetic_assays_alpha2delta, 0),
  kinetic_assays_any_target: series.reduce((n, s) => n + s.counter_data.kinetic_assays_any_target, 0),
  counter_data_note: "alpha2delta-2, functional and kinetic counter-data for this series: absent from ChEMBL where the count is 0. The any_target counts include unrelated screens these molecules appear in.",
  distinct_assay_descriptions: assayDescriptions.size,
};

let verdict, verdict_reason;
if (docIds.length === 0) {
  verdict = "PARKED";
  verdict_reason = pmids.length === 0
    ? "no PubMed record matched either pre-registered query, so the source paper could not be identified from public indexes"
    : `PubMed identifies ${pmids.map((p) => "PMID " + p).join(", ")}, but ChEMBL has no document for it (document.json?pubmed_id=<PMID> returned no documents), so the author-label crosswalk is not recoverable from ChEMBL's curation`;
} else if (census.compounds_with_author_label > 0 && census.compounds_with_assay_description > 0) {
  verdict = census.structure_count_matches_review ? "RESOLVED" : "PARTIAL";
  verdict_reason = `ChEMBL curates ${docIds.join(", ")} with ${census.compounds_with_author_label} of ${census.structures} compounds carrying the paper's own compound_key label and ${census.compounds_with_assay_description} carrying at least one verbatim assay description`
    + (census.structure_count_matches_review ? "" : `; ChEMBL curates ${census.structures} compounds from the paper, MORE than the 25 the review counted, so the author-label crosswalk and the assay conditions are recovered while the structure set is not the same set the review described — PARTIAL, not RESOLVED, by the pre-run rule`);
} else {
  verdict = "PARTIAL";
  verdict_reason = `ChEMBL has the document(s) ${docIds.join(", ")} but no compound_key labels or no assay descriptions, so the crosswalk is incomplete`;
}

const out = {
  schema: "akafp-alpha2delta-series/v1",
  work_package: "WP-2 (discovery review §14); context recorded in the akafp handoff §4 A7 — the review's REPORT.md is not on disk this session, so nothing here is sourced to it beyond that summary",
  epistemic: "INFERRED (curated activity records); a record grounds \"this paper measured this labelled compound in this assay\", never an outcome claim",
  queries: searches,
  papers, chembl_documents: documents,
  verdict, verdict_reason,
  census,
  requests_used_this_run: requests,
  tool_failures: failures,
  series,
};
const norm = (x) => Array.isArray(x) ? x.map(norm)
  : (x && typeof x === "object" && x.constructor === Object)
    ? Object.fromEntries(Object.keys(x).sort().map((k) => [k, norm(x[k])])) : x;

// ---- check: every author label and assay description must be re-findable in a cached body ----
if (CHECK) {
  const bodies = fs.readdirSync(CACHE).map((f) => fs.readFileSync(path.join(CACHE, f), "utf8"));
  const misses = [];
  for (const s of series) {
    for (const lab of s.author_labels) if (!bodies.some((b) => b.includes(JSON.stringify(lab).slice(1, -1)))) misses.push({ molecule_chembl_id: s.molecule_chembl_id, label: lab });
    for (const d of s.assay_descriptions) if (!bodies.some((b) => b.includes(JSON.stringify(d).slice(1, -1)))) misses.push({ molecule_chembl_id: s.molecule_chembl_id, assay_description: d.slice(0, 60) });
  }
  const stale = !fs.existsSync(OUT) || fs.readFileSync(OUT, "utf8") !== JSON.stringify(norm(out), null, 2) + "\n";
  console.log(JSON.stringify({ checked_compounds: series.length, labels_and_descriptions_not_refound: misses.length, misses: misses.slice(0, 5), series_file_stale: stale }, null, 2));
  process.exit(misses.length || stale ? 1 : 0);
}

fs.writeFileSync(OUT, JSON.stringify(norm(out), null, 2) + "\n");
console.log(JSON.stringify({ verdict, verdict_reason, census, requests, pmids, docIds }, null, 2));
console.log("written alpha2delta/series-v1.json");
