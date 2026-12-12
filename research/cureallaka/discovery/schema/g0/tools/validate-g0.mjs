// validate-g0.mjs -- T6 (R9). Validates the staged JSONL in G0/staged/ against the staging
// rules: nodes.jsonl one line per resolved id with {id, kind, names_seen, wings}; edges.jsonl
// one line per stageable lead with the R9 field set, panel_state PANEL_CLEARED_HUMAN_UNVERIFIED
// and registration schema-g0-v1. No markdown graph files, no Gate 0 change.
//
// usage: node validate-g0.mjs
import fs from "node:fs";
import path from "node:path";
import { G0, REGISTRATION, POLARITIES, readJSONL } from "./lib.mjs";

const staged = path.join(G0, "staged");
const errs = [];
const err = (f, m) => errs.push(`${path.relative(G0, f)}: ${m}`);

if (!fs.existsSync(staged)) { console.error("validate-g0: no staged/ directory (nothing staged yet)"); process.exit(2); }
for (const f of fs.readdirSync(staged)) {
  if (!f.endsWith(".jsonl")) err(path.join(staged, f), `unexpected non-JSONL file in staged/ (R9: no markdown graph files)`);
}

const KINDS_OK = new Set(["PROTEIN", "CELL_TYPE", "REGION", "CONNECTION", "PROCESS", "COMPOUND", "SYMPTOM", "AKATHISIA"]);
const TIER_OK = new Set(["T1", "T2", "T3", "T4", "T5", null]);
const QUOTE_OK = new Set(["EXACT", "COMPACT", null]);
const nodes = readJSONL(path.join(staged, "nodes.jsonl"));
const edges = readJSONL(path.join(staged, "edges.jsonl"));

const nodeIds = new Set();
for (const [i, n] of nodes.entries()) {
  if (!n.id || typeof n.id !== "string") err("nodes.jsonl", `line ${i + 1}: id missing`);
  else if (nodeIds.has(n.id)) err("nodes.jsonl", `line ${i + 1}: duplicate id ${n.id}`);
  else nodeIds.add(n.id);
  if (!KINDS_OK.has(n.kind)) err("nodes.jsonl", `line ${i + 1}: kind ${n.kind} not an allowed kind`);
  if (!Array.isArray(n.names_seen) || !n.names_seen.length) err("nodes.jsonl", `line ${i + 1}: names_seen empty`);
  if (!Array.isArray(n.wings)) err("nodes.jsonl", `line ${i + 1}: wings not an array`);
}

const edgeFields = ["lead_id", "wing", "run", "from_id", "to_id", "relation", "polarity", "oe_form",
  "oe_stage", "panel_labels", "pmid", "tier_cap", "quote_status", "load_bearing", "panel_state", "registration"];
const seenLeads = new Set();
for (const [i, e] of edges.entries()) {
  const line = `line ${i + 1}`;
  for (const f of edgeFields) if (!(f in e)) err("edges.jsonl", `${line}: missing field ${f}`);
  if (!/^L-[0-9a-f]{10}$/.test(e.lead_id ?? "")) err("edges.jsonl", `${line}: lead_id not L-<10 hex>`);
  else if (seenLeads.has(e.lead_id)) err("edges.jsonl", `${line}: duplicate lead_id ${e.lead_id}`);
  else seenLeads.add(e.lead_id);
  if (!nodeIds.has(e.from_id)) err("edges.jsonl", `${line}: from_id ${e.from_id} not staged in nodes.jsonl`);
  if (!nodeIds.has(e.to_id)) err("edges.jsonl", `${line}: to_id ${e.to_id} not staged in nodes.jsonl`);
  if (!POLARITIES.includes(e.polarity)) err("edges.jsonl", `${line}: polarity ${e.polarity} not allowed`);
  if (!TIER_OK.has(e.tier_cap)) err("edges.jsonl", `${line}: tier_cap ${e.tier_cap} not allowed`);
  if (!QUOTE_OK.has(e.quote_status)) err("edges.jsonl", `${line}: quote_status ${e.quote_status} not allowed`);
  if (e.panel_state !== "PANEL_CLEARED_HUMAN_UNVERIFIED") err("edges.jsonl", `${line}: panel_state ${e.panel_state}`);
  if (e.registration !== REGISTRATION) err("edges.jsonl", `${line}: registration ${e.registration}`);
  if (typeof e.load_bearing !== "boolean") err("edges.jsonl", `${line}: load_bearing not boolean`);
  if (!/^\d+$/.test(String(e.pmid ?? ""))) err("edges.jsonl", `${line}: pmid not numeric`);
}

if (errs.length) {
  console.error(`validate-g0: FAIL (${errs.length} problem(s))`);
  for (const e of errs.slice(0, 40)) console.error("  " + e);
  if (errs.length > 40) console.error(`  ... ${errs.length - 40} more`);
  process.exit(1);
}
console.log(`validate-g0: PASS (${nodes.length} node(s), ${edges.length} edge(s))`);