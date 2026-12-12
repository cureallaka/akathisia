// Target browser — reverse index over the molecular-target-level nodes of every graphs2 graph.
// Zero OpenEvidence asks. Reads pathways/graphs2/*.json + items.json, writes pathways/data/targets.js:
//   window.PATHWAYS_TARGETS = {generated, counts:{targets, targetNodes, compoundsCovered, labelOnlyNodes},
//                              targets:[...], labelOnly:[...]}
// Merge key: kind family (protein | gene, the build-conditions.mjs FAM map) + first normalized CURIE
// (normCurie exactly as in build-conditions.mjs: HPO→HP, UniProt -N isoform suffix stripped, HGNC/PubChem/
// ChEBI prefixes stripped). Labels alone never join mechanism nodes: a target-ish node with no usable CURIE
// stays out of the index and is listed separately in labelOnly (grouped by identical label text for browsing
// only, marked idless — a display rollup, not an identity merge, and never joined to identified targets).
// Edge records are read from the graphs as-is — sign, grade, tier, salience, via, quant, citation count are
// never altered; only counts and derived flags (e2e: the edge starts at a compound-side node; out: the edge
// leaves the target; ret: the edge is a marked retraction) are added. Grades are never resolved or re-checked.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(PW, ...p);
const read = f => JSON.parse(fs.readFileSync(P(f), "utf8"));
// write-then-rename, so a page opened mid-refresh never loads half a file (explicit utf8, no BOM)
const writeAtomic = (f, s) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f + ".tmp", s, "utf8"); fs.renameSync(f + ".tmp", f); };

const items = read("items.json");
const ITEM = new Map(items.map(i => [i.id, i]));

// ---------- normalization (verbatim conventions from tools/build-conditions.mjs) ----------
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

// ---------- the index ----------
const TARGET_KINDS = new Set(["target_protein", "enzyme", "kinase", "transducer", "gene"]);
// node kinds from which an edge counts as a direct compound→target connection (the e2e flag)
const COMPOUND_SIDE = new Set(["compound", "mechanism_class", "metabolite", "active_species", "blend", "formulation"]);
const nodeIds = n => [n.primary_id, ...Object.values(n.xrefs && typeof n.xrefs === "object" ? n.xrefs : {}).flat()].map(normCurie).filter(Boolean);

const targets = new Map();   // "protein|UNIPROT:P14416" -> merged target
const labelOnly = new Map(); // "gene|~some label"      -> idless display rollup
const counts = { targets: 0, targetNodes: 0, compoundsCovered: 0, labelOnlyNodes: 0 };
const topFreq = map => [...map.entries()].sort((a, b) => b[1] - a[1] || String(a[0]).localeCompare(String(b[0])))[0]?.[0] ?? null;

function edgeRec(e, flags) {
  const ev = e.evidence && typeof e.evidence === "object" ? e.evidence : {};
  const r = {};
  if (e.type != null) r.type = e.type;
  if (e.sign != null) r.sign = e.sign;
  if (ev.grade) r.grade = ev.grade;
  if (e.tier) r.tier = e.tier;
  if (e.salience != null) r.salience = e.salience;
  if (e.via) r.via = Array.isArray(e.via) ? e.via.join(", ") : String(e.via);
  const q = e.quant && typeof e.quant === "object" ? e.quant : null;
  if (q) { const s = [q.metric, q.value, q.unit].filter(v => v != null).join(" ").trim(); if (s) r.quant = s; }
  r.citations = Array.isArray(ev.citations) ? ev.citations.length : (ev.citations ? 1 : 0);
  if (flags.e2e) r.e2e = 1;      // the edge starts at a compound-side node (direct compound→target edge)
  if (flags.out) r.out = 1;      // the edge leaves the target (target is the source)
  if (e._retracted) r.ret = 1;   // the graph carries this edge as retracted; shown as-is, never dropped
  return r;
}

let graphs = 0, oddGrades = new Map(), oddSigns = new Map(), retractedEdges = 0;
for (const f of fs.readdirSync(P("graphs2")).filter(f => f.endsWith(".json")).sort()) {
  const id = f.replace(/\.json$/, ""), g = read(path.join("graphs2", f));
  graphs++;
  const nodes = [...(g.nodes || []), ...(g.overflow?.nodes || [])];
  const byId = new Map(nodes.map(n => [n.id, n]));
  const keyOf = new Map(); // node id -> merged-target key (target-ish nodes carrying a CURIE)
  const it = ITEM.get(id);
  const cname = it?.name || g.compound?.name || id;
  const cvend = it?.vendors || [];
  const cAk = !!g.akathisia;
  // 1) register every target-ish node (merged when it carries a CURIE, label-only otherwise)
  for (const n of nodes) {
    if (!TARGET_KINDS.has(n.kind)) continue;
    counts.targetNodes++;
    const ids = nodeIds(n);
    if (ids.length) {
      const key = FAM(n.kind) + "|" + ids[0];
      let t = targets.get(key);
      if (!t) targets.set(key, t = { key, labels: new Map(), kinds: new Map(), pids: new Map(), ids: new Map(), compounds: new Map(), ev: {}, edge_n: 0, akN: 0 });
      t.labels.set(n.label, (t.labels.get(n.label) || 0) + 1);
      t.kinds.set(n.kind, (t.kinds.get(n.kind) || 0) + 1);
      if (n.primary_id) t.pids.set(n.primary_id, (t.pids.get(n.primary_id) || 0) + 1);
      for (const c of ids) t.ids.set(c, (t.ids.get(c) || 0) + 1);
      keyOf.set(n.id, key);
      if (!t.compounds.has(id)) {
        t.compounds.set(id, { id, name: cname, vendors: cvend, ak: cAk ? 1 : undefined, edge_n: 0, edges: [] });
        if (cAk) t.akN++;
      }
    } else {
      counts.labelOnlyNodes++;
      const lk = FAM(n.kind) + "|~" + normLabel(n.label);
      let lo = labelOnly.get(lk);
      if (!lo) labelOnly.set(lk, lo = { key: lk, labels: new Map(), kinds: new Map(), fam: FAM(n.kind), compounds: new Map(), n: 0 });
      lo.labels.set(n.label, (lo.labels.get(n.label) || 0) + 1);
      lo.kinds.set(n.kind, (lo.kinds.get(n.kind) || 0) + 1);
      lo.n++;
      lo.compounds.set(id, { id, name: cname });
    }
  }
  // 2) every edge incident to a target-ish node, read as-is
  for (const e of [...(g.edges || []), ...(g.overflow?.edges || [])]) {
    for (const end of ["source", "target"]) {
      const key = keyOf.get(e[end]);
      if (!key) continue;
      const t = targets.get(key), cp = t.compounds.get(id);
      cp.edges.push(edgeRec(e, { e2e: COMPOUND_SIDE.has(byId.get(e.source)?.kind), out: end === "source" }));
      cp.edge_n++; t.edge_n++;
      const grade = e.evidence && typeof e.evidence === "object" ? e.evidence.grade : null;
      const gk = grade || "?"; t.ev[gk] = (t.ev[gk] || 0) + 1;
      if (grade && !/^E[0-6]$/.test(grade)) oddGrades.set(grade, (oddGrades.get(grade) || 0) + 1);
      if (!grade) oddGrades.set("(none)", (oddGrades.get("(none)") || 0) + 1);
      if (e.sign != null && ![-1, 0, 1].includes(e.sign)) oddSigns.set(String(e.sign), (oddSigns.get(String(e.sign)) || 0) + 1);
      if (e._retracted) retractedEdges++;
    }
  }
}

// ---------- output ----------
const targetsOut = [...targets.values()].map(t => {
  const compounds = [...t.compounds.values()].sort((a, b) => b.edges.length - a.edges.length || a.name.localeCompare(b.name));
  for (const cp of compounds) { cp.edge_n = cp.edges.length; if (!cp.ak) delete cp.ak; if (!cp.vendors.length) delete cp.vendors; }
  const xrefs = {};
  for (const c of [...t.ids.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))) {
    const [p, v] = c[0].split(":");
    (xrefs[p] = xrefs[p] || []).push(v);
  }
  const ev = {}; for (const k of ["E1", "E2", "E3", "E4", "E5", "E6", "E0"]) if (t.ev[k]) ev[k] = t.ev[k];
  for (const [k, v] of Object.entries(t.ev)) if (!(k in ev)) ev[k] = v; // any grade outside E0..E6, and "?" for none stated
  const vendors = [...new Set(compounds.flatMap(c => c.vendors || []))].sort();
  const srch = [...t.labels.keys(), ...t.kinds.keys(), topFreq(t.pids), ...t.ids.keys(),
    ...compounds.flatMap(c => [c.name, c.id]), ...vendors].join(" ").toLowerCase();
  return {
    key: t.key, label: topFreq(t.labels), kind: topFreq(t.kinds), primary_id: topFreq(t.pids), xrefs,
    nCompounds: compounds.length, edge_n: t.edge_n, ev, akN: t.akN || 0, vendors, compounds, srch,
  };
}).sort((a, b) => b.nCompounds - a.nCompounds || a.label.localeCompare(b.label));
counts.targets = targetsOut.length;
counts.compoundsCovered = new Set(targetsOut.flatMap(t => t.compounds.map(c => c.id))).size;

const labelOnlyOut = [...labelOnly.values()].map(lo => ({
  key: lo.key, label: topFreq(lo.labels), kind: topFreq(lo.kinds), fam: lo.fam, n: lo.n,
  compounds: [...lo.compounds.values()].sort((a, b) => a.name.localeCompare(b.name)),
})).sort((a, b) => b.n - a.n || a.label.localeCompare(b.label));

let out = { generated: new Date().toISOString(), counts, targets: targetsOut, labelOnly: labelOnlyOut };
let json = JSON.stringify(out);
if (Buffer.byteLength(json, "utf8") > 4 * 1024 * 1024) { // keep the file compact: drop the via/quant fields
  for (const t of out.targets) for (const c of t.compounds) for (const e of c.edges) { delete e.via; delete e.quant; }
  out._note = "via and quant summaries omitted to keep the data file under the size cap; edges keep type, sign, grade, tier, salience and citation count";
  json = JSON.stringify(out);
}
writeAtomic(P("data", "targets.js"), "window.PATHWAYS_TARGETS=" + json + ";\n");

// ---------- console ----------
const noTarget = new Set(fs.readdirSync(P("graphs2")).filter(f => f.endsWith(".json")).map(f => f.replace(/\.json$/, "")));
for (const t of targetsOut) for (const c of t.compounds) noTarget.delete(c.id);
console.log(`targets: ${counts.targets} merged targets over ${counts.targetNodes} target-ish node instances `
  + `(${TARGET_KINDS.size ? "target_protein/enzyme/kinase/transducer/gene" : ""}) in ${graphs} graphs2 graphs; `
  + `${counts.compoundsCovered} compounds covered, ${noTarget.size} without a merged-target touch`
  + `${noTarget.size ? ` [${[...noTarget].sort().join(",")}]` : ""}; `
  + `${counts.labelOnlyNodes} label-only nodes in ${labelOnlyOut.length} idless groups (not merged)`);
console.log(`data: ${(fs.statSync(P("data", "targets.js")).size / 1024).toFixed(0)} KB`
  + `${out._note ? " (compact mode: via/quant dropped)" : ""}`
  + `${retractedEdges ? ` · ${retractedEdges} retracted edge records carried with ret:1` : ""}`
  + `${oddGrades.size ? ` · grades outside E0..E6: ${[...oddGrades.entries()].map(([k, v]) => `${k}×${v}`).join(", ")}` : ""}`
  + `${oddSigns.size ? ` · signs outside -1/0/1: ${[...oddSigns.entries()].map(([k, v]) => `${k}×${v}`).join(", ")}` : ""}`);
console.log("top 20 targets by compound count:");
for (const [i, t] of targetsOut.slice(0, 20).entries()) {
  const mix = ["E1", "E2", "E3", "E4", "E5", "E6", "E0"].filter(g => t.ev[g]).map(g => `${g}:${t.ev[g]}`).join(" ");
  console.log(`  ${String(i + 1).padStart(2)}. ${String(t.nCompounds).padStart(3)}cpd ${String(t.edge_n).padStart(4)}edg `
    + `${t.label}  [${t.kind}${t.primary_id ? " · " + t.primary_id : ""}]${t.akN ? ` · ak:${t.akN}` : ""}${mix ? "  " + mix : ""}`);
}
