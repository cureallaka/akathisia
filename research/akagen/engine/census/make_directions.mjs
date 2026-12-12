#!/usr/bin/env node
// make_directions.mjs — DIRECTION PROVENANCE for the census universe.
// v2 (maintainer directive 2026-10-02, Phase 5 draft v2 item 1):
//   - ADCY5 and PDE10A become OPEN (owner_example withdrawn).
//   - ALL OmniPath-sign Tier-2 rows are reclassified OPEN; the signs stay in
//     evidence. A database sign describes how an upstream protein regulates
//     this node — it does not say which perturbation is the meaningful one to
//     rate, so no Tier-2 row carries a database-chosen direction any more.
//   - OPEN rows are rated in BOTH directions in Phase 5. No direction screen
//     (census_direction_v1.md is retired, never run).
//   - Every total in the output is computed from the files; nothing typed.
// Tier 1 keeps ChEMBL-derived directions where the curated action_types agree
// (source chembl_actions); conflicts and unmapped actions stay OPEN.
// The tool NEVER edits census/. Offline, deterministic.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { WING, readJSON, writeJSON } from "../lib/ledger.mjs";

const UNIVERSE_NAME = (() => { const i = process.argv.indexOf("--targets"); return i !== -1 ? process.argv[i + 1] : "targets-v1.json"; })();
const UNIVERSE = path.join(WING, "census", UNIVERSE_NAME);
const TIER2 = path.join(WING, "census", "work", "tier2.json");
const OUT = path.join(WING, "engine", "census", "directions_v2.json");

// Fixed choice list (the GRIN2B lesson): Tier 1 terms from ChEMBL action_type
// vocabulary; Tier 2 has NO database terms any more (all rows open); "open" is
// shared. Anything the list cannot carry goes in `note`.
const TIER1_TERMS = ["agonism", "partial agonism", "antagonism", "inverse agonism", "inhibition", "activation", "blockade", "negative allosteric modulation", "positive allosteric modulation", "other"];
const ACTION_MAP = {
  "AGONIST": "agonism",
  "PARTIAL AGONIST": "partial agonism",
  "ANTAGONIST": "antagonism",
  "INVERSE AGONIST": "inverse agonism",
  "INHIBITOR": "inhibition",
  "ACTIVATOR": "activation",
  "BLOCKER": "blockade",
  "NEGATIVE ALLOSTERIC MODULATOR": "negative allosteric modulation",
  "POSITIVE ALLOSTERIC MODULATOR": "positive allosteric modulation",
  "ALLOSTERIC ANTAGONIST": "negative allosteric modulation",
};

const universe = readJSON(UNIVERSE);
const tier2 = readJSON(TIER2);
const neighbours = new Map((tier2.neighbours || []).map((n) => [n.gene_symbol, n]));

const rows = [];
const tally = {
  tier1: { chosen: 0, open_conflict: 0, open_unmapped: 0, open_none: 0 },
  tier2: { open_with_signs: 0, open_no_edges: 0 },
};
for (const t of universe.targets) {
  const g = t.target_id;
  let rec;
  if (t.tier === 1) {
    const terms = [...new Set((t.drug_actions || []).map((a) => ACTION_MAP[a.action_type]).filter(Boolean))];
    const rawActions = [...new Set((t.drug_actions || []).map((a) => a.action_type))];
    if (terms.length === 1) {
      rec = { term: terms[0], note: null, source: "chembl_actions", evidence: { chembl_action_types: rawActions, n_action_records: (t.drug_actions || []).length } };
      tally.tier1.chosen++;
    } else if (terms.length > 1) {
      rec = { term: "open", note: "conflicting curated directions: " + terms.join(" vs "), source: "open", evidence: { chembl_action_types: rawActions }, open_reason: "conflict" };
      tally.tier1.open_conflict++;
    } else {
      rec = { term: "open", note: "no curated action_type maps to the fixed list" + (rawActions.length ? " (raw action_types: " + rawActions.join(", ") + ")" : ""), source: "open", evidence: { chembl_action_types: rawActions }, open_reason: rawActions.length ? "unmapped" : "none" };
      if (rawActions.length) tally.tier1.open_unmapped++; else tally.tier1.open_none++;
    }
  } else {
    // v2: every Tier-2 row is OPEN; OmniPath signs are carried as evidence.
    const n = neighbours.get(g);
    const ups = n?.upstream || [];
    const signs = ups.map((u) => (u.sign === "stimulation" ? "increase" : u.sign === "inhibition" ? "decrease" : u.sign));
    rec = {
      term: "open",
      note: "Tier-2 row: no database direction (v2 reclassification; the OmniPath sign describes upstream regulation, not the perturbation to rate)",
      source: "open",
      evidence: { n_upstream: ups.length, ...(ups.length ? { upstream_signs: signs, upstream_genes: ups.map((u) => u.gene_symbol) } : {}) },
      open_reason: ups.length ? "v2_reclassified_signs_in_evidence" : "no_edges",
    };
    if (ups.length) tally.tier2.open_with_signs++; else tally.tier2.open_no_edges++;
  }
  rows.push({ target_id: g, tier: t.tier, layer: t.layer, ...rec });
}

const openN = rows.filter((r) => r.term === "open").length;
const doc = {
  schema: "akagen-census-directions/v2",
  generated_utc: new Date().toISOString(),
  lane: "HYPOTHESIS WING — direction provenance for the census universe: where each target's rated perturbation comes from. A direction is what the grid rates, never a claim about akathisia, never treatment guidance (AGENTS.md rules 1, 5).",
  registered_rule: "Owner directive 2026-10-02 (Phase 5 draft v2 item 1): owner examples withdrawn (ADCY5, PDE10A -> OPEN); all OmniPath-sign Tier-2 rows reclassified OPEN with the signs kept in evidence; Tier 1 keeps ChEMBL-derived directions where the curated action_types agree. OPEN rows are rated in BOTH directions; no direction screen (census_direction_v1.md retired, never run). Every total here is computed from the files.",
  superseded: "directions_v1.json (had 2 owner_example rows and 265 OmniPath-sign-derived Tier-2 directions) — kept as the historical artifact; the pilot rendered ADCY5/PDE10A under owner-example directions, which v2 withdraws prospectively.",
  term_lists: { tier1: TIER1_TERMS, tier2: [], shared: ["open"], free_text_note: "any nuance the fixed list cannot carry goes in note, never by editing the term" },
  mapping_note: "OmniPath upstream signs stay in evidence only: a sign describes how the upstream protein regulates this node — which is data, but it is not a statement that 'decrease' (or 'increase') is the perturbation worth rating.",
  freeze: (() => {
    // cite the freeze that actually matches the universe file being used
    const dir = path.join(WING, "census");
    const actual = crypto.createHash("sha256").update(fs.readFileSync(UNIVERSE)).digest("hex");
    for (const f of fs.readdirSync(dir).filter((f) => /^FREEZE-.*\.json$/.test(f)).sort().reverse()) {
      const fr = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
      if (fr.targets_file === "census/" + UNIVERSE_NAME && fr.targets_sha256 === actual) return { file: "census/" + f, targets_file: "census/" + UNIVERSE_NAME, targets_sha256: fr.targets_sha256 };
    }
    return { file: null, targets_file: "census/" + UNIVERSE_NAME, targets_sha256: actual, note: "no freeze file matches this universe file — the directions are built against an unfrozen universe" };
  })(),
  tally,
  open_handling: { rule: "OPEN rows are rated in BOTH directions (two grid rows per open row)", screen: "none — the direction-only screen is retired (never run)" },
  rows,
};
writeJSON(OUT, doc);
console.log("WROTE " + path.relative(WING, OUT) + " — " + rows.length + " rows, " + openN + " open, " + (rows.length - openN) + " chosen (all Tier 1, chembl_actions)");
console.log("tally: " + JSON.stringify(tally));