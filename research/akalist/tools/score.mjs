#!/usr/bin/env node
// akalist criteria engine - deterministic, zero-dependency, fail-loud.
// Implements schema/criteria.md (frozen v2.1) over data/register-v2.1.json
// with coefficients from data/params.json. NO agent writes a score; this file
// computes every number. All outputs carry the params' status string.

import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");

function load(rel) {
  const p = rel.startsWith("/") || /^[A-Za-z]:[\\/]/.test(rel) ? rel : join(root, rel);
  return JSON.parse(readFileSync(p, "utf8"));
}

const params = load("data/params.json");
const registerPath = process.env.AKALIST_REGISTER ?? "data/register-v2.1.json";
const register = load(registerPath);

function fail(msg) {
  console.error(`[score] FAIL: ${msg}`);
  process.exit(2);
}

// ---------- validation (fail-loud) ----------
const requiredEntryFields = ["id", "name", "mechanism", "stage_cells", "pole", "axis", "proxy", "data_ledger", "experiment", "liability", "kill_condition", "protection", "provenance_turns"];
const cellKeys = ["A", "W", "C", "T"];
const byId = new Map();
for (const e of register.entries) {
  if (e.excluded_from_scoring) { byId.set(e.id, e); continue; } // folded records: kept for provenance, not scored
  for (const f of requiredEntryFields) if (e[f] === undefined) fail(`entry ${e.id}: missing required field ${f}`);
  for (const c of cellKeys) {
    const cell = e.stage_cells[c];
    if (!cell || typeof cell.sign !== "string" || !cell.note) fail(`entry ${e.id}: stage cell ${c} needs sign+note`);
    const s = cell.sign;
    const base = s.endsWith("cond") ? s[0] : s;
    if (!(base in params.sign_values)) fail(`entry ${e.id}: unknown sign ${s}`);
  }
  if (!(e.proxy.distance in params.proxy_weights)) fail(`entry ${e.id}: proxy distance ${e.proxy.distance} not in params`);
  if (!(e.data_ledger.exists in params.data_exists_weights)) fail(`entry ${e.id}: exists ${e.data_ledger.exists} not in params`);
  if (!(e.data_ledger.construct_match in params.construct_match_weights)) fail(`entry ${e.id}: construct_match ${e.data_ledger.construct_match} not in params`);
  const provs = e.data_ledger.provenance ?? [];
  if (!Array.isArray(provs) || provs.length === 0) fail(`entry ${e.id}: provenance list empty`);
  for (const p of provs) if (!(p in params.provenance_weights)) fail(`entry ${e.id}: provenance ${p} not in params`);
  byId.set(e.id, e);
}
// link symmetry lint
const warnings = [];
for (const e of register.entries) {
  for (const link of e.correlated_with ?? []) {
    if (!byId.has(link.id)) fail(`entry ${e.id}: correlated_with unknown id ${link.id}`);
    if (!(link.type in params.axis_discounts) && link.type !== "complementary-two-tool")
      fail(`entry ${e.id}: link type ${link.type} not in params`);
    const other = byId.get(link.id);
    const back = (other.correlated_with ?? []).find((l) => l.id === e.id);
    if (!back) warnings.push(`one-sided link: ${e.id} -> ${link.id} (no reciprocal)`);
    else if (back.type !== link.type) warnings.push(`asymmetric link type: ${e.id}->${link.id} is ${link.type}, reciprocal is ${back.type}`);
  }
}
for (const w of warnings) console.warn(`[score] WARN: ${w}`);

// ---------- coefficient helpers ----------
const bestProvenance = (provs) => Math.max(...provs.map((p) => params.provenance_weights[p]));
const signValue = (sign) => {
  const cond = sign.endsWith("cond");
  const base = params.sign_values[cond ? sign[0] : sign];
  return cond ? base * params.conditional_sign_penalty : base;
};
const axisDiscount = (e, excludedIds) => {
  let d = 1;
  for (const link of e.correlated_with ?? []) {
    if (link.type === "complementary-two-tool") continue; // two-tool pairs never discount each other
    if (excludedIds.has(link.id)) continue; // folded entries are not competing; no redundancy discount applies
    d *= params.axis_discounts[link.type];
  }
  return d;
};

// ---------- core computation ----------
function computeVector(vectorName) {
  const vec = params.cell_vectors[vectorName];
  const sum = Object.values(vec).reduce((a, b) => a + b, 0);
  const seated = register.entries.filter((e) => !e.excluded_from_scoring);
  const excludedIds = new Set(register.entries.filter((e) => e.excluded_from_scoring).map((e) => e.id));
  const rows = seated.map((e) => {
    const coverage = cellKeys.reduce((acc, c) => acc + signValue(e.stage_cells[c].sign) * (vec[c] / sum), 0);
    const proxyW = params.proxy_weights[e.proxy.distance];
    const existsW = params.data_exists_weights[e.data_ledger.exists];
    const matchW = params.construct_match_weights[e.data_ledger.construct_match];
    const provW = bestProvenance(e.data_ledger.provenance);
    const axisD = axisDiscount(e, excludedIds);
    const raw = coverage * proxyW * existsW * matchW * provW;
    const score = raw * axisD;
    return {
      id: e.id,
      name: e.name,
      coverage,
      proxyW, existsW, matchW, provW, axisD,
      score,
      conditional_cells: cellKeys.filter((c) => e.stage_cells[c].sign.endsWith("cond")),
    };
  });
  rows.sort((a, b) => b.score - a.score);
  rows.forEach((r, i) => (r.rank_no_protection = i + 1));
  // protection: one-rank cap upward, order-preserving swap
  const withProt = rows.map((r) => ({ ...r }));
  const cap = params.protection.cap_ranks;
  for (let i = 1; i < withProt.length; i++) {
    const e = seated.find((x) => x.id === withProt[i].id);
    if (e.protection.status === "channel-development-reserve" && i - cap >= 0) {
      // attempt to move up by up to cap ranks
      for (let step = 0; step < cap; step++) {
        const j = withProt.findIndex((r) => r.id === withProt[i].id);
        if (j > 0) {
          [withProt[j - 1], withProt[j]] = [withProt[j], withProt[j - 1]];
        }
      }
    }
  }
  withProt.forEach((r, i) => (r.rank_protected = i + 1));
  return { vector: vectorName, rows: rows.map((r) => ({ ...r, rank_protected: withProt.find((w) => w.id === r.id).rank_protected })) };
}

const vectors = Object.keys(params.cell_vectors).filter((k) => k !== "note");
const results = { schema: "akalist-scores/v1", params_status: params.status, generated_by: "tools/score.mjs (deterministic)", folded_entries: register.entries.filter((e) => e.excluded_from_scoring).map((e) => ({ id: e.id, folded_into: e.folded_into })), vectors: {} };
for (const v of vectors) results.vectors[v] = computeVector(v);

// audit sensitivity: protection movement vs vector movement (rank deltas)
results.audit_sensitivity = { protection_cap: params.protection.cap_ranks, per_entry: {} };
for (const e of register.entries.filter((x) => !x.excluded_from_scoring)) {
  const ranksNo = vectors.map((v) => results.vectors[v].rows.find((r) => r.id === e.id).rank_no_protection);
  const ranksProt = vectors.map((v) => results.vectors[v].rows.find((r) => r.id === e.id).rank_protected);
  const vectorSpan = Math.max(...ranksNo) - Math.min(...ranksNo);
  const protSpan = Math.max(...ranksProt.map((r, i) => ranksNo[i] - r));
  results.audit_sensitivity.per_entry[e.id] = { ranks_no_protection: ranksNo, ranks_protected: ranksProt, vector_span: vectorSpan, max_protection_lift: protSpan };
}

const outPath = join(root, "data", "scores.json");
writeFileSync(outPath, JSON.stringify(results, null, 2));
console.log(`[score] wrote ${outPath}`);
for (const v of vectors) {
  console.log(`[score] ${v}:`);
  for (const r of results.vectors[v].rows) {
    console.log(`  ${String(r.rank_no_protection).padStart(2)}  (prot ${String(r.rank_protected).padStart(2)})  ${r.id}  score=${r.score.toFixed(4)}`);
  }
}
console.log(`[score] params status: ${params.status}`);
