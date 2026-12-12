// hypotheses.mjs — the hypothesis ledger (handoff §3½): families.json promoted
// to primary state. Every family carries a status derived, like applyLedger,
// from events — pure code, no model (the Lab's Pass F instantiated in akagen).
// Statuses: proposed | replicated | contested, plus additive flags
// residual-tested / discriminated / grounded / chained / mapped and the
// frozen/stale horizon. HYPOTHESIS WING: statuses measure MODEL-CONSISTENCY
// lifecycle only, never biological validity (AGENTS.md rules 1, 5).
import fs from "node:fs";
import path from "node:path";
import { ENGINE, LEDGER, readJSON } from "./ledger.mjs";

export const HYPOTHESES_PATH = path.join(LEDGER, "hypotheses.json");
export const loadHypotheses = () => readJSON(HYPOTHESES_PATH);

const existsJSON = (p) => { try { return readJSON(p); } catch { return null; } };

// Which runs count as "recent" for the stale horizon (N=2 runs back). A family
// whose last transition predates the Nth-most-recent run it could appear in is
// stale; `frozen` is its N-night-quiet sibling (same rule, kept as a distinct
// label so the planner can treat deliberately-frozen families differently).
// run identities are BASENAMES everywhere (registry runs[] uses them).
function staleness(currentRuns) {
  const all = [...new Set(currentRuns.map((r) => String(r).replace(/^.*[\\/]/, "")))].sort();
  const horizon = all.slice(-2); // last two runs are never stale territory
  return (fam) => {
    const runs = (fam.runs || []).map((r) => String(r).replace(/^.*[\\/]/, ""));
    return runs.some((r) => horizon.includes(r)) ? null : "stale: last transition in " + runs.join(",");
  };
}

export function deriveHypotheses({ familiesDoc, chainsDoc = null, compoundsDoc = null, groundedDoc = null, residualDoc = null, discriminatorDoc = null }) {
  const nowRuns = familiesDoc.source_runs || [];
  const chainByFamily = new Map(); // family id -> [chain ids]
  if (chainsDoc) for (const ch of chainsDoc.chains || []) for (const fid of ch.family_ids || []) {
    if (!chainByFamily.has(fid)) chainByFamily.set(fid, []);
    chainByFamily.get(fid).push(ch.chain_id);
  }
  const compoundByFamily = new Map(); // family id -> [canonical ligand classes]
  if (compoundsDoc) for (const c of compoundsDoc.compounds || []) for (const s of c.seeds_served || []) {
    if (!s.family_id) continue;
    if (!compoundByFamily.has(s.family_id)) compoundByFamily.set(s.family_id, []);
    if (!compoundByFamily.get(s.family_id).includes(c.canonical)) compoundByFamily.get(s.family_id).push(c.canonical);
  }
  const groundedByFamily = new Map(Object.entries(groundedDoc?.families || {}));
  const residualByFamily = new Map(Object.entries(residualDoc?.families || {}));
  const discrimByFamily = new Map(Object.entries(discriminatorDoc?.families || {}));
  const isStale = staleness(nowRuns);

  const out = [];
  for (const fam of familiesDoc.families || []) {
    const n = fam.n_consultations || 0;
    let status = "proposed";
    if (fam.direction_conflict && n >= 2) status = "contested";
    else if (n >= 2) status = "replicated";
    const flags = {
      // residual-tested: the family was named in a residual (dissect_v2_residual)
      // cell — derivable straight from the registry's cell list once the R cells
      // are pooled (their claims join families like any other cell's).
      residual_tested: (fam.cells || []).some((c) => c.startsWith("R:")) || residualByFamily.has(fam.id),
      discriminated: discrimByFamily.has(fam.id),
      grounded: Boolean(groundedByFamily.get(fam.id)?.resolved_any),
      chained: (chainByFamily.get(fam.id) || []).length > 0,
      mapped: (compoundByFamily.get(fam.id) || []).length > 0,
    };
    const stale = isStale(fam);
    const h = {
      id: fam.id, name: fam.name, aliases: fam.aliases, system: fam.system,
      status, flags, stale: stale || null, frozen: null, // frozen is set deliberately, never derived (owner/handoff semantics)
      n_consultations: n, n_claims: fam.labels.length, cells: fam.cells,
      descriptors_explained: fam.explains, direction: fam.direction,
      direction_votes: fam.direction_votes, direction_conflict: fam.direction_conflict,
      contested_evidence: fam.direction_conflict ? Object.entries(fam.direction_votes).map(([d, c]) => d + ":" + c).join(" ") : null,
      chains: chainByFamily.get(fam.id) || [], compounds: compoundByFamily.get(fam.id) || [],
      grounded_detail: groundedByFamily.get(fam.id) || null,
      last_transition_runs: fam.runs, first_seen: fam.first_seen, last_seen: fam.last_seen,
    };
    if (status === "contested") h.contested_evidence = Object.entries(fam.direction_votes)
      .sort((a, b) => b[1] - a[1]).map(([d, c]) => `${d}×${c}`).join(", ");
    out.push(h);
  }
  const counts = out.reduce((m, h) => ((m[h.status] = (m[h.status] || 0) + 1), m), {});
  const flagCounts = Object.keys(out[0]?.flags || {}).reduce((m, k) => ((m[k] = out.filter((h) => h.flags[k]).length), m), {});
  return {
    version: "hypotheses/1.0",
    lane: "HYPOTHESIS WING — hypothesis lifecycle statuses are model-consistency bookkeeping, not evidence and not treatment guidance (AGENTS.md rules 1, 5).",
    generated_at_utc: new Date().toISOString(), source_families_version: familiesDoc.version,
    status_rules: {
      proposed: "named in 1 consultation", replicated: "named in ≥2 independent consultations",
      contested: "direction disagreement across consultations", residual_tested: "a residual (dissect_v2_residual) ask exists for a descriptor this family explains",
      discriminated: "a discriminating observation ask exists against a rival", grounded: "KEY EVIDENCE strings resolved to real papers (citation pass, pending)",
      chained: "≥1 parsed chain links an insult class to it", mapped: "≥1 compound-registry entry serves it",
      stale: "no transition inside the two most recent runs",
    },
    summary: { hypotheses: out.length, statuses: counts, flags: flagCounts },
    hypotheses: out,
  };
}

export function saveHypotheses(doc) {
  const tmp = HYPOTHESES_PATH + "." + process.pid + ".tmp";
  fs.writeFileSync(tmp, JSON.stringify(doc, null, 1) + "\n");
  fs.renameSync(tmp, HYPOTHESES_PATH);
}
