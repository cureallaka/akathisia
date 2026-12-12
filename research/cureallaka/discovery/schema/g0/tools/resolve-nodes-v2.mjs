// resolve-nodes-v2.mjs -- G0 v2 node resolution (review fix 4). Deterministic; no model call.
// v1 (resolve-nodes.mjs) is untouched; v2 changes, in order of application:
//   1. Reviewed alias table first (G0/v2/aliases-v1.json): (kind, name) or ('*', name) -> id,
//      with an optional perturbation_hint.
//   2. Name variants, tried in this order until one resolves: the name; the name without a
//      trailing parenthetical; the parenthetical's content (e.g. a gene symbol); singular forms
//      (neurons -> neuron, cells -> cell, a trailing plural 's' on the last word of length > 4);
//      for COMPOUND, spaces -> hyphens and commas removed. Each variant goes through the graph
//      alias index, then the kind's route. The first RESOLVED variant wins; if none resolves but
//      some variant was AMBIGUOUS, the row is QUARANTINE_AMBIGUOUS.
//   3. ChEMBL fix: synonyms are read from `molecule_synonym` (v1 read a field that does not exist,
//      so synonym matches never fired). Candidates that share one parent_chembl_id collapse to
//      that parent (salts and the parent are one compound); otherwise more than one -> ambiguous.
//   4. OLS4 fix: only terms from the target ontology itself count (v1 accepted cross-ontology
//      hits such as brain-atlas terms, which made 'thalamus' ambiguous). A unique exact LABEL
//      match beats synonym-only matches; otherwise, more than one -> ambiguous.
//   5. UniProt ids that an existing graph receptor node already represents map to that node
//      (aliases-v1.json uniprot_to_graph), so the graph does not get a duplicate.
//   6. Connection ids: parts are used bare (a graph part's own 'circuit/' prefix is dropped), so
//      ids no longer read 'circuit/circuit/...'.
// Never picks among several candidates; quarantined names stay listed.
//
// usage: node resolve-nodes-v2.mjs <pairs.jsonl> --out G0/v2/runs/nodes.jsonl
import fs from "node:fs";
import path from "node:path";
import { G0, ROOT, RESOLVER_CACHE, RESOLVE_MJS, cachedGetText, cachedBody, readJSONL, writeJSONL } from "./lib.mjs";
import { graphNodes, graphAliasIndex, uniprot } from "./resolve-nodes.mjs";

process.env.AKA_RESOLVER_CACHE ??= RESOLVER_CACHE;
const { resolveId } = await import(RESOLVE_MJS);

export const norm = (s) => String(s ?? "").toLowerCase().replace(/\s+/g, " ").trim();
const ALIASES = JSON.parse(fs.readFileSync(path.join(G0, "v2", "aliases-v1.json"), "utf8"));
const aliasIdx = new Map(ALIASES.aliases.map((a) => [`${a.kind}:${norm(a.name)}`, a]));
const aliasOf = (kind, name) => aliasIdx.get(`${kind}:${norm(name)}`) ?? aliasIdx.get(`*:${norm(name)}`) ?? null;

export function variants(name, kind) {
  const out = [];
  const add = (v) => { const t = String(v ?? "").replace(/\s+/g, " ").trim(); if (t && !out.some((o) => norm(o) === norm(t))) out.push(t); };
  const s = String(name ?? "").trim();
  add(s);
  const paren = /^(.*?)\s*\(([^()]+)\)\s*$/.exec(s);
  if (paren) { add(paren[1]); add(paren[2]); }
  for (const base of out.slice()) {
    const w = base.split(" ");
    const last = w[w.length - 1];
    let sing = null;
    if (/neurons$/i.test(last)) sing = last.replace(/neurons$/i, "neuron");
    else if (/cells$/i.test(last)) sing = last.replace(/cells$/i, "cell");
    else if (last.length > 4 && /[^s]s$/i.test(last)) sing = last.slice(0, -1);
    if (sing) add(w.slice(0, -1).concat(sing).join(" "));
  }
  if (kind === "COMPOUND") for (const base of out.slice()) { add(base.replace(/\s+/g, "-")); add(base.replace(/,/g, "")); add(base.replace(/,/g, "").replace(/\s+/g, "-")); }
  return out;
}

// ---- OLS4, own-ontology terms only; unique exact label beats synonym-only matches ----
const OLS4_ONTOLOGY = { CELL_TYPE: "cl", REGION: "uberon", PROCESS: "go", SYMPTOM: "hp" };
const oboId = (iri) => { const m = /\/obo\/([A-Za-z]+)_(\d+)$/.exec(String(iri ?? "")); return m ? `${m[1]}:${m[2]}` : null; };
export async function ols4v2(ontology, name) {
  const url = `https://www.ebi.ac.uk/ols4/api/search?q=${encodeURIComponent(name)}&ontology=${ontology}`;
  const rec = await cachedGetText(url);
  if (rec.status !== 200) return { error: `ols4 ${rec.status}` };
  const docs = cachedBody(rec)?.response?.docs ?? [];
  const k = norm(name);
  const prefix = ontology.toUpperCase();
  const own = docs.filter((d) => { const id = oboId(d.iri); return id && id.startsWith(prefix + ":") && !d.is_obsolete; });
  const byLabel = own.filter((d) => norm(d.label) === k);
  const bySyn = own.filter((d) => [].concat(d.synonym ?? [], d.synonyms ?? [], d.exact_synonym ?? []).flat().some((s) => norm(s) === k));
  const uniq = (ds) => [...new Map(ds.map((d) => [oboId(d.iri), { id: oboId(d.iri), label: d.label }])).values()];
  const L = uniq(byLabel);
  if (L.length === 1) return { candidates: L };
  return { candidates: uniq(byLabel.concat(bySyn)) };
}

// ---- ChEMBL with the synonym field fixed and parent collapse ----
export async function chemblV2(name) {
  const url = `https://www.ebi.ac.uk/chembl/api/data/molecule/search.json?q=${encodeURIComponent(name)}&limit=100`;
  const rec = await cachedGetText(url);
  if (rec.status !== 200) return { error: `chembl ${rec.status}` };
  const k = norm(name);
  const hits = (cachedBody(rec)?.molecules ?? []).filter((m) =>
    norm(m.pref_name) === k || (m.molecule_synonyms ?? []).some((s) => norm(s?.molecule_synonym) === k || norm(s?.synonyms) === k));
  const parents = [...new Set(hits.map((m) => m.molecule_hierarchy?.parent_chembl_id ?? m.molecule_chembl_id).filter(Boolean))];
  return { candidates: parents.map((id) => ({ id: `chembl:${id}` })) };
}

async function confirm(cand) {
  const scheme = cand.split(":")[0];
  const value = cand.split(":").slice(1).join(":");
  try { return await resolveId(scheme, value); } catch { return false; }
}

// One variant through graph -> route. Returns {status, id?, candidates?, source?}
async function resolveVariant(v, kind, graphIdx) {
  const g = graphIdx.get(norm(v));
  if (g && g.size === 1) return { status: "RESOLVED", id: [...g][0], source: "graph" };
  if (g && g.size > 1) return { status: "QUARANTINE_AMBIGUOUS", candidates: [...g].sort(), source: "graph" };
  let r = null;
  if (kind === "PROTEIN") r = await uniprot(v);
  else if (kind === "COMPOUND") r = await chemblV2(v);
  else if (OLS4_ONTOLOGY[kind]) r = await ols4v2(OLS4_ONTOLOGY[kind], v);
  else return { status: "QUARANTINE_FORMAT" };
  if (r.error) return { status: "QUARANTINE_NO_MATCH", note: r.error };
  if (r.candidates.length === 0) return { status: "QUARANTINE_NO_MATCH" };
  if (r.candidates.length > 1) return { status: "QUARANTINE_AMBIGUOUS", candidates: r.candidates.map((c) => c.id) };
  const cand = r.candidates[0].id;
  if (kind === "PROTEIN" || kind === "COMPOUND") {
    if (!(await confirm(cand))) return { status: "QUARANTINE_NO_MATCH", note: "resolveId confirmation failed" };
    return { status: "RESOLVED", id: cand, source: kind === "PROTEIN" ? "uniprot" : "chembl" };
  }
  return { status: "RESOLVED", id: cand, source: "ols4" };
}

async function resolveName(name, kind, graphIdx) {
  const a = aliasOf(kind, name);
  if (a) return { status: "RESOLVED", id: a.id, source: "alias", perturbation_hint: a.perturbation_hint ?? null, variant: name };
  let ambiguous = null;
  for (const v of variants(name, kind)) {
    const av = aliasOf(kind, v);
    if (av) return { status: "RESOLVED", id: av.id, source: "alias", perturbation_hint: av.perturbation_hint ?? null, variant: v };
    const r = await resolveVariant(v, kind, graphIdx);
    if (r.status === "RESOLVED") return { ...r, variant: v };
    if (r.status === "QUARANTINE_AMBIGUOUS" && !ambiguous) ambiguous = { ...r, variant: v };
  }
  return ambiguous ?? { status: "QUARANTINE_NO_MATCH" };
}

const toGraph = (id) => ALIASES.uniprot_to_graph[id] ?? id;
const bare = (id) => String(id).replace(/^circuit\//, "");
const CONNECTION_RE = /^(.+?)\s*->\s*(.+)$/;

export async function resolvePairV2(pair, graphIdx) {
  const { name, kind } = pair;
  const row = { key: `${kind}:${norm(name)}`, name, kind, status: null };
  if (kind === "AKATHISIA") return { ...row, status: "RESOLVED", id: "phenotype/akathisia", source: "fixed" };
  const direct = aliasOf(kind, name);
  if (direct) return { ...row, status: "RESOLVED", id: toGraph(direct.id), source: "alias", perturbation_hint: direct.perturbation_hint ?? null };
  if (kind === "CONNECTION") {
    const m = CONNECTION_RE.exec(String(name ?? "").trim());
    if (!m) return { ...row, status: "QUARANTINE_FORMAT" };
    const parts = [];
    for (const p of [m[1].trim(), m[2].trim()]) {
      let r = null;
      for (const k of ["REGION", "CELL_TYPE"]) { r = await resolveName(p, k, graphIdx); if (r.status === "RESOLVED") break; }
      if (r.status !== "RESOLVED") return { ...row, status: r.status, candidates: r.candidates, note: `part '${p}' unresolved` };
      parts.push(bare(toGraph(r.id)));
    }
    return { ...row, status: "RESOLVED", id: `circuit/${parts[0]}--${parts[1]}`, parts, source: "composed" };
  }
  const r = await resolveName(name, kind, graphIdx);
  if (r.status !== "RESOLVED") return { ...row, status: r.status, candidates: r.candidates, note: r.note };
  return { ...row, status: "RESOLVED", id: toGraph(r.id), source: r.source, variant: r.variant !== name ? r.variant : undefined, perturbation_hint: r.perturbation_hint ?? null };
}

const isMain = !!process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop());
if (isMain) {
  const inFile = process.argv[2];
  const outIdx = process.argv.indexOf("--out");
  const outFile = outIdx >= 0 ? process.argv[outIdx + 1] : path.join(G0, "v2", "runs", "nodes.jsonl");
  if (!inFile) { console.error("usage: node resolve-nodes-v2.mjs <pairs.jsonl> [--out <file>]"); process.exit(2); }
  const distinct = new Map();
  for (const p of readJSONL(inFile)) {
    if (!p?.name || !p?.kind) continue;
    const k = `${p.kind}:${norm(p.name)}`;
    if (!distinct.has(k)) distinct.set(k, { name: String(p.name).trim(), kind: String(p.kind) });
  }
  const graphIdx = graphAliasIndex(graphNodes());
  const rows = [];
  for (const k of [...distinct.keys()].sort()) {
    const row = await resolvePairV2(distinct.get(k), graphIdx);
    rows.push(row);
    console.error(`${row.status} ${k}${row.id ? " -> " + row.id : ""}${row.source ? " [" + row.source + "]" : ""}`);
  }
  writeJSONL(outFile, rows);
  const byKind = {};
  for (const r of rows) {
    byKind[r.kind] ??= { distinct: 0, resolved: 0, no_match: 0, ambiguous: 0, format: 0 };
    byKind[r.kind].distinct++;
    if (r.status === "RESOLVED") byKind[r.kind].resolved++;
    else if (r.status === "QUARANTINE_NO_MATCH") byKind[r.kind].no_match++;
    else if (r.status === "QUARANTINE_AMBIGUOUS") byKind[r.kind].ambiguous++;
    else byKind[r.kind].format++;
  }
  console.log(JSON.stringify({ out: path.relative(ROOT, outFile), pairs: rows.length, resolved: rows.filter((r) => r.status === "RESOLVED").length, by_kind: byKind }, null, 2));
}
