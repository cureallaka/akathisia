// Condition graphs -> records, replication union, joins, viewer data. Zero OpenEvidence asks.
//   conditions/runs/<id>.r1.json, <id>.r2.json   parsed Snow answers (tools/conditions.mjs)
//   conditions/<id>.json        the base run (fewer schema errors; tie r1), every element tagged _rep (also in the other run?)
//   conditions2/<id>.json       base ∪ replicate: the other run's own elements added under "<run>:" ids with _p2:<run> (viewer: second pass)
//   data/conditions.js          window.PATHWAYS_COND = {generated, items, search, joins}
//   data/k/<id>.js              (window.PATHWAYS_G)["k:<id>"] = {base, merged}
// Joins (conditions/SCHEMA.md): L0 drug nodes -> vendor-map items (name / alias / PubChem) -> xrefs.vendor_map;
// any node with a CURIE -> the compound graphs holding the same normalized CURIE in the same kind family (_join).
// 2026-10-16 join fix (the EPS-PROGRAM-REPORT open item): the L0 name match now also matches whole-phrase
// member drugs inside a label ("Benzodiazepines (clonazepam)", "Clozapine / quetiapine"), mechanism-class
// item names are indexed without their "mechanism class" suffix, and the aggregate splits molecular-target
// level joins (protein/gene families — the meaningful bridge) from generic shared IDs (cAMP, GO processes),
// per graph: base runs carry their own joins, the merged r1∪r2 graph carries its own.
// Agreement between runs is model consistency, never truth; single-run elements stay visible.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { validateCondition, COND_EDGES } from "./parse-condition.mjs";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(PW, ...p);
const read = (f, d) => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : d;
const writeAtomic = (f, s) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f + ".tmp", s); fs.renameSync(f + ".tmp", f); };
const OK = new Set(["verified", "repaired", "relevant", "on_topic", "label"]);
const LIST = read(P("conditions", "conditions.json"), []);
const STATE = read(P("conditions", "state.json"), {});
const AUDIT = read(P("citations-conditions.json"), { audits: {} }).audits || {};
const items = read(P("items.json"), []);

// ---------- normalization ----------
const normLabel = s => String(s || "").toLowerCase().normalize("NFKD").replace(/\(.*?\)/g, " ").replace(/\b(hydrochloride|hcl|sulfate|sulphate|mesylate|maleate|fumarate|tartrate|citrate|sodium|potassium|bromide|acetate|succinate|besylate|tosylate|phosphate|salt)\b/g, " ").replace(/[^a-z0-9]+/g, " ").trim();
function normCurie(c) {
  if (!c || typeof c !== "string") return null;
  const m = /^\s*([A-Za-z_.]+)\s*:\s*(\S+?)\s*$/.exec(c.replace(/\?$/, ""));
  if (!m) return null;
  let [, p, v] = m; p = p.toUpperCase();
  if (p === "HPO") p = "HP";
  if (p === "UNIPROT" || p === "UNIPROTKB") { p = "UNIPROT"; v = v.replace(/-\d+$/, "").toUpperCase(); }
  if (p === "HGNC") v = v.replace(/^HGNC:/i, "");
  if (p === "PUBCHEM") v = v.replace(/^CID:?/i, "");
  if (p === "CHEBI") v = v.replace(/^CHEBI:/i, "");
  return `${p}:${v}`;
}
// kind families that may join (a gene never joins a protein)
const FAM = k => ({ target_protein: "protein", enzyme: "protein", kinase: "protein", transducer: "protein", transcription_factor: "protein",
  gene: "gene", compound: "drug", mechanism_class: "drug", metabolite: "drug", active_species: "drug",
  condition: "clin", condition_subtype: "clin", indication: "clin", adverse_effect: "clin", clinical_effect: "clin", phenotype: "clin",
  cellular_process: "process", cell_tissue: "anat", circuit: "anat", second_messenger: "chem", ion: "chem" }[k] || k);
const nodeIds = n => [n.primary_id, ...Object.values(n.xrefs && typeof n.xrefs === "object" ? n.xrefs : {}).flat()].map(normCurie).filter(Boolean);

// ---------- compound-side indexes ----------
const curieIndex = new Map(); // "fam|CURIE" -> Set(compound ids)
const nameIndex = new Map();  // normalized drug name/alias -> Set(item ids)
const pubchemIndex = new Map();
for (const f of fs.readdirSync(P("graphs2")).filter(f => f.endsWith(".json"))) {
  const id = f.replace(/\.json$/, ""), g = read(P("graphs2", f), {});
  for (const n of [...(g.nodes || []), ...(g.overflow?.nodes || [])]) for (const c of nodeIds(n)) {
    const k = FAM(n.kind) + "|" + c; if (!curieIndex.has(k)) curieIndex.set(k, new Set()); curieIndex.get(k).add(id);
  }
  const names = [g.compound?.name, ...(g.compound?.aliases || [])];
  const it = items.find(i => i.id === id); if (it) names.push(it.name);
  for (const nm0 of names.map(normLabel).filter(x => x && x.length >= 4)) {
    // a catalog mechanism class also matches without its literal "mechanism class" suffix,
    // so "5-HT2C antagonist mechanism class" can be named by a condition's "5-HT2C antagonists"
    for (const nm of new Set([nm0, ...(it?.kind === "mechanism_class" ? [nm0.replace(/\s*mechanism class$/, "").trim()] : [])])) {
      if (!nm || nm.length < 4) continue;
      if (!nameIndex.has(nm)) nameIndex.set(nm, new Set()); nameIndex.get(nm).add(id);
    }
  }
  for (const c of [g.compound?.primary_id, ...Object.values(g.compound?.xrefs || {})].map(normCurie).filter(c => c?.startsWith("PUBCHEM:"))) {
    if (!pubchemIndex.has(c)) pubchemIndex.set(c, new Set()); pubchemIndex.get(c).add(id);
  }
}

// molecular-target-level families: shared IDs here are the meaningful condition↔compound bridge
// (a shared second messenger like cAMP or a GO process is real but carries no mechanism information)
const TARGET_FAM = new Set(["protein", "gene"]);

function joinGraph(g) {
  const stats = { vendor_map_nodes: 0, vendor_map_items: new Set(), shared_id_nodes: 0, compounds_sharing: new Set(), compounds_sharing_targets: new Set(), shared_by_kind: {}, targets: [] };
  for (const n of [...(g.nodes || []), ...(g.overflow?.nodes || [])]) {
    const shared = new Set();
    for (const c of nodeIds(n)) for (const id of curieIndex.get(FAM(n.kind) + "|" + c) || []) shared.add(id);
    if (shared.size) {
      n._join = { compounds: [...shared].sort(), n: shared.size };
      stats.shared_id_nodes++;
      shared.forEach(x => stats.compounds_sharing.add(x));
      const fam = FAM(n.kind);
      stats.shared_by_kind[fam] = (stats.shared_by_kind[fam] || 0) + 1;
      if (TARGET_FAM.has(fam)) {
        shared.forEach(x => stats.compounds_sharing_targets.add(x));
        stats.targets.push({ id: n.id, label: n.label, kind: n.kind, layer: n.layer, primary_id: n.primary_id || null, n: shared.size, compounds: [...shared].sort() });
      }
    }
    // vendor-map join (conditions/SCHEMA.md): L0 drug nodes -> items by name / alias / PubChem id.
    // The normalized label is matched exactly AND each item name is matched as a whole token-phrase
    // inside it, so member drugs named inside parentheses or slash lists join too
    // ("Benzodiazepines (clonazepam)" -> clonazepam). Token-boundary only, never a raw substring.
    if (["compound", "mechanism_class", "active_species", "metabolite"].includes(n.kind)) {
      const ln = normLabel(n.label);
      const vm = new Set([...(nameIndex.get(ln) || [])]);
      if (ln.length >= 4) {
        const hay = " " + ln + " ";
        for (const [nm, ids] of nameIndex) if (nm !== ln && nm.length >= 4 && hay.includes(" " + nm + " ")) ids.forEach(x => vm.add(x));
      }
      for (const c of nodeIds(n).filter(c => c.startsWith("PUBCHEM:"))) (pubchemIndex.get(c) || []).forEach(x => vm.add(x));
      if (vm.size) { n.xrefs = { ...(n.xrefs && typeof n.xrefs === "object" ? n.xrefs : {}), vendor_map: [...vm].sort().join(",") }; stats.vendor_map_nodes++; vm.forEach(x => stats.vendor_map_items.add(x)); }
    }
  }
  stats.targets.sort((a, b) => b.n - a.n || String(a.label).localeCompare(String(b.label)));
  return { vendor_map_nodes: stats.vendor_map_nodes, vendor_map_items: [...stats.vendor_map_items].sort(), shared_id_nodes: stats.shared_id_nodes, compounds_sharing: stats.compounds_sharing.size, compounds_sharing_ids: [...stats.compounds_sharing].sort(), compounds_sharing_targets: stats.compounds_sharing_targets.size, shared_by_kind: stats.shared_by_kind, targets: stats.targets };
}

// ---------- replication: r1 vs r2 ----------
const nodeKey = n => nodeIds(n)[0] ? FAM(n.kind) + "|" + nodeIds(n)[0] : FAM(n.kind) + "|~" + normLabel(n.label);
function replicate(a, b) {
  const nodesA = [...(a.nodes || []), ...(a.overflow?.nodes || [])], nodesB = [...(b.nodes || []), ...(b.overflow?.nodes || [])];
  const keysA = new Map(), keysB = new Map();
  for (const n of nodesA) for (const k of [nodeKey(n), FAM(n.kind) + "|~" + normLabel(n.label)]) if (!keysA.has(k)) keysA.set(k, n.id);
  const mapBA = new Map();
  for (const n of nodesB) {
    for (const k of [nodeKey(n), FAM(n.kind) + "|~" + normLabel(n.label)]) { if (keysA.has(k)) { mapBA.set(n.id, keysA.get(k)); break; } }
    keysB.set(nodeKey(n), n.id);
  }
  const matchedA = new Set(mapBA.values());
  const edgeKey = (e, map) => `${map ? map.get(e.source) : e.source}>${map ? map.get(e.target) : e.target}>${Math.sign(+e.sign || 0)}`;
  const edgesA = [...(a.edges || []), ...(a.overflow?.edges || [])], edgesB = [...(b.edges || []), ...(b.overflow?.edges || [])];
  const ekA = new Set(edgesA.map(e => edgeKey(e)));
  const ekB = new Set(edgesB.filter(e => mapBA.has(e.source) && mapBA.has(e.target)).map(e => edgeKey(e, mapBA)));
  return { mapBA, matchedA, ekA, ekB, edgeKey,
    stats: { nodes_base: nodesA.length, nodes_rep: nodesB.length, nodes_both: matchedA.size, edges_base: edgesA.length, edges_rep: edgesB.length, edges_both: [...ekA].filter(k => ekB.has(k)).length } };
}

function auditFor(key, eid) { return (AUDIT[key] || {})[eid] || []; }
function prepare(g, auditKeyOf) {
  const { errs, warns } = validateCondition(g);
  for (const e of [...(g.edges || []), ...(g.overflow?.edges || [])]) {
    const fixed = COND_EDGES[e.type]; if (fixed === 1 || fixed === -1) e.sign = fixed;
    if (!e.evidence || typeof e.evidence !== "object") e.evidence = {};
    const checks = auditKeyOf(e);
    e.evidence.cite_audit = checks;
    e.evidence.cite_ok = checks.length ? checks.some(c => OK.has(c.status)) : null;
  }
  g.validation = { errors: errs, warnings: warns };
  return g;
}

const out = [], search = {}, joins = {};
for (const c of LIST) {
  const r1 = read(P("conditions", "runs", `${c.id}.r1.json`)), r2 = read(P("conditions", "runs", `${c.id}.r2.json`));
  const ok = (g, run) => g && ["done", "truncated"].includes(STATE[`${c.id}.${run}`]?.status) && (g.nodes || []).length;
  // base = the usable run with fewer schema errors (tie: r1); the other usable run is the replicate unioned in.
  // A run with dangling references (e.g. hypothesis nodes named but never listed) keeps them, reported, never repaired.
  const runs = [["r1", r1], ["r2", r2]].filter(([r, g]) => ok(g, r)).map(([r, g]) => ({ r, g, errs: validateCondition(g).errs.length, trunc: !!g._truncated }))
    .sort((x, y) => (x.trunc - y.trunc) || (x.errs - y.errs) || x.r.localeCompare(y.r));
  const A = runs[0]?.g || null, B = runs[1]?.g || null;
  const baseRun = runs[0]?.r || "r1", repRun = runs[1]?.r || null;
  const it = { id: "k:" + c.id, name: c.name.replace(/^./, s => s.toUpperCase()), kind: "condition", families: [c.id === "restless_legs_syndrome" ? "Differential (not EPS)" : "EPS conditions"],
    vendors: [], status: "condition graph", mapNote: c.scope, partial: !!A?._truncated,
    // failed only when every run that exists ended without a usable graph (in-flight runs are pending)
    graph: A ? "ready" : ["r1", "r2"].map(r => STATE[`${c.id}.${r}`]).some(s => s && !["error", "parse_failed", "wrong_shape", "truncated", "done"].includes(s.status)) || !STATE[`${c.id}.r1`] ? "pending" : "failed" };
  if (!A) { out.push(it); continue; }
  const base = JSON.parse(JSON.stringify(A));
  let merged = JSON.parse(JSON.stringify(A)), rep = null;
  if (B) {
    rep = replicate(A, B); Object.assign(rep.stats, { base_run: baseRun, rep_run: repRun });
    for (const n of [...(base.nodes || []), ...(base.overflow?.nodes || [])]) n._rep = rep.matchedA.has(n.id);
    for (const e of [...(base.edges || []), ...(base.overflow?.edges || [])]) e._rep = rep.ekB.has(rep.edgeKey(e));
    // union: r2-only nodes and edges, remapped onto r1 ids where the endpoints matched
    const idOf = id => rep.mapBA.get(id) || repRun + ":" + id;
    for (const n of [...(merged.nodes || []), ...(merged.overflow?.nodes || [])]) n._rep = rep.matchedA.has(n.id);
    for (const e of [...(merged.edges || []), ...(merged.overflow?.edges || [])]) e._rep = rep.ekB.has(rep.edgeKey(e));
    const addN = (B.nodes || []).filter(n => !rep.mapBA.has(n.id)).map(n => ({ ...n, id: repRun + ":" + n.id, _p2: repRun, _src_id: n.id }));
    const seen = new Set([...(merged.edges || []), ...(merged.overflow?.edges || [])].map(e => rep.edgeKey(e)));
    const addE = (B.edges || []).map(e => ({ ...e, id: repRun + ":" + e.id, source: idOf(e.source), target: idOf(e.target), _p2: repRun, _src_id: e.id }))
      .filter(e => !seen.has(`${e.source}>${e.target}>${Math.sign(+e.sign || 0)}`));
    merged.nodes = [...(merged.nodes || []), ...addN];
    merged.edges = [...(merged.edges || []), ...addE];
    merged.pass2 = { turns: [{ turn: repRun, article_id: STATE[`${c.id}.${repRun}`]?.article_id || null, truncated: !!B._truncated,
      counts: { add_nodes: addN.length, add_edges: addE.length, revise: 0, retract: 0 }, summary: B.summary || "" }] };
    merged.searched_not_found = [...(A.searched_not_found || []), ...(B.searched_not_found || []).map(s => ({ ...s, run: repRun }))];
    merged.warnings = [...(A.warnings || []), ...(B.warnings || []).map(w => `[${repRun}] ${typeof w === "string" ? w : JSON.stringify(w)}`)];
  }
  const keyA = `${c.id}.${baseRun}`, keyB = `${c.id}.${repRun}`;
  const jb = joinGraph(base), jm = B ? joinGraph(merged) : jb; // each view reports its own joins
  const prov = (run, g) => ({ run, article_id: STATE[`${c.id}.${run}`]?.article_id || null, asked_at: STATE[`${c.id}.${run}`]?.asked_at || null, done_at: STATE[`${c.id}.${run}`]?.done_at || null, truncated: !!g?._truncated });
  for (const g of [base, merged]) {
    g._condition_id = c.id;
    g.provenance = { model: "OpenEvidence Snow", base_run: baseRun, runs: [prov(baseRun, A), ...(B ? [prov(repRun, B)] : [])], article_id: STATE[keyA]?.article_id || null, done_at: STATE[keyA]?.done_at || null };
    g.replication = rep?.stats || null;
    g.joins = g === base ? jb : jm;
  }
  prepare(base, e => auditFor(keyA, e.id));
  prepare(merged, e => e._p2 && e._p2 === repRun ? auditFor(keyB, e._src_id) : auditFor(keyA, e.id));
  writeAtomic(P("conditions", `${c.id}.json`), JSON.stringify(base, null, 1));
  writeAtomic(P("conditions2", `${c.id}.json`), JSON.stringify(merged, null, 1));
  writeAtomic(P("data", "k", `${c.id}.js`), `(window.PATHWAYS_G=window.PATHWAYS_G||{})[${JSON.stringify(it.id)}]=` + JSON.stringify({ base, merged }) + ";\n");
  it.p2 = B ? { done: true, turns: [repRun], add: merged.pass2.turns[0].counts.add_edges, rev: 0, ret: 0 } : null;
  it.replication = rep?.stats || null;
  it.joins = { vendor_map_items: jm.vendor_map_items, compounds_sharing: jm.compounds_sharing, targets: jm.targets.slice(0, 12).map(t => ({ label: t.label, n: t.n })), base: { vendor_map_items: jb.vendor_map_items, compounds_sharing: jb.compounds_sharing } };
  search[it.id] = [...(merged.nodes || []), ...(merged.overflow?.nodes || [])].map(n => n.label).join(" | ").toLowerCase();
  joins[it.id] = { base: jb, merged: jm };
  out.push(it);
}
const ready = out.filter(i => i.graph === "ready").length;
writeAtomic(P("data", "conditions.js"), "window.PATHWAYS_COND=" + JSON.stringify({ generated: new Date().toISOString(), counts: { ready, total: out.length }, items: out, search, joins }) + ";\n");
console.log(`conditions: ${ready}/${out.length} ready`);
for (const i of out) console.log(`  ${i.id}: ${i.graph}${i.replication ? ` · base ${i.replication.base_run}; in both runs: nodes ${i.replication.nodes_both} of ${i.replication.nodes_base}|${i.replication.nodes_rep}, edges ${i.replication.edges_both} of ${i.replication.edges_base}|${i.replication.edges_rep}` : ""}${i.joins ? ` · vendor-map items ${i.joins.vendor_map_items.length} [${i.joins.vendor_map_items.join(",")}] · compounds sharing ids ${i.joins.compounds_sharing}` : ""}`);
