#!/usr/bin/env node
// build_census.mjs -- Phase 3 of the target census: the target universe from public
// structured databases ONLY, built before any model or OpenEvidence ask sees it.
//
// HYPOTHESIS WING (AGENTS.md rules 1-6). A row here means "a public database links this
// molecule to this protein". It is not evidence about akathisia, not a ranking, and not a
// reason for any person to start, stop or change a medication. No row carries a score.
//
// Every inclusion rule is pre-registered in census/rules_v1.json and read from it at run
// time -- this script hardcodes no target, no drug and no family. It never reads ../akapath
// (the census is built blind; akapath is a held-out comparator for a later phase) and writes
// only inside census/ (rule 2).
//
// Network discipline, ported from cureallaka/discovery/fingerprint/chembl_join.mjs:
// per-host throttle, retry with backoff on 5xx/429/network only, disk cache of every
// response including failures, package-wide request cap, TSV log of every query.
//
// Stages (each resumes from cache; run in order, or --stage all):
//   triggers    openFDA labels          -> inputs/openfda_triggers.json
//   treatments  PubMed MeSH substances  -> inputs/pubmed_substances.json
//   resolve     names -> ChEMBL parents -> work/molecules.json
//   mechanisms  parents -> mechanisms   -> work/mechanisms.json
//   tier1       mechanism targets       -> work/tier1.json
//   tier2       OmniPath + families     -> work/tier2.json
//   annotate    GTEx basal ganglia      -> work/gtex.json
//   build       assemble                -> targets-v1.json + TARGETS.md
//   freeze      sha256                  -> FREEZE-<date>.json
// --check re-verifies the build offline from cache and makes no request.

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const HERE = fileURLToPath(new URL(".", import.meta.url));
const CACHE = path.join(HERE, ".cache");
const LOG = path.join(HERE, "QUERIES.tsv");
const ARGS = process.argv.slice(2);
const argVal = (k, d) => { const i = ARGS.indexOf(k); return i >= 0 && ARGS[i + 1] ? ARGS[i + 1] : d; };
const STAGE = argVal("--stage", "all");
const CHECK = ARGS.includes("--check");
const OFFLINE = CHECK || ARGS.includes("--offline");
// File lineages (maintainer directive 2026-10-02: frozen files are never overwritten —
// the pilot cites rules_v1/targets-v1; universe v2 lives in rules_v2/targets-v2).
const RULES_NAME = argVal("--rules", "rules_v1.json");
const TARGETS_NAME = argVal("--targets", "targets-v1.json");
const HUMAN_NAME = argVal("--human", "TARGETS.md");
const RULES = JSON.parse(fs.readFileSync(path.join(HERE, RULES_NAME), "utf8"));

const MIN_GAP = RULES.request_budget.min_gap_ms_per_host;
const EUTILS_GAP = Math.max(RULES.request_budget.eutils_min_gap_ms,
  Number(process.env.AKAGEN_EUTILS_MIN_INTERVAL_MS || 0) || 0);
const MAX_REQUESTS = RULES.request_budget.max_requests_total;
const UA = "akathisia-research-program/0.1"; // no email anywhere (program network rule)

let NETWORK_REQUESTS = 0;
const lastHit = new Map();
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

for (const d of [CACHE, path.join(HERE, "inputs"), path.join(HERE, "work")]) fs.mkdirSync(d, { recursive: true });

function logRequest(id, url, status) {
  try {
    if (!fs.existsSync(LOG)) fs.writeFileSync(LOG, "utc\tid\turl\tcache_file\tstatus\n");
    fs.appendFileSync(LOG, `${new Date().toISOString()}\t${id}\t${url}\t.cache/${id}.json\t${status}\n`);
  } catch { /* the log is best-effort and never fails a build */ }
}
const cachePath = (id) => path.join(CACHE, id.replace(/[^A-Za-z0-9._-]/g, "_") + ".json");
function readCache(id) { try { return JSON.parse(fs.readFileSync(cachePath(id), "utf8")); } catch { return null; } }
function writeCache(id, rec) { try { fs.writeFileSync(cachePath(id), JSON.stringify(rec, null, 2)); } catch {} }
const readJSON = (p, d = null) => { try { return JSON.parse(fs.readFileSync(p, "utf8")); } catch { return d; } };
function writeJSON(p, obj) { fs.writeFileSync(p, JSON.stringify(obj, null, 2) + "\n"); console.log("  wrote " + path.relative(HERE, p)); }
const sha256 = (buf) => crypto.createHash("sha256").update(buf).digest("hex");
// Batch cache ids must be CONTENT-addressed, never positional: a batch index stays the same
// when the batch contents change, which silently serves one gene set's response for another.
const batchId = (prefix, items) => `${prefix}-${sha256(items.join(",")).slice(0, 12)}`;

// Fetch with cache. Returns {ok, json|text, status, cached}. A settled failure is cached so a
// re-run does not re-hit it; a transient failure is cached as transient and may be retried.
async function getCached(id, url, { text = false } = {}) {
  const hit = readCache(id);
  if (hit && (hit.ok || !hit.transient)) return { ...hit, cached: true };
  if (OFFLINE) return { ok: false, status: -3, text: "OFFLINE: not in cache", cached: false };

  const host = new URL(url).host;
  const gap = host.includes("ncbi.nlm.nih.gov") ? EUTILS_GAP : MIN_GAP;
  let last;
  for (let i = 0; i < 3; i++) {
    const prev = lastHit.get(host) ?? 0;
    const wait = prev + gap - Date.now();
    if (wait > 0) await sleep(wait);
    lastHit.set(host, Date.now());
    if (NETWORK_REQUESTS >= MAX_REQUESTS) {
      const rec = { ok: false, status: -2, text: "REQUEST CAP REACHED (" + MAX_REQUESTS + ")", transient: true };
      writeCache(id, rec); logRequest(id, url, "ERR:cap"); return { ...rec, cached: false };
    }
    const ctl = new AbortController();
    const t = setTimeout(() => ctl.abort(), 60000);
    try {
      const res = await fetch(url, { signal: ctl.signal, headers: { Accept: text ? "*/*" : "application/json", "User-Agent": UA } });
      NETWORK_REQUESTS++;
      const body = await res.text();
      if (!res.ok) last = { ok: false, status: res.status, text: body.slice(0, 300) };
      else if (text) last = { ok: true, status: res.status, body };
      else { try { last = { ok: true, status: res.status, json: JSON.parse(body) }; } catch { last = { ok: false, status: res.status, text: "not JSON: " + body.slice(0, 200) }; } }
    } catch (e) { NETWORK_REQUESTS++; last = { ok: false, status: 0, text: String(e?.message ?? e) }; }
    finally { clearTimeout(t); }
    const transient = last.status === 0 || last.status === 429 || last.status >= 500;
    if (last.ok || !transient || i === 2) {
      const rec = { ...last, transient: !last.ok && transient };
      writeCache(id, rec); logRequest(id, url, last.ok ? "ok" : "ERR:" + last.status);
      return { ...rec, cached: false };
    }
    await sleep(Math.min(16000, 2000 * 2 ** i));
  }
  return { ...last, cached: false };
}

const chunk = (a, n) => { const o = []; for (let i = 0; i < a.length; i += n) o.push(a.slice(i, i + n)); return o; };

// ---------------------------------------------------------------- stage: triggers
async function stageTriggers() {
  console.log("\n[triggers] openFDA label mentions -> trigger candidates");
  const s = RULES.sources.openfda_labels;
  const url = s.api + "?" + s.query;
  const r = await getCached("openfda-akathisia-generic-names", url);
  if (!r.ok) { console.log("  FAILED: " + r.status + " " + (r.text || "").slice(0, 120)); return; }
  const rows = (r.json.results || []).map((x) => ({ label_term: x.term, n_labels: x.count }));
  writeJSON(path.join(HERE, "inputs", "openfda_triggers.json"), {
    source: "openFDA drug/label", query: s.query, retrieved_utc: new Date().toISOString(),
    what_it_is: s.what_it_is, what_it_is_not: s.what_it_is_not,
    n_terms: rows.length, terms: rows,
  });
  console.log(`  ${rows.length} distinct label generic-name terms`);
}

// ---------------------------------------------------------------- stage: treatments
async function stageTreatments() {
  console.log("\n[treatments] PubMed MeSH-indexed substances -> treatment candidates");
  const s = RULES.sources.pubmed_mesh_substances;
  const term = encodeURIComponent(s.esearch_term);
  const es = await getCached("pubmed-esearch-therapy",
    `${s.api}esearch.fcgi?db=pubmed&term=${term}&retmode=json&retmax=${s.retmax}`);
  if (!es.ok) { console.log("  esearch FAILED: " + es.status); return; }
  const ids = es.json?.esearchresult?.idlist || [];
  console.log(`  esearch: ${es.json?.esearchresult?.count} records, ${ids.length} ids fetched`);

  const subs = new Map(); // substance -> {n_records, pmids[]}
  for (const [bi, batch] of chunk(ids, 100).entries()) {
    const ef = await getCached(batchId("pubmed-efetch", batch),
      `${s.api}efetch.fcgi?db=pubmed&id=${batch.join(",")}&retmode=xml`, { text: true });
    if (!ef.ok) { console.log(`  efetch batch ${bi} FAILED: ${ef.status}`); continue; }
    // split per article so a substance can carry the PMIDs that indexed it
    for (const art of ef.body.split(/<PubmedArticle>/).slice(1)) {
      const pmid = (art.match(/<PMID[^>]*>(\d+)<\/PMID>/) || [])[1] || null;
      for (const m of art.match(/<NameOfSubstance[^>]*>([^<]+)<\/NameOfSubstance>/g) || []) {
        const name = m.replace(/<[^>]+>/g, "").trim();
        if (!subs.has(name)) subs.set(name, { n_records: 0, pmids: [] });
        const e = subs.get(name); e.n_records++; if (pmid && !e.pmids.includes(pmid)) e.pmids.push(pmid);
      }
    }
  }
  const rows = [...subs.entries()].map(([substance, v]) => ({ substance, ...v }))
    .sort((a, b) => b.n_records - a.n_records || a.substance.localeCompare(b.substance));
  writeJSON(path.join(HERE, "inputs", "pubmed_substances.json"), {
    source: "PubMed ChemicalList/NameOfSubstance", esearch_term: s.esearch_term,
    retrieved_utc: new Date().toISOString(), why_this_route: s.why_this_route,
    n_pmids: ids.length, n_substances: rows.length, substances: rows,
    note: "n_records is how many of these records NLM indexed with the substance. It is a provenance count, never a score, and must not order anything downstream.",
  });
  console.log(`  ${rows.length} distinct NLM-indexed substances across ${ids.length} records`);
}

// ---------------------------------------------------------------- stage: resolve
// Normalise every input name to a ChEMBL PARENT molecule, so salts collapse. Class headings
// and unresolvable names are kept with an explicit reason -- never silently dropped.
const SALT_WORDS = /\b(hydrochloride|hcl|hydrobromide|hbr|maleate|fumarate|succinate|tartrate|mesylate|besylate|sulfate|sulphate|phosphate|acetate|citrate|oxalate|palmitate|decanoate|edisylate|pamoate|lactate|nitrate|bromide|chloride|sodium|potassium|calcium|magnesium|dihydrate|monohydrate|hemihydrate|anhydrous)\b/gi;
// openFDA label terms carry formulation, route and DEA-schedule suffixes ("QUETIAPINE ER",
// "ARIPIPRAZOLE ORALLY DISINTEGRATING", "ALPRAZOLAM C-IV"). They name the same molecule, so
// they are stripped before lookup (amendment 2). This changes name matching only, never which
// targets a molecule contributes.
const FORM_WORDS = /\b(er|xr|sr|cr|dr|la|xl|ec|odt|extended|delayed|immediate|sustained|controlled|release|orally|disintegrating|oral|ophthalmic|topical|injection|injectable|intramuscular|intravenous|inhalation|nasal|transdermal|rectal|sublingual|buccal|tablet|tablets|capsule|capsules|solution|suspension|syrup|elixir|concentrate|kit|film|patch|spray|powder|granules|c-i{1,2}v?|c-iv|c-v)\b/gi;
const cleanName = (s) => s.replace(/\s*\([^)]*\)\s*/g, " ").replace(/[,;]/g, " ")
  .replace(SALT_WORDS, " ").replace(FORM_WORDS, " ")
  .replace(/\s+and\s+$/i, " ").replace(/\s+/g, " ").trim();

const CLASS_RES = (RULES.class_heading_patterns?.patterns || []).map((p) => new RegExp(p, "i"));
const PROTEIN_RES = (RULES.protein_heading_patterns?.patterns || []).map((p) => new RegExp(p, "i"));
const SPLIT_RES = (RULES.combination_split?.separators || []).map((p) => new RegExp(p, "i"));
const SPELLING = Object.fromEntries(Object.entries(RULES.spelling_map?.map || {}).map(([k, v]) => [k.toLowerCase(), v.to]));

// Split a joined combination name into its component molecules (declared separators only).
function splitCombination(raw) {
  let parts = [raw];
  for (const re of SPLIT_RES) parts = parts.flatMap((p) => p.split(new RegExp(re.source, "gi")));
  return parts.map((p) => p.trim()).filter((p) => p.length > 2);
}

async function resolveOne(raw) {
  const mapped = SPELLING[String(raw).trim().toLowerCase()];
  const name = mapped ? mapped : cleanName(raw);
  if (!name || /\d/.test(name) && /\bmg\b/i.test(name)) return { ok: false, reason: "not_a_molecule_name" };
  // a receptor or protein heading is a target, not a drug: not a lookup failure
  if (PROTEIN_RES.some((re) => re.test(name))) return { ok: false, reason: "protein_or_receptor_heading" };
  // class headings name a class, not a molecule: excluded by the declared patterns, no request
  if (CLASS_RES.some((re) => re.test(name))) return { ok: false, reason: "class_heading" };
  const q = encodeURIComponent(name);
  const id = "mol-" + name.toLowerCase().replace(/[^a-z0-9]+/g, "-");
  // pref_name exact first; fall back to the synonym index (brand and salt spellings live there)
  let r = await getCached(id + "-pref", `https://www.ebi.ac.uk/chembl/api/data/molecule.json?pref_name__iexact=${q}&only=molecule_chembl_id,pref_name,max_phase,molecule_hierarchy&limit=5`);
  let mols = r.ok ? (r.json.molecules || []) : [];
  if (!mols.length) {
    r = await getCached(id + "-syn", `https://www.ebi.ac.uk/chembl/api/data/molecule.json?molecule_synonyms__molecule_synonym__iexact=${q}&only=molecule_chembl_id,pref_name,max_phase,molecule_hierarchy&limit=5`);
    mols = r.ok ? (r.json.molecules || []) : [];
  }
  if (!r.ok && r.status !== 404) return { ok: false, reason: "request_failed_" + r.status };
  if (!mols.length) return { ok: false, reason: "no_chembl_match" };
  const m = mols[0];
  return {
    ok: true, cleaned_name: name, spelling_mapped_from: mapped ? String(raw).trim() : undefined,
    chembl_id: m.molecule_chembl_id,
    parent_chembl_id: m.molecule_hierarchy?.parent_chembl_id || m.molecule_chembl_id,
    pref_name: m.pref_name, max_phase: m.max_phase,
  };
}

async function stageResolve() {
  console.log("\n[resolve] input names -> ChEMBL parent molecules");
  const trig = readJSON(path.join(HERE, "inputs", "openfda_triggers.json"), { terms: [] });
  const treat = readJSON(path.join(HERE, "inputs", "pubmed_substances.json"), { substances: [] });
  const raw = [
    ...trig.terms.map((t) => ({ raw: t.label_term, role: "trigger_candidate", evidence_of_entry: { source: "openFDA label", n_labels: t.n_labels } })),
    ...treat.substances.map((s) => ({ raw: s.substance, role: "treatment_candidate", evidence_of_entry: { source: "PubMed MeSH substance", n_records: s.n_records, pmids: s.pmids } })),
  ];
  // a joined combination name contributes each of its components, carrying the same provenance
  const inputs = [];
  for (const inp of raw) {
    const parts = SPELLING[String(inp.raw).trim().toLowerCase()] ? [inp.raw] : splitCombination(inp.raw);
    if (parts.length > 1) {
      for (const p of parts) inputs.push({ ...inp, raw: p, evidence_of_entry: { ...inp.evidence_of_entry, split_from: inp.raw } });
    } else inputs.push(inp);
  }
  // one resolution per cleaned name; roles merge when both sides name the same molecule
  const byClean = new Map();
  for (const inp of inputs) {
    const k = cleanName(inp.raw).toLowerCase();
    if (!byClean.has(k)) byClean.set(k, { cleaned: cleanName(inp.raw), raws: [], roles: new Set(), entries: [] });
    const e = byClean.get(k); e.raws.push(inp.raw); e.roles.add(inp.role); e.entries.push(inp.evidence_of_entry);
  }
  console.log(`  ${inputs.length} input names -> ${byClean.size} distinct after salt and duplicate collapse`);

  const out = [];
  let i = 0;
  for (const [, e] of byClean) {
    i++;
    const res = await resolveOne(e.cleaned);
    out.push({
      cleaned_name: e.cleaned, raw_names: e.raws, roles: [...e.roles].sort(), entry_evidence: e.entries,
      resolved: res.ok,
      ...(res.spelling_mapped_from ? { spelling_mapped_from: res.spelling_mapped_from, spelling_mapped_to: res.cleaned_name } : {}),
      ...(res.ok ? { chembl_id: res.chembl_id, parent_chembl_id: res.parent_chembl_id, chembl_pref_name: res.pref_name, max_phase: res.max_phase }
                 : { unresolved_reason: res.reason }),
    });
    if (i % 25 === 0) console.log(`  ... ${i}/${byClean.size} (${NETWORK_REQUESTS} requests)`);
  }
  const parents = [...new Set(out.filter((x) => x.resolved).map((x) => x.parent_chembl_id))];
  writeJSON(path.join(HERE, "work", "molecules.json"), {
    generated_utc: new Date().toISOString(), n_inputs: inputs.length, n_distinct: out.length,
    n_resolved: out.filter((x) => x.resolved).length, n_parents: parents.length,
    unresolved_by_reason: out.filter((x) => !x.resolved).reduce((a, x) => (a[x.unresolved_reason] = (a[x.unresolved_reason] || 0) + 1, a), {}),
    parents, molecules: out,
  });
  console.log(`  resolved ${out.filter((x) => x.resolved).length}/${out.length} -> ${parents.length} parent molecules`);
}

// ---------------------------------------------------------------- stage: mechanisms
async function stageMechanisms() {
  console.log("\n[mechanisms] ChEMBL curated mechanism-of-action records (not activity tables)");
  const mol = readJSON(path.join(HERE, "work", "molecules.json"));
  if (!mol) { console.log("  run --stage resolve first"); return; }
  const rows = [];
  for (const [bi, batch] of chunk(mol.parents, 20).entries()) {
    const r = await getCached(batchId("mech", batch), "https://www.ebi.ac.uk/chembl/api/data/mechanism.json?parent_molecule_chembl_id__in=" +
      batch.join(",") + "&limit=1000&only=parent_molecule_chembl_id,molecule_chembl_id,target_chembl_id,action_type,mechanism_of_action,mechanism_comment,max_phase,mec_id");
    if (!r.ok) { console.log(`  batch ${bi} FAILED ${r.status}`); continue; }
    for (const m of r.json.mechanisms || []) rows.push(m);
  }
  const targets = [...new Set(rows.map((r) => r.target_chembl_id).filter(Boolean))];
  const nameOf = (p) => mol.molecules.find((m) => m.parent_chembl_id === p)?.cleaned_name || p;
  // A mechanism row can exist with target_chembl_id null (ChEMBL records the action but no
  // molecular target, e.g. a supplement). Such a molecule contributes NO target row. This is
  // recorded explicitly because a calibration control can land here, and Phase 4's control
  // check must treat "no target in the universe" as a data-model fact, not a pipeline failure.
  const targetless = [...new Set(rows.filter((r) => !r.target_chembl_id).map((r) => r.parent_molecule_chembl_id))]
    .filter((p) => !rows.some((r) => r.parent_molecule_chembl_id === p && r.target_chembl_id))
    .map((p) => ({ parent_chembl_id: p, molecule: nameOf(p), mechanism_of_action: rows.find((r) => r.parent_molecule_chembl_id === p)?.mechanism_of_action || null }));
  writeJSON(path.join(HERE, "work", "mechanisms.json"), {
    generated_utc: new Date().toISOString(), rule: RULES.sources.chembl.rule,
    n_mechanisms: rows.length, n_distinct_targets: targets.length,
    parents_without_mechanism: mol.parents.filter((p) => !rows.some((r) => r.parent_molecule_chembl_id === p)).map((p) => ({ parent_chembl_id: p, molecule: nameOf(p) })),
    parents_with_mechanism_but_no_target: targetless,
    target_ids: targets, mechanisms: rows,
  });
  console.log(`  ${rows.length} mechanism rows -> ${targets.length} distinct ChEMBL targets`);
}

// ---------------------------------------------------------------- stage: tier1
async function stageTier1() {
  console.log("\n[tier1] ChEMBL targets -> protein components, UniProt, gene symbols");
  const mech = readJSON(path.join(HERE, "work", "mechanisms.json"));
  if (!mech) { console.log("  run --stage mechanisms first"); return; }
  const recs = [];
  for (const [bi, batch] of chunk(mech.target_ids, 20).entries()) {
    const r = await getCached(batchId("tgt", batch), "https://www.ebi.ac.uk/chembl/api/data/target.json?target_chembl_id__in=" +
      batch.join(",") + "&limit=1000&only=target_chembl_id,pref_name,target_type,organism,target_components");
    if (!r.ok) { console.log(`  batch ${bi} FAILED ${r.status}`); continue; }
    for (const t of r.json.targets || []) recs.push(t);
  }
  const geneSym = (comp) => {
    const syn = (comp.target_component_synonyms || []).find((s) => s.syn_type === "GENE_SYMBOL");
    return syn ? syn.component_synonym : null;
  };
  // one Tier 1 row per PROTEIN, not per ChEMBL target: a selectivity group or protein family
  // expands into its components so the census unit stays a single molecular target.
  const byProtein = new Map();
  for (const t of recs) {
    for (const c of t.target_components || []) {
      if (c.component_type !== "PROTEIN" || !c.accession) continue;
      const key = c.accession;
      if (!byProtein.has(key)) byProtein.set(key, {
        uniprot: c.accession, gene_symbol: geneSym(c), protein: c.component_description,
        organism: t.organism, chembl_targets: [], mechanisms: [],
      });
      const e = byProtein.get(key);
      if (!e.gene_symbol) e.gene_symbol = geneSym(c);
      if (!e.chembl_targets.some((x) => x.target_chembl_id === t.target_chembl_id))
        e.chembl_targets.push({ target_chembl_id: t.target_chembl_id, pref_name: t.pref_name, target_type: t.target_type, relationship: c.relationship });
    }
  }
  const molByParent = new Map((readJSON(path.join(HERE, "work", "molecules.json"))?.molecules || [])
    .filter((m) => m.resolved).map((m) => [m.parent_chembl_id, m]));
  for (const m of mech.mechanisms) {
    const tgt = recs.find((t) => t.target_chembl_id === m.target_chembl_id);
    if (!tgt) continue;
    const mol = molByParent.get(m.parent_molecule_chembl_id);
    for (const c of tgt.target_components || []) {
      if (c.component_type !== "PROTEIN" || !c.accession) continue;
      byProtein.get(c.accession)?.mechanisms.push({
        mec_id: m.mec_id, action_type: m.action_type, mechanism_of_action: m.mechanism_of_action,
        molecule: mol?.cleaned_name || m.parent_molecule_chembl_id,
        parent_chembl_id: m.parent_molecule_chembl_id, roles: mol?.roles || [],
      });
    }
  }
  const rows = [...byProtein.values()].filter((r) => /Homo sapiens/i.test(r.organism || ""));
  const nonHuman = [...byProtein.values()].length - rows.length;
  writeJSON(path.join(HERE, "work", "tier1.json"), {
    generated_utc: new Date().toISOString(), n_proteins: rows.length, n_non_human_dropped: nonHuman,
    note: "one row per human protein. A ChEMBL selectivity group or protein family is expanded into its components so the census unit is a single molecular target.",
    proteins: rows.sort((a, b) => (a.gene_symbol || "~").localeCompare(b.gene_symbol || "~")),
  });
  console.log(`  ${rows.length} human Tier 1 proteins (${nonHuman} non-human rows dropped)`);
}

// ---------------------------------------------------------------- stage: tier2
async function stageTier2() {
  console.log("\n[tier2] OmniPath one-step neighbours + pre-registered families");
  const t1 = readJSON(path.join(HERE, "work", "tier1.json"));
  if (!t1) { console.log("  run --stage tier1 first"); return; }
  const accs = [...new Set(t1.proteins.map((p) => p.uniprot))];
  const pats = RULES.tier2_preregistered_families.patterns.map((p) => ({ ...p, re: new RegExp(p.pattern) }));
  const layerOf = (sym) => pats.find((p) => p.re.test(sym || ""))?.layer || null;

  const edges = [];
  for (const [bi, batch] of chunk(accs, 40).entries()) {
    const r = await getCached(batchId("omnipath", batch), "https://omnipathdb.org/interactions?sources=" + batch.join(",") +
      "&genesymbols=yes&directed=yes&fields=sources,references,curation_effort&format=json&limit=20000");
    if (!r.ok) { console.log(`  batch ${bi} FAILED ${r.status}`); continue; }
    for (const e of (Array.isArray(r.json) ? r.json : [])) {
      if (!e.consensus_direction) continue;
      if (Number(e.curation_effort || 0) < 1) continue;
      edges.push(e);
    }
  }
  // a neighbour enters Tier 2 if it is downstream of a Tier 1 protein (curated, directed,
  // consensus) -- its family membership is recorded but is not an entry condition.
  const byProtein = new Map();
  for (const e of edges) {
    const sym = e.target_genesymbol, acc = e.target;
    if (!sym || !acc || accs.includes(acc)) continue; // already Tier 1
    if (!byProtein.has(acc)) byProtein.set(acc, {
      uniprot: acc, gene_symbol: sym, layer: layerOf(sym), entry_route: ["omnipath_neighbor"],
      upstream: [], matches_preregistered_family: !!layerOf(sym),
    });
    const n = byProtein.get(acc);
    const up = t1.proteins.find((p) => p.uniprot === e.source);
    const sign = e.consensus_stimulation ? "stimulation" : e.consensus_inhibition ? "inhibition" : "undirected_sign";
    if (!n.upstream.some((u) => u.uniprot === e.source && u.sign === sign))
      n.upstream.push({ uniprot: e.source, gene_symbol: e.source_genesymbol || up?.gene_symbol || null, sign, curation_effort: Number(e.curation_effort || 0), n_references: String(e.references || "").split(";").filter(Boolean).length });
  }
  for (const n of byProtein.values()) if (n.matches_preregistered_family) n.entry_route.push("preregistered_family");

  // Guaranteed entry (rules_v1.json: why_guaranteed_entry). OmniPath's coverage is itself
  // study-biased, so a family member with no curated edge would otherwise be missing from the
  // universe entirely -- which is exactly the volume bias this phase exists to remove. Members
  // are enumerated from UniProt (reviewed, human), never from a typed list, and the family's
  // own regex is the final filter.
  const tier1Syms = new Set(t1.proteins.map((p) => p.gene_symbol).filter(Boolean));
  const familyGaps = [];
  let added = 0;
  for (const [pi, p] of pats.entries()) {
    const genes = p.genes || [];
    const q = "(" + genes.map((g) => "gene:" + g).join(" OR ") + ") AND (organism_id:9606) AND (reviewed:true)";
    const url = "https://rest.uniprot.org/uniprotkb/search?query=" + encodeURIComponent(q) +
      "&fields=accession,gene_primary&format=tsv&size=500";
    const r = await getCached(batchId("uniprot-family-" + pi, genes), url, { text: true });
    const members = [];
    if (r.ok) {
      for (const line of r.body.split("\n").slice(1)) {
        const [acc, sym] = line.split("\t").map((x) => (x || "").trim());
        if (!acc || !sym) continue;
        if (!p.re.test(sym)) continue; // the regex is the authority, not the UniProt prefix
        members.push({ uniprot: acc, gene_symbol: sym });
      }
    } else console.log(`  family ${p.pattern} enumeration FAILED ${r.status}`);
    for (const m of members) {
      if (tier1Syms.has(m.gene_symbol)) continue; // already Tier 1
      if (byProtein.has(m.uniprot)) { // already a neighbour: just record the family
        const n = byProtein.get(m.uniprot);
        n.matches_preregistered_family = true; n.layer = n.layer || p.layer;
        if (!n.entry_route.includes("preregistered_family")) n.entry_route.push("preregistered_family");
        continue;
      }
      byProtein.set(m.uniprot, {
        uniprot: m.uniprot, gene_symbol: m.gene_symbol, layer: p.layer,
        entry_route: ["preregistered_family"], upstream: [], matches_preregistered_family: true,
        family_pattern: p.pattern,
      });
      added++;
    }
    const present = members.map((m) => m.gene_symbol).sort();
    familyGaps.push({
      pattern: p.pattern, layer: p.layer, note: p.note,
      uniprot_enumerated: members.length, n_members_present: present.length, members_present: present,
      in_tier1: present.filter((s) => tier1Syms.has(s)),
      enumeration_ok: r.ok,
    });
  }
  console.log(`  ${added} protein(s) added by guaranteed family entry (no curated edge of their own)`);

  writeJSON(path.join(HERE, "work", "tier2.json"), {
    generated_utc: new Date().toISOString(),
    edge_rule: RULES.sources.omnipath.rule,
    n_edges_kept: edges.length, n_neighbours: byProtein.size,
    n_in_preregistered_family: [...byProtein.values()].filter((n) => n.matches_preregistered_family).length,
    family_coverage: familyGaps,
    note: "entry_route records how each row arrived. A row whose only route is omnipath_neighbor is in the census because of a curated directed edge; preregistered_family means it also matches a family fixed before the run. Neither is a score.",
    neighbours: [...byProtein.values()].sort((a, b) => a.gene_symbol.localeCompare(b.gene_symbol)),
  });
  console.log(`  ${edges.length} curated edges -> ${byProtein.size} Tier 2 neighbours`);
}

// ---------------------------------------------------------------- stage: annotate
async function stageAnnotate() {
  console.log("\n[annotate] GTEx median TPM, three human basal-ganglia tissues (annotation only)");
  const t1 = readJSON(path.join(HERE, "work", "tier1.json")), t2 = readJSON(path.join(HERE, "work", "tier2.json"));
  if (!t1) { console.log("  run --stage tier1 first"); return; }
  const syms = [...new Set([...t1.proteins.map((p) => p.gene_symbol), ...(t2?.neighbours || []).map((p) => p.gene_symbol)].filter(Boolean))];
  const GX = RULES.sources.gtex;
  const gencode = new Map();
  for (const [bi, batch] of chunk(syms, 50).entries()) {
    const r = await getCached(batchId("gtex-gene", batch), "https://gtexportal.org/api/v2/reference/gene?" +
      batch.map((s) => "geneId=" + encodeURIComponent(s)).join("&") + `&gencodeVersion=${GX.gencode_version}&genomeBuild=GRCh38%2Fhg38&page=0&itemsPerPage=250`);
    if (!r.ok) { console.log(`  gene batch ${bi} FAILED ${r.status}`); continue; }
    for (const g of r.json?.data || []) if (g.geneSymbolUpper && g.gencodeId) gencode.set(g.geneSymbolUpper, g.gencodeId);
  }
  const tissues = GX.tissues;
  const expr = new Map();
  // 40 genes x 3 tissues = 120 rows, inside the endpoint's 250-row page
  for (const [bi, batch] of chunk([...gencode.values()], 40).entries()) {
    const r = await getCached(batchId("gtex-expr", batch), `https://gtexportal.org/api/v2/expression/medianGeneExpression?datasetId=${GX.dataset_id}&` +
      batch.map((g) => "gencodeId=" + encodeURIComponent(g)).join("&") + "&" +
      tissues.map((t) => "tissueSiteDetailId=" + t).join("&") + "&page=0&itemsPerPage=250");
    if (!r.ok) { console.log(`  expr batch ${bi} FAILED ${r.status}`); continue; }
    for (const e of r.json?.data || []) {
      const k = e.gencodeId;
      if (!expr.has(k)) expr.set(k, {});
      expr.get(k)[e.tissueSiteDetailId] = e.median;
    }
  }
  writeJSON(path.join(HERE, "work", "gtex.json"), {
    generated_utc: new Date().toISOString(), tissues, rule: RULES.sources.gtex.rule,
    n_symbols_queried: syms.length, n_gencode_resolved: gencode.size, n_with_expression: expr.size,
    gencode: Object.fromEntries(gencode), median_tpm: Object.fromEntries(expr),
  });
  console.log(`  ${gencode.size}/${syms.length} symbols resolved, ${expr.size} with median TPM`);
}

// ---------------------------------------------------------------- stage: build
function stageBuild() {
  console.log(`\n[build] assembling ${TARGETS_NAME}`);
  const t1 = readJSON(path.join(HERE, "work", "tier1.json"));
  const t2 = readJSON(path.join(HERE, "work", "tier2.json"), { neighbours: [], family_coverage: [] });
  const gx = readJSON(path.join(HERE, "work", "gtex.json"), { gencode: {}, median_tpm: {} });
  if (!t1) { console.log("  run the earlier stages first"); return; }
  const gtexFor = (sym) => {
    const g = gx.gencode?.[(sym || "").toUpperCase()];
    return g && gx.median_tpm?.[g] ? { gencode_id: g, median_tpm: gx.median_tpm[g] } : null;
  };
  const rows = [];
  for (const p of t1.proteins) {
    const actions = [...new Set(p.mechanisms.map((m) => m.action_type).filter(Boolean))];
    rows.push({
      target_id: p.gene_symbol || p.uniprot, gene_symbol: p.gene_symbol, uniprot: p.uniprot,
      protein: p.protein, tier: 1, layer: "receptor_or_direct_drug_target",
      universe_role: "rated",
      entry_route: ["chembl_mechanism"],
      drug_actions: p.mechanisms.map((m) => ({ molecule: m.molecule, roles: m.roles, action_type: m.action_type, mechanism_of_action: m.mechanism_of_action, chembl_mec_id: m.mec_id })),
      distinct_action_types: actions,
      roles_of_linked_drugs: [...new Set(p.mechanisms.flatMap((m) => m.roles))].sort(),
      chembl_targets: p.chembl_targets, gtex_basal_ganglia: gtexFor(p.gene_symbol),
      provenance: { tier1_source: "ChEMBL curated mechanism records", n_mechanism_rows: p.mechanisms.length },
    });
  }
  for (const n of t2.neighbours) {
    const layer = n.layer || "unclassified_neighbour";
    rows.push({
      target_id: n.gene_symbol, gene_symbol: n.gene_symbol, uniprot: n.uniprot,
      protein: null, tier: 2, layer,
      // universe_v2 rule: generic neighbours are the null reservoir, not the
      // rated universe; each generation samples 30 of them (fixed seed) as
      // embedded negative controls.
      universe_role: layer === "unclassified_neighbour" ? "null_reservoir" : "rated",
      entry_route: n.entry_route, matches_preregistered_family: n.matches_preregistered_family,
      upstream_tier1: n.upstream, gtex_basal_ganglia: gtexFor(n.gene_symbol),
      provenance: { tier2_source: "OmniPath curated directed consensus edges", n_upstream_edges: n.upstream.length },
    });
  }
  rows.sort((a, b) => a.tier - b.tier || String(a.target_id).localeCompare(String(b.target_id)));

  const out = {
    schema: "akagen-target-census", version: "1.0", phase: "3 (target universe, databases only)",
    generated_utc: new Date().toISOString(),
    hypothesis_banner: "HYPOTHESIS WING. A row means a public database links a molecule to a protein, or links one protein to another. It is not evidence about akathisia, not a ranking, and not treatment guidance. No field here is a score.",
    rules_file: "census/" + RULES_NAME, rules_sha256: sha256(fs.readFileSync(path.join(HERE, RULES_NAME))),
    built_blind_of: "../akapath (held-out comparator; this builder never reads it)",
    counts: {
      n_targets: rows.length, tier1: rows.filter((r) => r.tier === 1).length, tier2: rows.filter((r) => r.tier === 2).length,
      tier2_in_preregistered_family: rows.filter((r) => r.tier === 2 && r.matches_preregistered_family).length,
      with_gtex: rows.filter((r) => r.gtex_basal_ganglia).length,
      universe_rated: rows.filter((r) => r.universe_role === "rated").length,
      null_reservoir: rows.filter((r) => r.universe_role === "null_reservoir").length,
      by_layer: rows.reduce((a, r) => (a[r.layer] = (a[r.layer] || 0) + 1, a), {}),
    },
    inputs: {
      openfda: readJSON(path.join(HERE, "inputs", "openfda_triggers.json"), {})?.n_terms ?? null,
      pubmed_substances: readJSON(path.join(HERE, "inputs", "pubmed_substances.json"), {})?.n_substances ?? null,
      molecules_resolved: readJSON(path.join(HERE, "work", "molecules.json"), {})?.n_resolved ?? null,
    },
    family_coverage: t2.family_coverage,
    not_in_scope: RULES.not_in_scope,
    targets: rows,
  };
  writeJSON(path.join(HERE, TARGETS_NAME), out);

  const md = [];
  md.push("# Target census v1 — the universe (Phase 3)\n");
  md.push("**HYPOTHESIS WING.** A row below means a public database links a molecule to a protein, or links one protein to another. It is **not** evidence about akathisia, **not** a ranking, and **not** treatment guidance. Nothing here is a reason for any person to start, stop or change a medication.\n");
  md.push(`Generated \`${out.generated_utc}\` by \`census/build_census.mjs --rules ${RULES_NAME} --targets ${TARGETS_NAME}\` from the pre-registered rules in \`census/${RULES_NAME}\`. No model and no OpenEvidence ask contributed any row. Built blind of akapath.\n`);
  md.push(`## Counts\n`);
  md.push(`| | n |\n|---|---|`);
  md.push(`| targets total | ${out.counts.n_targets} |`);
  md.push(`| Tier 1 (direct drug targets) | ${out.counts.tier1} |`);
  md.push(`| Tier 2 (one-step neighbours) | ${out.counts.tier2} |`);
  md.push(`| Tier 2 also matching a pre-registered family | ${out.counts.tier2_in_preregistered_family} |`);
  md.push(`| with GTEx basal-ganglia expression | ${out.counts.with_gtex} |`);
  md.push(`| rated universe (universe_role=rated, universe v2) | ${out.counts.universe_rated} |`);
  md.push(`| null reservoir (universe_role=null_reservoir; 30 sampled per generation, fixed seed) | ${out.counts.null_reservoir} |`);
  md.push(`\n## Inputs\n`);
  md.push(`- openFDA label generic-name terms: **${out.inputs.openfda}**`);
  md.push(`- PubMed MeSH-indexed substances: **${out.inputs.pubmed_substances}**`);
  md.push(`- molecules resolved to ChEMBL parents: **${out.inputs.molecules_resolved}**\n`);
  md.push(`## Tier 1 — direct drug targets\n`);
  md.push(`One row per human protein carrying a curated ChEMBL mechanism-of-action record for at least one input molecule. \`roles\` says whether the linked molecule entered as a trigger candidate (openFDA label mention) or a treatment candidate (NLM-indexed therapy literature); a molecule can be both, and that is recorded, not resolved.\n`);
  md.push(`| target | UniProt | action types | linked drug roles | GTEx caudate/putamen/NAc median TPM |`);
  md.push(`|---|---|---|---|---|`);
  for (const r of rows.filter((x) => x.tier === 1)) {
    const t = r.gtex_basal_ganglia?.median_tpm || {};
    const tp = ["Brain_Caudate_basal_ganglia", "Brain_Putamen_basal_ganglia", "Brain_Nucleus_accumbens_basal_ganglia"]
      .map((k) => (t[k] === undefined ? "–" : Number(t[k]).toFixed(1))).join(" / ");
    md.push(`| ${r.gene_symbol || "?"} | ${r.uniprot} | ${r.distinct_action_types.join(", ") || "–"} | ${r.roles_of_linked_drugs.join(", ")} | ${tp} |`);
  }
  md.push(`\n## Tier 2 — one-step curated neighbours\n`);
  md.push(`Downstream of a Tier 1 protein by a directed, consensus, curated OmniPath edge. \`route\` shows how the row arrived: \`omnipath_neighbor\` alone, or also \`preregistered_family\` when it matches a family fixed before the run.\n`);
  md.push(`| target | UniProt | layer | route | upstream Tier 1 | GTEx c/p/n median TPM |`);
  md.push(`|---|---|---|---|---|---|`);
  for (const r of rows.filter((x) => x.tier === 2)) {
    const t = r.gtex_basal_ganglia?.median_tpm || {};
    const tp = ["Brain_Caudate_basal_ganglia", "Brain_Putamen_basal_ganglia", "Brain_Nucleus_accumbens_basal_ganglia"]
      .map((k) => (t[k] === undefined ? "–" : Number(t[k]).toFixed(1))).join(" / ");
    md.push(`| ${r.gene_symbol} | ${r.uniprot} | ${r.layer} | ${r.entry_route.join("+")} | ${r.upstream_tier1.slice(0, 4).map((u) => u.gene_symbol || u.uniprot).join(", ")}${r.upstream_tier1.length > 4 ? " +" + (r.upstream_tier1.length - 4) : ""} | ${tp} |`);
  }
  md.push(`\n## Pre-registered family coverage\n`);
  md.push(`How many members of each pre-registered family the databases actually produced. A family with **0** members present is a gap: the census found none through either route, and Phase 4 must decide whether to add them by hand with database ids or leave the gap documented.\n`);
  md.push(`| family | layer | members present | symbols |`);
  md.push(`|---|---|---|---|`);
  for (const f of out.family_coverage || []) md.push(`| \`${f.pattern}\` | ${f.layer} | ${f.n_members_present} | ${f.members_present.join(", ") || "— none —"} |`);
  md.push(`\n## What this file is not\n`);
  for (const n of RULES.not_in_scope) md.push(`- ${n}`);
  md.push(`\n*Research hypothesis-generation only. Nothing here is a reason to start, stop or change a medication.*`);
  fs.writeFileSync(path.join(HERE, HUMAN_NAME), md.join("\n") + "\n");
  console.log(`  wrote ${HUMAN_NAME}`);
  console.log(`  ${out.counts.n_targets} targets (Tier 1: ${out.counts.tier1}, Tier 2: ${out.counts.tier2})`);
}

// ---------------------------------------------------------------- stage: freeze
function stageFreeze() {
  console.log("\n[freeze] sha256 of the universe");
  const tp = path.join(HERE, TARGETS_NAME);
  if (!fs.existsSync(tp)) { console.log("  run --stage build first"); return; }
  const t = readJSON(tp);
  const freeze = {
    schema: "akagen-census-freeze", frozen_utc: new Date().toISOString(),
    why: "Phase 4 must cite this freeze, so the pilot cannot run against a quietly edited universe.",
    targets_file: "census/" + TARGETS_NAME, targets_sha256: sha256(fs.readFileSync(tp)),
    rules_file: "census/" + RULES_NAME, rules_sha256: sha256(fs.readFileSync(path.join(HERE, RULES_NAME))),
    counts: t.counts,
    inputs_sha256: Object.fromEntries(["inputs/openfda_triggers.json", "inputs/pubmed_substances.json", "work/molecules.json", "work/mechanisms.json", "work/tier1.json", "work/tier2.json", "work/gtex.json"]
      .filter((f) => fs.existsSync(path.join(HERE, f))).map((f) => [f, sha256(fs.readFileSync(path.join(HERE, f)))])),
    network_requests_logged: fs.existsSync(LOG) ? fs.readFileSync(LOG, "utf8").trim().split("\n").length - 1 : 0,
  };
  const d = new Date().toISOString().slice(0, 10);
  const stamp = argVal("--freeze-stamp", null);
  const name = `FREEZE-${d}${stamp ? "." + stamp : ""}.json`;
  if (!stamp && fs.existsSync(path.join(HERE, name))) {
    // never silently overwrite an existing unstamped freeze — the pilot cites it
    console.error(`  REFUSED: ${name} already exists and no --freeze-stamp was given; frozen files are never overwritten`);
    process.exit(1);
  }
  writeJSON(path.join(HERE, name), freeze);
  console.log(`  targets sha256 ${freeze.targets_sha256.slice(0, 16)}…`);
  if (stamp) console.log(`  stamped freeze (existing freezes never overwritten): ${name}`);
}

// ---------------------------------------------------------------- check
function stageCheck() {
  console.log("\n[check] offline re-verification — row checks on " + TARGETS_NAME + ", every freeze against its own files");
  let bad = 0;
  const t = readJSON(path.join(HERE, TARGETS_NAME));
  if (!t) { console.log("  FAIL: no " + TARGETS_NAME); process.exit(1); }
  const rulesSha = sha256(fs.readFileSync(path.join(HERE, RULES_NAME)));
  if (t.rules_sha256 !== rulesSha) { console.log(`  FAIL: ${RULES_NAME} changed since the build`); bad++; }
  for (const r of t.targets) {
    if (!r.uniprot) { console.log(`  FAIL: ${r.target_id} has no UniProt accession`); bad++; }
    if (!r.entry_route?.length) { console.log(`  FAIL: ${r.target_id} has no entry_route`); bad++; }
    for (const k of ["score", "rank", "priority", "effect", "confidence"]) if (k in r) { console.log(`  FAIL: ${r.target_id} carries a forbidden field '${k}'`); bad++; }
    if (r.tier === 1 && !(r.drug_actions || []).length) { console.log(`  FAIL: Tier 1 ${r.target_id} has no mechanism row`); bad++; }
    // a Tier 2 row needs an upstream edge UNLESS it entered by guaranteed family entry, which
    // exists precisely for members that have no curated edge
    if (r.tier === 2 && !(r.upstream_tier1 || []).length && !r.entry_route.includes("preregistered_family")) { console.log(`  FAIL: Tier 2 ${r.target_id} has neither an upstream edge nor a family route`); bad++; }
  }
  // SELF-DESCRIBING freeze verification: each FREEZE-*.json names its own
  // targets/rules files, so separate lineages (pilot v1 / universe v2) verify
  // side by side instead of a "latest freeze wins" comparison.
  for (const f of fs.readdirSync(HERE).filter((f) => /^FREEZE-.*\.json$/.test(f)).sort()) {
    const fr = readJSON(path.join(HERE, f));
    const tp = fr.targets_file ? path.join(HERE, "..", fr.targets_file) : null;
    const rp = fr.rules_file ? path.join(HERE, "..", fr.rules_file) : null;
    if (!tp || !fs.existsSync(tp)) { console.log(`  ${f}: FAIL — targets file ${fr.targets_file} missing`); bad++; continue; }
    const okT = fr.targets_sha256 === sha256(fs.readFileSync(tp));
    let okR = null;
    if (rp && fs.existsSync(rp)) okR = fr.rules_sha256 === sha256(fs.readFileSync(rp));
    console.log(`  ${f}: targets ${okT ? "MATCH" : "DIFFER"} (${fr.targets_file}${okR == null ? "" : ", rules " + (okR ? "MATCH" : "DIFFER")})`);
    if (!okT || okR === false) bad++;
  }
  console.log(bad === 0 ? `  OK: ${t.targets.length} targets, no forbidden field, every row has provenance` : `  ${bad} problem(s)`);
  process.exit(bad === 0 ? 0 : 1);
}

// ---------------------------------------------------------------- main
const STAGES = {
  triggers: stageTriggers, treatments: stageTreatments, resolve: stageResolve,
  mechanisms: stageMechanisms, tier1: stageTier1, tier2: stageTier2,
  annotate: stageAnnotate, build: stageBuild, freeze: stageFreeze,
};
(async () => {
  if (CHECK) return stageCheck();
  const order = STAGE === "all" ? Object.keys(STAGES) : [STAGE];
  for (const s of order) {
    if (!STAGES[s]) { console.log(`unknown stage '${s}'. one of: ${Object.keys(STAGES).join(", ")}, or all`); process.exit(2); }
    await STAGES[s]();
  }
  console.log(`\ndone. ${NETWORK_REQUESTS} network request(s) this run (cap ${MAX_REQUESTS}); every response cached under census/.cache/ and logged to census/QUERIES.tsv`);
})();
