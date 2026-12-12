// frontier.mjs — the coverage matrix (brief §3 rule 1) and its mechanics:
// cell-space construction from the ledger vocabularies, status derivation from
// the global ask log (§3 rules 2–3), and the planner v2 ranking (handoff §3½:
// hypothesis state first, coverage bands as tiebreakers). Deterministic;
// every rule cites the brief or the handoff; no judgment calls at runtime.
import fs from "node:fs";
import path from "node:path";
import { cellIdA, cellIdB, cellIdC, latestAsks, committedTranches, ENGINE, readJSON } from "./ledger.mjs";
import { loadFamilies } from "./families.mjs";

// §4.2 test-run priority order, verbatim from the brief.
export const TEST_PRIORITY = [
  "S-terror-ego-alien", "P-autonomic-surge", "S-pressure-buildup", "S-no-sleep-relief", "X-shared-core",
];
const mapRank = (m) => (m === "unmapped" ? 0 : m === "speculative" ? 1 : m == null ? 2 : 3);
const norm = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();

export function explanandaListText(explananda) {
  return explananda.explananda
    .map((e) => "- " + e.descriptor + (e.burden ? " [aggregate burden: " + e.burden + " users]" : ""))
    .join("\n");
}

export function buildCells({ explananda, insults, seeds, clusters }) {
  const askedIds = new Set(latestAsks().map((a) => a.cell_id));
  const seedExclusions = [];
  const cells = [];
  const base = () => ({ status: "unasked", asks: 0, agreement: [], conflicts: [], profiles: [], adjudicated: false, next_profile: null });
  for (const e of explananda.explananda) {
    if (e.source === "literature") continue; // U28: literature-sourced descriptors never expand into dissect cells
    for (const i of insults.insults)
      for (const s of insults.states)
        cells.push({
          ...base(), phase: "A", template: "dissect_v1_1.md", template_version: "dissect_v1_1",
          cell_id: cellIdA(e.id, i.id, s.id), explanandum_id: e.id, burden: e.burden,
          mapping: e.mapping, insult: i.id, state: s.id, origin: null,
          vars: { explanandum_id: e.id, explanandum_component: e.component, explanandum_descriptor: e.descriptor, insult: i.id, state: s.id },
        });
  }
  const dlist = explanandaListText(explananda);
  for (const i of insults.insults)
    for (const s of insults.states)
      cells.push({
        ...base(), phase: "B", template: "backtrace_v1_1.md", template_version: "backtrace_v1_1",
        cell_id: cellIdB(i.id, s.id), explanandum_id: null, burden: null, mapping: null,
        insult: i.id, state: s.id, origin: null,
        vars: { insult: i.label, state: s.label, insult_id: i.id, state_id: s.id, explananda_list: dlist },
      });
  for (const seed of clusters)
    cells.push({
      ...base(), phase: "C", template: "compound_v1.md", template_version: "compound_v1",
      cell_id: cellIdC("akagen", seed.slug), explanandum_id: null, burden: null, mapping: null,
      insult: null, state: null, origin: "akagen", seed,
      vars: {
        seed_origin: "akagen model-consensus cluster (" + (seed.meta?.source || "consensus.json") + ")",
        seed_name: seed.name, seed_one_line: seed.one_line,
        seed_targets: (seed.targets || []).join("; ") || "none named",
        seed_meta: seed.meta ? "tier " + seed.meta.tier + ", direction " + seed.meta.direction + " (" + seed.meta.n_runs + " runs)" : "n/a",
      },
    });
  for (const seed of seeds.seeds) {
    // §4.4 renders Phase C per MECHANISM FAMILY node (§1: "not per pathway
    // record"). Census entries whose slug/name denote interventions or
    // management protocols (tapers, deprescribing, audits, surveillance) are
    // category errors as compound seeds — the 2026-09-20 test run's two
    // akapath-seeded C cells came back as treatment strategy for exactly this
    // reason. Exclusions are recorded, never silent; already-asked cells keep
    // their ledger history.
    if (INTERVENTION_SEED_RE.test(String(seed.slug || "")) && !askedIds.has(cellIdC("akapath", seed.slug))) {
      seedExclusions.push({ seed: seed.slug, name: seed.name, reason: "intervention-shaped census entry — §4.4 seeds Phase C per mechanism family, not per pathway record" });
      continue;
    }
    cells.push({
      ...base(), phase: "C", template: "compound_v1.md", template_version: "compound_v1",
      cell_id: cellIdC("akapath", seed.slug), explanandum_id: null, burden: null, mapping: null,
      insult: null, state: null, origin: "akapath", seed,
      vars: {
        seed_origin: "akapath census (census generated_at " + (seeds.akapath_census_generated_at || "unknown") + ")",
        seed_name: seed.name, seed_one_line: seed.one_line || "(no one_line)",
        seed_targets: (seed.targets || []).join("; ") || "none named",
        seed_meta: seed.composite != null ? "discovery_value " + seed.discovery_value + ", composite " + seed.composite : "dangling slug (referenced but unrecorded)",
      },
    });
  }
  // §4.4(c): akapath's dangling slugs are a named Phase C seed source —
  // referenced-but-unrecorded mechanism nodes. The seed file carries them;
  // they become cells here (gap found while regenerating the frontier for the
  // night run — the first build silently dropped this source).
  // §4.4(c): akapath's dangling slugs are a named Phase C seed source —
  // referenced-but-unrecorded mechanism nodes (gap found by the previous
  // session while regenerating the frontier; restored after it was dropped
  // in a v2 refactor, caught by the C-cell count diff 2026-09-21).
  for (const slug of seeds.dangling_slugs || []) {
    if (INTERVENTION_SEED_RE.test(String(slug || ""))) {
      seedExclusions.push({ seed: slug, reason: "dangling slug matches the intervention lexicon" });
      continue;
    }
    cells.push({
      ...base(), phase: "C", template: "compound_v1.md", template_version: "compound_v1",
      cell_id: cellIdC("akapath", slug), explanandum_id: null, burden: null, mapping: null,
      insult: null, state: null, origin: "akapath",
      seed: { slug, name: slug, one_line: null, targets: [], discovery_value: null, composite: null },
      vars: {
        seed_origin: "akapath dangling slugs (referenced but unrecorded mechanism nodes)",
        seed_name: slug, seed_one_line: "(no record — this is the dangling reference itself)",
        seed_targets: "none named",
        seed_meta: "dangling slug (referenced but unrecorded)",
      },
    });
  }
  // ---- planner-v2 cell kinds (handoff §5.4/§5.5, D1, D5, D7) ----------------
  // R cells (residual pass, D1): one per explanandum, dissect_v2_residual with
  // an exclusion list = the funnel families already named for this descriptor
  // (top families whose observed cells overlap this explanandum's A cells,
  // from the persistent registry). A residual ask FORBIDS re-finding them; it
  // never asks for support (the inverse anchoring move).
  const funnelFor = funnelExplanandaMap(familiesDocOrNull());
  for (const e of explananda.explananda) {
    if (e.source === "literature") continue; // U28: literature text never enters dissect prompts
    cells.push({
      ...base(), phase: "R", template: "dissect_v2_residual.md", template_version: "dissect_v2_residual",
      cell_id: "R:" + e.id, explanandum_id: e.id, burden: e.burden, mapping: e.mapping,
      insult: "any", state: "any", origin: "residual",
      vars: {
        explanandum_id: e.id, explanandum_component: e.component, explanandum_descriptor: e.descriptor,
        exclusion_list: (funnelFor.get(e.id) || []).map((f) => f.name).join("; ") || "(none recorded yet)",
      },
    });
  }
  // L cells (Phase L recognition, D7): one per explananda row INCLUDING the two
  // literature-sourced ones; osler only; asks whether the literature recognizes
  // the descriptor under which names/features. Literature text is legitimate
  // here — the ask IS the literature query itself (D7 egress rule).
  for (const e of explananda.explananda) {
    cells.push({
      ...base(), phase: "L", template: "recognize_v1.md", template_version: "recognize_v1",
      cell_id: "L:" + e.id, explanandum_id: e.id, burden: e.burden ?? null, mapping: e.mapping,
      insult: null, state: null, origin: "phase-l", source: e.source || "owner",
      vars: {
        explanandum_id: e.id, explanandum_component: e.component, explanandum_descriptor: e.descriptor,
        explanandum_source: e.source || "owner",
      },
    });
  }
  // N cells (negative controls, D5): standing two-ask line item from
  // engine/ledger/controls.json — a non-akathisia descriptor and a scrambled
  // explanandum, rendered through the dissect template with everything else
  // constant. Measures the funnel base rate (§2 reading (b)).
  const controlsPath = path.join(ENGINE, "ledger", "controls.json");
  if (fs.existsSync(controlsPath)) {
    for (const c of readJSON(controlsPath).controls || []) {
      cells.push({
        ...base(), phase: "N", template: "dissect_v1_1.md", template_version: "dissect_v1_1",
        cell_id: "N:" + c.id, explanandum_id: c.id, burden: null, mapping: null,
        insult: "any", state: "any", origin: "control",
        vars: {
          explanandum_id: c.id, explanandum_component: c.component,
          explanandum_descriptor: c.descriptor, insult: "Insult class unspecified", state: "State unspecified",
        },
      });
    }
  }
  return { cells, seedExclusions };
}

function familiesDocOrNull() {
  try { return loadFamilies(); } catch { return null; }
}
// Per-explanandum funnel family lists for R cells: families whose observed
// cells overlap the explanandum's A cells, top 8 by consultations.
function funnelExplanandaMap(familiesDoc) {
  const map = new Map();
  if (!familiesDoc) return map;
  const cellExplanandum = (cellId) => { const m = /^A:([^@]+)@/.exec(cellId); return m ? m[1] : null; };
  for (const fam of familiesDoc.families || []) {
    const exs = new Set((fam.cells || []).map(cellExplanandum).filter(Boolean));
    for (const ex of exs) {
      if (!map.has(ex)) map.set(ex, []);
      map.get(ex).push({ name: fam.name, n: fam.n_consultations || 0 });
    }
  }
  for (const list of map.values()) list.sort((a, b) => b.n - a.n);
  for (const [k, list] of map) map.set(k, list.slice(0, 8));
  return map;
}

const ident = (c) => c.slug || norm(c.name || c.compound);

// Census entries denoting interventions / management protocols rather than
// mechanism families (see buildCells). Matched against the CURATED SLUG only —
// free-text names legitimately mention audit-like tooling while describing a
// mechanism (measured false positive 2026-09-20: "corticostriatal-terminal-
// gain-convergence-node", a real presynaptic-glutamate mechanism whose name
// ends with "...with a combination-audit layer").
// Lexicon hardened after the second review's eyeball (2026-09-20): 'taper'
// unanchored (catches liquid-compounded-microtapering), plus training / therapy
// / repletion / substitut / ledger (habit-reversal-competing-response-training;
// m1-m4-agonist-substitution-for-d2-antagonist; iron-repletion-ferritin-
// deficiency — whose mechanism twin iron-deficiency-striatal-dopaminergic-
// remodelling is kept; symptomatic-masking-overlay-ledger, a programme
// register). Judged and KEPT: amantadine-dual-arm-attribution (a genuine
// two-arm mechanism-confound question).
export const INTERVENTION_SEED_RE =
  /taper|deprescrib|dose[- ]reduc|cross[- ]taper|protocol|audit|surveillance|safety|sequencing|weaning|discontinu|training|therapy|repletion|substitut|ledger/i;

// ---- status derivation (§3 rules 2–3) from the global ask log ---------------
// familyByLabel (optional, from families.mjs): maps "label#claimIndex" →
// family_id. When supplied, per-cell agreement/conflicts key on FAMILY ids
// (handoff §5 step 1: agreement on family ids, not raw name variance);
// otherwise the legacy per-claim ident() applies. Ledger extraction.claims
// arrays are stored in claims-file order, so the index is the identity anchor.
export function applyLedger(cells, familyByLabel = null) {
  const byCell = new Map();
  for (const a of latestAsks()) {
    if (!byCell.has(a.cell_id)) byCell.set(a.cell_id, []);
    byCell.get(a.cell_id).push(a);
  }
  for (const cell of cells) {
    const recs = (byCell.get(cell.cell_id) || []).sort((a, b) => String(a.asked_at).localeCompare(String(b.asked_at)));
    cell.asks = recs.length;
    cell.profiles = [...new Set(recs.map((r) => r.profile))];
    cell.adjudicated = cell.profiles.length >= 2;
    const productive = recs.filter((r) => r.extraction && r.extraction.parse_ok && (r.extraction.claims || []).length > 0);
    const seen = new Map(); // mechanism identity -> {asks:Set, dirs:Set}
    for (const r of productive) r.extraction.claims.forEach((c, ci) => {
      const id = (familyByLabel && familyByLabel.get(r.ask_id + "#" + ci)) || (familyByLabel ? null : ident(c));
      const dir = c.direction || c.direction_fit || "?";
      if (!id) return;
      if (!seen.has(id)) seen.set(id, { asks: new Set(), dirs: new Set() });
      seen.get(id).asks.add(r.ask_id); seen.get(id).dirs.add(dir);
    });
    cell.agreement = [...seen.entries()].filter(([, v]) => v.asks.size >= 2).map(([k]) => k);
    cell.conflicts = [...seen.entries()].filter(([, v]) => v.dirs.size > 1).map(([k]) => k);
    const lastTwo = recs.slice(-2);
    const lastTwoUnproductive = recs.length >= 2 && !lastTwo.some((r) => productive.some((p) => p.ask_id === r.ask_id));
    if (recs.length === 0) cell.status = "unasked";
    else if (lastTwoUnproductive) cell.status = "quarantined";
    else if (cell.conflicts.length > 0) cell.status = "contested"; // both directions kept, never averaged (rule 5)
    else if (cell.agreement.length > 0 && recs.length >= 2) cell.status = "frozen";
    else if (productive.length > 0) cell.status = "extracted";
    else cell.status = "asked";
    // §3 rule 2: a re-ask needs a different profile; snow <-> sackett only.
    const flip = { snow: "sackett", sackett: "snow" };
    cell.next_profile = cell.profiles.length === 1 ? (flip[cell.profiles[0]] || null) : null;
  }
  return cells;
}

// Eligibility v2 (handoff §5.4 a–c, §3½; night policy §8; ≤3 asks/cell ever):
//   osler-mismatch (F3): a productive cell whose asks are ALL osler gets a snow
//     re-ask ranked FIRST — it doubles as the cell's depth consultation.
//   adjudication: contested cells re-ask on the flipped profile (snow↔sackett
//     only, §3 rule 3 / §8 sackett-on-contested-only).
//   first ask: unasked cells outside the deferred band.
//   depth (F2): extracted, productive, uncontested cells at any×any get a
//     same-profile second ask with the numbered consultation suffix (a new
//     question hash by the brief's own rule), ensemble depth N=2 before any
//     state expansion.
//   deferred band (§5.4b): unasked A cells with insult ≠ any AND state ≠ any
//     are reachable only by adjudication or explicit maintainer request.
export function eligible(cell, { forceDeferred = false } = {}) {
  if (cell.status === "frozen" || cell.status === "quarantined") return null;
  if (cell.asks >= 3) return null;
  const productive = cell.asks > 0 && cell.status !== "asked";
  const profiles = cell.profiles || [];
  const oslerOnly = profiles.length > 0 && profiles.every((p) => p === "osler");
  if (cell.conflicts.length > 0) {
    const flip = { snow: "sackett", sackett: "snow" };
    if (cell.adjudicated) return null;
    const p = flip[profiles[0]] || null;
    if (p) return { profile: p, kind: "adjudication", reason: "adjudication ask on different profile (§3 rule 3; §8 sackett-on-contested-only)" };
    return null;
  }
  if (oslerOnly && cell.asks === 1) return { profile: "snow", kind: "depth", consultation: 2, of: 2, reason: "profile mismatch (F3): osler-only cell is re-asked on snow; doubles as depth consultation 2 of 2" };
  if (cell.asks === 0) {
    if (bandOf(cell) === 9 && !forceDeferred) return null; // §5.4b deferred band
    if (cell.phase === "L") return { profile: "osler", kind: "first", reason: "Phase L recognition ask (D7): osler synthesis question, cheap, run first" };
    return { profile: "snow", kind: "first", reason: "first ask" };
  }
  if (productive && cell.phase === "A" && cell.insult === "any" && cell.state === "any" && cell.asks <= 2) {
    return { profile: profiles[profiles.length - 1], kind: "depth", consultation: cell.asks + 1, of: Math.max(2, cell.asks + 1), reason: "hypothesis depth (F2, §3½): second independent consultation before state expansion; new question hash via the consultation suffix" };
  }
  return null;
}

// ---- §3 rule 4 ranking -------------------------------------------------------
// band 0 unmapped A-cells -> band 1 dangling akagen families -> band 2 contested
// -> band 3 speculative/unknown/mapped A-cells -> band 4 B-cells -> band 5
// engaged akagen families -> band 6 census seeds -> band 7 dangling slugs.
// A family is "engaged" once any extracted claim names it (normalized
// name/compound/target/mechanism_served text overlap ≥ 8 chars both ways).
// Cached per process: plan.mjs applies the ledger before ranking, so one
// snapshot per invocation is correct.
let _covCache = null;
function coveredFn() {
  if (!_covCache) {
    const claimsText = latestAsks()
      .flatMap((a) => (a.extraction?.claims || []))
      .map((c) => norm([c.name, c.compound, c.target, c.mechanism_served].join(" ")))
      .filter(Boolean);
    _covCache = (family) => {
      const f = norm(family);
      return claimsText.some((t) => (t.includes(f) || f.includes(t)) && Math.min(f.length, t.length) >= 8);
    };
  }
  return _covCache;
}

// ---- planner-v2 band order (handoff §3½ + §5-ending r2 composition) --------
// band 0: Phase L recognition (osler, ≤20, run first — D7)
// band 1: osler-mismatch snow re-asks (F3; double as depth) — ranked first of
//         the snow asks because they are the highest-priority descriptors
// band 2: negative controls (D5, standing 2/night)
// band 3: residual asks (D1; §4.2 priority descriptors first)
// band 4: contested adjudication (uncapped; §3 rule 3)
// band 5: B any-state asks, one per unasked insult class before depth (§5.4d)
// band 6: depth — second asks on extracted any×any cells (§5.4a; the r2
//         "remainder as second asks on unmapped any × any cells")
// band 7: fresh unasked coverage (old §3 rule 4 bands as tiebreakers: unmapped
//         A → dangling akagen families → speculative/mapped A → B slices →
//         engaged → census → dangling slugs)
// band 9: deferred (§5.4b; never planned without force)
export function bandOf(cell) {
  if (cell.phase === "L") return 0;
  if (cell.phase === "N") return 2;
  if (cell.phase === "R") return 3;
  if (cell.phase === "A" || cell.phase === "B" || cell.phase === "C") {
    const productive = cell.asks > 0 && cell.status !== "asked";
    const oslerOnly = (cell.profiles || []).length > 0 && cell.profiles.every((p) => p === "osler");
    if (oslerOnly && cell.asks === 1 && !cell.conflicts.length) return 1;
    if (cell.status === "contested") return 4;
    if (cell.phase === "B" && cell.state === "any") return 5;
    if (productive && cell.phase === "A" && cell.insult === "any" && cell.state === "any") return 6;
    if (cell.phase === "A" && cell.asks === 0 && cell.insult !== "any" && cell.state !== "any") return 9; // deferred
    if (cell.phase === "A") return cell.mapping === "unmapped" ? 7 : 7;
    if (cell.phase === "B") return 7;
    if (cell.origin === "akagen") return 7;
    if (cell.origin === "akapath") return 7;
  }
  return 8;
}

export const BAND_ORDER = [0, 1, 2, 3, 4, 5, 6, 7, 8];
// Caps (U20 spirit, retargeted by §5-ending): the r2 composition IS the cap
// table at n=60 — L ≤ 20 (osler, counted outside the snow cap by plan.mjs),
// osler-mismatch ≤ n, controls ≤ 2, residual ≤ 5, B any-state ≤ 5, depth ≤ n,
// fresh coverage mopped up cap-free in band order.
export function bandCap(band, n) {
  if (band === 0) return 20;
  if (band === 1) return n;
  if (band === 2) return 2;
  if (band === 3) return 5;
  if (band === 4) return n;
  if (band === 5) return 5;
  if (band === 6) return n;
  if (band === 9) return 0;
  return n;
}

export function rankCells(cells) {
  const covered = coveredFn();
  const key = (c) => {
    // coverage-first tiebreak (U16) within fresh-coverage; hypothesis-state
    // keys for the depth bands (§3½). Unasked cells outrank re-asks only
    // inside band 7; depth/first bands are separate so the comparison never
    // crosses them.
    const st = c.asks === 0 ? 0 : 1;
    if (c.phase === "L") return [0, -(c.burden || 0), c.explanandum_id];
    if (c.phase === "N") return [0, c.cell_id];
    if (c.phase === "R") {
      const pr = TEST_PRIORITY.indexOf(c.explanandum_id);
      return [0, pr === -1 ? 9 : pr, -(c.burden || 0), c.cell_id];
    }
    if (c.phase === "A") {
      const pr = TEST_PRIORITY.indexOf(c.explanandum_id);
      const prio = pr === -1 ? 99 : pr;
      const depth = (c.insult === "any" ? 0 : 2) + (c.state === "any" ? 0 : 1); // any×any first per explanandum
      if (c.mapping === "unmapped") return [0, st, depth, prio, -(c.burden || 0), c.insult, c.state];
      return [3, st, mapRank(c.mapping), depth, prio, -(c.burden || 0), c.insult, c.state];
    }
    if (c.phase === "B") {
      // §5.4d: B any-state band ranks unasked insult CLASSES first; the fully
      // unspecified class ("any") goes last within the band.
      if (c.state === "any") {
        const cls = c.insult;
        const clsAsked = latestAsks().some((a) => a.cell_id.startsWith("B:" + cls + "@"));
        const entirelyUnasked = clsAsked ? 1 : 0;
        return [0, entirelyUnasked, cls === "any" ? 1 : 0, cls];
      }
      return [7, st, c.insult === "any" ? 1 : 0, c.insult, c.state];
    }
    if (c.origin === "akagen") return [covered(c.seed?.slug) ? 5 : 1, st, c.seed?.meta?.tier === "UNANIMOUS" ? 0 : 1, c.seed?.slug];
    if (c.origin === "akapath") {
      const dangling = c.seed && c.seed.discovery_value == null;
      return [dangling ? 7 : 6, st, -(c.seed?.discovery_value ?? 0), c.seed?.slug];
    }
    return [8, c.cell_id];
  };
  const contestedBand = (c) => (c.status === "contested" ? 2 : null);
  return [...cells].sort((a, b) => {
    const ka = key(a), kb = key(b);
    const ca = contestedBand(a), cb = contestedBand(b);
    if (ca !== cb) return (ca ?? 9) < (cb ?? 9) ? -1 : 1;
    for (let i = 0; i < Math.max(ka.length, kb.length); i++) {
      const x = ka[i] ?? 0, y = kb[i] ?? 0;
      if (x !== y) return x < y ? -1 : 1;
    }
    return a.cell_id < b.cell_id ? -1 : 1;
  });
}

export function whyNow(cell, profile, kind = null) {
  const s = cell.status;
  const p = profile ? ", profile " + profile : "";
  if (cell.phase === "L") {
    return `${cell.cell_id} (Phase L, ${cell.source || "owner"}-sourced descriptor${p}) — recognition map (D7): is this descriptor recognized in the akathisia literature, under which names/features? osler synthesis ask, cheap, run first; tells the residual pass where the literature is likely silent`;
  }
  if (cell.phase === "N") {
    return `${cell.cell_id} (negative control${p}) — base-rate control (D5): how often do the funnel families appear regardless of the question? Standing 2-ask line item per night`;
  }
  if (cell.phase === "R") {
    const pr = TEST_PRIORITY.indexOf(cell.explanandum_id);
    return `${cell.cell_id} (residual pass${p}) — exclusion-list dissection (D1): mechanisms OTHER than the funnel families already named for this descriptor${pr >= 0 ? " (§4.2 priority #" + (pr + 1) + ")" : ""}; the strongest anti-circling move available`;
  }
  if (kind === "depth" && cell.profiles?.every((x) => x === "osler")) {
    return `${cell.cell_id} (status ${s}${p}) — profile mismatch (F3): this cell's only ask ran on osler and can never be re-asked under the old rule; the snow re-ask doubles as depth consultation 2 of 2`;
  }
  if (cell.phase === "A") {
    const pr = TEST_PRIORITY.indexOf(cell.explanandum_id);
    const base = `${cell.cell_id} (status ${s}${p}) — ${pr >= 0 ? "§4.2 priority #" + (pr + 1) + "; " : ""}descriptor mapping: ${cell.mapping ?? "not stated"}${cell.burden ? ", aggregate burden " + cell.burden : ""}`;
    if (kind === "depth") return base + `; hypothesis depth (F2, §3½): families named here are single-consultation; second independent consultation before state expansion`;
    return base + "; fills a descriptor-family gap (§3 rule 4)";
  }
  if (cell.phase === "B") {
    if (cell.state === "any") return `${cell.cell_id} (status ${s}${p}) — backtrace any-state ask (§5.4d): one per unasked insult class before depth; the cross-insult chain table needs this class`;
    return `${cell.cell_id} (status ${s}${p}) — backtrace cell: insult → required downstream set of 15 normalized descriptors; time-course explananda in scope`;
  }
  if (cell.origin === "akagen") return `${cell.cell_id} (status ${s}${p}) — compound seed from own ${cell.seed?.meta?.tier} cluster; family not yet mapped by the compound registry (§3½ mapped flag)`;
  const dangling = cell.seed && cell.seed.discovery_value == null;
  return `${cell.cell_id} (status ${s}${p}) — ${dangling ? "akapath dangling slug: referenced but unrecorded node" : "akapath census seed, discovery_value " + cell.seed?.discovery_value}`;
}

// Hashes a new question must not collide with (§3 rule 2 + planning-time dedupe
// against every committed tranche, so a planned-but-unasked question is never
// silently re-planned).
export function knownHashes() {
  const hashes = new Set();
  for (const a of latestAsks()) if (a.question_sha256) hashes.add(a.question_sha256);
  for (const t of committedTranches()) for (const a of t.tranche.asks || []) if (a.question_sha256) hashes.add(a.question_sha256);
  return hashes;
}
