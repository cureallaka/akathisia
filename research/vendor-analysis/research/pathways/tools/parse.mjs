// Extracts the fenced JSON from an OE answer and validates it against schema 1.1/1.2 (PROMPT_TEMPLATE.txt).
import fs from "node:fs";

export const EDGE_TYPES = {
  binds: 0, agonist: 1, partial_agonist: 1, antagonist: -1, inverse_agonist: -1, pam: 1, nam: -1,
  inhibits_enzyme: -1, activates_enzyme: 1, substrate_of: 0, metabolized_to: 0, delivers: 0,
  phosphorylates: 1, dephosphorylates: -1, channel_open: 1, channel_block: -1, transporter_inhibition: -1,
  transporter_substrate: 0, releases: 1, increases_level: 1, decreases_level: -1, expression_up: 1,
  expression_down: -1, translocation: null, cleaves: null, upstream_activates: 1, upstream_inhibits: -1,
  causes: 1, ameliorates: -1, worsens: 1, treats: -1, adverse_effect: 1, exemplar_of: 0, component_of: 0,
};
export const NODE_KINDS = new Set(["compound", "formulation", "blend", "mechanism_class", "metabolite", "active_species",
  "target_protein", "transducer", "second_messenger", "ion", "kinase", "enzyme", "transcription_factor", "gene",
  "cellular_process", "cell_tissue", "circuit", "phenotype", "clinical_effect", "adverse_effect", "indication", "placeholder"]);
const GRADES = new Set(["E0", "E1", "E2", "E3", "E4", "E5", "E6"]);

// Schema 1.1 cites are strings ("PMID:n"); 1.2 cites are {id, title, year}. Normalizes both.
export function citeOf(c) {
  if (c == null) return { id: null, title: null, year: null };
  const o = typeof c === "object" ? c : { id: c };
  let id = o.id == null ? null : String(o.id).trim();
  if (id) id = id.replace(/^pmid:\s*/i, "PMID:").replace(/^doi:\s*/i, "DOI:").replace(/^(DOI:)https?:\/\/(dx\.)?doi\.org\//i, "$1").replace(/^label:\s*/i, "LABEL:");
  if (id && /^10\.\d+\//.test(id)) id = "DOI:" + id;
  // "PMID:22608068 (Buspirone: What Is It All About?)": keep the identifier; the trailing text is a description
  const tail = id && /^(PMID:\d+|DOI:10\.\d+\/[^\s,;()]+?)[.,;]?\s+\S/i.exec(id);
  if (tail) id = tail[1];
  if (id && /^\d{5,9}$/.test(id)) id = "PMID:" + id;
  return { id: id || null, title: o.title ? String(o.title).trim() : null, year: o.year ?? null };
}
const FENCE = "`".repeat(3);

// OE sometimes appends citation markers like [3] after values, or leaves trailing commas
const tidy = t => t.replace(/\[(\d+(?:,\s*\d+)*)\](?=\s*[,}\]\n])/g, "").replace(/,\s*([}\]])/g, "$1");

// Two slips Snow makes in long JSON, repaired where JSON.parse reports them (up to 20 repairs):
// - a dropped closing quote, {"value": ">=10, "unit": ...}: the string ends at the next quote and parsing
//   fails just after it, so close the string before that ", " instead;
// - a dropped closing brace, {"id": "e2", "evidence": {...},\n {"id": "e3"...: the next array element lands
//   inside the unclosed object ("Expected double-quoted property name" at its "{"), so close it before the ",".
function parseWithQuoteRepair(text) {
  for (let i = 0; i < 20; i++) {
    try { return JSON.parse(text); }
    catch (e) {
      const p = +(/position (\d+)/.exec(e.message) || [])[1];
      if (isNaN(p)) throw e;
      const quote = /after (property value|array element)/.test(e.message) && /,\s*"$/.exec(text.slice(Math.max(0, p - 6), p));
      const brace = /double-quoted property name/.test(e.message) && text[p] === "{" && /,\s*$/.exec(text.slice(Math.max(0, p - 40), p));
      if (quote) { const at = p - quote[0].length; text = text.slice(0, at) + '"' + text.slice(at); }
      else if (brace) { const at = p - brace[0].length; text = text.slice(0, at) + "}" + text.slice(at); }
      else throw e;
    }
  }
  return JSON.parse(text);
}

// A cut-off answer: keep everything up to the last complete value inside an object/array, then close
// the brackets still open at that point. Returns null if nothing usable survives.
function closeTruncated(text) {
  const stack = []; let inStr = false, esc = false, cut = null;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (inStr) { if (esc) esc = false; else if (ch === "\\") esc = true; else if (ch === '"') inStr = false; continue; }
    if (ch === '"') inStr = true;
    else if (ch === "{" || ch === "[") stack.push(ch);
    else if (ch === "}" || ch === "]") { stack.pop(); if (stack.length) cut = { at: i + 1, open: [...stack] }; }
  }
  if (!cut) return null;
  const closers = cut.open.reverse().map(c => (c === "{" ? "}" : "]")).join("");
  return text.slice(0, cut.at).replace(/,\s*$/, "") + closers;
}

// Largest fenced json block; falls back to the outermost {...} span, then to a truncated tail.
export function extractJson(md) {
  const re = new RegExp(FENCE + "json\\s*\\n([\\s\\S]*?)\\n" + FENCE, "g");
  const blocks = [...md.matchAll(re)].map(m => m[1]);
  let text = blocks.sort((a, b) => b.length - a.length)[0];
  const fenced = !!text;
  if (!text) {
    const a = md.indexOf("{"), b = md.lastIndexOf("}");
    if (a < 0 || b < a) throw new Error("no JSON found");
    text = md.slice(a, b + 1);
  }
  try { return JSON.parse(text); } catch {}
  try { return parseWithQuoteRepair(tidy(text)); }
  catch (e) {
    if (fenced) throw e;
    // no closing fence: the answer was cut off mid-JSON
    const closed = closeTruncated(tidy(md.slice(md.indexOf("{"))));
    if (!closed) throw e;
    const g = parseWithQuoteRepair(tidy(closed));
    g._truncated = true;
    return g;
  }
}

// Overflow "edges" that carry only a note (no source/target) are omission notes, not edges.
export function normalize(g) {
  const ov = g.overflow;
  if (!ov) return g;
  // an overflow copy of a node already in the main graph adds nothing (and would be a duplicate id)
  const main = new Set((g.nodes || []).map(n => n.id));
  if (Array.isArray(ov.nodes)) ov.nodes = ov.nodes.filter(n => !main.has(n.id));
  if (!Array.isArray(ov.edges)) return g;
  const notes = ov.edges.filter(e => !e.source && !e.target && e.note);
  if (notes.length) {
    ov.edges = ov.edges.filter(e => !notes.includes(e));
    ov.notes = [...(ov.notes || []), ...notes.map(e => e.note)];
  }
  return g;
}

export function validate(g) {
  const errs = [], warns = [], errsMain = errs;
  if (!g.compound?.name) errs.push("compound.name missing");
  const nodes = [...(g.nodes || [])], edges = [...(g.edges || [])];
  const ov = g.overflow || { nodes: [], edges: [] };
  const all = new Map();
  for (const n of [...nodes, ...(ov.nodes || [])]) {
    if (!n.id) { errs.push("node without id"); continue; }
    if (all.has(n.id)) errs.push(`duplicate node id ${n.id}`);
    all.set(n.id, n);
    if (!Number.isInteger(n.layer) || n.layer < 0 || n.layer > 10) errs.push(`node ${n.id} bad layer ${n.layer}`);
    if (!NODE_KINDS.has(n.kind)) warns.push(`node ${n.id} unknown kind ${n.kind}`);
  }
  const perLayer = {};
  nodes.forEach(n => perLayer[n.layer] = (perLayer[n.layer] || 0) + 1);
  for (const [l, c] of Object.entries(perLayer)) if (c > 8) warns.push(`layer ${l} has ${c} nodes (cap 8)`);
  if (nodes.length > 40) warns.push(`${nodes.length} nodes (cap 40)`);
  if (edges.length > 60) warns.push(`${edges.length} edges (cap 60)`);
  if (g._truncated) warns.push("answer was cut off mid-JSON; graph recovered up to the last complete element");
  const eids = new Set();
  const ovEdges = new Set(ov.edges || []);
  for (const e of [...edges, ...(ov.edges || [])]) {
    const tag = `edge ${e.id}`;
    // overflow is secondary detail: its defects are warnings, not errors
    const errs = ovEdges.has(e) ? warns : errsMain;
    if (eids.has(e.id)) errs.push(`duplicate ${tag}`);
    eids.add(e.id);
    const s = all.get(e.source), t = all.get(e.target);
    if (!s) errs.push(`${tag} unknown source ${e.source}`);
    if (!t) errs.push(`${tag} unknown target ${e.target}`);
    const expect = EDGE_TYPES[e.type];
    if (!(e.type in EDGE_TYPES)) warns.push(`${tag} unknown type ${e.type}`);
    else if (expect !== null && expect !== 0 && e.sign !== expect) warns.push(`${tag} sign ${e.sign} vs ${e.type}`);
    if (s && t && s.layer > t.layer && !e.feedback) warns.push(`${tag} goes backward L${s.layer}->L${t.layer} without feedback`);
    const ev = e.evidence || {};
    if (!GRADES.has(ev.grade)) errs.push(`${tag} bad grade ${ev.grade}`);
    if (ev.citations != null && !Array.isArray(ev.citations)) errs.push(`${tag} citations is not a list`);
    const cites = (Array.isArray(ev.citations) ? ev.citations : []).map(citeOf).filter(c => c.id || c.title);
    const inferredOk = ev.inferred === true && ["E5", "E6", "E0"].includes(ev.grade);
    if (cites.length === 0 && !inferredOk) errs.push(`${tag} ${ev.grade} with no citation and not flagged inferred`);
    if (cites.length > 0 && ev.inferred === true) warns.push(`${tag} has citations but inferred:true`);
    for (const c of cites) if (c.id && !/^(PMID:\d+|DOI:10\.\d+\/\S+|LABEL:.+)$/i.test(c.id)) warns.push(`${tag} odd citation id ${c.id}`);
  }
  return { errs, warns };
}

// true when graphs/<id>.json exists and is not a partial recovery from a cut-off answer
export function graphComplete(graphsDir, id) {
  const f = `${graphsDir}/${id}.json`;
  try { return !JSON.parse(fs.readFileSync(f, "utf8"))._truncated; } catch { return false; }
}

export function parseFile(mdPath) {
  const g = normalize(extractJson(fs.readFileSync(mdPath, "utf8")));
  return { g, ...validate(g) };
}

if (process.argv[1]?.endsWith("parse.mjs") && process.argv[2]) {
  const { g, errs, warns } = parseFile(process.argv[2]);
  console.log(g.compound?.name, `nodes=${g.nodes?.length} edges=${g.edges?.length} overflow=${g.overflow?.nodes?.length || 0}/${g.overflow?.edges?.length || 0}`);
  console.log("errors:", errs);
  console.log("warnings:", warns);
}
