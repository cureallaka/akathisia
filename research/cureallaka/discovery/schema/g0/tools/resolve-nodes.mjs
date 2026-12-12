// resolve-nodes.mjs -- T1 s5 (R5). Deterministic; no model call. Per distinct (name, kind),
// case-insensitive, whitespace-collapsed:
//   AKATHISIA   -> the graph node phenotype/akathisia (R5's "phenotypes/akathisia": the graph
//                  ids use the singular type prefix; recorded as a brief correction).
//   any kind    -> an existing graph node whose title or an aliases entry equals the name
//                  exactly (after R5's normalisation) -> that node's id.
//   PROTEIN     -> UniProt REST search, human (organism_id:9606), reviewed, first by
//                  gene_exact:<name>, else by exact protein_name:"<name>". Exactly one
//                  accession -> confirmed with resolveId("uniprot", acc) -> uniprot:<acc>.
//   COMPOUND    -> ChEMBL molecule search; candidates whose pref_name or a synonym equals the
//                  name. Exactly one -> resolveId("chembl", id) -> chembl:<id>.
//   CELL_TYPE / REGION / PROCESS / SYMPTOM -> OLS4 search in cl / uberon / go / hp; terms whose
//                  label or an exact synonym equals the name. Exactly one -> CL:/UBERON:/GO:/HP:.
//   CONNECTION  -> "A -> B": both parts resolve as REGION, else CELL_TYPE -> circuit/<idA>--<idB>.
//   Zero matches -> QUARANTINE_NO_MATCH; more than one -> QUARANTINE_AMBIGUOUS; unparseable
//   connection -> QUARANTINE_FORMAT. Never pick among several candidates; quarantined names are
//   listed, never turned into nodes. Every HTTP call goes through the sha256-keyed cache.
//
// usage: node resolve-nodes.mjs <pairs.jsonl> --out G0/runs/nodes.jsonl
//        (each input line: {"name": "...", "kind": "PROTEIN"} -- duplicates are collapsed)
import fs from "node:fs";
import path from "node:path";
import {
  G0, ROOT, RESOLVER_CACHE, RESOLVE_MJS, cachedGetText, cachedBody,
  readJSONL, writeJSONL,
} from "./lib.mjs";

process.env.AKA_RESOLVER_CACHE ??= RESOLVER_CACHE; // resolve.mjs cache stays inside .cache/g0/resolver/
const { resolveId } = await import(RESOLVE_MJS);

const norm = (s) => String(s ?? "").toLowerCase().replace(/\s+/g, " ").trim();
const GRAPH_DIR = path.join(ROOT, "graph");
const NODE_DIRS = fs.readdirSync(GRAPH_DIR, { withFileTypes: true })
  .filter((e) => e.isDirectory() && !["edges", "_templates"].includes(e.name)).map((e) => e.name);

// ---- graph nodes: frontmatter {id, title, aliases} ----
function frontmatter(text) {
  const m = /^---\r?\n([\s\S]*?)\r?\n---/.exec(text);
  if (!m) return null;
  const fm = { aliases: [] };
  let inAliasesBlock = false;
  for (const raw of m[1].split(/\r?\n/)) {
    if (/^\s+-\s+/.test(raw) && inAliasesBlock) { fm.aliases.push(raw.replace(/^\s+-\s+/, "").replace(/^["']|["']$/g, "").trim()); continue; }
    inAliasesBlock = false;
    const kv = /^(id|title|aliases):\s*(.*)$/.exec(raw);
    if (!kv) continue;
    if (kv[1] === "aliases") {
      const v = kv[2].trim();
      if (v && v !== "[]") {
        if (v.startsWith("[")) fm.aliases = v.slice(1, -1).split(",").map((s) => s.trim().replace(/^["']|["']$/g, "")).filter(Boolean);
        else inAliasesBlock = true;
      } else if (!v) inAliasesBlock = true;
    } else fm[kv[1]] = kv[2].trim().replace(/^["']|["']$/g, "");
  }
  return fm;
}

function graphNodes() {
  const nodes = []; // {id, title, aliases}
  for (const dir of NODE_DIRS) {
    for (const f of fs.readdirSync(path.join(GRAPH_DIR, dir))) {
      if (!f.endsWith(".md")) continue;
      const fm = frontmatter(fs.readFileSync(path.join(GRAPH_DIR, dir, f), "utf8"));
      if (fm?.id) nodes.push({ id: fm.id, title: fm.title ?? "", aliases: fm.aliases ?? [] });
    }
  }
  return nodes;
}

// name -> candidate graph ids (exact match after normalisation, over title + aliases)
function graphAliasIndex(nodes) {
  const idx = new Map();
  const add = (name, id) => {
    const k = norm(name);
    if (!k) return;
    if (!idx.has(k)) idx.set(k, new Set());
    idx.get(k).add(id);
  };
  for (const n of nodes) { add(n.title, n.id); for (const a of n.aliases) add(a, n.id); }
  return idx;
}

// ---- OLS4 ----
const OLS4_ONTOLOGY = { CELL_TYPE: "cl", REGION: "uberon", PROCESS: "go", SYMPTOM: "hp" };
const oboId = (iri) => {
  const m = /\/obo\/([A-Za-z]+)_(\d+)$/.exec(String(iri ?? ""));
  return m ? `${m[1]}:${m[2]}` : String(iri ?? "");
};

async function ols4(ontology, name) {
  const url = `https://www.ebi.ac.uk/ols4/api/search?q=${encodeURIComponent(name)}&ontology=${ontology}`;
  const rec = await cachedGetText(url);
  if (rec.status !== 200) return { error: `ols4 ${rec.status}` };
  const b = cachedBody(rec);
  const docs = b?.response?.docs ?? [];
  const k = norm(name);
  const hits = docs.filter((d) => {
    const syns = [].concat(d.synonym ?? [], d.synonyms ?? [], d.exact_synonym ?? []).flat();
    return norm(d.label) === k || syns.some((s) => norm(s) === k);
  });
  return { candidates: hits.map((d) => ({ id: oboId(d.iri), label: d.label })) };
}

// ---- UniProt ----
async function uniprot(name) {
  const base = "https://rest.uniprot.org/uniprotkb/search";
  const queries = [
    `(gene_exact:${name}) AND organism_id:9606 AND reviewed:true`,
    `(protein_name:"${name}") AND organism_id:9606 AND reviewed:true`,
  ];
  for (const q of queries) {
    const url = `${base}?query=${encodeURIComponent(q)}&fields=accession&size=100&format=json`;
    const rec = await cachedGetText(url);
    if (rec.status !== 200) return { error: `uniprot ${rec.status}` };
    const b = cachedBody(rec);
    const accs = [...new Set((b?.results ?? []).map((r) => r.primaryAccession).filter(Boolean))];
    if (accs.length) return { candidates: accs.map((a) => ({ id: `uniprot:${a}` })) };
  }
  return { candidates: [] };
}

// ---- ChEMBL ----
async function chembl(name) {
  const url = `https://www.ebi.ac.uk/chembl/api/data/molecule/search.json?q=${encodeURIComponent(name)}&limit=100`;
  const rec = await cachedGetText(url);
  if (rec.status !== 200) return { error: `chembl ${rec.status}` };
  const b = cachedBody(rec);
  const k = norm(name);
  const hits = (b?.molecules ?? []).filter((m) => {
    const syns = (m.molecule_synonyms ?? []).map((s) => s?.synonym ?? s);
    return norm(m.pref_name) === k || syns.some((s) => norm(s) === k);
  });
  const ids = [...new Set(hits.map((m) => m.molecule_chembl_id).filter(Boolean))];
  return { candidates: ids.map((id) => ({ id: `chembl:${id}`, label: hits.find((m) => m.molecule_chembl_id === id)?.pref_name ?? "" })) };
}

// ---- CONNECTION ----
const CONNECTION_RE = /^(.+?)\s*->\s*(.+)$/;
async function resolveOnePart(name, graphIdx) {
  const g = graphIdx.get(norm(name));
  if (g && g.size === 1) return { status: "RESOLVED", id: [...g][0] };
  if (g && g.size > 1) return { status: "QUARANTINE_AMBIGUOUS", candidates: [...g] };
  for (const [kind, ontology] of [["REGION", "uberon"], ["CELL_TYPE", "cl"]]) {
    const r = await ols4(ontology, name);
    if (r.error) return { status: "QUARANTINE_NO_MATCH", note: r.error };
    if (r.candidates.length === 1) return { status: "RESOLVED", id: r.candidates[0].id };
    if (r.candidates.length > 1) return { status: "QUARANTINE_AMBIGUOUS", candidates: r.candidates };
  }
  return { status: "QUARANTINE_NO_MATCH" };
}

async function resolvePair(pair, graphIdx) {
  const { name, kind } = pair;
  const row = { key: `${kind}:${norm(name)}`, name, kind, status: null };
  if (kind === "AKATHISIA") { row.status = "RESOLVED"; row.id = "phenotype/akathisia"; row.source = "fixed"; return row; }

  const g = graphIdx.get(norm(name));
  if (g && g.size === 1) { row.status = "RESOLVED"; row.id = [...g][0]; row.source = "graph"; return row; }
  if (g && g.size > 1) { row.status = "QUARANTINE_AMBIGUOUS"; row.candidates = [...g].sort(); row.source = "graph"; return row; }

  if (kind === "CONNECTION") {
    const m = CONNECTION_RE.exec(String(name ?? "").trim());
    if (!m) { row.status = "QUARANTINE_FORMAT"; return row; }
    const a = await resolveOnePart(m[1].trim(), graphIdx);
    const b = await resolveOnePart(m[2].trim(), graphIdx);
    const bad = [a, b].find((p) => p.status !== "RESOLVED");
    if (bad) { row.status = bad.status; row.candidates = bad.candidates; row.note = bad.note; return row; }
    row.status = "RESOLVED"; row.id = `circuit/${a.id}--${b.id}`; row.parts = [a.id, b.id]; row.source = "ols4";
    return row;
  }

  let r = null;
  if (kind === "PROTEIN") r = await uniprot(name);
  else if (kind === "COMPOUND") r = await chembl(name);
  else if (OLS4_ONTOLOGY[kind]) r = await ols4(OLS4_ONTOLOGY[kind], name);
  else { row.status = "QUARANTINE_FORMAT"; row.note = `kind ${kind} has no resolution route`; return row; }

  if (r.error) { row.status = "QUARANTINE_NO_MATCH"; row.note = r.error; return row; }
  if (r.candidates.length === 0) { row.status = "QUARANTINE_NO_MATCH"; return row; }
  if (r.candidates.length > 1) { row.status = "QUARANTINE_AMBIGUOUS"; row.candidates = r.candidates; return row; }
  const cand = r.candidates[0].id;
  if (kind === "PROTEIN" || kind === "COMPOUND") {
    // R5 confirms exactly one accession/ChEMBL id through the one resolver; ontology schemes
    // (UBERON:/CL:/GO:/HP:) are not in resolve.mjs's RESOLVABLE list -- R5 emits them directly.
    const scheme = cand.split(":")[0];
    const value = cand.split(":").slice(1).join(":");
    let ok = false;
    try { ok = await resolveId(scheme, value); } catch (e) { row.note = `resolveId error: ${String(e?.message ?? e).slice(0, 120)}`; }
    if (ok) { row.status = "RESOLVED"; row.id = cand; row.source = kind === "PROTEIN" ? "uniprot" : "chembl"; }
    else { row.status = "QUARANTINE_NO_MATCH"; row.note = row.note ?? "resolveId confirmation failed"; }
    return row;
  }
  row.status = "RESOLVED"; row.id = cand; row.source = "ols4";
  return row;
}

// ---- main (guarded: selftest imports the internals) ----
export { norm, graphNodes, graphAliasIndex, resolvePair, ols4, uniprot, chembl, OLS4_ONTOLOGY };

const isMain = !!process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop());
if (isMain) {
  const inFile = process.argv[2];
  const outIdx = process.argv.indexOf("--out");
  const outFile = outIdx >= 0 ? process.argv[outIdx + 1] : path.join(G0, "runs", "nodes.jsonl");
  if (!inFile) { console.error("usage: node resolve-nodes.mjs <pairs.jsonl> [--out <file>]"); process.exit(2); }

const pairs = readJSONL(inFile);
const distinct = new Map(); // key -> {name, kind}
for (const p of pairs) {
  if (!p?.name || !p?.kind) continue;
  const k = `${p.kind}:${norm(p.name)}`;
  if (!distinct.has(k)) distinct.set(k, { name: String(p.name).trim(), kind: String(p.kind) });
}

const nodes = graphNodes();
const graphIdx = graphAliasIndex(nodes);
console.error(`resolve-nodes: ${distinct.size} distinct (name, kind) pair(s); ${nodes.length} graph node(s) indexed`);

const rows = [];
for (const k of [...distinct.keys()].sort()) {
  const row = await resolvePair(distinct.get(k), graphIdx);
  rows.push(row);
  console.error(`${row.status} ${k}${row.id ? " -> " + row.id : ""}${row.candidates ? ` [${row.candidates.length} candidate(s)]` : ""}`);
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
console.log(JSON.stringify({ out: path.relative(ROOT, outFile), pairs: rows.length, by_kind: byKind }, null, 2));
}