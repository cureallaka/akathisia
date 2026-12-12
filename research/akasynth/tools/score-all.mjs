#!/usr/bin/env node
// score-all.mjs — Pass F. Deterministic arbitration from edges. NO AGENT WRITES A SCORE.
// Formula (docs/EPISTEMICS.md §4):
//   grounded(e)  = evidence resolves (evidence/index.json status in {resolved, verified, format_only})
//                  AND epistemic in {OBSERVED, INFERRED}
//   w(tier): T1 1.00, T2 0.70, T3 0.45, T4 0.25, T5 0.10
//   m(epistemic): OBSERVED 1.00, INFERRED 0.60, SPECULATIVE 0, PREDICTED 0
//   support  = SUM(relation=supports,    grounded): w*m
//   contradict = SUM(relation=contradicts, grounded): w*m*1.5
//   net = support - contradict
// Gate verdicts are constraints and are reported, never added to the score.
//
// Run-2 addition — budgeted scoring (fixes the edge-budget confound; raw net is kept):
//   --budget [N]   Score each model on its top-N SUPPORTING edges by contribution plus ALL
//                  of its contradicting edges. Supports are what curation effort inflates;
//                  contradictions are the adversarial test and are never trimmed.
//                  Default N = min grounded-supporting-edge count across the compared models
//                  (the budget is set by the thinnest model, not chosen by hand).
//   --budget-total Total-edge sensitivity rule: supports AND contradictions both capped at
//                  top-N by contribution. Reported beside the primary rule; a ranking that
//                  flips between the two budgeting rules is reported as unstable.
//   --cross        Compare the main arm (models/) and the blind arm (blind/models/) in one
//                  unified budgeted comparison, written to runs/BUDGET-COMPARISON.md.
// Run-3 additions — asymmetry guard + three-metric report (docs/RUN3-PREREGISTRATION.md §§4-5):
//   --metrics      Cross-arm three-metric comparison (implies --cross): ACCUMULATED (net_raw),
//                  EFFORT-NEUTRAL (PRIMARY: top-N_S supports + top-N_C contradicts at 1.5x,
//                  per-side caps N_S/N_C = min grounded count of that side across compared
//                  models), TOP-SUPPORT QUALITY (mean w*m of top-5 supports, denominator
//                  min(5, available)), plus the single-N sensitivity variant. Written to
//                  runs/METRICS-COMPARISON.md + runs/metrics-scores.json; run-2 ranks are
//                  loaded from runs/budget-scores.json for explicit rank-change attribution.
//   --force-cross-arm  Override the arm-level asymmetry guard; a loud warning is stamped into
//                  every emitted artifact. The guard (pre-registered threshold 1.5x) suppresses
//                  any cross-arm ranking when the arms' mean grounded-contradiction counts or
//                  mean grounded-support counts differ by more than 1.5x — the run-2
//                  (contradiction-count) and run-1 (support-count) artifact classes
//                  respectively. On suppression the tool writes runs/CROSS-RANKING-SUPPRESSED.md
//                  with both arms' means and exits without emitting any ranking.
// Outputs: <runs>/scores.json + SCORES.md (raw, unchanged) and, in budget mode,
//          <runs>/budget-scores.json + BUDGET-COMPARISON.md.
// Usage: node tools/score-all.mjs [--blind] [--budget [N]] [--cross] [--metrics] [--force-cross-arm]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { commitStamp, writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BLIND = process.argv.includes("--blind");
const BUDGET = process.argv.includes("--budget");
const CROSS = process.argv.includes("--cross");
const METRICS = process.argv.includes("--metrics");
const FORCE = process.argv.includes("--force-cross-arm");
const W = { T1: 1.0, T2: 0.7, T3: 0.45, T4: 0.25, T5: 0.1 };
const M = { OBSERVED: 1.0, INFERRED: 0.6, SPECULATIVE: 0.0, PREDICTED: 0.0 };
const RESOLVED = new Set(["resolved", "verified", "format_only"]);

function readJson(p, dflt) {
  try { return JSON.parse(fs.readFileSync(p, "utf8")); } catch { return dflt; }
}

function dirsFor(arm) {
  if (arm === "blind") return {
    models: path.join(ROOT, "blind", "models"),
    evid: path.join(ROOT, "blind", "evidence"),
    out: path.join(ROOT, "blind", "runs"),
    tag: "blind-pre2011",
  };
  return { models: path.join(ROOT, "models"), evid: path.join(ROOT, "evidence"), out: path.join(ROOT, "runs"), tag: "main" };
}

// Pass 1: per-edge deterministic data + counters. Used by the raw score and the budget modes.
function edgeData(m, index, isBlind) {
  const recs = [];
  const c = { ungrounded: 0, spec: 0, pred: 0, blindViolations: 0, supports: 0, contradicts: 0, total: 0 };
  for (const e of m.edges || []) {
    c.total++;
    if (e.relation === "supports") c.supports++; else c.contradicts++;
    const ev = index[e.evidence_id];
    const resolves = ev && RESOLVED.has(ev.status);
    const tier = (ev && ev.tier) || e.tier || "T5";
    // blind arm: evidence dated after 2010 is a violation and weighs nothing
    if (isBlind && resolves && ev.pubdate) {
      const yr = parseInt(ev.pubdate.slice(0, 4), 10);
      if (Number.isFinite(yr) && yr > 2010) { c.blindViolations++; }
    }
    if (e.epistemic === "SPECULATIVE") c.spec++;
    if (e.epistemic === "PREDICTED") c.pred++;
    if (!resolves) c.ungrounded++;
    let scoring = !!resolves && !!M[e.epistemic];
    if (isBlind && resolves && ev.pubdate) {
      const yr = parseInt(ev.pubdate.slice(0, 4), 10);
      if (Number.isFinite(yr) && yr > 2010) scoring = false;
    }
    const contrib = scoring ? (W[tier] ?? 0.1) * M[e.epistemic] : 0;
    recs.push({
      relation: e.relation === "supports" ? "supports" : "contradicts",
      scoring,
      contrib,
      tier,
      epistemic: e.epistemic,
      claim: e.claim || "",
      evidence_id: e.evidence_id || "",
    });
  }
  return { recs, counters: c };
}

const byContrib = (a, b) => b.contrib - a.contrib || String(a.claim).localeCompare(String(b.claim));

function rawRow(m, recs, c) {
  const supp = recs.filter((r) => r.relation === "supports" && r.scoring);
  const contra = recs.filter((r) => r.relation === "contradicts" && r.scoring);
  const support = supp.reduce((s, r) => s + r.contrib, 0);
  const contradict = contra.reduce((s, r) => s + r.contrib * 1.5, 0);
  const sorted = [...supp].sort(byContrib);
  const top = sorted.slice(0, 3).map((s) => `${s.tier}x${s.epistemic}`);
  return {
    slug: m.slug,
    label: m.label,
    origin: m.origin,
    support: Number(support.toFixed(3)),
    contradict: Number(contradict.toFixed(3)),
    net: Number((support - contradict).toFixed(3)),
    ungrounded: c.ungrounded,
    blind_violations: c.blindViolations,
    speculative_edges: c.spec,
    predicted_edges: c.pred,
    edge_counts: { supports: c.supports, contradicts: c.contradicts, total: c.total },
    profile: top.length ? top.join(", ") : "none",
    gates: Object.fromEntries((m.gate_assessments || []).map((g) => [g.gate, g.verdict])),
    weakest_link: m.weakest_link || "",
  };
}

// Budget rules. Both keep top-N edges by contribution (ties broken deterministically by claim).
function budgetNet(recs, N, capContradictsToo) {
  const supp = recs.filter((r) => r.relation === "supports" && r.scoring).slice().sort(byContrib);
  const contra = recs.filter((r) => r.relation === "contradicts" && r.scoring).slice().sort(byContrib);
  const keptS = supp.slice(0, N);
  const keptC = capContradictsToo ? contra.slice(0, N) : contra;
  const support = keptS.reduce((s, r) => s + r.contrib, 0);
  const contradict = keptC.reduce((s, r) => s + r.contrib * 1.5, 0);
  return { net: Number((support - contradict).toFixed(3)), keptSupports: keptS.length, keptContradicts: keptC.length };
}

function rankMap(models, key) {
  const sorted = [...models].sort((a, b) => b[key] - a[key] || a.slug.localeCompare(b.slug));
  const rank = new Map();
  sorted.forEach((m, i) => rank.set(m.slug, i + 1));
  return rank;
}

function budgetCompare(armRows, N) {
  // armRows: [{arm, recs, row}]
  const supportsAvail = new Map(armRows.map((r) => [r.row.slug, r.recs.filter((x) => x.relation === "supports" && x.scoring).length]));
  const autoN = Math.min(...supportsAvail.values());
  const useN = Number.isFinite(N) ? N : autoN;
  if (!Number.isFinite(useN) || useN < 1) throw new Error(`bad budget N=${useN}`);
  const rows = armRows.map((r) => {
    const prim = budgetNet(r.recs, useN, false);
    const tot = budgetNet(r.recs, useN, true);
    const avail = supportsAvail.get(r.row.slug);
    return {
      arm: r.arm,
      slug: r.row.slug,
      origin: r.row.origin,
      edges: r.row.edge_counts.total,
      supports_available: avail,
      contradicts_ground: r.recs.filter((x) => x.relation === "contradicts" && x.scoring).length,
      net_raw: r.row.net,
      net_budgeted: prim.net,
      kept_supports: prim.keptSupports,
      kept_contradicts: prim.keptContradicts,
      net_budgeted_totalcap: tot.net,
      efficiency: Number((r.row.net / Math.max(1, r.row.edge_counts.total)).toFixed(3)),
      budget_state: avail < useN ? "BUDGET-STARVED" : avail > useN ? "BUDGET-LIMITED" : "AT-BUDGET",
    };
  });
  const rkRaw = rankMap(rows, "net_raw");
  const rkBud = rankMap(rows, "net_budgeted");
  const rkTot = rankMap(rows, "net_budgeted_totalcap");
  const rkEff = rankMap(rows, "efficiency");
  for (const m of rows) {
    m.rank_raw = rkRaw.get(m.slug);
    m.rank_budgeted = rkBud.get(m.slug);
    m.rank_budgeted_totalcap = rkTot.get(m.slug);
    m.rank_efficiency = rkEff.get(m.slug);
  }
  return {
    N: useN,
    rule: Number.isFinite(N) ? `fixed --budget ${N}` : `auto: min grounded supporting-edge count across the compared models`,
    rows,
  };
}

function rankChanges(rows, fromKey, toKey) {
  const lines = [];
  for (const r of rows) {
    const a = r[fromKey], b = r[toKey];
    if (a !== b) lines.push(`- **${r.slug}** (${r.arm}): ${fromKey.replace("rank_", "")} #${a} → ${toKey.replace("rank_", "")} #${b} (${b < a ? "↑ up" : "↓ down"})`);
  }
  return lines;
}

function budgetMd(title, cmp, forced, guard) {
  const { N, rule, rows } = cmp;
  const starved = rows.filter((r) => r.budget_state === "BUDGET-STARVED");
  const L = [];
  L.push(`# Budgeted comparison — ${title}`);
  L.push("");
  L.push(`Deterministic output of \`tools/score-all.mjs\` (budget mode). No agent wrote a score.`);
  L.push("");
  if (forced) { L.push(forcedWarning(guard)); L.push(""); }
  L.push(`**Budget rule (primary):** top-N grounded SUPPORTING edges by contribution + ALL grounded contradicting edges (contradictions are never trimmed — they are the adversarial test). **N = ${N}** (${rule}).`);
  L.push(`**Sensitivity rule (budget-total):** supports AND contradictions both capped at top-N by contribution.`);
  L.push("");
  L.push(`| model | arm | edges | supports avail | contrad | net_raw | net_budgeted | net_budgeted(total-cap) | eff (net_raw/edge) | state |`);
  L.push(`|---|---|---|---|---|---|---|---|---|---|`);
  for (const r of [...rows].sort((a, b) => b.net_budgeted - a.net_budgeted || a.slug.localeCompare(b.slug))) {
    L.push(`| ${r.slug} | ${r.arm} | ${r.edges} | ${r.supports_available} | ${r.contradicts_ground} | ${r.net_raw} | **${r.net_budgeted}** | ${r.net_budgeted_totalcap} | ${r.efficiency} | ${r.budget_state} |`);
  }
  L.push("");
  L.push(`## Ranks`);
  L.push("");
  L.push(`| model | arm | rank net_raw | rank net_budgeted | rank net_budgeted(total-cap) | rank efficiency |`);
  L.push(`|---|---|---|---|---|---|`);
  for (const r of [...rows].sort((a, b) => a.rank_budgeted - b.rank_budgeted || a.slug.localeCompare(b.slug))) {
    L.push(`| ${r.slug} | ${r.arm} | ${r.rank_raw} | **${r.rank_budgeted}** | ${r.rank_budgeted_totalcap} | ${r.rank_efficiency} |`);
  }
  L.push("");
  L.push(`## Rank changes (raw → budgeted)`);
  L.push("");
  const rc = rankChanges(rows, "rank_raw", "rank_budgeted");
  L.push(...(rc.length ? rc : ["- none — every model keeps its raw rank under the primary budget rule."]));
  L.push("");
  L.push(`## Sensitivity: budgeted (supports-capped) vs budget-total (both capped)`);
  L.push("");
  const rc2 = rankChanges(rows, "rank_budgeted", "rank_budgeted_totalcap");
  L.push(...(rc2.length ? rc2 : ["- none — the ranking is STABLE across the two budgeting rules."]));
  L.push("");
  L.push(`## Budget state`);
  L.push("");
  L.push(`- BUDGET-STARVED (fewer grounded supports than N — cannot even fill the budget): ${starved.length ? starved.map((r) => `**${r.slug}** (${r.arm}, ${r.supports_available})`).join(", ") : "none at this N"}.`);
  L.push(`- BUDGET-LIMITED (more supports than N; surplus discarded): ${rows.filter((r) => r.budget_state === "BUDGET-LIMITED").map((r) => `${r.slug} (${r.arm})`).join(", ") || "none"}.`);
  L.push("");
  L.push(`NOTE: net_budgeted draws only the top ${N} supporting edges per model; all contradicting edges are retained at 1.5x weight. BUDGET-STARVED is a real finding, not an artifact: a model that cannot muster N grounded supporting edges is genuinely weaker at this budget.`);
  L.push("");
  return L.join("\n");
}

// ---- Run-3: arm-level asymmetry guard (pre-registered 1.5x threshold) -----------------
function guardInfo(armRows) {
  const acc = {};
  for (const r of armRows) {
    const a = (acc[r.arm] = acc[r.arm] || { s: 0, c: 0, n: 0 });
    a.s += r.recs.filter((x) => x.relation === "supports" && x.scoring).length;
    a.c += r.recs.filter((x) => x.relation === "contradicts" && x.scoring).length;
    a.n++;
  }
  const means = Object.fromEntries(Object.entries(acc).map(([a, v]) => [a, { models: v.n, mean_supports: v.s / v.n, mean_contradicts: v.c / v.n }]));
  const names = Object.keys(means).sort();
  const out = { ok: true, means, why: [] };
  if (names.length === 2) {
    const [a, b] = names;
    const rs = Math.max(means[a].mean_supports, means[b].mean_supports) / Math.min(means[a].mean_supports, means[b].mean_supports);
    const rc = Math.max(means[a].mean_contradicts, means[b].mean_contradicts) / Math.min(means[a].mean_contradicts, means[b].mean_contradicts);
    out.ratios = { supports: Number(rs.toFixed(2)), contradicts: Number(rc.toFixed(2)) };
    if (rs > 1.5) { out.ok = false; out.why.push(`mean SUPPORT counts differ ${rs.toFixed(2)}x across arms (${a} ${means[a].mean_supports.toFixed(2)} vs ${b} ${means[b].mean_supports.toFixed(2)}) — curation-effort confound (the run-1 artifact class); a cross-arm ranking under equal budgets would not be interpretable.`); }
    if (rc > 1.5) { out.ok = false; out.why.push(`mean CONTRADICTION counts differ ${rc.toFixed(2)}x across arms (${a} ${means[a].mean_contradicts.toFixed(2)} vs ${b} ${means[b].mean_contradicts.toFixed(2)}) — adversarial-effort confound (the run-2 artifact class): one arm carries a heavier contradiction load, so any budgeted ranking is a scoring artifact before model quality enters.`); }
  }
  return out;
}

function suppressionMd(guard, mode) {
  const L = [];
  L.push(`# Cross-arm ranking SUPPRESSED — arm-level asymmetry guard (run 3)`);
  L.push("");
  L.push(`Deterministic output of \`tools/score-all.mjs\` (${mode} mode, --cross). No ranking was emitted.`);
  L.push("");
  L.push(`**Why:** the arms' evidence loads differ by more than the pre-registered 1.5x threshold, so a cross-arm ranking at equal budgets would repeat the run-1/run-2 artifact class rather than measure model quality.`);
  L.push("");
  L.push(`| arm | models | mean grounded supports | mean grounded contradicts |`);
  L.push(`|---|---|---|---|`);
  for (const [a, m] of Object.entries(guard.means)) L.push(`| ${a} | ${m.models} | ${m.mean_supports.toFixed(2)} | ${m.mean_contradicts.toFixed(2)} |`);
  L.push("");
  L.push(`Ratios: supports ${guard.ratios ? guard.ratios.supports + "x" : "n/a"}, contradicts ${guard.ratios ? guard.ratios.contradicts + "x" : "n/a"} (threshold 1.5x each).`);
  L.push("");
  for (const w of guard.why) L.push(`- ${w}`);
  L.push("");
  L.push(`Override: rerun with \`--force-cross-arm\` — any ranking produced under override carries a loud warning stamp in every emitted artifact.`);
  L.push("");
  return L.join("\n");
}

function forcedWarning(guard) {
  return `> **WARNING — emitted under --force-cross-arm:** the arms' evidence loads exceed the pre-registered 1.5x asymmetry threshold (supports ${guard.ratios.supports}x, contradicts ${guard.ratios.contradicts}x; means: ${Object.entries(guard.means).map(([a, m]) => `${a} ${m.mean_supports.toFixed(2)}S/${m.mean_contradicts.toFixed(2)}C`).join(", ")}). Any cross-arm ranking below is confounded by that asymmetry and must not be read as model quality.`;
}

// ---- Run-3: three-metric comparison (docs/RUN3-PREREGISTRATION.md §4) -----------------
function metricsCompare(armRows, run2Ranks) {
  const rows = armRows.map((r) => {
    const supp = r.recs.filter((x) => x.relation === "supports" && x.scoring).sort(byContrib);
    const contra = r.recs.filter((x) => x.relation === "contradicts" && x.scoring).sort(byContrib);
    return {
      arm: r.arm, slug: r.row.slug, origin: r.row.origin,
      net_raw: r.row.net,
      supports_available: supp.length,
      contradicts_available: contra.length,
      supp, contra,
    };
  });
  const NS = Math.min(...rows.map((r) => r.supports_available));
  const NC = Math.min(...rows.map((r) => r.contradicts_available));
  const NSN = Math.min(NS, NC);
  const sumTo = (arr, n) => arr.slice(0, n).reduce((s, x) => s + x.contrib, 0);
  for (const r of rows) {
    r.N_S = NS; r.N_C = NC;
    r.net_en = Number((sumTo(r.supp, NS) - 1.5 * sumTo(r.contra, NC)).toFixed(3));
    r.net_en_singleN = Number((sumTo(r.supp, NSN) - 1.5 * sumTo(r.contra, NSN)).toFixed(3));
    const q = Math.min(5, r.supports_available);
    r.tsq = Number((sumTo(r.supp, q) / q).toFixed(3));
    r.tsq_n = q;
    r.survivor = r.net_en > 0;
    r.rank_run2 = run2Ranks.get(r.slug) ?? null;
  }
  for (const [key, name] of [["net_raw", "rank_acc"], ["net_en", "rank_en"], ["tsq", "rank_tsq"], ["net_en_singleN", "rank_en_singleN"]]) {
    const rk = rankMap(rows, key);
    for (const r of rows) r[name] = rk.get(r.slug);
  }
  for (const r of rows) r.dr_en_vs_run2 = r.rank_run2 != null ? r.rank_run2 - r.rank_en : null;
  return { N_S: NS, N_C: NC, N_single: NSN, rows };
}

function metricsMd(armLabel, cmp, guard, forced) {
  const { N_S, N_C, N_single, rows } = cmp;
  const L = [];
  L.push(`# Three-metric cross-arm comparison — ${armLabel}`);
  L.push("");
  L.push(`Deterministic output of \`tools/score-all.mjs --metrics --cross\`. No agent wrote a score.`);
  L.push("");
  if (forced) { L.push(forcedWarning(guard)); L.push(""); }
  L.push(`**Metric 1 — ACCUMULATED (\`net_raw\`):** Σ over ALL grounded edges (supports − 1.5×contradicts). Measures total evidence assembled; confounded by curation effort.`);
  L.push(`**Metric 2 — EFFORT-NEUTRAL (PRIMARY, \`net_EN\`):** top-N_S supports + top-N_C contradicts (1.5×), per-side caps N_S = ${N_S} = min grounded-support count and N_C = ${N_C} = min grounded-contradict count across the compared 25 models. Measures best-evidence-per-model with both curation channels capped.`);
  L.push(`**Metric 3 — TOP-SUPPORT QUALITY (\`TSQ\`):** mean w(tier)·m(epistemic) of each model's top-5 grounded supporting edges (denominator min(5, available)). Measures the strength of a model's best evidence, independent of quantity.`);
  L.push(`**Sensitivity — single-N (\`net_EN_singleN\`):** both sides capped at N = ${N_single} = min over all support AND contradict counts (the brief's literal single-N reading).`);
  L.push("");
  L.push(`| model | arm | ACC (net_raw) | net_EN (PRIMARY) | net_EN single-N | TSQ (top-5 mean) | survivor (net_EN > 0) |`);
  L.push(`|---|---|---|---|---|---|---|`);
  for (const r of [...rows].sort((a, b) => b.net_en - a.net_en || a.slug.localeCompare(b.slug))) {
    L.push(`| ${r.slug} | ${r.arm} | ${r.net_raw} | **${r.net_en}** | ${r.net_en_singleN} | ${r.tsq} (n=${r.tsq_n}) | ${r.survivor ? "yes" : "no"} |`);
  }
  L.push("");
  if (N_C === 0) L.push(`NOTE: N_C = 0 — the contradiction dimension is not exercised at this budget (some compared model has no grounded contradicting edge); net_EN is support-side only for every model identically.`);
  L.push(`## Ranks (run 2 published baseline → run 3)`);
  L.push("");
  L.push(`| model | arm | rank run2 (net_budgeted, published) | rank ACC | rank EN (PRIMARY) | rank TSQ | Δ run2→EN |`);
  L.push(`|---|---|---|---|---|---|---|`);
  for (const r of [...rows].sort((a, b) => a.rank_en - b.rank_en || a.slug.localeCompare(b.slug))) {
    L.push(`| ${r.slug} | ${r.arm} | ${r.rank_run2 ?? "—"} | ${r.rank_acc} | **${r.rank_en}** | ${r.rank_tsq} | ${r.dr_en_vs_run2 == null ? "—" : (r.dr_en_vs_run2 > 0 ? `↑ ${r.dr_en_vs_run2}` : r.dr_en_vs_run2 < 0 ? `↓ ${-r.dr_en_vs_run2}` : "0")} |`);
  }
  L.push("");
  L.push(`## Rank changes run 2 → run 3 (primary metric) and their attribution`);
  L.push("");
  L.push(`The run-2 baseline is the published net_budgeted ranking (supports capped at N=5, ALL contradicts retained at 1.5×) from \`runs/budget-scores.json\` (run-2 artifact, not recomputed). The run-3 primary changes TWO rules at once, per pre-registration: (i) contradictions are capped at top-N_C as well as supports (effort-neutral on both channels), and (ii) the blind arm's contradiction evidence base was extended by the run-3 Pass C pass (pre-2011 only). Blind-arm rank changes therefore combine (i)+(ii); main-arm rank changes are attributable to (i) alone, since main-arm edges were not touched.`);
  L.push("");
  const changed = rows.filter((r) => r.dr_en_vs_run2 != null && r.dr_en_vs_run2 !== 0).sort((a, b) => Math.abs(b.dr_en_vs_run2) - Math.abs(a.dr_en_vs_run2));
  L.push(...(changed.length ? changed.map((r) => `- **${r.slug}** (${r.arm}): run2 #${r.rank_run2} → run3 EN #${r.rank_en} (${r.dr_en_vs_run2 > 0 ? "up" : "down"} ${Math.abs(r.dr_en_vs_run2)}).`) : ["- none — every model keeps its run-2 rank under the primary metric."]));
  L.push("");
  return L.join("\n");
}

function rawMd(out) {
  const rows = out.models;
  return [
    `# Pass F scores (${out.arm}) — ${out.generated}`,
    "",
    "Deterministic output of `tools/score-all.mjs`. No agent wrote a score. Gate verdicts are",
    "constraints, not score components. SPECULATIVE/PREDICTED edges never move `net`.",
    "",
    "| model | origin | net | support | contradict | ungrounded | spec/pred | profile |",
    "|---|---|---|---|---|---|---|---|",
    ...rows.map((r) => `| ${r.slug} | ${r.origin} | ${r.net} | ${r.support} | ${r.contradict} | ${r.ungrounded} | ${r.speculative_edges}/${r.predicted_edges} | ${r.profile} |`),
    "",
    "## Gate verdicts",
    "",
    "| model | G1 | G2 | G3 | G4 | G5 |",
    "|---|---|---|---|---|---|",
    ...rows.map((r) => `| ${r.slug} | ${r.gates.G1 || "—"} | ${r.gates.G2 || "—"} | ${r.gates.G3 || "—"} | ${r.gates.G4 || "—"} | ${r.gates.G5 || "—"} |`),
    "",
    "## Weakest load-bearing links",
    "",
    ...rows.map((r) => `- **${r.slug}**: ${r.weakest_link}`),
    "",
  ].join("\n");
}

function budgetArgN() {
  const i = process.argv.indexOf("--budget");
  const v = process.argv[i + 1];
  if (v && !v.startsWith("--")) {
    const n = Number(v);
    if (!Number.isFinite(n) || n < 1) throw new Error(`bad --budget value ${v}`);
    return n;
  }
  return Infinity; // sentinel: auto (min grounded supports across compared models)
}

function main() {
  const crossLike = CROSS || METRICS;
  const arms = crossLike ? ["main", "blind"] : [BLIND ? "blind" : "main"];
  const loaded = [];
  for (const arm of arms) {
    const d = dirsFor(arm);
    const index = readJson(path.join(d.evid, "index.json"), {});
    const files = fs.existsSync(d.models) ? fs.readdirSync(d.models).filter((f) => f.endsWith(".json")) : [];
    if (!files.length && !crossLike) { console.log(`SCORE[${d.tag}]: no models — nothing to score.`); return; }
    for (const f of files) {
      const m = readJson(path.join(d.models, f), null);
      if (!m) { console.error(`skip unparseable ${f}`); continue; }
      const { recs, counters } = edgeData(m, index, arm === "blind");
      loaded.push({ arm: d.tag, dir: d, model: m, recs, counters, row: rawRow(m, recs, counters) });
    }
  }

  if (!crossLike) {
    const d = loaded[0].dir;
    const rows = loaded.map((r) => r.row);
    rows.sort((a, b) => b.net - a.net);
    const out = { generated: commitStamp(ROOT), arm: d.tag, models: rows };
    fs.mkdirSync(d.out, { recursive: true });
    writeIfChanged(path.join(d.out, "scores.json"), JSON.stringify(out, null, 2));
    const md = rawMd(out);
    writeIfChanged(path.join(d.out, "SCORES.md"), md);
    console.log(md);
    if (BUDGET) {
      const cmp = budgetCompare(loaded.map((r) => ({ arm: r.arm, recs: r.recs, row: r.row })), budgetArgN());
      writeIfChanged(path.join(d.out, "budget-scores.json"), JSON.stringify({ generated: out.generated, arm: d.tag, ...cmp }, null, 2));
      writeIfChanged(path.join(d.out, "BUDGET-COMPARISON.md"), budgetMd(`${d.tag} arm (single-arm view; the like-for-like comparison is produced with --cross)`, cmp));
      console.log(`\nBUDGET-COMPARISON written for ${d.tag} arm (N=${cmp.N}).`);
    }
    return;
  }

  // CROSS/METRICS: raw per-arm files stay untouched; cross-arm output goes to runs/.
  const outDir = path.join(ROOT, "runs");
  fs.mkdirSync(outDir, { recursive: true });
  const armRows = loaded.map((r) => ({ arm: r.arm, recs: r.recs, row: r.row }));
  const guard = guardInfo(armRows);
  if (!guard.ok && !FORCE) {
    const mode = METRICS ? "metrics" : "budgeted";
    const smd = suppressionMd(guard, mode);
    writeIfChanged(path.join(outDir, "CROSS-RANKING-SUPPRESSED.md"), smd);
    console.log(smd);
    console.log(`\nGUARD[${mode}]: cross-arm ranking SUPPRESSED (arm-level asymmetry > 1.5x). See runs/CROSS-RANKING-SUPPRESSED.md. Override with --force-cross-arm.`);
    return;
  }
  if (METRICS) {
    const run2Ranks = new Map();
    const b2 = readJson(path.join(outDir, "budget-scores.json"), null);
    if (b2 && Array.isArray(b2.rows)) for (const r of b2.rows) run2Ranks.set(r.slug, r.rank_budgeted);
    const cmp = metricsCompare(armRows, run2Ranks);
    writeIfChanged(path.join(outDir, "metrics-scores.json"), JSON.stringify({ generated: commitStamp(ROOT), mode: "cross-metrics", forced: !!FORCE, guard: { ok: guard.ok, means: guard.means, ratios: guard.ratios || null, why: guard.why }, ...cmp, rows: cmp.rows.map(({ supp, contra, ...rest }) => rest) }, null, 2));
    const mmd = metricsMd("main arm (knowing models) + blind arm (pre-2011 models)", cmp, guard, !!FORCE);
    writeIfChanged(path.join(outDir, "METRICS-COMPARISON.md"), mmd);
    console.log(mmd);
    return;
  }
  const cmp = budgetCompare(armRows, budgetArgN());
  writeIfChanged(path.join(outDir, "budget-scores.json"), JSON.stringify({ generated: commitStamp(ROOT), mode: "cross", ...cmp }, null, 2));
  const bmd = budgetMd("main arm (knowing models) + blind arm (pre-2011 models) at equal supporting-edge budgets", cmp, !!FORCE, guard);
  writeIfChanged(path.join(outDir, "BUDGET-COMPARISON.md"), bmd);
  console.log(bmd);
}

main();
