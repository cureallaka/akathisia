#!/usr/bin/env node
// run3-audit-screens.mjs — deterministic mechanical screens for the run-3 contradiction
// audit (docs/RUN3-PREREGISTRATION.md §2). Produces NO verdicts and NO scores: per-edge
// grounding status, pubdate, dual-duty (same evidence_id also cited as a SUPPORT edge in
// the same model), cross-model contradict reuse, per-arm means and source concentration.
// The FOUND/AUTHORED judgment itself is applied per edge in runs/BLIND-CONTRADICTION-AUDIT.md.
// Usage: node tools/run3-audit-screens.mjs [--json out.json]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const ARMS = [
  { arm: "blind", dir: path.join(ROOT, "blind", "models"), evid: path.join(ROOT, "blind", "evidence") },
  { arm: "main", dir: path.join(ROOT, "models"), evid: path.join(ROOT, "evidence") },
];
const RES = new Set(["resolved", "verified", "format_only"]);
const outArg = (() => { const i = process.argv.indexOf("--json"); return i > -1 ? process.argv[i + 1] : null; })();

const out = { generated: new Date().toISOString(), arms: {} };
for (const { arm, dir, evid } of ARMS) {
  const index = JSON.parse(fs.readFileSync(path.join(evid, "index.json"), "utf8"));
  const edges = [];
  const perModel = [];
  for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".json")).sort()) {
    const m = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
    const supp = new Set(m.edges.filter((e) => e.relation === "supports").map((e) => e.evidence_id));
    const cs = m.edges.filter((e) => e.relation === "contradicts");
    perModel.push({ slug: m.slug, contradicts: cs.length });
    for (const e of cs) {
      const ev = index[e.evidence_id] || {};
      edges.push({
        slug: m.slug,
        evidence_id: e.evidence_id,
        tier: e.tier, epistemic: e.epistemic,
        grounded: RES.has(ev.status),
        pubdate: ev.pubdate || String(e.year || ""),
        dual_duty: supp.has(e.evidence_id),
      });
    }
  }
  const reuse = {};
  for (const e of edges) reuse[e.evidence_id] = (reuse[e.evidence_id] || 0) + 1;
  for (const e of edges) e.contradict_reuse_across_models = reuse[e.evidence_id];
  const means = perModel.reduce((s, x) => s + x.contradicts, 0) / perModel.length;
  out.arms[arm] = {
    models: perModel.length,
    total_contradicts: edges.length,
    mean_contradicts: Number(means.toFixed(2)),
    grounded: edges.filter((e) => e.grounded).length,
    dual_duty: edges.filter((e) => e.dual_duty).length,
    distinct_sources: Object.keys(reuse).length,
    top_sources: Object.entries(reuse).sort((a, b) => b[1] - a[1]).slice(0, 8)
      .map(([k, v]) => ({ evidence_id: k, count: v })),
    per_model: perModel,
    edges,
  };
}
const lines = [];
for (const [arm, a] of Object.entries(out.arms)) {
  lines.push(`== ${arm} == models=${a.models} totalC=${a.total_contradicts} mean=${a.mean_contradicts} grounded=${a.grounded} dualDuty=${a.dual_duty} distinctSources=${a.distinct_sources}`);
  lines.push("top: " + a.top_sources.map((t) => `${t.evidence_id}x${t.count}`).join(" "));
}
console.log(lines.join("\n"));
if (outArg) { fs.writeFileSync(outArg, JSON.stringify(out, null, 2)); console.log("-> " + outArg); }
