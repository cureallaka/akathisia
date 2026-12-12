#!/usr/bin/env node
// HYPOTHESIS WING — builds the data file for the census generation-1 viewer
// (engine/census/gen1/viewer/). Reads only banked, committed artifacts:
// gen1/scores.json, gen1/inventory.json, gen1/citations.json, gen1/REGISTRATION.json,
// models_snapshot.json, model_families_DRAFT.json and the claims files the inventory
// selected (D4). No network, no model calls, no new numbers: every value shown in the
// viewer is copied from those files. Deterministic: two runs write identical bytes.
//
//   node engine/census/gen1_viewer.mjs            # writes gen1/viewer/data.js
//   node engine/census/gen1_viewer.mjs --check    # exits 1 if data.js is stale

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "..", "..");
const G1 = path.join(HERE, "gen1");
const OUT = path.join(G1, "viewer", "data.js");
const PHEN = ["chronic_persistent", "withdrawal", "tardive", "acute"]; // display order (SHORTLIST.md)

const readJson = (p) => JSON.parse(fs.readFileSync(p, "utf8"));
const sha = (p) => crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");

const scores = readJson(path.join(G1, "scores.json"));
const inventory = readJson(path.join(G1, "inventory.json"));
// a completed citation-existence pass (gen1/citations-complete.json) supersedes the partial T5 file when present
const CITES_FILE = fs.existsSync(path.join(G1, "citations-complete.json")) ? "citations-complete.json" : "citations.json";
const citations = readJson(path.join(G1, CITES_FILE));
const registration = readJson(path.join(G1, "REGISTRATION.json"));
const snapshot = readJson(path.join(HERE, "models_snapshot.json"));
const families = readJson(path.join(HERE, "model_families_DRAFT.json"));

const slugs = snapshot.models.map((m) => m.slug);
const r2 = (x) => (typeof x === "number" ? Math.round(x * 1000) / 1000 : x ?? null);

function readClaim(rel) {
  if (!rel) return null;
  const p = path.join(ROOT, rel);
  if (!fs.existsSync(p)) return { missing_file: rel };
  const j = readJson(p);
  const c = (j.claims || [])[0];
  if (!c) return { empty: true, file: rel, extractor: j.model ?? null };
  const models = {};
  for (const [k, v] of Object.entries(c.models || {})) {
    const slug = slugs.find((s) => s.toLowerCase() === k.toLowerCase()) || k;
    models[slug] = {
      e: PHEN.map((ph) => (v?.[ph]?.effect ?? null)),
      c: PHEN.map((ph) => (v?.[ph]?.conf ?? null)),
      why: v?.why ?? null,
    };
  }
  return {
    file: rel,
    extractor: j.model ?? null,
    source_answer: j.source_answer ?? null,
    layer: c.census_layer ?? null,
    tier: c.census_tier ?? null,
    uniprot: c.uniprot ?? null,
    target_name: c.target_name ?? null,
    perturbation_text: c.perturbation ?? null,
    species_system: c.species_system ?? null,
    persistence: c.persistence_term ?? null,
    direction_note: c.direction_note ?? null,
    falsifier: c.falsifier ?? null,
    why_verbatim: c.why_verbatim ?? null,
    citations: (c.citations || []).map((x) => ({ id: x.id ?? null, title: x.title ?? null, year: x.year || null })),
    models,
  };
}

const rows = [];
const detail = {};
for (const [id, s] of Object.entries(scores.rows)) {
  const inv = Object.values(inventory.rows).find((r) => r.cell_id === id);
  const d1 = s.repeat1?.status === "USED" ? readClaim(s.repeat1.claims_file) : null;
  const d2 = s.repeat2?.status === "USED" ? readClaim(s.repeat2.claims_file) : null;
  const meta = d1 && !d1.empty ? d1 : d2 && !d2.empty ? d2 : {};
  const ph = {};
  for (const p of PHEN) {
    const x = s.phenotypes?.[p] || {};
    ph[p] = {
      M: r2(x.M), m1: r2(x.m_r1), m2: r2(x.m_r2), v1: x.verdict_r1 ?? null, v2: x.verdict_r2 ?? null,
      st: !!x.stable, ls: x.listed ?? null, pair: x.direction_pair ?? null, fam: x.family_support ?? null,
      bd: r2(x.board_M?.["dopamine-striatal"]), bo: r2(x.board_M?.["all-others"]),
      p1: x.persistence_r1 ?? null, p2: x.persistence_r2 ?? null,
    };
  }
  const cites = citations.rows[id] || null;
  rows.push({
    id, gene: s.gene, pert: s.perturbation, role: s.census_role, dir: s.direction_source,
    layer: meta.layer ?? null, tier: meta.tier ?? null, uniprot: meta.uniprot ?? null,
    asks: s.lifetime_census_asks ?? null, cap: !!s.cap_exceeded,
    r1: s.repeat1?.status ?? null, r2: s.repeat2?.status ?? null,
    ph, cites,
  });
  detail[id] = {
    repeats: [
      { status: s.repeat1?.status ?? null, run: s.repeat1?.run ?? null, ask: s.repeat1?.ask_id ?? null, superseded: inv?.repeat1?.superseded_valid ?? [], errors: inv?.repeat1?.format_errors ?? [], rec: d1 },
      { status: s.repeat2?.status ?? null, run: s.repeat2?.run ?? null, ask: s.repeat2?.ask_id ?? null, superseded: inv?.repeat2?.superseded_valid ?? [], errors: inv?.repeat2?.format_errors ?? [], rec: d2 },
    ],
  };
}
rows.sort((a, b) => (a.gene < b.gene ? -1 : a.gene > b.gene ? 1 : a.pert < b.pert ? -1 : a.pert > b.pert ? 1 : 0));

const phenotypes = {};
for (const p of PHEN) {
  const x = scores.phenotypes[p];
  phenotypes[p] = {
    T: x.T, reservoir_n: x.reservoir_n, reservoir_above_T: x.reservoir_above_T, rated_above_T: x.rated_above_T,
    stability: x.stability, relief: x.relief_ids.length, worsen: x.worsen_ids.length, same_sign_pairs: x.same_sign_pairs,
    controls: x.controls.map((c) => ({ id: c.cell_id, M: r2(c.M), m1: r2(c.m_r1), m2: r2(c.m_r2), v1: c.verdict_r1, v2: c.verdict_r2, above: Math.abs(c.M) > x.T })),
  };
}

const data = {
  banner: scores.banner,
  generated_by: "engine/census/gen1_viewer.mjs",
  sources: {
    "gen1/scores.json": sha(path.join(G1, "scores.json")),
    "gen1/inventory.json": sha(path.join(G1, "inventory.json")),
    ["gen1/" + CITES_FILE]: sha(path.join(G1, CITES_FILE)),
    "gen1/REGISTRATION.json": sha(path.join(G1, "REGISTRATION.json")),
    "models_snapshot.json": sha(path.join(HERE, "models_snapshot.json")),
    "model_families_DRAFT.json": sha(path.join(HERE, "model_families_DRAFT.json")),
  },
  phen_order: PHEN,
  definitions: registration.definitions,
  families_lens: scores.families_lens,
  citations_note: { banner: citations.banner, partial: citations.partial, partial_reason: citations.partial_reason, summary: citations.summary },
  models: snapshot.models.map((m) => ({ slug: m.slug, label: m.label, one_line: m.one_line, persistence: m.persistence, gates: m.gates })),
  families: families.families.map((f) => ({ id: f.id, board: f.board, members: f.members })),
  phenotypes,
  rows,
  detail,
};

const text =
  "// HYPOTHESIS WING — generated by engine/census/gen1_viewer.mjs; do not edit by hand.\n" +
  "// Model-consistency screening data, never evidence, never treatment guidance.\n" +
  "window.CENSUS_GEN1 = " + JSON.stringify(data) + ";\n";

if (process.argv.includes("--check")) {
  const cur = fs.existsSync(OUT) ? fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") : ""; // core.autocrlf may rewrite line ends on checkout
  if (cur !== text) { console.error("gen1/viewer/data.js is stale: re-run node engine/census/gen1_viewer.mjs"); process.exit(1); }
  console.log("gen1/viewer/data.js is current");
} else {
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, text);
  console.log(`wrote ${path.relative(ROOT, OUT)} (${rows.length} rows, ${(text.length / 1e6).toFixed(2)} MB)`);
}
