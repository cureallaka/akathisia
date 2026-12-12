// Validator for condition graphs (schema cond-1.0, conditions/SCHEMA.md). Reuses the compound parser's JSON
// extraction/repair (extractJson, normalize, citeOf) and its edge-type signs; adds the condition kinds, the
// layer-null meta planes (risk_factor, hypothesis), O1-O5 grades, evidence.status and hypothesis gating.
import fs from "node:fs";
import { extractJson, normalize, citeOf, EDGE_TYPES as COMPOUND_EDGES } from "./parse.mjs";

export const COND_EDGES = {
  ...COMPOUND_EDGES,
  induces: 1, predisposes: 1, protects_against: -1,
  measured_by: 0, increased_in: 1, decreased_in: -1, associated_with: 0, has_phenotype: 0,
  subtype_of: 0, differential_of: 0, comorbid_with: 0,
  supports: 1, contradicts: -1, competes_with: 0, subsumes: 0,
};
// kinds the compound schema has but a condition graph should not use (B'): formulation chains, blends, placeholders
const DISCOURAGED_KINDS = new Set(["formulation", "blend", "placeholder", "indication", "clinical_effect", "adverse_effect"]);
export const COND_KINDS = new Set(["compound", "mechanism_class", "metabolite", "active_species", "target_protein", "transducer",
  "second_messenger", "ion", "kinase", "enzyme", "transcription_factor", "gene", "cellular_process", "cell_tissue", "circuit",
  "phenotype", "condition", "condition_subtype", "biomarker", "clinical_measure", "risk_factor", "hypothesis", ...DISCOURAGED_KINDS]);
const META_KINDS = new Set(["risk_factor", "hypothesis"]);
const GRADES = new Set(["E0", "E1", "E2", "E3", "E4", "E5", "E6", "O1", "O2", "O3", "O4", "O5"]);
const CITED = new Set(["E1", "E2", "E3", "E4", "O1", "O2", "O3", "O4", "O5"]);
const STATUS = new Set(["established", "supported", "contested", "refuted"]);
const CAP_LAYER = l => (l === 0 || l === 10 ? 12 : 8);

export function validateCondition(g) {
  const errs = [], warns = [];
  if (!g.condition?.name) errs.push("condition.name missing");
  const nodes = [...(g.nodes || [])], ov = g.overflow || {};
  const all = new Map();
  for (const n of [...nodes, ...(ov.nodes || [])]) {
    if (!n.id) { errs.push("node without id"); continue; }
    if (all.has(n.id)) errs.push(`duplicate node id ${n.id}`);
    all.set(n.id, n);
    const meta = META_KINDS.has(n.kind);
    if (n.layer == null) { if (!meta) errs.push(`node ${n.id} (${n.kind}) has no layer`); }
    else if (!Number.isInteger(n.layer) || n.layer < 0 || n.layer > 10) errs.push(`node ${n.id} bad layer ${n.layer}`);
    else if (meta) warns.push(`node ${n.id} (${n.kind}) has layer ${n.layer}; meta-plane kinds take layer null`);
    if (!COND_KINDS.has(n.kind)) warns.push(`node ${n.id} unknown kind ${n.kind}`);
    else if (DISCOURAGED_KINDS.has(n.kind)) warns.push(`node ${n.id} uses compound-schema kind ${n.kind}`);
    if (n.kind === "hypothesis" && !STATUS.has(n.status) && !["leading", "historical"].includes(n.status)) warns.push(`hypothesis ${n.id} status ${n.status}`);
  }
  const focus = nodes.filter(n => n.kind === "condition" && n.focus);
  if (focus.length !== 1) warns.push(`${focus.length} focus condition nodes (expected 1)`);
  const perLayer = {}, meta = { hypothesis: 0, risk_factor: 0 };
  nodes.forEach(n => { if (n.layer != null) perLayer[n.layer] = (perLayer[n.layer] || 0) + 1; if (n.kind in meta) meta[n.kind]++; });
  for (const [l, c] of Object.entries(perLayer)) if (c > CAP_LAYER(+l)) warns.push(`layer ${l} has ${c} nodes (cap ${CAP_LAYER(+l)})`);
  if (meta.hypothesis > 6) warns.push(`${meta.hypothesis} hypothesis nodes (cap 6)`);
  if (meta.risk_factor > 8) warns.push(`${meta.risk_factor} risk_factor nodes (cap 8)`);
  if (nodes.length > 40) warns.push(`${nodes.length} nodes (cap 40)`);
  if ((g.edges || []).length > 60) warns.push(`${g.edges.length} edges (cap 60)`);
  if (g._truncated) warns.push("answer was cut off mid-JSON; graph recovered up to the last complete element");
  const eids = new Set(), ovEdges = new Set(ov.edges || []);
  for (const e of [...(g.edges || []), ...(ov.edges || [])]) {
    const tag = `edge ${e.id}`, E = ovEdges.has(e) ? warns : errs;
    if (eids.has(e.id)) E.push(`duplicate ${tag}`);
    eids.add(e.id);
    const s = all.get(e.source), t = all.get(e.target);
    if (!s) E.push(`${tag} unknown source ${e.source}`);
    if (!t) E.push(`${tag} unknown target ${e.target}`);
    if (!(e.type in COND_EDGES)) warns.push(`${tag} unknown type ${e.type}`);
    else { const x = COND_EDGES[e.type]; if (x !== null && x !== 0 && e.sign !== x) warns.push(`${tag} sign ${e.sign} vs ${e.type}`); }
    if (s && t && s.layer != null && t.layer != null && s.layer > t.layer && !e.feedback) warns.push(`${tag} goes backward L${s.layer}->L${t.layer} without feedback`);
    const ev = e.evidence || {};
    if (!GRADES.has(ev.grade)) E.push(`${tag} bad grade ${ev.grade}`);
    if (ev.status != null && !STATUS.has(ev.status)) warns.push(`${tag} status ${ev.status}`);
    const cites = (Array.isArray(ev.citations) ? ev.citations : []).map(citeOf).filter(c => c.id || c.title);
    if (CITED.has(ev.grade) && !cites.length) E.push(`${tag} ${ev.grade} with no citation`);
    if (!cites.length && !CITED.has(ev.grade) && ev.inferred !== true) warns.push(`${tag} ${ev.grade} uncited and not flagged inferred`);
    for (const c of cites) if (c.id && !/^(PMID:\d+|DOI:10\.\d+\/\S+|LABEL:.+)$/i.test(c.id)) warns.push(`${tag} odd citation id ${c.id}`);
    // hypothesis gating: an edge inside a non-established account may not be "established"
    const hyps = (Array.isArray(e.hypothesis_id) ? e.hypothesis_id : e.hypothesis_id ? [e.hypothesis_id] : []).map(h => all.get(h));
    for (const [k, h] of hyps.entries()) if (!h) warns.push(`${tag} hypothesis_id ${e.hypothesis_id[k] ?? e.hypothesis_id} not a node`);
    if (ev.status === "established" && hyps.some(h => h && h.status !== "established")) E.push(`${tag} status established inside non-established hypothesis`);
  }
  return { errs, warns };
}

export function parseCondition(md) {
  const g = normalize(extractJson(md));
  return { g, ...validateCondition(g) };
}

if (process.argv[1]?.endsWith("parse-condition.mjs") && process.argv[2]) {
  const { g, errs, warns } = parseCondition(fs.readFileSync(process.argv[2], "utf8"));
  console.log(g.condition?.name, `nodes=${g.nodes?.length} edges=${g.edges?.length} overflow=${g.overflow?.nodes?.length || 0}/${g.overflow?.edges?.length || 0}`);
  console.log("errors:", errs);
  console.log("warnings:", warns);
}
