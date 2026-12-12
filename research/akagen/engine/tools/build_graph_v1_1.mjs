#!/usr/bin/env node
// build_graph_v1_1.mjs — the graph contract v1.1 builder (F4/D6, contract:
// engine/docs/graph_contract_v1_1.md; scope amendment U49: the graph now reads
// the family registry instead of consensus.json — owner-directed fence
// amendment, recorded in the checklist). Nodes = families + explananda +
// compound classes; edges = explains (family→explanandum, components/states/
// ask ids), chain (family→family along parsed CHAINs), serves
// (compound→family via seed joins). Family nodes carry the v1.0 PROVENANCE the
// viewer renders (AGENTS.md rule 4): verbatim why_quotes, citations, target,
// test, intervention directions, directions_by_run, run_ids, aliases,
// first/last seen, plus v1.1 status and grounded detail. Emits
// akagen_graph.json (machine artifact) + graph_view.html (the pipeline viewer
// TEMPLATE with DATA/LANGUAGE injected — the one viewer; the static
// viewer.html was RETIRED per the r2 review). runs/graph/ stays untouched
// (historical v1.0 baseline).
//
//   node engine/tools/build_graph_v1_1.mjs
//
// Zero OE asks; zero OpenRouter (pure assembly of persisted artifacts).
import fs from "node:fs";
import path from "node:path";
import { ENGINE, readJSON, writeJSON, latestAsks } from "../lib/ledger.mjs";
import { poolMechanismClaims, canonicalize } from "../lib/families.mjs";

const load = (p) => { try { return readJSON(p); } catch { return null; } };
const OUT = path.join(ENGINE, "runs", "graph_preview_v1_1");
const VIEWER_TEMPLATE = path.join(ENGINE, "..", "pipeline", "graph_view.html");

const RUN_DIRS = (function () {
  const runs = [];
  const dir = path.join(ENGINE, "runs");
  for (const d of fs.readdirSync(dir).sort()) if (fs.existsSync(path.join(dir, d, "claims")) && !d.startsWith("_")) runs.push("engine/runs/" + d);
  return runs;
})();

const famDoc = load(path.join(ENGINE, "ledger", "families.json"));
const hypDoc = load(path.join(ENGINE, "ledger", "hypotheses.json"));
const langDoc = load(path.join(ENGINE, "ledger", "family_language.json"));
const compDoc = load(path.join(ENGINE, "ledger", "compounds.json"));
const chainDoc = load(path.join(ENGINE, "ledger", "chains.json"));
const expDoc = load(path.join(ENGINE, "ledger", "explananda.json"));
const groundedDoc = load(path.join(ENGINE, "ledger", "grounded.json"));
if (!famDoc || !expDoc) { console.error("FATAL: families/explananda missing"); process.exit(1); }
const hypById = new Map((hypDoc?.hypotheses || []).map((h) => [h.id, h]));
const langById = new Map(Object.entries(langDoc?.nodes || {}));
const groundedById = new Map(Object.entries(groundedDoc?.families || {}));

// Claim → family membership: EXACT replica of build_families --stage build's
// join (canonicalize → resolveMap → family-merge fold → slug). A label can
// contribute claims to MULTIPLE families, so a label→family map is lossy
// (measured: it silently dropped the LC claims of multi-family answers and
// left cell-derived explains edges with n:0). Every layer must be replicated
// in order; verified by zero dangling edges and zero n:0 explains edges.
const famIds = new Set((famDoc.families || []).map((f) => f.id));
const pool = poolMechanismClaims(RUN_DIRS);
canonicalize(pool, RUN_DIRS); // applies the canonical-level consolidated merges
const resolved = load(path.join(ENGINE, "ledger", "families_work", "resolved.json"));
const pooledC = load(path.join(ENGINE, "ledger", "families_work", "consensus.json"));
const resolveMap = new Map();
for (const a of resolved?.assignments || []) {
  const e = pooledC?.clusters[a.i - 1];
  if (e && a.family) resolveMap.set(e.name.toLowerCase(), String(a.family).trim());
}
for (const c of pool) {
  const r = resolveMap.get(String(c.canonical || "").toLowerCase());
  if (r) c.canonical = r;
}
// family-level merges (resolve_consolidate), folded on labels exactly as the
// registry build does
let famCons = null;
try { famCons = load(path.join(ENGINE, "ledger", "families_work", "resolve_consolidate", "consolidated.json")); } catch { }
if (famCons) {
  const famNames = new Set([...resolveMap.values()].map((v) => v.toLowerCase()));
  const fEdges = new Map();
  for (const m of famCons.merges || []) {
    if (famNames.has(m.id.toLowerCase()) && famNames.has(m.merge_into.toLowerCase()) && m.id.toLowerCase() !== m.merge_into.toLowerCase()) {
      fEdges.set(m.id.toLowerCase(), m.merge_into);
    }
  }
  for (const c of pool) {
    let n = c.canonical, hops = 0;
    while (fEdges.has(String(n).toLowerCase()) && hops++ < 5) n = fEdges.get(String(n).toLowerCase());
    c.canonical = n;
  }
}
for (const c of pool) {
  const id = "fam_" + String(c.canonical || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/-+/g, "-").replace(/^-|-$/g, "").slice(0, 72);
  c.family_id = famIds.has(id) ? id : null;
}
const joinStats = { claims: pool.length, joined: pool.filter((c) => c.family_id).length };
// Readable ref label for the viewer's sourceLine() display (no underscore
// before the run separator). Exact ask ids are carried in run_ids,
// directions_by_run keys and edge ask_ids — provenance is not lost, only the
// display label is abbreviated (recorded, U50).
const refLabel = (askId) => {
  const m = /^(\d{4}-\d{2}-\d{2})_(\w+?)_(\d+)$/.exec(askId);
  return m ? "consult " + m[3] + " of the " + m[2].replace(/-/g, " ") + " run" : askId;
};

// ---- per-family provenance from member claims (rule 4) ----------------------
const famClaims = new Map();
for (const c of pool) {
  if (!c.family_id) continue;
  if (!famClaims.has(c.family_id)) famClaims.set(c.family_id, []);
  famClaims.get(c.family_id).push(c);
}
function familySrc(f) {
  const claims = famClaims.get(f.id) || [];
  const askIds = [...new Set(claims.map((c) => c.ask_id))];
  const directionsByRun = {};
  for (const ask of askIds) {
    const dirs = [...new Set(claims.filter((c) => c.ask_id === ask).map((c) => c.direction))];
    directionsByRun[ask] = dirs.length === 1 ? dirs[0] : dirs;
  }
  const why_quotes = [];
  for (const c of claims) {
    if (!c.why || why_quotes.length >= 4) continue;
    if (why_quotes.some((q) => q.text === c.why)) continue;
    why_quotes.push({ text: c.why, refs: [{ label: refLabel(c.ask_id) }] });
  }
  const citations = [];
  const seenCit = new Set();
  for (const c of claims) for (const ev of c.key_evidence || []) {
    const key = ev.toLowerCase().slice(0, 60);
    if (seenCit.has(key) || citations.length >= 12) continue;
    seenCit.add(key);
    citations.push({ text: ev, refs: [{ label: refLabel(c.ask_id) }] });
  }
  const tests = [];
  for (const c of claims) if (c.test && !tests.includes(c.test)) tests.push(c.test);
  const targets = [];
  for (const c of claims) if (c.target && !targets.includes(c.target)) targets.push(c.target);
  const interventions = [];
  for (const c of claims) if (c.intervention_direction && !interventions.includes(c.intervention_direction)) interventions.push(c.intervention_direction);
  const systems = [...new Set(claims.map((c) => c.system).filter(Boolean))];
  const g = groundedById.get(f.id) || null;
  const grounded = g ? { n_strings: g.n_strings, resolved: g.resolved, unresolved: g.unresolved, unchecked: g.unchecked, resolved_any: Boolean(g.resolved_any) } : null;
  const h = hypById.get(f.id) || null;
  return {
    direction: f.direction || null,
    directions_by_run: directionsByRun,
    why_quotes, citations,
    test: tests[0] || null, tests_all: tests.slice(0, 6),
    intervention_directions: interventions,
    target: targets[0] || null, targets_all: targets.slice(0, 3),
    aliases: f.aliases || [], systems,
    extractor_confirmed_run_ids: [],
    first_seen: f.first_seen || null, last_seen: f.last_seen || null,
    status: h?.status || null, status_flags: h?.flags || null,
    contested_evidence: h?.contested_evidence || null,
    grounded, literature_anchored: grounded ? grounded.resolved_any : null,
    cells_observed: (f.cells || []).length,
  };
}

// ---- nodes ------------------------------------------------------------------
const nodes = [];
for (const f of famDoc.families || []) {
  const h = hypById.get(f.id) || {};
  const l = langById.get(f.id) || {};
  const src = familySrc(f);
  nodes.push({
    // viewer kind slots: families ride "mechanism", explananda ride "symptom"
    // (semantic mapping recorded in U49; display names updated in the viewer)
    kind: "mechanism",
    id: f.id, name: f.name, label: l.label || f.name, summary: l.summary || null,
    size: f.n_consultations, system: f.system, direction: f.direction,
    direction_conflict: Boolean(f.direction_conflict), status: h.status || null, flags: h.flags || null,
    run_ids: [...new Set((famClaims.get(f.id) || []).map((c) => c.ask_id))],
    first_seen: f.first_seen || null, last_seen: f.last_seen || null, cells: f.cells || [],
    ...src,
    cited: (src.citations || []).length > 0,
  });
}
for (const e of expDoc.explananda || []) {
  nodes.push({
    kind: "symptom",
    id: "akagen-explananda/v1:" + e.id, name: e.descriptor, label: e.descriptor, summary: null,
    size: e.burden ?? 1, component: e.component, mapping: e.mapping, source: e.source || "owner",
    run_ids: [], first_seen: null, last_seen: null, cells: [],
  });
}
for (const c of compDoc?.compounds || []) {
  const cites = (c.evidence || []).map((ev) => ({ text: ev, refs: [{ label: "compound registry · " + c.id.replace(/^cmp_/, "").slice(0, 44) }] }));
  nodes.push({
    kind: "compound", id: c.id, name: c.canonical, label: c.canonical.slice(0, 80), summary: null,
    size: c.n_blocks, actions: c.actions, direction_fit: c.direction_fit,
    seeds_served: c.seeds_served.map((s) => ({ origin: s.origin, seed: s.seed, family_id: s.family_id })),
    run_ids: [], first_seen: c.first_seen || null, last_seen: null, cells: c.cells || [],
    citations: cites, cited: cites.length > 0,
  });
}

// ---- edges ------------------------------------------------------------------
// explains edges come from the REGISTRY (defensible join): a family explains
// an explanandum when it was named in that explanandum's dissect cells
// (fam.cells "A:<explanandum>@..."). The earlier text-matched join pointed at
// burden-descriptor ids that are not nodes — caught by validating exactly as
// the viewer does; corrected to the cell-derived join (r2 review catch).
const famEdges = new Map();
for (const f of famDoc.families || []) {
  const claims = famClaims.get(f.id) || [];
  for (const cell of f.cells || []) {
    const m = /^A:([^@]+)@/.exec(cell);
    if (!m) continue;
    const target = "akagen-explananda/v1:" + m[1];
    const k = f.id + "|" + target;
    const e = famEdges.get(k) || { kind: "explains", source: f.id, target, components: new Set(), states: new Set(), n: 0, ask_ids: new Set(), cells: new Set(), id: f.id + ">" + target };
    for (const c of claims.filter((cl) => cl.cell_id === cell)) {
      e.ask_ids.add(c.ask_id);
      e.cells.add(c.cell_id);
      for (const comp of c.components || []) e.components.add(comp);
      if (c.state) e.states.add(c.state);
      e.n++;
    }
    famEdges.set(k, e);
  }
}
const edges = [];
for (const e of famEdges.values()) edges.push({ ...e, components: [...e.components], states: [...e.states], ask_ids: [...e.ask_ids].slice(0, 8), cells: [...e.cells] });
const chainPairs = new Map();
for (const ch of chainDoc?.chains || []) {
  for (let i = 0; i < ch.steps.length - 1; i++) {
    const a = ch.steps[i].family_ids || [], b = ch.steps[i + 1].family_ids || [];
    for (const x of a) for (const y of b) {
      if (x === y) continue;
      const k = x + ">" + y;
      const e = chainPairs.get(k) || { kind: "chain", source: x, target: y, insult: ch.insult, state: ch.state, profile: ch.profile, n: 0, ask_ids: new Set(), id: x + ">" + y };
      e.n++; e.ask_ids.add(ch.ask_id);
      chainPairs.set(k, e);
    }
  }
}
for (const e of chainPairs.values()) edges.push({ ...e, ask_ids: [...e.ask_ids].slice(0, 8) });
for (const c of compDoc?.compounds || []) for (const s of c.seeds_served || []) {
  if (!s.family_id) continue;
  edges.push({ kind: "serves", source: c.id, target: s.family_id, cell: s.cell_id, origin: s.origin, n: 1, id: c.id + ">" + s.family_id });
}

// ---- meta + emission --------------------------------------------------------
const consultIds = [...new Set(pool.map((c) => c.ask_id))];
// T2 (improvement package 2026-09-21): the agreement denominator POOLS OE
// profiles (osler + snow). Each consultation carries its profile so the viewer
// registry stops showing "profile not supplied", and meta states the pooling
// with its size — the honest-label path (engine/tools/agreement_stratify.mjs
// is the stratified recount; the default per-cell metric is left pooled).
const profileById = new Map(latestAsks().map((r) => [r.ask_id, r.profile || null]));
const consultProfiles = consultIds.map((id) => ({ id, profile: profileById.get(id) || null }));
const consultByProfile = {};
for (const c of consultProfiles) if (c.profile) consultByProfile[c.profile] = (consultByProfile[c.profile] || 0) + 1;
const pooledDenominator = "pools OE profiles (" + Object.entries(consultByProfile).map(([p, n]) => p + " " + n).join(" + ") + " = " + consultIds.length + " consultations); a family named once by each profile counts as named by 2 consultations — stratified recount: runs/AGREEMENT-STRATIFIED-2026-09-21.md";
const statusCounts = { replicated: 0, contested: 0, proposed: 0 };
for (const h of hypDoc?.hypotheses || []) if (statusCounts[h.status] !== undefined) statusCounts[h.status]++;
// direction_conflict_families = the REGISTRY flag count (43; the maintainer's
// verified number) — contested STATUS (42) is shown separately in status counts.
const conflictFamilies = (famDoc?.families || []).filter((f) => f.direction_conflict === true).length;
const meta = {
  schema_version: "akagen-graph/1.1",
  lane: "HYPOTHESIS",
  contract: "engine/docs/graph_contract_v1_1.md",
  generated_at_utc: new Date().toISOString(), source_runs: RUN_DIRS,
  runs: consultProfiles,
  runs_count: consultIds.length,
  consultations_by_profile: consultByProfile,
  agreement_denominator: pooledDenominator,
  hypothesis_status_counts: statusCounts,
  direction_conflict_families: conflictFamilies,
  disclaimer: "HYPOTHESIS: This graph contains source-reported, model-generated hypotheses. Run agreement measures model consistency, not biological validity, and may reflect shared model bias. Citations are retained as given and have not been verified; the citation-existence pass (grounded) checked whether a PubMed record matches the citation tokens — existence is not support. Graph proximity is a layout consequence, not evidence of causation. This is not medical advice, not treatment guidance, and not a recommendation to any person.",
};
const graph = { version: "akagen-graph/1.1", meta, summary: { nodes: nodes.length, edges: edges.length, by_kind: nodes.reduce((m, n) => ((m[n.kind] = (m[n.kind] || 0) + 1), m), {}), edges_by_kind: edges.reduce((m, e) => ((m[e.kind] = (m[e.kind] || 0) + 1), m), {}) }, nodes, edges };
writeJSON(path.join(OUT, "akagen_graph.json"), graph);

// the ONE viewer: pipeline/graph_view.html template with DATA/LANGUAGE injected
const template = fs.readFileSync(VIEWER_TEMPLATE, "utf8");
const dataMarker = "/*__GRAPH_DATA__*/null";
const langMarker = "/*__GRAPH_LANGUAGE__*/null";
if (template.split(dataMarker).length !== 2) { console.error("FATAL: viewer template must contain exactly one " + dataMarker); process.exit(1); }
if (template.split(langMarker).length !== 2) { console.error("FATAL: viewer template must contain exactly one " + langMarker); process.exit(1); }
// Payload ships as a sibling graph_data.js rather than inlined, so the page stays
// ~86KB (the template size) instead of ~920KB and opens instantly from a file:// URL.
// MUST stay a classic <script src>: type="module" is CORS-blocked on file://.
// pipeline/graph_view.html is left byte-identical - build_graph.py shares these markers.
const NL = String.fromCharCode(10);
if (template.split("<script>").length !== 2) { console.error("FATAL: viewer template must contain exactly one <script> tag"); process.exit(1); }
const language = langDoc || { schema_version: "akagen-family-language/1.0", lane: "HYPOTHESIS", attribution: "display wording only", nodes: {} };
fs.writeFileSync(path.join(OUT, "graph_data.js"), [
  "window.__GRAPH_DATA__=" + JSON.stringify(graph) + ";",
  "window.__GRAPH_LANGUAGE__=" + JSON.stringify(language) + ";",
  "",
].join(NL));
const rendered = template
  .replace("<script>", '<script src="graph_data.js"></script>' + NL + "<script>")
  .replace(dataMarker, "window.__GRAPH_DATA__")
  .replace(langMarker, "window.__GRAPH_LANGUAGE__");
fs.writeFileSync(path.join(OUT, "graph_view.html"), rendered);
const oldViewer = path.join(OUT, "viewer.html");
if (fs.existsSync(oldViewer)) fs.unlinkSync(oldViewer); // RETIRED (r2 review): one viewer only
writeJSON(path.join(OUT, "build_report.json"), {
  built_at: new Date().toISOString(), summary: graph.summary, runs_count: consultIds.length,
  consultations_by_profile: consultByProfile, agreement_denominator: pooledDenominator,
  status_counts: statusCounts, conflict_families: conflictFamilies,
  viewer: "graph_view.html (pipeline/graph_view.html template) + graph_data.js sibling payload",
  retired: "viewer.html deleted and no longer emitted", provenance: "family nodes carry why_quotes/citations/target/test/directions_by_run/run_ids/grounded detail (rule 4)",
  sources: { families: "engine/ledger/families.json", hypotheses: "engine/ledger/hypotheses.json", language: "engine/ledger/family_language.json", compounds: "engine/ledger/compounds.json", chains: "engine/ledger/chains.json", grounded: "engine/ledger/grounded.json" },
});
console.log(JSON.stringify({ ...graph.summary, consultations: consultIds.length, status_counts: statusCounts, conflict_families: conflictFamilies, viewer: "graph_view.html", retired_viewer: true }, null, 1));
console.log("wrote " + OUT);
