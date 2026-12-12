#!/usr/bin/env node
// manuscript-numbers.mjs — every count the manuscript quotes, recomputed from disk.
//
// Why this exists: the Abstract and §§2/4/8 carry counts that were correct when written and
// then drifted as later runs added models and edges. This tool is the single deterministic
// source for those counts, so the manuscript can be checked against disk at any time and the
// reader can see exactly what each number is counting. It computes nothing new and writes
// nothing: it reads models/, blind/models/, models-analogue/, the evidence indices, the
// run artifacts under runs/, and experiments/, and prints.
//
// NO SCORE IS COMPUTED HERE. Scores are read verbatim from the artifacts that
// tools/score-all.mjs wrote (runs/scores.json, runs/budget-scores.json,
// runs/metrics-scores.json); this tool never re-derives one. See AGENTS.md.
//
// Grounding follows tools/score-all.mjs exactly: an edge is grounded when its evidence_id
// has a record whose status is one of {resolved, verified, format_only} AND its epistemic is
// OBSERVED or INFERRED (SPECULATIVE and PREDICTED weigh 0 by design, docs/EPISTEMICS.md §4).
// In the blind arm, evidence with a resolved pubdate after 2010 is additionally non-scoring.
//
// Usage: node tools/manuscript-numbers.mjs [--json]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const JSON_OUT = process.argv.includes("--json");
const M = { OBSERVED: 1.0, INFERRED: 0.6, SPECULATIVE: 0.0, PREDICTED: 0.0 };
const RESOLVED = new Set(["resolved", "verified", "format_only"]);

const readJson = (p, dflt) => { try { return JSON.parse(fs.readFileSync(p, "utf8")); } catch { return dflt; } };
const readText = (p) => { try { return fs.readFileSync(p, "utf8"); } catch { return ""; } };
const rel = (p) => path.relative(ROOT, p).split(path.sep).join("/");

function scanArm({ models, evid, isBlind }) {
  const index = readJson(path.join(ROOT, evid, "index.json"), {});
  const dir = path.join(ROOT, models);
  const out = {
    models_dir: models,
    evidence_index: `${evid}/index.json`,
    models: 0,
    edges: 0,
    supports: 0,
    contradicts: 0,
    grounded_supports: 0,
    grounded_contradicts: 0,
    ungrounded_edges: 0,
    speculative_edges: 0,
    predicted_edges: 0,
    unique_evidence_ids: 0,
    unique_ids_unresolved: 0,
    blind_post2010_violations: 0,
    per_model: [],
  };
  if (!fs.existsSync(dir)) return out;
  const ids = new Set();
  const unresolvedIds = new Set();
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith(".json")).sort()) {
    const m = readJson(path.join(dir, f), null);
    if (!m || !Array.isArray(m.edges)) continue;
    out.models++;
    const row = { slug: m.slug || f, origin: m.origin || "", supports: 0, contradicts: 0, grounded_supports: 0, grounded_contradicts: 0 };
    for (const e of m.edges) {
      out.edges++;
      const isSupport = e.relation === "supports";
      const ev = index[e.evidence_id];
      const resolves = !!(ev && RESOLVED.has(ev.status));
      let scoring = resolves && !!M[e.epistemic];
      if (isBlind && resolves && ev.pubdate) {
        const yr = parseInt(String(ev.pubdate).slice(0, 4), 10);
        if (Number.isFinite(yr) && yr > 2010) { out.blind_post2010_violations++; scoring = false; }
      }
      if (e.evidence_id) { ids.add(e.evidence_id); if (!resolves) unresolvedIds.add(e.evidence_id); }
      if (!resolves) out.ungrounded_edges++;
      if (e.epistemic === "SPECULATIVE") out.speculative_edges++;
      if (e.epistemic === "PREDICTED") out.predicted_edges++;
      if (isSupport) { out.supports++; row.supports++; if (scoring) { out.grounded_supports++; row.grounded_supports++; } }
      else { out.contradicts++; row.contradicts++; if (scoring) { out.grounded_contradicts++; row.grounded_contradicts++; } }
    }
    out.per_model.push(row);
  }
  out.unique_evidence_ids = ids.size;
  out.unique_ids_unresolved = unresolvedIds.size;
  return out;
}

// Which main-arm contradiction edges came from the dedicated adversarial pass (Pass C)?
// Pass-C edges are marked in their own claim text with a "PASS-C:" prefix, the convention
// the run-1 falsification pass used. This is the number the Abstract's "21" was counting.
function passCSplit(modelsDir) {
  const dir = path.join(ROOT, modelsDir);
  const r = { pass_c: 0, tension_carried: 0, other: 0 };
  if (!fs.existsSync(dir)) return r;
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith(".json")).sort()) {
    const m = readJson(path.join(dir, f), null);
    for (const e of (m && m.edges) || []) {
      if (e.relation === "supports") continue;
      const c = String(e.claim || "");
      if (/^PASS-C\b/i.test(c)) r.pass_c++;
      else if (/^TENSION\b/i.test(c)) r.tension_carried++;
      else r.other++;
    }
  }
  return r;
}

function indexStatus(p) {
  const idx = readJson(path.join(ROOT, p), {});
  const by = {};
  for (const v of Object.values(idx)) by[v.status || "(none)"] = (by[v.status || "(none)"] || 0) + 1;
  return { file: p, records: Object.keys(idx).length, by_status: by };
}

function gateSummary(reportPath) {
  const rep = readJson(path.join(ROOT, reportPath), null);
  const out = { file: reportPath, present: !!rep, models_assessed: 0, rejected: 0, per_gate: {}, all_five_pass: [], double_fail_G2_G3: [] };
  for (const g of ["G1", "G2", "G3", "G4", "G5"]) out.per_gate[g] = { pass: 0, partial: 0, fail: 0 };
  if (!rep) return out; // gates.mjs has not been run for this arm
  const models = rep.models || [];
  out.models_assessed = models.length;
  out.rejected = (rep.rejected || []).length;
  for (const m of models) {
    const g = m.gates || {};
    for (const k of Object.keys(out.per_gate)) if (out.per_gate[k][g[k]] !== undefined) out.per_gate[k][g[k]]++;
    if (["G1", "G2", "G3", "G4", "G5"].every((k) => g[k] === "pass")) out.all_five_pass.push(m.slug);
    if (g.G2 === "fail" && g.G3 === "fail") out.double_fail_G2_G3.push(m.slug);
  }
  return out;
}

function predictions() {
  const p = "runs/PREDICTIONS.md";
  const txt = readText(path.join(ROOT, p));
  const bullets = (txt.match(/^- \*\*P-[A-Za-z0-9]+/gm) || []).length;
  const falsifiers = (txt.match(/Falsifier:/g) || []).length;
  // Predictions are also expressible as PREDICTED-epistemic edges (docs/EPISTEMICS.md §8).
  let predictedEdges = 0;
  for (const d of ["models", "blind/models", "models-analogue"]) {
    const dir = path.join(ROOT, d);
    if (!fs.existsSync(dir)) continue;
    for (const f of fs.readdirSync(dir).filter((f) => f.endsWith(".json"))) {
      const m = readJson(path.join(dir, f), null);
      for (const e of (m && m.edges) || []) if (e.epistemic === "PREDICTED") predictedEdges++;
    }
  }
  const adjudicationMarkers = (txt.match(/\bADJUDICATED\b/gi) || []).length;
  return {
    file: p,
    prediction_bullets: bullets,
    stated_falsifiers: falsifiers,
    predicted_epistemic_edges_on_disk: predictedEdges,
    machine_readable_adjudication_markers: adjudicationMarkers,
    note:
      adjudicationMarkers === 0
        ? "runs/PREDICTIONS.md carries no machine-readable adjudication field, so 'adjudicated = 1' (the valproate negative) is a prose claim in the manuscript and runs/FOUNDING-REPORT.md, not a count this tool can verify."
        : "",
  };
}

function experiments() {
  const dir = path.join(ROOT, "experiments");
  if (!fs.existsSync(dir)) return { dir: "experiments", count: 0, slugs: [] };
  const files = fs.readdirSync(dir).filter((f) => f.endsWith(".json")).sort();
  return { dir: "experiments", count: files.length, slugs: files.map((f) => f.replace(/\.json$/, "")) };
}

function run3Pass() {
  const p = "runs/run3-passc-summary.json";
  const j = readJson(path.join(ROOT, p), null);
  if (!j) return { file: p, present: false };
  const sum = (k) => Object.values(j).reduce((s, v) => s + (v[k] || 0), 0);
  return {
    file: p,
    present: true,
    models: Object.keys(j).length,
    edges_added: sum("adds"),
    searches: sum("searches"),
    items_examined: sum("examined"),
    post2011_items_withheld: sum("withheld"),
  };
}

function scoreArtifacts() {
  const out = {};
  const raw = readJson(path.join(ROOT, "runs", "scores.json"), null);
  const bud0 = readJson(path.join(ROOT, "runs", "budget-scores.json"), null);
  // net/edge ("efficiency") lives in budget-scores.json, not scores.json; join on slug.
  const effBySlug = new Map(((bud0 && bud0.rows) || []).map((r) => [r.slug, r.efficiency]));
  if (raw) {
    const rows = raw.models || raw.rows || [];
    out["runs/scores.json"] = {
      generated: raw.generated || "",
      arm: raw.arm || "",
      models: rows.length,
      rows: rows
        .slice()
        .sort((a, b) => (b.net ?? 0) - (a.net ?? 0))
        .map((r) => ({
          slug: r.slug,
          origin: r.origin,
          net: r.net,
          support: r.support,
          contradict: r.contradict,
          edges: r.edge_counts && r.edge_counts.total,
          supports: r.edge_counts && r.edge_counts.supports,
          contradicts: r.edge_counts && r.edge_counts.contradicts,
          net_per_edge: effBySlug.has(r.slug) ? effBySlug.get(r.slug) : null,
          ungrounded: r.ungrounded,
        })),
    };
  }
  // Blind raw scores. net/edge is net (written by score-all.mjs) divided by the on-disk edge
  // count, which is exactly how tools/render-models-table.mjs derives the manuscript's
  // "net/edge" column. No score is computed here; only that published ratio is formed.
  const bl = readJson(path.join(ROOT, "blind", "runs", "scores.json"), null);
  if (bl) {
    const rows = (bl.models || []).slice().sort((a, b) => (b.net ?? 0) - (a.net ?? 0));
    out["blind/runs/scores.json"] = {
      generated: bl.generated || "",
      arm: bl.arm || "",
      models: rows.length,
      blind_violations_total: rows.reduce((s, r) => s + (r.blind_violations || 0), 0),
      rows: rows.map((r) => ({
        slug: r.slug,
        net: r.net,
        edges: r.edge_counts && r.edge_counts.total,
        net_per_edge: r.edge_counts && r.edge_counts.total ? Number((r.net / r.edge_counts.total).toFixed(3)) : null,
      })),
    };
  }
  const met = readJson(path.join(ROOT, "runs", "metrics-scores.json"), null);
  if (met) {
    const rows = met.rows || [];
    const anchor = rows.find((r) => r.slug === "accumbens-core-shell-mismatch") || {};
    out["runs/metrics-scores.json"] = {
      generated: met.generated || "",
      compared_models: rows.length,
      by_arm: rows.reduce((a, r) => ((a[r.arm] = (a[r.arm] || 0) + 1), a), {}),
      N_S: met.N_S,
      N_C: met.N_C,
      N_single: met.N_single,
      guard_ok: met.guard && met.guard.ok,
      guard_ratios: met.guard && met.guard.ratios,
      guard_means: met.guard && met.guard.means,
      survivors_net_en_gt0: rows.filter((r) => r.survivor).length,
      survivors_by_arm: rows.filter((r) => r.survivor).reduce((a, r) => ((a[r.arm] = (a[r.arm] || 0) + 1), a), {}),
      anchor: {
        net_raw: anchor.net_raw, net_en: anchor.net_en, net_en_singleN: anchor.net_en_singleN,
        tsq: anchor.tsq, rank_en: anchor.rank_en, rank_acc: anchor.rank_acc,
        rank_tsq: anchor.rank_tsq, rank_en_singleN: anchor.rank_en_singleN, rank_run2: anchor.rank_run2,
      },
    };
  }
  const bud = readJson(path.join(ROOT, "runs", "budget-scores.json"), null);
  if (bud) {
    const rows = bud.rows || bud.models || [];
    const anchor = rows.find((r) => r.slug === "accumbens-core-shell-mismatch") || {};
    out["runs/budget-scores.json"] = {
      generated: bud.generated || "",
      compared_models: rows.length,
      N: bud.N ?? bud.budget ?? null,
      rule: bud.rule ?? null,
      anchor_net_budgeted: anchor.net_budgeted ?? null,
      anchor_net_budgeted_totalcap: anchor.net_budgeted_totalcap ?? null,
      anchor_rank_raw: anchor.rank_raw ?? null,
      anchor_rank_budgeted: anchor.rank_budgeted ?? null,
      anchor_rank_budgeted_totalcap: anchor.rank_budgeted_totalcap ?? null,
      anchor_rank_efficiency: anchor.rank_efficiency ?? null,
      anchor_efficiency: anchor.efficiency ?? null,
      survivors_net_budgeted_gt0: rows.filter((r) => (r.net_budgeted ?? 0) > 0).length,
      budget_starved: rows.filter((r) => r.budget_state === "BUDGET-STARVED").length,
    };
  }
  return out;
}

const report = {
  generated: new Date().toISOString(),
  tool: "tools/manuscript-numbers.mjs",
  note: "Every number below is read or counted from disk at run time. No score is computed here.",
  arms: {
    main: scanArm({ models: "models", evid: "evidence", isBlind: false }),
    blind: scanArm({ models: "blind/models", evid: "blind/evidence", isBlind: true }),
    analogue: scanArm({ models: "models-analogue", evid: "evidence", isBlind: false }),
  },
  main_contradiction_provenance: passCSplit("models"),
  evidence_indices: [indexStatus("evidence/index.json"), indexStatus("blind/evidence/index.json")],
  gates: {
    main: gateSummary("runs/gates-report.json"),
    blind: gateSummary("blind/runs/gates-report.json"),
  },
  predictions: predictions(),
  experiments: experiments(),
  run3_adversarial_pass: run3Pass(),
  score_artifacts: scoreArtifacts(),
};

// blind arm also keeps deduplicated duplicates; count them for §3.1's "15 duplicates preserved"
const pruned = path.join(ROOT, "blind", "models-pruned");
report.arms.blind.pruned_duplicates = fs.existsSync(pruned)
  ? fs.readdirSync(pruned).filter((f) => f.endsWith(".json")).length
  : 0;
report.cross_arm_compared_models = report.arms.main.models + report.arms.blind.models;

if (JSON_OUT) {
  console.log(JSON.stringify(report, null, 2));
} else {
  const L = [];
  const p = (s = "") => L.push(s);
  p(`# manuscript-numbers — recomputed ${report.generated}`);
  p(`# ${report.note}`);
  p("");
  p("## Models and edges per arm");
  for (const [name, a] of Object.entries(report.arms)) {
    p(`${name.padEnd(9)} models=${a.models}  edges=${a.edges}  supports=${a.supports}  contradicts=${a.contradicts}`);
    p(`${"".padEnd(9)} grounded_supports=${a.grounded_supports}  grounded_contradicts=${a.grounded_contradicts}`);
    p(`${"".padEnd(9)} ungrounded_edges=${a.ungrounded_edges}  speculative_edges=${a.speculative_edges}  predicted_edges=${a.predicted_edges}`);
    p(`${"".padEnd(9)} unique_evidence_ids=${a.unique_evidence_ids} (of which unresolved: ${a.unique_ids_unresolved})  [dir ${a.models_dir}, index ${a.evidence_index}]`);
    if (name === "blind") p(`${"".padEnd(9)} post-2010 evidence violations=${a.blind_post2010_violations}  pruned_duplicates=${a.pruned_duplicates}`);
  }
  p(`cross-arm compared models (main + blind) = ${report.cross_arm_compared_models}`);
  p("");
  p("## Main-arm contradiction edges by provenance");
  p(`  total                      = ${report.arms.main.contradicts}   (all grounded: ${report.arms.main.grounded_contradicts})`);
  p(`  from Pass C ("PASS-C:")    = ${report.main_contradiction_provenance.pass_c}`);
  p(`  carried tensions ("TENSION:") = ${report.main_contradiction_provenance.tension_carried}`);
  p(`  other (entered with model) = ${report.main_contradiction_provenance.other}`);
  p("  NOTE: the Abstract's historical \"21\" is the Pass-C-prefixed subset, not the total.");
  p("");
  p("## Evidence indices");
  for (const i of report.evidence_indices) p(`  ${i.file}: ${i.records} records ${JSON.stringify(i.by_status)}`);
  p("");
  p("## Gates");
  for (const [name, g] of Object.entries(report.gates)) {
    p(`  ${name}: assessed=${g.models_assessed} rejected=${g.rejected}  [${g.file}]`);
    for (const [k, v] of Object.entries(g.per_gate)) p(`    ${k}: pass=${v.pass} partial=${v.partial} fail=${v.fail}`);
    p(`    all-five-pass: ${g.all_five_pass.join(", ") || "(none)"}`);
    p(`    G2+G3 double-fail: ${g.double_fail_G2_G3.join(", ") || "(none)"}`);
  }
  p("");
  p("## Predictions");
  const pr = report.predictions;
  p(`  prediction bullets in ${pr.file} = ${pr.prediction_bullets}`);
  p(`  stated falsifiers                 = ${pr.stated_falsifiers}`);
  p(`  PREDICTED-epistemic edges on disk = ${pr.predicted_epistemic_edges_on_disk}`);
  p(`  machine-readable adjudication markers = ${pr.machine_readable_adjudication_markers}`);
  if (pr.note) p(`  NOTE: ${pr.note}`);
  p("");
  p(`## Discriminating experiments: ${report.experiments.count} (${report.experiments.slugs.join(", ")})`);
  p("");
  p("## Run-3 adversarial pass (blind arm)");
  const r3 = report.run3_adversarial_pass;
  if (r3.present) {
    p(`  models=${r3.models}  contradiction edges added=${r3.edges_added}  searches=${r3.searches}`);
    p(`  items examined=${r3.items_examined}  post-2011 items withheld=${r3.post2011_items_withheld}  [${r3.file}]`);
  } else p(`  ${r3.file} absent`);
  p("");
  p("## Scores (read verbatim from score-all.mjs artifacts; never recomputed here)");
  for (const [f, v] of Object.entries(report.score_artifacts)) p(`  ${f}: ${JSON.stringify(v)}`);
  console.log(L.join("\n"));
}
