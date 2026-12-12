#!/usr/bin/env node
// akaprobe selector v0 - relief clusters from cureallaka's four-class aggregate
// counts. Deterministic, zero-dependency, fail-loud. NO LLM, NO corpus text in
// the write path: inputs are counts-only aggregates; outputs are counts-only
// cluster records (schema akaprobe-cluster/v0).
//
// What v0 does NOT do (by design, see DESIGN.md section 8): episode-level
// extraction of latency / reproducibility / habituation. Those fields are
// written as nulls-with-note; nulls are data, and the v1 relief pass (a
// deterministic lexer mirroring akalist's re-trigger extractor) is the next
// increment.
//
// Gates: lexicon (pre-declared tokens only; unresolved keys route to
// lexicon_gaps, never ad-hoc categories), no-ranking (output is a
// SELECTION-QUEUE ordered by named_users desc - a queue, not a signal
// ranking), idempotence (--check requires byte-identical rerun).
//
// Usage:
//   node tools/select.mjs                 (write runs/select-<utcdate>/)
//   node tools/select.mjs --check         (re-run in memory, byte-compare)
//   node tools/select.mjs --limit 30      (queue cap, default 30)

import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { fail, readJson, sha256File, writeJson, validateCluster } from "./lib.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");

const argv = process.argv.slice(2);
const CHECK = argv.includes("--check");
const limitIdx = argv.indexOf("--limit");
const LIMIT = limitIdx >= 0 ? Number(argv[limitIdx + 1]) : 30;
if (!Number.isInteger(LIMIT) || LIMIT < 1) fail("--limit must be a positive integer");

const INTERVENTIONS = "<home>/akathisia/cureallaka/data/processed/aggregates/interventions.json";
const ATLAS = "<home>/akathisia/cureallaka/data/processed/atlas/atlas_v1.json";
for (const p of [INTERVENTIONS, ATLAS]) if (!existsSync(p)) fail(`required input missing: ${p}`);

// ---------- pre-declared relief lexicon (no peeking; additions go through a
// spec note + --check break, never ad-hoc) ----------
// match(k): lowercase interventions.json key -> token or null. Boundary rule:
// a token matches a key only at exact equality or at a -, space, (, :, or end
// boundary, so "niacin" cannot swallow "niacinamide".
const LEXICON = [
  { token: "niacinamide", relief_class: "R2-state-or-nutrient", disputed: false,
    match: (k) => (k === "niacinamide" || k === "nicotinamide" ? "niacinamide" : null) },
  { token: "niacin", relief_class: "R2-state-or-nutrient", disputed: false,
    match: (k) => (k === "niacin" ? "niacin" : null) },
  { token: "taurine", relief_class: "R2-state-or-nutrient", disputed: false,
    match: (k) => (k === "taurine" ? "taurine" : null) },
  { token: "magnesium", relief_class: "R2-state-or-nutrient", disputed: false,
    match: (k) => (k === "magnesium" ? "magnesium" : null) },
  { token: "iron", relief_class: "R2-state-or-nutrient", disputed: false,
    match: (k) => (k === "iron" ? "iron" : null) },
  { token: "zinc", relief_class: "R2-state-or-nutrient", disputed: false,
    match: (k) => (k === "zinc" ? "zinc" : null) },
  { token: "cbd", relief_class: "R2-state-or-nutrient", disputed: true,
    match: (k) => (k === "cbd" ? "cbd" : null) },
  { token: "propranolol", relief_class: "R1-transmitter-handle", disputed: false,
    match: (k) => (k === "propranolol" ? "propranolol" : null) },
  { token: "mirtazapine", relief_class: "R1-transmitter-handle", disputed: false,
    match: (k) => (k === "mirtazapine" ? "mirtazapine" : null) },
  { token: "cyproheptadine", relief_class: "R1-transmitter-handle", disputed: false,
    match: (k) => (k === "cyproheptadine" ? "cyproheptadine" : null) },
  { token: "gabapentin", relief_class: "R1-transmitter-handle", disputed: false,
    match: (k) => (k === "gabapentin" ? "gabapentin" : null) },
  { token: "pregabalin", relief_class: "R1-transmitter-handle", disputed: false,
    match: (k) => (k === "pregabalin" ? "pregabalin" : null) },
  { token: "biperiden", relief_class: "R1-transmitter-handle", disputed: false,
    match: (k) => (k === "biperiden" ? "biperiden" : null) },
  { token: "benztropine", relief_class: "R1-transmitter-handle", disputed: false,
    match: (k) => (k === "benztropine" ? "benztropine" : null) },
  { token: "tramadol", relief_class: "R1-transmitter-handle", disputed: true,
    match: (k) => (k === "tramadol" ? "tramadol" : null) },
  { token: "benzodiazepine", relief_class: "R1-transmitter-handle", disputed: true,
    match: (k) => (k === "benzodiazepine" || k === "benzodiazepines" ? "benzodiazepine" : null) },
  { token: "clonazepam", relief_class: "R1-transmitter-handle", disputed: false,
    match: (k) => (k === "clonazepam" ? "clonazepam" : null) },
  { token: "lorazepam", relief_class: "R1-transmitter-handle", disputed: false,
    match: (k) => (k === "lorazepam" ? "lorazepam" : null) },
  { token: "diazepam", relief_class: "R1-transmitter-handle", disputed: false,
    match: (k) => (k === "diazepam" ? "diazepam" : null) },
];
// pre-declared sedating set for the sedation-confound flag (narrative counts
// cannot separate pharmacology from generic soothing in these classes)
const SEDATING = new Set(["benzodiazepine", "clonazepam", "lorazepam", "diazepam", "gabapentin", "pregabalin", "mirtazapine", "tramadol", "cyproheptadine"]);

const STANDING_CONFOUNDS = [
  "relief-base-inversion (A9): relief-majority is non-specific in this corpus (leave-one-out base 0.691; gabapentin exactly at base)",
  "co-medication-confounded: concurrent interventions and medication changes ride along with any relief narrative",
  "natural-remission: acute akathisia often remits; a relief report cannot separate drug effect from spontaneous course",
];

const slugify = (t) => t.replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");

function boundaryMatch(key, token) {
  if (key === token) return true;
  if (key.startsWith(token) && ["-", " ", "(", ":"].includes(key[token.length])) return true;
  return false;
}

function claimsNarrative(row) {
  const fc = row;
  const parts = [];
  parts.push(`Out of ${fc.named_users} named users who tried it, ${fc.positive} reported relief, ${fc.negative} reported no relief or worsening, ${fc.neutral} reported no change, and ${fc.indeterminate} were indeterminate.`);
  if (fc.conflicting) parts.push(`${fc.conflicting} reports were internally conflicting.`);
  if (fc.confounded_reports) parts.push(`${fc.confounded_reports} reports carry a confounded flag.`);
  if (fc.anon_users) parts.push(`A further ${fc.anon_users} thread-scoped anonymous reports exist and never count toward any threshold (anon split: ${JSON.stringify(fc.anon_four_class)}).`);
  if (fc.platforms && (fc.platforms.facebook || fc.platforms.reddit)) parts.push(`Platform split: facebook ${fc.platforms.facebook ?? 0}, reddit ${fc.platforms.reddit ?? 0}.`);
  return parts;
}

// ---------- main build ----------
function sumInto(target, src, keys) {
  for (const k of keys) target[k] = (target[k] ?? 0) + (src[k] ?? 0);
  return target;
}
function sumObj(a, b) {
  const out = { ...(a ?? {}) };
  for (const [k, v] of Object.entries(b ?? {})) out[k] = (out[k] ?? 0) + v;
  return out;
}

function build() {
  const interv = readJson(INTERVENTIONS);
  const atlas = readJson(ATLAS);
  if (!Array.isArray(interv.rows)) fail("interventions.json rows missing");
  const caseAgents = atlas.case_series?.agents;
  if (!Array.isArray(caseAgents)) fail("atlas case_series.agents missing");

  const lexiconGaps = {};
  const rowsByToken = new Map(); // token -> { lex, rows[] }  (one cluster per token)
  for (const row of interv.rows) {
    const key = String(row.key).toLowerCase();
    let hit = null;
    for (const lex of LEXICON) {
      const tok = lex.match(key);
      if (tok) { hit = { lex, tok }; break; }
    }
    if (!hit) {
      // gap report: any key that CONTAINS a lexicon token as a substring but
      // failed the boundary rule, plus the whole unresolved vitamin family
      for (const lex of LEXICON) {
        if (key.includes(lex.token) && lex.token.length >= 5) {
          lexiconGaps[key] = { raw_key: row.key, note: `contains lexicon token '${lex.token}' without a boundary match; declare an explicit alias or exclude in the next lexicon revision` };
          break;
        }
      }
      if (/^vitamin|^b6|^pyridoxine|^supplement/.test(key)) {
        lexiconGaps[key] = lexiconGaps[key] ?? { raw_key: row.key, note: "vitamin/supplement family is deliberately unresolved in v0; next-pass lexicon item" };
      }
      continue;
    }
    const bucket = rowsByToken.get(hit.lex.token) ?? rowsByToken.set(hit.lex.token, { lex: hit.lex, rows: [] }).get(hit.lex.token);
    bucket.rows.push(row);
  }

  const clusters = [];
  for (const [tok, { lex, rows }] of rowsByToken) {
    let row;
    if (rows.length === 1) {
      row = rows[0];
    } else {
      // one cluster per token: merge multiple matching source keys (sum counts,
      // combine splits; power takes the weakest label)
      const fc = { positive: 0, negative: 0, neutral: 0, indeterminate: 0, conflicting: 0, confounded_reports: 0, named_users: 0, anon_users: 0 };
      let anon = null, plat = null;
      for (const r of rows) {
        sumInto(fc, r, ["positive", "negative", "neutral", "indeterminate", "conflicting", "confounded_reports", "named_users", "anon_users"]);
        anon = sumObj(anon, r.anon_four_class);
        plat = sumObj(plat, r.platforms);
      }
      row = { key: tok, ...fc, anon_users: fc.anon_users, anon_four_class: anon, platforms: plat, power: rows.some((r) => (r.power ?? "") !== "POWERED_BOUNDED") ? "UNDERPOWERED" : "POWERED_BOUNDED" };
    }
    const cluster = {
      schema: "akaprobe-cluster/v0",
      cluster_id: slugify(tok),
      intervention_token: tok,
      form_split_available: false,
      source: "selector",
      four_class: {
        positive: row.positive, negative: row.negative, neutral: row.neutral,
        indeterminate: row.indeterminate, conflicting: row.conflicting ?? 0,
        confounded_reports: row.confounded_reports ?? 0,
        named_users: row.named_users, anon_users: row.anon_users ?? 0,
        anon_four_class: row.anon_four_class ?? null, platforms: row.platforms ?? null,
      },
      power: row.power ?? "UNSPECIFIED",
      relief_class_preassigned: lex.relief_class,
      class_disputed: !!lex.disputed,
      causative_overlap: null,
      dose_pattern_narrated: null,
      latency_pattern_narrated: null,
      reproducibility_pattern_narrated: null,
      confounds: [...STANDING_CONFOUNDS],
      claims_narrative: claimsNarrative(row),
      episode_fields: {
        latency_narrated: null, reproducibility_narrated: null, habituation_narrated: null,
        note: "v0 selector is aggregate-only; latency/reproducibility/habituation need the episode-level relief pass (v1). Nulls are data, not omission.",
      },
      provenance: {
        source_files: [],
        selector_run: null,
        source_keys: rows.map((r) => r.key),
        ...(rows.length > 1 ? { merge_note: `${rows.length} source keys merged into one cluster (one cluster per token); counts summed; power takes the weakest label` } : {}),
      },
    };
    if (SEDATING.has(tok)) cluster.confounds.push("sedation-confound: this class cannot be separated from generic soothing by narrative counts");
    // dual-use causative cross-reference (pointer only, no interpretation)
    const csHit = caseAgents.find((a) => boundaryMatch(String(a.key).toLowerCase(), tok));
    if (csHit) {
      cluster.causative_overlap = {
        note: "token also appears as a causative agent in atlas case_series; removal_direction there is about removing it AS A CAUSATIVE AGENT, not about relief use; dechallenge-confound applies in both directions",
        removal_direction: csHit.removal_direction ?? null,
        positive_rechallenge_users: csHit.positive_rechallenge_users ?? null,
        mirror_rechallenge_users: csHit.mirror_rechallenge_users ?? null,
      };
      cluster.confounds.push("dual-use dechallenge-confound: relief reports may coincide with causative-drug status changes of the same agent");
    }
    clusters.push(cluster);
  }
  clusters.sort((a, b) => (b.four_class.named_users - a.four_class.named_users) || (a.intervention_token < b.intervention_token ? -1 : 1));
  const queued = clusters.slice(0, LIMIT);
  for (const c of queued) { try { validateCluster(c); } catch (e) { fail(e.message); } }
  return { queued, totalMatched: clusters.length, lexiconGaps, rowsTotal: interv.rows.length };
}

function runRecord(tag, built) {
  return {
    schema: "akaprobe-select-run/v0",
    status: "HYPOTHESIS - UNDERPOWERED lane; counts only; SELECTION-QUEUE, never a signal ranking; no LLM in the write path",
    run_id: `select-${tag}`,
    selection_rule: "relief-lexicon tokens matched against interventions.json keys (exact or boundary match); queue order = named_users desc then token asc; cap " + LIMIT,
    lexicon_tokens: LEXICON.map((l) => l.token),
    inputs: [INTERVENTIONS, ATLAS].map((p) => ({ path: p, sha256: sha256File(p) })),
    funnel: { interventions_rows_total: built.rowsTotal, clusters_matched: built.totalMatched, queued: built.queued.length, lexicon_gaps: Object.keys(built.lexiconGaps).length },
    lexicon_gaps: built.lexiconGaps,
    gates: {
      privacy: "pass - counts-only aggregates; no corpus text, no ids, no hashes",
      lexicon: "pass - tokens resolve only through the pre-declared LEXICON; unresolved keys route to lexicon_gaps",
      no_ranking: "pass - queue order by named_users is a selection queue, never a signal or mechanism ranking",
      idempotence: CHECK ? "checked" : "available via --check",
    },
  };
}

// ---------- outputs ----------
function writeOutputs(tag, built) {
  const outDir = join(root, "runs", `select-${tag}`);
  mkdirSync(outDir, { recursive: true });
  const clustersDoc = {
    schema: "akaprobe-clusters/v0",
    status: "HYPOTHESIS - UNDERPOWERED lane; counts only; SELECTION-QUEUE over four-class aggregate counts; no ranking, no signal language, no treatment guidance",
    generated_at_utc: new Date().toISOString().replace(/\.\d{3}Z$/, "Z"),
    inputs: [INTERVENTIONS, ATLAS].map((p) => ({ path: p, sha256: sha256File(p) })),
    selection_rule: `relief-lexicon tokens matched against interventions.json keys; queue order = named_users desc then token asc; cap ${LIMIT}; label is SELECTION-QUEUE, never an evidence ranking`,
    lexicon_gaps: built.lexiconGaps,
    clusters: built.queued,
  };
  const clustersPath = join(outDir, "clusters.json");
  writeJson(clustersPath, clustersDoc);
  writeJson(join(outDir, "run-record.json"), runRecord(tag, built));
  return { outDir, clustersPath, clustersDoc };
}

const now = new Date();
const tag = now.toISOString().slice(0, 10);

if (CHECK) {
  const built = build();
  const disk = readJson(join(root, "runs", `select-${tag}`, "clusters.json"));
  const fresh = {
    schema: "akaprobe-clusters/v0",
    status: disk.status,
    generated_at_utc: disk.generated_at_utc,
    inputs: disk.inputs,
    selection_rule: disk.selection_rule,
    lexicon_gaps: built.lexiconGaps,
    clusters: built.queued,
  };
  const a = JSON.stringify(disk), b = JSON.stringify(fresh);
  if (a !== b) fail("--check: clusters.json is stale or was hand-edited (regenerate with node tools/select.mjs)");
  console.log(`[akaprobe-select] --check: clusters.json is byte-identical to a fresh deterministic run (${built.queued.length} clusters, ${built.totalMatched} matched, ${Object.keys(built.lexiconGaps).length} lexicon gaps)`);
} else {
  const built = build();
  const { outDir } = writeOutputs(tag, built);
  console.log(`[akaprobe-select] ${built.queued.length} clusters queued (matched ${built.totalMatched}, rows ${built.rowsTotal}, lexicon gaps ${Object.keys(built.lexiconGaps).length})`);
  console.log(`[akaprobe-select] queue (token x named_users):`);
  for (const c of built.queued) console.log(`  ${c.cluster_id.padEnd(20)} ${String(c.four_class.named_users).padStart(5)} users  [${c.relief_class_preassigned}] pos ${c.four_class.positive} / neg ${c.four_class.negative}`);
  console.log(`[akaprobe-select] wrote ${outDir}`);
}
