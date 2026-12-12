// stage-g0.mjs -- T6 (R9). Stages the surviving G0 results as JSONL under G0/staged/ and stops
// (box B1 unticked: nothing is written into graph/, no markdown graph files, no Gate 0 change).
//
//   G0/staged/nodes.jsonl  one line per resolved id: {id, kind, names_seen, wings}
//   G0/staged/edges.jsonl  one line per stageable lead (CLEARED + both endpoints resolved --
//                          panel-item admission already required REF RESOLVED, a non-empty
//                          abstract, QUOTE not ABSENT): {lead_id, wing, run, from_id, to_id,
//                          relation, polarity, oe_form, oe_stage, the panel's labels, pmid,
//                          tier_cap, quote_status, load_bearing,
//                          panel_state: PANEL_CLEARED_HUMAN_UNVERIFIED, registration}
//
// usage: node stage-g0.mjs
import fs from "node:fs";
import path from "node:path";
import { G0, WORK, REGISTRATION, readJSONL, writeJSONL } from "./lib.mjs";

const norm = (s) => String(s ?? "").toLowerCase().replace(/\s+/g, " ").trim();
const wingOf = (run) => /^W(\d+)R/.exec(run)?.[1] ?? null;

const items = readJSONL(path.join(WORK, "panel", "items-first.jsonl"));
const itemById = new Map(items.map((i) => [i.item_id, i]));
const verdicts = readJSONL(path.join(G0, "runs", "panel", "verdicts.jsonl")).filter((r) => r.pass === "first");
const grounding = readJSONL(path.join(G0, "runs", "grounding.jsonl"));
const groundById = new Map(grounding.filter((r) => r.lead_id).map((r) => [r.lead_id, r]));
const nodeRows = readJSONL(path.join(G0, "runs", "nodes.jsonl"));

// ---- nodes.jsonl: one line per resolved id ----
// names_seen = every distinct input name that resolved to the id; wings = the wings whose
// well-formed leads reference any of those names as an endpoint.
const byId = new Map(); // id -> {kind, names:Set}
for (const r of nodeRows) {
  if (r.status !== "RESOLVED" || !r.id) continue;
  if (!byId.has(r.id)) byId.set(r.id, { kind: r.kind, names: new Set() });
  byId.get(r.id).names.add(r.name);
}
const wingsById = new Map(); // id -> Set(wing)
for (const r of grounding) {
  if (!r.lead_id) continue; // seed rows have no endpoints
  const w = wingOf(r.run);
  if (!w) continue;
  const nodeRow = (name, kind) => {
    if (!name || !kind) return null;
    const row = nodeRows.find((x) => x.status === "RESOLVED" && x.kind === kind && norm(x.name) === norm(name));
    return row ?? null;
  };
  for (const row of [nodeRow(r.from, r.from_kind), nodeRow(r.to, r.to_kind)]) {
    if (!row?.id) continue;
    if (!wingsById.has(row.id)) wingsById.set(row.id, new Set());
    wingsById.get(row.id).add(w);
  }
}
const stagedNodes = [...byId.entries()]
  .map(([id, v]) => ({
    id, kind: v.kind,
    names_seen: [...v.names].sort(),
    wings: [...(wingsById.get(id) ?? [])].sort(),
  }))
  .sort((a, b) => a.id.localeCompare(b.id));

// ---- edges.jsonl: one line per stageable lead ----
const stagedEdges = [];
let skipped = 0;
for (const v of verdicts) {
  if (v.final_state !== "CLEARED") continue;
  const it = itemById.get(v.item_id);
  if (!it || it.set !== "lead") { skipped++; continue; } // calibration/seed items stage nothing
  const g = groundById.get(it.lead_id);
  if (!g) throw new Error(`grounding row missing for stageable lead ${it.lead_id}`);
  stagedEdges.push({
    lead_id: it.lead_id,
    wing: it.wing, run: it.run,
    from_id: it.from_id, to_id: it.to_id,
    relation: it.relation, polarity: it.polarity,
    oe_form: it.oe_form, oe_stage: it.oe_stage,
    panel_labels: v.labels ?? null,
    pmid: it.pmid,
    tier_cap: g.tier_cap ?? null,
    quote_status: it.quote_status ?? g.quote_status ?? null,
    load_bearing: !!v.load_bearing,
    panel_state: "PANEL_CLEARED_HUMAN_UNVERIFIED",
    registration: REGISTRATION,
  });
}
stagedEdges.sort((a, b) => (a.wing - b.wing) || a.lead_id.localeCompare(b.lead_id));

const stagedDir = path.join(G0, "staged");
fs.mkdirSync(stagedDir, { recursive: true });
writeJSONL(path.join(stagedDir, "nodes.jsonl"), stagedNodes);
writeJSONL(path.join(stagedDir, "edges.jsonl"), stagedEdges);
console.log(JSON.stringify({
  staged_nodes: stagedNodes.length,
  staged_edges: stagedEdges.length,
  cleared_non_lead_items_skipped: skipped,
  cross_wing_nodes: stagedNodes.filter((n) => n.wings.length >= 2).length,
}, null, 2));