// families.mjs — the persistent family registry (handoff v2 §5 step 1, F1).
// Mechanism claims phrase the same family differently; this module pools all
// engine mechanism claims, aligns them with the stage-2.5 normalize/consolidate
// outputs (pipeline/normalize.mjs, pipeline/consolidate.mjs — reused, not
// rewritten), and derives one persistent registry: engine/ledger/families.json.
// The registry is the join key for hypothesis status (§3½), chains (§5.2) and
// compounds (§5.3). HYPOTHESIS WING: a family is a model-consensus construct,
// never evidence (AGENTS.md rules 1, 5).
import fs from "node:fs";
import path from "node:path";
import { ENGINE, LEDGER, RUNS, readJSON, writeJSON, latestAsks } from "./ledger.mjs";

export const FAMILIES_PATH = path.join(LEDGER, "families.json");
export const WORK = path.join(LEDGER, "families_work");
export const loadFamilies = () => readJSON(FAMILIES_PATH);
export const saveFamilies = (f) => writeJSON(FAMILIES_PATH, f);

const STOP = new Set("the a an of in and or to with via for on by through under over into from at as is are be that this it its their per than then when while midbrain".split(" "));
export const normText = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
export function tokenSet(s) {
  const out = new Set();
  for (const w of normText(s).split(" ")) {
    if (!w || STOP.has(w) || w.length <= 2) continue;
    out.add(w.length > 4 && w.endsWith("s") ? w.slice(0, -1) : w);
  }
  return out;
}
export function jaccard(a, b) {
  if (!a.size || !b.size) return 0;
  let inter = 0;
  for (const t of a) if (b.has(t)) inter++;
  return inter / (a.size + b.size - inter);
}
export const slugify = (name) => normText(name).replace(/[^a-z0-9]+/g, "-").replace(/-+/g, "-").replace(/^-|-$/g, "").slice(0, 72);

// aggregate.py's 10 burden descriptors + core, ported so family `explains`
// matches what the pilot-stage aggregator would have matched (same vocab).
export const DESCRIPTORS = [
  ["inner_restlessness", "inner restlessness/agitation"], ["sleep", "sleep disruption"],
  ["appetite_gi", "appetite/GI disturbances"], ["terror_panic", "terror/fear/panic"],
  ["muscle_tension_pain", "muscle tension/pain"], ["burning_electric", "burning/electric/vibration sensations"],
  ["pacing_motor", "pacing/motor movement"], ["suicidality", "suicidality"],
  ["depression_anhedonia", "depression/anhedonia"], ["cognitive", "cognitive impairment"],
];
export function matchExplains(text) {
  const t = normText(text).replace(/[_/]/g, " ");
  const hits = [];
  for (const [id, label] of DESCRIPTORS) {
    const words = normText(label).split(" ").filter((w) => w.length > 3);
    if (words.some((w) => t.includes(w))) hits.push(id);
  }
  if (/core/.test(t) || (/akathisia/.test(t) && normText(text).length < 40)) hits.push("core");
  return hits;
}

// ---- claim pool: every engine mechanism claim, with provenance -------------
// Enumerates the run-root claims/ files of the given run dirs (exactly the
// order normalize.mjs enumerated, so normalized.json assignments align), joins
// ask → cell/profile from the global ledger, and skips C-phase compound files
// (they carry no direction and live in cell dirs; step 4 pools those
// separately). Deterministic; no model call here.
export function poolMechanismClaims(runDirs) {
  const byAsk = new Map(latestAsks().map((r) => [r.ask_id, r]));
  const pool = [];
  for (const runDir of runDirs) {
    const abs = path.isAbsolute(runDir) ? runDir : path.join(ENGINE, runDir.replace(/^engine[\\/]/, ""));
    const dir = path.join(abs, "claims");
    if (!fs.existsSync(dir)) throw new Error("no claims dir: " + dir);
    let gord = 0;
    for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".json")).sort()) {
      const doc = readJSON(path.join(dir, f));
      if (doc.schema === "compound") continue;
      const label = doc.label;
      const askId = label.replace(/_(gemini2?|deepseek)$/, "");
      const ask = byAsk.get(askId);
      if (!ask) throw new Error("claim label not in ledger: " + label);
      (doc.claims || []).forEach((c, ci) => {
        pool.push({
          label, ask_id: askId, cell_id: ask.cell_id, phase: ask.phase, profile: ask.profile,
          run: path.basename(abs), gord: gord++, ci,
          name: c.name || "", target: c.target || "", system: c.system || "other",
          direction: c.direction || "?", explains: c.explains || [], why: c.why_verbatim || "",
          chain: c.chain || null, state: c.state || null, components: c.components || [],
          key_evidence: c.key_evidence || [], test: c.test || null,
        });
      });
    }
  }
  return pool;
}

// Align pool claims with a run's normalized.json (assignment index = the
// 1-based global variant order normalize.mjs enumerated) and fold the pooled
// consolidate merges in. Returns {claims, canonicalOf(label,gord)}.
export function canonicalize(pool, runDirs) {
  const canon = new Map(); // "run|gord" -> canonical name
  for (const runDir of runDirs) {
    const abs = path.isAbsolute(runDir) ? runDir : path.join(ENGINE, runDir.replace(/^engine[\\/]/, ""));
    let doc = null;
    // a run still in flight has no normalized.json yet (stage 2.5 runs after
    // the night) — its claims keep raw names until the registry maintenance
    // pass; never hard-fail the consumers over it.
    try { doc = readJSON(path.join(abs, "normalized.json")); } catch { continue; }
    for (const a of doc.assignments || []) {
      // normalize.mjs writes assignments[i].i as the 0-BASED variant index
      // (verified 2026-09-21: assignments[0].variant_name == variant 0's name).
      // aggregate.py's `amap.get(gord + 1)` was the off-by-one (U34).
      if (a.canonical) canon.set(`${path.basename(abs)}|${a.i}`, String(a.canonical).trim());
    }
  }
  const merged = {}; // canonical name -> survivor (transitive)
  let doc = null;
  try { doc = readJSON(path.join(WORK, "consolidated.json")); } catch { /* merges optional until the pass runs */ }
  const names = new Set([...canon.values()]);
  const edges = new Map();
  for (const m of (doc?.merges || [])) {
    if (names.has(m.id) && names.has(m.merge_into) && m.id !== m.merge_into) edges.set(m.id, m.merge_into);
  }
  for (const c of pool) {
    const k = `${c.run}|${c.gord}`;
    let n = canon.get(k) || c.name;
    let hops = 0;
    while (edges.has(n) && hops++ < 5) n = edges.get(n);
    c.canonical = n || c.name;
  }
  return { canon, edges };
}

// ---- deterministic registry build (§5.1 seed) ------------------------------
// Family identity = the consolidated canonical name (first-seen spelling wins);
// aliases accumulate every canonical phrasing observed. Deterministic given
// normalize/consolidate outputs (temperature 0); no judgment calls at runtime.
export function buildRegistry(pool, byAsk = null) {
  const byKey = new Map();
  for (const c of pool) {
    const key = slugify(c.canonical);
    if (!key) continue;
    let fam = byKey.get(key);
    if (!fam) {
      fam = {
        id: "fam_" + key, name: c.canonical, aliases: [], system: c.system,
        targets: [], direction_votes: {}, direction: null, direction_conflict: false,
        first_seen: null, last_seen: null, n_consultations: 0, cells: [], runs: [],
        labels: [], explains: [], states: [],
      };
      byKey.set(key, fam);
    }
    if (fam.name.toLowerCase() !== c.canonical.toLowerCase() && !fam.aliases.includes(c.canonical)) fam.aliases.push(c.canonical);
    if (!fam.targets.includes(c.target) && c.target) fam.targets.push(c.target);
    fam.direction_votes[c.direction] = (fam.direction_votes[c.direction] || 0) + 1;
    fam.labels.push(c.label);
    for (const e of c.explains || []) for (const d of matchExplains(e)) if (!fam.explains.includes(d)) fam.explains.push(d);
    if (c.state && !fam.states.includes(c.state)) fam.states.push(c.state);
    const askedAt = byAsk?.get(c.ask_id)?.asked_at || null;
    if (askedAt && (!fam.first_seen || askedAt < fam.first_seen)) fam.first_seen = askedAt;
    if (askedAt && (!fam.last_seen || askedAt > fam.last_seen)) fam.last_seen = askedAt;
    fam.n_consultations = new Set(fam.labels.map((l) => l.replace(/_(gemini2?|deepseek)$/, ""))).size;
    fam.cells = [...new Set([...fam.cells, c.cell_id])];
    if (!fam.runs.includes(c.run)) fam.runs.push(c.run);
  }
  const fams = [...byKey.values()];
  for (const f of fams) {
    const entries = Object.entries(f.direction_votes).sort((a, b) => b[1] - a[1]);
    f.direction = entries[0]?.[0] ?? null;
    f.direction_conflict = entries.length > 1 && entries[1][1] >= Math.max(1, Math.floor(entries[0][1] / 2));
    f.aliases.sort();
  }
  fams.sort((a, b) => b.n_consultations - a.n_consultations || b.labels.length - a.labels.length || a.id.localeCompare(b.id));
  const famByClaim = new Map(); // "ask_id#ci" -> family id (applyLedger looks up r.ask_id + "#" + ci — NOT the label; label/ask_id divergence silently no-opped per-cell agreement until 2026-09-21)
  for (const c of pool) {
    const key = slugify(c.canonical);
    const fam = key && byKey.get(key);
    if (fam) famByClaim.set(c.ask_id + "#" + c.ci, fam.id);
  }
  return { fams, famByClaim };
}

export function registryDoc(fams, runDirs, extra = {}) {
  return {
    version: "families/1.0", lane: "HYPOTHESIS WING — model-consensus mechanism families; agreement is model consistency only, never evidence (AGENTS.md rules 1, 5).",
    generated_at_utc: new Date().toISOString(), source_runs: runDirs, source_normalizer: "pipeline/normalize.mjs + pipeline/consolidate.mjs (stage 2.5, reused)",
    family_count: fams.length, claim_count: fams.reduce((n, f) => n + f.labels.length, 0), ...extra,
    families: fams,
  };
}
