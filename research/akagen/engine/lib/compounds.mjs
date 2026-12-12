// compounds.mjs — the persistent compound registry (handoff §5 step 3, F6):
// the 105 Phase-C compound blocks pooled across cells, keyed by CANONICAL
// ligand class (same stage-2.5 normalize/consolidate machinery as families),
// joined to the seeds they serve and, through seeds, to family ids (the
// `mapped` hypothesis flag). HYPOTHESIS WING: a registry entry is a model-
// consistency hypothesis about ligand classes, never treatment guidance
// (AGENTS.md rules 1, 2, 5); no dosing anywhere.
import fs from "node:fs";
import path from "node:path";
import { ENGINE, readJSON, latestAsks } from "./ledger.mjs";
import { slugify, tokenSet, jaccard } from "./families.mjs";

export const COMPOUNDS_PATH = path.join(ENGINE, "ledger", "compounds.json");
export const COMPOUND_POOL = path.join(ENGINE, "ledger", "families_work", "compound_pool");

// Pool every compound-schema claim from the run cell dirs with provenance.
export function poolCompoundClaims(runDirs) {
  const byAsk = new Map(latestAsks().map((r) => [r.ask_id, r]));
  const pool = [];
  let gi = 0; // global ordinal — normalize.mjs enumerated the same order in the pool stage's single claims file
  for (const runDir of runDirs) {
    const abs = path.isAbsolute(runDir) ? runDir : path.join(ENGINE, runDir.replace(/^engine[\\/]/, ""));
    const cellsDir = path.join(abs, "cells");
    if (!fs.existsSync(cellsDir)) continue;
    for (const d of fs.readdirSync(cellsDir)) {
      const cdir = path.join(cellsDir, d, "claims");
      if (!fs.existsSync(cdir)) continue;
      for (const f of fs.readdirSync(cdir).filter((x) => x.endsWith(".json")).sort()) {
        const doc = readJSON(path.join(cdir, f));
        if (doc.schema !== "compound") continue;
        const label = doc.label;
        const askId = label.replace(/_(gemini2?|deepseek|cblock2?)$/, "");
        const ask = byAsk.get(askId);
        if (!ask) throw new Error("compound claim label not in ledger: " + label);
        (doc.claims || []).forEach((c, ci) => {
          pool.push({
            label, ci, gi: gi++, ask_id: askId, cell_id: ask.cell_id, profile: ask.profile,
            run: path.basename(abs),
            compound: c.compound || "", target: c.target || "", action: c.action || "",
            direction_fit: c.direction_fit || "?", state_caveats: c.state_caveats || "",
            contradiction_risk: c.contradiction_risk || "", evidence: c.evidence || [],
            specificity: c.specificity || null, mechanism_served: c.mechanism_served || "",
          });
        });
      }
    }
  }
  return pool;
}

// Best family for a seed: akagen seeds carry the family slug directly;
// akapath census slugs are matched by token overlap against the registry.
export function seedFamily(seedOrigin, seedSlug, families) {
  if (seedOrigin === "akagen") {
    const direct = (families || []).find((f) => f.id === "fam_" + seedSlug);
    return direct ? direct.id : null;
  }
  const st = tokenSet(String(seedSlug || "").replace(/-/g, " "));
  if (!st.size) return null;
  let best = null, bestScore = 0;
  for (const f of families || []) {
    const ft = tokenSet(f.name);
    const score = jaccard(ft, st);
    if (score > bestScore) { bestScore = score; best = f.id; }
  }
  return bestScore >= 0.28 ? best : null;
}

export function buildCompoundRegistry(pool, families, { normalizedDoc = null, consolidatedDoc = null, classConsolidatedDoc = null } = {}) {
  // canonical ligand class from the stage-2.5 outputs (alignment by the pool's
  // global ordinal, which the pool stage wrote as the single claims file
  // normalize.mjs enumerated), then two merge layers: the consolidator's
  // RAW-NAME merges (raw -> modal canonical of its claims -> edge), and the
  // pair-adjudicated CANONICAL-class merges (canonical -> canonical).
  let canonByIndex = new Map(), rawEdges = new Map(), classEdges = new Map();
  if (normalizedDoc) for (const a of normalizedDoc.assignments || []) if (a.canonical) canonByIndex.set(a.i, String(a.canonical).trim());
  for (const c of pool) if (!c.canonical) c.canonical = canonByIndex.get(c.gi) || c.compound;
  if (consolidatedDoc) {
    const rawToCanon = new Map();
    for (const c of pool) {
      const raw = String(c.compound || "").toLowerCase();
      if (raw && !rawToCanon.has(raw)) rawToCanon.set(raw, c.canonical);
    }
    const names = new Set(pool.map((c) => c.canonical));
    for (const m of consolidatedDoc.merges || []) {
      const ca = rawToCanon.get(String(m.id || "").toLowerCase());
      const cb = rawToCanon.get(String(m.merge_into || "").toLowerCase());
      if (ca && cb && ca !== cb && names.has(ca) && names.has(cb)) rawEdges.set(ca, cb);
    }
  }
  if (classConsolidatedDoc) {
    const names = new Set(pool.map((c) => c.canonical));
    for (const m of classConsolidatedDoc.merges || []) {
      const ca = String(m.id || "").trim(), cb = String(m.merge_into || "").trim();
      if (names.has(ca) && names.has(cb) && ca !== cb) classEdges.set(ca, cb);
    }
  }
  for (const c of pool) {
    let n = c.canonical, hops = 0;
    while ((rawEdges.has(n) || classEdges.has(n)) && hops++ < 5) n = rawEdges.get(n) || classEdges.get(n);
    c.canonical = n;
  }
  const byKey = new Map();
  for (const c of pool) {
    const key = slugify(c.canonical);
    if (!key) continue;
    let e = byKey.get(key);
    if (!e) {
      e = {
        id: "cmp_" + key, canonical: c.canonical, aliases: [], target: c.target,
        actions: [], direction_fit_votes: {}, direction_fit: null, specificity_votes: {},
        state_caveats: [], contradiction_risks: [], evidence: [], mechanism_served_examples: [],
        n_blocks: 0, n_consultations: 0, cells: [], seeds_served: [], first_seen: null,
      };
      byKey.set(key, e);
    }
    if (e.canonical.toLowerCase() !== c.canonical.toLowerCase() && !e.aliases.includes(c.canonical)) e.aliases.push(c.canonical);
    for (const a of [c.action]) if (a && a !== "?" && !e.actions.includes(a)) e.actions.push(a);
    e.direction_fit_votes[c.direction_fit] = (e.direction_fit_votes[c.direction_fit] || 0) + 1;
    if (c.specificity) e.specificity_votes[c.specificity] = (e.specificity_votes[c.specificity] || 0) + 1;
    if (c.state_caveats && !e.state_caveats.includes(c.state_caveats) && e.state_caveats.length < 3) e.state_caveats.push(c.state_caveats);
    if (c.contradiction_risk && !e.contradiction_risks.includes(c.contradiction_risk) && e.contradiction_risks.length < 3) e.contradiction_risks.push(c.contradiction_risk);
    for (const ev of c.evidence) if (!e.evidence.includes(ev) && e.evidence.length < 8) e.evidence.push(ev);
    if (c.mechanism_served && e.mechanism_served_examples.length < 3) e.mechanism_served_examples.push({ text: c.mechanism_served, label: c.label });
    e.n_blocks++;
    e._asks = e._asks || new Set();
    e._asks.add(c.ask_id);
    e.cells = [...new Set([...e.cells, c.cell_id])];
    const seedMatch = /C:(akagen|akapath):(.+)$/.exec(c.cell_id);
    if (seedMatch) {
      const entry = { origin: seedMatch[1], seed: seedMatch[2], cell_id: c.cell_id, family_id: seedFamily(seedMatch[1], seedMatch[2], families) };
      if (!e.seeds_served.some((s) => s.cell_id === entry.cell_id)) e.seeds_served.push(entry);
    }
  }
  const list = [...byKey.values()];
  for (const e of list) {
    const d = Object.entries(e.direction_fit_votes).sort((a, b) => b[1] - a[1])[0];
    e.direction_fit = d?.[0] ?? null;
    e.n_consultations = e._asks.size;
    delete e._asks;
    e.aliases.sort();
  }
  list.sort((a, b) => b.n_blocks - a.n_blocks || a.id.localeCompare(b.id));
  return list;
}
