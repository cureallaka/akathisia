// stage-g0-v2.mjs -- G0 v2 staging (review fixes 1-3). Writes G0/v2/staged/ and stops: nothing
// goes into graph/ (box B1 unticked).
//
// Pre-registered rules (copied into G0/v2/preregistration-v2.json):
//  S1 Relation convention: FAILS_TO_TREAT is re-expressed as TREATS (v2lib normaliseRelation).
//  S2 Edge key = (PMID, from_id, relation, to_id, polarity) after S1. Every lead item with that key
//     belongs to the edge, whatever its panel state.
//  S3 A lead is stageable when final_state is CLEARED and its claim_type is FINDING or PROPOSAL.
//     CLEARED leads with claim_type BACKGROUND are excluded (listed in excluded.jsonl): a
//     background sentence is not this paper's evidence.
//  S4 A key is staged when its stageable leads outnumber its non-CLEARED leads (REJECTED or
//     INSUFFICIENT). Otherwise it is listed as CONTESTED_BY_PANEL in excluded.jsonl.
//  S5 claim_type of an edge = FINDING if any of its stageable leads is FINDING, else PROPOSAL.
//     epistemic = OBSERVED for FINDING, SPECULATIVE for PROPOSAL. tier_cap applies only to
//     FINDING edges; PROPOSAL edges carry tier_cap null.
//  S6 perturbation = the FROM name's perturbation_hint from the reviewed alias table when set; else
//     the most common agreed panel perturbation label among the stageable leads (DISAGREE ignored);
//     MIXED when two labels tie; NOT_LABELLED when none agreed.
//  S7 Other labels (species, design, scope, clinical_form, oe_form, oe_stage): the value shared by
//     all stageable leads that give one; DISAGREE (labels) or MIXED (oe_*) when they differ.
//  S8 effect_class = DRUG_EFFECT for TREATS, INDUCES, CAUSES, PREVENTS; else MECHANISM.
//
// usage: node stage-g0-v2.mjs
import fs from "node:fs";
import path from "node:path";
import { sha256, readJSONL, writeJSONL } from "./lib.mjs";
import { V2, WORK_V2, REGISTRATION_V2, normaliseRelation, DRUG_EFFECT_RELATIONS } from "./v2lib.mjs";

const shared = (vals, conflict) => {
  const v = [...new Set(vals.filter((x) => x != null && x !== "DISAGREE"))];
  return v.length === 0 ? (vals.includes("DISAGREE") ? "DISAGREE" : null) : v.length === 1 ? v[0] : conflict;
};
const modal = (vals) => {
  const c = {};
  for (const v of vals) if (v && v !== "DISAGREE") c[v] = (c[v] ?? 0) + 1;
  const e = Object.entries(c).sort((a, b) => b[1] - a[1]);
  if (!e.length) return "NOT_LABELLED";
  if (e.length > 1 && e[0][1] === e[1][1]) return "MIXED";
  return e[0][0];
};

export function stageEdges(leadItems, verdictById) {
  const groups = new Map();
  for (const it of leadItems) {
    const v = verdictById.get(it.item_id);
    if (!v) continue; // not judged (should not happen after a complete first pass)
    const n = normaliseRelation(it.relation, it.polarity);
    const key = [it.pmid, it.from_id, n.relation, it.to_id, n.polarity].join("|");
    if (!groups.has(key)) groups.set(key, { key, rel: n, members: [] });
    groups.get(key).members.push({ it, v });
  }
  const edges = [], excluded = [];
  for (const g of [...groups.values()].sort((a, b) => a.key.localeCompare(b.key))) {
    const cleared = g.members.filter((m) => m.v.final_state === "CLEARED");
    const background = cleared.filter((m) => m.v.claim_type === "BACKGROUND");
    const stageable = cleared.filter((m) => m.v.claim_type !== "BACKGROUND");
    const notCleared = g.members.filter((m) => m.v.final_state !== "CLEARED");
    for (const m of background) excluded.push({ lead_id: m.it.item_id, edge_key_hash: sha256(g.key).slice(0, 12), reason: "BACKGROUND_CLAIM" });
    if (!stageable.length) continue;
    if (stageable.length <= notCleared.length) {
      excluded.push({ edge_key_hash: sha256(g.key).slice(0, 12), reason: "CONTESTED_BY_PANEL",
        lead_ids: g.members.map((m) => m.it.item_id).sort(), cleared: stageable.length, not_cleared: notCleared.length });
      continue;
    }
    const it0 = stageable[0].it;
    const claimType = stageable.some((m) => m.v.claim_type === "FINDING") ? "FINDING" : "PROPOSAL";
    const hint = stageable.map((m) => m.it.from_perturbation_hint).find(Boolean) ?? null;
    edges.push({
      edge_id: "E2-" + sha256(g.key).slice(0, 10),
      pmid: it0.pmid, from_id: it0.from_id, relation: g.rel.relation, to_id: it0.to_id, polarity: g.rel.polarity,
      relation_normalised: g.rel.normalised,
      perturbation: hint ?? modal(stageable.map((m) => m.v.labels?.perturbation)),
      perturbation_source: hint ? "alias_hint" : "panel",
      claim_type: claimType, epistemic: claimType === "FINDING" ? "OBSERVED" : "SPECULATIVE",
      tier_cap: claimType === "FINDING" ? (shared(stageable.map((m) => m.it.tier_cap), null) ?? null) : null,
      effect_class: DRUG_EFFECT_RELATIONS.has(g.rel.relation) ? "DRUG_EFFECT" : "MECHANISM",
      labels: Object.fromEntries(["species", "design", "scope", "clinical_form"].map((f) => [f, shared(stageable.map((m) => m.v.labels?.[f]), "DISAGREE")])),
      oe_form: shared(stageable.map((m) => m.it.oe_form), "MIXED"), oe_stage: shared(stageable.map((m) => m.it.oe_stage), "MIXED"),
      load_bearing: stageable.some((m) => m.v.load_bearing),
      lead_ids: stageable.map((m) => m.it.item_id).sort(),
      wings: [...new Set(stageable.map((m) => String(m.it.wing)))].sort(),
      runs: [...new Set(stageable.map((m) => m.it.run))].sort(),
      panel: { stageable: stageable.length, not_cleared: notCleared.length, background: background.length },
      quote_status: shared(stageable.map((m) => m.it.quote_status), "MIXED"),
      panel_state: "PANEL_CLEARED_HUMAN_UNVERIFIED", registration: REGISTRATION_V2,
    });
  }
  return { edges, excluded };
}

const isMain = !!process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop());
if (isMain) {
  const items = readJSONL(path.join(WORK_V2, "panel", "items-first.jsonl")).filter((i) => i.set === "lead");
  const verdictById = new Map(readJSONL(path.join(V2, "runs", "panel", "verdicts.jsonl")).filter((r) => r.pass === "first").map((r) => [r.item_id, r]));
  const missing = items.filter((i) => !verdictById.has(i.item_id)).length;
  if (missing) { console.error(`stage-g0-v2: ${missing} lead item(s) have no first-pass verdict; run the panel to completion first`); process.exit(1); }
  const { edges, excluded } = stageEdges(items, verdictById);
  const nodeRows = readJSONL(path.join(V2, "runs", "nodes.jsonl"));
  const aliases = JSON.parse(fs.readFileSync(path.join(V2, "aliases-v1.json"), "utf8")).aliases;
  const labelOf = new Map(aliases.map((a) => [a.id, a.label]));
  const nodes = new Map();
  for (const e of edges) for (const id of [e.from_id, e.to_id]) {
    if (!nodes.has(id)) {
      const rows = nodeRows.filter((r) => r.status === "RESOLVED" && r.id === id);
      nodes.set(id, { id, kind: rows[0]?.kind ?? null, names_seen: [...new Set(rows.map((r) => r.name))].sort(),
        label: labelOf.get(id) ?? null, local: id.startsWith("local:"), wings: new Set() });
    }
    for (const w of e.wings) nodes.get(id).wings.add(w);
  }
  const stagedNodes = [...nodes.values()].map((n) => ({ ...n, wings: [...n.wings].sort() })).sort((a, b) => a.id.localeCompare(b.id));
  const dir = path.join(V2, "staged");
  writeJSONL(path.join(dir, "edges.jsonl"), edges);
  writeJSONL(path.join(dir, "nodes.jsonl"), stagedNodes);
  writeJSONL(path.join(dir, "excluded.jsonl"), excluded);
  const cnt = (f) => edges.reduce((m, e) => { m[f(e)] = (m[f(e)] ?? 0) + 1; return m; }, {});
  console.log(JSON.stringify({
    staged_edges: edges.length, staged_nodes: stagedNodes.length, local_nodes: stagedNodes.filter((n) => n.local).length,
    cross_wing_nodes: stagedNodes.filter((n) => n.wings.length >= 2).length,
    by_effect_class: cnt((e) => e.effect_class), by_claim_type: cnt((e) => e.claim_type), by_perturbation: cnt((e) => e.perturbation),
    excluded: excluded.reduce((m, x) => { m[x.reason] = (m[x.reason] ?? 0) + 1; return m; }, {}),
    lead_items_in_staged_edges: edges.reduce((s, e) => s + e.lead_ids.length, 0),
  }, null, 2));
}
