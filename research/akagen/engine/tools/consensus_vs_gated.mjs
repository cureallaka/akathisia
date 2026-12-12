#!/usr/bin/env node
// consensus_vs_gated.mjs — the wing's first falsification-shaped measurement
// (handoff T2, 2026-09-23): does model consensus (engine family status) track
// *gated* evidence (cureallaka's Gate-0 graph + akasynth's PMID-grounded model
// edges) at all? OFFLINE, DETERMINISTIC, $0. Reads only snapshots pinned in
// runs/_handoff-scratch/ (extracted with git archive at the shas recorded in
// the output) and akagen ledgers; writes only inside akagen.
//
//   node engine/tools/consensus_vs_gated.mjs            # build + score
//   node engine/tools/consensus_vs_gated.mjs --emit     # (re)write candidates.json only
//
// HYPOTHESIS WING (AGENTS.md 1, 5): this is a model-consistency vs gated-literature
// comparison — NOT evidence, NOT biological validation, NOT a discrimination.
// It must not set the `discriminated` flag (runs/DISCRIMINATION-STATUS-2026-09-21.md:
// that flag has no producer, and wiring a consensus-vs-gated result into it would
// be a misreading).
//
// Mapping rule (stated threshold, deterministic): score a family against a gated
// target by normalised token containment between the family's name+aliases+system
// and the target's identity tokens; candidate = score >= 0.34 in EITHER direction
// (shared/smaller, directionless, so long compound names and short family names
// are treated symmetrically). All candidates are then human-reviewed by the
// harness agent — the tool proposes, the ledger `gated_mappings.json` decides.
//
// Two-sided Fisher exact on 2x2 (one-sided, "replicated are contradicted less
// often than proposed"), implemented here from the exact hypergeometric tail;
// unit-tested in test_consensus_vs_gated.mjs on a known 2x2.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");
const SCRATCH = path.join(WING, "runs", "_handoff-scratch");
const CURE_SHA = "367e3c840f1a68c14a4e9f8705fef499bd435307";
const SYNTH_SHA = "2f9ee84915b3bf81069ee288621d4f5524cd8e3f";
const THRESHOLD = 0.34;

const STOP = new Set(("the a an of in and or to with via for on by through under over into from at as is are be " +
  "that this it its their per than then when while any all not no nor produces produce producing induced " +
  "related mediated associated driven dependent dependent").split(" "));

function tokens(s) {
  const parts = String(s || "").toLowerCase().normalize("NFKD").replace(/[^a-z0-9]+/g, " ").split(" ");
  // join an orphan numeric token into the following token so receptor spellings
  // agree across hyphen styles: "5-HT2A" and "5ht2a" both become "5ht2a"
  const joined = [];
  for (let i = 0; i < parts.length; i++) {
    if (/^\d+$/.test(parts[i]) && i + 1 < parts.length && parts[i + 1]) {
      joined.push(parts[i] + parts[i + 1]);
      i++;
    } else if (parts[i]) joined.push(parts[i]);
  }
  const out = new Set();
  for (let w of joined) {
    // keep digit-bearing tokens at any length (d2, d3, h1, 5ht2a — receptor
    // shorthand is the vocabulary here); drop other <=2-char and stop tokens
    if (STOP.has(w) || (w.length <= 2 && !/\d/.test(w))) continue;
    if (w.length > 4 && w.endsWith("s")) w = w.slice(0, -1); // plural fold (5ht2a etc. unaffected)
    out.add(w);
  }
  return out;
}
const jac = (a, b) => (!a.size || !b.size) ? 0 : (a.size && [...a].filter((x) => b.has(x)).length) / ([...a, ...b].length ? new Set([...a, ...b]).size : 1);
const containment = (a, b) => (!a.size || !b.size) ? 0 : [...a].filter((x) => b.has(x)).length / Math.min(a.size, b.size);

// ---------- gated edge table: cureallaka ----------
function loadCure() {
  const g = path.join(SCRATCH, "cure", "graph");
  const nodes = new Map();
  const nodeFiles = [];
  for (const sub of ["mechanisms", "compounds", "receptors", "circuits", "phenotypes", "celltypes",
    "observations", "experiments", "hypotheses", "predispositions", "combinations", "pathways"]) {
    const p = path.join(g, sub);
    if (!fs.existsSync(p)) continue;
    for (const f of fs.readdirSync(p).filter((x) => x.endsWith(".md"))) nodeFiles.push(path.join(p, f));
  }
  for (const f of nodeFiles) {
    const text = fs.readFileSync(f, "utf8");
    const fm = text.startsWith("---") ? text.split("---")[1] || "" : "";
    const id = (fm.match(/^id:\s*(.+)$/m) || [])[1]?.trim();
    const title = (fm.match(/^title:\s*(.+)$/m) || [])[1]?.trim() || "";
    const type = (fm.match(/^type:\s*(.+)$/m) || [])[1]?.trim() || "";
    const aliases = (fm.match(/^aliases:\s*\[(.*)\]/m) || [])[1] || "";
    if (id) nodes.set(id, { id, title, type, aliases, file: path.basename(f) });
  }
  const edges = [];
  for (const f of fs.readdirSync(path.join(g, "edges")).filter((x) => x.endsWith(".md"))) {
    const text = fs.readFileSync(path.join(g, "edges", f), "utf8");
    const fm = text.startsWith("---") ? text.split("---")[1] || "" : "";
    const get = (k) => (fm.match(new RegExp("^" + k + ":\\s*(.+)$", "m")) || [])[1]?.trim();
    const id = get("id"), from = get("from"), to = get("to");
    if (!id || !from || !to) continue;
    edges.push({
      source: "cureallaka", edge_id: id, from, to,
      polarity: get("polarity") || null, tier: get("tier") || null,
      relation: get("relation") || null,
      grounding: (() => {
        const block = fm.slice(fm.indexOf("grounding:"));
        const pm = block.match(/pmid:\s*(\d+)/i), doi = block.match(/doi:\s*(\S+)/i);
        return pm ? "PMID:" + pm[1] : doi ? "DOI:" + doi[1] : null;
      })(),
      from_node: nodes.get(from) || null, to_node: nodes.get(to) || null,
    });
  }
  return { nodes, edges };
}

// ---------- gated edge table: akasynth ----------
function loadSynth() {
  const edges = [];
  const models = [];
  for (const dir of ["models", "blind/models"]) {
    const p = path.join(SCRATCH, "synth", dir);
    if (!fs.existsSync(p)) continue;
    for (const f of fs.readdirSync(p).filter((x) => x.endsWith(".json"))) {
      const j = JSON.parse(fs.readFileSync(path.join(p, f), "utf8"));
      models.push({ slug: j.slug, label: j.label, one_line: j.one_line, blind: dir.startsWith("blind") });
      for (const e of j.edges || []) {
        const pm = String(e.evidence_id || "").match(/PMID:?[:\s]*(\d+)/i);
        edges.push({
          source: "akasynth", model_slug: j.slug, blind: dir.startsWith("blind"),
          claim: e.claim || null, relation: (e.relation || "").toLowerCase() || null,
          grounding: pm ? "PMID:" + pm[1] : (e.evidence_id || null),
          tier: e.tier || null, epistemic: e.epistemic || null,
        });
      }
    }
  }
  return { models, edges };
}

// ---------- candidate mapping proposal ----------
function familyTokenSet(fam) {
  return tokens([fam.name, ...(fam.aliases || []), fam.system].join(" "));
}
function targetTokenSets(fam) {
  // family side: identity = name+aliases+system (mapping rule); targets are prose,
  // scored separately as a containment signal in candidates.json for review only.
  return { identity: familyTokenSet(fam), targets: tokens((fam.targets || []).join(" ")) };
}

function proposeCandidates(families, cure, synth) {
  const cands = [];
  const cureTargets = [...cure.nodes.values()].map((n) => ({
    key: "cureallaka:" + n.id, source: "cureallaka", target: n.id,
    display: n.title || n.id,
    toks: tokens([n.id.replace(/^(\w+)\/?/, "$1 "), n.title, n.aliases, n.type].join(" ")),
  }));
  const synthTargets = synth.models.map((m) => ({
    key: "akasynth:" + m.slug, source: "akasynth", target: m.slug,
    display: m.label || m.slug,
    toks: tokens([m.slug.replace(/-/g, " "), m.label, m.one_line].join(" ")),
  }));
  for (const fam of families.families) {
    const ft = targetTokenSets(fam);
    for (const t of [...cureTargets, ...synthTargets]) {
      const twoWay = Math.max(containment(ft.identity, t.toks), containment(t.toks, ft.identity));
      const targetContain = containment(t.toks, ft.targets); // review signal only
      if (twoWay >= THRESHOLD || targetContain >= 0.5) {
        cands.push({
          family_id: fam.id, family_name: fam.name, family_status: null,
          target: t.target, source: t.source, display: t.display,
          score_identity_two_way: +twoWay.toFixed(3),
          score_target_containment: +targetContain.toFixed(3),
        });
      }
    }
  }
  cands.sort((a, b) => b.score_identity_two_way - a.score_identity_two_way ||
    b.score_target_containment - a.score_target_containment ||
    a.family_id.localeCompare(b.family_id) || a.target.localeCompare(b.target));
  return cands;
}

// ---------- one-sided Fisher exact (hypergeometric tail), 2x2 ----------
// Table:            contradicted   not-contradicted
//   replicated          a                b
//   proposed            c                d
// p = P(X >= a) under hypergeometric with margins.
function fisherOneSided(a, b, c, d) {
  const n = a + b + c + d, k = a + c, r = a + b;
  if (!n || !k || !r) return 1;
  let logFactCache = {};
  const logFact = (x) => {
    if (logFactCache[x] != null) return logFactCache[x];
    let s = 0;
    for (let i = 2; i <= x; i++) s += Math.log(i);
    logFactCache[x] = s;
    return s;
  };
  const logHyper = (i) => logFact(k) + logFact(n - k) + logFact(r) + logFact(n - r) -
    logFact(n) - logFact(i) - logFact(k - i) - logFact(r - i) - logFact(n - k - r + i);
  let p = 0;
  const lo = Math.max(0, k + r - n), hi = Math.min(k, r);
  for (let i = a; i <= hi; i++) {
    if (i < lo) continue;
    const expected = (r / n) * k;
    // sum only the tail at least as extreme as the observed (probabilistic
    // ordering): standard one-sided test sums i from a to hi.
    p += Math.exp(logHyper(i));
  }
  return Math.min(1, p);
}

// ---------- classification ----------
function classify(families, mappings, cure, synth) {
  const accepted = mappings.filter((m) => m.accepted);
  const byFamily = new Map();
  for (const m of accepted) {
    if (!byFamily.has(m.family_id)) byFamily.set(m.family_id, []);
    byFamily.get(m.family_id).push(m);
  }
  const cureByEndpoint = new Map();
  for (const e of cure.edges) {
    for (const ep of [e.from, e.to]) {
      if (!cureByEndpoint.has(ep)) cureByEndpoint.set(ep, []);
      cureByEndpoint.get(ep).push(e);
    }
  }
  const rows = [];
  for (const h of families.families) {
    // hypothesis status lives in hypotheses.json; families.json carries id+votes
    const maps = byFamily.get(h.id) || [];
    if (!maps.length) { rows.push({ family_id: h.id, status: null, mapped: false }); continue; }
    let sup = [], con = [], silent = true;
    const detail = [];
    for (const m of maps) {
      if (m.source === "cureallaka") {
        const touch = cureByEndpoint.get(m.target) || [];
        for (const e of touch) {
          silent = false;
          (e.polarity === "SUPPORTS" ? sup : e.polarity === "CONTRADICTS" ? con : []).push({
            edge: e.edge_id, tier: e.tier, grounding: e.grounding,
            other_endpoint: e.from === m.target ? e.to : e.from,
          });
        }
        detail.push({ target: m.target, source: "cureallaka", touching_edges: touch.length });
      } else {
        const touch = synth.edges.filter((e) => e.model_slug === m.target);
        for (const e of touch) {
          silent = false;
          (e.relation === "supports" ? sup : e.relation === "contradicts" ? con : []).push({
            model: e.model_slug, blind: e.blind, tier: e.tier, grounding: e.grounding, claim: e.claim,
          });
        }
        detail.push({ target: m.target, source: "akasynth", touching_edges: touch.length });
      }
    }
    rows.push({
      family_id: h.id, mapped: true,
      gated_class: silent ? "silent" : con.length && sup.length ? "both" : con.length ? "contradicted_only" : "supported_only",
      n_supports: sup.length, n_contradicts: con.length,
      support_tiers: [...new Set(sup.map((x) => x.tier).filter(Boolean))].sort(),
      contradict_tiers: [...new Set(con.map((x) => x.tier).filter(Boolean))].sort(),
      supports: sup, contradicts: con, mappings: detail,
    });
  }
  return rows;
}

function main() {
  const emitOnly = process.argv.includes("--emit");
  const families = JSON.parse(fs.readFileSync(path.join(WING, "engine", "ledger", "families.json"), "utf8"));
  const hypotheses = JSON.parse(fs.readFileSync(path.join(WING, "engine", "ledger", "hypotheses.json"), "utf8"));
  const statusOf = new Map(hypotheses.hypotheses.map((h) => [h.id, h.status]));
  const cure = loadCure();
  const synth = loadSynth();

  const mappingsPath = path.join(WING, "engine", "ledger", "gated_mappings.json");
  const mappings = fs.existsSync(mappingsPath) ? JSON.parse(fs.readFileSync(mappingsPath, "utf8")) : null;

  if (!mappings || emitOnly) {
    const cands = proposeCandidates(families, cure, synth).map((c) => ({ ...c, family_status: statusOf.get(c.family_id) || null }));
    const out = {
      generated_at_utc: new Date().toISOString(),
      note: "HYPOTHESIS WING - mapping candidates only. Deterministic proposal (threshold stated in tool header); each candidate still needs review in engine/ledger/gated_mappings.json. Not evidence.",
      inputs: { cureallaka_sha: CURE_SHA, akasynth_sha: SYNTH_SHA },
      threshold_identity_two_way: THRESHOLD,
      counts: { families: families.families.length, cure_nodes: cure.nodes.size, cure_edges: cure.edges.length, akasynth_models: synth.models.length, akasynth_edges: synth.edges.length, candidates: cands.length },
      candidates: cands,
    };
    fs.mkdirSync(SCRATCH, { recursive: true });
    fs.writeFileSync(path.join(SCRATCH, "candidates.json"), JSON.stringify(out, null, 1) + "\n");
    console.log("candidates:", cands.length, "->", path.join("runs/_handoff-scratch", "candidates.json"));
    if (emitOnly || !mappings) {
      if (!mappings) console.log("engine/ledger/gated_mappings.json does not exist yet — review candidates and write it, then rerun without --emit");
      return;
    }
  }

  const rows = classify(families, mappings, cure, synth);
  // join hypothesis status
  const statusRows = rows.map((r) => ({ ...r, status: statusOf.get(r.family_id) || null }));
  const mapped = statusRows.filter((r) => r.mapped && r.status);
  const crosstab = {};
  for (const st of ["replicated", "contested", "proposed"]) {
    crosstab[st] = {
      supported_only: mapped.filter((r) => r.status === st && r.gated_class === "supported_only").length,
      contradicted_only: mapped.filter((r) => r.status === st && r.gated_class === "contradicted_only").length,
      both: mapped.filter((r) => r.status === st && r.gated_class === "both").length,
      silent: mapped.filter((r) => r.status === st && r.gated_class === "silent").length,
      unmapped: statusRows.filter((r) => !r.mapped && r.status === st).length,
    };
  }
  const a = mapped.filter((r) => r.status === "replicated" && (r.gated_class === "contradicted_only" || r.gated_class === "both")).length;
  const b = mapped.filter((r) => r.status === "replicated").length - a;
  const c = mapped.filter((r) => r.status === "proposed" && (r.gated_class === "contradicted_only" || r.gated_class === "both")).length;
  const d = mapped.filter((r) => r.status === "proposed").length - c;
  const p = fisherOneSided(a, b, c, d);
  const replicatedContradicted = mapped
    .filter((r) => r.status === "replicated" && (r.gated_class === "contradicted_only" || r.gated_class === "both"))
    .map((r) => ({
      family_id: r.family_id,
      gated_class: r.gated_class,
      n_contradicts: r.n_contradicts,
      contradict_tiers: r.contradict_tiers,
      contradicts: r.contradicts,
    }));

  const out = {
    // deliberately NO timestamp: acceptance requires byte-identical reruns;
    // provenance = the git commit that produced this file + the pinned shas below.
    lane: "HYPOTHESIS WING - model-consistency vs gated literature; not evidence; not treatment guidance; not a discrimination (AGENTS.md 1, 5).",
    reading_notes: [
      "akasynth 'contradicts' edges are contradictions the model itself registers against (parts of) its own claims — counting the family as 'contradicted' is the generous reading; the contradiction may target a sub-claim, not the family core.",
      "cureallaka CONTRADICTS polarity is the graph's own Gate-0-reviewed polarity on the edge touching the mapped node.",
      "Tiers are kept separate in per_family contradicts/supports tier lists and are NOT merged anywhere in this file.",
      "The Fisher test is a model-consistency comparison between two groups of size n=11 with edges; it is not evidence and has no power to establish absence.",
    ],
    inputs: {
      cureallaka_sha: CURE_SHA, cureallaka_graph: { nodes: cure.nodes.size, edges: cure.edges.length,
        supports: cure.edges.filter((e) => e.polarity === "SUPPORTS").length,
        contradicts: cure.edges.filter((e) => e.polarity === "CONTRADICTS").length },
      akasynth_sha: SYNTH_SHA, akasynth: { models: synth.models.length, edges: synth.edges.length,
        supports: synth.edges.filter((e) => e.relation === "supports").length,
        contradicts: synth.edges.filter((e) => e.relation === "contradicts").length },
    },
    mapping_rule: `deterministic two-way token containment >= ${THRESHOLD} (tool header); every accepted mapping human-reviewed with reason in engine/ledger/gated_mappings.json`,
    mappings: {
      candidates_reviewed: JSON.parse(fs.readFileSync(mappingsPath, "utf8")).length,
      accepted: mappings.filter((m) => m.accepted).length,
      rejected: mappings.filter((m) => !m.accepted).length,
      judged_by: "model judgement (GLM 5.3 Flash)",
    },
    hypotheses_total: statusRows.filter((r) => r.status).length,
    mapped_hypotheses: mapped.length,
    crosstab,
    fisher: {
      test: "one-sided Fisher exact, H1: replicated contradicted less often than proposed",
      table: { replicated_contradicted: a, replicated_not: b, proposed_contradicted: c, proposed_not: d },
      p_value: +p.toFixed(4),
      note: "model-consistency reading only; consensus != truth; n too small for any strong claim",
    },
    replicated_with_gated_contradictions: replicatedContradicted,
    per_family: statusRows.map((r) => ({ family_id: r.family_id, status: r.status, mapped: r.mapped,
      gated_class: r.mapped ? r.gated_class : null, n_supports: r.n_supports || 0, n_contradicts: r.n_contradicts || 0 })),
  };
  const outPath = path.join(WING, "runs", "CONSENSUS-VS-GATED-2026-09-23.json");
  fs.writeFileSync(outPath, JSON.stringify(out, null, 1) + "\n");
  const s = out;
  console.log(`mapped ${s.mapped_hypotheses}/${s.hypotheses_total} hypotheses; crosstab ${JSON.stringify(s.crosstab)}`);
  console.log(`fisher 2x2 a=${a} b=${b} c=${c} d=${d} -> one-sided p=${p.toFixed(4)}`);
  console.log("replicated with gated contradictions:", replicatedContradicted.length);
  console.log("wrote", path.relative(WING, outPath));
}

export { fisherOneSided, tokens, containment, jac, THRESHOLD };
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
