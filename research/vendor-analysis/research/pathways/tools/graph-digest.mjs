// Compact text digest of a merged compound graph (graphs2/<id>.json) for a FRESH OpenEvidence thread: the
// 242 compound threads were deleted by the maintainer on 2026-10-03, so a follow-up turn can no longer see its
// graph. Greedy fill under a character budget, in this order: every node whose label names an
// extrapyramidal condition, primary edges, edges touching those EPS nodes, then secondary edges by salience
// (minor edges never). Lines: "id | L | label" and "src -type-> tgt grade".
import fs from "node:fs";
import path from "node:path";

export const EPS_RE = /akathisi|tardive|dyskinesi|dystoni|parkinson|bradykinesi|\brigidity|cogwheel|\btremor|rabbit syndrome|extrapyramidal|\beps\b|cataleps|restless/i;
const TR = { primary: 1, secondary: 2, minor: 3 };

export function digest(root, id, budget = 3200, labelLen = 52) {
  const g = JSON.parse(fs.readFileSync(path.join(root, "graphs2", `${id}.json`), "utf8"));
  const nodes = [...(g.nodes || []), ...(g.overflow?.nodes || [])].filter(n => !n._retracted);
  const byId = new Map(nodes.map(n => [n.id, n]));
  const edges = [...(g.edges || []), ...(g.overflow?.edges || [])].filter(e => !e._retracted && byId.has(e.source) && byId.has(e.target));
  const eps = new Set(nodes.filter(n => EPS_RE.test(n.label || "")).map(n => n.id));
  const touchesEps = e => eps.has(e.source) || eps.has(e.target);
  const rank = e => (TR[e.tier] || 2) === 1 ? 0 : touchesEps(e) ? 1 : (TR[e.tier] || 2) === 2 ? 2 : 9;
  const queue = edges.filter(e => rank(e) < 9).sort((a, b) => rank(a) - rank(b) || (b.salience ?? 0) - (a.salience ?? 0));
  const cut = s => { s = String(s || "").replace(/\s+/g, " ").trim(); return s.length > labelLen ? s.slice(0, labelLen - 1) + "…" : s; };
  const nLine = n => `${n.id} | L${n.layer} | ${cut(n.label)}`;
  const eLine = e => `${e.source} -${e.type}-> ${e.target} ${e.evidence?.grade || ""}`.trim();
  const keep = new Set(eps), E = [];
  let size = 60 + [...eps].reduce((s, id) => s + nLine(byId.get(id)).length + 1, 0);
  for (const e of queue) {
    const add = [e.source, e.target].filter(x => !keep.has(x));
    const cost = eLine(e).length + 1 + add.reduce((s, x) => s + nLine(byId.get(x)).length + 1, 0);
    if (size + cost > budget) continue;
    size += cost; E.push(e); add.forEach(x => keep.add(x));
  }
  if (!E.length) for (const n of nodes.filter(n => (TR[n.tier] || 2) <= 2)) { const c = nLine(n).length + 1; if (size + c <= budget) { keep.add(n.id); size += c; } }
  const N = nodes.filter(n => keep.has(n.id)).sort((a, b) => a.layer - b.layer);
  const text = "NODES (id | layer | label)\n" + N.map(nLine).join("\n") + "\nEDGES (source -type-> target, grade)\n" + E.map(eLine).join("\n");
  const core = edges.filter(e => (TR[e.tier] || 2) <= 2).length;
  return { text, nodes: N.length, edges: E.length, core_edges: core, eps: eps.size, name: g.compound?.name, nodeIds: new Set(nodes.map(n => n.id)) };
}
