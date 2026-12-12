#!/usr/bin/env node
// run3-effort-log.mjs — aggregate the run-3 Pass C red-team returns into the per-model effort
// summary (docs/RUN3-PREREGISTRATION.md §3.2: effort is logged per model so the symmetry
// claim is auditable rather than asserted). Deterministic: reads blind/runs/RUN3-PASS/
// return-<slug>.json files (verbatim subagent outputs) and writes RUN3-EFFORT-LOG.md +
// RUN3-EFFORT-LOG.json beside them. No scoring, no curation decisions — curation is recorded
// in curated.json and the application log.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const DIR = path.join(ROOT, "blind", "runs", "RUN3-PASS");
const files = fs.readdirSync(DIR).filter((f) => f.startsWith("return-") && f.endsWith(".json")).sort();
if (!files.length) { console.log("EFFORT-LOG: no return-*.json files yet."); process.exit(0); }

const rows = [];
for (const f of files) {
  const r = JSON.parse(fs.readFileSync(path.join(DIR, f), "utf8"));
  const slug = r.slug || f.replace(/^return-/, "").replace(/\.json$/, "");
  const searches = Array.isArray(r.searches) ? r.searches : [];
  const examined = searches.reduce((s, x) => s + (Number(x.examined) || 0), 0);
  const cands = Array.isArray(r.candidates) ? r.candidates : [];
  const withheld = Array.isArray(r.withheld_post2011) ? r.withheld_post2011 : [];
  const srcs = Array.isArray(r.sources_examined) ? r.sources_examined : [];
  rows.push({
    slug,
    searches: searches.length,
    examined,
    sources_examined: srcs.length,
    candidates_proposed: cands.length,
    withheld_post2011: withheld.length,
    effort_note: String(r.effort_note || ""),
    queries: searches.map((s) => s.query),
  });
}
const json = { generated: new Date().toISOString(), n_models: rows.length, totals: {
  searches: rows.reduce((s, r) => s + r.searches, 0),
  examined: rows.reduce((s, r) => s + r.examined, 0),
  candidates: rows.reduce((s, r) => s + r.candidates_proposed, 0),
  withheld: rows.reduce((s, r) => s + r.withheld_post2011, 0),
}, rows };
fs.writeFileSync(path.join(DIR, "RUN3-EFFORT-LOG.json"), JSON.stringify(json, null, 2));

const L = [];
L.push(`# Run-3 Pass C effort log (per blind model)`);
L.push("");
L.push(`Deterministic aggregate of the 18 red-team returns (\`tools/run3-effort-log.mjs\` over \`return-<slug>.json\`). Effort is claimed symmetric by DESIGN (same protocol per model) and recorded here per model so the claim is auditable. No quota was set on contradiction counts.`);
L.push("");
L.push(`Totals: ${json.totals.searches} searches, ${json.totals.examined} items examined, ${json.totals.candidates} candidates proposed, ${json.totals.withheld} withheld as post-2011-only.`);
L.push("");
L.push(`| model | searches | items examined | sources examined | candidates | withheld (>2010) |`);
L.push(`|---|---|---|---|---|---|`);
for (const r of rows.sort((a, b) => a.slug.localeCompare(b.slug))) {
  L.push(`| ${r.slug} | ${r.searches} | ${r.examined} | ${r.sources_examined} | ${r.candidates_proposed} | ${r.withheld_post2011} |`);
}
L.push("");
L.push(`## Queries per model`);
L.push("");
for (const r of rows.sort((a, b) => a.slug.localeCompare(b.slug))) {
  L.push(`- **${r.slug}** (${r.effort_note || "no note"}): ${r.queries.map((q) => `"${q}"`).join("; ") || "(none logged)"}`);
}
L.push("");
fs.writeFileSync(path.join(DIR, "RUN3-EFFORT-LOG.md"), L.join("\n"));
console.log(L.join("\n"));
