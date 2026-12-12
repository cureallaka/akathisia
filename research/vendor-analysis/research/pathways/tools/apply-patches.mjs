// Layers the second-pass patches (patches/<id>.t2.json, then .t3.json) onto a copy of each first-pass graph
// and writes graphs2/<id>.json. graphs/ is never modified, so the viewer can show either pass.
// Markers on the merged graph (read by pathways.html):
//   _p2: "t2" | "t3"   node or edge added by the audit (t2) or literature (t3) turn
//   _rev: [{turn, field, from, to, reason, citations}]   revisions applied to that element
//   _retracted: {turn, reason, citations}   element the second pass withdrew (kept, drawn struck through)
// plus g.pass2 = {turns, verdicts, searched_not_found, conflicts, unresolved}.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { normalize, citeOf } from "./parse.mjs";
import { ROOT } from "./pathways-root.mjs";

const P = (...p) => path.join(ROOT, ...p);
const readJson = f => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : null;
const TURN_NAME = { t2: "audit", t3: "literature", t4: "finalize", t6: "literature (round 2)", t7: "correction" };
fs.mkdirSync(P("graphs2"), { recursive: true });

// field paths as Snow writes them: "evidence.grade", "evidence.citations[0].id", "evidence.citations (append)"
const keys = f => String(f).replace(/\s*\(.*?\)\s*$/, "").replace(/\[(\d+)\]/g, ".$1").split(".").filter(Boolean);
const getPath = (o, f) => keys(f).reduce((x, k) => x == null ? undefined : x[k], o);
function setPath(o, f, v) {
  const ks = keys(f); let x = o;
  for (const k of ks.slice(0, -1)) x = x[k] && typeof x[k] === "object" ? x[k] : (x[k] = {});
  if (Array.isArray(x) && !/^\d+$/.test(ks.at(-1))) x.forEach(c => c && typeof c === "object" && (c[ks.at(-1)] = v)); // "citations.id" -> each
  else x[ks.at(-1)] = v;
}
const citeKey = c => { const { id, title } = citeOf(c); return (id || "").toLowerCase() + "|" + (title || "").toLowerCase(); };
const isCite = c => c && typeof c === "object" && ("id" in c || "title" in c);

// Snow writes revision values in several shapes: real JSON, JSON-encoded strings ("[{\"id\": ...}]"),
// JS-ish objects ({id:'PMID:1', title:'...'}), or instructions ("add PMID:39406391 (in-silico ...)").
// Returns the citations a value names, or null if it names none.
function citesIn(v) {
  if (Array.isArray(v)) return v.flatMap(x => isCite(x) ? [x] : typeof x === "string" ? citesIn(x) || [] : []);
  if (isCite(v)) return [v];
  if (typeof v !== "string") return null;
  try { const j = JSON.parse(v); if (typeof j === "object") return citesIn(j); } catch { }
  const out = [];
  for (const obj of v.match(/\{[^{}]*\}/g) || []) { // JS-ish object literals
    const id = /\bid\W+((?:PMID:\s*)?\d{5,9}|DOI:\s*\S+?|10\.\d{4,9}\/[^\s'",}]+)['"]?\s*[,}]/i.exec(obj)?.[1];
    const title = /\btitle\W+(["'])(.+?)\1\s*[,}]/i.exec(obj)?.[2];
    if (id || title) out.push({ id: id ? (/^\d+$/.test(id) ? "PMID:" + id : id) : null, title: title || null, year: +(/\byear\W+(\d{4})/.exec(obj)?.[1]) || null });
  }
  if (!out.length) {
    for (const m of v.matchAll(/PMID[:\s]*(\d{5,9})/gi)) out.push({ id: "PMID:" + m[1], title: null, year: null });
    for (const m of v.matchAll(/\b(10\.\d{4,9}\/[^\s,;)'"]+)/g)) out.push({ id: "DOI:" + m[1].replace(/[.]$/, ""), title: null, year: null });
  }
  return out.length ? out : null;
}

// apply one revision; returns false (recorded, not applied) when the value doesn't fit the field
function applyRevision(el, field, to) {
  const before = getPath(el, field);
  if (/citations/.test(field) && !/\.(id|title|year)$|\]\.\w+$/.test(keys(field).join("."))) {
    const cites = citesIn(to);
    if (!cites) return false;
    const path = keys(field).slice(0, keys(field).indexOf("citations") + 1).join(".");
    const cur = Array.isArray(getPath(el, path)) ? getPath(el, path) : [];
    // an explicit list replaces; anything phrased as text only adds (free text never drops citations)
    const replace = !/\(append\)/i.test(field) && (Array.isArray(to) || (typeof to === "string" && /^\s*\[/.test(to)));
    const merged = replace ? cites : [...cur];
    if (!replace) for (const c of cites) if (!merged.some(x => citeKey(x) === citeKey(c))) merged.push(c);
    setPath(el, path, merged);
    return true;
  }
  if (typeof to === "string" && /^\s*[[{]/.test(to)) { try { to = JSON.parse(to); } catch { } }
  if (before && typeof before === "object" && !Array.isArray(before)) {
    if (!to || typeof to !== "object" || Array.isArray(to)) return false; // e.g. a sentence in place of the evidence object
    const next = { ...before, ...to };
    if ("citations" in to) next.citations = citesIn(to.citations) || before.citations || [];
    setPath(el, field, next);
    return true;
  }
  if (Array.isArray(before) && !Array.isArray(to)) return false;
  setPath(el, field, to);
  return true;
}

export function applyPatches(base, patches) {
  const m = structuredClone(base);
  m.nodes ||= []; m.edges ||= []; m.overflow ||= { nodes: [], edges: [] };
  const els = new Map();
  for (const n of [...m.nodes, ...(m.overflow.nodes || [])]) els.set(n.id, n);
  for (const e of [...m.edges, ...(m.overflow.edges || [])]) els.set(e.id, e);
  const p2 = m.pass2 = { turns: [], verdicts: [], searched_not_found: [], conflicts: [], unresolved: [] };

  for (const p of patches) {
    const turn = p._turn;
    for (const n of p.add_nodes || []) {
      if (!n?.id) continue;
      if (els.has(n.id)) { p2.conflicts.push({ turn, id: n.id, what: "node id already exists; addition skipped" }); continue; }
      const node = { ...n, _p2: turn };
      m.nodes.push(node); els.set(node.id, node);
    }
    for (const e of p.add_edges || []) {
      if (!e?.id && !e?.source) continue;
      let id = e.id || `${turn}-e${p2.conflicts.length}`;
      if (els.has(id)) { const nid = `${turn}-${id}`; p2.conflicts.push({ turn, id, what: `edge id already exists; added as ${nid}` }); id = nid; }
      const edge = { ...e, id, _p2: turn };
      if (edge.evidence && typeof edge.evidence === "object" && edge.evidence.citations != null && !Array.isArray(edge.evidence.citations))
        edge.evidence = { ...edge.evidence, citations: citesIn(edge.evidence.citations) || [] };
      m.edges.push(edge); els.set(id, edge);
    }
    for (const r0 of p.revise || []) {
      // compound-level fields live outside nodes and edges: target "compound.identity_status" (or "compound" with
      // field "identity_status"), "catalog_check.identification"
      const root = ["compound", "catalog_check"].find(k => r0?.target === k || String(r0?.target).startsWith(k + "."));
      const r = root ? { ...r0, field: String(r0.field || String(r0.target).slice(root.length + 1)).replace(/^(compound|catalog_check)\./, "") } : r0;
      if (root && (!m[root] || typeof m[root] !== "object")) m[root] = {};
      // the graph's own summary (target and field "summary"); its revision record is kept in m._rev
      const top = !root && r0?.target === "summary" ? m : null;
      if (top) r.field = "summary";
      const el = top || (root ? m[root] : els.get(r?.target));
      if (!el || !r.field) { p2.unresolved.push({ turn, ...r, why: el ? "no field" : "target not found" }); continue; }
      const before = structuredClone(getPath(el, r.field) ?? null);
      const applied = applyRevision(el, r.field, r.to);
      (el._rev ||= []).push({ turn, field: r.field, from: r.from !== undefined ? r.from : before, to: applied ? getPath(el, keys(r.field).join(".")) ?? r.to : r.to,
        applied, reason: r.reason || null, citations: citesIn(r.citations) || [] });
    }
    for (const r of p.retract || []) {
      const el = els.get(r?.target);
      if (!el) { p2.unresolved.push({ turn, ...r, why: "retract target not found" }); continue; }
      el._retracted = { turn, reason: r.reason || null, citations: citesIn(r.citations) || [] };
    }
    // finalize turn: re-tier every edge (unlisted -> minor); a core edge still in overflow moves into the graph
    let retier = null;
    if (p.retier && ((p.retier.primary || []).length || (p.retier.secondary || []).length)) {
      const prim = new Set(p.retier.primary || []), sec = new Set(p.retier.secondary || []);
      retier = { primary: prim.size, secondary: sec.size, changed: 0, unknown: [...prim, ...sec].filter(id => !els.has(id)).length };
      for (const e of [...m.edges, ...(m.overflow.edges || [])]) {
        const t = prim.has(e.id) ? "primary" : sec.has(e.id) ? "secondary" : "minor";
        if (e.tier !== t) { e._tier0 = e.tier ?? null; e.tier = t; retier.changed++; }
      }
      const core = (m.overflow.edges || []).filter(e => e.tier !== "minor");
      if (core.length) {
        m.overflow.edges = m.overflow.edges.filter(e => !core.includes(e));
        m.edges.push(...core);
        const need = new Set(core.flatMap(e => [e.source, e.target]));
        const moved = (m.overflow.nodes || []).filter(n => need.has(n.id));
        m.overflow.nodes = (m.overflow.nodes || []).filter(n => !moved.includes(n));
        m.nodes.push(...moved);
      }
    }
    (p2.reconciled ||= []).push(...(p.reconciled || []).map(r => ({ ...r, turn })));
    p2.verdicts.push(...(p.verdicts || []).map(v => ({ ...v, turn })));
    p2.searched_not_found.push(...(p.searched_not_found || []).map(s => ({ ...s, turn })));
    p2.turns.push({
      turn, name: TURN_NAME[turn], article_id: p._article_id || null, truncated: !!p._truncated, summary: p._summary || "",
      counts: { add_nodes: (p.add_nodes || []).length, add_edges: (p.add_edges || []).length, revise: (p.revise || []).length, retract: (p.retract || []).length, verdicts: (p.verdicts || []).length,
        ...(retier ? { retier } : {}), ...(p.reconciled ? { reconciled: p.reconciled.length } : {}) },
    });
  }

  // an upgrade to E1-E4 must carry its evidence: if the revised edge has no citations left, take the
  // citations the revision gave for it
  for (const e of m.edges) {
    const ev = e.evidence ||= {};
    if (["E1", "E2", "E3", "E4"].includes(ev.grade) && !(ev.citations || []).length && e._rev?.length) {
      const seen = new Set(), cites = [];
      for (const r of e._rev) for (const c of r.citations || []) if (!seen.has(citeKey(c))) { seen.add(citeKey(c)); cites.push(c); }
      if (cites.length) { ev.citations = cites; ev.inferred = false; }
    }
  }
  return m;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  let n = 0;
  const files = fs.existsSync(P("patches")) ? fs.readdirSync(P("patches")) : [];
  const ids = [...new Set(files.filter(f => /\.t[23467]\.json$/.test(f)).map(f => f.replace(/\.t[23467]\.json$/, "")))];
  for (const id of ids) {
    const base = readJson(P("graphs", `${id}.json`));
    if (!base) continue;
    // t7: a targeted correction turn after the finalize, for an item whose graph was found wrong on review
    const patches = ["t2", "t3", "t4", "t6", "t7"].map(t => readJson(P("patches", `${id}.${t}.json`))).filter(Boolean);
    const m = applyPatches(normalize(base), patches);
    const ak = readJson(P("akathisia", `${id}.json`)); // akathisia-relevance record (pass3 t5), shown alongside the graph
    if (ak) m.akathisia = ak;
    fs.writeFileSync(P("graphs2", `${id}.json`), JSON.stringify(m, null, 1));
    n++;
  }
  console.log(`merged ${n} graphs into graphs2/`);
}
